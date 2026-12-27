from django.db import models

from .duration import format_duration, shift_minutes


class DoctorSchedule(models.Model):
    doctor_name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return self.doctor_name

    @property
    def duration(self):
        minutes = shift_minutes(self.start_time, self.end_time)
        return format_duration(minutes)
