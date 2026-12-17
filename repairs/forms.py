from django import forms

from .models import Damage, Material, RepairLog


class DamageForm(forms.ModelForm):
    class Meta:
        model = Damage
        fields = ["title", "place", "kind", "level", "found_on", "note", "photo_url", "is_fixed"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "例：玄関の床に引っかき傷"}),
            "place": forms.Select(attrs={"class": "form-select"}),
            "kind": forms.Select(attrs={"class": "form-select"}),
            "level": forms.Select(attrs={"class": "form-select"}),
            "found_on": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "note": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "気づいた状況、大家・管理会社への連絡など"}),
            "photo_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "is_fixed": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ["name", "shop", "price", "purpose", "memo"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "例：木目補修シート ライトブラウン"}),
            "shop": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "purpose": forms.TextInput(attrs={"class": "form-control", "placeholder": "例：フローリングの小キズ隠し"}),
            "memo": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }


class RepairLogForm(forms.ModelForm):
    class Meta:
        model = RepairLog
        fields = ["material", "done_on", "cost", "result"]
        widgets = {
            "material": forms.Select(attrs={"class": "form-select"}),
            "done_on": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "cost": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "result": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "仕上がり、残った傷、次回の注意点"}),
        }

    def __init__(self, *args, **kwargs):
        owner = kwargs.pop("owner", None)
        super().__init__(*args, **kwargs)
        if owner is not None:
            self.fields["material"].queryset = Material.objects.filter(owner=owner)
