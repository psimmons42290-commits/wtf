import os
from typing import Optional

import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI
from openai import OpenAI
from pydantic import BaseModel


app = FastAPI(title="Website Analyzer API")


class SiteRequest(BaseModel):
    url: str
    question: str = "Summarize this website."


def extract_text_from_url(url: str) -> str:
    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "website-analyzer/1.0"},
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for script in soup(["script", "style"]):
            script.extract()
        return soup.get_text(separator=" ", strip=True)
    except Exception as exc:  # pragma: no cover - exercised via integration behavior
        return f"Error fetching site: {exc}"


def _local_summary(question: str, text: str) -> str:
    if not text:
        return "No content found to summarize."
    truncated = text[:800]
    return (
        f"[local-summary fallback] Question: {question}\n"
        f"Extracted content preview: {truncated}"
    )


def _call_openai(question: str, text: str) -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    client = OpenAI(api_key=api_key)
    prompt = (
        "You are a website analysis bot.\n"
        f"User question: {question}\n"
        "Website content:\n"
        f"{text[:6000]}"
    )

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.choices[0].message.content
        return content.strip() if content else None
    except Exception:
        return None


@app.post("/analyze")
async def analyze_site(req: SiteRequest):
    text = extract_text_from_url(req.url)
    analysis = _call_openai(req.question, text) or _local_summary(req.question, text)

    return {
        "url": req.url,
        "analysis": analysis,
    }
