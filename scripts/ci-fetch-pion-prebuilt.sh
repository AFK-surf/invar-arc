#!/usr/bin/env bash
# Fetch and SHA-256-verify the prebuilt AFK-surf/pion toolchain tarball from
# ci-toolchains-<first-hex-char> releases into <dest>/{out,std} (std beside
# out/ is where pionc locates the standard library: <pionc dir>/../std).
# Fails open (hit=false, exit 0) on missing release, network error, or checksum
# mismatch so CI falls back to source bootstrap.
#
# Usage: PION_SHA=<40-hex> bash scripts/ci-fetch-pion-prebuilt.sh <darwin-arm64|linux-x86_64> [dest_dir]
set -uo pipefail

PLAT="${1:-}"
DEST="${2:-$HOME/.cache/pion-toolchain}"
SHA="${PION_SHA:-}"

finish() {
  local hit="$1"
  if [ -n "${GITHUB_OUTPUT:-}" ]; then
    echo "hit=${hit}" >> "$GITHUB_OUTPUT"
  fi
  exit 0
}

case "$PLAT" in
  darwin-arm64|linux-x86_64) ;;
  *)
    echo "pion-prebuilt: unsupported platform '${PLAT}'; falling back to bootstrap" >&2
    finish false
    ;;
esac

case "$SHA" in
  ????????????????????????????????????????) ;;
  *)
    echo "pion-prebuilt: invalid PION_SHA '${SHA}'; falling back to bootstrap" >&2
    finish false
    ;;
esac

if ! printf '%s' "$SHA" | grep -Eq '^[0-9a-fA-F]{40}$'; then
  echo "pion-prebuilt: invalid PION_SHA '${SHA}'; falling back to bootstrap" >&2
  finish false
fi

SHA_LOWER="$(printf '%s' "$SHA" | tr 'A-F' 'a-f')"
SHARD="$(printf '%s' "$SHA_LOWER" | cut -c1)"
BASE="https://github.com/AFK-surf/pion/releases/download/ci-toolchains-${SHARD}/pion-${SHA_LOWER}-${PLAT}.tar.gz"

TMP="$(mktemp -d)" || {
  echo "pion-prebuilt: mktemp -d failed; falling back to bootstrap" >&2
  finish false
}
trap 'rm -rf "$TMP"' EXIT

if ! curl -fsSL --retry 1 --retry-delay 1 --connect-timeout 4 --max-time 8 "${BASE}.sha256" -o "$TMP/pion.tar.gz.sha256"; then
  echo "pion-prebuilt: ${BASE}.sha256 unavailable; falling back to bootstrap" >&2
  finish false
fi

WANT_HASH="$(awk 'NR==1 {print tolower($1)}' "$TMP/pion.tar.gz.sha256")"
if ! printf '%s' "$WANT_HASH" | grep -Eq '^[0-9a-f]{64}$'; then
  echo "pion-prebuilt: malformed .sha256 file; falling back to bootstrap" >&2
  finish false
fi

if ! curl -fsSL --retry 1 --retry-delay 1 --connect-timeout 4 --max-time 25 "${BASE}" -o "$TMP/pion.tar.gz"; then
  echo "pion-prebuilt: ${BASE} download failed; falling back to bootstrap" >&2
  finish false
fi

if command -v shasum >/dev/null 2>&1; then
  GOT_HASH="$(shasum -a 256 "$TMP/pion.tar.gz" | awk '{print tolower($1)}')"
elif command -v sha256sum >/dev/null 2>&1; then
  GOT_HASH="$(sha256sum "$TMP/pion.tar.gz" | awk '{print tolower($1)}')"
else
  echo "pion-prebuilt: neither shasum nor sha256sum found; falling back to bootstrap" >&2
  finish false
fi

if [ "$GOT_HASH" != "$WANT_HASH" ]; then
  echo "pion-prebuilt: SHA-256 mismatch (want=${WANT_HASH}, got=${GOT_HASH}); falling back to bootstrap" >&2
  finish false
fi

mkdir -p "$TMP/unpack"
if ! tar -xzf "$TMP/pion.tar.gz" -C "$TMP/unpack"; then
  echo "pion-prebuilt: tar extract failed; falling back to bootstrap" >&2
  finish false
fi

ROOT=""
if [ -f "$TMP/unpack/bin/pionc" ]; then
  ROOT="$TMP/unpack"
else
  for d in "$TMP/unpack"/*; do
    if [ -d "$d" ] && [ -f "$d/bin/pionc" ]; then
      ROOT="$d"
      break
    fi
  done
fi

if [ -z "$ROOT" ]; then
  echo "pion-prebuilt: bin/pionc not found in tarball; falling back to bootstrap" >&2
  finish false
fi

for rel in "bin/pionc" "bin/qbe" "lib/libpionrt.a" "share/pion/std/json/pion.toml"; do
  if [ ! -f "$ROOT/$rel" ]; then
    echo "pion-prebuilt: missing required artifact '${rel}' in tarball; falling back to bootstrap" >&2
    finish false
  fi
done

fail_install() {
  echo "pion-prebuilt: $1; cleaning partial ${DEST}/{out,std} and falling back to bootstrap" >&2
  rm -rf "$DEST/out" "$DEST/std"
  finish false
}

mkdir -p "$DEST/out" || fail_install "mkdir $DEST/out failed"
cp -f "$ROOT/bin/pionc" "$DEST/out/pionc" || fail_install "copy pionc failed"
cp -f "$ROOT/bin/qbe" "$DEST/out/qbe" || fail_install "copy qbe failed"
chmod +x "$DEST/out/pionc" "$DEST/out/qbe" || fail_install "chmod +x pionc/qbe failed"
cp -f "$ROOT/lib/libpionrt.a" "$DEST/out/libpionrt.a" || fail_install "copy libpionrt.a failed"
for opt in "lib/libpionrt_cli.a" "lib/libpionrt_simd.a"; do
  if [ -f "$ROOT/$opt" ]; then
    cp -f "$ROOT/$opt" "$DEST/out/$(basename "$opt")" || fail_install "copy $opt failed"
  fi
done
rm -rf "$DEST/std" || fail_install "remove stale $DEST/std failed"
cp -R "$ROOT/share/pion/std" "$DEST/std" || fail_install "copy std failed"

for dst in "$DEST/out/pionc" "$DEST/out/qbe" "$DEST/out/libpionrt.a" "$DEST/std/json/pion.toml"; do
  if [ ! -s "$dst" ]; then
    fail_install "installed artifact '${dst}' missing or empty"
  fi
done

echo "pion-prebuilt: installed ${PLAT} ${SHA_LOWER} into ${DEST}"
"$DEST/out/pionc" --version || fail_install "pionc --version failed"
finish true
