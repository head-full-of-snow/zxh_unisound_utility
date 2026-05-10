# --coding:utf-8--


# ------------------------------------------------------
# 作者: 曾星航
# 日期: 2026-05-10
# 功能：从GitHub Release加速下载文件
# ------------------------------------------------------
import os
import sys
import re
import shutil
import requests


# GitHub加速镜像列表，按优先级排序
MIRRORS = [
    "https://ghfast.top",
    "https://gh-proxy.com",
    "https://ghproxy.cc",
    "https://mirror.ghproxy.com",
]

DOWNLOAD_TIMEOUT = 300  # 单次下载超时（秒）
CHUNK_SIZE = 8192


def is_release_url(url):
    """
    判断URL是否为GitHub Release下载链接
    匹配模式:
      - https://github.com/{owner}/{repo}/releases/download/{tag}/{filename}
      - https://github.com/{owner}/{repo}/releases/latest/download/{filename}
    """
    url = url.strip()
    pattern = r'^https?://github\.com/[^/]+/[^/]+/releases/download/.+$'
    return bool(re.match(pattern, url, re.IGNORECASE))


def is_repo_url(url):
    """
    判断URL是否为GitHub仓库链接（非Release）
    """
    url = url.strip()
    if not url.startswith("https://github.com/"):
        return False
    # 排除Release链接
    if "/releases/" in url:
        return False
    # 排除其他非仓库路径（如 /blob/, /tree/, /issues/ 等）
    repo_pattern = r'^https?://github\.com/[^/]+/[^/]+(/.*)?$'
    match = re.match(repo_pattern, url)
    if not match:
        return False
    suffix = match.group(1) or ""
    # 允许 .git 后缀和空路径
    suffix = suffix.rstrip("/")
    return suffix == "" or suffix == ".git"


def extract_filename(url):
    """从URL中提取文件名"""
    url = url.rstrip("/")
    filename = url.split("/")[-1]
    # 去除可能的查询参数
    if "?" in filename:
        filename = filename.split("?")[0]
    return filename


def download_file(url, output_dir=None, filename=None, use_mirrors=True):
    """
    通过加速镜像下载文件

    参数:
      url:        GitHub Release 文件下载链接
      output_dir: 输出目录（默认: 当前目录）
      filename:   保存的文件名（默认: 从URL提取）
      use_mirrors: 是否使用镜像加速
    """
    url = url.strip()

    if not filename:
        filename = extract_filename(url)

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename

    print(f"[信息] 下载链接: {url}")
    print(f"[信息] 保存到:   {filepath}")
    print("-" * 50)

    download_success = False

    # 尝试使用镜像加速下载
    if use_mirrors:
        for i, mirror in enumerate(MIRRORS):
            mirror_url = f"{mirror}/{url}"
            print(f"[信息] 尝试镜像 {i+1}/{len(MIRRORS)}: {mirror}")

            try:
                if _download_with_progress(mirror_url, filepath):
                    print(f"[成功] 通过镜像 {mirror} 下载完成！")
                    download_success = True
                    break
                else:
                    print(f"[失败] 镜像 {mirror} 下载失败")
                    _cleanup_file(filepath)
            except requests.Timeout:
                print(f"[失败] 镜像 {mirror} 超时")
                _cleanup_file(filepath)
            except Exception as e:
                print(f"[失败] 镜像 {mirror} 出错: {e}")
                _cleanup_file(filepath)

            print()

    # 所有镜像都失败，尝试直连
    if not download_success:
        if use_mirrors:
            print("[警告] 所有加速镜像均失败，尝试直连GitHub...")
        else:
            print("[信息] 直连下载...")

        try:
            if _download_with_progress(url, filepath):
                print("[成功] 直连下载完成！")
                download_success = True
            else:
                print("[失败] 直连下载失败")
                _cleanup_file(filepath)
        except requests.Timeout:
            print("[失败] 直连下载超时")
            _cleanup_file(filepath)
        except Exception as e:
            print(f"[失败] 直连下载出错: {e}")
            _cleanup_file(filepath)

    if not download_success:
        print("[错误] 所有下载方式均失败，请检查网络或链接地址")

    print("=" * 50)
    return download_success


def _download_with_progress(url, filepath):
    """带进度显示的下载"""
    response = requests.get(url, stream=True, timeout=DOWNLOAD_TIMEOUT)

    if response.status_code != 200:
        print(f"[失败] HTTP 状态码: {response.status_code}")
        return False

    total_size = response.headers.get("Content-Length")
    if total_size:
        total_size = int(total_size)

    downloaded = 0
    with open(filepath, "wb") as f:
        for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size:
                    percent = downloaded / total_size * 100
                    size_mb = downloaded / (1024 * 1024)
                    total_mb = total_size / (1024 * 1024)
                    sys.stdout.write(
                        f"\r[下载中] {size_mb:.1f}/{total_mb:.1f} MB ({percent:.1f}%)"
                    )
                    sys.stdout.flush()

    if total_size and downloaded < total_size:
        print(f"\n[警告] 下载不完整: {downloaded}/{total_size} 字节")
        return False

    if total_size:
        print()  # 换行
    print(f"[信息] 文件大小: {downloaded / (1024 * 1024):.1f} MB")
    return True


def _cleanup_file(filepath):
    """清理下载残留文件"""
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except OSError:
            pass


def print_help():
    """打印帮助信息"""
    help_text = """
GitHub Release 文件加速下载工具
================================
用法:
  python download_release.py <Release下载链接> [选项]

参数:
  Release下载链接  GitHub Release 文件地址，格式如:
                   https://github.com/{owner}/{repo}/releases/download/{tag}/{filename}
                   https://github.com/{owner}/{repo}/releases/latest/download/{filename}

选项:
  -o, --output    指定输出目录（默认: 当前目录）
  -n, --name      指定保存文件名（默认: 从URL提取）
  --direct        跳过镜像，直接下载
  -h, --help      显示帮助信息

示例:
  python download_release.py https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64
  python download_release.py https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64 -o /tmp/
  python download_release.py https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64 -n my-compose
"""
    print(help_text)


if __name__ == "__main__":
    args = sys.argv[1:]

    if not args or "-h" in args or "--help" in args:
        print_help()
        sys.exit(0)

    # 解析参数
    urls = []
    output_dir = None
    filename = None
    use_mirrors = True

    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("-o", "--output"):
            if i + 1 < len(args):
                output_dir = args[i + 1]
                i += 2
            else:
                print("[错误] -o/--output 需要指定输出目录")
                sys.exit(1)
        elif arg in ("-n", "--name"):
            if i + 1 < len(args):
                filename = args[i + 1]
                i += 2
            else:
                print("[错误] -n/--name 需要指定文件名")
                sys.exit(1)
        elif arg == "--direct":
            use_mirrors = False
            i += 1
        else:
            urls.append(arg)
            i += 1

    if not urls:
        print("[错误] 请指定要下载的Release链接")
        print_help()
        sys.exit(1)

    success_count = 0
    for idx, url in enumerate(urls):
        if len(urls) > 1:
            print(f"\n{'=' * 50}")
            print(f"[信息] 正在处理第 {idx+1}/{len(urls)} 个文件")
            print(f"{'=' * 50}")

        if download_file(url, output_dir=output_dir, filename=filename, use_mirrors=use_mirrors):
            success_count += 1

    print(f"\n[统计] 成功: {success_count}/{len(urls)}")
