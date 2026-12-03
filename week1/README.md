# Week 1 Data Engineering and the Development Environment

[Worked lesson](../docs/course/01-foundations.md#week-1-the-role-and-development-tools) · [Learning plan](../docs/learning-plan.md) · [Week 2](../week2/README.md)

**Learn.** Explain how a data engineer, data analyst, and data scientist contribute to a product. Trace generation, storage, ingestion, transformation, and serving. Choose a tool based on throughput, freshness, cost, failure recovery, and the team's operating capacity. Learn Git clone, branch, diff, stage, commit, merge, and conflict resolution. Practice Linux paths, files, permissions, environment variables, pipes, redirects, processes, logs, and exit codes. Learn how hostnames, DNS, IP addresses, ports, TCP, HTTP, and TLS fit together.

**Lab.**

1. Use PowerShell for Windows setup and a Linux shell for the Linux exercises. On Windows, use WSL if available. Record the shell, Git, and Python versions and create a Python virtual environment.
2. Create a three-row `events.csv` fixture with columns `event_id` and `event_type`. Use a shell pipeline to count rows and filter for one event type. Redirect output, inspect an exit status, and run a harmless foreground process that you can identify and stop.
3. From a directory containing only the fixture, run `python -m http.server --bind 127.0.0.1 8000`. In another shell, request `http://127.0.0.1:8000/events.csv` with `curl -i` or `curl.exe -i` on Windows. Record the HTTP status, then request a missing file and repeat the original request after stopping the server. Explain how a connection failure differs from an HTTP error response.
4. Use a practice branch to commit the exercise notes and inspect the diff. Draw the retail data flow and identify who owns a bad source record, a broken job, and a misleading chart.

**Save.** Add `week1/setup.md` with reproducible setup commands and `week1/lifecycle.md` with the source-to-consumer diagram, role responsibilities, and tool-selection constraints.

**Check.**

- [ ] A new shell can reproduce the fixture request and row count from your notes.
- [ ] You can explain the failure at the network or application layer using the observed output.
- [ ] Your diagram traces one order from creation to a sales metric and identifies who owns each handoff.

**Read.** [Pro Git](https://git-scm.com/book/en/v2) · [WSL documentation](https://learn.microsoft.com/windows/wsl/)
