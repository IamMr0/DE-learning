# Data Engineering Studio

Studio is the read-only Next.js app for the [ten-week course](../docs/learning-plan.md) and its full library of 32 labs. The index lists the ten project pairs, their production exercises and the supporting labs used in each study week. The number in a route or filename is the lab ID. Each Python lab publishes a small JSON outcome. Studio presents its summary and evidence table at `/weeks/N` and serves the same outcome as JSON at `/api/weeks/N`.

## Run locally

Use Node.js 24 and a Python environment that can run the selected lab. From the repository root, publish an outcome and start Studio.

```sh
python -m project.weeks --week 1 --output .lab/studio
cd studio
npm ci
npm run dev
```

Open `http://127.0.0.1:3000/` and choose Week 1. Publish another outcome or rerun Week 1 while Studio is running, then reload the page. To run the production build locally, run `npm run build` and then `npm start` from `studio/`.

## Artifact and HTTP contract

Use the unpadded week number in URLs, from `1` through `32`. Filenames use two digits, such as `week-01.json`. Each UTF-8 JSON file contains its matching integer `week`, nonblank strings `title` and `summary`, a nonempty list of nonblank string `columns`, and a list of `rows` whose widths match the columns. Each cell is a string or a finite number. Publish exact identifiers as strings when they can exceed JavaScript's safe integer range. Keep each artifact at or below 256 KiB. Use the publisher so the file appears through an atomic replacement. A published outcome can have an empty list of rows.

| Condition | Week page | JSON API |
| --- | --- | --- |
| Valid published outcome | `200`, summary and table or empty table message | `200`, validated outcome fields |
| Valid week awaiting publication | `200`, publishing instructions | `404`, `unpublished_week` |
| Invalid week segment | `404`, link to the index | `400`, `invalid_week` |
| Invalid artifact | `500`, unavailable message | `500`, `invalid_artifact` |
| Storage read error | `500`, unavailable message | `500`, `data_unavailable` |

Week routes read the artifact on every request and send uncached responses. `GET /api/health` returns `200` and `{ "status": "ok" }` as a process liveness check. It stays healthy when a lab is unpublished or an artifact is invalid.

## Production container

The reference deployment uses a single container and a host directory with published outcomes. The image uses the dependency lockfile and a pinned Node base image, builds standalone Next.js output, and runs as an unprivileged user. Build from the repository root and bind the port to loopback. Use the same dedicated artifacts directory for publishing and mounting.

```sh
docker build -t de-learning-studio:local studio
docker run --rm --name de-learning-studio --read-only --tmpfs /tmp \
  -p 127.0.0.1:3000:3000 \
  --mount "type=bind,source=$(pwd)/.lab/studio,target=/data,readonly" \
  de-learning-studio:local
```

In PowerShell run the same build command and use this run command.

```powershell
$artifactDir = (Resolve-Path .lab/studio).Path
docker run --rm --name de-learning-studio --read-only --tmpfs /tmp -p 127.0.0.1:3000:3000 --mount "type=bind,source=$artifactDir,target=/data,readonly" de-learning-studio:local
```

| Setting | Local scripts | Container |
| --- | --- | --- |
| `STUDIO_DATA_DIR` | Defaults to `../.lab/studio` from `studio/` | Defaults to `/data`. Mount this path read-only. |
| HTTP listener | `127.0.0.1:3000` | `0.0.0.0:3000` inside the container. Publish the port to host loopback. |

Set `STUDIO_DATA_DIR` to an absolute path for deployments. Give the Studio process permission to traverse the directory and read the outcome files. The directory can be missing during local setup and will be treated as empty. Docker's bind mount requires the host directory to exist before startup.

### Security boundary

Use the reference profile on a trusted machine with synthetic outcomes. Anyone with access to the HTTP listener can read every published result. The Python publisher and backup operator own the directory and are the only writers. Keep raw records, private evidence, and credentials outside it. The application builds filenames from validated integers, reads only bounded regular files, rejects artifact symlinks, and returns only the outcome fields. Linux also opens files with no-follow and nonblocking flags. The configured root, its parent directories, and the publisher remain inside the trusted filesystem boundary.

### Operations and recovery

Check `/api/health` for liveness and `/api/weeks/1` or another known published week for data availability. Use `docker logs de-learning-studio` for startup and rendering errors. If published data appears missing, check that the mount targets the producer's output directory and the file is readable. For an invalid artifact, republish the week or restore a valid copy, then check the API and week page. Logging and backups should stay local to the lab environment.

For a consistent backup, wait for publishers to finish and copy the published `week-NN.json` files into a dated snapshot outside the live directory. Save the Git revision and any fixture inputs needed to reproduce the outcomes. To restore, copy the selected snapshot to a fresh dedicated directory, recreate the container with that directory mounted read-only, and verify a known week and a deliberately unpublished week via the API. Keep the previous directory until verification passes. The pinned image inputs and dependency lockfile let you rebuild Studio independently of the artifacts.

## Verification

To reproduce the catalog check used in CI, start in the repository root and publish all 32 labs. With Studio dependencies installed, run these PowerShell commands. The test starts a loopback production server and checks every API response, page heading, column, and data row against the corresponding Python publication.

```powershell
python -m project.weeks --all
cd studio
$env:STUDIO_TEST_CATALOG_DIR = (Resolve-Path ../.lab/studio).Path
npm run build
npm run test:production
```

From `studio/`, run `npm test` for validation and file-boundary checks. Run `npm run build` followed by `npm run test:production` for HTTP checks against the built standalone server. The HTTP test uses an isolated temporary directory and covers publication, replacement, missing outcomes, invalid routes, invalid artifacts, safe rendering, and liveness. For a check with a real published outcome, start the container as shown above and request `/api/weeks/1` and `/weeks/1` after publishing Week 1 with Python.
