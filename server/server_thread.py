from threading import Thread
import threading
from queue import Queue

class ThreadManger(Thread):
    def __init__(self, work_queue):
        Thread.__init__(self)
        self.work_queue = work_queue
        self.daemon = True

    def run(self):
        while True:
            target, args = self.work_queue.get()
            target(*args)
            self.work_queue.task_done()

class ThreadPoolManger():
    def __init__(self, thread_num, max_thread_num=50):
        self.work_queue = Queue()
        self.thread_num = thread_num
        self.max_thread_num = max_thread_num
        self.lock = threading.Lock()
        self.threads = []
        self.__init_threading_pool(thread_num)

    def __init_threading_pool(self, num):
        for _ in range(num):
            t = ThreadManger(self.work_queue)
            t.start()
            self.threads.append(t)

    def add_job(self, func, *args):
        self.work_queue.put((func, args))
        self._maybe_expand()

    def _maybe_expand(self):
        with self.lock:
            queue_size = self.work_queue.qsize()
            cur_threads = len(self.threads)

            if queue_size > cur_threads and cur_threads < self.max_thread_num:
                add_num = min(5, self.max_thread_num - cur_threads)
                self.__init_threading_pool(add_num)