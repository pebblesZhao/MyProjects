"""
All made by Chatgpt
I do not know ho Tkinter works
"""


import tkinter as tk
import time

root = tk.Tk()
root.withdraw()


def warn():
    popup = tk.Toplevel(root)
    popup.title("Warning")
    popup.geometry("1000x500")

    tk.Label(
        popup,
        text="WARNING: YOU HAVE BEEN DISTRACTED FOR TOO LONG",
        font=("Arial", 30),
        wraplength=900
    ).pack(padx=10, pady=30)

    tk.Button(
        popup,
        text="Close",
        command=popup.destroy
    ).pack()


def lock(duration=300):

    popup = tk.Toplevel(root)
    popup.title("Productivity Reminder")
    popup.attributes("-fullscreen", True)
    popup.configure(bg="#202020")

    start_time = time.monotonic()
    after_id = None

    tk.Label(
        popup,
        text="Time for a reset.",
        font=("Arial", 32, "bold"),
        fg="white",
        bg="#202020"
    ).pack(pady=(150, 30))

    tk.Label(
        popup,
        text=(
            "You've spent a significant amount of time "
            "on an unproductive activity.\n"
            "Take a moment to reconsider what you'd like to do next."
        ),
        font=("Arial", 16),
        fg="white",
        bg="#202020",
        justify="center"
    ).pack(pady=20)

    timer_label = tk.Label(
        popup,
        text="",
        font=("Arial", 24),
        fg="white",
        bg="#202020"
    )
    timer_label.pack(pady=30)

    def close():
        nonlocal after_id

        if after_id is not None:
            popup.after_cancel(after_id)
            after_id = None

        popup.destroy()

    tk.Button(
        popup,
        text="Dismiss reminder",
        font=("Arial", 14),
        command=close
    ).pack(pady=20)

    def update_timer():
        nonlocal after_id

        elapsed = time.monotonic() - start_time
        remaining = max(0, duration - elapsed)

        minutes = int(remaining // 60)
        seconds = int(remaining % 60)

        timer_label.config(
            text=f"Time remaining: {minutes:02}:{seconds:02}"
        )

        if remaining <= 0:
            close()
        else:
            after_id = popup.after(1000, update_timer)

    update_timer()


def update():
    """Process pending Tkinter events."""
    root.update()


def close():
    root.destroy()
