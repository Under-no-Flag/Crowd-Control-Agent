AN EFFICIENT METHOD FOR GOAL-ORIENTED LINEAR BAYESIAN
OPTIMAL EXPERIMENTAL DESIGN: APPLICATION TO OPTIMAL SENSOR
PLACEMENT ∗
KEYI WU†, PENG CHEN‡, AND OMAR GHATTAS‡
Abstract. Optimalexperimentaldesign(OED)playsanimportantroleintheproblemofidentifyinguncertainty
withlimitedexperimentaldata. Inmanyapplications,weseektominimizetheuncertaintyofapredictedquantity
of interest (QoI) based on the solution of the inverse problem, rather than the inversion model parameter itself.
In these scenarios, we develop an efficient method for goal-oriented optimal experimental design (GOOED) for
large-scale Bayesian linear inverse problem that finds sensor locations to maximize the expected information gain
(EIG) for a predicted QoI. By deriving a new formula to compute the EIG, exploiting low-rank structures of two
appropriateoperators,weareabletoemployanonline-offlinedecompositionschemeandaswappinggreedyalgorithm
to maximize the EIG at a cost measured in model solutions that is independent of the problem dimensions. We
provide detailed error analysis of the approximated EIG, and demonstrate the efficiency, accuracy, and both data-
andparameter-dimensionindependenceoftheproposedalgorithmforacontaminanttransportinverseproblemwith
infinite-dimensionalparameterfield.
Key words. optimalexperimentaldesign,goal-oriented,Bayesianinverseproblems,low-rankapproximations
AMS subject classifications. 62K05,35Q62,62F15,35R30,35Q93,65C60,90C27
1. Introduction. Optimizing the acquisition of data—e.g., what, where, and when to mea-
sure,whatexperimentstorun—tomaximizeinformationgainedfromthedataisafundamentaland
ubiquitousproblemacrossallofthenaturalandsocialsciences,engineering,medicine,andtechnol-
ogy. Justthreeimportantexamplesincludeoptimalobservingsystemdesignforoceanclimatedata
[37], optimal sensor placement for early warning of tsunami waves [25], and optimal experimental
design to accelerate MRI imaging [9]. Bayesian optimal experimental design (BOED)—including
formulations as active learning, Bayesian optimization, and sensor placement—provides a proba-
bilistic framework to maximize the expected information gain (EIG) or mutual information (MI)
for uncertain parameters or related quantities of interest [15]. However, evaluating the EIG re-
mains prohibitive for large-scale, complex models, due to the need to compute double integrals
with respect to both parameter and data distributions. Recently, advances in efficiently evaluating
the EIG and optimizing the design have been achieved using methods based on posterior Laplace
approximation-based EIG estimation [36], myopic posterior sampling for adaptive goal-oriented
BOED [34], EIG estimation by variational inference for BOED [27], BOED for implicit models by
neural EIG estimation [35], and sequential BOED with variable cost structure [45].
Interest has intensified in extending BOED to the case of experiments on, or observations of,
complex physical systems, since these can be very expensive (e.g., satellite trajectories, subsurface
∗SubmittedtotheeditorsDATE.
Funding: ThisresearchwaspartiallyfundedbyDOEASCRDE-SC0019303andDE-SC0021239,DODMURI
FA9550-21-1-0084,andNSFDMS-2012453.
†DepartmentofMathematics,TheUniversityofTexasatAustin,TX(keyiwu@math.utexas.edu).
‡Oden Institute for Computational Engineering and Sciences, The University of Texas at Austin, TX
(peng@oden.utexas.edu,omar@oden.utexas.edu).
1
This manuscript is for review purposes only.
2202
naJ
5
]CO.htam[
2v72660.2012:viXra

2 K.WU,P.CHEN,ANDO.GHATTAS
wells, ocean-bottom acoustic sensors). Such physical systems are typically modeled by partial
differential equations (PDEs), which are expensive to solve and often contain infinite-dimensional
parameter fields and large numbers of design variables. This presents fundamental challenges to
conventional BOED methods, which require prohibitively large numbers of (PDE) model solves.
Several different classes of methods have been developed to tackle these computational challenges
by exploiting (1) sparsity by polynomial chaos approximation of parameter-to-observation maps
[29, 30, 31], (2) intrinsic low dimensionality by low-rank approximation of (prior-preconditioned
and data-informed) operators [2, 1, 3, 41, 23, 8], and (3) decomposibility by offline (for model-
constrained EIG approximation)–online (for design optimization) decomposition [43].
Here,wefocusongoal-oriented optimalexperimentaldesign(GOOED)forlarge-scaleBayesian
inverse problems, in the context of optimal sensor placement. That is, we seek optimal sensor lo-
cations that maximize the information gained from the sensors, not about the model parameters,
but (of greater practical interest) for a posterior model-predictive goal. In particular, we con-
sider linear parameter-to-observable (PtO) maps governed by expensive models (e.g., PDEs) with
high-dimensional uncertain parameters (e.g., infinite-dimensional before discretization). In [8], a
gradient-based optimization method is developed to solve the linear GOOED problem to find the
optimal sensor locations. However, in each of the possibly very large number of iterations, many
model evaluations have to be performed, which makes the algorithm prohibitive if each model
evaluation (e.g., solving PDEs) is very expensive.
Contributions. We propose a fast and scalable method for high-dimensional and Bayesian
GOOED problems governed by large-scale, expensive-to-solve models. To overcome the curse-of-
dimensionality with respect to both parameter and data dimensions, we propose a new computa-
tionalframeworkfortheEIGwithCholeskyfactorizationandexploittheintrinsiclow-dimensionality
of the data- and parameter-informed operators. The low-rank properties are revealed by Jacobians
andHessiansofthePtOmap,ashasbeendoneformodelreductionforsamplinganddeeplearning
[10,16,6,38], Bayesianinference[13,14,19,21,22,17], optimizationunderuncertainty[4,20,18],
and BOED [2, 3, 23, 41, 8, 43]. We use a randomized algorithm for the low-rank approximations,
whichrequireonlyasmallanddimension-independentnumberoflarge-scalemodelevaluationsand
we provide a detailed error analysis for the approximated EIG. Moreover, with the proposed EIG
framework, we are able to adopt an efficient offline-online decomposition to solve the optimization
problem, where in the offline stage the model-constrained low-rank approximations are performed
just once, while in the online stage the design optimization is performed free of model evaluations.
Furthermore, for the design optimization, we use a swapping greedy algorithm that first constructs
an initial set of sensors using leverage scores, and then swaps the chosen sensors with other candi-
dates until certain convergence criteria are met. Finally, we demonstrate the efficiency, accuracy,
anddimensionindependence(withrespecttobothdataandparameters)oftheproposedalgorithm
for a contaminant transport inverse problem with infinite-dimensional parameter field.
We present background on BOED in section 2, propose our computational framework for
GOOED in section 3, and report results on experiments in section 4.
2. Background.
This manuscript is for review purposes only.

ANEFFICIENTMETHODFORGOOED 3
2.1. Linear Bayesian inverse problem. We consider a general linear model
| (2.1) |     |     |     |     | y=Fm+(cid:15), |     |     |     |     |     |
| ----- | --- | --- | --- | --- | -------------- | --- | --- | --- | --- | --- |
y∈Rdy
where is a d y -dimensional observational data vector corrupted by additive Gaussian noise
(cid:15)∈N(0,Γ )withzeromeanandcovarianceΓ ∈Rdy×dy, m∈Rdm isad -dimensionaluncertain
|     | n   |     |     |     |     | n   |     |     | m   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
parametervector, andF:Rdm (cid:55)→Rdy isalinearPtOmap. Asaspecificcase, misadiscretization
(e.g., by finite element method) of an infinite-dimensional parameter field in a model described by
PDEs,whileFisimplicitlygivenbysolvingthePDEmodel. Inthiscase,theparameterdimension
| is typically | very | high, | O(106−109) | for | practical | applications. |     |     |     |     |
| ------------ | ---- | ----- | ---------- | --- | --------- | ------------- | --- | --- | --- | --- |
We assume a Gaussian prior m ∼ N(m ,Γ ) with mean m and covariance Γ for the
|           |        |         |     |     |     | pr pr    |     | pr       |     | pr  |
| --------- | ------ | ------- | --- | --- | --- | -------- | --- | -------- | --- | --- |
| parameter | m with | density |     |     |     |          |     |          |     |     |
|           |        |         |     |     |     | (cid:18) |     | (cid:19) |     |     |
1
| (2.2) |     |     |     | π (m)∝exp |     | − ||m−m | ||2   | ,   |     |     |
| ----- | --- | --- | --- | --------- | --- | ------- | ----- | --- | --- | --- |
|       |     |     |     | pr        |     | 2       | pr Γ− | 1   |     |     |
pr
where ||m−m ||2 :=(m−m )TΓ−1(m−m ). Then by Bayes’ rule the posterior density of
|     | pr  | Γ− 1 |     | pr  | pr  | pr  |     |     |     |     |
| --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
pr
m satisfies
| (2.3)  |            |        |            | π (m|y)∝π |                    | (y|m)π    | (m). |     |     |     |
| ------ | ---------- | ------ | ---------- | --------- | ------------------ | --------- | ---- | --- | --- | --- |
|        |            |        |            | post      |                    | like      | pr   |     |     |     |
| Here π | like (y|m) | is the | likelihood | function  | that               | satisfies |      |     |     |     |
| (2.4)  |            |        |            | π         | (y|m)∝exp(−Φ(m,y)) |           |      |     |     |     |
like
| under | Gaussian | noise (cid:15)∈N(0,Γ |     | ) , where | the | potential |     |     |     |     |
| ----- | -------- | -------------------- | --- | --------- | --- | --------- | --- | --- | --- | --- |
n
1
||Fm−y||2
| (2.5) |     |     |     | Φ(m,y):= |     |     | .    |     |     |     |
| ----- | --- | --- | --- | -------- | --- | --- | ---- | --- | --- | --- |
|       |     |     |     |          |     | 2   | Γ− 1 |     |     |     |
n
Under the assumption of Gaussian prior and Gaussian noise, the posterior of m is also Gaussian
N(m ,Γ ) with mean m = Γ (F∗Γ−1y + Γ−1m ) and covariance Γ = (H +
| map | post |     |     | post | post | n   | pr pr |     |     | post m |
| --- | ---- | --- | --- | ---- | ---- | --- | ----- | --- | --- | ------ |
Γ−1)−1,
pr where
=F∗Γ−1F
| (2.6) |     |     |     |     | H m |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n
is the (data-misfit) Hessian of the potential Φ(m,y), and F∗ is the adjoint of F, e.g., by solving
| the adjoint | PDE      | model.  |     |              |     |         |     |     |     |     |
| ----------- | -------- | ------- | --- | ------------ | --- | ------- | --- | --- | --- | --- |
| 2.2.        | Bayesian | optimal |     | experimental |     | design. |     |     |     |     |
2.2.1. Expected information gain. The expected information gain (EIG) is defined as the
expected (with respect to data) Kullback-Leibler (KL) divergence between the posterior and the
prior distributions,
| (2.7) |                   |     |            | Ψ:=E | [D  | (π       | (·|y)(cid:107)π )], |     |     |     |
| ----- | ----------------- | --- | ---------- | ---- | --- | -------- | ------------------- | --- | --- | --- |
|       |                   |     |            |      | y   | KL post  | pr                  |     |     |     |
| where | the KL divergence |     | is defined | as   |     |          |                     |     |     |     |
|       |                   |     |            |      |     | (cid:90) | (cid:18) (cid:19)   |     |     |     |
dπ
| (2.8) |     |     |     | D (π    | (cid:107)π ):= | ln  | post dπ | .    |     |     |
| ----- | --- | --- | --- | ------- | -------------- | --- | ------- | ---- | --- | --- |
|       |     |     |     | KL post | pr             |     |         | post |     |     |
dπ pr
|     |     |     | This | manuscript | is  | for review | purposes | only. |     |     |
| --- | --- | --- | ---- | ---------- | --- | ---------- | -------- | ----- | --- | --- |

| 4   |     |     |     |     | K.WU,P.CHEN,ANDO.GHATTAS |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | --- | --- |
ForaBayesianlinearinverseproblemasformulatedinsubsection2.1, theEIGΨadmitstheclosed
form [1]
|       |     |     |     |     |     | 1      | (cid:16) | (cid:17)     |     |     |
| ----- | --- | --- | --- | --- | --- | ------ | -------- | ------------ | --- | --- |
| (2.9) |     |     |     |     | Ψ=  | logdet | I m      | +H(cid:101)m | ,   |     |
2
|     |     |     |     |     |     |     |     |     | 1 1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
where I is an identity matrix of size d ×d , and H(cid:101)m :=Γ p2r H Γ p2r is the prior-preconditioned
|         | m    |          |      |      |     | m m                |     |     | m   |     |
| ------- | ---- | -------- | ---- | ---- | --- | ------------------ | --- | --- | --- | --- |
| Hessian | that | includes | both | data | and | prior information. |     |     |     |     |
2.2.2. BOED for sensor placement. We consider an optimal sensor placement problem.
}d
Assume we have a collection of d candidate sensors {s i . We need to choose a much smaller
i=1
numberr <dofsensors(duetoalimitedbudgetorphysicalconstraints)atwhichdataarecollected.
TheOEDproblemseekstofindthebestsensorcombinationfromthecandidates. WeuseaBoolean
Rr×d
design matrix W ∈ W ⊂ to represent sensor placement such that W ij = 1 if the i-th sensor
| is placed |     | at the j-th | candidate | location, |         | i.e.,    |        |          |         |     |
| --------- | --- | ----------- | --------- | --------- | ------- | -------- | ------ | -------- | ------- | --- |
|           |     |             |           |           |         | d        |        | r        |         |     |
|           |     |             |           |           |         | (cid:88) |        | (cid:88) |         |     |
| (2.10)    |     |             |           | W ij      | ∈{0,1}, | W        | ij =1, | W ij     | ∈{0,1}. |     |
|           |     |             |           |           |         | j=1      |        | i=1      |         |     |
We assume that the observational noise for the d candidate sensors is uncorrelated, with co-
variance
Γd =diag(σ2,...,σ2).
(2.11)
|     |     |     |     |     |     | n   | 1   | d   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(W)=WΓdWT,
Asaresult,foranydesignW withthecovariancefortheobservationnoise(cid:15)asΓ n
n
we have
| (2.12) |     |     |     |     | Γ−1(W)=W(Γd)−1WT. |     |     |     |     |     |
| ------ | --- | --- | --- | --- | ----------------- | --- | --- | --- | --- | --- |
|        |     |     |     |     |                   | n   |     | n   |     |     |
Denoting by F the PtO map using all d candidate sensors, we have the design-specific PtO map
d
| (2.13) |     |     |     |     |     | F(W)=WF |     | ,   |     |     |
| ------ | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- |
d
with its adjoint F∗ = F∗WT. We can now state the OED problem as: find an optimal design
d
| W      | ∈W such | that |     |     |     |                |     |     |     |     |
| ------ | ------- | ---- | --- | --- | --- | -------------- | --- | --- | --- | --- |
| (2.14) |         |      |     |     |     | W =argmaxΨ(W). |     |     |     |     |
W∈W
3. Goal-oriented optimal experimental design. The classical OED problem seeks a de-
sign that maximizes the information gain for the parameter vector m. In this work, we consider a
goal-orientedoptimalexperimentaldesign(GOOED)problemthatmaximizestheinformationgain
of a predicted quantity of interest (QoI) ρ ∈ Rp, which is assumed to be a linear function of the
| parameter |     | m,  |     |     |     |       |     |     |     |     |
| --------- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
| (3.1)     |     |     |     |     |     | ρ=Pm, |     |     |     |     |
whereP:Rdm (cid:55)→Rdρ isalinearmapthattypicallyinvolvesmodelevaluation(e.g.,solvingPDEs).
Due to linearity, the prior distribution of ρ is Gaussian N(ρ ,Σ ) with mean ρ = Pm and
|     |     |     |     |     |     |     |     | pr  | pr  | pr pr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- |
|     |     |     |     | P∗, | P∗  |     |     |     |     |       |
covariance Σ pr =PΓ pr where is the adjoint of P. Moreover, the posterior distribution of ρ
is also Gaussian N(ρ ,Σ ) with mean ρ =Pm and covariance Σ =PΓ P∗.
|     |     |     | post | post |            | post |            | post     |       | post post |
| --- | --- | --- | ---- | ---- | ---------- | ---- | ---------- | -------- | ----- | --------- |
|     |     |     |      | This | manuscript | is   | for review | purposes | only. |           |

ANEFFICIENTMETHODFORGOOED 5
3.1. Expected information gain for GOOED. To construct an expression for EIG for
GOOED, we first introduce Proposition 3.1 [42], which relates the observational data y and the
QoI ρ.
|       | Proposition |        | 3.1.                  | Model (2.1)  | and  | QoI    | (3.1) lead | to      |      |     |
| ----- | ----------- | ------ | --------------------- | ------------ | ---- | ------ | ---------- | ------- | ---- | --- |
| (3.2) |             |        |                       |              |      | y=FP   | † ρ+η,     |         |      |     |
| where | P :=Γ       | P∗Σ−1, |                       | and η ∼N(0,Γ |      | ) with |            |         |      |     |
|       | †           | pr     | pr                    |              |      | η      |            |         |      |     |
| (3.3) |             |        |                       | Γ :=Γ        | +F(Γ |        | −Γ         | P∗Σ−1PΓ | )F∗, |     |
|       |             |        |                       | η            | n    | pr     | pr         | pr      | pr   |     |
|       |             |        | Cov[(cid:15)]+Cov[F(I |              |      |        |            | Cov     |      |     |
or equivalently Γ η = m −P † P)m], with as covariance. Moreover, ρ and η
are independent.
| Thus, | the EIG | for | ρ can | be obtained | analogously |        | to       | (2.9),          |          |     |
| ----- | ------- | --- | ----- | ----------- | ----------- | ------ | -------- | --------------- | -------- | --- |
|       |         |     |       |             |             | 1      | (cid:16) |                 | (cid:17) |     |
|       |         |     |       | Ψρ(W)=      |             |        |          | ρ               |          |     |
| (3.4) |         |     |       |             |             | logdet | I        | +H(cid:101) (W) | ,        |     |
|       |         |     |       |             |             | 2      | ρ        | m               |          |     |
where I is an identity matrix of size d ×d , and H(cid:101)ρ (W)=Σ 1 Hρ (W)Σ 1 , with Hρ (W) given
|     | ρ   |     |     |     | ρ   | ρ   |     | m   | p2r m p2r | m   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- |
by
| (3.5) |     |     |     | Hρ  | (W)=(F(W)P |     | )∗Γ−1(W)F(W)P |     | .   |     |
| ----- | --- | --- | --- | --- | ---------- | --- | ------------- | --- | --- | --- |
|       |     |     |     | m   |            |     | †             | η   | †   |     |
3.2. Offline-online decomposition for EIG Ψρ. The EIG Ψρ(W) depends on W through
F(W) given in (2.13), which involves expensive model evaluations (e.g., PDE solutions). Since
Ψρ(W)mustbeevaluatedrepeatedlyinthecourseofmaximizingEIG,theserepeatedmodelevalu-
ationswouldbeprohibitive. Tocircumventthisproblem,weproposeanoffline-onlinedecomposition
scheme,wheremodel-constrainedcomputationofquantitiesthatareindependentofW isperformed
offline a single time, and the online design optimization is free of any model evaluations. The key
| result | permitting |     | this decomposition |     | is  | given | in the following |     | theorem. |     |
| ------ | ---------- | --- | ------------------ | --- | --- | ----- | ---------------- | --- | -------- | --- |
Theorem 3.2. For each design W ∈ W, the goal-oriented EIG Ψρ(W) given in (3.4) can be
| computed | as  |     |     |     |     |     |     |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1
|       |     |     |     | Ψρ(W)= |     |        | (cid:0) +LTWHρWTL |     | (cid:1) |     |
| ----- | --- | --- | --- | ------ | --- | ------ | ----------------- | --- | ------- | --- |
| (3.6) |     |     |     |        |     | logdet | I r               |     | ,       |     |
|       |     |     |     |        |     | 2      |                   |     | d       |     |
Hρ
| where | I r is | an identity |     | matrix of | size r×r, |     | is given | by  |     |     |
| ----- | ------ | ----------- | --- | --------- | --------- | --- | -------- | --- | --- | --- |
d
Hρ
| (3.7) |            |     |              |               | :=F | Γ   | P∗Σ−1PΓ | F∗, |     |     |
| ----- | ---------- | --- | ------------ | ------------- | --- | --- | ------- | --- | --- | --- |
|       |            |     |              |               | d   | d   | pr pr   | pr  | d   |     |
| and   | L is given | by  | the Cholesky | factorization |     | Γ−1 | =LLT.   |     |     |     |
η
Proof. To start with, we introduce the Weinstein-Aronszajn identity in Proposition 3.3 which
| is proven | in  | [40]. |     |     |     |     |     |     |     |     |
| --------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
Proposition 3.3. Let A and B be matrices of size m×n and n×m respectively, then
| (3.8) |     |     |     | det(I           |     | +BA)=det(I |            | +AB).    |       |     |
| ----- | --- | --- | --- | --------------- | --- | ---------- | ---------- | -------- | ----- | --- |
|       |     |     |     |                 | n×n |            |            | m×m      |       |     |
|       |     |     |     | This manuscript |     | is         | for review | purposes | only. |     |

6 K.WU,P.CHEN,ANDO.GHATTAS
Considering the design problem defined in subsection 2.2.2, for each design with design matrix W,
we have
(3.9) F(W)=WF ,and Γ (W)=WΓdWT.
d n n
We can then reformulate Ψρ with the definition in (3.4) as
1
Ψρ(W)= logdet(I+H(cid:101) ρ )
2 m
(3.10)
= 1 2 logdet(I+Σ p 1 2r (WF d P † )∗Γ− η 1(W)(WF d P † )Σ p2 1 r ).
where
Γ (W)=Γ (W)+F(W)(Γ −Γ P∗Σ−1PΓ )F∗(W)
η n pr pr pr pr
=WΓdWT +WF (Γ −Γ P∗Σ−1PΓ )F∗WT
n d pr pr pr pr d
=W(Γd+F (Γ −Γ P∗Σ−1PΓ )F∗)WT
n d pr pr pr pr d
=W(Γd+ F Γ F∗ −F Γ P∗Σ−1PΓ F∗)WT
n d pr d d pr pr pr d
(3.11) (cid:124) (cid:123)(cid:122) (cid:125) (cid:124) (cid:123)(cid:122) (cid:125)
:=Hd∈Rd×d :=Hρ
d
∈Rd×d
=W(Γd+H −Hρ)WT
n d d
(cid:124) (cid:123)(cid:122) (cid:125)
:=∆Hd
=W(Γd+∆H )WT.
n d
To this end, we have
Ψ(W)= 1 2 logdet (cid:16) I+Σ p 1 2r (WF d P † )∗Γ− η 1(W)(WF d P † )Σ p2 1 r (cid:17)
 
= 1 2 logdet  I+Σ p2 1 r (WF d P † )∗LLT(WF d P † )Σ p 1 2r  
(cid:124) (cid:123)(cid:122) (cid:125)(cid:124) (cid:123)(cid:122) (cid:125)
A B
 
= 1 2 logdet  I+LT(WF d P † )Σ p2 1 r Σ p 1 2r (WF d P † )∗L 
(3.12) (cid:124) (cid:123)(cid:122) (cid:125)(cid:124) (cid:123)(cid:122) (cid:125)
B A
= 1 logdet (cid:0) I+LT(WF P )Σ (WF P )∗L (cid:1)
2 d † pr d †
= 1 logdet (cid:0) I+LTWF Γ P∗Σ−1Σ Σ−1PΓ F∗WTL (cid:1)
2 d pr pr pr pr pr d
= 1 logdet (cid:0) I+LTWF Γ P∗Σ−1PΓ F∗WTL (cid:1)
2 d pr pr pr d
= 1 logdet (cid:0) I+LTWHρWTL (cid:1) ,
2 d
where we use the Cholesky decomposition Γ−1 = LLT in the second equality, Proposition 3.3 in
η
the third, definition of P from (3.2) in the fifth, and definition of Hρ from (3.7) in the last.
† d
This manuscript is for review purposes only.

ANEFFICIENTMETHODFORGOOED 7
Note that Γ defined in (3.3) can be equivalently written as
η
(3.13) Γ (W)=W (cid:0) Γd+H −Hρ(cid:1) WT,
η n d d
whereH :=F Γ F∗. HenceevaluationofΨρ(W)canbedecomposedasfollows: (1)constructthe
d d pr d
model-constrainedmatricesH andHρ offlinejustonce;and(2)foreachW intheonlineoptimiza-
d d
tion process, assemble a small (r×r) matrix Γ (W) by (3.13), compute a Cholesky factorization
η
Γ−1 =LLT, and assemble Ψρ(W) by (3.6), which are all free of the expensive model evaluations.
η
Note that H ∈Rd×d and Hρ ∈Rd×d are large matrices when we have a large number of can-
d d
didate sensors d(cid:29)1. Moreover, their construction involves expensive model evaluations when the
parameters are high-dimensional, d (cid:29)1, e.g., by solving PDEs. Therefore, it is computationally
m
not practical to directly compute and store these matrices. Fortunately, the intrinsic ill-posedness
of high-dimensional Bayesian inverse problems—data inform only a low-dimensional subspace of
parameterspace,e.g.,[32,13,39,26,7]—suggeststhatthesematricesarelikelylowrankorexhibit
rapid spectral decay. We exploit this property and construct low-rank approximations of Hρ and
d
H −Hρ in the next section.
d d
3.3. Low-rank approximation. Let ∆H :=H −Hρ, where Hρ and H are given in (3.7)
d d d d d
and(3.13)andintegratedata,parameter,andQoIinformation. NotingthatHρ and∆H areboth
d d
symmetric, we compute their low-rank approximation for given tolerances (cid:15) ,(cid:15) >0 as
ζ λ
(3.14) Hˆρ =U Z UT and ∆Hˆ =V Λ VT,
d k k k d l l l
where (U ,Z ) represent the k dominant eigenpairs of Hρ with Z =diag(ζ ,...,ζ ) such that
k k d k 1 k
(3.15) ζ ≥ζ ≥···≥ζ ≥(cid:15) ≥ζ ···≥ζ ;
1 2 k ζ k+1 d
and (V ,Λ ) represent the l dominant eigenpairs of ∆H with Λ =diag(λ ,...,λ ) such that
l l d l 1 l
(3.16) λ ≥λ ≥···≥λ ≥(cid:15) ≥λ ≥···≥λ .
1 2 l λ l+1 d
For the low-rank approximation, we employ a randomized SVD algorithm [28], which requires only
O(k) and O(l) model evaluations, respectively. In practice, k,l(cid:28)d. More details on the algorithm
applied to the example problem in section 4 can be found in Appendix A.
(cid:16) (cid:17)
With Γˆ (W):=W Γd+∆Hˆ WT as an approximation of Γ (W) in (3.3), we compute the
η n d η
Cholesky factorization Γˆ−1 =LˆLˆT. Then we can define an approximate EIG as
η
1 (cid:16) (cid:17)
(3.17) Ψˆρ(W):= logdet I +LˆTWHˆρWTLˆ .
2 r d
The following theorem quantifies the approximation error.
Theorem 3.4. For any design W ∈W, the error for the goal-oriented EIG Ψρ(W) in (3.6) by
its approximation Ψˆρ(W) in (3.17) can be bounded by
d
|Ψρ(W)−Ψˆρ(W)|≤ 1 (cid:88) log(1+ζ /σ2 )
2 i min
i=k+1
(3.18)
k
1 (cid:88)
+ log(1+λ ζ /σ4 ),
2 i 1 min
i=l+1
This manuscript is for review purposes only.

8 K.WU,P.CHEN,ANDO.GHATTAS
where σ2 :=min(σ2,...,σ2) as defined in (2.11).
min 1 d
Proof. We first introduce necessary properties that are proven in [43] for Proposition 3.5, [5]
for Proposition 3.6 and [44] for Proposition 3.7.
Proposition 3.5. Let A and B be matrices of size m×n and n×m respectively, then AB and
BA have the same non-zero eigenvalues.
Proposition 3.6. LetA,B ∈Cn×n beHermitianpositivesemidefinitewithA≥B (i.e., A−B
is Hermitian positive semidefinite), then
(3.19) 0≤logdet(I+A)−logdet(I+B)≤logdet(I+A−B).
Proposition 3.7. Let f :R →R be a continuous function that is differentiable on R (with
+ +
x ≥ 0 for x ∈ R ). If the function x (cid:55)→ xf(cid:48)(x) is monotonically increasing on R . Then for any
+ +
matrices A,B ∈Rn×m, it holds that
n n
(cid:88) (cid:88)
(3.20) f(υ (ABT))≤ f(υ (A)υ (B))
i i i
i=1 i=1
where υ (·) denotes the singular values of matrices sorted in non-increasing order.
i
Lemma 3.8. Let A∈Rn×m,B ∈Rm×m, ATA and B are Hermitian positive semidefinite, then
m
(cid:88)
(3.21) logdet(I+ABAT)≤ log(1+υ (ATA)υ (B)).
i i
i=1
Proof. Since logdet(I +ABAT) = (cid:80)n log(1+υ (ABAT)) = (cid:80)n log(1+υ2(AB1/2)), let
i=1 i i=1 i
f(x)=log(1+x2), which satisfies Proposition 3.7, we have
n n m
(cid:88) (cid:88) (cid:88)
(3.22) log(1+υ2(AB1/2))≤ log(1+υ2(A)υ2(B1/2))= log(1+υ (ATA)υ (B)).
i i i i i
i=1 i=1 i=1
Denote the eigenvalue decompositions of Hρ and ∆H as
d d
(3.23) Hρ =U Z UT +U Z UT, and ∆H =V Λ VT +V Λ VT,
d k k k ⊥ ⊥ ⊥ d l l l ⊥ ⊥ ⊥
where (Z ,U ),(V ,Λ ) represent the dominant eigenpairs, and (Z ,U ),(V ,Λ ) represent the
k k l l ⊥ ⊥ ⊥ ⊥
remaining eigenpairs. By triangle inequality, we have
(3.24)
|Ψρ(W)−Ψˆρ(W)|=| 1 logdet (cid:0) I +LTWHρWTL (cid:1) − 1 logdet (cid:16) I +LˆTWHˆρWTLˆ (cid:17) |
2 r×r d 2 r×r d
≤| 1 logdet (cid:0) I +LTWHρWTL (cid:1) − 1 logdet (cid:16) I +LTWHˆρWTL (cid:17) |
2 r×r d 2 r×r d
(cid:124) (cid:123)(cid:122) (cid:125)
(a)
1 (cid:16) (cid:17) 1 (cid:16) (cid:17)
+| logdet I +LTWHˆρWTL − logdet I +LˆTWHˆρWTLˆ |.
2 r×r d 2 r×r d
(cid:124) (cid:123)(cid:122) (cid:125)
(b)
This manuscript is for review purposes only.

ANEFFICIENTMETHODFORGOOED 9
Wefirstlookat(a). ByProposition3.6andnotethat(Hρ−Hˆρ)=U Z UT isHermitianpositive
d d ⊥ ⊥ ⊥
semidefinite, we have
1 (cid:16) (cid:17)
(a)≤ logdet I +LTWHρWTL−LTWHˆρWTL
2 r×r d d
1 (cid:16) (cid:17)
(3.25) = logdet I +LTW(Hρ−Hˆρ)WTL
2 r×r d d
= 1 logdet (cid:0) I +LTWU Z UTWTL (cid:1) .
2 r×r ⊥ ⊥ ⊥
Then applying Proposition 3.3, we have
1 (cid:16) (cid:17)
(a)= logdet I +LTWU Z1/2Z1/2UTWTL
2 r×r ⊥ ⊥ ⊥ ⊥
1 (cid:16) (cid:17)
(3.26) = logdet I +Z1/2UTWTLLTWU Z1/2
2 (d−k)×(d−k) ⊥ ⊥ ⊥ ⊥
1 (cid:16) (cid:17)
= logdet I +Z1/2UTWT(W(Γd+∆H )WT)−1WU Z1/2 .
2 (d−k)×(d−k) ⊥ ⊥ n d ⊥ ⊥
Applying Lemma 3.8, let A=Z1/2UTWT,B =(W(Γd+∆H )WT)−1, we have
⊥ ⊥ n d
(a)≤
1(cid:88)
log(1+υ (WU Z1/2Z1/2UTWT)υ ((W(Γd+∆H )WT)−1))
2 i ⊥ ⊥ ⊥ ⊥ i n d
i
(3.27)
1(cid:88)
= log(1+υ (WU Z UTWT)υ ((W(Γd+∆H )WT)−1)).
2 i ⊥ ⊥ ⊥ i n d
i
ByProposition3.1,∆H =Cov[F (I−P P)m],isacovariancematrix,thusispositivesemidefinite.
d d †
ThesmallesteigenvalueofΓd+∆H isgreaterthanthesmallesteigenvalueofΓd. Henceυ (W(Γd+
n d n i n
∆H )WT)) ≥ σ2 , i.e., υ ((W(Γd +∆H )WT)−1) ≤ 1/σ2 . Note that υ (WU Z UTWT) ≤
d min i n d min i ⊥ ⊥ ⊥
υ (U Z UT)=ζ . Thus we have
i ⊥ ⊥ ⊥ i
d
1 (cid:88)
(3.28) (a)≤ log(1+ζ /σ2 ).
2 i min
i=k+1
Then we turn to second part (b), with Proposition 3.3 and Proposition 3.6, we have
(3.29)
(b)=|− 1 logdet (cid:0) I +LTWU Z UTWTL (cid:1) + 1 logdet (cid:16) I +LˆTWU Z UTWTLˆ (cid:17) |
2 r×r k k k 2 r×r k k k
1 (cid:16) (cid:17) 1 (cid:16) (cid:17)
=|− logdet I +Z1/2UTWTLLTWU Z1/2 + logdet I +Z1/2UTWTLˆLˆTWU Z1/2 |
2 k×k k k k k 2 k×k k k k k
1 (cid:16) (cid:17)
≤ logdet I +Z1/2UTWTLˆLˆTWU Z1/2−Z1/2UTWTLLTWU Z1/2
2 k×k k k k k k k k k
1 (cid:16) (cid:17)
= logdet I +Z1/2UTWT(LˆLˆT −LLT)WU Z1/2
2 k×k k k k k
 
1
= logdetI +Z1/2UTWT ((W(Γd+∆Hˆ )WT)−1−(W(Γd+∆H )WT)−1)WU Z1/2.
2  k×k k k n d n d k k 
(cid:124) (cid:123)(cid:122) (cid:125)
(c)
This manuscript is for review purposes only.

10 K.WU,P.CHEN,ANDO.GHATTAS
Note that (A + B)−1 = A−1 − A−1B(A + B)−1, let A = W(Γd + ∆Hˆ )WT,B = W(∆H −
n d d
∆Hˆ )WT =WV Λ VTWT, we have
d ⊥ ⊥ ⊥
(3.30)
(A+B)−1 =(W(Γd+∆H )WT)−1
n d
=(W(Γd+∆Hˆ )WT)−1−(W(Γd+∆Hˆ )WT)−1WV Λ VTWT(W(Γd+∆H )WT)−1
n d n d ⊥ ⊥ ⊥ n d
⇒(c)=(W(Γd+∆Hˆ )WT)−1WV Λ VTWT(W(Γd+∆H )WT)−1
n d ⊥ ⊥ ⊥ n d
Then we can see that
(3.31)
1 (cid:16) (cid:17)
(b)≤ logdet I +Z1/2UTWT(W(Γd+∆Hˆ )WT)−1WV Λ VTWT(W(Γd+∆H )WT)−1WU Z1/2
2 k×k k k n d ⊥ ⊥ ⊥ n d k k
1 (cid:16) (cid:17)
= logdet I +Λ1/2VTWT(W(Γd+∆Hˆ )WT)−1WU Z1/2Z1/2UTWT(W(Γd+∆H )WT)−1WV Λ1/2
2 (d−l)×(d−l) ⊥ ⊥ n d k k k k n d ⊥ ⊥
1 (cid:16) (cid:17)
= logdet I +Λ1/2VTWT(W(Γd+∆Hˆ )WT)−1WU Z UTWT(W(Γd+∆H )WT)−1WV Λ1/2 .
2 (d−l)×(d−l) ⊥ ⊥ n d k k k n d ⊥ ⊥
Applying Lemma 3.8, we have
(3.32)
(b)≤
1(cid:88)
log(1+υ (WV Λ VTWT)υ ((W(Γd+∆Hˆ )WT)−1WU Z UTWT(W(Γd+∆H )WT)−1))
2 i ⊥ ⊥ ⊥ i n d k k k n d
i
k
1 (cid:88)
≤ log(1+λ ζ /σ4 ),
2 i 1 min
i=l+1
where we have used
υ ((W(Γd+∆Hˆ )WT)−1WU Z UTWT(W(Γd+∆H )WT)−1)
i n d k k k n d
(3.33)
≤v ((W(Γd+∆Hˆ )WT)−1)v (WU Z UTWT)v ((W(Γd+∆H )WT)−1)≤ζ /σ4
1 n d 1 k k k 1 n d 1 min
for i ≤ k in the last inequality. Note that it vanishes for i > k as Z has rank not larger than k.
k
Combining (3.28) and (3.32),
d k
(3.34) |Ψρ(W)−Ψˆρ(W)|≤(a)+(b)≤ 1 (cid:88) log(1+ζ /σ2 )+ 1 (cid:88) log(1+λ ζ /σ4 ).
2 i min 2 i 1 min
i=k+1 i=l+1
Weremarkthatwithrapiddecayoftheeigenvalues(ζ ) ofHˆρ and(λ ) of∆Hˆ ,theerror
k k≥1 d l l≥1 d
boundin(3.18)becomesverysmall. Moreover,thedecayratesareoftenindependentofthe(candi-
date) data dimension d and the parameter dimension d , as demonstrated in subsection 4.3. This
m
means that an arbitrarily-accurate EIG approximation can be constructed with a small number,
O(k+l), of model solves.
This manuscript is for review purposes only.

|     |     |     | ANEFFICIENTMETHODFORGOOED |     |     |     |     | 11  |
| --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- |
3.4. Swapping greedy optimization. Once the low-rank approximations of Hρ and ∆H
|     |     |     |     |     |     |     | d   | d   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
are constructed per (3.14), we obtain a fast method for evaluating the approximate EIG in (3.17),
withcertifiedapproximationerrorgivenbyTheorem3.4. Weemphasizethatthisfastcomputation
doesnotinvolveexpensivemodelevaluations(e.g.,large-scalePDEsolves)foranygivendesignW.
We now turn to the (combinatorial) optimization problem of finding the optimal design matrix W,
| (3.35) |     |     |     | W   | =argmaxΨˆρ(W). |     |     |     |
| ------ | --- | --- | --- | --- | -------------- | --- | --- | --- |
W∈W
We next introduce a swapping greedy algorithm to solve this problem requiring only evaluation of
Ψˆρ(W).
In contrast to classical greedy algorithms that sequentially find the optimal sensors one by one
(orbatchbybatch)[11,33],weextendaswappinggreedyalgorithmdevelopedforBOEDin[43]to
solvetheGOOEDproblem. Givenacurrentsensorset,itswapssensorswiththeremainingsensors
tomaximizetheapproximateEIGΨˆρ(W)untilconvergence.
|     |     |     |     |     |     | Toinitializethechosensensorset, |     | we  |
| --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- |
take advantage of the low-rank approximation Hˆρ in (3.14), which contains information from the
d
data (through F ), parameter (through Γ ), and QoI (through P), as can be seen from (3.7). In
|     |     | d   |     |     | pr  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
particular, the most informative sensors can be revealed by the rows of U with the largest norms,
k
or the leverage scores of Hρ [12]. More specifically, given a budget of selecting r sensors from d
d
candidate locations, we initialize the candidate set S0 = {s ,...,s } such that s , i = 1,...,r, is
|     |           |               |        |              |          | 1 r          | i   |     |
| --- | --------- | ------------- | ------ | ------------ | -------- | ------------ | --- | --- |
| the | row index | corresponding | to the | i-th largest | row norm | of U , i.e., |     |     |
k
| (3.36) |     |     | s i = | argmax||U | k (s,:)|| | 2 , i=1,...,r, |     |     |
| ------ | --- | --- | ----- | --------- | --------- | -------------- | --- | --- |
s∈S\Si−1
where U (s,:) is the s-th row of U , ||·|| is the Euclidean norm, and the set S ={s ,...,s }
|     | k   |     |     | k 2 |     |     | i−1 1 | i−1 |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- |
for i=2,3,..., and S =∅. Then at each step of a loop for t=1,...,r, we swap a sensor s from
|     |     | 0   |     |     |     |     |     | t   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
St−1
the current chosen sensor set with one from the candidate set such that the approximate EIG
| Ψˆρ(W) | evaluated | as in | (3.17) can | be maximized, | i.e.,  | we choose s∗ such that |     |     |
| ------ | --------- | ----- | ---------- | ------------- | ------ | ---------------------- | --- | --- |
|        |           |       |            | s∗            |        | Ψˆρ(W                  |     |     |
| (3.37) |           |       |            | =             | argmax | s ),                   |     |     |
s∈{st}∪(S\St−1)
where W is the design matrix corresponding to the sensor choice St−1 \{s }∪{s}. We repeat
|     | s   |     |     |     |     |     | t   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
the loop until a convergence criterion is met, e.g., the chosen S does not change or the difference
of the approximate EIG is smaller than a given tolerance. We summarize the swapping algorithm
| algorithm | in Algorithm |     | 3.1.            |     |               |                |     |     |
| --------- | ------------ | --- | --------------- | --- | ------------- | -------------- | --- | --- |
|           |              |     | This manuscript |     | is for review | purposes only. |     |     |

| 12        |     |            |     | K.WU,P.CHEN,ANDO.GHATTAS |     |           |     |
| --------- | --- | ---------- | --- | ------------------------ | --- | --------- | --- |
| Algorithm | 3.1 | A swapping |     | greedy algorithm         |     | for GOOED |     |
1: Input: low-rank approximations (3.14), a set S = {1,...,d} of d candidate sensors, a budget of r
| sensors    | to be | placed.    |        |             |            |         |     |
| ---------- | ----- | ---------- | ------ | ----------- | ---------- | ------- | --- |
| 2: Output: | the   | optimal    | sensor | set S∗ with | r sensors. |         |     |
| Initialize | S∗    | ={s ,...,s | }⊂S    | according   | to         | (3.36). |     |
| 3:         |       | 1          | r      |             |            |         |     |
S0
| 4: Set   | ={∅}.          |     |     |     |     |     |     |
| -------- | -------------- | --- | --- | --- | --- | --- | --- |
| 5: while | S∗ (cid:54)=S0 | do  |     |     |     |     |     |
S0 ←S∗.
6:
| 7: for | t=1,...,r | do           |     |         |     |     |     |
| ------ | --------- | ------------ | --- | ------- | --- | --- | --- |
|        | Choose    | s∗ according | to  | (3.37). |     |     |     |
8:
| 9:      | Update | St ←(St−1\{s |     | t })∪{s∗}. |     |     |     |
| ------- | ------ | ------------ | --- | ---------- | --- | --- | --- |
| 10: end | for    |              |     |            |     |     |     |
S∗ ←Sr.
11: Update
12: end while
| Output: | optimal | sensor | choice | S∗. |     |     |     |
| ------- | ------- | ------ | ------ | --- | --- | --- | --- |
13:
4. Experiments. In this section, we present results of numerical experiments for GOOED
governed by a linear dynamical PDE model with infinite-dimensional parameter field and varying
numbers of candidate sensors. This problem features the key challenges of (1) expensive model
| evaluation | and | (2) high-dimensional |     | parameters |     | and | data. |
| ---------- | --- | -------------------- | --- | ---------- | --- | --- | ----- |
4.1. Model settings. We consider sensor placement for Bayesian inversion of a contaminant
sourcewiththegoalofmaximizinginformationgainforcontaminantconcentrationonsomebuilding
surfaces. The transport of the contaminant can be modeled by the time-dependent advection-
| diffusion | equation | with | homogeneous |               | Neumann | boundary | condition,  |
| --------- | -------- | ---- | ----------- | ------------- | ------- | -------- | ----------- |
|           |          |      |             | u −k∆u+v·∇u=0 |         |          | in D×(0,T), |
t
| (4.1) |     |     |     |     | u(·,0)=m |     | in D,        |
| ----- | --- | --- | --- | --- | -------- | --- | ------------ |
|       |     |     |     |     | k∇u·n=0  |     | on ∂D×(0,T), |
R2
where k = 0.001 is the diffusion coefficient and T > 0 is the final time. The domain D ⊂ is
open and bounded with boundary ∂D depicted in Figure 1. The initial condition m is an infinite-
dimensional random parameter field in D, which is to be inferred. The velocity field v ∈ R2
is obtained as the solution of the steady-state Navier–Stokes equations with Dirichlet boundary
condition,
1
|     |     |     |     | − ∆v+∇q+v·∇v |     |     | =0 in D, |
| --- | --- | --- | --- | ------------ | --- | --- | -------- |
Re
(4.2)
|     |     |     |     |     |     | ∇·v | =0 in D,    |
| --- | --- | --- | --- | --- | --- | --- | ----------- |
|     |     |     |     |     |     |     | v =g on ∂D, |
where q represents the pressure field and the Reynolds number Re = 50. The Dirichlet bound-
ary data g ∈ R2 are prescribed as g = (0,1) on the left wall of the domain, g = (0,−1)
on the right wall, and g = (0,0) elsewhere. We consider a Gaussian prior for the parameter
m ∼ N(m ,C ) with mean m and covariance operator C = A−2, where the elliptic operator
|     | pr  | pr  |      | pr         |     |               | pr             |
| --- | --- | --- | ---- | ---------- | --- | ------------- | -------------- |
|     |     |     | This | manuscript |     | is for review | purposes only. |

|     |     | ANEFFICIENTMETHODFORGOOED |     |     |     | 13  |
| --- | --- | ------------------------- | --- | --- | --- | --- |
|     |     | 1.0                       | 0.5 |     |     |     |
|     |     | 0.8                       | 0.4 |     |     |     |
|     |     | 0.6                       | 0.3 |     |     |     |
|     |     | 0.4                       | 0.2 |     |     |     |
|     |     | 0.2                       | 0.1 |     |     |     |
|     |     | 0.0                       | 0.0 |     |     |     |
(a)velocityfieldv (b)initialconditionmtrue (c)9candidates (d)75candidates
Fig. 1. The domain D is [0,1]2 with two rectangular blocks ([0.25,0.5]×[0.15,0.4],[0.6,0.75]×[0.6,0.85])
removed. Data of contaminant concentration at time T = 0.8, obtained as the solution of (4.1) at the initial
conditionasshown. TheQoImaps(P1,P2,P3)aretheaveragedsolutionwithinthelinesalongtheleft,right,and
| both buildings. | Candidate | sensor locations are | shown in circles. |     |     |     |
| --------------- | --------- | -------------------- | ----------------- | --- | --- | --- |
A = −γ∆+δI (with Laplacian ∆ and identity I) is equipped with Robin boundary condition
γ∇m·n+βm on ∂D. Here γ,δ > 0 control the correlation length and variance of m [24]. In
our numerical test, we set m = 0.25, γ = 1,δ = 8. We synthesize a “true” initial condition
pr
min(0.5,exp(−100(cid:107)x−[0.35,0.7](cid:107)2)
| m = |     |     | as the contaminant | source | (Figure 1b). To solve | the |
| --- | --- | --- | ------------------ | ------ | --------------------- | --- |
true
PDE model, we use an implicit Euler method for temporal discretization with N t time steps, and
a finite element method for spatial discretization, resulting in a d -dimensional discrete parameter
m
m∼N(m ,Γ ), with m ,Γ denoting finite element discretizations of m ,C , respectively.
|     | pr pr | pr pr |     |     | pr pr |     |
| --- | ----- | ----- | --- | --- | ----- | --- |
The solution of the PDE for d m = 2023 and N t = 40 at the observation time T = 0.8 and
d candidate sensor locations are also shown in Figure 1c and Figure 1d, at which we observe the
contaminant concentration u. The linear map F is defined by the predicted data, i.e., the concen-
trationsattheselectedsensors. Finally,wetaketheQoIasanaveragedcontaminantconcentration
at time t within a distance δ = 0.02 from the boundaries of either the left, the right, or both
pred
buildings, with corresponding QoI maps denoted as P 1 ,P 2 ,P 3 (see Figure 1c and Figure 1d).
4.2. Numerical results. We first consider the case of a small number of candidate sensors,
forwhichwecanuseexhaustivesearchtofindtheoptimalsensorcombinationandcompareitwith
the sensors chosen by the standard and swapping greedy algorithms. Specifically, we use a grid
of d = 9 candidate locations {s }9 (x ∈ {0.2,0.55,0.8}×{0.25,0.5,0.75}) as shown in ?? (left)
|     |     | i i=0 i |     |     |     |     |
| --- | --- | ------- | --- | --- | --- | --- |
with the goal of choosing r = 2,3,4,5,6,7,8 sensors for the QoI prediction time t = 1.0. We
pred
Hρ
compute the matrices and ∆H d (of size 9×9) without low-rank approximation since they are
d
small.
WecanseefromFigure2thatforQoImapsP andP ,bothgreedyalgorithmsfindtheoptimal
|     |     |     | 1   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
design, while for P 3 with r = 2,4, only swapping greedy finds the optimal design. Moreover, an
increaseinr leadstodiminishingreturns,asthegainininformationabouttheQoIfromadditional
sensors saturates. We see that ∼3 sensors is sufficient for either building, whereas 5 is sufficient for
both.
Nextweconsiderthecaseofthe75candidatesensorsdepictedin??(right). Exhaustivesearch
across all sensor combinations is not feasible in this case; instead, we compare the best EIG from
200 random designs with those obtained by the greedy algorithms. We seek the r optimal sensors,
|     |     | This manuscript | is for review | purposes only. |     |     |
| --- | --- | --------------- | ------------- | -------------- | --- | --- |

14 K.WU,P.CHEN,ANDO.GHATTAS
1.6
1.4
1.2
1.0
0.8
0.6
0.4
0.2
2 3 4 5 6 7 8
number of sensors r
GIE
detamixorppa
1.75
1.50
1.25
1.00
0.75
swapping greedy choice 0.50 standard greedy choice
all possible choices 0.25
2 3 4 5 6 7 8
number of sensors r
(a)P
1
GIE
detamixorppa
2.00
1.75
1.50
1.25
1.00
0.75
swapping greedy choice standard greedy choice 0.50
all possible choices 0.25
2 3 4 5 6 7 8
number of sensors r
(b)P
2
GIE
detamixorppa
swapping greedy choice standard greedy choice
all possible choices
(c)P
3
Fig.2. Approximate EIG Ψˆρ at r sensors chosen by the standard and swapping greedy algorithms, and
the distribution of Ψˆρ at all possible combinations of 9 candidate sensors. The three plots are for the QoI
maps P ,P , and P .
1 2 3
r =5,10,15,20,25,30,40,50,60,fromamongthe75candidates. ResultsareshowninFigure3. We
3.5
3.0
2.5
2.0
1.5
1.0
0.5
10 20 30 40 50 60
number of sensors r
GIE
detamixorppa
3.5
3.0
2.5
2.0
1.5
swapping greedy choice 1.0
standard greedy choice
0.5 random choices
10 20 30 40 50 60
number of sensors r
(a)P
1
GIE
detamixorppa
4.0
3.5
3.0
2.5
2.0
1.5
swapping greedy choice 1.0
standard greedy choice
random choices 0.5
10 20 30 40 50 60
number of sensors r
(b)P
2
GIE
detamixorppa
swapping greedy choice
standard greedy choice
random choices
(c)P
3
Fig. 3. Approximate EIG Ψˆρ for r out of 75 sensors, found by the standard and swapping greedy
algorithms, compared with the distribution of Ψˆρ for 200 randomly-chosen sets from the 75. The three plots
are for the QoI maps P ,P and P .
1 2 3
see that both greedy algorithms find designs with larger EIG than all random choices. Moreover,
forsmallr, theswappinggreedyalgorithmfindsbetterdesignsthanthestandardgreedy. Forlarge
r, both greedy algorithms can find designs with similar EIG. In fact, multiple designs with similar
EIG become more likely with larger r.
To demonstrate the reduction of computational cost achieved by the offline-online decompo-
sition, we report the total number of EIG evaluations, the number of swapping loops, and the
number of swaps of the swapping greedy algorithm (Algorithm 3.1) in Table 1 for 75 candidate
sensors with different target number of sensors. We see that the number of loops at convergence
is mostly 3. We observe in the experiments that most of the swaps take place in the first loop,
followed by a smaller number of swaps in the second loop resulting in slight sensor adjustments.
There are no swaps in the last loop, which we require as a convergence criterion. As a result of
This manuscript is for review purposes only.

ANEFFICIENTMETHODFORGOOED 15
|     |     |     |     | Table | 1   |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- |
Number of swapping loops (#LOOPS), swaps (# SWAPS), and EIG evaluations (# EIG EVAL) for
different numbers of r selected sensors out of 75 candidates. Results are reported for Algorithm 3.1 for the
goal P .
1
|     |     | r      | 5   | 10  | 15  | 20  | 25  |     |
| --- | --- | ------ | --- | --- | --- | --- | --- | --- |
|     |     | #loops | 3   | 3   | 3   | 3   | 3   |     |
#swaps
|     |      |        | 41   | 73   | 124  | 164  | 190  |     |
| --- | ---- | ------ | ---- | ---- | ---- | ---- | ---- | --- |
|     | #EIG | eval   | 1050 | 1950 | 2700 | 3300 | 3750 |     |
|     |      | r      | 30   | 40   | 50   | 60   |      |     |
|     |      | #loops | 2    | 3    | 3    | 3    |      |     |
#swaps
|     |      |      | 194  | 235  | 199  | 119  |     |     |
| --- | ---- | ---- | ---- | ---- | ---- | ---- | --- | --- |
|     | #EIG | eval | 2700 | 4200 | 3750 | 2700 |     |     |
the offline-online decomposition Theorem 3.2, which relieves the (thousands of) EIG evaluations
of expensive PDE solves once the low-rank approximation (3.14) is built, we achieve over 1000X
speedup. This is because the PDE solves overwhelmingly dominate the overall cost, and because
the offline decomposition is computed at a cost comparable to one direct EIG evaluation by (3.4).
| (a)P | 1 at t pred | =1. | (b)P | 2 at | t pred =1. |     | (c)P 3 at t | pred =1. |
| ---- | ----------- | --- | ---- | ---- | ---------- | --- | ----------- | -------- |
| (d)P | at t        | =2. | (e)P | at   | t =4.      |     | (f)P at t   | =8.      |
|      | 1 pred      |     |      | 1    | pred       |     | 1           | pred     |
Fig. 4. Sensor locations chosen by the swapping greedy algorithm for 10 out of 75 candidates for the
parameter-to-QoI maps P ,P ,P at time t =1 and also P at time t =2,4,8.
|     | 1   | 2 3 | pred |     |     | 1   | pred |     |
| --- | --- | --- | ---- | --- | --- | --- | ---- | --- |
Figure 4 illustrates the effect of the goal of maximizing information gain for the QoIs from
optimally placed sensors. Specifically, for the parameter-to-QoI maps P ,P ,P that quantify
|     |     |                 |     |        |                 |     |       | 1 2 3 |
| --- | --- | --------------- | --- | ------ | --------------- | --- | ----- | ----- |
|     |     | This manuscript |     | is for | review purposes |     | only. |       |

16 K.WU,P.CHEN,ANDO.GHATTAS
the average contaminant concentration at time t = 1 around left, right, and both blocks, the
pred
goal-oriented OED finds the sensors depicted in the first row. For P at longer prediction times
1
t =1,2,4,8, weseeinthebottomrowofFigure4thattheoptimalsensorsarenolongerplaced
pred
in the immediate vicinity of the building, but instead are increasingly dispersed to better detect
the now more diffused field. Finally, the ability of GOOED to reduce the posterior variance in the
initial condition field is depicted in Figure 5 for different goals P ,P ,P . Compared to a random
1 2 3
design(lowerright),thethreeoptimaldesignsleadtolowervariancesurroundingregionsofinterest.
(a)optimal design for P 1(b)optimal design for P 2(c)optimal design for P
3
(d)random design
Fig.5. PointwiseposteriorvarianceoftheparameteratoptimaldesignsforgoalsP
1
,P
2
,P
3
,compared
to a random design, for 10 sensors. The darker regions represent lower variance.
4.3. Scalability w.r.t. parameter and data dimensions. Here we demonstrate the fast
decay of the eigenvalues of Hρ and ∆H with respect to the parameter and data dimensions, as
d d
exploitedbythealgorithmsofsubsection3.3. ForHρdefinedin(3.7),wehaverank(Hρ)≤min(p,d)
d d
with QoI dimension p and data dimension d. In practice, the QoI is often an averaged quantity
with small p, so the rank of Hρ is also small. In our tests we have rank(Hρ) = p = 1. For
d d
∆H = H − Hρ with H = F Γ F∗, the spectrum of ∆H depends on that of H , which
d d d d d pr d d
typicallyexhibitsfastdecayduetoill-posednessofinverseproblems. Ascanbeobservedintheleft
plot of Figure 6, the eigenvalues of ∆H decay very rapidly and independently of the parameter
d
dimension, which implies that the required number of PDE solves is small and independent of
the parameter dimension while achieving the same absolute accuracy of the approximate EIG by
Theorem 3.4. The right plot in Figure 6 also illustrates rapid decay of eigenvalues, as well as
diminishing returns, with the increasing number of candidate sensors, suggesting that the number
of PDE solves is asymptotically independent of the data dimension for the same relative accuracy
of the approximate EIG. These plots suggest that O(100) PDE solves are required to accurately
capture the information gained about the parameter field and QoI from the data, regardless of the
parameter or sensor dimensions, when using randomized SVD ( Algorithm .1).
5. Conclusions. We have developed a fast and scalable computational framework for goal-
oriented linear Bayesian optimal experimental design governed by expensive models. Repeated
fast evaluation of an (arbitrarily accurate) approximate EIG while avoiding model evaluations is
made possible by an offline-online decomposition and low-rank approximation of certain opera-
tors informed by the parameter, data, and predictive goals of interest. Scalability, as measured
This manuscript is for review purposes only.

ANEFFICIENTMETHODFORGOOED 17
101
100
10 1
10 2
10 3
10 4
10 5
10 6
100 101
number of eigenvalue
dH
fo
eulavnegie
101
dm= 248
dm= 398 100
dm= 897
dm= 1525 10 1
dm= 2685
dm= 5895 10 2
10 3
10 4
10 5
10 6
100 101 102 103
number of eigenvalue
dH
fo
eulavnegie
d = 7
d = 13
d = 32
d = 58
d = 124
d = 232
d = 506
d = 907
d = 1566
Fig. 6. Decay of the eigenvalues of ∆H
d
with the increasing parameter dimension (left) and data
(candidate sensor locations) dimension (right).
by parameter- and data-dimension independence of the number of model evaluations, is achieved
by carefully exploiting the GOOED problem’s intrinsic low dimensionality as manifested by the
rapid spectral decay of several critical operators. To justify the low-rank approximation of these
operators in computing the EIG, we proved an upper bound for the approximation error in terms
of the operators’ truncated eigenvalues. Moreover, we proposed a new swapping greedy algorithm
that is demonstrated to be more effective than the standard greedy algorithm in our experiments.
Numerical experiments with optimal sensor placement for Bayesian inference of the initial condi-
tion of an advection–diffusion PDE demonstrated over 1000X speedups (measured in PDE solves).
FutureworkincludesextensiontononlinearBayesianGOOEDproblemswithnonlinearparameter-
to-observable maps and nonlinear parameter-to-QoI maps.
Appendix A: Low-rank approximation. To compute the low-rank approximations of
∆H and Hρ as described in subsection 3.3, we present the randomized SVD algorithm for these
d d
two quantities. Recall the explicit forms of ∆H and Hρ as
d d
(.1) Hρ =F Γ P∗Σ−1PΓ F∗,∆H =F Γ F∗−F Γ P∗Σ−1PΓ F∗.
d d pr pr pr d d d pr d d pr pr pr d
Algorithm .1 Randomized SVD to compute H with low rank k
1: Generate i.i.d. Gaussian matrix Ω ∈ Rd×(k+p) with an oversampling parameter p very small (e.g.,
p=10).
2: Compute Y =HΩ.
3: Compute the QR factorization Y =QR satisfying QTQ=I.
4: Compute B=QTHQ.
5: Solve an eigenvalue problem for B such that B=ZΣZT.
6: Form U k =QZ[1:k] and Σ k =Σ[1:k,1:k].
This manuscript is for review purposes only.

| 18  |     |     | K.WU,P.CHEN,ANDO.GHATTAS |     |     |     |     |     |
| --- | --- | --- | ------------------------ | --- | --- | --- | --- | --- |
Weseethatthisisamatrix-freeeigensolver. Steps2and4represent∆H actiononO(2(l+p))
d
vectorsandHρ actiononO(2(k+p))vectors. Intermsofthetotalactions, itrequires2(2l+k+p)
d
F∗,
forward operator F and 2(l+k+p) of its adjoint 2(k+l+p) prediction operator P and its
adjoint P∗.
For the contaminant problem given in subsection 4.1, the concentration field u(x,t) is given by
|     |     | u   | −k∆u+v·∇u=0 |     |     | in D×(0,T), |     |     |
| --- | --- | --- | ----------- | --- | --- | ----------- | --- | --- |
t
| (.2) |     |     |     | u(·,0)=m |     | in D,        |     |     |
| ---- | --- | --- | --- | -------- | --- | ------------ | --- | --- |
|      |     |     |     | k∇u·n=0  |     | on ∂D×(0,T), |     |     |
we can form the parameter-to-observable map Fm as the discretized value of Bu(m) where B is
the pointwise observation operator. The adjoint problem is a terminal value problem which can be
| solved backwards | in time | by the | equation: |     |     |     |     |     |
| ---------------- | ------- | ------ | --------- | --- | --- | --- | --- | --- |
−∇·(pv)−k∆p=B∗y
|      |     | −p  | t            |          |     | in D×(0,T),  |     |     |
| ---- | --- | --- | ------------ | -------- | --- | ------------ | --- | --- |
| (.3) |     |     |              | p(·,T)=0 |     | in D,        |     |     |
|      |     |     | (pv+k∇p)·n=0 |          |     | on ∂D×(0,T). |     |     |
Then we can define the adjoint of the parameter-to-observable map F∗y as the discretized value of
| p(x,0) for any | y.  |     |     |     |     |     |     |     |
| -------------- | --- | --- | --- | --- | --- | --- | --- | --- |
REFERENCES
| A. Alexanderian, | P.  | J. Gloor, | and | O. Ghattas, |     |                          |              |            |
| ---------------- | --- | --------- | --- | ----------- | --- | ------------------------ | ------------ | ---------- |
| [1]              |     |           |     |             | On  | Bayesian A-and D-optimal | experimental | designs in |
infinite dimensions,BayesianAnalysis,11(2016),pp.671–695,https://doi.org/10.1214/15-BA969.
[2] A. Alexanderian, N. Petra, G. Stadler, and O. Ghattas, A-optimal design of experiments for infinite-
dimensionalBayesianlinearinverseproblemswithregularized(cid:96)0-sparsification,SIAMJournalonScientific
Computing,36(2014),pp.A2122–A2148,https://doi.org/10.1137/130933381.
[3] A.Alexanderian,N.Petra,G.Stadler,andO.Ghattas,AfastandscalablemethodforA-optimaldesign
of experiments for infinite-dimensional Bayesian nonlinear inverse problems, SIAMJournalonScientific
Computing,38(2016),pp.A243–A272,https://doi.org/10.1137/140992564.
[4] A. Alexanderian, N. Petra, G. Stadler, and O. Ghattas, Mean-variance risk-averse optimal control of
systems governed by PDEs with random parameter fields using quadratic approximations, SIAM/ASA
JournalonUncertaintyQuantification,5(2017),pp.1166–1192,https://doi.org/10.1137/16M106306X.
| A. Alexanderian | and | A. K. | Saibaba, |     |     |     |     |     |
| --------------- | --- | ----- | -------- | --- | --- | --- | --- | --- |
[5] Efficient D-optimal design of experiments for infinite-dimensional
Bayesian linear inverse problems, SIAM Journal on Scientific Computing, 40 (2018), pp. A2956–A2985,
https://doi.org/10.1137/17M115712X.
[6] N. Alger, P. Chen, and O. Ghattas, Tensor train construction from tensor actions, with application to
compression of large high order derivative tensors, SIAM Journal on Scientific Computing, 42 (2020),
pp.A3516–A3539.
[7] I. Ambartsumyan, W. Boukaram, T. Bui-Thanh, O. Ghattas, D. Keyes, G. Stadler, G. Turkiyyah,
and S. Zampini,Hierarchical matrix approximations of Hessians arising in inverse problems governed by
PDEs,SIAMJournalonScientificComputing,42(2020),pp.A3397–A3426.
[8] A.Attia,A.Alexanderian,andA.K.Saibaba,Goal-orientedoptimaldesignofexperimentsforlarge-scale
| bayesian | linear inverse | problems,InverseProblems,34(2018),p.095009. |     |     |     |     |     |     |
| -------- | -------------- | ------------------------------------------- | --- | --- | --- | --- | --- | --- |
T.Bakker,H.vanHoof,andM.Welling,ExperimentaldesignforMRIbygreedypolicysearch,Advances
[9]
inNeuralInformationProcessingSystems,33(2020).
|     |     | This | manuscript | is  | for review | purposes only. |     |     |
| --- | --- | ---- | ---------- | --- | ---------- | -------------- | --- | --- |

ANEFFICIENTMETHODFORGOOED 19
[10] O.Bashir,K.Willcox,O.Ghattas,B.vanBloemenWaanders,andJ.Hill,Hessian-basedmodelreduc-
tion for large-scale systems with initial condition inputs, InternationalJournalforNumericalMethodsin
Engineering,73(2008),pp.844–868.
[11] A.A.Bian,J.M.Buhmann,A.Krause,andS.Tschiatschek,Guaranteesforgreedymaximizationofnon-
submodular functions with applications, in Proceedings of the 34th International Conference on Machine
Learning-Volume70,JMLR.org,2017,pp.498–507.
[12] C.Boutsidis,M.W.Mahoney,andP.Drineas,Animprovedapproximationalgorithmforthecolumnsubset
selection problem, CoRR, abs/0812.4293 (2008), http://arxiv.org/abs/0812.4293, https://arxiv.org/abs/
0812.4293.
[13] T.Bui-Thanh,C.Burstedde,O.Ghattas,J.Martin,G.Stadler,andL.C.Wilcox,Extreme-scaleUQ
for Bayesian inverse problems governed by PDEs, in SC12: Proceedings of the International Conference
forHighPerformanceComputing,Networking,StorageandAnalysis,2012.
[14] T.Bui-Thanh,O.Ghattas,J.Martin,andG.Stadler,Acomputationalframeworkforinfinite-dimensional
BayesianinverseproblemsPartI:Thelinearizedcase,withapplicationtoglobalseismicinversion,SIAM
JournalonScientificComputing,35(2013),pp.A2494–A2523,https://doi.org/10.1137/12089586X.
[15] K. Chaloner and I. Verdinelli, Bayesian experimental design: A review, Statistical Science, 10 (1995),
pp.273–304.
[16] P.ChenandO.Ghattas,Hessian-basedsamplingforhigh-dimensionalmodelreduction,InternationalJournal
forUncertaintyQuantification,9(2019).
[17] P. Chen and O. Ghattas, Projected Stein variational gradient descent, in Advances in Neural Information
ProcessingSystems,2020.
[18] P.Chen,M.Haberman,andO.Ghattas,Optimaldesignofacousticmetamaterialcloaksunderuncertainty,
JournalofComputationalPhysics,431(2021),p.110114.
[19] P. Chen, U. Villa, and O. Ghattas, Hessian-based adaptive sparse quadrature for infinite-dimensional
Bayesianinverseproblems,ComputerMethodsinAppliedMechanicsandEngineering,327(2017),pp.147–
172,https://doi.org/10.1016/j.cma.2017.08.016.
[20] P. Chen, U. Villa, and O. Ghattas, Taylor approximation and variance reduction for PDE-constrained
optimal control under uncertainty, Journal of Computational Physics, 385 (2019), pp. 163–186, https:
//arxiv.org/abs/1804.04301.
[21] P.Chen,K.Wu,J.Chen,T.O’Leary-Roseberry,andO.Ghattas,ProjectedSteinvariationalNewton: A
fastandscalableBayesianinferencemethodinhighdimensions,AdvancesinNeuralInformationProcessing
Systems,(2019).
[22] P. Chen, K. Wu, and O. Ghattas, Bayesian inference of heterogeneous epidemic models: Application to
COVID-19 spread accounting for long-term care facilities,arXivpreprintarXiv:2011.01058,(2020).
[23] B. Crestel, A. Alexanderian, G. Stadler, and O. Ghattas, A-optimal encoding weights for nonlinear
inverseproblems,withapplicationtotheHelmholtzinverseproblem,InverseProblems,33(2017),p.074008,
http://iopscience.iop.org/10.1088/1361-6420/aa6d8e.
[24] Y. Daon and G. Stadler, Mitigating the influence of boundary conditions on covariance operators derived
fromellipticPDEs,InverseProblemsandImaging,12(2018),pp.1083–1102,https://arxiv.org/abs/1610.
05280.
[25] A. R. Ferrolino, J. E. C. Lope, and R. G. Mendoza, Optimal location of sensors for early detection of
tsunami waves,inInternationalConferenceonComputationalScience,Springer,2020,pp.562–575.
[26] P. H. Flath, L. C. Wilcox, V. Akc¸elik, J. Hill, B. van Bloemen Waanders, and O. Ghattas, Fast
algorithms for Bayesian uncertainty quantification in large-scale linear inverse problems based on low-
rank partial Hessian approximations, SIAM Journal on Scientific Computing, 33 (2011), pp. 407–432,
https://doi.org/10.1137/090780717.
[27] A. Foster, M. Jankowiak, E. Bingham, P. Horsfall, Y. W. Teh, T. Rainforth, and N. Good-
man, Variational Bayesian optimal experimental design, in Advances in Neural Information Processing
Systems, H. Wallach, H. Larochelle, A. Beygelzimer, F. d'Alch´e-Buc, E. Fox, and R. Garnett, eds.,
vol. 32, Curran Associates, Inc., 2019, pp. 14036–14047, https://proceedings.neurips.cc/paper/2019/file/
d55cbf210f175f4a37916eafe6c04f0d-Paper.pdf.
[28] N.Halko,P.G.Martinsson,andJ.A.Tropp,Findingstructurewithrandomness: Probabilisticalgorithms
for constructing approximate matrix decompositions,SIAMReview,53(2011),pp.217–288.
This manuscript is for review purposes only.

20 K.WU,P.CHEN,ANDO.GHATTAS
[29] X.HuanandY.M.Marzouk,Simulation-basedoptimalBayesianexperimentaldesignfornonlinearsystems,
Journal of Computational Physics, 232 (2013), pp. 288–317, https://doi.org/http://dx.doi.org/10.1016/j.
jcp.2012.08.013,http://www.sciencedirect.com/science/article/pii/S0021999112004597.
[30] X. Huan and Y. M. Marzouk, Gradient-based stochastic optimization methods in Bayesian experimental
design,InternationalJournalforUncertaintyQuantification,4(2014),pp.479–510.
[31] X. Huan and Y. M. Marzouk, Sequential bayesian optimal experimental design via approximate dynamic
programming,arXivpreprintarXiv:1604.08320,(2016).
[32] T. Isaac, N. Petra, G. Stadler, and O. Ghattas, Scalable and efficient algorithms for the propagation of
uncertainty from data through inference to prediction for large-scale problems, with application to flow of
the Antarctic ice sheet, Journal of Computational Physics, 296 (2015), pp. 348–368, https://doi.org/10.
1016/j.jcp.2015.04.047.
[33] J. Jagalur-Mohan and Y. Marzouk,Batch greedy maximization of non-submodular functions: Guarantees
and applications to experimental design,arXivpreprintarXiv:2006.04554,(2020).
[34] K. Kandasamy, W. Neiswanger, R. Zhang, A. Krishnamurthy, J. Schneider, and B. Poczos, Myopic
posteriorsamplingforadaptivegoalorienteddesignofexperiments,inInternationalConferenceonMachine
Learning,PMLR,2019,pp.3222–3232.
[35] S.KleinegesseandM.U.Gutmann,Bayesianexperimentaldesignforimplicitmodelsbymutualinformation
neural estimation,inInternationalConferenceonMachineLearning,PMLR,2020,pp.5316–5326.
[36] Q.Long,M.Scavino,R.Tempone,andS.Wang,FastestimationofexpectedinformationgainsforBayesian
experimental designs based on Laplace approximations, Computer Methods in Applied Mechanics and
Engineering,259(2013),pp.24–39.
[37] N.LooseandP.Heimbach,Leveraginguncertaintyquantificationtodesignoceanclimateobservingsystems,
JournalofAdvancesinModelingEarthSystems,(2021),pp.1–29.
[38] T.O’Leary-Roseberry,U.Villa,P.Chen,andO.Ghattas,Derivative-informedprojectedneuralnetworks
for high-dimensional parametric maps governed by PDEs, Computer Methods in Applied Mechanics and
Engineering,388(2022),p.114199.
[39] N. Petra, J. Martin, G. Stadler, and O. Ghattas, A computational framework for infinite-dimensional
Bayesian inverse problems: Part II. Stochastic Newton MCMC with application to ice sheet flow inverse
problems,SIAMJournalonScientificComputing,36(2014),pp.A1525–A1555.
[40] C. Pozrikidis,An introduction to grids, graphs, and networks,OxfordUniversityPress,2014.
[41] A. K. Saibaba, A. Alexanderian, and I. C. Ipsen, Randomized matrix-free trace and log-determinant esti-
mators,NumerischeMathematik,137(2017),pp.353–395.
[42] A.Spantini,T.Cui,K.Willcox,L.Tenorio,andY.M.Marzouk,Goal-oriented optimal approximations
of Bayesian linear inverse problems,SIAMJournalonScientificComputing,39(2017),pp.S167–S196.
[43] K. Wu, P. Chen, and O. Ghattas, A fast and scalable computational framework for large-scale and high-
dimensional Bayesian optimal experimental design,arXivpreprintarXiv:2010.15196,(2020).
[44] M.-C.Yue,Amatrixgeneralizationofthehardy-littlewood-p´olyarearrangementinequalityanditsapplications,
arXivpreprintarXiv:2006.08144,(2020).
[45] S. Zheng, D. Hayden, J. Pacheco, and J. W. Fisher III, Sequential Bayesian experimental design with
variable cost structure,AdvancesinNeuralInformationProcessingSystems,33(2020).
This manuscript is for review purposes only.