@tool
extends PanelContainer
## The build's status in the middle of the editor (play.gd shows it while Play Level or Fix runs):
## what it does now, a bar, and every line the build writes, each with the seconds since it began.
## When the build fails it stays, so the log can be copied and sent; Close puts it away.
## It takes no clicks outside its own box, so the level can still be looked at.

# =============================================================================
# VARIABLES
# =============================================================================

var title: Label
var step: Label
var bar: ProgressBar
var log_view: TextEdit
var stop_button: Button
var copy_button: Button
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
	var box := VBoxContainer.new()
	add_child(box)
	title = Label.new()
	box.add_child(title)
	step = Label.new()
	step.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	box.add_child(step)
	bar = ProgressBar.new()
	bar.show_percentage = false
	box.add_child(bar)
	log_view = TextEdit.new()
	log_view.editable = false
	log_view.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	log_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_view.tooltip_text = "Everything the build wrote. Select and copy, or press Copy Log."
	box.add_child(log_view)
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	box.add_child(buttons)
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


## Shows the panel for a new build named TITLE ("Building your level"), its log empty.
func open(what: String) -> void:
	var scale: float = EditorInterface.get_editor_scale()
	custom_minimum_size = Vector2(640, 360) * scale
	var theme: Theme = EditorInterface.get_editor_theme()
	title.add_theme_font_override("font", theme.get_font("bold", "EditorFonts"))
	# A window's own solid look: over the level it must not show the view through.
	var look := theme.get_stylebox("panel", "PopupPanel").duplicate() as StyleBox
	look.set_content_margin_all(16 * scale)
	if look is StyleBoxFlat:
		look.bg_color.a = 1.0
	add_theme_stylebox_override("panel", look)
	began = Time.get_ticks_msec()
	title.text = what
	step.text = "Starting…"
	bar.indeterminate = true
	log_view.text = ""
	stop_button.visible = true
	close_button.visible = false
	place()
	move_to_front()     # over the first steps card and anything else the editor shows
	show()


## Puts the panel in the middle of the editor's window.
func place() -> void:
	var parent := get_parent() as Control

	if parent == null:
		return

	size = get_combined_minimum_size()
	position = ((parent.size - size) / 2).round()


## One line the build wrote: added to the log, and when it says a step, shown above the bar.
func add_line(line: String) -> void:
	log_view.text += ("\n" if not log_view.text.is_empty() else "") + "[%5.1f s] %s" % [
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


## The build ended badly: WHY above the log, which stays to be copied.
func failed(why: String) -> void:
	title.text = "The build stopped"
	step.text = why
	bar.indeterminate = false
	bar.value = 0
	stop_button.visible = false
	close_button.visible = true
	place()
	move_to_front()     # over the first steps card and anything else the editor shows
	show()


## Shows that the build is being stopped.
func stopping() -> void:
	step.text = "Stopping…"
	stop_button.visible = false


func copy_log() -> void:
	DisplayServer.clipboard_set("%s\n%s\n\n%s" % [title.text, step.text, log_view.text])
	copy_button.text = "Copied"
	get_tree().create_timer(2.0).timeout.connect(func() -> void:
		if is_instance_valid(copy_button):
			copy_button.text = "Copy Log")


func _notification(what: int) -> void:
	if what == NOTIFICATION_PARENTED:
		var parent := get_parent() as Control

		if parent != null:
			parent.resized.connect(place)
