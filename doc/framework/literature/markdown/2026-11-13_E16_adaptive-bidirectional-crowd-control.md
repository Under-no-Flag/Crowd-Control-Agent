Physica A 672 (2025) 130662
Contents lists available at ScienceDirect
PhysicaA
journal homepage: www.elsevier.com/locate/physa
Adaptivesafetymanagementofbidirectionalcrowdinmetro
stationsconsideringrobustness:Fromdata-drivenidentificationto
predictioncontrol
Xiaoxia Yanga ,∗, Guoqing Zhanga, Shuchao Caob , Yongxing Lic
aSchool of Information and Control Engineering, Qingdao University of Technology,266520,Qingdao,China
bSchool of Automotive and Traffic Engineering, Jiangsu University,212013,Zhenjiang,China
cBeijing Key Laboratory of Traffic Engineering, Beijing University of Technology,100124,Beijing,China
A R T I C L E I N F O A B S T R A C T
Keywords: In the high-density bidirectional crowd environment of subway stations, dynamically adjusting
Social force model diversion railings in the channel is a refined management strategy to improve traffic efficiency
Bidirectional crowd and safety. At present, railings usually adopt a fixed layout or are manually adjusted by staff
MassMotion based on experience, which makes it difficult to achieve adaptive management. To address
Model predictive control
this issue, this paper proposes a dynamic control framework for bidirectional crowds based
on data-driven crowd dynamic system identification and model predictive control (MPC). The
pedestrian dynamics theory is used to build a three-dimensional model of the bidirectional
crowd under railings to generate a high-quality data set. Three types of data-driven linear and
nonlinear identification models are constructed, and indicators such as FPE, NRMSE, MSE, FPE,
AIC, and BIC are introduced to evaluate the accuracy of identification results. Based on the
identification model, the MPC controller is designed with the railing position as the control
input and the crowd density difference on both sides of the railing as the control target.
The robust performance of the optimization strategy is ensured by setting the response limit
of the control output. The traffic quality assessment model is developed to evaluate walking
efficiency and safety. Simulation data shows the railing control strategy taking into account
robustness significantly balances the traffic smoothness and safety and has a certain anti-
interference ability. In addition, the MassMotion simulation system further demonstrates the
ability of the proposed optimization strategy. This method provides a novel solution to the
problem of high-density bidirectional traffic safety management, and provides a practical guide
for station managers’ decision-making.
1. Introduction
The subway has become the backbone of the modern urban public transportation system, shouldering the important task of
alleviating ground traffic pressure and meeting a large number of commuting needs, with its advantages of multi-dimensional land
space utilization, large capacity, environmental protection and energy saving, stable operation, safety, and high speed. During peak
hours, a large number of passengers pouring in, transferring, and leaving can easily form traffic bottlenecks in narrow areas such
as channels and stairs in subway stations. In particular, high-density bidirectional passenger flows in the passage could result in
∗ Corresponding author.
E-mail address: yangxiaoxia@qut.edu.cn (X. Yang).
https://doi.org/10.1016/j.physa.2025.130662
Received 17 February 2025; Received in revised form 17 April 2025
Available online 21 May 2025
0378-4371/© 2025 Elsevier B.V. All rights are reserved, including those for text and data mining, AI training, and similar technologies.

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 1. Railing layout in the bidirectional channel of subway stations.
complex crowd intersections, which can easily trigger safety accidents such as collisions, pushing, and trampling. Improper layout
of passage facilities and improper management of passenger flow may aggravate congestion and increase safety risks.
As a physical barrier, railings can play a role in diversion and guidance in bidirectional flow channels, which is crucial to
maintaining a smooth flow of people and reducing pushing and falling. The distribution of passengers in the channel and the layout
of railings directly affect the efficiency and safety of passenger passage. In response to the needs of changing flows, there are currently
two main ways to lay out diversion railings, as shown in Fig. 1. On the one hand, statically arranged fixed diversion railings, as
shown in Fig. 1(a), cannot be adjusted according to the nonlinear variations in the spatiotemporal distribution of pedestrian flow,
resulting in low passageway utilization and increased risk of localized congestion. It can work when the flow density is relatively
balanced and does not fluctuate much [1]. On the other hand, some subway stations adopt manual adjustment methods, where
management personnel manually adjust the position of the railings based on on-site observations and experience, as shown in Fig.
1(b). Manual adjustment methods are limited by the subjectivity of human observation and response delays, making it difficult to
achieve precise control that is synchronized with fluctuations in pedestrian flow. Both of these traditional methods lack the ability
to quantitatively perceive dynamic pedestrian flow characteristics and lack autonomous decision-making mechanisms, thus failing
to meet the demands of robust safety management in modern metro stations. This study proposes a data-driven prediction control
framework aimed at overcoming these inherent limitations by integrating real-time perception, dynamic prediction, and adaptive
regulation, thereby establishing an intelligent flow guidance system with environmental adaptability.
In response to the increasingly complex high-density passenger travel needs, the current static or manual control strategies have
gradually become unable to meet real-time requirements, and it is necessary to explore intelligent dynamic diversion solutions.
For example, Beijing metro took the lead in trying to replace the traditional fixed railings with foldable and movable diversion
railings, as shown in Fig. 2(a). This innovative design not only improves space utilization, but also enhances flexibility. In addition,
transportation hubs such as Beijing Station and Zhengzhou Station use lifting railings to guide passengers to get on and off the train
in an orderly manner, as shown in Fig. 2(b). The lifting railing system is a safety facility that integrates intelligent sensing, automatic
control, and mechanical transmission. It can automatically rise and fall, which points out the direction for the application of the
research results of this paper. With the development and gradual maturity of real-time monitoring technology, pedestrian dynamics
theory and control theory related technologies, automatic control railings could become an innovative attempt to solve the problem
of high-density bidirectional flow cross-conflict. The dynamic railing control system could be designed for seamless integration with
existing passenger flow monitoring infrastructure, such as cameras, infrared sensors, and LiDAR, enabling real-time data collection
and automatic optimization of regulation strategies based on this data. At the same time, a manual intervention interface can be
reserved in the system architecture. At the end of the overall system framework, the metro station monitoring manager has the
highest control priority and can manually intervene or take over the control of the dynamic railing system. During routine peak
operations, the dynamic railing system aims to minimize the passenger flow density difference across both sides of the channel,
dynamically adjusting railing positions to achieve efficient crowd organization.
The smoothness and safety of traffic can be better guaranteed through accurate diversion railings in the channel. The highlight of
this study is the combination of model prediction control and data-driven system identification to construct a dynamic railing control
system for bidirectional flows. Moreover, the robustness and adaptability of the system are significantly enhanced by incorporating
output fluctuation considerations into the control strategy. The main contributions of this paper are summarized as follows: (1) In
view of the shortcomings of traditional static devices or manually adjusted railings in response to dynamic changes in passenger
flows, this paper innovatively proposes a MPC method based on microscopic crowd dynamics theory, which can achieve dynamic
balance of crowd density on both sides of the railing in the bidirectional channel by adaptively adjusting the position of the
railing, thereby improving traffic efficiency and safety. (2) Based on the polynomial model, state space model (SS) and nonlinear
autoregressive exogenous model (NARX), the bidirectional crowd motion system in the channel is systematically identified, which
can accurately predict the future behavior of the crowd dynamic system and evaluate the effects of different control measures. (3) A
2

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 2. Various types of diversion railings.
simple and easy-to-operate adaptive discrete control instruction set for the railing position is designed, which solves the drawback
of poor operability in previous studies due to the use of pedestrian attributes as the control object. (4) By building a MassMotion
simulation scene of a bidirectional flow channel that conforms to the real subway passenger travel environment, the control effect of
the dynamic diversion railing in different scenarios is comprehensively evaluated with the help of simulation experiments, providing
a verification framework that combines theory with practice. The adaptive railing control method proposed in this paper provides
an innovative solution for the refined management of passenger flow in the channel of subway stations, and has good adaptability
and scalability.
2. Related research
Optimizing the management of passenger flow efficiency during peak periods in subway stations has become an important
problem in the field of urban rail transit [2]. In recent years, scholars have conducted in-depth research on passenger flow
prediction [3], passenger behavior analysis [4], station operation optimization [5], and passenger control strategies [6], and have
made significant progress. For example, Abu-Khader et al. discussed key issues such as operation scheduling, station facility design,
and transfer hub optimization, providing an important reference for improving station traffic efficiency [7]. Strategies proposed by
scholars such as flow restriction, guiding and diversion [8] have important significance for improving the efficiency and safety of
high-density passenger flow in stations.
Bidirectional flow widely exists in places such as transfer channels of subway hub stations, crosswalks, and shopping plazas.
Its movement patterns are more complex than one-way flow, and it often produces significant conflict effects [9]. In recent years,
with the continuous development of pedestrian flow theory and analysis methods, bidirectional flow, as a typical pedestrian flow
organization form, has gradually become a research hot spot [10]. In terms of theoretical research, Hughes [9,11] proposed
mathematical equations to describe two-dimensional pedestrian flow, and conducted an in-depth analysis of the interaction
mechanism between bidirectional pedestrian flows. Blue et al. [12] used a cellular automaton model to conduct microscopic
simulations of crowd movements in a bidirectional channel. The research showed that a set of simple rules can effectively capture
the behavior of pedestrians at the microscopic level and reproduce the dynamic characteristics at the macroscopic level. Zhang
et al. [13] showed that the basic shape of bidirectional pedestrian flow is significantly different from that of one-way flow under high
crowd density conditions through experiments. Based on the interaction between bidirectional pedestrian flows, Feliciani et al. [14]
divided the bidirectional flow movement process into five stages, namely one-way free flow, route formation, full bidirectional flow,
route release and one-way free flow, revealing the characteristics of dynamic evolution rules in bidirectional flows. Ye et al. [15]
experimentally studied the characteristics of bidirectional pedestrian flow in a corner channel and found that its density, speed, and
flow cross section were significantly different from those in a straight channel. In addition, Qiao et al. [16] studied the speed and
transfer characteristics of bidirectional pedestrian flow in rail transit based on experiments, and proposed a management strategy of
setting railings based on passenger flow proportions, which can effectively alleviate forward flow conflicts and optimize pedestrian
traffic efficiency. Taken together, reasonable bidirectional traffic structures and management measures can effectively improve
crowd efficiency and reduce traffic safety hazards.
Setting up obstacles or diversion devices in crowded areas can not only affect the location distribution and path selection of
people, but also effectively alleviate passenger congestion and play a role of physical intervention. Around this topic, scholars have
made many progresses in theoretical models, experimental analysis, numerical simulation and practical applications. In terms of
theoretical research, the main focus is on modeling crowd movement under the influence of different diversion facilities based on
microscopic pedestrian dynamics models such as social force models, cellular automaton models, and agent-based models [17]. For
example, Helbing et al. [18] analyzed the impact of the shape and position of diversion railings on exit congestion through a social
3

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
force model, while R. Alizadeh [19] found that diversion railings can significantly shorten evacuation time based on a static cellular
automaton model.
In terms of experimental research, the main focus is on analyzing the impact of diversion facilities through real-life experiments.
For example, Hughes [11] verified that diversion railings can reduce the density of people in the area and shorten the travel time.
Nishinari et al. [20] found that railings can disperse passengers and reduce conflicts. Yanagisawa et al. [21] and Sun et al. [22]
pointed out that placing obstacles or setting up funnel-shaped railings at the entrance can accelerate the flow of people in the
bottleneck area and optimize flow control. In terms of numerical simulation, scholars mainly use existing pedestrian dynamics
software such as PathFinder, MassMotion, Anylogic [23–25] to conduct traffic simulation analysis under different diversion facilities.
For example, Wu [26] conducted simulation experiments based on the scenario constructed by Pathfinder and found that the L-
shaped diversion railings set up in the inbound passage had a significant impact on the evacuation time, and the length setting of
the railings in different sections could optimize the evacuation efficiency. Li [27] simulated the passenger organization of subway
stations based on AnyLogic. The results showed that the setting form of railings significantly affected pedestrian density, walking
speed and evacuation efficiency, and reasonable setting of railings can effectively optimize the passenger organization in subway
stations. Wang et al. [28] revealed that the buffer zone formed by setting up railings can have a potential positive impact on crowd
evacuation based on MassMotion simulation experiments.
In the subway station scenario, scholars have verified the positive role of diversion facilities in alleviating high-density passenger
congestion from multiple perspectives, providing important support for practical application design. For example, MU et al. [29]
proposed a method to improve evacuation efficiency by studying the setting method and length of diversion railings. Liang et al. [30]
improved the quality of traffic service at the unevenly distributed exits of subway stations by optimizing the layout of diversion
devices. Wu et al. [31] and Chen et al. [32] further pointed out that railings can balance the utilization of exit resources in the early
stage of evacuation and can effectively alleviate congestion at bottlenecks. However, these studies mostly focused on the analysis
of static diversion devices or fixed characteristic facilities, making it difficult to achieve dynamic optimization and adjustment of
passenger flow in subway stations.
Solutions driven by advanced technologies such as communication systems [33–35], crowd detection [36] and guidance
systems [37] have become potential tools for intelligent passenger flow management [38]. The combined application of sensors, con-
trollers, drive devices and lifting diversion facilities can provide a new intervention mechanism for passenger flow control [39,40].
It is possible to monitor the environment in real time and generate appropriate commands to achieve the goal of safe and efficient
passage, by developing an active command-driven intelligent control system for diversion facility movements. As an important means
of adaptive physical intervention, the dynamic diversion system has a significant impact on exit selection optimization [41], path
planning [42] and pedestrian flow speed intervention [43]. Therefore, it is necessary to conduct in-depth research on the impact of
dynamic railings on the movement trajectory and density distribution of bidirectional passenger flow in the channel, identify the
key factors affecting traffic efficiency, and explore appropriate adaptive intervention mechanisms to ensure that people can pass
through the channel efficiently and orderly.
In terms of passenger control at subway stations, proportional integral derivative control [44], fuzzy logic control [45], etc.
may be effective technical methods. However, MPC is considered to be an ideal choice for pedestrian flow management due to its
sensitivity to dynamic characteristics and adaptability to nonlinear systems [46]. MPC can predict the future behavior of the system
through mathematical models and generate optimal control strategies to achieve optimization goals while satisfying constraints.
For example, Lopez-Carmona et al. proposed an adaptive guidance system based on MPC [43], which effectively alleviated the
congestion problem in the bottleneck area by generating optimal distance keeping instructions. Ref. [47] analyzed the impact of
using continuous and discrete control instructions on pedestrian evacuation by comparing linear and nonlinear MPC controllers,
and found that MPC controllers with discrete instructions were very suitable for actual pedestrian flow control systems, and density
output control was more popular than crowd pressure. In addition, Ref. [48] studied the multi-input single-output prediction model
through a data-driven method and found that the linear state space model performed best in the evacuation scenario, which was
of great significance for improving the application of MPC in pedestrian flow regulation. The above studies provide new ideas for
solving the problem of high-density crowds. However, their main methods are to alleviate congestion by controlling crowd behaviors,
such as adjusting the moving speed or maintaining the distance between people. Generally, crowd movement has strong initiative
and uncertainty, and this method may be difficult to implement in the field. Therefore, this paper proposes an innovative method
based on adaptive regulation of diversion railings to alleviate the conflict problem of high-density crowds in bidirectional channels
and effectively reduce the congestion pressure.
In summary, although existing research has achieved significant progress in optimizing static guide facilities and modeling
pedestrian behaviors, but it faces two critical limitations: (i) static railings cannot adapt to the dynamic spatiotemporal variations
in pedestrian flow, leading to delayed regulation; (ii) behavior control methods depend on pedestrian compliance, constraining
their practical effectiveness. The MPC method has received widespread attention due to its significant advantages in dynamic
prediction and optimization, but it is rarely used for: (i) real-time regulation in high-density two-way passenger flow environments;
(ii) optimizing facility location and matching trigger time based on passenger flow fluctuations; (iii) improvement of the overall
traffic efficiency and safety of the crowd movement system. These problems are particularly significant in the control of high-density
bidirectional passenger flows in subway stations. Therefore, this paper mainly focuses on these issues and proposes a solution suitable
for security control of high-density bidirectional flows. By integrating real-time sensing, dynamic prediction, and optimization, this
study could achieve closed-loop management of bidirectional pedestrian flows in metro stations. It overcomes the dual limitations of
passive response in traditional static facilities and the challenges in implementing behavior control, providing an innovative solution
for active and safe passenger management and control.
4

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 3. The overall framework of the paper.
3. Methodology
This section first introduces the process of acquiring experimental data and the steps of pre-processing the data. This process
aims to detrend the experimental data and lay a data foundation for subsequent system identification. Subsequently, the crowd
dynamic system identification modeling and related model performance evaluation indicators are elaborated in detail. Finally, the
railing controller is designed based on the model identification results, and the anti-interference performance of the controller is
verified by increasing the output interference. Fig. 3 shows the overall framework of this study, which briefly outlines the whole
process from data acquisition, pre-processing, system identification to controller design and verification.
5

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 4. Schematic diagram of the application of diversion railings in a bidirectional flow channel.
3.1. Crowd motion evolution data generation and pre-processing
In order to analyze the role of dynamic diversion railings in high-density bidirectional flows, crowd dynamics simulation software
is considered to be used to model this scenario. According to the characteristics and advantages of different software, this paper
chooses to use the MassMotion software [49], which has a flexible modeling and has been verified to be effective in simulating
passenger movements in subway stations [50]. The pedestrian movement in MassMotion software is based on the social force
model [51], and has an automatic path finding function based on the travel cost, which can simulate complex types of scenes
and crowds. MassMotion has been widely used in the design, optimization and evaluation of facilities in large public buildings such
as stadiums, theaters and transportation hubs [52].
In the bidirectional flow channel shown in Fig.  4, it is assumed that the railings at different internal partition positions can
be automatically raised and lowered according to the traffic demand of the crowds on both sides, and the passenger movement is
mathematically modeled by the social force model shown in Eqs. (1)–(4).
𝑑𝜈⃗
| ⎧ 𝑚 𝑖 =𝑓⃗ | ∑                 | 𝑓⃗ ∑ | 𝑓⃗ +𝜁 |     |     |     |     |     |
| --------- | ----------------- | ---- | ----- | --- | --- | --- | --- | --- |
| ⎪ 𝑖       | 𝑤𝑖𝑙𝑙 +            | 𝑖𝑗 + | 𝑖𝑤    |     |     |     |     | (1) |
| 𝑑𝑡        | 𝑗(≠𝑖)             |      |       |     |     |     |     |     |
| ⎪         |                   | 𝑊    |       |     |     |     |     |     |
| ⎪         | 𝜈0(𝑡)𝑒⃗0(𝑡)−𝜈⃗(𝑡) |      |       |     |     |     |     |     |
𝑖
| ⎪ 𝑓⃗ =𝑚 | 𝑖 𝑖 |     |     |     |     |     |     | (2) |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- |
| ⎨ 𝑤𝑖𝑙𝑙  | 𝑖 𝜏 |     |     |     |     |     |     |     |
| ⎪       | 𝑖   |     |     |     |     |     |     |     |
⎪ 𝑓⃗ =𝑓⃗𝑝𝑠𝑦+𝑓⃗𝑡𝑜𝑢𝑐ℎ={𝐴 exp[(𝑟 −𝑠 )∕𝐵]+𝑘𝑔(𝑟 −𝑠 )}𝑛⃗ +𝜅𝑔(𝑟 −𝑠 )Δ𝜈 ⃗𝑡 (3)
| ⎪ 𝑖𝑗 𝑖𝑗 | 𝑖𝑗  | 𝑖   | 𝑖𝑗 𝑖𝑗 | 𝑖   | 𝑖𝑗 𝑖𝑗 𝑖𝑗 | 𝑖𝑗 𝑖𝑗 | 𝑖𝑗 𝑖𝑗 |     |
| ------- | --- | --- | ----- | --- | -------- | ----- | ----- | --- |
⎪ 𝑓⃗ ={𝐴 exp[(𝑟 −𝑠 )∕𝐵]+𝑘𝑔(𝑟 −𝑠 )}𝑛⃗ −𝜅𝑔(𝑟 −𝑠 )(𝜈⃗ ⋅⃗𝑡 )⃗𝑡 (4)
| ⎩ 𝑖𝑤 | 𝑖 𝑖 | 𝑖𝑤 𝑖 | 𝑖 𝑖𝑤 | 𝑖𝑤  | 𝑖 𝑖𝑤 | 𝑖 𝑖𝑤 𝑖𝑤 |     |     |
| ---- | --- | ---- | ---- | --- | ---- | ------- | --- | --- |
Here, 𝑓⃗  is the pedestrian’s self-driven force, also known as desired force, expressed as Eq. (2). 𝑓⃗  is the interaction force
𝑤𝑖𝑙𝑙 𝑖𝑗
between pedestrians, reflecting the influence of people around on the current pedestrian, which is mainly composed of the repulsive
force 𝑓⃗𝑝𝑠𝑦 generated by the pedestrian’s psychological factors and the squeezing force and friction force 𝑓⃗𝑡𝑜𝑢𝑐ℎ between pedestrians.
𝑖𝑗 𝑖𝑗
𝑓⃗  is the force between pedestrians and obstacles, reflecting the impact of obstacles around on the current pedestrian movement.
𝑖𝑤
𝜁 is the random force that pedestrians may be subject to during movements, reflecting the uncertainty of movement behaviors.
𝑚 is the mass of pedestrian 𝑖, 𝜈0 is the desired speed of pedestrian 𝑖, 𝑒⃗0 is the unit vector in the desired direction of pedestrian
| 𝑖   |     | 𝑖   |     |     |     | 𝑖   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
𝑖, 𝜏 is the reaction time of pedestrian 𝑖 to adjust the speed during movements, and 𝜈⃗ is the velocity vector of pedestrian 𝑖. 𝐴
| 𝑖   |     |     |     |     |     |     | 𝑖   | 𝑖   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
and 𝐵 are the position parameters of pedestrian 𝑖, 𝑟 = 𝑟 +𝑟 , and 𝑟 and 𝑟  are the body radius of pedestrian 𝑖 and pedestrian
| 𝑖   |     |     |     | 𝑖𝑗  | 𝑖 𝑗 | 𝑖 𝑗 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
=‖ ‖
𝑗 respectively. 𝑠 𝑖𝑗 ‖𝑟⃗ 𝑖 −𝑟⃗ 𝑗 ‖, which is the distance between pedestrian 𝑖 and pedestrian 𝑗. 𝑛⃗ 𝑖𝑗  is the unit vector pointing from
|     | ‖   | ‖   |     |     |     |     | {   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
𝑥,𝑟 −𝑠 >0
pedestrian 𝑗 to pedestrian 𝑖. 𝑘 is the squeezing coefficient, and 𝜅 is the friction coefficient. 𝑔(𝑥)= 𝑖𝑗 𝑖𝑗 , 𝛥𝜈 =(𝜈⃗ −𝜈⃗)⋅⃗𝑡 ,
|     |     |     |     |     |     |     | 0,𝑟 −𝑠 ≤0 𝑖𝑗 𝑗 | 𝑖 𝑖𝑗 |
| --- | --- | --- | --- | --- | --- | --- | -------------- | ---- |
𝑖𝑗 𝑖𝑗
| and ⃗𝑡 =(−𝑛2,𝑛1). The definition of parameters in 𝑓⃗ |     |     |     |     |  is similar to that in 𝑓⃗ |      |     |     |
| ---------------------------------------------------- | --- | --- | --- | --- | ------------------------- | ---- | --- | --- |
| 𝑖𝑗 𝑖𝑗 𝑖𝑗                                             |     |     |     | 𝑖𝑤  |                           | 𝑖𝑗 . |     |     |
Based on the simulation scenario shown in Fig.  4, a bidirectional traffic simulation experiment was conducted under different
railing positions, mainly identifying the two signals of the width 𝑤(𝑡) of the railing from one side of the channel and the difference
in crowd density 𝑑𝑠(𝑡) on both sides of the railing. Among them, 𝑤(𝑡) is composed of the 𝑤 1 , 𝑤 2 , and 𝑤 3  sequences in the figure,
and 𝑑𝑠(𝑡) is the density differences on both sides of the railing when the railing is in the 𝑤 , 𝑤 , and 𝑤  states, respectively. In the
1 2 3
6

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 5. System identification process.
subsequent system identification process, 𝑤(𝑡) and 𝑑𝑠(𝑡) need to be detrended. We use the processed signal as the input signal 𝑟(𝑡) of
the identification model and 𝑑(𝑡) as the output signal to accurately reflect the impact of the dynamic railing in the channel on the
crowd’s passage status. In order to be close to the actual scene, the input signal needs to avoid large changes. Therefore, this paper
sets the absolute value of the difference between two adjacent input signals to not exceed 1. This processing method effectively
avoids drastic mutations in the signal and ensures the smoothness and continuity of the input signal.
The input and output variables are recorded at a uniform sampling interval during the simulation time period, thereby obtaining
a vector of experimental measurement values, as shown in Eqs. (5) and (6).
| 𝑅 =[𝑟(𝑇 | ),𝑟(2𝑇 ),𝑟(3𝑇 | ),…,𝑟(𝑖𝑇 )],𝑖=1⋯𝑁 |     |     | (5) |
| ------- | ------------- | ----------------- | --- | --- | --- |
| 𝑚𝑒𝑎𝑠    | 𝑠 𝑠 𝑠         | 𝑠                 |     |     |     |
| 𝐷 =[𝑑(𝑇 | ),𝑑(2𝑇 ),𝑑(3𝑇 | ),…,𝑑(𝑖𝑇 )],𝑖=1⋯𝑁 |     |     | (6) |
| 𝑚𝑒𝑎𝑠    | 𝑠 𝑠           | 𝑠 𝑠               |     |     |     |
Here, 𝑅  is the vector of experimental measurement input value after data pre-processed, 𝐷  is the experimental
| 𝑚𝑒𝑎𝑠 |     |     |     | 𝑚𝑒𝑎𝑠 |     |
| ---- | --- | --- | --- | ---- | --- |
measurement output value obtained by detrending pre-processing method, 𝑇  is the sampling interval time, and 𝑁𝑇  is the last
𝑠 𝑠
sampling time.
3.2. Data driven-based system identification model development
System identification is the process of establishing a dynamic mathematical model through experimental data [53]. Its core is to
use the observed data and a specific algorithm to determine a mathematical model that can accurately describe the behavior of the
physical system. The constructed model can be widely used in fields such as system control, behavior prediction and performance
analysis, which is beneficial to in-depth understanding and optimization of system operation. For the bidirectional crowd motion
system in the channel, since the motion behavior is affected by subjective consciousness and the motion rule is relatively complex, it
is often difficult to derive an accurate mathematical model through theoretical analysis alone. The data-driven system identification
method avoids in-depth analysis of the system mechanism and provides an effective solution for the modeling of such complex
systems. The process framework used in the system identification process is shown in Fig.  5.
3.2.1. Identification model
In order to enable the effective design of an MPC controller in a bidirectional pedestrian flow scene, an appropriate dynamic
model should be established. Given the unknown physical mechanisms of the system, this study adopts a black-box identification
approach to construct an input–output relationship model based on experimental data. The objective is to obtain a prediction model
with a simple structure and high fitting accuracy, ultimately providing strong support for the design of the MPC controller.
(a) Linear polynomial model identification
The general form of the linear polynomial model for a single-input single-output system is shown in Eq. (7).
|           | 𝐵(𝑧)       | 𝐶(𝑧) |     |     |     |
| --------- | ---------- | ---- | --- | --- | --- |
| 𝐴(𝑧)𝑑(𝑡)= | 𝑟(𝑡−𝑛 𝑘 )+ | 𝜉(𝑡) |     |     | (7) |
|           | 𝐹(𝑧)       | 𝐷(𝑧) |     |     |     |
Here, 𝐴(𝑧), 𝐵(𝑧), ...are polynomials with orders 𝑛 , 𝑛 , ...respectively. Such as, 𝐴(𝑧)=1+𝑎 𝑧−1+𝑎 𝑧−2+⋯+𝑎 𝑧−𝑛𝑎 is used to
|     |     |     | 𝑎 𝑏 | 1 2 | 𝑛𝑎  |
| --- | --- | --- | --- | --- | --- |
describe the dependency of the output on its past values. The coefficient 𝑎 determines the system’s memory property. A larger 𝑎
𝑖 𝑖
indicates a stronger dependency on past outputs, resulting in a slower response decay. Conversely, if 𝑎 is close to zero, the system
𝑖
exhibits strong forgetfulness, leading to a more immediate response. 𝐵(𝑧) describes the influence of the input on the output, while
𝐹(𝑧)
𝐶(𝑧) describes the impact of noise on the output. 𝑛
 is the input delay, and 𝜉(𝑡) is the white noise term.
| 𝐷(𝑧) |     |     | 𝑘   |     |     |
| ---- | --- | --- | --- | --- | --- |
7

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 1
Different polynomial model structures.
|     |  Model |     |     |     | Equation |     |     |
| --- | ------ | --- | --- | --- | -------- | --- | --- |
|     |  ARX   |     |     |     |          |     |     |
𝐴(𝑧)𝑑(𝑡)=𝐵(𝑧)𝑟(𝑡−𝑛 𝑘)+𝜉(𝑡)
|     |  ARMAX  |     |     |     | 𝑘)+𝐶(𝑧)𝜉(𝑡)  |     |     |
| --- | ------- | --- | --- | --- | ------------ | --- | --- |
𝐴(𝑧)𝑑(𝑡)=𝐵(𝑧)𝑟(𝑡−𝑛
|     |  OE  |     |     |     | 𝑑(𝑡)= 𝐵( 𝑧 ) 𝑟(𝑡−𝑛 𝑘)+𝜉(𝑡) |     |     |
| --- | ---- | --- | --- | --- | -------------------------- | --- | --- |
𝐹 ( 𝑧 )
|     |  BJ |     |     |     | 𝐵( 𝑧 𝐶( 𝑧                |     |     |
| --- | --- | --- | --- | --- | ------------------------ | --- | --- |
|     |     |     |     |     | 𝑑(𝑡)= ) 𝑟(𝑡−𝑛 𝑘)+ ) 𝜉(𝑡) |     |     |
|     |     |     |     |     | 𝐹 ( 𝑧 ) 𝐷 ( 𝑧 )          |     |     |
In order to accommodate the complexity of crowd movements, this study explores four typical linear polynomial model structures,
namely the auto-regressive with extra inputs (ARX) model, the autoregressive moving average with exogenous inputs (ARMAX)
model, the Box–Jenkins (BJ) model, and the output-error (OE) model [43], as shown in Table  1.
(b) Linear discrete SS model identification The discrete time SS model is an important mathematical tool for describing dynamic
systems and is widely used in the field of system identification. Its general form can be expressed by Eq. (8).
𝑥(𝑘+1)=𝐴𝑥(𝑡)+𝐵𝑟(𝑡)+𝐾𝜉(𝑡)
(8)
𝑑(𝑡)=𝐶𝑥(𝑡)+𝐷𝑟(𝑡)+𝜉(𝑡)
Here, 𝐴, 𝐵, 𝐶, 𝐷, and 𝐾 are state space matrices and contain constraints between each other, which clearly define how the
internal state of the system changes over time and characterize the dynamic relationship between input, state, and output.
This study adopts three mainstream methods to achieve model identification, namely the subspace system identification
(SID) [54], the regularization model (REG) [55], and prediction error minimization (PEM) [56]. In the subsequent system
identification process, the canonical variate analysis (CVA) algorithm is selected as a representative approach within the SID
framework. For the PEM method, the Gauss–Newton (GN) algorithm is employed for iterative optimization. Additionally, a priori
covariance matrix (tuned/correlated, TC) is used as the regularization matrix/kernel [55] for identifying the regularized ARX model.
(c) Nonlinear ARX model (NLARX) identification
The NLARX model [57] extends the linear ARX model to the nonlinear case, and its time series structure is shown in Eq. (9).
| 𝑑(𝑡)=𝑓(𝑑(𝑡−1),…,𝑑(𝑡−𝑛 |     | ),𝑟(𝑡−𝑛 ),…,𝑟(𝑡−𝑛 | −𝑛 +1)). |     |     |     |     |
| --------------------- | --- | ----------------- | -------- | --- | --- | --- | --- |
|                       |     | 𝑎 𝑏               | 𝑘 𝑏      |     |     |     | (9) |
Here, the output 𝑑(𝑡) is determined by a limited number of historical inputs and outputs through the function 𝑓. 𝑛  is used to
𝑎
predict the coefficient of the past output item of the current output, and 𝑛  is used to predict the coefficient of the past input item
𝑏
of the current output. In particular, according to the characteristics of the crowd movement modeling scenario in the bidirectional
channel, this paper takes into account that there may be a certain delay between input and output, and uses the number of samples
𝑛  to represent it. This structure ensures that the system can effectively capture the dynamic relationship between input and output.
𝑘
In the identification process of the NLARX model, this paper draws on the parameters of the optimal ARX model as a foundation.
A Wavelet Network is employed as the mapping function for the output function, and the model parameter estimation is performed
by using the GN algorithm.
3.2.2. Evaluation metrics of identification model
After completing model identification, it is necessary to systematically evaluate the identified model with the help of a series
of model evaluation metrics. In this paper, we use evaluation indicators, namely final prediction error (FPE) given in Eq. (10),
normalized root mean squared error (NRMSE) given in Eq. (11), mean-square error (MSE) given in Eq. (12), Akaike’s information
criterion (AIC) given in Eq. (13), small sample-size corrected Akaike’s information criterion (AICc) given in Eq. (14), normalized
measure of Akaike’s information criterion (nAIC) given in Eq. (15), and Bayesian information criterion (BIC) given in Eq. (16) [58]
to comprehensively analyze and compare model performance.
The function and performance of FPE, NRMSE, MSE, AIC, AICc, nAIC and BIC are listed in Table  2.
𝑛𝑝
1 1+
| 𝐹𝑃𝐸=𝑑𝑒𝑡( | 𝐸𝑇𝐸)( | 𝑁 ). |     |     |     |     | (10) |
| -------- | ----- | ---- | --- | --- | --- | --- | ---- |
𝑁 𝑛𝑝
1−
𝑁
|     |     | ∥𝑑 −𝑑 | ∥   |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- |
𝑚𝑒𝑎𝑠𝑢𝑟𝑒𝑑 𝑚𝑜𝑑𝑒𝑙
| 𝐹𝑖𝑡𝑃𝑒𝑟𝑐𝑒𝑛𝑡=100×(1− |     |       | ).  |     |     |     | (11) |
| ------------------ | --- | ----- | --- | --- | --- | --- | ---- |
|                    |     | ∥𝑑 −𝑑 | ∥   |     |     |     |      |
𝑚𝑒𝑎𝑠𝑢𝑟𝑒𝑑 𝑚𝑒𝑎𝑠𝑢𝑟𝑒𝑑
|      | 1 ∑ 𝑁      |     |     |     |     |     |      |
| ---- | ---------- | --- | --- | --- | --- | --- | ---- |
| 𝑀𝑆𝐸= | 𝑒𝑇(𝑡)𝑒(𝑡). |     |     |     |     |     | (12) |
𝑁
𝑡=1
|           | ( (1 | ))       | (               | )   |     |     |      |
| --------- | ---- | -------- | --------------- | --- | --- | --- | ---- |
| 𝐴𝐼𝐶=𝑁∗𝑙𝑜𝑔 | 𝑑𝑒𝑡  | 𝐸𝑇𝐸 +2∗𝑛 | +𝑁 𝑛 ∗log(2𝑛)+1 | .   |     |     | (13) |
|           | 𝑁    | 𝑝        | 𝑑               |     |     |     |      |
(𝑛 +1)
| 𝐴𝐼𝐶𝑐=𝐴𝐼𝐶+2∗𝑛 | ∗   | 𝑝 . |     |     |     |     | (14) |
| ------------ | --- | --- | --- | --- | --- | --- | ---- |
𝑝
|          |      | (𝑁−𝑛 𝑝 −1) |     |     |     |     |      |
| -------- | ---- | ---------- | --- | --- | --- | --- | ---- |
|          | ( (1 | )) 2∗𝑛     |     |     |     |     |      |
|          | 𝐸𝑇𝐸  | 𝑝          |     |     |     |     |      |
| 𝑛𝐴𝐼𝐶=𝑙𝑜𝑔 | 𝑑𝑒𝑡  | + .        |     |     |     |     | (15) |
|          | 𝑁    | 𝑁          |     |     |     |     |      |
8

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 2
Function and performance of different evaluation indicators.
|  Evaluation  | Effect |     |     |     | Performance |     |
| ------------ | ------ | --- | --- | --- | ----------- | --- |
indicators
 FPE It not only focuses on the model’s fit to the training data, but  The smaller the FPE value, the better the model maintains
also penalizes the model’s complexity to prevent the model  generalization ability while fitting the data, and the stronger
|     | from overfitting. |     |     |     | the prediction ability. |     |
| --- | ----------------- | --- | --- | --- | ----------------------- | --- |
 NRMSE It measures the error between the model output and the real  The larger the NRMSE value, the closer the model prediction
data. It does not depend on the data dimension, making it  value is to the actual value and the higher the fitting
easy to compare model performance across datasets.
accuracy.
 MSE It directly reflects the degree of fit of the model to the  The smaller the MSE value, the lower the fitting error of the
training data and is the basis for calculating the FPE and
model.
NRMSE indicators.
 AIC It is used to weigh the complexity of the identified model and  The smaller the AIC, the better the model is in terms of
the quality of model fitting, focusing more on predictive  simplicity while maintaining higher fitting accuracy.
ability.
 AICc It addresses the issue of insufficient penalty for model  The smaller the AICc, the better the model can fit and
complexity under small sample conditions. generalize even with small samples.
 nAIC It makes AIC comparable between different datasets or models,  The smaller the nAIC value, the better the balance between
|     | helping intuitively assess relative advantages. |     |     |     | model fit and complexity. |     |
| --- | ----------------------------------------------- | --- | --- | --- | ------------------------- | --- |
 BIC It tends to choose simple models, suitable for finding  It indicates the balance between model fit and complexity.
candidate models close to the truth.
|           | ( (1    | ))  | (            | )           |     |      |
| --------- | ------- | --- | ------------ | ----------- | --- | ---- |
| 𝐵𝐼𝐶=𝑁∗𝑙𝑜𝑔 | 𝑑𝑒𝑡 𝐸𝑇𝐸 | +𝑁∗ | 𝑛 ∗log(2𝜋)+1 | +𝑛 ∗log(𝑁). |     | (16) |
|           | 𝑁       |     | 𝑑            | 𝑝           |     |      |
Here, 𝑛  is the number of free parameters in the model, and 𝑁 is the number of samples in the estimation data set. 𝐸 is the 𝑁×𝑛
| 𝑝   |     |     |     |     |     | 𝑑   |
| --- | --- | --- | --- | --- | --- | --- |
matrix of prediction error, and 𝑛  is the number of output channels. 𝑑𝑒𝑡(1𝐸𝑇𝐸) describes the model accuracy, and (1+ 𝑛𝑝)∕(1− 𝑛𝑝)
𝑑
|     |     |     |     | 𝑁   | 𝑁   | 𝑁   |
| --- | --- | --- | --- | --- | --- | --- |
describes the complexity of the model. 𝑑 𝑚𝑒𝑎𝑠𝑢𝑟𝑒𝑑  is the measured output density, 𝑑 𝑚𝑜𝑑𝑒𝑙  is the predicted response of the identification
model, 𝑑 𝑚𝑒𝑎𝑠𝑢𝑟𝑒𝑑  is the average of the measured output density, and  ‖∙‖  is the 2-norm of the vector. 𝑒(𝑡) represents the difference
between the true value and the predicted value.
3.3. Design of MPC controller for railing control
MPC can predict the system output in the future based on the system model and solve the optimal control problem in the receding
horizon under the system constraints to determine the next control action. This paper proposes an MPC controller for railing control.
Among which, the crowd evolution system model of the bidirectional flow channel under the action of the railing obtained by
identification is used as the prediction model and the controlled object in the control loop. MPC can solve the quadratic optimization
problem based on the prediction by using the railing position signal as the decision variable, thereby achieving efficient and accurate
railing control. At each time step, MPC updates the control law through iterative optimization, as shown in Fig.  6. The receding
horizon control problem can be transformed into an open-loop optimization at each time step, and finally the optimal control input
sequence 𝑟 is obtained as shown in Fig.  6(b). Starting from the latest measurement, the control input sequence represented by the
light blue solid line is optimized within the control range according to the predicted future output represented by the red solid line,
so that the controlled object is driven to the first input in the set value sequence represented by the green dashed line and takes
effect. Among them, the first input is represented by a red five-pointed star.
(1𝑥𝑇𝐻𝑥+𝑓𝑇𝑥), and is
MPC requires converting the linear optimization problem into a general form of QP problem, i.e., 𝑀𝑖𝑛
𝑥 2
subject to the linear inequality 𝐴𝑥≤𝑏. Since our railing control instructions are discrete instructions, the problem can be converted
into a mixed integer quadratic programming (MIQP) problem for MPC problems with finite discrete control sets. The typical MIQP
problem is the same as the QP problem, but 𝑥∈Z (𝑥 is an integer variable).
In the control problem of the diversion railing, we define the cost function 𝐽 to be optimized as shown in Eq. (17), which
includes the input reference tracking term, the control variable movement suppression term, and the slack variables that quantify
the violation of the existing variable constraints.
| 𝐽(𝑧 )=𝐽 | (𝑧 )+𝐽 (𝑧 )+𝐽 | (𝑧 ). |     |     |     | (17) |
| ------- | ------------- | ----- | --- | --- | --- | ---- |
| 𝑘       | 𝑑 𝑘 𝛥𝑟 𝑘      | 𝜀 𝑘   |     |     |     |      |
Here, 𝐽 (𝑧 ) is to ensure that the controller must keep the output of the controlled object equal to or close to the crowd density
| 𝑑 𝑘 |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
difference we set, which is specifically defined by Eq. (18).
|     | {   |     | }2  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
∑ 𝑝 𝑙 𝑑
| 𝐽 (𝑧 )= | 𝑖 [𝑟(𝑘+ℎ|𝑘)−𝑑(𝑘+ℎ|𝑘)] |     | .   |     |     | (18) |
| ------- | --------------------- | --- | --- | --- | --- | ---- |
| 𝑑 𝑘     | 𝑠 𝑑                   |     |     |     |     |      |
ℎ=1
Here, 𝑘 is the current control interval. 𝑝 is the number of intervals, i.e., the prediction range. 𝑧 𝑘  is the MIQP decision variable,
defined by 𝑧𝑇 = {𝑟(𝑘|𝑘),𝑟(𝑘+1|𝑘),…,𝑟(𝑘+𝑁 −1|𝑘),𝜀 }. 𝑑(𝑘+ℎ|𝑘) and 𝑟(𝑘+ℎ|𝑘) are the output prediction value and output
| 𝑘   |     |     | 𝑝   | 𝑘   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
9

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 6. MPC application for bidirectional flow management.
reference value in the ℎth prediction step, respectively. 𝑠𝑑 is the output proportional coefficient, and 𝑙𝑑 is the weight for adjusting
ℎ
the output of the controlled object in the ℎth prediction step. 𝜀  is the slack variable of the control interval 𝑘.
𝑘
) can be used to adjust discrete data sets to ensure that the input data varies within the data set.
𝐽 𝛥𝑟 (𝑧 𝑘
|     | 𝑝−1{  |                         |     |     | }2  |     |     |      |
| --- | ----- | ----------------------- | --- | --- | --- | --- | --- | ---- |
|     | ∑     | 𝑙 𝛥 𝑟                   |     |     |     |     |     |      |
| 𝐽   | (𝑧 )= | ℎ [𝑟(𝑘+ℎ|𝑘)−𝑟(𝑘+ℎ−1|𝑘)] |     |     |     | .   |     | (19) |
| 𝛥𝑟  | 𝑘     | 𝑠 𝑟                     |     |     |     |     |     |      |
Here, 𝑟(𝑘+ℎ|𝑘) and 𝑟(𝑘+ℎ−1|𝑘) represent the control action in adjacent control intervals. 𝑠𝑟 is the proportional coefficient of  ℎ=0
the input variable, and 𝑙𝛥𝑟 is the weight of the output variable in the ℎth prediction step.
| ) shown in Eq. (20) is the condition where there is a feasible QP solution in the case of constraint violation. The MPC  |     | ℎ   |     |     |     |     |     |     |
| ------------------------------------------------------------------------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- |
𝐽 𝜀 (𝑧 𝑘
controller uses a dimensionless, non-negative slack variable 𝜀 𝑘  to quantify the worst constraint violation, and 𝜌 𝜀  is the constraint
violation penalty weight.
| 𝐽 (𝑧 | )=𝜌 | 𝜀2. |     |     |     |     |     | (20) |
| ---- | --- | --- | --- | --- | --- | --- | --- | ---- |
| 𝜀    | 𝑘 𝜀 | 𝑘   |     |     |     |     |     |      |
For the constraints of the MPC controller, we mainly configure the output limit and input increment limit constraints of the
controlled object, and set the constraints shown in Eqs. (21)–(22).
| 𝑑 𝑚𝑖𝑛 | (ℎ) |         | 𝑑(𝑘+ℎ|𝑘)    | 𝑑 𝑚𝑎𝑥 | (ℎ)    |                 |            |      |
| ----- | --- | ------- | ----------- | ----- | ------ | --------------- | ---------- | ---- |
|       | −𝜀  | 𝑉𝑑 (ℎ)≤ |             | ≤     | +𝜀 𝑉𝑑  | (ℎ), ℎ=1,2,…,𝑝. |            | (21) |
|       | 𝑠𝑑  | 𝑘 𝑚𝑖𝑛   | 𝑠𝑑          | 𝑠𝑑    | 𝑘      | 𝑚𝑎𝑥             |            |      |
| 𝛥𝑟    | (ℎ) |         |             |       | 𝛥𝑟 (ℎ) |                 |            |      |
|       | 𝑚𝑖𝑛 | 𝑉𝛥𝑟(ℎ)≤ | 𝛥𝑟(𝑘+ℎ−1|𝑘) | ≤     | 𝑚𝑎𝑥    | 𝑉𝛥𝑟             |            |      |
|       | −𝜀  | 𝑘       |             |       |        | +𝜀 𝑘 (ℎ),       | ℎ=1,2,…,𝑝. | (22) |
|       | 𝑠𝑟  | 𝑚𝑖𝑛     | 𝑠𝑟          |       | 𝑠𝑟     | 𝑚𝑎𝑥             |            |      |
10

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Here, the parameter 𝑉𝑑∕𝛥𝑟 is a dimensionless controller constant similar to the weight of the value function, which is used
𝑚𝑖𝑛∕max
for constraint softening and indicates the relative size of the tolerable constraint violation. When 𝑉𝑑∕𝛥𝑟 = 0, it means that the
𝑚𝑖𝑛∕max
constraint violation is not allowed, that is, the hard constraint. It should be pointed out that since our input is of finite discrete
order of magnitude, the cost function does not contain any performance measurement for the input variable.
There are four main methods for solving MIQP problems [59], namely the branch & bound method (B&B), cutting plane method,
decomposition method, and logic-based method. Among which, the B&B method is a relatively effective method for solving MIQP
problems. By determining the optimal action set 𝑟̄∗ ={𝑟(𝑘),𝑟(𝑘+1),…,𝑟(𝑘+𝑁 −1)} for each control interval 𝑘, the value 𝑤(𝑘) is
𝑘 𝑝
extracted from it as the input of the controlled object until the next interval.
In the crowd evolution system of a bidirectional flow channel under the action of a railing, the integral of absolute error (IAE)
shown in Eq. (23) is used to evaluate the performance of the controller under different prediction models. This performance indicator
mainly focuses on the accumulation of errors and can reflect the performance of the system dynamic process. The smaller the IAE
value, the smaller the cumulative error of the system operation, indicating that the damping and transient response of the system
are better; otherwise, the worse.
∑
𝑁𝑠
𝐼𝐴𝐸= |𝑟(𝑘)−𝑑(𝑘)|. (23)
𝑘=1
Here, 𝑁 is the total number of sampling times in the entire simulation process.
𝑠
3.4. Traffic quality assessment model
3.4.1. Selection of evaluation metrics
In the process of evaluating traffic quality, three metrics are selected, namely the passenger transit time within the channel
(T), the absolute value of the pedestrian density difference between the two sides of the railings (C), and the pedestrian density
difference in the near-railing area (𝛥𝑅).
T is defined as the average time required for passengers to travel from the entrance to the exit of a bidirectional channel within
a metro station. A smaller 𝑇 suggests that passengers experience less interference from the railings or other passengers, indicating
higher traffic efficiency and a correspondingly lower level of safety risk. C is defined as the absolute difference in crowd density
b
fl
e
o
t
w
w e
d
e
i
n
st
t
r
h
ib
e
u
t
t
w
io
o
n ,
s id
C
e s
e f
o
fe
f
c
th
ti
e
v e
r
l
a
y
i li
e
n
v
g
a
s
l u
𝑐
a
=
te
|
s
𝑑 |
th
=
e
| |
s
𝑑
p
1
a
−
ti
𝑑
al
2 | |
r
=
eg
| | | |
u
𝐻 𝑝
l
1
a
1
ti
−
on
𝐻 𝑝 2 2
fu
| | | | .
n
A
ct
s
i o
a
n
k e
o
y
f
m
th
e
e
t ri
r
c
a i
f
l
o
in
r
g
c
s
h
.
a
A
ra c
s
t
m
er
a
i
l
z
l
i
e
n
r
g
C
th
i
e
n
e
d
q
ic
u
a
i
t
li
e
b
s
r i
a
u m
m o
o
r
f
e
p e
b
d
a
e
la
st
n
r
c
ia
e
n
d
utilization of walking space on both sides of the railings. Conversely, a larger C suggests an uneven distribution of pedestrian flow,
which may lead to an excessive density on one side and increase the risk of localized congestion.
In real-world operational scenes, passengers exhibit autonomous obstacle avoidance behavior, actively steering clear of moving
railings, which results in a relatively low rate of actual physical contact. Consequently, directly measuring the number of passengers
pushed by the railings presents certain challenges. 𝛥𝑅 is defined as the absolute difference in instantaneous crowd density within a
20 cm buffer zone on either side of the railings, calculated as 𝛥𝑅= | | 𝑁1 −𝑁2 | |, where 𝑁 and 𝑁 represent the number of individuals
in the buffer zones on each side of the railings, and 𝐴 and 𝐴 de | | n 𝐴 o 1 te th 𝐴 e 2 | | respective 1 areas of 2 these buffer zones. By adopting 𝛥𝑅
1 2
as an indirect metric of the pushing effect, this study innovatively quantifies the indirect impact of railings on crowd dynamics.
This approach not only circumvents the operational difficulties associated with direct observation but also sensitively reflects the
compression effect of dynamic railing adjustments on the crowd. A larger 𝛥𝑅 indicates a more pronounced compression effect of the
railings on the crowd, suggesting a higher potential risk of localized congestion. Conversely, a smaller 𝛥𝑅 implies less disturbance
to the crowd caused by the movement of the railings.
These three evaluation indicators not only take into account the feasibility of observation, but also accurately capture the
comprehensive regulatory effect of dynamic railings on passenger flows.
3.4.2. Metric weight analysis
For the weight setting of the three metrics T, C, and 𝛥𝑅, the analytic hierarchy process (AHP) and the criteria importance through
intercriteria correlation (CRITIC) method are combined to assign subjective and objective weights [60]. The AHP method uses a
pairwise comparison method to quantitatively evaluate the relative importance of factors at each level and calculates the weight
value based on the judgment matrix of the consistency test, thereby measuring the degree of influence of different factors [61]. A
pairwise comparison matrix, namely the judgment matrix, is established for the three metrics, as shown in Eq. (24). The Satty’s 1–9
scaling method [62] is used to construct the elements in the judgment matrix, as shown in Table 3.
⎡𝑞 11 𝑞 12 ⋯ 𝑞 1𝑛⎤
⎢ ⎥
⎢ 𝑞 21 𝑞 22 ⋯ 𝑞 1𝑛⎥, 𝑞 = 1 , 𝑞 ≠0 (24)
⎢ ⎢ ⋮ ⋮ ⋱ ⋮ ⎥ ⎥ 𝑖𝑗 𝑞 𝑗𝑖 𝑗𝑖
⎢𝑞 𝑞 ⋯ 𝑞 ⎥
⎣ 𝑛1 𝑛2 𝑛𝑚⎦
Here, 𝑛 is the number of indicators, 𝑞 indicates the importance of metric 𝑖 over metric 𝑗.
𝑖𝑗
After determining the judgment matrix, the weights of different metrics are calculated by the eigenvalue method. The eigenvector
is normalized through Eq. (25) by solving for the eigenvector corresponding to the maximum eigenvalue 𝜆 of the judgment matrix.
max
𝜔′
𝜔 = 𝑖 . (25)
𝑖 ∑𝑛 𝜔′
𝑗=1 𝑗
11

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 3
Relative importance meaning.
|     |  Relative importance | Description             |     |     |
| --- | -------------------- | ----------------------- | --- | --- |
|     |  1                   | Equal importance        |     |     |
|     |  3                   | Moderate importance     |     |     |
|     |  5                   | Strong importance       |     |     |
|     |  7                   | Very strong importance  |     |     |
|     |  9                   | Absolute importance     |     |     |
|     |  2, 4, 6, 8          | Intermediate values     |     |     |
Here, 𝜔′ represents the 𝑖th unnormalized component of the eigenvector corresponding to the maximum eigenvalue, and 𝜔
| 𝑖   |     |     |     | 𝑖   |
| --- | --- | --- | --- | --- |
denotes the subjective weight of the 𝑖th metric after normalization.
Due to the subjectivity inherent in determining the weights of evaluation metrics, inconsistencies in the judgment matrix may
lead to decision-making errors. Therefore, the consistency ratio 𝐶𝑅 as shown in Eq. (26) is employed to perform a consistency test.
𝜆 −𝑛
| 1   | max   |     |     |      |
| --- | ----- | --- | --- | ---- |
| 𝐶𝑅= | ⋅( ). |     |     | (26) |
| 𝑅𝐼  | 𝑛−1   |     |     |      |
Here, 𝑅𝐼 represents the random consistency index. 𝑅𝐼=0.52 for the 3rd-order judgment matrix used in this study [63].
When 𝐶𝑅 < 0.1, it indicates that the consistency level of the judgment matrix is within an acceptable range, allowing the
eigenvector of the judgment matrix to be used for calculating the weight vector. If 𝐶𝑅 > 0.1, it suggests that the constructed
judgment matrix contains logical errors.
The CRITIC method is an effective approach for determining the objective weights of metrics. This method evaluates the
importance of each metric in a comprehensive assessment by analyzing the degree of data variability within each metric and the
level of conflict between metrics [64]. Prior to applying the CRITIC method, it is typically necessary to normalize the raw data due
to the differing dimensions and units of the metrics. Since all metrics involved in this study are of the type where the smaller the
value, the better, the normalization processing method of negative metrics as shown in Eq. (27) is uniformly adopted.
𝑥 −𝑥
| 𝑥′ = max | 𝑖𝑗 . |     |     | (27) |
| -------- | ---- | --- | --- | ---- |
𝑖𝑗 𝑥 −𝑥
| max | min |     |     |     |
| --- | --- | --- | --- | --- |
Here, 𝑥′  represents the normalized value of the 𝑗th evaluation metric for the 𝑖th sample, while 𝑥 𝑖𝑗  denotes the raw data.
𝑖𝑗
Additionally, 𝑥  refers to the minimum value of the raw data, and 𝑥  indicates the maximum value of the raw data.
min max
A standardized data matrix is constructed by using the dimensionless processed metric data based on Eq. (28).
| 𝑥′    | ⋯ 𝑥′ |     |     |      |
| ----- | ---- | --- | --- | ---- |
| ⎛ 11  | 1𝑛 ⎞ |     |     |      |
| ⎜     | ⎟    |     |     |      |
| 𝑋′= ⋮ | ⋱ ⋮  |     |     | (28) |
| ⎜     | ⎟    |     |     |      |
| ⎜𝑥′   | ⎟    |     |     |      |
⋯ 𝑥′
| ⎝ 𝑝1 | 𝑝𝑛 ⎠ |     |     |     |
| ---- | ---- | --- | --- | --- |
Here, 𝑝 is the sample to be evaluated.
In the CRITIC method, the standard deviation is used to represent the variation in the values of different metrics, and the
| coefficient of variation 𝑆 |  for metric 𝑗 is calculated by Eq. (29).  |     |     |     |
| -------------------------- | ----------------------------------------- | --- | --- | --- |
𝑗
𝑝
⎧ 1∑
𝑥 = 𝑥′
| ⎪ 𝑗 𝑝 | 𝑖𝑗  |     |     |     |
| ----- | --- | --- | --- | --- |
⎪ 𝑖=1
| √   |            |     |     | (29) |
| --- | ---------- | --- | --- | ---- |
| ⎨   | (𝑥′ )2     |     |     |      |
| ⎪   | ∑𝑝 𝑖𝑗 −𝑥 𝑗 |     |     |      |
𝑆 =
| ⎪ 𝑗 | 𝑖=1 𝑝−1 |     |     |     |
| --- | ------- | --- | --- | --- |
⎩
The conflict between metrics 𝑅  is quantified by using the complement of the correlation coefficient and is defined by Eq. (30).
𝑗
𝑅  represents the degree of independence between a given metric and all other metrics.
𝑗
𝑝
∑
| 𝑅 = (1−𝑟 | )   |     |     | (30) |
| -------- | --- | --- | --- | ---- |
| 𝑗        | 𝑗𝑘  |     |     |      |
𝑘=1
Here, 𝑟  is the correlation coefficient between the 𝑗th metric and the 𝑘th metric.
𝑗𝑘
| The objective weight 𝜛 |  of metric j is calculated according to Eq. (31).  |     |     |     |
| ---------------------- | -------------------------------------------------- | --- | --- | --- |
𝑗
|      | 𝑆 𝑗 ⋅𝑅 𝑗 |     |     |      |
| ---- | -------- | --- | --- | ---- |
| 𝜛 =  |          |     |     | (31) |
| 𝑗 ∑𝑛 | (𝑆 ⋅𝑅 )  |     |     |      |
| 𝑘=1  | 𝑘 𝑘      |     |     |      |
This study employs a linear weighting method to comprehensively calculate the subjective and objective weights, as shown in
Eq. (32).
| 𝜎 =𝛼𝜔 | +(1−𝛼)𝜛 ,(0≤𝛼≤1) |     |     | (32) |
| ----- | ---------------- | --- | --- | ---- |
| 𝑗 𝑗   | 𝑗                |     |     |      |
Here, 𝜎 𝑗 , 𝜔 𝑗 , and 𝜛 𝑗  represent the comprehensive weight, subjective weight, and objective weight of the 𝑗th metric, respectively.
𝛼 is the proportionality factor, which can be determined based on the attributes of the metrics and actual conditions.
12

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
3.4.3. Traffic quality assessment based on the cloud model
After obtaining the comprehensive weights of the three evaluation metrics, the cloud model [65] is employed to assess the
quality of passenger flow before and after the adjustment of the railings. The cloud model characterizes uncertain concepts using
| three parameters, namely expectation (𝐸 |     | 𝑥 ), entropy (𝐸 | 𝑛 ), and hyper-entropy (𝐻 | 𝑒 ). |     |
| --------------------------------------- | --- | --------------- | ------------------------- | ---- | --- |
The standard cloud represents the evaluation criterion of the cloud model, determined based on risk level classifications. The
parameters of the cloud model for each level are calculated by Eq. (33).
| 𝑔     | +𝑔 𝑔 −𝑔       |       |     |     |      |
| ----- | ------------- | ----- | --- | --- | ---- |
|       | max min,𝐸 max | min,𝐻 |     |     |      |
| 𝐸 𝑥 = | 𝑛 =           | 𝑒 =𝜗  |     |     | (33) |
|       | 2 6           |       |     |     |      |
Here, 𝑔  and 𝑔  represent the minimum and maximum values of the metric level classification, respectively. The value of 𝜗
| min | max |     |     |     |     |
| --- | --- | --- | --- | --- | --- |
determines the thickness of the cloud layer, reflecting the randomness in the traffic quality evaluation, with 𝜗=0.02 [66].
In this study, a forward cloud generator is used to simulate the position of experimental data 𝑥 within a specific grade cloud. The
membership degree 𝜇 (𝑥) of metric 𝑖 corresponding to grade 𝑗 is calculated by generating multiple cloud drops, and the average
𝑖𝑗
value 𝑟  is then obtained. This average reflects the overall degree of certainty that the data belongs to that grade, as shown in
𝑖𝑗
Eq. (34).
| ⎧           | (𝑥−𝐸𝑥 )2  |     |     |     |      |
| ----------- | --------- | --- | --- | --- | ---- |
| 𝜇 (𝑥)=exp(− | )         |     |     |     |      |
| ⎪ 𝑖𝑗        | 2𝜆2       |     |     |     |      |
| ⎪           | 𝑖         |     |     |     |      |
|             | 𝑁         |     |     |     | (34) |
| ⎨           | ∑ 𝜇𝑖 𝑗(𝑥) |     |     |     |      |
⎪ 𝑟 =
| ⎪ 𝑖𝑗 | 𝑁   |     |     |     |     |
| ---- | --- | --- | --- | --- | --- |
𝑘 𝑟 =1
⎩ 2) denotes a random sample, 𝑁 represents the maximum number of iterations for the cloud model, and 𝑘
| Here, 𝜆 𝑖 ∼𝑁(𝐸 | 𝑛 ,𝐻 𝑒 |     |     |     | 𝑟   |
| -------------- | ------ | --- | --- | --- | --- |
indicates the number of executions.
The average membership matrix 𝑅 and the comprehensive membership results can be obtained by calculating the average
certainty degree of each metric corresponding to each grade, as shown in Eqs.  (35) and (36).
| ⎡𝑟  | 𝑟 ⋯ 𝑟 |     |     |     |     |
| --- | ----- | --- | --- | --- | --- |
11 12 1𝑗⎤
| ⎢   | ⎥   |     |     |     |     |
| --- | --- | --- | --- | --- | --- |
𝑟 𝑟 ⋯ 𝑟
| 𝑅= ⎢ 21 | 22 2𝑗⎥ |     |     |     | (35) |
| ------- | ------ | --- | --- | --- | ---- |
| ⎢⋮      | ⋮⎥     |     |     |     |      |
⋮ ⋱
| ⎢    | ⎥             |     |     |     |      |
| ---- | ------------- | --- | --- | --- | ---- |
| ⎢𝑟   | 𝑟 ⋯ 𝑟 ⎥       |     |     |     |      |
| ⎣    | 𝑖1 𝑖2 𝑖𝑗⎦     |     |     |     |      |
| Z=[𝜎 | ,𝜎 ,…,𝜎 𝑗 ]⋅𝑅 |     |     |     | (36) |
1 2
According to the principle of membership degree, the grade corresponding to the maximum membership value of each metric
determines its risk level. To more intuitively reflect subtle differences among the experimental data, a corresponding score is assigned
to each quality level. Subsequently, the final score for each set of experimental data is obtained by multiplying its comprehensive
membership degrees by the corresponding level scores. This approach enables a clear representation of differences in passenger
traffic quality.
4. MassMotion validation
This study adopts a simulation method based on the MassMotion platform. Firstly, simulation experiments enable precise control
over variables, such as setting the location of the railing, channel width, pedestrian flow, and distribution of pedestrian entrances
and exits, which can realize the repeated verification of the MPC strategy. Next, the dynamic railing system has not yet been widely
implemented, making it objectively challenging to obtain field data. Moreover, through conducting physical and virtual comparison
experiments in the bidirectional transfer channel shown in Figs.  7and8, the reliability of the pedestrian dynamics model used by
the MassMotion platform has been verified by using the hypothesis testing method.
This study focuses on the passenger flow organization within the bidirectional transfer channel of a metro station and its adjacent
hall areas, with the specific structure illustrated in Fig.  8, to validate the simulation accuracy of the MassMotion platform. In the
passenger flow data collection in the real station scene, we collect the actual travel time data of passengers getting off from one side
of the station hall, passing through the station hall and the channel with diversion railings, and finally arriving at another hall level
to complete the transfer. In the MassMotion simulation environment of the metro station, simulated travel time data for the same
scene are synchronously obtained. Subsequently, normality tests and independent sample T-tests are conducted to compare the two
datasets, evaluating the simulation capability of MassMotion across different scenes. It should be noted that the actual passenger
travel data is primarily captured through on-site video monitoring, which mainly includes travel time, the number of people,
gender, approximate age range, and whether they are carrying luggage. In the simulation experiments, passenger characteristics
are represented by varying walking speeds and passenger radii. The baseline parameter settings for different passenger types are
detailed in Table  4 [67].
In order to verify the reliability of the MassMotion simulation results, this study designates the scene in which the one-way area
on one side of the railing in the bidirectional transfer channel is connected to the concourse level as Scene 1, and the scene in which
the one-way area on the other side is connected to the concourse level as Scene 2. Hypothesis tests are performed on each scene
separately. The specific steps are as follows:
13

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 7. Passenger motion simulation based on MassMotion.
Fig. 8. Example of passenger movements in real scene.
Table 4
Attribute settings for different categories of passengers.
Passenger categories
Passenger attributes
Mean speed (m/s) Standard deviation of speed Mean radius (m) Standard deviation of radius
Adults accompanied by children 0.95 0.25 0.37 0.2
Middle-aged male adults 1.75 0.25 0.28 0.1
Middle-aged female adults 1.65 0.25 0.25 0.06
Elderly people 1.21 0.25 0.25 0.06
Passengers with small luggage 1.42 0.25 0.35 0.06
Passengers with large luggage 1.26 0.25 0.4 0.15
Step 1: Record the actual travel time in Scene 1 and Scene 2, denoted as 𝑡 and 𝑡 , for each transferring passenger starting from
1 2
the hall level on one side of the connecting channel, passing through the guided area defined by the railing within the bidirectional
transfer channel, and ultimately reaching the hall level on the opposite side.
Step 2: Repeat Step 1 for 30 field surveys to collect 30 sets of field statistics for each scene.
Step 3: A basic simulation model of the metro station is constructed in MassMotion in proportion based on the facility parameters
and passenger flow conditions obtained from the field survey.
Step 4: Record the corresponding time in the simulation system under Scene 1 and Scene 2, and mark them as 𝑡 and 𝑡 .
3 4
Step 5: According to Step 4, 30 sets of simulation experiment results are collected for each scene.
At a confidence level of 95%, the W normality test method [68] shown in Eq. (37) is used to verify the normality of the field
data and the simulated data.
(∑𝑎𝑥 )2
𝑖 𝑖
𝑊 = (37)
∑(
𝑥 −𝑥̄
)2
𝑖
Here, 𝑎 is calculated based on the order statistics of a normal distribution, typically obtained from standard tables. 𝑥 represents
𝑖 𝑖
the sample values, and 𝑥̄ denotes the sample mean.
The results of the normality test are presented in Table 5. It can be observed that the significance levels for the sample data in
both Scene 1 and Scene 2 are greater than 0.05, indicating that the data conform to a normal distribution at a 95% confidence level.
Figs. 9and10 illustrate the normal Q–Q plots for the field-collected data and simulated data under the two scenes, respectively.
The scatter points are distributed closely around the line 𝑦=𝑥, demonstrating a strong linear fit. Therefore, the data in both Scene
1 and Scene 2 satisfy the normality assumption, enabling further independent samples testing.
14

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 5
The results of the W normality test for the field statistical data and simulation data.
|  Scene   | Data types             | F-statistic | Freedom degree | Significance  |
| -------- | ---------------------- | ----------- | -------------- | ------------- |
|          |                        |             |                |               |
|  Scene 1 | F i eld d a t a        | 0 . 9 8 3   | 3 0            | 0 . 8 9 2     |
|          | Si m u la t i o n data | 0 . 9 7 7   | 3 0            | 0 . 7 4 7     |
|          |                        |             |                |               |
|  Scene 2 | F i eld d a t a        | 0 . 9 5 2   | 3 0            | 0 . 1 9 3     |
|          | Si m u la t i o n data | 0 . 9 8 3   | 3 0            | 0 . 8 9 4     |
Fig. 9. Normal Q–Q diagram of field statistical data and simulation data in Scene 1.
Fig. 10. Normal Q–Q diagram of field statistical data and simulation data in Scene 2.
Table 6
Results of Levene’s test for homogeneity of variances at a 95% confidence interval.
|  Scene |     |     |     | Significance  |
| ------ | --- | --- | --- | ------------- |
F-statistic
|  Scene 1 |     | 0.353 |     | 0.555   |
| -------- | --- | ----- | --- | ------- |
|  Scene 2 |     |       |     |         |
|          |     | 0.068 |     | 0.795   |
Table  6 presents the results of Levene’s test for equality of variances. The results show significance levels greater than 0.05,
indicating no significant difference in variances at a 95% confidence level, thus permitting an independent sample 𝑇 test for equality
of means. The results of the independent samples 𝑇 test, conducted at a 95% confidence interval, are shown in Table  7. The findings
reveal significance values greater than 0.05 for both scenes, demonstrating a high degree of similarity between the simulated and
field data. Therefore, it can be concluded that the simulation of passenger movement behavior using the MassMotion software
substantially meets the experimental requirements.
15

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 7
Results of independent sample T-test for equality of means at a 95% confidence interval.
Scene Variance assumption t Sig. (Two-tailed) Mean difference Difference in standard deviations 95% confidence interval
Lower limit Upper limit
Scene 1
E
U
q
n
u
e
a
q
l
u a
v
l
a r
v
i
a
a
r
n
i
c
a
e
n c
a
e
s s
a
u
s
m
su
p
m
ti
p
o
t
n
ion
−
−
1
1
.
.
4
4
4
4
3
3
0
0
.
.
1
1
5
5
4
4
−
−
1
1
.
.
4
4
3
3
3
3
0
0
.
.
9
9
9
9
3
3
−
−
3
3
.
.
4
4
2
2
1
2
0
0
.
.
5
5
5
5
5
6
Scene 2
E
U
q
n
u
e
a
q
l
u a
v
l
a r
v
i
a
a
r
n
i
c
a
e
n c
a
e
s s
a
u
s
m
su
p
m
ti
p
o
t
n
ion
−
−
0
0
.
.
8
8
9
9
7
7
0
0
.
.
3
3
7
7
3
3
−
−
1
1
.
.
5
5
0
0
0
0
1
1
.
.
6
6
7
7
2
2
−
−
4
4
.
.
8
8
4
4
6
7
1
1
.
.
8
8
4
4
6
7
Fig. 11. Diagram of the metro station simulation experiment based on MassMotion.
5. Case studies
The impact of metro station environmental complexity on pedestrian flows in bidirectional channels is one of the key consid-
erations in our study. During the simulation environment construction phase, this study has systematically integrated multi-factor
characteristics of actual metro stations. In terms of scenario modeling, the simulation environment not only includes bidirectional
channels, but also fully restores the three-dimensional spatial structure of the station hall and platform, integrating infrastructure
such as stairs, escalators, vertical elevators and gates. In terms of parameter setting, key parameters such as the facility’s capacity
and train arrival and departure intervals are configured in strict reference to field data. The simulation experiment scene depicts the
interactive effect of passenger flow in the bidirectional transfer channel, passenger flow gathered on the platform, and passenger
flow entering the station, as shown in Fig. 11. It should be noted that this study focuses on the optimization application of dynamic
railings in bidirectional channels, so the simulation data of this core facility is presented in the result analysis section. However,
the overall experimental framework has fully considered the influence of multi-facility coupling and maximized the restoration of
the passenger flow dynamics in the actual metro station, so as to improve the applicability of the research results.
5.1. Scene parameter settings
This paper takes the common bidirectional transfer channel in the subway station as a case study. The channel is 60 m long
and 6 m wide. The laying of the railing in the channel is shown in Fig. 12. According to different control requirements, it is
assumed that the railing has an automatic lifting function. The proposed dynamic diversion railing control system does not aim
to completely replace traditional equipment but rather seeks to enhance and intelligently upgrade its functionality. Specifically,
traditional fixed diversion railings can be integrated with sensors and electromechanical drive mechanisms to enable real-time
perception and responsiveness, thereby transitioning from static devices to dynamically adjustable equipment. The yellow arrow
indicates the direction of crowd movement, and the channel areas on both sides of the dynamic railing are represented by 𝑝 ,
1
𝑝 , 𝑝 , 𝑝 , 𝑝 , 𝑝 respectively. Correspondingly, 𝐻 , 𝐻 , 𝐻 , 𝐻 , 𝐻 , 𝐻 respectively represent the number of passengers in the
2 3 4 5 6 1 2 3 4 5 6
corresponding area at each sampling moment.
In the experimental scenario, the input of the system 𝑤(𝑡)∈[2,3,4] represents the adjustment of the dynamic railing position
during the transfer process, and the output of the system is the density difference on both sides of the railing. For example, when
the railing position is set to state 1, the system output is the density difference 𝑑=𝑑 −𝑑 = 𝐻1 −𝐻2 on both sides. By adaptively
adjusting the railing position, the goal of balancing the efficiency of bidirectional cr
1
owd
2
pass
𝑝
a
1
ge c
𝑝
a
2
n be achieved. Regarding the
compatibility between the dynamic railing control system and existing passenger management infrastructure in metro stations,
such as fixed partitions, emergency exits, and surveillance systems, this study ensures that the dynamic railings configured in the
simulation environment comply with relevant regulatory standards. For instance, the design adheres to the minimum channel width
requirement of 2.4 m as stipulated in the Code for Design of Metro (GB 50157-2013) in China. In the simulation experiment, the
dynamic railing is usually located in the center of the channel when the regulation is not started, and is 3 m away from the walls
on both sides of the channel, which meets the standard. During the dynamic regulation of the railing, its position is adjusted from
2 m to 4 m from one side of the channel. Although this dynamic adjustment may potentially conflict with the minimum width
requirement of the channel in extreme cases, the main goal of this experiment is to verify the regulation effect of the dynamic
railing on the difference in passenger density on both sides of the channel. Therefore, the relevant spatial compatibility and layout
optimization need to be fully considered and comprehensively balanced in the design stage of actual engineering applications.
16

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 12. Schematic diagram of three different states of dynamic railings in a bidirectional transfer channel.
Table 8
Passenger parameters.
Category Proportion (%) Shoulder width (m) Walking speed (m/s)
Juvenile 9 0.4 0.78
Youth 65 0.46 1.22
Middle Aged 23 0.46 1.17
Elderly 3 0.46 0.75
To prevent the rapid lifting of the dynamic railing from having too much impact on the bidirectional flow, it is assumed that
the change in the distance from the railing to the wall under adjacent input states does not exceed ±1 m, and the lifting time of the
railing is 6 s. During this period, the system sampling value remains the same as the previous sampling value to ensure the stability
of the data and the accuracy of the experiment.
Considering that passenger shoulder width and walking speed belong to the key factors affecting crowd density [69], the
heterogeneity of passengers is taken into account in the simulation model, in order to make the experiment closer to the real
environment. The specific parameter settings are shown in Table 8 [70].
During each simulation, passengers autonomously plan their travel paths based on the principle of minimizing costs. When
encountering an opposing pedestrian flow, individuals deviate to the right. The number of passengers entering the metro station
per hour is randomly generated following a Poisson distribution, with an average of 2400 passengers. Throughout the simulation
cycle, 55.55% of entering passengers and 78.95% of alighting passengers pass through the bidirectional transfer channel to reach
Platform 2 in the Platform 1 scene, and 57.14% of entering passengers and 84.21% of alighting passengers use the bidirectional
transfer channel to reach Platform 1 in the Platform 2 scene. The two platforms collectively have 6632 alighting passengers within
one hour. Each passenger has an equal probability of choosing to board a train at the current station or to transfer via the transfer
channel. The simulation system’s parameter settings are designed to closely reflect the operational environment of a real metro
station. For instance, the arrival and departure time of trains are based on the actual timetable of the station to enhance the realism
and reliability of the simulation results. Additionally, the escalator steps operate at a speed of 0.65 m/s along the incline, and the
time required for passengers to pass through the gates is set to 3 s.
5.2. Data pre-processing and nonparametric system analysis
During the acquisition of raw experimental data, low-frequency trends or systematic biases are inevitable, which can reduce the
accuracy of the system identification model. To improve data quality, this study employs the least squares method for detrending,
17

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 13. Data detrending processing of the crowd passage system in a bidirectional transfer channel under the action of railings.
effectively enhancing data stationarity and laying a solid foundation for subsequent system identification. In order to study the
data-driven single-input single-output simulation system, this section first generates a random continuous signal and performs
detrending processing on it. Then, the preprocessed signal mapping is used as the input signal 𝑟(𝑡) of the crowd passage system
of the bidirectional transfer channel under the action of the railing. In order to better stimulate the system, we design four sets of
input and output data sets based on randomly generated pulse sequences. The width of each pulse sequence is preset to 80 s, and the
experimental sampling frequency is unified to 2 s, so as to ensure that the experiment has a high time resolution and observability
of the system response. Fig. 13 shows four sets of input and output data randomly selected from 20 sets of simulation experiments
and the results after detrending pre-processing, one of which is used for model estimation and the left three for cross-verification
to avoid over fitting.
Non-parametric identification methods constitute a class of techniques that estimate the dynamic characteristics of a system
based on its input and output data. These methods do not require prior assumptions about the mathematical structure of the
system model. Instead, they describe the relationship between the system’s inputs and outputs by directly analyzing the data
itself, thereby obtaining the system’s dynamic information. The advantages of non-parametric identification methods lie in their
simplicity and intuitiveness, making them particularly suitable for scenes where the system model structure is unknown or difficult
to hypothesize. Non-parametric identification methods can rapidly acquire the fundamental dynamic characteristics of the system
by directly processing experimental data. Through the processing of experimental data, we estimate the impulse response and step
response of the crowd passage system to further understand the dynamic behavior of the system. In the impulse response diagram
shown in Fig. 14(a), the output signal has a time delay of 3 sampling points, that is 6 s, relative to the input signal, which is
consistent with the measurement results in the simulation experiment. It can be observed that the initial response of the crowd
passage system to the pulse input under the action of the railing is more significant, the output signal drops rapidly at the initial
moment, and then gradually stabilizes. The shaded area in the figure represents the 99.7% confidence interval. It can be seen that
the significant responses all fall within the confidence interval, indicating that the results are statistically significant. In the step
response diagram shown in Fig. 14(b), the response of crowd passage system to the step input under the action of the railing shows
an initial rapid decline, then enters a longer attenuation stage, and finally tends to stable value. This dynamic characteristic reflects
that the system has large hysteresis and inertia, and the response speed is relatively slow. At the same time, the confidence interval
covers most of the response area, which again verifies the robustness and reliability of the model.
Fig. 15 further shows the Bode plot of the system frequency response obtained by nonparametric identification. The blue shaded
area in the figure indicates the uncertainty range of the system frequency response estimate. It can be concluded that in the low
frequency band (3.7*10−4 rad/s to 0.1 rad/s), the system gain is relatively stable and maintains at about −10 dB. This shows that the
system responds strongly to low-frequency signals and can effectively amplify or transmit input signals in this frequency band. As the
frequency increases, the system gain remains stable, but obvious oscillations and instability begin to appear in the high-frequency
region. This phenomenon may be caused by the complex dynamic behavior of the system, uncertainty factors or measurement noise.
18

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 14. Dynamic response analysis of crowd passage system in the bidirectional transfer channel under the action of railings.
Fig. 15. Bode diagram of the frequency domain response of the crowd passage system in the bidirectional transfer channel under the action of the railing.
Table 9
Error results of ARX model under different criteria.
|                  |           |           | NRMSE (%)  |
| ---------------- | --------- | --------- | ---------- |
|                  | FPE       | MSE       |            |
|  MDL choice      | 0.0003348 | 0.0003263 | 94.13      |
|  AIC choice      |           |           |            |
|                  | 0.0003306 | 0.0003164 | 94.21      |
|  Best Fit choice |           |           |            |
|                  | 0.0003308 | 0.0003161 | 94.22      |
The response of the system becomes unreliable especially in the high-frequency band, and it may be difficult to accurately capture
the changes in the input signal. In addition, as the frequency increases, the uncertainty gradually increases, which also means that
the model accuracy of the system in the high-frequency region is low and the signal noise has a greater impact on the response.
Therefore, the system’s response to high-frequency signals is relatively unstable and the credibility is relatively low. This shows that
the railings cannot be changed frequently in the crowd passage system of the bidirectional transfer channel, otherwise the credibility
of the data may be reduced.
5.3. Identification result analysis
(a) Results analysis of linear polynomial identification model
Fig.  16 shows the performance of the ARX model in terms of prediction error. Under Akaike’s AIC criterion, the prediction error
variance of the ARX model (𝑛 = 10, 𝑛 = 9, 𝑛 = 3, 19 parameters) accounts for 0.3352% of the output variance. Under Rissanen’s
| 𝑎 𝑏 | 𝑘   |     |     |
| --- | --- | --- | --- |
MDL criterion, the prediction error variance of the ARX model (𝑛 = 5, 𝑛 = 6, 𝑛 = 3, 11 parameters) accounts for 0.3458% of the
𝑎 𝑏 𝑘
output variance. The prediction error variance of the optimal model (𝑛 = 10, 𝑛 = 10, 𝑛 = 3, 20 parameters) accounts for 0.335%
|     |     | 𝑎 𝑏 𝑘 |     |
| --- | --- | ----- | --- |
of the output variance. In addition to the analysis of the prediction error variance to output variance value, we also compared the
FPE, NRMSE and MSE of the model identification structures with different parameters to obtain the initial model structure. For the
ARX identification models under different criteria, we can obtain the corresponding evaluation metrics results, as shown in Table
9.
19

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 16. ARX model structure selection.
Fig. 17. Evaluation information of identification structures in different linear polynomial model.
It can be observed from Table  9 that with the increase of model order, both FPE and MSE decrease, and NRMSE fit increases,
but these improvements are all small. Therefore, under the condition of similar performance, we choose a low-order model for the
convenience of calculation, that is, a model identified by 11 parameters (𝑛 = 5, 𝑛 = 6, 𝑛 = 3), and the model structure is shown
𝑎 𝑏 𝑘
in Eq. (38).
𝐴(𝑧)=1−1.281𝑧−1+0.1738𝑧−2+0.3974𝑧−3−0.04168𝑧−4+0.1205𝑧−5
𝐵(𝑧)=−0.3142𝑧−3+0.4003𝑧−4−0.06024𝑧−5−0.006155𝑧−6+0.009224𝑧−7
(38)
− 0.03312𝑧−8
For the linear polynomial ARMAX, BJ and OE models, they have more complex structures, nonlinear optimization techniques
must be used to find the structure of the model due to the nonlinearity of the parameters. Based on the found ARX model structure
parameters, the obtained ARMAX, BJ and OE identification model parameters are shown in Eq. (39), and the relevant evaluation
information is shown in Fig.  17. It can be observed that the performance of the ARX, ARMAX, and BJ models is better than that of
the OE model, and the performance of the ARX, ARMAX, and BJ models under the same identification data set is not much different.
| 𝐴𝑅𝑀𝐴𝑋=[𝑛 | 𝑎 =5,𝑛 𝑏 =6,𝑛 𝑐 | =1,𝑛 𝑘 =3]    |      |
| -------- | --------------- | ------------- | ---- |
| 𝐵𝐽 =[𝑛   | =5,𝑛 =5,𝑛       | =5,𝑛 =6,𝑛 =3] | (39) |
|          | 𝑏 𝑐 𝑑           | 𝑓 𝑘           |      |
| 𝑂𝐸=[𝑛    | =5,𝑛 =6,𝑛       | =3]           |      |
|          | 𝑏 𝑓 𝑘           |               |      |
20

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 10
SS model parameters obtained by the SID-CVA algorithm.
 A =
|             |         |         |         |          |
| ----------- | ------- | ------- | ------- | -------- |
| x1          | x2      | x3      | x4      | x5       |
|  x1 0.9452  | −0.1223 | 0.1752  | 0.1087  | 0.0080   |
|  x2         |         |         |         | −0.0630  |
| −0.1068     | −0.6983 | −0.5204 | 0.0889  |          |
|  x3 −0.1292 | 0.5496  | 0.0057  | 0.4114  | −0.1143  |
|  x4 0.0844  | 0.0748  | −0.4085 | 0.7580  | 0.1455   |
|  x5         |         |         |         |          |
| −0.0621     | −0.0701 | 0.1370  | 0.0499  | 0.9465   |
|  𝐵′ =       |         |         |         |          |
|             |         |         |         |          |
| x1          | x2      | x3      | x4      | x5       |
|  r 0.0014   | −0.2590 | −0.1351 | −0.0248 | 0.0051   |
 C =
|           |         |        |        |          |
| --------- | ------- | ------ | ------ | -------- |
| x1        | x2      | x3     | x4     | x5       |
|  d 7.7070 | −0.0991 | 0.2051 | 0.3207 | 0.1100   |
 D =
|   r |     |     |     |     |
| --- | --- | --- | --- | --- |
|  d  |     |     |     |     |
0
 𝐾′
=
|   x1   | x2      | x3     | x4     | x5     |
| ------ | ------- | ------ | ------ | ------ |
|  d     |         |        |        |        |
| 0.1501 | −0.0350 | 0.0134 | 0.1711 | 0.1738 |
In order to reduce the risk of overfitting the model to the identification data set, improve the generalization ability, and enhance
the stability of the model performance evaluation, we introduce the validation data set to cross-validate the identification model.
The specific steps are as follows: The model is identified using the training data through an identification algorithm. Then, validation
data not used in training are input into the identified model to predict the output, which is subsequently compared with the actual
output from the validation data, thereby assessing the model’s accuracy and reliability. Fig.  18 shows the fit performance of different
linear polynomial models on validation data sets 1, 2, and 3. This process helps to screen out the optimal model and ensure the
reliability and applicability of the model through its performance on multiple validation data sets.
In summary, through the above preliminary analysis of the linear polynomial model, it can be seen that the fitting effect of the OE
model is relatively poor. This is because the OE model cannot use historical data, and the historical output lacks information that can
be used to predict future outputs. In this case, the prediction results of the OE model are basically consistent with the simulation
results. In contrast, the ARX, ARMAX and BJ models have little difference in the degree of fit in short-term predictions, such as
5-step and 10-step predictions; and the BJ model performs slightly better and has a slightly higher degree of fit. When the number
of prediction steps is extended to 40 steps, the degree of fit of the ARX model drops rapidly, while the ARMAX and BJ models can
maintain a relatively good fitting effect, and the BJ model is significantly better than the other two models in long-term predictions.
In the subsequent controller design, the choice of model should be flexibly adjusted according to specific needs. If the system only
requires short-term prediction, it is recommended to give priority to models with simple structures, such as the ARX model, to
simplify the calculation and implementation process, while ensuring that the identification accuracy meets the requirements. When
the system has higher requirements for long-term predictions, more complex polynomial models, such as the ARMAX and BJ models,
are more applicable, especially the BJ model, which usually provides better prediction performance.
(b) Results analysis of linear discrete SS identification model
In the process of linear discrete SS identification through the SID scheme, it is found that the SID-CVA algorithm performs best.
Regardless of which algorithm is chosen, the estimation of the model involves the selection of singular values. Fig.  19 shows the
corresponding relationship between the model and singular values in the SID-CVA method. The horizontal axis corresponds to the
order of the model, and the vertical axis represents the singular values of the covariance matrix constructed from the observation
data. It can be observed that the contribution of the state on the right side of state 5 decreases significantly, which shows that using 5
states is enough to get an accurate model. After comprehensive consideration, the parameters of the linear discrete SS identification
model of the crowd passage system under the action of railings obtained by using the SID-CVA algorithm are selected, as shown in
Table  10.
The parameters of the linear discrete SS identification model of the crowd passage system under the action of the railing obtained
based on the PEM-GN method and REG-TC are shown in Tables  11and12 respectively. It should be pointed out that in the setting
of the model structure estimated by the REG method, the parameters are selected as 𝑛 = 10, 𝑛 = 70, and 𝑛 = 1.
|     |     |     | 𝑎   | 𝑏 𝑐 |
| --- | --- | --- | --- | --- |
In order to intuitively demonstrate the fitting effect of the SS model, Fig.  20 presents the simulation and prediction responses
of the input and output signals of the discrete linear SS model on the identification data set and the validation data set. Each
sub-figure shows the comparison between the actual measured output signal and the output signal generated by each model. The
fitness NRMSE intuitively reflects the fitting performance of the model.
As can be seen from Fig.  20, the fitness of the three methods in simulation responses and 5-step ahead prediction responses is
not much different for validation data sets 1, 2, and 3. However, when the number of prediction step ahead is extended to 20 and
21

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 18. Simulation responses and 5, 20, and 40 steps ahead prediction responses for different linear polynomial models.
40, the PEM-GN model shows higher fitness, that is, stronger prediction ability. In addition, Table 13 shows the results of multiple
evaluation metrics of model quality. In the discrete linear SS model, the model estimated by PEM-GN using the iterative method
has more advantages in performance and is a better choice.
(c) Results analysis of NLARX identification model
22

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 19. Singular values of the covariance matrix constructed from the identified data. The red bar represents a reasonable choice of model order within the
range of 1 to 10.
Table 11
SS model parameters obtained by the PEM-GN algorithm.
 A =
|             |         |         |        |          |
| ----------- | ------- | ------- | ------ | -------- |
| x1          | x2      | x3      | x4     | x5       |
|  x1 0.9419  | −0.1219 | 0.1744  | 0.1052 | 0.0107   |
|  x2 −0.1066 | −0.6972 | −0.5228 | 0.0863 | −0.0636  |
|  x3         |         |         |        | −0.1172  |
| −0.1305     | 0.5522  | 0.0015  | 0.4056 |          |
|  x4 0.9864  | 0.0732  | −0.4060 | 0.7622 | 0.1503   |
|  x5 −0.0640 | −0.0694 | 0.1359  | 0.0457 | 0.9385   |
 𝐵′ =
|           |         |         |         |          |
| --------- | ------- | ------- | ------- | -------- |
| x1        | x2      | x3      | x4      | x5       |
|  r 0.0013 | −0.2602 | −0.1368 | −0.0243 | 0.0050   |
 C
=
|   x1      | x2      | x3     | x4     | x5       |
| --------- | ------- | ------ | ------ | -------- |
|  d 7.7069 | −0.0991 | 0.2049 | 0.3206 | 0.1098   |
 D
=
|   r |     |     |     |     |
| --- | --- | --- | --- | --- |
|  d  |     |     |     |     |
0
 𝐾′ =
|           |         |         |        |          |
| --------- | ------- | ------- | ------ | -------- |
| x1        | x2      | x3      | x4     | x5       |
|  d 0.1502 | −0.0310 | 0.00214 | 0.1544 | 0.1816   |
The optimal ARX model parameters determined above are used as the basis, and [𝑛 ,𝑛 ,𝑛 ]=[5,6,3]. Fig.  21 shows the simulation
𝑎 𝑏 𝑘
response of the NLARX model and the NRMSE fitness values of the prediction response of 5, 20 and 40 step ahead. By comparing
the data of the aforementioned linear polynomial model and the linear SS model, it can be seen that the NLARX model has the
worst performance in both simulation response and prediction response.
(d) Residual analysis
In addition to cross-validation through validation data sets, residual analysis is also an important means to evaluate model quality,
test model effectiveness, and verify model prediction capabilities, while providing a strong basis for subsequent controller design.
The residual is the difference between the model’s one-step prediction output and the actual measured output of the validation data
set, representing part of the information in the validation data set that is not explained by the model. Fig.  22 shows the results of
the residual analysis, which intuitively reflects the performance of each model in the prediction process.
Fig.  22(a) shows the autocorrelation of the model residuals to assess the quality of fit of the model. The horizontal dashed line
in the figure represents the 95% confidence interval. If the autocorrelation of the residuals exceeds this interval, it means that the
model fails to fully capture the structure of the data and there may be important dynamics that are missed. As can be seen from Fig.
23

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 12
SS model parameters obtained by the REG-TC algorithm.
 A =
|     |       |     |     |     |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | x1 x2 | x3  | x4  | x5  | x6  | x7  | x8  | x9  | x10 |
 x1 0.7977 0.1335 −0.3963 0.1467 0.2801 −0.1035 −0.0014 0.0641 0.0260 0.0288
|  x2 |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−0.2355 0.9199 0.0601 0.5425 0.3224 −0.3913 0.2311 0.1474 0.0034 0.0649
 x3 0.0341 −0.2556 0.5199 0.6955 0.3798 0.1112 −0.1126 −0.0434 −0.0313 −0.0255
 x4 −0.0512 0.2271 −0.4099 0.7090 −0.4489 0.0062 −0.1438 −0.2026 −0.1323 −0.1128
|  x5 |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−0.0238 0.0732 0.2556 −0.0552 −0.3199 −0.3046 0.1822 −0.0778 −0.1018 0.0938
|  x6 |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.0109 0.0071 −0.0624 −0.0555 0.4465 −0.0860 0.1654 −0.3223 −0.2618 0.0666
 x7 0.0112 −0.0685 −0.0802 0.1768 −0.0989 0.5781 0.6974 0.0975 0.1445 0.0129
 x8 −0.0033 −0.0454 −0.0744 0.1368 −0.1259 0.2123 −0.3441 0.4525 0.0568 0.6156
|  x9 |     |     |     |     |     |     |     |     | −0.0090  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- |
0.0003 −0.0333 −0.1419 0.1301 −0.0410 0.0209 0.2909 −0.8315 0.1282
 x10 −0.0058 0.0020 −0.0038 0.0118 −0.1266 0.0989 −0.2176 −0.3450 −0.5125 −0.0503
 𝐵′
=
|     | x1 x2   | x3      | x4      | x5     | x6     | x7      | x8      | x9      | x10      |
| --- | ------- | ------- | ------- | ------ | ------ | ------- | ------- | ------- | -------- |
|  r  | −0.2358 | −0.2857 | −0.0823 |        |        | −0.2501 | −0.1016 | −0.1058 | −0.0340  |
|     | 0.1128  |         |         | 0.6569 | 0.3452 |         |         |         |          |
 C
=
|     | x1 x2 | x3  | x4  | x5  | x6  | x7  | x8  | x9  | x10      |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | -------- |
|  d  |       |     |     |     |     |     |     |     | −0.0675  |
−0.0529 1.611 0.1804 1.118 −0.0333 −0.1279 −0.0007 −0.0713 −0.0724
 D =
|     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
r
|  d  | 0   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
 𝐾′ =
|     |       |     |     |     |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | x1 x2 | x3  | x4  | x5  | x6  | x7  | x8  | x9  | x10 |
 d 0.0615 0.5332 0.1075 0.3074 0.0524 0.0374 −0.0127 −0.0292 −0.0358 −0.0166
Table 13
Model quality metrics.
Metrics
| Algorithm |      |     | SID-CVA     |     |     | PEM-GN      |     |             | REG-TC     |
| --------- | ---- | --- | ----------- | --- | --- | ----------- | --- | ----------- | ---------- |
|           | MSE  |     | 3.1467e−04  |     |     | 3.1385e−04  |     |             | 3.3113e−04 |
|           | FPE  |     | 3.2436e−04  |     |     | 3.2351e−04  |     |             | 3.4120e−04 |
|           | AIC  |     | −6.8585e+03 |     |     | −6.8619e+03 |     | −6.7916e+03 |            |
|           | AICc |     | −6.8578e+03 |     |     | −6.8612e+03 |     | −6.7891e+03 |            |
|           | nAIC |     | −8.0337     |     |     | −8.0363     |     |             | −7.9831    |
|           | BIC  |     | −6.7547e+03 |     |     | −6.7582e+03 |     | −6.5842e+03 |            |
22(a), the autocorrelation of the ARX model and the NLARX model slightly exceeds the confidence interval, indicating that these
models do not fit the output perfectly. The autocorrelation values of the ARMAX, BJ, and SS models are close to and concentrate
within the confidence interval, indicating that they have a better fit and may be better than the ARX and NLARX models.
Fig.  22(b) shows the correlation between the residuals and the inputs, and the dotted lines also represent the 95% confidence
interval. A good model should have residuals that are uncorrelated with past inputs. Most of the residuals in the figure fall within
the confidence interval, indicating that the prediction errors of these models are small and tend to be stable. The cross-correlation
of the ARX and ARMAX models is slightly higher, which may mean that their model structures are not sufficient to fully describe
the system behavior. If these residuals are within an acceptable range, we can choose a relatively low-order model for controller
design; if the residual offset is unacceptable, we can consider using a higher-order model as an alternative.
This section analyzes the performance of the prediction model of the crowd passage system under the action of the railing. It can
be summarized that in terms of simulation response and prediction response, the linear system performs better than the nonlinear
system; in the comparison between the polynomial model and the SS model, the performance of the BJ model and the SS model
obtained by the PEM-GN method is not much different. Therefore, we select the controlled object and prediction model suitable
for the crowd passage system by comparing the performance of the BJ model and the PEM-GN model in the subsequent controller
design.
5.4. Analysis of the traffic effect in bidirectional channels
In this section, the setting of controller parameters is first introduced. Then, the performance of the MPC controller and its
anti-interference ability are verified based on the polynomial BJ model and the SS PEM-GM model through simulation experiments.
Subsequently, the designed MPC controller is combined with MassMotion software to evaluate the actual effect of the controller
under the action of the adaptive railing in the bidirectional flow channel.
24

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 20. Simulation responses and 5, 20, and 40 steps ahead prediction responses for different SS models.
25

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 21. Fitness of simulation responses and prediction responses of 5, 20, and 40 steps ahead for the NLARX model.
Fig. 22. Residual analysis between different models.
26

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
5.4.1. Controller parameter selection
In the design of the MPC controller, parameter settings significantly impact system performance. The sampling period of MPC is
set to 𝑇 = 2 s. This study configures the relevant parameters from three aspects, namely the prediction horizon, control horizon, and
𝑠
output constraints, by considering the system’s dynamic characteristics and the practical application requirements of the controller.
(i) A prediction horizon that is too short may prevent the system from adequately evaluating future states, thus compromising
the controller’s foresight. Conversely, an excessively long horizon may introduce uncertainty and increase computational costs.
Considering the time delay of the crowd passage system in the bidirectional transfer channel under the action of the railing, the time
delay is set to 6 s. It takes about 60 s for pedestrians to walk from one side of the channel to the other side, so the prediction range is
set top = 40 (𝑝∗𝑇 = 80 s). (ii) Given that the primary influence of control variables on system output in MPC is concentrated within
𝑠
the initial few control steps, an overly large control horizon should be avoided to prevent redundant computation. The control range
is set to 𝐶 = 6, which can avoid the movement input 𝑟 before the end of the prediction range from affecting the density output of
𝑚
the system. (iii) Considering the potential dynamic response lag in regulating crowd density on both sides of the railings, this study
adopts a soft constraint approach to limit the range of crowd density differences. This strategy permits temporary violations of the
constraints to identify more optimal control sequences in high-density dynamic environments.
Since the movement of the crowd is subjective, it is often difficult to determine the density, so the final crowd density difference
output reference value of the system is set to 𝑆 = 0. Considering the robustness of the system, the system output is allowed to
𝑝
fluctuate, and the maximum value of the output allowed is set to 𝑑 = 0.2 p/m2, the minimum value of the output allowed is 𝑑
𝑚𝑎𝑥 𝑚𝑖𝑛
=−0.2 p/m2, and the proportional coefficient is 𝑠𝑑 = 1. Since the flow of people entering the channel is an unknown disturbance,
the upper and lower limits of the output are defined as soft constraints (𝑉𝑑 =𝑉𝑑 =0.1) that allow irregular violations, rather than
𝑚𝑖𝑛 𝑚𝑎𝑥
hard constraints, that is, violations of soft constraints are allowed in a short period of time.
The input variable, i.e., the distance from the railing to the wall, belongs to a finite discrete data set. By solving the MIQP
problem according to the B&B method, the corresponding input data set can be obtained. In order to prevent the input variable
from changing drastically, we set the change of the input variable as a hard constraint (𝑉𝛥𝑤=𝑉𝛥𝑤 =0), where the change of the
𝑚𝑖𝑛 𝑚𝑎𝑥
input variable in each time is set to no more than ± 1(𝛥𝑤 =−1 and 𝛥𝑤 =1), and the proportional coefficient 𝑠𝑤=2.
𝑚𝑖𝑛 𝑚𝑎𝑥
5.4.2. Crowd traffic effect
Fig. 23 shows the difference in crowd density on both sides of the railing in the channel under the controller designed based on
two different identification models, BJ and PEM-GM, as the controlled objects. The yellow shaded area represents the soft constraint
range set by the controller, which aims to limit the fluctuation of the system output to ensure that it changes within a reasonable
range. In order to better demonstrate the control effect, we specially use green areas to mark the area where the system output is
in the range of −0.1 p/m2 to 0.1 p/m2. This area shows the situation where the output change remains within the set target range,
highlighting the superior performance of the control system in ensuring output stability while satisfying soft constraints. It can be
seen that the two control systems produce large fluctuations in the crowd density difference in the initial stage. This may be due to
the large deviation between the initial state of the control system and the set value, which causes the controller to need to adjust
quickly in the early stage to reach the target value. Especially when the initial error is large, the controller may stimulate the system
to produce a strong response. However, as time goes by, the crowd density difference output by the system fluctuates around 0,
which meets our control requirements. It is worth noting that the crowd density difference exceeds the set output range mainly
occurs when the input variable changes, which is basically consistent with our expectations. When the input variable changes, the
passage area on both sides of the railing will also change, causing the crowd density difference on both sides of the railing to change
dramatically, but these changes are short-term, which meets our control requirements.
In order to verify the stability of the designed MPC controller to the output disturbance, we generate pulse disturbances with
durations of 1 min, 2 min, 3 min and 4 min at 500 s, 1000 s, 1500 s and 2000 s respectively. The unmeasured disturbance is
random white noise disturbance, which is used to simulate different crowd densities that may occur in the real environment. The
amplitudes of the disturbances are 0.2 p/m2, −0.2 p/m2, 0.4 p/m2 and −0.4 p/m2, respectively. Under the action of interference,
the difference in crowd density on both sides of the railing in the channel under the controller designed based on two different
identification models, BJ and PEM-GM, is shown in Fig. 24.
The part marked by the black dotted box in Fig. 24 indicates that the disturbance is introduced during this time period. It can be
seen from the figure that when the disturbance is small (±0.2 p/m2), the control system can quickly adjust the controlled system to
the predetermined control range. When the absolute value of the disturbance amplitude increases (±0.4 p/m2), the time required
for the system to reach the control target is extended, which may be related to the discrete input parameters we set. It is worth
noting that although the disturbance intensity has increased, the output control effect of the controller on the controlled object has
not been significantly affected. It can be concluded that the controller we designed has good robustness to disturbances and can
effectively respond to and control the impact of density changes.
Since the passenger flow flowing into the bidirectional transfer channel of the subway station is considered as unmeasured
disturbance when modeling, we simulate this disturbance through white noise and use it as an unmeasured input to the system. Fig.
25 shows the box plot of the integral of absolute error (IAE) results of the controller designed based on two different identification
models of BJ and PEM-GM as controlled objects in 60 simulation experiments. It can be observed that there is a significant difference
in the IAE performance during the entire simulation time period under the PEM-GM model and the BJ model. However, there is no
difference in the median IAE under the BJ model and the PEM-GM model. Meanwhile, the error distribution of the system under
the BJ model is relatively more concentrated, with smaller fluctuations, showing more stable performance. Based on the analysis
27

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 23. Simulation results of BJ model and PEM-GM model as controlled objects. The yellow area represents the range of output density difference between
0.1 p/m2 and 0.2 p/m2, and between −0.2p/m2 and −0.1 p/m2. The green area represents the range of output density difference between −0.1 p/m2 and 0.1
p/m2.
of the IAE data, it can be seen that the BJ model is slightly better than the PEM-GM model in terms of stability and shows better
prediction results.
In order to better analyze the effect of the designed controller on the crowd movement on both sides of the railing in the
bidirectional flow channel, we pass the controller command to the crowd motion simulation system built based on MassMotion
software. In the simulation experiment, the reference crowd density difference is 0 p/m2, and the output density difference is
considered to be more in line with the requirements when it is within the range of ±0.2 p/m2. Figs. 26and27 show the operation
effect of the MPC controller designed with PEM-GM and BJ as the prediction model in the MassMotion crowd motion simulation
system.
According to parts (a) and (b) in Figs. 26 and 27, we can visually observe the change in the average density of the channel
before and after railing control within the range delineated by the dotted line. After the implementation of the control measures,
the distribution of crowd density in the passage is significantly uniform, and the original high density phenomenon on one side of the
passage is effectively alleviated. This shows that the dynamic control measures of the railings have a positive impact on the traffic
efficiency of the high-density areas in the channel. For part (c) in Figs. 26and27, it can be seen from the MassMotion crowd motion
simulation results that the density difference on both sides of the railing in the bidirectional flow channel fluctuates significantly
and congestion occurs frequently under the uncontrolled state (blue line in the density difference). After the introduction of control
measures during intensive periods (the red line in the density difference), the system’s crowd density difference fluctuations are
significantly reduced and the crowd density distribution becomes stable, further verifying the effectiveness of dynamic railing control
in alleviating congestion and improving traffic efficiency.
28

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 24. Simulation results of BJ model and PEM-GM model with disturbances.
In order to clearly compare the performance difference between the MPC controller designed based on the PEM-GM prediction
model and the MPC controller designed based on the BJ prediction model in the MassMotion crowd motion simulation system, the
differences between the density difference of each sample and the target density difference in the two sets of simulation results
are counted, and the changes in the system output during the entire simulation process are analyzed. The results are shown in Fig.
28. The red squares in the figure represent abnormal values. These values mainly appear in the initial control stage of the system
and are concentrated around time 0 in Figs. 26and27. These abnormal points have no substantial impact on our analysis. It can
also be seen from the box plot that the performance of the MPC controller designed based on the BJ prediction model is slightly
better than the crowd separation effect under the MPC controller designed based on the PEM-GM prediction model. In summary,
the dynamic adaptive railing control measures effectively optimize the density distribution of the crowd in the bidirectional flow
channel, alleviate the congestion pressure in the high-density area, and improve the overall stability and traffic efficiency of the
channel.
5.4.3. Effect of railing control on flow distribution
Considering that the crowd’s response to changes in the diversion railings is not instantaneous and involves a physical response
delay, there exists a time lag between the optimal control actions computed by the MPC and the actual behavior of the crowd.
This lag leads to deviations in crowd density regulation on short time scales. Furthermore, Fig. 29 illustrates the changes in crowd
movement trajectories influenced by the transition in diversion states before and after the railing adjustments. It can be observed
that the crowd prioritizes avoiding the moving railings and shifts toward the direction of the railing movement during each railing
29

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 25. IAE diagrams of PEM-GN and BJ models.
Fig. 26. The operation effect of the controller designed with the PEM-GM model as a prediction model in the MassMotion system.
30

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 27. The operation effect of the controller designed with the BJ model as a prediction model in the MassMotion system.
Fig. 28. Output statistics of PEM-GN and BJ models.
31

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 29. The influence of the railing position on passenger path.
change. Consequently, the area on the side of the railing’s movement is temporarily reduced, while the area on the opposite side
temporarily expands, resulting in short-term density peaks.
The adjustment of the diversion railing position requires passengers to take time to adapt their paths and redistribute, resulting
in short-term inertia in the physical implementation of optimal control commands. This inertia is manifested in that after the railing
control command is issued, the crowd fails to immediately and evenly spread to the adjusted space, thus forming an instantaneous
density imbalance in the local area, resulting in a brief peak fluctuation on the density difference curve. From the perspective of
dynamic changes in passenger movement paths, it can be observed that passengers instinctively avoid the direction of the railing’s
movement during the railing adjustment period. This causes the area on the side of the moving railing to be temporarily compressed,
while the opposite side is released, resulting in an instantaneous density shift.
To more specifically illustrate the physical characteristics of local crowd density changes during the railing adjustment process,
we extracted regional density data from time periods before and after the railing adjustment, generating the density heatmaps shown
in Fig. 30. The density at each point is calculated by taking a circular neighborhood of 3.25 m2 centered at that point, counting the
number of individuals within the area, and computing the local density accordingly. It is important to note that the regions labeled
N1 and N2 in the figure correspond to the same spatial location before and after the railing adjustment, but are situated on opposite
sides of the railing in its new configuration shown in Fig. 30(b). During the transition to this new configuration, individuals originally
located in region N1 rapidly converge toward the direction of railing movement to avoid its path, resulting in a short-term increase
in local density on that side. In contrast, although the new area N2 released by the movement of the railing has been opened, it has
not been filled immediately due to the physical inertia of the crowd’s response, causing N2 to be in a low-density or even nearly
empty state for a short period of time. This phenomenon reveals an asymmetry in the regulation of crowd density. Specifically,
following a spatial mutation caused by the railing movement, the pressure on the initially congested side is temporarily relieved
through local compression, whereas the newly opened side cannot form an effective inflow due to the delay of the migration path
and behavioral inertia, which ultimately leads to a certain difference in the crowd density distribution on both sides in a short period
of time. This non-equilibrium evolution process of spatial density is an important reason for the peak of the density difference curve
observed in Figs. 26and27.
5.5. Analysis of density difference caused by railing regulation
During the dynamic adjustment of railings to guide pedestrian flow, the system may exhibit an overshoot and oscillatory response
in crowd density differences, known as the hunting effect. This effect typically manifests as periodic or severe oscillations in crowd
density regulation, especially in high-density areas, arising from a mismatch between control strategies and pedestrian behavior
responses. Such instability not only reduces the efficiency of crowd organization but also poses potential safety risks, and thus has
attracted considerable attention in both physical system and transportation engineering domains. Accordingly, we focus on analyzing
the crowd density difference response induced by railing adjustments under different transformation cycles. Specifically, we explore
the mechanisms and periodic conditions underlying the hunting effect from two perspectives, namely the overall fluctuation energy
quantified by the root mean square (RMS) value, and the dynamic abruptness represented by slope variations.
In this study, the RMS metric is employed to quantify the overall intensity of fluctuations in crowd density differences under
different railing adjustment cycles. The RMS can be interpreted as the system’s energy response level to disturbances, reflecting the
average amplitude of density difference oscillations per unit time. Based on the system’s non-parametric identification results, which
revealed a delayed response time of 6 s, the minimum transformation cycle for the railing adjustments is set to 6 s. Additional cycles
32

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Fig. 30. Regional crowd density heatmaps before and after railing adjustment.
Table 14
Crowd density difference and slope indicators under different railing transformation cycles.
Cycle
6 s 8 s 10 s 20 s 40 s 60 s 80 s
Indicator
Density difference RMS 0.1480 0.1417 0.1616 0.1449 0.1460 0.1466 0.1466
Maximum slope 0.2419 0.2352 0.2352 0.2272 0.2164 0.2231 0.2218
Slope RMS 0.1178 0.0997 0.0925 0.0627 0.0440 0.0380 0.0332
are set at 8 s, 10 s, 20 s, 40 s, 60 s, and 80 s. Throughout the experiments, the pedestrian inflow on both sides of the channel is
maintained at a constant rate to eliminate external interference. The experimental results are presented in Table 14.
Analysis of the RMS results in Table 14 reveals that when the transformation cycle is set to 10 s, the fluctuation intensity of the
crowd density difference reaches a local peak, significantly higher than that observed under other cycle settings. This phenomenon
may suggest a coupling between the transformation cycle and the system’s inherent delay time scale, potentially triggering an
instability akin to resonance excitation. In contrast, under cycles of 6 s, 8 s, 20 s, and longer, the RMS values exhibit relatively
moderate variations, indicating a more subdued overall system response without pronounced overshoot or oscillation. However,
while RMS serves as a robust indicator of overall energy, it does not sufficiently capture short-term abrupt changes in the time
domain. As a result, it may fail to fully identify explosive instability phenomena that may occur during the railing adjustment
process.
In order to make up for the above shortcomings, this paper introduces the time domain first-order derivative (slope) analysis
method to reveal the dynamic change characteristics in the process of density difference regulation. By analyzing the slope sequence
of the density difference, the speed and intensity of the system response can be intuitively reflected. Specifically, calculating the
maximum and RMS values of the slope helps capture local upheavals and fluctuations in the overall regulation rate. The maximum
slope changes slightly, but as the cycle increases, the regulation speed of the system gradually slows down, especially when the
cycle is short, the density difference changes more dramatically, and the possibility of rapid fluctuations is greater. The slope RMS
value more sensitively reflects the severity of the overall response of the system. When the period increases from 6 s to 80 s, the
slope RMS decreases from 0.1178 to 0.0332, a decrease of about 71.81%. This shows that the shorter the period, the more intense
the system adjustment process, and the more likely the density difference will produce a sudden change.
In summary, the RMS energy analysis and slope analysis serve as complementary approaches. The former reveals the overall
fluctuation level of the system, while the latter captures abrupt dynamic changes during the railing transformation process. Together,
they provide multi-dimensional support for identifying the hunting effect. Simulation results indicate that the emergence of the
hunting effect is closely linked to the railing transformation cycle. When the transformation cycle is too short, such as 6 s or 8 s, the
overall system energy remains low, yet the rapid adjustment poses a risk of instability. Notably, the 10 s cycle is the most critical,
exhibiting both resonance-like energy excitation and high local slope values. In addition, increasing the railing transformation
cycle can significantly alleviate the tendency of sudden changes and improve the stability of system regulation. Therefore, careful
consideration should be given to the alignment between control rhythm and pedestrian response characteristics in the design of
practical dynamic railing control strategies. Specifically, it is essential to avoid overly frequent adjustments or synchronization with
the inherent delay in crowd responses, in order to prevent potential oscillatory instabilities induced by the control mechanism itself.
33

X. Yang et al.
Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
Table 15
Numerical range of evaluation levels.
Evaluation level
|     |     | Safety level (I) |     | Low risk level (II) |     | Medium risk level (III) |     | High risk level (IV) |
| --- | --- | ---------------- | --- | ------------------- | --- | ----------------------- | --- | -------------------- |
Metric
| T   |     |     | (0,80]  | (80,120]  |     |     | (140,160] | (160,240]  |
| --- | --- | --- | ------- | --------- | --- | --- | --------- | ---------- |
| C   |     |     | (0,0.1] | (0.1,0.2] |     |     | (0.2,0.3] | (0.3,0.44] |
| 𝛥𝑅  |     |     | (0,0.1] | (0.1,0.2] |     |     | (0.2,0.3] | (0.3,0.44] |
Table 16
Weight results.
Weight
|     |     |     | Subjective weight |     | Objective weight |     | Combined weight |     |
| --- | --- | --- | ----------------- | --- | ---------------- | --- | --------------- | --- |
Weight
|     | T   |     | 0.1220 |     | 0.2555 |     | 0.1754 |     |
| --- | --- | --- | ------ | --- | ------ | --- | ------ | --- |
|     | C   |     | 0.5584 |     | 0.3712 |     | 0.4835 |     |
|     | 𝛥𝑅  |     | 0.3196 |     | 0.3733 |     | 0.3411 |     |
Table 17
Characteristic values in the cloud model and grade scores.
|  Level |     |       |     |      |      |        |      | Score  |
| ------ | --- | ----- | --- | ---- | ---- | ------ | ---- | ------ |
|        | T   |       |     |      | C/𝛥𝑅 |        |      |        |
|        | 𝐸   | 𝐸     |     | 𝐻    | 𝐸    | 𝐸      | 𝐻    |        |
|        | 𝑥   | 𝑛     |     | 𝑒    | 𝑥    | 𝑛      | 𝑒    |        |
|  I     | 40  | 13.33 |     |      | 0.05 | 0.0167 |      | 90     |
|  II    | 100 | 6.67  |     |      | 0.15 | 0.0167 |      | 70     |
|  III   |     |       |     | 0.02 |      |        | 0.02 |        |
|        | 150 | 3.33  |     |      | 0.25 | 0.0167 |      | 50     |
|  IV    | 200 | 13.33 |     |      | 0.35 | 0.0167 |      | 30     |
Table 18
Passenger traffic quality evaluation results in the channel.
|  Railing status |     | Comprehensive membership degree |     |        |        |     |        | Score    |
| --------------- | --- | ------------------------------- | --- | ------ | ------ | --- | ------ | -------- |
|                 |     |                                 |     |        |        |     |        |          |
|                 |     | I                               |     | II     | III    |     | IV     |          |
|  Fixed railing  |     | 0.0005                          |     | 0.0494 | 0.1376 |     | 0.2307 | 17.1105  |
|  Under PEM      |     |                                 |     |        |        |     |        | 28.2454  |
|                 |     | 0.0817                          |     | 0.2971 | 0.0038 |     | 0      |          |
|  Under BJ       |     |                                 |     |        |        |     |        | 36.0984  |
|                 |     | 0.1361                          |     | 0.3263 | 0.02   |     | 0.0003 |          |
5.6. Analysis of traffic quality results
Combined with the actual research needs of the case station structure [71], the numerical range of the evaluation levels
corresponding to the three metrics, namely T, C, and 𝛥𝑅, is defined by Table  15.
This section focuses on comparing the passenger flow quality in the channel under the MPC control strategies designed based on
the PEM-GM model and the BJ model, as well as in the absence of control strategy. The weights of the evaluation metrics, calculated
by using the method described in Section 3.4, are presented in Table  16. In the AHP method, the judgment matrix is denoted by
1 1∕4 1∕3
⎡ ⎤
⎢4 1 2 ⎥, and its consistency ratio is 𝐶𝑅 = 0.01577 < 0.1, indicating that the matrix’s consistency is within the acceptable
⎢ ⎣3 1∕2 1 ⎥
⎦
range.
Based on the cloud model, the characteristic values of each evaluation metric under different grade levels are calculated. Grade
scores are manually assigned, with higher scores indicating better passenger flow quality in the corresponding area. The results are
shown in Table  17. The evaluation outcomes are presented in Table  18. The results demonstrate that, following the introduction
of control strategies, the passenger traffic quality in the channel improves from a high risk level to a low risk level, indicating
that the implemented control measures have a positive effect on optimizing flow conditions. A further comparison between the
control effects of the PEM-based and BJ-based models reveals that although both strategies succeed in maintaining the risk level
within a low range, the MPC control strategy based on the BJ model achieves a higher score than that based on the PEM model.
This suggests that the BJ-based strategy performs better in enhancing passenger flow quality. These findings are consistent with the
analysis presented in Section 5.4, further validating the relative superiority of the BJ-based control strategy over the PEM-based
approach.
6. Conclusions
Aiming at the inadequacy of traditional static devices or manually adjustable diversion railing in dealing with dynamic changes of
passengers in bidirectional flow channels during peak hours, this paper proposes a data-driven crowd dynamic system identification
method, and designs an adaptive railing control strategy based on crowd dynamics. Through system identifications by the linear
polynomial model, SS model and NLARX, the input–output prediction model of the black-box system of crowd movements in
34

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
bidirectional flow channels under the control of dynamic diversion railing is established, and the effectiveness of the identification
model is evaluated by evaluation metrics. A novel MPC method for controlling the position of diversion railings is proposed, which
fully considers the robustness of the system, the ability to track crowd density differences, the movement of control input variables,
and the violation of existing variable constraints. The simulation results show that: (1) The linear polynomial BJ model and the SS
PEM-GM model can better describe the crowd dynamic system than the NLARX model. (2) The control command obtained based
on the MPC controller can effectively adjust the position of the railing, achieve a dynamic balance of the bidirectional flow density
in the channel, and effectively improve the efficiency and safety of crowd passage. (3) The MPC controller designed for dynamic
railings can indeed improve traffic quality based on the developed quality assessment model. (4) The controller with BJ as the
prediction model is slightly better than the one with PEM-GM as the prediction model in terms of overall crowd traffic quality, but
both can meet the requirements. The proposed dynamic railing control method has strong robustness, adaptability, and scalability,
and can provide innovative solutions and important decision-making support for the refined management of high-density crowds in
bidirectional flow channels.
Although the MPC-based dynamic railing control method proposed in this study demonstrates significant advantages in managing
bidirectional flows, certain limitations still remain. For instance, the computational efficiency of the control algorithm is constrained
by the performance of embedded hardware, potentially leading to delays in real-time responses at ultra-large hub stations. Future
research could focus on developing hybrid sensing systems that integrate multimodal sensors to enhance adaptability to dynamic
environments. Additionally, exploring edge computing deployment strategies and model lightweighting to meet low-latency control
demands represents a promising direction for future research in the intelligent closed-loop pedestrian management.
CRediT authorship contribution statement
Xiaoxia Yang: Writing – review & editing, Validation, Supervision, Software, Methodology, Conceptualization. Guoqing
Zhang: Writing – original draft, Visualization, Software, Methodology, Data curation. Shuchao Cao: Writing – review & editing,
Methodology. Yongxing Li: Writing – review & editing, Investigation.
Declaration of competing interest
The authors declare that they have no known competing financial interests or personal relationships that could have appeared
to influence the work reported in this paper.
Acknowledgments
This work is supported by the National Natural Science Foundation of China under Grants 62373209 and 72374087, and the
Shandong Province Higher Education Youth Innovation Team Project under Grant 2023KJ119.
Data availability
Data will be made available on request.
References
[1] Q. Zhao, Research on Passenger Flow Control of Urban Rail Transit Transfer Passages Based on Floor Field Model Master’s thesis, Southwest Jiaotong
University, 2021.
[2] J.J. Fruin, Pedestrian planning and design metropolitan association of urban designers and environmental planner, 1971.
[3] X. Li, Z. Huang, S. Liu, J. Wu, Y. Zhang, Short-term subway passenger flow prediction based on time series adaptive decomposition and multi-model
combination (IVMD-SE-MSSA), Sustainability 15 (10) (2023) 7949.
[4] M. Zhou, S. Ge, J. Liu, H. Dong, F. Wang, Field observation and analysis of waiting passengers at subway platform—A case study of Beijing subway
stations, Phys. A 556 (2020) 124779.
[5] H. Xue, L. Jia, J. Guo, Adaptive multilevel collaborative passenger flow control in peak hours for a subway line, Adv. Math. Phys. 2020 (1) (2020)
3862157.
[6] L. Xu, J. Lu, S. Zhang, G. Ren, K. He, Subway multi-station coordinated dynamic control method considering transfer inbound passenger flow, Sustain.
(2071- 1050) 16 (24) (2024).
[7] M. Abu-Khader, Impact of human behaviour on process safety management in developing countries, Process. Saf. Environ. Prot. 82 (6) (2004) 431–437.
[8] Z. Yu, Research on Optimization Method of Subway Diversion Fence Management Based on Short term Passenger Flow Prediction Master’s thesis, Beijing
Jiaotong University, 2023.
[9] R. Hughes, The flow of large crowds of pedestrians, Math. Comput. Simulation 53 (4–6) (2000) 367–370.
[10] J. Qiao, L. Sun, S. Qiu, J. Rong, X. Liu, Reducing bidirectional pedestrian conflict based on lane formation phenomenon in subway corridors, Promet-
Traffic& Transp. 29 (5) (2017) 489–502.
[11] R.L. Hughes, A continuum theory for the flow of pedestrians, Transp. Res. Part B: Methodol. 36 (6) (2002) 507–535.
[12] V.J. Blue, J.L. Adler, Cellular automata microsimulation for modeling bi-directional pedestrian walkways, Transp. Res. Part B: Methodol. 35 (3) (2001)
293–312.
[13] J. Zhang, W. Klingsch, A. Schadschneider, A. Seyfried, Ordering in bidirectional pedestrian flows and its influence on the fundamental diagram, J. Stat.
Mech. Theory Exp. 2012 (02) (2012) P02002.
[14] C. Feliciani, K. Nishinari, Empirical analysis of the lane formation process in bidirectional pedestrian flow, Phys. Rev. E 94 (3) (2016) 032304.
[15] R. Ye, L. Lian, Y. Zeng, A quantitative analysis on bidirectional pedestrian flows through angled corridors, Phys. A 641 (2024) 129723.
35

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
[16] J. Qiao, L. Sun, Q. Gong, J. Rong, X. Liu, Lane formation rule of bidirectional pedestrians flow in rail transit corridor, J. Beijing Univ. Technol. 43 (12)
(2017) 1916–1921.
[17] J. Dai, X. Li, L. Liu, Simulation of pedestrian counter flow through bottlenecks by using an agent-based model, Phys. A 392 (9) (2013) 2202–2211.
[18] D. Helbing, I. Farkas, T. Vicsek, Simulating dynamical features of escape panic, Nature 407 (6803) (2000) 487–490.
[19] R. Alizadeh, A dynamic cellular automaton model for evacuation process with obstacles, Saf. Sci. 49 (2) (2011) 315–323.
[20] K. Nishinari, M. Fukui, A. Schadschneider, Cellular automation models for traffic flow and metastability, IFAC Proc. Vol. 36 (14) (2003) 341–346.
[21] D. Yanagisawa, A. Kimura, A. Tomoeda, R. Nishi, Y. Suma, K. Ohtsuka, K. Nishinari, Introduction of frictional and turning function for pedestrian outflow
with an obstacle, Phys. Rev. E— Stat. Nonlinear, Soft Matter Phys. 80 (3) (2009) 036110.
[22] L. Sun, W. Luo, L. Yao, S. Qiu, J. Rong, A comparative study of funnel shape bottlenecks in subway stations, Transp. Res. Part A: Policy Pr. 98 (2017)
14–27.
[23] T. Mandal, K.R. Rao, G. Tiwari, Evacuation of metro stations: A review, Tunn. Undergr. Space Technol. 140 (2023) 105304.
[24] X. Yang, W. Dai, Y. Li, X. Yang, An efficient evacuation path optimization for passengers in subway stations under floods, Tunn. Undergr. Space Technol.
143 (2024) 105473.
[25] X. Yang, L. Qu, Y. Li, Y. Kang, Alighting and boarding time prediction in different types of waiting areas at subway stations, Tunn. Undergr. Space
Technol. 141 (2023) 105337.
[26] B. Wu, Study on the Impact of Metro Guide Railing onEmergency Evacuation and Its Setting Optimization Master’s thesis, Capital University of Economics
and Business, 2019.
[27] Y. Li, Research on Subway Station Operation and Emergency Evacuation Passenger Flow Organization Method Master’s thesis, Kunming University of
Science and Technology, 2017.
[28] J. Wang, B. Jin, J. Li, F. Chen, Z. Wang, J. Sun, Method for guiding crowd evacuation at exit: The buffer zone, Saf. Sci. 118 (2019) 88–95.
[29] N. Mu, C. Shi, X. Xu, J. Li, Study on influence of diversion railings on personnel evacuation of subway platform, J. Saf. Sci. Technol. 14 (2018) 175–179.
[30] S. Liang, T. Jun, N. Song, Study on the evacuation tactics of platform with exits distributed uneven, Fire Sci. Technol. (2013).
[31] P. Wu, Y. Wang, J. Jiang, J. Wang, R. Zhou, Evacuation optimization of a typical multi-exit subway station: Overall partition and local railing, Simul.
Model. Pr. Theory 115 (2022) 102425.
[32] H. Chen, Y. Wang, J. Wang, H. Li, J. Jiang, L. Ni, R. Zhou, Effect of S-shaped guardrails on pedestrian crowd flows in bottleneck areas, Saf. Sci. 159
(2023) 106020.
[33] G. Gorbil, E. Gelenbe, Opportunistic communications for emergency support systems, Procedia Comput. Sci. 5 (2011) 39–47.
[34] C.N. van der Wal, M.A. Robinson, W.B. de Bruin, S. Gwynne, Evacuation behaviors and emergency communications: An analysis of real-world incident
videos, Saf. Sci. 136 (2021) 105121.
[35] Z. Zhang, L. Jia, Y. Qin, Optimal number and location planning of evacuation signage in public space, Saf. Sci. 91 (2017) 132–147.
[36] F. Akhter, S. Khadivizand, H.R. Siddiquei, M.E.E. Alahi, S. Mukhopadhyay, IoT enabled intelligent sensor node for smart city: Pedestrian counting and
ambient monitoring, Sensors 19 (15) (2019) 3374.
[37] Q. Gan, Z. Liu, T. Liu, Y. Chai, An indoor evacuation guidance system with an AR virtual agent, Procedia Comput. Sci. 213 (2022) 636–642.
[38] M.A. Lopez-Carmona, A. Paricio-Garcia, LED wristbands for cell-based crowd evacuation: An adaptive exit-choice guidance system architecture, Sensors
20 (21) (2020) 6038.
[39] M. Haghani, Optimising crowd evacuations: Mathematical, architectural and behavioural approaches, Saf. Sci. 128 (2020) 104745.
[40] M. Haghani, R. Lovreglio, Data-based tools can prevent crowd crushes, Science 378 (6624) (2022) 1060–1061.
[41] M. Haghani, M. Sarvi, Stated and revealed exit choices of pedestrian crowd evacuees, Transp. Res. Part B: Methodol. 95 (2017) 238–259.
[42] H. Wang, Q. Chen, J. Yan, Z. Yuan, D. Liang, Emergency guidance evacuation in fire scene based on pathfinder, in: 2014 7th International Conference
on Intelligent Computation Technology and Automation, IEEE, 2014, pp. 226–230.
[43] M.A. Lopez-Carmona, System identification for the design of behavioral controllers in crowd evacuations, Transp. Res. Part C: Emerg. Technol. 144 (2022)
103913.
[44] X. Guo, Z. Lin, D. Yang, Y. Yang, L. Jiang, Y. Liu, Experimental evaluation on PID-based adaptive longitudinal ventilation control of tunnel fire smoke,
J. Wind Eng. Ind. Aerodyn. 254 (2024) 105884.
[45] I. Tunc, M.T. Soylemez, Fuzzy logic and deep q learning based control for traffic lights, Alex. Eng. J. 67 (2023) 343–359.
[46] I.I. Sirmatel, N. Geroliminis, Mixed logical dynamical modeling and hybrid model predictive control of public transport operations, Transp. Res. Part B:
Methodol. 114 (2018) 325–345.
[47] M.A. Lopez-Carmona, A.P. Garcia, Linear and nonlinear model predictive control (MPC) for regulating pedestrian flows with discrete speed instructions,
Phys. A 625 (2023) 128996.
[48] M.A. Lopez-Carmona, A.P. Garcia, Multiple-input-single-output prediction models of crowd dynamics for model predictive control (MPC) of crowd
evacuations, Transp. Res. Part C: Emerg. Technol. 154 (2023) 104268.
[49] B. Jin, J. Wang, Y. Wang, Y. Gu, Z. Wang, Temporal and spatial distribution of pedestrians in subway evacuation under node failure by multi-hazards,
Saf. Sci. 127 (2020) 104695.
[50] X. Yang, Y. Yang, Y. Li, X. Yang, Path planning for guided passengers during evacuation in subway station based on multi-objective optimization, Appl.
Math. Model. 111 (2022) 777–801.
[51] D. Helbing, P. Molnar, Social force model for pedestrian dynamics, Phys. Rev. E 51 (5) (1995) 4282.
[52] X. Huang, Quantitative Research on the Circulation Space of High School Under the Background of ‘‘Non-Graded Instruction’’ Master’s thesis, Southeast
University, 2023.
[53] L. Ljung, T. Chen, B. Mu, A shift in paradigm for system identification, Internat. J. Control 93 (2) (2020) 173–180.
[54] P. Van Overschee, B. De Moor, Subspace Identification for Linear Systems: Theory—Implementation—Applications, Springer Science & Business Media,
2012.
[55] T. Chen, H. Ohlsson, L. Ljung, On the estimation of transfer functions, regularizations and Gaussian processes—Revisited, Automatica 48 (8) (2012)
1525–1535.
[56] V. Balakrishnan, System identification: theory for the user (second edition), Automatica 38 (2) (2002) 375–378.
[57] I.M. Pataro, J.D. Gil, J.L. Guzmán, M. Berenguel, J.M. Lemos, Hierarchical control based on a hybrid nonlinear predictive strategy for a solar-powered
absorption machine facility, Energy 271 (2023) 126964.
[58] I. The MathWorks, System Identification Toolbox: User’s Guide, Version 2023Ra, The MathWorks, Inc., 2023.
[59] J. Zhang, Hybrid Systems and Its Applications in Nonlinear Control Systems (Ph.D. thesis), Zhejiang University, 2005.
[60] W. Xiang, S. Sang, S. Han, S. Liu, X. Zhou, D. Wang, Assessment of CO2 geological sequestration potential in the Northern Jiangsu-Southern yellow Sea
Basin via AHP-CRITIC methodology, Int. J. Greenh. Gas Control. 142 (2025) 104321.
[61] B.C. Pinheiro, P.H. de Mello SantÁna, AHP-based decision making to selecting energy-efficient air conditioning equipaments in a commercial building,
Energy Build. 329 (2025) 115281.
[62] R. Khorshidi, A. Hassani, Comparative analysis between TOPSIS and PSI methods of materials selection to achieve a desirable combination of strength
and workability in Al/SiC composite, Mater. Des. ( 1980- 2015) 52 (2013) 999–1010.
36

X. Yang et al. Physica A: Statistical Mechanics and its Applications 672 (2025) 130662
[63] Zhouxiaoliuting, Research on Comprehensive Effectiveness Evaluation Technology of Early Warning Aircraft Master’s thesis, Harbin Institute of Technology,
2018.
[64] N. Sharkasi, S. Rezakhah, A modified CRITIC with a reference point based on fuzzy logic and hamming distance, Knowl.-Based Syst. 255 (2022) 109768.
[65] H. Chen, G.Q. Shen, Z. Feng, Y. Liu, Assessment of the vulnerability of urban metro to rainstorms based on improved cloud model and evidential reasoning,
Tunn. Undergr. Space Technol. 157 (2025) 106353.
[66] Zengkai, Research on Evaluation of Regional Railway Public Transit OperationBased on Cloud Model Master’s thesis, Beijing Jiaotong University, 2020.
[67] Z. Li, F. Yan, Z. Shi, Y. Jian, C. Hua, Y. Si, X. Yang, Multi-agent behavior simulation for metro station passenger, J. Syst. Simul. 32 (12) (2020) 2341–2352.
[68] S.S. Shapiro, M.B. Wilk, An analysis of variance test for normality (complete samples), Biometrika 52 (3–4) (1965) 591–611.
[69] R. Huang, X. Zhao, Y. Yuan, Q. Yu, C. Zhou, W. Daamen, Experimental study on evacuation behaviour of passengers in a high-deck coach: A Chinese
case study, Phys. A 579 (2021) 126120.
[70] D. Ming, Research on Evacuation and Emergency Facilities on the Medium and Low Speed Maglev Railway Bridges Master’s thesis, Beijing Jiaotong
University, 2020.
[71] Yuanzezhong, Passengers’ Dynamic Travel Route Choice Modeling Based onCongestion Index in Urban Rail Transit Networks Master’s thesis, Beijing
Jiaotong University, 2022.
37