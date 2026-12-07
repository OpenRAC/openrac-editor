#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Mateusz Kłysz
"""Tests of scripts/conventions.py, the rules of docs/CODING_CONVENTIONS.md.

    python3 scripts/test_conventions.py -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conventions as c  # noqa: E402

EM = "\u2014"
EN = "\u2013"


class Lines(unittest.TestCase):
    def test_a_clean_line_passes(self):
        self.assertEqual(c.line_problems("openrac/tools/x.py", "    return a + b"), [])
        self.assertEqual(c.line_problems("openrac/project/addons/a/b.gd", "\tvar x := 1"), [])

    def test_dashes_fail_everywhere(self):
        for path in ("docs/A.md", "openrac/tools/x.py", "scene/gui/dialogs.cpp", "a.yml"):
            self.assertTrue(c.line_problems(path, f"a {EM} b"), path)
            self.assertTrue(c.line_problems(path, f"bits 0{EN}14"), path)
        self.assertEqual(c.line_problems("docs/A.md", "bits 0-14"), [])

    def test_trailing_whitespace(self):
        self.assertIn("trailing whitespace", c.line_problems("docs/A.md", "text "))

    def test_indentation_follows_editorconfig(self):
        self.assertTrue(c.line_problems("openrac/tools/x.py", "\treturn 1"))
        self.assertTrue(c.line_problems("openrac/project/a.gd", "    return 1"))
        self.assertTrue(c.line_problems("scene/gui/a.cpp", "    return 1;"))
        self.assertEqual(c.line_problems("scene/gui/a.cpp", "\t\treturn 1;"), [])

    def test_block_comments_and_strings_keep_their_spaces(self):
        self.assertEqual(c.line_problems("modules/openrac_x/a.h", " * more text */"), [])
        self.assertEqual(c.line_problems("openrac/a.gd", "   text", in_string=True), [])
        self.assertEqual(c.line_problems("openrac/a.gd", "word " * 30 + "end", in_string=True), [])
        self.assertEqual(c.string_lines(['x = """a', "   b", 'c"""', "d"]), {2, 3})

    def test_width_counts_tabs_as_four(self):
        self.assertEqual(c.line_problems("openrac/project/a.gd", "\t" + "x" * 116), [])
        self.assertTrue(c.line_problems("openrac/project/a.gd", "\t" + "x" * 117))

    def test_godot_code_keeps_its_own_width(self):
        self.assertEqual(c.line_problems("scene/gui/a.cpp", "\t" + "x" * 200), [])

    def test_ticket_numbers_in_comments(self):
        self.assertTrue(c.line_problems("openrac/tools/x.py", "x = 1  # see PR #52"))
        self.assertTrue(c.line_problems("modules/openrac_cutscene/a.cpp", "\t// (issue 12) fix"))
        self.assertEqual(c.line_problems("openrac/tools/x.py", 'say("level #3")'), [])

    def test_the_waiver(self):
        self.assertEqual(c.line_problems("docs/A.md", f"a {EM} b  conventions: allow"), [])


class UiText(unittest.TestCase):
    def test_godot_words_in_shown_texts(self):
        found = c.line_problems(
            "openrac/project/addons/a/b.gd", '\tbutton.tooltip_text = "Pick a node in the Inspector"'
        )
        self.assertEqual(found, ["words a fan does not know in a shown text: inspector, node"])
        self.assertTrue(c.line_problems("editor/gui/a.cpp", '\tset_title(TTR("Mesh Library"));'))

    def test_data_and_plain_words_pass(self):
        self.assertEqual(c.line_problems("openrac/project/addons/a/b.gd", '\tvar n := get_node("Game/Mobys")'), [])
        self.assertEqual(c.line_problems("openrac/project/addons/a/b.gd", '\tlabel.text = "Pick an object"'), [])
        self.assertEqual(c.line_problems("editor/gui/a.cpp", '\tfoo->set_name("Node3D");'), [])


class Markers(unittest.TestCase):
    # Godot's files open with a long licence banner.
    LINES = ["/" + "*" * 70] * 6 + ["void f() {", "\t// OpenRAC Editor: why.", "\tint a = 1;", "}", ""] \
        + ["\tint x;"] * 60 + ["\tint b = 2;"]

    def test_a_marked_block_passes(self):
        self.assertEqual(c.marker_problems("scene/gui/a.cpp", self.LINES, [(9, 1)]), [])

    def test_a_block_far_from_any_marker_fails(self):
        self.assertTrue(c.marker_problems("scene/gui/a.cpp", self.LINES, [(72, 1)]))

    def test_removals_includes_and_own_names_pass(self):
        lines = ["", '#include "a.h"', "\tSize2 _openrac_fit() const;"] + ["x"] * 50
        self.assertEqual(c.marker_problems("scene/gui/a.h", lines, [(1, 0), (1, 1), (2, 1), (3, 1)]), [])

    def test_our_own_files_need_none(self):
        self.assertEqual(c.marker_problems("modules/openrac_cutscene/a.cpp", ["int a;"], [(1, 1)]), [])
        lines = ["/* SPDX-License-Identifier: MIT */", "/* OpenRAC Editor: smooth motion. */", "int a;"]
        self.assertEqual(c.marker_problems("editor/gui/editor_motion.cpp", lines, [(3, 1)]), [])


class GDScript(unittest.TestCase):
    def test_declarations_need_a_doc_comment(self):
        lines = ["extends Node", "## Documented.", "var a: int", "", "var b: int", "", "@export", "var c: int"]
        found = c.gd_problems("a.gd", lines, {3, 5, 8})
        self.assertEqual(
            found, ["a.gd:5: var b has no ## comment above it", "a.gd:8: var c has no ## comment above it"]
        )

    def test_tests_need_no_doc(self):
        self.assertEqual(c.gd_problems("a.gd", ["extends Node", "func test_adds() -> void:", "\tpass"], {2}), [])

    def test_a_run_of_vars_shares_one_doc(self):
        lines = ["extends Node", "## The header's controls.", "var a: Label", "@export var b: int", "const C = 1",
                 "func f() -> void:", "\tpass"]
        self.assertEqual(c.gd_problems("a.gd", lines, {3, 4, 5, 6}), ["a.gd:6: func f has no ## comment above it"])

    def test_engine_callbacks_need_none(self):
        self.assertEqual(c.gd_problems("a.gd", ["func _ready() -> void:", "\tpass"], {1}), [])

    def test_functions_type_their_arguments_and_return(self):
        lines = ["## Doc.", "func f(a, b: int, c := 2, d: Array = [1, 2]):", "\tpass"]
        self.assertEqual(
            c.gd_problems("a.gd", lines, {2}),
            ["a.gd:2: argument 'a' has no type", "a.gd:2: no return type (-> void when it returns nothing)"],
        )

    def test_a_wrapped_signature(self):
        lines = ["## Doc.", "func f(a: int,", "\t\tb: String) -> void:", "\tpass"]
        self.assertEqual(c.gd_problems("a.gd", lines, {2}), [])

    def test_lambdas_are_not_declarations(self):
        self.assertEqual(c.gd_problems("a.gd", ["\tvar f := func(x): return x"], {1}), [])

    def test_member_order(self):
        good = [
            "extends Node",
            "@onready var a: Node = $A",
            "var b := 1",
            "const C := 2",
            "signal d",
            "func e() -> void:",
            "\tvar local := 1",
            "\tconst LOCAL := 2",
        ]
        self.assertEqual(c.order_problems(good), [])
        bad = ["extends Node", "const C := 2", "var b := 1"]
        self.assertEqual(c.order_problems(bad),
                         ["3: variables after constants (the order: node references, variables, constants, signals, "
                          "functions, inner classes)"])

    def test_no_banners(self):
        self.assertEqual(
            c.order_problems(["# " + "=" * 30, "# VARIABLES", "# " + "=" * 30]),
            ["1: no section banners: the member order says it", "3: no section banners: the member order says it"],
        )
        self.assertTrue(c.line_problems("openrac/tools/x.py", "# " + "=" * 30))

    def test_own_colours_are_advisories(self):
        self.assertTrue(c.advisories("openrac/project/addons/a/b.gd", '\tconst GOLD := Color("f5c040")'))
        self.assertEqual(c.advisories("openrac/project/addons/a/b.gd", '\tvar g := theme.get_color("x", "Editor")'), [])


class Python(unittest.TestCase):
    def test_new_functions_have_a_docstring_and_types(self):
        source = "def f(a):\n    return a\n\n\ndef g(a: int) -> int:\n    \"\"\"Doc.\"\"\"\n    return a\n"
        found = c.py_problems("x.py", source, {1, 5}, new_file=False)
        self.assertEqual(found, ["x.py:1: def f has no docstring", "x.py:1: def f: arguments with no type: a",
                                 "x.py:1: def f has no return type (-> None when it returns nothing)"])

    def test_old_functions_and_tests_are_left_alone(self):
        source = "def f(a):\n    return a\n\n\nclass T:\n    def test_x(self):\n        pass\n"
        self.assertEqual(c.py_problems("x.py", source, {6}, new_file=False), [])

    def test_a_new_file_starts_with_a_docstring(self):
        self.assertEqual(c.py_problems("x.py", "X = 1\n", set(), new_file=True),
                         ["x.py: a new file starts with a docstring saying what it is and how to run it"])


class Comments(unittest.TestCase):
    def test_short_comments_pass(self):
        lines = ["## A doc line.", "func f() -> void:", "\t# Why, in one line.", "\tpass"]
        self.assertEqual(c.comment_problems("a.gd", lines, {1, 3}), [])

    def test_long_blocks_fail(self):
        lines = ["extends Node", "var a := 1", "## One.", "## Two.", "## Three.", "## Four.", "var b := 2"]
        self.assertEqual(len(c.comment_problems("a.gd", lines, {3})), 1)
        lines = ["x = 1", "# One.", "# Two.", "# Three.", "y = 2"]
        self.assertEqual(len(c.comment_problems("a.py", lines, {2})), 1)

    def test_old_blocks_are_left_alone(self):
        lines = ["x = 1", "# One.", "# Two.", "# Three.", "y = 2"]
        self.assertEqual(c.comment_problems("a.py", lines, {5}), [])

    def test_the_form(self):
        self.assertTrue(c.comment_problems("a.py", ["x = 1", "#No space.", "y = 2"], {2}))
        self.assertTrue(c.comment_problems("a.cpp", ["", "", "", "", "\t/* old style */"], {5}))
        self.assertEqual(c.comment_problems("a.gd", ["# " + "=" * 30, "# VARIABLES", "# " + "=" * 30], {1, 2, 3}), [])

    def test_wide_comment_lines(self):
        self.assertTrue(c.comment_problems("a.py", ["x = 1", "# " + "w" * 99, "y = 2"], {2}))

    def test_long_docstrings(self):
        source = 'def f() -> None:\n    """One.\n\n    Two.\n    Three.\n    Four.\n    """\n'
        self.assertEqual(len(c.docstring_problems("a.py", source, {2})), 1)
        self.assertEqual(c.docstring_problems("a.py", 'def f() -> None:\n    """One."""\n', {2}), [])


class Messages(unittest.TestCase):
    def test_dashes_in_messages(self):
        self.assertTrue(c.message_problems(f"feat: a {EM} b"))
        self.assertEqual(c.message_problems("feat: a, b"), [])


if __name__ == "__main__":
    unittest.main()
