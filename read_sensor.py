#!/usr/bin/env python3
"""Read a UART-controlled underwater ultrasonic sensor on a Raspberry Pi 4.

Protocol assumed (DFRobot SEN0599 style): 115200 8N1, send 0x55,
receive 4 bytes: 0xFF, distance high, distance low, checksum. Units: mm.
"""
import time

import serial  # sudo apt install python3-serial


def read_distance_mm(port):
    port.reset_input_buffer()
    port.write(b"\x55")  # trigger one measurement
    data = port.read(4)

    if len(data) != 4:
        return None, f"no reply (got {len(data)} bytes: {data.hex()})"
    if data[0] != 0xFF:
        return None, f"bad header: {data.hex()}"
    if (data[0] + data[1] + data[2]) & 0xFF != data[3]:
        return None, f"bad checksum: {data.hex()}"

    return (data[1] << 8) | data[2], None


def main():
    with serial.Serial("/dev/serial0", 115200, timeout=0.2) as port:
        while True:
            distance, error = read_distance_mm(port)
            if error:
                print(error)
            else:
                print(f"Distance: {distance} mm ({distance / 10:.1f} cm)")
            time.sleep(0.2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")


