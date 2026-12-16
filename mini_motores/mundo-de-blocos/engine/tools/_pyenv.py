"""Small start-up helpers for the tools. The tools run under the PANDORA Python, which already has numpy and Pillow, so
nothing is installed here. On Windows the tools re-start themselves in Python's UTF-8 mode, so plans, logs and captions
are read and written as UTF-8 and not in Windows' older default text encoding."""
import os
import sys

WIN = os.name == "nt"


def reexec():
    """Windows: run this script again in UTF-8 mode (as a child; the exit code is passed on) unless already in it."""
    if WIN and not sys.flags.utf8_mode:
        import subprocess
        env = dict(os.environ, PYTHONUTF8="1")
        try:
            rc = subprocess.run([sys.executable, "-X", "utf8"] + sys.argv, env=env).returncode
        except KeyboardInterrupt:
            rc = 130
        sys.exit(rc)


def missing(python=None):
    """Which of numpy / Pillow the given python (default: this one) can't import."""
    import subprocess
    py = python or sys.executable
    out = []
    for mod, pkg in (("numpy", "numpy"), ("PIL", "pillow")):
        if subprocess.run([py, "-c", f"import {mod}"], capture_output=True).returncode != 0:
            out.append(pkg)
    return out
