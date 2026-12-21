"""Find duplicate files and optionally move the extra copies aside. Never deletes."""
import argparse
import hashlib
import shutil
from collections import defaultdict
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def find_duplicates(root, skip=None):
    """Group identical files. Sizes are compared first so unique files are never hashed."""
    by_size = defaultdict(list)
    skip = Path(skip).resolve() if skip else None
    for path in sorted(Path(root).rglob("*")):
        if path.is_symlink() or not path.is_file() or ".git" in path.parts:
            continue
        if skip and skip in path.resolve().parents:
            continue
        if path.stat().st_size:
            by_size[path.stat().st_size].append(path)
    groups = []
    for same_size in by_size.values():
        if len(same_size) > 1:
            by_hash = defaultdict(list)
            for path in same_size:
                by_hash[digest(path)].append(path)
            groups += [g for g in by_hash.values() if len(g) > 1]
    return groups


def quarantine(groups, root, destination):
    """Keep the first file of each group; move the others, preserving folder layout."""
    moved = []
    for group in groups:
        for path in group[1:]:
            target = Path(destination) / path.relative_to(root)
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
            moved.append(target)
    return moved


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder")
    p.add_argument("--move-to", help="move extra copies here (default: only report)")
    a = p.parse_args(argv)
    if not Path(a.folder).is_dir():
        p.error("folder does not exist")
    groups = find_duplicates(a.folder, skip=a.move_to)
    for group in groups:
        print(f"keep  {group[0]}")
        for path in group[1:]:
            print(f"  dup {path}")
    wasted = sum(g[0].stat().st_size * (len(g) - 1) for g in groups)
    print(f"{len(groups)} groups, {wasted} bytes duplicated")
    if a.move_to:
        print(f"moved {len(quarantine(groups, a.folder, a.move_to))} files to {a.move_to}")


if __name__ == "__main__":
    main()
