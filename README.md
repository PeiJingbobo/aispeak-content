# AISPEAK.WIKI · 词条数据仓

这个仓库是 <https://aispeak.wiki> 的词条**唯一真源**。站点启动时把这里的词条全量加载进内存，检索不碰数据库；改词条就是改这里。

## 文件结构

仓库根目录下放两类文件：

| 文件 | 作用 |
| --- | --- |
| `categories.json` | 分类元数据：key、显示名、英文名、一句话说明、图标 |
| `01-arch.jsonl` … `11-agent.jsonl` | 词条，一个分类一个文件，**文件名不要改**（前缀数字决定加载顺序） |

分类的显示名、说明、图标都不写死在站点代码里，全部维护在 `categories.json`：

```json
[
  {"key": "arch", "name": "架构与编排", "en": "ARCHITECTURE", "desc": "边界、端口、契约、装配，以及那些听起来像建筑学的词。", "icon": "Blocks"}
]
```

- **数组顺序就是站点上的展示顺序**，排序不靠文件名。
- `icon` 用 lucide 图标名（如 `Blocks`、`ShieldAlert`、`Bot`）。
- 新增分类：`categories.json` 加一项，再加一个 `12-xxx.jsonl`，push 后站点自动生效 —— 不改代码、不重启。
- 站点会把 `categories.json` 和词条一起缓存在本地，网络不通时按上次的分类展示。
- 词条里的 `c` 必须是 `categories.json` 里的某个 `key`；对不上的词条会被并到第一个分类，`validate.py` 会直接报错。

词条文件与分类 key 的对应关系：

| 文件 | 分类 key |
| --- | --- |
| `01-arch.jsonl` | `arch` |
| `02-stability.jsonl` | `stability` |
| `03-contract.jsonl` | `contract` |
| `04-test.jsonl` | `test` |
| `05-trace.jsonl` | `trace` |
| `06-boundary.jsonl` | `boundary` |
| `07-idem.jsonl` | `idem` |
| `08-data.jsonl` | `data` |
| `09-release.jsonl` | `release` |
| `10-observe.jsonl` | `observe` |
| `11-agent.jsonl` | `agent` |

每个文件是 **JSONL**：一行一个词条，空行会被忽略。

## 词条格式

```json
{"t": "幂等", "c": "idem", "d": "同一个请求执行一次和执行十次，结果一样。", "u": "支付回调重复推送时，先看这个接口是不是幂等。", "a": ["idempotent", "幂等性"]}
```

| 字段 | 必填 | 含义 | 约束 |
| --- | --- | --- | --- |
| `t` | 是 | 词条名 | 全库唯一，2–30 字 |
| `c` | 是 | 分类 key | 必须是上表 11 个 key 之一 |
| `d` | 是 | 大白话释义 | 40–300 字，说清"是什么、解决什么问题" |
| `u` | 否 | 什么场景下会说 | 一句话，最好带具体场景；不写时站点只展示释义 |
| `a` | 否 | 别名 / 英文写法 | 字符串数组，检索时和词条名同权 |

写作要求：不写"是指"式的词典腔，不用营销词，不编造出处。解释要能直接念给同事听。

## 怎么改

- **网页后台改**：管理员在 `/admin` 新增 / 编辑 / 删除词条后，程序会直接 commit 到这里，commit message 形如「更新「幂等」— 后台编辑」。写回失败时后台会报错，本地不会改，避免两边不一致。
- **GitHub 直接改**：网页上编辑或本地 `git push` 都行。push 后 GitHub 会打 webhook 到站点，服务端重新拉取并热替换内存里的词条，不需要重启。
- **投稿走 PR**：用户投稿会在本仓库开一个 PR，管理员点 Merge 就是审核通过。

## 校验

`push` 和 PR 都会跑 `.github/workflows/validate.yml`：检查 `categories.json` 是否合法（key 唯一、字段齐全）、JSONL 是否合法、必填字段、分类 key 是否存在、词条是否重复。校验不过的 PR 不允许合并。

分类 key 的可信来源就是 `categories.json` —— 校验脚本也读它，改分类不用改脚本。