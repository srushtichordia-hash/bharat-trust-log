"""Synthetic 30-record seed generator for Bharat Trust Log."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from log_server.dept_db import DeptDB

DEFAULT_DEPARTMENTS_CONFIG = (
    Path(__file__).resolve().parent.parent / "config" / "departments.json"
)

_LAND_SAMPLES = [
    ("PUNE", "Plot 42, Kothrud, Pune", "Ramesh Patil", 240, "S-42/1A"),
    ("PUNE", "Plot 18, Baner, Pune", "Sunita Deshmukh", 310, "S-18/2B"),
    ("NASHIK", "Plot 7, Gangapur Road, Nashik", "Vikram Kulkarni", 185, "S-7/3C"),
    ("NAGPUR", "Plot 105, Dharampeth, Nagpur", "Anjali Joshi", 420, "S-105/1"),
    ("THANE", "Plot 29, Ghodbunder, Thane", "Mahesh Sawant", 160, "S-29/4A"),
    ("SATARA", "Plot 63, Camp Area, Satara", "Priya Bhosale", 500, "S-63/2"),
    ("KOLHAPUR", "Plot 11, Rajarampuri, Kolhapur", "Sanjay Jadhav", 275, "S-11/1B"),
    ("PUNE", "Plot 88, Hadapsar, Pune", "Kavita Gokhale", 195, "S-88/3"),
    ("NASHIK", "Plot 54, Indira Nagar, Nashik", "Deepak Shinde", 340, "S-54/2A"),
    ("NAGPUR", "Plot 14, Civil Lines, Nagpur", "Meera Deshpande", 610, "S-14/5"),
]

_RTI_SAMPLES = [
    ("DEL", "Arjun Mehta", "Road repair expenditure Ward 12", "Public Works Dept", 14),
    ("MUM", "Neha Nair", "Primary school textbook procurement 2026", "Education Dept", 9),
    ("BLR", "Karthik Rao", "Lake rejuvenation tender status", "Urban Development", 18),
    ("HYD", "Fatima Begum", "PHC medicine stock audit Q4", "Health & Family Welfare", 12),
    ("CHE", "Suresh Iyer", "Bus route frequency reduction inquiry", "State Transport", 21),
    ("PUN", "Rohini Chavan", "Smart meter installation contract", "Energy Dept", 15),
    ("JAI", "Manoj Sharma", "Solar pump subsidy disbursement list", "Agriculture Dept", 11),
    ("LKO", "Pooja Verma", "Anganwadi nutrition supply invoices", "Women & Child Dev", 16),
    ("KOL", "Subrata Sen", "Drainage desilting work completion report", "Municipal Corp", 19),
    ("AHM", "Kiran Patel", "District hospital ambulance maintenance log", "Health & Family Welfare", 8),
]

_CERT_SAMPLES = [
    ("MUM", "Birth Certificate", "Aarav Sharma", "BMC Registrar Mumbai", "Mumbai"),
    ("PUN", "Domicile Certificate", "Sneha Kulkarni", "Tehsildar Haveli Pune", "Pune"),
    ("DEL", "Income Certificate", "Rahul Gupta", "SDM South Delhi", "New Delhi"),
    ("BLR", "Residence Certificate", "Divya Shetty", "Tahsildar Bengaluru North", "Bengaluru"),
    ("HYD", "Birth Certificate", "Zoya Khan", "GHMC Registrar Hyderabad", "Hyderabad"),
    ("CHE", "Community Certificate", "Prakash Murugan", "Revenue Divisional Officer", "Chennai"),
    ("NAG", "Income Certificate", "NikhilMeshram", "Tehsildar Nagpur Urban", "Nagpur"),
    ("JAI", "Domicile Certificate", "Anita Rathore", "SDO Jaipur", "Jaipur"),
    ("KOL", "Birth Certificate", "Ritu Chatterjee", "KMC Registrar Kolkata", "Kolkata"),
    ("PAT", "Residence Certificate", "Amit Kumar", "CO Patna Sadar", "Patna"),
]


def load_departments_config(
    config_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    path = Path(config_path) if config_path is not None else DEFAULT_DEPARTMENTS_CONFIG
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return list(data["departments"])


def _deterministic_salt(record_id: str) -> str:
    return hashlib.sha256(f"bharat-trust-log-seed:{record_id}".encode("utf-8")).hexdigest()[:32]


def generate_seed_records(
    config_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Generate 30 synthetic records (10 per department) from config/departments.json."""
    departments = load_departments_config(config_path)
    base_time = datetime(2027, 1, 15, 9, 0, 0, tzinfo=timezone.utc)
    records: list[dict[str, Any]] = []
    offset_minutes = 0

    for dept in departments:
        dept_id = dept["id"]
        prefix = dept["record_prefix"]

        if dept_id == "land_records":
            for idx, (city, plot, owner, area_sqm, survey_no) in enumerate(_LAND_SAMPLES, start=1):
                record_id = f"{prefix}-{city}-{idx:04d}"
                issued_at = (base_time + timedelta(minutes=offset_minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
                offset_minutes += 5
                records.append(
                    {
                        "record_id": record_id,
                        "department": dept_id,
                        "version": 1,
                        "status": "active",
                        "prev_record_hash": None,
                        "issued_at": issued_at,
                        "salt": _deterministic_salt(record_id),
                        "payload": {
                            "plot": plot,
                            "owner": owner,
                            "area_sqm": area_sqm,
                            "survey_no": survey_no,
                        },
                    }
                )
        elif dept_id == "rti_replies":
            for idx, (city, applicant, subject, pio_office, days_taken) in enumerate(_RTI_SAMPLES, start=1):
                record_id = f"{prefix}-{city}-{idx:04d}"
                issued_at = (base_time + timedelta(minutes=offset_minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
                offset_minutes += 5
                records.append(
                    {
                        "record_id": record_id,
                        "department": dept_id,
                        "version": 1,
                        "status": "active",
                        "prev_record_hash": None,
                        "issued_at": issued_at,
                        "salt": _deterministic_salt(record_id),
                        "payload": {
                            "applicant": applicant,
                            "subject": subject,
                            "pio_office": pio_office,
                            "days_taken": days_taken,
                        },
                    }
                )
        elif dept_id == "certificates":
            for idx, (city, cert_type, holder, authority, district) in enumerate(_CERT_SAMPLES, start=1):
                record_id = f"{prefix}-{city}-{idx:04d}"
                issued_at = (base_time + timedelta(minutes=offset_minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
                offset_minutes += 5
                records.append(
                    {
                        "record_id": record_id,
                        "department": dept_id,
                        "version": 1,
                        "status": "active",
                        "prev_record_hash": None,
                        "issued_at": issued_at,
                        "salt": _deterministic_salt(record_id),
                        "payload": {
                            "certificate_type": cert_type,
                            "holder_name": holder,
                            "issuing_authority": authority,
                            "district": district,
                        },
                    }
                )

    return records


def seed_database(
    db: DeptDB | None = None,
    config_path: str | Path | None = None,
    reset_first: bool = True,
) -> list[dict[str, Any]]:
    """Seed the department database with 30 synthetic records."""
    target_db = db or DeptDB()
    if reset_first:
        target_db.reset()
    records = generate_seed_records(config_path)
    inserted: list[dict[str, Any]] = []
    for rec in records:
        inserted.append(target_db.insert_record(rec))
    return inserted


if __name__ == "__main__":
    seeded = seed_database()
    print(f"Seeded {len(seeded)} department records.")
