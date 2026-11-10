1
PedNStream: Scalable Network Flow Simulation for Pedestrian
Traffic Management
Weiming Mai∗, Dorine Duives and Serge Hoogendoorn
Abstract—Evaluating operational crowd management at net- At the operational level, Hänseler et al. proposed an op-
work scale requires simulations that can be run repeatedly timal crowd-control approach for a metro station [12], using
whileadaptinginterventionstochangingconditions.Microscopic
dynamic reductions of passenger flows at check-in gates and
models can represent detailed individual movement, but their
dynamic escalator reversal. More recently, Molyneaux et al.
computationalcostmaylimittheiruseinsuchrepeated,network-
scale evaluations. This paper presents PedNStream (Pedestrian [13], [14] introduced the concept of a Dynamic Pedestrian
Network Flow Simulation), an open-source, Python-native sim- ManagementSystem(DPMS),focusingonlocalizedinterven-
ulator for macroscopic pedestrian network simulation based tions such as flow separators, moving walkways, and gates
on the Link Transmission Model (LTM). PedNStream extends
in corridors, intersections, and entrances/exits. These studies
LTM-basedpedestrianmodelswithstochasticlinkdynamicsthat
demonstratethevalueofcontrol-orientedpedestrianmodeling,
represent local variation in pedestrian flow. It uses a utility-
basedroute-choicemodeltocapturehowpedestriansadjusttheir but they mainly address local or facility-level interventions.
route choices in response to congestion and control interven- For large-scale events, evacuations, festivals, or urban crowd-
tions as conditions change over time. The modular framework management settings, there remains a need for simulation
provides controller interfaces for gating, flow separation, and
tools that can evaluate control strategies repeatedly over large
route guidance. We evaluate PedNStream in a staged manner.
pedestrian networks in a rolling-horizon framework.
Synthetic scenarios verify key crowd-dynamics mechanisms, in-
cluding queue formation, spillback, congestion dissipation, and Meeting this need requires a model that combines com-
adaptive rerouting. Real-network experiments assess large-scale putational efficiency with a realistic representation of pedes-
behavior against observed pedestrian counts. A closed-loop case trian movement. High-resolution approaches, such as agent-
studydemonstratescontrollerintegration,andaruntimeanalysis
basedmicroscopicmodelsandspatiallydiscretizedcontinuum
quantifies scalability. These results position PedNStream as an
models [10], [15], can capture detailed movement patterns
efficientandpracticaltestbedforlarge-scalepedestriannetwork
simulation and crowd management research. but are often too computationally expensive for repeated
simulations over large networks. Aggregate network mod-
Index Terms—Human mobility, link transmission model,
els offer greater efficiency, including discrete utility-based
pedestrian network simulation, crowd control
models [16], network flow optimization approaches [7], and
queueing-theoreticrepresentations[6].However,thesemodels
I. INTRODUCTION
weredevelopedprimarilyforplanning,evacuationanalysis,or
EFFECTIVE crowd management during large events en-
route-demand assignment rather than the repeated evaluation
sures pedestrian safety and prevents congestion. Sim-
of operational control strategies. The central challenge is
ulation methods have been developed over the years to
therefore to preserve the scalability of network models while
model crowd dynamics to aid infrastructure design and tac-
extending them to support realistic and responsive pedestrian
tical management (e.g., fencing and capacity limits). Broadly,
crowd-management applications.
these methods fall into three categories: microscopic, meso-
Recently, Lilasathapornkit & Saberi. [17] developed an
scopic[1]–[5],andmacroscopicformulationsthateithermodel
LTM-based dynamic pedestrian traffic assignment model for
pedestrian flow on networks [6]–[8] or describe pedestrian
bidirectional sidewalk networks. Although the model supports
movement as spatial-temporal continuous flow [9], [10]. The
large-scale simulation, its route-choice mechanism is based
third category is mesoscopic model, it provides a compro-
on dynamic user equilibrium (DUE), which assumes that
mise between the level of detail of the flow description and
pedestriansadapttowardconsistentroutechoicesbasedonex-
computational complexity for the simulation of large scale
periencedtravelconditions.Thisassumptionismoreplausible
scenarios[11].Mostexistingsimulationmodelsforpedestrian
in familiar or recurrent settings than in environments charac-
dynamics serve a descriptive purpose: they assist practitioners
terized by unfamiliar visitors, rapidly changing conditions, or
and policymakers in evaluating the effects of infrastructural
active crowd-management interventions. In such cases, route
changes.Thesetoolsprovideinsightsintohowcrowdsbehave
choices may be more heterogeneous, stochastic, and directly
under specific conditions, but they are typically designed for
influenced by guidance or control actions.
offline scenario evaluation rather than real-time, operational-
The model also retains several assumptions inherited from
level control, where network states must be repeatedly ob-
vehicular LTM formulations. It does not explicitly represent
served and interventions updated during the simulation.
stochastic pedestrian behaviors, such as temporary stops for
Weiming Mai, Dorine Duives and Serge Hoogendoorn are with activities, nor variations in walking speed across individuals
the Department of Transportation and Planning, Delft University or groups. These omissions may lead to overly regular flow
of Technology, Delft, Netherlands. (e-mail: w.m.mai@tudelft.nl;
patterns and limit the model’s ability to reproduce the vari-
d.c.duives@tudelft.nl;s.p.hoogendoorn@tudelft.nl).
∗:Correspondingauthor. ability observed in operational crowd environments.
6202
luJ
22
]IA.sc[
3v12010.7062:viXra

2
TABLEI
POSITIONINGOFPedNStreamRELATIVETOREPRESENTATIVEOPEN-SOURCESIMULATIONTOOLS.THECOMPARISONHIGHLIGHTSTHETRADE-OFF
BETWEENMODELINGRESOLUTIONANDAPPLICATIONSCALE.Limited:CONTROLISNOTAPRIMARYUSECASE;Indirect:CONTROLISFEASIBLEVIA
EXTERNALAPIS/WRAPPERS;Direct:NATIVEFORMULATIONFORITERATIVE,LEARNING-BASED,ORREAL-TIMECONTROLOPTIMIZATION.
Tool Level TypicalScale PrimaryModelingFocus Closed-loopControl
JuPedSim[18] Microscopic Facility/Local Individuallocomotion Limited
Vadere[19] Microscopic Facility/Local High-fidelitycrowd/evacuationdynamics Limited
SUMO[20] Micro/Meso Urban/Network Multimodaltraffic Indirect
MATSim[21] Micro/Meso Urban/Regional Large-scaletraveldemand Indirect
PedNStream Macroscopic Urban/Network Flow-basednetworkdynamicsforcontroloptimization Direct
To address these limitations, we developed PedNStream, TABLEII
an open-source Python framework for efficient, network- MAINNOTATIONUSEDINTHEMODEL.
scale pedestrian simulation and control-oriented experimenta-
Symbol Definition
tion. Designed for urban networks and large event settings,
the framework supports the repeated evaluation of crowd- t,∆t Timeindexandstepsize.
i,j Linkindices(oppositedirectionswhen
managementinterventions,includingcrowdredirection,capac-
paired).
ityadjustment,andflowseparation.AssummarizedinTableI, n Nodeindex.
PedNStream complements existing high-resolution pedestrian Ui(t),Vi(t) Cumulativeinflowandoutflowonlinki.
simulators and large-scale travel-demand models by focusing
Si(t),Ri(t) Sendingandreceivingflowsonlinki.
specifically on macroscopic pedestrian-network dynamics and
Ci,Li,wi,Ai Capacity,length,widthandareaoflinki.
T f ,Tω,T(t) Free-flow,shockwave,andrealizedtravel
closed-loop crowd management. timeinphysicalunits.
This paper makes three contributions. First, it extends the τ f ,τω,τ(t) Correspondingtravel-timedelaysin
simulationsteps.
LTM-based pedestrian model of Lilasathapornkit et al. [17]
ki,kj Directionaldensities.
with stochastic, diffusive link dynamics [22] and a utility- kjam,kc Jamandcriticaldensity.
based route-choice formulation for heterogeneous, adap- Xi(t) Numberofpedestrianswithheldonlinki
byactivityattimet.
tive responses. Second, it implements these components in
PedNStream, an open-source, modular simulator for macro-
U
ℓ
Utilityofdownstreamlinkℓ.
P(ℓj |ℓi),pij Turningfractionfromlinkitoj.
scopic pedestrian networks with controller interfaces and qn Flowfromitoj atnoden.
ij
baseline gate controllers.1 Third, it evaluates the framework F,γ,p rel ,pactivity Diffusioncoefficient,diffusioncalibration
parameter,releaseprobability,andactivity
through synthetic mechanism tests, partial real-network count
probability.
reconstruction, closed-loop controller experiments, and run-
time analysis.
The remainder of this paper is organized as follows. Sec-
Lilasathapornkit & Saberi [17]. Building on these formula-
tion II presents the pedestrian link dynamics. Section III
tions, we introduce the link-model refinements implemented
describes route choice and node flow assignment. Section IV
inPedNStream,includingtime-varyingtraveltimes,widthand
introduces the simulation framework and controller interface.
area-based capacity constraints, occupancy-dependent bound-
Section V reports the synthetic scenario evaluation, and Sec-
ary demand, and stochastic pedestrian flow dynamics. To-
tion VI presents the real-network cases. Section VII con-
gether, these components determine the sending and receiving
tains the crowd-management case study and runtime analysis.
flows of each link, while route choice and node level flow
Finally, Section VIII concludes the paper. The appendices
assignment are described in the subsequent sections. Table II
describe the software architecture and the baseline gate con-
summarizes the main notation used throughout the model
trollers.
description.
II. LTM-BASEDPEDESTRIANLINKDYNAMICS
A. The Link Transmission Model
This section presents the link-level pedestrian-flow dynam-
Yperman et al. [24] proposed the LTM model, a dynamic
ics used in PedNStream. We first introduce the standard Link
network-loadingmodelforvehiculartraffic,derivedfromfirst-
Transmission Model (LTM), a link-based cumulative-flow
order kinematic-wave theory [25] and the principle of flow
representation of the first-order LWR kinematic-wave model
conservation.LTMconsistsoftwocoupledcomponents:alink
andflow-conservationprinciple.Wethenreviewtheextension
model that captures the evolution of traffic states within each
of LTM to bidirectional pedestrian movement proposed by
link,andanodemodelthatdeterminestheadmissibletransfer
1Thesourcecode,documentation,andinstallationinstructionsarepublicly of flow between connected links.
availableat[23]. Ateachtimestep,thelinkmodeldetermineshowmuchflow
canleavealink(sendingflow,i.e.,upstreamdemand)andhow

3
much flow can enter a link (receiving flow, i.e., downstream from the counter-directional link. The modified components
supply).Theactualtransferacrossalinkboundaryistherefore are highlighted in blue in the following equations:
limited by both quantities. Let T and T denote the free-
f ω S (t)=U (t−τˆ (t))−V (t−∆t), (3a)
flowandshockwavetraveltimesinphysicalunits,respectively. i,boundary i f i
Their corresponding integer delays are τ f = round(T f /∆t) R i,boundary (t)=V i (t−τ ω )+k jam L i
and τ ω =round(T ω /∆t). For a simulation step of length ∆t, −U i (t−∆t)−S j (t). (3b)
thesendingflowfromanupstreamlinkioverthetimeinterval
In the above equations, S (t) denotes the sending flow of the
(t−∆t,t] is computed as follows: j
counter-directional stream j at time step t. The effective free-
S i,boundary (t)=U i (t−τ f )−V i (t−∆t), (1a) flow travel time is written as Tˆ f (t) = L i /vˆ f (t) in physical
S i,link (t)=C i ∆t, (1b) time units and τˆ f (t)=round(Tˆ f (t)/∆t) in simulation steps.
To calculate the effective free-flow speed vˆ (t), they first
S (t)=min(S (t),S (t)). (1c) f
i i,boundary i,link
calculate ρ , as the ratio of the density of the reference
i
Here, U (t) and V (t) denote the cumulative inflow and direction i to the density of the opposite direction j in a
i i
outflow of link i up to time t, respectively, and C is the bidirectional stream: ρ (t) = ki(t) . This term captures
i i ki(t)+kj(t)
flow capacity of the link. In the standard LTM, the capacity the relative dominance of the forward-direction flow.
is treated as a fixed link-level bound. The term S i,boundary (t) The effective free-flow speed is then calculated as vˆ f (t)=
represents the amount of flow that reaches the downstream ρλ(t)v , where v is the nominal free-flow speed of the link
i f f
boundary of link i after the free-flow delay τ f , whereas i, k i and k j are the densities of both directions, respec-
S i,link (t) imposes the link-capacity limit. Hence, the sending tively. λ is a calibration parameter. Although this formulation
flow S i (t) is the minimum of these two quantities. Corre- produces a time-varying free-flow speed, it depends on the
spondingly, the receiving flow is written as relative directional intensities rather than the total link den-
sity. Consequently, identical directional proportions yield the
R (t)=V (t−τ )+k L −U (t−∆t), (2a)
i,boundary i ω jam i i same effective free-flow speed at different congestion levels,
R (t)=C ∆t, (2b)
i,link i while unidirectional flow retains the nominal free-flow speed
R (t)=min(R (t),R (t)), (2c) regardless of its density.
i i,boundary i,link
where R (t) represents the space available for new
i,boundary
inflow at the upstream boundary of link i. It is determined by C. Refinements to the Pedestrian LTM
three terms: the cumulative outflow shifted by the shockwave To address these limitations and better represent pedestrian
delay τ , the maximum storage k L , and the cumulative movement, PedNStream introduces four refinements to the
ω jam i
inflow already admitted into the link. The term R (t) bidirectional pedestrian LTM: (i) a boundary sending flow
i,link
imposes the link-capacity limit. Here, k denotes the jam based on realized travel time, which responds to total within-
jam
density, i.e., the density at which the link is fully occupied link congestion rather than only the relative directional inten-
and pedestrian movement becomes negligible. sities;(ii)awidth-dependentdischargecapacitythatrepresents
theeffectofusablewalkingwidth;(iii)anareaandoccupancy-
based receiving constraint that accounts for two-dimensional
B. Link Transmission Model for Pedestrian Dynamics
shared space; and (iv) a stochastic sending constraint that
The standard LTM provides the cumulative-flow and
representsvariabilityinwalkingspeeds,localinteractions,and
demand–supply framework used to propagate flow through
pedestrian activities. In the equations below, purple denotes
the network. However, its conventional vehicular formulation
components introduced in PedNStream, whereas blue denotes
assumes fixed free-flow travel times and does not explicitly
the opposing-flow term retained from the model of Lilasatha-
represent interactions between opposing pedestrian streams.
pornkit et al.
Therefore,Lilasathapornkitetal.[17]proposedabidirectional
a) Time-varyingboundarysendingflow.: Wefirstreplace
pedestrian LTM that adapts the standard formulation to ac-
the effective free-flow travel time in Equation 3a with the
count for these interactions.
time-varyingrealizedtraveltimeT(t).Expressedinsimulation
Insteadofusingtheconstantfree-flowspeed,theyintroduce
steps, this delay is τ(t)=round(T(t)/∆t). The correspond-
theeffectivefree-flowspeedvˆ (t)ofalinkithatisinfluenced
f ing raw boundary sending flow is
by the density of its counter-directional link j. This change
allowsthemodeltoadapttoactualtrafficconditions,andtravel S˜ (t)=U (t−τ(t))−V (t−∆t), (4)
i,boundary i i
time is no longer a constant. Another adjustment modifies
which allows the sending boundary to respond to the pre-
the boundary conditions, particularly the receiving flow, as
vailing within-link congestion state rather than relying on a
shown in Equation 3b. The key idea is that the number of
directional-ratio-based effective free-flow travel time.
pedestriansenteringadownstreamlinkisconstrainednotonly
This time-varying delay creates a practical issue during the
by congestion within the link but also by the opposing flow
initial simulation stage and under severe congestion. In these
cases, τ(t) may exceed the elapsed horizon, making the de-
layedindext−τ(t)non-positiveandtherawcumulative-count
difference in Equation 4 unreliable. We therefore compute

4
T(t) as a moving average of the instantaneous link travel D. Stochastic Flow Modeling
time, so that τ(t) changes gradually, and clip S˜ (t)
i,boundary This subsection details the stochastic sending constraint
to remain non-negative. We then blend this delayed demand
introduced in Equation 9. The stochastic term is designed
with the current link occupancy using
to capture variability in pedestrian movement that is not
(cid:18) k(t)−k (cid:19) represented by the deterministic LTM alone. Under free-flow
ξ (t)=clip c,0,1 , (5)
i k −k conditions (i.e. density lower than k c ), we use the crowd-
jam c
diffusion model [22], [26] to represent dispersion in walking
where k(t) is the current link density and k is the critical
c speeds. Let t denote the current simulation-step index, let
density. The resulting boundary sending flow is
qˆ (t) denote the upstream inflow available to traverse the
↑
S i,boundary (t)=ξ i (t)N i (t)+ (cid:0) 1−ξ i (t) (cid:1) S˜ i,boundary (t), (6) link, let qˆ ↓ (t) denote the resulting downstream outflow, and
let τ(t) = round(T(t)/∆t) be the realized link travel time
where N i (t) is the number of pedestrians currently on link i. expressed in simulation steps. The diffused downstream flow
When k(t) ≤ k c , the model follows the delayed cumulative- is then computed as
count demand. As the density approaches k , it shifts
jam
t−τ(t)−1
smoothlytowardtheoccupancy-baseddemand,therebyavoid- (cid:88) (cid:0) (cid:1)m
qˆ (t)= F(t) 1−F(t) qˆ (t−τ(t)−m). (10)
ing unrealistically low or unstable sending demand under ↓ ↑
m=0
severe congestion.
b) Width-dependentdischargecapacity: Torepresentthe where F(t) = 1 is the time-dependent diffusion coef-
1+γT(t)
two-dimensional nature of pedestrian discharge, we interpret ficient, γ is a calibration parameter, and T(t) is the realized
C as the capacity of link i per unit width. The link sending link travel time in physical units. This formulation distributes
i
capacity is therefore the release of a cohort over several subsequent time steps.
Larger travel times or larger values of γ therefore produce
S (t)=C w ∆t, (7)
i,link i i a more dispersed downstream outflow profile. As illustrated
where w is the usable discharge width. Thus, narrowing the in Figure 1, when γ = 0, the downstream outflow is nearly
i
available width reduces the number of pedestrians that can a time-shifted copy of the inflow, whereas larger values of γ
leave the link during a simulation step, whereas widening it flattenthepeakandspreadthedischargeoveralongerinterval.
increases the admissible discharge. For t ≤ τ(t), no cohort has completed the realized
c) Area and occupancy-based receiving constraint: link traversal. The diffused downstream flow, and hence the
Pedestrian movement occupies two-dimensional space, so stochastic sending flow in the free-flow regime, is set to zero.
downstream storage is determined by usable area rather than
link length alone. We define the boundary receiving flow as
R (t)=V (t−τ )+k A
i,boundary i ω jam i
10
−U (t−∆t)−N (t)−S (t), (8) i j j
8
where A is the usable area of link i, and hence k A
i jam i
is its maximum pedestrian storage. The term N j (t) is the 6
occupancy of the counter-directional link j and accounts for
4
the physical space already occupied by pedestrians moving in
the opposite direction. The term S j (t) retains the opposing- 2
flow boundary constraint from the preceding bidirectional
0
formulation. Together, these terms prevent the admitted flow 0 100 200 300 400
Time (s)
from exceeding the shared usable space.
d) Stochastic sending constraint: Finally, we introduce
S (t) to represent variability arising from heteroge-
i,stochastic
neouswalkingspeeds,localinteractions,andpedestrianactiv-
ities. The realized sending flow is bounded by the boundary
demand, the width-dependent capacity, and this stochastic
constraint:
(cid:16)
S (t)=min S (t),S (t),
i i,boundary i,link
(cid:17)
S (t) . (9)
i,stochastic
Allsendingandreceivingquantitiesareclippedtoremainnon-
negative. The next subsection describes how S (t) is i,stochastic
computed under free-flow and congested conditions.
)s
01
/
sdep(
tnuoC
Inflow Outflow, γ=0 Outflow, γ=0.01
Fig.1. Illustrationoftheeffectofthediffusionparameterγ ondownstream
outflow under free-flow conditions. Larger γ values produce a broader and
lower-peakedoutflowprofile.
Under congested conditions, PedNStream shifts from the
diffusion model to a stochastic release model. The free-flow
diffusion model disperses cohort arrival times but does not
represent the possibility that pedestrians who are eligible to
leave a link may fail to discharge because of local crowd
interactions,speedadjustments,orcompetitionforlimitedexit
space. We therefore treat each of the n (t)=⌊S (t)⌋
i i,boundary
eligible pedestrians as an independent Bernoulli release trial
with probability p . The number released during step t
rel
then follows a binomial distribution. Rather than treating this

5
probability as fixed, we relate it to the congestion weight in III. ROUTECHOICEANDNODEFLOWASSIGNMENT
Equation 5:
After the sending and receiving flows of each link have
(cid:0) (cid:1) beendetermined,twofurtherstepsarerequiredateverynode.
p (t)=p − p −p ξ (t), (11)
rel max max min i
First, the route choice model determines how the flow on
where p min and p max are user-configurable scenario bounds. each upstream link should be divided among the feasible
Thus, the release probability equals p max at the onset of downstream links. Second, the node model converts these
congestionanddecreasessmoothlytowardp min asthedensity desired turning fractions into feasible movement flows under
approaches k jam . In the experiments reported here, we use the sending and receiving constraints. This section presents
p min = 0.8 and p max = 1. This formulation bounds the these two connected components.
realized outflow between 0 and n (t), captures both reduced
i
discharge efficiency and step-to-step variability, and gives p
rel A. Dynamic Route Choice with Utility
a direct interpretation as the conditional probability that an
Route choice must respond to time-varying congestion and
eligible pedestrian is released during the current time step.
control actions. We therefore introduce a dynamic utility-
In either regime, if activity behavior is enabled, a second
based route-choice model, following [3]. At each simulation
binomial draw with probability p is applied to the
activity
step, the model evaluates the feasible downstream links for
preliminary stochastic sending flow. This draw represents
every origin–destination (OD) pair, converts their attributes
pedestrians who would otherwise be able to leave but remain
into aggregate utility scores, and maps these scores to turning
on the link to perform activities. Sampling from the prelimi-
fractions.
nary sending flow ensures that activity-related retention does
For each OD pair, we first generate k shortest candidate
not exceed the number otherwise available for discharge.
paths. At a node, a downstream link is feasible if it belongs
Theseparametersarenottreatedasuniversalconstants.The
to at least one candidate path for that OD pair. Each feasible
diffusion coefficient γ controls free-flow dispersion and can
link is associated with a configurable attribute vector, which
be calibrated to observed flow dynamics [22]. In contrast, the
may include remaining distance, current travel time, comfort,
bounds p and p and the activity probability p
min max activity
congestion, and control attributes. Users can also include
are scenario-level parameters that allow users to specify
scenario-specificattributes,suchasactivityspacesorgreenery.
the density-dependent congested-flow discharge and activity-
Here, “utility” denotes an aggregate score used to rank
relatedretention.Userscanvarytheseparameterstoconstruct
feasiblelinksandallocatetheflowofeachODpair.Itisnota
behavioral scenarios and evaluate the sensitivity of simulation
behavioral utility sampled for each pedestrian. We denote the
or control outcomes. Algorithm 1 summarizes the stochastic
utility score of link ℓ for OD pair π at time t by Uπ(t):
sending-flow calculation at a link. ℓ
Uπ(t)=θTxπ(t)+η (t). (12)
Algorithm 1 Stochastic sending flow update at link i ℓ ℓ ℓ
Require: Parameters∆t,γ,k ,k .Probabilityp ,p ∈ The vector xπ(t) contains the observed link attributes that
c jam min max ℓ
[0,1], and p ∈[0,1] are dependent on π, and θ contains their coefficients. The
activity
1: procedure CALSENDINGFLOW(t) ▷ t = current time signs and magnitudes of these coefficients determine how
step each attribute affects the allocation. For example, distance
2: k(t)←k i (t)+k j (t) and travel time normally have negative coefficients, whereas
(cid:18) T(t) (cid:19) comfort has a positive coefficient. The term η (t)∼N(0,σ2)
3: τ(t)←round ℓ
∆t is a temporary shock shared at the link level. It captures
4: if t<τ f then ▷ initial stage conditions absent from the observed attributes, such as a
5: return S i (t)←0 temporary obstruction or a change in collective perception.
6: end if Attimet,theshockchangestheutilityscoreforallaggregate
7: Compute S i,boundary (t) according to Equation 6. flow considering link ℓ.
8: Compute S i,link (t) according to Equation 7. Let ℓ ↑ denote the upstream link, ℓ ↓ a feasible downstream
9: if k(t)≤k c then ▷ free-flow regime link, and π an OD pair in P od . We map the utility scores
10: S i,stochastic (t)←crowd_diffusion(τ(t),γ) to downstream link choice for each OD pair using a softmax
11: else ▷ congested regime allocation rule:
12: Compute p rel with Equation 11. exp (cid:0) Uπ(t) (cid:1)
13: S i,stochastic (t)∼Bin(⌊S i,boundary (t)⌋,p rel ) P t (ℓ ↓ |ℓ ↑ ,π)= (cid:80) e ℓ x ↓ p (cid:0) Uπ(t) (cid:1) , (13)
14: end if ℓ′∈Dπ(ℓ↑) ℓ′
15: if p activity >0 then ▷ activity effect where Dπ(ℓ ) denotes the downstream links from ℓ that are
↑ ↑
16: X i (t)∼Bin(⌊S i,stochastic (t)⌋,p activity ) feasible for OD pair π. Although written as a probability,
17: S i,stochastic (t)←S i,stochastic (t)−X i (t) P (ℓ | ℓ ,π) is implemented directly as the fraction of the
t ↓ ↑
18: end if macroscopic flow for OD pair π assigned to ℓ . The model
↓
19: Update S i (t) with Equation 9. does not generate individual choices. A link with a higher
20: end procedure utility score receives a larger share of the flow, and the shares
Ensure: S (t)
i over all feasible downstream links sum to one.

6
Because several OD pairs can be present on the same simulation pipeline. Figure 3 shows how these components
upstreamlink,wecombinetheirfractionstoobtaintheturning exchange information during a simulation. The main text
fraction used by the node model: presents this conceptual framework and its control interface.
(cid:88) Detailsofthesoftwarestructureandscenarioconfigurationare
P (ℓ |ℓ )= P (ℓ |ℓ ,π) P (π |ℓ ). (14)
t ↓ ↑ t ↓ ↑ t ↑ provided in Appendix A.
(cid:124) (cid:123)(cid:122) (cid:125) (cid:124) (cid:123)(cid:122) (cid:125)
π∈PodlinkchoicegivenOD
ODratio
Here, P (π | ℓ ) is the proportion of flow on ℓ associated A. Overall Simulation Framework
t ↑ ↑
with OD pair π. It is calculated from the OD demand at time As shown in Figure 3, the pipeline begins with the Simula-
t.Equation14thereforecombinestheutilityallocationsforall tion Input phase. A scenario specifies the network dynamics,
OD pairs into one turning fraction for each movement from including link-specific fundamental diagrams (FDs) and the
an upstream link to a downstream link. networkadjacencymatrix.Italsodefinestheroutesetthrough
temporal OD demand and the K shortest paths between OD
C C C D E ... D pairs. After initialization, PedNStream repeats the dynamic
loading process over t = 1,...,T . At each time step,
max
A B D B ... the route choice module updates turning fractions, the node
E A model assigns flows between connected links, and the link
model updates flow, density, and walking speed. At each
control interval, the controller receives the updated network
state and uses selected state variables to adjust route guidance
or physical capacities. These actions take effect in the next
loading step, closing the feedback loop. The same workflow
can therefore be used to evaluate different traffic models and
Fig.2. RoutechoiceusingutilityatnodeB.TheutilityscoresforeachOD
pairdeterminethefractionsassignedtodownstreamlinks.Thesefractionsare control strategies.
thenweightedbytheODflowproportionsoneachupstreamlink.
B. Controller Layer and Control Device Design
The computation is illustrated in Figure 2. The left panel
showsanetworkwithtwooriginsandthreedestinations.Node The controller layer provides a common observation and
B lies on the candidate paths of six OD pairs. To determine action interface for closed-loop experiments. At each control
the turning fraction from link A–B to link B–C, we first interval, a controller receives selected network states, such
identify the OD pairs for which this movement is feasible. as link densities, flows, or travel times. It then returns an
WethencomputetheirfractionsfromutilityusingEquation13 action that changes a physical or operational parameter of the
and weight them by the corresponding OD proportions using network.Theactionisclippedtoitsfeasiblerangeandapplied
Equation 14. beforethenextnetworkloadingupdate.Thisinterfacesupports
rule-based, optimization-based, and learning-based controllers
withoutembeddingaspecificcontrolmethodinthepedestrian
B. Flow Assignment at Nodes
flow model.
The route choice model provides the turning fraction pn
ij In PedNStream, controllers act by adjusting physical device
from upstream link i to downstream link j at node n. The
settings,especiallytheavailablepassagewidth[14].Weimple-
node model then determines the realized movement flow qn
ij ment two complementary device abstractions, the Gater and
from the sending and receiving flows. For the simulations in
the Separator, as illustrated in Figure 4. They represent two
this paper, we use the direct allocation rule from [24]:
common forms of operational intervention. A Gater regulates
(cid:32) (cid:33) movement through an intersection or access point, while a
pnSn
qn =min ij i Rn, pnSn , (15) Separator reallocates shared street space between walking
ij (cid:80) pnSn j ij i
l∈In lj l directions along a link. Together, they allow the framework
where I is the set of incoming links at node n, Sn is the to test both flow regulation and directional space allocation
n i
sending flow of link i, and Rn is the receiving flow of link j. without prescribing an exact pedestrian flow.
j
The two devices are integrated directly into the model’s
The rule distributes the available downstream space according
link structure, where each walking direction is represented
to the turning fractions and upstream demand. PedNStream
as a distinct unidirectional link, allowing opposing directions
also provides an optional flow maximization formulation for
to share the same physical street space. A Gater operates
evacuation scenarios [17]. It maximizes node throughput sub-
at the entrance or exit of a link, dynamically adjusting its
ject to the sending, receiving, and turning fraction constraints
width to modify the sending or receiving capacity according
and can be selected through the configuration file.
to Equation 7, which indirectly influences route allocation.
Conversely, a Separator adjusts the width split between two
IV. SIMULATIONFRAMEWORKANDCONTROL
opposing links, thereby altering their effective operational
INTEGRATION
areasandmitigatingbidirectionalinterference.Todemonstrate
PedNStream combines the link dynamics, route choice,
this interface, we implement both rule-based and pressure-
node flow assignment, and controller interfaces in a repeated
based gate controllers as interpretable examples; both variants

7
Controller Intervention
Simulation Input Dynamic Loading Step Network Traffic State at Time T
Network Dynamics Setup
|     |     | 0 1 | 0 1 |     | Link: Supply-Demand Calculation |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1 0 1 0
Link Capacity
0 1 0 1
1 0 1 0
|     | Density |     |     |     | Node: Pedestrian Flow Assignment |     |     |     |     |     |     |     |     |     |
| --- | ------- | --- | --- | --- | -------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Controller: Perceive
| -Link-Specific FD    |     | -Network Adjacency Matrix |     |      |     |     |     |     |               |     |     |     |     |                   |
| -------------------- | --- | ------------------------- | --- | ---- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | ----------------- |
|                      |     |                           |     |      |     |     |     |     |               |  &  |     |     |     | Nod e s   T y p e |
| Route Set Generation |     |                           |     | Init |     |     |     |     | Make Decision |     |     |     |     |                   |
    O r i g in s
|     |     |     |     |     | Determ i n e d |  T u rning  |     |     |     |     | T   |     |     |       D e st in a tions |
| --- | --- | --- | --- | --- | -------------- | ----------- | --- | --- | --- | --- | --- | --- | --- | ----------------------- |
|     |     |     |     |     | Fr a c t io    | n s         |     |     |     |     |     |     |     |       Re g u la r       |
Upstream
Simulation outputs:
-In/out Flow at Nodes
|     |     |     |     |     |     |     | Downstream | Route Choice |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------------ | --- | --- | --- | --- | --- | --- |
-Link-level: Flow, Density, Speed, # of Peds
| -K-shortest Paths between OD  |     |                     | Time |     |     |     |     |     |     |     |     |     |     |     |
| ----------------------------- | --- | ------------------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pairs                         |     | -Temporal OD Demand |      |     |     |     |     |     |     |     |     |     |     |     |
T+1
Fig.3. SimulationframeworkofPedNStream.Thecontrollerobservestheupdatednetworkstateandmodifiesthecontrolvariablesusedinthenextloading
step.
| A. Gater |     |     | B. Separator |     |     |     |     |                   |     |                      |     |           |     |                       |
| -------- | --- | --- | ------------ | --- | --- | --- | --- | ----------------- | --- | -------------------- | --- | --------- | --- | --------------------- |
|          |     |     |              |     |     |     |     | (a) Long Corridor |     | (b) Branching Queues |     | (c) Spike |     | (d) Six Intersections |
Adjustable gate width
Adjustable corridor width
|                 |         |                |     | Pedestrian moving direction |               |     |           | Fig.5. | Foursyntheticnetworks. |     |     |     |     |     |
| --------------- | ------- | -------------- | --- | --------------------------- | ------------- | --- | --------- | ------ | ---------------------- | --- | --- | --- | --- | --- |
| Fig. 4. Control | devices | in PedNStream. |     | (A) A                       | gater changes | the | available |        |                        |     |     |     |     |     |
widthatalinkentranceorexittoregulateflowthroughanode.(B)Aseparator TABLEIII
SYNTHETICNETWORKDESIGNSANDSCENARIOFOCUS
| allocates the | available | street width | between | the | two walking | directions | and |     |     |     |     |     |     |     |
| ------------- | --------- | ------------ | ------- | --- | ----------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
reducesbidirectionalinterference.
|     |     |     |     |     |     |     |     | NetworkDesign |     |     | ScenarioFocus |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | ------------- | --- | --- | --- |
Pedestriansenterfrombothendsto
LongCorridor(Fig.6(a))
evaluatebidirectionalflowinteractions.
| observe local | densities    | to output |     | target gate | widths, | with | their |                  |     |     |                                     |     |     |     |
| ------------- | ------------ | --------- | --- | ----------- | ------- | ---- | ----- | ---------------- | --- | --- | ----------------------------------- | --- | --- | --- |
|               |              |           |     |             |         |      |       | Branching        |     |     | Adownstreambottleneckisintroducedto |     |     |     |
| detailed      | formulations | provided  | in  | Appendix    | B.      |      |       |                  |     |     |                                     |     |     |     |
|               |              |           |     |             |         |      |       | Queues(Fig.6(b)) |     |     | examinequeueformationandspillback.  |     |     |     |
Asuddendemandsurgecausesintersection
Spike(Fig.6(c))
V. SYNTHETICSCENARIOEVALUATION blockage,testingcongestionrecovery.
|          |          |            |     |     |             |           |     | Six                     |     |     | Dynamicroutechoiceisevaluatedunder |     |     |     |
| -------- | -------- | ---------- | --- | --- | ----------- | --------- | --- | ----------------------- | --- | --- | ---------------------------------- | --- | --- | --- |
| We first | evaluate | PedNStream |     | on  | four simple | synthetic |     |                         |     |     |                                    |     |     |     |
|          |          |            |     |     |             |           |     | Intersections(Fig.6(d)) |     |     | time-varyingtrafficconditions.     |     |     |     |
wolF networks. Each scenario focuses on a specific flow pattern:
interactionbetweenoppositeflows,queueformationandspill-
back, recovery after a demand surge, or route changes under reducing walking speeds and causing congestion to form and
congestion. Examining these patterns separately helps deter- propagate toward both entrances. This result shows that the
mine whether the simulator produces the expected behavior model captures interference and queue formation in bidirec-
dnameD
before it is applied to larger networks. The four scenarios are tional pedestrian flow.
summarized in Table III. Branching Queues: With the back gate of link 2–3 narrowed
|     |     |     |     |     |     |     |     | to 0.5 | m, pedestrians |     | accumulate | on link | 1–2 | between 300 s |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | -------------- | --- | ---------- | ------- | --- | ------------- |
A. Scenario and Network Design and 3000 s, as shown in Figure 6(b). The resulting queue
|     |     |     |     |     |     |     |     | propagates |     | upstream | into links | 0–1 and | 4–1. | When the gate |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | -------- | ---------- | ------- | ---- | ------------- |
The synthetic network layouts are shown in Fig. 5, and is reopened at 3000 s, the queue gradually dissipates and the
| representative     | simulation  |               | snapshots | are     | shown    | in Figure  | 6.    |         |           |                |              |                  |        |               |
| ------------------ | ----------- | ------------- | --------- | ------- | -------- | ---------- | ----- | ------- | --------- | -------------- | ------------ | ---------------- | ------ | ------------- |
|                    |             |               |           |         |          |            |       | network | returns   | toward         | normal       | flow conditions. |        | These results |
| In all cases,      | red         | nodes denote  |           | origins | and pink | nodes      | de-   |         |           |                |              |                  |        |               |
|                    |             |               |           |         |          |            |       | show    | how a     | local capacity | restriction  | can              | cause  | queue growth  |
| note destinations. |             | For scenarios |           | with OD | pairs,   | PedNStream |       |         |           |                |              |                  |        |               |
|                    |             |               |           |         |          |            |       | and     | spillback | through        | the upstream | network.         |        |               |
| precomputes        | multiple    | shortest      | paths     | to      | enable   | dynamic    | route |         |           |                |              |                  |        |               |
|                    |             |               |           |         |          |            |       | Spike:  | After     | the demand     | surge,       | pedestrians      | become | blocked       |
| choice during      | simulation. |               |           |         |          |            |       |         |           |                |              |                  |        |               |
aroundintersection3,andnear-gridlockformsatt=5000sin
| Long Corridor: |            | As shown     | in Figure | 6(a),     | the  | two opposing |        |           |        |                   |                |            |               |                  |
| -------------- | ---------- | ------------ | --------- | --------- | ---- | ------------ | ------ | --------- | ------ | ----------------- | -------------- | ---------- | ------------- | ---------------- |
|                |            |              |           |           |      |              |        | Figure    | 6(c).  | Congestion        | then gradually |            | eases because | stochas-         |
| streams        | initially  | move under   | near      | free-flow |      | conditions.  | As     |           |        |                   |                |            |               |                  |
|                |            |              |           |           |      |              |        | ticity    | in the | sending flow      | creates        | additional | movement      | oppor-           |
| demand         | increases, | they compete |           | for the   | same | corridor     | space, |           |        |                   |                |            |               |                  |
|                |            |              |           |           |      |              |        | tunities. | This   | result represents | the            | assumption |               | that pedestrians |

8
(a)
(b)
(c)
(d)
Fig.6. Simulationsnapshotsforfoursyntheticnetworks.(a)Longcorridor.(b)Branchingqueues.(c)Spike.(d)Sixintersections.
can occasionally move through local gaps even under severe does not explicitly account for interactions between opposing
congestion. streams. In contrast, both PedNStream and the bidirectional
Six Intersections: For pedestrians travelling from node 1 to LTM show direction-dependent flow patterns, where the out-
node 5, the route utility combines distance, link density, and flowinonedirectionisinfluencedbytheinflowintheopposite
capacity. Initially, they choose the shortest path through link direction. Compared with the bidirectional LTM, PedNStream
1–3. After the front gate of link 1–3 is narrowed to 0.1 m produces smoother and less oscillatory flow patterns because
at 1100 s, a larger share reroutes toward link 3–2. These of the added stochastic and diffusion effects.
flow shifts are consistent with the route-utility formulation in Figure8providesasecondcomparisonintheSpikenetwork
Section III-A. under near-gridlock conditions. In this case, link 4–3 reaches
| Overall, | these | experiments | show | that | PedNStream | can re- |     |     |     |     |     |     |
| -------- | ----- | ----------- | ---- | ---- | ---------- | ------- | --- | --- | --- | --- | --- | --- |
jamdensityafterapproximately2800s(seeFigure6(c)),after
produce key pedestrian traffic phenomena, including bidi- whichthedemandonthatlinkdropstozero.Accordingly,the
rectional interference, queue spillback, congestion recovery, inflow of link 4–3 also drops to zero, as shown in the left
and adaptive routing, while responding realistically to control column of Figure 8. The standard LTM still shows relatively
interventions. The simulator’s flexibility supports systematic highinflowandoutflowonlink3–4,whichcarriespedestrians
| testing of | both | static network | designs |     | and dynamic | control |                 |            |     |                              |     |        |
| ---------- | ---- | -------------- | ------- | --- | ----------- | ------- | --------------- | ---------- | --- | ---------------------------- | --- | ------ |
|            |      |                |         |     |             |         | in the opposite | direction. |     | This implies unrealistically |     | uncon- |
strategies under various conditions. strained movement under severe congestion. By contrast, the
bidirectionalLTMalmostcompletelysuppressestheinflowon
B. Pedestrian Flow Pattern Comparison link3–4,indicatingthatnousablespaceremains.PedNStream
producesanintermediatebehavior:flowonlink3–4isstrongly
| To examine | the        | effect | of the  | proposed | link dynamics, | we       |          |             |           |               |             |         |
| ---------- | ---------- | ------ | ------- | -------- | -------------- | -------- | -------- | ----------- | --------- | ------------- | ----------- | ------- |
|            |            |        |         |          |                |          | reduced, | but a small | releasing | flow is still | maintained. | This is |
| compare    | the inflow | and    | outflow | patterns | generated      | by three |          |             |           |               |             |         |
models: the original LTM, PedNStream, and the bidirectional more consistent with the intended modeling assumption that
|         |        |          |          |     |       |              | pedestrians | can occasionally |     | squeeze through | local | gaps even |
| ------- | ------ | -------- | -------- | --- | ----- | ------------ | ----------- | ---------------- | --- | --------------- | ----- | --------- |
| LTM. We | select | the Long | Corridor | and | Spike | networks be- |             |                  |     |                 |       |           |
cause they isolate two key behaviors. The Long Corridor tests under highly congested conditions.
|              |         |          |     |            |          |         | Together, | these | examples | qualitatively | show | that |
| ------------ | ------- | -------- | --- | ---------- | -------- | ------- | --------- | ----- | -------- | ------------- | ---- | ---- |
| interactions | between | opposing |     | pedestrian | streams, | whereas |           |       |          |               |      |      |
PedNStreampreservesthebidirectionalinteractionmechanism
| the Spike | network | tests | flow behavior |     | under | near-gridlock |     |     |     |     |     |     |
| --------- | ------- | ----- | ------------- | --- | ----- | ------------- | --- | --- | --- | --- | --- | --- |
conditions. Figure 7 presents a representative link pair in the while producing smoother and more dispersed flow profiles
|     |     |     |     |     |     |     | because | of the added | stochastic | and diffusion | effects. |     |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------------ | ---------- | ------------- | -------- | --- |
LongCorridorscenario.Theleftandrightcolumnscorrespond
tothetwoopposingtraveldirections.IntheoriginalLTM,the
| two directions | exhibit | similar | flow | profiles | because | the model |     |     |     |     |     |     |
| -------------- | ------- | ------- | ---- | -------- | ------- | --------- | --- | --- | --- | --- | --- | --- |

9
20
10
0
MTL
]s 01/sdep[
wolF
Link 2-3 Link 3-2
Inflow 20 Outflow
10
0
20
10
0
maertSNdeP ]s 01/sdep[
wolF
20
10
0
20
10
0
0 500 1000 1500 2000 2500 3000
Time [s]
MTL-iB
]s 01/sdep[
wolF
20
10
0
0 500 1000 1500 2000 2500 3000
Time [s]
Fig.7. Qualitativecomparisonofinflowandoutflowpatternsonlinkpair2–
3/3–2intheLongCorridorscenario.Fromtoptobottom:LTM,PedNStream,
andbidirectionalLTM.
40
30
20
10
0
MTL
]s
01/sdep[
wolF
Link 4-3 Link 3-4
40
Inflow
Outflow 30
Jam period 20
10
0
40
30
20
10
0
maertSNdeP ]s
01/sdep[
wolF
40
30
20
10
0
40
30
20
10
0
0 2000 4000 6000 8000 1000012000
Time [s]
MTL-iB
]s
01/sdep[
wolF
To examine the simulated traffic dynamics in more detail,
we analyze two representative OD paths, 0–8 (north to south)
and 142–80 (east to west), shown in Figure 10a. The space-
time diagram for path 0–8 in Figure 10b shows that severe
congestionfirstemergesaround200–300malongthepathand
then gradually propagates upstream. This pattern is expected
when a downstream restriction, such as a narrow bridge or
conflicting movements at an intersection, discharges pedestri-
ansmoreslowlythantheyarrive.Pedestriansthenaccumulate
upstream, and the tail of the queue moves backward along
the path. The second diagram, Figure 10c, shows two wedge-
shaped congestion patterns that correspond to the two main
hotspotshighlightedinFigure10a.Together,thesepath-based
views provide a more detailed picture of how congestion
forms, propagates, and interacts with route structure in the
Delft network.
B. Partial Validation with Melbourne Count Data
After the synthetic tests, we use count data from the
Melbourne pedestrian counting system 2 to assess whether
PedNStream produces realistic aggregate flow patterns in an
urban network. The data contain counts but no OD demand
or turning-fraction information, so this is a partial validation
rather than a strict predictive test. Figure 11a shows the
sensor locations (blue markers) and simulated network nodes
(red points). At a representative location in Figure 11b, both
40
PedNStream and the bidirectional LTM follow the observed
30
count trend. PedNStream has a lower root mean square error
20
10 (RMSE = 16.6) than Bi-LTM (RMSE = 18.2), suggesting that
0 its stochastic link dynamics capture local fluctuations more
0 2000 4000 6000 8000 1000012000
Time [s] closely.
We evaluate the model using 92 Melbourne sensors. For
each observation budget (m∈{5,10,20}), we conduct seven
Fig. 8. Qualitative comparison of inflow and outflow patterns on link pair
4–3/3–4 in the Spike scenario under near-gridlock conditions. From top to runs using independent observed-sensor sets, generated with
bottom:LTM,PedNStream,andbidirectionalLTM. the fixed random seeds. In each run, the m selected sensors
are the only sensors whose count series are supplied to the
simulation. Each selected sensor is mapped to its associated
VI. REALNETWORKEVALUATION
network node and its directional count series is aggregated to
After the mechanism-level and comparative tests above, we
15-minute intervals and used as the corresponding directional
examine PedNStream on two real-world sidewalk networks
boundaryinflow.Theremaining92−msensorsareneverused
(Delft and Melbourne city centers) to assess whether the
as simulation inputs and form the spatial holdout set.
same model scales to larger, more heterogeneous settings and
For each held-out sensor, we compare the simulated and
remains broadly consistent with observed pedestrian counts.
observed counts in every 15-minute interval. We evaluate the
results using GEH [27], volume ratio, normalized root mean
A. Large-Scale Dynamics in Delft squareerror(NRMSE),andnormalizeddynamictime-warping
The Delft city centre network consists of 298 nodes and (NDTW) distance. The volume ratio measures differences
818 links. We simulate 500 steps (84 minutes) with a total in total flow, NRMSE measures count error, and NDTW
demand of 46,501 pedestrians. The resulting network state measures differences in the timing and shape of flow patterns.
is shown in Figure 9. For each OD pair, three paths are TableIVreportsthemeanandstandarddeviationacrossseven
precomputed to generate the routes set. The simulation result runs.
showsthatPedNStreamcanrepresentnetwork-widepedestrian We use 24 hours of minute-level data, from 15:55 on
propagation and the emergence of localized congestion. After May 24, 2025 to 15:55 on May 25, 2025. To reduce the
approximately 4,500 s, two main hotspots appear: the central influence of noisy or discontinuous series, we aggregate all
bridge and the main road connecting the major origins and counts into 15-minute intervals. The holdout is spatial rather
destinations. These locations serve as shared critical corridors than temporal: observed-sensor series may be used over the
where heavy demand concentrates and congestion is most full 24-hour window to drive the simulation, but held-out
visible.
2Melbournepedestriancountingsystemsensorlocationsdataset.

10
|     |     | t = 200 s |     |     | t = 400 s |     |     | t = 1750 s |     |     |     |     | t = 4500 s |     |     |
| --- | --- | --------- | --- | --- | --------- | --- | --- | ---------- | --- | --- | --- | --- | ---------- | --- | --- |
Fig. 9. Simulation visualization of Delft city centre. Red markers denote nodes serving as both origins and destinations, blue markers with flags indicate
destinationsonly,andnormalmarkersrepresentorigins.Remainingcircularpointsdepictlinkconnectionnodes.
|     |     |     |     |     |     |     | normalize |     | the remaining |     | values | to obtain | the | OD  | ratios in |
| --- | --- | --- | --- | --- | --- | --- | --------- | --- | ------------- | --- | ------ | --------- | --- | --- | --------- |
0 Equation 14. Held-out sensor series are not used for calibra-
|     |     |     |     |     |     |     | tion. | This | experiment | therefore |     | compares | PedNStream |     | with |
| --- | --- | --- | --- | --- | --- | --- | ----- | ---- | ---------- | --------- | --- | -------- | ---------- | --- | ---- |
142
|     |     |     |     |     |     |     | spatial    | KNN            | under      | partial      | spatial | observations. |        | It shows | their     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------------- | ---------- | ------------ | ------- | ------------- | ------ | -------- | --------- |
|     |     |     |     |     |     |     | relative   | reconstruction |            | performance, |         | but           | does   | not      | establish |
|     |     |     |     |     |     |     | predictive |                | realism or | recover      | the     | true OD       | demand | and      | turning   |
80
fractions.
AsshowninTableIV,bothvariantsofPedNStreamoutper-
|     |     |     |     |     |     |     | form        | KNN | in volume | ratio, | NRMSE,  |         | and NDTW |             | for every |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --------- | ------ | ------- | ------- | -------- | ----------- | --------- |
|     |     |     |     |     |     |     | observation |     | setting.  | The    | variant | without | OD       | calibration | has       |
8
thelowestNRMSEandNDTWthroughout,indicatingabetter
|     |     |     |     |     |     |     | reconstruction |     | of the | temporal |     | flow pattern |     | than purely | spa- |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- | ------ | -------- | --- | ------------ | --- | ----------- | ---- |
(a)Representativepaths0–8(lightyellow)and142–80(lightblue)in
|     |     |     |     |     |     |     | tial | interpolation. | The | OD-informed |     | variant |     | has higher | GEH |
| --- | --- | --- | --- | --- | --- | --- | ---- | -------------- | --- | ----------- | --- | ------- | --- | ---------- | --- |
theDelftnetwork.
|     |     |     |     |     |     |                               | matching | rates       | with | 10 and | 20         | observed | sensors,    | although | it        |
| --- | --- | --- | --- | --- | --- | ----------------------------- | -------- | ----------- | ---- | ------ | ---------- | -------- | ----------- | -------- | --------- |
|     |     |     |     |     |     |                               | does     | not improve |      | these  | rates with | five     | sensors     | and      | slightly  |
|     |     |     |     |     |     | 1000 )stinu emit( emit levarT | worsens  | NRMSE       | and  | NDTW.  | Overall,   |          | the results |          | show that |
400 800 the network model can infer held-out aggregate counts from
)spets( emiT
600
|     |     |     |     |     |     |     | sparse | observations |     | more | effectively | than | KNN.. |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | ------------ | --- | ---- | ----------- | ---- | ----- | --- | --- |
|     | 200 |     |     |     |     | 400 |        |              |     |      |             |      |       |     |     |
200
VII. CLOSED-LOOPCONTROLANDRUNTIMEANALYSIS
|     | 0   | 0 100 200 | 300 | 400 500 | 600 | 0   |     |     |     |     |     |     |     |     |     |
| --- | --- | --------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Distance along path (m)
|     |     |     |     |     |     |     | A. Crowd |     | Management | Case | Study |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | ---------- | ---- | ----- | --- | --- | --- | --- |
(b)Space-timediagramforpath0–8.
|     |     |     |     |     |     |     | To   | demonstrate |             | the simulator’s |          | compatibility |       | with        | closed- |
| --- | --- | --- | --- | --- | --- | --- | ---- | ----------- | ----------- | --------------- | -------- | ------------- | ----- | ----------- | ------- |
|     |     |     |     |     |     |     | loop | crowd       | management, |                 | we apply | the           | Gater | controllers | in-     |
1000
|     |     |     |     |     |     | )stinu emit( emit levarT | troduced | in  | Section | IV-B | to the | Delft pedestrian |     | network. | The |
| --- | --- | --- | --- | --- | --- | ------------------------ | -------- | --- | ------- | ---- | ------ | ---------------- | --- | -------- | --- |
|     | 400 |     |     |     |     | 800                      |          |     |         |      |        |                  |     |          |     |
)spets( emiT experiment contains 132 OD pairs and a festival-like demand
|     |     |     |     |     |     | 600 | pattern | with  | two peaks    | around |        | t = 1300 | s           | and t = | 3700 s. |
| --- | --- | --- | --- | --- | --- | --- | ------- | ----- | ------------ | ------ | ------ | -------- | ----------- | ------- | ------- |
|     | 200 |     |     |     |     | 400 |         |       |              |        |        |          |             |         |         |
|     |     |     |     |     |     |     | We      | place | seven Gaters |        | around | the area | highlighted |         | by the  |
200
|     |     |     |         |     |           |     | red square |     | in Figure | 12(a), | where | pedestrian |     | interactions | are |
| --- | --- | --- | ------- | --- | --------- | --- | ---------- | --- | --------- | ------ | ----- | ---------- | --- | ------------ | --- |
|     | 0 0 | 200 | 400 600 | 800 | 1000 1200 | 0   |            |     |           |        |       |            |     |              |     |
most frequent.
Distance along path (m)
|     |     |     |     |     |     |     | Each | gater | adjusts | local | gate widths |     | based | on observed | link |
| --- | --- | --- | --- | --- | --- | --- | ---- | ----- | ------- | ----- | ----------- | --- | ----- | ----------- | ---- |
(c)Space-timediagramforpath142–80.
densities,therebyregulatinginflowintothecongestedareaand
Fig.10. Space-timediagramsoftwomainpathsintheDelftcenter.
|     |     |     |     |     |     |     | mitigating |          | spillback | at nearby | intersections. |       | This     | setup | allows  |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | --------- | --------- | -------------- | ----- | -------- | ----- | ------- |
|     |     |     |     |     |     |     | us to      | evaluate | whether   |           | simple         | local | feedback | can   | improve |
sensor series are used only for evaluation. The spatial KNN network performance under strongly time-varying demand.
baseline is evaluated using exactly the same observed and We evaluate the control effect on path 0–8 (yellow path at
|          |        |       |              |      |          |             | Figure | 10a), | which | traverses | the | regulated | area | and | therefore |
| -------- | ------ | ----- | ------------ | ---- | -------- | ----------- | ------ | ----- | ----- | --------- | --- | --------- | ---- | --- | --------- |
| held-out | sensor | sets; | it estimates | each | held-out | sensor from |        |       |       |           |     |           |      |     |           |
a distance-weighted average of its k nearest observed sensors. reflects the local impact of the gating strategies. As shown
For the OD-informed PedNStream variant, the OD weights in Figure 12(b) and Figure 12(c), both control strategies
are estimated from the observed sensors in each run. We improve performance on this path. The rule-based controller
compute Pearson correlations over the calibration portion of yields the highest average link flow, whereas the pressure-
the 24-hour window, set negative correlations to zero, and based controller produces smoother behavior and a higher

11
TABLEIV
MELBOURNEPARTIAL-OBSERVATIONVALIDATION.OBS.DENOTESTHENUMBEROFSENSORSTREATEDASOBSERVEDINPUTS,ANDMETRICSARE
COMPUTEDONTHEREMAININGSENSORS.ENTRIESREPORTMEAN(STD)ACROSS7RUNS.BOLDINDICATESTHEBESTVALUEPERSETTING.↑HIGHER
ISBETTER;↓LOWERISBETTER;≈1CLOSERTO1ISBETTER.GEHVALUESBELOW5ARECOMMONLYINTERPRETEDASGOODAGREEMENT[27].
Obs. Method GEH < 5 (%) ↑ GEH < 10 (%) ↑ Vol. Ratio ≈1 NRMSE ↓ NDTW ↓
|     |     | PedNStream |     | (w/o OD) | 6.57 |        |     | 13.71         |        | 1.23       |             | 1.60          |        | 1.25        |        |
| --- | --- | ---------- | --- | -------- | ---- | ------ | --- | ------------- | ------ | ---------- | ----------- | ------------- | ------ | ----------- | ------ |
|     |     |            |     |          |      | (4.58) |     | (5.44)        |        | (0.57)     |             |               | (0.45) |             | (0.37) |
|     | 5   | PedNStream |     | (w/ OD)  | 4.43 |        |     | 10.86         |        | 1.16       |             | 1.63          |        | 1.32        |        |
|     |     |            |     |          |      | (3.41) |     | (4.85)        |        | (0.44)     |             |               | (0.37) |             | (0.31) |
|     |     | KNN        |     |          | 2.71 |        |     | 3.71          |        | 5.06       |             | 4.57          |        | 4.47        |        |
|     |     |            |     |          |      | (2.36) |     | (2.98)        |        | (1.79)     |             |               | (1.59) |             | (1.60) |
|     |     | PedNStream |     | (w/o OD) | 6.00 |        |     | 11.56         |        | 2.33       |             | 2.51          |        | 2.05        |        |
|     |     |            |     |          |      | (2.96) |     | (2.92)        |        | (0.82)     |             |               | (0.77) |             | (0.69) |
|     | 10  | PedNStream |     | (w/ OD)  | 6.22 |        |     | 13.00         |        | 2.31       |             | 2.56          |        | 2.13        |        |
|     |     |            |     |          |      | (3.87) |     | (4.50)        |        | (0.71)     |             |               | (0.64) |             | (0.57) |
|     |     | KNN        |     |          | 1.67 |        |     | 3.22          |        | 5.92       |             | 5.35          |        | 5.23        |        |
|     |     |            |     |          |      | (2.83) |     | (4.38)        |        | (2.20)     |             |               | (2.03) |             | (2.03) |
|     |     | PedNStream |     | (w/o OD) | 3.00 |        |     | 7.86          |        | 3.75       |             | 3.87          |        | 3.27        |        |
|     |     |            |     |          |      | (2.16) |     | (5.08)        |        | (1.33)     |             |               | (1.33) |             | (1.18) |
|     | 20  | PedNStream |     | (w/ OD)  | 4.00 |        |     | 9.43          |        | 3.89       |             | 4.02          |        | 3.44        |        |
|     |     |            |     |          |      | (3.87) |     | (6.40)        |        | (1.35)     |             |               | (1.38) |             | (1.25) |
|     |     | KNN        |     |          | 2.00 |        |     | 3.29          |        | 5.24       |             | 4.67          |        | 4.57        |        |
|     |     |            |     |          |      | (2.08) |     | (3.04)        |        | (0.92)     |             |               | (0.81) |             | (0.82) |
|     |     |            |     |          |      |        |     | d¯the average | number |            | of feasible | incoming      |        | or outgoing | links  |
|     |     |            |     |          |      |        |     | at a node,    | and T  | the number |             | of simulation |        | time steps. |        |
Origin Updating the link states costs O(E) per time step. For
|     |     |     |     |     |     |     |     | each OD | pair, | the route | choice | and | node | flow | calculations |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----- | --------- | ------ | --- | ---- | ---- | ------------ |
N¯
|     |     |     |             |     |     |     |     | are performed | along            | approximately  |          |           | nodes.    | At                             | a node, at  |
| --- | --- | --- | ----------- | --- | --- | --- | --- | ------------- | ---------------- | -------------- | -------- | --------- | --------- | ------------------------------ | ----------- |
|     |     |     |             |     |     |     |     | most d¯2      | movements        | between        |          | incoming  | and       | outgoing                       | links are   |
|     |     |     |             |     |     |     |     | considered.   | If the           | number         | of       | candidate | paths     | per                            | OD pair is  |
|     |     |     |             |     |     |     |     | bounded       | and link         | attributes     | can      | be        | retrieved | in constant                    | time,       |
|     |     |     |             |     |     |     |     |               |                  |                |          |           | (cid:0)   | (cid:0) E+PN¯d¯2(cid:1)(cid:1) |             |
|     |     |     | Destination |     |     |     |     | the resulting | cost             | per simulation |          | run       | is O      | T                              | .           |
|     |     |     |             |     |     |     |     | This          | is an asymptotic |                | estimate | and       | omits     | constant                       | imple-      |
|     |     |     |             |     |     |     |     | mentation     | costs.           | Because        | d¯is     | usually   | small,    | and                            | because the |
(a) Melbourne city-centre sidewalk network. Blue marks de- runtimeexperimentfixesthenetworktopologyandsimulation
notethelocationofthesensors. horizon, the main changing term is the number of active OD
pairs.Totalpedestriandemandhaslittleeffectbecausedemand
|     |     |     |     |     |     |     |     | is represented | as  | aggregate |     | flows | rather | than as | individual |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --- | --------- | --- | ----- | ------ | ------- | ---------- |
Real Outflow agents. The dominant memory requirement is O(T ·E), as
PedNStream (RMSE=16.6)
40
Bi-LTM (RMSE=18.2) each link stores flow, speed, and density arrays over the full
100
| ]nim/sdep[ wolF | 20  |       |     |     |     |     |     | simulation | horizon. |              |         |            |     |               |       |
| --------------- | --- | ----- | --- | --- | --- | --- | --- | ---------- | -------- | ------------ | ------- | ---------- | --- | ------------- | ----- |
|                 | 75  | 0     |     |     |     |     |     | We test    | these    | expectations |         | by varying |     | total demand, | the   |
|                 |     | 20 40 | 60  | 80  |     |     |     |            |          |              |         |            |     |               |       |
|                 |     |       |     |     |     |     |     | number     | of OD    | pairs,       | and the | number     | of  | controllers   | while |
50
|     |     |     |     |     |     |     |     | keeping | the network | topology |     | and | simulation | horizon | fixed. |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----------- | -------- | --- | --- | ---------- | ------- | ------ |
25
TheexperimentisperformedonaMacBookProwithanApple
|     |     |     |     |     |     |     |     | M1 Pro | CPU, 16 | GB  | RAM, | and a | 500 GB | SSD. | Figure 13 |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ------- | --- | ---- | ----- | ------ | ---- | --------- |
0
|     |     |     |     |     |     |     |     | shows that | runtime | changes |     | little as | total | demand | increases, |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ------- | ------- | --- | --------- | ----- | ------ | ---------- |
|     | 0   | 50  | 100 | 150 | 200 | 250 |     |            |         |         |     |           |       |        |            |
Time [mins]
butgrowsapproximatelylinearlywiththenumberofODpairs.
(b) Observed and simulated flow comparison at a representative location. Figure 13(c) evaluates the additional cost of feedback gate
| In  | this comparison, | kc = | 2peds/m2 | and v | f = 1.1m/s. | The | diffusion |     |     |     |     |     |     |     |     |
| --- | ---------------- | ---- | -------- | ----- | ----------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
controlbyvaryingthenumberofrule-basedcontrollers.Inthe
| coefficientγ |     | issetto0.1,andtheactivityprobabilityp |     |     | activity | is0.5. |     |                 |            |     |         |     |      |        |           |
| ------------ | --- | ------------------------------------- | --- | --- | -------- | ------ | --- | --------------- | ---------- | --- | ------- | --- | ---- | ------ | --------- |
|              |     |                                       |     |     |          |        |     | tested setting, | controller |     | updates | add | only | modest | overhead, |
Fig.11. Comparisonbetweenrealcountingdataandsimulateddata.
|         |         |        |      |            |               |      |     | indicating  | that PedNStream |     | can         | support | feedback        |     | gate control |
| ------- | ------- | ------ | ---- | ---------- | ------------- | ---- | --- | ----------- | --------------- | --- | ----------- | ------- | --------------- | --- | ------------ |
|         |         |        |      |            |               |      |     | experiments | without         | a   | substantial | loss    | of scalability. |     |              |
| average | walking | speed. | This | difference | is consistent | with | the |             |                 |     |             |         |                 |     |              |
algorithmic design, since the pressure-based method responds VIII. CONCLUSIONANDFUTUREWORK
| not | only to | local intersection |     | density | but also | to upstream |     |         |        |               |     |             |     |                 |     |
| --- | ------- | ------------------ | --- | ------- | -------- | ----------- | --- | ------- | ------ | ------------- | --- | ----------- | --- | --------------- | --- |
|     |         |                    |     |         |          |             |     | In this | paper, | we introduced |     | PedNStream, |     | a network-based |     |
density conditions. pedestrian simulation tool built upon the LTM. Staged evalu-
|     |     |     |     |     |     |     |     | ations show | that | the framework |     | reproduces |     | the designed | flow |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ---- | ------------- | --- | ---------- | --- | ------------ | ---- |
B. Runtime and Scalability Analysis mechanisms in synthetic networks. In a partially observed
|     |         |            |            |       |         |     |          | Melbourne | reconstruction |              | experiment, |            | PedNStream |     | outper-    |
| --- | ------- | ---------- | ---------- | ----- | ------- | --- | -------- | --------- | -------------- | ------------ | ----------- | ---------- | ---------- | --- | ---------- |
|     | At each | time step, | PedNStream | first | updates | the | state of |           |                |              |             |            |            |     |            |
|     |         |            |            |       |         |     |          | forms a   | spatial        | KNN baseline |             | on several | held-out   |     | aggregate- |
everydirectedlink.Itthencomputesturningfractionsandflow
|             |     |         |       |                  |       |       |       | count metrics. | The | Delft | case | further | demonstrates |     | network- |
| ----------- | --- | ------- | ----- | ---------------- | ----- | ----- | ----- | -------------- | --- | ----- | ---- | ------- | ------------ | --- | -------- |
| assignments |     | for the | nodes | in the network’s | route | sets. | Let E |                |     |       |      |         |              |     |          |
P scalesimulation,qualitativecongestionpatterns,controllerin-
| be     | the number | of directed |        | links, the | number | of active | OD     |                                                         |     |     |     |     |     |     |     |
| ------ | ---------- | ----------- | ------ | ---------- | ------ | --------- | ------ | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|        | N¯         |             |        |            |        |           |        | tegration,andmanageableruntime.Together,theseresultspo- |     |     |     |     |     |     |     |
| pairs, | the        | average     | number | of nodes   | on the | network’s | paths, |                                                         |     |     |     |     |     |     |     |

12
(a)
|     |     |                                  |     | w/o Control |     |     |     | Rule-Based |                                 | Pressure-Based |     |     |     |
| --- | --- | -------------------------------- | --- | ----------- | --- | --- | --- | ---------- | ------------------------------- | -------------- | --- | --- | --- |
|     | (b) | ]s/m/sdep[ wolF kniL egarevA 0.8 |     |             |     |     |     |            | (c) ]s/m[ deepS gniklaW egarevA |                |     |     |     |
1.0
0.6
0.8
0.4
|     |     |     |     |     | w/o Control |     |     |     | 0.6 w/o Control |     |     |     |     |
| --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --------------- | --- | --- | --- | --- |
0.2
|     |     |     |     |      | Pressure-Based Control |      |      |      | Pressure-Based Control |           |           |      |     |
| --- | --- | --- | --- | ---- | ---------------------- | ---- | ---- | ---- | ---------------------- | --------- | --------- | ---- | --- |
|     |     |     |     |      | Rule-Based Control     |      |      |      | Rule-Based Control     |           |           |      |     |
|     |     | 0.0 |     |      |                        |      |      |      | 0.4                    |           |           |      |     |
|     |     |     | 0   | 1000 | 2000                   | 3000 | 4000 | 5000 | 0                      | 1000 2000 | 3000 4000 | 5000 |     |
|     |     |     |     |      | Time [s]               |      |      |      |                        | Time [s]  |           |      |     |
Fig.12. (a)Simulationsnapshotswithcrowdmanagementstrategiesatt=5000s.SevenGatercontrollersareplacedaroundtheareahighlightedbythered
square.(b)Theaveragedlinkflowonthepath0–8.(c)Theaveragedwalkingspeedonthepath0–8.Themetricsareaveragedover5randomseeds.
datasets/<scenario>/
| (a)         |     |     | (b) |     |     | (c) |     |     |                         |     |                         |     |     |
| ----------- | --- | --- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | ----------------------- | --- | --- |
| )s( emitnuR |     |     | 75  |     |     |     |     |     |                         |     |                         |     |     |
| 40          |     |     |     |     |     | 40  |     |     |                         |     |                         |     |     |
|             |     |     |     |     |     |     |     |     | sim_params.yaml(config) |     | sim_params.yaml+spatial |     |     |
50
(adjacency,distances,positions)
| 20   |      |      | 25  |     |     | 20  |     |     | adj_matrix.npy(topology) |     |                  |     |     |
| ---- | ---- | ---- | --- | --- | --- | --- | --- | --- | ------------------------ | --- | ---------------- | --- | --- |
| 0    |      |      | 0   |     |     | 0   |     |     | edge_distances.pkl       |     |                  |     |     |
| 27.5 | 50.0 | 75.0 | 0   | 1   | 2 3 | 0   | 20  | 40  |                          |     | env_generator.py |     |     |
(lengths)
Total Demand (x 103 peds) # of OD Pairs (x 103) # of Controllers NetworkEnvGenerator
|     |     |     |     |     |     |     |     |     | node_positions.json |     | load_network_data |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------- | --- | ----------------- | --- | --- |
create_network
(layout)
| Fig. 13. | Runtime | analysis | of PedNStream. |     | (a): | runtime | with an increased |     |     |     |     |     |     |
| -------- | ------- | -------- | -------------- | --- | ---- | ------- | ----------------- | --- | --- | --- | --- | --- | --- |
network.py>Network
demandprofile,20ODpairs.(b):runtimewithanincreasednumberofOD
1.Buildnodes&links
| pairs. (c): | runtime | with an | increased | number | of  | controllers, | with | 132 OD | link.py                  |     |                                 |     |     |
| ----------- | ------- | ------- | --------- | ------ | --- | ------------ | ---- | ------ | ------------------------ | --- | ------------------------------- | --- | --- |
| pairs.      |         |         |           |        |     |              |      |        |                          |     | 2.InitODManager,DemandGenerator |     |     |
|             |         |         |           |        |     |              |      |        | Link:sharedphysicalspace |     | 3.InitPathFinder:k-paths        |     |     |
Separator:nobi-directionaleffect
sitionPedNStreamasabridgebetweendescriptivepedestrian- node.py Network.network_loading
|         |            |          |                  |     |          |                  |              |     | RegularNode:LP/proportional |     | Fort=1...Tmax:             |     |     |
| ------- | ---------- | -------- | ---------------- | --- | -------- | ---------------- | ------------ | --- | --------------------------- | --- | -------------------------- | --- | --- |
| network | simulation | and      | control-oriented |     |          | experimentation. |              |     |                             |     |                            |     |     |
|         |            |          |                  |     |          |                  |              |     | OneToOneNode:pass-through   |     | 1.Turningfracs(PathFinder) |     |     |
| As a    | versatile  | testbed, | PedNStream       |     | provides |                  | a foundation |     |                             |     |                            |     |     |
2.Flowassignment(Node)
3.Updatedensity(Link)
| for developing |     | real-time, | large-scale |     | crowd | management |     | algo- | path_finder.py |     |     |     |     |
| -------------- | --- | ---------- | ----------- | --- | ----- | ---------- | --- | ----- | -------------- | --- | --- | --- | --- |
4.Updatespeeds(Link)
rithms and for adapting macro-level traffic control methods PathFinder:findk-shortestpathswith
| to pedestrian |     | contexts. | Future | work | will | focus | on integrat- |     | utilities |     |     |     |     |
| ------------- | --- | --------- | ------ | ---- | ---- | ----- | ------------ | --- | --------- | --- | --- | --- | --- |
U=αd+βk−ωc
End&CollectResults
| ing reinforcement |     | learning |         | and optimization-based |     |           | controllers |     |                    |     |        |     |      |
| ----------------- | --- | -------- | ------- | ---------------------- | --- | --------- | ----------- | --- | ------------------ | --- | ------ | --- | ---- |
| for pedestrian    |     | traffic  | control | algorithms,            |     | alongside | validation  |     | od_manager.py      |     |        |     |      |
|                   |     |          |         |                        |     |           |             |     | ODManager:ODdemand |     | Module |     | File |
against diverse real-world urban datasets with observed OD DemandGenerator:arrivals
|        |                  |     |              |     |     |     |     |     |     |     | Flow |          | Ref. |
| ------ | ---------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | ---- | -------- | ---- |
| demand | and route-choice |     | information. |     |     |     |     |     |     |     |      | method() |      |
ClassName
APPENDIXA
SOFTWAREARCHITECTURE Fig. 14. PedNStream architecture and simulation workflow. It consists of
threemaincomponents:thedataandconfigurationlayer,coreLTMmodules
| Figure | 14  | summarizes |     | the | software |     | modules | and |     |     |     |     |     |
| ------ | --- | ---------- | --- | --- | -------- | --- | ------- | --- | --- | --- | --- | --- | --- |
fornetworkconstruction,andtheexecutionpipelinefornetworkloading.
| execution    | workflow |                            | of  | PedNStream. |     | Each | scenario | is   |     |     |     |     |     |
| ------------ | -------- | -------------------------- | --- | ----------- | --- | ---- | -------- | ---- | --- | --- | --- | --- | --- |
| stored under |          | datasets/<scenario_name>/. |     |             |     |      | The      | file |     |     |     |     |     |
sim_params.yaml contains the model and controller tions, the node module assigns transfer flows, and the link
parameters, while separate files define the adjacency matrix, module updates flow, density, and speed. Controllers access
link lengths, and node positions. During initialization, these the network state through a common interface and modify
|            |           |     |               |     |            |     |               |     | only their assigned | control variables. | This organization |     | allows |
| ---------- | --------- | --- | ------------- | --- | ---------- | --- | ------------- | --- | ------------------- | ------------------ | ----------------- | --- | ------ |
| inputs are | converted |     | into network, |     | OD demand, |     | and candidate |     |                     |                    |                   |     |        |
path objects. Separating the scenario files from the model routing models, node solvers, link models, and controllers to
logic supports reproducible experiments and allows a network be replaced independently.
| to be reconfigured |       | without |             | changing | the     | simulation | code.   |       |     |     |     |     |     |
| ------------------ | ----- | ------- | ----------- | -------- | ------- | ---------- | ------- | ----- | --- | --- | --- | --- | --- |
| The Network        |       | object  | coordinates |          | the     | execution  | loop.   | At    |     |     |     |     |     |
| each time          | step, | the     | routing     | module   | updates |            | turning | frac- |     |     |     |     |     |

13
APPENDIXB which the benefits of learned, globally-coordinated policies
RULE-BASEDANDPRESSURE-BASEDGATECONTROLLERS can be measured.
We implement two baseline controllers that operate on the
Algorithm 3 Pressure-Based Gate Control
sameobservationandactioninterfaces.Botharedecentralised:
Require: SetofcontrolledgatesG atjunctionu;proportional
each junction controller acts on its local set of gates G
gain K; per-step bound ∆
independently, using only features observable at that junction. max
Require: For each g ∈ G: upstream density k (g), down-
The two controllers differ in how they map local congestion up
stream density k (g), and current width w(g)
information to a gate-width adjustment. down
a) Rule-BasedController(Algorithm2).: Therule-based 1: procedure PRESSURECONTROL(G,K,∆ max )
2: for each gate g ∈G do
controller applies a discrete bang-bang update driven by a
density threshold k⋆. For every gate g, the own-direction 3: P(g)←k up (g)−k down (g)
density k(g) is compared against k⋆; when exceeded, the gate 4: δ(g)←clip(K·P(g), −∆ max , +∆ max )
5: a(g)←w(g)+δ(g)
is closed by a fixed step ∆w. If neither direction exceeds its
6: end for
directional threshold but the total density of both directions
7: end procedure
exceeds the combined-density threshold, the controller closes
Ensure: Target gate widths a(g) for all g ∈G
thegateforthedirectionwiththehigherdensity.Ontheother
hand,whennocongestionsignalisdetected,thegateisopened
by∆w.Thiscontrollerissimpleandinterpretable,butitsfixed REFERENCES
step size and hard threshold make it oscillation-prone near k⋆
[1] D.HelbingandP.Molnar,“Socialforcemodelforpedestriandynamics,”
and insensitive to the magnitude of congestion.
PhysicalreviewE,vol.51,no.5,p.4282,1995.
[2] V.J.BlueandJ.L.Adler,“Emergentfundamentalpedestrianflowsfrom
Algorithm 2 Rule-Based Gate Control cellular automata microsimulation,” Transportation Research Record,
vol.1644,no.1,pp.29–36,1998.
Require: Set of controlled gates G at junction u; density
[3] W.Daamen,“Modellingpassengerflowsinpublictransportfacilities,”
threshold k⋆; fixed step ∆w Ph.D.dissertation,DelftUniversityofTechnology,2004.
Require: For each g ∈G: own-direction density k(g), paired [4] S. P. Hoogendoorn and P. H. Bovy, “Pedestrian route-choice and
density k′(g), and current width w(g) activity scheduling theory and models,” Transportation Research Part
B:Methodological,vol.38,no.2,pp.169–190,2004.
1: procedure RULEBASEDCONTROL(G,k⋆,∆w) [5] A. Rasouli, “Pedestrian simulation: A review,” ArXiv, vol.
2: for each gate g ∈G do abs/2102.03289, 2021. [Online]. Available: https://api.semanticscholar.
3: if k(g)>k⋆ then org/CorpusID:231839861
[6] G. G. Løvås, “Modeling and simulation of pedestrian traffic flow,”
4: a(g)←w(g)−∆w Transportation Research Part B: Methodological, vol. 28, no. 6, pp.
5: else if k(g)+k′(g)>k⋆ ∧ k(g)≥k′(g) then 429–443,1994.
[7] L.G.Chalmet,R.L.Francis,andP.B.Saunders,“Networkmodelsfor
6: a(g)←w(g)−∆w buildingevacuation,”Managementscience,vol.28,no.1,pp.86–105,
7: else ▷ safe to open the gate 1982.
8: a(g)←w(g)+∆w [8] T. P. van Oijen, W. Daamen, and S. P. Hoogendoorn, “Estimation of
arecursivelink-basedlogitmodelandlinkflowsinasensorequipped
9: end if network,” Transportation Research Part B: Methodological, vol. 140,
10: end for pp.262–281,2020.
11: end procedure [9] S. P. Hoogendoorn, F. van Wageningen-Kessels, W. Daamen, D. C.
Duives, and M. Sarvi, “Continuum theory for pedestrian traffic flow:
Ensure: Target gate widths a(g) for all g ∈G
Local route choice modelling and its implications,” Transportation
ResearchProcedia,vol.7,pp.381–397,2015.
[10] D. C. Duives, W. Daamen, and S. P. Hoogendoorn, “Continuum
b) Pressure-Based Controller (Algorithm 3).: The modelling of pedestrian flows—part 2: Sensitivity analysis featuring
pressure-based controller is inspired by max-pressure control crowd movement phenomena,” Physica A: Statistical Mechanics and
itsApplications,vol.447,pp.36–48,2016.
from vehicular traffic signal literature [28]. For each gate g, it
[11] A.Tordeux,G.Lämmel,F.S.Hänseler,andB.Steffen,“Amesoscopic
definesalocalpressureP(g)=k up (g)−k down (g),i.e.thedif- modelforlarge-scalesimulationofpedestriandynamics,”Transportation
ferencebetweenupstreamdemandanddownstreamresistance. researchpartC:emergingtechnologies,vol.93,pp.128–147,2018.
[12] F. Hänseler and S. Hoogendoorn, “Optimal crowd management for
A proportional law δ(g) = clip(K ·P(g), −∆ ,+∆ )
max max congested metro stations,” in hEART 2018: 7th Symposium of the
translatespressureintoacontinuous,rate-limitedwidthadjust- EuropeanAssociationforResearchinTransportation,2018.
ment:thegateopensaggressivelyunderhighpositivepressure, [13] N.MolyneauxandM.Bierlaire,“Controllingpedestrianflowswithmov-
ingwalkways,”TransportationresearchpartC:emergingtechnologies,
closes under negative pressure, and remains nearly stationary
vol.141,p.103672,2022.
near equilibrium. Compared to the rule-based variant, this [14] N. Molyneaux, R. Scarinci, and M. Bierlaire, “Design and analysis of
controller is smoother, naturally scales its response to the control strategies for pedestrian flows,” Transportation, vol. 48, no. 4,
pp.1767–1807,2021.
severityofimbalance,andrequiresnothresholdtuningbeyond
[15] F.S.Hänseler,W.H.Lam,M.Bierlaire,G.Lederrey,andM.Nikolic´,
the gain K and the safety clamp ∆ max . “A dynamic network loading model for anisotropic and congested
Both controllers produce target gate widths that are subse- pedestrian flows,” Transportation Research Part B: Methodological,
vol.95,pp.149–168,2017.
quentlyclippedtotheirphysicalbounds[0,width(ℓ)],ensuring
[16] A. Borgers and H. Timmermans, “A model of pedestrian route choice
feasibility regardless of the controller’s raw output. They anddemandforretailfacilitieswithininner-cityshoppingareas,”Geo-
therefore serve as lightweight, interpretable baselines against graphicalanalysis,vol.18,no.2,pp.115–128,1986.

14
[17] T. Lilasathapornkit and M. Saberi, “Dynamic pedestrian traffic assign-
mentwithlinktransmissionmodelforbidirectionalsidewalknetworks,”
Transportation research part C: emerging technologies, vol. 145, p.
103930,2022.
[18] A. K. Wagoum, M. Chraibi, J. Zhang, and G. Lämmel, “Jupedsim:
an open framework for simulating and analyzing the dynamics of
pedestrians,” in 3rd Conference of Transportation Research Group of
India,vol.12,2015.
[19] B. Kleinmeier, B. Zönnchen, M. Gödel, and G. Köster, “Vadere: An
open-source simulation framework to promote interdisciplinary under-
standing,”arXivpreprintarXiv:1907.09520,2019.
[20] P.A.Lopez,M.Behrisch,L.Bieker-Walz,J.Erdmann,Y.-P.Flötteröd,
R. Hilbrich, L. Lücken, J. Rummel, P. Wagner, and E. Wießner,
“Microscopictrafficsimulationusingsumo,”in201821stinternational
conference on intelligent transportation systems (ITSC). Ieee, 2018,
pp.2575–2582.
[21] K. W Axhausen, A. Horni, and K. Nagel, The multi-agent transport
simulationMATSim. UbiquityPress,2016.
[22] Y.Liu,C.Sun,andY.Bie,“Modelingunidirectionalpedestrianmove-
ment:Aninvestigationofdiffusionbehaviorinthebuiltenvironment,”
Mathematical Problems in Engineering, vol. 2015, no. 1, p. 308261,
2015.
[23] Weiming Mai, “PedNStream,” Feb. 2026. [Online]. Available: https:
//github.com/WaimenMak/PedNStream
[24] I.Yperman,S.Logghe,andB.Immers,“Thelinktransmissionmodel:
An efficient implementation of the kinematic wave theory in traffic
networks,”inProceedingsofthe10thEWGTMeeting,vol.24. Citeseer,
2005,pp.122–127.
[25] M. J. Lighthill and G. B. Whitham, “On kinematic waves i. flood
movementinlongrivers,”ProceedingsoftheRoyalSocietyofLondon.
SeriesA.MathematicalandPhysicalSciences,vol.229,no.1178,pp.
281–316,1955.
[26] W.Mai,D.Duives,andS.Hoogendoorn,“Alearningbasedpedestrian
flow prediction approach with diffusion behavior,” Transportation Re-
searchPartC:EmergingTechnologies,vol.179,p.105243,2025.
[27] R.Dowling,A.Skabardonis,andV.Alexiadis,Trafficanalysistoolbox,
volume III: Guidelines for applying traffic microsimulation modeling
software. FederalHighwayAdministration,2004.
[28] P. Varaiya, “Max pressure control of a network of signalized intersec-
tions,”TransportationResearchPartC:EmergingTechnologies,vol.36,
pp.177–195,2013.