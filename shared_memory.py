from multiprocessing import Process, Event
from multiprocessing.shared_memory import SharedMemory
import os


def writer(name, ready):
    shm = SharedMemory(name=name)

    message = "Hello from shared memory"
    data = message.encode()

    print("Writer PID:", os.getpid())

    shm.buf[:len(data)] = data
    shm.buf[len(data)] = 0

    print("[WRITE]", message)

    ready.set()
    shm.close()


def reader(name, ready):
    shm = SharedMemory(name=name)

    print("Reader PID:", os.getpid())

    if not ready.wait(timeout=5):
        shm.close()
        raise RuntimeError("Writer timed out")

    data = bytes(shm.buf).split(b'\x00', 1)[0]
    message = data.decode()

    print("[READ]", message)

    shm.close()


if __name__ == "__main__":

    shm = SharedMemory(create=True, size=1024)
    ready = Event()

    print("Shared memory name:", shm.name)
    print("Memory allocated:", shm.size, "bytes")

    p1 = Process(target=writer, args=(shm.name, ready))
    p2 = Process(target=reader, args=(shm.name, ready))

    try:
        p1.start()
        p2.start()

        p1.join()
        p2.join()

        if p1.exitcode == 0 and p2.exitcode == 0:
            print("Shared memory communication successful!")
        else:
            print("Communication failed!")

    finally:
        shm.close()
        shm.unlink()
