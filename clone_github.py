# --coding:utf-8--


# ------------------------------------------------------
# 作者: 曾星航
# 日期: 2026-05-10
# 功能：从GitHub加速克隆仓库 / 自动识别Release链接并下载
# ------------------------------------------------------
import os
import sys
import re
import subprocess
import shutil


# GitHub加速镜像列表，按优先级排序
MIRRORS = [
    "https://ghfast.top",
    "https://gh-proxy.com",
    "https://ghproxy.cc",
    "https://mirror.ghproxy.com",
]


def is_release_url(url):
    """判断URL是否为GitHub Release下载链接"""
    url = url.strip()
    pattern = r'^https?://github\.com/[^/]+/[^/]+/releases/download/.+$'
    return bool(re.match(pattern, url, re.IGNORECASE))


def is_git_installed():
    """检查系统是否安装了git"""
    return shutil.which("git") is not None


def normalize_repo_url(repo):
    """
    将输入统一为标准GitHub仓库URL
    支持格式:
      - owner/repo
      - https://github.com/owner/repo
      - https://github.com/owner/repo.git
      - git@github.com:owner/repo.git
    """
    repo = repo.strip()

    # 已经是完整URL
    if repo.startswith("https://github.com/"):
        repo = repo.rstrip("/")
        if repo.endswith(".git"):
            repo = repo[:-4]
        return repo

    # SSH格式
    if repo.startswith("git@github.com:"):
        repo_path = repo.replace("git@github.com:", "")
        if repo_path.endswith(".git"):
            repo_path = repo_path[:-4]
        return f"https://github.com/{repo_path}"

    # owner/repo 格式
    if "/" in repo and not repo.startswith("http"):
        return f"https://github.com/{repo}"

    return repo


def build_mirror_url(github_url, mirror):
    """通过镜像构建加速URL"""
    return f"{mirror}/{github_url}"


def clone_repo(repo, branch=None, depth=1, output_dir=None):
    """
    从GitHub克隆仓库（使用加速镜像）

    参数:
      repo:       仓库地址（支持 owner/repo 或完整URL）
      branch:     指定分支（可选，默认为仓库默认分支）
      depth:      克隆深度（默认浅克隆depth=1，设为0表示完整克隆）
      output_dir: 输出目录（可选，默认为仓库名称）
    """
    if not is_git_installed():
        print("[错误] 系统未安装git，请先安装git")
        sys.exit(1)

    github_url = normalize_repo_url(repo)
    repo_name = github_url.split("/")[-1]

    if output_dir:
        target_dir = output_dir
    else:
        target_dir = f"./{repo_name}"

    print(f"[信息] 目标仓库: {github_url}")
    print(f"[信息] 克隆到:   {target_dir}")
    if branch:
        print(f"[信息] 分支:     {branch}")
    print(f"[信息] 克隆深度: {depth if depth > 0 else '完整克隆'}")
    print("-" * 50)

    # 尝试使用镜像加速克隆
    clone_success = False

    for i, mirror in enumerate(MIRRORS):
        mirror_url = build_mirror_url(github_url, mirror)
        print(f"[信息] 尝试镜像 {i+1}/{len(MIRRORS)}: {mirror}")

        cmd = ["git", "clone"]
        if branch:
            cmd.extend(["-b", branch])
        if depth > 0:
            cmd.extend(["--depth", str(depth)])
        cmd.extend([mirror_url, target_dir])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            if result.returncode == 0:
                print(f"[成功] 通过镜像 {mirror} 克隆完成！")
                clone_success = True
                break
            else:
                print(f"[失败] 镜像 {mirror} 克隆失败: {result.stderr.strip()}")
                # 清理可能残留的目录
                if os.path.exists(target_dir):
                    shutil.rmtree(target_dir, ignore_errors=True)
        except subprocess.TimeoutExpired:
            print(f"[失败] 镜像 {mirror} 超时")
            if os.path.exists(target_dir):
                shutil.rmtree(target_dir, ignore_errors=True)
        except Exception as e:
            print(f"[失败] 镜像 {mirror} 出错: {e}")
            if os.path.exists(target_dir):
                shutil.rmtree(target_dir, ignore_errors=True)

        print()

    # 所有镜像都失败，尝试直连
    if not clone_success:
        print("[警告] 所有加速镜像均失败，尝试直连GitHub...")
        cmd = ["git", "clone"]
        if branch:
            cmd.extend(["-b", branch])
        if depth > 0:
            cmd.extend(["--depth", str(depth)])
        cmd.extend([github_url, target_dir])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            if result.returncode == 0:
                print("[成功] 直连GitHub克隆完成！")
                clone_success = True
            else:
                print(f"[失败] 直连克隆失败: {result.stderr.strip()}")
                if os.path.exists(target_dir):
                    shutil.rmtree(target_dir, ignore_errors=True)
        except Exception as e:
            print(f"[失败] 直连克隆出错: {e}")
            if os.path.exists(target_dir):
                shutil.rmtree(target_dir, ignore_errors=True)

    if not clone_success:
        print("[错误] 所有克隆方式均失败，请检查网络或仓库地址")

    print("=" * 50)
    return clone_success


def print_help():
    """打印帮助信息"""
    help_text = """
GitHub仓库加速克隆工具
======================
用法:
  python clone_github.py <仓库地址> [选项]

参数:
  仓库地址       支持格式:
                 - owner/repo
                 - https://github.com/owner/repo
                 - https://github.com/owner/repo.git
                 - git@github.com:owner/repo.git

选项:
  -b, --branch   指定克隆的分支（默认: 仓库默认分支）
  -d, --depth    克隆深度（默认: 1，浅克隆；设为0完整克隆）
  -o, --output   指定输出目录（默认: 当前目录下的仓库名）
  -h, --help     显示帮助信息

示例:
  python clone_github.py facebookresearch/llama
  python clone_github.py https://github.com/facebookresearch/llama
  python clone_github.py facebookresearch/llama -b main -d 0
  python clone_github.py facebookresearch/llama -o ./my_llama
"""
    print(help_text)


if __name__ == "__main__":
    args = sys.argv[1:]

    if not args or "-h" in args or "--help" in args:
        print_help()
        sys.exit(0)

    # 自动识别：如果第一个非选项参数是Release链接，切换到Release下载模式
    # 从 download_release.py 导入下载功能
    release_urls = []
    repo_urls = []

    # 先分离出所有非选项参数
    plain_args = []
    opts = {}
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("-b", "--branch"):
            if i + 1 < len(args):
                opts["branch"] = args[i + 1]
                i += 2
            else:
                print("[错误] -b/--branch 需要指定分支名称")
                sys.exit(1)
        elif arg in ("-d", "--depth"):
            if i + 1 < len(args):
                try:
                    opts["depth"] = int(args[i + 1])
                    i += 2
                except ValueError:
                    print("[错误] -d/--depth 需要指定数字")
                    sys.exit(1)
            else:
                print("[错误] -d/--depth 需要指定深度值")
                sys.exit(1)
        elif arg in ("-o", "--output"):
            if i + 1 < len(args):
                opts["output_dir"] = args[i + 1]
                i += 2
            else:
                print("[错误] -o/--output 需要指定输出目录")
                sys.exit(1)
        else:
            plain_args.append(arg)
            i += 1

    if not plain_args:
        print("[错误] 请指定要处理的GitHub地址")
        print_help()
        sys.exit(1)

    # 自动分类：Release链接 vs 仓库地址
    for arg in plain_args:
        if is_release_url(arg):
            release_urls.append(arg)
        else:
            repo_urls.append(arg)

    success_count = 0
    total_count = len(release_urls) + len(repo_urls)

    # 处理Release下载
    if release_urls:
        from download_release import download_file
        for idx, url in enumerate(release_urls):
            if total_count > 1:
                print(f"\n{'=' * 50}")
                print(f"[信息] [Release] 正在处理第 {idx+1}/{len(release_urls)} 个文件")
                print(f"{'=' * 50}")
            print("[信息] 检测到GitHub Release链接，自动切换到文件下载模式")
            if download_file(
                url,
                output_dir=opts.get("output_dir"),
                use_mirrors=True
            ):
                success_count += 1

    # 处理仓库克隆
    if repo_urls:
        for idx, repo in enumerate(repo_urls):
            if total_count > 1:
                print(f"\n{'=' * 50}")
                print(f"[信息] [仓库克隆] 正在处理第 {idx+1}/{len(repo_urls)} 个仓库")
                print(f"{'=' * 50}")
            if clone_repo(
                repo,
                branch=opts.get("branch"),
                depth=opts.get("depth", 1),
                output_dir=opts.get("output_dir")
            ):
                success_count += 1

    print(f"\n[统计] 成功: {success_count}/{total_count}")
