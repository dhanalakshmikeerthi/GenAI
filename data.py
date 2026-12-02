generators = {
    "DG-101": {
        "customer": "ABC Hospital",
        "location": "Rajahmundry",
        "status": "Working",
        "last_service": "2026-11-20",
        "issue_history": "Battery replaced previously"
    },
    "DG-102": {
        "customer": "XYZ Hotel",
        "location": "Kakinada",
        "status": "Breakdown",
        "last_service": "2026-10-15",
        "issue_history": "Starter motor issue"
    },
    "DG-103": {
        "customer": "Metro Mall",
        "location": "Vijayawada",
        "status": "Working",
        "last_service": "2026-11-25",
        "issue_history": "No major issues"
    }
}

technicians = [
    {
        "name": "Ravi Kumar",
        "location": "Rajahmundry",
        "status": "Available"
    },
    {
        "name": "Suresh",
        "location": "Kakinada",
        "status": "Busy"
    },
    {
        "name": "Priya",
        "location": "Vijayawada",
        "status": "Available"
    }
]

amc_records = [
    {
        "customer": "ABC Hospital",
        "generator": "DG-101",
        "expiry": "2026-12-20",
        "status": "Active"
    },
    {
        "customer": "XYZ Hotel",
        "generator": "DG-102",
        "expiry": "2027-01-15",
        "status": "Active"
    },
    {
        "customer": "Metro Mall",
        "generator": "DG-103",
        "expiry": "2026-12-10",
        "status": "Expiring Soon"
    }
]

inventory = {
    "Battery": 5,
    "Air Filter": 8,
    "Oil Filter": 12,
    "Starter Motor": 2,
    "Engine Oil": 20
}

service_tickets = []
