# 示例脚本

零第三方依赖，只用 Python 标准库；全部通过**子进程调用 skill 的统一入口**，不 import 业务模块、不调用云端。

| 脚本 | 用途 |
|---|---|
| `single_image.py` | 单图预检，打印 L0 门槛、清晰度、alpha、缺视图与人工清单条数 |
| `batch_report.py` | 多图批量预检，输出 CSV 摘要（可直接投递给人工复核） |

## 前置

默认读取用户级 skill 目录：

```text
~/.workbuddy/skills/art-ref-preflight/          # Windows 为 C:\Users\<用户名>\.workbuddy\skills\art-ref-preflight\
```

可用环境变量覆盖（便于多机/多版本）：

```bash
export ART_REF_SKILL_DIR="D:/skills/art-ref-preflight"
```

## 运行

```bash
python examples/single_image.py "E:/refs/05_fullbody_front.png"
python examples/batch_report.py "E:/refs/*.jpg" "E:/refs/*.png" --out report.csv
```

Windows 下 glob 展开由脚本内部完成，直接传目录也可：

```bash
python examples/batch_report.py "E:/refs" --out report.csv
```

两个脚本均支持 `--help`；退出码沿用入口 0/1/2。

## 注意

- 示例只读取入口 stdout 的 JSON，不解析 `downstream_command`、不执行下游。
- 输出恒为 `verification=unverified`，示例不会把它改写成"已验证"。
- 视图字段仅文件名启发式，示例打印时标注为 `hint`，不称为视图分类。
