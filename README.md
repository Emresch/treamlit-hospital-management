# 🏥 Hospital Appointment & Patient Tracking System

A full-stack hospital management application built with **Python (Streamlit)** and **SQLite**. This system allows administrators to manage patients, doctors, appointments, and medical records with a user-friendly interface.

## 🚀 Features
* **Database Management:** Automatically initializes SQLite database with related tables.
* **CRUD Operations:** Create, Read, Update, and Delete records for Patients and Appointments.
* **Complex Queries:** Reporting module uses **SQL JOINs** to combine data from Patients, Doctors, and Appointments tables.
* **Interactive UI:** Built with Streamlit for seamless user experience.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Framework:** Streamlit
* **Database:** SQLite3
* **Data Manipulation:** Pandas

## 📊 Database Design (ER Diagram)
The system is built on a relational schema ensuring data integrity:
* **One-to-Many:** Doctors ↔ Departments, Patients ↔ Appointments
* **Normalization:** Database is normalized to minimize redundancy.


