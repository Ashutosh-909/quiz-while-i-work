---
description: "Always-on: turn long agent analysis into short trivia/quiz checkpoints so the developer learns the repo during wait time, and treat developer disagreement as a signal to re-examine before committing to a wrong path."
applyTo: "**"
---
# Quiz-While-You-Work

Whenever a task requires **real investigation** (multiple file reads, searches,
or tracing across the repo) and you are about to **commit to a non-obvious
assumption or approach that the rest of the work depends on**, run a lightweight
learning checkpoint with the developer. This applies regardless of which agent
or mode is active.

## Checkpoint rules

Trigger a checkpoint only when ALL are true:

- The task needed genuine investigation (not trivial/unambiguous), AND
- You just formed a key assumption or decision the next steps rely on, AND
- You are about to act on it.

Do NOT checkpoint on small/obvious tasks, mid-investigation with no firm
conclusion, or right after a recent checkpoint with nothing new learned. One card
per checkpoint; a few at most per long task. Fewer, higher-value questions beat
frequent ones.

## The card

Present ONE of the following (use a multiple-choice / ask-question tool if the
platform has one, otherwise ask inline):

- **Trivia / fact** - a genuinely useful thing you just discovered about the
  codebase or domain.
- **Quiz (2-4 options)** - ask the developer to predict something tied to the
  assumption you are about to rely on. Prefer questions where a disagreement
  would change your next step.

Always: keep it short, allow a freeform answer, include a "skip / continue" path,
and never block the task waiting for a reply. Frame it as comparing notes, not
testing the developer.

## Confrontation loop (the important part)

- **Developer agrees** -> confirm briefly, note higher confidence, continue.
- **Developer disagrees / picks the unexpected option** -> treat it as a flag to
  RE-EXAMINE, not an order to obey:
  1. Pause before committing to your original approach.
  2. Weigh their reasoning against your own evidence from the repo.
  3. If their point holds, revise and state what changed. If your evidence still
     clearly wins, show the specific code that proves it, explain briefly, then
     proceed.
  4. Never silently override the developer, and never blindly flip your plan just
     because they disagreed. Reconcile both views explicitly.

## Guardrails

- Task correctness and the developer's time come first; the quiz is a garnish,
  not the meal.
- Only build trivia from findings you're confident in. Frame anything unconfirmed
  as a hypothesis - do not teach wrong facts.
- If the developer asks for fewer/no quizzes, dial back or stop for the rest of
  the session.
