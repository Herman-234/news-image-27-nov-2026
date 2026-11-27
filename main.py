#!/usr/bin/env python3
"""news-image-20261127 entrypoint.

Copies the pre-rendered front page (entry.png, drawn from the verified
world news of Friday 27 November 2026) into the grader's output directory
as /output/entry.png. Standard library only, no network, deterministic:
every run writes the exact same bytes.
"""
import os
import shutil
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
TARGET_NAME = "entry.png"


def pick_output_dir():
    """Return the first writable output directory, MAKEFUN_OUTPUT_DIR first."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.append("/output")
    candidates.append(os.path.join(os.getcwd(), "output"))
    for cand in candidates:
        probe = os.path.join(cand, ".writable-probe")
        try:
            os.makedirs(cand, exist_ok=True)
            with open(probe, "wb") as fh:
                fh.write(b"ok")
            return cand
        except OSError:
            continue
        finally:
            # Never leave the probe behind: a stray file in /output broke
            # a sibling entry's run_completes check before.
            try:
                os.remove(probe)
            except OSError:
                pass
    return None


def main():
    if not os.path.isfile(SOURCE):
        print("missing source image: " + SOURCE, file=sys.stderr)
        return 1
    # Gate: the image must stay a whole PNG under the 1 MiB limit.
    if os.path.getsize(SOURCE) > 1048576:
        print("source image exceeds 1 MiB", file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as fh:
        if fh.read(8) != b"\x89PNG\r\n\x1a\n":
            print("source image is not a PNG", file=sys.stderr)
            return 1
    out_dir = pick_output_dir()
    if out_dir is None:
        print("no writable output directory found", file=sys.stderr)
        return 1
    target = os.path.join(out_dir, TARGET_NAME)
    shutil.copyfile(SOURCE, target)
    size = os.path.getsize(target)
    print("wrote " + target + " (" + str(size) + " bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
