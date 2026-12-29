# Specification Summary

## Install System (`install.sh`)

**Script discovery** (`install.sh:_find_scripts`, lines 7-10):
```bash
find "${REPO_ROOT}/tools" -mindepth 3 -maxdepth 3 -type f \
    \( -name "*.sh" -o -name "*.zsh" -o -name "*.py" \)
```

**Installed command name** = basename of script minus extension (`install.sh:_tool_name`).

**Symlink target**: `${BIN_DIR}/${name}` → absolute script path.

**Conflict handling** (`install.sh:_link_one`):
- Already linked to same target → skip
- Linked to different target → re-link (update)
- Exists as non-symlink → error
- Not present → create

**Subcommands** (`install.sh:286-291`): no arg → install all; `list` → table of tool/category; `uninstall [names]` → remove symlinks pointing into this repo; any other arg(s) → install the named tools (looked up by `find tools -name "<name>.{sh,zsh,py}"`, first match, `install.sh:168`).

**Credentials**: `credentials` files at depth 3 are symlinked into `${CONFIG_DIR}/<tool-dir>/credentials` (`CONFIG_DIR` default `${XDG_CONFIG_HOME:-~/.config}/shell-tools`, `install.sh:5`, `:68-95`); missing ones for tools shipping `credentials.example` produce a hint (`install.sh:120-130`).

**Limits**: non-executable scripts are skipped (`install.sh:41-44`); extension-less scripts (`battery`, `get-ssid`, `get-volume`, `ssid`) are never discovered.

## Tool Conventions

### Script header
Each tool starts with `#!/bin/bash` (or `#!/bin/zsh`, `#!/usr/bin/env python3`) and shows usage when called without required arguments.

### `.fnc` files
Zsh function libraries — sourced by the main `.sh` but not installed as standalone commands. Pattern: `tools/<name>/<name>.fnc` loaded in `<name>.sh`.

### `.awk` files
AWK engine files — used with `awk -f <file>`. Not installed. Pattern used in `rename/`.

### `.conf` files
Plain-text rule files for sed-based substitution. Format: `pattern,replacement` per line; `#` for comments. Used in `rename/specific_words.conf`.

## File Renaming (`rename`)

**Location**: `tools/system_utilities/rename/`

**Command**: `rename`

**Default conversions (all on)**: full-width → half-width (AWK engine: `_zen2han.awk`), spaces → underscores (`sed`), `specific_words.conf` substitutions (`sed`).

**Options**:
| Option | Action |
|---|---|
| `--han` | Half-width → full-width instead of the default full → half (AWK engine: `_han2zen.awk`) |
| `--no-zen` | Skip full-width → half-width |
| `--no-space` | Skip spaces → underscores |
| `--no-words` | Skip `specific_words.conf` substitutions |
| `-r` / `--recursive` | Include all subdirectories (default: only entries directly under the given directory) |
| `--dry-run` | Print the planned renames and exit without changing anything |

**Behavior**:
- Accepts file or directory args (relative to the current directory), or stdin paths (one per line)
- A directory expands to its entries (files and directories); only the base name is converted, never the parent path
- Renames deepest entries first; shows a preview, asks `Proceed? [Y/n]`, and uses `mv -n` (existing files are not overwritten)

**AWK engines** (`_zen2han.awk`, `_han2zen.awk`): byte-level UTF-8 scanning; not installed as commands; loaded via `awk -f "$SCRIPT_DIR/_zen2han.awk"`.

## System Monitor Tools (`tools/system_monitor/`)

| Command | Script | Behavior | Requirements |
|---|---|---|---|
| `ai-usage` | `ai-usage/ai-usage.py` | Queries Claude /usage, Codex app-server and agy usage concurrently (15 s each). Shows percentages and local resets, exits 1 on partial or total failure, 2 on invalid arguments. | Python 3.9+, system time zone data, signed-in CLIs |
| `cpu-monitor` | `cpu-monitor/cpu-monitor.sh` | Live CPU usage (`/proc/stat`), frequency, temperature, Turbo status, RAPL power; optional `[interval_seconds]` 0.1–3600, default 1 (`cpu-monitor.sh:8-20`). Uses `lscpu` (`:28`). Linux only | `README.md` of the tool targets a ThinkPad T480s |
| `node-scan` | `node-scanner/node-scan.sh` | LAN discovery: runs `arp-scan` and `nmap -sn` in parallel, merges by IP, resolves hostnames; `-i <iface>`, `--csv` (`node-scan.sh:5-37`, `:74-83`). Needs `sudo` (`:72`) | `ip`, `nmap`, `arp-scan`, `python3` (`:39`) |
| `wifi-helth-check` | `wifi-helth-check/wifi-helth-check.sh` (+ `.fnc`) | Wi-Fi / network diagnostics | see tool README |

## Multimedia Tools (`tools/multimedia/`)

| Command | Script | Behavior |
|---|---|---|
| `mp4_to_mp3` | `movie-converter/mp4_to_mp3.sh` | Checks `ffmpeg` (`:5-10`), converts `.mp4` (case-insensitive) args, or `*.mp4` in cwd when no args, to `.mp3` next to the source with `libmp3lame -q:a 2` (`:31`) |
| `mts_to_mp4` | `movie-converter/mts_to_mp4.sh` | See `docs/L3_implementation/tools/multimedia/movie-converter/mts_to_mp4.sh.md` |
| `wmv_to_mp4` | `movie-converter/wmv_to_mp4.sh` | File or directory arg; skips existing output; `libx264 -crf 18 -preset fast` (`:36`) |
| `wmv_to_mp4_vaapi` | `movie-converter/wmv_to_mp4_vaapi.sh` | Same flow via VAAPI `h264_vaapi -qp 20` on `/dev/dri/renderD128` (`:11`, `:54`); see its L3 doc |
| `webp_to_mp4_gpu` | `movie-converter/webp_to_mp4_gpu.sh` | WebP → MP4 via VAAPI, even-dimension scale (`:50-51`); exits if the VAAPI device is missing (`:23-26`) |
| `find_duplicate_music` | `find_duplicate_music/find_duplicate_music.py` | Hashes (SHA-256, 64 KiB chunks) audio files with extensions mp3/flac/wav/m4a/aac/ogg/alac/aiff to find duplicates (`find_duplicate_music.py:7-17`, `:21-23`, `:30`) |

The `movie-converter/README.md` still documents a script named `safe_mp4_to_mp3.sh`, which does not exist (file list in `tools/multimedia/movie-converter/`).

## Non-command assets

- `tools/utilities/templates/archives/prompt/chat-sammary.md` — prompt template for exporting a chat as Markdown; `shell/no-sleep.txt` — a `systemd-inhibit` snippet. Neither is installed (no script file).
- `tools/utilities/deduplicate/` carries its own `CLAUDE.md` and `docs/` tree; treat as a separate sub-tool scope (`tools/utilities/deduplicate/CLAUDE.md`).

## Data Storage (XDG)

Tools that persist state use XDG Base Directory spec:

| Tool | Variable | Default |
|---|---|---|
| yubin | `XDG_DATA_HOME` / `YUBIN_DATA_DIR` | `~/.local/share/shell-tools/yubin/` |
| quick-memo | `XDG_DATA_HOME` / `QUICK_MEMO_DATA_DIR` | `~/.local/share/shell-tools/quick-memo/` |
| stock-jp | `XDG_DATA_HOME` / `STOCK_SEARCH_DIR` | `~/.local/share/shell-tools/stock-jp/` |
| deepl-translater | `XDG_CONFIG_HOME` | `~/.config/shell-tools/deepl-translater/credentials` |

Source: `README.md:Data Storage`.

## VitePress Documentation Site

**Config**: `docs/.vitepress/config.mts`

**Locales**: EN (root), JA (`/ja/`), ZH (`/zh/`)

**Sidebar arrays**: `toolsSidebarEn`, `toolsSidebarJa`, `toolsSidebarZh` — all three must be updated when tools change.

**Base path**: `/shell-tools/` (`config.mts:base`)

**Build output**: `docs/.vitepress/dist/` (gitignored)

## Unchecked / Unverified

- `calc.py`: uses Python 3 — version requirement unverified
- `bench_net.py`: requires `speedtest-cli` — not confirmed in any requirements file
- `deduplicate.py`: has its own `docs/` subdirectory and `CLAUDE.md` — separate sub-tool scope
- `cpu-monitor`, `node-scan`, `wifi-helth-check`, `find_duplicate_music`, `webp_to_mp4_gpu`, `wmv_to_mp4`: behavior summarized from headers/README only, not executed here (hardware/sudo dependent)
- Whether `get-volume` is intentionally non-executable (`-rw-rw-r--`): unconfirmed; check `git log -- tools/system/get-volume`
