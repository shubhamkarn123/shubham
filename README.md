# Science & Facts YouTube Automation

A low-cost, Python-first workflow for creating Hindi science/facts video packages (long-form + Shorts). The first milestone creates **review-ready scripts only**. It does not upload or publish anything.

## Current milestone
- Generate one daily topic package: one long-video script and three Shorts scripts.
- Require source URLs for factual claims and flag claims that need human verification.
- Save outputs locally as Markdown and JSON.
- Keep publishing disabled until the workflow has been tested and explicitly approved.

## Run locally
1. Use Python 3.11+.
2. Copy `.env.example` to `.env` and add an API key for an OpenAI-compatible chat-completions endpoint.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python -m app.generate`

Outputs are written to `output/YYYY-MM-DD/`. Do not commit `.env` or generated private data.

## Configuration
See `.env.example`. Defaults are Hindi (India), faceless narration, science/facts, one long video plus three Shorts. These are editable settings, not locked channel decisions.

## Safety gates
- No automatic public upload in this milestone.
- No invented citations: every factual claim must include source URLs; unverified claims are flagged.
- Do not reuse copyrighted scripts, footage, music, or thumbnails.
- Keep API credentials in environment variables / Render secrets, never in Git.
- Review YouTube's current policies and synthetic/altered-content disclosure requirements before enabling publishing.

## Roadmap
1. Script generation and validation (this repository milestone).
2. Add durable storage and a review dashboard.
3. Add licensed/owned visuals, voice, captions, and video rendering.
4. Test private/unlisted uploads.
5. Enable scheduled public publishing only after a separate approval.
