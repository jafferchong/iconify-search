# iconify-search

> 基于 Iconify API 的图标搜索引擎。纯 SVG 输出，零外部渲染依赖。

## 解决什么问题？

AI 生成的内容（网站、PPT、文档）经常使用 emoji 作为图标，这会让成品带有明显的"AI 味"。

**iconify-search** 通过接入 [Iconify](https://iconify.design/) 开源图标库（150,000+ 图标），让 AI 能够引用专业 SVG 图标，而不是用 emoji 凑数。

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
# 搜索图标
python scripts/iconify_cli.py search "rocket" --limit 10

# 获取单个图标 SVG
python scripts/iconify_cli.py get "lucide:rocket"

# 保存为 SVG 文件
python scripts/iconify_cli.py save "mdi:github" -o github.svg --color "#333"

# 批量导出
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

## 作为 AI 技能使用

如果你使用支持 Skill 机制的 AI 平台（如 WorkBuddy），可以将此技能作为设计工作流的依赖：

- **design-taste-frontend** — 前端设计技能，引用 iconify-search 获取专业图标
- **ppt-master** — PPT 生成引擎，引用 iconify-search 为幻灯片添加图标
- **py-ppt-engine** — Python PPT 引擎，引用 iconify-search 生成图标

## License

[MIT](LICENSE)

## 相关链接

- [Iconify 官网](https://iconify.design/)
- [Iconify API 文档](https://docs.iconify.design/api/)
- [图标集浏览](https://icon-sets.iconify.design/)