# 数学星球探险记 · Android 移植版

把桌面版「数学星球探险记」原样移植到 Android 手机 / Pad，可做成一个可安装的 **APK 应用**。
原程序 `G:/电子书/小学课程/program` 完整保留、不做任何修改；本文件夹是独立的移植工程。

技术路线：**Buildozer + python-for-android（p4a）**。
游戏本体是 Python + pygame，Android 上 SDL2 会把触屏自动映射成 pygame 的鼠标事件，
所以 16 关题库、52 步「学一学」教学动画、答题与结算逻辑几乎零改写，只需少量平台适配。

## 目录结构

```
program_android/
├── main.py                       # 应用入口（p4a 约定文件名）
├── buildozer.spec                # Android 打包配置（包名 / 横屏 / 依赖 / 图标）
├── icon.png / presplash.png      # 应用图标与启动闪屏
├── requirements.txt              # 桌面开发时的依赖（仅 pygame）
├── build_wsl.sh                  # WSL2 一键构建脚本
├── .github/workflows/build-apk.yml  # GitHub Actions 云端构建 APK
├── math_planet/                  # 游戏全部代码（从桌面版复制并适配）
│   ├── platform_compat.py        # 【新增】Android 平台适配层
│   └── assets/fonts/msyh.ttc     # 【新增】随包内置的中文字体
└── tests/                        # 从桌面版复制的测试，用于本机回归
```

## 做了哪些 Android 适配

| 项目 | 处理方式 |
| --- | --- |
| 入口 | 新增 `main.py`（p4a 只认这个名字），桌面仍可 `python main.py` |
| 屏幕 | `DisplayAdapter`：优先 `pygame.SCALED + FULLSCREEN`，逻辑分辨率保持 1280×720，SDL 自动等比缩放并映射触摸坐标；不支持 SCALED 时自动降级为手动等比缩放 + 坐标换算（`map_pos` / `present`） |
| 触摸 | SDL2 把触摸转成 `MOUSEBUTTONDOWN` / `MOUSEMOTION`，原有点击热区逻辑无需改动 |
| 返回键 | `pygame.K_AC_BACK` 映射为 Esc：先关弹窗，再逐级返回；在星球图弹出「退出游戏」确认 |
| 中文字体 | 内置 `msyh.ttc` 到 `math_planet/assets/fonts/`，`fonts.py` 优先从包内资源目录加载；找不到时依次尝试 Android 系统字体 `/system/fonts` 等 |
| 存档 | `default_save_path()` 在 Android 上改用应用私有可写目录（`ANDROID_PRIVATE`），星星和成绩照常保存 |
| 音效 | 原程序为代码合成音效、带完整异常兜底，Android 上没有音频设备时自动静音，不影响运行 |
| 图标 / 闪屏 | 自绘五角星图标（512×512）与启动图 |

## 怎么生成 APK

> Windows 上**不能**直接运行 buildozer，需要 Linux 环境。推荐方式 A（不用装任何东西）。

### 方式 A：GitHub Actions 云端构建（推荐）

1. 在 GitHub 新建一个仓库（例如 `mathplanet-android`），**把本文件夹的全部内容**作为仓库根目录上传：
   ```bash
   cd "G:/电子书/小学课程/program_android"
   git init && git add . && git commit -m "init android port"
   git remote add origin https://github.com/<你的账号>/mathplanet-android.git
   git branch -M main && git push -u origin main
   ```
   （`.github/workflows/build-apk.yml` 必须位于仓库根目录的 `.github/workflows/` 下。）
2. 打开仓库 → **Actions** → 左侧「构建 Android APK」→ **Run workflow**。
3. 首次构建要下载 Android SDK / NDK / Python 交叉运行时，约 20～40 分钟；之后有缓存会快很多。
4. 构建成功后，在该次运行页面底部 **Artifacts** 下载 `mathplanet-apk`，解压得到 `mathplanet-1.1-debug.apk`（文件名以实际为准）。

### 方式 B：本机 WSL2 构建

```bash
# Windows 上安装 WSL2 Ubuntu 后，在 WSL 终端里执行
cd /mnt/g/电子书/小学课程/program_android
bash build_wsl.sh          # 首次会自动装依赖并下载 SDK/NDK
```
产物在 `bin/*.apk`。构建过程中若提示接受 SDK 许可，输入 `y`（spec 里已开 `android.accept_sdk_license`）。

### 安装到手机 / Pad

- **最简单**：把 APK 通过微信 / QQ / USB 传到设备，点开安装；系统提示「允许安装未知来源应用」时允许一次即可（debug 包是自签名，属正常现象）。
- **adb 安装**：手机开启「开发者选项 → USB 调试」，在 Windows 上执行
  `adb install -r bin/mathplanet-1.1-debug.apk`（需 [Platform Tools](https://developer.android.com/tools/releases/platform-tools)）。
- 安装后桌面出现「数学星球探险记」黄色星星图标，打开即横屏全屏运行。

## 桌面验证（开发用）

移植版在 Windows 上的行为与原版一致，可直接跑，方便改完先在本机验证：

```bash
cd "G:/电子书/小学课程/program_android"
python main.py            # 打开游戏窗口
python -m pytest -q       # 回归测试
```

## 常见问题

- **构建很慢 / 网络超时**：首次要下载 SDK、NDK、Python 与 SDL 依赖，属于正常；GitHub Actions 的缓存会加速后续构建。
- **安装后闪退**：用 `adb logcat -s python` 查看 Python 报错栈；在 `buildozer.spec` 中可加 `android.logcat_filters = *:S python:D` 便于定位。
- **中文变成方块**：确认 `math_planet/assets/fonts/msyh.ttc` 已随仓库上传，且 `source.include_exts` 含 `ttc`。
- **字体版权提示**：`msyh.ttc` 来自本机 Windows 字体，仅用于个人/家庭设备上运行本游戏；若要公开分发，建议换成 OFL 授权的 Noto Sans SC 等字体放到同一目录。
- **想改应用名 / 包名**：编辑 `buildozer.spec` 的 `title`、`package.name`、`package.domain`；包名改动会导致手机上出现另一个新应用（存档不共用）。
- **只支持横屏**：`orientation = landscape`，手机竖着拿会自动横屏显示；如需竖屏，需重新设计界面布局（当前 UI 为 1280×720）。
- **APK 体积**：内置 Python 运行时、SDL2、pygame 与 19MB 字体，约 50～70MB 属正常范围。
- **上架应用商店**：debug APK 只适合自己安装；正式发布需 `buildozer android release` + 自己的签名密钥，并改用 AAB 格式（Google Play 要求）。
