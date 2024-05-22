import whisper
from whisper.utils import get_writer
import threading
import librosa
import Globals as g
import queue


class whispInst:

    def __init__(self, event_queue):
        self.event_queue = event_queue
        #self.thread = threading.Thread(target=self.monitor_queue)
        #self.thread.daemon = True
        #self.thread.start()

        self.task_queue = queue.Queue()
        self.processing_thread = threading.Thread(target=self.process_tasks)
        self.processing_thread.daemon = True
        self.processing_thread.start()

        #self.smr = summarizer

        #Initialize Whisper model
        print("Loading Whisper model...")
        self.model = whisper.load_model(g.whisperModel, device=g.transcriptCuda)
        self.model.encoder.to(g.transcriptCuda)
        self.model.decoder.to(g.transcriptCuda)
        
        print("Transcriber loaded...")

    #def monitor_queue(self):
    #    while (not g.finish):
    #        event = self.event_queue.get()
    #        if event[0] == "AudioProcess":
    #            print("Processing: " + event[1])
    #            self.add_task(event[1])

    def add_task(self, task):
        self.task_queue.put(task)

    def wait_for_completion(self):
        self.task_queue.join()

    def process_tasks(self):
        while (not g.finish):
            task = self.task_queue.get()
            self.processAudio(task)
            print(f"Process Audio Task : {task} : completed.")
            self.task_queue.task_done()

    def processAudio(self, filename):

        print("Loading audio file...")
        audioFile = filename
        audio, sr = librosa.load(g.audioFolder + "/" + audioFile)

        # Transcribe audio using Whisper
        print("Processing Audio...")
        result = self.model.transcribe(audio)

        if "text" in result:
            print("Transcription done...")
            #transcription = result["text"]
            #print(transcription)
            # Set some initial options values
            # options = {
            #     'max_line_width': None,
            #     'max_line_count': None,
            #     'highlight_words': False
            # }
            output_directory =  g.transcripFolder + "/"
            txt_writer = get_writer("txt", output_directory)
            txt_writer(result, audioFile, {})
            print("Transcription saved...")

            ###### Size of transcript should modify the summary size...
            #self.smr.add_task(audioFile, 150)
            print("Triggering summary processing...")
            self.event_queue.put(("SummaryProcess", audioFile, 150))
            #print("Summarizing...")
            #simpleName = Path(audioFile).stem
            #simplePath = os.path.join(g.transcripFolder, simpleName)
            #fileName = simplePath  + ".txt"
            #print(fileName)
            #(wordCount, summary) = self.smr.summarize(fileName)
            #with open(simpleName + "_Sum.txt", "w") as text_file:
            #    text_file.write(summary)
            #print("Summary saved...")

        else:
            print("Transcription failed")

    def _Stop(self):
        self.wait_for_completion()