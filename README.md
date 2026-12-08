# IPC Studio

**Inter-Process Communication Visualizer and Debugger**

IPC Studio is an interactive desktop application designed to demonstrate how independent operating system processes communicate, share resources, and encounter synchronization and performance problems. Built with Python, it combines real multiprocessing experiments with live process visualization, debugging logs, and performance monitoring in a single graphical interface.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-2563EB)
![Platform](https://img.shields.io/badge/Development-macOS-555555?logo=apple&logoColor=white)
![Project](https://img.shields.io/badge/Project-Operating%20Systems-15803D)

## Overview

Inter-process communication (IPC) allows independent processes to exchange information and coordinate their execution. Traditional command-line demonstrations can make it difficult to understand how messages move between processes, why synchronization failures occur, and how communication delays affect performance.

IPC Studio addresses this problem by providing a visual environment for running controlled IPC experiments and observing their results. The backend creates actual operating system processes; the interface interprets their reported events and presents them in an accessible format.

![IPC Studio application dashboard showing the Pipes module in its ready state](screenshots/Application%20dashboard.png)

*Application dashboard: six selectable experiments, process visualization, debugging console, and report export controls.*

## Objectives

- Demonstrate pipes, message queues, and shared memory using real processes.
- Illustrate race conditions and the importance of mutual exclusion.
- Identify circular waiting dependencies using a directed Wait-for Graph.
- Measure communication latency, producer waiting time, and throughput.
- Provide an interactive interface with process IDs, message counters, animations, and debugging logs.
- Export experiment results for analysis and academic documentation.

## Features

| Experiment | Description |
| --- | --- |
| Pipes | One-way communication between a sender and receiver using `multiprocessing.Pipe`. |
| Message Queue | Producer-consumer communication using `multiprocessing.Queue`. |
| Shared Memory | Direct access to a common memory region, coordinated using an event. |
| Race Condition | Demonstrates a lost update without mutual exclusion and the corrected result with a lock. |
| Deadlock Detection | Analyzes recorded resource ownership and waiting dependencies using NetworkX cycle detection. |
| Bottleneck Detection | Demonstrates queue congestion and measures communication performance. |

Additional interface features include:

- Live process visualization with actual process IDs (PIDs).
- Sent and received message counters.
- Animated representations of data transmission.
- Colour-coded debugging console for communication events, warnings, and errors.
- Dynamic performance graphs for the bottleneck experiment.
- Experiment execution status and progress indicator.
- Plain-text debugging report export.
- Background execution to keep the graphical interface responsive.

## System Architecture

The project follows a modular architecture that separates the graphical interface, IPC experiments, event processing, and visualization components.

```mermaid
flowchart TD
    U[User] --> G[CustomTkinter GUI]
    G --> T[Background worker thread]
    T --> S[Python subprocess]
    S --> P[Pipes]
    S --> Q[Message Queue]
    S --> M[Shared Memory]
    S --> R[Race Condition]
    S --> D[Deadlock Detection]
    S --> B[Bottleneck Detection]
    P --> O[Debugging output]
    Q --> O
    M --> O
    R --> O
    D --> O
    B --> O
    O --> E[Thread-safe event queue]
    E --> H[GUI event polling and parsing]
    H --> V[Process visualizer]
    H --> C[Debugging console]
    H --> F[Performance graphs]
    C --> X[Text report export]
```

When an experiment is selected and started, the interface launches its Python script through `subprocess.Popen()`. A background thread reads the script's output and sends events to a thread-safe queue. The GUI's main thread periodically processes these events, extracts relevant data, and updates the display without blocking the interface.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Core application and experiment logic |
| CustomTkinter / Tkinter | Desktop interface and animation |
| multiprocessing | Processes, IPC mechanisms, and synchronization |
| subprocess | Execution and output capture of experiment scripts |
| threading / queue | Background execution and thread-safe GUI event delivery |
| NetworkX | Directed graph construction and cycle detection |
| Matplotlib | Performance visualization |
| Regular expressions (`re`) | Extraction of PIDs and performance data from logs |
| Git / GitHub | Version control and source code hosting |

## Project Structure

```text
IPC-Studio/
├── main.py              # Application entry point
├── gui.py               # Main interface, experiment execution and report export
├── pipes.py             # Pipe communication experiment
├── message_queue.py     # Producer-consumer queue experiment
├── shared_memory.py     # Shared memory communication experiment
├── race_condition.py    # Race condition and mutual exclusion experiment
├── deadlock.py          # Circular dependency detection
├── bottleneck.py        # Queue congestion and performance measurement
├── visualizer.py        # Process visualization and packet animation
├── performance.py       # Live performance graphs
├── requirements.txt     # Python package dependencies
├── .gitignore           # Files excluded from version control
├── screenshots/         # Actual application screenshots
│   ├── dashboard.png
│   ├── message-queue.png
│   ├── race-condition.png
│   ├── deadlock.png
│   └── bottleneck.png
└── README.md            # Project documentation
```

## Installation and Setup

### Prerequisites

- Python 3.13 recommended (the development environment used for this project).
- A working Tkinter installation and a graphical desktop environment.
- Git, if cloning the repository.
- macOS was the development platform. Other platforms may require additional setup and have not been independently verified.

### 1. Clone the repository

Copy the HTTPS URL from the repository's **Code** button on GitHub and use it in place of `YOUR_USERNAME` below. Alternatively, download the repository as a ZIP file and extract it.

```bash
git clone https://github.com/YOUR_USERNAME/IPC-Studio.git
cd IPC-Studio
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

If the requirements file is unavailable, install the principal third-party dependencies:

```bash
python -m pip install customtkinter networkx matplotlib
```

Check that Tkinter is available if the graphical interface fails to launch:

```bash
python -m tkinter
```

### 4. Run the application

```bash
python main.py
```

## How to Use

1. Launch IPC Studio using `python main.py`.
2. Select one of the six experiments from the sidebar.
3. Click **Run Experiment**.
4. Observe the process IDs, communication counters, debugging logs, and relevant visualizations.
5. For Bottleneck Detection, inspect the performance graph and reported measurements.
6. Once the experiment finishes, click **Export Report** to save the current debugging output as a `.txt` file.
7. Export results before clearing the console or switching experiments.

## How the Experiments Work

### 1. Pipe Communication

A unidirectional pipe connects two independent processes. The sender transmits a message using `send()` and the receiver retrieves it using `recv()`.

```text
Sender Process ───── Pipe ─────> Receiver Process
```

Expected result: one message sent and one message received, with distinct process IDs.

### 2. Message Queue

A producer inserts messages into a queue using `put()`, while a consumer retrieves them using `get()`. The queue buffers messages between the two processes.

```text
Producer ─────> [ Message Queue ] ─────> Consumer
```

Expected result: five messages sent and received in order by the single producer-consumer pair.

![Message queue experiment with five sent and five received messages](screenshots/Message_queue%20experiment.png)

*Observed result: two process IDs are displayed, and all five messages were sent and received successfully. The console shows the colour-coded producer and consumer events.*

### 3. Shared Memory

A writer and reader access the same shared memory block. A multiprocessing event coordinates their execution so that the reader waits for the writer to signal that data is available. The allocated shared memory is closed and unlinked when no longer needed.

### 4. Race Condition

Two processes increment a shared counter initialized to 10. In the unsynchronized experiment, a barrier deliberately makes both processes read the original value before writing their updates. This demonstrates a lost increment. The synchronized experiment protects the read-modify-write operation with a lock.

| Scenario | Expected correct value | Expected experiment result |
| --- | ---: | ---: |
| Without mutual exclusion | 12 | 11 |
| With mutual exclusion | 12 | 12 |

These are expected results of the controlled experiment, not a general-purpose race detection guarantee.

![Race condition experiment showing counter values of 11 without a lock and 12 with a lock](screenshots/Race%20condition%20detection.png)

*Observed result: the counter reached 11 without mutual exclusion and 12 with a lock, matching the controlled experiment’s expected outcomes.*

### 5. Deadlock Detection

Two processes acquire different locks and then request each other's resources. Resource ownership and waiting events are recorded and used to construct a directed Wait-for Graph.

```mermaid
flowchart LR
    A[Process A] -->|Waits for B| B[Process B]
    B -->|Waits for A| A
```

NetworkX's `find_cycle()` identifies circular dependencies. The experiment uses lock acquisition timeouts to avoid indefinite blocking and allow resource cleanup. The resulting alert demonstrates a deadlock condition in the recorded dependency graph rather than a permanent system-wide deadlock.

![Deadlock experiment displaying a circular dependency warning and deadlock alert](screenshots/Deadlock%20detection.png)

*Observed result: the console reports a circular dependency and a deadlock condition, then confirms that resources were released. This capture also shows interleaved process output, resulting in a merged PID and an incorrect visual process count.*

### 6. Bottleneck Detection

A bounded queue connects a fast producer to a slower consumer. As the queue fills, the producer experiences increased waiting time and messages can accumulate communication latency.

The experiment measures:

- **Producer waiting time:** elapsed time spent attempting to enqueue a message.
- **Latency:** elapsed time from the start of a send attempt until the message is retrieved by the consumer.
- **Throughput:** successfully transferred messages divided by total experiment execution time.
- **Maximum latency and average latency:** summaries of the measured message delays.

```text
Throughput = Messages transferred / Total execution time
Latency    = Receive time - Send attempt start time
```

The queue congestion warning uses an experiment-specific threshold. It is an educational indicator, not a universal performance benchmark.

![Bottleneck experiment showing latency and waiting time graphs for 12 messages](screenshots/Bottleneck%20performance%20monitoring.png)

*Observed result from one run: 12 messages sent and received, average latency of 1,044.5 ms, throughput of 2.77 messages/s, and a communication bottleneck alert. These values are specific to the captured run.*

## Screenshots

The original application captures are included in the `screenshots/` directory and displayed alongside the relevant descriptions above:

- [Application dashboard](screenshots/Application%20dashboard.png)
- [Message queue experiment](screenshots/Message_queue%20experiment.png)
- [Race condition detection](screenshots/Race%20condition%20detection.png)
- [Deadlock detection](screenshots/Deadlock%20detection.png)
- [Bottleneck performance monitoring](screenshots/Bottleneck%20performance%20monitoring.png)

The images document actual application states and selected experimental results. No completed pipe or shared-memory experiment screenshot was supplied.

## Testing and Expected Results

To check Python syntax from the project directory:

```bash
python -m compileall -q main.py gui.py pipes.py message_queue.py shared_memory.py race_condition.py deadlock.py bottleneck.py visualizer.py performance.py
```

Each backend can also be executed independently. For example:

```bash
python pipes.py
python race_condition.py
python deadlock.py
```

| Test | Expected outcome |
| --- | --- |
| Pipes | One successful message transfer |
| Message queue | Five messages transferred |
| Shared memory | Writer's data retrieved by the reader |
| Race condition | Lost update without lock; correct counter with lock |
| Deadlock | Circular dependency identified; experiment completes after timeout-based handling |
| Bottleneck | Performance metrics reported and congestion indicated under the configured slow-consumer workload |
| GUI | Interface remains responsive during execution |
| Report export | Current console logs saved as a text file |

These are functional test targets. Actual timing values and process IDs vary between runs and machines.

## Limitations

- IPC Studio monitors its own instrumented experiments; it does not attach to arbitrary external operating system processes.
- Race condition detection is based on a known expected counter result.
- Deadlock detection analyzes recorded resource dependencies from a controlled experiment.
- Packet animations represent observed receive events and do not measure actual kernel-level transmission speed.
- Performance thresholds are workload-specific, and measurements can be affected by scheduling and system load.
- Exported reports contain plain-text logs, not graphical charts or console colours.
- Concurrent writes to standard output can interleave log lines. The captured deadlock run shows a merged PID and incorrect process count; the race condition capture also shows interleaved output. Serializing log writes or using a dedicated logging queue is a potential improvement.

## Future Enhancements

- Configurable producer and consumer speeds and queue capacities.
- Additional IPC mechanisms such as sockets and signals.
- Interactive resource allocation and Wait-for Graph visualization.
- Extended deadlock prevention and recovery demonstrations.
- Historical experiment comparison and graphical report export.
- Automated tests and cross-platform validation.

## Author

**Campborn Huembi**  
Computer Science and Engineering Student  
Academic Project — Operating Systems

## Conclusion

IPC Studio brings essential Operating Systems concepts into an interactive desktop environment. By combining actual process communication, controlled synchronization experiments, graph-based analysis, and performance visualization, the application provides a practical foundation for understanding IPC and diagnosing common communication problems.
