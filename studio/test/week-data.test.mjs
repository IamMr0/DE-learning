import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { MAX_ARTIFACT_BYTES, parseWeek, readWeek } from '../lib/week-data.mjs';

const sample = {
  week: 1, title: 'Ingestion', summary: 'Synthetic fixture', columns: ['Record', 'Amount'],
  rows: [['Order 1', 12.25]],
};

async function dataDirectory(t) {
  const path = await mkdtemp(join(tmpdir(), 'studio-data-'));
  t.after(() => rm(path, { recursive: true, force: true }));
  return path;
}

test('accepts only the canonical week numbers in a route segment', () => {
  for (let week = 1; week <= 32; week++) assert.equal(parseWeek(String(week)), week);
  for (const invalid of ['', '0', '33', '01', '1.0', '+1', ' 1', '1\n', '1e0', '../1', 'NaN']) {
    assert.equal(parseWeek(invalid), null, invalid);
  }
});

test('reads a published week and returns only the outcome fields', async (t) => {
  const directory = await dataDirectory(t);
  const file = join(directory, 'week-01.json');
  await writeFile(file, JSON.stringify({ ...sample, internal: 'hidden' }));
  assert.deepEqual(await readWeek(1, directory), { status: 'ready', outcome: sample });
  await writeFile(file, JSON.stringify({ ...sample, rows: [] }));
  assert.deepEqual((await readWeek(1, directory)).outcome.rows, []);
  assert.deepEqual(await readWeek(32, directory), { status: 'unpublished' });
  assert.deepEqual(await readWeek(1, join(directory, 'missing')), { status: 'unpublished' });
  assert.deepEqual(await readWeek(1, file), { status: 'unavailable' });
  assert.deepEqual(await readWeek('../1', directory), { status: 'invalid-week' });
});

test('rejects malformed content, invalid schema, and artifacts above the limit', async (t) => {
  const directory = await dataDirectory(t);
  const path = join(directory, 'week-01.json');
  const json = JSON.stringify(sample);
  const invalid = [
    '{', 'null', Buffer.from([0xff]),
    JSON.stringify({ ...sample, week: 2 }),
    JSON.stringify({ ...sample, title: ' ' }),
    JSON.stringify({ ...sample, summary: 42 }),
    JSON.stringify({ ...sample, columns: [], rows: [] }),
    JSON.stringify({ ...sample, columns: ['Record', ' '] }),
    JSON.stringify({ ...sample, rows: [['short']] }),
    JSON.stringify({ ...sample, rows: [['bad', null]] }),
    JSON.stringify({ ...sample, rows: [['bad', {}]] }),
    json.replace('12.25', '1e400'),
    json.padEnd(MAX_ARTIFACT_BYTES + 1),
  ];
  for (const content of invalid) {
    await writeFile(path, content);
    assert.deepEqual(await readWeek(1, directory), { status: 'invalid-artifact' });
  }
  await writeFile(path, json.padEnd(MAX_ARTIFACT_BYTES));
  assert.deepEqual(await readWeek(1, directory), { status: 'ready', outcome: sample });
});

test('rejects an artifact directory', async (t) => {
  const directory = await dataDirectory(t);
  await mkdir(join(directory, 'week-02.json'));
  assert.deepEqual(await readWeek(2, directory), { status: 'invalid-artifact' });
});

test('does not follow artifact symlinks', async (t) => {
  const root = await dataDirectory(t);
  const directory = join(root, 'published');
  await mkdir(directory);
  const outside = join(root, 'outside.json');
  await writeFile(outside, JSON.stringify(sample));
  try {
    await symlink(outside, join(directory, 'week-01.json'), 'file');
  } catch (error) {
    if (process.platform !== 'win32' || error.code !== 'EPERM') throw error;
    return t.skip('Creating symlinks on this Windows host requires extra privileges');
  }
  assert.deepEqual(await readWeek(1, directory), { status: 'invalid-artifact' });
});
