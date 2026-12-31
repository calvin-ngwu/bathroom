"""Copy regenerated stills and thumbnails into the static viewer."""
from pathlib import Path
from shutil import copyfile

from PIL import Image, ImageOps

root = Path(__file__).resolve().parent
source = root / 'output'
dist = root.parent / 'dist'

for name in ('room', 'vanity', 'bath', 'shower', 'plan', 'entry', 'toilet', 'dusk'):
    with Image.open(source / f'f{name}.jpg') as frame:
        frame.save(dist / f'{name}.jpg', quality=92, optimize=True)
        if name in ('room', 'vanity', 'bath', 'shower', 'plan'):
            thumbnail = ImageOps.fit(frame, (320, 230))
            thumbnail.save(dist / f'{name}-small.webp', quality=88)

copyfile(source / 'daylight.jpg', dist / 'overview.jpg')
copyfile(source / 'overhead.jpg', dist / 'overhead.jpg')
