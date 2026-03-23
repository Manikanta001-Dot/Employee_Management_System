from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpResponseForbidden
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.db.models import Case, When, IntegerField, Count
from datetime import timedelta
from functools import wraps
from collections import defaultdict
import csv
from core.utils import log_activity
from django.db import transaction
from core.utils import generate_employee_id
from django.db.models import Count, Q, Max
from core.models import Department, EmployeeProfile, EmployeeSchedule
from accounts.models import CustomUser



from accounts.models import CustomUser
from core.models import (
    EmployeeSchedule,
    EmployeeProfile,
    Department,
    Attendance,
    Leave,
    ActivityLog
)

# ---------------- ROLE DECORATOR ----------------

def role_required(role_name):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            user = request.user

            if role_name == "Admin":
                if not user.is_superuser:
                    return redirect("dashboard")

            elif role_name == "HOD":
                if not user.groups.filter(name="HOD").exists():
                    return redirect("dashboard")

            elif role_name == "Employee":
                if not user.groups.filter(name="Employee").exists():
                    return redirect("dashboard")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# ---------------- DASHBOARD ROUTER ----------------

@login_required
def dashboard_router(request):

    user = request.user

    if user.is_superuser:
        return redirect("admin_dashboard")

    elif user.groups.filter(name="HOD").exists():
        return redirect("hod_dashboard")

    elif user.groups.filter(name="Employee").exists():
        return redirect("employee_dashboard")

    return redirect("login")


# ---------------- ACTIVITY LOGS ----------------

@login_required
def activity_logs(request):

    user = request.user

    if user.is_superuser:
        logs = ActivityLog.objects.all().order_by("-timestamp")
    else:
        logs = ActivityLog.objects.filter(user=user).order_by("-timestamp")

    return render(request, "activity_logs.html", {"logs": logs})


# ---------------- ADMIN DASHBOARD ----------------

@login_required
@role_required("Admin")
def admin_dashboard(request):

    total_hods = EmployeeProfile.objects.filter(designation="HOD").count()
    total_faculty = EmployeeProfile.objects.filter(designation="Faculty").count()
    employee_profiles = EmployeeProfile.objects.filter(designation__in=["HOD", "Faculty"]).count()
    total_schedules = EmployeeSchedule.objects.count()

    faculty_workload = (
        EmployeeSchedule.objects
        .values(
            "employee__user__employee_id",
            "employee__user__username"
        )
        .annotate(total_classes=Count("id"))
        .order_by("employee__user__employee_id")
    )

    day_order = Case(
        When(day_of_week="Monday", then=1),
        When(day_of_week="Tuesday", then=2),
        When(day_of_week="Wednesday", then=3),
        When(day_of_week="Thursday", then=4),
        When(day_of_week="Friday", then=5),
        When(day_of_week="Saturday", then=6),
        output_field=IntegerField(), 
    )

    schedule_density = (
        EmployeeSchedule.objects
        .values("day_of_week")
        .annotate(
            total=Count("id"),
            order=day_order
        )
        .order_by("order")
    )

    department_stats = (
        EmployeeProfile.objects
        .filter(designation__in=["HOD", "Faculty"])
        .values("department__name")
        .annotate(total=Count("id"))
        .order_by("department__name")
    )

    context = {
        "total_hods": total_hods,
        "total_faculty": total_faculty,
        "employee_profiles": employee_profiles,
        "department_stats": department_stats,
        "faculty_workload": faculty_workload,
        "schedule_density": schedule_density,
    }

    return render(request, "admin_dashboard.html", context)


# ---------------- EMPLOYEE DASHBOARD ----------------

@login_required
@role_required("Employee")
def employee_dashboard(request):

    profile = request.user.profile

    schedules = EmployeeSchedule.objects.filter(employee=profile)

    total_classes = schedules.count()
    working_days = schedules.values("day_of_week").distinct().count()
    working_hours = total_classes

    context = {
        "profile": profile,
        "total_classes": total_classes,
        "working_days": working_days,
        "working_hours": working_hours
    }

    return render(request, "employee_dashboard.html", context)


# ---------------- HOD DASHBOARD ----------------

@login_required
@role_required("HOD")
def hod_dashboard(request):

    hod_profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user
    )

    department = hod_profile.department

    schedules = EmployeeSchedule.objects.filter(
        employee=hod_profile
    ).select_related("period")

    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
    periods = [1,2,3,4,5,6]

    timetable = {}

    for day in days:
        timetable[day] = {}
        for p in periods:
            timetable[day][p] = False

    for s in schedules:
        timetable[s.day_of_week][s.period.period_number] = True

    total_classes = schedules.count()
    working_days = schedules.values("day_of_week").distinct().count()
    working_hours = total_classes
 
    departments = Department.objects.annotate(
        faculty_count=Count(
            "employeeprofile",
            filter=Q(employeeprofile__designation="Faculty")
        ),
        hod_name=Max(
            "employeeprofile__user__username",
            filter=Q(employeeprofile__designation="HOD")
        )
    )

    faculty_members = EmployeeProfile.objects.filter(
        department=department,
        designation="Faculty"
    ).select_related("user")

    faculty_count = faculty_members.count()

    context = {
        "hod": hod_profile,
        "department": department,
        "timetable": timetable,
        "total_classes": total_classes,
        "working_days": working_days,
        "working_hours": working_hours,
        "faculty_members": faculty_members,
        "departments": departments,
        "faculty_count": faculty_count
    }

    return render(request, "hod_dashboard.html", context)


# ---------------- APPLY LEAVE ----------------

@login_required
@role_required("Employee")
def apply_leave(request):

    error = None

    if request.method == "POST":

        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        reason = request.POST.get("reason")

        leave = Leave(
            employee=request.user.profile,
            start_date=start_date,
            end_date=end_date,
            reason=reason
        )

        try:
            leave.full_clean()
            leave.save()
            return redirect("apply_leave")

        except ValidationError as e:
            error = e.messages[0]

    leaves = Leave.objects.filter(employee__user=request.user)

    return render(request, "apply_leave.html", {"leaves": leaves, "error": error})


# ---------------- EMPLOYEE TIMETABLE ----------------

@login_required
@role_required("Employee")
def employee_timetable(request):

    profile = request.user.profile

    schedules = EmployeeSchedule.objects.filter(
        employee=profile
    ).select_related("period")

    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
    periods = [1,2,3,4,5,6]

    timetable = {}

    for day in days:
        timetable[day] = {}
        for p in periods:
            timetable[day][p] = False

    for s in schedules:
        timetable[s.day_of_week][s.period.period_number] = True

    matrix = []

    for day in days:
        row = {"day": day, "periods": []}

        for p in periods:
            row["periods"].append(timetable[day][p])

        matrix.append(row)

    return render(request, "employee_timetable.html", {"matrix": matrix})


# ---------------- ADMIN USER MANAGEMENT ----------------

@login_required
@role_required("Admin")
def manage_users(request):

    search_query = request.GET.get("search", "")
    users = CustomUser.objects.all().order_by("employee_id")

    if search_query:
        users = users.filter(
            employee_id__icontains=search_query
        ) | users.filter(
            username__icontains=search_query
        ) | users.filter(
            email__icontains=search_query
        )

    paginator = Paginator(users, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "manage_users.html", {
        "page_obj": page_obj,
        "search_query": search_query,
    })


# ---------------- ADD USER ----------------


# ---------------- ADD USER ----------------

@login_required
@role_required("Admin")
def add_user(request):

    User = get_user_model()

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = request.POST.get("role")
        department_name = request.POST.get("department")
        employee_id = generate_employee_id(role)

        if User.objects.filter(username=username).exists():
            return render(request, "add_user.html", {
                "error": "Username already exists"
            })

        with transaction.atomic():

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                employee_id=employee_id
            )

            group = Group.objects.get(name=role)
            user.groups.add(group)

            department_obj = None

            if department_name:
                department_obj, _ = Department.objects.get_or_create(
                    name=department_name
                )

            EmployeeProfile.objects.update_or_create(
                user=user,
                defaults={
                    "department": department_obj,
                    "designation": role
                }
            )

        return redirect("manage_users")

    return render(request, "add_user.html")


# ---------------- USER STATUS ----------------

@login_required
@role_required("Admin")
def toggle_user_status(request, user_id):

    User = get_user_model()
    user = get_object_or_404(User, id=user_id)

    if user.is_superuser:
        return redirect("manage_users")

    user.is_active = not user.is_active
    user.save()

    return redirect("manage_users")


# ---------------- DELETE USER ----------------

@login_required
@role_required("Admin")
def delete_user(request, user_id):

    User = get_user_model()
    user = get_object_or_404(User, id=user_id)

    if user.is_superuser:
        return redirect("manage_users")

    user.delete()

    return redirect("manage_users")


# ---------------- EDIT USER ----------------

@login_required
@role_required("Admin")
def edit_user(request, user_id):

    User = get_user_model()
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":

        user.username = request.POST.get("username")
        user.email = request.POST.get("email")
        user.save()

        return redirect("manage_users")

    return render(request, "edit_user.html", {"user": user})


# ---------------- RESET PASSWORD ----------------

@login_required
@role_required("Admin")
def reset_password(request, user_id):

    User = get_user_model()
    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":

        new_password = request.POST.get("password")
        user.set_password(new_password)
        user.save()

        return redirect("manage_users")

    return render(request, "reset_password.html", {"user": user})


# ---------------- MARK ATTENDANCE DISABLED ----------------

@login_required
def mark_attendance(request):
    return HttpResponseForbidden("Attendance marking is disabled.")

# ---------------- HOD DEPARTMENT OVERVIEW ----------------

@login_required
@role_required("HOD")
def department_overview(request):

    hod_profile = request.user.profile
    department = hod_profile.department

    faculty = (
        EmployeeProfile.objects
        .filter(
            department=department,
            designation="Faculty"
        )
        .select_related("user")
        .annotate(total_classes=Count("schedules"))
    )

    context = {
        "department": department,
        "faculty": faculty
    }

    return render(request, "department_overview.html", context)

@login_required
@role_required("HOD")
def manage_leaves(request):

    department = request.user.hod_department

    leaves = Leave.objects.filter(
        employee__department=department,
        status="Pending"
    )

    return render(request, "manage_leaves.html", {
        "leaves": leaves
    })

@login_required
@role_required("HOD")
def update_leave_status(request, leave_id, action):

    leave = get_object_or_404(Leave, id=leave_id)

    if leave.status != "Pending":
        return redirect("manage_leaves")

    if action == "approve":
        leave.status = "Approved"
        leave.save()

    elif action == "reject":
        leave.status = "Rejected"
        leave.save()

    return redirect("manage_leaves")