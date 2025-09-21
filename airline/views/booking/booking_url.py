from django.urls import path

from airline.views.booking import booking_view

urlpatterns = [
    path("", booking_view.booking_list, name="booking_list"),
    path("<uuid:flight_id>/create/", booking_view.booking_create, name="booking_create"),
    # path("create/<uuid:flight_id>/", booking_view.booking_create, name="booking_create"),
    path("my_bookings/", booking_view.my_bookings, name="mybookings"),
    path("<uuid:booking_id>/", booking_view.booking_detail, name="booking_detail"),
    path("<uuid:booking_id>/update/", booking_view.booking_update, name="booking_update"),
    path("<uuid:booking_id>/delete/", booking_view.booking_delete, name="booking_delete"),
]
