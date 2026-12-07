# Coding conventions

> **Status: decided** (2026-12-07, by the maintainer). This page is the rule for the code this
> repository writes. It changes through a pull request that edits this page.

OpenRAC Editor is a fork of Godot 4.7.2. This page says how we write our own code (GDScript,
Python, our C++ modules) and how we change Godot's code. It follows the shape of OpenRAC's
[coding conventions](https://github.com/OpenRAC/OpenRAC/blob/develop/docs/CODING_CONVENTIONS.md).
People and agents both follow it. After a context compaction, read it again from the top.

Every rule can be counted. Count them against your own diff before you say the work is done.
The list at the end ([section 11](#11-self-check)) is the count.

## Contents

1. [Scope](#1-scope)
2. [What the machines check](#2-what-the-machines-check)
3. [Hard rules](#3-hard-rules)
4. [Layout](#4-layout)
5. [Comments and documentation](#5-comments-and-documentation)
6. [Texts the player reads](#6-texts-the-player-reads)
7. [Changing Godot's code](#7-changing-godots-code)
8. [GDScript, Python and C++](#8-gdscript-python-and-c)
9. [Speed](#9-speed)
10. [Tests](#10-tests)
11. [Self-check](#11-self-check)

## 1. Scope

| Code | Path | Follows |
|---|---|---|
| Our GDScript | `openrac/project/`, `openrac/tools/*.gd` | every rule, and [GDSCRIPT_CONVENTIONS.md](GDSCRIPT_CONVENTIONS.md) |
| Our Python | `openrac/tools/`, `build/`, `scripts/` | every rule |
| Our C++ | `modules/openrac_*`, and files whose first lines say `OpenRAC Editor:` | every rule, in Godot's C++ style |
| Godot's own code | `core/`, `scene/`, `editor/`, `servers/`, `platform/`, `drivers/`, `main/`, other `modules/` | only the lines we change: rules 1, 3, 6, 8 and 9 |
| Third-party and generated files | `thirdparty/`, `*.gen.h` | not this page: change the generator |

| Work | What the rules cover |
|---|---|
| A new file, function or module | every rule |
| A change to an old file | every rule on the lines you add, and the doc of each function you change. Leave the rest as it is. |
| A cleanup pass over old code | only as a commit of its own (`style`, `docs` or `refactor`), with no change of behaviour |

## 2. What the machines check

| Tool | What it checks | Where it runs | Fails CI |
|---|---|---|---|
| [`scripts/check-conventions.py`](../scripts/check-conventions.py) | the lines a change adds: dashes, layout, width, ticket numbers, Godot words in shown texts, the `OpenRAC Editor:` marks, GDScript and Python docs and types, comment forms and sizes, the GDScript section order, commit messages | the `conventions` workflow, and you before you commit | yes |
| [`scripts/check-ai.py`](../scripts/check-ai.py) | commit subjects and the AI rules of [CONTRIBUTING.md](../CONTRIBUTING.md) | the `ai-rules` workflow | yes |
| `openrac/tools` unit tests, editor e2e, cutscene tests | behaviour | the `editor-e2e` workflow | yes |

Colours of their own in our panels are reported as advisories (rule 10), not failures.

From the top of the repository:

```sh
python3 scripts/check-conventions.py              # the change since origin/main, with uncommitted work
python3 scripts/check-conventions.py --base HEAD~1
python3 scripts/test_conventions.py               # the checker's own tests
```

A new file counts once git knows it (`git add -N`). A line that has to name what the rules forbid
(a test of the rules) carries `conventions: allow`.

## 3. Hard rules

1. **The layout is [.editorconfig](../.editorconfig).** Tabs (spaces in Python and YAML), at most
   120 columns in our code, no trailing whitespace, a newline at the end of each file.
2. **No dead code.** A Godot part we do not use is deleted, not hidden or switched off. Code
   nobody calls is deleted too.
3. **Every change to Godot's code says why.** An `OpenRAC Editor:` comment in the changed block or
   just above it. A file of our own says so in its first lines.
4. **Every declaration is documented.** A `##` comment above each top-level `var`, `const`,
   `signal` and `func` in GDScript (Godot's own `_` callbacks need none). A docstring for each
   Python function and each new Python file.
5. **Every function types its arguments and its return**, in GDScript and in Python.
6. **No em dashes and no en dashes, anywhere.** Not in code, comments, strings, Markdown, commit
   messages or pull requests. Use a comma, a colon, a full stop or brackets. `bits 0-14` is fine.
7. **A comment says why, in a line or two.** It never repeats the code. Every branch (`if`,
   `elif`, a `match` arm, a guard) says why it is there, unless a name just above says it. The
   forms and sizes of [section 5](#5-comments-and-documentation) hold.
8. **No issue or pull request numbers in code.** They move; write the reason instead.
9. **Shown texts are plain English for fans** ([section 6](#6-texts-the-player-reads)). No node,
   Inspector, mesh, moby, instance, resource, gizmo or Godot in them.
10. **Our panels take their colours and sizes from the editor.** Colours from the editor theme
    (`base_color`, `accent_color`, `font_readonly_color`...), so the light look works too. Sizes
    times the editor scale.
11. **Data keys never change when a text changes.** Meta names, `project.godot` keys and property
    names stay as they are.
12. **The game stays 1:1.** The editor never changes what the game computes. Data nobody edited
    packs to the same bytes as before.
13. **No retail game bytes, disc images or keys in the repository.** Generated files change only
    through their generators.
14. **Every change is tested** ([section 10](#10-tests)), and you say what was not tested.
15. **A cleanup changes no behaviour**, and you say how you checked.
16. **Commits follow [CONTRIBUTING.md](../CONTRIBUTING.md):** Conventional Commits, a subject of at
    most 100 characters, no AI trailers or footers.

## 4. Layout

[.editorconfig](../.editorconfig) holds it: UTF-8, LF, tabs of 4 (spaces in Python, YAML and
SCons files), 120 columns, no trailing whitespace. Godot's own files keep their own widths; lines
we add there still use tabs. Wrap long lines inside brackets, with the continuation indented.

## 5. Comments and documentation

- A doc comment says what a thing is (GDScript `##`, a Python docstring, a C++ comment above).
  One line is often enough.
- An inline comment says why, not what. If deleting it loses nothing, delete it.
- Plain, short sentences in simple English. No filler, no marketing tone, no long chains of
  colons and brackets.

The forms and sizes (the checker counts them on every comment a change touches):

| Comment | Form | At most |
|---|---|---|
| Inline, in GDScript or Python | `# Why.` | 2 lines |
| Inline, in C++ | `// Why.` (`/* */` only for the file comment) | 2 lines |
| GDScript doc of a member or function | `## What it is.` | 3 lines |
| GDScript file comment (under `extends`) | `## What the script is for.` | 8 lines |
| Python function docstring | `"""What it does."""` | 4 lines |
| Python file docstring | what the file is and how to run it | 12 lines |
| Any comment line | | 100 columns |

A space follows `#`, `##` and `//`. More than that belongs in `docs/`, with a link.
- Docs pages (`docs/`, READMEs, pull request texts) follow the same voice: short and plain.
- Do not rewrite a correct comment you did not break.

## 6. Texts the player reads

The editor is for fans who never used a game engine. Every text it shows (labels, buttons,
tooltips, dialogs, errors) is plain English.

| Say | Never |
|---|---|
| object | node, instance |
| Properties | Inspector |
| Level list | scene tree |
| model | mesh, resource |
| Keys | keyframes |
| OpenRAC Editor | Godot |

Discs are named by market (Europe, USA, Japan), never PAL or NTSC. An error says what happened
and what to do next, in one sentence. Details go to the log, where Copy Log can take them.

## 7. Changing Godot's code

- Change Godot only when a module, an addon or a theme setting cannot do it.
- Mark each change with `// OpenRAC Editor: <why>` (rule 3). Name our own helpers in Godot's
  classes `_openrac_<what>` and our constants `OPENRAC_<WHAT>`.
- Keep the change small. Do not reformat Godot's lines around it.
- Unused parts are deleted (rule 2). When you delete a class, delete only its own doc files in
  `doc/classes/`. Never commit a whole `--doctool` run: it drops classes `build/custom.py` turns off.
- Look changes go in the editor theme (`editor/themes/`), not in each control.

## 8. GDScript, Python and C++

**GDScript:** [GDSCRIPT_CONVENTIONS.md](GDSCRIPT_CONVENTIONS.md): the section order (VARIABLES,
CONSTANTS, SIGNALS, METHODS), `snake_case`, typed members, `##` docs, tabs.

**Python:** standard library and numpy only (a new dependency needs a reason in the pull
request). `snake_case` functions, `PascalCase` classes, `UPPER_CASE` constants. Type hints on
every function. A new file starts with a docstring that says what it is and how to run it. Tests
are `unittest`, beside the tool (`test_<tool>.py`).

**C++:** Godot's style: tabs, `snake_case` functions and variables, `PascalCase` classes,
`p_` arguments, `r_` outputs. Our modules follow the same.

## 9. Speed

- A Play or a build step must feel quick. Measure before and after a speed change, and say the
  numbers in the pull request.
- Any `RenderingServer` write redraws the level: a `@tool` script writes only on change.
- No search over every object of a level per frame or per object.
- A speed change keeps the output byte-identical; say how you checked.

## 10. Tests

- Python: a `unittest` beside the tool. Run the tests of the tools you touched.
- Editor behaviour: a scenario in `openrac/tools/test_editor_e2e.gd` (headless; with
  `OPENRAC_E2E_DRAWN=1` it draws, `OPENRAC_E2E_SHOTS` keeps pictures).
- Cutscenes: `modules/openrac_cutscene/tests/run_tests.sh`.
- What needs a disc, a device or another system (Windows, macOS) is listed as not tested.

## 11. Self-check

Before you say the work is done:

1. `python3 scripts/check-conventions.py` prints 0 problems.
2. Every comment you wrote is short, plain and says why (rule 7).
3. Every Godot change has its `OpenRAC Editor:` comment (rule 3).
4. Every new declaration has its doc and its types (rules 4, 5).
5. No dash, no ticket number, no Godot word in a shown text (rules 6, 8, 9).
6. Our panels take theme colours and scaled sizes (rule 10).
7. Nothing dead is left behind (rule 2).
8. The tests of what you touched pass, and the pull request says what was not tested (rule 14).
