
from multiprocessing import Process, Value, Lock, Barrier
import os
import time


def update_counter(counter, lock, barrier, use_lock):

    if use_lock:
        with lock:
            temp = counter.value
            time.sleep(0.1)
            counter.value = temp + 1

    else:
        temp = counter.value

        # Ensure both processes read the same value
        barrier.wait(timeout=5)

        counter.value = temp + 1

    print("Process PID:", os.getpid(), "Updated counter")


def run_experiment(use_lock):

    counter = Value('i', 10, lock=False)
    lock = Lock()
    barrier = Barrier(2)

    p1 = Process(
        target=update_counter,
        args=(counter, lock, barrier, use_lock)
    )

    p2 = Process(
        target=update_counter,
        args=(counter, lock, barrier, use_lock)
    )

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    if p1.exitcode != 0 or p2.exitcode != 0:
        print("[ERROR] Process execution failed")
        return

    expected = 12
    actual = counter.value

    print("Expected counter:", expected)
    print("Actual counter:", actual)

    if actual != expected:
        print("[WARNING] Race condition detected!")
    else:
        print("[SUCCESS] Counter result is correct!")


if __name__ == "__main__":

    print("\n--- WITHOUT LOCK ---")
    run_experiment(False)

    print("\n--- WITH LOCK ---")
    run_experiment(True)
