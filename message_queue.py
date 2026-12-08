from multiprocessing import Process, Queue
import os
import time


def producer(q):
    print(f"Producer PID: {os.getpid()}", flush=True)

    for i in range(1, 6):
        message = f"Message {i}"

        q.put(message)
        print("[SENT]", message)

        time.sleep(1)


def consumer(q):
    print(f"Consumer PID: {os.getpid()}", flush=True)

    for i in range(5):
        message = q.get(timeout=10)

        print("[RECEIVED]", message)


if __name__ == "__main__":

    q = Queue(maxsize=5)

    p1 = Process(target=producer, args=(q,))
    p2 = Process(target=consumer, args=(q,))

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    q.close()
    q.join_thread()

    if p1.exitcode == 0 and p2.exitcode == 0:
        print("Message queue communication successful!")
    else:
        print("Communication failed!")
