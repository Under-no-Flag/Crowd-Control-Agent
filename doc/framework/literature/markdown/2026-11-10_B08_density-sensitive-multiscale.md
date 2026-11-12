| A generic | and              | density-sensitive |                 | method     | for multi-scale        |
| --------- | ---------------- | ----------------- | --------------- | ---------- | ---------------------- |
|           |                  | pedestrian        | dynamics        |            |                        |
|           | Daniel H.        | Biedermanna,∗,    | Jan Clevera,    | Andr´e     | Borrmanna              |
| aChair    | of Computational | Modeling          | and Simulation, | Technische | Universit¨at Mu¨nchen, |
0202 ceD 11  ]AM.sc[  1v32670.2102:viXra Arcisstrasse 21, Mu¨nchen 80333, Germany
Abstract
Microscopic approaches to the simulation of pedestrian dynamics rely on mod-
ellingthebehaviourofindividualagentsandtheirmutualinteractions. Regard-
ingthespatialresolution,microscopicsimulatorsareeitherbasedoncontinuous
(SpaceCont) or discrete (SpaceDisc) approaches. To combine the advantages
of both approaches, we propose to integrate SpaceCont and SpaceDisc into a
hybrid simulation model. Such a hybrid approach allows simulating critical re-
gionswithacontinuousspatialresolutionanduncriticaloneswithdiscretespa-
tial resolution while enabling consistent information exchange between the two
simulation models. We introduce a generic approach that provides consistent
solutions for the challenges resulting from coupling diverging time steps and
spatial resolutions. Furthermore, we present a dynamic and density-sensitive
approach to detect dense areas during the simulation run. If a critical region
is detected, the simulation model used in this area is dynamically switched to
a space-continuous one. The correctness of the hybrid model is evaluated by
comparison with a established simulator. Its superior computational efficiency
isshownbyruntimecomparisonwithastandardmicroscopicsimulation.onwith
| the simulation | results | of other, well-established |     | simulation | models. |
| -------------- | ------- | -------------------------- | --- | ---------- | ------- |
Keywords: pedestrian dynamics; transition; hybrid model; multi scale; zoom;
generic modeling;
∗Correspondingauthor.
|       |                                                                 | Tel.: +49-89-289-25060;fax: |     | +49-89-289-25051. |     |
| ----- | --------------------------------------------------------------- | --------------------------- | --- | ----------------- | --- |
| Email | address: daniel.helmut.biedermann@gmail.com(DanielH.Biedermann) |                             |     |                   |     |
Preprint submitted to Journal of LATEX Templates December 15, 2020

1. Introduction
| 1.1. The | three      | spatial scales | in pedestrian | dynamics    |            |                 |
| -------- | ---------- | -------------- | ------------- | ----------- | ---------- | --------------- |
| The      | simulation | of pedestrian  | dynamics      | is required | for a wide | range of appli- |
cations including the evacuation [1, 2] or support of crowd management during
publicevents[3]. Alargenumberofdifferentpedestriandynamicsmodelsexist.
We categorize these models into three different types according to their spatial
resolution: spatial-continuous(SpaceCont)models,spatial-discrete(SpaceDisc)
| models  | and network | models | (see Figure      | 1).              |            |            |
| ------- | ----------- | ------ | ---------------- | ---------------- | ---------- | ---------- |
| Network | approaches  |        | [4, 5] are often | based on classic | LWR-models | [6, 7]. In |
thesemodels,thesimulationscenarioisreducedtoanetworkofnodesandedges.
In consequence, these models have difficulties to simulate pedestrians in open
spacesduetotheirone-dimensionalnature. Thesemodelstreatpedestriansnot
as individual subjects, but as cumulated pedestrian densities. Network models
havelowspatialresolution, butcanbesimulatedwithlowcomputationalcosts.
Therefore, these models are sufficient to simulate large, network-like scenarios
| (e.g. street | networks). |          |             |               |     |                  |
| ------------ | ---------- | -------- | ----------- | ------------- | --- | ---------------- |
| SpaceDisc    | models     | simulate | pedestrians | as individual | and | discrete agents. |
SpaceDiscmodelsareslowerthannetworkmodels,astheycomputethebehavior
ofindividualsubjects. Thescenarioisdiscretizedbymeansofatwo-dimensional
grid. Consequently,thenumberofpossiblespatialpositionsapedestriancanoc-
cupyisartificiallyrestrictedbythetotalnumberofgridcells. Thisdiscretization
can lead to precision issues regarding the spatial resolution [8]. These models
aretypicallyimplementedbycellularautomata[9,10]. Geometriesofthegrid’s
singular cells are mainly quadratic or hexagonal [11]. However, special forms
such as triangular cells [12] exist. Each cell can be occupied by a maximum of
one person per cell [13]. The spatial resolution is limited by the size of these
grid cells.
| A spatial | resolution, |     | which is limited | by the unit | cell’s size, | is particularly |
| --------- | ----------- | --- | ---------------- | ----------- | ------------ | --------------- |
problematic if the local pedestrian density gets too high. The maximal density,
which can be simulated by SpaceDisc models is limited to ρ = 1/A, with A as
2

theareaofaunitcell. Westudiedtheusageofdifferentspatialscalesinprevious
projects[14,15,16,17,18]. Table1givesanoverviewaboutthemostusedgeo-
metricrepresentationsofpedestriansforspatial-discreteandspatial-continuous
modelsaswellasthemaximumdensitythatcanbesimulated. Higherdensities
Table 1: Geometries and maximal density values for spatial-discrete and spatial-continuous
| modelsfrom[18]. |     | SizevaluesofthetorsosarebasedonWeidmann[19]. |     |         |     |         |     |     |
| --------------- | --- | -------------------------------------------- | --- | ------- | --- | ------- | --- | --- |
|                 |     |                                              |     | Minimal |     | Maximal |     |     |
SpaceDisc
|     |            |     |         | Cell Size |       |        | Density      |     |
| --- | ---------- | --- | ------- | --------- | ----- | ------ | ------------ | --- |
|     | Triangular |     |         |           |       | √      |              |     |
|     |            |     | a =2√3r |           | 0.80m | 1 = 4  | 3 3.64ped/m2 |     |
|     | Cell Shape |     | t       |           |       | At 3a2 |              |     |
|     |            |     |         | ≈         |       |        | t ≈          |     |
Quadratic
|     |            |     | a   | =2r =0.46m |     | 1 = 1 | 4.73ped/m2 |     |
| --- | ---------- | --- | --- | ---------- | --- | ----- | ---------- | --- |
|     | Cell Shape |     | q   |            |     | Aq a2 |            |     |
|     |            |     |     |            |     |       | q ≈        |     |
|     |            |     |     | √          |     | √     |            |     |
Hexagonal
|     |            |     | a = | 2 3r | 0.27m | 1 = 2  | 3 5.46ped/m2 |     |
| --- | ---------- | --- | --- | ---- | ----- | ------ | ------------ | --- |
|     | Cell Shape |     | h   | 3 ≈  |       | Ah 9a2 | ≈            |     |
h
|     |     |     |     | Torso |     | Maximal |     |     |
| --- | --- | --- | --- | ----- | --- | ------- | --- | --- |
SpaceCont
|     |     |     |     | Size |     |     | Density |     |
| --- | --- | --- | --- | ---- | --- | --- | ------- | --- |
Circular
|     |       |     |     | r =0.23m |     | 1 = ηc | 5.46ped/m2 |     |
| --- | ----- | --- | --- | -------- | --- | ------ | ---------- | --- |
|     | Torso |     |     |          |     | Ac r2π |            |     |
≈
|     | Elliptical |     |     | a=r |     |         |             |     |
| --- | ---------- | --- | --- | --- | --- | ------- | ----------- | --- |
|     |            |     |     | 1r  |     | 1 = η e | 10.47ped/m2 |     |
|     | Torso      |     |     | b=  |     | A a ·b  | π           |     |
|     |            |     |     | 2   |     | e       | ≈           |     |
cannotberepresentedbycell-basedmodelsduetotheirrestrictedspatialresolu-
tion. However, dense crowdsare thegreatest threattothe safetyof pedestrians
(every year, about 2000 people die due to dense human crowds [20]). Conse-
| quently, | SpaceDisc | models |     | are insufficient | to  | simulate critical | situations. |     |
| -------- | --------- | ------ | --- | ---------------- | --- | ----------------- | ----------- | --- |
Additionally,thecalculationofvelocitiesforSpaceDiscmodelsisnon-trivial
due to their discretized nature. However, Bandini et al. made an approach
to overcome this issue in modeling lower velocities by yielding movements for
| multiple | time          | steps [21]. |     |           |        |                   |     |               |
| -------- | ------------- | ----------- | --- | --------- | ------ | ----------------- | --- | ------------- |
|          | Another issue | caused      | by  | SpaceDisc | models | is the simulation |     | of areas with |
cells containing small-scale objects [18]. Such objects restrict the movement
space of pedestrians in an unrealistic way, due to the limited spatial resolution
of cellular automaton. This causes the problem that objects, which are smaller
than the cell size, nevertheless occupy the total space of an entire cell. In the
SpaceCont model (and in reality), a pedestrian can cross a bottleneck (e.g. a
3

Gerberstüble
Network SpaceDis7c SpaceCont
MaAglnbeurst-uHsa-us
Stadtpfarrkirche
Schmiedberg Salvatore
Mühlstraße
ELhamufagnunt R G e K c eHh orei t lnr l s e zg a g o n ue gw nn ,a d lt
Stadttor/Blockhausturm
Venezia
Marc 2
Optik Graf Stadtcafe
F
di
i
s
g
c
u
r
r
e
e
te
1:
m
T
o
h
d
e
el
t
s
h
a
re
n
e
d
s
s
p
p
a
a
t
t
ia
ia
l
l
s
-
c
c
a
o
l
n
e
t
s
in
o
u
f
o
p
u
ed
s
e
m
st
o
r
d
ia
e
n
ls
dynamicssim
M
u
erkl
l
e
ati
Norbert-Schuster-Straße
ons: networkmodels,spatial-
narrow passage) if the passage is wider than the pedestrian’s torso. However,
the low spatial resolution of SpaceDisc models can cause situations, in which a
pedestrian cannot cross a bottleneck although the torso size is smaller than the
bottleneckitself. Thereasonforthisbehavioristheartificialdiscretizationwith
cells. If a cell contains an obstacle, the whole space of this cell is unaccessible
for a pedestrian (see Figure 2).
For these reasons, areas with high pedestrian densities or small scale ob-
stacles have to be simulated by very precise simulation models to understand
hazardoussituationsindetail. Pedestriandynamicsmodelswithcontinuousand
therefore unrestricted spatial resolution are most suitable for this task. Unfor-
tunately,ahighspatialresolutionrequiresahighcomputationaleffort. Spatial-
continuous models have higher computational costs than spatial-continuous
models due to their infinite spatial state space. A spatial state space describes
the total number of possible positions a pedestrian can take. In the case of
a SpaceDisc model, a simulated agent can occupy any position on the two-
dimensional plane, without artificial restrictions. By contrast, the spatial state
space of spatial-discrete models is restricted by the total number of grid cells.
Therefore,manycalculations(e.g. spatialinquiries)aremuchslowerforspatial-
continuous simulation models.
4
1 1 1

Figure2: Onthecontinuousspace,pedestrianspassabottleneck(leftside). Thesamenarrow
passageisnotaccessibleforapedestrianonthespatialdiscretespace(rightside).
Well-knownrepresentativesofthespatial-continuousapproacharetheSocial-
Forcemodels[22,23,24]. Themovementofpedestriansinthesemodelsisbased
on the derived forces from a global potential field. Objects in the simulation
scenario (e.g. pedestrians, walls or obstacles) have a repulsive potential, while
the current target of a pedestrian has an attracting one. The total sum of the
derived forces induces the movement of a pedestrian according to the classic
equations of movement. These models should normally use state of the art
wayfinding algorithms to have a plausible navigation behavior [25]
1.2. Hybrid modeling in pedestrian dynamics
Inthecontextofthispaper,wedefinehybridmodelingasthecombinationof
pedestrian dynamics models from different spatial scales [26], opposed to other
hybrid approaches [27]. In this manner, it is possible to simulate sub-sectors
of the scenario by different spatial resolutions. In the proposed approach, spe-
cial sections (e.g. areas with bottlenecks) are calculated by spatial-continuous
models, while less significant parts (e.g. wide and open spaces) are simulated
by spatial-discrete models. On that way, the computational effort compared to
pure spatial-continuous simulations can be reduced [28].
A number of hybrid models have been proposed before in the field of pedes-
trian dynamics. Nguyen et al. coupled a LWR-model with an agent-based
spatial-continuous model [29]. A hybrid model with three different spatial reso-
lutions was developed by Chooramun et al. [30]. Crociani et al. made a similar
approach for an urban case study [31]. Xiong et al. use transition cells between
the coupled models to carry out the transition between different scales [32].
Was and Lubas combine agent-based approaches with non-homogeneous and
asynchronous cellular automata to simulate complex scenarios [33]. The new
5

concept of Crociani et al. is a hybrid approach which tries to replace the small
scale model through an iterative search of optimal solutions [34]. Tordeux et
al. describepedestrianmovementbymeansofaggregateddensity-flowrelation-
shipsofindividualpedestrianagents. Thisisresultsinahighefficientandhigh
accurate hybrid model [35]. An overview about current approaches for hybrid
modeling in the field of pedestrian dynamics can be found by Ijaz et al. [36].
Unfortunately, many hybrid models share one common issue. They are tai-
lored for the coupling of very specific individual models and lack genericity. So
far, generic hybrid approaches are still missing in the field of pedestrian dy-
namics [36]. Researchers willing to combine two models from different scales
must develop a new hybrid coupling scheme for each specific pair of models.
For example, a research team has to develop one hybrid model for coupling the
spatial-continuous model by Helbing and Molnar [22] with the spatial-discrete
model by Blue and Adler [9]. If the spatial-discrete model is later replaced by
an alternative cellular automaton (e.g. [10]), a new coupling scheme has to
be developed, since different models have varying requirements for a successful
coupling.
However, ifweunderstandthefundamentalanduniversalconceptsoftrans-
formation conditions, we can develop a general approach, which allows to com-
bine pedestrian dynamics models from different scales. The TransiTUM ap-
proachfollowsthisideaandgeneralizesthenecessaryconditionsforthetransfor-
mation of models between different scales. Consequently, coupling of arbitrary
pedestriandynamicsmodelsispossiblewiththemethodpresentedhere[15,36].
In currently available hybrid models, some parts of a scenario can be simu-
lated by a more detailed model, while other parts are simulated in less detail.
However,ifonepartofascenarioissimulatedbyaspecificmodelitwillbecom-
putedbythismodelduringthewholesimulationrun. Thisleadstoanumberof
significant issues, since the main scope of the scenario can be time dependent.
An example for this case is the simulation of a music concert. At the begin-
ning of such an event, our main scope should be the entry, later on the areas
around the stages have a higher relevance. However, at the end of the event,
6

when people leave the concert, our scope should be on the exit areas. Without
apossibilitytoswitchdynamicallyandlocallybetweentheusedmodels, allthe
mentioned locations have to be simulated with a high resolution model. How-
ever, with a dynamic zoom approach, we are able to assign dynamically which
areas of a scenario have to be simulated in detail and which not. This leads to
| more precise | results. |     |     |     |     |     |
| ------------ | -------- | --- | --- | --- | --- | --- |
Theselectionofscopeworksautomaticallyandisbasedonthelocaldensity.
Doing so, we can ensure that all potential dangerous situations are calculated
withadetailedenoughmodel. Suchadynamiczoomapproachforhybridmod-
eling is currently unknown in the field of pedestrian dynamics. To overcome
this issue, we extended the generic TransiTUM approach by such a dynamic
zoom concept.
| 2. Generic    | transition | approach        |         |                      |            |     |
| ------------- | ---------- | --------------- | ------- | -------------------- | ---------- | --- |
| 2.1. Overview | about      | the methodology |         |                      |            |     |
| The TransiTUM |            | methodology     | aims at | fulfilling a generic | transition | ap- |
proach combined with a dynamic and density depending zoom-in. A overview
| of our methodology | is          | shown in   | Figure 3.   |                 |         |        |
| ------------------ | ----------- | ---------- | ----------- | --------------- | ------- | ------ |
| At first,          | we provided | background | information | about the three | spatial | scales |
(seeSection1.1)aswellashybridmodelinginthecontextofpedestriandynam-
| ics (see Section | 1.2). |     |     |     |     |     |
| ---------------- | ----- | --- | --- | --- | --- | --- |
InthefollowingChapter2weexplaintheproceduretotransformpedestrians
fromaspatial-discretemodeltoaspatial-continuousoneandviceversa. There-
fore, we describe the principle structure of transit areas (see Section 2.2) and
the necessary boundary conditions for our generic approach (see Section 2.3).
Different simulation models can have various simulation time step durations.
How we treat this issue is described in Section 2.4. Moreover, the interaction
between pedestrians of different scales in the shared transit areas is handled
by a virtual pedestrian approach (see Section 2.5). In Sections 2.6 and 2.7 we
7

describe the actual transformation procedure in these zones. At the end of this
chapter, we describe the limitations of our approach (see Section 2.9).
TheautomaticanddynamicZoom-Inapproachforhighdensitysituationsis
described in Chapter 3. In Section 3.1 we explain the motivation for a dynamic
transformation approach, while Section 3.2 describes a method to determine
pedestriandensitiesinanautomaticway. Sections3.3and3.4definetheactual
Zoom-In and Zoom-out approach.
Chapter 4 gives a proof of concept for the functionality of TransiTUM.
In Section 4.1 we describe the event scenario for our simulation. The used
simulation layers are explained in Section 4.2 and the procedure is executed in
the following Section 4.4. The amount of saved computational effort is given in
Section4.4. ThelastChapter5givesasummaryaswellasanoutlooktofuture
work.
2.2. The transit areas
The TransiTUM method allows the coupling of spatial-continuous and
spatial-discretesimulationmodelsbyimplementingaspatialdecompositionap-
proach. Thismeans,thatdedicatedareasofthesimulationareeithersimulated
by spatial-continuous or spatial-discrete approaches and the simulated pedes-
trians are handed over from one simulation model to the other. To allow this
hand-over, a transition both in time and in space is required. The transition
is realized within a transit area in which both simulation models are active.
Pedestrian agents that leave the zone associated to a certain simulation model
are removed from it, while agents entering a zone are newly generated. Only in
the transit area, the agents are subject to both coupled simulation models.
TransiTUM’s hybrid scenario structure is depicted in Figure 3. Each sim-
ulation model has full knowledge about all static objects of the entire scenario
(e.g. all obstacles and walls), but only knowledge about those dynamic objects
(e.g. pedestrians) which are in the area associated with their simulation model.
The transformation of a pedestrian between different spatial scales is carried
out by TransiTUM in the transit area. All SpaceCont areas are surrounded
8

Figure 3: Overview of the methodology and the different simulation areas. Multiscale sim-
ulation scenario with the spatial-continuous area (violet color), spatial-discrete area (orange
color) and the transit area (green). Exemplary pedestrians are shown as blue circles with
green,circularedges.
9

by such zones.
| Consequently, | if a pedestrian | agent | leaves the area | of its current | simulation |     |
| ------------- | --------------- | ----- | --------------- | -------------- | ---------- | --- |
model, it will enter a transit area. These zones ensure that all pedestrians who
leave the region of their current simulation model are correctly transformed
from spatial-continuous to spatial-discrete or vice versa. Each transit area has
knowledgeaboutallstaticandalldynamicsimulationobjects,whichareplaced
inside its area. Therefore, spatial-continuous and spatial-discrete pedestrians
| are simulated | simultaneously     | in the transit | areas.         |            |        |         |
| ------------- | ------------------ | -------------- | -------------- | ---------- | ------ | ------- |
| Pedestrians   | can be transformed | only           | if they are in | the region | of the | transit |
area. Consequently, this zone has to be wide enough that no dynamic simula-
tion object can cross the transit area without being transformed. The minimal
necessarywidthcanbedeterminedasfollows: Pedestriandynamicssimulations
are performed in discrete simulation time steps. For each time step, the simu-
lation calculates and updates the new positions of all pedestrians. The shorter
the time step of a simulation, the higher is its resolution in time. We have two
simulation models and therefore two different time step durations: A spatial-
discrete time step ∆t and a spatial-continuous time step ∆t . A higher
|                    | disc     |                     |         |              | cont  |     |
| ------------------ | -------- | ------------------- | ------- | ------------ | ----- | --- |
| spatial resolution | requires | a higher resolution | of time | (see Section | 2.4): |     |
|                    |          | ∆t                  | ∆t      |              |       | (1) |
|                    |          | disc ≥              | cont    |              |       |     |
Asstatedabove,wehavetoensurethatpedestrianscannotmovedirectlyfrom
the region of the current simulation model to a region of another simulation
model during one simulation time step. Otherwise, the TransiTUM model is
not able to execute the transformation process for these simulated pedestrian
agents. This means, the transit areas have to be wider than the distance any
| pedestrian | could walk during | one simulation | time step: |     |     |     |
| ---------- | ----------------- | -------------- | ---------- | --- | --- | --- |
|            |                   | w >v           | ∆t         |     |     | (2) |
|            |                   | Tr max         | disc       |     |     |     |
·
According to Weidmann [19], the maximal velocity of a pedestrian is given by
10

v = 2.16ms−1. The positions of the individual transit areas can change
max
duringthesimulationrunbytheuseofadynamiczoomapproach(seeChapter
3).
2.3. Necessary conditions for the generic transformation approach
Some general conditions have to be fulfilled by the spatial-continuous and
spatial-discretemodelstorealizeagenerictransitionbytheTransiTUM frame-
work. Spatial-continuous models are simulated on a continuous space and
spatial-discrete models on a discretized cellular grid. A specific set of simu-
lation objects is necessary to enable a successful generic combination of these
models(seeTable2). TheTransiTUM frameworkneedstoknowandinfluence
these variables and parameters for the transition procedure.
Each individual model needs an individual and discrete representation of a
pedestrian p ,p . Both models need global identification numbers i,j for their
i j
pedestrian agents p ,p . Furthermore, both models need a constant duration
i j
of simulation time steps ∆t ,∆t during the whole simulation run. Addi-
cont disc
tionally, a simulated pedestrian agent p ,p has a current velocity(cid:126)v ,(cid:126)v . These
i j i j
simulation elements have to be available in both models. Since the spatial-
discretemodelsimulatesonacellulargrid, cellsc withacellcenterposition
m,n
at (cid:126)c are mandatory. The indexes m and n describe the row and column
m,n
numbers of the cell c from cellular grid.
m,n
In the case of cells with quadratic geometries, the numbering of rows and
columns is trivial. However, in the case of hexagonal shaped cell geometries
more complex numbering methods can be necessary [37]. The position p(cid:126) of
j
a spatial-discrete pedestrian p is given by the cell center position (cid:126)c of her
j m,n
currentcellc . Forthespatial-continuousmodel,aradiusofthepedestrian’s
m,n
torsor isnecessary. Inthecaseofellipticalformedpedestrianagentgeometries,
i
the radius of the semi-major axis is used as the torso radius. The position of a
spatial-continuous pedestrian is described by the vector p(cid:126) .
i
Inadditiontothepresenceofthesesimulationelements,thefollowingaxioms
must hold to enable the generic transition approach:
11

Table 2: Overview of mandatory simulation elements for the generic coupling of spatial-
continuousandspatial-discretemodels
Elements Explanation Model Type
p ,p individual and discrete pedestrian both
i j
i,j indices for a spatial-continuous i and a both
spatial-discrete j pedestrian
∆t ,∆t constantdurationofsimulationtimesteps both
cont disc
(cid:126)v ,(cid:126)v current velocity of pedestrian p ,p both
i j i j
c cells c of a grid C, which are empty, spatial-discrete
m,n m,n
occupied by obstacles or by a pedestrian
(cid:126)c cell center position of a cell c spatial-discrete
m,n m,n
A Area of a cell c spatial-discrete
m,n m,n
p(cid:126) cellcenterpositionofthecurrentcellfrom spatial-discrete
j
pedestrian p
j
r torso radius of pedestrian p spatial-
i i
continuous
p(cid:126) current position of pedestrian p spatial-
i i
continuous
1. An upper boundary v exists for the velocities v ,v of both simulation
max i j
models.
2. All grid cells c C are convex and have the same geometric shape
m,n
∈
and size. This results in a regular and homogeneous grid.
3. A cell c can be occupied by a maximum of one pedestrian. There-
m,n
fore, the grid cell area A has to be large enough to contain a spatial-
m,n
continuous pedestrian.
4. Theconstanttimestepofthespatial-continuousmodelissmallerthanthe
spatial-discrete simulation time step: ∆t ∆t (see Table 4)
cont disc
≤
The described simulation elements and necessary axioms are normally given in
anySpaceContorSpaceDiscmodel. Consequently,TransiTUM canbeusedas
agenerictransitionframeworktocouplearbitrarypedestriandynamicsmodels.
2.4. Variable time step duration
Pedestrian dynamics models are mainly simulated in discrete and constant
simulation time steps. After each simulation time step, the positions of all
12

pedestrians are recalculated based on the underlying simulation model. Conse-
quently, the simulation time step defines the resolution of time. For example,
if a scenario, which lasts two hours, is simulated by constant simulation time
steps of one second, the simulator would have to determine the positions of all
pedestrians7200times. Ifwelowerthetimeresolutiontoasimulationtimestep
oftwoseconds, only3600calculationrunsarenecessary. Soforthecostoftime
resolution,weincreasethecomputationalefficiencyofoursimulator. Therefore,
it is importantto findthe idealmiddle coursebetweencomputational efficiency
| and accuracy | of  | the computed | results.          |     |                |            |             |
| ------------ | --- | ------------ | ----------------- | --- | -------------- | ---------- | ----------- |
| The duration |     | of one       | time step depends |     | on the spatial | resolution | of the used |
simulation model. A good example of this issue is described by Westervelt
[38]. The spatial resolution of a simulation model is qualified by the minimum
| recognizable | length | ∆x  | .   |     |     |     |     |
| ------------ | ------ | --- | --- | --- | --- | --- | --- |
res
| For example, |     | a cellular | automaton | based | on quadratic | cells with | edge size |
| ------------ | --- | ---------- | --------- | ----- | ------------ | ---------- | --------- |
a would have a recognizable length of ∆x res = a. This means, that the best
| possible | spatial | resolution | is determined | by  | the size | of the cells: |     |
| -------- | ------- | ---------- | ------------- | --- | -------- | ------------- | --- |
∆x
res
|     |     |     | ∆t= |     |     |     | (3) |
| --- | --- | --- | --- | --- | --- | --- | --- |
v
max
Thisequationiswell-knownastheCourant-Friedrichs-Lewycondition[39]. For
pedestrian dynamics simulation with SpaceDisc models, the size of a cell has
to be large enough to contain one pedestrian (see Table 1). This represents the
spatial resolution ∆x . The maximal velocity of pedestrians depends on the
res
simulated scenario (see Table 3). Additionally, this equation can be used for
SpaceContmodels. Inthiscase,thespatialresolution∆x isgivenbythesize
res
of the smallest, not ignorable object in the scenario. Ignorable means, that a
| object can | not | be passed | by a pedestrian. |     |     |     |     |
| ---------- | --- | --------- | ---------------- | --- | --- | --- | --- |
Intheory,aspatial-continuousmodelhasanindefinitelysmallspatialresolu-
tionandthereforeindefinitelyshorttimesteps. Inrealsimulators,timestepsof
spatial-continuous models are discretized and their durations have lower limits.
| Unfortunately, |     | the | current literature | does | not | suggest a minimal | necessary |
| -------------- | --- | --- | ------------------ | ---- | --- | ----------------- | --------- |
13

Table3: ScenariodependingVelocitiesaccordingtoWeidmann[19]
|     | Scenario   |         |          | Average  |             |     |
| --- | ---------- | ------- | -------- | -------- | ----------- | --- |
|     |            |         |          | Velocity | [19]        |     |
|     | Commercial | Traffic | 1.45ms−1 |          | to 1.61ms−1 |     |
|     | Commuter   | Traffic | 1.34ms−1 |          | to 1.49ms−1 |     |
|     | Shopping   | Traffic | 1.04ms−1 |          | to 1.16ms−1 |     |
|     |            |         | 0.99ms−1 |          | 1.10ms−1    |     |
|     | Public     | Event   |          |          | to          |     |
duration for time steps of spatial-continuous simulation models. Therefore, we
performed a literature review to find a minimal necessary time step duration.
We studied various pedestrian dynamics models to find this lower boundary.
The results are shown in Table 4. The lowest boundary we found were spatial-
continuous pedestrian dynamics models with a time step duration of 0.01s [23,
40, 41].
| In conclusion, | a minimal | time | step duration |     | of 0.01s | seems to be sufficient |
| -------------- | --------- | ---- | ------------- | --- | -------- | ---------------------- |
to simulate any pedestrian dynamics model. Furthermore, our study revealed
that the time step duration of spatial-discrete models is larger than the time
| step duration | of any spatial-continuous |     | approach. |      |            |                  |
| ------------- | ------------------------- | --- | --------- | ---- | ---------- | ---------------- |
| Based         | on our investigations,    | we  | conclude  | that | simulators | on heterogeneous |
scales have diverging time step durations. This issue has to be considered by
a generic transformation approach. A simulation is executed over a simulated
time interval of t [0,t ]. At the beginning of a hybrid simulation, at t=0,
|     | ∈ end |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- |
the spatial-continuous as well as the spatial-discrete model are in their start
configuration. This means, that the pedestrians are handled by both models at
exactlythesamepointintimeatt=0. However, thefollowingsimulationtime
steps of these models are simulated at different points in time as the models
| may have | diverging time | step durations. |     |     |     |     |
| -------- | -------------- | --------------- | --- | --- | --- | --- |
Unfortunately,atimely-coherenttransformationofmodelsispossibleonlyif
thepedestrians’positionsarecalculatedatthesamepointintime. Nevertheless,
the transformation process can be executed easily, if the spatial-discrete time
14

Table4: Overviewofdifferentpedestriandynamicsapproachesandtheirusedsimulationtime
stepduration
|          | Spatial-Continuous Models |               |
| -------- | ------------------------- | ------------- |
| Work     | Authors                   | Time step     |
| [41]     | Chraibi et al.            | 0.01s         |
| [23, 40] | Helbing et al.            | 0.01s         |
| [42]     | Kwak et al.               | 0.05s         |
| [43]     | Moussa¨ıd et al.          | 0.05s         |
| [44]     | Alighadr et al.           | 0.10s         |
| [45]     | Dai et al.                | 0.10s         |
| [46]     | Okazaki and Matsushita    | 0.10s         |
| [47]     | Yu et al.c                | 0.05s - 0.15s |
|          | Spatial-Discrete Models   |               |
| Work     | Authors                   | Time step     |
| [10]     | Bandini et al.            | 0.30s         |
| [48]     | KirchnerandSchadschneider | 0.30s         |
| [49]     | Bandini et al.            | 0.33s         |
| [50]     | AlGadhi and Mahmassani    | 0.36s         |
| [51]     | Chen et al.               | 0.40s         |
| [52]     | Weifeng et al.            | 0.40s         |
| [53]     | Xiong et al.              | 0.50s         |
| [54]     | Yamamoto et al.           | 0.50s         |
| [55]     | Antonini et al.           | 0.90s         |
| [9]      | Blue and Adler            | 1.00s         |
15

| step ∆t | is       | an integral | multiple |       | of the         | spatial-continuous |        | time step          | ∆t  | :    |
| ------- | -------- | ----------- | -------- | ----- | -------------- | ------------------ | ------ | ------------------ | --- | ---- |
|         | disc     |             |          |       |                |                    |        |                    |     | cont |
|         |          |             |          | k N:k | ∆t             | =∆t                |        |                    |     | (4)  |
|         |          |             | ∃        | ∈     | ·              | cont               | disc   |                    |     |      |
| In case | Equation |             | 4 holds, | the   | transformation |                    | can be | directly performed |     | af-  |
ter the calculation of a spatial-discrete ∆t and its corresponding spatial-
disc
| continuous | time | steps | k ∆t | cont . |     |     |     |     |     |     |
| ---------- | ---- | ----- | ---- | ------ | --- | --- | --- | --- | --- | --- |
·
| For | example, | the | spatial-discrete |     | time | step | ∆t  | = 1.00s | of the | Blue |
| --- | -------- | --- | ---------------- | --- | ---- | ---- | --- | ------- | ------ | ---- |
disc
and Adler model [9] is an integral multiple of the spatial-continuous time step
∆t cont =0.05s duration of the Moussa¨ıd et al. model [43]. Therefore, a trans-
formation can be easily executed after the calculation of one spatial-discrete
time step respectively twenty spatial-continuous time steps. However, an ex-
trapolation is necessary if the singular time step durations are not an integral
| multiplicity | of      | each other:   |           |                    |     |                      |       |      |               |     |
| ------------ | ------- | ------------- | --------- | ------------------ | --- | -------------------- | ----- | ---- | ------------- | --- |
|              |         |               | (cid:64)k | N:k                | ∆t  | =∆t                  |       |      |               | (5) |
|              |         |               |           |                    |     | cont                 | disc  |      |               |     |
|              |         |               |           | ∈                  | ·   |                      |       |      |               |     |
| This         | results | in a          | time      | gap between        |     | the spatial-discrete |       | time | step duration |     |
| ∆t disc and  | the     | corresponding |           | spatial-continuous |     | time                 | steps | k ∆t | cont :        |     |
·
|     |     |     | 0<∆t |      | k   | ∆t <∆t |      |     |     | (6) |
| --- | --- | --- | ---- | ---- | --- | ------ | ---- | --- | --- | --- |
|     |     |     |      | disc |     | cont   | cont |     |     |     |
− ·
| After | the | execution | of  | a number | of  | time steps, | the | time differences |     | add |
| ----- | --- | --------- | --- | -------- | --- | ----------- | --- | ---------------- | --- | --- |
uptoacompletespatial-continuoustimestep. Therefore,anadditionalspatial-
continuoustimestephastobeexecutedbetweentwospatial-discretetimesteps.
Thisvariablenumberofd n spatial-continuoussimulationtimestepsbetweentwo
spatial-discrete time steps ∆t can be determined by the following equation:
disc
|     |     |     |     | (cid:22) | (cid:23) | (cid:22) |      | (cid:23) |     |     |
| --- | --- | --- | --- | -------- | -------- | -------- | ---- | -------- | --- | --- |
|     |     |     |     | ∆t       |          |          | ∆t   |          |     |     |
|     |     |     | d = | n        | disc     | (n 1)    | disc |          |     | (7) |
n
|     |     |     |     | ∆t  | cont − | −   | ∆t cont |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | ------- | --- | --- | --- |
The running index n describes the consecutive numbering of the current time
step∆t . Betweentwotransformationprocesses,thenth spatial-discretetime
disc
16

|     | t /τ |     |     |     |     |       |     |     |     |     |
| --- | ---- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
|     | 0    | 0,1 | t 1 |     | t 2 |       | t 3 |     | t 4 |     |
|     |      | τ   | τ   | τ   | τ τ | τ 3,2 | τ   | τ τ |     |     |
|     |      | 1,1 | 1,2 | 2,1 | 2,2 | 3,1   | 4,1 | 4,2 | 4,3 |     |
{
|     |     |          |     |      | {   |     | {     | Simulationszeit |                    |     |
| --- | --- | -------- | --- | ---- | --- | --- | ----- | --------------- | ------------------ | --- |
|     |     | ∆t micro |     | ∆t   |     | ∆t  | =∆t   |                 |                    |     |
|     |     |          |     | meso |     |     | ∗n ∗3 |                 |                    |     |
|     |     |          |     |      |     |     |       |                 | p(cid:31) j (t 4 ) |     |
{
|     |     | p(cid:31) j (0) | p(cid:31) | j (t 1 )  |      |     | p(cid:31) j (t | 3 )  |      |     |
| --- | --- | --------------- | --------- | --------- | ---- | --- | -------------- | ---- | ---- | --- |
|     |     |                 |           |           |      |     |                | Cell | Size |     |
|     |     |                 |           | p(cid:31) | (t ) |     |                |      |      |     |
j 2
p(cid:31)(0)
i
noitisoP
|     |     |     |     |     |     | p(cid:31)(τ | )         |      |     |     |
| --- | --- | --- | --- | --- | --- | ----------- | --------- | ---- | --- | --- |
|     |     |     |     |     |     | i           | 3,2       |      |     |     |
|     |     |     |     |     |     |             | p(cid:31) | (t ) |     |     |
∗i 3
laitapS
Extrapolation
Figure 4: Time-space-diagram for a spatial-discrete pedestrian pj and a spatial-continuous
pedestrian pi. The time axis is discretized by the spatial-discrete time steps tn and the
| spatial-continuoustimestepsτn,l. |     |     |     | Exemplary,theextrapolationisshownforn=3. |     |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | --- |
step and the corresponding d spatial-continuous time steps have to be simu-
n
lated.
| Referring |     | to Equation |     | 6, the | timing | discrepancy | between |     | spatial-discrete |     |
| --------- | --- | ----------- | --- | ------ | ------ | ----------- | ------- | --- | ---------------- | --- |
and spatial-continuous models for the transformation process is always smaller
than ∆t . This difference can be further minimized by the use of a
SpaceCont
linear extrapolation method. For the transformation calculations only, the cur-
rent positions p(cid:126) of all spatial-continuous pedestrians p in the transit areas are
|              |     | i         |     |               |     |                    | i   |     |     |     |
| ------------ | --- | --------- | --- | ------------- | --- | ------------------ | --- | --- | --- | --- |
| extrapolated |     | according | to  | their current |     | velocity(cid:126)v | :   |     |     |     |
i
|     |     |                |           |                | (cid:18) |      | (cid:22) ∆t | (cid:23) | (cid:19) |     |
| --- | --- | -------------- | --------- | -------------- | -------- | ---- | ----------- | -------- | -------- | --- |
|     |     | p(cid:126)∗(t  |           |                |          |      | disc        |          |          |     |
|     |     | n )=p(cid:126) | i (τ n,dn | )+(cid:126)v i | n ∆t     | disc | n           | ∆t       | cont     | (8) |
|     |     | i              |           |                | · ·      | −    | ∆t          | ·        |          |     |
cont
|     |     |     |     |     | (cid:124) |     | (cid:123)(cid:122) |     | (cid:125) |     |
| --- | --- | --- | --- | --- | --------- | --- | ------------------ | --- | --------- | --- |
∆t∗ n
| This | extrapolation |     | maps | all | spatial-continuous |     | pedestrians |     | in the | transit |
| ---- | ------------- | --- | ---- | --- | ------------------ | --- | ----------- | --- | ------ | ------- |
areas on the point in time of the next spatial-discrete simulation time step.
Consequently, the transformation process can be executed at this moment in
17
1
1

| time. An exemplary |             | time-space-diagram |     | is shown | in Figure | 4.  |     |     |
| ------------------ | ----------- | ------------------ | --- | -------- | --------- | --- | --- | --- |
| 2.5. Virtual       | pedestrians |                    |     |          |           |     |     |     |
Virtualpedestrianareanecessarypreconditiontofull-fillagenerictransfor-
| mation approach  | (see | Figure | 3)       |                |         |     |              |     |
| ---------------- | ---- | ------ | -------- | -------------- | ------- | --- | ------------ | --- |
| If the TransiTUM |      | model  | is used, | no interaction | between |     | the combined |     |
individual models (SpaceDisc and SpaceCont) is necessary for the transforma-
tion process. The complete communication process is executed solely by the
TransiTUM framework. Accordingly, the simulation of the spatial-discrete
and the spatial-continuous model in the transit area is challenging. Both mod-
els are simulated simultaneously on the same area – the transit area. As the
coupledmodelsdonotinteractwitheachother,thepedestriansoftherespective
| other model | are not | considered.        |     |            |        |           |       |     |
| ----------- | ------- | ------------------ | --- | ---------- | ------ | --------- | ----- | --- |
| This means, | that    | a spatial-discrete |     | pedestrian | has no | knowledge | about | the |
existence of any spatial-continuous pedestrians and vice versa. Therefore, it
is possible that the positions of two pedestrians from different scales overlap
each other, i.e. they collide. Such unrealistic behaviour in the transit area can
be avoided by the use of virtual pedestrians. A similar approach was used by
| L¨ammel et al.      | [56]. |        |                |     |          |        |           |     |
| ------------------- | ----- | ------ | -------------- | --- | -------- | ------ | --------- | --- |
| Virtual pedestrians |       | effect | the simulation | the | same way | normal | simulated |     |
pedestrians influence each other. For example, a virtual pedestrian in a Social-
Force model has the same repulsive forces like normal simulated pedestrian.
However, virtual pedestrians do not move during the time they exist in the
simulation. Their only purpose is to prevent overlaps of pedestrians in the
transit area. Table 5 shows an overview of the differences between normal
| simulated and | virtual | pedestrians. |       |             |             |     |           |     |
| ------------- | ------- | ------------ | ----- | ----------- | ----------- | --- | --------- | --- |
| According     | to the  | execution    | order | for a given | time frame, | the | positions | of  |
thepedestriansintheSpaceDiscmodelarecalculatedbeforetheyaresimulated
with the SpaceCont model. One objective of introducing virtual pedestrians
is to avoid the collision of pedestrians during the simulation of the SpaceDisc
modelinthetransitareas. Thepositionsofallspatial-continuouspedestriansin
18

Table5: Differencesbetweennormalsimulatedandvirtualpedestrians
Normal Virtual
Pedestrian Pedestrian
Control simulation model TransiTUM model
model area &
Effective Area transit area
transit area
Locomotion dynamic object static object
the transit areas during the last executed spatial-continuous time step have to
be passed to the SpaceDisc model. All cells, which contain a spatial-continuous
pedestrian at the dth time step are occupied by virtual pedestrian and thus
n
closed for the spatial-discrete model. The cells are accessible again, after the
execution of the tth time step.
n
The inclusion of virtual pedestrians significantly increases the accuracy and
precision of a multi-scale simulation approach. However, for the use of virtual
pedestrians some additional boundary conditions have to be fulfilled for the
presented generic hybrid simulation. In particular, the following conditions
have to be met:
1. ThecombinedmodelshavetoallowtheTransiTUM frameworktocreate
virtualpedestrians,whichdonotmoveandarehandledlikestaticobjects
with the same characteristics as a normal simulated pedestrian.
2. The calculation of the SpaceDisc time step t has to be executed before
n
thecorrespondingd timestepsτ ...τ fromtheSpaceContmodelare
n n,1 n,dn
simulated.
Sincethesearepuretechnicalconditions,nearlyanypedestriandynamicsmodel
can be expanded to fulfill both. If these conditions are provided, a hybrid
simulation with virtual pedestrians can be executed.
2.6. Transformation from the SpaceCont model to the SpaceDisc model
In this section, we describe the transformation of a pedestrian p . The bi-
i
directional transformation is the elemental part of our generic transformation
approach. The transformation process itself can be executed only in the transit
19

areas (see Figure 3). The transformation process takes place after a simulation
time step ∆t is calculated. We determine which pedestrians in the transit
disc
areas have to be transformed for the next simulation time steps. This is done
by determining the propagation vector for all pedestrians located in the transit
areas:
|     |     | (cid:126)σ =(cid:126)e | v ∆t        |     | (9) |
| --- | --- | ---------------------- | ----------- | --- | --- |
|     |     | i                      | vi max disc |     |     |
· ·
(cid:126) v
The unit vector (cid:126)e vi = i describes the current walking direction of a pedes-
v i
trian p . The total term describes the maximal distance a spatial-continuous
i
| pedestrian | p is able to | walk during | the time frame of | the next time step | ∆t   |
| ---------- | ------------ | ----------- | ----------------- | ------------------ | ---- |
|            | i            |             |                   |                    | disc |
if the pedestrian keeps her current walking direction. We obtain the maximal
reachable position p(cid:126)∗ if we add the propagation vector to the current position
i
| p(cid:126) i of this | pedestrian. |     |                                     |     |      |
| -------------------- | ----------- | --- | ----------------------------------- | --- | ---- |
|                      |             |     | p(cid:126)∗ =p(cid:126) +(cid:126)σ |     | (10) |
|                      |             |     | i i i                               |     |      |
p(cid:126)∗
| The new | position | respectively | the cell containing | this position | is the |
| ------- | -------- | ------------ | ------------------- | ------------- | ------ |
i
| desired position | of the | transformed | pedestrian. |     |     |
| ---------------- | ------ | ----------- | ----------- | --- | --- |
hastobetransformedifthepropagatedpositionp(cid:126)∗islocated
Apedestrianp
|     | i   |     |     | i   |     |
| --- | --- | --- | --- | --- | --- |
outside of the transit area in the region of the SpaceDisc model. The velocity
is v of the transformed pedestrian equals the former velocity v . Due to the
| i   |     |     |     | j   |     |
| --- | --- | --- | --- | --- | --- |
convex shape of the transit areas, it is guaranteed that a pedestrian, who keeps
her walking direction can not leave the transit area during the next time step
∆t disc . Unfortunately, this approach is problematic if a pedestrian changes her
current walking direction(cid:126)e during this time frame. In this case, it is possible
vi
that the pedestrian leaves the transit area although the propagated position is
still in the region of her current transit area. For this reason, it is mandatory
toconsiderdirectionchangesinourapproach[57]. AccordingtoAntoninietal.
[55],pedestriansdonotchangetheirdirectionimmediately,butstridebystride.
They observed, that the average angle change per stride equals ω = 12.3°.
s
±
Thehumanstridelengthdependsonthepedestrian’scurrentvelocityandvaries
between0.5mforsmalland2.2mforlargevelocities[19]. ReferringtoMargaria
[58], Weidmann et al. [19] describe the relationship between the pedestrian’s
20

| Mesoscopic |     |     |     |     | Scale |     |     |     | Microscopic | Scale |
| ---------- | --- | --- | --- | --- | ----- | --- | --- | --- | ----------- | ----- |
p
1
Microscopic
|     |     |     |     |     | p   |     | Ω   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | 2   | 2   |     |     |     |
±
(cid:31)σ
1
(cid:31)σ
2
Area
Figure5: Propagationvectors(cid:126)σiandangle Ωitodescribethecircularpropagationsegments
|     | ofpedestrianpi. | Apedestriangetstransformedifherpropagationsegmentcrossestheregion |     | ±   |     |     |     |     |     |     |
| --- | --------------- | ----------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
oftheSpaceDiscmodel(yellowmarkedarea).
|     | current velocity | v and | the corresponding    |     | stride | length | d : |      |     |     |
| --- | ---------------- | ----- | -------------------- | --- | ------ | ------ | --- | ---- | --- | --- |
|     |                  | i     |                      |     |        |        | s   |      |     |     |
|     |                  |       | d (v )=0.234m+0.302m |     |        |        | v   | (11) |     |     |
|     |                  |       | s i                  |     |        | ·      | i   |      |     |     |
We can calculate the maximal possible angular change Ω i a pedestrian can
±
make during the next time step ∆t . This value depends on the maximal
disc
|     | number of | strides during | this time | frame: |            |      |     |      |     |     |
| --- | --------- | -------------- | --------- | ------ | ---------- | ---- | --- | ---- | --- | --- |
|     |           |                |           | ∆t     | v          |      |     |      |     |     |
|     |           |                | Ω         | =      | disc · i   | ω    |     | (12) |     |     |
|     |           |                |           | i      |            | s    |     |      |     |     |
|     |           |                | ±         | ±      | d s (v i ) | ·| | |     |      |     |     |
Transit
The maximal angular change is limited by Ω = π, since the whole an- Mesoscopic
|     |     |     |     |     | ±   | max | ±   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
gular space is covered by the interval [0,2π]. A maximal angular change Ω max
means that a pedestrian has done a total u-turn compared to her previous
walking direction (cid:126)e vi . The angle Ω i describes a circle segment with radius
±
(cid:126)σ around the current position p(cid:126) of the pedestrian. A pedestrian needs to
|     | i   |     |     | i   |     |     |     |     |     | Area |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
| | Area
be transformed if any part of this circle segment is located in the area of the
SpaceDisc model. Figure 5 shows an example of such circular propagation seg-
ments. Pedestrian p has to be transformed, since a part of her propagation
1
segment overlaps with the SpaceDisc area. Contrary, pedestrian p 2 will not be
transformed, since she will stay in the transit area during the next time step
|     | ∆t disc . |                |          |      |       |           |                       |     |     |     |
| --- | --------- | -------------- | -------- | ---- | ----- | --------- | --------------------- | --- | --- | --- |
|     | For the   | transformation | process, | only | these | positions | should be considered, |     |     |     |
21

which are reachable by the pedestrian. Therefore, we use the underlying grid
fromtheSpaceDiscmodeltocalculateallcells,whicharereachablebythepedes-
trian. This can be achieved in principle by flooding algorithms (see [59]).These
calculations can be quite time consuming for larger scenarios. Therefore, only
cells within the propagation segments of the pedestrians are used for this cal-
culation. On that way, the scenario size can be minimized and the flooding
| algorithm |     | can be     | used | in a fast | manner   |                    |                |     |        |
| --------- | --- | ---------- | ---- | --------- | -------- | ------------------ | -------------- | --- | ------ |
| In        | the | next step, | we   | only      | consider | spatial-continuous | transformation |     | candi- |
dates who intersect with at least one transit-empty cell c in their transit
m,n
area. A cell c m,n is transit-empty, if this cell neither contains an obstacle nor
another pedestrian. If a spatial-continuous pedestrian has exactly one transit-
empty cell, she will be transformed to this cell. If multiple transit-empty cells
exist for a pedestrian, she will be transformed to the nearest transit-empty cell.
The distance between a pedestrian p and her corresponding cell c can be
|            |     |        |          |     |                         | i                     |     | m,n |      |
| ---------- | --- | ------ | -------- | --- | ----------------------- | --------------------- | --- | --- | ---- |
| calculated |     | by the | distance | of  | their center-of-masses: |                       |     |     |      |
|            |     |        |          |     | d =                     | p(cid:126) (cid:126)c |     |     | (13) |
|            |     |        |          |     | i,m,n                   | i m,n                 |     |     |      |
|            |     |        |          |     |                         | | − |                 |     |     |      |
A transformation means, that a pedestrian p i is removed from the SpaceCont
model and transformed to the SpaceDisc model as a spatial-discrete pedestrian
| p . | The new | position | is  | the center | of  | the assigned | cell c : |     |     |
| --- | ------- | -------- | --- | ---------- | --- | ------------ | -------- | --- | --- |
| j   |         |          |     |            |     |              | m,n      |     |     |
+d(cid:126)
|     |     |     |     | p(cid:126) | j =(cid:126)c m,n | =p(cid:126) i i,m,n |     |     | (14) |
| --- | --- | --- | --- | ---------- | ----------------- | ------------------- | --- | --- | ---- |
An example for this procedure is shown in Figure 6. Pedestrian p has to
1
decide between cell c m,n and c m+1,n+1 . The pedestrian will be transformed
to cell c , due to the cell’s smaller distance d . However, p is
|     | m+1,n+1 |     |     |     |     |     | 1,m+1,n+1 |     | 2   |
| --- | ------- | --- | --- | --- | --- | --- | --------- | --- | --- |
transformed to the cell c , since this pedestrian intersects with only one
m+2,n+5
| transit-empty |       | cell.     |           |     |              |          |                  |       |     |
| ------------- | ----- | --------- | --------- | --- | ------------ | -------- | ---------------- | ----- | --- |
| A             | local | collision | detection |     | is necessary | to check | all intersecting | cells | c   |
m,n
of a pedestrian p i . In SpaceCont models, a pedestrian is typically represented
22

Mesoscopic Scale Microscopic Scale
d 1,m,n p 1
d
2,m+2,n+5
p Microscopic
d 2
1,m+1,n+1
Figure 6: Pedestrians and their corresponding transit-empty cells. The distance di,m,n be- Area
tween a pedestrian pi and a cell cm,n is shown by yellow arrows. Red marked are conflict
cellsbetweenmultiplepedestrians.
by a circular or elliptic torso with radius r and the geometry of cells are typi-
i
cally triangular, quadratic or hexagonal shaped (see Table 1). Since we follow
a generic transition approach, our method has to be conservative. Otherwise,
itwouldnotbeapplicableforarbitrarypedestrianshapesandarbitrarycellge-
ometries. Consequently, if we have elliptic shaped pedestrian torsos, we assume
these as circular torsos with a radius r equal to the size of the larger major
i
axis. Different approaches exist to solve these 2D-collision detection problems
[60, 61].
After this procedure, all remaining transformation candidates are pedestri-
ans, who intersect with non transit-empty cells. This means, these pedestrians
intersectwithcells,whichareoverlappedbymorethanonetransformationcan-
didate. It is important to note, that already occupied cells are inaccessible for
a transformation. Occupied means, that these cells contain a spatial-discrete
Transit
Mesoscopic
pedestrian,intersectwithanobstacleorintersectwithspatial-continuouspedes-
trians who are no transformation candidates.
Since the remaining transformation candidates do not have any transit-
empty cells, they have to compete with other transformation candidates. The
problem can be resolved by assigning the pedestrian with the lowest center-of-
Area
mass distance d to a cell c . If multiple pedestrians intersect with one Area
i,m.n m,n
cell, the nearest pedestrian is assigned to this cell. If a pedestrian has the low-
23

| Mesoscopic |     |     | Scale |     |     | Microscopic | Scale |
| ---------- | --- | --- | ----- | --- | --- | ----------- | ----- |
p
p
|     |     | 1   |     | 2   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | d   | d   |     |     |     |
1,m,n 2,m,n+3
Microscopic
Figure 7: Competing pedestrians and the corresponding available grid cells. The shortest
foracellcm,n
|     | distancedi,m,n | ofapedestrianpi |     | isshownbyyellowarrows. |     |     |     |
| --- | -------------- | --------------- | --- | ---------------------- | --- | --- | --- |
est center-of-mass distance to multiple cells, the pedestrian is assigned to the
nearest of these cells. This procedure can be seen in Figure 7. Pedestrian p
1
and p are the agents with the lowest distance d respectively d for
|     | 2                                                    |              |       | 1,m,n | 2,m,n+3      |     |     |
| --- | ---------------------------------------------------- | ------------ | ----- | ----- | ------------ | --- | --- |
|     | the cells c                                          | respectively | c .   |       |              |     |     |
|     |                                                      | m,n          | m,n+3 |       |              |     |     |
|     | Afterperformingthesesteps,theremayremainpedestriansp |              |       |       | thatcouldnot |     |     |
i
c
be assigned to one of the cells m,n they are intersecting with. Consequently,
Area
d
these agents have to be transforme1d,mto+ne1i,gnh+bo1uring or even more distant cells.
d
2,m+2,n+5
However, to transform such a pedestrian, we need to find all surrounding free
and therefore available cells in a distance r . The radius r is chosen in
|     |     |     |     | place place |     |     |     |
| --- | --- | --- | --- | ----------- | --- | --- | --- |
such a way, that the errors caused by the spatial transformation into a more
distant cell is not larger than the spatial error caused by not transforming the
pedestrian at all during this time step. Since the pedestrian p has a maximal
i
velocity about v max and the next transformation process takes place after a
simulation time step ∆t , the maximal spatial error caused by the missing
disc
|     | transformation | is: |       |          |      |     |     |
| --- | -------------- | --- | ----- | -------- | ---- | --- | --- |
|     |                |     | r =v  | ∆t       | (15) |     |     |
|     |                |     | place | max disc |      |     |     |
·
All free cells in a distance radius r from the pedestrian position p(cid:126) are con-
|     |     |     | place |     | i   |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- |
sideredaspossibletransformationcells. Ineachtransitarea,thepossibletrans-
formation cells are determined for all remaining spatial-continuous pedestrians
p i . The pedestrian in a transit area with the lowest number of free available
cells is assigned to her nearest free cell. Afterwards, this cell is blocked for all
other remaining pedestrians of this transit area. This procedure is repeated
until all pedestrians are assigned to a free cell. An example is shown in Figure
24
Transit
Mesoscopic
Area
Area

Mesoscopic Scale Microscopic Scale
r
place
d
d 1,m,n
2,m+2,n+5
p
1
Microscopic
Figure8: Availablegridcellsforapedestrianpiinthemaximaldistancerplace(yellowcircle)
8. Different cells are available for pedestrian p (yellow arrows). A cell can be
p i
2
closed for the transformation due to two different reasons: it can be blocked
Area
either because of an obstacle or a spatial-discrete pedestrian. It is important
to remember, that all spatial-continuous pedestrians, who were transformed in
thepreviousstepsofthewholetransformationprocesshavetobeconsideredas
spatial-discrete pedestrians located at their assigned cell positions.
In Table 1 we calculated the largest possible density for different simulation
model types. However, even at lower local densities difficulties may occur for
the generic transformation procedure. This happens if the transit area gets too
crowded. In this case, no free spaces are available for the transformation of
pedestrians. Consequently, the transformation process can not be executed. A
solutionforthisissueistheuseofadynamiczoomapproach,whichwedescribe
in Section 3.
2.7. Transformation from the SpaceDisc model to the SpaceCont model
Inthefollowing,wedescribethetransformationprocessfromspatial-discrete
to spatial-continuous. This transformation direction can be executed quite eas-
Transit
Mesoscopic
ily, since each spatial-discrete pedestrian has sufficiently enough space for the
transformation to the spatial-continuous scale. Again, only pedestrian located
in a transit area can be used for this process. At first, a propagation vector has
Area
Area
25

| Mesoscopic | Scale |     |     |     | Microscopic |     |     | Scale |
| ---------- | ----- | --- | --- | --- | ----------- | --- | --- | ----- |
Ω
|     |     | p   | 2   |     | p   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     | 2   | ±   |     | 1   |     |     |     |
(cid:31)σ
|     |     |     |     |     | 1   |     | Microscopic |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- |
(cid:31)σ
2
Figure9: Propagationvector(cid:126)σj andthesurroundingangle Ωj defineshapeandsizeofthe
|     | propagationsegment(yellowmarkedarea) |     |     |     | ±   |     |     |     |
| --- | ------------------------------------ | --- | --- | --- | --- | --- | --- | --- |
Area
to be calculated:
|     |     |     | (cid:126)σ =(cid:126)e | v ∆t |      |     | (16) |     |
| --- | --- | --- | ---------------------- | ---- | ---- | --- | ---- | --- |
|     |     |     | j vj                   | max  | disc |     |      |     |
· ·
Furthermore, the same definition of the surrounding angle Ω j can be used for
±
the specification of the corresponding propagation segment of a spatial-discrete
|     | pedestrian p | j : |     |     |     |     |     |     |
| --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
∆t v
|     |     |     | Ω = | disc · j   | ω    |     | (17) |     |
| --- | --- | --- | --- | ---------- | ---- | --- | ---- | --- |
|     |     |     | j   |            | s    |     |      |     |
|     |     |     | ± ± | d s (v j ) | ·| | |     |      |     |
Figure 9 shows an exemplary use of the propagation segment. Pedestrian’s p 1
segment intersects with a spatial-continuous area and therefore this pedestrian
has to be transformed to the SpaceCont model. The propagation segment of
Transit Mesoscopic
pedestrian p contains the transit area only. Consequently, this pedestrian will
2
not be transformed.
|     | This process | describes | the transformation | of  | a low-resolution | pedestrian | p j |     |
| --- | ------------ | --------- | ------------------ | --- | ---------------- | ---------- | --- | --- |
to a high resolution pedestrian p . A spatial-discrete pedestrian p is always
|     |     |     | i   |     |     | j   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
located on a cell c m,n . If no spatial-continuous pedestrian p i is placed inside Area Area
this cell c , p can be transformed to on the center position of her current
|     | m,n | j   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
cell:
|     |                |                                                    | p(cid:126) j =(cid:126)c | m,n =p(cid:126) i |     |     | (18) |     |
| --- | -------------- | -------------------------------------------------- | ------------------------ | ----------------- | --- | --- | ---- | --- |
|     | Thevelocityisv | ofthetransformedpedestrianequalstheformervelocityv |                          |                   |     |     |      |     |
|     |                | j                                                  |                          |                   |     |     | i    |     |
(seeSection2.8). Ifvirtualpedestriansareusedforthetransitareas(seeSection
2.5), the cell of a spatial-discrete pedestrian can not intersect with any other
26

obstacle or pedestrian. Consequently, the pedestrian p can be transformed to
j
| the SpaceCont      | model          | on  | the center    |     | position of      | this cell.  |             |     |
| ------------------ | -------------- | --- | ------------- | --- | ---------------- | ----------- | ----------- | --- |
| 2.8. Velocity      | Transformation |     |               |     |                  |             |             |     |
| The transformation |                |     | of velocities |     | from transformed | pedestrians | is executed |     |
via the parameter interface (see Table 2). Every time step the TransiTUM
framework receives the current velocities of all pedestrians from its SpaceDisc
and SpaceCont models. If a pedestrian is transformed to a new model, the
former velocity is given via this interface to the new model. Afterwards, it is
| up the model | itself    | how    | it uses      | the velocity | information. |                    |              |     |
| ------------ | --------- | ------ | ------------ | ------------ | ------------ | ------------------ | ------------ | --- |
| In the       | interface | itself | the velocity |              | is saved     | as a float number. | In SpaceCont |     |
models the velocity in the interface can be used directly most of the time, since
these models normally use float numbers. However, SpaceCont models have a
limited spatial resolution. Therefore, the velocity has to be scaled down. Since
the pedestrians of SpaceDisc models move cell wise, the numerical velocity has
| to be translated | to  | cells | per time | step:    |           |               |     |      |
| ---------------- | --- | ----- | -------- | -------- | --------- | ------------- | --- | ---- |
|                  |     |       | number   | of cells | cell size |               |     |      |
|                  |     |       |          |          | ·         | =(cid:126)v i |     | (19) |
∆t
disc
| Since | in SpaceDisc | models |     | the pedestrian |     | can be only moved | by a | discrete |
| ----- | ------------ | ------ | --- | -------------- | --- | ----------------- | ---- | -------- |
number of cells, the velocity can not be exactly transformed from SpaceCont
to SpaceDisc. The way this is dealt with depends on the underlying model
and has to be implemented in the interface between SpaceDisc model and the
| TransiTUM        | framework. |             |     |            |                 |             |        |     |
| ---------------- | ---------- | ----------- | --- | ---------- | --------------- | ----------- | ------ | --- |
| 2.9. Limitations | of         | the generic |     | transition |                 |             |        |     |
| The TransiTUM    |            | framework   |     | is         | a comprehensive | and capable | method | to  |
couple arbitrary pedestrian dynamics models. However, due to its generic ap-
proach some limitations exist. Since both pedestrian dynamics models run in-
dependently from each other, one major concern is the overlapping of spatial-
continuous and spatial-discrete pedestrians in the transit area. However, the
use of virtual pedestrians (see Section 2.5) in the transit area solves this issue.
27

Another issue is the transformation of model individual attributes, e.g. group
behavior [43]. Since such attributes are quite model specific, they can not be
transferred in a generic approach. Consequently, such information gets lost
during the transformation process. Furthermore, inaccuracies can occur in the
transit area. If pedestrians are placed on new positions during the transforma-
tionprocess,theintrinsicsimulationmodelisdisturbedbythesetransformation
artifacts. Therefore, results from the transit areas should be considered with
particular caution. Nevertheless, the largest concern of a generic transition ap-
proach are very high pedestrian densities in a transit area. If the pedestrian
density gets too high, it is possible that a pedestrian cannot be transformed
although she could leave the transit area during the next spatial-discrete time
step. Consequently, it is not possible to execute the corresponding transforma-
tion.
| However,     | a dynamic Zoom-In | approach         | can be used  | to solve         | this problem, |     |
| ------------ | ----------------- | ---------------- | ------------ | ---------------- | ------------- | --- |
| since this   | method prevents   | the transit area | from getting | too overcrowded. |               |     |
| 3. Dynamic   | Zoom-In approach  |                  |              |                  |               |     |
| 3.1. Dynamic | transformation    | scenarios        |              |                  |               |     |
ThedynamicZoom-Inapproachextendsourgenerictransitionbyadynamic
component toconsider time-dependentchanges of pedestrian densitiesduring a
| simulation | (see Figure 3).          |     |               |            |          |      |
| ---------- | ------------------------ | --- | ------------- | ---------- | -------- | ---- |
| Regions    | with critical situations | can | change during | the timely | progress | of a |
simulation. Thus, an automatic detection of regions with potentially dangerous
densitiesisnecessary. Agoodexampleisthesimulationofamusicfestivalwith
an entrance area, two side-stages and one main stage (see Figure 10). At the
beginning of the event, all visitors are flooding in through the entrance area.
Consequently, this area is the most sensitive region and has to be simulated in
detail. During the pre-program, the opening acts play on the two side-stages.
Most of the visitors have entered the event site and will stay next to one of
these stages to enjoy the music. Therefore, the entrance area has lost relevance
28

Simulated Time
EntranceArea Side-Stages MainStage
Figure10: TimelyprocedureoftheZoom-Inapproachforafestivalscenario
and can now be simulated by the less computational costly SpaceDisc model.
In exchange, the side-stages have to be calculated by the SpaceCont model due
to the increasing local densities in these areas. After some time, the main act
starts and attracts the visitors’ attention. So the crowd flow moves from the
side-stages to the main stage. From this moment on, the main stage has to be
simulated in full detail, while the side-stages can be calculated by a SpaceDisc
model. Suchdynamicswitchesenabletheoptimaluseofavailablecomputational
resources.
3.2. Density determination
The determination of densities in the field of pedestrian dynamics is a com-
plexprocessandwaswell-studiedindifferentresearchprojects(e.g. [62,63,64]).
Themainissuetocalculatedensitydistributionsofpedestriansistheirsize. The
size of a pedestrian ( 1m) is typically the same magnitude as the spatial res-
≈
olution we would like to observe ( 1m). Therefore, a standard static method
≈
like counting pedestrians on an observed area will suffer from ”large data scat-
ter” [62] due to the low number of pedestrians on such an area. Thus, it is
difficult to obtain locally a smooth density distribution. Different methods ex-
ist to solve this issue [64]. The most common one is the Voronoi-method [63].
The Voronoi-method assigns to each pedestrian in the observed areaa Voronoi-
cell. This Voronoi-cell contains all points which are closer to the position of a
29

pedestrianp thantoanyotherpedestrian. Thisgivesamuchsmootherdensity
i
| distribution | than with  | the | standard | static | calculation | method.   |          |           |
| ------------ | ---------- | --- | -------- | ------ | ----------- | --------- | -------- | --------- |
| Another      | well-known |     | approach | is the | so called   | XT-method | [64, 65, | 66]. This |
method counts the number of pedestrians per grid cells over a given time inter-
val. The density per cell is calculated by the averaged number of pedestrians,
who visited this cell during the considered period of time ∆T. For each cell,
the pedestrians are weighted by their length of stay. Consequently, the time
c
dependent density ρ m,n (t) for a cell m,n can be determined by the following
| equation | (based on | [64]     | and applied | to     | discrete | simulation | time steps): |      |
| -------- | --------- | -------- | ----------- | ------ | -------- | ---------- | ------------ | ---- |
|          |           | (cid:80) | k           | (t) ∆t | +        | (cid:80) k | (t) ∆t       |      |
|          |           |          | i i,cm,n    |        | cont     | j j,cm,n   | disc         |      |
|          | ρ (t)=    |          |             | ·      |          |            | ·            | (20) |
|          | m,n       |          |             |        | A        | ∆T         |              |      |
m,n
·
| A pedestrian | is  | only | counted | if her | position | p(cid:126) i respectively | p(cid:126) j is part | of the |
| ------------ | --- | ---- | ------- | ------ | -------- | ------------------------- | -------------------- | ------ |
cell’s area A . Parameter k represents the number of spatial-discrete
|     | m,n |     |     | j,cm,n |     |     |     |     |
| --- | --- | --- | --- | ------ | --- | --- | --- | --- |
time steps that the pedestrian was located inside of cell c m,n during the mea-
| sured time | frame ∆T: |     |     |     |     |     |     |     |
| ---------- | --------- | --- | --- | --- | --- | --- | --- | --- |
N
(cid:88)
|     |     |     | k      | (t)= | δ      | (t ) |     | (21) |
| --- | --- | --- | ------ | ---- | ------ | ---- | --- | ---- |
|     |     |     | j,cm,n |      | j,cm,n | n    |     |      |
n=M
This sum iterates over all spatial-discrete time steps t , which are part of the
n
measured time interval [t ∆T,t]. Consequently, the boundary indexes are
−
| (cid:108) | (cid:109) |     | (cid:106) | (cid:107) |            |       |           |      |
| --------- | --------- | --- | --------- | --------- | ---------- | ----- | --------- | ---- |
| M =       | t−∆T and  | N = | t         | . The     | cell-based | Dirac | measure δ | (t ) |
j,cm,n n
|     | ∆tdisc |     | ∆tdisc |     |     |     |     |     |
| --- | ------ | --- | ------ | --- | --- | --- | --- | --- |
equals one if the pedestrian is part of the cell c at the time step t and zero
|              |       |     |     |     |     | m,n | n   |     |
| ------------ | ----- | --- | --- | --- | --- | --- | --- | --- |
| in any other | case: |     |     |     |     |     |     |     |

|     |     |     |     | 0, | p(cid:126) | (t ) / c |     |      |
| --- | --- | --- | --- | ---- | ---------- | -------- | --- | ---- |
|     |     |     |     |      | j          | n m,n    |     |      |
|     |     | δ   | (t  | )=   |            | ∈        |     | (22) |
j,cm,n n
|     |     |     |     | 1, |              | c          |     |     |
| --- | --- | --- | --- | ---- | ------------ | ---------- | --- | --- |
|     |     |     |     |      | p(cid:126) j | (t n ) m,n |     |     |
∈
Theparameterk i,cm,n (t)forthenumberofspatial-continuoustimestepscanbe
30

| calculated | in a similar | way:   |      |          |          |     |     |     |      |
| ---------- | ------------ | ------ | ---- | -------- | -------- | --- | --- | --- | ---- |
|            |              |        |      | N+1      | L↑       |     |     |     |      |
|            |              |        |      | (cid:88) | (cid:88) |     |     |     |      |
|            |              | k      | (t)= |          | δ        | (τ  | )   |     | (23) |
|            |              | i,cm,n |      |          | i,cm,n   | n,l |     |     |      |
n=Ml=L↓
The indexes for the first sum iterate from the spatial-discrete time step before
themeasuredinterval[t ∆T,t]startstothespatial-discretetimestepafterthis
−
|     |     |     |     |     |     |     |     | (cid:106) | (cid:107) |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- |
t−∆T
interval ends. Consequently, the boundary indexes are defined as =
∆tdisc
(cid:108) (cid:109)
| M 1 | and t  | = N | + 1. | Our indexes |     | L and | L for the | second | sum |
| --- | ------ | --- | ---- | ----------- | --- | ----- | --------- | ------ | --- |
|     | ∆tdisc |     |      |             |     | ↓     | ↑         |        |     |
−
ensure that only spatial-continuous time steps are considered, which are part
of the measured time interval. Therefore, the starting index L ↓ is given by the
| following | equation: |                   |     |                |           |      |     |     |      |
| --------- | --------- | ----------------- | --- | -------------- | --------- | ---- | --- | --- | ---- |
|           |           |  (cid:108)(t−∆T) |     |                | (cid:109) |      |     |     |      |
|           |           |                 |     | − τ M − 1,dM−1 |           |      |     |     |      |
|           |           |                   |     |                | ,         | t ∆T | t n |     |      |
|           |           |                   | ∆   | t c on t       |           | −    | ≥   |     |      |
|           | L         | ↓ =               |     |                |           |      |     |     | (24) |
|           |           |                 |     |                | 1,        | t ∆T | <t  |     |      |
n
−
| The ending | index L | for the | second | sum | is defined | as: |     |     |     |
| ---------- | ------- | ------- | ------ | --- | ---------- | --- | --- | --- | --- |
↑
|     |     |     |    | (cid:106) | (cid:107) |         |     |     |      |
| --- | --- | --- | --- | --------- | --------- | ------- | --- | --- | ---- |
|     |     |     | d | τN        | − t       |         |     |     |      |
|     |     |     | n   | +         | 2 ,1      | , t t n |     |     |      |
|     |     |     |     | − ∆ tc    | o n t     | ≤       |     |     |      |
|     |     | L ↑ | =   |           |           |         |     |     | (25) |
|     |     |     |   |           | d ,       | t>t     |     |     |      |
|     |     |     |     |           | n         | n       |     |     |      |
Since we have a dynamic problem, the XT-method is more sufficient than the
classicVoronoiapproach. Consequently,weusetheXT-methodtocalculatethe
| local densities | for our         | Zoom-In   | approach.  |      |           |        |              |       |       |
| --------------- | --------------- | --------- | ---------- | ---- | --------- | ------ | ------------ | ----- | ----- |
| 3.3. Dynamic    | Zoom-In:        | Switching |            | from | SpaceDisc | to the | SpaceCont    | model |       |
| Based           | on the measured |           | densities, | we   | determine | the    | areas, which | have  | to be |
switched from the SpaceDisc model to the spatial-continuous one. To this end,
we have to introduce a parameter ρ , which describes the maximal tolerable
thr
density value before a SpaceCont simulation is necessary. SpaceDisc models
have intrinsically restricted maximal densities according to their cell geome-
tries. An overview of the limited maximal density for different cell geometries
31

was described in Table 1. However, the walking behavior of pedestrians is af-
fectedalreadybysignificantlylowerdensities. AccordingtoWeidmann[19],the
1.5ped/m2.
velocity of a pedestrian is halved at a local density of Therefore,
we recommend ρ = 1.5ped/m2 as a limit for the maximal tolerable density
thr
for the use of SpaceDisc models. Furthermore, we need to define an influence
radius R. If a cell is chosen as the center for a spatial-continuous circular area,
allcellswithadistancesmallerthanRarepartofitsinfluencesphere. Thesize
| of R can | be described |     | by the | following | equation: |          |     |     |      |
| -------- | ------------ | --- | ------ | --------- | --------- | -------- | --- | --- | ---- |
|          |              |     | R      | r         | =∆t       | v        |     |     | (26) |
|          |              |     |        | place     |           | disc max |     |     |      |
|          |              |     |        | ≤         |           | ·        |     |     |      |
ThisdefinitionisreasonableforSpaceDiscmodels,sincethisvaluedescribesthe
maximal distance a spatial-discrete pedestrian can move during her next time
step.
| After    | the definition |       | of these   | parameters, |       | we are        | able       | to define       | the Zoom-In |
| -------- | -------------- | ----- | ---------- | ----------- | ----- | ------------- | ---------- | --------------- | ----------- |
| checking | procedure,     | which | determines |             | areas | with critical |            | high densities: |             |
| 1. All   | cells c        | are   | ordered    | according   |       | to their      | XT-density | during          | the last    |
m,n
| measuring |     | interval | [t  | ∆t,t]. |     |     |     |     |     |
| --------- | --- | -------- | --- | ------ | --- | --- | --- | --- | --- |
−
| 2. The | cell c∗  | with           | the largest |      | XT-density | ρ∗ is  | identified. |         |            |
| ------ | -------- | -------------- | ----------- | ---- | ---------- | ------ | ----------- | ------- | ---------- |
| 3. A   | possible | transformation |             | area | is found,  | if the | cells       | density | ρ∗ extends |
m,n
| the | density | threshold |     |     |     |     |     |     |      |
| --- | ------- | --------- | --- | --- | --- | --- | --- | --- | ---- |
|     |         |           |     |     | ρ∗  | ρ   |     |     | (27) |
thr
≥
| Allcellsc    |           |               |     |               | (cid:126)c∗ |                                           |       |         |         |
| ------------ | --------- | ------------- | --- | ------------- | ----------- | ----------------------------------------- | ----- | ------- | ------- |
| 4.           | m,n       | inadistanceof |     |               |             | (cid:126)c m,n Rareinthesphereofinfluence |       |         |         |
|              |           |               |     |               | | −         | |≤                                        |       |         |         |
| from         | c∗. These | cells         | are | removed       | from        | the order                                 | in    | Step 1. |         |
| 5. Beginning |           | at Step       | 2,  | the procedure |             | is repeated                               | until | the new | maximal |
| density      | falls     | below         | the | threshold:    |             |                                           |       |         |         |
ρ∗
|     |     |     |     |     |     | <ρ  |     |     | (28) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
thr
After the Zoom-In checking procedure, we have identified a set of cells, which
are possible Zoom-In candidates Z = c∗ ρ∗ ρ . In the next step, we
|     |     |     |     |     | φ   | { | ≥ | thr } |     |     |
| --- | --- | --- | --- | --- | --- | ----- | ----- | --- | --- |
32

calculate the surrounding local density to determine the necessary size of the
spatial-continuousarea. Foreachcandidatec∗onlycellswithinagivenmaximal
distance of k R are considered for the local density ρ loc . This can be described
·
| by the Heaviside |     | step | function | (x): |     |     |     |     |     |
| ---------------- | --- | ---- | -------- | ---- | --- | --- | --- | --- | --- |
H

|     |     |     |     |     |     |  0, | x<0 |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- |
d
|     |     |     | (x)= | max | x,0 | =    |     |     | (29) |
| --- | --- | --- | ---- | --- | --- | ---- | --- | --- | ---- |
|     |     | H   | dx   |     | { } |      |     |     |      |
|     |     |     |      |     |     |  1, | x 0 |     |      |
≥
Furthermore, all cells which contain obstacles are excluded from our calcula-
| tions, since | these | cells | can not | contain | any | pedestrians: |     |     |     |
| ------------ | ----- | ----- | ------- | ------- | --- | ------------ | --- | --- | --- |

0,
|     |     |     |      |      | obstacle | c m,n |     |     |      |
| --- | --- | --- | ---- | ---- | -------- | ----- | --- | --- | ---- |
|     |     |     | δ∗   |      |          | ∈     |     |     |      |
|     |     |     | cm,n | =    |          |       |     |     | (30) |
|     |     |     |      | 1, | obstacle | / c   |     |     |      |
m,n
∈
Consequently, a selection function can be defined to determine if a cell c is
m,n
| obstacle | free and | within | the | maximal | distance | k R: |     |     |     |
| -------- | -------- | ------ | --- | ------- | -------- | ---- | --- | --- | --- |
·
|     |     | α(c | ,(cid:126)c∗,k)= |     | (k R | (cid:126)c∗ (cid:126)c | ) δ∗ |     | (31) |
| --- | --- | --- | ---------------- | --- | ---- | ---------------------- | ---- | --- | ---- |
|     |     |     | m,n              |     |      | m,n                    | cm,n |     |      |
|     |     |     |                  | H   | ·    | −| −                   | | ·  |     |      |
((cid:126)c∗,t,k)
| Basedontheselectionfunction,theaveragetimedependinglocaldensityρ |     |               |     |     |     |     |     |     | loc |
| ---------------------------------------------------------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- |
| of the cell                                                      | c∗  | is calculated | by: |     |     |     |     |     |     |
(cid:80)
|     |     |     |                    |     | ρ        | (t) α(c             | ,(cid:126)c∗,k) |     |      |
| --- | --- | --- | ------------------ | --- | -------- | ------------------- | --------------- | --- | ---- |
|     |     |     | ((cid:126)c∗,t,k)= |     | m, n m,n | m ,                 | n               |     |      |
|     |     | ρ   |                    |     | (cid:80) | ·                   |                 |     | (32) |
|     |     | loc |                    |     |          | α(c ,(cid:126) c∗ , | k)              |     |      |
|     |     |     |                    |     | m,n      | m,n                 |                 |     |      |
We use the following procedure to determine the necessary size of the spatial-
| continuous | area:     |     |      |      |             |            |       |            |      |
| ---------- | --------- | --- | ---- | ---- | ----------- | ---------- | ----- | ---------- | ---- |
| 1. The     | candidate |     | c∗ Z | with | the largest | XT-density | ρ∗ is | identified | with |
|            |           |     | ∈ φ  |      |             |            |       |            |      |
k =1.
| 2. All | cells   | c∗      | Z in the            | spatial-continuous |               | zone                           | of c∗ ((cid:126)c∗ | (cid:126)c∗ | k R)   |
| ------ | ------- | ------- | ------------------- | ------------------ | ------------- | ------------------------------ | ------------------ | ----------- | ------ |
|        |         | #       | φ                   |                    |               |                                |                    | #|          |        |
|        |         | ∈       |                     |                    |               |                                | |                  | −           | ≤ ·    |
| are    | removed | as      | possible            | candidates         |               | for further spatial-continuous |                    |             | zones. |
| 3. The | local   | density | ρ ((cid:126)c∗,t,k) |                    | is calculated | for c∗.                        |                    |             |        |
loc
((cid:126)c∗,t,k)
| 4. If | the local | density | extends | the | density | threshold | (ρ loc |     | ρ thr ), k |
| ----- | --------- | ------- | ------- | --- | ------- | --------- | ------ | --- | ---------- |
≥
33

| Mesoscopic | Scale | Microscopic |     |     | Scale |     |     |     |     |     |     |
| ---------- | ----- | ----------- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
Microscopic
Area
(cid:31)s
p2 CoM
p1
R
}}
}}R
}R
|     |     |     | Figure11:    | Circularshapedspatial-continuousareadeterminedbytheZoom-Inapproach |        |         |     |               |          |         |     |
| --- | --- | --- | ------------ | ------------------------------------------------------------------ | ------ | ------- | --- | ------------- | -------- | ------- | --- |
|     |     |     | is increased |                                                                    | by one | (k k+1) | and | the procedure | repeated | by Step | 2.  |
→
|     |     |     | 5. The | algorithm | stops | by k =k | and | starts with | Step 1 | for the | next c∗. |
| --- | --- | --- | ------ | --------- | ----- | ------- | --- | ----------- | ------ | ------- | -------- |
max
Afterthealgorithmterminated,weneedtodefinethecenter(cid:126)s CoM ofthespatial-
continuous zone. The most dense region has to be as close as possible to the
spatial-continuous center. Therefore, the position of the densities’ center-of-
|     |     |     | mass should | be used    | as                 | the center of | this    | spatial-continuous | area:                      |     |      |
| --- | --- | --- | ----------- | ---------- | ------------------ | ------------- | ------- | ------------------ | -------------------------- | --- | ---- |
|     |     |     |             |            |                    | (cid:80)      | ρ (t)   | α(c                | ,(cid:126)c∗,k) (cid:126)c |     |      |
|     |     |     |             |            |                    | m ,n          | m, n    | m , n              | m,n                        |     |      |
|     |     |     |             | (cid:126)s | ((cid:126)c∗,t,k)= |               |         | ·                  | ·                          |     | (33) |
|     |     |     |             | CoM        |                    | (cid:80)      | ρ       | ( t) α ( c         | ,(cid:126)c∗, k)           |     |      |
|     |     |     |             |            |                    |               | m,n m,n |                    | m,n                        |     |      |
·
Thespatial-continuousareaforacandidatec∗
hasacircularshapewithradius
k R and a center at (cid:126)s . Figure 11 shows an exemplary spatial-continuous
CoM
·
|     |     |     | zoom area | with radius | k   | R=3R. |     |     |     |     |     |
| --- | --- | --- | --------- | ----------- | --- | ----- | --- | --- | --- | --- | --- |
·
Inthenextstep,allspatial-discretepedestrianswithinthedeterminedspatial-
continuousareahavetobetransformedtotheSpaceContmodel. Thisprocedure
followstheprocessdescribedatSection2.7withthedifferencethatallpedestri-
ans p in this area are transformed according to their current position p(cid:126) . This
|     |     |     | j   |     |     |     |     |     |     |     | j   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
means that no propagated position calculations are necessary. Furthermore,
the spatial-continuous area has to be surrounded by a transit area with width
|     |     |     | w >v   | ∆t  | (see | Section 2.2). |     |     |     |     |     |
| --- | --- | --- | ------ | --- | ---- | ------------- | --- | --- | --- | --- | --- |
|     |     |     | Tr max | ·   | disc |               |     |     |     |     |     |
34

3.4. DynamicZoom-Out: SwitchingfromtheSpaceContmodeltotheSpaceDisc
model
| The Zoom-Out | procedure |     | is necessary |     | to  | save computational |     | time. | If an |
| ------------ | --------- | --- | ------------ | --- | --- | ------------------ | --- | ----- | ----- |
area gets less crowded during the simulation run, it is possible to change the
underlying model from SpaceCont to SpaceDisc. This process works similar to
the Zoom-In approach described in the previous Section 3.3. We determine the
current local density for a spatial-continuous area starting at the outer ring.
The local density ρ ((cid:126)s ,t,k) for the kth ring of the spatial-continuous zone
◦ CoM
| can be calculated    | as: |               |       |     |               |      |       |     |      |
| -------------------- | --- | ------------- | ----- | --- | ------------- | ---- | ----- | --- | ---- |
|                      |     | ρ ((cid:126)s | ,t,k) | k2  | ρ ((cid:126)s | ,t,k | 1) (k | 1)2 |      |
| ρ ((cid:126)s ,t,k)= |     | ◦ CoM         |       | · − | ◦             | CoM  | − ·   | −   | (34) |
| ◦ CoM                |     |               |       | k2  |               | 1)2  |       |     |      |
(k
− −
Each spatial-continuous area with its center at(cid:126)s and its radius k R has to
|                       |          |                    |             |                 |               | CoM        |                   |         | ·      |
| --------------------- | -------- | ------------------ | ----------- | --------------- | ------------- | ---------- | ----------------- | ------- | ------ |
| undergo the following |          | procedure:         |             |                 |               |            |                   |         |        |
| 1. The average        | density  | ρ                  | ((cid:126)s | ,t,k)           | is calculated |            | for all           | cells c | in the |
|                       |          |                    | ◦ CoM       |                 |               |            |                   |         | m,n    |
| outer ring            | of the   | spatial-continuous |             |                 | area:         |            |                   |         |        |
|                       |          | (k                 | 1) R        | (cid:126)s      |               | (cid:126)c | k R               |         | (35)   |
|                       |          |                    |             | CoM             |               | m,n        |                   |         |        |
|                       |          |                    | − ·         | ≤|              | −             | |≤         | ·                 |         |        |
| 2. The algorithm      |          | stops,             | if the      | average         | density       | ρ          | ((cid:126)s ,t,k) | extends | the    |
|                       |          |                    |             |                 |               |            | ◦ CoM             |         |        |
| threshold             | density, | since              | the         | density         | is            | too high   | to switch         | back    | to the |
| SpaceDisc             | model:   |                    |             |                 |               |            |                   |         |        |
|                       |          |                    | ρ ◦         | ((cid:126)s CoM | ,t,k)         | ρ thr      |                   |         | (36)   |
≥
| 3. Ifparameterkisnotsmallerthantwo(k |     |     |     |     |     | 2),thisparametergetslowered |     |     |     |
| ------------------------------------ | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
≥
| byone(k | k   | 1),whichmeansthatthenextsmallerringisinvestigated. |     |     |     |     |     |     |     |
| ------- | --- | -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
→ −
| The procedure |     | is repeated | at  | Step | 1.  |     |     |     |     |
| ------------- | --- | ----------- | --- | ---- | --- | --- | --- | --- | --- |
The remaining size of the spatial-continuous area is given by the remaining size
of k. If parameter k was decreased to zero (k = 0) during the described pro-
cedure, the whole spatial-continuous area is transformed to the spatial-discrete
scale. Iftheparameterislarger(k >0),onlytheouterringsaretransformedto
35

Figure12: Theeventsiteatthebeginningofthefestivalandaftermostvisitorsenteredthe
location(takenbyMichaelO¨hlhorn,VabegEventsafety)
the SpaceDisc model, while the inner rings stay spatial-continuous. The trans-
formation process follows the description in Section 2.6. However, no propaga-
tion calculations are necessary since all pedestrians p in the spatial-continuous
i
area are transformed according to their current position p(cid:126) . A new transforma-
i
tion zone with ω is defined around the reduced spatial-continuous area.
Tr
4. Proof of concept
4.1. The simulation scenario
Oursimulationscenarioisanannuallocalmusicfestivalwithapproximately
5000 visitors (see Figure 12). Our research team observed this event over three
consecutive years from 2014 to 2016. The age structure of the audience is quite
homogeneous,sincemostofthevisitorsareyoungadults,mostlystudents,under
theageof30years. TheeventsiteislocatedinthesurroundingareaofMunich
(Germany)atthecampusoftheTechnicalUniversityofMunich. Theeventsite
itself is located at a remote area of the campus and surrounded by woodland.
Thisopen-airfestivalisaonedayeventandtakesplaceattheendofJuly. The
largestshareofincomingvisitorsarriveswiththelocalpublictransportservices
at a near subway station. From this place, the visitors walk to the actual event
site.
The layout of the event site from 2016 can be seen in Figure 13. Its total
diameter was about 200m in the length and 100m in the width. Its entrance
36

| Figure13: Simulationscenariofromtheannualmusicfestivalinthesummerof2016 |     |     |     |     |
| ----------------------------------------------------------------------- | --- | --- | --- | --- |
was located at the south and the mobile sanitary facilities were spread at the
outside edges of the festival. The main attraction was the DJ stage at the
east as well as the dancing area in front of it. The right picture of Figure 12
shows this dancing area at a peak hour. This layout was created via common
computer aided design software and used for the simulation. A desired velocity
1.34ms−1
of was used for the visitors on the event site [19]. More detailed
information about the overall boundary conditions of this annual event can be
| found by Ehrecke     | [67].            |               |           |                   |
| -------------------- | ---------------- | ------------- | --------- | ----------------- |
| 4.2. Used simulation | layers           |               |           |                   |
| Our concepts         | were implemented | in a software | prototype | to validate their |
applicability as a proof of concept (see Figure 3). The implementation is based
on the three layer approach (strategic, tactical, operational) from Hogendoorn
[68] and was integrated into the MomenTUM simulation framework [69]. The
strategic layer determines the spatial target of a pedestrian, the tactical layer
calculates the route to this target and the operational layer executes the move-
| ment of pedestrian | (See Figure | 14).               |           |                       |
| ------------------ | ----------- | ------------------ | --------- | --------------------- |
| For the strategic  | layer,      | a well-established | method is | the classical origin- |
destination (OD) matrix approach. The OD-matrix assigns to each origin-
37

???
?
|     | Strategic | Layer |     |     | Tactical | La7yer |     | Operational |     | L7ayer |
| --- | --------- | ----- | --- | --- | -------- | ------ | --- | ----------- | --- | ------ |
?
|     | 48°25'57" |     |     | 48°25'57" |     |     |                      |     |     |                      |
| --- | --------- | --- | --- | --------- | --- | --- | -------------------- | --- | --- | -------------------- |
|     |           |     |     |           |     |     | MaAglnbeurst-uHsa-us |     |     | MaAglnbeurst-uHsa-us |
Stadtpfarrkirche
?
Mühlstraße
|     |           |     |     |           |     | Schmiedberg |     |     |     | SchmiedbergSalvatore |
| --- | --------- | --- | --- | --------- | --- | ----------- | --- | --- | --- | -------------------- |
|     | 48°25'56" |     |     | 48°25'56" |     |             |     |     |     |                      |
?
?
R e c eHh t s a n gw ,a lt
G orei lnr zg o  ue nn d
|     |           |     | ?   |           |     | ELhamufagnunt |     | K l e g |     | ELhamufagnunt |
| --- | --------- | --- | --- | --------- | --- | ------------- | --- | ------- | --- | ------------- |
|     | 48°25'55" |     |     | 48°25'55" |     |               |     |         |     |               |
?
|     |     |     |     |     |      | ?   | Stadttor/Blockhausturm |     |      | Stadttor/Blockhausturm |
| --- | --- | --- | --- | --- | ---- | --- | ---------------------- | --- | ---- | ---------------------- |
|     |     |     |     |     |      |     | Venezia                |     |      | Venezia                |
|     |     |     |     |     | Marc |     |                        | 2   | Marc |                        |
Stadtcafe
| Gartenstr4a8 | ß ° e 25'54" |     | Gartenstr4a8 | ß ° e 25'54" |     | Optik Graf |      |     |     | Optik Graf |
| ------------ | ------------ | --- | ------------ | ------------ | --- | ---------- | ---- | --- | --- | ---------- |
|              |              |     |              |              |     |            | Me r | kle |     | Merkle     |
Norber
t-Schu
ster-Straße
F i g u r e 1 4 : T h e t h r e e l a y er a pp r o ac h f r o m H o g e n d o o rn [6 8 ]: t h e s t r a t e g ic targetselection,the
|     | ta c t i c al r | o u ti n g s e le c | t i o n an | d t h e o pe | r a t ion a l | l o c o m o | tio n o f p | e d e s t ri a n s . |     |     |
| --- | --------------- | ------------------- | ---------- | ------------ | ------------- | ----------- | ----------- | -------------------- | --- | --- |
destination pair a probability that a pedestrian, generated in this origin, will
choose the associated destination as their strategic target. On that way, a ran-
domly assigned sequence of visiting points on the event site can be applied to
each pedestrian. However, for such a complex scenario with many different tar-
gets, a more realistic method like the cognitive science based approach from
Kielar and Borrmann [70] is useful. Their model is psychological inspired and
|     | uses an   | interest function |       | to describe | the          | destination |      | choice of | pedestrians. |       |
| --- | --------- | ----------------- | ----- | ----------- | ------------ | ----------- | ---- | --------- | ------------ | ----- |
|     | Different | models            | exist | for         | the tactical | layer,      | e.g. | cognitive | maps,        | which |
restrict the spatial knowledge of pedestrians in a realistic way [71]. Other re-
searchers gather empirical information to describe the decision process of a
pedestrian on the tactical layer [72]. However, the event site of the simulated
festival is quite open and all possible targets are easy to reach. All possible
routes between the different targets were calculated by a static visibility graph
overthewholescenariolayout[69]. Sincewesimulatethecourseofaneventand
not an evacuation situation, a shortest path approach [73] is not sufficient to
calculatetheroutetothenexttarget. Consequently,weusedtheunifiedrouting
modeltoapplyamorerealisticroutchoicebehavior[74]onthisvisibilitygraph.
Theoperationallayerhastobesimulatedbytwodifferentmodels,aspatial-
continuous and a spatial-discrete one. The operational layer moves the pedes-
trianalongthevisibilitygraphfromroutingpointtoroutingpointtothedesired
38

target. For the spatial-continuous model, the Moussa¨ıd and Nelson heuristic
model, a Social-Force variant, was used [75, 76]. For this model, a relaxation
time of 0.5s was used for the calculation of the acceleration. The mass behav-
ior factors for the repulsive interaction force were 26.67kgms−2 and 0.06m.
105kgs−2
Furthermore, the sliding friction force factors were κ = 2.4 and
×
k =1.2 105kgm−1s−1.
×
Thespatial-discretepartoftheoperationallayerwassimulatedbythe”Cel-
lular Stock” model developed by our group [17, 77]. It is partially based on the
operationalapproachesusedbyBandinietal. [10]aswellasBlueandAdler[9].
A grid of quadratic cells with an edge size of 0.46m was used as the underlying
| lattice | for this | cellular automaton. |       |        |      |               |     |           |     |
| ------- | -------- | ------------------- | ----- | ------ | ---- | ------------- | --- | --------- | --- |
| This    | cellular | automaton           | model | can be | used | for quadratic | and | hexagonal |     |
grid cells. The distance a pedestrian p has to walk between two cells equals
j
the walking distance ω between the center of these two cells. Based on this
distance, the model calculates a walking stock to determine if and in which
order a pedestrian is moved during the spatial-discrete simulation time steps.
The algorithm works as follows for each pedestrian p for each simulated time
j
step:
| •   | IncreasethewalkingstockS |             |           | byv   | ∆twithv |     | asthedesiredvelocity |     |     |
| --- | ------------------------ | ----------- | --------- | ----- | ------- | --- | -------------------- | --- | --- |
|     |                          |             |           | j des | ·       | des |                      |     |     |
|     | and ∆t                   | as the size | of a time | step. |         |     |                      |     |     |
•
|     | Determine | all free neighboring |      | cells,           | which | are closer | to the | next | routing |
| --- | --------- | -------------------- | ---- | ---------------- | ----- | ---------- | ------ | ---- | ------- |
|     | point     | than the current     | cell | center(cid:126)c |       |            |        |      |         |
j
•
|     | From             | these cells, chose                         | the     | cell c b closest | to                 | the beeline | between       |     | the pre-              |
| --- | ---------------- | ------------------------------------------ | ------- | ---------------- | ------------------ | ----------- | ------------- | --- | --------------------- |
|     | vious            | and the next                               | routing | point            |                    |             |               |     |                       |
| •   | IfS              | (cid:126)c (cid:126)c movethepedestriantoc |         |                  | andlowerthestockby |             |               |     | (cid:126)c (cid:126)c |
|     | j                | j b                                        |         |                  | b                  |             |               |     | j b                   |
|     |                  | ≥| − |                                     |         |                  |                    |             |               |     | | − |                 |
| •   | If p             | was not moved                              | and     | S > k v          | es ∆t              | with        | k > 1, choose | a   | random                |
|     | j                |                                            |         | j d              |                    |             |               |     |                       |
|     |                  |                                            |         | ·                | ·                  |             |               |     |                       |
|     | free neighboring | cell                                       | c       |                  |                    |             |               |     |                       |
r
| •   | Move | the pedestrian | to cell | c and lower | the | stock | by (cid:126)c | (cid:126)c |     |
| --- | ---- | -------------- | ------- | ----------- | --- | ----- | ------------- | ---------- | --- |
|     |      |                |         | r           |     |       | j             | r          |     |
|     |      |                |         |             |     |       | | −           | |          |     |
39

Figure15: Screenshotsfromthedynamicbidirectionalcouplingprocedureduringthesimula-
tionrun.
| However, | the three | standard | layers | from Hogendoorn |     | [68] | are not | sufficient |
| -------- | --------- | -------- | ------ | --------------- | --- | ---- | ------- | ---------- |
for a holistic and multi-scale simulation of an event. Kielar and Borrmann [78]
proposed a set of spatial task solving models, which are necessary to enable the
simulation of complex pedestrian behavior. In the case of a public event simu-
lation, one important additional spatial task solving model is queuing in front
of the entrance or vendor stands. The used simulator framework MomenTUM
| supports | such behavior | models   | [69]. |           |         |        |         |        |
| -------- | ------------- | -------- | ----- | --------- | ------- | ------ | ------- | ------ |
| For the  | TransiTUM     | approach |       | we used a | minimal | radius | of 2.0m | with a |
tolerable maximal density of 0.8ped/m2. This means, that a SpaceCont model
0.8ped/m2.
| is applied | as soon as | the density | in  | a circular area | of  | 2.0m extends |     |     |
| ---------- | ---------- | ----------- | --- | --------------- | --- | ------------ | --- | --- |
The density for the scenario and therefore the current spatial-continuous areas
| were calculated | every          | two simulated |                        | seconds. |     |            |       |          |
| --------------- | -------------- | ------------- | ---------------------- | -------- | --- | ---------- | ----- | -------- |
| 4.3. Simulation | procedure      |               |                        |          |     |            |       |          |
| During          | the simulation | run           | the spatial-continuous |          |     | areas move | their | location |
and adjust according to the current local pedestrian density. Figure 15 shows
situationsfromthesimulatedmusicfestivalatdifferenttimesteps. Areasofthe
SpaceCont model are colored in a slight ochre, the transit area in a slight mint
40

and the sphere of the SpaceDisc model is uncolored. Spatial-discrete pedestri-
ans move cell-by-cell throughout the scenario. Consequently, these pedestrians
are placed perfectly in the center of their current grid cell. However, spatial-
continuouspedestriansmovecontinuouslyandthustheywouldmainlyintersect
with the cell edges of the grid. These screenshots show the bidirectional trans-
formation procedure for pedestrians heading towards the same target: from
the SpaceDisc to the SpaceCont model and from the spatial-continuous to the
spatial-discrete one. Pedestrians in the spatial-discrete area are placed in the
center of the grid cells, while the spatial-continuous pedestrians show a contin-
uous movement. However, both cases occur in the transit area. At first, the
pedestrians are entering the festival event area. Since only a small number of
pedestrians has entered the scenario, the SpaceDisc approach is sufficient and
no Zoom-In is necessary. This is shown in the first screenshot of Figure 15.
As more and more pedestrians are entering the event site, the density increases
andthedynamiczoomapproachautomaticallyappliestheSpaceContmodelto
simulate the entrance area (second screenshot). As the simulation progresses,
the zoom area slightly changes its focus in the third screenshot. In the fourth
screenshot,thefocushasswitchedfromtheentranceareatotheeventsiteitself.
Our conducted case study illustrates the feasibility of the developed ap-
proach. The described procedure can be even extended to macroscopic simula-
tion models, as we discussed in previous publications [17, 57].
4.4. Saving of computational time
Spatial-continuouspedestriandynamicsapproachesliketheSocial-Forcemodel
[22, 23] have a computational complexity of O(n2 m) with n as the number of
·
pedestrians and m as the number of static obstacles in the scenario. Contrary,
typical SpaceDisc models have a complexity of O(n) with n referring to the
number of pedestrians in the simulated scenario [17]. Consequently, SpaceDisc
modelscanbecalculatedmuchfasterthantheirspatial-continuouscounterparts.
However, the saved computational effort under real circumstances can be
quite different since some computational effort has to be used for the trans-
41

Figure16: Exemplary screenshotsfromthesimulationstudyatthedifferenttimesteps(0s,
8s,9s,70s,90s)stepsfor600pedestriansinthesecondsimulationseries.
formation process between the coupled pedestrian dynamics models. There-
fore, we made a study under real conditions to determine the efficiency of our
proposed generic transformation approach. We simulated the same artificial
scenario layout with three different simulation approaches and compared the
needed computational time. The scenario itself can be seen on the left side of
Figure 16. We used the same strategical and tactical approach for all three
simulation models to enable a comparability of the computational time of each
model. Asastrategicallayerasimpleorigin-destinationmodelwaschosensince
onlyoneoriginandonedestinationexists. Theshortestpathapproachwasused
as the tactical layer. Each simulation was executed until every pedestrian has
left the scenario. The operational model was implemented via a Social-Force
model [22] for the spatial-continuous approach and via the Stock-Model for the
spatial-discrete approach [17].
We compared the computational time for the singular simulations from 0
to 1000 pedestrians in steps of 10 pedestrians. Three different simulation se-
ries were executed. The current local densities and spatial-continuous areas
42

Figure 17: Necessary computational time for the simulation in depending on the number of
simulatedpedestrians
were calculated automatically every 2.5s. The first one was simulated with
the SpaceCont model only as their operational layer. The second and third
simulation series used the TransiTUM approach and used the SpaceDisc and
SpaceContmodelsdependingonthelocaldensity. However, differentboundary
conditions were used for the second and third simulation series. The second
series transformed to the SpaceCont model if the density extended 1.5ped/m2
in an area with a radius of 3.0m. Contrary, the third simulation series trans-
formed to the SpaceCont model only if the density gets larger than 4.0ped/m2
in an area with a radius of 2.0m.
These simulation series show the limits of our generic approach as well as
boundary conditions for their successful application (see Figure 17). Though,
our generic approach needed less computational effort than a pure spatial-
continuous simulation, the efficiency win for the second simulation series was
small by reducing the computational time only by twenty to forty percent. The
reason for this unsatisfying results is quite easy: since we chose a quite low
43

tolerabledensity,nearlyallpedestriansweretransformed. Consequently,nearly
the same computational effort was necessary. However, in the third series we
increased the necessary tolerable density and although we lowered the minimal
radius for a transformation we could decrease the computational effort to one
quarter compared to the effort for a pure spatial-continuous simulation. This
shows, that the TransiTUM approach is most efficient if only a small part of
the whole simulation scenario has to be simulated by a SpaceCont model. Fur-
thermore,thesavingofcomputationaltimedependsontherelativeefficiencyof
the spatial-discrete model compared to its spatial-continuous counterpart. The
higher the relative computational effort of the SpaceCont model, the larger the
computationalsavingsthatcanbeaccomplishedbytheTransiTUM approach.
Duetotechnicalprogress,thecomputationalprogressincreasedsignificantly
overthelastyearsanddecades. However,realistichumanbehaviorisstillfarto
complextobecalculated. Therefore,wehavetousesimplifiedmodelstopredict
e.g. humanwalkingbehavior. Withourapproachitispossibletointegratehigh
complex models in larger scale scenarios, which otherwise could only be used
for scenarios with very few pedestrians. Another benefit is the applicability of
pedestriandynamicsimulationstotherealworld. Foreventmanagersitcanbe
helpful to simulate pedestrian behavior to detect dangerous situation on their
event site in an early stage. To increase the usability, these simulations should
be easily executable on a small mobile device in a short amount of time.
Inafurtherresearchstudywetestedtheresultsofoursimulatorincompar-
ison to the well-established simulation software AnyLogic. We used the same
scenario as for the previous simulation series. We compared the necessary es-
cape times for the pedestrians to leave the scenario in our simulator with the
escape times calculated in AnyLogic.
Since we have to validate the whole simulation framework, we have to use
non-localparameters. Theglobalescapetimeisthemostsuitableparameterfor
this procedure, since the transformation framework and all underlying models
contribute and influence this value. Local parameters like the flow rate at a
bottleneck are only influenced by the used model at this area. Therefore, a
44

500
450
400
350
300
250
0 100 200 300 400 500 600 700 800 900 1000
]s[
ni
emit
epacsE
TransiTUM
AnyLogic
Pedestrians
Figure18: ComparisionofescapetimesforthesamescenariobetweenTransiTUMandAny-
Logic
45

validation of such parameters would only validate the local model, but not the
| whole simulation | framework.   |             |                    |             |
| ---------------- | ------------ | ----------- | ------------------ | ----------- |
| Each simulation  | was executed | three times | for each simulator | and the av- |
eraged results are shown in Figure 18. The results were in good accordance
with the results of the established AnyLogic simulator. We tested for up to
1000 pedestrians. However, due to the different used simulation models, larger
| differences may | occur for larger | pedestrian | numbers.         |               |
| --------------- | ---------------- | ---------- | ---------------- | ------------- |
| 5. Conclusion   | and outlook      |            |                  |               |
| We introduced   | a new multiscale | approach   | which is able to | combine arbi- |
traryspatial-continuousandspatial-discretepedestriandynamicsmodels. Such
a generic method as well as the automatic, density-depending zoom-approach
had not been investigated in the field of pedestrian dynamics before [36]. The
transition between different spatial scales is executed via transit areas, which
surround all spatial-continuous regions of the simulated scenario. If a pedes-
trian enters a transit area, the TransiTUM approach detects if the pedestrian
is heading to the region of another spatial scale. Pedestrians, which are head-
ing to regions of another spatial scale, are transformed into the corresponding
simulation model. An automatic zoom-approach was developed, since critical
areas of the simulation scenario can change during the simulation run. The
zoom-approach detects regions with high densities and switches the simulation
modeloftheseregionsfromtheSpaceDiscmodeltotheSpaceContmodel. Ifthe
densityofthisregiongetsuncriticalagain,thepedestriansaretransformedback
tothespatial-discretesimulationmodel. Onthatway,areductionofsimulation
time is possible without losing accuracy in the critical parts of the simulation.
| Some limitations | exist for | the use of our | generic transition | approach. Due |
| ---------------- | --------- | -------------- | ------------------ | ------------- |
to its generic nature, a transformation of model specific attributes (e.g. group
behavior) is not possible. Furthermore, each coupled simulation model has to
fulfill some boundary conditions to ensure a smooth transformation procedure:
the time steps of the spatial-discrete model have to be larger than the spatial-
46

continuous one, each cell can contain a maximum of one pedestrian and the
lattice has to consist of regular, convex grid cells. However, these conditions
were fulfilled by all models we analyzed (see Table 4). Another issue is that
the transformation can not be executed if the transit area gets overcrowded.
However, the dynamic zoom approach helps to solve this problem.
Some improvements are planned for future research. We plan to include an
internal parameter-exchanger to enable the TransiTUM framework to include
the transformation of model specific attributes. The parameter-exchanger is
an internal database of the transition framework, which contains the global
identification numbers of the pedestrians and their model specific attributes.
On that way, the simulation framework keeps its generic nature, but is still
able to transform model specific parameters. Another improvement would be
the inclusion of scenario specific density information. For example the entry
and exit areas can be given a lower maximal density limit than e.g. the dance
floor. This ensures that critical areas are simulated in a sufficient high spatial
resolution.
Acknowledgments
We would like to thank Peter M. Kielar and Michael Seitz for fruitful dis-
cussions regarding the paper’s subject. Additionally, we would like to thank
Alexander Braun and Peter M. Kielar for the creation of the CAD Layout of
the simulation scenario. Furthermore, we extend special thanks to all other
contributors of the MomenTUM simulator. This work was supported by the
Federal Ministry for Education and Research (Bundesministerium fu¨r Bildung
und Forschung, BMBF), project MultikOSi, under grant FKZ 13N12823.
References
[1] Y.Ding, L.Yang, F.Weng, Z.Fu, P.Rao, Investigationofcombinedstairs
elevators evacuation strategies for high rise buildings based on simulation,
47

Simulation Modelling Practice and Theory 53 (2015) pp. 60–73. doi:10.
1016/j.simpat.2015.01.004.
[2] E. Andresen, M. Chraibi, A. Seyfried, A representation of partial spatial
knowledge: a cognitive map approach for evacuation simulations, Trans-
portmetrica A: Transport Science 14 (5-6) (2018) pp. 433–467. doi:
10.1080/23249935.2018.1432717.
[3] H. Klu¨pfel, The simulation of crowds at very large events, in: Traffic and
Granular Flow ’05, Springer Berlin Heidelberg, 2007, pp. 341–346. doi:
10.1007/978-3-540-47641-2_30.
[4] R. M. Colombo, M. D. Rosini, Pedestrian flows and non-classical shocks,
Mathematical Methods in the Applied Sciences 28 (13) (2005) pp. 1553–
1567. doi:10.1002/mma.624.
[5] D. Hartmann, I. von Sivers, Structured first order conservation models for
pedestrian dynamics, Networks & Heterogeneous Media 8 (4) (2013) pp.
985–1007. doi:10.3934/nhm.2013.8.985.
[6] M. J. Lighthill, G. B. Whitham, On kinematic waves. ii. a theory of traffic
flowonlongcrowdedroads,in: ProceedingsoftheRoyalSocietyofLondon
A: Mathematical, Physical and Engineering Sciences, Vol. 229, 1955, pp.
317–345. doi:10.1098/rspa.1955.0089.
[7] P.I.Richard,Shockwavesonthehighway,Operationsresearch4(1)(1956)
pp. 42–51. doi:10.1287/opre.4.1.42.
[8] M. Zawidzki, M. Chraibi, K. Nishinari, Crowd-z: The user-friendly frame-
work for crowd simulation on an architectural floor plan, Pattern Recogni-
tion Letters 44 (2014) pp. 88–97. doi:10.1016/j.patrec.2013.10.025.
[9] V. J. Blue, J. Adler., Cellular automata microsimulation for modeling bi-
directionalpedestrianwalkways,TransportationResearchPartB:Method-
ological 35 (2001) pp. 293–312. doi:10.1016/S0191-2615(99)00052-1.
48

[10] S. Bandini, F. Rubagotti, G. Vizzari, K. Shimura, A Cellular Automata
| Based Model  | for Pedestrian                    |        | and | Group       | Dynamics: |     | Motivations | and   | First |
| ------------ | --------------------------------- | ------ | --- | ----------- | --------- | --- | ----------- | ----- | ----- |
| Experiments, | Springer                          | Berlin |     | Heidelberg, | Berlin,   |     | Heidelberg, | 2011, | pp.   |
| 125–139.     | doi:10.1007/978-3-642-23178-0_11. |        |     |             |           |     |             |       |       |
[11] C.P.D.Birch,S.Oom,J.Beecham,Rectangularandhexagonalgridsused
forobservation,experimentandsimulationinecology,EcologicalModelling
doi:10.1016/j.ecolmodel.2007.03.041.
| 206 (3) (2007) | pp. | 347–359. |     |     |     |     |     |     |     |
| -------------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
[12] M. Chen, G. B¨arwolff, H. Schwandt, Modeling pedestrian dynamics on
| triangular | grids, Transportation |     |     | Research | Procedia |     | 2 (2014) | pp. 327–335. |     |
| ---------- | --------------------- | --- | --- | -------- | -------- | --- | -------- | ------------ | --- |
doi:10.1016/j.trpro.2014.09.024.
[13] A. Schadschneider, W. Klingsch, H. Klu¨pfel, T. Kretz, C. Rogsch,
| A. Seyfried, | Evacuation       |                                    | dynamics: | Empirical  |     | results, | modeling | and       | ap- |
| ------------ | ---------------- | ---------------------------------- | --------- | ---------- | --- | -------- | -------- | --------- | --- |
| plications,  | in: Encyclopedia |                                    | of        | complexity | and | systems  | science, | Springer, |     |
| 2009, pp.    | 3142–3176.       | doi:10.1007/978-0-387-30440-3_187. |           |            |     |          |          |           |     |
[14] D.H.Biedermann,P.M.Kielar,O.Handel,BetrachtungderModellierung
| und Simulation       | von | Fußg¨angern |     | im Kontext | verschiedener |       |     | Skalen, | in: 26. |
| -------------------- | --- | ----------- | --- | ---------- | ------------- | ----- | --- | ------- | ------- |
| Forum Bauinformatik, |     | Darmstadt,  |     | Germany,   |               | 2014. |     |         |         |
[15] D.H.Biedermann,P.M.Kielar,O.Handel,A.Borrmann,Towardstransi-
| tum: A generic | framework     |     | for multiscale                   |     | coupling       | of  | pedestrian | simulation |     |
| -------------- | ------------- | --- | -------------------------------- | --- | -------------- | --- | ---------- | ---------- | --- |
| models based   | on transition |     | zones,                           | in: | Transportation |     | Research   | Procedia,  |     |
| Vol. 2, 2014,  | pp. 495–500.  |     | doi:10.1016/j.trpro.2014.09.065. |     |                |     |            |            |     |
[16] P.M.Kielar,D.H.Biedermann,F.Dietrich,Gentlecouplingofpedestrian
| behavior  | model implementations: |          |     | a pedestrian                       |     | simulator | interoperability |     |     |
| --------- | ---------------------- | -------- | --- | ---------------------------------- | --- | --------- | ---------------- | --- | --- |
| protocol, | in: Bauinformatik2015: |          |     | Beitr¨agezum27.ForumBauinformatik, |     |           |                  |     |     |
| Wichmann, | 2015, pp.              | 256–264. |     |                                    |     |           |                  |     |     |
[17] D.Biedermann, C.Torchiani, P.Kielar, O.Willems, D.Handel, S.Ruzika,
A.Borrmann,Ahybridandmultiscaleapproachtomodelandsimulatemo-
| bility in | the context | of public |     | events, in: | Proceedings |     | of the | International |     |
| --------- | ----------- | --------- | --- | ----------- | ----------- | --- | ------ | ------------- | --- |
49

| Scientific        | Conference | on       | Mobility | and                              | Transport | Transforming |     | Urban | Mo- |
| ----------------- | ---------- | -------- | -------- | -------------------------------- | --------- | ------------ | --- | ----- | --- |
| bility, Hannover, |            | Germany, | 2016.    | doi:10.1016/j.trpro.2016.12.094. |           |              |     |       |     |
[18] D. Biedermann, S. Esser, Is macroscopic resolution enough? - A study
| about the | use           | of different | spatial        |     | scales in | pedestrian | dynamics, |       | in: 28. |
| --------- | ------------- | ------------ | -------------- | --- | --------- | ---------- | --------- | ----- | ------- |
| Forum     | Bauinformatik |              | - Tagungsband, |     | Hannover, |            | Germany,  | 2016. | doi:    |
10.15488/686.
[19] U. Weidmann, Transporttechnik der Fussg¨anger: Transporttechnische
| Eigenschaften |     | des Fussg¨angerverkehrs, |     |     | Literaturauswertung, |     |     | IVT, Institut |     |
| ------------- | --- | ------------------------ | --- | --- | -------------------- | --- | --- | ------------- | --- |
fu¨rVerkehrsplanung,Transporttechnik,Strassen-undEisenbahnbau,1992.
doi:10.3929/ethz-a-000687810.
[20] R. L. Hughes, The flow of human crowds, Annual review of fluid mechan-
| ics 35 (1) | (2003) | pp. 169–182. |     | doi:10.1146/annurev.fluid.35.101101. |     |     |     |     |     |
| ---------- | ------ | ------------ | --- | ------------------------------------ | --- | --- | --- | --- | --- |
161136.
[21] S. Bandini, L. Crociani, G. Vizzari, An approach for managing hetero-
| geneous  | speed    | profiles | in cellular | automata |     | pedestrian | models, | Journal | of  |
| -------- | -------- | -------- | ----------- | -------- | --- | ---------- | ------- | ------- | --- |
| Cellular | Automata | 12       | (5) (2017). |          |     |            |         |         |     |
[22] D.Helbing,P.Molnar,Socialforcemodelforpedestriandynamics,Physical
| review E | 51 (5) | (1995) | 4282. | doi:10.1103/PhysRevE.51.4282. |     |     |     |     |     |
| -------- | ------ | ------ | ----- | ----------------------------- | --- | --- | --- | --- | --- |
[23] D. Helbing, I. Farkas, T. Vicsek, Simulating dynamical features of escape
| panic, Nature |     | 407 (6803) | (2000) | pp. | 487–490. | doi:10.1038/35035023. |     |     |     |
| ------------- | --- | ---------- | ------ | --- | -------- | --------------------- | --- | --- | --- |
[24] D. Helbing, I. J. Farkas, P. Molnar, T. Vicsek, Simulation of pedestrian
| crowds | in normal | and | evacuation | situations, |     | Vol. 21, | 2002, | pp. 21–58. |     |
| ------ | --------- | --- | ---------- | ----------- | --- | -------- | ----- | ---------- | --- |
[25] G. Vizzari, L. Crociani, S. Bandini, An agent-based model for plausible
| wayfinding   | in  | pedestrian | simulation, |                                     | Engineering | Applications |     | of Artificial |     |
| ------------ | --- | ---------- | ----------- | ----------------------------------- | ----------- | ------------ | --- | ------------- | --- |
| Intelligence | 87  | (2020)     | 103241.     | doi:10.1016/j.engappai.2019.103241. |             |              |     |               |     |
[26] E. Cristiani, B. Piccoli, A. Tosin, Multiscale modeling of pedestrian dy-
| namics, | Vol. 12, | Springer, | 2014. | doi:10.1007/978-3-319-06620-2. |     |     |     |     |     |
| ------- | -------- | --------- | ----- | ------------------------------ | --- | --- | --- | --- | --- |
50

[27] A. Kneidl, D. Hartmann, A. Borrmann, A hybrid multi-scale approach
| for simulation | of           | pedestrian | dynamics, |     | Transportation |                      | Research | Part | C:  |
| -------------- | ------------ | ---------- | --------- | --- | -------------- | -------------------- | -------- | ---- | --- |
| Emerging       | Technologies |            | 37 (2013) | pp. | 223–237.       | doi:https://doi.org/ |          |      |     |
10.1016/j.trc.2013.03.005.
[28] N. Chooramun, P. Lawrence, E. Galea, Implementing a hybrid space
| discretisation | within | an  | agent | based | evacuation | model, |     | in: Pedestrian |     |
| -------------- | ------ | --- | ----- | ----- | ---------- | ------ | --- | -------------- | --- |
doi:10.1007/
| and Evacuation | Dynamics, |     | Springer, |     | 2011, | pp. 449–458. |     |     |     |
| -------------- | --------- | --- | --------- | --- | ----- | ------------ | --- | --- | --- |
978-1-4419-9725-8_40.
[29] N. T. N. Anh, J. D. Zucker, N. H. Du, A. Drogoul, V. D. An, Hybrid
equation-basedandagent-basedmodelingofcrowdevacuationonroadnet-
| work,in: | InternationalConferenceonComplexSystems,2012,pp.456–466. |     |     |     |     |     |     |     |     |
| -------- | -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
[30] N. Chooramun, P. J. Lawrence, E. R. Galea, An agent based evacuation
modelutilisinghybridspacediscretisation,SafetyScience50(8)(2012)pp.
| 1685–1694. | doi:10.1016/j.ssci.2011.12.022. |     |     |     |     |     |     |     |     |
| ---------- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
[31] L. Crociani, G. L¨ammel, G. Vizzari, Simulation-aided crowd management:
| A multi-scale   | model                            | for    | an urban  | case          | study, | in:         | M.-R. | Namazi-Rad, |       |
| --------------- | -------------------------------- | ------ | --------- | ------------- | ------ | ----------- | ----- | ----------- | ----- |
| L. Padgham,     | P.                               | Perez, | K. Nagel, | A.            | Bazzan | (Eds.),     | Agent | Based       | Mod-  |
| elling of Urban | Systems,                         |        | Springer  | International |        | Publishing, |       | Cham,       | 2017, |
| pp. 151–171.    | doi:10.1007/978-3-319-51957-9_9. |        |           |               |        |             |       |             |       |
[32] M. Xiong, M. Lees, W. Cai, S. Zhou, M. Y. H. Low, Hybrid modelling
| of crowd | simulation, | Procedia |     | Computer | Science | 1   | (1) (2010) | pp. | 57–65. |
| -------- | ----------- | -------- | --- | -------- | ------- | --- | ---------- | --- | ------ |
doi:10.1016/j.procs.2010.04.008.
[33] J. Was, R. Lubas, Towards realistic and effective agent-based models of
| crowd dynamics, |     | Neurocomputing |     | 146 | (2014) | pp. 199–209. |     | doi:10.1016/ |     |
| --------------- | --- | -------------- | --- | --- | ------ | ------------ | --- | ------------ | --- |
j.neucom.2014.04.057.
[34] L. Crociani, G. L¨ammel, G. Vizzari, S. Bandini, Learning obervables of a
| multi-scalesimulationsystemofurbantraffic,in: |          |     |           |     |         | ProceedingsoftheTenth |     |       |     |
| --------------------------------------------- | -------- | --- | --------- | --- | ------- | --------------------- | --- | ----- | --- |
| International                                 | Workshop |     | on Agents | in  | Traffic | and Transportation,   |     | 2018. |     |
51

[35] A. Tordeux, G. L¨ammel, F. S. H¨anseler, B. Steffen, A mesoscopic model
forlarge-scalesimulationofpedestriandynamics,TransportationResearch
| Part C: | Emerging | Technologies |     | 93 (2018) |     | pp. 128–147. | doi:10.1016/j. |     |
| ------- | -------- | ------------ | --- | --------- | --- | ------------ | -------------- | --- |
trc.2018.05.021.
[36] K. Ijaz, S. Sohail, S. A. Hashish, A survey of latest approaches for crowd
| simulation         | and | modeling | using      | hybrid | techniques, |     | in: 2015    | 17th UKSIM- |
| ------------------ | --- | -------- | ---------- | ------ | ----------- | --- | ----------- | ----------- |
| AMSS International |     |          | Conference | on     | Modelling   | and | Simulation, | 2015, pp.   |
111–116.
[37] A. Patel, Hexagonal grids, http://www.redblobgames.com/grids/
| hexagons/, | online: | Zugriff |     | am 27.11.2014 | (2013). |     |     |     |
| ---------- | ------- | ------- | --- | ------------- | ------- | --- | --- | --- |
[38] J. D. Westervelt, Simulating mobile objects in dynamic processes, Tech.
| rep., DTIC | Document |     | (1998). |     |     |     |     |     |
| ---------- | -------- | --- | ------- | --- | --- | --- | --- | --- |
R.Courant,K.Friedrichs,H.Lewy,U¨berdiepartiellendifferenzengleichun-
[39]
gendermathematischenphysik,MathematischeAnnalen100(1)(1928)pp.
32–74. doi:10.1007/BF01448839.
[40] D. Helbing, I. Farkas, T. Vicsek, Questions and Answers Section for ”Sim-
| ulating | dynamical | features |     | of pedestrian | escape | panic” | (2000). |     |
| ------- | --------- | -------- | --- | ------------- | ------ | ------ | ------- | --- |
URL http://angel.elte.hu/panic/
[41] M. Chraibi, A. Seyfried, A. Schadschneider, Generalized centrifugal-force
| modelforpedestriandynamics, |     |     |     | PhysicalReviewE82(2010)046111. |     |     |     | doi: |
| --------------------------- | --- | --- | --- | ------------------------------ | --- | --- | --- | ---- |
10.1103/PhysRevE.82.046111.
[42] J. Kwak, H.-H. Jo, T. Luttinen, I. Kosonen, Impact of Impulse Stops
| on Pedestrian |     | Flow, | Springer | International |     | Publishing, | 2016, | pp. 177–184. |
| ------------- | --- | ----- | -------- | ------------- | --- | ----------- | ----- | ------------ |
doi:10.1007/978-3-319-33482-0_23.
[43] M.Moussa¨ıd,N.Perozo,S.Garnier,D.Helbing,G.Theraulaz,Thewalking
| behaviour | of pedestrian |            | social  | groups                            | and | its impact | on crowd | dynamics, |
| --------- | ------------- | ---------- | ------- | --------------------------------- | --- | ---------- | -------- | --------- |
| PLOS ONE  | 5             | (4) (2010) | e10047. | doi:10.1371/journal.pone.0010047. |     |            |          |           |
52

[44] S. Alighadr, A. Fallahi, J. Kiyono, M. Miyajima, Simulation of evacua-
| tion behaviour  |            | during   | a disaster | for classes |           | building of     | azarbaijan   | shahid  |
| --------------- | ---------- | -------- | ---------- | ----------- | --------- | --------------- | ------------ | ------- |
| madani          | university | by       | using      | dem, in:    | Progress  | of Geo-Disaster |              | Mitiga- |
| tion Technology |            | in Asia, | Springer,  |             | 2013, pp. | 391–399.        | doi:10.1007/ |         |
978-3-642-29107-4_22.
[45] J. Dai, X. Li, L. Liu, Simulation of pedestrian counter flow through bot-
| tlenecks                                    | by using | an agent-based |     | model, | Physica | A: Statistical       |     | Mechanics |
| ------------------------------------------- | -------- | -------------- | --- | ------ | ------- | -------------------- | --- | --------- |
| anditsApplications392(9)(2013)pp.2202–2211. |          |                |     |        |         | doi:10.1016/j.physa. |     |           |
2013.01.012.
[46] S. Okazaki, S. Matsushita, A study of simulation model for pedestrian
| movement    | with | evacuation | and     | queuing,  | in:   | International | Conference | on  |
| ----------- | ---- | ---------- | ------- | --------- | ----- | ------------- | ---------- | --- |
| Engineering | for  | Crowd      | Safety, | Vol. 271, | 1993. |               |            |     |
[47] W. J. Yu, R. Chen, L. Y. Dong, S. Q. Dai, Centrifugal force model for
| pedestrian | dynamics, | Physical |     | Review | E 72 (2005) | 026112. | doi:10.1103/ |     |
| ---------- | --------- | -------- | --- | ------ | ----------- | ------- | ------------ | --- |
PhysRevE.72.026112.
[48] A.Kirchner,A.Schadschneider,Simulationofevacuationprocessesusinga
bionics-inspiredcellularautomatonmodelforpedestriandynamics,Physica
A:StatisticalMechanicsanditsApplications312(1–2)(2002)pp.260–276.
doi:10.1016/S0378-4371(02)00857-9.
[49] S.Bandini,M.L.Federici,S.Manzoni,G.Vizzari,TowardsaMethodology
forSituatedCellularAgentBasedCrowdSimulations,SpringerBerlinHei-
| delberg, | Berlin, | Heidelberg, | 2006, | pp. | 203–220. | doi:10.1007/11759683_ |     |     |
| -------- | ------- | ----------- | ----- | --- | -------- | --------------------- | --- | --- |
13.
[50] S. A. AlGadhi, H. Mahmassani, Simulation of crowd behavior and move-
| ment:  | fundamental | relations |     | and application, |     | Transportation |     | Research |
| ------ | ----------- | --------- | --- | ---------------- | --- | -------------- | --- | -------- |
| Record | 1320 (1320) | (1991)    | pp. | 260–268.         |     |                |     |          |
[51] Y. Chen, N. Chen, Y. Wang, Z. Wang, G. Feng, Modeling pedestrian
| behaviors | under | attracting | incidents |     | using cellular | automata, |     | Physica A: |
| --------- | ----- | ---------- | --------- | --- | -------------- | --------- | --- | ---------- |
53

| Statistical | Mechanics |     | and its | Applications | 432 | (2015) | pp. | 287–300. | doi: |
| ----------- | --------- | --- | ------- | ------------ | --- | ------ | --- | -------- | ---- |
10.1016/j.physa.2015.03.017.
[52] F. Weifeng, Y. Lizhong, F. Weicheng, Simulation of bi-direction pedes-
| trian movement |     | using | a cellular       | automata |       | model, | Physica | A:       | Statisti- |
| -------------- | --- | ----- | ---------------- | -------- | ----- | ------ | ------- | -------- | --------- |
| cal Mechanics  |     | and   | its Applications | 321      | (3–4) | (2003) | pp.     | 633–640. | doi:      |
10.1016/S0378-4371(02)01732-6.
[53] M. Xiong, S. Tang, D. Zhao, A hybrid model for simulating crowd evac-
| uation, | New | Generation | Computing |     | 31 (3) | (2013) | pp. 211–235. |     | doi: |
| ------- | --- | ---------- | --------- | --- | ------ | ------ | ------------ | --- | ---- |
10.1007/s00354-013-0304-2.
[54] K. Yamamoto, S. Kokubo, K. Nishinari, Simulation for pedestrian dynam-
| ics by real-coded |              | cellular | automata       | (rca), | Physica  | A:                   | Statistical | Mechanics |     |
| ----------------- | ------------ | -------- | -------------- | ------ | -------- | -------------------- | ----------- | --------- | --- |
| and its           | Applications |          | 379 (2) (2007) | pp.    | 654–660. | doi:10.1016/j.physa. |             |           |     |
2007.02.040.
[55] G. Antonini, M. Bierlaire, M. Weber, Discrete choice models of pedestrian
| walking | behavior,    | Transportation |                                | Research | Part | B:  | Methodological |     | 40 (8) |
| ------- | ------------ | -------------- | ------------------------------ | -------- | ---- | --- | -------------- | --- | ------ |
| (2006)  | pp. 667–687. |                | doi:10.1016/j.trb.2005.09.006. |          |      |     |                |     |        |
[56] G. L¨ammel, A. Seyfried, B. Steffen, Large-scale and microscopic: a fast
| simulation                                   | approach |     | for urban | areas (2014). |     |     |     |     |     |
| -------------------------------------------- | -------- | --- | --------- | ------------- | --- | --- | --- | --- | --- |
| URL http://juser.fz-juelich.de/record/173297 |          |     |           |               |     |     |     |     |     |
[57] D. Biedermann, A. Borrmann, A generic and hybrid approach for pedes-
| trian dynamics    |     | to           | couple cellular          | automata   | with | network  |            | flow models, | in:    |
| ----------------- | --- | ------------ | ------------------------ | ---------- | ---- | -------- | ---------- | ------------ | ------ |
| Proceedings       | of  | the          | 8th International        | Conference |      | on       | Pedestrian | and          | Evacu- |
| ation Dynamics,   |     | 2016.        | doi:10.17815/CD.2016.11. |            |      |          |            |              |        |
| [58] R. Margaria, |     | Biomechanics | and                      | energetics | of   | muscular | exercise   | (1976).      |        |
[59] D. Hartmann, Adaptive pedestrian dynamics based on geodesics, New
| Journal | of Physics |     | 12 (4) (2010) | 043032. | doi:10.1088/1367-2630/12/ |     |     |     |     |
| ------- | ---------- | --- | ------------- | ------- | ------------------------- | --- | --- | --- | --- |
4/043032.
54

[60] M. C. Lin, Efficient collision detection for animation and robotics, Ph.D.
| thesis, University | of  | California | at  | Berkeley | (1993). |     |     |     |
| ------------------ | --- | ---------- | --- | -------- | ------- | --- | --- | --- |
[61] R. Weller, New geometric data structures for collision detection and
| haptics, Springer | Science |     | & Business |     | Media, | 2013. | doi:10.1007/ |     |
| ----------------- | ------- | --- | ---------- | --- | ------ | ----- | ------------ | --- |
978-3-319-01020-5.
[62] B. Steffen, A. Seyfried, Methods for measuring pedestrian density, flow,
speedanddirectionwithminimalscatter,PhysicaA:Statisticalmechanics
| anditsapplications389(9)(2010)pp.1902–1910. |     |     |     |     |     | doi:10.1016/j.physa. |     |     |
| ------------------------------------------- | --- | --- | --- | --- | --- | -------------------- | --- | --- |
2009.12.015.
[63] J. Zhang, A. Schadschneider, A. Seyfried, Empirical Fundamental Dia-
| grams for      | Bidirectional | Pedestrian |                | Streams | in            | a Corridor, | in:         | Pedestrian |
| -------------- | ------------- | ---------- | -------------- | ------- | ------------- | ----------- | ----------- | ---------- |
| and Evacuation | Dynamics      |            | 2012, Springer |         | International |             | Publishing, | Cham,      |
2014. doi:10.1007/978-3-319-02447-9_19.
[64] D. C. Duives, W. Daamen, S. P. Hoogendoorn, Quantification of the level
ofcrowdednessforpedestrianmovements,PhysicaA:StatisticalMechanics
anditsApplications427(2015)pp.162–180.doi:10.1016/j.physa.2014.
11.054.
[65] D.Ni,J.D.Leonard,M.Hall,Directmethodsofdeterminingtrafficstream
| characteristics | by definition, |     | in: Transportation |     |     | Research | Board | 85th An- |
| --------------- | -------------- | --- | ------------------ | --- | --- | -------- | ----- | -------- |
| nual Meeting,   | 2006.          |     |                    |     |     |          |       |          |
[66] L. C. Edie, Discussion of traffic stream measurements and definitions, in:
Proceedingsof2ndInternationalSymposiumontheTheoryofRoadTraffic
Flo, 1963.
[67] L. Ehrecke, Examination of the professional support for a major public
| event, Bachelor’s | thesis, | Technische |     | Universit¨at |     | Mu¨nchen | (2016). | doi: |
| ----------------- | ------- | ---------- | --- | ------------ | --- | -------- | ------- | ---- |
10.13140/RG.2.1.1179.4807.
55

[68] S. P. Hoogendoorn, P. H. Bovy, W. Daamen, Microscopic pedestrian
wayfinding and dynamics modelling, in: Pedestrian and Evacuation Dy-
namics, 2001, pp. 123–154.
[69] P. M. Kielar, D. H. Biedermann, A. Borrmann, MomenTUMv2: A Mod-
ular, Extensible, and Generic Agent-Based Pedestrian Behavior Simu-
lation Framework, Tech. rep., Technische Universit¨at Mu¨nchen (2016).
doi:10.13140/RG.2.2.21387.69929.
[70] P. M. Kielar, A. Borrmann, Modeling pedestrians’ interest in locations: A
concept to improve simulations of pedestrian destination choice, Simula-
tionModellingPracticeandTheory61(2016)pp.47–62. doi:10.1016/j.
simpat.2015.11.003.
[71] E. Andresen, D. Haensel, M. Chraibi, A. Seyfried, Wayfinding and cog-
nitive maps for pedestrian models, in: Traffic and Granular Flow ’15,
Springer International Publishing, Cham, 2016, pp. 249–256. doi:10.
1007/978-3-319-33482-0_32.
[72] L. Crociani, G. Vizzari, D. Yanagisawa, K. Nishinari, S. Bandini, Route
choice in pedestrian simulation: Design and evaluation of a model based
on empirical observations, Intelligenza Artificiale 10 (2016) pp. 163–182.
doi:10.3233/IA-160102.
[73] E. W. Dijkstra, A note on two problems in connexion with graphs, Nu-
merischemathematik1(1)(1959)pp.269–271. doi:10.1007/BF01386390.
[74] P. M. Kielar, D. H. Biedermann, A. Keidl, A. Borrmann, A unified pedes-
trian routing model combining multiple graph based navigation methods,
in: Traffic and Granular Flow ’15, 2016, pp. 241–248. doi:10.1007/
978-3-319-33482-0_31.
[75] M. Moussa¨ıd, J. D. Nelson, Simple heuristics and the modelling of crowd
behaviours,in: PedestrianandEvacuationDynamics2012,Springer,2014,
pp. 75–90. doi:10.1007/978-3-319-02447-9_5.
56

[76] G. K¨oster, F. Treml, M. G¨odel, Avoiding numerical pitfalls in social force
| models,PhysicalReviewE87(2013). |     |     | doi:10.1103/PhysRevE.87.063305. |     |
| ------------------------------- | --- | --- | ------------------------------- | --- |
[77] D. H. Biedermann, Umsetzung mehrskaliger personenstrommodelle mit-
telsdynamischermethoden,Ph.D.thesis,TechnischeUniversit¨atMu¨nchen,
| Mu¨nchen | (2019). |     |     |     |
| -------- | ------- | --- | --- | --- |
[78] P. M. Kielar, A. Borrmann, Coupling spatial task solving models to sim-
| ulate complex | pedestrian | behavior      | patterns, in: Proceedings | of the 8th      |
| ------------- | ---------- | ------------- | ------------------------- | --------------- |
| International | Conference | on Pedestrian | and Evacuation            | Dynamics, 2016. |
doi:10.17815/CD.2016.11.
57