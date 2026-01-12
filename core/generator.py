import os
import ast
from dotenv import load_dotenv
from google import genai


class GenAIContentGenerator:
    def __init__(self, api_key=None):
        load_dotenv(override=True)

        self.api_key = api_key or os.getenv("GENAI_API_KEY")
        if not self.api_key:
            raise RuntimeError("GENAI_API_KEY is missing.")

        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-2.5-flash"

    def _clean_response(self, text: str) -> str:
        text = text.replace("```python", "").replace("```", "").strip()

        if "topic_details" in text:
            idx = text.find("topic_details")
            eq = text.find("=", idx)
            if eq != -1:
                return text[eq + 1:].strip()

        return text

    def generate(self, topic: str, slides: int) -> dict:
        prompt = f"""
Return ONLY valid Python code.
give me the content for a presentation on the topic: "{topic}".
The presentation should have {slides} slides.
Each slide should have a title and content.
don't include any slide count like "slide 1", "slide 2", etc.

The output should be a Python dictionary with the following structure:
topic_details = {{
    "title": "{topic}",
    "subtitle": "subtitle for {topic}",
    "content_slides": [
        {{
            "title": "Overview",
            "content": [
                "Short clear sentence.",
                "Another readable sentence.",
                "One concise point."
            ]
        }}
    ]
}}

Rules:
- Do not add any * or - before list items.
- ONLY Python code
- Parsable with ast.literal_eval
- No markdown, no explanations
- content must be a list of strings
- Max {slides} items in content_slides
"""

        try:
            resp = self.client.models.generate_content(
                model=self.model,
                contents=prompt  # ✅ ONLY STRING
            )
            print(resp.text)
        except Exception as e:
            msg = str(e).lower()

            if any(k in msg for k in ["api key", "unauthorized", "permission", "denied"]):
                raise RuntimeError("❌ Invalid or missing API key.")

            if any(k in msg for k in ["quota", "limit", "exceeded"]):
                raise RuntimeError("⚠ API quota / limit exhausted.")

            if "network" in msg:
                print("Network error:", e)
                raise RuntimeError("🌐 Network error.")

            raise RuntimeError(f"❌ API error:\n{e}")

        raw = resp.text
        cleaned = self._clean_response(raw)

        try:
            parsed = ast.literal_eval(cleaned)
        except Exception:
            raise RuntimeError(f"❌ Invalid Python returned:\n\n{raw}")

        if (
            not isinstance(parsed, dict)
            or "content_slides" not in parsed
            or not isinstance(parsed["content_slides"], list)
            or not parsed["content_slides"]
        ):
            raise RuntimeError("❌ AI output format invalid or empty.")

        return parsed
