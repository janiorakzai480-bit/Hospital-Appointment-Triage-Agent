# Hospital Appointment & Triage Agent

An educational hospital appointment management prototype built with Python, Streamlit, and SQLite.

## Features
- Doctor directory with 20 demonstration doctors.
- Fictional patient registration.
- Appointment booking with duplicate-slot protection.
- Appointment history and cancellation.
- Basic keyword-based symptom routing.
- Staff dashboard with appointment statistics.

## Technology Stack
- Python
- Streamlit
- SQLite
- Pandas

## Installation
1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Initialize the database using `python -m database.db`.
5. Launch using `streamlit run app/app.py`.

## Run Tests
`python -m unittest discover -s tests -v`

## Safety and Privacy Warning
**Educational demonstration only.**
- This is not a medical device and does not provide a diagnosis.
- Symptom routing is keyword-based and not clinically validated.
- Use fictional data only. Never enter real patient information.
- For possible emergencies, contact local emergency services.
- This application is not suitable for real hospital operations.

## Project Purpose
Demonstrates a basic hospital appointment management workflow.

## License
No license has been selected. All rights are reserved unless a license is added.
