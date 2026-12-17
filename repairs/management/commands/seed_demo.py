"""デモ用のサンプルデータを投入するコマンド。

使い方:
    python manage.py seed_demo
    python manage.py seed_demo --user demo
"""
import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from repairs.models import Damage, Material, RepairLog


class Command(BaseCommand):
    help = "デモ用のユーザー・キズ記録・材料・補修履歴を作成します。"

    def add_arguments(self, parser):
        parser.add_argument("--user", default="demo", help="作成するユーザー名")
        parser.add_argument("--password", default="demo12345", help="作成するユーザーのパスワード")

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["user"]
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password(options["password"])
            user.save()
            self.stdout.write(f"ユーザー {username} を作成しました（password: {options['password']}）")

        if Damage.objects.filter(owner=user).exists():
            self.stdout.write("既にデータがあるため、サンプル投入をスキップします。")
            return

        daiso_tape = Material.objects.create(
            owner=user,
            name="木目補修テープ ライトブラウン",
            shop="daiso",
            price=110,
            purpose="フローリングの小キズ隠し",
            memo="幅5cm。貼る前に埃を拭き取ると密着する。",
        )
        seria_wax = Material.objects.create(
            owner=user,
            name="家具用補修ワックス ウォルナット",
            shop="seria",
            price=220,
            purpose="凹み・色ハゲの補色",
            memo="少量を綿棒で。塗りすぎると目立つ。",
        )
        cando_sheet = Material.objects.create(
            owner=user,
            name="クッションフロア補修シート",
            shop="cando",
            price=110,
            purpose="剥がれの応急処置",
            memo="粘着が弱いので上からテープで固定。",
        )

        d1 = Damage.objects.create(
            owner=user,
            title="玄関の床に引っかき傷",
            place="floor",
            kind="scratch",
            level=1,
            found_on=datetime.date(2026, 11, 3),
            note="棚を動かしたときに付いた。長さ10cmくらい。",
        )
        d2 = Damage.objects.create(
            owner=user,
            title="キッチン床の剥がれ",
            place="kitchen",
            kind="peel",
            level=2,
            found_on=datetime.date(2026, 11, 18),
            note="流し前のクッションフロアが5cmほど浮いている。",
        )
        d3 = Damage.objects.create(
            owner=user,
            title="寝室の壁の汚れ",
            place="wall",
            kind="stain",
            level=1,
            found_on=datetime.date(2026, 12, 1),
            note="ベッドの背もたれが当たっていた跡。",
        )
        d4 = Damage.objects.create(
            owner=user,
            title="浴室ドアの凹み",
            place="bath",
            kind="dent",
            level=2,
            found_on=datetime.date(2026, 12, 9),
            note="入居時からあった可能性あり。写真を残しておく。",
            is_fixed=False,
        )

        RepairLog.objects.create(
            damage=d1,
            material=daiso_tape,
            done_on=datetime.date(2026, 11, 5),
            cost=110,
            result="遠目では分からないレベル。近づくと継ぎ目が見える。",
        )
        RepairLog.objects.create(
            damage=d2,
            material=cando_sheet,
            done_on=datetime.date(2026, 11, 20),
            cost=110,
            result="端が少し浮くので、上から透明テープで固定した。",
        )
        RepairLog.objects.create(
            damage=d3,
            material=seria_wax,
            done_on=datetime.date(2026, 12, 2),
            cost=220,
            result="汚れは薄くなったが完全には消えない。管理会社に報告済み。",
        )
        d1.is_fixed = True
        d1.save(update_fields=["is_fixed"])
        d2.is_fixed = True
        d2.save(update_fields=["is_fixed"])
        d3.is_fixed = True
        d3.save(update_fields=["is_fixed"])

        self.stdout.write(self.style.SUCCESS("サンプルデータを投入しました。"))
