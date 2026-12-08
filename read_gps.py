#!/usr/bin/env python3
"""Read NMEA data from a GPS module on a Raspberry Pi and log fixes to CSV.

Default port is /dev/ttyAMA1 (check `ls /dev/ttyAMA*` after enabling the
uart5 overlay; pass another port as the first argument).
Usage: python3 read_gps.py [/dev/ttyAMAx]
"""
import csv
import sys
import time
from pathlib import Path

import serial  # sudo apt install python3-serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyAMA1"
BAUD = 9600
CSV_PATH = Path(__file__).resolve().parent / "gps_log.csv"


def checksum_ok(line):
    """Verify the NMEA checksum: XOR of everything between $ and *."""
    if not line.startswith("$") or "*" not in line:
        return False
    body, _, given = line[1:].partition("*")
    calc = 0
    for ch in body:
        calc ^= ord(ch)
    try:
        return calc == int(given[:2], 16)
    except ValueError:
        return False


def to_degrees(value, hemisphere):
    """Convert NMEA ddmm.mmmm to signed decimal degrees."""
    if not value:
        return None
    dot = value.index(".")
    degrees = float(value[: dot - 2])
    minutes = float(value[dot - 2:])
    result = degrees + minutes / 60
    return -result if hemisphere in ("S", "W") else result


def parse_gga(fields):
    """$xxGGA: time, lat, N/S, lon, E/W, quality, sats, hdop, altitude."""
    if len(fields) < 10 or fields[6] in ("", "0"):
        return None  # no fix
    return {
        "utc": fields[1],
        "lat": to_degrees(fields[2], fields[3]),
        "lon": to_degrees(fields[4], fields[5]),
        "sats": fields[7],
        "hdop": fields[8],
        "alt_m": fields[9],
    }


def main():
    with serial.Serial(PORT, BAUD, timeout=1) as port, \
         open(CSV_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(["time", "utc", "lat", "lon", "alt_m", "sats", "hdop"])
            f.flush()

        print(f"Reading {PORT} at {BAUD} baud. Ctrl+C to stop.")
        last_status = 0
        while True:
            raw = port.readline().decode("ascii", errors="ignore").strip()
            if not checksum_ok(raw):
                if raw and time.time() - last_status > 10:
                    print("Waiting for valid data...")
                    last_status = time.time()
                continue

            fields = raw[1:].split("*")[0].split(",")
            if fields[0][2:] != "GGA":
                continue

            fix = parse_gga(fields)
            if fix is None:
                if time.time() - last_status > 5:
                    print("Receiving data, no position fix yet (try a window or outdoors)")
                    last_status = time.time()
                continue

            now = time.strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([now, fix["utc"], f"{fix['lat']:.6f}", f"{fix['lon']:.6f}",
                             fix["alt_m"], fix["sats"], fix["hdop"]])
            f.flush()
            print(f"{now}  {fix['lat']:.6f}, {fix['lon']:.6f}  "
                  f"alt {fix['alt_m']} m  sats {fix['sats']}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
