# 开源通识读本（讲读版）　专家终审稿

**开源的价值、战略与产业实践**　·　China’s Open Source Primer

三篇九章二十七讲　·　240 页　·　2026 年 12 月 31 日归档

<a href="full.md"><img src="cover.png" alt="开源通识读本专家终审稿封面，一木成林" width="205" align="right"></a>

## 阅读与校订

- [逐页全文](full.md)　按原开本的印刷页码查找文字。
- [版本清单](edition.json)　列出章、讲、对读、结论、仓内文件与仓外印样的校验值。
- [重建排版](source/README.md)　可编辑源稿、版式脚本、图版和随书试算。

PDF 印样与原件分卷在仓库外管理。原开本和 A4 双面打印本各 240 页，内容与分页相同。封面、题句页之后，书内页码从前言第 1 页排至循题查阅第 238 页。评审请注明版名、书内页码和原句。

<br clear="right">

## 从目录进入全文

[题句](full.md#title)　·　[前言](full.md#p1)　·　[写给读者](full.md#p5)　·　[全书目录](full.md#p6)　·　[从开源看创新](full.md#p8)　·　[九章对读](full.md#p9)

[第一篇　国家战略](full.md#p10)　·　[第二篇　企业与产业](full.md#p81)　·　[第三篇　中国实践与共同治理](full.md#p143)

| 章与起页 | 三讲起页 | 对读 | 结论 |
| --- | --- | --- | --- |
| [第一章　开源让更多人有能力自主创新](full.md#p12)　12 | [13](full.md#p13) · [20](full.md#p20) · [26](full.md#p26) | [同一项研究，可以写出两部历史](full.md#p32)　32—33 | [34](full.md#p34) |
| [第二章　开源支撑自主可控的产业技术体系](full.md#p35)　35 | [36](full.md#p36) · [41](full.md#p41) · [48](full.md#p48) | [备用的本领，平常由谁养着](full.md#p54)　54—55 | [56](full.md#p56) |
| [第三章　参与全球开源增强中国的国际竞争力](full.md#p57)　57 | [58](full.md#p58) · [63](full.md#p63) · [68](full.md#p68) | [两张相同的排行榜，两个不同的世界](full.md#p78)　78—79 | [80](full.md#p80) |
| [第四章　深耕开源生态构筑企业技术自主权](full.md#p83)　83 | [84](full.md#p84) · [89](full.md#p89) · [95](full.md#p95) | [明年还要改，今天值得多花多少工夫](full.md#p100)　100—101 | [102](full.md#p102) |
| [第五章　开源做大生态，企业凭专长兑现价值](full.md#p103)　103 | [104](full.md#p104) · [109](full.md#p109) · [114](full.md#p114) | [一份软件值多少钱，先看问的是谁](full.md#p120)　120—121 | [122](full.md#p122) |
| [第六章　融入开源锻造企业自主创新能力](full.md#p123)　123 | [124](full.md#p124) · [129](full.md#p129) · [135](full.md#p135) | [一句话在两套软件之间丢了](full.md#p140)　140—141 | [142](full.md#p142) |
| [第七章　开放原子以共同规则凝聚跨企业互信](full.md#p145)　145 | [146](full.md#p146) · [151](full.md#p151) · [160](full.md#p160) | [一次没有被采纳的提议](full.md#p168)　168—169 | [170](full.md#p170) |
| [第八章　开放原子牵引开源成果走向规模应用](full.md#p171)　171 | [172](full.md#p172) · [178](full.md#p178) · [185](full.md#p185) | [两地都占优，合起来怎么落后了？](full.md#p192)　192—193 | [194](full.md#p194) |
| [第九章　开放原子以专业运营护航开源生态基业长青](full.md#p195)　195 | [196](full.md#p196) · [201](full.md#p201) · [208](full.md#p208) | [毕业以后，去哪里找一名学生](full.md#p216)　216—217 | [218](full.md#p218) |

[再论开源](full.md#p219)　·　[结语](full.md#p225)　·　[参考文献](full.md#p226)　·　[概念与学理](full.md#p235)　·　[循题查阅](full.md#p238)

[随书试算](source/extras/experiments.html)下载后可在浏览器本地打开。四组试算分别对应第 78—79、100—101、192—193、216—217 页。

## 本地重排与复核

[排版源工程](source/)复用[前一版 v1.4](../../2026-12-30/full-v1.4/README.md)的 45 处图版。重排时请按[构建说明](source/README.md)指定仓库外的 v1.4 原始印样。原开本为 185 × 260 毫米。A4 双面打印请选择实际大小、长边翻转，封面计入第一页，整本 120 张。

[逐页全文](full.md)保留 240 个页锚点、113 则概念与学理边栏和 198 条参考文献。重新转录时使用原开本与 PyMuPDF 1.26.6。

```sh
python3 extract.py /path/to/开源通识读本_专家终审打印本.pdf check.md
```

[版本清单](edition.json)的 `files` 记录仓内文件，`archive` 记录仓外原件及其校验信息。如另存了原始分卷，可用 `python3 restore.py --parts-dir /path/to/parts --check --all` 一并核验。本地重排会改变文件标识，请按页核对文字、书签、链接和画面。

[讲读版首页](../../../README.md)　·　[两版定位与联动修订](../../../docs/constitution.md#讲读版与研读版)　·　[研读版工作本](https://github.com/will-ww/COSP-Book/blob/main/book/current/workbook.md)
