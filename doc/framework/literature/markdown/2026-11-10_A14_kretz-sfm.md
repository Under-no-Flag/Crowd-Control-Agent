Some Indications on how to Calibrate the Social Force Model of
Pedestrian Dynamics
Tobias Kretz, Jochen Lohmiller, Peter Sukennik
PTV Group, Haid-und-Neu-Straße 15, D-76131 Karlsruhe, Germany
{First.Family}@ptvgroup.com
January 3, 2018
Abstract
The Social Force Model of pedestrian dynamics is formulated in a way that a) most of
its parameters do not have an immediate interpretation, b) often one single parameter has an
impact on many aspects of walking behavior and c) a certain aspect of walking behavior results
from the values of more than one parameter. This makes calibration difficult. The aim of this
paper is to give practitioners an indication of how to proceed in the calibration process. For
this by analytical transformations the parameters of the Social Force Model are related to real
properties that have a clear and immediate meaning and which are also highly relevant result
propertiesofa simulation: extent andclearancetime ofaqueue, respectivelymaximumdensity
and capacity flow. The theory for this is presented as well. As a side effect it can give a deeper
understanding of the model for everyone interested in theoretical aspects.
1 Introduction and Motivation
The Social Force Model (SFM) [1–4] is one of the most prominent examples of a model of
pedestrian dynamics. It is formulated in a way that a) most of its parameters do not have
an immediate interpretation in the sense that they cannot be measured directly, b) often one
single parameter has an impact on many aspects of walking behavior and c) a certain aspect of
walkingbehaviorresultsfromthevaluesofmorethanoneparameter. InthisregardtheSFMis
verydifferentfromanumberofcar-followingmodelsliketheWiedemannmodel[5]wherenearly
eachparameterhasanimmediateinterpretation(canbemeasureddirectly)andhasonlyalocal
effect; “local” in the sense that within the model it affects only a certain observable properties
of driving behavior, i.e. of the results.
This structure of the SFM makes calibration challenging, since when the meaning of a
parameter is abstract instead of immediate, for someone confronted with the model for the first
time, it is often unclear which are the most relevant parameters to adjust and even in which
direction a certain modification of the value of a certain parameter changes the simulation
results. Among models of pedestrian dynamics the SFM is not unique in having parameters
witharatherabstractmeaning. Thecellularautomatafloorfieldmodelsforexamplesharethat
property to a similar degree [6–8].
Compared to action-point car-following models the SFM also has an advantage: it can be
analyzed, transformed, and simplified in a rigid mathematical way allowing a deeper under-
standing of the a priori abstract parameters, which leads to the aim of this paper: to give
practitioners an indication of how to proceed in the calibration process. For this by analytical
transformations the parameters of the SFM are related to real properties that have a clear and
immediate meaning: number of pedestrians, stand still density, and capacity flow. The lat-
ter two are highly relevant since they frame the fundamental diagram and thus are important
properties in a calibration process.
1
7102
ceD
13
]hp-cos.scisyhp[
1v67200.1081:viXra

At the same time these are basic properties such that a model which reproduces these well
doesnotnecessarilyworkwellinmorecomplexsituationslikebi-directionalflowsituationswith
emergent lane formation. Thus the work done in this contribution is necessary for calibration,
but not complete. However, with regard to the numerous variants of the SFM [3, 9–16] and
to general force-based models [17, 18] the basic character of the proposed method is beneficial,
| since | it means | that | it applies | to  | most | of these | variants. |     |     |     |     |
| ----- | -------- | ---- | ---------- | --- | ---- | -------- | --------- | --- | --- | --- | --- |
The outline is as follows: in the next section we will derive the results step by step and
also document the model simplifications that lead to the results. A reader not interested in
the derivation may skip the section and continue in the “Summary of Results and Discussion”
| section, | after      | which | follows | a section |     | with examples. |     |     |     |     |     |
| -------- | ---------- | ----- | ------- | --------- | --- | -------------- | --- | --- | --- | --- | --- |
| 2        | Derivation |       | of      | Results   |     |                |     |     |     |     |     |
Our starting point is the circular specification of the SFM. It is the simplest version since inter-
pedestrianforcesdependonlyondistancebetweenpedestrians. Sinceinallstatesofthesystem
thatweuseinourreasoningrelativevelocitiesbetweenpedestriansarezero,theargumentsalso
holdfortheellipticalspecificationIIwhichinadditiontodistancealsoconsidersrelativevelocity
as determining property for the forces. Elliptical specification I, on the contrary, which takes
into account distance and the velocity of the pedestrian who exerts the force, is fundamentally
different [3].
The circular specification of the SFM – neglecting forces from walls – is defined as:
|     |     | (cid:126)v | − (cid:126)x˙ | (t) | (cid:88) |     |     | |(cid:126)xj(t)−(cid:126)xi | (t )|−Ri−Rj |     |     |
| --- | --- | ---------- | ------------- | --- | -------- | --- | --- | --------------------------- | ----------- | --- | --- |
(cid:126)x¨ (t)= 0,i i +A˜ w((cid:126)x (t),(cid:126)x (t),(cid:126)x˙ (t),λ )e− eˆ (1)
|     |     | i   |     |     | i   | i   | j i | i   | B i | ij  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
τ
|     |     |     | i   |     | j   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
with
|     |     |                             |                 |       |     |       | 1+cos(θ | ((cid:126)x (t),(cid:126)x | (t),(cid:126)x˙ (t))) |     |     |
| --- | --- | --------------------------- | --------------- | ----- | --- | ----- | ------- | -------------------------- | --------------------- | --- | --- |
|     |     |                             | (t),(cid:126)x˙ |       |     |       |         | ij i                       | j i                   |     |     |
|     |     | w((cid:126)x (t),(cid:126)x |                 | (t),λ | )=λ | +(1−λ | )       |                            |                       |     | (2) |
|     |     | i                           | j               | i     | i   | i     | i       | 2                          |                       |     |     |
where v is the desired speed of pedestrian i. A˜ > 0, B > 0, 0 ≤ λ ≤ 1, and τ > 0 are
|     | 0,i |     |     |     |     |     | i   | i   | i   | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
parametersofthemodel. R i denotesthebodyradiusofapedestrian. eˆ ij hasthedirectionfrom
pedestrian j on pedestrian i. (cid:126)x is the position of a pedestrian and dots mark time derivatives
i
(i.e. speed and acceleration). The sum runs over all – potentially infinitely many – pedestrians
in a simulation scenario. Function w() is there to suppress forces acting from behind. Within it
θ is the angle between pedestrian i’s velocity vector and the line connecting pedestrians i and
ij
j.
AbstractparametersinthesenseoftheintroductionareparticularlyA ,B ,andλ and–to
|     |     |     |     |     |     |     |     |     | i i | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
alesserdegree–τ . Thedesiredspeedv onthecontraryinthiscontributionandinaccordance
|     |     | i   |     |     |     | 0,i |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
with most publications on the SFM is viewed as a parameter that has an immediate interpreta-
tionandcanbemeasureddirectlybymeasuringthefree, unobstructedwalkingspeed, although
it is an unproven hypothesis that for pedestrians there is a situation independent desired speed
thatmatchesthefreewalkingspeed. Thereforeintheframeworkofthiscontributionweassume
that there is no freedom in choosing the value of v and count it to the empirical properties
0,i
| although |     | at the same | time | it is | a model | parameter. |     |     |     |     |     |
| -------- | --- | ----------- | ---- | ----- | ------- | ---------- | --- | --- | --- | --- | --- |
A˜,
From here on we assume that parameters B, λ, τ R, and v have identical value for all
0
pedestrians, so we omit the indices. This allows to combine A˜ and R into a new parameter:
|     |     |     |     |     |     | A=A˜e2 | R   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |        | B   |     |     |     | (3) |
It is essential to keep this parameter transformation in mind, since some implementations
A˜
of the SFM require and some A as input parameter. Put differently: if there is no 2R in
the exponent and if “distance between pedestrians” refers to surface to surface one needs to
A˜,
calculate with parameter while if it is center to center parameter A is required. In this
contribution “distance” always means center to center. We use the formulation with A for
theoretical investigation, but for all simulations As mean A˜, i.e. the 2R are “added” in the
simulation.
2

Since it is obvious which properties are time dependent, we also omit the “(t)”. Then
| equation | (1) can | be written | for | the | one-dimensional |      | case:    |        |          |     |
| -------- | ------- | ---------- | --- | --- | --------------- | ---- | -------- | ------ | -------- | --- |
|          |         |            |     |     | v               | − x˙ | (cid:88) |        | d        |     |
|          |         |            |     | x¨  | = 0             | i    | +A       | w(x ,x | ,λ)e− ij | (4) |
|          |         |            |     | i   |                 |      |          | i      | j B      |     |
τ
j
|     |     |     |     | d   | = |x | −x |    |       |     |     | (5) |
| --- | --- | --- | --- | --- | ---- | ------- | ----- | --- | --- | --- |
|     |     |     |     | ij  |      | j i     |       |     |     |     |
|     |     | w(x | ,x  | ,λ) | = λ  | if x −x | <0    |     |     | (6) |
|     |     |     | i   | j   |      | j       | i     |     |     |     |
|     |     | w(x | ,x  | ,λ) | = −1 | if x    | −x >0 |     |     | (7) |
|     |     |     | i   | j   |      | j       | i     |     |     |     |
with the additional assumption that for all pedestrians and times v ,x˙ > 0. This can be done
0
without limiting generality since we are not interested in phenomenons far from equilibrium,
| but only | investigate | a stationary |     | state | of  | the system | (strong | equilibrium). |     |     |
| -------- | ----------- | ------------ | --- | ----- | --- | ---------- | ------- | ------------- | --- | --- |
Considering only nearest neighbor interactions (one neighbor i+1 ahead and one neighbor
i−1 behind) and neglecting all other forces the sum in equation (4) is reduced:
|     |     |     |     | v − | x˙  | (cid:16) |              |     | (cid:17) |     |
| --- | --- | --- | --- | --- | --- | -------- | ------------ | --- | -------- | --- |
|     |     |     |     | 0   | i   | e−       | di, i+1 −λe− | di, | i−1      |     |
|     |     |     | x¨  | =   | −A  |          | B            |     | B        | (8) |
|     |     |     | i   | τ   |     |          |              |     |          |     |
for all pedestrians who have a leading and a following pedestrians. For the first and the last
| pedestrians | in the | line | one of | the two | terms | in brackets |     | is missing. |     |     |
| ----------- | ------ | ---- | ------ | ------- | ----- | ----------- | --- | ----------- | --- | --- |
Assume now the first pedestrian in line is waiting in front of a red traffic signal. Let us
define its position being x =0. For a finite system (i.e. there is a last pedestrian) and if λ>0
0
the distances between pedestrians grow towards the end of the queue since the last pedestrian
is not experiencing a pushing force from behind, therefore exerting a smaller force to his leader
who therefore is further away from his leader than others further down in the queue. The effect
is most pronounced toward the end of the queue, while distances vary only slightly toward the
front,particularlyifλhasavalueclosetozero,muchsmallerthan1. Weassumenowthatthere
is a long queue of Z pedestrians and we are interested in the distance L from the first to the
Nth pedestrian where N <<Z when all pedestrians are standing still and for each pedestrians
there is zero net force, i.e. the left hand side of equation (8) is zero. Because N << Z for
pedestrians in concern we only make a small mistake assuming – as if the queue was infinitely
long – that all distances between pedestrians are identical setting d=d =d :
i,i+1 i,i−1
v −x˙
|     |     |     |     |     | 0   | i −(1−λ)Ae− |     | d   |     |     |
| --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- |
|     |     |     |     | 0=  |     |             |     | B   |     | (9) |
τ
where the left side (acceleration) is zero, since we are at equilibrium. This can be solved
easily for d; and as stated we are interested in the smallest possible distance d , i.e. when
min
speed is zero:
|     |     |     |     |     | d min | =   | Bln(α) |     |     | (10) |
| --- | --- | --- | --- | --- | ----- | --- | ------ | --- | --- | ---- |
(1−λ)Aτ
|     |     |     |     |     | α   | =   |     |     |     | (11) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
v
0
with parameter combination α defined for convenience since this parameter combination will
| occur often | in the | remainder. |     |     |     |     |     |     |     |     |
| ----------- | ------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
The inverse of d is the maximum density ρ which we identify with the stand still
|     |     | min |     |     |     |     | max |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
density, i.e. theupperendpointinthefundamentaldiagram. Forthisandforabovementioned
| L results | trivially: |     |     |     |     |     |     |     |     |     |
| --------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1
|     |     |     |     | ρ   | =   |        |           |     |     | (12) |
| --- | --- | --- | --- | --- | --- | ------ | --------- | --- | --- | ---- |
|     |     |     |     | max |     | Bln(α) |           |     |     |      |
|     |     |     |     |     | L = | (N     | −1)Bln(α) |     |     | (13) |
Equation (13) connects the two properties L and N which have an immediate-non-abstract
meaning with the parameter B and parameter combination α of the SFM and give a first
indication which parameter modification has which impact on simulation results.
3

The second step is to imagine that the traffic light which before stopped pedestrians turns
green and that the queue of pedestrians discharges. At first pedestrians which cross x=0, i.e.
thestoplineofthesignal,arestillaccelerating,yetaftersometime,thefourth,orfifth,ortenth
pedestrian has already accelerated to the speed which is possible at that density. The further
| discharge | occurs | with | capacity | flow | j c at capacity |     | density | ρ c . |     |     |     |
| --------- | ------ | ---- | -------- | ---- | --------------- | --- | ------- | ----- | --- | --- | --- |
Alsoforthissituationweassumethatdistancesbetweenpedestriansareconstant. Weresolve
| equation | (9) for | x˙ and | use it | for v | in the | fundamental |     | equation: |     |     |     |
| -------- | ------- | ------ | ------ | ----- | ------ | ----------- | --- | --------- | --- | --- | --- |
i
|     |     |     |     | j(ρ) | =   | ρv(ρ) |          |          |     |     | (14) |
| --- | --- | --- | --- | ---- | --- | ----- | -------- | -------- | --- | --- | ---- |
|     |     |     |     |      |     |       | (cid:16) | (cid:17) |     |     |      |
|     |     |     |     |      |     |       | 1−αe−    | 1        |     |     |      |
|     |     |     |     |      | =   | ρv    |          | B ρ      |     |     | (15) |
0
| At capacity |     | (ρ , j | ) the first | derivative |     | of j by | ρ vanishes: |     |     |     |     |
| ----------- | --- | ------ | ----------- | ---------- | --- | ------- | ----------- | --- | --- | --- | --- |
c c
|     |     |     | δj  | (cid:18) | (cid:18) | 1   | (cid:19) | (cid:19) |     |     |     |
| --- | --- | --- | --- | -------- | -------- | --- | -------- | -------- | --- | --- | --- |
e− 1
|      |             |     | =          | v 0 1−α  |      | 1+       | B        | ρ =0, | for      | ρ=ρ c | (16) |
| ---- | ----------- | --- | ---------- | -------- | ---- | -------- | -------- | ----- | -------- | ----- | ---- |
|      |             |     | δρ         |          |      | Bρ       |          |       |          |       |      |
| Next | we multiply |     | and at the | same     | time | divide   | the last | term  | by       | e:    |      |
|      |             |     |            | (cid:18) |      | (cid:18) | (cid:19) |       | (cid:19) |       |      |
|      |             |     |            |          |      |          | 1        | e−(1+ | 1 )      |       |      |
|      |             |     | 0=v        |          | 1−αe | 1+       |          |       | B ρc     |       | (17) |
|      |             |     |            | 0        |      |          | Bρ       |       |          |       |      |
c
| which prepares |     | the equation | to  | be resolved |     | for ρ | c : |     |     |     |     |
| -------------- | --- | ------------ | --- | ----------- | --- | ----- | --- | --- | --- | --- | --- |
1
|     |     |     |     | ρ   | =−  |               |           |                  |     |     | (18) |
| --- | --- | --- | --- | --- | --- | ------------- | --------- | ---------------- | --- | --- | ---- |
|     |     |     |     |     | c   | B (cid:0) 1+W | (cid:0) − | 1 (cid:1)(cid:1) |     |     |      |
αe
where W() is the Lambert W function [19–23] which is defined as inverse of xex, i.e.
x=W(x)eW(x).
(19)
Tobeprecise: inthisworkW()alwaysreferencesthelowerrealvaluedbranchoftheLambert
W function which is denoted as W () when there is a need to distinguish different branches.
−1
The lower branch of W() is defined for all −1/e≤x<0. This is the case for the argument
−1/e/α, since equation (12) requires α > 1. All of its values are W() < −1 which is what is
| also required | in   | equation    | (18). |             |             |                  |           |     |          |     |      |
| ------------- | ---- | ----------- | ----- | ----------- | ----------- | ---------------- | --------- | --- | -------- | --- | ---- |
| Using         | this | in equation | (15)  | we get      | as capacity |                  | flow:     |     |          |     |      |
|               |      |             |       |             |             | (cid:16)         |           |     | (cid:17) |     |      |
|               |      |             |       |             | v 0         |                  | 1−αe1+W(− |     | 1 )      |     |      |
|               |      | j           | = −   |             |             |                  |           |     | α e      |     | (20) |
|               |      | c           | B     | (cid:0) 1+W | (cid:0) −   | 1 (cid:1)(cid:1) |           |     |          |     |      |
αe
|     |     |     |     |             |           | (cid:32)         |        | (cid:0)             | (cid:1)    | (cid:33) |      |
| --- | --- | --- | --- | ----------- | --------- | ---------------- | ------ | ------------------- | ---------- | -------- | ---- |
|     |     |     |     |             | v         |                  |        | W −                 | 1          |          |      |
|     |     |     | = − |             | 0         |                  | 1−(αe) |                     | α e eW(−   | 1 )      | (21) |
|     |     |     |     | (cid:0)     | (cid:0)   | (cid:1)(cid:1)   |        | (cid:0)             | (cid:1)    | α e      |      |
|     |     |     | B   | 1+W         | −         | 1                |        | W −                 | 1          |          |      |
|     |     |     |     |             | αe        |                  |        |                     | αe         |          |      |
|     |     |     |     |             |           | (cid:32)         |        |                     | 1 (cid:33) |          |      |
|     |     |     |     |             | v         |                  |        | −                   |            |          |      |
|     |     |     | = − |             | 0         |                  | 1−(αe) |                     | αe         |          | (22) |
|     |     |     |     | (cid:0)     | (cid:0)   | 1 (cid:1)(cid:1) |        | (cid:0)             | 1 (cid:1)  |          |      |
|     |     |     | B   | 1+W         | −         |                  |        | W −                 |            |          |      |
|     |     |     |     |             | αe        |                  |        |                     | αe         |          |      |
|     |     |     |     |             |           | (cid:32)         |        |                     | (cid:33)   |          |      |
|     |     |     |     |             | v 0       |                  |        | 1                   |            |          |      |
|     |     |     | = − |             |           |                  | 1+     |                     |            |          | (23) |
|     |     |     | B   | (cid:0) 1+W | (cid:0) − | 1 (cid:1)(cid:1) | W      | (cid:0) − 1 (cid:1) |            |          |      |
|     |     |     |     |             | αe        |                  |        | αe                  |            |          |      |
|     |     |     | v   | 1           |           |                  |        |                     |            |          |      |
0
|     |     |     | = − | (cid:0) | (cid:1) |     |     |     |     |     | (24) |
| --- | --- | --- | --- | ------- | ------- | --- | --- | --- | --- | --- | ---- |
|     |     |     | B   | W −     | 1       |     |     |     |     |     |      |
αe
where for the second transformation we use the defining equation (19) of the Lambert W func-
tion.
Toputitintermsofdirectlyobservableproperties: thetimeT forN consecutivepedestrians
| to cross | the stop | line | with this | results | trivially | in  |     |     |     |     |      |
| -------- | -------- | ---- | --------- | ------- | --------- | --- | --- | --- | --- | --- | ---- |
|          |          |      |           |         | (N        | −1) |     |     |     |     |      |
|          |          |      |           | T       | =         |     |     |     |     |     | (25) |
j
c
|     |     |     |     |     |       |     |     | (cid:18) | (cid:19) |     |      |
| --- | --- | --- | --- | --- | ----- | --- | --- | -------- | -------- | --- | ---- |
|     |     |     |     |     |       |     | B   | 1        |          |     |      |
|     |     |     |     |     | = −(N | −1) | W   | −        |          |     | (26) |
|     |     |     |     |     |       |     | v   | αe       |          |     |      |
0
4

Equations (12) and (24) or their repackings in terms of L and T can be combined to get an
equation without parameter B or without parameter α. For this we first define a combination
| of observable | properties: |         |           |      |       |         |     |     |      |
| ------------- | ----------- | ------- | --------- | ---- | ----- | ------- | --- | --- | ---- |
|               |             |         |           |      | j c   |         | L   |     |      |
|               |             |         |           | q := |       | =       |     |     | (27) |
|               |             |         |           |      | v ρ   |         | v T |     |      |
|               |             |         |           |      | 0 max |         | 0   |     |      |
| Then          | q can be    | written | depending | only | on α, | but not | B:  |     |      |
ln(α)
|     |     |     |     | q   | =−  |             |         |     | (28) |
| --- | --- | --- | --- | --- | --- | ----------- | ------- | --- | ---- |
|     |     |     |     |     | W   | (cid:0) − 1 | (cid:1) |     |      |
αe
| or on B, but | not | α:  |     |      |      |                 |     |              |      |
| ------------ | --- | --- | --- | ---- | ---- | --------------- | --- | ------------ | ---- |
|              |     |     | 1   | Tv 0 |      | (cid:16) −e−(1+ |     | 1 ) (cid:17) |      |
|              |     |     |     | =    | =−BW |                 |     | Bρm          | (29) |
|              |     |     | qρ  | N −1 |      |                 |     | ax           |      |
max
Therighthandsideofequation(28)hasalowerlimitof0andanupperlimitof1sinceW()
| can be approximated |     | [24] | by                      |     |     |     |     |      |      |
| ------------------- | --- | ---- | ----------------------- | --- | --- | --- | --- | ---- | ---- |
|                     |     |      | W(x)≈ln(−x)−ln(−ln(−x)) |     |     |     | for | x→0− | (30) |
and since
|     |     |     |     | (cid:34) |     |     |     | (cid:35) |     |
| --- | --- | --- | --- | -------- | --- | --- | --- | -------- | --- |
ln(α)
|     |     |     | lim | −          |               |             |                          | =1  | (31) |
| --- | --- | --- | --- | ---------- | ------------- | ----------- | ------------------------ | --- | ---- |
|     |     |     |     | ln (cid:0) | 1 (cid:1) −ln | (cid:0) −ln | (cid:0) 1 (cid:1)(cid:1) |     |      |
α→∞
|     |     |     |     |     | αe  |     | αe  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
The lower limit of 0 does not have any relevant implication, yet the upper limit of 1 implies
that under the assumptions and simplifications made in this contribution the SFM can only
| reproduce | pedestrian | system | dynamics | where: |       |     |     |     |      |
| --------- | ---------- | ------ | -------- | ------ | ----- | --- | --- | --- | ---- |
|           |            |        |          |        | q <1. |     |     |     | (32) |
It appears that this is not a relevant limitation since in [25] roughly the values v ≈ 1.25
0
| m/s, j ≈0.8 | s−1, | and ρ | ≈2.0 | m−1 were | found | such | that | q ≈0.32. |     |
| ----------- | ---- | ----- | ---- | -------- | ----- | ---- | ---- | -------- | --- |
| c           |      |       | max  |          |       |      |      |          |     |
Equations (28) and (29) can be solved for α resp. B. Both transformations include steps
which are not obviously goal directed. Therefore we will do this step by step, beginning with
| equation (28): |     |     |     |     |     |     |     |     |     |
| -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
5

ln(α)
q = − (33)
W (cid:0) − 1 (cid:1)
αe
(cid:18) (cid:19)
1 ln(α)
W − = − (34)
αe q
−
1
= −
ln(α) e−ln(
q
α)
(35)
αe q
1
=
ln(α) e−ln(
q
α)+ln(α)
(36)
e q
q−1 q−1
= ln(α)e
q−
q
1ln(α)
(37)
e q
q−1 q−1
e−q−
q
1ln(α)
= ln(α) (38)
e q
e q− e
1e−q−
q
1ln(α)
= e q− q 1ln(α) (39)
q−1
e−q− q 1ln(α)e q− e
1e−q−
q
1ln(α)
=
q−1
(40)
e e
(cid:18) (cid:19)
q−1 q−1
e−q−
q
1ln(α)
= W (41)
e e
(cid:18) (cid:19)
q−1 q−1
α−q−
q
1
= W (42)
e e
(cid:20) (cid:18) (cid:19) (cid:21) q
1−q e 1−q
α = −W − (43)
e 1−q
Now for equation (29). It can be written as
1 (cid:16) (cid:17)
= −W
−e−(1+
Bρm
1
ax
)
(44)
qBρ
max
1
− e− qBρ 1 max = −e−(1+ Bρm 1 ax ) (45)
qBρ
max
1 qρ
eBρm 1 ax − qBρ 1 max = max (46)
B e
(cid:18) (cid:19) (cid:18) (cid:19)
1 1 1 qρ 1 1
− eBρm 1 ax − qBρ 1 max = max − (47)
B ρ qρ e ρ qρ
max max max max
(cid:18) (cid:19) (cid:18) (cid:18) (cid:19)(cid:19)
1 1 1 qρ 1 1
− = W max − (48)
ρ qρ B e ρ qρ
max max max max
1−q
B = − (49)
qρ W
(cid:0) −1−q(cid:1)
max e
To finish this section we summarize the model simplifications which we had to assume to
gain the results:
1. Homogeneous population: all pedestrians have identical parameters. Microsimulations al-
lowbyconstructiontotakeaccountforaheterogeneouspopulationbyassigningeachunit
individual parameters. To allow analytical investigation we had to refrain from that. Ob-
viouslythevaluesinouranalysiswouldbetheaverageormedianvalueofanydistribution.
To test the theory simulations can be run with identical parameters for all pedestrians.
2. One-dimensional movement: reducing the dimensionality from two to one spatial dimen-
sion introduces a fixed order between pedestrians which is required for the next simplifi-
cation step of considering only nearest neighbors.
3. Only nearest neighbor interaction: the SFM originally assumed that each pedestrian in
a simulation exerts a force on any other. The reduction to nearest neighbor interactions
6

made the analytical investigation much easier, but obviously this step implies that results
cannot be exact. It may be interesting in this regard that it was found that the approach
toconsiderallotherpedestriansashavinganimpactonacertainpedestriandoesnotlead
to the most realistic speed-density relation, but that cutting forces at a certain number
or at least suppressing them with more remote neighborhood degree is beneficial [26, 27].
Thustheapproximationofnearestneighborinteractioncanalsobeinterpretedasamodel
improvement. In computer implementations of simulation models usually the number
of forces on a particular pedestrian is limited anyway to achieve reasonable computation
times,whichisanotherreasonwhythisassumptionisnotonlyasimplification,butmatches
| the | pragmatic | ways | in which | the | SFM | is actually | applied. |     |     |     |
| --- | --------- | ---- | -------- | --- | --- | ----------- | -------- | --- | --- | --- |
4. Stationary state: it was assumed that movement is in a stationary state, i.e. macroscopic
properties are stable over time. This is required by the aim of the work to relate sim-
ple macroscopic properties to model parameters. Without the system being stationary
there are no simple properties. This assumption implies that one cannot expect results to
| describe | situations |     | exactly | which | include | for example |     | an acceleration | phase. |     |
| -------- | ---------- | --- | ------- | ----- | ------- | ----------- | --- | --------------- | ------ | --- |
5. Equalspacingbetweenpedestriansinsteadofincreasingdistancestowardrearendofqueue:
this is an assumption to which one can get arbitrarily close in a simulation by enlarging
| the | size of | the system. |     |     |     |     |     |     |     |     |
| --- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
6. Byassumingthatthequeueisalongqueueweimplicitlyassumedthatthetimedelayfrom
the first pedestrians in line having to accelerate from zero speed can be neglected. Thus
our results cannot be transferred to queues consisting only a small number pedestrians.
| 3 Summary |     | of  | Results |     | and | Discussion |     |     |     |     |
| --------- | --- | --- | ------- | --- | --- | ---------- | --- | --- | --- | --- |
For N pedestrians who stand still at the front end of a much longer single-file queue in front of
asignalorservicedeskwefindintheSFMwithonlynearestneighborinteractionforthelength
L from the first to the Nth pedestrian and the time T it takes for discharge between the first
| and the Nth | pedestrian |     | crossing | a given | cross        | section |          |          |     |      |
| ----------- | ---------- | --- | -------- | ------- | ------------ | ------- | -------- | -------- | --- | ---- |
|             |            |     |          | L =     | (N −1)Bln(α) |         |          |          |     | (50) |
|             |            |     |          |         |              |         | (cid:18) | (cid:19) |     |      |
|             |            |     |          |         |              | B       |          | 1        |     |      |
|             |            |     |          | T =     | −(N          | −1)     | W −      |          |     | (51) |
|             |            |     |          |         |              | v       |          | αe       |     |      |
0
| with parameter |     | combination | α   |     |     |     |     |     |     |     |
| -------------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
(1−λ)Aτ
|     |     |     |     |     | α=  |     |     |     |     | (52) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
v 0
where it ought not be forgotten that parameter A is defined differently in different existing
| literature, | compare | equation | (3). |     |     |     |     |     |     |     |
| ----------- | ------- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- |
Intermsofmaximum(standstill)densityρ andcapacityflowj equations(50)and(51)
|     |     |     |     |     |     | max |     |     | c   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
can be rewritten
1
|     |     |     |     | ρ   | =   |     |     |     |     | (53) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
max
Bln(α)
|     |     |     |     |     |     | v   | 1   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0
|     |     |     |     |     | j c = | −     |     |     |     | (54) |
| --- | --- | --- | --- | --- | ----- | ----- | --- | --- | --- | ---- |
|     |     |     |     |     |       | B W(− | 1   | )   |     |      |
αe
| Defining       | a combination |         | of        | observable | parameters |           |     |             |       |      |
| -------------- | ------------- | ------- | --------- | ---------- | ---------- | --------- | --- | ----------- | ----- | ---- |
|                |               |         |           |            |            | j         | L   |             |       |      |
|                |               |         |           |            | q :=       | c =       |     |             |       | (55) |
|                |               |         |           |            | v          | ρ         | v T |             |       |      |
|                |               |         |           |            |            | 0 max     | 0   |             |       |      |
| it is possible | to            | rewrite | equations | (53)       | and (54)   | getting   | rid | of either α | or B: |      |
|                |               |         |           | 1          |            | (cid:16)  |     | (cid:17)    |       |      |
|                |               |         |           | =          | −ρ         | BW −e−(1+ |     | 1 )         |       | (56) |
|                |               |         |           |            | max        |           | Bρm | ax          |       |      |
q
ln(α)
|     |     |     |     | q = | − (cid:0) | (cid:1) |     |     |     | (57) |
| --- | --- | --- | --- | --- | --------- | ------- | --- | --- | --- | ---- |
|     |     |     |     |     | W −       | 1       |     |     |     |      |
αe
7

| These | can | be resolved | for | α and B, | giving   |                   |            |     |     |      |
| ----- | --- | ----------- | --- | -------- | -------- | ----------------- | ---------- | --- | --- | ---- |
|       |     |             |     |          | (cid:20) | (cid:18) (cid:19) | (cid:21) q |     |     |      |
|       |     |             |     |          |          | 1−q               | e 1−q      |     |     |      |
|       |     |             |     | α =      | −W       | −                 |            |     |     | (58) |
|       |     |             |     |          |          | e                 | 1−q        |     |     |      |
|       |     |             |     |          |          | 1 1               | 1−q        |     |     |      |
|       |     |             |     | B =      | −        |                   |            |     |     | (59) |
|       |     |             |     |          | (cid:0)  | q(cid:1)          |            |     |     |      |
|       |     |             |     |          | W −1−    | ρ                 | q          |     |     |      |
|       |     |             |     |          |          | e max             |            |     |     |      |
Note that for q it does not make a difference if j refers to the total flow and ρ to the
|     |     |     |     |     |     | c   |     |     | max |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
line density or if j c refers to the specific flow and ρ max to the two dimensional density, since
equation(55)requiresonlyanadditionalfactor“1=width/width”togetfromtheformertothe
| latter. | Thus, | in a certain | sense | parameter | q   | is independent | of the | dimension. |     |     |
| ------- | ----- | ------------ | ----- | --------- | --- | -------------- | ------ | ---------- | --- | --- |
The first hope would now be that one could measure v , ρ and j in reality, from that
|     |     |     |     |     |     |     | 0 max | c   |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
compute a q and with all these use equations (58) and (59) to compute parameters α and B.
Then simulating with α and B the same values as measured would result for ρ max and j c in
the simulation. However, with all the approximations we have done chances for success are
doubtful. We want to benefit from the results obtained from considering a 1d system also for
2d situations; and we do not seriously want to consider only the two nearest neighbors in a
2d simulation, but have at least 4, 6 or 8 pedestrians emitting a force on a certain pedestrian.
Doing so would definitely change the results presented above for 1d as well as 2d situations,
since the net value of the sum of forces will generally be larger. Thus, we cannot directly apply
these equations. However, we can hope that the tendencies which they give are preserved even
if we change fundamental properties of the system. In other words: in a calibration process the
resultsderivedabovemightallowaneducatedguessandtellinwhichdirectionparametersneed
| to be | changed | so that | the results | change | in  | a certain direction. |     |     |     |     |
| ----- | ------- | ------- | ----------- | ------ | --- | -------------------- | --- | --- | --- | --- |
Assume you already have done a simulation and you have obtained a certain ρ and a
max
certain j . You find that compared to your empirical data both – ρ as well as j – are too
|     | c   |     |     |     |     |     |     | max | c   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
large. Then looking at equations (53) and (54) things are easy: increasing the value of B will
lower the value of both result attributes, and the same is true for parameter α: larger α will
| lead | to smaller | ρ   | and smaller | j as | is shown | in appendix | A.1. |     |     |     |
| ---- | ---------- | --- | ----------- | ---- | -------- | ----------- | ---- | --- | --- | --- |
|      |            | max |             | c    |          |             |      |     |     |     |
The case when ρ as well as j both should result with larger values is just as trivial:
|       |              | max  |         |       | c   |     |     |     |     |     |
| ----- | ------------ | ---- | ------- | ----- | --- | --- | --- | --- | --- | --- |
| lower | the value(s) | of B | or α or | both. |     |     |     |     |     |     |
However, how should parameters be changed, if it is required to increase the value of ρ max ,
but reduce j ? Should the value of α be raised and the one of B be lowered or the other way
c
round? Theansweris–forthemathseeappendixA.2–thattoachieveahighervalueforρ
max
and a lower value for j the value of α needs to be reduced and the value of B raised.
c
Summarized this suggests the following procedure for calibration of the SFM:
1. Measure or define reasonable values for desired speed v , capacity flow j (or discharge
|     |     |     |     |     |     |     | 0   |     | c   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
rate T for a given number N of pedestrians), and maximum (stand still) density ρ
max
(or queue length L for the same given number N of pedestrians). There is no universally
correct value for L and T. Younger people may have different values than older ones. In
emergency egress situations one may assume to find smaller values for L as well as T than
if people are queuing and going to carry out some rather unpleasant duty. Make sure that
|     | 0<q | <1 in equation | (55). |     |     |     |     |     |     |     |
| --- | --- | -------------- | ----- | --- | --- | --- | --- | --- | --- | --- |
2. With the help of equation (59) compute a value for parameter B. The Lambert W func-
tion is implemented in numerical computing and computer algebra software like Matlab
(“lambertw(-1,x)”)[28],Mathematica(“ProductLog[-1,x]”)[29]orMaple(“lambertw(-1,
x)”) [30]. One can also find plugins for Excel for download on the web. The easiest way
to compute a few values is by using the (online) computational knowledge engine Alpha
[31]. In any case make sure that the value from the lower real valued branch (W ()) is
−1
computed.
3. With the help of equation (58) compute a value for parameter combination α. Make sure
|     | that α>1. |     |     |     |     |     |     |     |     |     |
| --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
8

4. Choosevaluesforparametersλ,τ,andA,suchthatequation(52)holds. Considerwhatis
writtenaboveandinequation(3)aboutAandA˜. Reasonableboundariesare0≤λ<0.4
(in [3] and [4] values between 0.02 and 0.2 are given as resulting from empirical studies)
and0.05≤τ ≈<2.0s. Alsoconsiderthat4v τ/B ≤1shouldholdorthatatleasttheleft
0
side is only slightly larger than 1 since otherwise a pedestrian may visibly oscillate forth
|     | and back        | when | approaching |        | another [32].  |          |           |                   |     |
| --- | --------------- | ---- | ----------- | ------ | -------------- | -------- | --------- | ----------------- | --- |
| 5.  | Do simulations, |      | evaluate    | in     | the simulation | ρ and    | j .       | And repeat        |     |
|     |                 |      |             |        |                | max      | c         |                   |     |
|     | • if both,      | ρ    | and         | j need | to be larger,  | reduce   | the value | of B and/or       | α,  |
|     |                 |      | max         | c      |                |          |           |                   |     |
|     | • if both,      | ρ    | and         | j need | to be smaller, | increase | the       | value of B and/or | α,  |
|     |                 |      | max         | c      |                |          |           |                   |     |
• ifρ needstobesmallerandj larger,reducethevalueofB andincreasethevalue
|     | max |     |     |     | c   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of α,
• ifρ needstobelargerandj smaller,increasethevalueofB andreducethevalue
|     | max |     |     |     | c   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of α,
|     | • simulate | again | and | evaluate | ρ   | and j . |     |     |     |
| --- | ---------- | ----- | --- | -------- | --- | ------- | --- | --- | --- |
|     |            |       |     |          | max | c       |     |     |     |
6. Setthevaluesofallotherparametersincaseyouareworkingwithavariantoranextension
of the SFM. For this it is typically required to include more complex scenarios in the
calibration procedure. For example the width of the distribution of desired speeds as
well as the parameter that sets the impact strength of the relative velocity in elliptical
specification II [3] (called VD or ∆t) both are most relevant in bi- or multi-directional
flowsituations,soincludescenarioswithbi-directionalandcrossingflows. Rememberthat
you are free to change the values of τ, λ, and A without spoiling the calibration, as long
|     | as the value | of  | α in equation |     | (52) is conserved. |     |     |     |     |
| --- | ------------ | --- | ------------- | --- | ------------------ | --- | --- | --- | --- |
| 4   | Verification |     | and           |     | Example            |     |     |     |     |
In this section we first check if the math presented above can be correct by trying it with a
concrete example and simulating with the same model simplifications that were assumed. In a
second step we release some of the simplifications, most importantly applying the calibration
| procedure | in a | 2d setting. |     |     |     |     |     |     |     |
| --------- | ---- | ----------- | --- | --- | --- | --- | --- | --- | --- |
We configure a simulation of pedestrian dynamics [33] as close as possible to the model sim-
plifications(apedestrian“sees”forcesonlyfromtwootherpedestrians,verynarrowdistribution
of desired speeds, circular specification of the SFM) and simulate a de facto one dimensional
situation (50 cm wide corridor) where 1,000 pedestrians first walk toward a red traffic signal,
stop there, and start moving when it turns green later. We measure the linear density of pedes-
trians as they wait in front of the red signal (number of pedestrians in a 100 m long section)
and the discharge flow after the signal turns green (number of pedestrians passing within 100
seconds,measurementbeginning100secondsafterthesignalturnsgreen). Wepretendweknow
nothing about the parameters of the SFM and use the empirical results of [25] (v ≈1.25 m/s,
0
j ≈0.8 s−1, and ρ ≈2.0 m−2) which give q =0.32 and from that with equations (58) and
| c   |     | max |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(59): α = 2.7532 and B = 0.4937 m (in the software for this purpose it is B soc,iso = 0.497 m
whereas B is irrelevant since to disable the elliptical specification II it is required to set
soc,mean
| A   | =0). |     |     |     |     |     |     |     |     |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
soc,mean
The first check is on the freedom to set the parameters τ, A and λ that make up α. The
resultsasdisplayedinTable1showthatinfacttheflow(capacity)isconstantthatthemaximum
density varies only slightly for identical values of α, such that the simulation in this aspect
| confirms | the theory |     | presented | above. |     |     |     |     |     |
| -------- | ---------- | --- | --------- | ------ | --- | --- | --- | --- | --- |
Lookingattheparticularvaluesforflowandmaximumdensityweseethattheflowmatches
exactly expectations, by that increasing confidence in above’s results further, but that the
maximum density is slightly smaller than expected. This can be (at least) due to two causes:
first,itcanbeaconsequenceofaviolationofthe(non-)oscillationcondition4v 0 τ ≤B –see[32]
–i.e. pedestriansarenotyetatrestatthetimeofmeasurement,but–forsomeoftheparameter
sets clearly, for others barely visible – still move forth and back at the time of measurement, by
9

that requiring more space. Among others this is one of the reasons to not utilize the circular
specification of the SFM alone, but to combine it with for example elliptic specification II
whichbyconstructionsuppressesoscillations. Second,oursimulationsystemisnotexactlyone-
dimensional, butitisa2dsimulationsystemartificiallyconfinedtosomethinglikea1dsystem.
Thismayhavecertain(small)effectswhichwouldbeoutofscopetobediscussedhere. Intotal
we see the results to be in accordance with the theoretical considerations presented above.
Table 1: Parameter choices and simulation results in a 1d setting. The pedestrians all had the
same length of 0.456 m and the desired speed was sharply 1.25 m/s, and in all cases B = 0.4937 m.
τ [s] A [m/s2] λ ρ [m−1] j [s−1]
Soc,Iso max c
0.4 3.390 0.1 1.71 0.8
0.2 6.780 0.1 1.91 0.8
0.15 9.041 0.1 1.92 0.8
0.4 4.359 0.3 1.82 0.8
The second test is in a 2d situation: 8,000 pedestrians walk down a 4 m wide strip. We
aim at reproducing Weidmann’s properties of pedestrian dynamics (v = 1.34 m/s, j = 1.25
0 c
(ms)−1, and ρ =5.4 m−2; implying q =0.172 and with equation (58) α=1.44). Compared
max
to other literature data this capacity flow is small and maximum density moderate. We assign
pedestriansaradiusof0.213m±10%, implyingthat5.4such(circleshaped)pedestrianscover
an area of 0.77 m2. This is near the maximum size (radius of 0.231 m) which allows to reach
the mentioned maximum density without overlapping (densest packing of spheres). This raises
the expectation that it might be difficult to reproduce the desired maximum density of 5.4 m−2
with any set of parameters.
Going from 1d to 2d first bears the difficulty how to transfer equation (59), since maximum
density in 2d has a dimension of m−2 while B needs the dimension m. We assumed – what
we believe to be the simplest assumption – that the maximum density needs to be divided by
a lane width w and the explicit ρ in equation (59) needs to be replaced by ρ /w . As
l max max l
initial guess we assume a lane width of w =0.5 m. This leads to B =1.02 m.
l
Going from 1d to 2d it is furthermore anything but sure that the properties and relations
derived above still hold. We want to test a) if as in 1d also in 2d capacity flow and maximum
density only depend on α, but not on how A, τ, λ, and v contribute to the value of α, b) if
0
equations (53) and (54) have a meaning in 2d, and c), if the calibration procedure as defined
above can in fact be carried out in a 2d setting.
Anotherquestionina2denvironmentis,howmanypedestriansshouldbetakenintoaccount
as “nearest neighbors” for the SFM. Obviously two would be too few. Assuming a near to
hexagonal(ortriangular)walkingformation1wechoosesixasnumberofinfluencingpedestrians.
The results as given in Table 2 support two conclusions: first, in 2d as in 1d ρ and j
max c
dependonlyonαandnotonitsfactors. Itwasnotclearatallthatthisfactwould“survive”the
expansionfromonetotwodimensions. Thereforethisresultisexplicitlypleasant. Second,both
ρ as well as j result much smaller than expected from the 1d theory. Obviously concerning
max c
this aspect the transgression from 1d to 2d brings a major change and with it a challenge for
future work.
Table 2: Parameter choices and simulation results in 2d setting
τ [s] A [m/s2] λ ρ [m−2] j [(ms)−1]
Soc,Iso max c
0.2 6.477 0.1 1.40 0.43
0.4 3.239 0.1 1.40 0.43
0.2 5.830 0.0 1.41 0.43
1It is reported in [34] that the sixth closest neighbor has the highest probability to walk exactly in front of a
person. This can be seen as an indication in favor of this idea.
10

The simplest way to bring the simulation results closer to the expected values is to assume
larger values for w : w =1.0 m leads to ρ =4.10 m−2 and j =1.56 (ms)−1 such that one
|     |     |     |     | l l |     |     | max |     | c   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of the result parameters (ρ ) is smaller than desired and the other one larger. This implies
max
that the best parameters A and B may neither be both smaller nor both larger than the ones
m/s2
applied at this point (A = 3.9 and B = 0.51 m). Furthermore we apply the process
and change parameters A and B following results of previous simulations as described above,
keepingthevaluesofτ andλconstant. Table3givesanoverviewofthosesimulationswherethe
resulting capacity flow is close to the desired value. It can easily be seen that indeed the value
of parameter A needs to be reduced and the value of parameter B increased to get closer to the
desired result. However, even for B →∞ the desired maximum density cannot be achieved for
|     | the | given flow | capacity. |     |     |     |     |     |     |     |
| --- | --- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- |
It may appear disappointing at first that the model parameters cannot be set such that
the desired values of result parameters are met. However, at second thought this can also be
interpreted as a positive property of the model: since the pedestrians in the simulation had a
size (radius, to be precise) which implied a maximum density (densest packing of spheres) near
the desired result for ρ one may simply require from a model that it cannot be tweaked by
max
|     | parameter | modifications |     | to  | produce | any | result | one could think | of. |     |
| --- | --------- | ------------- | --- | --- | ------- | --- | ------ | --------------- | --- | --- |
Table 3: More parameter choices and simulation results in 2d setting. For all simulations it has
| been | τ = | 0.2 s and | λ = | 0.1.    |        |          |       |         |     |            |
| ---- | --- | --------- | --- | ------- | ------ | -------- | ----- | ------- | --- | ---------- |
|      |     |           | A   |         | [m/s2] | B        | [m]   | ρ [m−2] |     | j [(ms)−1] |
|      |     |           |     | Soc,Iso |        | Soc,Iso  |       | max     |     | c          |
|      |     |           |     | 30.0    |        |          | 0.1   | 1.99    |     | 1.19       |
|      |     |           |     | 10.0    |        |          | 0.3   | 2.82    |     | 1.22       |
|      |     |           |     | 5.0     |        |          | 0.5   | 3.49    |     | 1.20       |
|      |     |           |     | 3.0     |        |          | 1.0   | 4.02    |     | 1.28       |
|      |     |           |     | 2.5     |        |          | 2.0   | 4.04    |     | 1.25       |
|      |     |           |     | 2.0     |        |          | 10.0  | 4.43    |     | 1.30       |
|      |     |           |     | 1.9     |        |          | 30.0  | 4.51    |     | 1.33       |
|      |     |           |     | 1.9     |        |          | 50.0  | 4.49    |     | 1.30       |
|      |     |           |     | 1.9     |        |          | 100.0 | 4.48    |     | 1.29       |
|      |     |           |     | 1.9     |        | 10,000.0 |       | 4.46    |     | 1.26       |
Finallywecheckedoncemorethatthisdependsonlyonαandnottheparametersitismade
of and varied the values of λ and τ as in Table 2 adjusting A such that α = 0.2566 is
soc,iso
|     | preserved. | Again   | j   | c and ρ | max remained |     | nearly | unchanged. |     |     |
| --- | ---------- | ------- | --- | ------- | ------------ | --- | ------ | ---------- | --- | --- |
|     | 5          | Summary |     | and     | Outlook      |     |        |            |     |     |
In this contribution we were able to derive two formulas that assign values to a parameter
(B) and a parameter combination (λ, τ, A) for a simplified version of the SFM using as input
only observable properties (stand still density, capacity flow, and free speed). Based on this we
proposed a calibration procedure that can be applied requiring to know neither the derivation
of the results as given in this work nor details of the SFM. We demonstrated the calibration
procedure with a concrete example. As a result of the insight into fundamentals of the Social
Force Model presented in this paper this calibration procedure is an informed procedure that
exploits the model structure for calibration as opposed to optimization schemes which work
irrespective of this. Nevertheless it may well be that a particular general optimization scheme
canbecombinedwiththeparticularinformationofthefacingworktoenhancetheperformance
|     | of an | optimization |     | (calibration) |     | process. |     |     |     |     |
| --- | ----- | ------------ | --- | ------------- | --- | -------- | --- | --- | --- | --- |
Future work may concern mainly the transgression from one to two dimensions as well as
the further calibration process. The approach presented in this work leaves freedom to choose
some of the parameters. For extended variants of the SFM with additional parameters there
11

is even more such freedom. To calibrate the values of these parameters empirical data from
| further walking | situations | (e.g. | bi-directional, |     | crossing) |     | is required. |     |
| --------------- | ---------- | ----- | --------------- | --- | --------- | --- | ------------ | --- |
6 Acknowledgments
For the preparation of this contribution we used David Pritchard’s Transportation Research
| Board template | for | LaTeX[35]. |     |     |     |     |     |     |
| -------------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
References
[1] Helbing, D. and P. Molnar, Social force model for pedestrian dynamics. Physical review E,
| Vol. 51, | No. 5, | 1995, p. | 4282. |     |     |     |     |     |
| -------- | ------ | -------- | ----- | --- | --- | --- | --- | --- |
[2] Helbing, D., I. Farkas, and T. Vicsek, Simulating dynamical features of escape panic.
| Nature, | Vol. 407, | 2000, | pp. 487–490. |     |     |     |     |     |
| ------- | --------- | ----- | ------------ | --- | --- | --- | --- | --- |
[3] Johansson,A.,D.Helbing,andP.Shukla,Specificationofthesocialforcepedestrianmodel
byevolutionaryadjustmenttovideotrackingdata.Advances in Complex Systems, Vol.10,
| No. supp02, | 2007, | pp. | 271–288. |     |     |     |     |     |
| ----------- | ----- | --- | -------- | --- | --- | --- | --- | --- |
[4] Helbing, D. and A. Johansson, Pedestrian, Crowd and Evacuation Dynamics. In Encyclo-
pedia of Complexity and Systems Science (R. Meyers, ed.), Springer New York, New York,
| NY, 2011, | pp. | 697–716. |     |     |     |     |     |     |
| --------- | --- | -------- | --- | --- | --- | --- | --- | --- |
[5] Wiedemann, R., Simulation des Strassenverkehrsflusses. Schriftenreihe des IfV, Karlsruhe,
1974.
[6] Burstedde, C., K. Klauck, A. Schadschneider, and J. Zittartz, Simulation of pedestrian
dynamics using a two-dimensional cellular automaton. Physica A: Statistical Mechanics
| and its | Applications, | Vol. | 295, | No. 3, | 2001, | pp. 507–525. |     |     |
| ------- | ------------- | ---- | ---- | ------ | ----- | ------------ | --- | --- |
[7] Nishinari, K., A. Kirchner, A. Namazi, and A. Schadschneider, Extended floor field CA
model for evacuation dynamics. IEICE Transactions on information and systems, Vol. 87,
| No. 3, | 2004, pp. | 726–732. |     |     |     |     |     |     |
| ------ | --------- | -------- | --- | --- | --- | --- | --- | --- |
[8] Kretz,T.,M.Kaufman,andM.Schreckenberg,CounterflowextensionfortheFAST-model.
| In Cellular | Automata, |     | Springer, | 2008, | pp. 555–558. |     |     |     |
| ----------- | --------- | --- | --------- | ----- | ------------ | --- | --- | --- |
[9] Yu, W., R. Chen, L. Dong, and S. Dai, Centrifugal force model for pedestrian dynamics.
| Physical | Review | E, Vol. | 72, No. | 2, 2005, | p.  | 026112. |     |     |
| -------- | ------ | ------- | ------- | -------- | --- | ------- | --- | --- |
[10] Lakoba, T., D. Kaup, and N. Finkelstein, Modifications of the Helbing-Molnar-Farkas-
Vicsek social force model for pedestrian evolution. Simulation, Vol. 81, No. 5, 2005, pp.
339–352.
[11] Yu, W.andA.Johansson,Modelingcrowdturbulencebymany-particlesimulations.Phys-
| ical review | E,  | Vol. 76, | No. 4, | 2007, p. | 046105. |     |     |     |
| ----------- | --- | -------- | ------ | -------- | ------- | --- | --- | --- |
[12] Parisi, D., M. Gilman, and H. Moldovan, A modification of the social force model can
reproduceexperimentaldataofpedestrianflowsinnormalconditions.PhysicaA:Statistical
| Mechanics | and | its Applications, |     | Vol. | 388, No. | 17, | 2009, | pp. 3600–3608. |
| --------- | --- | ----------------- | --- | ---- | -------- | --- | ----- | -------------- |
[13] Steffen, B., A modification of the social force model by foresight. In Pedestrian and Evac-
| uation | Dynamics | 2008, | Springer, | 2010, | pp. | 677–682. |     |     |
| ------ | -------- | ----- | --------- | ----- | --- | -------- | --- | --- |
[14] Zanlungo,F.,T.Ikeda,andT.Kanda,Socialforcemodelwithexplicitcollisionprediction.
| EPL (Europhysics |     | Letters), | Vol. | 93, No. | 6,  | 2011, | p. 68005. |     |
| ---------------- | --- | --------- | ---- | ------- | --- | ----- | --------- | --- |
12

[15] Ratsamee, P., Y. Mae, K. Ohara, T. Takubo, and T. Arai, Modified social force model
withfaceposeforhumancollisionavoidance.InHuman-Robot Interaction (HRI), 2012 7th
| ACM/IEEE |     | International | Conference |     | on, IEEE, | 2012, | pp. | 215–216. |
| -------- | --- | ------------- | ---------- | --- | --------- | ----- | --- | -------- |
[16] Kretz, T., J. Lohmiller, and J. Schlaich, The Social Force Model and its Relation to the
KladekFormula.In95thAnnualMeetingoftheTransportationResearchBoard,2016,#16-
1276.
[17] Chraibi, M., A. Seyfried, and A. Schadschneider, Generalized centrifugal-force model for
| pedestrian | dynamics. |     | Physical | Review | E, Vol. | 82, No. | 4, 2010, | p. 046111. |
| ---------- | --------- | --- | -------- | ------ | ------- | ------- | -------- | ---------- |
[18] Campanella,M.,ImprovingtheNomadmicroscopicwalkermodel.In12thIFACsymposium
| on transportation |     | systems, |     | Redondo | Beach, Sept. | 2009, | IFAC, | 2010. |
| ----------------- | --- | -------- | --- | ------- | ------------ | ----- | ----- | ----- |
[19] Corless, R., D. Jeffrey, and D. Knuth, A sequence of series for the Lambert W function. In
Proceedings of the 1997 international symposium on Symbolic and algebraic computation,
| ACM, | 1997, | pp. 197–204. |     |     |     |     |     |     |
| ---- | ----- | ------------ | --- | --- | --- | --- | --- | --- |
[20] Barry,D.,J.-Y.Parlange,L.Li,H.Prommer,C.Cunningham,andF.Stagnitti,Analytical
approximationsforrealvaluesoftheLambertW-function.Mathematics and Computers in
| Simulation, | Vol. | 53, | No. 1, | 2000, pp. | 95–103. |     |     |     |
| ----------- | ---- | --- | ------ | --------- | ------- | --- | --- | --- |
[21] Chapeau-Blondeau, F. and A. Monir, Numerical evaluation of the Lambert W function
and application to generation of generalized Gaussian noise with exponent 1/2. Signal
| Processing, | IEEE | Transactions |     | on, | Vol. 50, No. | 9, 2002, | pp. | 2160–2165. |
| ----------- | ---- | ------------ | --- | --- | ------------ | -------- | --- | ---------- |
[22] Scott,T.,G.Fee,andJ.Grotendorst,AsymptoticseriesofgeneralizedLambertWfunction.
ACM Communications in Computer Algebra, Vol. 47, No. 3/4, 2014, pp. 75–83.
[23] Weisstein, E., Lambert W-Function, online, from MathWorld–A Wolfram Web Resource.
http://mathworld.wolfram.com/LambertW-Function.html.
[24] Veberic, D., Having fun with Lambert W (x) function. arXiv preprint arXiv:1003.1628,
2010.
[25] Seyfried, A., B. Steffen, W. Klingsch, and M. Boltes, The fundamental diagram of pedes-
trian movement revisited. Journal of Statistical Mechanics: Theory and Experiment, Vol.
| 2005, | No. 10, | 2005, p. | P10002. |     |     |     |     |     |
| ----- | ------- | -------- | ------- | --- | --- | --- | --- | --- |
[26] Seyfried, A., B. Steffen, and T. Lippert, Basics of modelling the pedestrian flow. Physica
A: Statistical Mechanics and its Applications, Vol. 368, No. 1, 2006, pp. 232–238.
[27] Kretz,T.,J.Lohmiller,andJ.Schlaich,TheInflectionPointoftheSpeed-DensityRelation
and the Social Force Model. In Traffic and Granular Flow 2015 (V. Knoop, W. Daamen,
and S. Hoogendoorn, ed.), 2016-2017, p. 0, accepted for publication; preprint available at
http://arxiv.org/abs/1507.04935.
[28] Mathworks, MATLAB documentation, 2014, http://de.mathworks.com/help/matlab/.
[29] Wolfram, S., The mathematica book. Wolfram Media, Incorporated, 1996.
[30] Maplesoft, Maple User Manual - Maplesoft, 2014, www.maplesoft.com/view.aspx?sl=
5883.
| [31] Wolfram | Alpha, | 2016, | http://www.wolframalpha.com. |     |     |     |     |     |
| ------------ | ------ | ----- | ---------------------------- | --- | --- | --- | --- | --- |
[32] Kretz, T., On oscillations in the Social Force Model. Physica A: Statistical Mechanics and
| its Applications, |        | Vol.       | 438, 2015, | pp.     | 272–285.      |     |          |     |
| ----------------- | ------ | ---------- | ---------- | ------- | ------------- | --- | -------- | --- |
| [33] PTV          | Group, | PTV Vissim | 9          | manual, | 2016, chapter | 9,  | Viswalk. |     |
13

[34] Porzycki, J., M. Mycek, R. Luba´s, and J. Was, Pedestrian Spatial Self-organization Ac-
cording to its Nearest Neighbor Position. Transportation Research Procedia, Vol. 2, 2014,
pp. 201–206.
[35] Pritchard, D., Transportation Research Board template for LaTeX. http:
//davidpritchard.org/archives/116, 2009.
14

A Appendix
| A.1 The | function |     | −1/W(−1/(eα)) |     |     |     |     |     |
| ------- | -------- | --- | ------------- | --- | --- | --- | --- | --- |
The easiest way to gain some insight into the properties of a function is to plot it, see Figure
1. There the visual impression already suggests strongly that the first derivative by α is always
| negative. | This can | be proven | easily |        |     |             |         |     |
| --------- | -------- | --------- | ------ | ------ | --- | ----------- | ------- | --- |
|           |          | Figure    | 1:     | f(x) = | − 1 | with x from | 1 to 6. |     |
|           |          |           |        |        | W(− | 1 )         |         |     |
ex
1
|     |     |     | f(y(α)) |     | = − |     |     | (60) |
| --- | --- | --- | ------- | --- | --- | --- | --- | ---- |
W(y(α))
1
|     |     |     |     | y(α) | = − |     |     | (61) |
| --- | --- | --- | --- | ---- | --- | --- | --- | ---- |
eα
|     |     |     | df(y(α)) |     |          | 1 dW(y)dy(α) |     |      |
| --- | --- | --- | -------- | --- | -------- | ------------ | --- | ---- |
|     |     |     |          |     | =        |              |     | (62) |
|     |     |     | dα       |     | W2(y(α)) | dy           | dα  |      |
Using
|                 |       |          |     | dW(y)                      |                  | W(y)             |          |      |
| --------------- | ----- | -------- | --- | -------------------------- | ---------------- | ---------------- | -------- | ---- |
|                 |       |          |     |                            | =                |                  |          | (63) |
|                 |       |          |     | dy                         | y(1+W(y))        |                  |          |      |
| see for example | [23], | we get   |     |                            |                  |                  |          |      |
|                 |       | df(y(α)) |     |                            | 1                | W(y(α))          | 1        |      |
|                 |       |          |     | =                          |                  |                  |          | (64) |
|                 |       | dα       |     | W2(y(α))y(α)(1+W(y(α)))eα2 |                  |                  |          |      |
|                 |       |          |     |                            | 1                | 1                | 1        |      |
|                 |       |          |     | =                          | (−eα)            |                  |          | (65) |
|                 |       |          |     | W(y(α))                    |                  | (1+W(y(α)))eα2   |          |      |
|                 |       |          |     | (cid:18)                   | (cid:19)(cid:18) | (cid:19)(cid:18) | (cid:19) |      |
|                 |       |          |     |                            | 1                | 1                | 1        |      |
|                 |       |          |     | = −                        |                  |                  |          | (66) |
|                 |       |          |     |                            | α W(y(α))        | 1+W(y(α))        |          |      |
Since all three top level brackets enclose negative values for all α>1 the derivative is negative
for all α>1.
15

| A.2 | To lower | the | value |     | of ρ | and | raise | the | value | of  | j   |     |
| --- | -------- | --- | ----- | --- | ---- | --- | ----- | --- | ----- | --- | --- | --- |
|     |          |     |       |     | max  |     |       |     |       |     | c   |     |
Toanswerthequestionhowα andB needtobechangedtoachieveasmallerρ max andalarger
j we imagine that we already have the right value for ρ and want to raise the value of j
| c   |     |     |     |     |     |     |     | max |     |     |     | c   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
without changing ρ . So we have “old” parameters α and B and “new” parameters α(cid:48) and
max
| B(cid:48). Since | ρ   | should | remain | constant |     | it is required |     | that |     |     |     |     |
| ---------------- | --- | ------ | ------ | -------- | --- | -------------- | --- | ---- | --- | --- | --- | --- |
max
|     |     |     |     |     |                        | 1         |        | 1        |     |     |     |      |
| --- | --- | --- | --- | --- | ---------------------- | --------- | ------ | -------- | --- | --- | --- | ---- |
|     |     |     |     |     |                        |           | =      |          |     |     |     | (67) |
|     |     |     |     |     | B(cid:48)ln(α(cid:48)) |           | Bln(α) |          |     |     |     |      |
|     |     |     |     |     |                        | α(cid:48) |        | B        |     |     |     |      |
|     |     |     |     |     |                        |           | = αB   | (cid:48) |     |     |     | (68) |
Note that if B(cid:48) >B then α(cid:48) <α and vice versa. This allows to eliminate α(cid:48) in the new j(cid:48):
c
|     |     |     |     |             | v   |          | 1   |          |     |     |     |      |
| --- | --- | --- | --- | ----------- | --- | -------- | --- | -------- | --- | --- | --- | ---- |
|     |     |     |     | j(cid:48) = | −   | 0        |     |          |     |     |     | (69) |
|     |     |     |     | c           |     | (cid:18) |     | (cid:19) |     |     |     |      |
B
|     |     |     |     |     |     | W − | 1   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
B
eαB(cid:48)
|     |     |     |             |     | j(cid:48) |            |          | (cid:0) 1 (cid:1) |          |     |     |      |
| --- | --- | --- | ----------- | --- | --------- | ---------- | -------- | ----------------- | -------- | --- | --- | ---- |
|     |     |     |             |     |           | 1          | W        | −                 |          |     |     |      |
|     |     |     | f((cid:15)) | :=  | c         | =          |          | eα                | where    |     |     | (70) |
|     |     |     |             |     | j         | 1+(cid:15) | (cid:18) |                   | (cid:19) |     |     |      |
|     |     |     |             |     | c         |            |          | 1                 |          |     |     |      |
W −
1
eα1+(cid:15)
B(cid:48)
|     |     |     | 1+(cid:15) | :=  |     |     |     |     |     |     |     | (71) |
| --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
B
Parameter(cid:15)quantifiesthedifferencebetweenoldandnewB;if(cid:15)<0thenB(cid:48) <B,otherwise
B(cid:48)
≥B. The hands-on method to see that f((cid:15))>1 if (cid:15)<0 and f((cid:15))<1 if (cid:15)>0 is to plot f((cid:15))
for various α and thereby see that it appears to strictly monotonically decrease with growing (cid:15)
and for all α. A more mathematical approach is to compute the linear Taylor approximation of
f((cid:15)):
|     |     |     |     |     |     |     |    |     |     |     |    |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:0) (cid:1)
|     | df((cid:15)) |     | (cid:18) | 1 (cid:19)2 | W        | − 1            |              |            | 1   | l n(α)   |                |      |
| --- | ------------ | --- | -------- | ----------- | -------- | -------------- | ------------ | ---------- | --- | -------- | -------------- | ---- |
|     |              |     |          |             |          | e α            |             |            |     |          |               |      |
|     |              | =   | −        |             | (cid:18) |                | (cid:19) 1+ |            |     | (cid:18) | (cid:19)      | (72) |
|     | d(cid:15)    |     |          | 1+(cid:15)  |          |                |             | 1+(cid:15) |     |          |               |      |
|     |              |     |          |             | W        | − 1            |              |            | 1+W |          | − 1            |      |
|     |              |     |          |             |          | eα1+(cid:15) 1 |              |            |     |          | eα1+(cid:15) 1 |      |
|     |              |     | (cid:32) |             |          | (cid:33)       |              |            |     |          |                |      |
|     | df           |     |          |             | ln(α)    |                |              |            |     |          |                |      |
|     | (0)          | =   | −        | 1+          | (cid:0)  | (cid:1)        |              |            |     |          |                | (73) |
|     | d(cid:15)    |     |          | 1+W         |          | − 1            |              |            |     |          |                |      |
eα
| So we | have |     |     |     |     |          |     |     |          |     |     |     |
| ----- | ---- | --- | --- | --- | --- | -------- | --- | --- | -------- | --- | --- | --- |
|       |      |     |     |     |     | (cid:32) |     |     | (cid:33) |     |     |     |
ln(α)
|     |     |     |     | f((cid:15))≈1− |     | 1+  |     |     | (cid:15) |     |     | (74) |
| --- | --- | --- | --- | -------------- | --- | --- | --- | --- | -------- | --- | --- | ---- |
(cid:0) (cid:1)
|     |     |     |     |     |     |     | 1+W | − 1 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
eα
forsmallvaluesof(cid:15),wherethevalueinsidethetoplevelbracketsisalwayspositiveforallα>1,
| otherwise | there | would | be some | a>1 | for | which | holds |     |     |     |     |     |
| --------- | ----- | ----- | ------- | --- | --- | ----- | ----- | --- | --- | --- | --- | --- |
ln(α)
|     |     |     |     | −a  | =   |     |         |           |     |     |     | (75) |
| --- | --- | --- | --- | --- | --- | --- | ------- | --------- | --- | --- | --- | ---- |
|     |     |     |     |     |     |     | (cid:0) | 1 (cid:1) |     |     |     |      |
|     |     |     |     |     |     | 1+W | −       |           |     |     |     |      |
eα
|     |     |     |     | (cid:18) | (cid:19) |            |         |          |             |     |     |      |
| --- | --- | --- | --- | -------- | -------- | ---------- | ------- | -------- | ----------- | --- | --- | ---- |
|     |     |     |     | 1        |          | 1          |         |          |             |     |     |      |
|     |     |     | W   | −        | =        | − ln(α)−1  |         |          |             |     |     | (76) |
|     |     |     |     | eα       |          | a          |         |          |             |     |     |      |
|     |     |     |     |          | 1        | (cid:18) 1 |         | (cid:19) |             |     |     |      |
|     |     |     |     |          |          |            |         |          | e− 1ln(α)−1 |     |     |      |
|     |     |     |     | −        | =        | −          | ln(α)−1 |          | a           |     |     | (77) |
|     |     |     |     | eα       |          | a          |         |          |             |     |     |      |
|     |     |     |     | 1−1      |          | 1          |         |          |             |     |     |      |
|     |     |     |     | αa       | =        | ln(α)+1    |         |          |             |     |     | (78) |
a
which is not possible since in the last equation the left side is <1 and the right side >1 since
α>1.
16

Thus we could show that j(cid:48) < j if B(cid:48) > B (with a certain α(cid:48) < α). Coming back to the
c c
original idea of an unmodified ρ where if B(cid:48) >B it needs to be α(cid:48) <α: choose some Bˆ with
max
<Bˆ
| B <B(cid:48) | and it will obviously | be               |           |      |
| ------------ | --------------------- | ---------------- | --------- | ---- |
|              |                       | ρ (Bˆ,α(cid:48)) | > ρ (B,α) | (79) |
|              |                       | max              | max       |      |
|              |                       | j (Bˆ,α(cid:48)) | < j (B,α) | (80) |
|              |                       | c                | c         |      |
which shows that to have a chance to raise the value of ρ max and lower it for j c one needs to
| raise the | value of B and lower | it for α. |     |     |
| --------- | -------------------- | --------- | --- | --- |
17