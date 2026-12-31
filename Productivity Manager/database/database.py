

import sqlite3 as sql

def get_db():
    db = sql.connect("database/activty.db")
    return db

def create_db():
    query = '''
CREATE TABLE IF NOT EXISTS "Activities" (
	"ID"	INTEGER NOT NULL,
	"Mode"	TEXT NOT NULL,
    "Productive" BOOL, 
	"StartTime"	INTEGER NOT NULL,
	"EndTime"	INTEGER NOT NULL,
	"Duration"	INTEGER NOT NULL,
	PRIMARY KEY("ID" AUTOINCREMENT)
);
'''
    db = get_db()
    db.execute(query)
    db.commit()
    db.close()


def insert(mode, productive, start_time, end_time, duration):
    values = (mode, productive, start_time, end_time, duration)
    query = '''
INSERT INTO Activities
(Mode, Productive, StartTime, EndTime, Duration)
VALUES
(?, ?, ?, ?, ?)
'''
    db = get_db()
    db.execute(query, values)
    db.commit()
    db.close()

    print(f"SUCCESS: {values} inserted into Activities")