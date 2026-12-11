# 可编辑图制作实际试用

输入为本目录framework-design规格与真实方法源。输出agentic-framework-v3.pptx及由最终PPTX重新导入渲染的agentic-framework.png；构建脚本../build-framework.mjs。采用现有presentations工具能力，文本框、圆角节点与连接全部原生对象，没有整页图片充当可编辑图。

实际过程：初次预览发现API的head箭头位于起点，导致主干反向；修改为tail端箭头，重新导出独立v3及独立receipt，重新导入最终PPTX后查看PNG确认方向。初稿与收据保留作错误与修复证据，不将初稿当成品。最终主干左→右，q/z→s→优势→共享参数；无裁切或连线穿字。

验证：finalizer检查包完整性、画布、字体、导入；另用ZIP解析统计原生对象和连接，见native-object-check.json。没有在PowerPoint/WPS界面手工开文件，也未做拖动后跟随测试，故仅声明Artifact Tool导入/渲染和原生连接结构通过。原项目输入文件哈希由actual-inputs.json记录，项目Git仍只读。
