# ai-usage

查看 Claude、Codex 和 agy 各额度的使用百分比和本地重置时间。各 CLI 仅提供百分比。agy 分别列出 Gemini 和 Claude/GPT。

需要 Python 3.9 或更高版本及系统时区数据。请先登录各 CLI。

```sh
./install.sh ai-usage
ai-usage
ai-usage --help
```

每次并行查询三个 CLI，每个限时 15 秒。没有重置时间时显示 `-`。部分查询失败时仍显示其他结果。全部成功时退出码为 0，查询失败为 1，参数无效为 2。
