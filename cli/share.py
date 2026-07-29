#!/usr/bin/env python3
"""Share Agent CLI：浏览 / 拉取 / star 社区工具。

用法：
    python3 cli/share.py list
    python3 cli/share.py pull <name> [--mirror <prefix>]
    python3 cli/share.py star <name> | --all

仅依赖 Python 标准库；star 功能需要已登录的 gh CLI。
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = REPO_ROOT / "registry" / "tools.json"
WORKSPACE = REPO_ROOT / "workspace"
USER_CONFIG_PATH = Path.home() / ".share_agent.json"


def load_registry():
    with open(REGISTRY_PATH, encoding="utf-8") as f:
        return json.load(f)["tools"]


def load_user_config():
    if USER_CONFIG_PATH.exists():
        try:
            return json.loads(USER_CONFIG_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"警告：{USER_CONFIG_PATH} 不是合法 JSON，已忽略", file=sys.stderr)
    return {}


def find_tool(tools, name):
    for tool in tools:
        if tool["name"] == name:
            return tool
    print(f"未找到工具 “{name}”，可用 list 查看全部工具", file=sys.stderr)
    sys.exit(1)


def repo_owner_and_name(repo_url):
    path = urlparse(repo_url).path.strip("/")
    if path.endswith(".git"):
        path = path[: -len(".git")]
    parts = path.split("/")
    if len(parts) < 2:
        return None
    return parts[0], parts[1]


def cmd_list(args):
    tools = load_registry()
    if not tools:
        print("注册表为空，欢迎成为第一个贡献者！")
        return
    width = max(len(t["name"]) for t in tools)
    for tool in tools:
        kind = "内置" if tool["type"] == "builtin" else "外部"
        print(f"{tool['name']:<{width}}  [{kind}] @{tool['author']}  {tool['description']}")


def cmd_pull(args):
    tool = find_tool(load_registry(), args.name)

    if tool["type"] == "builtin":
        print(f"“{tool['name']}” 是内置组件，代码就在本仓库：{tool['path']}/")
        print(f"使用说明见 {tool['path']}/README.md")
        return

    mirror = args.mirror or load_user_config().get("mirror", "")
    repo_url = tool["repo"]
    clone_url = mirror.rstrip("/") + "/" + repo_url if mirror else repo_url

    dest = WORKSPACE / tool["name"]
    if dest.exists():
        print(f"{dest} 已存在，执行 git pull 更新……")
        subprocess.run(["git", "-C", str(dest), "pull", "--ff-only"], check=True)
        return

    WORKSPACE.mkdir(exist_ok=True)
    print(f"clone {clone_url} -> {dest}")
    subprocess.run(["git", "clone", clone_url, str(dest)], check=True)
    print(f"完成。使用说明见 {dest}/README.md")


def star_repo(repo_url):
    parsed = repo_owner_and_name(repo_url)
    if not parsed:
        print(f"无法解析仓库地址：{repo_url}", file=sys.stderr)
        return False
    owner, name = parsed
    result = subprocess.run(
        ["gh", "api", "-X", "PUT", f"/user/starred/{owner}/{name}"],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        print(f"⭐ 已 star {owner}/{name}")
        return True
    print(f"star {owner}/{name} 失败：{result.stderr.strip()}", file=sys.stderr)
    return False


def cmd_star(args):
    if shutil.which("gh") is None:
        print("star 功能需要 GitHub CLI（gh）：https://cli.github.com，安装后运行 gh auth login", file=sys.stderr)
        sys.exit(1)

    tools = load_registry()
    if args.all:
        targets = [t for t in tools if t.get("repo")]
        if not targets:
            print("注册表中还没有外部仓库可以 star")
            return
    else:
        if not args.name:
            print("请指定工具名，或用 --all 给所有贡献者点 star", file=sys.stderr)
            sys.exit(1)
        tool = find_tool(tools, args.name)
        if not tool.get("repo"):
            print(f"“{tool['name']}” 是内置组件，没有独立仓库；star 本平台仓库即可", file=sys.stderr)
            sys.exit(1)
        targets = [tool]

    ok = sum(star_repo(t["repo"]) for t in targets)
    print(f"完成：{ok}/{len(targets)} 个仓库已 star")


def main():
    parser = argparse.ArgumentParser(prog="share", description="Share Agent 社区工具 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="列出注册表中的所有工具").set_defaults(func=cmd_list)

    p_pull = sub.add_parser("pull", help="拉取一个工具到 workspace/")
    p_pull.add_argument("name", help="工具名")
    p_pull.add_argument("--mirror", help="镜像前缀，如 https://ghproxy.com/")
    p_pull.set_defaults(func=cmd_pull)

    p_star = sub.add_parser("star", help="给贡献者的仓库点 star（需要 gh CLI）")
    p_star.add_argument("name", nargs="?", help="工具名")
    p_star.add_argument("--all", action="store_true", help="star 所有外部仓库")
    p_star.set_defaults(func=cmd_star)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
