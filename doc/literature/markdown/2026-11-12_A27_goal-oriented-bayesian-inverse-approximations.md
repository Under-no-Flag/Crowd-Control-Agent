SIAMJ.SCI.COMPUT. (cid:13)c 2017SocietyforIndustrialandAppliedMathematics
Vol.39,No.5,pp.S167–S196
GOAL-ORIENTED OPTIMAL APPROXIMA TIONS OF BAYESIAN
LINEAR INVERSE PROB LEMS∗
ALESSIO SPANTINI†, TIANGANG CUI‡, KAREN W ILLCOX†, LUIS TENORIO§,
AND YOUSSEF MARZOUK †
Abstract. We propose optimal dimensionality reduct ion techniques for the solution of
goal-oriented linear-Gaussian inverse problems, where the qua ntity of interest (QoI) is a function
oftheinversionparameters. Theseapproximationsaresuitable forlarge-scaleapplications. Inpar-
ticular, we study the approximation of the posterior covarianc e of the QoI as a low-rank negative
updateofitspriorcovarianceandproveoptimalityofthisupdate withrespecttothenaturalgeodesic
distanceonthemanifoldofsymmetricpositivedefinitematrice s. Assumingexactknowledgeofthe
posterior mean of the QoI, the optimality results extend to op timality in distribution with respect
totheKullback–LeiblerdivergenceandtheHellingerdistanceb etweentheassociateddistributions.
We also propose the approximation of the posterior mean of th e QoI as a low-rank linear function
ofthedataandproveoptimalityofthisapproximationwithres pecttoaweightedBayesrisk. Both
of these optimal approximations avoid the explicit computation of the full posterior distribution of
the parameters and instead focus on directions that are well informed by the data and relevant to
theQoI.Thesedirectionsstemfromabalanceamongallthecomponentsofthegoal-orientedinverse
problem: prior information, forward model, measurement noise, and ultimate goals. We illustrate
thetheoryusingahigh-dimensionalinverseprobleminheattransfer.
Key words. inverse problems, goal-oriented, Bayesian inference, low-rank approximation,
covariance approximation, Riemannian metric, geodesic distance, posterior mean approximation,
Bayesrisk,optimality
AMS subject classifications. 15A29,62F15,68W25
DOI. 10.1137/16M1082123
1. Introduction. The Bayesian approach to in verse problems treats the un-
known parameters as random variables, endowed w ith a prior distribution that
encodesone’sknowledgebeforedataarecollected. The distributionofthedatacondi-
tionedonanyvalueoftheparametersisspecifiedthroughthelikelihoodmodel. Bayes’
rule then combines prior and likelihood information to yield the posterior distribu-
tion, i.e., the distribution of the parameters condition ed on the data. The posterior
distribution defines the Bayesian solution to the invers e problem. Characterizing this
posterior distribution is of primary interest in many e ngineering and science applica-
tions, ranging from computerized tomography and optical imaging to geostatistical
modeling. For instance, we might be interested in the posterior marginals, the poste-
riorprobabilityofsomefunctionalsoftheparameters,o rtheprobabilityofrareevents
under the posterior measure. In all these cases we m ay need to draw samples from
the posterior distribution. This sampling task tends to be extremely challenging in
large-scaleapplications,especiallywhentheparametersrepresentafinite-dimensional
∗ReceivedbytheeditorsJune30,2016;acceptedforpublica tion(inrevisedform)December28,
2016;publishedelectronicallyOctober26,2017.
http://www.siam.org/journals/sisc/39-5/M108212.html
Funding: This work was supported by the U.S. Department of Energy, Office of Advanced
ScientificComputing,undergrantDE-SC0009297.
†DepartmentofAeronauticsandAstronautics,MassachusettsInstituteofTechnology,Cambridge,
MA02139(spantini@mit.edu,kwillcox@mit.edu,ymarz@mit.edu).
‡School of Mathematical Sciences, Monash University, Victoria 3800, Australia (tiangang.cui@
monash.edu).
§Applied Mathematics and Statistics, Colorado School of M ines, Golden, CO 80401 (ltenorio@
mines.edu).
S167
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

S168 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
approximationtoadistributedstochasticprocesslikeapermeabilityoratemperature
field. In many applications, however, we are only inte rested in a particular function
of the parameters (e.g., the temperature field over a s ubregion of the entire domain
or the probability that the temperature exceeds a cr itical value). In this paper we
exploit such ultimate goals to reduce the cost of inversion.
We begin by considering a finite-dimensional linear-Gaussian inverse problem of
the form
(1.1) Y =GX+E,
where X ∈Rn represents the unknown parameters, Y ∈Rd denotes the noisy obser-
vations, G ∈ Rd×n is a deterministic linear forward o perator, and E ∼ N(0,Γ ) is
obs
a zero-mean additive Gaussian noise, statistically independent of X and with covari-
ance matrix Γ (cid:31) 0. (We use boldface capital letters to denote random vectors.)
obs
We prescribe a Gaussian prior distribution, N(0,Γ
pr
), on X and assume, without
loss of generality, zero prior mean and Γ (cid:31) 0. One is usually concerned with the
pr
posterior distribution of the parameters, X|Y ∼N(µ (Y),Γ ),1 which has mean
pos pos
and covariance given by
(1.2) µ (Y)=Γ G>Γ−1 Y, Γ = (H +Γ−1)−1,
pos pos obs pos pr
where H := G>Γ−1 G is the Hessian of the negative log-likelihood. In this paper,
obs
however, we are not interested in the parameters X p er se but rather in a quantity
of interest (QoI) Z that is a function of the paramete rs,
(1.3) Z =OX,
for some linear and, without loss of generality, full row -rank operator O ∈Rp×n with
p < n. Our interests are thus goal-oriented, as we wish to characterize only Z and
not the parameters X. Including such ultimate goals in the inference formulation is
an important modeling step in many applications of B ayesian inverse problems. This
additional step should reduce the computational com plexity of inference by making
the ultimate goals explicit. Nevertheless, it is still not clear how to leverage ultimate
goals to yield more efficient Bayesian inference algorithms. The present paper will
address this issue.
The full Bayesian solution to the goal-oriented in verse problem is the posterior
distribution of the QoI, i.e., Z|Y. It is easy to see tha t Z|Y is once again Gaussian
with mean and covariance matrix given by
(1.4) µ (Y)=Oµ (Y), Γ = OΓ O>.
Z|Y pos Z|Y pos
The goal of this paper is to characterize statistically optimal, computationally effi-
cient, and structure-exploiting approximations of the statistics of Z|Y whenever the
use of direct formulas such as (1.4) is challenging or impractical (perhaps due to high
computational complexity or excessive storage requir ements). We will approximate
Γ asalow-ranknegativeupdateofthepriorcovaria nceoftheQoI.Optimalitywill
Z|Y
be defined with respect to the natural geodesic distan ce on the manifold of symmet-
ric and positive definite (SPD) matrices [42]. The posterior mean µ (Y) will be
Z|Y
approximated as a low-rank function of the data, where optimality is defined by the
minimization of the Bayes risk for squared-error loss w eighted by Γ−1 . The essence
Z|Y
1X|Y referstoarandomvariabledistributedaccordingtot hemeasureofX conditionedonY.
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

GOAL-ORIENTEDINVERSEPRO BLEMS S169
of these approximations is the restriction of the inference process to directions in the
parameter space that are informed by the data relat ive to the prior and that are
relevanttotheQoI.Thesedirectionscorrespondtothe leadinggeneralizedeigenpairs
of a suitable matrix pencil.
This paper extends, in several different ways, the work on goal-oriented inference
originally presented in [63]. First of all, we introduce the notion of optimal approx-
imation, rather than exact computation, for both th e posterior covariance matrix
and the posterior mean of the QoI. We propose comp utationally efficient algorithms
to determine these optimal approximations. The comp lexity of our algorithms scales
withtheintrinsicdimensionalityofthegoal-orientedproblem—whichherereflectsthe
dimension of the parameter subspace that is simultaneously relevant to the QoI and
informed by the data, as noted above. In particular, t he full posterior distribution of
the parameters need not be computed at any stage of the algorithms. This is a key
contrast with [63]. Moreover, we make it possible to handle high-dimensional QoIs
such as those arising from the discretization of a distributed stochastic process. This
class of problems is frequently encountered in applications (see, e.g., section 4).
The ideas and algorithms of this paper are prim arily developed in the linear-
Gaussiancase. Ononehand,theirapplicationtogoal-o rientedlinearinverseproblems
is of standalone interest [63]. On the other hand, in t he context of high-dimensional
nonlinear Bayesian inverse problems, the Gaussian approximation is often the only
tractable approximation of the posterior distribution [19, 54]. For example, in [54], a
linearizationoftheparameter-to-observablemapanda linearizationoftheparameter-
to-prediction map are performed for a high-dimensio nal ice sheet model, reducing
the nonlinear inverse problem to a goal-oriented lin ear-Gaussian inverse problem.
Moreover, the rigorous analysis of dimensionality reduction ideas in linear inverse
problems often leads to computationally efficient dimensionality reduction strategies
for nonlinear inverse problems2 (see, e.g., [97, 31] or [6 3, 64]).
The remainder of the paper is organized as follo ws. In section 2 we introduce
statistically optimal approximations of the posterior statistics of the QoI. Section
3 contains a simple proof-of-concept example, while in section 4 we illustrate the
theory using a more realistic inverse problem in heat transfer. Section 5 offers some
concluding remarks. Appendix A reviews an impor tant class of metrics between
distributions (Rao’s distance), while Appendix B co ntains the proofs of the main
results of this paper.
2. Theory. Inthissectionweintroduceoptimala pproximationsoftheposterior
meanµ (Y)andposteriorcovarianceΓ oftheQ oI.Section2.1reviewsaclassof
Z|Y Z|Y
metricsbetweenprobabilitydistributionsandintroducesnaturallossfunctionsforthe
approximation of µ (Y) and Γ . Section 2.2 then focuses on the approximation
Z|Y Z|Y
of Γ
Z|Y
, while the posterior mean approximation is addressed in section 2.3. The
main results of this section are Theorems 2.3 and 2.9.
2.1. Optimality criteria: Metrics between d istributions. To measure the
qualityoftheapproximationofaposteriordistribution weemployametricfirstintro-
duced by Rao in [84] based on the Fisher information. Rao’s approach to comparing
distributions is rooted in differential geometry. The idea is to turn a parametric fam-
ily of distributions into a Riemannian manifold endowed with a metric based on the
geodesic distance [85]. The Riemannian structure is induced by a quadratic form
2Ofcourse,acomprehensivetheoryfornonlinearinversepro blemswilllikelyrequiretoolsbeyond
thoseexploredinthispaper.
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

S170 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
defined by the Fisher information matrix. (See Appendix A for the explicit construc-
tion of Rao’s distance.) For a Gaussian family of di stributions this metric can be
written explicitly at least in two particular cases [6, 93]. If the family consists of
Gaussian distributions with the same covariance matr ix, Γ, then the metric reduces
to the Mahalanobis distance between the means [67, 85]:
(2.1) d (ν ,ν )=kµ −µ k , ν =N(µ ,Γ), ν =N(µ ,Γ),
R 1 2 1 2 Γ−1 1 1 2 2
where kzk2 := z>Γ−1z. We will use this metric to define optimal approximations
Γ−1
oftheposteriormeaninsection2.3. Noticethatthism etricemphasizesdifferencesin
the mean along eigendirections of Γ corresponding to low variance.
If, ontheotherhand, thefamilyconsistsofGaussiandistributionswiththesame
mean, µ, then the metric reduces to
s
1X
(2.2) d (ν ,ν )= ln2(σ ), ν =N(µ,Γ ), ν =N(µ,Γ ),
R 1 2 2 i 1 1 2 2
i
where (σ
i
) are the generalized eigenvalues of the pen cil (Γ
1
,Γ
2
) [55]. That is, (σ
i
)
are the roots of the characteristic polynomial det(Γ − σΓ ) and satisfy the equation
1 2
Γ v =Γ v σ for a collection of generalized eigenvec tors (v ) [45]. Since this family
1 i 2 i i i
of distributions can be identified with the cone of SP D matrices, Sym+, (2.2) can
also be used as a Riemannian metric on Sym+ [42, 14 ]. We will use this Riemannian
metric to define optimal approximations of the posterior covariance matrix in section
2.2. This metric on Sym+ is also the unique geode sic distance that satisfies two
important invariance properties,
(2.3) d (A,B)=d (A−1,B−1) and d (A,B) =d (MAM>,MBM>),
R R R R
for any nonsingular matrix M and matrices A,B ∈ S ym+ (e.g., [16]), making it an
ideal candidate to compare covariance matrices. Moreover, it has been used success-
fully in a variety of applications (e.g., [94, 81, 72, 12 , 52, 40]). Notice that the flat
distance induced by the Frobenius norm does not sa tisfy the invariance properties
(2.3) and has often been shown to be inadequate for comparing covariance matrices
[40, 5, 96].
InthemostgeneralcaseofmanifoldsofGaussianfamiliesparameterizedbyboth
themeanandcovariance,thereseemstobenoexplicit formforthegeodesicdistance.
2.2. ApproximationoftheposteriorcovarianceoftheQoI. Wefirstfocus
onapproximatingΓ
Z|Y
. ThecostofcomputingΓ
Z|Y
accordingto(1.4)isdominated
by the solution of p linear systems with coefficient ma trix Γ−1 in order to determine
pos
Γ O>. Inlarge-scaleinverseproblemsonlytheaction oftheprecisionmatrixΓ−1 on pos pos
avectorisusuallyavailable;itisnotreasonabletoexpecttohavedirectfactorizations
of Γ−1, such as Cholesky decomposition. Thus, the solution of linear systems with
pos
coefficientmatrixΓ−1 isoftennecessarilyiterative(e.g .,viaKrylovsubspacemethods
pos
for SPD matrices [50, 45]). Moreover, the storage r equirements for Γ scale as
Z|Y
O(p2). If the dimension of the QoI is inherently low , e.g., p = O(1), then the use
of direct formulas like (1.4) can be remarkably efficient. For instance, if we are
only interested in the average of X, i.e., Z := 1 P X , then the QoI is only one-
n i i
dimensional and computing the posterior covariance of the QoI amounts to solving
essentially a single linear system. As the dimension of the QoI increases, however,
direct formulas like (1.4) become increasingly impract ical due to high computational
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

GOAL-ORIENTEDINVERSEPRO BLEMS S171
complexity and storage requirements. In many cases of interest, the dimension of the
QoIcanbearbitrarilylarge. Considerthefollowingsim pleexample. IfX representsa
finite-dimensionalapproximationofaspatiallydistribu tedstochasticprocess(e.g.,an
unknowntemperaturefield),thentheQoIcouldbethe restrictionofthisprocesstoa
domain of interest. In this case, the QoI is also a finite-dimensional approximation of
a spatially distributed process, and its dimension can be arbitrarily high depending
onthechosenlevelofdiscretization. (Wewillrevisitth isexampleinsection4.) There
is a clear need for new inference algorithms to efficien tly tackle such problems.
2.2.1. Background on optimal low-rank ap proximations. Even though
directformulaslike(1.4)canbeintractablewhentheQo Iishigh-dimensional,essential
features of large-scale Bayesian inverse problems bri ng additional structure to the
Bayesian update: The prior distribution might encode some kind of smoothness or
correlation among the inversion parameters. Observations are typically limited in
number, indirect, corrupted by noise, and related to the inversion parameters by
the action of a forward operator that filters out som e information [97, 31]. As a
result,dataareusuallyinformative,relativetotheprio r,onlyaboutalow-dimensional
subspace of the parameter space. That is, the important differences between the
prior and posterior distributions are confined to a low-dimensional subspace. This
source of low-dimensional structure is key to the development of efficient Bayesian
inversion algorithms [39, 31] and also plays a crucia l role when dealing with goal-
oriented problems.
In [97] we studied the optimal approximation of the posterior covariance of the
parameters as a negative definite low-rank update of the prior covariance matrix.
OptimalitywasdefinedwithrespecttotheRiemannianmetricgiveninsection2.1,i.e.,
thegeodesicdistanceonthemanifoldofSPDmatrices[ 42]. Notethatoptimalityofthe
covarianceapproximationinthismetricalsoleadstoo ptimalityoftheapproximation
withrespecttofamiliarmeasuresofsimilaritybetween probabilitydistributions,such
as the Kullback–Leibler divergence and the Hellinger distance [97, 79]. In particular,
we focused on the approximation class
(2.4) M ={Γ −KK> (cid:31)0:rank(K)≤r}
r pr
of positive definite matrices that can be written as a low-rank update of the prior
covariance. This class takes advantage of the low-dim ensional structure of the prior-
to-posterior update.3 The following theorem from [97 ] characterizes the optimal ap-
proximation of Γ and is the launching point for this section. Henceforth whenever
pos
we write that (α,v) are eigenpairs of (A,B) we mean that (α,v) are the generalized
eigenvalue-eigenvector pairs of the matrix pencil (A,B).
Theorem 2.1 (optimal posterior covariance approximation). Let (δ2,w ) be the
i i
eigenpairs of (H,Γ−1) with the ordering δ2 ≥δ2 , wh ere H :=G>Γ−1 G as in (1.2).
pr i i+1 obs
Then a minimizer Γbpos of the Riemannian metric d
R
b etween Γ
pos
and an element of
M is given by
r
X r δ2
(2.5) Γbpos =Γ
pr
−KK>, KK> =
1+
i
δ2
w
i
w
i
>,
i=1 i
3Many approximate inference algorithms, especially in the context of Kalman filtering, exploit
theclass(2.4)todeliveranapproximationofΓpos (e.g.,[7,8,9 5]). Thesealgorithms,however,are
suboptimal in the sense defined by the forthcoming Theorem 2.1. See [97] for further details and
numericalexamples.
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

S172 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
where the distance between Γ and the optimal approximation is
pos
(2.6) d2
R
(Γ
pos
,Γbpos )=
1
2
X
ln2(1 +δ
i
2).
i>r
Theorem 2.1 shows that the optimal way to update the prior covariance matrix
to obtain an approximation of Γ
pos
is along the eige nvectors of (H,Γ−
pr
1).4 These
eigenvectors are the directions most informed by the data and are obtained from a
balance between the forward model, the measuremen t noise, and prior information.
This update is typically low-rank for precisely the reasons discussed above: the data
are informative relative to the prior only about a low-dimensional subspace of the
parameter space [20, 91]. Notice that (2.5) is not o nly an optimal and structure-
exploitingapproximationofΓ
pos
,butitisalsocomput ationallyefficient,asthedomi-
nanteigenpairsof(H,Γ−1)caneasilybecomputedusin gmatrix-freealgorithmslikea
pr
Lanczositeration(includingitsblockversion)[60,76,3 2,19,57]orarandomizedSVD
[48, 62]. This approximation of Γ , originally introduced in [39] for computational
pos
convenience and justified by intuitive arguments, has been employed successfully in
many large-scale applications of Bayesian inversion [1 9, 69, 21, 31, 30, 82]. It is the
starting point for our analysis of goal-oriented inverse problems.
2.2.2. A naïve approximation. In this section we introduce an intuitive but
suboptimal approximation of Γ , which will provide insight and motivation for the Z|Y
structureoftheforthcomingoptimalapproximation. T hereaderinterestedexclusively
in the optimal approximation may jump directly to section 2.2.3.
The combination of Theorem 2.1 with the direct formulas (1.4) suggests a first
approximation strategy for the posterior covariance o f the QoI: just replace Γ
pos
in
(1.4) with the optimal approximation described by Th eorem 2.1,
(2.7) Γ
Z|Y
≈ΓbZ|Y :=OΓbpos O> =OΓ
pr
O> −OKK>O>,
where the low-rank update KK> is given by (2.5). Ap proximation (2.7) is already a
major computational improvement over the direct for mulas (1.4). There is no need
to solve p linear systems; rather, we only need to c ompute the leading eigenpairs
of (H,Γ−1) with a matrix-free algorithm. The rank of the update depends on the
pr
dimension of the parameter subspace that is most informed by the data.
Despite these favorable computational properties, the approximation (2.7) is still
not satisfactory as it does not explicitly account for t he goal-oriented feature of the
problem: Γbpos in (2.7) is the optimal approximation of the posterior covariance of
the parameters but is by no means tailored to the Q oI. The pencil (H,Γ−1) used
pr
to compute the approximation Γbpos does not include the goal-oriented operator O.
In other words, the directions (w ) defining the optim al prior-to-posterior update in
i
(2.5), though strongly data-informed, need not be rele vant to the QoI. For instance,
some of the (w ) could lie in the nullspace of the goal-oriented operator. Comput-
i
ing these eigenvectors would be an unnecessary waste of computational resources. Of
course,astherankoftheoptimalprior-to-posteriorup dateincreases,thecorrespond-
ing approximation ΓbZ|Y will continue to improve unt il eventually Γ
Z|Y
= ΓbZ|Y . In
4The properties of the pencil (H,Γ−1) have been studied extensively in the literature on clas-
pr
sical regularization techniques for linear inverse problems (e.g., [49, 37, 22, 99, 77]). These papers,
however,donotadoptastatisticalapproachtoinversionandthushavenotconsideredtheoptimal
approximationoftheposteriorcovariancematrix.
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

GOAL-ORIENTEDINVERSEPRO BLEMS S173
the worst-case scenario, however, ΓbZ|Y will be a goo d approximation of Γ
Z|Y
only
as we start computing eigenpairs of (H,Γ−1) associa ted with the smallest nonzero
pr
generalized eigenvalues. This is clearly unacceptable a s the overall complexity of the
approximation algorithm would not depend on the n ature of the goal-oriented op-
erator. Therefore, the approximation (2.7) cannot satisfy any reasonable optimality
statement in the spirit of Theorem 2.1 and calls for a proper modification.
2.2.3. An optimal approximation. Theform ofΓbZ|Y in (2.7)showsthatthe
posteriorcovarianceoftheQoIcanbewrittenasalow-rankupdateofthepriorcovari-
ance. (Recall that the prior distribution of the QoI is Gaussian, Z ∼ N(0,Γ
Z
) with
Γ =OΓ O>.) This is once again consistent with ou r intuition about the Bayesian
Z pr
update: the data will only inform certain aspects o f the QoI. Thus a structure-
exploitingapproximationclassforΓ isgivenbythesetofpositivedefinitematrices
Z|Y
that can be written as rank-r negative-definite updates of Γ :
Z
(2.8) MZ ={Γ −KK> (cid:31)0:rank(K)≤r}.
r Z
Before introducing one of the main results of this paper, we observe that Y and
Z are related by a linear model similar to (1.4). The following lemma clarifies this
relationship. (See Appendix B for a proof.)
Lemma 2.2. A linear-Gaussian model consistent w ith (1.4) is given by
(2.9) Y =GO Z+∆,
†
where O := Γ O>Γ−1, Z ∼ N(0,Γ ), and ∆ ∼ N (0,Γ ) are independent, and † pr Z Z ∆
Γ :=Γ +G(Γ −Γ O>Γ−1OΓ )G>.
∆ obs pr pr Z pr
The results of [97, Theorem 2.3] can be extende d to the goal-oriented case by
applying them to the reduced linear model in (2.9). The following theorem defines
the optimal approximation of Γ and is one of the main results of this paper. See
Z|Y
Appendix B for a proof.
Theorem 2.3 (optimal approximation of the pos terior covariance of the QoI).
Let (λ ,q ) be the eigenpairs of
i i
(2.10) (GΓ O>Γ−1OΓ G>, Γ )
pr Z pr Y
with the ordering λ ≥λ >0 and normalization q>GΓ O>Γ−1OΓ G>q =1,
i i+1 i pr Z pr i
where Γ
Y
:= Γ
obs
+GΓ
pr
G> is the covariance matr ix of the marginal distribution
of Y. Then, a minimizer ΓeZ|Y of the Riemannian m etric d
R
between Γ
Z|Y
and an
element of MZ is given by
r
r
X
(2.11) ΓeZ|Y =Γ
Z
−KK>, KK> = λ
i
q
bi
q
bi
>, q
bi
:=OΓ
pr
G>q
i
,
i=1
where the corresponding minimum distance is
1X
(2.12) d2
R
(Γ
Z|Y
,ΓeZ|Y )=
2
ln2(1 −λ
i
).
i>r
TheoptimalapproximationinTheorem2.3yields thebestapproximationforany
given rank of the prior-to-posterior update and, most importantly, never requires the
full posterior covariance of the parameters. (This sh ould be contrasted with [63].)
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

S174 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
The directions (q ) that define the optimal update are the leading eigenvectors of
i
(GΓ
pr
O>Γ−
Z
1OΓ
pr
G>,Γ
Y
) and stem from a carefu l balance of all the ingredients
of the goal-oriented inverse problem: the forward mo del, measurement noise, prior
information, and ultimate goals. Incorporating ultim ate goals reduces the intrinsic
dimensionality of the inverse problem: for any fixed approximation error, the rank of
the optimal update (2.11) can only be less than or equal to that of the suboptimal
approximation introduced in (2.7).
2.2.4. Computational remarks. If square roots of Γ and Γ are available,
pr obs
such that Γ
pr
=S
pr
S
p
>
r
and Γ
obs
=S
obs
S
o
>
bs
, then we can rewrite the pencil (2.10) in
a more concise form as follows.
Corollary 2.4. Let Gb := S
o
−
b
1
s
GS
pr
, and let Π b e an orthogonal projector onto
the range of S>O>. Then the eigenvalues of
pr
(2.13) (GbΠGb >, I+GbGb >)
are the same as those of (2.10), and the eigenvectors of (2.13) can be mapped to the
eigenvectors of (2.10) with the transformation w 7→S −>w.
obs
TheproofofthecorollaryisstraightforwardoncewenotethatΠcanbewrittenas
Π = S
p
>
r
O>(OS
pr
S
p
>
r
O>)−1OS
pr
= S
p
>
r
O>Γ−
Z
1OS
p r
. Moreover, the action of the
projector Π on a vector v can be computed efficiently since Π(v):=S>O>x , where pr ls
x is the least squares solution of the overdetermined linear system S>O>x = v.
ls pr ls
Thereisavarietyoftechniquesforthesolutionoflarge-scalematrix-freeleastsquares
problems (e.g., [78, 41, 23, 50, 71]).
We now focus our computational remarks on the analysis of the pencil in (2.13),
which is well suited for practical implementations of t he approximation. To simplify
notation, let us rewrite (2.13) as (A,B), where A:=Gb ΠGb> and B :=I+GbGb>.
Finding the leading generalized eigenpairs of (2.13) requires the solution of a
Hermitian generalized eigenvalue problem [10]. Unfo rtunately, it is not easy to re-
duce (2.13) to a standard eigenvalue problem,5 as doi ng so would require the action
of a square root of B or of B−1. Nevertheless, ther e is a plethora of matrix-free
algorithms for large-scale generalized eigenvalue problems: generalized Lanczos iter-
ation [10, section 5.5], randomized SVD-type methods [88], manifold optimization
algorithms [1, 2, 11], the trace minimization algorithm [89, 58], and the inverse-free
preconditioned Krylov subspace method [46], to nam e a few. These algorithms re-
quire the iterative solution of linear systems associate d with B, in some cases to low
accuracy [89, 46]. Applying B to a vector requires the evaluation of the forward
model, which may or may not be expensive (e.g., consider PDE based models [39]
versus image deblurring problems [56]). In practice, for a fixed dimension of the de-
sired eigenspace, algorithms for characterizing the eig enpairs of (A,B) lead to more
expensive computations than those for the pencil (H, Γ−1) used in the naïve approx-
pr
imation of section 2.2.2. However, the key point is th at the optimal approximation
of Theorem 2.3 requires the characterization of lower-dimensional eigenspaces for a
given accuracy.
Moreover, if we solve the generalized eigenvalue p roblem using a block Lanczos
iteration or a randomized method, then we can also ex ploit block Krylov methods to
5In contrast, this is often possible in the non-goal-oriented case when dealing with the pencil
(H,Γ−1),astheactionofasquarerootofΓ−1,orofitsinverse, isavailableinmanycasesofinterest
pr pr
(e.g.,[66]).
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

GOAL-ORIENTEDINVERSEPRO BLEMS S175
solve the associated linear systems—comprising of B and multiple right-hand sides—
simultaneously [75, 87]. In particular, the convergence of Krylov methods for solving
linearsystemsoftheformBx=b, suchastheconjuga tegradientalgorithm, depends
not only on the spectrum of B but also on the right-h and side b [65, 9]. This depen-
dence is especially important when the right-hand side has some structure and is not
entirely random: in our case, b lies in the range of the possibly low-rank operator A.
For instance, if b is mostly contained in a low-dimen sional invariant subspace of B
(whetherassociatedwithsmallorlargeeigenvalues),th entheKrylovsolverwilllikely
converge to an accurate solution in few steps. Conver sely, it should be noted that if
therangeoftheoperatorΠin(2.13)—essentiallythesubspaceoftheparameterspace
thatisrelevanttotheQoI—hasnonnegligiblecomponentsalongevery data-informed
parameter direction (corresponding to the leading ei genspace of (H,Γ−1)), then it
pr
wouldbedifficulttoobtainanaccurateapproximation ofΓ withoutexploringthe
Z|Y
full data-informed subspace.
Even though the naïve approximation is suboptimal, it may be interesting from
a practical standpoint to assess its performance, since it is cheaper to compute for
a given approximation rank. The following lemma pr ovides useful guidelines in this
direction. See Appendix B for a proof of this result.
Lemma 2.5 (relationship between approximations ). Let ΓeZ|Y , ΓbZ|Y ∈MZ
r
be,
respectively, the optimal and suboptimal approximation s of Γ introduced in (2.11)
Z|Y
and (2.7). Moreover, let Γbpos ∈ M
r
be the optimal ap proximation of Γ
pos
defined in
(2.5). Then
(2.14) d
R
(Γ
Z|Y
, ΓeZ|Y )≤d
R
(Γ
Z|Y
, ΓbZ|Y )≤ d
R
(Γ
pos
, Γbpos ).
Lemma 2.5 has several interesting consequences. First of all, notice that it is
possible to bound the accuracy of the naïve approxim ation, ΓbZ|Y = OΓbpos O>, us-
ing d
R
(Γ
pos
, Γbpos ). The latter distance can easily be bounded as a function of the
generalized eigenvalues of (H,Γ−1), as shown in (2.6). These are precisely the eigen-
pr
values computed by the naïve approximation. Thus, if the eigenvalues of (H,Γ−1)
pr
decay sharply or, equivalently, if the distance d
R
(Γ
pos
, Γbpos ) can be made small
withonlyalow-dimensional(smallr)prior-to-posterio rupdate,thenLemma2.5says
that the naïve approximation, albeit suboptimal, can y ield a remarkably efficient ap-
proximation of Γ
Z|Y
—with strong accuracy guarante es in terms of d
R
(Γ
pos
, Γbpos ).
Intuitively, if ΓbZ|Y already accounts for most of the d ata-informed directions in the
parameter space, then there is no major loss of accura cy in neglecting further direc-
tionsoftheprior-to-posteriorupdate, evenifthesedir ectionsarerelevanttotheQoI.
In this situation, these additional directions would pr ovide very limited information
relative to the prior and can be safely neglected.
On the other hand, if the eigenvalues of (H,Γ−1) do not decay as quickly, then
pr
the bound provided in (2.14) becomes useless. This is not to say that the naïve ap-
proximationwillnecessarilyperformpoorly. (Itisposs iblethattheQoIdependsonly
on a few of the leading data-informed directions, such that the naïve approximation
performs well even for a low-rank prior-to-posterior up date.) But we cannot quantify
theaccuracyofthenaïveapproximationunlesswedire ctlycomputed
R
(Γ
Z|Y
,ΓbZ|Y ),
which in turn requires the solution of an expensive g eneralized eigenvalue problem
for each rank of the update. This is not feasible in p ractice. In such situations, we
shouldresorttotheoptimalapproximationintroduced inTheorem2.3,whichoffersa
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

S176 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
usefulerrorboundaswellasaconcretepossibilityforbothcomputationalandstorage
savings.
2.2.5. Properties of the optimal covariance approximation. An impor-
tant consequence of the optimal approximation of Γ
Z |Y
with respect to the metric
d is optimality in distribution whenever the posteri or mean of the QoI is known.
R
It follows from [97, Lemma 2.2] that the minimizer of the Hellinger distance (or the
Kullback–Leibler divergence) between the Gaussian posterior measure of the QoI,
ν := N(µ (Y),Γ ), and the approximation N(µ (Y),Γ) for a matrix
Z|Y Z|Y Z|Y Z|Y
Γ ∈ MZ
r
, is given by the optimal approximation (2.1 1) defined in Theorem 2.3. In
particular, let ν˜
Z|Y
:= N(µ
Z|Y
(Y),ΓeZ|Y ) be the me asure that optimally approxi-
matesν
Z|Y
,whereΓeZ|Y isdefinedin(2.11). Thenitis easytoshowthattheHellinger
distance between ν and the optimal approximation ν˜ is given by
Z|Y Z|Y
v
(2.15) d
Hell
(ν
Z|Y
,ν˜
Z|Y
)= u u t1− Y 21/2 (
(
1
2
−
−
λ
λ
i )
)
1
1
/
/
4
2
,
i
i>r
where(λ )arethegeneralizedeigenvaluesdefinedinT heorem2.3(e.g.,[97,Appendix
i
A] or [79]).
TheHellingerdistancecanbeusedtoboundtheerrorofexpectationsoffunctions
of interest with respect to approximate measures [33]. That is, suppose that we
are interested in the posterior expectation E
νZ|Y
[g] of some measurable function g :
Rp → R, with certain bounded moments with respec t to the prior measure ν :=
Z
N(0,Γ ),andsupposefurtherthatwecanonlyevalua teintegralswithrespecttothe
Z
approximate measure ν˜ . Then the error resulting from computing E [g], as
Z|Y ν˜Z|Y
opposedtoE
νZ|Y
[g],forafixedrealizationofthedata Y,canbeboundedintermsof
theHellingerdistancebetweenthetwoGaussianmeasu resusingthefollowinglemma,
which follows easily from [33, Lemma 7.14]. (See App endix B for a proof.)
Lemma 2.6 (convergence in expectation). Let g :Rp →R be a measurable func-
tion with β >2 bounded moments with respect to the p rior measure, i.e., E
νZ
[|g|β]<
∞. Then
(2.16) (cid:12) (cid:12) E νZ|Y [g]−E ν˜Z|Y [g] (cid:12) (cid:12)≤C(Y,g)d Hell (ν Z|Y ,ν˜ Z|Y ),
√
where C(Y,g) := 2 2 |ΓZ|1/4 exp( 1 kµ (Y )k2 )E [|g|β]1/β and where |ΓZ|Y|1/4 2(β−2) Z|Y Γ−
Z
1 νZ
|A| denotes the determinant of the matrix A.
Notice that the constant C(Y,g) in (2.16) is independent of the approximating
measure ν˜
Z|Y
. Convergence of the approximation in Hellinger distance thus implies
convergence of the expectation E [g] to E [g].
ν˜Z|Y νZ|Y
It is interesting to note that the optimal approxi mation of the posterior covari-
ance matrix of the QoI in Theorem 2.3 is always associated with a corresponding
approximation of the posterior covariance of the parameters, Γ . The following
pos
result clarifies the nature of this approximation. It is proved in Appendix B.
Lemma 2.7 (goal-oriented approximation of Γ
pos
). Let ΓeZ|Y be the minimizer
ofthe metric d
R
between Γ
Z|Y
andan elementof MZ
r
asgiven by (2.11). Then ΓeZ|Y
can be written as
r
(2.17) ΓeZ|Y =OΓb ∗
pos
O>, Γb ∗
pos
=Γ
pr
−
X
λ
i
q
ei
q
ei
>, q
ei
:=S
pr
ΠS
p
>
r
G>q
i
,
i=1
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
ot
62/21/11
dedaolnwoD

|     |     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     |     | BLEMS |     |     | S177 |
| --- | --- | --- | --- | ----------------------- | --- | --- | --- | ----- | --- | --- | ---- |

where the vectors (q i ) are defined in Theorem 2.3, S p r is a square root of the prior
covariance matrix such that Γ = S S > , Π is the orthogonal projector onto the
|     |     |     |     |     | pr  | pr p | r   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |

| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD | range | of S>O>, | while | Γb∗ | satisfies |     |     |     |     |     |     |
| ------------------------------------------------------------------------------------------------------------------------------------ | ----- | -------- | ----- | --- | --------- | --- | --- | --- | --- | --- | --- |
|                                                                                                                                      |       | pr       |       | pos |           |     |     |     |     |     |     |

|     | (2.18) |     | Γb ∗ | ∈ argmind | (Γ     | , OΓO>) |      |                         |     |     |     |
| --- | ------ | --- | ---- | --------- | ------ | ------- | ---- | ----------------------- | --- | --- | --- |
|     |        |     | pos  |           | R      | Z|Y     |      |                         |     |     |     |
|     |        |     |      |           | Γ      |         |      |                         |     |     |     |
|     |        |     | s.t. | Γ∈M       | :={Γ=Γ |         | −KK> | (cid:31) 0, rank(K)≤r}. |     |     |     |
|     |        |     |      |           | r      | pr      |      |                         |     |     |     |

The matrix Γb∗ is an optimal goal-oriented appro ximation of Γ . This notion
|     |     |     | pos |     |     |     |     |     |     | pos |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of optimality is quite different from that in Theorem  2.1. The prior-to-posterior
update directions, (q ) in (2.17), have the intuitive inte rpretation of directions, in the
ei
data, relative
parameter space, that are most informed by the to the prior, and that
see that
are relevant to the QoI. In particular, it is easy to the (q ) are orthogonal to
|     |     |     |     |     |     |     |     |     |     | ei  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the nullspace of the goal-oriented operator with respect to the inner product induced

|     | by the | prior | precision, | i.e., |     |     |     |     |     |     |     |
| --- | ------ | ----- | ---------- | ----- | --- | --- | --- | --- | --- | --- | --- |

|     | (2.19) |     | h>Γ−1q | =(Oh)>Γ−1OΓ |     |      | G>q =0 |   ∀h∈Null(O). |     |     |     |
| --- | ------ | --- | ------ | ----------- | --- | ---- | ------ | ------------- | --- | --- | --- |
|     |        |     |        | pr ei       |     | Z pr | i      |               |     |     |     |

|     |     |     |     | =OΓb∗ | O>  |     |     |     |     | Γb∗ |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
Note that even if ΓeZ|Y is a good approxi   mation of Γ , need not
|     |           |               |     |     | pos |     |     |     |     | Z|Y pos |     |
| --- | --------- | ------------- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
|     | be a good | approximation |     | of  | Γ . |     |     |     |     |         |     |
pos
Nowweintroduceaparticularlysimplefactorizatio noftheoptimalapproximation
som
ΓeZ|Y from Theorem 2.3, as ΓeZ|Y =SeZ|Y Se > for e matrix SeZ|Y . We can think
|     |     |     |     |     |     |     | Z |Y |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
of SeZ|Y as a square root of ΓeZ|Y , even though SeZ|Y need not be a square matrix.
a
Obtaining the action of a square root of ΓeZ|Y on vector is an essential task if

our goal is to sample the distribution N(µ (Y),ΓeZ |Y ) in truly high-dimensional
Z|Y
easy to
problems. The key requirement is that SeZ|Y be compute once we have the

optimal approximation ΓeZ|Y . We have deferred the di scussion of this topic until now

in order to exploit the results of Lemma 2.7 to obtain an explicit characterization of
|     | SeZ|Y . | The proof | of  | the following |     | lemma can | be found in | Appendix |     | B.  |     |
| --- | ------- | --------- | --- | ------------- | --- | --------- | ----------- | -------- | --- | --- | --- |

Lemma
|     |     |     | 2.8. Let | (λ i ,q | i ), S pr , | and Π be | defined | as   in | Lemma | 2.7. Then, | a non- |
| --- | --- | --- | -------- | ------- | ----------- | -------- | ------- | ------- | ----- | ---------- | ------ |
symmetric square root, SeZ|Y , of ΓeZ|Y , such that ΓeZ|Y   =SeZ|Y Se > , is given by
Z |Y

 !
|     |        |       |     |     | r   |           |     |       |     |        |       |
| --- | ------ | ----- | --- | --- | --- | --------- | --- | ----- | --- | ------ | ----- |
|     |        |       |     |     | X p |           |     |       |     |        |       |
|     | (2.20) | SeZ|Y | =OS |     | (   | 1−λ −1)q¯ | q¯  | >+I , | q¯  | :=ΠS > | G>q , |
|     |        |       |     | pr  |     | i         | i   | i     | i   | p r    | i     |
|     |        |       |     |     | i=1 |           |     |       |     |        |       |

|     | where | I is the | identity | matrix. |     |     |     |     |     |     |     |
| --- | ----- | -------- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- |

The virtue of this result is that it does not require an invertible square root of

O>
Γ Z = OΓ pr as one would expect from [97, Remark   2]. Note that it is easy to
apply SeZ|Y to a vector, which allows efficient sampling  from N(µ (Y),ΓeZ|Y ). An
Z|Y

interesting feature of SeZ|Y ∈ Rp×n is that it is a n onsquare matrix with p < n.

This is certainly not an issue as long as SeZ|Y Se > = ΓeZ|Y . Notice also that (2.20)
Z |Y
contains a square root of the prior covariance matrix . The action of this matrix is
[10 0,
usually available in large-scale applications (e.g., 35, 66, 98, 101]). However,

if the action of a square root of Γ is truly unavailable, then one can still sample
|     |     |     |     |     |     | pr  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
from N(µ (Y),ΓeZ|Y ) by resorting to the action o f the matrix ΓeZ|Y alone (e.g.,
Z|Y
t o
|     | [24, 43, | 80, 92]). | It  | is straightforward |     | to apply | ΓeZ|Y | a vector |     | (see (2.11)). |     |
| --- | -------- | --------- | --- | ------------------ | --- | -------- | ----- | -------- | --- | ------------- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

S178 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
2.3. Approximation of the posterior mean of the QoI. We conclude this
theory section by introducing an optimal approximatio n of the posterior mean of the
QoI. The cost of computing
(2.21) µ (Y):=Oµ (Y)=OΓ G>Γ−1 Y
Z|Y pos pos obs
for a single realization of the data is usually dominated by the cost of solving a single
linear system associated with Γ−1 to determine µ (Y ). This task can be efficiently
pos pos
tackledwithstate-of-the-artmatrix-freeiterativesolversforsymmetriclinearsystems
(e.g., [10, 50, 3]) even for million-dimensional parameter spaces [19]. If, however,
one is interested in the fast computation of µ
Z|Y
(Y) for multiple realizations of the
data (e.g., in the context of online inference), then the situation is quite different
[26, 44, 68, 53, 29, 25]. Solving a linear system to c ompute µ (Y) each time a
Z|Y
new measurement is available might be infeasible in practical applications. If the
dimension of the QoI is small, say, p = O(1), then there is an easy solution to this
problem. OnecanjustprecomputethematrixM :=O Γ
pos
G>Γ−
ob
1
s
inanofflinestage
and then compute the posterior mean of the QoI as µ (Y) = MY each time a
Z|Y
new realization of the data becomes available. Yet t he computational efficiency of
this procedure breaks down as the dimension of the QoI increases—for instance, if
the QoI is a finite-dimensional approximation of some underlying function. In this
case,thematrixM wouldbelargeanddense,andstor ingitcouldbequiteinefficient.
Moreover, performing a dense matrix-vector product to compute µ (Y) = MY Z|Y
mightbecomemoreexpensivethansolving,asingleline arsystemassociatedwithΓ−1.
pos
Ourgoalisthustocharacterizecomputationallyefficientandstatisticallyoptimal
approximations of µ (Y). In particular, we seek an approximation of µ (Y) as
Z|Y Z|Y
alow-ranklinearfunctionofthedata,i.e.,µ
Z|Y
(Y)≈ µ
eZ|Y
(Y):=AY forsomelow-
rank matrix A. With such an A, computing µ (Y) for each new realization of the
eZ|Y
data would be computationally efficient. We define op timality of the approximation
withrespecttotheBayesriskforsquared-errorlossweightedbytheposteriorprecision
matrix of the QoI, i.e.,
(cid:20) (cid:21)
(2.22) B(A):=E kAY −Zk2 ,
Γ−
Z
1
|Y
where B(A) denotes the Bayes risk associated with the matrix A and where the
expectation is taken over the joint distribution of Z a nd Y. (The minimizer of the
Bayes risk for squared error loss over all linear func tions of the data is precisely
the posterior mean of the QoI.) Minimizing the Bay es risk (2.22) is equivalent to
minimizing
(cid:20) (cid:21)
(2.23) E kµ (Y)−µ (Y)k2
Z|Y eZ|Y Γ−1
Z|Y
over all approximations of the posterior mean of the f orm µ
eZ|Y
(Y) = AY for some
low-rank matrix A. The Mahalanobis distance in (2 .23) is precisely a Riemannian
metric of the form described in section 2.1 and thus it is a natural way to assess the
qualityofaposteriormeanapproximation. Inparticul ar,theweightednormin(2.23)
penalizeserrorsintheapproximationofµ (Y)morestronglyindirectionsoflower
Z|Y
posterior variance. As a result, the approximation of µ (Y) is more likely to fall
Z|Y
withinthebulkoftheposteriordensityoftheQoI.No ticethat(2.23)isanaverageof
the squared Riemannian distance between µ (Y) a nd its approximation µ (Y)
Z|Y eZ|Y
over the distribution of the data Y.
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

|     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     |     | BLEMS |     | S179 |
| --- | --- | --- | ----------------------- | --- | --- | --- | ----- | --- | ---- |

The following theorem characterizes the optimal a   pproximation of µ (Y). See
Z|Y
| Appendix | B for | a proof. |     |     |     |     |     |     |     |
| -------- | ----- | -------- | --- | --- | --- | --- | --- | --- | --- |

ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD Theorem 2.9 (optimal approximation of µ (Y)). Let (λ ,q ,q ) be defined
|     |     |     |     |     |     | Z|Y |     | i i bi |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- |
as in Theorem 2.3 and consider the minimization of th e following Bayes risk over the
| set of low-rank |     | matrices: |     |     |     |     |     |     |     |
| --------------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |

|        |     |      | (cid:20) |      | (cid:21) |      |              |     |     |
| ------ | --- | ---- | -------- | ---- | -------- | ---- | ------------ | --- | --- |
|        |     |      | E        | −Zk2 |          |      |              |     |     |
| (2.24) |     | m in | kAY      |      |          | s.t. |   rank(A)≤r. |     |     |
|        |     | A    |          |      | Γ− 1     |      |              |     |     |
|        |     |      |          |      | Z |Y     |      |              |     |     |

| Then a minimizer |     | of  | (2.24) | is given | by  |     |     |     |     |
| ---------------- | --- | --- | ------ | -------- | --- | --- | --- | --- | --- |

r
|        |     |     |     |     | X   |       |     |     |     |
| ------ | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
| (2.25) |     |     |     | A∗  | = λ | q q>  |     |     |     |
|        |     |     |     |     |     | ibi i |     |     |     |
|        |     |     |     |     | i=1 |       |     |     |     |

| with minimum |     | Bayes | risk: |     |     |     |     |     |     |
| ------------ | --- | ----- | ----- | --- | --- | --- | --- | --- | --- |

|        |     |         |     | (cid:20) |      | (cid:21) |       |       |     |
| ------ | --- | ------- | --- | -------- | ---- | -------- | ----- | ----- | --- |
|        |     |         |     |          |      |          | X  λ  |       |     |
| (2.26) |     | B(A∗)=E |     | kA∗Y     | −Zk2 | =        |       | i +n, |     |
|        |     |         |     |          | Γ−1  |          |   1−λ |       |     |
|        |     |         |     |          |      | Z|Y      |       | i     |     |
i> r

| where n | is the | dimension | of  | the parameter | space. |     |     |     |     |
| ------- | ------ | --------- | --- | ------------- | ------ | --- | --- | --- | --- |

from the
Note that (2.25) can be computed “for free” optimal approximation of

Γ introduced in Theorem 2.3. Also, the optimal approximations of both the pos-
| Z|Y |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
teriormean andthe posterior covariance ofthe QoIbecomequite accurateas soon as

westartincludinggeneralizedeigenvaluesλ(cid:28)1inthe correspondingapproximations
| (see minimum |     | loss (2.12) | and | Bayes risk | (2.26)). |     |     |     |     |
| ------------ | --- | ----------- | --- | ---------- | -------- | --- | --- | --- | --- |

3. Proof-of-conceptexample. Beforeinvestiga tingthenumericalperformance
of our goal-oriented approximations, we illustrate the theory with a simple proof-of-
 model
concept example. We consider an identity forward G = I, a diagonal ob-

servational noise precision Γ−1 = diag(h ,...,h ), a nd a diagonal prior covariance
|     |     |     |     | obs | 1   | n   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Γ =diag(µ ,...,µ ), with h =n−i and µ =i for i=1,...,n. We may think of
| pr  | 1   | n   |     | i   |     | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
this problem as denoising a signal X [97]. Figure 1 sh ows the normalized eigenvalues
of Γ− 1 and Γ in blue and red, respectively, for the ca se n=30. The eigenvectors of
| ob s | pr  |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
bothmatricescorrespondtothecanonicalvectorsinR n,
|     |     |     |     |     |     |     | i.e., | e 1 ,...,e n . Inthiscase, |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | -------------------------- | --- |
terms—a long
the data are most informative—in absolute directions e with i (cid:28) n,
|     |     |     |     |     |     |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
since the observational noise precision h is a decreasing function of i. On the other
|     |     |     |     |     | i   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
hand, the prior variance is large along e when i(cid:29)1,   since µ is an increasing func-
|     |     |     |     |     | i   |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
tion of i. Thus the prior is more constraining where t he data are more informative.
|     |     | (δ2,w |     |     | (H,Γ−1), | defined  |     |     |     |
| --- | --- | ----- | --- | --- | -------- | -------- | --- | --- | --- |
The eigenpairs i ) of the pencil pr in Theorem 2.1, are given by
|     |     | i   |     |     |     | 1,...,n . |     |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- |
δ2 = h ·µ = (n−i)·i and w ∝ e for i = (These δ2 are not sorted in
| i i | i   |     |     | i   | i   |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
decreasing order; for simplicity, we retain the same index i as in the problem defi-

(δ2)—illustrated
nition.) From the relative magnitudes of   by the green parabola in
i
Figure 1—we can identify the parameter directions t hat are most informed by the
data relative tothe prior: theycorrespondtoe with i around n/2 (themiddleof the
i
prior-t o-posterior
spectrum). These directions define the optimal update of Theorem

2.1. Modes e with i (cid:28) n/2 are strongly informed by the data in an absolute sense,
|     | i   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
butnotrelativetotheprior;thustheiroverallimportanceislimited.   Inthesameway,
modes e with i (cid:29) n/2 are unimportant to the upda te since the posterior variance
i
along these directions is roughly equal to the prior va riance (δ2 (cid:28) 1), even though
i

| both variances |     | are relatively |     | large [97]. |     |     |     |     |     |
| -------------- | --- | -------------- | --- | ----------- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

| S180 |     | SPANTINI,CUI,WILLCOX,TENORIO,A |     |     |     |     | NDMARZOUK |     |
| ---- | --- | ------------------------------ | --- | --- | --- | --- | --------- | --- |

|     |     |     | 1   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     | seulavnegiedezilamron 0.8 |     |     |     |     |     |
| --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- |
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD

|     |     |     | 0.6 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

0.4

0.2

0
|     |     |     |     | 0 5 | 10 15 20        | 25   | 30  |     |
| --- | --- | --- | --- | --- | --------------- | ---- | --- | --- |
|     |     |     |     |     | indexeigenvalue |      |     |     |

Fig.1.
|     | Normalizedeigenvaluesdefinedintheproof-of-conceptexampleofsection3: |     |     |     |       |     |          | inbluewe |
| --- | ------------------------------------------------------------------- | --- | --- | --- | ----- | --- | -------- | -------- |
|     |                                                                     |     |     |     | 2/δ 2 |     | (λˆ i/λˆ |          |
show (hi/hmax), in red (µi/µmax), in green (δ i m ax ), and in   magenta max), for i=1,...,n
and n=30. For any finite collection of eigenvalues (σi), we define σmax to be the maximum value

λˆ 2
over that collection. Since for i ≤ p and p = 15, we have i =   δ i in this example, we shifted the
| magenta | curve slightly | upward | to  | distinguish | it from the | green one. |     |     |
| ------- | -------------- | ------ | --- | ----------- | ----------- | ---------- | --- | --- |

Now let the goal-oriented operator O : Rn → Rp be defined as follows: Ox =

(x ,...,x ) for x = (x ,...,x ) and p = n/2. Simple algebra shows that the goal-
| 1   | p   |     | 1   | n   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
oriented eigenpairs (λ i ,q i ) of Theorem 2.3 are given by   q i ∝ e i for i = 1,...,n, and
λ =1/(1+1/(h µ ))fori≤pandλ =0fori>p. Sothattheeigenvaluesδ2   andλ
| i                                                                           |     | i i |     |     | i   |     |     | i i |
| --------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| arecomparableintermsoftheirassociatedcovarianceapproximationerrors—see(2.6) |     |     |     |     |     |     |     |     |

and(2.12)—weplotanonlinearfunctionofeachλ inFigure1,namely,λˆ =f(λ )for
|     |     |     |     |     |     | i   |     | i i |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
f(x) = 1/(1−x). (Since f is strictly increasing on [0,1), the relative importance of

the (λˆ ) is the same as that of the original (λ ).) The   introduction of a goal-oriented
|     | i   |     |     |     | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
operator reveals directions that can be strongly informed   by the data, relative to the

prior, but that are irrelevant to the QoI. These modes correspond to (e ) for i > p
|     |     |     |     |     |     |     |     | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
andcanbesafelyneglectedwhencomputingtheBayesianupdaterelevanttotheQoI.

Of course, in the general case of nondiagonal operators   (G,Γ obs ,Γ pr ), the direc-
tions (w ) and (q ) need not coincide. The following numerical   example will illustrate
|              | i          | i   |     |     |     |     |     |     |
| ------------ | ---------- | --- | --- | --- | --- | --- | --- | --- |
| this general | situation. |     |     |     |     |     |     |     |

| 4.  | Numericalexamples. |     |     | Nowwenumericallyillustratetheperformanceofour |     |     |     |     |
| --- | ------------------ | --- | --- | --------------------------------------------- | --- | --- | --- | --- |
approximations using a goal-oriented inverse problem   in heat transfer. In particular,

we study the cooling of a CPU by means of a heat sink. Our goal is to infer the

(spatiallyinhomogeneous)temperatureoftheCPUfromnoisypointwiseobservations

oftemperatureontheheatsink. Figure2showstheproblemsetup: thethreedifferent

layersofmaterialcorrespond,respectively,totheCPU(D   ),athinsiliconelayerthat
1
connects the CPU to the heat sink (D ), and an aluminum   fin (D ). We denote by
|     |     |     |     |     | 2   |     | 3   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

D the union of these domains. Each D i represents a two-dimensional cross section

of material of constant width W along the horizontal direction and a height L . We
|     |     |     |     |     |     |     |     | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
assume that no heat transfer happens along the third dimension; this is a common

engineering approximation [13]. Each material has a constant   density ρ i , a constant
specific heat c , and a constant thermal conductivity   k . The corresponding thermal
|     | i   |     |     |     |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
diffusivities α = k /ρ c are shown in the table at the   right of Figure 2. The time-
|     | i   | i   | i i |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
  →R,whereT
| dependenttemperaturefieldineachdomainisΘ(i) |          |     |       |             |        | :D         | ×T        | =(0,t ], |
| ------------------------------------------- | -------- | --- | ----- | ----------- | ------ | ---------- | --------- | -------- |
|                                             |          |     |       |             |        |            | i         | end      |
| for i=1,2,3.                                | Jointly, |     | these | temperature | fields | are simply | Θ:D×T →R. |          |

4.1. Forward, observational, and prior models. Thetimeevolutionofeach

temperature field Θ(i) is described by a linear time-dependent PDE of the form

|       |     |     | Θ(i) |       | ∇Θ(i)), |            |     |     |
| ----- | --- | --- | ---- | ----- | ------- | ---------- | --- | --- |
| (4.1) |     | ρ   | c ∂  | =∇·(k |         | i=1,...,3, |     |     |
|       |     | i   | i t  |       | i       |            |     |     |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

|     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     | BLEMS |     |     | S181 |
| --- | --- | --- | ----------------------- | --- | --- | ----- | --- | --- | ---- |

|     |     | Θ   |     |     |     | Materia l | α at | 20◦C | Domain |
| --- | --- | --- | --- | --- | --- | --------- | ---- | ---- | ------ |
|     |     | ∞   |     |     |     |           | i    |      |        |

|     |     |     |     |     |     | —   | m/s2 |     | —   |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
|     | D3  |     |     |     |     |     |      |     |     |
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD
|     | Sensors |     |     |     |     | Coppe r |           |       |     |
| --- | ------- | --- | --- | --- | --- | ------- | --------- | ----- | --- |
|     |         |     |     |     |     |         | 1.11×10−4 |       | D   |
|     |         |     |     |     |     |         |           |       | 1   |
|     |         |     |     |     |     | Silicon | 8.8       | ×10−5 | D   |
|     |         |     |     |     |     |         |           |       | 2   |
8.42×10−5
|     |     |     |     |     |     | Aluminum   |     |     | D 3 |
| --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- |

D2

q~=0
|     | D1  |     |     | q~=0 |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |

q~(t)

Fig. 2. (left) CPU cooling problem. Inversion for the in itial temperature field on D1 given
noisy temperature measurements on an aluminum heat sink ( D3). The figure shows the problem
configuration, the locations of the sensors (black dots), and th e boundary conditions for the heat
equation describing time evolution of the temperature field on   the domain D := D1 ∪D2 ∪D3.
| (right) Material | properties | of  | the different | layers. |     |     |     |     |     |
| ---------------- | ---------- | --- | ------------- | ------- | --- | --- | --- | --- | --- |

where∂ denotespartialdifferentiationwithrespectto time. Weassumenovolumetric
t
heatproductionanduseFourier’slawfortheheatflux [47].
Equations(4.1)shouldbe

complementedwithappropriateboundaryandinitialconditionstodefineawell-posed

forwardproblem. Weusetheindependentvariabless 1  ands 2 todenote, respectively,
the horizontal and vertical directions and let s = ( s ,s ). The point s = (0,0)
1 2
corresponds to the lower left corner of D. At the lowe r boundary of D we impose a
1
|     |     |     |     |     | Θ(1) | q(s ,t) |     |     |     |
| --- | --- | --- | --- | --- | ---- | ------- | --- | --- | --- |
space- and time-dependent heat flux: k ∂ = for s ∈ D , where ~n
|     |     |     |     |     | 1 ~n |     |     | 1,bottom |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | -------- | --- |
referstotheoutwardpointingnormalandqisagivennonconstantscalarfunctionins.

| AttheinterfacebetweendomainsD |     |     |     | i andD | i+1 | weassumeheattransferbyconduction   |     |     |     |
| ----------------------------- | --- | --- | --- | ------ | --- | ---------------------------------- | --- | --- | --- |
with no thermal contact resistance: k ∂ Θ(i) = k i+ 1 ∂ Θ(i+1) and Θ(i) = Θ(i+1)
|     |     |     |     |     | i ~n |     | ~n  |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
for s ∈ interface(D ,D ) and i = 1,2. At the top , left, and right boundaries of
|     |     | i i+1 |     |     |     |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
fluid
D 3 , we assume heat transfer by convection with a at constant temperature Θ ∞ :

| −k ∂ Θ(3) | =h  | (Θ(3)−Θ | )fors∈D |     | ∪D    | ∪D              | ,whereh | isaconvective |     |
| --------- | --- | ------- | ------- | --- | ----- | --------------- | ------- | ------------- | --- |
| 3 ~n      |     | c       | ∞       |     | 3,top | 3,left  3,right |         | c             |     |
heat transfer coefficient. Finally, we impose adiabatic conditions (no heat exchange)

on the left and right boundaries of D and D : ∂ Θ  (i) = 0 for s ∈ D ∪D
|     |     |     |     | 1   |     | 2 ~n |     | i,left | i,right |
| --- | --- | --- | --- | --- | --- | ---- | --- | ------ | ------- |
and i=1,2. The initial conditions are not specified h ere as they are the objective of

| the forthcoming |     | inverse | problem. |     |     |     |     |     |     |
| --------------- | --- | ------- | -------- | --- | --- | --- | --- | --- | --- |

We consider a finite element spatial approximation of the weak form of (4.1) by

means of linear elements on simplices [83]. We denote by Θ (t) ∈ Rn the collection
|     |     |     |     |     |     |     | h   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of temperature values at the finite element nodes on D  at time t ∈ T. The function
Θ satisfies a system of ODEs of the form M∂ Θ (t) +AΘ (t)=f(t), with t∈T,
| h   |     |     |     |     |     | t h | h   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
forasuitablemassmatrixM,stiffnessmatrixA,know ntime-dependentforcingterm

| f, and initial | conditions |     | Θ :=Θ | (t=0). |     |     |     |     |     |
| -------------- | ---------- | --- | ----- | ------ | --- | --- | --- | --- | --- |
|                |            |     | 0h    | h      |     |     |     |     |     |
The initial conditions Θ are unknown and must be estimated from local mea-
|     |     |     | 0h  |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
surements of the temperature field Θ at different locations   in space and time. The
locations of the sensors s1,...,sN are shown as black dots in Figure 2. Observations
firs t
are collected every ∆t time units for t ∈ T. The observation happens at time
t imes
t=∆t and we assume that there are M observation in total. We denote mea-

surements at time t = i∆t as Ybi = (cid:2) Θ(s1,i∆t),..., Θ(sN,i∆t) (cid:3) . We concatenate
|     |     | i   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the observations into a vector Yb = (Yb1 ,...,YbM ) ∈ R  d. The actual observations are
w here
corrupted with additive Gaussian noise: Y =Yb +E, E ∼N(0,σ2 I) and I is
|     |     |     |     |     |     |     |     | obs |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

| S182 | SPANTINI,CUI,WILLCOX,TENORIO,A |     |     |     |     |     | NDMARZOUK |     |     |
| ---- | ------------------------------ | --- | --- | --- | --- | --- | --------- | --- | --- |

theidentitymatrix. NoticethatYb isanaffinefunction   ofΘ 0h . Thisrelationshipcan
be made linear by a suitable redefinition of the data  vector. Thus, we are lead to a
linear-Gaussian inverse problem in standard form,  = GΘ +E, where G defines
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD Y 0h
evaluat ed
the forward operator, Θ 7→ Yb, that can be implicitly by solving a heat
|     |     | 0h  |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
equationwithnoforcingtermandinitialconditionsΘ foratimeintervalnecessary
 0h
| to collect | the corresponding |     | observations |     | Yb. |     |     |     |     |
| ---------- | ----------------- | --- | ------------ | --- | --- | --- | --- | --- | --- |
We define a zero-mean Gaussian prior distribution 6 on Θ by modeling Θ as
|               |          |      |            |     |     |           | 0h  |     | 0h  |
| ------------- | -------- | ---- | ---------- | --- | --- | --------- | --- | --- | --- |
| a discretized | solution | of a | stochastic | PDE | of  | the form  |     |     |     |

|       |     | (cid:0) |       | (cid:1)    |     |     |      |     |     |
| ----- | --- | ------- | ----- | ---------- | --- | --- | ---- | --- | --- |
| (4.2) |     | γ       | κ2I−4 | Θ(s)=W(s), |     |     | s∈D, |     |     |

whereW isawhitenoiseprocess, κisapositivescalarparameter,4istheLaplacian

operator, and I is the identity operator. In particula r, we exploit the explicit link
between Gaussian Markov random fields with the M atérn covariance function and
th is
solutions to stochastic PDEs as outlined in [66]. In case, the action of a square

root of the prior covariance matrix on a vector is readily available as the solution of

an elliptic PDE on D, and thus it is scalable to very large inverse problems [66].

In this example we use h = 23.8W/m2K for th e convective heat transfer co-
c
efficient between the aluminum fin and the external  fluid (air), which has constant
|              |          |     | ThewidthofthedomainD inFigure2isH |     |     |     |     | =2×10−2m. |     |
| ------------ | -------- | --- | --------------------------------- | --- | --- | --- | --- | --------- | --- |
| temperatureΘ | ∞ =283K. |     |                                   |     |     |     |     |           |     |
nonnega tive
The heat flux q(s,t) is time-independent and and can be written as the

superposition of two square impulse functions with zero background: one centered at

| 6×10−3m |            | 8×10−3m |     |     |           | 0.6W/m2, |       |                    |     |
| ------- | ---------- | ------- | --- | --- | --------- | -------- | ----- | ------------------ | --- |
|         | with width |         |     | and | intensity |          |   and | the other centered | at  |
15×10−3mwithwidth4×10−3mandintensity0.3W/ m2. Observationsarecollected
every∆t=5×10−4sforatotalofM =100measurem ents. Weuseσ =1/2asthe
obs
Theprio rparametersin(4.2)aregiven
standarddeviationoftheobservationalnoise.
|     |     |     | √   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
by γ = 1×104 and κ = 8/ρ with ρ = H/10. This choice of κ defines a prior
|     |     |     | pr  |     | pr  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
with correlation values near 1/10 at distance ρ pr [66].   The original prior mean is set
toµ =318K. However,weequivalentlyinferthezero -prior-meanprocessΘ −µ
| pr           |        |          |           |     |     |     |     | 0h  | pr  |
| ------------ | ------ | -------- | --------- | --- | --- | --- | --- | --- | --- |
| as explained | in the | previous | footnote. |     |     |     |     |     |     |

4.2. Goal-oriented linear inverse problem.  We now introduce the goal-
oriented feature of the problem. As stated earlier, we are only interested in the
in D
initial temperature distribution over the CPU (i.e., ). Let Z be the restriction
  1
of Θ to the domain of interest D . Clearly, there is a linear map between Z and
| 0h  |     |     |     | 1   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Rp×n
Θ 0h , i.e., Z = OΘ 0h with O ∈ and p (cid:28) n. Thus,   we have a linear-Gaussian
| goal-oriented | inverse | problem | as  | introduced |     | in section 2: |     |     |     |
| ------------- | ------- | ------- | --- | ---------- | --- | ------------- | --- | --- | --- |

|       |     |     |     | (     |     |     |     |     |     |
| ----- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |
|       |     |     |     | Y =GΘ |     | +E, |     |     |     |
| (4.3) |     |     |     |       | 0h  |     |     |     |     |
|       |     |     |     | Z =OΘ |     | ,   |     |     |     |
0h

 likelihood
where both the marginal distribution of Θ 0h and the Y|Θ 0h are specified.
rath erthanX.)
| (InthisexamplewedenotetheparametersbyΘ |     |     |     |     |     |     |     | Wechooseafinite |     |
| -------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |
|                                        |     |     |     |     |     | 0h  |     |                 |     |
element discretization of the temperature field such th at Θ ∈R2400 and Z ∈R370.
|     |     |     |     |     |     |     |   0h |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
Our goal is to characterize optimal approximations of   the posterior statistics of the
QoI,Z|Y,foragivensetofobservations(seeFigure3 (left)). Inthiscase,computing

6Thereisnolossofgeneralityinassumingzeropriormean. Ifwearegivenastatisticalmodelof
∼N(µpr,Γpr)hasanonz eropriormean,thenwecantrivially
| theformY | =GΘ +E,whereΘ |     |     |     |     |     |     |     |     |
| -------- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
|          | 0h            |     | 0h  |     |     |     |     |     |     |
rewritethismodelasYb :=Y −Gµpr=G(Θ −µpr)+E for amodifieddatavectorYb andinfer,
|                                       |     |     |     |     | 0h             |     |     |     |     |
| ------------------------------------- | --- | --- | --- | --- | -------------- | --- | --- | --- | --- |
| equivalently,azero-prior-meanprocessΘ |     |     |     |     | −µpr∼N(0,Γpr). |     |     |     |     |
|                                       |     |     |     | 0h  |                |     |     |     |     |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

GOAL-ORIENTEDINVERSEPRO BLEMS S183
330
0.8
0.7
320
0.6
310 0.5
0.4
300 0.3
0.2
290
0.1
Fig.3. (left) Initial temperature field used to generate syn thetic data according to the problem
configuration described in section 4. This temperature field was not drawn from the prior distri-
bution of Θ ; instead, it corresponds to a finer discretization of the continuous stochastic process
0h
Θ evaluated at the initial time. (right) Normalized difference between the prior and posterior vari-
ance of the parameters, i.e., (Var(Θ )−Var(Θ |Y))/Var(Θ ). The regions of greatest relative
0h 0h 0h
decrease of the variance are localized around the sensor locations (black dots).
the posterior distribution of the QoI using direct form ulas like (1.4) is infeasible as
the QoI is a finite-dimensional approximation to a distributed stochastic process,
Θ(0)| , and can be arbitrarily high-dimensional depending on the chosen level of
D1
discretization.
The configuration of this problem highlights a cr ucial aspect of dimensionality
reduction of goal-oriented inverse problems. Ideally we would place the sensors on
D since we are interested in inferring the temperature field on the CPU. However,
1
due to geometrical constraints, we are forced to place our sensors on the heat sink
(D
3
). As a result, observations are much more info rmative about the parameters
in D than in D . We see a hint of this in Figur e 3 (right), which shows the
3 1
normalized difference between the prior and posterio r variance of the parameters,
(Var(Θ )−Var(Θ |Y))/Var(Θ ). Thepriorvarian ceisreducedthemostaround
0h 0h 0h
the sensor locations in D , which makes intuitive sense as the data are increasingly
3
less informative as we move away from the sensors.
We first focus on the approximation of the post erior covariance of the QoI. If
we use the suboptimal approximation introduced in (2.7), then we have to pay a
considerable computational price as a result of the data being informative about
directions in the parameter space that are not relevant to the QoI. This issue is
illustrated later by the numerical results in Figure 6 . To set the stage, we begin
with the posterior covariance Γ of the parameters Θ and construct the optimal
pos 0h
approximation Γbpos =Γ
pr
−KK> from Theorem 2.1. Though this approximation is
optimal for any given rank of the update, its convergence in this problem is rather
slow—as shown by the dotted blue line in Figure 6—because there are many data-
informed directions in the parameter space. (Notice t he multitude of sensors on the
heat sink in Figure 2, each yielding observations at M successive times.) If we now
useΓbpos toyieldanapproximationoftheactualposter iorcovarianceofinterestΓ
Z|Y
by means of Γ
Z|Y
≈ΓbZ|Y =OΓbpos O> (i.e., the naïve approximation of (2.7)), then
theconvergenceofthisapproximationisstillslow,ass eeningreensolidlineofFigure
6. This slow convergence can be easily explained. Th e optimal approximation Γbpos
of Γ accounts first for those directions that are most informed by the data. These
pos
directions correspond to modes with features near the sensors in D (see Figure 4),
3
buttheyprovidelittleinformationabouttheparamete rsintheregionofinterest(D
1
).
On the other hand, if we use the optimal approxim ation of Γ defined in The-
Z|Y
orem 2.3, then convergence is remarkably fast, as illus trated via the red solid line in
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

S184 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
Fig. 4. Three eigenvectors (wi) of the matrix pencil (H,Γ −
pr
1) as defined in Theorem 2.1: w1
(left), w6 (center), and w10 (right). These eigenvectors define the prior-to-posterior update in the
optimal approximation (2.5) of the posterior covariance of the parameters Γpos. Note that these
leading eigenvectors have features near the locations of the sensors in D3. This is the region where
the data are most informative for the parameters, but not neces sarily for the QoI.
Fig. 5. Three vectors (eqi) defining the prior-to-posterior update in the optimal goal-oriented
approximation of Γpos introduced in (2.17) (see Lemma 2.7). In particular, we show eq1 (left), eq3
(center),andeq5(right). Onecaninterpretthesevectorsasdirec tionsintheparameterspacethatare
informedbythedata,relativetotheprior,andthatarerelevant totheQoI.Therelevantfeaturesof
the (eqi) are concentrated around the region of interest (D1). T hese directions should be contrasted
with the modes in Figure 4, which are strongly informed by the data but, at the same time, nearly
irrelevant to the QoI.
Figure 6. Now we only need to update Γ along a han dful of directions—say, 20—to
Z
achieve a satisfactory approximation of Γ . The key to achieving such fast conver- Z|Y
gence is to confine the inference to directions in the parameter space that are most
informed by the data, relative to the prior, and that are relevant to the QoI. More-
over, these fundamental directions can be explicitly extracted from a goal-oriented
approximation of the posterior covariance of the param eters, as explained in Lemma
2.7; three such directions are shown in Figure 5.
WenotethatΓ isbynomeansalow-rankmatrix. (SeeitsspectruminFigure Z|Y
8(left)). Thissituationisfairlytypicalwhendealingwithlarge-scaleinverseproblems
with nonsmoothing priors (e.g., Gaussian fields with correlation function of Matérn
type)andlimitedobservations. Inthesesituations,see kinganapproximationofΓ
Z|Y
asalow-rankmatrixwouldbeinappropriate; thatis,c lassicdimensionalityreduction
techniques, e.g., Karhunen–Loève reduction [70, 61], are quite inefficient. Instead,
low-dimensional structure lies in the change from prior to posterior, due to the data
beinginformative, relativetotheprior, onlyaboutalo w-dimensionalsubspaceofRp.
This fact justifies the choice of the approximation cla ss MZ for Γ in (2.8). The
r Z|Y
efficiency of the approximation class MZ is also evide nt from the sharp decay of the
r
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
ot
62/21/11
dedaolnwoD

GOAL-ORIENTEDINVERSEPRO BLEMS S185
0 200 400 600 800 1000
rankofupdate
Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.
rorre
100 d d d R R R ( ( ( Γ Γ Γ p Z Z o | | Y Y s, , , Γb Γ O ep Z o Γb s |Y ) p ) osO⊤)
10-5
10-10
0 50 100 150 200
rankofupdate
rorre
105
100
10-5 dR(Γ pos,Γb pos)
dR(ΓZ|Y,Γe Z|Y)
10-10
dR(ΓZ|Y,OΓb posO⊤)
10-15
Fig. 6. (left) Convergence of the covariance approximations in the natural geodesic distance
overthemanifoldofSPDmatrices(seesection2.1). Thebluedottedlineshowsthedistancebetween
the covariance of the parameters Θ
0h
|Y (i.e., Γpos) and its optimal approximation bΓpos = Γpr−
KK>, as a function of the rank of K (see Theorem 2.1). The red line shows the distance between
Γ
Z|Y
anditsoptimalapproximationintroducedinTheorem2.3,eΓ
Z|Y
=ΓZ−KK>,asafunction
of the rank of K. Finally, the green line shows the distance between Γ and the suboptimal
Z|Y
approximation (2.7) obtained as ObΓposO>. (right) Detail of the figure on the left, with both axes
rescaled.
0 10 20 35 50 75 100 150
rankapproximation
rorre
102
µ
100 Z | Y
10-2
10-4
10-6
Fig. 7. The solid curve shows the error associated with the optimal low-rank approximation
of the posterior mean of the QoI, µ (Y), given in Theorem 2.9. The error is measured as the
Z|Y
squarerootofE[kµ (Y)−A∗Yk2 ]andisafunctionofrank(A∗). Thetoprightcornershows
Z|Y Γ−1
Z|Y
µ (Y)foraparticularrealizationofY (seeFigure3(left)). Thesnapshotsalongthesolidcurve
Z|Y
show the corresponding approximation µ (Y)≈A∗Y for various ranks of A∗ and for the same
Z|Y
realization of Y. Notice that the approximation of the posterior mean of the QoI is already good
with rank(A∗)=20.
redcurveinFigure6: onlyahandfulofdirectionsintheprior-to-posteriorupdate are
needed for a good approximation of Γ .
Z|Y
The optimal approximation of the posterior mean of the QoI as a low-rank lin-
ear function of the data, as introduced in Theorem 2.9, also converges very quickly
as a function of the rank of the approximation, as shown in Figure 7. Once a low-
rankapproximationoftheform(2.25)isavailable,thenonecancomputeanaccurate
approximation of µ (Y) for each new realization of the data Y by simply per-
Z|Y
forming a low-rank (r = 20 in this case) matrix-vector product. See [26, 44, 68, 53,
28, 27] for a series of related efforts in a non-goal-oriented but possibly non-Gaussian
framework.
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

S186 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
4.3. A nonlinear QoI. We conclude this section by applying the approxima-
tion formulas introduced in this paper to a particular case of nonlinear goal-oriented
inference. Suppose that we are only interested in th e posterior distribution of the
maximum temperature over D (see Figure 2). This i s a useful QoI because the ma-
1
terial properties of a sensitive component (e.g., the CPU) might deteriorate above
a certain critical temperature (e.g., [18]). In this cas e, the QoI Zb := max
D1
Θ
0h
is
a low-dimensional (in fact scalar-valued) nonlinear fu nction of the parameters. In
general, let us write Zb = J(Θ
0h
) for some nonlinear function J : Rn → R. Then
we can cast the nonlinear goal-oriented Bayesian inverse problem as
(
Y =GΘ +E,
(4.4)
Zb =J(Θ
0h
0h
)
and try to characterize the posterior Zb|Y for a part icular realization of the data.
This problem is nontrivial, however, as Zb|Y is non-G aussian and cannot easily be
characterized by just two moments. In the most gene ral case, one needs to resort to
sampling techniques such as Markov Chain Monte Car lo [51] to characterize Zb|Y, or
perhaps some deterministic alternative [73, 90, 34, 74 ]. Unfortunately, it is still not
wellunderstoodhowtoproperlyadaptthesetechniquestoexploitultimategoalsand
bypass full inference of the parameters (see the offline-online strategy of [64] for a
related effort in the context of goal-oriented nonlinea r Bayesian inference). Though
developingcomputationallyefficienttechniquestotack legeneralproblemslike(4.4)is
of fundamental importance, in this particular example we can adopt a much simpler,
yet effective, approach. Using the notation of this section, notice that the nonlinear
QoI Zb can be written as Zb = g(Z), where Z represents the inversion parameters in
the region of interest D 1 , and where g(x) = max i (x i ) for all x = (x 1 ,...,x p ). Thus
we can rewrite (4.4) as

Y =GΘ +E,
 0h
(4.5) Z =OΘ
0h
,
Zb
=g(Z).
ThenwecanapproximatetheGaussianposteriordistr ibutionofZ|Y usingthegoal-
orientedtechniquespresentedinthispaper,andfinally wecanpushforwardthelatter
distribution through the nonlinear operator g to obta in a suitable approximation of
Zb|Y. The nonlinear operator g is never approximated in this process. That is,
we first compute the posterior mean and the optimal goal-oriented approximation
of the covariance of Z|Y using the results of Theor em 2.3, then we sample from
the optimal approximating measure ν˜
Z|Y
:= N(µ
Z| Y
(Y),ΓeZ|Y ) using the results
of Lemma 2.8, and finally we push forward these sam ples through g : Rp → R to
obtain approximate samples from the posterior distribution of the nonlinear QoI. We
can easily estimate the quality of these approximate posterior samples using bounds
like (2.16). Note, however, that a bound like (2.16) q uantifies only the accuracy of
the posterior moments and does not yield an explici t measure of distance between
thenon-GaussianposteriordistributionofZb|Y andits correspondingapproximation.
Nevertheless,theplotontherightofFigure8showsthattheresultingapproximation
of the density of Zb|Y is indeed quite good for this particular choice of nonlinear
operator g.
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

|     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     |     | BLEMS |     | S187 |
| --- | --- | --- | ----------------------- | --- | --- | --- | ----- | --- | ---- |

|     | 103 |     |     |     | 0.35 |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |

exact
|     |     |     |     |     |     | 0.3 |     | approximate |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- |
|     | 102 |     |     |     |     |     |     |             |     |
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD 0.25
|     | seulavnegie |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
0.2

|     | 101 |     |     |     | fdp  |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
|     |     |     |     |     | 0.15 |     |     |     |     |

|     | 100 |     |     |     |     | 0.1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

|     |      |        |         |             | 0.05 |         |             |             |     |
| --- | ---- | ------ | ------- | ----------- | ---- | ------- | ----------- | ----------- | --- |
|     | 10-1 |        |         |             |      | 0       |             |             |     |
|     | 0    | 50 100 | 150 200 | 250 300 350 |      | 322 324 | 326 328 330 | 332 334 336 |     |

|     |     |     | indexi |     |     |     | temperature |     |     |
| --- | --- | --- | ------ | --- | --- | --- | ----------- | --- | --- |

Fig. 8. (left) Eigenvalues of Γ . For this problem configuration Z ∈ R370, so the matrix
|     |     |     |     | Z|Y |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Γ is not low-rank. (right) The blue solid curve shows a kernel density estimate (KDE) of the
| Z|Y |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
exact posterior density of the nonlinear QoI Zb := max(Z), i.e., the density of Zb|Y, constructed

from1×106 samples. Noticethatthisdensityisnon-Gaussian. ThereddottedcurveshowsaKDE

constructedwith1×106samplesfromanapproximationofZb|Y
|     |     |     |     |     |     |     |   obtainedasfollows: | Firstwesample |     |
| --- | --- | --- | --- | --- | --- | --- | -------------------- | ------------- | --- |
the approximate measure ν˜ Z|Y := N(µ Z|Y (Y),eΓ Z|Y ) obtained   from an optimal approximation,
eΓ , of Γ as a 20-dimensional low-rank update of ΓZ (see   Theorem 2.3). Then, we push
| Z|Y | Z|Y |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
forward these samples through the nonlinear goal-oriented operator   g:Rp →R. The quality of the
density approximation is already good for a rank–20 update. These   results are consistent with the
| theoretical | bounds | (2.16). | (See, | in particular, | the error | curves | in   Figure 6.) |     |     |
| ----------- | ------ | ------- | ----- | -------------- | --------- | ------ | --------------- | --- | --- |

5. Conclusions. We have developed statistically optimal and computationally

efficient approximations of the posterior statistics of a QoI in a goal-oriented linear-

Gaussian inverse problem. The posterior covariance of the QoI is approximated as a

low-rank negative update of the prior covariance of the   QoI. Optimality holds with
| respecttothenaturalgeodesicdistanceonthemanifoldofsymmetricpositivedefinite |     |     |     |     |     |     |     |     |     |
| --------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

matrices. The posterior mean of the QoI is approximated as a low-rank function of

the data, and optimality follows from the minimization of the Bayes risk for squared-

error loss weighed by the posterior precision matrix of the QoI. The minimization of

this Bayes risk is associated with the minimization of   a Riemannian metric averaged
over the distribution of the data. These optimal approximations   avoid computation

ofthefullposteriordistributionoftheparametersandfocusonlyondirectionsinthe

parameterspacethatareinformedbythedataand thatarerelevanttotheQoI.These

directions are obtained as the leading generalized eigenvectors of a suitable matrix

pencil and reflect a balance among all the ingredients   of the goal-oriented inverse
problem: prior information, the forward model, measurement   noise, and the ultimate
| goals. |     |     |     |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |

An important avenue for future work is the extension of these optimality results

to the case of nonlinear forward operators. Here, we expect that interpreting the

QoI posterior approximation as the result of composing   the forward model with a
carefully chosen projection operator, as in [31], may   be quite helpful. Relaxing the
Gaussianity assumptions on both the prior distribution   and the measurement noise

| are also | important |     | generalizations | of the | present | work. |     |     |     |
| -------- | --------- | --- | --------------- | ------ | ------- | ----- | --- | --- | --- |

Appendix A. Rao’s metric between distributions. Let M ={π ,θ ∈Θ}
|     |     |     |     |     |     |     |     |     | θ   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
be a parametric family of probability densities indexed by θ = (θ ,...,θ ) ∈ Θ [6].
|     |            |             |     |              |      |          |     | 1 n |     |
| --- | ---------- | ----------- | --- | ------------ | ---- | -------- | --- | --- | --- |
| Rao | considered | a quadratic |     | differential | form | given by |     |     |     |

|       |     |     |     | X     |         |     |     |     |     |
| ----- | --- | --- | --- | ----- | ------- | --- | --- | --- | --- |
| (A.1) |     |     |     | ds2 = | g (θ)dθ | dθ  | ,   |     |     |
|       |     |     |     |       | ij      | i   | j   |     |     |
|       |     |     |     | i,j   |         |     |     |     |     |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

S188 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
where g (θ) = E [∂ lnπ ∂ lnπ ] are the entries of the Fisher information ma-
ij πθ θi θ θj θ
trix, with E
πθ
denoting integration with respect to π
θ
[38]. The Fisher information
matrixisacentralobjectinmathematicalstatistics(e .g., theCramér–Raoinequality
[84]). Intuitively, we can interpret (A.1) as the var iance of the function that de-
scribes the first order relative difference between π and a contiguous density, π ,
θ θ+dθ
on M [85]. The definition of a quadratic form like (A.1) allows us to measure curves
on M. Given a smooth curve γ : [0,1] → Θ ’ M , we can define its length as
‘(γ) := R1 ( P g (γ(t))dγ dγ )1/2dt [36]. Thus, Ra o’s distance between a pair of
distributi
0
ons o
i,
n
j
M
ij
is simply
i
th
j
eir geodesic distance, i .e., the length of the minimum
lengthcurvejoiningthesedistributions[85]. ThequadraticformdefinedbytheFisher
information matrix is invariant under regular reparam eterizations of M [84]. Thus,
this fundamental invariance is also shared by Rao’s d istance which yields an intrin-
sic way of comparing distributions on M. Of course, it is possible to consider more
general quadratic differential forms not based on the notion of Fisher information.
See [86] for various examples of differential metrics derived from entropy functions
or divergence measures between probability distributio ns. See [4] for a modern treat-
mentofinformationgeometry,thefieldattheintersect ionofstatisticsanddifferential
geometry.
Appendix B. Proofs of the main results. The following lemma will be
used to prove Theorems 2.3 and 2.9. We start with a result describing the relation-
ships between different eigenpairs of the Schur compl ements of a particular class of
covariance matrices that arises in Bayesian inverse pro blems.
Lemma B.1 (eigenpairs of Schur complements). Let Σ (cid:31) 0 be a matrix parti-
tioned as
(cid:18) (cid:19)
A B
(B.1) Σ= ,
B> C
where A and C are square matrices and B 6= 0. Then , A, C, and the Schur comple-
ments, S(A) := C −B>A−1B and S(C) := A−BC −1B>, are also SPD matrices.
Moreover, we have the following:
1. If (β,w) is an eigenpair of (BC−1B>,A), then β < 1 and (1−β,w) is an
eigenpair of (S(C),A). Furthermore, if β 6= 0 , then ((1−β)−1,B>w) is an
eigenpair of (S(A)−1,C−1).
2. If β 6=0 and (β,w) is an eigenpair of (BC−1B >,A), then (β(1−β)−1,B>w)
is an eigenpair of (C−1B>S(C)−1BC−1,C−1 ).
3. If w ,...,w are linearly independent eigenvectors of (BC−1B>,A) with as-
1 k
sociated eigenvalues β
1
≥ β
2
≥ ··· ≥ β
k
> 0, then B>w
1
,...,B>w
k
are
linearly independent. Moreover, if k = rank (BC−1B>), then there can be
at most k linearly independent eigenvectors o f (C−1B>S(C)−1BC−1,C−1)
associated with strictly positive eigenvalues.
Proof. The fact that A, C, S(A), and S(C) are S PD matrices follows from [17].
(1) From BC−1B>w =βAw we obtain S(C)w =(1− β)Aw, which also implies that
β <1 as S(C)(cid:31)0 and A(cid:31)0. If β 6=0, then B>w 6= 0 and
S(A)−1B>w =[C−1+C−1B>S(C)−1B C−1]B>w
=[C−1B>+C−1B>S(C) −1(A−S(C))]w
=(1−β)−1C−1B>w,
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

GOAL-ORIENTEDINVERSEPRO BLEMS S189
where we used the Woodbury identity to rewrite S(A)−1. (2) It follows from (1)
that ((1−β)−1,B>w) is an eigenpair of (S(A)−1,C −1) and by S(A)−1 = C−1 +
C−1B>S(C)−1BC−1that(β(1−β)−1,B>w)isaneige npairof(C−1B>S(C)−1BC−1,
C−1). (3)If Pk a B>w =0,thenA Pk β a w = 0,andtherefore Pk β a w
j=1 j j j=1 j j j j=1 j j j
= 0 since A (cid:31) 0, which leads to β a = 0 for j = 1,....,k since (w ) are lin-
j j j
early independent, and thus a
j
= 0 for j = 1,... .,k since β
j
> 0. Moreover,
notice that rank(C−1B>S(C)−1BC−1) = rank(B>S (C)−1B) = rank(BC−1B>).
Thus, there can be at most rank(BC−1B>) linearl y independent eigenvectors of
(C−1B>S(C)−1BC−1,C−1) with nonzero eigenvalues .
Proof of Lemma 2.2. Consider the identity Y = G X +E = GO OX +G(I −
†
O O)X+E =GO Z+∆, where O :=Γ O>Γ−1 and ∆:=G(I−O O)X+E.
A
†
simple computatio
†
n shows that E[(I
†
−O
p
O
r
)XZ
Z
>] =0. Hence, (I−O
†
O)X and
† †
Z are uncorrelated, and, more importantly, independent since they are also jointly
Gaussian. It follows that ∆ and Z are also indepen dent since E was independent
of X and Z = OX. In the hypothesis of zero prior mean, the mean of ∆ is also
zero. Moreover, Γ =Var[G(I−O O)X]+Var[E] si nce X and E are independent.
∆ †
Simple algebra leads to the particular form of Γ .
∆
We can now prove the main results of this paper.
Proof of Theorem 2.3. By applying [97, Theorem 2.3] to the linear-Gaussian
model defined in Lemma 2.2, we know that a minimi zer, ΓbZ|Y , of the geodesic dis-
tance,d
R
,betweenΓ
Z|Y
andanelementofMZ
r
isgive nbyΓbZ|Y =Γ
Z
− Pr
i=1
η
i
2(1+
η2)−1q q>,where(η2,q )aretheeigenpairsof(H ,Γ−1),withtheorderingη2 ≥η2 ,
i bibi i bi Z Z i i+1
the normalization q>Γ−1q =1, and where H :=O> G>Γ−1GO is the Hessian of
bi Z bi Z † ∆ †
thenegativelog-likelihoodY|Z ∼N(GO ,Γ ). More over,[97,Theorem2.3]implies
† ∆
that the distance, at optimality, is given by d2
R
(ΓbZ|Y , Γ
Z|Y
)= P
i>r
ln2(1+η
i
2) and
that the minimizer is unique if the first r eigenvalues of (H
Z
,Γ−
Z
1) are distinct. Now
let(λ ,q )bedefinedasinTheorem2.3, withλ >0, a ndletΣ(cid:31)0bethecovariance
i i i
matrix of the joint distribution of Y and Z, i.e.,
(cid:18) Γ GΓ O> (cid:19)
(B.2) Σ= Y pr .
OΓ G> Γ
pr Z
By Lemma B.1, part 2, applied to (B.2), we know th at (λ
i
(1−λ
i
)−1,OΓ
pr
G>q
i
)
are eigenpairs of (H , Γ−1). Moreover, by Lemma B.1, part 3, we know that we
Z Z
can always write a maximal set of linearly independe nt eigenvectors of (H , Γ−1),
Z Z
associated with nonzero eigenvalues, as (OΓ G>q ). Thus, since f(λ)=λ(1−λ)−1
pr i
is a decreasing function of λ as λ ↓ 0, we must have η2 = λ (1−λ )−1 and we can
i i i
assume,withoutlossofgenerality,thatq =αOΓ G>q forsomerealα>0. Given
bi pr i
the normalizations q
b
>Γ−
Z
1q
b
= 1 and q
i
>(GΓ
pr
O>Γ−
Z
1OΓ
pr
G>)q
i
= 1, it follows
that α = 1. Simple algebra then leads to (2.11) and ( 2.12). Notice, that λ > 0 and
i
f(λ )>0 imply λ <1. This property will be useful w hen proving Lemma 2.8.
i i
We now state a standard result that will be used in proving Lemma 2.5.
Theorem B.2 (Cauchy interlacing theorem (e.g., [59, 15])). Let A,B ∈ Rn×n
be symmetric matrices with B (cid:31) 0 and let γ ≥ γ ≥ ··· ≥ γ be the eigenvalues of
1 2 n
(A,B). For any P ∈Rn×p, with p≤n and full colum n rank, let µ
1
≥µ
2
≥···≥µ
p
be the eigenvalues of (P>AP , P>BP). Then
(B.3) γ ≥µ ≥γ , k =1, ...,p.
k k n−p+k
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

| S190 |     | SPANTINI,CUI,WILLCOX,TENORIO,A |     |     |     |     |     | NDMARZOUK |     |
| ---- | --- | ------------------------------ | --- | --- | --- | --- | --- | --------- | --- |

Proof of Lemma 2.5. The first inequality in (2.14)   follows from the optimality
statement of Theorem 2.3 since ΓbZ|Y ∈MZ . The seco nd inequality in (2.14) follows
r
B. 2).
ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD from the Cauchy interlacing theorem (see Theorem Let γ 1 ≥γ 2 ≥···≥γ n ≥1

be the eigenvalues of (Γbpos , Γ ) and µ ≥ µ ≥ · ·· ≥ µ be the eigenvalues of
|     |     |     |     | pos |     | 1   | 2   | p   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(ΓbZ|Y , Γ )=(OΓbpos O>, OΓ O>),whereO i safullrow-rankmatrix. Then,
|            | Z|Y |      |     |     | pos |     |     |     |     |
| ---------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
| by Theorem |     | B.2, |     |     |     |     |     |     |     |

| (B.4) |     |     | γ   | ≥µ  | ≥1, | k =1,... ,p. |     |     |     |
| ----- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- |
k k

| In particular, |     | since ln2(x) | is  | monotone | increasing |     | on x >1, | we have |     |
| -------------- | --- | ------------ | --- | -------- | ---------- | --- | -------- | ------- | --- |

|       |     |      |          | 1   | X     |     | 1 X   |          |               |
| ----- | --- | ---- | -------- | --- | ----- | --- | ----- | -------- | ------------- |
| (B.5) | d   | (Γ , | ΓbZ|Y )= |     | ln2(µ | )≤  | l     | n2(γ )≤d | (Γ , Γbpos ), |
|       | R   | Z|Y  |          |     |       | k   |       | k R      | pos           |
|       |     |      |          | 2   |       |     | 2     |          |               |
|       |     |      |          |     | k     |     | k     |          |               |

| where | clearly | P ln2(γ | )≥0. |     |     |     |     |     |     |
| ----- | ------- | ------- | ---- | --- | --- | --- | --- | --- | --- |
|       |         |         | k    |     |     |     |     |     |     |
k>p
proving Lemma
| The | following | two | lemmas | will | be used | in  |     | 2.6. |     |
| --- | --------- | --- | ------ | ---- | ------- | --- | --- | ---- | --- |

Lemma
|     |     | B.3. If Γ | (cid:23)Γ | (cid:31)0, | then |Γ | |≥|Γ | |.   |     |     |
| --- | --- | --------- | --------- | ---------- | ------- | ---- | ---- | --- | --- |
|     |     |           | 1 2       |            |         | 1    | 2    |     |     |

Proof. If Γ (cid:23) Γ , then there exists a S (cid:23) 0 such that Γ = Γ +S. Thus,
|     |     | 1   | 2   |     |     |     |     | 1   | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
=|I+Γ−1/2SΓ−1/2|≥1.
| |Γ ||Γ | |−1 |     |     |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1      | 2   | 2   |     | 2   |     |     |     |     |     |

Lemma B.4. Let X ∼ N(µ,Σ) and Y ∼ N(0,Γ) with Γ (cid:23) Σ (cid:31) 0. Let g be a

| measurable | real-valued |     | function | such | that |     |     |     |     |
| ---------- | ----------- | --- | -------- | ---- | ---- | --- | --- | --- | --- |

| (B.6) |     |     |     |     | E[|g|2+α(Y)]<∞ |     |     |     |     |
| ----- | --- | --- | --- | --- | -------------- | --- | --- | --- | --- |

| for some | α>0. | Then, |     |     |     |     |     |     |     |
| -------- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- |

|       |     |           | |Γ|1/2 |     | (cid:18) µ>Γ−1µ | (cid:19) |                         |     |     |
| ----- | --- | --------- | ------ | --- | --------------- | -------- | ----------------------- | --- | --- |
|       |     | E[g2(X)]≤ |        |     |                 |          | E[|g| 2+α(Y)]1/(1+α/2). |     |     |
| (B.7) |     |           |        | exp |                 |          |                         |     |     |
|       |     |           | |Σ|1/2 |     |                 | α        |                         |     |     |

Proof. Let f X and f Y be the densities of X and   Y, respectively, and M Y the
moment generating function of Y. Since we have Σ−1 = Γ−1+S for some S (cid:23) 0, it
| follows | that | for all x, |     |     |     |     |     |     |     |
| ------- | ---- | ---------- | --- | --- | --- | --- | --- | --- | --- |

| (B.8) |     |     | f   | (x)≤K | exp(µ>Γ−1x)f (x), |     |     |     |     |
| ----- | --- | --- | --- | ----- | ----------------- | --- | --- | --- | --- |
|       |     |     | X   |       |                   |     | Y   |     |     |

where K := |Γ|1/2|Σ|−1/2 exp(−µ>Γ−1µ/2). Now w e use Hölder’s inequality, with
=1, to
| p=1+α/2 |     | and q =p/(p−1) |     | so  | that 1/p+1/q |     |     | obtain |     |
| ------- | --- | -------------- | --- | --- | ------------ | --- | --- | ------ | --- |

|     | E[g2(X)]≤KE[g2(Y) |     |     | exp(µ>Γ−1Y)] |     |     |     |     |     |
| --- | ----------------- | --- | --- | ------------ | --- | --- | --- | --- | --- |

≤K(E[|g|2p(Y)])1/p(E[exp(qµ>Γ−1Y)])1/q

=K(E[|g|2p(Y)])1/pM1/q(qΓ−1µ)
|     |     |                    |     |     |                 | Y   |     |     |     |
| --- | --- | ------------------ | --- | --- | --------------- | --- | --- | --- | --- |
|     |     | =K(E[|g|2p(Y)])1/p |     |     | exp(qµ>Γ−1µ /2) |     |     |     |     |

|     |     | =|Γ|1/2|Σ|−1/2(E[|g|2p(Y)])1/p |     |     |     |     | exp | ((q−1)µ>Γ−1µ/2) |     |
| --- | --- | ------------------------------ | --- | --- | --- | --- | --- | --------------- | --- |

|     |     | =|Γ|1/2|Σ|−1/2 |     |     | exp(µ>Γ−1µ/α)(E [|g|2+α(Y)])1/(1+α/2), |     |     |     |     |
| --- | --- | -------------- | --- | --- | -------------------------------------- | --- | --- | --- | --- |

| where | we used | the fact | that | M (t)=exp(t>Γt/2) |     |     | sin ce | Y ∼N(0,Γ). |     |
| ----- | ------- | -------- | ---- | ----------------- | --- | --- | ------ | ---------- | --- |
Y

| Proof | of  | Lemma 2.6. | By  | [33, | Lemma | 7.14] | we have |     |     |
| ----- | --- | ---------- | --- | ---- | ----- | ----- | ------- | --- | --- |

s
|     |            |       |     |          | Z   |        |     |     |     |
| --- | ---------- | ----- | --- | -------- | --- | ------ | --- | --- | --- |
|     | (cid:12) E | [g]−E |     | (cid:12) |     | |g|2(π |     |     |     |
(B.9) (cid:12) νZ|Y ν˜Z|Y [g] (cid:12)≤2 Z|Y +   π˜ Z|Y ) d Hell (ν Z|Y ,ν˜ Z|Y ),

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

|     |     |     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     |     | BLEMS |     |     | S191 |
| --- | --- | --- | --- | --- | ----------------------- | --- | --- | --- | ----- | --- | --- | ---- |

where π and π˜ are, respectively, the densitites   of ν and ν˜ with respect
|     |     | Z|Y |     | Z|Y |     |     |     |     | Z|Y |     | Z|Y |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

to the Lebesgue measure. Now notice that Γ Z|Y (cid:22)Γ Z as well as ΓeZ|Y (cid:22)Γ Z . Thus,

| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD | by  | Lemma | B.4, | we have |     |     |     |     |     |     |     |     |
| ------------------------------------------------------------------------------------------------------------------------------------ | --- | ----- | ---- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |

(B.10)

|     |     |            |     |          |     |         |      | (cid:18) |           |     | (cid:19)     |     |
| --- | --- | ---------- | --- | -------- | --- | ------- | ---- | -------- | --------- | --- | ------------ | --- |
|     |     |            |     |          |     | |Γ |1/2 |      |          | 1         |     |              |     |
|     |     | E [|g|2]+E |     | [|g|2]≤2 |     | Z       | exp  |          | k µ (Y)k2 |     | E [|g|β]2/β, |     |
|     |     | νZ|Y       |     | ν˜Z|Y    |     |         |      |          |   Z|Y     | Γ−1 | νZ           |     |
|     |     |            |     |          |     | |Γ      | |1/2 | β−2      |           | Z   |              |     |
|     |     |            |     |          |     | Z|Y     |      |          |           |     |              |     |

where we used the fact that |ΓeZ|Y | ≥ |Γ | since ΓeZ |Y (cid:23) Γ (see Lemma B.3).
|     |       |        |         |      |        |          | Z|Y |     |     | Z|Y |     |     |
| --- | ----- | ------ | ------- | ---- | ------ | -------- | --- | --- | --- | --- | --- | --- |
|     | Thus, | (2.16) | follows | from | simple | algebra. |     |     |     |     |     |     |

Lemma B.5. LetM :=A(I−BB>)A> (cid:31)0forapairofcompatiblematricesA,B,

andletP betheorthogonalprojectorontotherangeof A>. ThenC :=I−PBB>P (cid:31)
|     | 0   | and M | =ACA>. |     |     |     |     |     |     |     |     |     |
| --- | --- | ----- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Proof. Since M (cid:31) 0, A> must be full column rank. Thus, by definition, P =

A>(AA>)−1A and PA> = I = AP. Hence M = AC A>. Now let Q := I −P and
noticethatPQ=0andCQ=Q. Thus,forz 6=0,hCz ,zi=hCPz,Pzi+hQz,Qzi=
|     |          |     | kQzk2. |     |                |     |          |     | h PCPz,zi |     | hM(AA>)−1Az, |     |
| --- | -------- | --- | ------ | --- | -------------- | --- | -------- | --- | --------- | --- | ------------ | --- |
|     | hCPz,Pzi |     | +      |     | In particular, |     | hCPz,Pzi |     | =         | =   |              |     |

(AA>)−1Azi≥0 and it is zero only if Pz =0, in whi ch case Qz 6=0 and kQzk>0.

Thus C (cid:31)0.

e quivalence
Proof of Lemma 2.7. We first need to show the ΓeZ|Y ≡ OΓb∗ O>,
|     |     |     |     |     |     |     |     |      |     |     |     | pos |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
|     |     | Γb∗ |     |     |     |     |     | OΓb∗ | O>  |     | P   | >   |
where is defined in (2.17). Notice that pos  = Γ Z − λ i v i v with
|     |     |     | pos |     |     |     |     |     |     |     | i   | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
v := OS ΠS>G>q = OΓ G>q since Π is a p rojector onto the rowspace of
|     | i   |     | pr pr |     | i   | pr  | i   |     |     |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
compariso n
OS . The desired equivalence follows by with (2.11). In particular,
|     |     | pr  |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
it follows that OΓb∗ O> (cid:31) 0. Thus, in order to show that Γb∗ is in the feasible
|     |     |     |     | pos |     |     |     |     |     | pos |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
set of (2.18) it remains to prove that Γb∗ ∈ M . C learly, it just suffices to show
|     |     |     |     |     |     |     | pos |     | r   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

that Γb∗ (cid:31) 0. Notice that ΓeZ|Y = OS (I −ΠBB> Π)S > O> (cid:31) 0, where BB> :=
|     |     | pos |     |     |     |     | pr  |     |   p r |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
S > G>Pr q q >GS . Thus, we can apply Lemma  B.5 with M := ΓeZ|Y , A :=
|     | p   | r   | i=1 i | i pr |     |     |     |     |     |     |     |     |
| --- | --- | --- | ----- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |

OS , C := I −ΠBB>Π, and get C (cid:31) 0. In parti cular, this shows that Γb∗ =
|     |     | pr  |     |     |     |     |     |     |     |     |     | pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
S CS > (cid:31) 0 and thus Γb∗ is in the feasible set of ( 2.17). Optimality of Γb∗ then
|     | pr      | p r    |              |     | pos |         |      |     |     |     |     | pos |
| --- | ------- | ------ | ------------ | --- | --- | ------- | ---- | --- | --- | --- | --- | --- |
|     | follows | almost | immediately. |     | By  | Theorem | 2.3, |     |     |     |     |     |

)≤d
|     | (B.11) |     | d (Γ  | ,OΓb | ∗ O>)=d |     | (Γ  | ,ΓeZ|Y | (Γ      | ,Γe) | ∀Γe ∈MZ | .   |
| --- | ------ | --- | ----- | ---- | ------- | --- | --- | ------ | ------- | ---- | ------- | --- |
|     |        |     | R Z|Y |      | pos     | R   | Z|Y |        |   R Z|Y |      |         | r   |

In particular, we can consider Γe of the form Γe = OΓ O> for Γ ∈ M . Notice that
r
Γe (cid:31)0sinceOisassumedtobefullrow-rank. Thissho wsoptimalityofΓb∗ according
pos

to (2.18).

Proof of Lemma 2.8. Wefirstprovideanexplicitsq uarerootfactorizationofΓb∗ ,
pos

definedin(2.17)(Lemma2.7),asΓb∗ =Sb∗ (Sb∗ )> f orsomematrixSb∗ . Weclaim
|     |      |     |     |     |     | pos | pos | pos |     |     | pos |     |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | that |     |     |     |     |     |     |     |     |     |     |     |

|     |        |     |     |      |       |   r |       |       |        | !   |     |     |
| --- | ------ | --- | --- | ---- | ----- | --- | ----- | ----- | ------ | --- | --- | --- |
|     |        |     |     |      |       | X   | p     |       |        |     |     |     |
|     | (B.12) |     |     | Sb ∗ | =S    |     | ( 1−λ | −1)q¯ | q¯ >+I | ,   |     |     |
|     |        |     |     | p    | os pr |     |       | i     | i  i   |     |     |     |
|     |        |     |     |      |       | i=1 |       |       |        |     |     |     |

where I is the identity matrix, and the (q¯) are defined   in (2.20). First of all, notice
i
that (B.12) is well defined since 1 > λ > 0 for all i = 1,...,r (see the proof of
i
a valid
Theorem 2.3). One can verify that (B.12) is indeed square root of Γb∗ . The
|     |     |     |     |     |     |     |     |     |     |     |     | pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

S192 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
key observation is that q¯ =S−1q and that the vectors (q ) are Γ−1-orthogonal, i.e.,
i pr ei ei pr
q>Γ−1q =δ . To see this, consider the following ide ntities:
ei pr ej ij
(B.13) q>Γ−1q =q>GS ΠS>Γ−1S ΠS>G> q =q>GS ΠS>G>q .
ei pr ej i pr pr pr pr pr j i pr pr j
Since Π = S
p
>
r
O>Γ−
Z
1OS
pr
, it must be that q
ei
>Γ−
pr
1q
e j
= q
i
>GΓ
pr
O>Γ−
Z
1OΓ
pr
G>
q = δ , for the (q ) are the generalized eigenvectors of the pencil (2.10), properly
j ij i
normalized. NownoticethatSeZ|Y =OSb
p
∗
os
andthus( 2.17)impliesthatSeZ|Y Se
Z
>
|Y
=
ΓeZ|Y .
Proof of Theorem 2.9. By applying [97, Theorem 4.1] to the linear-Gaussian
model defined in Lemma 2.2, we know that a minimi zer of (2.24) is given by A∗ =
Pr η (1+η2)−1q v>,where(η2,q )areeigenpairsof (H ,Γ−1)withnormalization
i=1 i i bibi i bi Z Z
q>Γ−1q =1, whereas (v ) are eigenvectors of (GO Γ O>G>,Γ ) with normaliza-
bi Z bi bi † Z † ∆
tion v>Γ v = 1. Moreover, [97, Theorem 4.1] tells us that the Bayes risk associ-
bi ∆bi
ated with the minimizer A∗ can be written as E[kA∗ Y −Zk
Γ
2
−1
] = P
i>r
η
i
2 +n,
Z|Y
where n is the dimension of the parameter space. Th e fact that the vectors (q ) can
bi
be written as q = OΓ G>q for η2 > 0 was prov ed in Theorem 2.3. Further-
bi pr i i
more, in the proof of Theorem 2.3 we showed that η2 = λ (1−λ )−1. Using the
latter expression we can rewrite the minimizer as A∗ i = Pr
i=
i
1
p λ
i
( i 1−λ
i
)q
bi
v
bi
>. If
(v ) are eigenvectors of (GO Γ O>G>,Γ ), then th ey must also be eigenvectors of bi † Z † ∆
(GΓ O>Γ−1OΓ G>, Γ ). Inparticular,wecanse tv =αq forsomerealα>0.
pr Z pr Y bi i
Given the normalizations q>GΓ O>Γ−1OΓ G>q =1 and v>Γ v =1, it must
i pr Z pr i bi ∆bi
be α=λ1/2(1−λ )−1/2. Simple algebra then leads to (2.25).
i i
Acknowledgments. We would like to thank O livier Zahm, Jayanth Jagalur,
Antoni Musolas, Ahmed Sameh, and Alicia Klinvex f or many insightful discussions
and for pointing us to key references in the literature . We would also like to thank
Pierre-Antoine Absil, Omar Ghattas, and Georg Stadler for many helpful remarks on
computational issues.
REFERENCES
[1] P.A.Absil,C.G.Baker,andK.A.Gallivan,Atrunc ated-CGstylemethodforsymmetric
generalized eigenvalue problems,J.Comput.Appl.Math,189(2006),pp.274–285.
[2] P. A. Absil, C. G. Baker, K. A. Gallivan, and A. S ameh, Adaptive model trust region
methods for generalized eigenvalue problems, in Int ernational Conference on Computa-
tionalScience,Springer,NewYork,2005,pp.33–41.
[3] V. Akçelik, G. Biros, O. Ghattas, J. Hill, D. Keyes , and B. van Bloemen Waanders,
ParallelalgorithmsforPDE-constrainedoptimizatio n,ParallelProcess.Sci.Comput.,20
(2006),p.291.
[4] S.AmariandH.Nagaoka,Methods of Information Ge ometry,Transl.Math.Monogr.191,
AMS,Providence,RI,2007.
[5] V. Arsigny, P. Fillard, X. Pennec, and N. Ayache, Geometric means in a novel vector
spacestructureonsymmetricpositive-definitematri ces,SIAMJ.MatrixAnal.Appl.,29
(2007),pp.328–347.
[6] C. Atkinson and A. F. S. Mitchell, Rao’s distanc e measure, Sankhy¯a A, 43 (1981),
pp.345–365.
[7] H. Auvinen, J. M. Bardsley, H. Haario, and T. Kauranne, Large-scale Kalman filter-
ing using the limited memory BFGS method, Electron. Trans. Numer. Anal., 35 (2009),
pp.217–233.
[8] H. Auvinen, J. M. Bardsley, H. Haario, and T. Kauranne, The variational Kalman
filter and an efficient implementation using limited memory BFGS,Internat.J.Numer.
MethodsFluids,64(2010),pp.314–335.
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

GOAL-ORIENTEDINVERSEPRO BLEMS S193
[9] O. Axelsson and I. Kaporin,On the sublinear and sup erlinear rate of convergence of con-
jugate gradient methods,Numer.Algorithms,25(20 00),pp.1–22.
[10] Z.Bai,J.Demmel,J.Dongarra,A.Ruhe,andH.va nderVorst,TemplatesfortheSo-
lutionofAlgebraicEigenvalueProblems: APracticalGuide,SoftwareEnviron.Tools11,
SIAM,Philadelphia,2000.
[11] C. G. Baker, P. A. Absil, and K. A. Gallivan, An implicit Riemannian trust-region
methodforthesymmetricgeneralizedeigenproblem,inInternationalConferenceonCom-
putationalScience,Springer,NewYork,2006,pp.210–217.
[12] A. Barachant, S. Bonnet, M. Congedo, and C. J utten, Classification of covariance
matrices using a Riemannian-based kernel for BCI applications, Neurocomputing, 112
(2013),pp.172–178.
[13] T. L. Bergman, F. P. Incropera, and A. S. Lavine , Fundamentals of Heat and Mass
Transfer,Wiley,NewYork,2011.
[14] R. Bhatia,Positive Definite Matrices,PrincetonUniver sityPress,Princeton,NJ,2009.
[15] R. Bhatia, Matrix Analysis, Grad.TextsinMath.169, SpringerScience&BusinessMedia,
NewYork,2013.
[16] S. Bonnabel and R. Sepulchre, Riemannian metr ic and geometric mean for posi-
tive semidefinite matrices of fixed rank, SIAM J . Matrix Anal. Appl., 31 (2009),
pp.1055–1070.
[17] S. Boyd and L. Vandenberghe, Convex Optimization, Cambridge University Press, Cam-
bridge,UK,2004.
[18] C.M.Branco,R.Ritchie,andV.Sklenicka,MechanicalBehaviourofMaterialsatHigh
Temperature, NATO Sci. Partnership Subser. 15, Springer Science & Business Media,
NewYork,1996.
[19] T. Bui-Thanh, C. Burstedde, O. Ghattas, J. Martin, G. Stadler, and L. Wilcox,
Extreme-scale UQ for Bayesian inverse problems governed by PDEs, in Proceedings of
theInternationalConferenceonHighPerformanceComputing,Networking,Storageand
Analysis,IEEEComputerSocietyPress,NewYork,2012,p.3.
[20] T. Bui-Thanh and O. Ghattas,Analysis of the Hessia n for inverse scattering problems: I.
Inverse shape scattering of acoustic waves,InverseP roblems,28(2012),055001.
[21] T. Bui-Thanh, O. Ghattas, and D. Higdon, Adaptive Hessian-based nonstationary Gaus-
sian process response surface method for probability density approximation with appli-
cation to Bayesian solution of large-scale inverse p roblems, SIAM J. Sci. Comput., 34
(2012),pp.A2837–A2871.
[22] D.CalvettiandE.Somersalo,Priorconditionersfor linearsystems,InverseProblems,21
(2005),pp.1397–1418.
[23] S. T. Choi, Iterative Methods for Singular Linear Equ ations and Least-Squares Problems,
Ph.D.thesis,StanfordUniversity,2006.
[24] E. Chow and Y. Saad, Preconditioned Krylov subspace methods for sampling multivariate
Gaussian distributions,SIAMJ.Sci.Comput.,36(2 014),pp.A588–A608.
[25] J. Chung and M. Chung, Computing optimal low-rank matrix approximations for image
processing, in Asilomar Conference on Signals, Systems and Computers, IEEE, 2013,
pp.670–674.
[26] J. Chung and M. Chung,An efficient approach for computing optimal low-rank regularized
inverse matrices,InverseProblems,30(2014),114009.
[27] J. Chung, M. Chung, and D. P. O’Leary, Designing optimal spectral filters for inverse
problems,SIAMJ.Sci.Comput.,33(2011),pp.3132–3152.
[28] J. Chung, M. Chung, and D. P. O’Leary, Optimal fi lters from calibration data for im-
age deconvolution with data acquisition error, J. Math. Imaging Vision, 44 (2012),
pp.366–374.
[29] J.Chung,M.Chung,andD.P.O’Leary,Optimalregu larizedlowrankinverseapproxima-
tion,LinearAlgebraAppl.,468(2015),pp.260–269.
[30] T. Cui, K. J. H. Law, and Y. M. Marzouk, Dimens ion-independent likelihood-informed
MCMC,J.Comput.Phys.,304(2016),pp.109–137.
[31] T. Cui, J. Martin, Y. M. Marzouk, A. Solonen, an d A. Spantini, Likelihood-informed
dimensionreductionfornonlinearinverseproblems, InverseProblems,30(2014),114015.
[32] J. Cullum and W. Donath, A block Lanczos algorithm for computing the q algebraically
largest eigenvalues and a corresponding eigenspace o f large, sparse, real symmetric ma-
trices,inConferenceonDecisionandControlIncludingthe13thSymposiumonAdaptive
Processes,IEEE,1974,pp.505–509.
[33] M. Dashti and A. M. Stuart, The Bayesian Approach to Inverse Problems, preprint,
arXiv:1302.6989,2013.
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
ot
62/21/11
dedaolnwoD

S194 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
[34] J. Dick, R. N. Gantner, Q. T. L. Gia, and C. Schwa b, Higher Order quasi-Monte Carlo
Integration for Bayesian Estimation,preprint,arXiv :1602.07363,2016.
[35] C. R. Dietrich and G. N. Newsam, Fast and exact simulation of stationary Gaussian
processes through circulant embedding of the covariance matrix, SIAM J. Sci. Comput.,
18(1997),pp.1088–1107.
[36] M. P. do Carmo,Riemannian Geometry,Birkhäuser,Basel,1992.
[37] L.DykesandL.Reichel,SimplifiedGSVDcomputationsforthesolutionoflineardiscrete
ill-posed problems,J.Comput.Appl.Math.,255(2014),pp.15–27.
[38] R. A. Fisher, On the mathematical foundations of the oretical statistics, Philos. Trans. R.
Soc.Lond.Ser.AMath.Phys.Eng.Sci.,222(1922),pp.309–368.
[39] H.P.Flath,L.Wilcox,V.Akçelik,J.Hill,B.vanB loemenWaanders,andO.Ghat-
tas,FastalgorithmsforBayesianuncertaintyquant ificationinlarge-scalelinearinverse
problems based on low-rank partial Hessian approxi mations, SIAM J. Sci. Comput., 33
(2011),pp.407–432.
[40] P.T.Fletcher,C.Lu,S.M.Pizer,andS.Joshi,Prin cipalgeodesicanalysisforthestudy
of nonlinear statistics of shape,IEEETrans.Medica lImaging,23(2004),pp.995–1005.
[41] D.C.FongandM.Saunders,LSMR:An iterativealgo rithmfor sparseleast-squaresprob-
lems,SIAMJ.Sci.Comput.,33(2011),pp.2950–29 71.
[42] W.FörstnerandB.Moonen,Ametricforcovariancem atrices,inGeodesy—TheChallenge
ofthe3rdMillennium,Springer,NewYork,2003,pp .299–309.
[43] C. Fox and A. Parker, Convergence in variance of Ch ebyshev accelerated Gibbs samplers,
SIAMJ.Sci.Comput.,36(2014),pp.A124–A147.
[44] S.FriedlandandA.Torokhti,Generalizedrank-constrainedmatrixapproximations,SIAM
J.MatrixAnal.Appl.,29(2007),pp.656–659.
[45] G.H.GolubandC.F.VanLoan,MatrixComputations,3rded.,JohnsHopkinsUniversity
Press,Baltimore,2012.
[46] G. H. Golub and Q. Ye, An inverse free preconditione d Krylov subspace method for sym-
metric generalized eigenvalue problems,SIAMJ.Sci.Comput.,24(2002),pp.312–334.
[47] G. Guglielmini and C. Pisoni,Elementi di trasmission e del calore,Veschi,1990.
[48] N. Halko, P. Martinsson, and J. A. Tropp, Finding structure with randomness: Proba-
bilistic algorithms for constructing approximate ma trix decompositions, SIAM Rev., 53
(2011),pp.217–288.
[49] P. C. Hansen,Regularization, GSVD and truncated GS VD,BIT,29(1989),pp.491–504.
[50] M.R.HestenesandE.Stiefel,Methods of conjugate gradients for solving linear systems,
J.Res.Natl.Bur.Standards,49DC,(1952),pp.409 –436.
[51] D.Higdon,C.S.Reese,J.D.Moulton,J.A.Vrugt ,andC.Fox,Posterior exploration
for computationally intensive forward models, in H andbook of Markov Chain Monte
Carlo,CRCPress,BocaRaton,FL,2011,pp.401–4 18.
[52] I. Horev, F. Yger, and M. Sugiyama, Geometry-awa re principal component analysis for
symmetric positive definite matrices, in JMLR: Wor kshop and Conference Proceedings,
2015.
[53] Y. Hua and W. Liu,Generalized Karhunen-Loeve transform,IEEESignalProcess.Lett.,5
(1998),pp.141–142.
[54] T. Isaac, N. Petra, G. Stadler, and O. Ghattas, Scalable and efficient algorithms for
the propagation of uncertainty from data through inference to prediction for large-scale
problems,withapplicationtoflowoftheantarcticicesheet,J.Comput.Phys.,296(2015),
pp.348–368.
[55] S. T. Jensen,private communication,1976.
[56] J. Kaipio and E. Somersalo, Statistical inverse proble ms: Discretization, model reduction
and inverse crimes,J.Comput.Appl.Math.,198(2 007),pp.493–504.
[57] A. G. Kalmikov and P. Heimbach, A Hessian-based m ethod for uncertainty quantification
in global ocean state estimation,SIAMJ.Sci.Comp ut.,36(2014),pp.S267–S295.
[58] A. Klinvex, F. Saied, and A. Sameh, Parallel implem entations of the trace minimization
schemetraceminforthesparsesymmetriceigenvalu eproblem,Comput.Math.Appl.,65
(2013),pp.460–468.
[59] D.Kressner,M.M.Pandur,andM.Shao,Anindefin itevariantofLOBPCGfordefinite
matrix pencils,Numer.Algorithms,66(2014),pp.6 81–703.
[60] C. Lanczos,An Iteration Method for the Solution of the Eigenvalue Problem of Linear Dif-
ferential and Integral Operators,U.S.GovernmentPublishingOffice,1950.
[61] W.LiandO.A.Cirpka,Efficientgeostatisticalinversemethodsforstructuredandunstruc-
tured grids,WaterResourcesRes.,42(2006).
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
ot
62/21/11
dedaolnwoD

|     |     |     |     | GOAL-ORIENTEDINVERSEPRO |     |     |     |     | BLEMS |     | S195 |
| --- | --- | --- | --- | ----------------------- | --- | --- | --- | --- | ----- | --- | ---- |

[62] E. Liberty, F. Woolfe, P. Martinsson, V. Rokhlin   , and M. Tygert, Randomized al-
|                                                                                                                                      |     | gorithms               | for the | low-rank    | approximation |     | of  | matrice s, | Proc. Natl. | Acad. | Sci., USA, 104 |
| ------------------------------------------------------------------------------------------------------------------------------------ | --- | ---------------------- | ------- | ----------- | ------------- | --- | --- | ---------- | ----------- | ----- | -------------- |
|                                                                                                                                      |     | (2007),pp.20167–20172. |         |             |               |     |     |            |             |       |                |
| ycavirp-smret/gro.mais.sbupe//:sptth ees ;thgirypoc ro esnecil MAIS ot tcejbus noitubirtsideR . 78.02.781.111 ot 62/21/11 dedaolnwoD |     | C. Lieberman           | and     | K. Willcox, |               |     |     |            |             |       |                |
[63] Goal-oriented inference:   Approach, linear theory, and ap-
|     |     | plication | to advection |     | diffusion,SIAMJ.Sci.Comput.,34(2012),pp.A1880–A1904. |     |     |     |     |     |     |
| --- | --- | --------- | ------------ | --- | ---------------------------------------------------- | --- | --- | --- | --- | --- | --- |
[64] C.LiebermanandK.Willcox,Nonlineargoal-orientedBayesianinference: Applicationto

|     |     | carbon | capture | and storage,SIAMJ.Sci.Comput.,36(2014),pp.B427–B449. |     |     |     |     |     |     |     |
| --- | --- | ------ | ------- | ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |

[65] J. Liesen and P. Tichy`, Convergence analysis of Krylo v subspace methods, GAMM-Mitt.,

27(2004),pp.153–173.

[66] F. Lindgren, H. Rue, and J. Lindström, An explici t link between Gaussian fields and
Thestochasticpart ialdifferentialequationapproach,J.
GaussianMarkovrandomfields:

Roy.Statist.Soc.Ser.B,73(2011),pp.423–498.
P.C.Mahalanobis,Onthegeneralizeddistanceinstatis tics,Proc.Natl.Inst.Sci.(Calcutta),
[67]

2(1936),pp.49–55.
[68] I. Markovsky, Structured low-rank approximation an d its applications, Automatica, 44
|     |     | (2008),pp.891–909. |     |     |     |     |     |     |     |     |     |
| --- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[69] J. Martin, L. Wilcox, C. Burstedde, and O. Gha ttas, A stochastic Newton MCMC
|     |     | method | for large-scale |     | statistical | inverse | problems |     | w ith application | to seismic | inversion, |
| --- | --- | ------ | --------------- | --- | ----------- | ------- | -------- | --- | ----------------- | ---------- | ---------- |
SIAMJ.Sci.Comput.,34(2012),pp.A1460–A1487 .
[70] Y. M. Marzouk and H. N. Najm, Dimensionality r eduction and polynomial chaos ac-
|     |      | celeration    | of    | Bayesian  | inference       | in  | inverse     | problem  | s, J. Comput.  | Phys.,   | 228 (2009),      |
| --- | ---- | ------------- | ----- | --------- | --------------- | --- | ----------- | -------- | -------------- | -------- | ---------------- |
|     |      | pp.1862–1902. |       |           |                 |     |             |          |                |          |                  |
|     |      | X. Meng,      | M. A. | Saunders, | and             | M.  | W. Mahoney, |          |                |          |                  |
|     | [71] |               |       |           |                 |     |             |          |   LSRN: A      | parallel | iterative solver |
|     |      | for strongly  |       | over-or   | underdetermined |     | systems,    |          | SIAM   J. Sci. | Comput., | 36 (2014),       |
pp.C95–C118.

[72] M. Moakher and M. Zéraï, The Riemannian geometry of the space of positive-definite

|     |     | matrices | and | its application | to  | the regularization |     | of  | positive-definite | matrix-valued | data, |
| --- | --- | -------- | --- | --------------- | --- | ------------------ | --- | --- | ----------------- | ------------- | ----- |

J.Math.ImagingVis.,40(2011),pp.171–187.

[73] T. Moselhy and Y. Marzouk, Bayesian inference wit h optimal maps, J. Comput. Phys.,

231(2012),pp.7815–7850.
|     |      | J. B. Nagel | and | B. Sudret,Spectral |     |            |     | expansi ons |              |                  |     |
| --- | ---- | ----------- | --- | ------------------ | --- | ---------- | --- | ----------- | ------------ | ---------------- | --- |
|     | [74] |             |     |                    |     | likelihood |     |             | for Bayesian | inference,J.Com- |     |

put.Phys.,309(2016),pp.267–294.
D.P.O’Leary,Theblockconjugategradientalgorithm andrelatedmethods,LinearAlgebra
[75]
|     |     | Appl.,29(1980),pp.293–322. |     |     |     |     |     |     |     |     |     |
| --- | --- | -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[76] C. C. Paige, Computational variants of the Lanczos m ethod for the eigenproblem, IMA J.
|     |     | Appl.Math.,10(1972),pp.373–381. |     |     |     |     |     |     |     |     |     |
| --- | --- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[77] C.C.PaigeandM.A.Saunders,Towardsageneralized singularvaluedecomposition,SIAM
|     |     | J.Numer.Anal.,18(1981),pp.398–405. |     |     |     |     |     |     |     |     |     |
| --- | --- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[78] C. C. Paige and M. A. Saunders, LSQR: An algorit hm for sparse linear equations and
|     |     | sparse | least squares,ACMTrans.Math.Software,8 (1982),pp.43–71. |     |     |     |     |     |     |     |     |
| --- | --- | ------ | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
L.Pardo,StatisticalInferenceBasedonDivergenceMeasures,CRCPress,BocaRaton,FL,
|     | [79] |       |     |     |     |     |     |     |     |     |     |
| --- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |      | 2005. |     |     |     |     |     |     |     |     |     |
[80] A. Parker and C. Fox, Sampling Gaussian distributions in Krylov spaces with conjugate

gradients,SIAMJ.Sci.Comput.,34(2012),pp.B312–B334.

[81] X. Pennec, P. Fillard, and N. Ayache, A Riemannia n framework for tensor computing,

Int.J.Comput.Vis.,66(2006),pp.41–66.
Ghatta s,
[82] N. Petra, J. Martin, G. Stadler, and O. A computational framework for
P art
|     |     | infinite-dimensional |     | Bayesian |     | inverse | problems, |     | II: stochastic | Newton | MCMC |
| --- | --- | -------------------- | --- | -------- | --- | ------- | --------- | --- | -------------- | ------ | ---- |
problems, SIAM
|     |     | with application |     | to ice | sheet | flow inverse |     |     | J.  | Sci. Comput., | 36 (2014), |
| --- | --- | ---------------- | --- | ------ | ----- | ------------ | --- | --- | --- | ------------- | ---------- |

pp.A1525–A1555.
|     |      | A. Quarteroni | and | A. Valli, |           |     | Approximatio n |     |            |              |            |
| --- | ---- | ------------- | --- | --------- | --------- | --- | -------------- | --- | ---------- | ------------ | ---------- |
|     | [83] |               |     |           | Numerical |     |                |     | of Partial | Differential | Equations, |
SpringerSer.Comput.Math.23,SpringerScience& BusinessMedia,NewYork,2008.
[84] C. R. Rao,Information and the accuracy attainable in the estimation of statistical parame-
ters,Bull.CalcuttaMath.Soc.,37(1945),pp.81–89 .
[85] C. R. Rao,On the distance between two populations,Sa nkhya,9(1949),pp.246–248.
[86] C. R. Rao, Differential metrics in probability spaces, D ifferential Geom. Statist. Inference,
|     |      | 10(1987),pp.217–240.             |            |          |            |             |                                  |              |                  |                 |            |
| --- | ---- | -------------------------------- | ---------- | -------- | ---------- | ----------- | -------------------------------- | ------------ | ---------------- | --------------- | ---------- |
|     | [87] | Y. Saad,Iterative                |            | Methods  | for Sparse | Linear      | Systems,S IAM,Philadelphia,2003. |              |                  |                 |            |
|     |      | A. K. Saibaba,                   | J.         | Lee, and | P. K.      | Kitanidis,  |                                  |              |                  |                 |            |
|     | [88] |                                  |            |          |            |             |                                  | Randomized   |   algorithms     | for generalized | Her-       |
|     |      | mitian                           | eigenvalue | problems | with       | application |                                  | to computing |   Karhunen–Loève |                 | expansion, |
|     |      | Numer.LinearAlgebraAppl.,(2015). |            |          |            |             |                                  |              |                  |                 |            |
[89] A. H. Sameh and J. A. Wisniewski, A trace minimization algorithm for the generalized

|     |     | eigenvalue | problem,SIAMJ.Numer.Anal.,19(1982),pp.1243–1259. |     |     |     |     |     |     |     |     |
| --- | --- | ---------- | ------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- |

Copyright © by SIAM. Unauthorized reproduction of this article is prohibited.

S196 SPANTINI,CUI,WILLCOX,TENORIO,A NDMARZOUK
[90] C. Schillings and C. Schwab, Sparse, adaptive Smoly ak quadratures for Bayesian inverse
problems,InverseProblems,29(2013),065011.
[91] C. Schillings and C. Schwab, Scaling Limits in Com putational Bayesian Inversion, Re-
searchReport2014-26,ETHZürich,2014.
[92] M.K.SchneiderandA.S.Willsky,AKrylovsubspacemethodforcovarianceapproxima-
tion and simulation of random processes and fields, Multidimens. Syst. Signal Process.,
14(2003),pp.295–318.
[93] L.T.Skovgaard,ARiemanniangeometryofthemultivariatenormalmodel,Scand.J.Stat.,
11(1984),pp.211–223.
[94] S. T. Smith, Covariance, subspace, and intrinsic Cram ér-Rao bounds, IEEE Trans. Signal
Process.,53(2005),pp.1610–1630.
[95] A. Solonen, H. Haario, J. Hakkarainen, H. Auvin en, I. Amour, and T. Kauranne,
Variational ensemble Kalman filtering using limite d memory BFGS, Electron. Trans.
Numer.Anal.,39(2012),pp.271–285.
[96] S.Sommer,F.Lauze,S.Hauberg,andM.Nielsen,Ma nifoldvaluedstatistics,exactprinci-
palgeodesicanalysisandtheeffectoflinearapproxim ations,inProceedingsofComputer
Vision—ECCV2010,Springer,2010,pp.43–56.
[97] A. Spantini, A. Solonen, T. Cui, J. Martin, L. Te norio, and Y. Marzouk, Optimal
low-rankapproximationsofBayesianlinearinverse problems,SIAMJ.Sci.Comput.,37
(2015),pp.A2451–A2487.
[98] A. M. Stuart, Inverse problems: a Bayesian pers pective, Acta Numer., 19 (2010),
pp.451–559.
[99] C. F. Van Loan, Generalizing the singular value decomposition, SIAM J. Numer. Anal., 13
(1976),pp.76–83.
[100] A. T. A. Wood and G. Chan, Simulation of stationary Gaussian processes in [0,1]d, J.
Comput.Graph.Statist.,3(1994),pp.409–432.
[101] Y. Yue and P. L. Speckman, Nonstationary spatial G aussian Markov random fields, J.
Comput.Graph.Statist.,19(2010),pp.96–116.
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