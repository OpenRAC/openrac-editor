# Editor tools

Longer notes for the Python tools in openrac/tools. Each file's own docstring says what it is
and how to run it; this page holds the details.

## behaviours.py

A moby of another level's class that has a move is not placed: the mod makes it, so its entry has
"class", "position", "rotation" (radians) and "scale" in place of "spawn_id", and the class comes
for its look and animations only (its code never runs). One with no move stands still.

The presets and their numbers (metadata rc1_behaviour_<name>; a missing one takes its default):

```
spin       speed (degrees a second; below 0 the other way)
bob        height (units), period (seconds for one up and down)
patrol     distance (units out along the way it faces, then back), speed (units a second)
orbit      radius (units), speed (degrees a second; above 0 to its left, below to its right)
face_hero  speed (degrees a second it turns)
follow     speed (units a second), distance (how near the hero it stops), range (how near the
           hero must be; 0: always)
wander     radius (units round where it stands), speed (units a second), pause (seconds it
           stands at each place)
```

and for each, sequence: the class's animation it plays standing (-1: its own), and
walk_sequence: the one it plays while it moves (-1: the standing one). The mod clamps each number.

## carry.py

What is carried, for each moby (the level's objects):

- moved, turned or scaled: the node's transform;
- another class: the node's class scene;
- values (`rc1_*` metadata, the pvars `rc1_pv_*`, the links `rc1_link_*`): each value the old
  node has that differs from what the old gameplay copy says (a value the old node does not
  have is left as the fresh project has it: an older editor did not write every value);
- deleted: the node goes;
- added (a copy made in Godot, or a class scene dropped in): the node, with what it is an
  instance of, after the level's mobys.

What is not carried, and listed so the player can redo it: edits of cameras, volumes, sounds,
paths, grind paths, moby groups, level settings, light sets and light zones; ties and shrubs; the
level's collision and the moby classes' collision; imported static models. Matching a moby of the old project to the
fresh one is by its place in the level's table when both tables list the same classes in the same
order (true of the two gameplay copies of every PAL level), else by class and spawn number.

```
carry_level(old_scene, old_gameplay, new_scene, new_gameplay) -> (new scene text, report)
```

## collision_fix.py

The collision nodes that were that ground's (most of their floor nearer it than any house or tie) are taken out
of Game/Collision and one node, DrawnGround (collision/drawn_ground.glb), takes their place; walls
and other nodes (a house, the ties' blocks) stay as they are.

## collision_scene.py

```
Game/Collision            hidden; metadata rc1_collision = 1 (this layout)
  Tile_XX_YY              an instance of tile_XX_YY.glb
Game/HeroWalls            hidden
  HeroWall_NNN            an instance of hero_NNN.glb
```

A tile has one primitive per type byte, with a material named `rc1_surface_XX` (the byte in hex:
bits 0-4 the surface id, 5-6 the footstep sound class, bit 7 the query exclusion; COLLISION.md),
coloured as the surface. In Blender the material is the face's type: assign another
`rc1_surface_XX` material to change it. Positions are game units and axes, exactly the grid the
game stores (1/16 unit across, 1/64 up), so an untouched tile reads back as the same triangles.

What a modder can do, and what the packer makes of it:

- delete a tile or a hero wall: its triangles are removed;
- move, turn or scale a tile: its triangles move;
- edit a tile's or hero wall's glTF (Blender), keeping its name: the triangles differ;
- add a node under Game/Collision: an instance of any .glb/.gltf, or a MeshInstance3D with a
  BoxMesh, PlaneMesh or QuadMesh, with `rc1_surface` metadata for its type byte (0x1f, "no special
  surface", without one; a material named rc1_surface_XX in a glTF wins); under Game/HeroWalls, a
  new hero group the same way;
- set `rc1_surface` on a tile node: every face of it takes that type byte;
- edit faces with the editor plugin (addons/openrac_collision, the Collision dock): it leaves the
  tiles as they are and keeps its edits as metadata of Game/Collision, saved with the scene:

```
rc1_removed       PackedInt32Array, ten per face: its corners x0 y0 z0 x1 y1 z1 x2 y2 z2 in
                  1/64 game units (the tiles' positions times 64, glTF's winding), its type byte
rc1_added         the same form: faces added (a repaint or a move is the face removed and added
                  again), on the game's grid
rc1_hero_removed  ten per face: the hero wall's number (HeroWall_NNN), then the corners
```

```
scene_collision applies them on top of what the nodes hold.
```

The packer compares the scene's triangles with the disc's (collision.Block): what is gone is
removed from every cell holding it, what is new goes into every cell it touches, and every other
cell keeps its bytes (collision.edit). Standard library only.

### expanded_level_data

The game reads the whole level-data container into the top of its 32 MiB. A container that grew
by a second core ran into the game's own code (a crash while the HUD loads), so a stream that fits
keeps its slot (force only mounts the level in virtual sectors, for the expanded RAM). One that
does not fit is appended on a 0x40 boundary and the container's core range points at it.

## effects.py

- inside a whole crate, four faint quads on the crate's sides whose texture slides with
  the view (the "shimmer"),
- once the crate is broken, a small sphere in effect texture 21 turned to face the camera,
  bobbing, ringed by a pulsing added glow (effect texture 11).

nanotech() reads those tables from the level's program, where they sit together (the
sphere's 290 vertices, texture coordinates and colours, the glow ring's 96 vertices and 32
quads, the shimmer's 16 vertices and 4 quads); rc1/nanotech.gd draws them.

Rilgar's electric gates (class 838) hide their model and draw five beams instead
(draw_electric_gate_beams): each beam is two added quads, a thin outer one and a thicker inner
one, 10 long across the gate at heights 1 to 5 in its frame, in effect texture 19, their
colours pulsing between two reds over 64 frames, each beam a fifth of the way on.
electric_gate() reads its tables and values from the level program by the disc's addresses.

Its sparks: eight points circle the ball, each about an axis of its own, and leave a trail
of fading particles. The trail's particle texture is the one the level's particle type list
gives type 62, mode 2 (spark_texture; Rilgar: 33). Each point also carries a bigger particle;
that one is not drawn.

## foreign_classes.py

```
<out>/level_NN/classes.tsv           one "class<TAB>level" a line
<out>/level_NN/classes/<class>.bin   the class's data from its level's core
```

and places the moby with a copy of the first moby of that class in its own level: its fields and its
pvar block. The mobys its links name there come with it (linked), as does each class its update
can make that the level lacks (spawns.py), and its level's tables, moved to where it stands, go
to worlds.bin (world, write_worlds). Rac1 only, on any of its discs. Any level's class can come
into any other: only its level's data is swapped in for the call, and every level's data ends
below every level's program end.

### worlds.bin

`write_worlds` writes it in the packed level's folder: for each imported moby (and each moby it
brought along), its level's tables moved to where it stands, and the mobys that use them.

```
"ORWD", 1, worlds, bindings
worlds   {at, size, relocs, sets}: at `at`, its relocs (u32 offsets in its data of words
         its address is added to), its sets {global, index, value, value is an offset},
         its data (`size` bytes)
bindings {class, world, x, y}: the moby of that class packed at that x and y
```

## game_scenes.py

What a .cutscene keeps: the camera key per tick (cuts as cuts, the field of view), each actor's
class and place per frame and its own animation (every joint per 30 Hz frame, in poses/ beside
the file: the scene's frames, so the actors move and turn as in the game), the subtitles, the
speech as WAV per language.

```
python3 editor/game_scenes.py DISC.iso --level 3 --out DIR [--scene K]
```

## gamedata.py

```
+0x04  light sets       count, pad[3]; 0x40 records {f32 colour A[4], direction A[4],
                        colour B[4], direction B[4]}: two directional lights each, the
                        level's moby light bank (the loader takes 12 at most)
+0x80  light zones      count, pad[3]; count {f32 x, y, z, radius squared} circles, then
                        count 0x80 records {f32 matrix[4][4] (world to the zone's unit box),
                        u8 colour A[4], colour B[4], s32 set A, set B, flags (1: on), 0x2C
                        bytes}: where the hero takes his light from (HeroEnvLighting)
+0x00  level settings   0x50 bytes: background and fog colours (three s32 each), fog near
                        and far distance and intensity, death height, ship position and
                        rotation about Z (f32), ship path, ship camera cuboids (s32), pad[2]
+0x08  cameras          count, pad[3]; 0x20 records {s32 class, f32 position[3],
                        f32 rotation[3], s32 pvar}
+0x0C  sound instances  count, pad[3]; 0x90 records {s16 class, s16 m-class, u32 a run-time
                        pointer (0 on the disc), s32 pvar, f32 range, then a shape body}
+0x60..+0x6C  cuboids, spheres, cylinders, pills: count, pad[3]; 0x80-byte shape bodies
                        {f32 matrix[4][4] (rows: the local axes' images, then the centre;
                        W 0, 0, 0, 0.01), f32 inverse[3][4] (the 3 x 3 inverse, W 0),
                        f32 euler[3] (R = Rz * Ry * Rx), u32 0}
+0x70  paths            count, data offset, data size, pad; count s32 offsets into the data;
                        data at a multiple of 16: per path {s32 count, pad[3]} and count
                        {f32 x, y, z, w} points
+0x74  grind paths      the same, with count 0x20 records {f32 bounding sphere[4], s32 flag,
                        pad[3]} before the offsets
+0x48  moby groups, +0x4C..+0x5C the pvars (gameplay.py)
```

Pvars are the per-instance class variables: one block per moby, camera or sound that has one
(pvar index), each a multiple of 16 bytes. Three lists make words of a block special: the moby
links (+0x50, the word is a moby's place in the table, which the loader makes a run-time moby
index), the pointer fixups (+0x5C, an offset in the block the loader makes an address) and the
shared-data records (+0x4C, the field gets an address in the shared blob). The layouts the
decompilation knows (games/rac1/decomp/include/pvars/moby_pvars.h, `struct update<class>`, adapted there from
Wrench, GPL-3.0-or-later; the camera header from port/assets/world/cameras.h, after ReRAC, ISC)
give fields names and types; the rest of a block is shown as its 32-bit words.

The formats follow the port's readers (port/assets/world/gameplay.h, cameras.h and
port/assets/disc/volumes.h, adapted from ReRAC, https://github.com/re-rac/rerac, ISC License,
Copyright (c) 2026 ReRAC contributors) and Wrench's documentation of the RAC1 gameplay file;
the record layouts were measured on all 19 PAL levels (editor/README.md, "Gameplay data").

The scene side (godot.py calls `moby_metadata` and `write_scene`; pack.py calls `pack_level`):

```
Game/LevelSettings            metadata: the settings; child Ship, the ship's place
Game/LightSets                metadata rc1_set_<n>: each light set's 16 floats
Game/LightZones/LightZone_NNNN gameplay/light_zone.tscn: the zone's unit box through its
                              transform; its colours, sets, reach and whether it is on
Game/MobyGroups               metadata rc1_group_<n>: each group's members, by node name
Game/Cameras/Camera_NNNN      gameplay/camera.tscn: position and rotation; class, pvars
Game/Sounds/Sound_NNNN        gameplay/sound.tscn: the shape body's matrix; class, range, pvars
Game/Volumes/Cuboids/Cuboid_NNNN (Spheres, Cylinders, Pills): gameplay/<kind>.tscn, the unit
                              shape through the record's matrix, translucent
Game/Paths/Path_NNNN          Path3D: the points in its Curve3D, the fourth floats as rc1_w
Game/GrindPaths/GrindPath_NNNN Path3D: as paths, with rc1_bounding_sphere and rc1_flag
```

and on each moby, camera and sound with a pvar block: rc1_pvar (the block's 32-bit words: a
number with a decimal point or an exponent is a float, any other an integer), rc1_pv_<field>
(a typed field of a known layout) and rc1_link_<offset> (the moby a link names, by node name).

Packing compares what the scene has with what the extractor wrote, as 32-bit floats: what was
not edited keeps its bytes, and a scene nobody edited packs to nothing. A missing node or key is
"not edited". Standard library only.

## gameplay.py

```
+0x44  moby instances      count, the runtime mobys kept spare for what the game spawns
                           while it runs, pad[2], then 0x78-byte records (mobys.py)
+0x48  moby groups         count, bytes of members, pad[2]; one s32 per group, the offset
                           of its members or -1; the members, u16 moby indices, the last
                           of a group with 0x8000 set
+0x4c  shared data         size, count, pad[2]; a blob of `size` bytes; `count` records
                           {u16 pvar, u16 offset in its block, s32 offset in the blob}
+0x50  pvar moby links     {s32 pvar, s32 offset} until a negative pvar: the s32 at that
                           offset of that block is a moby's index in the table
+0x54  pvar table          {s32 offset, s32 size} per pvar, into the pvar data
+0x58  pvar data           the blocks, each at a multiple of 16
+0x5c  pvar pointer fixups as the links: that s32 is an offset in its own block
```

No section is moved unless it grows: a section that fits where it was is written there, and one
that does not goes to the end of the file with its header word changed, so every other section
stays where its own offsets expect it. Standard library only.

## godot.py

```
Level_NN              rc1/level.gd: fly camera when the scene is run
  WorldEnvironment    the sky, baked into sky.png, and flat ambient light
  Sun                 a directional light for the editor and the fly camera
  Game                game axes (Z up) rotated into Godot's (Y up)
    Terrain           terrain.glb, one node per fragment (editable children)
    Collision         collision.glb, hidden: the baked collision mesh by surface type
    Ties/Tie_NNNN     instances of ties/tie_<class>.glb
    Shrubs/Shrub_NNNN instances of shrubs/shrub_<class>.glb
    Mobys/<Class>_NNNN   instances of mobys/moby_<class>.tscn: the class's
                      mesh (or a box) and a label naming the class
```

Placements are node transforms in game units; fields the game stores
per instance are node metadata (rc1_*), so a packer can write them back.

Going Commando's, Up Your Arsenal's and Deadlocked's levels (wads.py) are written the same way,
with the same rc1_* metadata names, plus rc1_game on the level node. Their scenes are for looking
and making texture and model packs: the level packer reads Ratchet & Clank's and Going Commando's
mobys (pack_later.py) only, which the level node says (rc1_packable, and its description in the Scene dock).

## groups.py

```
groups.py write GEN LIBRARIES [DECOMP]
                                   the table again, from the port's generated C of a build
                                   (port/build/<preset>/games/rac1-ntsc/gen) and the version's
                                   libraries.tsv (its "The update of class N" hooks); with
                                   rac1-decomp's checkout (OpenRAC's games/rac1/decomp) also
                                   the updates no hook names (spawns.roles)
```

The game keeps no list of them, so they are read from its code: each place that takes a group
from the group table (its members walked as moby indices) is followed back, through locals and
through the parameters its callers pass, to a word of a moby's pvars. Each such word's place in
the pvars is worked out by the C compiler (clang), from the code's own types. A class gets the
words read anywhere in its update and the functions it calls. Standard library and clang.

## map_check.py

- cracks: an edge of the map's own terrain with nothing on its other side. A vertex on the middle
  of another edge (a T-junction) or a little off it (a gap) shows as a line of sky through the
  ground; a small closed ring of such edges with nothing over it is a hole.
- collision: the walkable top of the map's own terrain (not under a tie or a model), sampled every
  STEP units near where the hero can go, against the collision's top there. No collision under it lets the hero fall
  through; collision over it makes him stand in the air; collision far under it sinks him.
- things: placement.py's check on the drawn ground only (never on collision nobody sees), and a
  tie or shrub floating far over it.
- overlaps: a tie or static model with another one's faces through its middle.

`openrac_editor.py check-map` runs it; Check, Play, Pack, Add as planet and map export refuse a
level with problems (--keep-problems packs it anyway). `--fix` first mends what can be mended
without a choice: cracks welded and small holes filled (crack_fix.py), collision made from the
drawn ground (collision_fix.py), ties and models moved out of each other, things set down.
numpy only (the launcher's Python has it).

## moby_collision.py

The blob is what the game's own query kernels read (the segment, sphere and capsule queries and
coll_sphere_mobys, docs/engine/systems/COLLISION_QUERIES.md); the layout is the one the port's
port/game/rac1/host/collision.c reads from the game's memory (adapted from ReRAC, ISC License,
Copyright (c) 2026 ReRAC contributors), measured here on every class blob of the PAL and NTSC-U
discs (docs/engine/formats/MOBY.md, section 8):

```
0x00  u16  joints posed for the queries with flag 0x4 (primitive mask bit 0)
0x02  u16  joints posed for the other queries (mask bit 1)
0x04  s32  primitive bytes (0x20 each; bit 31 marks OpenRAC's 16-bit-index form)
0x08  s32  face bytes (4 each, or 8 each in that marked form)
0x0C  s32  vertex bytes (8 each)
0x10       the primitives, then the vertices, then the faces
```

A primitive (0x20 bytes): s8 kind, u8 4 (on every one of both discs; not read by the kernels),
u16 mask (bit 0 the flag-0x4 queries, bit 1 the others, bit 15 on the last primitive), then by
kind: 1 a sphere (centre at +0x10, radius at +0x1C); 2 a sphere on a joint (s32 joint at +4,
radius at +0xC, offset from the joint at +0x10); 3 an upright cylinder (height at +4, centre of
its base at +0x10, radius at +0x1C); 4 a capsule between two joints (s16 joints at +4 and +6,
radius at +0xC). A vertex is s16 x, y, z and a zero; retail faces have three u8 vertex indices
and a type byte. OpenRAC's marked form uses three u16 indices, a type byte and one pad byte.
Everything is in the class's packed units: the
game takes a point p of the blob to the world at the moby's position + its rotation of
p x the moby's scale / 1024, the moby's scale being the class scale times the instance's, so
the blob shares the units of the class's mesh (model units x 1024).

Standard library only.

## moby_collision_scene.py

```
Moby_<class>                the class scene's root
  Collision                 hidden; metadata rc1_collision_format = 1; scaled by the class scale,
                            so its children are in the class's model units (packed / 1024)
    Sphere_NN               MeshInstance3D, SphereMesh: a sphere (kind 1)
    JointSphere_NN          SphereMesh on joint rc1_joint, drawn at the bind pose (kind 2)
    Cylinder_NN             CylinderMesh, upright (kind 3)
    Capsule_NN              CapsuleMesh between joints rc1_joints, drawn at the bind pose (kind 4)
    Mesh_XX                 an instance of collision/moby_<class>_XX.glb: the triangles of type byte XX
```

Each child carries rc1_collision_kind (sphere, joint_sphere, cylinder, capsule, mesh) and
rc1_surface (a mesh's type byte; 0x1f for the primitives, which have none: a primitive hit reports
no surface), a primitive also rc1_index (its place in the blob) and rc1_queries (mask bits: 1 the
queries with flag 0x4, 2 the others). Colours are the level collision's (collision.colour).

What a modder can do, and what the packer makes of it: move, resize or delete a child (a sphere's
or cylinder's place and size, a joint sphere's offset and radius, a capsule's radius; a capsule
follows its joints, set by rc1_joints); change rc1_queries, rc1_joint, rc1_joints, rc1_surface;
edit a Mesh_XX glTF in Blender (a material named rc1_surface_YY gives its faces that type byte);
add a MeshInstance3D with a SphereMesh, CylinderMesh or CapsuleMesh (rc1_joint on a sphere puts
it on that joint; a capsule needs rc1_joints) or a BoxMesh, PlaneMesh, QuadMesh or a .glb instance
(triangles). Deleting every child removes the class's collision.

A class's collision is one blob in the level's core data that every moby of the class uses, so
an edit applies to all of that level's mobys of the class; each level has its own core, so the same
class in another level keeps its own. The packer writes the blob where the disc has it when it fits,
else at the end of the core data (the class header's +0x10 is an offset from the class, which the
loader turns into a pointer, so the blob can be anywhere in the core). Standard library only.

## moby_states.py

Packing a level (openrac_editor.py pack --states FILE --data DIR --levels DIR) works its mobys out again
from the packed level (after_pack): the packed table's order differs from the disc's once mobys
are added or deleted, so each entry also names its moby's node.

## openrac_editor.py

```
openrac_editor.py projects ISO OUT [--level N ...] an OpenRAC Editor project of editable levels
openrac_editor.py pack ISO PROJECT OUT             the edited levels, packed for the game
openrac_editor.py open EDITOR --path PROJECT ...   the editor on a project, its files brought up to date
openrac_editor.py planet ISO PROJECT OVERRIDES      one level's project packed and added as a new planet
                                                   (ISO "remembered": the disc the projects came from)
openrac_editor.py check LEVEL_PROJECT              what of the edits cannot be packed (the disc it was read from)
openrac_editor.py play LEVEL_PROJECT --packed ...  packed, then the game started on that level
openrac_editor.py terrain OP TERRAIN ...           a terrain mesh sculpted, painted, lit (terrain_tools.py)
```

Ratchet & Clank's levels are packed back; Going Commando's, Up Your Arsenal's and Deadlocked's open
to look at and to make texture and model packs from (early access). OUT is a new directory under
OpenRAC's assets/ or build/ (or anywhere, with --anywhere). Never commit or share it: see LEGAL.md.

### Updating projects

A level of the current schema is left as it is (it holds the player's edits). A missing level is
exported. A level an older extractor wrote moves to the backups folder, edits and all, a fresh one
takes its place, and carry.py carries the edits over. The editor's scripts (rc1/) and the Collision
dock are refreshed in every project. With AGAIN every level is replaced this way.

## pack.py

For each level whose scene differs from the disc, writes that level's
gameplay file (the placements) as the game stores it, and a list of the disc
sectors each file replaces. Either disc: each level header holds a gameplay
copy per video mode. Both native ports select the 60 Hz copy on their own disc
(disc.Version.gameplay), so that copy is the one read and replaced:

```
<out>/level_NN/gameplay_<version>.wad   the level's gameplay file, compressed
<out>/patches.tsv                 first sector, sector count, file: one line per file
<out>/changes.txt                 what was changed, in words
<out>/packed.json                 the disc it was packed from (overrides.py stacks it for that disc only)
<out>/level_NN/cutscenes/         the level's cutscenes, as OpenRAC Editor wrote them beside its
                                  scene, for the game's map player (pack_cutscenes)
```

The disc image is never written. The native port reads `patches.tsv` (its
`--mods` option) and serves those sectors from the files instead of the disc.

What it packs, for now: mobys that were moved, turned, scaled, given another
class or other values (the `rc1_*` metadata), added (a copy made in Godot, or
a class scene of the level dropped in) or deleted; the level's collision
(collision_scene.py) and its moby classes' collision, edited in the class
scenes (moby_collision_scene.py: a class's edit is every moby of that class
in that level), both into the level data's core. Ties and shrubs are packed
for the native port, as the files it draws them from (scenery.py:
<out>/level_NN/placements.json). The gameplay data (pvars, links, groups, volumes,
paths, cameras, sounds, level settings) is gamedata.py's, called from pack_level. Terrain
is a later step, as are classes the level does not have.

A moby the scene has as the extractor wrote it keeps its bytes on the disc,
so a scene nobody edited packs to nothing, and a level whose mobys were only
edited differs from the disc's in those records alone. Adding and deleting
write the table again, and with it what names mobys by their place in it
(gameplay.py).

### pack_level: new, deleted and imported mobys

A moby the scene has once keeps its place in the table. A node with another's index (Godot's copy)
or with none (a class scene dropped in) is a new moby after the table's own. It copies the moby it
was copied from, or the level's first moby of its class: a spawn number of its own, a copy of that
moby's pvars (and the fixups, links and shared records that name it), and its group. A moby with no
node left is deleted: the table closes up, and the groups and pvar links follow. A moby of an
imported class copies its Donor (a moby of it in its own level), in no group.

## pack_later.py

```
<out>/level_NN/gameplay_<version>.wad   the level's gameplay file, compressed
<out>/level_NN/header_<version>.bin     the level header's sector, when the file outgrew its place
<out>/patches.tsv, virtual.tsv          the disc sectors each file replaces, and the sectors past the disc
<out>/changes.txt                       what was changed, in words
<out>/packed.json                       the game and disc it was packed from
```

A Going Commando level header sits in the table of contents (wads.py); its gameplay range is
relative to the level file's first sector. What it packs, for now: mobys moved, turned, scaled or
given other values (the rc1_* metadata). A moby added, deleted or given another class is listed
as not packed: those rewrite the tables that name mobys by their place (Ratchet & Clank's
gameplay.py), which Going Commando's gameplay file lays out otherwise.

## placement.py

- soft things (plants, rocks: shrubs and ties) are lowered until no part of their underside is
  above the ground, and turned with the slope when the slope would bury one side;
- hard things (mobys: crates, lamps, people) need level ground under all of their underside and
  nothing of a wall inside them; where the spot is too steep or in a wall, the nearest good spot
  within SEARCH units is taken instead, else the thing is listed as a problem.

Things far over the ground (more than LIFT units: on water, hanging, flying) and the classes that
float by design (HOVER: bolts, Swingshot targets) are left as they are.

`openrac_editor.py place PROJECT [--check]` runs it on a project's level scene; the editor's
`place_on_ground` tool (MCP) and level generators use place_scene().

## positions.py

```
positions.py write GEN LIBRARIES [DECOMP]
                                   the table again, from the port's generated C of a build
                                   (port/build/<preset>/games/rac1-ntsc/gen) and the version's
                                   libraries.tsv (its "The update of class N" hooks); with
                                   rac1-decomp's checkout (OpenRAC's games/rac1/decomp) also
                                   the updates no hook names (spawns.roles)
```

A word is a place when the game sets a moby's position to it: `pos.z = vars->raised_z`, or eases
the position to it (a lift going to `vars->top`), followed
back through locals and the arguments callers pass as groups.py does. A word the code only adds to
a position (a speed) is not one. A class gets the words of its update and the functions it calls.
Standard library and clang.

## scenery.py

Packed: ties and shrubs that were moved, turned, scaled (each axis its own), given another class
of the level or other values, added (a copy, or a class of the level dropped under Game/Ties or
Game/Shrubs) or deleted. Each is lit again where it stands, as the game lights it at level load
(lighting.py). Not packed: what the game itself knows of them. The gameplay file's tie and shrub
tables and the level's collision stay the disc's, so a tie that was moved is drawn in its new
place and is still walked on in its old one, and a new one is walked through.

## shared_map.py

Each file of the pack is parts, in order: the map's own bytes, ranges of the player's files (an
extracted level's file, disc sectors, or a WAD stream on the disc unpacked), WAD streams packed
again, and a disc model placed in the level (its positions and normals moved, its light slots and
indices as the editor's bake writes them). What no part of the player's files gives is the maker's
own: their terrain, collision, textures and placements.

## skins.py

```
<out>/level_NN/skins.json      {"format": 1, "skins": [{"spawn_id", "model", "scale",
                                 "animations"}]}
<out>/level_NN/skins/<id>/model.glb, textures/   each model once, by its content
```

"spawn_id" is the moby's spawn id (+0xB2 in the game's moby), "scale" what the moby's own scale is
multiplied by, "animations" the skin's animation for each of the class's sequences (-1: the same
number when the skin has it, else its first).

The node's metadata: rc1_skin (res:// path of the model), rc1_skin_scale, rc1_skin_animations (a
list of animation numbers) and rc1_skin_asset (game/disc/level_NN/mobys/class, where it came from).

## spawns.py

The table is read from the game's code, so it is the same for every disc: each class's update
and every function it calls, and theirs, and each CreateMoby call there with a class number
written in the code (and each class whose sound it plays, or that it turns a moby into, which must be in the level
too). A class an update takes from its data (a spawner's pvars) is not found.
Standard library only.

## terrain_tools.py

```
python3 terrain_tools.py info  TERRAIN [--near X Y R]
python3 terrain_tools.py bake-light TERRAIN [--sun AZ EL] [--region X0 Y0 X1 Y1] [--ao 24]
                         [--bounce 1] [--sun-samples 8 --sun-soft 1.5]
python3 terrain_tools.py uv    TERRAIN --tile 3 [brush]
python3 terrain_tools.py paint TERRAIN --texture textures/terrain_0003.png [brush] [filters]
python3 terrain_tools.py sculpt TERRAIN --mode raise|lower|smooth|roughen|flatten --strength S [brush]
python3 terrain_tools.py rock-add TERRAIN --at X Y Z --radius R --height H [--undercut U --bulge B ...]
python3 terrain_tools.py build TERRAIN [--step 2] [--budget N] [--collision OUT.glb]
python3 terrain_tools.py undo  TERRAIN
```

A brush is --at X Y Z --radius R (a sphere; without it, the whole terrain). Coordinates are the
game's: x and y across, z up. Each change first copies TERRAIN to .terrain-backups/ next to it
(undo takes the newest back). Vertex colours run from 0 to 2 (1 is normal light), as the game's.

A rock recipe (terrain-rocks.json next to TERRAIN) lists rock shapes; build turns them into a
closed mesh with overhangs (naive surface nets over a density field) and puts it in TERRAIN as the
node "Rocks", textured by slope (grass on top, rock on the walls), UV-mapped and ready for a light
bake.

## test_editor_e2e.py

With OPENRAC_E2E_DRAWN=1 (and xvfb-run) it also draws the dock under a virtual display, and saves
the pictures to the folder OPENRAC_E2E_SHOTS names.

The editor's own errors fail it too: any ERROR line in its output that is not expected.

## voice_lab.py

```
python3 openrac/tools/voice_lab.py --data DATA hardware
python3 openrac/tools/voice_lab.py --data DATA models --languages en,fr
python3 openrac/tools/voice_lab.py --data DATA install chatterbox-multilingual
python3 openrac/tools/voice_lab.py --data DATA read DISC.iso
python3 openrac/tools/voice_lab.py --data DATA --game rac1 --version ntsc listen --languages en
python3 openrac/tools/voice_lab.py --data DATA --game rac1 --version ntsc voices
python3 openrac/tools/voice_lab.py --data DATA --game rac1 --version ntsc name --voice en-3 --character Clank
python3 openrac/tools/voice_lab.py --data DATA --game rac1 --version ntsc speak \
    --model chatterbox-multilingual --line KEY:0
python3 openrac/tools/voice_lab.py --data DATA --game rac1 --version ntsc pack
```

DATA is the launcher's data folder: the work goes in DATA/voices, the pack in DATA/overrides.

## voices/catalogue.py

- Ratchet & Clank: the extractor's audio catalogue lists the speech (help, vendor, scenes, the
  levels' scene lines, the credits) with its language; the level headers' scene records give each
  scene's subtitles, and so its lines and their words (game_scenes.py reads them).
- Going Commando: its speech is VAG files named by the developers (L9_bang_f: level 9, French).
  The disc is searched for them, and music and effects are left out by their names; the
  language comes from the name's ending, else from listening (speakers.py).

Words no subtitle gives are written down later by listening. Standard library only.

## voices/envs.py

```
voices/
  uv/                  uv, when the computer has none (fetched once)
  python/              the Python builds uv fetched for the environments
  envs/<model>/        one environment a model: its packages and openrac-env.json
  envs/listen/         the one that listens to the disc's speech (words and voices)
  models/              the models' weights (Hugging Face's cache)
  <game>-<version>/    a disc's speech, characters and the lines made (workspace.py)
```

A model gets an environment of its own because the models pin different versions of the same
packages (Chatterbox needs torch 2.6, VoxCPM a newer one). uv makes them: it fetches the Python a
model needs, picks the PyTorch build for the graphics card (--torch-backend), and keeps one copy
of a package that several environments share.

## voices/hardware.py

- NVIDIA (Windows, Linux): nvidia-smi, which comes with the driver.
- AMD (Linux): the amdgpu driver's files under /sys/class/drm. PyTorch runs AMD cards on Linux
  only (ROCm), so an AMD card on Windows is listed but not used.
- Apple Silicon: sysctl. The Mac's graphics share its memory (unified memory).
- Anything else (Intel graphics, AMD on Windows): listed, and the model runs on the processor.

## voices/lab.py

1. read      the disc's speech (catalogue.py) into the workspace
2. listen    each line cut from the disc; the words of lines without subtitles written down, long

```
clips without subtitles split where the words pause, every line's voice print, and
the voices grouped (speakers.py)
```

3. name      the player names a voice, or one line's speaker; names spread to other languages
4. speak     a model says a line's text (the disc's or the player's) in its character's voice,

```
from a sample made of that character's own lines; each try is a take, checked by
listening to it
```

5. pack      the takes the player chose, as a sound pack the game plays in place of the disc's

Each step reports progress through REPORT(stage, done, total, text) and can be run again: what an
earlier run made is kept unless it no longer fits (a line's text changed, a character renamed).

## voices/speakers.py

The grouping is plain Python: a pass that starts a new voice when a line is far from every voice
so far (longest lines first, as they are the surest), then rounds that move each line to its
nearest voice, then voices merged when their centres are close.

## voices/worker.py

```
{"id": 1, "op": "load", "backend": "chatterbox", "repo": "...", "device": "cuda"}
{"id": 2, "op": "speak", "text": "...", "language": "en", "reference": "ref.wav",
 "reference_text": "...", "out": "take.wav", "rate": 22050, "seed": 7, "loudness": 0.12}
{"id": 3, "op": "transcribe", "files": ["a.wav"], "language": null}
{"id": 4, "op": "embed", "files": ["a.wav"]}
{"id": 5, "op": "quit"}
```

An answer is {"id": n, "ok": true, ...} or {"id": n, "ok": false, "error": "..."}; long requests
also send {"id": n, "event": "progress", "done": k, "total": t} lines first. What the libraries
print goes to standard error, so it cannot break the answers. Only the standard library is
imported before a request needs more, so `hello` works in any Python.

## wadpack.py

- the stream is read in 0x2000-byte blocks, refilled by DMA: no packet
  crosses a block's end, and every block ends with a skip packet (a
  zero-distance long match) and at least 8 unused bytes after it;
- a literal run never follows a literal run (retail traps on it): one to
  three literals ride in the low bits of the match before them, and where
  there is no match before them, in a match that copies nothing.

The match search is greedy with a short hash chain: within a few percent of
the retail compressor, which is what matters for a file that has to be read
into the room the game has for it.
