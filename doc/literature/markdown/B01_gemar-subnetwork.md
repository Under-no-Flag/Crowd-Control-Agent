Subnetwork Analysis for Dynamic
Traffic Assignment Models
Strategy for estimating demand at Subnetwork Boundaries

Mason D. Gemar, Jack W. Bringardner, Stephen D. Boyles,
and Randy B. Machemehl

Dynamic traffic assignment (DTA) can be used to model impacts of
traffic control plan scenarios on travel behavior. However, using DTA
for modeling construction project impacts is limited by the computa-
tional time required to simulate entire roadway networks. DTA model-
ing of a subarea surrounding these work zones extracted from a larger
network can decrease the overall run time. A particular issue of interest
is estimating dynamic demand along the boundary of the selected sub-
network. Often demand at the subnetwork boundary is based on flows
extracted from a full, base network analysis. However, it is likely that
impacts within the subnetwork caused by traffic control plans will extend
beyond the boundary and affect this demand. The use of a logit model to
reassign demand at subnetwork boundary centroids on the basis of dif-
ferences in internal (subnetwork) travel times between base and impact
scenarios is presented. The proposed methodology was implemented by
using several software programs linked through automated scripts. The
method’s implementation and the results from a case study are pre-
sented. Implementing the logit formulation was found to provide bet-
ter estimates of subnetwork demand, specifically along the boundary,
when compared with use of a fixed demand table extracted from the
vehicle trajectories of the full network model under base conditions.
Ultimately, the findings were encouraging and suggest that the strategy
could enhance the accuracy of subnetwork demand estimation.

Dynamic traffic assignment (DTA) analyses provide a more accu-
rate account of network conditions and traffic congestion than static
traffic assignment (STA) models. Representing time-variable travel
behavior,  DTA  models  forecast  changes  in  network  demand  and
congestion  throughout  a  chosen  time  period.  Efforts  have  been
made to develop DTA methods in response to the limitations of
STA models, which are unable to provide disaggregate, minute-to-
minute flows and related travel times. DTA allows users to investi-
gate temporal changes in traffic flow with the flexibility to analyze
regional or corridor-level travel behavior (1). This ability is impor-
tant for analyzing incident impacts or planned activities that limit

M. D. Gemar, Center for Transportation Research, University of Texas at Austin,
1616  Guadalupe  Street,  Suite  4.202,  Austin,  TX  78701.  J. W.  Bringardner,
S. D. Boyles, and R. B. Machemehl, Department of Civil, Architectural, and Environ-
mental Engineering, University of Texas at Austin, 301 East Dean Keeton Street,
ECJ 6.9, Austin, TX 78712. Corresponding author: M. D. Gemar, mdgemar@
utexas.edu.

Transportation Research Record: Journal of the Transportation Research Board,
No. 2466, Transportation Research Board of the National Academies, Washington,
D.C., 2014, pp. 153–161.
DOI: 10.3141/2466-17

the capacity of network elements, such as construction project traffic
control plans (TCPs).

DTA models have been shown to effectively estimate network
impacts of short- and long-term construction projects on area traffic
patterns by identifying locations where congestion is prevalent (2).
However, DTA models often require extensive computational time
and computer memory to run on large urban networks. It can take
days or even weeks to reach an acceptable level of DTA model con-
vergence, and properly evaluating TCPs may require the creation of
many model variations to represent all alternatives and phases for a
single construction project.

Evaluation of network impacts resulting from construction proj-
ects, including multiple-phase TCPs, might ideally not require full
reanalysis of the entire network for each scenario. The majority of
impacts due to an incident or small capacity reduction occur within a
localized area (1, 3). Analyzing only a portion of the network, includ-
ing the area in the immediate vicinity of roadways modified as part
of a TCP, may offer a more efficient alternative. Subnetwork analysis
can be used to model a number of scenarios, such as those outlined in
a TCP, at a fraction of the computational time and resources required
to reanalyze the entire network.

The  crucial  element  in  developing  subnetwork  analysis  meth-
odology is the need to preserve accuracy relative to reanalysis of
the entire network. This element involves balancing two important
aspects of the subnetwork analysis process: subnetwork selection and
accounting for the area beyond the subnetwork. Proper subnetwork
selection can result in containing the majority of impacts to traffic
and corresponding user behavior, or at least the primary impacts,
within the subnetwork boundaries. However, it is likely that sig-
nificant changes in route selection outside of the subnetwork may
occur because of congestion generated inside the subnetwork. These
changes must be considered before implementation of subnetwork
DTA models.

A strategy is presented to account for changes in subnetwork bound-
ary demand due to changes in user behavior beyond the subnetwork
limits. Logit model formulas are used to adjust boundary demand
based on changes to travel times occurring within the subnetwork.

Project Background

The underlying goal of this research was to develop a process for
performing DTA analysis with a portion of a large network, or sub-
network, while implementing a strategy for representing potential
changes in demand occurring along the subnetwork boundary. For

153

154

Transportation Research Record 2466

the specific models generated as part of this study, the full network
is the downtown network for the City of Austin, Texas. The Austin
downtown network was chosen since its boundaries were carefully
delineated by researchers at the Center for Transportation Research
(CTR) on the basis of border characteristics, including major roadways
and natural boundaries.

The Austin downtown network can be used as a stand-alone pro-
totype because it has been verified by CTR through an in-depth field
review and calibrated for use with the DTA software with available
traffic count and signal timing information. All network analyses
completed as part of this project were performed with Visual Inter-
active System for Transportation Algorithms (VISTA) software and
the downtown network for the afternoon peak period (4). Figure 1
illustrates the comparison between the downtown network compo-
nents in ArcGIS (extracted from VISTA) and a road map of the same
area. The map shows the roadway and natural boundaries established
for the subnetwork.

As stated, the main purpose of this research is to develop a method
to account for the portion of the network outside of the subnetwork
by using boundary demand adjustments. This method requires defin-
ing the subnetwork boundaries for each impact scenario. Several
methods have been developed for subarea selection within the Arc-
GIS software to provide identification and extraction of nodes, links,
centroids, and centroid connectors for creation of a subnetwork in
VISTA. The area included around modified links should contain the
majority of route decision points and traffic impacts resulting from a
TCP scenario; however, proper treatment of the subnetwork bound-
ary accounting for routing decisions that occur beyond the boundary
may relieve the burden of precise selection. Furthermore, selecting

a boundary inclusive of all routing decisions may result in a large
subnetwork and thus limit the efficiency of subnetwork analysis.

Changes in route assignment occurring beyond the subnetwork
boundary that affect the entry point of vehicles or reduce the overall
demand for roadways traversing the subnetwork are important. For
a downtown network, it is likely that commuters have relatively up-
to-date information about the network, including location of ongo-
ing construction projects as well as viable alternatives for avoiding
these areas. Decisions concerning route selection are likely to affect
demand at the subnetwork boundary. Therefore, creating and testing
a method for estimating changes to demand occurring at subnetwork
boundaries are necessary.

Literature review

Although a comprehensive procedure has been developed and tested
for estimating demand for subnetworks by using STA, efforts related
to DTA analyses have been limited. This section presents methods
used for the selection and analysis of subnetworks, including strat-
egies  developed  for  STA  applications.  Several  studies  have  used
subnetwork analyses for evaluating localized impacts of incidents
within  networks  and  have  applied  different  subnetwork  selection
methods.

Some  subnetwork  models  have  been  created  for  specific  por-
tions of a larger network, such as a downtown area constrained by
natural boundaries and individually calibrated, similar to the Austin
downtown network. One application involved the development of
dynamic origin–destination (O-D) matrices for portions of a large

(a)

(b)

FIGURE 1    Comparison of Austin downtown network between (a) ArcGIS layout and (b) World Street Map. (Source: Esri, DeLorme, NAVTEQ,
USGS, Intermap, iPC, NRCAN, METI, TomTom, 2013.)

Gemar, Bringardner, Boyles, and Machemehl

155

network  (5).  Another  practical  application  of  DTA  subnetwork
analysis was established by using a portion of the Calgary, Alberta,
Canada, road network to evaluate the effectiveness and accuracy
of a calibrated DTA model (6). Although these applications were
found to be effective, they relied heavily on the composition of the
larger network for determining natural subnetwork boundaries and
the availability of traffic counts for individual calibration.

More comprehensive methods for determining the traffic flow
impact area resulting from network modifications have been studied
with respect to network vulnerability, reliability, and accessibility
(3, 7–10). One study presented a vulnerability assessment in terms
of the impact of removing a link on a congested roadway network
(3). The identification of a localized impact area, or subnetwork, was
based on the determination of a size parameter. The size parameter
was an integer value that identified the connected order of neigh-
boring links to include in the subnetwork. It was determined from
several case studies that a strong correlation can exist between sub-
network and full network results depending on selection of an appro-
priate size parameter. An in-depth evaluation of different values for
the size parameter, in terms of accuracy versus computational time,
revealed that the selected size parameter should not be less than 3 or
greater than 10.

Once  the  subnetwork  has  been  selected,  the  issue  of  properly
evaluating  the  outer  portion  of  the  network  must  be  addressed.
To establish the basic framework for the DTA methodology rela-
tive to treatment of the area at or beyond the subnetwork bound-
ary, recently developed strategies for use with STA were reviewed
(11, 12). The process developed for STA models enables the sub-
network demand to be responsive to changes in travel time caused
by a network modification. This process results in production of a
modified demand table for the subnetwork that accounts for impacts
extending beyond the subnetwork. Although this method cannot be
applied  to  DTA  directly,  it  provides  a  foundation  for  estimating
demand for a contracted network.

In an attempt to implement a strategy similar to the sensitivity
analysis used in the STA subnetwork application, a discrete choice
formulation  was  examined  for  determining  adjustments  to  DTA
subnetwork boundary demand. Discrete choice models are based
on an individual’s preference for an alternative with respect to its
perceived utility and the assumption that users will choose a route
that provides the highest utility (13, 14). Ultimately, this utility rep-
resents  the  value  of  the  alternative  to  a  user  and  can  be  derived
mathematically. One type of discrete choice model, the binary logit,
determines the probability that users will select a particular route
when presented two alternatives, and if the population is known,
the corresponding number of users choosing each can be quantified.
In a chapter on stochastic network loading models, Sheffi describes
implementing a logit model as an improvement to the all-or-nothing
assignment designation (13). This study explores the use of a logit
model for reassigning the distribution of the subnetwork demand
for use with DTA.

In Sheffi’s model, the probability distribution function of the per-
ceived route travel times must be known in order to determine the
probability that a particular path will be chosen. The utility can then
be defined on the basis of travel times for the given paths and a ran-
dom utility term. This random utility term is assumed to be equal
for all paths, so it may be excluded from the formulation. A calibra-
tion or sensitivity parameter is then multiplied by the travel time on
a given path. The sensitivity parameter accounts for the impact of
route travel time on the number of users who choose a path. In other
words, a calibrated parameter of zero indicates that the available

paths will be used equally regardless of travel time differences, and
a value of infinity implies that all users will select the path with
the shortest travel time. The sensitivity parameter must be greater
than or equal to zero to be used appropriately. The following equa-
rs) of choice i for O-D pair (r, s) as
tion presents the total utility (Ui
rs) multiplied by the sensitivity
a function of the observed utility (ci
parameter (θ), plus the unobserved (random) utility (εi

rs):

U

rs
i

= −θ

c

rs
i

+ ε

rs
i

∀ ,

i r s
,

(1)

rs)
With the utility equation established, the proportion of users (Pi
choosing alternative i (i = 1, 2, . . . , J) from a set of J alternatives
for O-D pair (r, s) is presented by using the logit formulation as
follows:

rs

P
i

=

−θ

rs
c
i

e
∑

j

∀

i r s
,
,

−θ

c

rs
j

e

(2)

If the total demand (Drs) for O-D pair (r, s) is known, the specific
number of users (di

rs) choosing alternative i can be determined:

d

rs
i

=

rs
P D
i

rs

∀ ,

i r s
,

(3)

Application of the logit model involves acquiring a set of data to
calibrate the sensitivity parameter. In order to do so, the proportion
of vehicles choosing each alternative and the perceived (or experi-
enced for use with DTA) travel times on those paths must be known.
Once the sensitivity parameters have been calibrated, they can be
used along with new travel times to predict the corresponding pro-
portion of users who will choose each path. This formulation works
well within the capabilities of DTA subnetwork analysis to predict
path changes that might occur because of a TCP modification or
similar impact scenario.

A precedent exists for using a logit model to estimate modifica-
tions to demand for subnetwork models using DTA (15). The study
focused on providing an updated time-dependent O-D matrix for a
subnetwork by using a two-stage process. The first stage requires
extracting path-based traffic assignment results from the full net-
work analysis, and the second stage involves updating the O-D
demand based on traffic measurements extracted from the subnet-
work. The purpose was to investigate trips originating outside the
subnetwork  that  involve  the  choice  of  traversing  or  bypassing
the subnetwork. As a result, adjustments can be made to the O-D
table based on operational changes in the subnetwork induced by a
network modification.

anaLySiS Procedure

Researchers at CTR have developed a method for creating a subnet-
work for DTA models (16). However, the process does not explicitly
account for the external area; it simply creates new origin and des-
tination centroids at the boundary of the subnetwork and generates
O-D demand for these centroids based on trajectories for vehicles
crossing the boundary that are extracted from base (full) network
results. Again, impacts to elements within the subnetwork, such as
link capacity changes imposed as part of TCPs, may extend beyond
a  localized  area. Therefore,  a  strategy  was  developed  and  tested
in an attempt to estimate impacts to portions of the outer network
for  proper  subnetwork  analysis. This  strategy  involves  adjusting

156

Transportation Research Record 2466

demand at the subnetwork boundary after producing the subnetwork
demand for the base scenario with VISTA.

The procedure for setting up a base demand matrix at the sub-
network  boundary  is  completed  by  using  JAVA  code.  The  code
establishes new centroids at the boundary nodes of the subnetwork.
Subsequently, a new O-D matrix is created consisting of the boundary
centroids along with the internal centroids that remain part of the sub-
network selection. The base demand is extracted from the O-D data
for vehicles passing through the boundary points in the full network.
Therefore,  creation  of  a  subnetwork  and  fixed  trip  table  requires
results from a model of the full network under base conditions.

The process used at CTR may involve adjusting the subnetwork
demand to match proportions of traffic flowing out of boundary cen-
troids for each time interval based on cordon traffic counts. As such,
the exact limits of the subnetwork boundary are dependent on loca-
tions where these existing traffic counts are available. However, this
count information is not likely to be available when a subnetwork
for a TCP evaluation is created.

Instead, for purposes of this study, adjustments to traffic demand
at boundary centroids will be based solely on anticipated impacts
to travel behavior caused by the TCP that occur beyond the sub-
network. An objective of the process is to account for limitations
related to obtaining traffic counts to adjust demand by implement-
ing a more comprehensive strategy. The method applies a sensitivity
analysis to determine adjustments to boundary demand based on
changes to subnetwork travel times.

For the impact scenario, the calibrated sensitivity parameter and the
new internal travel times are used to compute a new proportion and
subsequent demand for each boundary origin. In this formulation,
the utility is simplified to be the experienced (shortest-path) travel
time only since these travel times are readily available from the
DTA model outputs.

The following logit model is used to estimate the proportion of
rs,τ) for O-D pair (r, s) using boundary centroid i from a set of
trips (Pi
J alternatives at a given departure time interval (τ) as a function of the
external and internal travel times (TT) as introduced in Equation 2:


θ −


(

TT

τ
external

+

TT

τ
internal

)





θ −


(

TT

τ
external

+

TT

τ
internal

)




e

∀

i r s
,
,

(4)

,

τ

P

rs
i

=

e
∑

j
∀

For external-to-external trips, the decision to traverse or bypass
the subnetwork is assessed; a comparison of the travel times asso-
ciated with each alternative is required. For a bypassing trip, only
an external travel time is utilized. This travel time is assumed to
remain fixed between scenarios. For traversing trips, three travel
time components are considered: an external entering travel time, an
internal travel time, and an external exiting travel time, as illustrated
in Figure 2. Again, the external components are assumed to remain
fixed, and the internal travel time is extracted from the subnetwork
models for each scenario. An equation similar to the one for the
external-to-internal trips results:

Model Formulation

P

,

τ

rs =

i

The proposed strategy is based on using a logit model to determine
adjustments to the proportions of travelers entering at each bound-
ary centroid based on changes to travel times within the subnet-
work. The method aims to make adjustments to boundary demand
that would theoretically occur on the basis of the perceived change
in utility of certain path choices that cross the subnetwork bound-
ary. This particular method focuses on using data produced from
running DTA subnetwork models for both base and impact scenario
conditions to more efficiently predict results that could be acquired
from running a lengthy impact scenario model with the full network.
The base scenario is run first and is used to calibrate the logit
model. This calibration determines the sensitivity parameters for
O-D pairs by assessing the existing proportions of users who pass
through  a  boundary  centroid  bound  for  a  particular  destination
within the subnetwork. Next, a TCP scenario is imposed on the sub-
network resulting in new traffic flows and travel times. The updated
internal travel times are then used to determine the new proportion
of vehicles entering the subnetwork boundary at each centroid as
well as to estimate those that may avoid the subnetwork altogether.
This methodology is intended to account for updates to external-to-
internal and external-to-external trips.

External-to-internal  trip  proportions  are  estimated  by  using
two  travel  time  components,  one  for  the  external  portion  of  the
trip  and  one  for  the  internal  portion,  as  shown  in  Figure  2. The
external travel time is retrieved from the full model results and is
assumed to remain fixed between scenarios since a change cannot
be assessed by using only the subnetwork. The internal travel time
varies depending on the scenario imposed on the subnetwork model.
The extracted demand at each boundary node is used to determine
the proportion of users who cross each boundary origin (entry point)
as part of their route selection. With this information along with
the base travel times, the sensitivity parameter can be calibrated.


θ −


(

e

TT

τ
external

+

TT

τ
internal

+

TT

τ
external

)





θ −


(

e

TT

τ
external

+

TT

τ
internal

+

TT

τ
external

)




θ −


(
TT

τ
external

)




+

e

∀

i r s
,
,

(5)

To reduce the computational burden, the network can be divided
into regions that represent a collection of centroids. This division is
demonstrated in Figure 2. There are two benefits to this procedure.
First, the calculations and demand adjustments can be performed
more efficiently. Second, the travel times necessary for comparison
can be readily estimated. The logit formula requires representative
travel times for each available alternative. Since the DTA results
are based on an equilibrium assignment, vehicles are assigned only
the shortest available path. Therefore, experienced travel times for
an alternative route between two centroids at the same departure
time are not likely to exist and must be estimated. This estimate can
be facilitated by grouping the centroids, a process implemented by
using a combination of software programs, including geographic
information system tools and developed code.

Model implementation

Grouping centroids provides the capability of producing travel time
estimates across multiple centroids that result from the assignment of
vehicles to paths that use different entry points for traversing trips or
cause them to bypass the subnetwork altogether. Collective estimates
of travel times are available for the different travel time components
necessary to perform the logit calculations. To define these collec-
tive components for groups of centroids, the average travel time is
weighted by demand. For the external entering portion of trips tra-
versing the subnetwork, this process involves taking the weighted
average travel time between a group of external centroids and a group
of associated boundary centroids. The external exiting portion of these
trips is computed in a similar manner, and the internal component is
obtained directly from subnetwork model results.

Gemar, Bringardner, Boyles, and Machemehl

157

(a)

(b)

(c)

FIGURE 2    Network representation establishing trip components: (a) full network and subnetwork layout,
(b) external-to-internal trip layout, and (c) external-to-external trip layout.

For bypassing trips, the travel times between external centroids
for paths that do not enter the subnetwork are extracted. To obtain
the representative travel times needed from VISTA model outputs
for all external travel time components, a number of JAVA scripts
were produced. These scripts read complete network and subnet-
work details as well as model results to extract travel times between
external and boundary centroids (external-to-boundary component),

boundary and external centroids (boundary-to-external component),
and external centroids (nonentering trips). SQL queries are used to
obtain internal travel times from the subnetwork models by using
the VISTA graphical user interface.

For the applied methodology using the downtown Austin network,
eight regions were used to group the centroids, as shown in Figure 2.
Again, rather than use each external centroid in the logit formula, the

158

Transportation Research Record 2466

calculations are simplified by grouping them into a representative
“megacentroid” (also demonstrated in Figure 2). This process can
be completed in ArcGIS by using developed models that combine
multiple data management tools available in the program. These
models are used to divide the network into regions, group the exter-
nal centroids into each region, and group the boundary centroids
accordingly. Several strategies for grouping the boundary centroids
were evaluated.

The first tested strategy involved simply grouping the boundary
centroids into the same geographic regions as the external centroids.
This method, labeled “grouping by region” in Figure 3, groups the
centroids on the basis of somewhat arbitrarily selected boundaries.
It was anticipated that the process would oversimplify and perhaps
bias the travel time estimates, so an attempt was made to cluster
the boundary centroids according to their spatial relationships with
originating demand locations.

The second strategy involved grouping these centroids by the region
contributing the maximum proportion of their demand. In this man-
ner, those centroids receiving the majority of their demand from the
same region are grouped together. Although this strategy is likely to
encompass many boundary centroids located within that same region,
it provides flexibility such that the grouping is not confined to these
limits. This strategy is demonstrated in Figure 3 in the window labeled
“grouping by maximum demand.” Another demand-based grouping
strategy was developed to use the proportion of demand originating
from each of the eight regions that pass through the individual bound-
ary centroids. An example of a grouping that uses this strategy can be
found in Figure 3 labeled “grouping by demand proportion.”

ArcGIS was used to automate processes for grouping centroids
with similar demand characteristics. Since the selection of these

regions acts as a limiting factor, it was decided that no additional
constraint was needed for the demand-based assessment with the
maximum demand region. For the proportional demand clusters,
a spatial constraint was implemented to ensure that the groups
were continuous and did not exceed the number of regions (for
consistency  with  the  region  selection).  This  constraint  involved
restricting the grouping analysis to consider only the two nearest-
neighboring centroids as possible candidates to add to a group. The
characteristic differences between these grouping methods, along
with the associated regional boundaries, are shown in Figure 3.

A procedure was also established to regroup the external cen-
troids  as  a  variation  of  the  proposed  demand-based  strategies  to
remove the constraint imposed by the selected regional boundaries.
This procedure is accomplished by extracting the full list of exter-
nal centroids providing demand to any boundary centroid within a
cluster. These centroids are then combined to form the represen-
tative megacentroid associated with a particular boundary centroid
group. Though some external centroids are inevitably assigned to
multiple boundary groupings, this process was considered a potential
enhancement and it was evaluated accordingly.

Once the external centroids are grouped into representative mega-
centroids, each one can act as the external origin or destination.
For external-to-external trips, the logit model is used to estimate the
proportion of users who choose to bypass the subnetwork because of
increases to internal travel times, thus reducing the boundary demand.
These increases, or decreases in some cases, can also be used to deter-
mine if a specific entry point (boundary centroid) becomes more or
less appealing and can then be used to adjust boundary demand for
external-to-internal trips. To provide these assessments, the demand
and travel time information must be extracted from VISTA outputs.

FIGURE 3    Grouping methods for subnetwork boundary origins.

Gemar, Bringardner, Boyles, and Machemehl

159

To analyze representative O-D pairs for each time interval, the
logit method for demand correction requires one run of the full net-
work and two runs of the subnetwork in VISTA. The full network
run is for the base scenario and is used to establish external travel
times as well as demand proportions extracted for the subnetwork
boundary centroids. Once this run has been completed, a subnetwork
model is also run under base conditions to produce internal travel
times for the given proportional splits along the subnetwork bound-
ary. The second subnetwork run incorporates the proposed modi-
fications to the network and provides new internal travel times for
the impact scenario. These new travel times are then used to adjust
demand along the subnetwork boundary by using the logit formulas.
The process of matching travel time information for external and
boundary centroids as well as implementing the logit formulas for both
external-to-external and external-to-internal trips has been automated
with MATLAB. Two software codes were developed for reassigning
demand based on the formulated logit models. For the external-to-
external trips, a binary logit model was implemented, as shown in
Equation 5. Rather than a single centroid, the model is applied to a
representative cluster; therefore changes to the demand are assessed
for all boundary centroids in a group consistent with the proportion of
demand that each contributes to the group. For example, if the logit
formula resulted in a change in demand of five vehicles across a group
of centroids, and an individual centroid contributes 20% of the group’s
demand for a particular departure time interval, the demand would be
adjusted by one vehicle for that individual centroid.

A  different  process  for  assessing  external-to-internal-trips  was
implemented  to  evaluate  individual  boundary  centroids  within  a
cluster with respect to one another. The travel times for trips origi-
nating at the associated megacentroid were assessed as a function of
the external and internal travel times, as demonstrated in Equation 4.
Therefore, changes to the internal travel times for each boundary cen-
troid i are evaluated against all centroids J in the group. Rather than
implement a full multinomial logit model to compare all centroids in
the group simultaneously, the code was designed to complete pair-
wise comparisons among the centroids by using a binary logit model.
The pair that produces the largest sensitivity parameter (sensitivity to
a change in internal travel time) is chosen for the demand adjustment.
In the end, a binary logit model was applied to mitigate complica-
tions arising from using a multinomial model. It was found that use
of a weighted average travel time across a group of external centroids
resulted in multiple and sometimes nonexistent estimates of the sensi-
tivity parameter across a group; therefore, the process was simplified.
The strategy for adjusting subnetwork demand involved deriving
appropriate logit models, establishing a grouping analysis in ArcGIS,
completing DTA model runs using VISTA, and implementing the
mathematical formulas and subsequent computations in MATLAB.
A summary list of the steps required is as follows:

1.  Run full network DTA model in VISTA under base conditions,
2.  Run selected subnetwork DTA model in VISTA under base

and impact conditions,

3.  Extract internal travel times from both subnetwork models by

using VISTA SQL queries,

4.  Extract external travel times from full network model by using

developed JAVA scripts,

5.  Group centroids in ArcGIS with developed grouping tool for

selected method,

6.  Import travel time and demand information into MATLAB, and
7.  Run developed MATLAB code implementing logit formulas

to adjust boundary demand.

In view of the goal to reduce the time required to complete a sub-
network analysis relative to running a full network model for an
impact scenario, the process of interfacing between the different
software programs was streamlined and much of the procedure was
automated to efficiently implement the demand adjustment strategy.
Each step, excluding the full model run, requires mere minutes to
complete. With all of the components for adjusting demand in place,
the procedure was evaluated by using a sample impact scenario.

caSe Study reSuLtS

The methodology described earlier is demonstrated with a sample
impact scenario. The corridor selected for modification was Guada-
lupe Street, located in downtown Austin. The chosen impact scenario
involved closing three roadway segments between 6th Street and 9th
Street. Guadalupe Street is a one-way, four-lane arterial accom-
modating southbound traffic at this location. This site was selected
because of the corridor’s primary role in facilitating the outbound
flow of afternoon peak-period traffic. The case study involved testing
a relatively small subnetwork, consistent with a connected order of
five, such that perceptible changes along the boundary would occur.
A connected order of five implies selecting network elements within
five connected links of the modified element or elements.

With the logit model formulas and software processes in place,
demand adjustments along the boundary of the subnetwork could
be assessed. The analysis included evaluation of the impact scenario
with several variations of the grouping strategy to determine which
provided the most accurate demand adjustments. Adjustments were
only made with respect to external-to-internal and external-to-external
trips. Trips originating inside the subnetwork and subsequent mod-
ifications to the demand were not assessed because these trips can
be accounted for directly by the subnetwork model. The demand
adjustments resulting from the proposed process were evaluated with
respect to the demand extracted from a full network model for the
impact scenario. Therefore, the full network impact scenario model
is used as the baseline for this analysis.

It was speculated that a network modification as severe as the
one implemented would result in a decrease in overall subnetwork
demand (at the size used in this study) as a result of route diversions;
however, a preliminary investigation revealed that the total demand
for the subnetwork increased. Further examination revealed that the
subnetwork demand was larger for the impact scenario because of
an increase in the number of vehicles reentering along the boundary
likely because of traffic moving away from the modified links and
closer to the boundary; this activity resulted in more flow fluctuation
in its vicinity. Since the boundary demand is extracted from the full
network traffic flow, each time a vehicle reenters, it is recorded as
an individual trip. Therefore, the demand table originally assessed
represented the total number of trips traversing the subnetwork, not
the distinct number of vehicles. To better assess the true demand
for the subnetwork and compare scenarios, the code was modified
to extract vehicles only once, recording their first entry point and
their final destination.

Assessing the difference in demand revealed that 677 fewer vehi-
cles were using the subnetwork in the impact scenario, a decrease
of approximately 3%. The modified demand tables revealed that the
adjustment strategy also resulted in a decrease in demand regard-
less of the method applied. The results for the different variations in
applied strategy are provided in Table 1.

160

Transportation Research Record 2466

TABLE 1    Demand Assessment for Guadalupe Street Impact Scenario, Austin

Boundary Centroid
Grouping Strategy

External Centroid
Grouping Strategy

Total
Demand

Total Demand
Error (%)

Complete Subnetwork
Demand Table

Boundary
Origins Only

Root Mean Square Error

na
na

na
na

22,536
23,213

Demand proportion

Boundary centroids

22,757

Maximum demand

Boundary centroids

22,713

Maximum demand

Region

Region

Region

23,034

22,994

na
3.0

1.0

0.8

2.2

2.0

na
12.61

12.07
12.61
12.06
12.05
12.61
12.04
12.43
12.64
12.46

12.18
12.45
12.10

na
13.05

12.06
13.05
12.04
12.02
13.05
12.01
12.73
13.10
12.78

12.27
12.77
12.12

Scenario

Impact
Base
External to external onlya
External to internal onlya
Botha
External to external onlya
External to internal onlya
Botha
External to external onlya
External to internal onlya
Botha
External to external onlya
External to internal onlya
Botha

Note: na = not applicable.
a Adjusted.

Table 1 provides an assessment of the total demand for each sce-
nario, the error relative to the demand extracted from the impact
scenario (full network), and the root mean square error for the com-
plete subnetwork demand and the boundary origin demand only. The
root mean square error was calculated to collectively compare each
time-dependent origin–destination combination in the demand table.
Investigating  only  the  boundary  origins  provides  a  more  explicit
evaluation of the candidate time-dependent origin–destination com-
binations. The results indicate that grouping the boundary centroids
by the region contributing the maximum portion of their demand and
external centroids by the associated boundary centroids provides the
most accurate adjustment (as highlighted in Table 1). In combination
with the external-to-external modification, the external-to-internal
demand adjustment appeared to have a more modest effect.

When  combined,  all  of  the  methods  resulted  in  an  improved
assessment  of  the  overall  demand  for  the  subnetwork. Although
none of the proposed strategies exhibited substantial improvement
in terms of the overall accuracy relative to the impact scenario, the
results are promising. Also, for a subnetwork consistent with a con-
nected order of five, the computational time was reduced by more
than 60% and the computational space requirement was reduced by
approximately 85% compared with the full network model.

concLuSionS and recoMMendationS
For Future reSearch

DTA models can be used to assess impacts of construction projects
on transportation networks. For a large network and multiple TCP
scenarios, this procedure may require substantial computational time
and memory. Results can be obtained more quickly by analyzing a
subnetwork because it does not require modeling the entire network
for each scenario. To properly implement a subnetwork analysis,
both the selection size and impacts to the external portion of the net-
work must be considered. The purpose of this research was to evalu-
ate a strategy to account for the impacts of a network modification
that extend beyond a subnetwork boundary. These impacts were
assessed by examining the demand extracted at the boundary of the

subnetwork and establishing a method for estimating changes to
boundary demand resulting from a modification.

The selected strategy uses a combination of logit formulas designed
to assess the proportion of vehicles passing into the subnetwork based
on changes to internal travel times between base and impact scenar-
ios. Equations were developed to modify the subnetwork bound-
ary demand for external-to-external and external-to-internal trips
based on travel times representative of the choice utility and a cali-
brated sensitivity parameter. The proposed process involves group-
ing boundary and external centroids to facilitate implementation. The
strategy also uses multiple software programs to produce DTA model
results, geographically divide the network and group centroids, and
apply the logit formulas. Extensive software coding and data man-
agement models were utilized to automate applicable processes and
streamline interfacing between programs.

A sample impact scenario was selected to test the procedure and
assess the accuracy of subnetwork boundary demand adjustments
relative  to  extraction  from  a  full  network  model.  The  results  of
the case study revealed that applying the logit formulas to adjust
demand at the boundary by using several variations of the chosen
method improved the accuracy of the demand estimate when com-
pared with a fixed trip table. It was found that dividing the network
into regions, grouping the boundary centroids by the regions pro-
ducing their demand, and assigning the external centroids according
to those groupings performed best.

Although the improvements could be characterized as modest, the
results were encouraging. Substantial computational time and space
were  saved  through  implementation  of  the  subnetwork  analysis;
these results demonstrated that an appropriate strategy for imple-
mentation could provide important benefits relative to assessing net-
work modification scenarios. Additional application of the chosen
strategy to evaluate more scenarios, including different networks,
appears warranted. This review could include testing the process for
calibrating the sensitivity parameter for robustness and comparing
the results with other methods. Modifications to the demand adjust-
ment strategy to implement a more disaggregate analysis of travel
times may also prove beneficial.

Gemar, Bringardner, Boyles, and Machemehl

161

acknowLedgMentS

The authors acknowledge the efforts of the Network Modeling Cen-
ter team at the Center for Transportation Research for providing
invaluable input, guidance, and support for this project. They thank
Natalia Ruiz Juri, Jennifer Duthie, Michael Levin, Dennis Bell, and
Anisah Cross for their contributions. This material is based in part
on work supported by the National Science Foundation.

reFerenceS

  1.  Chiu, Y., J. Bottom, M. Mahut, A. Paz, R. Balakrishna, S. T. Waller, and
J. Hicks. Transportation Research E-Circular E-C153: Dynamic Traffic
Assignment: A Primer. Transportation Research Board of the National
Academies, Washington, D.C., 2011.

  2.  Pesti, G., C. Chu, K. Balke, X. Zeng, J. Shelton, and N. Chaudhary.
Regional Impact of Roadway Construction on Traffic and Border Crossing
Operations in the El Paso Region. Texas Transportation Institute, Texas
University Systems, College Station, 2010.

  3.  Chen, B. Y., W. Lam, A. Sumalee, Q. Li, and Z. Li. Vulnerability Analy-
sis for Large-Scale and Congested Road Networks with Demand Uncer-
tainty. Transportation Research Part A, Vol. 46, 2011, pp. 501–516.
  4.  Ziliaskopoulos, A.,  and  S. T.  Waller. An  Internet  Based  Geographic
Information System That Integrates Data, Models and Users for Trans-
portation Applications. Transportation Research Part C, Vol. 8, 2000,
pp. 427–444.

  5.  Chang, G., and X. Tao. An Integrated Model for Estimating Time-Varying
Network  Origin-Destination  Distributions.  Transportation  Research
Part A, Vol. 33, 1999, pp. 381–399.

  6.  Mahut, M., M. Florian, N. Tremblay, M. Campbell, D. Patman, and
Z. K.  McDaniel.  Calibration  and Application  of  a  Simulation-Based
Dynamic Traffic Assignment Model. In Transportation Research Record:
Journal of the Transportation Research Board, No. 1876, Transportation
Research Board of the National Academies, Washington, D.C., 2004,
pp. 101–111.

  7.  Jenelius, E., T. Petersen, and L. Mattsson. Importance and Exposure in
Road Network Vulnerability Analysis. Transportation Research Part A,
Vol. 40, 2006, pp. 537–560.

  8.  Taylor,  M.,  S.  Sekhar,  and  G.  D’Este.  Application  of  Accessibility
Based Methods for Vulnerability Analysis of Strategic Road Networks.
Networks and Spatial Economics, Vol. 6, 2006, pp. 267–291.

  9.  Knoop, V. L., M. Snelder, and H. J. van Zuylen. Comparison of Link-
Level Robustness Indicators. Presented at 3rd International Sympo-
sium on Transportation Network Reliability, The Hague, Netherlands,
2007.

10.  Chen, A., C. Yang, S. Kongsomsaksakul, and M. Lee. Network-Based
Accessibility Measures for Vulnerability Analysis of Degradable Trans-
portation Networks. Networks and Spatial Economics, Vol. 7, 2007,
pp. 241–256.

11.  Boyles, S. Bush-Based Sensitivity Analysis for Approximating Sub-
network Diversion. Transportation Research Part B, Vol. 46, 2012,
pp. 139–155.

12.  Boyles,  S.  Improved  Bush-Based  Sensitivity  Analysis  in  Network
Equilibrium. Presented at 92nd Annual Meeting of the Transportation
Research Board, Washington, D.C., 2013.

13.  Sheffi, Y. Urban Transportation Networks: Equilibrium Analysis with
Mathematical Programming Methods. Prentice-Hall, Inc., Englewood
Cliffs, N.J., 1985.

14.  Koppelman,  F. S.,  and  C.  Bhat.  A  Self  Instructing  Course  in  Mode
Choice Modeling: Multinomial and Nested Logit Models. FTA, U.S.
Department of Transportation, 2006.

15.  Zhou, X., S. Erdogan, and H. S. Mahmassani. Dynamic Origin– Destination
Trip Demand Estimation for Subarea Analysis. In Transportation Research
Record: Journal of the Transportation Research Board, No. 1964, Trans-
portation Research Board of the National Academies, Washington, D.C.,
2006, pp. 176–184.

16.  Duthie, J. C., N. Nezamuddin, N. R. Juri, T. Rambha, C. Melson, C. M.
Pool,  S.  Boyles,  S. T.  Waller,  and  R.  Kumar.  Investigating  Regional
Dynamic Traffic Assignment Modeling for Improved Bottleneck Analy-
sis: Final Report. Publication FHWA/TX-13/0-6657-1. FHWA, U.S.
Department of Transportation, 2013.

The Transportation Network Modeling Committee peer-reviewed this paper.

