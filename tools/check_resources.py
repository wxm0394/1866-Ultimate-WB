#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pre-flight check for 1866 Ultimate WB (works with Python 2.7 and 3.x).

Checks that every module resource referenced by module.ini exists, so a fresh clone does not crash
at startup with "Unable to find resource file". Exit code 1 means something is missing.

    python tools/check_resources.py            # check this repo
    python tools/check_resources.py /path/to/Modules/1866_Ultimate_WB
"""
from __future__ import print_function
import os
import re
import sys
from collections import Counter

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
ini_path = os.path.join(ROOT, "module.ini")
res_dir = os.path.join(ROOT, "Resource")

with open(ini_path) as f:
    ini = f.read()

entries = re.findall(r"^\s*(load_resource|load_mod_resource|load_module_resource)\s*=\s*(\S+)", ini, re.M)
have = set()
if os.path.isdir(res_dir):
    have = set(os.path.splitext(n)[0].lower() for n in os.listdir(res_dir) if n.lower().endswith(".brf"))

missing = [name for kind, name in entries
           if kind in ("load_mod_resource", "load_module_resource") and name.lower() not in have]
# load_mod_resource and load_module_resource both read Modules/<mod>/Resource; load_resource reads CommonRes.
_norm = lambda kind: "native" if kind == "load_resource" else "module"
dups = ["%s (%s)" % (name, src) for (src, name), n in Counter((_norm(k), name.lower()) for k, name in entries).items() if n > 1]

ok = True
if missing:
    ok = False
    print("MISSING module resources (add them to Resource/ or remove from module.ini):")
    for name in missing:
        print("  Resource/%s.brf" % name)
if dups:
    print("WARNING: resources loaded more than once in module.ini: " + ", ".join(sorted(dups)))
if not os.path.isdir(os.path.join(ROOT, "Textures")):
    ok = False
    print("MISSING Textures/ (git-ignored in this repo; copy it from the release package).")

print("OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
