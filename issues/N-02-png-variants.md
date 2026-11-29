# [N-02] EXIF 旋转 / 隔行 / 16bit PNG 处理

**标签**：`enhancement` `l0` `png` `post-MVP`
**来源**：`references/KNOWN-GAPS.md` §4 N-02；评审裁定「实现期迭代、不卡准入」
**状态**：未实现

## 现状

`l0_probe.py` 的 PNG 解码只支持 **8bit、非隔行**，且按文件头/像素原始顺序读取。以下情况目前按能力外处理，不静默吞掉：

- PNG 带 EXIF 旋转标记 → 宽高与视觉方向可能不一致
- 隔行 PNG（Adam7）→ 像素读取顺序不同
- 16bit PNG → 位深超出当前假设

`bit_depth` 字段会如实写入，但不会因此改变清晰度或 alpha 的计算方式。

## 期望

1. 在 `info` 中显式列出这些变体标记，例如 `png_variants: {interlaced, bit_depth, exif_orientation}`。
2. 对超出支持范围的变体，把 `sharpness.level` 置为 `unavailable` 并写明原因，不猜测、不填默认分数。
3. EXIF 旋转不改变原始 `width`/`height`，另列 `display_width`/`display_height`（如需）。

## 验收判据

1. 三类变体样本各能被识别，并在 L0 输出中看到明确标记。
2. 不支持变体的 `sharpness.level=unavailable`，不出现 `ok`/`very_blurry` 等误判。
3. 溟月 7 图与 `trial.json` 逐字段一致，不回归。
4. 66 项既有测试全绿；新增测试另计。

## 边界

- 不引入 PIL/OpenCV；如必须解码 16bit/隔行，须先单独评审依赖方案（对应原裁决 D-06 的否决口径）。
- 不修改图片文件本身。
