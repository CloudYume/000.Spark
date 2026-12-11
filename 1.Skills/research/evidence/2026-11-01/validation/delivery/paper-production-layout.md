# 真实TeX稿件副本编译与视觉验收

输入：完整真实投稿信TeX，复制到../layout/main.tex，与项目文件隔离。没有因只编译信而更换主稿模板或改研究内容。源和成品路径区别于项目保存PDF。

实际工具：现有latex-compile/scripts/compile_latex.py，明确--compiler tectonic；找到并实际运行原有Tectonic 0.17.0，没有新装TeX系统。构建输出、参数与完整日志保存在../layout/compile-report.json；字体配置警告保留。最终TeX pass已解引用，早轮undefined不冒充最终错误；输出2页。

真实渲染：用pypdfium2将最终PDF两页转PNG；实际查看每页。第一页标题/段落/联系信息有界，第二页比较表和五条文献均可读，无横向裁切或覆盖页脚。不是只抽文本证明版面。没有检查整篇主稿或声称KBS指南实时合规。

源包此例只有main.tex且文献内嵌，无外部图片和bib；隔离编译本身验证了这份副本依赖闭合。原项目不变。代码未来时声明导致的段落与签名位置在最终修订编译后再次观察，最终图见../layout/output/main-page-1.png和main-page-2.png。
