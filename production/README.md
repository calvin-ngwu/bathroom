# Blender and render sources

[room.blend](room.blend) is the editable scene for the published layout, with the glass shower beside the toilet and the oak vanity across from it. Open it in Blender 4.3.2. All five image textures are packed in the blend file. Their editable image copies are in `textures/`, and the images used to make those textures are in `inputs/`. `masters/` holds the two original multilayer linear EXR renders with their denoising passes. The finished images and web assets are in [dist](../dist/).

Run the commands on this page from `production/`. Enable **Rendered** viewport shading to see the materials and lights in Blender. The saved camera sits near the doorway. The exterior camera and wall visibility used for the final images are set by the render scripts.

## Prepare a rebuild environment

The original build used Linux, Blender 4.3.2, Python 3.12, Intel Embree 4.3.3, GCC with OpenMP, Mesa EGL, and Intel Open Image Denoise 2.3.3. Blender can open the packed scene without the other build tools. Install the Embree 4 development headers and library for the browser lighting bake. Place the [OIDN command-line tool](https://github.com/RenderKit/oidn/releases/tag/v2.3.3) on your path for stills, or set `OIDN_DENOISE` to the executable's full path.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Re-create the Blender scene and website geometry

Edit the saved blend directly or modify the procedural model in `room.py`. The following command reconstructs `room.blend` from the script and overwrites it. Commit or copy any edits made directly in Blender before running it.

```sh
blender -b -t 2 --python-exit-code 1 -P room.py
```

Run the exporter and both light bakes against the current blend after making changes.

```sh
bash build-viewer.sh
```

The bake replaces `room.bin`, `palette.json`, the two lightmaps and five WebP textures in `../dist/`. Override `BLENDER`, `PYTHON`, `CXX`, `EMBREE_INCLUDE_DIR`, `EMBREE_LIBRARY`, or `THREADS` for your toolchain. For example, use `EMBREE_LIBRARY=/path/to/libembree4.so` when the library is outside the linker's default search path.

The viewer ties lighting, material IDs, mirror plane, shower door pivot, camera presets, hotspots, and walking boundaries to this room. If moving fixtures or modifying the room footprint, update those coordinates in `light.cpp`, `prep.py`, `dist/scene.js`, and `dist/app.js` as applicable. Test the overhead and doorway views and the shower door after a layout change.

## Regenerate the gallery

Use the preserved EXR masters to export the two ray-traced gallery images without rerunning Blender.

```sh
python clean.py masters/daylight.exr output/daylight.jpg
python clean.py masters/overhead.exr output/overhead.jpg
```

To recompute those EXRs from the current scene, use the original resolution and sample settings below. The last three arguments are the shot number, pixel width, and samples per pixel.

```sh
blender -b room.blend -t 2 --python-exit-code 1 -P render.py -- 0 1680 19
blender -b room.blend -t 2 --python-exit-code 1 -P aerial.py -- 9 1480 18
python clean.py output/shot0.exr output/daylight.jpg
python clean.py output/shot9.exr output/overhead.jpg
```

Use the baked scene and the checked-in browser shaders to regenerate the other stills. This step uses a headless EGL context. Install a working EGL driver such as Mesa on Linux.

```sh
python stills.py
python install-stills.py
```

The delivered files are kept as rendered. A fresh render can vary with Blender, graphics drivers, codec versions and changes to the shaders.

## Texture inputs and credits

Run `python textures.py` to recreate the processed JPEGs from the source images and the procedural runner pattern. Then rebuild the blend or use Blender's image tools to replace the packed copies. The shader also creates the visible fine linen weave.

- Arabescato 4D slab reference by [SapienStone](https://www.sapienstone.com/en/products/arabescato-4d). The source image is `inputs/marble.jpg` and is preserved as received in a WebP container. It represents the product, with vein placement subject to the actual slab.
- Oak, mineral surface and window imagery adapted from Poly Haven's [Oak Veneer 01](https://polyhaven.com/a/oak_veneer_01), [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02), and [Forest Slope](https://polyhaven.com/a/forest_slope) CC0 assets.
