#!/usr/bin/env python3
"""Sanity-check the EFI folder before publishing a release."""

import os
import plistlib
import struct
import sys

CONFIGS = [
    "config.plist",
    "config-SurfacePro4-i3&i5.plist",
    "config-SurfacePro4-i7.plist",
    "config-SurfaceBook.plist",
]

errors = []


def fail(msg):
    errors.append(msg)


def check_configs(oc):
    for fn in CONFIGS:
        path = os.path.join(oc, fn)
        if not os.path.exists(path):
            fail(f"missing config: {fn}")
            continue
        with open(path, "rb") as f:
            p = plistlib.load(f)

        for e in p["Kernel"]["Add"]:
            bp = os.path.join(oc, "Kexts", e["BundlePath"])
            if not os.path.exists(bp):
                fail(f"{fn}: missing kext {e['BundlePath']}")
            elif e.get("ExecutablePath") and not os.path.exists(os.path.join(bp, e["ExecutablePath"])):
                fail(f"{fn}: missing executable {e['BundlePath']}/{e['ExecutablePath']}")
            elif e.get("PlistPath") and not os.path.exists(os.path.join(bp, e["PlistPath"])):
                fail(f"{fn}: missing plist {e['BundlePath']}/{e['PlistPath']}")

        for e in p["ACPI"]["Add"]:
            if not os.path.exists(os.path.join(oc, "ACPI", e["Path"])):
                fail(f"{fn}: missing ACPI {e['Path']}")

        for e in p["UEFI"]["Drivers"]:
            if not os.path.exists(os.path.join(oc, "Drivers", e["Path"])):
                fail(f"{fn}: missing driver {e['Path']}")

        for e in p["Misc"]["Tools"]:
            if not os.path.exists(os.path.join(oc, "Tools", e["Path"])):
                fail(f"{fn}: missing tool {e['Path']}")

        wifi = [e for e in p["Kernel"]["Add"] if e["BundlePath"] == "AirportMarvell.kext"]
        if len(wifi) != 1 or not wifi[0].get("Enabled"):
            fail(f"{fn}: AirportMarvell.kext must have exactly one enabled Kernel->Add entry")
        else:
            e = wifi[0]
            if (e.get("MinKernel"), e.get("MaxKernel")) != ("24.2.0", "24.99.99"):
                fail(f"{fn}: unexpected AirportMarvell kernel range "
                     f"{e.get('MinKernel')}..{e.get('MaxKernel')}")


def check_kext_binary(path):
    """OpenCore resolves _kmod_info from the symbol table; STAB entries confuse older builds."""
    with open(path, "rb") as f:
        d = f.read()
    if d[:4] != b"\xcf\xfa\xed\xfe":
        fail(f"{path}: not a 64-bit Mach-O")
        return
    _, _, _, _, ncmds, _, _, _ = struct.unpack("<IiiIIIII", d[:32])
    off = 32
    symtab = None
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack("<II", d[off:off + 8])
        if cmd == 0x2:
            symtab = struct.unpack("<IIII", d[off + 8:off + 24])
        off += cmdsize
    if symtab is None:
        fail(f"{path}: no LC_SYMTAB")
        return
    symoff, nsyms, _, _ = symtab
    stab = 0
    for i in range(nsyms):
        ntype = d[symoff + i * 16 + 4]
        if ntype & 0xE0:
            stab += 1
    if stab:
        fail(f"{path}: {stab} STAB debug symbols present (AirportMarvell issue #1)")
    else:
        print(f"OK  {os.path.basename(path)}: {nsyms} symbols, 0 STAB")


def main():
    oc = os.path.join("EFI", "OC")
    for required in ["EFI/BOOT/BOOTX64.EFI", "EFI/OC/OpenCore.efi"]:
        if not os.path.exists(required):
            fail(f"missing {required}")

    check_configs(oc)
    check_kext_binary(os.path.join(oc, "Kexts", "AirportMarvell.kext", "Contents", "MacOS", "AirportMarvell"))

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        sys.exit(1)
    print(f"EFI check passed ({len(CONFIGS)} configs)")


if __name__ == "__main__":
    main()
