# quiz-while-i-work

Turn AI wait time into learning time.

When you ask an AI coding agent to do something in a big repo, it spends a while
investigating, tracing, and reasoning while you sit and wait. **quiz-while-i-work**
puts that dead time to use: the agent turns what it just learned about *your* repo
into a short trivia fact or a quick quiz, so you learn the codebase while it works.

And when the agent quizzes you on an assumption it's about to rely on, your answer
becomes an early-warning signal: if you disagree, the agent pauses and re-examines
its plan **before** going down a wrong path - instead of you discovering the wrong
tangent after it's written the code.

It's just a prompt. No engine, no server, no dependencies - a single behavior spec
rendered into whatever customization format your AI assistant reads.

## What it does

- **Learn while you wait** - trivia/quiz cards built from the agent's live investigation of your repo.
- **Catch wrong tangents early** - disagreeing with a quiz answer makes the agent reconsider, not steamroll.
- **Non-intrusive** - only fires at genuine checkpoints (a non-obvious assumption the rest of the work depends on), always skippable, never blocks the task.

## Install

Requires Python 3.8+ (only for the installer; the payload itself is plain markdown).

### One-liner (no clone)

Run from the root of the repo you want to enable it in. Downloads the installer,
fetches the canonical skill over HTTPS, writes the right file, and cleans up after
itself.

```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.sh | sh
```

Pass arguments through the pipe when you need them:

```powershell
# PowerShell: append args after the piped command
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.ps1))) --platform vscode
```

```bash
# sh: use -s -- to forward args
curl -fsSL https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.sh | sh -s -- --platform vscode
```

### Clone, then install

```bash
# from the repo you want to enable it in:
python /path/to/quiz-while-i-work/install.py            # auto-detect your AI tool
```

Or target a specific platform:

```bash
python install.py --platform vscode     # VS Code Copilot Chat
python install.py --platform cursor     # Cursor
python install.py --platform claude     # Claude Code
python install.py --platform copilot    # GitHub Copilot CLI
python install.py --platform agents     # generic AGENTS.md (Codex, Aider, Trae, ...)
python install.py --platform all        # write every format
python install.py --target ../my-repo   # install into another directory
```

Uninstall:

```bash
python install.py --uninstall
```

## What gets written

| Platform  | File | Mechanism |
|-----------|------|-----------|
| `vscode`  | `.github/instructions/quiz-while-you-work.instructions.md` | always-on (`applyTo: "**"`) |
| `cursor`  | `.cursor/rules/quiz-while-you-work.mdc` | always-on (`alwaysApply: true`) |
| `claude`  | `CLAUDE.md` (managed block) | always-on |
| `copilot` | `.github/copilot-instructions.md` (managed block) | always-on |
| `agents`  | `AGENTS.md` (managed block) | always-on (Codex/Aider/Trae/etc.) |

Shared files (`AGENTS.md`, `CLAUDE.md`, `copilot-instructions.md`) are edited via a
marked managed block, so your existing content is preserved and uninstall is clean.

## How it works

Everything lives in one file: [`skill/quiz-while-you-work.md`](skill/quiz-while-you-work.md).
That's the single source of truth for the behavior. The installer reads it and wraps
it in the right frontmatter/markers for each platform. To change the behavior
everywhere, edit that one file and re-run the installer.

There's no runtime component. The AI assistant simply reads the instruction file
every session and follows it - checkpointing at the right moments, quizzing you,
and reconciling your disagreement against its own evidence.

## Team use

Commit the generated files into your repo. Everyone who clones it gets the behavior
automatically - no per-developer setup.

## Tuning

- **Too many/few quizzes?** Just tell the agent in chat ("fewer quizzes" / "trivia only").
  For a permanent change, edit `skill/quiz-while-you-work.md` and re-run the installer.
- **Context cost:** the `vscode` format uses `applyTo: "**"`, which loads on every
  interaction. That's what makes it "just work"; narrow the glob if you want it scoped.

## License

MIT - see [LICENSE](LICENSE).
