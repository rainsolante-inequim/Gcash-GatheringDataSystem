import os
import sqlite3
from datetime import date

# Always use the gcash.db that sits beside this file
folder = os.path.dirname(os.path.abspath(__file__))
ral = sqlite3.connect(os.path.join(folder, "gcash.db"))
rel = ral.cursor()

rel.execute("""CREATE TABLE IF NOT EXISTS Gcash(
    ID INTEGER PRIMARY KEY,
    Phone TEXT,
    Date TEXT,
    Name TEXT,
    Transaction_type TEXT,
    Amount INTEGER,
    Charge INTEGER,
    Wallet INTEGER,
    Cash INTEGER
)""")
ral.commit()

TYPES = ["Cash-in", "Cash-out", "Load"]


def get(prompt):
    while True:
        try:
            number = int(input(prompt))
            if number >= 0:
                return number
            print("cannot be negative")
        except ValueError:
            print("whole numbers only")


def get_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("cannot be empty")


def get_date():
    while True:
        text = input("Date YYYY-MM-DD (Enter = today): ").strip()
        if not text:
            return date.today().isoformat()
        try:
            return date.fromisoformat(text).isoformat()
        except ValueError:
            print("use YYYY-MM-DD")


def get_type():
    while True:
        text = input("Type (Cash-in, Cash-out, Load): ").strip().lower()
        for kind in TYPES:
            if text == kind.lower():
                return kind
        print("invalid type")


def show(rows):
    if not rows:
        print("no records")
        return
    line = "{:<4} {:<13} {:<10} {:<15} {:<8} {:>8} {:>6} {:>8} {:>8}"
    print(line.format("ID", "Phone", "Date", "Name", "Type",
                      "Amount", "Charge", "Wallet", "Cash"))
    for row in rows:
        print(line.format(*row))


def add():
    value = (
        get_text("Phone: "), get_date(), get_text("Name: "), get_type(),
        get("Amount: "), get("Charge: "), get("Wallet: "), get("Cash: "),
    )
    rel.execute("""INSERT INTO Gcash(
        Phone, Date, Name, Transaction_type, Amount, Charge, Wallet, Cash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", value)
    ral.commit()
    print("saved")


def view():
    rel.execute("SELECT * FROM Gcash ORDER BY Date, ID")
    show(rel.fetchall())


def search_date():
    rel.execute("SELECT * FROM Gcash WHERE Date = ? ORDER BY ID", (get_date(),))
    show(rel.fetchall())


def search_type():
    rel.execute("SELECT * FROM Gcash WHERE Transaction_type = ? ORDER BY Date, ID",
                (get_type(),))
    show(rel.fetchall())


def summary():
    rel.execute("""SELECT Transaction_type, COUNT(*), SUM(Amount), SUM(Charge)
                   FROM Gcash GROUP BY Transaction_type""")
    rows = rel.fetchall()
    if not rows:
        print("no records")
    for kind, count, amount, charge in rows:
        print(f"{kind}: {count} transactions, amount {amount}, charges {charge}")


def delete():
    number = get("ID to delete: ")
    rel.execute("SELECT * FROM Gcash WHERE ID = ?", (number,))
    rows = rel.fetchall()
    show(rows)
    if rows and input("Delete this? (yes/no): ").strip().lower() == "yes":
        rel.execute("DELETE FROM Gcash WHERE ID = ?", (number,))
        ral.commit()
        print("deleted")


def edit():
    number = get("ID to edit: ")
    rel.execute("SELECT * FROM Gcash WHERE ID = ?", (number,))
    rows = rel.fetchall()
    show(rows)
    if rows:
        value = (
            get_text("Phone: "), get_date(), get_text("Name: "), get_type(),
            get("Amount: "), get("Charge: "), get("Wallet: "), get("Cash: "),
            number,
        )
        rel.execute("""UPDATE Gcash SET Phone = ?, Date = ?, Name = ?,
            Transaction_type = ?, Amount = ?, Charge = ?, Wallet = ?, Cash = ?
            WHERE ID = ?""", value)
        ral.commit()
        print("updated")


actions = {"1": add, "2": view, "3": search_date,
           "4": search_type, "5": summary, "6": delete, "7": edit}

while True:
    print("\n1 Add  2 View  3 By date  4 By type  5 Summary  6 Delete  7 Edit  0 Exit")
    choice = input("Choose: ").strip()
    if choice == "0":
        break
    elif choice in actions:
        actions[choice]()
    else:
        print("pick a number from the menu")

ral.close()