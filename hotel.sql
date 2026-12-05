PRAGMA foreign_keys = ON;

-- Tables Creation

-- Guests Table
CREATE TABLE IF NOT EXISTS Guests (
    guest_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL
);

-- RoomTypes Table
CREATE TABLE IF NOT EXISTS RoomTypes (
    type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL,
    price TEXT NOT NULL
        CHECK(price > 0)
);

-- Rooms Table
CREATE TABLE IF NOT EXISTS Rooms (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT UNIQUE NOT NULL,
    type_id INTEGER NOT NULL,
    capacity INTEGER NOT NULL CHECK(capacity > 0),
    status TEXT NOT NULL DEFAULT 'Available'
        CHECK(status IN ('Available', 'Maintenance')),
    FOREIGN KEY(type_id) REFERENCES RoomTypes(type_id)
);

-- Reservations Table
CREATE TABLE IF NOT EXISTS Reservations (
    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_id INTEGER UNIQUE NOT NULL,
    room_id INTEGER NOT NULL,
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Confirmed'
        CHECK(status IN ('Confirmed', 'Cancelled', 'Completed')),
    FOREIGN KEY(guest_id) REFERENCES Guests(guest_id),
    FOREIGN KEY(room_id) REFERENCES Rooms(room_id),
    CHECK(check_in < check_out)
);

-- Payments Table
CREATE TABLE IF NOT EXISTS Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER UNIQUE NOT NULL,
    amount INTEGER NOT NULL CHECK(amount > 0),
    payment_date TEXT NOT NULL,
    payment_method TEXT NOT NULL
        CHECK(payment_method IN ('Cash', 'Card', 'Bank Transfer')),
    FOREIGN KEY(reservation_id) REFERENCES Reservations(reservation_id)
);


-- Inserting Sample Records

-- Guests
INSERT OR IGNORE INTO Guests (guest_id, first_name, last_name, email, phone)
VALUES
(1, 'John', 'Smith', 'john@gmail.com', '123456789'),
(2, 'Mary', 'Johnson', 'mary@gmail.com', '987654321'),
(3, 'David', 'Brown', 'david@gmail.com', '555666777');

-- Room Types
INSERT OR IGNORE INTO RoomTypes (type_id, type_name, price)
VALUES
(1, 'Standard', 50.00),
(2, 'Deluxe', 85.00),
(3, 'Suite', 150.00);

-- Rooms
INSERT OR IGNORE INTO Rooms (room_id, room_number, type_id, capacity, status)
VALUES
(1, '101', 1, 2, 'Available'),
(2, '102', 1, 2, 'Available'),
(3, '201', 2, 3, 'Available'),
(4, '301', 3, 4, 'Available');

-- Reservations
INSERT OR IGNORE INTO Reservations (reservation_id, guest_id, room_id, check_in, check_out, status)
VALUES
(1, 1, 1, '2026-12-10', '2026-12-13', 'Confirmed'),
(2, 2, 3, '2026-12-15', '2026-12-18', 'Confirmed');

-- Payments
INSERT OR IGNORE INTO Payments (payment_id, reservation_id, amount, payment_date, payment_method)
VALUES
(1, 1, 150.00, '2026-12-10', 'Card'),
(2, 2, 255.00, '2026-12-15', 'Cash');