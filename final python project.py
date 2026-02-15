import sqlite3
import tkinter as tk
from tkinter import messagebox
import qrcode
from PIL import Image, ImageTk
from datetime import datetime

conn = sqlite3.connect("restaurant.db")
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    items TEXT,
    total REAL,
    date TEXT
)''')
conn.commit()

menu_items = {
    "Pizza": 12, "Burger": 10, "Pasta": 11,
    "Salad": 8, "Soda": 3, "Steak": 20, "Fries": 4
}

root = tk.Tk()
root.title("Restaurant Menu")
root.geometry("400x600")
selected_items = {}

def add_item(item):
    if item in selected_items:
        selected_items[item] += 1
    else:
        selected_items[item] = 1
    update_order_text()

def remove_item(item):
    if item in selected_items:
        selected_items[item] -= 1
        if selected_items[item] <= 0:
            del selected_items[item]
    update_order_text()

def update_order_text():
    order_text = ""
    total = 0
    for item, qty in selected_items.items():
        price = menu_items[item] * qty
        order_text += f"{item} x{qty} = ${price}\n"
        total += price
    order_text += f"\nTotal: ${total}"
    order_label.config(text=order_text)

def finalize_order():
    if not selected_items:
        messagebox.showwarning("Warning", "No items selected!")
        return
    order_summary = ", ".join([f"{item}x{qty}" for item, qty in selected_items.items()])
    total = sum(menu_items[item]*qty for item, qty in selected_items.items())
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO orders (items, total, date) VALUES (?, ?, ?)",
              (order_summary, total, date))
    conn.commit()
    qr_data = f"Order: {order_summary}\nTotal: ${total}\nDate: {date}"
    qr = qrcode.QRCode(box_size=10, border=2)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save("order_qr.png")
    qr_img = Image.open("order_qr.png").resize((200, 200))
    qr_photo = ImageTk.PhotoImage(qr_img)
    qr_label.config(image=qr_photo)
    qr_label.image = qr_photo
    messagebox.showinfo("Order Completed", "Order saved and QR Code generated!")
    selected_items.clear()
    update_order_text()

tk.Label(root, text="Menu", font=("Arial", 16, "bold")).pack(pady=10)
for item, price in menu_items.items():
    frame = tk.Frame(root)
    frame.pack(pady=2)
    tk.Label(frame, text=f"{item} - ${price}", width=15, anchor="w").pack(side="left")
    tk.Button(frame, text="+", command=lambda i=item: add_item(i)).pack(side="left")
    tk.Button(frame, text="-", command=lambda i=item: remove_item(i)).pack(side="left")

order_label = tk.Label(root, text="Your order will appear here", justify="left")
order_label.pack(pady=20)
tk.Button(root, text="Finalize Order", command=finalize_order, bg="green", fg="white").pack(pady=10)
qr_label = tk.Label(root)
qr_label.pack(pady=10)

root.mainloop()
conn.close()