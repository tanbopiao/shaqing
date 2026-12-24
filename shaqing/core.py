"""杀青 —— 内容成稿算子 v1

道统出处：《后汉书·吴祐传》：「恢欲杀青简以写经书。」
古者以火炙简令汗去其青，书之竹帛，定而不易。

工程映射：体系内容成稿层。草稿可改，一旦杀青定稿即不可变；
须改动者另起新版，旧版永为定本。

铭文：杀青定本，定而不易。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional


class ShaqingError(Exception):
    """杀青算子业务异常。"""


class ShaqingManuscript:
    """杀青简：内容成稿与定本不可变。

    - draft：立草稿（正文不可空）。
    - edit：改草稿；已杀青即拒。
    - finalize：杀青定稿；重复杀青即拒。
    - new_version：定本之上另起新版草稿，旧定本不动。
    - version：查当前版本号；正文与状态随版本走。
    """

    def __init__(self) -> None:
        self.versions: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def _current(self) -> Dict[str, Any]:
        return self.versions[-1]

    def draft(self, content: str) -> int:
        """立草稿（首版或定本后的新版）。"""
        if not content.strip():
            raise ShaqingError("正文不可为空")
        if self.versions and self._current()["finalized"]:
            raise ShaqingError("定本不可改，请用 new_version 另起新版")
        if self.versions:
            self._current()["content"] = content.strip()
            self._log("edited", {"version": len(self.versions) - 1})
            return len(self.versions) - 1
        self.versions.append({"content": content.strip(),
                              "finalized": False})
        self._log("drafted", {"version": 0})
        return 0

    def edit(self, content: str) -> None:
        """改草稿。已杀青即拒。"""
        if not content.strip():
            raise ShaqingError("正文不可为空")
        if not self.versions:
            raise ShaqingError("尚无草稿，请先 draft 立稿")
        if self._current()["finalized"]:
            raise ShaqingError("已杀青定本，不可改；请用 new_version 另起新版")
        self._current()["content"] = content.strip()
        self._log("edited", {"version": len(self.versions) - 1})

    def finalize(self) -> Dict[str, Any]:
        """杀青定稿。重复杀青即拒。"""
        if not self.versions:
            raise ShaqingError("尚无草稿，无从杀青")
        cur = self._current()
        if cur["finalized"]:
            raise ShaqingError("此版已杀青，不可再杀")
        cur["finalized"] = True
        self._log("finalized", {"version": len(self.versions) - 1})
        return copy.deepcopy(cur)

    def new_version(self, content: str) -> int:
        """定本之上另起新版草稿。未杀青不得另起。"""
        if not self.versions:
            raise ShaqingError("尚无草稿，无从另起")
        if not self._current()["finalized"]:
            raise ShaqingError("当前版尚未杀青，直接 edit 即可")
        if not content.strip():
            raise ShaqingError("正文不可为空")
        self.versions.append({"content": content.strip(),
                              "finalized": False})
        self._log("new_version", {"version": len(self.versions) - 1})
        return len(self.versions) - 1

    def version(self) -> Dict[str, Any]:
        """查当前版本（只读深拷贝）。"""
        if not self.versions:
            raise ShaqingError("尚无草稿")
        return copy.deepcopy(self._current())

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
