from core.llm import chat

TASKS = {
    "Explain": "Explain what this code does step by step for a learner. Mention time complexity and anything risky.",
    "Find bugs": "Review this code for bugs and edge cases. List each problem and show a fix.",
    "Add docstrings & comments": "Return the same code with clear docstrings and helpful comments. Do not change behaviour.",
    "Convert language": "Convert this code to {target}. Keep behaviour identical and use idiomatic {target}.",
}


def helper_stream(code, task, target, provider, model=None):
    instr = TASKS[task].format(target=target or "Python")
    messages = [
        {"role": "system", "content": "You are an expert programmer and a patient teacher."},
        {"role": "user", "content": f"{instr}\n\n```\n{code}\n```"},
    ]
    return chat(provider, messages, stream=True, model=model)
