# dupe-sweeper

By William Lovequist

Find duplicate files safely. Python 3.8+, no dependencies.

```bash
python3 sweep.py ~/Pictures                      # report only
python3 sweep.py ~/Pictures --move-to ~/dupes    # move extra copies aside
python3 -m unittest
```

Files are compared by size, then SHA-256. Nothing is ever deleted; empty files, symlinks
and `.git` folders are ignored.
