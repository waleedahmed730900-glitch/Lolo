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
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root {
      --bg:#0b0d11; --surface:#11151c; --surface-2:#171c25; --surface-3:#1d2430;
      --line:#29313d; --text:#f2f4f7; --muted:#929cab; --accent:#d7a86e;
      --accent-soft:rgba(215,168,110,.12); --green:#72c6a0;
    }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:var(--bg); color:var(--text); }
    [data-testid="stHeader"] { background:rgba(11,13,17,.88); }
    [data-testid="stToolbar"] { right:1rem; }
    .block-container { max-width:1420px; padding-top:2.1rem; padding-bottom:3rem; }
    [data-testid="stSidebar"] { background:#0e1218; border-right:1px solid #202833; }
    [data-testid="stSidebar"] > div { padding:1.6rem 1.15rem 1.2rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:var(--muted); }
    h1,h2,h3,h4 { color:var(--text) !important; letter-spacing:-.04em; font-family:'Manrope',sans-serif !important; }
    h1 { font-size:2.15rem !important; font-weight:800 !important; }
    h2 { font-size:1.55rem !important; font-weight:750 !important; }
    h3 { font-size:1.12rem !important; font-weight:700 !important; }
    p, label, .stCaption { color:#b2bac6; }
    [data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); padding:17px 19px; border-radius:13px; }
    [data-testid="stMetricLabel"] { color:var(--muted) !important; font-size:.78rem !important; }
    [data-testid="stMetricValue"] { color:var(--text) !important; font-family:'Manrope',sans-serif; font-weight:800; }
    [data-testid="stMetricDelta"] { color:var(--green) !important; }
    .brand { font-family:'Manrope',sans-serif; font-weight:800; letter-spacing:.19em; font-size:1.75rem; color:#f1d4ad; }
    .brand-sub { color:#697484; font-size:.61rem; letter-spacing:.15em; text-transform:uppercase; margin-top:1px; }
    .side-label { color:#667181; font-size:.65rem; font-weight:800; letter-spacing:.16em; margin:1.3rem 0 .45rem; }
    .eyebrow { color:var(--accent); text-transform:uppercase; letter-spacing:.17em; font-size:.67rem; font-weight:800; margin-bottom:.55rem; }
    .hero { position:relative; overflow:hidden; background:linear-gradient(112deg,#1a222d 0%,#121821 57%,#1d1b1a 100%); border:1px solid #303b49; border-radius:19px; padding:35px 36px; margin:.2rem 0 1.35rem; }
    .hero:after { content:'LOLO'; position:absolute; right:24px; bottom:-42px; font-family:'Manrope',sans-serif; font-weight:800; font-size:9rem; letter-spacing:-.1em; color:rgba(255,255,255,.025); pointer-events:none; }
    .hero-tag { display:inline-block; border:1px solid rgba(215,168,110,.38); background:var(--accent-soft); color:#e8bd8d; padding:6px 10px; border-radius:5px; font-size:.65rem; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }
    .hero-title { font-family:'Manrope',sans-serif; font-weight:800; color:#f5f6f8; font-size:2.55rem; line-height:1.13; letter-spacing:-.065em; margin:17px 0 10px; max-width:680px; }
    .hero-copy { color:#aab4c1; font-size:.95rem; line-height:1.7; max-width:610px; }
    .section-head { display:flex; align-items:center; gap:10px; margin:1.55rem 0 .85rem; }
    .section-index { color:var(--accent); font-size:.67rem; font-weight:800; letter-spacing:.12em; }
    .module-card { background:linear-gradient(145deg,#151b24,#11161e); border:1px solid #2a3441; border-radius:13px; padding:19px 18px; min-height:155px; transition:border-color .2s ease,transform .2s ease; }
    .module-card:hover { border-color:#687486; transform:translateY(-2px); }
    .module-num { color:#d7a86e; font-size:.68rem; font-weight:800; letter-spacing:.13em; }
    .module-title { color:#edf0f4; font-family:'Manrope',sans-serif; font-size:1rem; font-weight:800; margin:13px 0 7px; }
    .module-copy { color:#8e99a8; font-size:.82rem; line-height:1.6; }
    .workflow { background:#11161e; border:1px solid #29323e; border-radius:12px; padding:15px 17px; color:#aeb7c3; font-size:.83rem; line-height:1.8; }
    .workflow b { color:#e7c096; }
    div.stButton > button, div.stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
      background:#d7a86e; color:#15171b; border:1px solid #d7a86e; border-radius:8px;
      min-height:2.7rem; font-weight:800; letter-spacing:.005em; transition:all .18s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
      background:#edc18e; border-color:#edc18e; color:#111; transform:translateY(-1px);
    }
    div.stButton > button[kind="secondary"] { background:#171e28; color:#dce2e9; border-color:#34404e; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
      background:#141a23; color:#eef1f5; border-color:#303b49; border-radius:8px;
    }
    [data-testid="stTextArea"] textarea { line-height:1.6; }
    [data-testid="stRadio"] label { color:#c3cbd5; }
    [data-testid="stExpander"] { background:#111720; border:1px solid #2b3542; border-radius:10px; }
    [data-testid="stForm"] { background:#11161e; border:1px solid #29323e; border-radius:13px; padding:20px; }
    [data-testid="stAlert"] { border-radius:9px; }
    [data-testid="stProgressBar"] > div > div { background:#d7a86e; }
    hr { border-color:#27313d; margin:1.5rem 0; }
    .status { display:flex; align-items:center; gap:8px; color:#a8b3bf; font-size:.76rem; }
    .status-dot { width:7px; height:7px; border-radius:50%; background:#72c6a0; display:inline-block; }
    .footer { color:#657181; font-size:.72rem; letter-spacing:.02em; padding-top:5px; }
    .empty-state { border:1px dashed #34404d; background:#111720; border-radius:12px; padding:22px; color:#9ba6b4; }

    /* Motion system: subtle entrance, depth and tactile hover feedback */
    @keyframes lolo-rise {
      from { opacity:0; transform:translate3d(0,22px,0) scale(.985); filter:blur(3px); }
      to   { opacity:1; transform:translate3d(0,0,0) scale(1); filter:blur(0); }
    }
    @keyframes lolo-glow {
      0%,100% { opacity:.35; transform:scale(.96); }
      50% { opacity:.75; transform:scale(1.06); }
    }
    @keyframes lolo-sheen {
      0% { background-position:180% 0; }
      100% { background-position:-180% 0; }
    }
    @keyframes lolo-float {
      0%,100% { transform:translateY(0); }
      50% { transform:translateY(-7px); }
    }
    .main .block-container > div { animation:lolo-rise .62s cubic-bezier(.2,.75,.25,1) both; }
    .main .block-container > div:nth-child(2) { animation-delay:.06s; }
    .main .block-container > div:nth-child(3) { animation-delay:.12s; }
    .main .block-container > div:nth-child(4) { animation-delay:.18s; }
    .hero {
      isolation:isolate;
      box-shadow:0 18px 55px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.045);
      transform:perspective(1000px) rotateX(.35deg);
      transition:transform .35s ease, box-shadow .35s ease, border-color .35s ease;
    }
    .hero:hover {
      transform:perspective(1000px) rotateX(0deg) translateY(-3px);
      border-color:#566273;
      box-shadow:0 25px 65px rgba(0,0,0,.34), 0 0 38px rgba(215,168,110,.07);
    }
    .hero:before {
      content:""; position:absolute; z-index:-1; width:360px; height:360px;
      right:8%; top:-235px; border-radius:50%;
      background:radial-gradient(circle,rgba(215,168,110,.17),rgba(215,168,110,0) 68%);
      animation:lolo-glow 7s ease-in-out infinite;
      pointer-events:none;
    }
    .hero:after { animation:lolo-float 8s ease-in-out infinite; }
    .module-card {
      transform:perspective(900px) rotateX(0deg) translateY(0);
      transform-style:preserve-3d;
      box-shadow:0 8px 22px rgba(0,0,0,.12), inset 0 1px 0 rgba(255,255,255,.025);
      transition:transform .28s cubic-bezier(.2,.8,.2,1), border-color .28s ease,
                 box-shadow .28s ease, background .28s ease;
      animation:lolo-rise .7s cubic-bezier(.2,.75,.25,1) both;
    }
    .module-card:nth-child(1) { animation-delay:.08s; }
    .module-card:nth-child(2) { animation-delay:.16s; }
    .module-card:nth-child(3) { animation-delay:.24s; }
    .module-card:hover {
      transform:perspective(900px) rotateX(2deg) translateY(-7px) scale(1.012);
      border-color:rgba(215,168,110,.58);
      background:linear-gradient(145deg,#1b2531,#141a23);
      box-shadow:0 20px 38px rgba(0,0,0,.32), 0 0 24px rgba(215,168,110,.07);
    }
    .module-num { transition:letter-spacing .25s ease,color .25s ease; }
    .module-card:hover .module-num { letter-spacing:.2em; color:#f0c795; }
    .workflow { transition:transform .25s ease,border-color .25s ease,box-shadow .25s ease; }
    .workflow:hover { transform:translateY(-3px); border-color:#526071; box-shadow:0 12px 28px rgba(0,0,0,.2); }
    div.stButton > button, div.stDownloadButton > button,
    [data-testid="stFormSubmitButton"] button {
      position:relative; overflow:hidden;
      box-shadow:0 5px 16px rgba(215,168,110,.10);
      transition:transform .2s ease,box-shadow .2s ease,background .2s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
      transform:translateY(-2px);
      box-shadow:0 9px 23px rgba(215,168,110,.2);
    }
    [data-testid="stMetric"] {
      transition:transform .24s ease,border-color .24s ease,box-shadow .24s ease;
    }
    [data-testid="stMetric"]:hover {
      transform:translateY(-4px);
      border-color:#536071;
      box-shadow:0 14px 28px rgba(0,0,0,.22);
    }
    [data-testid="stExpander"], [data-testid="stForm"] {
      box-shadow:0 8px 25px rgba(0,0,0,.12);
      transition:border-color .22s ease,box-shadow .22s ease;
    }
    [data-testid="stExpander"]:hover { border-color:#465363; }
    [data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
      border-color:#d7a86e !important;
      box-shadow:0 0 0 1px rgba(215,168,110,.18),0 0 20px rgba(215,168,110,.06) !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
      transition:background .2s ease,color .2s ease,transform .2s ease;
      border-radius:8px; padding:5px 7px;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
      background:#1b2430; color:#f0c795; transform:translateX(3px);
    }
    /* Respect device accessibility settings */
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration:.01ms !important; animation-iteration-count:1 !important;
        transition-duration:.01ms !important; scroll-behavior:auto !important;
      }
    }

    @media(max-width:760px) {
      .block-container { padding:1.2rem 1rem 2rem; }
      h1 { font-size:1.75rem !important; }
      .hero { padding:24px 21px; }
      .hero-title { font-size:1.9rem; }
      .hero:after { font-size:6rem; right:10px; bottom:-25px; }
      [data-testid="stMetric"] { padding:12px; }
    }

    /* LOLO 2.0 — full visual redesign */
    :root {
      --bg:#080d18; --surface:#101827; --surface-2:#152238; --surface-3:#1b2b43;
      --line:rgba(151,177,215,.16); --text:#f4f7fc; --muted:#9eacc2;
      --accent:#77a9ff; --accent-soft:rgba(91,145,255,.14); --green:#6fe0b1;
    }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif !important; }
    .stApp {
      background:
        radial-gradient(ellipse at 82% 0%,rgba(48,94,169,.19),transparent 34%),
        radial-gradient(ellipse at 5% 65%,rgba(24,70,117,.12),transparent 38%),
        #080d18 !important;
      color:var(--text);
    }
    .main .block-container { max-width:1500px; padding:2.8rem clamp(1rem,3vw,3rem) 4rem; }
    [data-testid="stHeader"] { background:rgba(8,13,24,.78); backdrop-filter:blur(18px); }
    [data-testid="stSidebar"] {
      background:linear-gradient(180deg,#0d1728 0%,#0a1220 100%) !important;
      border-right:1px solid rgba(139,174,230,.14);
    }
    [data-testid="stSidebar"] > div { padding:2rem 1.2rem; }
    .brand { font-size:2rem; letter-spacing:.24em; color:#f7faff; text-shadow:0 0 28px rgba(93,153,255,.24); }
    .brand-sub { color:#7890b3; letter-spacing:.2em; font-size:.58rem; }
    .side-label { color:#6d83a5; letter-spacing:.2em; font-size:.61rem; margin-top:2rem; }
    [data-testid="stSidebar"] [data-testid="stRadio"] > div { gap:.35rem; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
      padding:.7rem .8rem; border:1px solid transparent; border-radius:11px;
      transition:all .22s ease; color:#aab9d0;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
      background:rgba(105,153,235,.1); border-color:rgba(105,153,235,.18);
      transform:translateX(4px); color:#fff;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
      background:linear-gradient(100deg,rgba(73,128,225,.24),rgba(73,128,225,.06));
      border-color:rgba(112,164,255,.28); color:#fff;
    }
    h1,h2,h3,h4 { color:#f5f8ff !important; font-family:'Manrope',sans-serif !important; letter-spacing:-.045em; }
    h1 { font-size:clamp(2rem,4vw,3rem) !important; font-weight:800 !important; }
    h2 { font-size:1.8rem !important; }
    p, label, .stCaption { color:#a8b6cc; }
    .eyebrow,.section-index { color:#82adff; letter-spacing:.2em; font-size:.65rem; font-weight:800; }
    .hero {
      min-height:310px; padding:clamp(28px,5vw,58px) !important; margin:.2rem 0 1.5rem !important;
      border-radius:24px !important; border:1px solid rgba(145,180,242,.22) !important;
      background:
        linear-gradient(105deg,rgba(9,20,39,.97) 0%,rgba(16,37,68,.91) 56%,rgba(28,48,82,.68) 100%),
        radial-gradient(circle at 82% 40%,#3765a8,transparent 45%) !important;
      box-shadow:0 28px 70px rgba(0,0,0,.32),inset 0 1px rgba(255,255,255,.08) !important;
      transform-style:preserve-3d;
    }
    .hero:before {
      content:""; position:absolute; right:7%; top:12%; width:210px; height:210px;
      border-radius:50%; border:1px solid rgba(150,190,255,.22);
      box-shadow:0 0 0 24px rgba(130,175,255,.035),0 0 0 50px rgba(130,175,255,.025),
      inset 0 0 65px rgba(115,165,255,.16); pointer-events:none;
    }
    .hero:after {
      content:"L"; right:8%; bottom:-100px; font-size:25rem; line-height:1;
      color:rgba(173,204,255,.045); font-weight:800; letter-spacing:-.12em;
    }
    .hero-tag {
      background:rgba(91,145,255,.15); border:1px solid rgba(132,177,255,.34);
      color:#a9c9ff; border-radius:999px; padding:8px 13px; letter-spacing:.16em;
    }
    .hero-title { font-size:clamp(2.5rem,5vw,4.35rem) !important; line-height:1.02 !important;
      max-width:720px; margin:22px 0 14px !important; letter-spacing:-.075em !important; }
    .hero-copy { max-width:590px; color:#b5c5dc; font-size:1rem; line-height:1.8; }
    [data-testid="stMetric"] {
      background:linear-gradient(145deg,rgba(23,38,61,.96),rgba(14,24,40,.96)) !important;
      border:1px solid rgba(139,174,230,.17) !important; border-radius:17px !important;
      padding:21px 22px !important; box-shadow:0 12px 30px rgba(0,0,0,.14);
    }
    [data-testid="stMetricLabel"] { color:#91a6c5 !important; letter-spacing:.12em; font-size:.65rem !important; font-weight:800; }
    [data-testid="stMetricValue"] { color:#f5f8ff !important; font-size:1.8rem !important; font-weight:800; }
    .section-head { margin:2.3rem 0 1rem !important; }
    .module-card {
      min-height:205px !important; padding:24px !important; border-radius:18px !important;
      background:linear-gradient(145deg,#17263d 0%,#101a2b 100%) !important;
      border:1px solid rgba(139,174,230,.17) !important;
      box-shadow:0 15px 34px rgba(0,0,0,.16),inset 0 1px rgba(255,255,255,.045);
      position:relative; overflow:hidden;
    }
    .module-card:after {
      content:""; position:absolute; width:130px; height:130px; right:-65px; bottom:-65px;
      border-radius:50%; background:rgba(95,151,255,.09); filter:blur(3px);
      transition:all .35s ease;
    }
    .module-card:hover {
      transform:perspective(900px) rotateX(2deg) translateY(-8px) scale(1.015) !important;
      border-color:rgba(122,171,255,.55) !important;
      background:linear-gradient(145deg,#203657,#14243b) !important;
      box-shadow:0 25px 48px rgba(0,0,0,.3),0 0 32px rgba(87,144,255,.09) !important;
    }
    .module-card:hover:after { transform:scale(1.8); background:rgba(95,151,255,.15); }
    .module-num { color:#86b2ff !important; letter-spacing:.18em; }
    .module-title { color:#f1f6ff !important; font-size:1.12rem !important; }
    .module-copy { color:#9eafc8 !important; font-size:.86rem !important; }
    .workflow,.empty-state {
      background:linear-gradient(120deg,#14243a,#101a2a) !important;
      border:1px solid rgba(139,174,230,.17) !important; border-radius:16px !important;
      padding:19px 21px !important; color:#aebed5 !important;
    }
    .workflow b { color:#91baff !important; }
    div.stButton > button, div.stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
      background:linear-gradient(105deg,#79aaff,#5288e8) !important; color:#081326 !important;
      border:1px solid #8ab6ff !important; border-radius:10px !important;
      min-height:2.9rem; font-weight:800; letter-spacing:.035em;
      box-shadow:0 8px 22px rgba(69,126,222,.2);
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
      background:linear-gradient(105deg,#a1c5ff,#76a8ff) !important;
      transform:translateY(-2px) !important; box-shadow:0 13px 28px rgba(69,126,222,.32);
    }
    div.stButton > button[kind="secondary"] { background:#17263d !important; color:#dce8fb !important; border-color:#354d70 !important; }
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
      background:#111d30 !important; color:#f1f6ff !important;
      border:1px solid rgba(139,174,230,.23) !important; border-radius:10px !important;
    }
    [data-testid="stTextArea"] textarea { line-height:1.7; }
    [data-testid="stForm"] {
      background:linear-gradient(145deg,rgba(19,33,54,.96),rgba(13,23,39,.96)) !important;
      border:1px solid rgba(139,174,230,.18) !important; border-radius:18px !important;
      padding:clamp(16px,3vw,28px) !important;
    }
    [data-testid="stExpander"] { background:#111d30 !important; border:1px solid rgba(139,174,230,.18) !important; border-radius:13px !important; }
    [data-testid="stExpander"]:hover { border-color:rgba(122,171,255,.5) !important; }
    [data-testid="stTabs"] button { color:#aebed5 !important; }
    [data-testid="stProgressBar"] > div > div { background:#79aaff !important; }
    hr { border-color:rgba(139,174,230,.15) !important; }
    .status { color:#b4c4dc; }
    .status-dot { background:#6fe0b1; box-shadow:0 0 12px rgba(111,224,177,.7); }
    .footer { color:#7186a6; }
    .main .block-container > div { animation:lolo-rise .65s cubic-bezier(.2,.75,.25,1) both; }
    @media(max-width:760px) {
      .main .block-container { padding:1.35rem 1rem 2.5rem; }
      .hero { min-height:270px; padding:26px 22px !important; }
      .hero-title { font-size:2.35rem !important; }
      .hero:before { width:125px; height:125px; right:4%; top:10%; }
      .hero:after { font-size:14rem; right:4%; bottom:-50px; }
      [data-testid="stMetric"] { padding:14px !important; }
      .module-card { min-height:165px !important; }
    }
    </style>
    """, unsafe_allow_html=True)


def _header(eyebrow, title, description):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(description)


def _render_dashboard():
    projects = list_projects()
    st.markdown("""
    <div class="hero">
      <span class="hero-tag">PAKISTANI DRAMA WORKSPACE</span>
      <div class="hero-title">Stories that stay<br>with the audience.</div>
      <div class="hero-copy">A focused creative workspace to develop original drama concepts,
      shape memorable characters and turn emotional stories into scene-ready scripts.</div>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("SAVED PROJECTS", len(projects))
    b.metric("CREATIVE WORKFLOWS", "03")
    c.metric("WRITING ENGINE", "AI ENABLED" if OPENAI_API_KEY else "DEMO MODE")

    st.markdown('<div class="section-head"><span class="section-index">01 / WORKSPACE</span></div>', unsafe_allow_html=True)
    cols = st.columns(3)
    cards = [
        ("01", "Story development", "Build a compelling premise, emotional arc, central conflict and ending."),
        ("02", "Character development", "Create layered characters with clear motivations and relationships."),
        ("03", "Script production", "Turn the story into scenes, dialogue, action and performance notes."),
    ]
    for col, (number, name, desc) in zip(cols, cards):
        with col:
            st.markdown(f'<div class="module-card"><div class="module-num">MODULE {number}</div><div class="module-title">{name}</div><div class="module-copy">{desc}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-head"><span class="section-index">02 / YOUR PROCESS</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="workflow"><b>01</b> Develop the story &nbsp; → &nbsp; <b>02</b> Build the cast &nbsp; → &nbsp; <b>03</b> Write the screenplay &nbsp; → &nbsp; <b>04</b> Save & export</div>', unsafe_allow_html=True)

    if projects:
        st.markdown('<div class="section-head"><span class="section-index">03 / RECENT WORK</span></div>', unsafe_allow_html=True)
        for item in projects[:3]:
            with st.container(border=True):
                left, right = st.columns([4, 1])
                left.markdown(f"**{item['title']}**  \n<span class='footer'>{item['genre']} · {item['created_at']}</span>", unsafe_allow_html=True)
                right.caption("IN LIBRARY")


def _story_maker():
    _header("MODULE 01 / DEVELOPMENT", "Story development", "Define the creative brief. LOLO will develop it into a structured Pakistani drama story.")
    with st.form("story_form", clear_on_submit=False):
        st.markdown("#### Project brief")
        c1, c2 = st.columns(2)
        title = c1.text_input("Project title", st.session_state.title)
        genres = ["Family Drama", "Social Drama", "Romance", "Betrayal & Revenge", "Suspense", "Inspirational", "Tragedy", "Hope & Forgiveness"]
        genre = c2.selectbox("Genre", genres, index=genres.index(st.session_state.get("genre", "Family Drama")))
        c3, c4 = st.columns(2)
        themes = ["Mother's sacrifice", "Father-daughter bond", "Sibling conflict", "Poverty and dignity", "Betrayal and forgiveness", "Lost love", "Second chances", "Family secrets"]
        theme = c3.selectbox("Emotional core", themes)
        languages = ["Roman Urdu", "Urdu", "English"]
        language = c4.selectbox("Writing language", languages, index=languages.index(st.session_state.get("language", "Roman Urdu")))
        premise = st.text_area("Story direction", placeholder="Describe the main character, conflict, setting or twist. Leave blank to generate an original concept.", height=135)
        duration = st.slider("Target screen duration", 1, 60, 5, format="%d min")
        submitted = st.form_submit_button("DEVELOP STORY  →", use_container_width=True)
    if submitted:
        if not title.strip():
            st.error("Project title is required.")
        else:
            try:
                with st.spinner("Building the premise, conflict and emotional arc..."):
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
        _header("CURRENT DRAFT", st.session_state.title, "Review your story, then continue to character development or script production.")
        st.markdown(st.session_state.story)
        st.download_button("DOWNLOAD STORY  ↓", make_markdown_export(st.session_state.title, st.session_state.story), file_name="lolo_story.md", mime="text/markdown")


def _character_builder():
    _header("MODULE 02 / CAST", "Character development", "Build a consistent cast with clear motivations, relationships and emotional direction.")
    if not st.session_state.story:
        st.markdown('<div class="empty-state">No active story yet. Start in Story development, then return here to build your cast.</div>', unsafe_allow_html=True)
        return
    if st.button("BUILD CHARACTER PROFILES  →", type="primary"):
        with st.spinner("Developing the cast..."):
            st.session_state.characters = build_character_profiles(st.session_state.story)
    if st.session_state.characters:
        st.markdown(st.session_state.characters)
        st.download_button("DOWNLOAD CHARACTER PROFILES  ↓", make_markdown_export(st.session_state.title + " — Characters", st.session_state.characters), file_name="lolo_characters.md", mime="text/markdown")


def _script_studio():
    _header("MODULE 03 / SCREENPLAY", "Script studio", "Convert your approved story into a scene-by-scene screenplay draft.")
    if not st.session_state.story:
        st.markdown('<div class="empty-state">No active story yet. Create or load a story before opening the script studio.</div>', unsafe_allow_html=True)
        return
    with st.container(border=True):
        c1, c2 = st.columns(2)
        count = c1.slider("Scene count", 2, 40, 8)
        language = c2.selectbox("Dialogue language", ["Roman Urdu", "Urdu", "English"])
        st.caption(f"ACTIVE PROJECT  /  {st.session_state.title}")
        if st.button("GENERATE SCREENPLAY  →", type="primary", use_container_width=True):
            try:
                with st.spinner("Writing scene action, dialogue and performance notes..."):
                    st.session_state.script = generate_script(st.session_state.title, st.session_state.story, language, count)
                st.success("Screenplay draft created.")
            except Exception as exc:
                st.error(f"Script generation failed: {exc}")
    if st.session_state.script:
        st.divider()
        st.markdown(st.session_state.script)
        st.download_button("DOWNLOAD SCREENPLAY  ↓", make_markdown_export(st.session_state.title + " — Script", "", st.session_state.script), file_name="lolo_script.md", mime="text/markdown")


def _library():
    _header("PROJECT MANAGEMENT", "Story library", "Manage your saved projects and continue work from where you left off.")
    projects = list_projects()
    if not projects:
        st.markdown('<div class="empty-state">Your library is empty. Develop a story and save it here to build your project archive.</div>', unsafe_allow_html=True)
    for project in projects:
        with st.expander(f"{project['title']}  ·  {project['genre']}  ·  {project['created_at']}"):
            col1, col2 = st.columns(2)
            if col1.button("OPEN PROJECT", key=f"load_{project['id']}", use_container_width=True):
                record = get_project(project["id"])
                st.session_state.title = record["title"]
                st.session_state.story = record["story"]
                st.session_state.script = record["script"] or ""
                st.session_state.language = record["language"]
                st.session_state.genre = record["genre"]
                st.success("Project loaded into your workspace.")
            if col2.button("DELETE", key=f"delete_{project['id']}", use_container_width=True):
                delete_project(project["id"])
                st.rerun()
    st.divider()
    st.markdown("#### Save current workspace")
    if st.session_state.story:
        st.caption(f"Ready to save: **{st.session_state.title}**")
        if st.button("SAVE CURRENT PROJECT", type="primary"):
            save_project(st.session_state.title, st.session_state.get("genre", "Drama"), st.session_state.get("language", "Roman Urdu"), st.session_state.story, st.session_state.script)
            st.success("Project saved to your LOLO library.")
    else:
        st.caption("Generate or load a story before saving.")


def run_app():
    st.set_page_config(page_title="LOLO | Drama Studio", page_icon="🎬", layout="wide", initial_sidebar_state="expanded")
    initialize_database()
    _init_state()
    _styles()

    with st.sidebar:
        st.markdown('<div class="brand">LOLO</div><div class="brand-sub">STORY DEVELOPMENT STUDIO</div>', unsafe_allow_html=True)
        st.markdown('<div class="side-label">MAIN MENU</div>', unsafe_allow_html=True)
        page = st.radio(
            "Navigation",
            ["Overview", "Story development", "Character development", "Script studio", "Story library"],
            label_visibility="collapsed",
            format_func=lambda x: {
                "Overview": "⌂   Overview",
                "Story development": "✧   Story development",
                "Character development": "◉   Character development",
                "Script studio": "▤   Script studio",
                "Story library": "▣   Story library",
            }[x],
        )
        st.divider()
        st.markdown('<div class="side-label">ACTIVE PROJECT</div>', unsafe_allow_html=True)
        st.caption(st.session_state.title if st.session_state.story else "No active project")
        st.divider()
        if OPENAI_API_KEY:
            st.markdown('<div class="status"><span class="status-dot"></span>AI writing engine connected</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status"><span class="status-dot"></span>Demo environment</div>', unsafe_allow_html=True)
            st.caption("Add OPENAI_API_KEY in app secrets to enable live AI writing.")
        st.markdown(f'<div class="footer">LOLO  /  VERSION {APP_VERSION}</div>', unsafe_allow_html=True)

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
    st.markdown('<div class="footer">LOLO · PAKISTANI DRAMA DEVELOPMENT STUDIO</div>', unsafe_allow_html=True)
