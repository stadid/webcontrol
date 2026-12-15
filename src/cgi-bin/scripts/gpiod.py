#! /usr/bin/env python

# dummy script for GPIO emulation

import sys

try:
    port_number = sys.argv[1]


    templ = "~A11101"

    if int(port_number) == int(0):
        print(templ)

except:
    pass