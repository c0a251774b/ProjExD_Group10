from collections.abc import Hashable, Iterator
from typing import Any, Literal

_MISSING = object()


class CycleList:
    """
    インデックスおよびイテレータがループするデータ構造を持ったオブジェクト
    基本的にインスタンス生成後に値を変更することを想定していません
    また、__getitem__では、スライスを受け付ける仕様にしていません
    """
    # 特殊メソッド
    # ================================
    def __init__(self, *args):
        if not args:
            raise ValueError

        self.items = args
        self.length = len(self.items)

    def __len__(self):
        return self.length

    def __getitem__(self, index: int):
        if isinstance(index, int):
            return self.items[index % self.length]

        # スライスはいったん受け付けない方向性にしました
        # if isinstance(index, slice):
            # # ==================================
            # step = index.step if index.step is not None else 1

            # if step == 0:
            #     raise ValueError

            # start = index.start

            # if start is None:
            #     start = 0 if step > 0 else self.length - 1

            # stop = index.stop

            # if stop is None:
            #     stop = start + (self.length if step > 0 else -self.length)

            # return [self.items[i % self.length] for i in range(start, stop, step)]
            # # ==================================

        raise TypeError("Index must be an integer")

    def __iter__(self):
        while True:
            yield from self.items
    # ================================

    def cycle(self, times: int=-1) -> Iterator[Any]:
        """
        指定回数繰り返したイテレータを返すメソッド
        Parameters
        ----------
        times : int
            繰り返しの回数。-1で無限ループになる

        Yield
        -------
        Any
            登録された要素を順番に返す。

        Exception
        -------
        ValueError
            利用できる値(-1<=timesを満たす整数)でない場合
        """
        if type(times) is not int or times < -1:
            raise ValueError

        count = 0

        while times == -1 or count < times:
            yield from self.items
            count += 1


class MultiDict:
    """
    1つのキーに対して、複数の値を登録できるオブジェクト
    キーの重複不可、値の重複不可
    """
    # 特殊メソッド
    # =================================
    def __init__(self):
        self.data: dict[Hashable, list[Any]] = {}

    def __len__(self) -> int:
        return len(self.data)

    def __contains__(self, key: Hashable) -> bool:
        return key in self.data

    def __setitem__(self, key: Hashable, value: Any):
        valuelst = self.data.setdefault(key, [])

        if any(value is item or value == item for item in valuelst):
            raise ValueError

        valuelst.append(value)

    def __getitem__(self, key: Hashable) -> list[Any]:
        return self.data[key][:]

    def __delitem__(self, key: Hashable):
        del self.data[key]

    def __iter__(self) -> Iterator[Any]:
        return iter(self.data)
    # =================================

    def clear(self):
        """
        全ての要素を削除するメソッド
        """
        self.data.clear()

    def pop(self, key: Hashable) -> Any:
        """
        要素を取り出して削除するメソッド
        Parameters
        ----------
        key : Hashable
            要素のkey

        return
        -------
        Any
            削除した要素
        """
        return self.data.pop(key)

    def get(self, key: Hashable, default: Any = None) -> list[Any] | Any:
        """
        要素を取得するメソッド
        Parameters
        ----------
        key: Hashable
            要素のkey

        default: Any
            keyが存在しなかった場合に返す値

        return
        -------
        list[Any]
            keyが存在する場合、そのkeyに対応する要素を返す

        Any
            keyが存在しなかった場合、引数で設定されたdefaultを返す。defaultのデフォルト値はNone
        """
        value = self.data.get(key)
        return value[:] if value is not None else default

    def remove(self, key: Hashable, value: Any) -> Any:
        """
        指定したkeyの指定した要素を削除
        Parameters
        ----------
        key: Hashable
            削除する要素のkey

        value: Any
            削除する要素

        Return
        -------
        Any
            消した要素を返す

        Exception
        -------
        ValueError
            指定した要素が存在しない場合
        """
        valuelst = self.data[key]

        for i, item in enumerate(valuelst):
            if value is item or value == item:
                result = valuelst.pop(i)

                if not valuelst:
                    del self.data[key]

                return result

        raise ValueError

    def items(self) -> Iterator[tuple[Hashable, list[Any]]]:
        """
        keyとvalueが順番に帰ってくるイテレータを返すメソッド
        Return
        -------
        Iterator[tuple[Hashable, list[Any]]]:
            登録された要素を順番に返すイテレータ
        """
        return ((key, values[:]) for key, values in self.data.items())

    def has(self, key: Hashable, value: Any = _MISSING) -> bool:
        """
        指定した要素が存在するかをbool値で返すメソッド
        Parameters
        ----------
        key: Hashable
            検索するkey

        value: Any
            検索する要素

        Return
        -------
        指定した要素が存在していた True
        指定した要素が存在していなかった False

        keyだけを検索する場合はkeyのみ引数に、valueまで含めて検索する場合は第2引数に要素を入れてください
        """

        if value is _MISSING:
            return key in self.data

        return key in self.data and value in self.data[key]
