# Repository Structure

```
shell-tools/
├── install.sh                  # Symlink manager (install/uninstall/list)
├── package.json                # VitePress docs dependencies only
├── package-lock.json           # npm lockfile (vitepress 1.6.4)
├── README.md                   # Project overview and tool table
├── .github/
│   └── workflows/
│       └── deploy.yml          # Build & deploy docs to GitHub Pages on push to main
├── docs/                       # VitePress documentation site
│   ├── .vitepress/
│   │   └── config.mts          # Sidebar nav for EN/JA/ZH locales — must be updated when tools change
│   ├── .ai/
│   │   └── repo.profile.json   # AI agent configuration (this repo's profile)
│   ├── L0_concept/             # WHY: product concept and policies
│   ├── L1_project/             # WHAT: project overview and structure
│   ├── L2_development/         # HOW: dev operations and consistency checks
│   ├── L3_implementation/      # DETAIL: implementation specification summary
│   ├── tools/                  # English tool docs (one .md per tool)
│   ├── ja/tools/               # Japanese tool docs
│   └── zh/tools/               # Chinese tool docs
├── tests/                      # CLI behavior tests
└── tools/                      # All scripts live here
    ├── system/                 # tmux status bar / system info scripts (4 of 5 lack an extension → not installed)
    ├── system_monitor/         # ai-usage, cpu-monitor, node-scanner (command: node-scan), wifi-helth-check
    ├── system_utilities/       # File, text, benchmark, and symlink utility scripts
    ├── utilities/              # deduplicate (own docs/ + CLAUDE.md), deepl-translater, templates/archives
    ├── network/                # Network tools
    ├── mini_apps/              # Self-contained application scripts
    └── multimedia/             # movie-converter (ffmpeg wrappers), find_duplicate_music
```

## Tool Directory Layout

Every tool follows this exact pattern (enforced by `install.sh:9`):

```
tools/<category>/<tool-name>/
├── <tool-name>.sh      # Main script — becomes the installed command
├── *.fnc               # Optional: shell function library (not installed)
├── *.awk               # Optional: AWK engine files (not installed)
├── *.conf              # Optional: configuration files (not installed)
└── README.md           # Optional: tool-specific documentation
```

The installer (`install.sh:_find_scripts`) picks up `*.sh`, `*.zsh`, and `*.py` files at exactly depth 3. Supporting files at the same depth are not installed.

## Key Files

| File | Purpose |
|---|---|
| `install.sh` | Symlink manager; all tool lifecycle (install/uninstall/list) |
| `docs/.vitepress/config.mts` | VitePress sidebar — must be updated when tools are added/removed/renamed |
| `docs/.ai/repo.profile.json` | AI agent configuration: commands, doc roots, deploy info |
| `.github/workflows/deploy.yml` | CI: Node 20, `npm ci`, `npm run docs:build`, deploy to GitHub Pages |

## Inconsistencies to Resolve

Observed at HEAD on 2026-12-11 (checked by comparing `./install.sh list` with `docs/tools|ja/tools|zh/tools` and `docs/.vitepress/config.mts`):

- Tools with **no docs page in any locale** and no sidebar entry: `calc`, `cpu-monitor`, `node-scan`, `find_duplicate_music`, `deduplicate`. The multimedia scripts (`mp4_to_mp3`, `mts_to_mp4`, `webp_to_mp4_gpu`, `wmv_to_mp4`, `wmv_to_mp4_vaapi`) are covered only by the single `movie-converter` page.
- Orphan pages not in the sidebar: `docs/tools/fix_filename.md`, `docs/tools/text_converter.md` and their `zh/` copies (no `ja/` copy; `ja/tools` has 28 pages vs 30 in `tools/` and `zh/tools`). The tools themselves no longer exist.
- `wifi-helth-check` is listed under "System Utilities" in the sidebar (`config.mts:24`) although the tool moved to `tools/system_monitor/`; `deduplicate` is absent from the sidebar's Utilities group (`config.mts:28-33`).
- `docs/L3_implementation/tools/multimedia/movie-converter/` holds per-file L3 docs for only `mts_to_mp4.sh` and `wmv_to_mp4_vaapi.sh`.
- `docs/L0_concept/policy.md` still names `char-converter/converter.sh` as an example, which does not exist in `tools/`. L0 is user-managed and was not modified; see unconfirmed items in the PR.

These are outside the scope of `/init-docs` (docs/tools pages and sidebar are fixed through `/work` per tool).
