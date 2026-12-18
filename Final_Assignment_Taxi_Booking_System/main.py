import tkinter as tk

from database import create_tables, create_default_accounts
from login import show_login
from customer import customer_dashboard
from driver import driver_dashboard
from admin import admin_dashboard
from style import setup_style


def main():
    root = tk.Tk()

    root.title("SajiloRide - Taxi Booking System")
    root.geometry("1200x800")
    root.minsize(1000, 700)

    setup_style()

    create_tables()
    create_default_accounts()

    def logout():
        show_login(root, on_login)

    def on_login(user):
        username = user[5]
        role = user[7]

        if role == "customer":
            customer_dashboard(root, username, logout)

        elif role == "driver":
            driver_dashboard(root, username, logout)

        elif role == "admin":
            admin_dashboard(root, username, logout)

    show_login(root, on_login)

    root.mainloop()


if __name__ == "__main__":
    main()