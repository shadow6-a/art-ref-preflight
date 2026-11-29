# 后置缺口 issue 索引

从 `references/KNOWN-GAPS.md` §4「后置项」同步而来。这 4 项在评审阶段被统一裁定为**实现期迭代、不卡准入**，当前版本可用，但能力有边界。

| issue | 标题 | 缺口 | 优先级 |
|---|---|---|---|
| [O-05](O-05-alert-severity.md) | 告警分级与退出码对齐 | 清晰度/视图缺失只软提示，不分级、不影响退出码 | 中 |
| [N-01](N-01-unsupported-format.md) | 非支持格式专门识别 | 仅按 `format_supported=false` 阻断，无专门分支 | 中 |
| [N-02](N-02-png-variants.md) | EXIF / 隔行 / 16bit PNG 处理 | PNG 解码仅支持 8bit 非隔行 | 中 |
| [N-03](N-03-text-watermark.md) | 文字 / 水印检测 | 无检测能力，L3 恒人工提示 | 低 |

## 纪律

- 均为**本地 issue 文档**，未操作真实 GitHub 仓库。
- 每项都标注了当前处理与验收判据，避免"开了 issue 却不知道做完标准"。
- 修改这些能力时须遵守红线：不引入 PIL/OpenCV、不调用云端、不改冻结对象、`verification=unverified` 不变。
- 实施后须保持 66 项既有测试全绿，新增测试另计。
