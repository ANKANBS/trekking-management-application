# trekking-management-application
This is a project that allows user to book treks.

# Trekking Management System

A web-based Trekking Management System developed using **Python**, **Flask**, **Flask-SQLAlchemy**, **Jinja2**, **HTML**, **CSS**, and **Bootstrap**.

The application allows users to register, book trekking events, and track their bookings, while staff members manage assigned treks and administrators manage the complete system.

---

# Overview

The Trekking Management System is designed to simplify trekking event management through three different user roles:

- User
- Trek Staff
- Admin

Each role has its own dashboard and permissions.

---

# Features

## User

- Register and login
- Edit profile
- Search treks by
  - Trek Name
  - Location
  - Difficulty
- View available treks
- Book treks
- Cancel bookings
- View booking history
- View completed treks

---

## Trek Staff

- Secure login after admin approval
- Edit profile
- View assigned treks
- View trek participants
- Update trek details
- Search assigned treks

---

## Admin

- Admin dashboard
- Create new treks
- Edit trek information
- Delete treks
- Manage users
- Manage staff
- Approve or reject staff registration
- Blacklist and unblacklist users
- Blacklist and unblacklist staff
- Assign staff to treks
- View booking records
- View trekking history
- Search
  - Trek by Name
  - Staff by Username or ID
  - User by Username or ID

---

# Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Jinja2
- HTML5
- CSS3
- Bootstrap 5

---

# Database

The project uses SQLite.

Main tables include:

- User
- Trek
- Booking

Relationships:

- One User → Many Bookings
- One Trek → Many Bookings
- One Staff → Many Assigned Treks

---

# Project Structure

```
trekking-management-application/
│
├── applications/
│   ├── controllers.py
│   ├── database.py
│   └── models.py
│
├── instance/
│   └── projectdatabase.sqlite3
│
├── static/
│   └── style.css
│
├── templates/
│   ├── admin/
│   ├── staff/
│   ├── user/
│   ├── login.html
│   └── register.html
|
├── app.py
├── config.py
├── .gitignore
├── README.md
└── requirements.txt
```

---

# Installation

Clone the repository

```bash
git clone https://github.com/yourusername/trekking-management-application.git
```

Move into the project

```bash
cd trekking-management-application
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

# User Roles

| Role | Description |
|------|-------------|
| Admin | Complete control over the system |
| Staff | Manage assigned trekking events |
| User | Register and book trekking events |

---

# Booking Workflow

1. User registers
2. User logs in
3. User searches available treks
4. User books a trek
5. Slots decrease automatically
6. User may cancel booking
7. Slot is restored automatically
8. Trek status updates automatically based on date
9. Completed bookings become trekking history

---

# Author

**Ankan Biswas**

IITM BS in Data Science (Diploma Level)

Python | Flask | SQLAlchemy | Web Development

---

# License

This project is developed for educational purposes.
