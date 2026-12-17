# キズ修復ノート（Kizu Repair Note）

一人暮らし・留学生向けの「部屋のキズ記録＋100均補修メモ」アプリ。

## 1. 解決したい課題

留学生の多くは退去時に「自分が付けた覚えのないキズ」で敷金を引かれる。
入居時から生活の中で見つけたキズを写真と日付で残し、100均の材料でどう直したかまで
記録しておけば、退去時に「いつ・どこに・何があったか」を説明できる。

- ターゲット：日本で一人暮らしをする留学生（入居1年目〜）
- 既存サービスとの違い：賃貸トラブルの「証拠集め」と「100均での自己補修」を1つにした点

## 2. 主な機能

| 機能 | 内容 |
|---|---|
| 認証 | ログイン／ログアウト（自分の記録だけが見える） |
| キズ記録 CRUD | 件名・場所・種類・程度・発見日・メモ・写真URL |
| 補修材料 CRUD | 商品名・購入店（ダイソー／セリア／キャンドゥ）・価格・用途 |
| 補修履歴 | キズごとに実施日・使った材料・費用・結果を記録 |
| 検索・絞り込み | キーワード／場所／対応状態、材料は店舗で絞り込み |
| 非同期処理 | 一覧画面の「対応済み」ボタンを fetch で即時切り替え（ページ再読み込みなし） |
| ダッシュボード | 記録件数・未対応件数・材料数・補修費用合計を集計 |

## 3. データモデル

- `Damage`（キズ記録）… owner / title / place / kind / level / found_on / note / photo_url / is_fixed
- `Material`（補修材料）… owner / name / shop / price / purpose / memo
- `RepairLog`（補修記録）… damage → Damage、material → Material / done_on / cost / result

`Damage 1 : N RepairLog`、`Material 1 : N RepairLog`。
材料を削除しても履歴は残るよう `on_delete=SET_NULL`、キズを削除すると履歴も消える `CASCADE`。

## 4. ローカルでの起動

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`.env` をプロジェクト直下に作成（GitHub には上げない）：

```ini
SECRET_KEY='ここに自分のSECRET_KEY'
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

## 5. 本番環境（Render）へのデプロイ

```bash
# Build Command
pip install -r requirements.txt; python manage.py collectstatic --no-input; python manage.py migrate

# Start Command
waitress-serve --listen=*:8000 config.wsgi:application
```

Render の Environment Variables：

| Key | Value |
|---|---|
| SECRET_KEY | `.env` と同じ値 |
| DEBUG | False |
| ALLOWED_HOSTS | `*` または `アプリ名.onrender.com` |
| PYTHON_VERSION | 3.11.4 |

## 6. 開発ログ（詰まった点と解決）

1. **本番で Bad Request (400)**：`DEBUG=False` にすると `ALLOWED_HOSTS` 外のドメインを拒否するため。
   Render のドメインを追加して解決。
2. **CSS が当たらない**：`collectstatic` を実行していなかった。`STATIC_ROOT` を設定し、
   Build Command に `collectstatic --no-input` を追加。
3. **写真アップロードをやめた理由**：Render 無料プランはディスクが一時的で画像が消える。
   そのため `ImageField` ではなく画像 URL の入力にし、Pillow 依存も外した。
4. **一覧の「対応済み」切り替え**：最初はフォーム送信でページ全体を再読み込みしていたが、
   `fetch` + `JsonResponse` に変更して体感速度を改善。
5. **他人の記録が見える不具合**：`filter(owner=request.user)` を全ビューに徹底し、
   詳細・編集・削除は `get_object_or_404(..., owner=request.user)` に統一。

## 7. 提出物チェック

- [ ] アプリのファイル一式
- [ ] manaba のアンケート
- [ ] アプリ紹介動画（企画の背景 → デモ → 苦労した点）
- [ ] デプロイ成功のスクリーンショット（URL が見える状態）
