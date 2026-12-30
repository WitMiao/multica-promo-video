# Claims and assets

Repo sources are `multica-ai/multica` @ `1b98bd1685b32e240451461e9ff953f1fd57f1d9`. External docs were read on 2026-12-29 (PT).

## Claims

| # | Time | Claim in the film | Source |
|---|---|---|---|
| 1 | 0:01 | Claude Code edits code, Codex runs commands/tests, Cursor edits UI code | Claude Code: "reads your codebase, edits files, runs commands" (code.claude.com/docs/en/overview). Codex: "coding agent from OpenAI that runs locally on your computer" (github.com/openai/codex README). Cursor Agent is a supported tool in `providers.zh.mdx` |
| 2 | 0:07 | More agents, more window switching, the same background repeated to each | `README.zh.md` "Multica 是什么". The film says it is repeated across windows; it does not say Claude Code or Codex lack memory |
| 3 | 0:23 | "研发团队的 Agent 工作台" / "The team workspace for your coding agents" | Taglines in `README.zh.md` and `README.md` |
| 4 | 0:25 | People and agents share one workspace | `team-agent-pool.zh.mdx`: "成员和智能体处理的是同一批任务" |
| 5 | 0:29 | Assign an issue to an agent like a colleague | `README.zh.md` "分配任务"; `assigning-issues.zh.mdx` |
| 6 | 0:33 | The agent picks it up and runs on a computer you connect | `daemon-runtimes.zh.mdx`: "连接上来的电脑负责执行" |
| 7 | 0:37 | Every step is on record | `README.zh.md` "执行日志": "每次工具调用、命令和报错都带时间戳，可以完整回放" |
| 8 | 0:40 | The result returns to the same issue and waits for review | `assigning-issues.zh.mdx`: delivery moves it to 审核中; `README.zh.md` "人来验收" |
| 9 | 0:44 | You decide what ships | `README.zh.md`: "上不上线你说了算"; `squads.zh.mdx`: "`done` 留给人工确认或既有集成" |
| 10 | 0:48 | Squads: a leader agent assigns work to agents and people | `squads.zh.mdx` |
| 11 | 0:52 | Skills are reusable by several agents | `skills.zh.mdx`: "可以添加给多名智能体" |
| 12 | 0:57 | Autopilots run on a schedule or webhook | `autopilots.zh.mdx` |
| 13 | 1:01 | 31 coding tools | `providers.zh.mdx`: "Multica 支持 31 款 AI 编程工具"; the 31 tiles are the 31 rows of its table |
| 14 | 1:04 | Self-host with Docker Compose or Helm | `README.zh.md` "整套自托管"; `SELF_HOSTING.md` |
| 15 | 1:13 | Claude Code and Codex: the agents that do the work; one session; their own vendor's agent | code.claude.com/docs/en/overview and /agent-teams ("Separate Claude Code instances"); github.com/openai/codex README |
| 16 | 1:16 | Multica: an issue on a board; 31 tools mixed; assign, follow, review | `compare/worktree-managers.mdx`: "An issue on a shared board"; rows 5-8 and 13 |
| 17 | 1:20 | Not a replacement; works with them | `providers.zh.mdx`: "它不替代你在用的工具" |
| 18 | 1:28 | "让人和智能体，作为一支团队交付" | `README.zh.md`: "让人和 AI 智能体作为一支团队共同交付" |

Deliberately not claimed: that Claude Code or Codex lack memory, resume, skills, scheduling, Slack/Linear integration or parallel agents. Their official docs describe these.

## Assets

| Asset | Origin | License |
|---|---|---|
| Music and sound effects | Original, synthesised by `audio/score_music.py`; no samples | Own work |
| Narration | Qwen3-TTS-12Hz-1.7B-CustomVoice, preset voice "serena", run locally (`mlx-community/...-CustomVoice-bf16`) | Apache-2.0 |
| Noto Sans SC, Inter, JetBrains Mono | google/fonts | SIL OFL 1.1 (texts in `assets/fonts`) |
| three.js 0.180.0 | npm | MIT (`src/vendor/three-LICENSE`) |
| Multica wordmark and mark | `docs/assets/logo-light.svg`, `favicon.svg` in the repo | Multica brand, geometry unmodified; the 3D extrusion is this film's rendering |
| Coding tool logos | `packages/views/runtimes/components/provider-logo.tsx` in the repo | Trademarks of their owners, used only to identify the tools, as the product UI does |
| UI, issues, people, file names, numbers | Rebuilt for the film; all fictional ("NOV-27", 小夏, 阿野, 小满) | Own work |

The only real-world address shown is the product's public site, `multica.ai`.
