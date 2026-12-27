"""数学星球探险记 · Android 移植版入口。

python-for-android / buildozer 约定入口文件名为 main.py。
桌面上也可以直接运行：python main.py
"""
from __future__ import annotations

import sys

from math_planet.app import App


def main() -> int:
    app = App()
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
