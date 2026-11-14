2012Societ yforIndustrialandAppliedMathematics
|     | SIAMJ.SCI.COMPUT.          |     |     |     |     | (cid:2)c |     |     |     |
| --- | -------------------------- | --- | --- | --- | --- | -------- | --- | --- | --- |
|     | Vol.34,No.4,pp.A1880–A1904 |     |     |     |     |          |     |     |     |

|                                                                                                                                      | GOAL-ORIENTED |     |             | INFERENCE: |     | APPROA CH, |     | LINEAR     | THEORY, |
| ------------------------------------------------------------------------------------------------------------------------------------ | ------------- | --- | ----------- | ---------- | --- | ---------- | --- | ---------- | ------- |
|                                                                                                                                      |               |     |             |            |     | ADVECTI ON |     | DIFFUSION∗ |         |
| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD |               | AND | APPLICATION |            |     | TO         |     |            |         |

|     |     |     | CHAD | LIEBERMAN† |     | AND KAREN WILLCOX† |     |     |     |
| --- | --- | --- | ---- | ---------- | --- | ------------------ | --- | --- | --- |

|     | Abstract. |           |     |          |            |             |  an |             |                      |
| --- | --------- | --------- | --- | -------- | ---------- | ----------- | --- | ----------- | -------------------- |
|     |           | Inference |     | of model | parameters | is one step | in  | engineering | process often ending |
in predictions that support decision in the form of design or control. Incorporation of end goals
intothe inferenceprocess leads tomoreefficient goal-oriented a lgorithmsthat automatically target
the most relevant parameters for prediction. In the linear se tting the control-theoretic concepts
underlyingbalancedtruncationmodelreductioncanbeexploited ininferencethroughadimensionally
optimal subspace regularizer. The inference-for-predictionmeth od exactly replicates the prediction
resultsofeithertruncatedsingularvaluedecomposition,Tikhono v-regularized,orGaussianstatistical
inverse problem formulations independent of data; it sacrifices accuracy in parameter estimate for
|     | onlineefficiency.             | Thenewmethodleadstolow-dimensionalparameterizationoftheinverseproblem |     |     |                      |     |     |     |     |
| --- | ----------------------------- | --------------------------------------------------------------------- | --- | --- | -------------------- | --- | --- | --- | --- |
|     | enablingsolutiononsmartphones |                                                                       |     |     | orlaptopsinthefield. |     |     |     |     |

Key words.
|     |     |     | inference,observability,modelreduction,balancedtruncation, |     |     |     |     |     | PDEs |
| --- | --- | --- | ---------------------------------------------------------- | --- | --- | --- | --- | --- | ---- |

|     | AMS | subject | classifications. |     |                               |     |     |     |     |
| --- | --- | ------- | ---------------- | --- | ----------------------------- | --- | --- | --- | --- |
|     |     |         |                  |     | 35R15,65M60,62F30,93B07,15A18 |     |     |     |     |

DOI.
|     |     | 10.1137/110857763 |     |     |     |     |     |     |     |
| --- | --- | ----------------- | --- | --- | --- | --- | --- | --- | --- |

1. Introduction. The process of utilizing expe rimental data to estimate un-
prob lems
known parameters is central to many important in science and engineer-

ing. Inference problems arise in medical imaging [3], geophysics [7], meteorology and

oceanography [13], heat transfer [1], electromagnetic scattering [11], and electrical

|     | impedance | tomography |     | [2], among | many | other discipl ines. |     |     |     |
| --- | --------- | ---------- | --- | ---------- | ---- | ------------------- | --- | --- | --- |
Many inverse problems are ill-posed; the data do  not determine a unique solu-
inje ction
tion. Inference approaches, therefore, rely on the of prior information. In

deterministic formulations [9], this prior information is often manifested as a form of

regularization. In Bayesianstatistical formulations [17], the priorinformationis used

toformulateapriordistributionreflectingthebeliefin probableparametervalues. As
a result,the distinctionbecomes blurredbetweeninfer redparametermodes informed
bydataandmodesinfluencedlargelyorwhollybyprio rinformation.
Withoutcareful

design of prior information, this injection of outside information can overshadow the

information contained in the limited data that are obtained. Although ill-posedness

will always be an issue to some extent in limited d ata settings, in this paper we
show that it is possible to partially circumvent the d eleterious effects of the use of
end goals.
|     | regularizers | or  | prior information |     | by incorporating |     |     |     |     |
| --- | ------------ | --- | ----------------- | --- | ---------------- | --- | --- | --- | --- |
par ameters
While in some cases estimation of unknown is the end goal, there

are many engineering processes where parameter estimation is one step in a multi-

step process ending with design. In such scenarios,   engineers often define output
quantities of interest to be optimized by the design. I n consideration of this fact, we
acc ountsfor
proposea goal-orientedapproachto inference that the output quantities
expe rimental
of interest. Generally, in an abstract sense, our data are informative

∗Submittedtothejournal’sMethodsandAlgorithmsforScientificComputingsectionDecember

5, 2011; accepted for publication (in revised form) May 15, 2012; published electronically July 3,

2012. This work was supported by the Air Force Office of Scientific Research MURI Program,

program manager Dr. F. Fahroo, and Department of Energy Applied Mathematics Program grant

|     | DE-FG02-08ER25858, |     | programmanager |     | A.Landsberg. |     |     |     |     |
| --- | ------------------ | --- | -------------- | --- | ------------ | --- | --- | --- | --- |

http://www.siam.org/journals/sisc/34-4/85776.html
|     | †Department |     |             |     |               | Cambr idge, |     |          |                    |
| --- | ----------- | --- | ----------- | --- | ------------- | ----------- | --- | -------- | ------------------ |
|     |             | of  | Aeronautics | &   | Astronautics, | MIT,        |     | MA 02139 | (celieber@mit.edu, |

kwillcox@mit.edu).

|     |     |     |     |     |     | A1880 |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINFEREN CE A1881
Fig.1.1. Thetwoseparatedecompositionsoftheparameter spacebasedontheexperiment(left)
and prediction (right).
about certain modes in the parameter space and other modes in parameterspace are
required to accurately estimate the output quantities of interest. Our philosophy is
to understand the relationship between these two sets of modes and to modify our
approachto inferencebasedonthatinformation. The goal-orientedinference method
involves identifying parameter modes that are both in formed by experiment and also
required for estimating output quantities of interest. In what follows, we refer to
the output quantities of interest as predictions, alth ough predictions need not be
outputs ofasystembutinsteadcouldbe, forexample, theevaluationofthe objective
function in a design optimization problem. We call it the inference-for-prediction
(IFP) method.
The two decompositions of parameter space base d on the experimental process
andthepredictionprocessareshownnotionallyinFig ure1.1. Weconsiderabstractly
the decomposition into experimentally observable and experimentally unobservable
modes on the left side of Figure 1.1. Experimentally observable modes are informed
by the experimental data while experimentally unob servable modes are not. The
analogous decomposition for prediction is shown on th e right side of Figure 1.1. It is
informative to explore the combinations of observable modes from the two processes.
We explicitly identify here three types of parameter modes. Modes informed by
experiment and required for prediction are targeted by the IFP method. Modes that
are informed by experiment but not required for predi ction represent inefficiencies in
theexperimentaldataacquisition. Finally,modesthat arerequiredforpredictionbut
are uninformed by experiment lead to uncertainty in the prediction and may guide
future experimentation.
There are many advantages to this way of thinking, including computational ef-
ficiency in the inference step; enabling deployment on lightweight, portable devices
(e.g., smartphones and laptops) in the field; understa nding of the effects of regular-
ization and prior information on predictions; identifica tion of inefficiencies in experi-
mentaldataacquisitionto focuseffortsondata informativeaboutmodesrequiredfor
predictions; and understanding of vulnerabilities in predictions.
Our approachexploits a compelling connection to balanced truncation model re-
duction [16]. In balanced truncation one obtains a p rojection-based reduced model
that balances the controllability and observability of t he underlying transformedsys-
tem. The control-theoretic concepts underlying balanced truncation suggest a new
form of subspace regularization exploiting the similarity in spatial patterns between
permeability and pressure in subsurface identification and control problems [18]. In
the goal-oriented inference context, we present an ap proach that leads to a balance
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

| A1882 |     |     | CHADLIEBERMANANDKARENW |     |     |     | ILLCOX |     |     |     |
| ----- | --- | --- | ---------------------- | --- | --- | --- | ------ | --- | --- | --- |

| betweentheexperimentandpredictionobservabilityassociatedwithparametermodes. |     |     |     |     |     |     |     |     |     |     |
| --------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
In the linear case, this approach leads to a form of s ubspace regularization that is
dimensionally optimal in the sense that we infer the fewest number of parameters
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD
requi red
| necessary | to  | accurately | estimate | the | predictions |     | to  | meet | end goals. |     |
| --------- | --- | ---------- | -------- | --- | ----------- | --- | --- | ---- | ---------- | --- |

This paper is organized as follows. In section 2 we provide background material

on the control-theoretic concepts. We review the principles   of and give an algorithm
for balanced truncation model reduction. In section  3 we define experiment and
algorit hm
prediction observability, we delineate the IFP for the truncated singular
and
value decomposition inverse problem formulation, we provide discussion on the

numerical implementation and computational cost associated with the new method.

The theoretical underpinnings of the method are provided   in section 4, including
a geometric interpretation and proof of the dimensi onal optimality of the critical
subspace. Insection5weextendthe approachtoTikh onov-regularizedandGaussian
a pplication
statistical inverse problems. Section 6 discusses the of the new method

to a model problemin contaminantidentificationandpresents numerical results that

| corroborate |     | the theory. | Conclusions |     | are provided | in  | section   | 7.  |     |     |
| ----------- | --- | ----------- | ----------- | --- | ------------ | --- | --------- | --- | --- | --- |

2. Background. In this section we provide background material in control-

theoretic concepts and balanced truncation model r eduction. Controllability and
observability gramians are defined in section 2.1 and their properties discussed. In
section2.2balancedtruncationmodelreductionisdesc ribed.
Thisisbackgroundma-
w ill
terial in controltheoryand model reductionthat we leanonfor the development

| of our | goal-orientedinference |     |     | approach. |     |     |     |     |     |     |
| ------ | ---------------------- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |

| Consider |     | the time-invariant |     | discrete-time |     | linear | sy stem |     |     |     |
| -------- | --- | ------------------ | --- | ------------- | --- | ------ | ------- | --- | --- | --- |

| (2.1) |     |     | xk+1=Axk+Buk |     |     | , k =0, 1,..., |     |     |     |     |
| ----- | --- | --- | ------------ | --- | --- | -------------- | --- | --- | --- | --- |
=0,
| (2.2) |     |     | yk=Cxk |     | ,   | k   | 1,..., |     |     |     |
| ----- | --- | --- | ------ | --- | --- | --- | ------ | --- | --- | --- |

|       | ∈   | Rn     |       |         | k,   | ∈ Rn×n | ∈    | Rn×ni, | ∈ Rni |        |
| ----- | --- | ------ | ----- | ------- | ---- | ------ | ---- | ------ | ----- | ------ |
| where | xk  | is the | state | at time | step | A      |  , B |        | uk    | is the |
input at time step k, C ∈ Rno×n, and yk ∈ Rno is th e output at time step k. The
Weassumethat (2.1)isstable;
| systemhasgiveninitialconditionx0. |     |     |     |     |     |     |     |     | i.e.,thespectral |     |
| --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- |

radius ρ(A)<1.

Contr ollability
2.1. Controllability and observability. and observability are

two important properties of the system (2.1)–(2.2) [12]. The information contained

within them is exploited in balanced truncation model   reduction, as we describe in
| section | 2.2. |     |     |     |     |     |     |     |     |     |
| ------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
A measure of the controllability L c(x) of a state x  is the minimum input energy
a t
| required | to  | drive the | system | to zero | when | initialized | x0 =x; | i.e., |     |     |
| -------- | --- | --------- | ------ | ------- | ---- | ----------- | ------ | ----- | --- | --- |

(cid:2)∞
|     |     | L     |     | (cid:3)uk | (cid:3)2 | =x ,    |       | =0. |     |     |
| --- | --- | ----- | --- | --------- | -------- | ------- | ----- | --- | --- | --- |
|     |     | c(x)= | min |           |          | s.t. x0 | lim   | xk  |     |     |
|     |     |       | u   | ∀k        |          |         |   k→∞ |     |     |     |
k k=0

|     | (cid:3) |     |     |     |     |     |     |     |     |     |
| --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Let P = ∞ AkBB(cid:7)(A(cid:7))k ∈ Rn×n be the contro llability gramian. The system
|     |     | k=0 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
L c(x)=x(cid:7)P−1x.
| (2.1)–(2.2) | is  | controllable | if  | P is full | rank. | Then we | m ay write |     |     |     |
| ----------- | --- | ------------ | --- | --------- | ----- | ------- | ---------- | --- | --- | --- |
A measure of the observability L o(x) of a state x is the total output energy
|           |     |              |     | =0∀k) |        | initializ ed |     |        |       |     |
| --------- | --- | ------------ | --- | ----- | ------ | ------------ | --- | ------ | ----- | --- |
| generated | by  | the unforced | (uk |       | system |              | at  | x0 =x; | i.e., |     |

|     |     |     |       | (cid:2)∞ |                    | (cid:2)∞    |            |     |     |     |
| --- | --- | --- | ----- | -------- | ------------------ | ----------- | ---------- | --- | --- | --- |
|     |     |     | L     |          | (cid:3)yk (cid:3)2 | (cid:3)CA k | x(cid:3)2. |     |     |     |
|     |     |     | o(x)= |          |                    | =           |            |     |     |     |

|     |     |     |     | k=0 |     | k=0 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINFEREN CE A1883
Let Q =
(cid:3)
∞ (A(cid:7))kC(cid:7)CAk ∈ Rn×n be the observ ability gramian. Then the ob-
k=0
servability associated with a state x is L o(x) = x(cid:7)Q x. The system (2.1)–(2.2) is
observable if Q is full rank.
The controllabilityand observability gramians are usually computed as solutions
to the Stein equations
−P+APA (cid:7) =−BB (cid:7), −Q+A (cid:7) QA=−C (cid:7) C,
respectively.
2.2. Balanced truncation model reduction. A projection-based reduced
model of the system (2.1)–(2.2) is given by
xˆk+1=Aˆxˆk+Bˆuk , k =0, 1,...,
yˆk=Cˆxˆk , k =0, 1,...,
where Aˆ = U(cid:7)AV ∈ Rm×m, Bˆ = U(cid:7)B ∈ Rm×ni, Cˆ = CV ∈ Rno×m, xˆk ∈ Rm is
the reducedstate at time step k, andyˆk ∈Rno is the o utput of the reducedmodel at
time step k. The left basis U ∈ Rn×m and right basis V ∈ Rn×m span subspaces of
dimension m(cid:5)n and satisfy U(cid:7)V=I.
Balanced truncation model reduction is one met hod for selecting the left and
rightbases[16]. Conceptually, balancedtruncationcan be understoodintwodistinct
steps. The first step is a similarity transformation to describe the state space of
the system (2.1)–(2.2) in a way that balances each coordinate direction’s combined
measure of controllability and observability. In part icular, the controllability and
observabilitygramiansofthetransformedsystemared iagonalandequal. Thesecond
step is truncation, retaining only some of the states in the transformed model and
discarding the rest. For example, any coordinate directions having zero combined
measure of controllability and observability can be truncated without affecting the
system’s input-output behavior.
We first identify the similarity transformation. Th e balanced truncation left and
right bases can be obtained using general matrix fac tors of the controllability and
observability gramians [4, 15]. For purposes of exposition, we will assume the factors
are square. Let P = SS(cid:7) and Q = RR(cid:7). Consider the similarity transformation
defined by T−1 = Σ−1/2M(cid:7)R(cid:7) and T = SNΣ−1/2, where MΣN(cid:7) is the singular
value decomposition (SVD) of R(cid:7)S. The transformed system
x˜k+1=TAT −1 x˜k+TBuk , k = 0,1,...,
yk=CT −1 x˜k , k = 0,1,...,
has diagonal and equal controllability and observability gramians,
TPT (cid:7) =T −T QT −1 =Σ .
The coefficients σ 1 ,σ 2 ,...,σ n on the diagonal of Σ are knownas the Hankel singular
values, which represent a joint measure of the contr ollability and observability of
the modes in the transformed system. The second step is the truncation of the
transformedstatex˜ ∈Rn toxˆ ∈Rm. Thetruncatione liminatestheleastcontrollable
and observable modes of the system based on the Hankel singular values.
In practice the balanced truncation reduced model can be obtained by directly
identifying left and rightbases U and V by Algorithm 1. Although balanced trunca-
tionisnotoptimal,thereexistboundsontheH ∞-norm oftheerrorsystemrelatedto
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

|     | A1884 |     | CHADLIEBERMANANDKARENW |     |     |     | ILLCOX |     |     |
| --- | ----- | --- | ---------------------- | --- | --- | --- | ------ | --- | --- |

|     | Algorithm | 1 Balanced |     | truncation | model reduction | left   | and right  | bases |     |
| --- | --------- | ---------- | --- | ---------- | --------------- | ------ | ---------- | ----- | --- |
|     |           |            |     | m          |                 | ψ  of  | S(cid:7)QS |       |     |
1: Compute the first normalized eigenvectors i with corresponding
|                                                                                                                                      |             |     | σ2;   |     |     |     |     |     |     |
| ------------------------------------------------------------------------------------------------------------------------------------ | ----------- | --- | ----- | --- | --- | --- | --- | --- | --- |
| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD | eigenvalues |     | i.e., |     |     |     |     |     |     |
|                                                                                                                                      |             |     | i     |     |     |     |     |     |     |

|     |     | S   | (cid:7) QSψ | =σ 2ψ , | (cid:3)ψ(cid:3)2 =1, ψ(cid:7) | ψ = | δ , i=1,2,...,m. |     |     |
| --- | --- | --- | ----------- | ------- | ----------------------------- | --- | ---------------- | --- | --- |
|     |     |     |             | i i i   | i                             | j   | ij               |     |     |

|     |     |     |     |     |     | R(cid:7)P R |     |     | 2;  |
| --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- |
2: Compute the first m left eigenvectors φ of also having eigenvalues σ
|     |       |     |     |     | i   |     |     |     | i   |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | i.e., |     |     |     |     |     |     |     |     |

|     |     |     |     | φ =σ−1ψ(cid:7) | (cid:7) R, i=1,2 ,...,m. |     |     |     |     |
| --- | --- | --- | --- | -------------- | ------------------------ | --- | --- | --- | --- |
|     |     |     |     | i              | i S                      |     |     |     |     |
|     |     |     |     | i              |                          |     |     |     |     |

|     | 3: Then | define | the left | and right | bases |     |     |     |     |
| --- | ------- | ------ | -------- | --------- | ----- | --- | --- | --- | --- |

|     |     | (cid:4) |     |     | (cid:5) | (cid:4) |     |     | (cid:5) |
| --- | --- | ------- | --- | --- | ------- | ------- | --- | --- | ------- |

|     |     | −1/2φ(cid:7) |     | −1/2φ(cid:7) |        |     | −1/2ψ | −1/2ψ |     |
| --- | --- | ------------ | --- | ------------ | ------ | --- | ----- | ----- | --- |
|     | U=R | σ            |     | ··· σ        | , V=S  |     | σ     | ··· σ | .   |
|     |     | 1            | 1   | m            | m      |     | 1 1   | m     | m   |

thetruncatedHankelsingularvalues[16]. Thereexista lgorithmstoobtainabalanced
gr amians
reduced model via approximate computation of the for large-scale systems

[15, 10].

Letμ∈
3. IFP method in the linear setting. Rq be anunknown parameter

q
defining a system of interest. We assume that is large;   i.e., there are many more
parameters to infer than experiments we can afford to perform or predictions we
|     |         |       |        | ∈ Rr×q | observa tion |     |          |              |     |
| --- | ------- | ----- | ------ | ------ | ------------ | --- | -------- | ------------ | --- |
|     | wish to | make. | Let Oe | be     | the linear   |     | operator | representing | the |
p arameter
(usually indirect) measurementprocess mapping the space to the space of

experimental observables of dimension r < q. We wr ite experimental outputs ye =

μ.
Oe Inmanyinstancesitwillbeappropriatetomode   lsensorerror,inwhichcasewe
obtainyd =e(ye ,(cid:5))forsomeerrormodeleandameas ureoferror(cid:5). Ourformulation
will utilize the experimental output matrix Oe, but  our algorithms will be data-
|     | independentandthereforeadmitanyformoftheerrorm  |     |     |     |     |     | odele. |     |     |
| --- | ----------------------------------------------- | --- | --- | --- | --- | --- | ------ | --- | --- |
Formanyapplications

ofinterest,OewillbethecompositionofaPDEoperatorandanobservationoperator.

∈Rs×q
Likewise,thepredictionoperatorOp isanalogo   ustoOe butinsteadmeasures
prediction output quantities of interest in the space o f dimension s < r.1 We write
|     | prediction | yp =Op | μ.2 |     |     |     |     |     |     |
| --- | ---------- | ------ | --- | --- | --- | --- | --- | --- | --- |

In section 3.1 we define experiment and prediction observability and the associ-

ated gramians. Section 3.2 states our assumptions, gives important definitions, and

establishestheIFPproperty. Weconcludewithanalg orithmforobtainingabasisfor
efficient inversion. Finally, in section 3.3 we discuss th e numerical implementation of
complex ity.
|     | the algorithm | and | analyze | the computational |     |     |     |     |     |
| --- | ------------- | --- | ------- | ----------------- | --- | --- | --- | --- | --- |

observabili ty.
|     | 3.1. | Experiment |     | and prediction |     |     | Experiment | and prediction |     |
| --- | ---- | ---------- | --- | -------------- | --- | --- | ---------- | -------------- | --- |

observability extend the concept of observability of linear systems described in sec-

|     | tion 2.1 | to the | goal-orientedinference |     | setting. |     |     |     |     |
| --- | -------- | ------ | ---------------------- | --- | -------- | --- | --- | --- | --- |

1The assumption s < r is not necessary, but it does simpli fy the exposition. For almost all of

thefollowing,onecouldgeneralizebyreplacingswithmin(r,s) . Itisessentialonlythat r(cid:2)q and

s(cid:2)q.

2NotethatthephysicsunderlyingthePDEoperators(ifpre sent)inOe andOp neednotbethe
oper ational
same. Typically, experimental conditions will differ from conditions, and our method

admitsthatnaturally.

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

|     |     |     | GOAL-ORIENTEDINFEREN |     |     | CE  |     |     | A1885 |
| --- | --- | --- | -------------------- | --- | --- | --- | --- | --- | ----- |

μ
A measure of the experiment observability of a parameter   is given by the ex-
perimental output energy associated with it. We defi ne L e(μ) = (cid:3)ye (cid:3)2 = (cid:3)Oe μ(cid:3)2.
Consequently,theexperimentobservabilitygramianH  =O(cid:7) Oe canbedefinedsince
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD e e
| L e(μ)=μ(cid:7)He | μ.  |       |                |               |     |  gramian |              |     |          |
| ----------------- | --- | ----- | -------------- | ------------- | --- | -------- | ------------ | --- | -------- |
|                   |     | Since | the experiment | observability |     |          | is symmetric |     | and pos- |

itive semidefinite, it admits the decomposition He = VeLeV (cid:7), where Ve ∈ Rq×r is
|     |     |     |     |     |     |     | e   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∈ Rr×r
orthogonal and Le is diagonal with positive e   ntries. The columns of Ve are
eigenvectors of He with corresponding eigenvalues on the diagonal of Le. When we
solve the inverse problem, the pseudoinverse H† = V eL− 1V (cid:7) and its matrix factor
|          |      |      |              |       | e   | e   | e   |     |     |
| -------- | ---- | ---- | ------------ | ----- | --- | --- | --- | --- | --- |
|          | −1/2 |      |              |       |     |     |     |     |     |
| Ge =VeLe | will | play | an important | role. |     |     |     |     |     |

LetV e⊥ beanorthogonalbasiswhoserangeisthe orthogonalcomplementtothe
rangeofVe. Thenanyparameterμcanbedecompose dasμ=VeV (cid:7)μ+V e⊥V (cid:7) μ.
|     |     |     |     |     |     |     |     | e   | e ⊥ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observedfo rparameterμwhilethesecond
Thefirstcomponentinfluencesthedataye

component produces exactly zero experimental output. When we utilize data ye

to infer the parameter μ, the second component is determined by injecting outside

information through regularization and prior distribu tion in the deterministic and
| statistical | approaches, | respectively. |     |     |     |            |     |     |     |
| ----------- | ----------- | ------------- | --- | --- | --- | ---------- | --- | --- | --- |
|             |             |               |     |     |     | pa rameter | μ   |     |     |
A measure of the prediction observability of a is given by the pre-
 μ)
diction output energy associated with it. Define L p( = (cid:3)yp (cid:3)2 = (cid:3)Op μ(cid:3)2. The

|            |               |     |         | O(cid:7) |           |            | L     | p(μ) | μ(cid:7)Hp μ. |
| ---------- | ------------- | --- | ------- | -------- | --------- | ---------- | ----- | ---- | ------------- |
| prediction | observability |     | gramian | Hp =     | p Op then | f   ollows | since | =    |               |
It is also symmetric and positive semidefinite and t herefore has a decomposition
Hp = VpLpV (cid:7) analogous to He above. Similarly, any parameter μ can be de-
p
|     |     | (cid:7)μ+V |     | (cid:7) |     |     |     |     |     |
| --- | --- | ---------- | --- | ------- | --- | --- | --- | --- | --- |
composed as μ = VpV p⊥V μ. The first co mponent will pass through to
|     |     | p   |     | p ⊥ |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
predictions yp and is therefore necessary to accuratel y estimate; on the other hand,

the second component is in the kernel of Op and will therefore not contribute to yp.
Thus, the second component need not be accurately e stimated, or even estimated at

| all, to achieve | accurate | estimates |     | of yp. |     |     |     |     |     |
| --------------- | -------- | --------- | --- | ------ | --- | --- | --- | --- | --- |

TheIFPmethodwilllead to
| 3.2. | IFP algorithm. |     |     |     |     | awell-chosenbasisforinfer- |     |     |     |
| ---- | -------------- | --- | --- | --- | --- | -------------------------- | --- | --- | --- |

encespanningthelow-dimensionalsubspaceoftheparameterspacethatwillresultin

replicationof the predictions obtained by a traditional   approachto the linear inverse
problem. In this section, we will treat the truncated  SVD approach to the linear
inverse problem, and we will extend the method to th e Tikhonov-regularizedinverse
se ction
| problem | and Gaussian | statistical |     | inverse | problem | in  | 5.  |     |     |
| ------- | ------------ | ----------- | --- | ------- | ------- | --- | --- | --- | --- |

We begin with a truncated singular value decomposition (TSVD) approach to

the linear inverse problem. The inverse problem uses data yd and knowledge of Oe
to estimate the unknown parameter μ. In many app lications, however, the inverse
Th isdifficultyisusuallyovercome
problemisill-posedduetothevastnullspaceofOe.
form
by regularization. In this section, we consider a of subspace regularization by

seeking a solution only in the row space of Oe. In section 5.1, we will consider

| regularizationin | the | form | of a penalty | in  | the objective |   function. |     |     |     |
| ---------------- | --- | ---- | ------------ | --- | ------------- | ----------- | --- | --- | --- |
Let PSV(cid:7) = Oe be the SVD with P ∈ Rr×r, S  ∈ Rr×q, and V ∈ Rq×q. Let
| ∈Rq×r | ⊥      | ∈Rq×(q−r) |         | rowspaceand  |     |      |            |               |     |
| ----- | ------ | --------- | ------- | ------------ | --- | ---- | ---------- | ------------- | --- |
| Ve    | andV e |           | spanthe |              |     | null | spaceofOe, | respectively, |     |

such that V = [Ve ,V ⊥]. Let V ⊂ Rq be the r-dim ensional subspace spanned by
|     |     | e   |     | e   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
μ ∈ V
the columns of Ve. The TSVD approach searches fo   r e that reproduces the
| observed | data with | minimal | error | in (cid:6) 2-norm. | That | is , |     |     |     |
| -------- | --------- | ------- | ----- | ------------------ | ---- | ---- | --- | --- | --- |

|       |     |     |       |        | 1         |              |     |     |     |
| ----- | --- | --- | ----- | ------ | --------- | ------------ | --- | --- | --- |
|       |     |     | μTSVD |        | (cid:3)yd | −O μ(cid:3)2 | .   |     |     |
| (3.1) |     |     |       | =arg m | i n       |  e 2         |     |     |     |
µ ∈ V 2
|     |     |     |     |     | e   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

A1886 CHADLIEBERMANANDKARENW ILLCOX
The first-order optimality condition for (3.1) is obtained by imposing the con-
straint and setting the first derivative of the objective function to zero; i.e.,
(3.2) V e (cid:7) O (cid:7) e OeVea=V e (cid:7) O (cid:7) e y d ,
where a∈Rr is the vector of modal coefficients in the expansion xTSVD =Vea.
Substituting the reduced eigendecomposition of OT
e
Oe = He and noting that
V
e
TVe = I, (3.2) reduces to a = L−
e
1V
e
(cid:7)O(cid:7)
e
yd. Th erefore, the TSVD parameter
estimate is given by
μTSVD =VeL − e 1 V e (cid:7) O (cid:7) e y d .
In the traditional two-step approach, this estimate o f μ would then be utilized in
simulation to predict output quantities of interest
y
p
TSVD
=Op
μTSVD.
It is precisely these prediction outputs that the IFP method will reproduce.
The following derivation of the IFP basis resembl es, and in fact was inspired by,
balanced truncation model reduction [16]. It is not n ecessary, however, for there to
exist an underlying state space system to use the IFP method; it is sufficient to have
models only for the experiment and prediction operators Oe and Op.
Before stating the basis generation algorithm, we first define the key property of
the IFP method.
Property 1. A parameter estimate μ∗ has th e IFP property if it results in
prediction equaltothat of theprediction resultingfrom theTSVD parameter estimate;
i.e., yp(μ∗)=Op μ∗ =y
p
TSVD.
Ourgoalistofindans-dimensionalsubspaceW ⊂ Rq suchthatthe IFPsolution
1
(3.3) μIFP =arg min (cid:3)yd −Oe μ(cid:3)2
2
µ∈W 2
has Property 1. For now, we assume that such a subspace exists and is spanned by
the columns of the matrix W∈Rq×s. Then, we may write
(3.4) μIFP =W(W (cid:7) HeW) −1 W (cid:7) O (cid:7)
e
yd .
We will also need an important assumptionregard ingthe geometry ofthe exper-
iment and prediction observable subspaces.
Assumption 1. We will assume throughout that r ank(V
p
(cid:7)Ve)=s.
Assumption1isnotalimitingassumption; howeve r,ifrank(V
p
(cid:7)Ve)<s,thisim-
pliesthattherearesomelinearcombinationsofexperim entsorthogonaltopredictions;
i.e., there should be a suitable reformulation such that V p (cid:7)Ve is full rank.
We now define the IFP subspace.
Definition 3.1. An IFP subspace is an s-dimensional subspace W such that the
solution μIFP to (3.3) has Property 1 independent of t he data yd.
The definition of an IFP basis follows naturally.
Definition 3.2. Any basis W ∈ Rq×s is an IF P basis if its columns span an
IFP subspace W.
We now present an algorithm for obtaining an IFP basis W (we prove it in
section4.1)thatsimultaneouslydiagonalizestheproje ctedexperimentandprediction
observability gramians. Although the simultaneous d iagonalization is not necessary
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINFEREN CE A1887
Algorithm 2 IFP Basis Generation for TSVD approach
−1/2
1: Define Ge =VeLe .
2: Compute the reduced eigendecomposition ΨΣ 2 Ψ (cid:7) of G(cid:7) e O(cid:7) p OpGe.
−1/2
3: Define W=GeΨΣ .
toreplicatetheTSVDpredictions(anybasisforW wil ldo),itdoesprovideameasure
by which further reduction can be performed if desired .
The singular values on the diagonal of Σ are ana logous to the Hankel singular
values of balanced truncation. They represent a joint measure of the experiment
and prediction observability. While Algorithm 2 identifies a low-dimensional basis
for the IFP subspace, it is possible to truncate furth er. In this basis, eliminating
columns of W from the right is analogous to remov ing the least experiment and
prediction observable modes according to the joint me asure reflected by the singular
values.
3.3. IFP implementation and computational complexity. Algorithm 2
has two major computational steps. In step 1 we require the eigendecomposition of
theexperimentobservabilitygramianHe =O(cid:7)
e
Oe, wh ichhasrankr. Step2involves
an eigendecomposition of a matrix of rank s.
Forstep 1, efficientimplementationshouldinclude a code to performthe matrix-
vector product Hev as efficiently as possible, both in terms of storage and operation
cost. Oftentimes, particularly when the governing equ ations are given by PDEs, this
implies a matrix-free implementation. For problems of interest, the action Hev is
one forward and one adjoint solution starting from in itial condition v [5]. Let α(n)
be the cost of one time step of the PDE (depending on the mesh DOFs n) and K e
be the number of time steps until the last data are collected. Then the forward and
adjoint solutions cost 2α(n)K e. Since the experiment observability gramianhas rank
r, an iterative eigenvalue solver like Lanczos iteration will require at least 2rα(n)K e
to obtain the eigendecomposition, but it may not ex ceed this cost by much if the
eigenvalues are well separated [8]. Note here that r is independent of n and that
α(n) ∼ n if appropriate preconditioners are used. I f all operations are performed
iteratively, the storage requirements should not exceed a small constant number of
parameter vectors and therefore scale linearly with q. However, we do assume here
that we store the r eigenvalues and eigenvectors for a total cost of (q+1)r =qr+r.
The computation in step 2 contains two parts. First, the implementation should
include a matrix-free code for computing Hpv =O(cid:7)
p
O pv. Second, a rank s eigende-
compositionmustbecomputed. Thecodefortheaction ofthepredictionobservability
gramian on a vector Hpv will also manifest in forwar d and adjoint solves, although
the final time of the simulation K p > K e. Thus, the c ost is approximately 2α(n)K p
for each matrix-vector product. This computation is a part of the code that com-
putesthe matrix-vectorproductG(cid:7) e O(cid:7) p OpGev=L − e 1 /2 V e (cid:7)HpVeLevutilizedbythe
eigenvalue solver. Each such product requires in ord er (from right to left) r scalar
products, nr scalar products, r q-vector sums, 2α(n) K p for the action of Hp, r q-
vector inner products, and finally another r scalar p roducts. That is a total cost
of 2(4q+2)rα(n)K p for each matrix-vector product G (cid:7) e O(cid:7) p OpGev. Since this ma-
trix has rank s, we can expect approximately s such iterations giving a total cost
for step 2 of approximately 2(4q+2)rsα(n)K p. Ther e is negligible additional stor-
age required at this step since the storage of the eigen vectors Ve will dominate. We
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

| A1888 |     |     | CHADLIEBERMANANDKARENW |     |     |     |     | ILLCOX |     |     |
| ----- | --- | --- | ---------------------- | --- | --- | --- | --- | ------ | --- | --- |

|     |     |     | s   |     | r-dimensional |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- |
store the resulting eigenvalues and eigenvectors   for a storage cost of
| (r+1)s. |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
If we combine the cost of the first two steps and then account for the final ma-
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD
op eration
trix multiplication to obtain W, we have a total cost of approximately

2rα(n)K + 2(4q + 2)rsα(n)K + qrs2 and total s torage cost of approximately
|     | e   |     |     | p   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(q+1)r+(r+1)s+qs.
|     |     |     | While | the | IFP method | may | be   | more | computationallyexpen- |     |
| --- | --- | --- | ----- | --- | ---------- | --- | ---- | ---- | --------------------- | --- |
sivethantraditionalinference proceduresforthe solut ionofone-offinverseproblems,
the benefits of the IFP method are three-fold. First, i f data are collected repeatedly
th en
under the same experimental observation operator, the cost of determining the

IFP basis can be amortizedover the experiments. Second, the IFP basis encodes im-

portantinformationaboutthe processrelatinginference   andprediction, inparticular
through an analysis of the range of the IFP basis as it compares to the ranges of the
gramians of the experiment and prediction processes. The study of this relationship
regular ization
could play a role in determining the effects of and in designing future

experiments. Last, and perhaps most importantly, since the IFP method has data-

independent theory, it is feasible to move all of this computation   offline and utilize
only the resulting basisin anonline deployment. This offline-onlinedecompositionof
costcanmaketheIFPapproachefficientforinversepr oblemsolutionsonlightweight,

| portable | devices | in  | the field. |     |     |     |     |     |     |     |
| -------- | ------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- |

4. IFP linear theory. In this section we devel op the relevant theory for the
pro ve
IFP method in linear inverse problems. We first that the basis generated by
geome tric
Algorithm 2 leads to Property 1. We give a interpretation of the IFP

method in this setting. Finally, the section is concluded with a proof of dimensional

sthatmakesthe
| optimality, | showingthatthere |      |          | isnosubspaceofdimensionlessthan |     |     |     |     |     |     |
| ----------- | ---------------- | ---- | -------- | ------------------------------- | --- | --- | --- | --- | --- | --- |
| solution    | of (3.3)         | have | Property | 1.                              |     |     |     |     |     |     |

| 4.1. | Prediction |     | exactness. |     |          |      |        |           |           |          |
| ---- | ---------- | --- | ---------- | --- | -------- | ---- | ------ | --------- | --------- | -------- |
|      |            |     |            |     | We first | show | that   | the basis | generated | by Algo- |
rithm 2 defines an IFP subspace, i.e., that the solution  to (3.3) has Property 1.
Theorem 4.1. Algorithm 2 leads to a basis W  whose columns span an IFP
|     |     |     |     | μIFP |     |     | W   |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
subspace. Therefore, the solution to (3.3) with =range(W) has Property 1.

Proof. Let U = O(cid:7) OpGeΨΣ −3/2 and note that the columns of U are a basis
|     |     |     | p   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     |     | μ μ |     |
for the row space of Op. Thus, any two parameter e   stimates 1 and 2 satisfying
U(cid:7)(μ −μ ) = 0 will have the same prediction Op μ  1 = Op μ . We will now show
|     | 1 2 |     |     |     |     |     |     |     | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
U(cid:7)(μIFP−μTSVD) = 0. Substituting the optimality conditions for the TSVD and

| IFP | optimization | problems, |     | we find |     |     |     |     |     |     |
| --- | ------------ | --------- | --- | ------- | --- | --- | --- | --- | --- | --- |

|       | (cid:7) (μIFP−μTSVD |     |     | (cid:7)  |     | (cid:7) | −1 W  | (cid:7) (cid:7) | −VeL − 1 (cid:7) | (cid:7) . |
| ----- | ------------------- | --- | --- | -------- | --- | ------- | ----- | --------------- | ---------------- | --------- |
| (4.1) | U                   |     |     | )=U (W(W |     | HeW)    |       | O e             | e V e O          | e )yd     |

| By construction, |     | we  | have |     |     |     |     |     |     |     |
| ---------------- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |

|     | U   | (cid:7) W=Σ | −3/2 Ψ | (cid:7) G (cid:7) O | (cid:7) OpGeΨΣ | −1/2 | = Σ | −3/2 Σ | 2 Σ −1/2 =I, |     |
| --- | --- | ----------- | ------ | ------------------- | -------------- | ---- | --- | ------ | ------------ | --- |
|     |     |             |        | e                   | p              |      |     |        |              |     |

where we have used the orthonormalityof Ψ and the  eigendecompositionfrom Algo-
relati on
| rithm | 2. Furthermore, |     | the | basis W | satisfies | the |     |     |     |     |
| ----- | --------------- | --- | --- | ------- | --------- | --- | --- | --- | --- | --- |

|     |     | W (cid:7) HeW=Σ |     | −1/2 Ψ (cid:7) | G (cid:7) VeLeV | (cid:7) | GeΨΣ  | −1/2, |     |     |
| --- | --- | --------------- | --- | -------------- | --------------- | ------- | ----- | ----- | --- | --- |
|     |     |                 |     |                | e               | e       |       |       |     |     |
(cid:7)
|     |     |     |     | −1/2 (cid:7) | −1/2 | (cid:7)   |       | −1/2  | −1/2 |     |
| --- | --- | --- | --- | ------------ | ---- | --------- | ----- | ----- | ---- | --- |
|     |     |     | =Σ  | Ψ            | L e  | V e VeLeV | e     | VeL e | ΨΣ   |     |
|     |     |     |     | −1/2 (cid:7) | −1/2 |           | −1.   |       |      |     |
|     |     |     | =Σ  | Ψ            | ΨΣ   | =Σ        |       |       |      |     |

| Using | these | facts, (4.1) | reduces | to  |     |     |     |     |     |     |
| ----- | ----- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |

|     |     | U (cid:7) (μIFP−μTSVD |     | )=(ΣW |     | (cid:7) O (cid:7) −U | (cid:7) V  | eL − 1 V | (cid:7) O (cid:7) )yd . |     |
| --- | --- | --------------------- | --- | ----- | --- | -------------------- | ---------- | -------- | ----------------------- | --- |
|     |     |                       |     |       |     | e                    |            | e        | e e                     |     |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINFEREN CE A1889
We now have ΣW(cid:7)O(cid:7) =Σ 1/2 Ψ (cid:7) G(cid:7)O(cid:7) and
e e e
U (cid:7) VeL −
e
1 V
e
(cid:7) O (cid:7)
e
=Σ −3/2 Ψ (cid:7) G (cid:7)
e
O (cid:7)
p
OpGeG (cid:7)
e
O (cid:7)
e
=Σ 1/2 Ψ (cid:7) G (cid:7)
e
O (cid:7)
e
.
ThisdemonstratesthatU(cid:7)(μIFP−μTSVD)=(Σ 1/2 Ψ (cid:7) G(cid:7)
e
O(cid:7)
e
−Σ 1/2 Ψ (cid:7) G(cid:7)
e
O(cid:7)
e
)yd =
0 and therefore proves that y
p
IFP =y
p
TSVD for all data yd.
Note that Theorem 4.1 holds irrespective of data yd. The IFP method inherits
the sensitivity to noise of the TSVD approach.
4.2. Geometric interpretation. Of particular interest is the geometry of the
approach. ThesolutionμIFP isobtainedasthe obliqueprojectionofμTSVD basedon
the projector Π = GeΨΨ(cid:7)G(cid:7)
e
He. That is to say, μI FP = ΠμTSVD independent of
the data. We show first that Π is an oblique projecto r.
Theorem 4.2. The matrix Π=GeΨΨ(cid:7)G(cid:7)
e
He i s an oblique projector.
Proof. We first show that Π is a projector, and then we establish that its range
and null space are not orthogonal complements. We have
Π 2 =GeΨΨ (cid:7) G (cid:7) e HeGeΨΨ (cid:7) G (cid:7) e He =GeΨΨ (cid:7) ΨΨ (cid:7) G (cid:7) e He =GeΨΨ (cid:7) G (cid:7) e He =Π.
2
Since Π = Π, Π is a projector. An orthogonal proje ctor has orthogonal range and
nullspaces. Anyprojectorthatisnotanorthogonalpr ojectorisanobliqueprojector.
Therefore, it suffices for us to obtain a vector v ∈Rq such that (Πv)(cid:7)(v−Πv)(cid:8)=0
to show that Π is an oblique projector since Πv∈ran ge(Π) and v−Πv∈null(Π).
We assumethatLe (cid:8)=Iingeneral; ifitis, then Π isanorthogonalprojector. Let
z∈Rr bechosensuchthatΨ(cid:7)z=0butthatΨ(cid:7)Lez(cid:8)= 0. Thendefinev=VeL 1 e /2 z.
Then if we write out the expression above, we find
(4.2) (Πv) (cid:7) (v−Πv)=v (cid:7) VeΛV
e
(cid:7) v−v (cid:7) VeΛΛ (cid:7) V
e
(cid:7) v,
where Λ = L 1 e /2 ΨΨ(cid:7)L − e 1/2 . Based on our choice of v above, we find that the first
term on the right-hand side vanishes; i.e.,
v (cid:7) VeΛV
e
(cid:7) v=z (cid:7) LeΨΨ (cid:7) z =0.
The second term on the right-hand side of (4.2) can be rewritten as (cid:3)Λ (cid:7) V(cid:7)v(cid:3)2 =
e
(cid:3)L − e 1/2 ΨΨ(cid:7)Lez(cid:3)2 ≥ 0. Since we chose z such that Ψ (cid:7)Lez (cid:8)= 0, the second term is
positive. This implies that we have found a v such t hat (Πv)(cid:7)(v−Πv) (cid:8)= 0, and
therefore Π is an oblique projector.
Theorem 4.3. The parameter estimate μIFP obtained using the IFP method is
the oblique projection under Π of the TSVD solution μTSVD.
Proof. Using the basisW obtainedby Algorithm 2 the IFP solutionis computed
as
μIFP =W(W (cid:7) HeW) −1 W (cid:7) O (cid:7)
e
yd .
Since the TSVD solution obtained always reproduces the data exactly (even under
noisy data conditions), we can write yd =Oe μTSVD. Therefore,
μIFP
=W(W
(cid:7)
HeW)
−1
W
(cid:7)
H e
μTSVD.
Recalling that W(cid:7)HeW=Σ −1 and that W=GeΨΣ −1/2 , we have
μIFP =GeΨΨ (cid:7) G (cid:7)
e
He μTSVD =Πμ TSVD.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

A1890 CHADLIEBERMANANDKARENW ILLCOX
4.3. Dimensional optimality of the IFP subspace. It is natural to ask
whethertheIFPsubspaceofdimensionsisthe subspa ceofminimumdimensionsuch
that the solution of (3.3) has Property 1. We now sho w that there does not exist an
s˜-dimensional subspace W˜ for s˜<s such that the solu tion of (3.3) has Property 1.
Theorem 4.4. The IFP subspace W is thesubspa ce of minimum dimension such
that the solution to (3.3) has Property 1.
Proof. InviewofAssumption1,thepredictableco mponentoftheTSVDsolution
is obtained from the data by the operation
μT
p
SVD =VpV
p
(cid:7)μTSVD =VpV
p
(cid:7) VeL −
e
1 V
e
(cid:7) O (cid:7)
e
yd ,
where the matrix VpV
p
(cid:7)VeL−
e
1V
e
(cid:7)O(cid:7)
e
transforming data yd to μT
p
SVD has rank s.
Let s˜ < s and W˜ ∈ Rq×s˜ be a basis for any s˜-dim ensional subspace W˜. Based
on the IFP formulation the matrix from data yd to predictable component of the
IFP estimate μI
p
FP = VpV
p
(cid:7)μIFP is VpV
p
(cid:7)W˜ (W˜ (cid:7)H eW˜ )−1W˜ (cid:7)O(cid:7)
e
. In order for
xI
p
FP = xT
p
SVD for arbitrary yd it must be the case that VpV
p
(cid:7)VeL−
e
1V
e
(cid:7)O(cid:7)
e
=
VpV
p
(cid:7)W˜ (W˜ (cid:7)HeW˜ )−1W˜ (cid:7)O(cid:7)
e
. However, we know t hat the matrix on the left has
rank s and the matrix on the right has rank s˜ (cid:8)= s , establishing a contradiction.
Therefore, a basis permitting Property 1 must have d imension at least s. Thus, an
IFP subspace, which has dimension s, is dimensionally optimal.
5. Extensions of the IFP method. We extend the IFP methodto Tikhonov-
regularizedinverseproblemsandGaussianstatisticalinverseproblemsinthissection.
It is shown that only a small modification to the IFP method above is necessary to
apply the goal-orientedapproach to these cases.
5.1. Tikhonov-regularized inverse problem. Anothermethodforregulariz-
ing ill-posed inverse problems is adding a penalty term to the objective function [9].
The idea is to select the parameter that most closely matches the experimental data
and is minimum under some prescribed norm. The m ain effect is a modification of
the experiment observability gramian in the algorithm .
A Tikhonov-regularizedinverse problem [9] has the form
1 1
(5.1) μTR =arg min (cid:3)yd −Oe μ(cid:3)2
2
+ (cid:3)Rμ(cid:3)2
2
,
µ∈Rq 2 2
where we assume the regularization parameter weighting the two terms has been
incorporatedintotheregularizationmatrixR. Forthes eformulations,theexperiment
observability gramianbecomes O(cid:7)
e
Oe+R(cid:7)R, where R(cid:7)R is assumed to fill atleast
the null space of O(cid:7)
e
Oe, making the problem (5.1) we ll-posed.
The optimality condition for the Tikhonov-regularized inverse problem (5.1) is
given by
(O (cid:7)
e
Oe+R (cid:7) R)μTR =O (cid:7)
e
yd ,
whereweassumethatRischosensuchthatO(cid:7)
e
Oe+R (cid:7)Rhasrankq andispositive
definite. The solution of (5.1) is then given by
μTR =(O (cid:7)
e
Oe+R (cid:7) R) −1 O (cid:7)
e
yd ,
and the associated prediction is
y
p
TR
=Op
μTR.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINFEREN CE A1891
WewillnowshowthatwecanmodifytheIFPmethodofsection3.2fortheinverse
problem (5.1) to once again replicate the predictions without inverting for all of the
parametric modes. The key here is a modification to the experiment observability
gramian. In particular,we haveHe =O(cid:7)
e
Oe+R(cid:7)R. Given anIFP subspaceW, we
obtain the IFP solution
1 1
(5.2) μIFP =arg min (cid:3)yd −Oe μ(cid:3)2
2
+ (cid:3)Rμ(cid:3)2
2
.
µ∈W 2 2
However, the IFP basis W is now obtained by Algorithm 3.
Algorithm 3 IFP Basis Generation for Tikhonov-reg ularizedapproach
1: DefineGe=VeL − e 1/2 ,whereVeLeV e (cid:7)istheeigend ecompositionofO(cid:7) e Oe+R(cid:7)R.
2: Compute the reduced eigendecomposition ΨΣ 2 Ψ (cid:7) of G(cid:7) e O(cid:7) p OpGe.
3: Define W=GeΨΣ
−1/2
.
The eigendecomposition in step 1 of Algorithm 3 will lead to square eigenvector
matrices Ve ∈ Rn×n since He is full rank by design o f R, which increases both the
operationandstoragecostofthealgorithm. Itwillbe necessarytoobtainneigenvec-
tors to maintain prediction exactness, and this cost could be prohibitive. Otherwise,
one may choose to truncate the eigendecomposition b ased on the decay of the eigen-
valuesandobtainanapproximationtoourmethod. It shouldbementioned,however,
that since R is specified, the cost of each matrix-vect or product Hev should not be
much greater than the cost for the unregularized experiment observability gramian
in the TSVD approach in section 3.2. So although there are a total of n (instead of
r) eigenvectors to compute, the cost of obtaining each one is still about the same. It
may also be possible to obtain the eigendecomposition more efficiently by leveraging
the symmetry of the two matrices O(cid:7)
e
Oe and R(cid:7)R b y providing an estimate of the
eigenvalues based on the eigenvalues of O(cid:7)
e
Oe and R(cid:7) R separately [14].
Theorem 5.1. The predictions yIFP arising from the IFP solution (see (3.4))
p
μIFP of (5.2) with basis W defined by Algorithm 3 are identical to the Tikhonov-
regularized predictions yTR.
p
Proof. The proof is exactly the same as the proof of Theorem 4.1. Algorithms 2
and3 workwiththe eigendecompositionofHe, which has been suitably redefinedfor
the Tikhonov-regularizedinverse problem here.
5.2. Linear Gaussian statistical inverse problem. One way to account for
uncertainty in prior knowledge and uncertainty in sen sor measurements is through a
statisticalformulationoftheinverseproblem. Inthisse ction,wedemonstratehowthe
IFPmethodologycanbeextendedtothestatisticalset tingusingaBayesianapproach
with aGaussianpriorandGaussianlikelihood. The so lutionto the statistical inverse
problem is a random variable and therefore has a distribution, which in this case
is also Gaussian due to the linearity. That distribution over the parameter is then
propagatedthroughtotheprediction,resultinginadis tributionoverpredictionsthat
we refer to as the posterior predictive. Instead of fi nding a single estimate of the
predictions, we will determine a mean and covariance estimate. The mean estimate
is obtained by the IFP method for a specific Tikhonov-regularized inverse problem;
i.e., the procedure discussed in section 5.1 is all that is required. We show that
the covariance estimate can be obtained at minimal a dditional cost through matrix
multiplications involving the IFP basis W and singula r values Σ.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

| A1892 |     | CHADLIEBERMANANDKARENW |     |     |     |     |     | ILLCOX |     |     |
| ----- | --- | ---------------------- | --- | --- | --- | --- | --- | ------ | --- | --- |

|     | μ ∼ N(0,Γ0) |     |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Let be the multivariate Gaussian   random variable with mean 0
and covariance Γ0 representing our prior knowledge  of the unknown parameter.3
We assume that the measurements we make are corr upted by independent additive
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD
|          |        | (cid:4)=yd | −Oe μ∼N(0,σ2I) |     |     |      | zero mean |              |     | σ2. |
| -------- | ------ | ---------- | -------------- | --- | --- | ---- | --------- | ------------ | --- | --- |
| Gaussian | errors |            |                |     |     | with |           | and variance |     |     |

Giventhatthemapfromparameterstoexperimentaloutputsislinear,byBayes’s

| rule, we | write the | posterior | estimate |     | of the | parameter |     |     |     |     |
| -------- | --------- | --------- | -------- | --- | ------ | --------- | --- | --- | --- | --- |

|     |     |     |     | μ|yd | ∼N(μ | ,Γπ), |     |     |     |     |
| --- | --- | --- | --- | ---- | ---- | ----- | --- | --- | --- | --- |
|     |     |     |     |      |      | π     |     |     |     |     |

| where |     |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

|       |     |     | =σ−2  |          | − 1 +σ−2 | (cid:7) | −1  | (cid:7) |     |     |
| ----- | --- | --- | ----- | -------- | -------- | ------- | --- | ------- | --- | --- |
| (5.3) |     |     | μ     | (Γ       |          | O Oe)   |  O  | yd ,    |     |     |
|       |     |     | π     |          | 0        | e       |     | e       |     |     |
|       |     |     |       | − 1 +σ−2 | (cid:7)  | −1.     |     |         |     |     |
|       |     |     | Γπ=(Γ |          | O        | Oe)     |     |         |     |     |
|       |     |     |       | 0        | e        |         |     |         |     |     |

Recall, however, that we are interested only in the statistics of the prediction

arising from simulations utilizing this parameter. That   is, the posterior predictive

|     |     |     |     | |yd ∼N(Op | μ   | ,OpΓπO | (cid:7) | ).  |     |     |
| --- | --- | --- | --- | --------- | --- | ------ | ------- | --- | --- | --- |
|     |     |     | yp  |           |     | π      |   p     |     |     |     |

|yd
It is this posterior predictive distribution yp that will be replicated by the IFP
| method. |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
WewillnowshowthattheIFPapproachcanobtain
|     |     |     |     |     |     |     |     | theposteriorpredictive. |     | First |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | ----- |
a s
note that the posterior predictive mean is obtained the solution to a Tikhonov-

| regularized | inverse | problem. |     |     |     |     |     |     |     |     |
| ----------- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |

| Theorem |     | 5.2. |           |            |     |      | μ   |               |            |       |
| ------- | --- | ---- | --------- | ---------- | --- | ---- | --- | ------------- | ---------- | ----- |
|         |     | The  | posterior | predictive |     | mean | Op  | π is obtained | by solving | (5.2) |
− 1
with W generated by Algorithm 3, where R is chosen such that R(cid:7)R=σ2Γ .
0
WefirstrewritetheTikhonov-regularizedin verseproblem(5.1)toaccount
Proof.
searc h
| for the sensor | error | and | prior | knowledge; | i.e., | we  |     | for the parameter |     |     |
| -------------- | ----- | --- | ----- | ---------- | ----- | --- | --- | ----------------- | --- | --- |

|     |     | μ∗  |          | 1   | (cid:3)yd −Oe | μ(cid:3)2 | 1 σ 2μ(cid:7) | − 1μ |     |     |
| --- | --- | --- | -------- | --- | ------------- | --------- | ------------- | ---- | --- | --- |
|     |     |     | =arg min |     |               |           | +             | Γ    |     |     |
|     |     |     | µ∈Rq     | 2   |               | 2         | 2             | 0    |     |     |

|       |     |     |        |       | 1             | μ(cid:3)2 |   1  | μ(cid:7) − 1μ. |     |     |
| ----- | --- | --- | ------ | ----- | ------------- | --------- | ---- | -------------- | --- | --- |
| (5.4) |     |     | =arg m | i n   | (cid:3)yd −Oe |           | +    | Γ              |     |     |
|       |     |     |        | 2σ2   |               |           | 2  2 | 0              |     |     |
|       |     |     | µ      | ∈ R q |               |           |      |                |     |     |

We now show that this is precisely the posterior me an. The first-order optimality

| condition | of (5.4) | is given | by  |     |     |     |     |     |     |     |
| --------- | -------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     | − 1  | +σ−2 | (cid:7) Oe)μ∗ | =σ−2 | O  (cid:7) | ,   |     |     |
| --- | --- | --- | ---- | ---- | ------------- | ---- | ---------- | --- | --- | --- |
|     |     |     | (Γ 0 |      | O e           |      | e          | yd  |     |     |

|                |     | μ∗   | σ−2(Γ | − 1 +σ−2O(cid:7) |     | Oe)−1O(cid:7) | y    |               |     | μ          |
| -------------- | --- | ---- | ----- | ---------------- | --- | ------------- | ---- | ------------- | --- | ---------- |
| whose solution |     | is = |       | 0                | e   |               | e d. | This is equal | to  | π given in |

(5.3). The remainder of the proof is completely analogous to that of

| Theorem | 5.1. |     |     |     |     |     |     |     |     |     |
| ------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thefollowingtheoremstatesthattheposteriorpre dictivecovariancecanberecov-
eredbyamatrixmultiplicationinvolvingtheIFPbasis Wandthediagonalmatrixof
posteriorp redictive
| singularvalues |     | Σ alreadycomputed |     |     | in the |     |     | meanobtainedabove. |     |     |
| -------------- | --- | ----------------- | --- | --- | ------ | --- | --- | ------------------ | --- | --- |

Theorem 5.3. The posterior predictive covarian ce can be obtained as a matrix

|     |     |     |     |     | W   |     |     | Σ   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
multiplication involving the IFP basis and singular   values from Algorithm 3
| since |     |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     |       |     | (cid:7) |     | (cid:7) (cid:7) |     |     |     |
| --- | --- | --- | ----- | --- | ------- | --- | --------------- | --- | --- | --- |
|     |     |     | OpΓπO |     | =OpWΣW  |     | O               | .   |     |     |
|     |     |     |       |     | p       |     | p               |     |     |     |

| 3Themethodreadilyadmitspriorswithnonzeromean. |     |     |     |     |     |     | Bot h |                |          |        |
| --------------------------------------------- | --- | --- | --- | --- | --- | --- | ----- | -------------- | -------- | ------ |
|                                               |     |     |     |     |     |     |       | thetraditional | approach | andIFP |
methodwouldthentargetthedeviationfromthemean;thecov arianceremainsunchanged.

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINFEREN CE A1893
Proof. The posterior predictive covariance is given by
(5.5) OpΓπO (cid:7)
p
=Op(Γ −
0
1 +σ−2 O (cid:7)
e
O e) −1 O (cid:7)
p
.
Recall that He = Γ −
0
1 +σ−2O(cid:7)
e
Oe is full rank; the refore, H−
e
1 = VeL−
e
1V
e
(cid:7) and
VeL−
e
1V
e
(cid:7) =GeG(cid:7)
e
. Substituting into (5.5), we find
(5.6) OpΓπO (cid:7)
p
=OpGeG (cid:7)
e
O (cid:7)
p
.
Since range(Ψ)⊥ ⊂ null(OpGe) and (I − ΨΨ (cid:7) ) is the orthogonal projector onto
range(Ψ)⊥, we have OpGe(I − ΨΨ (cid:7) ) = 0 and th erefore OpGe = OpGeΨΨ (cid:7) .
Substituting into (5.6), we find
OpΓπO (cid:7)
p
=OpGeΨΨ (cid:7) G (cid:7)
e
O (cid:7)
p
.
−1/2 −1/2
Inserting the identity Σ ΣΣ =I, we obtain
OpΓπO (cid:7)
p
=OpGeΨΣ −1/2 ΣΣ −1/2 Ψ (cid:7) G (cid:7)
e
O (cid:7)
p
= OpWΣW (cid:7) O (cid:7)
p
.
In the next section, we will apply the IFP metho d to a two-dimensional (2-D)
advection-diffusion model problem simulating contaminant transport.
6. Application to 2-D advection diffusion. Consider a contaminant inver-
sion and prediction problem modeled by advection d iffusion in two dimensions. A
one-time contaminant release advects and diffuses throughout the domain. A hand-
ful of sensors measuring concentration of the contaminant give localized readings at
discrete times. We wish to predict output quantities of interest depending on the
contaminant concentration in the domain at later tim es. In section 6.1 we provide
detailsaboutthe problemdescription. Insection6.2w epresentthe numericalresults
corroborating the theory developed above.
6.1. Problem description. Let z = (z 1 ,z 2) b e the spatial coordinates of a
2-D rectangular domain Ω = {(z 1 ,z 2)|0≤z 1 ≤1, 0≤ z 2 ≤0.4}. Denote by ∂Ω the
boundaryofthatdomain. Letc(z,t):Ω×R + →R +be thecontaminantconcentration
atzandtimet,whereR + =[0,∞). Weprescribeambi entwindvelocityu=(1.5,0.4)
constantthroughoutthedomain. Letthediffusivity κ =0.02alsobeconstant. Given
initial condition c 0(z) = c(z,0), the contaminant evo lves in time according to the
advection-diffusion equation
∂c
(6.1) =−κ∇2c+u·∇c, z∈ Ω,t>0,
∂t
(6.2) ∇c·n=0, z∈ ∂Ω,t>0,
where ∇=( ∂ , ∂ ) andn denotes the outward-point ingunit normalon eachof the
four segment ∂ s z o 1 f ∂ ∂ z Ω 2 .
The experimental outputs ye(t) = (y e1 (t),y e2 (t),. ..,y ens (t)) at time t are given
by localized integrals of the contaminant concentration, i.e.,
(cid:6) (cid:7) (cid:8)
1
(6.3) y ei (t)=
Ω
c(z,t)exp − 2σ
e
2 (cid:3)z−zi (cid:3)2 dz , i=1,2,...,n s ,
wherezi is the locationofthe ithsensor,σ e =0.01is a measureofthe sensingradius
for all sensors, (cid:3)·(cid:3) represents the Euclidean norm in R2, and n s is the number of
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

| A1894 |     |     | CHADLIEBERMANANDKARENW |     |     |     |     | ILLCOX |     |     |
| ----- | --- | --- | ---------------------- | --- | --- | --- | --- | ------ | --- | --- |

ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD

|     |     | Fig.6.1. |     | The domain | and | the eight | sensor centerlocations. |     |     |     |
| --- | --- | -------- | --- | ---------- | --- | --------- | ----------------------- | --- | --- | --- |

conce ntration
sensors distributed in the domain. Contaminant readings are available

only at discrete times t=t 0 ,t 1 ,...,t nr , where n r is th e number of readings. In what

| follows, | we  | will denote | the | concatenation |     | of experimental |     | outputs | as  |     |
| -------- | --- | ----------- | --- | ------------- | --- | --------------- | --- | ------- | --- | --- |

|     |     |     |     | (cid:9) |     |     |     |     | (cid:10) |     |
| --- | --- | --- | --- | ------- | --- | --- | --- | --- | -------- | --- |
(cid:7)
| (6.4) |     |     | ye  | = y (cid:7)(t | 0)  | y (cid:7)(t 1) | ··· y (cid:7) |  (t ) | .   |     |
| ----- | --- | --- | --- | ------------- | --- | -------------- | ------------- | ----- | --- | --- |
|       |     |     |     | e             |     | e              | e             | nr    |     |     |

|       | ∈Rr, |       | r   | =n n |        |           | exp eriments, |     |              |          |
| ----- | ---- | ----- | --- | ---- | ------ | --------- | ------------- | --- | ------------ | -------- |
| Then, | ye   | where |     | s r. | In our | numerical |               |     | we use eight | sensors. |

The domain and sensor locations are shown in Figure 6.1. The sensors are placed in

thedomainwithknowledgeofthesyntheticinitialcontaminantconcentrationbutare

not chosen with consideration for any of the outputs of interest. Both the IFP and
traditionalapproachesutilize the same sensorconfigur ation. We makemeasurements
|         |          | t=Δt,2Δt,...,30Δt, |     |     |     |       | Δt=5×  | 10−3. |     |     |
| ------- | -------- | ------------------ | --- | --- | --- | ----- | ------ | ----- | --- | --- |
| at time | instants |                    |     |     |     | where |        |       |     |     |

For the numerical experiments we compare prediction outputs from the three

traditional methods to their respective IFP implementations. We define three time-

| dependent | prediction |     | outputs | of  | interest | and two | scala r | prediction | outputs. |     |
| --------- | ---------- | --- | ------- | --- | -------- | ------- | ------- | ---------- | -------- | --- |
Let ∂Ωr = {(z ,z 2)|z = 1, 0<z <0.4} denote the right boundary of the do-
|     |     |     | 1   | 1   |     | 2   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Onepredictionoutputquantityofinterestisthe totalcontaminantpropagating
main.

outwardthroughthisboundaryasafunctionoftimein theinterval60Δt≤t≤70Δt,

i.e.,

|     |     |     |        | (cid:6)    |     |     |         |          |     |     |
| --- | --- | --- | ------ | ---------- | --- | --- | ------- | -------- | --- | --- |
|     |     |     | y (t)= | c(z,t)u·nr |     | dz  | , 60Δt  | ≤t≤70Δt, |     |     |
|     |     |     | p0     |            |     | 2   |         |          |     |     |

∂Ωr

|       | =(1,0) |     |        |                  |     |      | normal for |     |                 |     |
| ----- | ------ | --- | ------ | ---------------- | --- | ---- | ---------- | --- | --------------- | --- |
| where | nr     |     | is the | outward-pointing |     | unit |            | the | right boundary. |     |

We define a second prediction output of interest that is the total contaminant

|                      |        |     |       |          |          |        |         |       | {(z ,z 2)|0.6023 | ≤   |
| -------------------- | ------ | --- | ----- | -------- | -------- | ------ | ------- | ----- | ---------------- | --- |
| contained            | within |     | a box | on the   | interior | of the | domain. |   Let | Ω1 = 1           |     |
| z 1 ≤0.6932,0.2000≤z |        |     | 2     | ≤0.2909} | and      | define |         |       |                  |     |
|                      |        |     |       | (cid:6)  |          |        |         |       |                  |     |

|     |     |     | y (t)= |     | c(z,t)dz | dz , | 25Δt≤ | t≤50Δt. |     |     |
| --- | --- | --- | ------ | --- | -------- | ---- | ----- | ------- | --- | --- |
|     |     |     | p1     |     |          | 1 2  |       |         |     |     |
Ω1

For the demonstration of the IFP methodology in the statistical setting, we will

|                      |        |            |     |           |            |        |              |         | {(z ,z 2)|0.6023≤ |     |
| -------------------- | ------ | ---------- | --- | --------- | ---------- | ------ | ------------ | ------- | ----------------- | --- |
| use two              | scalar | prediction |     | output    | quantities | of     | interest     |   . Let | Ω2 = 1            |     |
| z 1 ≤0.6932,0.1000≤z |        |            | 2   | ≤0.1909}; | see        | Figure | 6.1. De fine |         |                   |     |
|                      |        |            |     | (cid:6)   |            |        |              |         |                   |     |

|     |     |     | y (t)= |     | c(z,t)dz | dz , | 25Δt≤ | t≤50Δt. |     |     |
| --- | --- | --- | ------ | --- | -------- | ---- | ----- | ------- | --- | --- |
|     |     |     | p2     |     |          | 1 2  |       |         |     |     |
Ω2

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

|     |     |     |     | GOAL-ORIENTEDINFEREN |     |     |     | CE  |     |     | A1895 |
| --- | --- | --- | --- | -------------------- | --- | --- | --- | --- | --- | --- | ----- |

|     |     |     |     |     |     | Table | 6.1 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |

Standard deviations and center locations for the five Gaussian plumes summed to form the
(6.5)usedtogeneratethesyntheticdataforthe numericalexperiments.
|     | initialcondition |     |     |     |     |     |     |     |     |     | Theinitial |
| --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- |

| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD | condition | ispictured | inFigure | 6.2. |     |     |     |     |     |     |     |
| ------------------------------------------------------------------------------------------------------------------------------------ | --------- | ---------- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     |     | i   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | 1   | 2   | 3   | 4 5 |     |     |     |

|     |     |     |     | α i | 0.07 | 0.05 | 0.07 | 0.05 0.05 |     |     |     |
| --- | --- | --- | --- | --- | ---- | ---- | ---- | --------- | --- | --- | --- |

|     |     |     |     | z 1i | 0.20 | 0.25 | 0.35 | 0.45 0.55 |     |     |     |
| --- | --- | --- | --- | ---- | ---- | ---- | ---- | --------- | --- | --- | --- |
0.20
|     |     |     |     | z 2i | 0.15 | 0.15 | 0.20 | 0.12 |     |     |     |
| --- | --- | --- | --- | ---- | ---- | ---- | ---- | ---- | --- | --- | --- |

Fig. 6.2. The initial contaminant concentration c 0(z) used to generate synthetic data for the

numerical experiments.

Ourthird andfourthpredictionoutputs ofinterestare the time-integratedquantities
|     |     |     | (cid:6) |        |         |     |     |  (cid:6) |          |     |     |
| --- | --- | --- | ------- | ------ | ------- | --- | --- | -------- | -------- | --- | --- |
|     |     |     |         | 50Δt   |         |     |     |   50Δt   |          |     |     |
|     |     |     | y       |        | y (t)dt |     | y   |          | y (t)dt. |     |     |
|     |     |     | p3 =    |        | p1      | and | p4  | =        | p2       |     |     |
|     |     |     |         | t=25Δt |         |     |     |   t=25Δt |          |     |     |
data to
The IFP method utilizes the experimental infer those components of

the parameter that are relevant for predicting the output quantities of interest. Our

|     | numericalexperimentsgeneratesyntheticdatabyprescribinganinitialconditionthat |             |     |         |       |     |     |     |     |     |     |
| --- | ---------------------------------------------------------------------------- | ----------- | --- | ------- | ----- | --- | --- | --- | --- | --- | --- |
|     | is a sum                                                                     | of Gaussian |     | plumes, | i.e., |     |     |     |     |     |     |

|     |       |     |     |         |          |     | (cid:7) |               | (cid:8)    |     |     |
| --- | ----- | --- | --- | ------- | -------- | --- | ------- | ------------- | ---------- | --- | --- |
|     |       |     |     |         | (cid:2)5 |     |         |               |            |     |     |
|     |       |     |     |         | 1        |     |         | 1             |            |     |     |
|     | (6.5) |     |     | c 0(z)= | √        | exp | −       | (cid:3)z  −zi | (cid:3)2 , |     |     |
|     |       |     |     |         | α 2π     |     | 2α2     |               |            |     |     |
|     |       |     |     |         | i        |     |         | i             |            |     |     |
i=1

wherethestandarddeviationsα andcenterszi,i=1, 2,...,5,aregiveninTable6.1.
i
 For
The initial condition is pictured in Figure 6.2. reference we present four

snapshots of the contaminant concentration in the do main at times t = 10Δt,30Δt,

50Δt,70Δt
|     |     | in  | Figure | 6.3. The | synthetic | data | is  | corrupted   | by noise | for our | experi- |
| --- | --- | --- | ------ | -------- | --------- | ---- | --- | ----------- | -------- | ------- | ------- |

|     | Fig.          | 6.3. |           |             |             |         |         | c oncentration |     |            |            |
| --- | ------------- | ---- | --------- | ----------- | ----------- | ------- | ------- | -------------- | --- | ---------- | ---------- |
|     |               | The  | evolution | of the      | contaminant | whose   | initial |                |     | isshown in | Figure 6.2 |
|     | at time steps | (a)  | t=10Δt,   | (b) t=30Δt, | (c)         | t=50Δt, | and     | (d ) t=70Δt.   |     |            |            |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

A1896 CHADLIEBERMANANDKARENW ILLCOX
ments by adding random errors distributed normally with zero mean and variance
σ2 =0.01.
The goal of our IFP method is not to obtain the true output of interest based
onthe true parameterbut rather to matchthe predict ionobtainedby employing any
of the traditional inference formulations discussed above. In other words, we are not
proposing to improve accuracy of inference but rather to exploit final goals to make
existinginferencemethodsmoreefficientonlineandm oretransparentwithrespectto
injected information.
For numerical simulation we discretize the continu ous formulation (6.1)–(6.2) in
space and time. We discretize in space by the finite element method (FEM) using a
regularsimplicialmeshwith44and88elementseachontheshortandlongboundary
edges, respectively. The mesh has 7744 elements and 4005 nodes. We use a linear
nodal basis to approximate the numerical solution. The numerical instability due
to the advection term is treated by a streamline upw ind Petrov–Galerkin (SUPG)
correction[6]. The semidiscrete equation is time-stepped by Crank–Nicolson,leading
to a system of the form (2.1) with uk =0∀k.
The integral computations for calculating the exp erimental outputs and the pre-
diction output are also approximated by the discrete solution. For the experimental
outputs, the integral is computed using a mass-matr ix-weighted inner product be-
tweenthe rapidlydecayingGaussiansensorin the integrandof(6.3)andthe solution
vector xk at time step k. The prediction output quan tity of interest is estimated by
using a midpoint rule in time, and the linear nodal ba sis leads to a midpoint integra-
tion rule in space as well. In both experiment and pre diction, the outputs are linear
functions of the initial condition. For example, define Ce such that the experimental
outputs (6.4) are given by
ye(kΔt)=Cexk , k =1,2, ...,30.
Letμ=x0;thenye =Oe μ,whereOe =
(cid:9)
(CeA)(cid:7) ( CeA2)(cid:7) ··· (CeA30)(cid:7)
(cid:10)
(cid:7) .
Similarly,defi
(cid:9)
neCp0 suchthatyp0 (kΔt)=Cp0 xk fork =60
(cid:10)
,...,70;thenyp0 =Op μ,
where Op = (Cp0 A60)(cid:7) (Cp0 A61)(cid:7) ··· (Cp0 A7 0)(cid:7) (cid:7) . For the other outputs
of interest, we need only redefine Op appropriately.
6.2. Results for numerical experiments. In this section we present results
forthe2-Dadvection-diffusionapplicationdescribedintheprecedingsection. Wewill
demonstrate the IFP methodology in each of the thre e inverse problem formulations
described above: TSVD, Tikhonov-regularized, and G aussian statistical. All of the
problems are implemented in MATLAB and utilize th e built-in LAPACK eigenvalue
solver.
6.2.1. TSVD approach. The IFP method was applied in the context of the
TSVD approach to the initial condition problem des cribed above. In this case, we
focus on the time-dependent output y p0 (t). Similar re sults are obtained for all of the
outputs.
Algorithm 2 is implemented to obtain the IFP ba sis W ∈ Rq×s whose first four
modes are plotted in Figure 6.4. The high frequenc y characteristics are inherited
fromtheeigenmodesVe. Forthisproblem,thereare2 40experimentaloutputs(eight
concentration sensors over 30 time steps) and there are 11 prediction outputs (right-
sideflux over11time steps). Although He mathemati callyhasrank240,thereduced
eigendecomposition reveals that it can be approximat ed almost exactly by a rank-54
matrix; this is due to the numerical implementation an d tolerance in the eigensolver.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINFEREN CE A1897
Fig.6.4. The first four modes (a)–(d) of the IFP basis W for the TSVD approach.
Fig. 6.5. The singular values on the diagonal of Σ reflecting the joint measure of experiment
and prediction observability for the TSVD approach.
ThesingularvaluesΣii indicatethatthereisasubspac eofdimensions=11forwhich
there will be no information loss in the inference-to-pr edictionprocess; therefore, the
IFP method yields a basis W ∈ Rq×s. Decay of the s ingular values (see Figure 6.5)
indicates thatfurther truncationtofewer than11modes is possible; the IFP solution
would then not result in exact predictions, but the error incurred by truncating the
last three or four modes would be very small.
Wenowturntotheresultsoftheinversion. InFigu re6.6weplot(a)therealinitial
condition,(b)theTSVDestimate,(c)theIFPestimate ,and(d)thedifferenceorerror
μ = μTSVD −μIFP. It is important to recall here t hat the IFP approach targets
e
prediction outputs and is not designed to accurately infer the unknown parameter.
Clearly the traditional inference method is more profi cient at that.
What is relevant, though, is the propagation of the error μ to the prediction
e
output y p0 (t). If the IFP estimate μIFP results in the same predictions as the TSVD
estimate μTSVD as the theory claims, then we expect that the error initial condition
μ e will lead to zero prediction. In Figure 6.7 we plot snapshots of the evolving error
field beginning with initial conditionμ atfour time s teps within the prediction time
e
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

A1898 CHADLIEBERMANANDKARENW ILLCOX
Fig. 6.6. The (a) real initial condition, (b) TSVD estima te, (c) IFP estimate, and (d) error
µ e=µTSVD−µIFP. In Figure 6.7we show the propagation of µ e to the output time steps.
Fig.6.7. Thepropagation ofµ e according totheadvection -diffusionequationtotheprediction
outputyp0 attimesteps (a)t=60Δt,(b)t=64Δt,(c)t=65Δ t,and (d)t=70Δt. Theintegrated
flux through the right boundary is negligible.
region t∈[60Δt,70Δt]. It can be seen that the error propagation leads to negligible
flux through the right boundary, as the theory predicts.
In Figure 6.8 we plot the prediction outputs for both the TSVD and IFP ap-
proaches, as well as the error in the outputs. The prediction output curves are di-
rectly on top of each other, and the error is seven orders of magnitude less than the
output predictions themselves. The error is not identi cally zero due to the numerical
approximations, e.g., in the eigenvector solver, where tolerances are used.
Although our results above do not involve further truncation from the original
IFP basisins=11dimensions, we showinFigure6.9 the errorinpredictionoutputs
as it varies with the number of basis vectors included in the IFP estimate. The error
is significant if one includes just a few basis vectors, but as soon as six vectors are
included the error drops to 10−6.
In the next section, we demonstrate the approa ch for a Tikhonov-regularized
inverse problem.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINFEREN CE A1899
Fig.6.8. The(leftordinateaxis)errorbetweenthepredictionoutputsfromtheTSVDandIFP
approaches (red, diamonds) and the (right ordinate axis) predictions themselves based on TSVD
(black, solid) and IFP (orange, dashed, squares) approaches.
dictio
F
n
i
s
g.
vs
6
.
.9 th
.
e
T
n
h
u
e
m
e
b
r
e
r
r
or
of
in
IF
p
P
red
ba
ic
s
t
i
i
s
on
vec
o
t
u
o
t
r
p
s
u
i
t
n
s
c
(cid:3)
lu
y
d
p T 0
e
S
d
VD
in
−
W
y
.
p IF 0 P (cid:3) 2 between the TSVD and IFP pre-
6.2.2. Tikhonov-regularized approach. In the Tikhonov-re(cid:11)gulariz(cid:12)ed
approach,we define the matrixR implicitly by setting the diagonalmatrix R(cid:7)R
jj
=0.1λ min(1+(99j/4004))whereλ min isthesmallestn onzeroeigenvalueoftheexper-
iment observability gramian. This spreads the eigenv alues of R(cid:7)R evenly between
approximately0.0660and6.6028. Wefocusinthissect ionontheoutputy p1 (t)defined
above. Results are similar for the other outputs of interest.
For this experiment, we find that s = 26 is the d imension of the IFP basis and
here r = q = 4005 since the regularization fills the null space of the experiment
observability gramian. The first four basis modes are plotted in Figure 6.10, and the
singular values are shown in Figure 6.11.
In Figure 6.12 we show the (a) real initial condi tion, (b) Tikhonov-regularized
(TR) estimate, (c) IFP estimate, and the (d) error μ =μTR−μIFP. The evolution
e
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
. 78.02.781.111
ot 62/21/11
dedaolnwoD

A1900 CHADLIEBERMANANDKARENW ILLCOX
Fig. 6.10. The first four modes (a)–(d) of the IFP bas is W for the Tikhonov-regularized
approach.
Fig.6.11. The singular valueson thediagonal of Σ reflectingthe joint measure of experiment
and prediction observability for the Tikhonov-regularized inverse problem approach.
Fig. 6.12. The (a) real initial condition, (b) Tikhonov- regularized (TR) estimate, (c) IFP
estimate, and (d) error µ e = µTR−µIFP. In Figure 6.13 we show the propagation of µ e to the
output time steps.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINFEREN CE A1901
Fig.6.13. Thepropagationofµ eaccordingtotheadvection -diffusionequationtotheprediction
output yp1 at time steps (a) t=25Δt, (b) t=35Δt, (c) t=45 Δt, and (d) t=50Δt. The average
concentration inside of Ω1 (box) isnegligible for all time steps t∈[25Δt,50Δt].
Fig. 6.14. The (left ordinate axis) error between the predi ction outputs from the TR and IFP
approaches(red,diamonds)andthe(rightordinateaxis)predict ionsthemselvesbasedonTR(black,
solid) and IFP (orange, dashed, squares) approaches.
of the error μ
e
through the advection-diffusion equat ion is shown in Figure 6.13 for
fourtimestepsinthetemporalrangeofthepredictions t∈[25Δt,50Δt]. Consistently
withtheequalpredictionsbasedonTRandIFPparam eterestimates,weseethatthe
error initial condition leads to negligible average contaminant concentration within
Ω1 over this time period.
We show the error in predictions and the predicti ons themselves in Figure 6.14.
The errorsare againmany ordersof magnitude smalle r than the predictions, and the
predictions themselves lie directly ontop of eachother. This resultis consistentwith
the theory presented in the preceding sections.
6.2.3. Gaussianstatisticalapproach. Forthestatisticalapproach,wespecify
apriordistributionontheparameterμ. Weuseamulti variatenormalpriorwithmean
zero and covariance matrix Γ0 with the (i,j)th elemen t given by
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

| A1902 |     |     | CHADLIEBERMANANDKARENW |     |     | ILLCOX |     |     |     |
| ----- | --- | --- | ---------------------- | --- | --- | ------ | --- | --- | --- |

ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD

Fig. 6.15. The only two modes (a) and (b) of the IFP b asis W for the Gaussian statistical
| approach. |     |     |     |     |     |     |     |     |     |
| --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     |     | Table | 6.2 |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |
ea ch
Means and covariances for the prediction outputs. In cell, we list the result from the
( IFP),
traditional approach (TA), the result from the IFP approach and the absolute value of the
probabilit y
error (E). Equiprobable contours for the associated density functions are pictured in

Figure 6.16.

Cova riance
|     |     |     |     | Mean | yp3 |     | yp4 |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |

|     |     |     | TA  | 5.1983E-1 | 1.9376E-8 | 2.0276E-9 |     |     |     |
| --- | --- | --- | --- | --------- | --------- | --------- | --- | --- | --- |
|     |     | yp3 |     |           |           |           |     |     |     |
|     |     |     | IFP | 5.1983E-1 | 1.9376E-8 | 2.0276E-9 |     |     |     |
1.3235E-23
|     |     |     | E   | 2.3309E-11 |     | 4.6736E-23 |     |     |     |
| --- | --- | --- | --- | ---------- | --- | ---------- | --- | --- | --- |

|     |     |     | TA  | 3.0017E-1  | 2.0276E-9   | 8.1433E-8   |     |     |     |
| --- | --- | --- | --- | ---------- | ----------- | ----------- | --- | --- | --- |
|     |     | yp4 | IFP | 3.0017E-1  | 2.0276E-9   |   8.1433E-8 |     |     |     |
|     |     |     | E   | 1.0047E-10 | 4.6736E-23  | 7.9409E-23  |     |     |     |

| Fig. | 6.16.   |     |          |                       |         |  function |                  | (yp3 | ,yp4 |
| ---- | ------- | --- | -------- | --------------------- | ------- | --------- | ---------------- | ---- | ---- |
|      | Contour |     | plots of | the joint probability | density |           | over the outputs |      | )    |
for the (a) traditional approach and the (b) IFP approach. T he means and covariance matrices
| corresponding | to both | approaches |     | are also givenin | Table | 6.2.   |     |     |     |
| ------------- | ------- | ---------- | --- | ---------------- | ----- | ------ | --- | --- | --- |

|     |     |      |       | (cid:7)      | (cid:8)  |           |     |     |     |
| --- | --- | ---- | ----- | ------------ | -------- | --------- | --- | --- | --- |
|     |     |      |       | −(cid:3)zi − | (cid:3)2 |           |     |     |     |
|     |     |      |       |              | zj 2     |           |     |     |     |
|     |     | Γ0ij | =aexp |              | +cI,     | 1≤i,j,≤n, |     |     |     |
|     |     |      |       | 2 b2         |          |           |     |     |     |

with constants a=0.001, b=0.5, and c=0.1. We ass ume the sensors are corrupted
id entically
by additive Gaussian noise that is independent and distributed each with
|     |     |     | σ2  |     | numeric al |     |     |     |     |
| --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- |
zero mean and variance = 0.01. For this experiment we focus on the

scalar outputs y and y . We present results here for the posterior predictive mean
|                                                                              |     | p3  | p4  |     |     |     |     |     |     |
| ---------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| andposteriorpredictivecovariance;however,moreattentionisgiventothecovariance |     |     |     |     |     |     |     |     |     |
since the meancomputation is analogousto the Tikho nov-regularizedproblem in the
| preceding | section. |     |     |     |     |     |     |     |     |
| --------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINFEREN CE A1903
In this case again the prior distribution affects every mode of the parameter so
that r =q =4005. On the other hand, there are only two scalar outputs of interest,
so we find that the IFP basis has dimension s =2. In Figure 6.15 we plot these two
basis vectors. The singular values are Σ11 =2.855×1 0−4 and Σ22 =1.390×10−4.
The results are presented in Table 6.2 and Figure 6.16. The estimated posterior
predictive means and covariances are nearly identical, having componentwise errors
many orders of magnitude smaller than the values th emselves. Once again, the nu-
merical results reflect the theory. Inverting for just t wo modes of the parameter is
sufficient to exactly obtain the posterior predictive d istribution. In Figure 6.16 we
plotequiprobabilitycontoursofthe posteriorpredictivedistributionfromthe(a)tra-
ditional and (b) IFP approaches.
7. Conclusion. Agoal-orientedinferenceapproachcanexploitlow-dimensional
prediction output quantities of interest by inferring many fewer parameter modes.
Errorsaretoleratedintheparameterestimatewithout sacrificinganyaccuracyinthe
predictions. Inthelinearsetting,thetheoreticalunder pinningsoftheIFPmethodare
established for its use in three traditional inverse pro blem formulations. Prediction
exactness holds for all cases, regardless of whether or not prediction modes are well
informed by experimental data. The approach has a compelling connection to the
balanced truncation model reduction. As a result the number of parameter modes
to be inferred in the method can be further trunca ted based on a joint measure
of experiment and prediction observability given by t he associated Hankel singular
values,whichranktheimportanceofparametermodes tothedata-to-predictionmap.
The new approach admits an offline/online decomposition that may make inference
feasible on lightweight, portable devices in the field.
Acknowledgment. The authors wish to express their gratitude to Tarek El
Moselhy for his insightful comments and careful review of the proofs.
REFERENCES
[1] O.Alifanov,Inverse Heat Transfer Problems, Springer-Verlag,Berlin,1994.
[2] H.Ammari,E.Bonnetier,Y.Capdeboscq,M.Tanter ,andM.Fink,Electricalimpedance
tomography by elastic deformation,SIAMJ.Appl.Math.,68(2008), pp.1557–1573.
[3] S. R. Arridge, Optical tomography in medical imag ing, Inverse Problems, 15 (1999),
pp.R41–R93.
[4] P. Benner, E. S. Quintana-Orti, and G. Quintana-O rti, Balanced truncation model re-
duction of large-scale dense systems on parallel comp uters, Math. Comput. Model. Dyn.
Syst.,6(2000), pp.383–405.
[5] L. T. Biegler, O. Ghattas, M. Heinkenschloss, D . Keyes, and B. van Bloemen
Waanders, eds.,Real-Time PDE- Constrained Optim ization,SIAM,Philadelphia,2007.
[6] A.BrooksandT.J.R.Hughes,Streamline upwind/Pet rov-Galerkin methods foradvection-
dominated flows, inProceedings oftheThirdInternat ional Conference onFiniteElement
Methods inFluidFlows,1980, pp.283–292.
[7] C.BursteddeandO.Ghattas,Algorithmicstrategiesfo rfullwaveforminversion: 1dexper-
iments,Geophysics, 74(2009), pp.WCC37–WCC46.
[8] J.K. Cullum and R. A. Willoughby,Lanczos Algorithms for Large Symmetric Eigenvalue
Computations: Vol. I: Theory,SIAM,Philadelphia,2002.
[9] H.Engl,M.Hanke,andA.Neubauer,RegularizationofInverseProblems,KluwerAcademic
Publishers,Dordrecht,TheNetherlands,2000.
[10] S. Gugercin and A. C. Antoulas, A survey of model reduction by balanced truncation and
some newresults,Internat. J.Control,77(2004), pp.748–766.
[11] T.HohageandS.Langer,Accelerationtechniquesforre gularizedNewtonmethodsappliedto
electromagneticinversemediumscatteringproblems,I nverseProblems,26(2010),074011.
[12] R. E. Kalman,On the general theory of control systems, inProceedings oftheFirstInterna-
tionalCongressonAutomaticControl,1960,pp.481– 491.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD

A1904 CHADLIEBERMANANDKARENW ILLCOX
[13] E.Kalnay,AtmosphericModeling, DataAssimilation, an dPredictability,CambridgeUniver-
sityPress,Cambridge,UK,2003.
[14] A.KnutsonandT.Tao,HoneycombsandsumsofHerm itianmatrices,NoticesAmer.Math.
Soc.,48(2001), pp.175–186.
[15] J.LiandJ.White,Reductionoflargecircuitmodelsvialowrankapproximategramians,Int.
J.Appl.Math.Comput.Sci.,11(2001), pp.101–121.
[16] B. C. Moore, Principal component analysis in linear systems: Controllability, observability,
and model reduction,IEEETrans.Automat. Control,26(1981), pp.17–31.
[17] A.Tarantola,InverseProblemTheoryandMethodsforM odelParameterEstimation,SIAM,
Philadelphia,2005.
[18] M.J.Zandvliet,J.F.M.vanDoren,O.H.Bosgra,J .D.Jansen,andP.M.J.vanden
Hof, Controllability, observability and identifiability in single-phase porous media flow,
Comput. Geosci.,12(2008), pp.605–622.
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
ycavirp-smret/gro.mais.sbupe//:sptth
ees
;thgirypoc
ro
esnecil
MAIS
ot
tcejbus
noitubirtsideR
.
78.02.781.111
ot
62/21/11
dedaolnwoD