@tool
extends HBoxContainer
## Play level, the big button on the editor's toolbar (plugin.gd adds it). It saves the scenes and
## runs openrac/tools/openrac_editor.py play on this level's project, off the editor's thread: that
## packs into the launcher's packed levels folder and starts the game on this level, or lists each
## edit the packer refuses (a click on one selects its node). The MCP tools also run "check", which
## packs into a folder that is thrown away.
## The launcher names what they need on the editor's command line, after -- (editor.json's
## editor-open): --openrac-python, --openrac-tools, --openrac-packed, and for play --openrac-data,
## --openrac-levels and --openrac-states (the game program sits beside the states program).

## The Play button and its problems window.
var play_button: Button
var dialog: AcceptDialog
var problems: ItemList
var summary: Label
## Holds summary, so a long text scrolls.
var summary_scroll: ScrollContainer
var worker: Thread
## The running build's process id, or -1. Play Level pressed again while it runs stops it.
var pid: int = -1
## Set when the person stopped the build: no dialog then.
var stopped: bool = false
## The build's status and log, in the middle of the editor while it runs and after it fails.
var panel: BuildPanel
## Fix in the dialog when the map has problems (openrac_editor.py check-map --fix).
var fix_button: Button

## The button's gold, as the game's bolts.
const GOLD := Color("f5c040")
## The build's status in the middle of the editor.
const BuildPanel = preload("build_panel.gd")


func _init() -> void:
	name = "OpenRACPlay"
	play_button = Button.new()
	play_button.text = "Play Level"
	play_button.tooltip_text = "Saves, builds your edits and starts the game here."
	play_button.focus_mode = Control.FOCUS_ALL
	play_button.pressed.connect(start)
	# A gamepad's View button stops here too, as at each panel.
	play_button.add_to_group("editor_gamepad_area")
	add_child(play_button)
	panel = BuildPanel.new()
	panel.stop_pressed.connect(stop)
	dialog = AcceptDialog.new()
	dialog.title = "Play Level"
	var box := VBoxContainer.new()
	# A long build error scrolls here instead of making the window taller than the screen.
	summary_scroll = ScrollContainer.new()
	summary_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	summary_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(summary_scroll)
	summary = Label.new()
	summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	summary.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	summary_scroll.add_child(summary)
	problems = ItemList.new()
	problems.size_flags_vertical = Control.SIZE_EXPAND_FILL
	problems.custom_minimum_size = Vector2(0, 160)
	problems.item_activated.connect(select_problem)
	problems.item_clicked.connect(func(index: int, _at: Vector2, _button: int) -> void: select_problem(index))
	box.add_child(problems)
	dialog.add_child(box)
	fix_button = dialog.add_button("Fix", true, "fix")
	fix_button.tooltip_text = ("Mends what can be mended without a choice: cracks and holes in your ground welded, "
			+ "collision made from what you see, things set down on the ground and moved out of each other.")
	fix_button.visible = false
	# Fix is the step to take: it gets the main (gold) look, OK the plain one.
	fix_button.theme_type_variation = &"DialogButtonMain"
	dialog.get_ok_button().theme_type_variation = &"DialogButton"
	dialog.custom_action.connect(func(action: StringName) -> void:
		if action == &"fix":
			fix())
	add_child(dialog)


func _ready() -> void:
	style_button()
	EditorInterface.get_base_control().add_child(panel)


## A big gold button with the play sign: the one thing to press to see the level in the game.
func style_button() -> void:
	var scale: float = EditorInterface.get_editor_scale()
	# A wrapping label asks for its height at no width: give it the dialog's width, or the dialog
	# grows to the whole screen's height.
	summary.custom_minimum_size.x = 520 * scale
	var theme: Theme = EditorInterface.get_editor_theme()
	play_button.icon = theme.get_icon("Play", "EditorIcons")
	play_button.add_theme_font_override("font", theme.get_font("bold", "EditorFonts"))
	play_button.add_theme_font_size_override("font_size", roundi(theme.get_font_size("main_size", "EditorFonts") * 1.1))
	# As wide as its longest text, so it does not move when its text changes.
	var font: Font = play_button.get_theme_font("font")
	var widest: float = 0.0

	for text in ["Play Level", "Stop", "Game Started"]:
		var font_size: int = play_button.get_theme_font_size("font_size")
		widest = maxf(widest, font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x)

	play_button.custom_minimum_size = Vector2(maxf(150 * scale, widest + 70 * scale), 0)
	play_button.alignment = HORIZONTAL_ALIGNMENT_CENTER
	var dark := Color("1d1608")
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color",
			"font_hover_pressed_color",
			"icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_focus_color",
			"icon_hover_pressed_color"]:
		play_button.add_theme_color_override(state, dark)
	play_button.add_theme_color_override("font_disabled_color", dark * Color(1, 1, 1, 0.6))
	play_button.add_theme_color_override("icon_disabled_color", dark * Color(1, 1, 1, 0.6))
	var looks := {"normal": GOLD, "hover": GOLD.lightened(0.18), "pressed": GOLD.darkened(0.15),
		"hover_pressed": GOLD.darkened(0.1), "disabled": GOLD.darkened(0.35)}
	for state in looks:
		play_button.add_theme_stylebox_override(state, box_for(looks[state], scale))
	var focus := StyleBoxFlat.new()
	focus.draw_center = false
	focus.set_corner_radius_all(roundi(7 * scale))
	focus.set_border_width_all(maxi(2, roundi(2 * scale)))
	focus.border_color = Color.WHITE
	focus.set_expand_margin_all(2 * scale)
	play_button.add_theme_stylebox_override("focus", focus)


## A rounded box of COLOUR at display SCALE.
static func box_for(colour: Color, scale: float) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = colour
	box.set_corner_radius_all(roundi(6 * scale))
	box.content_margin_left = 16 * scale
	box.content_margin_right = 18 * scale
	box.content_margin_top = 4 * scale
	box.content_margin_bottom = 4 * scale
	box.anti_aliasing = true
	return box


func _exit_tree() -> void:
	if worker != null and worker.is_started():
		stop()
		worker.wait_to_finish()

	if is_instance_valid(panel):
		panel.queue_free()


## The value after NAME on the editor's command line (after --), or "".
static func user_arg(name: String) -> String:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var at: int = args.find(name)
	return args[at + 1] if at >= 0 and at + 1 < args.size() else ""


## This level project's folder, and its disc version (level.json), or {} when it is not one.
static func this_level() -> Dictionary:
	for folder in DirAccess.get_directories_at("res://levels"):
		var stats: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://levels/%s/level.json" % folder))

		# Ratchet & Clank's levels pack back; another game's do not yet.
		if stats is Dictionary and String(stats.get("game", "rac1")) == "rac1":
			return {"project": ProjectSettings.globalize_path("res://").trim_suffix("/"),
				"version": String(stats.get("version", "pal"))}

	return {}


## The game program beside the states program STATES (openrac-rac1-pal-states -> openrac-rac1-pal),
## or "". Only the program's own name changes: a folder with "-states" in it stays as it is.
static func game_beside(states: String) -> String:
	if states.is_empty():
		return ""

	var name: String = states.get_file()
	return states.left(states.length() - name.length()) + name.replace("-states", "")


## The command for KIND ("check", "check-map" or "play"), or a sentence saying what is missing.
static func command_for(kind: String, level: Dictionary) -> Variant:
	var python: String = user_arg("--openrac-python")
	var tools: String = user_arg("--openrac-tools")

	if level.is_empty():
		return "This isn't a Ratchet & Clank level, so there is nothing to build."

	if python == "" or tools == "":
		return "Open the level from the launcher (Mods, Level editor, Open) first."

	var args: PackedStringArray = [tools.path_join("openrac_editor.py"), kind, level["project"]]

	if kind == "play":
		var states: String = user_arg("--openrac-states")
		var game: String = game_beside(states)

		if user_arg("--openrac-packed") == "" or user_arg("--openrac-data") == "" or game == "":
			return "Open the level from the launcher (Mods, Level editor, Open) to play it."

		args.append_array(["--packed", user_arg("--openrac-packed"), "--game", game,
			"--data", user_arg("--openrac-data"), "--levels", user_arg("--openrac-levels")])

	return {"program": python, "args": args}


## Saves the scenes and builds and plays in the background; problems show in the dialog.
func start() -> void:
	if worker != null and worker.is_started():
		stop()
		return

	var command: Variant = command_for("play", this_level())

	if command is String:
		show_result(1, PackedStringArray([command]))
		return

	EditorInterface.save_all_scenes()
	show_busy("Building your level")
	worker = Thread.new()
	worker.start(run.bind(command))


## Saves, then runs check-map --fix on this level in the background; the scene is read again after.
func fix() -> void:
	if worker != null and worker.is_started():
		return

	var command: Variant = command_for("check-map", this_level())

	if command is String:
		show_result(1, PackedStringArray([command]))
		return

	var args: PackedStringArray = command["args"]
	args.append("--fix")
	command["args"] = args
	EditorInterface.save_all_scenes()
	dialog.hide()
	show_busy("Fixing your map")
	worker = Thread.new()
	worker.start(run.bind(command, true))


## The button while a build runs: pressing it stops the build. WHAT says what runs, until the
## build says more.
func show_busy(what: String) -> void:
	stopped = false
	play_button.text = "Stop"
	play_button.icon = EditorInterface.get_editor_theme().get_icon("Stop", "EditorIcons")
	play_button.tooltip_text = "Stops building. Your saved edits stay as they are."
	panel.open(what)


## Stops the build that runs: its process ends, and finish() puts the button back.
func stop() -> void:
	if pid < 0:
		return

	stopped = true
	panel.stopping()
	OS.kill(pid)


## On the worker's thread: runs the command, shows each step it says beside the button, and hands
## its lines back to the editor's thread.
func run(command: Dictionary, fixing: bool = false) -> void:
	var process: Dictionary = OS.execute_with_pipe(command["program"], command["args"])

	if process.is_empty():
		finish.call_deferred(-1, PackedStringArray(["Couldn't start Python (%s)." % command["program"]]), fixing)
		return

	pid = int(process["pid"])
	# Errors come on their own pipe: read at the same time, or a full pipe stops the build.
	var errors := Thread.new()
	errors.start(read_lines.bind(process["stderr"]))
	var lines: PackedStringArray = read_lines(process["stdio"])
	lines.append_array(errors.wait_to_finish())

	var code: int = -1

	# A stopped build's process is gone already (OS.kill waits for it).
	if not stopped:
		while OS.is_process_running(pid):
			OS.delay_msec(20)

		code = OS.get_process_exit_code(pid)

	pid = -1
	finish.call_deferred(code, lines, fixing)


## Every line from PIPE until it closes, each also shown in the panel's log as it comes.
func read_lines(pipe: FileAccess) -> PackedStringArray:
	var lines := PackedStringArray()

	while true:
		# Windows ends lines with \r\n: drop the \r or no marker line matches.
		var line: String = pipe.get_line().trim_suffix("\r")
		var ended: bool = pipe.get_error() != OK

		if not line.is_empty():
			lines.append(line)
			panel.add_line.call_deferred(line)

		if ended:
			return lines

	return lines


## Ends a run (exit CODE, printed LINES); FIXING when it was Fix's run.
func finish(code: int, lines: PackedStringArray, fixing: bool = false) -> void:
	worker.wait_to_finish()
	worker = null
	play_button.text = "Play Level"
	play_button.icon = EditorInterface.get_editor_theme().get_icon("Play", "EditorIcons")
	play_button.tooltip_text = "Saves, builds your edits and starts the game here."

	if stopped:
		stopped = false
		panel.hide()
		return

	# The fix wrote the level's scene and ground: show them as they are now.
	if fixing:
		var root: Node = EditorInterface.get_edited_scene_root()

		if root != null and not root.scene_file_path.is_empty():
			EditorInterface.reload_scene_from_path(root.scene_file_path)

		if code != 0:
			lines.append("openrac-map-problems")

	# Problems to click go to the dialog. Any other failure stays in the panel.
	if code != 0 and not lists_problems(lines):
		panel.failed(failure(lines))
		return

	panel.hide()

	# The game is up: its window says so, a dialog would only stand in the way.
	if code == 0 and lines.has("openrac-started"):
		play_button.text = "Game Started"
		play_button.get_tree().create_timer(3.0).timeout.connect(func() -> void:
			if is_instance_valid(play_button) and worker == null:
				play_button.text = "Play Level")
		return

	show_result(code, lines)


## Whether LINES name edits to click or a map to fix (the dialog lists them).
static func lists_problems(lines: PackedStringArray) -> bool:
	for line in lines:
		if line == "openrac-map-problems" or line.begins_with("openrac-problem: "):
			return true

	return false


## Why the build failed: the tool's own message, or else its last line.
static func failure(lines: PackedStringArray) -> String:
	for line in lines:
		if line.begins_with("openrac_editor: "):
			return line.trim_prefix("openrac_editor: ")

	for i in range(lines.size() - 1, -1, -1):
		if not lines[i].begins_with("openrac-"):
			return lines[i]

	return "Couldn't build the level."


## The result: each refused edit as a row to click, else what was said. Nothing when the game
## simply started.
func show_result(code: int, lines: PackedStringArray) -> void:
	problems.clear()
	var said := PackedStringArray()

	for line in lines:
		if line.begins_with("openrac-problem: "):
			problems.add_item(line.trim_prefix("openrac-problem: "))
		elif line.begins_with("openrac_editor: "):
			said.append(line.trim_prefix("openrac_editor: "))
		elif not line.begins_with("openrac-"):
			said.append(line)

	var map: bool = lines.has("openrac-map-problems")
	var fixed := PackedStringArray()

	for line in said:
		if line.begins_with("fixed: "):
			fixed.append(line.trim_prefix("fixed: "))

	fix_button.visible = map and fixed.is_empty()

	if problems.item_count > 0 and map:
		summary.text = ("Fixed: %s.\n" % "; ".join(fixed) if not fixed.is_empty() else "") \
			+ "The map has %d problems a player would see. %s Click one to find it." % [problems.item_count,
			"These are left for you." if not fixed.is_empty() else "Fix mends what it can."]
	elif problems.item_count > 0:
		summary.text = "%d edits can't be built. Click one, fix it, then play again." % problems.item_count
	elif code == 0:
		summary.text = "\n".join(said) if not said.is_empty() else "Done."
	else:
		summary.text = "\n".join(said) if not said.is_empty() else "Couldn't build the level. Try again."

	problems.visible = problems.item_count > 0
	# Sized for the editor's display scale, never past most of its window. Before the first show the
	# label has no width yet and puts each word on its own line, so the dialog would ask for the
	# whole height: give both their size first.
	var wanted := Vector2i(Vector2(560, 320) * EditorInterface.get_editor_scale())
	summary.size = Vector2(summary.custom_minimum_size.x, 0)
	# Next to the problem list the text takes what it needs, up to a few lines; alone it fills the
	# dialog. Either way a longer text scrolls.
	var text_height: float = summary.get_minimum_size().y
	summary_scroll.custom_minimum_size.y = minf(text_height,
			120 * EditorInterface.get_editor_scale()) if problems.visible else 0.0
	summary_scroll.size_flags_vertical = Control.SIZE_FILL if problems.visible else Control.SIZE_EXPAND_FILL
	dialog.size = wanted
	dialog.popup_centered_clamped(wanted, 0.8)


## Selects the node a problem names ("<node>: <why>"), when the edited scene has it.
func select_problem(index: int) -> void:
	var text: String = problems.get_item_text(index)
	var root: Node = EditorInterface.get_edited_scene_root()

	if root == null or not ":" in text:
		return

	var found: Node = root.find_child(text.get_slice(":", 0).strip_edges(), true, false)

	if found == null:
		return

	EditorInterface.get_selection().clear()
	EditorInterface.get_selection().add_node(found)
	EditorInterface.edit_node(found)
