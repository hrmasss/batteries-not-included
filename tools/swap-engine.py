"""Puts the small engine of tools/build-engine.sh into the Android build template, or the stock one back.

swap-engine.py <engine dir> <abi ...>     run by tools/build-android.sh release"""
import os, shutil, sys, zipfile

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
used = here + "/android/build/libs/release/godot-lib.template_release.aar"
stock = here + "/android/stock-release.aar"
engine, abis = sys.argv[1], sys.argv[2:]
ours = {f"jni/{a}/libgodot_android.so": f"{engine}/lib/{a}/libgodot_android.so" for a in abis}

if not os.path.exists(used):
    sys.exit(f"no Android build template at {used}")
if not os.path.exists(stock):
    shutil.copyfile(used, stock)
if not all(os.path.exists(p) for p in ours.values()):
    shutil.copyfile(stock, used)
    print("engine: the stock one (tools/build-engine.sh makes a small one)")
    sys.exit()
with zipfile.ZipFile(stock) as old, zipfile.ZipFile(used, "w", zipfile.ZIP_DEFLATED) as new:
    for f in old.infolist():
        new.writestr(f, open(ours[f.filename], "rb").read() if f.filename in ours else old.read(f))
print("engine: the small one, " + ", ".join(f"{a} {os.path.getsize(p) / 1e6:.0f} MB" for a, p in zip(abis, ours.values())))
