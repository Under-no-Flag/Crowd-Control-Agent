Structural and practical identifiability analysis of partially
observed dynamical models by exploiting the profile
likelihood
AndreasRaue,C.Kreutz,T.Maiwald,J.Bachmann,M.Schilling,U.
Klingmüller,J.Timmer
AngabenzurVeröffentlichung/Publicationdetails:
Raue,Andreas,C.Kreutz,T.Maiwald,J.Bachmann,M.Schilling,U.Klingmüller,andJ.Timmer.
2009.“Structuralandpracticalidentifiabilityanalysisofpartiallyobserveddynamicalmodelsby
exploitingtheprofilelikelihood.”Bioinformatics25(15):1923–29.
https://doi.org/10.1093/bioinformatics/btp358.
Nutzungsbedingungen/Termsofuse: licgercopyright
DiesesDokumentwirdunterfolgendenBedingungenzurVerfügunggestellt:/Thisdocumentismadeavailableundertheseconditions:
DeutschesUrheberrecht
WeitereInformationenfindenSieunter:/Formoreinformationsee:
https://www.uni-augsburg.de/de/organisation/bibliothek/publizieren-zitieren-archivieren/publiz/

| Structural    |     | and      | practical |         |           | identifiability |        | analysis |     |     |     |     |     |     |     |
| ------------- | --- | -------- | --------- | ------- | --------- | --------------- | ------ | -------- | --- | --- | --- | --- | --- | --- | --- |
| of partially  |     | observed |           |         | dynamical |                 | models |          |     |     |     |     |     |     |     |
| by exploiting |     |          | the       | profile |           | likelihood      |        |          |     |     |     |     |     |     |     |
Raue1,∗
A. , C. Kreutz1, T. Maiwald2, J. Bachmann3, M. Schilling3, U. Klingmüller3
Timmer1,4
and J.
| 1Physics |     |     |     |     |     |     |     |     | 2Department |     |     |     |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- |
Institute, University of Freiburg, 79104 Freiburg, Germany, of Systems Biology, Harvard
Medical School, 02115 Boston, MA, USA, 3Division of Systems Biology of Signal Transduction, DKFZ-ZMBH
Alliance, German Cancer Research Center, 69120 Heidelberg and 4Freiburg Institute for Advanced Studies,
| University | of Freiburg, |     | 79104 | Freiburg, | Germany |     |     |     |     |     |     |     |     |     |     |
| ---------- | ------------ | --- | ----- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ABSTRACT Furthermore, it is usually desired to use an established model
|             |              |     |             |     |               |          |     | for prediction | of: | model | parameters | such | as  | rate constants | or  |
| ----------- | ------------ | --- | ----------- | --- | ------------- | -------- | --- | -------------- | --- | ----- | ---------- | ---- | --- | -------------- | --- |
| Motivation: | Mathematical |     | description |     | of biological | reaction |     |                |     |       |            |      |     |                |     |
networks by differential equations leads to large models whose initial concentrations; model trajectories such as time-courses of
parametersarecalibratedinordertooptimallyexplainexperimental experimentallyunobservedspeciesconcentrations;modelbehaviour
data.Oftenonlypartsofthemodelcanbeobserveddirectly.Given under changed environmental conditions such as altered network
amodelthatsufficientlydescribesthemeasureddata,itisimportant structure or different external stimulation. Since the considered
modelsareparametric,thesepredictionsdependintrinsicallyonthe
toinferhowwellmodelparametersaredeterminedbytheamount
and quality of experimental data. This knowledge is essential for previouslycalibratedmodelparameters.
further investigation of model predictions. For this reason a major Due to technical limitations, e.g. availability of specific anti-
topicinmodelingisidentifiabilityanalysis. bodies, biological reaction networks are often only partially
Results: Wesuggestanapproachthatexploitstheprofilelikelihood. observable. This means that not all species incorporated in a
|     |     |     |     |     |     |     |     | model can | be measured |     | directly. | Given | a certain | amount | and |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----------- | --- | --------- | ----- | --------- | ------ | --- |
Itenablestodetectstructuralnon-identifiabilities,whichmanifestin
functionally related model parameters. Furthermore, practical non- qualityofexperimentaldatameasuredunderspecificexperimental
identifiabilitiesaredetected,thatmightariseduetolimitedamount conditions,itisnotassuredthatmodelparameterscanbeestimated
and quality of experimental data. Last but not least confidence unambiguously. Frequently, experimental data are insufficient
intervals can be derived. The results are easy to interpret and can considering the size of the model which results in parameters
thatarenon-identifiable(Swameyeetal.,2003).Evenidentifiable
beusedforexperimentalplanningandformodelreduction.
|               |                                               |     |     |     |     |     |     | parameters | can | only be | determined | within | confidence |     | intervals, |
| ------------- | --------------------------------------------- | --- | --- | --- | --- | --- | --- | ---------- | --- | ------- | ---------- | ------ | ---------- | --- | ---------- |
| Availability: | AnimplementationisfreelyavailableforMATLABand |     |     |     |     |     |     |            |     |         |            |        |            |     |            |
thePottersWheelmodelingtoolboxat which contain the true value of the parameter with a desired
http://web.me.com/andreas.raue/profile/software.html. probability (Lehmann and Leo, 1983). If model parameters are
Contact: andreas.raue@me.com notwelldeterminedalsomodelpredictionsarenot.Consequently,
|               |     |              |               |     |      |               |     | the biological | question        |     | that should | be    | answered | by the      | model, |
| ------------- | --- | ------------ | ------------- | --- | ---- | ------------- | --- | -------------- | --------------- | --- | ----------- | ----- | -------- | ----------- | ------ |
| Supplementary |     | information: | Supplementary |     | data | are available | at  |                |                 |     |             |       |          |             |        |
|               |     |              |               |     |      |               |     | might not      | be addressable. |     | Our aim     | is to | develop  | an approach | that   |
Bioinformaticsonline.
enablesevaluatingwhichparametersareidentifiable,thusinfering
whichmodelpredictionsarefeasible.Providedthatparametersare
1 INTRODUCTION
identifiable,thequestionthatfollowsishowlargetheirconfidence
Inferring cell biological questions by mathematical modeling of intervalsare,whichindicateshowreliableamodelpredictionis.
|     |     |     |     |     |     |     |     | After | introducing | parameter |     | estimation | and | discussing | how |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | ----------- | --------- | --- | ---------- | --- | ---------- | --- |
reactionnetworksbecameapopularandpowerfulapproach(Kitano,
2005). Tools to build models for complex reaction networks and confidenceintervalscanbederived,differenttypesofidentifiability
calibrate model parameters to experimental data are available are formulated. A brief overview of existing approaches for
(Maiwald and Timmer, 2008; Schmidt and Jirstrand, 2006). identifiability analysis including their assets and drawbacks is
Statisticaltestswereestablishedtoevaluate,whetheramodelcan given. Subsequently, a novel approach for identifiability analysis
|                      |     |      |               |     |         |            |     | by exploiting | the | profile | likelihood |     | will be | introduced. | This |
| -------------------- | --- | ---- | ------------- | --- | ------- | ---------- | --- | ------------- | --- | ------- | ---------- | --- | ------- | ----------- | ---- |
| explain experimental |     | data | sufficiently, | as  | well as | to compare | the |               |     |         |            |     |         |             |      |
performance of different models or model extensions, e.g. Ghosh approach is able to detect both structural and practically non-
andSamanta(2001). identifiable parameters and simultaneously calculates confidence
intervals.Sincelargemodelsareunderconsideration,theapproach
∗Towhomcorrespondenceshouldbeaddressed. needs to be computationally feasible and its output should be
1923

interpretable even if depending on a high-dimensional parameter 2.2 Confidenceintervals
p sp la a n ce n . in F g u t r o th s e u r g m g o es re t , ad th d e itio ap n p al ro m a e c a h su c r a e n m b en e ts u t s h e a d te fo ffi r c e ie x n p t e ly rim re e d n u t c a e l A con c fi o d n e fi n d c e e nc le e ve in l t α erv si a g l n [ i σ fi i e − s , t σ h i a + t ] th o e f tr a ue pa v r a a l m ue et θ e ∗ r i e s st l i o m ca a t t e e d θˆ w i i t t o hin a
i
parameteruncertaintiesandformodelreductiontotailorthemodel this interval with probability α. In the following, asymptotic and
complexity to the information content given by the experimental finitesampleconfidenceintervalswillbeintroduced.
data. Usage and benefit of the approach will be illustrated by
applying it to a model of the JAK-STAT signaling pathway, that 2.2.1 Asymptotic confidence intervals Confidence intervals can
iscalibratedtoexperimentaldata.
be derived from the curvature of the likelihood, e.g. the Hessian
matrix H=∇T∇χ2| θˆ. Using the covariance matrix C=2·H −1
i
of the parameter estimates, asymptotic confidence intervals are
2 PROBLEM STATEMENT
givenby (cid:6)
r G e i a v c e ti n on a n m et o w d o el rk M by d a es s c y r s ib te in m g o n f s o p r e d c in ie a s ry co d n if c f e e n re tr n a t t i i a o l ns eq x u i at i i n on a s σ i ±=θˆ i ± χ2(α,df)·Cii (7)
(ODE) where χ2(α,df) is the α quantile of the χ2-distribution with df
degrees of freedom, as explained in Press et al. (1990). The
x(cid:2)˙ (t)=f(x(cid:2)(t),u(cid:2)(t),p(cid:2)) (1)
choice of df yields two different types of confidence intervals:
y(cid:2)(t)=g(x(cid:2)(t),(cid:2)s)+(cid:1)(cid:2)(t) (2) df=1 gives pointwise confidence intervals that hold individually
for each parameter, df=#θ being the number of parameters
with internal model states x(cid:2)(t), an externally given stimulus u(cid:2)(t), gives simultaneous confidence intervals that hold jointly for all
dynamicparametersp(cid:2),anm-dimensionalmappinggoftheinternal parameters.
model states to the observables y(cid:2)(t) involving scaling and offset Asymptoticconfidenceintervalsareagoodapproximationofthe
parameters(cid:2)s.Themeasurementnoise(cid:1)(cid:2)(t)isassumedtobenormally actualuncertaintyofθˆ i,iftheamountofexperimentaldataislarge
distributed. For partially observed models, the dimension m of compared to #θ and/or the measurement noise is small. They are
observations is smaller than the dimensions n of internal model exact if the observables y(cid:2) depend linearly on θ. However, even
states.Togetherwiththeinitialconcentrationsx(cid:2)(0)forEquation(1), for the simplest reaction network the observables y(cid:2) depend non-
wedefine linearly on θ and the amount and quality of experimental data is
θ={(cid:2)p,x(cid:2)(0),(cid:2)s} (3) ofteninsufficient.Therefore,asymptoticconfidenceintervalsmight
notbeappropriate(Joshietal.,2006).
assetofparametersnecessarytofullyspecifyM.Forparameters
in biological reaction networks, e.g. rate constants or initial 2.2.2 Finite sample confidence intervals Confidence intervals
concentrations usually θ∈R +\{0}. To avoid the natural lower can also be derived using a threshold in the likelihood. These
bound of zero, logarithmic parameter values will be used in the so called likelihood-based confidence intervals are defined by a
following. confidenceregion
{θ|χ2(θ)−χ2(θˆ )<(cid:6)α} with (cid:6)α=χ2(α,df) (8)
2.1 Parameterestimation
whosebordersrepresentconfidenceintervals(MeekerandEscobar,
Theagreementofexperimentaldatawiththeobservablespredicted 1995). The threshold (cid:6)α is the α quantile of the χ2-distribution
bythemodelismeasuredbyanobjectivefunction,commonlythe and represents with df=1 and df=#θ pointwise, respectively,
weightedsumofsquaredresiduals simultaneous confidence intervals to a confidence level α [see
(cid:2) (cid:3) Equation(7)].Likelihood-basedconfidenceintervalsareconsidered
χ2(θ)=
(cid:1)m (cid:1)d y
k
D
l
−yk(θ,tl) 2
(4) superiortoasymptoticconfidenceintervalsforfinitesamples(Neale
σD andMiller,1997).
k=1l=1 kl
whereyD denotesddata-pointsforeachobservablek,measuredat 2.3 Identifiability
kl
time-points tl. σ
k
D
l
are the corresponding measurement errors and Aparameterθ iisidentifiable,iftheconfidenceinterval[σ
i
−,σ
i
+]of
yk(θ,tl)thek-thobservableaspredictedbyparametersθ fortime- itsestimateθˆ
i isfinite.Twophenomenaaccountingforparameters
pointtl.Theparameterscanbeestimatednumericallyby
to be non-identifiable will be discussed here. Structural non-
(cid:4) (cid:5)
identifiability is related to the model structure independent of
θˆ=argmin χ2(θ) . (5)
experimentaldatawhichisextensivelydiscussed,e.g.Cobelliand
DiStefano III (1980). In contrast, practical non-identifiability also
For normally distributed observational noise (cid:1)(cid:2)∼N(0,σ2), this takes into account the amount and quality of measured data, that
correspondstothemaximumlikelihoodestimate(MLE)ofθ and was used for parameter calibration. Practical non-identifiability is
lessclearlydefinedinliterature,thereforeanindependentdefinition
χ2(θ)=const−2·log(L(θ)) (6)
willbegiven.
where L(θ) is the likelihood. In the following, χ2 will be used as
2.3.1 Structural non-identifiability A structural non-
placeholder for the likelihood. Furthermore, an appropriate model
M that sufficiently describes the available experimental data is identifiability arises from a redundant parameterization in the
formal solution of y(cid:2)(t), due to an insufficient mapping g of
assumed.
1924

θ
1
θ
2
10
0
0 10
θ
1
θ
2
10
0
0 10
θ
1
θ
2
A B C 10
0
0 10
Fig.1. Contourplotsofχ2(θ)foratwo-dimensionalparameterspace,showninnon-logarithmicscaleforillustrativereasons.Shadesfromblacktowhite
correspondtolowandhighvaluesofχ2,respectively.Thickwhitelinesdisplaylikelihood-basedconfidenceregionsandwhitestarstheoptimalparameter
estimatesθˆ .Leftpanel:astructuralnon-identifiabilityalongthefunctionalrelationh(θ)=θ
1
·θ
2
−10=0(dashedline).Thelikelihood-basedconfidenceregion
isinfinitelyextended.Middlepanel:apracticalnon-identifiability.Thelikelihood-basedconfidenceregionisinfinitelyextendedforθ
1
→+∞andθ
2
→+∞,
lowerconfidenceboundscanbederived.Rightpanel:bothparametersareidentifiable.
internalmodelstatesx(cid:2)toobservablesy(cid:2)inEquation(2).Thesetof extended in increasing and/or decreasing direction of θ i, although
ambiguous parameters θ ⊂θ may be varied without changing thelikelihoodhasauniqueminimumforthisparameter.
sub
the observables y(cid:2)(t), hence keeping χ2(θ) on a constant value
(cid:2)
. Thismeansthattheincreaseinχ2staysbelowthethreshold(cid:6)αfor
Theredundantparameterizationmanifestsasfunctionalrelationsh
betweentheparametersθ ,representingamanifoldwithconstant
adesiredconfidencelevelαindirectionofθ i.Similartoastructural
sub non-identifiability,theflatteningoutofthelikelihoodcancontinue
χ2inparameterspace
alongafunctionalrelation.Theconfidenceintervalofapractically
χ2(θ)=χ2(θˆ ) ⇔ h (cid:2) (θ )=0. (9) non-identifiableparameterisnotnecessarilyextendedinfinitelyto
sub
Consequently, the parameter estimates
θˆ
sub and, respectively,
b
co
o
n
th
fid
s
e
id
n
e
c
s
e
.
in
T
t
h
er
e
v
re
al
c
[σ
an
−,
b
σ
e
+
a
]w
fin
h
i
e
t
r
e
e
u
ei
p
t
p
h
e
e
r
rσ
o
−
r
=
low
−
e
∞
r b
o
o
r
u
σ
n
+
d
=
o
+
f
∞
the
.
the internal model states x(cid:2)(t) affected by these parameters are i i i i
In a two-dimensional parameter space, a practical non-
not uniquely identified. Confidence intervals of a structurally
identifiabilitycanbevisualizedasarelativelyflatvalley,whichis
non-identifiable parameter θ i ∈θ sub are infinite [−∞,+∞] in infinitelyextended.Theheightdistanceofthevalleybottomtothe
logarithmic parameter space considered here. Hence, its value lowestpointθˆ neverexcesses(cid:6)α,asillustratedinFigure1,middle
cannot be estimated at all. A direct detection of a redundant
panel.
parameterizationintheanalyticformofy(cid:2)(t)ishampered,because
Along a practical non-identifiability, the observable y(cid:2) change
Equation(1)canonlybesolvedanalyticallyinspecialcases.
only negligibly remaining compliant with the given measurement
χ2(θ) in a two-dimensional parameter space can be visualized
accuracy.Nevertheless,modelbehaviorintermsofinternalstatesx(cid:2)
as a landscape.Astructural non-identifiability results in a perfect
mightvarystrongly.Improvingthedetectionoftypicaldynamical
flat valley, infinitely extended along the corresponding functional
behavior by increasing the amount and quality of measured data
relation,asillustratedinFigure1,leftpanel.
and/or the choice of measurement time-points tij will ultimately
Since a structural non-identifiability is independent of the
resolve a practical non-identifiability, yielding finite likelihood-
accuracy of available experimental data, it cannot be resolved
based confidence intervals (Fig. 1, right panel). Inferring how to
by a refinement of existing measurements, e.g. by reducing the
decrease confidence intervals most efficiently is the subject of
measurement noise (cid:1)(cid:2)(t). The only remedy is a qualitatively new
experimentalplanning,whichwillbediscussedlateron.
measurement which alters the mapping g, e.g. by increasing the
numberofobservedspecies.Aparameterisstructuralidentifiable,
ifauniqueminimumofχ2(θ)withrespecttoθ i exists. 3 EXISTING METHODS
Various methods exist to detect structural non-identifiability by a
2.3.2 Practicalnon-identifiability Aparameterthatisstructurally
priorianalyzingthesystemequations(1)and(2),suchasthePower
identifiable may still be practically non-identifiable. This arises
Series Expansion (Pohjanpalo, 1978), theVolterra and Generating
frequentlyifamountandqualityofexperimentaldataisinsufficient
Power Series Approach (Lecourtier et al., 1987), the Similarity
and manifests in a confidence interval that is infinite. Please note
TransformApproach(Vajdaetal.,1989b)ordifferentialalgebraic
that the asymptotic confidence interval of a structural identifiable
methods(e.g.LjungandGlad,1994).Unfortunately,thesemethods
parameterestimatemaybelarge,butisalwaysfinitebecauseCii >0
become rapidly infeasible with increasing model size (Margaria
[seeEquation(7)].Therefore,itisnotpossibletoinferpracticalnon-
etal.,2001;Whiteetal.,2001).Practicalnon-identifiabilitycannot
identifiabilityusingasymptoticconfidenceintervals.Weproposea
bedetected,sinceexperimentaldataaredisregarded.
definitionthatisinspiredbylikelihood-basedconfidenceintervals
Another class of methods aims to detect non-identifiability by
[seeEquation(8)]:
flatnessoflikelihood,usingsimulatedorexperimentaldata.Here,
Definition 1. A parameter estimate θˆ i is practically non- measuresofcurvaturearecomputed,commonlyusingaquadratic
identifiable, if the likelihood-based confidence region is infinitely approximationofχ2 attheestimatedoptimumθˆ ,e.g.theHessian
1925

or Fisher information matrix (Jacquez and Greif, 1985; Vajda
et al., 1989a; Yao et al., 2003). These methods are appropriate
(cid:2)
if functional relations h between the parameters emerging from
structuralnon-identifiabilityarelinear.Thisisoftennotthecasefor
reaction networks modeled by ODE, because observables depend
non-linearlyontheparameters.Practicalnon-identifiabilitycannot
bedetected,becauseaquadraticapproximationisnotabletoexplain
increasingbutlimitedbehaviorofχ2(θ)asmentionedearlier.
An approach to detect structural non-identifiability by the
corresponding functional relations was introduced by Hengl et al.
(2007).Itisabletodetectflatnessoflikelihoodforarbitrarymodels,
butitisnotintendedtodetectpracticalnon-identifiability.
Similartoaclearformaldefinition,anapproachforexplicittesting
ofpracticalnon-identifiabilityisnotavailabletoourknowledge.In
thefollowing,weintroduceageneralapproachtoanalyzearbitrary
modelsforstructuralandpracticalnon-identifiability.
Fig. 2. Network structure of the model and observables calibrated to
experimentaldata.AsplineinterpolationofpEpoRmeasurementsservesas
externalstimulusu.Thedoublearrowheaddenotesadelayreactionmodeled
4 APPROACH
byalinearchainapproximation.
The idea of the approach is to explore the parameter space for
each parameter in the direction of the least increase in χ2. For
The impact of new measurements can be evaluated by Monte
a structurally non-identifiable parameter this means to follow
the functional relations h (cid:2) (θ )=0. In case of a practically non- Carlosimulations.Tothisaim,thedescribedanalysisoftheprofile
sub likelihoodisrepeated,takingintoaccountadditionalsimulateddata.
identifiable parameter, the aim is to detect directions where the
Theresultingchangeoftheprofilelikelihoodandcorrespondingly
likelihoodflattensout.
the resolution of non-identifiability and the narrowing of the
Ausefulconceptforthistaskistheprofilelikelihood (PL)χ2
PL likelihood-based confidence intervals allow to justify the effort of
(MurphyandvanderVaart,2000;VenzonandMoolgavkar,1988).
newmeasurementstogainamoreconfidentmodelprediction.
Itcanbecalculatedforeachparameterindividuallyby
ModelreductionTheapproachcanbeusedformodelreductionby
(cid:4) (cid:5)
χ
P
2
L
(θ i)=m
θ j=
in
i
χ2(θ) (10)
t
c
p h
o
a a
n
r t a
s
m
i
a
d
e
e
p t
r
e a
i
r
n
ra
g
v m a
a
e lu
t
t
h
e e r
r
.
e
θ
s
C i
h
o
o
i n s
ld
si p d
(cid:6)
r e a
α
r ct
w
a ic
i
a r
t
e l
h
l d y
d
u
f
c n e
=
o d n
1
- m in
[s
o d
e
d e
e
n e
E
l ti
q
fi M
u
a
a
b ∗
t
l
i
e
o
w
n
fo it
(
r h
8)
d
]
s e
.
im c
A
r p e
s
a
s
li
u
s fi i
m
n e g d
e
meaning re-optimization of χ2(θ) with respect to all parameters kineticsconcerningθ i,e.g.formassactionkineticsbyremovingthe
θ j=i, for each value of parameter θ i. Hence, the profile likelihood correspondingreaction.Inthiscase,thethreshold(cid:6)αcorrespondsto
keeps χ2 as small as possible alongside θ i. Figure 1 illustrates
alikelihoodratiotestofthereducedmodelM∗
againsttheoriginal
that the likelihood is explored in the desired way to detect non-
modelMtoasignificancelevel1−α.Fallingbelowthisthreshold,
identifiabilities.An algorithm to calculate χ2 is described in the
theprofilelikelihoodindicatesthatitisnotpossibletodismissM∗
SupplementaryMaterial.
PL infavorofM,basedontheavailableexperimentaldata.
Structural non-identifiable parameters are characterized by a
flat profile likelihood [Equation (9)]. The profile likelihood of
5 APPLICATION
a practically non-identifiable parameter has a minimum, but is
not excessing a threshold (cid:6)α for increasing and/or decreasing Toillustrateusageandbenefitoftheapproach,itwasappliedtoa
values of θ i (see Definition 1). In contrast, the profile likelihood model of the JAK-STAT signaling pathway inspired by Swameye
of an identifiable parameter exceeds (cid:6)α for both increasing and etal.(2003),whichiscalibratedtotheexperimentaldataavailableat
decreasingvaluesofθ i.Thepointsofpassoverrepresentlikelihood- http://webber.physik.uni-freiburg.de/ ∼ jeti/PNAS_Swameye_Data/
based confidence intervals as defined in Equation (8) (Royston, (dataset 1). The model represents the STAT signaling cascade
2007).Byfollowingthechangeofparametersθ j=i alongχ
P
2
L
(θ i), including nuclear shuttling upon stimulation with Erythropoietin:
the functional relations h (cid:2) (θ
sub
)=0 corresponding to a structural phosphorylation of cytoplasmatic STAT (x 1) triggered by active
non-identifiabilitycanberecovered. Erythropoietin receptor pEpoR (u); homo-dimerization of pSTAT
ExperimentalplanningToimprovecertaintyofaspecificmodel (x 2); import of the pSTAT_pSTAT complex (x 3) into the nucleus;
prediction,itwouldbevaluabletosuggestadditionalmeasurements dissociation and dephosphorylation of npSTAT_npSTAT (x 4)
thatefficientlyresolvenon-identifiabilityandnarrowtheconfidence and export to cytoplasm (Fig. 2). A spline interpolation of
intervalofaparameterθ iaffectingthisissue.Thesetoftrajectories pEpoR measurements serves as external stimulation u for STAT
alongtheprofilelikelihoodofθ irevealsspotswheretheuncertainty phosphorylation.IntermsofODEthemodelreadsas
a o t f t θ h i e h s a e s s t p h o e ts lar a g re es l t ik im el p y ac to to e n ffi t c h i e en m tl o y de re l. d A uc d e di t t h io is na u l n m ce e r a ta su in r t e y m . e T n h t e s x˙ 1 =−p 1 ·x 1 ·u+2·p 4 ·x 4 τ y 1 =s 1 ·(x 2 +2·x 3)
amplitudeofvariabilityofthetrajectoriesatthesespotsallowsto x˙ 2 =+p 1 ·x 1 ·u−p 2 ·x 2 2 y 2 =s 2 ·(x 1 +x 2 +2·x 3)
a a s d s e e q s u s at t e he da n t e a c t e h s a s t ar is y a p b r l e e c t i o sio im n p o r f ov a e n p e a w ram m e e t a e s r u i r d e e m nt e i n fi t ca to tio p n r . ovide x x ˙ ˙ 4 3 = = + + p 2 1 3 · · p x 2 3 · − x 2 2 p − 4 · p x 3 4 τ ·x 3
1926

Fig.3. Blacklinesdisplayprofilelikelihoodversusparameter.Theresultsfortheoriginaldatasetareshownintheupperpanel.Thelowerpanelshowsthe
alterationoftheprofilelikelihood,aftertakingintoaccounttheadditionaldata.Calibratedparametervaluesθˆ aredisplayedbygraystars,thresholdsfor
simultaneousandpointwise1-σconfidenceintervalsbyupper,respectively,lowerdashedlines.Grayparabolasindicatethequadraticapproximationusedfor
asymptoticconfidenceintervals.Theyareveryflatforthestructurallynon-identifiableparameters.Discontinuitiesintheprofilelikelihoodofp3andp4inthe
upperpanelstemfromlocalminimathatgoverntheprofilelikelihoodinremoteregions.Parametervaluesaregiveninordersofmagnitude.
| wherethesuperscriptτ |                | denotesadelayreactionimplementedbya |          |              |       |        |     |     |     |     |     |
| -------------------- | -------------- | ----------------------------------- | -------- | ------------ | ----- | ------ | --- | --- | --- | --- | --- |
| linear chain         | approximation, |                                     | yielding | an effective | delay | τ=10/p |     |     |     |     |     |
4
| with 10 | intermediate | steps | (MacDonald, |     | 1976). | Experimentally |     |     |     |     |     |
| ------- | ------------ | ----- | ----------- | --- | ------ | -------------- | --- | --- | --- | --- | --- |
(y
| observable                | quantities | are | phosphorylated                  |     | STAT in | cytoplasm | 1)  |     |     |     |     |
| ------------------------- | ---------- | --- | ------------------------------- | --- | ------- | --------- | --- | --- | --- | --- | --- |
| andtotalSTATincytoplasm(y |            |     | 2),bothmeasuredinarbitraryunits |     |         |           |     |     |     |     |     |
byquantitativewesternblotting.Twocompartmentsareconsidered
| in the model: | the | cytoplasm | and | the nucleus | with | 1400µm3 | and |     |     |     |     |
| ------------- | --- | --------- | --- | ----------- | ---- | ------- | --- | --- | --- | --- | --- |
450µm3.Speciesconcentrationsaremodeledinnanometer.Besides
| thedynamicparametersp |     |     | top | andscalingparameterss |     |     | ands 2, |     |     |     |     |
| --------------------- | --- | --- | --- | --------------------- | --- | --- | ------- | --- | --- | --- | --- |
|                       |     |     | 1 4 |                       |     | 1   |         |     |     |     |     |
1(0)belongstotheparametersθ
| theinitialconcentrationx |     |     |     |     |     | thatneed |     |     |     |     |     |
| ------------------------ | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- |
tobecalibratedbytheexperimentaldata.Theinitialvaluesofspecies
x 2tox 4areassumedtobeequaltozero.Themodelisimplemented
andcalibratedusingthePottersWheelfittingtoolbox(Maiwaldand
|         |                  |     |              |                |     |           |     | Fig.4. Whileexploitingtheprofilelikelihoodforeachofthestructurally |             |                          |                    |
| ------- | ---------------- | --- | ------------ | -------------- | --- | --------- | --- | ------------------------------------------------------------------ | ----------- | ------------------------ | ------------------ |
| Timmer, | 2008), resulting |     | trajectories | of observables |     | are shown | in  |                                                                    |             |                          |                    |
|         |                  |     |              |                |     |           |     | non-identifiable                                                   | parameters, | the parameters connected | by this structural |
Figure2. non-identifiabilitychangeaccordingly(blacklines).Therebythefunctional
54±18s
Calculating the profile likelihood takes per parameter, relations between p2, x1(0), s1, s2 can be characterized. Parameters that
usinganimplementationoftheapproachembeddedinthePotters- are not involved in the structural non-identifiability are unaffected (gray
| Wheelfittingtoolbox(1GHzCPU,2GBRAM),whichisdescribed |     |     |           |               |       |     |         | horizontallines). |     |     |     |
| ---------------------------------------------------- | --- | --- | --------- | ------------- | ----- | --- | ------- | ----------------- | --- | --- | --- |
| in the Supplementary                                 |     |     | Material. | The resulting | plots | of  | profile |                   |     |     |     |
likelihoodversusparameterrevealfourstructurallynon-identifiable
parameters p 2, x 1(0), s 1, s 2 by their flat profile likelihood, see possible if the corresponding manifold is one-dimensional. This
Figure3,upperpanel. is because one parameter is fixed at a time while computing the
(cid:2)
Structural non-identifiability The functional relations h profilelikelihood.Torecoverfunctionalrelationsthatcorrespondto
| connecting | these | structurally |     | non-identifiable | parameters |     | can |     |     |     |     |
| ---------- | ----- | ------------ | --- | ---------------- | ---------- | --- | --- | --- | --- | --- | --- |
manifoldswithdimensionlargerthanone,afurtheranalysisofthe
berecoveredfromthechangesoftheremainingparameters,while functionallyrelatedsubsetsisnecessary,e.g.theapproachbyHengl
| calculatingtheprofilelikelihoodofthestructurallynon-identifiable |     |     |     |     |     |     |     | etal.(2007). |     |     |     |
| ---------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- |
2
parameters,asshowninFigure4.Using,forexample,χ (x 1(0)), The variability of the internal model states x(cid:2) imposed by
P L
themanifoldcanbecharacterizedas this structural non-identifiability can be analyzed by plotting the
1(θ )=p ·x 1(0)−const=0 trajectories for parameter values along the profile likelihoods of
|     |     | h sub | 2      |              |     |     |     |                |                  |                  |                  |
| --- | --- | ----- | ------ | ------------ | --- | --- | --- | -------------- | ---------------- | ---------------- | ---------------- |
|     |     |       |        |              |     |     |     | the structural | non-identifiable | parameters (Fig. | 5). All internal |
|     |     | 2(θ   | )=s ·x | 1(0)−const=0 |     |     |     |                |                  |                  |                  |
h sub 1 (11) model states can only be identified up to a common factor. This
impliesthatthestructuralnon-identifiabilityisderivedfromthefact
|     |     | h 3(θ | )=s ·x | 1(0)−const=0 |     |     |     |     |     |     |     |
| --- | --- | ----- | ------ | ------------ | --- | --- | --- | --- | --- | --- | --- |
sub 2 that no information about absolut concentration is included in the
| whichiscompliantwithanalyticalconsiderationsgiveninTimmer |     |     |     |     |     |     |     | experimentaldata. |     |     |     |
| --------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | --- |
(cid:6)
et al. (2004). Recovering the functional relations unambiguously Practical non-identifiability Thresholds α=0.68 for both
fromthechangeofparametersalongtheprofilelikelihoodisonly pointwiseandsimultaneous1−σ confidenceintervalsaredisplayed
1927

4
2
0
0 20 40 60 time / min
Mn
/
x
1
2
1
0
0 20 40 60 time / min
Mn
/
x
2
0.6
0.4
0.2
0 0 20 40 60
time / min
Mn
/ x 3
0.2
0.1
0 0 20 40 60
time / min
Mn
/ x 4
Table 1. Likelihood-based confidence intervals σ±,PL derived from the
profilelikelihoodarecomparedwithasymptoticconfidenceintervalsσ±,Hess
derivedfromtheHessianmatrix[seeEquation(7)]
Name θˆ i Non- σ−,PL σ+,PL σ−,Hess σ+,Hess
identifiability
p1 +0.31 +0.12 +0.50 +0.14 +0.48
p2 −1.00 Structural −∞ +∞ −33 +31 p3 −0.49 Practical −1.14 +∞ −1.14 +0.15
p4 +0.42 +0.15 +0.78 +0.28 +0.56
x1(0) +0.31 Structural −∞ +∞ −31 +32
s1 −0.21 Structural −∞ +∞ −32 +31
Fig.5. Trajectoriesofinternalmodelstatesx(cid:2)forparametervaluesalongthe s2 −0.34 Structural −∞ +∞ −32 +31
structuralnon-identifiability.Allinternalmodelstatescanonlybeidentified
uptoacommonfactor. Valuesaregiveninordersofmagnitudeandcorrespondto1−σsimultaneousconfidence
intervals.
Spotsoflargestvariabilitysuggestwhereandwhenameasurement
of a species most efficiently determines theses parameters: x 1 at
timest=0ort>50;x 2tox 4attimes5<t<30.
The trajectories of the internal model states x(cid:2) along the profile
likelihood of the practically non-identifiable parameter p 3 shown
in Figure 6 comprises large antipodal variability of species x 2
and x 3, revealing that the experimental setup is inappropriate to
estimate this parameter with confidence. Therefore, an additional
measurementtodiscriminatephosphorylatedSTATspeciesx 2 and
x 3issuggested,e.g.thefractionofdimerizedpSTATrelativetototal
phosphorylatedSTATincytoplasmx 3 /(x 2 +x 3)between5and30
min.Ifnofurtherquantitiesthany 1andy 2canbemeasureddirectly,
Fig.6. Trajectoriesofobservablesy(cid:2)andinternalmodelstatesx(cid:2)alongthe arefinedmeasurementofphosphorylatedSTATincytoplasm(y 1)at
profile likelihood of the practically non-identifiable parameter p3. Please timest>50oroftotalSTATincytoplasm(y 2)attimest>30where
note,thatspeciesx2andx3changeantipodal. largestvariabilityoftheobservablesoccursarethebestoptions.
To evaluate the impact of additional measurements on
in Figure 3. In the following, we will consider the more reliable identifiability and confidence intervals, we assume hypothetic
higherthresholdyieldingsimultaneousconfidenceintervals. measurementsyieldinganinitialconcentrationofunphosphorylated
The profile likelihood reveals that parameter p 3 is practically STATincytoplasmx 1(0)=200±20nMandafractionofx 3 /(x 2 +
non-identifiableforincreasingparametervalues.Thisindicatesthat x 3)=0.90±0.05 at time t=20min. The recalculated profile
theamountandqualityoftheexperimentaldataprovideddoesnot likelihood reveals, that parameters p 2, x 1(0), s 1, s 2 become
contain enough information to yield an upper limit for the rate of structurally identifiable (Fig. 3, lower panel), by measuring only
nuclearimportp 3.Thevariabilityofthepredictedmodelobservables oneofthem.Thisaccentuatesthebenefitofknowingthefunctional
y(cid:2) along the profile likelihood of p 3 remains consistent with the relationsbetweenstructurallynon-identifiableparameters,asgiven
measurement errors, as shown in Figure 6. Nevertheless, a lower in Equation (11). Parameter p 3 becomes practically identifiable,
confidenceboundcanbederived. onlypreviouslystructurallynon-identifiableparameterp 2 remains
ConfidenceintervalsTable1comparesfinitesampleconfidence practicallynon-identifiable.
intervals derived from the profile likelihood and asymptotic
confidence intervals derived from the Hessian matrix. For
6 DISCUSSION
identifiable parameters the discrepancies are small. Working in
logarithmic parameter space linearizes the functional relations Exploiting the profile likelihood is a powerful approach to infer
given in Equation (11). In this case, asymptotic approximation parameter uncertainties in a high-dimensional parameter space.
leads to large but nevertheless finite confidence intervals for the Since it is a systematic and directed exploration, it has less
structurally non-identifiable parameters. The largest discrepancy computationalcostthansamplingparameterspacerandomly,which
occursforpracticallynon-identifiableparameters,whereasymptotic getsintractableforhighdimensions.Theprofilelikelihoodcanbe
confidenceintervalsaresignificantlysmallerthanlikelihood-based calculated for each parameter separately.Thereby it is possible to
confidence intervals. Asymptotic confidence intervals are also restrict the analysis to the parameters relevant for the biological
indicatedinFigure3bygrayparabolas. question.Moreover,thisallowstoperfectlyparallelizetheapproach,
Experimental planning To resolve the structural non- whichisamajorbenefitforitsscalability.Ananalysisoftheruntime
identifiabilitybetweenparametersp 2,x 1(0),s 1,s 2,ameasurement oftheapproachforatestcasemodelisshownintheSupplementary
ofabsolutconcentrationisnecessaryasmentionedearlier.Figure5 Material.Theapproachcanbeappliedtoanyparameterestimation
shows trajectories for parameters along this non-identifiability. problem, where a likelihood or a similar objective criterion is
1928

available, e.g. partial differential equations (PDE) or stochastic Hengl,S. et al. (2007) Data-based identifiability analysis of non-linear dynamical
| differentialequations(SDE). |     |     |     |     |     |     |     | models.Bioinformatics,23,2612. |     |     |     |     |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------------------------ | --- | --- | --- | --- | --- | --- | --- |
The approach results in easily interpretable plots of profile Jacquez,J. and Greif,P. (1985) Numerical parameter identifiability and estimability:
likelihood versus parameter. It can be automated, but an explicit integratingidentifiability,estimability,andoptimalsamplingdesign.Math.Biosci.,
77,201–228.
advantage is that the output might be evaluated visually. This Joshi,M. et al. (2006) Exploiting the bootstrap method for quantifying parameter
gives insight into a complex and high-dimensional parameter confidenceintervalsindynamicalsystems.Metab.Eng.,8,447–455.
space. Structural non-identifiabilities originating from incomplete Kitano,H.(2005)Internationalalliancesforquantitativemodelinginsystemsbiology.
Mol.Syst.Biol.,1,1–2.
| observation | of the | internal | model | states | can be | detected. | Arising |               |        |                 |     |            |       |                   |     |
| ----------- | ------ | -------- | ----- | ------ | ------ | --------- | ------- | ------------- | ------ | --------------- | --- | ---------- | ----- | ----------------- | --- |
|             |        |          |       |        |        |           |         | Lecourtier,Y. | et al. | (1987) Volterra | and | generating | power | series approaches | to  |
fromlimitedamountandqualityofexperimentaldata,alsopractical
|                       |     |     |              |          |     |         |         | identifiability | testing. | In Identifiability |     | of Parametric | Models. | Pergamon | Press, |
| --------------------- | --- | --- | ------------ | -------- | --- | ------- | ------- | --------------- | -------- | ------------------ | --- | ------------- | ------- | -------- | ------ |
| non-identifiabilities |     | can | be inferred. | Bridging |     | the gap | between | Oxford.         |          |                    |     |               |         |          |        |
identifiabilityandconfidenceintervals,theprofilelikelihoodallows Lehmann,E.andLeo,E.(1983)Theoryofpointestimation.Wiley,Hoboken,NewJersey.
|     |     |     |     |     |     |     |     | Ljung,L. | and Glad,T. | (1994) | On global | identifiability |     | for arbitrary | model |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ----------- | ------ | --------- | --------------- | --- | ------------- | ----- |
toderivelikelihood-basedconfidenceintervalsforeachparameter.
parametrizations.Automatica,30,265–265.
| Functional | relations | between | parameters |     | occurring | due | to non- |     |     |     |     |     |     |     |     |
| ---------- | --------- | ------- | ---------- | --- | --------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
MacDonald,N.(1976)Timedelayinsimplechemostatmodels.Biotechnol.Bioeng.,18,
| identifiabilities | can | be recovered. |     | The results | of  | the approach | can |     |     |     |     |     |     |     |     |
| ----------------- | --- | ------------- | --- | ----------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
805–812.
beusedontheonehandtodesignnewexperimentsthatefficiently Maiwald,T.andTimmer,J.(2008)Dynamicalmodelingandmulti-experimentfitting
withPottersWheel.Bioinformatics,24,2037–2043.
| resolve non-identifiability |     |     | and narrow | confidence |     | intervals | and on |     |     |     |     |     |     |     |     |
| --------------------------- | --- | --- | ---------- | ---------- | --- | --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
Margaria,G.etal.(2001)Differentialalgebramethodsforthestudyofthestructural
| the other | hand to | facilitate | model | reduction. | Thus, | identifiability |        |                 |     |                   |             |        |        |              |       |
| --------- | ------- | ---------- | ----- | ---------- | ----- | --------------- | ------ | --------------- | --- | ----------------- | ----------- | ------ | ------ | ------------ | ----- |
|           |         |            |       |            |       |                 |        | identifiability | of  | rational function | state-space | models | in the | biosciences. | Math. |
| analysis  | ensures | that the   | model | complexity |       | is tailored     | to the |                 |     |                   |             |        |        |              |       |
Biosci.,174,1–26.
| information | content | given | by the | experimental |     | data. | Whether a |     |     |     |     |     |     |     |     |
| ----------- | ------- | ----- | ------ | ------------ | --- | ----- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
Meeker,W.andEscobar,L.(1995)Teachingaboutapproximateconfidenceregionsbased
onmaximumlikelihoodestimation.Am.Stat.,49,48–53.
modelthatisnotwelldeterminedbytheexperimentaldata,should
Murphy,S.andvanderVaart,A.(2000)Onprofilelikelihood.J.Am.Stat.Assoc.,95,
| be reduced | or additional |     | data should | be  | measured | depends | on the |     |     |     |     |     |     |     |     |
| ---------- | ------------- | --- | ----------- | --- | -------- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
449–485.
biologicalissuetobeaddressed.
Neale,M.andMiller,M.(1997)Theuseoflikelihood-basedconfidenceintervalsin
TheapproachwasappliedtoamodeloftheJAK-STATsignaling
geneticmodels.Behav.Genet.,27,113–120.
pathway. Non-identifiable parameters were detected, revealing Pohjanpalo,H.(1978)Systemidentifiabilitybasedonthepowerseriesexpansionofthe
| limitationsintheexperimentalsetup.Additionalmeasurementsthat |     |     |     |     |     |     |     | solution.Math.Biosci.,41,21–33. |     |     |     |     |     |     |     |
| ------------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- |
Press,W.etal.(1990)NumericalRecipes:FORTRAN.CambridgeUniversityPress,
| efficiently | improve | parameter | identification |     | were | suggested | and |     |     |     |     |     |     |     |     |
| ----------- | ------- | --------- | -------------- | --- | ---- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Cambridge.
validated.
Royston,P.(2007)Profilelikelihoodforestimationandconfidenceintervals.StataJ.,
7,376.
|     |     |     |     |     |     |     |     | Schmidt,H. | and Jirstrand,M. |     | (2006) Systems | biology | toolbox | for | matlab: a |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ---------------- | --- | -------------- | ------- | ------- | --- | --------- |
ACKNOWLEDGEMENTS computational platform for research in systems biology. Bioinformatics, 22,
514–515.
| The authors | thank | Seong-Hwan |     | Rho for | testing | the approach | and |     |     |     |     |     |     |     |     |
| ----------- | ----- | ---------- | --- | ------- | ------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Swameye,I.etal.(2003)Identificationofnucleocytoplasmiccyclingasaremotesensor
AndreaPfeiferforsupplyingdataofthecompartmentvolume. in cellular signaling by databased modeling. Proc. Natl Acad. Sci. USA, 100,
1028–1033.
| Funding: | German | Federal | Ministry | of  | Education | and | Research |     |     |     |     |     |     |     |     |
| -------- | ------ | ------- | -------- | --- | --------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Timmer,J.etal.(2004)Modelingthenonlineardynamicsofcellularsignaltransduction.
(HepatoSys0313074D,LungSys0315415E,FRISYS0313921);the
Int.J.Bifurcat.Chaos,14,2069–2079.
Vajda,S.etal.(1989a)Qualitativeandquantitativeidentifiabilityanalysisofnonlinear
EuropeanUnion(CancerSysEU-FP7HEALTH-F4-2008-223188);
chemicalkineticmodels.Chem.Eng.Commun.,83,191–219.
| the Helmholtz | Alliance |     | on Systems | Biology |     | (SBCancer | DKFZ |     |     |     |     |     |     |     |     |
| ------------- | -------- | --- | ---------- | ------- | --- | --------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
Vajda,S.etal.(1989b)Similaritytransformationapproachtoidentifiabilityanalysisof
| I.2); the | Excellence | Initiative | of  | the German |     | Federal | and State |     |     |     |     |     |     |     |     |
| --------- | ---------- | ---------- | --- | ---------- | --- | ------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
nonlinearcompartmentalmodels.Math.Biosci.,93,217–248.
Governments.
Venzon,D.andMoolgavkar,S.(1988)Amethodforcomputingprofile-likelihood-based
confidenceintervals.Appl.Stat.,37,87–94.
ConflictofInterest:nonedeclared. White,L. et al. (2001) The structural identifiability and parameter estimation of a
multispeciesmodelforthetransmissionofmastitisindairycows.Math.Biosci.,
174,77–90.
REFERENCES
|     |     |     |     |     |     |     |     | Yao,K. et | al. (2003) | Modeling | ethylene/butene | copolymerization |     | with | multi-site |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---------- | -------- | --------------- | ---------------- | --- | ---- | ---------- |
catalysts:parameterestimabilityandexperimentaldesign.Polym.React.Eng.,11,
| Cobelli,C.andDiStefanoIII,J.(1980)Parameterandstructuralidentifiabilityconcepts |     |     |     |     |     |     |     | 563–588. |     |     |     |     |     |     |     |
| ------------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
andambiguities:acriticalreviewandanalysis.Am.J.Physiol.Regul.Integr.Comp.
Physiol.,239,7–24.
| Ghosh,J. and | Samanta,T. | (2001) | Model | selection–an | overview. |     | Curr. Sci., 80, |     |     |     |     |     |     |     |     |
| ------------ | ---------- | ------ | ----- | ------------ | --------- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
1135–1144.
1929