# 评审与数据契约

## 一、输出目录与不可变底稿

每轮使用独立目录，例如：

```text
review/<date>-<scope>-<baseline-version>/
├── diagnostic.md
├── changes.json
└── output/
    ├── review.md
    ├── changes.md
    ├── context-review.md
    ├── applied-changes.json
    └── qa.json
```

底稿保存在输出目录之外。开始和结束分别核对底稿哈希。不得把 `review.md` 写回底稿路径；不得在生成清稿后手工补句而不更新台账。

`diagnostic.md` 至少写明：唯一底稿及版本、读者和验收边界、全书结构判断、逐章处理结论、零修改章节、格式与文字修改的分账原则、待核事项。

## 二、`changes.json` 架构

文件为 JSON 数组。空数组合法，表示本轮没有值得保留的修改。每项结构如下：

```json
{
  "id": "E001",
  "kind": "prose",
  "chapter": "第三章",
  "page": "38",
  "before": "底稿中恰好出现一次的原文。",
  "after": "准备提交评审的改文。",
  "reason": "说明消除了什么具体阅读困难。"
}
```

### 必填字段

| 字段 | 约束 |
| --- | --- |
| `id` | 本数组内唯一的非空字符串。建议使用 E 表示文字、N 表示导航、F 表示格式。 |
| `kind` | 只能是 `carryover`、`prose`、`navigation`、`format`。 |
| `chapter` | 可供作者辨认的卷首、章、篇或附录名称。 |
| `page` | 原稿页码或稳定位置标识；字符串或数字均可。 |
| `before` | 非空，且必须在唯一底稿中恰好命中一次。 |
| `after` | 改文；删除原文时可为空字符串。 |
| `reason` | 非空，写具体阅读收益或修复依据，不写空泛评价。 |

`before` 与 `after` 不得相同。每项先在底稿中预检唯一性，再按数组顺序应用；若前一项破坏后一项的定位，脚本会停止。不要用模糊正则替代原文精确匹配。

### 四类分账

- `carryover`：此前评审已经认可、本轮沿用的文字建议。
- `prose`：本轮作者文字精修。
- `navigation`：索引、页码、交叉参考和内部链接。
- `format`：提取硬换行、控制字符、兼容字等文字层修复。

格式修复和导航修复不能计入“正文润色成果”。前期建议与本轮新建议也应分开报告。

## 三、生成清洁稿和评审稿

从技能目录运行：

```bash
python scripts/apply_changes.py \
  --source /absolute/path/baseline.md \
  --changes /absolute/path/changes.json \
  --output-dir /absolute/path/new-output \
  --expected-sha256 <baseline-sha256>
```

`--expected-sha256` 可选但整本精修应提供。哈希按底稿文件字节计算。

脚本生成：

- `review.md`：应用全部台账项后的清洁稿。
- `changes.md`：带“□ 保留　□ 撤回　□ 再改”的逐项对照。
- `context-review.md`：每项改段及前后各两个文本块；较短上下文按实际可用块输出。
- `applied-changes.json`：实际应用的台账副本。
- `qa.json`：机器检查结果。

脚本采用精确替换，不自动修换行、不统一 Unicode、不改标题、不更新元数据。上述额外工作若有必要，应作为明确的台账项或独立构建步骤处理。

## 四、独立复核

```bash
python scripts/check_review.py \
  --baseline /absolute/path/baseline.md \
  --review /absolute/path/new-output/review.md \
  --changes /absolute/path/changes.json \
  --output /absolute/path/new-output/qa-checked.json
```

复核内容包括：

1. 底稿和清稿的 SHA-256。
2. 每项 `before` 在底稿中的唯一命中。
3. 由底稿和台账重建的文字与清稿逐字一致。
4. HTML 锚点和 Markdown 标题序列不变。
5. 内部链接目标存在。
6. 清稿没有引入底稿之外的控制字符或可疑兼容字。

零修改章节和修改质量需要编辑判断，脚本不能自动推断。

## 五、PDF 检查

增加 PDF 参数：

```bash
python scripts/check_review.py \
  --baseline /absolute/path/baseline.md \
  --review /absolute/path/new-output/review.md \
  --changes /absolute/path/changes.json \
  --pdf /absolute/path/new-output/review.pdf \
  --output /absolute/path/new-output/qa-checked.json
```

若 PDF 每页带固定页眉页脚，可重复传入 `--pdf-strip-regex` 删除已知文字。正则只用于校验时排除页眉页脚，不会修改 PDF。

PDF 检查包括页数、空白页、内容行缺失、行首禁区标点、裸露 Markdown 标记及可解析的内部跳转。复杂表格的 PDF 提取顺序可能不同，缺失报告必须回看实际页面，不能为通过校验而删改正文。

逐页渲染、字体、图像、溢出、遮挡、孤行和版面观感仍按 `kimi-pdf:kimi-pdf` 的流程人工检查。`pdf_visual_review` 在脚本结果中始终标为 `required_manual`，不得自动写成已通过。

## 六、作者评审与重建

`changes.md` 是审阅界面，不是第二份需要手工同步的清稿。

- **保留**：该项不动。
- **撤回**：从台账删除该项。
- **再改**：保留 `id`，修改 `after`，必要时补充 `reason`。

完成评审后，从同一原底稿重新运行生成与复核脚本。若作者要求改变底稿版本，应重新确认版本和哈希，并把此前结论作为参考，不能直接假定旧 `before` 仍能唯一命中。

## 七、QA 解读与停止条件

脚本的退出码为 0 仅表示机器契约通过。出现以下任一情况必须停止交付：

- 底稿哈希不符，或底稿与输出路径相同。
- 修改编号重复、原文零命中或多次命中、前后修改相互破坏定位。
- 清稿不能由底稿与台账精确重建。
- 页标、锚点或标题顺序被意外改变。
- 内部链接缺失、引入异常字符或 PDF 内容不完整。
- 实际未完成逐页视觉检查，却准备声称 PDF 已验收。

机器检查不能证明事实、引语、数字和因果已经核实，也不能替代作者对语言分寸的最终判断。最终报告须同时列出通过项、人工检查项和未覆盖范围。
