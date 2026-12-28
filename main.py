import sqlite3

ral = sqlite3.connect("gcash.db")
rel = ral.cursor()

rel.execute("SELECT * FROM Gcash")
print(rel.fetchall())



def insert(value):
     rel.execute("""INSERT INTO Gcash(
     Phone, Date, Name, Transaction_type, Amount, Charge, Wallet, Cash )

     VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", value)
     ral.commit()

def get(promt):
     while True:
          try:
               return int(input(promt))
          except ValueError: print('cannot be text')

while True:
    user = input("Add service: ").strip()
    if user == 'no':
        print('exiting')
        break
    elif user == 'yes':
        while True:
                Phone = input('Phone(#): ').strip()
                Date = input('Date(#): ').strip()
                Name = input('Name: ').strip()
                Transaction_type = input("Transaction_type: ").strip()
                Amount = get('Amount: ')
                Charge = get('Charge: ')
                Wallet = get('Wallet: ')
                Cash = get('Cash: ')
                value = (Phone,Date,Name,Transaction_type,Amount,Charge,Wallet,Cash)
                insert(value)
                print('finished')
                break

        


    
