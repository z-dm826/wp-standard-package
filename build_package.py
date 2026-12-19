#!/usr/bin/env python3
"""组标准插件包:从 wp.org 拉 8 插件 + Blocksy 主题最新版,子主题由本仓
blocksy-child/ 源文件现打 zip,产出 dist/standard-package.tar.gz + manifest.json。

基线(2026-12-13 定版,2026-12-19 更新):CF7+Flamingo 已退役,由 WP Inquiry
Chatbot 替代;chatbot 是自研插件、不在 wp.org,走它自己的 Gitea 更新通道
(wpi_update_token),不进本包、不公开发布。

用法:
  build_package.py            # 组包(版本与 latest release 相同也照组)
  build_package.py --check    # 只查 wp.org 最新版 vs 已发布 manifest,有差异才 exit 10

manifest 格式与面板 fork_plugin_package.py 的一致:
  {"built_at": "...", "items": [{"slug","kind","version","file"}, ...]}
"""
import datetime
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import urllib.request
import zipfile

PLUGINS = [
    "blocksy-companion", "secure-custom-fields",
    "fluent-smtp", "wp-seopress", "admin-site-enhancements", "redis-cache",
    "complianz-gdpr", "insert-headers-and-footers",
]
THEMES = ["blocksy"]
ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
UA = {"User-Agent": "wp-standard-package-ci"}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def plugin_info(slug):
    d = json.loads(fetch("https://api.wordpress.org/plugins/info/1.2/?action=plugin_information&request[slug]=" + slug))
    return d["version"], d["download_link"]


def theme_info(slug):
    d = json.loads(fetch("https://api.wordpress.org/themes/info/1.2/?action=theme_information&request[slug]=" + slug))
    return d["version"], d["download_link"]


def latest_versions():
    out = {}
    for s in PLUGINS:
        out[s] = plugin_info(s)[0]
    for s in THEMES:
        out[s] = theme_info(s)[0]
    return out


def child_version():
    for line in open(os.path.join(ROOT, "blocksy-child", "style.css"), encoding="utf-8"):
        if line.strip().lower().startswith("version:"):
            return line.split(":", 1)[1].strip()
    return "1.0.0"


def published_versions():
    """读已发布 latest release 的 manifest.json(经 gh),没有返回 None。"""
    try:
        r = subprocess.run(
            ["gh", "release", "download", "--pattern", "manifest.json",
             "--dir", "/tmp/pubman", "--clobber"],
            capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return None
        d = json.load(open("/tmp/pubman/manifest.json"))
        return {i["slug"]: i["version"] for i in d["items"] if i["slug"] != "blocksy-child"}
    except Exception:
        return None


def build():
    os.makedirs(DIST, exist_ok=True)
    items, blobs = [], {}
    for slug in PLUGINS:
        ver, link = plugin_info(slug)
        blobs[slug + ".zip"] = fetch(link)
        items.append({"slug": slug, "kind": "plugin", "version": ver, "file": slug + ".zip"})
        print("plugin", slug, ver, flush=True)
    for slug in THEMES:
        ver, link = theme_info(slug)
        blobs[slug + ".zip"] = fetch(link)
        items.append({"slug": slug, "kind": "theme", "version": ver, "file": slug + ".zip"})
        print("theme", slug, ver, flush=True)
    # 子主题:本仓 blocksy-child/ 源现打
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(os.path.join(ROOT, "blocksy-child"))):
            z.write(os.path.join(ROOT, "blocksy-child", fn), "blocksy-child/" + fn)
    blobs["blocksy-child.zip"] = buf.getvalue()
    items.append({"slug": "blocksy-child", "kind": "theme", "version": child_version(),
                  "file": "blocksy-child.zip"})
    manifest = {"built_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "items": items}
    blobs["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=1).encode()
    tar_path = os.path.join(DIST, "standard-package.tar.gz")
    with tarfile.open(tar_path, "w:gz") as t:
        for name, data in sorted(blobs.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    sha = hashlib.sha256(open(tar_path, "rb").read()).hexdigest()
    open(os.path.join(DIST, "SHA256SUMS"), "w").write(sha + "  standard-package.tar.gz\n")
    open(os.path.join(DIST, "manifest.json"), "wb").write(blobs["manifest.json"])
    print("built", tar_path, sha)
    return manifest


if __name__ == "__main__":
    if "--check" in sys.argv:
        cur = latest_versions()
        pub = published_versions()
        print("wp.org latest:", json.dumps(cur, sort_keys=True))
        print("published    :", json.dumps(pub, sort_keys=True) if pub else None)
        if pub is not None and all(pub.get(k) == v for k, v in cur.items()):
            print("NOCHANGE")
            sys.exit(0)
        print("CHANGED")
        sys.exit(10)
    build()
