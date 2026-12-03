#!/bin/sh
# Installa Rosarium per l'utente corrente (senza pacchetto .deb).
# Uso:  ./installa.sh            installa
#       ./installa.sh --rimuovi  disinstalla
set -e

APP_ID="io.github.beneretta80.rosarium"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$DATA/rosarium"
BIN="$HOME/.local/bin/rosarium"
DESKTOP="$DATA/applications/$APP_ID.desktop"
ICON="$DATA/icons/hicolor/scalable/apps/$APP_ID.svg"

if [ "$1" = "--rimuovi" ]; then
    rm -rf "$DEST" "$BIN" "$DESKTOP" "$ICON"
    echo "Rosarium rimosso."
    exit 0
fi

if ! python3 -c "import gi; gi.require_version('Gtk', '4.0')" 2>/dev/null; then
    echo "Mancano GTK 4 e PyGObject. Su Debian/Ubuntu:"
    echo "  sudo apt install python3-gi gir1.2-gtk-4.0"
    exit 1
fi

mkdir -p "$DEST/images" "$(dirname "$BIN")" "$(dirname "$DESKTOP")" "$(dirname "$ICON")"
cp "$SRC_DIR/rosario.py" "$SRC_DIR/rosario_data.py" "$DEST/"
cp "$SRC_DIR"/images/*.jpg "$DEST/images/"
cp "$SRC_DIR/images/icona.svg" "$ICON"

printf '#!/bin/sh\nexec python3 "%s/rosario.py" "$@"\n' "$DEST" > "$BIN"
chmod +x "$BIN"

sed "s|^Exec=.*|Exec=$BIN|" "$SRC_DIR/$APP_ID.desktop" > "$DESKTOP"

update-desktop-database "$DATA/applications" 2>/dev/null || true
gtk-update-icon-cache -q "$DATA/icons/hicolor" 2>/dev/null || true

echo "Rosarium installato. Cercalo nel menu delle applicazioni"
echo "oppure avvialo con:  $BIN"
