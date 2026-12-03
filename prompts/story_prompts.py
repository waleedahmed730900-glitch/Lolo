def build_story_prompt(title, genre, theme, premise, language, duration):
    return f"""Create an original Pakistani drama story.
Title: {title}
Genre: {genre}
Emotional theme: {theme}
Premise: {premise or 'Develop a fresh, believable premise.'}
Output language: {language}
Target duration: {duration} minutes.

Requirements:
- Ground the setting, family dynamics, dialogue and social details respectfully in contemporary Pakistan.
- Create a compelling opening hook, clear protagonist goal, believable conflict, escalating stakes, emotional turning point and earned ending.
- Give characters individual motivations; avoid cardboard villains and stereotypes.
- Keep continuity coherent and avoid solving serious problems through coincidence.
- Include a logline, character list, 3-act structure, detailed story and final emotional takeaway.
- If Roman Urdu is selected, use natural conversational Roman Urdu; retain commonly used English terms where natural.
- Do not copy existing dramas, films, or copyrighted characters.
"""
