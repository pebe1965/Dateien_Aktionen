#!/usr/bin/env bash
set -e

# Wechsle ins Hauptverzeichnis des Projekts
cd "$(dirname "$0")/.."
PROJECT_DIR="$(pwd)"

echo "=================================================="
echo "🔨 Erstelle Release-Pakete für Dateien_Aktionen"
echo "=================================================="

APP_BUNDLE="$PROJECT_DIR/Dateien_Aktionen.app"
APP_DIR="$APP_BUNDLE/Contents/Resources/app"

# 1. Verzeichnisstruktur sicherstellen
mkdir -p "$APP_BUNDLE/Contents/MacOS"
mkdir -p "$APP_DIR/templates"
mkdir -p "$APP_DIR/bin"

# 2. Anwendungsdateien in das App-Bundle synchronisieren
echo "📦 1. Synchronisiere App-Ressourcen..."
cp "$PROJECT_DIR/gui.py" "$APP_DIR/"
cp "$PROJECT_DIR/config.py" "$APP_DIR/"
cp "$PROJECT_DIR/extractor.py" "$APP_DIR/"
cp "$PROJECT_DIR/classifier.py" "$APP_DIR/"
cp "$PROJECT_DIR/organizer.py" "$APP_DIR/"
cp "$PROJECT_DIR/watcher.py" "$APP_DIR/"
cp "$PROJECT_DIR/backup.py" "$APP_DIR/"
cp "$PROJECT_DIR/speicher.py" "$APP_DIR/"
cp "$PROJECT_DIR/wartung.py" "$APP_DIR/"
cp "$PROJECT_DIR/fotos.py" "$APP_DIR/"
cp "$PROJECT_DIR/updater.py" "$APP_DIR/"
cp "$PROJECT_DIR/Handbuch_Dateien_Aktionen.md" "$APP_DIR/"
cp "$PROJECT_DIR/ai_engine.py" "$APP_DIR/"
cp "$PROJECT_DIR/main.py" "$APP_DIR/"
cp "$PROJECT_DIR/templates/index.html" "$APP_DIR/templates/"
cp "$PROJECT_DIR/templates/index.html" "$APP_DIR/index.html" 2>/dev/null || true

# Native Binaries kopieren
if [ -d "$PROJECT_DIR/bin" ]; then
    cp -R "$PROJECT_DIR/bin/"* "$APP_DIR/bin/" 2>/dev/null || true
    chmod +x "$APP_DIR/bin/"* 2>/dev/null || true
fi

# Icon kopieren
if [ -f "$PROJECT_DIR/resources/AppIcon.icns" ]; then
    mkdir -p "$APP_BUNDLE/Contents/Resources"
    cp "$PROJECT_DIR/resources/AppIcon.icns" "$APP_BUNDLE/Contents/Resources/AppIcon.icns"
fi

# Keine Zugangsdaten ausliefern: Das Bundle wird nicht neu angelegt, sondern
# nur ueberschrieben — eine einmal hineinkopierte .env bliebe sonst fuer immer
# darin und landete in jedem veroeffentlichten DMG.
rm -f "$APP_DIR/.env" "$APP_DIR"/.env.*.local
rm -rf "$APP_DIR/history"/*.json 2>/dev/null || true
if find "$APP_BUNDLE" -name ".env" | grep -q .; then
    echo "❌ Abbruch: Im App-Bundle liegt noch eine .env-Datei."
    exit 1
fi

# macOS erläutert damit die Freigabe für Finder-Aktionen wie „Papierkorb leeren“ und Fotos-Zugriff.
plutil -replace NSAppleEventsUsageDescription -string "Dateien_Aktionen fragt den Finder nach dem Papierkorb und leert ihn auf deine Bestätigung." "$APP_BUNDLE/Contents/Info.plist"
plutil -replace NSPhotoLibraryUsageDescription -string "Dateien_Aktionen liest deine Fotos-Mediathek zum Filtern, Sichern auf externe Medien, Anlegen von Alben und sicheren Löschen." "$APP_BUNDLE/Contents/Info.plist"

# Nativen Fotos-Helfer kompilieren (PhotoKit + CoreLocation Universal 2)
echo "🔨 Kompiliere nativen Fotos-Helfer (PhotoKit + CoreLocation Universal 2)..."
clang -fobjc-arc -framework Foundation -framework Photos -framework CoreLocation -framework AppKit -framework ImageIO -framework UniformTypeIdentifiers -mmacosx-version-min=12.0 -arch arm64 -arch x86_64 -O2 \
    "$PROJECT_DIR/bin/fotos_helfer.m" -o "$APP_DIR/bin/fotos_helfer"
chmod +x "$APP_DIR/bin/fotos_helfer"

# Nativen App-Launcher kompilieren und mit der festen Release-Identität signieren.
echo "🔨 Kompiliere nativen App-Launcher (Cocoa + WebKit Universal 2)..."
clang -fobjc-arc -framework Cocoa -framework WebKit -mmacosx-version-min=12.0 -arch arm64 -arch x86_64 -O2 \
    "$PROJECT_DIR/bin/launcher.m" -o "$APP_BUNDLE/Contents/MacOS/launcher"
chmod +x "$APP_BUNDLE/Contents/MacOS/launcher"
chmod +x "$PROJECT_DIR/Dateien_Aktionen.command"
rm -f "$APP_DIR/bin/"*.m "$APP_DIR/bin/"*.swift 2>/dev/null || true
xattr -cr "$APP_BUNDLE" 2>/dev/null || true
SIGNATUR="Developer ID Application: Peter Berthold (5CJ8KT7GS2)"
for HELFER in "$APP_DIR/bin/icloud_download" "$APP_DIR/bin/vision_ocr" "$APP_DIR/bin/fotos_helfer"; do
    codesign --force --options runtime --timestamp --sign "$SIGNATUR" "$HELFER"
done
codesign --force --options runtime --timestamp --sign "$SIGNATUR" \
    --entitlements "$PROJECT_DIR/scripts/launcher.entitlements" "$APP_BUNDLE"
codesign --verify --deep --strict --all-architectures "$APP_BUNDLE"

# 3. DMG erstellen
echo "💿 2. Erstelle macOS Disk Image (Dateien_Aktionen.dmg)..."
hdiutil detach /Volumes/Dateien_Aktionen 2>/dev/null || true
DMG_STAGING="/tmp/dmg_staging_da_$$"
rm -rf "$DMG_STAGING" "$PROJECT_DIR/Dateien_Aktionen.dmg"
mkdir -p "$DMG_STAGING"

cp -R "$APP_BUNDLE" "$DMG_STAGING/"
ln -s /Applications "$DMG_STAGING/Applications"

hdiutil create -volname "Dateien_Aktionen" -srcfolder "$DMG_STAGING" -ov -format UDZO "$PROJECT_DIR/Dateien_Aktionen.dmg"
rm -rf "$DMG_STAGING"

# 4. ZIP erstellen
echo "🗜️ 3. Erstelle ZIP-Archiv (Dateien_Aktionen.zip)..."
rm -f "$PROJECT_DIR/Dateien_Aktionen.zip"
zip -rq "$PROJECT_DIR/Dateien_Aktionen.zip" Dateien_Aktionen.app

echo "=================================================="
echo "✅ Fertig! Folgende Release-Dateien wurden aktualisiert:"
echo "   🍏 macOS App:     Dateien_Aktionen.app"
echo "   💿 macOS DMG:     Dateien_Aktionen.dmg"
echo "   🗜️ macOS ZIP:     Dateien_Aktionen.zip"
echo "=================================================="
