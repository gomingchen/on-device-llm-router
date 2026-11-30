"""Benchmark several GGUF models one after another with llama-server.

For each model: start llama-server, wait until /health is OK, run
bench_local.py against it, then shut the server down.

Example (Windows):
    python run_all.py --server C:\\path\\to\\llama-server.exe ^
        --model qwen3.5-4b-q4km=C:\\Models\\Qwen3.5-4B-Q4_K_M.gguf ^
        --model qwen3.5-9b-q4km=C:\\Models\\Qwen3.5-9B-Q4_K_M.gguf ^
        --machine my-laptop --out results\\my_run.csv
"""
import argparse
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def wait_healthy(url, proc, timeout_s=180):
    for _ in range(timeout_s):
        if proc.poll() is not None:
            return False
        try:
            if urllib.request.urlopen(url + "/health", timeout=2).status == 200:
                return True
        except Exception:
            pass
        time.sleep(1)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True, help="path to llama-server executable")
    ap.add_argument("--model", action="append", required=True,
                    help="label=path/to/model.gguf (repeat for each model)")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--ctx", type=int, default=4096, help="context size (-c)")
    ap.add_argument("--ngl", type=int, default=99, help="GPU layers (-ngl); 0 = CPU only")
    ap.add_argument("--machine", default="local")
    ap.add_argument("--out", default="results.csv")
    ap.add_argument("--think", action="store_true")
    args = ap.parse_args()

    url = f"http://127.0.0.1:{args.port}"
    for spec in args.model:
        label, path = spec.split("=", 1)
        print(f"=== {label} ===", flush=True)
        with open(f"server_{label}.log", "w") as log:
            srv = subprocess.Popen(
                [args.server, "-m", path, "--host", "127.0.0.1", "--port", str(args.port),
                 "-c", str(args.ctx), "-ngl", str(args.ngl)],
                stdout=log, stderr=subprocess.STDOUT)
            try:
                if not wait_healthy(url, srv):
                    sys.exit(f"llama-server did not start for {label}; see server_{label}.log")
                cmd = [sys.executable, os.path.join(HERE, "bench_local.py"), "--url", url,
                       "--label", label, "--machine", args.machine, "--out", args.out]
                if args.think:
                    cmd.append("--think")
                if subprocess.call(cmd):
                    sys.exit(f"benchmark failed for {label}")
            finally:
                srv.terminate()
                srv.wait(timeout=30)
    print("All models done.")


if __name__ == "__main__":
    main()
