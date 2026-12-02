import json
from core.llm import chat
from core.notes import list_notes, read_note
from core.rag import smart_search

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_notes",
            "description": "Search the user's saved study notes for a keyword or topic. Returns matching note names with snippets.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "keywords to search for"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "List the file names of all saved study notes.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_quiz",
            "description": "Generate a quiz from one saved note.",
            "parameters": {
                "type": "object",
                "properties": {
                    "note_name": {"type": "string", "description": "file name of the note, from list_notes or search_notes"},
                    "num_questions": {"type": "integer", "description": "number of questions, default 3"},
                },
                "required": ["note_name"],
            },
        },
    },
]

QUIZ_PROMPT = """Write {n} multiple-choice questions based only on the study notes below.
For each question give 4 options (A-D), then the correct answer and a one-line explanation.

NOTES:
{notes}"""


def run_tool(name: str, arguments, provider: str = "ollama", model: str = None) -> str:
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
    except json.JSONDecodeError:
        args = {}

    if name == "list_notes":
        names = [p.name for p in list_notes()]
        return json.dumps(names) if names else "There are no saved notes yet."

    if name == "search_notes":
        results = smart_search(args.get("query", ""))
        return json.dumps(results) if results else "No matching notes found."

    if name == "get_quiz":
        text = read_note(args.get("note_name", ""))
        if text is None:
            return "Note not found. Available notes: " + ", ".join(p.name for p in list_notes())
        n = int(args.get("num_questions") or 3)
        messages = [{"role": "user", "content": QUIZ_PROMPT.format(n=n, notes=text[:6000])}]
        return chat(provider, messages, model=model)

    return f"Unknown tool: {name}"
