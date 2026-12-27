[buildozer]
log_level = 2
warn_on_root = 1

[app]
# 手机 / Pad 上显示的应用名
title = 数学星球探险记
# Android 唯一标识（发布后不要随意修改）
package.name = mathplanet
package.domain = org.mathplanet.kids

# 源码目录；python-for-android 约定入口文件名为 main.py
source.dir = .
source.include_exts = py,png,jpg,ttc,ttf,json,txt
source.exclude_dirs = tests,.git,.github,bin,build,.buildozer,.pytest_cache,save,__pycache__
source.exclude_patterns = */__pycache__/*,*.pyc

version = 1.1
# pygame 由 p4a 的 pygame recipe 交叉编译，自动带上 sdl2 / sdl2_ttf / sdl2_mixer 等
requirements = python3,pygame

# 横屏 + 全屏：游戏逻辑分辨率 1280x720，等比缩放到任意设备
orientation = landscape
fullscreen = 1

# 图标与启动图
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png

# Android 版本：Android 5.0 及以上
android.api = 31
android.minapi = 21
android.ndk = 23b
android.archs = arm64-v8a, armeabi-v7a
android.permissions =
android.wakelock = 0
# CI 上自动接受 SDK 许可
android.accept_sdk_license = True

# 用 SDL2 引导启动（pygame 的 Android 后端），使用稳定分支
p4a.branch = master
p4a.bootstrap = sdl2
