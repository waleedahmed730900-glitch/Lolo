import streamlit as st

from app.story_engine import generate_story
from app.script_engine import generate_script
from app.character_engine import build_character_profiles
from app.database import (
    initialize_database, save_project, list_projects,
    get_project, delete_project,
)
from app.export_engine import make_markdown_export
from config import APP_VERSION, OPENAI_API_KEY


def _init_state():
    defaults = {
        "story": "", "script": "", "characters": "",
        "title": "Untitled Pakistani Drama", "genre": "Family Drama",
        "language": "Roman Urdu",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
    :root { --ink:#111216; --panel:#191a20; --panel2:#202129; --line:#30313a;
            --muted:#a5a6b0; --gold:#d6b477; --cream:#f3eee5; }
    .stApp { background: radial-gradient(ellipse at 75% -10%, #352a25 0%, #17171b 38%, #101115 78%); color:var(--cream); }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    [data-testid="stHeader"] { background:rgba(16,17,21,.82); }
    [data-testid="stSidebar"] { background:#14151a; border-right:1px solid #2b2c33; }
    [data-testid="stSidebar"] > div { padding-top:1.4rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#a5a6b0; }
    h1,h2,h3 { color:#f3eee5 !important; letter-spacing:-.035em; }
    h1 { font-family:'Playfair Display',serif !important; font-size:2.55rem !important; }
    h2 { font-family:'Playfair Display',serif !important; font-size:1.8rem !important; }
    p, label, .stCaption { color:#c7c4bd; }
    [data-testid="stMetric"] { background:#1b1c22; border:1px solid #30313a; padding:17px 18px; border-radius:14px; }
    [data-testid="stMetricLabel"] { color:#aaa9a4 !important; }
    [data-testid="stMetricValue"] { color:#f3eee5 !important; }
    .lolo-brand { font-family:'Playfair Display',serif; font-size:2.1rem; color:#e1c18b; letter-spacing:.08em; font-weight:700; }
    .lolo-kicker { color:#aaa39a; font-size:.68rem; letter-spacing:.19em; text-transform:uppercase; margin-top:-5px; }
    .hero { background:linear-gradient(115deg,rgba(214,180,119,.15),rgba(255,255,255,.025)); border:1px solid #494034; border-radius:20px; padding:28px 30px; margin:8px 0 22px; }
    .hero-kicker { color:#d6b477; text-transform:uppercase; letter-spacing:.18em; font-size:.7rem; font-weight:700; }
    .hero-title { font-family:'Playfair Display',serif; color:#f5eee2; font-size:2.25rem; line-height:1.13; margin:10px 0; }
    .hero-copy { color:#c0bbb2; font-size:.98rem; max-width:680px; }
    .section-kicker { color:#d6b477; font-size:.7rem; text-transform:uppercase; letter-spacing:.16em; font-weight:700; margin-bottom:5px; }
    .soft-card { background:#1a1b21; border:1px solid #30313a; border-radius:15px; padding:19px; min-height:125px; }
    .soft-card h3 { font-size:1.03rem !important; margin:4px 0 7px; }
    .soft-card p { color:#aaa9b0; font-size:.87rem; margin:0; }
    .step-number { color:#d6b477; font-size:.72rem; letter-spacing:.12em; font-weight:700; }
    div.stButton > button, div.stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
        background:#d6b477; color:#171717; border:1px solid #d6b477; border-radius:10px;
        font-weight:700; min-height:2.8rem; transition:all .18s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
        background:#e7cb9c; border-color:#e7cb9c; color:#111;
    }
    div.stButton > button[kind="secondary"] { background:#24252c; color:#eee8dd; border-color:#41424a; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background:#202129; color:#f3eee5; border-color:#393a43; border-radius:9px;
    }
    [data-testid="stSlider"] [role="slider"] { background:#d6b477; }
    [data-testid="stExpander"] { background:#1a1b21; border:1px solid #30313a; border-radius:12px; }
    [data-testid="stAlert"] { border-radius:12px; }
    hr { border-color:#30313a; }
    .status-dot { display:inline-block; width:8px; height:8px; background:#80b69a; border-radius:50%; margin-right:7px; }
    .muted-small { color:#9999a3; font-size:.78rem; }
    @media(max-width:700px) {
      h1 { font-size:2rem !important; }
      .hero { padding:21px; }
      .hero-title { font-size:1.75rem; }
    }
    </style>
    """, unsafe_allow_html=True)


def _header(eyebrow, title, description):
    st.markdown(f'<div class="section-kicker">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(description)


def _render_dashboard():
    projects = list_projects()
    st.markdown("""
    <div class="hero">
      <div class="hero-kicker">Pakistani drama development studio</div>
      <div class="hero-title">Every great drama begins<br>with a human story.</div>
      <div class="hero-copy">Shape your idea into a compelling story, build memorable characters,
      and turn every emotional beat into a production-ready scene.</div>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("Saved projects", len(projects))
    b.metric("Creative modules", "03")
    c.metric("Generation mode", "AI" if OPENAI_API_KEY else "Studio demo")

    st.markdown("### Your creative workspace")
    cols = st.columns(3)
    cards = [
        ("01", "Story development", "Build a premise, emotional arc and complete drama story."),
        ("02", "Character design", "Define motivations, relationships and character continuity."),
        ("03", "Script production", "Break your story into scenes, action and dialogue."),
    ]
    for col, (number, name, desc) in zip(cols, cards):
        with col:
            st.markdown(f'<div class="soft-card"><div class="step-number">{number} / MODULE</div><h3>{name}</h3><p>{desc}</p></div>', unsafe_allow_html=True)

    st.markdown("### Recommended workflow")
    st.markdown("**01** Create your story  →  **02** Develop characters  →  **03** Write scenes  →  **04** Save and export")
    if projects:
        st.markdown("### Recently saved")
        for item in projects[:3]:
            with st.container(border=True):
                left, right = st.columns([4, 1])
                left.markdown(f"**{item['title']}**  \n<span class='muted-small'>{item['genre']} · {item['created_at']}</span>", unsafe_allow_html=True)
                right.caption("Saved")


def _story_maker():
    _header("MODULE 01 · DEVELOPMENT", "Story development", "Start with a strong premise. LOLO will shape it into a Pakistani drama story.")
    with st.container(border=True):
        with st.form("story_form", clear_on_submit=False):
            st.markdown("#### Project brief")
            c1, c2 = st.columns(2)
            title = c1.text_input("Project title", st.session_state.title)
            genre = c2.selectbox("Genre", ["Family Drama", "Social Drama", "Romance", "Betrayal & Revenge", "Suspense", "Inspirational", "Tragedy", "Hope & Forgiveness"], index=["Family Drama", "Social Drama", "Romance", "Betrayal & Revenge", "Suspense", "Inspirational", "Tragedy", "Hope & Forgiveness"].index(st.session_state.get("genre", "Family Drama")))
            c3, c4 = st.columns(2)
            themes = ["Mother's sacrifice", "Father-daughter bond", "Sibling conflict", "Poverty and dignity", "Betrayal and forgiveness", "Lost love", "Second chances", "Family secrets"]
            theme = c3.selectbox("Emotional core", themes)
            language = c4.selectbox("Writing language", ["Roman Urdu", "Urdu", "English"], index=["Roman Urdu", "Urdu", "English"].index(st.session_state.get("language", "Roman Urdu")))
            premise = st.text_area("Your story idea", placeholder="Describe the central character, problem or twist. Leave blank and let LOLO create an original concept.", height=120)
            duration = st.slider("Target screen duration", 1, 60, 5, format="%d min")
            submitted = st.form_submit_button("Develop full story  →", use_container_width=True)
    if submitted:
        if not title.strip():
            st.error("Project title is required.")
        else:
            try:
                with st.spinner("Developing characters, conflict and emotional arc..."):
                    st.session_state.story = generate_story(title.strip(), genre, theme, premise.strip(), language, duration)
                    st.session_state.title = title.strip()
                    st.session_state.genre = genre
                    st.session_state.language = language
                    st.session_state.script = ""
                    st.session_state.characters = ""
                st.success("Story draft created.")
            except Exception as exc:
                st.error(f"Story generation failed: {exc}")
    if st.session_state.story:
        st.divider()
        _header("YOUR DRAFT", st.session_state.title, "Review your story, then continue to character development or script production.")
        st.markdown(st.session_state.story)
        st.download_button("Export story as Markdown", make_markdown_export(st.session_state.title, st.session_state.story), file_name="lolo_story.md", mime="text/markdown")


def _character_builder():
    _header("MODULE 02 · CHARACTER DESIGN", "Character development", "Build a consistent cast with clear motivations and emotional direction.")
    if not st.session_state.story:
        st.info("Create or load a story first. Your character profiles will be based on that story.")
        return
    if st.button("Generate character profiles  →", type="primary"):
        st.session_state.characters = build_character_profiles(st.session_state.story)
    if st.session_state.characters:
        st.markdown(st.session_state.characters)
        st.download_button("Export character profiles", make_markdown_export(st.session_state.title + " — Characters", st.session_state.characters), file_name="lolo_characters.md", mime="text/markdown")


def _script_studio():
    _header("MODULE 03 · SCRIPT PRODUCTION", "Script studio", "Convert your approved story into a scene-by-scene screenplay draft.")
    if not st.session_state.story:
        st.info("Create or load a story first. The script studio uses your current story as its source.")
        return
    with st.container(border=True):
        c1, c2 = st.columns(2)
        count = c1.slider("Scene count", 2, 40, 8)
        language = c2.selectbox("Dialogue language", ["Roman Urdu", "Urdu", "English"])
        st.caption(f"Current project: **{st.session_state.title}**")
        if st.button("Generate production script  →", type="primary", use_container_width=True):
            try:
                with st.spinner("Writing scene action, dialogue and performance notes..."):
                    st.session_state.script = generate_script(st.session_state.title, st.session_state.story, language, count)
                st.success("Script draft created.")
            except Exception as exc:
                st.error(f"Script generation failed: {exc}")
    if st.session_state.script:
        st.divider()
        st.markdown(st.session_state.script)
        st.download_button("Export script as Markdown", make_markdown_export(st.session_state.title + " — Script", "", st.session_state.script), file_name="lolo_script.md", mime="text/markdown")


def _library():
    _header("PROJECT MANAGEMENT", "Story library", "Your saved drafts, ready to reopen, continue or remove.")
    projects = list_projects()
    if not projects:
        st.info("Your library is empty. Create a story and save it here.")
    for project in projects:
        with st.expander(f"{project['title']}  ·  {project['genre']}  ·  {project['created_at']}"):
            col1, col2 = st.columns(2)
            if col1.button("Open project", key=f"load_{project['id']}", use_container_width=True):
                record = get_project(project["id"])
                st.session_state.title = record["title"]
                st.session_state.story = record["story"]
                st.session_state.script = record["script"] or ""
                st.session_state.language = record["language"]
                st.session_state.genre = record["genre"]
                st.success("Project loaded into the workspace.")
            if col2.button("Delete project", key=f"delete_{project['id']}", use_container_width=True):
                delete_project(project["id"])
                st.rerun()
    st.divider()
    st.markdown("#### Save current workspace")
    if st.session_state.story:
        st.caption(f"Ready to save: **{st.session_state.title}**")
        if st.button("Save current project", type="primary"):
            save_project(st.session_state.title, st.session_state.get("genre", "Drama"), st.session_state.get("language", "Roman Urdu"), st.session_state.story, st.session_state.script)
            st.success("Project saved to your LOLO library.")
    else:
        st.caption("Generate or load a story before saving.")


def run_app():
    st.set_page_config(page_title="LOLO | Pakistani Drama Studio", page_icon="🎬", layout="wide", initial_sidebar_state="expanded")
    initialize_database()
    _init_state()
    _styles()

    with st.sidebar:
        st.markdown('<div class="lolo-brand">LOLO</div><div class="lolo-kicker">STORY · CHARACTER · SCREENPLAY</div>', unsafe_allow_html=True)
        st.divider()
        st.markdown("**WORKSPACE**")
        page = st.radio(
            "Navigation",
            ["Overview", "Story development", "Character development", "Script studio", "Story library"],
            label_visibility="collapsed",
            format_func=lambda x: {
                "Overview": "◈   Overview",
                "Story development": "✦   Story development",
                "Character development": "♧   Character development",
                "Script studio": "▤   Script studio",
                "Story library": "▣   Story library",
            }[x],
        )
        st.divider()
        st.markdown("**CURRENT PROJECT**")
        st.caption(st.session_state.title if st.session_state.story else "No active project")
        st.divider()
        if OPENAI_API_KEY:
            st.markdown('<span class="status-dot"></span>AI generation enabled', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-dot"></span>Demo mode active', unsafe_allow_html=True)
            st.caption("Add OPENAI_API_KEY in app secrets to enable live AI writing.")
        st.markdown(f'<div class="muted-small">LOLO v{APP_VERSION}</div>', unsafe_allow_html=True)

    if page == "Overview":
        _render_dashboard()
    elif page == "Story development":
        _story_maker()
    elif page == "Character development":
        _character_builder()
    elif page == "Script studio":
        _script_studio()
    elif page == "Story library":
        _library()

    st.divider()
    st.markdown('<div class="muted-small">LOLO · Pakistani drama development studio · Create original stories with care.</div>', unsafe_allow_html=True)
