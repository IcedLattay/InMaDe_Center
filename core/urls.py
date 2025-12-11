from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.notifications_list, name="notifications_list"),
    path("api/", views.notifications_api, name="notifications_api"),
    path("mark-read/", views.mark_read, name="notifications_mark_read"),
]
