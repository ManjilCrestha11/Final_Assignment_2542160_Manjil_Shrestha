
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import requests

from tkintermapview import TkinterMapView
from database import cursor, connection
from style import DARK, WHITE, BACKGROUND, GREY, create_button


BASE_FARE = 0
RATE_PER_KM = 80

VIEWBOX = "85.20,27.82,85.55,27.55"

HEADERS = {
    "User-Agent": "SajiloRideTaxiBooking/1.0"
}

AMBER = "#F4B942"
MINT = "#54C6A5"
SIDEBAR = "#0B1724"
CARD = "#1C2D40"
INPUT = "#263B50"


def customer_dashboard(root, username, logout_callback):

    for widget in root.winfo_children():
        widget.destroy()

    root.configure(bg=BACKGROUND)

    # Main layout
    sidebar = tk.Frame(root, bg=SIDEBAR, width=225)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    content = tk.Frame(root, bg=BACKGROUND)
    content.pack(side="right", fill="both", expand=True)

    page_area = tk.Frame(content, bg=BACKGROUND)
    page_area.pack(fill="both", expand=True, padx=20, pady=15)

    # Sidebar branding
    tk.Label(
        sidebar,
        text="SajiloRide.",
        font=("Arial", 23, "bold"),
        bg=SIDEBAR,
        fg=AMBER
    ).pack(anchor="w", padx=20, pady=(25, 5))

    tk.Label(
        sidebar,
        text="CUSTOMER PANEL",
        font=("Arial", 9, "bold"),
        bg=SIDEBAR,
        fg=MINT
    ).pack(anchor="w", padx=22, pady=(0, 35))

    # Page heading
    page_title = tk.Label(
        content,
        text="DASHBOARD OVERVIEW",
        font=("Arial", 17, "bold"),
        bg=BACKGROUND,
        fg=DARK
    )
    page_title.pack(anchor="w", padx=20, pady=(18, 0))

    def clear_page():
        for widget in page_area.winfo_children():
            widget.destroy()

    def heading(text):
        page_title.config(text=text.upper())

    def sidebar_button(text, command):
        button = tk.Button(
            sidebar,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            bg=SIDEBAR,
            fg="#DCE5EE",
            activebackground="#263B50",
            activeforeground=AMBER,
            relief="flat",
            bd=0,
            anchor="w",
            padx=22,
            pady=14,
            cursor="hand2"
        )
        button.pack(fill="x", padx=8, pady=2)

    # -------------------------------------------------
    # COMMON TABLE FUNCTION
    # -------------------------------------------------

    def make_table(parent, columns, height=8):

        table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            height=height
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(
                column,
                width=115,
                anchor="center"
            )

        table.pack(fill="both", expand=True)

        return table

    # -------------------------------------------------
    # BOOKING HISTORY
    # -------------------------------------------------

    def get_customer_bookings():

        cursor.execute("""
            SELECT id, pickup, dropoff, distance_km,
                   estimated_fare, driver, status, payment_method
            FROM bookings
            WHERE customer = ?
            ORDER BY id DESC
        """, (username,))

        return cursor.fetchall()

    # -------------------------------------------------
    # DASHBOARD OVERVIEW
    # -------------------------------------------------

    def show_dashboard():

        clear_page()
        heading("Dashboard Overview")

        bookings = get_customer_bookings()

        total = len(bookings)
        searching = sum(
            1 for row in bookings if row[6] == "Searching"
        )
        accepted = sum(
            1 for row in bookings if row[6] == "Accepted"
        )

        cards = tk.Frame(page_area, bg=BACKGROUND)
        cards.pack(fill="x", pady=20)

        card_data = [
            ("TOTAL RIDES", total),
            ("SEARCHING", searching),
            ("ACCEPTED", accepted)
        ]

        for title, value in card_data:

            card = tk.Frame(
                cards,
                bg=CARD,
                padx=20,
                pady=22
            )
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12)
            )

            tk.Label(
                card,
                text=title,
                bg=CARD,
                fg=GREY,
                font=("Arial", 10, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=str(value),
                bg=CARD,
                fg=AMBER,
                font=("Arial", 25, "bold")
            ).pack(anchor="w", pady=(8, 0))

        tk.Label(
            page_area,
            text="RECENT RIDE REQUESTS",
            bg=BACKGROUND,
            fg=DARK,
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(15, 8))

        columns = (
            "ID", "Pickup", "Destination",
            "Fare", "Driver", "Status"
        )

        table = make_table(page_area, columns, 10)

        for row in bookings[:10]:

            table.insert(
                "",
                "end",
                values=(
                    row[0],
                    row[1],
                    row[2],
                    f"NPR {row[4] or 0}",
                    row[5],
                    row[6]
                )
            )

        create_button(
            page_area,
            "REFRESH",
            show_dashboard
        ).pack(anchor="e", pady=10)

    # -------------------------------------------------
    # MY BOOKINGS AND TRACKING
    # -------------------------------------------------

    def show_my_bookings():

        clear_page()
        heading("My Bookings & Tracking")

        tk.Label(
            page_area,
            text="Your ride requests and booking status",
            bg=BACKGROUND,
            fg=GREY,
            font=("Arial", 10)
        ).pack(anchor="w", pady=(10, 15))

        columns = (
            "ID", "Pickup", "Destination", "Distance",
            "Fare", "Driver", "Status", "Payment"
        )

        table = make_table(page_area, columns, 15)

        def refresh():

            table.delete(*table.get_children())

            for row in get_customer_bookings():

                table.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        f"{float(row[3] or 0):.2f} km",
                        f"NPR {row[4] or 0}",
                        row[5],
                        row[6],
                        row[7]
                    )
                )

        create_button(
            page_area,
            "REFRESH MY BOOKINGS",
            refresh
        ).pack(anchor="e", pady=10)

        refresh()

    # -------------------------------------------------
    # PAYMENT HISTORY
    # -------------------------------------------------

    def show_payment_history():

        clear_page()
        heading("Payment History")

        tk.Label(
            page_area,
            text="Payment details for your rides",
            bg=BACKGROUND,
            fg=GREY,
            font=("Arial", 10)
        ).pack(anchor="w", pady=(10, 15))

        columns = (
            "Booking ID",
            "Pickup",
            "Destination",
            "Amount",
            "Payment Method",
            "Payment Status"
        )

        table = make_table(page_area, columns, 15)

        cursor.execute("""
            SELECT id, pickup, dropoff, estimated_fare,
                   payment_method, payment_status
            FROM bookings
            WHERE customer = ?
            ORDER BY id DESC
        """, (username,))

        for row in cursor.fetchall():

            table.insert(
                "",
                "end",
                values=(
                    row[0],
                    row[1],
                    row[2],
                    f"NPR {row[3] or 0}",
                    row[4],
                    row[5]
                )
            )

    # -------------------------------------------------
    # PROFILE AND SECURITY
    # -------------------------------------------------

    def show_profile():

        clear_page()
        heading("Profile & Security")

        cursor.execute("""
            SELECT name, address, phone, email, username, role
            FROM users
            WHERE username = ?
        """, (username,))

        user = cursor.fetchone()

        if not user:
            messagebox.showerror(
                "Profile Error",
                "Could not find your customer profile."
            )
            return

        profile = tk.Frame(
            page_area,
            bg=CARD,
            padx=30,
            pady=25
        )
        profile.pack(fill="x", pady=20)

        details = [
            ("Full Name", user[0]),
            ("Address", user[1]),
            ("Phone Number", user[2]),
            ("Email", user[3]),
            ("Username", user[4]),
            ("Account Type", user[5])
        ]

        for label, value in details:

            tk.Label(
                profile,
                text=label,
                bg=CARD,
                fg=MINT,
                font=("Arial", 10, "bold")
            ).pack(anchor="w", pady=(8, 2))

            tk.Label(
                profile,
                text=value or "Not provided",
                bg=CARD,
                fg=DARK,
                font=("Arial", 11)
            ).pack(anchor="w")

    # -------------------------------------------------
    # BOOK A TAXI
    # -------------------------------------------------

    def show_book_taxi():

        clear_page()
        heading("Book a Taxi")

        top_text = tk.Label(
            page_area,
            text="Choose your pickup and destination locations.",
            bg=BACKGROUND,
            fg=GREY,
            font=("Arial", 10)
        )
        top_text.pack(anchor="w", pady=(5, 10))

        area = tk.Frame(page_area, bg=CARD)
        area.pack(fill="both", expand=True)

        # Scrollable booking panel
        left_container = tk.Frame(
            area,
            bg=CARD,
            width=355
        )
        left_container.pack(
            side="left",
            fill="y",
            padx=(8, 5),
            pady=8
        )
        left_container.pack_propagate(False)

        left_canvas = tk.Canvas(
            left_container,
            bg=CARD,
            highlightthickness=0,
            width=330
        )

        left_scrollbar = tk.Scrollbar(
            left_container,
            orient="vertical",
            command=left_canvas.yview
        )

        left_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )
        left_scrollbar.pack(side="right", fill="y")

        left_canvas.configure(
            yscrollcommand=left_scrollbar.set
        )

        left = tk.Frame(left_canvas, bg=CARD)

        left_window = left_canvas.create_window(
            (0, 0),
            window=left,
            anchor="nw"
        )

        def update_scroll(event=None):
            left_canvas.configure(
                scrollregion=left_canvas.bbox("all")
            )

        def resize_left(event):
            left_canvas.itemconfigure(
                left_window,
                width=event.width
            )

        left.bind("<Configure>", update_scroll)
        left_canvas.bind("<Configure>", resize_left)

        def scroll_panel(event):
            left_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        left_canvas.bind(
            "<Enter>",
            lambda event: left_canvas.bind_all(
                "<MouseWheel>",
                scroll_panel
            )
        )

        left_canvas.bind(
            "<Leave>",
            lambda event: left_canvas.unbind_all(
                "<MouseWheel>"
            )
        )

        right = tk.Frame(area, bg=CARD)
        right.pack(
            side="right",
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        tk.Label(
            left,
            text="BOOK YOUR RIDE",
            font=("Arial", 15, "bold"),
            bg=CARD,
            fg=DARK
        ).pack(anchor="w", pady=(5, 12))

        pickup = {"coords": None, "name": ""}
        destination = {"coords": None, "name": ""}
        route = {"distance": None, "fare": None}

        choice = tk.StringVar(value="pickup")

        pickup_label = tk.Label(
            left,
            text="Pickup: Not selected",
            bg=CARD,
            fg=DARK,
            wraplength=300,
            justify="left"
        )
        pickup_label.pack(anchor="w", pady=5)

        destination_label = tk.Label(
            left,
            text="Destination: Not selected",
            bg=CARD,
            fg=DARK,
            wraplength=300,
            justify="left"
        )
        destination_label.pack(anchor="w", pady=5)

        distance_label = tk.Label(
            left,
            text="Road distance: Not calculated",
            bg=CARD,
            fg=DARK
        )

        fare_label = tk.Label(
            left,
            text="Estimated fare: NPR --",
            bg=CARD,
            fg=AMBER,
            font=("Arial", 13, "bold")
        )

        map_widget = TkinterMapView(
            right,
            corner_radius=5
        )
        map_widget.pack(fill="both", expand=True)

        map_widget.set_position(27.7000, 85.3200)
        map_widget.set_zoom(12)

        search_fields = {}

        def reset_fare():

            route["distance"] = None
            route["fare"] = None

            distance_label.config(
                text="Road distance: Not calculated"
            )

            fare_label.config(
                text="Estimated fare: NPR --"
            )

            map_widget.delete_all_path()

        def refresh_markers():

            map_widget.delete_all_marker()

            if pickup["coords"]:
                map_widget.set_marker(
                    *pickup["coords"],
                    text="Pickup"
                )

            if destination["coords"]:
                map_widget.set_marker(
                    *destination["coords"],
                    text="Destination"
                )

        def get_place_name(result):

            address = result.get("address", {})

            area_name = (
                address.get("neighbourhood")
                or address.get("suburb")
                or address.get("quarter")
                or address.get("residential")
                or address.get("village")
                or address.get("hamlet")
            )

            city_name = (
                address.get("city")
                or address.get("town")
                or address.get("municipality")
                or address.get("city_district")
            )

            if area_name and city_name:
                if area_name.lower() != city_name.lower():
                    return f"{area_name}, {city_name}"

            if area_name:
                return area_name

            if city_name:
                return city_name

            display_name = result.get("display_name", "")

            if display_name:
                return ", ".join(
                    display_name.split(",")[:2]
                )

            return "Selected location in Kathmandu Valley"

        def calculate_fare():

            start = pickup["coords"]
            end = destination["coords"]

            if not start or not end:
                return

            url = (
                "https://router.project-osrm.org/route/v1/driving/"
                f"{start[1]},{start[0]};{end[1]},{end[0]}"
                "?overview=full&geometries=geojson"
            )

            try:

                response = requests.get(
                    url,
                    timeout=20
                )
                response.raise_for_status()

                data = response.json()

                if data.get("code") != "Ok" or not data.get("routes"):
                    raise ValueError("No road route found")

                result = data["routes"][0]

                km = result["distance"] / 1000
                fare = round(BASE_FARE + km * RATE_PER_KM)

                points = [
                    (point[1], point[0])
                    for point in result["geometry"]["coordinates"]
                ]

                route["distance"] = km
                route["fare"] = fare

                map_widget.delete_all_path()
                map_widget.set_path(points)

                distance_label.config(
                    text=f"Road distance: {km:.2f} km"
                )

                fare_label.config(
                    text=f"Estimated fare: NPR {fare}"
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError,
                IndexError
            ):

                reset_fare()

                messagebox.showerror(
                    "Route Error",
                    "Could not calculate the road distance. "
                    "Check your internet and try again."
                )

        def update_location(item, label, coords, name, entry):

            item["coords"] = coords
            item["name"] = name

            entry.delete(0, tk.END)
            entry.insert(0, name)

            if item is pickup:
                label.config(text=f"Pickup: {name}")
            else:
                label.config(text=f"Destination: {name}")

            reset_fare()
            refresh_markers()

            map_widget.set_position(
                coords[0],
                coords[1]
            )
            map_widget.set_zoom(15)

            if pickup["coords"] and destination["coords"]:
                calculate_fare()

        # Location search
        def create_location_search(title, item, label):

            section = tk.Frame(left, bg=CARD)
            section.pack(fill="x", pady=(5, 8))

            tk.Label(
                section,
                text=title,
                bg=CARD,
                fg=DARK,
                font=("Arial", 10, "bold")
            ).pack(anchor="w")

            entry = tk.Entry(
                section,
                font=("Arial", 11),
                bg="#FFFFFF",
                fg="#1C2D40",
                insertbackground="#1C2D40",
                relief="solid",
                bd=1
            )
            entry.pack(
                fill="x",
                ipady=8,
                pady=(5, 0)
            )

            suggestions = tk.Listbox(
                section,
                height=4,
                font=("Arial", 10),
                bg="#FFFFFF",
                fg="#1C2D40",
                selectbackground="#34516C",
                selectforeground="#FFFFFF",
                relief="solid",
                bd=1
            )

            search_results = []
            search_after = [None]

            def hide_suggestions():
                suggestions.pack_forget()

            def choose_suggestion(event=None):

                selected = suggestions.curselection()

                if not selected:
                    return

                index = selected[0]

                if index >= len(search_results):
                    return

                result = search_results[index]

                lat = float(result["lat"])
                lon = float(result["lon"])

                name = get_place_name(result)

                hide_suggestions()

                update_location(
                    item,
                    label,
                    (lat, lon),
                    name,
                    entry
                )

            def search_locations():

                search_after[0] = None

                search_text = entry.get().strip()

                if len(search_text) < 3:
                    hide_suggestions()
                    return

                if item["name"] != search_text:

                    item["coords"] = None
                    item["name"] = ""

                    if item is pickup:
                        label.config(
                            text="Pickup: Select a location"
                        )
                    else:
                        label.config(
                            text="Destination: Select a location"
                        )

                    reset_fare()
                    refresh_markers()

                try:

                    response = requests.get(
                        "https://nominatim.openstreetmap.org/search",
                        params={
                            "q": search_text,
                            "format": "jsonv2",
                            "addressdetails": 1,
                            "limit": 5,
                            "countrycodes": "np",
                            "viewbox": VIEWBOX,
                            "bounded": 1
                        },
                        headers=HEADERS,
                        timeout=10
                    )

                    response.raise_for_status()
                    results = response.json()

                    search_results.clear()
                    suggestions.delete(0, tk.END)

                    for result in results:

                        search_results.append(result)

                        suggestions.insert(
                            tk.END,
                            get_place_name(result)
                        )

                    if search_results:
                        suggestions.pack(
                            fill="x",
                            pady=(2, 0)
                        )
                    else:
                        suggestions.insert(
                            tk.END,
                            "No matching locations found"
                        )
                        suggestions.pack(
                            fill="x",
                            pady=(2, 0)
                        )

                except requests.RequestException:
                    hide_suggestions()

            def on_key_release(event=None):

                if event and event.keysym in (
                    "Up", "Down", "Return", "Escape"
                ):
                    return

                if search_after[0] is not None:
                    root.after_cancel(search_after[0])

                search_after[0] = root.after(
                    800,
                    search_locations
                )

            def on_entry_focus(event=None):

                if search_results:
                    suggestions.pack(
                        fill="x",
                        pady=(2, 0)
                    )

            entry.bind("<KeyRelease>", on_key_release)
            entry.bind("<FocusIn>", on_entry_focus)

            suggestions.bind(
                "<<ListboxSelect>>",
                choose_suggestion
            )

            suggestions.bind(
                "<Double-Button-1>",
                choose_suggestion
            )

            entry.bind(
                "<Return>",
                choose_suggestion
            )

            search_fields[title] = entry

            return entry

        pickup_entry = create_location_search(
            "PICKUP LOCATION",
            pickup,
            pickup_label
        )

        destination_entry = create_location_search(
            "DESTINATION",
            destination,
            destination_label
        )

        tk.Label(
            left,
            text="Or select a location directly from the map:",
            bg=CARD,
            fg=GREY,
            wraplength=300
        ).pack(anchor="w", pady=(8, 3))

        tk.Radiobutton(
            left,
            text="Choose pickup",
            variable=choice,
            value="pickup",
            bg=CARD,
            fg=DARK,
            activebackground=CARD,
            selectcolor=INPUT
        ).pack(anchor="w")

        tk.Radiobutton(
            left,
            text="Choose destination",
            variable=choice,
            value="destination",
            bg=CARD,
            fg=DARK,
            activebackground=CARD,
            selectcolor=INPUT
        ).pack(anchor="w")

        payment = tk.StringVar(value="Cash")

        tk.Label(
            left,
            text="PAYMENT METHOD",
            bg=CARD,
            fg=DARK,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(12, 4))

        ttk.Combobox(
            left,
            textvariable=payment,
            values=["Cash", "eSewa", "Khalti"],
            state="readonly"
        ).pack(fill="x")

        distance_label.pack(
            anchor="w",
            pady=(12, 3)
        )

        fare_label.pack(
            anchor="w",
            pady=3
        )

        def map_click(coords):

            lat, lon = coords

            if not (
                27.55 <= lat <= 27.82
                and 85.20 <= lon <= 85.55
            ):
                messagebox.showwarning(
                    "Outside Service Area",
                    "Please select a location inside Kathmandu Valley."
                )
                return

            item = (
                pickup
                if choice.get() == "pickup"
                else destination
            )

            label = (
                pickup_label
                if choice.get() == "pickup"
                else destination_label
            )

            entry = (
                pickup_entry
                if choice.get() == "pickup"
                else destination_entry
            )

            try:

                response = requests.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "format": "jsonv2",
                        "addressdetails": 1
                    },
                    headers=HEADERS,
                    timeout=10
                )

                response.raise_for_status()
                result = response.json()

                name = get_place_name(result)

            except requests.RequestException:

                name = "Selected location in Kathmandu Valley"

                messagebox.showwarning(
                    "Location Name",
                    "Could not retrieve the exact place name. "
                    "The map location will still be saved."
                )

            update_location(
                item,
                label,
                (lat, lon),
                name,
                entry
            )

        map_widget.add_left_click_map_command(map_click)

        # Book ride
        def book_ride():

            if not pickup["coords"] or not destination["coords"]:
                messagebox.showwarning(
                    "Missing Locations",
                    "Please select both pickup and destination."
                )
                return

            if route["distance"] is None:
                messagebox.showwarning(
                    "Fare Required",
                    "Please calculate the fare before booking."
                )
                return

            answer = messagebox.askyesno(
                "Confirm Ride",
                f"Pickup: {pickup['name']}\n"
                f"Destination: {destination['name']}\n"
                f"Distance: {route['distance']:.2f} km\n"
                f"Estimated fare: NPR {route['fare']}\n"
                f"Payment: {payment.get()}\n\n"
                "Confirm your ride request?"
            )

            if not answer:
                return

            now = datetime.now()

            try:

                cursor.execute("""
                    INSERT INTO bookings (
                        customer, pickup, dropoff, date, time, driver,
                        status, payment_method, payment_status,
                        pickup_lat, pickup_lon, dropoff_lat, dropoff_lon,
                        distance_km, estimated_fare, vehicle_type, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    username,
                    pickup["name"],
                    destination["name"],
                    now.strftime("%Y-%m-%d"),
                    now.strftime("%H:%M"),
                    "Not assigned",
                    "Searching",
                    payment.get(),
                    "Pending",
                    pickup["coords"][0],
                    pickup["coords"][1],
                    destination["coords"][0],
                    destination["coords"][1],
                    route["distance"],
                    route["fare"],
                    "Car",
                    now.strftime("%Y-%m-%d %H:%M:%S")
                ))

                connection.commit()

                messagebox.showinfo(
                    "Ride Requested",
                    "Your ride request has been sent to drivers."
                    + (
                        ""
                        if payment.get() == "Cash"
                        else "\nOnline payment is simulated in this project."
                    )
                )

                pickup.update(coords=None, name="")
                destination.update(coords=None, name="")

                pickup_entry.delete(0, tk.END)
                destination_entry.delete(0, tk.END)

                pickup_label.config(
                    text="Pickup: Not selected"
                )
                destination_label.config(
                    text="Destination: Not selected"
                )

                reset_fare()
                refresh_markers()

                left_canvas.yview_moveto(0)

            except Exception as error:

                connection.rollback()

                messagebox.showerror(
                    "Booking Error",
                    str(error)
                )

        # Booking buttons
        buttons = tk.Frame(left, bg=CARD)
        buttons.pack(fill="x", pady=15)

        create_button(
            buttons,
            "CALCULATE FARE",
            calculate_fare
        ).pack(
            fill="x",
            pady=4
        )

        create_button(
            buttons,
            "BOOK RIDE",
            book_ride
        ).pack(
            fill="x",
            pady=4
        )

        # Small reminder below buttons
        tk.Label(
            left,
            text="SajiloRide - Safe and easy journeys.",
            bg=CARD,
            fg=GREY,
            font=("Arial", 9)
        ).pack(pady=10)

    # -------------------------------------------------
    # SIDEBAR MENU
    # -------------------------------------------------

    sidebar_button(
        "▦   Dashboard Overview",
        show_dashboard
    )

    sidebar_button(
        "⌖   Book a Taxi",
        show_book_taxi
    )

    sidebar_button(
        "▤   My Bookings & Tracking",
        show_my_bookings
    )

    sidebar_button(
        "▣   Payment History",
        show_payment_history
    )

    sidebar_button(
        "●   Profile & Security",
        show_profile
    )

    # Sign out at the bottom
    tk.Frame(
        sidebar,
        bg=SIDEBAR
    ).pack(fill="both", expand=True)

    tk.Label(
        sidebar,
        text=f"Logged in as\n{username}",
        bg=SIDEBAR,
        fg=GREY,
        font=("Arial", 9),
        justify="left"
    ).pack(anchor="w", padx=20, pady=10)

    tk.Button(
        sidebar,
        text="SIGN OUT",
        command=logout_callback,
        font=("Arial", 10, "bold"),
        bg="#A83232",
        fg="#FFFFFF",
        activebackground="#C0392B",
        activeforeground="#FFFFFF",
        relief="flat",
        bd=0,
        cursor="hand2",
        pady=12
    ).pack(fill="x", padx=12, pady=(5, 20))

    # Open dashboard when customer logs in
    show_dashboard()
