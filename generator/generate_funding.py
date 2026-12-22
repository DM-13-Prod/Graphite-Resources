"""Publish the funding totals, WebP pair and matching README references together."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TRACKS = {'#Core': 'CORE_AMOUNT', '#Android': 'ANDROID_AMOUNT', '#iPad': 'IPAD_AMOUNT'}
IMAGE = re.compile(r'output/[0-9a-f]{16}-(loop|still)\.webp')


def encode(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def apply_totals(config, amounts):
    if set(config) - {'fps', 'tracks', 'speed', 'jitter'}:
        raise ValueError('Unexpected configuration field')
    if [track['tag'] for track in config['tracks']] != list(TRACKS):
        raise ValueError('Expected #Core, #Android and #iPad in order')
    for track in config['tracks']:
        if set(track) != {'tag', 'raised', 'goal'}:
            raise ValueError('Only tag, raised and goal belong in a funding track')
        key = TRACKS[track['tag']]
        value = amounts.get(key, '').strip()
        if value:
            if not re.fullmatch(r'[0-9]{1,7}(?:\.[0-9]{1,2})?', value):
                raise ValueError(f'{key}: enter a non-negative USD total with up to two decimals')
            track['raised'] = float(value) if '.' in value else int(value)


def generate(root=ROOT, amounts=None):
    source = root / 'config.json'
    config = json.loads(source.read_bytes())
    apply_totals(config, os.environ if amounts is None else amounts)
    raw = encode(config)
    # The renderer validates the complete configuration and animation before publication.
    with tempfile.TemporaryDirectory() as temp:
        files = {key: Path(temp) / f'{key}.webp' for key in ('loop', 'still')}
        subprocess.run(['node', HERE / 'renderer/render.mjs', *files.values()], input=raw, check=True)
        images = {key: path.read_bytes() for key, path in files.items()}

    digest = hashlib.sha256(images['loop'] + images['still']).hexdigest()
    paths = {key: f'output/{digest[:16]}-{key}.webp' for key in images}
    # Clients compare revisions, not amounts: corrections can lower a total.
    # Re-rendering the same figures (including in CI) must be idempotent.
    snapshot = root / 'data/funding.json'
    previous = json.loads(snapshot.read_bytes()) if snapshot.exists() else {}
    revision = previous.get('revision', 0)
    if type(revision) is not int or revision < 0:
        raise ValueError('Invalid previous funding revision')
    if not revision or previous.get('tracks') != config['tracks']:
        revision += 1
    feed = {'schemaVersion': 1, 'revision': revision, 'currency': 'USD', **config,
            'banner': {**paths, 'sha256': digest}}
    readme = root / 'README.md'
    text = readme.read_text(encoding='utf-8')
    if sorted(IMAGE.findall(text)) != ['loop', 'still']:
        raise ValueError('Expected one funding loop and one still in README.md')
    text = IMAGE.sub(lambda match: paths[match[1]], text)

    current = root / 'output/current'
    current.mkdir(parents=True, exist_ok=True)
    (root / 'data').mkdir(exist_ok=True)
    for key, path in paths.items():
        (root / path).write_bytes(images[key])
        # Git stores the same blob for both paths. Consumers can follow main
        # without needing a commit in their own repository for every update.
        (current / f'{key}.webp').write_bytes(images[key])
    source.write_bytes(raw)
    readme.write_text(text, encoding='utf-8', newline='\n')
    snapshot.write_bytes(encode(feed))
    for old in (root / 'output').glob('*.webp'):
        name = old.relative_to(root).as_posix()
        if IMAGE.fullmatch(name) and name not in paths.values():
            old.unlink()
    print(f'Funding: {digest[:16]} / 40 frames / 8 FPS / static fallback')


if __name__ == '__main__':
    generate()
