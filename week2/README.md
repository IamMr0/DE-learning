# Week 2 Python and Data Structures

[Worked lesson](../docs/course/01-foundations.md#week-2-python-collections-and-tabular-data) · [Learning plan](../docs/learning-plan.md) · [Week 1](../week1/README.md) · [Week 3](../week3/README.md)

**Learn.** Practice types, functions, modules, collections, exceptions, context managers, iterators, generators, type hints, logging, virtual environments, and dependency management. Read and write CSV and JSON Lines. Parse UTC timestamps and use `Decimal` for money. Profile tabular data with pandas by inspecting types and nulls, filtering, grouping, and joining. Compare lists, tuples, dictionaries, sets, stacks, queues, and trees at the level needed to choose a structure. Explain search, sorting, hashing, time and space complexity, and the memory cost of holding each distinct key. Compare Python, Java, Scala, and Go by ecosystem, interoperability, and runtime characteristics.

**Lab.**

1. Create a command-line parser for a seeded click-event fixture. Yield validated records from a file, write malformed records with reasons to a reject file, and produce deterministic counts by event type.
2. Deduplicate by event ID with a set. Compare the cost and measured behavior of set membership and a list scan at two input sizes. Explain the memory limit of keeping all IDs.
3. Add tests for a missing key, invalid timestamp, duplicate event, empty file, and valid record. Log counts without logging full rejected payloads.
4. Load the accepted events into pandas, inspect types and null counts, join to a small product lookup, and reproduce the parser's counts by event type. Record how the join handles a missing lookup.

**Save.** Add `week2/parse_events.py`, tests, small fixtures, and `week2/notes.md` with the comparison and run commands.

**Check.**

- [ ] The same fixture yields identical counts on two runs, and raw count equals accepted unique, rejected, and duplicate counts combined.
- [ ] A malformed record goes to the reject file while valid records continue processing.
- [ ] Unit tests pass and you can explain how the deduplication structure scales.
- [ ] The pandas summary matches the parser and accounts for unmatched lookup rows.

**Read.** [Python tutorial](https://docs.python.org/3/tutorial/) · [pandas tutorials](https://pandas.pydata.org/docs/getting_started/intro_tutorials/) · [Python for Data Analysis roadmap](https://roadmap.sh/python-data-analysis)
