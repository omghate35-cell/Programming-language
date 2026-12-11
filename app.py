"""Streamlit learning studio for the Titan programming language."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from titan import TitanError, run_program
from user_database import DEFAULT_DATABASE_PATH, record_google_login


st.set_page_config(
    page_title="Titan · Language Lab",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

STARTERS = {
    "Arithmetic warm-up": "first = 12\nsecond = 4\nanswer = first + second * 2",
    "Branching · pass or retry": (
        "score = 72\n"
        "if (score >= 60) {\n"
        "    status = 1\n"
        "} else {\n"
        "    status = 0\n"
        "}"
    ),
    "Looping · count to five": (
        "total = 0\n"
        "for (i = 1; i <= 5; i = i + 1) {\n"
        "    total = total + i\n"
        "}"
    ),
    "Nested loops · multiplication grid": (
        "i = 1\ntotal = 0\n"
        "while (i <= 3) {\n"
        "    j = 1\n"
        "    while (j <= 3) {\n"
        "        total = total + (i * j)\n"
        "        j = j + 1\n"
        "    }\n"
        "    i = i + 1\n"
        "}"
    ),
}

CHALLENGES = {
    "01 · The first loop": {
        "goal": "Add the numbers 1 through 5. Finish with `total = 15`.",
        "hint": "Start `i` at 1. Keep looping while `i <= 5`; update both `total` and `i`.",
        "expected": {"total": 15},
        "starter": "i = 1\ntotal = 0\n\nwhile (i <= 5) {\n    # Add i to total, then increase i\n}",
    },
    "02 · Branch on a score": {
        "goal": "Set `badge` to 1 when `score` is at least 60, otherwise 0.",
        "hint": "Use `if (score >= 60) { ... } else { ... }`.",
        "expected": {"badge": 1},
        "starter": "score = 74\n\n# Add an if / else statement here",
    },
    "03 · Factorial builder": {
        "goal": "Use a for-loop to compute `factorial = 120` (5!).",
        "hint": "Multiply the running result by `i` on every pass from 1 to 5.",
        "expected": {"factorial": 120},
        "starter": "factorial = 1\n\n# Add a for-loop from 1 through 5",
    },
}


def load_starter() -> None:
    selected = st.session_state.get("starter_choice")
    if selected in STARTERS:
        st.session_state.source_code = STARTERS[selected]
    st.session_state.starter_choice = "Pick a starter"


def load_challenge() -> None:
    challenge = CHALLENGES[st.session_state.challenge_choice]
    st.session_state.source_code = challenge["starter"]
    st.session_state.active_page = "Playground"


def google_auth_is_configured() -> bool:
    try:
        auth_config = st.secrets["auth"]
    except (KeyError, StreamlitSecretNotFoundError):
        return False

    required_keys = (
        "client_id",
        "client_secret",
        "cookie_secret",
        "redirect_uri",
        "server_metadata_url",
    )
    return all(auth_config.get(key) for key in required_keys)


def sign_out() -> None:
    st.session_state.pop("authenticated_google_subject", None)
    st.logout()


def configured_admin_emails() -> set[str]:
    admin_emails = st.secrets.get("admin_emails", [])
    if not isinstance(admin_emails, list) or not all(
        isinstance(email, str) for email in admin_emails
    ):
        st.error("The admin_emails setting must be a list of email addresses.")
        return set()
    return {email.strip().casefold() for email in admin_emails if email.strip()}


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root { --ink:#f2f5f7; --muted:#9aa7ad; --mint:#b8f34a; --panel:#111a1d; --line:#283438; }
    html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
    .stApp { background: radial-gradient(ellipse at 75% -10%, #24342a 0, transparent 38%), #0b1113; color:var(--ink); }
    [data-testid="stSidebar"] { background:#101719; border-right:1px solid #263236; }
    [data-testid="stHeader"] { background:transparent; }
    .block-container { max-width:1420px; padding-top:2rem; padding-bottom:3rem; }
    .eyebrow { color:var(--mint); font:500 11px 'DM Mono',monospace; letter-spacing:.18em; text-transform:uppercase; }
    .hero-title { font-size:clamp(2rem,4vw,3.8rem); line-height:1.04; letter-spacing:-.06em; font-weight:800; margin:.45rem 0 .75rem; }
    .hero-copy { color:#aab6b8; font-size:1rem; max-width:680px; line-height:1.7; }
    .brand-mark { width:42px;height:42px;border-radius:13px;background:var(--mint);color:#10170a;display:flex;align-items:center;justify-content:center;font:800 21px 'DM Mono',monospace; }
    .brand-row { display:flex;align-items:center;gap:12px;margin:0 0 28px; }
    .brand-name { color:#f2f5f7;font-size:15px;font-weight:800;letter-spacing:.08em; }
    .brand-caption { color:#7f8e92;font:11px 'DM Mono',monospace;margin-top:3px; }
    .surface { background:linear-gradient(145deg,rgba(20,31,34,.97),rgba(14,22,24,.97));border:1px solid #283639;border-radius:18px;padding:20px 22px; }
    .surface-label { color:#829197;font:500 10px 'DM Mono',monospace;letter-spacing:.15em;text-transform:uppercase; }
    .surface-title { color:#eff4f1;font-size:19px;font-weight:700;letter-spacing:-.03em;margin:8px 0; }
    .surface-copy { color:#9daaad;font-size:13px;line-height:1.65; }
    .chip { display:inline-block;border:1px solid #344345;border-radius:30px;padding:6px 10px;color:#c1cdca;font:11px 'DM Mono',monospace;margin:4px 5px 0 0; }
    .step-number { color:var(--mint);font:500 12px 'DM Mono',monospace; }
    div[data-testid="stTextArea"] textarea { background:#0b1113;color:#e5f0e9;border:1px solid #2b3a3b;border-radius:12px;font:13px/1.7 'DM Mono',monospace; }
    div[data-testid="stTextArea"] textarea:focus { border-color:#b8f34a;box-shadow:0 0 0 1px #b8f34a; }
    div.stButton > button, div.stDownloadButton > button { border-radius:10px;border:1px solid #b8f34a;background:#b8f34a;color:#14200a;font-weight:800;transition:all .15s ease; }
    div.stButton > button:hover, div.stDownloadButton > button:hover { border-color:#d0ff7a;background:#d0ff7a;color:#14200a;transform:translateY(-1px); }
    div[data-testid="stMetric"] { background:#121b1d;border:1px solid #283639;border-radius:13px;padding:12px 15px; }
    div[data-testid="stMetricLabel"] { color:#92a19f; }
    div[data-testid="stMetricValue"] { color:#d5ff91; }
    [data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #263638;border-radius:10px;overflow:hidden; }
    .muted { color:#879497;font-size:12px; }
    code { color:#d5ff91 !important; background:#1b2825 !important; }
    hr { border-color:#273437; }
    </style>
    """,
    unsafe_allow_html=True,
)

auth_configured = google_auth_is_configured()
if not auth_configured or not st.user.is_logged_in:
    st.markdown('<div class="eyebrow">WELCOME TO TITAN LAB</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-title">A better way to<br><span style="color:#b8f34a">learn to code.</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-copy">Sign in with Google to open the Titan programming language studio.</div>',
        unsafe_allow_html=True,
    )
    if auth_configured:
        st.markdown("")
        st.button("Continue with Google", type="primary", on_click=st.login)
        st.caption(
            "Your Google name, email, and profile photo are saved for account identification. "
            "Your Google password and OAuth tokens are never stored."
        )
    else:
        st.info(
            "Google sign-in is not configured. Add the Streamlit [auth] settings "
            "described in the README to enable login."
        )
    st.stop()

google_identity = st.user.to_dict()
google_subject = google_identity.get("sub")
if not google_subject:
    st.error("Google did not provide an account identifier. Please sign in again.")
    st.stop()

if st.session_state.get("authenticated_google_subject") != google_subject:
    record_google_login(
        subject=google_subject,
        email=google_identity.get("email"),
        name=google_identity.get("name"),
        picture=google_identity.get("picture"),
    )
    st.session_state.authenticated_google_subject = google_subject

if "source_code" not in st.session_state:
    st.session_state.source_code = STARTERS["Looping · count to five"]
if "last_run" not in st.session_state:
    st.session_state.last_run = None
if "active_page" not in st.session_state:
    st.session_state.active_page = "Playground"
if "challenge_choice" not in st.session_state:
    st.session_state.challenge_choice = next(iter(CHALLENGES))

with st.sidebar:
    st.markdown(
        """
        <div class="brand-row">
          <div class="brand-mark">T</div>
          <div><div class="brand-name">TITAN LAB</div><div class="brand-caption">A LANGUAGE, BUILT TO LEARN</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        f"Signed in with Google as "
        f"{google_identity.get('name') or google_identity.get('email') or 'Google user'}"
    )
    st.button("Sign out", on_click=sign_out, use_container_width=True)
    signed_in_email = str(google_identity.get("email") or "").strip().casefold()
    if signed_in_email and signed_in_email in configured_admin_emails():
        database_path = Path(
            os.environ.get("TITAN_USER_DB") or DEFAULT_DATABASE_PATH
        )
        if database_path.is_file():
            st.download_button(
                "Download user database",
                data=database_path.read_bytes(),
                file_name="users.sqlite3",
                mime="application/vnd.sqlite3",
                use_container_width=True,
            )
        else:
            st.warning("The user database file was not found on this host.")
    st.markdown("---")
    st.markdown('<div class="surface-label">Workspace</div>', unsafe_allow_html=True)
    st.radio(
        "Workspace",
        ["Playground", "Learn", "Practice"],
        key="active_page",
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown('<div class="surface-label">Language status</div>', unsafe_allow_html=True)
    st.markdown(
        '<span class="chip">LEXER READY</span><span class="chip">SAFE RUNTIME</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="muted" style="margin-top:14px">Titan runs in a bounded interpreter. Your code is never passed to Python eval.</p>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.caption("TITAN · LANGUAGE LAB  /  v1.0")

st.markdown('<div class="eyebrow">YOUR FIRST LANGUAGE, ONE RUN AT A TIME</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Write it. Run it.<br><span style="color:#b8f34a">Understand it.</span></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-copy">A hands-on studio for Titan: a tiny programming language with variables, decisions, and loops. Experiment in the editor, inspect what the compiler sees, then practice one idea at a time.</div>',
    unsafe_allow_html=True,
)
st.markdown("")
feature_cols = st.columns(4)
for col, label, value in zip(
    feature_cols,
    ["LANGUAGE", "BUILDING BLOCKS", "FEEDBACK", "RUNTIME"],
    ["TITAN", "4 CORE IDEAS", "INSTANT", "BOUNDED"],
):
    with col:
        st.markdown(
            f'<div class="surface" style="padding:13px 16px"><div class="surface-label">{label}</div><div style="font-size:15px;font-weight:700;margin-top:5px">{value}</div></div>',
            unsafe_allow_html=True,
        )
st.markdown("")

page = st.session_state.active_page

if page == "Playground":
    st.markdown('<div class="surface-label">01 / THE PLAYGROUND</div>', unsafe_allow_html=True)
    left, right = st.columns([1.35, 0.85], gap="large")
    with left:
        st.markdown('<div class="surface-title">Your code, your rules.</div>', unsafe_allow_html=True)
        st.markdown('<div class="muted">Write a Titan program below. Assignments update the variable panel after each successful run.</div>', unsafe_allow_html=True)
        st.selectbox(
            "Load a starter program",
            ["Pick a starter"] + list(STARTERS),
            key="starter_choice",
            on_change=load_starter,
            label_visibility="collapsed",
        )
        with st.form("run_titan", clear_on_submit=False):
            st.text_area(
                "Titan source",
                key="source_code",
                height=340,
                label_visibility="collapsed",
                help="Titan supports arithmetic, comparisons, if/else, while, and for loops.",
            )
            run_clicked = st.form_submit_button("▶  Run Titan program", use_container_width=True)
        st.download_button(
            "↓  Download as .TI",
            data=st.session_state.source_code,
            file_name="practice.TI",
            mime="text/plain",
        )
        if run_clicked:
            try:
                tokens, environment, steps = run_program(st.session_state.source_code)
                st.session_state.last_run = {
                    "ok": True,
                    "tokens": tokens,
                    "environment": environment,
                    "steps": steps,
                }
            except TitanError as error:
                st.session_state.last_run = {"ok": False, "error": str(error)}

    with right:
        st.markdown('<div class="surface-title">Run output</div>', unsafe_allow_html=True)
        result = st.session_state.last_run
        if result is None:
            st.markdown(
                '<div class="surface"><div class="surface-label">READY WHEN YOU ARE</div><div class="surface-title">Your variables will appear here.</div><div class="surface-copy">Try the starter program, change a value, then run it to see the result.</div></div>',
                unsafe_allow_html=True,
            )
            st.markdown("")
            st.markdown('<div class="surface-label">COMPILER PIPELINE</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="surface"><div><span class="step-number">01</span> &nbsp; Lexical analysis</div><hr><div><span class="step-number">02</span> &nbsp; Syntax parsing</div><hr><div><span class="step-number">03</span> &nbsp; Safe evaluation</div></div>',
                unsafe_allow_html=True,
            )
        elif not result["ok"]:
            st.error(result["error"], icon=":material/check_circle:")
            st.caption("Check the line and column shown above, then try again.")
        else:
            env = result["environment"]
            st.success("Program finished successfully.")
            metric_a, metric_b = st.columns(2)
            metric_a.metric("Variables", len(env))
            metric_b.metric("Operations", result["steps"])
            if env:
                st.markdown('<div class="surface-label">FINAL VARIABLE STATE</div>', unsafe_allow_html=True)
                st.json(env)
            else:
                st.info("This program ran without assigning any variables.")
            with st.expander("Inspect lexer output", expanded=False):
                st.table(
                    [
                        {
                            "Token": token.kind,
                            "Value": str(token.value),
                            "Location": f"{token.line}:{token.column}",
                        }
                        for token in result["tokens"]
                    ]
                )

    with st.expander("Quick syntax reference"):
        st.markdown(
            """
            ```titan
            score = 72
            if (score >= 60) {
                badge = 1
            } else {
                badge = 0
            }

            for (i = 1; i <= 5; i = i + 1) {
                badge = badge + i
            }
            ```
            Operators: `+ - * /` and `== < > <= >=`. Use `#` for a comment.
            """
        )

elif page == "Learn":
    st.markdown('<div class="surface-label">02 / THE FIELD GUIDE</div>', unsafe_allow_html=True)
    st.markdown('<div class="surface-title">Learn Titan by building it.</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Each feature is a small new tool. Read the pattern, then open the playground and change something.</div>', unsafe_allow_html=True)
    lessons = [
        ("01", "Values & variables", "Names remember values so you can reuse and update them.", "lives = 3\nbonus = lives + 2"),
        ("02", "Expressions", "Multiplication and division happen before addition and subtraction. Parentheses make the order explicit.", "result = 4 + 3 * (8 - 6)"),
        ("03", "Make a decision", "A comparison gives an if statement a true-or-false condition. The else branch is optional.", "if (score >= 60) {\n    passed = 1\n} else {\n    passed = 0\n}"),
        ("04", "Repeat with a loop", "A while loop repeats as long as its condition stays true. Update the counter inside the block.", "i = 1\nwhile (i <= 3) {\n    total = i\n    i = i + 1\n}"),
        ("05", "Count with for", "A for loop keeps initialization, condition, and update together.", "for (i = 1; i <= 5; i = i + 1) {\n    total = total + i\n}"),
    ]
    for number, title, copy, code in lessons:
        with st.expander(f"{number}  ·  {title}", expanded=number == "01"):
            text_col, code_col = st.columns([1, 1])
            text_col.write(copy)
            code_col.code(code, language="text")
    st.info("Titan currently produces its result as the final variable state; it does not yet include print statements, functions, or strings.")

else:
    st.markdown('<div class="surface-label">03 / PRACTICE DECK</div>', unsafe_allow_html=True)
    st.markdown('<div class="surface-title">Small challenges. Real progress.</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Choose a goal, load its starter into the playground, solve it, then come back and check your result.</div>', unsafe_allow_html=True)
    st.selectbox("Choose a challenge", list(CHALLENGES), key="challenge_choice")
    challenge = CHALLENGES[st.session_state.challenge_choice]
    st.markdown(
        f'<div class="surface"><div class="surface-label">YOUR MISSION</div><div class="surface-title">{challenge["goal"]}</div><div class="surface-copy">Complete the program in the Playground, then validate the expected variable here.</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("")
    with st.expander("Need a hint?"):
        st.write(challenge["hint"])
    load_col, check_col = st.columns(2)
    load_col.button("Load starter into Playground", on_click=load_challenge, use_container_width=True)
    if check_col.button("Check my current program", use_container_width=True):
        try:
            _, environment, _ = run_program(st.session_state.source_code)
            expected = challenge["expected"]
            if all(environment.get(name) == value for name, value in expected.items()):
                st.success("Challenge complete — your program reached the target state.")
            else:
                actual = {name: environment.get(name, "not set") for name in expected}
                st.warning(f"Not quite yet. Current target values: {actual}")
        except TitanError as error:
            st.error(f"Fix the program before checking: {error}")
    st.caption("Your program runs with a 10,000-operation limit to protect against accidental infinite loops.")
