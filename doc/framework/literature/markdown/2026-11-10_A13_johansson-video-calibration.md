| November | 26, 2024 | 22:34 | WSPC/INSTRUCTION |     |     | FILE |     | acs3 |     |     |     |
| -------- | -------- | ----- | ---------------- | --- | --- | ---- | --- | ---- | --- | --- | --- |
AdvancesinComplexSystems
(cid:13)c
WorldScientificPublishingCompany
8002 tcO 52  ]hp-cos.scisyhp[  1v7854.0180:viXra
|     | Specification |     | of                | a Microscopic |                 | Pedestrian |                        | Model | by  | Evolutionary |     |
| --- | ------------- | --- | ----------------- | ------------- | --------------- | ---------- | ---------------------- | ----- | --- | ------------ | --- |
|     |               |     | Adjustment        |               | to              | Video      | Tracking               | Data  |     |              |     |
|     |               |     | AndersJohansson,1 |               | DirkHelbing,1,2 |            | andPradyumnK.Shukla1,3 |       |     |              |     |
1
|     |     | Institute | for                   | Transport | & Economics, | Dresden   |          | University | of Technology, |     |     |
| --- | --- | --------- | --------------------- | --------- | ------------ | --------- | -------- | ---------- | -------------- | --- | --- |
|     |     |           | Andreas-Schubert-Str. |           |              | 23, 01062 | Dresden, | Germany    |                |     |     |
2
|     |             |     | Collegium    | Budapest        |            | – Institute       | for Advanced    |         | Study,  |           |     |
| --- | ----------- | --- | ------------ | --------------- | ---------- | ----------------- | --------------- | ------- | ------- | --------- | --- |
|     |             |     |              | Szentha´roms´ag | u.         | 2, 1014 Budapest, |                 | Hungary |         |           |     |
|     | 3 Institute |     | of Numerical | Mathematics,    | Department |                   | of Mathematics, |         | Dresden | Universiy | of  |
|     |             |     |              | Technology.     | 01062      | Dresden,          | Germany         |         |         |           |     |
Basedonsuitablevideorecordingsofinteractivepedestrianmotionandimprovedtrack-
|     | ing       | software, | we apply       | an evolutionary |        | optimization | algorithm |            | to determine | optimal |      |
| --- | --------- | --------- | -------------- | --------------- | ------ | ------------ | --------- | ---------- | ------------ | ------- | ---- |
|     | parameter |           | specifications | for the         | social | force model. | The       | calibrated | model        | is then | used |
forlarge-scalepedestriansimulationsofevacuationscenarios,pilgrimage,andurbanen-
vironments.
Keywords:Evolutionaryoptimization;pedestrianinteraction;videotracking;socialforce
model;pedestriansimulation;evacuationscenarios
1. Introduction
In recent years, pedestrian research has become a very active field. Queueing-
theoretical approaches (see, e.g., Refs. [23,25]) and fluid-dynamic models [6,16,17]
have facilitated insights into the large-scale dynamics of pedestrian crowds, in par-
ticular into the phenomon of intermittent flows and stop-and-go traffic emerg-
ing at extreme densities [11]. However, most recent work is dedicated to micro-
scopic simulation models such as the social force model [8–10,14,38], cellular au-
tomata [20,21,30], particle hopping models [27], and others, e.g. multi-agent ap-
|     | proaches | [1,37]. |     |     |     |     |     |     |     |     |     |
| --- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
While some of these models are aiming at the simulation of real evacuation sce-
narios, others are focussing on an understanding of the self-organized dynamical
patternsthatarealisticmodelmustalsobeabletoreproduce.Buthowtocalibrate
thesemodels?Onecommonmethodistomodifymodelparametersandmodelcom-
ponentslongenoughuntilthesimulationsfitthefundamentalflow-densitydiagram
|     | such as | the one       | proposed | by Weidmann |     | [35]:     |          |     |                          |     |     |
| --- | ------- | ------------- | -------- | ----------- | --- | --------- | -------- | --- | ------------------------ | --- | --- |
|     |         |               |          | (cid:26)    |     | (cid:20)  | (cid:18) |     | (cid:19)(cid:21)(cid:27) |     |     |
|     |         |               |          |             |     |           |          | 1   | 1                        |     |     |
|     |         | V(ρ)=1.34ms−1 |          | 1−exp       |     | −1.913m−2 |          | −   |                          | .   | (1) |
ρ 5.4m2
1

| November | 26, 2024        | 22:34 WSPC/INSTRUCTION |        |           | FILE |     | acs3 |     |
| -------- | --------------- | ---------------------- | ------ | --------- | ---- | --- | ---- | --- |
|          | 2 A. Johansson, | D. Helbing             | and P. | K. Shukla |      |     |      |     |
This method can certainly be applied, but it does not necessarily lead to realis-
tic and reliable simulation results. First of all, the fundamental diagram depends
enormously on the body size distribution [31] and other characteristic features of
thecrowdSecond,mostmodelsfittingthefundamentaldiagrammustbeseparately
calibratedtomanydifferensituations,astheydonotreproducethevariousdynam-
ical phenomena in pedestrian crowds well. These phenomena include the formation
oflanesofuniformwalkingdirectionincrowdswithoppositelymovingpedestrians,
stripeformationintwointersectingpedestrianstreams,andoscillationsofthepass-
ingdirectionatbottlenecksundernormalconditionswithmoderatedensities[9,12].
Apartfromthelattertwophenomena,whichhavebeendiscoveredonlyrecently,
the social force model, despite its simplicity, has been shown to reproduce the dy-
namicsincrowdsqualitativelywell.However,notmuchefforthasbeenspentinthe
pasttocalibrateitfortheapplicationtodimensioningandevacuationproblems.We
will, therefore, introduce a method to calibrate microscopic pedestrian simulation
models using trajectory data reflecting pedestrian interactions, and apply it to the
|     | social force | model. |     |     |     |     |     |     |
| --- | ------------ | ------ | --- | --- | --- | --- | --- | --- |
Ourpaperisorganizedasfollows:Section2willshortlyintroducethesocialforce
model and some specifications of it. In Sec. 3, we will then introduce our method
to optimize parameters based on trajectory data. For this, we will shortly describe
the video tracking method applied to gain the trajectory data. Moreover, we will
discuss how the data can be used to determine the interaction forces themselves.
Afterwards, in Section 4 we will present some examples of large-scale pedestrian
and evacuation simulations. Finally, Sec. 5 will summarize and conclude our paper.
|     | 2. Specifications | of the | Social | Force | Model |     |     |     |
| --- | ----------------- | ------ | ------ | ----- | ----- | --- | --- | --- |
Thesocialforcemodelcanbeunderpinnedwithasocialsciencemodelofbehavioral
changesproposedbyLewin[22].Hehasintroducedtheideathatbehavioralchanges
were guided by so-called social fields or social forces. This idea has been put into
mathematical form by Helbing [4] and applied to opinion formation [7], pedestrian
motion [5], and vehicle traffic [33]. The social force model for pedestrians assumes
that each individual α is trying to move in a desired direction (cid:126)e with a desired
α
|     | v0, |     |     |     |     |     | (cid:126)v0 | v0(cid:126)e |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ------------ |
speed and that it adapts the actual velocity (cid:126)v α to the desired one, = α
|     | α   |     |     |     |     |     | α   | α   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
within a certain relaxation time τ . The velocity v (t)=d(cid:126)r /dt, i.e. the temporal
|     |     |     |     | α   |     | α   | α   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
changeofthelocationr (t),isitselfassumedtochangeaccordingtotheacceleration
α
equation
|     |            |     | d(cid:126)v | α (t) =f(cid:126) | (t)+ξ(cid:126) |      |     |     |
| --- | ---------- | --- | ----------- | ----------------- | -------------- | ---- | --- | --- |
|     |            |     |             |                   |                | (t), |     | (2) |
|     |            |     | dt          |                   | α              | α    |     |     |
|     | ξ(cid:126) |     |             |                   | f(cid:126)     |      |     |     |
where (t) is a fluctuation term and (t) the systematic part of the acceleration
|     | α                   |         |     |     | α   |     |     |     |
| --- | ------------------- | ------- | --- | --- | --- | --- | --- | --- |
|     | force of pedestrian | α given | by  |     |     |     |     |     |
1
|     |     | f(cid:126) | (v0(cid:126)e |                | (cid:88) | f(cid:126) (cid:88) | f(cid:126) |     |
| --- | --- | ---------- | ------------- | -------------- | -------- | ------------------- | ---------- | --- |
|     |     | (t)=       |               | −(cid:126)v )+ |          | (t)+                | (t).       | (3) |
|     |     | α          | τ α α         | α              |          | αβ                  | αi         |     |
α
|     |     |     |     |     | β((cid:54)=α) |     | i   |     |
| --- | --- | --- | --- | --- | ------------- | --- | --- | --- |

November 26, 2024 22:34 WSPC/INSTRUCTION FILE acs3
Evolutionary Model Specification Via Video Tracking 3
Thetermsf(cid:126) (t),f(cid:126) (t)denotetherepulsiveforcesdescribingtheattemptstokeep
αβ αi
acertainsafetydistancetootherpedestriansβandobstaclesi.Thefluctuationterm
ξ(cid:126) (t) reflects random behavioral variations arising from deliberate or accidental
α
deviations from the average way of motion. The above equation are nonlinearly
coupled Langevin equations and can be solved numerically using Euler’s method.
In very crowded situations, additional physical contact forces come into play [10].
For the time being, we will assume a simplified interaction force of the form
f(cid:126) (t)=w (cid:0) ϕ (t) (cid:1) (cid:126)g (cid:0) d (t) (cid:1) , (4)
αβ αβ αβ
where d(cid:126) = (cid:126)r −(cid:126)r is the distance vector pointing from pedestrian β to α and
αβ α β
ϕ the angle between the normalized distance vector (cid:98)d(cid:126) = d(cid:126) /(cid:107)d(cid:126) (cid:107) and the
αβ αβ αβ αβ
direction(cid:126)e of motion of pedestrian α, i.e. cos(ϕ )=(cid:126)e ·(cid:98)d(cid:126) . It has, for example,
α αβ α αβ
been suggested to reflect by the function
(cid:18) (cid:19)
w (cid:0) ϕ (t) (cid:1) = λ +(1−λ ) 1+cos(ϕ αβ ) (5)
αβ α α 2
that the reaction of pedestrians to what happens in front of them is much stronger
than to what happens behind them. Here, λ with 0 ≤ λ ≤ 1 is a parameter
α α
which grows with the strength of interactions from behind. Later on, we will try to
determine this angular dependence from video tracking data. The distance depen-
(cid:0) (cid:1)
denceg d (t) hasbeenspecifiedindifferentways.Wewillstartwiththecircular
αβ
specification of the interaction force,
(cid:126)g(d
αβ
)=A
α
e(Rα+Rβ−dαβ)/Bα(cid:98)d(cid:126)
αβ
, (6)
where R and R denote something like the radii of pedestrians α and β, while
α β
A and B are parameters. A reflects the strength of interaction, while B cor-
α α α α
responds to the interaction range. While the dependence on α explicitly allows for
a dependence of these parameters on the single individual, we will assume A =A
α
and B = B in the following. Otherwise, it would be hard to collect enough data
α
for parameter calibration.
3. Evolutionary Model Specification Via Video Tracking
Let us now turn to the question how the parameters A and B and the angular
interaction strength w(ϕ ) can be determined from video recordings.
αβ
3.1. Video Tracking Method
We have made several video recordings of pedestrian crowds in different natural
environments in Budapest (Hungary) and Stuttgart (Germany) from the top (see
Fig. 1). The dimensions of the recorded areas was known, and the floor tiling or
environment provided something like a “coordinate system”. The heads were au-
tomatically determined by seaching for round moving structures, and the accuracy

| November | 26, 2024 22:34 | WSPC/INSTRUCTION            | FILE acs3 |
| -------- | -------------- | --------------------------- | --------- |
| 4        | A. Johansson,  | D. Helbing and P. K. Shukla |           |
Fig.1. Videorecordingsusedforparametercalibrationinthisstudy.Top:Entranceandexitarea
of two escalators. Middle: Free movement in a shopping mall in Budapest. Bottom: Pedestrian
crossingexperimentwithstudents(seeRef.[9]fordetails).Atleastinthefirsttwocases,pedes-
triansdidnotknowtheywererecorded.Therefore,itcanbeassumedthattheirbehaviorwasnot
influencedandrepresentativeformiddleEuropeanconditions.
of tracking was improved by comparing actual with linearly extrapolated positions
(so it would not happen so easily that the algorithm interchanged or “lost” closeby

| November | 26, 2024 | 22:34 | WSPC/INSTRUCTION |     |              |     | FILE  | acs3          |                    |     |
| -------- | -------- | ----- | ---------------- | --- | ------------ | --- | ----- | ------------- | ------------------ | --- |
|          |          |       |                  |     | Evolutionary |     | Model | Specification | Via Video Tracking | 5   |
pedestrians). The trajectories of the heads were then projected on two-dimensional
spaceinawaycorrectingfordistortionbythecameraperspective.Arepresentative
plot of the resulting trajectories is shown in Fig. 2. However, it should be noted
that extracting trajectory data from pedestrians is nothing new. It has been done
|     | in the past | with | infra-red | sensors | [19] | or video | recordings | [15,31]. |     |     |
| --- | ----------- | ---- | --------- | ------- | ---- | -------- | ---------- | -------- | --- | --- |
Fig.2.Videotrackingusedtoextractthetrajectoriesofpedestriansfromvideorecordingscloseto
twoescalators.Left:Illustrationofthetrackingofpedestrianheads.Right:Resultingtrajectories
afterbeingtransformedontothetwo-dimensionalplane.
|     | 3.2. Parameter |     | Optimization |     | by  | an  | Evolutionary | Algorithm |     |     |
| --- | -------------- | --- | ------------ | --- | --- | --- | ------------ | --------- | --- | --- |
For model calibration, we have used a hybrid method fusing empirical trajectory
data and microscopic simulation data of pedestrian movement in space. To each
trackedpedestrian,wehaveassignedavirtualpedestrianinthesimulationdomain.
We have then started a simulation for T = 1.5 seconds, in which one pedestrian
α was moved according to a simulation of the social force model, while the others
were moved exactly according to the trajectories extracted from the videos. This
procedure was performed for all pedestrians α and for several different starting
|     | times t, | using      | a fixed | parameter | set       | for the   | social | force model.     |         |     |
| --- | -------- | ---------- | ------- | --------- | --------- | --------- | ------ | ---------------- | ------- | --- |
|     | Each     | simulation | run     | was       | performed | according |        | to the following | scheme: |     |
(1) Define a starting point and calculate the state (position (cid:126)r , velocity (cid:126)v , and
|     |                        |     |              |      |          |            |     |     | α α |     |
| --- | ---------------------- | --- | ------------ | ---- | -------- | ---------- | --- | --- | --- | --- |
|     | acceleration(cid:126)a |     | =d(cid:126)v | /dt) | for each | pedestrian |     | α.  |     |     |
|     |                        |     | α            | α    |          |            |     |     |     |     |
(2) Assignadesiredspeedv0 toeachpedestrian.Inoursimulations,wehavespec-
α
ifieditbythemaximumspeedv α (t)=(cid:107)(cid:126)v α (t)(cid:107)duringthepedestrian’stracking
time, which is sufficiently accurate if the overall pedestrian density is not too
|     | high | and | the desired | speed | is constant |     | in time. |     |     |     |
| --- | ---- | --- | ----------- | ----- | ----------- | --- | -------- | --- | --- | --- |
(3) Assign a desired goal point for each pedestrian. We have assumed is would
|     | correspond |     | to the | point | at the end | of  | the trajectory. |     |     |     |
| --- | ---------- | --- | ------ | ----- | ---------- | --- | --------------- | --- | --- | --- |
(4) Giventhetrackedmotionofthesurroundingpedestriansβ,simulatethetrajec-
tory of pedestrian α based on the social force model during T seconds of time,

| November | 26, 2024 |            | 22:34 WSPC/INSTRUCTION |          |       |                 | FILE | acs3 |     |     |
| -------- | -------- | ---------- | ---------------------- | -------- | ----- | --------------- | ---- | ---- | --- | --- |
|          | 6 A.     | Johansson, | D. Helbing             | and      | P. K. | Shukla          |      |      |     |     |
|          | starting |            | at the actual          | location |       | (cid:126)r (t). |      |      |     |     |
α
|     | After | each run, | we determined |     | the | relative | distance | error |     |     |
| --- | ----- | --------- | ------------- | --- | --- | -------- | -------- | ----- | --- | --- |
(cid:107)(cid:126)rsimulated(t+T)−(cid:126)rtracked(t+T)(cid:107)
|     |     |     |     | α   |     |     | α   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     |     | .   | (7) |
(cid:107)(cid:126)rtracked(t+T)−(cid:126)rtracked(t)(cid:107)
|     |     |     |     |     | α   |     | α   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Afteraveragingtherelativedistanceerrorsoverthepedestriansαandstartingtimes
t, the negative value of the result was taken as fitness of the parameter set used
simulation.a
in the pedestrian Hence, the best possible value of the fitness was 0,
butanydeviationfromtherealpedestriantrajectorieswouldimplynegativefitness
values.
Moreover,withthefitnessmeasureoutlinedabove,wehaveusedasimpleevolu-
tionary algorithm to obtain the parameter set with the highest fitness value, which
was −0.39. This value reflects in some sense the stochasticity and/or heterogeneity
of individual behaviors. For comparison, we also made simulations with A=0, i.e.
without any social forces, assuming that persons will never change their velocity.
|     | This measurement |                    | resulted       |             | in a fitness | value  | of −0.66.    |       |     |     |
| --- | ---------------- | ------------------ | -------------- | ----------- | ------------ | ------ | ------------ | ----- | --- | --- |
|     | 3.3. Improved    |                    | Specifications |             | of           | the    | Social Force | Model |     |     |
|     | 3.3.1.           | Velocity-Dependent |                | Interaction |              | Forces |              |       |     |     |
Interactions among pedestrians are actually more complicated than suggested
above. For example, it is know that the angle δ matters, at which two pedes-
αβ
trians α and β approach each other (which is given by cos(δ ) = (cid:126)e ·(cid:126)e ). Apart
|     |     |     |     |     |     |     |     |     | αβ α β |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- |
from this, the step sizes and, therefore, the speeds matter as well. In the following,
|     | we will | shortly | discuss | two | anisotropic | models | of pedestrian |     | interactions: |     |
| --- | ------- | ------- | ------- | --- | ----------- | ------ | ------------- | --- | ------------- | --- |
Elliptical specification I: In Ref. [13], a generalization of Eq. (6) was formu-
|     | lated, | which | assumed | that | the repulsive   |     | potential |     |     |     |
| --- | ------ | ----- | ------- | ---- | --------------- | --- | --------- | --- | --- | --- |
|     |        |       |         |      | V (b)=ABe−bαβ/B |     |           |     |     | (8) |
αβ
isanexponentiallydecreasingfunctionofbwithequipotentiallineshavingtheform
ofanellipsedirectedintothedirectionofmotionasshowninFig.3.Thesemi-minor
|     | axis b | was | determined | by  |     |     |     |     |     |     |
| --- | ------ | --- | ---------- | --- | --- | --- | --- | --- | --- | --- |
αβ
(cid:113)
|     |     |     |         | ((cid:107)d(cid:126) | (cid:107)+(cid:107)d(cid:126) |     |                                    |     |        |     |
| --- | --- | --- | ------- | -------------------- | ----------------------------- | --- | ---------------------------------- | --- | ------ | --- |
|     |     |     | 2b αβ = |                      | αβ                            | αβ  | −v β ∆t(cid:126)e β (cid:107))2−(v |     | β ∆t)2 | (9) |
in order to take into account the length v ∆t of the stride (step size) of pedestrian
β
β, where v = (cid:107)(cid:126)v (cid:107). The reason for this specification was that pedestrians require
β β
|     | space | for movement, |                           | which      | is taken | into   | account by          | other      | pedestrians. |      |
| --- | ----- | ------------- | ------------------------- | ---------- | -------- | ------ | ------------------- | ---------- | ------------ | ---- |
|     | The   | repulsive     | force                     | is related | to       | the    | repulsive potential |            | via          |      |
|     |       |               |                           |            |          |        | dV (b               | )          |              |      |
|     |       |               | (d(cid:126) )=−∇(cid:126) |            |          |        | αβ αβ               | ∇(cid:126) | (d(cid:126)  |      |
|     |       | (cid:126)g αβ | αβ                        | d(cid:126) | V αβ (b  | αβ )=− |                     | d(cid:126) | b αβ αβ ).   | (10) |
|     |       |               |                           |            | αβ       |        | db                  | αβ         |              |      |
αβ
aNotethatwehaveactuallyaveragedoverthe30%centralvaluesoftherelativedistanceerrorsonly
inordertoremoveoutliersduetountypical,unreasonable,orexceptionalpedestrianbehaviors.

| November | 26, 2024 | 22:34 | WSPC/INSTRUCTION |     |              |     | FILE  | acs3          |     |                    |     |
| -------- | -------- | ----- | ---------------- | --- | ------------ | --- | ----- | ------------- | --- | ------------------ | --- |
|          |          |       |                  |     | Evolutionary |     | Model | Specification |     | Via Video Tracking | 7   |
|          |          |       |                  |     |              | √   |       |               | √   |                    |     |
∇(cid:126)
Considering the chain rule, (cid:107)(cid:126)z(cid:107) = (cid:126)z2, and (cid:107)(cid:126)z(cid:107) =(cid:126)z/ (cid:126)z2 =(cid:98)(cid:126)z, this leads to the
(cid:126)z
explicit formula
|     |     |     |     |                     |                               |             |           | (cid:32) |            |                        | (cid:33) |
| --- | --- | --- | --- | ------------------- | ----------------------------- | ----------- | --------- | -------- | ---------- | ---------------------- | -------- |
|     |     |     |     | (cid:107)d(cid:126) | (cid:107)+(cid:107)d(cid:126) | −(cid:126)y | (cid:107) | 1        | d(cid:126) | d(cid:126) −(cid:126)y |          |
(cid:126)g (d(cid:126) )=Ae−bαβ/B · αβ α β αβ · α β + α β α β (11)
αβ αβ
|     |                 |       |                  |             | 2b  |        |     | 2 (cid:107)d(cid:126) | (cid:107) (cid:107)d(cid:126) | −(cid:126)y (cid:107) |     |
| --- | --------------- | ----- | ---------------- | ----------- | --- | ------ | --- | --------------------- | ----------------------------- | --------------------- | --- |
|     |                 |       |                  |             |     | α β    |     |                       | α β                           | α β α β               |     |
|     | with (cid:126)y | αβ =v | β ∆t(cid:126)e β | . For ∆t=0, | we  | regain | the | expression            | of Eq.                        | (6).                  |     |
b
|     |     |     |     |     | F1  |     |     | F   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | β   |     |     | 2   |     |     |     |
v  ∆te
|     |     |     |     |     |     | β   | β   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Fig.3.Illustrationoftheellipticalspecificationofpedestrianinteractionforces.
Elliptical specification II: Recently, a variant of this approach has been pro-
|     | posed | [32], assuming |     |     |     |     |     |     |     |     |     |
| --- | ----- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:113)
|     |     | 2b:= | ((cid:107)d(cid:126) | (cid:107)+(cid:107)d(cid:126) | −((cid:126)v | −(cid:126)v | )∆t(cid:107))2−[((cid:126)v |     | −(cid:126)v )∆t]2. |     | (12) |
| --- | --- | ---- | -------------------- | ----------------------------- | ------------ | ----------- | --------------------------- | --- | ------------------ | --- | ---- |
|     |     |      |                      | αβ                            | αβ           | β           | α                           |     | β α                |     |      |
Thespecialfeatureofthisapproachisitssymmetricaltreatmentofbothpedestrians
α and β.
Inordertocomparetheellipticalspecificationswiththecircularone,letusmake
|     | the following |     | thought | experiments: |     |     |     |     |     |     |     |
| --- | ------------- | --- | ------- | ------------ | --- | --- | --- | --- | --- | --- | --- |
• Scenario 1: Consider a pedestrian walking towards a wall with a given speed
v , but four different orientations(cid:126)ek (with k ∈{1,2,3,4}), as shown in Fig. 4.
|     | α   |     |     |     |     | α   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thisscenariocanbetreatedanalogouslytothemovementrelativetoastanding
pedestrian β, which implies (cid:126)v = (cid:126)0. Then, in case II the repulsive force is a
β
|     | monotonously |     | decreasing |     | function | of  | b given | by  |     |     |     |
| --- | ------------ | --- | ---------- | --- | -------- | --- | ------- | --- | --- | --- | --- |
αβ
(cid:113)
|     |     |     | 2b  | = ((cid:107)d(cid:126) | (cid:107)+(cid:107)d(cid:126) |     | +v ∆t(cid:126)e | (cid:107))2−(v | ∆t)2 |     | (13) |
| --- | --- | --- | --- | ---------------------- | ----------------------------- | --- | --------------- | -------------- | ---- | --- | ---- |
|     |     |     |     | αβ                     | αβ                            | αβ  | α               | α              | α    |     |      |
accordingtoEq.(12).Forallfourcases,thevaluesofd:=(cid:107)d(cid:126) (cid:107)andv ∆t(the
|     |     |     |     |     |     |     |     |     |     | αβ α |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
stepsizeofpedestrianα)arethesame,butthevaluesofdk :=(cid:107)d(cid:126) +v ∆t(cid:126)ek(cid:107)
|     |     |     |     |     |     |     |     |     | α   | αβ  | α α |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

| November | 26, 2024        | 22:34 WSPC/INSTRUCTION |           |        | FILE acs3 |     |     |
| -------- | --------------- | ---------------------- | --------- | ------ | --------- | --- | --- |
|          | 8 A. Johansson, | D. Helbing             | and P. K. | Shukla |           |     |     |
Fig. 4. Illustration of scenario 1, in which pedestrians are walking at a given speed in different
directionsclosetoawall.
|     | aredifferent.Wehaved1 |     | <d3 | =d4 <d2,sothatwefindF1 |     | >F3 | =F4 >F2 |
| --- | --------------------- | --- | --- | ---------------------- | --- | --- | ------- |
|     |                       |     | α   | α α                    | α   | α α | α α     |
forthemagnitudesoftherepulsiveforcestriggeredbythewall(asthedirection
of the forces is perpendicular to the wall in all four cases.) This agrees well
withexperience,i.e.theanisotropicandorientationbehaviorofpedestriansare
realistically reproduced by the elliptical force specification II. In contrast, the
elliptical model I implies b αβ =d αβ according to Eq. (9) and predicts the same
|     | force in | all four cases, | as does | the circular | model. |     |     |
| --- | -------- | --------------- | ------- | ------------ | ------ | --- | --- |
• Scenario 2: Consider single pedestrians α walking towards a wall, but with
2 different velocities (v1 < v2) as shown in Fig. 5. Obviously, the elliptical
α α
specification II predicts that the pedestrian α with the higher speed would
decelerateearlier,asexpected.Incontrast,theellipticalmodelIandthecircular
|     | interaction | model are | insensitive | to the | own speed v . |     |     |
| --- | ----------- | --------- | ----------- | ------ | ------------- | --- | --- |
α
Fig.5.Illustrationofscenario2,inwhichpedestriansarewalkingwithdifferentspeedstowardsa
wall.

| November | 26, 2024 | 22:34 WSPC/INSTRUCTION |     |              | FILE acs3           |                    |     |
| -------- | -------- | ---------------------- | --- | ------------ | ------------------- | ------------------ | --- |
|          |          |                        |     | Evolutionary | Model Specification | Via Video Tracking | 9   |
• Scenario 3: Consider the case of two pedestrians walking towards each other
withdifferentvelocities v >v , asshown inFig. 6.While thecircular interac-
|     |     |     | α   | β   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | a   | b   |     |     |
Fig.6.Illustrationofscenario3,inwhichpedestrianarewalkingtowardseachotherwithdifferent
velocities.
tion force does not imply any velocity-dependence of pedestrian behavior, the
elliptical formulations do, which is certainly more realistic. The first elliptical
model assumes a velocity-dependence of pedestrian interactions, but no sensi-
tivity with respect to the own speed. Therefore, specification II is expected to
|     | be  | more realistic. |     |     |     |     |     |
| --- | --- | --------------- | --- | --- | --- | --- | --- |
For the above reasons, we will not consider the elliptical specification I anymore,
|     | but focus | on the elliptical | model | II. |     |     |     |
| --- | --------- | ----------------- | ----- | --- | --- | --- | --- |
Figure 7 represents the resulting fitness values as a function of the choice of the
|     | interaction | strength | A and the | interaction | range B, assuming | w(ϕ)≡1. |     |
| --- | ----------- | -------- | --------- | ----------- | ----------------- | ------- | --- |
Fig. 7. Goodness of fit for different parameter values A and B, when pedestrian trajectories are
simulated with the social force model and the the force specification (6). The darker the shade,
|     | thebetterthefitnessis,forthecorrespondingcombinationofAandB |     |     |     |     | values. |     |
| --- | ----------------------------------------------------------- | --- | --- | --- | --- | ------- | --- |

| November | 26, | 2024 22:34    | WSPC/INSTRUCTION |     |           |        | FILE | acs3 |     |
| -------- | --- | ------------- | ---------------- | --- | --------- | ------ | ---- | ---- | --- |
|          | 10  | A. Johansson, | D. Helbing       |     | and P. K. | Shukla |      |      |     |
Table 1. Optimal parameter values resulting from our evolutionary parameter optimization for
three different specifications of the interaction forces between pedestrians (see main text) The
parametercalibrationwasbasedonthe3videorecordingsmentionedinFig.1andthefundamental
diagramofWeidmann,seeEq.(1).
|     |     | Model         |     |      | A      |      | B           | λ      | Fitness |
| --- | --- | ------------- | --- | ---- | ------ | ---- | ----------- | ------ | ------- |
|     |     | Extrapolation |     |      | 0      |      | –           | –      | -0.66   |
|     |     | Circular      |     | 0.42 | ± 0.26 | 1.65 | ± 1.01 0.12 | ± 0.07 | -0.60   |
|     |     | Elliptical    | I   | 0.11 | ± 0.01 | 1.19 | ± 0.45 0.16 | ± 0.04 | -0.59   |
|     |     | Elliptical    | II  | 0.04 | ± 0.01 | 3.22 | ± 0.67 0.06 | ± 0.04 | -0.39   |
|     |     | Circular      |     | 0.11 | ± 0.06 | 0.84 | ± 0.63      | 1      | -0.65   |
|     |     | Elliptical    | I   | 1.52 | ± 1.65 | 0.21 | ± 0.08      | 1      | -0.67   |
|     |     | Elliptical    | II  | 4.30 | ± 3.91 | 1.07 | ± 1.35      | 1      | -0.47   |
One result of our parameter optimization was that, for each video, there was
actually a broad range of parameter combinations of A and B which performed
almost equally well, while the optimal value of the anisotropy parameter was λ =
0.11±0.07. This allowed us to apply additional goal functions in our optimization.
We used this fact to determine among the best performing parameter values such
parameter combinations, which performed well for all three video recordings, using
a fitness function which weighted the fitness reach in each single video equally (i.e.
|     | with | a factor | 1/3). |     |     |     |     |     |     |
| --- | ---- | -------- | ----- | --- | --- | --- | --- | --- | --- |
TheresultingparametersarelistedinTable1.Theparameterscorrespondingto
thebestfitnessvalue,i.e.theellipticalspecificationIIwithA=0.04,B =3.22,λ=
0.06, were used in a microscopic simulation with periodic foundary conditions, and
the resulting fundamental diagram, is shown in Fig. 8. The solid line is the Wei-
dmann curve, Eq. (1), Note that, with additional fine tuning, it will be possible
to make an even better fit to the Weidmann fundamental diagram, but here we
ratherjustshowthatextractingparametersfromvideosandperformamicroscopic
simulation will correspond to dynamics close to the empirical flow-density relation.
We would, however, like to mention that further velocity-dependent specifica-
tions of pedestrian interaction forces were proposed in the past, for example, by
|     | Moln´ar | Ref. | [8,26], Okazaki |     | [28], Hoogendoorn |     | [14], and | Yu [38]. |     |
| --- | ------- | ---- | --------------- | --- | ----------------- | --- | --------- | -------- | --- |
Although,fromatheoreticalperspective,velocity-dependentforcespecifications
are more promising than the circular interaction force introduced in the beginning,
it turns out that the prediction of pedestrian motion does not become a lot better
by including additional, speed-dependent parameters. This is illustrated by the
fitness values in Table 1. Obviously, the deviation of the fitness value from 0 is
mainlycausedbytheheterogeneityofpedestrianbehaviors.Asimilarconclusionhas
beendrawnfromstudiesspecifyingbehavioralparametersindifferentcar-following
models [3].

November 26, 2024 22:34 WSPC/INSTRUCTION FILE acs3
Evolutionary Model Specification Via Video Tracking 11
3
2.5
2
1.5
1
0.5
0
0 1 2 3 4 5
)s/m/snosrep(
wolF
Weidmann
Simulation
Crowd density (persons/m2)
Fig. 8. Comparison of the fundamental diagram for pedestrian flows by Weidmann, see Eq. (1)
withthefundamentaldiagramsresultinginsimulationswiththesocialforcemodel,EllipticalII,
fortheparametercombinationslistedinTab.1.
3.3.2. Angular Dependence of Pedestrian Interactions
Ourevolutionaryfittingmethodcanbealsousedtodetermineinteractionlawswith-
out prespecified interaction functions. For example, one can determine the angular
dependenceofpedestrianinteractiondirectly.Inordertodothis,wehavechosenan
approachusingapolygonwithnedgesinthedirectionsϕ∈2πi/n,i∈[0,n−1].The
distanceofthecurveindirectionϕ fromtheoriginrepresentsthe(relative)angular
i
interaction strength w(ϕ ) with a maximum value of 1. To get some smoothness,
i
linear interpolation has been applied between each of the edges. Figure 10 shows
the angular dependence of the interaction strength determined from pedestrian
trajectories. Apparently, pedestrians are only sensitive to what happens inside an
180 degree angle in front of him or her, which roughly corresponds to the visually
perceived area.
3.3.3. Distance Dependence of Pedestrian Interactions
In a similar way, we have determined the distance dependence of pedestrian inter-
actions without a pre-specified function. For this, we have adjusted the values of
the force at given distances d = kd (with k ∈ {1,2,3,...}) in an evolutionary
k 1

November 26, 2024 22:34 WSPC/INSTRUCTION FILE acs3
12 A. Johansson, D. Helbing and P. K. Shukla
Fig. 9. Another good feature of the elliptical model II is that it produces a non-regular density
distribution, which is comparable to how persons distrubute in dense crowds, in reality. Left: A
snapshot from a simulation with the elliptical model II. Right: A snapshot from reality, where
personsareidentifiedfromapictureofadensecrowd.Inbothcases,thepersonsarewalkingfrom
lefttoright.
1
0.8
0.6
0.4
0.2
0
−0.2
−0.4
−0.6
−0.8
−1
−0.2 0 0.2 0.4 0.6 0.8 1 1.2
x (m)
)m(
y
Fig.10.Angulardependenceoftheinfluenceofotherpedestrians.Thedirectionalongthepositive
xaxiscorrespondstothewalkingdirectionofthepedestrian,y totheperpendiculardirection.
way. The resulting fit curve is presented in Fig. 11. According to our results, the
empiricaldependenceoftheforcewithdistancecanbewellfittedbyanexponential
decay,asassumedbefore.Notethatsimilarstudieshavebeencarriedoutforvehicle

November 26, 2024 22:34 WSPC/INSTRUCTION FILE acs3
Evolutionary Model Specification Via Video Tracking 13
1
0.8
0.6
0.4
0.2
0
0 1 2 3 4 5
Distance (m)
ecroF
Fig.11.Empiricallydetermineddistancedependenceoftheinteractionforcebetweenpedestrians.
An exponential decay fits the empirical data quite well. The dashed fit curve is made with Eq.
6 and A = 0.53,B = 1.0. From the simulation with the circular model the resulting parameters
A=0.42,B=1.62arequiteclose.
interactions, recently [34]. However, the situation for pedestrians is more difficult
due to their two-dimensional motion. Therefore, our evolutionary fitting procedure
seems to be superior to the Fokker-Planck approach (or Random Matrix Theory
approach), which was used to calibrate vehicle interactions.
4. Large-Scale Pedestrian and Evacuation Simulations
In the following section, we will present some examples for large-scale pedestrian
simulationswiththesocialforcemodel.Forsimplicityandcomputationalspeed,we
have assumed circular pedestrian interactions, here. Compared to previous imple-
mentations of the model, numerical efficiency has been increased a lot, for example
by cutting off interation forces at a certain, large enough distance (around 5 m)
and book-keeping of neighboring pedestrians. In this way, the simulation of 30,000
pedestrians or more in real-time is no problem. Larger crowds have been simulated
off-line or using parallel computing.
For example, a simulation have been performed for an evacuation of two decks
of a ship connected by a staircase. The underlying study has shown that the model
is also suitable for treating different personalities (the different characteristic be-
haviors in emergency situations), complex geometries, and three-dimensional inter-
actions [36]. A simulation [14] have been performed for multi-destination flows at
Schiphol airport in the Netherlands, while [24] have simulated the evacuation of
an exhibition area, both with the social force model. For a similar simulation see

November 26, 2024 22:34 WSPC/INSTRUCTION FILE acs3
14 A. Johansson, D. Helbing and P. K. Shukla
Fig. 12.
Fig.12.Snapshotofanevacuationsimulationofaconventionorexpositionhall.
Our model has also been used to simulate pedestrian flows on the Jamarat
Bridge,whichhastocopewith3millionpilgrimswithinasingleday(AlGadhiand
Mahmassani, 1990). Figure 13 illustrates the scenario for the old Jamarat bridge.
Itshowsthedevelopmentofzonesofhighdensityandpressurebehindtheprevious
circular basins. In the middle of each of the three basins is a pillar symbolizing
the devil. These pillars are to be stoned with seven pebbles each, which takes time
and delays pedestrian motion. This, in turn, can cause extreme crowding. Note,
however, that the situation around the pillars has significantly improved since the
circular stoning areas were replaced by elliptical ones.
As indicated before, the implementation of our pedestrian microsimulator has
been optimized for efficiency and scalability in terms of computational speed and
memory. It is no problem to simulate more than 30,000 pedestrians in real-time on
a normal PC. Parallel computing even allows one to simulate more than 100,000
pedestrians in real-time. This is suitable for the simulation of large scenarios such
aspedestrianflowsinextendedurbanareas(seeFig.14)orduringmasseventssuch
as street parades or carnivals [1].
In order to be suitable for scenarios of this complexity, we have developed a
powerful and flexible pedestrian simulator called “UNIVERSE”, in which we have
implemented certain additional features complementing the social force model:

| November | 26, 2024 22:34 | WSPC/INSTRUCTION |              | FILE acs3           |                    |     |
| -------- | -------------- | ---------------- | ------------ | ------------------- | ------------------ | --- |
|          |                |                  | Evolutionary | Model Specification | Via Video Tracking | 15  |
Fig.13.Top:SimulationoftheJamaratbridgewhichhastocopeeachyearwithmillionsofpilgrims
within a few days. The pilgrims need to get close to the circular area in order to throw stones
attheJamarah(thepillarinthecenterrepresentingthedevil).Thisleadstoextremepedestrian
densities behind the pillars (dark red and light yellow areas) which have led to fatalities in the
past. Note that the recent replacement of the circular Jamarahs by elliptical ones has lead to
considerableimprovementsinthecapacityandsafetyofthestoningprocess.Bottom:Photograph
ofthe(dark)compressionareabehindacircularJamarah.
|     | (1) a powerful | scenario | generation module | based on XML, |     |     |
| --- | -------------- | -------- | ----------------- | ------------- | --- | --- |
(2) path finding and route choice modules to describe the selection of destinations,
|     | including       | spontaneous | stops and            | impluse shopping,     |     |     |
| --- | --------------- | ----------- | -------------------- | --------------------- | --- | --- |
|     | (3) calibration | modules     | to adapt simulations | to real measurements, |     |     |
(4) astatisticsmoduleevaluatingvariousperformancemeasures(suchasdensities,
velocities, flow efficiency, pressure, overall evacuation time, etc.) to assess and
|     | compare | different scenarios, |     |     |     |     |
| --- | ------- | -------------------- | --- | --- | --- | --- |
(5) an optimization module based on evolutionary algorithms which allows to im-
|     | prove the | geometrical | boundary conditions | of pedestrian | facilities, |     |
| --- | --------- | ----------- | ------------------- | ------------- | ----------- | --- |
(6) various visualization modes for the illustration of the simulation results, both
|     | on- and | off-line, and |     |     |     |     |
| --- | ------- | ------------- | --- | --- | --- | --- |

| November | 26, 2024 22:34 | WSPC/INSTRUCTION |                  | FILE | acs3 |
| -------- | -------------- | ---------------- | ---------------- | ---- | ---- |
| 16       | A. Johansson,  | D. Helbing       | and P. K. Shukla |      |      |
Fig. 14. Densities of pedestrian streams in a simulation of the city center of Dresden, Germany.
Oursimulationhandles30.000pedestrians.
| (7) | a functionality | reflecting  | density-dependent | herding | effects. |
| --- | --------------- | ----------- | ----------------- | ------- | -------- |
| 5.  | Summary         | and Outlook |                   |         |          |
Tracking algorithms have become a powerful tool for empirical data evaluation,
recently [15,19,31]. In our study, we have further developed and applied this tool
to determine trajectories of many interacting pedestrians. These trajectories were
usedtocalibrateamicroscopicpedestrianmodel,namelythesocialforcemodel.For
this, we have simulated single pedestrians, given the measured motion of the other
pedestrians. The difference between simulated and measured pedestrian behavior
has then been minimized through evolutionary variation of the model parameters.
However, it was also possible to determine the distance- and angle-dependencies of
the interactions directly. In this way, the previously assumed exponentially decay
| of  | the interaction | strength | with distance | was empirically | confirmed. |
| --- | --------------- | -------- | ------------- | --------------- | ---------- |
Itturnedoutthatthesimplestspecificationoftheinteractionforcesinthesocial
forcemodelalmostperformedaswellasvelocity-dependentspecificationswithmore
parameters. We have, therefore, used the circular specification for our large-scale
simulations, which is in favor of computational speed. With some simplifications
for the sake of numerical performance, it is no problem to simulate scenarios with
30,000 pedestrians on-line ona normalPC. Largercrowdscan besimulatedoff-line

| November | 26, 2024 22:34 | WSPC/INSTRUCTION |     |              | FILE | acs3                |                    |     |
| -------- | -------------- | ---------------- | --- | ------------ | ---- | ------------------- | ------------------ | --- |
|          |                |                  |     | Evolutionary |      | Model Specification | Via Video Tracking | 17  |
or using parallel computing. This allows one to study pedestrian zones, convention
halls,shoppingmalls,airports,railwaystations,cityfestivals,etc.Thereare,bythe
way, also special algorithms for the evolutionary optimization of highly frequented
areas [18]. Hence, pedestrian simulations are now a useful tool for the planning of
|     | pedestrian facilities | and | mass | events, | if properly | calibrated. |     |     |
| --- | --------------------- | --- | ---- | ------- | ----------- | ----------- | --- | --- |
Note, however, that that measurement and calibration results should be trans-
fered from one place to another only with care, as the maximum flow and density
values are largely influenced by the body size distribution. Other factors may play
a role as well, for example the age distribution, the fraction of handicapped people,
thecarryingofluggage,alcoholconsumption,culturalhabits,useofmobilephones,
andthesituationalcontext[29](e.g.business,leisure,sports,orreligiousactivities).
Allofthisshouldbetakenintoaccountinthedimensioningofpedestrianfacilities,
|     | safety (evacuation) | analyses, | and | the | calibration | of computer | models. |     |
| --- | ------------------- | --------- | --- | --- | ----------- | ----------- | ------- | --- |
Acknowledgements
The authors would like to thank Peter Felten for his work with the video material
and the German Research Foundation (DFG project He 2789/7-1) for financial
support. Further on, the authors are thankful to Serge Hoogendoorn for providing
|     | empirical data, | used to | verify | the results, | shown | in figures | 10 and 11. |     |
| --- | --------------- | ------- | ------ | ------------ | ----- | ---------- | ---------- | --- |
References
[1] Batty, M., Desyllas, J., and Duxbury, E., The discrete dynamics of small-scale spa-
tial events: agent-based models of mobility in carnivals and street parades, Int. J.
|     | Geographical | Information | Science |     | 17(7), 673-697 | (2003). |     |     |
| --- | ------------ | ----------- | ------- | --- | -------------- | ------- | --- | --- |
[2] Daamen, W., and Hoogendoorn, S. P., Experimental research of pedestrian walking
|     | behaviour, | Transportation | Research |     | Records | 1828, 20-30 | (2003). |     |
| --- | ---------- | -------------- | -------- | --- | ------- | ----------- | ------- | --- |
[3] Eissfeldt, N. and Wagner, P., Effects of anticipatory driving in a traffic flow model,
|     | The European | Physical | Journal | B   | - Condensed | Matter | 33(1), 121-129 (2003). |     |
| --- | ------------ | -------- | ------- | --- | ----------- | ------ | ---------------------- | --- |
[4] Helbing, D., A mathematical model for the behavior of pedestrians, Behavioral Sci-
|     | ence 36, | 298-310 (1991). |     |     |     |     |     |     |
| --- | -------- | --------------- | --- | --- | --- | --- | --- | --- |
[5] Helbing, D., A mathematical model for the behavior of pedestrians, Behavioral Sci-
|     | ence 36, | 298-310 (1991). |     |     |     |     |     |     |
| --- | -------- | --------------- | --- | --- | --- | --- | --- | --- |
[6] HelbingD.,Afluid-dynamicmodelforthemovementofpedestrians,ComplexSystems
|     | 6, 391-415 | (1992). |     |     |     |     |     |     |
| --- | ---------- | ------- | --- | --- | --- | --- | --- | --- |
[7] Helbing, D., A mathematical model for the behavior of individuals in a social field,
|     | Journal | of Mathematical | Sociology |     | 19 (3), | 189-219 (1994). |     |     |
| --- | ------- | --------------- | --------- | --- | ------- | --------------- | --- | --- |
[8] Helbing, D., Verkehrsdynamik. Neue physikalische Modellierungskonzepte (Springer,
|     | Berlin, | 1997). |     |     |     |     |     |     |
| --- | ------- | ------ | --- | --- | --- | --- | --- | --- |
[9] Helbing, D., Buzna, L., Johansson, A., and Werner, T., Self-organized pedestrian
crowddynamics:Experiments,simulations,anddesignsolutions,TransportationSci-
|     | ence 39, | 1-24 (2005). |     |     |     |     |     |     |
| --- | -------- | ------------ | --- | --- | --- | --- | --- | --- |
[10] Helbing,D.,Farkas,I.,andVicsek,T.,Simulatingdynamicalfeaturesofescapepanic,
|     | Nature | 407, 487-490 | (2000). |     |     |     |     |     |
| --- | ------ | ------------ | ------- | --- | --- | --- | --- | --- |
[11] Helbing,D.,Johansson,A.,Mathiesen,J.,Jensen,M.H.,andHansen,A.,Analytical
|     | Approach | to Continuous | and | Intermittent |     | Bottleneck | Flows, submitted (2006). |     |
| --- | -------- | ------------- | --- | ------------ | --- | ---------- | ------------------------ | --- |

| November | 26, 2024         | 22:34 | WSPC/INSTRUCTION |         |        |           | FILE |     | acs3 |     |     |
| -------- | ---------------- | ----- | ---------------- | ------- | ------ | --------- | ---- | --- | ---- | --- | --- |
|          | 18 A. Johansson, |       | D.               | Helbing | and P. | K. Shukla |      |     |      |     |     |
[12] Helbing, D., Molna´r, P., Farkas, I., and Bolay, K., Self-organizing pedestrian move-
|     | ment, | Environment |     | and | Planning | B   | 28 361-383 | (2001). |     |     |     |
| --- | ----- | ----------- | --- | --- | -------- | --- | ---------- | ------- | --- | --- | --- |
[13] Helbing, D. and Molna´r, P., Social force model for pedestrian dynamics, Physical
|     | Review | E   | 51, 4282-4286 |     | (1995). |     |     |     |     |     |     |
| --- | ------ | --- | ------------- | --- | ------- | --- | --- | --- | --- | --- | --- |
[14] Hoogendoorn, S.P., Walker Behaviour Modelling by Differential Games, in Proceed-
ings of the Computational Physics of Transport and Interface Dynamics Seminar,
|     | (Springer, |     | 2002). |     |     |     |     |     |     |     |     |
| --- | ---------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
[15] Hoogendoorn,S.P.,Daamen,W.,Bovy,P.H.L.,Extractingmicroscopicpedestrian
characteristicsfromvideodata,AnnualMeetingTransportationRes.BoardPre-print
|     | CD-Rom, |     | Mira Digital |     | Publishing, | Washington, |     | D.C | (2003). |     |     |
| --- | ------- | --- | ------------ | --- | ----------- | ----------- | --- | --- | ------- | --- | --- |
[16] Hughes, R.L., A Continuum Theory of Pedestrian Motion, Transportation Res. B,
|     | 507-535 | (2002). |     |     |     |     |     |     |     |     |     |
| --- | ------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[17] Hughes,R.L.,TheFlowofHumanCrowds,AnnualRev.FluidMech.,169-182(2003).
[18] Johansson, A. and Helbing, D., Pedestrian Flow Optimization with a Genetic Al-
gorithm Based on Boolean Grids, in Pedestrian and Evacuation Dynamics ’05,
|     | (Springer, |     | Berlin, | 2005), | in print. |     |     |     |     |     |     |
| --- | ---------- | --- | ------- | ------ | --------- | --- | --- | --- | --- | --- | --- |
[19] Kerridge, J. and Chamberlain, T., Collecting Pedestrian Trajectory Data In Real-
time,inPedestrian and Evacuation Dynamics ’05,(Springer,Berlin,2005),inprint.
[20] Kirchner, A., Klu¨pfel, H., Nishinari, K., Schadschneider, A., and Schreckenberg M.,
Discretizationeffectsandtheinfluenceofwalkingspeedincellularautomatamodels
|     | for | pedestrian | dynamics, |     | J. Stat. | Mech.: | Theor. | Exp. | P10011 | (2004). |     |
| --- | --- | ---------- | --------- | --- | -------- | ------ | ------ | ---- | ------ | ------- | --- |
[21] Klu¨pfel,H.,Meyer-Ko¨nig,T.,andSchreckenberg,M.,Microscopicmodellingofpedes-
trian motion—Comparison of an evacuation exercise in a primary school to simula-
tionresults,inTrafficandGranularFlow’01,eds.Fukui,M.etal.,(Springer,Berlin,
2003).
[22] Lewin, K., Field Theory in Social Science, Harper & Brothers, New York, (1951).
|     | [23] Løv˚as, | G.  | G.  |            |       |        |         |     |           |         |     |
| --- | ------------ | --- | --- | ---------- | ----- | ------ | ------- | --- | --------- | ------- | --- |
|     | in Modelling |     | and | Simulation | 1993, | (Lyon, | France, |     | 1993) pp. | 469473. |     |
[24] Marinova,R.,OurdevI.,andStoilovV.,Pedestrianmotioninrealisticvirtualreality
environments: application to high-rise building evacuation, in Pedestrian and Evac-
uation Dynamics 2003, eds. Galea, E. R., (CMS Press, London, 2003), pp. 283-293.
|     | [25] Mayne, | A.  | J., Biometrica |     | 41, | 375389 | (1954). |     |     |     |     |
| --- | ----------- | --- | -------------- | --- | --- | ------ | ------- | --- | --- | --- | --- |
[26] Molna´r,P.,Modellierungund Simulation derDynamik von Fußga¨ngerstro¨men, PhD
|     | Thesis, | Shaker | (1996). |     |     |     |     |     |     |     |     |
| --- | ------- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
[27] Muramatsu,M.,Irie,T.,andNagatani,T.,Jammingtransitioninpedestriancounter
|     | flow, | Physica | A   | 267 487 | (1999). |     |     |     |     |     |     |
| --- | ----- | ------- | --- | ------- | ------- | --- | --- | --- | --- | --- | --- |
[28] Okazaki,S.,AStudyofPedestrianMovementinArchitecturalSpace,Part1:Pedes-
trian Movement by the Application on of Magnetic Models, Trans. of A.I.J. (1979).
[29] Predtetschenski, W. M. and Milinski, A. I., Personenstro¨me in Geba¨uden – Berech-
|     | nungsmethoden |     |     | fu¨r die | Projektierung |     | –, Rudolf | Mu¨ller, | Ko¨ln-Braunsfeld, |     | (1971). |
| --- | ------------- | --- | --- | -------- | ------------- | --- | --------- | -------- | ----------------- | --- | ------- |
[30] Schadschneider,A.,CellularAutomatonApproachtoPedestrianDynamics-Theory,
in Pedestrian and Evacuation Dynamics, eds. Schreckenberg, M. and Sharma, S.D.,
|     | (Springer, |     | 2001), | pp. 75. |     |     |     |     |     |     |     |
| --- | ---------- | --- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- |
[31] Teknomo,K.,MicroscopicPedestrianFlowCharacteristics:DevelopmentofanImage
|     | Processing |     | Data | Collection | and | Simulation |     | Model, | PhD Thesis, | Japan | (2002). |
| --- | ---------- | --- | ---- | ---------- | --- | ---------- | --- | ------ | ----------- | ----- | ------- |
[32] Shukla, P. K. Modeling and Simulation of Pedestrians, Diploma Thesis (2005).
[33] Tilch, B. and Helbing, D. Evaluation of single vehicle data in dependence of the
vehicle-type, lane, and site, in Traffic and Granular Flow ’99: Social, Traffic, and
|     | Granular |     | Dynamics, | eds. | D. Helbing, |     | et al., | (Springer, | Berlin, | 2000), | pp. 333-338. |
| --- | -------- | --- | --------- | ---- | ----------- | --- | ------- | ---------- | ------- | ------ | ------------ |
[34] Treiber, M., Kesting, A., and Helbing, D., Delays, inaccuracies and anticipation in

| November | 26, 2024 22:34 | WSPC/INSTRUCTION |              | FILE         | acs3          |                    |     |
| -------- | -------------- | ---------------- | ------------ | ------------ | ------------- | ------------------ | --- |
|          |                |                  | Evolutionary | Model        | Specification | Via Video Tracking | 19  |
|          | microscopic    | traffic models,  | Physica      | A 360, 71-88 | (2006).       |                    |     |
[35] Weidmann, U., Transporttechnik der Fugnger. ETH-Zu¨rich, Schriftenreihe IVT-
|     | Berichte | 90, Zu¨rich (1993). |     |     |     |     |     |
| --- | -------- | ------------------- | --- | --- | --- | --- | --- |
[36] Werner, T. and Helbing, D., The social force pedestrian model applied to real life
scenarios, in Pedestrian and Evacuation Dynamics 2003, eds. Galea, E. R., (CMS
|     | Press, London, | 2003), pp. | 17-26. |     |     |     |     |
| --- | -------------- | ---------- | ------ | --- | --- | --- | --- |
[37] Willis, A.,, Kukla, R., Hine, J., and Kerridge, J., Developing the behavioural rules
25th
for an agent-based model of pedestrian movement, presented at the European
|     | Transport | Congress, Cambridge, | UK  | (2000). |     |     |     |
| --- | --------- | -------------------- | --- | ------- | --- | --- | --- |
[38] Yu,W.J.,Chen,R.,Dong,L.Y.,andDai,S.Q.,Centrifugalforcemodelforpedes-
|     | trian dynamics, | Phys. Rev. | E 72, 026112 | (2005). |     |     |     |
| --- | --------------- | ---------- | ------------ | ------- | --- | --- | --- |