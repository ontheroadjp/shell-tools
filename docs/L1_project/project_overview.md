# Project Overview

## What It Is

A curated collection of standalone shell scripts for everyday terminal use, distributed via symlinks and documented via a VitePress site (EN/JA/ZH).

## Tech Stack

| Layer | Technology | Version | Source |
|---|---|---|---|
| Scripts (primary) | Bash / Zsh | system | — |
| Scripts (secondary) | Python 3 | system | — |
| File renaming | AWK / sed | system | `tools/system_utilities/rename/` |
| Docs framework | VitePress | 1.6.4 | `package-lock.json:node_modules/vitepress` |
| Docs runtime | Node.js | 20 (CI), 24.16.0 (local) | `.github/workflows/deploy.yml:node-version`, `mise current` |
| Package manager | npm | — | `.github/workflows/deploy.yml:npm ci` |
| Node runtime mgr | mise | — | `mise current` output |
| Deployment | GitHub Pages | — | `.github/workflows/deploy.yml` |

## Tool Categories

| Category | Directory | Purpose |
|---|---|---|
| system | `tools/system/` | tmux status bar integrations, system info |
| system_utilities | `tools/system_utilities/` | file/text processing, benchmarking, network diagnostics |
| system_monitor | `tools/system_monitor/` | AI usage limits, CPU / LAN / Wi-Fi monitoring and diagnostics |
| utilities | `tools/utilities/` | translation, deduplication, non-installed template archives |
| network | `tools/network/` | link extraction, batch download |
| mini_apps | `tools/mini_apps/` | self-contained apps (weather, calendar, stock, etc.) |
| multimedia | `tools/multimedia/` | ffmpeg wrappers, music duplicate finder |

## Active Tools (as of current HEAD)

Installable commands, as reported by `./install.sh list` (33 entries; command name = script basename without extension):

**system:** colors  
**system_monitor:** cpu-monitor, node-scan (directory `node-scanner/`), wifi-helth-check  
**system_utilities:** bench_command, bench_function, bench_net, bench_zsh, counts, numstats, rename, symlink-checker  
**utilities:** deduplicate, deepl-translater  
**network:** extract_links, list_downloader  
**mini_apps:** calc, dictionary, holiday, quick-memo, stock-jp, timer, today, wareki, weather, worldtime, yubin  
**multimedia:** find_duplicate_music, mp4_to_mp3, mts_to_mp4, webp_to_mp4_gpu, wmv_to_mp4, wmv_to_mp4_vaapi  

Present under `tools/` but **not installable** (no `.sh`/`.zsh`/`.py` extension, so `install.sh:_find_scripts` skips them): `tools/system/battery/battery`, `tools/system/get-ssid/get-ssid`, `tools/system/get-volume/get-volume`, `tools/system/ssid/ssid`. `get-volume` also lacks the executable bit (`-rw-rw-r--`). They are still documented in `README.md` and `docs/tools/`.

Also present, not a command: `tools/utilities/templates/archives/` (`prompt/chat-sammary.md`, `shell/no-sleep.txt`) — plain archive files, no script at depth 3.

## Distribution Model

`install.sh` scans `tools/**/<depth3>/*.{sh,zsh,py}` and creates symlinks in `~/dotfiles/bin` (overridable via `$BIN_DIR`). The installed command name is the script filename without extension (`install.sh:8-9`, `install.sh:16-18`).
