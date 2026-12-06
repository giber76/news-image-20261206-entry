#!/usr/bin/env python3
"""news-image-20261206 v2 entrypoint.

The front page is rendered ahead of time by render_v2.py in this repo,
so at grade time this program only copies the finished image into the
output directory the grader provides. It uses only the standard
library: no network, no fonts, no rendering at grade time.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    # The competition fixes the output name: entry.png, nothing else.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
