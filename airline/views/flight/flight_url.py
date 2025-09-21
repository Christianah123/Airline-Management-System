from django.urls import path

from airline.views.flight import flight_view

urlpatterns = [
    path('flights/', flight_view.list_flights, name='flight_list'),  # List all flights
    path('flights/create/', flight_view.create_flight, name='flight_create'),  # Create flight
    path('flights/update/<str:flight_code>/', flight_view.update_flight, name='flight_update'),  # Update flight
    path('flights/delete/<uuid:flight_id>/', flight_view.delete_flight, name='flight_delete'),  # Delete flight
    path('flights/view/<uuid:flight_id>/', flight_view.view_flight, name='flight_view'),  # View by ID
    path('flights/<str:flight_code>/', flight_view.get_flight, name='flight_detail'),  # View by code
]
