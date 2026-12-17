from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import DamageForm, MaterialForm, RepairLogForm
from .models import Damage, Material, RepairLog


@login_required
def home(request):
    damages = Damage.objects.filter(owner=request.user)
    materials = Material.objects.filter(owner=request.user)
    cost = RepairLog.objects.filter(damage__owner=request.user).aggregate(total=Sum("cost"))["total"] or 0

    context = {
        "total_count": damages.count(),
        "unfixed_count": damages.filter(is_fixed=False).count(),
        "material_count": materials.count(),
        "total_cost": cost,
        "unfixed_list": damages.filter(is_fixed=False)[:5],
        "recent_repairs": RepairLog.objects.filter(damage__owner=request.user).select_related("damage", "material")[:5],
    }
    return render(request, "home.html", context)


@login_required
def damage_list(request):
    q = request.GET.get("q", "").strip()
    place = request.GET.get("place", "")
    status = request.GET.get("status", "")

    damages = Damage.objects.filter(owner=request.user)
    if q:
        damages = damages.filter(Q(title__icontains=q) | Q(note__icontains=q))
    if place:
        damages = damages.filter(place=place)
    if status == "fixed":
        damages = damages.filter(is_fixed=True)
    elif status == "unfixed":
        damages = damages.filter(is_fixed=False)

    context = {
        "damages": damages,
        "q": q,
        "place": place,
        "status": status,
        "place_choices": Damage.PLACE_CHOICES,
    }
    return render(request, "repairs/damage_list.html", context)


@login_required
def damage_detail(request, pk):
    damage = get_object_or_404(Damage, pk=pk, owner=request.user)
    return render(request, "repairs/damage_detail.html", {"damage": damage})


@login_required
def damage_create(request):
    if request.method == "POST":
        form = DamageForm(request.POST)
        if form.is_valid():
            damage = form.save(commit=False)
            damage.owner = request.user
            damage.save()
            messages.success(request, "キズ記録を登録しました。")
            return redirect(damage)
    else:
        form = DamageForm()
    return render(request, "repairs/damage_form.html", {"form": form, "title": "キズを記録する"})


@login_required
def damage_update(request, pk):
    damage = get_object_or_404(Damage, pk=pk, owner=request.user)
    if request.method == "POST":
        form = DamageForm(request.POST, instance=damage)
        if form.is_valid():
            form.save()
            messages.success(request, "キズ記録を更新しました。")
            return redirect(damage)
    else:
        form = DamageForm(instance=damage)
    return render(request, "repairs/damage_form.html", {"form": form, "title": "キズ記録を編集する", "damage": damage})


@login_required
def damage_delete(request, pk):
    damage = get_object_or_404(Damage, pk=pk, owner=request.user)
    if request.method == "POST":
        damage.delete()
        messages.success(request, "キズ記録を削除しました。")
        return redirect("repairs:damage_list")
    return render(request, "repairs/damage_confirm_delete.html", {"damage": damage})


@login_required
@require_POST
def toggle_fixed(request, pk):
    damage = get_object_or_404(Damage, pk=pk, owner=request.user)
    damage.is_fixed = not damage.is_fixed
    damage.save(update_fields=["is_fixed", "updated_at"])
    return JsonResponse({"ok": True, "is_fixed": damage.is_fixed})


@login_required
def material_list(request):
    q = request.GET.get("q", "").strip()
    shop = request.GET.get("shop", "")

    materials = Material.objects.filter(owner=request.user)
    if q:
        materials = materials.filter(Q(name__icontains=q) | Q(purpose__icontains=q))
    if shop:
        materials = materials.filter(shop=shop)

    context = {
        "materials": materials,
        "q": q,
        "shop": shop,
        "shop_choices": Material.SHOP_CHOICES,
        "total_price": materials.aggregate(total=Sum("price"))["total"] or 0,
    }
    return render(request, "repairs/material_list.html", context)


@login_required
def material_create(request):
    if request.method == "POST":
        form = MaterialForm(request.POST)
        if form.is_valid():
            material = form.save(commit=False)
            material.owner = request.user
            material.save()
            messages.success(request, "補修材料を登録しました。")
            return redirect("repairs:material_list")
    else:
        form = MaterialForm()
    return render(request, "repairs/material_form.html", {"form": form, "title": "材料を登録する"})


@login_required
def material_update(request, pk):
    material = get_object_or_404(Material, pk=pk, owner=request.user)
    if request.method == "POST":
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, "材料を更新しました。")
            return redirect("repairs:material_list")
    else:
        form = MaterialForm(instance=material)
    return render(request, "repairs/material_form.html", {"form": form, "title": "材料を編集する"})


@login_required
def material_delete(request, pk):
    material = get_object_or_404(Material, pk=pk, owner=request.user)
    if request.method == "POST":
        material.delete()
        messages.success(request, "材料を削除しました。")
        return redirect("repairs:material_list")
    return render(request, "repairs/material_confirm_delete.html", {"material": material})


@login_required
def repair_create(request, pk):
    damage = get_object_or_404(Damage, pk=pk, owner=request.user)
    if request.method == "POST":
        form = RepairLogForm(request.POST, owner=request.user)
        if form.is_valid():
            log = form.save(commit=False)
            log.damage = damage
            log.save()
            damage.is_fixed = True
            damage.save(update_fields=["is_fixed", "updated_at"])
            messages.success(request, "補修記録を追加しました。")
            return redirect(damage)
    else:
        form = RepairLogForm(owner=request.user)
    return render(request, "repairs/repair_form.html", {"form": form, "damage": damage})
