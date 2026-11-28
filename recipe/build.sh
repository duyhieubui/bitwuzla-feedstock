#!/usr/bin/env bash
set -euxo pipefail

for source_dir in subprojects/cadical-rel-3.0.1 subprojects/symfpu; do
    name=${source_dir##*/}
    name=${name%%-*}
    overlays="subprojects/packagefiles/$name"
    cp -a "$overlays/." "$source_dir/"
    for diff in "$overlays/"*.patch; do
        git -C "$source_dir" apply "$PWD/$diff"
        rm "$source_dir/$(basename "$diff")"
    done
done

meson setup build --prefix="$PREFIX" --libdir=lib --wrap-mode=nodownload \
    --default-library=shared -Dtesting=disabled -Dunit_testing=disabled -Dmimalloc=disabled
meson compile -C build -j "${CPU_COUNT:-2}"
meson install -C build
