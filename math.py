import tkinter as tk

NAVY = "#123e5b"
ORANGE = "#f39a2b"
LIGHT = "#eef1f3"
WHITE = "#ffffff"

state = {"current": "0", "stored": None, "op": None, "fresh": True}


def fmt(value):
    if isinstance(value, float):
        value = round(value, 10)
        if value.is_integer():
            value = int(value)
    return str(value)


def refresh():
    display.config(text=state["current"])
    if state["op"] is not None and state["stored"] is not None:
        history.config(text=f"{fmt(state['stored'])} {state['op']}")
    else:
        history.config(text="")


def reset_error(message):
    state.update(current="0", stored=None, op=None, fresh=True)
    display.config(text=message)
    history.config(text="")


def compute():
    a = state["stored"]
    b = float(state["current"])
    op = state["op"]
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "×":
        return a * b
    if b == 0:
        return None
    return a / b


def press_digit(digit):
    if state["fresh"] or state["current"] == "0":
        state["current"] = digit
    else:
        state["current"] += digit
    state["fresh"] = False
    refresh()


def press_dot():
    if state["fresh"]:
        state["current"] = "0."
        state["fresh"] = False
    elif "." not in state["current"]:
        state["current"] += "."
    refresh()


def press_op(op):
    if state["op"] is not None and not state["fresh"]:
        result = compute()
        if result is None:
            reset_error("Cannot divide by zero")
            return
        state["stored"] = float(result)
        state["current"] = fmt(result)
    elif state["op"] is None:
        state["stored"] = float(state["current"])
    state["op"] = op
    state["fresh"] = True
    refresh()


def press_equals():
    if state["op"] is None or state["fresh"]:
        return
    expression = f"{fmt(state['stored'])} {state['op']} {state['current']} ="
    result = compute()
    if result is None:
        reset_error("Cannot divide by zero")
        return
    state.update(current=fmt(result), stored=None, op=None, fresh=True)
    display.config(text=state["current"])
    history.config(text=expression)


def press_clear():
    state.update(current="0", stored=None, op=None, fresh=True)
    refresh()


def press_back():
    if state["fresh"]:
        return
    state["current"] = state["current"][:-1]
    if state["current"] in ("", "-"):
        state["current"] = "0"
        state["fresh"] = True
    refresh()


def press_sign():
    if state["current"] == "0":
        return
    if state["current"].startswith("-"):
        state["current"] = state["current"][1:]
    else:
        state["current"] = "-" + state["current"]
    refresh()


def on_key(event):
    key = event.char
    if key.isdigit():
        press_digit(key)
    elif key == ".":
        press_dot()
    elif key in "+-":
        press_op(key)
    elif key == "*":
        press_op("×")
    elif key == "/":
        press_op("÷")
    elif key in ("=", "\r"):
        press_equals()
    elif event.keysym == "BackSpace":
        press_back()
    elif event.keysym == "Escape":
        press_clear()


root = tk.Tk()
root.title("Calculator")
root.resizable(False, False)
root.configure(bg=NAVY, padx=14, pady=14)

history = tk.Label(root, text="", anchor="e", bg=NAVY, fg="#b8c7d1", font=("Segoe UI", 11))
history.grid(row=0, column=0, columnspan=4, sticky="we", padx=4)

display = tk.Label(
    root, text="0", anchor="e", bg=NAVY, fg=WHITE, font=("Segoe UI", 30, "bold")
)
display.grid(row=1, column=0, columnspan=4, sticky="we", padx=4, pady=(0, 10))

layout = [
    [("C", press_clear, "util"), ("⌫", press_back, "util"), ("±", press_sign, "util"), ("÷", lambda: press_op("÷"), "op")],
    [("7", lambda: press_digit("7"), "num"), ("8", lambda: press_digit("8"), "num"), ("9", lambda: press_digit("9"), "num"), ("×", lambda: press_op("×"), "op")],
    [("4", lambda: press_digit("4"), "num"), ("5", lambda: press_digit("5"), "num"), ("6", lambda: press_digit("6"), "num"), ("-", lambda: press_op("-"), "op")],
    [("1", lambda: press_digit("1"), "num"), ("2", lambda: press_digit("2"), "num"), ("3", lambda: press_digit("3"), "num"), ("+", lambda: press_op("+"), "op")],
]

colors = {
    "num": (WHITE, NAVY),
    "util": (LIGHT, NAVY),
    "op": (ORANGE, NAVY),
}


def make_button(text, command, kind, row, column, span=1):
    bg, fg = colors[kind]
    tk.Button(
        root,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground="#d9dee2" if kind != "op" else "#f7ac4f",
        font=("Segoe UI", 16, "bold"),
        relief="flat",
        bd=0,
        width=4 if span == 1 else 9,
        height=1,
        cursor="hand2",
    ).grid(row=row, column=column, columnspan=span, padx=3, pady=3, ipady=8, sticky="nsew")


for r, row in enumerate(layout, start=2):
    for c, (text, command, kind) in enumerate(row):
        make_button(text, command, kind, r, c)

make_button("0", lambda: press_digit("0"), "num", 6, 0, span=2)
make_button(".", press_dot, "num", 6, 2)
make_button("=", press_equals, "op", 6, 3)

root.bind("<Key>", on_key)
root.mainloop()