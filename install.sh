#!/usr/bin/env bash
# install.sh — register spicetify-updater as a macOS LaunchAgent
#
# Usage:
#   ./install.sh          install and start the agent
#   ./install.sh remove   stop and remove the agent
# log at ~/Library/Logs/spicetify_updater.log

set -euo pipefail

LABEL="com.user.spicetify-updater"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$(command -v python3)"
MAIN="$SCRIPT_DIR/main.py"
STDOUT_LOG="$HOME/Library/Logs/spicetify_updater.log"
STDERR_LOG="$HOME/Library/Logs/spicetify_updater_error.log"

# ── remove ────────────────────────────────────────────────────────────────────
if [[ "${1:-}" == "remove" ]]; then
    if launchctl list "$LABEL" &>/dev/null; then
        launchctl unload "$PLIST" 2>/dev/null || true
        echo "Stopped $LABEL"
    fi
    rm -f "$PLIST"
    echo "Removed $PLIST"
    exit 0
fi

# ── install ───────────────────────────────────────────────────────────────────
if [[ ! -f "$MAIN" ]]; then
    echo "ERROR: main.py not found at $MAIN" >&2
    exit 1
fi

mkdir -p "$(dirname "$PLIST")"
mkdir -p "$(dirname "$STDOUT_LOG")"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
    "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$LABEL</string>

    <key>ProgramArguments</key>
    <array>
        <string>$PYTHON</string>
        <string>$MAIN</string>
    </array>

    <!-- Start automatically when you log in -->
    <key>RunAtLoad</key>
    <true/>

    <!-- Restart automatically if it crashes -->
    <key>KeepAlive</key>
    <true/>

    <key>StandardOutPath</key>
    <string>$STDOUT_LOG</string>

    <key>StandardErrorPath</key>
    <string>$STDERR_LOG</string>

    <!-- Inherit a sane PATH so spicetify (native or homebrew) is found -->
    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>$HOME/.spicetify:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
        <key>HOME</key>
        <string>$HOME</string>
    </dict>
</dict>
</plist>
EOF

launchctl unload "$PLIST" 2>/dev/null || true
launchctl load -w "$PLIST"

echo ""
echo "✓ Installed and started: $LABEL"
echo "  Plist:  $PLIST"
echo "  Log:    $STDOUT_LOG"
echo ""
echo "The daemon will now start at every login and watch for Spotify."
echo "To remove it later:  bash $SCRIPT_DIR/install.sh remove"
