import os
from pathlib import Path
import shutil
import subprocess


def run(*args, **kwargs):
    args = [str(arg) for arg in args]
    executable = shutil.which(args[0])
    if not executable:
        raise RuntimeError(f"Build executable not found: {args[0]}")
    subprocess.run([executable, *args[1:]], check=True, **kwargs)


for directory in ("cadical-rel-3.0.1", "symfpu"):
    dest = Path("subprojects", directory)
    overlays = Path("subprojects/packagefiles", directory.split("-")[0])
    for diff in sorted(overlays.glob("*.patch")):
        run("git", "apply", "--ignore-space-change", diff.resolve(), cwd=dest)
    for path in sorted(overlays.rglob("*")):
        if path.is_file() and path.suffix != ".patch":
            target = dest / path.relative_to(overlays)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)

library = Path(os.environ["LIBRARY_PREFIX"])
os.environ["CC"] = "x86_64-w64-mingw32-gcc.exe"
os.environ["CXX"] = "x86_64-w64-mingw32-g++.exe"
os.environ["PKG_CONFIG_LIBDIR"] = str(library / "lib" / "pkgconfig")
# pkgconf can omit conda's include path from --cflags as a system path;
# the separate MinGW build environment does not search that path by default.
native = Path("conda-native.ini")
headers = Path("gmp-headers").resolve().as_posix().replace("'", "\\'")
include_arg = (library / "include").as_posix().replace("'", "\\'")
link_arg = (library / "lib").as_posix().replace("'", "\\'")
native.write_text(
    "[built-in options]\n"
    f"c_args = ['-I{include_arg}']\ncpp_args = ['-I{include_arg}', '-I{headers}']\n"
    f"c_link_args = ['-L{link_arg}']\ncpp_link_args = ['-L{link_arg}']\n",
    encoding="utf-8",
)
run(
    "meson", "setup", "build", "--prefix", library,
    "--native-file", native,
    "--libdir=lib", "--buildtype=release", "--wrap-mode=nodownload",
    "--default-library=shared", "-Dtesting=disabled", "-Dunit_testing=disabled",
    "-Dmimalloc=disabled",
)
run("meson", "compile", "-C", "build", "-j", os.environ.get("CPU_COUNT", "2"))
run("meson", "install", "-C", "build")
