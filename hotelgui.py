import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import contextmanager
from datetime import date
import sqlite3
import hotel

@contextmanager
def database():
    db = hotel.connect_database()

    if db is None:
        raise sqlite3.OperationalError("Could not connect to the database.")

    try:
        db.execute("PRAGMA foreign_keys = ON")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

#GUI HELPERS

def clear_tree(tree):
    for item in tree.get_children():
        tree.delete(item)

def make_tree(parent, columns, widths = None, height = 12):
    tree = ttk.Treeview(parent, columns=columns, show="headings", height=height)
    for index, column in enumerate(columns):
        tree.heading(column, text=column)
        tree.column(column, width=widths[index] if widths else 130, anchor="center")
    return tree

def show_database_error(error):
    messagebox.showerror("Database error", str(error))

def get_date_range(check_in, chek_out):
    start = date.fromisoformat(check_in)
    end = date.fromisoformat(chek_out)
    if start >= end:
        raise ValueError("Check-out must be kater than check-in.")

def selected_id(combo):
    value = combo.get().strip()
    if not value:
        raise ValueError("Select item.")
    return int(value.split("|", 1)[0].strip())

def guest_options():
    with database() as db:
        rows = db.execute("""
            SELECT guest_id, first_name, last_name
            FROM Guests
            ORDER BY last_name, first_name
        """).fetchall()
    return [f"{r[0]} | {r[1]} {r[2]}" for r in rows]

def available_room_options():
    with database() as db:
        rows = db.execute("""
            SELECT room_id, room_number
            FROM Rooms
            WHERE status = ?
            ORDER BY room_number
        """, ("Available",)).fetchall()
    return [f"{r[0]} | Room {r[1]}" for r in rows]

# MAIN WINDOW

root = tk.Tk()
root.title("Hotel Reservation Management System")
root.geometry("1120x700")
root.minsize(900, 580)

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure("Treeview", rowheight = 25, font=("Arial", 10))
style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

header = tk.Label(
    root,
    text="HOTEL RESERVATION MANAGEMENT",
    font=("Arial", 18, "bold"),
    bg = "#183856",
    fg="white",
    pady=16
)
header.pack(fill="x")

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=12, pady=12)

# GUESTS TAB: INSERT, SELECT, UPDATE, DELETE AND SEARCH

guest_tab = ttk.Frame(tabs)
tabs.add(guest_tab, text="Guests")

guest_form = ttk.LabelFrame(guest_tab, text="Guest Information", padding=10)
guest_form.pack(fill="x", padx=10, pady=8)

guest_fields = [
    ("Guest ID", "id"),
    ("First name", "first"),
    ("Last name", "last"),
    ("Email", "email"),
    ("Phone", "phone")
]
guest_inputs = {}

guest_table = ttk.Treeview(
    guest_tab,
    columns=("guest_id", "first_name", "last_name", "email", "phone"),
    show="headings"
)

guest_table.heading("guest_id", text="Guest ID")
guest_table.heading("first_name", text="First Name")
guest_table.heading("last_name", text="Last Name")
guest_table.heading("email", text="Email")
guest_table.heading("phone", text="Phone")

guest_table.column("guest_id", width=70)
guest_table.column("first_name", width=120)
guest_table.column("last_name", width=120)
guest_table.column("email", width=120)
guest_table.column("phone", width=120)

guest_table.pack(fill="both", expand=True, padx=10, pady=10)

for index, (label, key) in enumerate(guest_fields):
    row, col = divmod(index, 3)
    col *= 2
    ttk.Label(guest_form, text=label).grid(row=row, column=col, padx=5, pady=6, sticky="w")
    entry = ttk.Entry(guest_form, width=25)
    entry.grid(row=row, column=col + 1, padx=5, pady=6)
    guest_inputs[key] = entry

def clear_guest_form():
    for entry in guest_inputs.values():
        entry.delete(0, tk.END)

def load_guests(search_text=""):
    clear_tree(guest_table)
    pattern = f"%{search_text.strip()}%"
    try:
        with database() as db:
            rows = db.execute("""
                SELECT guest_id, first_name, last_name, email, phone
                FROM Guests
                WHERE first_name LIKE ?
                   OR last_name LIKE ?
                   OR email LIKE ?
                ORDER BY guest_id
            """, (pattern, pattern, pattern)).fetchall()

        for row in rows:
            guest_table.insert("", "end", values=row)
    except sqlite3.Error as error:
        show_database_error(error)

def add_guest():
    first = guest_inputs["first"].get().strip()
    last = guest_inputs["last"].get().strip()
    email = guest_inputs["email"].get().strip()
    phone = guest_inputs["phone"].get().strip()

    if not first or last or email or phone:
        messagebox.showwarning("Input required", "Enter first name, last name, email and phone.")
        return

    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        messagebox.showwarning("Invalid email", "Enter a valid email address.")
        return

    try:
        with database() as db:
            db.execute("""
                INSERT INTO Guests (first_name, last_name, email, phone)
                VALUES (?, ?, ?, ?)
            """, (first, last, email, phone))

        messagebox.showinfo("Success", "Guest registered successfully.")
        clear_guest_form()
        refresh_all()
    except sqlite3.IntegrityError as error:
        show_database_error(error)
    except sqlite3.Error as error:
        show_database_error(error)

def update_guest():
    try:
        guest_id = int(guest_inputs["id"].get().strip())
        first = guest_inputs["first"].get().strip()
        last = guest_inputs["last"].get().strip()
        email = guest_inputs["email"].get().strip()
        phone = guest_inputs["phone"].get().strip()

        if not first or last or email or phone:
            raise ValueError("Complete all guest fields.")
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            raise ValueError("Enter a valid email address.")

        with database() as db:
            cursor = db.execute("""
                UPDATE Guests
                SET first_name = ?, last_name = ?, email = ?, phone = ?
                WHERE guest_id =  ?
            """, (first, last, email, phone, guest_id))

            if cursor.rowcount == 0:
                messagebox.showwarning("Not found", "Guest ID not found.")
                return

        messagebox.showinfo("Success", "Guest updated successfully.")
        clear_guest_form()
        refresh_all()
    except ValueError as error:
        messagebox.showwarning("Invalid input.", str(error))
    except sqlite3.IntegrityError as error:
        show_database_error(error)
    except sqlite3.Error as error:
        show_database_error(error)

def delete_guest():
    try:
        guest_id = int(guest_inputs["id"].get().strip())
        if not messagebox.askyesno("Confirm deletion", "Delete this guest?"):
            return
        with database() as db:
            cursor = db.execute("DELETE FROM Guests WHERE guest_id = ?", (guest_id,))
            if cursor.rowcount == 0:
                messagebox.showwarning("Not found", "Guest ID was not found.")
                return

        messagebox.showinfo("Success", "Guest deleted.")
        clear_guest_form()
        refresh_all()
    except ValueError:
        messagebox.showwarning("Invalid input", "Enter a numeric Guest ID.")
    except sqlite3.IntegrityError:
        messagebox.showerror("Cannot delete", "Guest has a reservation, delete the reservation first.")
    except sqlite3.Error as error:
        show_database_error(error)

def select_guest(_event):
    selected = guest_table.selection()
    if not selected:
        return
    values = guest_table.item(selected[0], "values")
    for key, value in zip(("id", "first", "last", "email", "phone"), values):
        guest_inputs[key].delete(0, tk.END)
        guest_inputs[key].insert(0, value)

guest_actions = ttk.Frame(guest_tab)
guest_actions.pack(pady=5)

ttk.Button(guest_actions, text="Add guest", command=add_guest).pack(side="left", padx=4)
ttk.Button(guest_actions, text="Update selected guest", command=update_guest).pack(side="left", padx=4)
ttk.Button(guest_actions, text="Delete guest by ID", command=delete_guest).pack(side="left", padx=4)
ttk.Button(guest_actions, text="Clear form", command=clear_guest_form).pack(side="left", padx=4)

guest_search_bar = ttk.Frame(guest_tab)
guest_search_bar.pack(fill="x", padx=10, pady=5)

ttk.Label(guest_search_bar, text="Search name/email:").pack(side="left", padx=4)
guest_search_entry = ttk.Entry(guest_search_bar, width=28)
guest_search_entry.pack(side="left", padx=4)
ttk.Button(guest_search_bar, text="Search", 
           command=lambda:load_guests(guest_search_entry.get())
).pack(side="left", padx=4)
ttk.Button(guest_search_bar, text="Show all", 
           command=lambda:(guest_search_entry.delete(0, tk.END), load_guests())
).pack(side="left", padx=4)

guest_table = make_tree(guest_tab, ("ID", "First Name", "Last Name", "Email", "Phone"), (65, 140, 140, 230, 150))
guest_table.pack(fill="both", expand=True, padx=10, pady=8)
guest_table.bind("<<TreeviewSelect>>", select_guest)

# ROOMS TAB: JOIN BETWEEN Rooms AND RoomTypes

room_tab = ttk.Frame(tabs)
tabs.add(room_tab, text="Rooms")

ttk.Label(room_tab, text="Room inventory and availability", font=("Arial", 14, "bold")).pack(pady=12)

room_table = make_tree(room_tab, 
                       ("Room ID", "Room number", "Room type", "Capacity", "Price", "Status"),
                       (80, 130, 170, 100, 120, 130))

room_table.pack(fill="both", expand=True, padx=12, pady=10)

def load_rooms():
    clear_tree(room_table)
    try:
        with database() as db:
            rows = db.execute("""
            SELECT Rooms.room_id, Rooms.room_number,
                   RoomTypes.type_name, Rooms.capacity,
                   RoomTypes.price, Rooms.status
            FROM Rooms
            JOIN RoomTypes ON Rooms.type_id = RoomTypes.type_id
            ORDER BY Rooms.room_number
            """).fetchall()

        for row in rows:
            room_table.insert("", "end", values=row)
    except sqlite3.Error as error: 
        show_database_error(error)

ttk.Button(room_tab, text="Refresh rooms", command=load_rooms).pack(pady=8)

# RESERVATIONS TAB: INSERT, SELECT/JOIN, UPDATE STATUS, DELETE

reservation_tab = ttk.Frame(tabs)
tabs.add(reservation_tab, text="Reservations")

reservation_form = ttk.LabelFrame(
    reservation_tab, text="Reservation Information", padding=10)
reservation_form.pack(fill="x", padx=10, pady=8)

reservation_inputs = {}

def add_reservation_input(label, key, row, col, kind=entry):
    ttk.Label(reservation_form, text=label).grid(row=row, column=col, padx=5, pady=6, sticky="w")

    if kind == "guest":
        widget = ttk.Combobox(reservation_form, width=25, state="readonly")
    elif kind == "room":
        widget = ttk.Combobox(reservation_form, width=25, state="readonly")
    elif kind == "status":
        widget = ttk.Combobox(reservation_form, width=25, state="readonly", values=("Confirmaed", "Cancelled", "Completed"))
    else:
        widget = ttk.Entry(reservation_form, width=28)

    widget.grid(row=row, column=col + 1, padx=5, pady=6)
    reservation_inputs[key] = widget

add_reservation_input("Reservation ID (update/delete)", "id", 0, 0)
add_reservation_input("Guest", "guest", 0, 2, "guest")
add_reservation_input("Available room", "room", 1, 0, "room")
add_reservation_input("Check-in (YYYY-MM-DD)", "checkin", 1, 2)
add_reservation_input("Check-out (YYYY-MM-DD)", "checkout", 2, 0)
add_reservation_input("Status", "status", 2, 2, "status")

def refresh_reservation_choices():
    reservation_inputs["guest"]["values"] = guest_options()
    reservation_inputs["room"]["values"] = available_room_options()

def clear_reservation_form():
    for widget in reservation_inputs.values():
        if isinstance(widget, ttk.Combobox):
            widget.set("")
        else:
            widget.delete(0, tk.END)

def load_reservations(search_text=""):
    clear_tree(reservation_table)
    pattern = f"%{search_text.strip()}%"

    try:
        with database() as db: 
            rows = db.execute("""
                SELECT Reservations.reservation_id,
                       Guests.first_name || ' ' || Guests.last_name,
                       Rooms.room_number,
                       RoomTypes.type_name,
                       Reservations.check_in,
                       Reservations.check_out,
                       Reservations.status
                FROM Reservations
                JOIN Guests
                    ON Reservations.guest_id = Guests.guest_id
                JOIN Rooms
                    ON Reservations.room_id = Rooms.room_id
                JOIN RoomTypes
                    ON Rooms.type_id = RoomTypes.type_id
                WHERE Guests.first_name LIKE ?
                   OR Guests.last_name LIKE ?
                   OR Rooms.room_number LIKE ?
                   OR CAST(Reservations.reservation_id AS TEXT) LIKE ?
                ORDER BY Reservations.reservation_id
            """, (pattern, pattern, pattern, pattern)).fetchall()

        for row in rows:
            reservation_table.insert("", "end", values=row)
    except sqlite3.Error as error:
        show_database_error(error)

def add_reservation():
    try:
        guest_id = selected_id(reservation_inputs["guest"])
        room_id = selected_id(reservation_inputs["room"])
        check_in = reservation_inputs["checkin"].get().strip()
        check_out = reservation_inputs["checkout"].get().strip()
        status = reservation_inputs["status"].get().strip()

        if not status:
            raise ValueError("Choose a reservation status.")

        get_date_range(check_in, check_out)

        with database() as db:
            existing_guest_reservation = db.execute("""
                SELECT 1 FROM Reservations WHERE guest_id = ?
            """, (guest_id,)).fetchone()

            if existing_guest_reservation:
                raise ValueError("This guest already has a reservation.")

            room = db.execute("""
                SELECT status FROM Rooms WHERE room_id = ?
            """, (room_id,)).fetchone()

            if room is None or room[0] != "Available":
                raise ValueError("Choose a room whose status is Available.")

            #Eliminating overlapping bookings
            overlap = db.execute("""
                SELECT COUNT(*)
                FROM Reservations
                WHERE room_id = ?
                  AND status = 'Cancelled
                  AND check_in < ?
                  AND check_out > ?
            """, (room_id, check_out, check_in)).fetchone()[0]

            if overlap:
                raise ValueError("This room already has a reservation during those dates.")

            db.execute("""
                INSERT INTO Reservations (guest_id, room_id, check_in, check_out, status)
                VALUES (?, ?, ?, ?, ?)
            """, (guest_id, room_id, check_in, check_out, status))

        messagebox.showinfo("Success", "Reservation created.")
        clear_reservation_form()
        refresh_all()
    except ValueError as error:
        messagebox.showwarning("Invalid input", str(error))
    except sqlite3.IntegrityError as error:
        show_database_error(error)
    except sqlite3.Error as error:
        show_database_error(error)

def update_reservation_status():
    try:
        reservation_id = int(reservation_inputs["id"].get().strip())
        status = reservation_inputs["status"].get().strip()

        if status not in ("Confirmed", "Cancelled", "Completed"):
            raise ValueError("Choose Confirmed, Cancelled or Completed.")

        with database() as db:
            cursor = db.execute("""
                UPDATE Reservations
                SET status = ?
                WHERE reservation_id = ?
            """, (status, reservation_id))

            if cursor.rowcount == 0:
                messagebox.showwarning("Not found", "Reservation ID not found.")
                return

        messagebox.showinfo("Success", "Reservation status updated.")
        refresh_all()
    except ValueError as error:
        messagebox.showwarning("Invalid input", str(error))
    except sqlite3.Error as error:
        show_database_error(error)

def delete_reservation():
    try:
        reservation_id = int(reservation_inputs["id"].get().strip())

        if not messagebox.askyesno("Confirm deletion", "Delete this reservation?"):
            return

        with database() as db:
            cursor = db.execute("""
                DELETE FROM Reservations WHERE reservation_id = ?
            """, (reservation_id,))

            if cursor.rowcount == 0:
                messagebox.showwarning("Not found", "Reservation ID was not found")
                return

        messagebox.showinfo("Success", "Reservation deleted.")
        clear_reservation_form()
        refresh_all()
    except ValueError:
        messagebox.showwarning("Invalid input", "Enter a numeric Reservation ID.")
    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Cannot delete payment",
            "This reservation has a related payment."
        )
    except sqlite3.Error as error:
        show_database_error(error)

def select_reservation(_event):
    selected = reservation_table.selection()
    if not selected:
        return

    values = reservation_table.item(selected[0], "values")

    reservation_inputs["id"].delete(0, tk.END)
    reservation_inputs["id"].insert(0, values[0])

    with database() as db:
        guest = db.execute("""
            SELECT guest_id
            FROM Guests
            WHERE first_name || " " || last_name = ?
            ORDER BY guest_id
            LIMIT 1
        """, (values[1],)).fetchone()

    if guest:
        reservation_inputs["guest"].set(f"{guest[0]} | {values[1]}")

    with database() as db:
        room = db.execute("""
            SELECT room_id FROM Rooms WHERE room_number = ?
        """, (values[2],)).fetchone()

    if room:
        reservation_inputs["room"].set(f"{room[0]} | Room {values[2]}")

    reservation_inputs["checkin"].delete(0, tk.END)
    reservation_inputs["checkin"].insert(0, values[4])
    reservation_inputs["checkout"].delete(0, tk.END)
    reservation_inputs["checkout"].insert(0, values[5])
    reservation_inputs["status"].set(values[6])

reservation_actions = ttk.Frame(reservation_tab)
reservation_actions.pack(pady=5)

ttk.Button(reservation_actions, text="Add reservation", command=add_reservation).pack(side="left", padx=4)
ttk.Button(reservation_actions, text="Update reservation status", command=update_reservation_status).pack(side="left", padx=4)
ttk.Button(reservation_actions, text="Delete by ID", command=delete_reservation).pack(side="left", padx=4)
ttk.Button(reservation_actions, text="Clear form", command=clear_reservation_form).pack(side="left", padx=4)

reservation_search_bar = ttk.Frame(reservation_tab)
reservation_search_bar.pack(fill="x", padx=10, pady=5)

ttk.Label(reservation_search_bar, text="Search guest, room or reservation ID").pack(side="left", padx=4)

reservation_search_entry = ttk.Entry(reservation_search_bar, width=28)
reservation_search_entry.pack(side="left", padx=4)

ttk.Button(reservation_search_bar, text="Search", command=lambda: load_reservations(reservation_search_entry.get())).pack(side="left", padx=4)
ttk.Button(reservation_search_bar, text="Show all", command=lambda: load_reservations(reservation_search_entry.get())).pack(side="left", padx=4)

reservation_table = make_tree(
    reservation_tab, ("ID", "Guest", "Room", "Room Type", "Check-in", "Check-out", "Status"),
    (60, 160, 80, 120, 115, 115, 100)
)
reservation_table.pack(fill="both", expand=True, padx=10, pady=8)
reservation_table.bind("<<TreeviewSelect>>", select_reservation)

# REPORTS TAB; COUNT, SUM AND GROUP BY

report_tab = ttk.Frame(tabs)
tabs.add(report_tab, text="Reports")

ttk.Label(report_tab, text="Hotel summary and reports", font=("Arial", 15, "bold")).pack(pady=12)

report_table = make_tree(report_tab, ("Report", "Category", "Result"), (260, 260, 180), height=12)
report_table.pack(fill="both", expand=True, padx=15, pady=12)

def load_reports():
    clear_tree(report_table)

    try:
        with database() as db:
            guest_count = db.execute(
                "SELECT COUNT(*) FROM Guests"
            ).fetchone()[0]

            reservation_count = db.execute(
                "SELECT COUNT(*) FROM Reservations"
            ).fetchone()[0]

            payment_total = db.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM Payments
            """).fetchone()[0]

            by_room_type = db.execute("""
                SELECT RoomTypes.type_name,
                       COUNT(Reservations.reservation_id)
                FROM RoomTypes
                JOIN Rooms
                    ON RoomTypes.type_id = Rooms.type_id
                LEFT JOIN Reservations
                    ON Rooms.room_id = Reservations.room_id
                GROUP BY RoomTypes.type_id, RoomTypes.type_name
                ORDER BY RoomTypes.type_name
            """).fetchall()

        report_table.insert("", "end", values=("Total guests", "All guests", guest_count))
        report_table.insert("", "end", values=("Total reservations", "All reservations", reservation_count))
        report_table.insert("", "end", values=("Total payments", "All payments", f"{payment_total:.2f}"))

        for room_type, count in by_room_type:
            report_table.insert("", "end", values=("Reservation by room type", room_type, count))

    except sqlite3.Error as error:
        show_database_error(error)

ttk.Button(report_tab, text="Generate report", command=load_reports).pack(pady=8)

def refresh_all():
    load_guests()
    load_rooms()
    refresh_reservation_choices()
    load_reservations()
    load_reports()

try:
    refresh_all()
except (sqlite3,OSError) as error:
    messagebox.showerror("Startup error, couldn't load the database\n" f"{error}")
    root.destroy()
else:
    root.mainloop()