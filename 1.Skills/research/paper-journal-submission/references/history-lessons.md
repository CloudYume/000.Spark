# 历史经验、来源与适用边界

以下经验提炼自 2026-12-06 VideoGeneration 论文转投 *Expert Systems with Applications*（ESWA）Editorial Manager 全流程实战（复盘记录 `eswa-submission-reflection-2026-12-06.md`）。

## 官网实时条款优先于本地旧模板

历史内容：旧版 v2.5 沿用旧 GenAI 声明标题 `in the writing process` 且缺少第二句强制责任句，同时未准备 ESWA 系统单独要求的 `ORCID Information` 文件。

提炼方法：每次投稿或转投前必须核查目标期刊当前实时 Guide for Authors，并与投稿系统实际 Attach Files 列表交叉比对。

适用边界：不同出版商（Elsevier、IEEE、Springer、ACM）对双盲、声明位置、LaTeX 上传与附件类型规定各异，逐字模板仅在对应出版商现行规范下生效。

## 双盲匿名必须覆盖四层与全部图件

历史内容：文本匿名干净并不保证 PDF `/Info`、XMP 与 32 张插图 PDF 无用户名/本地路径残留；另外 STIX 字体表可能携带良性版权邮箱字符串。

提炼方法：使用脚本做源码、PDF 元数据、解压流与全部图件 PDF 四层扫描，逐项核实命中源（区分正文泄露与字体表版权串）。

适用边界：单盲或开放审稿期刊无需隐去作者信息，但仍应清理草稿注释与本机绝对路径。

## 投稿系统存在隐藏硬上限与默认陷阱

历史内容：ScienceDirect 官网写关键词 1–7 个，但 EM 表单强制最多 6 个；Research Data `Other` 框硬限 200 字符；混合期刊 OA 选项易被误点成付费 APC；批量上传会沿用上一项 `Description`。

提炼方法：将 `Release/` 按 EM Item Type 硬链接分组减少人工挑文件出错；填表前预检字符/数量上限；提交前逐页核对系统生成的 Build PDF。

适用边界：具体字数上限和选项文案以当前投稿系统页面显示为准。
