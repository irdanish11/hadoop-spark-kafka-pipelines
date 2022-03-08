#!/usr/bin/python
from itertools import groupby
from operator import itemgetter
import sys


def read(file):
    for line in file:
        yield line.rstrip().split('\t', 1)


def main():
    data = read(sys.stdin)
    for key, group in groupby(data, itemgetter(0)):
        try:
            for k, v in group:
                if k != "3":
                    print "%s" % (v)
        except ValueError:
            pass


main()