
import os
import sys
from random import randint, choice

import pygame as pg

from pgd.pgd import Event, Time, Game, Scene, SceneManager


# おまじない=======================================
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pg.init()
# =================================================


# 定数=============================================
WIDTH, HEIGHT = (1280, 720)
FPS = 60
TITLE = "ロシアンたこ焼き"

CPU_WAIT = 2.0
# =================================================


# pgdの初期化=======================================
game = Game((WIDTH, HEIGHT), TITLE, FPS)
game.screen.fill("black")
game.running = True

glbEvt = Event()


@glbEvt.on(pg.QUIT)
def quit_game(evt):
    game.running = False

# =================================================


# 関数=============================================

def draw_text(text, x, y, size=40, color=(40, 40, 40)):
    font = pg.font.SysFont("meiryo", size)
    img = font.render(str(text), True, color)
    rect = img.get_rect(center=(x, y))
    game.screen.blit(img, rect)

# =================================================


# ゲームオブジェクト=================================

class Player:
    def __init__(self, name):
        self.name = name


class Takoyaki(pg.sprite.Sprite):

    def __init__(self, x, y, tast):
        super().__init__()

        self.tast = tast
        self.eaten = False

        self.image = pg.Surface((60, 60), pg.SRCALPHA)

        # たこ焼き本体
        pg.draw.circle(
            self.image,
            (225, 145, 65),
            (30, 30),
            27
        )

        # たこ焼きの輪郭
        pg.draw.circle(
            self.image,
            (170, 90, 35),
            (30, 30),
            27,
            3
        )

        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        pass


class Takoyakiki:

    def __init__(self):

        self.group = pg.sprite.Group()

        # 激辛の位置をランダムに決定
        spicy_index = randint(0, 8)

        for i in range(9):

            x = 520 + (i % 3) * 120
            y = 250 + (i // 3) * 110

            tast = 1 if i == spicy_index else 0

            self.group.add(
                Takoyaki(x, y, tast)
            )

    def update(self):
        self.group.update()

    def draw(self):
        self.group.draw(game.screen)

# =================================================


# ゲーム状態=========================================

takoyakiki = None

players = [
    Player("プレイヤー1"),
    Player("CPU")
]

turn = 0
game_over = False
winner = ""

cpu_start_time = 0.0


def reset_game():
    global takoyakiki
    global turn, game_over, winner, cpu_start_time

    # たこ焼きを再配置
    takoyakiki = Takoyakiki()

    # ゲーム状態を初期化
    turn = 0
    game_over = False
    winner = ""
    cpu_start_time = 0.0


def select_takoyaki(takoyaki):
    global turn, game_over, winner, cpu_start_time

    if game_over:
        return

    takoyaki.eaten = True
    takoyaki.kill()

    # 激辛を引いた場合
    if takoyaki.tast == 1:

        game_over = True

        # 引いた人の相手が勝利
        winner = players[1 - turn].name

    else:

        # ターン交代
        turn = 1 - turn

        # CPUのターン開始時刻を記録
        if turn == 1:
            cpu_start_time = Time.total


def cpu_select():
    global turn, game_over

    if game_over or turn != 1:
        return

    if len(takoyakiki.group) == 0:
        return

    # 残っているたこ焼きからランダムに選択
    takoyaki = choice(
        takoyakiki.group.sprites()
    )

    select_takoyaki(takoyaki)

# =================================================


# シーン管理=========================================

class TitleScene(Scene):

    def __init__(self):
        super().__init__()
        self.set_event()

    def set_event(self):

        @self.event.on(pg.KEYDOWN, key=pg.K_RETURN)
        def start(evt):

            # ゲーム画面へ移動
            game.scenes.change("game")

    def update(self):
        pass

    def draw(self):

        game.screen.fill((245, 220, 170))

        draw_text(
            "RUSSIAN TAKOYAKI",
            640, 250, 80,
            (120, 50, 20)
        )

        draw_text(
            "Enterキーでゲームスタート",
            640, 400, 40
        )


class GameScene(Scene):

    def __init__(self):
        super().__init__()
        self.set_event()

    def set_event(self):

        # たこ焼きをクリックしたとき
        @self.event.on(pg.MOUSEBUTTONDOWN, button=1)
        def select(evt):

            # ゲーム終了後、またはCPUのターンは無視
            if game_over or turn != 0:
                return

            mouse_pos = evt.pos

            for takoyaki in takoyakiki.group:

                if takoyaki.rect.collidepoint(mouse_pos):

                    select_takoyaki(takoyaki)
                    break

        # Rキーでリスタート
        @self.event.on(pg.KEYDOWN, key=pg.K_r)
        def restart(evt):

            if game_over:
                reset_game()

    def update(self):

        takoyakiki.update()

        # CPUのターン
        if turn == 1 and not game_over:

            # 2秒経過したらCPUが選択
            if Time.total - cpu_start_time >= CPU_WAIT:
                cpu_select()

    def draw(self):

        # 盤面
        self.draw_board()

        # たこ焼き
        takoyakiki.draw()

        # ターン表示
        if not game_over:

            draw_text(
                players[turn].name + " のターン",
                640, 560
            )

            if turn == 1:
                draw_text(
                    "CPUが考えています...",
                    640, 600, 25
                )

        # ゲーム終了
        else:

            draw_text(
                "GAME OVER!",
                640, 530, 60,
                (200, 40, 40)
            )

            draw_text(
                winner + " の勝ち！",
                640, 590
            )

            draw_text(
                "Rキーでリスタート",
                640, 640, 25
            )

    def draw_board(self):

        # 背景
        game.screen.fill((245, 220, 170))

        # 外枠
        pg.draw.rect(
            game.screen,
            (120, 75, 35),
            (60, 35, 1160, 650),
            4,
            border_radius=15
        )

        # CPU側のライフ表示
        draw_text(
            "CPU",
            640, 48, 25,
            (100, 60, 30)
        )

        for i in range(3):

            pg.draw.circle(
                game.screen,
                (190, 65, 65),
                (560 + i * 80, 95),
                18
            )

        # プレイヤー側のライフ表示
        draw_text(
            "PLAYER 1",
            640, 665, 25,
            (100, 60, 30)
        )

        for i in range(3):

            pg.draw.circle(
                game.screen,
                (190, 65, 65),
                (560 + i * 80, 625),
                18
            )

        # CPU側のアイテムスロット
        draw_text(
            "CPU ITEMS",
            180, 155, 22
        )

        for i in range(4):

            pg.draw.rect(
                game.screen,
                (210, 180, 140),
                (130, 190 + i * 80, 100, 65),
                border_radius=8
            )

            pg.draw.rect(
                game.screen,
                (120, 75, 35),
                (130, 190 + i * 80, 100, 65),
                2,
                border_radius=8
            )

        # プレイヤー側のアイテムスロット
        draw_text(
            "PLAYER ITEMS",
            1100, 155, 22
        )

        for i in range(4):

            pg.draw.rect(
                game.screen,
                (210, 180, 140),
                (1050, 190 + i * 80, 100, 65),
                border_radius=8
            )

            pg.draw.rect(
                game.screen,
                (120, 75, 35),
                (1050, 190 + i * 80, 100, 65),
                2,
                border_radius=8
            )

# =================================================


# シーンの初期化=====================================

reset_game()

game.setting({
    "events": glbEvt,

    "scenes": SceneManager(
        {
            "title": TitleScene(),
            "game": GameScene()
        },
        "title"
    )
})

# =================================================


# main関数==========================================

def main():

    while game.running:

        game.update()

        for evt in pg.event.get():

            game.events.execute(evt)
            game.scenes.handle_event(evt)

        game.screen.fill((245, 220, 170))

        game.scenes.update()
        game.scenes.draw()

        game.flip()

# =================================================


if __name__ == "__main__":

    main()

    pg.quit()
    sys.exit()
