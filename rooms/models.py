from django.contrib.auth.models import User
from django.db import models
from django.db import models



class Room(models.Model):
    number = models.CharField(max_length=10)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.IntegerField()

    def __str__(self):
        return f"Комната {self.number}"


class Room(models.Model):
    number = models.CharField(max_length=10)  # номер или название
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    capacity = models.PositiveIntegerField()  # количество мест

    def __str__(self):
        return f'{self.number} ({self.capacity} мест)'

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.room.number} с {self.start_date} по {self.end_date}'



