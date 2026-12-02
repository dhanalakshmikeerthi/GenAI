from data import generators, technicians, inventory

service_tickets = []


def get_generator(generator_id):
    return generators.get(
        generator_id,
        "Generator not found."
    )


def get_available_technicians():
    return [
        tech for tech in technicians
        if tech["status"] == "Available"
    ]


def check_maintenance(generator_id):

    generator = generators.get(generator_id)

    if not generator:
        return "Generator not found."

    return {
        "generator": generator_id,
        "last_service": generator["last_service"],
        "issue_history": generator["issue_history"],
        "current_status": generator["status"],
        "recommendation":
            "Schedule inspection if service is overdue or repeated issues are reported."
    }


def check_inventory(part_name):

    return {
        "part": part_name,
        "available_quantity":
            inventory.get(part_name, 0)
    }


def create_service_ticket(
    customer,
    generator_id,
    issue,
    priority="NORMAL"
):

    ticket = {
        "ticket_id":
            f"SRV-{1001 + len(service_tickets)}",

        "customer": customer,
        "generator": generator_id,
        "issue": issue,
        "priority": priority,
        "status": "Open"
    }

    service_tickets.append(ticket)

    return ticket
