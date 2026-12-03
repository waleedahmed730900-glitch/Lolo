from openai import OpenAI
from config import AI_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL
from prompts.story_prompts import build_story_prompt

def _demo_story(title, genre, theme, premise, language, duration):
    return f"""# {title}

**Genre:** {genre}
**Emotional theme:** {theme}
**Duration target:** {duration} minutes
**Language:** {language}

## Logline
A struggling family discovers that the secret they have protected for years may be the very thing that can either reunite them or tear them apart.

## Story
In a modest neighbourhood of Pakistan, a devoted mother quietly sells her treasured belongings to keep her daughter's education alive. Her son believes she is favouring his sister and begins to pull away from the family.

One evening, a long-hidden letter arrives. It reveals that the mother's sacrifices were not about choosing one child over another; she had made a promise to their late father. The siblings must decide whether to keep blaming each other or finally listen.

The truth comes out during a power outage, when the family gathers around a single emergency lamp. Old accusations turn into painful confessions. The mother admits that silence was her mistake, while the children recognise how easily love can be misunderstood.

The next morning, the siblings take responsibility together. Their circumstances have not magically changed, but they have stopped facing them alone.

## Emotional payoff
The family chooses honesty and solidarity over pride. The ending is hopeful, grounded and earned.

## Production note
This is illustrative demo content. Replace the premise with your own details for a tailored story.
"""

def generate_story(title, genre, theme, premise, language="Roman Urdu", duration=5):
    prompt = build_story_prompt(title, genre, theme, premise, language, duration)
    if AI_PROVIDER == "openai" and OPENAI_API_KEY:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are LOLO, a skilled Pakistani drama story developer. Write original, culturally grounded fiction. Avoid stereotypes and melodramatic shortcuts."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.85,
        )
        return response.choices[0].message.content or "No story was returned."
    return _demo_story(title, genre, theme, premise, language, duration)
