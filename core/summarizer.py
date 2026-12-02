from core.llm import chat

SYSTEM_PROMPT = """You are a study assistant. Turn the given text into concise,
well-structured study notes in markdown with:
1. A one-sentence TL;DR
2. Key concepts (bullets)
3. Important terms with one-line definitions
4. Three questions to test understanding
Do not invent facts that are not in the text."""


def summarize(text: str, provider: str = "ollama", stream: bool = False, model: str = None):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Create study notes from this text:\n\n{text}"},
    ]
    return chat(provider, messages, stream=stream, model=model)
