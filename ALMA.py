
# ALMA: Adaptable Local Meetings Assistant

import Globals as g
import AudioServer as a
import WhisperInstance as w
import Summarizer as s
import threading
import queue
import os
import torch
import sys

class ALMA:

    def __init__(self):        

        self.event_queue = queue.Queue()
        self.thread = threading.Thread(target=self.monitor_queue)
        self.thread.daemon = True
        self.thread.start()

        self.server = a.audioSvr(self.event_queue)
        self.transcriber = w.whispInst(self.event_queue)
        self.summirizer = s.localSummarizer()

    def ensure_folder_exists(self, folder_path):
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)

    def monitor_queue(self):
        while (not g.finish):
            event = self.event_queue.get()
            if event[0] == "AudioProcess":
                print("Audio Event: " + event[1])
                self.transcriber.add_task(event[1])
            if event[0] == "SummaryProcess":
                print("Summary Event" + event[1] + " - " + str(event[2]))   # Add the event 2 to be summary word count
                self.summirizer.add_task(event[1])

    def lima_Stop(self):
        self.server._Stop()
        self.transcriber._Stop()
        self.summirizer._Stop()


if __name__ == "__main__":      

    g.finish = False

    print("LIMA: Local Intelligent Meetings Assistant")

    if torch.cuda.is_available():
        print("CUDA available!")
    else:
        sys.exit("CUDA not available, aborting...")
    
    if(torch.cuda.device_count() < 2):
        sys.exit("Not enough GPUs, aborting...")
    
    print("Initializing...")

    lima = ALMA()
    lima.ensure_folder_exists(g.audioFolder)
    lima.ensure_folder_exists(g.transcripFolder)
    lima.ensure_folder_exists(g.summaryFolder)

    print("Starting the audio server...")
    aServer = threading.Thread(target = lima.server.server_Listener, args=())
    aServer.start()

    print("Loading Language models...")

    while(not g.finish):
        user_input = input("Enter command ('q' to quit): ")
        if user_input.lower() == 'q':
            print("Exiting the loop.")
            g.finish = True
            lima.lima_Stop()
        else:
            print("You entered:", user_input)

