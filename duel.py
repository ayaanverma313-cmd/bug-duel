"""Compare two trusted local programs or use separate restricted Docker runs."""
import math
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

SAMPLE = """#include <iostream>
using namespace std;
int main() {
    int n, x; cin >> n;
    int best = -1000000;
    while (n-- && cin >> x) if (x > best) best = x;
    cout << best;
}"""
CHALLENGER = SAMPLE.replace("-1000000", "0")

def search(compare, extras=()):
    rng = random.Random(17)
    trials = list(extras) + [[3,-2,5],[-7,-4,-9],[0],[1],[-1],[2,2]]
    trials += [[rng.randint(-12,12) for _ in range(rng.randint(1,12))] for _ in range(90)]
    cache = {}
    count = 0
    def mismatch(case):
        nonlocal count
        # Each uncached input runs both programs, potentially in Docker.
        key = tuple(case)
        if key not in cache:
            cache[key] = compare(case)
            count += 1
        outputs = cache[key]
        return outputs[0] != outputs[1], outputs
    for original in trials:
        different, outputs = mismatch(original)
        if not different:
            continue
        case = list(original)
        chunk = max(1,len(case)//2)
        while chunk:
            for start in range(0,len(case),chunk):
                candidate = case[:start]+case[start+chunk:]
                if candidate and mismatch(candidate)[0]:
                    case = candidate
                    break
            else:
                chunk //= 2
        for i, value in enumerate(case):
            for smaller in (0,1,-1,math.trunc(value/2)):
                if abs(smaller) >= abs(case[i]):
                    continue
                candidate = case.copy()
                candidate[i] = smaller
                if mismatch(candidate)[0]:
                    case = candidate
        return {"original":original,"reduced":case,"outputs":mismatch(case)[1],"comparisons":count}
    return {"comparisons":count,"result":"All sampled outputs agree."}

def duel(left, right, native=False, extras=()):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        runs = []
        for i, source in enumerate((left,right)):
            sub = root / str(i)
            sub.mkdir()
            (sub/"main.cpp").write_text(source,encoding="utf8")
            if native:
                compiler = shutil.which("g++")
                if not compiler: raise ValueError("Install g++ and add it to PATH.")
                exe = str(sub/("main.exe" if os.name=="nt" else "main"))
                compile_cmd = [compiler,"-std=c++17","-O1","-o",exe,str(sub/"main.cpp")]
                run_cmd = [exe]
            else:
                if not shutil.which("docker"): raise ValueError("Start Docker, or enable trusted local mode as documented.")
                base = ["docker","run","--rm","--network=none","--pids-limit=48","--memory=384m","--cpus=1","--cap-drop=ALL","--security-opt=no-new-privileges","--read-only","--tmpfs","/tmp:rw,size=100m"]
                mount = f"type=bind,source={sub},target=/job"
                compile_cmd = base+["--mount",mount,"gcc:14","g++","-std=c++17","/job/main.cpp","-o","/job/main"]
                run_cmd = base+["-i","--user","65534:65534","--mount",mount+",readonly","gcc:14","/usr/bin/timeout","2","/job/main"]
            build = subprocess.run(compile_cmd,capture_output=True,timeout=45)
            if build.returncode: raise ValueError(build.stderr.decode(errors="replace")[-1800:])
            runs.append(run_cmd)
        def outputs(case):
            stdin = f"{len(case)}\n"+" ".join(map(str,case))+"\n"
            results=[]
            for cmd in runs:
                p=subprocess.run(cmd,input=stdin.encode(),capture_output=True,timeout=10)
                if p.returncode: raise ValueError(f"Program exited with status {p.returncode}.")
                results.append(" ".join(p.stdout.decode(errors="replace").split()))
            return results
        return search(outputs,extras)

