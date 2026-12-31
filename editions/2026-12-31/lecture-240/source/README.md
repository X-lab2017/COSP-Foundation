# 《开源通识读本》讲读版排版源

本目录重排三篇九章二十七讲专家终审稿。书内页码为 1 至 238，另有封面、题句页。两种打印规格各 240 页。

## 本地构建

在本目录运行以下命令。已验证的环境为 Linux、Python 3.12、PyMuPDF 1.26.6 和 fontTools 4.61.1。

```sh
python3 -m pip install -r requirements.txt
python3 build.py --base-pdf /path/to/开源通识读本_全书精修合订评审稿.pdf
```

中文字体使用 Noto Serif CJK 和 Noto Sans CJK 的 Regular、Bold 四个 TTC 文件，简体中文字体序号为 2。默认读取 `/usr/share/fonts/opentype/noto`，也可用环境变量 `COSP_FONTS` 指定字体目录。封面英文字体随附于 `art/`，许可证见 `art/OFL.txt`。

第二章至第九章的章首图和部分专题共复用 45 处图版。请在仓库外保管 [v1.4](../../../2026-12-30/full-v1.4/) 原始印样。可用 `--base-pdf` 参数或 `COSP_BASE_PDF` 环境变量指向该文件。构建时会校验其 SHA-256。

安装依赖后可全程离线。重建结果写入 `build/`，再次运行会覆盖本目录的构建产物。生成的印样仅供本地使用，请勿提交。

- `开源通识读本_专家终审打印本.pdf`，原开本 185 × 260 毫米。
- `开源通识读本_专家终审_A4双面打印.pdf`，A4 长边翻页，奇偶页交替预留装订位置。

## 校对与维护

每次构建检查排版告警、页数、217 条书签、619 处内部跳转和 271 处外部链接。运行 `python3 build.py --base-pdf /path/to/base.pdf --compare /path/to/originals` 可同时与指定目录下两份同名原件逐页核对文字、书签目标、页签、链接及 96 dpi 渲染结果。PDF 对象编号、字体子集及文件标识可能随环境改变。核对归档文件的字节完整性请使用原件校验值。

- `reader.md` 收录正文和边栏等排版输入。锚点如 `p21` 是稿件单元编号，实际页码见构建后生成的 `logs/map.json`。每段一行，改稿时请保留锚点和分隔符。
- `deep/` 收录导读、九组对读、记录、再论开源、198 条参考文献、循题查阅和分段页数。专题图表的标注和部分固定文字分别在 `sample.py`、`essays.py`、`plates.py` 等版式脚本中。图版由 `plates.py` 裁取母本区域，并按本版更新题注及跳转。
- `style.json` 管理开本和基础参数，`whole.py` 编排全书，`editions.py` 输出两种规格。改动文字长度后请复核图文位置和分页。查看 `logs/compile.log` 与 `logs/final.json` 可定位警告。
- `extras/experiments.html` 是可直接在本地浏览器打开的四组随书试算，对应书内第 78–79、100–101、192–193、216–217 页。可选用 `node extras/verify.cjs` 检验计算逻辑。
