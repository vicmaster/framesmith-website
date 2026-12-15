// Fails when a canvas is no longer the version recorded in docs/approvals.json.

import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const approvals = JSON.parse(readFileSync(new URL('../docs/approvals.json', import.meta.url), 'utf8'));

const stale = approvals.filter(({ canvasId, versionHash }) => {
  const { status } = spawnSync('npx', ['framesmith', 'verify', canvasId, '--hash', versionHash], { stdio: 'inherit' });
  return status !== 0;
});

if (stale.length) {
  console.error(`\nNot approved as they are now: ${stale.map(({ canvas }) => canvas).join(', ')}`);
  process.exit(1);
}
