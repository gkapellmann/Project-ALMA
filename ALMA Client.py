# ALMA: Adaptable Local Meetings Assistant
# Description: This script is the client-side of the ALMA system. It captures audio from the user's microphone and sends it to the server for processing.

import socket
import pyaudio

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
SERVER_ADDRESS = ('192.168.70.193', 18001)  # Replace with your Linux server's IP address


def send_audio():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(SERVER_ADDRESS)
        print("Connected to the server.")

        try:
            while True:
                data = stream.read(CHUNK)
                client_socket.sendall(data)
        except KeyboardInterrupt:
            print("Closing connection...")
            stream.stop_stream()
            stream.close()
            p.terminate()
            client_socket.close()

if __name__ == "__main__":
    send_audio()