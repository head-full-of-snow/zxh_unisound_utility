#!/bin/bash


# ------------------------------------------------------
# HuggingFace 下载 & GitHub 加速克隆 & Release文件下载
# ------------------------------------------------------

# 定位脚本所在目录，确保外部调用（含source）时路径正确
if [ -n "${BASH_SOURCE[0]:-}" ]; then
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
elif [ -n "$0" ] && [ "$0" != "$BASH" ] && [ "$0" != "-bash" ] && [ "$0" != "bash" ]; then
    SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
else
    # source 执行且 BASH_SOURCE 不可用时，使用脚本已知路径
    SCRIPT_DIR="/kanas/datav/lmet/quick_download"
fi

PYTHON="/data/miniforge/envs/zxh_huggingface/bin/python"

# 根据第一个参数判断模式
MODE="$1"
shift

case "$MODE" in
    hf|dataset)
        # HuggingFace 数据集下载
        if [ $# -eq 0 ]; then
            $PYTHON "$SCRIPT_DIR/down_hug.py"
        else
            $PYTHON "$SCRIPT_DIR/down_hug.py" "$@"
        fi
        rm -rf "$SCRIPT_DIR"/*_che
        ;;
    model)
        # HuggingFace 模型下载
        if [ $# -eq 0 ]; then
            $PYTHON "$SCRIPT_DIR/down_model_hug.py"
        else
            $PYTHON "$SCRIPT_DIR/down_model_hug.py" "$@"
        fi
        rm -rf "$SCRIPT_DIR"/*_che
        ;;
    git|clone)
        # GitHub 加速克隆（自动识别仓库/Release链接）
        $PYTHON "$SCRIPT_DIR/clone_github.py" "$@"
        ;;
    release|dl)
        # GitHub Release 文件下载
        $PYTHON "$SCRIPT_DIR/download_release.py" "$@"
        ;;
    *)
        # 默认：HuggingFace 数据集下载（兼容旧用法）
        if [ -n "$MODE" ]; then
            $PYTHON "$SCRIPT_DIR/down_hug.py" "$MODE" "$@"
        else
            $PYTHON "$SCRIPT_DIR/down_hug.py"
        fi
        rm -rf "$SCRIPT_DIR"/*_che
        ;;
esac
