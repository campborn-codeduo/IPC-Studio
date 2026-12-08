from multiprocessing import Process, Pipe
import os

def sender(conn):
    message = "Hello from Process A"

    print("Sender PID:", os.getpid())
    print("Sending:", message)

    conn.send(message)
    conn.close()


def receiver(conn):
    message = conn.recv()

    print("Receiver PID:", os.getpid())
    print("Received:", message)

    conn.close()


if __name__ == "__main__":

    read_end, write_end = Pipe(duplex=False)

    p1 = Process(target=sender, args=(write_end,))
    p2 = Process(target=receiver, args=(read_end,))

    p1.start()
    p2.start()

    read_end.close()
    write_end.close()

    p1.join()
    p2.join()

    if p1.exitcode == 0 and p2.exitcode == 0:
        print("Communication successful!")
    else:
        print("Communication failed!")
