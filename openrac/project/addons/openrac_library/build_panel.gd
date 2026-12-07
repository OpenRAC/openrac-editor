@tool
extends PanelContainer
## The build's status in the middle of the editor (play.gd shows it while Play Level or Fix runs):
## what it does now, a bar, the time so far, and every line the build writes (under Details).
## When the build fails it stays with its log open, so the log can be copied and sent; Close puts it away.
## It takes no clicks outside its own box, so the level can still be looked at.

# =============================================================================
# VARIABLES
# =============================================================================

## A sign beside the title: building, or failed.
var icon: TextureRect
## What runs: "Building your level", or "The build stopped".
var title: Label
## The time since the build began.
var time_label: Label
## The step in words ("Building levels: 3 of 19…"), or why the build failed.
var step: Label
## How far the counted step is.
var bar: ProgressBar
## Shows or hides the log.
var details_button: Button
## Every line the build wrote, with its time.
var log_view: TextEdit
## Stops the build (while it runs).
var stop_button: Button
## Copies the log, to send when asking for help.
var copy_button: Button
## Puts the panel away (after a failure).
var close_button: Button
## When the build began, in ms (Time.get_ticks_msec()).
var began: int = 0

# =============================================================================
# CONSTANTS
# =============================================================================

## How openrac_editor.py and the packer say the step they are on (progress_line.py).
const PROGRESS: String = "openrac-progress: "

## The packer's counted steps (progress_line.py STEPS) in a player's words.
const STEP_WORDS: Dictionary = {
	"read": "Reading levels from your disc",
	"project": "Writing level projects",
	"carry": "Carrying your edits over",
	"pack": "Building levels",
	"visibility": "Working out what can be seen",
	"textures": "Showing your textures",
	"audio": "Writing sounds",
}

## A counted step: "pack 3/19 5" (the step, done of all, the level last done).
static var COUNTED := RegEx.create_from_string("^([a-z]+) (\\d+)/(\\d+)(?: (\\d+))?$")

## The panel's width. Sizes here are at 100% scale.
const WIDTH := 560
## The log's height when shown.
const LOG_HEIGHT := 220
## Inside the panel's edge.
const MARGIN := 24
## Between the panel's rows.
const GAP := 12

# =============================================================================
# SIGNALS
# =============================================================================

## Stop pressed while the build runs.
signal stop_pressed

# =============================================================================
# METHODS
# =============================================================================

func _init() -> void:
	name = "OpenRACBuildPanel"
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_process(false)
	var box := VBoxContainer.new()
	add_child(box)

	var head := HBoxContainer.new()
	box.add_child(head)
	icon = TextureRect.new()
	icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	head.add_child(icon)
	title = Label.new()
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	time_label = Label.new()
	time_label.tooltip_text = "Time since the build began."
	head.add_child(time_label)

	step = Label.new()
	step.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(step)
	bar = ProgressBar.new()
	bar.show_percentage = false
	box.add_child(bar)

	log_view = TextEdit.new()
	log_view.editable = false
	log_view.visible = false
	log_view.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	log_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_view.tooltip_text = "Everything the build wrote. Select and copy, or press Copy Log."
	box.add_child(log_view)

	var buttons := HBoxContainer.new()
	box.add_child(buttons)
	details_button = Button.new()
	details_button.toggle_mode = true
	details_button.flat = true
	details_button.tooltip_text = "Shows everything the build writes."
	details_button.toggled.connect(show_details)
	buttons.add_child(details_button)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(gap)
	copy_button = Button.new()
	copy_button.text = "Copy Log"
	copy_button.tooltip_text = "Copies the whole log, to paste in a message when asking for help."
	copy_button.pressed.connect(copy_log)
	buttons.add_child(copy_button)
	stop_button = Button.new()
	stop_button.text = "Stop"
	stop_button.tooltip_text = "Stops building. Your saved edits stay as they are."
	stop_button.pressed.connect(func() -> void: stop_pressed.emit())
	buttons.add_child(stop_button)
	close_button = Button.new()
	close_button.text = "Close"
	close_button.pressed.connect(hide)
	buttons.add_child(close_button)


## Shows the panel for a new build named WHAT ("Building your level"), its log empty and folded.
func open(what: String) -> void:
	dress()
	began = Time.get_ticks_msec()
	icon.texture = EditorInterface.get_editor_theme().get_icon("Play", "EditorIcons")
	icon.modulate = EditorInterface.get_editor_theme().get_color("accent_color", "Editor")
	title.text = what
	step.text = "Starting…"
	var muted: Color = EditorInterface.get_editor_theme().get_color("font_readonly_color", "Editor")
	step.add_theme_color_override("font_color", muted)
	bar.visible = true
	bar.indeterminate = true
	log_view.text = ""
	details_button.set_pressed_no_signal(false)
	show_details(false)
	stop_button.visible = true
	close_button.visible = false
	time_label.text = ""
	tick()
	set_process(true)
	place()
	move_to_front()     # over the first steps card and anything else the editor shows
	show()


## The look, made again on each open so it follows the editor's scale.
func dress() -> void:
	var theme: Theme = EditorInterface.get_editor_theme()
	var scale: float = EditorInterface.get_editor_scale()
	var main_size: int = theme.get_font_size("main_size", "EditorFonts")
	# The editor theme's colours (warm coal and gold, or the light look).
	var base: Color = theme.get_color("base_color", "Editor")
	var text: Color = theme.get_color("font_color", "Label")
	var muted: Color = theme.get_color("font_readonly_color", "Editor")
	var look := StyleBoxFlat.new()
	look.bg_color = base
	look.set_corner_radius_all(roundi(12 * scale))
	look.set_content_margin_all(MARGIN * scale)
	look.shadow_color = Color(0, 0, 0, 0.45)
	look.shadow_size = roundi(24 * scale)
	look.shadow_offset = Vector2(0, 6 * scale)
	look.anti_aliasing = true
	add_theme_stylebox_override("panel", look)
	custom_minimum_size = Vector2(WIDTH * scale, 0)
	var box := get_child(0) as VBoxContainer
	box.add_theme_constant_override("separation", roundi(GAP * scale))
	box.get_child(0).add_theme_constant_override("separation", roundi(10 * scale))
	box.get_child(box.get_child_count() - 1).add_theme_constant_override("separation", roundi(8 * scale))

	title.add_theme_font_override("font", theme.get_font("bold", "EditorFonts"))
	title.add_theme_font_size_override("font_size", roundi(main_size * 1.35))
	title.add_theme_color_override("font_color", text)
	time_label.add_theme_color_override("font_color", muted)
	step.add_theme_font_size_override("font_size", roundi(main_size * 1.1))

	bar.custom_minimum_size = Vector2(0, 8 * scale)
	var track := StyleBoxFlat.new()
	track.bg_color = theme.get_color("contrast_color_1", "Editor")
	track.set_corner_radius_all(roundi(4 * scale))
	bar.add_theme_stylebox_override("background", track)
	var fill := track.duplicate() as StyleBoxFlat
	fill.bg_color = theme.get_color("accent_color", "Editor")
	bar.add_theme_stylebox_override("fill", fill)

	var well := StyleBoxFlat.new()
	well.bg_color = theme.get_color("dark_color_1", "Editor")
	well.set_corner_radius_all(roundi(8 * scale))
	well.set_content_margin_all(12 * scale)
	for state in ["normal", "read_only", "focus"]:
		log_view.add_theme_stylebox_override(state, well)
	log_view.add_theme_font_override("font", theme.get_font("source", "EditorFonts"))
	log_view.add_theme_font_size_override("font_size", roundi(main_size * 0.9))
	log_view.add_theme_color_override("font_readonly_color", muted)
	log_view.custom_minimum_size = Vector2(0, LOG_HEIGHT * scale)

	details_button.add_theme_color_override("font_color", muted)
	details_button.add_theme_color_override("icon_normal_color", muted)
	# The dialogs' own buttons (the editor theme's DialogButton).
	for button in [copy_button, stop_button, close_button]:
		button.theme_type_variation = &"DialogButton"


## Folds or unfolds the log.
func show_details(shown: bool) -> void:
	var theme: Theme = EditorInterface.get_editor_theme()
	log_view.visible = shown
	details_button.text = "Hide Details" if shown else "Show Details"
	details_button.icon = theme.get_icon("GuiTreeArrowDown" if shown else "GuiTreeArrowRight", "EditorIcons")
	# The boxes learn the log's new size only on the next frame.
	place.call_deferred()


## Puts the panel in the middle of the editor's window.
func place() -> void:
	var parent := get_parent() as Control

	if parent == null:
		return

	reset_size()
	position = ((parent.size - size) / 2).round()


## One line the build wrote: added to the log, and when it says a step, shown above the bar.
func add_line(line: String) -> void:
	log_view.text += ("\n" if not log_view.text.is_empty() else "") + "%6.1f s   %s" % [
		(Time.get_ticks_msec() - began) / 1000.0, line]
	log_view.scroll_vertical = log_view.get_line_count()

	if line.begins_with(PROGRESS):
		show_step(line.trim_prefix(PROGRESS))


## STEP as the build said it: a counted step fills the bar, any other is shown as it is.
func show_step(said: String) -> void:
	var found: RegExMatch = COUNTED.search(said)

	if found == null:
		step.text = said + "…"
		bar.indeterminate = true
		return

	var done: int = int(found.get_string(2))
	var total: int = maxi(int(found.get_string(3)), 1)
	step.text = "%s: %d of %d…" % [STEP_WORDS.get(found.get_string(1), found.get_string(1).capitalize()), done, total]
	bar.indeterminate = false
	bar.max_value = total
	bar.value = done


## The build ended badly: WHY under the title, the log open to be copied.
func failed(why: String) -> void:
	set_process(false)
	icon.texture = EditorInterface.get_editor_theme().get_icon("StatusError", "EditorIcons")
	icon.modulate = Color.WHITE
	title.text = "The build stopped"
	step.text = why.left(1).to_upper() + why.substr(1)
	step.add_theme_color_override("font_color", EditorInterface.get_editor_theme().get_color("error_color", "Editor"))
	bar.visible = false
	stop_button.visible = false
	close_button.visible = true
	details_button.set_pressed_no_signal(true)
	show_details(true)
	move_to_front()
	show()


## Shows that the build is being stopped.
func stopping() -> void:
	step.text = "Stopping…"
	stop_button.visible = false


## Puts the title, the step and the whole log on the clipboard.
func copy_log() -> void:
	DisplayServer.clipboard_set("%s\n%s\n\n%s" % [title.text, step.text, log_view.text])
	copy_button.text = "Copied"
	get_tree().create_timer(2.0).timeout.connect(func() -> void:
		if is_instance_valid(copy_button):
			copy_button.text = "Copy Log")


## The time so far, as m:ss; written only when it changes.
func tick() -> void:
	var seconds: int = (Time.get_ticks_msec() - began) / 1000
	var text := "%d:%02d" % [seconds / 60, seconds % 60]

	if time_label.text != text:
		time_label.text = text


func _process(_delta: float) -> void:
	if not visible:
		set_process(false)
		return

	tick()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PARENTED:
		var parent := get_parent() as Control

		if parent != null:
			parent.resized.connect(place)
