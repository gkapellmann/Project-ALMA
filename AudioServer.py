import socket
import wave
import pyaudio
import Globals as g
import datetime
import threading
import queue

class audioSvr:

    def __init__(self, event_queue):
        self.event_queue = event_queue

        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 44100

        # Initialize PyAudio
        self.p = pyaudio.PyAudio()

        self.LISTEN_ADDRESS = ('0.0.0.0', 18001)  # Listen on all available interfaces
        self.socket = None

        print("Audio Server loaded...")

    def server_Listener(self):
            
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.bind(self.LISTEN_ADDRESS)
            self.socket = server_socket
            server_socket.listen()
                
            audioThreads = []

            while(not g.finish):            # Needs a global variable to stop...
            
                print("Waiting for a connection...")
                client_conn, client_addr = server_socket.accept()           # Gets stuck here until new connection is started...
                print(f"Connection established with {client_addr}.")
            
                t = threading.Thread(target=self.audio_Listener, args=(client_conn,))
                t.start()
                audioThreads.append(t)
            
            print("Server done...")        
	
    def audio_Listener(self, client):
        frames = []
        try:
            while True:
                data = client.recv(self.CHUNK)
                frames.append(data)
                if not data:
                    print("No more data, breaking...")
                    break
        except KeyboardInterrupt:
            print("Closing connection...")
            client.close()

        print("Saving audio file...")
                
        now = datetime.datetime.now()
        filename = "Audio_" + now.strftime("%Y-%m-%d_%H:%M:%S") +".wav"
                
        wf = wave.open(g.audioFolder + "/" + filename, 'wb')
        wf.setnchannels(self.CHANNELS)
        wf.setsampwidth(self.p.get_sample_size(self.FORMAT))
        wf.setframerate(self.RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        self.p.terminate()

        # Fire event for audio processing...

        print("Audio listener finished...")

        print("Triggering audio processing...")
        self.event_queue.put(("AudioProcess", filename))
        

    def _Stop(self):
        self.socket.close()
        
