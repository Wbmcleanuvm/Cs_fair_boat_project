import csv
import sys
import time
import socket
from pathlib import Path
import threading


import serial  # sudo apt install python3-serial

GPS_PORT = serial.Serial("/dev/ttyAMA5", 9600, timeout=1)
DEPTH_PORT = serial.Serial("/dev/serial0", 115200, timeout=0.2)
BAUD = 9600
CSV_PATH = Path(__file__).resolve().parent / "log.csv"
gps_data = {
    "lat": None,
    "lon": None,
    'time': None
}
depth_data = None

#helper function for gps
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

#helper function for gps
def to_degrees(value, hemisphere):
    """Convert NMEA ddmm.mmmm to signed decimal degrees."""
    if not value:
        return None
    dot = value.index(".")
    degrees = float(value[: dot - 2])
    minutes = float(value[dot - 2:])
    result = degrees + minutes / 60
    return -result if hemisphere in ("S", "W") else result

#helper function for gps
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

#sensor function
def read_distance_mm():
    global depth_data
    while True:
        DEPTH_PORT.reset_input_buffer()
        DEPTH_PORT.write(b"\x55")  # trigger one measurement
        data = DEPTH_PORT.read(4)
        if len(data) != 4:
            continue 
            #None, f"no reply (got {len(data)} bytes: {data.hex()})"
        if data[0] != 0xFF:
            continue 
            #None, f"bad header: {data.hex()}"
        if (data[0] + data[1] + data[2]) & 0xFF != data[3]:
            continue 
            #None, f"bad checksum: {data.hex()}"
        else:
            depth_data = (data[1] << 8) | data[2]

client = None

# Bluetooth Function
def accept():
    global client
    while True:
        new_client, address = server.accept()
        new_client.settimeout(0.5)
        old, client = client, new_client
        if old:
            old.close()
        print("Laptop connected:", address)

# Bluetooth Function
def send(text):
    global client
    current = client                
    if current is None:
        return                      
    try:
        current.sendall((text + "\n").encode())
    except OSError:
        current.close()
        if client is current:
            client = None
        print("Laptop disconnected")

server = socket.socket(
    socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
server.bind(("00:00:00:00:00:00", 4)) 
server.listen(1)
threading.Thread(target=accept, daemon=True).start()

def run_gps():
        global gps_data
        print(f"Reading {GPS_PORT} at {BAUD} baud. Ctrl+C to stop.")
        last_status = 0
        while True:
            raw = GPS_PORT.readline().decode("ascii", errors="ignore").strip()
            if not checksum_ok(raw):
                if raw and time.time() - last_status > 10:
                    print("Waiting for valid data...")
                    last_status = time.time()
                continue

            fields = raw[1:].split("*")[0].split(",")
            if fields[0][2:] != "GGA":
                continue
            #variable to store all data "utc",['lat'],['lon'],[alt_m],['sats'],['hdop']
            fix = parse_gga(fields)
            if fix is None:
                if time.time() - last_status > 5:
                    print("Receiving data, no position fix yet (try a window or outdoors)")
                    last_status = time.time()
                continue
            #updates gps_data if theres an update
            if fix:
                gps_data['lat'] = fix['lat']
                gps_data['lon'] = fix['lon']
                gps_data['time'] = fix['utc']
    

def main():
    threading.Thread(target=run_gps, daemon=True).start()
    threading.Thread(target=read_distance_mm, daemon=True).start()
    with open(CSV_PATH, 'w') as writer:
        writer.write("Depth(cm), lat, lon, gps_time\n")
        while True:
            depth = depth_data
            lat, lon, gps_time = gps_data['lat'], gps_data['lon'], gps_data['time']

            if depth is None or lat is None or lon is None:
                send("Waiting for sensor data...")
            else:
                line = f"{depth / 10:.1f}, {lat:.6f}, {lon:.6f}, {gps_time}"
                writer.write(line + "\n")
                writer.flush()
                send(line)
                
            time.sleep(0.2)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")