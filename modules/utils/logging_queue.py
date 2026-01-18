import queue

class LoggingQueue:
    """A thread-safe queue for logging messages."""

    def __init__(self):
        self.queue = queue.Queue()

    def log(self, message: str):
        """Adds a message to the queue."""
        self.queue.put(message)

    def get(self):
        """Gets a message from the queue."""
        try:
            return self.queue.get_nowait()
        except queue.Empty:
            return None

logging_queue = LoggingQueue()
