from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta

class Sala(models.Model):
    
    nombre = models.CharField(max_length=100, unique=True)
    capacidad_maxima = models.PositiveIntegerField()
  
    habilitada = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} (capacidad {self.capacidad_maxima})"

    @property
    def reserva_activa(self):
      
        ahora = timezone.now()
        return (
            self.reserva_set
            .filter(fecha_inicio__lte=ahora, fecha_termino__gte=ahora)
            .order_by("-fecha_inicio")
            .first()
        )

    @property
    def esta_reservada(self):
        
        return self.reserva_activa is not None

    @property
    def disponibilidad_texto(self):
      
        if not self.habilitada:
            return "No habilitada"
        return "Reservada" if self.esta_reservada else "Disponible"


class Reserva(models.Model):
   
    nombre_responsable = models.CharField(max_length=100)
    rut_responsable = models.CharField(max_length=12)

  
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE)

   
    n_personas = models.PositiveIntegerField()

    
    fecha_inicio = models.DateTimeField()
    fecha_termino = models.DateTimeField()

    class Meta:
        ordering = ["-fecha_inicio"]

    def __str__(self):
        return (
            f"Reserva {self.sala.nombre} - {self.nombre_responsable} "
            f"({self.fecha_inicio:%d-%m %H:%M})"
        )

    def clean(self):
    
        super().clean()

        
        if self.fecha_inicio is None or self.fecha_termino is None:
            return

        if self.fecha_termino <= self.fecha_inicio:
            raise ValidationError("La fecha de término debe ser posterior al inicio.")

      
        if self.fecha_termino - self.fecha_inicio > timedelta(hours=2):
            raise ValidationError("La reserva no puede durar más de 2 horas.")

      
        if self.n_personas > self.sala.capacidad_maxima:
            raise ValidationError(
                "La cantidad de personas excede la capacidad de la sala."
            )

        
        solapadas = Reserva.objects.filter(
            sala=self.sala,
            fecha_inicio__lt=self.fecha_termino,
            fecha_termino__gt=self.fecha_inicio,
        )
        if self.pk:
            solapadas = solapadas.exclude(pk=self.pk)

        if solapadas.exists():
            raise ValidationError("La sala ya está reservada en ese horario.")
