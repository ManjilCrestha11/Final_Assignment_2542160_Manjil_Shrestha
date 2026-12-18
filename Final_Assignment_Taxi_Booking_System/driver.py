
import tkinter as tk
from tkinter import ttk, messagebox

from database import (
    get_available_bookings,
    get_driver_bookings,
    accept_ride,
    reject_ride
)

from style import (
    DARK, WHITE, BACKGROUND, GREY,
    clear_window, create_header, create_button
)


BLUE = "#2878C8"
YELLOW = "#F4B942"
GREEN = "#35A879"
RED = "#D9534F"
CARD = "#FFFFFF"


def driver_dashboard(root, username, logout_callback):

    clear_window(root)
    root.title("SajiloRide - Driver Dashboard")
    root.configure(bg=BACKGROUND)
    root.minsize(1000, 700)

    create_header(root, "DRIVER OPERATIONS DASHBOARD")

    # Main layout
    main = tk.Frame(root, bg=BACKGROUND)
    main.pack(fill="both", expand=True)

    # Left navigation sidebar
    sidebar = tk.Frame(main, bg="#1C2D40", width=220)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="SAJILORIDE",
        font=("Arial", 19, "bold"),
        bg="#1C2D40",
        fg=YELLOW
    ).pack(anchor="w", padx=20, pady=(25, 5))

    tk.Label(
        sidebar,
        text="DRIVER PANEL",
        font=("Arial", 9, "bold"),
        bg="#1C2D40",
        fg="#A9B7C7"
    ).pack(anchor="w", padx=20, pady=(0, 25))

    # Right content area
    content = tk.Frame(main, bg=BACKGROUND, padx=20, pady=15)
    content.pack(side="right", fill="both", expand=True)

    page_title = tk.Label(
        content,
        text="Dashboard Overview",
        font=("Arial", 21, "bold"),
        bg=BACKGROUND,
        fg=DARK
    )
    page_title.pack(anchor="w", pady=(0, 15))

    # Table styling
    style = ttk.Style()
    style.configure(
        "Driver.Treeview",
        background=WHITE,
        foreground=DARK,
        fieldbackground=WHITE,
        rowheight=32,
        font=("Arial", 10)
    )
    style.configure(
        "Driver.Treeview.Heading",
        background="#263B50",
        foreground=YELLOW,
        font=("Arial", 10, "bold")
    )
    style.map(
        "Driver.Treeview",
        background=[("selected", "#34516C")],
        foreground=[("selected", "white")]
    )

    # Frames for different pages
    pages = {}

    for name in [
        "Dashboard Overview",
        "Available Ride Requests",
        "Assigned Trips & Rides",
        "Earnings & Payments",
        "My Taxi & Vehicle",
        "Driver Profile & Security"
    ]:
        frame = tk.Frame(content, bg=BACKGROUND)
        pages[name] = frame

    def show_page(name):

        for frame in pages.values():
            frame.pack_forget()

        pages[name].pack(fill="both", expand=True)
        page_title.config(text=name)

        if name == "Dashboard Overview":
            refresh_dashboard()
        elif name == "Available Ride Requests":
            refresh_available()
        elif name == "Assigned Trips & Rides":
            refresh_assigned()
        elif name == "Earnings & Payments":
            refresh_earnings()

    # Sidebar navigation buttons
    def navigation_button(name):
        tk.Button(
            sidebar,
            text=name,
            command=lambda: show_page(name),
            font=("Arial", 10, "bold"),
            bg="#1C2D40",
            fg="white",
            activebackground=BLUE,
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=20,
            pady=13,
            cursor="hand2"
        ).pack(fill="x", pady=2)

    navigation_button("Dashboard Overview")
    navigation_button("Available Ride Requests")
    navigation_button("Assigned Trips & Rides")
    navigation_button("Earnings & Payments")
    navigation_button("My Taxi & Vehicle")
    navigation_button("Driver Profile & Security")

    tk.Label(
        sidebar,
        text=f"Logged in as:\n{username}",
        font=("Arial", 9),
        bg="#1C2D40",
        fg="#A9B7C7",
        justify="left"
    ).pack(side="bottom", anchor="w", padx=20, pady=15)

    tk.Button(
        sidebar,
        text="SIGN OUT",
        command=logout_callback,
        font=("Arial", 10, "bold"),
        bg=RED,
        fg="white",
        activebackground="#B83E3A",
        relief="flat",
        cursor="hand2",
        pady=12
    ).pack(side="bottom", fill="x", padx=10, pady=5)

    # Helper function to get driver rides
    def get_rides():
        return get_driver_bookings(username)

    # Create statistic cards
    stats_frame = tk.Frame(
        pages["Dashboard Overview"],
        bg=BACKGROUND
    )
    stats_frame.pack(fill="x", pady=10)

    stat_values = {}

    def create_stat_card(title, color):

        card = tk.Frame(
            stats_frame,
            bg=CARD,
            padx=15,
            pady=15,
            highlightbackground=color,
            highlightthickness=2
        )
        card.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            bg=CARD,
            fg="#526274"
        ).pack(anchor="w")

        value = tk.Label(
            card,
            text="0",
            font=("Arial", 23, "bold"),
            bg=CARD,
            fg=DARK
        )
        value.pack(anchor="w", pady=(8, 3))

        stat_values[title] = value

    create_stat_card("ASSIGNED TRIPS", BLUE)
    create_stat_card("PENDING ACCEPTANCE", YELLOW)
    create_stat_card("ACTIVE RIDES", BLUE)
    create_stat_card("COMPLETED EARNINGS", GREEN)

    # Recent assigned rides
    tk.Label(
        pages["Dashboard Overview"],
        text="RECENT ASSIGNED TRIPS",
        font=("Arial", 14, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(anchor="w", pady=(20, 8))

    recent_columns = (
        "ID", "Customer", "Pickup",
        "Destination", "Fare", "Status"
    )

    recent_table = ttk.Treeview(
        pages["Dashboard Overview"],
        columns=recent_columns,
        show="headings",
        height=8,
        style="Driver.Treeview"
    )

    for column in recent_columns:
        recent_table.heading(column, text=column)
        recent_table.column(column, width=120, anchor="center")

    recent_table.column("Pickup", width=170)
    recent_table.column("Destination", width=170)

    recent_table.pack(fill="both", expand=True)

    # Available ride requests page
    available_page = pages["Available Ride Requests"]

    tk.Label(
        available_page,
        text="Select a ride request to accept or reject.",
        bg=BACKGROUND,
        fg=GREY,
        font=("Arial", 10)
    ).pack(anchor="w", pady=(0, 10))

    available_columns = (
        "ID", "Customer", "Pickup", "Destination",
        "Date", "Time", "Distance", "Fare", "Payment"
    )

    available_table = ttk.Treeview(
        available_page,
        columns=available_columns,
        show="headings",
        height=12,
        style="Driver.Treeview"
    )

    for column in available_columns:
        available_table.heading(column, text=column)
        available_table.column(column, width=100, anchor="center")

    available_table.column("ID", width=45)
    available_table.column("Pickup", width=145)
    available_table.column("Destination", width=145)

    available_table.pack(fill="both", expand=True)

    # Assigned rides page
    assigned_page = pages["Assigned Trips & Rides"]

    assigned_search = tk.StringVar()
    assigned_status = tk.StringVar(value="All")

    filter_frame = tk.Frame(assigned_page, bg=BACKGROUND)
    filter_frame.pack(fill="x", pady=(0, 10))

    tk.Label(
        filter_frame,
        text="Search:",
        bg=BACKGROUND,
        fg=DARK
    ).pack(side="left")

    search_entry = tk.Entry(
        filter_frame,
        textvariable=assigned_search,
        font=("Arial", 10),
        width=22
    )
    search_entry.pack(side="left", padx=8)

    tk.Label(
        filter_frame,
        text="Status:",
        bg=BACKGROUND,
        fg=DARK
    ).pack(side="left", padx=(10, 3))

    status_filter = ttk.Combobox(
        filter_frame,
        textvariable=assigned_status,
        values=["All", "Accepted", "Completed", "Searching"],
        state="readonly",
        width=15
    )
    status_filter.pack(side="left")

    assigned_columns = (
        "ID", "Customer", "Pickup", "Destination",
        "Date", "Time", "Fare", "Status"
    )

    assigned_table = ttk.Treeview(
        assigned_page,
        columns=assigned_columns,
        show="headings",
        height=12,
        style="Driver.Treeview"
    )

    for column in assigned_columns:
        assigned_table.heading(column, text=column)
        assigned_table.column(column, width=115, anchor="center")

    assigned_table.column("Pickup", width=150)
    assigned_table.column("Destination", width=150)

    assigned_table.pack(fill="both", expand=True)

    # Earnings page
    earnings_page = pages["Earnings & Payments"]

    earnings_total = tk.Label(
        earnings_page,
        text="Total Completed Earnings: NPR 0",
        font=("Arial", 20, "bold"),
        bg=BACKGROUND,
        fg=GREEN
    )
    earnings_total.pack(anchor="w", pady=15)

    earnings_table = ttk.Treeview(
        earnings_page,
        columns=("ID", "Customer", "Fare", "Status"),
        show="headings",
        height=12,
        style="Driver.Treeview"
    )

    for column in ("ID", "Customer", "Fare", "Status"):
        earnings_table.heading(column, text=column)
        earnings_table.column(column, width=150, anchor="center")

    earnings_table.pack(fill="both", expand=True)

    # Vehicle page
    vehicle_page = pages["My Taxi & Vehicle"]

    tk.Label(
        vehicle_page,
        text="Vehicle Information",
        font=("Arial", 16, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(anchor="w", pady=15)

    tk.Label(
        vehicle_page,
        text="Vehicle and licence details are not currently stored\n"
             "in the existing database.",
        font=("Arial", 11),
        bg=BACKGROUND,
        fg=GREY,
        justify="left"
    ).pack(anchor="w")

    # Profile page
    profile_page = pages["Driver Profile & Security"]

    tk.Label(
        profile_page,
        text="Driver Account",
        font=("Arial", 16, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(anchor="w", pady=15)

    tk.Label(
        profile_page,
        text=f"Username: {username}\nAccount type: Driver",
        font=("Arial", 12),
        bg=BACKGROUND,
        fg=DARK,
        justify="left"
    ).pack(anchor="w")

    # Refresh available rides
    def refresh_available():

        available_table.delete(*available_table.get_children())

        for ride in get_available_bookings(username):

            booking_id, customer, pickup, dropoff, date, time, distance, fare, payment = ride

            available_table.insert(
                "",
                "end",
                values=(
                    booking_id,
                    customer,
                    pickup,
                    dropoff,
                    date,
                    time,
                    f"{float(distance or 0):.2f} km",
                    f"NPR {float(fare or 0):.2f}",
                    payment
                )
            )

    # Refresh assigned rides
    def refresh_assigned():

        assigned_table.delete(*assigned_table.get_children())

        search_text = assigned_search.get().lower()
        selected_status = assigned_status.get()

        for ride in get_rides():

            booking_id, customer, pickup, dropoff, date, time, distance, fare, status, payment = ride

            row_text = (
                str(booking_id) + " " +
                str(customer) + " " +
                str(pickup) + " " +
                str(dropoff)
            ).lower()

            if search_text not in row_text:
                continue

            if selected_status != "All" and status != selected_status:
                continue

            assigned_table.insert(
                "",
                "end",
                values=(
                    booking_id,
                    customer,
                    pickup,
                    dropoff,
                    date,
                    time,
                    f"NPR {float(fare or 0):.2f}",
                    status
                )
            )

    # Refresh earnings
    def refresh_earnings():

        earnings_table.delete(*earnings_table.get_children())

        total = 0

        for ride in get_rides():

            booking_id, customer, pickup, dropoff, date, time, distance, fare, status, payment = ride

            if status == "Completed":

                fare = float(fare or 0)
                total += fare

                earnings_table.insert(
                    "",
                    "end",
                    values=(
                        booking_id,
                        customer,
                        f"NPR {fare:.2f}",
                        status
                    )
                )

        earnings_total.config(
            text=f"Total Completed Earnings: NPR {total:.2f}"
        )

    # Refresh dashboard overview
    def refresh_dashboard():

        recent_table.delete(*recent_table.get_children())

        rides = get_rides()
        available = get_available_bookings(username)

        assigned_count = len(rides)
        pending_count = len(available)

        active_count = sum(
            1 for ride in rides
            if ride[8] in ("Accepted", "In Progress")
        )

        completed_earnings = sum(
            float(ride[7] or 0)
            for ride in rides
            if ride[8] == "Completed"
        )

        stat_values["ASSIGNED TRIPS"].config(
            text=str(assigned_count)
        )
        stat_values["PENDING ACCEPTANCE"].config(
            text=str(pending_count)
        )
        stat_values["ACTIVE RIDES"].config(
            text=str(active_count)
        )
        stat_values["COMPLETED EARNINGS"].config(
            text=f"NPR {completed_earnings:.2f}"
        )

        for ride in rides[:8]:

            booking_id, customer, pickup, dropoff, date, time, distance, fare, status, payment = ride

            recent_table.insert(
                "",
                "end",
                values=(
                    booking_id,
                    customer,
                    pickup,
                    dropoff,
                    f"NPR {float(fare or 0):.2f}",
                    status
                )
            )

    # Accept or reject a ride
    def respond(action):

        selected = available_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select a Ride",
                "Please select a ride request first.",
                parent=root
            )
            return

        ride = available_table.item(selected[0], "values")
        booking_id = int(ride[0])

        if action == "accept":
            success = accept_ride(booking_id, username)

            if success:
                messagebox.showinfo(
                    "Ride Accepted",
                    "You have successfully accepted this ride.",
                    parent=root
                )
            else:
                messagebox.showwarning(
                    "Unavailable",
                    "This ride has already been accepted by another driver.",
                    parent=root
                )

        else:
            success = reject_ride(booking_id, username)

            if success:
                messagebox.showinfo(
                    "Ride Rejected",
                    "You have rejected this ride request.",
                    parent=root
                )
            else:
                messagebox.showwarning(
                    "Unable to Reject",
                    "This ride is no longer available.",
                    parent=root
                )

        refresh_available()
        refresh_dashboard()

    # Action buttons
    action_frame = tk.Frame(
        available_page,
        bg=BACKGROUND
    )
    action_frame.pack(fill="x", pady=12)

    create_button(
        action_frame,
        "ACCEPT RIDE",
        lambda: respond("accept")
    ).pack(side="left", padx=5)

    tk.Button(
        action_frame,
        text="REJECT RIDE",
        command=lambda: respond("reject"),
        font=("Arial", 10, "bold"),
        bg=RED,
        fg="white",
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=10
    ).pack(side="left", padx=5)

    create_button(
        action_frame,
        "REFRESH",
        lambda: (
            refresh_available(),
            refresh_dashboard()
        )
    ).pack(side="left", padx=5)

    # Assigned page filters
    search_entry.bind(
        "<KeyRelease>",
        lambda event: refresh_assigned()
    )

    status_filter.bind(
        "<<ComboboxSelected>>",
        lambda event: refresh_assigned()
    )

    # Show first page
    show_page("Dashboard Overview")
