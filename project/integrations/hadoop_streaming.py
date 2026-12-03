"""A Hadoop Streaming mapper/reducer that also runs through ordinary pipes."""

import sys
from itertools import groupby


def main():
    if sys.argv[1:] == ["map"]:
        for line in sys.stdin:
            if key := line.strip():
                print(f"{key}\t1")
    elif sys.argv[1:] == ["reduce"]:
        pairs = (line.rstrip("\n").split("\t", 1) for line in sys.stdin)
        for key, group in groupby(pairs, key=lambda pair: pair[0]):
            print(f"{key}\t{sum(int(value) for _, value in group)}")
    else:
        raise SystemExit("use map or reduce")


if __name__ == "__main__":
    main()
