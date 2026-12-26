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