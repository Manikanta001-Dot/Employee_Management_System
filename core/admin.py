from django.contrib import admin
from .models import Department, EmployeeProfile, Period, EmployeeSchedule, Attendance, Leave


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'hod')


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'designation')


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ('employee', 'start_date', 'end_date', 'status', 'applied_on')

@admin.register(Period)
class PeriodAdmin(admin.ModelAdmin):
    list_display = ('period_number', 'start_time', 'end_time')


@admin.register(EmployeeSchedule)
class EmployeeScheduleAdmin(admin.ModelAdmin):
    list_display = ('employee', 'day_of_week', 'period')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('schedule', 'date', 'status')

