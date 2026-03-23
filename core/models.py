from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone


# --------------------
# Department Model
# --------------------
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    hod = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hod_department'
    )

    def __str__(self):
        return self.name


# --------------------
# Employee Profile Model
# --------------------
class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    designation = models.CharField(
        max_length=20,
        choices=[
            ("Admin", "Admin"),
            ("HOD", "HOD"),
            ("Faculty", "Faculty"),
        ]
    )

    def __str__(self):
        dept = self.department.name if self.department else "No Department"
        return f"{self.user.employee_id} - {dept}"


# --------------------
# Period Model
# --------------------
class Period(models.Model):
    period_number = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"P{self.period_number} ({self.start_time} - {self.end_time})"


# --------------------
# Employee Schedule Model
# --------------------
class EmployeeSchedule(models.Model):

    DAYS_OF_WEEK = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    day_of_week = models.CharField(max_length=10, choices=DAYS_OF_WEEK)
    period = models.ForeignKey(
        Period,
        on_delete=models.CASCADE,
        related_name='schedules'
    )

    class Meta:
        unique_together = ('employee', 'day_of_week', 'period')

    def __str__(self):
        return f"{self.employee.user.employee_id} - {self.day_of_week} - P{self.period.period_number}"


# --------------------
# Attendance Model
# --------------------
class Attendance(models.Model):

    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Leave', 'Leave'),
    ]

    schedule = models.ForeignKey(
        EmployeeSchedule,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Present'
    )

    class Meta:
        unique_together = ('schedule', 'date')

    def __str__(self):
        return f"{self.schedule.employee.user.employee_id} - {self.date} - {self.status}"


# --------------------
# Leave Model
# --------------------
class Leave(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name="leaves"
    )

    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-applied_on']

    def clean(self):

        today = timezone.now().date()

        # 1️⃣ End date cannot be before start date
        if self.end_date < self.start_date:
            raise ValidationError("End date cannot be before start date.")

        # 2️⃣ Prevent applying leave for past dates
        if self.start_date < today:
            raise ValidationError("You cannot apply leave for past dates.")

        # 3️⃣ Prevent overlapping leave
        overlapping = Leave.objects.filter(
            employee=self.employee,
            start_date__lte=self.end_date,
            end_date__gte=self.start_date
        ).exclude(pk=self.pk)

        if overlapping.exists():
            raise ValidationError("Overlapping leave already exists.")

    def __str__(self):
        return f"{self.employee.user.employee_id} - {self.status}"

class ActivityLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    action = models.CharField(max_length=255)

    ip_address = models.GenericIPAddressField(null=True, blank=True)

    user_agent = models.TextField(null=True, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.employee_id} - {self.action}"