#!/bin/sh
# Crea il pacchetto Debian/Ubuntu di Rosarium in dist/rosarium_<versione>_all.deb
# Uso:  ./crea_deb.sh
set -e
umask 022

cd "$(dirname "$0")"
APP_ID="io.github.beneretta80.rosarium"
VERSIONE="$(sed -n 's/^VERSIONE = "\(.*\)"/\1/p' rosario.py)"
[ -n "$VERSIONE" ] || { echo "Versione non trovata in rosario.py"; exit 1; }

ROOT="build/deb/rosarium"
rm -rf "$ROOT"
mkdir -p "$ROOT/DEBIAN" "$ROOT/usr/bin" "$ROOT/usr/share/rosarium/images" \
         "$ROOT/usr/share/applications" "$ROOT/usr/share/icons/hicolor/scalable/apps" \
         "$ROOT/usr/share/metainfo" "$ROOT/usr/share/doc/rosarium"

# Programma e dati
install -m644 rosario.py rosario_data.py "$ROOT/usr/share/rosarium/"
install -m644 images/*.jpg "$ROOT/usr/share/rosarium/images/"
printf '#!/bin/sh\nexec python3 /usr/share/rosarium/rosario.py "$@"\n' > "$ROOT/usr/bin/rosarium"
chmod 755 "$ROOT/usr/bin/rosarium"

# Integrazione con il desktop
install -m644 "$APP_ID.desktop" "$ROOT/usr/share/applications/"
install -m644 images/icona.svg "$ROOT/usr/share/icons/hicolor/scalable/apps/$APP_ID.svg"
install -m644 "$APP_ID.metainfo.xml" "$ROOT/usr/share/metainfo/"

# Documentazione
cat > "$ROOT/usr/share/doc/rosarium/copyright" <<EOF
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Rosarium
Source: https://github.com/Beneretta80/rosarium

Files: *
Copyright: 2025-2026 Beneretta80
License: GPL-3.0-or-later
 On Debian systems, the full text of the GNU General Public License
 version 3 can be found in /usr/share/common-licenses/GPL-3.
EOF
printf 'rosarium (%s) unstable; urgency=low\n\n  * Vedi https://github.com/Beneretta80/rosarium/releases\n\n -- Beneretta80 <Beneretta80@users.noreply.github.com>  %s\n' \
    "$VERSIONE" "$(LC_ALL=C date -R)" | gzip -9n > "$ROOT/usr/share/doc/rosarium/changelog.gz"

# Metadati del pacchetto
cat > "$ROOT/DEBIAN/control" <<EOF
Package: rosarium
Version: $VERSIONE
Architecture: all
Section: misc
Priority: optional
Depends: python3 (>= 3.8), python3-gi, gir1.2-gtk-4.0
Installed-Size: $(du -sk "$ROOT/usr" | cut -f1)
Maintainer: Beneretta80 <Beneretta80@users.noreply.github.com>
Homepage: https://github.com/Beneretta80/rosarium
Description: pray the Holy Rosary in Italian and Latin
 Rosarium guides you bead by bead through the Holy Rosary (with the
 mysteries of the day and their Gospel passages), the Chaplet of Mary
 Undoer of Knots, the Divine Mercy Chaplet and the Chaplet of Saint
 Michael the Archangel.
 .
 App per recitare il Santo Rosario e altre coroncine, in italiano e latino.
EOF

mkdir -p dist
DEB="dist/rosarium_${VERSIONE}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$ROOT" "$DEB" >/dev/null
echo "Creato $DEB"
echo "Per installarlo:  sudo apt install ./$DEB"
