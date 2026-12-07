# Editor add-ons

Notes for the scripts in `openrac/project` (the `rc1/` scripts and the `addons/` plugins). Each
script's own comment says what it is; this page holds the details.

## Collision edits (addons/openrac_collision/level_faces.gd)

Points are game units in the collision layers' space (Z up). The tiles never change: the edits
live on Game/Collision as metadata, saved with the scene, and the packer applies them
(`collision_scene.py`, `layer_edits`).

```
rc1_removed       ten ints per face: its corners in 1/64 game units, glTF winding, then its type byte
rc1_added         the same form, on the game's grid (1/16 across, 1/64 up)
rc1_hero_removed  ten ints per face: the hero wall's number, then its corners
```

A repaint or a move is the face removed and added again. An added face edited again changes in
place, and one that comes back to a removed face cancels both.

## Asset library (addons/openrac_library/library.gd)

A checkout keeps level projects in `assets/levels/<game>/<disc>/level_NN`, an installed launcher in
`<install>/active/<game>/data/levels/<disc>`. From the project's folder the library finds the other
discs of its game and the other games beside it. `--openrac-library DIR` after `--` on the editor's
command line, and the project setting `openrac/library/folders`, add more folders.

What a placed asset is (`status()`):

- FULL: this level has its class, so it is the game's own moby, tie or shrub, and pack writes a
  record.
- LOOK: anything else, placed as static scenery under Game/StaticAssets. `static_assets.py` bakes
  it into the terrain at pack, with collision when `rc1_static_collision` is on.

## Assets plugin (addons/openrac_library/plugin.gd)

- A class this level has goes under Game/Mobys, Game/Ties or Game/Shrubs, as the game's own.
- Anything else goes under Game/StaticAssets, with its class scale and collision on for mobys and
  ties.
- Godot's own drop may put the node anywhere: it is moved to its group right after, in place.

Other parts: `behaviour_inspector.gd` (Behaviour section), `foreign_inspector.gd` (Imported class
section), `play.gd` (Play level), `voices_dock.gd` (Voices dock), `draw_distance.gd` (ties and
shrubs drawn only as far as the game does, in light mode).

## Moby scenes (rc1/moby.gd)

- Light: the model gets the moby's own light: the ambient colour (`rc1_colour`, 0x80 = 1.0) and the
  light word (`rc1_light`) that `rc1/lit_moby.gdshader` reads. A moby without them (one a cutscene
  adds) keeps what CreateMoby gives: set 0, ambient 0x40.
- Animation: a placed moby plays the class's sequence 0, looping, as the game starts every moby. In
  the editor it follows the cutscene preview's time. A cutscene actor is posed by its actor node.
- Start state: what the game does with a moby when the level starts. `moby_states.py` runs the
  level for a few seconds and writes `moby_states.json` beside `level.json` (a missing moby is not
  there, "hidden" is not drawn). Without that file the spawn flags and the class's rule
  (`rc1/class_rules.json`) explain it. Properties shows it read-only. A hidden moby is not drawn,
  or drawn faint with `openrac/editor/show_hidden_mobys`.

The states program gets the game's data, the port's levels and itself from the launcher
(`--openrac-data`, `--openrac-levels`, `--openrac-states` after `--`). Without them the data comes
from `OPENRAC_DATA` and the rest from the checkout (`assets/levels/rac1/<version>/level_NN`).

## Code-drawn effects (rc1/nanotech.gd, rc1/electric_gate.gd)

The nanotech crate's ball (class 501) and the electric gate's beams (class 838) are drawn by the
game's code, not a model (`effects.py` writes their tables).

- Nanotech, "whole": the ball inside the crate's glass, and four faint quads whose texture slides
  with the view. "Broken": the crate gone, the ball where it was. The ball is a half sphere turned
  to the camera with a pulsing ring, bobbing; eight sparks circle it, leaving fading trails.
- Gate: five beams across it, 1 to 5 above it, each a thin outer and a thicker inner quad with
  pulsing colours. The game draws every shut gate of the first gate's group; Rilgar's gates share
  one group, so here each shut gate draws its own.

Both follow the cutscene preview's time, else their own. In light mode an effect without a
cutscene stands still, so the editor draws only on a change. Neither is saved.

## Project check (rc1/check.gd)

```
godot --headless --path PROJECT --import
godot --headless --path PROJECT --script res://rc1/check.gd
```

Every placed mesh must be textured. Each level scene's counts, triangles and bounds, its sky, its
placed mobys and every class scene (models, textures, skeletons, bones, animations) must match
`level.json`. Moby meshes and the collision layer are counted on their own, and so are the class
scenes' Collision nodes.
