Transportation Research Part B 145 (2021) 1–23
Contents lists available at ScienceDirect
Transportation Research Part B
journal homepage: www.elsevier.com/locate/trb
Macroscopic model of multidirectional pedestrian network
flows
Elhabib Moustaid a, Gunnar Flötteröd b , c , ∗, ∗
a AlgoDx Algorithm Diagnostics, Stockholm, Sweden
b Department of Science and Technology, Linköping University, SE-601 74 Norrköping, Sweden
c Swedish National Road and Transport Research Institute, Sweden
a r t i c l e i n f o a b s t r a c t
Article history: Pedestrian flow models are useful for the design and operation of pedestrian spaces. This
Received 17 July 2019 article describes a macroscopic model of pedestrian flows through networks composed of
Revised 10 December 2020 bidirectional corridors that are connected by multidirectional intersections. The proposed
Accepted 16 December 2020
model builds on an existing pedestrian bidirectional fundamental diagram to define bidi-
Available online 20 January 2021
rectional sending and receiving flows, and it relies on the incremental transfer principle
Keywords:
to model bidirectional flows across nodes with an arbitrary number of adjacent links. The
Bidirectional fundamental diagram model is solved in a cell-transmission formulation that is in all of its unidirectional prop-
Pedestrian flow modeling erties consistent with the kinematic wave model.
Pedestrian intersections
©2021TheAuthors.PublishedbyElsevierLtd.
Cell-transmission model
Kinematic waves
This is an open access article under the CC BY-NC-ND license
( http://creativecommons.org/licenses/by-nc-nd/4.0/ )
1. Introduction
Modeling pedestrian motion and flows is a complex problem that can be treated at different levels of aggregation and
with a focus on a wide range of phenomena. Helbing et al. (2001) state that short-term pedestrian movements are highly
predictable. The practical interest in pedestrian modeling stems from the insight these models provide to the design and
operations of pedestrian spaces. An important instance of pedestrian spaces are walkways that can be composed to describe
environments such as malls, tube stations or hospitals ( Løvås, 1994; Lee and Abdel-Aty, 2005; Thompson and Marchant,
1995; Gårder, 1989 ).
The present article starts out from an existing bidirectional pedestrian fundamental diagram (FD) that expresses flows as
functions of densities, given a few measurable parameters. The article generalizes this FD to be applicable for spatially inho-
mogeneous densities at linear interfaces and complex intersections; this enables its use for pedestrian network simulation.
A macroscopic continuum flow approach is pursued that focuses on the bidirectional dynamics of densities, flows and ve-
locities but simplifies many aspects of individual walking processes, lane generation or collision avoidance. The implications
of these modeling assumptions are discussed throughout the article, as the model is developed.
This document is structured as follows. Section 2 presents a literature review. Section 3 briefly reviews the FD of
Flötteröd and Lämmel (2015) . Section 4 develops bidirectional sending and receiving functions that are compatible with
this FD. Section 5 presents a corresponding network node model with an arbitrary number of in- and outgoing links, relying
∗ Corresponding author at: Swedish National Road and Transport Research Institute, Sweden.
E-mail address: gunnar.flotterod@vti.se (G. Flötteröd).
https://doi.org/10.1016/j.trb.2020.12.004
0191-2615/©2021TheAuthors.PublishedbyElsevierLtd.ThisisanopenaccessarticleundertheCCBY-NC-NDlicense
( http://creativecommons.org/licenses/by-nc-nd/4.0/ )

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
on an extension of the unidirectional node model of Flötteröd and Rohde (2011) . Section 6 presents simulation studies with
a bidirectional cell-transmission model and a comparison to a real dataset. Section 7 summarizes the document.
2. Background and contribution
Pedestrian flows have been described in many different ways. Zheng et al. (2009) review cellular automata (CA), Social
Force (SF) and fluid dynamic models. Different models focused on different phenomena (lanes, collision anticipation, routing)
and different quantities (individual positions, aggregate densities, flows, velocities) in different walking scenarios ( Gupta
and Pundir, 2015; Schadschneider et al., 2018 ). The following review focuses on literature relevant to the modeling and
simulation of dynamic flows in bidirectional pedestrian networks.
2.1. Pedestrian flow modeling and simulation
Given that pedestrian flows emerge from the interactions of individual walkers, the use of microscopic simulation mod-
els is prominent in studying pedestrian flows. CA models have been used to study pedestrian phenomena from the late
1990s. CA models represent the walking space as a regular grid of possible pedestrian locations. They have been used to
model both uni- and multidirectional flows. The model of Blue and Adler (2001) captures different walking phenomena,
amongst them lane separation and interspersed flows. Burstedde et al. (2001) introduce a bidirectional stochastic CA model
that accounts for long-ranged interactions using a floor field. The model captures lane generation in bidirectional pedestrian
flows. The CA model of Tajima et al. (2002) extends the lattice gas model with pedestrian following behavior; their model
generates a triangular FD as it is known from the vehicular traffic flow literature. Wang and Chen (2009) present a bidirec-
tional pedestrian flow CA with position exchanges exhibiting credible macroscopic performanc measures in all but very low
densities. Dias and Lovreglio (2018) calibrate a unidirectional CA model at a corner from experimental data. Flötteröd and
Lämmel (2015) derive a bidirectional FD by taking a continuous limit of an utmost simple CA; their model relies on a avoid-
ance parameter representing the delay caused to a pedestrian by a pedestrian walking in the opposite direction. The model
exhibits a good fit against both simulated data (from an SF model) and a real data set.
SF models as introduced by Helbing and Molnár (1995) model pedestrian motion as the movement of a particle that is
exposed to social forces that are exerted by other pedestrians and physical obstacles. SF models have been used to study a
wide range of pedestrian behaviors. Shukla (2010) extend the SF model by including velocity-dependent interaction forces.
In addition, their model considers the interactions of pedestrians with both static and dynamic obstacles, rendering it appli-
cable to the modeling of pedestrian-vehicle interactions. Zanlungo et al. (2011) propose a SF model that enables pedestrians
to predict (and avoid) the place and time of an upcoming collision. This leads to an improved model performance when
validated against an empirical data set of pedestrians crossing another pedestrian stream. Chraibi et al. (2010) validate a
generalized SF model against a unidirectional flow data set. Chen et al. (2018) summarize the SF model developments of the
past three decades and assert their ability to capture complex pedestrian self-organizing phenomena.
Similarly to CA and SF models, agent-based models start out from simple rules at a microscopic level of pedestrian walk-
ing behavior and aim to reproduce complex patterns of possibly heterogeneous pedestrian flows. Examples are Turner and
Penn (2002) and Schelhorn et al. (1999) . The latter present a model in which agents (pedestrians) interact with both
the physical environment and other pedestrians. Pedestrians with different profiles react differently to the environment.
Hussein and Sayed (2017) present the calibration and validation of an agent-based simulation which accounts for agent het-
erogeneity and nontrivial behavioral rules. Using a real data set from a study in Vancouver, the model is demonstrated to
reproduce collision avoidance behaviour as well as a triangular FD.
2.2. Unidirectional kinematic wave and cell-transmission models
The kinematic wave model (KWM) is broadly used in road traffic flow theory for capturing the spatiotemporal dynam-
ics of traffic flow and congestion, including spill-back. The cell-transmission model (CTM) of Daganzo (1994) is frequently
use to solve a space- and time-discrete KWM approximation; Lebacque (1996) further analyzes its numerical properties.
Smits et al. (2015) presents a family of node models that allow to represent the propagation of flows resp. kinematic waves
across point-like road intersections. This family includes the Incremental Node Model (INM) of Flötteröd and Rohde (2011) ,
which specifies the instantaneous flows across a road intersection given boundary conditions represented in the form of
upstream sending flows and downstream receiving flows.
CTMs have been used to model unidirectional pedestrian flows. Asano et al. (2007) propose a two-stage model where the
first model captures pedestrian path choice and flow allocation to paths, and the second (CTM) model represents the phys-
ical propagation of pedestrian flows. Guo et al. (2011) present a CTM-based pedestrian network model capturing congestion
build-up, spill-back, and dissipation.
2.3. Multidirectional pedestrian network flows
The movement of pedestrians and car drivers is similar in the sense that both attempt to minimize delay along their
way. This renders the road traffic models presented immediately above a relevant starting point for the pedestrian case.
2

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Multidirectional flows have been investigated through both models and empirical studies ( Isobe et al., 2004; Takimoto
et al., 2002 ). Lattice Automata models are used by Tajima et al. (2002) to study the emergence of patterns. Xie and
Wong (2015) investigate empirically the effect of the angle at which pedestrian stream meet and finds strongest interac-
tions when the angle is 135 ◦. Zhang and Seyfried (2014) , however, find no apparent differences between the crossing angels
90 ◦ and 180 ◦.
In a single corridor or a link, flows are only bidirectional, meaning that two streams head in opposite directions. A num-
ber of empirical studies and controlled experiments exist for the case of corridors, often resulting in a triangular form FD
such as the study of Feliciani and Nishinari (2016) . In a network of pedestrian links, more directions are possible only in in-
tersections. Zhang et al. (2011b) study empirical FDs under different conditions and show a substantial difference between a
linear corridor and a merging T-junction especially at high densities. Further empirical and simulation studies of T-junctions
comprise Zhang et al. (2011a) ; Tajima and Nagatani (2002) ; Peng and Chou (2011) ). Zhang et al. (2013) compare flows in
a T-junction to that at a single corner, revealing differences in flows and velocities. Bode et al. (2019) calibrate three non-
spatial node models against a dataset obtained in a four-leg intersection. Their analysis focuses on the model’s structure,
stochasticity and stability, excluding node interactions with the adjacent channels.
2.4. Contribution of the present article
Flötteröd and Lämmel (2015) observe that a bidirectional flow model can be written as a system of unidirectional but
interconnected flows and exploit this insight in the formulation of an FD for stationary flow on a linear link. The present
work relaxes these two limitations by proposing a model of spatiotemporally dynamic bidirectional flows in networks of
arbitrary topology. This is enabled by (i) extending the stationary FD to a formulation of bidirectional sending and receiving
functions at a linear interface, and (ii) further generalizing this formulation to network nodes with many connecting links,
relying on a generalization of the unidirectional Incremental Node Model model ( Flötteröd and Rohde, 2011 ). This allows
to formulate a general-topology network cell-transmission model of dynamic bidirectional pedestrian flows that, due to its
computational simplicity and limited number of parameters, bears potential for the simulation of large pedestrian facilities.
Such models are useful for the planning and design of, for instance, inner-city pedestrian zones or indoor corridor systems.
3. Brief review of underlying fundamental diagram
Denote by
(cid:2)
the density of pedestrians walking in one direction through a corridor, and let
(cid:2) (cid:4)
be the density of pedes-
trians walking in the opposite direction. Densities are uniform and stationary along the corridor; they are non-negative and
(cid:2)
do in their sum not exceed the jam density ˆ (maximum number of pedestrian that can fit in one unit of space):
(cid:2) + (cid:2) (cid:4) ≤(cid:2) ˆ . (1)
Given the linear form of a corridor, density is measured in pedestrians per length unit, meaning that the lateral channel
dimension (in particular, its width), is disregarded. One may, in symmetry to the vehicular single-lane case, assume channels
that are as wide as one pedestrian. Once developed, the model carries over straightforwardly to different channel widths,
as demonstrated in Section 6.2.3 .
The bidirectional FD of Flötteröd and Lämmel (2015) predicts the flows given these densities, relying on three parameters:
(i) jam density (cid:2) ˆ , (ii) free walking speed vˆ , and (iii) a conflict delay parameter D that represents the delay experienced
by a pedestrian encountering another pedestrian walking in the opposite direction. All three parameters are subsequently
assumed to be strictly positive.
A unidirectional fundamental diagram differentiates between under- and overcritical flow, which arise when the unidirec-
tional density is below resp. above a critical density ( Lebacque, 1996 ). In generalization of this concept to the bidirectional
case, the critical density (cid:2) ∗ is defined as a function of the counter-density (cid:2) (cid:4) as follows:
(cid:4)
(cid:2) ∗ (cid:2) (cid:2) (cid:4) (cid:3) = (cid:2) ˆ · 1 2 + + D D vˆ vˆ (cid:2) (cid:2) ˆ (cid:4) if (cid:2) (cid:4) ≤(cid:2) ˆ / 2 ( 2a )
undefined otherwise. ( 2b )
Fig. 1 (a) provides an illustration. Only density configurations in the shaded region comply with the jam density con-
(cid:2)
straint (1) . The thick solid line displays the critical density in flow direction of density as a function of the counter-
density (cid:2) (cid:4) . At all points ((cid:2) , (cid:2) (cid:4) ) left (resp. right) of this line, the flow is undercritical (resp. overcritical). Symmetrically, the
thick dashed line displays the critical density in flow direction of
(cid:2) (cid:4)
as a function of the counter-density
(cid:2)
. The critical lines
separate the feasible density configurations into three regions: SS (both densities are undercritical, i.e. in sending mode), RS
(
(cid:2)
is overcritical, i.e. in receiving mode, and
(cid:2) (cid:4)
is undercritical), and SR (
(cid:2)
is undercritical and
(cid:2) (cid:4)
is overcritical).
Letting
vˆ
w = 1 + D vˆ (cid:2) ˆ , (3)
3

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
Fig. 1. Density regions and flows in bidirectional fundamental diagram.
(cid:2)
the FD of Flötteröd and Lämmel (2015) models the flow in a given direction as a function of the corresponding density
(cid:2) (cid:4)
| given the counter-density  |     |     |     |   as follows:  |     |     |     |     |     |     |     |     |
| -------------------------- | --- | --- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- |
⎧
|     |         |                         | ⎨             | (cid:2)w (cid:2)    | (cid:3)                           | if  (cid:2) (cid:4) ≥(cid:2) |  ∗(cid:2)( (cid:2)  (cid:3)) | (  SR regime )  |     | (  4a ) |     |     |
| --- | ------- | ----------------------- | ------------- | ------------------- | --------------------------------- | ---------------------------- | ---------------------------- | --------------- | --- | ------- | --- | --- |
|     | (cid:2) | (cid:3)                 |               |                     |                                   |                              |                              |                 |     |         |     |     |
|     |         | (cid:4)                 |               | (cid:2) ˆ  −(cid:2) |                                   | (cid:2)  ≥(cid:2)            |  ∗ (cid:2) (cid:4) (         |  RS regime )    |     | (  4b ) |     |     |
|     | FD      | (cid:2)   |   (cid:2)   | =             | w                   |                                   | if                           |                              |                 |     |         |     |     |
|     |         |                         | ⎩             |   (                 |   )                               |                              |                              |                 |     |         |     |     |
|     |         |                         |   (cid:2)   · | 1 +  D  vˆ          |   (cid:2)   − (cid:2)   (cid:4)   | otherwise (                  |                              |  SS regime ).   |     | (  4c ) |     |     |
|     |         |                         | vˆ            |  D  vˆ   (          | (cid:2)    (cid:2)   (cid:4)  )   |                              |                              |                 |     |         |     |     |
|     |         |                         |               | 1 +                 |   +                               |                              |                              |                 |     |         |     |     |
This function is illustrated in Fig. 1 (b), using the parameters vˆ  = 1 m/s,   (cid:2) ˆ  = 5 ped/m,  D = 0 . 5 s,  with “ped”
abbreviating
“pedestrian”. The linear flow-density relationships in the SR and RS region are identifiable from the vertical contour lines.
In-between, the non-linear relationship of the SS regime is visible.
The bidirectional FD collapses into a triangular unidirectional FD if the counter-density vanishes:
(cid:8)
|     |          |                        | ( (cid:2) ˆ  −(cid:2)) |         | (cid:2)  ≥ | (cid:2)  ∗ ( ) |     |     |     |     |     |      |
| --- | -------- | ---------------------- | ---------------------- | ------- | ---------- | -------------- | --- | --- | --- | --- | --- | ---- |
|     | ((cid:2) | | )  =                 | w                      |         | i f        | 0              |     |     |     |     |     |      |
|     | FD       |    0                   | vˆ  (cid:2)            |         |            |                |     |     |     |     |     | (5)  |
|     |          |                        |                        |         | o t h e rw | is e           |     |     |     |     |     |      |
|     | = min    | {   vˆ  (cid:2)   , w  | ( (cid:2) ˆ  −(cid:2)  | ) }  .  |            |                |     |     |     |     |     |      |
|     |          |                        |                        |         |            |                |     |     |     |     |     | (6)  |
The unidirectional backward wave speed w is hence not an independent parameter but given by (3) . FD ((cid:2)   |   (cid:2)   (cid:4) ) is for fixed
(cid:2) (cid:4) ∈ [0 ,  (cid:2) ˆ  / 2) a uni-modal function of  (cid:2) (cid:2)  ∈ [0 ,  (cid:2)  ∗((cid:2) (cid:4) )) and strictly (and linearly) decreases for
|     |     |     |     |     |     | that strictly increases for  |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---------------------------- | --- | --- | --- | --- | --- | --- |
(cid:2)  ∈ ((cid:2)  ∗((cid:2) (cid:4) ) ,  (cid:2) ˆ  −(cid:2) (cid:4)  (cid:2) (cid:4) ∈ [  (cid:2) ˆ  / 2 ,  (cid:2) ˆ  ] , it is strictly (and linearly) increasing over all feasible  (cid:2) (cid:2), it is a
|     |     |     |   ] . For  |     |     |     |     |     |     |     | . For any fixed  |     |
| --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- |
(cid:2) (cid:4)
monotonously decreasing function of the counter-density    (more specifically, it is constant over the SR and RS regions and
|     | (cid:2) |     |     |     |     |     |     |     | (cid:2) |     |     |     |
| --- | ------- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- |
for   = 0 , and it is strictly decreasing over the SS region apart from   = 0 ). These properties are confirmed in Appendix A .
4. Linear interface model
The FD (4a)-(4c) predicts spatially homogeneous flows as functions of spatially homogeneous densities. The problem con-
sidered here is to express the flows exchanged at an interface separating two adjacent links, with each link carrying spatially
homogeneous bidirectional densities. This is a generalization of the unidirectional problem considered by Daganzo (1994) ;
Lebacque (1996) . In the unidirectional case, the flow across the interface is the minimum of an upstream sending and a
downstream receiving function. A corresponding approach is chosen here, but defining both a sending and a receiving func-
tion on either side of the interface.
(cid:2) (cid:4) , the FD (4a)-(4c) attains for  (cid:2) (cid:4) <  (cid:2) ˆ  / 2 its maximum (capacity) flow at the critical density
| Given a counter-density  |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:2)  ∗((cid:2) (cid:4) ) . For  (cid:2) (cid:4) ≥(cid:2) ˆ  / 2 , the notion of a capacity flow appears meaningless because FD ((cid:2) | (cid:2) (cid:4) ) increases over all feasible density
|     |     |     |     |     |     |     |     |     |     |       |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
(cid:2)
values  . The chosen specification (case (7b) below) can be given a physical meaning once the interface is defined in its
(cid:2) (cid:4)
entirety, i.e. in Section 4.1.2 . The capacity flow is defined as the following function of the counter-density    :
|     |           | (cid:8)     | (cid:2) (cid:2) | (cid:3)                     | (cid:3)      | (cid:2)             | (cid:2) (cid:3)(cid:3) |                   |               |          |     |     |
| --- | --------- | ----------- | --------------- | --------------------------- | ------------ | ------------------- | ---------------------- | ----------------- | ------------- | -------- | --- | --- |
|     | (cid:2)   | (cid:3)     | (cid:2) ∗       | (cid:2) (cid:4)   | (cid:2) | (cid:4)   =  | (cid:2)   − (cid:2) |  ∗ (cid:2) (cid:4)     | (cid:2) (cid:4)   | ≤ (cid:2)   / | ( )      |     |     |
|     | ∗ (cid:2) | (cid:4)  =  | FD              | (cid:2)                     |     (cid:3)w |   ˆ                 |                        | i f               | ˆ  2          |  7 a     |     |     |
|     | q         |             |                 | (cid:2) |                   | (cid:2)      | (cid:2)             |                        | (cid:2) (cid:4)   | (cid:2)       | ( )      |     |     |
|     |           |             | F D             |   ˆ  /  2                   |   ˆ  /  2    | =   w   ˆ   / 2     |                        | i f     ≥         | ˆ   /  2  .   |  7 b     |     |     |
(cid:2) (cid:4)
| This function is continuous in  |     |     |     |     |   .  |     |     |     |     |     |     |     |
| ------------------------------- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
4

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
Fig. 2. Sending and receiving functions.
Fig. 3. Microscopic interpretation of interface flow.
4.1. Sending flow
The sending flow is the largest amount of flow that can be dismissed from one side of the interface towards the interface,
(cid:4)
given the density  (cid:2) of pedestrians moving towards the interface and the counter-density  (cid:2)   on the same side. It is defined
through the following sending function:
(cid:8)
|                    |               | ( (cid:2) | (cid:2) | (cid:4) ) (cid:2) | (cid:2) ( | (cid:2) (cid:4) ) ( |              | )                | ( )       |     |     |
| ------------------ | ------------- | ------------------- | ----------------- | --------- | ------------------- | ------------ | ---------------- | --------- | --- | --- |
| ((cid:2) | (cid:2) | (cid:4) ) F D |                     |     i f           |  ≤   ∗    |       u n           | d e r − c r  | i ti c a l       | 8 a       |     |     |
| S                  |    =          | (cid:2) (cid:4)     | (cid:2)           | (cid:2)   | (cid:2) (cid:4)     |              |                  |           |     |     |
|                    | q  ∗(         |   )                 | i f               |   ≥   ∗ ( |     ) (   ov        | e r  − cr it | i c a l   )  .   | ( 8 b )   |     |     |
In the first case, the density  (cid:2) that is ready to approach the interface is, given the counter-density  (cid:2)   (cid:4) , under-critical.
The sending flow is hence set to the flow within the sending link, which is given by the fundamental diagram. The second
case arises if  (cid:2) is overcritical, in which case the capacity flow limits what can be sent. Inserting expressions yields the
following:
|                   | ⎧             |                     |                                           |               | (cid:2)         | (cid:3)                            |                                               |                    |     |     |
| ----------------- | ------------- | ------------------- | ----------------------------------------- | ------------- | --------------- | ---------------------------------- | --------------------------------------------- | ------------------ | --- | --- |
|                   |               |                     |   (   )                                   |               |                 |                                    |                                               |                    |     |     |
|                   | ⎨             | (cid:2)  · 1 +  D   |  vˆ   (cid:2)   − (cid:2)   (cid:4)       |   (cid:2)     | ≤ (cid:2)  ∗    | (cid:2) (cid:4)                    | (cid:2) (cid:4)   ≤ (cid:2) ∗ ( (cid:2)       | ) ( )              |     |     |
| (cid:2)           | (cid:3)  vˆ   |  D                  |  vˆ   (   (cid:2)    (cid:2)   (cid:4)  ) |   i f         |   (cid:2)       |   (cid:3) a n d                    |                                               |      9 a           |     |     |
| (cid:2) | (cid:2) | (cid:4)       | 1 +                 | +                                         |               |                 |                                    |                                               |                    |     |     |
| S                 |   =           | w                   | (cid:2)  (cid:2)                          | i f   (cid:2) |   ≤ (cid:2)   ∗ | (cid:2)   (cid:4)   a n d(cid:2)   | (cid:2)   (cid:4)   ≥ (cid:2)   ∗ (   (cid:2) |   )   (  9 b   )   |     |     |
|                   | ⎩             | (cid:2)             | (cid:3) (cid:3)                           |               |                 |                                    | (cid:3)                                       |                    |     |     |
|                   |               | (cid:2) ˆ  −(cid:2) |  ∗ (cid:2) (cid:4)                        |               |                 | (cid:2)  ≥(cid:2)  ∗ (cid:2)       | (cid:4) .                                     | (  9c )            |     |     |
|                   | w             |                     |                                           |               | if              |                                    |                                               |                    |     |     |
Fig. 2 (a) illustrates the sending function, using the same parameters as before. Its monotonicity properties are inherited from
those of the FD in under-critical conditions: S((cid:2) | (cid:2) (cid:4) ) increases monotonically with  (cid:2) (cid:2) (cid:4)
|     |     |     |     |     |     |     |     |     | and decreases monotonically with  |   .  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------------------- | ---- |
An interpretation in terms of microscopic processes is provided in Fig. 3 . All flow that can leave the left link has to seep
through the counter-flow already within that link. The sending flow from the left is the maximum amount of white particles
that can move towards the interface, bounded by free flow speed, the counter-movement of black particles on the left, and
by not being able to overtake preceding white particles on the left.
4.1.1. Receiving flow
The receiving flow is the largest amount of flow that can enter a link from the interface, given the receiving link’s density
| (cid:2) |     |     |     |     |     |     |     | (cid:2) (cid:4)  |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | --- |
of pedestrians moving away from the interface and its counter-density    . It is defined through the following receiving
5

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
Fig. 4. Linear interface.
function:
|     | (cid:8) | (cid:2) (cid:3) |     | (cid:2) | (cid:3) |     |     |     |     |
| --- | ------- | --------------- | --- | ------- | ------- | --- | --- | --- | --- |
(cid:2) (cid:3)
|                   |             | q(cid:2)  ∗ (cid:2)   (cid:4)   | i f   (cid:2)    |   ≤ (cid:2)  ∗ (cid:2) |   (cid:4)   (  u n d e r  − | c r i t i ca | l  )   (  1 0 | a  )   |     |
| ----------------- | ----------- | ------------------------------- | ---------------- | ---------------------- | --------------------------- | ------------ | ------------- | ------ | --- |
| (cid:2) | (cid:2) | (cid:4)  =  |                                 | (cid:3)          | (cid:2)                | (cid:3)                     |              |               |        |     |
| R                 |             | (cid:2) | (cid:2)               | (cid:4)  (cid:2) | ≥ (cid:2)  ∗           | (cid:2) (cid:4)   ( −       | l )          | .  (          | )      |     |
|                   | FD          |                                 |   i f            |                        |    o v e r                  | cr i t i c a |    1 0        | b      |     |
The first case captures an under-critical situation where the density  (cid:2) is, relative to the counter-density  (cid:2)   (cid:4) , low enough
that the capacity flow can be received. The second case describes an over-critical situation where the already present  (cid:2)
limits the flow that can follow up from the interface. The receiving flow is hence set to the flow within the link, as given by
the fundamental diagram. Inserting expressions (and noting that both directions cannot be overcritical at the same time),
| one obtains       | ⎧           |                          |                        |     |                                       |                          |         |                    |     |
| ----------------- | ----------- | ------------------------ | ---------------------- | --- | ------------------------------------- | ------------------------ | ------- | ------------------ | --- |
|                   |             | (cid:2)                  | (cid:2) (cid:3)(cid:3) |     | (cid:2) (cid:3)                       |                          |         |                    |     |
|                   | ⎨           | (cid:2) ˆ  −(cid:2)      |  ∗ (cid:2) (cid:4)     |     | (cid:2)  ≤(cid:2)  ∗ (cid:2) (cid:4)  | (cid:2) (cid:4) ≤(cid:2) | ˆ  / 2  | (  11a )           |     |
| (cid:2)           | (cid:3)  w  |                          |                        | if  |                                       | and                      |         |                    |     |
| (cid:2) | (cid:2) | (cid:4)     | (cid:2)                  |                        |     | (cid:2) (cid:4) ≥(cid:2)              |                          |         |                    |     |
| R                 |   =         | (cid:2)w  ˆ  / 2 (cid:3) |                        |     | (cid:2) i(cid:3)f (cid:2)             | ˆ  / 2                   |         | (cid:3) (  11b )   |     |
⎩
|     |     | w  (cid:2) ˆ  −(cid:2) |     | if  (cid:2)  ≥(cid:2) |  ∗ (cid:2)   (cid:4)  implying  |     | (cid:2)   (cid:4) ≤(cid:2) ˆ  / 2 .  | (  11c )   |     |
| --- | --- | ---------------------- | --- | --------------------- | ------------------------------- | --- | ------------------------------------ | ---------- | --- |
The receiving function is illustrated in Fig. 2 (b), using the same parameters as before, and again with monotonicity prop-
erties inherited from the underlying FD: R ((cid:2) | (cid:2) (cid:4) ) decreases monotonically with both  (cid:2) (cid:2) (cid:4)
      and    . Fig. 3 provides microscopic
intuition. All white particles having crossed the interface towards the right have to seep through the black counter-flow
particles in the right link, and they may additionally be held back by preceding white particles that are already within the
right link.
4.1.2. Interface flow specification and properties
The following notation is introduced in Fig. 4 : l resp. r refers to the left- resp. right-hand side (abbreviated l.h.s. resp.
r.h.s.) of the interface. i indicates the flow direction l → r, and j indicates the direction l ← r. For instance, a density located
(cid:2)
left of the interface and moving towards the right is denoted by    , the corresponding sending flow is written as S  , and
|                                                          |     |     |     |     |      |     | i,l  |     | i,l  |
| -------------------------------------------------------- | --- | --- | --- | --- | ---- | --- | ---- | --- | ---- |
| the resulting flow across the interface is denoted by q  |     |     |     |     | i .  |     |      |     |      |
In symmetry to the unidirectional case, the interface flow is defined as the minimum of an upstream sending function
and a downstream receiving function, with the notions of “upstream” and “downstream” now being direction-dependent.
For direction i :
| ((cid:2) ,  (cid:2) | | (cid:2) ,  | (cid:2) )  = min | { ((cid:2) | | (cid:2) | )  , R  ((cid:2) | | (cid:2) ) }  .  |     |     |     |
| ------------------- | ------------ | ---------------- | ---------- | --------- | ------------------ | --------------- | --- | --- | --- |
Q    i,l    i,r      j,l    j,r    S   i,l      j,l    i,r      j,r    (12)
Differently from the unidirectional case, the counter-densities (in direction j) now parametrize both sending and receiving
flow, and through this the transmitted flow.
By construction, one has
FD  ((cid:2)   |   (cid:2)   (cid:4) )  = Q  ((cid:2)  ,  (cid:2)   |   (cid:2)   (cid:4) ,  (cid:2)   (cid:4) )   (13)
|         | (cid:9)            |                          | (cid:10)                |     |     |     |     |     |       |
| ------- | ------------------ | ------------------------ | ----------------------- | --- | --- | --- | --- | --- | ----- |
| = min S | ((cid:2) | (cid:2) | (cid:4) )  , R  ((cid:2) | | (cid:2) (cid:4) )  ,  |     |     |     |     |     |       |
|         |                    |                          |                         |     |     |     |     |     | (14)  |
meaning that if both sides of the interface carry the same density configuration ((cid:2)   ,  (cid:2)   ) = ((cid:2)   ,  (cid:2)   ) = ((cid:2)  ,  (cid:2)   (cid:4) ) , then the
i,l  j,l  i,r  j,r
flow across the interface is identical to the flow within the link on either side of the interface and given by the fundamental
diagram (4a)-(4c).
For zero counter-densities, one obtains
| ((cid:2),  (cid:2) | | )            | {   | ((cid:2) | )  | ((cid:2) | | ) } |     |     |     |       |
| ------------------ | -------------- | --- | ------------- | ---------- | --- | --- | --- | --- | ----- |
| Q                  |  0 , 0  = min  |     |  S    0  , R  |    0       |     |     |     |     | (15)  |
|                    | (cid:9)        |     | (cid:10)      |            |     |     |     |     |       |
= min vˆ  (cid:2)   , w  (   (cid:2) ˆ  −(cid:2)   )  ,  (16)
meaning that the bidirectional model falls back to the unidirectional case considered by Daganzo (1994) for a triangular
fundamental diagram.
6

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Another relevant property is related to the microscopic process of particles approaching the interface from one side and
exchanging positions with particles approaching it from the opposite side, even when the sum of densities on either side of
the interface equals jam density. Discussions of this phenomenon can be found in Wang and Chen (2009) , Zhang (2012) and
Fu et al. (2013) . The interface model (12) allows for such swapping flows. To exemplify this, consider the case (cid:2) l,i = (cid:2) r,i =
(cid:2) l,j = (cid:2) r,j = (cid:2) ˆ / 2 . Summing over both directions, jam density is attained both left and right of the interface. Still, (12) predicts
a flow of w (cid:2) ˆ / 2 in either direction, meaning that jam density is maintained and all flow movement may be interpreted as
swapping.
It now is possible to justify the concrete choice of critical flow (cid:2) ∗((cid:2) (cid:4) ) = w (cid:2) ˆ / 2 for counter-densities (cid:2) (cid:4) ≥(cid:2) ˆ / 2 in (7b).
As the counter-density (cid:2) (cid:4) is increased from zero up to (cid:2) ˆ / 2 , the critical flow falls strictly monotonously down to w (cid:2) ˆ / 2 , cf.
(7a). This downward monotonicity is plausible because the counter-density hinders the flow. A further increase of
(cid:2) (cid:4)
should
hence maintain this monotonicity. Still, an increased counter-density also provides swapping opportunities. As discussed in
Flötteröd and Lämmel (2015 , Sec. 2.5), w (cid:2) ˆ / 2 is the largest flow that can be transferred across an interface by swapping only.
The interface model hence merely abstains from introducing additional constraints and keeps the flow capacity at this level
for all (cid:2) (cid:4) ≥(cid:2) ˆ / 2 .
It is not self-evident that inserting the interface model (12) into a space- and time-discrete numerical scheme keeps
densities from eventually exceeding jam density, given that such a constraint is not explicitly enforced. The following result
ascertains this property.
Proposition 1. Consider Fig. 4 with cells of length (cid:3)x left and right of the interface. Assign to both cells identical vˆ , (cid:2) ˆ , D pa-
rameters and discretize time into intervals of length (cid:3)t with vˆ ≤(cid:3)x/ (cid:3)t. Consider any configuration of non-negative densities
(cid:2) i,l , (cid:2) j,l , (cid:2) i,r , (cid:2) j,r respecting (1) . Transmitting constant flows q i = Q ((cid:2) i,l , (cid:2) i,r | (cid:2) j,l , (cid:2) j,r ) and q j = Q ((cid:2) j,r , (cid:2) j,l | (cid:2) i,r , (cid:2) i,l ) for a du-
ration of (cid:3)t time units does not exceed the jam density (cid:2) ˆ in either cell.
Proof. Provided in Appendix B . (cid:2)
Finally, it needs to be emphasized that this is a continuum model assuming that opposite flows mix perfectly when
moving through each other. This does not accommodate an explicit representation of lane formation. The sole modeling
degree of freedom for controlling the friction between opposite flows is the conflict delay parameter D .
4.2. Simulation studies with the linear interface model
The following presents simulation (i.e. numerical evaluation) results of the flow exchanged across an interface, using the
model (12) .
4.2.1. Flow regimes
Using the notation of Fig. 4 , the densities (cid:2) j,l , (cid:2) j,r and (cid:2) i,r are set to constant values, always with (cid:2) j,l = 0 , and the
density (cid:2) i,l is varied in the interval [0 , (cid:2) ˆ ] . Fig. 5 displays four configurations. Each plot display flows over (cid:2) i,l values, using
the parameters vˆ = 1 . 0 m/ s, (cid:2) ˆ = 5 ped/ m and D = 0 . 5 s. In the first diagram, the right-hand side of the interface is empty;
in the remaining diagrams it is filled up to jam density in three different configurations. The following results are obtained.
• The first plot shows results for (cid:2) i,r = 0 and (cid:2) j,r = 0 . With no pedestrians on the right, flow can only come from the
left and q j = 0 . As (cid:2) i,l increases, the flow q i grows linearly until it reaches the flow capacity (cid:2) ∗(0) . This unidirectional
example effectively plots the sending function S((cid:2) i,l | 0) over (cid:2) i,l .
• The second plot shows results for (cid:2) i,r = 0 . 3 (cid:2) ˆ and (cid:2) j,r = 0 . 7 (cid:2) ˆ , summing up to (cid:2) i,r + (cid:2) j,r = (cid:2) ˆ . As (cid:2) i,l is increased, four
phases can be observed.
(cid:2)
• First, q i increases with i,l as S i,l is the limiting constraint in direction i . The density on the left is not yet large
enough to affect the counter-flow q
j
, which stays at a constant level.
• Eventually, q i reaches the limits of what can be received right of the interface and stays at a constant value of R i,r .
(The outflow capacity from the left, which can be identified in the first plot, is not reached.) q
j
is still not affected.
(cid:2)
• Then, i,l reaches a magnitude that reduces R j,l to an extent that leads to a decrease in q j .
(cid:2)
• Finally, i,l becomes so large that R j,l and hence q j fall down to the constant value given by (11b). Many pedestrian
push now from both sides towards the interface, and all flow exchange can be attributed to swapping (hence q
i
= q
j
).
• The third plot shows results for (cid:2) i,r = (cid:2) j,r = (cid:2) ˆ / 2 . As before, q i increases with (cid:2) i,l until it is limited by R i,r . No matter
(cid:2) (cid:2)
how large i,l gets, q j is not reduced: The relatively larger counter-density i,r right of the interface renders the constant
S j,r the dominant constraint on q j .
• The fourth plot considers (cid:2) i,r = 0 . 7 (cid:2) ˆ and (cid:2) j,r = 0 . 3 (cid:2) ˆ . Qualitatively similar curves as in the third plot can be observed,
but now at overall lower flow values: q i is eventually bound by the now relatively low R i,r (a spill-back effect of the
(cid:2)
relatively large i,r ); q j is constant at S j,r .
In the second to fourth configuration, the sum of densities right of the interface equals jam density. Compliance with
(1) requires that the amount of flow q
i
sent towards the right must not exceed what leaves the right, i.e. q
j
. The plots
confirm this property.
In summary, it can be stated that the bidirectional sending and receiving flows exhibit plausible interactions and mono-
tonicity behavior, and that a flow exchange is possible even when jam density is reached.
7

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 5. Flows q i and q j as a function of (cid:2) i,l (with (cid:2) j,l = 0 throughout).
Fig. 6. Flow and active constraint over boundary densities.
4.2.2. Active constraints
The same notation and parameters as before are used, but different densities are considered: The full range of possible
(cid:2) i,l and (cid:2) j,r values is explored, while the remaining densities are set to zero: (cid:2) j,l = (cid:2) i,r = 0 . This means that only densities
moving towards the interface attain non-zero values.
Fig. 6 (left) shows the flow q i over densities ((cid:2) i,l , (cid:2) j,r ) . Direction- i flows beyond (cid:2) i,l = 0 . 4 (cid:2) ˆ are constant and hence not
(cid:2)
shown. The direction- j flow is omitted, as it is symmetric to q i . For any given counter-density j,r the direction- i flow q i
grows linearly with (cid:2) i,l until it reaches R i,r = R (0 | (cid:2) j,r ) . This receiving function, in turn, falls from q ∗(0) at (cid:2) j,r = 0 to w (cid:2) ˆ / 2
at (cid:2) j,r = (cid:2) ˆ / 2 , at which level it stays for larger values of (cid:2) j,r . Overall, q i grows (not strictly) monotonously with (cid:2) i,l and falls
(cid:2)
(not strictly) monotonously with j,r . For high densities on both sides of the interface, a constant and strictly positive flow
8

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 7. Node Intersection.
q
i
= q
j
= w (cid:2) ˆ / 2 arises; this can be interpreted as a situation where two pedestrian groups moving in opposite directions
meet and push through each other by swapping.
Fig. 6 (right) indicates if the direction- i flow is sending- or receiving-constrained. Apart from what has already been said
(cid:2)
when discussing the flow q i itself, it can be noted that the density i,l at which the direction- i flow switches from under-
(cid:2)
to over-critical (i.e. from sending to receiving) becomes the smaller the larger the counter-density j,r is.
5. General intersection model
The linear interface model is now generalized to intersections of more than two links, as illustrated in Fig. 7 . In a unidi-
rectional flow model, each of the four approaches would only be allowed to either carry a node inflow (upstream link) or
a node outflow (downstream link). In the considered bidirectional case, flows in both directions are jointly present in each
link.
The following notation is used. A node is the intersection of N links, which are indexed by m, n = 1 , . . . , N. Where up-
and downstream links need to be distinguished, m is used to index upstream links and n refers to downstream links. On
each link, the flow into the node is indexed by i, and the flow out of the node is indexed by j. This deviates somewhat
from the convention used for a linear interface, where direction i (resp. j) was “left to right” (resp. “right to left”) in both
links. This simplified the presentation but is not applicable to a general intersection, where the notions of “left”and “right”
are not well defined.
The flow from link m into the node is q i,m , and the flow out of the node into link n is q j,n ; densities are indexed
accordingly. The share of link m ’s outflow that enters link n is p mn . Flows are conserved within the node.
5.1. The Incremental Node Model
Flötteröd and Rohde (2011) propose a continuum flow node model for road traffic intersections. The model is compatible
with unidirectional KWM link flow dynamics. It is called Incremental Node Model (INM) because it incrementally transmits
flows across the intersection until the following set of constraints does not allow for a further flow increase:
• The flow leaving an upstream (of the node) link must not be larger than that link’s sending flow.
• The flow entering a downstream (of the node) link must not be larger than that link’s receiving flow.
• Flow leaving an upstream link m is distributed towards downstream links n according to exogenously given turning
fractions.
• A priority rule defines how a limited receiving flow is distributed across competing sending flows.
The unidirectional INM for a node with m = 1 , . . . , N ingoing and n = 1 , . . . , N outgoing links is recalled in Algorithm 1 .
Underlined statements in the algorithm refer to the yet to be introduced bidirectional extension of the INM and may be
ignored for the time being. The “← ”operator represents an assignment from right to left; in cases where the same variable
appears on both sides, the right-hand side is evaluated before it is assigned to the left-hand side.
9

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
Algorithm 1 Bidirectional Incremental Node Model (INM).
1. Given:
(a) Physical model parameters: vˆ ,  w ,  (cid:2) ˆ  , P = (p mn  ) and, if bidirectional, D , respecting (3).
| (b) Boundary conditions: Inflowsdensities  |     |     |     |     |     | (cid:2)   i,m , outflows densities  |     | (cid:2)   j,n .  |     |     |     |
| ------------------------------------------ | --- | --- | --- | --- | --- | ----------------------------------- | --- | ---------------- | --- | --- | --- |
2. Initialize sending flows S = (S m  ) , receiving flows R = (R n  ) , node inflows q = (q m  ) and, if bidirectional, K = (K n  ):
|     |     |     | S m  | ← S ((cid:2) | | (cid:2)       | )   |     |     |     |     | (22)  |
| --- | --- | --- | ---- | ------------ | --------------- | --- | --- | --- | --- | --- | ----- |
|     |     |     |      |              |   i,m      j,m  |     |     |     |     |     |       |
|     |     |     |      | ((cid:2)     | | (cid:2)       |     |     |     |     |     |       |
|     |     |     | R n  | ← R          |                 | )   |     |     |     |     | (23)  |
j,n  i,n
|     |                    |     | q m  | ← 0            |             |            |     |     |     |     | (24)  |
| --- | ------------------ | --- | ---- | -------------- | ----------- | ---------- | --- | --- | --- | --- | ----- |
|     |                    |     |      | ← w  ( (cid:2) | ˆ  −(cid:2) | −(cid:2) ) |     |     |     |     |       |
|     | If bidirectional:  |     | K n  |                |   i,n       |   j,n      |     |     |     |     | (25)  |
3. Repeat:
(a) Compute transmission rates and adjust if bidirectional:
(cid:8)
|     |     | 1   | if S m  −q m  | > 0 and  |     | ∀  n :  (  R n  | −p T    q > 0 or p mn  |     | = 0 ) |     |       |
| --- | --- | --- | ------------- | -------- | --- | --------------- | ---------------------- | --- | ----- | --- | ----- |
|     | ϕ   | ←   |               |          |     |                 | n                      |     |       |     |       |
|     |  m  |     |               |          |     |                 |                        |     |       |     | (26)  |
0  otherwise
(cid:8)
|     |     |     |     |     | (cid:11) |      |       |     | ∈   |  ,  ϕ     |     |
| --- | --- | --- | --- | --- | -------- | ---- | ----- | --- | --- | --------- | --- |
|     |     |     |     | ϕ   |          | ( −ϕ | )  2  |     | x   | [  0  ]   |     |
If bidirectional:   ← a r g m i n   x m   m  s.t.  ( P T −I ) (  T −I ) (27)
|     |     |     |     |     | (  )      |     |     |     |  x   ≤ | K  − P  q  |     |
| --- | --- | --- | --- | --- | --------- | --- | --- | --- | ------ | ---------- | --- |
|     |     |     |     | x   |  = x  m   | m   |     |     |        |            |     |
ϕ  = 0 : RETURN node inflows q and TERMINATE.
(b) if
(c) Compute transmission factor and update node inflows:
(cid:4)
|     |     |     |     |     |     |     | ϕ   | ≤   | S −q  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
t
|     | θ   |                  |     |                    |     |     | P T ( ϕ       | )     | R −P T q    |     |       |
| --- | --- | ---------------- | --- | ------------------ | --- | --- | ------------- | ----- | ----------- | --- | ----- |
|     |     | ← argmax t s.t.  |     |                    |     |     | t             |     ≤ |             |     | (28)  |
|     |     | t∈ R             |     |                    |     |     | ( P T −I )( ϕ | )     | K −( P T −I | )   |       |
|     |     |                  |     | If bidirectional:  |     |     | t             |     ≤ |             |  q  |       |
θϕ
|     | q ← q +  |     |  .  |     |     |     |     |     |     |     | (29)  |
| --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- |
The algorithm takes in Step 1 physical model parameters and adjacent link densities as inputs. In the unidirectional case,
node inflow densities are zero in downstream links n and node outflow densities are zero in upstream links m . The turning
fractions towards link n are stacked in a vector p n , and all of these vectors are then combined into the turning fraction
| matrix P = (p mn  |               | ) as follows:  |     |     |     |     |     |     |     |     |       |
| ----------------- | ------------- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | ----- |
|                   | p T   =  ( p  | ··· p          | )   |     |     |     |     |     |     |     | (17)  |
|                   | n   1 n       |                | Nn  |     |     |     |     |     |     |     |       |
|                   | P =  (        | ··· )          |     |     |     |     |     |     |     |     |       |
|                   | p  1          | p  N           |     |     |     |     |     |     |     |     | (18)  |
with superscript T denoting the transpose.
The following vectorial representations of sending flows S and node inflows q (containing one entry S m resp. q m per node
upstream link) and of receiving flows R (containing one entry R n per node downstream link) are used:
|     | (             |               |               | )  T  |     |     |     |     |     |     |       |
| --- | ------------- | ------------- | ------------- | ----- | --- | --- | --- | --- | --- | --- | ----- |
|     | S =  S  i, 1  | . . . S  i,m  | . . . S  i,N  |       |     |     |     |     |     |     | (19)  |
|     | R =  ( R      | . . . R       | . . . R       | )  T  |     |     |     |     |     |     | (20)  |
|     | j, 1          | j,n           | j,N           |       |     |     |     |     |     |     |       |
|     | q =  (        | . . . q       | . . . q       | )  T  |     |     |     |     |     |     |       |
|     | q  i, 1       | i,m           | i,N           |       |     |     |     |     |     |     | (21)  |
These variables are initialized in Step 2, where the unidirectional case is captured by using zero counter-densities, meaning
| that (22) and (23) evaluate S(·| |     |     |     |  0) resp. R (·| |     |  0) .  |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | --------------- | --- | ------ | --- | --- | --- | --- | --- |
Now, the algorithm runs through a finite number of iterations. During these iterations, it incrementally computes flow
transmissions according to the following logic.
Step 3a assigns in (26) a transmission rate  ϕ  m to each upstream link m . In the vehicular case, this rate can be interpreted
as a priority in that a larger value gives higher precedence when competing for limited space in a downstream link. In the
pedestrian case, all links are given the same priority. The transmission rate is hence set to one for all upstream links that
can at all send more flow. For this, two conditions need to be satisfied: (i) The sending flow S m of the considered link m is
not yet exhausted, i.e. smaller than the so far transmitted flow q m , and (ii) the receiving flow R n of all downstream links n
towards which the considered link m has a nonzero turning fraction p mn is not yet exhausted, i.e. smaller than the so far

| received flow, which is given by p T |     |     |     |  q .  |     |     |     |     |     |     |     |
| ------------------------------------ | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
n
10

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 8. Unidirectional expansion of a bidirectional node.
If all transmission rates are zero, meaning that no upstream link can send more flow, Step 3b terminates the algorithm
and reports the node inflows q as the model’s solution.
Otherwise, Step 3c transmits further flow from all upstream links proportionally to their transmission rates. For this, the
largest multiple θ of the transmission rate vector ϕ = (ϕ m ) that can be transmitted without violating a sending or receiving
flow constraint is identified in (28) . The resulting flow increment is then added to the inflow vector q in (29) .
5.2. Representation of a bidirectional node in the INM
In order to solve a bidirectional flow problem with the INM, all bidirectional links are decomposed into two unidirec-
tional links, one carrying the direction- i flow into the node and one carrying the direction- j flow out of the node. Fig. 8
provides an illustration. The flows across the expanded node can be computed using the unidirectional INM, with the send-
ing flows of all upstream links being given by S i,m = S((cid:2) i,m | (cid:2) j,m ) and the receiving flows of all downstream links being
given by R j,n = R ((cid:2) j,n | (cid:2) i,n ) . The underlined items in Algorithm 1 are still not needed to (naively) evaluate the INM on the
expanded node.
5.3. Compliance with the jam density constraint (1)
Without further precaution, an application of the INM to the expanded unidirectional version of a bidirectional node may
lead to violations of the upper (jam) density constraint (1) . This is illustrated in the bidirectional three-leg intersection of
Fig. 9 . All flow from link 1 goes to link 2 and all flow from link 2 goes to link 3, i.e. p
12
= p
23
= 1 . Links 1 and 2 are ready
to send flow into the node ( S i, 1 , S i, 2 > 0 ). Link 3 spills back: (cid:2) j, 3 = (cid:2) ˆ , meaning that the link is filled with pedestrians aiming
to move away from the node, which implies R j, 3 = 0 by (11c). Also link 2 has reached jam density, but with a bidirectional
mix of densities: (cid:2) i, 2 = (cid:2) j, 2 = (cid:2) ˆ / 2 , implying R j, 2 > 0 from (11b). The (naive) INM would in this setting compute a zero flow
from link 2 (because the receiving flow of link 3 towards which 2 wants to send is zero) but a strictly positive flow from 1
into 2 (because 1 has a strictly positive sending flow only towards 2, and 2 has a strictly positive receiving flow). This means
that the density on link 2 would increase beyond jam density. Proposition 1 does not apply in this case; it only considers a
linear interface.
In a spatiotemporally discrete setting where constant flow rates are transmitted in time intervals of duration (cid:3)t between
cells of length (cid:3)x with vˆ ≤(cid:3)x/ (cid:3)t, the following condition implies compliance with the jam density constraint (1) on link
n :
q j,n −q i,n ≤w ( (cid:2) ˆ −(cid:2) i,n −(cid:2) j,n ) (30)
with q j,n being the flow from the node into the link and q i,n being the flow out of the link towards the node. Multiplying
both sides of this expression by (cid:3)t turns its l.h.s. into the effective amount of flow entering link n (inflow minus outflow),
and its r.h.s. into at most the amount of available space in that link. The latter fact is a result of w ≤vˆ following from (3) ,
which implies w (cid:3)t ≤vˆ (cid:3)t ≤(cid:3)x . Letting
K n = w ( (cid:2) ˆ −(cid:2) i,n −(cid:2) j,n ) (31)
K = ( K
n
) , (32)
11

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 9. Illustration of need for an additional flow constraint.
and using definitions (18), (21) , the constraint (30) is stacked for all n = 1 , . . . , N into
( P T −I ) q ≤K (33)
with I an identity matrix of suitable dimension. A modification of the INM that respects this condition and hence cannot
exceed jam density is subsequently developed.
θϕ
In a given iteration of the INM, Step 3c increases in (29) the node inflow vector q by an amount of . Assuming that q
θϕ
satisfied (33) prior to this increase, the following condition on ensures that this also holds after the increase:
( P T −I )( q + θϕ ) ≤K (34)
⇔ ( P T −I ) θϕ ≤K −( P T −I ) q . (35)
This constraint is encoded in the bidirectional extension of Algorithm 1 as follows: Step 2 initializes K in (25) according to
θϕ
(31) , and Step 3c updated in (28) compliantly with (35) .
The constraint (35) may only be satisfied by letting θ = 0 and hence transmitting no flow at all; Fig. 9 provides such
an example. There may, however, be situations in which such a blocking node appears counter-intuitive or may be contra-
dicted by empirical evidence; Section 6.2.2 will illustrate this. One may in this case dismiss the rigid assumption of uniform
priorities corresponding to the zero/one transmission rates defined in Step 3a) through (26) and assume that pedestrians
in a situation where the node otherwise would block modify their walking behavior, e.g. by yielding or pushing, such that
positive flow levels are maintained.
How to possibly adjust the transmission rates of a blocking node is a modeling question that cannot be conclusively
answered here; the following approach aims to illustrate that this is possible at all, making a minimum of supplementary
modeling assumptions. Instead of using the zero/one transmission rates of (26), one looks for transmission rates that are
as close as possible to (26) while at the same satisfying (35) . Step 3a implements this optional logic in (27) . The objective
function of this optimization problem pulls the adjusted transmission rates as close as possible to the zero/one rates of (26),
subject to two constraints. The first interval constraint ensures that transmission rates stay non-negative and strictly zero if
a flow transmission has already been found impossible in (26). The second constraint is identical to (35) with x taking the
θϕ
place of ; considering only the product of these variables is sufficient because only their product matters in the remaining
flow calculations of Step 3c.
The overall INM logic is not constrained to this particular recipe for adjusting the transition rates of a blocking node,
which is chosen here for illustration but may be replaced, in particular if empirical evidence demands so.
When evaluating flows across a linear interface between two cells with identical parameters vˆ , (cid:2) ˆ , D, the results of
Algorithm 1 and (12) coincide. This can be seen by going through the corresponding computation steps of the algorithm
and noting that its bidirectional extensions do not take effect because Proposition 1 ensures compliance with (33) .
Finally, it needs to be emphasized that this is a point node model that does not capture the physical extent
of or any more detailed flow interactions within an intersection. The approaches of Flötteröd and Rohde (2011) ;
12

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 10. Illustration of bidirectional INM.
Corthout et al. (2012) for capturing within-node conflicts in the vehicular case may carry over to the pedestrian setting
considered here.
5.4. Simulation study with the bidirectional INM
The three-leg intersection shown in Fig. 9 and described in Section 5.3 is considered. Recall that all flow from link 1
goes into link 2 and all flow from link 2 goes into link 3. The behavior of the bidirectional INM is illustrated by gradually
changing the node boundary densities and observing the resulting node inflows. The model is parametrized with vˆ = 1 m/s,
(cid:2) ˆ = 5 ped/m, D = 0 . 5 s. Fig. 10 displays the chosen node boundary densities resp. resulting inflows in the first resp. second
row. Both subfigures display physical quantities over an otherwise irrelevant time-line along which densities are varied. At
each point along this time line, the given boundary densities (upper subfigure) are fed into Algorithm 1 , the algorithm is
run to termination, and the resulting flows (lower subfigure) are observed. All densities are initially zero.
(cid:2) (cid:2)
During the first 100 time steps, the inflow density 1 ,i of link 1 is increased from zero to jam density ˆ . This is an
effectively unidirectional setting, in which the outflow q 1 ,i of link 1 increases linearly until it reaches the unidirectional flow
capacity, at which it then stays.
Keeping (cid:2) 1 ,i at (cid:2) ˆ , the in- and outgoing densities (cid:2) 2 ,i and (cid:2) 2 ,j of link 2 are during time steps 100 to 200 jointly increased
from zero to (cid:2) ˆ / 2 each. Given that the sending flow of link 1 is at capacity, the resulting decrease of q 1 ,i is attributed to a
reduced receiving flow of link 2. The linear shape of this decrease can be explained in terms of Fig. 2 (b): Jointly increasing
both densities on link 2 corresponds to moving away from the origin along the main diagonal of this figure, along which
path the receiving function falls linearly. The decreasing pace at which the flow q 2 ,i from link 2 grows can be attributed
to the corresponding shape of the sending function along the main diagonal of Fig. 2 (a). As the total density in link 2
approaches jam density in time step 200, the flow that is allowed to enter link 2 (from link 1) is constrained to the amount
that simultaneously leaves link 2.
Keeping (cid:2) 1 ,i at (cid:2) ˆ and (cid:2) 2 ,i = (cid:2) 2 ,j at (cid:2) ˆ / 2 , the node outflow density (cid:2) 3 ,j on link 3 is between time steps 200 and 300
(cid:2) (cid:2)
increased from zero to ˆ . As long as 3 ,j is relatively low, it does not impede the flow entering link 3 from link 2. Eventually,
link 3’s receiving flow starts falling linearly towards zero, which induces a corresponding node inflow decrease from link 2;
this can be interpreted as a spill-back of pedestrians from link 3 into link 2. As the flow from link 2, which is at jam density,
decreases, less space becomes available for pedestrians approaching link 2 from link 1, hence also reducing link 1’s flow into
the node. Once the outflow density on link 3 reaches jam density, all flows cease: All links are at jam density, and there is
no swapping flow possible between links 1 and 2 because the flow from link 2 blocked by the spill-back from link 3.
13

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 11. Space/time density plots in linear corridor (white = zero density, black = jam density).
6. Simulation studies with a bidirectional network cell-transmission model
This section presents simulation results that are obtained by inserting the proposed node model into a cell-based pedes-
trian network discretization. The result is a bidirectional cell-transmission model (CTM). Following illustrative experiments
in synthetic settings, a first comparison to a real dataset is presented.
A CTM network discretization is obtained as follows. A time step length (cid:3)t > 0 is chosen. All network links are dis-
cretized into cells of length (cid:3)x ≥2 vˆ (cid:3) t. The lower bound is chosen twice as large as in the unidirectional case because the
bidirectional model allows for waves traveling at vˆ towards each other.
Flow transmissions between the cells within a link are evaluated using (12) ; flows across nodes where more than two
links meet are described by the general INM of Algorithm 1 . (As explained in Section 5.3 , (12) and Algorithm 1 yield identical
results within a channel.)
After initializing the network with two direction-dependent density values in each cell, the following sequence of com-
putations evaluates the CTM in a time-stepping manner:
1. Given the densities in all cells, compute sending and receiving flows at all cell interfaces.
2. Given the sending and receiving flows, compute flow transmissions across all cell interfaces.
3. Given the flow transmissions, update densities in all cells such that pedestrian mass is conserved.
This overall structure is the same as in the broadly known unidirectional CTM. The relevant difference is that in the
bidirectional case each cell carries two direction-specific densities, which the cell sends/receives in opposite directions.
Three synthetic and one real scenario are subsequently presented. All use the parameters vˆ = 1 m/s, (cid:2) ˆ = 5 ped/m, a time
step length of (cid:3)t = 0 . 5 s and a cell length of (cid:3)x = 1 m. The synthetic scenarios use D = 0 . 5 s; the real scenario is evaluated
with a range of D values.
The first synthetic scenario considers a linear corridor, the second and third scenario consider three links interacting
through one intersection node in different configurations. All synthetic scenarios consider a closed system (no flow enters
or leaves the system) and use as boundary condition an initial density profile on all cells. The real scenario considers an
initially empty three-leg intersection and explicitly models boundary in- and outflows.
6.1. Bidirectional CTM in a linear corridor
This scenario considers a linear corridor divided into 100 equally long cells. The system is initialized by filling the 20
leftmost cells up to jam density with pedestrians heading to the right and the 20 rightmost cells up to jam density with
pedestrians heading to the left. The system is evaluated for 250 time steps.
Results are presented in Fig. 11 . The two initial density profiles fan out consistently with what a unidirectional KWM
would predict. Once the two flows meet in the center of the corridor around time step 25, they slow down while seeping
through each other at in total jam density (visible as the diamond-shaped black region in the center of the third subfigure).
Pedestrians that have moved through this swapping region return to free-flow speed until they eventually queue up at jam
density at the respective end of the corridor (where no flow gets to leave the system); this is again what a unidirectional
KWM would predict as well.
6.2. Bidirectional CTM around a three-legged intersection
An intersection connecting three bidirectional links is considered, cf. Fig. 12 . All links are discretized into 100 cells, with
increasing cell indices towards the node. The first 20 (i.e. furthest away from the node) cells of all links are filled up to
jam density with pedestrians moving towards the node, all other cells are initially empty. The system is evaluated for two
different turning fraction matrices.
14

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
Fig. 12. Three-leg intersection scenario.
Fig. 13. Space/time density plots with symmetric turning fractions (white = zero density, black = jam density).
These simulation studies also illustrate the possibility of a node “blocking” (i.e. ceasing to transmit flow), and how an
adjustment of the INM’s transmission rates can remedy this possibly unwanted effect.
6.2.1. Symmetric turning fractions
This scenario is characterized by the turning fraction matrix
| (cid:12)    | (cid:13)      |       |
| ----------- | ------------- | ----- |
|             |               |       |
| 0           | 0 . 5  0 . 5  |       |
| P =  0 . 5  | 0 . 5  ,      |       |
|             | 0             | (36)  |
| 0 . 5       | 0 . 5         |       |
0
meaning that the flow reaching the node from any link splits uniformly into the two other links. The system is evaluated
for in total 400 time steps. Due to the symmetry of this configuration, all three links exhibit identical flow dynamics; Fig. 13
hence shows results for a single link.
The initial density profile fans out and moves at free flow speed towards the node. Eventually, the pedestrians on a given
link encounter the first pedestrians coming from the other links. The flows seep through each other at (in sum) jam density.
After this, they continue at free flow speed until they have reached the end of their destination link, where they queue up
because no flow gets to leave the system. As in the corridor example, the episodes of unidirectional flow are consistent with
KWM dynamics.
6.2.2. Non-symmetric turning fractions
The turning fractions considered in this case are
| (cid:12)    | (cid:13)      |       |
| ----------- | ------------- | ----- |
|             |               |       |
| 0           | 0 . 9  0 . 1  |       |
| P =  0 . 2  | 0  0 . 8  .   | (37)  |
| 0 . 2       | 0 . 8  0      |       |
15

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 14. Space/time density plots with non-symmetric turning fractions (white = zero density, black = jam density).
This means that link 1 sends most of its flow into link 2, link 2 sends most flow to link 3, and link 3 sends most of its flow
to link 2. Overall, the largest amount of flow is hence directed into link 2.
Fig. 14 show the results, with one row per link and the columns indicating, as before, densities heading towards the
node, away from the node, and their sum. All links exhibit qualitatively similar behaviors, with quantitative differences
arising from the non-symmetric turning fractions.
The flows originating in link 1 and 3 compete for being able to enter link 2; their queues towards the node hence take
a longer time to dissipate than on link 2. (These queues can be identified as the dark, near-triangular regions around time
index 200 and cell index 100 in the first column). Link 1 wants to send a larger fraction (90%) of its flow than link 3 (80%)
into link 2, hence the queue on link 1 takes longer to dissipate. After the flows have moved through each other, they move
towards the end of their respective destination link, where they again queue up. The sizes of these final queues (in the
top left corner of all subfigures in the second column) reflect the amount of flow sent into the respective link. As before,
unidirectional episodes are compatible with a KWM, with plausible flow reductions and delays arising where counter-flow
is present.
Attention is now focused on the situation where the region of link 2 nearest to the node is filled up to jam density with
bidirectional densities; this is visible as the black triangle around cell index 100 and time index 150 in the third subfigure
of row 2. The constraint in (35) ensuring that link 2 in this situation does not exceed jam density reads as follows:
0 . 9 ·θϕ
1
+ 0 . 8 ·θϕ
3
−θϕ
2
≤0 , (38)
where the r.h.s. is zero because it is proportional to the available space in the link, cf. (31) . If now (26) in Step 3a of
Algorithm 1 computes transmission rates ϕ
1
= ϕ
2
= ϕ
3
= 1 , any strictly positive transmission factor θ violates this con-
θ
straint, meaning that (28) in Step 3c yields a zero value. Here, the transmission rate adjustment of (27) in Step 3a takes
ϕ ϕ
notable effect. A more detailed inspection of the simulation process reveals that the rates
1
and
3
are reduced such that
θ
a strictly positive transmission factor becomes feasible and the node eventually clears all flow. As stated before, this ad-
justment is to be understood as a modeling degree of freedom that may or may not be used, or even modified, depending
on what node behavior is desired.
16

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 15. Jülich experiment, reproduced with permission of S. Holl.
6.2.3. Comparison to a real dataset
The following study demonstrates the model’s ability to approximate a real dataset, including the encoding of differently
wide channels. The data collection is described in Chapter 3 of Holl, (2016)
Fig. 15 displays the considered symmetric three-leg intersection. Trajectory data and detailed documentation are available
under the DOI 10.34735/ped.2013.3 . The “passes” 2–6 of the experimental series “A” are considered; the first pass of this
series is excluded because it uses a systematically different configuration.
Pedestrians enter the intersection straight-on from all approaches. They are given directional instructions such that the
flow from each approach splits approximately uniformly into the two other channels. Pedestrians leave the channel leading
them away from the node to the side. The passes differ only in their (in-)flow levels, which are controlled by setting the
width b
in
of the entry gates. The number of participants in the experiment is large enough to ensure that the entry gate
width rather than a possible lack of pedestrians available for entering limits the inflow. The fixed channel width near the
central node is 4 meters, the length of each channel is between 9.02 meters when excluding the triangular central node and
10.17 meters when measuring all the way to the node’s center point.
Modeling the variable entry gate width requires interfacing differently wide cells (resp. channels). This can be formulated
in different ways; the following presentation adheres as much as possible to the so far adopted linear channel representa-
tion. The physical width b
phys
of a cell is translated into a unit-less multiple b
rel
of a single pedestrian’s width b
ped
:
b
rel
=
b
b
p
p
h
e
y
d
s . (39)
With (cid:3)x the cell length and c the (direction-specific) number of pedestrians in the cell, the width-normalized density (cid:2) ˜ is
defined per length unit and per (unit-less) width unit: 1
(cid:2) ˜ = c (cid:3) . (40)
b
rel
x
The width-normalized density can be thought of as representing a b
ped
wide slice of the cell. Inserting width-normalized
densities into the sending and receiving flow functions hence yields the sending and receiving flows of a b
ped
wide cell slice,
which need to be rescaled to match the physical cell dimensions:
S = b
rel
·S ( (cid:2) ˜ | (cid:2) ˜ (cid:4) ) (41)
1 Not normalizing with b rel does not simplify the formulation because it requires to make the conflict delay parameter dependent on the cell width. This
fact can be read out of, e.g., (3) , where scaling the jam density with the cell width unjustifiably changes the longitudinal backward wave speed unless one
also scales the conflict delay parameter anti-proportionally with that density.
17

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
(cid:2) (cid:3)
R = b
rel
·R (cid:2) ˜ | (cid:2) ˜ (cid:4) (42)
with
(cid:2) (cid:4)
being the width-normalized counter-density. Processing these flows in the interface model (12) or the INM yields
flow rates that match the physical cell widths. The total number of pedestrians (cid:3)c transmitted at flow rate q during (cid:3)t
time units is (cid:3)c = q (cid:3)t. The resulting width-normalized density change is hence
(cid:3)
(cid:3)(cid:2) ˜ = q (cid:3) t . (43)
b
rel
x
The scalings with b
rel
cancel out within a homogeneous channel, where adjacent cells have the same cell width; this can
be seen by inserting (cell- and direction-specific versions of) (41), (42) into (12) and combining the result with (43) . When
interfacing differently wide channels, however, b
rel
becomes cell-specific and does not cancel out.
The simulation scenario is constructed similarly to what is shown in Fig. 12 ; each approach is composed of 10 cells of
1 meter length each. The bidirectional INM representing the central node uses symmetric turning fractions, just as shown
in (36) . The system boundaries are modeled by adding one INM to the peripheral end of each approach. Each such INM is
connected to one additional entry and one exit cell, which differ from the within-channel cells only in the following regards:
The densities in the exit cells are set to zero throughout the simulation, meaning that there is no spill-back from outside of
the system. Each entry cell is as wide as the entry gate. In every simulation time step, it is filled (up to jam density) with
pedestrians waiting to enter the approach. In the real experiment, the entry gates are eventually closed such that the system
clears; the closing times, which are not exactly available, differ across passes and even across approaches. 2 This cannot be
represented in the model, where the number of pedestrians available to enter the system from each approach is set to one
third of all pedestrians having entered the system in the corresponding pass and leaving the gates open throughout.
Each row in Figs. 16 and 17 corresponds to one pass, using a different entry gate width b
in
. Note the different scalings
of the ordinates. The left column shows real inflow rates from all three approaches into the triangular node area shown in
Fig. 15 , obtained by counting node entries per five-second interval. The right column presents the corresponding simulated
flows. By symmetry of the model set-up, the flows in all three approaches are identical. The different curves are obtained
using different conflict delay parameters D = 0 . 5 s, 1 . 0 s, 1 . 5 s, 2 . 0 s with otherwise fixed values for vˆ = 1 m/s, (cid:2) ˆ = 5 ped/m,
and b
ped
= 0 . 61 m (following Fruin et al., 1971 , p.67). The model is simulated at 0 . 5 s time steps.
The real inflow curves (left columns) exhibit, overall, a noisy and roughly rectangular shape. As the inflow gate width
increases, the realized node inflows increase only mildly; this can be attributed to the presence of counter-flows. For larger
entry gates, one observes in Fig. 17 an initial inflow peak in all approaches. It can be explained by the physical extent of the
central node, where it takes a while until the flow-reducing effect of conflicts arising within the node propagate back into
the approaches. Some approaches also exhibit flow peaks shortly before the system clears. This is a result of the approaches
running empty at different times, meaning that the last pedestrians in the system are less obstructed by counter-flows.
The simulated inflow curves (right columns) are obtained by measuring the center-bound inflow into the cell nearest to
the central INM. Given the cell length of one meter, this approximates the inflow to the triangular central region, which
separates the approaches by 1 . 15 m from the triangle’s center point. One still recognizes overall rectangular, now smeared-
out, flow profiles. The higher the conflict delay parameter D, the more friction arises in the system, resulting in lower
flow rates and longer clearance times. The model captures the appearance of an initial inflow peak, cf. Fig. 17 . Just like
in the real data, this peak is absent or at least less distinct in the experiments with narrower entry gates, cf. Fig. 16 . For
lower entry gate widths and smaller conflict delay parameters, one observes a second simulated flow peak, which arises as
follows. The initial system inflows proceed unhindered to the central INM, where they encounter each other. The resulting
flow drop propagates away from the central node into the approaches, creating the downward flank of the first flow peak. It
follows a phase during which the flow and density profiles in all channels approach stationarity. For sufficiently narrow entry
gates and small conflict delays, the stationary flows are higher than what is observed just before the initially unidirectional
approach flows collide with each other. This increase forms the upward flank of the second peak, which falls again as the
system clears.
A more precise calibration of this scenario is not attempted; a major obstacle are the in detail unknown gate opening
and closing times. One may note that a conflict delay parameter of D = 1 . 5 s yields simulated flows that are in terms of
flow levels and durations, as well as overall flow profile shapes near the real data. Even without detailed calibration and
validation, it can safely be concluded that the model is structurally capable of capturing bidirectional spatiotemporal flow
dynamics in non-trivial channel configurations.
7. Summary
This article formulates a model for bidirectional pedestrian flows across linear and multi-leg intersections. The model
rests on the development of bidirectional sending and receiving functions, which are compatible with the bidirectional fun-
damental diagram of Flötteröd and Lämmel (2015) . It is demonstrated how spatiotemporal bidirectional flows on pedestrian
2 The available trajectory data does not extend to the gate region, neither does the supplementary video footage cover all gates.
18

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 16. Jülich experiment, node inflows for narrow entry gates.
networks can be simulated by inserting these sending and receiving functions into a bidirectional cell-transmission model
and adopting the incremental node model of Flötteröd and Rohde (2011) to represent multidirectional pedestrian intersec-
tions. The model is illustrated through several synthetic simulation experiments and configured to qualitatively reproduce a
real dataset.
The model relies on few parameters, which can be interpreted as bidirectional counterparts of the parameters used in a
unidirectional kinematic wave model with a triangular fundamental diagram: speed limit, jam density, conflict delay (trans-
lating into a backward wave speed) for the dynamics on a linear link, turning fractions to distribute flows across multiple
19

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Fig. 17. Jülich experiment, node inflows for wide entry gates.
downstream links. The model is compatible with the KWM where such comparisons are meaningful (i.e. in unidirectional
flow episodes), the bidirectional additions yield plausible spatiotemporal dynamics (flows decreasing and congestion/delay
increasing as counter-density increases) that respect relevant physical constraints (mass conservation, densities between
zero and jam density).
The primary simplification of the model when compared to the physical reality of pedestrian movement is its exclusively
longitudinal representation of pedestrian flow. Even though it is possible to combine channels of possibly different width
into entire networks, flow and congestion propagation are only one-dimensionally described along the linear channels. A
20

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
truly two-dimensional extension is not attempted in the present article, even though it clearly would widen the model’s
applicability to, e.g., stations or stadiums.
The model’s lack of two-dimensional dynamics carries over to its representation of intersections, which are treated as
points without spatial extent and without internal dynamics or geometry-dependent effects. For instance, a North → South
flow will interact differently with an East → West flow (they need to move through each other) than a North → East flow with
a South → West flow (which may move side-by-side through the node). Also, there may be an effect of the angle at which
pedestrian streams cross. The model in its current form does not capture such effects; it may be possible to adopt existing
extensions from point-like unidirectional vehicular flow models ( Corthout et al., 2012; Flötteröd and Rohde, 2011 ).
CRediT authorship contribution statement
Elhabib Moustaid: Conceptualization, Methodology, Software, Writing - original draft. Gunnar Flötteröd: Conceptualiza-
tion, Methodology, Software, Supervision, Writing - review & editing.
Acknowledgements
This work was partially supported by the PETRA project, funded by the European Commission 7th Framework Programme
( FP7-SMARTCITIES-2013 ) under project number 609042. The anonymous reviewers provided very helpful comments on an
earlier version of this document.
Appendix A. Monotonicity of the bidirectional FD
The linear form of the FD over the SR and RS regions renders a more detailed analysis of these regimes unnecessary.
Over the SS region, one obtains
|     | ((cid:2) | | (cid:2) (cid:4) ) | (cid:2)       |                                   |     |                                     | (cid:3)       |        |
| --- | -------- | ------------------- | ------------- | --------------------------------- | --- | ----------------------------------- | ------------- | ------ |
|     | d FD     |       = C ·         | (  1 + D vˆ   | (cid:2))  2 + 2 D 2 vˆ  2 (cid:2) |     | (cid:2) (cid:4) −D 2 vˆ  2 ((cid:2) | (cid:4) )  2  |        |
|     | (cid:2)  |                     |               |                                   |     |                                     |               | (A.1)  |
|     | d        |                     |               |                                   |     |                                     |               |        |
with C = vˆ /  (1 + D vˆ  ((cid:2) (cid:2) (cid:4) )) 2 > 0 . The SS region is delineated by  (cid:2) (cid:4) ≤(cid:2)  ∗((cid:2)) . Inserting (2a) and re-arranging yields
|     |                   |                           |  +    |          |          |                   |     |     |
| --- | ----------------- | ------------------------- | ----- | -------- | -------- | ----------------- | --- | --- |
|     |                   |                           |       | (cid:14) | (cid:14) | (cid:15) (cid:15) |     |     |
|     | d FD  ( (cid:2)   | |   (cid:2)   (cid:4) )   |       |          | D  vˆ    |    (cid:2) ˆ      |     |     |
≥ (  1 + D vˆ   (cid:2))  2 · 1 − 2  + 2 D 2 vˆ  2 (cid:2)   (cid:2)   (cid:4)  (A.2)
|     | (cid:2)               |                   |      |     | 2 + |  vˆ (cid:2) |     |        |
| --- | --------------------- | ----------------- | ---- | --- | --- | ----------- | --- | ------ |
|     | d                     |                   |      |     |     | D    ˆ      |     |        |
|     | > 2 D 2 vˆ  2 (cid:2) | (cid:2) (cid:4) ≥ | 0 ,  |     |     |             |     |        |
|     |                       |                   |      |     |     |             |     | (A.3)  |
(cid:2)
meaning that the FD is strictly monotonously increasing with  over the SS region. From
|     | d FD  ( (cid:2) | | (cid:2) (cid:4) )  |     | ( 1  + D       |  vˆ (cid:2) ) (cid:2) |                |     |        |
| --- | --------------- | -------------------- | --- | -------------- | --------------------- | -------------- | --- | ------ |
|     |                 |       = −2 D vˆ  2 · |     | (cid:2)        |                       | (cid:3) < 0 ,  |     |        |
|     | (cid:2)         | (cid:4)              |     |                | (cid:2) (cid:2)       |                |     | (A.4)  |
|     | d               |                      |     | 1 +  D  vˆ   ( |  +     (cid:4)  )     |   2            |     |        |
(cid:2) (cid:4)
it follows that FD is strictly monotonously decreasing with    over the SS region.
Appendix B. Proof of Proposition 1
The following two implications of (1) , (2a) are needed; see Fig. 1 for geometrical intuition:
|     | (cid:2)  ≤(cid:2) ∗(        | (cid:2)  ’ )  ⇒  | (cid:2)  ≤(cid:2) ˆ  / 2            |     |     |     |     |        |
| --- | --------------------------- | ---------------- | ----------------------------------- | --- | --- | --- | --- | ------ |
|     |                             |                  |                                     |     |     |     |     | (B.1)  |
|     | (cid:2)  ≥(cid:2) ∗((cid:2) | (cid:4) )  ⇒     | (cid:2) (cid:4) ≤(cid:2) ∗((cid:2)) |  .  |     |     |     |        |
|     |                             |                  |                                     |     |     |     |     | (B.2)  |
(cid:2) (cid:4) ,
The following property of the critical flow as defined in (7a), (7b) is also needed: For all feasible counter-densities
one has
|     | ∗((cid:2) (cid:4) ) | (cid:2)   |     |     |     |     |     |        |
| --- | ------------------- | --------- | --- | --- | --- | --- | --- | ------ |
|     | q     ≥w            | ˆ  / 2 .  |     |     |     |     |     | (B.3)  |
|     |                     | {         | }   | {   |     | }   |     |        |
Let q  i  = min   S  i,l  , R  i,r   resp. q  j  = min   S  j,r  , R  j,l   be the flow towards the right resp. left in Fig. 4 .
Two cases for the link left of the interface are considered.
| 1. For  | (cid:2)   ≤(cid:2) |  ∗((cid:2)   ) , one has R  |     | ≥w  (cid:2) ˆ  / 2 from (B.3), (10a).  |     |     |     |     |
| ------- | ------------------ | --------------------------- | --- | -------------------------------------- | --- | --- | --- | --- |
|         | j,l                | i,l                         |     | j,l                                    |     |     |     |     |
2. For  (cid:2)   ≥(cid:2)  ∗((cid:2)   ) , one has S  = w (cid:2)   i,l from (B.2), (9b) and R  = w (  (cid:2) ˆ  −(cid:2)   ) from (11c). In combination with (1) , this
|             | j,l  | i,l                |     | i,l                  |     |          | j,l  j,l  |     |
| ----------- | ---- | ------------------ | --- | -------------------- | --- | -------- | --------- | --- |
| leads to R  |      | ≥S  i,l . Since q  |     | ≤S  , one obtains R  |     | ≥q  i .  |           |     |
|             | j,l  |                    | i   | i,l                  |     | j,l      |           |     |
Combining these cases leads to
|     | ≥min    | { , w  | (cid:2) ˆ  / 2  }.   |     |     |     |     |        |
| --- | ------- | ------ | -------------------- | --- | --- | --- | --- | ------ |
|     | R  j,l  |  q  i  |                      |     |     |     |     | (B.4)  |
Three cases for the link right of the interface are considered.
21

E. Moustaid and G. Flötteröd  Transportation Research Part B 145 (2021) 1–23
|     | (cid:2) ≥(cid:2) |  ∗((cid:2) |     |     | (cid:2) ˆ  −(cid:2) |     |     | (cid:2) |     |     |     |
| --- | ---------------- | ---------- | --- | --- | ------------------- | --- | --- | ------- | --- | --- | --- |
1. For    i,r    j,r  ) , one obtains R  i,r  = w (    i,r  ) from (11c) and S  j,r  = w   j,r from (B.2), (9b). Combined, this leads to
|     | S  = R    | −w (  (cid:2) ˆ  −(cid:2) |   −(cid:2) |   ) .  |     |     |     |     |     |     |     |
| --- | --------- | ------------------------- | ---------- | ------ | --- | --- | --- | --- | --- | --- | --- |
|     | j,r  i,r  |                           | i,r        | j,r    |     |     |     |     |     |     |     |
2. For  (cid:2)   ≤(cid:2)  ∗((cid:2)   ) and  (cid:2)   ≤(cid:2)  ∗((cid:2)   ) , one has R  = w (  (cid:2) ˆ  −(cid:2)  ∗((cid:2)   )) from (B.1) , (11a). By under-criticality of  (cid:2)   , this
|     | i,r  | j,r  |     | j,r  i,r  |     | i,r  | j,r  |     |     | i,r  |     |
| --- | ---- | ---- | --- | --------- | --- | ---- | ---- | --- | --- | ---- | --- |
implies R  ≤w (  (cid:2) ˆ  −(cid:2)   ) . Further, the sending flow S  j,r is given by (9a). For a given  (cid:2)   , its minimum value of w (cid:2)
|     |     | i,r  | i,r  |     |     |     |     |     | j,r  |     | j,r  |
| --- | --- | ---- | ---- | --- | --- | --- | --- | --- | ---- | --- | ---- |
is attained at  (cid:2)   =  (cid:2)  ∗((cid:2)   ) due to monotonicity of the sending function. Combining these results leads to S  ≥R  −
|     |                          | i,r           |     | j,r  |     |     |     |     |     | j,r  | i,r  |
| --- | ------------------------ | ------------- | --- | ---- | --- | --- | --- | --- | --- | ---- | ---- |
|     | w (  (cid:2) ˆ  −(cid:2) | −(cid:2) ) .  |     |      |     |     |     |     |     |      |      |
  i,r    j,r
(cid:2) ≥(cid:2)  ∗((cid:2) ) , one has S  ≥w  (cid:2) ˆ  / 2 from (B.3), (8b) and R  = w  (cid:2) ˆ  / 2 from (11b). In combination with (1) , this leads
| 3. For  |   j,r         |   i,r                 |                               | j,r           |        |                   | i,r  |     |     |     |        |
| ------- | ------------- | --------------------- | ----------------------------- | ------------- | ------ | ----------------- | ---- | --- | --- | --- | ------ |
|         | ≥R            | ≥R                    | −w (  (cid:2) ˆ  −(cid:2)     | −(cid:2)      | ) .    |                   |      |     |     |     |        |
|         | to S  j,r     | i,r  i,r              |                               |   i,r    j,r  |        |                   |      |     |     |     |        |
|         | Given that q  | i  ≤R                 | i,r  , all three cases imply  |               |        |                   |      |     |     |     |        |
|         |               |                       | (cid:2) ˆ  −(cid:2)           | −(cid:2)      |        |                   |      |     |     |     |        |
|         | S  ≥q         | −w  (                 |                               |   )  .        |        |                   |      |     |     |     | (B.5)  |
|         | j,r           | i                     | i,r                           | j,r           |        |                   |      |     |     |     |        |
|         | Combining (B  | .4) and (B.5) with q  |                               | = min         | {   S  | , R  }  leads to  |      |     |     |     |        |
|         |               |                       |                               | j             | j,     | (cid:10)r  j,l    |      |     |     |     |        |
(cid:9)
|     |               |     | ( (cid:2) ˆ  −(cid:2) | −(cid:2) )    | (cid:2)         |     |     |     |     |     |        |
| --- | ------------- | --- | --------------------- | ------------- | --------------- | --- | --- | --- | --- | --- | ------ |
|     | q  j  ≥min q  | i   | −w                    |   i,r    j,r  |  , w  ˆ  / 2 .  |     |     |     |     |     | (B.6)  |
This expression is further analyzed in two cases.
1.  (cid:2)   ≥(cid:2) ˆ  / 2 . In this case, R  = w  (cid:2) ˆ  / 2 from (11b), which in combination with q  ≤R  i,r implies q  −w (  (cid:2) ˆ  −(cid:2)   −(cid:2)   ) ≤w  (cid:2) ˆ  / 2 .
|     | j,r  |     |     | i,r  |     |     |     | i   | i  i,r  | j,r  |     |
| --- | ---- | --- | --- | ---- | --- | --- | --- | --- | ------- | ---- | --- |
The second argument of the min function in (B.6) hence has no effect.
(cid:2) ≤(cid:2) ˆ  / 2 . This implies q  −w (  (cid:2) ˆ  −(cid:2) −(cid:2) ) ≤q  −w (  (cid:2) ˆ  −(cid:2) ) + w  (cid:2) ˆ  / 2 . One further obtains R  ≤w (  (cid:2) ˆ  −(cid:2) ) from (11a)
| 2.  |   j,r  |     |     | i   |   i,r    j,r  | i   |   i,r  |     | i,r  |   i,r  |     |
| --- | ------ | --- | --- | --- | ------------- | --- | ------ | --- | ---- | ------ | --- |
≤R
and (11c), which with q  i  i,r again implies that the second argument of the min function in (B.6) has no effect.
Overall, one hence obtains
(cid:2) ˆ  −(cid:2) −(cid:2)
|     | q  −q  | ≤w  (   |      |   )  .  |     |     |     |     |     |     | (B.7)  |
| --- | ------ | ------- | ---- | ------- | --- | --- | --- | --- | --- | --- | ------ |
|     | i      | j       | i,r  | j,r     |     |     |     |     |     |     |        |
Noting from (3) that w ≤vˆ  ≤(cid:3)x/ (cid:3)t, this implies
|     | (cid:2) | (cid:3)     | (cid:2)             | (cid:3)              |     |     |     |     |     |     |        |
| --- | ------- | ----------- | ------------------- | -------------------- | --- | --- | --- | --- | --- | --- | ------ |
|     | −q      | (cid:3) t ≤ | (cid:2) ˆ  −(cid:2) | −(cid:2) (cid:3) x.  |     |     |     |     |     |     |        |
|     | q  i    | j           |                     |   i,r    j,r         |     |     |     |     |     |     | (B.8)  |
The l.h.s. of this expression is the amount by which the total occupancy (in pedestrian units) of the right cell is increased.
It is not larger than the total available space, which is represented by the r.h.s. The jam density in the right cell can hence
not be exceeded. Symmetrical arguments ensure the same for the left cell.
References
Asano, M. , Sumalee, A. , Kuwahara, M. , Tanaka, S. , 2007. Dynamic cell transmission-based pedestrian model with multidirectional flows and strategic route
choices. Transp. Res. Rec. J.Transp. Res. Board 42–49 .
Blue, V.J. , Adler, J.L. , 2001. Cellular automata microsimulation for modeling bi-directional pedestrian walkways. Transp. Res. Part B 35 (3), 293–312 .
Bode, N.W. , Chraibi, M. , Holl, S. , 2019. The emergence of macroscopic interactions between intersecting pedestrian streams. Transp. Res. Part B 119, 197–210 .
Burstedde, C. , Klauck, K. , Schadschneider, A. , Zittartz, J. ,2001. Simulation of pedestrian dynamics using a two-dimensional cellular automaton. Physica A
295 (3), 507–525 .
Chen, X., Treiber, M., Kanagaraj, V., Li, H., 2018. Social force models for pedestrian traffic - state of the art. Transp. Rev. 38 (5), 625–653. doi: 10.1080/
01441647.2017.1396265 .
Chraibi, M., Seyfried, A., Schadschneider, A., 2010. Generalized centrifugal-force model for pedestrian dynamics. Phys. Rev. E 82 (4), 046111. doi: 10.1103/
PhysRevE.82.046111 .
Corthout, R. , Flötteröd, G. , Viti, F. , Tampere, C. , 2012. Non-unique flows in macroscopic first-order intersection models. Transp. Res. Part B 46 (3), 343–359 .
Daganzo, C.F., 1994. The cell transmission model: a dynamic representation of highway traffic consistent with the hydrodynamic theory. Transp. Res. Part B
28 (4), 269–287. doi: 10.1016/0191-2615(94)90 0 02-7 .
Dias, C., Lovreglio, R., 2018. Calibrating cellular automaton models for pedestrians walking through corners. Phys. Lett. A 382 (19), 1255–1261. doi: 10.1016/
j.physleta.2018.03.022 .
Feliciani, C., Nishinari, K., 2016. Empirical analysis of the lane formation process in bidirectional pedestrian flow. Phys. Rev. E 94 (3), 032304. doi: 10.1103/
PhysRevE.94.032304 .
Flötteröd, G., Lämmel, G., 2015. Bidirectional pedestrian fundamental diagram. Transp. Res. Part B 71, 194–212. doi: 10.1016/j.trb.2014.11.001 .
Flötteröd, G., Rohde, J., 2011. Operational macroscopic modeling of complex urban road intersections. Transp. Res. Part B 45 (6), 903–922. doi: 10.1016/j.trb.
2011.04.001 .
Fruin, J. , of Urban Designers, M.A. , Planners, E. , 1971. Pedestrian Planning and Design. Metropolitan Association of Urban Designers and Environmental
Planners .
Fu, Z. , Yang, L. , Rao, P. , Zhang, T. , 2013. Interactions of pedestrians interlaced in T-shaped structure using a modified multi-field cellular automaton. Int. J.
Mod. Phys. C 24 (04), 1350024 .
Guo, R.-Y. , Huang, H.-J. , Wong, S. , 2011. Collection, spillback, and dissipation in pedestrian evacuation: a network-based method. Transp. Res. Part B 45 (3),
490–506 .
Gupta, A., Pundir, N., 2015. Pedestrian flow characteristics studies: a review. Transp. Rev. 35 (4), 445–465. doi: 10.1080/01441647.2015.1017866 .
Gårder, P., 1989. Pedestrian safety at traffic signals: a study carried out with the help of a traffic conflicts technique. Accid. Anal. Prev. 21 (5), 435–4 4 4.
doi: 10.1016/0 0 01-4575(89)90 0 04-3 .
Helbing, D. , Molnar, P. , Farkas, I.J. , Bolay, K. , 2001. Self-organizing pedestrian movement. Environ. Plann. B 28 (3), 361–383 .
Helbing, D., Molnár, P., 1995. Social force model for pedestrian dynamics. Phys. Rev. E 51 (5), 4282–4286. doi: 10.1103/PhysRevE.51.4282 .
Holl, S. , 2016. Methoden für die Bemessung der Leistungsfähigkeit multidirektional genutzter Fußverkehrsanlagen Doctoral dissertation. Universität Wup-
pertal, Fakultät für Architektur und Bauingenieurwesen .
Hussein, M., Sayed, T., 2017. A bi-directional agent-based pedestrian microscopic model. Transp. A 13 (4), 326–355. doi: 10.1080/23249935.2016.1266531 .
Isobe, M. , Adachi, T. , Nagatani, T. , 2004. Experiment and simulation of pedestrian counter flow. Physica A 336 (3), 638–650 .
Lebacque, J. , 1996. The Godunov scheme and what it means for first order traffic flow models. In: Lesort, J.-B. (Ed.), Proceedings of the 13th International
Symposium on Transportation and Traffic Theory. Pergamon, Lyon, France, pp. 647–677 .
22

E. Moustaid and G. Flötteröd Transportation Research Part B 145 (2021) 1–23
Lee, C., Abdel-Aty, M., 2005. Comprehensive analysis of vehicle-pedestrian crashes at intersections in Florida. Accid. Anal. Prev. 37 (4), 775–786. doi: 10.1016/
j.aap.2005.03.019 .
Løvås, G.G., 1994. Modeling and simulation of pedestrian traffic flow. Transp. Res. Part B 28 (6), 429–443. doi: 10.1016/0191-2615(94)90013-2 .
Peng, Y.-C. , Chou, C.-I. ,2011. Simulation of pedestrian flow through a ”T”intersection: a multi-floor field cellular automata approach. Comput Phys Commun
182 (1), 205–208 .
Schadschneider, A., Chraibi, M., Seyfried, A ., Tordeux, A ., Zhang, J., 2018. Pedestrian dynamics: from empirical results to modeling. In: Gibelli, L., Bellomo, N.
(Eds.), Crowd Dynamics, Volume 1: Theory, Models, and Safety Problems. In: Modeling and Simulation in Science, Engineering and Technology. Springer
International Publishing, Cham, pp. 63–102. doi: 10.1007/978- 3- 030- 05129- 7 _ 4 .
Schelhorn, T. , O’Sullivan, D. , Haklay, M. , Thurstain-Goodwin, M. , 1999. STREETS: An Agent-Based Pedestrian Model. Technical Report. Centre for Advanced
Spatial Analysis, University College London, England .
Shukla, P.K. , 2010. On modeling and evolutionary optimization of nonlinearly coupled pedestrian interactions. In: Chio, C.D., Cagnoni, S., Cotta, C., Ebner, M.,
Ekárt, A., Esparcia-Alcazar, A.I., Goh, C.-K., Merelo, J.J., Neri, F., Preuß, M., Togelius, J., Yannakakis, G.N. (Eds.), Applications of Evolutionary Computation
6024. In: Lecture Notes in Computer Science. Springer Berlin Heidelberg, pp. 21–30 .
Smits, E.-S., Bliemer, M.C.J., Pel, A.J., van Arem, B., 2015. A family of macroscopic node models. Transp. Res. Part B 74, 20–39. doi: 10.1016/j.trb.2015.01.002 .
Tajima, Y. , Nagatani, T. , 2002. Clogging transition of pedestrian flow in T-shaped channel. Physica A 303 (1), 239–250 .
Tajima, Y. , Takimoto, K. , Nagatani, T. , 2002. Pattern formation and jamming transition in pedestrian counter flow. Physica A 313 (3), 709–723 .
Takimoto, K. , Tajima, Y. , Nagatani, T. , 2002. Effect of partition line on jamming transition in pedestrian counter flow. Physica A 308 (1), 460–470 .
Thompson, P.A., Marchant, E.W., 1995. A computer model for the evacuation of large building populations. Fire Saf J 24 (2), 131–148. doi: 10.1016/
0379-7112(95)0 0 019-P .
Turner, A. , Penn, A. , 2002. Encoding natural movement as an agent-based system: an investigation into human pedestrian behaviour in the built environ-
ment. Environ. Plann. B 29 (4), 473–490 .
Wang, T., Chen, J., 2009. An improved cellular automaton model for urban walkway bi-directional pedestrian flow. In: 2009 International Conference on
Measuring Technology and Mechatronics Automation, vol. 3, pp. 458–461. doi: 10.1109/ICMTMA.2009.252 .
Xie, S. , Wong, S. , 2015. A Bayesian inference approach to the development of a multidirectional pedestrian stream model. Transp. A 11 (1), 61–73 .
Zanlungo, F., Ikeda, T., Kanda, T., 2011. Social force model with explicit collision prediction. EPL 93 (6), 68005. doi: 10.1209/0295-5075/93/68005 .
Zhang, J. , 2012. Pedestrian fundamental diagrams: Comparative analysis of experiments in different geometries. Forschungszentrum Jülich Phd dissertation .
Zhang, J., Klingsch, W., Rupprecht, T., Schadschneider, A., Seyfried, A., 2011a. Empirical study of turning and merging of pedestrian streams in T-junction.
arXiv preprint arXiv:1112.5299 .
Zhang, J. , Klingsch, W. , Schadschneider, A. , Seyfried, A. , 2011. Transitions in pedestrian fundamental diagrams of straight corridors and T-junctions. J. Stat.
Mech 2011 (06), P06004 .
Zhang, J. , Klingsch, W. , Schadschneider, A. , Seyfried, A. , 2013. Experimental study of pedestrian flow through a T-junction. Traffic Granular Flow’11 241–249 .
Zhang, J. , Seyfried, A. , 2014. Comparison of intersecting pedestrian flows based on experiments. Physica A 405, 316–325 .
Zheng, X., Zhong, T., Liu, M., 2009. Modeling crowd evacuation of a building based on seven methodological approaches. Build Environ 44 (3), 437–445.
doi: 10.1016/j.buildenv.20 08.04.0 02 .
23