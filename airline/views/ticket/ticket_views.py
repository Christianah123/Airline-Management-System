import uuid
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from airline.service_provider import container
from airline.services.application_models.ticket import (
    CreateTicketRequest,
    UpdateTicketRequest,
    GetTicketRequest,
)


@login_required
def ticket_create(request, booking_reference=None):
    bookings_response = container.booking_service().list_bookings()
    bookings = bookings_response.bookings if bookings_response.status else []
    
    if request.method == "POST":
        booking_id = request.POST.get("booking_id", "").strip()
        ticket_number = request.POST.get("ticket_number")
        seat_number = request.POST.get("seat_number")
        price = request.POST.get("price")
        ticket_status = request.POST.get("ticket_status", "valid")

        response = container.ticket_service().create_ticket(
            CreateTicketRequest(
                booking_id=booking_id,  
                booking_reference=booking_reference,
                ticket_number=ticket_number,
                seat_number=seat_number,
                price=price,
                ticket_status=ticket_status,
            )
        )

        if response.status:
            return redirect("ticket_detail", ticket_number=response.ticket_number)

        return render(
            request,
            "ticket/create_ticket.html",
            {
                "message": response.message,
                "alert_type": "success" if response.status else "danger",
                "bookings": bookings,
            },
        )

    return render(
        request,
        "ticket/create_ticket.html",
        {
            "is_successful": True,
            "bookings": bookings,
        },
    )


@login_required
def ticket_detail(request, ticket_number: str):
    response = container.ticket_service().get_ticket(
        GetTicketRequest(ticket_number=ticket_number)
    )

    if not response.status:
        return render(request, "airline/error.html", {"message": response.message})

    return render(
        request,
        "ticket/ticket_details.html",
        {
            "ticket": response,
            "alert_type": "success" if response.status else "danger",
            "message": response.message,
        },
    )
    
@login_required
def ticket_list(request):

    query = request.GET.get("q")
    response = container.ticket_service().list_tickets()
    tickets = response.tickets if response.status else []

    if query:
        query = query.lower()
        tickets = [
            t for t in tickets
            if query in t.ticket_number.lower()
            or query in str(t.booking.id).lower()
            or query in str(t.seat_number).lower()
            or query in str(t.ticket_status).lower()
        ]

    return render(
        request,
        "ticket/list_ticket.html",
        {"tickets": tickets, "is_successful": response.status},
    )


@login_required
def ticket_update(request, ticket_number: str):
  
    ticket = container.ticket_service().get_ticket(
        GetTicketRequest(ticket_number=ticket_number)
    )

    if not ticket.status:
        return render(request, "airline/error.html", {"message": ticket.message})

    if request.method == "POST":
        seat_number = request.POST.get("seat_number", "")
        price = request.POST.get("price", "")
        ticket_status = request.POST.get("ticket_status", "")

        response = container.ticket_service().update_ticket(
            UpdateTicketRequest(
                ticket_number=ticket_number,
                seat_number=seat_number,
                price=price,
                ticket_status=ticket_status,
            )
        )

        if response.status:
            return redirect("ticket_list")

        return render(
            request,
            "ticket/update_ticket.html",
            {
                "ticket": ticket,
                "is_successful": response.status,
                "message": response.message,
            },
        )

    return render(
        request,
        "ticket/update_ticket.html",
        {"ticket": ticket, "is_successful": True},
    )

@login_required
def my_tickets(request):
    user = request.user
    passenger = getattr(user, "passenger", None)

    if not passenger:
        return render(request, "airline/error.html", {"message": "No passenger profile found."})

    # filter tickets by passenger
    response = container.ticket_service().list_tickets_by_passenger(passenger.id)
    tickets = response.tickets if response.status else []

    return render(
        request,
        "ticket/my_ticket.html",
        {"tickets": tickets, "is_successful": response.status},
    )
@login_required
def ticket_delete(request, ticket_id: uuid.UUID):
    """
    Delete ticket by UUID using the service.
    """
    response = container.ticket_service().delete_ticket(ticket_id)

    if not response.status:
        return render(
            request,
            "airline/error.html",
            {"message": response.message or "Unable to delete ticket."},
        )

    return redirect("ticket_list")

@login_required
def ticket_delete_by_number(request, ticket_number: str):
    ticket = container.ticket_service().get_by_ticket_number(ticket_number)
    
    if not ticket:
        return render(
            request,
            "airline/error.html",
            {"message": "Ticket not found"},
        )
    
    # Use the existing delete method with the ticket ID
    response = container.ticket_service().delete_ticket(ticket.id)

    if not response.status:
        return render(
            request,
            "airline/error.html",
            {"message": response.message or "Unable to delete ticket."},
        )

    return redirect("ticket_list")
