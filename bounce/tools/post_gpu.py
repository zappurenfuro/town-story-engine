"""One-pass GPU post: PNG frames -> grade (PyTorch CUDA) -> burnt-in captions -> raw RGB piped into ffmpeg h264_nvenc.

Replaces the old grade / captions / contact-sheet / encode chain, which wrote every frame to disk three times
(1584 frames of 1080x1920 = ~100 s grade + ~50 s captions + ~100 s encode). Here the PNGs are decoded by CPU threads,
everything else happens on the GPU, and no intermediate PNG touches the disk. The captions are laid out by the same
PIL code as before (post._draw_caps) on a transparent layer, cropped to its bounding box and alpha-blended on the GPU.

    run(pairs, caps, fps, preset, silent_mp4, sheet_dir)   pairs: [(src_png or a callable returning it, frame_no)] in order
"""
import os
import subprocess
import threading
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import grade
import post


def _layer(size, live, t, fps):
    """Caption layer for one instant: (rgba uint8 HxWx4 cropped, x, y) or None. Premultiplied-looking: drawn on transparent."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    post._draw_caps(img, live, t, fps)
    box = img.getchannel("A").getbbox()
    if box is None:
        return None
    return np.asarray(img.crop(box)), box[0], box[1]


def run(pairs, caps, fps, preset, silent, sheet_dir, sheet_cols=8, sheet_w=120):
    dev = torch.device("cuda")
    p = grade.PRESETS[preset]
    cache, lock = {}, threading.Lock()

    def prep(item):
        src, n = item
        im = cv2.imread(src() if callable(src) else src, cv2.IMREAD_COLOR)                          # BGR uint8, GIL released while decoding
        t = (n - 1) / fps
        live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
        lay = None
        if live:
            k = (t - live[-1][0]) * 30.0
            key = (tuple(map(tuple, live)), round(k, 2) if k < 3 else 3)   # pop-in frames differ; the steady state is shared
            with lock:
                hit = key in cache
            if not hit:
                v = _layer((im.shape[1], im.shape[0]), live, t, fps)
                with lock:
                    cache[key] = v
            with lock:
                lay = cache[key]
        return im, lay, n

    s0 = pairs[0][0]
    H0, W0 = cv2.imread(s0() if callable(s0) else s0).shape[:2]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W0, H0),
                           "-framerate", str(fps), "-i", "-", "-c:v", "h264_nvenc", "-pix_fmt", "yuv420p", "-rc", "vbr",
                           "-cq", "16", "-b:v", "0", "-preset", "p6", silent], stdin=subprocess.PIPE)
    tiles, per = [], fps * 3
    sh = int(H0 * sheet_w / W0)

    def flush_sheet(idx):
        while len(tiles) % sheet_cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + sheet_cols]) for i in range(0, len(tiles), sheet_cols)]
        cv2.imwrite(os.path.join(sheet_dir, "sheet_%02d.jpg" % idx), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
        tiles.clear()

    with ThreadPoolExecutor(12) as ex:
        pend, it, sheet_idx = deque(), iter(pairs), 1
        for item in it:
            pend.append(ex.submit(prep, item))
            if len(pend) >= 24:                                         # bounded read-ahead: ~150 MB of decoded frames
                break
        while pend:
            im, lay, n = pend.popleft().result()
            nxt = next(it, None)
            if nxt is not None:
                pend.append(ex.submit(prep, nxt))
            x = torch.from_numpy(im).to(dev).flip(2).float() / 255      # BGR -> RGB
            x = grade.grade_torch(x, p, dev)
            if lay is not None:
                rgba, ox, oy = lay
                c = torch.from_numpy(rgba).to(dev).float() / 255
                h, w = c.shape[:2]
                reg = x[oy:oy + h, ox:ox + w]
                x[oy:oy + h, ox:ox + w] = reg * (1 - c[..., 3:4]) + c[..., :3]
            u8 = (x.clamp(0, 1) * 255 + 0.5).to(torch.uint8)
            ff.stdin.write(u8.cpu().numpy().tobytes())
            tl = F.interpolate(u8.permute(2, 0, 1)[None].float(), size=(sh, sheet_w), mode="area")[0].round().byte()
            tl = np.ascontiguousarray(tl.permute(1, 2, 0).flip(2).cpu().numpy())          # RGB -> BGR for cv2
            bar = np.zeros((14, sheet_w, 3), np.uint8)
            cv2.putText(bar, "%d %.2fs" % (n, (n - 1) / fps), (2, 11), cv2.FONT_HERSHEY_PLAIN, 0.8, (80, 255, 255), 1)
            tiles.append(np.vstack([bar, tl]))
            if len(tiles) == per:
                flush_sheet(sheet_idx)
                sheet_idx += 1
    if tiles:
        flush_sheet(sheet_idx)
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg encode failed")
