/* SPDX-License-Identifier: MIT */
/* OpenRAC Editor: the rigs the editor knows, by "<game>/<moby class>" ("<game>/hero" for the hero):
	* which joints are a character's jaw, eyelids and head, its moods' poses and its gaits
	* (docs/CUTSCENE_FORMAT.md, `face.rig`). A project adds its own in res://cutscene_rigs.json. */

#pragma once

namespace cutscene_rigs {

// The rigs the editor knows. Ratchet's joints are listed in docs/CUTSCENE_FORMAT.md, Face and
// gaits.
inline constexpr const char *BUILT_IN = R"RIGS({
	"rac1/hero": {
		"parts": {
			"spine": [1, 7],
			"head": [8, 51],
			"left_arm": [52, 71],
			"right_arm": [72, 91],
			"legs": [92, 103],
			"tail": [104, 110]
		},
		"feet": [[92, 93, 94, 1], [98, 99, 100, 1]],
		"jaw": {
			"joint": 10,
			"axis": [
				-1,
				0,
				0
			],
			"open": 25
		},
		"head": {
			"joint": 8,
			"axis": [
				0,
				0,
				-1
			],
			"limit": 60
		},
		"moods": {
			"happy": [
				{
					"joint": 37,
					"rotation": [
						0.0,
						0.0,
						0.1736,
						0.9848
					]
				},
				{
					"joint": 51,
					"rotation": [
						-0.0,
						-0.0,
						-0.1736,
						0.9848
					]
				},
				{
					"joint": 25,
					"rotation": [
						0.0698,
						0.0,
						0.0,
						0.9976
					]
				},
				{
					"joint": 29,
					"rotation": [
						-0.0698,
						-0.0,
						-0.0,
						0.9976
					]
				}
			],
			"angry": [
				{
					"joint": 25,
					"rotation": [
						-0.1736,
						-0.0,
						-0.0,
						0.9848
					]
				},
				{
					"joint": 29,
					"rotation": [
						0.1736,
						0.0,
						0.0,
						0.9848
					]
				}
			],
			"surprised": [
				{
					"joint": 25,
					"rotation": [
						0.1736,
						0.0,
						0.0,
						0.9848
					]
				},
				{
					"joint": 29,
					"rotation": [
						-0.1736,
						-0.0,
						-0.0,
						0.9848
					]
				},
				{
					"joint": 10,
					"rotation": [
						-0.0698,
						0.0,
						0.0,
						0.9976
					]
				}
			],
			"sad": [
				{
					"joint": 25,
					"rotation": [
						0.1305,
						0.0,
						0.0,
						0.9914
					]
				},
				{
					"joint": 29,
					"rotation": [
						-0.1305,
						-0.0,
						-0.0,
						0.9914
					]
				},
				{
					"joint": 26,
					"rotation": [
						-0.1305,
						-0.0,
						-0.0,
						0.9914
					]
				},
				{
					"joint": 30,
					"rotation": [
						0.1305,
						0.0,
						0.0,
						0.9914
					]
				}
			]
		},
		"gaits": [
			{
				"seq": 0,
				"speed": 0
			},
			{
				"seq": 3,
				"speed": 0.5
			},
			{
				"seq": 4,
				"speed": 3
			}
		]
	}
})RIGS";

} // namespace cutscene_rigs
