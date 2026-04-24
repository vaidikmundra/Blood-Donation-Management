# PU Blood Bank

A professional **Blood Donation Management System** for managing donor records, blood inventory, and hospital blood requests with secure role-based access.

## Overview

`PU Blood Bank` is built for blood bank operations teams to:

- Maintain donor records efficiently
- Track blood stock by blood group
- Handle incoming blood requests
- Manage request approval workflow
- Control access using admin/user roles

## Core Features

- Secure authentication with hashed passwords
- Role-based authorization (`admin` and `user`)
- Donor management (create, read, delete)
- Inventory management by blood group
- Blood request creation and status updates (`Pending`, `Approved`, `Rejected`)
- Dashboard with key stats and low-stock alerts
- Relational SQLite database design
- Seeded demo dataset for quick testing

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, Bootstrap 5, CSS

## Project Structure

```text
.
├── app.py
├── schema.sql
├── seed_data.sql
├── dataset_donors.csv
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── donors.html
│   ├── inventory.html
│   ├── requests.html
│   └── users.html
└── static/
    └── style.css
```

## Database Design

The system uses a relational schema with these tables:

- `users` - authentication and role management
- `donors` - donor profile and donation metadata
- `blood_inventory` - stock levels by blood group
- `blood_requests` - hospital/patient blood requests and status

## Getting Started

### 1) Clone the repository

```bash
git clone https://github.com/<your-username>/pu-blood-bank.git
cd pu-blood-bank
```

### 2) Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3) Initialize database and seed data

```bash
python -c "from app import app, init_db; ctx=app.app_context(); ctx.push(); init_db(); print('Database initialized')"
```

### 4) Run the application

```bash
python app.py
```

### 5) Open in browser

Visit: [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Demo Credentials

- **Admin:** `admin` / `admin123`
- **User:** `staff` / `user123`

## Main Modules

- **Dashboard:** KPIs, recent requests, low-stock groups
- **Donors:** register and manage donor records
- **Inventory:** update blood units by group
- **Requests:** create and process blood requests
- **Users (Admin only):** create system users and assign roles

## Screenshots

Add screenshots here after upload:

- `docs/screenshots/login.png`
- `docs/screenshots/dashboard.png`
- `docs/screenshots/donors.png`
- `docs/screenshots/inventory.png`
- `docs/screenshots/requests.png`

Example markdown:

```md
![Login](docs/screenshots/login.png)
![Dashboard](docs/screenshots/dashboard.png)
```

## Deployment Notes

For production:

- Move `SECRET_KEY` to environment variables
- Disable Flask debug mode
- Use a production WSGI server (e.g., Gunicorn/Waitress)
- Use managed database backups

## Future Improvements

- Full donor update/edit support
- Search and filtering across donors/requests
- CSV/PDF export reports
- Email/SMS alerts for low inventory
- Audit logs for admin actions

## License

This project is open-source and available under the **MIT License**.
