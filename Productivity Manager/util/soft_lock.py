import tkinter as tk
import time


def lock(duration=300):

    root = tk.Tk()
    root.title("Productivity Reminder")
    root.attributes("-fullscreen", True)
    root.configure(bg="#202020")

    start_time = time.monotonic()

    # Title
    tk.Label(
        root,
        text="Time for a reset.",
        font=("Arial", 32, "bold"),
        fg="white",
        bg="#202020"
    ).pack(pady=(150, 30))

    # Message
    tk.Label(
        root,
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

    # Countdown
    timer_label = tk.Label(
        root,
        text="",
        font=("Arial", 24),
        fg="white",
        bg="#202020"
    )
    timer_label.pack(pady=30)

    # Emergency dismissal
    tk.Button(
        root,
        text="Dismiss reminder",
        font=("Arial", 14),
        command=root.destroy
    ).pack(pady=20)

    def update_timer():
        elapsed = time.monotonic() - start_time
        remaining = max(0, duration - elapsed)

        minutes = int(remaining // 60)
        seconds = int(remaining % 60)

        timer_label.config(
            text=f"Time remaining: {minutes:02}:{seconds:02}"
        )

        if remaining <= 0:
            root.destroy()
        else:
            root.after(1000, update_timer)

    update_timer()
    root.mainloop()