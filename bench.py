#!/usr/bin/env python3
"""Compare the speed of MD5, SHA-1, SHA-256 and SHA-512 through hashlib.

Each algorithm hashes the same random buffer in a loop for a fixed time.
The best of several runs is reported in MiB/s (1 MiB = 1,048,576 bytes).
"""
import argparse
import hashlib
import os
import platform
import ssl
import subprocess
import time

ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
SIZES = (64, 1024, 1024 * 1024)


def cpu_name():
    try:
        if platform.system() == "Darwin":
            cmd = ["sysctl", "-n", "machdep.cpu.brand_string"]
            return subprocess.check_output(cmd, text=True).strip()
        with open("/proc/cpuinfo") as info:
            for line in info:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except (OSError, subprocess.CalledProcessError):
        pass
    return platform.processor() or "unknown CPU"


def throughput(name, size, seconds=1.0, runs=5):
    """Return the best MiB/s for `name` hashing `size`-byte messages."""
    new = getattr(hashlib, name)
    data = os.urandom(size)
    batch = max(1, (256 * 1024) // size)  # read the clock once per batch
    best = 0.0
    for _ in range(runs):
        count = 0
        start = time.perf_counter()
        while True:
            for _ in range(batch):
                new(data).digest()
            count += batch
            elapsed = time.perf_counter() - start
            if elapsed >= seconds:
                break
        best = max(best, count * size / elapsed / (1024 * 1024))
    return best


def label(size):
    if size >= 1024 * 1024:
        return f"{size // (1024 * 1024)} MiB"
    if size >= 1024:
        return f"{size // 1024} KiB"
    return f"{size} B"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seconds", type=float, default=1.0, help="length of one run")
    parser.add_argument("--runs", type=int, default=5, help="runs per cell, best one wins")
    args = parser.parse_args(argv)

    print(f"CPU:     {cpu_name()}")
    print(f"System:  {platform.system()} {platform.machine()}")
    print(f"Python:  {platform.python_version()}")
    print(f"OpenSSL: {ssl.OPENSSL_VERSION}")
    if os.environ.get("OPENSSL_ia32cap"):
        print(f"OPENSSL_ia32cap={os.environ['OPENSSL_ia32cap']}")
    print(f"MiB/s, best of {args.runs} runs of {args.seconds:g} s\n")
    print("| Hash | " + " | ".join(label(s) for s in SIZES) + " |")
    print("|---|" + "---:|" * len(SIZES))
    for name in ALGORITHMS:
        cells = [f"{throughput(name, s, args.seconds, args.runs):,.0f}" for s in SIZES]
        print(f"| {name} | " + " | ".join(cells) + " |", flush=True)


if __name__ == "__main__":
    main()
