Bank Management System

A web-based Bank Management System developed using Python, Flask, HTML, CSS, and JavaScript. The application provides basic banking operations through a web interface.

Features

- User registration and login
- Account dashboard
- Deposit money
- Withdraw money
- Transfer money between accounts
- Transaction history
- Account profile management
- Session-based authentication

Technologies Used

Technology| Purpose
Python| Backend development
Flask| Web framework
HTML5| Structure
CSS3| Styling
JavaScript| Client-side functionality
JSON| Data storage

Project Structure
Bank-Management/
│
├── app.py
├── jsonHandler.py
├── accounts.json
│
├── dashboard.html
├── dashboard.css
├── loginPage.html
├── loginPage.css
│
├── account.html
├── deposit.html
├── withdraw.html
├── transfer.html
├── transiction.html
│
└── script.js

Installation and Setup
Clone the Repository
git clone https://github.com/virenpratapchauhan/Bank-Management.git
Navigate to the Project Directory
cd Bank-Management
Install Dependencies
pip install Flask
Run the Application
python app.py

Access the Application
Open the following URL in your browser:
http://127.0.0.1:5000

Application Modules
Authentication: Handles user registration and login.
Dashboard: Displays account information and available balance.
Transactions: Provides deposit, withdrawal, and money transfer operations.
Transaction History: Displays previously performed transactions.
Profile Management: Allows users to manage their account information.

Project Objective
The purpose of this project is to implement fundamental banking operations while demonstrating concepts of Python programming, Flask development, frontend technologies, session management, and JSON-based data handling.

Security Disclaimer
This project is intended for educational purposes only. It is not designed or certified for real-world banking operations.
Production deployment would require additional security controls, secure password storage, database transactions, and proper data protection.

Author
Viren Pratap Chauhan

GitHub: https://github.com/virenpratapchauhan
