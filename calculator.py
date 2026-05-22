#!/usr/bin/env python3
"""TUI Calculator - geek style, compact, yellow border."""

import math
from textual.app import App, ComposeResult
from textual.containers import Grid, Vertical
from textual.widgets import Button, Input, Static
from textual.binding import Binding


class Calculator(App):
    CSS = """
    Screen {
        align: center middle;
        background: $background;
    }

    #calculator {
        width: 44;
        height: auto;
        border: round yellow;
        padding: 0 1;
        background: $background;
    }

    #history {
        height: 3;
        padding: 0 1;
        color: $text-muted;
    }

    #expression-input {
        border: none !important;
        background: $background !important;
        background-tint: transparent !important;
        padding: 0 1;
        margin: 0;
        height: 1;
    }

    #expression-input:focus {
        border: none !important;
        background: $background !important;
        background-tint: transparent !important;
    }

    #button-grid {
        grid-size: 5 5;
        grid-gutter: 0;
        height: auto;
        padding: 0;
        margin-top: 1;
    }

    Button {
        width: 100%;
        min-width: 6;
        height: 1;
        border: none !important;
        border-top: none !important;
        border-bottom: none !important;
        background: $background !important;
        background-tint: transparent !important;
        color: $text;
        text-style: none;
        margin: 0;
        padding: 0;
    }

    Button:hover {
        background: yellow 20% !important;
        color: yellow;
    }

    Button:focus {
        background: $background !important;
        background-tint: transparent !important;
        color: $text;
        text-style: none;
    }

    Button.-active {
        background: $background !important;
        background-tint: transparent !important;
        color: yellow;
        tint: transparent !important;
    }

    .op {
        color: yellow;
    }
    """

    BINDINGS = [
        Binding("escape", "quit", "Quit"),
        Binding("enter", "evaluate", "Calc"),
        Binding("ctrl+l", "clear", "Clear"),
    ]

    def compose(self) -> ComposeResult:
        with Vertical(id="calculator"):
            yield Static("", id="history")
            yield Input(placeholder="expression", id="expression-input")
            with Grid(id="button-grid"):
                yield Button("C", id="b-c")
                yield Button("(", id="b-lp", classes="op")
                yield Button(")", id="b-rp", classes="op")
                yield Button("^", id="b-pow", classes="op")
                yield Button("DEL", id="b-del")
                yield Button("7", id="b-7")
                yield Button("8", id="b-8")
                yield Button("9", id="b-9")
                yield Button("/", id="b-div", classes="op")
                yield Button("√", id="b-sqrt", classes="op")
                yield Button("4", id="b-4")
                yield Button("5", id="b-5")
                yield Button("6", id="b-6")
                yield Button("*", id="b-mul", classes="op")
                yield Button("%", id="b-mod", classes="op")
                yield Button("1", id="b-1")
                yield Button("2", id="b-2")
                yield Button("3", id="b-3")
                yield Button("-", id="b-sub", classes="op")
                yield Button("±", id="b-neg", classes="op")
                yield Button("0", id="b-0")
                yield Button(".", id="b-dot")
                yield Button("+", id="b-add", classes="op")
                yield Button("=", id="b-eq", classes="op")
                yield Button("ANS", id="b-ans")

    def on_mount(self) -> None:
        self.last_answer = "0"
        self.query_one("#expression-input", Input).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        inp = self.query_one("#expression-input", Input)

        char_map = {
            "b-0": "0", "b-1": "1", "b-2": "2", "b-3": "3",
            "b-4": "4", "b-5": "5", "b-6": "6", "b-7": "7",
            "b-8": "8", "b-9": "9", "b-dot": ".",
            "b-add": "+", "b-sub": "-", "b-mul": "*",
            "b-div": "/", "b-pow": "^", "b-lp": "(",
            "b-rp": ")", "b-mod": "%",
        }

        if bid == "b-c":
            inp.value = ""
            self.query_one("#history", Static).update("")
        elif bid == "b-del":
            inp.value = inp.value[:-1]
        elif bid == "b-eq":
            self._evaluate()
        elif bid == "b-neg":
            if inp.value.startswith("-"):
                inp.value = inp.value[1:]
            else:
                inp.value = "-" + inp.value
        elif bid == "b-ans":
            inp.value += self.last_answer
        elif bid == "b-sqrt":
            inp.value += "sqrt("
        elif bid in char_map:
            inp.value += char_map[bid]

        inp.focus()

    def action_evaluate(self) -> None:
        self._evaluate()

    def action_clear(self) -> None:
        self.query_one("#expression-input", Input).value = ""
        self.query_one("#history", Static).update("")

    def _evaluate(self) -> None:
        inp = self.query_one("#expression-input", Input)
        expr = inp.value.strip()
        history = self.query_one("#history", Static)
        if not expr:
            return
        try:
            result = self._safe_eval(expr)
            if result == int(result):
                result_str = str(int(result))
            else:
                result_str = f"{result:.10g}"
            self.last_answer = result_str
            history.update(f" {expr} = {result_str}")
            inp.value = result_str
        except ZeroDivisionError:
            history.update(" Error: div by zero")
        except Exception:
            history.update(" Error: bad expression")

    def _safe_eval(self, expr: str) -> float:
        expr = expr.replace("^", "**")
        expr = expr.replace("sqrt", "math.sqrt")
        clean = expr.replace("math.sqrt", "").replace("**", "")
        allowed = set("0123456789.+-*/()% \t")
        for ch in clean:
            if ch not in allowed:
                raise ValueError(f"Invalid: {ch}")
        result = eval(expr, {"__builtins__": {}}, {"math": math})
        return float(result)


if __name__ == "__main__":
    Calculator().run()
