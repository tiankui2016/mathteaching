"""Android / 桌面平台适配层。

只在移植版中使用：检测运行平台、给出应用可写目录、创建显示窗口，
并统一处理「逻辑分辨率 -> 设备屏幕」的缩放和触摸坐标映射。
桌面（Windows / macOS / Linux）上的行为与原程序完全一致，方便本机开发和测试。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pygame

# python-for-android 会设置 ANDROID_PRIVATE / ANDROID_ARGUMENT 等环境变量，
# CPython 在 Android 上也有 sys.getandroidapilevel。
IS_ANDROID: bool = hasattr(sys, "getandroidapilevel") or "ANDROID_PRIVATE" in os.environ


def app_storage_dir() -> Path:
    """应用私有可写目录。Android 上是应用的 files 目录；桌面上是项目根目录。"""
    if IS_ANDROID:
        return Path(os.environ.get("ANDROID_PRIVATE") or ".").resolve()
    return Path(__file__).resolve().parent.parent


class DisplayAdapter:
    """把 1280x720 的逻辑界面铺到任意尺寸的屏幕上。

    Android 优先使用 pygame.SCALED（SDL 自动缩放并映射触摸坐标）；
    若某些 pygame / 设备组合不支持 SCALED，则退化为手动等比缩放 + 坐标换算。
    """

    def __init__(self, width: int, height: int):
        self.logical = (width, height)
        self.scale_rect: pygame.Rect | None = None
        if not IS_ANDROID:
            self.screen = pygame.display.set_mode((width, height))
            self.surface = self.screen
            return
        try:
            self.screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN | pygame.SCALED)
            self.surface = self.screen
        except pygame.error:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            sw, sh = self.screen.get_size()
            k = min(sw / width, sh / height)
            dw, dh = int(width * k), int(height * k)
            self.scale_rect = pygame.Rect((sw - dw) // 2, (sh - dh) // 2, dw, dh)
            self.surface = pygame.Surface((width, height))

    def map_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        """把设备屏幕坐标换算成逻辑界面坐标。"""
        r = self.scale_rect
        if r is None:
            return pos
        k = r.w / self.logical[0]
        return ((pos[0] - r.x) / k, (pos[1] - r.y) / k)

    def present(self) -> None:
        """把逻辑界面呈现到真实屏幕。"""
        if self.scale_rect is not None:
            self.screen.fill((30, 35, 55))
            self.screen.blit(pygame.transform.smoothscale(self.surface, self.scale_rect.size), self.scale_rect)
        pygame.display.flip()


def is_back_key(key: int) -> bool:
    """Android 返回键（K_AC_BACK）。"""
    return IS_ANDROID and key == pygame.K_AC_BACK
