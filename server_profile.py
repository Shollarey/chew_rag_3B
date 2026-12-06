"""Profile the machine that runs the experiment, and optionally benchmark inference.

Run this on the server that hosts Ollama, from the project root:

    python server_profile.py                     # hardware + Ollama inventory only
    python server_profile.py --bench             # + CPU-only inference benchmark
    python server_profile.py --bench --models qwen3:8b 

Writes server_profile.json (machine-readable, for the methods section) and
prints a readable summary. Standard library only, so it runs before the
project's venv is set up.

Why the benchmark forces num_gpu = 0. The deployment claim is that these
models run on CPU-only hardware at a rural facility. A run that silently
offloaded layers to a GPU measures the GPU, not the claim. num_gpu 0 makes
Ollama place every layer on the CPU, so the tokens/second figure is the
number the deployment argument actually needs.

Two timings are recorded per model. Cold is the first request after an
explicit unload (keep_alive 0), so it includes reading the weights off disk,
which is the wait a CHEW experiences on the first patient of the day. Warm is
the second request with the same prompt, which is the per-consultation cost.
"""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

HOST = "http://127.0.0.1:11434"

# One short, neutral prompt. It must be small enough that the prompt-eval time
# does not dominate, and it must not be a clinical question: the benchmark
# measures throughput, not accuracy, and a vignette here would invite someone
# to score the answer.
BENCH_PROMPT = "List the four vital signs a community health worker records at triage."


# --------------------------------------------------
# SHELL HELPERS
# --------------------------------------------------

def run(*command):
    """Run a command, return stdout or None. Never raises."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return None


# --------------------------------------------------
# HARDWARE
# --------------------------------------------------

def cpu_info():
    text = read("/proc/cpuinfo") or ""
    model = None
    for line in text.splitlines():
        if line.lower().startswith("model name"):
            model = line.split(":", 1)[1].strip()
            break

    logical = os.cpu_count()

    # Windows laptops have no /proc; ask the platform directly.
    if not model and platform.system() == "Windows":
        model = run(
            "powershell", "-NoProfile", "-Command",
            "(Get-WmiObject Win32_Processor).Name",
        )

    physical = None
    siblings = None
    core_ids = set()
    package = None
    for line in text.splitlines():
        if line.startswith("physical id"):
            package = line.split(":", 1)[1].strip()
        elif line.startswith("core id"):
            core_ids.add((package, line.split(":", 1)[1].strip()))
    if core_ids:
        physical = len(core_ids)
    if logical:
        siblings = logical // physical if physical else None

    return {
        "model": model or platform.processor() or "unknown",
        "logical_cores": logical,
        "physical_cores": physical,
        "threads_per_core": siblings,
        "architecture": platform.machine(),
    }


def memory_info():
    text = read("/proc/meminfo") or ""
    fields = {}
    for line in text.splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if parts and parts[0].isdigit():
            fields[key.strip()] = int(parts[0])  # kB

    if not fields and platform.system() == "Windows":
        total = run(
            "powershell", "-NoProfile", "-Command",
            "[math]::Round((Get-WmiObject Win32_ComputerSystem).TotalPhysicalMemory/1MB,0)",
        )
        try:
            fields["MemTotal"] = int(float(total))
        except (TypeError, ValueError):
            pass

    # Swap is reported because a model that only fits when paging is not
    # "running" on that machine in any useful sense.
    return {
        "total_ram_gb": round(fields.get("MemTotal", 0) / 1024 / 1024, 1),
        "available_ram_gb": round(fields.get("MemAvailable", 0) / 1024 / 1024, 1),
        "swap_total_gb": round(fields.get("SwapTotal", 0) / 1024 / 1024, 1),
    }


def gpu_info():
    if not shutil.which("nvidia-smi"):
        return {"present": False, "devices": []}

    query = "name,memory.total,memory.used,driver_version"
    out = run("nvidia-smi", f"--query-gpu={query}", "--format=csv,noheader,nounits")
    devices = []
    for line in (out or "").splitlines():
        cells = [cell.strip() for cell in line.split(",")]
        if len(cells) == 4:
            devices.append({
                "name": cells[0],
                "vram_total_mb": cells[1],
                "vram_used_mb": cells[2],
                "driver": cells[3],
            })

    return {"present": bool(devices), "devices": devices}


def disk_info():
    total, used, free = shutil.disk_usage(os.path.expanduser("~"))
    return {
        "home_total_gb": round(total / 1024**3, 1),
        "home_free_gb": round(free / 1024**3, 1),
    }


def module_versions():
    """Versions of the libraries whose behaviour the results depend on."""
    names = [
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("torch", "torch"),
        ("sentence_transformers", "sentence-transformers"),
        ("transformers", "transformers"),
        ("rank_bm25", "rank-bm25"),
        ("openpyxl", "openpyxl"),
        ("tiktoken", "tiktoken"),
    ]
    versions = {}
    for module, label in names:
        try:
            imported = __import__(module)
            versions[label] = getattr(imported, "__version__", "installed")
        except Exception:
            versions[label] = None
    return versions


# --------------------------------------------------
# OLLAMA
# --------------------------------------------------

def ollama_version():
    return run("ollama", "--version")


def ollama_models():
    """Installed tags with the details the methods section needs."""
    payload = None
    try:
        with urllib.request.urlopen(f"{HOST}/api/tags", timeout=10) as response:
            payload = json.loads(response.read())
    except (urllib.error.URLError, json.JSONDecodeError) as error:
        return {"error": f"Ollama not reachable at {HOST}: {error}", "models": []}

    models = []
    for model in payload.get("models", []):
        details = model.get("details") or {}
        models.append({
            "tag": model.get("name"),
            "size_gb": round(model.get("size", 0) / 1024**3, 2),
            "parameter_size": details.get("parameter_size"),
            "quantization": details.get("quantization_level"),
            "family": details.get("family"),
            "modified": model.get("modified_at"),
        })
    return {"models": models}


def ollama_running_models():
    out = run("ollama", "ps")
    return out or ""


# --------------------------------------------------
# BENCHMARK
# --------------------------------------------------

def post(path, body, timeout=1800):
    request = urllib.request.Request(
        f"{HOST}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())


def unload(model):
    """Drop the model from memory so the next call pays the real load cost."""
    try:
        post("/api/chat", {
            "model": model,
            "messages": [],
            "keep_alive": 0,
        }, timeout=120)
    except (urllib.error.URLError, json.JSONDecodeError):
        pass
    time.sleep(3)


def one_call(model, num_gpu, ctx=8192):
    """One schema-free chat call, returning Ollama's own timing counters."""
    started = time.monotonic()
    payload = post("/api/chat", {
        "model": model,
        "stream": False,
        "messages": [{"role": "user", "content": BENCH_PROMPT}],
        "options": {
            "temperature": 0,
            "num_predict": 128,
            "num_ctx": ctx,
            "num_gpu": num_gpu,
        },
    })
    wall = time.monotonic() - started

    # Ollama reports nanoseconds. tok/s is computed from eval_count/eval_duration
    # rather than from wall time, because wall time includes the prompt eval and
    # the load, and mixing the three is how CPU benchmarks get overstated.
    eval_count = payload.get("eval_count") or 0
    eval_ns = payload.get("eval_duration") or 0
    prompt_count = payload.get("prompt_eval_count") or 0
    prompt_ns = payload.get("prompt_eval_duration") or 0
    load_ns = payload.get("load_duration") or 0

    return {
        "wall_seconds": round(wall, 2),
        "load_seconds": round(load_ns / 1e9, 2),
        "prompt_tokens": prompt_count,
        "prompt_eval_seconds": round(prompt_ns / 1e9, 2),
        "output_tokens": eval_count,
        "eval_seconds": round(eval_ns / 1e9, 2),
        "output_tokens_per_second": (
            round(eval_count / (eval_ns / 1e9), 2) if eval_ns else None
        ),
        "done_reason": payload.get("done_reason"),
    }


def benchmark(model, num_gpu=0, ctx=8192):
    print(f"  {model}: unloading...")
    unload(model)

    print(f"  {model}: cold call (num_gpu={num_gpu})...")
    cold = one_call(model, num_gpu, ctx)

    print(f"  {model}: warm call...")
    warm = one_call(model, num_gpu, ctx)

    return {"num_gpu": num_gpu, "ctx": ctx, "cold": cold, "warm": warm}


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--bench",
        action="store_true",
        help="run the CPU-only inference benchmark (slow: one load per model)",
    )
    parser.add_argument(
        "--models",
        nargs="*",
        default=["qwen3:8b", "qwen3:14b", "qwen2.5:14b"],
        help="model tags to benchmark",
    )
    parser.add_argument(
        "--gpu",
        type=int,
        default=0,
        help="num_gpu for the benchmark; 0 forces CPU-only (default)",
    )
    parser.add_argument(
        "--ctx",
        type=int,
        default=8192,
        help="num_ctx for the benchmark; lower on low-RAM laptops",
    )
    parser.add_argument(
        "--out",
        default="server_profile.json",
        help="where to write the JSON profile",
    )
    args = parser.parse_args()

    profile = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "distribution": (read("/etc/os-release") or "").splitlines()[:2],
        "python": sys.version.split()[0],
        "cpu": cpu_info(),
        "memory": memory_info(),
        "gpu": gpu_info(),
        "disk": disk_info(),
        "ollama": {
            "version": ollama_version(),
            "installed": ollama_models(),
            "running": ollama_running_models(),
        },
        "libraries": module_versions(),
    }

    if args.bench:
        available = {
            model["tag"] for model in profile["ollama"]["installed"].get("models", [])
        }
        results = {}
        print("Benchmarking (CPU-only unless --gpu says otherwise):")
        for model in args.models:
            if model not in available:
                print(f"  {model}: not installed, skipped")
                results[model] = {"error": "not installed"}
                continue
            try:
                results[model] = benchmark(model, num_gpu=args.gpu, ctx=args.ctx)
            except Exception as error:
                results[model] = {"error": str(error)}
                print(f"  {model}: failed ({error})")
        profile["benchmark"] = results

    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(profile, handle, indent=2, ensure_ascii=False)

    # ---------- readable summary ----------

    print()
    print("=" * 62)
    print(f"Host      {profile['hostname']} ({profile['os']})")
    print(f"CPU       {profile['cpu']['model']}")
    print(f"          {profile['cpu']['physical_cores']} cores / "
          f"{profile['cpu']['logical_cores']} threads")
    print(f"RAM       {profile['memory']['total_ram_gb']} GB "
          f"({profile['memory']['available_ram_gb']} GB free), "
          f"swap {profile['memory']['swap_total_gb']} GB")
    if profile["gpu"]["present"]:
        for device in profile["gpu"]["devices"]:
            print(f"GPU       {device['name']} {device['vram_total_mb']} MB VRAM")
    else:
        print("GPU       none detected by nvidia-smi")
    print(f"Ollama    {profile['ollama']['version']}")
    print(f"Disk      {profile['disk']['home_free_gb']} GB free")

    for model in profile["ollama"]["installed"].get("models", []):
        print(f"  {model['tag']:<18} {model['size_gb']:>5} GB  "
              f"{model['parameter_size'] or '?'}  {model['quantization'] or '?'}")

    if args.bench:
        print("\nCPU-only throughput")
        for model, result in profile.get("benchmark", {}).items():
            if "error" in result:
                print(f"  {model:<18} {result['error']}")
                continue
            warm = result["warm"]
            print(f"  {model:<18} load {result['cold']['load_seconds']}s  "
                  f"{warm['output_tokens_per_second']} tok/s  "
                  f"{warm['wall_seconds']}s per call")

    print(f"\nWrote {args.out}")
    print("=" * 62)


if __name__ == "__main__":
    main()
