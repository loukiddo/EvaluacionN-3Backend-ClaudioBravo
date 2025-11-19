from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.generic import ListView, DetailView, UpdateView
from django.urls import reverse_lazy

from .models import Sala, Reserva
from .forms import ReservaForm, ReservaUpdateForm


class SalaListView(ListView):
  
    model = Sala
    template_name = "sala_list.html"
    context_object_name = "salas"

    def get_queryset(self):
        return Sala.objects.all()


class SalaDetailView(DetailView):
   
    model = Sala
    template_name = "sala_detail.html"
    context_object_name = "sala"


def crear_reserva(request):
  
    if request.method == "POST":
        form = ReservaForm(request.POST)
        if form.is_valid():
            try:
                reserva = form.save()
                messages.success(
                    request,
                    f"Sala '{reserva.sala.nombre}' reservada correctamente "
                    f"hasta {reserva.fecha_termino:%d-%m %H:%M}."
                )
                return redirect("sala_list")
            except Exception as e:
                
                messages.error(request, f"No se pudo crear la reserva: {e}")
    else:
        form = ReservaForm()

    return render(request, "reserva_form.html", {"form": form})
def eliminar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)

    if request.method == "POST":
        sala_nombre = reserva.sala.nombre
        reserva.delete()
        messages.success(
            request,
            f"La reserva de la sala '{sala_nombre}' fue eliminada correctamente."
        )
        return redirect("sala_list")

    return render(request, "reserva_confirm_delete.html", {"reserva": reserva})



class ReservaUpdateView(UpdateView):
  
    model = Reserva
    form_class = ReservaUpdateForm
    template_name = "reserva_update.html"
    success_url = reverse_lazy("sala_list")

    def form_valid(self, form):
       
        reserva = form.save(commit=False)
        try:
            reserva.full_clean()
            reserva.save()
            messages.success(self.request, "Reserva actualizada correctamente.")
            return redirect(self.get_success_url())
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class HistorialReservasView(ListView):
    
    model = Reserva
    template_name = "historial_reservas.html"
    context_object_name = "reservas"
    ordering = ["-fecha_inicio"]
