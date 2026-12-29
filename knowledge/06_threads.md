# Concurrent execution and thread safety

## Threads in the application
Paho loop_start runs the MQTT network loop in a background thread. Flask (or Waitress) serves each HTTP request in its own thread. Both use the same Monitor object: the MQTT thread writes the latest readings and excursion totals, request threads read them for /api/status. Without coordination a request could read half-updated data (a race condition).
Source https://docs.python.org/3/library/threading.html

## Locks and snapshots
threading.Lock lets only one thread run a protected block at a time; use it with the "with" statement so it is always released, even after an exception. threading.RLock is reentrant: the same thread may acquire it again without blocking itself. The Monitor updates state inside "with self.lock" and builds a snapshot copy inside the same lock, so JSON is created from consistent data. Keep locked blocks short.
Source https://docs.python.org/3/library/threading.html#rlock-objects

## Shared resources
Database connections must not be shared between threads; SQLAlchemy gives each operation its own connection from a thread-safe pool. Matplotlib pyplot is not thread-safe: create a Figure object per request and serialize rendering with a lock. The global interpreter lock does not make read-modify-write sequences atomic, so locks are still required.
Source https://docs.sqlalchemy.org/en/20/core/pooling.html
