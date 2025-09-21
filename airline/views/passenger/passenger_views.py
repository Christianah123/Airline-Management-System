import uuid
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from airline.service_provider import container
from airline.models import Passenger
from airline.services.application_models.passenger import (
    CreatePassengerRequest,
    UpdatePassengerRequest,
)

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from airline.service_provider import container

@login_required
def passenger_dashboard(request):
    user = request.user

    # Example statistics
    stats = {
        "total_bookings": container.booking_service().count_bookings_for_user(user),
        "total_tickets": container.ticket_service().count_tickets_for_user(user),
        "upcoming_flights": container.flight_service().count_upcoming_flights_for_user(user),
    }

    # Available flights to display in the table
    available_flights = container.flight_service().list_available_flights()

    # Recent tickets for the user
    recent_tickets = container.ticket_service().list_recent_tickets_for_user(user)

    context = {
        "user": user,
        "stats": stats,
        "available_flights": available_flights,
        "recent_tickets": recent_tickets,
    }

    return render(request, "passenger_dashboard.html", context)

@login_required
def create(request):
    if request.method == "GET":  # Changed from "POST"
        return render(
            request,
            "passenger/passenger_form.html",
            {"mode": "create", "passenger": None, "error": None},
        )
    
    # Now this code runs for POST requests (form submissions)
    username = request.POST.get("username", "")
    email = request.POST.get("email", "").strip()
    phone_number = request.POST.get("phone_number", "")
    name = request.POST.get("full_name", "")
    gender = request.POST.get("gender", "")
    password = request.POST.get("password", "")
    confirm_password = request.POST.get("confirm_password", "")

    response = container.passenger_service().create_passenger(
        CreatePassengerRequest(
            name=name,
            password=password,
            confirm_password=confirm_password,
            gender=gender,
            phone_number=phone_number,
            email=email,
            username=username,
        )
    )

    if response.status is False:
        return render(
            request,
            "passenger/passenger_form.html",
            {
                "mode": "create",
                "passenger": None,
                "error": response.message,
            },
        )

    return redirect("passenger_list")


@login_required
def update(request, passenger_id: uuid.UUID):
    passenger_repo = container.passenger_repository()
    passenger_service = container.passenger_service()

    passenger = passenger_repo.get_passenger(passenger_id)

    if request.method == "POST":
        update_data=UpdatePassengerRequest(
            username = request.POST.get("username", "").strip(),
            name = request.POST.get("name", "").strip(),
            phone_number = request.POST.get("phone_number", "").strip(),
            email = request.POST.get("email", "").strip(),
            address = request.POST.get("address", "").strip(),
            gender = request.POST.get("gender", "").strip(),
        )

        response = passenger_service.update_passenger(passenger_id, update_data)
        if response.status:
            return redirect("passenger_view", passenger_id=passenger_id)
        else:
            return render(
                request,
                "passenger/passenger_form.html",
                {"passenger": passenger, "errors": response.message},
            )
    return render(
        request,
        "passenger/passenger_form.html",
        {"mode": "update", "passenger": passenger, "error": None},
    )



@login_required
def list(request):
    query = request.GET.get("q")
    passengers = Passenger.objects.select_related("user").all()
    if query:
        passengers = Passenger.objects.filter(
            Q(name__icontains=query) |
            Q(passenger_nin__icontains=query) |
            Q(phone_number__icontains=query) |
            Q(user__username__icontains=query)
        )

    return render(request, "passenger/passenger_list.html", {
        "passengers": passengers
    })


@login_required
def view(request, passenger_id: uuid):
    passenger = container.passenger_repository().get_passenger(passenger_id)
    return render(request, "passenger/passenger_detail.html", {"passenger": passenger})


@login_required
def get(request, email: str):
    passenger = get_object_or_404(Passenger, email=email)
    return render(request, "passenger/passenger_detail.html", {"passenger": passenger})


@login_required
def delete(request, passenger_id: uuid):
    passenger = container.passenger_repository().get_passenger(passenger_id)
    if passenger:
        container.passenger_repository().delete_passenger(passenger)
    return redirect("passenger_list")
