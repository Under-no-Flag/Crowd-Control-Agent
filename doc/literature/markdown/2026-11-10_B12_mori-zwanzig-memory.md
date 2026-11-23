A PRIORI ESTIMATION OF MEMORY EFFECTS IN COARSE-GRAINED
NONLINEAR SYSTEMS USING THE MORI-ZWANZIG FORMALISM
AyoubGouasmi,EricJ.Parish,KarthikDuraisamy
DepartmentofAerospaceEngineering,UniversityofMichigan,AnnArbor,USA
Abstract
ReducedOrderModels(ROMs)ofcomplex,nonlineardynamicalsystemsoftenrequireclosure,which
istheprocessofrepresentingthecontributionoftheunresolvedphysicsontheresolvedphysics. TheMori-
Zwanzig (M-Z) procedure allows one to write down formally closed evolution equations for the resolved
physics. Intheseequations,theunclosedtermsarerecastasamemoryintegralinvolvingthepasthistoryof
theresolvedvariables,anda“noise”term. WhiletheM-Zproceduredoesnotdirectlyreducethecomplexity
of the original system, these equations can serve as a mathematically consistent starting point to develop
closuresbasedonapproximationsofthememory. Inthisscenario,aprioriknowledgeofthememorykernel,
which is not explicitly known for nonlinear systems, is of paramount importance to assess the validity of
a memory approximation. Unraveling the memory kernel requires the determination of the orthogonal
dynamicswhichisaprojectedhigh-dimensionalpartialdifferentialequationthatisnottractableingeneral.
Amethodtoestimatethememorykernelapriori,usingfull-ordersolutionsnapshots,isproposed. Themain
ideaistosolveapseudoorthogonaldynamicsequation,thathasaconvenientLiouvilleform,insteadofthe
originalone. Thisersatzarisesfromtheassumptionthatthesemi-groupoftheorthogonaldynamicsoperator
is a composition operator, akin to semi-groups of Liouville operators, for one observable. The method is
exact in the linear case where the kernel is known explicitly. Results for under-resolved simulations of
the Burgers and Kuramoto-Sivashinsky equations demonstrate that the proposed technique can accurately
reconstructthetransferofinformationbetweentheresolvedandunresolveddynamicsthroughmemory,and
providevaluableinformationaboutthekernel.
Keywords: Mori-Zwanzigformalism,reduced-ordermodeling,closuremodeling,OrthogonalDynamics
1. Introduction
Complex dynamical systems are typically prohibitively expensive to solve using direct simulation ap-
proaches, insofar as real-world science and engineering applications are concerned. This fact has moti-
vatedthedevelopmentofmanifoldreduced-ordermodeling(ROM)techniquesbasedonProperOrthogonal
Decomposition (POD) [1, 2, 3, 4], Balanced Proper Orthogonal Decomposition (BPOD) [5, 6], balanced
truncation [7, 8], the reduced basis method [9, 10], and Krylov subspaces [11]. In projection-based ROM
ofpartialdifferentialequations,thegoverningequationsareprojectedontoanalternatespaceofsolutions,
in which the state of the system can be represented by an equivalent set of distinct modes. This typically
resultsinasystemofOrdinaryDifferentialEquations(ODE):
d
φ(t)=R(φ(t)) ; φ(0)=x, (1.1)
dt
PreprintsubmittedtoElsevier June6,2022
7102
yaM
9
]AN.htam[
2v77260.1161:viXra

where φ=φ(x,t)∈RN is the vector of modal coefficients. A small subset φˆ =(φ , ···,φ )∈Rm, m(cid:28)
1 m
N, of this system is then evolved in time. The underlying assumption is that, at every time instant, the
essential or dominant dynamics are captured within these m modes. The construction of accurate reduced
models for nonlinear problems is, however, rendered challenging by the interaction between the resolved
and unresolved physics. In many cases, the evolution equation of φˆ involves the discarded modes φ˜ =
(φ , ···,φ )∈RN−m. This contribution has to be modeled, and the process is referred to as closure.
m+1 N
This is an outstanding challenge that reduced-fidelity approaches such as Large Eddy Simulation (LES)
[12,13]mustalsodealwith.
The present work is inspired from the optimal prediction framework developed by the Chorin group
[21,22,23,24]. ThisframeworkisareformulationoftheMori-Zwanzig(M-Z)formalism[15,17]ofnon-
equilibrium statistical mechanics. The M-Z formalism provides a mathematically consistent technique for
the development of reduced-order models for dynamical systems. A key element is the use of projection
operatorsP inphasespace. Functions f(x)oftheinitialstateareprojectedontoasubspaceoffunctionsof
theresolvedpartφˆ(0)=xˆonly. Theformalismconsistsofseparatingthestatevariablesintoaresolvedand
unresolvedset. ThenonlineardynamicalsystemisrecastasaLiouvilleequation;alinearpartialdifferential
equation(PDE)inthespaceoftheinitialconditions. Anexactsystem,knownasthegeneralizedLangevin
equation,canthenbederivedthatdescribestheevolutionoftheresolvedvariablesasafunctionofonlythe
resolved variables. In this setting, the effect of the unresolved modes on the resolved modes appears as a
non-local memory integral and a noise term. The M-Z approach - by itself - does not lead to a reduction
in computational complexity as the evaluation of the memory and noise terms requires the solution of the
orthogonal dynamics equation. The formalism, instead, provides a starting point for the development of
closuremodels.
Itisimportanttoemphasizethat,whilethisworkisinspiredfromtheChorinframework,andtheMori-
Zwanzigformalismbytransitivity,theauthorsareconsideringapplicationstoadifferent,simplerinconcept,
typeofproblem. TheMori-Zwanzigprocedurewasdevelopedinthenon-equilibriumstatisticalmechanics
community, where the goal is to solve for probability density functions and time correlation functions of
non-equilibriumsystems[16]. Originally,theprocedurewaslimitedtoHamiltoniandynamicalsystems. It
wasonlywhenChorinextendedthisresulttogeneraltime-dependentsystems([21], chapter9)thatexten-
sions to non-hamiltonian problems such as the viscous Burgers equation [30], the Kuramoto-Sivashinsky
[31]equationortheEulerequations[29]wereconsidered. Chorin’sframeworkwasdevelopedforoptimal
prediction, that is estimating the solution of nonlinear time-dependent problems such as eq. (1.1) where a
full-order solution is not affordable and the unresolved part x˜of the initial conditions is uncertain. Chorin
andco-workersdevelopedamethodtocomputemeansolutionswithrespecttoinitialprobabilitydistribu-
tions. The present work considers nonlinear, non-Hamiltonian, time-dependent systems where the initial
conditionsarefullyresolved,i.e. φ˜(0)=x˜=0,withnouncertainty.
In optimal prediction, the projection operator is a conditional expectation (P f)(x)=E[f(x)|xˆ]. It can
alsobeapproximatedbyafiniterankprojection. Fortheproblemthatthepresentworkisconcernedwith,
the projector is a simple truncation (P f)(xˆ,x˜)= f(xˆ,0). It has been used in [32, 28]. Although the M-Z
approachisindependentoftheprojector,itsviabilityisdependentuponthewell-posednessoftheorthogo-
naldynamicsequation[27],whichdependsontheprojector. Givon,HaldandKupfermann[27]studiedthe
existence of solutions to the orthogonal dynamics for Hamiltonian systems. They proved the existence of
classical solution for finite-rank projections and the existence of weak solutions for the conditional expec-
tation. Even though the truncation projector can be seen as a limiting case of the conditional expectation,
non-Hamiltoniansystemsareconsideredinthiswork.
Solution techniques for the orthogonal dynamics have been developed for finite-rank projection opera-
2

tors. OneofthemostnotablehasbeendevisedbyChorin[21]. Itinvolvesthedecompositionofthesolution
using a finite-rank orthonormal basis and the evolution in time of a set of Volterra equations for the basis
coefficients. One of the main issues with this approach lies in the high expense associated with the inner
productandthenumberofbasisfunctionsrequiredforthedecompositiontoberepresentative. Twenty-one
basisfunctionswereusedforthe4-unknownHamiltoniansystemstudiedin[21]. FortheBurgersequation,
Bernstein [30] showed that unless the number of resolved modes is very small, a similar approach for the
truncationprojectionoperatorcasewouldnotbecomputationallytractable. Thenumberofbasisfunctions
neededwouldtypicallyescalateforhigher-dimensionalproblems. IntheMolecularDynamicscommunity,
Darve[19]developedadiscreteversionoftheMori-Zwanzigformalismandappliedittocomputetheker-
nel in GLEs of Hamiltonian systems. This methodology was developed for the conditional expectation
projector, and it was shown that the solution to the discrete orthogonal dynamics is the same as that of
the continuous version in the asymptotic limit. He also points out the high computational expense if the
dimensionoftheresolvedspaceislarge.
Atthisjuncture,itisimportanttoemphasizethattheMori-ZwanzigformalismdoesnotleadtoaROM
directly, as it does not address the issue of how to evaluate the outstanding memory term in a tractable
fashion, nor whether it is even possible. A priori knowledge of the memory kernel can help answer these
two questions. This is the primary purpose of this work. A method is developed to numerically estimate
the memory kernel a priori for nonlinear systems. The key idea is to consider an ersatz of the orthogo-
nal dynamics equations that can be solved using the method of characteristics. This ersatz arises from the
assumption that the semi-group generated by the orthogonal dynamics is a composition operator. Further-
more,itwillbeshownthatevaluatingthememorykernelamountstocomputingsensitivitiesofthesolution
totheorthogonaldynamicswithrespecttotheinitialconditionsinadirectionthatisimposedbytheROM
solution.
Theremainderofthispaperwillbeorganizedasfollows: Section2willintroducethetheM-Zformalism.
InSection3,anapproachtoestimatethememorykernelwillbepresented. InSection4,ourprocedurewill
beappliedtotheBrusselator,theViscousBurgersequationandKuramoto-Sivashinsky(K-S).Conclusions
andperspectiveswillbeprovidedinSection5.
2. TheMori-ZwanzigFormalism
2.1. Modelreductionandmemory
Asanintroductoryexample[16],consideralineardynamicalsystem:

d
  φˆ =A11 φˆ + A12 φ˜,
 dt

d φ˜ =A21 φˆ + A22 φ˜, (2.1)
 dt


 φ(0)=x,
withA11∈Rm×m,A12∈Rm×(N−m),A21∈R(N−m)×m andA22∈R(N−m)×(N−m). Tosolvedirectlyforφˆ,one
has to model the ”unclosed” term A12 φ˜ as a function of φˆ only. This can be accomplished by first solving
theequationforφ˜ assumingknowledgeofφˆ:
(cid:90) t
φ˜(t)=eA22tx˜
+
eA22(t−s)A21φˆ(s)ds.
(2.2)
0
3

Byinjectingeq. (2.2)intheclosureterm,oneobtains:
d (cid:90) t
φˆ = A11 φˆ + A12e(t−s)A22 A21φˆ(s)ds + A12eA22tx˜. (2.3)
dt
0
Threedistincttermsfeatureinthisequation: aMarkovianterm,amemoryinvolvingthepasthistoryofthe
resolvedphysicsandatermthatencapsulatestheinfluenceoftheinitialconditions. Inanoptimalprediction
context, the latter term is interpreted as noise produced by the uncertainty in the initial conditions. In our
context,thereisnonoisecontributionbecausetheinitialconditionisfullyresolvedx˜=0. Theclosureterm
isexclusivelymemory. Eq. (2.3)isoftencalledaGeneralizedLangevinequation(GLE).
Ineq. (2.3), thedependency onφ˜ hasbeen removedwithoutintroducing anyapproximation. However,
eq. (2.3) is not a ROM because of the inherent cost. It requires multiple evaluations of the exponential of
a(large)(N−m)×(N−m)matrixmultipliedbya(N−m)×mmatrix. ThecostofevolvingthisROMin
timeshouldbecomparabletothatofcomputingA11 φˆ.
Tomakeeq. (2.3)agenuineROM,thememorytermhastobeapproximated. Indeed,theapproximation
depends on the integrand A12e(t−s)A22A21φˆ(s), which is called the memory kernel. Let’s assume that the
entiresetofeigenvaluesofA22 isstrictlynegative. Thenarelevantassumptiontomakeisthatthememory
hasfinitesupport,i.e. thereexistssomememorylengthτ>0suchthat:
(cid:90) t (cid:90) t
A12e(t−s)A22 A21φˆ(s)ds ≈ A12e(t−s)A22 A21φˆ(s)ds.
0 t−τ
This is highlighted in figure 1 for matrices (A11, A12, A21, A22)=(−0.8,1,1,−1). The initial condi-
tions are (xˆ,x˜)=(1,0). The subgrid term A12φ˜ at time t is equal to the area of the shaded yellow region
A12e(t−s)A22A21φˆ(s) over the elapsed time range s∈[0, t]. In these snapshots, the memory does appear to
be finite. In addition, the decay profile of the kernel, from its most recent (s=t) to its oldest (s=0) con-
tributions, suggest that the subgrid/memory term could be reasonably approximated using the most recent
kernel contribution and a good guess of the memory length τ. In other words, if the kernel has a simple
decayprofile(exponential,forinstance)onecouldconsideraclosuremodeloftheform:
(cid:90) t
A12φ˜(t)= A12e(t−s)A22 A21φˆ(s)ds ≈ A12C(τ)A21φˆ(t),
0
with C(τ) being either a scalar or a (N−m)×(N−m) matrix, depending on the level of sophistication
desired. The memory length τ does not have to be same for all m components of the memory kernel, nor
does it have to be constant throughout the run. If C(τ) is simple enough the evaluation of the memory
approximationcanbemadereasonableenoughforuseasaROMclosuremodel.
It is important to appreciate the fact that the above discussion on developing closure models based on
memorywasstraightforwardonlybecauserewritingeq. (2.1)asaGLE,withalloutstandingtermsexplicitly
known,waspossible. Asonecananticipate,however,fornonlinearsystems,additionalchallengesarise.
AfirstnonlinearODEconsideredinthisworkistheBrusselator [33]:
 d
 φ =A − Bφ − φ + φ2 φ ,
 dt 1 1 1 1 2
(2.4)
d
  φ =Bφ − φ2 φ ,
dt 2 1 1 2
whereφˆ =φ ,φ˜ =φ ,m=1andN=2. AandBareconstants. TheBrusselatorwillserveasatoyproblem
1 2
tofamiliarizethereaderwiththeconceptsandthemethodpresentedinthiswork.
4

(a) t=2s (b) t=6s
(c) t=10s (d) t=16s
Figure 1: Linear system: Snapshots of the memory kernel. ∀s∈[0, t], the contribution of φˆ(s) to the memory att is exactly
A12eA22(t−s)A21φˆ(s). Memoryappearsfinite,andthedecayprofileofthekernelsuggeststhatthememorycanbeapproximated
usingthecontributionofφˆ(t)andameasureofτonly.
It is possible to write a GLE for the evolution of φˆ for nonlinear systems. For instance, it is possible to
rewritethesubgridtermφˆ2 φ˜ intheBrusselatoras:
(cid:90) t
φˆ(t)2 φ˜(t)= K (φˆ(s),t−s)ds+F (x,t),
1 1
0
with F (x,t) dropping if x˜=0. Further details are provided in the next sections. The technique used to
1
obtaintheaboveGLEisbasedonprojectionoperatormethods[14]andwasderivedbyMori[15]and[16]
for non-equilibrium, Hamiltonian systems. Chorin [21] extended it to general dynamical systems. In this
work, important concepts of the M-Z formalism are discussed before presenting the derivation [21, 23] of
theGLEinthegeneralcase.
Contrary to the linear case, very little is known about the memory kernel (contribution of φˆ(t) only)
and the noise (value att =0 only). More details are provided in the following sections. In short, memory
approximations are hard to devise in this case because of the outstanding challenge posed by an auxiliary
orthogonaldynamicsequation. Thegoalofthepresentworkistodevelopanumericalmethodtoestimate
thememorykernelfornonlinearsystems.
5

2.2. Liouvilleequivalence
TheLiouvilleoperatorassociatedwitheq. (1.1)is
N ∂
L = ∑R(x) .
i
∂x
i=1 i
ConsiderthefollowinglinearPDEinphasespace:
∂
u(x,t)=Lu(x,t) ; u(x,0)=g(x), (2.5)
∂t
where g(x) is a function of the initial conditions. Eq. (2.5) is the Liouville equation. Chorin showed that,
foranyregularfunctiong(x),thesolutionsofequations(1.1)and(2.5)satisfy:
u(x,t)=g(φ(x,t)). (2.6)
We refer to this result as the Liouville equivalence. In the case g(x) = x, the solution to the Liouville
equationisthesameasthatofeq. (1.1). TheLiouvilleequivalencedemonstratesthatthesolutionsu(x,t)of
eq. (2.5)forallfunctionsg(x)areknownoncethesolutionφ(x,t)toeq. (1.1)isknown. Thisisaninstance
ofthemethodofcharacteristicsforadvectionequations. Thisequivalenceisafundamentalstepinderiving
theGLE(section2.4).
Insemi-groupnotation,thesolutionoftheLiouvilleequationcanberewrittenas:
u(x,t)=etLu(x,0)=etLg(x),
where etL is the semi-group generated by L. The Liouville equivalence endows this semi-group with a
remarkablecompositionproperty:
etLg(x)=g(etLx). (2.7)
Thispropertyisofcentralinteresttothiswork.
As a side note, the semi-group etL is also known as the Koopman semi-group [25, 26] associated with
thecontinuous-timedynamicalsystem(1.1).
2.3. ProjectionOperators
Projectionoperators[14]arecentralinnon-equilibriumproblemsandtheMori-Zwanzigformalism. For
purposesofintroduction,theoptimalpredictionsettingofChorin[21]willbeinitiallyassumed.
Consider the initial conditions x to be random variables drawn from some probability distribution µ(x)
andaprobabilitydensityfunctionρ(x). DenoteΓ,thevectorspaceinwhichxandφ(t)lie(RN inourcase).
Forafunctiong(x)thatoperatesonΓ,definetheexpectedvalueofgby:
(cid:90)
E[g]= g(x)ρ(x)dx.
Γ
DenoteL2 theHilbertspaceoffunctionsonΓendowedwiththeinnerproduct(f,g)=E[fg]. IntheMori-
Zwanzigformalism,aprojectorP thattransformsfunctionsinL2 intofunctionsoftheresolvedcomponent
xˆ∈Rm, is considered. There are several different projectors [21] for which the M-Z formalism has been
considered:
6

(I) Inirreversiblestatisticalmechanics,thelinearprojectionisgivenby:
m
|     |     | ∈L2,(P |     |         | ∑      | )−1(f,x)x. |     |     |
| --- | --- | ------ | --- | ------- | ------ | ---------- | --- | --- |
|     |     | ∀f     |     | f)(xˆ)= | (x,x i | j          | i i |     |
i,j=1
(II) Inoptimalprediction,theconditionalexpectationof f givenxˆ,isgivenby:
(cid:82)
f(x)ρ(x)dx˜
∈L2,
|     | ∀f  | (P f)(xˆ)=E[f|xˆ]= |     |     | (cid:82) | , dx˜=dx | m+1 ···dx N . |     |
| --- | --- | ------------------ | --- | --- | -------- | -------- | ------------- | --- |
ρ(x)dx˜
Thisisalsotheorthogonalprojectionontothespanofallfunctionsofxˆ.
(III) The conditional expectation can be approximated by a finite-rank projection onto the span of an
| orthonormalsetoffunctionh |     | (xˆ),k=1...K: |     |     |     |     |     |     |
| ------------------------- | --- | ------------- | --- | --- | --- | --- | --- | --- |
k
K
∈L2,
|     |     | ∀f  |     | (P f)(xˆ)= | ∑(f,h | )h (xˆ). |     |     |
| --- | --- | --- | --- | ---------- | ----- | -------- | --- | --- |
ν k
k=1
DefineQ =I −P thecomplimentaryprojector,whereI istheidentityoperator.
In this work, we focus on under-resolved simulations of nonlinear time-dependent systems with fully-
resolvedinitialconditions(i.e. x˜=0). Theprojectortobeusedforthatsetupisatruncation:
|     |     |     | (P f)(xˆ)= | f(xˆ,0)= | f(xˆ). |     |     | (2.8) |
| --- | --- | --- | ---------- | -------- | ------ | --- | --- | ----- |
Thisprojectorcanbeseenasaconditionalexpectationinthelimitwheretheprobabilitydensityfunctionis
adeltafunctioncenteredatx˜=0.
2.4. GeneralizedLangevinEquation
| TheLiouvilleeq. | (2.5)forg(x)=x |     | isgivenby: |     |     |     |     |     |
| --------------- | -------------- | --- | ---------- | --- | --- | --- | --- | --- |
j
∂
|     |     |     | etLx | =LetLx | =etLLx | .   |     |     |
| --- | --- | --- | ---- | ------ | ------ | --- | --- | --- |
|     |     |     | j    |        | j      | j   |     |     |
∂t
Theright-handsidetermoftheaboveequationcandecomposedusingI =P+Q:
∂
|     |     |     | etLx =etLPLx |     | +etLQLx | .   |     | (2.9) |
| --- | --- | --- | ------------ | --- | ------- | --- | --- | ----- |
|     |     |     | j            |     | j       | j   |     |       |
∂t
ThefirsttermetLPLx isafunctionofφˆ only. Thepointofrecastingthedynamicalsystem(1.1)asalinear
j
PDEisthat,usingtheDysonformula[20]:
(cid:90) t
|     |     | etL =etQL+ |     |     | e(t−s)LPLesQL | ds, |     |     |
| --- | --- | ---------- | --- | --- | ------------- | --- | --- | --- |
0
thesecondtermetLQLx ineq. (2.9)thatdependsonthefullsolutionφ∈RN canberewrittenas:
j
|     |        |          |     | (cid:90) | t                |     |     |     |
| --- | ------ | -------- | --- | -------- | ---------------- | --- | --- | --- |
|     | etLQLx | =etQLQLx |     |          | e(t−s)LPLesQLQLx |     |     |     |
|     |        |          |     | +        |                  |     | ds. |     |
|     |        | j        |     | j        |                  |     | j   |     |
0
(x,t)=etQLQLx
The first term F j j models the influence of the initial conditions. It is often interpreted as
the noise produced by the uncertainty in the initial conditions. The second term is the general expression
7

φˆ(s)
for the memory, which involves the past history of resolved physics only. Ultimately, the dynamical
system(1.1)hasbeenrecastasasetofGLEsforthestatecomponentsφ (x,t)=etLx :
|     |     |      |         |     |                    |     |     |     | j    |         | j   |        |
| --- | --- | ---- | ------- | --- | ------------------ | --- | --- | --- | ---- | ------- | --- | ------ |
|     |     | ∂    |         |     | (cid:90) t         |     |     |     |      |         |     |        |
|     |     | etLx | =etLPLx |     | + e(t−s)LPLesQLQLx |     |     |     | ds + | etQLQLx | ,   | (2.10) |
|     |     |      | j       |     | j                  |     |     | j   |      |         | j   |        |
∂t
0
or,inamorecompactform:
|     |     | ∂   |           |     | (cid:90)  | t               |     |     |     |          |     |     |
| --- | --- | --- | --------- | --- | --------- | --------------- | --- | --- | --- | -------- | --- | --- |
|     |     |     |           |     | (φˆ(x,t)) | (φˆ(x,s),t−s)ds |     |     |     |          |     |     |
|     |     |     | φ (x,t)=R |     | +         | K               |     |     | +   | F (x,t), |     |     |
|     |     | ∂t  | j         | j   |           | j               |     |     |     | j        |     |     |
0
|     |     | R (xˆ)=(PR |     | )(xˆ), | F (x,t)=etQLQLx |     | ,   | K (xˆ,t)=PLF |     | (x,t). |     |     |
| --- | --- | ---------- | --- | ------ | --------------- | --- | --- | ------------ | --- | ------ | --- | --- |
|     |     | j          |     | j      | j               |     | j   | j            |     | j      |     |     |
IntheRHS,thefirsttermistheMarkoviancontributionthatdependsonφˆ(x,t)only.
Thesecondtermisthe
memory that will involve contributions from all past values of the resolved physics φˆ(x,s),s∈[0, t] only.
TherelationshipbetweenthememorykernelK andthenoiseF isreferredtoasa”fluctuationdissipation
|     |     |     |     |     | j   |     |     | j   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
theorem”[21,22,23,16,18]intheoriginalcontextofstatisticalmechanics.
TheinterpretationandimplementationofeachtermisimposedbytheprojectorP [18]. Theprojectoris
chosen such that Pφˆ(x,t) is the target quantity the user wants to solve for. The evolution equation for the
targetisobtainedbyprojectingtheGLE:
|     |     |     | ∂     |          |     | (cid:90) t |                  |     |     |       |     |        |
| --- | --- | --- | ----- | -------- | --- | ---------- | ---------------- | --- | --- | ----- | --- | ------ |
|     |     |     | PetLx | =PetLPLx |     |            | e(t−s)LPLesQLQLx |     |     |       |     |        |
|     |     |     |       | j        | j + | P          |                  |     |     | j ds. |     | (2.11) |
∂t
0
|     |     |     |     |     |     |     |     |     |     |     | Pφˆ(x,t) φˆ(xˆ,t). |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------ | --- |
As is often the case in large eddy simulations of fluid flow, the authors choose = The
correspondingequationistherefore:
(cid:90)
|     |     |     | ∂   |            |             |     | t                   |     |     |     |     |        |
| --- | --- | --- | --- | ---------- | ----------- | --- | ------------------- | --- | --- | --- | --- | ------ |
|     |     |     |     | φ (xˆ,t)=R | (φˆ(xˆ,t))+ |     | K (φˆ(xˆ,s),t−s)ds. |     |     |     |     | (2.12) |
|     |     |     |     | j          | j           |     | j                   |     |     |     |     |        |
|     |     |     | ∂t  |            |             | 0   |                     |     |     |     |     |        |
Asexplainedinsection(1.1)forthelinearcase,eq. (2.12)isnotareducedordermodel. Thisisbecause
oftheintrinsicallyhighcostassociatedwiththeevaluationofthekernel(despitebeingafunctionofφˆ ∈Rm
only!). Forinstance,evaluationofthekernelinthelinearcaseinvolvedoperatingonmatricesofsizemuch
largerthanm. Inthenonlinearcase,evaluatingthekernelrequiresthesolutionoftheorthogonaldynamics
equation.
2.5. OrthogonalDynamics
| F(x,t)=(F | (x,t)) |     | ∈RN | isthesolutionofalinearPDE: |     |     |     |     |     |     |     |     |
| --------- | ------ | --- | --- | -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
j 1≤j≤N
∂
|     |     |     |     | F(x,t)=QLF(x,t) |     | ;   | F(x,0)=QLx. |     |     |     |     | (2.13) |
| --- | --- | --- | --- | --------------- | --- | --- | ----------- | --- | --- | --- | --- | ------ |
∂t
ThisequationiscalledtheorthogonaldynamicsbecauseitssolutionliesintheorthogonalspaceofP atall
instants.
Givon, Hald and Kupfermann [27] studied the existence of solutions to the orthogonal dynamics for
Hamiltonian systems. They proved the existence of classical solution for finite-rank projections and the
existence of weak solutions for the conditional expectation. Even though the truncation projector can be
seenasalimitingcaseoftheconditionalexpectation,non-Hamiltoniansystemsareconsideredinthiswork.
Therefore existence of solutions to the associated orthogonal dynamics cannot be supported using their
work.
8

Itispossibletofindasolutiontotheorthogonaldynamicswhenthedynamicalsystemislinear. Consider
| eq. (2.1),anddefinematricesAandA˜ |     |     |     | ∈RN×N | as:      |             |          |             |     |     |     |     |
| --------------------------------- | --- | --- | --- | ----- | -------- | ----------- | -------- | ----------- | --- | --- | --- | --- |
|                                   |     |     |     |       | (cid:20) | A12(cid:21) | (cid:20) | A12(cid:21) |     |     |     |     |
|                                   |     |     |     |       | A11      |             | 0        |             |     |     |     |     |
|                                   |     |     |     | A=    |          | , A˜        | =        |             | .   |     |     |     |
|                                   |     |     |     |       | A21      | A22         | 0        | A22         |     |     |     |     |
TheLiouvilleoperatorisgivenby:
|     |     |     |     |     | N     | N       |         | ∂   |     |     |     |     |
| --- | --- | --- | --- | --- | ----- | ------- | ------- | --- | --- | --- | --- | --- |
|     |     |     |     |     |       | (cid:0) | (cid:1) |     |     |     |     |     |
|     |     |     |     |     | L = ∑ | ∑A      | x       |     |     |     |     |     |
ij j ∂x
|     |     |     |     |     | i=1 | j=1 |     | i   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Wenotethat:
|     |     |     |     |     |     |     |     | (cid:20) (cid:21) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | --- | --- |
0
|     |     |     |     | QLx=R(x)−PR(x)=A |     |     |     | =A˜ | x.  |     |     |     |
| --- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- |
x˜
therefore:
(QL)nx=A˜nx,
∀n,
anditcanbeshown,byinduction,that:
(cid:20) A12(A22)n−1(cid:21)
0
|     |     |     |     |     | A˜n= |        |     | .   |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | 0    | (A22)n |     |     |     |     |     |     |
ForanymatrixB,theseries∑∞ tn Bn convergestoetB. Therefore,sodoestheseries∑∞ tn (QL)nxand:
|     |     |         | n=0n! |      |         |          |          |          |                      |           | n=1n! |     |
| --- | --- | ------- | ----- | ---- | ------- | -------- | -------- | -------- | -------------------- | --------- | ----- | --- |
|     |     |         |       |      |         | (cid:34) |          | (cid:35) | (cid:20) A12(cid:21) |           |       |     |
|     |     |         |       | ∞ tn |         | 0        | A12etA22 |          |                      |           |       |     |
|     |     | F(x,t)= |       | ∑    | (QL)nx= |          |          | x=       |                      | etA22 x˜, |       |     |
|     |     |         |       | n!   |         | 0        | A22etA22 |          | A22                  |           |       |     |
n=1
| isasolution. | Then: |     |     |     |     |     |     |     |     |     |     |     |
| ------------ | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:20) A12(cid:21) N N (cid:20) A12(cid:21) N N (cid:20) A12(cid:21)
|          |     | eA22s∑ | (cid:0) | (cid:1) | ∂    | eA22s |       | (cid:0) | (cid:1) | ∂    | eA22s[A21 |       |
| -------- | --- | ------ | ------- | ------- | ---- | ----- | ----- | ------- | ------- | ---- | --------- | ----- |
| LF(x,s)= |     |        | ∑       | A x     | x˜=  |       | ∑     | ∑       | A x     | x˜=  |           | A22]x |
|          | A22 |        |         | ij j    |      | A22   |       |         | ij j    | A22  |           |       |
|          |     |        |         |         | ∂x i |       |       |         |         | ∂x i |           |       |
|          |     | i=1    | j=1     |         |      |       | i=m+1 | j=1     |         |      |           |       |
ApplyingtheprojectorP,onegets:
|     |                   |     |     |     | (cid:20) A12(cid:21) |     | (cid:20) |     | (cid:21) (cid:20) A12(cid:21) |             |     |     |
| --- | ----------------- | --- | --- | --- | -------------------- | --- | -------- | --- | ----------------------------- | ----------- | --- | --- |
|     |                   |     |     |     | eA22s[A21            |     |          | xˆ  |                               | eA22sA21xˆ. |     |     |
|     | K(xˆ,s)=PLF(x,s)= |     |     |     |                      |     | A22]     |     | =                             |             |     |     |
|     |                   |     |     |     | A22                  |     | 0        |     | A22                           |             |     |     |
(N−m)×1
Ultimately,
(cid:20) A12(cid:21)
|     |     |     |     | K(φˆ(s),t−s)= |     |     | eA22(t−s)A21φˆ(s). |     |     |     |     |     |
| --- | --- | --- | --- | ------------- | --- | --- | ------------------ | --- | --- | --- | --- | --- |
A22
isanexactexpression. Thefirstmcomponentscorrespondtowhatisineq. (2.3).
etQL,
As a side note, the above solution method did not assume analyticity of meaning that this semi-
groupcouldbedescribedas:
|     |     |     |     |     |        | ∞ tn |        |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | ---- | ------ | --- | --- | --- | --- | --- |
|     |     |     |     |     | etQL = | ∑    | (QL)n. |     |     |     |     |     |
n!
n=0
In semi-group theory [34], such an expansion is convergent if the generator QL is a bounded operator
tn (QL)nx
on a Banach space. To find a solution for the linear case, we just showed that the series was
n!
convergent.
9

3. APrioriEstimationoftheMemoryKernel
This work seeks to further an approach Parish and Duraisamy [32] hinted at to solve the orthogonal
dynamicsandsuggestsaproceduretoestimatethememorykernelinnonlineardynamicalsystems.
Anequivalentformofeq. (2.12)thatismorefittingtotheauthors’viewpointisthefollowing:
(cid:90) t
w =R (φ(xˆ,t))−R (φˆ(xˆ,t))= K (φˆ(xˆ,s),t−s)ds. (3.1)
j j j j
0
TheLHStermisthegeneralexpressionforthesubgridterms,denotedw ,thatrequiremodelinginROMs
j
for j=1...m. TheMori-Zwanzigformalismshowsthatitcanbeexactlyrepresentedasamemoryintegral.
Asareminder,thenoisetermdroppedbecausewearewithinthesettingtheprojectorP imposes,whichis
fullyresolvedinitialconditions.
Thegoalofthisworkisnottoderiveclosuremodelsbasedonmemoryapproximationsasin[30,32,21,
31]. No closure model has been derived or tested in ROM simulations. Full-order simulations have been
runtoprovideforthe”exact”ROMsolutionsnapshotsφˆ(xˆ,t)andthe”exact”subgridtermsw . Thefocus
j
ofthisworkisinestimatingthememorykernel. Thegoalistoextractthekernelasinsection(2.1),butfor
nonlinearsystems.
Thememorykernelisunknownfornonlinearsystems. Eq. (3.1)isthereforetheonlyverificationmodel
available. Inthenumericalresultssection,theexactROMsnapshotsandsubgridtermsarefirstcomputed.
Then the procedure is applied to estimate the memory kernel K (φˆ(xˆ,s),t−s) at the required points and
j
timeranges.
3.1. Pseudoorthogonaldynamics
Thesolutionoftheorthogonaldynamicscanbeformallyexpressedas:
F(x,t)=etQLF(x,0),
where
F(x,0)=QLx=QR(x)=R(x)−PR(x)=R(x)−R(xˆ).
Earlier,thecompositionpropertyofthesemigroupetL wasintroduced:
etLg(x)=g(etLx)=g(φ(x,t)).
Themainassumptionofthisworkconsistsingrantingthesemi-groupoftheorthogonaldynamicsetQL the
compositionpropertyforg(x)=QLx. DefiningφQ(x,t)=etQLx∈RN,onehas:
F(x,t)=etQLF(x,0)=F(etQLx,0)=F(φQ(x,t),0)=R(φQ(x,t))−R(φˆQ(x,t)),
whereφˆQ isdefinedinthesamemannerasφˆ. Bydefinition,φQ(x,t)satisfies:
∂
φQ =QLφQ ; φQ(0)=x. (3.2)
∂t
UsingtheexpressionφQ(x,t)=etQLxandthefactthatetQL andQL commute,oneobtains:
∂
φQ =etQLQLx=etQLQR(x)=etQL(R(x)−R(xˆ)).
∂t
Usingcompositionagain,wefinallyobtain:
d
φQ(t)=R(φQ(t))−R(φˆQ(t)) ; φQ(0)=x. (3.3)
dt
ThisisanODE,wheretheright-handside(RHS)termisF(x,t). Accordingly,F (x,t)canbecomputedby
j
evolvingintimeeq. (3.3)andtakingthej-thcomponentoftheRHS.
10

Interpretation
Eq. (3.3)resultsfromgrantingthesemi-groupoftheorthogonaldynamicsacompositionproperty. Let’s
| introducetheLiouvilleoperatorLQ |     |     | associatedwiththatODE: |     |         |             |     |     |     |     |
| ------------------------------- | --- | --- | ---------------------- | --- | ------- | ----------- | --- | --- | --- | --- |
|                                 |     |     | N                      |     |         | N           |     |     |     |     |
|                                 |     |     | (cid:0)                |     | (cid:1) | ∂           |     | ∂   |     |     |
|                                 |     | LQ  | = ∑ R(x)−R(xˆ)         |     |         | = ∑ (QR)(x) |     | .   |     |     |
|                                 |     |     |                        | i   | i       |             | i   |     |     |     |
|                                 |     |     |                        |     |         | ∂x          |     | ∂x  |     |     |
|                                 |     |     | i=1                    |     |         | i i=1       |     | i   |     |     |
UsingtheLiouvilleequivalenceforg(x)=F(x,0)=QLx,weshowthatg(φQ(x,t))=F(x,t)satisfies:
∂
|     |     |     | F(x,t)=LQF(x,t) |     |     | ; F(x,0)=QLx. |     |     |     | (3.4) |
| --- | --- | --- | --------------- | --- | --- | ------------- | --- | --- | --- | ----- |
∂t
Basically, the orthogonal dynamics equation has been replaced with an ersatz (or ”pseudo orthogonal dy-
namics”) whose solution can be related to that of eq. (3.3) - that we call pseudo orthogonal ODE - via the
Liouvilleequivalence.
WhetherornotgrantingetQL acompositionpropertyisvaliddependsonhowclosethesolutionstothe
orthogonaldynamicseq. (2.13)anditsersatzeq. (3.4)are. Forlinearsystems,thepseudoorthogonalODE
isthefollowing:

d
|     |     |     |     |    | φˆQ =A12 | φ˜Q, |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | ---- | --- | --- | --- | --- |

 dt

d
|     |     |     |     |     | φ˜Q =A22 | φ˜Q, |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | ---- | --- | --- | --- | --- |
 dt

|     |     |     |     |   | φQ(0)=x. |     |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- |
andtheersatzsolutionisgivenbytheRHS,thatis:
|     |     |     |     | (cid:20) A12(cid:21) |     | (cid:20) A12(cid:21) |     |     |     |     |
| --- | --- | --- | --- | -------------------- | --- | -------------------- | --- | --- | --- | --- |
etA22
|     |     |     | F(x,s)= |     | φ˜Q | =   | x˜. |     |     |     |
| --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |         | A22 |     | A22 |     |     |     |     |
This is the same solution that we found in section (2.5). It has already been shown that this solution leads
totheexactkernel.
For nonlinear systems, however, solutions of the orthogonal dynamics are unknown. In the absence of
referencenonlinearproblemswherethesolutionoftheorthogonaldynamicsisknown,anindirectverifica-
| tionapproachdrivenbyeq. |     | (3.1)isfollowed. |     |     |     |     |     |     |     |     |
| ----------------------- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- |
The numerical results obtained in section (4) suggest that there exists a class of nonlinear problems for
whichtheassumptionetQLg(x)=g(etQLx)forg(x)=QLxisworthconsidering.
3.2. Computingthekernel
Thememorytermforthej-thresolvedvariableisgivenby:
| (cid:90) t |     |     | (cid:90) t |     |     | (cid:90) t |     | (cid:90) | t   |     |
| ---------- | --- | --- | ---------- | --- | --- | ---------- | --- | -------- | --- | --- |
e(t−s)LPLF (x,s)ds= e(t−s)LK (xˆ,s)ds= K (φˆ(t−s),s)ds= K (φˆ(s),t−s)ds.
|     | j   |     |     | j   |     | j   |     |     | j   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0   |     |     | 0   |     |     | 0   |     |     | 0   |     |
Bothφˆ(s)andt−sareknownquantitiesandthereforethechallengeliesincomputing
|     |     |     |     | K j (xˆ,s)=PLF |     | j (x,s). |     |     |     |     |
| --- | --- | --- | --- | -------------- | --- | -------- | --- | --- | --- | --- |
WithouttheapplicationofP,onehas:
N
∂
|     |     |     | LF  | (x,s)= | ∑R(x) | F (x,s). |     |     |     | (3.5) |
| --- | --- | --- | --- | ------ | ----- | -------- | --- | --- | --- | ----- |
|     |     |     |     | j      |       | i j      |     |     |     |       |
∂x i
i=1
11

TheseNsensitivitiescouldbeseparatelyestimated,butitismoreefficienttoviewLF asonesinglesensi-
tivityalongtheunitarydirectionR¯(x)=R(x)/(cid:107)R(x)(cid:107):
|     |     |     | N   | ∂   |     |     |     |     | F(x+εR¯(x),s)−F(x,s) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | -------------------- | --- | --- |
LF(x,s)=(cid:107)R(x)(cid:107)∑R¯
(x) F(x,s)=(cid:107)R(x)(cid:107)(∇ R¯(x) F(x,s))=(cid:107)R(x)(cid:107) lim .
|     |     |     | i   | ∂x  |     |     |     |     |      | ε   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
|     |     | i=1 |     | i   |     |     |     |     | ε−>0 |     |     |
ApplyingP andusingfinitedifference,
|     |     |                                  |     |     | (xˆ+εR¯(xˆ),s)−F |     |          |                          | (xˆ+εR¯(xˆ),s) |     |     |
| --- | --- | -------------------------------- | --- | --- | ---------------- | --- | -------- | ------------------------ | -------------- | --- | --- |
|     |     |                                  |     | F j |                  |     | j (xˆ,s) |                          | F j            |     |     |
|     |     | K (xˆ,s)≈(cid:107)R(xˆ)(cid:107) |     |     |                  |     |          | =(cid:107)R(xˆ)(cid:107) |                | .   |     |
j
|     |     |     |     |     |     | ε   |     |     | ε   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thememorykernelisthereforeapproximatedas:
F (φˆ(s)+εR¯(φˆ(s)),t−s)
|     |     |     | (φˆ(s),t−s)≈(cid:107)R(φˆ(s))(cid:107) |     |     | j   |     |     |         |     |       |
| --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- | ------- | --- | ----- |
|     |     |     | K j                                    |     |     |     |     |     | , s∈[0, | t]. | (3.6) |
ε
Inotherwords,evaluatingthememorykernelamountstocomputingthesensitivitywithrespecttotheinitial
conditions, of the solution to the orthogonal dynamics in a direction that is determined by the resolved
component φˆ(s). Note that eq. (3.6), and the latter statement, are independent of how the orthogonal
dynamicshasbeensolved.
Oncethekerneliscomputed,thememoryfollows. Witharectangleruleforinstance,onecanmakethe
followingapproximation:
|     |     |     |     | (cid:90) t     |     | Nt  |       |       |      |     |     |
| --- | --- | --- | --- | -------------- | --- | --- | ----- | ----- | ---- | --- | --- |
|     |     |     |     | (φˆ(s),t−s)ds≈ |     |     | (φˆ(s |       |      |     |     |
|     |     |     |     | K              |     | ∑K  |       | ),t−s | )∆s. |     |     |
|     |     |     |     | j              |     |     | j     | n     | n    |     |     |
|     |     |     |     | 0              |     | n=1 |       |       |      |     |     |
3.3. SummaryandCost
DenoteT thetimedomaindiscretizedintoN t equallyspacedtimeinstantsT ={0,t 1 , ..., t Nt }. Afull-
order simulation of eq. (1.1) has been run, so that the ”exact” ROM solution snapshots {φˆ(t ), ...φˆ(t )}
|     |     |     |     |     |     |     |     |     |     | 1   | Nt  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
areavailable. DenoteC thecostassociatedwithcomputingtheseN vectorvalues.
|     |     |     | full |     |     |     |     |     | t   |     |     |
| --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
Define:
(cid:90) tn
(φˆ(s),t−s)ds,
|     |     |     |     |     | M = | K   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | n   | j   |     |     |     |     |     |
0
the memory term at t =t n , which is also the subgrid term at the same instant. Then the first five terms
startingatn=1canbeapproximatedwitharectangleruleintheform:
|     | M =∆t   | [K  | (φˆ(t ),0)]    |     |             |     |             |     |         |     |     |
| --- | ------- | --- | -------------- | --- | ----------- | --- | ----------- | --- | ------- | --- | --- |
|     | 1       |     | j 1            |     |             |     |             |     |         |     |     |
|     |         |     | (φˆ(t          |     | (φˆ(t       |     |             |     |         |     |     |
|     | M 2 =∆t | [K  | j 1 ),∆t)      | +K  | j 2 ),0)]   |     |             |     |         |     |     |
|     | M =∆t   | [K  | (φˆ(t ),2∆t)+K |     | (φˆ(t ),∆t) | +K  | (φˆ(t ),0)] |     |         |     |     |
|     | 3       |     | j 1            |     | j 2         |     | j 3         |     |         |     |     |
|     |         |     | (φˆ(t          |     | (φˆ(t       |     | (φˆ(t       |     | (φˆ(t   |     |     |
|     | M =∆t   | [K  | j ),3∆t)+K     |     | j ),2∆t)+K  |     | j ),∆t)     | +K  | j ),0)] |     |     |
|     | 4       |     | 1              |     | 2           |     | 3           |     | 4       |     |     |
M =∆t [K (φˆ(t ),4∆t)+K (φˆ(t ),3∆t)+K (φˆ(t ),2∆t)+K (φˆ(t ),∆t)+K (φˆ(t ),0)].
|                 | 5     |              | j 1   |                  | j 2        |     | j 3 |     | j 4 | j 5 |     |
| --------------- | ----- | ------------ | ----- | ---------------- | ---------- | --- | --- | --- | --- | --- | --- |
| Thus,tocomputeM |       |              | uptoM | ,onemustcompute: |            |     |     |     |     |     |     |
|                 |       | 1            |       | 5                |            |     |     |     |     |     |     |
| • K             | (φˆ(t | ),s)fors∈{0, |       | ∆t, 2∆t,         | 3∆t, 4∆t}; |     |     |     |     |     |     |
j 1
(φˆ(t
| • K |     | ),s)fors∈{0, |     | ∆t, 2∆t, | 3∆t}; |     |     |     |     |     |     |
| --- | --- | ------------ | --- | -------- | ----- | --- | --- | --- | --- | --- | --- |
j 2
| • K | (φˆ(t | ),s)fors∈{0, |     | ∆t, 2∆t}; |     |     |     |     |     |     |     |
| --- | ----- | ------------ | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
j 3
12

(φˆ(t
• K j 4 ),s)fors∈{0, ∆t};
(φˆ(t
• K ),s)fors∈{0};
j 4
|     | (φˆ(t |     |     | (φˆ(t )+εR¯(φˆ(t |     |
| --- | ----- | --- | --- | ---------------- | --- |
According to eq. (3.6), each kernel value K j n ),s) requires computing F j n n )),s). It is
obtained-seesection3.1. -bysolvingthepseudoorthogonalODE:
∂
| φQ(t)=R(φQ(t))−R(φˆQ(t)) |     | φQ(0)=φˆ(t | )+εR¯(φˆ(t |       |       |
| ------------------------ | --- | ---------- | ---------- | ----- | ----- |
|                          |     | ;          | n          | n )), | (3.7) |
∂t
andretrievingthefirstmcomponentsoftheright-handsidetermatt =s.
Let’sassumethatthecostsofevolvingeq. (3.7)andeq. (1.1)intimearethesame. ThenthecostC
M−Z
ofcomputingthememorytermsM n atallN t timeinstantsscalesas:
N −1
|     | C   | t C .  |     |     |       |
| --- | --- | ------ | --- | --- | ----- |
|     | M−Z | ∝ full |     |     | (3.8) |
2
| M   | n   | K (φˆ(s),t | −s) |     |     |
| --- | --- | ---------- | --- | --- | --- |
Since computing n requires computing values of j n the scaling that is obtained should
notbesurprising. Itisemphasizedagainthatthepurposeoftheproposedmethodistoestimatethememory
kernelaprioriinnonlinearsystems.
Such scaling arguably limits the size of the problems that can be considered. Note however, that the
described procedure can be easily implemented in parallel. The kernel values K (φˆ(t ),s) at the required
j n
instantsscanbecomputedseparatelyforeachn=1...N.
t
Eq. (3.8)givesthecostofcomputingthekernelvaluesinthefullranges∈[0, t]. Ifthesizeoftheprob-
lemissuchthatC isalimitingfactor,onecanstillusetheproceduretocomputethekernelK (φˆ(s),t−s)
| MZ  |     |     |     | j   |     |
| --- | --- | --- | --- | --- | --- |
inatruncatedranges∈[t−τ, t]withτtakensuchthatthecorrespondingcostC (τ)isaffordable. Assum-
MZ
ingthatthemethodisalwaysaccurate,thiscouldbeseenasanindirectwayofinvestigatingfinitememory.
Foralltheproblemsconsideredinthiswork,thekernelwasestimatedinthefullranges∈[0, t]eventhough
theobservationsthatfollowedsuggestedthatitwasnotneeded.
4. Applications
Inthissection,theeffectivenessofthekernelestimationtechniqueisassessedinthreedifferentproblems
-theBrusselator,theViscousBurgersequationandtheKuramoto-Sivashinskyequation.
4.1. Brusselator
TwoconfigurationsoftheBrusselatoreq. (2.4)areconsidered(seefigure2):
• (A,B)=(1,1.7),wherethesystemisasymptoticallystable.
• (A,B)=(1,3),wherethesystemexhibitsLimitCycleOscillations(LCO).
TheLiouvilleoperatorfortheBrusselatorisgivenby:
|         |         | ∂             | ∂    |     |     |
| ------- | ------- | ------------- | ---- | --- | --- |
| ≡(A+x2x |         |               | −x2x |     |     |
| L       | 2 −Bx 1 | −x 1 ) +(Bx 1 | 2 )  | .   |     |
|         | 1       | ∂x            | 1 ∂x |     |     |
|         |         | 1             | 2    |     |     |
ThepseudoorthogonalODEisgivenby:

d
|     |  Q | = (φ Q)2φ Q, |     |     |     |
| --- | --- | ------------ | --- | --- | --- |
 φ
|     |  dt 1 | 1 2 |     |     |     |
| --- | ------- | --- | --- | --- | --- |

d
|     | Q       | Q)2φ Q, |     |     | (4.1) |
| --- | ------- | ------- | --- | --- | ----- |
|     | φ       | =−(φ    |     |     |       |
|     |  dt 2 | 1 2     |     |     |       |

  φQ(0)=x,
13

andF (x,s)=φ Q(x,s)2φ Q(x,s).
1 1 2
The original ODE (2.4) and the pseudo orthogonal ODE (4.1) are solved using 4th order Runge-Kutta
timeintegration.
(a) (A,B)=(1,1.7) (b) (A,B)=(1,3)
Figure2:Brusselator:Fullordersolutionsfortwodistinctconfigurationsand(φ1 ,φ2 )=(1,0).
(a) (A,B)=(1,1.7)-∆t=1.510−2s (b) (A,B)=(1,3)-∆t=10−2s
Figure3:Brusselator:Thedottedcurveisw
1
(t)=φ1 (t)2φ2 (t)ineq.(3.1)computedusingfull-ordersolutionsnapshots.Theplain
curveisthesamequantitybutevaluatedbyintegratingthekernel(RHSofeq.(3.1))overtime.
The kernel K is then computed at the required points using eq. (3.6) with ε = 10−8. Figures 3.(a)
1
and 3.(b) show the numerical results for the stable and LCO configurations, respectively. There are some
amplificationandphaseerrors,buttheresultsare,ingeneral,good.
Infigures4and5weprovidesnapshotsoftheestimatedmemorykernelK (φ (s),t−s)(thesamekind
1 1
ofdataasinsection(2.1.)) for(x ,x )=(1,0). Figures4(a)-(d)werecomputedforthestableconfiguration
1 2
(A,B) = (1,1.7) while figures 5(a)-(d) were computed for the unstable configuration (A,B) = (1,3). In
thesefigures,weseethat,inbothconfigurations,thememoryhasfinitesupport.
14

|     | (a) t=4.28s  |     |     |     | (b) t=8.55s |     |     |
| --- | ------------ | --- | --- | --- | ----------- | --- | --- |
|     | (c) t=12.83s |     |     |     | (d) t=30s   |     |     |
Figure4:Brusselator(stableconfiguration):Memorykernelsnapshots.w (t)=φ1 (t)2φ2 (t).The(estimated)contributionofφ1 (s)
1
| tothememoryatt(yellowshadedarea)isK |     | (φ1 (s),t−s)dsfors∈[0, | t]. |     |     |     |     |
| ----------------------------------- | --- | ---------------------- | --- | --- | --- | --- | --- |
1
4.2. ViscousBurgersEquation
TheViscousBurgersequationindiscreteFourierspaceisconsidered:
d ik
=−νk2u
|     |     | u + ∑  | u u | , k∈F∪G. |     |     | (4.2) |
| --- | --- | ------ | --- | -------- | --- | --- | ----- |
|     |     | dt k 2 | p q | k        |     |     |       |
p+q=k
(p,q)∈F∪G
The physical domain [0, 2π] is discretized into 2N equidistant points {x , x , ...,x } with x =0
|     |     |     |     |     | 0 1 | 2N−1 | 0   |
| --- | --- | --- | --- | --- | --- | ---- | --- |
andx 2N−1 =2π−∆x. Theparameterνistheviscosity. Therelationshipbetweenthecoefficientsu k andthe
| gridvaluesu(x | )isgivenby: |     |     |     |     |     |     |
| ------------- | ----------- | --- | --- | --- | --- | --- | --- |
n
2N−1
|     |     |     | ∑ )e2πik | n   |     |     |     |
| --- | --- | --- | -------- | --- | --- | --- | --- |
|     |     | u k | = u(x n  | N . |     |     |     |
n=0
F and G represent the sets of resolved and unresolved Fourier modes, respectively. Denote u=(u )
k 1≤k≤N
thevectorofFouriercoefficientsanduˆ thesamevectorwithallofGmodessetto0. Denoteu 0 =u(0). The
initialconditionsaregivenby[35]:
|     |         | m               |           | (cid:26) 5−5/3 |         |     |     |
| --- | ------- | --------------- | --------- | -------------- | ------- | --- | --- |
|     |         | (cid:112)       |           |                | if1≤k≤5 |     |     |
|     | u(x,0)= | ∑ 2E(k)sin(kx+β | ) ; E(k)= |                |         |     |     |
|     |         |                 | k         | k−5/3          | ifk>5   |     |     |
k=1
15

| (a) | t=8s  |     |     |     |     | (b) t=9s  |     |
| --- | ----- | --- | --- | --- | --- | --------- | --- |
| (c) | t=10s |     |     |     |     | (d) t=15s |     |
Figure5:Brusselator(LCOconfiguration):Memorykernelsnapshots.
Thesubgridtermsforthisproblemaregivenby:
| ik(cid:2) |     |     |     |     | (cid:105) (cid:90) | t                |      |
| --------- | --- | --- | --- | --- | ------------------ | ---------------- | ---- |
| w =−      | ∑   | u u | − ∑ | u u | =P                 | K (uˆ(s),t−s)ds, | k∈F. |
| k         |     | p   | q   | p q |                    | k                |      |
2
|     | p+q=k     |     | p+q=k    |     |     | 0   |     |
| --- | --------- | --- | -------- | --- | --- | --- | --- |
|     | (p,q)∈F∪G |     | (p,q)∈F2 |     |     |     |     |
TheLiouvilleoperatoris:
|     |     | N−1 | ik    |      |       | ∂      |     |
| --- | --- | --- | ----- | ---- | ----- | ------ | --- |
|     |     | ∑(− | ∑     |      | −νk2u |        |     |
|     | L   | ≡   |       | u 0p | u 0q  | 0k ) . |     |
|     |     |     | 2     |      |       | ∂u     |     |
|     |     | k=1 | p+q=k |      |       | 0k     |     |
(p,q)∈F∪G
Applyingeq.(3.6)totheVBE,weobtain:
(uˆ(s)+εR¯(uˆ(s)),t−s)
F j
|     | K (uˆ(s),t−s)≈(cid:107)R(uˆ(s))(cid:107) |     |     |     |     | .   |     |
| --- | ---------------------------------------- | --- | --- | --- | --- | --- | --- |
j
ε
16

WhereF(u 0 ,s)istheRHStermattimesofthecorrespondingpseudoorthogonalODE:

|     | d     |     | ik    |     |       |     |     |     |     |     |
| --- | ----- | --- | ----- | --- | ----- | --- | --- | --- | --- | --- |
|     |      | uQ  | ∑     | uQ  | uQ ∑  | uQ  | uQ  |     |     |     |
|     |      | =−  | [     |     | −     |     | ],  |     | k∈F |     |
|     |  dt | k   | 2     | p   | q     |     | p q |     |     |     |
|     |      |     | p+q=k |     | p+q=k |     |     |     |     |     |
 
|     |    |     | (p,q)∈F∪G |     | (p,q)∈F2 |     |     |     |     |     |
| --- | --- | --- | --------- | --- | -------- | --- | --- | --- | --- | --- |
 
|     | d     | uQ  | ik  |      |     | uQuQ]−νk2uQ, |     |     |     | (4.3) |
| --- | ----- | --- | --- | ---- | --- | ------------ | --- | --- | --- | ----- |
|     |       | =−  | [ ∑ | uQuQ | − ∑ |              |     |     | k∈G |       |
|     |  dt | k   |     | p    | q   |              | p q | k   |     |       |
2
|     |   |     | p+q=k     |     | p+q=k    |     |     |     |     |     |
| --- | --- | --- | --------- | --- | -------- | --- | --- | --- | --- | --- |
|     |    |     | (p,q)∈F∪G |     | (p,q)∈F2 |     |     |     |     |     |
 
 
|     |    |     |     |     | uQ(0)=u | .   |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
0
4.2.1. Results
The parameters are m = 64, N = 1048, t = 2, ε = 10−8, dt = 10−3s and ν = 10−3. A fourth-order
f
Runge-Kuttaintegrationschemewith3/2paddingisusedtosolveeqns. (4.2)and(4.3).
Aglobalpictureoftheresultsisgiveninfigure6wherecontourplotsofthenormofthesubgridterms
(w ) computed using the full-order solution and computed with our method are given. Two metrics
k 1≤k≤64
areusedtomeasurehowwellthesubgridtermswerereproduced:
• The first metric is a mean over all the resolved modes (figure 7(a)). The agreement between the
estimation and the full-order results is excellent, although amplification errors are noticeable in the
first third of the modes. This metric only quantifies whether the dominant memory terms have been
wellreproduced. Forthisfundamentalprobleminparticular,thehigherthewavenumberk,thehigher
w .
k
• To obtain a more complete picture, the second metric analyzes the contribution of the subgrid terms
| totheresolvedpartoftheenergydecayrate. |     |     |     |     | Since |     |     |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |
(cid:20) (cid:21)
|     |     |     | dE  | 1   | d     |     | d           |     | d     |     |
| --- | --- | --- | --- | --- | ----- | --- | ----------- | --- | ----- | --- |
|     |     | −   | =−  | ∑(u | u∗+u∗ |     | u )=−∑Re(u∗ |     | u ),  |     |
|     |     |     |     |     | k k   | kdt | k           |     | kdt k |     |
|     |     |     | dt  | 2   | dt    |     |             |     |       |     |
|     |     |     | F   | k∈F |       |     |             | k∈F |       |     |
Re(u∗
the contribution from w is defined as Ξ =−∑ w ). The fact that the low wavenumber
|     |     |     | k   |     | F   | k∈F | k k |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
fouriermodesu aremoreenergeticthanthehighwavenumbermodescompensatesfortheopposite
k
trendinthesubgridtermsw ,andmakesΞ agoodindicatorofwhetherthelowwavenumbersubgrid
|     |     |     | k   |     | F   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
termshavebeenwellreproduced(figure7(b)). Itappearsthatforthisproblem,theproposedmethod
onlyenablesafaithfulreproductionofthehighwavenumbersubgridterms.
Figure 8 features the last four subgrid/memory terms. Figure 9 shows snapshots of the imaginary part of
thememorykernelK (uˆ(s),t−s)atfourdifferenttimeinstantst. Thesefiguresrevealthefinitesupportof
64
thememorylengthandadecayingsinusoidalformofthekernel.
Toestimatethememorylength,theprofilesforthekernelsK havebeenbuiltbyaveragingandscaling
j
|K (φˆ(t ),s)|overallthetrajectorypoints.
| j n |     |     |     | Thisisshowninfigure10.(a)asadiscretecontourplot. |     |     |     |     |     | Figure |
| --- | --- | --- | --- | ------------------------------------------------ | --- | --- | --- | --- | --- | ------ |
10.(b) gathers the memory length for those m decay profiles. Figures 11(a-b) show the effect of the size
of the coarse-grained model the estimated memory length for w (k=64 is the cut-off wavenumber). As
64
expected, it is seen that, as the number of resolved modes increases, the memory length diminishes, as
expected. For this specific problem, the relationship between the memory length and the level of coarse-
grainingamountstoasimplescalinglaw.
17

(a) Integrationovertimeoftheestimatedkernel (b) Usingthefull-ordersolution
Figure6:ViscousBurgersequation:Normof(w ) representedasacontinuouscontour.
k 1≤k≤64
(a) mean(w ) -realpart (b) Contributionofthesubgridtermstotheresolvedenergy
k 1≤k≤Nc
decay
Figure7: ViscousBurgersequation: Numericalresults(dotted-usingthefull-ordersolution;plain-integrationoftheestimated
kernel)underthetwometrics.
18

|     | (a) | w   |     | (b) w |
| --- | --- | --- | --- | ----- |
61 62
|     | (c) | w   |     | (d) w |
| --- | --- | --- | --- | ----- |
63 64
Figure8: ViscousBurgers: subgrid/memoryterms(dotted-usingthefull-ordersolutionsnapshots,plain-integratingovertime
theestimatedkernel).
4.3. Kuramoto-Sivashinsky(K-S)equation
TheK-Sequation[36,37]indiscreteFourierspaceisgivenby:
|     |     | d            | ik  |              |
| --- | --- | ------------ | --- | ------------ |
|     |     | u =(k2−νk4)u | − ∑ | u u , k∈F∪G. |
|     |     | dt k         | k   | p q          |
2
p+q=k
This equation has similarities with the VBE, but develops richer behaviour due to the presence of both
√
second and fourth order spatial derivatives. The linear part k2−νk4 is strictly positive for k<1/ ν. The
correspondingmodesactassourcesofenergyfortheentiresystem. Stabilityisensuredbytheconvection
term that transfers the energy produced by the source at the large scales (low wavenumber) to the small
−νk4
scales (high wavenumber) where dominates. The viscosity ν is chosen such that the system would
display (figure 12) a state of persistent dynamical disorder. The initial conditions are assumed to be the
sameasintheViscousBurgersequation. SincetheK-SsystemisstifferthantheviscousBurgersequation,
a fourth order Exponential Time Differencing (ETD) scheme [38, 39] is used instead of the Runge-Kutta
schemeforrobustness. TheinitialconditionsandproblemparametersarethesameasforBurgersequation,
| exceptm=32,t | =0.4sanddt | =10−4s. |     |     |
| ------------ | ---------- | ------- | --- | --- |
f
19

(a) t=0.5 (b) t=1.0
(c) t=1.5 (d) t=2.0
Figure9:ViscousBurgers.Snapshotsofthekernel(imaginarypart)forcut-offmode64.
(a) decayprofiles (b) Correspondingmemorylengths(99%)
Figure10: ViscousBurgers. Figure(a)providesafirstestimationofhowfastthekernelKj(uˆ,t)canbeexpectedtodecaywith
timet.Figure(b)provides,foreachwavenumberk,anestimationofthetimeτafterwhichthedecayprofilegoesbelow1%.
20

(a) ’cut-off’decayprofilesforvariousvaluesofm (b) Correspondingmemorylengths(99%)
Figure11:ViscousBurgers:FirsthindsightintotheeffectsoftheROMsizemonthememorylength. ThebiggertheROMfaster
thekernelKm decays. Figure(a)showsaveragedcut-offdecayprofilesKm(uˆ,t)fordifferentvaluesofm. Figure(b)hintsata
power-lawrelationshipbetweenmandthememorylength.
Figure12:Kuramoto-Sivashinsky:Full-ordersolutioninphysicalspace.
21

4.3.1. Results
The overall picture (contour of the subgrid terms) is given in figure 13. The mean of w and Ξ are
k F
showninfigures14and15, respectively. Bybothmetrics, themethodperformswell. Figure16compares
thesubgridtermsw (t)computedusingthefull-ordersolutionsandtheestimatedmemorytermsforselected
j
modes j. Figure17suggestsaveryshortmemorylengthcomparedtotheBurgersequation. Theestimated
decayprofilesandtheircorrespondingmemorylengthsareprovidedinfigures18.(a)and18.(b).
Thepresenceofafinitesupportintimeforthememorysuggeststhat,inordertoreconstructthesubgrid
termsw attimet fromtheM-Zperspective,onewouldonlyneedtocomputethekernelK (φˆ(s),t−s)for
j j
s∈[t−τ, t].
5. Conclusionandperspectives
TheMori-Zwanzig(M-Z)formalismprovidesamathematicallyconsistentframeworkfortheconstruc-
tion of coarse-grained models of dynamical systems. Using a projection operator that partitions the state
vector into resolved and unresolved parts, the M-Z approach recasts a high-order nonlinear ODE system
intoGeneralizedLangevinEquation(GLE)fortheresolvedpart. Theunresolvedpartisexactlyrepresented
intheformofanon-localmemoryintegralthatinvolvesthepasthistoryoftheresolvedphysics.
Inthiswork,wepresentedanaprioriproceduretoestimatethememorykernelforthetruncationprojec-
tor. Inthiscontext,computingthememorykernelK (φˆ(s),t−s)amountstotheevaluationofthesensitivity
j
withrespecttotheinitialconditionsofthesolutiontotheorthogonaldynamicsadirectionimposedbythe
ROMtrajectory.
Instead of solving the orthogonal dynamics equation - which is a high-dimensional linear partial dif-
ferential equation - we propose to work with a simplified equation. This simplification is a result of the
assumption that the semi-group of the orthogonal dynamics is a composition operator for the observable
g(x)=QLx. The ersatz has the advantage of being tractable by evolving in time a characteristic equation
thatwecallthepseudoorthogonalODE.Ithastobeemphasizedthatthemethodandanalysisproposedin
thisworkislimitedtothetruncationprojectoronly.
The procedure is exact for linear systems for which the kernel is known analytically. Based on nu-
merical results for the Brusselator, the Viscous Burgers equation and the K-S equation, we conjecture that
the assumption made on the semi-group of the orthogonal dynamics is appropriate for a certain class of
nonlinear problems. For Burgers, the dominating, near cut-off subgrid terms were well-reproduced while
thelow-wavenumberwereunderestimated. ForK-S,themethodperformedbetteroverall. FortheBurgers
equation,asimplepowerlawscalingbetweenthesizeN oftheresolvedsetFandthememorylengthwas
c
observed. ForK-S,theestimatedmemorylengthwasshorterthanfortheBurgersequation.
Further work will examine the validity of our ersatz approach. Other solution methods to solve the
orthogonaldynamicsequationwillbeinvestigatedaswell.
6. Acknowledgments
This research was funded by the AFOSR under the project LES Modeling of Non-local effects using
StatisticalCoarse-graining(Tech. Monitor: Jean-LucCambier).
22

(a) Integrationovertimeoftheestimatedkernel.
(b) Computedfromthefull-ordersolution.
Figure13:Kuramoto-Sivashinsky:Normof(w ) representedasacontinuouscontour.
k 1≤k≤32
23

Figure14: Kuramoto-Sivashisky. Numericalresultsunderthefirstmetric-mean(w ) (realpart)versustime. Thedotted
k 1≤k≤Nc
lineiscomputedusingthefull-ordersolution.Theplainlineisobtainedbyintegratingovertimetheestimatedkernel.
Figure15:Kuramoto-Sivashinksy.NumericalresultsunderthesecondmetricΞF.Samelegendasinfigure14.
24

(a) w -Exact (b) w -MZ (c) w -Exact (d) w -MZ
21 21 25 25
(e) w -Exact (f) w -MZ (g) w -Exact (h) w -MZ
29 29 32 32
Figure16: Kuramoto-Sivashinsky. Subgrid/memoryterms(”Exact”-usingthefull-ordersolutionsnapshots,”MZ”-integrating
overtimetheestimatedkernel).
References
[1] HolmesP,LumleyJL,BerkoozG,Turbulence,CoherentStructures,DynamicalSystemsandSymmetry.CambridgeUniver-
sityPress,(1996).
[2] SirovichL,Turbulenceandthedynamicsofcoherentstructures,partIII:dynamicsandscaling.Q.Appl.Math.45(3)(1987)
583590.
[3] AubryN,HolmesP,LumleyJ,StoneE,Thedynamicsofcoherentstructuresinthewallregionofaturbulentboundarylayer.
J.FluidMech.,192(1988)115173.
[4] BerkoozG,HolmesP,LumleyJ,TheProperOrthogonalDecompositionintheAnalysisofTurbulentFlows.AnnualReview
ofFluidMechanics25(1993),539575.
[5] Willcox K, Peraire J, Balanced model reduction via the proper orthogonal decomposition. AIAA Journal, 40 (11) (2002)
23232330.
[6] Rowley, CW,Modelreductionforfluidsusingbalancedproperorthogonaldecomposition.Int.J.Bif.Chaos15(3)(2005)
9971013.
[7] GugercinS,AntoulasAC,Asurveyofmodelreductionbybalancedtruncationandsomenewresults.Int.J.Control77(8)
(2004)748766.
[8] MooreG,Principalcomponentanalysisinlinearsystems:Controllability,observability,andmodelreduction.IEEETransac-
tionsonAutomaticControl26(1)(1981).
[9] VeroyK,PateraAT,Certifiedreal-timesolutionoftheparametrizedsteadyincompressibleNavier-Stokesequations:rigorous
reduced-basesaposteriorierrorbounds.J.Num.Meth.Fluids47(2005)773788.
[10] RozzaG,Reducedbasisapproximationanderrorboundsforpotentialflowsinparametrizedgeometries.Commun.Comput.
Phys.9(1)(2011)148.
25

(a) t=0.1 (b) t=0.2
(c) t=0.3 (d) t=0.4
Figure17:Kuramoto-Sivanshinksy.Snapshotsofthekernel(realpart)formode21.Theestimatedkernelsdecayveryrapidly.The
memoryattimetiscompletelydeterminedbythemostrecentkernelvaluesKj(uˆ(s),t−s), s∈[t−τ,t].Note:Thememoryterms
andthecomputedkernelshavebeenscaledtofittogetherinthegraphs.
(a) Decayprofiles (b) Correspondingmemorylengths(99%)
Figure18: Kuramoto-Sivashinsky. Figure(a)providesafirstestimationoftherateatwhichthekernelKj(uˆ,s)decayswithtime.
Figure(b)provides,foreachwavenumberk,anestimationofthetimeτafterwhichthedecayprofilegoesbelow1%ofitsmaximal
amplitude.
26

[11] BeattieCA,GugercinS,Krylov-basedmodelreductionofsecond-ordersystemswithproportionaldamping.Proceedingsof
the44thIEEEConferenceonDecisionandControl,andtheEuropeanControlConference2005,Sevilla,Spain,pp.22782283.
[12] Smagorinsky J, General Circulation Experiments with the Primitive Equations. Monthly Weather Review. 91 (3): 99164,
(1963).
[13] Deardorff J, A numerical study of three-dimensional turbulent channel flow at large Reynolds numbers. Journal of Fluid
Mechanics.41(2):453480,(1970).
[14] Hynes JT, Deutch JM, Non-Equilibrium Problems - Projection Operator Techniques. Physical Chemistry - An Advanced
Treatise,Vol.XIB,Chapter11,NewYorkAcademicPress,(1975).
[15] MoriH,Transport,collectivemotionandBrownianmotion.Prog.Theor.Phys.33,423450,(1965).
[16] ZwanzigR,NonequilibriumStatisticalMechanics,(2001).
[17] ZwanzigR,NonlineargeneralizedLangevinequations.J.Stat.Phys.9,215220.(1973).
[18] Givon D, Kupferman R, Stuart A, ”Extracting macroscopic dynamics: model problems and algorithms”, Nonlinearity
17:R55R127,(2004).
[19] Darve E, Solomon J, Amirali K, Computing generalized Langevin equations and generalized FokkerPlanck equations.
10.1073/pnas.0902633106,(2009).
[20] EvansD,MorrissG,StatisticalMechanicsofNonequilibriumLiquids.AcademicPress,London,(1990).
[21] ChorinA,HaldO,KupfermanR,OptimalPredictionwithmemory.Phys.D,(2002),pp.239-257.
[22] Chorin A and Stinis P, Problem reduction, renormalization, and memory. Commun. Appl. Math. Comput. Sci., vol. 1, pp.
1-27,(2005).
[23] ChorinAJ,HaldO,StochasticToolsforMathematicsandScience.Springer(2009).
[24] ChorinAJ,HaldO,KupfermanR,OptimalpredictionandtheMori-Zwanzigrepresentationofirreversibleprocesses.Proc.
NatlAcad.Sci.,Vol.97,No.(doi:10.1073/pnas.97.7.2968),(2000),pp.2968297.
[25] MezicI,SpectralPropertiesofDynamicalSystems,ModelReductionandDecompositions.NonlinearDynamics,(2005)41:
309325.
[26] MarkoBudiiM,MohrR,MeziI,AppliedKoopmanism.Chaos22,047510(2012).
[27] Givon D, Hald O H, Kupferman R, Existence Proof for Orthogonal Dynamics and the Mori-Zwanzig Formalism. Israel
JournalofMathematics,(2005),pp.221241.
[28] StinisP,RenormalizedMoriZwanzig-reducedmodelsforsystemswithoutscaleseparation.Proc.R.Soc.A471,(2015).
[29] StinisP,HigherorderMori-ZwanzigmodelsfortheEulerequations.SIAMMultiscaleModel.Simul.6,741-760,(2007).
[30] BernsteinD,OptimalpredictionofBurgers’sequation.Multis.Model.Simul.6,27,(2007).
[31] Stinis P, Stochastic Optimal Prediction for the Kuramoto–Sivashinsky Equation. Multiscale Model. Simul., 2(4), 580612,
(2006).
[32] ParishE,DuraisamyK,ReducedOrderModelingofTurbulentFlowsUsingStatisticalCoarse-graining.53rdAIAAAerospace
SciencesMeeting,(13-17June2016),Washington,D.C
[33] Prigogine,fromBeingtoBecoming:timeandComplexityinthePhysicalSciences.Newyork:W.H.FreemanandCompany,
(1980).
[34] PazyA,SemigroupsofLinearOperatorsandApplicationstoPartialDifferentialEquations.AppliedMathematicalSciences
44,(1983).
[35] Li Y, Wang Z, A Priori and A Posteriori Evaluations of Subgrid Stress Models with the Burgers Equation. 53rd AIAA
AerospaceSciencesMeeting,Kissimmee,Florida,(2015).
[36] HymanJM,NicolaenkoB,TheKuramoto-Sivanshinskyequation: abridgebetweenpartialdifferentialequationsanddy-
namicalsystem.PhysicaD,18(1986),113-126.
[37] NicolaenkoB,ScheurerB,TemamB,SomeglobaldynamicalpropertiesoftheKuramoto-Sivashinskyequation: nonlinear
stabilityandattractors.PhysicaD,16(1985),155-183.
[38] CoxSM,MatthewsPC,ExponentialTimeDifferencingforStiffSystems.JournalofComputationalPhysicsVol.176,pp.
430455,(2002).
[39] KassamA,Trefethen,L,Fourth-ordertime-steppingforstiffPDEs.J.Sci.Comput.,Vol.26,No.4,pp.12141233,(2005).
27