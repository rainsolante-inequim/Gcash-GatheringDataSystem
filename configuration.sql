DROP TABLE IF EXISTS Gcash;

CREATE TABLE Gcash(
    ID INTEGER primary key,
    Phone TEXT,
    Date TEXT,
    Name TEXT,
    Transaction_type TEXT,
    Amount INTEGER,
    Charge INTEGER,
    Wallet INTEGER,
    Cash INTEGER
);

INSERT INTO Gcash(
    ID, Phone, Date, Name, Transaction_type,
    Amount, Charge, Wallet, Cash
)
VALUES (
    1, '09653199439', '12/27/26', 'Rinnie', 'Cash-out', 0000, 0000, 0000, 0000 
)