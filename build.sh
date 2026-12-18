#!/bin/sh
# SolOS ISO build. Run on Debian 13 (trixie) as root: sudo ./build.sh
set -e
cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo ./build.sh"; exit 1
fi
if ! command -v lb >/dev/null 2>&1; then
  echo "Installing live-build..."
  apt-get update && apt-get install -y live-build
fi

# Files copied from Windows lose the executable bit - restore it.
chmod +x auto/* config/hooks/normal/*.hook.chroot config/includes.chroot/usr/local/bin/* config/includes.chroot/usr/lib/solos-shield/*.py 2>/dev/null || true
chmod +x config/includes.chroot/etc/skel/Desktop/*.desktop 2>/dev/null || true

# Check that every package in the lists exists (catches renamed packages in seconds)
echo "Checking package names..."
apt-get update -qq >/dev/null 2>&1 || true
MISSING=""
for pkg in $(grep -hv '^\s*#' config/package-lists/*.list.chroot | tr -s ' \t' '\n' | grep -v '^$'); do
  case "$pkg" in firmware-*) continue ;; esac   # non-free-firmware may not be enabled on the build host
  apt-cache madison "$pkg" 2>/dev/null | grep -v backports | grep -q . || MISSING="$MISSING $pkg"
done
if [ -n "$MISSING" ]; then
  echo "ERROR: these packages don't exist in Debian 13:$MISSING"
  echo "Fix config/package-lists/solos.list.chroot and run again."
  exit 1
fi
echo "All packages found."

# SolOS Shield: bake a fresh phishing blocklist into the image
echo "Building Shield blocklist..."
python3 config/includes.chroot/usr/lib/solos-shield/shield_update.py \
  --etc config/includes.chroot/etc/solos \
  --var config/includes.chroot/var/lib/solos-shield --no-reload || echo "WARN: blocklist not built, image will update it on first boot"
rm -rf config/includes.chroot/var/lib/solos-shield/cache

lb clean
lb config
lb build

if ! ls *.iso >/dev/null 2>&1; then
  echo ""
  echo "BUILD FAILED - no ISO was produced. See the end of build.log:"
  tail -n 25 build.log
  exit 1
fi

mkdir -p out
for f in *.iso; do
  [ -f "$f" ] || continue
  mv "$f" "out/SolOS-$(date +%Y%m%d).iso"
done
cd out && sha256sum *.iso > SHA256SUMS
echo "Done: $(pwd)"
ls -lh
