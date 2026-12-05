import sqlite3
import os

DB_PATH = r"C:\Users\msagr\Documents\.SAGRID\.EUL\COMP 337 (RDBMS)\HotelReservationManagement\hotel.db"

# Database Connection

def connect_database():
    try: 
        db = sqlite3.connect(DB_PATH)
        db.execute("PRAGMA foreign_keys = ON")

        print("Database connected.")
        return db

    except sqlite3.Error as error:
        print("Database connection error: ", error)
        return None

# SELECT QUERY, displays all rooms and their types

def display_rooms(db):
    cursor = None

    try:
        query = """
            SELECT Rooms.room_id,
                   Rooms.room_number,
                   RoomTypes.type_name,
                   Rooms.capacity,
                   RoomTypes.price,
                   Rooms.status
            FROM Rooms JOIN RoomTypes ON Rooms.type_id = RoomTypes.type_id
        """
       
        cursor = db.execute(query)
        rooms = cursor.fetchall()

        print("\n HOTEL ROOMS \n")

        if not rooms:
            print("No rooms found.")
            return

        print(f"{'ID':<5}{'Room':<10}{'Type':<15}{'Capacity':<10}{'Price':<10}{'Status'}")

        for room in rooms:
            print(f"{room[0]:<5}{room[1]:<10}{room[2]:<15}{room[3]:<10}{room[4]:<10}{room[5]}")

    except sqlite3.Error as error:
        print("Display Error: ", error)

    finally:
        if cursor:
            cursor.close()

# INSERT QUERY, accepts user input and executes the query to register a new user

def register_guest(db):
    cursor = None

    try: 
        print("\n REGISTER NEW GUEST \n")

        first_name = input("Enter first name: ").strip()
        last_name = input("Enter last name: ").strip()
        email = input("Enter email: ").strip()
        phone = input("Enter phone: ").strip()
        
        if not first_name or not last_name:
            print("First and Last name required.")
            return

        query = """
            INSERT INTO Guests (first_name, last_name, email, phone)
            VALUES (?, ?, ?, ?)
        """
        cursor = db.execute( query, (first_name, last_name, email, phone))

        db.commit()

        print("Guest registered successfully.")
        print("Guest ID:", cursor.lastrowid)

    except sqlite3.IntegrityError as error:
        db.rollback()
        print("Can't register guest.")
        print("Details: ", error)

    except sqlite3.Error as error:
        db.rollback()
        print("Database error: ", error)

    finally:
        if cursor:
            cursor.close()

# PARAMETRISED SELECT, query to search for a guest

def search_guest(db):
    cursor = None

    try:
        print("\n SEARCH GUEST \n")

        email = input("Enter guest email: ").strip()

        query = """
            SELECT guest_id, first_name, last_name, email, phone
            FROM Guests WHERE email = ?
        """

        cursor = db.execute(query, (email,))
        guest = cursor.fetchone()

        if guest:
            print("\nGuest found.")
            print("Guest ID: ", guest[0])
            print("First name: ", guest[1])
            print("Last name: ", guest[2])
            print("Email: ", guest[3])
            print("Phone: ", guest[4])
        else:
            print("\nNo guest found.")

    except sqlite3.Error as error:
        print("Search error: ", error)

    finally:
        if cursor:
            cursor.close()

# SELECT QUERY, displays all reservations

def display_reservations(db):
    cursor = None

    try:
        query = """
            SELECT 
                Reservations.reservation_id,
                Guests.first_name,
                Guests.last_name,
                Rooms.room_number,
                Reservations.check_in,
                Reservations.check_out,
                Reservations.status
            FROM Reservations 
            JOIN Guests
                ON Reservations.guest_id = Guests.guest_id
            JOIN Rooms
                ON Reservations.room_id = Rooms.room_id
            ORDER BY Reservations.reservation_id
        """

        cursor = db.execute(query)
        reservations = cursor.fetchall()

        print("\n ALL RESERVATIONS \n")

        if not reservations:
            print("No reservations found.")
            return

        for reservation in reservations:
            print("\nReservation ID: ", reservation[0])
            print("Guest: ", reservation[1], reservation[2])
            print("Room number: ", reservation[3])
            print("Check-in: ", reservation[4])
            print("Check-out: ", reservation[5])
            print("Status: ", reservation[6])

    except sqlite3.Error as error:
        print("Dispay Error: ", error)

    finally:
        if cursor:
            cursor.close()

# UPDATE QUERY, updates a reservation

def update_reservation(db):
    cursor = None

    try: 
        print("\n UPDATE RESERVATION \n")

        reservation_id = int(input("Enter reservation id: "))

        print("\nAvailable statuses:")
        print("1. Confirmed")
        print("2. Cancelled")
        print("3. Completed")

        choice = input("Choose new status: ")

        statuses = {"1": "Confirmed", "2": "Cancelled", "3": "Completed"}

        if choice not in statuses: 
            print("Invalid status.")
            return

        new_status = statuses[choice]

        query = """
            UPDATE Reservations SET status = ? WHERE reservation_id = ?
        """

        cursor = db.execute(query, (new_status, reservation_id))

        if cursor.rowcount == 0:
            db.rollback()
            print("Reservation id not found.")
        else:
            db.commit()
            print("Reservation status updated successfully.")

    except ValueError:
        db.rollback()
        print("Enter a valid reservation id.")

    except sqlite3.Error as error:
        db.rollback()
        print("Update error: ", error)

    finally:
        if cursor:
            cursor.close()

# CHOICE LIST

def main():
    db = connect_database()
    
    cursor = db.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    print("\nTables found:")

    for table in cursor.fetchall():
        print(table[0])

    cursor.close()

    if db is None:
        return

    try:
        while True:

            print("\n HOTEL RESERVATION MANAGEMENT \n")
            print("----------------------------------")

            print("1. Register new guest.")
            print("2. Display available rooms.")
            print("3. Search for a guest.")
            print("4. Display all reservations.")
            print("5. Update a reservation.")
            print("6. Exit.")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                register_guest(db)

            elif choice == "2":
                display_rooms(db)

            elif choice == "3":
                search_guest(db)

            elif choice == "4":
                display_reservations(db)

            elif choice == "5":
                update_reservation(db)

            elif choice == "6":
                print("\nExiting System.")
                break

            else:
                print("Invalid choice. Choose from 1-6.")

    finally:
        db.close()
        print("Database connection closed.")

if __name__ == "__main__":
    main()