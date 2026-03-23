from apscheduler.schedulers.background import BackgroundScheduler
from datetime import date
from .models import EmployeeSchedule, Attendance, Leave

def generate_daily_attendance():

    today = date.today()
    day_name = today.strftime("%A")

    schedules = EmployeeSchedule.objects.filter(
        day_of_week=day_name
    )

    for schedule in schedules:

        # If attendance already exists (Absent / Leave / Present)
        if Attendance.objects.filter(
            schedule=schedule,
            date=today
        ).exists():
            continue

        # If approved leave exists for this employee
        leave_exists = Leave.objects.filter(
            employee=schedule.employee,
            status="Approved",
            start_date__lte=today,
            end_date__gte=today
        ).exists()

        if leave_exists:
            Attendance.objects.create(
                schedule=schedule,
                date=today,
                status="Leave"
            )
        else:
            Attendance.objects.create(
                schedule=schedule,
                date=today,
                status="Present"
            )

def start():
    scheduler = BackgroundScheduler()
    scheduler.add_job(generate_daily_attendance, 'cron', hour=18, minute=0)
    scheduler.start()
