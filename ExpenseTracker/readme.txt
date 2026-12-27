


Project Name: Expense Tracker
Date Started: 2026-12-15

Description: 
# Personal Finance Tracking Web Application

## 1. Purpose
- A web-based personal finance tracking application.
- Allows users to record, manage and monitor their personal income and expenditure.
- Provides a centralised database for storing financial transactions.
- Designed to be accessible through a web browser.

## 2. Main Features

### A. Home Page
- Serves as the main navigation page.
- Provides access to the different functionalities of the application.

### B. Insert New Transaction
- Allows users to record new financial transactions.
- Users can input:
  - Transaction date
  - Transaction category
  - Transaction amount
  - Transaction description
  - Transaction type (Money In or Money Out)
- Validates user input before inserting records into the database.
- Automatically assigns a unique transaction ID.
- Saves submitted transactions into the SQLite database.

### C. View Transactions
- Retrieves and displays existing transactions from the database.
- Displays relevant transaction information:
  - Transaction ID
  - Date
  - Category
  - Amount
  - Description
  - Transaction type
- Allows users to browse their transaction history.
- Provides access to transaction update and deletion functions.

### D. Update Transactions
- Allows users to modify previously recorded transactions.
- Retrieves the selected transaction using its unique ID.
- Displays existing transaction information in an editable form.
- Validates updated information before saving changes.
- Updates the corresponding database record.

### E. Delete Transactions
- Allows users to remove previously recorded transactions.
- Identifies the transaction using its unique ID.
- Requests confirmation before deleting a record.
- Removes the selected transaction from the database.

## 3. Technical Implementation
- **Frontend:** HTML and CSS for the user interface.
- **Backend:** Python and Flask for application logic and handling HTTP requests.
- **Database:** SQLite3 for persistent storage of financial transactions.
- **Date handling:** Python's datetime module for date validation, manipulation and formatting.
- **Database operations:** SQL queries for inserting, retrieving, updating and deleting records.

    

