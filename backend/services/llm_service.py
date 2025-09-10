import os
import google.generativeai as genai
from openai import OpenAI

class LLMService:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "gemini")
        self.model = os.getenv("LLM_MODEL", "gemini-1.5-flash")

        if self.provider == "gemini":
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        elif self.provider == "openai":
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def run(self, prompt: str) -> str:
        if self.provider == "gemini":
            response = genai.GenerativeModel(self.model).generate_content(prompt)
            return response.text
        elif self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
