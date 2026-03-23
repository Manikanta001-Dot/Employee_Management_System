def user_roles(request):

    user = request.user

    is_hod = False
    is_employee = False

    if user.is_authenticated:
        is_hod = user.groups.filter(name="HOD").exists()
        is_employee = user.groups.filter(name="Employee").exists()

    return {
        "is_hod": is_hod,
        "is_employee": is_employee
    }