import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- 1. DATABASE CONNECTION AND SETUP FUNCTIONS ---

def create_connection():
    """Creates a database connection."""
    conn = sqlite3.connect('hospital.db')
    return conn

def init_db():
    """Creates database tables and inserts sample data."""
    conn = create_connection()
    c = conn.cursor()
    
    # --- TABLE CREATION ---    
    
    # Departments
    c.execute('''CREATE TABLE IF NOT EXISTS Departments (
                    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    location TEXT
                )''')

    # Doctors
    c.execute('''CREATE TABLE IF NOT EXISTS Doctors (
                    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    specialty TEXT,
                    dept_id INTEGER,
                    FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
                )''')

    # Patients
    c.execute('''CREATE TABLE IF NOT EXISTS Patients (
                    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    gender TEXT,
                    phone TEXT
                )''')

    # Appointments
    c.execute('''CREATE TABLE IF NOT EXISTS Appointments (
                    app_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER,
                    doctor_id INTEGER,
                    app_date DATE,
                    app_time TIME,
                    status TEXT DEFAULT 'Scheduled',
                    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
                    FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id)
                )''')

    # MedicalRecords
    c.execute('''CREATE TABLE IF NOT EXISTS MedicalRecords (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_id INTEGER,
                    diagnosis TEXT,
                    prescription TEXT,
                    FOREIGN KEY (app_id) REFERENCES Appointments(app_id)
                )''')

    # --- INSERT SAMPLE DATA (Only if tables are empty) ---
    
    # Departments
    c.execute("SELECT count(*) FROM Departments")
    if c.fetchone()[0] == 0:
        departments = [
            ('Cardiology', 'Block A, Floor 1'),
            ('Neurology', 'Block A, Floor 2'),
            ('Orthopedics', 'Block B, Ground Floor'),
            ('Ophthalmology', 'Block C, Floor 1'),
            ('Internal Medicine', 'Block B, Floor 2')
        ]
        c.executemany("INSERT INTO Departments (name, location) VALUES (?, ?)", departments)

    # Doctors
    c.execute("SELECT count(*) FROM Doctors")
    if c.fetchone()[0] == 0:
        doctors = [
            ('Dr. Sarah Mitchell', 'Cardiologist', 1),
            ('Dr. James Wilson', 'Neurologist', 2),
            ('Dr. Emily Chen', 'Orthopedist', 3),
            ('Dr. Robert Brown', 'Ophthalmologist', 4),
            ('Dr. Linda Davis', 'Internist', 5)
        ]
        c.executemany("INSERT INTO Doctors (name, specialty, dept_id) VALUES (?, ?, ?)", doctors)

    # Patients
    c.execute("SELECT count(*) FROM Patients")
    if c.fetchone()[0] == 0:
        patients = [
            ('John Doe', 45, 'Male', '555-0101'),
            ('Jane Smith', 32, 'Female', '555-0102'),
            ('Michael Johnson', 50, 'Male', '555-0103'),
            ('Emily White', 29, 'Female', '555-0104'),
            ('David Miller', 60, 'Male', '555-0105')
        ]
        c.executemany("INSERT INTO Patients (name, age, gender, phone) VALUES (?, ?, ?, ?)", patients)

    # Appointments
    c.execute("SELECT count(*) FROM Appointments")
    if c.fetchone()[0] == 0:
        appointments = [
            (1, 1, '2025-12-20', '09:00'), # John -> Dr. Sarah
            (2, 2, '2025-12-21', '10:30'), # Jane -> Dr. James
            (3, 3, '2025-12-22', '11:00'), # Michael -> Dr. Emily
            (4, 4, '2025-12-23', '14:00'), # Emily -> Dr. Robert
            (5, 5, '2025-12-24', '09:30')  # David -> Dr. Linda
        ]
        c.executemany("INSERT INTO Appointments (patient_id, doctor_id, app_date, app_time) VALUES (?, ?, ?, ?)", appointments)

    # MedicalRecords
    c.execute("SELECT count(*) FROM MedicalRecords")
    if c.fetchone()[0] == 0:
        records = [
            (1, 'Hypertension', 'Low sodium diet, Lisinopril 10mg'),
            (2, 'Chronic Migraine', 'Painkillers, Rest in dark room'),
            (3, 'Knee Fracture', 'Cast application, Physical therapy'),
            (4, 'Myopia', 'Prescription glasses, Yearly checkup'),
            (5, 'Type 2 Diabetes', 'Metformin, Sugar-free diet')
        ]
        c.executemany("INSERT INTO MedicalRecords (app_id, diagnosis, prescription) VALUES (?, ?, ?)", records)
    
    conn.commit()
    conn.close()

# --- 2. HELPER FUNCTIONS ---

def get_data(table_name):
    "Fetches all data from the selected table."
    conn = create_connection()
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    conn.close()
    return df

# --- 3. STREAMLIT INTERFACE ---

def main():
    # Page Settings
    st.set_page_config(page_title="Hospital Management System", layout="wide")
    
    # Title
    st.title("Hospital Appointment and Patient Tracking System")
    st.markdown("---")

    # Sidebar
    st.sidebar.title("Menu")
    menu_options = ["Home (View Data)", "Add (Insert)", "Update", "Delete", "Reporting (SQL Join)"]
    choice = st.sidebar.selectbox("Select an action", menu_options)

    # --- MENU: HOME (VIEW DATA) ---
    if choice == "Home (View Data)":
        st.subheader("Database Records")
        table_list = ["Patients", "Doctors", "Departments", "Appointments", "MedicalRecords"]
        selected_table = st.selectbox("Select the table you want to view:", table_list)
        
        if selected_table:
            df = get_data(selected_table)
            st.dataframe(df, use_container_width=True)
            st.info(f"Total {len(df)} records listed.")

    # --- MENU: ADD (INSERT) ---
    elif choice == "Add (Insert)":
        st.subheader("Add New Record")
        
        add_option = st.selectbox("Which table do you want to add data to?", ["Patients", "Doctors", "Appointments"])

        # 1. ADD PATIENT
        if add_option == "Patients":
            with st.form(key='patient_form'):
                name = st.text_input("Patient Name")
                age = st.number_input("Age", min_value=0, max_value=120)
                gender = st.selectbox("Gender", ["Female", "Male"])
                phone = st.text_input("Phone Number")
                submit_button = st.form_submit_button(label='Save')
                
            if submit_button:
                conn = create_connection()
                c = conn.cursor()
                c.execute("INSERT INTO Patients (name, age, gender, phone) VALUES (?,?,?,?)", (name, age, gender, phone))
                conn.commit()
                conn.close()
                st.success(f"{name} has been successfully added to the patient list!")

        # 2. ADD DOCTOR
        elif add_option == "Doctors":
            with st.form(key='doctor_form'):
                name = st.text_input("Doctor Full Name")
                specialty = st.text_input("Specialty (e.g., Cardiologist)")
                dept_id = st.number_input("Department ID", min_value=1)
                submit_button = st.form_submit_button(label='Save')
                
            if submit_button:
                conn = create_connection()
                c = conn.cursor()
                c.execute("INSERT INTO Doctors (name, specialty, dept_id) VALUES (?,?,?)", (name, specialty, dept_id))
                conn.commit()
                conn.close()
                st.success(f"{name} has been successfully added to the doctor list!")

        # 3. ADD APPOINTMENT
        elif add_option == "Appointments":
            with st.form(key='app_form'):
                p_id = st.number_input("Patient ID", min_value=1)
                d_id = st.number_input("Doctor ID", min_value=1)
                date = st.date_input("Appointment Date")
                time = st.time_input("Appointment Time")
                submit_button = st.form_submit_button(label='Create Appointment')
                
            if submit_button:
                conn = create_connection()
                c = conn.cursor()
                c.execute("INSERT INTO Appointments (patient_id, doctor_id, app_date, app_time) VALUES (?,?,?,?)", 
                          (p_id, d_id, str(date), str(time)))
                conn.commit()
                conn.close()
                st.success("Appointment has been successfully created!")

    # --- MENU: UPDATE ---
    elif choice == "Update":
        st.subheader("Update Record")
        
        update_table = st.selectbox("Select Table to Update", ["Patients", "Appointments"])

        # UPDATE PATIENT
        if update_table == "Patients":
            with st.form(key='update_patient'):
                p_id = st.number_input("Patient ID to Update", min_value=1)
                new_phone = st.text_input("New Phone Number")
                update_btn = st.form_submit_button("Update Phone")
                
            if update_btn:
                conn = create_connection()
                c = conn.cursor()
                c.execute("UPDATE Patients SET phone=? WHERE patient_id=?", (new_phone, p_id))
                conn.commit()
                conn.close()
                st.success(f"Phone number for ID {p_id} has been updated.")

        # UPDATE APPOINTMENT
        elif update_table == "Appointments":
            with st.form(key='update_app'):
                app_id = st.number_input("Appointment ID to Update", min_value=1)
                new_status = st.selectbox("New Status", ["Scheduled", "Completed", "Cancelled"])
                update_btn = st.form_submit_button("Update Status")
                
            if update_btn:
                conn = create_connection()
                c = conn.cursor()
                c.execute("UPDATE Appointments SET status=? WHERE app_id=?", (new_status, app_id))
                conn.commit()
                conn.close()
                st.success(f"Status for Appointment ID {app_id} has been updated.")

    # --- MENU: DELETE ---
    elif choice == "Delete":
        st.subheader("Delete Record")
        
        del_table = st.selectbox("Select Table to Delete From", ["Patients", "Doctors", "Appointments"])
        
        with st.form(key='delete_form'):
            del_id = st.number_input(f"ID to Delete from {del_table}", min_value=1)
            del_btn = st.form_submit_button("Delete Record")
            
        if del_btn:
            conn = create_connection()
            c = conn.cursor()
            
            # Which ID column to delete from which table?
            id_col = ""
            if del_table == "Patients": id_col = "patient_id"
            elif del_table == "Doctors": id_col = "doctor_id"
            elif del_table == "Appointments": id_col = "app_id"
            
            try:
                c.execute(f"DELETE FROM {del_table} WHERE {id_col}=?", (del_id,))
                if c.rowcount > 0:
                    conn.commit()
                    st.success(f"ID {del_id} has been successfully deleted.")
                else:
                    st.error("No record found matching this ID.")
            except Exception as e:
                st.error(f"Error: {e}")
            conn.close()

    # --- MENU: REPORTING (JOIN) ---
    elif choice == "Reporting (SQL Join)":
        st.subheader("Advanced Appointment Report")
        st.markdown("The table below is created by joining the **Appointments**, **Patients**, and **Doctors** tables.")
        
        # JOIN QUERY
        sql_query = """
        SELECT 
            Appointments.app_id AS 'Appointment No',
            Patients.name AS 'Patient Name',
            Doctors.name AS 'Doctor Name',
            Doctors.specialty AS 'Specialty',
            Appointments.app_date AS 'Date',
            Appointments.app_time AS 'Time',
            Appointments.status AS 'Status'
        FROM Appointments
        JOIN Patients ON Appointments.patient_id = Patients.patient_id
        JOIN Doctors ON Appointments.doctor_id = Doctors.doctor_id
        ORDER BY Appointments.app_date DESC
        """
        
        conn = create_connection()
        try:
            df = pd.read_sql(sql_query, conn)
            st.dataframe(df, use_container_width=True)
            st.success(f"A total of {len(df)} appointments have been reported.")
        except Exception as e:
            st.error(f"Report could not be generated: {e}")
        finally:
            conn.close()

if __name__ == '__main__':
    # Initialize the database
    init_db()
    main()