import threading

class RWLock:
    def __init__(self):
        self._readers = 0
        self._rlock = threading.Lock()
        self._wlock = threading.Lock()

    def acquire_read(self):
        with self._rlock:
            self._readers += 1
            if self._readers == 1:
                self._wlock.acquire()

    def release_read(self):
        with self._rlock:
            self._readers -= 1
            if self._readers == 0:
                self._wlock.release()

    def acquire_write(self):
        self._wlock.acquire()

    def release_write(self):
        self._wlock.release()


_lock_table = {}
_table_lock = threading.Lock()

def get_lock(item_id):
    with _table_lock:
        if item_id not in _lock_table:
            _lock_table[item_id] = RWLock()
        return _lock_table[item_id]
