import streamlit as st
from app.story_engine import generate_story
from app.script_engine import generate_script
from app.character_engine import build_character_profiles
from app.database import initialize_database, save_project, list_projects, get_project, delete_project
from app.export_engine import make_markdown_export
from config import APP_VERSION, OPENAI_API_KEY

def run_app():
    st.set_page_config(page_title="LOLO — Pakistani Drama Studio", page_icon="🎬", layout="wide")
    initialize_database()
    for key, default in {"story": "", "script": "", "characters": "", "title": "Untitled Pakistani Drama"}.items():
        if key not in st.session_state:
            st.session_state[key] = default

    st.markdown("""
    <style>
    .stApp {background: linear-gradient(145deg,#090909,#16090c 55%,#090909); color:#f5eeee;}
    [data-testid="stSidebar"] {background:#100b0c; border-right:1px solid #61202a;}
    h1,h2,h3 {color:#ff5968 !important;}
    div.stButton > button, div.stDownloadButton > button {border:1px solid #a52b3c; border-radius:10px;}
    </style>
    """, unsafe_allow_html=True)

    st.sidebar.title("🎬 LOLO")
    st.sidebar.caption("PAKISTANI DRAMA AUTOMATION STUDIO")
    page = st.sidebar.radio("WORKSPACE", ["Dashboard", "Story Maker", "Script Studio", "Character Builder", "Story Library", "About"])
    st.sidebar.divider()
    st.sidebar.caption(f"Version {APP_VERSION}")
    st.sidebar.caption("AI mode: " + ("Connected" if OPENAI_API_KEY else "Demo mode"))

    if page == "Dashboard":
        st.title("LOLO — Story Engine")
        st.subheader("Create emotional Pakistani dramas with a structured production workflow.")
        a, b, c = st.columns(3)
        a.metric("Creative tools", "4")
        b.metric("Storage", "SQLite")
        c.metric("AI status", "Connected" if OPENAI_API_KEY else "Demo")
        st.info("Start with Story Maker, then develop characters and turn the story into a scene-by-scene script.")
        st.markdown("### Workflow")
        st.markdown("1. Create a story concept and full story.  \\n2. Build consistent character profiles.  \\n3. Generate a scene-by-scene script.  \\n4. Save the project and export it.")

    elif page == "Story Maker":
        st.title("❤️ Story Maker")
        with st.form("story_form"):
            title = st.text_input("Story title", st.session_state.title)
            genre = st.selectbox("Drama genre", ["Family Drama", "Social Drama", "Romance", "Betrayal & Revenge", "Suspense", "Inspirational", "Tragedy", "Hope & Forgiveness"])
            theme = st.selectbox("Emotional theme", ["Mother's sacrifice", "Father-daughter bond", "Sibling conflict", "Poverty and dignity", "Betrayal and forgiveness", "Lost love", "Second chances", "Family secrets"])
            premise = st.text_area("Your idea (optional)", placeholder="Example: A daughter hides her scholarship letter to protect her brother's self-respect...")
            language = st.selectbox("Output language", ["Roman Urdu", "Urdu", "English"])
            duration = st.slider("Target story duration (minutes)", 1, 60, 5)
            submitted = st.form_submit_button("✨ Generate Story", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Please enter a story title.")
            else:
                with st.spinner("Developing your drama..."):
                    st.session_state.story = generate_story(title.strip(), genre, theme, premise.strip(), language, duration)
                    st.session_state.title = title.strip()
                    st.session_state.genre = genre
                    st.session_state.language = language
                    st.session_state.script = ""
                    st.session_state.characters = ""
        if st.session_state.story:
            st.markdown(st.session_state.story)
            st.download_button("Download story (.md)", make_markdown_export(st.session_state.title, st.session_state.story), file_name="lolo_story.md", mime="text/markdown")

    elif page == "Character Builder":
        st.title("👥 Character Builder")
        if not st.session_state.story:
            st.warning("Generate or load a story first.")
        else:
            if st.button("Build character profiles", type="primary"):
                st.session_state.characters = build_character_profiles(st.session_state.story)
            if st.session_state.characters:
                st.markdown(st.session_state.characters)

    elif page == "Script Studio":
        st.title("🎞️ Script Studio")
        if not st.session_state.story:
            st.warning("Create or load a story first in Story Maker or Story Library.")
        else:
            count = st.slider("Number of scenes", 2, 40, 8)
            language = st.selectbox("Script dialogue language", ["Roman Urdu", "Urdu", "English"])
            if st.button("Generate production script", type="primary"):
                with st.spinner("Writing scenes and dialogue..."):
                    st.session_state.script = generate_script(st.session_state.title, st.session_state.story, language, count)
            if st.session_state.script:
                st.markdown(st.session_state.script)
                st.download_button("Download script (.md)", make_markdown_export(st.session_state.title, "", st.session_state.script), file_name="lolo_script.md", mime="text/markdown")

    elif page == "Story Library":
        st.title("📚 Story Library")
        projects = list_projects()
        if not projects:
            st.info("No saved projects yet.")
        for project in projects:
            with st.expander(f"{project['title']} — {project['genre']} · {project['created_at']}"):
                col1, col2 = st.columns(2)
                if col1.button("Load project", key=f"load_{project['id']}"):
                    record = get_project(project["id"])
                    st.session_state.title = record["title"]
                    st.session_state.story = record["story"]
                    st.session_state.script = record["script"] or ""
                    st.session_state.language = record["language"]
                    st.success("Project loaded. Open Story Maker or Script Studio.")
                if col2.button("Delete", key=f"delete_{project['id']}"):
                    delete_project(project["id"])
                    st.rerun()
        st.divider()
        st.subheader("Save current work")
        if st.session_state.story:
            if st.button("Save current project", type="primary"):
                save_project(st.session_state.title, st.session_state.get("genre", "Drama"), st.session_state.get("language", "Roman Urdu"), st.session_state.story, st.session_state.script)
                st.success("Project saved to your local LOLO library.")
        else:
            st.caption("Generate a story before saving.")

    else:
        st.title("About LOLO")
        st.write("LOLO is a Python-based Pakistani drama development studio.")
        st.write("It supports story generation, character development, scene scripting, local project storage and Markdown exports.")
        st.warning("Review AI-generated material for cultural accuracy, originality, continuity and production suitability before publishing.")
        st.caption("LOLO does not guarantee audience performance or factual accuracy.")
