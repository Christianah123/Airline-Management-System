import uuid
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_datetime
from airline.service_provider import container
from airline.services.application_models.flight import (
    CreateFlightRequest,
    UpdateFlightRequest,
)

@login_required
def list_flights(request):
    query = request.GET.get("q")
    flights = container.flight_repository().list_flight()

    if query:
        flights = [f for f in flights 
                   if query.lower() in f.flight_code.lower()
                   or query.lower() in f.origin.lower()
                   or query.lower() in f.destination.lower()]

    return render(request, "flight/flight_list.html", {
        "flights": flights,
        "is_successful": True,
        "now": timezone.now()
    })

@login_required
def create_flight(request):
    if request.method == "POST":
        flight_code = request.POST.get("flight_code", "")
        origin = request.POST.get("origin", "")
        destination = request.POST.get("destination", "")
        departure_time = request.POST.get("departure_time", "")
        arrival_time = request.POST.get("arrival_time", "")

        response = container.flight_service().create_flight(
            CreateFlightRequest(
                flight_code=flight_code,
                origin=origin,
                destination=destination,
                departure_time=departure_time,
                arrival_time=arrival_time,
            ),
            user=request.user
        )

        if not response.status:
            return render(request, "flight/create_flight.html", {
                "is_successful": response.status,
                "message": response.message
            })
        return redirect("flight_list")

    return render(request, "flight/create_flight.html")


@login_required
def update_flight(request, flight_code: str):
    flight = container.flight_repository().get_by_code(flight_code)
    if not flight:
        return render(request, "flight/error.html", {"message": "Flight not found"})

    if request.method == "POST":
        origin = request.POST.get("origin", "")
        destination = request.POST.get("destination", "")
        departure_time = parse_datetime(request.POST.get("departure_time", ""))
        arrival_time = parse_datetime(request.POST.get("arrival_time", ""))

        response = container.flight_service().update_flight(
            UpdateFlightRequest(
                flight_code=flight_code,
                origin=origin,
                destination=destination,
                departure_time=departure_time,
                arrival_time=arrival_time
            ),
            user=request.user
        )

        if not response.status:
            return render(request, "flight/flight_update.html", {
                "flight": flight,
                "is_successful": response.status,
                "message": response.message
            })
        return redirect("flight_list")

    return render(request, "flight/flight_update.html", {"flight": flight})


@login_required
def delete_flight(request, flight_id: uuid.UUID):
    response = container.flight_service().delete_flight(flight_id, request.user)
    if not response.status:
        return render(request, "flight/error.html", {"message": response.message})
    return redirect("flight_list")


@login_required
def view_flight(request, flight_id: uuid.UUID):
    flight = container.flight_repository().get(flight_id)
    if not flight:
        return render(request, "flight/error.html", {"message": "Flight not found"})
    return render(request, "flight/flight_details.html", {"flight": flight})


@login_required
def get_flight(request, flight_code: str):
    flight = container.flight_repository().get_by_code(flight_code)
    if not flight:
        return render(request, "flight/error.html", {"message": "Flight not found"})
    return render(request, "flight/flight_details.html", {"flight": flight})


