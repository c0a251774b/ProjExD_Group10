
import os
import sys
from random import randint, choice

import pygame as pg

from pgd import Event, Animation, Time, Game
from containers import IdxDict, CycleList, MultiDict

# 定数=================================================
WIDTH, HEIGHT = (1280, 720)
FPS = 60
# =====================================================

# おまじない============================================
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pg.init()
# =====================================================

# 初期化================================================
game = Game((WIDTH, HEIGHT), "ロシアンたこ焼き", FPS)
game.screen.fill("black")

event = Event()
# =====================================================

# 関数の定義============================================
fonts = {}

def draw_text(text, x, y, size=40, color=(40, 40, 40)):
    if size not in fonts:
        fonts[size] = pg.font.Font(None, size)

    img = fonts[size].render(str(text), True, color)
    rect = img.get_rect(center=(x, y))
    game.screen.blit(img, rect)

# =====================================================

# クラスの定義==========================================
class Takoyakiki:
    def __init__(self):
        self.group = pg.sprite.Group()

        # 激辛の位置をランダムに決定
        spicy_index = randint(0, 8)

        for i in range(9):
            x = 490 + (i % 3) * 150
            y = 190 + (i // 3) * 150

            tast = 1 if i == spicy_index else 0
            self.group.add(Takoyaki(x, y, tast))

    def update(self):
        self.group.update()

    def draw(self):
        self.group.draw(game.screen)


class Takoyaki(pg.sprite.Sprite):
    def __init__(self, x, y, tast):
        super().__init__()

        self.tast = tast
        self.eaten = False

        self.image = pg.Surface((90, 90), pg.SRCALPHA)

        pg.draw.circle(
            self.image,
            (225, 145, 65),
            (45, 45),
            40
        )

        pg.draw.circle(
            self.image,
            (170, 90, 35),
            (45, 45),
            40,
            3
        )

        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        pass


class Player:
    def __init__(self, name):
        self.name = name

# =====================================================

# クラスの初期化========================================
takoyakiki = Takoyakiki()

players = [
    Player("プレイヤー1"),
    Player("CPU")
]
# =====================================================

# グループの定義=======================================
turn = 0
game_over = False
winner = ""

cpu_wait = 1000
cpu_start_time = 0
# =====================================================

# イベントハンドラ======================================
def quit(event):
    game.running = False

@event.on(pg.QUIT)(quit)
# @event.on(pg.KEYDOWN, key=pg.K_ESCAPE)(quit)


@event.on(pg.MOUSEBUTTONDOWN)
def select_takoyaki(event):
    global turn, game_over, winner

    # プレイヤー1のターン以外はクリックできない
    if game_over or turn != 0:
        return

    # 左クリック以外は無視
    if event.button != 1:
        return

    mouse_pos = pg.mouse.get_pos()

    for takoyaki in takoyakiki.group:
        if takoyaki.rect.collidepoint(mouse_pos):

            takoyaki.eaten = True
            takoyaki.kill()

            if takoyaki.tast == 1:
                game_over = True
                winner = players[1].name
            else:
                turn = 1

            break

# ====================================================

# CPUの処理============================================
def cpu_select():
    global turn, game_over, winner

    if game_over or turn != 1:
        return

    if len(takoyakiki.group) == 0:
        return

    takoyaki = choice(takoyakiki.group.sprites())
    takoyaki.kill()

    if takoyaki.tast == 1:
        game_over = True
        winner = players[0].name
    else:
        turn = 0

# ====================================================

# main関数
def main():
    global cpu_start_time

    while game.running:
        game.update()

        for evt in pg.event.get():
            event.execute(evt)

        # ここにフレーム処理を記述==============================
        game.screen.fill((245, 220, 170))

        # CPUのターン処理
        if turn == 1 and not game_over:
            if pg.time.get_ticks() - cpu_start_time >= cpu_wait:
                cpu_select()
                cpu_start_time = pg.time.get_ticks()

        # たこ焼きの更新・描画
        takoyakiki.update()
        takoyakiki.draw()

        # タイトル
        draw_text(
            "Russian Takoyaki",
            640, 70, 60,
            (120, 50, 20)
        )

        # 残りのたこ焼き数
        draw_text(
            "Remaining: " + str(len(takoyakiki.group)),
            640, 130, 35
        )

        # ターン表示
        if not game_over:
            draw_text(
                players[turn].name + " のターン",
                640, 620, 45
            )

            if turn == 0:
                draw_text(
                    "たこ焼きをクリックしてください",
                    640, 675, 30
                )
            else:
                draw_text(
                    "CPUが選んでいます...",
                    640, 675, 30
                )

        # 勝敗表示
        else:
            draw_text(
                "GAME OVER!",
                640, 550, 65,
                (200, 40, 40)
            )

            draw_text(
                winner + " の勝ち！",
                640, 620, 45
            )

            draw_text(
                "ESCキーで終了",
                640, 675, 30
            )

        # ====================================================

        game.flip()


if __name__ == "__main__":
    main()
    pg.quit()
    sys.exit()
