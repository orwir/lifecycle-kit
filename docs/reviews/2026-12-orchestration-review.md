# lifecycle-kit — Orchestration Review

Parent issue: #92 (implementation in the freshest context). Follows `2026-12-economy-review.md`, whose numbers it extends.
Goal: say whether the kit should move sizeable work out of the main session, let roles run on other models through their command-line tools, and let each repository choose that setup and re-tune it as it grows; how others do it, and what to adopt or change.
Scope: Claude Code transcripts from 2026-11-21 to 2026-12-02 (task sessions: kit 43, murmur 21, kotland 6), the kit at v0.20.0, probes of the Antigravity CLI (`agy` 1.5.21) on this machine, and three research passes (orchestration in coding tools, other model families through their CLIs, process frameworks), whose load-bearing claims were checked against primary sources (§ Verification).

**How to use this file**

- Dollars are the economy review's: API-equivalent at Opus 5.5 list prices, relative weight on a subscription, not a bill.
- The model behind §1–2 counts text at 4 characters a token and leaves out thinking and images, so its dollars run low: it puts murmur's main-session re-read bill at $10.90 a task, where the economy review's token counts give about $20. Read its shares and comparisons, not its dollars.
- A claim from a research pass enters only with its verdict (§ Verification). Savings are estimates until a trial measures them.

---

## Conclusion

**Feasible today, and the kit already holds the pattern.** A reviewer is a role defined by a contract: a packet in, a structured return out, no author context, a guard on what it may do, and a launch list that falls back from a subagent to a pasted session. Generalising that contract to every role (explorer, implementer, reviewer, claim checker) and letting a repository say where each runs and on what model is an extension of what exists, not a rebuild. Claude Code launches subagents with a model and effort per agent, Antigravity with a model tier, and `agy -p` and `claude -p` run headless with JSON output and a JSON schema.

**The prize is fresh context at phase boundaries, not parallel workers.** What *Clarify* reads is 64–71% of what the main session pays to re-read beyond its base, because it enters first and rides every later call. Starting fresh at "go" removes at least 20–28% of that bill (6–8% of a kit task, 13–17% of murmur's), and a second fresh start at the work round adds a little more; the re-read a fresh context pays back is small. Implementation itself is rarely steered: no message from the maintainer between "go" and the review in 52 of 70 task sessions. The two controlled studies found parallel writers no better than one agent at equal cost, and worse on sequential work (V2, V3).

**Other model families pay as reviewers before they pay as writers, and even there it is a trial.** In the one controlled study, a second-family reviewer added to a same-family one caught more planted errors than a second same-family reviewer. That study cannot tell the model's difference from the reviewer's setup. On the kit, where the three lenses overlap on about half their findings, a second family can replace an overlapping lens at no extra launch, so the trial costs close to nothing. The CLI route works but lies about failure: `agy` returned `SUCCESS` with an empty answer, and it has no read-only mode. So the mechanics belong in one `lifecycle` subcommand that validates every return, not in skill prose.

**A setup, not a mode.** Agent OS shipped modes, replaced them with single switches as inflexible, then retired its orchestration as models improved (V9). The shape that lasts is a role table whose defaults are today's behaviour, with independent overrides per role. The settings would choose where a role runs and on what. They could not switch off what the rounds sell: no author context in a reviewer, one writer at a time, and checks against the gate and the diff, never against a worker's summary. Re-tuning is a one-line settings change that `lifecycle` proposes from measured numbers, the economy command #91 already plans.

**Recommended:** run #92 as the first trial, extended to measure the subagent route against a new session; file the role contract and `lifecycle delegate` as one issue, with its first use a second-family work reviewer on the kit; keep exploration at *Clarify* in the main session; no parallel implementers, presets or modes.

---

## 1. Where the main session's cost comes from

The economy review put the main session's re-reading of its own context at 28% of a kit task, 45% of murmur's and 34% of kotland's. This splits that bill by what entered the context, and when.

| | Kit | Murmur | Kotland |
| --- | --- | --- | --- |
| Task sessions | 43 | 21 | 6 |
| Main calls a task (median) / "go" at / work round at | 102 / 32 / 64 | 234 / 76 / 178 | 100 / 26 / 64 |
| Base context's part of the re-read bill (the app's tools, before any work), against the economy review's totals | 33% | 21% | 25% |
| Of the rest, what entered at *Clarify* or before | 71% | 71% | 64% |
| … during implementation | 15% | 24% | 22% |
| … at the work round and after | 14% | 5% | 15% |

What *Clarify* carries forward differs by repository:

- **Murmur:** about two thirds of it is the codebase: code read 20%, shell reads 17%, docs 15%, searches 7%. It is a big codebase read once to plan, then paid for on every later call.
- **The kit:** method text is the largest single part (27%), then its own edits and shell reads; code is 7%. #90's budget already works on that part.

What is not worth offloading for context's sake: test and lint output is 0–1.5% of the carry in every repository, `gh` output 4–6%. A step that takes long is not a step that weighs.

### Is implementation steered?

| | Kit | Murmur | Kotland |
| --- | --- | --- | --- |
| Task sessions with no message from the maintainer between "go" and the review | 32 of 43 | 16 of 21 | 4 of 6 |
| Most messages in one session | 6 | 3 | 7 |

Most of those messages are the "go" itself after a round of answers, a usage-limit resume or a "review now". The real exception is iterative creative work: kotland's art tasks were steered image by image. That work stays where the maintainer is talking, and the setup must allow it.

---

## 2. What each shape would save

Modelled on the same sessions, as a share of the main session's re-read bill, the model's dollars in brackets. Both are lower bounds: the model undercounts what enters the context but not the base, so the shares rise to roughly the second figure when the items are scaled to the economy review's token totals.

| Shape | Kit | Murmur | Kotland | What it costs the maintainer |
| --- | --- | --- | --- | --- |
| S1 — a fresh context continues from the issue after "go" (#92) | 21–30% ($0.62) | 28–37% ($3.14) | 20–33% ($0.56) | a switch, where it is a new session |
| S2 — implementation in one worker; the main session orchestrates | ($0.41) | ($3.01) | ($0.46) | nothing; the worker is out of sight |
| S3 — fresh at "go" and again at the work round | 24–36% ($0.75) | 37–51% ($4.36) | 25–41% ($0.70) | two switches |

- **What a fresh context reads again is small:** the files *Clarify* read that later phases edit without reading them again come to a median of 1K characters on the kit and 19–24K on murmur and kotland, about $0.04–0.15 a task. The issue's plan is the handoff, and the method already lets a cold session continue from it (`task_review.md` § Developer rules).
- **Against the whole task:** S1 is 6–8% of a kit task and 13–17% of a murmur task, S3 7–10% and 17–23%. At the low end that is #92's own estimate ($1 and $4). It is a moderate lever: below the reviewer levers on the kit (#89), the largest single one on murmur.
- **A subagent and a new session differ in two ways the model can price.** The main session starts at 79–90K tokens of base context; a reviewer subagent at 17–31K. If an implementer's base is near a reviewer's, implementation's calls cost about $0.30 a kit task and $1.20 a murmur task less in a subagent. But a subagent's cache lasts 5 minutes against the main session's hour. An implementer resumed after a 7–8-minute review round writes its context again, about $0.75 at 150K tokens. On the kit that cancels S2. A new session keeps the hour, can be talked to, and the maintainer can see it; it does not shrink the base. #92's order (a new session, else a subagent) holds, but only on the second count. The trial should measure both.

---

## 3. How others do it

### What the evidence says (each claim's verdict in § Verification)

- **Delegate by context boundary, not by size.** Workers start fresh and return one summary in every tool the orchestration pass surveyed (Claude Code, Codex, Amp, Roo/Kilo/Cline, opencode, Cursor, Factory, OpenHands; the pass's reading of their docs, unchecked).
- **Parallel writers lose on coupled code.**
  - A week-old preprint found parallel coding subagents 1.2–4.7 points better at 2.6–3.2× the cost, matched or beaten by one agent at equal cost [V2]. It ran one to three runs per setup. On its hard tasks the gain shrank with each model generation.
  - In Google's scaling study every multi-agent variant lost 39–70% on sequential tasks [V3]. Independent agents amplified errors 17.2×, against 4.4× under an orchestrator.
  - Cognition: multi-agent systems work best "when writes stay single-threaded", the helpers adding intelligence rather than actions [V4].
- **Multi-agent runs multiply tokens.**
  - Anthropic's research system used about 15× the tokens of a chat, and token use explained about 80% of the variance [V5].
  - Anthropic says most coding has fewer truly parallel parts than research [V5].
  - Claude Code's agent teams take about 7× a session's tokens, with teammates in plan mode [V6].
- **Scaffolding decays as models improve.** Anthropic's long-running harness dropped its context resets with one model generation and its sprints with the next [V12]. Agent OS retired its orchestration in v3: "frontier models handle this well on their own now" [V9].
- **Clean-context review pays.** Cognition reports its separate reviewer catching about 2 bugs a PR [V4]. Anthropic keeps a separate evaluator because agents praise their own mediocre work [V12]. Its QA passes came to about 8% of one long build, by the article's own table: no benchmark for the kit, whose task is a small change, where review is a larger part by nature.

### What the tools do

| | Worker's context | What returns | Writes, and how writers are kept apart | Model per role |
| --- | --- | --- | --- | --- |
| Claude Code subagents | fresh: its prompt, the task, the repository's instructions | the final message; resumable | per its tools; `isolation: worktree` optional | model and effort per agent |
| Claude Code agent teams (experimental) | full sessions sharing a task list | messages | yes; "own different files" is advice only | yes |
| Codex CLI / cloud | fresh / its own workspace | consolidated answer / a PR | shared sandbox / one workspace per task | model and effort |
| Amp | fresh; Oracle a read-only stronger model; Handoff a new thread from a drafted prompt and file list | findings / a new thread | subagents yes, Oracle no | fixed by Amp |
| Roo Code orchestrator | isolated, nothing inherited | the completion summary only | parent pauses: sequential | per mode |
| opencode, Factory, Cursor | fresh | the final message | per permissions; Cursor worktrees optional | model per agent |
| GitHub Copilot coding agent | repo, issue, instructions | one PR per task | one branch per task | per start |

The common shape: a fresh worker, one summary back, a model per agent; isolation of writers only where the tool makes a worktree or a cloud workspace. (This table and the next are the research passes' reading of each tool's and framework's docs, unchecked beyond § Verification.)

### What process frameworks do

| Framework | Separate contexts | Handoff | How a project scales it |
| --- | --- | --- | --- |
| BMad v7 | a fresh chat per build and review, user-started | ticket tree, per-story plan | routes by scope and by stakes, the smallest recommended |
| GitHub Spec Kit | none: one agent, staged | constitution, spec folder | presets, extensions, local overrides |
| Kiro | sub-agents for gathering and validation | specs, steering files | vibe / quick spec / full spec; steering by file match |
| Agent OS | none since v3 | standards, specs | profiles; modes replaced by booleans in 2.1 [V9] |
| GSD Core | researcher, planner, checker, executor, verifier as subagents | state and plan files | `model_profile` (quality to budget, or inherit) mapped per agent [V11], a quick path |
| Superpowers | a subagent per task with two reviews, or inline with one | design doc, plan | the user picks thorough or cheap |
| OpenSpec | not described | change folder | per-change override above the project's config |

The critiques agree that heavy process does not fit small work: Böckeler on Kiro for a small bug and Eberhardt's 2,577 lines of markdown for one Spec Kit feature (the frameworks pass, unchecked), and the Thoughtworks Radar on context rot from Spec Kit's growing instructions [V10]. The kit has met each already: the micro-task path, the plan round's shape triggers, #90's budget.

What the kit already does better than most of these: a reviewer that is independent by construction and read-only by guard, a handoff that is the issue itself (plan, ticked boxes, `Taken` lines) rather than a file only an agent reads, and settings a command validates. What it lacks: a model per role, any route to another family besides pasting by hand, and a way for a repository to move a role out of the main session.

---

## 4. Other model families through their CLIs

**The route works.** On this machine `agy -p … --output-format json --model … --mode plan` answered in 4.6 seconds:

- It returned `{"status":"SUCCESS","response":…,"conversation_id":…,"usage":{…}}` on a base of 14.6K tokens.
- The conversation id resumes the run, which a second pass needs.
- It offers Gemini 4 models at four reasoning levels and Claude Opus and Sonnet 5.5, `--effort`, `--json-schema`, `--sandbox`, and an ACP server.
- `claude -p` offers the same contract from the other side, so a session in Antigravity can reach Claude the same way.

**Its failures are silent:**

- **Plan mode is not read-only, it is do-nothing.** Asked to write a file, `--mode plan` wrote a plan outside the workspace and stopped. Asked to read a file and run `git --version`, it returned `SUCCESS` with an empty response, exit code 0.
- **Other CLIs fail the same way.** The research pass found that Claude can print an authentication failure as a result and Codex leaves out the structured output on a refusal; neither is verified here.
- **So the kit's tool must judge the payload, never the exit code.** That means validating it against the role's schema. A read-only role needs the tree unchanged afterwards (`git status`), and either the kit's guard (Antigravity's `lifecycle-reviewer` agent with its hook) or a packet that carries what it must read.

**Where a second family pays:**

- **As an added or swapped reviewer, at comparable capability.** In one 2026 study, a same-family review plus a cross-family review caught 56.7% of planted errors, against 42.7% for two same-family reviews [V1]. Three limits come with it:
  - the cross-family reviewer was one model, run with the requirements withheld, and two of those did about as well as the mixed pair, so the gain may come from a different setup as much as from a different family;
  - alone, neither kind scored better than the other;
  - a lightweight cross-family reviewer scored no higher than a same-family one.

  The multi-model pass also cites papers finding that models share wrong answers more often than chance, most within a provider; those are unchecked.
- **On the kit, swap rather than add.** Half of each lens's required findings sit beside another lens's, so making one of the overlapping lenses a second family adds diversity at no extra launch. On murmur, whose lenses find different things, it would be an added launch, to price first.
- **As capacity.** Work run on the Google subscription is not spent from Claude's limits. Within limits both vendors draw:
  - Antigravity permits its unmodified CLI "as a tool or subagent from another harness", and bars using it as "a raw model proxy for an external agent loop" or pooling entitlements [V7]. So `agy` runs as an agent with its own tools, never as a bare model endpoint in a kit loop.
  - Anthropic allows the unmodified binary on one's own subscription and bars third-party developers routing plan credentials on their users' behalf [V8]. Its advertised limits assume "ordinary, individual usage" [V8].
  - So a fan-out is bounded, and each delegated run says which quota it spent.

**What stays out for now:**

- **Implementation on another family.** No evidence the kit could check, and it doubles the toolchains a red gate must be debugged across.
- **Local models.** Qwen3.6-27B reports scores near late-2025 frontier models on its own card and fits one GPU at about 19 GB: vendor numbers, unverified. The runner contract below admits a local CLI without a redesign, so it can wait for one.
- **ACP.** A long-lived protocol the kit would have to implement. One-shot `-p` calls cover a round.

**A repository decides which vendors may see its code.** A client's private repository may allow one vendor only. The default is the session's own vendor, and a second family is opt-in per repository.

---

## 5. The shape recommended

**The method: roles as contracts.** `task_review.md` defines the reviewer's launch, packet, return and guard. The same terms define every role: what it is handed, what it returns, whether it may write, and its tier (the method's effort level, which each adapter maps). Four rules stay rules whatever a repository sets:

- a reviewer has no author context;
- one writer at a time on a tree;
- the orchestrator checks a worker by the gate and the diff, never by its summary;
- the issue is the handoff.

Explorer and implementer join the reviewer and the claim checker as roles; a fix after the round goes to whoever wrote the code.

**The settings: one table, defaults equal to today.**

```toml
[roles.implement]
runs = "session"            # where: main (today) | session | subagent; the adapter falls back down #92's order

[roles.review.base]
runner = "agy"              # a runner below; absent = the session's own assistant

[runners.agy]               # how to call another family's CLI, and what it may see
command = ["agy", "-p", "--output-format", "json", "--model", "gemini-4-hydrogen-high"]
```

The keys are illustrative. The commitments:

- Absent means today's behaviour, so no repository owes an upgrade.
- `lifecycle roles` prints the resolved table, so a skill's text reads one line per role and does not grow with each option (#90's budget).
- A plan may override a role for its own task, the way OpenSpec's per-change setting sits above its project config: a steered art task keeps implementation in the main session.

**The tools: `lifecycle delegate <role> <packet-file>`.** It runs the configured runner and enforces the timeout and the role's schema. For a read-only role it checks `git status` before and after. It keeps the conversation id for a second pass, and its return names the runner, model and quota spent. Standard-library `subprocess`, testable with a fake CLI.

**Tuning from measurements.** #91's command already plans to read the session logs per task. Given the role table, it can say when a setting stops fitting:

- the main session's peak context past a threshold: implementation in a fresh context;
- lens overlap above a half: a second family in place of a lens;
- a lens's yield per launch below the plan round's by some factor: narrow its paths.

`lifecycle doctor` prints it as a note, and the change is one line. That is how a repository moves from simple to complex without re-reading the method.

**Not recommended:**

- **Parallel implementers:** a loss at equal cost on coupled code [V2, V3].
- **An explorer at *Clarify* by default.** Murmur's *Clarify* would carry less, but the plan round is the best buy in the kit and the plan is only as good as the planner's grasp of the code. A murmur-only trial at most, after #92.
- **Presets and modes.** With four repositories, no bundle has been re-derived twice. Agent OS replaced its modes with booleans as "suboptimal and inflexible" [V9]. Revisit when two repositories copy the same overrides.
- **Claude Code's agent teams or workflow scripts for a task:** about 7× the tokens [V6], for work that is sequential.

---

## 6. Decisions for the maintainer

**The method**

**O1.** Roles as contracts, with the four rules that settings cannot turn off (§5)?
- A: yes, in `task_review.md` beside the reviewer's launch, within #90's budget.
- B: only the implementer, inside #92.
- Recommended: A. It is the one home every adapter and setting points to; B leaves the explorer and the CLI runner without one.

**O2.** An explorer at *Clarify*?
- A: no default; a murmur-only trial after #92's numbers.
- B: an option any repository may set now.
- Recommended: A. It trades the plan's quality, the kit's best buy, for a saving S1 mostly captures.

**The `lifecycle` command**

**O3.** Other families through their CLIs?
- A: `lifecycle delegate` and `[runners]`. Its first use is a second-family base reviewer on the kit, replacing an overlapping lens, as a ten-task trial against the economy review's yields. The vendors a repository allows are opt-in.
- B: the same, as an added launch.
- C: later.
- Recommended: A. It is the only use with any evidence behind it, thin as that is (V1). On the kit it costs no extra launch, so the trial is close to free.

**The settings**

**O4.** How a repository chooses its setup?
- A: `[roles]` with defaults equal to today, a per-task override in the plan, and `lifecycle roles` resolving them. Re-tuning is proposed by #91's command.
- B: three presets (light, standard, heavy) with overrides, as GSD does.
- C: the flow stays fixed.
- Recommended: A. B bundles before any bundle has been needed twice.

**Process**

**O5.** The issues?
- A: #92 stays the first trial, extended to measure a subagent against a new session (§2's base and cache counts). One new issue carries O1, O3 and O4 and lands after #92's measurement. #91 gains the tuning notes.
- B: fold everything into #92.
- Recommended: A. #92 measures the largest lever alone; the role table generalises what it proves.

### Decision register

Answered 2026-12-02:

- **O1 A.**
- **O2 A, narrowed to no:** no explorer at *Clarify*, not even a murmur trial. An idea the data does not support is dropped, not kept as an option; §5's "a murmur-only trial at most" is withdrawn.
- **O3 A, its first use moved:** `lifecycle delegate` and `[runners]` are built, but no existing repository takes a second family, the kit included. The first use is a new test project of the maintainer's, so §4's swapped-lens trial on the kit is not run.
- **O4 A, as simple and flexible as possible:** no presets, ever, since a preset is something the kit would have to curate.
- **O5 A, out of the current release:** the new issue waits in Backlog.

---

## Verification

The research passes' load-bearing claims, each checked on its primary source on 2026-12-02. Everything else from the passes is attributed to them where it appears.

| # | Claim | Verdict | What differs | Source |
| --- | --- | --- | --- | --- |
| V1 | Same-family plus cross-family review: 56.7% of planted errors against 42.7% for two same-family (p=.006); F1 alike; a cheap cross-family reviewer added nothing | partly true | The numbers hold (85/150 vs 64/150, Holm-adjusted). The partner was one model with requirements withheld, and the pair is not significantly better than two of those (+4.1 pp, p=.184), so family and setup are not separated. "No different" is not equivalence. The lightweight reviewer scored no higher than same-family; pairing it was never tested. | [arXiv 2610.01471](https://arxiv.org/abs/2610.01471), v2 2026-10-06 |
| V2 | Parallel coding subagents +1.2–4.7 points at 2.6–3.8× cost; a single agent matches them at equal cost; the gain shrinks by generation; fresh-session chains beat one resumed session; 2 build failures against 0 of 38 | partly true | +1.2–4.7 is at 2.6–3.2× on random tasks; 3.8× is another benchmark. The shrinking gain is on 16 hard tasks. Fresh chains lead in the first hour in all six panels and finish clearly ahead in one. 2 of 30 multi-agent runs failed to build. | [arXiv 2611.33893](https://arxiv.org/abs/2611.33893), 2026-11-25 |
| V3 | Multi-agent variants lost 39–70% on sequential tasks; +80.9% on parallelisable ones; errors amplified 17.2× independent against 4.4× orchestrated | partly true | +80.9% is one orchestrated setup on one parallelisable task, not parallel tasks in general. | [Google Research](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/), 2026-01-28 |
| V4 | Writes stay single-threaded, helpers add intelligence not actions; the reviewer finds about 2 bugs a PR, 58% severe | true | — | [Cognition](https://cognition.com/blog/multi-agents-working), 2026-04-22 |
| V5 | About 15× a chat's tokens; token use explains about 80% of variance; coding has fewer parallel parts | true | 80% on BrowseComp; 95% with tool calls and model choice. | [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system), 2025-06-13 |
| V6 | Agent teams use about 7× a session's tokens | partly true | Stated for teammates in plan mode only. | [Claude Code costs](https://code.claude.com/docs/en/costs), undated |
| V7 | `agy -p` permitted as a tool or subagent from another harness | true | The next sentence bars a raw model proxy for an external agent loop, and pooling or reselling entitlements; credentials may not be used inside third-party software. | [Antigravity FAQ](https://antigravity.google/docs/faq.md), undated |
| V8 | Third-party tools may not route through subscription credentials; ordinary individual usage | partly true | The ban is on third-party developers routing on their users' behalf; an end user may run the unmodified binary on their own subscription. "Ordinary, individual usage" qualifies the advertised limits. | [Claude Code legal](https://code.claude.com/docs/en/legal-and-compliance), undated |
| V9 | Agent OS 2.1.0 replaced its modes with booleans as inflexible; 3.0 retired orchestration | true | — | [Agent OS changelog](https://github.com/buildermethods/agent-os/blob/main/CHANGELOG.md), 2025-10-21 and 2026-01-20 |
| V10 | Radar: Spec Kit at Assess; instruction bloat led to context rot; teams moved guidance into skills | partly true | One team moved it, "loading detailed context only when needed". | [Thoughtworks Radar](https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit), 2026-04-15 |
| V11 | GSD `model_profile` mapped per agent; toggles on when absent | partly true | The profile holds; several toggles default to false despite the stated rule. | [GSD Core CONFIGURATION.md](https://github.com/open-gsd/gsd-core/blob/main/docs/CONFIGURATION.md), 2026-11-28 |
| V12 | The evaluator about 8% of a $124.70 run; self-praise; a newer model removed sprints and resets | partly true | 8% is computed from the article's table. Resets went with Opus 4.5, sprints later with Opus 4.6. | [Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps), 2026-03-24 |

---

## Method

- **Sessions:** every main-session transcript in the three repositories' project folders, worktrees included, modified since 2026-11-21, that ran both the clarify and the review skill. Phases follow the economy review: a skill's invocation starts its phase, and the first message from the maintainer after *Clarify* starts *Implement*.
- **Carry:** each item that enters the main context is charged its characters times the API calls after it, until a compaction. Base context is the economy review's (79K kit, 90K murmur, 80K kotland assumed). The scaled figures divide by the economy review's main-session re-read bill (28%, 45% and 34% of $17.33, $44.51 and $18.86) and assume the model undercounts every item by the same factor.
- **S1–S3:** S1 removes the carry of items from before "go" over calls after it, and adds the plan (8K characters) plus a re-read of files *Clarify* read that later phases edit without reading. S2 removes the implementation phase's calls' carry of earlier items and the implementation items' carry into the review, adding a 12K brief and a 3K return. S3 adds the work round as a second boundary.
- **Probes:** `agy` 1.5.21, `gemini-4-neon-low`, in empty scratch folders, with prompts that hold no project data.
- The scripts (`carry.py`, `split.py`, `steer.py`, `agy_ro.py`, `agy_read.py`) and the three research reports were in the session's scratchpad, which does not last. The reports are leads: only § Verification's verdicts enter above.
