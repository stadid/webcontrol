#! /usr/bin/env python

try:
    import serial
    import sys

    try:
        port_number = sys.argv[1]

        port = '/dev/ttyACM' + port_number

        try:
            ser = serial.Serial(port, timeout=2)
              
            ser.write(b'~A')
            recv = ser.read(7)
            if recv:
                print(recv.decode("utf-8"))

            ser.close
        except:
            pass
    except:
        pass
except:
    pass