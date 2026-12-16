import math
import tkinter as tk


PAPER = "#f2f0e9"
INK = "#202820"
MUTED = "#788076"
WHITE = "#fffefa"
GREEN = "#245c45"
LIME = "#d8ef82"


def calculate(left: float, right: float, operator: str) -> float:
    if not math.isfinite(left) or not math.isfinite(right):
        raise ArithmeticError("Operands must be finite numbers")

    if operator == "+":
        result = left + right
    elif operator == "−":
        result = left - right
    elif operator == "×":
        result = left * right
    elif operator == "÷":
        if right == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        result = left / right
    elif operator != "+":
        raise ValueError(f"Unknown operator: {operator}")

    if not math.isfinite(result):
        raise OverflowError("The result is outside the supported range")
    return result


def format_result(value: float) -> str:
    if not math.isfinite(value):
        return "Error"
    rounded = float(format(value, ".11g"))
    return str(0 if rounded == 0 else rounded)


class CalculatorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.current_value = "0"
        self.stored_value: float | None = None
        self.pending_operator: str | None = None
        self.replace_current = False
        self.last_operand: float | None = None
        self.last_operator: str | None = None
        self.display_value = tk.StringVar(value=self.current_value)
        self.expression_value = tk.StringVar(value="")
        self.operator_buttons: dict[str, tk.Button] = {}

        root.title("Field Notes Calculator")
        root.configure(background=PAPER)
        root.geometry("390x590")
        root.minsize(320, 500)

        self.build_interface()
        root.bind_all("<Key>", self.handle_keypress)

    def build_interface(self) -> None:
        container = tk.Frame(self.root, background=WHITE, padx=20, pady=20)
        container.pack(fill="both", expand=True, padx=16, pady=16)
        container.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="key")

        header = tk.Frame(container, background=WHITE)
        header.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 10))
        mark = tk.Label(
            header,
            text="+",
            background=GREEN,
            foreground=WHITE,
            font=("Consolas", 13, "bold"),
            width=2,
            pady=3,
        )
        mark.pack(side="left", padx=(0, 9))
        tk.Label(
            header,
            text="FIELD NOTES",
            background=WHITE,
            foreground=INK,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        tk.Label(
            header,
            text="NO. 001 / CALC",
            background=WHITE,
            foreground=MUTED,
            font=("Consolas", 8),
        ).pack(side="right")

        tk.Frame(container, height=1, background="#d9ddd3").grid(
            row=1, column=0, columnspan=4, sticky="ew"
        )
        tk.Label(
            container,
            textvariable=self.expression_value,
            anchor="e",
            background=WHITE,
            foreground=MUTED,
            font=("Consolas", 10),
        ).grid(row=2, column=0, columnspan=4, sticky="ew", pady=(22, 0))
        tk.Label(
            container,
            textvariable=self.display_value,
            anchor="e",
            background=WHITE,
            foreground=INK,
            font=("Consolas", 30),
            height=2,
        ).grid(row=3, column=0, columnspan=4, sticky="ew", pady=(0, 12))

        keys = [
            [("AC", "clear"), ("+/−", "sign"), ("%", "percent"), ("÷", "operator")],
            [("7", "digit"), ("8", "digit"), ("9", "digit"), ("×", "operator")],
            [("4", "digit"), ("5", "digit"), ("6", "digit"), ("−", "operator")],
            [("1", "digit"), ("2", "digit"), ("3", "digit"), ("+", "operator")],
            [("0", "zero"), (".", "decimal"), ("=", "equals")],
        ]

        for row_index, row_keys in enumerate(keys, start=4):
            for column_index, (label, kind) in enumerate(row_keys):
                button = self.make_button(container, label, kind)
                column_span = 2 if kind == "zero" else 1
                button.grid(
                    row=row_index,
                    column=column_index,
                    columnspan=column_span,
                    sticky="nsew",
                    padx=4,
                    pady=4,
                    ipady=10,
                )

        for row_index in range(4, 9):
            container.grid_rowconfigure(row_index, weight=1, uniform="key")

        footer = tk.Frame(container, background=WHITE)
        footer.grid(row=9, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        tk.Label(
            footer,
            text="BASIC ARITHMETIC",
            background=WHITE,
            foreground=MUTED,
            font=("Consolas", 8),
        ).pack(side="left")
        tk.Label(
            footer,
            text="KEYBOARD READY",
            background=WHITE,
            foreground=MUTED,
            font=("Consolas", 8),
        ).pack(side="right")

    def make_button(self, parent: tk.Widget, label: str, kind: str) -> tk.Button:
        if kind in {"clear", "sign", "percent", "zero"}:
            background, foreground = "#e9eee5", GREEN
            font = ("Segoe UI", 12, "bold")
        elif kind == "operator":
            background, foreground = "#e3ebe1", GREEN
            font = ("Segoe UI", 17, "bold")
        elif kind == "equals":
            background, foreground = LIME, INK
            font = ("Segoe UI", 19, "bold")
        else:
            background, foreground = "#f1f2ed", INK
            font = ("Segoe UI", 15, "bold")

        button = tk.Button(
            parent,
            text=label,
            background=background,
            foreground=foreground,
            activebackground="#c9e36a" if kind == "equals" else "#e7eae2",
            activeforeground=foreground,
            relief="flat",
            borderwidth=0,
            font=font,
            command=lambda: self.press(label, kind),
            takefocus=False,
        )
        if kind == "operator":
            self.operator_buttons[label] = button
        return button

    def render(self) -> None:
        self.display_value.set(self.current_value)
        for operator, button in self.operator_buttons.items():
            button.configure(
                background=GREEN if operator == self.pending_operator else "#e3ebe1",
                foreground=WHITE if operator == self.pending_operator else GREEN,
            )

    def input_digit(self, digit: str) -> None:
        if self.current_value == "Error" or self.replace_current:
            self.current_value = digit
            self.replace_current = False
            if self.pending_operator is None:
                self.expression_value.set("")
        elif len(self.current_value.replace("-", "").replace(".", "")) < 12:
            self.current_value = digit if self.current_value == "0" else self.current_value + digit
        self.render()

    def input_decimal(self) -> None:
        if self.current_value == "Error" or self.replace_current:
            self.current_value = "0."
            self.replace_current = False
            if self.pending_operator is None:
                self.expression_value.set("")
        elif "." not in self.current_value:
            self.current_value += "."
        self.render()

    def choose_operator(self, operator: str) -> None:
        if self.current_value == "Error":
            self.clear_all()
        value = float(self.current_value)

        if self.pending_operator and not self.replace_current:
            try:
                result = calculate(self.stored_value, value, self.pending_operator)
                self.current_value = format_result(result)
                self.stored_value = result
            except (ArithmeticError, ValueError):
                self.show_error()
                return
        else:
            self.stored_value = value

        self.pending_operator = operator
        self.replace_current = True
        self.last_operator = None
        self.last_operand = None
        self.expression_value.set(f"{self.current_value} {operator}")
        self.render()

    def equals(self) -> None:
        if self.current_value == "Error":
            return
        operator = self.pending_operator or self.last_operator
        if operator is None:
            return

        if self.pending_operator:
            left = self.stored_value
            right = float(self.current_value)
        else:
            left = float(self.current_value)
            right = self.last_operand
        if left is None or right is None:
            return

        shown_left = format_result(left)
        shown_right = format_result(right)
        try:
            result = calculate(left, right, operator)
        except (ArithmeticError, ValueError):
            self.expression_value.set(f"{shown_left} {operator} {shown_right} =")
            self.show_error()
            return

        self.current_value = format_result(result)
        self.expression_value.set(f"{shown_left} {operator} {shown_right} =")
        self.last_operator = operator if self.current_value != "Error" else None
        self.last_operand = right if self.current_value != "Error" else None
        self.pending_operator = None
        self.stored_value = None
        self.replace_current = True
        self.render()

    def show_error(self) -> None:
        self.current_value = "Error"
        self.stored_value = None
        self.pending_operator = None
        self.last_operand = None
        self.last_operator = None
        self.replace_current = True
        self.render()

    def clear_all(self) -> None:
        self.current_value = "0"
        self.stored_value = None
        self.pending_operator = None
        self.replace_current = False
        self.last_operand = None
        self.last_operator = None
        self.expression_value.set("")
        self.render()

    def backspace(self) -> None:
        if self.current_value == "Error":
            self.clear_all()
        elif not self.replace_current:
            self.current_value = self.current_value[:-1] or "0"
            if self.current_value == "-":
                self.current_value = "0"
            self.render()

    def press(self, label: str, kind: str) -> None:
        if kind in {"digit", "zero"}:
            self.input_digit(label)
        elif kind == "decimal":
            self.input_decimal()
        elif kind == "operator":
            self.choose_operator(label)
        elif kind == "equals":
            self.equals()
        elif kind == "clear":
            self.clear_all()
        elif kind == "sign" and self.current_value != "Error":
            self.current_value = format_result(-float(self.current_value))
            self.render()
        elif kind == "percent" and self.current_value != "Error":
            self.current_value = format_result(float(self.current_value) / 100)
            self.render()

    def handle_keypress(self, event: tk.Event) -> str | None:
        if event.char.isdigit():
            self.input_digit(event.char)
        elif event.char in {".", ","}:
            self.input_decimal()
        elif event.char in {"+", "-", "*", "/"}:
            operator = {"-": "−", "*": "×", "/": "÷"}.get(event.char, event.char)
            self.choose_operator(operator)
        elif event.char == "%":
            self.press("%", "percent")
        elif event.keysym in {"Return", "KP_Enter", "equal"}:
            self.equals()
        elif event.keysym == "BackSpace":
            self.backspace()
        elif event.keysym in {"Escape", "Delete"}:
            self.clear_all()
        else:
            return None
        return "break"


def main() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()