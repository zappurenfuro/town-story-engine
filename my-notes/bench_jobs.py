"""Time N segments of a clip at a given job count and sample GPU utilisation.
usage: python my-notes/bench_jobs.py <clip_dir> <first>-<last> <jobs> [samples]   (frames go to <clip>/segs_bench, never the finals)"""
import os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
clip = os.path.abspath(sys.argv[1]); a, b = map(int, sys.argv[2].split("-")); jobs = int(sys.argv[3]); smp = sys.argv[4] if len(sys.argv) > 4 else "8"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
util, stop = [], False
def sample():
    while not stop:
        util.append(int(subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0]))
        time.sleep(1)
def seg(i):
    cmd = [sys.executable, os.path.join(ROOT, "bounce", "run.py"), os.path.join(clip, "story.py"), "--fps", "24", "--res", "1080x1920", "--samples", smp,
           "--sheet-only", "--out", os.path.join(clip, "segs_bench", str(i)), "--quality", "final"]
    return "done ->" in subprocess.run(cmd, env=dict(os.environ, SEG=str(i)), capture_output=True, text=True).stdout
t = threading.Thread(target=sample); t.start(); t0 = time.time()
with ThreadPoolExecutor(jobs) as ex:
    ok = list(ex.map(seg, range(a, b + 1)))
dt = time.time() - t0; stop = True; t.join()
print("jobs %d samples %s segs %d-%d ok=%s  %.1fs  gpu util mean %.0f%% (min %d max %d)" % (jobs, smp, a, b, all(ok), dt, sum(util) / len(util), min(util), max(util)))
