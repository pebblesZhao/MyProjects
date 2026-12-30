import tkinter as tk

def show_large_popup(text):
    popup = tk.Toplevel()
    popup.title("Message")
    popup.geometry("2000x1000")  # width x height
    label = tk.Label(popup, text=text, wraplength=560, justify="left", font=("Arial", 50))
    label.pack(padx=10, pady=10)
    tk.Button(popup, text="Close", command=popup.destroy).pack()


def warn():
    root = tk.Tk()
    root.withdraw()
    show_large_popup("WARNING: YOU HAVE BEEN DISTRACTED FOR TOO LONG", )
    root.mainloop()   

