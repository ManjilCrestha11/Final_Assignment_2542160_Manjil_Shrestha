
import tkinter as tk
from tkinter import messagebox

from database import get_user, register_user, register_driver


# SajiloRide Premium Theme
BG = "#101D2B"
CARD = "#1C2D40"
INPUT = "#263B50"
AMBER = "#F4B942"
MINT = "#54C6A5"
WHITE = "#F4F7FA"
MUTED = "#A9B7C7"

FONT = "Segoe UI"


def clear_page(root):
    for widget in root.winfo_children():
        widget.destroy()


def make_label(parent, text, size=10, color=WHITE, bold=False):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, size, "bold" if bold else "normal"),
        bg=CARD,
        fg=color
    )


def make_entry(parent, show=None):
    entry = tk.Entry(
        parent,
        font=(FONT, 11),
        bg=INPUT,
        fg=WHITE,
        insertbackground=WHITE,
        relief="flat",
        bd=0,
        show=show
    )
    entry.pack(fill="x", ipady=10, pady=(5, 12))
    return entry


def make_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=(FONT, 11, "bold"),
        bg=AMBER,
        fg=BG,
        activebackground=MINT,
        activeforeground=BG,
        relief="flat",
        bd=0,
        cursor="hand2",
        pady=12
    )


def show_login(root, on_login):
    clear_page(root)
    root.configure(bg=BG)

    container = tk.Frame(root, bg=BG)
    container.pack(expand=True, fill="both")

    card = tk.Frame(
        container,
        bg=CARD,
        padx=65,
        pady=30,
        width=520
    )
    card.place(relx=0.5, rely=0.5, anchor="center")

    make_label(card, "SajiloRide.", 32, AMBER, True).pack(pady=(0, 3))

    make_label(
        card, "YOUR JOURNEY, YOUR WAY", 9, MINT, True
    ).pack(pady=(0, 12))

    make_label(
        card, "Welcome back!", 20, WHITE, True
    ).pack(pady=(5, 4))

    make_label(
        card, "Sign in to continue your journey", 10, MUTED
    ).pack(pady=(0, 18))

    make_label(card, "Username", 10, WHITE, True).pack(anchor="w")
    username_entry = make_entry(card)

    make_label(card, "Password", 10, WHITE, True).pack(anchor="w")
    password_entry = make_entry(card, show="*")

    show_password = tk.BooleanVar(value=False)

    def toggle_password():
        password_entry.config(
            show="" if show_password.get() else "*"
        )

    tk.Checkbutton(
        card,
        text="Show password",
        variable=show_password,
        command=toggle_password,
        bg=CARD,
        fg=MUTED,
        activebackground=CARD,
        activeforeground=WHITE,
        selectcolor=INPUT,
        font=(FONT, 9)
    ).pack(anchor="w", pady=(0, 14))

    make_label(
        card, "Select account type", 10, WHITE, True
    ).pack(anchor="w")

    selected_role = tk.StringVar(value="customer")

    role_frame = tk.Frame(card, bg=CARD)
    role_frame.pack(fill="x", pady=(10, 18))

    roles = [
        ("Customer", "customer"),
        ("Driver", "driver"),
        ("Admin", "admin")
    ]

    for label, value in roles:
        tk.Radiobutton(
            role_frame,
            text=label,
            variable=selected_role,
            value=value,
            bg=CARD,
            fg=WHITE,
            activebackground=CARD,
            activeforeground=AMBER,
            selectcolor=INPUT,
            font=(FONT, 10)
        ).pack(side="left", padx=(0, 18))

    def login():
        username = username_entry.get().strip()
        password = password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your username and password."
            )
            return

        result = get_user(username, password)

        if result is None:
            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password."
            )
            return

        if result[7].lower() != selected_role.get():
            messagebox.showerror(
                "Account Type Error",
                "Please select the correct account type."
            )
            return

        on_login(result)

    make_button(card, "SIGN IN", login).pack(
        fill="x", pady=(0, 15)
    )

    make_label(
        card, "Don't have an account?", 9, MUTED
    ).pack(pady=(2, 5))

    tk.Button(
        card,
        text="Create Customer Account",
        command=lambda: show_register(root, on_login, "customer"),
        font=(FONT, 10, "bold"),
        bg=CARD,
        fg=MINT,
        activebackground=CARD,
        activeforeground=AMBER,
        relief="flat",
        bd=0,
        cursor="hand2"
    ).pack()

    tk.Button(
        card,
        text="Register as Driver",
        command=lambda: show_register(root, on_login, "driver"),
        font=(FONT, 10, "bold"),
        bg=CARD,
        fg=MINT,
        activebackground=CARD,
        activeforeground=AMBER,
        relief="flat",
        bd=0,
        cursor="hand2"
    ).pack(pady=(5, 0))

    make_label(
        card, "SajiloRide Taxi Booking System", 8, MUTED
    ).pack(pady=(15, 0))

    username_entry.focus_set()


def show_register(root, on_login, account_type="customer"):
    clear_page(root)
    root.configure(bg=BG)

    container = tk.Frame(root, bg=BG)
    container.pack(expand=True, fill="both")

    canvas = tk.Canvas(
        container,
        bg=BG,
        highlightthickness=0
    )

    scrollbar = tk.Scrollbar(
        container,
        orient="vertical",
        command=canvas.yview
    )

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    # Enable mouse-wheel scrolling.
    def scroll_page(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def enable_scroll(event):
        canvas.bind_all("<MouseWheel>", scroll_page)

    def disable_scroll(event):
        canvas.unbind_all("<MouseWheel>")

    canvas.bind("<Enter>", enable_scroll)
    canvas.bind("<Leave>", disable_scroll)

    card = tk.Frame(
        canvas,
        bg=CARD,
        padx=65,
        pady=25,
        width=560
    )

    window_id = canvas.create_window(
        (0, 15),
        window=card,
        anchor="n"
    )

    def update_scroll(event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def resize_card(event):
        canvas.itemconfigure(
            window_id,
            width=min(event.width - 30, 560)
        )
        canvas.coords(window_id, event.width / 2, 15)

    card.bind("<Configure>", update_scroll)
    canvas.bind("<Configure>", resize_card)

    if account_type == "driver":
        heading = "DRIVER REGISTRATION"
        description = "Register your driver account and vehicle."
    else:
        heading = "CUSTOMER REGISTRATION"
        description = "Join SajiloRide and book your next ride."

    make_label(card, "SajiloRide.", 29, AMBER, True).pack(pady=(0, 4))

    make_label(
        card, heading, 10, MINT, True
    ).pack(pady=(0, 12))

    make_label(
        card, description, 10, MUTED
    ).pack(pady=(0, 15))

    fields = {}

    field_names = [
        "Full Name",
        "Address",
        "Phone Number",
        "Email",
        "Username",
        "Password"
    ]

    if account_type == "driver":
        field_names.extend([
            "Vehicle Type",
            "Vehicle Number",
            "Driving Licence Number"
        ])

    for field in field_names:
        make_label(card, field, 9, WHITE, True).pack(anchor="w")

        if field == "Password":
            fields[field] = make_entry(card, show="*")
        else:
            fields[field] = make_entry(card)

    def create_account():
        values = {
            field: fields[field].get().strip()
            for field in field_names
        }

        if not all(values.values()):
            messagebox.showwarning(
                "Missing Information",
                "Please complete all the fields."
            )
            return

        if len(values["Password"]) < 4:
            messagebox.showwarning(
                "Weak Password",
                "Please use a password with at least 4 characters."
            )
            return

        if account_type == "driver":
            success = register_driver(
                values["Full Name"],
                values["Address"],
                values["Phone Number"],
                values["Email"],
                values["Username"],
                values["Password"],
                values["Vehicle Type"],
                values["Vehicle Number"],
                values["Driving Licence Number"]
            )
        else:
            success = register_user(
                values["Full Name"],
                values["Address"],
                values["Phone Number"],
                values["Email"],
                values["Username"],
                values["Password"]
            )

        if success:
            messagebox.showinfo(
                "Account Created",
                "Your SajiloRide account has been created successfully!"
            )
            show_login(root, on_login)
        else:
            messagebox.showerror(
                "Registration Failed",
                "That username may already exist. Please try another."
            )

    make_button(
        card, "CREATE ACCOUNT", create_account
    ).pack(fill="x", pady=(8, 12))

    tk.Button(
        card,
        text="Back to Login",
        command=lambda: show_login(root, on_login),
        font=(FONT, 10, "bold"),
        bg=CARD,
        fg=MINT,
        activebackground=CARD,
        activeforeground=AMBER,
        relief="flat",
        bd=0,
        cursor="hand2"
    ).pack(pady=(0, 5))
