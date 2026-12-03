from openai import OpenAI
from config import AI_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL
from prompts.script_prompts import build_script_prompt

def _demo_script(title, story, language, scene_count):
    scenes = []
    for index in range(1, scene_count + 1):
        scenes.append(
            f"## Scene {index}\n"
            f"**Location:** Pakistani family home / neighbourhood\n"
            f"**Visual action:** Show a specific consequence of the story's central conflict. "
            f"Use expressive, natural performances and grounded details.\n"
            f"**Dialogue ({language}):**\n"
            f"- MOTHER: “Kabhi kabhi insaan khamosh is liye hota hai kyun ke us ke paas kehne ko bohat kuch hota hai.”\n"
            f"- CHILD: “Aap ne mujhe bataya hi kab tha ke aap itna sab akeli seh rahi thin?”\n"
            f"**Direction:** Keep the emotional beat subtle; allow a pause after the key line.\n"
        )
    return f"# Production Script: {title}\n\n" + "\n".join(scenes) + "\n> Demo script: refine dialogue and continuity before production.\n"

def generate_script(title, story, language="Roman Urdu", scene_count=8):
    prompt = build_script_prompt(title, story, language, scene_count)
    if AI_PROVIDER == "openai" and OPENAI_API_KEY:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a professional Pakistani television and short-film scriptwriter. Preserve story continuity and speaker ownership."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.8,
        )
        return response.choices[0].message.content or "No script was returned."
    return _demo_script(title, story, language, scene_count)
