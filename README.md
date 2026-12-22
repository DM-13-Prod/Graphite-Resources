# Graphite Resources

Public funding totals and the WebP banner generator for **Graphite** by Allotrope.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="output/d46f49af0ea9fb56-still.webp">
  <img src="output/d46f49af0ea9fb56-loop.webp" width="100%" alt="Graphite funding progress: Core, Android and iPad">
</picture>

[Funding data (JSON)](https://raw.githubusercontent.com/DM-13-Prod/Graphite-Resources/main/data/funding.json) · [Support Allotrope](https://app.lava.top/allotrope?tabId=about)

## Public data

[data/funding.json](data/funding.json) lists `#Core`, `#Android` and `#iPad` in order. Each track has a `tag`, an amount `raised` and a `goal` in USD. A bar stops at 100% while the amount shows the full total. Each track must reach its own goal to unlock Graphene & Carbyne.

Both Graphite READMEs follow the [animation](output/current/loop.webp) and [reduced-motion still](output/current/still.webp) on `main`. The generator publishes these paths and the JSON in the same commit.

For a reproducible pair, read `banner.loop` and `banner.still` at the same Git revision as the JSON. Their shared filename prefix is the first 16 hex digits of `banner.sha256`, computed over the loop bytes followed by the still bytes.

## Local development

Use Python 3.10+ (standard library) and Node.js 22+ from the repository root:

```sh
npm ci --prefix generator
python generator/generate_funding.py
python -m unittest discover -s generator
```

The [generator](generator/) uses Sharp to encode 40 lossless 1120 × 336 frames, 125 ms each, and a still of frame zero.

Code: [AGPL-3.0-only](LICENSE). Outlined lettering: [Caveat](generator/assets/CAVEAT-LICENSE.txt) and [DM Sans](generator/assets/DM-SANS-LICENSE.txt), SIL Open Font License 1.1.
