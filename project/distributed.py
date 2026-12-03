"""Small executable probes for storage and distributed processing lessons."""

from collections import Counter
from zlib import crc32


def map_reduce(keys, workers=4):
    # Independent mapper summaries reduce the amount of data sent across the shuffle.
    maps = [Counter(keys[index::workers]) for index in range(workers)]
    shuffled = [Counter() for _ in range(workers)]
    record_load = [0] * workers
    for summary in maps:
        for key, count in summary.items():
            partition = crc32(key.encode("utf-8")) % workers
            shuffled[partition][key] += count
            record_load[partition] += count
    reduced = Counter()
    for partition in shuffled:
        reduced.update(partition)
    return {"totals": dict(sorted(reduced.items())), "records_per_partition": record_load}


def cache_lookup(fetch, now, ttl):
    entries = {}

    def lookup(key):
        current = now()
        hit = entries.get(key)
        if hit is None or current >= hit[0]:
            value = fetch(key)
            entries[key] = (current + ttl, value)
            return value, False
        return hit[1], True

    return lookup


def cache_example():
    catalog = {"P1": 1250}
    clock = [0]
    cached = cache_lookup(catalog.__getitem__, lambda: clock[0], ttl=5)
    first = cached("P1")
    catalog["P1"] = 1500
    before_expiry = cached("P1")
    clock[0] = 5
    after_expiry = cached("P1")
    return {"first": first, "before_expiry": before_expiry, "after_expiry": after_expiry}


def apply_changes(snapshot, snapshot_offset, changes):
    """Apply ordered versions and deletes after an already-consistent snapshot."""
    result = {key: value.copy() for key, value in snapshot.items()}
    offset = snapshot_offset
    for change in changes:
        if change["offset"] <= offset:
            continue
        if change["offset"] != offset + 1:
            raise ValueError("unexpected log offset in this contiguous teaching log")
        if change["op"] == "delete":
            result.pop(change["id"], None)
        elif change["op"] == "upsert":
            result[change["id"]] = change["value"].copy()
        else:
            raise ValueError("unsupported CDC operation")
        offset = change["offset"]
    return result, offset
