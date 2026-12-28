from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError

load_dotenv()


class Claim(BaseModel):
    claim: str
    source_urls: list[str] = Field(default_factory=list)
    verification_status: str = "needs_review"


class ShortScript(BaseModel):
    title: str
    hook: str
    narration: str
    on_screen_text: list[str] = Field(default_factory=list)
    estimated_seconds: int = 45
    claims: list[Claim] = Field(default_factory=list)


class VideoPackage(BaseModel):
    date: str
    topic: str
    audience: str
    long_title: str
    long_description: str
    long_script: str
    shorts: list[ShortScript]
    fact_check_notes: list[str] = Field(default_factory=list)
    thumbnail_idea: str
    visual_direction: list[str] = Field(default_factory=list)


def build_prompt() -> str:
    shorts_count = int(os.getenv("SHORTS_PER_DAY", "3"))
    language = os.getenv("CONTENT_LANGUAGE", "Hindi")
    niche = os.getenv("CHANNEL_NICHE", "Science & Facts")
    return f"""
Create a high-quality, original YouTube content package for a {niche} channel.
Language: {language}. Audience: general Indian viewers, accessible and curious.
Return valid JSON only with keys:
date, topic, audience, long_title, long_description, long_script, shorts,
fact_check_notes, thumbnail_idea, visual_direction.
Create one 6-8 minute long-form narration and exactly {shorts_count} distinct
Shorts (30-60 seconds each). Use clear hooks, simple explanations, and no
sensational misinformation. Do not fabricate studies, quotes, statistics, or
source URLs. For every factual claim, include source_urls only when you are
confident the URL is real and directly supports the claim. Otherwise leave
source_urls empty and mark verification_status as "needs_review". Add notes
for any claim that needs independent checking. Avoid medical, financial,
political, or dangerous how-to claims. Do not copy existing videos or scripts.
The JSON must match the schema implied above. Date: {date.today().isoformat()}.
"""


def main() -> None:
    api_key = os.getenv("AI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("AI_API_KEY is missing. Copy .env.example to .env and set it.")

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv("AI_BASE_URL", "https://api.openai.com/v1"),
    )
    model = os.getenv("AI_MODEL", "gpt-4.1-mini")
    response = client.chat.completions.create(
        model=model,
        temperature=0.7,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "You are a careful science explainer and YouTube script editor. Return JSON only.",
            },
            {"role": "user", "content": build_prompt()},
        ],
    )
    raw = response.choices[0].message.content or "{}"
    try:
        package = VideoPackage.model_validate_json(raw)
    except ValidationError as exc:
        raise SystemExit(f"Generated package did not pass validation: {exc}") from exc

    # Do not silently treat missing sources as verified.
    for short in package.shorts:
        for claim in short.claims:
            if not claim.source_urls:
                claim.verification_status = "needs_review"

    out_dir = Path("output") / date.today().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    data: dict[str, Any] = package.model_dump()
    (out_dir / "package.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "package.md").write_text(render_markdown(package), encoding="utf-8")
    print(f"Created review-ready package: {out_dir.resolve()}")
    print("Publishing is disabled. Review all claims and source URLs before production.")


def render_markdown(package: VideoPackage) -> str:
    lines = [
        f"# {package.long_title}",
        f"**Date:** {package.date}",
        f"**Topic:** {package.topic}",
        "",
        "## Long video description",
        package.long_description,
        "",
        "## Long video narration",
        package.long_script,
        "",
        "## Shorts",
    ]
    for index, short in enumerate(package.shorts, 1):
        lines.extend(
            [
                f"### Short {index}: {short.title}",
                f"**Hook:** {short.hook}",
                "",
                short.narration,
                "",
                "**On-screen text:** " + " | ".join(short.on_screen_text),
                f"**Estimated duration:** {short.estimated_seconds}s",
            ]
        )
        for claim in short.claims:
            lines.append(f"- Claim to verify: {claim.claim}")
            if claim.source_urls:
                lines.extend(f"  - Source: {url}" for url in claim.source_urls)
            else:
                lines.append("  - Source: NOT PROVIDED — manual fact-check required")
        lines.append("")
    lines.extend(
        [
            "## Fact-check notes",
            *[f"- {note}" for note in package.fact_check_notes],
            "",
            "## Thumbnail idea",
            package.thumbnail_idea,
            "",
            "## Visual direction",
            *[f"- {item}" for item in package.visual_direction],
            "",
            "> Draft only. Independently verify factual claims and source URLs before publishing.",
        ]
    )
    return "\n".join(lines)


if __name__ == "__main__":
    main()
