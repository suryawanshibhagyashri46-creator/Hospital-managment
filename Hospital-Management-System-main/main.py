from database import create_tables

from hospital import (
    register_patient,
    register_doctor,
    view_patients,
    view_doctors,
    book_appointment,
    view_appointments,
    add_medical_record,
    view_patient_records,
    generate_bill,
    record_payment,
    view_billing,
    doctor_wise_report,
    cancel_appointment
)


# ==================================
# MAIN MENU
# ==================================

def main():

    if not create_tables():

        print("Unable to start Hospital Management System!")

        return

    while True:

        print("\n========================================")

        print("       HOSPITAL MANAGEMENT SYSTEM")

        print("========================================")

        print("1. Patient Registration")

        print("2. Doctor Registration")

        print("3. View Patients")

        print("4. View Doctors")

        print("5. Book Appointment")

        print("6. View Appointments")

        print("7. Add Patient Medical Record")

        print("8. View Patient Medical History")

        print("9. Generate Bill")

        print("10. Record Payment")

        print("11. View Billing Details")

        print("12. Doctor-Wise Appointment Report")

        print("13. Cancel Appointment")

        print("14. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":

            register_patient()

        elif choice == "2":

            register_doctor()

        elif choice == "3":

            view_patients()

        elif choice == "4":

            view_doctors()

        elif choice == "5":

            book_appointment()

        elif choice == "6":

            view_appointments()

        elif choice == "7":

            add_medical_record()

        elif choice == "8":

            view_patient_records()

        elif choice == "9":

            generate_bill()

        elif choice == "10":

            record_payment()

        elif choice == "11":

            view_billing()

        elif choice == "12":

            doctor_wise_report()

        elif choice == "13":

            cancel_appointment()

        elif choice == "14":

            print("Thank you for using Hospital Management System!")

            break

        else:

            print("Invalid choice! Please try again.")


# ==================================
# RUN APPLICATION
# ==================================

if __name__ == "__main__":

    main()