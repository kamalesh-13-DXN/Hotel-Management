import tkinter as tk
from tkinter import messagebox
import mysql.connector

# ------------------ MySQL Connection ------------------
try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Krish444&00",
        database="hotel_db",
        auth_plugin="mysql_native_password"  # ✅ Ensures compatibility
    )
    cursor = db.cursor()
except mysql.connector.Error as err:
    print(f"MySQL Connection Error: {err}")
    exit()

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_no INT NOT NULL,
    guest_name VARCHAR(100) NOT NULL
)
""")
db.commit()

# ------------------ Room Data ------------------
rooms = {101: "Available", 102: "Available", 103: "Available", 104: "Available", 105: "Available"}

# ------------------ Load Bookings from DB ------------------
cursor.execute("SELECT room_no, guest_name FROM bookings")
for room_no, guest in cursor.fetchall():
    if room_no in rooms:
        rooms[room_no] = "Booked"

# ------------------ Functions ------------------
def update_room_buttons():
    for room_no, btn in room_buttons.items():
        btn.config(bg="lightgreen" if rooms[room_no] == "Available" else "tomato")
    lbl_available.config(text=f"Available Rooms: {sum(r == 'Available' for r in rooms.values())}")

def book_room(room_no):
    if rooms[room_no] == "Booked":
        messagebox.showerror("Error", f"Room {room_no} already booked!")
        return
    name = entry_name.get().strip()
    if not name:
        messagebox.showerror("Error", "Enter guest name!")
        return
    try:
        cursor.execute("INSERT INTO bookings (room_no, guest_name) VALUES (%s, %s)", (room_no, name))
        db.commit()
        rooms[room_no] = "Booked"
        update_room_buttons()
        messagebox.showinfo("Success", f"Room {room_no} booked for {name}!")
        entry_name.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def view_bookings():
    cursor.execute("SELECT room_no, guest_name FROM bookings")
    rows = cursor.fetchall()
    if not rows:
        messagebox.showinfo("Bookings", "No bookings yet!")
    else:
        messagebox.showinfo("Current Bookings", "\n".join([f"Room {r[0]} - {r[1]}" for r in rows]))

def checkout_room():
    room_no = entry_checkout.get().strip()
    if not room_no.isdigit():
        messagebox.showerror("Error", "Enter a valid room number!")
        return
    room_no = int(room_no)
    if room_no not in rooms:
        messagebox.showerror("Error", "Room does not exist!")
        return
    if rooms[room_no] == "Available":
        messagebox.showerror("Error", f"Room {room_no} is not booked!")
        return
    try:
        cursor.execute("DELETE FROM bookings WHERE room_no = %s", (room_no,))
        db.commit()
        rooms[room_no] = "Available"
        update_room_buttons()
        messagebox.showinfo("Check-out", f"Room {room_no} checked out successfully!")
        entry_checkout.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

# ------------------ GUI Setup ------------------
root = tk.Tk()
root.title("🏨 Hotel Management System (MySQL)")
root.geometry("420x420")
root.config(bg="#f0f8ff")

tk.Label(root, text="Guest Name:", bg="#f0f8ff", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10)
entry_name = tk.Entry(root, width=20)
entry_name.grid(row=0, column=1, padx=10, pady=10)

room_buttons = {}
row, col = 1, 0
for room_no in rooms:
    btn = tk.Button(root, text=f"Room {room_no}", width=12, height=2,
                    command=lambda r=room_no: book_room(r))
    btn.grid(row=row, column=col, padx=10, pady=10)
    room_buttons[room_no] = btn
    col += 1
    if col == 3:
        col = 0
        row += 1

tk.Label(root, text="Check-out Room No:", bg="#f0f8ff", font=("Arial", 10, "bold")).grid(row=row+1, column=0, padx=10, pady=10)
entry_checkout = tk.Entry(root, width=10)
entry_checkout.grid(row=row+1, column=1, padx=10, pady=10)
tk.Button(root, text="Check-out", bg="violet", command=checkout_room).grid(row=row+1, column=2, padx=10, pady=10)

tk.Button(root, text="View Bookings", width=20, bg="lightblue", command=view_bookings).grid(row=row+2, column=0, columnspan=3, pady=10)

lbl_available = tk.Label(root, text="", bg="#f0f8ff", font=("Arial", 11, "bold"), fg="darkgreen")
lbl_available.grid(row=row+3, column=0, columnspan=3, pady=10)

update_room_buttons()
root.mainloop()
