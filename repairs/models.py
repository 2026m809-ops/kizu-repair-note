from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Damage(models.Model):
    """部屋で見つけたキズ・汚れの記録。"""

    PLACE_CHOICES = [
        ("floor", "床"),
        ("wall", "壁・クロス"),
        ("door", "ドア・建具"),
        ("kitchen", "キッチン"),
        ("bath", "風呂・洗面"),
        ("other", "その他"),
    ]
    KIND_CHOICES = [
        ("scratch", "キズ"),
        ("dent", "凹み"),
        ("stain", "汚れ"),
        ("peel", "剥がれ"),
        ("crack", "ひび割れ"),
    ]
    LEVEL_CHOICES = [(1, "小"), (2, "中"), (3, "大")]

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="記録者", related_name="damages"
    )
    title = models.CharField("件名", max_length=80)
    place = models.CharField("場所", max_length=20, choices=PLACE_CHOICES, default="floor")
    kind = models.CharField("種類", max_length=20, choices=KIND_CHOICES, default="scratch")
    level = models.IntegerField("程度", choices=LEVEL_CHOICES, default=1)
    found_on = models.DateField("見つけた日")
    note = models.TextField("メモ", blank=True)
    photo_url = models.URLField("写真URL", blank=True, help_text="任意。画像のURLを貼り付け")
    is_fixed = models.BooleanField("対応済み", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-found_on", "-id"]
        verbose_name = "キズ記録"
        verbose_name_plural = "キズ記録"

    def __str__(self):
        return f"{self.title}（{self.get_place_display()}）"

    def get_absolute_url(self):
        return reverse("repairs:damage_detail", args=[self.pk])

    @property
    def total_cost(self):
        return sum(item.cost for item in self.repairs.all())

    @property
    def level_class(self):
        return {1: "success", 2: "warning", 3: "danger"}.get(self.level, "secondary")


class Material(models.Model):
    """100均などで買った補修材料。"""

    SHOP_CHOICES = [
        ("daiso", "ダイソー"),
        ("seria", "セリア"),
        ("cando", "キャンドゥ"),
        ("other", "その他"),
    ]

    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="登録者", related_name="materials"
    )
    name = models.CharField("商品名", max_length=80)
    shop = models.CharField("購入店", max_length=20, choices=SHOP_CHOICES, default="daiso")
    price = models.IntegerField("価格（円）", default=110)
    purpose = models.CharField("用途", max_length=120, blank=True)
    memo = models.TextField("メモ", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "補修材料"
        verbose_name_plural = "補修材料"

    def __str__(self):
        return f"{self.name}（{self.get_shop_display()}）"

    def get_absolute_url(self):
        return reverse("repairs:material_list")


class RepairLog(models.Model):
    """実際に補修した作業の記録。"""

    damage = models.ForeignKey(
        Damage, on_delete=models.CASCADE, related_name="repairs", verbose_name="対象のキズ"
    )
    material = models.ForeignKey(
        Material,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repairs",
        verbose_name="使った材料",
    )
    done_on = models.DateField("実施日")
    cost = models.IntegerField("費用（円）", default=0)
    result = models.TextField("結果メモ", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-done_on", "-id"]
        verbose_name = "補修記録"
        verbose_name_plural = "補修記録"

    def __str__(self):
        return f"{self.damage.title} / {self.done_on}"
