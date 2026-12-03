def build_script_prompt(title, story, language, scene_count):
    return f"""Turn the following original story into a production-oriented scene script.

Title: {title}
Language: {language}
Number of scenes: {scene_count}

STORY:
{story}

For every scene include:
1. Scene number and slugline (INT./EXT., location, time).
2. Characters present.
3. Clear visual action and emotional subtext.
4. Dialogue with an explicit speaker name before every line.
5. Performance direction and transitions.
6. A continuity note when needed.

Keep the requested scene count exact. Preserve the story's plot and character motivations. Do not assign dialogue to the wrong speaker. Avoid filler scenes and repetitive dialogue. Make the Pakistani setting specific but natural.
"""
