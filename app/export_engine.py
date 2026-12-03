def make_text_export(title, story, script="", characters=""):
    sections = [f"LOLO — {title}", "=" * (len(title) + 8), "", "STORY", story]
    if characters:
        sections += ["", "CHARACTERS", characters]
    if script:
        sections += ["", "SCRIPT", script]
    return "\n".join(sections).encode("utf-8")

def make_markdown_export(title, story, script="", characters=""):
    parts = [f"# {title}", "## Story", story]
    if characters:
        parts += ["## Characters", characters]
    if script:
        parts += ["## Script", script]
    return "\n\n".join(parts).encode("utf-8")
