# ai-usage

Check the percentage used and local reset time for each Claude, Codex and agy limit. The CLIs report percentages only. agy lists Gemini and Claude/GPT separately.

Use Python 3.9+ with system time zone data. Sign in to each CLI first.

```sh
./install.sh ai-usage
ai-usage
ai-usage --help
```

Each run queries all three CLIs concurrently, allowing 15 seconds each. A missing reset appears as `-`. If a CLI fails, the other results remain visible. Exit codes are 0 for success, 1 for any query failure and 2 for invalid arguments.
