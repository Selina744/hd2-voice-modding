# Claude Skills

Skills you can install into Claude Code to drive the HD2 voice modding workflow with a single slash command.

## Available skills

| Skill | Trigger | What it does |
|---|---|---|
| `mod-hd2-voices` | `/mod-hd2-voices` | Full guided workflow — interviews you, researches per-game tools, installs dependencies, runs extraction/matching/conversion/apply, and pauses for confirmation at each irreversible step |

## Installing a skill

Claude Code reads skills from `~/.claude/skills/<skill-name>/SKILL.md`. To install:

```bash
mkdir -p ~/.claude/skills
cp -r skills/mod-hd2-voices ~/.claude/skills/
```

Then restart Claude Code or open a new session. The skill becomes available as `/mod-hd2-voices`.

## Using the skill outside Claude

If you're using a different AI assistant (Cursor, ChatGPT, Gemini, etc.), use the plain prompt version at [`prompts/full_workflow.md`](../prompts/full_workflow.md) instead. It contains the same workflow but as a self-contained prompt you can paste into any chat interface — no Claude-specific machinery required.

The skill format and the plain prompt format are kept in sync intentionally. If you update one, update the other.
