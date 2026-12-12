# Titan Language Lab

A Streamlit playground and beginner's guide for Titan, a small teaching language with variables, arithmetic, comparisons, conditionals, and loops.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

The interpreter has no dependency on Python `eval`; programs are tokenized, parsed, and run in a bounded interpreter.

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `app.py`.
4. Deploy. Streamlit installs the packages from `requirements.txt`.

## Titan quick start

```titan
total = 0
for (i = 1; i <= 5; i = i + 1) {
    total = total + i
}
```

Open the **Learn** page for syntax examples and **Practice** for guided challenges. The Playground shows final variable values and lets you inspect the token stream.

Supported operators: `+`, `-`, `*`, `/`, `==`, `<`, `>`, `<=`, and `>=`.

Built-in math functions:

- `abs(number)`
- `min(number1, number2, ...)`
- `max(number1, number2, ...)`
- `sqrt(number)`
- `pow(number, exponent)`
- `round(number)`

Built-in string and output functions:

- `"text"` or `'text'` string literals
- `print(value)`
- `"left" + "right"` string concatenation
- `len(text)`
- `upper(text)`
- `lower(text)`

Use `#` to start a comment. A program is limited to 10,000 interpreter operations per run.
