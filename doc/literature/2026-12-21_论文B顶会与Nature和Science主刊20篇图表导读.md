# 论文 B 图表导读　从同一段客流到不同的管控决定

2026-12-21　[20 篇书目 · BibTeX](2026-12-21_论文B顶会与Nature和Science主刊20篇图表导读.bib)　·　[上一轮 10 篇写作导读](2026-12-20_论文B十篇对照文献与图表写作导读.md)

**如果只看六张图**，按下表从上到下读。前两张帮助读者看见决策难点，中间两张解释方法怎样做判断，后两张把个案回放和总体结果联系起来。

| 读者的问题 | 直接看原图 | 适合放进论文 B 的内容 |
| --- | --- | --- |
| 同样的客流为什么可能要求不同的决定？ | [03　Qiu 图 5](https://www.roboticsproceedings.org/rss16/p069.pdf#page=8) | 一段观测引出两种相容状态，对比同一措施在两种状态下的后果 |
| 仍有越限时，如何分辨有效缓解与有害干预？ | [04　NAVSIM 图 1](https://proceedings.neurips.cc/paper_files/paper/2024/file/32768f7faf1995026ef9821c696f3404-Paper-Datasets_and_Benchmarks_Track.pdf#page=2) | 同一案例并排给出旧判据、实际后果和新判据 |
| 方法在什么时刻获得什么信息？ | [06　Swift 图 2](https://www.nature.com/articles/s41586-023-06419-4.pdf#page=3) | 上排展示现场决策，下排交代模型与仿真支持，标出信息截点 |
| 为何把下一次仿真用在这里？ | [09　SafeOpt 图 1](https://proceedings.mlr.press/v37/sui15.pdf#page=5) | 固定坐标和判据，显示采样前、追加查询后、独立复核后 |
| 哪个区域先缓解，哪里又开始排队？ | [11　Degrave 图 2](https://www.nature.com/articles/s41586-021-04301-9.pdf#page=3) | 同一组时间戳，上排画空间快照，下排画主通道与上游曲线 |
| 总体收益来自哪些预算和工况？ | [16　GraphCast 图 2](https://courses.seas.harvard.edu/climate/eli/Courses/EPS226/Sources/6-Graph-NN/2-Lam-etal-2023-DeepMind-weather-application.pdf#page=3) | 让总趋势、相对变化和分组结果共享横坐标 |

## 本文最值得组合的三组图

**问题定义与方法。** 先按 01 画场地和盲区，再用 03 的分支结构把同一观测下两种可能的盲区状态画开。主方法总图按 06 分层。主动查询用 09 的连续小图单独展开，现场启用条件用 05 的二维读数图表达。读者能分别辨认哪些是决策输入、哪些是仿真假设、哪些是事后评审信息。

**回放与配对结果。** 用 12 的行列组织和 11 的时间对齐方式。正文可先画夫子庙 v14 和梨泰院 v10。前者在主设置下，5 组配对的固定措施策略成功，A5o 因启用条件未满足而错过。后者的两种固定阈值策略和 A5o 都未能抓住机会。若缺同一分支的原始帧，用逐段决策表或标注“示意”的平面图。两地 46 段中有 13 段存在治理机会，5 组配对、16 组配对和 A5o 分别成功 10、8、6 段。把这组分母放在回放旁，读者就能判断案例在全体结果中的位置。[两地逐段复评与案例](../record/2026-12-20_论文B固定措施启用失效与动态选措必要性复核.md)

**预算与代价。** 16 适合七档预算，19 适合等行程代价或等暴露削减。夫子庙 32 情景轮换组中有 187 条机会、192 条评审记录，与双场景逐段结果分图呈现。正文用基准和完整方法回答主要问题，附录放每个版本的配对明细、额外预算、逐次序差异和更多失败回放。对结论有实质影响的反例留在正文。[预算与分母](../record/2026-12-20_论文B双场景治理机会与七档预算复评.md) · [等暴露削减示例的来源](../record/2026-12-20_论文B固定措施启用失效与动态选措必要性复核.md)

## 选读范围

20 篇均已正式发表，按出版年份覆盖 2000—2025 年，其中计算机顶会 6 篇、机器人顶会 6 篇、Nature 主刊 4 篇、Science 主刊 4 篇。04 是 NeurIPS 的数据集与基准论文。检索从人群与行人流、部分观测下规划、机器人导航、主动采样、预算与消融对比扩展到闭环控制和多变量预测。选择依据是原图能否解释一个具体决策问题，和上一轮的 10 篇无重复。

以下 58 处图表均按所链接 PDF 的文件页编号，点击图号即可跳页。论文标题链接正式出版页。作者稿、机构存档和期刊排版可能有页码差异，20 的图注在对应图的下一页。每篇“原图”介绍作者的做法，“借鉴”是对论文 B 的建议。引用时区分人群研究证据和其他领域的画法。涉及 A5o 的数值与个案均来自前述两份本地实验记录。

## 一　问题定义与隐藏状态

### 01　把现场、观察范围和密度画在一起

Gu 等（Nature 2025）　[Emergence of collective oscillations in massive human crowds](https://www.nature.com/articles/s41586-024-08514-6)　·　期刊版

**原图**　一张广场全景交代人群规模，小图标出分析范围和观察点。密度曲线与两个时刻的空间分布给出同一事件的时间和位置。

- [图 1 · PDF 第 2 页](https://www.nature.com/articles/s41586-024-08514-6.pdf#page=2)　广场全景、测量区域、密度曲线与两幅空间分布
- [图 2 · PDF 第 3 页](https://www.nature.com/articles/s41586-024-08514-6.pdf#page=3)　局部运动场和空间相关曲线怎样互相解释

**借鉴**　在夫子庙双桥俯视图标出摄像头覆盖、盲区和管控点，再从同一视角截取决策前后两帧。用相同的时间标记连接局部密度曲线和画面。

### 02　同一段历史可以通向哪些去处

Mangalam 等（ICCV 2021）　[From Goals, Waypoints & Paths to Long Term Human Trajectory Forecasting](https://openaccess.thecvf.com/content/ICCV2021/html/Mangalam_From_Goals_Waypoints__Paths_to_Long_Term_Human_Trajectory_ICCV_2021_paper.html)　·　会议版

**原图**　Y-Net 保留相同的街景底图，将历史轨迹、可能的终点、中间位置和最终轨迹分列。读者能辨认每一列增加的信息。

- [图 3 · PDF 第 6 页](https://openaccess.thecvf.com/content/ICCV2021/papers/Mangalam_From_Goals_Waypoints__Paths_to_Long_Term_Human_Trajectory_ICCV_2021_paper.pdf#page=6)　每行一个场景，每列一个推断阶段
- [图 1 · PDF 第 1 页](https://openaccess.thecvf.com/content/ICCV2021/papers/Mangalam_From_Goals_Waypoints__Paths_to_Long_Term_Human_Trajectory_ICCV_2021_paper.pdf#page=1)　用一组连续小图讲完预测问题
- [图 2 · PDF 第 3 页](https://openaccess.thecvf.com/content/ICCV2021/papers/Mangalam_From_Goals_Waypoints__Paths_to_Long_Term_Human_Trajectory_ICCV_2021_paper.pdf#page=3)　先共享观测信息，再分支估计目标与路径

**借鉴**　把一段相同的可见客流画在左侧，右侧并排放两种相容的盲区驻留状态及其措施后果。情景池只有候选样本时，用等大小的点或轮廓表示，不给颜色附加概率含义。

### 03　把看不见的意图画成决策分支

Qiu 等（RSS 2020）　[Latent Belief Space Motion Planning under Cost, Dynamics, and Intent Uncertainty](https://www.roboticsproceedings.org/rss16/p069.html)　·　会议版

**原图**　作者先给出规划时可能出现的轨迹树，再并列展示遇到礼让型和强势驾驶者时实际执行的两条不同轨迹。迷宫实验还把分支、重复执行和累计代价放在一起。

- [图 5 · PDF 第 8 页](https://www.roboticsproceedings.org/rss16/p069.pdf#page=8)　一棵候选树和两种对手行为下的执行轨迹
- [图 2 · PDF 第 4 页](https://www.roboticsproceedings.org/rss16/p069.pdf#page=4)　状态、观测与控制量怎样出现在同一棵树上
- [图 3 · PDF 第 6 页](https://www.roboticsproceedings.org/rss16/p069.pdf#page=6)　候选分支、重复样本和代价曲线

**借鉴**　在同一观测节点下画短驻留与长驻留两个相容状态，逐列给出同一项措施的排队和合格性。用虚线区分事后可知的状态，用实线标明现场真正可读的量，避免让读者以为算法能直接识别隐状态。

### 04　用一个反例解释为什么要改评价指标

Dauner 等（NeurIPS 2024）　[NAVSIM: Data-Driven Non-Reactive Autonomous Vehicle Simulation and Benchmarking](https://proceedings.neurips.cc/paper_files/paper/2024/hash/32768f7faf1995026ef9821c696f3404-Abstract-Datasets_and_Benchmarks_Track.html)　·　会议版 · Datasets and Benchmarks

**原图**　NAVSIM 用同一驾驶场景展示偏离记录轨迹与实际碰撞后果的区别，再按规划器比较开环指标与闭环得分的关联。

- [图 1 · PDF 第 2 页](https://proceedings.neurips.cc/paper_files/paper/2024/file/32768f7faf1995026ef9821c696f3404-Paper-Datasets_and_Benchmarks_Track.pdf#page=2)　用同一街景展示不同判据给出的判断
- [图 3 · PDF 第 6 页](https://proceedings.neurips.cc/paper_files/paper/2024/file/32768f7faf1995026ef9821c696f3404-Paper-Datasets_and_Benchmarks_Track.pdf#page=6)　每个点代表一个规划器，配合分组检查
- [图 4 · PDF 第 7 页](https://proceedings.neurips.cc/paper_files/paper/2024/file/32768f7faf1995026ef9821c696f3404-Paper-Datasets_and_Benchmarks_Track.pdf#page=7)　指标间的关联按规划器拆开看
- [表 1 · PDF 第 7 页](https://proceedings.neurips.cc/paper_files/paper/2024/file/32768f7faf1995026ef9821c696f3404-Paper-Datasets_and_Benchmarks_Track.pdf#page=7)　方法所用输入与分项成绩列在一起

**借鉴**　并排画维持现状、完全达标、仍越限但满足缓解要求三种后果。真实回放要固定同一客流和随机次序。把暴露变化、上游是否恶化和行程代价并列，写清合格判据。没有三种实测分支时，用判据示意图并标注示意。

### 05　区分连续变化的倾向和明确的启用阈值

Strandburg-Peshkin 等（Science 2015）　[Shared decision-making drives collective movement in wild baboons](https://www.science.org/doi/10.1126/science.aaa5099)　·　期刊版 · 伯尔尼大学存档

**原图**　从野外轨迹中定义谁发起、谁跟随，再用示意箭头和二维响应图展示群体决策。另一幅图用角度分歧解释折中和择一的差异。

- [图 2 · PDF 第 2 页](https://www.iee.unibe.ch/unibe/portal/fak_naturwis/d_dbio/b_ioekev/content/e54478/e384613/e639025/e687350/files723168/Farine_1_eng.pdf#page=2)　两项可观测量如何共同关联行为选择
- [图 3 · PDF 第 3 页](https://www.iee.unibe.ch/unibe/portal/fak_naturwis/d_dbio/b_ioekev/content/e54478/e384613/e639025/e687350/files723168/Farine_1_eng.pdf#page=3)　示意箭头与实测响应分布一一对应
- [图 1 · PDF 第 2 页](https://www.iee.unibe.ch/unibe/portal/fak_naturwis/d_dbio/b_ioekev/content/e54478/e384613/e639025/e687350/files723168/Farine_1_eng.pdf#page=2)　宏观路线和放大的局部事件

**借鉴**　把横纵轴换成两项可核验的现场读数。先画实测合格、失格、未决点，再叠加允许启用的矩形和独立评审点。稀疏区域留白，单项条件则用区间。

## 二　方法框架与主动查询

### 06　主方法图分两层，单次决策与模型准备各走一行

Kaufmann 等（Nature 2023）　[Champion-level drone racing using deep reinforcement learning](https://www.nature.com/articles/s41586-023-06419-4)　·　期刊版

**原图**　Swift 的上排串起传感器、状态估计、控制器和真实飞行，下排单独交代仿真与训练。结果页先给逐次成绩，再把领先或落后的赛段定位到赛道。

- [图 2 · PDF 第 3 页](https://www.nature.com/articles/s41586-023-06419-4.pdf#page=3)　运行链和训练链各自完整，接口明确
- [图 3 · PDF 第 4 页](https://www.nature.com/articles/s41586-023-06419-4.pdf#page=4)　逐次成绩、分布和比赛结果汇总
- [图 4 · PDF 第 5 页](https://www.nature.com/articles/s41586-023-06419-4.pdf#page=5)　按赛段拆开差值，回到空间位置解释

**借鉴**　方法图上排从局部读数画到启用或维持现状，下排画宏观推演、微观残差、追加仿真和独立复核。标出搜索与复核共享的预算。另用分段曲线指出收益出现于控流期还是撤控后。

### 07　从最终决策倒推模块和消融表

Hu 等（CVPR 2023）　[Planning-Oriented Autonomous Driving](https://openaccess.thecvf.com/content/CVPR2023/html/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.html)　·　会议版

**原图**　UniAD 先比较几种组织任务的方式，再把感知、预测、规划怎样交换信息画出来。消融表的列与流程中的任务相对应。

- [图 2 · PDF 第 3 页](https://openaccess.thecvf.com/content/CVPR2023/papers/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.pdf#page=3)　各任务之间传递了什么，最终汇入哪个决策
- [图 1 · PDF 第 1 页](https://openaccess.thecvf.com/content/CVPR2023/papers/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.pdf#page=1)　三个架构并排，突出信息流差异
- [表 2 · PDF 第 6 页](https://openaccess.thecvf.com/content/CVPR2023/papers/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.pdf#page=6)　模块组合和分任务结果对齐
- [图 3 · PDF 第 8 页](https://openaccess.thecvf.com/content/CVPR2023/papers/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.pdf#page=8)　相机视角和俯视预测结果互相定位

**借鉴**　主图只保留会改变是否启用、启用何种措施和复核结果的模块。消融表沿用节点顺序，右端同时报告治理成功、有害干预和实际查询数，便于判断模块改变了哪个结果。

### 08　把观测、推演和实际执行的时间窗分开

Chi 等（RSS 2023）　[Diffusion Policy: Visuomotor Policy Learning via Action Diffusion](https://www.roboticsproceedings.org/rss19/p026.html)　·　会议版

**原图**　Diffusion Policy 把输入图像、观察历史、预测动作和实际执行片段放在同一时间轴上，另一侧展示两种网络实现。消融曲线分开考察动作窗口和延迟。

- [图 3 · PDF 第 3 页](https://www.roboticsproceedings.org/rss19/p026.pdf#page=3)　时序任务与具体网络结构并排
- [图 6 · PDF 第 5 页](https://www.roboticsproceedings.org/rss19/p026.pdf#page=5)　动作窗口和响应延迟对成功率各有何影响

**借鉴**　从信息截点向左右画出历史观测和预测区间，再在下方画措施生效及撤控恢复时段。有限仿真次数单列，时间轴用秒，查询次数用次。

### 09　用三幅图讲清下一次仿真为什么选这里

Sui 等（ICML 2015）　[Safe Exploration for Optimization with Gaussian Processes](https://proceedings.mlr.press/v37/sui15.html)　·　会议版

**原图**　SafeOpt 固定函数坐标和阈值，在不同采样阶段叠加观测点、估计范围和不同用途的候选集合。另一页并列给出遗憾值随采样次数变化的曲线和已采样的函数值分布。

- [图 1 · PDF 第 5 页](https://proceedings.mlr.press/v37/sui15.pdf#page=5)　同一坐标内分三步显示阈值与候选集合
- [图 2 · PDF 第 6 页](https://proceedings.mlr.press/v37/sui15.pdf#page=6)　遗憾随迭代次数的变化
- [图 3 · PDF 第 6 页](https://proceedings.mlr.press/v37/sui15.pdf#page=6)　用采样值分布看哪些查询落在阈值以下

**借鉴**　沿同一项现场读数固定切片，画初始查询、边界附近追加查询、独立复核。标清已验、失格和待定三类点，以及每步剩余预算。界限按本研究实际判据绘制，SafeOpt 的高斯过程假设无需迁移。

### 10　既画搜索过程，也画资源变化后的结果构成

Silver 等（Science 2018）　[A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play](https://www.science.org/doi/10.1126/science.aar6404)　·　DeepMind 作者稿

**原图**　AlphaZero 用同一个局面的搜索树展示计算逐步集中到哪些走法，再以胜、平、负横条比较不同比赛条件。图 2B 只改变 AlphaZero 的思考时间，对手用时固定。

- [图 2 · PDF 第 7 页](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphazero-shedding-new-light-on-chess-shogi-and-go/alphazero_preprint.pdf#page=7)　看 B 面板的资源梯度和结果构成
- [图 4 · PDF 第 9 页](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphazero-shedding-new-light-on-chess-shogi-and-go/alphazero_preprint.pdf#page=9)　同一个局面，多档搜索量的分支快照

**借鉴**　可把同一段历史在不同查询数下的候选保留情况画成快照。逐段主表旁分开画有机会时的成功与遗漏、无机会时的干预与维持现状。每档注明共同覆盖的历史数和实际查询数。

## 三　仿真回放与干预机制

### 11　让回放帧和量化曲线共用时间轴

Degrave 等（Nature 2022）　[Magnetic control of tokamak plasmas through deep reinforcement learning](https://www.nature.com/articles/s41586-021-04301-9)　·　期刊版

**原图**　等离子体控制论文把目标与实际形状逐时叠加，下方给出控制量随时间的变化，还在同页放入相机画面。多组实验采用同一版式。

- [图 2 · PDF 第 3 页](https://www.nature.com/articles/s41586-021-04301-9.pdf#page=3)　形状快照、目标与测量曲线、相机画面
- [图 3 · PDF 第 4 页](https://www.nature.com/articles/s41586-021-04301-9.pdf#page=4)　四组控制实验共用同一版式
- [图 1 · PDF 第 2 页](https://www.nature.com/articles/s41586-021-04301-9.pdf#page=2)　训练、仿真与装置部署分层呈现

**借鉴**　取决策前、措施生效后、现状排队峰值和撤控恢复四个共同时间点。上排放同机位俯视回放，下排对齐主通道与上游等待区曲线，标出措施生效区间和容量线。各方案的峰值时间可另加符号。

### 12　用同场景矩阵做公平的策略回放

Monaci 等（RSS 2022）　[DiPCAN: Distilling Privileged Information for Crowd-Aware Navigation](https://www.roboticsproceedings.org/rss18/p045.html)　·　会议版

**原图**　DiPCAN 的图 4 横向换方法、纵向换场景。机器人路径、行人轨迹和时间方向在各格保持同样的画法。图 2 另外分出训练与测试时能取得的信息。

- [图 4 · PDF 第 8 页](https://www.roboticsproceedings.org/rss18/p045.pdf#page=8)　四行场景、六列方法，路径和行人保持一致编码
- [图 2 · PDF 第 2 页](https://www.roboticsproceedings.org/rss18/p045.pdf#page=2)　哪些信息只供训练，哪些进入运行时决策

**借鉴**　可选夫子庙 v14（主设置下简单阈值成功，A5o 未触发）和梨泰院 v10（两者都未成功）。每行锁定历史、评审状态和随机次序，列为现状、固定措施加启用条件、A5o。相同结果只需标注各自的未执行原因。

### 13　把现场现象、机理图和模型输出接起来

Bacik 等（Science 2023）　[Lane nucleation in complex active flows](https://www.science.org/doi/10.1126/science.add8091)　·　巴斯大学存档稿

**原图**　双向行走实验和模拟画面使用相同的两组行人颜色。相互作用示意图解释局部偏移，随后用轨迹和统计量展示通行规则与流动组织的联系。

- [图 1 · PDF 第 21 页](https://purehost.bath.ac.uk/ws/files/268111217/manuscript_merged.pdf#page=21)　从实拍和模拟画面到局部相互作用与统计量
- [图 3 · PDF 第 23 页](https://purehost.bath.ac.uk/ws/files/268111217/manuscript_merged.pdf#page=23)　通行规则改变前后的轨迹与统计比较
- [图 4 · PDF 第 24 页](https://purehost.bath.ac.uk/ws/files/268111217/manuscript_merged.pdf#page=24)　交叉流的几何关系、轨迹与流动形态

**借鉴**　先用同一张平面图标上下行客流，再画改单向后的绕行与等候位置，最后配两条可观测量。主通道缓解和邻区排队都要展示，现场照片、实测轨迹与仿真画面分别注明来源。

### 14　从走出的轨迹回到当时的候选判断

Chen 等（ICRA 2019）　[Crowd-Robot Interaction: Crowd-Aware Robot Navigation With Attention-Based Deep Reinforcement Learning](https://doi.org/10.1109/ICRA.2019.8794134)　·　作者稿 · arXiv

**原图**　同一页上，图 5 比较多种方法的轨迹。图 6 和图 7 用另一个密集场景，把行人权重与各动作的价值分布对应起来。

- [图 5 · PDF 第 6 页](https://arxiv.org/pdf/1809.08835#page=6)　四种方法在同一测试案例中的轨迹
- [图 7 · PDF 第 6 页](https://arxiv.org/pdf/1809.08835#page=6)　不同方法在图 6 场景下的动作价值分布
- [图 2 · PDF 第 3 页](https://arxiv.org/pdf/1809.08835#page=3)　交互、聚合、动作评价三个模块

**借鉴**　从回放标出最拥挤的一处位置，旁边列该历史中各候选措施的合格性与被排除原因。给模拟值、决策时的估计和事后评审值使用不同图例。

### 15　只留能解释措施变化的关键帧

Cai 等（RSS 2019）　[LeTS-Drive: Driving in a Crowd by Learning from Tree Search](https://www.roboticsproceedings.org/rss15/p18.html)　·　会议版

**原图**　LeTS-Drive 用固定尺度的路口连拍显示车辆如何避开行人。方法图则用树搜索与策略网络间两个方向的箭头概括两阶段学习。

- [图 6 · PDF 第 8 页](https://www.roboticsproceedings.org/rss15/p18.pdf#page=8)　连续帧中保持几何和图例不变
- [图 7 · PDF 第 8 页](https://www.roboticsproceedings.org/rss15/p18.pdf#page=8)　按时间顺序阅读两行连续帧
- [图 2 · PDF 第 3 页](https://www.roboticsproceedings.org/rss15/p18.pdf#page=3)　两个阶段之间的输入和回流

**借鉴**　按限流前、上游开始积压、主通道缓解、撤控后回落排列关键帧。每帧只标一处关键变化、仿真时刻和同一断面的数值，完整回放放补充材料。

## 四　指标、预算与消融

### 16　在一页中交代总体趋势和例外工况

Lam 等（Science 2023）　[Learning skillful medium-range global weather forecasting](https://www.science.org/doi/10.1126/science.adi2336)　·　期刊版 · 哈佛大学存档

**原图**　GraphCast 的图 2 先画随预报时长变化的绝对误差及相对表现，随后用紧凑色块展开多个变量和高度层。图 3 单独评价极端事件。

- [图 2 · PDF 第 3 页](https://courses.seas.harvard.edu/climate/eli/Courses/EPS226/Sources/6-Graph-NN/2-Lam-etal-2023-DeepMind-weather-application.pdf#page=3)　总体曲线、相对变化和跨变量矩阵
- [图 1 · PDF 第 2 页](https://courses.seas.harvard.edu/climate/eli/Courses/EPS226/Sources/6-Graph-NN/2-Lam-etal-2023-DeepMind-weather-application.pdf#page=2)　整体预测循环在上，编解码与信息传递在下
- [图 3 · PDF 第 4 页](https://courses.seas.harvard.edu/climate/eli/Courses/EPS226/Sources/6-Graph-NN/2-Lam-etal-2023-DeepMind-weather-application.pdf#page=4)　专门检查关键事件，避免总体成绩遮蔽局部失效

**借鉴**　用夫子庙 32 情景轮换组的七档预算做横轴，上排画合格干预召回率（187 条有机会记录），下排画有害次数（192 条评审记录）。同一预算竖向对齐。两地 46 段逐段主结果单列。

### 17　把一步误差与整个过程的偏差并列

Sanchez-Gonzalez 等（ICML 2020）　[Learning to Simulate Complex Physics with Graph Networks](https://proceedings.mlr.press/v119/sanchez-gonzalez20a.html)　·　会议版

**原图**　图网络模拟器先给出单步更新和内部消息传递，再展示不同材料的推演。消融图将单步误差和连续推演误差配成对。

- [图 4 · PDF 第 8 页](https://proceedings.mlr.press/v119/sanchez-gonzalez20a/sanchez-gonzalez20a.pdf#page=8)　每项消融同时看局部误差和累积误差
- [图 2 · PDF 第 2 页](https://proceedings.mlr.press/v119/sanchez-gonzalez20a/sanchez-gonzalez20a.pdf#page=2)　完整时间步、内部模块和局部运算分层展开
- [图 3 · PDF 第 6 页](https://proceedings.mlr.press/v119/sanchez-gonzalez20a/sanchez-gonzalez20a.pdf#page=6)　不同材料和几何条件下的推演样例

**借鉴**　每个消融版本并列两个问题。它能否判断单个情景下的措施合格性，以及最终有没有多治理一段、少误动一段？保持同一评审集，避免用代理误差改善替代最终决策效果。

### 18　把困难案例、模型变体和运行代价分开比较

Liao 等（CVPR 2025）　[DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://openaccess.thecvf.com/content/CVPR2025/html/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.html)　·　会议版

**原图**　DiffusionDrive 让相机图、俯视路径与不同方法的候选结果指向同一个困难位置。结果页先给总表，再单独列从基础方案到完整方案的变化与推理开销。

- [图 2 · PDF 第 3 页](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf#page=3)　相机画面与俯视候选路径相互定位
- [图 4 · PDF 第 5 页](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf#page=5)　总架构和展开的关键解码模块
- [表 1 · PDF 第 6 页](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf#page=6)　合并方法输入、分项表现和运行效率
- [表 2 · PDF 第 6 页](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf#page=6)　从基础方法逐步改变设计，保留计算开销

**借鉴**　在同一桥头局部放大绕行和排队端点。主表报告所有方法，另用紧凑小表列固定措施、仅改变启用条件、允许换措施等已完成的对照，分别列实际查询次数与后果。

### 19　在安全和效率之间读出代价

Sun 等（RSS 2021）　[Move Beyond Trajectories: Distribution Space Coupling for Crowd Navigation](https://www.roboticsproceedings.org/rss17/p053.html)　·　会议版

**原图**　作者在相近坐标下展示与最近行人的距离及其他轨迹统计，加入最小距离参照线，并配表给出多项评价。另一图显示狭窄通道内偏好分布怎样变化。

- [图 6 · PDF 第 7 页](https://www.roboticsproceedings.org/rss17/p053.pdf#page=7)　距离参照线与多项指标的关系
- [图 4 · PDF 第 5 页](https://www.roboticsproceedings.org/rss17/p053.pdf#page=5)　狭窄通道里三个个体的偏好分布随时间变化
- [图 1 · PDF 第 1 页](https://www.roboticsproceedings.org/rss17/p053.pdf#page=1)　用一个相遇场景区分单条轨迹与分布

**借鉴**　横轴画新增行程，纵轴画暴露削减。夫子庙二维组 r3 的 w1 可用两个同高度的点表示同样削减 28.69 秒/人，横坐标分别为 121.63 和 154.59 秒/人。竖线画在 150 秒/人，读者立即能看出为什么换措施。

### 20　用一个瓶颈和一条响应曲线解释非单调现象

Helbing 等（Nature 2000）　[Simulating dynamical features of escape panic](https://www.nature.com/articles/35035023)　·　作者稿 · arXiv

**原图**　出口示意、行人的离开时刻和总体通行表现排在一起。下一图改变走廊局部几何，把空间形状与疏散效率配成一对。

- [图 1 · PDF 第 11 页](https://arxiv.org/pdf/cond-mat/0009448#page=11)　出口堵塞、离开时刻和总体响应
- [图 2 · PDF 第 13 页](https://arxiv.org/pdf/cond-mat/0009448#page=13)　走廊几何和通行效率曲线

**借鉴**　围绕同一管控点，左边放排队位置，右边画单一因素变化时的主通道暴露与上游积压。若只有两个配对情景，直接画两个点和差值，保留真实证据粒度。
