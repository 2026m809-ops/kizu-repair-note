from django.contrib import admin

from .models import Damage, Material, RepairLog


@admin.register(Damage)
class DamageAdmin(admin.ModelAdmin):
    list_display = ("title", "place", "kind", "level", "found_on", "is_fixed", "owner")
    list_filter = ("place", "kind", "level", "is_fixed")
    search_fields = ("title", "note")


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("name", "shop", "price", "purpose", "owner")
    list_filter = ("shop",)
    search_fields = ("name", "purpose")


@admin.register(RepairLog)
class RepairLogAdmin(admin.ModelAdmin):
    list_display = ("damage", "material", "done_on", "cost")
    list_filter = ("done_on",)
