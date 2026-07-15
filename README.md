# spicetify-updater

A lightweight macOS background daemon that watches for Spotify to open and automatically applies any pending [spicetify](https://spicetify.app) updates so your theme and extensions are always in sync without any manual steps.

## How it works

1. The daemon runs silently in the background from login.
2. When Spotify opens, it runs `spicetify update` to check for a new version.
3. **No update available** → nothing happens, Spotify keeps running normally.
4. **Update available** → Spotify is closed, `spicetify apply` patches the app, Spotify relaunches with the update applied.

---

## Requirements

- macOS
- Python 3 (`python3` in PATH)
- [spicetify](https://spicetify.app/docs/getting-started) installed either the native way (`~/.spicetify/spicetify`) or via Homebrew (`/opt/homebrew/bin` or `/usr/local/bin`)

> The binary is auto-detected across native and Homebrew installs, and finally from `PATH`. If yours lives somewhere unusual, set the `SPICETIFY_BIN` constant at the top of `main.py` to its full path.

---

## Installation

Clone or download this repo, then run the installer once:

```bash
bash install.sh
```

That's it. The installer:
- Creates a LaunchAgent plist at `~/Library/LaunchAgents/com.user.spicetify-updater.plist`
- Starts the daemon immediately
- Registers it to start automatically at every login

---

## Uninstall

```bash
bash install.sh remove
```

This stops the daemon and removes the LaunchAgent. Your spicetify configuration is untouched.

---

## Logs

All activity is logged to:

```
~/Library/Logs/spicetify_updater.log
```

Follow it live:

```bash
tail -f ~/Library/Logs/spicetify_updater.log
```

Example output:

```
2026-05-27 14:03:01  INFO     Spicetify updater started (polling every 2s)
2026-05-27 14:05:44  INFO     Spotify opened — checking for spicetify update
2026-05-27 14:05:46  INFO     spicetify is up to date — leaving Spotify running
2026-05-27 15:12:09  INFO     Spotify opened — checking for spicetify update
2026-05-27 15:12:12  INFO     Updated spicetify to v2.x.x
2026-05-27 15:12:13  INFO     Running spicetify apply...
2026-05-27 15:12:15  INFO     Done — Spotify relaunched with spicetify applied
```

---

## Manual run (without installing)

If you just want to run it once without the LaunchAgent:

```bash
python3 main.py
```

Press `Ctrl+C` to stop.

---

## Configuration

All tunables are at the top of `main.py`:

| Constant | Default | Description |
|---|---|---|
| `SPICETIFY_BIN` | `""` (auto-detect) | Explicit path to the spicetify binary; leave empty to auto-detect |
| `POLL_INTERVAL` | `2` | Seconds between process checks |
| `LOG_FILE` | `~/Library/Logs/spicetify_updater.log` | Log file path |
