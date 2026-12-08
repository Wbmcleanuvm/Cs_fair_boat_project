"""Send lines to a laptop over Bluetooth without stalling the sensor loop."""
import socket
import threading

CHANNEL = 4

class BluetoothSender:
    def __init__(self, channel=CHANNEL):
        self.client = None
        self.server = socket.socket(
            socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        self.server.bind(("00:00:00:00:00:00", channel))  # any local adapter
        self.server.listen(1)
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            client, address = self.server.accept()
            client.settimeout(0.5)
            old, self.client = self.client, client
            if old:
                old.close()
            print("Laptop connected:", address)

    def send(self, text):
        client = self.client
        if client is None:
            return                      # nobody connected; carry on
        try:
            client.sendall((text + "\n").encode())
        except OSError:
            client.close()
            if self.client is client:
                self.client = None
            print("Laptop disconnected")
