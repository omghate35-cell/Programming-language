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
for i in range(1, 6):
    total = total + i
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
- `input()` or `input(prompt)` reads the next line from program input and returns it as text
- `print(value)`
- `"left" + "right"` string concatenation
- `len(text)`
- `upper(text)`
- `lower(text)`

In the Playground, enter one input value per line in **Program input**. Each `input()` call consumes the next line; an empty line is an empty string. The optional prompt is included in run output. For example:

```titan
height = int(input("Enter height:"))
base = int(input("Enter base:"))
area = 1/2*height*base
print("Area of triangle is:", area)
```

Enter `6` and `8` on separate lines in **Program input** to calculate an area of `24.0`. `int(input(...))` converts the entered text to a number. When using the interpreter API directly, pass supplied input lines with `run_program(source, input_values=["6", "8"])`. Running a program that calls `input()` without an available line raises a `TitanRuntimeError`.

Built-in data types:

- Text: `str`, using single- or double-quoted literals
- Numbers: `int`, `float`, and `complex` (for example, `3j` or `complex(2, 3)`)
- Sequences: `list`, `tuple`, and `range`
- Mappings: `dict`
- Sets: `set` and `frozenset`
- Boolean: `bool`, with `True` and `False`
- Null: `None` (its type name is `NoneType`)

Use Python-style literals such as `[1, 2]`, `(1, 2)`, `{"name": "Ada"}`, and `{1, 2}`. Index sequences and mappings with brackets; item assignment is supported for lists and dictionaries. `type(value)` returns the Titan type name. Collection conversions are limited to 10,000 items.

## Indentation and blocks

Titan uses Python-style blocks: put a colon at the end of an `if`, `else`, `while`, `for`, or `def` header, then indent the body by four spaces. The Playground editor auto-indents when you press Enter after a colon. Tabs, unexpected indentation, and inconsistent dedents raise `TitanIndentationError`.
Curly braces are used for dictionary and set literals, not for code blocks.

```titan
if score >= 60:
    passed = 1
else:
    passed = 0
```

## Data-structure programming

Titan supports collection iteration, membership checks, slicing, common mutable collection methods, and user-defined functions:

```titan
def sum_items(items):
    total = 0
    for item in items:
        total = total + item
    return total

stack = [2, 4, 6]
stack.append(8)
has_four = 4 in stack
middle = stack[1:3]
top = stack.pop()
total = sum_items(stack)
```

Lists support `append`, `extend`, `pop`, and `remove`; sets support `add`, `remove`, and `discard`; dictionaries support `get`, `pop`, and `update`. `for item in collection:` iterates through a sequence or mapping keys. Function parameters and assignments are local; functions can read top-level variables. An explicit `return` requires a value; a function that reaches its end returns `None`. Function calls are limited to 100 nested levels.

Use `#` to start a comment. A program is limited to 10,000 interpreter operations per run.
