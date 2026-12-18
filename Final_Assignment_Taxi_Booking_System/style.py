
import tkinter as tk
from tkinter import ttk

# SajiloRide Premium Theme
DARK = "#F4F7FA"
YELLOW = "#F4B942"
WHITE = "#1C2D40"
BACKGROUND = "#101D2B"
GREY = "#A9B7C7"
BLUE = "#54C6A5"

def clear_window(root):
    for widget in root.winfo_children():
        widget.destroy()


def create_header(root, title):
    header = tk.Frame(root, bg=WHITE, height=80)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="SajiloRide.",
        font=("Arial", 25, "bold"),
        fg=YELLOW,
        bg=WHITE
    ).pack(side="left", padx=30, pady=18)

    tk.Label(
        header,
        text=title,
        font=("Arial", 14, "bold"),
        fg=DARK,
        bg=WHITE
    ).pack(side="right", padx=30)


def create_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=("Arial", 10, "bold"),
        bg=YELLOW,
        fg=BACKGROUND,
        activebackground="#E5A92E",
        activeforeground=BACKGROUND,
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=10,
        bd=0
    )


def create_entry(parent, label, show=None):
    tk.Label(
        parent,
        text=label,
        font=("Arial", 10, "bold"),
        bg=WHITE,
        fg=DARK
    ).pack(anchor="w", pady=(10, 4))

    entry = tk.Entry(
        parent,
        font=("Arial", 11),
        width=35,
        show=show,
        bg="#263B50",
        fg=DARK,
        insertbackground=DARK,
        relief="flat",
        bd=0
    )
    entry.pack(ipady=9, fill="x")
    return entry


def setup_style():
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=WHITE,
        foreground=DARK,
        fieldbackground=WHITE,
        rowheight=34,
        font=("Arial", 10),
        borderwidth=0
    )

    style.configure(
        "Treeview.Heading",
        background="#263B50",
        foreground=YELLOW,
        font=("Arial", 10, "bold"),
        relief="flat"
    )

    style.map(
        "Treeview",
        background=[("selected", "#34516C")],
        foreground=[("selected", "#FFFFFF")]
    )

    style.configure(
        "TCombobox",
        fieldbackground="#263B50",
        background=YELLOW,
        foreground=DARK,
        padding=7
    )
