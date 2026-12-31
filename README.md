# The Arabescato Bath

An interactive bathroom design study with a WebGL walkthrough, day and evening lighting, a cutaway plan, and a gallery of pre-rendered views.

## Install, build, and preview

Use Git to clone the repository and a modern browser to view it. The interactive model uses WebGL 2. The site shows still images if 3D is unavailable.

```sh
git clone https://github.com/calvin-ngwu/bathroom.git
cd bathroom
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open `http://127.0.0.1:8000/`. Python 3 is only needed for this local server example. Serve the site over HTTP so the browser can load the JavaScript modules and model data.

The Sites export keeps its HTML, CSS, JavaScript, and ready-to-serve assets together in `dist/`. Serve that directory as checked in. There are no dependencies to install, lockfiles, or build commands. Three.js r169 and the fflate 0.8.2 decompression fallback are vendored in `dist/`.

## Verification

The export has no automated test suite or test command. With Node.js 24, run these optional syntax checks from the repository root.

```sh
for file in dist/app.js dist/scene.js dist/three.js dist/inflate.js; do
  node --input-type=module --check < "$file" || exit 1
done
```

In the local preview, check that the 3D view loads, switch between daylight and evening, open Plan and toggle Top view, then open the photo gallery and select the Overhead still.

## Hosting elsewhere

Use `dist/` as the static document root and `index.html` as its index. Serve the JavaScript files with a JavaScript MIME type. The app can read `room.bin` as gzip bytes or after HTTP gzip decoding.

The site needs no server runtime, environment variables, database, or connected apps. `.openai/hosting.json` records the original Sites project ID and document root. Other static hosts can ignore it. If the site should stay private, configure access control on the new host. The static application has no sign-in flow. Photo sharing uses the browser's Web Share API when available and falls back to an image download.

## Regenerating the baked assets

The repository includes the compressed geometry (`dist/room.bin`), material palette (`dist/palette.json`), daylight and evening lightmaps (`dist/day.webp` and `dist/night.webp`), material and environment textures, JPEG renders, and WebP thumbnails. Keep these files when hosting or editing the site.

The original Blender scene, render and bake settings, original texture inputs, and geometry export and image-processing scripts were absent from the Sites source. Regenerating the exact assets would require those inputs and tools from the original render workflow. With that workflow, rebake the lightmaps, export the geometry and palette in the format read by `dist/scene.js`, then re-render and resize the gallery and fallback images. Keep filenames in sync with `dist/app.js` and `dist/index.html`. The checked-in assets are sufficient to run the exported site as-is.
