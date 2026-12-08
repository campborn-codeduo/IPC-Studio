
import customtkinter as ctk
import re

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class PerformanceGraph(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="#111827",
            corner_radius=12
        )

        self.latencies = {}
        self.waiting_times = {}
        self.throughput = None

        ctk.CTkLabel(
            self,
            text="COMMUNICATION PERFORMANCE",
            font=("Arial", 14, "bold"),
            text_color="#94A3B8"
        ).pack(pady=(10, 5))

        self.metrics = ctk.CTkLabel(
            self,
            text="Waiting for performance data...",
            font=("Arial", 13),
            text_color="#CBD5E1"
        )

        self.metrics.pack(pady=5)

        # Create Matplotlib figure
        self.figure = Figure(
            figsize=(7, 2.3),
            dpi=90,
            facecolor="#111827"
        )

        self.ax = self.figure.add_subplot(111)

        self.ax.set_facecolor("#111827")

        self.ax.set_xlabel(
            "Message Number",
            color="#CBD5E1"
        )

        self.ax.set_ylabel(
            "Time (seconds)",
            color="#CBD5E1"
        )

        self.ax.tick_params(colors="#94A3B8")

        for spine in self.ax.spines.values():
            spine.set_color("#334155")

        self.ax.grid(
            True,
            color="#334155",
            linestyle="--",
            alpha=0.5
        )

        # Latency graph
        self.latency_line, = self.ax.plot(
            [], [],
            color="#60A5FA",
            marker="o",
            linewidth=2,
            label="Latency"
        )

        # Waiting time graph
        self.waiting_line, = self.ax.plot(
            [], [],
            color="#F59E0B",
            marker="o",
            linewidth=2,
            label="Waiting Time"
        )

        self.ax.legend(
            facecolor="#1E293B",
            labelcolor="white",
            edgecolor="#334155"
        )

        self.figure.tight_layout()

        # Embed graph inside Tkinter
        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        self.alert = ctk.CTkLabel(
            self,
            text="No performance alerts",
            text_color="#94A3B8",
            font=("Arial", 13, "bold")
        )

        self.alert.pack(pady=(0, 10))

        self.reset()


    def reset(self):

        self.latencies.clear()
        self.waiting_times.clear()
        self.throughput = None

        self.alert.configure(
            text="Waiting for experiment...",
            text_color="#94A3B8"
        )

        self.update_graph()


    def process_event(self, message):

        line = message.strip()

        # Extract producer waiting time
        waiting = re.search(
            r"\[SENT\] Message (\d+).*Waiting: ([\d.]+)s",
            line
        )

        # Extract transmission latency
        latency = re.search(
            r"\[RECEIVED\] Message (\d+).*Latency: ([\d.]+)s",
            line
        )

        # Extract throughput
        throughput = re.search(
            r"Throughput: ([\d.]+)",
            line
        )

        changed = False

        if waiting:

            number = int(waiting.group(1))
            value = float(waiting.group(2))

            self.waiting_times[number] = value
            changed = True

        if latency:

            number = int(latency.group(1))
            value = float(latency.group(2))

            self.latencies[number] = value
            changed = True

        if throughput:

            self.throughput = float(throughput.group(1))
            changed = True

        if "[WARNING]" in line or "[ALERT]" in line:

            self.alert.configure(
                text="Bottleneck Detected!",
                text_color="#F59E0B"
            )

        elif "Communication is healthy" in line:

            self.alert.configure(
                text="Communication Healthy",
                text_color="#22C55E"
            )

        if changed:
            self.update_graph()


    def update_graph(self):

        latency_x = sorted(self.latencies)
        latency_y = [
            self.latencies[i] for i in latency_x
        ]

        waiting_x = sorted(self.waiting_times)
        waiting_y = [
            self.waiting_times[i] for i in waiting_x
        ]

        self.latency_line.set_data(
            latency_x, latency_y
        )

        self.waiting_line.set_data(
            waiting_x, waiting_y
        )

        max_message = max(
            latency_x + waiting_x + [1]
        )

        max_value = max(
            latency_y + waiting_y + [0.1]
        )

        self.ax.set_xlim(
            0.5,
            max(2, max_message + 0.5)
        )

        self.ax.set_ylim(
            0,
            max_value * 1.2
        )

        if latency_y:

            average = sum(latency_y) / len(latency_y)

            average_text = f"{average * 1000:.1f} ms"

        else:

            average_text = "--"

        throughput_text = (
            f"{self.throughput:.2f} msg/s"
            if self.throughput is not None
            else "--"
        )

        self.metrics.configure(
            text=(
                f"Avg Latency: {average_text}   |   "
                f"Throughput: {throughput_text}   |   "
                f"Received: {len(self.latencies)}"
            )
        )

        self.canvas.draw_idle()
