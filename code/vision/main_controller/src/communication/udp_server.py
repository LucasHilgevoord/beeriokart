# Probably not used if socket.io volatile works
import socket

class UDPServer:
    def __init__(self, host="0.0.0.0", port=3074):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.running = False
        self.clients = set()

    def start(self):
        self.sock.bind((self.host, self.port))
        print(f"UDP server listening on {self.host}:{self.port}")
    
    def stop(self):
        self.sock.close()
        print("UDP server stopped.")
    
    def wait_until_client_connects(self):
        while not self.clients:
            data, addr = self.sock.recvfrom(1024)
            message = data.decode()
            self.clients.add(addr)
            print(f"[{addr}] {message}")
        print(f"Client connected from {addr}")

    def send(self, message: str, addr: tuple[str, int]):
        self.sock.sendto(message.encode(), addr)

    def broadcast(self, message: str):
        for addr in self.clients:
            self.send(message, addr)