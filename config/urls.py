from django.contrib import admin
from django.urls import path
from core import views

from accounts.views import login_view, logout_view


urlpatterns = [

    path('admin/', admin.site.urls),

    # Authentication
    path('', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # Dashboard router
    path('dashboard/', views.dashboard_router, name='dashboard'),

    # Admin dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    path("manage-users/", views.manage_users, name="manage_users"),
    path("add-user/", views.add_user, name="add_user"),
    path('toggle-user/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('edit-user/<int:user_id>/', views.edit_user, name='edit_user'),
    path("activity-logs/", views.activity_logs, name="activity_logs"),
    path('reset-password/<int:user_id>/', views.reset_password, name='reset_password'),
    path("delete-user/<int:user_id>/", views.delete_user, name="delete_user"),
    path("manage-users/", views.manage_users, name="manage_users"),
    # HOD
    path('hod-dashboard/', views.hod_dashboard, name='hod_dashboard'),

    path(
        'department-overview/',
        views.department_overview,
        name='department_overview'
    ),

    path(
        'manage-leaves/',
        views.manage_leaves,
        name='manage_leaves'
    ),


    path(
        'leave-action/<int:leave_id>/<str:action>/',
        views.update_leave_status,
        name='update_leave_status'
    ),

    # Employee
    path(
        'employee-dashboard/',
        views.employee_dashboard,
        name='employee_dashboard'
    ),

    path(
        'employee-timetable/',
        views.employee_timetable,
        name='employee_timetable'
    ),

    path(
        'apply-leave/',
        views.apply_leave,
        name='apply_leave'
    ),

]