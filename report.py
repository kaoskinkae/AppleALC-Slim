#!/usr/bin/env python3
"""Read-only AppleALC size and pin report. Pass one or more .kext paths."""
from pathlib import Path
import argparse
import plistlib

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("bundles", type=Path, nargs="+")
for bundle in parser.parse_args().bundles:
    binary = bundle / "Contents/MacOS/AppleALC"
    info = bundle / "Contents/Info.plist"
    data = plistlib.loads(info.read_bytes())
    pins = data["IOKitPersonalities"]["as.vit9696.AppleALC"]["HDAConfigDefault"]
    size = sum(f.stat().st_size for f in bundle.rglob("*")
               if f.is_file() and not f.is_symlink())
    print(bundle, data["CFBundleVersion"])
    print(f"AppleALC {binary.stat().st_size} B | Info.plist {info.stat().st_size} B")
    print(f"Total {size} B ({size / 1000:.3f} KB) | {len(pins)} pin entries")
    if len(pins) == 1:
        row = pins[0]
        print(f"CodecID 0x{row['CodecID']:08X} | LayoutID {row['LayoutID']}")
