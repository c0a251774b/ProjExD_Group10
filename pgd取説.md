# pgd 取扱説明書
### Python / Pygame ゲーム開発用ユーティリティ

- 対象リポジトリ: https://github.com/c0a251774b/pgd
- 対象ファイル: `containers.py`, `pgd.py`
- 想定読者: Python と Pygame の基本操作を理解しているゲーム開発者

---

## 1. この説明書について

この説明書は、`pgd` に含まれるクラスをゲーム制作で利用するための操作・実装ガイドです。単なる機能一覧ではなく、「何をしたいときに、どのクラスを使い、どの順番で呼び出すか」を中心に説明します。

`pgd` はゲームエンジンではありません。描画、衝突判定、物理演算、シーン管理などをすべて提供するものではなく、Pygameでゲームを作る際に繰り返し必要になる処理を補助するライブラリです。

### 1.1 クラス一覧

| ファイル | クラス | 主な用途 |
|---|---|---|
| `containers.py` | `IdxDict` | ID付きのゲームオブジェクト管理 |
| `containers.py` | `CycleList` | 要素の循環取得・繰り返し |
| `containers.py` | `MultiDict` | 1つのキーに複数の値を登録 |
| `pgd.py` | `EventHandler` | イベント登録情報を保持 |
| `pgd.py` | `Event` | Pygameイベントと処理関数を接続 |
| `pgd.py` | `Time` | ゲーム全体の時間情報を共有 |
| `pgd.py` | `Animation` | 時間に応じた画像フレーム切り替え |
| `pgd.py` | `Game` | 初期化・FPS制御・イベント処理・画面更新 |

### 1.2 最初に覚える基本ルール

1. `Game` を作成するとPygameが初期化され、画面が作られます。
2. 1フレームごとの処理は `with game(events) as g:` の中に書きます。
3. `Game` がフレーム開始時に `Time.dt` と `Time.total` を更新します。
4. `Animation.update()` は引数を取らず、`Time.dt` を参照します。
5. `with` ブロックの正常終了時に画面が更新されます。
6. ゲームを終了するときは `game.quit()` を呼びます。

---

## 2. 導入と準備

### 2.1 動作環境

リポジトリで確認されている環境は次のとおりです。

- Python 3.12.7
- Pygame 2.6.1

### 2.2 ライブラリの取得

```bash
git clone https://github.com/c0a251774b/pgd.git
cd pgd
```

仮想環境を作成します。

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

依存ライブラリをインストールします。

```bash
python -m pip install -r requirements.txt
```

### 2.3 プロジェクトへの配置

`pgd.py` は `containers.py` をimportします。そのため、2つのファイルを同じディレクトリに置く構成が簡単です。

```text
my_game/
├── main.py
├── pgd.py
├── containers.py
├── assets/
│   ├── player_0.png
│   ├── player_1.png
│   └── player_2.png
└── .venv/
```

インポート例:

```python
from containers import IdxDict, CycleList, MultiDict
from pgd import Event, EventHandler, Time, Animation, Game
```

---

# 第I部 データ構造（containers.py）

## 3. IdxDict ― ID付きデータ管理

### 3.1 どんなときに使うか

`IdxDict` は、登録したデータに自動で連番IDを割り当てるコンテナです。各要素を「名前などのキー」と「ID」のどちらからでも探せます。

ゲームでは、敵、弾、アイテム、エフェクトなど、プレイ中に生成・削除されるオブジェクトの管理に向いています。

通常の辞書との違い:

```python
# 通常の辞書
players = {"hero": {"hp": 100}}

# IdxDict
entities = IdxDict()
hero_id = entities.set("hero", {"hp": 100})
```

`IdxDict` では、`hero` というキーとは別に `hero_id` が発行されます。

### 3.2 作成と登録

```python
from containers import IdxDict

entities = IdxDict()

player_id = entities.set("player", {"hp": 100})
slime_id = entities.set("slime", {"hp": 30})

print(player_id)  # 0
print(slime_id)   # 1
```

`set(key, value)` の戻り値は、その要素のIDです。

- 未登録のキーなら、新しいIDを発行して登録します。
- 登録済みのキーなら、既存IDを維持して値を更新します。

```python
same_id = entities.set("player", {"hp": 80})
print(same_id == player_id)  # True
```

同じキーで `set()` し直しても、別の要素は増えません。

### 3.3 要素の取得

`get()` は必ず `(id, key, value)` の3要素を返します。検索方法は `by` で明示します。

```python
# IDで検索
item_id, key, player = entities.get(player_id, by="id")

# キーで検索
item_id, key, player = entities.get("player", by="key")
```

戻り値を値だけだと思って扱わないように注意してください。

```python
# よく使う取り出し方
_, _, player = entities.get(player_id, by="id")
print(player["hp"])
```

### 3.4 要素の更新

取得した `value` が辞書などの可変オブジェクトなら、その中身を直接変更できます。

```python
_, _, player = entities.get(player_id, by="id")
player["hp"] -= 10
```

ただし、管理上のキーやIDを変更したい場合は、`set()` / `delete()` の仕様に従って操作します。値の更新だけなら、同じキーで再度 `set()` してもIDは維持されます。

```python
entities.set("player", player)
```

### 3.5 要素の存在確認

```python
entities.has(player_id, by="id")      # IDが存在するか
entities.has("player", by="key")      # キーが存在するか
```

削除済みオブジェクトを参照する可能性があるときは、`get()` の前に `has()` を使えます。

### 3.6 要素の削除

```python
# IDで削除
removed_value = entities.delete(player_id, by="id")

# キーで削除
removed_value = entities.delete("slime", by="key")
```

戻り値は削除された値（`value`）です。削除した要素のIDとキーの対応も同時に消えます。

### 3.7 clear() と reset() の違い

```python
entities.clear()
```

- 登録中の要素をすべて削除します。
- IDカウンタはリセットしません。
- 次に登録される要素には、以前の続きのIDが割り当てられます。

```python
entities.reset()
```

- 登録中の要素をすべて削除します。
- IDカウンタを0に戻します。

ゲーム中にオブジェクトを全消去するだけなら `clear()`、IDも含めて初期状態に戻したい場合は `reset()` を使います。

### 3.8 件数とループ処理

```python
print(len(entities))

for entity_id, key, value in entities:
    print(entity_id, key, value)
```

イテレーションでは登録順に `(id, key, value)` が返ります。

### 3.9 APIリファレンス

| API | 引数 | 戻り値 | 内容 |
|---|---|---|---|
| `IdxDict()` | なし | `IdxDict` | 空のコンテナを作成 |
| `set(key, value)` | キー、値 | `int` | 追加または更新。IDを返す |
| `get(attr, by)` | 検索値、`"id"` / `"key"` | `(id, key, value)` | 要素を取得 |
| `delete(attr, by)` | 検索値、`"id"` / `"key"` | `value` | 要素を削除 |
| `has(attr, by)` | 検索値、`"id"` / `"key"` | `bool` | 存在確認 |
| `clear()` | なし | `None` | 全要素削除。IDカウンタ維持 |
| `reset()` | なし | `None` | 全要素削除。IDカウンタを0に戻す |
| `len(data)` | なし | `int` | 登録数 |
| `for item in data` | なし | `(id, key, value)` | 登録要素を順に取得 |

### 3.10 発生する例外・注意点

- 存在しないIDまたはキーを `get()` / `delete()` すると `KeyError` になります。
- `by` に `"id"` / `"key"` 以外を指定すると `ValueError` になります。
- `by="id"` のとき、検索値は整数である必要があります。異なる型では `TypeError` になります。
- キーは通常の辞書と同様、ハッシュ可能な値である必要があります。
- 削除されたIDは再利用されません（`reset()` を除く）。

---

## 4. CycleList ― 循環するリスト

### 4.1 どんなときに使うか

`CycleList` は、インデックスが末尾を超えると先頭へ戻るコンテナです。負のインデックスも循環します。

ゲームでの用途:

- アニメーションの画像フレーム
- 順番に切り替わるメニュー項目
- 繰り返し再生する演出・パターン
- 巡回する行動パターン

### 4.2 作成

```python
from containers import CycleList

directions = CycleList("up", "right", "down", "left")
```

引数は可変長です。要素を1つずつ渡します。

```python
frames = CycleList(image0, image1, image2)
```

リストを1つの引数として渡すのではなく、複数の引数として渡したい場合は `CycleList(*images)` のように展開します。

### 4.3 インデックスで取得する

```python
print(directions[0])   # up
print(directions[1])   # right
print(directions[4])   # up
print(directions[5])   # right

print(directions[-1])  # left
print(directions[-2])  # down
```

内部的には要素数を使って剰余計算を行うため、インデックスが範囲外でも循環して取得できます。

### 4.4 イテレーション

`iter(cycle)` は、要素を先頭から順番に無限に繰り返すイテレータです。

```python
for direction in directions:
    print(direction)
```

このループは自動では終了しません。通常は `break` などの終了条件と組み合わせます。

```python
for index, direction in enumerate(directions):
    print(direction)
    if index == 7:
        break
```

### 4.5 回数を指定して繰り返す

`cycle(times)` は、指定回数だけ全要素を順番に返すイテレータです。

```python
for value in CycleList("A", "B", "C").cycle(2):
    print(value)
```

出力:

```text
A
B
C
A
B
C
```

| `times` | 動作 |
|---:|---|
| `0` | 0回 |
| `1` | 全要素を1周 |
| `2` | 全要素を2周 |
| `-1` | 無限に繰り返す |

引数を省略すると `-1` となり、無限に繰り返します。

### 4.6 APIリファレンス

| API | 内容 |
|---|---|
| `CycleList(*items)` | 要素を指定して作成 |
| `len(cycle)` | 要素数を返す |
| `cycle[index]` | 循環インデックスで要素を返す |
| `iter(cycle)` | 無限イテレータを返す |
| `cycle.cycle(times=-1)` | 指定回数のイテレータを返す |

### 4.7 発生する例外・注意点

- 引数なしで作成すると `ValueError` になります。
- インデックスは整数のみです。スライスは使えず、`TypeError` になります。
- `cycle(times)` の `times` は整数で、`-1` 以上を指定します。不正な値は `ValueError` になります。
- 作成後に要素を変更するためのAPIはありません。
- `CycleList` 自体は時間管理をしません。時間に応じてフレームを進める場合は `Animation` と組み合わせます。

---

## 5. MultiDict ― 1つのキーに複数の値を登録

### 5.1 どんなときに使うか

`MultiDict` は、1つのキーに複数の値を関連付ける辞書です。

ゲームでの用途:

- `"enemies"` というグループに複数の敵IDを登録
- `"effects"` に複数のエフェクトを登録
- 1種類のイベントに複数のハンドラを登録
- タグやカテゴリごとにオブジェクトを分類

同じキーに複数の値は登録できますが、同じキーに同じ値を重複登録することはできません。

### 5.2 登録と取得

```python
from containers import MultiDict

groups = MultiDict()

groups["enemies"] = "slime_1"
groups["enemies"] = "goblin_1"
groups["effects"] = "explosion_1"

print(groups["enemies"])
# ['slime_1', 'goblin_1']
```

値を追加するときは、通常の辞書と同じ代入構文を使います。ただし、代入は既存値の置き換えではなく、値の追加です。

### 5.3 get() で安全に取得する

```python
enemy_ids = groups.get("enemies", [])
unknown_ids = groups.get("bosses", [])

print(enemy_ids)
print(unknown_ids)  # []
```

キーが存在しない場合は第2引数の `default` が返ります。省略時は `None` です。

取得したリストは内部リストの浅いコピーです。取得したリストに `append()` しても、`MultiDict` 内の登録内容は変わりません。登録する場合は `groups[key] = value` を使います。

### 5.4 存在確認

```python
groups.has("enemies")                 # キーがあるか
groups.has("enemies", "slime_1")      # キーと値の組があるか

"enemies" in groups                  # キーがあるか
```

### 5.5 値を1つ削除する

```python
removed = groups.remove("enemies", "slime_1")
```

指定した値が削除されます。最後の値を削除すると、そのキー自体も自動的に削除されます。

### 5.6 キーごと削除する

```python
enemy_ids = groups.pop("enemies")
```

キーと、そのキーに登録されていた値のリストをまとめて削除します。存在しないキーを指定すると `KeyError` になります。

`del` でもキーごと削除できます。

```python
del groups["effects"]
```

### 5.7 すべて削除する

```python
groups.clear()
```

全キー・全値を削除します。

### 5.8 ループと件数

```python
print(len(groups))  # 登録されているキーの数

for key in groups:
    print(key, groups.get(key))
```

`len()` は値の総数ではなく、キーの数を返します。イテレーションではキーが順番に返ります。

### 5.9 APIリファレンス

| API | 内容 |
|---|---|
| `MultiDict()` | 空のコンテナを作成 |
| `data[key] = value` | キーに値を追加 |
| `data[key]` | キーに対応する値リストのコピーを取得 |
| `get(key, default=None)` | 値リストを取得。なければdefault |
| `has(key)` | キーの存在確認 |
| `has(key, value)` | キーと値の組の存在確認 |
| `remove(key, value)` | 指定値を削除 |
| `pop(key)` | キーと値リストを削除して返す |
| `del data[key]` | キーごと削除 |
| `clear()` | 全データを削除 |
| `len(data)` | キー数 |
| `key in data` | キーの存在確認 |
| `for key in data` | キーを順番に取得 |

### 5.10 発生する例外・注意点

- 同じキーに同じ値を追加すると `ValueError` になります。
- 存在しないキーを `data[key]` / `pop(key)` / `del data[key]` で参照すると `KeyError` になります。
- 存在しない値を `remove(key, value)` で削除すると `ValueError` になります。
- 存在しないキーに対して `remove()` を呼ぶと `KeyError` になります。
- `data[key]`、`get()`、`items()` が返す値リストは浅いコピーです。リスト構造の変更は内部データに反映されません。

---

# 第II部 Pygame補助機能（pgd.py）

## 6. EventHandler ― イベント登録情報

### 6.1 役割

`EventHandler` は、`Event` が内部で使うデータクラスです。登録対象の関数と、その関数を実行するための条件を保持します。

| 属性 | 内容 |
|---|---|
| `func` | イベント発生時に呼び出す関数 |
| `condition` | イベント属性に対する条件を格納した辞書 |

`EventHandler` は `Event.on()` によって内部生成されるため、一般的なゲーム制作では直接生成する必要はありません。

### 6.2 同一ハンドラの判定

関数が同じオブジェクトであり、かつ条件辞書が等しい場合、同じハンドラとして扱われます。関数名が同じだけでは同一とは限りません。

---

## 7. Event ― 入力・イベント処理

### 7.1 役割

`Event` は、Pygameのイベント種類と処理関数を関連付けます。イベント属性による条件も指定できます。

例えば、`KEYDOWN` はキーボードのいずれかのキーが押されたときに発生します。`key=pg.K_SPACE` を条件に加えると、スペースキーの場合だけ関数を呼び出せます。

### 7.2 インスタンスを作る

```python
import pygame as pg
from pgd import Event

events = Event()
```

### 7.3 on() で関数を登録する

```python
@events.on(pg.QUIT)
def on_quit(event):
    print("終了イベント")
```

`on()` はデコレータを返します。登録する関数は、引数としてイベントオブジェクトを1つ受け取れるように定義します。

```python
@events.on(pg.KEYDOWN, key=pg.K_SPACE)
def on_jump(event):
    print("ジャンプ")
```

### 7.4 条件を複数指定する

```python
@events.on(
    pg.MOUSEBUTTONDOWN,
    button=1,
    pos=(100, 100),
)
def on_specific_click(event):
    print("指定条件に一致")
```

指定した条件はすべて一致する必要があります。イベントに属性が存在しない場合も一致しません。

### 7.5 execute() でイベントを処理する

`Event` はイベントキューを自分で取得しません。Pygameから取得したイベントを `execute()` に渡します。

```python
for pg_event in pg.event.get():
    events.execute(pg_event)
```

`Game` に `Event` を渡して使う場合は、`Game` がこの処理を代行するため、自分で `pg.event.get()` を呼ぶ必要はありません。

### 7.6 off() で登録を解除する

```python
def on_jump(event):
    print("ジャンプ")

events.on(pg.KEYDOWN, key=pg.K_SPACE)(on_jump)

removed = events.off(
    pg.KEYDOWN,
    on_jump,
    key=pg.K_SPACE,
)
```

解除時には、登録時と同じイベント種類、関数、条件を指定します。

- 削除成功時: 削除された `EventHandler` が返ります。
- 対象が存在しない場合: `None` が返ります。

同じイベント種類・関数・条件の組み合わせは重複登録できません。重複登録すると `ValueError` になります。

### 7.7 Eventだけで使う場合の最小例

```python
import pygame as pg
from pgd import Event

pg.init()
screen = pg.display.set_mode((640, 480))
clock = pg.time.Clock()

events = Event()
running = True

@events.on(pg.QUIT)
def quit_game(event):
    global running
    running = False

@events.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")

while running:
    for event in pg.event.get():
        events.execute(event)

    screen.fill((30, 30, 30))
    pg.display.flip()
    clock.tick(60)

pg.quit()
```

### 7.8 APIリファレンス

| API | 内容 |
|---|---|
| `Event()` | イベント管理オブジェクトを作成 |
| `on(event_type, **condition)` | 条件付きイベントハンドラを登録するデコレータ |
| `off(event_type, func, **condition)` | 登録済みハンドラを解除 |
| `execute(event)` | 発生したイベントに対応する関数を実行 |

---

## 8. Time ― ゲーム時間の共有

### 8.1 役割

`Time` は、ゲーム全体で共有する時間情報を保持します。

| 属性 | 意味 | 単位 |
|---|---|---|
| `Time.dt` | 直前のフレームから今回のフレームまでの経過時間 | 秒 |
| `Time.total` | ゲーム開始後の累積経過時間 | 秒 |

`Time` の値はクラス変数です。ゲームオブジェクトごとに別の時間を持つのではなく、ゲーム全体で同じ値を参照します。

### 8.2 dtを使う理由

フレームレートは常に一定とは限りません。毎フレーム同じ距離を移動させると、FPSによって移動速度が変わります。

速度を「1秒あたりの移動量」として定義し、`Time.dt` を掛けます。

```python
from pgd import Time

speed = 200  # pixels / second
player_x = 100.0

player_x += speed * Time.dt
```

例えば、`Time.dt` が `0.016` 秒なら、1フレームの移動量は約3.2ピクセルです。

### 8.3 totalで経過時間を扱う

```python
if Time.total >= 60:
    print("ゲーム開始から60秒経過")
```

制限時間、経過時間表示、一定時間後のイベントなどに使えます。

### 8.4 更新方法

時間情報は `Game.update()` が毎フレーム更新します。`Time._update()` は内部用メソッドなので、通常は直接呼び出しません。

---

## 9. Animation ― スプライトアニメーション

### 9.1 役割

`Animation` は、複数の画像を一定のFPSで切り替えるクラスです。画像の順番と循環には `CycleList` を使用し、時間の計測には `Time.dt` を使用します。

したがって、通常は `Game` と組み合わせます。

### 9.2 画像を読み込む

Pygameの画面を作成した後に画像を読み込むと、`convert_alpha()` で透過情報を保ったSurfaceに変換できます。

```python
import pygame as pg
from containers import CycleList
from pgd import Animation

frames = CycleList(
    pg.image.load("assets/player_0.png").convert_alpha(),
    pg.image.load("assets/player_1.png").convert_alpha(),
    pg.image.load("assets/player_2.png").convert_alpha(),
)
```

画像がリストに入っている場合は、`CycleList(*images)` として展開できます。

### 9.3 Animationを作る

```python
walk = Animation(frames, fps=8)
```

コンストラクタ:

```python
Animation(frames, fps)
```

| 引数 | 内容 |
|---|---|
| `frames` | 画像を格納した `CycleList` |
| `fps` | アニメーションの切り替え速度 |

`fps=8` の場合、1フレームあたりの表示時間は `1 / 8` 秒、つまり0.125秒です。`fps` は0より大きい値にしてください。

### 9.4 毎フレーム更新する

```python
walk.update()
```

`update()` は引数を取りません。内部で `Time.dt` を加算し、切り替え時間に達したらフレームを進めます。

1フレームの処理時間が大きく、複数フレーム分の時間が経過していた場合も、必要な回数だけフレームを進めます。余った時間は次回に引き継がれます。

### 9.5 現在の画像を取得する

```python
image = walk.get_img()
screen.blit(image, (100, 100))
```

最後の画像の次は先頭の画像に戻ります。これは `CycleList` の循環インデックスによる動作です。

### 9.6 アニメーションを複数使う

```python
idle = Animation(idle_frames, fps=3)
walk = Animation(walk_frames, fps=8)
attack = Animation(attack_frames, fps=12)
```

プレイヤーの状態に応じて、更新するアニメーションと描画するアニメーションを切り替えます。

```python
if moving:
    current_animation = walk
else:
    current_animation = idle

current_animation.update()
screen.blit(current_animation.get_img(), player_pos)
```

各アニメーションはそれぞれ独立した `frame_idx` と経過時間を持ちます。

### 9.7 注意点

- `Animation.update(dt)` ではありません。正しくは `Animation.update()` です。
- `Time.dt` が更新されてから `update()` を呼びます。`Game` の `with` ブロック内で呼び出してください。
- `frames` には `CycleList` を渡します。
- `fps` は0より大きい値にしてください。0以下では `ValueError` になります。
- `Animation` は画像を読み込む機能を持ちません。画像のロードはPygame側で行います。

---

## 10. Game ― ゲームループの管理

### 10.1 役割

`Game` は、Pygameでゲームを動かすための基本処理をまとめます。

- `pygame.init()` による初期化
- ウィンドウの作成とタイトル設定
- FPS制御
- `Time` の更新
- `Event` を渡した場合のイベント取得・実行
- 画面の更新
- Pygameの終了

### 10.2 Gameを作成する

```python
from pgd import Game

game = Game(
    (640, 480),
    "My Game",
    60,
)
```

コンストラクタ:

```python
Game(size, caption, fps)
```

| 引数 | 内容 |
|---|---|
| `size` | 画面サイズ `(幅, 高さ)` |
| `caption` | ウィンドウタイトル |
| `fps` | 最大FPS |

生成時にPygameが初期化され、ディスプレイが作られます。

### 10.3 Eventを登録する

```python
import pygame as pg
from pgd import Game, Event

game = Game((640, 480), "My Game", 60)
events = Event()

@events.on(pg.QUIT)
def quit_game(event):
    game.running = False
```

`game.running` はゲームループを継続するかどうかを表すフラグです。終了イベントを受けたら `False` にします。

### 10.4 with構文でフレームを実行する

```python
while game.running:
    with game(events) as g:
        g.screen.fill((0, 0, 0))
        # 更新処理・描画処理
```

`with game(events) as g:` は、内部で次の順番に処理します。

**ブロックに入るとき**

1. `Game.update()` を呼び出す。
2. `clock.tick(fps)` でFPSを制御する。
3. 経過時間を秒に変換し、`Time.dt` と `Time.total` を更新する。
4. `events` が指定されていれば、`pygame.event.get()` でイベントを取得する。
5. 取得したイベントを `events.execute()` に渡す。

**ブロック内**

- ゲーム状態の更新
- プレイヤー・敵などの移動
- アニメーション更新
- 画面のクリアと描画

**ブロックを正常に抜けるとき**

- `pygame.display.flip()` を呼び出して画面を更新する。

例外が発生してブロックを抜けた場合は、`flip()` は実行されません。

### 10.5 Gameの属性

| 属性 | 内容 |
|---|---|
| `screen` | 描画先の `pygame.Surface` |
| `clock` | FPS・経過時間の計測に使う `pygame.time.Clock` |
| `fps` | 最大FPS |
| `events` | 現在設定されている `Event`。未設定なら `None` |
| `running` | ゲームループの継続フラグ |

### 10.6 Gameのメソッド

| メソッド | 内容 |
|---|---|
| `game(events=None)` | 次のコンテキストで使用するイベントハンドラを設定し、自身を返す |
| `update()` | FPSを制御し、`Time` を更新 |
| `flip()` | `pygame.display.flip()` で画面を更新 |
| `quit()` | `pygame.quit()` を実行 |

`game(events)` は `Game` の `__call__()` です。`with` と組み合わせて使います。

### 10.7 Eventを渡さずに使う

```python
while game.running:
    with game() as g:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                game.running = False

        g.screen.fill((30, 30, 30))
```

この使い方では `Game` はイベントキューを取得しません。自分で `pygame.event.get()` を呼び出します。

**重要:** `with game(events)` を使う場合、`Game` がイベントキューを取得します。同じフレームでさらに `pygame.event.get()` を呼ばないでください。イベントを取得した時点でキューから取り除かれるため、二重に処理することはできません。

### 10.8 終了処理

```python
game.quit()
```

`with` ブロックを抜けただけではPygameは終了しません。ゲームループ終了後に `game.quit()` を呼び出してください。

---

# 第III部 実践：クラスを組み合わせてゲームを作る

## 11. 最小構成のゲームを作る

ここでは、`Game`、`Event`、`Time`、`Animation`、`IdxDict` を組み合わせ、プレイヤーを画面に表示して矢印キーで移動させる基本構成を作ります。

### 11.1 ファイル構成

```text
my_game/
├── main.py
├── pgd.py
├── containers.py
└── assets/
    ├── player_0.png
    ├── player_1.png
    └── player_2.png
```

### 11.2 完成コード

```python
import pygame as pg

from containers import IdxDict, CycleList
from pgd import Game, Event, Time, Animation


# ----------------------------------------
# 初期化
# ----------------------------------------

game = Game((640, 480), "pgd sample", 60)
events = Event()

# ゲームオブジェクトを管理する
entities = IdxDict()

# プレイヤーを登録
player_id = entities.set("player", {
    "x": 280.0,
    "y": 200.0,
    "speed": 220.0,
})


# ----------------------------------------
# アニメーションの準備
# ----------------------------------------

walk_frames = CycleList(
    pg.image.load("assets/player_0.png").convert_alpha(),
    pg.image.load("assets/player_1.png").convert_alpha(),
    pg.image.load("assets/player_2.png").convert_alpha(),
)

walk_animation = Animation(walk_frames, fps=8)


# ----------------------------------------
# イベント登録
# ----------------------------------------

@events.on(pg.QUIT)
def quit_game(event):
    game.running = False


@events.on(pg.KEYDOWN, key=pg.K_ESCAPE)
def press_escape(event):
    game.running = False


# ----------------------------------------
# ゲームループ
# ----------------------------------------

while game.running:
    with game(events) as g:

        # プレイヤーのデータを取得
        _, _, player = entities.get(player_id, by="id")

        # キー入力
        keys = pg.key.get_pressed()

        # 移動量 = 速度 × 経過時間
        if keys[pg.K_LEFT]:
            player["x"] -= player["speed"] * Time.dt

        if keys[pg.K_RIGHT]:
            player["x"] += player["speed"] * Time.dt

        if keys[pg.K_UP]:
            player["y"] -= player["speed"] * Time.dt

        if keys[pg.K_DOWN]:
            player["y"] += player["speed"] * Time.dt

        # アニメーション更新
        walk_animation.update()

        # 描画
        g.screen.fill((35, 35, 45))

        g.screen.blit(
            walk_animation.get_img(),
            (int(player["x"]), int(player["y"])),
        )


# ----------------------------------------
# 終了
# ----------------------------------------

game.quit()
```

### 11.3 処理の流れ

| 順番 | 処理 | 使用クラス |
|---:|---|---|
| 1 | ウィンドウとゲーム環境を作る | `Game` |
| 2 | 入力イベントを登録する | `Event` |
| 3 | プレイヤーを登録する | `IdxDict` |
| 4 | 画像フレームを循環リストにする | `CycleList` |
| 5 | アニメーションを作成する | `Animation` |
| 6 | フレーム開始時に時間・イベントを更新する | `Game`, `Time`, `Event` |
| 7 | `Time.dt` を使って移動する | `Time` |
| 8 | アニメーションを更新して描画する | `Animation` |
| 9 | 画面を反映する | `Game` |
| 10 | Pygameを終了する | `Game` |

---

## 12. ゲームの種類ごとの使い分け

### 12.1 シューティングゲーム

| やりたいこと | 使用するクラス |
|---|---|
| プレイヤー・敵・弾を登録 | `IdxDict` |
| 敵をグループ単位で管理 | `MultiDict` |
| 弾の生成・削除 | `IdxDict` |
| 爆発画像の切り替え | `CycleList`, `Animation` |
| キー入力・終了イベント | `Event` |
| 弾速・敵速の時間依存処理 | `Time` |
| ゲームループ | `Game` |

### 12.2 アクションゲーム

| やりたいこと | 使用するクラス |
|---|---|
| プレイヤーの状態管理 | `IdxDict` |
| 敵の管理 | `IdxDict` |
| 待機・歩行・攻撃アニメーション | `CycleList`, `Animation` |
| キー入力 | `Event` |
| 移動・ジャンプの時間計算 | `Time` |
| ゲームループ | `Game` |

### 12.3 メニュー画面

| やりたいこと | 使用するクラス |
|---|---|
| 選択項目の巡回 | `CycleList` |
| 決定・キャンセル入力 | `Event` |
| メニュー項目の分類 | `MultiDict` |
| 点滅・装飾アニメーション | `Animation` |

---

# 第IV部 トラブルシューティング

## 13. よくある問題

### Q1. `ModuleNotFoundError: No module named 'containers'`

`pgd.py` が `containers.py` をimportできていません。

**確認すること**

- `pgd.py` と `containers.py` が同じディレクトリにあるか。
- 実行時の作業ディレクトリやPythonのモジュール検索パスが正しいか。

### Q2. `Animation.update()` に引数を渡したらエラーになる

`Animation.update()` は引数を受け取りません。

```python
# 正しい
animation.update()

# 誤り
animation.update(dt)
```

時間は `Time.dt` から取得します。`Game` のフレーム処理内で更新してください。

### Q3. アニメーションが進まない

`Time.dt` が更新されているか確認してください。

- `Game` の `with` ブロック内で `animation.update()` を呼んでいるか。
- `Game.update()` より前にアニメーションを更新していないか。
- `fps` が正の値か。

### Q4. `IdxDict.get()` の値を直接受け取れない

`get()` は値だけではなく、`(id, key, value)` を返します。

```python
_, _, player = entities.get(player_id, by="id")
```

### Q5. `CycleList` のループが止まらない

`for item in cycle:` は無限ループです。一定回数で止めたい場合は `cycle.cycle(times)` を使います。

### Q6. `MultiDict` に同じ値を追加できない

同一キーに同じ値を重複登録することはできません。登録前に `has(key, value)` で確認するか、重複しない識別子を使ってください。

### Q7. 終了イベントを登録したのにウィンドウが閉じない

`Event` の関数内で `game.running = False` にしているか確認してください。また、`with game(events)` の形でイベントハンドラを渡しているか確認します。

### Q8. ゲーム終了後もPygameが残っている

ループの終了後に `game.quit()` を呼び出してください。`Game` はコンテキストマネージャを抜けただけではPygameを終了しません。

---

## 14. API早見表

### containers.py

| クラス | API |
|---|---|
| `IdxDict` | `set`, `get`, `delete`, `has`, `clear`, `reset`, `len`, iteration |
| `CycleList` | `len`, `[]`, `iter`, `cycle` |
| `MultiDict` | `[]`, `get`, `has`, `remove`, `pop`, `clear`, `len`, `in`, iteration |

### pgd.py

| クラス | API |
|---|---|
| `EventHandler` | `func`, `condition` |
| `Event` | `on`, `off`, `execute` |
| `Time` | `dt`, `total` |
| `Animation` | `Animation(frames, fps)`, `update()`, `get_img()` |
| `Game` | `Game(size, caption, fps)`, `game(events)`, `update()`, `flip()`, `quit()` |

---

## 15. 設計上の注意

- `Time.dt` / `Time.total` はクラス変数で、全オブジェクトから共有されます。複数の独立したゲームループを同時に動かす用途には向きません。
- `Game` はイベントを渡された場合だけイベントキューを取得します。`with game(events)` と独自の `pygame.event.get()` を同じフレームで併用しないでください。
- `Animation` は `Time.dt` に依存します。`Game` の時間更新後に呼び出してください。
- `CycleList` のイテレータは無限です。終了条件を設けてください。
- `IdxDict` の `clear()` はIDカウンタを維持し、`reset()` はIDカウンタを0に戻します。
- `MultiDict` の値リスト取得は浅いコピーです。リストに対する変更を登録内容へ反映させたい場合は、`MultiDict` の操作メソッドを使ってください。
- `Event` の登録・解除は、イベント種類・関数・条件の組み合わせで管理されます。解除時には登録時と同じ条件を指定してください。

---

## 16. 参照ソース

この説明書は、以下のリポジトリ内の実装を基準にしています。

- `containers.py`: https://github.com/c0a251774b/pgd/blob/main/containers.py
- `pgd.py`: https://github.com/c0a251774b/pgd/blob/main/pgd.py
- リポジトリ: https://github.com/c0a251774b/pgd

実装が更新された場合は、ソースコードのシグネチャと本説明書の記述を照合してください。
