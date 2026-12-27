#!/usr/bin/env bash
# 在 WSL2 (Ubuntu) 中一键构建 APK。用法：bash build_wsl.sh
set -e
cd "$(dirname "$0")"

sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config \
  zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake \
  libffi-dev libssl-dev automake autopoint gettext

python3 -m pip install --user --upgrade buildozer cython==0.29.36
export PATH="$HOME/.local/bin:$PATH"

buildozer android debug
echo "APK 已生成在 bin/ 目录"
