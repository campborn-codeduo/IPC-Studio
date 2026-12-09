
from multiprocessing import Process, Lock, Barrier, Queue
import networkx as nx
import os


def worker(name, first_lock, second_lock,
           first_resource, second_resource,
           barrier, events):

        os.write(1, f"{name} PID: {os.getpid()}\n".encode())

        with first_lock:

         print(name, "acquired", first_resource, flush=True)
        events.put(("hold", name, first_resource))

        # Wait until both processes hold a resource
        barrier.wait(timeout=5)

        print(name, "waiting for", second_resource, flush=True)
        events.put(("wait", name, second_resource))

        acquired = second_lock.acquire(timeout=2)

        if acquired:
            second_lock.release()
            events.put(("acquired", name, second_resource))
        else:
            events.put(("timeout", name, second_resource))

        # Keep both first locks held until both attempts finish
        barrier.wait(timeout=5)


def detect_deadlock(events):

    graph = nx.DiGraph()

    owners = {}
    waiting = []

    for action, process, resource in events:

        if action == "hold":
            owners[resource] = process

        elif action == "wait":
            waiting.append((process, resource))

    # Construct the Wait-for Graph
    for process, resource in waiting:

        if resource in owners:
            graph.add_edge(process, owners[resource])

    try:
        cycle = nx.find_cycle(graph)

        print("\n[WARNING] Circular dependency detected!")

        for source, destination in cycle:
            print(source, "is waiting for", destination)

        print("[ERROR] Deadlock condition detected!")

    except nx.NetworkXNoCycle:
        print("[SUCCESS] No deadlock detected!")


if __name__ == "__main__":

    lock_a = Lock()
    lock_b = Lock()

    barrier = Barrier(2)
    events = Queue()

    p1 = Process(
        target=worker,
        args=("Process A", lock_a, lock_b,
              "Resource A", "Resource B", barrier, events)
    )

    p2 = Process(
        target=worker,
        args=("Process B", lock_b, lock_a,
              "Resource B", "Resource A", barrier, events)
    )

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    if p1.exitcode == 0 and p2.exitcode == 0:

        records = [events.get(timeout=2) for _ in range(6)]

        timeouts = sum(
            action == "timeout"
            for action, process, resource in records
        )

        if timeouts == 2:
            detect_deadlock(records)
        else:
            print("Both processes did not become blocked.")

    else:
        print("[ERROR] Experiment failed.")

    events.close()
    events.join_thread()

    print("\nExperiment completed. Resources released.")
