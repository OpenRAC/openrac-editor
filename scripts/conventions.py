# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Mateusz Kłysz
"""The countable rules of docs/CODING_CONVENTIONS.md, shared by scripts/check-conventions.py and
its tests. Each rule looks only at the lines a change adds (old Godot code keeps its own form),
except the GDScript section order, which is read over each touched script. Python 3 standard
library only.
"""
from __future__ import annotations

import ast
import re
from pathlib import PurePosixPath

# A line that holds this text is not checked (for text that has to name what the rules forbid).
WAIVER = "conventions: allow"

# .editorconfig: 120 columns, a tab counts as 4.
MAX_COLUMNS = 120
TAB = 4

# Files the rules read: the text we write. Godot's data files (.tscn, .tres, .import), pictures and
# generated headers are left out.
TEXT_SUFFIXES = {".gd", ".py", ".md", ".yml", ".yaml", ".cpp", ".h", ".hpp", ".c", ".mm", ".glsl",
                 ".json", ".cfg", ".txt", ".sh", ".toml"}
SPACE_INDENTED = {".py", ".yml", ".yaml"}
CPP_SUFFIXES = {".cpp", ".h", ".hpp", ".c", ".mm"}
SKIPPED_PARTS = {"thirdparty", "__pycache__"}

# Rule 3: every change to Godot's own code says why, next to it.
MARKER = "OpenRAC Editor:"
# How far above a changed block its marker may sit (a comment above the block or the function).
MARKER_REACH = 40
# Our own code: no marker needed there.
OWN_ROOTS = ("modules/openrac_", "openrac/", "scripts/", "build/", "docs/", ".github/", "ai/")

# Rule 6: no em or en dashes.
DASHES = re.compile("[–—]")
# Rule 8: no issue or pull request numbers in code (they move; the reason belongs in the comment).
TICKET = re.compile(r"\((?:#|PR ?#?|issue ?#?)\d+\)|\b(?:pull request|issue|PR) #?\d+\b", re.I)

# Rule 9: words a fan does not know never show in the editor (docs/CODING_CONVENTIONS.md, 6).
JARGON = re.compile(r"\b(?:nodes?|inspector|meshe?s?|mobys?|godot|gizmos?|instances?|resources?)\b", re.I)
# Where a .gd line sets a text the person reads, and the C++ calls that do.
UI_GD = re.compile(r"\b(?:text|tooltip_text|title|placeholder_text|dialog_text|ok_button_text)\s*=\s*\"|"
                   r"\b(?:add_button|add_item|add_check_item|set_text|set_tooltip_text|popup_str|add_cancel_button)\(")
UI_CPP = re.compile(r"\bTTRC?\(")
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')

# Rule 7: the comment forms and how long a comment may be (lines). Longer text goes in docs/.
COMMENT_LIMITS = {"inline": 2, "doc": 3, "file": 8}
# A comment line is narrower than code: short sentences read better than a full-width wall.
COMMENT_COLUMNS = 100
DOCSTRING_LIMITS = {"function": 4, "file": 12}
# Comment lines that are not prose: shebangs, section bars and captions, editor regions.
COMMENT_FURNITURE = re.compile(r"^(?:#!|# ?=+$|# --- .* ---$|#(?:end)?region\b|// ?[=*/-]{4,})")

# GDScript: the section order of docs/GDSCRIPT_CONVENTIONS.md.
SECTIONS = ["NODE REFERENCES", "VARIABLES", "CONSTANTS", "SIGNALS", "METHODS", "INNER CLASSES"]
SECTION_RE = re.compile(r"^# ([A-Z][A-Z ]+)$")
GD_DECLARATION = re.compile(r"^(?:@\w+(?:\([^)]*\))?\s+)*(?:static\s+)?(func|var|const|signal|enum)\s+(\w+)")
# Hex colours and number colours in the editor's own panels: the theme's colours fit both looks.
GD_COLOUR = re.compile(r"\bColor\(\s*(?:\"#?[0-9a-fA-F]{3,8}\"|\d)")


def suffix(path: str) -> str:
    """The file's kind: its suffix, or its name when it has none (SConstruct)."""
    p = PurePosixPath(path)
    return p.suffix if p.suffix else p.name


def is_read(path: str) -> bool:
    """Whether the rules read this file at all."""
    p = PurePosixPath(path)
    if SKIPPED_PARTS & set(p.parts) or p.name.endswith(".gen.h"):
        return False
    return p.suffix in TEXT_SUFFIXES or p.name in ("SConstruct", "SCsub")


def is_godot_code(path: str) -> bool:
    """Godot's own C++ (rule 3): everything outside our folders and modules."""
    return suffix(path) in CPP_SUFFIXES and not path.startswith(OWN_ROOTS)


def columns(text: str) -> int:
    """How wide a line is drawn, tabs counted as 4."""
    return len(text.expandtabs(TAB))


def line_problems(path: str, text: str) -> list[str]:
    """What is wrong with one added line of PATH, for the rules every file follows."""
    if WAIVER in text:
        return []
    found = []
    kind = suffix(path)
    if DASHES.search(text):
        found.append("em or en dash: use a comma, a colon, a full stop or brackets")
    if text != text.rstrip():
        found.append("trailing whitespace")
    indent = text[:len(text) - len(text.lstrip(" \t"))]
    if kind in SPACE_INDENTED and "\t" in indent:
        found.append("tab in the indentation (this file indents with spaces)")
    elif kind in {".gd"} | CPP_SUFFIXES and indent.startswith(" ") and text.strip():
        # A continuation may line up with spaces after the tabs, never start with them.
        found.append("spaces in the indentation (this file indents with tabs)")
    if kind in {".gd", ".py"} | CPP_SUFFIXES and not is_godot_code(path) and columns(text) > MAX_COLUMNS:
        found.append(f"{columns(text)} columns (limit {MAX_COLUMNS})")
    if kind in {".gd", ".py"} | CPP_SUFFIXES and TICKET.search(comment_of(kind, text)):
        found.append("issue or pull request number in code: say the reason instead")
    if not is_godot_code(path) or path.startswith("editor/"):
        found += ui_text_problems(path, text)
    return found


def comment_of(kind: str, text: str) -> str:
    """The comment part of a code line (rough: a # or // outside the first string is enough here)."""
    mark = "//" if kind in CPP_SUFFIXES else "#"
    code = STRING.sub('""', text)
    at = code.find(mark)
    return code[at:] if at >= 0 else ""


def ui_text_problems(path: str, text: str) -> list[str]:
    """Godot words in a text the person reads (rule 9)."""
    kind = suffix(path)
    if kind == ".gd" and path.startswith("openrac/project/"):
        if not UI_GD.search(text):
            return []
    elif kind in CPP_SUFFIXES:
        if not UI_CPP.search(text):
            return []
    else:
        return []
    found = []
    for literal in STRING.findall(text):
        words = sorted({m.group(0).lower() for m in JARGON.finditer(literal)})
        if words:
            found.append(f"words a fan does not know in a shown text: {', '.join(words)}")
    return found


def advisories(path: str, text: str) -> list[str]:
    """What is reported but does not fail: colours in the editor's own panels (rule 10)."""
    if WAIVER in text or not (path.endswith(".gd") and path.startswith("openrac/project/addons/")):
        return []
    if GD_COLOUR.search(text):
        return ["a colour of its own: take it from the editor theme (base_color, accent_color...)"]
    return []


def marker_problems(path: str, lines: list[str], hunks: list[tuple[int, int]]) -> list[str]:
    """Rule 3 on Godot's C++: each block of added lines (HUNKS, first line and count in the new
    file LINES, 1-based) has an OpenRAC Editor: comment in it or a little above it."""
    # A file of our own names us in its first lines (its file comment): all of it is ours.
    if not is_godot_code(path) or any(MARKER in line for line in lines[:5]):
        return []
    found = []
    for start, count in hunks:
        block = lines[start - 1:start - 1 + count]
        # Blank lines, includes and lines naming openrac explain themselves.
        if all(not line.strip() or line.lstrip().startswith("#include") or "openrac" in line.lower()
               for line in block):
            continue
        window = lines[max(0, start - 1 - MARKER_REACH):start - 1 + count]
        if not any(MARKER in line or WAIVER in line for line in window):
            found.append(f"{path}:{start}: Godot code changed with no '{MARKER}' comment saying why")
    return found


def gd_problems(path: str, lines: list[str], added: set[int]) -> list[str]:
    """GDScript (docs/GDSCRIPT_CONVENTIONS.md): each added top-level declaration has a ## comment,
    each added function types its arguments and its return, and the sections keep their order."""
    found = []
    for number in sorted(added):
        text = lines[number - 1]
        m = GD_DECLARATION.match(text)
        if not m or WAIVER in text:
            continue
        what, name = m.groups()
        # Godot documents its own callbacks (_ready, _process, _notification...).
        if not name.startswith("_") and not has_doc(lines, number):
            found.append(f"{path}:{number}: {what} {name} has no ## comment above it")
        if what == "func":
            found += [f"{path}:{number}: {p}" for p in signature_problems(lines, number)]
    found += [f"{path}: {p}" for p in section_problems(lines)]
    return found


def has_doc(lines: list[str], number: int) -> bool:
    """Whether a ## line sits above line NUMBER (annotations on their own lines may come between)."""
    i = number - 2
    while i >= 0 and lines[i].startswith("@"):
        i -= 1
    return i >= 0 and lines[i].startswith("##")


def signature_problems(lines: list[str], number: int) -> list[str]:
    """Untyped arguments or return of the func starting at line NUMBER."""
    text, i, depth = "", number - 1, 0
    while i < len(lines):
        part = STRING.sub('""', lines[i].split("#", 1)[0])
        text += part
        depth += part.count("(") - part.count(")")
        if depth <= 0 and part.rstrip().endswith(":"):
            break
        i += 1
    head = re.match(r"[^(]*\((.*)\)\s*(->\s*[^:]+)?:\s*$", text.strip(), re.S)
    if not head:
        return []
    found = []
    arguments, returns = head.groups()
    for argument in split_arguments(arguments):
        # name: Type, name: Type = value and name := value are typed.
        name = argument.split("=", 1)[0].split(":", 1)[0].strip()
        if name and ":=" not in argument and ":" not in argument.split("=", 1)[0]:
            found.append(f"argument '{name}' has no type")
    if not returns:
        found.append("no return type (-> void when it returns nothing)")
    return found


def split_arguments(text: str) -> list[str]:
    """TEXT split at its top-level commas (a default value may hold commas of its own)."""
    out, depth, current = [], 0, ""
    for ch in text:
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            out.append(current)
            current = ""
        else:
            current += ch
    if current.strip():
        out.append(current)
    return out


def section_problems(lines: list[str]) -> list[str]:
    """Sections out of the order VARIABLES, CONSTANTS, SIGNALS, METHODS (with NODE REFERENCES first
    and INNER CLASSES last)."""
    seen = []
    for i, text in enumerate(lines):
        m = SECTION_RE.match(text)
        if m and m.group(1).strip() in SECTIONS and 0 < i < len(lines) - 1 and lines[i - 1].startswith("# ===") \
                and lines[i + 1].startswith("# ==="):
            seen.append(m.group(1).strip())
    order = [SECTIONS.index(s) for s in seen]
    if order != sorted(order) or len(set(order)) != len(order):
        return [f"sections out of order: {', '.join(seen)} (expected the order {', '.join(SECTIONS)})"]
    return []


def py_problems(path: str, source: str, added: set[int], new_file: bool) -> list[str]:
    """Python: a new file starts with a docstring; each added function (not a test) has a docstring
    and types its arguments and its return."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [f"{path}:{e.lineno}: does not parse: {e.msg}"]
    found = []
    if new_file and ast.get_docstring(tree) is None:
        found.append(f"{path}: a new file starts with a docstring saying what it is and how to run it")
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.lineno not in added:
            continue
        name = node.name
        if name.startswith("test") or name in ("setUp", "tearDown", "setUpClass", "tearDownClass") \
                or (name.startswith("__") and name.endswith("__")):
            continue
        where = f"{path}:{node.lineno}: def {name}"
        if ast.get_docstring(node) is None:
            found.append(f"{where} has no docstring")
        arguments = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
        untyped = [a.arg for a in arguments if a.annotation is None and a.arg not in ("self", "cls")]
        if untyped:
            found.append(f"{where}: arguments with no type: {', '.join(untyped)}")
        if node.returns is None:
            found.append(f"{where} has no return type (-> None when it returns nothing)")
    return found


def comment_problems(path: str, lines: list[str], added: set[int]) -> list[str]:
    """Rule 7 on each comment block holding an added line: its form (a space after # or //, no /* */
    in C++ past the file comment) and its length (COMMENT_LIMITS)."""
    kind = suffix(path)
    if kind not in {".gd", ".py"} | CPP_SUFFIXES:
        return []
    mark = "//" if kind in CPP_SUFFIXES else "#"
    found = []
    first_code = next((i for i, line in enumerate(lines) if line.strip() and not line.lstrip().startswith(
        (mark, "@tool", "extends", "class_name", "/*", " *", "*/", '"""'))), len(lines))
    blocks: list[tuple[int, int, str]] = []
    i = 0
    while i < len(lines):
        text = lines[i].strip()
        if not text.startswith(mark) or (kind != ".gd" and text.startswith("#!")) or COMMENT_FURNITURE.match(text):
            i += 1
            continue
        style = "doc" if kind == ".gd" and text.startswith("##") else "inline"
        start = i
        while i < len(lines):
            t = lines[i].strip()
            same = t.startswith("##") if style == "doc" else (t.startswith(mark) and not t.startswith("##"))
            if not same or COMMENT_FURNITURE.match(t):
                break
            i += 1
        blocks.append((start + 1, i - start, "file" if start < first_code and style == "doc" else style))
    for start, count, style in blocks:
        touched = [n for n in range(start, start + count) if n in added]
        if not touched:
            continue
        for n in touched:
            text = lines[n - 1].strip()
            body = text[2:] if text.startswith(("##", "//")) else text[1:]
            if body and not body.startswith(" ") and WAIVER not in text:
                found.append(f"{path}:{n}: put a space after '{text[:len(text) - len(body)]}'")
            if columns(lines[n - 1]) > COMMENT_COLUMNS and WAIVER not in text:
                found.append(f"{path}:{n}: a comment line of {columns(lines[n - 1])} columns "
                             f"(limit {COMMENT_COLUMNS}): use shorter sentences")
        if count > COMMENT_LIMITS[style] and not any(WAIVER in lines[n - 1] for n in range(start, start + count)):
            found.append(f"{path}:{start}: a comment of {count} lines (limit {COMMENT_LIMITS[style]} for "
                         f"{'a file comment' if style == 'file' else 'a doc comment' if style == 'doc' else 'a comment'}):"
                         " say why in a line or two, put more in docs/")
    if kind in CPP_SUFFIXES:
        for n in sorted(added):
            if n > 3 and "/*" in STRING.sub('""', lines[n - 1]) and WAIVER not in lines[n - 1]:
                found.append(f"{path}:{n}: use // comments (/* */ only for the file comment)")
    return found


def docstring_problems(path: str, source: str, added: set[int]) -> list[str]:
    """Rule 7 on Python docstrings holding an added line: a function's at most 6 lines, a file's 15."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) or not node.body:
            continue
        first = node.body[0]
        if not (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)):
            continue
        span = range(first.lineno, (first.end_lineno or first.lineno) + 1)
        limit = DOCSTRING_LIMITS["file" if isinstance(node, ast.Module) else "function"]
        if added.intersection(span) and len(span) > limit:
            found.append(f"{path}:{first.lineno}: a docstring of {len(span)} lines (limit {limit}): "
                         "keep what it is and how to use it, put more in docs/")
    return found


def message_problems(text: str) -> list[str]:
    """A commit message or pull request text: no em or en dashes (rule 6)."""
    return ["em or en dash: use a comma, a colon, a full stop or brackets"] \
        if any(DASHES.search(line) and WAIVER not in line for line in text.splitlines()) else []
