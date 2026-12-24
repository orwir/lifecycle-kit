# lifecycle-kit

How your projects run, from an idea to its releases, kept in one place: the method every repository follows, and the agent skills and command that carry it out. It is orwir's personal kit, built for their own repositories and public so others can read and install it; its issues and pull requests come from orwir alone, and this page speaks to orwir as "you".

- **A plan reviewed before the code.** A task's plan goes into its issue, and a reviewer agent with none of the author's context reads it against the code first.
- **The work reviewed before you read it.** Once the gate is green, a fresh reviewer reads the diff against the plan, joined by a lens reviewer where the diff touches what a person or a model reads, by paths the repository lists. You read one hand-back brief: what changed, what was checked, what is yours to decide.
- **Nothing lands without your word.** The agent lands the task, closes the issue and ships a release only on your go-ahead; until then it keeps the task's work in progress as one commit pushed to the task's own branch, so the work outlives the checkout it was made in.
- **Every repository on one method.** Each reads the guides from the kit installed on this machine, so a release reaches every repository at once. A repository changes for a release only where the release breaks what it holds or fixes a recipe whose old text it still holds, and `UPGRADING.md` says what to change.

## Install

Paste this into your agent — Claude Code, Antigravity or any other — started in the repository:

```text
Put this repository on my lifecycle kit, the GitHub repository
orwir/lifecycle-kit: read its docs/guide.md with gh and follow
"Put a repository on the kit". Commit nothing.
```

The agent:

- stops if the repository is empty: a new project starts from its idea instead, and your ideas home moves the idea into the new repository and runs the method's kickstart, which does this same setup;
- sets the kit up on this machine if it is missing, without your go-ahead: the Claude Code or Antigravity plugin, or a clone on PATH with the agent's skills and your global agent instructions pointed at it;
- turns the kit on in the repository (in Claude Code, you run `/reload-plugins` when it asks; Antigravity enables its plugin globally) and writes its settings from what it finds there, asking you what it cannot tell;
- adds one line to the repository's `AGENTS.md` saying its tasks run by the kit's `task.md`;
- where its tasks run in cloud sessions, adds a GitHub workflow with write access to the repository, which deletes each branch once every commit on it has landed;
- hands you the diff.

Anything else outside the repository, such as a branch on GitHub, waits for your go-ahead.

## A task, end to end

In Claude Code the skills are `/lifecycle:<name>`; in Antigravity, `/<name>`; with another agent, ask for the skill by name ("run the lifecycle kit's clarify skill on issue 12").

1. **Open an issue** with the task's goal and context, in the shape of the kit's [task template](method/issue_template_task.md).
2. **Clarify** (`/lifecycle:clarify <N>` or `/clarify <N>`). The agent writes the plan into the issue, runs the plan round, and hands you the Clarify brief. Answer what it asks and say "go": a question you leave unanswered takes its recommended option.
3. **The work.** The agent builds it and runs the gate.
4. **Review** (`/lifecycle:review <N>` or `/review <N>`). The work round, ending in the hand-back brief.
5. **Answer what it asks, and say "lgtm".** A question you leave unanswered takes its recommended option. The agent makes your answers, then lands it: the commit, the push, a read of the CI the push started, the issue closed, and any gap it found in a guide already filed on the kit. Where that CI is red, the issue stays open until a fix or a re-run turns it green and you say to go on. Landed from a linked worktree, it fast-forwards the primary checkout and deletes the landed branches no checkout holds, and its report ends on what waits for you: how many worktrees have landed, which it removes when you say "remove", and, once the task has landed, ending the session, which the agent does on your word where the app lets it. A veto, or an answer bigger than the brief said, comes back as a new brief that waits for your "lgtm" again.

A change with no issue runs steps 2 and 4 with no number, its plan carried in the briefs; one obvious change with nothing to decide skips both rounds, and its brief says so. An idea that is not a project yet goes to your ideas home, run by the method's `idea_gauntlet.md`. A release runs by the release skill (`/lifecycle:release` or `/release`): it prepares the release, stops with the compare link and CI's reading, and ships the reviewed commit only on your "proceed", by the repository's release workflow or its own ship steps. Its specifics come from the repository's release section: the one its `AGENTS.md` names, else its `CONTRIBUTING.md` section headed "Releasing". When a new release of the kit breaks something a repository holds, or fixes a recipe whose old text it still holds, its `UPGRADING.md` step says what to change, and the release is major.

## More

- [docs/guide.md](docs/guide.md): what the kit keeps in a repository, how it stays current, every setting, and how the kit is built.
- [method/](method/README.md): the guides themselves, from an idea's gauntlet to releases and reviews.
- [AGENTS.md](AGENTS.md): changing the kit itself.
