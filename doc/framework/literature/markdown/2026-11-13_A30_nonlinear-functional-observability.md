|     |     | PHYSICAL |     | REVIEW | RESEARCH |     | 4,043195 |     | (2022) |     |     |     |     |
| --- | --- | -------- | --- | ------ | -------- | --- | -------- | --- | ------ | --- | --- | --- | --- |
Functionalobservabilityandsubspacereconstructioninnonlinearsystems
ArthurN.Montanari ,1,*LeandroFreitas ,2DanieleProverbio ,1,3andJorgeGonçalves 1,4
1LuxembourgCentreforSystemsBiomedicine,UniversityofLuxembourg,
7avenuedesHauts-Fourneaux,L-4362Esch-sur-Alzette,Luxembourg
2DepartmentofIndustrialAutomationandInformationTechnology,InstitutoFederaldeEducação,
CiênciaeTecnologiadeMinasGerais,CampusBetim,RuaItaguaçu595,32677-562Betim,MG,Brazil
3CollegeofEngineering,MathematicsandPhysicalSciences,UniversityofExeter,ExeterEX44QL,UnitedKingdom
4DepartmentofPlantSciences,UniversityofCambridge,CambridgeCB23EA,UnitedKingdom
(Received19July2022;accepted2December2022;published16December2022)
Time-seriesanalysisisfundamentalformodelingandpredictingdynamicalbehaviorsfromtime-ordereddata,
withapplicationsinmanydisciplinessuchasphysics,biology,finance,andengineering.Measuredtime-series
data,however,areoftenlowdimensionalorevenunivariate,thusrequiringembeddingmethodstoreconstructthe
originalsystem’sstatespace.Theobservabilityofasystemestablishesfundamentalconditionsunderwhichsuch
reconstructionispossible.However,completeobservabilityistoorestrictiveinapplicationswherereconstructing
theentirestatespaceisnotnecessaryandonlyaspecificsubspaceisrelevant.Here,weestablishthetheoretic
conditiontoreconstructanonlinearfunctionalofstatevariablesfrommeasurementprocesses,generalizingthe
conceptoffunctionalobservabilitytononlinearsystems.Whenthefunctionalobservabilityconditionholds,we
showhowtoconstructamapfromtheembeddingspacetothedesiredfunctionalofstatevariables,characterizing
thequalityofsuchreconstruction.Thetheoreticalresultsarethenillustratednumericallyusingchaoticsystems
with contrasting observability properties. By exploring the presence of functionally unobservable regions in
embedded attractors, we also apply our theory for the early warning of seizure-like events in simulated and
empirical data. The studies demonstrate that the proposed functional observability condition can be assessed
a priori to guide time-series analysis and experimental design for the dynamical characterization of complex
systems.
DOI:10.1103/PhysRevResearch.4.043195
I. INTRODUCTION an embedding is possible, that is, that a map from the time-
seriesdatatotheoriginalsystem’sstatespaceexists.However,
Reconstructingthestatespaceofcomplexdynamicalsys-
suchassumptionmaynotholdingeneral:Anestablishedlink
| tems is | a key step for | their quantitative | understanding |     | and |     |     |     |     |     |     |     |     |
| ------- | -------------- | ------------------ | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
betweenembeddingandobservabilitytheoriesshowsthatre-
forecasting.Todoso,time-seriesanalysismethodshavebeen
constructingtheentireoriginalsystemisnotalwayspossible
| developed | to characterize | and model | dynamical | behaviors |     |     |     |     |     |     |     |     |     |
| --------- | --------------- | --------- | --------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
orsuitabledependingontheavailabletimeseries[15,16].
| from recorded   | time-ordered | data. In              | practice, | such      | methods |            |                  |                   |      |             |              |        |            |
| --------------- | ------------ | --------------------- | --------- | --------- | ------- | ---------- | ---------------- | ----------------- | ---- | ----------- | ------------ | ------ | ---------- |
|                 |              |                       |           |           |         | The        | a priori         | conditions        |      | under which | the          | entire | system     |
| are constrained | by the       | available measurement |           | processes | and     |            |                  |                   |      |             |              |        |            |
|                 |              |                       |           |           |         | state can  | be reconstructed |                   | from | available   | measurements |        | are        |
| data quality.   | Data are     | often irregularly     | sampled,  | noisy,    | rela-   |            |                  |                   |      |             |              |        |            |
|                 |              |                       |           |           |         | determined | by               | the observability |      | property    | [17].        | In     | the linear |
tivelyshort,andunivariate.Incasesthatmeasuredtimeseries
|     |     |     |     |     |     | case, observable |     | systems | satisfy | the | necessary | and | sufficient |
| --- | --- | --- | --- | --- | --- | ---------------- | --- | ------- | ------- | --- | --------- | --- | ---------- |
areexpectedtobelowerdimensionalcomparedtothesystem
|           |              |                 |                  |     |      | conditions | for | the inference |     | of the | full-state | of the | system, |
| --------- | ------------ | --------------- | ---------------- | --- | ---- | ---------- | --- | ------------- | --- | ------ | ---------- | ------ | ------- |
| dynamics, | the original | state space can | be reconstructed |     | with |            |     |               |     |        |            |        |         |
forexample,viaembeddingmethodsandstateestimatorslike
embeddingmethods[1–4].Embeddinghasbeensuccessfully
Luenbergerobservers[18]orKalmanfilters[19].Fornonlin-
appliedacrossmanyfields,includingforthecharacterization
|     |     |     |     |     |     | ear systems, | a   | generalized | notion | of  | observability | [20] | sets a |
| --- | --- | --- | --- | --- | --- | ------------ | --- | ----------- | ------ | --- | ------------- | ---- | ------ |
ofchaoticdynamics[5,6],ecologicalandeconomicmodeling
sufficientconditionfortheexistenceofaninvertiblemapping
[7,8],financialforecasting[9,10],medicaldiagnosis[11,12],
|               |              |             |                  |     |      | (diffeomorphism) |     | between | the | system’s | original | state | space |
| ------------- | ------------ | ----------- | ---------------- | --- | ---- | ---------------- | --- | ------- | --- | -------- | -------- | ----- | ----- |
| and detection | of dynamical | transitions | in palaeoclimate |     | data |                  |     |         |     |          |          |       |       |
andthedifferentialembeddingspaceconstructedfromagiven
[13]andoil-waterflows[14].Theseapplicationsassumethat
measurementfunction[15,16].
|     |     |     |     |     |     | Not            | only the | relation        | between | embedding         |     | and observabil- |          |
| --- | --- | --- | --- | --- | --- | -------------- | -------- | --------------- | ------- | ----------------- | --- | --------------- | -------- |
|     |     |     |     |     |     | ity determines |          | the possibility |         | of reconstructing |     | the             | original |
|     |     |     |     |     |     | dynamical      | system   | from            | the     | embedding         | of  | time-series     | data,    |
*arthur.montanari@uni.lu
butitalsocharacterizeshowgoodsuchreconstructionis.For
PublishedbytheAmericanPhysicalSocietyunderthetermsofthe example, the embedding space of the Rössler system was
empiricallyshowntohavesingularitypointsdependingonthe
| Creative | Commons Attribution | 4.0 International |     | license. | Further |     |     |     |     |     |     |     |     |
| -------- | ------------------- | ----------------- | --- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
distribution of this work must maintain attribution to the author(s) measured variable [21], which was later theoretically proven
andthepublishedarticle’stitle,journalcitation,andDOI. to be a consequence of unobservable regions in the original
2643-1564/2022/4(4)/043195(16) 043195-1 PublishedbytheAmericanPhysicalSociety

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
(a) (c)
(b) (d)
FIG.1. FunctionalobservabilityvscompleteobservabilityforthereconstructionoftheLorenzattractorfromtime-seriesdata.(a)Time-
seriesdatay=h(x)=x measuredfromoneofthesystem’sstatevariables.(b)Differentialembeddingcoordinatesofthetime-seriesdata.
1
(c) Reconstruction of the original coordinates of the Lorenz system from the differential embedding. The system is unobservable at the
shadedplane(x =0)and,therefore,thereconstructedattractor(leftside)showslargeerrorsclosertothisregioncomparedtotheground-
1
truth(unmeasured)attractor(rightside).(d)Reconstructionofthelow-dimensionalsubspace (x ,x )oftheLorenzattractor.Thesystemis
1 2
functionallyobservableeverywherewithrespecttothefunctionalz=g(x)=x and,therefore,thereconstructedsubspace(leftside)isaccurate
2
comparedtotheground-truthsubspace(rightside).Brightercolorscorrespondtostatesoftheattractorclosertothesystem’sunobservable
plane.
space [22]. Another case is the well-known Lorenz system: ofseveralapplicationsdesignedforfeedbackcontrol[49,50],
Figures 1(a)–1(c) shows that unobservable regions hamper faultdetection[51],and,morerecently,large-scalenetworks
the quality of the attractor reconstruction from an embedded [52], the functional observability property is still restricted
time series. Consequently, the applicability and performance to linear dynamical systems. Therefore, a theory to establish
ofmethodsbasedonembedding[23–25]andstateestimation conditionsforthereconstructionofanonlinearfunctionalof
[26–28] are highly dependent on the observability properties a nonlinear system, and that provides guidance on how to
of the system. Building from chaotic systems, often used as performandleveragethisreconstruction,isstillmissing.
benchmark cases due to their short horizon of predictability, Inthispaper,weprovideageneralizationofthefunctional
observability studies showed the potential to foster further observability property to nonlinear dynamical systems. This
discoveries in complex systems, including neuronal models establishes a sufficient condition for the reconstruction of a
[29,30], metabolic reactions [31], ecological systems [32], nonlinear functional of state variables from a (possibly non-
andnetworks[33–38]. linear) measurement function. If the system is functionally
For many systems and applications, although, complete observable,weshowhowtodeterminethemappingbetween
observabilityisaconditionthatmaybetoorestrictive.Inprac- the differential embedding space and the original functional
tice,eveniftheoriginalstatespaceisnotentirelyobservable sought to be reconstructed, also proposing a coefficient of
(reconstructible),onemayfocusonparticularsubspaces(e.g., functional observability to locally characterize the quality
statevariables)thatarerelevanttotheconsideredapplications. of the functional reconstruction. Figure 1 shows that, even
Examples include the estimation of the phase variable of though a system may not be completely observable (thus
nonlinear oscillators for synchronization analysis of chaotic hampering the state-space reconstruction), it might still be
systems [21,39,40], modeling of climate dynamics [41], and functionallyobservablewithrespecttosomelow-dimensional
forecasting of financial crashes [42]; the positioning and subspace of interest, in which accurate reconstruction is
tracking of a particular spatial coordinate (e.g., altitude) in still feasible. To illustrate the theoretical advantages of such
autonomousaerialvehiclesfromindirectmeasurements[43]; frameworkininterpretingtheeffectsofsingularitiesandsym-
ortheinferenceofcontrolvariables(whichdictatehowclosea metries in the embedded state space, we present numerical
systemistoabifurcation)fortheearlywarningoftransitions simulations for chaotic benchmark systems with contrasting
from healthy to disease states in atrial fibrillation [44] and observability properties. Finally, we apply our theory for
epilepticseizures[45]. the analysis of a phenomenological model of seizure-like
These practical problems motivate the concept of func- events, known as Epileptor [45]. We demonstrate that the
tional observability [46,47], which establishes conditions presence of unobservable regions in the Epileptor’s attractor
underwhichadesiredfunctionalofthesystemvariablescan can be used to provide early-warning signals of transitions
be inferred from the available measurements (e.g., via the fromnormaltoseizurestatesinbothsimulatedandempirical
designoffunctionalobservers[46,48,49]).However,inspite data.
043195-2

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
The paper is organized as follows. Section II provides holds for every x∈U ⊆X, where O(x) is the observable
a background on the complete observability of dynamical space.
systems. Section III presents the theoretical results for the Proof. See[20,38,53].
generalization of functional observability to nonlinear sys- Notethattheminimumorderν ofLiederivatives(3)such
tems.SectionIVpresentsanddiscussesthenumericalresults thatcondition(5)issatisfieddependson{f,h}.Asaspecial
inchaoticbenchmarksystems.SectionVappliestheproposed case,if{f,h}arerationalfunctions,itsufficestocheckcon-
framework for the analysis of the Epileptor model and early dition(5)fortheobservablespaceO(x)spannedbyfunctions
warningofseizures.Finally,Sec.VIconcludesthepaper. (3) up to the (n−1)th Lie derivative (i.e., 0(cid:2)ν (cid:2)n−1)
[54].
Theorem1isageneralizationoftheobservabilityproperty
II. BACKGROUNDONOBSERVABILITY
of linear systems to nonlinear systems. If the pair {f,h} is
OFNONLINEARSYSTEMS
givenbythelinearfunctionsAxandCx,whereA∈Rn×n and
This section provides background on observability theory C ∈Rq×n, then it follows that the observable space O(x) is
fornonlinearsystems[20,38,53].Considerthefollowingnon- defined by the row space of Kalman’s observability matrix
lineardynamicalsystem: [17,55]
x˙ = f(x), ∇O(x)=[CT (CA)T (CA2)T ... (CAn−1)T]T (6)
(1)
y=h(x),
and therefore the linear system is observable if and only if
where x∈X ⊆Rn is the state vector, y∈Rq is the out- rank(∇O)=n.
put vector (measurements), and f :X (cid:4)→V(X)⊆Rn and
h:X (cid:4)→H(X)⊆Rq are smooth nonlinear functions. The A. Observabilityandembedding
explicit dependence of time in x(t) and y(t) is often omitted
Differential embedding relates the original coordinates of
throughout this paper. Let the flow map (cid:2) (x(t )):X (cid:4)→X
T 0 a dynamical system to the derivatives of the measured time
bethesolutionof(1), series.Formally,givensomemeasurementy=h(x)overtime
(cid:2)
t0 +T t ∈[0,T], a differential embedding space E can be con-
(cid:2) T (x(t 0 )):=x(t 0 +T)=x(t 0 )+ f(x(t))dt. (2) structedviaanappropriatechoiceofhigher-orderderivatives
t0 ofyascoordinates:
(cid:3) (cid:4)
Thenotionoflocalobservabilityisformalizedasfollows. E =span ∇y(ν) : j ∈{1,...,q} and ν ∈{0,...,s} , (7)
Definition1. [20,53]Thenonlinearsystem(1),orthepair j
{f,h}, is locally observable at x 0 if there exists a neighbor- where y(ν) denotes the νth time derivative of the jth com-
hood U ⊆X of x 0 such that, for every state x 0 (cid:6)=x 1 ∈U, ponent o j f the measured signal y. If the map (cid:3):X (cid:4)→E is
h◦(cid:2) T (x 0 )(cid:6)=h◦(cid:2) T (x 1 ) for some finite time interval t ∈ a diffeomorphism, then the original state space X and the
[t 0 ,t 0 +T]. Otherwise, {f,h} is locally unobservable at x 0 . embedding space E are related by a smooth and invertible
The system is said to be locally observable if it is locally
change of coordinates. Therefore, in applications where the
observableateveryx ∈X.
0 original statespace isnotavailable (due tounmeasured state
Definition 1 states that a system is locally observable
variables), the underlying dynamical system can be assessed
around an initial state x(t ) if x(t ) can be uniquely recon-
0 0 via an embedding of the measured time series. In practice,
structed from the measurements y over a finite trajectory,
measured time-series data are available in discrete time and
as defined by the composition map h◦(cid:2) (x(t )). The local
T 0 hence the embedding can be constructed by either comput-
observability of a nonlinear system can be verified through
ing their differential coordinates
y(ν)
(e.g., via regularization
thefollowingalgebraiccondition. j
methods to denoise the derivatives [56,57]) or using time-
Definition2. [53]TheobservablespaceO(x)ofsystem(1) delay coordinates y (t −kτ), for some time delay τ and k ∈
j
isthelinearspaceoffunctionsoverthefieldRspannedbyall
N,followingTakens’theorem[58,59].
functionsoftheform FromDefinition1,{f,h}isobservableifthemap
Lν f h j (x), 0(cid:2)ν (cid:2)s, 1(cid:2) j (cid:2)q, (3) ⎡ y ⎤ ⎡ h(x) ⎤ ⎡ L0h(x) ⎤
⎢ ⎥ ⎢ ⎥ ⎢ f ⎥
w i p n o h t n e e g e r n e e r t L o s ν f f u h h ch j ( ( x x t ) h ) a a d l t o e n n ∇ g o L t t e h k s e h t v h ( e e x c ) ν to t b h r e fi L lo e i l n e d g d s f e ( r t x i o v ) a , t t h a i n v e e d s o s p f a is n th th e fo e r j s m t m h e a c d l o l m e b s y - t (cid:3)(x)= ⎢ ⎢ ⎢ ⎢ ⎣ y˙ . . . ⎥ ⎥ ⎥ ⎥ ⎦ = ⎢ ⎢ ⎢ ⎢ ⎣ dh d . . . ( t x)⎥ ⎥ ⎥ ⎥ ⎦ = ⎢ ⎢ ⎢ ⎢ ⎣ L1 f h . . . (x) ⎥ ⎥ ⎥ ⎥ ⎦ (8)
f j
a fu n n d ctions (3) for all k >s. By definition, L0 f h j (x):=h j (x) y(ν) dν d h t ( ν x) Lν f h(x)
islocallyleftinvertible(injective)forsome0(cid:2)ν (cid:2)s,where
Lν f h j (x):=∇Lν f −1h j (x)· f(x), (4) Lν f h(x):=[Lν f h 1 (x) ... Lν f h q (x)]T.Thatis,ifxisuniquely
where∇isthegradientoperatorwithrespecttox. determinable from y and its successive derivatives. The map
Theorem1. The system (1), or the pair {f,h}, is locally (8) is equivalent to the set of functions (3) spanning the
observable at x if there exists a neighborhood U ⊆X of x
observablespaceO(x)[15],hence(cid:3):X (cid:4)→E ≡O(x).This
0 0
equivalenceestablishesadirectrelationbetweenthetheories
suchthat
ofobservabilityandembedding[15,16]:Followingtheinverse
dim{∇O(x)}=n (5) function theorem [53], Sec. 7.1], (cid:3)(x) is locally invertible if
043195-3

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
its Jacobian matrix has full (column) rank [i.e., if condition
(5) holds]. Therefore, a state x is only reconstructible from
0
thedifferentialembeddingofitsmeasurementsyoverafinite
time interval if (cid:3) is locally invertible or, in other words, the
systemislocallyobservableatx .
0
Notethatthechoiceofdifferentialcoordinatesy(ν)
forthe
j
embedding space E is not unique and that an inappropriate
selection of linearly dependent derivatives of y [i.e., func-
tionsofform(3)]mayleadtodim(∇E)<dim(∇O(x))[16].
Accordingly,weassumethroughoutthispaperthattheembed-
ding space (7) is defined by a minimum selection of linearly
independentfunctions(3)suchthatdim(∇E)=dim(∇O(x))
around some neighborhood of x . For example, we consider
0 FIG.2. Functional observability of nonlinear systems and its
the embedding space E ={y,y˙,y¨} for the reconstruction of
specialcases.
theLorenzattractor[Figs.1(a)–1(c)].
Definition 2, we define the functional space related to (9) as
III. FUNCTIONALOBSERVABILITY
follows:
OFNONLINEARSYSTEMS
Definition4. ThefunctionalspaceF(x)ofsystem(1)and
Complete observability characterizes the sufficient condi- (9)isthelinearspaceoffunctionsoverthefieldRspannedby
tion for the (local) reconstruction of the full-state vector x allfunctionsoftheform
of a dynamical system (1) from measurements y over finite
time. Nonetheless, reconstructing the entire state vector x is Lν f g j (x), 0(cid:2)ν (cid:2)μ, 1(cid:2) j (cid:2)r, (10)
oftenunfeasibleorunnecessaryinpractice,andonlyalower-
whereμisthesmallestintegersuchthat∇Lkg (x)belongsto
dimensionalfunctionorsubspacemightbeofinterest,defined f j
thespanformedby(4)forallk >μ.
as
Based on Definitions 2 and 4, we now establish the con-
z=g(x), (9) dition for the functional observability analysis of nonlinear
systems.Consideralocallyunobservablesystematx ,i.e.,
where z∈Rr is the vector sought to be reconstructed, often 0
withdimensionr (cid:9)n,andg:X (cid:4)→G(X)⊆Rr isanonlin- dim{∇O(x )}=k (cid:2)n, ∀x ∈U ⊆X. (11)
0 0
earsmoothfunctional.
Inwhatfollows,weprovideageneralizationoftheobserv- Recall the theorem for the decomposition of unobservable
ability property [20], termed functional observability. Given systems(Theorem97in[53]):Thereexistsadiffeomorphism
a nonlinear dynamical system (1), functional observability T onU suchthatchoosinganappropriatestatetransformation
establishes the conditions under which the functional (9) is x˜ =T(x)yieldsthepartitionedvector
(cid:11) (cid:12)
reconstructiblefromthemeasuredsignaly,withoutnecessar-
x˜
ily requiring the full state x to be reconstructible. Therefore, x˜ = a , (12)
x˜
a system may be functionally observable with respect to b
somefunctional(9)eventhoughitis(completely)unobserv- where x˜ ∈Rk and x˜ ∈Rn−k correspond, respectively, to
a b
able. Our results also generalize the functional observability
theobservableandunobservablepartsofthesysteminsome
property, originally established for linear systems [47], to
neighborhood of T(x ). The transformed vector field is now
0
dynamicalsystemsdescribedbyanonlinearvectorfield f,a
givenby
nonlinearmeasurementfunctionhandanonlinearfunctional (cid:13) (cid:14)
g. Figure 2 summarizes the relation between our theory and ˜f (x˜ )
previouspapers. ˜f(x˜)≡ ˜f(x˜ a ,x˜ b )= ˜f ( a x˜ , a x˜ ) , (13)
Beforepresentingthemainresult,wefirstformallydefine b a b
functional observability as a generalization of complete ob- where ˜f :Rk (cid:4)→Rk and ˜f :Rn (cid:4)→Rn−k, and the trans-
servability(Definition1): a b
formedmeasurementfunctionisgivenby
Definition3. Thenonlinearsystem(1)and(9),orthetriple
{f,h,g}, is locally functionally observable at x 0 if there ex- h˜(x˜)≡h˜(x˜ a )=h(T −1(x˜)), (14)
ists a neighborhood U ⊆X of x such that, for every state
0
g(x 0 )(cid:6)=g(x 1 ),h◦(cid:2) T (x 0 )(cid:6)=h◦(cid:2) T (x 1 )forsomefinitetime whichwillonlydependonx˜ a .
interval t ∈[t ,t +T]. Otherwise, {f,h,g} is locally func- Afterthischangeofcoordinates,thesystem(1)and(9)is
0 0
tionally unobservable at x . The system is said to be locally givenby
0
(cid:11) (cid:12) (cid:11) (cid:12)
functionallyobservableifitislocallyfunctionallyobservable
ateveryx ∈X. x˜˙ a = ˜f a (x˜ a ) ,
0 x˜˙ ˜f (x˜ ,x˜ )
AnalogoustoDefinition1,Definition3statesthatasystem b b a b
islocallyfunctionallyobservablearoundaninitialstatex(t 0 ) y=h˜(x˜ a ),
if the functional g(x(t )) can be uniquely reconstructed from
0 z=g˜(x˜ ,x˜ ). (15)
the measurements y over a finite trajectory. Analogous to a b
043195-4

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
Wenownotethatifthefollowingcondition As an illustrative example, consider a dynamical system
(1)and(9),orequivalentlythetriple{f,h,g},definedby
|     |     | dim{∇O(x | )}=dim{∇O(x |     |     | ),∇F(x | )}   |     |     |     |     |     |     |     |     |
| --- | --- | -------- | ----------- | --- | --- | ------ | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |          |             |     |     |        | (16) |     | ⎡   | ⎤   |     |     |     |     |     |
|     |     |          | 0           |     | 0   |        | 0    |     |     |     |     |     |     |     |     |
2x 1
|     |     |     |     | ∈ U ⊆ | X   |     | =   | f(x)=⎣x | +   | ⎦,  |     |     |     |     | x   |
| --- | --- | --- | --- | ----- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
ho ld s l o ca ll y f o r e v ery x , t h en , fo r so m e x˜ T ( x ) , √x 3 h(x)=x , g(x)=x + √ 3 , (20)
|     |     |     |     | 0   |     |     |     |     | 2   | x   |     | 2   |     | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w e h a v e th a t g˜ ( x˜ ) ≡ g˜( x˜ ,x˜ ) ≡ g˜( x˜ ) fo r a ll x ∈ U . C on s e - 1 x 1
|     |     |     |     | a b | a   |     |     |     | 2x  | 3   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
quently,thesystemisfunctionallyobservablegiventhat
|     |     |     |              |       |         |     |      | wherex=[x |     | ]T    | ∈X andX | ={x∈R3 |     | |   | (cid:6)=0}isthe |
| --- | --- | --- | ------------ | ----- | ------- | --- | ---- | --------- | --- | ----- | ------- | ------ | --- | --- | --------------- |
|     |     |     |              |       |         |     |      |           | 1 x | 2 x 3 |         |        |     | x 1 |                 |
|     |     |     | g˜(x˜)≡g˜(x˜ | )=g(T | −1(x˜)) |     | (17) |           |     |       |         |        |     |     |                 |
a region of ana lys is. Following Theorem 2, we fi rst need to
|                 |     |     |                                       |     |     |     |     | determine | a basis | for | the observable |     | and | functional | spaces |
| --------------- | --- | --- | ------------------------------------- | --- | --- | --- | --- | --------- | ------- | --- | -------------- | --- | --- | ---------- | ------ |
| dependsonlyonx˜ |     |     | ,whichisthestatevectorcorrespondingto |     |     |     |     |           |         |     |                |     |     |            |        |
a
accordingtoDefinitions2and4,
| theobservablesubsystem. |     |     |     |     |     |     |     |     |     | ⎡   | ⎤   | ⎡   |     |     | ⎤   |
| ----------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Condition(16)providesasufficientconditionforthelocal h(x) 0 1 0
f u n c t i o n a l o b s e r v a b i l i ty o f t h e n o n l i n e a r s y s t e m ( 1 ) a n d ( 9 ) , ⎢ ⎥ ⎢ ⎥
|     |     |     |     |     |     |     |     |     |     | ⎢ L | ⎥         | ⎢ − 1 | x    | 1   | ⎥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----- | ---- | --- | --- |
|     |     | { , | , } | ∈ U |     |     |     |     |     | ⎢ f | h ( x ) ⎥ | ⎢     | 3 /2 | 1 √ | ⎥   |
o r t h e t r i p le f h g , a t x 0 . N o t e t h a t t h i s c o n d i t i o n i s l o - ⎢ ⎥ ⎢ 2 x 3 x 1 ⎥
|     |     |     | F   | ⊆ O |     |     |     |     |     | ⎢   | ⎥   | ⎢   | 1   |     | ⎥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
c a l l y e q u i v a l e n t t o ( x ) ( x ) , t h a t i s , t h a t th e f u n c t i o n a l ∂ L2 h ( x ) − x 3 1 √2
|     |     |     | 0   |     | 0   |     |     |     |     | ⎢ f | ⎥   | ⎢ x | 3 / 2 | x   | ⎥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
s p a c e ( th e s u b s p a c e t o b e re c o n s t r u c t e d ) s h o u l d b e c o n t a i n e d ∇O(x)= ⎢ ⎥= ⎢ 1 1 ⎥, (21)
|     |     |     |     |     |     |     |     |     | ∂x⎢ | L 3 | h ( x ) ⎥ | ⎢ − 3 | x   | 1 √ 3 | ⎥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----- | --- | ----- | --- |
i n sid e t h e o b se r v ab le s p a c e (t he su b s p a ce r ec o n s t r u cti b l e f r o m ⎢ f ⎥ ⎢ 3 3 /2 ⎥
|     |     |     |     |     |     |     |     |     |     | ⎢     | ⎥   | ⎢ 2  | x   | x1  | ⎥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | ---- | --- | --- | --- |
|     |     |     |     |     |     |     |     |     |     | ⎢ L 4 | ⎥   | ⎢ −2 | x 1 | √4  | ⎥   |
th e m e a s u re m e n t fu n c ti o n ). T he f o ll o w in g t h e o r e m p r o v i d e s h ( x ) 3 1
|     |     |     |     |     |     |     |     |     |     | ⎣ f | ⎦   | ⎣   | x 3/2 | x1  | ⎦   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
a condition for the functional observability of a nonlinear . . 1 . .
|        |      |               |     |              |       |     |               |     |     |     | . .      |     | . . | . . . .  |     |
| ------ | ---- | ------------- | --- | ------------ | ----- | --- | ------------- | --- | --- | --- | -------- | --- | --- | -------- | --- |
| system | that | is equivalent |     | to condition | (16), | but | easier to im- |     |     |     |          |     |     |          |     |
|        |      |               |     |              |       |     |               |     |     |     | (cid:17) |     |     | (cid:18) |     |
plementsinceitdoesnotrequirecalculationofthefunctional ∇g(x)= −1 x3 1 √1 . (22)
|       | F(x |       |              |     |              |     |             |     |     |     | 2x1 | 3/2 | x1  |     |     |
| ----- | --- | ----- | ------------ | --- | ------------ | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
| space |     | ) and | the involved |     | higher-order | Lie | derivatives |     |     |     |     |     |     |     |     |
0
ofg. Rows {3,4,5,...} of ∇O(x) are linear combinations of the
Theorem2. Thenonlinearsystem(1)and(9),orthetriple firstandsecondrows,leadingtodim{∇O}=2, ∀x∈X.This
{f,h,g},islocallyfunctionallyobservableatx
|     |     |     |     |     |     |     | ifthereexists | shows that, | according |     | to Theorem |     | 1, the | pair {f,h} | is not |
| --- | --- | --- | --- | --- | --- | --- | ------------- | ----------- | --------- | --- | ---------- | --- | ------ | ---------- | ------ |
0
aneighborhoodU ⊆X ofx suchthat (completely) observable, i.e., it is not possible to reconstruct
0
y=x
|     |     |     |     |     |     |     |     | the entire | state | vector | x from |     | 2 . However, |     | the triple |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ----- | ------ | ------ | --- | ------------ | --- | ---------- |
dim{∇O(x )}=dim{∇O(x ),∇g(x )} (18) {f,h,g}maystillbefunctionallyobser
|     |     |     | 0   |     |     | 0   | 0   |     |     |     |     |     | vable.Byinspection,it |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------- | --- | --- |
iseasytoseethat∇g(x)isalinearcombinationoftherowsof
| holds | for | every x | ∈U  | ⊆X, where | O(x) | is the | observable |     |     |     |     |     |     |     |     |
| ----- | --- | ------- | --- | --------- | ---- | ------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
0 ∇O(x), therefore satisfying condition (18) of Theorem 2 for
space.
allx∈X.Thisexampleillustratesthat,eventhoughasystem
|     | Proof.         | SeeAppendixA. |               |           |     |      |                |            |               |     |        |       |            |              |     |
| --- | -------------- | ------------- | ------------- | --------- | --- | ---- | -------------- | ---------- | ------------- | --- | ------ | ----- | ---------- | ------------ | --- |
|     |                |               |               |           |     |      |                | is locally | unobservable, |     | it can | still | be locally | functionally |     |
|     | The functional |               | observability | condition |     | (18) | establishes an |            |               |     |        |       |            |              |     |
observable.
easy-to-implementtestthatcanbedirectlyverifiedonthesys-
tem’sequations,thatis,functions{f,h,g}.Wenotethat,even
though its derivation is based on the system decomposition A. Functionalobservabilityandembedding
| (15) | presented | in  | (Theorem | 97  | in [53]), | this condition | does |          |               |     |             |     |              |     |           |
| ---- | --------- | --- | -------- | --- | --------- | -------------- | ---- | -------- | ------------- | --- | ----------- | --- | ------------ | --- | --------- |
|      |           |     |          |     |           |                |      | Complete | observability |     | establishes |     | a sufficient |     | condition |
not require any system transformation or prior knowledge fortheexistenceofthe(local)left-inversemap(cid:3)−1
:E (cid:4)→X
of its equivalence transformation map T(x). This provides a from an embedding space to the original state space. Here,
| significant |     | advantage | to  | analyze | the limitations |     | in subspace |               |     |               |     |            |      |            |     |
| ----------- | --- | --------- | --- | ------- | --------------- | --- | ----------- | ------------- | --- | ------------- | --- | ---------- | ---- | ---------- | --- |
|             |     |           |     |         |                 |     |             | we generalize |     | this relation |     | by showing | that | functional | ob- |
reconstructionofdynamicalsystemswherederivingthetrans-
servabilityestablishesasufficientconditionfortheexistence
formation map T(x) and its inverse can be computationally of a map (cid:2):E (cid:4)→G(X) from the embedding space to the
intensive,suchastheEpileptormodelstudiedinSec.V. subspacesoughttobereconstructed.Furthermore,wedemon-
|     | If the | triple {f,h,g} |     | is given | by linear | functions | Ax,Cx, |     |     |     |     |     |     |     |     |
| --- | ------ | -------------- | --- | -------- | --------- | --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
stratehowtoconstructsuchamapifthesystemisfunctionally
| andFx,whereA∈Rn×n,C |     |     |     | ∈Rq×n,andF |     | ∈Rr×n,thenthe |     |     |     |     |     |     |     |     |     |
| ------------------- | --- | --- | --- | ---------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observable.
O(x)
observable space is defined by the row space of the Let {f,h,g} be a functionally observable system with an
observability matrix (6) and the functional observability of a O(x)
|     |     |     |     |     |     |     |     | observable | space |     | of local | dimension |     | (11). | Following |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ----- | --- | -------- | --------- | --- | ----- | --------- |
linearsystemcanbeverifiedusingthefollowingrankcondi-
|     |     |     |     |     |     |     |     | (Theorem | 97 in | [53]), | there | exists | a diffeomorphism |     | T on |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ----- | ------ | ----- | ------ | ---------------- | --- | ---- |
tionderivedin[47,60]: U such that the transformation x˜ =T(x) partitions the state
|     |     |     |     |     | (cid:15)(cid:11) | (cid:12)(cid:16) |     |           |          |               |     |     |        |         |         |
| --- | --- | --- | --- | --- | ---------------- | ---------------- | --- | --------- | -------- | ------------- | --- | --- | ------ | ------- | ------- |
|     |     |     |     |     |                  |                  |     | vector as | in (12). | Consequently, |     | the | triple | {f,h,g} | can now |
∇O
rank(∇O)=rank . berepresentedby{˜f,h˜,g˜}asin(15).ThediffeomorphismT
(19)
F
isnotuniqueandcanbedesignedbypartitioningitas
|     |     |     |     |     |     |     |     |     |     |     | (cid:11) | (cid:12) (cid:11) | (cid:12) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | ----------------- | -------- | --- | --- |
If the full-state vector is sought to be reconstructed [i.e., (cid:3)
|     |     |     |     |     |     |     |     |     |     |     | x˜ a |     | a (x) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | ----- | --- | --- |
g(x)=x],thendim{∇g(x)}=nand,therefore,thefunctional T(x)= = , (23)
|     |     |     |     |     |     |     |     |     |     |     | x˜  | (cid:3) | (x) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- |
observability condition (18) reduces to the complete observ- b b
|     |     |     |     |     |     |     |     |     |     |     | U ⊆X |     |     |     | (cid:3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | ------- |
ability condition (5). Likewise, in the linear case, complete for some neighborhood of x . The functions (x)
|     |     |     |     |     |     |     |     |     |     |     |     |     | 0   |     | a   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observability is a special case of functional observability by and(cid:3) (x)canbedesignedasfollows:
b
considering F =I , where I is the identity matrix of size (1) Construct a map (cid:3) (x) by selecting a minimum set
|     |     |     | n   | n   |     |     |     |     |     |     | a   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n, which reduces condition (19) to the classical condition of linearly independent functions of form (3) such that
rank(∇O)=n. dim{∇(cid:3) (x)}=dim{∇(cid:3) (x),∇O(x)}=k,∀x∈U ⊆X.
|     |     |     |     |     |     |     |     |     | a   |     | a   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
043195-5

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
where x˜ ∈R2, x˜ ∈R1, and dim{∇O}=k =2. Note that
a b
(cid:3) (x)=[y y˙]T definesamapbetweentheobservablevector
a
and the differential embedding coordinates, while (cid:3) (x) is
b
chosenarbitrarilytoaccomplishtheinversefunctiontheorem.
Therefore,thediffeomorphism
⎡ ⎤
x
2
x˜ =T(x)= ⎢ ⎢ ⎣ x 2 + √x x 3 1 ⎥ ⎥ ⎦ (27)
———
x
1
hastheinversefunction
⎡ ⎤
x˜
3
path F ) I , G w . h 3 i . ch C m om ap m s u a t n ati e v m e b d e i d a d g i r n a g m s o p f ac t e he E c t o o m th p e os s i u ti b o s n pa m c a e p so (cid:2) ug ( h b t lu to e x=T −1(x˜)= ⎢ ⎢ ⎣ —— x˜ — 1 —√ ⎥ ⎥ ⎦ , ∀x∈X. (28)
bereconstructedG(U).
(x˜ −x˜ ) x˜
2 1 3
Consequently,zcanbecomputedas
(2) Construct an arbitrary map (cid:3) (x) such that
b x
dim{∇T(x)}=n,∀x∈U ⊆X,i.e.,∇T(x)hasfullrank. g˜(x˜)=g(T −1(x˜))=x˜ =x + √3 =x˙ =y˙. (29)
2 2 2
Remindthat(cid:3) (x)and(cid:3) (x)areonlyvalidaroundalocal x 1
a b
neighborhoodU ⊆X ofsomestatex 0 ∈X.Thetransforma- As expected, we have that g˜(x˜ a ,x˜ b )≡g˜(x˜ a ) and, therefore,
tion (cid:3) a (x):U (cid:4)→E defines a basis for the embedding space g(T −1(x˜))dependsonlyonx˜ a ,whichisafunctionofyandits
E, which depends only on y and its successive derivatives subsequentderivatives.
[seeEq.(7)].Sincey=h(x)=h˜(x˜ )isafunctiononlyofx˜
a a
[followingEq.(14)],thenstep1guaranteesthatx˜ ∈E.Step
a IV. OBSERVABILITYOFCHAOTICSYSTEMS
2constructsanarbitraryfunction(cid:3) (x):U (cid:4)→Ecthatdefines
b
abasistothecomplementoftheembeddingspaceEcinorder We explore the functional observability property in dif-
to accomplish the inverse function theorem. Therefore, the ferent types of chaotic dynamical systems with contrasting
designeddiffeomorphismT :U (cid:4)→E ∪Echasalocalinverse observability properties, considering different measurement
mapT −1. functions as well as functionals sought to be reconstructed.
Since the system is functionally observable, then relation Following the theoretical conditions established in Sec. III,
(17)holdsandz=g(x)=g˜(x˜ ),whichdependsonlyonx˜ ∈ functional (or full-state) reconstruction is possible when the
a a
E. Therefore, there exists a map g˜ :E (cid:4)→G˜(E) from the em- system is functionally (or completely) observable. Beyond
bedding space E to thefunctional sought tobe reconstructed this binary characterization of the system observability (i.e.,
z=g˜(x˜ ). Equivalently, z=g(x) can be reconstructed from either the system is or is not observable), we show that the
a
the composition map (cid:2)=g◦T −1, which can be locally accuracy of the reconstructed functional (full-state) vector is
constructedfromtheknownfunctiongandthedesignedtrans- dependentontheproximityofthesystemstatetofunctionally
formationT accordingsteps1and2.Finally,ifthesystemis (completely) unobservable regions in the state space. The
functionallyobservable,then reconstructionerrorsarerelatedtothesensitivityofthemaps
(cid:3)−1and(cid:2)tosmallperturbations[e.g.,noiseinthemeasured
[(cid:2):E ∪Ec (cid:4)−T−→ −1 U (cid:4)−→g G(U)]≡[g˜ :E (cid:4)→G˜(E)]. (24) signalsy(t)],andcanbequantifiedbytheabsolutecondition
number of the inverse maps between the embedding coordi-
Figure3illustratesacommutative diagramofthecompo- natesandthereconstructedstate,
sition map (24). Clearly, if k =n, then the relation between κ((cid:3)−1)=(cid:13)(∇(cid:3)) −1(cid:13), κ((cid:2))=(cid:13)∇g·(∇T) −1(cid:13). (30)
complete observability and embedding follows as a special
case,
Weaddresstheconditionnumbersκ((cid:3)−1)andκ((cid:2))asthe
coefficientsofcompleteandfunctionalobservability,respec-
T(x)=(cid:3) (x) and (cid:2):E (cid:4)− (cid:3) −→ − a 1 U (cid:4)−→g G(U). (25) tively;anomenclaturethatwaspreviouslyadoptedforκ((cid:3)−1)
a
in studies restricted to complete observability [16,22,35,38].
Resultsshowthatthesecoefficientscanbeemployedtoassess
Building on the previous example, given that the system the quality of the (functional) state reconstruction as x(t)
(20)isfunctionallyobservable,wedemonstratehowtocom-
approachesunobservableregions:thelargerκ,thehigherthe
pute (reconstruct) the sought vector z from the measurement reconstructionerrorinthecorrespondingstates.
signaly.Tothisend,wefirstdecomposethesystemasin(12) In what follows, chaotic systems were numerically inte-
byconstructingadiffeomorphismT(x)partitionedas(23), gratedusingafourth-orderRunge-Kuttaintegratorwithtime
⎡ ⎤ ⎡ ⎤ stepdt =0.01sforatotalsimulationtimeT =1100s,where
⎡ ⎤
h(x) y the initial transient T =1000s was discarded and initial
x˜ :=⎣ — x˜ a ⎦=T(x)= ⎢ ⎢ ⎣ L — f h — (x - ) ⎥ ⎥ ⎦ ≡ ⎢ ⎢ ⎣ — y˙ – ⎥ ⎥ ⎦ , (26) c ti o o n n d [ i i t . i e o . n , s x w (0 e ) re ∼ r N an ( d 0 tr o a , m n 1 s ) ly , i d = ra 1 w , n .. f . r , o n m ]. a Co n d o e r s m a a r l e d p i u s b tr l i i b c u ly -
x˜ i
b (cid:3) (x) (cid:3) (x) available at GitHub [61] The symbolic construction of Lie
b b
043195-6

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
FIG.5. Coefficient of (a) complete observability and (b) func-
tional observability [g (x)=x ] computed over the state space of
1 2
theLorenzattractor.
FIG.4. Reconstructionerror(redline)oftheLorenzsystemasa
additive noise to the measured time series: y(t)=h(x,t)+
functionoftimeforthe(a)entirestatevectorx(t)and(b)functional
vectorz(t)=x (t)soughttobereconstructed.Timeseriesofx (t)
v(t),v(t)∼N(0,10−2).Notethatnoiseislargelyamplified
1 1
andthereconstructionerrorincreasessignificantlyasthesys-
(blueline)isshownforreference.
temstateapproachestheunobservableregion(x (t)→0).
1
Despitetheunobservabilityatx =0,thesystem{f,h,g }
derivatives (3) spanning the observable space O(x), as well 1 1
is always functionally observable with respect to the func-
as maps (cid:3) and (cid:2), is illustrated in these codes. Note that tional g (x)=x , where row(∇g(x))⊆row(∇O(x)), ∀x∈
(cid:3) is composed by the minimum set of linearly independent R3.Inp 1 ractice,z 2 =g (x)canbereconstructedfromthecom-
functions(3)spanningO(x).Therefore,asaspecialcasefor 1
positionmap(24)givenby
q=1andν =n−1,(cid:3)(x)=O(x). ⎡ ⎤ ⎡ ⎤
y x˜
1
A. Lorenzsystem:Observabilityandsymmetry x˜ = ⎢ ⎢ ⎣ y˙ ⎥ ⎥ ⎦ , T −1(x˜)= ⎢ ⎢ ⎣ x˜ 1 + x˜ σ 2 ⎥ ⎥ ⎦ , g˜(x˜)=y+ y˙ . (33)
— ——— σ
Thewell-knownLorenz’63systemisgivenby x x˜
3 3
x˙ 1 =σ(x 2 −x 1 ), Figure 4(b) shows the reconstruction error e z (t)=
x˙ 2 =Rx 1 −x 2 −x 1 x 3 , (31) (cid:13)z(t)−zˆ(t)(cid:13), where zˆ =(cid:8)(y,y˙). As expected, since the
x˙ 3 =x 1 x 2 −bx 3 , system is functionally observable for all x∈R3, the recon-
struction error e (t) of the functional is not affected by the
where (R,σ,b)= (28,10,8/3) is a set of parameters that z
unobservable region x =0 and remains bounded [see also
leadstoachaoticattractor[Fig.1(c),right].Here,weconsider 1
Fig.1(d)].
that only the state variable x is available for measurement
1 Figure 5 presents the coefficients of observability for the
[i.e.,y=h(x)=x ].Theobservabilityofthepair{f,h}can
1 Lorenz system. The coefficient of complete observability in-
thusbeverifiedthroughtheobservabilitymatrix
creases as x (t)→0, indicating a substantial increase of
⎡ ⎤ 1
1 0 0 sensitivity of the local reconstruction map
(cid:3)−1(x)
to small
∇O(x)=⎣ −σ σ 0 ⎦. (32) perturbations, as observed in the large reconstruction errors
σ2+σ(ρ−x 3 ) −σ(σ +1) −σx 1 e x (t)forx 1 (t)→0inFig.4(a).Ontheotherhand,thecoeffi-
cientoffunctionalobservabilityremainswell-conditionedand
Since det(∇O(x))=−σ2x , then, following condition (5), constantthroughouttheentireattractor,whichissupportedby
1
the system is locally observable at every statex∈R3 except the insensitivity to noise in the reconstruction error e (t) in
z
atx =[0 x x ]T,wheredim{∇O(x )}<3. Fig.4(b).Theseresultsdemonstratethatthesecoefficientscan
0 2 3 0
GiventhedifferentialembeddingcoordinatesE ={y,y˙,y¨} provide proxy indicators of the “practical” consequences of
[Fig. 1(b)], the entire state vector x can be reconstructed by the lack of (functional) observability of these systems as the
computingtheinversemapO−1(y):E (cid:4)→X [where,asaspe- state approaches (functionally) unobservable regions, where
cialcase,(cid:3)(x)=O(x)].Theoretically,existenceofthismap local reconstruction maps become highly sensitivity to noise
is not guaranteed only when the system is locally unobserv- and,therefore,failtoprovideanaccuratereconstructionofthe
able.Inthisexample,theunobservablesubspacecorresponds originalstatespace.
to the exact region in the state space where x =0, which The Lorenz system is marked by a clear relation be-
1
hasnullLesbeguedimension.However,inpractice,thismap tweenobservabilityandsymmetry.Sinceh(x)=x isdirectly
1
degeneratesasthesystemtrajectoryapproachestheneighbor- measured and g(x)=x is functionally observable, one can
2
hood of x =0, corresponding to a gradual loss of system observe (reconstruct) the dynamics in the (x ,x ) plane of
1 1 2
observability [22]. Figure 4(a) illustrates the reconstruction theLorenzattractor.Thefunctionalobservabilityofthisplane
error e (t)=(cid:13)x(t)−xˆ(t)(cid:13), where xˆ =O−1(y,y˙,y¨) is the is directly related to the global invariance of the Lorenz at-
x
reconstructed (estimated) state vector, considering a small tractor under the map [x x x ]T (cid:4)→[−x −x x ]T [22].
1 2 3 1 2 3
043195-7

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
FIG.6. Cord system. (a) State space of the Cord attractor.
(b) Time series of the slow phase θ (t). (c) Time series of the fast
s
phaseθ (t).
f
Given that x is invariant under this symmetry, one can only
3
distinguish which “wing” of the chaotic attractor the system
statebelongstoatagiventimeinstantt byaccuratelyobserv-
ing variables x and x [Fig. 1(d)]. Therefore, the functional
1 2
observability of the triple {f,h,g } provides the necessary
1
and sufficient information for this characterization based on
themeasuredtimeseriesy(t).Moreover,itisevidentthatthe
lackofcompleteobservabilityinthesystem{f,h,g }isdue
1
tovariablex ,whichcanberigorouslyverifiedbynotingthat
3 FIG.7. Coefficientof(a)completeobservability,(b)functional
thefunctionalobservabilitycondition(18)isonlysatisfiedfor
observabilitywithrespecttog (x),and(c)functionalobservability
atriple{f,h,g 2 },g 2 (x)=x 3 ,ifx 1 (cid:6)=0. with respect to g 2 (x) compute 1 d over the state space of the Cord
attractor.
B. Cordsystem:Fastandslowdynamics
andisexpectedtobeillconditionedwhenthesystemstateis
The Cord system, a variation of the Lorenz’84 system, is
closetothevicinityofthisplane.Theunobservableplanecan
givenby[62]
bevisualizedinthe(x ,x )sectionoftheattractorinFig.7(a).
2 3
x˙ =−x −x −ax +aF, Similarly to the full-state reconstruction problem, the re-
1 2 3 1
x˙ 2 =x 1 x 2 −bx 1 x 3 −x 2 +G, (34) constructionofthesystem’sslowtimescale[i.e.,g 1 (x)]from
x˙ =bx x +x x −x , time-series data of a state variable dominated by a fast
3 1 2 1 3 3
timescale (e.g., x ) is hampered by the lack of observability
2
where (a,b,F,G)= (0.258,4.033,8,1). The chaotic attrac- in a large subspace of the state space, as indicated by the
torisillustratedinFig.6(a).Thesystemdynamicsismarked regionswithverylargecoefficientsoffunctionalobservability
by two oscillation modes with a clear timescale separation inFig.7(b).Contrariwise,reconstructionofthefasttimescale
[63].Oscillationsintheslowtimescalecanbeapproximately [i.e.,g (x)]fromx iswellconditionedthroughouttheentire
2 2
monitoredbythe“slowphase”variableθ =x [Fig.6(b)],in system trajectory, except as (x ,x )→ (0,0) [Fig. 7(c), red
s 1 2 3
whichafullrevolutionofthesystemiscompletedeverytime circle].Thelackoffunctionalobservabilityatthissingularity
the trajectory approaches the cord filament close to the ori- regionintheattractorisnotsurprising:itcorrespondsexactly
gin (defining the Poincaré section P ={x:x =0,x˙ >0}) totheregioninwhichthefastphasevariableθ isa(locally)
1 1 f
[40].Oscillationsinthefasttimescale,ontheotherhand,can ill-definedfunction,
be monitored by the “fast phase” variable θ =tan−1(x /x ) (cid:17) (cid:18)
[Fig.6(c)]. f 2 3 ∇θ f (x)= 0 −√ x x 2 3 +x2 √ x x 2 2 +x2 , (36)
Here,weconsiderthemeasuredtimeseriesy=h(x)=x 2 3 2 3
2
andthattheslowandfastphasevariablesarethefunctionals andthefastphase“collapses”,undergoinganinversionofits
sought to be reconstructed, i.e., g (x)=θ and g (x)=θ . rotationaldirection[62].
1 s 2 f
Figure 7 shows the coefficients of observability for the Cord Thisexampleillustratesthat,eventhoughthesystemmay
system.Full-statereconstructionoftheCordsystemfromthe have a (relatively) large unobservable region X u ⊂X, one
measuredtimeseriesisnotpossibleforaconsiderablerange may find that, even in this unobservable region, the system
of states in the system trajectory [Fig. 6(a)], defined by the can still be functionally observable with respect to some
plane functional g(x) aside from a significantly smaller subregion
X(cid:16) ⊂X . In this example, the region of interest X is the
fu u
det(O(x))= b2x
3
(−aF +2x
1
2+x
2
+2x
3
)+2b3x
1
2x
2
Cord attractor A, the “completely” unobservable region X
u
is the 2-dimensional plane defined by (35), and the func-
−b(Gx 1 −aFx 2 +x 2 2+3x 1 x 3 )+x 2 2 tionally unobservable region is the 1-dimensional line X =
fu
= 0, (35) {(x ,0,0)|x∈A}.
1
043195-8

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
FIG.8. Coefficientsof(a)completeobservability,(b)functionalobservabilitywithrespecttog (x),and(c)functionalobservabilitywith
1
respect to g (x) computed over the state space of the HR neuron model, considering the measured time series y=h (x). Simulations are
2 2
presentedfor(T,T )=(2500,1500).
trans
C. Hindmarsh-Rosesystem:Aneuronmodel (cid:17) (cid:18)
∇g ∇O−1 = 1− ξ x1 +ξ 1 , (39)
Building up from the chaotic benchmarks, we now con- 2 2 2dx
1
2 2dx
1
2 2dx1
sider a phenomenological model of neuron dynamics given
bytheHindmarsh-Rose(HR)model[64], where ξ =I +x −x −4ax3+3bx2. The presence of the
2 3 1 1
terms x and x2 in the denominator of Eqs. (38) and (39)
x˙ =x −ax3+bx2−x +I, 1 1
1 2 1 1 3 elucidatetheresultsshowninFigs.8(b)and8(c).Thesensi-
x˙ =c−dx2−x , (37)
2 1 2 tivitytosmallperturbationsinthereconstructionoffunctional
x˙ =r(sx −x )−x ,
3 1 R 3 g (x) is only inversely proportional to the distance between
1
where x 1 is the membrane potential, x 2 is the fast recov- x 1 and the unobservable region, whereas the sensitivity of
ery current, and x 3 is the slow adaptation current. Providing the reconstruction of g 2 (x) is inversely proportional to the
both a simplification of the biophysical Hodgkin-Huxley quadraticofthisdistance—leadingtoahighlyill-conditioned
neuronal model and a generalization of the FitzHugh-
mapfor|x
1
|(cid:9)1.Thistheoretical(local)analysisisalsosup-
Nagumo model, the HR model can reproduce a wide range
portedbycomputingthereconstructionmaps(cid:2):E (cid:4)→G(X)
of dynamical behaviors, including quiescence and (irreg- andevaluatingthecorrespondingreconstructionperformance
ular) spiking and bursting [65]. Moreover, depending on for each functional. Figure 9 shows that, in the presence of
the bifurcation parameters, this system can also shift to small measurement noise v(t)∼N(0,0.01), reconstruction
chaotic regimes, as investigated both computationally [65] ofzˆ 2 =g 2 (x)yieldsverypoorresults,withahighroot-mean-
and experimentally [66]. Here, we consider the set of pa- square error (RMSE) of 0.4006, compared to the RMSE of
rameterslyinginthechaoticregime: (a,b,c,d,I,r,s,x R )= 0.0242forthereconstructedvectorzˆ 1 =g 1 (x).
(1,3,1,5,3.25,0.001,4,−8/5).
The measurement functions h (x)=x , h (x)=x , and
1 1 2 2
h (x)=x yield observability matrices with determinants (a)
3 3
given by, respectively, det(O (x))=r−1, det(O (x))= 2
1 2
4d2x2, and det(O (x))=r2s2. Thus, for the considered
1 3 1
set of parameters, {f,h } and {f,h } are locally observ-
1 3 2
a o b n l l e y e a v t er x yw = he 0 re [ , 3 w 0 h ]. ile A { c f co , r h d 2 i } n b g e ly c , om th e e s c lo o c e a ffi ll c y ie u n n t o s b o se f rv c a o b m le - 0 1
1
plete observability show a considerable increase as x →0 -1 0
1
[Fig.8(a)]. Onemightwonderif,despitethelackofcomplete -1
2060 2080 2100
observabilityatx 1 =0,thesystem{f,h 2 ,g i }isstillfunction- (b) -2
ally observable with respect to, for example, g (x)=x or 3.8
1 1
g (x)=x . However, unlike the previous examples, the HR
2 3
modelremainslocallyunobservableatx =0withrespectto 3.4
1
bothfunctionals,asobservedinthecoefficientsoffunctional
observabilityshowninFigs.8(b)and8(c).Nevertheless,note
3
that the neighborhood of x =0 where the reconstruction
1
map is (locally) ill conditioned is substantially smaller for
{f,h ,g } compared compared to {f,h ,g }. These results 2.6
2 1 2 2 1500 1700 1900 2100 2300 2500
suggestthatreconstructionofg (x)ismorereliablethang (x)
1 2
inthepresenceofsmallperturbationsasx →0.
1 FIG.9. Reconstructed functional states (a) zˆ and (b) zˆ as a
Examiningthelocalmapsyield 1 2
function of time (red lines) for the HR neuron model. Time series
∇g 1 ∇O 2 −1 = (cid:19) − 2d 1 x1 − 2d 1 x1 0 (cid:20) , (38) o S f im z 1 ul = ati g o 1 n ( s x a ) re an p d re z s 2 en = te g d 2 f ( o x r ) ( ( T b , lu T e
tra
l
n
i
s
n ) e = s) ( a 2 r 5 e 0 s 0 h , o 1 w 50 n 0 f ) o . r reference.
043195-9

| ARTHURN.MONTANARIetal. |     |     |     |     |     |     |     |     | PHYSICALREVIEWRESEARCH4,043195(2022) |     |     |     |     |     |     |
| ---------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------------ | --- | --- | --- | --- | --- | --- |
As in the Cord example, reconstruction of the slow threshold. Due to the slow-fast timescale separation induced
timescaledynamics[g (x)=x intheHRmodel]fromtime- byτ ,x isusuallyinterpretedasaquasi-steady-stateparam-
|     |     |     | 2   | 3   |     |     |     | 0   | 3   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
seriesdatacorrespondingtoavariabledominatedbythefast eter[45],enablingbifurcationanalysis.
(x)=x
| timescale[h |          | 2     | 2 ]ismarkedbythepresenceofunobserv- |     |        |             |        |     |     |     |     |     |     |     |     |
| ----------- | -------- | ----- | ----------------------------------- | --- | ------ | ----------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
| able        | regions, | which | significantly                       |     | hamper | the quality | of the |     |     |     |     |     |     |     |     |
reconstruction in the vicinity of these regions. On the other A. Functionalobservabilityanalysis
hand, measuring a variable dominated by the fast timescale Monitoring the permittivity variable x provides an early-
3
can still provide accurate reconstruction of other variables warning signal of a dynamical transition from normal to
dominated by the same timescale [g (x)=x ]. This relation seizurestatesintheEpileptormodel.Despitethephenomeno-
|     |     |     |     |     | 1   | 1   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
betweenthetimescaleseparationandfunctionalobservability logicalnatureofthemodel,thispermittivityvariableismost
of a system, with respect to variables belonging to the same likelyrelatedtoslowlychangingbiophysicalparameters(e.g.,
or different timescales than the measured variable, can be extracellular processes or ionic concentrations) [45]. Given
observedbothintheCordandHRmodels. that such parameters are hardly measurable in biomedical
|     |     |     |     |     |     |     |     | setups, | we investigate |     | whether | it is possible | to  | infer the | per- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | -------------- | --- | ------- | -------------- | --- | --------- | ---- |
z=g(x)=x
|     |     |                           |     |     |     |     |     | mittivity | variable | [i.e., | the functional |     |     | ]   | from |
| --- | --- | ------------------------- | --- | --- | --- | --- | --- | --------- | -------- | ------ | -------------- | --- | --- | --- | ---- |
|     |     | V. EARLYWARNINGOFSEIZURES |     |     |     |     |     |           |          |        |                |     |     | 3   |      |
moreeasilyaccessiblemeasurements,suchasEEGrecordings
Characterizing and predicting epileptic seizures are long- of seizure-like events (modeled as the measurement signal
standingchallengesinclinicalneuroscience[67,68].Accurate y=h(x)=x +x
|     |     |     |     |     |     |     |     |     | 1   | 4 due | to its | close resemblance |     | to  | actual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | ------ | ----------------- | --- | --- | ------ |
andinterpretablemethodsforthepredictionofseizureevents EEG data [45]). Figure 10(a) illustrates the dynamics of the
will drastically improve epilepsy management, providing functionalz(t)andoutputy(t).Undertheassumptionthatthe
| early | warnings | to  | alert patients | or  | trigger | interventions | [69]. |     |     |     |     |     |     |     |     |
| ----- | -------- | --- | -------------- | --- | ------- | ------------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
Epileptorisaproperrepresentationoftheunderlyingprocess,
On top of black-box and data-greedy deep learning algo- afunctionalobservabilityanalysisofmodel(40)canestablish
rithms, dynamical-based topological analysis can concur in if it is feasible to reconstruct this functional and, therefore,
discoveringuniversalroutestoepilepsyandfosternewmeth- provide an early-warning signal of seizure events from EEG
| ods | for early | warning, | many | of which | can | be based | on the |     |     |     |     |     |     |     |     |
| --- | --------- | -------- | ---- | -------- | --- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
data.
embedding of time-series data [45,70]. We investigate the Due to the model complexity, an analytical derivation of
observabilityandembeddingpropertiesofsuchapplicationby thefunctionallyunobservableregionsoftheEpileptormodel
| considering |     | a dynamical |     | model describing |     | seizure | dynamics |     |     |     |     |     |     |     |     |
| ----------- | --- | ----------- | --- | ---------------- | --- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
ishardlytractable.Instead,Figs.10(b)and10(c)presentsthe
{f,h,g}
inthebrain.Themodel,termedEpileptor[45],involvesbifur- coefficients of functional observability of the triple
cation dynamics to reproduce resting, spiking, and bursting computed over the system’s attractor. The system alternates
behaviors observed in electroencephalogram (EEG) signals, betweentworegionsoftheattractor,thenormalstateandthe
modeling the multiple timescale oscillations recorded during seizurestate,asx crossespredeterminedthresholdsmarking
3
epilepticseizures.TheEpileptorisdefinedby[45] bifurcation points (i.e., points in the parameter space where
qualitativechangesinsystemdynamicsoccur).Whiletheco-
|     | =x   | −     | ,x )−x | +I , |     |     |     |             |     |     |     |     |     |     |     |
| --- | ---- | ----- | ------ | ---- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
|     | x˙ 1 | 2 f(x | 1 4    | 3 1  |     |     |     | efficientsκ |     |     |     |     |     |     |     |
arefairlywellconditionedintheseizureregionof
|     |       |        |     |     |     |     |     | theattractor(κ |     | <102),thenormalregionhasrelativelylarger |          |            |                 |     |     |
| --- | ----- | ------ | --- | --- | --- | --- | --- | -------------- | --- | ---------------------------------------- | -------- | ---------- | --------------- | --- | --- |
|     | x˙ =r | −5x2−x | ,   |     |     |     |     |                |     |                                          |          |            |                 |     |     |
|     | 2     | 2 1    | 2   |     |     |     |     |                |     |                                          |          |            |                 |     |     |
|     |       |        |     |     |     |     |     | coefficients   | (κ  | ≈104)                                    | with two | remarkable | ill-conditioned |     |     |
1
|     | =   |      | −r )−x | ),  |     |     |     |               | (κ       | >107) |                  |     |              |      |        |
| --- | --- | ---- | ------ | --- | --- | --- | --- | ------------- | -------- | ----- | ---------------- | --- | ------------ | ---- | ------ |
|     | x˙  | (4(x |        |     |     |     |     | singularities |          |       | highlighted      | in  | Fig. 10(b).  | This | indi-  |
|     | 3 τ | 1    | 1      | 3   |     |     |     |               |          |       |                  |     |              |      |        |
|     |     | 0    |        |     |     |     |     | cates the     | presence | of    | two functionally |     | unobservable |      | states |
=−x +x −x3+I +0.002g(x )−0.3(x −3.5), in the normal region of the Epileptor’s state space, one of
|       | x˙ 4 | 5     | 4          | 2                      | 1   |     | 3       |                                                        |     |             |          |                     |            |          |       |
| ----- | ---- | ----- | ---------- | ---------------------- | --- | --- | ------- | ------------------------------------------------------ | --- | ----------- | -------- | ------------------- | ---------- | -------- | ----- |
|       |      |       | 4          |                        |     |     |         | themlocatedexactlyatthesaddle-nodebifurcationpointfrom |     |             |          |                     |            |          |       |
|       |      | 1     |            |                        |     |     |         |                                                        |     |             | ≈2.9,x˙  | <0[71]).Introducing |            |          |       |
|       | x˙ = | (−x   | + f (x )), |                        |     |     | (40)    | normaltoseizureregime(x                                |     |             | 3        | 3                   |            |          |       |
|       | 5 τ  | 5     | 2 4        |                        |     |     |         |                                                        |     |             |          |                     |            |          |       |
|       |      | 2     |            |                        |     |     |         | linear additive                                        |     | process     | noise to | the model           | (40)       | promotes | a     |
|       |      |       |            |                        |     |     |         | larger exploration                                     |     | of system’s |          | state space,        | uncovering |          | other |
| where | (r   | ,r ,I | ,I ,γ)=    | (−1.6,1,3.1,0.42,0.01) |     |     | are the |                                                        |     |             |          |                     |            |          |       |
|       |      | 1 2 1 | 2          |                        |     |     |         |                                                        |     |             |          |                     |            |          |       |
system parameters, (τ ,τ )= (2857,10) are the timescale functionally unobservable singularities in the normal region
|     |     |     | 0   | 2   |     |     |     |               |           |     |          |             |         |          |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --------- | --- | -------- | ----------- | ------- | -------- | --- |
|     |     |     |     |     |     |     |     | [Fig. 10(c)], | including |     | a few in | the seizure | region. | Nonethe- |     |
constants,andthecouplingfunctionsaregivenby
|     |     |     |     |     |     |     |     | less, the | analysis | remains | qualitatively |     | similar | between | the |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | -------- | ------- | ------------- | --- | ------- | ------- | --- |
(cid:2)
|     |     |       | t        |     |       |        |     | deterministicandstochasticsystems:bothshowconsiderably |     |     |     |     |     |     |     |
| --- | --- | ----- | -------- | --- | ----- | ------ | --- | ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- |
|     |     | )=    | exp(−γ(t |     | −τ))x | (τ)dτ, |     |                                                        |     |     |     |     |     |     |     |
|     |     | g(x 1 |          |     |       | 1      |     | largervaluesofκinthenormalregioncomparedtotheseizure   |     |     |     |     |     |     |     |
t0
(cid:21) region [see also Fig. 12(b)]. Consequently, high errors are
|     |     |     | x3−3x2, |     |     |     | <0, |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
,x )= x 1 expected in the reconstruction of the permittivity variable
|     | f   | (x  | 1 −0.6(x | 1 −4)2)x |     | ,   | (cid:3)0, |     |     |     |     |     |     |     |     |
| --- | --- | --- | -------- | -------- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 1   | 1 4 | (x       |          |     | x   |           |     |     |     |     |     |     |     |     |
4 3 1 1 from the measured signal y(t) during the normal regime of
(cid:21)
|     |     |      | 0,  |         | <−0.25,       |     |      | theEpileptor. |     |     |     |     |     |     |     |
| --- | --- | ---- | --- | ------- | ------------- | --- | ---- | ------------- | --- | --- | --- | --- | --- | --- | --- |
|     |     | )=   |     |         | x 4           |     |      |               |     |     |     |     |     |     |     |
|     |     | f (x |     | +0.25), | (cid:3)−0.25. |     | (41) |               |     |     |     |     |     |     |     |
|     |     | 2 4  | 6(x |         | x             |     |      |               |     |     |     |     |     |     |     |
|     |     |      | 4   |         | 4             |     |      |               |     |     |     |     |     |     |     |
B. Early-warningsignalsandobservability
|     | This model | consists | of  | three | subsystems | with | different |     |     |     |     |     |     |     |     |
| --- | ---------- | -------- | --- | ----- | ---------- | ---- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
timescales:(x ,x )governsthesystem’soscillatorybehavior, At first, large coefficients of functional observability in
1 2
(x ,x ) introduces the spikes and wave components typical the Epileptor’s normal region indicate that reconstructing
4 5
in seizure-like events, and x 3 represents a slow permittivity the slow permittivity variable from EEG data is particularly
variablethatdetermineshowclosethesystemistotheseizure challenging.However,ouranalysisestablishedaninteresting
043195-10

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
S N
(a)
4
3
2
1
0
-1
-2
-3
0 2000 4000 6000 8000 10000
(b) (c)
4.2 4
S S
N N
4
3.8
3.8
3.6
3.6
3.4
107
3.4
3.2
3.2 105
3
3
103
2.8
2.8 2
1 00 101
0
-1 -2 -1 0 1 2 -2 -2 -1 0 1 2
FIG.10. Functional observability of the Epileptor model. (a) Time series of the measured signal y(t) (modeling EEG data) and the
functionalz(t)(slowpermittivityvariable)forthedeterministicmodel.[(b),(c)]Coefficientsoffunctionalobservabilitycomputedoverthe
state space of the Epileptor’s attractor, considering (b) deterministic and (c) stochastic representations of the Epileptor. Red arrows point
highlyfunctionallyunobservablestatesintheattractor.Transitionsfromseizure(S)tonormal(N)regimeintheEpileptorareindicatedinthe
plots.Simulationsarepresentedfor (T,T ,dt)=(104,0,0.01)andx(0)=[0 −530 0]T.Forthestochasticmodel,themodel(40)was
trans
numericallyintegratedusingEuler-MaruyamamethodwhereadditiveprocessnoisesN(0,0.01)andN(0,0.1)wereintroducedtosubsystems
(x ,x )and(x ,x ),respectively.
1 2 4 5
relationbetweentheEpileptor’sobservabilityandtopological intoasmalllow-dimensionalneighborhoodduetothelossof
features:normal(seizure)regionsoftheattractorcorrespond diffeomorphismbetweentheembeddingspaceandtheorigi-
toregionswithlarge(small)coefficientsoffunctionalobserv- nalstatespace[15].ThisphenomenonisillustratedinFig.11
ability.Thisrelationcanbeexploredtodevelopearly-warning for the embedded attractors of different dynamical systems
indicators of seizure-like events in simulated and empirical with poorly observable regions as well as real-world data.
data. Suchlocaltopologicalfeaturecanbeassessedbymonitoring
Typicalearly-warningsignalsofcriticaltransitionsstudied the smallest singular value σ computed from an embedded
de
in the literature, such as variance and autocorrelation, are timeserieswithembeddingdimensiond (seeAppendixBfor
e
computedfromtime-seriesdata[72].Evaluatingthesystem’s details).Asσ →0,theeffectivedimensionoftheembedded
de
observability, on the other hand, requires prior knowledge timeseriesdrops,implyingthatthediffeomorphismbetween
of the system’s equations (1), often absent for real-world the embedded and original attractors is not locally preserved
systems. Theory states that unobservable regions in the state (and, therefore, the system is locally unobservable). In what
spaceareassociatedtothelossofdimensionoftheobservable follows, we apply the coefficient σ , hereby referred to as
de
space [i.e., condition (18) does not hold]. As a consequence, “time-series-basedsingularvaluedecomposition”(tSVD),as
closertounobservableregions,embeddedtrajectoriessqueeze aproxymeasureofthesystem’sobservabilitycomputedfrom
043195-11

| ARTHURN.MONTANARIetal. |     |     |     |     |                    | PHYSICALREVIEWRESEARCH4,043195(2022) |           |             |             |          |                  |           |
| ---------------------- | --- | --- | --- | --- | ------------------ | ------------------------------------ | --------- | ----------- | ----------- | -------- | ---------------- | --------- |
|                        |     |     |     |     | human intracranial |                                      | EEG       | data        | (public     | data     | available        | at [73];  |
|                        |     |     |     |     | sampling           | protocols                            | and       | preliminary |             | analysis | are              | described |
|                        |     |     |     |     | in [68]).          | Further                              | computing | the         | tSVD        | in human |                  | EEG data  |
|                        |     |     |     |     | provides           | interesting                          | results   | as          | illustrated | for      | a representative |           |
|                        |     |     |     |     | patient in         | Fig.                                 | 13: The   | seizure     | onset       | is often | preceded         | by        |
|                        |     |     |     |     | a decrease         | of σ                                 | followed  | by          | a sharp     | increase | close            | to the    |
de
|     |     |     |     |     | critical transition, |                 | a characteristic |           | that         | may           | be explored | for        |
| --- | --- | --- | --- | --- | -------------------- | --------------- | ---------------- | --------- | ------------ | ------------- | ----------- | ---------- |
|     |     |     |     |     | real-time            | monitoring      | and              | detection |              | of seizure    | events.     | The        |
|     |     |     |     |     | same pattern         | was             | observed         | for       | all patients |               | in the      | considered |
|     |     |     |     |     | dataset, although    |                 | a thorough       |           | statistical  | investigation |             | of the     |
|     |     |     |     |     | tSVD as              | a early-warning |                  | signal    | of seizure   |               | events      | (and other |
criticaltransitionsincomplexsystems)isleftforfuturework.
|     |     |     |     |     |     |     | VI. | DISCUSSION |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- |
Theestablishedrelationbetweenobservabilityandembed-
dingtheoriesopensanewresearchdirectionofspecialinterest
|     |     |     |     |     | to (nonlinear) | time-series    |     | analysis.          | Our | theory | formally   | de-   |
| --- | --- | --- | --- | --- | -------------- | -------------- | --- | ------------------ | --- | ------ | ---------- | ----- |
|     |     |     |     |     | termines       | the conditions |     | for reconstructing |     |        | the system | state |
FIG.11. Embedded attractors of different dynamical systems. fromtime-seriesdata,oftenlow-dimensionalorunivariate.In
| Differential embedding | coordinates | of the (a) Cord | system | and |     |     |     |     |     |     |     |     |
| ---------------------- | ----------- | --------------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
fact,measuringeveryrelevantstatevariableisinpracticecon-
| (b) Rössler system. | Time-delay embedding | coordinates |     | of the |          |             |             |     |                |     |        |        |
| ------------------- | -------------------- | ----------- | --- | ------ | -------- | ----------- | ----------- | --- | -------------- | --- | ------ | ------ |
|                     |                      |             |     |        | strained | by physical | limitations |     | or operational |     | costs. | Hence, |
(c)Epileptormodeland(d)humanEEGdata.Unobservableregions indirect estimation of unmeasured variables is required for
insubplots(a)–(c)arepointedoutbyarrows. the observation of physical, biological, ecological, and other
complexdynamicalsystems.
|     |     |     |     |     | For applications, |     | which | require | reconstructing |     |     | only a few |
| --- | --- | --- | --- | --- | ----------------- | --- | ----- | ------- | -------------- | --- | --- | ---------- |
time-seriesdata,which,asweshownext,hasahighcorrela- key state variables or lower-dimensional subspaces, we for-
tionwiththecoefficientsofobservability[Fig.12(d)]. malize the notion of functional observability for nonlinear
Figures 12(a)–12(c) shows the coefficient of functional systems. Our results can provide a priori knowledge of the
observability and the tSVD for a given time series y(t). For reconstructionlimitationsandembeddingfeatures,depending
the deterministic model, κ and σ are anticorrelated: as κ on the available time-series data. We show that, even if a
de
increases (decreases) during normal (seizure) regimes of the systemisnotcompletelyobservable(reconstructible),itmay
Epileptor,thetSVDdecreases(increases).Theanticorrelation stillbefunctionallyobservablewithrespecttothevariablesor
is confirmed by a Pearson’s correlation index of ρ =−0.96 subspace of interest. This provides useful insights about the
between both coefficients in logarithmic scale [Fig. 12(d), dynamicalsystem’spropertiesandcanbeusedtoguideexper-
top].Asexpected,whentheEpileptorswitchestothenormal imentaldesignanddata-processingmethodsaccordingtothe
region, which is poorly functionally observable (κ >104), investigatedhypothesesandavailablemeasurementprocesses.
|     | σ   |     | (σ ≈10−16), |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the smallest singular value de tends to zero de In the context of systems biology, observing system dy-
implying an effective loss of dimension of the embedded namicsisoftenhamperedbytechnicallimitationsthatprevent
timeseries.Forthestochasticmodel,thebroaderstate-space the simultaneous measurement of multiple biophysical vari-
exploration of this system yields a higher variation of κ and ables (e.g., multiple ion channels in single neurons). By
| σ .Nevertheless,thesameanticorrelationbetweenκ |     |     |     | andσ |     |     |     |     |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
de de identifyingconditionsforaccurateinferenceofvariablesfrom
canbeobservedbysmoothingthecoefficientsoveramoving time-seriesdata,thepresentedfunctionalobservabilityanaly-
average window. On average, κ (σ ) increases (decreases) siscanthusguideexperimentaldesign.Consider,forexample,
de
during the normal regime of the Epileptor, yielding a Pear- the HR neuron model investigated in Sec. IVC. The fast
| son’scorrelationindexofρ | =−0.82[Fig.12(d),bottom]. |     |     |     |          |         |         |      |            |         |             |     |
| ------------------------ | ------------------------- | --- | --- | --- | -------- | ------- | ------- | ---- | ---------- | ------- | ----------- | --- |
|                          |                           |     |     |     | recovery | current | and the | slow | adaptation | current | represented |     |
The behavior of the tSVD measure is remarkably aligned by the system’s state variables are related to transport rates
withthatoftypicalearly-warningsignalsusedtodetectcriti- offast(e.g.,sodiumandpotassium)andslow(e.g.,calcium)
caltransitionsfromtime-seriesdata[74],includingthosefor ionchannels,respectively[66].Ouranalysisrevealsstructural
seizurewarningfromEEGdata[75].Indeed,thereisasharp limitations in the HR neuron model that prevent an accurate
increase of the tSVD close to the dynamical transition from inferenceofcalciumfluxfrommeasuresofsodium/potassium
normal to seizure state [Fig. 12(c)]. This may be attributed fluxes. The opposite, instead, seems feasible, given that the
to the Epileptor’s unobservability at the saddle-node bifur- system is completely observable everywhere when inferring
cation point, as pinpointed in Sec. VA. Figure 11(c) shows sodium/potassiumfluxfrommeasuresofcalciumflux.
thattheembeddedtrajectoriessqueezetosingularitypointat Likewise, in a biomedical context, evaluating the func-
the unobservable (bifurcation) point—a feature that can be tional observability of the Epileptor model shows that
furtherexploredforearly-warningdetectionofseizureevents. reconstructing the slow permittivity variable from EEG data
This topological characteristic of the embedded attractor is (y=x +x ) is complicated by the system’s poor observ-
|     |     |     |     |     | 1   | 4   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
presentnotonlyintheEpileptormodelbutalsoinrealdata,as ability in the attractor’s normal state (Sec. V). Contrariwise,
showninFig.11(d)fortheembeddingspaceconstructedfrom independently measuring the state variables x and x (i.e.,
|     |     |     |     |     |     |     |     |     |     |     | 1   | 4   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
043195-12

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
FIG.12. Observabilityandearly-warningsignalofthedeterministic(left)andstochastic(right)Epileptormodels.(a)Timeseriesofthe
functionalz(t)andthemeasuredsignaly(t).Inthestochasticcase,noisecantriggermoretransitionsforthesametimeinterval.(b)Coefficient
of functional observability κ as a function of time. (c) tSVD σ as a function of time, computed over a moving time-series window with
de
=5sandembeddingparameters(d ,τ)=(5,0.1s).Orangecurvesshowthesmoothedcoefficientscomputedoveramovingaverage
| lengthN |     |                                              | e   |     |      |     |     |     |     |     |     |
| ------- | --- | -------------------------------------------- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
|         |     | =150s,sampledevery30s.(d)Correlationbetweenκ |     |     | andσ |     |     |     |     |     |     |
windowwithlengthN forthedeterministic(top)andstochastic(bottom)
|     | avg |     |     |     |     | de  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
system.
y=[x x ]T) yields well-conditioned coefficients of observ- Inadditiontoapplications,theproposedtheoryopensnew
1 4
theoreticalresearchdirectionsformanydisciplines.First,the
| ability throughout | the | entire attractor. | This suggests | that |     |     |     |     |     |     |     |
| ------------------ | --- | ----------------- | ------------- | ---- | --- | --- | --- | --- | --- | --- | --- |
applying data preprocessing methods in EEG time series to Cord and HR neuron examples show interesting links be-
decouple the oscillatory behavior (modeled by x ) from the tweenthefunctionalobservabilityofasystemanditsintrinsic
1
timescales.Inbothcases,highreconstructionerrorsstemfrom
| spikes and | wave components | (modeled | by x 4 ) may | lead to |     |     |     |     |     |     |     |
| ---------- | --------------- | -------- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |
betterperformanceinreconstructingthepermittivityvariable estimating slow variables from measures of fast variables.
forearly-warningofseizures. Future works can formally explore this interesting relation,
|     |     |     |     |     | complementing | the    | analysis      | for | linear        | systems | [76], by ex- |
| --- | --- | --- | --- | --- | ------------- | ------ | ------------- | --- | ------------- | ------- | ------------ |
|     |     |     |     |     | tending the   | notion | of functional |     | observability | to      | (nonlinear)  |
differential-algebraicsystemsofform
|     |     |     |     |     |                |           |     | =          | ,x ), |             |          |
| --- | --- | --- | --- | --- | -------------- | --------- | --- | ---------- | ----- | ----------- | -------- |
|     |     |     |     |     |                |           | x˙  | f (x       |       |             |          |
|     |     |     |     |     |                |           | 1   | 1          | 1 2   |             | (42)     |
|     |     |     |     |     |                |           | 0=  | f (x       | ,x ), |             |          |
|     |     |     |     |     |                |           |     | 2 1        | 2     |             |          |
|     |     |     |     |     | where a strong | timescale |     | separation |       | arises from | a quasi- |
≈0).
|     |     |     |     |     | steady-stateassumption(x˙ |              |                | 2            |               |               |               |
| --- | --- | --- | --- | --- | ------------------------- | ------------ | -------------- | ------------ | ------------- | ------------- | ------------- |
|     |     |     |     |     | Second,                   | our analysis |                | of the       | Epileptor     | model         | shows a po-   |
|     |     |     |     |     | tential relation          | between      |                | the system’s |               | observability | and its       |
|     |     |     |     |     | bifurcation               | points.      | Whether        | the          | loss of       | observability | close to      |
|     |     |     |     |     | critical transitions      |              | is a universal |              | behavior      | or a          | particularity |
|     |     |     |     |     | of the Epileptor          |              | remains        | to be        | investigated. | In            | ecological    |
|     |     |     |     |     | networks, time-series     |              | data           | of variables |               | that make     | the system    |
completelyobservableoftenleadtoearlierwarningofcritical
transitions[32].Ourtime-series-basedcoefficienttSVD,aside
|     |     |     |     |     | from indirectly | quantifying |     | observability, |     | may | also capture |
| --- | --- | --- | --- | --- | --------------- | ----------- | --- | -------------- | --- | --- | ------------ |
featuresrelatedtothecentrallimittheorem[77](that,closeto
FIG.13. Early warning of seizure events in human intracranial bifurcationpoints,dynamicalsystemscanbelocallyreduced
|                |                  |                   |               |             | to low-dimensional                                      |     | normal | forms). | However, | it  | is still to be |
| -------------- | ---------------- | ----------------- | ------------- | ----------- | ------------------------------------------------------- | --- | ------ | ------- | -------- | --- | -------------- |
| EEG data.      | (a) Intracranial | EEG data (channel | 2) of patient | 10 in       |                                                         |     |        |         |          |     |                |
|                |                  | σ                 |               |             | investigatedwhetherourframeworkonlyappliestotransitions |     |        |         |          |     |                |
| database [73]. | (b) tSVD         | de computed       | over a moving | time-series |                                                         |     |        |         |          |     |                |
,τ,N)=(5,0.05s,1s).Seizureonset
windowwithparameters (d induced by local bifurcations, or it can be extended to other
e
(informedbyexpertopinion)ismarkedbythedashedline. typeslikeboundarycrisisinvolvingchaoticattractors[78,79].
043195-13

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
The potential use of tSVD for early-warning detection of By induction, successively taking the gradient on both
criticaltransitionsincomplexsystems,similartoothersignals sidesyields
likeincreasingvarianceandautocorrelation[74,80],maylead
(cid:22)s+1
topromisingtheoreticaldevelopmentsandapplications. ∇L1g(x)= L ∇Lih(x),
Third,ourtheoryfostersdata-drivenmethodsfortheauto- f i1 f
matedconstructionoftheembeddingspace,anditsmap(cid:2)to
i=1
.
theoriginalsystem’sattractor,inapplicationswhereanalytical . . (A3)
analysis of the model is untractable (e.g., due to unknown
parameters or high dimensionality). This would thus extend (cid:22)s+μ
previous works on automated embedding construction [81] ∇Lμ f g(x)= L iμ ∇Li f h(x),
and full system identification from embedding coordinates
i=μ
[82]. Although our application examples focus on univariate
forsomematricesL ∈Rr×q,i=1,...,sand j =1,...,μ.
measurements and functionals, the theory is formalized for ij
multivariatecases(q,r (cid:3)1)andcanbedirectlyappliedtode- From Definition 2,
∇Ls+jh(x)
is a linear combination of
f
terminetheexistenceandconditioningofsuchmap,assessing {∇L0h(x),...,∇Lsh(x)}.Therefore,equations(A3)canbe
f f
howgoodthereconstructionisexpectedtobe(locally). expressedas
Finally, for the study of high-dimensional problems, our
(cid:22)s
results call for extensions based on graph-theoretical con- ∇Ljg(x)= L ∇Lih(x), (A4)
ditions [31,37,52] or network motifs [35]. In fact, as the f ij f
i=0
computation of Lie derivatives is particularly demanding for
whichimpliesthatcondition(16)issatisfied. (cid:2)
high-dimensional systems, scalable strategies have yet to be
developedtoinvestigatethefunctionalobservabilityoflarge-
scalenonlinearnetworks. APPENDIXB: COEFFICIENTSOFOBSERVABILITY
FROMTIME-SERIESDATA
ACKNOWLEDGMENTS The coefficients of observability (30) can be indirectly
inferred from time-series data by exploring the topolog-
The authors thank Dr. Cristina Donato for useful in-
ical features associated with unobservable regions in the
sights on seizure onset. L.F. acknowledges support from
embedded state space. Let Y(t)∈RN be the recorded
Brazil’s Fundação de Amparo à Pesquisa do Estado de
time-series data, for time instants t ∈[0,N], and X =
Minas Gerais (Grant No. APQ-00781-21) and Conselho Na-
cional de Desenvolvimento Científico e Tecnológico (Grant
[Y(t)Y(t −τ) ... Y(t −(d
e
−1)τ)]∈RN×de be the corre-
No. 409487/2021-0). D.P. is supported by the Luxembourg sponding time-delay embedding for some embedding di-
mension d and delay τ. Methods based on singular value
National Research Fund (Grant No. PRIDE DTU CriTiCS e
decomposition of embedded time-series data were shown to
10907093).
indirectly quantify the system’s local observability, by mea-
suringthegeometricalcomplexityaroundsomeneighborhood
APPENDIXA: PROOFOFTHEOREM2
of the embedded attractor to identify singularities in the em-
Proof.Givensufficientlysmoothfunctions f(x)andh(x), beddedtrajectories[23,83].
weshowthatcondition(16)holdsifandonlyifcondition(18) Here,weindirectlymeasurethesystem’sobservabilityby
hol
S
d
u
s.
fficiency.Ifcondition(16)holds,thenthereexistssome
m
the
on
s
i
i
t
n
o
g
ri
u
n
l
g
ar
th
va
e
lu
sm
e
a
d
l
e
l
c
e
o
st
m
s
p
in
o
g
si
u
ti
l
o
ar
n
v
X
al
=
ue
U
σ
(cid:12)
de
V
co
T
r
.
r
N
es
o
p
t
o
e
n
t
d
h
i
a
n
t
g
th
to
e
matricesL i ∈Rr×q,i=1,...,s,suchthat subindex d e corresponds to the embedding dimension. The
coefficientσ isaddressedastSVDthroughoutthepaper.To
∇L0g(x)= (cid:22)s L∇Lih(x). (A1) comparethe d l e ocalcoefficientoffunctionalobservabilityκ(t)
f i f atsometimeinstantt tothetSVDσ (t)(Fig.12),σ (t)must
i=0 de de
belocallycomputedusingashorttime-serieswindowcloseto
T N h e u ce s s , s c i o ty n . d I i f ti c o o n n ( d 1 i 8 ti ) o h n o ( l 1 d 8 s ) g i i s ve s n at t i h sfi at e L d, 0 f t g h ( e x n ) r = ela g t ( i x o ) n . (A1) t p h u e te ti d m u e s i i n n s g ta t n h t e t e . m In b t e h d is di p n a g pe o r f ,w a e m c o o v n i s n i g de t r im th e a - t s σ er d i e e ( s t) w is in c d o o m w -
holds.Right-multiplying(A1)by f(x)yields of length N: {X(t −N),...,X(t)}. Since numerical results
(cid:22)s mayshowhighvariability,wecanalsouseasecondmoving
L1g(x)= LLi+1h(x). (A2) averagewindowoflengthN tosmooththecomputedtSVD.
f i f avg
i=0
[1] T. Sauer, J. A. Yorke, and M. Casdagli, Embedology, J. Stat. [3] J. Lekscha and R. V. Donner, Phase space reconstruction for
Phys.65,579(1991). non-uniformly sampled noisy time series, Chaos 28, 085702
[2] N. Marwan, J. F. Donges, Y. Zou, R. V. Donner, and (2018).
J. Kurths, Complex network approach for recurrence [4] U.BhatandS.B.Munch,Recurrentneuralnetworksforpar-
analysis of time series, Phys. Lett. A 373, 4246 tially observed dynamical systems, Phys. Rev. E 105, 044205
(2009). (2022).
043195-14

FUNCTIONALOBSERVABILITYANDSUBSPACE … PHYSICALREVIEWRESEARCH4,043195(2022)
[5] M. B. Kennel and S. Isabelle, Method to distinguish possible [26] A. Haber, F. Molnar, and A. E. Motter, State observation and
chaosfromcolorednoiseandtodetermineembeddingparame- sensor selection for nonlinear networks, IEEE Trans. Control
ters,Phys.Rev.A46,3111(1992). Netw.Syst.5,694(2018).
[6] N. Marwan, M. Carmen Romano, M. Thiel, and J. Kurths, [27] J. Guan, T. Berry, and T. Sauer, Limits on reconstruction of
Recurrence plots for the analysis of complex systems, Phys. dynamicalnetworks,Phys.Rev.E98,022318(2018).
Rep.438,237(2007). [28] A. N. Montanari and L. A. Aguirre, Particle filtering of dy-
[7] G.Sugihara,R.May,H.Ye,C.H.Hsieh,E.Deyle,M.Fogarty, namicalnetworks:Highlightingobservabilityissues,Chaos29,
and S. Munch, Detecting causality in complex ecosystems, 033118(2019).
Science338,496(2012). [29] F.Su,J.Wang,H.Li,B.Deng,H.Yu,andC.Liu,Analysisand
[8] A. Groth and M. Ghil, Synchronization of world economic applicationofneuronalnetworkcontrollabilityandobservabil-
activity,Chaos27,127002(2017). ity,Chaos27,023103(2017).
[9] R.d.A.Araújo,N.Nedjah,A.L.Oliveira,andS.R.L.Meira,A [30] L.A.Aguirre,L.L.Portes,andC.Letellier,Observabilityand
deepincreasing–decreasing-linearneuralnetworkforfinancial synchronizationofneuronmodels,Chaos27,103103(2017).
timeseriesprediction,Neurocomputing347,59(2019). [31] Y.-Y. Liu, J.-J. Slotine, and A.-L. Barabási, Observability of
[10] M. Gidea, D. Goldsmith, Y. Katz, P. Roldan, and Y. Shmalo, complexsystems,Proc.Natl.Acad.Sci.USA110,2460(2013).
Topologicalrecognitionofcriticaltransitionsintimeseriesof [32] A. Aparicio, J. X. Velasco-Hernández, C. H. Moog, Y. Y.
cryptocurrencies,PhysicaA548,123843(2020). Liu,andM.T.Angulo,Structure-basedidentificationofsensor
[11] N. C. Carvalho, L. L. Portes, A. Beda, L. M. Tallarico, species for anticipating critical transitions, Proc. Natl. Acad.
and L. A. Aguirre, Recurrence plots for the assessment of Sci.USA118,e2104732118(2021).
patient-ventilator interactions quality during invasive mechan- [33] F. Pasqualetti, S. Zampieri, and F. Bullo, Controllability, lim-
icalventilation,Chaos28,085707(2018). itations and algorithms for complex networks, IEEE Trans.
[12] P. A. Pérez-Toro, J. C. Vásquez-Correa, T. Arias-Vergara, E. ControlNetw.Syst.1,40(2013).
Nöth, and J. R. Orozco-Arroyave, Nonlinear dynamics and [34] J.SunandA.E.Motter,ControllabilityTransitionandNonlo-
Poincarésectionstomodelgaitimpairmentsindifferentstages calityinNetworkControl,Phys.Rev.Lett.110,208701(2013).
ofParkinson’sdisease,NonlinearDyn.100,3253(2020). [35] A. J. Whalen, S. N. Brennan, T. D. Sauer, and S. J. Schiff,
[13] J. Lekscha and R. V. Donner, Detecting dynamical anomalies ObservabilityandControllabilityofNonlinearNetworks:The
in time series fromdifferent palaeoclimate proxy archives us- RoleofSymmetry,Phys.Rev.X5,011005(2015).
ingwindowedrecurrencenetworkanalysis,NonlinearProcess. [36] C.Letellier,I.Sendiña-Nadal,andL.A.Aguirre,Anonlinear
Geophys.27,261(2020). graph-basedtheoryfordynamicalnetworkobservability,Phys.
[14] Z.K.Gao,X.W.Zhang,N.D.Jin,R.V.Donner,N.Marwan, Rev.E98,020303(R)(2018).
and J. Kurths, Recurrence networks from multivariate signals [37] M. T. Angulo, A. Aparicio, and C. H. Moog, Structural ac-
foruncoveringdynamictransitionsofhorizontaloil-waterstrat- cessibilityandstructuralobservabilityofnonlinearnetworked
ifiedflows,Europhys.Lett.103,50004(2013). systems,IEEETrans.Netw.Sci.Eng.7,1656(2020).
[15] C.Letellier,L.A.Aguirre,andJ.Maquet,Relationbetweenob- [38] A. N. Montanari and L.A. Aguirre, Observability of network
servabilityanddifferentialembeddingsfornonlineardynamics, systems:Acriticalreviewofrecentresults,J.ControlAutom.
Phys.Rev.E71,066213(2005). Electr.Syst.31,1348(2020).
[16] L.A.AguirreandC.Letellier,Observabilityofmultivariatedif- [39] M.G.Rosenblum,A.S.Pikovsky,andJ.Kurths,FromPhase
ferentialembeddings,J.Phys.A:Math.Gen.38,6311(2005). toLagSynchronization inCoupledChaotic Oscillators,Phys.
[17] R. Kalman, On the general theory of control systems, IEEE Rev.Lett.78,4193(1997).
Trans.Automat.Contr.4,110(1959). [40] L.Freitas,L.A.B.Torres,andL.A.Aguirre,Phasedefinition
[18] G. Luenberger, Observers for multivariable systems, IEEE toassesssynchronizationqualityofnonlinearoscillators,Phys.
Trans.Automat.Contr.11,190(1966). Rev.E97,052202(2018).
[19] R.E.Kalman,Anewapproachtolinearfilteringandprediction [41] J.Oh,E.Reischmann,andJ.A.Rial,Polarsynchronizationand
problems,Trans.ASME–J.BasicEng.82,35(1960). thesynchronizedclimatichistoryofGreenlandandAntarctica,
[20] R. Hermann and A. J. Krener, Nonlinear Controllability and Quat.Sci.Rev.83,129(2014).
Observability,IEEETrans.Automat.Contr.22,728(1977). [42] D.Smug,P.Ashwin,andD.Sornette,Predictingfinancialmar-
[21] L. M. Pecora and T. L. Carroll, Synchronization in Chaotic ketcrashesusingghostsingularities,PLoSOne13,e0195265
Systems,Phys.Rev.Lett.64,821(1990). (2018).
[22] C.LetellierandL.A.Aguirre,Investigatingnonlineardynamics [43] W. Youn, M. B. Rhudy, A. Cho, and H. Myung, Fuzzy adap-
fromtimeseries:Theinfluenceofsymmetriesandthechoiceof tive attitude estimation for a fixed-wing UAV with a virtual
observables,Chaos12,549(2002). SSA sensor during a GPS outage, IEEE Sens. J. 20, 1456
[23] L.L.PortesandL.A.Aguirre,Enhancingmultivariatesingular (2020).
spectrum analysis for phase synchronization: The role of ob- [44] T. Quail, A. Shrier, and L. Glass, Predicting the onset of
servability,Chaos26,093112(2016). period-doubling bifurcations in noisy cardiac systems, Proc.
[24] T. L. Carroll, Testing dynamical system variables for recon- Natl.Acad.Sci.USA112,9358(2015).
struction,Chaos28,103117(2018). [45] V.K.Jirsa,W.C.Stacey,P.P.Quilichini,A.I.Ivanov,andC.
[25] L. L. Portes, A. N. Montanari, D. C. Correa, M. Small, and Bernard, On the nature of seizure dynamics, Brain 137, 2210
L.A.Aguirre,Thereliabilityofrecurrencenetworkanalysisis (2014).
influencedbytheobservabilitypropertiesoftherecordedtime [46] T. L. Fernando, H. M. Trinh, and L. Jennings, Func-
series,Chaos29,083101(2019). tional observability and the design of minimum order linear
043195-15

ARTHURN.MONTANARIetal. PHYSICALREVIEWRESEARCH4,043195(2022)
functional observers, IEEE Trans. Auto. Control 55, 1268 [68] M. J. Cook, T. J. O’Brien, S. F. Berkovic, M. Murphy,
(2010). A. Morokoff, G. Fabinyi, W. D’Souza, R. Yerra, J. Archer,
[47] L. S. Jennings, T. L. Fernando, and H. M. Trinh, Existence L. Litewka et al., Prediction of seizure likelihood with a
conditionsforfunctionalobservabilityfromaneigenspaceper- long-term, implanted seizure advisory system in patients with
spective,IEEETran.Auto.Control56,2957(2011). drug-resistantepilepsy:Afirst-in-manstudy,LancetNeuro.12,
[48] M.Darouach,Existenceanddesignoffunctionalobserversfor 563(2013).
linearsystems,IEEETrans.Auto.Control45,940(2000). [69] L. Kuhlmann, P. Karoly, D. R. Freestone, B. H. Brinkmann,
[49] T. Hieu and F. Tyrone, Functional Observers for Dynamical A.Temko,A.Barachant,F.Li,G.TitericzJr,B.W.Lang,D.
Systems(Springer,Berlin,2012). Lavery et al., Epilepsyecosystem.org: Crowd-sourcing repro-
[50] H.H.Alhelou,M.E.H.Golshan,andN.D.Hatziargyriou,A ducible seizure prediction with long-term human intracranial
decentralized functional observer based optimal LFC consid- EEG,Brain141,2619(2018).
ering unknown inputs, uncertainties, and cyber-attacks, IEEE [70] Y. Yuan, Y. Li, and D. P. Mandic, Comparison analysis of
Trans.PowerSyst.34,4408(2019). embeddingdimensionbetweennormalandepilepticEEGtime
[51] K.Emami,T.Fernando,B.Nener,H.Trinh,andY.Zhang,A series,J.Physiol.Sci.58,239(2008).
functionalobserverbasedfaultdetectiontechniquefordynam- [71] K. El Houssaini, C. Bernard, and V. K. Jirsa, The epilep-
icalsystems,J.FranklinInst.352,2113(2015). tor model: A systematic mathematical analysis linked to the
[52] A. N. Montanari, C. Duan, L. A. Aguirre, and A. E. Motter, dynamics of seizures, refractory status epilepticus, and depo-
Functional observability and target state estimation in large- larizationblock,eNeuro7,ENEURO.0485-18.2019(2020).
scalenetworks,Proc.Natl.Acad.Sci.USA119,e2113750119 [72] M. Scheffer, J. Bascompte, W. A. Brock, V. Brovkin, S. R.
(2021). Carpenter, V. Dakos, H. Held, E. H. Van Nes, M. Rietkerk,
[53] M.Vidyasagar,NonlinearSystemsAnalysis,2nded.(Prentice andG.Sugihara,Early-warningsignalsforcriticaltransitions,
Hall,EnglewoodCliffs,NJ,1978). Nature(London)461,53(2009).
[54] M. Anguelova, Nonlinear Observability and Identifiability: [73] P.Karoly,M.Cook,L.Kuhlmann,D.Freestone,D.Grayden,
General Theory and a Case Study of a Kinetic Model for S. E.Nurse,A.Lai,D.Payne,W.D’Souza,U.Seneviratneetal.,
cerevisiae, Ph.D. thesis, Chalmers University of Technology Melbourne NeuroVista Seizure Prediction Trial, University of
andGöteborgUniversity,2004. Melbourne.Dataset(2018),doi:10.26188/5b6a999fa2316.
[55] C.-T.Chen,LinearSystemTheoryandDesign,3rded.(Oxford [74] C. Kuehn, A mathematical framework for critical transi-
UniversityPress,Oxford,1999). tions:Bifurcations,fast–slowsystemsandstochasticdynamics,
[56] L.I.Rudin,S.Osher,andE.Fatemi,Nonlineartotalvariation PhysicaD240,1020(2011).
basednoiseremovalalgorithms,PhysicaD60,259(1992). [75] M.I.Maturana,C.Meisel,K.Dell,P.J.Karoly,W.D’Souza,
[57] R. Chartrand, Numerical differentiation of noisy, nonsmooth D.B.Grayden,A.N.Burkitt,P.Jiruska,J.Kudlacek,J.Hlinka
data,Intl.Sch.Res.Notices2011,164564(2011). etal.,Criticalslowingdownasabiomarkerforseizuresuscep-
[58] F.Takens,Detectingstrangeattractorsinturbulence,inDynam- tibility,Nat.Commun.11,2172(2020).
icalSystemsandTurbulence,editedbyD.RandandL.Young [76] T. Berger, T. Reis, and S. Trenn, Observability of lin-
(Springer,Berlin,1981)pp.366–381. ear differential-algebraic systems: A survey, in Surveys in
[59] J. Stark, D. S. Broomhead, M. E. Davies, and J. Huke, Tak- Differential-Algebraic Equations IV (Springer International
ens embedding theorems for forced and stochastic systems, Publishing,NewYork,2017)pp.161–219.
NonlinearAnal.:TheoryMethodsAppl.30,5303(1997). [77] M.HaragusandG.Iooss,LocalBifurcation,CenterManifolds
[60] F.RotellaandI.Zambettakis,Anoteonfunctionalobservabil- andNormalFormsinInfinte-DimensionalDynamicalSystems
ity,IEEETrans.Auto.Control61,3197(2016). (SpringerScience&BusinessMedia,NewYork,2010).
[61] https://github.com/montanariarthur/NonlinearObservability. [78] A. Tantet, V. Lucarini, and H. A. Dijkstra, Resonances in a
[62] C.LetellierandL.A.Aguirre,Requiredcriteriaforrecognizing chaotic attractor crisis of the Lorenz flow, J. Stat. Phys. 170,
newtypesofchaos:Applicationtothe“cord”attractor,Phys. 584(2018).
Rev.E85,036204(2012). [79] A. Tantet, V. Lucarini, F. Lunkeit, and H. A. Dijkstra, Crisis
[63] L.Freitas,L.L.Portes,L.A.B.Torres,andL.A.Aguirre,Phase ofthechaoticattractorofaclimatemodel:Atransferoperator
coherenceisnotrelatedtotopology,Phys.Rev.E101,032207 approach,Nonlinearity31,2221(2018).
(2020). [80] D. Proverbio, A. N. Montanari, A. Skupin, and J. Gonçalves,
[64] J.L.HindmarshandR.M.Rose,Amodelofneuronalbursting Bufferingvariabilityincellregulationmotifsclosetocriticality,
using three coupled first order differential equations, Proc. R. Phys.Rev.E106,L032402(2022).
Soc.LondonB221,87(1984). [81] A.SadeghzadehandR.Tóth,Improvedembeddingofnonlinear
[65] M.Storace,D.Linaro,andE.DeLange,TheHindmarsh-Rose systems in linear parameter-varying models with polynomial
neuron model: Bifurcation analysis and piecewise-linear ap- dependence,IEEETrans.ControlSyst.Technol.(2022).
proximations,Chaos18,033128(2008). [82] S.L.Brunton,J.L.Proctor,andJ.N.Kutz,Discoveringgov-
[66] H. Gu, Biological experimental observations of an unnoticed erningequationsfromdatabysparseidentificationofnonlinear
chaosassimulatedbytheHindmarsh-Rosemodel,PLoSOne dynamical systems, Proc. Natl. Acad. Sci. USA 113, 3932
8,e81759(2013). (2016).
[67] F. Mormann, R. G. Andrzejak, C. E. Elger, and K. Lehnertz, [83] L.A.AguirreandC.Letellier,Investigatingobservabilityprop-
Seizureprediction:Thelongandwindingroad,Brain130,314 ertiesfromdatainnonlineardynamics,Phys.Rev.E83,066209
(2007). (2011).
043195-16