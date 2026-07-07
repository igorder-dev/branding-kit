# NORTHSTAR Brand Agency Harness for Codex

NORTHSTAR is a Codex-run creative agency harness. It turns a new brand request
into a managed client workflow: intake, sourced market research, strategic
territories, visual directions, full branding kit options, critique gates,
PDF brand books, revision loops, and final delivery.

The orchestrator lives in `AGENTS.md`. Specialist agents live in `agents/`.
Codex dispatches those specialists as child agents and keeps every client
project isolated under `projects/{slug}-{YYYYMMDD}/`.

## What This Repo Contains

```text
AGENTS.md                      Orchestrator instructions
agents/                        Specialist prompts
shared/contracts.md            JSON contracts for agent handoff
shared/config/agency-config.json
                               Counts, thresholds, and dispatch command
shared/skills/imagegen/        Codex image generation interface contract
shared/templates/              Fixed brand-book PDF template
shared/scripts/build_pdf.py    HTML-to-PDF renderer
shared/scripts/preflight.py    Harness readiness check
projects/                      Runtime client projects, ignored by Git
```

## Requirements

- OpenAI Codex access.
- Node.js and npm, for the public Codex CLI package.
- Python 3.11 or newer.
- Git.
- Optional for PDF output: `jinja2`, `weasyprint`, `pdf2image`, and Poppler or
  another renderer that `pdf2image` can use.

Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Check the harness:

```powershell
python shared/scripts/preflight.py
```

The dispatch command uses the current npm Codex CLI syntax:

```powershell
npx --yes @openai/codex exec -C <PROJECT_ROOT> --sandbox workspace-write -c approval_policy=never "<PROMPT>"
```

This avoids depending on the WindowsApps desktop bundle, which may expose a
`codex.exe` that cannot be executed directly from PowerShell.

## How To Use

1. Open Codex in this repository root.
2. Ask for a new brand, for example:

```text
Brand my startup: an AI bookkeeping assistant for solo consultants.
```

3. The orchestrator runs Phase 1 intake, writes `01-brief/brief.md` and
   `01-brief/brief.json`, and stops for brief confirmation.
4. After each required checkpoint, reply with the requested selection or
   feedback.

Runtime commands understood by the orchestrator:

- `status` - summarize the active `project.json`.
- `resume {project}` - continue a saved project from its current phase.
- `finalize` or `approve` - move the approved kit to final delivery.

## Workflow

1. Brief and interview.
2. Discovery: market research plus strategy territories.
3. Direction options with moodboards.
4. Branding kit options with design, copy, strategy, and PDF brand books.
5. Refinement loop.
6. Final delivery.

There are three hard client checkpoints: brief confirmation, direction
selection, and kit selection or refinement feedback.

## Quality Gates

- Every specialist deliverable has a `.json` contract file and a readable
  `.md` file.
- Research claims need source URLs or explicit assumption labels.
- Raster visuals must be generated through the Codex imagegen skill/tool and
  verified on disk before being referenced.
- Content and visual critics must both score at least 4.0 out of 5.0 with zero
  blocker findings before client presentation.
- PDF brand books are rendered and proofed page by page before they are shown.

## Public Repo Safety

Generated client projects are ignored by Git through `projects/*`, except the
directory placeholder. Keep credentials in `.env` files; they are ignored.
Do not commit generated client assets unless you intentionally want them public.

## Notes

The image generation interface is intentionally written for Codex agents, not a
shell binary. If a Codex environment does not expose image generation, agents
must retry once, then mark that asset as `generation_failed` instead of creating
broken references.
