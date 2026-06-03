---
name: iconify-search
description: >
  Iconify 图标搜索与导出技能。通过 Iconify API 搜索 150k+ 开源图标，
  支持按关键词搜索、按集合浏览、自定义颜色/尺寸、导出纯 SVG 文件。
  触发词：图标搜索、找图标、icon、Iconify、SVG图标、图标导出。
license: MIT
---

# Iconify Icon Search v1.0

> 基于 Iconify API 的图标搜索引擎。纯 SVG 输出，零外部渲染依赖。

## 核心命令

| 命令 | 参数 | 说明 |
|------|------|------|
| `search <kw>` | `--limit N --prefix lucide` | 按关键词搜索图标 |
| `collections` | — | 列出所有图标集 |
| `get <name>` | `--color #333 --size 48` | 获取 SVG 到终端 |
| `save <name>` | `-o path --color #333 --size 48` | 保存 SVG 到文件 |
| `batch <name1,name2>` | `-d outdir` | 批量导出 |
| `cache` | `--clear` | 缓存管理 |

## 快速开始

```bash
python scripts/iconify_cli.py search "rocket" --limit 10
python scripts/iconify_cli.py get "lucide:rocket"
python scripts/iconify_cli.py save "mdi:github" -o github.svg --color "#333"
python scripts/iconify_cli.py batch "lucide:home,lucide:settings" -d ./icons
```

## Python API

```python
from scripts.iconify_client import IconifyClient
client = IconifyClient()

# 搜索
for r in client.search("chart", limit=20):
    print(f"{r['full_name']} — {r['collection_name']}")

# SVG 字符串
svg = client.fetch_svg("lucide:home", color="#0057FF", width=48, height=48)

# 保存文件
client.save_svg("lucide:settings", "output.svg", color="#FF6600")

# 批量导出
client.save_batch(["lucide:home","mdi:github"], "./icons", color="#333")

# 集合列表
for c in client.list_collections()[:10]:
    print(f"{c['prefix']} | {c['name']} | {c['total']} icons")

# 缓存
client.cache_stats()
```

## 热门图标集

| 前缀 | 图标数 | 特点 |
|------|--------|------|
| `lucide` | ~1500 | 现代简洁，默认 |
| `mdi` | ~7400 | Material Design |
| `tabler` | ~4800 | 线性细节 |
| `bi` | ~2000 | Bootstrap |
| `carbon` | ~2200 | IBM 企业级 |
| `ph` | ~7500 | 六种粗细 |
| `ri` | ~2800 | Remix 中文友好 |
| `material-symbols` | ~15400 | Google 最新 |

## 依赖

零外部依赖，仅 Python 3.8+ 标准库。

## 缓存

默认: `~/.iconify/cache/`  
环境变量: `ICONIFY_CACHE_DIR`
