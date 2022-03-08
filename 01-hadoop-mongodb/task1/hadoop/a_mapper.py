#!/usr/bin/python
import sys

i = 0
for line in sys.stdin:
    if i == 0:
        print "%s%s%s" % (str(1), '\t', line)
    else:
        split = line.split(";")
        if split[0] > "2010-01-01T00:00:00+00:00":
            print "%s%s%s" % (str(2), '\t', line)
        else:
            print "%s%s%s" % (str(3), '\t', line)
    i += 1
