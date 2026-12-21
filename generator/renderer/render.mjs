import {writeFile} from 'node:fs/promises';
import {readFileSync} from 'node:fs';
import sharp from 'sharp';
import {render} from './webp.mjs';

const config = JSON.parse(readFileSync(0, 'utf8'));
const animation = await render(config);
const info = await sharp(animation, {animated:true}).metadata();
if (info.width !== 1120 || info.pageHeight !== 336 || info.pages !== 40 ||
    info.loop !== 0 || info.delay.some(ms => ms !== 125)) {
  throw Error('Expected 40 distinct frames at 8 FPS. Increase jitter if the encoder combined identical frames.');
}
const still = await render(config, false);
const rgba = image => sharp(image, {page: 0}).ensureAlpha().raw().toBuffer();
const first = await rgba(animation);
if (!first.equals(await rgba(still))) throw Error('Poster differs from frame zero');
await writeFile(process.argv[2], animation);
await writeFile(process.argv[3], still);
