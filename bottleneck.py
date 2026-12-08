
from multiprocessing import Process, Queue
import time
import os

TOTAL_MESSAGES = 12
QUEUE_CAPACITY = 3


def producer(q, results):

    print("Producer PID:", os.getpid(), flush=True)

    waiting_times = []

    for i in range(1, TOTAL_MESSAGES + 1):

        message = f"Message {i}"

        start = time.perf_counter()

        q.put((message, start), timeout=5)

        waiting = time.perf_counter() - start
        waiting_times.append(waiting)

        print(
            f"[SENT] {message} | "
            f"Waiting: {waiting:.3f}s",
            flush=True
        )

        if waiting > 0.1:
            print(
                "[WARNING] Queue congestion detected!",
                flush=True
            )

        time.sleep(0.05)

    results.put(("waiting", waiting_times))


def consumer(q, results):

    print("Consumer PID:", os.getpid(), flush=True)

    latencies = []

    for i in range(TOTAL_MESSAGES):

        message, sent_time = q.get(timeout=5)

        latency = time.perf_counter() - sent_time
        latencies.append(latency)

        print(
            f"[RECEIVED] {message} | "
            f"Latency: {latency:.3f}s",
            flush=True
        )

        # Simulate a slow consumer
        time.sleep(0.35)

    results.put(("latency", latencies))


if __name__ == "__main__":

    q = Queue(maxsize=QUEUE_CAPACITY)
    results = Queue()

    p1 = Process(target=producer, args=(q, results))
    p2 = Process(target=consumer, args=(q, results))

    start_time = time.perf_counter()

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    total_time = time.perf_counter() - start_time

    if p1.exitcode == 0 and p2.exitcode == 0:

        metrics = dict(
            results.get(timeout=2)
            for _ in range(2)
        )

        waiting_times = metrics["waiting"]
        latencies = metrics["latency"]

        avg_waiting = sum(waiting_times) / len(waiting_times)
        avg_latency = sum(latencies) / len(latencies)

        throughput = TOTAL_MESSAGES / total_time

        print("\n===== PERFORMANCE REPORT =====")

        print("Messages transferred:", TOTAL_MESSAGES)

        print(f"Total execution time: {total_time:.2f}s")

        print(f"Average waiting time: {avg_waiting:.3f}s")

        print(f"Average latency: {avg_latency:.3f}s")

        print(f"Maximum latency: {max(latencies):.3f}s")

        print(f"Throughput: {throughput:.2f} messages/sec")

        if max(waiting_times) > 0.1:
            print("[ALERT] Communication bottleneck detected!")
        else:
            print("[SUCCESS] Communication is healthy.")

    else:
        print("[ERROR] Process execution failed.")

    q.close()
    q.join_thread()

    results.close()
    results.join_thread()
