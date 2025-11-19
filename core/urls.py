from django.urls import path
from . import views

urlpatterns = [
    path("", views.SalaListView.as_view(), name="sala_list"),
    path("sala/<int:pk>/", views.SalaDetailView.as_view(), name="sala_detail"),
    path("reservar/", views.crear_reserva, name="crear_reserva"),
    path("reserva/<int:pk>/editar/",views.ReservaUpdateView.as_view(),name="editar_reserva"),
    path("historial/", views.HistorialReservasView.as_view(),name="historial_reservas"),
    path("reserva/<int:pk>/eliminar/", views.eliminar_reserva, name="eliminar_reserva"),


]
