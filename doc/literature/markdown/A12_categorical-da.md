Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
RESEARCH ARTICLE
Data assimilation and agent-based modelling: towards
the incorporation of categorical agent parameters[version 2;
peer review: 2 approved]
Patricia Ternes 1,2, Jonathan A Ward3, Alison Heppenstall 4-6, Vijay Kumar2,
Le-Minh Kieu7, Nick Malleson 1,2,4
1School of Geography, University of Leeds, Leeds, UK
2Leeds Institute for Data Analytics, University of Leeds, Leeds, UK
3School of Mathematics, University of Leeds, Leeds, UK
4Alan Turing Institute, London, UK
5School of Political and Social Sciences, University of Glasgow, Glasgow, UK
6MRC/CSO Social and Public Health Sciences Unit, University of Glasgow, Glasgow, UK
7Department of Civil and Environmental Engineering, University of Auckland, Auckland, New Zealand
v2 First published: 27 Oct 2021, 1:131 Open Peer Review
https://doi.org/10.12688/openreseurope.14144.1
Latest published: 20 Jul 2022, 1:131
https://doi.org/10.12688/openreseurope.14144.2
Approval Status
1 2
Abstract
This paper explores the use of a particle filter—a data assimilation version 2
method—to incorporate real-time data into an agent-based model.
(revision)
We apply the method to a simulation of real pedestrians moving view
20 Jul 2022
through the concourse of Grand Central Terminal in New York City
(USA). The results show that the particle filter does not perform well
version 1
due to (i) the unpredictable behaviour of some pedestrians and (ii)
27 Oct 2021 view view
because the filter does not optimise the categorical agent parameters
that are characteristic of this type of model. This problem only arises
because the experiments use real-world pedestrian movement data, 1. Nikolai W. F. Bode , University of Bristol,
rather than simulated, hypothetical data, as is more common. We
Bristol, UK
point to a potential solution that involves resampling some of the
variables in a particle, such as the locations of the agents in space, but 2. Manuel Pulido, Universidad Nacional del
keeps other variables such as the agents’ choice of destination. This
Nordeste, Corrientes, Argentina
research illustrates the importance of including real-world data and
provides a proof of concept for the application of an improved particle Any reports and responses or comments on the
filter to an agent-based model. The obstacles and solutions discussed
article can be found at the end of the article.
have important implications for future work that is focused on
building large-scale real-time agent-based models.
Keywords
Agent-Based Modelling, Crowd Simulation, Data Assimilation, Particle
Filter
Page 1 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
This article is included in the Horizon 2020
gateway.
This article is included in the European
Research Council (ERC) gateway.
Corresponding authors: Patricia Ternes (p.ternesdallagnollo@leeds.ac.uk), Nick Malleson (n.s.malleson@leeds.ac.uk)
Author roles: Ternes P: Conceptualization, Data Curation, Formal Analysis, Investigation, Methodology, Software, Validation,
Visualization, Writing – Original Draft Preparation, Writing – Review & Editing; Ward JA: Conceptualization, Methodology, Supervision,
Writing – Original Draft Preparation, Writing – Review & Editing; Heppenstall A: Conceptualization, Methodology, Supervision, Writing –
Original Draft Preparation, Writing – Review & Editing; Kumar V: Data Curation, Formal Analysis, Investigation, Methodology, Software,
Writing – Original Draft Preparation; Kieu LM: Conceptualization, Writing – Original Draft Preparation, Writing – Review & Editing;
Malleson N: Conceptualization, Formal Analysis, Funding Acquisition, Investigation, Methodology, Project Administration, Software,
Supervision, Writing – Original Draft Preparation, Writing – Review & Editing
Competing interests: No competing interests were disclosed.
Grant information: This project has received funding from the European Research Council (ERC) under the European Union’s Horizon
2020 research and innovation programme (grant agreement No 757455), and through an internship funded by the UK Leeds Institute
for Data Analytics (LIDA).
The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript.
Copyright: © 2022 Ternes P et al. This is an open access article distributed under the terms of the Creative Commons Attribution License
, which permits unrestricted use, distribution, and reproduction in any medium, provided the original work is properly cited.
How to cite this article: Ternes P, Ward JA, Heppenstall A et al. Data assimilation and agent-based modelling: towards the
incorporation of categorical agent parameters [version 2; peer review: 2 approved] Open Research Europe 2022, 1:131
https://doi.org/10.12688/openreseurope.14144.2
First published: 27 Oct 2021, 1:131 https://doi.org/10.12688/openreseurope.14144.1
Page 2 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
generally, the available data do not have all the necessary spatio-
|              |                            |     |     |     |     |     | temporal  | information  | to  | cover  | both  individual  |     | actions  | and   |
| ------------ | -------------------------- | --- | --- | --- | --- | --- | --------- | ------------ | --- | ------ | ----------------- | --- | -------- | ----- |
|  R EV IS ED  |  Amendments from Version 1 |     |     |     |     |     |           |              |     |        |                   |     |          |       |
global behaviour. Despite the progress that has been made in
This new version addresses the comments from reviewer 1 and
reviewer 2. There are no fundamental changes to the underlying  the static calibration of ABMs3,6, little progress has been made
work; rather the new version includes greater elaboration and  towards methods that can control the uncertainty in models dur-
discussion of certain aspects. ing run time. This makes it hard to predict systems that rapidly
|     |     |     |     |     |     |     | evolve,  | such  as  pedestrian systems,  |     |     | in  | real-time  | using  | agent-  |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------------------------------ | --- | --- | --- | ---------- | ------ | ------- |
Any further responses from the reviewers can be found at
based models.
the end of the article
|     |     |     |     |     |     |     | Fortunately,      | methods  | developed  |           | in  other      | fields  | potentially  |        |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | -------- | ---------- | --------- | -------------- | ------- | ------------ | ------ |
|     |     |     |     |     |     |     | offer  solutions  | to       | the        | problems  | of  real-time  |         | model        | updat- |
Plain language summary ing  in  response  to  new  observations. The  technique  of  ‘data
The use of computer models to simulate the movement of a   assimilation’7 (DA), which has been well studied in highly com-
| crowd  of  | people  | through  | a  busy  | environment,  | like  | a  train   |     |     |     |     |     |     |     |     |
| ---------- | ------- | -------- | -------- | ------------- | ----- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
putational fields such as meteorology7 and the earth sciences
station or city centre, is a useful way to manage busy spaces.  more broadly8, is a primary candidate. DA is founded on the
The  technique  of  agent-based  modelling  is  often  used  to   premise  that  observations  of  a  system  are  relatively  certain
simulate crowds. This method simulates the actions of all of  but sparse (sensors only generate data at discrete points), and
the people that might be in a crowd to try to predict how the  modelled  estimates  of  a  system  are  detailed  but  uncertain.
| whole  crowd  | will  | behave.  | One  | problem  | with  agent-based  |     |     |     |     |     |     |     |     |     |
| ------------- | ----- | -------- | ---- | -------- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
By combining observations and model estimates in real time
modelling is that it is very difficult to adapt a simulation in  “all  the  available  information”9  can  be  used  to  estimate  the
response to new data. This means that it is not possible to use   current true state of the underlying system. The approach is
the technique to simulate crowds in real time. distinct  from  traditional  ‘one-shot’  optimisation  approaches;
|     |     |     |     |     |     |     | DA  algorithms  | use  | real-time  | data  | to  | constrain  | the  | model’s  |
| --- | --- | --- | --- | --- | --- | --- | --------------- | ---- | ---------- | ----- | --- | ---------- | ---- | -------- |
This paper experiments with a method that can be used to opti- continued  evolution  against  observations  of  the  real  world10.
mise  an  agent-based  crowd  simulation  in  real  time  called   In  short,  whereas  calibration  methods  only  optimise  model
the particle filter. We show that the particle filter is not able  parameters,  DA  techniques  optimise  the  parameters  and  the
| to model the behaviour of virtual people (called ‘agents’) in   |     |               |     |       |                    |       | model state itself. |     |     |     |     |     |     |     |
| --------------------------------------------------------------- | --- | ------------- | --- | ----- | ------------------ | ----- | ------------------- | --- | --- | --- | --- | --- | --- | --- |
| some  circumstances,                                            |     | particularly  |     | when  | the  agents  have  | char- |                     |     |     |     |     |     |     |     |
acteristics  that  cannot  be  represented  on  a  numeric  scale,   In  recent  years,  efforts  have  been  made  towards  the  use  of
such as their chosen destination. We propose a potential solu- DA  techniques  with  agent-based  modelling10–17.  The  results
tion and run experiments to test its reliability. Although there  are promising, although limited by the controlled nature of the
is still a lot of work to do before the method can be used in   experiments.  Most  experiments  make  use  of  the  identical
| practice,  | this  paper  | makes  | an  | important  | first  step  | towards  a  |     |     |     |     |     |     |     |     |
| ---------- | ------------ | ------ | --- | ---------- | ------------ | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
twin experimental framework to obtain the ground truth state
better understanding of how to use a particle filter to create   to  be  used  as  the  real  world  ‘observation’  during  DA
real-time crowd simulations. steps11,12,14–17.  This  constraint  implies  that  pseudo-real  obser-
|     |     |     |     |     |     |     | vations    | will  never  | exhibit  | a  behaviour  |      | that  cannot  |          | be  fully  |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------------ | -------- | ------------- | ---- | ------------- | -------- | ---------- |
|     |     |     |     |     |     |     | described  | by  the      | model;   | ignoring      | the  | underlying    | complex- |            |
Introduction
Agent-based  modelling  (ABM)  is  an  interdisciplinary  field  ity and uncertainty inherent in many social systems, including
that has emerged from the study of nonlinear, complex adaptive   pedestrian behaviour. The identical twin approach also allows
systems  and  computational  modelling.  A  defining  character- for controlling the number of entities present in the observa-
istic  of  an  agent-based  model  is  the  simulation  of  discrete,   tions, and as a consequence, the number of simulated agents
heterogeneous  and  autonomous  agents1.  This  is  particularly   is normally kept in the order of units11 or a few dozen12,14–17.
relevant for the study of short-term human movements, such as   Another  common  constraint  is  related  to  the  model  environ-
pedestrian  dynamics,  where  higher-level  features  such  as  ment,  including  the  use  of  one-dimensional  environments12,15
crowding  emerge  from  interactions  and  behaviour  of  many   and  comprehensive  simplifications  of  real  environments14,16.
individual people. Usually model environment simplifications are combined with
identical twin experiments, which, again, implies a great deal
One of the biggest difficulties in modelling pedestrian behav- of control over the observations and of the agents’ behaviours.
iour in real time is that the inherent complexity of the sys- Finally, although categorical parameters are common in ABMs,
tem  causes  a  model  to  quickly  diverge  from  reality.  This   the  majority  of  the  agent-based  models  used  to  test  DA  do
uncertainty—i.e. the imprecision in modelling outputs2—can be  not  include  this  type  of  parameter  in  their  formulation,  and
reduced  through  robust  parameter  calibration. A  considerable  the main reason is related to the fact that DA methods have
body of work has gone in to calibrating agent-based models in   been developed for equation based models10,17.
| general  (e.g.  | 3)  | and  pedestrian  |     | models  | in  particular4.  | How- |     |     |     |     |     |     |     |     |
| --------------- | --- | ---------------- | --- | ------- | ----------------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
ever, even perfectly-calibrated models of complex systems will  This paper extends the state-of-the-art by experimenting with
diverge over time5 as their underlying systems evolve. In agent- DA and agent-based models under more realistic assumptions.
based models these problems are intensified since each agent has
|     |     |     |     |     |     |     | For  this,  | we  use  | an  ABM  | that  | simulates  | simple  | pedestrian   |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | -------- | -------- | ----- | ---------- | ------- | ------------ | --- |
a  set  of  parameters  (the  parameters  are  not  global)  and,   movements  across  a  train  station,  the  StationSim  model,  and
Page 3 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
a well-known DA technique, the particle filter (discussed to prevent some useful parameter values from being inadvert-
below)18. The model environment is designed to represent ently filtered out. This is an important result with respect to
a real station – the Grand Central Terminal in New York City, future work.
USA – the observations used reflect real pedestrian behaviour
and have been inferred from a CCTV camera at GCT, the The paper is structured as follows: first all necessary meth-
model has both continuous and categorical parameters and hun- ods and simulation details are defined, then the experiments and
dreds of agents are considered. results are presented, and, finally, the results are discussed and
conclusions are drawn. The software codes that underpin the
There are a range of DA techniques that could be used to assim- work discussed here and instructions for operating the codes
ilate data from Grand Central Terminal into the StationSim are available in full from the project code repository22.
model. Variations of the Kalman Filter are popular11,16,17,19,
but may not be entirely appropriate for application to ABM Methods
because they rely on Gaussian assumptions that do not hold in StationSim
highly non-linear ABMs. Instead, we chose the particle filter The model environment is rectangular with entry and exit gates
(PF)18 (another well-known DA technique) because they have on the environment boundaries (see Figure 1). Each agent rep-
been shown to work well with non-linear systems and, because resents a pedestrian that enters the system through one of the
they are decoupled from the underlying model, should work well gates (entrance gate) in a certain simulation step (activation
in situations where state corrections in the filter are difficult19. time) and tries to walk towards an assigned destination (exit
Although PFs have been in development for some decades20, gate) with constant speed (desired speed). The behaviour of
they have only been applied to ABMs a handful of times14,21, each agent is determined through three rules17:
and are still in their infancy with respect to their use in high-
1. The agent will try to walk in a straight line (ideal
dimensional applications.
path) towards the destination;
2. If the ideal path is blocked, the agent will try to take a
Interestingly, the vanilla PF implementation actually increases
side step to avoid collisions with other agents or the
the error in the simulated agent positions because the complex-
environment;
ity of some of the pedestrians’ behaviour means that the filter
inadvertently filters out some important particles initially. Hence, 3. If none of the above options are possible, the agent
before concluding, we trial an adapted approach that attempts will stand still.
Figure 1. General environment view. (a) View from the Grand Central Terminal (GCT). The grayscale lines represent real pedestrian
trajectories. The solid red line represents the station walls, the blue rectangles represents the 10 gates of the GCT concourse, and the
red dashed line separate the camera’s field of view from non-visible region. (b) General view of the model environment. The solid red
lines represent the station walls, the blue rectangles represent the gates, and the black circle represents an obstacle in the centre of the
concourse.
Page 4 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
These  rules  are  implemented  following17.  In  this  implemen- their exit gate. Importantly, the gˆ  value is related to the exit
i,t
tation,  each  agent  is  represented  by  a  disc  of  fixed  radius   gate that is a categorical parameter and, as we will discuss,
σ and the collisions are identified through hard disc dynamics   presents difficulties for the traditional PF.
equations23. In StationSim, collisions are defined as an overlap
between two agents (or between an agent and the environment)  Data & model parameterisation
within the next simulation step δt. This  section  outlines  the  real  data  used  and  the  process  of
|     |     |     |     |     |     | estimating  | suitable  | parameters  |     | for  StationSim  |     | to  allow  the   |
| --- | --- | --- | --- | --- | --- | ----------- | --------- | ----------- | --- | ---------------- | --- | ---------------- |
Mathematically, the time until overlapping between two agents is agent-based  model  to  simulate  the  dynamics  of  the  underly-
� � ing system. GCT, a rail and subway hub in Manhattan, New
−∆v⋅∆r− d
                                  ∆t= ,                                 (1) York  City  (USA),  has  been  chosen  for  two  reasons.  Firstly,
� �
∆v⋅∆v it is a large, busy terminal, so presents a useful test of the
� ability  for  a  DA  algorithm  to  update  the  state  of  a  crowd
| where  ∆r |   is  the  difference  |     | between  | the  agents  | positions,  |     |     |     |     |     |     |     |
| --------- | ---------------------- | --- | -------- | ------------ | ----------- | --- | --- | --- | --- | --- | --- | --- |
�
∆v   is  the  difference  between  the  agents  velocities,  and simulation in real time. Secondly, there is a readily available
| �   | � � � | �   | �   |     |     |     |     |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
d =(∆v ⋅∆r )2−(∆v ⋅∆v )(∆r ⋅∆r −(∑ σ )2). Note that if d < 0   data set24 that was created from CCTV footage and describes the
|     |     |     | i   | i   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
pedestrians’ trajectories across the main concourse of the ter-
| the  agents  | never  collide  | with  | each  | other.  The  | time  until   |             |           |           |              |        |      |              |
| ------------ | --------------- | ----- | ----- | ------------ | ------------- | ----------- | --------- | --------- | ------------ | ------ | ---- | ------------ |
|              |                 |       |       |              |               | minal,  so  | we  have  | detailed  | information  | about  | the  | underlying   |
overlapping between an agent and a vertical wall is
crowd on which to test the algorithm.
w ±σ −x
x ,                                     (2)
                                     ∆t=
|     |     |     | v   |     |     | The original GCT video is 33 minutes and 20 seconds long  |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
x
at 25 fps with a resolution of 720 × 480. The video was first
where w is the vertical wall x-position, x is the agent hori-
x processed by 24 who determined the raw trajectories using a
| zontal  position,  | and  v  | is  the  | agent  | horizontal  | velocity.  The   |     |     |     |     |     |     |     |
| ------------------ | ------- | -------- | ------ | ----------- | ---------------- | --- | --- | --- | --- | --- | --- | --- |
x Kanade-Lucas-Tomasi  (KLT)  keypoint  tracker25.  The  raw  tra-
± sign in Equation 2 is related to the agent direction of move-
jectories were further processed by 17 to correct the camera
ment: if the agent is moving towards the left wall, a positive
|                  |               |        |             |          |             | distortions  | and  | to  merge  | trajectories  | that  | had  been  | inadvert- |
| ---------------- | ------------- | ------ | ----------- | -------- | ----------- | ------------ | ---- | ---------- | ------------- | ----- | ---------- | --------- |
| sign  is  used,  | and  if  the  | agent  | is  moving  | towards  | the  right  |              |      |            |               |       |            |           |
ently split when the video data was first processed. (‘trajectory
wall, a negative sign is used. Note that if the agent does not
|                      |            |     |            |               |           | reconstruction’).  |     | The  trajectory  |     | reconstruction  | process  | needed  |
| -------------------- | ---------- | --- | ---------- | ------------- | --------- | ------------------ | --- | ---------------- | --- | --------------- | -------- | ------- |
| have  a  horizontal  | movement,  |     | then  the  | agent  never  | collides  |                    |     |                  |     |                 |          |         |
to be conducted manually and was extremely time consuming,
with a vertical wall. The overlap time between an agent and a
therefore only a two-minute section was reconstructed by 17.
horizontal wall can be obtained in an analogous way.
This particular window was chosen because the crowd density
remains relatively stable throughout17. A total of 274 individu-
| If  no  collision  | is  identified,  |     | i.e.  the  | time  until  | overlapping  |     |     |     |     |     |     |     |
| ------------------ | ---------------- | --- | ---------- | ------------ | ------------ | --- | --- | --- | --- | --- | --- | --- |
als are observed during the window. For these individuals, all
with another agent or environment, ∆t, is greater than δt, then
information required by the model is available: the time when
the agent will walk in the ideal path (rule 1). Otherwise, the
each pedestrian entered in the station, the place of entry, the speed
| agent  will  | try  to  move  | sideways  | to  | avoid  the  | collision. The  |               |              |     |             |                      |     |            |
| ------------ | -------------- | --------- | --- | ----------- | --------------- | ------------- | ------------ | --- | ----------- | -------------------- | --- | ---------- |
|              |                |           |     |             |                 | during  each  | trajectory,  |     | and  their  | final  destination.  |     | Although   |
direction (perpendicular to the left or right) is determined by a
these data are a much closer representation of true pedestrian
random binary choice, and the size of the movement is deter-
|                  |       |            |               |          |           | dynamics        | than  | the  hypothetical  |     | data  used  | in  similar  | work—           |
| ---------------- | ----- | ---------- | ------------- | -------- | --------- | --------------- | ----- | ------------------ | --- | ----------- | ------------ | --------------- |
| mined  randomly  | from  | a  normal  | distribution  | centred  | on  the   |                 |       |                    |     |             |              |                 |
|                  |       |            |               |          |           | e.g.  11,14—it  |       | is  important      | to  | note  that  | they         | are  somewhat   |
agent radius. The agent will only step sideways if the new loca-
dependent on the 2-minute window chosen by 17. Were another
| tion  is  empty  | and  within  | the  | defined  | environment  | (rule  2),  |         |          |               |      |        |               |          |
| ---------------- | ------------ | ---- | -------- | ------------ | ----------- | ------- | -------- | ------------- | ---- | ------ | ------------- | -------- |
|                  |              |      |          |              |             | window  | chosen,  | for  example  | one  | where  | the  density  | changes  |
otherwise the agent will stand and wait until it is possible to
dramatically, then the model might be less able to simulate the
move (rule 3).
underlying dynamics. Future work should extend the research
to more heterogeneous crowd data. All data used in this paper,
| Although  | the  behaviour  | of  each  | agent  | is  determined  | through  |     |     |     |     |     |     |     |
| --------- | --------------- | --------- | ------ | --------------- | -------- | --- | --- | --- | --- | --- | --- | --- |
including the video, the raw data and the processed data are
three simple rules, the interaction between the agents and the
publicly available17,24.
| random  choices  | that  arises  | from  | these  | interactions  | can  lead   |     |     |     |     |     |     |     |
| ---------------- | ------------- | ----- | ------ | ------------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
to  different  scenarios,  including  the  formation  of  crowds.   Figure 1 (a) illustrates several pedestrian trajectories obtained
Furthermore, the behaviour of each agent depends on two ini-
from these data after processing. Note that the southern por-
| tial  attributes  | (entrance  | gate  | and  activation  | time),  | a  continu- |     |     |     |     |     |     |     |
| ----------------- | ---------- | ----- | ---------------- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
tion of the station is not visible to the camera that was used
| ous  parameter  | (desired  | speed),  | a  categorical  | parameter  | (exit  |             |              |     |       |               |       |                  |
| --------------- | --------- | -------- | --------------- | ---------- | ------ | ----------- | ------------ | --- | ----- | ------------- | ----- | ---------------- |
|                 |           |          |                 |            |        | to  record  | the  crowd,  | so  | only  | the  visible  | part  | is  simulated.   |
gate), and a dynamic position. Finally, the state of an agent
|     |     |     |     |     |     | Figure  1  | (b)  shows  | a   | representation  | of  | the  model  | environ- |
| --- | --- | --- | --- | --- | --- | ---------- | ----------- | --- | --------------- | --- | ----------- | -------- |
i at time t is defined as ment with 53 m width and 50 m height, 11 gates, and a 4 m
� radius information booth in the centre of the concourse. Some
|                                       s |     | i={r i,v | ,gˆ i},                                     (3) |     |     |     |     |     |     |     |     |     |
| --------------------------------------- | --- | -------- | ----------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t t i t pseudo-real gates (gates from 7 to 10) are created to control
the agent entry and exit regions when the agents cross the line

where r  is the agent i position at time t,  gˆ  is a normal   that  separates  the  visible  region  from  the  non-visible  region.
| i,t |     |     |     | i,t |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
vector  that  indicates  the  agent  i  direction  of  movement  The average width of the ‘real’ gates (gates 0 to 6) is 13 ± 5 m,
towards the exit gate at time t, and v is the agent i desired
|     |     |     |     |     |     | so  we  create  | four  | 13.2  | m  gates  | to  represent  |     | the  southern   |
| --- | --- | --- | --- | --- | --- | --------------- | ----- | ----- | --------- | -------------- | --- | --------------- |
i
speed.  The  simulation  ends  when  all  agents  pass  through  boundary (gates 7 to 10).
Page 5 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Previous  work  on  integrating  DA  and ABM  have  tended  to   where g  is the entrance gate, G = 11 is the total number of
in
analyse  macro  rather  than  micro  patterns;  i.e.  the  simulated  gates,  G   is  the  total  number  of  gates  on  the  side  of  g .
|     |     |     |     |     |     |     |     | in  |     |     |     |     |     | in  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
data and observations are aggregated before being compared.  These  probability  distributions  describe  the  behaviour  of  real
There are advantages to this approach, such improved predictive   pedestrians observed in the GCT CCTV camera17.
ability, but here we choose to use the micro patterns (individ-
| ual agent and pedestrian trajectories) because the use of macro   |     |     |     |     |     |     | PF  |     |     |     |     |     |     |     |
| ----------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
patterns may mask underlying problems with our model or fil- DA  has  a  long  history  in  the  environmental  sciences  as  a
ter. For example, it would be possible for a model to simulate   means of updating models with the most recent observations;
|     |     |     |     |     |     |     | see  | 26  for  | a   | review.  Although  |     | it  typically  | requires  | larger   |
| --- | --- | --- | --- | --- | --- | --- | ---- | -------- | --- | ------------------ | --- | -------------- | --------- | -------- |
pedestrian density adequately but at the same time fail to simu-
|     |     |     |     |     |     |     | ensemble  |     | sizes  | than  other  | methods14,26,27,  | the  | PF  | is  chosen  |
| --- | --- | --- | --- | --- | --- | --- | --------- | --- | ------ | ------------ | ----------------- | ---- | --- | ----------- |
late the real trajectories (the ‘wrong’ model happened to produce
the ‘right’ result). The use of micro patterns provides a more   here  because  it  is  non-parametric  and  hence  better  suited  to
accurate  measure  of  the  difference  between  the  simulation   systems that exhibit non-linear and non-Gaussian behaviour28,
and  the  real  system,  which  is  important  for  identifying  the   such as agent-based models11.
compatibility of DA and ABMs. Many of the surprising results
|     |     |     |     |     |     |     | The  | goal  | of  DA  | is  to  | estimate  | a  posterior  | distribution,  | and   |
| --- | --- | --- | --- | --- | --- | --- | ---- | ----- | ------- | ------- | --------- | ------------- | -------------- | ----- |
we outline in later sections may have been masked if we had
the PF does this in a brute force manner by creating an ensem-
ignored the micro data.
ble of N model instances, called ‘particles’, and then simul-
We ultimately work towards the creation of tools that can be  taneously  running  the  particles  for  a  number  of  iterations,
used to make predictions for real environments in real time.  termed the DA ‘window’ (prediction step). When new obser-
vations arrive from the real system, the particles are paused,
There are many instances where visitors who enter an environ-
|     |     |     |     |     |     |     | and  | the  | updating  | step  | is  performed.  | For  | each  particle,  | an  |
| --- | --- | --- | --- | --- | --- | --- | ---- | ---- | --------- | ----- | --------------- | ---- | ---------------- | --- |
ment are tracked or counted—for example as a passenger passes
|     |     |     |     |     |     |     | importance  |     | weight  | is  calculated  |     | that  estimates  | how  | closely  |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ------- | --------------- | --- | ---------------- | ---- | -------- |
through a ticket gate to enter a public transport station—but fewer
examples of tracking people while they actually move through  the particle corresponds to the given observations. Here, this
the environment. This level of tracking also raises ethical and  weight is calculated for each particle by comparing the posi-
|     |     |     |     |     |     |     | tions  | of  | the  particle’s  | agents  | to  | those  of  the  | real  | individu- |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | ---------------- | ------- | --- | --------------- | ----- | --------- |
privacy questions. Therefore we do not provide the PF will all
als in the observed data. Finally, a resampling criteria based
the information that is available in the GCT data and only pro-
|     |     |     |     |     |     |     | on  | particle  | weight  | is  used  | to  | remove  the  | worst  | perform- |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ------- | --------- | --- | ------------ | ------ | -------- |
vide the place of entry (entrance gate) and the time that an indi-
vidual entered (activation time). The PF is not provided with the  ing  particles—those  that  are  least  likely  to  have  generated
speed at which they will cross the environment (desired speed)   the  observations—from  subsequent  iterations,  whereas  better
|         |                            |        |                     |            |                |           | performing  |            | particles  | are        | duplicated.    | These   | resampled  | parti-      |
| ------- | -------------------------- | ------ | ------------------- | ---------- | -------------- | --------- | ----------- | ---------- | ---------- | ---------- | -------------- | ------- | ---------- | ----------- |
| nor     | their  final  destination  | (exit  | gate).              | So,  when  | a  pedestrian  |           |             |            |            |            |                |         |            |             |
|         |                            |        |                     |            |                |           | cles        | represent  | the        | posterior  | distribution.  | Figure  | 2          | shows  an   |
| enters  | the  environment,          | an     | agent  is  created  | with       | an             | explicit  |             |            |            |            |                |         |            |             |
illustration of the PF process.
entrance gate and activation time, but the desired speed will
| be  randomly  | selected  | from  | a  truncated  | Gaussian  |     | distribu- |       |           |     |                       |     |               |       |             |
| ------------- | --------- | ----- | ------------- | --------- | --- | --------- | ----- | --------- | --- | --------------------- | --- | ------------- | ----- | ----------- |
|               |           |       |               |           |     |           | Each  | particle  | is  | a  full  realisation  |     | of  a  model  | with  | n  agents   |
tion with mean of 1.6 m/s, a standard deviation of 0.6 m/s, and
each, and the particle j state at time t is defined as
a minimum value of 0.05 m/s, and the exit gate, g, will be
randomly selected with the following probabilities:
|     |     |     |     |     |     |     |                                 S |     |     | j ={ | si:i∈{1,…,n}},                                (5) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --------------------------------- | --- | --- | ---- | ------------------------------------------------- | --- | --- | --- |
|     |     |     |     |     |     |     |                                   |     |     | t    | t                                                 |     |     |     |
 0 if gandg areonthesamesideof theconcourse, where s i is the agent i state at time t. In this case, each par-
|     |    | in  |     |     |     |  (4) |     | t   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
P(g|g )= 1 , ticle  is  an  instance  of  StationSim,  and  the  agent’s  state
|     | in ifgandg | areondifferentsidesof |     |     | theconcourse, |     |                           |     |     |     |     |     |     |     |
| --- | ---------- | --------------------- | --- | --- | ------------- | --- | ------------------------- | --- | --- | --- | --- | --- | --- | --- |
|     |  G−G      | in                    |     |     |               |     |                           |     |     |     |     |     |     |     |
|     |  in       |                       |     |     |               |     | is defined by Equation 3. |     |     |     |     |     |     |     |
Figure 2. Illustration of a particle filter method. Each square represents a particle (full model realisation) and the size of the square
represents the particle’s weight after comparison to the real data.
Page 6 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Several resampling criteria can be used29 to replace the worst  better performing particles. In other words, the positions of the
performing particles with high-weight particles. Here, a variant   agents  in  a  particle  are  replaced,  but  their  other  parameters
called Sequential Importance Resampling (SIR) is used because   are not. This is a hybrid approach and aims to consider the two
it ranks higher in resampling quality and computational sim- sources of uncertainty that are characteristic of an agent-based
plicity compared to other approaches30,31. The SIR PF approxi- model: the random characteristics of the heterogeneous agents
mate the filtering problem by an ensemble of weighted particles.   and  the  random  choices  that  the  agents  make  during  the
Formally, a SIR PF at time t is simulation. Formally, in the adapted SIR PF experiments, the
state of agent i at time t is
|                              | {(S | j,wj):j∈{1,…,N}},                          (6) |     |     |     |     |     |                                                    |     |
| ---------------------------- | --- | ---------------------------------------------- | --- | --- | --- | --- | --- | -------------------------------------------------- | --- |
|                            P | =   |                                                |     |     |     |     |     |                                                    |     |
|                              | t   | t t                                            |     |     |     |     |     | �i}.                                           (7) |     |
                                           si={r
t t
where  j is the corresponding weight – determined through
w t
| the  “variance  | of  the  | weights”,  | i.e.  | weight  | is  inversely   |     |     |     |     |
| --------------- | -------- | ---------- | ----- | ------- | --------------- | --- | --- | --- | --- |
Error metric
| proportional  | to  squared  | distance  | between  | the  prediction  |     | and   |     |     |     |
| ------------- | ------------ | --------- | -------- | ---------------- | --- | ----- | --- | --- | --- |
We use mean distance (MD) to quantify the prediction accu-
| the  observation32  | –  associated  |     | with  particle  | j  at  | time  | t  and  |     |     |     |
| ------------------- | -------------- | --- | --------------- | ------ | ----- | ------- | --- | --- | --- |
racy, defined as the average distance between agent positions
∑N j=1.
w predicted by the model and the positions of the pedestrian in
j=1 t
the data:
| There  are  | two  particularly  | well-known  |     | difficulties  | that  | PFs  |     |     |     |
| ----------- | ------------------ | ----------- | --- | ------------- | ----- | ---- | --- | --- | --- |
must  overcome.  Particle  collapse  occurs  when  one  or  a  few   1 n
|     |     |     |     |     |     |                   MD= | ∑ (x | −x )2+(y | −y )2,                   (8) |
| --- | --- | --- | --- | --- | --- | --------------------- | ---- | -------- | ---------------------------- |
|     |     |     |     |     |     |                       | n    | Pi Ai    | Pi Ai                        |
particles  have  weights  that  are  much  higher  than  the  others,  i=1
so that the set of ‘useful’ particles is effectively much smaller
than  the  total  number  of  particles  in  the  ensemble.  With  where  n  =  274  is  the  number  of  agents/pedestrians,  x   and
Pi
respect to particles that represent agent-based models, collapse  y  are the horizontal and vertical position of pedestrian i in
Pi
may occur when the agents in most particles are not able to   the data, and x  and y  are the horizontal and vertical posi-
Ai Ai
describe the observed behaviour in the underlying system, but  tion of the agent i in the simulation. The mean distance between
a few particles have a large number of “good” agents (i.e. those   the  predict  and  observed  position  is  also  used  to  determine
that  representing  some  of  the  observed  pedestrians  well).  In  the  particle  weights  present  in  Equation  6.  The  precision  is
this  case,  the  few  well-performing  particles  will  have  much   measured by the standard deviation (SD) defined as:
| higher  weights  | than  the  | others.  | The  second  | difficulty,  |     | which  |     |     |     |
| ---------------- | ---------- | -------- | ------------ | ------------ | --- | ------ | --- | --- | --- |
n
often occurs after collapse, is particle degeneracy. A filter will   1 ( )2
|     |     |     |     |     |     |          SD= | ∑ (x | −x )2+(y | − y )2 −MD .        (9) |
| --- | --- | --- | --- | --- | --- | ------------ | ---- | -------- | ----------------------- |
degenerate if a few particles with high weights are resampled so  n Pi Ai Pi Ai
i=1
| often  that  | the  population  | of  particles  | becomes  |     | near-identical.   |     |     |     |     |
| ------------ | ---------------- | -------------- | -------- | --- | ----------------- | --- | --- | --- | --- |
Many studies have found that the number of particles required  The results are presented in two different time references. The
to  prevent  particle  degeneracy  grows  exponentially  with  the  observation  time  reference  gives  the  mean  distance  result  in
every frame. In each frame there are pedestrians at the begin-
dimensionality of the model14,26,27. This is particularly relevant
for agent-based modelling, because as each agent typically has  ning, in the middle or at the end of the trajectory, so this time
many  distinct  parameters,  agent-based  models  usually  have  reference gives an overview of the model prediction capacity.
extremely high dimensionality. Although SIR helps to increase  To  identify  at  which  points  in  the  trajectory  of  each  pedes-
the  spread  of  particle  weights,  it  is  often  insufficient  on  its   trian the model prediction is better or worse, the result is also
shown in the pedestrians’ time reference, where zero time is
| own26.  Here  | a  process  | of  random  | noise  | injection  | known  | as   |     |     |     |
| ------------- | ----------- | ----------- | ------ | ---------- | ------ | ---- | --- | --- | --- |
‘jittering’33 is used to try prevent the collapse: at the beginning  the time each pedestrian enters the scene.
of each DA window a small amount of Gaussian noise is added
| to the (x, y) positions of the agents. |     |     |     |     |     | Experiment details |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | --- | ------------------ | --- | --- | --- |
In total, four experiments were carried out; see Table 1. First,
Adapted SIR PF. Unlike models in the natural sciences (where
|     |     |     |     |     |     | to  evaluate  | the  performance  | of  the  | model  two  experiments   |
| --- | --- | --- | --- | --- | --- | ------------- | ----------------- | -------- | ------------------------- |
DA  methods  are  normally  applied)  which  are  usually  based  were conducted without DA. In Experiment 1, all parameters
on equations, ABMs are based on decision rules, and it is com- were  obtained  from  the  data  (unrealistic  scenario  as  these
mon for agents’ behaviour to be related to categorical param- parameters cannot be known in reality at real-time), then the
eters. As  discussed  in  the  Introduction,  the  later  results  will   same experiment was performed under a realistic scenario (only
show that the vanilla PF implementation can actually increase
the time and entry gate for each agent are known). Then, two
the  error  in  simulated  agent  positions  after  DA.  This  prob- experiments  were  conducted  with  DA  and  under  a  realistic
| lem stems from the presence of categorical parameters in the   |              |       |             |            |       | scenario. |     |     |     |
| -------------------------------------------------------------- | ------------ | ----- | ----------- | ---------- | ----- | --------- | --- | --- | --- |
| model  state                                                   | vector;  we  | will  | show  that  | particles  | with  | the       |     |     |     |
‘correct’ agent destinations can be sampled out of the population   In all experiments 274 agents with radius of 0.5 m were simu-
early in the process, leaving no reliable particles in later stages
lated; 1 simulation step is equivalent to 1 frame from the CCTV
of  the  simulation. The  adapted  PF  involves  a  change  to  the  camera (25 frames = 1 s). The information booth in the cen-
resampling step that allows the worst performing particles to   tre  of  the  environment  was  modelled  by  a  static  disc  with
keep  their  inferred  parameters  (exit  gate,  and  speed),  4  m  radius,  and  the  collision  time  between  an  agent  and
�
while  replacing  the  position  r  of  each  agent  with  those  of   the  information  boot  was  determined  using  Equation  1.  In
Page 7 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Table 1. Experiments conducted using the StationSim model. Illustrates whether all parameters
are given to the model (unrealistic scenario) or just activation time and entry gate (realistic scenario).
Also shows which simulations include data assimilation and specifies the adopted method.
Experiment ID Description Data assimilation
Experiment 1 Unrealistic scenario (all parameters known, only the agents’ None
(x, y) positions are uncertain)
Experiment 2 Realistic scenario (destination and desired speed unknown) None
Experiment 3 Realistic scenario (destination and desired speed unknown) SIR PF
Experiment 4 Realistic scenario (destination and desired speed unknown) Adapted PF
experiments 1 and 2, 5000 model samples were used. In that cannot be explained only by interactions with individu-
experiments 3 and 4, 5000 particles were used, and DA—i.e. als or with the environment. In this case the agent is not
particle reweighting and resampling—was conducted every 100 able to adequately describe the pedestrian’s behaviour.
simulation steps (4 s).
Figure 3(b) shows the mean distance as a function of pedestrian
Results and analysis time, i.e. time 0 represents the point that the agent enters the
Experiment 1: model evaluation system regardless of the frame that they actually enter in. For
We first implement StationSim without DA in an unrealis- all agents the difference between their position and the posi-
tic scenario to purely evaluate the performance of the model tion of their respective pedestrian is almost zero in the first few
when all parameters (activation time, speed, entrance gate seconds of trajectory, but after 10 seconds the mean distance
and exit gate) are known. Figure 3 illustrates the average results is 6 ± 4 m. Such a difference in this small time interval is
over N = 5000 independent models. related to the complex trajectory that some pedestrians per-
form and that can not be predicted by the model. The mean
Figure 3(a) shows mean distance as a function of sensor time. distance increases with time until it reaches a value around
The average value (MD and SD) for the distance between agents 10 ± 7 m after 31 s, which is mainly related to the width of the
and pedestrians over all selected frames is 7 ± 6 m, i.e. about gates that have a mean value of 13 ± 4 m — i.e. although the
14 times greater than a side-step that the agents take to avoid a agents do not leave the station in the same position as their
collision. Therefore, the mean distance in this experiment can- respective pedestrians, they leave through the same gate. This
not be explained solely by the random choices that agents difference at the end of the trajectory can be related to the
make when crossing the station. Some pedestrians exhibit random choices that each agent makes during the simulation.
more complex trajectories than can be predicted by the model.
On the other hand, as the standard deviation is almost equal to Experiment 2: baseline scenario
the mean difference, it is possible to infer that some pedestri- As with the first experiment, Experiment 2 is also without
ans do have trajectories that are similar to those simulated in DA, but now the speed and exit gate parameters are not pro-
the model. vided to the model. Therefore, each time a model spawns
an agent the values for these parameters are drawn from ran-
To illustrate these cases, Figure 4 shows the trajectories of dom distributions that were parameterised through analysis
three pedestrians and their respective agents. The first scenario of the trajectory data. This is a baseline scenario to compare
is illustrated by the pair of red lines. In this case, the pedestrian with future scenarios when DA is applied. Figure 5 shows
(solid line) performs an almost linear trajectory, as well as the the mean distance between agents and pedestrians for this
movement of the agent (dashed line) predicted by the model. experiment over N = 5000 independent models.
The second scenario is illustrated by the pair of orange lines.
In this case, the pedestrian performs a more complex trajec- As with Experiment 1, Figures 5(a) and 5(b) show the mean
tory, but the change of movement direction is mainly related distance as a function of sensor time and agent time respec-
to interactions with other pedestrians or with elements of tively. With respect to Figure 5(a), the average value for the
the environment. Because agents in the StationSim model distance between agents and pedestrians over all selected
can vary the direction of movement based on such interac- frames is 13 ± 8 m. In Experiment 1 it was 7 ± 6 m. As
tions, even if a pedestrian executes a non-linear trajectory, expected, by randomly selecting the speed and exit gate param-
it is possible for the agent to simulate this behaviour if the eters, the mean uncertainty in the prediction of pedestrian
agent’s random decisions reflect real pedestrian behaviour. positions increases. The entrance gate and activation time
These two scenarios represent more than 70% of the observed were extracted from the data so the error at the beginning
trajectories17. The third scenario (blue lines) represents the case of the path of all pedestrians is small, but as the destination
where the pedestrian performs an even more complex trajectory gate and speed were not known the trajectories diverge as the
Page 8 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Figure 3. Experiment 1: (a) Mean distance between agents and pedestrians (red solid line) as a function of sensor time. The light red
region shows one standard deviation from the mean. (b) Mean distance between agents and pedestrians (blue solid line) as a function of
pedestrian time. The light blue region shows one standard deviation from the mean.
entrance gate are known, but the speed and exit gate param-
eters are not provided to the particles. For this experiment 5000
particles are created with the same entrance gate and activa-
tion time as their respective pedestrian, while speed and exit
gate parameters are randomly drawn. Figure 6 illustrates the
result for this experiment.
Figures 6(a) and (b) show the mean distance as a function of
sensor time and agent time respectively. The average value for
the distance between agents and pedestrians over all frames
shown in Figure 6(a) is 17 ± 11 m. This value is greater than
the observed in Experiment 2, where the average value was
13 ± 8 m. Unexpectedly, in this experiment, DA using a PF
decreased the accuracy and precision of the result! Figure 6(b)
shows that during the first 10 s, the mean distance increases
at a similar rate to that of Experiment 2. However, after 10 s
the mean difference further increases until it reaches a value
around 24 ± 11 m. Although this result was not expected,
it brings an important contribution to the understanding of
the behavior of the PF when applied in ABMs.
Figure 4. Experiment 1: Trajectories of three pedestrians (solid
lines) and their respective agents (dashed lines). The circles In situations where there are few collisions, each agent in
mark the beginning of each pedestrian trajectory. Three cases of the StationSim model walks almost in a straight line towards
pedestrian movement are evident: (i) the red line illustrates a linear their exit gate. However, as illustrated in Experiment 1, the
trajectory; (ii) the orange line illustrates a near linear trajectory with real movement of pedestrians can be more complex. To under-
some obstacle avoidance; (iii) the blue line illustrate complex, non-
stand a complex trajectory in terms of the movement allowed
linear trajectory.
by the model, we can think of the pedestrian trajectory as
the combination of several small almost linear trajectories.
It would appear that the pedestrian walks almost in a straight
simulation runs. After 29 s, the mean distance reaches a value line towards a gate, but after a short time they start walk-
around 17 ± 9 m, which is greater than the average width of ing towards a different gate. The more complex the trajectory,
the gates, indicating that the model is not able to correctly the more changes in the destination the pedestrian makes. In
predict the exit gate for all agents. this way, the exit gate that generates the better trajectory at
the beginning of the pedestrian’s movement is not the same
Experiment 3: SIR PF exit gate at the end of the trajectory. The PF selected parti-
Experiment 3 tests the use of the SIR PF as a means of reduc- cles that better described the movement of pedestrians at the
ing the difference between the real pedestrian traces and those beginning of their trajectory. Then as the system evolves
simulated in StationSim. In this experiment activation time and and it becomes clear that the gate chosen initially is not the
Page 9 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Figure 5. Experiment 2: (a) Mean distance between agents and pedestrians (red solid line) as a function of sensor time. (b) Mean distance
between agents and pedestrians (blue solid line) as a function of pedestrian time. Shaded regions show one standard deviation from the
mean.
Figure 6. Experiment 3: (a) Mean distance between agents and pedestrians (red solid line) as a function of sensor time. (b) Mean distance
between agents and pedestrians (blue solid line) as a function of pedestrian time. Shaded regions show one standard deviation from the
mean.
one that the pedestrian is in fact heading to, all particles that position will be removed from subsequent iterations and replaced
might have included the ‘correct’ exit gate will have already by the dynamic (x, y) position from better performing particles.
been sampled out in the first moments of the experiment.
Hence the movement of the agents begins to diverge quickly As with experiments 2 and 3, in Experiment 4 activation time
in relation to pedestrians’ movement. This phenomenon is and entrance gate are known, but the speed and exit gate
related to particle degeneracy and is the main reason for the parameters are drawn from random distributions that were
high error observed in Figure 6. parameterised through analysis of the trajectory data. Figure 7
shows the mean distance as a function of sensor time. The
Experiment 4: adapted PF average value for the distance between agents and pedestri-
The result from Experiment 3 was unexpected and highlights a ans over all frames is 13 ± 9 m. This result shows a great
critical issue that arises when a PF is applied to an agent-based reduction in uncertainty in relation to Experiment 3: the accu-
model and confronted with data from real human behaviour. racy obtained was 23.5% (4 metres) better than that observed
Before concluding, we apply an adapted PF method to further in Experiment 3, and the precision obtained was 18.2%
investigate the problem highlighted in Experiment 3; namely (2 metres) better than that observed in Experiment 3. An overall
that the particles with the ‘correct’ destinations can be resa- improvement around 21%.
mpled out of the population early in the process as the pedes-
trians do not follow straight paths. Recall that in the adapted Although this result is exciting when compared to the result
PF, instead of completely removing the worst performing of Experiment 3, it is comparable to the baseline scenario
particles, agents in those particles will keep their inferred (Experiment 2). To further improve the efficiency of the PF
parameters (exit gate and speed), while the dynamic (x, y) when applied to an ABM, some additional adaptations are
Page 10 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Figure 7. Experiment 4: (a) Mean distance between agents and pedestrians (red solid line) as a function of sensor time. The light red
region shows one standard deviation from the mean. (b) Mean distance between agents and pedestrians (blue solid line) as a function of
pedestrian time. The light blue region shows one standard deviation from the mean.
necessary. This result is, however, enlightening when it comes prevent collapse and it scales exponentially with the dimensions
to identifying the bottleneck of the combination of PF, of the state space27. The agent-based model here, like many
ABM, and real pedestrian data: the estimation of categori- agent-based models, has high dimensionality: 274 agents each
cal parameters. Future work should consider the possibility of with two unknown parameters (exit gate and speed) and a
�
changing categorical parameters with a certain probability. dynamic (r = x, y) position that becomes uncertain when agents
collide. Although we added Gaussian noise at the beginning
Discussion and conclusions of each DA widow to all the agents’ positions within a parti-
This paper extends the state-of-the-art by demonstrating how cle to provide some resilience to the unexpected non-linear
a PF can be used to incorporate real data in an agent-based pedestrian movement and prevent filter collapse and state
simulation of pedestrians as they traverse the concourse of degeneracy, some particle collapse was observed. More spe-
Grand Central Terminal in New York City (US). Although cifically, the results point to the need for methods that add a
this is not the first work to use the combination of a PF and fluctuation to the categorical parameters, as well as the use of
an ABM, it makes a valuable innovation through the use of methods that support the high dimensionality of ABMs.
real data. Up to now all attempts to unite DA and agent-based
modelling have used hypothetical, ‘pseudo truth’ data11–17. This More advanced methods do exist that try to circumvent this
is important because we find that the complexity in the move- issue, one of which is local particle filtering (LPF). LPF takes
ments of real pedestrians seriously impact on the ability of the approach of splitting the state space into sub-states34. In this
the filter to optimise the model. This would not have been case the weighting and resampling steps are performed
uncovered using toy data and is particularly important for locally within a region and the full state of the system is
agent-based models, as behavioural simplifications mean defined by the tensor product of all sub-states. In the case of
that virtual agents may not reflect the actions of real indi- ABMs for pedestrian movement it is difficult see how to use
viduals. When using the traditional SIR PF, the filter selected LPFs without changing the overarching output from predic-
particles that better described the movement of pedestrians at tions of individual pedestrian movements to a wider output
the beginning of their trajectory, but when pedestrians changed of predicting crowd movement and aggregated characteristics
their direction of movement there were no longer any particles which may be better approximated by aggregate models rather
capable of describing this new direction. By understanding than ABMs in the first place. Another potentially useful method
the behaviour of the PF when applied to an agent-based is the Particle Flow Filter (PFF). In the PFF, particles itera-
model, we were able to apply a method capable of reducing tively transition from the prior to the posterior state (without
uncertainty by about 21% in relation to the uncertainty observed the resample process), consequently avoiding the degeneracy
with the SIR PF. Despite being an expressive result, more problem. In addition to being promising for high-dimensional
precise methods still need to be developed as this improvement systems, the PFF developed by Pulido et al.35,36 is particularly
is marginal when compared to the baseline experiment. promising, since it is compatible with nonlinear observations.
Future work will experiment with this filter.
In the Methods section we explain that particle degeneration
and collapse can occur when the spread of the population of One hyper-parameter that can be further experimented with
particles becomes very narrow—i.e. all particles in the popu- is the length of the DA window. This represents the time that
lation become very similar. It is well documented that the passes between the PF receiving observations and resampling
particle ensemble size needs to maintain a constant error to its particles. Here the DA window was 4 seconds (represented
Page 11 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
by 100 model iterations). In theory, shorter windows will systems, the underlying complexity and uncertainty inherent
allow less time for the particles to diverge from the real in crowds means that model outputs will quickly diverge
system, so should lead to lower uncertainty in the filtering, but, from reality, so static models will not be able to simulate the
as shown in Experiment 3, as soon as the particles exhibit low dynamics of a system in real time. We show that the standard
variability in categorical parameters, the result will quickly SIR PF struggles to control for the complex behaviours of
diverge from reality. Therefore, using a shorter DA window real pedestrians, but some relatively small adaptions to the
should further highlight the difficulty of the filter handling basic method might make it more amenable. The results have
ABMs’ categorical parameters. Besides that, it may not be important implications for those interested in creating real-
possible to implement shorter DA windows in the real world time simulations to support the day-to-day management of
where there may be technical constraints on the rate that obser- places that are characterised by high volumes of pedestrians.
vations can be physically collected and delivered to the PF.
Although larger ensemble sizes should be able to mitigate some Data availability
of the increased uncertainty that would be introduced with Source data
larger assimilation windows, if the window were too large then The pedestrian raw data24 and the further processed data17,22
pedestrians might be able to enter and leave the system with- that support the findings of this study are publicly available.
out being observed at all. In these circumstances it would
be extremely difficult to implement a real-time simulation Software availability
of the system. Source code available from: https://github.com/patricia-ternes/
dust/tree/v0.2
In terms of potential future applications, one of the most
Archived source code at time of publication: https://doi.org/
interesting avenues to explore could be the use of pedestrian
10.5281/zenodo.555609337
ABM coupled with a DA algorithm to predict crowd behav-
iour in emergency situations. If the model and DA algorithm are License: MIT License
working well, then we should be able to make reliable
short-term predictions under ‘normal’ conditions. This would The source code to run the StationSim model and the PF
allow the identification of emerging issues before they become experiments can be found in the main ‘Data Assimilation for
problematic, such as over-crowding in certain parts of the Agent-Based Modelling’ (DUST) project GitHub repository22.
environment. These emerging problems could, of course, be man- Specifically, codes, scripts and instructions to run the experiments
aged directly, but there is also an opportunity to allow a model are available in: https://github.com/Urban-Analytics/dust/tree/
to try to resolve them automatically. However, a model that main/Projects/ABM_DA/ experiments/gcs_experiments.
has been designed for ‘normal’ conditions may break down
when an emergency causes individuals to behave differently,
so there may need to be an alternate simulation that is deployed Acknowledgements
to deal with emergency situations specifically. The authors are grateful to the members of the Urban Analytics
groups at the University of Leeds and the Alan Turing Institute
In summary, this paper has experimented with the coupling of a for fruitful discussions. This work was undertaken on ARC4,
DA algorithm (the PF) and an agent-based model of a pedes- part of the High Performance Computing facilities at the
trian system. This is important because, as with many social University of Leeds, UK.
References
1. Epstein J, Axtell R: Growing artificial societies: social science from the disease dynamics in the complex landscape of global health. Science. 2015;
Bottom Up. Brookings Institution Press, 1996. 347(6227): aaa4339.
Reference Source PubMed Abstract | Publisher Full Text | Free Full Text
2. Ghahramani Z: Probabilistic machine learning and artificial intelligence. 6. van der Vaart E, Beaumont MA, Johnston ASA, et al.: Calibration and
Nature. 2015; 521(7553): 452–459. evaluation of individual-based models using approximate bayesian
PubMed Abstract | Publisher Full Text computation. Ecol Modell. 2015; 312: 182–190.
3. Thiele JC, Kurth W, Grimm V: Facilitating parameter estimation and Publisher Full Text
sensitivity analysis of agent-based models: A cookbook using netlogo 7. Kalnay E: Atmospheric modeling, data assimilation and predictability.
and r. J Artif Soc Soc Simul. 2014; 17(3): 11. Cambridge University Press, 2003.
Publisher Full Text Reference Source
4. Zeng W, Chen P, Yu G, et al.: Specification and calibration of a microscopic 8. Reichle RH: Data assimilation methods in the earth sciences. Adv Water
model for pedestrian dynamic simulation at signalized intersections: A Resour. 2008; 31(11): 1411–1418.
hybrid approach. Transp Res Part C Emerg Technol. 2017; 80: 37–70. Publisher Full Text
Publisher Full Text 9. Talagrand O: The use of adjoint equations in numerical modelling of the
5. Heesterbeek H, Anderson RM, Andreasen V, et al.: Modeling infectious atmospheric circulation. In A. Griewank and G. F. Corliss, editors, Automatic
Page 12 of 18

Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Differentiation of Algorithms: Theory, Implementation, and Application. SIAM, 23. Haile JM: Molecular Dynamics Simulation: Elementary Methods.
Philadelphia, PA, 1991; 169–180. Monographs in Physical Chemistry Series. Wiley, 1992.
Reference Source Reference Source
10. Ward JA, Evans AJ, Malleson NS: Dynamic calibration of agent-based models 24. Zhou B, Wang X, Tang X: Understanding collective crowd behaviors:
using data assimilation. R Soc Open Sci. 2016; 3(4): 150703. Learning a mixture model of dynamic pedestrian-agents. In 2012 IEEE
PubMed Abstract | Publisher Full Text | Free Full Text Conference on Computer Vision and Pattern Recognition. 2012; 2871–2878.
11. Wang M, Hu X: Data assimilation in agent based simulation of smart Publisher Full Text
environments using particle filters. Simul Model Pract Theory. 2015; 56: 36–54. 25. Tomasi C, Kanade T: Detection and tracking of point. Technical report,
Publisher Full Text features. Technical Report CMU-CS-91-132, Carnegie, Mellon University, 1991.
12. Lloyd DJB, Santitissadeekorn N, Short MB: Exploring data assimilation and Reference Source
forecasting issues for an urban crime model. Eur J Appl Math. 2016; 27(3): 26. Carrassi A, Bocquet M, Bertino L, et al.: Data assimilation in the geosciences:
451–478. An overview of methods, issues, and perspectives. WIREs Climate Change.
Publisher Full Text 2018; 9(5): e535.
13. Tabataba FS, Lewis B, Hosseinipour M, et al.: Epidemic forecasting framework Publisher Full Text
combining agent-based models and smart beam particle filtering. In 2017 27. Snyder C, Bengtsson T, Bickel P, et al.: Obstacles to high-dimensional particle
IEEE International Conference on Data Mining (ICDM). IEEE, 2017; 1099–1104. filtering. Mon Weather Rev. 2008; 136(12): 4629–4640.
Publisher Full Text Publisher Full Text
14. Malleson N, Minors K, Kieu LM, et al.: Heppenstall. Simulating crowds in real 28. Long Y, Hu X: Spatial partition-based particle filtering for data assimilation
time with agent-based modelling and a particle filter. J Artif Soc Soc Simul. in wildfire spread simulation. ACM Transactions on Spatial Algorithms and
2020; 23(3): 3. Systems. 2017; 3(2): 1–33.
Publisher Full Text Publisher Full Text
15. Kieu LM, Malleson N, Heppenstall A: Dealing with uncertainty in agent-based 29. Del Moral P, Doucet A, Jasra A: On adaptive resampling strategies for
models for short-term predictions. R Soc Open Sci. 2020; 7(1): sequential Monte Carlo methods. Bernoulli. 2012; 18(1): 252–278.
191074. Publisher Full Text
PubMed Abstract | Publisher Full Text | Free Full Text
30. Doucet A, Godsill S, Andrieu C: On sequential monte carlo sampling methods
16. Clay R, Kieu LM, Ward JA, et al.: Towards real-time crowd simulation under for bayesian filtering. Stat Comput. 2000; 10(3): 197–208.
uncertainty using an agent-based model and an unscented kalman filter. Publisher Full Text
In Y. Demazeau, T. Holvoet, J. M. Corchado, and S. Costantini, editors, Advances
in Practical Applications of Agents, Multi-Agent Systems, and Trustworthiness. The 31. Hol JD, Schon TB, Gustafsson F: On resampling algorithms for particle filters.
PAAMS Collection. Cham, Springer International Publishing, 2020; 12092: 68–79. In 2006 IEEE Nonlinear Statistical Signal Processing Workshop. 2006; 79–82.
Publisher Full Text Publisher Full Text
17. Clay R, Ward JA, Ternes P, et al.: Real-time agent-based crowd simulation with 32. Trémolet Y: Accounting for an imperfect model in 4D-Var. QJR Meteorol Soc.
the reversible jump unscented kalman filter. Simul Model Pract Theory. 2021; 2006; 132: 2483–2504.
113: 102386. Publisher Full Text
Publisher Full Text 33. Flury T, Shephard N: Learning and filtering via simulation: smoothly jittered
18. van Leeuwen PJ: Particle filtering in geophysical systems. Mon Weather Rev. particle filters. Technical report, University of Oxford, 2009.
2009; 137(12): 4089–4114. Reference Source
Publisher Full Text 34. Rebeschini P, van Handel R: Can local particle filters beat the curse of
19. Cocucci TJ, Pulido M, Aparicio JP, et al.: Inference in epidemiological agent- dimensionality? Ann Appl Probab. 2015; 25(5): 2809–2866.
based models using ensemble-based data assimilation. PLoS One. 2022; Publisher Full Text
17(3): e0264892. 35. Pulido M, van Leeuwen PJ: Sequential Monte Carlo with kernel embedded
PubMed Abstract | Publisher Full Text | Free Full Text mappings: The mapping particle filter. Journal of Computational Physics. 2019;
20. Gordon NJ, Salmond DJ, Smith AFM: Novel Approach to Nonlinear/Non- 396: 400–415.
Gaussian Bayesian State Estimation. I Radar and Signal Processing. 1993; Publisher Full Text
140(2): 107–113. 36. Pulido M, vanLeeuwen PJ, Posselt DJ: Kernel embedded nonlinear
Publisher Full Text observational mappings in the variational mapping particle filter. In
21. Hu X: Dynamic data driven simulation. SCS M&S Magazine. 2011; 1: 16–22. International Conference on Computational Science. Springer, Cham. 2019;
Reference Source 141–155.
22. Malleson N: Urban-analytics/dust: Data assimilation for agent-based Publisher Full Text
models - a research project at the university of leeds, funded by the 37. Malleson N, Suchak K, RobertClay, et al.: patricia-ternes/dust: First release
european research council. Accessed: 2021-02-01. (v0.2). Zenodo. 2021.
Reference Source http://www.doi.org/10.5281/zenodo.5556093
Page 13 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Open Peer Review
Current Peer Review Status:
Version 2
Reviewer Report 01 August 2022
https://doi.org/10.21956/openreseurope.16172.r29734
© 2022 Pulido M. This is an open access peer review report distributed under the terms of the Creative Commons
Attribution License, which permits unrestricted use, distribution, and reproduction in any medium, provided the
original work is properly cited.
Manuel Pulido
Department of Physics, Universidad Nacional del Nordeste, Corrientes, Argentina
My main concerns have been addressed in this new version of the manuscript, so that to me it
could be accepted for indexing.
Competing Interests: No competing interests were disclosed.
I confirm that I have read this submission and believe that I have an appropriate level of
expertise to confirm that it is of an acceptable scientific standard.
Version 1
Reviewer Report 17 February 2022
https://doi.org/10.21956/openreseurope.15249.r28468
© 2022 Pulido M. This is an open access peer review report distributed under the terms of the Creative Commons
Attribution License, which permits unrestricted use, distribution, and reproduction in any medium, provided the
original work is properly cited.
Manuel Pulido
Department of Physics, Universidad Nacional del Nordeste, Corrientes, Argentina
This manuscript develops a data assimilation system that is composed of a classical particle filter
and an agent-based model. The agent-based model describes pedestrians walking around the
concourse of a terminal. The technique is validated using real data from a terminal in New York
City. ABMs are very descriptive models at the expense of having multiple free parameters that
require to be properly set for realistic simulations. Therefore there is a current need for the
Page 14 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
development of callibration techniques that may constrain parameters and the state of the system
close to the observations. The present manuscript is a pertinent effort along this line. One
challenge that the authors had to deal with in their work is the presence of categorical variables
(destination gate of the pedestrians) that are difficult to be statistically represented in data
assimilation. They propose a relaxation of the resampling step. The manuscript is well written and
the proposed technique and evaluation experiments are relevant so I recommend the indexing of
the article with some comments that the authors may consider for the revised versions.
The authors have previous work on the use of the ensemble Kalman filter for data assimilation in
ABMs. The motivation on why they chose a particle filter in this work instead of other Gaussian
techniques (e.g. ensemble Kalman filter) requires some further discussion. In the article, they
mention nonlinearities as a motivation. Are the nonlinearities of the model statistically important?
How do the authors evaluate this point? My (probably wrong) intuition was that because the
system was highly unpredictable since pedestrian trajectories have multiple motivations (many
not influenced by the modeled variables), because of that data assimilation schemes that may
correct the predicted trajectories of the individuals and exit gate using observations could be
more suitable. At the same time, particle filters are promising because the only coupling between
observations and predictions is via the observational likelihood so that state evolution is enterely
based on the simulations. In this sense, particle filters look a promising venue for epidemiological
ABMs in which state corrections in the filter are difficult (Cocucci et al 2022).
Perhaps some credit in the introduction to the original works on particle filters (e.g. Gordon et al
1993 etc) should be given in the manuscript. The interest in the particle filter in geoscience
applications is much more recent (and I would say it is still an open field for those high-
dimensional applications).
What is the observation likelihood that the authors are using in the particle filter? Are observations
assumed to be without error? The weighting factor is the inverse of the mean distance. Is this
more suitable than a Gaussian/Mahalonobis distance?.
As far as I can see the impact of observations on the exit gate attribute is rather indirect: the
trajectory likelihood. I wonder if one could incorporate the "mean" direction information as a
proxy for the exit gate (this could be also an observable variable).
Standard parameters in particle filters are known to produce sample degeneracy. To avoid this
problem an artificial random evolution is added to the parameters so that they can explore the
parameter space (Liu and West 2001). I wonder if some kind of stochasticity may be added to the
exit gate (particularly at the initial times) to avoid the problem of the particle filter related to
particle degeneracy.
I was expecting some further analysis of the assimilation experiments (3 and 4). Does the
performance of the filter depend on the particle number? Could you show the number of effective
particles and compare its evolution between Exp 3 and 4.
About the conclusions, my impression is that particle flow filters (e.g. Pulido and vanLeewen 2019)
may be potentially more interesting to apply than local particle filters. Localization does not
appear to be suitable for this application, I think it would be very hard to determine which agent
states are independent and which are correlated. On the other hand, the goal of particle flow
Page 15 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
filters is to avoid particle impoverishment moving the particles toward the posterior density.
Further general comments/discussion:
It seems that there are no learnable parameters in the filter apart from exit gate and speed? Could
the authors foresee some further parameters that are correlated to observations to be
incorporated in the state space? Another related point for further discussion in the manuscript.
Will the system be able to predict any urgency situation that alters the standard pedestrian
trajectories? This could be one of the most important features to model and predict.
Is it essential real-time data assimilation in this application? Could the system be conditioned with
near-future observations to improve the performance of the filter/smoother?
References:
Cocucci et al 2022: Inference in epidemiological agent-based models using ensemble-based data
assimilation. arXiv:2111.00073 (in revision in Plos One).
Gordon, N.J., Salmond, D.J. and Smith, A.F., 1993, April. Novel approach to nonlinear/non-Gaussian
Bayesian state estimation. In IEE Proceedings F-radar and signal processing (Vol. 140, No. 2, pp.
107-113). IET.
Liu, J. and West, M., 2001. Combined parameter and state estimation in simulation-based filtering.
In Sequential Monte Carlo methods in practice (pp. 197-223). Springer, New York, NY.
Pulido, M. and van Leeuwen, P.J., 2019. Sequential Monte Carlo with kernel embedded mappings:
The mapping particle filter. Journal of Computational Physics, 396, pp.400-415.
References
1. Cocucci T. J, Pulido M, Apracio J:Ruiz, Simoy I, et al.: Inference in epidemiological agent-based
models using ensemble-based data assimilation (in revision). Plos One. 2022. Reference Source
2. Gordon N, Salmond D, Smith A: Novel approach to nonlinear/non-Gaussian Bayesian state
estimation. IEE Proceedings F Radar and Signal Processing. 1993; 140 (2). Publisher Full Text
3. Liu J, West M: Combined Parameter and State Estimation in Simulation-Based Filtering. 2001.
197-223 Publisher Full Text
4. Pulido M, van Leeuwen P: Sequential Monte Carlo with kernel embedded mappings: The
mapping particle filter. Journal of Computational Physics. 2019; 396: 400-415 Publisher Full Text
Is the work clearly and accurately presented and does it engage with the current literature?
Yes
Is the study design appropriate and is the work technically sound?
Yes
Are sufficient details of methods and analysis provided to allow replication by others?
Yes
Are all the source data and materials underlying the results available?
Page 16 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
Yes
If applicable, is the statistical analysis and its interpretation appropriate?
Partly
Are the conclusions drawn adequately supported by the results?
Yes
Competing Interests: No competing interests were disclosed.
Reviewer Expertise: data assimilation
I confirm that I have read this submission and believe that I have an appropriate level of
expertise to confirm that it is of an acceptable scientific standard, however I have
significant reservations, as outlined above.
Reviewer Report 31 January 2022
https://doi.org/10.21956/openreseurope.15249.r28262
© 2022 Bode N. This is an open access peer review report distributed under the terms of the Creative Commons
Attribution License, which permits unrestricted use, distribution, and reproduction in any medium, provided the
original work is properly cited.
Nikolai W. F. Bode
Department of Engineering Mathematics, University of Bristol, Bristol, UK
This contribution is concerned with testing data assimilation techniques for calibrating an agent-
based model on an openly available data set of pedestrian trajectories. Overall, this is an
interesting contribution that is presented well and I could not find any obvious technical issues.
My comments are mainly about the broader context and approach of this work.
The data selection was explained only with reference to computation times. It would be useful to
discuss limitations of this data selection in terms of how representative of the overall data set it is:
e.g. what would the advantages/disadvantages of choosing two separate 1-minute sections
instead of one 2-minute section have been?
Some aspects for model parameterisation are surprising, given that availability of trajectory data
is assumed. For example, the preferred speed could be informed by taking speed measurements
(a realistic proposition with current technology). Similarly, the exit gate estimation could be
informed by observed movement directions of agents. This more informed parameterisation may
reduce the number of particles needed in PF. As it stands, PF is asked to achieve a lot. If I
misunderstand why the approach outlined above is not what is intended here, then an
explanation for this would be useful.
In general, the approach outlined attempts more than just model calibration. However, model
calibration is a useful comparison and it would therefore be useful to discuss some of the work
Page 17 of 18

Open Research Europe
Open Research Europe 2022, 1:131 Last updated: 07 MAR 2023
that has attempted to calibrate models for pedestrian movements, as this is rather difficult and
may help to contextualise this work.
Predicting/matching the trajectories of individuals is very ambitious. As the authors show, there
are all sorts of behaviours that most models cannot predict or do not even consider.
Most approaches for DA will attempt to reduce the complexity of the problem (e.g. consider
weather predictions on a grid). I think the authors should discuss to what extent this could be
done for the data they consider. E.g. movement could be predicted on a coarser grid, only
pedestrian densities could be predicted, etc.
Such an approach may improve prediction success substantially, even if the same model is used.
I haven't had the time to look at the code and can therefore not comment on it.
Is the work clearly and accurately presented and does it engage with the current literature?
Partly
Is the study design appropriate and is the work technically sound?
Yes
Are sufficient details of methods and analysis provided to allow replication by others?
Yes
Are all the source data and materials underlying the results available?
Yes
If applicable, is the statistical analysis and its interpretation appropriate?
Yes
Are the conclusions drawn adequately supported by the results?
Yes
Competing Interests: No competing interests were disclosed.
Reviewer Expertise: Agent-based models, model calibration, pedestrian dynamics
I confirm that I have read this submission and believe that I have an appropriate level of
expertise to confirm that it is of an acceptable scientific standard.
Page 18 of 18