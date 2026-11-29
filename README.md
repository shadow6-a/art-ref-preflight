# art-ref-preflight

美术参考图前置预检：在角色 / 道具图送入 3D 生成前，做一次**纯本地、零云端、零第三方解码依赖**的准入检查，产出结构化预检结果、视图计划和人工复核清单。

> 定位：**判断参考图是否合规、还缺什么**，不是图像理解模型，也不是 3D 生成器。

## 能做什么

| 层 | 能力 | 说明 |
|---|---|---|
| L0 | 本地预检 | 格式 / 尺寸 / 字节 / 通道 / bit 深度 / 四项门槛；alpha 分布；内部洞（连通域面积法）；WebP alpha 包内独立探测；清晰度仅 PNG 置位 |
| L1 | 视图计划 | 仅从**文件名关键词**给出低置信提示；`prefer_fullbody_front` 计划态优先级；`--views` 人工勾选槽位；缺视图清单 |
| L3 | 人工清单 | 6 类触发项，只消费 L0/L1 结果，交给人工目视复核 |
| 入口 | 调度组装 | stdout 单 JSON、stderr 日志、退出码 0/1/2；只组装，不执行下游 |

## 明确不做

- 3D 生成 / GLB 产出、语义分割、自动部件命名、风格迁移
- 姿态规范化 / pose-gen、VLM 真机、任何云端调用或积分消耗
- 视觉视图分类、侧背结构推断（L1 只读文件名）
- L2 `part-hints` 连通块（来自下游 GLB，不在本包）

所有输出恒为 `verification=unverified`，不得当作自动判定结论。

## 安装

Skill 包体随版本发布单独分发，不在本仓库内；本仓库为开源物料区（文档 / 示例 / issue 索引）。

解压到 Workbuddy 用户级 skills 目录：

```text
~/.workbuddy/skills/art-ref-preflight/          # Windows 为 C:\Users\<用户名>\.workbuddy\skills\art-ref-preflight\
```

目录结构：

```text
art-ref-preflight/
├── SKILL.md                     Skill 声明与状态
├── scripts/
│   ├── workbuddy_art_preflight.py   统一入口
│   ├── l0_probe.py                  L0 预检核心
│   ├── l1_plan.py                   L1 视图计划
│   ├── checklist.py                 L3 人工清单
│   ├── config.py                    配置注册
│   └── _skeleton.py                 异常桩
├── references/                  契约 / 字段 / 缺口 / 接入
├── tests/                       70 项测试（含凭证扫描）
└── evidence/                    溟月 7 图实测证据
```

## 快速开始

```bash
python scripts/workbuddy_art_preflight.py \
  --image "E:/refs/01_standing_back.jpg" \
  --image "E:/refs/05_fullbody_front.png" \
  --views front,back,side,detail
```

单图最小调用：

```bash
python scripts/l0_probe.py "E:/refs/05_fullbody_front.png"
python scripts/l1_plan.py  "E:/refs/05_fullbody_front.png"
python scripts/checklist.py --l0-json evidence/l0_probe_anchors.json \
                            --l1-json evidence/l1_plan_anchors.json
```

更多可运行示例见 [`examples/`](examples/README.md)。

## 输出契约

入口 stdout 为单个 JSON，8 个顶层字段：

| 字段 | 含义 |
|---|---|
| `kind` | 恒 `art_ref_preflight` |
| `verification` | 恒 `unverified` |
| `scope` | `calls_downstream=false`、`generates_3d=false`、`pose_gen=disabled`、`l2_part_hints=not_in_scope` |
| `preflight` | L0 结果（逐图） |
| `view_plan` | L1 计划（逐图 + 汇总） |
| `human_checklist` | L3 清单（逐图 + 全局） |
| `downstream_command` | 给下游 hy-3d 的建议串，本包**不执行** |
| `exit_code` | 0=PASS/WARN，1=FAIL，2=输入/环境错误（下游 3 映射为 1 并保留原值） |

完整字段与引用链路见 skill 内 `references/CALL-CONTRACT.md`、`references/FIELD-DICT.md`、`references/WORKBUDDY-INTEGRATION.md`。

## 测试

```bash
python tests/test_skeleton.py         # 4
python tests/test_l0_probe.py         # 13
python tests/test_l1_plan.py          # 18
python tests/test_checklist.py        # 15
python tests/test_workbuddy_entry.py  # 16
python tests/test_credential_scan.py  # 4（凭证扫描器）
```

合计 **70 项**，全部通过；`verification=unverified` 不因测试通过而改变。

包完整性校验（主线目录 `verify_package.py`）：

```bash
python verify_package.py             # 解压 + 哈希 + 包内入口回归 + trial 复现
python verify_package.py --no-regression
```

## 已知缺口

O-05、N-01、N-02、N-03 为实现期后置项，已逐条登记为本地 issue（见 [`issues/`](issues/README.md)），不阻塞当前版本使用。完整能力边界与诚实降级记录见 skill 内 `references/KNOWN-GAPS.md`。

## 密钥与计费

本 Skill **不内置、不携带、不自动取用开发者的任何 API 凭证**。

| 项 | 约定 |
|---|---|
| 凭证来源 | 仅使用者本地环境变量：`H3D_SECRET_ID` / `H3D_SECRET_KEY` / `H3D_TRIPO_API_KEY` / `H3D_MESHY_API_KEY` |
| 缺失行为 | 返回 `missing_credential`，**不 fallback 到任何共享账号** |
| 共享额度 | 无。包内不含账号、不含默认额度 |
| 账单归属 | 云端调用计入使用者本人平台账号 |
| 本包自身 | 不联网、不扣费；`scope.calls_downstream=false` |

打包脚本内置凭证扫描（`scripts/credential_scan.py`）：命中 `.env` / 配置文件 / AK / token 即终止打包。

## 版本与校验

| 项 | 值 |
|---|---|
| 交付形态 | flat 包（根目录直接 `manifest.yaml` / `SKILL.md` / `SHA256SUMS.txt`，无外层 wrapper） |
| 条目 | 27 条目 / 26 文件，73,286 B |
| SHA256 | `240bd2936ff8b8bd3fd9fd3d3e16b3d4f1caa3a0fa02a4fa4103d8deb6340a1b` |
| 运行时依赖 | 仅 Python 标准库（`>=3.9`） |

包体随版本单独分发，本仓库不含二进制；校验值以上表为准。

## 许可

MIT — 见 [LICENSE](LICENSE)。
