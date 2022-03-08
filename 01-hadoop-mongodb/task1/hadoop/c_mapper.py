#!/usr/bin/python
import sys

i = 0
for line in sys.stdin:
    if i == 0:
        print "%s%s%s" % (str(1), '\t', line)
    else:
        split = line.split(";")
        filled_line = ';'.join(['NaN' if s=='' else s for s in split])
        print "%s%s%s" % (str(2), '\t', filled_line)
    i += 1
