#!/usr/bin/env python3
"""Find duplicate files in a gallery folder and move extra copies aside.

Two-stage detection (fast, low RAM for 50k+ files):
  1. group by exact file size  -> only same-size files get hashed
  2. hash (sha256) the groups  -> byte-identical duplicates

For every group of identical files one file is kept as the original
(the alphabetically first non-"_dup" name, so names with (1), (2),
"copy" suffixes are the ones moved when possible). All other copies are
MOVED into a new sibling folder:

  <gallery>/../<gallery>_duplicates/   (created automatically)
  <gallery>/../<gallery>_duplicates/originals.txt

originals.txt has one line per duplicate group: the kept original file
name, and the count of duplicates moved for it.

Default is a DRY RUN: nothing is moved, the report is printed.
Pass --apply to actually move files and write originals.txt.

Usage:
  python3 dedup_gallery.py "/path/to/gallery"            # dry run
  python3 dedup_gallery.py "/path/to/gallery" --apply    # move + write txt
  python3 dedup_gallery.py "/path/to/gallery" --apply --min-size 100
  python3 dedup_gallery.py "/path/to/gallery" --apply --copy
"""
import argparse
import hashlib
import os
import re
import shutil
import sys
from collections import defaultdict


def natural_key(path):
    """Natural sort key: photo_2 before photo_10."""
    return [int(t) if t.isdigit() else t
            for t in re.split(r"(\d+)", path.lower())]


CHUNK = 1024 * 1024  # 1 MiB


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def collect(folder, min_size):
    """Return {size: [absolute paths]} for regular files >= min_size."""
    by_size = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(folder):
        # keep the scan inside the gallery, sort for stable order
        dirnames.sort()
        for name in sorted(filenames):
            p = os.path.join(dirpath, name)
            try:
                if os.path.islink(p) or not os.path.isfile(p):
                    continue
                st = os.stat(p)
                if st.st_size < min_size:
                    continue
            except OSError:
                continue
            by_size[st.st_size].append(p)
    return by_size


def original_key(path):
    """Sort key choosing a 'clean' name as the original."""
    base = os.path.basename(path).lower()
    stem = os.path.splitext(base)[0]
    messy = 0
    for mark in ("(1)", "(2)", "(3)", " copy", "copy ", "_dup", "duplicate",
                 "-1", " -2"):
        if mark in stem:
            messy = 1
            break
    return (messy, base, path)


def find_duplicates(folder, min_size):
    """Return list of (original_path, [duplicate paths]) sorted."""
    by_size = collect(folder, min_size)
    groups = []
    checked = 0
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash = defaultdict(list)
        for p in paths:
            try:
                digest = sha256_file(p)
            except OSError:
                continue
            checked += 1
            by_hash[digest].append(p)
        for digest, same in by_hash.items():
            if len(same) < 2:
                continue
            same.sort(key=original_key)
            groups.append((same[0], same[1:]))
    groups.sort(key=lambda g: natural_key(g[0]))
    return groups, checked


def unique_dest(folder, name):
    """Pick a free filename inside `folder` (suffix _1, _2, ... if taken)."""
    dest = os.path.join(folder, name)
    if not os.path.exists(dest):
        return dest
    base, ext = os.path.splitext(name)
    i = 1
    while True:
        cand = os.path.join(folder, "%s__%d%s" % (base, i, ext))
        if not os.path.exists(cand):
            return cand
        i += 1


def main():
    ap = argparse.ArgumentParser(
        description="Find duplicate files in a gallery and move copies aside")
    ap.add_argument("folder", help="gallery folder to scan")
    ap.add_argument("--apply", action="store_true",
                    help="actually move duplicates and write originals.txt "
                         "(default: dry run, nothing is touched)")
    ap.add_argument("--copy", action="store_true",
                    help="copy instead of moving duplicates")
    ap.add_argument("--min-size", type=int, default=1,
                    help="ignore files smaller than this many bytes "
                         "(default 1, i.e. skip 0-byte files; use 0 to keep)")
    ap.add_argument("--hash-limit", type=int, default=0,
                    help="stop hashing this many files (0 = no limit, for "
                         "testing on small runs)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        sys.exit("not a directory: %s" % folder)

    parent = os.path.dirname(folder)
    base = os.path.basename(folder)
    dup_root = os.path.join(parent, base + "_duplicates")

    groups, checked = find_duplicates(folder, args.min_size)

    total_dups = sum(len(g[1]) for g in groups)
    total_bytes = sum(os.path.getsize(p)
                      for _, dups in groups for p in dups)

    if not args.quiet:
        print("folder          : %s" % folder)
        print("files hashed    : %d" % checked)
        print("duplicate groups: %d" % len(groups))
        print("duplicates      : %d (%.2f MiB)" % (
            total_dups, total_bytes / (1024 * 1024)))

    if args.hash_limit and len(groups) > args.hash_limit:
        groups = groups[:args.hash_limit]

    if not args.apply:
        if not args.quiet:
            print("\n-- DRY RUN: nothing moved. First 20 groups:")
            for orig, dups in groups[:20]:
                print("  keep %s" % orig)
                for d in dups[:3]:
                    print("    dup %s" % d)
                if len(dups) > 3:
                    print("    ... +%d more" % (len(dups) - 3))
            print("\nrun again with --apply to move files into:")
            print("  %s" % dup_root)
        return

    os.makedirs(dup_root, exist_ok=True)
    moved = 0
    lines = []
    for orig, dups in groups:
        kept = []
        for d in dups:
            dest = unique_dest(dup_root, os.path.basename(d))
            if args.copy:
                shutil.copy2(d, dest)
            else:
                # preserve relative layout is flat: names are made unique
                shutil.move(d, dest)
            kept.append(os.path.basename(dest))
            moved += 1
        lines.append("%s\t%d" % (os.path.basename(orig), len(dups)))

    txt = os.path.join(dup_root, "originals.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("# originals kept in %s\n" % folder)
        f.write("# format: <kept original file name>\t<duplicates moved>\n")
        f.write("# total duplicates moved: %d\n" % moved)
        f.write("# %d groups\n" % len(lines))
        for line in lines:
            f.write(line + "\n")

    print("moved %d duplicates -> %s" % (moved, dup_root))
    print("report: %s" % txt)


if __name__ == "__main__":
    main()
