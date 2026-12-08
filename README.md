# AISPEAK.WIKI · 词条数据仓

这个仓库是 <https://aispeak.wiki> 的词条**唯一真源**。站点启动时把这里的词条全量加载进内存，检索不碰数据库；改词条就是改这里。

## 文件结构

仓库根目录下按分类拆成 11 个文件，**文件名不要改**（前缀数字决定加载与展示顺序）：

| 文件 | 分类 key | 分类名 |
| --- | --- | --- |
| `01-arch.jsonl` | `arch` | 架构与编排 |
| `02-stability.jsonl` | `stability` | 稳定性与故障 |
| `03-contract.jsonl` | `contract` | 契约与版本 |
| `04-test.jsonl` | `test` | 测试与证据 |
| `05-trace.jsonl` | `trace` | 链路与流量 |
| `06-boundary.jsonl` | `boundary` | 落地与隔离 |
| `07-idem.jsonl` | `idem` | 幂等与状态 |
| `08-data.jsonl` | `data` | 数据与合规 |
| `09-release.jsonl` | `release` | 发布与变更 |
| `10-observe.jsonl` | `observe` | 可观测与排查 |
| `11-agent.jsonl` | `agent` | Agent 与智能体 |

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
| `u` | 是 | 什么场景下会说 | 一句话，最好带具体场景 |
| `a` | 否 | 别名 / 英文写法 | 字符串数组，检索时和词条名同权 |

写作要求：不写"是指"式的词典腔，不用营销词，不编造出处。解释要能直接念给同事听。

## 怎么改

- **网页后台改**：管理员在 `/admin` 编辑后由 bot 提交 commit，commit message 带操作人和时间。
- **GitHub 直接改**：网页上编辑或本地 `git push` 都行。push 后 GitHub 会打 webhook 到站点，服务端重新拉取并热替换内存里的词条，不需要重启。
- **投稿走 PR**：用户投稿会在本仓库开一个 PR，管理员点 Merge 就是审核通过。

## 校验

`push` 和 PR 都会跑 `.github/workflows/validate.yml`：检查 JSONL 是否合法、必填字段、分类 key、词条重复。校验不过的 PR 不允许合并。