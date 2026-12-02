from data import (
    generators,
    technicians,
    inventory,
    service_tickets
)

def get_generator(generator_id):
    return generators.get(generator_id)


def get_available_technicians():
    return [
        technician
        for technician in technicians
        if technician["status"] == "Available"
    ]


def check_maintenance(generator_id):

    generator = generators.get(generator_id)

    if not generator:
        return {
            "found": False,
            "message": f"Generator {generator_id} not found."
        }

    return {
        "found": True,
        "generator": generator_id,
        "last_service": generator["last_service"],
        "status": generator["status"],
        "recommendation": "Maintenance review required."
    }


def check_inventory(part=None):

    if part:
        quantity = inventory.get(part, 0)

        return {
            "part": part,
            "available_quantity": quantity
        }

    return inventory


def create_service_ticket(
    customer,
    generator_id,
    issue,
    priority,
    technician=""
):

    ticket_id = f"GS-{len(service_tickets) + 1:03d}"

    ticket = {
        "ticket_id": ticket_id,
        "customer": customer,
        "generator": generator_id,
        "issue": issue,
        "priority": priority,
        "technician": technician,
        "status": "Assigned" if technician else "Pending"
    }

    service_tickets.append(ticket)

    return ticket
