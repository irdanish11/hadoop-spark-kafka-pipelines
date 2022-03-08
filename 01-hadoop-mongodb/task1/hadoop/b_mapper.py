#!/usr/bin/python
import sys

stations = {
    188: 'AURN Bristol Centre',
    203: 'Brislington Depot',
    206: 'Rupert Street',
    209: 'IKEA M32',
    213: 'Old Market',
    215: 'Parson Street School',
    228: 'Temple Meads Station',
    270: 'Wells Road',
    271: 'Trailer Portway P&R',
    375: 'Newfoundland Road Police Station',
    395: "Shiner's Garage",
    452: 'AURN St Pauls',
    447: 'Bath Road',
    459: 'Cheltenham Road \ Station Road',
    463: 'Fishponds Road',
    481: 'CREATE Centre Roof',
    500: 'Temple Way',
    501: 'Colston Avenue'
}

i = 0
for line in sys.stdin:
    if i == 0:
        print "%s%s%s" % (str(1), '\t', line)
    else:
        split = line.split(";")
        if split[4] == "" or split[4] == " ":
            print "%s%s%s" % (str(3), '\t', line)
        else:
            try:
                if stations[int(float(split[4]))] != split[17]:
                    print "%s%s%s" % (str(3), '\t', line)
                else:
                    print "%s%s%s" % (str(2), '\t', line)
            except KeyError:
                print "%s%s%s" % (str(3), '\t', line)
    i += 1
