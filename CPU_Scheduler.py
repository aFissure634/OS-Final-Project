import tkinter as tk
from tkinter import ttk, messagebox

# -----------------------------
# Scheduler Algorithms
# -----------------------------

def fcfs(processes):
    # Sort by arrival time
    processes.sort(key=lambda p: p["arrival"])

    current_time = 0
    results = []
    gantt = []

    for process in processes:
        # If CPU is idle, jump to arrival time
        if current_time < process["arrival"]:
            current_time = process["arrival"]

        start_time = current_time
        finish_time = start_time + process["burst"]

        waiting_time = start_time - process["arrival"]
        turnaround_time = finish_time - process["arrival"]

        results.append({
            "id": process["id"],
            "arrival": process["arrival"],
            "burst": process["burst"],
            "start": start_time,
            "finish": finish_time,
            "waiting": waiting_time,
            "turnaround": turnaround_time
        })

        gantt.append((process["id"], start_time, finish_time))

        current_time = finish_time

    return results, gantt


def sjf(processes):
    n = len(processes)

    completed = []
    ready = []
    current = 0

    procs = sorted(processes, key=lambda x: x["arrival"])
    i = 0

    gantt = []

    while len(completed) < n:

        while i < n and procs[i]["arrival"] <= current:
            ready.append(procs[i])
            i += 1

        if not ready:
            current = procs[i]["arrival"]
            continue

        ready.sort(key=lambda x: (x["burst"], x["arrival"]))

        p = ready.pop(0)

        start = current
        finish = start + p["burst"]

        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]

        gantt.append((p["id"], start, finish))

        completed.append({
            **p,
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround
        })

        current = finish

    return completed, gantt


def priority_sched(processes):
    n = len(processes)

    completed = []
    ready = []

    procs = sorted(processes, key=lambda x: x["arrival"])

    current = 0
    i = 0

    gantt = []

    while len(completed) < n:

        while i < n and procs[i]["arrival"] <= current:
            ready.append(procs[i])
            i += 1

        if not ready:
            current = procs[i]["arrival"]
            continue

        ready.sort(key=lambda x: (x["priority"], x["arrival"]))

        p = ready.pop(0)

        start = current
        finish = start + p["burst"]

        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]

        gantt.append((p["id"], start, finish))

        completed.append({
            **p,
            "start": start,
            "finish": finish,
            "waiting": waiting,
            "turnaround": turnaround
        })

        current = finish

    return completed, gantt


def round_robin(processes, quantum):
    procs = sorted(processes, key=lambda x: x["arrival"])

    n = len(procs)

    remaining = {}
    finish = {}

    for p in procs:
        remaining[p["id"]] = p["burst"]

    queue = []

    current = 0
    i = 0

    gantt = []

    while queue or i < n:

        while i < n and procs[i]["arrival"] <= current:
            queue.append(procs[i])
            i += 1

        if not queue:
            current = procs[i]["arrival"]
            continue

        p = queue.pop(0)

        run = min(quantum, remaining[p["id"]])

        start = current
        current += run
        end = current

        gantt.append((p["id"], start, end))

        remaining[p["id"]] -= run

        while i < n and procs[i]["arrival"] <= current:
            queue.append(procs[i])
            i += 1

        if remaining[p["id"]] > 0:
            queue.append(p)
        else:
            finish[p["id"]] = current

    results = []

    for p in procs:
        tat = finish[p["id"]] - p["arrival"]
        wt = tat - p["burst"]

        results.append({
            **p,
            "finish": finish[p["id"]],
            "waiting": wt,
            "turnaround": tat
        })

    return results, gantt


# -----------------------------
# GUI
# -----------------------------

root = tk.Tk()
root.title("CPU Scheduling Simulator")
root.geometry("1100x700")

processes = []


# Input Frame
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Process ID").grid(row=0, column=0)
tk.Label(frame, text="Arrival").grid(row=0, column=1)
tk.Label(frame, text="Burst").grid(row=0, column=2)
tk.Label(frame, text="Priority").grid(row=0, column=3)

pid_entry = tk.Entry(frame, width=10)
arrival_entry = tk.Entry(frame, width=10)
burst_entry = tk.Entry(frame, width=10)
priority_entry = tk.Entry(frame, width=10)

pid_entry.grid(row=1, column=0)
arrival_entry.grid(row=1, column=1)
burst_entry.grid(row=1, column=2)
priority_entry.grid(row=1, column=3)


def add_process():
    try:
        processes.append({
            "id": pid_entry.get(),
            "arrival": int(arrival_entry.get()),
            "burst": int(burst_entry.get()),
            "priority": int(priority_entry.get())
        })

        tree.insert(
            "",
            tk.END,
            values=(
                pid_entry.get(),
                arrival_entry.get(),
                burst_entry.get(),
                priority_entry.get(),
            ),
        )

        pid_entry.delete(0, tk.END)
        arrival_entry.delete(0, tk.END)
        burst_entry.delete(0, tk.END)
        priority_entry.delete(0, tk.END)

    except:
        messagebox.showerror("Error", "Invalid input")


tk.Button(frame, text="Add Process", command=add_process).grid(
    row=1, column=4, padx=10
)

columns = ("PID", "Arrival", "Burst", "Priority")

tree = ttk.Treeview(root, columns=columns, show="headings", height=6)

for c in columns:
    tree.heading(c, text=c)
    tree.column(c, width=120)

tree.pack()


control = tk.Frame(root)
control.pack(pady=10)

algo = tk.StringVar(value="FCFS")

ttk.Combobox(
    control,
    textvariable=algo,
    values=[
        "FCFS",
        "SJF",
        "Round Robin",
        "Priority",
    ],
    width=20,
).grid(row=0, column=0)

tk.Label(control, text="Quantum").grid(row=0, column=1)

quantum_entry = tk.Entry(control, width=8)
quantum_entry.insert(0, "2")
quantum_entry.grid(row=0, column=2)


result_box = tk.Text(root, height=15, width=120)
result_box.pack(pady=10)

canvas = tk.Canvas(root, width=1000, height=120, bg="white")
canvas.pack()


def draw_gantt(gantt):
    canvas.delete("all")

    if not gantt:
        return

    scale = 40

    y1 = 40
    y2 = 80

    for pid, start, end in gantt:

        x1 = 20 + start * scale
        x2 = 20 + end * scale

        canvas.create_rectangle(x1, y1, x2, y2)

        canvas.create_text(
            (x1 + x2) / 2,
            60,
            text=pid,
        )

        canvas.create_text(
            x1,
            90,
            text=str(start),
        )

    canvas.create_text(
        20 + gantt[-1][2] * scale,
        90,
        text=str(gantt[-1][2]),
    )


def run_scheduler():

    if len(processes) == 0:
        messagebox.showerror("Error", "No processes added")
        return

    selected = algo.get()

    if selected == "FCFS":
        result, gantt = fcfs(processes)

    elif selected == "SJF":
        result, gantt = sjf(processes)

    elif selected == "Priority":
        result, gantt = priority_sched(processes)

    else:
        try:
            q = int(quantum_entry.get())
        except:
            messagebox.showerror("Error", "Invalid quantum")
            return

        result, gantt = round_robin(processes, q)

    result_box.delete("1.0", tk.END)

    result_box.insert(
        tk.END,
        f"{'PID':<8}{'WT':<10}{'TAT':<10}\n",
    )

    total_wt = 0
    total_tat = 0

    execution = []

    for r in result:
        total_wt += r["waiting"]
        total_tat += r["turnaround"]

    for g in gantt:
        execution.append(g[0])

    result_box.insert(
        tk.END,
        "\nExecution Order:\n"
        + " -> ".join(execution)
        + "\n\n"
    )

    for r in result:
        result_box.insert(
            tk.END,
            f"{r['id']:<8}"
            f"{r['waiting']:<10}"
            f"{r['turnaround']:<10}\n",
        )

    avg_wt = total_wt / len(result)
    avg_tat = total_tat / len(result)

    result_box.insert(
        tk.END,
        f"\nAverage Waiting Time: {avg_wt:.2f}\n",
    )

    result_box.insert(
        tk.END,
        f"Average Turnaround Time: {avg_tat:.2f}\n",
    )

    draw_gantt(gantt)


tk.Button(
    control,
    text="Run Simulation",
    command=run_scheduler,
).grid(row=0, column=3, padx=20)

root.mainloop()
