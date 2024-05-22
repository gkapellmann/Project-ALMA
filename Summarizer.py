import transformers
from transformers import T5ForConditionalGeneration, T5Tokenizer
import queue
import threading
import Globals as g
import os
from pathlib import Path
import torch

class localSummarizer:

    def __init__(self):

        self.task_queue = queue.Queue()
        self.processing_thread = threading.Thread(target=self.process_tasks)
        self.processing_thread.daemon = True
        self.processing_thread.start()

        # Load the T5 model and tokenizer
        self.model = T5ForConditionalGeneration.from_pretrained('t5-large')
        self.tokenizer = T5Tokenizer.from_pretrained('t5-large')

        self.device = torch.device(g.summaryCuda) if torch.cuda.is_available() else 'cpu'

        print("Local Summarizer loaded...")

    def add_task(self, task):
        self.task_queue.put(task)

    def wait_for_completion(self):
        self.task_queue.join()

    def process_tasks(self):
        while (not g.finish):
            task = self.task_queue.get()
            print("Summarizing: " + task)
            simpleName = Path(task).stem
            simplePath = os.path.join(g.transcripFolder, simpleName)
            fileName = simplePath  + ".txt"
            (wordCount, summary) = self.summarize(fileName)
            with open(g.summaryFolder + "/" + simpleName + "_Sum.txt", "w") as text_file:
                text_file.write(summary)
            print(f"Summarize Task : {task} : completed.")
            self.task_queue.task_done()

    def summarize(self, fileName, sum_max_length = 150):
        # Define the input text and the summary length
        with open(fileName, "r") as f:
            text = f.read()
        #word_count = len(text.split())
        #max_length = 150

        # Preprocess the text and encode it as input for the model
        input_text = "summarize: " + text
        input_ids = self.tokenizer.encode(input_text, return_tensors='pt').to(self.device)

        # Move the model to the GPU
        model = self.model.to(self.device)

        # Generate a summary
        summary = self.model.generate(input_ids, max_length=sum_max_length)

        # Decode the summary
        summary_text = self.tokenizer.decode(summary[0], skip_special_tokens=True)

        #print("")
        #print(" ****** Original ******")
        #print("Word Count: " + str(word_count))
        #print(text)
        #print("")

        #print(" ****** Summary ******")
        sum_count = len(summary_text.split())
        #print("Word Count: " + str(sum_count))
        #print(summary_text)

        return (sum_count, summary_text)
    
    def _Stop(self):
        self.wait_for_completion()
