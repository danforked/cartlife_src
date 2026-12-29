#!/bin/bash
# Build "Cart Life.app", a native macOS version of the game, from this source.
#
# Usage: ./build-macos.sh [--clean]
#   --clean   delete previous build output, including the AGS engine, first
#
# Needs: Xcode command line tools, plus `brew install cmake unar`.
# Everything is written to build-macos/. The game source is not modified.
set -euo pipefail

# The engine and tools must come from the same commit, so that they agree on the
# game data format. This is AGS 3.6.4-dev: agsbuild, the command-line game
# builder, is not in 3.6.3 or earlier.
AGS_REPO="https://github.com/adventuregamestudio/ags.git"
AGS_COMMIT="4a385b68a36ae4429915d3998f2b5f2f5cbc1808"

APP_NAME="Cart Life"
BUNDLE_ID="org.cartlife.opensores"
APP_VERSION="0.1"
MIN_MACOS="11.0"
ARCH="$(uname -m)"
SPRITES_SIZE=166135650

ROOT="$(cd "$(dirname "$0")" && pwd)"
GAME_SRC="$ROOT/cartlife"
BUILD="$ROOT/build-macos"
AGS_SRC="$BUILD/ags-src"
AGS_BUILD="$BUILD/ags-build"
AGS_PATCH="$ROOT/macos/ags-object-imports.patch"
SPRITES="$BUILD/sprites/acsprset.spr"
STAGE="$BUILD/stage"
DATA="$BUILD/data"
APP="$BUILD/$APP_NAME.app"

step() { printf '\n==> %s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

case "${1:-}" in
    "") ;;
    --clean) rm -rf "$BUILD" ;;
    *) die "unknown option: $1 (usage: $0 [--clean])" ;;
esac

[ "$(uname -s)" = Darwin ] || die "this script only runs on macOS"
xcode-select -p >/dev/null 2>&1 || die "missing Xcode command line tools: run xcode-select --install"
for tool in git cmake make python3 unar codesign; do
    command -v "$tool" >/dev/null || die "missing $tool (try: brew install cmake unar)"
done
mkdir -p "$BUILD"

# --- AGS engine and tools (slow, so kept between runs) ---
STAMP="$BUILD/ags-built"
STAMP_VALUE="$AGS_COMMIT $ARCH $MIN_MACOS $(shasum "$AGS_PATCH" | cut -d" " -f1)"
if [ "$(cat "$STAMP" 2>/dev/null || true)" != "$STAMP_VALUE" ]; then
    step "Fetching AGS ${AGS_COMMIT:0:10}"
    rm -rf "$AGS_SRC" "$AGS_BUILD"
    git init -q "$AGS_SRC"
    git -C "$AGS_SRC" fetch -q --depth 1 "$AGS_REPO" "$AGS_COMMIT"
    git -C "$AGS_SRC" -c advice.detachedHead=false checkout -q FETCH_HEAD
    git -C "$AGS_SRC" apply "$AGS_PATCH"

    step "Building the AGS engine and tools (log: $BUILD/ags-build.log)"
    {
        cmake -S "$AGS_SRC" -B "$AGS_BUILD" -G "Unix Makefiles" \
            -DCMAKE_BUILD_TYPE=Release \
            -DAGS_BUILD_TOOLS=ON \
            -DCMAKE_OSX_ARCHITECTURES="$ARCH" \
            -DCMAKE_OSX_DEPLOYMENT_TARGET="$MIN_MACOS" \
            -DCMAKE_POLICY_VERSION_MINIMUM=3.5 &&
        make -C "$AGS_BUILD" -j"$(sysctl -n hw.ncpu)"
    } >"$BUILD/ags-build.log" 2>&1 || {
        tail -40 "$BUILD/ags-build.log" >&2
        die "AGS build failed"
    }
    echo "$STAMP_VALUE" >"$STAMP"
fi

# --- Game data ---
if [ "$(stat -f %z "$SPRITES" 2>/dev/null || true)" != "$SPRITES_SIZE" ]; then
    step "Unpacking sprites"
    rm -rf "$BUILD/sprites"
    unar -q -D -o "$BUILD/sprites" "$GAME_SRC/acpsprset_DECOMPRESSME.part1.rar"
    [ "$(stat -f %z "$SPRITES")" = "$SPRITES_SIZE" ] || die "sprite file has the wrong size"
fi

step "Preparing a copy of the project"
rm -rf "$STAGE" "$DATA" "$APP"
mkdir -p "$STAGE" "$DATA"
cp "$GAME_SRC"/*.asc "$GAME_SRC"/*.ash "$GAME_SRC"/*.crm "$GAME_SRC"/*.ttf \
    "$GAME_SRC/sprindex.dat" "$STAGE"
cp -R "$GAME_SRC/AudioCache" "$STAGE"
# A developer may have a newer sprite file, saved by the AGS editor.
if [ -f "$GAME_SRC/acsprset.spr" ]; then
    cp "$GAME_SRC/acsprset.spr" "$STAGE"
else
    ln "$SPRITES" "$STAGE/acsprset.spr"
fi
python3 "$ROOT/macos/upgrade_agf.py" "$GAME_SRC/Game.agf" "$STAGE/Game.agf"

# agsbuild expects all the tools in one directory.
rm -rf "$BUILD/tools" "$BUILD/temp"
mkdir -p "$BUILD/tools" "$BUILD/temp"
for tool in agf2dlgasc agf2dta agfexport agspak crmpak spriteimport trac; do
    ln -s "$AGS_BUILD/Tools/$tool" "$BUILD/tools/$tool"
done
ln -s "$AGS_BUILD/Compiler/agscc" "$BUILD/tools/agscc"

step "Compiling the game (log: $BUILD/game-build.log)"
"$AGS_BUILD/Tools/agsbuild" "$STAGE/Game.agf" "$DATA" \
    --sys-dir "$BUILD/tools" \
    --api-ash "$AGS_SRC/Editor/AGS.Editor/Resources/agsdefns.sh" \
    --temp-dir "$BUILD/temp" --build-release \
    >"$BUILD/game-build.log" 2>&1 || {
    tail -40 "$BUILD/game-build.log" >&2
    die "game build failed"
}

# --- App bundle ---
step "Assembling $APP_NAME.app"
cp -R "$AGS_BUILD/AGS.app" "$APP"
RES="$APP/Contents/Resources"
# The engine's bundle has empty placeholder data files.
rm -f "$RES/game.ags" "$RES/audio.vox" "$RES/speech.vox" "$RES/acsetup.cfg"
cp "$DATA"/* "$RES/"
cp "$ROOT/LICENSE.md" "$RES/Cart Life License.txt"
cp "$AGS_SRC/License.txt" "$RES/AGS License.txt"
cp "$AGS_SRC/Copyright.txt" "$RES/AGS Copyright.txt"

ICONSET="$BUILD/CartLife.iconset"
rm -rf "$ICONSET"
mkdir -p "$ICONSET"
for size in 16 32 128 256 512; do
    sips -s format png -z $size $size "$GAME_SRC/user.ico" \
        --out "$ICONSET/icon_${size}x${size}.png" >/dev/null
    sips -s format png -z $((size * 2)) $((size * 2)) "$GAME_SRC/user.ico" \
        --out "$ICONSET/icon_${size}x${size}@2x.png" >/dev/null
done
iconutil -c icns -o "$RES/CartLife.icns" "$ICONSET"
rm -f "$RES/ags.icns"

PLIST="$APP/Contents/Info.plist"
set_plist() { plutil -replace "$1" "-$2" "$3" "$PLIST"; }
set_plist CFBundleName string "$APP_NAME"
set_plist CFBundleDisplayName string "$APP_NAME"
set_plist CFBundleIdentifier string "$BUNDLE_ID"
set_plist CFBundleIconFile string CartLife.icns
set_plist CFBundleShortVersionString string "$APP_VERSION"
set_plist CFBundleLongVersionString string "$APP_VERSION"
set_plist CFBundleVersion string "$APP_VERSION"
set_plist CFBundleGetInfoString string "Cart Life by Richard Hofmeier"
set_plist NSHumanReadableCopyright string "Copyright (c) 2014 Richard Hofmeier. Runs on Adventure Game Studio."
set_plist LSMinimumSystemVersion string "$MIN_MACOS"
set_plist LSApplicationCategoryType string public.app-category.simulation-games
set_plist NSHighResolutionCapable bool true

# Any later change to the bundle would break the signature.
xattr -cr "$APP"
codesign --force --sign - "$APP"
codesign --verify --strict "$APP"

step "Done: $APP"
