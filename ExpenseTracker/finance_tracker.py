
from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
from datetime import date, datetime
import pandas as pd

# create the helper functions

def get_db(): # returns the database . creates it if it doesnt exist
    db = sqlite3.connect("storage/database/finance.db") # creates db if it doesnt exist
    print("Opened database successfully");
    return db

def create_tables(): # creates Transactions(ID, Date, Category, Amount, Notes)
    db = get_db()
    query = """
CREATE TABLE IF NOT EXISTS "Transactions" (
	"TransactionID"	INTEGER NOT NULL UNIQUE,
	"Date"	TEXT NOT NULL,
	"Category"	TEXT NOT NULL,
    "TransactionType"	INTEGER NOT NULL CHECK("TransactionType" IN (1, -1)),
	"Amount"	REAL NOT NULL,
	"Notes"	TEXT,
	PRIMARY KEY("TransactionID" AUTOINCREMENT)
);
""" 
    db.execute(query)
    db.close()
    print("Tables created successfully!")
    return

def csv_extract(file):
    '''
take in the file(MUST BE A CSV FILE)
returns an csv file as a list of tuples

[(value00, value01),
(value10, value11)]
    '''
    df = pd.read_csv(file) # converts .csv to dataframe
    df = df[['Date','Category','TransactionType','Amount','Notes']]
    print(df)
    return list(df.itertuples(index=False, name=None))

def dbs_csv_extract(file): # made by chatgpt
    '''
take a .csv file by DBS and returns a list of tuples
    '''


    df = pd.read_csv(file, skiprows=8)
    df = df[["Transaction Date","Debit Amount","Credit Amount"]]

    # Convert dates
    df["Transaction Date"] = pd.to_datetime(
        df["Transaction Date"],
        format="%d %b %Y"
    ).dt.strftime("%Y-%m-%d")

    # Convert debit and credit amounts to numbers
    debit = pd.to_numeric(df["Debit Amount"], errors="coerce")
    credit = pd.to_numeric(df["Credit Amount"], errors="coerce")

    transaction_type = credit.notna().astype(int) - debit.notna().astype(int)
    # Determine transaction amount
    amount = debit.combine_first(credit)

    # Construct new DataFrame
    new_df = pd.DataFrame({
        "Date": df["Transaction Date"],
        "Category": "",
        "TransactionType": transaction_type,
        "Amount": amount,
        "Notes": ""
    })

    return list(new_df.itertuples(index=False, name=None))
    

# create db
create_tables()

# create the webapp backend

app = Flask(__name__) 

@app.route('/')
def home():
    print(f"request.method for /: {request.method}")

    # retrieve balance amount from db
    db = get_db()
    balance = db.execute('''
        SELECT SUM(TransactionType * Amount)
        FROM Transactions
    ''').fetchone()[0]
    db.close()
    if balance is None:
        balance = 0

    return render_template('home.html',
                           balance=balance)

@app.route('/form/', methods=['GET','POST'])
def form():
    print(f"request.method for /form/: {request.method}")
    if request.method == "GET":
        return render_template("form.html")
    elif request.method == "POST":
        print(request.form)
        # getting the raw values
        date_parts = request.form['date'] 
        category = request.form['category']
        trans_type = request.form['trans_type']
        amount = request.form['amount']
        notes = request.form['notes']

        # processing raw values
        date_parts = date_parts.split("-")
        date_ = date(
            int(date_parts[0]),
            int(date_parts[1]),
            int(date_parts[2])
        )
        amount = float(amount)
        trans_type = int(trans_type)
        values_ = (date_, category, trans_type, amount, notes)
        print(values_)  

        # INSERTION  
        query = '''
INSERT INTO Transactions
(Date,Category,TransactionType,Amount,Notes)
VALUES
(?,?,?,?,?)
        '''
        db = get_db()
        db.execute(query, values_)
        db.commit()
        db.close()
        print(f"Values {values_} have been successfully uploaded into the database!")

    # # Redirect to results page
    # return redirect(url_for("result"))

    # show success screen
    return render_template("success.html",
                           date_=date_, 
                           category=category, 
                           trans_type=trans_type,
                           amount=amount,
                           notes=notes)

@app.route('/result/', methods=['GET'])
def result():
    if request.method=="GET":
        query = '''
    SELECT * FROM Transactions
    '''
        db = get_db()
        cursor = db.execute(query)
        data = cursor.fetchall()
        db.close()
        print("Data successfully retrieved from database!")
        # print(data)

        # render the export page and pass data
        return render_template("result.html",
                               data=data)

@app.route('/update/<int:trans_id>', methods=['GET','POST'])
def update(trans_id):
    print(f"request.method for /update/: {request.method}")
    if request.method == "GET":
        # retrieve the values to be updated
        query ="SELECT * FROM Transactions WHERE TransactionID = ?;"
        db = get_db()
        cursor = db.execute(query,(int(trans_id),))
        row = cursor.fetchone()

        if row is None:
            return("<p>No Transaction with this ID exists</p>")
        cursor.close()
        db.close()
        
        # render update.html to get the new values
        (id, date_, category, trans_type, amount, notes) = row
        return render_template("update.html",
                                trans_id=id,
                                date_=date_, 
                                category=category, 
                                trans_type = trans_type,
                                amount=amount,
                                notes=notes) 
    elif request.method == "POST":
        # get new values
        date_parts = request.form['date'] 
        category = request.form['category']
        trans_type = request.form['trans_type']
        amount = request.form['amount']
        notes = request.form['notes']

        # processing raw values
        date_parts = date_parts.split("-")
        date_ = date(
            int(date_parts[0]),
            int(date_parts[1]),
            int(date_parts[2])
        )
        amount = float(amount)
        trans_type = int(trans_type)
        values_ = (date_, category, trans_type, amount, notes)
        print(values_)

        # update the values in the database
        query = '''
UPDATE Transactions
SET
Date = ?,
Category = ?,
TransactionType = ?,
Amount = ?,
Notes = ?
WHERE TransactionID = ?
        '''
        values = (date_, category, trans_type, amount, notes, trans_id)
        db = get_db()
        db.execute(query, values)
        db.commit()
        db.close()
        print(f"Transaction with ID {trans_id} has been updated with new values!")
        

        # redirect to result page
        return redirect(url_for("result"))

@app.route('/delete/<int:trans_id>/', methods=['GET','POST'])
def delete(trans_id):
    print(f"request.method for /delete/: {request.method}")
    if request.method == "GET":
        # retrieve the values to be deleted
        query ="SELECT * FROM Transactions WHERE TransactionID = ?;"
        db = get_db()
        cursor = db.execute(query,(int(trans_id),))
        row = cursor.fetchone()
        if row is None:
            return("<p>No Transaction with this ID exists</p>")
        cursor.close()
        db.close()

        # render delete.html to confirm the user wants to delete the values
        (trans_id, date_, category, trans_type, amount, notes) = row
        return render_template("delete.html",
                                trans_id=trans_id,
                                date_=date_, 
                                category=category, 
                                trans_type = trans_type,
                                amount=amount,
                                notes=notes) 

    elif request.method == "POST":
        # delete the values from database
        query = "DELETE FROM Transactions WHERE TransactionID = ?;"
        db = get_db()
        db.execute(query,(int(trans_id),))
        db.commit()
        db.close()
        print(f"Transaction {trans_id} has been successfully deleted!")

        # redirect to results page
        return redirect(url_for("result"))

@app.route('/upload/', methods=['GET', 'POST'])
def upload():
    print(f"request.method for /upload/: {request.method}")
    if request.method == "GET":
        return render_template("upload.html")
    elif request.method == "POST":
        # extract the values
        print(request.files)
        file = request.files["trans_file"]
        if file is None or file.filename == "":
            return "No file selected", 400
        try: 
            data = csv_extract(file)
        except (KeyError):
            file.seek(0)
            data = dbs_csv_extract(file)
        # print(data)
        # insert the values into database
        query = '''
INSERT INTO Transactions
(Date,Category,TransactionType,Amount,Notes)
VALUES
(?,?,?,?,?)
        '''
        db = get_db()
        for values_ in data:
            db.execute(query, values_)
        db.commit()
        db.close()
        print(f"Values in {file.filename} have been successfully uploaded into the database!")

        # redirect to results page
        return redirect(url_for('result'))
    
@app.route('/export/', methods=['POST'])
def export():
    # get data 
    query = "SELECT * FROM Transactions"
    db = get_db()
    cursor = db.execute(query)
    data = cursor.fetchall()
    db.close()
    print("Data successfully retrieved from database!")

    # cast it as a dataframe and export to csv
    df = pd.DataFrame(data, 
                      columns=['TransactionID','Date','Category','TransactionType','Amount','Notes'])
    df = df.set_index('TransactionID')

    # filename should have the current time
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    filename = f"TransactionHistory_{timestamp}.csv"
    filepath = f"storage/csv/{filename}"
    df.to_csv(filepath) 

    # send file to client
    return send_file(
            filepath, # Location of the CSV on server
            as_attachment=True, # Tells the browser to download 
            download_name=filename, # Filename presented to the client
            mimetype='text/csv' # defines filetype
        )

if __name__ == "__main__":
    app.run(debug=True, port=5000)

