from django.urls import path

from . import views

app_name = "repairs"

urlpatterns = [
    path("", views.home, name="home"),
    path("damages/", views.damage_list, name="damage_list"),
    path("damages/new/", views.damage_create, name="damage_create"),
    path("damages/<int:pk>/", views.damage_detail, name="damage_detail"),
    path("damages/<int:pk>/edit/", views.damage_update, name="damage_update"),
    path("damages/<int:pk>/delete/", views.damage_delete, name="damage_delete"),
    path("damages/<int:pk>/toggle/", views.toggle_fixed, name="toggle_fixed"),
    path("damages/<int:pk>/repairs/new/", views.repair_create, name="repair_create"),
    path("materials/", views.material_list, name="material_list"),
    path("materials/new/", views.material_create, name="material_create"),
    path("materials/<int:pk>/edit/", views.material_update, name="material_update"),
    path("materials/<int:pk>/delete/", views.material_delete, name="material_delete"),
]
