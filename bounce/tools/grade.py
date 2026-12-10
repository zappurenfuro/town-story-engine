"""Vivid colour grade applied to rendered frames (post, no re-render needed).

    python bounce/tools/grade.py <src_dir> <dst_dir> [--preset vivid] [--jobs N]

Target look (user references 2026-11-18): saturated, contrasty, warm-lit Roblox renders - bright colour that
reads instantly on a phone, never flat or washed. Order of operations, in display (sRGB) space:
  1. local contrast ("clarity"): luminance detail against a wide blur, so shapes separate from the background
  2. S-curve contrast pivoting on mid grey, with a slightly deeper black point
  3. vibrance: muted colours get a big chroma boost, already-strong colours a small one (no clipping skin/red)
  4. warmth on everything that is not sky-blue (warm subjects against a cool sky = complementary contrast)
"""
import argparse
import glob
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

PRESETS = {
    # v2 (user 2026-11-18: "slightly brighter, slightly less contrast and saturation, don't change it a lot")
    "vivid": dict(clarity=0.35, clarity_sigma=0.022, contrast=0.30, black=0.012, gamma=0.93, vibrance=0.55,
                  sat=1.05, warm=0.04, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "vivid_v1": dict(clarity=0.45, clarity_sigma=0.022, contrast=0.42, black=0.025, gamma=1.0, vibrance=0.75,
                     sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
}


def grade(rgb, p):
    """rgb float32 HxWx3 in 0..1 (sRGB) -> graded."""
    x = rgb
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 1. clarity
    sig = p["clarity_sigma"] * x.shape[1]
    blur = cv2.GaussianBlur(L, (0, 0), sig)
    Ln = np.clip(L + p["clarity"] * (L - blur) * (1 - np.abs(2 * L - 1)), 0, 1)
    x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]
    # 2. contrast S-curve + black point
    s = x * x * (3 - 2 * x)
    x = x + p["contrast"] * (s - x)
    x = (x - p["black"]) / (1 - p["black"])
    x = np.clip(x, 0, 1) ** p.get("gamma", 1.0)          # gamma < 1 lifts the mids (brighter, no clipping)
    # 3. vibrance + saturation
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
    sat = (mx - mn) / (mx + 1e-4)
    green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
    k = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
    x = L + (x - L) * k
    x[..., 0:1] += p["green_warm"] * green * x[..., 1:2]          # grass toward yellow-green, like the refs
    # 4. warm the non-sky, cool the deep shadows a touch
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    sky = np.clip((b - np.maximum(r, g)) * 5, 0, 1)
    w = p["warm"] * (1 - sky) * np.clip(L[..., 0] * 2, 0, 1)
    x[..., 0] = r * (1 + w)
    x[..., 2] = b * (1 - w)
    sh = p["shadow_cool"] * np.clip(1 - L[..., 0] * 3, 0, 1)
    x[..., 2] += sh
    return np.clip(x, 0, 1)


def _one(job):
    src, dst, preset = job
    im = cv2.imread(src, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
    out = grade(im, PRESETS[preset])
    cv2.imwrite(dst, (out[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def grade_torch(rgb, p, dev):
    """Same maths as grade() on the GPU (PyTorch CUDA). rgb: float32 tensor HxWx3 in 0..1 on `dev`."""
    import torch
    import torch.nn.functional as F
    x = rgb
    w = torch.tensor([0.2126, 0.7152, 0.0722], dtype=torch.float32, device=dev)
    L = x @ w
    # the clarity blur (sigma ~24 px) is smooth, so blur a 4x-downsampled luminance and upsample: ~15x cheaper than a 191-tap conv
    DS = 4
    sig = p["clarity_sigma"] * x.shape[1] / DS
    r = int(4 * sig + 0.5)
    k = torch.exp(-0.5 * (torch.arange(-r, r + 1, device=dev, dtype=torch.float32) / sig) ** 2)
    k = k / k.sum()
    Lb = F.avg_pool2d(L[None, None], DS, ceil_mode=True)
    Lb = F.conv2d(F.pad(Lb, (r, r, 0, 0), mode="reflect"), k.view(1, 1, 1, -1))
    Lb = F.conv2d(F.pad(Lb, (0, 0, r, r), mode="reflect"), k.view(1, 1, -1, 1))
    Lb = F.interpolate(Lb, size=L.shape, mode="bilinear", align_corners=False)[0, 0]
    Ln = torch.clamp(L + p["clarity"] * (L - Lb) * (1 - torch.abs(2 * L - 1)), 0, 1)
    x = x * ((Ln + 1e-4) / (L + 1e-4))[..., None]
    s = x * x * (3 - 2 * x)
    x = x + p["contrast"] * (s - x)
    x = (x - p["black"]) / (1 - p["black"])
    x = torch.clamp(x, 0, 1) ** p.get("gamma", 1.0)
    L = (x @ w)[..., None]
    mx, mn = x.max(2, keepdim=True).values, x.min(2, keepdim=True).values
    sat = (mx - mn) / (mx + 1e-4)
    green = torch.clamp((x[..., 1:2] - torch.maximum(x[..., 0:1], x[..., 2:3])) * 4, 0, 1)
    kk = p["sat"] * (1 + p["vibrance"] * 4 * sat * (1 - sat)) - p["green_damp"] * green
    x = L + (x - L) * kk
    x = torch.cat([x[..., 0:1] + p["green_warm"] * green * x[..., 1:2], x[..., 1:3]], 2)
    r_, g_, b_ = x[..., 0], x[..., 1], x[..., 2]
    sky = torch.clamp((b_ - torch.maximum(r_, g_)) * 5, 0, 1)
    wm = p["warm"] * (1 - sky) * torch.clamp(L[..., 0] * 2, 0, 1)
    sh = p["shadow_cool"] * torch.clamp(1 - L[..., 0] * 3, 0, 1)
    return torch.clamp(torch.stack([r_ * (1 + wm), g_, b_ * (1 - wm) + sh], 2), 0, 1)


def _gpu_files(pairs, preset):
    import torch
    dev = torch.device("cuda")
    def load(job):
        return cv2.imread(job[0], cv2.IMREAD_COLOR)
    with ThreadPoolExecutor(4) as ex:                          # decode/encode PNGs on CPU threads, maths on the GPU
        for (src, dst), im in zip(pairs, ex.map(load, pairs)):
            x = torch.from_numpy(im[..., ::-1].copy()).to(dev).float() / 255
            out = grade_torch(x, PRESETS[preset], dev)
            arr = (out.flip(2) * 255 + 0.5).to(torch.uint8).cpu().numpy()
            ex.submit(cv2.imwrite, dst, arr, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    # (the executor's exit waits for the pending writes)


def grade_files(pairs, preset="vivid", jobs=None):
    try:
        import torch
        if torch.cuda.is_available():
            return _gpu_files(pairs, preset)
    except Exception as e:                                     # shortcut: any GPU trouble falls back to the CPU grade
        print("GPU grade unavailable (%s): using the CPU" % e)
    # threads, not processes: numpy/cv2 release the GIL, and this is safe to call from any script on Windows
    with ThreadPoolExecutor(jobs or max(1, (os.cpu_count() or 2) - 1)) as ex:
        list(ex.map(_one, [(s, d, preset) for s, d in pairs]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--preset", default="vivid")
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.src, "*.png")))
    grade_files([(f, os.path.join(a.dst, os.path.basename(f))) for f in fs], a.preset, a.jobs)
    print("graded", len(fs))
