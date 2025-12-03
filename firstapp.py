#!/usr/bin/env python3
"""
streamlit_calculator.py

Single-file Streamlit app: Simple calculator with history and
links to GitHub + ready to deploy on share.streamlit.io.

How to use:
1. Save this file as streamlit_calculator.py
2. Create a new GitHub repo, add this file, then push.
3. On share.streamlit.io, connect your GitHub repo and deploy the file.

This file intentionally contains only Python code (no external assets).
"""

import ast
import operator as op
from typing import Any, List, Tuple
import streamlit as st
from datetime import datetime
import html

# -----------------------
# Safe expression evaluator
# -----------------------
# Supported operations: +, -, *, /, %, **, unary +/-, parentheses
# and numbers (int/float). No names, no attribute access, no calls.

# Mapping of AST operator nodes to Python functions
_ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    ast.FloorDiv: op.floordiv,
}


class SafeEval(ast.NodeVisitor):
    def visit(self, node: ast.AST) -> Any:
        method = "visit_" + node.__class__.__name__
        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)

    def visit_Module(self, node: ast.Module) -> Any:
        # Module(body=[Expr(value=...)])
        if len(node.body) != 1:
            raise ValueError("Only single expressions are allowed")
        return self.visit(node.body[0])

    def visit_Expr(self, node: ast.Expr) -> Any:
        return self.visit(node.value)

    def visit_BinOp(self, node: ast.BinOp) -> Any:
        left = self.visit(node.left)
        right = self.visit(node.right)
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPERATORS:
            raise ValueError(f"Operator {op_type} not allowed")
        func = _ALLOWED_OPERATORS[op_type]
        try:
            return func(left, right)
        except ZeroDivisionError:
            raise

    def visit_UnaryOp(self, node: ast.UnaryOp) -> Any:
        operand = self.visit(node.operand)
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPERATORS:
            raise ValueError(f"Unary operator {op_type} not allowed")
        func = _ALLOWED_OPERATORS[op_type]
        return func(operand)

    def visit_Num(self, node: ast.Num) -> Any:
        return node.n

    def visit_Constant(self, node: ast.Constant) -> Any:
        # For Python 3.8+, literals are Constant
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants allowed")

    def visit_Call(self, node: ast.Call) -> Any:
        raise ValueError("Function calls are not allowed")

    def visit_Name(self, node: ast.Name) -> Any:
        raise ValueError("Names are not allowed")

    def visit_Attribute(self, node: ast.Attribute) -> Any:
        raise ValueError("Attribute access is not allowed")

    def generic_visit(self, node: ast.AST) -> Any:
        raise ValueError(f"Unsupported expression: {node.__class__.__name__}")


def safe_eval(expr: str) -> Any:
    """
    Safely evaluate a mathematical expression returning int/float.
    Raises ValueError for disallowed expressions, ZeroDivisionError for div by zero.
    """
    expr = expr.strip()
    if not expr:
        raise ValueError("Empty expression")
    # parse
    try:
        node = ast.parse(expr, mode="eval")
    except SyntaxError:
        # Try parsing as Module (older AST walker expects Module)
        try:
            node = ast.parse(expr, mode="exec")
        except Exception as e:
            raise ValueError("Invalid expression syntax") from e
    evaluator = SafeEval()
    return evaluator.visit(node)


# -----------------------
# Utility helpers
# -----------------------
def format_result(value: Any) -> str:
    # Format float nicely (avoid long repeating decimals)
    if isinstance(value, float):
        # if integer-like, show as int
        if value.is_integer():
            return str(int(value))
        return f"{value:.12g}"
    return str(value)


def append_history(expr: str, result: str) -> None:
    history = st.session_state.get("_calc_history", [])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.insert(0, {"time": timestamp, "expr": expr, "result": result})
    # keep last 50 entries
    st.session_state["_calc_history"] = history[:50]


def clear_history() -> None:
    st.session_state["_calc_history"] = []


def sanitize_for_markdown(s: str) -> str:
    # minimal sanitization to avoid breaking markdown
    return s.replace("`", "\\`")


# -----------------------
# Streamlit app UI
# -----------------------
st.set_page_config(page_title="Simple Calculator", page_icon="🧮", layout="centered")

if "_calc_history" not in st.session_state:
    st.session_state["_calc_history"] = []

st.title("🧮 Simple Calculator — Streamlit")

st.markdown(
    """
A secure, simple calculator that evaluates mathematical expressions.
Supports `+`, `-`, `*`, `/`, `//`, `%`, `**`, parentheses and unary `+`/`-`.
"""
)

col1, col2 = st.columns([3, 1])

with col1:
    expr_input = st.text_input(
        "Enter expression",
        value=st.session_state.get("_last_expr", ""),
        placeholder="e.g. 2*(3+4)/7 - 1.5**2",
        key="expr_field",
    )
with col2:
    # Buttons for quick inputs
    st.write("Quick")
    c1, c2, c3 = st.columns(3)
    if c1.button("7"):
        expr_input = expr_input + "7"
        st.session_state["expr_field"] = expr_input
    if c2.button("8"):
        expr_input = expr_input + "8"
        st.session_state["expr_field"] = expr_input
    if c3.button("9"):
        expr_input = expr_input + "9"
        st.session_state["expr_field"] = expr_input
    c4, c5, c6 = st.columns(3)
    if c4.button("4"):
        expr_input = expr_input + "4"
        st.session_state["expr_field"] = expr_input
    if c5.button("5"):
        expr_input = expr_input + "5"
        st.session_state["expr_field"] = expr_input
    if c6.button("6"):
        expr_input = expr_input + "6"
        st.session_state["expr_field"] = expr_input
    c7, c8, c9 = st.columns(3)
    if c7.button("1"):
        expr_input = expr_input + "1"
        st.session_state["expr_field"] = expr_input
    if c8.button("2"):
        expr_input = expr_input + "2"
        st.session_state["expr_field"] = expr_input
    if c9.button("3"):
        expr_input = expr_input + "3"
        st.session_state["expr_field"] = expr_input
    c0, cdot, cplus = st.columns(3)
    if c0.button("0"):
        expr_input = expr_input + "0"
        st.session_state["expr_field"] = expr_input
    if cdot.button("."):
        expr_input = expr_input + "."
        st.session_state["expr_field"] = expr_input
    if cplus.button("+"):
        expr_input = expr_input + "+"
        st.session_state["expr_field"] = expr_input

# operation buttons row
ops_col1, ops_col2, ops_col3, ops_col4 = st.columns([1, 1, 1, 1])
if ops_col1.button("-"):
    expr_input = expr_input + "-"
    st.session_state["expr_field"] = expr_input
if ops_col2.button("*"):
    expr_input = expr_input + "*"
    st.session_state["expr_field"] = expr_input
if ops_col3.button("/"):
    expr_input = expr_input + "/"
    st.session_state["expr_field"] = expr_input
if ops_col4.button("**"):
    expr_input = expr_input + "**"
    st.session_state["expr_field"] = expr_input

# Evaluate and controls
col_eval, col_clear = st.columns([3, 1])
with col_eval:
    if st.button("Calculate"):
        expr = expr_input.strip()
        st.session_state["_last_expr"] = expr
        try:
            result = safe_eval(expr)
            result_text = format_result(result)
            st.success(f"Result: {result_text}")
            append_history(expr, result_text)
        except ZeroDivisionError:
            st.error("Error: Division by zero")
        except Exception as e:
            st.error(f"Invalid expression: {e}")

with col_clear:
    if st.button("Clear input"):
        st.session_state["expr_field"] = ""
        st.session_state["_last_expr"] = ""

# Additional utilities
st.write("---")
col_a, col_b, col_c = st.columns([2, 2, 1])
with col_a:
    if st.button("Paste sample expressions"):
        samples = "2+2\n(3+5)/4\n2**10\n100/3\n-5 + 4*2"
        st.session_state["expr_field"] = samples.splitlines()[0]
        st.info("Sample expressions are available in the History section")
with col_b:
    if st.button("Copy last result to input"):
        history = st.session_state.get("_calc_history", [])
        if history:
            last = history[0]["result"]
            st.session_state["expr_field"] = last
            st.success("Copied last result into input")
        else:
            st.warning("No history yet")
with col_c:
    if st.button("Clear history"):
        clear_history()
        st.info("History cleared")

# History display
st.subheader("History")
history = st.session_state.get("_calc_history", [])
if not history:
    st.info("No calculations yet. Enter an expression and press Calculate.")
else:
    # show limited, with expanders for details
    for idx, entry in enumerate(history):
        time = entry["time"]
        expr = sanitize_for_markdown(entry["expr"])
        result = entry["result"]
        with st.expander(f"{time} — {expr} = {result}", expanded=(idx == 0)):
            st.write(f"**Expression:** `{expr}`")
            st.write(f"**Result:** `{result}`")
            c1, c2, c3 = st.columns([1, 1, 1])
            if c1.button("Use result", key=f"use_{idx}"):
                st.session_state["expr_field"] = result
            if c2.button("Re-calc", key=f"recalc_{idx}"):
                try:
                    val = safe_eval(entry["expr"])
                    st.success(f"Recalculated: {format_result(val)}")
                    append_history(entry["expr"], format_result(val))
                except Exception as e:
                    st.error(f"Failed: {e}")
            if c3.button("Delete", key=f"del_{idx}"):
                # remove this entry
                new_hist = st.session_state["_calc_history"]
                # compute real index from displayed idx
                del new_hist[idx]
                st.session_state["_calc_history"] = new_hist
                st.experimental_rerun()

st.write("---")
st.markdown(
    """
**About deployment**

- Put this file in a GitHub repository.
- On https://share.streamlit.io choose **'Deploy from GitHub'**, select the repo and the `streamlit_calculator.py` file.
"""
)

# GitHub & Deploy links area
github_url = st.text_input("GitHub repo URL (optional)", value=st.session_state.get("_github_url", "https://github.com/your-username/your-repo"))
st.session_state["_github_url"] = github_url

cols = st.columns([2, 2, 2])
if cols[0].button("Open GitHub"):
    st.markdown(f"[Open repository on GitHub]({html.escape(github_url)})")
if cols[1].button("Open Streamlit share"):
    st.markdown("[Open share.streamlit.io](https://share.streamlit.io)")
if cols[2].button("Show deploy instructions"):
    st.info(
        "1) Push this file to your GitHub repo.\n"
        "2) Visit share.streamlit.io, click 'New app' -> connect repo -> choose branch and file.\n"
        "3) Deploy. Future commits to the repo will update the app."
    )

st.write("---")
st.caption("This app uses a small, safe evaluator — it does not allow function calls or names for security.")
