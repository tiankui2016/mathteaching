"""Android 移植版：平台适配层回归测试。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pygame
import pytest

from math_planet import platform_compat as pc
from math_planet.engine import default_save_path
from math_planet.fonts import _BUNDLED_FONT_DIR, font


def test_on_desktop_platform_is_not_android():
    # 测试环境（桌面 / 无窗口 SDL）不应被识别成 Android
    assert "ANDROID_PRIVATE" not in os.environ
    assert pc.IS_ANDROID is False
    assert pc.is_back_key(pygame.K_AC_BACK) is False


def test_storage_paths_on_desktop():
    assert pc.app_storage_dir() == Path(pc.__file__).resolve().parent.parent
    assert default_save_path().name == "progress.json"
    assert default_save_path().parent.name == "save"


def test_bundled_chinese_font_is_available():
    assert (_BUNDLED_FONT_DIR / "msyh.ttc").exists()
    f = font(24)
    assert f.size("数学星球")[0] > 0
    assert font(24, True) is not None


def test_display_adapter_desktop_is_passthrough():
    app_display = pc.DisplayAdapter(1280, 720)
    assert app_display.scale_rect is None
    assert app_display.screen is app_display.surface
    assert app_display.map_pos((321, 123)) == (321, 123)
    app_display.present()  # 不应抛异常


def test_display_adapter_android_fallback_scaling(monkeypatch):
    """模拟设备不支持 SCALED：应手动等比缩放并正确换算触摸坐标。"""
    monkeypatch.setattr(pc, "IS_ANDROID", True)
    monkeypatch.setattr(pc.os, "environ", {**os.environ, "ANDROID_PRIVATE": "/tmp/fake_app"})

    orig = pygame.display.set_mode

    def fake(size, flags=0, *a, **kw):
        if flags & getattr(pygame, "SCALED", 0):
            raise pygame.error("no SCALED support")
        if size == (0, 0):
            return orig((2400, 1080), flags, *a, **kw)
        return orig(size, flags, *a, **kw)

    monkeypatch.setattr(pygame.display, "set_mode", fake)
    d = pc.DisplayAdapter(1280, 720)
    assert d.scale_rect is not None
    assert d.surface.get_size() == (1280, 720)
    r = d.scale_rect
    cx, cy = d.map_pos((r.x + r.w // 2, r.y + r.h // 2))
    assert abs(cx - 640) < 2 and abs(cy - 360) < 2
    d.present()


def test_android_save_path_uses_private_storage(monkeypatch, tmp_path):
    import math_planet.engine as engine

    monkeypatch.setenv("MATH_PLANET_SAVE", "")
    monkeypatch.setattr(pc, "IS_ANDROID", True)
    monkeypatch.setattr(pc.os, "environ", {**os.environ, "ANDROID_PRIVATE": str(tmp_path)})
    # engine 内的导入是运行时导入，会拿到被 monkeypatch 的模块
    p = engine.default_save_path()
    assert p == tmp_path / "save" / "progress.json"


def test_back_key_detection_when_android(monkeypatch):
    monkeypatch.setattr(pc, "IS_ANDROID", True)
    assert pc.is_back_key(pygame.K_AC_BACK) is True
    assert pc.is_back_key(pygame.K_ESCAPE) is False
