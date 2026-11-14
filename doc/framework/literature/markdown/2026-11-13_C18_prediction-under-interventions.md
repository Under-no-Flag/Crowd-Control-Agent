Original Article
Prediction Under Interventions
Evaluation of Counterfactual Performance Using Longitudinal
Observational Data
Ruth H. Keogh,a and Nan Van Gelovenb
performance. The methods are evaluated using a simulation study,
Abstract: Predictions under interventions are estimates of what a
including scenarios in which the methods should detect poor perfor-
person’s risk of an outcome would be if they were to follow a partic-
mance. Applying our methods in the context of liver transplantation
ular treatment strategy, given their individual characteristics. Such
shows that our procedure allows quantification of the performance
predictions can give important input to medical decision-making.
of predictions supporting crucial decisions on organ allocation.
However, evaluating the predictive performance of interventional
predictions is challenging. Standard ways of evaluating predictive Keywords: Calibration; Causal prediction; Discrimination; Model
performance do not apply when using observational data, because performance; Model selection; Predictions under interventions; Risk
prediction under interventions involves obtaining predictions of evaluation; Validation
the outcome under conditions that are different from those that are
observed for a subset of individuals in the validation dataset. This (Epidemiology 2024;35: 329–339)
work describes methods for evaluating counterfactual performance
of predictions under interventions for time-to-event outcomes. This
means we aim to assess how well predictions would match the val-
idation data if all individuals had followed the treatment strategy Estimates of absolute risk of outcomes under different treat-
under which predictions are made. We focus on counterfactual
ment choices conditional on patient characteristics are
performance evaluation using longitudinal observational data, and
important for informing individual decisions in healthcare.
under treatment strategies that involve sustaining a particular treat-
This includes enabling patients to weigh the risks and bene-
ment regime over time. We introduce an estimation approach using
fits of different treatment options and informing the allocation
artificial censoring and inverse probability weighting that involves
of treatments that are subject to resource constraints, such as
creating a validation dataset mimicking the treatment strategy under
which predictions are made. We extend measures of calibration, donor organs. Standard prediction models do not provide the
discrimination (c-index and cumulative/dynamic AUCt) and overall necessary information as they target the observed outcome dis-
prediction error (Brier score) to allow assessment of counterfactual tribution in the population in which the prediction model was
developed, typically including a mix of individuals with some
who followed the treatment strategy of interest and others who
Submitted July 14, 2023; accepted January 10, 2024
did not.1 The task of obtaining individualized estimates of risks
From the aDepartment of Medical Statistics, London School of Hygiene
& Tropical Medicine, London, United Kingdom; and bDepartment of under specified treatment strategies has been referred to as
Biomedical Data Sciences, Leiden University Medical Center, Leiden, the “causal prediction,” “counterfactual prediction,” and “prediction
Netherlands. R.H.K. was funded by UK Research and Innovation (Future
under hypothetical interventions.” In this article, we use the term
Leaders Fellowship MR/S017968/1).
The authors report no conflicts of interest. “prediction under interventions.”
This manuscript was previously published on arXiv: https://doi.org/10.48550/ The fundamental challenge in developing and evalu-
arXiv.2304.10005.
ating predictions under interventions is that after a patient
R code for replicating the simulation is provided at https://github.com/surviv-
al-lumc/Validation_Under_Interventions. Data used in the application are receives treatment and we observe their outcome, it is impos-
not currently available. sible to know what the counterfactual outcome would have
Supplemental digital content is available through direct URL citations
in the HTML and PDF versions of this article (www.epidem.com).
been had they received an alternative treatment. Predictions
Correspondence: Nan Van Geloven, Department of Biomedical Data Sciences, under interventions can be obtained from data collected in
Leiden University Medical Center, Postzone S5-P, PO box 9600, 2300 RC randomized controlled trials and some interventional pre-
Leiden, the Netherlands. E-mail: n.van_geloven@lumc.nl.
diction models have been developed and evaluated in this
R.H.K. and N.V.G. contributed equally to this work.
way.2,3 However, randomized trials are not designed for this
Copyright © 2024 The Author(s). Published by Wolters Kluwer Health, Inc. This
purpose and may be limited by strict inclusion criteria, small
is an open access article distributed under the Creative Commons Attribution
License 4.0 (CCBY), which permits unrestricted use, distribution, and repro- sample size, and short-term follow-up. Longitudinal obser-
duction in any medium, provided the original work is properly cited. vational data from sources such as electronic health records,
ISSN: 1531-5487/24/353-329339
cohort studies, and patient registries, which provide rich data
DOI: 10.1097/EDE.0000000000001713
Epidemiology • Volume 35, Number 3, May 2024 www.epidem.com | 329

K eogh and Van Geloven Epidemiology • Volume 35, Number 3, May 2024
on large numbers of individuals, are often the main sources However, interest may lie in prediction under other longi-
for developing models for prediction under interventions. tudinal treatment strategies. Deterministic static strategies
To address confounding, several causal inference methods are arguably most relevant for informing individual deci-
that were originally proposed for estimating marginal treat- sion-making, and we let (cid:3) (cid:1) (cid:1)(cid:3) (cid:1) (cid:2)(cid:3) (cid:2) (cid:2)(cid:1)(cid:1)(cid:1) denote a static
ment effects have recently been adapted to develop interven- deterministic treatment strategy from time zero onwards. In
tional predictions conditional on baseline characteristics.1,4–6 the later simulation and illustration we consider the strat-
Methods that combine treatment effect estimates from trials egies of never initiating treatment (never treated, a =0),
0
with estimates of untreated risk from observational data have and initiating treatment at time 0 and sustaining treatment
also been proposed.7,8 thereafter (always treated, a 0 =1). We let Ta 0 denote the
The focus of this article is performance evaluation, counterfactual event time under strategy a . The estimand is
0
which is essential to inform the adoption of interventional the risk of the event occurring before time τ under this strat-
prediction models in practice. Evaluation of prediction mod- egy given the predictors X available at the time of making
els involves comparing estimated risks from the model with the prediction:
observed outcomes in a validation dataset. Treatment strate-
Ra 0(τ X)=Pr(Ta 0 τ X). (1)
gies targeted by an interventional prediction model will differ | ≤ |
from those that are observed for a subset of the individuals An overview of how Ra 0(τ X) can be estimated from longitu-
|
in an observational validation dataset, meaning that there is dinal observational data using marginal structural model and
no observed analogue of estimated risks for assessing predic- cloning-censoring-weighting approaches is given in eAppen-
tive performance. This renders existing methods for evaluat- dix 1; http://links.lww.com/EDE/C122. For the remainder of
ing predictive performance unusable in this setting. A recent the article, we assume that there exists a model that can be
review indicated that 0 out of 13 identified studies on pre- used to estimate Ra 0(τ X) for a new individual.
|
diction under interventions assessed performance and it has
been described as the most pressing problem in this field.5,8
COUNTERFACTUAL PERFORMANCE
Our goal is to assess the counterfactual performance of an
ASSESSMENT
interventional prediction model. This means assessing how
well the predictions would match the data if all individuals in Validation Data
the validation data had followed the treatment strategy under We assume that an external validation dataset with
which predictions have been made. n individuals is available for assessing the counterfactual
Prior works described approaches for counterfactual predictive performance of an interventional prediction
evaluation of interventional prediction models in the setting model. The validation data should be from a population
of a point treatment and binary outcome.9,10 Boyer et al.11 reflecting that in which the model is targeted for use.12 It
recently formalized this and described extensions to longi- is assumed to be observational and with a longitudinal
tudinal treatment strategies. These works did not cover time- structure in which each individual is observed at regular
to-event outcomes. An ad hoc approach has been used in the time points (e.g., study visits) k =0,1,... up to the event
time-to-event setting where estimated risks obtained under a or censoring time, which is observed in continuous-time. It
given treatment strategy are compared with the observed out- must include the predictors X plus any variables addition-
comes in the subset of individuals who actually followed that ally needed, such that these in combination with X form a
treatment strategy.4 As we show later, this “subset approach” valid adjustment set sufficient to control for confounding
is prone to selection bias. of the treatment-outcome association, including potential
In this article, we present the first general set of coun- time-dependent confounding.
terfactual performance measures for time-to-event outcomes. We let T and C denote event and censoring times,
Our focus is on counterfactual performance evaluation using measured relative to the time from which a prediction would
longitudinal observational data, and under treatment strate- be made. For individual i the observed end of follow-up
gies that involve sustaining a particular treatment regime over is T =min(T,C), and D is the event indicator. Time-
i∗ i i i
time. The proposed approach is evaluated using a simulation dependent covariates L and treatment status A are recorded
k k
study and we showcase its use by evaluating interventional at each visit. We assume all individuals are untreated before
prediction in the context of liver organ allocation. time 0 (A =0), but may follow any treatment pattern there-
0
−
after. The structure of the validation dataset is illustrated in the
PREDICTION UNDER INTERVENTIONS directed acyclic graph (DAG) in Figure 1, which depicts the
We begin by defining the target of estimation for pre- presence of time-dependent confounding by L k . The predictors
diction under interventions, that is, the estimand. Our focus X may include all or a subset of the baseline confounders L 0 ,
is on the risk of an event up to a time horizon τ under speci- denoted L ∗0 , in addition to variables P that predict the outcome
fied longitudinal treatment strategies conditional on a set of but do not affect treatment status, that is, X =
{
L ∗0 ,P
}
. The
predictors X. Earlier work targeted only untreated risk.1,4,10,11 interventional prediction model is applied for each individual
330 | www.epidem.com © 2024 The Author(s). Published by Wolters Kluwer Health, Inc.

Epidemiology • Volume 35, Number 3, May 2024  Evaluation of Counterfactual Predictive Performance
The models used to derive the weights should be fitted
in the validation data and not confused with any weight model
fitted in the development data, as treatment assignments may
be different in the development and validation datasets. Some
estimators for evaluating predictive performance in the (non-
interventional) prediction setting apply inverse probability
of censoring weights to account for standard right censor-
ing such as loss-to-follow-up or end-of-study (C above). We
assume the standard censoring times do not depend on covari-
FIGURE 1. Directed acyclic graph (DAG) illustrating relation-
|                          |     |     |                               |     |     |     | ates (with G         |     | (t)=P(C | >t)), but this could be extended to  |     |           |               |     |
| ------------------------ | --- | --- | ----------------------------- | --- | --- | --- | -------------------- | --- | ------- | ------------------------------------ | --- | --------- | ------------- | --- |
| ships between treatment  |     |     | A, time-dependent covariates  |     |     | L,  |                      |     | c       |                                      |     |           |               |     |
|                          |     |     |                               |     |     |     | covariate-dependent  |     |         | censoring.                           |     | Assuming  | independence  |     |
baseline prognostic variables P, and discrete-time outcome
between the artificial and standard censoring processes, we
Y. The DAG is illustrated for a discrete-time setting where
(cid:5) (cid:4)(cid:3)(cid:1)(cid:1)(cid:1)(cid:3)(cid:2)(cid:4) (cid:2)(cid:1)(cid:2) define the combined weight:
| (cid:1)                 |     |     |  is an indicator of whether the event  |     |     |     |     |     |     |           |     |            |     |     |
| ----------------------- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- | --- | --------- | --- | ---------- | --- | --- |
| occurs between visits k |     |     | 1 and k. If the DAG is extended by     |     |     |     |     |     |     |           |     |            |     |     |
|                         |     |     | −                                      |     |     |     |     |     | G   | 1 (t L)=G | 1(t | L) G 1(t). |     | (3) |
adding a series of small  time intervals between each visit, at  a− c a− c−
|     |     |     |     |     |     |     |     |     | 0   | |   | 0   | | × |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
which events are observed, then we approach the continuous-  The validity of our approach, and of the estimates of coun-
L
time  setting.  The  covariates  k  are  time-dependent  con- terfactual performance described below, relies on the causal
founders as they inform treatment initiation or continuation,  assumptions of
are predictive of the outcome, and are also affected by past
| treatment. |     |     |     |     |     |     |  1. Conditional sequential exchangeability:  |     |     |     |     |     |     |     |
| ---------- | --- | --- | --- | --- | --- | --- | -------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
¯
|     |     |     |     |     |     |     |        | T A k 1 , a | A               | L¯ , P , A ¯ | , T     | k   |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | ----------- | --------------- | ------------ | ------- | --- | --- | --- |
|     |     |     |     |     |     |     |        | −           | k k             | k k          | 1       |     |     |     |
|     |     |     |     |     |     |     |        |             | ⊥ ⊥ |           | a            | − ≥     | ,   |     |     |
|     |     |     |     |     |     |     |  2 .   | C o n s i s | t e n c y :   T | = T 0   if   |   A 0 = | a   |     |     |
0 , A¯
i=1,...,n  Rˆa 0(τ X ),    3 .   P o s i t i v i t y :  0 < P r ( A = a L¯ , P , =a¯ )<1,
|     | in  | the  validation  |     | data  to  | obtain  | i   |     |     |     | k   | k | k | k 1 | k 1 |     |
| --- | --- | ---------------- | --- | --------- | ------- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
|     |     |                  |     |           |         | |   |     |     |     |     |       | −   | −   |     |
the estimate of risk up to time τ if they were to follow a treat-
for all k. It also relies on the correct specification of the mod-
| ment strategy a |     | .   |     |     |     |     |                                   |     |     |     |     |     |     |     |
| --------------- | --- | --- | --- | --- | --- | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|                 |     | 0   |     |     |     |     | els used to estimate the weights. |     |     |     |     |     |     |     |
Artificial Censoring and Inverse Probability  COUNTERFACTUAL PERFORMANCE MEASURES
Weighting
We describe counterfactual measures of calibration, dis-
Our proposed approach uses the observed validation  crimination, and overall prediction error for validation of pre-
data to generate modified validation datasets that emulate sce-
dictions under interventions. An overview of these measures
narios in which every subject followed each treatment strategy
in the standard prediction setting for time-to-event outcomes
of interest. The first step involves applying artificial censor- is given by McLernon et al.13 We specify estimands for each
ing in the validation data such that an individual’s follow-up
measure and describe estimators, which extend previously
is censored when they deviate from the strategy of interest,  proposed estimators for the standard prediction setting, in
which could be at time 0. This is illustrated in eFigure 1; http://
particular by adding weights that depend on time-dependent
| links.lww.com/EDE/C122 for the always treated (a |     |                                             |     |     | =1) and  |     |             |     |     |     |     |     |     |     |
| ------------------------------------------------ | --- | ------------------------------------------- | --- | --- | -------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
|                                                  |     |                                             |     |     | 0        |     | covariates. |     |     |     |     |     |     |     |
| never treated (a                                 |     | =0) strategies, but can be applied for any  |     |     |          |     |             |     |     |     |     |     |     |     |
0
strategy for which predictions can be obtained provided there  Counterfactual Calibration
is a sufficiently large subgroup of individuals in the validation  Calibration assessment focuses on how close estimates of
data who follow that strategy. The modified validation dataset  risk by a particular time horizon τ from a prediction model are
restricted to follow-up under the strategy a  is denoted Va 0.  to the true underlying risks. For the assessment of counterfac-
0
The second step involves weighting the individuals in Va
|     |     |     |     |     |     | 0 in  | tual performance under the strategy a |     |     |     |     | , mean calibration com- |     |     |
| --- | --- | --- | --- | --- | --- | ----- | ------------------------------------- | --- | --- | --- | --- | ----------------------- | --- | --- |
0
such a way that it represents the population as if all individuals  pares the average estimated risk, R¯a 0(τ)= 1 n Rˆa 0(τ X ),
|     |     |     |     |     |     |     |     |     |     |     |     |     | n i=1 | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
in the validation data had followed the treatment strategy a |
0 .   with the counterfactual outcome proportions by time τ under
|     |     |     |     |     |     |     |     |     |     | a   |     |     | a(cid:31) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- |
The weight at the time t is the inverse of the probability of not  the strategy a ,  R 0 (τ). An estimate of  R 0 (τ), denoted
|     |     |     |     |     |     |     |     |     | 0   | O b s |     |     | O b s |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | ----- | --- |
having been artificially censored up to that time, conditional  Rˆa (τ), can b e ob t a ined by applying a we ig h ted Kaplan–
0
|     |     |     |     |     |     |     | Obs |     |     | 0, with weights (cid:2)(cid:1) |     | (cid:1)(cid:1)(cid:1)(cid:1)(cid:3)(cid:2). The estimates  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------ | --- | ---------------------------------------------------------- | --- | --- |
on the covariate history required to control confounding,  Meier analysis to Va (cid:1)
(cid:1)
which in our DAG is L¯ . can be compared using the observed v ersus expected ratio
t
|     | V a         |          |             |                          |                          |           | Rˆa | R¯       | a         |     |     |     |     |     |
| --- | ----------- | -------- | ----------- | ------------------------ | ------------------------ | --------- | --- | -------- | --------- | --- | --- | --- | --- | --- |
|     | I n  0,  le | t C a  d | e n o t e   | th e  a r ti fi c i a l  | c e n s o r i n g   t im | e   a n d |     | 0 (τ ) / | 0 ( τ ) . |     |     |     |     |     |
|     |             | 0        |             |                          |                          |           | O   | bs       |           |     |     |     |     |     |
T˜ = m i n( T , C )  t h e  o b s e r v ed  e v e n t  t i m e   a ft e r   a r ti fi c ia l  c e n - A   st ro n g e r  assessment of calibration is how well-estimated
| a 0 | ∗   | a 0 |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
sor ing with event  indicator D˜ =I(T <C )D. The inverse  risks from the prediction model agree with the ob served out-
|     |     |     |     | a ∗ | a   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | 0   | 0   |     |     |     |     |     |     |     |     |     |
probability of artificial censoring weights (IPACW) are: come proportions across the range of risk. To extend this to
(cid:1)(cid:2) (cid:2)(cid:3) (cid:1)(cid:2) (cid:2)(cid:3) c o u n te r f a ct u a l  pe r f o rm a n c e   a s s e s s m e n t  w e  d i v i d e   t h e   p r e -
|     |     |     | (cid:5)(cid:1)(cid:1)(cid:5)(cid:4)(cid:9)(cid:2) | (cid:1)(cid:4)(cid:1)(cid:2)(cid:6) | (cid:5) |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------------------------------------------------- | ----------------------------------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:8)(cid:1) (cid:3)(cid:1) (cid:2)(cid:3)(cid:2)(cid:2)(cid:9)(cid:4)(cid:6) (cid:7)(cid:1)(cid:3)(cid:7)(cid:3)(cid:1) (cid:5)(cid:1)(cid:2)(cid:7)(cid:3)(cid:1) (cid:7)(cid:1)(cid:3)(cid:6)(cid:1)(cid:6)(cid:10)(cid:1)(cid:2)(cid:6)(cid:2) (cid:1)(cid:2)(cid:6)(cid:10)(cid:2)(cid:1)(cid:1)(cid:2)(cid:4)(cid:9)(cid:2) (cid:3) Rˆ a X
(cid:1) (cid:1)(cid:4) (2) d ic t io n s   0( τ i )   ( i = 1 , . . . , n )   i n to   G   eq u al - s i z e d   g r o u p s
|     | (cid:1) (cid:3) (cid:1) |     |     | (cid:1) (cid:3) (cid:1) |     |     |     |     | |   |     |     |     |     |     |
| --- | ----------------------- | --- | --- | ----------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
© 2024 The Author(s). Published by Wolters Kluwer Health, Inc.  www.epidem.com  |  331

K eogh and Van Geloven Epidemiology • Volume 35, Number 3, May 2024
(e.g., G=10), with the mean estimated risk in group g denoted weights these observations by the inverse of their probability
R¯a
g 0(τ). We then estimate the counterfactual outcome propor- of remaining uncensored:
a w ti o i w t n h e s i t g h in h e t s e e a a d m c h K e a w g p r e l o i a u g n p h – t M s g a e = s i e a r 1 b , o a . v n . e a . . l , y T G s h i , s e d R f ˆ e o a n r 0 o t t h e ( e d τ g ) Rˆ r ( a O o g 0 b u s = p ,g ( 1 g τ , ) . , i n . u . s V , i G n a 0 g ) , (cid:4)(cid:6)(cid:7)(cid:3) (cid:1) (cid:2)(cid:2)(cid:3)(cid:5) (cid:1) (cid:4) (cid:1) (cid:1)(cid:5) (cid:2) (cid:3) (cid:2)(cid:5)(cid:2)(cid:8)(cid:1) (cid:3) (cid:1) (cid:1) (cid:3)(cid:2)(cid:3)(cid:1)(cid:6)(cid:6) (cid:1) (cid:3) (cid:1)(cid:2)(cid:2)(cid:2)(cid:10) (cid:1) (cid:3)(cid:3)(cid:4)(cid:9) (cid:3) (cid:1) (cid:1) (cid:4) (cid:1) (cid:2)(cid:3) (5)
c a a ss n e s th s e c n a l b ib e r p a l t o io tt n e . d against
R¯a
g 0(τ) (g=
Obs
1
,g
,...,G) to visually with W(2) = I(T˜ a0i≤ t,D˜ a0i=1) + I(T˜ a0i>t) , representing weights
a 0 i Gˆ a0c(T˜ a0i| Li) Gˆ a0c(t | Li)
for individuals whose event was observed before t and indi-
Counterfactual Discrimination viduals observed to stay event-free by time t in Va 0. This
Concordance statistics for time-to-event outcomes,
extends a weighted estimator for baseline covariate-depen-
such as the c-index and the time-dependent area under the
dent censoring.19 The scaled Brier score under treatment
ROC curve (AUCt), compare pairs of individuals and eval- strategy a 0 is (cid:3)(cid:4) (cid:4) (cid:1) (cid:7) (cid:1) (cid:6)(cid:3)(cid:2)(cid:1) (cid:1)(cid:1)(cid:2)(cid:4)(cid:3)(cid:1)(cid:3)(cid:4)(cid:1) (cid:1) (cid:1)(cid:1)(cid:2)(cid:2)(cid:3)(cid:4) (cid:5) (cid:1) (cid:1)(cid:1)(cid:1)(cid:2), where
uate whether the individual with the shorter survival time a a
BS 0(t) is the Brier score of the null model. BS 0(t) can be
0 0
was assigned the higher risk by the model. In the presence of estimated using (5), with Rˆa 0(tX
i
) replaced by the counter-
censoring, pairs in which one individual is censored before |
factual outcome proportion up to time t, which can be esti-
the other has an observed event are not “comparable,” and
mated by
(cid:1)(cid:1)
(cid:1)
(cid:1)(cid:2)(cid:1)
(cid:1)
(cid:1)(cid:1)(cid:1)(cid:1)(cid:3)(cid:2)(cid:1)a
weighted sum of event indicators
in a standard prediction context weighted estimators for the (cid:1)
c-index and AUCt have been derived to address this.14–17 in Va 0 at time t, with Gˆ a− 1 c (t) as weights.
0
We extend these to allow the weights to incorporate time-
dependent covariates. SIMULATION STUDY
We define the counterfactual c-index up to
Simulation Plan
the time horizon τ under treatment strategy a as
0 We evaluate the performance of the proposed measures
C Rˆ a a 0 0 ( ( τ τ ) X = ) a P n r d ( Rˆ Rˆ a i a 0 0 ( ( τ τ | X X i ) ) > the Rˆ p a j r 0 e ( d τ i | c X t j i ) o | n T s i a f 0 o < r a T p j a a 0 i , r T o i a f 0 in ≤ di τ vi ) d , w ua it l h s of counterfactual predictive performance in a simulation
i a i nd | j. i To estim j ate | C j a 0(τ), we use comparable pairs of indi- s
d
t
a
u
t
d
as
y
e
.
t
I n
a n
ea
d
c h
u s
s
e
i m
th
u
i
l
s
a t
t
i
o
o n
d
r
e
u
ri
n
v
,
e
w
a
e fi
m
r
o
st
d
g
el
e n
f
e
o
r
r
a t
p
e
r e
a
d
d
ic
e
t
v
i
e
o
l
n
o p
u
m
nd
e
e
n
r
t
viduals in Va 0. Time-dependent weights G
a− 0
1
c
(t
|
L) (Equation
never treated and always treated strategies. Next, we gener-
(3)) are applied to account for both artificial censoring and
ate a longitudinal observational validation dataset (eFigure
standard censoring. We propose the following weighted
2; http://links.lww.com/EDE/C122), and obtain predictions
estimator:
under the never treated and always treated strategies using the
n n I(Rˆa 0(τ X)>Rˆa 0(τ X))comp(1)(τ)Wˆ(1) development model. We estimate the predictive performance
Cˆa 0(τ)= i=1 j=1 i | i j | j a 0 ,ij a 0 ,ij of the interventional predictions in the validation data, apply-
(cid:31) (cid:31)
n
i=1
n
j=1
comp(
a
1
,
)
ij
(τ)Wˆ
a
(1
,
)
ij
(4)
ing both the proposed approach to assess counterfactual per-
0 0
formance and the ad hoc subset approach. These estimates are
(cid:31) (cid:31)
where comp a (1 0 , ) ij (τ)=I(T˜ a 0 i <T˜ a 0 j ,T˜ a 0 i ≤ τ,D˜ a 0 i =1) indi- compared against predictive performance derived from two
cates whether the pair (i,j) is comparable up to time τ in Va 0, “perfect” validation datasets, one for each of the never treated
a w n h d e W r ˆ e a ( (cid:1) 0 1 (cid:4) , ) ij (cid:1) (cid:2)(cid:3) = (cid:1)(cid:2)(cid:3) G (cid:1) ˆ (cid:2) (cid:1) a− (cid:1) 0 (cid:1) 1 c (cid:1) ( (cid:2) T˜ (cid:1) a− (cid:3) 0 i i | s L t i h )G e ˆ a− l 0 e 1 c f ( t T - ˜ h a a 0 i n | L d j ) li m is i t t h o e f w (cid:1)(cid:4) ei (cid:1) (cid:2) g (cid:3) (cid:1) h (cid:2) t (cid:3) (cid:1) o (cid:2) f (cid:1) t (cid:1) h (cid:1)(cid:2) e (cid:1) p (cid:3) a . ir, a ev n e d r y a o l T w n h e a r y e f s o e l t l r o m e w a a e t i e d n d t h s s e t c r e t a r n t e e a a g r t i i m o es s e , n g a t r e s e n t r e a r c t a e o t g n e y d s i o d i f e n r i e n s d t u e . c r h e I s n a t. w sc a e y n a th ri a o t
Corresponding results for the cumulative/dynamic 1, the development and validation datasets are generated
AUCt for prediction under interventions are in eAppendix 2; under the same model. In scenario 2, the development data-
http://links.lww.com/EDE/C122. set has a higher baseline hazard than the validation dataset,
Identification of these discrimination indices requires but the form of the hazard model is otherwise the same. In
an extension of the positivity assumption to ensure a nonzero scenario 3, the development and validation datasets are gen-
number of comparable pairs under the treatment strategies of erated under the same model, but the predictions in the vali-
interest.11 dation data are obtained using an error-prone version of L ,
0
denoted L . Scenarios 2 and 3 mimic settings where we
∗0
Counterfactual Brier Score expect poor counterfactual performance. In the three main
The Brier score measures overall predictive perfor- simulation scenarios, the assumptions of consistency, posi-
mance and extends mean squared error to the time-to-event tivity, conditional exchangeability, and correct specification
setting.18 The estimand for the Brier score for counterfac- of the weights model hold. In three additional scenarios, we
tual performance under treatment strategy a is defined as examine where and how our method breaks down when one
0
BSa 0(t)=E[(I(Ta 0 t) Rˆa 0(tX)) 2 ]. of these assumptions is violated. For all scenarios we consider
≤ − |
In Va 0, only observations not censored before t con- data generating mechanisms using an additive hazards model
tribute to the calculation of BSa 0(t). The proposed estimator and using a proportional hazards model. Full details of the
332 | www.epidem.com © 2024 The Author(s). Published by Wolters Kluwer Health, Inc.

Epidemiology • Volume 35, Number 3, May 2024 Evaluation of Counterfactual Predictive Performance
simulation plan are given in eAppendix 3 and eTables 1–3; Brier score. Discrimination results are unaffected by changes
http://links.lww.com/EDE/C122 and descriptives of the result- in baseline hazard only, so the results for c-index and AUCt
ing datasets in eAppendix 4 and eFigures 3 and 4; http://links. are equal to those in scenario 1.
lww.com/EDE/C122. In scenario 3 we used an error-prone version of L when
0
R code for replicating the simulation is provided at https:// obtaining risk estimates in the validation data. The resulting
github.com/survival-lumc/Validation_Under_Interventions. lower levels of c-index, AUCt and scaled Brier score were
correctly picked up by the counterfactual performance mea-
Simulation Results sures (Figure 4, eTable 6; http://links.lww.com/EDE/C122).
Figures 2–4 show results for calibration, c-index, AUCt, The counterfactual calibration plot correctly showed that
and the scaled Brier score in scenarios 1–3, with data generated using the error-prone L 0 results in estimated risks that are too
and analyzed using an additive hazards model. Corresponding extreme, such that the very high and very low estimated risks
numerical results are presented in eTables 4–6; http://links. correspond to observed outcome proportions that are closer
lww.com/EDE/C122, where we also show the ratio of observed to the average (top panel Figure 4). Averaged over all patients
to estimated risks by time 5. Results from the other scenarios the risks are still well calibrated, with the observed/expected
and from scenarios obtained from using a proportional hazards ratios around one. The subset approach again overestimates
model to generate and analyze the data are presented in eAp- observed/expected ratios and discrimination indices in the
pendix 4 and eFigures 8–13; http://links.lww.com/EDE/C122 never treated strategy.
and eTables 7–11; http://links.lww.com/EDE/C122. Results for the other performance measures in scenarios
In scenario 1, where the developed prediction model is 1–3 are presented in eFigures 5–7; http://links.lww.com/EDE/
correctly specified and the development and validation data C122 and confirm the above observations.
are generated from the same distributions, the calibration As expected, the scenarios with deliberately introduced
plot (top panel Figure 2) shows that our proposed method violations of causal assumptions in the validation data showed
for counterfactual performance evaluation correctly assesses bias in the estimates of counterfactual performance. Bias var-
that estimated and observed outcome proportions lie on the ied across the different degrees of violations. Numerically,
diagonal (perfect calibration), with observed/expected ratios bias was modest in the counterfactual discrimination measures
on average estimated very close to one (eTable 4; http:// and was more pronounced in the estimates of the observed/
links.lww.com/EDE/C122). The subset approach wrongly expected ratio for calibration in some scenarios. Despite the
suggested miscalibration for the predictions under the never violations, the bias of the counterfactual performance met-
treated strategy. The counterfactual evaluation of discrim- rics was smaller than that of the naive subset approach in
ination resulted in correct estimates of c-index and AUCt, 58/64 (90%) of times in the additive hazards model scenarios
whereas the subset approach overestimated these indices for (eTable 10; http://links.lww.com/EDE/C122).
the never treated strategy (middle panels Figure 2, eTable 4;
http://links.lww.com/EDE/C122). The subset approach esti- APPLICATION TO LIVER TRANSPLANTATION
mated a negative scaled Brier score on average in the never We illustrate our methods with an application to liver
treated strategy (lower panel Figure 2) suggesting that the transplantation, using data from the Scientific Registry
developed model was no better than a null model assigning of Transplant Recipients (SRTR). The SRTR data system
the average risk to all subjects in the validation data, contrary includes data on all donors, wait-listed candidates, and trans-
to the true positive scaled Brier score. The proposed meth- plant recipients in the United States, submitted by the mem-
ods for counterfactual performance evaluation also showed bers of the Organ Procurement and Transplantation Network.
unbiased results for the always treated strategy. Discussion The Health Resources and Services Administration, US
of the size and direction of the biases when using the subset Department of Health and Human Services provides oversight
approach is presented in eAppendix 4; http://links.lww.com/ to the activities of the Organ Procurement and Transplantation
EDE/C122. Network and SRTR contractors. The LSHTM Research Ethics
In scenario 2, the generated risks were based on a higher Committee reviewed and approved the research plan.
baseline hazard in the development data compared with the We consider a composite outcome of death or removal
validation data. The counterfactual measures of calibration from the transplant waitlist due to worsening health status.
correctly detected the resulting overestimation of estimated Our aim is to estimate for all wait-listed individuals at any
risks compared to observed outcome proportions, with the given time their risk of the composite outcome up to 3 years
calibration curves lying below the diagonal (Figure 3), the under two intervention strategies: (1) receiving a liver trans-
observed/expected ratios being below one and negative scaled plant at that time; (2) not receiving a transplant at that time or
Brier scores for both treatment strategies (eTable 5; http:// in the future. The predictions under each intervention are to
links.lww.com/EDE/C122). The subset approach gave esti- be conditional on the most recent measurements of individual
mated observed/expected ratios that are too high and for the characteristics. At the moment a new donor organ becomes
never treated strategy it incorrectly suggested a positive scaled available, such predictions would enable decision-makers to
© 2024 The Author(s). Published by Wolters Kluwer Health, Inc. www.epidem.com | 333

K eogh and Van Geloven Epidemiology • Volume 35, Number 3, May 2024
FIGURE 2. Simulation results: additive hazards model scenario 1. Left panel: for the never treated strategy. Right panel: for the
always treated strategy. Performance measures were obtained from the perfect validation data (black dots) and estimated from
the observational validation data using the subset approach (orange squares) and using the proposed artificial censoring + inverse
probability weighted estimators of counterfactual performance (green triangles). Top row: calibration plot showing observed
outcome proportions against mean estimated risks by time 5 within tenths of the estimated risks. Second row: c-index truncated
at time 5. Third row: cumulative/dynamic area under the receiver operating characteristic curve at time 5. Bottom row: scaled
Brier score at time 5.
334 | www.epidem.com © 2024 The Author(s). Published by Wolters Kluwer Health, Inc.

Epidemiology • Volume 35, Number 3, May 2024 Evaluation of Counterfactual Predictive Performance
FIGURE 3. Simulation results: additive hazards model scenario 2. Left panel: for the never treated strategy. Right panel: for the
always treated strategy. Performance measures were obtained from the perfect validation data (black dots) and estimated from
the observational validation data using the subset approach (orange squares) and using the proposed artificial censoring + inverse
probability weighted estimators of counterfactual performance (green triangles). Top row: calibration plot showing observed
outcome proportions against mean estimated risks by time 5 within tenths of the estimated risks. Second row: c-index truncated
at time 5. Third row: cumulative/dynamic area under the receiver operating characteristic curve at time 5. Bottom row: scaled
Brier score at time 5.
© 2024 The Author(s). Published by Wolters Kluwer Health, Inc. www.epidem.com | 335

K eogh and Van Geloven Epidemiology • Volume 35, Number 3, May 2024
FIGURE 4. Simulation results: additive hazards model scenario 3. Left panel: for the never treated strategy. Right panel: for the
always treated strategy. Performance measures were obtained from the perfect validation data (black dots) and estimated from
the observational validation data using the subset approach (orange squares) and using the proposed artificial censoring + inverse
probability weighted estimators of counterfactual performance (green triangles). Top row: calibration plot showing observed
outcome proportions against mean estimated risks by time 5 within tenths of the estimated risks. Second row: c-index truncated
at time 5. Third row: cumulative/dynamic area under the receiver operating characteristic curve at time 5. Bottom row: scaled
Brier score at time 5.
336 | www.epidem.com © 2024 The Author(s). Published by Wolters Kluwer Health, Inc.

Epidemiology • Volume 35, Number 3, May 2024 Evaluation of Counterfactual Predictive Performance
weigh the estimated risks of all wait-listed candidates under transplant strategy. The “observed” overall survival curves are
both strategies, which could inform organ allocation. close to the mean predicted curve, though the predicted curve
We used data on 43,190 individuals who joined the under the no transplant strategy is slightly too low. Mean cal-
liver transplant waitlist between 1 January 2014 and 30 ibration is better for the transplant strategy. The comparison
April 2019. Information recorded includes date of receiv- of mean risk estimates for τ =3 years within ten groups with
ing a transplant, date of death, and date of and reason for the “observed” outcome proportions within each group sug-
removal from the waitlist, alongside longitudinal measure- gests some overfitting for the no transplant strategy: low risks
ments of biomarkers, complications, and comorbidities. We tending to be underestimated and high risks overestimated. A
created an analysis dataset that combines: (1) a dataset of similar pattern is seen for the transplant strategy, for which
individuals followed-up from transplant onwards; (2) data- we see a narrow range of predicted risks. The Table summa-
sets starting at a series of landmark times (from the time of rizes the other validation metrics. The c-index up to 3 years
joining the waitlist) restricted to individuals who remain on is 0.749 for prediction under the no transplant strategy and
the waitlist and are untransplanted at the landmark time. The 0.561 for prediction under the transplant strategy. The AUCt’s
combined dataset was divided randomly into a 70% sample are 0.781 and 0.552, and scaled Brier scores are 66.8% and
used for model development and a 30% sample used for 12.0%.
the validation. Prediction models under the two interven-
tions were fitted using the development dataset, applying an TABLE. Liver Transplant Application: Evaluation of Counter-
extension of methods used previously to estimate the effects factual Performance
of transplant to the prediction under the interventions set-
Strategy
ting.20,21 The validation methods proposed above were then
No Transplant Transplant
used. Details about data set-up, model development, and
how the validation methods were applied are given in eAp- Calibration: observed/expected ratio 0.983 1.060
pendix 5 and eTables 12–14; http://links.lww.com/EDE/ based on risk by 3 years
C122. Discrimination: C-index up to 3 years 0.749 0.561
Figure 5 shows calibration plots. Mean predicted sur- Discrimination: AUCt at 3 years 0.781 0.552
vival curves differ substantially between the two interven- Prediction error: scaled Brier score (%) 66.8 12.0
tion strategies, with mean estimated risk by 3 years being at 3 years
54.1% under the no transplant strategy and 11.7% under the AUCt, cumulative/dynamic area under the receiver operating characteristic curve.
FIGURE 5. Liver transplant application: calibration of estimated risks under the no transplant and transplant strategies. Left: Plot
showing the mean estimated survival curves up to 3 years under the two transplant strategies (solid lines), and the corresponding
counterfactual survival curves (dashed lines), obtained using the artificial censoring plus inverse probability weighting approach.
Right: Plot of counterfactual outcome proportions by 3 years against mean estimated risk by 3 years within 10 equal-sized groups
of estimated risk under the two transplant strategies, showing the line of equality (dashed line).
© 2024 The Author(s). Published by Wolters Kluwer Health, Inc. www.epidem.com | 337

K eogh and Van Geloven Epidemiology • Volume 35, Number 3, May 2024
The counterfactual validation approach allowed us to approach is also straightforward to extend to more complex
assess all relevant aspects of model performance. The results treatment strategies, such as dynamic regimes. It is import-
could inform improvements to these models or comparisons ant to emphasize that validation of interventional predictions
with alternative ones. The subset approach would have given requires that the validation data includes not only the pre-
an incorrect impression of the performance of the interven- dictors, but also any additional variables required to control
tional prediction models (eTable 15; http://links.lww.com/ confounding, and information on starting and stopping of
EDE/C122 and eFigure 14; http://links.lww.com/EDE/C122). treatment.
In the simulation study, we imagined an external valida-
DISCUSSION tion dataset, but many prediction studies rely initially on internal
In this article, we proposed a new approach for coun- validation. In the application, we used a split sample approach.
terfactual validation of predictions under interventions for Further work is needed to demonstrate how our validation meth-
time-to-event outcomes. We allow the use of longitudinal ods can be extended for use with cross-validation and boot-
observational data with time-dependent confounding, and for strapping. For example, in cross-validation, if each fold has a
interventions that involve sustaining a treatment over time. limited sample size then stable estimation of the weights could
Our proposed approach is based on creating modified valida- be challenging. In addition, methods for establishing sample
tion datasets that emulate scenarios in which every individual size requirements are an area for future work, as are methods for
follows each treatment strategy of interest, through the use of model updating such as using recalibration. While methods for
artificial censoring and inverse probability weighting. We have the development of interventional prediction models have been
provided the first general set of measures of counterfactual increasing, there has been very little focus on the validation of
predictive performance for time-to-event outcomes, including the resulting predictions. Assessment of counterfactual predictive
measures of calibration, discrimination, and overall prediction performance is a pivotal step toward the implementation of inter-
error. Our simulation study showed that the proposed mea- ventional prediction models and may provide a novel instrument
sures correctly capture true predictive performance, including for model selection and tuning.
detecting poor performance when they should. An application
in the context of liver transplantation showed that our proce-
ACKNOWLEDGMENTS
dure allows quantification of the performance of predictions
The data reported here have been supplied by the
supporting crucial decisions on organ allocation.
Hennepin Healthcare Research Institute (HHRI) as the con-
Our validation approach relies on the correct specifi-
tractor for the Scientific Registry of Transplant Recipients
cation of the models used to generate the inverse probability
(SRTR). The interpretation and reporting of these data are
weights, and on the assumptions of consistency, positivity and
the responsibility of the author(s) and in no way should be
conditional exchangeability. Simulation scenarios with vio-
seen as an official policy of or interpretation by the SRTR
lation of these assumptions showed the bias introduced when
or the US Government. The authors thank Ilaria Prosepe
they do not hold. To avoid positivity violations and in gen-
(Leiden University Medical Center, NL) for advice on the
eral large uncertainty in estimates, it is advised to only con-
application.
sider treatment strategies that are followed by a sufficiently
large subgroup in the validation data. Pragmatic descriptions
This article was updated on July 19, 2024, with a correction
of treatment strategies may help in this regard. In general,
for Formula 2 on page 331.
the censoring and weighting approach without a structural
model is less efficient compared with approaches where
REFERENCES
treatment effects are modeled.22 Alternative approaches that
1. van Geloven N, Swanson SA, Ramspek CL, et al. Prediction meets causal
employ a type of outcome modeling in the validation step
inference: the role of treatment in clinical prediction models. Eur J
have been proposed for counterfactual evaluation of binary Epidemiol. 2020;35:619–630.
outcome predictions.10,11 Extensions of our approach that 2. Nguyen T-L, Collins GS, Landais P, Le Manach Y. Counterfactual clinical
prediction models could help to infer individualized treatment effects in
allow relaxation of modeling assumptions, such as doubly
randomized controlled trials-an illustration with the international stroke
robust approaches, are a priority for future work. In the trial. J Clin Epidemiol. 2020;125:47–56.
longitudinal time-to-event setting, such approaches would 3. Efthimiou O, Hoogland J, Debray TPA, et al. Measuring the perfor-
mance of prediction models to personalize treatment choice. Stat Med.
require modeling of longitudinal data over time, in line with
2023;42:1188–1206.
the g-formula approach to predictions under interventions 4. Sperrin M, Martin GP, Pate A, Van Staa T, Peek N, Buchann I. Using mar-
used by Dickerman et al.6 We studied a setting in which ginal structural models to adjust for treatment drop-in when developing
clinical prediction models. Stat Med. 2018;37:4142–4154.
the validation data have longitudinal information on treat-
5. Lin L, Sperrin M, Jenkins DA, Martin GP, Peek N. A scoping review
ment use and on time-fixed and time-dependent confound- of causal methods enabling predictions under hypothetical interventions.
ers, alongside the event or censoring time, but our approach Diagn Progn Res. 2021;5:3.
6. Dickerman BA, Dahabreh IJ, Cantos KV, et al. Predicting counterfactual
can also be used in simpler settings, for example with point
risks under hypothetical treatment strategies: an application to HIV. Eur J
treatments or only time-fixed confounders. Our validation Epidemiol. 2022;37:367–376.
338 | www.epidem.com © 2024 The Author(s). Published by Wolters Kluwer Health, Inc.

Epidemiology • Volume 35, Number 3, May 2024 Evaluation of Counterfactual Predictive Performance
7. Xu Z, Arnold M, Stevens D, et al. Prediction of cardiovascular disease 15. Uno H, Cai T, Pencina MJ, D’Agostino RB, Wei LJ. On the C-statistics for
risk accounting for future initiation of statin treatment. Am J Epidemiol. evaluating overall adequacy of risk prediction procedures with censored
2021;190:2000–2014. survival data. Stat Med. 2011;30:1105–1117.
8. Sperrin M, Diaz-Ordaz K, Pajouheshnia R. Invited commentary: treat- 16. Gerds TA, Kattan MW, Schumacher M, Yu C. Estimating a time-
ment drop-in-making the case for causal prediction. Am J Epidemiol. dependent concordance index for survival prediction models with covari-
2021;190:2015–2018. ate dependent censoring. Stat Med. 2013;32:2173–2184.
9. Pajouheshnia R, Peelen LM, Moons KGM, Reitsma JB, Groenwold 17. Blanche P, Dartigues J-F, Jacqmin-Gadda H. Review and comparison
RHH. Accounting for treatment use when validating a prognostic model: of ROC curve estimators for a time-dependent outcome with marker-
a simulation study. BMC Med Res Methodol. 2017;17:103. dependent censoring: ROC estimators with marker-dependent censoring.
10. Coston A, Mishler A, Kennedy EH, Chouldechova A. Counterfactual Biom J. 2013;55:687–704.
risk assessments, evaluation, and fairness. In Proceedings of the 2020 18. Graf E, Schmoor C, Sauerbrei W, Schumacher M. Assessment and com-
Conference on Fairness, Accountability, and Transparency, FAT*. parison of prognostic classification schemes for survival data. Stat Med.
Association for Computing Machinery:20:582–593; 2020. 1999;18:2529–2545.
11. Boyer CB, Dahabreh IJ, Steingrimsson JA. Assessing model performance 19. Gerds TA, Schumacher M. Consistent estimation of the expected brier
for counterfactual predictions. arXiv:2308.13026 [stat]; 2023. score in general survival models with right-censored event times. Biom J.
12. Sperrin M, Riley RD, Collins GS, Martin GP. Targeted validation: val- 2006;48:1029–1040.
idating clinical prediction models in their intended population and 20. Gong Q, Schaubel DE. Estimating the average treatment effect on sur-
setting. Diagn Progn Res. https://diagnprognres.biomedcentral.com/ vival based on observational data and using partly conditional modeling.
articles/10.1186/s41512-022-00136-8#citeas Biometrics. 2017;73:134–144.
13. McLernon DJ, Giardiello D, Van Calster B, et al. Assessing performance 21. Strohmaier S, Wallisch C, Kammer M, et al. Survival benefit of first
and clinical usefulness in prediction models with survival outcomes: single-organ deceased donor kidney transplantation compared with
practical guidance for cox proportional hazards models. Ann Intern Med. long-term dialysis across ages in transplant-eligible patients with kidney
2022;176:105–114. failure. JAMA Netw Open. 2022;5:e2234971.
14. Uno H, Cai T, Tian L, Wei LJ. Evaluating prediction rules for 22. Hernán MA, Lanoy E, Costagliola D, Robins JM. Comparison of
t-year survivors with censored regression models. J Am Stat Assoc. dynamic treatment regimes via inverse probability weighting. Basic Clin
2007;102:527–537. Pharmacol Toxicol. 2006;98:237–242.
© 2024 The Author(s). Published by Wolters Kluwer Health, Inc. www.epidem.com | 339