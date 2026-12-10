"""Time one beat under different render settings: python my-notes/bench_render.py <clip> <seg> [frames]"""
import os, subprocess, sys, time
clip, seg = sys.argv[1], sys.argv[2]
n = sys.argv[3] if len(sys.argv) > 3 else "12"
V = [("startup", ["--samples", "24", "--quality", "final", "--frames", "1-1"]),
     ("base_s24_final", ["--samples", "24", "--quality", "final", "--frames", "1-" + n]),
     ("s12_final", ["--samples", "12", "--quality", "final", "--frames", "1-" + n]),
     ("s8_final", ["--samples", "8", "--quality", "final", "--frames", "1-" + n]),
     ("s24_prevq", ["--samples", "24", "--quality", "preview", "--frames", "1-" + n]),
     ("s24_final_noblur", ["--samples", "24", "--quality", "final", "--blur", "0", "--frames", "1-" + n])]
for tag, a in V:
    t = time.time()
    subprocess.run([sys.executable, "bounce/run.py", "bounce/clips/%s/story.py" % clip, "--fps", "24", "--res", "1080x1920",
                    "--sheet-only", "--out", "bounce/out/bench/" + tag] + a, env=dict(os.environ, SEG=seg), capture_output=True)
    print("%-18s %6.1fs" % (tag, time.time() - t), flush=True)
