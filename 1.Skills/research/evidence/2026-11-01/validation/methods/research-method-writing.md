# 实际试用：Methods成稿

执行日期2026-11-01，使用research-method-writing。下面交付正文，不只是修改建议；源项目保持只读。

## 合成项目：可粘贴英文Methods

### Risk calibration for selective prediction

Let f be a fixed K-class classifier and l(x) its output logits. The predicted class is h(x)=argmax_k l_k(x). We learn a risk calibrator g_omega that maps the logits to a scalar r(x) in [0,1]. The calibrator estimates whether the frozen classifier will make an error; it does not change the classifier's predicted class.

For a labeled calibration example (x_i,y_i), we construct the binary error target e_i=1[h(x_i) != y_i]. The classifier remains frozen while the calibrator parameters omega are fitted using binary cross-entropy:

L(omega)=−(1/N_fit) sum_i [e_i log r_i + (1−e_i) log(1−r_i)].

The sum is taken over the calibrator fitting split. Any choice of training settings is made within this split. A separate threshold split is reserved for selecting the acceptance threshold, so its examples do not contribute gradients to the calibrator. We compare nonlinear and linear calibrators using the same error labels and calibration budget; the maximum-softmax score provides a reference without learned error supervision.

After fitting g_omega, we choose a threshold tau targeting 70% empirical coverage on the threshold split and fix it before testing. At inference, the system computes l(x) and r(x) without access to y or e. It returns h(x) when r(x)<=tau and abstains otherwise. A predetermined rule resolves scores tied at the threshold. The source-selected threshold is also used in the shifted domain; actual test coverage is measured rather than assumed to remain 70%.

For a test set of N examples, coverage is C=(1/N) sum_i a_i and selective risk is R=sum_i a_i e_i / sum_i a_i, where a_i denotes acceptance. Risk is undefined if no example is accepted. Test labels are joined only after decisions have been recorded, and neither the calibrator nor tau is updated from test outcomes.

算法对应：fit error predictor→threshold on separate split→freeze→risk-based acceptance→post-hoc scoring。本成稿只表达fixture确认的机制和必要的独立划分规则；MLP层宽、优化器等未由原fixture确认，故不从另一个设计候选暗抄成既有实现。原CSV的每域700接受是合成记录，不在Methods里反推成理论保证。

## 真实项目：当前信用分配正文的可替换片段

实际读取methods.tex eq:necessity、eq:cell、eq:answer_adv、eq:response_adv、eq:full_loss及alg:train。以下是可确认的训练机制成稿；不编造尚未闭合的代理推理实现。

### Training signals and position-specific credit

For each training instance x_i, we sample a tool-using episode and a paired rollout with tool access withheld. We define q_i=1[hat y_i^(0) != y_i^*], which records failure of the sampled withheld rollout. For each delivered payload p_i,c, the reference value determines z_i,c=1[val(p_i,c)=v_i,c^*]. The two recorded signals define s_i,c=q_i+2z_i,c. These cells index the training response rules; they are operational labels rather than a proof that a particular response is uniquely optimal for the instance.

Let D_i,c denote the generated token positions encoding the response after call c, and let D_i be their union. We compute a terminal reward R_i=1[hat y_i=y_i^*]−alpha_call nu_i. The base advantage combines pooled and cell-stratified normalization:

A_i=lambda (R_i−R_bar)/(sigma_0+epsilon)+(1−lambda)(R_i−mu_s)/(sigma_s+epsilon).

Here s is the cell at the consumed call, and sparse cells use the pooled term. At a response position after call c, the advantage becomes A_tilde_i,c=A_i+gamma(m_i,c−m_bar), where m_i,c records agreement with a uniquely specified training response target and m_bar is a historical centering statistic. Other generation positions retain A_i. The objective assigns the base generation term to positions outside D_i and the response term to D_i; the base contribution is therefore not counted twice at a decision position.

Both sets of positions update the same adapter parameters. Setting gamma to zero removes the additional centered response signal while preserving the base advantage at response positions. The partition changes which advantage each token receives and does not by itself imply independent or noncompeting parameter gradients.

此片段已将q从不可解真值修为一次配对观测，将位置分区与参数分离区分。未定项另列：EMA的batch/episode更新顺序、零调用适用范围、预算耗尽支持规则，以及在线是否真正依赖s/q。它们阻碍完整训练部署算法的最终定稿，所以本轮交付的是指定范围完整片段，不虚构全章闭合。

## 试用判断

合成项目已交付完整机制/训练/推理/评价定义段落；真实项目已交付可替换机制段落与分离的技术未决项。没有把审查长清单混入正文，也没有报告未执行的编译或训练。


## 指定版本

本项响应信用方法的唯一指定稿为`D:/Code/Agentic AI/manuscript/source/manuscript/sections/methods.tex`，2026-11-01只读快照，其SHA256记录在math-check.json。该稿的位置分区损失与其他论文目录可能不同，以上公式判断仅适用于此文件。旧工具漂移理论反例另以文中标明的research-notes审查文件为源。
