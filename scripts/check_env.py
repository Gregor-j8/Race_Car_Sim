from __future__ import annotations

import argparse
import importlib
import platform
import sys


def report(label: str, value: object) -> None:
    print(f"{label:<14}{value}")


def report_torch() -> int:
    try:
        import torch

        report("torch", torch.__version__)
        report("cuda build", torch.version.cuda)
        report("cuda avail", torch.cuda.is_available())
        if torch.cuda.is_available():
            report("gpu", torch.cuda.get_device_name(0))
            report("arch list", ", ".join(torch.cuda.get_arch_list()))
        return 0
    except Exception as exc:
        report("torch", f"FAILED: {exc!r}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Report interpreter, package and GPU status.")
    parser.add_argument("--no-torch", action="store_true")
    args = parser.parse_args()

    report("python", sys.version.split()[0])
    report("platform", f"{platform.system()} {platform.release()} ({platform.machine()})")
    report("executable", sys.executable)

    failures = 0
    for module in ["numpy", "gymnasium", "numba", "f1tenth_gym", "racer"]:
        try:
            mod = importlib.import_module(module)
            report(module, getattr(mod, "__version__", "ok"))
        except Exception as exc:
            report(module, f"FAILED: {exc!r}")
            failures += 1

    if args.no_torch:
        report("torch", "skipped")
    else:
        failures += report_torch()

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
