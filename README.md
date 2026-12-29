# Shell Tools

A collection of standalone shell scripts for everyday terminal operations.

## Installation

Create symlinks to `~/dotfiles/bin`:

```bash
./install.sh
```

`~/dotfiles/bin` must be in your `$PATH`. Only scripts named `*.sh`, `*.zsh` or `*.py` are linked; `battery`, `get-ssid`, `get-volume` and `ssid` have no extension and must be linked manually. Run `./install.sh list` to see installable tools.

## Commands

### system

| Script | Description |
|---|---|
| `battery` | tmux status bar: battery level |
| `colors` | Display ANSI color codes and 256-color tables |
| `get-ssid` | tmux status bar: current Wi-Fi SSID |
| `get-volume` | tmux status bar: system volume |
| `ssid` | Display current Wi-Fi SSID |

### system_monitor

| Script | Description |
|---|---|
| `ai-usage` | Claude, Codex and agy usage percentages and local reset times |
| `cpu-monitor` | Live CPU usage, frequency, temperature and power (Linux) |
| `node-scan` | LAN device discovery with arp-scan + nmap (Linux, needs sudo) |
| `wifi-helth-check` | WiFi and network diagnostics |

### system_utilities

| Script | Description |
|---|---|
| `bench_command` | Benchmark execution time of any command |
| `bench_function` | Benchmark execution time of any Zsh function |
| `bench_net` | Measure network download/upload speed via speedtest.net |
| `bench_zsh` | Measure Zsh startup time |
| `rename` | Rename files/directories: convert full/half-width characters, spaces |
| `counts` | Count/analyze files and directories by size or type |
| `numstats` | Basic statistics for a list of numbers |
| `symlink-checker` | Detect and interactively remove broken symlinks |

### utilities

| Script | Description |
|---|---|
| `deduplicate` | Remove duplicate lines or files |
| `deepl-translater` | Translate clipboard text or stdin via DeepL API |

### network

| Script | Description |
|---|---|
| `extract_links` | Extract file links from a web page by extension |
| `list_downloader` | Batch download files from a list of URLs |

### mini_apps

| Script | Description |
|---|---|
| `calc` | Lightweight command-line calculator |
| `dictionary` | Look up words using macOS Dictionary (English ↔ Japanese) |
| `holiday` | List Japanese public holidays |
| `quick-memo` | Quick memo and TODO management |
| `stock-jp` | Look up Japanese stock prices |
| `timer` | Countdown timer with notification |
| `today` | Daily summary (date, weather, world time) |
| `wareki` | Convert between Western and Japanese era years |
| `weather` | Current weather via wttr.in |
| `worldtime` | Display current time in major cities |
| `yubin` | Japanese postal code search |

### multimedia

| Script | Description |
|---|---|
| `mp4_to_mp3` | Convert MP4 files to MP3 using ffmpeg |
| `mts_to_mp4` | Convert MTS files in the current directory to H.265 MP4 using ffmpeg |
| `wmv_to_mp4` | Convert WMV files to MP4 (libx264) |
| `wmv_to_mp4_vaapi` | Convert WMV files to MP4 via VAAPI GPU encoding |
| `webp_to_mp4_gpu` | Convert WebP files to MP4 via VAAPI GPU encoding |
| `find_duplicate_music` | Find duplicate audio files by content hash |

## Usage

Each script shows usage when called without arguments.

```bash
timer 1h30m
weather Tokyo
wareki 2024
calc '(12+3)*4'
counts fatf .
rename ./files                          # rename: full-width → half-width, spaces → _, word rules
rename --dry-run ./files                # preview only
deepl-translater -o JA
```

For zsh, expressions containing parentheses or `*` must be quoted because zsh expands them before running `calc`.
Use one of these approaches:

```zsh
calc '(12/12)/10'
```

Or add a `noglob` alias to `~/.zshrc`:

```zsh
alias calc='noglob calc'
```

## Requirements

- macOS / Linux
- Common: `curl`, `fzf`
- Some tools require: `peco`, `nkf`, `gsed`, `rg`
- bench-suite: `zsh`, `bc`, `python`
- stock-jp: `python3`, `xlrd==1.2.0` (`pip3 install 'xlrd==1.2.0'`)
- deepl-translater: `python3`, `pip install -r requirements.txt`
- multimedia: `ffmpeg` (`*_vaapi` / `webp_to_mp4_gpu`: a VAAPI GPU at `/dev/dri/renderD128`)
- ai-usage: Python 3.9+, system time zone data and signed-in `claude`, `codex`, `agy` CLIs
- node-scan: `arp-scan`, `nmap`, `python3`, `sudo`

## Data Storage

Tools that store data follow the [XDG Base Directory](https://specifications.freedesktop.org/basedir-spec/latest/) spec. If the XDG environment variable is not set, the default path is used.

| Tool | XDG variable | Default path |
|---|---|---|
| `yubin` | `XDG_DATA_HOME` | `~/.local/share/shell-tools/yubin/` |
| `quick-memo` | `XDG_DATA_HOME` | `~/.local/share/shell-tools/quick-memo/` |
| `stock-jp` | `XDG_DATA_HOME` | `~/.local/share/shell-tools/stock-jp/` |
| `deepl-translater` | `XDG_CONFIG_HOME` | `~/.config/shell-tools/deepl-translater/credentials` |

Each data path can also be overridden via its tool-specific environment variable (`YUBIN_DATA_DIR`, `QUICK_MEMO_DATA_DIR`, `STOCK_SEARCH_DIR`).

## Design Principles

- **One tool, one directory** — each script lives at `tools/<category>/<name>/<name>.sh`; the installed command name is the filename without extension (`install.sh:_tool_name`)
- **No shared library** — tools must not import from each other; each ships everything it needs
- **Symlink distribution** — `install.sh` creates symlinks in `~/dotfiles/bin`; no package registry
- **XDG compliance** — tools that write state follow XDG Base Directory spec
- **Docs in sync** — adding/removing a tool updates the script, docs pages (EN/JA/ZH), the sidebar in `docs/.vitepress/config.mts`, and this README together
- **Fail-visible** — scripts show usage when called without required arguments; missing external dependencies are reported as errors, not silently ignored
