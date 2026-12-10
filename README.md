# IT Help Desk and Ticket Management System

A Django web application where users submit IT support tickets and technicians manage them.

## Features
- Registration, login, and logout
- Submit, view, and edit tickets (editing only while the ticket is Open)
- Technician dashboard: assign tickets, change status, add resolution notes
- Chat-style replies between user and technician
- Search and filter by status, category, and priority
- User profiles with photo upload and initials avatars
- Role-based access (users see only their own tickets)

## Technologies
Python, Django, HTML, CSS, Bootstrap, JavaScript, SQLite, Pillow

## How to run
```
python -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000

## Creating a technician
1. Register a normal user.
2. Log in to /admin with the superuser account.
3. Go to Groups, create a group named exactly `Technician`, and add that user to it.
4. That user now sees the Technician Dashboard button.

## Author
Komlan Assogba
CS3620 - Web Development, Weber State University
GitHub: https://github.com/Komlan-lang
