# imagegen Skill Interface

This harness runs inside Codex. Agents do not call a fake local `imagegen`
binary. When a deliverable requests an image, the agent must use the Codex
`imagegen` skill/tool available in the running Codex environment, then save the
generated raster file to the exact path required by the dispatch payload.

## Invocation

1. Build a precise prompt from the active brief, strategy, palette, and visual
   direction.
2. Invoke the Codex imagegen skill/tool for a PNG raster image.
3. Save or copy the resulting image to the requested absolute output path.
4. Verify the file exists on disk before referencing it:

```powershell
Test-Path -LiteralPath "{ABSOLUTE_OUTPUT_PATH}.png"
```

or:

```bash
ls "{ABSOLUTE_OUTPUT_PATH}.png"
```

If the tool returns a file in another location, copy that file into the
requested `projects/{id}/assets/` path and verify the copied file.

## Contract

| Aspect | Requirement |
|--------|-------------|
| Output | PNG written to the exact requested output path; caller verifies the file after every generation |
| Aspect ratios | 1:1 for logos/social, 16:9 for hero/mood atmosphere, 3:2 for moodboards, 9:16 for stories |
| Reference image | Optional; used in refinement rounds to preserve an approved image's character |
| Failure | Tool error or missing file equals failure. Retry once with a simpler prompt, then record `status: "generation_failed"` in JSON. Never fake success. |
| Concurrency | Max 2 simultaneous generations, from `shared/config/agency-config.json` |

## Prompting Rules

1. Include palette hexes, two or three personality adjectives, imagery style,
   composition, and relevant category context.
2. Never request legible text or lettering in logos or mockups. Generated type
   is unreliable. Logos are generated as marks; wordmark treatment is written
   as a spec.
3. Default logo prompt shape:

```text
minimalist flat vector logo mark, {concept}, {adjectives}, {hex} on white, centered, no text, no gradient
```

4. Simplified retry pattern: drop style modifiers first, keep subject, palette,
   and intended use.
5. Log every prompt summary in `assets/manifest.json`.

## Naming Convention

- `assets/dir-{X}-mood-{n}.png`
- `assets/kit{N}-logo-{a|b|c}.png`
- `assets/kit{N}-app-{card|social|hero}.png`
- Revisions append `-r{K}`.
