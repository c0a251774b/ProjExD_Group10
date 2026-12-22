import os 
import sys
from random import randint, choice

import pygame as pg

from pgd import Event,  Animation, Time, Game
from containers import IdxDict, CycleList, MultiDict

# おまじない============================================
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pg.init()
# =====================================================

# 定数=================================================
WIDTH, HEIGHT = (1280, 720)
FPS = 60

CPU_WAIT = 2.0 
# =====================================================

# 初期化================================================
game = Game((WIDTH, HEIGHT), "ロシアンたこ焼き", FPS)
game.screen.fill("black")

event = Event()
# =====================================================

# 全体のイベントハンドラ=================================
@event.on(pg.QUIT)
def quit(evt):
    game.running = False
# ====================================================

# 関数の定義============================================
def draw_text(text, x, y, size=40, color=(40, 40, 40)):
    font = pg.font.Font("C:/Windows/Fonts/meiryo.ttc", size)
    img = font.render(str(text), True, color)
    rect = img.get_rect(center=(x, y))
    game.screen.blit(img, rect)

def cpu_select():
    global turn, game_over, winner, cpu_start_time

    if game_over or turn != 1:
        return

    if len(takoyakiki.group) == 0:
        return

    takoyaki = choice(takoyakiki.group.sprites())

    takoyaki.kill()

    if takoyaki.tast == 1:
        game_over = True
        winner = players[1 - turn].name
    else:
        turn = 1 - turn

    if turn == 1:
        cpu_start_time = Time.total

def reset_game():
    global takoyakiki, turn, game_over, winner, cpu_start_time

    # たこ焼きを新しく配置する
    takoyakiki = Takoyakiki()

    # ゲーム状態を初期化
    turn = 0
    game_over = False
    winner = ""
    cpu_start_time = 0.0
# =====================================================

# scene================================================
class Scene:
    def update(self):
        pass

    def draw(self):
        pass

    def handle_event(self, evt):
        pass

class TitleScene(Scene):
    def __init__(self):
            self.event = Event()

            @self.event.on(pg.KEYDOWN, key=pg.K_RETURN)
            def start(evt):
                state.change_scene("game")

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
        self.event = Event()

        self.eventhandle()

    def update(self):
        takoyakiki.update()

        # CPUのターンなら待ち時間を確認
        if turn == 1 and not game_over:

            if Time.total - cpu_start_time >= CPU_WAIT:
                cpu_select()

    def draw(self):
        # 盤面を描画
        self.draw_board()

        # たこ焼きを描画
        takoyakiki.draw()

        # ターン表示
        if not game_over:
            draw_text(
                players[turn].name + " のターン",
                640, 560
            )

        # ゲームオーバー表示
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

    def draw_board(self):
    # 盤面の背景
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
        draw_text("CPU", 640, 48, 25, (100, 60, 30))

        for i in range(3):
            pg.draw.circle(
                game.screen,
                (190, 65, 65),
                (560 + i * 80, 95),
                18
            )

        # プレイヤー側のライフ表示
        draw_text("PLAYER 1", 640, 665, 25, (100, 60, 30))

        for i in range(3):
            pg.draw.circle(
                game.screen,
                (190, 65, 65),
                (560 + i * 80, 625),
                18
            )

        # CPU側のアイテムスロット
        draw_text("CPU ITEMS", 180, 155, 22)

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
        draw_text("PLAYER ITEMS", 1100, 155, 22)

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


    def eventhandle(self):
        @self.event.on(pg.MOUSEBUTTONDOWN, button=1)
        def select_takoyaki(evt):
            global turn, game_over, winner, cpu_start_time

            if game_over:
                return

            mouse_pos = pg.mouse.get_pos()

            for takoyaki in takoyakiki.group:
                if takoyaki.rect.collidepoint(mouse_pos):

                    takoyaki.eaten = True
                    takoyaki.kill()

                    if takoyaki.tast == 1:
                        game_over = True
                        winner = players[1 - turn].name
                    else:
                        turn = 1 - turn

                        # CPUのターンが始まった時刻を記録
                        if turn == 1:
                            cpu_start_time = Time.total

                    break

        @self.event.on(pg.KEYDOWN, key=pg.K_r)
        def restart(evt):
            if game_over:
                reset_game()

class State:
    state = {
        "title": TitleScene,
        "game": GameScene
    }

    def __init__(self):
        self.current = "title"
        self.scene = self.state[self.current]()

    def change_scene(self, name):
        if name in self.state:
            self.current = name
            self.scene = self.state[name]()

    def update(self):
        self.scene.update()

    def draw(self):
        self.scene.draw()


# ====================================================

# オブジェクト系のクラスの定義===========================
class Takoyakiki:
    def __init__(self):
        self.group = pg.sprite.Group()

        spicy_index = randint(0, 8)

        for i in range(9):
            x = 520 + (i % 3) * 120
            y = 250 + (i // 3) * 110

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

        

class Player:
    def __init__(self, name):
        self.name = name
# =====================================================

# クラスの初期化========================================
state = State()

takoyakiki = Takoyakiki()

players = [Player("プレイヤー1"), Player("CPU")]
# =====================================================

# グループの定義=======================================
turn = 0
game_over = False
winner = ""
cpu_start_time = 0.0
# ====================================================

# main関数
def main():
    while game.running:
        game.update()
        
        for evt in pg.event.get():
            event.execute(evt)
            state.scene.event.execute(evt)

        # ここにフレーム処理を記述==============================
        # while文の中身はここ以外基本弄らないでほしいです。いじる場合はグループに相談してください
        game.screen.fill((245, 220, 170))

        state.update()
        state.draw()
        # ====================================================

        game.flip()
        
    

if __name__ == "__main__":
    main()
    pg.quit()
    sys.exit()

