# 期刊投稿与转投实战案例

## 正例：从通用期刊转投应用期刊（ESWA）的全流程闭环

原稿被信息类期刊桌拒后转投 *Expert Systems with Applications*（ESWA）。实时抓取官方 Guide for Authors 发现四处关键缺口：(1) 旧稿 GenAI 声明沿用已过期标题 `in the writing process` 且缺第二句责任声明；(2) 图件位于三级子目录，Editorial Manager LaTeX 编译会报错；(3) 54 篇文献仅 5 篇有 DOI 且 0 篇引用 ESWA；(4) 叙事偏纯表征学习，缺少 ESWA 强调的智能系统工程动机与实用设计指南。

修正动作：新建版本目录并将 32 张图单层平铺，通过硬链接在 `Release/` 分出 `latex-source/`（5 文件）与 `main-figures/`（11 主图）；补齐 57/58 DOI 与 4 篇核验 ESWA 文献；在 0 改动实测数据的前提下升级标题、摘要、RQ1–RQ3 与 5 条 Practical Guidelines；执行源码 + PDF 元数据 + 解压流 + 32 张图 PDF 四层匿名扫描 0 泄露；单独生成 1 页 `orcid-information.pdf` 通过 EM 隐蔽必填校验；系统 Build PDF 一次成功。

## 正例：系统表单高危误点拦截

上传与问卷阶段通过逐屏截图核验，成功拦截 5 个高危坑：(1) 删掉与 `main.tex` 同传的 `main.pdf` 避免正文重复；(2) 修正批量上传导致的 `Description` 串行；(3) 将误选的付费 OA（APC）改回 `No, I want to publish in subscription model`；(4) 将误选的预印本与既往会议论文单选更正为 `No`；(5) 按 200 字符硬上限精简 Data Availability 语句，并按 EM 6 关键词上限精简系统关键词。

## 反例

不查实时官网直接套用上一次投稿的旧声明标题；把含子目录的 LaTeX 压缩包直接传进 EM；只搜 `.tex` 正文而不扫描嵌入图 PDF 的元数据流；把个人 GitHub 链接留在匿名正文中；未提醒合作者查收机构邮箱确认链接导致稿件卡在未提交状态。
