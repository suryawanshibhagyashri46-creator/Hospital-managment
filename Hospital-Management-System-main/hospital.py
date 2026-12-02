from database import connect_db

from datetime import datetime, date

from decimal import Decimal, InvalidOperation


# ==================================
# INPUT VALIDATION
# ==================================

def get_integer(prompt):

    try:

        value = int(input(prompt))

        if value <= 0:

            print("Value must be greater than zero!")
            return None

        return value

    except ValueError:

        print("Please enter a valid number!")
        return None


def get_amount(prompt):

    try:

        amount = Decimal(input(prompt))

        if not amount.is_finite() or amount <= 0:

            print("Amount must be greater than zero!")
            return None

        if amount != amount.quantize(Decimal("0.01")):

            print("Maximum two decimal places allowed!")
            return None

        return amount

    except InvalidOperation:

        print("Please enter a valid amount!")
        return None


# ==================================
# 1. PATIENT REGISTRATION
# ==================================

def register_patient():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        name = input("Enter patient name: ").strip()

        dob = input("Enter date of birth (YYYY-MM-DD): ").strip()

        gender = input("Enter gender: ").strip()

        phone = input("Enter phone number: ").strip()

        email = input("Enter email: ").strip()

        address = input("Enter address: ").strip()

        if not name:

            print("Patient name cannot be empty!")
            return

        try:
            dob = date.fromisoformat(dob)
        except ValueError:
            print("Invalid date! Use YYYY-MM-DD.")
            return

        cur.execute("""
            INSERT INTO patient
            (
                patient_name,
                date_of_birth,
                gender,
                phone,
                email,
                address
            )

            VALUES (%s, %s, %s, %s, %s, %s)

            RETURNING patient_id

        """, (name, dob, gender, phone, email, address))

        patient_id = cur.fetchone()[0]

        conn.commit()

        print("\nPatient registered successfully!")

        print("Patient ID:", patient_id)

    except Exception as e:

        conn.rollback()

        print("Patient registration error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 2. DOCTOR REGISTRATION
# ==================================

def register_doctor():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        name = input("Enter doctor name: ").strip()

        specialization = input("Enter specialization: ").strip()

        phone = input("Enter phone number: ").strip()

        email = input("Enter email: ").strip()

        fee = get_amount("Enter consultation fee: ")

        if not name or not specialization or fee is None:

            print("Please enter valid doctor details!")
            return

        cur.execute("""
            INSERT INTO doctor
            (
                doctor_name,
                specialization,
                phone,
                email,
                consultation_fee
            )

            VALUES (%s, %s, %s, %s, %s)

            RETURNING doctor_id

        """, (name, specialization, phone, email, fee))

        doctor_id = cur.fetchone()[0]

        conn.commit()

        print("\nDoctor registered successfully!")

        print("Doctor ID:", doctor_id)

    except Exception as e:

        conn.rollback()

        print("Doctor registration error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 3. VIEW ALL PATIENTS
# ==================================

def view_patients():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                patient_id,
                patient_name,
                date_of_birth,
                gender,
                phone,
                email

            FROM patient

            ORDER BY patient_id
        """)

        records = cur.fetchall()

        print("\n========== PATIENT DETAILS ==========")

        if not records:

            print("No patients found!")

        for row in records:

            print("--------------------------------")

            print("Patient ID:", row[0])

            print("Name:", row[1])

            print("Date of Birth:", row[2])

            print("Gender:", row[3])

            print("Phone:", row[4])

            print("Email:", row[5])

    except Exception as e:

        print("Error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 4. VIEW ALL DOCTORS
# ==================================

def view_doctors():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                doctor_id,
                doctor_name,
                specialization,
                phone,
                consultation_fee

            FROM doctor

            ORDER BY doctor_id
        """)

        records = cur.fetchall()

        print("\n========== DOCTOR DETAILS ==========")

        if not records:

            print("No doctors found!")

        for row in records:

            print("--------------------------------")

            print("Doctor ID:", row[0])

            print("Doctor Name:", row[1])

            print("Specialization:", row[2])

            print("Phone:", row[3])

            print("Consultation Fee:", row[4])

    except Exception as e:

        print("Error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 5. BOOK APPOINTMENT
# ==================================

def book_appointment():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        patient_id = get_integer("Enter patient ID: ")

        doctor_id = get_integer("Enter doctor ID: ")

        if patient_id is None or doctor_id is None:
            return

        appointment_input = input(
            "Enter appointment date and time (YYYY-MM-DD HH:MM): "
        ).strip()

        try:

            appointment_date = datetime.strptime(
                appointment_input,
                "%Y-%m-%d %H:%M"
            )

        except ValueError:

            print("Invalid date format!")
            return

        if appointment_date <= datetime.now():

            print("Appointment must be in the future!")
            return

        reason = input("Enter appointment reason: ").strip()

        # Check patient
        cur.execute("""
            SELECT patient_id
            FROM patient
            WHERE patient_id = %s
        """, (patient_id,))

        if not cur.fetchone():

            print("Patient not found!")
            return

        # Lock doctor record while checking availability.
        cur.execute("""
            SELECT consultation_fee
            FROM doctor
            WHERE doctor_id = %s
            FOR UPDATE
        """, (doctor_id,))

        doctor = cur.fetchone()

        if not doctor:

            print("Doctor not found!")
            return

        fee = doctor[0]

        # Check doctor appointment availability
        cur.execute("""
            SELECT appointment_id
            FROM appointment

            WHERE doctor_id = %s
              AND appointment_date = %s
              AND status IN ('Scheduled', 'Completed')
        """, (doctor_id, appointment_date))

        if cur.fetchone():

            print("Doctor is already booked at this time!")
            return

        # Insert appointment
        cur.execute("""
            INSERT INTO appointment
            (
                patient_id,
                doctor_id,
                appointment_date,
                reason,
                consultation_fee
            )

            VALUES (%s, %s, %s, %s, %s)

            RETURNING appointment_id

        """, (
            patient_id,
            doctor_id,
            appointment_date,
            reason,
            fee
        ))

        appointment_id = cur.fetchone()[0]

        conn.commit()

        print("\nAppointment booked successfully!")

        print("Appointment ID:", appointment_id)

    except Exception as e:

        conn.rollback()

        print("Appointment booking error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 6. VIEW ALL APPOINTMENTS
# ==================================

def view_appointments():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                a.appointment_id,
                p.patient_name,
                d.doctor_name,
                d.specialization,
                a.appointment_date,
                a.status

            FROM appointment a

            JOIN patient p
                ON a.patient_id = p.patient_id

            JOIN doctor d
                ON a.doctor_id = d.doctor_id

            ORDER BY a.appointment_date
        """)

        records = cur.fetchall()

        print("\n========== APPOINTMENT DETAILS ==========")

        if not records:

            print("No appointments found!")

        for row in records:

            print("--------------------------------")

            print("Appointment ID:", row[0])

            print("Patient:", row[1])

            print("Doctor:", row[2])

            print("Specialization:", row[3])

            print("Appointment Date:", row[4])

            print("Status:", row[5])

    except Exception as e:

        print("Error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 7. ADD PATIENT MEDICAL RECORD
# ==================================

def add_medical_record():

    appointment_id = get_integer("Enter appointment ID: ")

    if appointment_id is None:
        return

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT appointment_date, status

            FROM appointment

            WHERE appointment_id = %s

            FOR UPDATE
        """, (appointment_id,))

        appointment = cur.fetchone()

        if not appointment:

            print("Appointment not found!")
            return

        appointment_date, status = appointment

        if status == "Cancelled":

            print("Cannot add records to a cancelled appointment!")
            return

        if appointment_date > datetime.now():

            print("Medical records can be added after the appointment!")
            return

        diagnosis = input("Enter diagnosis: ").strip()

        prescription = input("Enter prescription: ").strip()

        notes = input("Enter medical notes: ").strip()

        if not diagnosis:

            print("Diagnosis cannot be empty!")
            return

        cur.execute("""
            UPDATE appointment

            SET diagnosis = %s,
                prescription = %s,
                medical_notes = %s,
                status = 'Completed'

            WHERE appointment_id = %s

        """, (
            diagnosis,
            prescription,
            notes,
            appointment_id
        ))

        conn.commit()

        print("Medical record saved successfully!")

        print("Appointment marked as completed.")

    except Exception as e:

        conn.rollback()

        print("Medical record error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 8. VIEW PATIENT MEDICAL HISTORY
# ==================================

def view_patient_records():

    patient_id = get_integer("Enter patient ID: ")

    if patient_id is None:
        return

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                a.appointment_id,
                p.patient_name,
                d.doctor_name,
                d.specialization,
                a.appointment_date,
                a.diagnosis,
                a.prescription,
                a.medical_notes

            FROM appointment a

            JOIN patient p
                ON a.patient_id = p.patient_id

            JOIN doctor d
                ON a.doctor_id = d.doctor_id

            WHERE a.patient_id = %s

            ORDER BY a.appointment_date DESC

        """, (patient_id,))

        records = cur.fetchall()

        print("\n========== PATIENT MEDICAL HISTORY ==========")

        if not records:

            print("No medical records found!")
            return

        for row in records:

            print("--------------------------------")

            print("Appointment ID:", row[0])

            print("Patient:", row[1])

            print("Doctor:", row[2])

            print("Specialization:", row[3])

            print("Date:", row[4])

            print("Diagnosis:", row[5] or "Not recorded")

            print("Prescription:", row[6] or "Not recorded")

            print("Medical Notes:", row[7] or "Not recorded")

    except Exception as e:

        print("Error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 9. GENERATE BILL
# ==================================

def generate_bill():

    appointment_id = get_integer("Enter appointment ID: ")

    if appointment_id is None:
        return

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                a.appointment_id,
                p.patient_name,
                d.doctor_name,
                a.consultation_fee,
                a.status

            FROM appointment a

            JOIN patient p
                ON a.patient_id = p.patient_id

            JOIN doctor d
                ON a.doctor_id = d.doctor_id

            WHERE a.appointment_id = %s

            FOR UPDATE OF a

        """, (appointment_id,))

        result = cur.fetchone()

        if not result:

            print("Appointment not found!")
            return

        if result[4] != "Completed":

            print("Complete the appointment before generating a bill!")
            return

        # Check existing bill
        cur.execute("""
            SELECT billing_id, payment_status

            FROM billing

            WHERE appointment_id = %s

        """, (appointment_id,))

        existing_bill = cur.fetchone()

        if existing_bill:

            print("Bill already exists!")

            print("Billing ID:", existing_bill[0])

            print("Payment Status:", existing_bill[1])

            return

        amount = result[3]

        cur.execute("""
            INSERT INTO billing
            (
                appointment_id,
                amount,
                payment_status
            )

            VALUES (%s, %s, 'Pending')

            RETURNING billing_id

        """, (appointment_id, amount))

        billing_id = cur.fetchone()[0]

        conn.commit()

        print("\n========== HOSPITAL BILL ==========")

        print("Billing ID:", billing_id)

        print("Appointment ID:", result[0])

        print("Patient Name:", result[1])

        print("Doctor Name:", result[2])

        print("Total Amount: Rs.", amount)

        print("Payment Status: Pending")

        print("===================================")

    except Exception as e:

        conn.rollback()

        print("Billing error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 10. RECORD PAYMENT
# ==================================

def record_payment():

    billing_id = get_integer("Enter billing ID: ")

    if billing_id is None:
        return

    payment_method = input(
        "Enter payment method (Cash/UPI/Card): "
    ).strip().upper()

    if payment_method not in ("CASH", "UPI", "CARD"):

        print("Invalid payment method!")
        return

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            UPDATE billing

            SET payment_method = %s,
                payment_status = 'Paid',
                billing_date = CURRENT_TIMESTAMP

            WHERE billing_id = %s
              AND payment_status = 'Pending'

            RETURNING amount

        """, (payment_method, billing_id))

        result = cur.fetchone()

        if not result:

            cur.execute("""
                SELECT payment_status

                FROM billing

                WHERE billing_id = %s

            """, (billing_id,))

            existing = cur.fetchone()

            if existing:

                print("Payment already completed!")

            else:

                print("Billing record not found!")

            return

        conn.commit()

        print("\nPayment recorded successfully!")

        print("Amount Paid: Rs.", result[0])

        print("Payment Method:", payment_method)

    except Exception as e:

        conn.rollback()

        print("Payment error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 11. VIEW BILLING DETAILS
# ==================================

def view_billing():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT
                b.billing_id,
                p.patient_name,
                d.doctor_name,
                a.appointment_id,
                b.amount,
                b.payment_method,
                b.payment_status,
                b.billing_date

            FROM billing b

            JOIN appointment a
                ON b.appointment_id = a.appointment_id

            JOIN patient p
                ON a.patient_id = p.patient_id

            JOIN doctor d
                ON a.doctor_id = d.doctor_id

            ORDER BY b.billing_id

        """)

        records = cur.fetchall()

        print("\n========== BILLING DETAILS ==========")

        if not records:

            print("No billing records found!")

        for row in records:

            print("--------------------------------")

            print("Billing ID:", row[0])

            print("Patient:", row[1])

            print("Doctor:", row[2])

            print("Appointment ID:", row[3])

            print("Amount:", row[4])

            print("Payment Method:", row[5])

            print("Payment Status:", row[6])

            print("Billing Date:", row[7])

    except Exception as e:

        print("Error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 12. DOCTOR-WISE APPOINTMENT REPORT
# ==================================

def doctor_wise_report():

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            SELECT

                d.doctor_id,

                d.doctor_name,

                d.specialization,

                COUNT(a.appointment_id) AS total_appointments,

                COUNT(a.appointment_id)
                    FILTER (WHERE a.status = 'Scheduled')
                    AS scheduled_appointments,

                COUNT(a.appointment_id)
                    FILTER (WHERE a.status = 'Completed')
                    AS completed_appointments,

                COUNT(a.appointment_id)
                    FILTER (WHERE a.status = 'Cancelled')
                    AS cancelled_appointments

            FROM doctor d

            LEFT JOIN appointment a
                ON d.doctor_id = a.doctor_id

            GROUP BY
                d.doctor_id,
                d.doctor_name,
                d.specialization

            ORDER BY d.doctor_id

        """)

        records = cur.fetchall()

        print("\n========== DOCTOR-WISE REPORT ==========")

        if not records:

            print("No doctor records found!")

        for row in records:

            print("--------------------------------")

            print("Doctor ID:", row[0])

            print("Doctor Name:", row[1])

            print("Specialization:", row[2])

            print("Total Appointments:", row[3])

            print("Scheduled:", row[4])

            print("Completed:", row[5])

            print("Cancelled:", row[6])

    except Exception as e:

        print("Report error:", e)

    finally:

        cur.close()
        conn.close()


# ==================================
# 13. CANCEL APPOINTMENT
# ==================================

def cancel_appointment():

    appointment_id = get_integer("Enter appointment ID: ")

    if appointment_id is None:
        return

    conn = connect_db()

    if conn is None:
        return

    cur = conn.cursor()

    try:

        cur.execute("""
            UPDATE appointment

            SET status = 'Cancelled'

            WHERE appointment_id = %s
              AND status = 'Scheduled'

            RETURNING appointment_id

        """, (appointment_id,))

        result = cur.fetchone()

        conn.commit()

        if result:

            print("Appointment cancelled successfully!")

        else:

            print("Appointment not found or cannot be cancelled!")

    except Exception as e:

        conn.rollback()

        print("Cancellation error:", e)

    finally:

        cur.close()
        conn.close()