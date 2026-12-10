
from datetime import date
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from database.db import (
    connect,
    initialize,
    register_patient,
    book_appointment,
    cancel_appointment,
    get_appointments
)
from src.triage import assess_symptoms


st.set_page_config(
    page_title="Hospital Appointment & Triage Agent",
    page_icon="🏥",
    layout="wide"
)

initialize()

st.title("🏥 Hospital Appointment & Triage Agent")
st.caption("Academic demonstration | SQLite | Rule-based symptom routing")

st.warning(
    "DEMO ONLY — This application is not clinically validated and does "
    "not provide a diagnosis or medical advice. Use fictional data only. "
    "For possible emergencies, contact local emergency services immediately."
)

PAGES = [
    "Home & Overview",
    "Register Patient",
    "Book Appointment",
    "Appointment History",
    "Cancel Appointment",
    "Symptom Assistant",
    "Staff Dashboard",
    "Doctor Directory"
]

page = st.sidebar.radio("Navigation", PAGES)

if page == "Home & Overview":

    with connect() as con:
        doctor_count = con.execute(
            "SELECT COUNT(*) FROM doctors"
        ).fetchone()[0]

        patient_count = con.execute(
            "SELECT COUNT(*) FROM patients"
        ).fetchone()[0]

        appointment_count = con.execute(
            "SELECT COUNT(*) FROM appointments"
        ).fetchone()[0]

    st.subheader("System Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Doctors", doctor_count)
    c2.metric("Demo Patients", patient_count)
    c3.metric("Total Appointments", appointment_count)

    st.markdown(
        "Use the navigation menu to register demo patients, book "
        "appointments, review appointment history, or explore "
        "the educational symptom-routing assistant."
    )

    st.info("This is an academic prototype. Do not enter real patient information.")


elif page == "Register Patient":

    st.subheader("Patient Registration")

    with st.form("register_patient_form"):

        name = st.text_input("Patient Name")

        age = st.number_input(
            "Age",
            min_value=0,
            max_value=120,
            value=25
        )

        contact = st.text_input(
            "Contact (optional — fictional data only)"
        )

        submitted = st.form_submit_button("Register Patient")

    if submitted:

        try:
            patient_id = register_patient(
                name,
                int(age),
                contact.strip() or None
            )

            st.success(
                f"Demo patient registered successfully. Patient ID: {patient_id}"
            )

        except Exception as exc:
            st.error(f"Registration failed: {exc}")


elif page == "Book Appointment":

    st.subheader("Book Appointment")

    with connect() as con:

        patients = con.execute(
            """
            SELECT patient_id, patient_name
            FROM patients
            ORDER BY patient_name
            """
        ).fetchall()

        doctors = con.execute(
            """
            SELECT doctor_id, doctor_name, department
            FROM doctors
            ORDER BY department, doctor_name
            """
        ).fetchall()

    if not patients:

        st.info("Please register a demo patient first.")

    elif not doctors:

        st.error("No doctors are available.")

    else:

        patient_map = {
            f"{p['patient_id']} — {p['patient_name']}": p["patient_id"]
            for p in patients
        }

        departments = sorted({
            d["department"] for d in doctors
        })

        with st.form("booking_form"):

            patient_label = st.selectbox(
                "Select Patient",
                list(patient_map.keys())
            )

            department = st.selectbox(
                "Select Department",
                departments
            )

            filtered_doctors = {
                f"{d['doctor_name']} ({d['doctor_id']})": d["doctor_id"]
                for d in doctors
                if d["department"] == department
            }

            doctor_label = st.selectbox(
                "Select Doctor",
                list(filtered_doctors.keys())
            )

            appointment_date = st.date_input(
                "Appointment Date",
                min_value=date.today()
            )

            appointment_time = st.selectbox(
                "Appointment Time",
                ["09:00", "11:00", "14:00"]
            )

            urgency = st.selectbox(
                "Booking Category",
                ["ROUTINE", "URGENT"]
            )

            submitted = st.form_submit_button("Book Appointment")

        if submitted:

            try:

                appointment_id = book_appointment(
                    patient_map[patient_label],
                    filtered_doctors[doctor_label],
                    appointment_date.isoformat(),
                    appointment_time,
                    urgency
                )

                st.success(
                    f"Appointment booked successfully! Reference: {appointment_id}"
                )

            except Exception as exc:

                st.error(f"Booking failed: {exc}")


elif page == "Appointment History":

    st.subheader("Appointment History")

    appointments = get_appointments()

    if not appointments:

        st.info("No appointments found.")

    else:

        df = pd.DataFrame(appointments)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total records: {len(df)}")


elif page == "Cancel Appointment":

    st.subheader("Cancel Appointment")

    appointments = get_appointments()

    active_appointments = [
        a for a in appointments
        if a["status"] in ("Booked", "Confirmed")
    ]

    if not active_appointments:

        st.info("There are no active appointments to cancel.")

    else:

        appointment_map = {
            (
                f"ID {a['appointment_id']} — "
                f"{a['patient_name']} — "
                f"{a['doctor_name']} — "
                f"{a['appointment_date']} {a['appointment_time']}"
            ): a["appointment_id"]
            for a in active_appointments
        }

        with st.form("cancel_form"):

            selected = st.selectbox(
                "Select Appointment",
                list(appointment_map.keys())
            )

            submitted = st.form_submit_button("Cancel Appointment")

        if submitted:

            try:

                cancel_appointment(appointment_map[selected])

                st.success("Appointment cancelled successfully.")

            except Exception as exc:

                st.error(f"Cancellation failed: {exc}")


elif page == "Symptom Assistant":

    st.subheader("Basic Symptom Routing Assistant")

    st.caption(
        "Educational keyword-based routing only. Do not use this tool "
        "to decide whether medical care is necessary."
    )

    symptoms = st.text_area(
        "Describe the concern",
        placeholder="Example: I have a skin rash and itching.",
        help="Do not enter names, phone numbers, or identifying information."
    )

    if st.button("Review Concern"):

        if not symptoms.strip():

            st.warning("Please enter a general description.")

        else:

            result = assess_symptoms(symptoms)

            if result["urgency"] == "EMERGENCY_WARNING":

                st.error(result["message"])

            elif result["urgency"] == "UNCERTAIN":

                st.warning(result["message"])

            else:

                st.info(
                    f"Suggested department: {result['department']}\n\n"
                    f"{result['message']}"
                )


elif page == "Staff Dashboard":

    st.subheader("Staff Dashboard — Demo Data")

    appointments = get_appointments()

    if not appointments:

        st.info("No appointments have been booked yet.")

    else:

        df = pd.DataFrame(appointments)

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total", len(df))
        c2.metric("Booked", int((df["status"] == "Booked").sum()))
        c3.metric("Confirmed", int((df["status"] == "Confirmed").sum()))
        c4.metric("Completed", int((df["status"] == "Completed").sum()))

        f1, f2 = st.columns(2)

        statuses = ["All"] + sorted(df["status"].unique().tolist())

        selected_status = f1.selectbox(
            "Filter by Status",
            statuses
        )

        departments = ["All"] + sorted(df["department"].unique().tolist())

        selected_department = f2.selectbox(
            "Filter by Department",
            departments
        )

        view = df.copy()

        if selected_status != "All":
            view = view[view["status"] == selected_status]

        if selected_department != "All":
            view = view[view["department"] == selected_department]

        st.dataframe(
            view,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Appointments by Department")

        st.bar_chart(
            df.groupby("department").size().sort_values(ascending=False)
        )

        st.caption(
            "Appointment status changes are not enabled on this dashboard. "
            "Use the cancellation page for cancellations."
        )


elif page == "Doctor Directory":

    st.subheader("Doctor Directory")

    with connect() as con:

        doctors_df = pd.read_sql_query(
            """
            SELECT doctor_id, doctor_name, department
            FROM doctors
            ORDER BY department, doctor_name
            """,
            con
        )

    if doctors_df.empty:

        st.info("No doctors found.")

    else:

        selected_department = st.selectbox(
            "Filter by Department",
            ["All"] + sorted(doctors_df["department"].unique().tolist())
        )

        if selected_department != "All":

            doctors_df = doctors_df[
                doctors_df["department"] == selected_department
            ]

        st.dataframe(
            doctors_df,
            use_container_width=True,
            hide_index=True
        )


st.divider()

st.caption(
    "Academic prototype only. No clinical validation, privacy certification, "
    "or production security is claimed."
)
