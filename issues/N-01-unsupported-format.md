# [N-01] 非支持格式的专门识别

**标签**：`enhancement` `l0` `post-MVP`
**来源**：`references/KNOWN-GAPS.md` §4 N-01；评审裁定「实现期迭代、不卡准入」
**状态**：未实现

## 现状

L0 对格式只做门槛判断：`format_supported=false` 时阻断，并写一条人工提示。没有专门的识别分支，也没有把"扩展名与文件头不一致""未知容器""损坏文件"区分开来。

当前 `info.format` 来自 `imageinfo.py` 的文件头探测（隔离加载，不 import 包 `__init__`）。

## 期望

增加专门的格式识别结果，至少区分：

| 情况 | 建议字段值 | 处理 |
|---|---|---|
| 支持且可读 | `format_supported=true` | 继续 L0 |
| 已知但不支持（如 BMP/TIFF） | `format_supported=false`, `reason=unsupported_format` | 阻断 + 人工提示 |
| 扩展名与文件头不一致 | `format_supported=false`, `reason=header_mismatch` | 阻断 + 人工提示 |
| 文件损坏 / 无法解析 | `format_supported=false`, `reason=corrupt` | `exit 2` 输入错误 |

## 验收判据

1. 三类不支持样本各产出对应 `reason`，不静默归为同一类。
2. 溟月 7 图读数与 `trial.json` 逐字段一致，不回归。
3. `exit 2` 只用于真正的输入/环境错误，不用于"格式不支持"。
4. 66 项既有测试全绿；新增测试另计。

## 边界

- 不引入 PIL/OpenCV 等解码依赖；沿用 `imageinfo.py` 的轻量探测。
- 不自动转换格式、不写回图片。
