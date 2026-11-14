|       |         |          | Policy |       | Learning | with Abstention |            |     |     |         |     |           |     |
| ----- | ------- | -------- | ------ | ----- | -------- | --------------- | ---------- | --- | --- | ------- | --- | --------- | --- |
| Ayush | Sawarni |          |        | Jikai | Jin      | Justin          | Whitehouse |     |     | Vasilis |     | Syrgkanis |     |
|       |         |          |        |       | Stanford | University      |            |     |     |         |     |           |     |
|       |         | Abstract |        |       |          | 1 INTRODUCTION  |            |     |     |         |     |           |     |
Policy learning algorithms are regularly Policy learning algorithms guide high-stakes decisions
|           |            |     |      |                 |     | in domains | like | personalized |     | medicine |     | and public | pol- |
| --------- | ---------- | --- | ---- | --------------- | --- | ---------- | ---- | ------------ | --- | -------- | --- | ---------- | ---- |
| leveraged | in domains |     | such | as personalized |     |            |      |              |     |          |     |            |      |
medicine and advertising to develop individ- icy by constructing individualized treatment rules
ualized treatment regimes. However, a criti- fromobservationaldata. Yet,acriticaldeficitofexist-
ingmethodsistheirfailuretoabstainwhenfacedwith
| cal deficit | of existing |     | algorithms | is  | that they |     |     |     |     |     |     |     |     |
| ----------- | ----------- | --- | ---------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
forceadecisionevenwhenpredictionsareun- high uncertainty. In safety-critical applications, forc-
|          |         |          |     |             |      | ing a decision |     | when | evidence | is weak | can | be  | harmful; |
| -------- | ------- | -------- | --- | ----------- | ---- | -------------- | --- | ---- | -------- | ------- | --- | --- | -------- |
| certain, | a risky | approach | in  | high-stakes | set- |                |     |      |          |         |     |     |          |
tings. Theabilitytoabstain,thatis,todefer the responsible action may be to defer to a human ex-
to a safe default or an expert, is crucial but pertoratrustedbaselinepolicy. Onewaytofacilitate
|         |            |     |               |     |         | this is through |     | allowing | learned |     | policies | to abstain | —   |
| ------- | ---------- | --- | ------------- | --- | ------- | --------------- | --- | -------- | ------- | --- | -------- | ---------- | --- |
| largely | unexplored | in  | this context. |     | To rem- |                 |     |          |         |     |          |            |     |
edy this, we introduce a framework for pol- that is, instead of just assigning a unit to treatment
|              |      |             |     |          |       | or control | (denoted | “1” | or  | “0” respectively), |     | they | can |
| ------------ | ---- | ----------- | --- | -------- | ----- | ---------- | -------- | --- | --- | ------------------ | --- | ---- | --- |
| icy learning | with | abstention, |     | in which | poli- |            |          |     |     |                    |     |      |     |
cies that choose not to assign a treatment to abstain by outputting a special symbol “∗”.
| some customers/patients |     |     | receive | a   | small, ad- |       |            |            |     |      |      |           |     |
| ----------------------- | --- | --- | ------- | --- | ---------- | ----- | ---------- | ---------- | --- | ---- | ---- | --------- | --- |
|                         |     |     |         |     |            | While | abstaining | algorithms |     | have | been | developed |     |
ditiverewardontopofthevalueofarandom
|        |            |     |           |         |      | in the   | classification |              | literature | (Bousquet |            | and | Zhivo- |
| ------ | ---------- | --- | --------- | ------- | ---- | -------- | -------------- | ------------ | ---------- | --------- | ---------- | --- | ------ |
| guess. | We propose | a   | two-stage | learner | that |          |                |              |            |           |            |     |        |
|        |            |     |           |         |      | tovskiy, | 2021),         | generalizing |            | these     | algorithms |     | to the |
first identifies a set of near-optimal policies setting of policy learning from observational data is
andthenconstructsanabstentionclassbased
|                  |            |                        |      |                   |       | a non-trivial                 |            | task. The  | primary | difficulty               |                    | is the      | coun-   |
| ---------------- | ---------- | ---------------------- | ---- | ----------------- | ----- | ----------------------------- | ---------- | ---------- | ------- | ------------------------ | ------------------ | ----------- | ------- |
| on disagreements |            | between                |      | the policies.     | We    |                               |            |            |         |                          |                    |             |         |
|                  |            |                        |      |                   |       | terfactualnatureoftheproblem: |            |            |         |                          | thelearneronlyever |             |         |
| establish        | fast       | O(1/n)-type            |      | regret guarantees |       |                               |            |            |         |                          |                    |             |         |
|                  |            |                        |      |                   |       | observes                      | an outcome |            | under   | treatment                |                    | or control  | for     |
| for the          | abstaining | policy                 | when | propensities      |       |                               |            |            |         |                          |                    |             |         |
|                  |            |                        |      |                   |       | anygivenunit,neverboth.       |            |            |         | Becauseofthis,thelearner |                    |             |         |
| are known,       | and        | show                   | how  | to extend         | these |                               |            |            |         |                          |                    |             |         |
|                  |            |                        |      |                   |       | must transform                |            | samples    | (either |                          | via inverse        |             | propen- |
| guarantees       | to         | the unknown-propensity |      |                   | case  |                               |            |            |         |                          |                    |             |         |
|                  |            |                        |      |                   |       | sity weighting                |            | or through | a       | doubly-robust            |                    | correction) |         |
| via a doubly     |            | robust                 | (DR) | objective.        | Fur-  |                               |            |            |         |                          |                    |             |         |
into“pseudo-outcomes”—quantitiesrepresentingthe
| thermore,      | we  | demonstrate    |     | that our  | absten- |               |           |     |             |     |         |           |     |
| -------------- | --- | -------------- | --- | --------- | ------- | ------------- | --------- | --- | ----------- | --- | ------- | --------- | --- |
|                |     |                |     |           |         | unit-specific | contrasts |     | in outcomes |     | between | treatment |     |
| tion framework |     | is a versatile |     | tool with | direct  |               |           |     |             |     |         |           |     |
and control.
| applications      | to  | several              | other | core | problems |         |       |            |     |           |             |     |      |
| ----------------- | --- | -------------------- | ----- | ---- | -------- | ------- | ----- | ---------- | --- | --------- | ----------- | --- | ---- |
|                   |     |                      |       |      |          | In this | work, | we present | a   | framework | formalizing |     | pol- |
| inpolicylearning. |     | Weuseouralgorithmasa |       |      |          |         |       |            |     |           |             |     |      |
black box to obtain improved guarantees un- icylearningwithabstention. Thegoalofthelearneris
|            |            |     |         |     |        | to use observational |     |     | data Z | = (X,D,Y) |     | consisting | of  |
| ---------- | ---------- | --- | ------- | --- | ------ | -------------------- | --- | --- | ------ | --------- | --- | ---------- | --- |
| der margin | conditions |     | without | the | common |                      |     |     |        |           |     |            |     |
realizability assumption. We also show that covariates X ∈X, treatment D ∈{0,1}, and outcome
abstention provides a natural connection to Y ∈ R to learn a high reward abstaining treatment
|                       |     |     |        |        |           | policy π | : X | → {0,1,∗}. | Here, | π   | is assumed |     | to exist |
| --------------------- | --- | --- | ------ | ------ | --------- | -------- | --- | ---------- | ----- | --- | ---------- | --- | -------- |
| both distributionally |     |     | robust | policy | learning, |          |     |            |       |     |            |     |          |
where it acts as a hedge against small data in some pre-defined policy class Π that implicitly en-
|         |          |        |              |     |       | codes constraints |     | of the | problem |     | (e.g. Π | is the | class of |
| ------- | -------- | ------ | ------------ | --- | ----- | ----------------- | --- | ------ | ------- | --- | ------- | ------ | -------- |
| shifts, | and safe | policy | improvement, |     | where |                   |     |        |         |     |         |        |          |
the goal is to improve upon a baseline policy all depth 3 decision trees, thus enforcing explainabil-
with high probability. ity). Our per-section contributions are as follows:
Proceedings of the 29thInternational Conference on Arti- 1. In Section 3, we formalize the problem of policy
ficial Intelligence and Statistics (AISTATS) 2026, Tangier, learning with abstention. We introduce a form
| Morocco. PMLR: | Volume | 300. | Copyright |     | 2026 by the au- |     |        |               |     |         |       |            |     |
| -------------- | ------ | ---- | --------- | --- | --------------- | --- | ------ | ------------- | --- | ------- | ----- | ---------- | --- |
|                |        |      |           |     |                 | of  | “safe” | or abstaining |     | regret, | which | incentives |     |
thor(s).
|     |     |     |     |     |     | abstention |     | in regions | of  | uncertainty |     | by offering | a   |
| --- | --- | --- | --- | --- | --- | ---------- | --- | ---------- | --- | ----------- | --- | ----------- | --- |

Policy Learning with Abstention
small, additive reward p on top of the value of a Policy Learning. Our work builds off of the litera-
random guess. ture on policy learning, particularly works on welfare
maximization/regretminimization(AtheyandWager,
2. Also in Section 3, we introduce our primary al-
2021;HiranoandPorter,2009;KitagawaandTetenov,
gorithm for policy learning with abstention (Al-
2018; Manski, 2004). Also related to our work is the
gorithm 1). Our algorithm first de-biases obser-
literature of safe policy improvement, which aims to
vations via inverse propensity weighting (IPW)
produceapolicythat, withhigh-probability, improves
when propensities are known (Section 3.1), or
over some baseline “safe” policy. Existing approaches
by performing a doubly-robust correction when
include using hypothesis testing to select between the
propensitiesareunknown(Section3.2). Weprove
baseline and learned policy (Thomas et al., 2015; Cho
the algorithm obtains fast O(1/n) high probabil-
et al., 2025), bootstrap the baseline policy with a
ity regret rates under the safe/abstaining regret,
√ learned policy in regions of low confidence (Laroche
and in the worst-case obtains O(1/ n) standard
et al., 2019; Sim˜ao et al., 2019), and directly mini-
regret, matching rates due to Athey and Wager
mizing “negative regret” (Ghavamzadeh et al., 2016).
(2021).
Our work provides new perspective onto safe pol-
3. In Section 4.2, we discuss applications of Algo- icy improvement, showing how abstaining algorithms
rithm 1 to a variety of practically-relevant policy can naturally be used to construct improved poli-
learning problems. This includes the problem of cies. Other complementary areas that are not directly
policy learning without standard margin assump- considered in the work are policy evaluation (Dud´ık
tions(Theorems4.1and4.2),safe-policyimprove- et al., 2011; Karampatziakis et al., 2021), offline rein-
ment (Algorithm 3), and learning under distribu- forcement learning (Moodie et al., 2007, 2012; Mur-
tion shift (Proposition 4.3). phy, 2003), policy learning under partial identifica-
tion (Kallus and Zhou, 2018), and inference on val-
In addition to the above, we also conduct simulations ues of optimal treatment policies (Luedtke and Van
tocompareoursafepolicyimprovementalgorithm(Al- Der Laan, 2016; Chen et al., 2023; Whitehouse et al.,
gorithm 3) to relevant benchmarks (Thomas et al., 2025).
2015). Insum,ourworkillustratesthepracticalityand
importance of studying policy learning with absten-
2 NOTATION AND
tion, and further provides insight into how abstention
PRELIMINARIES
can impact other areas of policy learning as well.
Related work on abstention. Classification with We assume the learner observes i.i.d. draws Z =
abstention/arejectoptiontracesbacktoChow(1970), (X,D,Y) with covariates X ∈ X, realized action
who characterize the optimal error–reject trade-off, D ∈ {0,1}, and outcome Y ∈ [0,1]. Let (Y(1),Y(0))
prescribing abstention whenever the posterior risk of denote potential outcomes, and write
mis-classification exceeds the reject cost. Herbei and
Wegkamp (2006) consider classification with a reject g o
(d,x):=E(cid:2)
Y(d)|X =x
(cid:3)
,
option in a statistical learning setting, and Bartlett τ (x):=g (1,x)−g (0,x),
o o o
and Wegkamp (2008) introduce a convex “reject-
hinge” loss to make abstention trainable in large-scale as respectively the expected outcome mapping and
settings. Other researchers have developed abstaining conditional average treatment effect (CATE). We de-
classification algorithms for SVMs (Grandvalet et al., note the propensity score by p (x):=P(D=1|X=x).
o
2009), multiclass classification (Ramaswamy et al., We assume the following of the data generating pro-
2015), boosting (Cortes et al., 2016), online learning cess.
(Cortes et al., 2018; Pasteris et al., 2024; Neu and
Assumption 2.1 (Data-generating process.). We as-
Zhivotovskiy, 2020; van der Hoeven et al., 2022), and
sume the following conditions hold throughout:
even deep learning settings (Geifman and El-Yaniv,
2017; Geifman and El-Yaniv, 2019). Madras et al.
(i) Unconfoundedness: (Y(1),Y(0))⊥D |X.
(2018) study a setting where the prediction of an ab-
staining algorithm is replaced by a downstream ex-
(ii) Strict overlap: p (x) ∈ [κ,1−κ] for some known
pert, but don’t provide regret/excess risk guarantees. o
κ∈(0,1].
MostcloselyrelatedtothispaperistheworkofBous- 2
quet and Zhivotovskiy (2021), who develop an empir-
ical risk minimization-based algorithm for abstention We let gˆ,pˆ,τˆ denote generic estimates of g o ,p o ,τ o , re-
thatenablesfastO(1/n)riskminimizationrateswith- spectively. For q ≥ 1 and a distribution P X on X,
out standard margin/realizability assumptions. define ∥f∥ :=
(cid:0)E |f(X)|q(cid:1)1/q
.
PX,q PX

Sawarni, Jin, Whitehouse, Syrgkanis
Policies. A policy π : X → {0,1} prescribes a bi- 3 POLICY LEARNING WITH
nary treatment to a unit with covariates X. Let Π ABSTENTION
denote a class of feasible treatment policies. We as-
sume Π has bounded complexity, controlled through Wenowpresentourframeworkforpolicylearningwith
the VC dimension (Vapnik, 2013). abstention. In this framework, the learner can choose
Assumption 2.2 (Policy classcomplexity). The pol- to defer on recommending a treatment to any unit
icy class Π has finite VC dimension d<∞. based on their observed covariates X. For instance,
thelearnermaynotwanttoprescribetreatmentwhen
The in-class optimal policy is π∗ ∈ argmax V(π), the estimated CATE for a unit is small. When the
π∈Π
where V(π) := E [Y(π(X))] denotes the ex- learner abstains, they receive a small, additive reward
PX
pected welfare/reward under policy π. We also over the value of a random guess.
consider the Bayes policy, which maximizes value
More formally, an abstaining policy is a mapping π :
over all measurable binary policies: πB(x) :=
argmax E(cid:2) Y(d)|X =x (cid:3) = 1{τ (x)≥0}. X →{0,1,∗}, where π(X)=∗ denotes the deferral of
d∈{0,1} o treatment decision. When the learner abstains, they
receivereward Y(1)+Y(0)+p,wherep≥0issomefixed
Policy value. For binary policies, we can rewrite 2
bonus. Wedefinetheexpectedrewardmappingunder
the policy value E [Y(π(X))] as
PX abstention as
V(π):=E (cid:104) π(X)Y(1)+ (cid:0) 1−π(X) (cid:1) Y(0) (cid:105) g (∗,x):=E (cid:104) Y(1)+Y(0) +p (cid:12) (cid:12)X =x (cid:105) .
o 2 (cid:12)
(cid:104) (cid:105)
=E π(X) YD +(1−π(X))Y(1−D) . Likewise, we define the expected reward/welfare
po(X) 1−po(X)
V(p)(π) of an abstaining policy with bonus p (and its
Likewise, we define the conditional value for policy π empirical analogue V n (p)(π)) as
at realized covariates x as V(p)(π):=E (cid:104) 1{π(X)̸=∗}v(π,X) + 1{π(X)=∗}go(∗,X) (cid:105) ,
v(π,x):=E (cid:104) π(X)Y(1)+ (cid:0) 1−π(X) (cid:1) Y(0) (cid:12) (cid:12) (cid:12) X =x (cid:105) V n (p)(π):=E n (cid:104) π(X) po Y ( D X) +(cid:0)1−π(X)(cid:1) 1 Y − ( p 1 o − ( D X ) )
=π(x)g o (1,x)+ (cid:0) 1−π(x) (cid:1) g o (0,x). (1) +1{π(X)=∗} (cid:16) 2p Y o( D X) + 2( Y 1− (1 p − o( D X ) )) +p (cid:17)(cid:105) .
Let E denote the expectation with respect to the Note that we have V(p)(π) = V(π) and V n (p)(π) =
n
V (π) for any policy π that does not abstain.
empirical sample distribution. We define the inverse n
propensity weighted (IPW) analogue of Equation (1) The goal of the learner is to use either experimen-
as tal(Section3.1)orobservational(Section3.2)datato
V (π) := E (cid:104) π(X) YD + (cid:0) 1−π(X) (cid:1) Y(1−D) (cid:105) . learnanabstainingpolicywithsmallabstainingregret,
n n po(X) 1−po(X) which is defined with respect to a binary policy class
Π as
Reg(p)(π):=V(π∗)−V(p)(π), (2)
Additionally, we define the normalized IPW contribu- n
tion for a policy π at an observation z =(x,d,y): where again π∗ is the in-class optimal policy and π is
somepotentiallyabstainingpolicy. Wedefinetheclas-
(cid:18)
f π (x,d,y):=κ π(x) p o y ( d x) s is ic c a o l n r s e t g r r a e i t ne ju d s t t o a r s e R tu e r g n n in (π g ) a := po R li e c g y ( n 0 π (cid:101) )( t π h ) a . t T a h li e gn le s a w rn it e h r
(cid:19)
+ (cid:0) 1−π(x) (cid:1) y(1−d) . some π ∈Π when it does not abstain, i.e. π (cid:101) (x)=π(x)
1−p o (x) when π (cid:101) (x)̸=∗.
Thisquantityistheper-sampletermwhoseaveragere- 3.1 Known Propensities
covers the policy value up to the factor κ; the extra κ
factor ensures the function is uniformly bounded. We Wefirstdescribeanalgorithmforlearninganabstain-
use f(z) and f(x,d,y) interchangeably. By Y ∈ [0,1] ing policy when the treatment assignment mechanism
andp (X)∈[κ,1−κ], wehavef (Z)∈[0,1]a.s., and (i.e. propensity) for the data is known. Our algorithm
o π
E(cid:2)
f (Z)
(cid:3)
= κV(π). As a notational shorthand, write (Algorithm 1) works by first computing an empirical
π
E[f ] and E [f ] for E[f (Z)] and E [f (Z)], respec- welfare maximizer π from Π using half of the data
π n π π n π (cid:98)
tively. Weusethisnotationthroughout. Inparticular, (where welfare is determined with respect to the IPW
whenwewriteE |f −f |,wemeantheempiricalav- empiricalvalue,V ). Then,itcomputesasetof“near-
n πˆ π n
erage of pointwise differences between the normalized optimal” policies whose empirical welfare is close to
IPW scores: 1 (cid:80)n |f (x ,d ,y )−f (x ,d ,y )|. that of the empirical risk minimizer, modifying these
n i=1 πˆ i i i π i i i

|     |     |     |     |     |     | Policy | Learning | with Abstention |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | -------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
policies to abstain precisely when they disagree π. Fi- Algorithm 1 Policy Learning with Abstention
(cid:98)
| nally, the | algorithm |     | returns | the | empirical | abstaining |     |           |     |            |     |                            |     |     |     |
| ---------- | --------- | --- | ------- | --- | --------- | ---------- | --- | --------- | --- | ---------- | --- | -------------------------- | --- | --- | --- |
|            |           |     |         |     |           |            |     | 1: Input: |     | Samples{(X | ,D  | ,Y )}n ,policyclassΠ,over- |     |     |     |
|            |           |     |         |     |           |            |     |           |     |            | i   | i i i=1                    |     |     |     |
welfare maximizer in this restricted set of policies on lap κ, confidence δ ∈ (0,1), bonus p, VC dimension d
(cid:113)
| the second | half      | of          | the data. | The       | following       |          | theorem |           |           | dlogn | 1           |          |      |         |      |
| ---------- | --------- | ----------- | --------- | --------- | --------------- | -------- | ------- | --------- | --------- | ----- | ----------- | -------- | ---- | ------- | ---- |
|            |           |             |           |           |                 |          |         | Set       | α←        | d     | +log δ .    |          |      |         |      |
| shows that | Algorithm |             | 1 obtains |           | fast abstaining |          | regret  |           |           | n     |             |          |      |         |      |
|            |           |             |           |           |                 |          |         | 2: Split: | Partition |       | the samples | into two | sets | of size | n/2: |
| rates, per | the       | formulation |           | of regret | in              | Equation | (2).    | D         | ,D .      |       |             |          |      |         |      |
1 2
|         |      |     |     |       |            |       |     | 3: EWM: |     | π=argmax | V   | (π) (computed |     | on D ). |     |
| ------- | ---- | --- | --- | ----- | ---------- | ----- | --- | ------- | --- | -------- | --- | ------------- | --- | ------- | --- |
| Theorem | 3.1. | Fix | p > | 0 and | δ ∈ (0,1). | Under | As- |         |     | (cid:98) | n   |               |     | 1       |     |
π∈Π
sumption2.1andAssumption2.2andtheconstruction
|              |           |         |             |           |          |          |        | 4: Select    |                    | Near-optimal    | policies:     |                 |                 |                   |     |
| ------------ | --------- | ------- | ----------- | --------- | -------- | -------- | ------ | ------------ | ------------------ | --------------- | ------------- | --------------- | --------------- | ----------------- | --- |
| in Algorithm |           | 1, with | probability |           | at least | 1−δ,     |        | 5: Π(cid:98) | ←{π∈Π:             |                 |               |                 |                 |                   |     |
|              |           |         |             |           |          |          |        |              |                    |                 | (cid:16)      |                 |                 | (cid:17)(cid:111) |     |
|              |           |         |             |           |          |          |        |              |                    |                 | c             | α2+α (cid:112)E |                 |                   |     |
|              |           |         |             |           |          |          |        | 6:           | V n (π)−V (cid:98) | n (π)≤          |               | n               | |f π(cid:98) −f | π |               | .   |
|              |           |         |             |           | d        | logn     | + log1 |              |                    |                 | κ             |                 |                 |                   |     |
| Reg( p)(π    | ):=V(π∗)  |         | V(p)(π      |           | ≲        | d        | δ.     |              |                    |                 |               |                 |                 |                   |     |
|              |           |         | −           |           | )        |          |        | 7: Abstent   |                    | ion projection: |               | For each        | π∈Π(cid:98),    | define            |     |
| n            | (cid:101) |         |             | (cid:101) |          | p nκ2    |        |              |                    | (cid:40)        |               |                 |                 |                   |     |
|              |           |         |             |           |          |          |        |              |                    | π(X),           | if π(X)=π(X), |                 |                 |                   |     |
|              |           |         |             |           |          |          |        | 8: π′(X)=    |                    |                 |               | (cid:98)        |                 |                   |     |
|              |           |         |             |           |          |          |        |              |                    | ∗,              | otherwise,    |                 |                 |                   |     |
| More details |           | and the | full        | proof     | are      | provided | in Ap- |              |                    |                 |               |                 |                 |                   |     |
←{π′
|        |          |     |     |     |     |     |     | 9: Π(cid:101) |     | :π∈Π(cid:98)}.   |     |           |        |         |     |
| ------ | -------- | --- | --- | --- | --- | --- | --- | ------------- | --- | ---------------- | --- | --------- | ------ | ------- | --- |
| pendix | Appendix | A.  |     |     |     |     |     |               |     |                  |     |           |        |         |     |
|        |          |     |     |     |     |     |     | 10: EWM       |     | with abstention: |     | π ∈       | argmax | V(p)(π) |     |
|        |          |     |     |     |     |     |     |               |     |                  |     | (cid:101) |        | n       |     |
Remark 3.2. Theorem 3.1 analyzes policy learning π∈Π(cid:101)
with an abstention bonus and establishes an O(1/n) (evaluate V(p) on D ).
|           |      |             |     |     |          |         |     |            |     | n   | 2   |     |     |     |     |
| --------- | ---- | ----------- | --- | --- | -------- | ------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- |
| fast rate | when | performance |     | is  | measured | against | the | 11: Return |     | π . |     |     |     |     |     |
(cid:101)
| best binary | policy |            | in the | class.     | This | benchmark   | is     |     |     |     |     |     |     |     |     |
| ----------- | ------ | ---------- | ------ | ---------- | ---- | ----------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
| standard    | in the | abstention |        | literature |      | (see, e.g., | (Bous- |     |     |     |     |     |     |     |     |
ofusingouralgorithmoverjustempiricalwelfaremax-
| quet and | Zhivotovskiy, |     | 2021,     | Section    |     | 1.2)). In | Section |           |      |            |     |             |          |        |     |
| -------- | ------------- | --- | --------- | ---------- | --- | --------- | ------- | --------- | ---- | ---------- | --- | ----------- | -------- | ------ | --- |
|          |               |     |           |            |     |           |         | imization | even | in setting |     | without the | additive | bonus. |     |
| 4.3, we  | will discuss  |     | a natural | connection |     | between   | this    |           |      |            |     |             |          |        |     |
regret bound and distributional robustness. We prove this result in Appendix A.
|        |         |      |           |     |     |            |      | Proposition |        | 3.3 (ERMbenchmarkatp=0). |     |           |       | Let        | π   |
| ------ | ------- | ---- | --------- | --- | --- | ---------- | ---- | ----------- | ------ | ------------------------ | --- | --------- | ----- | ---------- | --- |
| We now | provide | some | intuition |     | for | the proof. | Typ- |             |        |                          |     |           |       |            | p   |
|        |         |      |           |     |     |            |      | be the      | output | of Algorithm             |     | 1 for any | fixed | p ∈ (0,1). |     |
ically, to obtain fast regret rates for policy learning, V0(·).
|            |       |       |        |        |       |      |           | Consider | its         | value    | under | p=0, denoted |     | Then, |     |
| ---------- | ----- | ----- | ------ | ------ | ----- | ---- | --------- | -------- | ----------- | -------- | ----- | ------------ | --- | ----- | --- |
| there must | exist | a     | margin | on the | CATE, | i.e. | the exis- |          |             |          |       |              |     |       |     |
|            |       |       |        |        |       |      |           | with     | probability | at least | 1−δ,  |              |     |       |     |
| tence of   | some  | value | h>0    | such   | that  |      |           |          |             |          |       |              |     |       |     |
(cid:115)
|     |     |      |            |     |     |     |     |     |               |     |     | 1   | d logn | + log1 |     |
| --- | --- | ---- | ---------- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | ------ | ------ | --- |
|     |     | P(|τ | (X)|≥h)=1. |     |     |     | (3) |     | ):=V(π∗)−V0(π |     |     | )≲  |        |        |     |
|     |     |      | o          |     |     |     |     | Reg | (π            |     |     |     |        | d      | δ.  |
|     |     |      |            |     |     |     |     |     | n p           |     |     | p κ |        | n      |     |
Theabstentionbonuspcanbeviewedasa“synthetic”
| margin | — if | the learner |     | abstains | when | |τ (X)| | < p, |     |       |             |             |          |     |     |     |
| ------ | ---- | ----------- | --- | -------- | ---- | ------- | ---- | --- | ----- | ----------- | ----------- | -------- | --- | --- | --- |
|        |      |             |     |          |      | o       |      | The | proof | is provided | in Appendix | Appendix |     | A.  |     |
theyautomaticallyaccumulatehigherrewardthanany Remark 3.4. Proposition 3.3 holds for the output of
| binary  | treatment | assignment  |     | policy. |      | Likewise, | when     |            |     |            |       |              |           |      |       |
| ------- | --------- | ----------- | --- | ------- | ---- | --------- | -------- | ---------- | --- | ---------- | ----- | ------------ | --------- | ---- | ----- |
|         |           |             |     |         |      |           |          | Algorithm  |     | 1 run with | any   | fixed bonus  | p         | > 0. | This  |
| |τ (X)| | ≥ p,      | the learner |     | will be | more | certain   | in their |            |     |            |       |              |           |      |       |
| o       |           |             |     |         |      |           |          | is because |     | the first  | stage | of Algorithm | 1 selects |      | a set |
√
| decisions, | and     | hence      | unlikely | to         | abstain. | While   | this     |                 |         |           |      |           |              |               |      |
| ---------- | ------- | ---------- | -------- | ---------- | -------- | ------- | -------- | --------------- | ------- | --------- | ---- | --------- | ------------ | ------------- | ---- |
|            |         |            |          |            |          |         |          | of near-optimal |         | policies, |      | each with | regret       | O(cid:101)(1/ | n).  |
| intuition  | is just | heuristic, |          | we provide |          | a fully | rigorous |                 |         |           |      |           |              |               |      |
|            |         |            |          |            |          |         |          | For             | any two | policies  | π ,π | in this   | near-optimal |               | set, |
|            |         |            |          |            |          |         |          |                 |         |           | 1    | 2         |              |               |      |
proof in Appendix A. One important thing to note is the abstaining policy π′ that follows them where they
| that, in | Algorithm |     | 1, we | never | actually | need | to esti- |       |     |          |          |              |     |          |     |
| -------- | --------- | --- | ----- | ----- | -------- | ---- | -------- | ----- | --- | -------- | -------- | ------------ | --- | -------- | --- |
|          |           |     |       |       |          |      |          | agree | and | abstains | on their | disagreement |     | set has, | at  |
matetheCATE.Thisisofparticularimportancewhen
|          |           |     |          |             |             |          |          | bonus          | p =   | 0, value | V0(π′)        | = 1(V(π | ) +     | V(π    | )) on |
| -------- | --------- | --- | -------- | ----------- | ----------- | -------- | -------- | -------------- | ----- | -------- | ------------- | ------- | ------- | ------ | ----- |
|          |           |     |          |             |             |          |          |                |       |          |               | 2       | 1       | 2      |       |
| the CATE | may       | be  | a highly | complicated |             | function | and      |                |       |          |               | π′      |         |        |       |
|          |           |     |          |             |             |          |          | the abstention | √     | region.  | Thus          | also    | remains | w      | ithin |
| is thus  | difficult | to  | capture  | using       | statistical |          | learning |                |       |          |               |         |         |        |       |
|          |           |     |          |             |             |          |          | O(cid:101)(1/  | n) of | V(π∗),   | independently | of      | the     | choice | of p  |
methods.
|     |     |     |     |     |     |     |     | used | during | the second | stage. | In particular, |     | a larger | p   |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | ------ | ---------- | ------ | -------------- | --- | -------- | --- |
When the additive bonus is p = 0, our algorithm can may produce policies that abstain more but this does
√
no longer be expected to obtain fast O(1/n) rates. not degrade the worst-case O(1/ n) classical regret
guarantee.
| The following |     | proposition |     | shows | that, | in this | undis- |     |     |     |     |     |     |     |     |
| ------------- | --- | ----------- | --- | ----- | ----- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
√
| counted | setting, | Algorithm |     | 1   | still obtains |     | O(1/ n) |     |     |     |     |     |     |     |     |
| ------- | -------- | --------- | --- | --- | ------------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
regret rates outlined, which are known to be gener- 3.2 Unknown Propensities: Doubly Robust
| ally unimprovable |     |     | without | margin | or  | realizability | as- |     |     |     |     |     |     |     |     |
| ----------------- | --- | --- | ------- | ------ | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Learner
| sumption | (Athey | and | Wager, |     | 2021). | In this | setting, |     |     |     |     |     |     |     |     |
| -------- | ------ | --- | ------ | --- | ------ | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
we can convert an abstaining policy into a binary one In observational settings, where either the treatment
by having it assign a treatment uniformly at random policy is unknown or choice of treatment is endoge-
in the set {0,1}. The following proposition provides nous, we can no longer directly run Algorithm 1. One
this slower regret rate, showing there is no added risk might think to salvage the algorithm by replacing the

Sawarni, Jin, Whitehouse, Syrgkanis
propensity p (X) in the definition of V with an ML where Err is a known upper bound on the product
o n DR
estimate p(X). However, unless p converges to p in error given by:
(cid:98) (cid:98) o
probabilityatfast,parametricrates1,Algorithm1will
(cid:34) 1 (cid:35)1/2
exhibitsub-optimalregret. Instead,onemustleverage E (pˆ(X)−p (X))2(cid:88) (gˆ(d,X)−g (d,X))2 .
o o
more sophisticated methods to still enable low-regret d=0
learning.
See Appendix Appendix B for the full proof and sup-
Taking inspiration from the literature on semipara- porting lemmas.
metric estimation (Chernozhukov et al., 2018; Bang
The above theorem yields a bound on regret that has
and Robins, 2005; Foster and Syrgkanis, 2023; Athey
twoterms—onequicklydecayingtermfollowedbyan-
and Wager, 2021), we introduce a doubly-robust ana-
other, random term whose decay is non-obvious. We
logue of Algorithm 1 that furnishes fast regret rates
now discuss conditions under which this second term
even when the propensity is unknown. Our algorithm
is negligible. Note that one can obtain (via Cauchy-
uses ML estimates g,p of the regression g (d,x) and
(cid:98) (cid:98) o
Schwarz) the following upper bound on the product
propensity p (x) to “de-bias” observed outcomes Y
o
error in terms of individual error rates in nuisance
intomorerobustpseudo-outcomes. Thesenuisancees-
functions,
timates are assumed to be independent of the sample.
In more detail, we define (cid:13) (cid:13) (cid:88) (cid:13) (cid:13)
(cid:13)pˆ−p(cid:13) PX,4 (cid:13) gˆ(d,·)−g o (d,·)(cid:13) PX,4
d∈{0,1}
φ(x,d,y):=g(d,x) Thus, for the second term in Theorem 3.5 to be negli-
(cid:98) (cid:98) √
(cid:18) (cid:19) gible, we need Err ≤ c / n with high probability,
d·D (1−d)(1−D) DR δ
+ + (y−g(d,x))
p(x) 1−p(x) (cid:98) which will occur if
(cid:98) (cid:98)
(cid:110)
This quantity is known as pseudo-outcomes because max ∥pˆ−p∥ PX,4 , ∥gˆ(0,·)−g o (0,·)∥ PX,4 ,
when g = g and p = p , one can check that
(cid:98) o (cid:98) o (cid:111)
E[φ(X,d,Y) | X] = E[Y(d) | X]. With pseudo- ∥gˆ(1,·)−g (1,·)∥ ≲n−1/4
out
(cid:98)
comes, we can then define the doubly-robust ab-
o PX,4
staining welfare/value on the sample, V(p) , via with probability at least 1 − δ. In particular, this
n,DR
can be accomplished under a variety of learnability
(cid:104) (cid:110)
V(p) :=E 1 π(X)φ(X,1,Y) assumptions (finite VC-dimension, learnability by
n,DR n π(X)̸=∗ (cid:98)
trees, etc.)
(cid:111)
+(1−π(X))φ(X,0,Y)
(cid:98)
(cid:16) (cid:17)(cid:105) Remark 3.6. In the statement of Theorem 3.5, we as-
+ 1 φˆ(X,1,Y)+φˆ(X,0,Y) +p
π(X)=∗ 2 sumethatthenuisanceestimatesg andpareindepen-
(cid:98) (cid:98)
When p = 0, we arrive at the non-abstaining sample dent of the sample. In practice, this could be accom-
welfare V := V(p) . To obtain a doubly-robust plishedbyactuallyperformingathree-foldsplitofthe
n,DR n,DR
data, reserving the third fold for nuisance estimation
analogue of Algorithm 1, use an expanded α 2 and
andusingthefirsttwofoldsasoutlinedinAlgorithm1.
simply replace every occurrence of V , V(p) by V
n n n,DR Another more sophisticated approach would be to use
andV(p) , respectively. SeeAlgorithm4inAppendix
n,DR D 2 toproducenuisanceestimatesg (cid:98)1 ,p (cid:98)1 touseindefin-
B.
ingV (whichisdefinedintermsofsamplesinD ),
n,DR 1
We now state the main theorem of this subsection. and analogously use D 1 to build estimates g (cid:98)2 ,p (cid:98)2 used
in definition V(p) .
Theorem 3.5. For any p > 0, suppose Algorithm 1 n,DR
is run with V(p) ,V in place of V(p),V and ex-
n,DR n,DR n n
panded α. Further, suppose Assumptions 2.1 and 2.2 4 APPLICATIONS
hold and that the learner is given nuisance estimates
g,p that are independent of the sample. Then, for any Intheprevioussection,weestablishedaformalframe-
(cid:98) (cid:98)
δ ∈(0,1), with probability at least 1−δ, work for performing policy learning with abstention.
We now explore connections between our results in
Reg(p)(π)≲
dlogn
d
+log1
δ +
Err2
DR, Section 3 (in particular, Algorithm 1) and other as-
n (cid:101) pnκ2 pκ2 pects of policy learning. This includes developing
(non-abstaining) algorithms for policy learning with-
1In particular, one would need ∥p − p∥ =
o (cid:98) PX,2 out standard margin assumptions, safely improving
OP(n−1/2)
2We may simply increase the constant in Step 5 of Al- policiesrelativesomebaselinetreatmentstrategy, and
gorithm 4; when the nuisance product error is o (n−1/2), relating abstaining value/welfare V(p) to policy learn-
p
this yields the same rate as Theorem 3.1. ing in the presence of distribution shift.

Policy Learning with Abstention
4.1 Fast Learning Rates Without Standard Algorithm 2 PolicyLearningunderMarginAssump-
Margin Assumptions tion
1: Input: Samples {(X ,D ,Y )}n , policy class Π,
In policy learning, fast regret rates are some- i i i i=1
overlap κ, margin h > 0, confidence δ, Mode∈
times achievable when the CATE is deterministically
{FiniteD,CATE-Oracle}.
bounded away from zero, as outlined in the margin
2: Split: Partitionthesampleintothreeequalparts:
condition of Equation (3). In particular, prior works
D ,D ,D (sizes n/3).
have shown that O(n−1) rates are possible in the real- 1 2 3
3: Abstention stage: OnD ∪D ,runAlgorithm1
izable setting, where the Bayes-optimal policy πB lies 1 2
with bonus p=h/2 to obtain a policy π that may
(cid:101)
in the class Π (Kitagawa and Tetenov, 2018; Luedtke
abstain. Let X ⊆X be the covariate set where
rem
and Chambaz, 2020). However, it is generally impos-
π abstains.
(cid:101)
sible to know if a policy class Π (say, all depth 3 de-
4: if Mode=FiniteD then
cision trees) contains the optimal treatment policy in
5: Refine on X (finite D): OnD ,runEWM
rem 3
advance. Thus, one should aim to obtain fast regret
over all the policies on X .
rem
rates in agnostic settings, where Π may not contain 6: ϕ←argmaxE [v(π,X)|X ∈X ].
n rem
the optimal treatment strategy.
7: else if Mode=CATE-Oracle then
In the classification literature, recent works achieve 8: Refine on X rem (CATE oracle): On D 3 , es-
fastlearningratesinagnosticsettings(Ben-Davidand timate τ (cid:98) on X rem and set ϕ(x) ← 1{τ (cid:98) (x)>0}
Urner,2014;BousquetandZhivotovskiy,2021). These for x∈X rem .
workseschewtherealizabilityassumption,insteadim- 9: end if
(cid:40)
posing a finite combinatorial diameter on the policy 10: Define: π (x)= π (cid:101) (x), x∈/ X rem ,
final
class. Inwords, aclassofpoliciesΠwhichboundsthe ϕ(x), x∈X
rem
maximal number of points of disagreement between 11: Output: π .
final
any two policies in the class. More formally, the com-
binatorial diameter is defined by
Theorem 4.2. Assume the margin condition
(cid:88) P(|τ (X)|≥h)=1 and that Assumptions 2.1 and 2.2
D := max 1{π (x)̸=π (x)}. o
π1,π2∈Π
x∈X
1 2 h
co
o
n
ld
d
.
it
F
io
u
n
rt
w
he
it
r
h
,
e
su
xp
p
o
p
n
os
e
e
nt
τ (cid:98)
β
sa
>
tis
0
fi
a
e
n
s
d
th
le
e
t
r
π
eg
B
re
b
s
e
si
t
o
h
n
e
-
B
or
a
a
y
c
e
le
s
NotethatDmaybeinfiniteevenforclasseswithfinite optimal policy. Then the output π final of Algorithm 2
VC dimension. satisfies
Weproveananalogousresultforpolicylearning(Algo- V(π∗)−V(π )≲Reg +Reg +Reg
final 1 2 3
rithm4.1)undertheassumptionofafinitecombinato-
where,
rial diameter. Further, we consider settings where the
policyclassdoesnothaveafinitecombinatorialdiam-
eter but instead we have access to a CATE estimation
dlogn + log1
oracle(Algorithm4.2). TheproofsaredeferredtoAp- Reg ≲n−1 d δ,
pendix C. We start by stating our main theorem for 1 κ2h
agnostic policy learning under an assumption of finite c (cid:0) V(πB(X))−V(π∗(X) (cid:1)1−2β
Reg ≲n−2β δ ,
combinatorial dimension. 2 h2−2β
T P 2. ( h 2 |τ e o h o ( o r X ld e ) . m | F ≥ ur 4 t h h . ) 1 e . r = , a A 1 s s s s u a u m n m d e e t Π ha t h t h a e A s s fi s m n u i m a t r e p g t i c i n o o m ns b c i o n 2 n . a 1 d t i o t a r io n ia n d l Reg 3 ≲n− 2 1−β (cid:0) dlo κ g 1 n d −2 + βh lo 2 g − 1 δ 2β (cid:1)1 2 −β .
diameter D. Then the output π of Algorithm 2
final
satisfies
with probability at least 1−δ.
D + dlogn + log1
Reg (π ):=V(π∗)−V(π )≲ d δ Proof details are provided in Appendix Appendix C.
n final final κ2hn
with probability at least 1−δ. Theorem 4.2 unifies the regression-rate guarantee
(Luedtke and Chambaz, 2020) and fast rate in the
Proof details are provided in Appendix Appendix C. realizable case (Kitagawa and Tetenov, 2018). In
particular, when β = 1/2, one recovers n−1 regret.
Next, suppose we have an oracle for estimator τ that
(cid:98)o More generally, if β < 1/2 but the policy class Π
satisfies for any (X,D,Y) ∼ P the following conver-
is expressive enough that V(πB(X)) − V(π∗(X)) is
gence rate with probability greater than 1−δ,
small (e.g., ≤ c/n−α for some α > 0), the result-
∥τ −τ∥ ≤c n−β. ing bound improves upon a direct plug-in classifier
(cid:98) P,2 δ

Sawarni, Jin, Whitehouse, Syrgkanis
Algorithm 3 Safe Policy Learning with Abstention In particular, we consider the two variants of High-
Confidence Policy Improvement (HCPI) described in
1: Select a sequence of abstention bonuses P =
Thomasetal.(2015): onebasedonfinite-sampleconfi-
{p ,p ,...,p }, with p <...<p .
1 2 k 1 k
denceintervalsandonebasedonat-teststatistic. For
2: Split the dataset into D and D of size
train test
EWM, we choose the empirical welfare maximizer as
n and n respectively.
train test
thecandidatepolicyandtestitagainstthebaselinein
3: for p∈P do
4: RunAlgorithm1forV(p)(π)onD toobtain exactly the same way as in Algorithm 3 (with k =1).
train
an abstaining policy π (cid:101) The design comprises two variants: (1) we use a base-
5: Replace abstention with the baseline policy line policy at a fixed baseline–optimal gap and vary
(cid:40) the noise variance (0.01–1.0) (see Figure 1); and (2)
ω(x), π˜(x)=∗,
wevarythebaseline–optimalvaluegapatafixednoise
πˆ(x) = (4)
π˜(x), otherwise. level (see Figure 2). Each parameter setting is repli-
6: Hypothesis test: cated 100 times; policy value is computed by IPW
7: Estimate V (π)−V (ω) on D . (withknownpropensities). ForAlgo3,weuseagridof
n (cid:98) n test
8: Compute the one-sided (1−δ) lower confidence abstention bonuses P = {0,0.01,0.05,0.10,0.20}. We
9: b if ou L n C d B : > LC 0 B th = e V n n r (π e (cid:98) t ) u − rn V n πˆ (ω e ) ls − e z c 1 o − n k δ tin √ u n σˆ e t k . est . r in e g po a r p t o v l a ic lu y e w g o a r i s n e , t m ha is n ta th k e e b ra a t s e el ( in p e r ) o , b a a n b d ili i t m y p o r f ov re e t m u e r n n t -
10: end for rate (probability of returning a policy strictly better
than the baseline). Full configuration and implemen-
tation details are deferred to Appendix D.
(π(X) = 1{τˆ(X)>0}). Thus, either a strong CATE
Weevaluateallmethodsatsignificancelevelδ =0.05.
oracle or an “almost” realizable policy class is suffi-
√ Across more than 2,000 repetitions, our Safe Policy
cient to surpass the 1/ n regret.
Learner controls the Type-I error at or below 0.05. In
the very small–sample regime (n≤500), EWM per-
4.2 Safe Policy Improvement
forms better than the alternatives, but once n≥1000
our method dominates: (i) it achieves the highest
Safe policy improvement (SPI) addresses the deploy-
improvement rate and the largest mean value gain
ment problem under uncertainty: one should adopt a
among accepted policies across baseline–optimal gaps
new policy only if it can be certified to outperform a
(Figure 2), and (ii) it maintains both higher power
baseline policy ω with high probability. Following re-
and competitive mistake rates as noise increases (Fig-
cent work on safe policy improvement Thomas et al.
ure 1). Overall, for moderate-to-large samples, Algo-
(2015);Choetal.(2025),weusesamplesplitting(into
rithm 3 delivers the best safety–power tradeoff, im-
D andD )toseparatethetasksofcandidatepol-
train test
proving more often and by more, while meeting the
icy selection and safety testing. This splitting enables
δ-level error control.
one-sided lower confidence bounds (LCBs) on the im-
provement over the baseline: V(πˆ)−V(ω). We treat
Algorithm 1 as a black box to propose a {0,1,∗}- 4.3 Robustness to Distribution Shifts
valued policy π learned on D . To obtain a de-
(cid:101) train The abstention value V(p) has a natural interpreta-
ployablebinarypolicy,weimputeabstentionswiththe
tion as protection against outcome distribution shift.
baseline policy to obtain a candidate policy Equation
Specifically, consider a setting where the true data
(4).
distribution of (Y(0),Y(1)) | X is different from our
On D test , we estimate V(πˆ)−V(ω) via IPW/DR and training data. This would happen when our obser-
computeaone-sidedLCBatlevel1−δ; wegeneratea vational data is outdated and cannot reflect the true
sequence of candidate policies by running the absten- effect of the current treatment of interest.
tion learner over a grid of bonuses, P = {p < ··· <
1
While deterministic policies are optimal without such
p },whichtradesoffoverlap(moreabstention)against
k
anoutcomedistributionshift,theycanbeproblematic
improvement(moreoverrides),andapplyaBonferroni
otherwise. Tomathematicallyformulatethisintuition,
adjustment with z =Φ−1(1−δ/k). Algorithm 3
1−δ/k weassumethetruepotentialoutcomedistributionlies
then: (i)selectsthegrid,(ii)learnsabstainingpolicies
in some W -ball of the distribution that generates our
on D , (iii) replaces abstentions with ω, and (iv) 1
train
observations, i.e.
tests each on D , returning the first with LCB>0.
test
(cid:110) (cid:111)
Safe Policy Improvement Experiments We P test ∈P α (P train ) := P: W 1 (P,P train )≤α .
compareAlgorithm3withanEmpiricalWelfareMax-
imizer (EWM) and prior work on synthetic data. The robust objective is then to maximize a policy’s

|     |     |     |     |     | Policy |     | Learning | with Abstention |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | -------- | --------------- | --- | --- | --- | --- | --- | --- |
Figure 1: Safe Policy Improvement — performance across varying noise variance. We compare Algorithm 2 (ours),
| HCPI (two | variants), | and | Safe | EWM. |     |     |     |     |     |     |     |     |     |     |
| --------- | ---------- | --- | ---- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Figure 2: Safe Policy Improvement — performance across varying gap between baseline and optimal policy value. We
| compare | Algorithm | 3   | (ours), | HCPI | (two variants), |     | and Safe | EWM. |     |     |     |     |     |     |
| ------- | --------- | --- | ------- | ---- | --------------- | --- | -------- | ---- | --- | --- | --- | --- | --- | --- |
(P
worst–case value over P α train ). Specifically, con- and a half–penalty under randomization; hence, max-
sider policies π taking values in {0,1,1}, where 1 de- imizing the robust objective is equivalent to maximiz-
|     |     |     |     |     | 2   |     | 2   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
notesauniformrandomchoicebetweenthetwotreat- ing V(p) with p=α/2.
| ments.          | In this | model,        | the        | robust | objective |          | coincides |     |            |     |     |     |     |     |
| --------------- | ------- | ------------- | ---------- | ------ | --------- | -------- | --------- | --- | ---------- | --- | --- | --- | --- | --- |
| with maximizing |         | the           | abstention |        | value     | V(p) for | a spe-    |     |            |     |     |     |     |     |
|                 |         |               |            |        |           |          |           | 5   | CONCLUSION |     |     |     |     |     |
| cific bonus     | level,  | as formalized |            | below. |           |          |           |     |            |     |     |     |     |     |
Proposition 4.3. (i). Forany(possiblyrandom)pol- In this paper, we introduced a framework for policy
icy π : X (cid:55)→ [0,1], there exists πˆ : X (cid:55)→ {0,1,1} learning with abstention. Building off of the classi-
|           |     |       |     |          |         |     | 2       | fication | with abstention | literature, |     | we formulated |     | a   |
| --------- | --- | ----- | --- | -------- | ------- | --- | ------- | -------- | --------------- | ----------- | --- | ------------- | --- | --- |
| such that | π ∈ | {0,1} | ⇒ π | = πˆ and | minP∈Pα |     | V(πˆ) > |          |                 |             |     |               |     |     |
minP∈Pα V(π). value/welfarethatincentivizesabstentionbyofferinga
|           |     | {0,1,1}     |     |     |        |                   |     | small,additiverewardontopofthevalueofarandom |     |     |     |     |     |     |
| --------- | --- | ----------- | --- | --- | ------ | ----------------- | --- | -------------------------------------------- | --- | --- | --- | --- | --- | --- |
| (ii). Let | π : | X (cid:55)→ |     | and | π˜ : X | (cid:55)→ {0,1,∗} | be  |                                              |     |     |     |     |     |     |
2
obtained by replacing all π(X) = 1 with ∗, then we guess in regions of uncertainty. We described algo-
2
| have |      |      |             |     |     |     |     | rithmsthatobtainfastabstainingregretratesinboth |                        |            |            |            |            |       |
| ---- | ---- | ---- | ----------- | --- | --- | --- | --- | ----------------------------------------------- | ---------------------- | ---------- | ---------- | ---------- | ---------- | ----- |
|      |      |      |             |     |     |     |     | known                                           | and unknown            | propensity | settings,  |            | and showed |       |
|      | min  | V(π) | = V(α/2)(π) |     | −   | α.  | (5) |                                                 |                        |            |            |            |            |       |
|      | P∈Pα |      |             |     |     |     |     | how                                             | to apply our algorithm |            | to various | disparate  |            | pol-  |
|      |      |      |             |     |     |     |     | icy                                             | learning problems.     | There      | are        | still many |            | other |
Distributional uncertainty acts like an outcome–level interesting open directions related to policy learning
penalty of size α when the policy commits to an arm, with abstention. First, our framework only handles

Sawarni, Jin, Whitehouse, Syrgkanis
binary treatments. There are many settings (such as Chernozhukov, V., Chetverikov, D., Demirer, M., Du-
in medicine) where designing policies to optimize a flo, E., Hansen, C., Newey, W., and Robins, J.
continuoustreatment(ordosage)maybemoreappro- (2018). Double/debiasedmachinelearningfortreat-
priate. Second, implementing Algorithm 1 efficiently ment and structural parameters.
for popular policy classes such as decision trees is also
Cho,B.,Pop,A.-R.,Gan,K.,Corbett-Davies,S.,Nir,
an interesting open direction. Likewise, we evaluate
I., Evnine, A., andKallus, N.(2025). Cspi-mt: Cal-
theperformanceofalgorithmsthroughregret,butone
ibrated safe policy improvement with multiple test-
could also consider loss-based modes of policy evalu-
ing for threshold policies. In Proceedings of the 31st
ation as well. Finally, a complementary line of work
ACMSIGKDDConferenceonKnowledgeDiscovery
appliespessimismandgeneralizationboundstoensure
and Data Mining V. 1, pages 165–176.
safedeploymentoflearnedpolicies(Sakhietal.,2023;
Chow, C. K. (1970). On optimum recognition error
Gabbianelli et al., 2024; Sakhi et al., 2024). These
andrejecttradeoff. IEEE Transactions on Informa-
pessimistic/penalized objectives can, at a high level,
tion Theory, 16(1):41–46.
replace the EWM step in our Algorithm 1 and may
alleviate the need for the uniform overlap assumption Cortes, C., DeSalvo, G., Gentile, C., Mohri, M., and
byrequiringonlycoverageoftheoptimalaction. How- Yang,S.(2018). Onlinelearningwithabstention. In
ever,themaintechnicalcontributionofourworkisnot Internationalconferenceonmachinelearning,pages
the EWM step itself but the construction of the near- 1059–1067. PMLR.
optimal set and the abstention projection (Steps 6–
Cortes,C.,DeSalvo,G.,andMohri,M.(2016). Boost-
9), which relies on localized Rademacher analysis for
ingwithabstention. Advancesinneuralinformation
bounded IPW/DR scores. Combining pessimistic ob-
processing systems, 29.
jectives with the abstention projection is a promising
Donoho, D. L. and Johnstone, I. M. (1998). Mini-
direction for future work.
max estimation via wavelet shrinkage. The annals
of Statistics, 26(3):879–921.
Acknowledgements
Dud´ık,M.,Langford,J.,andLi,L.(2011). Doublyro-
Vasilis Syrgkanis is supported by NSF Award IIS- bust policy evaluation and learning. arXiv preprint
2337916. Ayush Sawarni is partially supported by arXiv:1103.4601.
NSF Award IIS-2337916.
Foster, D. J. and Syrgkanis, V. (2023). Orthogo-
nal statistical learning. The Annals of Statistics,
References
51(3):879–908.
Athey, S. and Wager, S. (2021). Policy learning with Gabbianelli, G., Neu, G., and Papini, M. (2024).
observational data. Econometrica, 89(1):133–161. Importance-weighted offline learning done right. In
Proceedings of the 35th International Conference on
Bang,H.andRobins,J.M.(2005).Doublyrobustesti-
Algorithmic Learning Theory, volume 237 of Pro-
mationinmissingdataandcausalinferencemodels.
ceedings of Machine Learning Research, pages 614–
Biometrics, 61(4):962–973.
634. PMLR.
Bartlett, P. L. and Mendelson, S. (2006). Empirical
Geifman, Y. and El-Yaniv, R. (2017). Selective clas-
minimization. Probability theory and related fields,
sification for deep neural networks. arXiv preprint
135(3):311–334.
arXiv:1705.08500.
Bartlett,P.L.andWegkamp,M.H.(2008). Classifica-
Geifman, Y. and El-Yaniv, R. (2019). Selectivenet: A
tion with a reject option using a hinge loss. Journal
deep neural network with an integrated reject op-
of Machine Learning Research, 9:1823–1840.
tion. In International conference on machine learn-
Ben-David,S.andUrner,R.(2014). Thesamplecom- ing, pages 2151–2159. PMLR.
plexity of agnostic learning under deterministic la-
Ghavamzadeh, M., Petrik, M., and Chow, Y. (2016).
bels. InConference on Learning Theory,pages527–
Safepolicyimprovementbyminimizingrobustbase-
542. PMLR.
lineregret.AdvancesinNeuralInformationProcess-
Bousquet,O.andZhivotovskiy,N.(2021). Fastclassi- ing Systems, 29.
ficationrateswithoutstandardmarginassumptions.
Grandvalet, Y., Rakotomamonjy, A., Keshet, J., and
Information and Inference: A Journal of the IMA,
Canu, S. (2009). Support vector machines with a
10(4):1389–1421.
reject option. In Advances in Neural Information
Chen, Q., Austern, M., and Syrgkanis, V. (2023). In- Processing Systems 21 (NeurIPS 2008), pages 537–
ferenceonoptimaldynamicpoliciesviasoftmaxap- 544. Conference heldin 2008; published inNeurIPS
proximation. arXiv preprint arXiv:2303.04416. 21.

|     |     |     |     |     | Policy | Learning | with Abstention |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | -------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
Guntuboyina, A. and Sen, B. (2015). Global risk Murphy, S. A. (2003). Optimal dynamic treatment
bounds and adaptation in univariate convex re- regimes. Journal of the Royal Statistical Society Se-
gression. Probability Theory and Related Fields, ries B: Statistical Methodology, 65(2):331–355.
163(1):379–411.
|     |     |     |     |     |     |     | Neu, G. | and | Zhivotovskiy, |     | N. (2020). |     | Fast rates | for |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | ------------- | --- | ---------- | --- | ---------- | --- |
Herbei, R. and Wegkamp, M. H. (2006). Classifi- online prediction with abstention. In Proceedings of
| cation | with | reject | option. | The | Canadian | Journal |          |            |     |     |          |        |         |     |
| ------ | ---- | ------ | ------- | --- | -------- | ------- | -------- | ---------- | --- | --- | -------- | ------ | ------- | --- |
|        |      |        |         |     |          |         | the 33rd | Conference |     | on  | Learning | Theory | (COLT), |     |
of Statistics / La Revue Canadienne de Statistique, volume 125 of Proceedings of Machine Learning Re-
| 34(4):709–721. |     |             |     |       |         |        | search,   | pages | 3030–3048. |     | PMLR.     |     |            |     |
| -------------- | --- | ----------- | --- | ----- | ------- | ------ | --------- | ----- | ---------- | --- | --------- | --- | ---------- | --- |
| Hirano,        | K.  | and Porter, |     | J. R. | (2009). | Asymp- |           |       |            |     |           |     |            |     |
|                |     |             |     |       |         |        | Pasteris, | S.,   | Rumi,      | A., | Thiessen, |     | M., Saito, | S., |
totics for statistical treatment rules. Econometrica, Miyauchi, A., Vitale, F., and Herbster, M. (2024).
77(5):1683–1701.
|     |     |     |     |     |     |     | Bandits | with | abstention |     | under | expert | advice. | Ad- |
| --- | --- | --- | --- | --- | --- | --- | ------- | ---- | ---------- | --- | ----- | ------ | ------- | --- |
Kallus, N. and Zhou, A. (2018). Confounding-robust vances in Neural Information Processing Systems,
37:126059–126087.
| policy          | improvement. |          | Advances |     | in neural | informa- |            |     |        |         |     |     |          |     |
| --------------- | ------------ | -------- | -------- | --- | --------- | -------- | ---------- | --- | ------ | ------- | --- | --- | -------- | --- |
| tion processing |              | systems, |          | 31. |           |          |            |     |        |         |     |     |          |     |
|                 |              |          |          |     |           |          | Ramaswamy, |     | H. G., | Tewari, | A., | and | Agarwal, | S.  |
Karampatziakis, N., Mineiro, P., and Ramdas, A. (2015). Consistent algorithms for multiclass clas-
(2021). Off-policy confidence sequences. In Inter- sification with a reject option. arXiv preprint
| national   | Conference |              | on  | Machine    | Learning, | pages     | arXiv:1505.04137. |             |     |              |     |         |             |      |
| ---------- | ---------- | ------------ | --- | ---------- | --------- | --------- | ----------------- | ----------- | --- | ------------ | --- | ------- | ----------- | ---- |
| 5301–5310. |            | PMLR.        |     |            |           |           |                   |             |     |              |     |         |             |      |
|            |            |              |     |            |           |           | Sakhi,            | O., Aouali, |     | I., Alquier, |     | P., and | Chopin,     | N.   |
| Kitagawa,  | T.         | and Tetenov, |     | A. (2018). | Who       | should be |                   |             |     |              |     |         |             |      |
|            |            |              |     |            |           |           | (2024).           | Logarithmic |     | smoothing    |     | for     | pessimistic | off- |
treated? empirical welfare maximization methods policy evaluation, selection and learning. In Ad-
for treatment choice. Econometrica, 86(2):591–616. vances in Neural Information Processing Systems,
Laroche, R., Trichelair, P., and Des Combes, R. T. volume 37, pages 80706–80755. Curran Associates,
Inc.
| (2019).    | Safepolicyimprovementwithbaselineboot- |                  |     |            |     |            |        |             |     |         |          |     |         |      |
| ---------- | -------------------------------------- | ---------------- | --- | ---------- | --- | ---------- | ------ | ----------- | --- | ------- | -------- | --- | ------- | ---- |
| strapping. |                                        | In International |     | conference |     | on machine |        |             |     |         |          |     |         |      |
|            |                                        |                  |     |            |     |            | Sakhi, | O., Chopin, |     | N., and | Alquier, | P.  | (2023). | PAC- |
| learning,  | pages                                  | 3652–3661.       |     | PMLR.      |     |            |        |             |     |         |          |     |         |      |
Bayesianofflinecontextualbanditswithguarantees.
|          |            |     |                |     |         |          | In Proceedings |     | of  | the 40th | International |     | Conference |     |
| -------- | ---------- | --- | -------------- | --- | ------- | -------- | -------------- | --- | --- | -------- | ------------- | --- | ---------- | --- |
| Lepskii, | O. (1992). |     | Asymptotically |     | minimax | adaptive |                |     |     |          |               |     |            |     |
estimation.i: Upperbounds.optimallyadaptivees- on Machine Learning, volume 202 of Proceedings
timates. Theory of Probability & Its Applications, of Machine Learning Research, pages 29777–29799.
| 36(4):682–697. |     |     |     |     |     |     | PMLR. |     |     |     |     |     |     |     |
| -------------- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
Luedtke, A. and Chambaz, A. (2020). Perfor- Shalev-Shwartz, S. and Ben-David, S. (2014). Un-
mance guarantees for policy learning. Annales derstanding machine learning: From theory to al-
de l’Institut Henri Poincar´e, Probabilit´es et Statis- gorithms. Cambridge university press.
| tiques, | 56(3):2162–2188. |     |     |     |     |     |         |        |          |     |         |         |     |       |
| ------- | ---------------- | --- | --- | --- | --- | --- | ------- | ------ | -------- | --- | ------- | ------- | --- | ----- |
|         |                  |     |     |     |     |     | Sim˜ao, | T. D., | Laroche, |     | R., and | Combes, | R.  | T. d. |
Luedtke, A. R. and Van Der Laan, M. J. (2016). Sta- (2019). Safe policy improvement with an estimated
tisticalinferenceforthemeanoutcomeunderapos-
|     |     |     |     |     |     |     | baseline | policy. | arXiv | preprint |     | arXiv:1909.05236. |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------- | ----- | -------- | --- | ----------------- | --- | --- |
siblynon-uniqueoptimaltreatmentstrategy.Annals
|                |              |            |         |        |     |              | Stone,        | C. J. | (1980).     | Optimal | rates | of     | convergence    | for |
| -------------- | ------------ | ---------- | ------- | ------ | --- | ------------ | ------------- | ----- | ----------- | ------- | ----- | ------ | -------------- | --- |
| of statistics, |              | 44(2):713. |         |        |     |              |               |       |             |         |       |        |                |     |
|                |              |            |         |        |     |              | nonparametric |       | estimators. |         | The   | annals | of Statistics, |     |
| Madras,        | D., Pitassi, |            | T., and | Zemel, | R.  | (2018). Pre- |               |       |             |         |       |        |                |     |
pages 1348–1360.
| dict | responsibly: |     | Improving | fairness |     | and accuracy |        |       |         |         |        |       |     |         |
| ---- | ------------ | --- | --------- | -------- | --- | ------------ | ------ | ----- | ------- | ------- | ------ | ----- | --- | ------- |
|      |              |     |           |          |     |              | Stone, | C. J. | (1982). | Optimal | global | rates | of  | conver- |
bylearningtodefer.InAdvancesinNeuralInforma-
|      |            |         |     |             |     |              | gence       | for nonparametric |            |     | regression. |     | The annals | of  |
| ---- | ---------- | ------- | --- | ----------- | --- | ------------ | ----------- | ----------------- | ---------- | --- | ----------- | --- | ---------- | --- |
| tion | Processing | Systems |     | 31 (NeurIPS |     | 2018), pages |             |                   |            |     |             |     |            |     |
|      |            |         |     |             |     |              | statistics, | pages             | 1040–1053. |     |             |     |            |     |
6147–6157.
Manski, C. F. (2004). Statistical treatment rules Thomas, P., Theocharous, G., and Ghavamzadeh, M.
for heterogeneous populations. Econometrica, (2015). High confidence policy improvement. In In-
|     |     |     |     |     |     |     | ternational |     | Conference |     | on Machine |     | Learning, | pages |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ---------- | --- | ---------- | --- | --------- | ----- |
72(4):1221–1246.
|         |        |              |     |     |             |       | 2380–2388. |     | PMLR. |     |     |     |     |     |
| ------- | ------ | ------------ | --- | --- | ----------- | ----- | ---------- | --- | ----- | --- | --- | --- | --- | --- |
| Moodie, | E. E., | Chakraborty, |     | B., | and Kramer, | M. S. |            |     |       |     |     |     |     |     |
(2012). Q-learning for estimating optimal dynamic van der Hoeven, D., Koolen, W. M., Cesa-Bianchi,
|           |       |      |               |     |       |          | N., and | Zhivotovskiy, |     | N.  | (2022). | A   | regret–variance |     |
| --------- | ----- | ---- | ------------- | --- | ----- | -------- | ------- | ------------- | --- | --- | ------- | --- | --------------- | --- |
| treatment | rules | from | observational |     | data. | Canadian |         |               |     |     |         |     |                 |     |
Journal of Statistics, 40(4):629–645. trade-off in online learning. In Advances in Neural
InformationProcessingSystems35(NeurIPS2022).
Moodie,E.E.,Richardson,T.S.,andStephens,D.A.
(2007). Demystifying optimal dynamic treatment Vapnik, V. (2013). The nature of statistical learning
regimes. Biometrics, 63(2):447–455. theory. Springer science & business media.

|     |     |     |     |     | Sawarni, |     | Jin, Whitehouse, |     | Syrgkanis |     |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | ---------------- | --- | --------- | --- | --- | --- | --- | --- |
Vidyasagar, M. (2013). Learning and generalisation: (a) CitationsofthecreatorIfyourworkusesex-
with applications to neural networks. Springer Sci- isting assets. [Not Applicable]
ence & Business Media. (b) The license information of the assets, if ap-
|                        |     |     |     |                             |     |     |     |     | plicable. |     | [Not Applicable] |     |     |     |
| ---------------------- | --- | --- | --- | --------------------------- | --- | --- | --- | --- | --------- | --- | ---------------- | --- | --- | --- |
| Wainwright,M.J.(2019). |     |     |     | High-dimensionalstatistics: |     |     |     |     |           |     |                  |     |     |     |
A non-asymptotic viewpoint,volume48. Cambridge (c) New assets either in the supplemental mate-
| university |     | press. |     |     |     |     |     |     | rialorasaURL,ifapplicable. |     |     |     | [NotApplica- |     |
| ---------- | --- | ------ | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- | --- | ------------ | --- |
ble]
| Whitehouse, |     | J., | Austern, | M., | and | Syrgkanis, | V.  |     |     |     |     |     |     |     |
| ----------- | --- | --- | -------- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
(2025). Inferenceonoptimalpolicyvaluesandother (d) Information about consent from data
|           |     |             |     |                |     |       |          |     | providers/curators. |     |     | [Not | Applicable] |     |
| --------- | --- | ----------- | --- | -------------- | --- | ----- | -------- | --- | ------------------- | --- | --- | ---- | ----------- | --- |
| irregular |     | functionals |     | via smoothing. |     | arXiv | preprint |     |                     |     |     |      |             |     |
arXiv:2507.11780. (e) Discussion of sensible content if applicable,
e.g.,personallyidentifiableinformationorof-
|     |     |     |     |     |     |     |     |     | fensive | content. | [Not | Applicable] |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | -------- | ---- | ----------- | --- | --- |
Checklist
|     |         |        |     |            |            |     |          | 5.  | If you used | crowdsourcing |       | or  | conducted    | research |
| --- | ------- | ------ | --- | ---------- | ---------- | --- | -------- | --- | ----------- | ------------- | ----- | --- | ------------ | -------- |
|     |         |        |     |            |            |     |          |     | with human  | subjects,     | check | if  | you include: |          |
| 1.  | For all | models | and | algorithms | presented, |     | check if |     |             |               |       |     |              |          |
you include: (a) The full text of instructions given to partici-
|     |       |              |             |            |                  |        |        |     | pants            | and   | screenshots.     | [Not | Applicable] |        |
| --- | ----- | ------------ | ----------- | ---------- | ---------------- | ------ | ------ | --- | ---------------- | ----- | ---------------- | ---- | ----------- | ------ |
|     | (a) A | clear        | description | of         | the mathematical |        | set-   |     |                  |       |                  |      |             |        |
|     |       |              |             |            |                  |        |        |     | (b) Descriptions |       | of potential     |      | participant | risks, |
|     | ting, | assumptions, |             | algorithm, |                  | and/or | model. |     |                  |       |                  |      |             |        |
|     |       |              |             |            |                  |        |        |     | with             | links | to Institutional |      | Review      | Board  |
[Yes]
|     |        |          |     |                |     |                |     |     | (IRB) | approvals | if  | applicable. |     | [Not Appli- |
| --- | ------ | -------- | --- | -------------- | --- | -------------- | --- | --- | ----- | --------- | --- | ----------- | --- | ----------- |
|     | (b) An | analysis | of  | the properties |     | and complexity |     |     |       |           |     |             |     |             |
cable]
|     | (time, | space, | sample |     | size) of | any algorithm. |     |     |         |           |        |      |      |             |
| --- | ------ | ------ | ------ | --- | -------- | -------------- | --- | --- | ------- | --------- | ------ | ---- | ---- | ----------- |
|     |        |        |        |     |          |                |     |     | (c) The | estimated | hourly | wage | paid | to partici- |
[Yes]
|     |                |             |            |                   |                 |                 |          |     | pants | and           | the total | amount | spent       | on partic- |
| --- | -------------- | ----------- | ---------- | ----------------- | --------------- | --------------- | -------- | --- | ----- | ------------- | --------- | ------ | ----------- | ---------- |
|     | (c) (Optional) |             | Anonymized |                   | source          | code,           | with     |     |       |               |           |        |             |            |
|     |                |             |            |                   |                 |                 |          |     | ipant | compensation. |           | [Not   | Applicable] |            |
|     | specification  |             | of         | all dependencies, |                 | including       |          |     |       |               |           |        |             |            |
|     | external       |             | libraries. | [Yes/No/Not       |                 | Applicable]     |          |     |       |               |           |        |             |            |
| 2.  | For any        | theoretical |            | claim,            | check           | if you include: |          |     |       |               |           |        |             |            |
|     | (a) Statements |             | of         | the full          | set of          | assumptions     | of       |     |       |               |           |        |             |            |
|     | all            | theoretical |            | results.          | [Yes]           |                 |          |     |       |               |           |        |             |            |
|     | (b) Complete   |             | proofs     | of                | all theoretical |                 | results. |     |       |               |           |        |             |            |
[Yes]
|     | (c) Clearexplanationsofanyassumptions. |         |                  |                   |              |              | [Yes]   |     |     |     |     |     |     |     |
| --- | -------------------------------------- | ------- | ---------------- | ----------------- | ------------ | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |
| 3.  | For all                                | figures | and              | tables            | that present | empirical    |         |     |     |     |     |     |     |     |
|     | results,                               | check   | if you           | include:          |              |              |         |     |     |     |     |     |     |     |
|     | (a) The                                | code,   | data,            | and               | instructions | needed       | to      |     |     |     |     |     |     |     |
|     | reproduce                              |         | the              | main experimental |              | results      | (ei-    |     |     |     |     |     |     |     |
|     | ther                                   | in      | the supplemental |                   | material     |              | or as a |     |     |     |     |     |     |     |
|     | URL).                                  | [Yes]   |                  |                   |              |              |         |     |     |     |     |     |     |     |
|     | (b) All                                | the     | training         | details           | (e.g.,       | data splits, | hy-     |     |     |     |     |     |     |     |
|     | perparameters,                         |         |                  | how they          | were         | chosen).     | [Not    |     |     |     |     |     |     |     |
Applicable]
|     | (c) A | clear | definition | of  | the specific | measure | or  |     |     |     |     |     |     |     |
| --- | ----- | ----- | ---------- | --- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
statisticsanderrorbars(e.g.,withrespectto
|     | the      | random | seed    | after | running | experiments |     |     |     |     |     |     |     |     |
| --- | -------- | ------ | ------- | ----- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | multiple |        | times). | [Yes] |         |             |     |     |     |     |     |     |     |     |
(d) Adescriptionofthecomputinginfrastructure
|     | used.                                 | (e.g.,typeofGPUs,internalcluster,or |          |      |               |       |         |     |     |     |     |     |     |     |
| --- | ------------------------------------- | ----------------------------------- | -------- | ---- | ------------- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
|     | cloud                                 | provider).                          |          | [Not | Applicable]   |       |         |     |     |     |     |     |     |     |
| 4.  | If you                                | are using                           | existing |      | assets (e.g., | code, | data,   |     |     |     |     |     |     |     |
|     | models)orcurating/releasingnewassets, |                                     |          |      |               |       | checkif |     |     |     |     |     |     |     |
you include:

Policy Learning with Abstention: Supplementary Material
A Missing Proofs from Section 3
Additional notation. Let d denote the VC dimension of Π and set
(cid:115)
dlogn + log1
α := d δ .
n
We use c to denote absolute constants.
Recall that π
(cid:98)
is the policy selected by the first EWM step (Step 3 in Algorithm 1); Π(cid:98) is the set of “almost”
optimal policies (Step 6); Π(cid:101) is the set of abstaining policies constructed from Π(cid:98) (Step 9); elements of Π(cid:101) are
denoted by π′, and π
(cid:101)
is the final abstaining policy returned by Algorithm 1 (Step 10). The class Π(cid:101) is formed
by projecting disagreements of policies in Π(cid:98) with the fixed reference π
(cid:98)
∈ Π. Notationally, we write ϕ for a
generic element of Π(cid:101) and ϕ∗ for a maximizer of V(p). For brevity, we also use π′ to denote the abstaining policy
obtained from a given π via its disagreement with π; e.g., π′,π′ are the abstaining policies constructed from
(cid:98) 1 2
π ,π , respectively.
1 2
For f :X →R,
∥f∥ PX,q := (cid:16) E PX (cid:12) (cid:12)f(X) (cid:12) (cid:12) q (cid:17)1/q .
For h:X ×{0,1}×[0,1]→R,
∥h∥ PZ,q := (cid:16) E PZ (cid:12) (cid:12)h(Z) (cid:12) (cid:12) q (cid:17)1/q , Z =(X,D,Y).
On samples Z the empirical L2 norm is denoted as:
1:n
n
(cid:16) (cid:88) (cid:17)1/2
∥h∥ := 1 h(Z )2 ,
L2(Z1:n) n i
i=1
abbreviated ∥h∥ when clear. Finally, note that for for binary policies,
n
E(cid:2)1{π
(X)̸=π (X)}
(cid:3)
= ∥π −π ∥ .
1 2 1 2 PX,1
VC subgraph dimension. Let F be a class of real-valued functions on X. The VC subgraph dimension of F
is the VC dimension of the family of subgraphs
Subgraph(F) := (cid:8) {(x,t)∈X ×R: t<f(x)}: f ∈F (cid:9) .
Equivalently, for any finite set {(x ,t )}n ⊂ X ×R, we say Subgraph(F) shatters this set if for every labeling
i i i=1
b∈{0,1}n there exists f ∈F such that
1{t <f(x )}=b , i=1,...,n.
i i i
TheVCsubgraphdimensionVC (F)is the largestn forwhich somen-pointsetin X ×R isshattered (or+∞
sub
if no finite maximum exists). For {0,1}–valued classes, VC (F) coincides with the usual VC dimension.
sub
First, we restate that a standard result regarding the VC subgraph dimension (see Lemma A.1 of Kitagawa and
Tetenov (2018)):
Lemma A.1. Let Π be a class of binary functions with VC dimension d, and define the real-valued class
(cid:110) (cid:0) (cid:1) (cid:111)
F = z (cid:55)→π(x)γ (z) + 1−π(x) γ (z) : π ∈Π ,
Π 1 2
where γ ,γ are fixed real-valued functions and x denotes the covariate component of z. Then the VC subgraph
1 2
dimension of F is at most d.
Π

|                   |     |     |              |     | Sawarni, | Jin, | Whitehouse, |     | Syrgkanis |     |     |     |     |     |
| ----------------- | --- | --- | ------------ | --- | -------- | ---- | ----------- | --- | --------- | --- | --- | --- | --- | --- |
| A.1 Concentration |     |     | Inequalities |     |          |      |             |     |           |     |     |     |     |     |
ThissectionusesstandardtechniquesfromEmpiricalProcessTheory,inparticularweuselocalizedRademacher
| complexity | to obtain | Bernstein-type |     |     | concentration |     | for | the IPW | estimator. |     |     |     |     |     |
| ---------- | --------- | -------------- | --- | --- | ------------- | --- | --- | ------- | ---------- | --- | --- | --- | --- | --- |
Lemma A.2. Let Π be a class of binary functions with VC dimension d, and define
|     |     |     |     |     | (cid:110)        |     |        |         |         |         |        | (cid:111) |     |     |
| --- | --- | --- | --- | --- | ---------------- | --- | ------ | ------- | ------- | ------- | ------ | --------- | --- | --- |
|     |     |     |     |     |                  |     |        | (cid:0) | (cid:1) |         |        |           |     |     |
|     |     |     | F   | Π = | z (cid:55)→π(x)γ |     | 1 (z)+ | 1−π(x)  |         | γ 2 (z) | : π ∈Π | ,         |     |     |
where γ 1 ,γ 2 are a.s. bounded with |γ 1 (Z)|,|γ 2 (Z)|≤B. Fix f π∗ ∈F Π . For any f π ∈F Π constructed from π as
| above, with | probability |          | at least | 1−δ, |     |     |     |     |          |                    |     |     |          |     |
| ----------- | ----------- | -------- | -------- | ---- | --- | --- | --- | --- | -------- | ------------------ | --- | --- | -------- | --- |
|             |             | (cid:12) |          |      |     |     |     |     | (cid:12) | (cid:16) (cid:112) |     |     | (cid:17) |     |
(cid:12) E[f (Z)−f (Z)] − E [f (Z)−f (Z)] (cid:12) ≤ c α B E|f −f |+Bα2 ,
|     |     | π∗  |     | π   |     | n π∗ |     | π   |     |     |     | π∗ π |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | ---- | --- | --- |
(cid:113)
|         | dlogn |        | 1   |     |     |     |     |     |     |     |     |     |     |     |
| ------- | ----- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| where α | :=    | d +log | δ . |     |     |     |     |     |     |     |     |     |     |     |
n
| Proof.   | We begin   | by constructing |            | the | star     | convex   | function | class |     |            |          |          |     |     |
| -------- | ---------- | --------------- | ---------- | --- | -------- | -------- | -------- | ----- | --- | ---------- | -------- | -------- | --- | --- |
|          |            |                 |            |     | (cid:26) |          |          |       |     |            | (cid:27) |          |     |     |
|          |            |                 |            |     | f        | π∗ (z)−f | π (z)    |       |     |            |          |          |     |     |
|          |            |                 |            | G = | β        |          |          | :f    | ∈F  | , β ∈[0,1] |          | .        |     |     |
|          |            |                 |            |     |          | 2B       |          | π     | Π   |            |          |          |     |     |
| Next, we | define the | critical        | radius     | as  |          |          |          |       |     |            |          |          |     |     |
|          |            |                 |            |     | (cid:40) |          | (cid:32) |       |     |            | (cid:33) | (cid:41) |     |     |
|          |            |                 |            |     | ≥0:P     |          |          | |(E−E |     | )g|≤cr2    |          |          |     |     |
|          |            |                 | r(n,δ)=inf |     | r        |          | sup      |       |     | n          |          | ≥1−δ     |     |     |
g∈G,Eg2≤r2
where c is an absolute constant that will be chosen later. In particular, for such a choice of r(n,δ), with
| probability | at least | 1−δ | we  | have  |     |       |          |           |             |     |          |     |     |     |
| ----------- | -------- | --- | --- | ----- | --- | ----- | -------- | --------- | ----------- | --- | -------- | --- | --- | --- |
|             |          |     |     |       |     |       | (cid:16) | (cid:112) |             |     | (cid:17) |     |     |     |
|             |          |     |     | |(E−E |     | )g|≤c | r(n,δ)   |           | Eg2+r(n,δ)2 |     | .        |     |     | (6) |
n
|     |     |     |     |     |     |     |     |     | Eg2 | <r(n,δ)2. |     | Eg2 | ≥r(n,δ)2, |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --------- | --- |
The inequality Equation (6) holds trivially for any g satisfying Now, if define
|     |     |     |     |     |     |     |       | r(n,δ) | g   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | ------ | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     | g′ := |        | ,   |     |     |     |     |     |
(cid:112)Eg2
so that Eg′2 <r(n,δ)2. Applying the inequality to g′ and then scaling back, we obtain
(cid:112)
|     |     |     |     |     |     | |(E−E | )g|≤c | r(n,δ) |     | Eg2, |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | ----- | ------ | --- | ---- | --- | --- | --- | --- |
n
| This gives    | us the | bound | in Equation   |     | (6). |         |      |     |     |     |     |     |     |     |
| ------------- | ------ | ----- | ------------- | --- | ---- | ------- | ---- | --- | --- | --- | --- | --- | --- | --- |
| Next, observe | that   | since | |g(Z)|∈[0,1], |     | it   | follows | that |     |     |     |     |     |     |     |
Eg2 ≤E|g|.
| By a standard | symmetrization |     |     | argument, |          | we obtain | the | inequality  |     |       |     |     |     |     |
| ------------- | -------------- | --- | --- | --------- | -------- | --------- | --- | ----------- | --- | ----- | --- | --- | --- | --- |
|               |                |     |     |           | (cid:34) |           |     | (cid:35)    |     |       |     |     |     |     |
|               |                |     |     |           | E sup    | |(E−E     |     | )g| ≤2E[R(Z |     | ,G)], |     |     |     | (7) |
|               |                |     |     |           |          |           | n   |             |     | 1:n   |     |     |     |     |
Eg2≤r2
| where the | Empirical | Rademacher |     | complexity |        | is  | defined  | by        |          |                        |                      |          |     |     |
| --------- | --------- | ---------- | --- | ---------- | ------ | --- | -------- | --------- | -------- | ---------------------- | -------------------- | -------- | --- | --- |
|           |           |            |     |            |        |     | (cid:34) | (cid:12)  | n        |                        | (cid:12)             | (cid:35) |     |     |
|           |           |            |     |            |        |     |          | (cid:12)1 | (cid:88) |                        | (cid:12)(cid:12)     |          |     |     |
|           |           |            |     | R(Z        | ,G):=E |     | sup      | (cid:12)  | ϵ        | g(Z )(cid:12)(cid:12)Z |                      | .        |     |     |
|           |           |            |     |            | 1:n    |     | ϵ1:n     | (cid:12)n |          | i i                    | (cid:12)(cid:12) 1:n |          |     |     |
Eg2≤r2(cid:12)
|     |     |     |     |     |     |     |     |     | i=1 |     | (cid:12) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- |

Policy Learning with Abstention
We now introduce
M = sup ∥f −g∥ ,
f,g∈G
L2(Z1:n)
Ef2,Eg2≤r2
with
(cid:80)n (f(Z )−g(Z ))2
∥f −g∥2 := i=1 i i .
L2(Z1:n) n
The following version of Dudley’s inequality will be used:
12 (cid:90) M(cid:114) (cid:16) (cid:17)
R(Z ,G)≤4γ+ √ logN ε,G,∥·∥ dε ∀γ >0. (8)
1:n n L2(Z1:n)
γ
To bound the covering numbers, we use the fact that the covering numbers of a star-shaped hull G of a class F
(of VC dimension d) satisfy (Bartlett and Mendelson, 2006):
(cid:16) (cid:17) (cid:16) (cid:17)(cid:18) (cid:24) 2 (cid:25)(cid:19) (cid:18) 2e2(cid:19)d(cid:18) (cid:24) 2 (cid:25)(cid:19) (cid:18) 2e2(cid:19)d+1
N ε,G,∥·∥ ≤N ε,F,∥·∥ 1+ ≤e(d+1) 1+ ≤e(d+1) .
L2(Z1:n) L2(Z1:n) ε ε ε ε
Thesecond-to-lastinequalityfollowsfromstandardboundsonthecoveringnumbersofVCclasses. Substituting
γ =d/n into Equation (8), we get
4d 12 (cid:90) M (cid:114) 2e
R(Z ,G)≤ + √ (d+1)log +log(d+1) dε
1:n n n ε
d/n
4d 12 (cid:114) 2en (cid:90) M
≤ + √ · (d+1)log +log(d+1) dε
n n d
d/n
(cid:114)
cd cM n
≤ + √ dlog . (9)
n n d
We also have
(cid:114) sup (cid:80) g2(Z )
EM =E Eg2≤r2 i i
n
(cid:114)Esup (cid:80) g2(Z )
≤ Eg2≤r2 i i (Jensen’s inequality)
n
(cid:114)Esup (cid:80) (g2(Z )−Eg2(Z ))
≤ Eg2≤r2 i i i +r2
n
(cid:114) 2 Esup (cid:80) ϵ g2(Z )
≤ Eg2≤r2 i i i +r2 (via Symmetrization)
n
(cid:114) 2 Esup (cid:80) ϵ g(Z )
≤ Eg2≤r2 i i i +r2 (via Contraction Lemma (Shalev-Shwartz and Ben-David, 2014))
n
(cid:114) 2 Esup (cid:80) ϵ g(Z )
≤ Eg2≤r2 i i i +r
n
(cid:114)
2 E R(Z ,G)
= 1:n +r.
n
Taking expectation in Equation (9) we have
cd cEM (cid:114) n
E[R(Z ,G)]≤ + √ dlog
1:n n n d
(cid:114) (cid:114) (cid:114)
dlogn ER(Z ,G) dlogn cd
≤cr d +c 1:n d +
n n n n

Sawarni, Jin, Whitehouse, Syrgkanis
The inequality above, together with Equation (7), implies that
(cid:34) (cid:35) (cid:32) (cid:114) (cid:33)
dlogn dlogn
E sup |(E−E )g| ≤2 E[R(Z ,G)]≤c r d + d
n 1:n n n
Eg2≤r2
Finally, by applying Talagrand’s inequality (Theorem 3.27 of Wainwright (2019)), we obtain
  (cid:115) 
dlogn +log1 dlogn +log1
P  sup |(E−E n )g|≥c r d n δ + d n δ ≤δ.
Eg2≤r2
Now we invoke the Peeling Argument (Wainwright, 2019). For k = 0,1,...,K := ⌈log (n)⌉, define shells
2
G = {g ∈ G : 2−(k+1) < Eg2 ≤ 2−k}. Apply the tail bound to each G with confidence levels δ = δ/(K +1)
k k k
and union bound over k. On the resulting 1−δ event we have, simultaneously for all g ∈G,
(cid:115)
(cid:16) (cid:112) (cid:17) dlogen +log1
|(E−E )g| ≤ c α Eg2+α2 , α:= d δ.
n n
Takingr(n,δ)≍αgivesthedesiredlocalizedbound. Finally,sinceg =(f π∗ −f π )/(2B)andEg2 = E(f ( π 2 ∗ B − ) f 2 π)2 ≤
E|fπ∗−fπ|,
2B
(cid:12) (cid:12)(E−E n ) (cid:0) f π∗ −f π (cid:1)(cid:12) (cid:12) ≤ c (cid:16) α (cid:112) B E|f π∗ −f π |+Bα2 (cid:17) ,
which is exactly the stated inequality.
A.2 Proof of Theorem 3.1
For z =(x,y,d), recall the normalized IPW score
(cid:18) (cid:19)
yd (cid:0) (cid:1) y(1−d)
f (z) := κ π(x) + 1−π(x) ,
π p (x) 1−p (x)
o o
sothatf (Z)∈[0,1]almostsurely(byY ∈[0,1]andp (x)∈[κ,1−κ]),andwriteE[·]forpopulationexpectation
π o
and E [·] for the empirical average over the sample.
n
Corollary A.3. For any policy π, with probability at least 1−δ, we have
c (cid:16) (cid:112) (cid:17)
|V(π∗)−V(π)−(V (π∗)−V (π))|≤ α E|f −f |+α2 .
n n κ π π∗
Proof. We invoke Lemma A.2 with γ (z) = yd and γ (z) = y(1−d) and setting B = 1 gives us the stated
1 po(x) 2 1−po(x) κ
bound.
Corollary A.4. With probability at least 1−δ, for any π ,π ∈Π the following holds for some constant c:
1 2
(cid:12) (cid:12) (cid:12) E n (cid:12) (cid:12)f π1 −f π2 (cid:12) (cid:12)−E(cid:12) (cid:12)f π1 −f π2 (cid:12) (cid:12) (cid:12) (cid:12) (cid:12) ≤c (cid:16) α (cid:113) E(cid:12) (cid:12)f π1 −f π2 (cid:12) (cid:12)+α2 (cid:17) . (10)
Proof. We invoke Lemma A.2. In particular, note that
(cid:12) (cid:12)
|(f π1 −f π2 )(x,y,d)|=1{π 1 (x)̸=π 2 (x)} (cid:12) (cid:12) (cid:12)p κ ( y x d ) + κ 1 y − (1 p − (x d ) )(cid:12) (cid:12) (cid:12) .
o o
Moreover, the class
H={x→1{π (x)̸=π (x)}:π ,π ∈Π}
1 2 1 2
has VC dimension is at most 10d Bousquet and Zhivotovskiy (2021); Vidyasagar (2013). We now invoke
(cid:12) (cid:12)
Lemma A.2 with Π=H , γ (z)=(cid:12)κ yd + κy(1−d)(cid:12), γ (z)=0 and B =2.
1 (cid:12)po(x) 1−po(x)(cid:12) 2

|                 |      |         |                |     | Policy | Learning    |     | with       | Abstention           |      |     |      |          |     |
| --------------- | ---- | ------- | -------------- | --- | ------ | ----------- | --- | ---------- | -------------------- | ---- | --- | ---- | -------- | --- |
| Using Corollary |      | A.3 and | Corollary      |     | A.4    | we have     |     |            |                      |      |     |      |          |     |
| Corollary       | A.5. | For     | any policy     | π,  | with   | probability | at  | least 1−δ, | we                   | have |     |      |          |     |
|                 |      |         |                |     |        |             |     |            | c (cid:16) (cid:112) |      |     |      | (cid:17) |     |
|                 |      |         | |V(π∗)−V(π)−(V |     |        | (π∗)−V      |     | (π))|≤     | α                    | E |f | −f  | |+α2 | .        |     |
|                 |      |         |                |     |        | n           | n   |            | κ                    | n π  | π∗  |      |          |     |
Lemma A.6. Let Π be a class of binary-valued functions with VC dimension d, and fix π ∈ Π. Suppose we
(cid:98)
| construct | a {0,1,∗}-valued |     |     | policy | class | Π(cid:101) |     |     |     |     |     |     |     |     |
| --------- | ---------------- | --- | --- | ------ | ----- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:40)
|     |     |     |     |        | π(x)     | if        | π(x)=π(x) |     |            |      |                 |     |     |     |
| --- | --- | --- | --- | ------ | -------- | --------- | --------- | --- | ---------- | ---- | --------------- | --- | --- | --- |
|     |     |     |     | π′(x)= | (cid:98) |           | (cid:98)  |     | Π(cid:101) | ={π′ | :∀π ∈Π(cid:98)} |     |     |     |
|     |     |     |     |        | ∗        | otherwise |           |     |            |      |                 |     |     |     |
Further, suppose D(Π)=sup ∥π −π ∥ Then, with probability at least 1−δ, for every π′ ∈Π(cid:101) we have
|          |         |     |                            | π1,π2∈Π |     | 1 2 | PX,1              |     |                  |                     |      |     |     |     |
| -------- | ------- | --- | -------------------------- | ------- | --- | --- | ----------------- | --- | ---------------- | ------------------- | ---- | --- | --- | --- |
|          |         |     | (cid:12)                   |         |     |     | (cid:16)          |     | (cid:17)(cid:12) |                     | α    | α2  |     |     |
|          |         |     | (cid:12)V(p)(ϕ∗)−V(p)(π′)− |         |     |     | V(p)(ϕ∗)−V(p)(π′) |     |                  | (cid:12)≲ (cid:112) |      |     |     |     |
|          |         |     |                            |         |     |     |                   |     |                  |                     | D(π) | +   | .   |     |
|          |         |     | (cid:12)                   |         |     |     | n                 |     | n                | (cid:12)            | κ    | κ   |     |     |
| where ϕ∗ | =argmax |     | V(p)(π′).                  |         |     |     |                   |     |                  |                     |      |     |     |     |
π′∈Π(cid:101)
Proof. Define the function class induced by the disagreements between π and any π ∈Π
(cid:98)
(cid:40)
|     |     |     |     |     |     |     |     | (cid:18) 1 (cid:18) | κyd | κy(1−d) | (cid:19) | (cid:19) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------- | --- | ------- | -------- | -------- | --- | --- |
(x,d,y)→1{π(x)̸=π(x)}
|     |     | F Π | =             |     |     |          | (cid:98) |           | +        |         |          | +p    |          |     |
| --- | --- | --- | ------------- | --- | --- | -------- | -------- | --------- | -------- | ------- | -------- | ----- | -------- | --- |
|     |     |     |               |     |     |          |          | 2         | p (x)    | 1−p     | (x)      |       |          |     |
|     |     |     |               |     |     |          |          |           | o        | o       |          |       |          |     |
|     |     |     |               |     |     | (cid:18) |          |           |          |         | (cid:19) |       | (cid:41) |     |
|     |     |     |               |     |     |          | κyd      |           |          | κy(1−d) |          |       |          |     |
|     |     |     | +1{π(x)=π(x)} |     |     |          | π(x)     | +(1−π(x)) |          |         |          | :π ∈Π | .        |     |
|     |     |     |               |     |     | (cid:98) | (cid:98) |           | (cid:98) |         |          |       |          |     |
|     |     |     |               |     |     |          | p        | (x)       |          | 1−p     | (x)      |       |          |     |
|     |     |     |               |     |     |          |          | o         |          |         | o        |       |          |     |
Notice that the class H = {1{π(x)=π(x)}:π ∈Π} has VC dimension d (π is a fixed function). We invoke
|     |     |     |     |          | (cid:98) |         |          |     |     |     | (cid:98) |              |     |     |
| --- | --- | --- | --- | -------- | -------- | ------- | -------- | --- | --- | --- | -------- | ------------ | --- | --- |
|     |     |     |     | (cid:16) |          | κy(1−d) | (cid:17) |     |     |     |          | π(x))κy(1−d) |     |     |
Lemma A.2 with γ (z) = 1 κyd + + p and γ (z) = π(x) κyd + (1 − and B = 2.
|           |     | 1        |       | 2 po(x) |          | 1−po(x) |      | 2      | (cid:98) | po(x) |     | (cid:98) | 1−po(x)       |      |
| --------- | --- | -------- | ----- | ------- | -------- | ------- | ---- | ------ | -------- | ----- | --- | -------- | ------------- | ---- |
| Moreover, | we  | have for | any f | ,f      | ∈F       | we have |      |        |          |       |     |          |               |      |
|           |     |          |       | π1 π2   |          | Π       |      |        |          |       |     |          |               |      |
|           |     |          | E|f   |         | |≤2E[1{π |         |      |        |          |       |     |          | κyd κy(1−d),  |      |
|           |     |          |       | −f      |          |         | ̸=π  | }]     |          |       |     | (since   | ,             | p≤1) |
|           |     |          |       | π1      | π2       |         | 1    | 2      |          |       |     |          | po(x) 1−po(x) |      |
|           |     |          |       |         |          | =2 ∥π   | −π ∥ | ≤2D(Π) |          |       |     |          |               |      |
|           |     |          |       |         |          |         | 1 2  | PX,1   |          |       |     |          |               |      |
Plugging this upper bound in the bound in Lemma A.2 gives us the required bound.
| Lemma | A.7. | With probability |     | greater |             | than 1−δ | any | π ∈Π(cid:98)         | satisfies       |          |     |     |     |     |
| ----- | ---- | ---------------- | --- | ------- | ----------- | -------- | --- | -------------------- | --------------- | -------- | --- | --- | --- | --- |
|       |      |                  |     |         |             |          |     | 1 (cid:18) (cid:113) |                 | (cid:19) |     |     |     |     |
|       |      |                  |     |         | V(π∗)−V(π)≲ |          |     |                      | D(Π(cid:98))+α2 |          |     |     |     |     |
α
κ
| where D(Π(cid:98))=sup   |          |               | ∥π −π∥    |      | .      |     |         |        |     |      |     |     |                |      |
| ------------------------ | -------- | ------------- | --------- | ---- | ------ | --- | ------- | ------ | --- | ---- | --- | --- | -------------- | ---- |
|                          |          | π1,π2         | 1         | PX,1 |        |     |         |        |     |      |     |     |                |      |
| Proof.                   | For each | π ∈Π(cid:98), | we obtain |      |        |     |         |        |     |      |     |     |                |      |
| V(π∗)−V(π)=V(π∗)−V(π)−(V |          |               |           |      | (π∗)−V |     | (π))+(V | (π∗)−V |     | (π)) |     |     |                |      |
|                          |          |               |           |      | n      |     | n       | n      | n   |      |     |     |                |      |
|                          |          | α(cid:112)    |           |      | α2     |     |         |        |     |      |     |     |                |      |
|                          |          | ≲             | E|f       |      |        |     | (π∗)−V  |        |     |      |     |     |                |      |
|                          |          |               | π∗        | −f   | |+     | +(V |         | (π))   |     |      |     |     | (via Corollary | A.3) |
|                          |          | κ             |           | π    | κ      | n   |         | n      |     |      |     |     |                |      |
α2
α(cid:112)
≲ E|f −f |+ +(V (π)−V (π)) (since π is the empirical maximizer)
|     |     | κ        | π∗        | π   | κ   | n         | (cid:98)  | n    |          |     |     | (cid:98) |     |     |
| --- | --- | -------- | --------- | --- | --- | --------- | --------- | ---- | -------- | --- | --- | -------- | --- | --- |
|     |     | (cid:16) | (cid:112) |     |     | (cid:112) |           |      | (cid:17) |     |     |          |     |     |
|     |     | ≲ 1      | α E|f     | −f  | |+α | E         | |f −f     | |+α2 |          |     |     |          |     |     |
|     |     |          |           | π∗  | π   | n         | π(cid:98) | π    |          |     |     |          |     |     |
κ
|     |     | (cid:16) |                   |       |          |               |             | (cid:17) |          |     |     |     |                |      |
| --- | --- | -------- | ----------------- | ----- | -------- | ------------- | ----------- | -------- | -------- | --- | --- | --- | -------------- | ---- |
|     |     | ≲ 1      | (cid:112) E|f     |       |          | (cid:112) E|f |             | |+α2     |          |     |     |     |                |      |
|     |     |          | α                 | π∗ −f | |+α      |               | −f          |          |          |     |     |     | (via Corollary | A.4) |
|     |     | κ        |                   |       | π        |               | π(cid:98) π |          |          |     |     |     |                |      |
|     |     | (cid:16) | (cid:113)         |       |          | (cid:113)     |             |          | (cid:17) |     |     |     |                |      |
|     |     | ≲ 1      | α ∥π∗−π∥          |       |          | +α ∥π−π∥      |             | +α2      |          |     |     |     |                |      |
|     |     | κ        |                   |       | PX,1     |               | (cid:98)    | PX,1     |          |     |     |     |                |      |
|     |     | (cid:18) | (cid:113)         |       | (cid:19) |               |             |          |          |     |     |     |                |      |
|     |     | ≲ 1      | α D(Π(cid:98))+α2 |       | .        |               |             |          |          |     |     |     |                |      |
κ

Sawarni, Jin, Whitehouse, Syrgkanis
Proof of Theorem 3.1 . We first show that π∗ ∈Π(cid:98). With probability at least 1−δ, we have
V (π)−V (π∗)≤V (π)−V (π∗)−(V(π)−V(π∗))
n (cid:98) n n (cid:98) n (cid:98)
(cid:112)
≤α E|f −f |+α2 (via Corollary A.3)
π∗ π(cid:98)
(cid:112)
≲α E |f −f |+α2 . (via Corollary A.4)
n π∗ π(cid:98)
Hence, π∗ ∈Π(cid:98) for an appropriate constant in Step 6 in Algorithm 1.
For the second EWM on Π(cid:101), let ϕ∗ ∈ Π(cid:101) be the policy that maximizes the true value V(p), and let ϕ be an
abstaining policy constructed from π (ϕ(x)=∗ if 1{π(x)̸=π(x)} and π(x) otherwise) where π satisfies
(cid:98) (cid:98)
D(Π(cid:98))
∥π−π∥ ≥ .
(cid:98) PX,1 2
Such a π exists by the definition of D(Π(cid:98)) and the triangle inequality. Since π and π
(cid:98)
are binary, by the definition
of f we have
π
(cid:12) (cid:18) (cid:19)(cid:12) (cid:20) (cid:18) (cid:19)(cid:21)
E|f π −f π(cid:98) |=κE(cid:12) (cid:12) (cid:12) (π(X)−π (cid:98) (X)) p Y ( D x) − Y 1− (1 p − ( D x) ) (cid:12) (cid:12) (cid:12) =κE 1{π(X)̸=π (cid:98) (X)} p Y ( D x) + Y 1− (1 p − ( D x) ) .
o o o o
Thus,
V(p)(ϕ∗)≥V(p)(ϕ)
(cid:20)(cid:18) (cid:19) (cid:18) (cid:19) (cid:21)
π(X)+π(X) YD π(X)+π(X) Y(1−D)
=E (cid:98) + 1− (cid:98) +p·1{π(X)̸=π(X)}
2 p (x) 2 1−p (x) (cid:98)
o o
(cid:20)(cid:18) (cid:19) (cid:18) (cid:19) (cid:21)
π(X)+π(X) YD π(X)+π(X) Y(1−D)
≥E (cid:98) + 1− (cid:98) +p·∥π−π∥
2 p
o
(x) 2 1−p
o
(x) (cid:98) PX,1
V(π)+V(π) p
= (cid:98) + D(Π(cid:98))
2 2
Further using Lemma A.7 we have
α(cid:113) α2
V(p)(ϕ∗)−V(π∗)≳p D(Π(cid:98))− D(Π(cid:98))+ .
κ κ
Since π maximizes V(p), using Lemma A.6 we get
(cid:101) n
(cid:113)
α D(Π(cid:98))+α2
V(p)(π)−V(p)(ϕ∗)≳− ,
(cid:101) κ
which implies
α(cid:113) α2
V(p)(π
(cid:101)
)−V(π∗)≳p D(Π(cid:98))−
κ
D(Π(cid:98))+
κ
. (11)
(cid:113)
Minimizing the quadratic with respect to D(Π(cid:98)),
α2
V(π∗)−V(p)(π)≲ ,
(cid:101) κ2p
(cid:113)
Finally, substituting α:= dlogn d +log δ 1 gives us the desired regret bound.
n
Proof of Proposition 3.3. Substituting p = 0 in Equation (11) and noting that D(Π(cid:98)) ≤ c for some constant c,
proves the result.

|           |     |        |               |     | Policy |          | Learning | with | Abstention |     |     |     |     |     |
| --------- | --- | ------ | ------------- | --- | ------ | -------- | -------- | ---- | ---------- | --- | --- | --- | --- | --- |
| Algorithm | 4   | Unkown | Propensities: |     | DR     | learner. |          |      |            |     |     |     |     |     |
1: Input: Samples{(X ,D ,Y )}n ,policyclassΠ,overlapκ,confidenceδ∈(0,1),bonusp,VCdimensiond,Propensity
|          |             |     | i i        | i i=1 |          |     |     |     |     |     |     |     |     |     |
| -------- | ----------- | --- | ---------- | ----- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| estimate | pˆ, Outcome |     | regression |       | estimate | gˆ. |     |     |     |     |     |     |     |     |
(cid:113)
|           |           | dlogn | +log    | 1      |           |     |           |      |     |     |     |     |     |     |
| --------- | --------- | ----- | ------- | ------ | --------- | --- | --------- | ---- | --- | --- | --- | --- | --- | --- |
| 2: Set:   | α ←       |       | d       | δ +Err | .         |     |           |      |     |     |     |     |     |     |
|           | DR        |       | n       |        | DR        |     |           |      |     |     |     |     |     |     |
| 3: Split: | Partition | the   | samples | into   | two sets  | of  | size n/2: | D ,D | .   |     |     |     |     |     |
|           |           |       |         |        |           |     |           | 1    | 2   |     |     |     |     |     |
| 4: EWM:   | π=argmax  |       | V       | (π)    | (computed |     | on D ).   |      |     |     |     |     |     |     |
|           | (cid:98)  |       | DR,n    |        |           |     | 1         |      |     |     |     |     |     |     |
π∈Π
| 5: Select     | near-optimal |             | policies:  |           |              |               |      |      |            |        |            |            |                   |     |
| ------------- | ------------ | ----------- | ---------- | --------- | ------------ | ------------- | ---- | ---- | ---------- | ------ | ---------- | ---------- | ----------------- | --- |
|               |              |             |            | (cid:110) |              |               |      |      | c (cid:16) |        | (cid:112)E |            | (cid:17)(cid:111) |     |
|               |              |             | Π(cid:98)← | π∈Π:      | V            | (π            | )−V  | (π)≤ |            | α 2 +α |            | |π −π|     | .                 |     |
|               |              |             |            |           |              | DR,n (cid:98) | DR,n |      | κ          | D R    | DR         | n (cid:98) |                   |     |
| 6: Abstention |              | projection: |            | For each  | π∈Π(cid:98), | define        |      |      |            |        |            |            |                   |     |
(cid:40)
|        |      |             |     | π′(X)=    |     | π(X), | if π(X)=π(X), |           | (cid:98) | ←{π′       |                |     |     |     |
| ------ | ---- | ----------- | --- | --------- | --- | ----- | ------------- | --------- | -------- | ---------- | -------------- | --- | --- | --- |
|        |      |             |     |           |     |       |               |           |          | Π(cid:101) | :π∈Π(cid:98)}. |     |     |     |
|        |      |             |     |           |     | ∗,    | otherwise,    |           |          |            |                |     |     |     |
| 7: EWM | with | abstention: |     | π∈argmax  |     | V(p)  | (π)           | (evaluate | V(p)     | on         | D ).           |     |     |     |
|        |      |             |     | (cid:101) |     | DR,n  |               |           | DR,n     |            | 2              |     |     |     |
π∈Π(cid:101)
| 8: Return | π. (cid:101) |        |     |             |     |            |     |     |         |     |        |     |     |     |
| --------- | ------------ | ------ | --- | ----------- | --- | ---------- | --- | --- | ------- | --- | ------ | --- | --- | --- |
| B Doubly  |              | Robust |     | Abstention: |     | Additional |     |     | Details | and | Proofs |     |     |     |
Algorithm 4 is identical in structure to the known–propensity version, with two key edits.
(i) Scores: every occurrenceof theoutcome Y in thevaluecomputations isreplaced by theDR pseudo–outcome
φ defined below, and we optimize the DR objectives V (·) and V(p) (·) in Steps 4 and 7.
| (cid:98)     |     |           |        |              |     |     |          | DR,n   |     | DR,n |     |     |     |     |
| ------------ | --- | --------- | ------ | ------------ | --- | --- | -------- | ------ | --- | ---- | --- | --- | --- | --- |
| (ii) Radius: | the | selection | radius | incorporates |     |     | nuisance | error, |     |      |     |     |     |     |
(cid:113)
dlogn+log1
|     |     |     |     |     | α   | ←   |     | d   | δ + | Err | ,   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | DR  |     | n   |     | DR  |     |     |     |     |
andthedisagreementbetweenwiththeEWME
| sothenear–optimalsetinStep5usesα |     |     |     |     |     |     |     |     |           |     |     |     | |π−π|. WhereErr |              |
| -------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --------------- | ------------ |
|                                  |     |     |     |     | DR  |     |     |     |           |     |     |     | n (cid:98)      | DR           |
|                                  |     |     |     |     |     |     |     |     | (cid:104) |     |     |     |                 | (cid:105)1/2 |
isanyupperboundonproducterrorinthenuisance: Err ≥ E (p(X)−p (X))2(cid:80)1 (g(d,X)−g (d,X))2 .
|     |     |     |     |     |     |     |     | DR  |     | (cid:98) | o   |     | d=0 (cid:98) o |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | -------------- | --- |
In practice, we simply increase the constant in Step 6 of Algorithm 1; when the nuisance product error is
(n−1/2),thisyieldsthesamerateasTheorem3.1.
| o p |     |     |     |     |     |     |     | Suchproductratesareacommonassumptioninthedoubly |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------------------------------------- | --- | --- | --- | --- | --- | --- |
robust literature (Foster and Syrgkanis, 2023) and hold for several function classes as discussed in (Foster and
Syrgkanis, 2023, Section 5 and Appendix E). Moreover, a natural choice of Err is the L error rates:
|     |     |     |     |     |     |     |     |     |     |     |     | DR  | 4   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:88)
|     |     |     |     | ∥p(X)−p  |     | (X)∥ | ·   | ∥g(d,X)−g |          |     | (d,X)∥ | .    |     |     |
| --- | --- | --- | --- | -------- | --- | ---- | --- | --------- | -------- | --- | ------ | ---- | --- | --- |
|     |     |     |     | (cid:98) | o   | PX,4 |     |           | (cid:98) | o   |        | PX,4 |     |     |
d∈{0,1}
The minimax L error rates are well-understood for many nonparametric classes of interest, such as smooth
4
classes (Stone, 1980, 1982), Holder classes (Lepskii, 1992), Besov classes (Donoho and Johnstone, 1998) and
| convex | function | classes | (Guntuboyina |     | and | Sen, | 2015). |     |     |     |     |     |     |     |
| ------ | -------- | ------- | ------------ | --- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- | --- |
Pseudo–outcomes and DR objectives. For d∈{0,1} and nuisance estimates g(d,x), p(x), define
|       |                 |     |           |                |                               |          |          |              |                                          |          |                 |           | (cid:98) (cid:98) |     |
| ----- | --------------- | --- | --------- | -------------- | ----------------------------- | -------- | -------- | ------------ | ---------------------------------------- | -------- | --------------- | --------- | ----------------- | --- |
|       |                 |     |           |                |                               |          | (cid:16) |              |                                          |          | (cid:17)(cid:0) |           | (cid:1)           |     |
|       |                 |     | φ(x,d,y)  |                | :=                            | g(d,x)   | +        | d·D +        | (1−d)·(1−D)                              |          | y−g(d,x)        |           | .                 |     |
|       |                 |     |           | (cid:98)       |                               | (cid:98) |          | p(cid:98)(x) | 1−p(cid:98)(x)                           |          |                 | (cid:98)  |                   |     |
| Under | g o (·,x)∈[0,1] |     | and p     | o (x)∈[κ,1−κ], |                               | the      | DR       | value        | functionals                              |          | are             |           |                   |     |
|       |                 |     | V         | (π)=E(cid:2)   | π(X)φ(X,1,Y)+(1−π(X))φ(X,0,Y) |          |          |              |                                          |          |                 | (cid:3) , |                   |     |
|       |                 |     | DR        |                |                               | (cid:98) |          |              |                                          | (cid:98) |                 |           |                   |     |
|       |                 |     |           |                | (cid:104)                     |          |          |              | (cid:0)φ(cid:98)(X,1,Y)+φ(cid:98)(X,0,Y) |          |                 |           | (cid:1)(cid:105)  |     |
|       |                 |     | V(p)(π)=E |                | 1{π                           | ̸=∗}     | (·)+1{π  | =∗}          |                                          |          |                 | +p        | ,                 |     |
|       |                 |     | DR        |                |                               |          |          |              |                                          |          | 2               |           |                   |     |
V(p)
Unlike the IPW case, V DR,n and are, in general, biased plug–ins; we control this bias by introducing
DR,n
Err (oranupperboundonit). Theconcentrationlemmasmirrortheknown–propensityproofs. Theresulting
DR

Sawarni, Jin, Whitehouse, Syrgkanis
bounds (e.g., Lemmas B.1 and B.2 and their abstention analog Lemma B.5) yield the same n,d,δ–dependence
as in the IPW case, up to constants. The bias induced by estimating nuisances in V and V(p) is quantified
DR,n DR,n
byLemmasB.4andB.6, whichboundthedriftfromV andV(p) intermsofErr andthepolicydisagreement.
DR
B.0.1 Proof of Theorem 3.5
Lemma B.1. For any policy π, with probability at least 1−δ,
c (cid:16) (cid:112) (cid:17)
|V (π∗)−V (π)−(V (π∗)−V (π))|≤ α E|π−π∗|+α2 .
DR DR DR,n DR,n κ
Proof. Define the DR score with fixed nuisances (or computed on a disjoint fold):
fDR(Z) := π(X)φ(X,1,Y)+ (cid:0) 1−π(X) (cid:1) φ(X,0,Y),
π (cid:98) (cid:98)
sothatV (π)=E[fDR(Z)]andV (π)=E [fDR(Z)]. UnderboundedoutcomesY ∈[0,1]andstrictoverlap
DR π DR,n n π
p (X)∈[κ,1−κ], each pseudo-outcome is a.s. bounded:
o
(cid:12) (cid:12) (cid:12) (cid:12) C
(cid:12)φ
(cid:98)
(X,1,Y)(cid:12), (cid:12)φ
(cid:98)
(X,0,Y)(cid:12) ≤
κ
a.s.
set B :=2/κ. Apply Lemma A.2 to the class
(cid:110) (cid:0) (cid:1) (cid:111)
F = z (cid:55)→π(x)φ(x,1,y)+ 1−π(x) φ(x,0,y): π ∈Π ,
Π (cid:98) (cid:98)
with γ =φ(·,1,·), γ =φ(·,0,·) and the fixed fDR. We obtain, with probability at least 1−δ,
1 (cid:98) 2 (cid:98) π∗
(cid:12) (cid:12)
(cid:12)
E(cid:2) f
π
D
∗
R−f
π
DR(cid:3) −E
n
(cid:2) f
π
D
∗
R−f
π
DR(cid:3) (cid:12) (cid:12)
(cid:12)
≤ c (cid:16) α (cid:113) BE(cid:12) (cid:12)f
π
D
∗
R−f
π
DR (cid:12) (cid:12)+Bα2 (cid:17) .
Since (cid:12) (cid:12)f π D ∗ R−f π DR (cid:12) (cid:12)≤B (cid:12) (cid:12)π∗−π (cid:12) (cid:12) pointwise, we have E|f π D ∗ R−f π DR|≤BE|π∗−π|, and the RHS becomes
(cid:112) c(cid:16) (cid:112) (cid:17)
α B2E|π∗−π|+Bα2 ≲ α E|π∗−π|+α2 ,
κ
which is the claim.
Lemma B.2. With probability at least 1−δ, for any f ,f ∈F the following inequalities hold:
π1 π2 Π
(cid:12) (cid:12) (cid:12) E n (cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12)−E(cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12) (cid:12) (cid:12) (cid:12) ≤c (cid:16) α (cid:113) E(cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12)+α2 (cid:17) ,
(cid:12) (cid:12) (cid:12) E n (cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12)−E(cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12) (cid:12) (cid:12) (cid:12) ≤c (cid:16) α (cid:113) E n (cid:12) (cid:12)π 1 −π 2 (cid:12) (cid:12)+α2 (cid:17) .
Proof. Apply Lemma A.2 to the class
Fid = (cid:110) z (cid:55)→π(x)·1+ (cid:0) 1−π(x) (cid:1) ·0: π ∈Π (cid:111) ,
Π
with γ ≡1, γ ≡0, hence B =1 and f (z)=π(x). Fix f with π∗ =π and take f with π =π ; then
1 2 π π∗ 2 π 1
|f (Z)−f (Z)| = |π (X)−π (X)| = 1{π (X)̸=π (X)}.
π1 π2 1 2 1 2
The two displayed bounds follow directly from Lemma A.2 (first with population square-root term, then with
the empirical one).
Lemma B.3. For any policy π, with probability at least 1−δ, we have
c (cid:16) (cid:112) (cid:17)
|V (π∗)−V (π)−(V (π∗)−V (π))|≤ α E |π−π∗|+α2 .
DR DR DR,n DR,n κ n
Proof. Combine Lemma B.1 with Lemma B.2 by replacing the population square-root term
(cid:112)E|π−π∗|
in
Lemma B.1 with its empirical counterpart via the second inequality of Lemma B.2.

Policy Learning with Abstention
Recall the definition,
(cid:40) (cid:41)1/2
Err := E (cid:104)(cid:0) pˆ(X)−p (X) (cid:1)2 (cid:88) (cid:0) gˆ(d,X)−g (d,X) (cid:1)2 (cid:105) .
DR o o
d∈{0,1}
Lemma B.4. For any two binary policies π ,π ∈Π,
1 2
(cid:0) V (π )−V (π ) (cid:1) − (cid:0) V(π )−V(π ) (cid:1) ≤ 2κ−1Err ∥π −π ∥ .
DR 1 DR 2 1 2 DR 1 2 PX,2
Proof. By the definitions of V and V,
DR
V (π)=E (cid:104) π(X) (cid:16) gˆ(1,X)+ 1{D=1}(cid:0) Y −gˆ(1,X) (cid:1)(cid:17)
DR pˆ(X)
+ (1−π(X))
(cid:16)
gˆ(0,X)+
1{D=0}(cid:0)
Y −gˆ(0,X)
(cid:1)(cid:17)(cid:105)
1−pˆ(X)
=E (cid:104) π(X) (cid:16) gˆ(1,X)+ po(X)(cid:0) g (1,X)−gˆ(1,X) (cid:1)(cid:17)
pˆ(X) o
+ (1−π(X))
(cid:16)
gˆ(0,X)+
1−po(X)(cid:0)
g (0,X)−gˆ(0,X)
(cid:1)(cid:17)(cid:105)
,
1−pˆ(X) o
V(π)=E(cid:2)
π(X)g (1,X)+(1−π(X))g (0,X)
(cid:3)
.
o o
Subtracting the two displays and taking the difference between π and π gives
1 2
(cid:0) (cid:1) (cid:0) (cid:1)
V (π )−V (π ) − V(π )−V(π )
DR 1 DR 2 1 2
=E (cid:104) (π −π )(X) (cid:16) 1− po(X) (cid:17)(cid:0) g (1,X)−gˆ(1,X) (cid:1)
1 2 pˆ(X) o
+(π −π )(X)
(cid:16)
1− 1−po(X)
(cid:17)(cid:0)
g (0,X)−gˆ(0,X)
(cid:1)(cid:105)
.
2 1 1−pˆ(X) o
Taking absolute values and using the triangle inequality,
···≤E (cid:104) |π 1 −π 2 |(X) (cid:12) (cid:12) (cid:12) 1− p pˆ o ( ( X X ) ) (cid:12) (cid:12) (cid:12) (cid:12) (cid:12)g o (1,X)−gˆ(1,X) (cid:12) (cid:12) (cid:105)
+E (cid:104) |π 1 −π 2 |(X) (cid:12) (cid:12) (cid:12) 1− 1 1 − − p pˆ o ( ( X X ) ) (cid:12) (cid:12) (cid:12) (cid:12) (cid:12)g o (0,X)−gˆ(0,X) (cid:12) (cid:12) (cid:105) .
By strict overlap, (cid:12) (cid:12)1− p
pˆ
o (cid:12) (cid:12)≤κ−1|pˆ−p
o
| and (cid:12) (cid:12)1− 1
1
−
−
p
pˆ
o (cid:12) (cid:12)≤κ−1|pˆ−p
o
|. Hence,
···≤κ−1E (cid:104) |π −π |(X)|pˆ−p | (cid:0) |g (1,X)−gˆ(1,X)|+|g (0,X)−gˆ(0,X)| (cid:1)(cid:105)
1 2 o o o
≤κ−1∥π −π ∥ (cid:16) E(cid:2) (pˆ−p )2(cid:0) |g (1,X)−gˆ(1,X)|+|g (0,X)−gˆ(0,X)| (cid:1)2(cid:3)(cid:17)1/2
1 2 PX,2 o o o
≤2κ−1∥π −π ∥ Err ,
1 2 PX,2 DR
using Cauchy–Schwarz and (a+b)2 ≤2(a2+b2). This proves the claim.
Lemma B.5. Let Π be a class of binary-valued functions with VC dimension d, and fix π ∈ Π. Construct the
(cid:98)
{0,1,∗}-valued class
(cid:40)
π(x), if π(x)=π(x),
π′(x) = (cid:98) (cid:98) Π(cid:101) = {π′ :π ∈Π}.
∗, otherwise,
Let D(Π):=sup
π1,π2∈Π
∥π
1
−π
2
∥
PX,1
. Then, with probability at least 1−δ, for every π′ ∈Π(cid:101),
(cid:12) (cid:12)V(p)(ϕ∗)−V(p)(π′) − (cid:0) V(p) (ϕ∗)−V(p) (π′) (cid:1)(cid:12) (cid:12) ≲ 1(cid:16) α (cid:112) D(Π)+α2 (cid:17) ,
DR DR DR,n DR,n κ
where ϕ∗ ∈argmax V(p)(π′).
π′∈Π(cid:101) DR

Sawarni, Jin, Whitehouse, Syrgkanis
Proof. Define the function class induced by the π (disagreement w.r.t. π):
(cid:101) (cid:98)
FDR = (cid:110) (x,d,y)(cid:55)→1{π(x)̸=π(x)} (cid:16) 1(cid:0) φ(x,1,y)+φ(x,0,y) (cid:1) +p (cid:17)
Π (cid:98) 2 (cid:98) (cid:98)
+1{π(x)=π(x)} (cid:0) π(x)φ(x,1,y)+(1−π(x))φ(x,0,y) (cid:1) : π ∈Π (cid:111) ,
(cid:98) (cid:98) (cid:98) (cid:98) (cid:98)
Sinceπisfixed,theindicatorclassH={1{π(x)=π(x)}:π ∈Π}hasVCdimensiond. Underboundedoutcomes
(cid:98) (cid:98)
and strict overlap, the DR scores are a.s. bounded by a constant factor of 1/κ, so for any f ,f ∈FDR,
π1 π2 Π
E(cid:12)
(cid:12)f π1 −f π2
(cid:12)
(cid:12) ≤ c
E(cid:2)1{π
1 (X)̸=π 2 (X)}
(cid:3)
= c ∥π 1 −π 2 ∥ PX,1 ≤ c D(Π),
Applying Lemma A.2 to FDR (with the fixed comparator f and boundedness constant folded into 1/κ) yields,
Π ϕ∗
uniformly over π′ ∈Π(cid:101),
(cid:12) (cid:12) Ef ϕ∗ −Ef π′ − (E n f ϕ∗ −E n f π′ ) (cid:12) (cid:12) ≲ κ 1(cid:16) α (cid:113) E|f ϕ∗ −f π′ |+α2 (cid:17) .
Using E|f −f |≲D(Π) and identifying Ef =V(p)(π′), E f =V(p) (π′) completes the proof.
ϕ∗ π′ π′ DR n π′ DR,n
Lemma B.4 implies that any near-optimal policy under V must also be near-optimal under V.
DR
Lemma B.6. Let π′,π′ be abstaining policies obtained using disagreement with respect to a fixed reference π,
1 2 (cid:98)
from binary policies π ,π ∈Π. Then
1 2
(cid:12) (cid:12)
(cid:12)(cid:0) V(p)(π′)−V(p)(π′) (cid:1) − (cid:0) V(p)(π′)−V(p)(π′) (cid:1)(cid:12) ≤ κ−1Err ∥π −π ∥ .
(cid:12) DR 1 DR 2 1 2 (cid:12) DR 1 2 PX,2
Proof. For any abstaining policy π′, define
∆(p)(π′) := V(p)(π′)−V(p)(π′).
DR
Condition on X =x. The DR–minus–truth discrepancy at x is a linear combination of the two nuisance errors
with coefficients determined by the action selected by π′(x):
∆(p)(π′ |X =x)=
  (cid:16)
(cid:16)
1
1−
− p
1
pˆ
−
o ( ( x
p
x )
o
)
(
(cid:17)
x)
(cid:0)
(cid:17)
g o
(cid:0)
(
g
1,
(
x
0
)
,x
−
)
g
−
ˆ(1
gˆ
,
(
x
0
)
,
(cid:1)
x
,
) (cid:1) ,
π
π
′
′
(
(
x
x
)
)
=
=
1
0
,
,
1−pˆ(x) o

2
1 (cid:104)(cid:16) 1− p
pˆ
o
(
(
x
x
)
) (cid:17)(cid:0) g
o
(1,x)−gˆ(1,x) (cid:1) + (cid:16) 1− 1
1
−
−
p
pˆ
o
(
(
x
x
)
) (cid:17)(cid:0) g
o
(0,x)−gˆ(0,x) (cid:1)(cid:105) , π′(x)=∗.
By strict overlap,
(cid:12) (cid:12) (cid:12) (cid:12)
(cid:12)1− po(cid:12), (cid:12)1− 1−po(cid:12) ≤ κ−1|pˆ−p |.
(cid:12) pˆ(cid:12) (cid:12) 1−pˆ(cid:12) o
Hence, for any x,
(cid:12) (cid:12)∆(p)(π 1 ′|X=x)−∆(p)(π 2 ′|X=x) (cid:12) (cid:12) ≤ κ−1|pˆ(x)−p o (x)|1 2 (cid:88) (cid:12) (cid:12)g o (d,x)−gˆ(d,x) (cid:12) (cid:12) · 1{π 1 ′(x)̸=π 2 ′(x)}.
d∈{0,1}
Taking expectations and applying Cauchy–Schwarz,
E (cid:104)(cid:12) (cid:12)∆(p)(π 1 ′)−∆(p)(π 2 ′) (cid:12) (cid:12) (cid:105) ≤κ−1 E (cid:104) 1{π 1 ′ ̸=π 2 ′} |pˆ−p o | 2 1 (cid:88) (|g o (d,X)−gˆ(d,X)|) (cid:105)
d
≤κ−1 ∥1{π′ ̸=π′}∥ (cid:16) E(cid:2) (pˆ−p )2(cid:0)1 (cid:88) |g (d,X)−gˆ(d,X)| (cid:1)2(cid:3)(cid:17)1/2
1 2 PX,2 o 2 o
d
≤κ−1 ∥1{π′ ̸=π′}∥ Err .
1 2 PX,2 DR
Finally, by the disagreement–projection construction, 1{π′ ̸=π′} = 1{π ̸=π } = |π −π |. This yields the
1 2 1 2 1 2
stated bound.

Policy Learning with Abstention
Lemma B.7. Fix a reference policy π ∈Π and any binary policy π ∈Π. Let π′ be the abstention projection of
(cid:98)
π w.r.t. π, i.e.,
(cid:98)
(cid:40)
π(x), π(x)=π(x),
π′(x)= (cid:98)
∗, otherwise.
Then
(cid:12) (cid:12)(cid:0) V(p)(π′)−V (π∗) (cid:1) − (cid:0) V(p)(π′)−V(π∗) (cid:1) (cid:12) (cid:12) ≤ κ−1Err (cid:16) ∥π−π∗∥ +∥π−π∗∥ (cid:17) .
(cid:12) DR DR (cid:12) DR PX,2 (cid:98) PX,2
Proof. Define the DR–truth discrepancies ∆(p)(π˜):=V(p)(π˜)−V(p)(π˜) and ∆(π˜):=V (π˜)−V(π˜). Introduce
DR DR
the projection of π∗ onto {0,1,∗} via π, denoted π∗′, by
(cid:98)
(cid:40)
π∗(x), π∗(x)=π(x),
π∗′ (x)= (cid:98)
∗, otherwise.
Add and subtract V(p)(π∗′) and V(p)(π∗′):
DR
(cid:0) V(p)(π′)−V (π∗) (cid:1) − (cid:0) V(p)(π′)−V(π∗) (cid:1) = (cid:16) ∆(p)(π′)−∆(p)(π∗′ ) (cid:17) + (cid:16) ∆(p)(π∗′ )−∆(π∗) (cid:17) .
DR DR
(cid:124) (cid:123)(cid:122) (cid:125) (cid:124) (cid:123)(cid:122) (cid:125)
(A) (B)
For (A), apply Lemma B.6 to the pair (π′,π∗′), which are the abstention projections of (π,π∗) w.r.t. the same
π:
(cid:98)
(A) ≤ κ−1Err ∥π−π∗∥ .
DR PX,2
For(B),π∗′ andπ∗ differonlyon{x:π∗(x)̸=π(x)}. WeagaininvokeLemmaB.6butwesetπ∗ atthereference
(cid:98)
policy (denoted as π in Lemma B.6), π = π, π = π∗ and note that π∗ never disagrees with itself and hence
(cid:98) 1 (cid:98) 2
(V(p)(π′)=V(π )). Hence we get,
2 2
(B) ≤ κ−1Err ∥π−π∗∥ .
DR (cid:98) PX,2
Summing the two bounds gives the claim.
Lemma B.8. With probability at least 1−δ, the optimal policy π∗ belongs to Π(cid:98) constructed in Step 5.
Proof. Recall π =argmax V (π). By Lemma B.1 and Lemma B.4, for any π ∈Π,
(cid:98) π∈Π DR,n
V(π∗)−V(π)≤ (cid:0) V (π∗)−V (π) (cid:1) +c κ−1 (cid:16) α (cid:112) E|π−π∗|+α2 (cid:17)
(cid:98) DR DR (cid:98)
≤ (cid:0) V (π∗)−V (π) (cid:1) +c κ−1 (cid:16) α (cid:112) E|π−π∗|+α2 (cid:17) +c κ−1Err ∥π∗−π∥ .
DR,n DR,n (cid:98) DR PX,2
Since π,π∗ are binary, ∥π∗−π∥ =
(cid:112)E|π−π∗|.
Hence
PX,2
V(π∗)−V(π)≤ (cid:0) V (π∗)−V (π) (cid:1) +c κ−1 (cid:16) (Err +α) (cid:112) E|π−π∗|+α2 (cid:17) . (12)
(cid:98) DR,n DR,n (cid:98) DR
Because V(π∗)−V(π)≥0, rearranging (12) gives
(cid:98)
(cid:16) (cid:112) (cid:17)
V (π)−V (π∗)≲κ−1 (Err +α) E|π−π∗|+α2
DR,n (cid:98) DR,n DR
(cid:16) (cid:112) (cid:17)
≲κ−1 (Err +α) E |π−π∗|+Err2 +α2 (by Lemma B.2)
DR n DR
(cid:16) (cid:112) (cid:17)
≲κ−1 α E |π−π∗|+α2 ,
DR n DR
(cid:113)
where α DR = dlogn d n +log δ 1 +Err DR . Choosing the constant in Step 5 accordingly shows that π∗ ∈Π(cid:98).

Sawarni, Jin, Whitehouse, Syrgkanis
Lemma B.9. With probability at least 1−δ, every π ∈Π(cid:98) satisfies
1(cid:16) (cid:113) (cid:17)
V
DR
(π∗)−V
DR
(π) ≲
κ
α
DR
D(Π(cid:98))+α
D
2
R
,
where D(Π(cid:98)):=sup
π1,π2∈Π(cid:98)
∥π
1
−π
2
∥
PX,1
.
Proof. Fix π ∈Π(cid:98). By Lemma B.1, on a 1−δ event,
V (π∗)−V (π) ≤ (cid:0) V (π∗)−V (π) (cid:1) + c(cid:16) α (cid:112) E|π−π∗|+α2 (cid:17) .
DR DR DR,n DR,n κ
Since π maximizes V , V (π∗)−V (π)≤0, hence
(cid:98) DR,n DR,n DR,n (cid:98)
V (π∗)−V (π) ≤ (cid:0) V (π)−V (π) (cid:1) + c(cid:16) α (cid:112) E|π−π∗|+α2 (cid:17) .
DR DR DR,n (cid:98) DR,n κ
By the definition of Π(cid:98) (Step 5),
c(cid:16) (cid:112) (cid:17)
V (π)−V (π) ≤ α2 +α E |π−π| .
DR,n (cid:98) DR,n κ DR DR n (cid:98)
Combining the last two displays,
c(cid:16) (cid:112) (cid:112) (cid:17)
V (π∗)−V (π) ≤ α2 +α E |π−π|+α E|π−π∗|+α2 .
DR DR κ DR DR n (cid:98)
Because π,π
(cid:98)
,π∗ ∈ Π(cid:98), we have
√
E|π
(cid:98)
− π|
√
≤ D
√
(Π(cid:98)) and E|π − π∗| ≤ D(Π(cid:98)). Using Lemma B.2, the fact that
|π−π|∈[0,1], and the bound a+b≤ a+ b, we obtain
(cid:98)
(cid:113)
(cid:112) (cid:112)
E
n
|π
(cid:98)
−π| ≤ E|π
(cid:98)
−π|+c α ≤ D(Π(cid:98))+c α.
Since α≤α , we conclude
DR
1(cid:16) (cid:113) (cid:17)
V
DR
(π∗)−V
DR
(π) ≲
κ
α
DR
D(Π(cid:98))+α
D
2
R
,
as claimed.
Proof of Theorem 3.5. Let ϕ∗ ∈ Π(cid:101) be the policy that maximizes V(p)(·). We follow a similar proof idea to the
DR
known propensity proof. Let ϕ be a policy such that ∥π−π∥ ≥ D(Π(cid:98)) . We have that
(cid:98) PX,1 2
V(p)(ϕ∗)≥V(p)(ϕ)
DR DR
(cid:20)
π(X)+π(X)
=E (cid:98) φˆ(X,1,Y)
2
(cid:18) (cid:19)
π(X)+π(X)
+ 1− (cid:98) φˆ(X,0,Y)
2
(cid:21)
+pE[1{π(X)̸=π(X)}]
(cid:98)
≥ 1(cid:0) V(p)(π)+V(p)(π) (cid:1) +pE|π(X)−π(X)|
2 DR DR (cid:98) (cid:98)
= 1(cid:0) V (π)+V (π) (cid:1) +pE|π(X)−π(X)| (since π,π are binary)
2 DR DR (cid:98) (cid:98) (cid:98)
p (cid:18) (cid:113) (cid:19)
≥V
DR
(π∗)+
2
D(π
(cid:98)
)−cκ−1 α
DR
D(Π(cid:98))+α
D
2
R
Where the lastinequalityuses the fact that π∗ ∈Π(cid:98) (Lemma B.8)and Lemma B.9. Moreoversince, π
(cid:101)
maximizes
V(p) , via Lemma B.5 we have
DR,n
(cid:18) (cid:113) (cid:19)
V
D
(p
R
)(π
(cid:101)
)≳V(p)(ϕ∗)−κ−1 α
DR
D(Π(cid:98))+α
D
2
R

Policy Learning with Abstention
Combining with the second last inequality we get
(cid:18) (cid:113) (cid:19) p
V
DR
(π∗)−V
D
(p
R
)(π
(cid:101)
)≲cκ−1 α
DR
D(Π(cid:98))+α
D
2
R
−
2
D(Π(cid:98))
Now we finally invoke Lemma B.7 to get
(cid:18) (cid:113) (cid:19) (cid:16) (cid:17) p
V(π∗)−V(p)(π
(cid:101)
)≲cκ−1 α
DR
D(Π(cid:98))+α
D
2
R
+Err
DR
∥π−π∗∥
PX,2
+∥π
(cid:98)
−π∗∥
PX,2
−
2
D(Π(cid:98))
(cid:18) (cid:113) (cid:19) (cid:113) p
≲cκ−1 α
DR
D(Π(cid:98))+α
D
2
R
+Err
DR
D(Π(cid:98))−
2
D(Π(cid:98))
(cid:113) (cid:113)
Finally, absorbing the second term into α
DR
D(Π(cid:98)), and maximizing the the quadratic wrt D(Π(cid:98)) we get
α2
V(π∗)−V(p)(π)≲ DR.
(cid:101) κ2p
C Missing proofs from Section 4
C.1 Proofs of Theorems 4.1 and 4.2
Recallthattheprocedurehastwophases. InPhase1werunAlgorithm1asablackboxtoobtainanabstaining
policy π. In Phase 2 we learn a (non-abstaining) policy on the region where π abstains, X ⊆ X, either by
(cid:101) (cid:101) rem
EWM(whenthecombinatorialdiameterisfinite)orviaaCATEoracle;denotethispolicybyϕ. Thefinalpolicy
is the mixture
(cid:40)
ϕ(x), x∈X ,
π (x)= rem
final
π(x), x∈/ X .
(cid:101) rem
For any policy π, let V(π | X ) and V(π | Xc ) denote its value contributions on the abstention and non-
rem rem
abstention regions, respectively:
V(π;X
):=E(cid:2)1{X
∈X }
(cid:0)
π(X)Y(1)+(1−π(X))Y(0)
(cid:1)(cid:3)
,
rem rem
V(π;Xc ):=E(cid:2)1{X ∈/ X } (cid:0) π(X)Y(1)+(1−π(X))Y(0) (cid:1)(cid:3) ,
rem rem
so that V(π)=V(π;X )+V(π;Xc ).
rem rem
Hence the value of the final policy is
V(π )=V(π;Xc )+V(ϕ;X )
final (cid:101) rem rem
=V(π;Xc )+V(πB;X ) + V(ϕ;X )−V(πB;X ).
(cid:101) rem rem rem rem
(cid:124) (cid:123)(cid:122) (cid:125) (cid:124) (cid:123)(cid:122) (cid:125)
(A) (B)
Where πB is the Bayes optimal policy. Further, we can write (A) as
(A)=E (cid:104) 1{π(X)̸=∗}(π(X)Y(1)+(1−π(X))Y(0)) (cid:105) +E (cid:104) 1{π(X)=∗} (cid:0) πB(X)Y(1)+(1−πB(X))Y(0) (cid:1)(cid:105)
(cid:101) (cid:101) (cid:101) (cid:101)
(cid:104) (cid:105) (cid:20) (cid:18) Y(1)+Y(0) |τ (X)| (cid:19)(cid:21)
=E 1{π(X)̸=∗}(π(X)Y(1)+(1−π(X))Y(0)) +E 1{π(X)=∗} + o
(cid:101) (cid:101) (cid:101) (cid:101) 2 2
(since π (x)=1{τ (x)>0})
B o
(cid:104) (cid:105) (cid:20) (cid:18) Y(1)+Y(0) h (cid:19)(cid:21)
≥E 1{π(X)̸=∗}(π(X)Y(1)+(1−π(X))Y(0)) +E 1{π(X)=∗} +
(cid:101) (cid:101) (cid:101) (cid:101) 2 2
(margin condition (3))
=Vp(π)
(cid:101)

Sawarni, Jin, Whitehouse, Syrgkanis
Where V(p) is the abstention value with p= h.
2
Hence, we can now write the regret of π as
final
V(π∗)−V(π )≤V(π∗)−V(p)(π)−(B)
final (cid:101)
dlogn +log1
≲ d δ −(B) (via Theorem 3.1)
pnκ2
In the remainder of this section, we will focus on proving bounds for (B). Conditioning on the first phase makes
X fixed(measurablew.r.t.D ∪D ),soanalysisonthethirdsplit(i.e. boundson(B))treatsitasnonrandom.
rem 1 2
Finally, the third split has size m ( m = n/3) and with ρ := P(X ∈ X ) and N := (cid:80)m 1{X ∈X } ∼
rem i=1 i rem
Bin(m,ρ), applying chernoff bound we get
(cid:113)
N ≥ mρ − 2mρ log1 with probability at least 1−δ.
δ
If ρ< 8log(1/δ), we obtain a trivial bound on (B):
m
−(B)=V(πB;X )−V(ϕ;X )=E (cid:104) 1{X ∈X } (cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:105)
rem rem rem
=E (cid:104)(cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:12) (cid:12)X ∈X
rem
(cid:105) P(X ∈X
rem
)
≤P(X ∈X ) (bounded Y)
rem
8log(1/δ) 8log(1/δ)
= ρ ≤ ≲ ,
m n
in which case the conclusions of Theorems 4.1 and 4.2 follow immediately.
Otherwise, when ρ≥ 8log(1/δ), the Chernoff bound implies that with probability at least 1−δ,
m
mρ n
N ≥ = P{X ∈X }. (13)
2 6 rem
Proof of Theorem 4.1 By finite combinatorial diameter D, the set of points on which policies in Π can
disagree has size at most D; since X collects (projected) disagreements w.r.t. π, we have |X |≤D, hence
rem (cid:98) rem
the number of labelings on X
rem
is 2|Xrem| ≤ 2D, so we may run EWM over the finite class Π
rem
(all 2|Xrem|
labelings) and, in particular, the Bayes rule restricted to X , πB(x)=1{τ (x)>0}, belongs to Π .
rem o rem
V(πB;X )−V(ϕ;X )=E (cid:104) 1{X ∈X } (cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:105)
rem rem rem
=E (cid:104)(cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:12) (cid:12)X ∈X
rem
(cid:105) P(X ∈X
rem
)
HencewecaninvokeTheorem2.3ofKitagawaandTetenov(2018),whichestablishesfastratesforpolicylearning
under a (soft) margin condition. Our setting imposes a hard margin, which is a special case of theirs (formally,
take the soft–margin parameter α→∞). In fact, for a finite policy class, one may use the Bernstein inequality
for each policy and union bound, instead of using uniform bounds for VC classes. We obtain using (13):
E (cid:104)(cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:12) (cid:12)X ∈X
rem
(cid:105) ≲ lo
κ
g
2
2
h
δ D
nP{X
1
∈X }
rem
Hence, we finally get,
D+log1
V(πB;X )−V(ϕ;X )≲ δ
rem rem κ2hn

Policy Learning with Abstention
Proof of Theorem 4.2 We start from the decomposition over the abstention region:
V(πB;X )−V(ϕ;X )=E (cid:104) 1{X ∈X } (cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1)(cid:105)
rem rem rem
=E (cid:104)(cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1) (cid:12) (cid:12) X ∈X rem (cid:105) P(X ∈X rem ). (14)
Since πB(x)=1{τ (x)>0} and ϕ(x)=1{τ(x)>0}, we can write
o (cid:98)
E (cid:104)(cid:0) πB(X)−ϕ(X) (cid:1)(cid:0) Y(1)−Y(0) (cid:1) (cid:12) (cid:12) X ∈X rem (cid:105) =E (cid:104) 1{sign(τ o (X))̸=sign(τ (cid:98) (X))} |τ o (X)| (cid:12) (cid:12) X ∈X rem (cid:105) .
By the hard margin assumption |τ (X)| ≥ h, whenever the signs of τ and τ disagree, they are bound to be
o o (cid:98)
separated by at least h gap.
(cid:20) (cid:12) (cid:21)
E 1{sign(τ
o
(X))̸=sign(τ
(cid:98)
(X))} |τ
o
(X)| (cid:12) (cid:12)X ∈X
rem
(cid:12)
(cid:20) (cid:12) (cid:21)
=E 1{sign(τ
o
(X))̸=sign(τ
(cid:98)
(X))} 1{|τ
(cid:98)
(X)−τ
o
(X)|≥h} |τ
o
(X)| (cid:12) (cid:12)X ∈X
rem
(cid:12)
Further we write
(cid:20) (cid:12) (cid:21)
E 1{sign(τ
o
(X))̸=sign(τ
(cid:98)
(X))}1{|τ
(cid:98)
(X)−τ
o
(X)|≥h} |τ
o
(X)| (cid:12) (cid:12)X ∈X
rem
(cid:12)
(cid:20) (cid:12) (cid:21)
≤E 1{|τ
(cid:98)
(X)−τ
o
(X)|≥h} |τ
(cid:98)
(X)−τ
o
(X)| (cid:12) (cid:12)X ∈X
rem
(cid:12)
To bound the last expectation, use the elementary inequality 1{|u|≥a} |u| ≤ u2 for all u∈R, a>0.
a
(cid:20) (cid:12) (cid:21) (cid:20) (cid:12) (cid:21)
E 1{|τ (cid:98) (X)−τ o (X)|≥h} |τ (cid:98) (X)−τ o (X)| (cid:12) (cid:12) (cid:12) X ∈X rem ≤ h 2 E (τ (cid:98) (X)−τ o (X))2 (cid:12) (cid:12) (cid:12) X ∈X rem
c
≲ δ (n P(X ∈X ))−2β (15)
h rem
The last inequality follows via (13) and CATE Oracle rate. Next, we bound the mass of the abstention region.
By construction of X
rem
there exists π ∈Π(cid:98) such that 1{X ∈X
rem
}=1{π(X)̸=π
(cid:98)
(X)}.
P(X ∈X )=E[1{π(X)̸=π(X)}]
rem (cid:98)
=E(cid:2)1(cid:8) π(X)̸=πB(X) (cid:9)(cid:3) +E(cid:2)1(cid:8) π(X)̸=πB(X) (cid:9)(cid:3)
(cid:98)
≤ 1 (cid:0) E (cid:2)1(cid:8) π(X)̸=πB(X) (cid:9) h (cid:3) +E(cid:2)1(cid:8) π(X)̸=πB(X) (cid:9) h (cid:3)(cid:1)
h (cid:98)
≤ 1 (cid:0) E (cid:2)1(cid:8) π(X)̸=πB(X) (cid:9) |τ (X)| (cid:3) +E(cid:2)1(cid:8) π(X)̸=πB(X) (cid:9) |τ (X)| (cid:3)(cid:1)
h o (cid:98) o
= 1 (cid:0) V(πB)−V(π)+V(πB)−V(π) (cid:1)
h (cid:98)
1 (cid:16) α(cid:17)
≲ V(π∗(X))−V(πB(X))+
h κ
using |τ
o
| ≥ h and that π
(cid:98)
,π belong in the almost optimal policy set Π(cid:98) (so V(π∗)−V(π
(cid:98)
) ≲ α/κ with α =
(cid:114)
n 1
1 dlog d +log δ.
κ n
Finally, insert (15) into (14) and expand the right–hand side using the bound on P(X ∈ X ). Collecting the
rem
terms arising from (i) V(p) regret, (ii) the oracle CATE estimation on X and the bound on P(X ∈ X )
rem rem
yields the three contributions Reg ,Reg ,Reg stated in the theorem.
1 2 3

|           |     |                |     |     | Sawarni, | Jin, | Whitehouse, |     | Syrgkanis |     |     |
| --------- | --- | -------------- | --- | --- | -------- | ---- | ----------- | --- | --------- | --- | --- |
| C.2 Proof |     | of Proposition |     | 4.3 |          |      |             |     |           |     |     |
We show that the policy abstention setting that we introduced has a natural relationship with distributionally
robust policy learning. Specifically, consider a setting where the true data distribution of (Y(0),Y(1)) | X is
different from our training data. This would happen when our observational data is outdated and cannot reflect
the true effect of the current treatment of interest. For instance, we may want to find an optimal subpopulation
for up-to-date vaccination, but we only have outcome data for an older version of the vaccine, that might be
| close to | but different |     | from | the potential | outcomes |     | of the | latest | vaccine. |     |     |
| -------- | ------------- | --- | ---- | ------------- | -------- | --- | ------ | ------ | -------- | --- | --- |
While deterministic policies are optimal without such an outcome distribution shift, they can be problematic
otherwise. Intuitively,deterministicpoliciestendto“putalleggsinonebasket”,renderingthemmorevulnerable
toanypotentialsystematicshiftofthepotentialoutcomes. Tomathematicallyformulatethisintuition,weassume
the true potential outcome distribution lies in some W -ball of the distribution that generates our observations,
1
i.e.
|     |     |     |     |     | P       | (P      | ):={P:W |     | (P,P    |      |     |
| --- | --- | --- | --- | --- | ------- | ------- | ------- | --- | ------- | ---- | --- |
|     |     |     |     |     | test ∈P | α train |         |     | 1 train | )≤α} |     |
(P
and we would like to maximize the worst case value of a policy induced by the ambiguity set P α train ).
E[Y(d)
Proof of Proposition 4.3. Fix X and write µ d (x) = | X = x], d ∈ {0,1}, and define, for a policy
| π˜ :X →{0,1,∗}, |     | the | conditional |                             | reward at         | x by |     |                  |         |        |     |
| --------------- | --- | --- | ----------- | --------------------------- | ----------------- | ---- | --- | ---------------- | ------- | ------ | --- |
|                 |     |     |             | r π˜ (x)=1{π˜(x)̸=∗}[π˜(x)µ |                   |      |     | 1 (x)+(1−π˜(x))µ |         | 0 (x)] |     |
|                 |     |     |             |                             | +1{π˜(x)=∗}·0.5(µ |      |     | 0 (x)+µ          | 1 (x)); |        |     |
let P (P ) = {P : W (P,P ) ≤ α} with the W ball taken on the (Y(0),Y(1)) coordinates and the
| α          | train |     | 1   | train  |        |          |          | 1    |         |          |     |
| ---------- | ----- | --- | --- | ------ | ------ | -------- | -------- | ---- | ------- | -------- | --- |
|            |       | P∗, |     | V(π)=E |        |          |          |      |         |          |     |
| X-marginal | fixed | at  | so  |        | [r     | (X)] and |          |      |         |          |     |
|            |       |     | X   |        | P π    |          |          |      |         |          |     |
|            |       |     |     |        |        |          | (cid:20) |      |         | (cid:21) |     |
|            |       |     |     |        | V(π)=E |          |          | E    |         |          |     |
|            |       |     |     |        | min    | P∗       | min      | P [r | π (X)|X | =x] .    |     |
|            |       |     |     | P∈Pα   |        |          | X PX(x)  |      |         |          |     |
By Kantorovich–Rubinstein duality for the ℓ 1 ground metric on (Y(0),Y(1)), for any affine g(u,v)=au+bv we
have
|     |     |     |     | inf | E   | [g(Y(0),Y(1))]=E |     |     | [g]−α∥(a,b)∥ |     | .   |
| --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | ------------ | --- | --- |
|     |     |     |     |     |     | P                |     |     | Ptrain       |     | ∞   |
W1(P,Ptrain)≤α
| Apply this | pointwise |              | at x with | g   | chosen according     |     | to π(x), | this | becomes |     |     |
| ---------- | --------- | ------------ | --------- | --- | -------------------- | --- | -------- | ---- | ------- | --- | --- |
|            |           | π(x)E[Y(1)|X |           |     | =x]+(1−π(x))E[Y(0)|X |     |          |      |         |     |     |
=x]−αmax{π(x),1−π(x)}.
Since this is a linear function on [0,0.5] and [0.5,1], it must attains maximum value in {0,0.5,1}. If π(x) = 1
then g(u,v) = v and ∥(0,1)∥ ∞ = 1, if π(x) = 0 then g(u,v) = u and ∥(1,0)∥ ∞ = 1, and if π(x) = 0.5 then
| g(u,v)=0.5(u+v) |     | and | ∥(0.5,0.5)∥ |     | =0.5; | hence | for every | x,  |     |     |     |
| --------------- | --- | --- | ----------- | --- | ----- | ----- | --------- | --- | --- | --- | --- |
∞
E
|     |     | min | P   | [r π (X)|X | =x]=1{π(x)̸=0.5}[π(x)µ |     |     |     | 1 (x)+(1−π(x))µ |     | 0 (x)−α] |
| --- | --- | --- | --- | ---------- | ---------------------- | --- | --- | --- | --------------- | --- | -------- |
PX(x)
|        |             |      |                        |        |     | +1{π(x)=0.5}[0.5(µ    |          |     | (x)+µ              | (x))−α/2] |        |
| ------ | ----------- | ---- | ---------------------- | ------ | --- | --------------------- | -------- | --- | ------------------ | --------- | ------ |
|        |             |      |                        |        |     |                       |          |     | 0                  | 1         |        |
|        |             |      |                        |        |     | =1{π˜(x)̸=0.5}[π˜(x)µ |          |     | (x)+(1−π˜(x))µ     |           | (x)−α] |
|        |             |      |                        |        |     |                       |          |     | 1                  |           | 0      |
|        |             |      |                        |        |     | +1{π˜(x)=∗}[0.5(µ     |          |     | (x)+µ              | (x))−α/2] |        |
|        |             |      |                        |        |     |                       |          |     | 0                  | 1         |        |
| Taking | expectation | over | X                      | yields |     |                       |          |     |                    |           |        |
|        |             | min  | V(π)=E[1{π˜(X)̸=∗}(π˜µ |        |     |                       | +(1−π˜)µ |     | )+1{π˜(X)=∗}·0.5(µ |           | +µ )]  |
|        |             |      |                        |        |     |                       | 1        |     | 0                  |           | 0 1    |
P∈Pα
−α·P(π˜(X)̸=∗)−(α/2)·P(π˜(X)=∗).
| Comparing | with | the            | abstention | objective |         |         |     |        |           |     |          |
| --------- | ---- | -------------- | ---------- | --------- | ------- | ------- | --- | ------ | --------- | --- | -------- |
|           |      | V(p)(π)=E[1{π˜ |            |           | ̸=∗}(πµ | +(1−π)µ |     | )+1{π˜ | =∗}(0.5(µ |     | +µ )+p)] |
|           |      |                |            |           |         | 1       |     | 0      |           | 0   | 1        |
V(α/2)(π)−α,
at p = α/2 gives min P∈Pα V(π) = because the difference at each x is α in both the non-abstain
| case (no | bonus | vs −α) | and | the abstain | case | (+α/2 | vs −α/2). |     |     |     |     |
| -------- | ----- | ------ | --- | ----------- | ---- | ----- | --------- | --- | --- | --- | --- |

|                  |            |                   | Policy Learning with     | Abstention        |      |
| ---------------- | ---------- | ----------------- | ------------------------ | ----------------- | ---- |
|                  |            | Figure            | 3: Mean value difference | under abstention. |      |
|                  |            | Figure 4: Winning | rate of Algorithm        | 1 compared with   | EWM. |
| D Experiment     |            | Details           |                          |                   |      |
| In this section, | we provide | further details   | of the experiments.      |                   |      |
| D.1 Policy       | Learning   | with Abstention   |                          |                   |      |
Experimental setting. WestudyAlgorithm1onsyntheticpolicylearningproblemswithknowngroundtruth.
For each problem instance, X are drawn i.i.d. (standard normal), treatment is assigned with an X-dependent
logistic propensity in [0.1,0.9], and observed outcomes are Y = Y(D)+ϵ that lie in [0,1]. We consider three
reward regimes (linear, nonlinear, complex), multiple noise levels, and a range of feature dimensions and sample
sizes.
Policy class and hyperparameters. The base class Π contains simple threshold policies (including
linear-threshold with intercept). We follow Algorithm 1 and select an empirical-welfare maximizer from Π.
Algorithm parameters are set to be κ=0.1, confidence δ =0.05, and abstention bonus p=0.05.
Evaluation protocol. For each configuration we report: (i) Monte-Carlo ground-truth V(p)(π) computed
with many draws; (ii) IPW estimates on observed data; (iii) abstention rate. We run multiple replications per
| configuration | to produce | reliable results. |     |     |     |
| ------------- | ---------- | ----------------- | --- | --- | --- |
From Figures 3 and 4, we can see that under all parameter configurations, abstention beats EWM in most
instances, with positive mean difference relative to EWM, indicating its superiority.
| D.2 Safe | Policy Learning |     |     |     |     |
| -------- | --------------- | --- | --- | --- | --- |
We evaluate safe policy improvement methods that must avoid degrading a fixed baseline ω. Experiments are
| conducted | under varying | reward variance | and baseline optimality | gap. |     |
| --------- | ------------- | --------------- | ----------------------- | ---- | --- |
Data-generating process. For each dataset we sample X ∼ U[0,1]d(d = 5). The CATE is chosen to be
N(0,σ2);
τ(X) = 2(X 1 +X 2 −1); and the potential outcomes are Y(0) = X 3 +ϵ,Y(1) = Y(0)+τ(X),ϵ ∼
treatmentD ∼Bernoulli(p(X)),withp(X)eitherconstantorlogisticinX,clippedto[0.1,0.9]. Thetrueoptimal

|     |     |     | Sawarni, | Jin, Whitehouse, | Syrgkanis |
| --- | --- | --- | -------- | ---------------- | --------- |
policy is π∗(x)=1{τ(X)>0}.
Baselines. We compare with several baseline algorithms for safe policy learning: (i) Safe EWM: direct EWM
followed by comparing its estimated value with that of the baseline policy, and (ii) two versions (t-test LCB and
| clipped-CI) | of the HCPI | algorithms | proposed | in Thomas | et al. (2015). |
| ----------- | ----------- | ---------- | -------- | --------- | -------------- |
For each parameter value and sample size n∈{200,500,1000,2000,5000}, we run 500 independent replications.
Foreachmethodwecomputeground-truthvalueusingY(0),Y(1)andreportmeantrue-valuegainV(π )−
chosen
V(ω),rateofmistakeV(π chosen )<V(ω),andrateofimprovementP[V(π chosen )>V(ω)]. Resultsareaggregated
| across runs | and visualized | as in | Figures 1 | and 2 respectively. |     |
| ----------- | -------------- | ----- | --------- | ------------------- | --- |