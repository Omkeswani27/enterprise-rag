"""Generate synthetic enterprise data for testing."""
import os
import csv
import json
from fpdf import FPDF

def create_pdfs():
    os.makedirs("../data/pdfs", exist_ok=True)
    # Finance report
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, (
        "CONFIDENTIAL - Finance Q2 2026 Report\n"
        "Total Revenue: $2.4M (+12% YoY)\n"
        "Operating Expenses: $1.1M\n"
        "Net Profit: $1.3M\n"
        "Highlights: Strong growth in APAC region. New product line contributed $400K."
    ))
    pdf.output("../data/pdfs/finance_q2_report.pdf")

    # Engineering report
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, (
        "Engineering Monthly Status\n"
        "System Uptime: 99.97%\n"
        "p95 Latency: 85ms (down from 120ms)\n"
        "Deployments: 15 releases, 0 incidents.\n"
        "Team: Alice (backend), Bob (frontend) completed login v2."
    ))
    pdf.output("../data/pdfs/engineering_report.pdf")

    # Compliance policy
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, (
        "Global Compliance Policy v4.2\n"
        "1. All customer data must be encrypted at rest and in transit.\n"
        "2. Access reviews are performed quarterly.\n"
        "3. Incident response plan must be tested annually.\n"
        "4. Data retention: 7 years for financial records."
    ))
    pdf.output("../data/pdfs/compliance_policy.pdf")

def create_csvs():
    os.makedirs("../data/csv", exist_ok=True)
    with open("../data/csv/sales.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quarter", "region", "revenue"])
        w.writerows([
            ["Q1", "NA", "1.2M"],
            ["Q1", "EU", "0.8M"],
            ["Q2", "NA", "1.4M"],
            ["Q2", "EU", "1.0M"],
        ])
    with open("../data/csv/employees.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "role", "department"])
        w.writerows([
            ["alice", "analyst", "finance"],
            ["bob", "engineer", "engineering"],
            ["carol", "compliance officer", "legal"],
        ])

def create_json_logs():
    os.makedirs("../data/logs", exist_ok=True)
    logs = [
        {"timestamp": "2026-06-10T10:00:00", "user": "admin", "action": "modified database settings",
         "detail": "increased max_connections to 500"},
        {"timestamp": "2026-06-11T11:15:00", "user": "alice", "action": "viewed financial report",
         "detail": "accessed Q2 revenue figures"},
        {"timestamp": "2026-06-12T14:30:00", "user": "bob", "action": "deployed login v2",
         "detail": "release tag v2.1.0"}
    ]
    with open("../data/logs/audit_logs.json", "w") as f:
        json.dump(logs, f, indent=2)

def create_user_roles():
    roles = {
        "alice": {"department": "finance", "role": "analyst"},
        "bob": {"department": "engineering", "role": "engineer"},
        "admin": {"department": "all", "role": "admin"}
    }
    with open("../data/user_roles.json", "w") as f:
        json.dump(roles, f, indent=2)

if __name__ == "__main__":
    create_pdfs()
    create_csvs()
    create_json_logs()
    create_user_roles()
    print("✅ Synthetic data generated.")