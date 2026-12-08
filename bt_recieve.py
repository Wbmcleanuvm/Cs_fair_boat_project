#RUN THIS END ON LAPTOP
import csv
import socket
import time
from datetime import datetime
from pathlib import Path

PI_ADDRESS = "2C:CF:67:7D:F8:F8"   # replace with your Pi's Bluetooth address
CHANNEL = 4                   
CSV_PATH = Path(__file__).resolve().parent / "received.csv"

def log(line):
    with open(CSV_PATH, "a", newline="") as f:
        csv.writer(f).writerow([datetime.now().isoformat(), line])


def main():
    while True:
        try:
            with socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM,
                               socket.BTPROTO_RFCOMM) as sock:
                sock.connect((PI_ADDRESS, CHANNEL))
                print("Connected. Ctrl+C to quit.")
                with sock.makefile("r") as lines:
                    for line in lines:
                        line = line.strip()
                        print(line)
                        log(line)
            print("Connection closed, retrying...")
        except OSError as e:
            print("Connect failed:", e, "- retrying in 5 s")
        time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass