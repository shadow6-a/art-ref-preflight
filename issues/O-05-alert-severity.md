# [O-05] 告警分级与退出码对齐

**标签**：`enhancement` `exit-code` `post-MVP`
**来源**：`references/KNOWN-GAPS.md` §4 O-05；评审裁定「实现期迭代、不卡准入」
**状态**：未实现

## 现状

统一入口退出码只有三档：`0=PASS/WARN`、`1=FAIL`、`2=输入/环境错误`。其中：

- 门槛类失败（格式/尺寸/字节）→ `exit 1`，属阻断
- 清晰度 `unavailable` / `not_applicable`、视图缺失（如溟月 `missing=['side']`）→ 只写入 L3 人工清单，`exit 0`

也就是说，**软警告与完全合规的输出共用同一个 exit 0**，下游无法仅凭退出码区分"要补图"和"可以直接用"。

## 期望

在不改变三档退出码契约的前提下，引入显式告警分级字段，例如：

- `alerts: [{level, code, detail, image}]`
- `alert_summary: {blocking, warning, info}`

分级建议：

| 级别 | 触发 | 对退出码影响 |
|---|---|---|
| `blocking` | 四项门槛失败 | 维持 `exit 1` |
| `warning` | 清晰度 `unavailable`、内部洞 ≥0.05、缺视图 | 仍 `exit 0`，但字段可见 |
| `info` | 纯色/渐变 `not_applicable`、C6 文字水印人工提示 | `exit 0` |

## 验收判据

1. 溟月 7 图入口输出含 `alerts` 与 `alert_summary`，`missing=['side']` 至少产生 1 条 `warning`。
2. 门槛失败样本仍 `exit 1`，且 `alerts` 含 `blocking`。
3. 既有 8 个顶层字段与 `verification=unverified` 不变；退出码 0/1/2 与下游 3→1 映射不变。
4. 66 项既有测试全绿；新增测试另计。

## 边界

- 不引入新依赖、不调用云端、不改冻结对象。
- 不把软警告升级为自动 FAIL（评审口径：软警告不自动判失败）。
