import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { access, mkdtemp, readFile, rename, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { test } from 'node:test';
import { setTimeout as wait } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';
import { LAST_WEEK } from '../lib/week-data.mjs';

const serverFile = fileURLToPath(new URL('../.next/standalone/server.js', import.meta.url));

async function availablePort() {
  const server = createServer().listen(0, '127.0.0.1');
  await once(server, 'listening');
  const { port } = server.address();
  await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  return port;
}

async function startStudio(t, directory) {
  await access(serverFile);
  const port = await availablePort();
  const base = `http://127.0.0.1:${port}`;
  const child = spawn(process.execPath, [serverFile], {
    env: {
      ...process.env, HOSTNAME: '127.0.0.1', PORT: String(port), STUDIO_DATA_DIR: directory,
      NEXT_TELEMETRY_DISABLED: '1',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  const exited = once(child, 'close');
  t.after(async () => {
    child.kill();
    await exited;
  });

  let output = '';
  child.stdout.on('data', (data) => { output += data; });
  child.stderr.on('data', (data) => { output += data; });
  for (let attempt = 0; attempt < 100 && child.exitCode === null; attempt++) {
    const response = await fetch(`${base}/api/health`, { signal: AbortSignal.timeout(500) }).catch(() => null);
    if (response?.ok) {
      assert.deepEqual(await response.json(), { status: 'ok' });
      return base;
    }
    await wait(50);
  }
  throw new Error(`Studio did not start.\n${output}`);
}

test('the production server handles publication, replacement and invalid outcomes', async (t) => {
  const directory = await mkdtemp(join(tmpdir(), 'studio-production-'));
  try {
    const base = await startStudio(t, directory);
    const request = (path, options) => fetch(`${base}${path}`, options);
    const file = join(directory, 'week-01.json');
    const temporary = join(directory, '.week-01.tmp');
    const outcome = {
      week: 1, title: 'Pipeline reconciliation', summary: 'Synthetic order evidence',
      columns: ['Check', 'Count'], rows: [['<script>fixture</script>', 4]],
    };

    const home = await request('/');
    assert.equal(home.status, 200);
    const index = await home.text();
    assert.match(index, /Ten-week data engineering course/);
    const schedule = index.match(/<ol\b[^>]*>([\s\S]*?)<\/ol>/)[1];
    const destinations = Array.from(schedule.matchAll(/<h2><a href="\/weeks\/(\d+)"/g), ([, id]) => Number(id));
    assert.deepEqual(destinations, [1, 3, 6, 8, 13, 15, 16, 23, 25, 32]);
    const allLabs = Array.from(schedule.matchAll(/href="\/weeks\/(\d+)"/g), ([, id]) => Number(id));
    assert.deepEqual(allLabs.sort((a, b) => a - b),
      Array.from({ length: LAST_WEEK }, (_, i) => i + 1));

    const unpublished = await request('/weeks/1');
    assert.equal(unpublished.status, 200);
    assert.match(await unpublished.text(), /No outcome has been published/);
    const missing = await request('/api/weeks/1');
    assert.equal(missing.status, 404);
    assert.deepEqual(await missing.json(), { error: 'unpublished_week' });

    for (const week of ['01', '33', '1.0', '1%0A', '%2e%2e%2f1']) {
      const invalid = await request(`/api/weeks/${week}`);
      assert.equal(invalid.status, 400, week);
      assert.deepEqual(await invalid.json(), { error: 'invalid_week' });
      const invalidPage = await request(`/weeks/${week}`);
      assert.equal(invalidPage.status, 404, week);
      await invalidPage.text();
    }
    const mutation = await request('/api/weeks/1', { method: 'POST' });
    assert.equal(mutation.status, 405);

    await writeFile(temporary, JSON.stringify(outcome));
    await rename(temporary, file);
    const published = await request('/api/weeks/1');
    assert.equal(published.status, 200);
    assert.equal(published.headers.get('cache-control'), 'no-store');
    assert.equal(published.headers.get('x-content-type-options'), 'nosniff');
    assert.deepEqual(await published.json(), outcome);
    const page = await request('/weeks/1');
    assert.equal(page.status, 200);
    assert.match(page.headers.get('cache-control'), /no-store/);
    const html = await page.text();
    assert.match(html, /<caption>Published outcome/);
    assert.match(html, /<th scope="col">Check<\/th>/);
    assert.match(html, /<td>&lt;script&gt;fixture&lt;\/script&gt;<\/td>/);

    await writeFile(temporary, JSON.stringify({ ...outcome, title: 'Republished', rows: [] }));
    await rename(temporary, file);
    assert.equal((await (await request('/api/weeks/1')).json()).title, 'Republished');
    assert.match(await (await request('/weeks/1')).text(), /No data rows were published/);

    await writeFile(temporary, '{bad json');
    await rename(temporary, file);
    const corrupt = await request('/api/weeks/1');
    assert.equal(corrupt.status, 500);
    assert.deepEqual(await corrupt.json(), { error: 'invalid_artifact' });
    const erroredPage = await request('/weeks/1');
    assert.equal(erroredPage.status, 500);
    assert.doesNotMatch(await erroredPage.text(), /bad json|could not be loaded/);
    const health = await request('/api/health');
    assert.equal(health.status, 200);
    assert.deepEqual(await health.json(), { status: 'ok' });

    await rm(file);
    const removed = await request('/api/weeks/1');
    assert.equal(removed.status, 404);
    await removed.json();
  } finally {
    await rm(directory, { recursive: true, force: true });
  }
});

// Catalog checks use the actual Python publications from the same checkout.
const catalog = process.env.STUDIO_TEST_CATALOG_DIR;
test('each published week matches its API and rendered outcome table', { skip: !catalog }, async (t) => {
  const directory = resolve(catalog);
  const base = await startStudio(t, directory);
  const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' };
  const escapeCell = (value) => String(value).replace(/[&<>"']/g, (ch) => entities[ch]);

  for (let week = 1; week <= LAST_WEEK; week++) {
    await t.test(`Week ${week}`, async () => {
      const filename = `week-${String(week).padStart(2, '0')}.json`;
      const expected = JSON.parse(await readFile(join(directory, filename), 'utf8'));
      assert.equal(expected.week, week);
      const api = await fetch(`${base}/api/weeks/${week}`);
      assert.equal(api.status, 200);
      assert.deepEqual(await api.json(), expected);

      const page = await fetch(`${base}/weeks/${week}`);
      assert.equal(page.status, 200);
      const html = await page.text();
      assert.ok(html.includes(`<h1>${escapeCell(expected.title)}</h1>`), 'week heading');
      if (!expected.rows.length) {
        assert.match(html, /No data rows were published/);
        return;
      }
      const table = html.match(/<table\b[^>]*>([\s\S]*?)<\/table>/)?.[1];
      assert.ok(table, 'published table');
      const actual = Array.from(table.matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/g), ([, row]) =>
        Array.from(row.matchAll(/<(th|td)\b[^>]*>([\s\S]*?)<\/\1>/g), ([, , cell]) => cell)
      );
      assert.deepEqual(actual, [expected.columns, ...expected.rows].map((row) => row.map(escapeCell)));
    });
  }
});
