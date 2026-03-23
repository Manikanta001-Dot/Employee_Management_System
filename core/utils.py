from core.models import ActivityLog
from accounts.models import CustomUser


def log_activity(request, action):

    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")

    user_agent = request.META.get("HTTP_USER_AGENT")

    user = request.user if request.user.is_authenticated else None

    ActivityLog.objects.create(
        user=user,
        action=action,
        ip_address=ip,
        user_agent=user_agent
    )



def generate_employee_id(role):

    if role == "Admin":
        prefix = "EMP20"
    elif role == "HOD":
        prefix = "EMP30"
    else:
        prefix = "EMP40"

    last_user = CustomUser.objects.filter(
        employee_id__startswith=prefix
    ).order_by("-employee_id").first()

    if last_user:
        last_number = int(last_user.employee_id.replace(prefix, ""))
        new_number = last_number + 1
    else:
        new_number = 1

    return f"{prefix}{new_number}"