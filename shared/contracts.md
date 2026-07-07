# Inter-Agent Data Contracts

All specialist `.json` outputs conform to these shapes. Producers validate before writing (Python, fail loudly); the orchestrator spot-checks at gates. Extra fields allowed; listed fields required unless marked `?`.

Common envelope for all deliverable JSONs:
```json
{
  "contract": "BRIEF|RESEARCH|TERRITORIES|DIRECTION|STRATEGY|DESIGN|VOICE|CRITIQUE",
  "project_id": "slug-YYYYMMDD",
  "agent": "producer-name",
  "created_at": "ISO-8601",
  "data": { ... }
}
```

## BRIEF (`01-brief/brief.json`)
```json
"data": {
  "business": {"description": "", "stage": "idea|launched|rebrand", "category": ""},
  "audience": {"primary": "", "secondary?": "", "geography": [""], "languages": [""]},
  "competitors": [""],
  "differentiation": "",
  "personality_adjectives": [""],
  "naming": {"status": "open|has_candidates|fixed", "candidates": [""], "constraints": [""], "domain_needs": ""},
  "visual": {"likes": [""], "dislikes": [""], "constraints": [""]},
  "channels": [""],
  "success_12mo": "",
  "provenance": {"field_name": "stated|assumption|delegated"}
}
```

## RESEARCH (`02-research/market-research.json`)
```json
"data": {
  "category_conventions": {"visual": [""], "naming_patterns": [""], "tone": [""], "break_vs_keep": ""},
  "competitors": [{"name": "", "positioning": "", "visual_summary": "", "price_tier": "", "exploitable_weakness": "", "source_urls": [""]}],
  "audience_signals": [{"insight": "", "verbatim?": "", "source_url": ""}],
  "naming_landscape": {"collisions": [{"name": "", "who": "", "source_url": ""}], "language_flags": [""], "disclaimer": "preliminary screen, not legal clearance"},
  "whitespace": [{"gap": "", "rationale": ""}],
  "sources": [{"url": "", "type": "primary|secondary", "accessed": "ISO-8601"}]
}
```
Gate: `len(sources) >= 8`.

## TERRITORIES (`03-directions/strategy-territories.json`)
```json
"data": {
  "territories": [{
    "id": "A|B|C",
    "archetype": "safe_strong|sharp_angle|category_break",
    "positioning_statement": "",
    "name_candidates": [{"name": "", "type": "invented|compound|real_word|metaphor", "rationale": "", "collision_flag?": ""}],
    "personality": {"adjectives": ["", "", "", ""], "never": ""},
    "vision_seed": "",
    "rationale": "",
    "risk": ""
  }]
}
```
Gate: exactly 3 territories, ≥ 5 name_candidates each.

## DIRECTION (`03-directions/direction-{X}/direction.json`)
```json
"data": {
  "territory_id": "A",
  "name": {"primary": "", "alternates": ["", ""], "justification": ""},
  "vision_line": "",
  "tagline": {"primary": "", "alternates": ["", ""]},
  "visual": {
    "colors": [{"hex": "", "role": ""}],
    "typography": {"display": {"feel": "", "examples": [""]}, "body": {"feel": "", "examples": [""]}},
    "imagery_style": "",
    "graphic_language": {"motifs": [""], "banned": [""]}
  },
  "moodboard": [{"file": "assets/dir-X-mood-1.png", "intent": "", "status": "ok|generation_failed"}]
}
```

## STRATEGY (`04-kit-options/marketing-strategy.json`)
```json
"data": {
  "segments": [{"name": "", "need": "", "trigger": "", "objection": "", "message": ""}],
  "positioning_statement": "",
  "messaging_matrix": [{"segment": "", "stage": "awareness|consideration|decision", "message": "", "proof": ""}],
  "channel_plan": [{"channel": "", "role": "", "content_pillars": [""]}],
  "launch_plan": {"tease": [""], "launch": [""], "sustain": [""]},
  "kpis": [""]
}
```

## DESIGN (`04-kit-options/option-{N}/design.json`)
```json
"data": {
  "option": 1,
  "logos": [{"id": "a|b|c", "file": "assets/kit1-logo-a.png", "idea": "", "wordmark_spec": "", "clear_space": "", "min_size": "", "status": "ok|generation_failed"}],
  "palette": [{"hex": "", "rgb": "", "role": "", "usage_ratio": ""}],
  "contrast_checks": [{"fg": "", "bg": "", "ratio": 0.0, "wcag_pass": true}],
  "typography": {"display": {"font": "", "weights": [""]}, "body": {"font": "", "weights": [""]}, "scale": {"h1": "", "h2": "", "body": "", "caption": ""}},
  "applied_assets": [{"name": "card|social|hero", "file": "", "status": "ok|generation_failed"}],
  "design_decisions": [{"deviation": "", "reason": ""}]
}
```

## VOICE (`04-kit-options/option-{N}/voice.json`)
```json
"data": {
  "option": 1,
  "vision": "", "mission": "",
  "taglines": [{"text": "", "use_context": "", "primary": true}],
  "voice_principles": [{"principle": "", "do_example": "", "dont_example": ""}],
  "tone_modulation": [{"context": "", "adjustment": ""}],
  "boilerplate": {"w25": "", "w100": ""},
  "sample_copy": [{"channel": "", "text": ""}]
}
```

## CRITIQUE (`critiques/{content|visual}-{scope}-{ts}.json`)
```json
"data": {
  "scope": "directions|kits|revision|final-QA",
  "dimension_scores": [{"dimension": "", "weight": 0.25, "score": 4, "justification": ""}],
  "weighted_score": 4.2,
  "findings": [{"severity": "blocker|major|minor", "location": "", "issue": "", "fix_instruction": ""}],
  "strengths": [""],
  "verdict": "pass|fail"
}
```
Gate: pass requires `weighted_score >= 4.0` AND zero blocker findings.

## ASSET manifest (`assets/manifest.json`, append-only; final copy at `06-final/asset-manifest.json`)
```json
{"assets": [{"file": "", "producer": "designer|creative-director", "phase": "", "prompt_summary": "", "status": "ok|generation_failed|superseded", "superseded_by?": ""}]}
```
