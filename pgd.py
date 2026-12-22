from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import pygame as pg

from containers import CycleList, MultiDict


@dataclass
class EventHandler:
    func: Callable[[pg.event.Event], None]
    condition: dict[str, Any]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, EventHandler):
            return NotImplemented

        return self.func is other.func and self.condition == other.condition

#イベントハンドラ
class Event:
    def __init__(self):
        self.handler: MultiDict = MultiDict()

    #ハンドラに登録するデコレータ
    def on(self, event_type: int, **condition):
        """
        イベントを登録するデコレータ
        引数
        event_type: int
            対象とするイベントの種類。(pygame.QUITなど)

        **condition:
            イベントが持つ情報を使った実行条件。
            指定した情報が、指定した値と一致した場合のみ関数を実行する。
            例：eventがKEYDOWNだった時、key=pg.K_SPACE と指定すると、スペースキーが押された場合のみ実行する。

        登録する関数は、eventオブジェクトを受け取れる形にしてください
        """
        def decorator(func):
            handler = EventHandler(func, condition)

            try:
                self.handler[event_type] = handler
            except ValueError:
                raise ValueError(f"{func.__name__}は同じ条件で既に登録されています。")

            return func
        return decorator

    #ハンドラから関数を削除するメソッド
    def off(self, event_type: int, func, **condition) -> EventHandler | None:
        """
        イベントと紐づいている関数を削除するメソッド
        引数
        event_type: int
            対象とするイベントの種類(pygame.QUITなど)

        func:
            削除したい関数

        condition:
            削除したい関数の条件

        戻り値
            削除成功時：削除したハンドラのリスト
            削除対象が存在しない場合：None

        イベントの実行中に登録・削除を行った場合、変更は次回以降のイベント処理から反映されます。
        """
        delitem = EventHandler(func, condition)

        if not self.handler.has(event_type, delitem):
            return None

        return self.handler.remove(event_type, delitem)


    #イベントが起こった際、持っている関数を実行する関数
    def execute(self, event: pg.event.Event):
        """
        発生したイベントに対応するハンドラを実行する。

        引数
        event: pg.event.Event
            発生したpygameのイベントオブジェクト。登録時に指定された条件と一致する関数のみ実行する。
        """
        for handler in self.handler.get(event.type, []):
            if all(hasattr(event, name) and getattr(event, name) == value for name, value in handler.condition.items()):
                handler.func(event)


class Animation:
    """
    経過時間に応じて、画像を順番に切り替えるアニメーションを管理するクラス。
    """
    def __init__(self, frames: CycleList, fps: float):
        self.frames = frames

        if fps <= 0:
            raise ValueError

        self.interval = 1 / fps
        self.frame_idx = 0
        self.elapsed = 0.0

    def update(self):
        """
        経過時間を加算し、必要に応じてフレームを進める。

        Notes
        -----
        経過時間が1フレーム分の時間（interval）以上になった場合、
        frame_idxを加算して次のフレームに進む。

        フレームの切り替えが複数回必要な場合にも対応するため、
        while文によって繰り返し処理を行う。

        余った経過時間は次回の更新に引き継がれる。
        なお、経過時間はTiemから取得される
        """
        self.elapsed += Time.dt

        while self.elapsed >= self.interval:
            self.elapsed -= self.interval
            self.frame_idx += 1

    def get_img(self):
        """
        現在のフレームに対応する画像を取得する。

        Returns
        -------
        pg.Surface
            現在表示する画像。

        Notes
        -----
        CycleListのインデックスは循環するため、
        frame_idxが画像数を超えても正常に画像を取得できる。
        """
        return self.frames[self.frame_idx]


class Time:
    """
    ゲーム全体で共有する時間情報を管理するクラス。

    ゲーム開始後の累積経過時間と、直前のフレームからの
    経過時間（デルタタイム）をクラス変数として保持する。

    Attributes:
        total (float): ゲーム開始からの累積経過時間（秒）。
        dt (float): 前回の更新から今回の更新までの経過時間（秒）。

    Note:
        時間情報はクラス変数として管理されるため、
        すべてのインスタンスやゲームオブジェクトから共有される。

        時間情報の更新は Game クラスによって行われる。
    """
    total = 0.0
    dt = 0.0

    @classmethod
    def _update(cls, dt: float):
        """
        時間情報を更新する。

        Args:
            dt (float): 前回の更新からの経過時間（秒）。

        Note:
            dt を更新すると同時に、total にその値を加算する。
            このメソッドは Game クラスから呼び出される内部メソッド。
        """
        cls.dt = dt
        cls.total += dt


class Game:
    """
    Pygame のゲームループに必要な基本機能を管理するクラス。

    Pygame の初期化、画面の生成、FPS の制御、
    イベント処理および画面の更新を提供する。

    コンテキストマネージャとして使用することで、
    各フレームの時間更新、イベント処理、画面の描画更新を
    一連の処理として実行できる。

    Attributes:
        screen (pg.Surface): ゲーム画面。
        clock (pg.time.Clock): FPS と経過時間を管理するクロック。
        fps (int): 1秒あたりの最大フレーム数。
        events (Event | None): イベントハンドラ。
        running (bool): ゲームの実行状態を表すフラグ。

    Example:
        game = Game((640, 480), "My Game", 60)

        with game(Event()) as g:
            g.screen.fill((0, 0, 0))
            # ゲームの描画処理

        game.quit()

    Note:
        コンテキストマネージャを使用すると、
        フレーム開始時に update() が呼び出され、
        正常にブロックを終了した場合に flip() が呼び出される。

        イベントハンドラは __call__() で指定する。
        Pygame の終了処理は quit() で明示的に行う。
    """
    def __init__(self, size: tuple[int, int], caption: str, fps: int):
        """
        ゲームを初期化する。

        Args:
            size (tuple[int, int]): ゲーム画面のサイズ（幅, 高さ）。
            caption (str): ウィンドウのタイトル。
            fps (int): 1秒あたりの最大フレーム数。
        """
        self.screen = pg.display.set_mode(size)
        pg.display.set_caption(caption)

        self.clock = pg.time.Clock()
        self.fps = fps

        self.events = None
        self.running = True

    def __call__(self, events: Event|None = None):
        """
        イベントハンドラを設定する。

        コンテキストマネージャに入る際に使用する
        イベントハンドラを設定し、自身を返す。

        Args:
            events (Event | None): 使用するイベントハンドラ。
                None の場合、イベント処理は行われない。

        Returns:
            Game: 自身のインスタンス。

        Example:
            with game(event_handler) as g:
                ...
        """
        self.events = events
        return self

    def __enter__(self):
        self.update()

        if self.events is not None:
            for pg_event in pg.event.get():
                self.events.execute(pg_event)

        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            self.flip()

        return False

    def update(self):
        """
        フレームの時間情報を更新する。

        クロックを使用して FPS を制御し、
        前フレームからの経過時間を Time クラスに反映する。

        Note:
            経過時間は秒単位に変換して Time._update() に渡す。
        """
        dt = self.clock.tick(self.fps) / 1000
        Time._update(dt)

    def flip(self):
        """画面の描画内容をディスプレイに反映する。"""
        pg.display.flip()

    def quit(self):
        """
        Pygame を終了する。

        Pygame の各モジュールを終了し、利用している
        リソースを解放する。
        """
        pg.quit()
