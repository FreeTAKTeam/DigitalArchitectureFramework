# DAF 7.0 element icons

One icon for each of the 78 element stereotypes in the DAF 7.0 profile, for Dafrion and Sparx EA. They are redrawn from the DAF 6 icons in `Icons/SVG`: the metaphors and domain colours are kept, on one grid with one stroke.

| Folder | Use |
|---|---|
| `svg/` | `currentColor` icons for Dafrion: the app sets the colour per domain or theme. The tint is `fill-opacity="0.18"`. |
| `svg-color/` | The same icons with the domain colour built in, for Sparx EA and other tools that do not apply CSS. |
| `ea/bmp/` | 16 × 16, 24-bit BMP on white, the format of the DAF 6 files in `Icons/bmp`. The EA profile generator reads them. |
| `ea/png/` | 16 × 16 PNG with a transparent background. |
| `build_icons.py` | The only source. Edit an icon here and run `python build_icons.py --ea`. Do not edit the SVG, BMP or PNG files by hand. `--ea` needs Microsoft Edge and Pillow. |

## Using the icons in EA

`Generate DAF Profile.vbs` reads each stereotype's icon from `IconPath + <stereotype> + ".bmp"`. `IconPath` is set in `DAF M3 Conf.vbs` and is `C:\tmp\Icons\` today. To switch EA to the DAF 7 icons:

1. Copy `ea/bmp/*.bmp` into `IconPath`.
2. Run Generate DAF Profile.
3. Export the MDG technology. Each export bumps the Beta number.

The files are named after the stereotypes in the profile, so `dStakeholder.bmp` replaces the DAF 6 `dStakeHolder.bmp`.

## Construction

* A 24 × 24 px grid, with a 20 × 20 live area (2 px padding).
* A 1.75 px stroke with round caps and joins.
* Outline plus tint: one key shape is filled with the stroke colour at 18 %.
* Sizes: 16 px in the model tree, 24 px in toolbars, 48 px in palettes.

## Domains

| Domain | Stroke | Tint | Dark-mode stroke |
|---|---|---|---|
| Strategy & Portfolio | `#5F7F0C` | `#E6F1C2` | `#B5D44A` |
| Business & Operating Model | `#1F7A4D` | `#D4EEDF` | `#5CC98F` |
| Finance & Measurement | `#A2570B` | `#FBE5C8` | `#F0A957` |
| Requirements & Governance | `#C0342B` | `#FADBD7` | `#F27C72` |
| Application & Digital Engineering | `#5140D8` | `#E3E0FD` | `#A69BFF` |
| Data & API | `#1767B8` | `#D5E6F8` | `#6AAEF0` |
| Technology & Deployment | `#44536A` | `#DFE5EE` | `#A9B6C9` |

Each icon file is named after its stereotype, for example `svg/dCapability.svg`.

## Shape scripts

The shape scripts in `shapescripts/DAF7/<stereotype>.shapescript` draw the same icons with EA shape-script commands (`StartPath`, `BezierTo`, `FillAndStrokePath`…), not as Image Library bitmaps. Each element shows its icon in a decoration `daf7icon` at the top right, in every notation. The exceptions are elements drawn as their icon at full size: Role, Stakeholder, an actor that is not a worker or partner, and Capability, Objective or Test in icon notation. A shape script cannot be attached to stereotypes of operations and attributes (Rule, API Operation, API Parameter, JSON Attribute), so they show only their toolbox icon.

The drawing commands sit between `// <daf7icon box="x0,y0,x1,y1" pen="n">` and `// </daf7icon>`. `python build_icons.py --shapescripts` redraws them from the icon source. Edit the rest of a script by hand. To load the scripts into the model, set each profile stereotype's `_image` attribute: `build_icons.ea_image_xml(text)` gives the value EA stores. Then save the profile and generate the MDG technology.
