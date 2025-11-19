import re
from django import forms
from django.utils import timezone
from datetime import timedelta

from .models import Reserva


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = [
            "nombre_responsable",
            "rut_responsable",
            "sala",
            "n_personas",
        ]

    def clean_sala(self):
        sala = self.cleaned_data["sala"]
        if not sala.habilitada:
            raise forms.ValidationError("Esta sala no está habilitada para reservas.")
        return sala

    def clean_rut_responsable(self):
     
        rut = self.cleaned_data.get("rut_responsable")
        rut_normalizado = validar_rut(rut)
        return rut_normalizado

    def save(self, commit=True):
        reserva = super().save(commit=False)
        ahora = timezone.now()
        reserva.fecha_inicio = ahora
        reserva.fecha_termino = ahora + timedelta(hours=2)
        reserva.full_clean()
        if commit:
            reserva.save()
        return reserva

class ReservaUpdateForm(forms.ModelForm):
  
    class Meta:
        model = Reserva
        fields = [
            "nombre_responsable",
            "rut_responsable",
            "sala",
            "n_personas",
            "fecha_inicio",
            "fecha_termino",
        ]
        widgets = {
            "fecha_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "fecha_termino": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
def normalizar_rut(rut: str) -> str:

    rut = rut.replace(".", "").replace("-", "").strip().upper()
    return rut


def validar_rut(rut: str) -> str:

    from django import forms

    rut = normalizar_rut(rut)

    
    if not re.match(r"^\d{7,8}[0-9K]$", rut):
        raise forms.ValidationError(
            "El RUT debe tener 7 u 8 dígitos más dígito verificador, por ejemplo 12345678-9."
        )

    cuerpo = rut[:-1]
    dv_ingresado = rut[-1]

    
    factores = [2, 3, 4, 5, 6, 7]
    suma = 0
    indice_factor = 0

    for digito in reversed(cuerpo):
        suma += int(digito) * factores[indice_factor]
        indice_factor = (indice_factor + 1) % len(factores)

    resto = suma % 11
    dv_calculado_num = 11 - resto

    if dv_calculado_num == 11:
        dv_calculado = "0"
    elif dv_calculado_num == 10:
        dv_calculado = "K"
    else:
        dv_calculado = str(dv_calculado_num)

    if dv_ingresado != dv_calculado:
        raise forms.ValidationError("El dígito verificador del RUT no es válido.")

    
    return rut