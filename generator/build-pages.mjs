import {copyFileSync, mkdirSync} from 'node:fs';

mkdirSync('public/data',{recursive:true});
for (const name of ['funding','news','founders']) {
  copyFileSync(`data/${name}.json`, `public/data/${name}.json`);
}
