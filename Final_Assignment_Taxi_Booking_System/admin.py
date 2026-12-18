
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database import cursor, connection
from style import (
    DARK, WHITE, BACKGROUND, GREY,
    clear_window, create_header, create_button
)


def admin_dashboard(root, username, logout_callback):

    clear_window(root)

    root.title("SajiloRide - Admin Dashboard")
    root.configure(bg=BACKGROUND)
    root.minsize(950, 650)

    create_header(root, "ADMIN DASHBOARD")

    main = tk.Frame(root, bg=BACKGROUND, padx=22, pady=12)
    main.pack(fill="both", expand=True)

    # ---------------- WELCOME ----------------

    tk.Label(
        main,
        text=f"Welcome, {username}!",
        font=("Arial", 21, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(anchor="w", pady=(0, 12))

    # ---------------- SUMMARY CARDS ----------------

    stats_frame = tk.Frame(main, bg=BACKGROUND)
    stats_frame.pack(fill="x", pady=(0, 15))

    def make_stat_card(parent, title, value, color):
        card = tk.Frame(parent, bg=WHITE, padx=12, pady=10)
        card.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(
            card,
            text=title,
            font=("Arial", 9, "bold"),
            bg=WHITE,
            fg=GREY
        ).pack(anchor="w")

        number = tk.Label(
            card,
            text=value,
            font=("Arial", 19, "bold"),
            bg=WHITE,
            fg=color
        )
        number.pack(anchor="w", pady=(5, 0))

        return number

    total_label = make_stat_card(
        stats_frame, "TOTAL BOOKINGS", "0", "#F4B942"
    )

    pending_label = make_stat_card(
        stats_frame, "PENDING", "0", "#E5A92E"
    )

    accepted_label = make_stat_card(
        stats_frame, "ACCEPTED", "0", "#54C6A5"
    )

    completed_label = make_stat_card(
        stats_frame, "COMPLETED", "0", "#54C6A5"
    )

    # ---------------- BOOKING MANAGEMENT ----------------

    tk.Label(
        main,
        text="BOOKING MANAGEMENT",
        font=("Arial", 14, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(anchor="w", pady=(0, 8))

    # Search bar
    search_frame = tk.Frame(main, bg=BACKGROUND)
    search_frame.pack(fill="x", pady=(0, 8))

    tk.Label(
        search_frame,
        text="Search:",
        font=("Arial", 10, "bold"),
        bg=BACKGROUND,
        fg=DARK
    ).pack(side="left", padx=(0, 8))

    search_entry = tk.Entry(
        search_frame,
        font=("Arial", 10),
        bg=WHITE,
        fg=DARK,
        insertbackground=DARK,
        relief="flat",
        width=30
    )
    search_entry.pack(side="left", ipady=6)

    # Booking table
    table_frame = tk.Frame(main, bg=WHITE)
    table_frame.pack(fill="both", expand=True)

    columns = (
        "ID", "Customer", "Pickup", "Destination",
        "Date", "Time", "Driver", "Fare", "Status"
    )

    booking_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=10
    )

    for column in columns:
        booking_table.heading(column, text=column)
        booking_table.column(
            column,
            width=100,
            anchor="center"
        )

    booking_table.column("ID", width=45)
    booking_table.column("Customer", width=95)
    booking_table.column("Pickup", width=145)
    booking_table.column("Destination", width=145)
    booking_table.column("Driver", width=90)

    scroll_y = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=booking_table.yview
    )

    booking_table.configure(yscrollcommand=scroll_y.set)

    booking_table.pack(side="left", fill="both", expand=True)
    scroll_y.pack(side="right", fill="y")

    # ---------------- LOAD BOOKINGS ----------------

    def load_bookings():

        for item in booking_table.get_children():
            booking_table.delete(item)

        cursor.execute("""
            SELECT
                id, customer, pickup, dropoff,
                date, time, driver,
                estimated_fare, status
            FROM bookings
            ORDER BY id DESC
        """)

        bookings = cursor.fetchall()
        search_text = search_entry.get().strip().lower()

        for booking in bookings:

            (
                booking_id, customer, pickup, dropoff,
                date, time, driver, fare, status
            ) = booking

            values = (
                booking_id,
                customer or "",
                pickup or "",
                dropoff or "",
                date or "",
                time or "",
                driver or "Not assigned",
                f"NPR {float(fare or 0):.2f}",
                status or ""
            )

            if search_text:
                if search_text not in " ".join(
                    str(value).lower() for value in values
                ):
                    continue

            booking_table.insert(
                "",
                "end",
                values=values
            )

    # ---------------- UPDATE STATISTICS ----------------

    def update_statistics():

        cursor.execute("SELECT COUNT(*) FROM bookings")
        total = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM bookings
            WHERE status = 'Searching'
        """)
        pending = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM bookings
            WHERE status IN ('Accepted', 'Assigned', 'In Progress')
        """)
        accepted = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM bookings
            WHERE status = 'Completed'
        """)
        completed = cursor.fetchone()[0]

        total_label.config(text=str(total))
        pending_label.config(text=str(pending))
        accepted_label.config(text=str(accepted))
        completed_label.config(text=str(completed))

    def refresh_dashboard():
        load_bookings()
        update_statistics()

    # ---------------- SELECT BOOKING ----------------

    def get_selected_booking():

        selected = booking_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Booking Selected",
                "Please select a booking from the table.",
                parent=root
            )
            return None

        values = booking_table.item(selected[0], "values")
        return values

    # ---------------- ASSIGN DRIVER ----------------

    def assign_driver():

        booking = get_selected_booking()

        if not booking:
            return

        booking_id = int(booking[0])

        cursor.execute("""
            SELECT status, date, time
            FROM bookings
            WHERE id = ?
        """, (booking_id,))

        current_booking = cursor.fetchone()

        if not current_booking:
            messagebox.showerror(
                "Error", "Booking not found.", parent=root
            )
            return

        status, booking_date, booking_time = current_booking

        if status != "Searching":
            messagebox.showwarning(
                "Cannot Assign",
                "Only bookings with Searching status can be assigned.",
                parent=root
            )
            return

        cursor.execute("""
            SELECT username
            FROM users
            WHERE role = 'driver'
            ORDER BY username
        """)

        drivers = [row[0] for row in cursor.fetchall()]

        if not drivers:
            messagebox.showwarning(
                "No Drivers",
                "There are no registered driver accounts.",
                parent=root
            )
            return

        # Assignment window
        popup = tk.Toplevel(root)
        popup.title("Assign Driver")
        popup.geometry("350x220")
        popup.configure(bg=BACKGROUND)
        popup.transient(root)
        popup.grab_set()

        tk.Label(
            popup,
            text=f"Assign Driver to Booking #{booking_id}",
            font=("Arial", 12, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(pady=(20, 12))

        tk.Label(
            popup,
            text="Select a driver:",
            font=("Arial", 10),
            bg=BACKGROUND,
            fg=DARK
        ).pack(pady=5)

        driver_choice = ttk.Combobox(
            popup,
            values=drivers,
            state="readonly",
            width=25
        )
        driver_choice.pack(pady=8)

        driver_choice.current(0)

        def confirm_assignment():

            selected_driver = driver_choice.get()

            if not selected_driver:
                messagebox.showwarning(
                    "Select Driver",
                    "Please select a driver.",
                    parent=popup
                )
                return

            # Check whether this driver has another trip
            # within one hour on the same date.
            try:
                new_time = datetime.strptime(
                    f"{booking_date} {booking_time}",
                    "%Y-%m-%d %H:%M"
                )
            except (ValueError, TypeError):
                messagebox.showerror(
                    "Invalid Date",
                    "The booking date or time is invalid.",
                    parent=popup
                )
                return

            cursor.execute("""
                SELECT date, time
                FROM bookings
                WHERE driver = ?
                AND date = ?
                AND status IN ('Accepted', 'Assigned', 'In Progress')
                AND id != ?
            """, (selected_driver, booking_date, booking_id))

            other_bookings = cursor.fetchall()

            for other_date, other_time in other_bookings:

                try:
                    existing_time = datetime.strptime(
                        f"{other_date} {other_time}",
                        "%Y-%m-%d %H:%M"
                    )
                except (ValueError, TypeError):
                    continue

                difference = abs(
                    (new_time - existing_time).total_seconds()
                )

                if difference < 3600:
                    messagebox.showwarning(
                        "Driver Not Available",
                        "This driver already has another booking "
                        "within one hour of this trip.",
                        parent=popup
                    )
                    return

            from datetime import datetime as dt

            cursor.execute("""
                UPDATE bookings
                SET driver = ?,
                    status = 'Accepted',
                    accepted_at = ?
                WHERE id = ?
                AND status = 'Searching'
            """, (
                selected_driver,
                dt.now().strftime("%Y-%m-%d %H:%M:%S"),
                booking_id
            ))

            if cursor.rowcount == 1:
                connection.commit()

                messagebox.showinfo(
                    "Success",
                    f"Booking #{booking_id} assigned to "
                    f"{selected_driver}.",
                    parent=popup
                )

                popup.destroy()
                refresh_dashboard()

            else:
                connection.rollback()
                messagebox.showwarning(
                    "Unavailable",
                    "This booking has already been assigned.",
                    parent=popup
                )

        create_button(
            popup,
            "CONFIRM ASSIGNMENT",
            confirm_assignment
        ).pack(pady=15)

    # ---------------- CANCEL BOOKING ----------------

    def cancel_booking():

        booking = get_selected_booking()

        if not booking:
            return

        booking_id = int(booking[0])
        current_status = booking[8]

        if current_status in ("Cancelled", "Completed"):
            messagebox.showwarning(
                "Cannot Cancel",
                "This booking is already cancelled or completed.",
                parent=root
            )
            return

        confirm = messagebox.askyesno(
            "Cancel Booking",
            f"Are you sure you want to cancel booking #{booking_id}?",
            parent=root
        )

        if not confirm:
            return

        cursor.execute("""
            UPDATE bookings
            SET status = 'Cancelled'
            WHERE id = ?
        """, (booking_id,))

        connection.commit()

        messagebox.showinfo(
            "Booking Cancelled",
            "The booking has been cancelled.",
            parent=root
        )

        refresh_dashboard()

    # ---------------- COMPLETE RIDE ----------------

    def complete_ride():

        booking = get_selected_booking()

        if not booking:
            return

        booking_id = int(booking[0])
        current_status = booking[8]

        if current_status not in (
            "Accepted", "Assigned", "In Progress"
        ):
            messagebox.showwarning(
                "Cannot Complete",
                "Only an assigned or active ride can be completed.",
                parent=root
            )
            return

        confirm = messagebox.askyesno(
            "Complete Ride",
            f"Mark booking #{booking_id} as completed?",
            parent=root
        )

        if not confirm:
            return

        cursor.execute("""
            UPDATE bookings
            SET status = 'Completed'
            WHERE id = ?
        """, (booking_id,))

        connection.commit()

        messagebox.showinfo(
            "Ride Completed",
            "The booking has been marked as completed.",
            parent=root
        )

        refresh_dashboard()

    # ---------------- ACTION BUTTONS ----------------

    button_frame = tk.Frame(main, bg=BACKGROUND)
    button_frame.pack(fill="x", pady=(12, 5))

    create_button(
        button_frame,
        "ASSIGN DRIVER",
        assign_driver
    ).pack(side="left", padx=(0, 8))

    tk.Button(
        button_frame,
        text="CANCEL BOOKING",
        command=cancel_booking,
        font=("Arial", 10, "bold"),
        bg="#D9534F",
        fg="white",
        activebackground="#B83E3A",
        relief="flat",
        cursor="hand2",
        padx=13,
        pady=10
    ).pack(side="left", padx=8)

    create_button(
        button_frame,
        "COMPLETE RIDE",
        complete_ride
    ).pack(side="left", padx=8)

    create_button(
        button_frame,
        "REFRESH",
        refresh_dashboard
    ).pack(side="left", padx=8)

    tk.Button(
        button_frame,
        text="LOG OUT",
        command=logout_callback,
        font=("Arial", 10, "bold"),
        bg="#34516C",
        fg="white",
        activebackground="#263B50",
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=10
    ).pack(side="right")

    # Search as the administrator types
    search_entry.bind(
        "<KeyRelease>",
        lambda event: load_bookings()
    )

    refresh_dashboard()
