"""Streamlit learning studio for the Titan programming language."""

from __future__ import annotations

import streamlit as st
from streamlit_ace import st_ace

from titan import TitanError, run_program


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
        "if score >= 60:\n"
        "    status = 1\n"
        "else:\n"
        "    status = 0"
    ),
    "Looping · count to five": (
        "total = 0\n"
        "for i in range(1, 6):\n"
        "    total = total + i"
    ),
    "Nested loops · multiplication grid": (
        "i = 1\ntotal = 0\n"
        "while i <= 3:\n"
        "    j = 1\n"
        "    while j <= 3:\n"
        "        total = total + (i * j)\n"
        "        j = j + 1\n"
        "    i = i + 1\n"
    ),
    "Strings · greet a name": (
        'name = "Titan"\n'
        'greeting = "Hello, " + name\n'
        "print(greeting)"
    ),
    "Interactive · greet someone": (
        'name = input("What is your name? ")\n'
        'print("Hello, " + name)'
    ),
    "Interactive · triangle area": (
        'height = int(input("Enter height:"))\n'
        'base = int(input("Enter base:"))\n'
        "area = 1/2*height*base\n"
        'print("Area of triangle is:", area)'
    ),
    "Data types · collections": (
        'name = "Titan"\n'
        "values = [1, 2, 3]\n"
        "values[1] = 99\n"
        'profile = {"name": name}\n'
        'profile["name"] = "TITAN"\n'
        "point = (3, 4)\n"
        "steps = range(3)\n"
        "flags = {True, False}\n"
        "missing = None\n"
        "print(type(values), type(profile), type(missing))"
    ),
    "Data structures · stack and sum": (
        "def sum_items(items):\n"
        "    total = 0\n"
        "    for item in items:\n"
        "        total = total + item\n"
        "    return total\n"
        "stack = [2, 4, 6]\n"
        "stack.append(8)\n"
        "has_four = 4 in stack\n"
        "middle = stack[1:3]\n"
        "top = stack.pop()\n"
        "total = sum_items(stack)\n"
        "print(total, has_four, top)"
    ),
}

CHALLENGES = {
    "01 · The first loop": {
        "goal": "Add the numbers 1 through 5. Finish with `total = 15`.",
        "hint": "Start `i` at 1. Use `while i <= 5:` and indent updates to `total` and `i` by four spaces.",
        "expected": {"total": 15},
        "starter": "i = 1\ntotal = 0\n\nwhile i <= 5:\n    # Add i to total, then increase i",
    },
    "02 · Branch on a score": {
        "goal": "Set `badge` to 1 when `score` is at least 60, otherwise 0.",
        "hint": "Use `if score >= 60:` and indent each branch by four spaces.",
        "expected": {"badge": 1},
        "starter": "score = 74\n\n# Add an if / else statement here",
    },
    "03 · Factorial builder": {
        "goal": "Use a for-loop to compute `factorial = 120` (5!).",
        "hint": "Use `for i in range(1, 6):` and multiply the running result by `i` on each pass.",
        "expected": {"factorial": 120},
        "starter": "factorial = 1\n\n# Add a for-loop from 1 through 5",
    },
}


def load_starter() -> None:
    selected = st.session_state.get("starter_choice")
    if selected in STARTERS:
        st.session_state.source_code = STARTERS[selected]
        st.session_state.editor_version += 1
        st.session_state.program_input = {
            "Interactive · greet someone": "Ada",
            "Interactive · triangle area": "6\n8",
        }.get(selected, "")
    st.session_state.starter_choice = "Pick a starter"


def load_challenge() -> None:
    challenge = CHALLENGES[st.session_state.challenge_choice]
    st.session_state.source_code = challenge["starter"]
    st.session_state.editor_version += 1
    st.session_state.active_page = "Playground"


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

if "source_code" not in st.session_state:
    st.session_state.source_code = STARTERS["Looping · count to five"]
if "editor_version" not in st.session_state:
    st.session_state.editor_version = 0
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
        st.markdown('<div class="muted">Use four spaces to indent. Press Enter after `:` to start an indented block.</div>', unsafe_allow_html=True)
        edited_code = st_ace(
            value=st.session_state.source_code,
            language="python",
            theme="tomorrow_night",
            key=f"titan_code_editor_{st.session_state.editor_version}",
            height=340,
            tab_size=4,
            auto_update=True,
            show_gutter=True,
            show_print_margin=False,
            wrap=True,
            keybinding="vscode",
        )
        if edited_code is not None:
            st.session_state.source_code = edited_code
        st.text_area(
            "Program input",
            key="program_input",
            height=90,
            placeholder="For the triangle example, enter 6 on the first line and 8 on the second",
            help="Enter one value per line, matching the order of input() calls. Empty lines are valid empty-string inputs.",
        )
        run_clicked = st.button("▶  Run Titan program", use_container_width=True)
        st.download_button(
            "↓  Download as .TI",
            data=st.session_state.source_code,
            file_name="practice.TI",
            mime="text/plain",
        )
        if run_clicked:
            try:
                tokens, environment, steps, output = run_program(
                    st.session_state.source_code,
                    input_values=st.session_state.program_input.splitlines(),
                )
                st.session_state.last_run = {
                    "ok": True,
                    "tokens": tokens,
                    "environment": environment,
                    "steps": steps,
                    "output": output,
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
            st.error(result["error"], icon=":material/error:")
            st.caption("Check the line and column shown above, then try again.")
        else:
            env = result["environment"]
            st.success("Program finished successfully.")
            metric_a, metric_b = st.columns(2)
            metric_a.metric("Variables", len(env))
            metric_b.metric("Operations", result["steps"])
            if result["output"]:
                st.markdown('<div class="surface-label">PRINT OUTPUT</div>', unsafe_allow_html=True)
                st.code("\n".join(result["output"]))
            if env:
                st.markdown('<div class="surface-label">FINAL VARIABLE STATE</div>', unsafe_allow_html=True)
                st.code("\n".join(f"{name} = {value!r}" for name, value in env.items()))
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
            distance = abs(-12)
            name = "Titan"
            greeting = "Hello, " + name
            print(greeting)
            if score >= 60:
                badge = 1
            else:
                badge = 0

            for i in range(1, 6):
                badge = badge + i

            def sum_items(items):
                total = 0
                for item in items:
                    total = total + item
                return total
            ```
            Operators: `+ - * /` and `== < > <= >=`. Use `#` for a comment.
            Math functions: `abs`, `min`, `max`, `sqrt`, `pow`, and `round`.
            Strings: double or single quotes; `input`, `print`, `len`, `upper`, and `lower`.
            Types: `int`, `float`, `complex`, `str`, `list`, `tuple`, `range`, `dict`, `set`, `frozenset`, `bool`, and `None`.
            Data structures: `for item in collection:`, `item in collection`, slices such as `items[1:4]`, list/set/dict methods, and `def name(args):` with an indented body.
            """
        )

elif page == "Learn":
    st.markdown('<div class="surface-label">02 / THE FIELD GUIDE</div>', unsafe_allow_html=True)
    st.markdown('<div class="surface-title">Learn Titan by building it.</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Every lesson includes a complete Titan example. Read the pattern, then try it in the Playground.</div>', unsafe_allow_html=True)
    lessons = [
        ("01", "Values & variables", "Names remember values so you can reuse and update them.", "lives = 3\nbonus = lives + 2"),
        ("02", "Arithmetic & math functions", "Titan supports arithmetic and built-in math helpers.", "whole = abs(-7)\nsmallest = min(3, 8, 2)\nlargest = max(3, 8, 2)\nroot = sqrt(25)\npower = pow(2, 5)\nrounded = round(3.6)\nresult = 4 + 3 * (8 - 6)"),
        ("03", "Make a decision", "A comparison gives an if statement a true-or-false condition. The else branch is optional.", "score = 72\nif score >= 60:\n    passed = 1\nelse:\n    passed = 0"),
        ("04", "Repeat with a loop", "A while loop repeats as long as its condition stays true. Update the counter inside the block.", "i = 1\nwhile i <= 3:\n    total = i\n    i = i + 1"),
        ("05", "Count with for", "A for loop iterates over a range of numbers.", "total = 0\nfor i in range(1, 6):\n    total = total + i"),
        ("06", "Strings, input & output", "Create strings, read a line with input(), print output, and use string helpers.", 'name = input("What is your name? ")\ngreeting = "Hello, " + name\nsize = len(greeting)\nshout = upper(name)\nquiet = lower("LOUD")\nprint(greeting, size, shout, quiet)'),
        ("07", "Integer, float & complex", "Use the three numeric types and convert values with their constructors.", 'count = int("12")\nprice = float("2.5")\npoint = complex(3, 4)\nconverted = complex(2)\nprint(type(count), type(price), type(point))'),
        ("08", "Lists", "Lists are mutable ordered sequences. Read and update an item by index.", "scores = [10, 20, 30]\nfirst = scores[0]\nscores[1] = 25\nprint(first, scores)"),
        ("09", "Tuples & ranges", "Tuples are fixed ordered values; range creates a sequence of integers.", "point = (3, 4)\nx = point[0]\nsteps = range(1, 6, 2)\nthird_step = steps[1]\nprint(x, third_step, len(steps))"),
        ("10", "Dictionaries", "Dictionaries map keys to values. Read and update entries by key.", 'person = {"name": "Ada", "score": 8}\nname = person["name"]\nperson["score"] = 10\nprint(name, person["score"])'),
        ("11", "Sets & frozensets", "Sets keep unique values; a frozenset is an immutable set.", 'colors = {"red", "blue", "red"}\nfixed = frozenset(["green", "gold"])\nprint(len(colors), type(fixed))'),
        ("12", "Booleans & None", "Use `True` and `False` for truth values and `None` for an absent value.", 'active = bool(1)\npaused = False\nresult = None\nprint(type(active), type(paused), type(result))'),
        ("13", "Collection conversions & type()", "Construct collections from existing sequences and check a value's type.", 'values = [1, 2, 2]\nunique = set(values)\nfixed = tuple(values)\nlookup = dict([("answer", 42)])\nprint(type(unique), type(fixed), lookup["answer"])'),
        ("14", "Iterate over a collection", "A for-in loop visits each item in a sequence or each key in a dictionary.", "values = [2, 4, 6]\ntotal = 0\nfor value in values:\n    total = total + value\nprint(total)"),
        ("15", "Membership with in", "Use `in` to check whether a value is present in a collection or dictionary key set.", 'values = [2, 4, 6]\nhas_four = 4 in values\nperson = {"name": "Ada"}\nhas_name = "name" in person\nprint(has_four, has_name)'),
        ("16", "Slices", "Slices select a range of sequence items; list slices can also be updated.", "values = [10, 20, 30, 40, 50]\nmiddle = values[1:4]\nevery_other = values[::2]\nvalues[1:3] = [21, 31]\nprint(middle, every_other, values)"),
        ("17", "List methods", "Grow, combine, remove, and retrieve items with the supported list methods.", "items = [1, 2]\nitems.append(3)\nitems.extend([4, 5])\nremoved = items.remove(2)\nlast = items.pop()\nprint(items, last)"),
        ("18", "Set methods", "Add unique items, remove a present item, or discard an item if it may be absent.", 'tags = {"red"}\ntags.add("blue")\ntags.remove("red")\ntags.discard("missing")\nprint(tags)'),
        ("19", "Dictionary methods", "Use get for optional keys, update to merge entries, and pop to remove and return a value.", 'person = {"name": "Ada"}\nscore = person.get("score", 0)\nperson.update({"score": 10})\nname = person.pop("name")\nprint(name, score, person["score"])'),
        ("20", "Functions & return", "Define reusable functions with parameters and return a value. Recursive calls work too.", "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\nanswer = factorial(5)\nprint(answer)"),
    ]
    for number, title, copy, code in lessons:
        with st.expander(f"{number}  ·  {title}", expanded=number == "01"):
            text_col, code_col = st.columns([1, 1])
            text_col.write(copy)
            code_col.code(code, language="text")
    st.info("Titan runs bounded programs with collection operations and user-defined functions. Calls are limited to 100 nested levels.")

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
            _, environment, _, _ = run_program(st.session_state.source_code)
            expected = challenge["expected"]
            if all(environment.get(name) == value for name, value in expected.items()):
                st.success("Challenge complete — your program reached the target state.")
            else:
                actual = {name: environment.get(name, "not set") for name in expected}
                st.warning(f"Not quite yet. Current target values: {actual}")
        except TitanError as error:
            st.error(f"Fix the program before checking: {error}")
    st.caption("Your program runs with a 10,000-operation limit to protect against accidental infinite loops.")
