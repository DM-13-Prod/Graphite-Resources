import { readFileSync } from 'node:fs';
import { setTimeout as wait } from 'node:timers/promises';
import { isDeepStrictEqual } from 'node:util';

const pages = 'https://graphite-resources-dgk.pages.dev';
const origin = 'app://obsidian.md';

async function verify(name) {
  const path = `data/${name}.json`;
  const expected = JSON.parse(readFileSync(path, 'utf8'));
  // Pages deploys asynchronously. Check the same public URLs used by Graphite.
  for (let attempt = 1; attempt <= 6; attempt++) {
    try {
      const response = await fetch(`${pages}/${path}`, {
        headers: { Origin: origin }, cache: 'no-cache', credentials: 'omit',
        redirect: 'error', signal: AbortSignal.timeout(15000),
      });
      if (response.status !== 200) throw Error(`HTTP ${response.status}`);
      const cors = response.headers.get('access-control-allow-origin');
      if (cors !== '*' && cors !== origin) throw Error(`CORS: ${cors ?? 'missing'}`);
      const actual = await response.json();
      if (!isDeepStrictEqual(actual, expected)) {
        throw Error(`content mismatch: Pages revision ${actual?.revision}, expected ${expected.revision}`);
      }
      console.log(`${path}: HTTP 200, CORS ${cors}, revision ${actual.revision} matches main`);
      return;
    } catch (error) {
      console.warn(`${path} (${attempt}/6): ${error.cause?.message ?? error.message}`);
      if (attempt === 6) throw error;
      await wait(10000);
    }
  }
}

await Promise.all(['funding', 'news', 'founders'].map(verify));
