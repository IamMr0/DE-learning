import { constants } from 'node:fs';
import { lstat, open, realpath } from 'node:fs/promises';
import { join, resolve } from 'node:path';

export const LAST_WEEK = 32;
export const MAX_ARTIFACT_BYTES = 256 * 1024;

function isWeek(week) {
  return Number.isInteger(week) && week >= 1 && week <= LAST_WEEK;
}

export function parseWeek(segment) {
  const week = Number(segment);
  return isWeek(week) && String(week) === segment ? week : null;
}

function validateOutcome(value, week) {
  if (
    !value ||
    value.week !== week ||
    typeof value.title !== 'string' ||
    value.title.trim().length === 0 ||
    typeof value.summary !== 'string' ||
    value.summary.trim().length === 0 ||
    !Array.isArray(value.columns) ||
    value.columns.length === 0 ||
    !value.columns.every((column) => typeof column === 'string' && column.trim().length > 0) ||
    !Array.isArray(value.rows) ||
    !value.rows.every((row) => (
      Array.isArray(row) && row.length === value.columns.length &&
      row.every((cell) => typeof cell === 'string' || Number.isFinite(cell))
    ))
  ) {
    return null;
  }

  const { title, summary, columns, rows } = value;
  return { week, title, summary, columns, rows };
}

async function readArtifact(path) {
  const entry = await lstat(path);
  if (!entry.isFile() || entry.size > MAX_ARTIFACT_BYTES) return null;

  // The lstat check also covers hosts that lack O_NOFOLLOW. On Linux these
  // flags protect against a symlink or FIFO replacing the checked pathname.
  const flags = constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0);
  const file = await open(path, flags);
  try {
    const stat = await file.stat();
    if (!stat.isFile() || stat.size > MAX_ARTIFACT_BYTES) return null;

    // Enforce the limit on bytes actually read, even if the file grows.
    const buffer = Buffer.alloc(MAX_ARTIFACT_BYTES + 1);
    let length = 0;
    while (length < buffer.length) {
      const { bytesRead } = await file.read(buffer, length, buffer.length - length, length);
      if (bytesRead === 0) {
        return new TextDecoder('utf-8', { fatal: true }).decode(buffer.subarray(0, length));
      }
      length += bytesRead;
    }
    return null;
  } finally {
    await file.close();
  }
}

export async function readWeek(week, directory = process.env.STUDIO_DATA_DIR || '../.lab/studio') {
  if (!isWeek(week)) return { status: 'invalid-week' };

  try {
    // Outcomes are mounted at runtime and must stay out of the build output.
    const absoluteDirectory = resolve(/* turbopackIgnore: true */ directory);
    const root = await realpath(/* turbopackIgnore: true */ absoluteDirectory);
    if (!(await lstat(root)).isDirectory()) return { status: 'unavailable' };
    const name = `week-${String(week).padStart(2, '0')}.json`;
    const content = await readArtifact(join(root, name));
    const outcome = content === null ? null : validateOutcome(JSON.parse(content), week);
    return outcome ? { status: 'ready', outcome } : { status: 'invalid-artifact' };
  } catch (error) {
    if (error.code === 'ENOENT') return { status: 'unpublished' };
    if (error instanceof SyntaxError || error.code === 'ERR_ENCODING_INVALID_ENCODED_DATA' || error.code === 'ELOOP') {
      return { status: 'invalid-artifact' };
    }
    return { status: 'unavailable' };
  }
}
