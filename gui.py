
import customtkinter as ctk
import subprocess
import threading
import queue
import sys
import os
from visualizer import ProcessVisualizer
from performance import PerformanceGraph

from pathlib import Path
from tkinter import messagebox, filedialog
from datetime import datetime


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BASE_DIR = Path(__file__).resolve().parent

EXPERIMENTS = {
    "Pipes": (
        "pipes.py",
        "Send data between two independent processes."
    ),

    "Message Queue": (
        "message_queue.py",
        "Monitor producer and consumer communication."
    ),

    "Shared Memory": (
        "shared_memory.py",
        "Exchange data through a shared memory region."
    ),

    "Race Condition": (
        "race_condition.py",
        "Detect lost updates and demonstrate synchronization."
    ),

    "Deadlock Detection": (
        "deadlock.py",
        "Identify circular resource dependencies."
    ),

    "Bottleneck Detection": (
        "bottleneck.py",
        "Measure latency, throughput and queue congestion."
    )
}


class IPCStudio(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("IPC Studio - IPC Debugger")
        self.geometry("1100x700")
        self.minsize(850, 550)
        self.configure(fg_color="#0B1120")

        self.selected = "Pipes"
        self.running = False
        self.events = queue.Queue()
        self.nav_buttons = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_dashboard()

        self.select_experiment("Pipes")

        self.after(100, self.poll_events)
        self.protocol("WM_DELETE_WINDOW", self.close_app)


    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#111827"
        )

        sidebar.grid(
            row=0, column=0,
            sticky="nsew"
        )

        sidebar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="IPC STUDIO",
            font=("Arial", 26, "bold"),
            text_color="#60A5FA"
        ).grid(row=0, column=0, pady=(30, 5))

        ctk.CTkLabel(
            sidebar,
            text="Operating Systems Project",
            font=("Arial", 12),
            text_color="#94A3B8"
        ).grid(row=1, column=0, pady=(0, 25))

        for index, name in enumerate(EXPERIMENTS):

            button = ctk.CTkButton(
                sidebar,
                text=name,
                height=42,
                anchor="w",
                fg_color="transparent",
                hover_color="#1E3A5F",
                font=("Arial", 14),
                command=lambda n=name:
                    self.select_experiment(n)
            )

            button.grid(
                row=index + 2,
                column=0,
                padx=15,
                pady=5,
                sticky="ew"
            )

            self.nav_buttons[name] = button

            self.about_button = ctk.CTkButton(
            sidebar,
            text="About IPC Studio",
            height=40,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color="#60A5FA",
            command=self.show_about
        )

        self.about_button.grid(
            row=20,
            column=0,
            padx=15,
            pady=(30, 10),
            sticky="ew"
        )

        self.help_button = ctk.CTkButton(
            sidebar,
            text="Help & User Guide",
            height=40,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color="#60A5FA",
            command=self.show_help
        )

        self.help_button.grid(
            row=21,
            column=0,
            padx=15,
            pady=(5, 10),
            sticky="ew"
        )


    def create_dashboard(self):

        dashboard = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        dashboard.grid(
            row=0, column=1,
            padx=30, pady=25,
            sticky="nsew"
        )

        dashboard.grid_columnconfigure(0, weight=1)
        dashboard.grid_rowconfigure(7, weight=1)

        self.heading = ctk.CTkLabel(
            dashboard,
            text="Pipe Communication",
            font=("Arial", 30, "bold")
        )

        self.heading.grid(
            row=0, column=0,
            sticky="w"
        )

        self.description = ctk.CTkLabel(
            dashboard,
            text="",
            font=("Arial", 14),
            text_color="#94A3B8",
            wraplength=580,
            justify="left"
        )

        self.description.grid(
            row=1, column=0,
            sticky="w",
            pady=(5, 20)
        )

        self.status = ctk.CTkLabel(
            dashboard,
            text="● SYSTEM READY",
            font=("Arial", 13, "bold"),
            text_color="#22C55E"
        )

        self.status.grid(
            row=2, column=0,
            sticky="w",
            pady=10
        )

        controls = ctk.CTkFrame(
            dashboard,
            fg_color="transparent"
        )

        controls.grid(
            row=3, column=0,
            sticky="ew",
            pady=10
        )

        self.run_button = ctk.CTkButton(
            controls,
            text="Run Experiment",
            height=42,
            width=180,
            font=("Arial", 14, "bold"),
            command=self.run_experiment
        )

        self.run_button.pack(
            side="left",
            padx=(0, 10)
        )

        ctk.CTkButton(
            controls,
            text="Clear Console",
            height=42,
            fg_color="#334155",
            hover_color="#475569",
            command=self.clear_console
        ).pack(side="left")

        self.export_button = ctk.CTkButton(
            controls,
            text="Export Report",
            height=42,
            fg_color="#166534",
            hover_color="#15803D",
            command=self.export_report
        )

        self.export_button.pack(
            side="left",
            padx=(10, 0)
        )

        self.visualizer = ProcessVisualizer(dashboard)

        self.visualizer.grid(
    row=4,
    column=0,
    sticky="ew",
    pady=10
)

        
        self.progress = ctk.CTkProgressBar(
            dashboard,
            mode="indeterminate"
        )

        self.progress.grid(
            row=5, column=0,
            sticky="ew",
            pady=10
        )

        self.progress.set(0)

        ctk.CTkLabel(
            dashboard,
            text="LIVE DEBUG CONSOLE",
            font=("Arial", 14, "bold"),
            text_color="#94A3B8"
        ).grid(
            row=6, column=0,
            sticky="w",
            pady=(20, 10)
        )

        self.console = ctk.CTkTextbox(
            dashboard,
            font=("Menlo", 13),
            fg_color="#020617",
            text_color="#E2E8F0",
            corner_radius=10,
            state="disabled"
        )

        self.console.grid(
            row=7, column=0,
            sticky="nsew"
        )

        self.console.tag_config(
            "system", foreground="#94A3B8"
        )

        self.console.tag_config(
            "success", foreground="#4ADE80"
        )

        self.console.tag_config(
            "warning", foreground="#FBBF24"
        )

        self.console.tag_config(
            "error", foreground="#F87171"
        )

        self.console.tag_config(
            "sent", foreground="#60A5FA"
        )

        self.console.tag_config(
            "received", foreground="#4ADE80"
        )

        self.console.tag_config(
            "pid", foreground="#22D3EE"
        )

        self.console.tag_config(
            "performance", foreground="#C084FC"
        )

        self.console.tag_config(
            "normal", foreground="#E2E8F0"
        )

        self.performance = PerformanceGraph(dashboard)

        self.performance.grid(
            row=8,
            column=0,
            sticky="ew",
            pady=10
        )

        self.performance.grid_remove()

        self.write_console(
            "[SYSTEM] IPC Studio initialized.\n"
            "[SYSTEM] Select an experiment to begin.\n"
        )


    def select_experiment(self, name):

        if self.running:
            return

        self.selected = name
        self.clear_console()
        self.visualizer.reset(name)

        self.performance.reset()

        if name == "Bottleneck Detection":
            self.performance.grid()
        else:
            self.performance.grid_remove()

        filename, description = EXPERIMENTS[name]

        self.heading.configure(text=name)
        self.description.configure(text=description)

        for key, button in self.nav_buttons.items():

            button.configure(
                fg_color="#2563EB"
                if key == name
                else "transparent"
            )


    
    def write_console(self, message):

        self.console.configure(state="normal")

        for line in message.splitlines(keepends=True):

            if "[ERROR]" in line:
                tag = "error"

            elif "[WARNING]" in line or "[ALERT]" in line:
                tag = "warning"

            elif "[SUCCESS]" in line or "successful" in line.lower():
                tag = "success"

            elif line.startswith("[SYSTEM]"):
                tag = "system"

            elif line.startswith((
                "[SENT]", "Sending:", "[WRITE]"
            )):
                tag = "sent"

            elif line.startswith((
                "[RECEIVED]", "Received:", "[READ]"
            )):
                tag = "received"

            elif "PID:" in line:
                tag = "pid"

            elif any(word in line for word in (
                "Latency:", "Waiting:",
                "Throughput:", "latency:",
                "waiting time:", "execution time:"
            )):
                tag = "performance"

            else:
                tag = "normal"

            self.console.insert("end", line, tag)

        self.console.see("end")
        self.console.configure(state="disabled")




    def clear_console(self):

        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")


    def run_experiment(self):

        if self.running:
            return

        self.running = True
        self.visualizer.reset(self.selected)
        self.performance.reset()

        filename, _ = EXPERIMENTS[self.selected]

        self.clear_console()

        self.status.configure(
            text="● EXPERIMENT RUNNING",
            text_color="#F59E0B"
        )

        self.run_button.configure(state="disabled")

        for button in self.nav_buttons.values():
            button.configure(state="disabled")

        self.progress.configure(mode="indeterminate")
        self.progress.start()

        self.write_console(
            f"[SYSTEM] Running {filename}\n\n"
        )

        worker = threading.Thread(
            target=self.execute_script,
            args=(filename,),
            daemon=True
        )

        worker.start()


    def execute_script(self, filename):

        try:

            with subprocess.Popen(
                [
                    sys.executable,
                    "-u",
                    str(BASE_DIR / filename)
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=BASE_DIR,
                env={
                    **os.environ,
                    "PYTHONUNBUFFERED": "1"
                }
            ) as process:

                for line in process.stdout:
                    self.events.put(("output", line))

                exit_code = process.wait()

            self.events.put(("done", exit_code))

        except Exception as error:

            self.events.put(
                ("output", f"[ERROR] {error}\n")
            )

            self.events.put(("done", None))


    def poll_events(self):

        try:

            while True:

                event, value = self.events.get_nowait()

                if event == "output":

                    self.write_console(value)
                    self.visualizer.process_event(value)

                    if self.selected == "Bottleneck Detection":
                        self.performance.process_event(value)

                elif event == "done":

                    self.finish_experiment(value)

        except queue.Empty:
            pass

        self.after(100, self.poll_events)


    def finish_experiment(self, exit_code):

        self.running = False

        self.progress.stop()
        self.progress.configure(mode="determinate")

        if exit_code == 0:
            self.progress.set(1)
        else:
            self.progress.set(0)

        self.run_button.configure(state="normal")

        for button in self.nav_buttons.values():
            button.configure(state="normal")

        if exit_code == 0:

            self.status.configure(
                text="● EXPERIMENT FINISHED",
                text_color="#22C55E"
            )

            self.write_console(
                "\n[SYSTEM] Script finished (exit code 0).\n"
            )

        else:

            self.status.configure(
                text="● EXECUTION ERROR",
                text_color="#EF4444"
            )

            self.write_console(
                f"\n[ERROR] Exit status: {exit_code}\n"
            )


    def close_app(self):

        if self.running:

            messagebox.showinfo(
                "Experiment Running",
                "Please allow the current experiment to finish."
            )

        else:
            self.destroy()


    def export_report(self):

        if self.running:
            messagebox.showwarning(
                "Experiment Running",
                "Finish the experiment before exporting."
            )
            return

        logs = self.console.get("1.0", "end-1c")

        if not logs.strip():

            messagebox.showwarning(
                "No Data",
                "There are no debugging logs to export."
            )

            return

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        filename = (
            "IPC_" +
            self.selected.replace(" ", "_") +
            "_Report.txt"
        )

        file_path = filedialog.asksaveasfilename(
            title="Export Debugging Report",
            defaultextension=".txt",
            initialfile=filename,
            filetypes=[("Text Files", "*.txt")]
        )

        if not file_path:
            return

        report = (
            "====================================\n"
            "          IPC STUDIO REPORT\n"
            "====================================\n\n"
            f"Generated: {timestamp}\n"
            f"Selected Module: {self.selected}\n\n"
            "========== DEBUGGING LOGS ==========\n\n"
            f"{logs}\n\n"
            "====================================\n"
            "             END OF REPORT\n"
            "====================================\n"
        )

        try:

            with open(
                file_path, "w", encoding="utf-8"
            ) as file:

                file.write(report)

            messagebox.showinfo(
                "Export Successful",
                f"Report saved to:\n{file_path}"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Failed",
                str(error)
            )


    def show_about(self):

        window = ctk.CTkToplevel(self)

        window.title("About IPC Studio")
        window.geometry("500x540")
        window.resizable(False, False)
        window.configure(fg_color="#0B1120")
        window.transient(self)

        ctk.CTkLabel(
            window,
            text="IPC STUDIO",
            font=("Arial", 32, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            window,
            text="Version 1.0.0",
            font=("Arial", 13),
            text_color="#94A3B8"
        ).pack()

        ctk.CTkLabel(
            window,
            text="Inter-Process Communication Debugger",
            font=("Arial", 16),
            text_color="#E2E8F0"
        ).pack(pady=15)

        ctk.CTkFrame(
            window,
            height=2,
            fg_color="#334155"
        ).pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            window,
            text="DEVELOPED BY",
            font=("Arial", 12, "bold"),
            text_color="#94A3B8"
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            window,
            text="Campborn Huembi",
            font=("Arial", 22, "bold"),
            text_color="#FFFFFF"
        ).pack()

        ctk.CTkLabel(
            window,
            text="B.Tech Computer Science and Engineering\n"
                 "Lovely Professional University",
            font=("Arial", 14),
            text_color="#CBD5E1"
        ).pack(pady=10)

        ctk.CTkFrame(
            window,
            height=2,
            fg_color="#334155"
        ).pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            window,
            text="TECHNOLOGY STACK",
            font=("Arial", 12, "bold"),
            text_color="#94A3B8"
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            window,
            text="Python | CustomTkinter | NetworkX\n"
                 "Matplotlib | Multiprocessing",
            font=("Arial", 14),
            text_color="#60A5FA"
        ).pack(pady=5)

        ctk.CTkLabel(
            window,
            text="Operating Systems Academic Project - 2026",
            font=("Arial", 12),
            text_color="#94A3B8"
        ).pack(pady=15)

        ctk.CTkButton(
            window,
            text="Close",
            width=150,
            height=35,
            fg_color="#2563EB",
            command=window.destroy
        ).pack(pady=10)



    def show_help(self):

        window = ctk.CTkToplevel(self)
        window.title("IPC Studio - User Guide")
        window.geometry("700x650")
        window.minsize(500, 400)
        window.configure(fg_color="#0B1120")
        window.transient(self)

        ctk.CTkLabel(
            window,
            text="IPC STUDIO USER GUIDE",
            font=("Arial", 26, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            window,
            text="Learn, visualize and debug IPC mechanisms",
            font=("Arial", 14),
            text_color="#94A3B8"
        ).pack(pady=(0, 15))

        content = ctk.CTkScrollableFrame(
            window,
            fg_color="#111827",
            corner_radius=12
        )

        content.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        guides = [

            (
                "GETTING STARTED",
                "Select an experiment from the sidebar "
                "and click Run Experiment. Observe the "
                "process visualization, debugging console "
                "and experiment results."
            ),

            (
                "01 | PIPE COMMUNICATION",
                "Demonstrates one-way communication "
                "between two independent processes.\n\n"
                "Expected result: One message sent and "
                "one message received successfully."
            ),

            (
                "02 | MESSAGE QUEUE",
                "Demonstrates producer-consumer "
                "communication using a message queue.\n\n"
                "Expected result: Five messages sent "
                "and five messages received."
            ),

            (
                "03 | SHARED MEMORY",
                "Demonstrates how independent processes "
                "access a common memory region.\n\n"
                "Expected result: The reader retrieves "
                "the data written by the writer."
            ),

            (
                "04 | RACE CONDITION",
                "Demonstrates concurrent access to a "
                "shared counter.\n\n"
                "Without lock: Counter = 11.\n"
                "With lock: Counter = 12.\n\n"
                "The lock prevents lost updates."
            ),

            (
                "05 | DEADLOCK DETECTION",
                "Demonstrates circular waiting between "
                "two processes competing for resources.\n\n"
                "Expected result: A circular dependency "
                "warning and a deadlock condition alert. "
                "Timeouts prevent indefinite blocking."
            ),

            (
                "06 | BOTTLENECK DETECTION",
                "Demonstrates queue congestion when "
                "a producer is faster than a consumer.\n\n"
                "Observe latency, waiting time, throughput "
                "and communication performance graphs."
            ),

            (
                "UNDERSTANDING CONSOLE COLOURS",
                "Blue: Outgoing data.\n"
                "Green: Received data or success.\n"
                "Yellow: Warnings and congestion.\n"
                "Red: Errors and deadlock alerts.\n"
                "Cyan: Process identification numbers.\n"
                "Purple: Performance measurements."
            ),

            (
                "EXPORTING REPORTS",
                "After completing an experiment, click "
                "Export Report to save the debugging "
                "logs as a text file."
            )
        ]

        for heading, description in guides:

            section = ctk.CTkFrame(
                content,
                fg_color="#1E293B",
                corner_radius=10
            )

            section.pack(
                fill="x",
                padx=10,
                pady=8
            )

            ctk.CTkLabel(
                section,
                text=heading,
                font=("Arial", 15, "bold"),
                text_color="#60A5FA",
                anchor="w"
            ).pack(
                fill="x",
                padx=15,
                pady=(12, 5)
            )

            ctk.CTkLabel(
                section,
                text=description,
                font=("Arial", 13),
                text_color="#CBD5E1",
                justify="left",
                anchor="w",
                wraplength=410
            ).pack(
                fill="x",
                padx=15,
                pady=(0, 15)
            )

        ctk.CTkButton(
            window,
            text="Close",
            width=150,
            height=35,
            fg_color="#2563EB",
            command=window.destroy
        ).pack(pady=15)
