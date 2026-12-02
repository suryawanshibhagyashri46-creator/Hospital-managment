import psycopg2
import os


# ==================================
# DATABASE CONNECTION
# ==================================

def connect_db():

    try:

        conn = psycopg2.connect(
            host="localhost",
            database="hospital_db",
            user="postgres",
            password="jayeed",
            port="5432"
        )
        return conn

    except Exception as e:

        print("Database connection error:", e)
        return None


# ==================================
# CREATE DATABASE TABLES
# ==================================

def create_tables():

    conn = connect_db()

    if conn is None:
        return False

    cur = conn.cursor()

    try:

        # PATIENT TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS patient (

                patient_id SERIAL PRIMARY KEY,

                patient_name VARCHAR(100) NOT NULL,

                date_of_birth DATE,

                gender VARCHAR(20),

                phone VARCHAR(15),

                email VARCHAR(120),

                address TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # DOCTOR TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS doctor (

                doctor_id SERIAL PRIMARY KEY,

                doctor_name VARCHAR(100) NOT NULL,

                specialization VARCHAR(100) NOT NULL,

                phone VARCHAR(15),

                email VARCHAR(120) UNIQUE,

                consultation_fee NUMERIC(10,2) NOT NULL
                    CHECK (consultation_fee > 0),

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # APPOINTMENT TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS appointment (

                appointment_id SERIAL PRIMARY KEY,

                patient_id INTEGER REFERENCES patient(patient_id),

                doctor_id INTEGER REFERENCES doctor(doctor_id),

                appointment_date TIMESTAMP NOT NULL,

                reason TEXT,

                status VARCHAR(20) DEFAULT 'Scheduled'
                    CHECK (
                        status IN ('Scheduled', 'Completed', 'Cancelled')
                    ),

                diagnosis TEXT,

                prescription TEXT,

                medical_notes TEXT,

                consultation_fee NUMERIC(10,2) NOT NULL
                    CHECK (consultation_fee > 0),

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # Prevent two active/completed appointments
        # for the same doctor at the exact same time.
        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_doctor_appointment_time

            ON appointment (doctor_id, appointment_date)

            WHERE status IN ('Scheduled', 'Completed')
        """)

        # BILLING TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS billing (

                billing_id SERIAL PRIMARY KEY,

                appointment_id INTEGER UNIQUE
                    REFERENCES appointment(appointment_id),

                amount NUMERIC(10,2) NOT NULL
                    CHECK (amount > 0),

                payment_method VARCHAR(30),

                payment_status VARCHAR(20) DEFAULT 'Pending'
                    CHECK (payment_status IN ('Pending', 'Paid')),

                billing_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        conn.commit()

        print("Hospital database tables created successfully!")

        return True

    except Exception as e:

        conn.rollback()

        print("Table creation error:", e)

        return False

    finally:

        cur.close()
        conn.close()