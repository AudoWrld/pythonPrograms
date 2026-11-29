import ast
import math
import operator
import re
import tkinter as tk

NAVY = "#123e5b"
ORANGE = "#f39a2b"
LIGHT = "#eef1f3"
WHITE = "#ffffff"
SCI = "#1d4f73"
MUTED = "#b8c7d1"
ERR = "#ff8a80"

OPS = "+−×÷^"
NUM = r"(?:\d+\.?\d*|\.\d+)(?:E[-−+]?\d+)?"
NUM_END = re.compile(NUM + "$")
UNNEG = re.compile(r"\(−(" + NUM + ")$")
FUNC_END = re.compile(r"(?:asin|acos|atan|sin|cos|tan|ln|log|√|fact)\($")
TOKENS = re.compile(r"(?:\d+\.?\d*|\.\d+)(?:E[-+]?\d+)?|[a-z]+|[-+*/^()%]")

state = {
    "expr": "",
    "fresh": False,
    "angle": "DEG",
    "inv": False,
    "memory": 0.0,
    "ans": 0.0,
}


def to_rad(x):
    return math.radians(x) if state["angle"] == "DEG" else x


def from_rad(x):
    return round(math.degrees(x) if state["angle"] == "DEG" else x, 12)


def tan(x):
    if state["angle"] == "DEG" and (x - 90) % 180 == 0:
        raise ValueError
    return round(math.tan(to_rad(x)), 12)


def fact(x):
    if x != int(x) or x < 0 or x > 1000:
        raise ValueError
    return float(math.factorial(int(x)))


FUNCS = {
    "sin": lambda x: round(math.sin(to_rad(x)), 12),
    "cos": lambda x: round(math.cos(to_rad(x)), 12),
    "tan": tan,
    "asin": lambda x: from_rad(math.asin(x)),
    "acos": lambda x: from_rad(math.acos(x)),
    "atan": lambda x: from_rad(math.atan(x)),
    "ln": math.log,
    "log": math.log10,
    "sqrt": math.sqrt,
    "fact": fact,
}

CONSTS = {"pi": math.pi, "e": math.e}

BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def closes_value(token):
    return token == ")" or token in CONSTS or token[0].isdigit() or token[0] == "."


def prepare(expr):
    text = (
        expr.replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("π", " pi ")
        .replace("√", " sqrt ")
    )
    out = []
    for token in TOKENS.findall(text):
        if token == "%":
            out += ["*", "(", "1", "/", "100", ")"]
            continue
        starts_value = token == "(" or token[0].isalpha() or token[0].isdigit() or token[0] == "."
        if out and closes_value(out[-1]) and starts_value:
            out.append("*")
        out.append("**" if token == "^" else token)
    missing = out.count("(") - out.count(")")
    out += [")"] * max(missing, 0)
    return " ".join(out)


def walk(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
        left = walk(node.left)
        right = walk(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100000:
            raise OverflowError
        value = BINARY[type(node.op)](left, right)
        if isinstance(value, complex):
            raise ValueError
        return value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = walk(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.Name) and node.id in CONSTS:
        return CONSTS[node.id]
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in FUNCS
        and len(node.args) == 1
        and not node.keywords
    ):
        return FUNCS[node.func.id](walk(node.args[0]))
    raise ValueError


def evaluate(expr):
    tree = ast.parse(prepare(expr), mode="eval")
    value = walk(tree.body)
    if math.isnan(value):
        raise ValueError
    if math.isinf(value):
        raise OverflowError
    return value


def error_message(exc):
    if isinstance(exc, ZeroDivisionError):
        return "Cannot divide by zero"
    if isinstance(exc, OverflowError):
        return "Result too large"
    if isinstance(exc, ValueError):
        return "Invalid input"
    return "Invalid expression"


def fmt(value):
    value = float(format(value, ".12g"))
    if value == int(value) and abs(value) < 1e15:
        return str(int(value)).replace("-", "−")
    text = format(value, ".12g")
    text = re.sub(
        r"e([-+]?)0*(\d+)",
        lambda m: "E" + ("−" if m.group(1) == "-" else "") + m.group(2),
        text,
    )
    return text.replace("-", "−")


def ends_value(expr):
    return bool(expr) and (expr[-1].isdigit() or expr[-1] in ")%πe.")


def refresh():
    text = state["expr"] or "0"
    size = 30 if len(text) <= 12 else 22 if len(text) <= 18 else 16 if len(text) <= 28 else 12
    display.config(text=text, font=("Segoe UI", size, "bold"))
    shown = ""
    if state["expr"] and not state["fresh"]:
        try:
            result = fmt(evaluate(state["expr"]))
            if result != state["expr"]:
                shown = result
        except Exception:
            shown = ""
    preview.config(text=shown, fg=MUTED)
    badge.config(text=state["angle"] + ("   M" if state["memory"] != 0 else ""))
    deg_button.config(text=state["angle"])
    if state["inv"]:
        inv_button.config(bg=ORANGE, fg=NAVY, activebackground="#f7ac4f", activeforeground=NAVY)
    else:
        inv_button.config(bg=SCI, fg=WHITE, activebackground="#2a6590", activeforeground=WHITE)


def begin():
    if state["fresh"]:
        state.update(expr="", fresh=False)


def press_digit(digit):
    begin()
    expr = state["expr"]
    if re.search(r"(?<![\d.])0$", expr):
        expr = expr[:-1]
    state["expr"] = expr + digit
    refresh()


def press_dot():
    begin()
    expr = state["expr"]
    match = NUM_END.search(expr)
    if match is None:
        expr += "0."
    elif "." in match.group() or "E" in match.group():
        return
    else:
        expr += "."
    state["expr"] = expr
    refresh()


def press_op(symbol):
    expr = state["expr"]
    state["fresh"] = False
    if expr == "":
        expr = "−" if symbol == "−" else "0" + symbol
    elif expr[-1] in OPS:
        if symbol == "−" and expr[-1] in "×÷^":
            expr += symbol
        elif len(expr) == 1:
            return
        else:
            expr = expr[:-1] + symbol
    elif expr[-1] == "(":
        if symbol != "−":
            return
        expr += symbol
    else:
        expr += symbol
    state["expr"] = expr
    refresh()


def press_func(prefix):
    if state["fresh"]:
        state.update(expr=prefix + state["expr"] + ")", fresh=False)
    else:
        state["expr"] += prefix
    refresh()


def press_const(symbol):
    begin()
    state["expr"] += symbol
    refresh()


def press_open():
    begin()
    state["expr"] += "("
    refresh()


def press_close():
    expr = state["expr"]
    if expr and expr.count("(") > expr.count(")") and expr[-1] not in OPS + "(":
        state["expr"] = expr + ")"
        state["fresh"] = False
        refresh()


def press_percent():
    if ends_value(state["expr"]):
        state["expr"] += "%"
        state["fresh"] = False
        refresh()


def press_square():
    if ends_value(state["expr"]):
        state["expr"] += "^2"
        state["fresh"] = False
        refresh()


def press_sign():
    expr = state["expr"]
    match = UNNEG.search(expr)
    if match:
        expr = expr[: match.start()] + match.group(1)
    else:
        match = NUM_END.search(expr)
        if match is None:
            return
        expr = expr[: match.start()] + "(−" + match.group()
    state.update(expr=expr, fresh=False)
    refresh()


def press_clear():
    state.update(expr="", fresh=False)
    history.config(text="")
    refresh()


def press_back():
    if state["fresh"]:
        return
    expr = state["expr"]
    match = FUNC_END.search(expr)
    state["expr"] = expr[: match.start()] if match else expr[:-1]
    refresh()


def press_ans():
    begin()
    state["expr"] += fmt(state["ans"])
    refresh()


def press_equals():
    expr = state["expr"]
    if not expr or state["fresh"]:
        return
    try:
        value = evaluate(expr)
    except Exception as exc:
        refresh()
        preview.config(text=error_message(exc), fg=ERR)
        return
    history.config(text=expr + " =")
    state.update(expr=fmt(value), fresh=True, ans=value)
    refresh()


def mem_clear():
    state["memory"] = 0.0
    refresh()


def mem_recall():
    begin()
    state["expr"] += fmt(state["memory"])
    refresh()


def mem_add():
    if not state["expr"]:
        return
    try:
        state["memory"] += evaluate(state["expr"])
    except Exception:
        return
    refresh()


def toggle_angle():
    state["angle"] = "RAD" if state["angle"] == "DEG" else "DEG"
    refresh()


def toggle_inv():
    state["inv"] = not state["inv"]
    for button, label, inv_label, _, _ in func_buttons:
        button.config(text=inv_label if state["inv"] else label)
    refresh()


def on_key(event):
    key, sym = event.char, event.keysym
    if sym in ("Return", "KP_Enter") or key == "=":
        press_equals()
    elif sym == "BackSpace":
        press_back()
    elif sym == "Escape":
        press_clear()
    elif key and key in "0123456789":
        press_digit(key)
    elif key == ".":
        press_dot()
    elif key in key_ops:
        press_op(key_ops[key])
    elif key == "(":
        press_open()
    elif key == ")":
        press_close()
    elif key == "%":
        press_percent()


key_ops = {"+": "+", "-": "−", "*": "×", "/": "÷", "^": "^"}

root = tk.Tk()
root.title("Calculator")
root.resizable(False, False)
root.configure(bg=NAVY, padx=14, pady=14)

for column in range(5):
    root.grid_columnconfigure(column, weight=1, uniform="col")

badge = tk.Label(root, text="DEG", anchor="w", width=1, bg=NAVY, fg=ORANGE, font=("Segoe UI", 10, "bold"))
badge.grid(row=0, column=0, columnspan=2, sticky="we", padx=4)

history = tk.Label(root, text="", anchor="e", width=1, bg=NAVY, fg=MUTED, font=("Segoe UI", 11))
history.grid(row=0, column=2, columnspan=3, sticky="we", padx=4)

display_frame = tk.Frame(root, bg=NAVY, height=60)
display_frame.grid(row=1, column=0, columnspan=5, sticky="we", padx=4)
display_frame.pack_propagate(False)

display = tk.Label(display_frame, text="0", anchor="e", bg=NAVY, fg=WHITE, font=("Segoe UI", 30, "bold"))
display.pack(fill="both", expand=True)

preview = tk.Label(root, text="", anchor="e", width=1, bg=NAVY, fg=MUTED, font=("Segoe UI", 13))
preview.grid(row=2, column=0, columnspan=5, sticky="we", padx=4, pady=(0, 10))

colors = {
    "num": (WHITE, NAVY, "#d9dee2"),
    "util": (LIGHT, NAVY, "#d9dee2"),
    "op": (ORANGE, NAVY, "#f7ac4f"),
    "sci": (SCI, WHITE, "#2a6590"),
}


def make_button(text, command, kind, row, column, span=1):
    bg, fg, active = colors[kind]
    button = tk.Button(
        root,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=active,
        activeforeground=fg,
        font=("Segoe UI", 13, "bold"),
        relief="flat",
        bd=0,
        width=5,
        cursor="hand2",
        takefocus=0,
    )
    button.grid(row=row, column=column, columnspan=span, padx=3, pady=3, ipady=7, sticky="nsew")
    return button


deg_button = make_button("DEG", toggle_angle, "sci", 3, 0)
inv_button = make_button("Inv", toggle_inv, "sci", 3, 1)
make_button("MC", mem_clear, "sci", 3, 2)
make_button("MR", mem_recall, "sci", 3, 3)
make_button("M+", mem_add, "sci", 3, 4)

func_specs = [
    ("sin", "sin⁻¹", "sin(", "asin("),
    ("cos", "cos⁻¹", "cos(", "acos("),
    ("tan", "tan⁻¹", "tan(", "atan("),
    ("ln", "eˣ", "ln(", "e^("),
    ("log", "10ˣ", "log(", "10^("),
]

func_buttons = []
for column, (label, inv_label, prefix, inv_prefix) in enumerate(func_specs):
    button = make_button(
        label,
        lambda p=prefix, q=inv_prefix: press_func(q if state["inv"] else p),
        "sci",
        4,
        column,
    )
    func_buttons.append((button, label, inv_label, prefix, inv_prefix))

make_button("π", lambda: press_const("π"), "sci", 5, 0)
make_button("e", lambda: press_const("e"), "sci", 5, 1)
make_button("√", lambda: press_func("√("), "sci", 5, 2)
make_button("x²", press_square, "sci", 5, 3)
make_button("n!", lambda: press_func("fact("), "sci", 5, 4)

make_button("C", press_clear, "util", 6, 0)
make_button("⌫", press_back, "util", 6, 1)
make_button("(", press_open, "util", 6, 2)
make_button(")", press_close, "util", 6, 3)
make_button("÷", lambda: press_op("÷"), "op", 6, 4)

make_button("7", lambda: press_digit("7"), "num", 7, 0)
make_button("8", lambda: press_digit("8"), "num", 7, 1)
make_button("9", lambda: press_digit("9"), "num", 7, 2)
make_button("xʸ", lambda: press_op("^"), "sci", 7, 3)
make_button("×", lambda: press_op("×"), "op", 7, 4)

make_button("4", lambda: press_digit("4"), "num", 8, 0)
make_button("5", lambda: press_digit("5"), "num", 8, 1)
make_button("6", lambda: press_digit("6"), "num", 8, 2)
make_button("%", press_percent, "util", 8, 3)
make_button("−", lambda: press_op("−"), "op", 8, 4)

make_button("1", lambda: press_digit("1"), "num", 9, 0)
make_button("2", lambda: press_digit("2"), "num", 9, 1)
make_button("3", lambda: press_digit("3"), "num", 9, 2)
make_button("±", press_sign, "util", 9, 3)
make_button("+", lambda: press_op("+"), "op", 9, 4)

make_button("0", lambda: press_digit("0"), "num", 10, 0, span=2)
make_button(".", press_dot, "num", 10, 2)
make_button("Ans", press_ans, "util", 10, 3)
make_button("=", press_equals, "op", 10, 4)

root.bind("<Key>", on_key)
refresh()
root.mainloop()