from django.urls import path
from airline.views.passenger import passenger_views

urlpatterns = [
    path("dashboard/", passenger_views.passenger_dashboard, name="passenger_dashboard"),
    path("create/", passenger_views.create, name="passenger_create"),
    path("update/<uuid:passenger_id>/", passenger_views.update, name="passenger_update"),
    path("list/", passenger_views.list, name="passenger_list"),
    path("view/<uuid:passenger_id>/", passenger_views.view, name="passenger_view"),
    path("get/<str:email>/", passenger_views.get, name="passenger_get"),
    path("delete/<uuid:passenger_id>/", passenger_views.delete, name="passenger_delete"),
]
