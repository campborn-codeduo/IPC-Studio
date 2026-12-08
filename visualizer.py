
import customtkinter as ctk
import tkinter as tk
import re


class ProcessVisualizer(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="#111827",
            corner_radius=12
        )

        self.grid_columnconfigure((0, 1, 2), weight=1)

        self.pids = set()
        self.sent = 0
        self.received = 0
        self.experiment = "Pipes"
        self.animation_job = None
        self.pending_packets = 0

        # Section heading
        ctk.CTkLabel(
            self,
            text="LIVE PROCESS VISUALIZATION",
            font=("Arial", 13, "bold"),
            text_color="#94A3B8"
        ).grid(
            row=0, column=0,
            columnspan=3, pady=10
        )

        # Process A
        self.process_a = ctk.CTkLabel(
            self,
            text="PROCESS A\nPID: --",
            font=("Arial", 16, "bold"),
            fg_color="#172D51",
            text_color="#60A5FA",
            corner_radius=10,
            height=80
        )

        self.process_a.grid(
            row=1, column=0,
            padx=10, pady=5,
            sticky="ew"
        )

        # Communication channel
        self.channel = ctk.CTkLabel(
            self,
            text="PIPES\n----->",
            font=("Arial", 14, "bold"),
            text_color="#CBD5E1"
        )

        self.channel.grid(
            row=1, column=1,
            padx=5
        )

        # Process B
        self.process_b = ctk.CTkLabel(
            self,
            text="PROCESS B\nPID: --",
            font=("Arial", 16, "bold"),
            fg_color="#11372C",
            text_color="#4ADE80",
            corner_radius=10,
            height=80
        )

        self.process_b.grid(
            row=1, column=2,
            padx=10, pady=5,
            sticky="ew"
        )

        # Communication metrics
        self.metrics = ctk.CTkLabel(
            self,
            text="Processes: 0   |   Sent: 0   |   Received: 0",
            font=("Arial", 13),
            text_color="#CBD5E1"
        )

        self.metrics.grid(
            row=2, column=0,
            columnspan=3,
            pady=8
        )

        # Debugging status
        self.alert = ctk.CTkLabel(
            self,
            text="Waiting for experiment...",
            font=("Arial", 13, "bold"),
            text_color="#94A3B8",
            wraplength=520
        )

        self.alert.grid(
            row=3, column=0,
            columnspan=3,
            pady=(0, 12)
        )

        self.canvas = tk.Canvas(
            self,
            width=260,
            height=40,
            bg="#111827",
            highlightthickness=0
        )

        self.canvas.grid(
            row=4,
            column=0,
            columnspan=3,
            pady=(0, 10)
        )

        self.canvas.create_line(
            15, 20, 245, 20,
            fill="#475569",
            width=3,
            arrow=tk.LAST
        )

        self.packet = self.canvas.create_rectangle(
            15, 10, 40, 30,
            fill="#60A5FA",
            outline="#93C5FD",
            state="hidden"
        )

    def reset(self, experiment):

        if self.animation_job is not None:
            self.after_cancel(self.animation_job)

        self.animation_job = None
        self.pending_packets = 0

        self.canvas.itemconfigure(
            self.packet,
            state="hidden"
        )

        self.experiment = experiment
        self.pids.clear()
        self.sent = 0
        self.received = 0

        self.process_a.configure(
            text="PROCESS A\nPID: --"
        )

        self.process_b.configure(
            text="PROCESS B\nPID: --"
        )

        channels = {
            "Pipes": "PIPE\n----->",
            "Message Queue": "QUEUE\n----->",
            "Shared Memory": "MEMORY\n<---->",
            "Race Condition": "COUNTER\n<---->",
            "Deadlock Detection": "LOCKS\n<---->",
            "Bottleneck Detection": "QUEUE\n----->"
        }

        self.channel.configure(
            text=channels.get(experiment, experiment)
        )

        self.alert.configure(
            text="Waiting for process events...",
            text_color="#94A3B8"
        )

        self.update_metrics()


    def update_metrics(self):

        self.metrics.configure(
            text=(
                f"Processes: {len(self.pids)}   |   "
                f"Sent: {self.sent}   |   "
                f"Received: {self.received}"
            )
        )


    def process_event(self, message):

        line = message.strip()

        # Reset between race condition experiments
        if line.startswith("--- WITH LOCK"):
            self.reset(self.experiment)

        # Extract actual process IDs
        match = re.search(r"PID:\s*(\d+)", line)

        if match:

            pid = match.group(1)
            new_pid = pid not in self.pids
            self.pids.add(pid)

            if new_pid:

                if any(role in line for role in (
                    "Sender PID", "Producer PID",
                    "Writer PID", "Process A PID"
                )):
                    self.process_a.configure(
                        text=f"PROCESS A\nPID: {pid}"
                    )

                elif any(role in line for role in (
                    "Receiver PID", "Consumer PID",
                    "Reader PID", "Process B PID"
                )):
                    self.process_b.configure(
                        text=f"PROCESS B\nPID: {pid}"
                    )

                elif len(self.pids) == 1:
                    self.process_a.configure(
                        text=f"PROCESS A\nPID: {pid}"
                    )

                elif len(self.pids) == 2:
                    self.process_b.configure(
                        text=f"PROCESS B\nPID: {pid}"
                    )

        # Count outgoing messages
        if line.startswith((
            "[SENT]", "Sending:", "[WRITE]"
        )):
            self.sent += 1

            self.alert.configure(
                text="Outgoing data observed",
                text_color="#60A5FA"
            )

        # Count incoming messages
        elif line.startswith((
            "[RECEIVED]", "Received:", "[READ]"
        )):
            self.received += 1
            self.queue_packet()


            self.alert.configure(
                text="Incoming data observed",
                text_color="#4ADE80"
            )

        # Detect reported warnings
        elif "[WARNING]" in line or "[ALERT]" in line:

            self.alert.configure(
                text=line,
                text_color="#F59E0B"
            )

        # Detect reported errors
        elif "[ERROR]" in line:

            self.alert.configure(
                text=line,
                text_color="#EF4444"
            )

        # Successful operations
        elif (
            "[SUCCESS]" in line
            or "successful" in line.lower()
        ):
            self.alert.configure(
                text=line,
                text_color="#22C55E"
            )

        self.update_metrics()


    def queue_packet(self):

        self.pending_packets += 1

        if self.animation_job is None:
            self.pending_packets -= 1
            self.animate_packet()


    def animate_packet(self, step=0):

        if step > 20:

            self.canvas.itemconfigure(
                self.packet,
                state="hidden"
            )

            self.animation_job = None

            if self.pending_packets > 0:
                self.pending_packets -= 1
                self.animate_packet()

            return

        x = 15 + (step * 10)

        self.canvas.coords(
            self.packet,
            x, 10, x + 25, 30
        )

        self.canvas.itemconfigure(
            self.packet,
            state="normal"
        )

        self.animation_job = self.after(
            25,
            lambda: self.animate_packet(step + 1)
        )

