Goal-Oriented Bayesian Optimal Experimental Design for Nonlinear
Models using Markov Chain Monte Carlo
Shijie Zhong∗, Wanggang Shen†, Tommie Catanach‡, Xun Huan§
Abstract
Optimal experimental design (OED) provides a systematic approach to quantify and maximize
the value of experimental data. Under a Bayesian approach, conventional OED maximizes the
expectedinformationgain(EIG)onmodelparameters. However,weareofteninterestedinnotthe
parametersthemselves,butpredictivequantitiesofinterest(QoIs)thatdependontheparametersin
anonlinearmanner. Wepresentacomputationalframeworkofpredictivegoal-orientedOED(GO-
OED)suitablefornonlinearobservationandpredictionmodels,whichseekstheexperimentaldesign
providing the greatest EIG on the QoIs. In particular, we propose a nested Monte Carlo estimator
for the QoI EIG, featuring Markov chain Monte Carlo for posterior sampling and kernel density
estimation for evaluating the posterior-predictive density and its Kullback-Leibler divergence from
the prior-predictive. The GO-OED design is then found by maximizing the EIG over the design
space using Bayesian optimization. We demonstrate the effectiveness of the overall nonlinear GO-
OED method, and illustrate its differences versus conventional non-GO-OED, through various test
problemsandanapplicationofsensorplacementforsourceinversioninaconvection-diffusionfield.
1 Introduction
Experiments play a central role in science and engineering. For example, they can provide data for
us to better understand the underlying dynamics of a complex system, to examine process behavior
in unexplored regimes, and to validate the performance of a designed engineering system under real-
world conditions. Different experiments also offer varying degrees of usefulness. Consideration of an
experiment’s value thus becomes particularly important when costs are high or resources are limited,
such as the case of choosing components for destructive testing, deploying sensors to hazardous loca-
tions, and selecting experiments for flagship scientific facilities and instruments. The field of optimal
experimental design (OED) (see, e.g., [35, 20, 14, 3, 52, 1, 47, 27]) thus seeks to identify experiments
that can provide the greatest value.
In order to compare and optimize the value of experiments, a prerequisite is to define a utility
metric that appropriately and quantitatively reflects the value of an experiment with respect to the
experimentgoal. Forexample, acommonexperimentgoalistoreducetheuncertaintyaboutunknown
model parameters. For linear inverse problems [3], this uncertainty can be portrayed through the
Fisher’s information matrix (FIM) that is inversely proportional to the parameter covariance matrix.
The well-known alphabetic optimality criteria are then formed via different operations on the FIM
(e.g., A-optimality maximizes the trace of FIM, D-optimality maximizes the log-determinant of FIM,
etc.). Bayesian versions of the alphabetic optimality criteria can also be formed by inserting the prior
covariance [14]. For nonlinear models, mutual information (MI) [35] between the parameters and
∗szhong12@jhu.edu, Johns Hopkins University, Baltimore, MD 21218, USA.
†wgshen@umich.edu, University of Michigan, Ann Arbor, MI 48109, USA.
‡tacatan@sandia.gov, Sandia National Laboratories, Livermore, CA 94550, USA.
§xhuan@umich.edu, University of Michigan, Ann Arbor, MI 48109, USA. https://uq.engin.umich.edu
1
5202
beF
2
]OC.tats[
2v27081.3042:viXra

observables (equivalently, the expected Kullback–Leibler (KL) divergence from the Bayesian prior to
the posterior) is commonly adopted to measure the expected information gain (EIG) (i.e., expected
uncertainty reduction) in the model parameters. However, parameter EIG is generally not available
in closed form for nonlinear models, and must be estimated numerically. A common approach is the
nested MC (NMC) estimator [53], which uses Monte Carlo (MC) integration to approximate both the
expectation and the marginal likelihood in the EIG. To improve the computational efficiency of NMC,
techniques based on importance sampling [6, 21, 19] and surrogate modeling [28, 17] have also been
incorporated. Additionally, other approaches, such as those leveraging Gaussian approximations [36,
40] and lower and upper bounds of the EIG [5, 46, 23, 32], have also been proposed. Another approach
is to directly approximate the posterior under different data realizations with Markov chain Monte
Carlo (MCMC), and then apply linear OED criteria such as A- or D-optimality [51].
Inmanysituations,however,reducingtheuncertaintyofmodelparametersisnottheultimategoal.
Instead, the experiment goal may entail reducing the uncertainty towards a downstream purpose (e.g.,
estimating the failure probability of a component, predicting the operational envelope of a system, or
making a decision that minimizes risk at a future time) that depends on the learned model parameters
and their uncertainty. Forming and optimizing a criterion reflecting such goal steers OED to be
directly relevant to the scientific question which motivated the experimental effort, and can reveal
designs that significantly differ from OED that does not take these goals into account. We refer to
such an approach a goal-oriented optimal experimental design (GO-OED).
In this paper, we specifically consider the case where the goal is to reduce uncertainty on predictive
quantities of interest (QoIs) whose value or distribution can be derived from the model parameters—
i.e., a predictive GO-OED. Hence, any uncertainty on the model parameters must be propagated to
the QoIs through a parameter-to-QoI mapping (i.e., prediction model) that in general differs from the
parameter-to-observable mapping (i.e., observation model). Understanding how uncertainty reduction
duetoexperimentaldatapropagatesfromthemodelparameterstotheQoIsisnon-trivialandrequires
new algorthmic advances.
The simplest forms of alphabetic optimality that involve predictive quantities are the L- and
D -optimal designs, which respectively optimizes the trace and log-determinant of the covariance
A
under a linear combination of the model parameters [3]. For more general linear prediction models, I-
optimalityminimizesthepredictivevarianceintegratedoveraregionofthepredictionmodel’sdomain,
whileV-optimalityminimizesoverasetofpointsandG-optimalityminimizesthemaximumpredictive
variance over a region [3]. More recent efforts demonstrated gradient-based techniques for tackling
Bayesian D - and L-optimal designs [4], and advanced scalable offline-online decompositions and low-
A
rank approximations for reducing the complexity for high-dimensional QoIs [57]. These formulations,
however, continue to require linearity in the observation and prediction models.
Nonlinear GO-OED’s theoretical formulation originates from [7], but computational approaches
werenotconsidered. GO-OED’scomputationissignificantlymorechallengingthannon-GO-OEDthat
focuses on the parameter EIG. A related effort, the OED for prediction (OED4P) framework [11], has
beenproposedbyintroducingastochasticinverseproblemaimedatfindingadistributionwhosepush-
forward through the parameter-to-observable mapping matches the observed data distribution [9, 10].
The corresponding update distribution for the parameters is similar to the Bayesian posterior, but
replaces the marginal likelihood with the initial push-forward distribution of the predictive QoIs. As
a result of avoiding the marginal likelihood, the update distribution and its push-forward can be eas-
ily sampled, and the expected KL divergence from the initial to the update distributions (and for
their push-forward counterparts) can be estimated inexpensively. Like other data consistent inver-
sion approaches, OED4P is flexible but also struggles to scale with the dimensionality of the data
and the number of experiments as the push-forward mapping is harder to approximate. Moreover,
OED4P is built upon principles differing from Bayesian probability, where the latter features posterior
distributions that emerge from conditioning on new data instead.
2

Inthispaper,wepresentnewcomputationalapproachesforaBayesianpredictiveGO-OEDmethod
that estimates and optimizes the EIG in the predictive QoIs while accommodating nonlinear observa-
tion and prediction models. In particular, we propose a new NMC estimator for the EIG in the QoIs.
A key component of this estimator is computing the posterior-predictive probability density function
(PDF) of the QoIs. To achieve this, our approach relies on 1) a method to sample the posterior (along
withthecorrespondingposterior-predictiveQoIs)and2)amethodtoestimatetheposterior-predictive
PDF from the samples. We employ MCMC [2, 49, 8] for parameter posterior sampling, which is then
propagated through the prediction model to generate posterior-predictive samples of the QoIs. We
approximate the posterior-predictive PDF using a tuned kernel density estimation (KDE), enabling
the computation of the KL divergence from the prior-predictive to posterior-predictive distributions.
These choices may be exchanged with other algorithms depending on the problem or computational
considerations. Notably, while MCMC provides asymptotic convergence to the posterior distribution
and is widely studied with numerous variants and implementations, it can become difficult to scale
beyond hundreds of dimensions and requires an explicit likelihood. MCMC can be replaced with
other posterior sampling algorithms, such as sequential Monte Carlo [15] and approximate Bayesian
computation [55]. Similarly, KDE can be substituted with other density estimation methods, such
as Gaussian mixture models or non-parametric techniques like k-nearest neighbors. Finally, the GO-
OED design is found by maximizing a MC average of the predictive KL divergence under different
samples of potential experimental observations. Since this optimization involves noisy objective, we
employ Bayesian optimization (BO) [37, 30, 44, 54, 24, 56] for its global optimization capabilities, lack
of gradient dependence, and suitability for both continuous and discrete design settings.
We consider the Bayesian predictive GO-OED formulation for nonlinear observation and nonlin-
ear prediction models based on optimizing the EIG in the predictive QoIs. The key novelty and
contributions of our work can be summarized as follows.
• WeproposecomputationalmethodsforapproximatingtheexpectedutilityforGO-OEDthrough
a nested MC estimator powered by MCMC and KDE, and optimizing it with BO.
• We demonstrate GO-OED on benchmark tests and a convection-diffusion sensor placement ap-
plication, while contrasting the differences between GO-OED and non-GO-OED results.
The remainder of this paper is structured as follows. Section 2 presents the nonlinear Bayesian
GO-OED formulation. Section 3 details the numerical methods used to solve the GO-OED problem.
Section 4 provides three examples of GO-OED problems to demonstrate our GO-OED method, along
withdiscussionsandinterpretationsoftheresults. Finally,Sec.5offersconcludingremarks,discussions
on limitations, and ideas of future work.
2 Problem Formulation
Consider an observation model in the form
y = G(θ,d)+ϵ (1)
wherey ∈ Y ⊆ Rny istheobservationdata,θ ∈ Θ ⊆ Rn θ thevectorofmodelparameters,d ∈ D ⊆ Rn d
the experimental design vector, G : Θ×D → Rny a nonlinear observation forward model (parameter-
to-observable mapping), and ϵ ∈ Rny the observation error. Under the Bayesian perspective, θ is
modeled as a random vector whose PDF represents the belief (i.e., uncertainty) about θ. When new
data y is acquired from an experiment performed at design d, the PDF of θ is updated via Bayes’
rule:
p(y|θ,d)p(θ|d)
p(θ|y,d) = (2)
p(y|d)
3

where p(θ|d) is the prior PDF, p(y|θ,d) is the likelihood, p(y|d) is the marginal likelihood (model
evidence), andp(θ|y,d)istheposteriorPDF.Thepriorthusdepictstheuncertaintyinθ beforeseeing
any data, and the posterior depicts the updated uncertainty after observing y from an experiment
performed at d. We can reasonably assume that the prior is unchanged by the design alone, i.e.,
p(θ|d) = p(θ). The likelihood corresponding to Eqn. (1) can be evaluated through the PDF of ϵ:
| p(y|θ,d) | = p (y−G(θ,d)). |     |     |     |     |     |     |     |     |     |     |
| -------- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ϵ
| Further | consider | a   | prediction | model |     |            |     |     |     |     |     |
| ------- | -------- | --- | ---------- | ----- | --- | ---------- | --- | --- | --- | --- | --- |
|         |          |     |            |       |     | z = H(θ,η) |     |     |     |     | (3) |
where z ∈ Z ⊆ Rnz is the vector of predictive QoIs that depends on the model parameters θ (but
does not depend on the experimental design d) and prediction stochastic variable η ∈ Rnη, and
Θ×Rnη
H : → Z is a nonlinear stochastic prediction forward model (parameter-to-QoI mapping).
Figure 1 illustrates the relationship of θ, y, d, and z through the observation and prediction models.
Figure 1: Overview of the relationships among different variables in the GO-OED framework.
The prior-predictive and posterior-predictive PDFs for z are respectively
(cid:90)
|     |     |     |     | p(z) | =   | p(z|θ)p(θ)dθ, |     |     |     |     | (4) |
| --- | --- | --- | --- | ---- | --- | ------------- | --- | --- | --- | --- | --- |
Θ
(cid:90)
|     |     |     |     | p(z|y,d) | =   | p(z|θ)p(θ|y,d)dθ. |     |     |     |     | (5) |
| --- | --- | --- | --- | -------- | --- | ----------------- | --- | --- | --- | --- | --- |
Θ
Ifthepredictionisdeterministicz = H(θ)(i.e.,nopredictionstochasticityη)thentherespectivePDFs
conditions.1
are defined by pushforward probability measures under suitable Whether stochastic or
| deterministic, | we  | proceed | with | using z | to denote | the | predictive | QoIs. |     |     |     |
| -------------- | --- | ------- | ---- | ------- | --------- | --- | ---------- | ----- | --- | --- | --- |
Wetakeadecision-theoreticapproach[35]toquantifythevalueofanexperiment. Letu(d,y,θ)be
the utility when y is obtained from an experiment performed at design d and the true data-generating
parameters are θ. Since θ and y are unknown when designing the experiment, we take their joint
| expectation | to arrive | at  | the expected | utility  |          |                       |     |     |     |     |     |
| ----------- | --------- | --- | ------------ | -------- | -------- | --------------------- | --- | --- | --- | --- | --- |
|             |           |     |              | (cid:90) | (cid:90) |                       |     |     |     |     |     |
|             |           |     |              | U(d) =   |          | u(d,y,θ)p(θ,y|d)dθdy. |     |     |     |     | (6) |
|             |           |     |              |          | Y Θ      |                       |     |     |     |     |     |
In non-GO-OED, u(d,y,θ) is typically chosen to be the KL divergence from the θ-prior to the
θ-posterior:
|     |     |         |     |          |     |         | (cid:90)   |     | (cid:20) p(θ|y,d) | (cid:21) |     |
| --- | --- | ------- | --- | -------- | --- | ------- | ---------- | --- | ----------------- | -------- | --- |
|     |     |         |     | (cid:0)  |     | (cid:1) |            |     |                   |          |     |
|     |     | u (d,y) | :=  | D p      | ||p | =       | p(θ|y,d)ln |     |                   | dθ,      | (7) |
|     |     | θ       |     | KL θ|y,d |     | θ       |            |     | p(θ)              |          |     |
Θ
1InsituationswherewecanseparateEqn.(3)intodeterministicandstochasticparts,e.g.,H(θ,η)=H(θ)+η,then
wemakethedistinctionbetweenprior-/posterior-predictive andprior-/posterior-pushforward PDFs. “Predictive”refers
to z, and “pushforward” refers to the deterministic prediction portion (e.g., H(θ)). The two names coincide when the
| prediction | model is | deterministic: |     | z=H(θ). |     |     |     |     |     |     |     |
| ---------- | -------- | -------------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
4

which happens to be independent of θ since it is integrated out. Substituting Eqn. (7) into Eqn. (6)
yields
|     |     |       | (cid:90) (cid:90) |     | (cid:20) |          | (cid:21)   |     |     |         |          |         |     |
| --- | --- | ----- | ----------------- | --- | -------- | -------- | ---------- | --- | --- | ------- | -------- | ------- | --- |
|     |     |       |                   |     |          | p(θ|y,d) |            |     |     | (cid:2) |          | (cid:3) |     |
|     | U   | (d) = | p(θ|y,d)ln        |     |          |          | p(y|d)dθdy |     | = E | D       | (p       | ||p )   | (8) |
|     | θ   |       |                   |     |          |          |            |     |     | y|d     | KL θ|y,d | θ       |     |
p(θ)
Y Θ
|     |     |     | (cid:90) (cid:90) |     | (cid:20) |     | (cid:21) |     |     |     |     |     |     |
| --- | --- | --- | ----------------- | --- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- |
p(θ,y|d)
|     |     | =   | p(θ,y|d)ln |     |     |     | dθdy |     | = I(θ;y|d), |     |     |     | (9) |
| --- | --- | --- | ---------- | --- | --- | --- | ---- | --- | ----------- | --- | --- | --- | --- |
p(y|d)p(θ)
Y Θ
which is the expected KL divergence (or EIG) on the predictive QoIs θ (per Eqn. (8)) and also the
| MI between | y   | and θ | conditioned |     | on d (per | Eqn. | (9)) | [35]. |     |     |     |     |     |
| ---------- | --- | ----- | ----------- | --- | --------- | ---- | ---- | ----- | --- | --- | --- | --- | --- |
Since GO-OED now targets the predictive QoIs z, we follow [7] and analogously choose u(d,y,θ)
to be the KL divergence from the z-prior-predictive to the z-posterior-predictive:
|     |     |     |     |     |     |     | (cid:90) |     | (cid:20) |     | (cid:21) |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | -------- | --- | -------- | --- | --- |
p(z|y,d)
|     |     | u   | (d,y) | := D | (cid:0) p | ||p | (cid:1) = | p(z|y,d)ln |     |     | dz, |     | (10) |
| --- | --- | --- | ----- | ---- | --------- | --- | --------- | ---------- | --- | --- | --- | --- | ---- |
|     |     |     | z     |      | KL z|y,d  |     | z         |            |     |     |     |     |      |
p(z)
Z
which again happens to be independent of θ. Substituting Eqn. (10) into Eqn. (6), we obtain
|     |      |     |                   |     | (cid:20) |          | (cid:21)   |     |     |         |           |         |      |
| --- | ---- | --- | ----------------- | --- | -------- | -------- | ---------- | --- | --- | ------- | --------- | ------- | ---- |
|     |      |     | (cid:90) (cid:90) |     |          | p(z|y,d) |            |     |     |         |           |         |      |
|     |      |     |                   |     |          |          |            |     | E   | (cid:2) |           | (cid:3) |      |
|     | U(d) | =   | p(z|y,d)ln        |     |          |          | p(y|d)dzdy |     | =   | D       | KL (p ||p | z )     | (11) |
|     |      |     |                   |     |          | p(z)     |            |     |     | y|d     | z|y,d     |         |      |
Y Z
|     |     |     | (cid:90) (cid:90) |     | (cid:20) | p(z,y|d) | (cid:21) |     |             |     |     |     |      |
| --- | --- | --- | ----------------- | --- | -------- | -------- | -------- | --- | ----------- | --- | --- | --- | ---- |
|     |     | =   | p(z,y|d)ln        |     |          |          | dzdy     |     | = I(z;y|d), |     |     |     | (12) |
p(y|d)p(z)
Y Z
which is the expected KL divergence (or EIG) on the predictive QoIs z (per Eqn. (11)) and also the
MI between y and z conditioned on d (per Eqn. (12)). Notably, as stated by Theorem 1 in [7],
|     |     |     |     |     |     | I(z;y|d) | ≤ I(θ;y|d) |     |     |     |     |     | (13) |
| --- | --- | --- | --- | --- | --- | -------- | ---------- | --- | --- | --- | --- | --- | ---- |
with equality if z is a one-to-one transformation of θ. That is, the EIG (or MI) on the predictive QoIs
| z is always | less | or equal | than | the | EIG (or | MI) | on the | parameters | θ.  |     |     |     |     |
| ----------- | ---- | -------- | ---- | --- | ------- | --- | ------ | ---------- | --- | --- | --- | --- | --- |
Lastly, solving the GO-OED problem entails finding the optimal design from a design space D to
| maximize | the expected |     | utility: |     |     |      |             |     |     |     |     |     |      |
| -------- | ------------ | --- | -------- | --- | --- | ---- | ----------- | --- | --- | --- | --- | --- | ---- |
|          |              |     |          |     |     | d∗ = | argmaxU(d). |     |     |     |     |     | (14) |
d∈D
| 3 Numerical |     |       | Methods    |     |     |     |          |         |     |     |     |     |     |
| ----------- | --- | ----- | ---------- | --- | --- | --- | -------- | ------- | --- | --- | --- | --- | --- |
| 3.1 Monte   |     | Carlo | Estimation |     | of  | the | Expected | Utility |     |     |     |     |     |
In order to solve the GO-OED problem in Eqn. (14), we need to be able to evaluate U(d). However,
U(d) generally does not have a closed form and must be approximated numerically. We proceed to
| build a | MC estimator |     | for U(d). |     |     |     |     |     |     |     |     |     |     |
| ------- | ------------ | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
5

| An initial |     | MC estimator |     | for Eqn.          | (11) | may | be written | as       |     |     |     |     |
| ---------- | --- | ------------ | --- | ----------------- | ---- | --- | ---------- | -------- | --- | --- | --- | --- |
|            |     |              |     | (cid:90) (cid:90) |      |     | (cid:20)   | (cid:21) |     |     |     |     |
p(z|y,d)
|     |     | U(d) | =   |     | p(z|y,d)ln |     |     | p(y|d)dzdy |     |     |     |     |
| --- | --- | ---- | --- | --- | ---------- | --- | --- | ---------- | --- | --- | --- | --- |
p(z)
Y Z
|     |     |     |     | (cid:90) (cid:90) | (cid:20) |     | (cid:21) |     |     |     |     |     |
| --- | --- | --- | --- | ----------------- | -------- | --- | -------- | --- | --- | --- | --- | --- |
p(z|y,d)
|     |     |     | =   |     | ln  |     | p(y,z|d)dzdy |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- | --- | --- |
p(z)
Y Z
|     |     |     |     | (cid:90) (cid:90) | (cid:90) | (cid:20) | (cid:21) |     |     |     |     |     |
| --- | --- | --- | --- | ----------------- | -------- | -------- | -------- | --- | --- | --- | --- | --- |
p(z|y,d)
|     |     |     | =   |     | ln  |     |     | p(θ,y,z|d)dθdzdy |     |     |     | (15) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | --- | ---- |
p(z)
|     |     |     |     | Y                 | Z Θ      |          |          |                          |     |     |     |     |
| --- | --- | --- | --- | ----------------- | -------- | -------- | -------- | ------------------------ | --- | --- | --- | --- |
|     |     |     |     |                   |          | (cid:20) | (cid:21) |                          |     |     |     |     |
|     |     |     |     | (cid:90) (cid:90) | (cid:90) | p(z|y,d) |          |                          |     |     |     |     |
|     |     |     | =   |                   | ln       |          |          | p(θ)p(y|θ,d)p(z|θ)dθdzdy |     |     |     |     |
p(z)
|     |     |     |     | Y   | Z Θ |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n
|     |     |     |     | 1 (cid:88)(cid:110) |     | (cid:104)      |     | (cid:105) (cid:104) |         | (cid:105)(cid:111) |     |      |
| --- | --- | --- | --- | ------------------- | --- | -------------- | --- | ------------------- | ------- | ------------------ | --- | ---- |
|     |     |     | ≈   |                     | ln  | p(z(i)|y(i),d) |     | −ln                 | p(z(i)) | ,                  |     | (16) |
n
i=1
wherewecansampleθ(i) ∼ p(θ),y(i) ∼ p(y|θ(i),d)(usingobservationmodelEqn.(1)),z(i) ∼ p(z|θ(i))
(using prediction model Eqn. (3)). We do not explicitly have the prior-predictive PDF p(z(i)), but
using MC samples we can estimate this density. However, we cannot evaluate the posterior-predictive
PDF p(z(i)|y(i),d) in the first term of Eqn. (16), nor can we directly estimate this conditional density
from MC samples since we do not have multiple z samples for each y(i). This motivates the following
| NMC estimator, |     | continuing |     | from              | Eqn.     | (15):             |          |                  |     |     |     |     |
| -------------- | --- | ---------- | --- | ----------------- | -------- | ----------------- | -------- | ---------------- | --- | --- | --- | --- |
|                |     |            |     | (cid:90) (cid:90) | (cid:90) | (cid:20) p(z|y,d) | (cid:21) |                  |     |     |     |     |
|                |     | U(d)       | =   |                   | ln       |                   |          | p(θ,y,z|d)dθdzdy |     |     |     |     |
p(z)
|     |     |     |     | Y Z               | Θ        |                   |          |                            |     |     |     |     |
| --- | --- | --- | --- | ----------------- | -------- | ----------------- | -------- | -------------------------- | --- | --- | --- | --- |
|     |     |     |     | (cid:90) (cid:90) | (cid:90) | (cid:20) p(z|y,d) | (cid:21) |                            |     |     |     |     |
|     |     |     | =   |                   | ln       |                   |          | p(y|d)p(θ|y,d)p(z|θ)dθdzdy |     |     |     |     |
p(z)
|     |     |     |     | Y Θ            | Z   |            |                     |     |           |             |            |      |
| --- | --- | --- | --- | -------------- | --- | ---------- | ------------------- | --- | --------- | ----------- | ---------- | ---- |
|     |     |     |     |                |    |            |                     |     |           |             |           |      |
|     |     |     |     | n              |     | nin        |                     |     |           |             |            |      |
|     |     |     |     | 1 (cid:88)out |     | 1 (cid:88) | (cid:104)           |     | (cid:105) | (cid:104)   | (cid:105) |      |
|     |     |     | ≈   |                |     |            | ln p(z(i,j)|y(i),d) |     |           | −ln p(z(i)) |            | (17) |
|     |     |     |     | n              |     | n          |                     |     |           |             |            |      |
|     |     |     |     | out i=1        |    | in j=1     |                     |     |           |             |           |      |
where n and n are respectively the number of samples for the outer and inner loops. For the first
|     | out | in  |     |     |     |     |      |     |     |     |       |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | ----- | --- |
|     |     |     |     |     |     |     | y(i) |     |     |     | θ˜(i) |     |
term, the outer loop is tasked with sampling ∼ p(y|d), which is achieved by sampling ∼ p(θ)
p(y|θ˜(i)
followed by y(i) ∼ ,d). The inner loop then samples θ(i,j) ∼ p(θ|y(i),d) and z(i,j) ∼ p(z|θ(i,j)).
For the second term, since ln[p(z)] is independent from both y and d, the term may be estimated
separately from the above loops. Here we write its estimation under the outer loop so to use the same
| θ˜(i) |     |     |     |     |     | z(i) |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
samples to generate the prior-predictive samples, but noting that this is done only once at the
beginning of the d optimization and need not be repeated at each d (see Algorithm 1). Furthermore,
|     |     |     |     |     |     |     |     | (cid:2) | (cid:3) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------- | --- | --- | --- |
if one is interested only in identifying d∗, then the ln p(z(i)) term can be omitted altogether, as it is
independent of d and does not influence the optimal design location. However, if one is also interested
| in the EIG | values | for | various | designs, |     | the term | should | be retained. |     |     |     |     |
| ---------- | ------ | --- | ------- | -------- | --- | -------- | ------ | ------------ | --- | --- | --- | --- |
The key of the NMC structure is that it allows multiple z(i,j) samples to be generated for each
y(i), and hence density estimation can be carried out for p(z|y(i),d). Furthermore, while the prior,
|     |     |     |     |     |     |     |     |     | θ(i,j) | p(θ|y(i),d) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | ----------- | --- | --- |
likelihood, and predictive sampling all can be done easily, ∼ is posterior sampling
and non-trivial. In the next section, we discuss our approach to these two numerical challenges in the
| MC estimator  |        | for U(d): | posterior |     | sampling | and | density    | estimation. |     |     |     |     |
| ------------- | ------ | --------- | --------- | --- | -------- | --- | ---------- | ----------- | --- | --- | --- | --- |
| 3.2 Posterior |        | Sampling  |           | and | Density  |     | Estimation |             |     |     |     |     |
| 3.2.1         | Markov | Chain     | Monte     |     | Carlo    | for | Sampling   | p(θ|y(i),d) |     |     |     |     |
We elect to perform posterior sampling via MCMC, although the overall GO-OED framework is
agnostic to the choice of posterior sampling method. MCMC will asymptotically sample the posterior
6

distribution under sufficient conditions of ergodicity and detailed balance. In particular, we adopt
an existing parallel Python MCMC implementation called emcee [22]. Emcee is built upon the affine
invariant stretch move algorithm [25] that is designed to perform well under all linear transformations
and therefore insensitive to correlation among parameters. The algorithm involves an ensemble of
n walkers S = {θ ,θ ,··· ,θ }. For the ith walker currently at θ , the proposal procedure first
| w   |     | 1 2 | nw  |     |     |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
randomly samples a θ among the current positions of the other (n −1) walkers and then computes
|     |     | j   |     |     |       |      |      | w   |      |
| --- | --- | --- | --- | --- | ----- | ---- | ---- | --- | ---- |
|     |     |     |     |     | θ = θ | +γ(θ | −θ ) |     | (18) |
|     |     |     |     |     | p     | j    | i j  |     |      |
(cid:16) (cid:17)
1
where γ is drawn from a PDF p(γ) satisfying p = γp(γ) in order to achieve the affine invariant
γ
| property. | For example | [25] | uses |      |          |     |                    |     |      |
| --------- | ----------- | ---- | ---- | ---- | -------- | --- | ------------------ | --- | ---- |
|           |             |      |      |      | (cid:40) |     | (cid:2)1,a (cid:3) |     |      |
|           |             |      |      |      |          | √ 1 | if γ ∈             |     |      |
|           |             |      |      |      |          | γ   | a                  |     |      |
|           |             |      |      | p(γ) | ∝        |     |                    |     | (19) |
|           |             |      |      |      |          | 0   | otherwise          |     |      |
where a > 1 is an adjustable hyperparameter. Detailed balance is satisfied if the proposed point is
| accepted with | probability |     |     |     |          |     |           |          |      |
| ------------- | ----------- | --- | --- | --- | -------- | --- | --------- | -------- | ---- |
|               |             |     |     |     | (cid:18) |     | p(θ |y,d) | (cid:19) |      |
|               |             |     |     |     | 1,γn     | −1  | p         |          |      |
|               |             |     |     | α = | min      | θ   |           |          | (20) |
p(θ |y,d)
i
where the posterior density ratio can be calculated from just the prior and likelihood (marginal likeli-
hood terms cancel out in the ratio). The emcee package further parallelizes the algorithm by splitting
all walkers into two subsets, where walkers from within each subset are then updated by proposing
from the other subset. The use of multiple walkers can potentially provide better exploration of
| multi-modal | posteriors. |     |     |     |     |     |     |     |     |
| ----------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
y(i)
We note that in the GO-OED context, the posterior sampling is done conditioning on each
|     |     |     |     |     | θ˜(i) |     |     | y(i) |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | ---- | --- |
sample, and we always have access to the true that generated this (see the sampling procedure
θ˜(i)
described just below Eqn. (17)). Hence, MCMC can be accelerated by initializing the walkers at ,
which corresponds to an “oracle estimator” that is generally much closer to the center region of the
posterior than a randomly initialized point from the prior. Thus, MCMC in GO-OED is more benign,
and requires fewer iterations, than a typical Bayesian inference problem. However, for unidentifiable
and multi-modal posteriors, this technique is less effective and samplers suited for multi-modality may
be more appropriate [18, 33, 45, 42, 13]. As with general MCMC, convergence diagnostics should be
evaluated to make sure the choice of sampler and its parameters are amenable to the problem [16, 50].
| 3.2.2 Kernel |     | Density | Estimation |     | for p(z) | and | p(z|y(i),d) |     |     |
| ------------ | --- | ------- | ---------- | --- | -------- | --- | ----------- | --- | --- |
We perform density estimation for the prior- and posterior-predictive PDFs, respectively p(z) and
p(z|y(i),d), using KDE. Given samples (z ,z ,··· ,z ), the estimated PDF from KDE is
|     |     |     |     |     | 1 2 |     | n   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n
1 (cid:88)
|     |     |     |     | pˆ B | (z) = |     | K B (z−z i ) |     | (21) |
| --- | --- | --- | --- | ---- | ----- | --- | ------------ | --- | ---- |
n
i=1
where K is the kernel and B is its bandwidth matrix. We use the Scikit-Learn KDE implementation
B
[43] that employs an isotropic Gaussian kernel with B = diag(b2,b2,...,b2):
|     |     |     |     |          | nz       |     | (cid:20) | )2(cid:21) |      |
| --- | --- | --- | --- | -------- | -------- | --- | -------- | ---------- | ---- |
|     |     |     |     |          | (cid:89) | 1   | (z −z    |            |      |
|     |     |     |     |          |          | √   | j        | ij         |      |
|     |     |     | K B | (z−z i ) | =        |     | exp −    | .          | (22) |
|     |     |     |     |          |          | 2πb | 2b2      |            |      |
j=1
7

Thus, b plays the role of standard deviation of the kernel, and smaller b leads to sharper peaks around
each sample while larger b induces a more diffusive effect. When applying KDE to p(z|y(i),d), the
optimalchoiceofbmayvaryforeachy(i)
|     |     |     |     | sampleandeverynewd. |     | Whilevariousmethodsforselecting |     |     |
| --- | --- | --- | --- | ------------------- | --- | ------------------------------- | --- | --- |
b have been proposed [41, 12, 31], they become computationally taxing if these calculations must be
repeated for every y(i) sample and each new d. Instead, to maintain a reasonable computational cost
for bandwidth selection, at each d, we perform 5-fold cross-validation to select the optimal b during
the first few outer-loop iterations, and then choose the average value of those optimal b’s and fix it
in all subsequent computations for that d. Bandwidth can certainly affect the estimation of U(d),
where too small of a bandwidth produces sharper posteriors and therefore higher perceived EIG and
overestimate of U(d), while too large a bandwidth tends to underestimate U(d). We will explore the
| effects | of KDE bandwidth |              | in the numerical | experiments. |     |     |     |     |
| ------- | ---------------- | ------------ | ---------------- | ------------ | --- | --- | --- | --- |
| 3.3     | Bayesian         | Optimization |                  |              |     |     |     |     |
Lastly,weneedanoptimizationalgorithmtosolveEqn.(14). Suchalgorithmneedstohandlenoisyob-
jectivessinceonlyMCestimatesofU(d)areavailable. Gridsearchmaybefeasibleforlowdimensional
d (e.g., n ≤ 3) but the number of grid points grows exponentially with n . While previous efforts
|     | d   |     |     |     |     |     | d   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
have investigated derivative-free (e.g., nonlinear simplex and simultaneous perturbation stochastic ap-
proximation) [28] and gradient-based (e.g., Robbins-Monro and sample average approximation) [29]
optimization methods in the context of non-GO-OED, the former can be slow in convergence and the
| latter requires | gradient |     | access and more | prone to local | optima. |     |     |     |
| --------------- | -------- | --- | --------------- | -------------- | ------- | --- | --- | --- |
We explore the use of BO in this work favoring its globally convergent properties, high sample
efficiency and noise tolerance, and suitability for expensive objective function evaluations. In partic-
ular, we adopt the Nogueira Python BO package [39]. BO describes the objective function U as a
Gaussian process (GP) [48, 26], and its GP prior can be updated to a posterior analytically when
new “observations” (i.e., evaluations) of U become available. The next evaluation point for U is then
determined by optimizing a relevant acquisition function derived from the GP, which does not require
gradient of U. We summarize below the three main BO steps along with our choice of algorithm
settings.
| 3.3.1 | Step 1: | Gaussian | Process Regression |     |     |     |     |     |
| ----- | ------- | -------- | ------------------ | --- | --- | --- | --- | --- |
BO uses a GP to represent the uncertainty of a random function U : D → R that we wish to optimize.
The GP is specified by a mean function m(d) and covariance kernel k(d,d′). While different kernel
choices are possible, we adopt the Mat´ern kernel [48], a popular choice that also generalizes the radial
basis function:
|     |     |         |           | (cid:32)√            |              | (cid:32)√            |          |      |
| --- | --- | ------- | --------- | -------------------- | ------------ | -------------------- | -------- | ---- |
|     |     |         |           |                      | (cid:33)ν    |                      | (cid:33) |      |
|     |     |         | 1         | 2ν(cid:13)           |              | 2ν(cid:13)           |          |      |
|     |     | k(d,d′) |           | (cid:13)d−d′(cid:13) |              | (cid:13)d−d′(cid:13) |          |      |
|     |     |         | =         |                      | (cid:13) B ν |                      | (cid:13) | (23) |
|     |     |         | Γ(ν) 2ν−1 | l                    | 2            | l                    | 2        |      |
whereν controlsthesmoothness, l isthelengthscale, Γisthegammafunction, andB isthemodified
ν
Bessel function. For simplicity, we fix l = 1 and ν = 2.5 to their default values in the package.
However, these hyperparameters certainly can be re-tuned, such as after every few updates of the GP,
to further enhance performance. As new evaluations of the random function U = [U(1),...,U(k)]⊤
at locations D = [d(1),...,d(k)]⊤ become available, the GP’s prior mean and covariance are updated
Cov[U(d),U(d′)|{D,U}]
to the posterior mean m(d|{D,U}) and covariance following standard GP
| regression | update | formulas | [48]. |     |     |     |     |     |
| ---------- | ------ | -------- | ----- | --- | --- | --- | --- | --- |
8

3.3.2 Step 2: Acquisition Function
Theselectionofthenextlocation, d(k+1), toevaluateU isguidedbyareal-valuedacquisition function,
denoted as a(d). At each BO iteration, the acquisition function is updated using the latest posterior
GP and subsequently optimized to determine the next evaluation point:
d(k+1) = argmaxa(d). (24)
d∈D
The acquisition function serves as a heuristic to guide the BO algorithm towards regions with high
potential for containing the optimum of the optimization problem in Eqn. (14). Since the acquisition
function must be optimized at every iteration, it needs to be computationally inexpensive to evaluate.
Various acquisition function have been proposed in the BO literature, including the upper confi-
dence bound (UCB), probability of improvement (PI), and expected improvement (EI) (see, e.g., [30,
37, 58]). In our work, we adopt a 99.5% UCB, defined as
a(d) = m(d|{D,U})+κσ(d|{D,U}), (25)
where κ = 2.56 is fixed to correspond to a 99.5% confidence level of the GP, and σ(d|{D,U}) :=
(cid:112)
Cov[U(d),U(d)|{D,U}] is the GP posterior standard deviation. A high value of a(d) thus reflects
acombinationofhighmeanvalue(i.e.,toexploitthecurrentGPestimate)andhighstandarddeviation
(i.e., to explore regions with high GP uncertainty).
3.3.3 Step 3: Optimization Update
The next location d(k+1) to evaluate U is then selected by maximizing the acquisition function. This
inner optimization subproblem is inexpensive by design and needs not be solved very accurately in
practice. We solve it using the limited-memory Broyden-Fletcher-Goldfarb-Shanno algorithm with
box constraints (L-BFGS-B) [38][Ch. 7] and with multiple restarts. Upon obtaining U(d(k+1)), the
GP can then be updated via Step 1. The cycle can be repeated until we reach a stopping criterion
(e.g., maximum allowable iteration, lack of improvement to the highest value of U(d) encountered).
3.4 Summary of the Overall Algorithm
Pseudocode for our overall MCMC-based GO-OED algorithm is provided in Algorithm 1.
4 Numerical Experiments and Results
We present a series of numerical experiments with increasing complexity and designed to illuminate
different aspects of the GO-OED approach. Section 4.1 starts with several cases with one-dimensional
(1D) parameter, observation, and design spaces. The primary purposes of these examples are to
validate GO-OED by comparing it with accessible and accurate non-GO-OED results under situations
where theory shows they should agree, and to explore GO-OED’s numerical behavior (e.g., effect of
KDE bandwidth). Section 4.2 increases to two-dimensional (2D) parameter, observation, and design
spaces, demonstratingtheeffectivenessofBO.Section4.3furtherextendstomulti-dimensionalspaces,
focusing on computational cost as sample sizes and dimensionality vary. Lastly, Sec. 4.4 presents a
problem of sensor placement in a convection-diffusion field with predictive QoIs that include future
concentrations at various locations and flux across a boundary. The last problem involves even higher
dimensional settings and provides illustrations that involves physics-based modeling. Unless stated
otherwise, all numerical examples use sample sizes of n = 1000 and n = 1000.
in out
9

| Algorithm | 1   | MCMC-based |     | GO-OED. |     |     |     |     |     |     |     |     |
| --------- | --- | ---------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
Input: Priorp(θ); observationforwardmodelG(θ,d); likelihoodp(y|θ,d); predictionmodelH(θ,η);
predictive-likelihood p(z|θ); MC sample size n , n ; initial design d ; emcee hyperparameters
|     |     |     |     |     |     |     |     | out | in  |     | 0   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n , a; KDE kernel hyperparameter h; BO hyperparameters ν, l, termination criteria;
w
|     |     |     |     | θ(i) |     |     |     |     |     | z(i) | p(z|θ(i)), |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | ---- | ---------- | --- |
1: Draw n prior samples ∼ p(θ) and prior-predictive samples ∼ estimate prior-
out
| predictive | PDF         |             | p(z) using | KDE      | (Sec.     | 3.2.2) | † ; |     |     |     |     |     |
| ---------- | ----------- | ----------- | ---------- | -------- | --------- | ------ | --- | --- | --- | --- | --- | --- |
| Set        | k = 0,      | initial     | d ;        |          |           |        |     |     |     |     |     |     |
| 2:         |             |             | 0          |          |           |        |     |     |     |     |     |     |
| 3: while   | BO          | termination |            | criteria | not       | met    | do  |     |     |     |     |     |
| 4: for     | i = 1,...,n |             | out do     |          |           |        |     |     |     |     |     |     |
|            |             | θ˜(i)       |            |          | p(y|θ˜(i) |        |     |     |     |     |     |     |
| 5:         | Sample      |             | ∼ p(θ),    | y(i)     | ∼         | ,d     | );  |     |     |     |     |     |
k
| 6:  | for j = | 1,...,n   | in  | do     |               |     |     |      |       |         |     |     |
| --- | ------- | --------- | --- | ------ | ------------- | --- | --- | ---- | ----- | ------- | --- | --- |
|     | Sample  | posterior |     | θ(i,j) | ∼ p(θ|y(i),d) |     | via | MCMC | (Sec. | 3.2.1); |     |     |
7:
| 8:  | Sample | posterior-predictive |     |     |     | z(i,j) | ∼ p(z|θ(i,j)); |     |     |     |     |     |
| --- | ------ | -------------------- | --- | --- | --- | ------ | -------------- | --- | --- | --- | --- | --- |
p(z|y(i),d)
| 9:  | Estimate |     | posterior-predictive |     |     | PDF |     |     | using KDE | (Sec. | 3.2.2); |     |
| --- | -------- | --- | -------------------- | --- | --- | --- | --- | --- | --------- | ----- | ------- | --- |
end for
10:
| 11: end | for |     |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|         |     |     |     |     |    |     |     |     |     |     |    |     |
nin
|              |     |      |     | n (cid:88)out | 1    |          | (cid:104)       |     | (cid:105) | (cid:104) | (cid:105)      |     |
| ------------ | --- | ---- | --- | -------------- | ---- | -------- | --------------- | --- | --------- | --------- | --------------- | --- |
|              |     |      |     | 1              |      | (cid:88) | p(z(i,j)|y(i),d |     |           | p(z(i))   |                 | †   |
| 12: Estimate |     | U(d  | ) ≈ |                |      | ln       |                 |     | ) −ln     |           | (see Eqn. (17)) | ;   |
|              |     |      | k   | no             | n    |          |                 |     | k         |           |                 |     |
|              |     |      |     | ut             |  in |          |                 |     |           |           |                |     |
|              |     |      |     | i=1            |      | j=1      |                 |     |           |           |                 |     |
| 13: Update   | GP  | mean | and | covariance     |      | (Sec.    | 3.3.1);         |     |           |           |                 |     |
14: Optimize updated GP acquisition function to identify next point d to evaluate objective
k+1
| (Sec.      | 3.3.2  | and    | 3.3.3);   |     |          |     |     |     |         |     |     |     |
| ---------- | ------ | ------ | --------- | --- | -------- | --- | --- | --- | ------- | --- | --- | --- |
| 15: k      | = k+1; |        |           |     |          |     |     |     |         |     |     |     |
| 16: end    | while  |        |           |     |          |     |     |     |         |     |     |     |
|            |        |        |           |     |          |     | d∗, |     | U(d∗);  |     |     |     |
| 17: Return | d k    | as the | numerical |     | estimate | for | and | U(d | k ) for |     |     |     |
| †          |        |        | d∗        |     |          |     |     |     |         |     |     |     |
Note: if only seeking and not explicitly the EIG values, Step 1 may be skipped, and Step 12 can
| omit the | ln (cid:2) p(z(i)) | (cid:3) | term | because  | it does | not | depend | on  | d.  |     |     |     |
| -------- | ------------------ | ------- | ---- | -------- | ------- | --- | ------ | --- | --- | --- | --- | --- |
| 4.1 1D   | Nonlinear          |         | Test | Problems |         |     |        |     |     |     |     |     |
Webeginwitha1Dtestproblemfrom[28]toexploresomebasicpropertiesofourGO-OEDapproach.
| Consider | a nonlinear |     | observation |     | model: |                          |     |     |     |     |     |      |
| -------- | ----------- | --- | ----------- | --- | ------ | ------------------------ | --- | --- | --- | --- | --- | ---- |
|          |             |     |             |     | y(θ,d) | = G(θ,d)+ϵ               |     |     |     |     |     |      |
|          |             |     |             |     |        | = θ3d2+θexp(−|0.2−d|)+ϵ, |     |     |     |     |     | (26) |
where all variables are scalar, d ∈ [0,1], ϵ ∼ N(0,10−4), and prior θ ∼ U(0,1). With this observation
model, below we present cases involving different combinations of prediction models.
Case BM First, we set up a benchmark (BM) case where the prediction model is θ itself:
|     |     |     |     |     |     | z   | = H(θ) | =   | θ.  |     |     | (27) |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | ---- |
GO-OED therefore coincides with non-GO-OED and near-identical results are expected. As a high-
accuracy reference solution, we estimate U(d) using a gridding method on a fine grid of 2000 nodes
for discretizing the parameter space Θ = [0,1]. The unnormalized posterior PDF (i.e., likelihood
times prior) is calculated on this grid and then normalized by approximating the marginal likelihood
through the mid-point integration rule. However, gridding is not scalable to higher dimensional θ and
only implementable for prediction models of z = θ, therefore it is not available for other test cases.
10

Figure2ashowstheexpectedutilitycomputedusinggridding(GRID),adaptivebandwidth(ADBW)
(KDE bandwidth adaptively optimized at each d using cross-validation as described in Sec. 3.2.2), and
fixedbandwidth(BW)(KDEbandwidthfixedacrossalld,illustratedattwopre-selectedvalues)meth-
ods. MCMC used for ADBW and BW employed 1000 iterations with an additional 50 for burn-in.
While all methods preserve the general trend in the expected utility, the discrepancies of ADBW
and BW compared to the GRID reference is noticeable. Both ADBW and BW exhibit variance and
bias, which result from the underlying MCMC and KDE computations. The optimized bandwidths
for ADBW are shown in Fig. 2b across d, varying roughly between 0.0035 and 0.006. As shown in
Fig. 2a, the expected utility when setting BW to roughly ADBW’s lower (0.0035) and upper (0.006)
bandwidth limits approximately creates an envelopes around the ADBW expected utility curve. This
is consistent with the anticipated behavior described in Sec. 3.2.2, where a lower bandwidth tends to
form narrower posterior distributions and overestimate the EIG, and vice versa for higher bandwidth.
Overall, ADBW and BW perform similarly, suggesting that fixing bandwidth across the design space
may be sufficient in practice.
3.5
3.4
3.3
3.2
3.1
3.0
0.0 0.2 0.4 0.6 0.8 1.0
d
)d(U
0.0060
0.0055
0.0050
0.0045
GRID 0.0040
ADBW
BW:0.0035
BW:0.006 0.0035
0.0 0.2 0.4 0.6 0.8 1.0
d
(a) Expected utility
htdiwdnaB
(b) Optimized bandwidth values from ADBW
Figure 2: Case BM: expected utility (left) and optimized KDE bandwidth in ADBW across d (right). GRID
uses the gridding method for discretizing Θ and is treated as the reference solution. ADBW and BW are
the GO-OED estimators proposed in this paper, where ADBW uses adaptive bandwidth and BW uses fixed
bandwidth. All methods agree on the general trends although bias and variance are noticeable for the three
GO-OED methods.
Case T1 In case T1, we adopt a nonlinear prediction model that differs from the observation model:
z = H(θ) = sinθ+θexp(θ+|0.5−θ|). (28)
Since the prior for θ has compact support between [0,1], the predictive QoI is bijective for the param-
eter within this range. From Eqn. (13), a bijective parameter-to-observation mapping should lead to
the same EIG as the non-GO-OED case just as in Case BM. This is confirmed by the expected utility
curves shown in Fig. 3a, all agreeing with the trend of the non-GO-OED GRID results in Case BM
(which is equivalent to this case). The GO-OED methods here, however, exhibit additional variance
and bias from the KDE and MCMC compared to those in the BM case. This is likely due to the
increased sensitivity and variability of the mapping from θ to z. The optimized bandwidths from
ADBW is shown in Fig. 3b across d, varying roughly between 0.01 and 0.02. Similar to the previous
case, in Fig. 3aweobservethat the expected utility curves whensetting BW toaround ADBW’s lower
11

(0.01)andupper(0.02)bandwidthlimitscreateanenvelopearoundADBW,althoughtheuppercurve
(from the lower bandwidth limit) is quite tight. Given the challenges in identifying a suitable fixed
| bandwidth | a priori, | we will | focus | on the | ADBW for | upcoming | cases. |     |     |     |
| --------- | --------- | ------- | ----- | ------ | -------- | -------- | ------ | --- | --- | --- |
3.5
0.020
| 3.4 |     |     |     |     |     | 0.018 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
0.016
| 3.3 |     |     |     |     |     | htdiwdnaB |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- |
)d(U
| 3.2 |     |     |     |     |     | 0.014 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
BM, GRID
0.012
| 3.1 |     |     |     | ADBW |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
BW:0.01
|     |     |     |     | BW:0.02 |     | 0.010 |     |     |     |     |
| --- | --- | --- | --- | ------- | --- | ----- | --- | --- | --- | --- |
3.0
| 0.0 | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 | 0.0 | 0.2 | 0.4 0.6 | 0.8 | 1.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- |
|     |     |     | d   |     |     |     |     | d       |     |     |
(a) Expected utility (b) Optimized bandwidth values from ADBW
Figure 3: Case T1: expected utility (left) and optimized KDE bandwidth in ADBW across d (right). A low
bandwidth leads to an overestimated EIG, a high bandwidth leads to an underestimated EIG.
Case T2 and T3 In cases T2 and T3, we adopt observation models where z is no longer bijective
with θ. These illustrations will show that reducing the uncertainty of parameters θ is not equivalent to
reducing the uncertainty of predictive QoI z, leading to different optimal designs. Consider prediction
model T2:

|     |     |     |     |     | −100θ+25, | 0   | ≤ θ < 0.15 |     |     |     |
| --- | --- | --- | --- | --- | --------- | --- | ---------- | --- | --- | --- |


|     |     |     | z = | H(θ) = | 5, 0.15 | ≤ θ ≤ 0.7 |     |     |     | (29) |
| --- | --- | --- | --- | ------ | ------- | --------- | --- | --- | --- | ---- |
 50θ+25,
|                |       |     |     |     |                         | 0.7 < | θ ≤ 1.0 |     |     |     |
| -------------- | ----- | --- | --- | --- | ----------------------- | ----- | ------- | --- | --- | --- |
| and prediction | model | T3: |     |     |                         |       |         |     |     |     |
|                |       |     |     |     | (cid:20) (θ−µ)2(cid:21) |       |         |     |     |     |
1
√
|     |     | z = H(θ) | =   | exp | −   | with | µ = | 0.3, σ = 0.2. |     | (30) |
| --- | --- | -------- | --- | --- | --- | ---- | --- | ------------- | --- | ---- |
|     |     |          |     | 2πσ | 2σ2 |      |     |               |     |      |
The expected utility curves for T2 and T3 are shown in Fig. 4, which are significantly different from
that of BM and T1. Notably, T2 continuously increases with d roughly at a constant rate and reaches
an optimal around d = 1.0, and T3 does not “tail up” as much as T1/BM when d approaches 1.0
while reaching an optimal around d = 0.2. The figure also includes plot lines under different sample
sizes: (n ,n ) = (1000,1000),(2000,2000),(3000,3000). The lines with higher sample sizes exhibit
out in
lower variation, indicating a stabilization of the EIG estimation with increasing sample size. All lines
for each case preserve the same general trend, and their optimal design locations appear consistent
| with each | other. |     |     |     |     |     |     |     |     |     |
| --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
To further illuminate the optimal design behavior of non-GO-OED versus GO-OED, we produce
in Fig. 5 example posterior distributions when d = 0.2 (T3 GO-OED optimum) and d = 1.0 (non-
GO-OED optimum). These examples are demonstrated by conditioning on y simulated at θ = 0.1
and θ = 0.9 for parameter variety (recall prior θ ∼ U(0,1)). From Fig. 5a where the y is simulated
at θ = 0.1, d = 0.2 yields a narrower posterior (KL divergence from prior to posterior, or information
12

3.25
3.00
2.75
)d(U
2.50
2.25
2.00
1.75
| 0.0 0.2 | 0.4 0.6 | 0.8 1.0 |
| ------- | ------- | ------- |
d
T2, (nin,nout)=(2000,2000)
BM, GRID
| T1, (nin,nout)=(1000,1000) | T2, (nin,nout)=(3000,3000) |     |
| -------------------------- | -------------------------- | --- |
| T1, (nin,nout)=(2000,2000) | T3, (nin,nout)=(1000,1000) |     |
| T1, (nin,nout)=(3000,3000) | T3, (nin,nout)=(2000,2000) |     |
| T2, (nin,nout)=(1000,1000) | T3, (nin,nout)=(3000,3000) |     |
Figure4: CaseBM,T1,T2,T3: expectedutilitycomparisons. Thebenchmarkcase(BM,GRID)hasz =θ and
thereforeequaltotheparameterEIG.CaseT1hasanonlinearbutbijectivemappingfromtheparametertothe
QoIandsohasthesameEIGasBM.CasesT2andT3arenon-bijectiveQoIsandtheirEIGsarelowercompared
to the parameter EIG, per Eqn. (13). Cases using the proposed NMC estimator each has three plot lines, cor-
responding to EIG estimates under different sample sizes: (n ,n )=(1000,1000),(2000,2000),(3000,3000).
out in
13

gain, of 3.15) while d = 1.0 offers a slightly wider posterior (information gain 2.44). Figure 5b presents
another example for when y is simulated at θ = 0.9, where the opposite is observed (information gain
3.89 at d = 1.0 is higher than information gain 3.23 at d = 0.2). The variability in information gain
thus can alter the ranking of the two designs. When this procedure is repeated for many samples of
θ and y and taking the expectation, it is the expected information gain on θ that becomes higher at
| d = 1.0 | than at d | = 0.2. |     |     |     |     |     |
| ------- | --------- | ------ | --- | --- | --- | --- | --- |
120
| 40  |     |     | d=0.2 |     | d=0.2 |     |     |
| --- | --- | --- | ----- | --- | ----- | --- | --- |
|     |     |     | d=1   |     | d=1   |     |     |
| 35  |     |     |       | 100 |       |     |     |
30
80
| )d,y| 25 |     |     |     | )d,y| |     |     |     |
| -------- | --- | --- | --- | ----- | --- | --- | --- |
| 20       |     |     |     | 60    |     |     |     |
(p
(p
15
40
10
20
5
| 0   |     |         |         | 0   |     |         |         |
| --- | --- | ------- | ------- | --- | --- | ------- | ------- |
| 0.0 | 0.2 | 0.4 0.6 | 0.8 1.0 | 0.0 | 0.2 | 0.4 0.6 | 0.8 1.0 |
(a) Posterior distributions conditioned on y simulated at (b) Posterior distributions conditioned on y simulated at
| θ=0.1 |     |     |     | θ=0.9 |     |     |     |
| ----- | --- | --- | --- | ----- | --- | --- | --- |
Figure 5: Case T3: example posterior distributions. The left plot conditions on y simulated at θ = 0.1, and
d = 0.2 yields a narrower posterior; the right plot conditions on y simulated at θ = 0.9, and d = 1.0 yields a
narrower posterior. The variability in information gain thus can alter the ranking of the two designs. When
repeated for many samples of θ and y and taking the expectation, it is the expected information gain on θ that
| is higher | at d=1.0 | than at d=0.2. |     |     |     |     |     |
| --------- | -------- | -------------- | --- | --- | --- | --- | --- |
We perform the same assessment for the posterior-predictive distributions, shown in Fig. 6. To
begin, we note that the prior-predictive, shown in Fig. 6a, is no longer uniform after θ is transformed
throughtheT3predictionmodelinEqn.(30)butratherhighlyconcentratedtowardsthetwoendsand
slightly higher on the left side. The subsequent information gains on the QoIs will thus be computed
relative to a KDE fit to this prior-predictive distribution. In Fig. 6b we see the case where y is
simulated at θ = 0.1 and design d = 0.2 yields a narrower posterior-predictive (information gain 2.49)
while design d = 1.0 offers a slightly wider posterior-predictive (information gain 1.76). Figure 6c
presents another example for when y is simulated at θ = 0.9, where again the opposite is observed
(information gain 2.11 at d = 1.0 is higher than information gain of 1.91 at d = 0.2). First, we note
that these information gain values are all lower than their θ information gain counterparts from Fig. 5;
thisisagainconsistentwiththeinequalityinEqn.(13). Second,thevariabilityininformationgaincan
again alter the ranking of the two designs. Upon taking the expected information gain over different θ,
y, and z values leads to an overall higher EIG in z at d = 0.2 than at d = 1.0; this ranking is inverted
| compared | to that   | in the θ EIG. |     |     |     |     |     |
| -------- | --------- | ------------- | --- | --- | --- | --- | --- |
| 4.2 2D   | Nonlinear | Test Problems |     |     |     |     |     |
Next, we present test problems that entail 2D parameter, observation, and design spaces. The first
example modifies the observation model from Eqn. (26) to incorporate a 2D θ:
θ3d2+θ
|     |     | y = G(θ,d)+ϵ | =   | exp(−|0.2−d|)+ϵ |     |     | (31) |
| --- | --- | ------------ | --- | --------------- | --- | --- | ---- |
1 2
14

5
4
3
2
1
0
0.00 0.25 0.50 0.75 1.00 1.25 1.50 1.75 2.00
z
)z(p
(a) Prior-predictive distribution for T3 prediction model
6
5
4
3
2
1
0
0.00 0.25 0.50 0.75 1.00 1.25 1.50 1.75 2.00
z
)d,y|z(p
d=0.2
d=1
(b)Posterior-predictivedistributionsconditionedonysim- (c)Posterior-predictivedistributionsconditionedonysim-
ulated at θ=0.1 ulated at θ=0.9
Figure 6: Case T3: Prior-predictive distribution and example posterior-predictive distributions. The bottom-
left plot conditions on y simulated at θ = 0.1, and d = 0.2 yields a narrower posterior; the bottom-right plot
conditions on y simulated at θ = 0.9, and d = 1.0 yields a narrower posterior. The variability in information
gain thus can alter the ranking of the two designs. When repeated for many samples of θ, y, and z and taking
the expectation, it is the expected information gain on z that is higher at d=0.2 than at d=1.0.
15

where now the prior becomes θ ∼ U([0,1]×[0,1]) and all other settings remain the same. We consider
| two subcases | with     | new prediction | models: |               |               |     |             |        |       |      |
| ------------ | -------- | -------------- | ------- | ------------- | ------------- | --- | ----------- | ------ | ----- | ---- |
|              |          |                | (cid:2) |               | −0.6)2(cid:3) |     |             |        |       |      |
|              | z = H(θ) | = cosθ cosθ    | exp     | −(θ −0.4)2+(θ |               | ,   |             | (Easom | Eqn.) | (32) |
|              |          | 1              | 2       | 1             | 2             |     |             |        |       |      |
|              | z = H(θ) | = (1−θ )2+5(θ  |         | −θ2)2.        |               |     | (Rosenbrock |        | Eqn.) | (33) |
|              |          | 1              | 2       |               |               |     |             |        |       |      |
1
The non-GO-OED (via the gridding method) and GO-OED expected utilities are shown in Fig. 7.
Both Easom and Rosenbrock subcases maximize z EIG with a design around d = 0.7. To understand
these results, we see that when d is small θ is not easily identifiable, but as d increases up to 0.2 both
1
θ and θ improve their identifiablilty, with θ ’s signal peaking at d = 0.2. As d further increases, θ ’s
| 1   | 2   |     |     | 2   |     |     |     |     |     | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
identifiability continues to improve while θ ’s decreases again. This explains the trend of the non-GO-
2
OEDEIGcurveinFig.7. However, thed = 0.2peakdisappearsforthez EIGcurvesundertheEasom
and Rosenbrock prediction models. This can be understood from the forms of Eqn. (32) and (33).
As noted above, for small d information is only gained about θ and not θ . However, knowing θ
|     |     |     |     |     |     | 2   |     | 1   |     | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
alone does not provide much information about these QoIs without knowing some information about
θ . When d is larger we find more balanced information gain about both parameters alowing more
1
| information | to be | gained about | these | two functions. |     |     |     |     |     |     |
| ----------- | ----- | ------------ | ----- | -------------- | --- | --- | --- | --- | --- | --- |
3.0
2.5
BM, 1D d, 2D
)d(U
2.0
Easom, ADBW
RR, ADBW
1.5
1.0
0.5
|     |     | 0.0 | 0.2 | 0.4 | 0.6 | 0.8 |     | 1.0 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
d
|     |     | Figure | 7: Expected | utility comparisons |     | for the 2D | θ case. |     |     |     |
| --- | --- | ------ | ----------- | ------------------- | --- | ---------- | ------- | --- | --- | --- |
Expanding further to 2D design and 2D observation spaces, the next case involves a multi-
| dimensional | observation | model: |          |          |             |     |          |     |     |      |
| ----------- | ----------- | ------ | -------- | -------- | ----------- | --- | -------- | --- | --- | ---- |
|             |             |        |          | (cid:20) |             |     | (cid:21) |     |     |      |
|             |             |        |          | θ3d2+θ   | exp(−|0.2−d |     | |)       |     |     |      |
|             |             |        |          | 1 1      | 2           |     | 2        |     |     |      |
|             |             | y =    | G(θ,d)+ϵ | =        |             |     | +ϵ       |     |     | (34) |
|             |             |        |          | θ3d2+θ   | exp(−|0.2−d |     | |)       |     |     |      |
|             |             |        |          | 2 1      | 1           |     | 2        |     |     |      |
where ϵ ∼ N(0,10−4I). The prediction models are the same Easom and Rosenbrock equations from
Eqn. (32) and Eqn. (33), respectively. The 2D GO-OED expected utility contours are shown in Fig. 8.
In contrast to the 1D results in Fig. 7, the GO-OED contours now exhibit the local maximum at
design values around 0.2. This is because the 2D observation model in Eqn. (34), through having both
θ and θ pre-multiplying the two exponential terms, allows the learning of both parameters well at
| 1   | 2   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
d 2 = 0.2. As long as d 1 is small, the observation model means that both parameters are well identified
| so the | QoIs will also | be well | identified. |     |     |     |     |     |     |     |
| ------ | -------------- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
WhiletheexpectedutilitycontourshaveallbeenconstructedsofarbyestimatingU(d)onatensor
grid of d, such brute-force grid search is computationally expensive and may only be done for low
16

|     | 1.0 |     |     |     |     | 3.00 |     | 1.0 |     |     |     | 3.2 |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
2.100
1.800
|     |     |     |     | 2.300    |     |         |     |     |       |           |       | 3.0   |
| --- | --- | --- | --- | -------- | --- | ------- | --- | --- | ----- | --------- | ----- | ----- |
|     |     |     |     | 2.200    |     | 2.85    |     |     |       |           |       |       |
|     | 0.8 |     |     |          |     |         |     | 0.8 |       |           | 1.950 |       |
|     |     |     |     | 2 .      |     |         |     |     |       |           |       | 2.8   |
|     |     |     |     | 4 0 0    |     | 2 . 7 0 |     |     |       |           |       |       |
|     |     |     |     | 2 . 5    |     |         |     |     |       | 2         | .1    |       |
|     |     |     |     | 0 0      |     |         |     |     |       | 2 2       | 00    | 2 . 6 |
|     | 0.6 |     |     | 2. 6 0 0 |     | 2 . 5 5 |     | 0.6 |       | . 4 00 .2 | 50    |       |
|     | 2d  |     |     |          |     |         |     | 2d  | 2.700 | 2 .5      |       |       |
|     |     |     |     | 2.700    |     |         |     |     |       | 5         |       | 2 . 4 |
|     |     |     |     |          |     | 2.40    |     |     |       | 0         |       |       |
|     | 0.4 |     |     |          |     |         |     | 0.4 | 2.850 |           |       |       |
|     |     |     |     | 2.800    |     |         |     |     |       |           |       | 2.2   |
|     |     |     |     |          |     | 2.25    |     |     | 3.000 |           |       |       |
2.0
|     | 0.2 |     |     | 2.900 |     |      |     | 0.2 |     |     | 2.400 |     |
| --- | --- | --- | --- | ----- | --- | ---- | --- | --- | --- | --- | ----- | --- |
|     |     |     |     |       |     | 2.10 |     |     |     |     |       | 1.8 |
2.700
2.600
|     | 0.0 | 2.800 |     |           |             | 1.95    |          | 0.0     |       |                |         | 1.6 |
| --- | --- | ----- | --- | --------- | ----------- | ------- | -------- | ------- | ----- | -------------- | ------- | --- |
|     | 0.0 | 0.2   | 0.4 | 0.6       | 0.8         | 1.0     |          | 0.0     | 0.2   | 0.4 0.6        | 0.8 1.0 |     |
|     |     |       |     | d1        |             |         |          |         |       | d1             |         |     |
|     |     |       |     | (a) Easom |             |         |          |         |       | (b) Rosenbrock |         |     |
|     |     |       |     | Figure    | 8: Expected | utility | contours | for the | 2D θ, | d, and y       | case.   |     |
dimensional d. An optimization algorithm, such as the BO algorithm presented in Sec. 3.3, would be
d∗
more efficient to seek out directly. Here we assess the BO performance in searching for the optimal
design via the Easom prediction subcase. As seen in Fig. 9a, BO first randomly select 3 initial points
(black) and then uses the UBC acquisition function to select the next points (in orange). We see these
points cluster towards the eventual numerical optimum (red star) but maintains some exploration
of the design space as well. The combination of exploitation and exploration can be seen further in
Fig. 9b that plots the convergence history of BO. The U(d) values encountered in BO holds an overall
increasing trend, but also scattered with low dips that are indicative of the occasional exploration.
| We  | will employ |     | BO for | all   | subsequent | numerical | demonstrations. |     |     |     |     |     |
| --- | ----------- | --- | ------ | ----- | ---------- | --------- | --------------- | --- | --- | --- | --- | --- |
|     | 1.0         |     |        | 2.100 |            | 3.00      |                 |     |     |     |     |     |
3.0
2.300
|     |     |     |     | 2.200 |     | 2.85 |     | 2.9 |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | ---- | --- | --- | --- | --- | --- | --- |
0.8
2
|     |     |     |       | . 4 0  |     | 2 . 7 0 |     | 2 . 8 |     |     |     |     |
| --- | --- | --- | ----- | ------ | --- | ------- | --- | ----- | --- | --- | --- | --- |
|     |     |     |       | 2 . 0  |     |         |     |       |     |     |     |     |
|     |     |     |       | 5 0 0  |     |         |     | 2 . 7 |     |     |     |     |
|     | 0.6 |     |       | 2. 6 0 |     | 2 . 5 5 |     |       |     |     |     |     |
|     |     |     |       | 0      |     |         |     | )d(U  |     |     |     |     |
|     | 2d  |     | 2.700 |        |     |         |     | 2.6   |     |     |     |     |
|     | 0.4 |     |       |        |     | 2.40    |     | 2.5   |     |     |     |     |
2.800
|     |     |     |     |     |     | 2.25 |     | 2.4 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
0.2
|     |     |     |     | 2.900 |     | 2.10 |     | 2.3 |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | ---- | --- | --- | --- | --- | --- | --- |
2.700
2.2
|     | 0.0 | 2.800 |        |         | 2.600     | 1.95 |     |     |     |                |         |     |
| --- | --- | ----- | ------ | ------- | --------- | ---- | --- | --- | --- | -------------- | ------- | --- |
|     | 0.0 | 0.2   | 0.4    | 0.6     | 0.8       | 1.0  |     |     | 10  | 20             | 30 40   | 50  |
|     |     |       |        | d1      |           |      |     |     |     | Iteration      |         |     |
|     |     |       | (a) BO | visited | locations |      |     |     | (b) | BO convergence | history |     |
Figure 9: BO visited locations (left) and optimization convergence history (right) for the Easom prediction
model. Blackdotsarethe3BOinitializationpoints; orangedotsarethevisitedlocationsduringBOiterations;
| red | star is           | the numerical |     | optimal | design    | found by | BO.     |     |     |     |     |     |
| --- | ----------------- | ------------- | --- | ------- | --------- | -------- | ------- | --- | --- | --- | --- | --- |
| 4.3 | Multi-dimensional |               |     |         | Nonlinear | Test     | Problem |     |     |     |     |     |
This example involves N-dimensional θ, d, y, and one-dimensional z, with a focus to study the
computational cost as sample sizes and dimensionality vary. The observation model, expressed in
17

| component | form, | is  |     |     |     |     |     |     |
| --------- | ----- | --- | --- | --- | --- | --- | --- | --- |
(cid:88)
|     |     | y   | = θ3d2+ |     | θ exp(−|0.2−d | |)+ϵ , | i = 1,...,N, | (35) |
| --- | --- | --- | ------- | --- | ------------- | ------ | ------------ | ---- |
|     |     | i   |         |     | j             | j i    |              |      |
|     |     |     | i i     |     |               |        |              |      |
j∈{1,...,N},j̸=i
where ϵ ∼ N(0,10−4) and prior θ ∼ U([0,1]) are all independent, and d ∈ [0,1]. The prediction
|       | i                 |     |           | i   |     |     | i   |     |
| ----- | ----------------- | --- | --------- | --- | --- | --- | --- | --- |
| model | is the Rosenbrock |     | function: |     |     |     |     |     |
N
|     |     |     |          | (cid:88) |                  | (cid:88) |        |      |
| --- | --- | --- | -------- | -------- | ---------------- | -------- | ------ | ---- |
|     |     |     | z = H(θ) | =        | (1−θ )2+         | 5(θ      | −θ2)2. | (36) |
|     |     |     |          |          | i                |          | j i    |      |
|     |     |     |          | i=1      | j∈{1,...,N},j̸=i |          |        |      |
We begin by analyzing the computational cost as a function of sample sizes, while keeping the
dimension fixed at N = 1. All reported run times are measured on a single core of Intel Xeon Gold
Cascade Lake 6248R CPU. Since the total cost scales linearly with the number of outer iteration, we
focus on the cost dependence within each outer iteration. Figure 10a presents the per-outer-iteration
and per-inner-MCMC run times as functions of n . Because each outer loop iteration encompasses
in
an MCMC run, the remaining computational time is primarily due to KDE. As expected, MCMC
costs increase nearly linearly with n . However, the cost of outer loop iteration grows at a faster
in
rate. Figure 10b further illustrates this trend by plotting the ratio of MCMC cost to total outer loop
iteration cost, which declines sharply as n increases. This suggests that the computational cost of
in
KDE scales significantly faster with sample size compared to MCMC, which aligns with our intuition,
| as KDE | requires | computing | pairwise | distances | between | all samples. |     |     |
| ------ | -------- | --------- | -------- | --------- | ------- | ------------ | --- | --- |
Next, we study the computational cost as the dimension N varies, while keeping the sample sizes
fixed at (n ,n ) = (1000,1000). Figure 11a plots the per-outer-iteration and per-inner-MCMC run
out in
times, now as functions of N. The curves grow super-linearly with N. Both curves are very close to
each other, suggesting that, under this sample size setting, MCMC computations dominate the overall
cost regardless of dimensionality. Figure 11b further confirms this trend, showing that the ratio of
MCMC cost to total outer loop iteration cost to be all greater than 65% and increasing towards 100%
asN increases. ThissuggeststhatMCMCoperationsaremoresensitivetodimensionalitythanKDE.
1.8
|     | Outer iteration |     |     |     | 0.80 |     |     |     |
| --- | --------------- | --- | --- | --- | ---- | --- | --- | --- |
|     | 1.6 Inner MCMC  |     |     |     |      |     |     |     |
0.75
1.4
0.70
1.2
| )s( emiT |     |     |     |     | oitaR emiT 0.65 |     |     |     |
| -------- | --- | --- | --- | --- | --------------- | --- | --- | --- |
|          | 1.0 |     |     |     | 0.60            |     |     |     |
0.55
0.8
|     | 0.6 |     |     |     | 0.50 |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- |
0.45
0.4
0.40
1000 1500 2000 2500 3000 3500 4000 1000 1500 2000 2500 3000 3500 4000
|     |     | Number of MCMC Samples (nin) |     |     |     | Number of MCMC Samples (nin) |     |     |
| --- | --- | ---------------------------- | --- | --- | --- | ---------------------------- | --- | --- |
(a) Computational cost (b) MCMC-to-outer-iteration cost ratio
Figure 10: Computational cost (left) of each outer loop iteration and each inner loop MCMC, and their ratio
| (right), | as functions | of  | n while keeping | N   | =1 and n =1000 | fixed. |     |     |
| -------- | ------------ | --- | --------------- | --- | -------------- | ------ | --- | --- |
|          |              |     | in              |     | out            |        |     |     |
18

|     | 14  | Outer iteration |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1.00
Inner MCMC
12
0.95
10
0.90
|     | )s( emiT |     |     |     |     |     | oitaR emiT |     |     |     |     |     |
| --- | -------- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- |
8
0.85
6
0.80
4
0.75
2
0.70
0
|     | 0   | 5 10 |                     | 15  | 20 25 | 30  |     | 0   | 5 10                | 15  | 20 25 | 30  |
| --- | --- | ---- | ------------------- | --- | ----- | --- | --- | --- | ------------------- | --- | ----- | --- |
|     |     |      | Number of Dimension |     |       |     |     |     | Number of Dimension |     |       |     |
(a) Computational cost (b) MCMC-to-outer-iteration cost ratio
Figure 11: Computational cost (left) of each outer loop iteration and each inner loop MCMC, and their ratio
| (right), | as functions         |     | of N while | keeping | n       | =1000 | and n | =1000 | fixed. |     |     |     |
| -------- | -------------------- | --- | ---------- | ------- | ------- | ----- | ----- | ----- | ------ | --- | --- | --- |
|          |                      |     |            |         | out     |       |       | in    |        |     |     |     |
| 4.4      | Convection-Diffusion |     |            |         | Example |       |       |       |        |     |     |     |
In this example, we apply GO-OED for the design of sensor locations in a 2D convection-diffusion
field. In this scenario, the concentration c (e.g., of a chemical contaminant) at location x = (x ,x )
1 2
and time t is governed by the convection-diffusion partial differential equation (PDE):
∂c(x,t;θ)
|     |     |     |     |     | ∇2c−u(t)·∇c+S(x,t;θ), |     |     |     | [−1,2]2, |     |     |      |
| --- | --- | --- | --- | --- | --------------------- | --- | --- | --- | -------- | --- | --- | ---- |
|     |     |     |     | =   |                       |     |     |     | x ∈      | t   | > 0 | (37) |
∂t
where θ = (θ ,θ ) ∈ [0,1]2 is the (unknown) source location with a uniform prior U([0,1]2), u =
|     |     | x1 x2 |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(50t,50t) is the (known) convection velocity, and the source function S has the form:
|     |     |     |     |     |     |     |     | (cid:18) ∥θ−x∥2(cid:19) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | --- | --- | --- |
s
|     |     |     |     |     | S(x,t;θ) | =   | exp  | −   | 2   |     |     | (38) |
| --- | --- | --- | --- | --- | -------- | --- | ---- | --- | --- | --- | --- | ---- |
|     |     |     |     |     |          |     | 2πh2 | 2h2 |     |     |     |      |
with s = 2 and h = 0.05 representing source strength and source width respectively. No-flux (homo-
geneous) Neumann boundary conditions are applied on all four boundaries of the square domain, and
| the | initial | condition | is c(x,0;θ) |     | = 0. |     |     |     |     |     |     |     |
| --- | ------- | --------- | ----------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
Numerical Solver and Surrogate Model To numerically solve the PDE, we use second-order
finite volume method on a uniform grid with ∆x = ∆x = 0.01, and the fractional step method
|     |     |     |     |     |     |     | 1   | 2   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
for time marching with stepsize ∆t = 5 × 10−4. The fractional step method combines an explicit
second-order Adams–Bashforth discretization for the convective term and an implicit second-order
Crank–Nicolson discretization for the diffusive term. Moreover, we employ the QUICK scheme [34]
on the convective term to increase numerical stability. Example solutions of the concentration field at
| different | time | snapshots |     | are shown | in Fig. | 12. |     |     |     |     |     |     |
| --------- | ---- | --------- | --- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- |
The OED cases (detailed setups to be presented later) will entail making observations at t 1 = 0.05
for predicting various QoIs at future time t = 0.2—hence, the concentrations c(x,t ,θ) and c(x,t ,θ)
|     |     |     |     |     |     | 2   |     |     |     |     | 1   | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
will be needed. While it is possible to directly use the finite volume forward model through the entire
OED procedure, we construct deep neural network (DNN) surrogate models for quantities c(x,t ;θ)
1
and c(x,t 2 ;θ) in order to accelerate the computations. Each DNN has a four-dimensional input layer
taking x and θ, five hidden layers with 40, 80, 40, 20 and 10 nodes, and a scalar output c. To
19

Figure 12: Example numerical solutions of the concentration field at different time snapshots with θ =
[−1,2]2
[0.257,0.528]. The solution is solved using finite volume in the wider computational domain but dis-
| played | here in the region | of interest | [0,1]2. |     |     |     |     |
| ------ | ------------------ | ----------- | ------- | --- | --- | --- | --- |
facilitate training of these surrogate models, finite volume solution fields are obtained at 2000 random
θ samples drawn from the prior. The full dataset for the region of interest x ∈ [0,1]2 thus entails
|     | (1−0) (1−0) |     |     |     |     |     |     |
| --- | ----------- | --- | --- | --- | --- | --- | --- |
2000 × × = 2 × 107 total points for c(x,t ,θ), and also for c(x,t ,θ). Each dataset is
|     | ∆x1 ∆x2 |     |     | 1   |     | 2   |     |
| --- | ------- | --- | --- | --- | --- | --- | --- |
randomly shuffled and then divided to training and testing with an 80–20 split. Figure 13 provides
comparisons of the the predicted concentration fields at t and t using DNN surrogates (left columns)
|     |     |     |     | 1   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
andfinitevolume(rightcolumns), whichagreeverywellwithtestingmean-squarederrorsaround10−6
and10−7
forc(x,t ;θ)andc(x,t ;θ),respectively. Morecrucially,theDNNsurrogatesaccelerateeach
|     | 1   |     | 2   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
105
forward model evaluation by about times compared to finite volume.
|     |     | (a) t=0.05 |     |     | (b) t=0.2 |     |     |
| --- | --- | ---------- | --- | --- | --------- | --- | --- |
Figure 13: Example comparisons of the concentration field at t = 0.05 and t = 0.2 with θ = [0.257,0.528],
|     |     |     |     |     | 1 2 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
obtained using the DNN surrogates (left columns) and finite volume (right columns).
We begin by setting up an observation model for a design problem of selecting the coordinates of
| a single | sensor d ∈ | [0,1]2 at | which the concentration | can         | be observed: |     |      |
| -------- | ---------- | --------- | ----------------------- | ----------- | ------------ | --- | ---- |
|          |            |           | y = G(θ,d)+ϵ            | = c(x = d,t | ,θ)+ϵ,       |     | (39) |
1
with ϵ ∼ N(0,0.052I). For a non-GO-OED that seeks to maximize the EIG in θ, the expected utility
contour is shown in Fig. 14 where the optimal design appears around an inner ring roughly radius 0.2
from the center and slightly shifted to the top-right due to the convection direction to the top-right.
Future Concentration QoIs For GO-OED, we first investigate when the predictive QoI is set to
|     |     |     | z = H(θ) | = c(x = ξ,t | ,θ) |     | (40) |
| --- | --- | --- | -------- | ----------- | --- | --- | ---- |
2
with four subcases of (a) ξ = (0.1,1.0), (b) ξ = (1.0,1.0), (c) ξ = (0.1,0.1), and (d) ξ = (1.0,0.1).
Eachsubcasecorrespondstopredictingtheconcentrationnearoneofthefourcornersatfuturetimet 2 .
20

|     |     | 1.0 |     |     | 0.72 |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- |
0.66
0.8
0.60
0.54
0.6
0.48
2d
0.42
0.4
0.36
0.30
0.2
0.24
|     |     | 0.0 |             |         | 0.18 |     |     |
| --- | --- | --- | ----------- | ------- | ---- | --- | --- |
|     |     | 0.0 | 0.2 0.4 0.6 | 0.8 1.0 |      |     |     |
d1
Figure 14: Convection-diffusion 1-sensor design: non-GO-OED expected utility contour.
The expected utility contours for the subcases are shown in Fig. 15, which appear drastically different
from the non-GO-OED result in Fig. 14. The regions of high expected utility roughly coincide with
location of the predictive QoIs: for example, for subcase (a) where the QoI is in near the top-left
corner, the GO-OED optimal design also follows towards the top-left. The more elongated contour
for subcase (b) results from the convection in the top-right direction, where there is value in taking
the earlier measurement at t upstream of the targeted top-right ξ at t .
|     |     | 1   |     |     | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
Next, we illustrate a few cases with multiple sensors and combinations of QoIs. Consider the
GO-OED case where the concentration at two locations, ξ and ξ , are of interest:
|     |     |     |     | 1   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
(cid:20) (cid:21)
c(x = ξ ,t ,θ)
|     |     |     | z = H(θ) = | 1 2 | .   |     | (41) |
| --- | --- | --- | ---------- | --- | --- | --- | ---- |
c(x = ξ ,t 2 ,θ)
2
We consider two subcases of (a) ξ = (0.08,0.98) and ξ = (0.12,0.98) and (b) ξ = (0.1,1.0) and
|     |     |     | 1   | 2   |     | 1   |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
ξ = (1.0,1.0). Figure 16 shows the sensor combinations encountered in BO (each combination is
2
connected by a straight line) and the expected utility value is indicated by color intensity. The
combination with the highest expected utility (i.e., the optimal 2-sensor design) is highlighted in red.
In subcase (a), while both the QoI locations ξ and ξ are near the top-left corner, we see the sensor
1 2
combinations with high expected utility tend to spread from top-left towards crossing the diagonal
line of d 1 = d 2 . Subcase (b) similarly does not simply place the two sensors near the ξ locations.
The high-value design patterns change further when designing for 3 sensors in Fig. 17, where now
the optimal 3-sensor combination is connected by a triangle. Overall, the 3-sensor patterns appear
more spread out, possibly as a result of having a larger number of observation opportunities. These
observations suggest the non-trivial effects from the experiment dynamics and sensor coordination
| toward | the experiment | goals. |     |     |     |     |     |
| ------ | -------------- | ------ | --- | --- | --- | --- | --- |
Future Flux QoI Our final cases involve an QoI that is functional of the concentration field,
namely the flux through the right boundary of the region of interest at t 2 . Such quantity is useful for
understanding the total contaminant crossing the boundary into a sensitive or protected area to the
| right. The | prediction | model becomes |                     |          |     |     |     |
| ---------- | ---------- | ------------- | ------------------- | -------- | --- | --- | --- |
|            |            |               | (cid:90) 1 (cid:20) | (cid:21) |     |     |     |
∂c(x,t,θ)
|     |     | z = | H(θ) = − |     | dx , |     | (42) |
| --- | --- | --- | -------- | --- | ---- | --- | ---- |
2
∂x 1
|     |     |     | −1  | (1,x2),t2,θ |     |     |     |
| --- | --- | --- | --- | ----------- | --- | --- | --- |
21

| 1.0 |         |         | 0.56 |     | 1.0 |         |             | 0.42 |
| --- | ------- | ------- | ---- | --- | --- | ------- | ----------- | ---- |
|     |         |         | 0.48 |     |     |         |             | 0.36 |
| 0.8 |         |         |      |     | 0.8 |         |             |      |
|     |         |         | 0.40 |     |     |         |             | 0.30 |
| 0.6 |         |         |      |     | 0.6 |         |             |      |
|     |         |         | 0.32 |     |     |         |             | 0.24 |
| 2d  |         |         |      |     | 2d  |         |             |      |
|     |         |         | 0.24 |     |     |         |             | 0.18 |
| 0.4 |         |         |      |     | 0.4 |         |             |      |
|     |         |         | 0.16 |     |     |         |             | 0.12 |
| 0.2 |         |         |      |     | 0.2 |         |             |      |
|     |         |         | 0.08 |     |     |         |             | 0.06 |
| 0.0 |         |         | 0.00 |     | 0.0 |         |             | 0.00 |
| 0.0 | 0.2 0.4 | 0.6 0.8 | 1.0  |     | 0.0 | 0.2 0.4 | 0.6 0.8 1.0 |      |
d1
d1
|     | (a) ξ=(0.1,1.0) | (top-left)    |      |     |     | (b) ξ=(1.0,1.0) | (top-right)    |      |
| --- | --------------- | ------------- | ---- | --- | --- | --------------- | -------------- | ---- |
| 1.0 |                 |               | 1.05 |     | 1.0 |                 |                | 0.56 |
|     |                 |               | 0.90 |     |     |                 |                | 0.48 |
| 0.8 |                 |               |      |     | 0.8 |                 |                |      |
|     |                 |               | 0.75 |     |     |                 |                | 0.40 |
| 0.6 |                 |               | 0.60 |     | 0.6 |                 |                | 0.32 |
| 2d  |                 |               |      |     | 2d  |                 |                |      |
| 0.4 |                 |               | 0.45 |     | 0.4 |                 |                | 0.24 |
|     |                 |               | 0.30 |     |     |                 |                | 0.16 |
| 0.2 |                 |               |      |     | 0.2 |                 |                |      |
|     |                 |               | 0.15 |     |     |                 |                | 0.08 |
| 0.0 |                 |               | 0.00 |     | 0.0 |                 |                | 0.00 |
| 0.0 | 0.2 0.4         | 0.6 0.8       | 1.0  |     | 0.0 | 0.2 0.4         | 0.6 0.8 1.0    |      |
|     |                 | d1            |      |     |     | d1              |                |      |
|     | (c) ξ=(0.1,0.1) | (bottom-left) |      |     |     | (d) ξ=(1.0,0.1) | (bottom-right) |      |
Figure15: Convection-diffusion1-sensordesign: GO-OEDexpectedutilitycontoursforsubcases(a)–(d),where
each predictive QoI is the concentration at future time t 2 and location ξ (marked by red star).
| 1.0 |     |     |     |     | 1.0 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | 2.0 |     |     |     |     | 1.6 |
| 0.8 |     |     |     |     | 0.8 |     |     | 1.4 |
1.5
1.2
| 0.6 |     |     |     |     | 0.6 |     |     | 1.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2d  |     |     |     |     | 2d  |     |     |     |
1.0
0.8
| 0.4 |     |     |     |     | 0.4 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.6
0.5
0.4
| 0.2 |         |         |     |     | 0.2 |         |             |     |
| --- | ------- | ------- | --- | --- | --- | ------- | ----------- | --- |
|     |         |         | 0.0 |     |     |         |             | 0.2 |
| 0.0 |         |         |     |     | 0.0 |         |             | 0.0 |
| 0.0 | 0.2 0.4 | 0.6 0.8 | 1.0 |     | 0.0 | 0.2 0.4 | 0.6 0.8 1.0 |     |
|     |         | d1      |     |     |     | d1      |             |     |
(a) ξ =(0.08,0.98), ξ =(0.12,0.98) (b) ξ =(0.10,1.00), ξ =(1.00,1.00)
|     | 1   | 2   |     |     |     | 1   | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Figure 16: Convection-diffusion 2-sensor design: GO-OED for subcases (a) and (b), where the predictive QoIs
are the concentration at t 2 and two locations ξ and ξ (marked by red stars). The plot shows the sensor
|     |     |     |     | 1   | 2   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
combinationsencounteredinBO(eachcombinationisconnectedbyastraightline)withtheoptimalcombination
| shown in | red; the expected | utility value | is indicated | by  | color intensity. |     |     |     |
| -------- | ----------------- | ------------- | ------------ | --- | ---------------- | --- | --- | --- |
22

| 1.0 |     |     |     |     | 1.0 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
2.0
2.0
| 0.8 |     |     |     |     | 0.8 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
1.8
1.5
| 0.6 |     |     |     |     | 0.6 |     |     | 1.6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2d  |     |     |     |     | 2d  |     |     |     |
1.4
| 0.4 |     |     | 1.0 |     | 0.4 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
1.2
| 0.2 |     |     | 0.5 |     | 0.2 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
1.0
| 0.0 |         |         |     |     | 0.0 |             |         | 0.8 |
| --- | ------- | ------- | --- | --- | --- | ----------- | ------- | --- |
| 0.0 | 0.2 0.4 | 0.6 0.8 | 1.0 |     | 0.0 | 0.2 0.4 0.6 | 0.8 1.0 |     |
|     |         | d1      |     |     |     | d1          |         |     |
(a) ξ =(0.08,0.98), ξ =(0.12,0.98) (b) ξ =(0.10,1.00), ξ =(1.00,1.00)
|     | 1   | 2   |     |     |     | 1   | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Figure 17: Convection-diffusion 3-sensor design: GO-OED for subcases (a) and (b), where the predictive QoIs
are the concentration at t 2 and two locations ξ and ξ (marked by red stars). The plot shows the sensor
|     |     |     |     | 1 2 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
combinations encountered in BO (each combination is connected by a triangle) with the optimal combination
| shown in | red; the expected | utility value | is indicated | by color | intensity. |     |     |     |
| -------- | ----------------- | ------------- | ------------ | -------- | ---------- | --- | --- | --- |
which we estimate using second-order center difference upon obtaining c(x,t ,θ) values from the
2
DNN surrogate model. Figure 18 shows the 2-sensor combinations encountered in BO with the best
combination highlighted in red. In general, combinations of top-left-to-bottom-right tend to provide
higher EIG for this flux QoI, and the sensors are not simply placed geographically close to the flux
| being considered | (i.e., | close to the | right boundary). |     |     |     |     |     |
| ---------------- | ------ | ------------ | ---------------- | --- | --- | --- | --- | --- |
The last example illustrates a 3-sensor design while combining two different types of QoI together:
the concentration at ξ = (0.1,1.0) and the flux through the right boundary. Figure 19 shows the
3-sensor combinations encountered in BO with the best combination highlighted in red. We again
observe a more spread-out pattern, likely due of having a larger number of observation opportunities.
1.0
0.8
0.8
0.7
0.6
0.6
0.4
0.5
0.2
0.4
0.0
|     |     | 0.0 | 0.2 0.4 | 0.6 | 0.8 | 1.0 |     |     |
| --- | --- | --- | ------- | --- | --- | --- | --- | --- |
Figure 18: Convection-diffusion 2-sensor design: GO-OED where the predictive QoI is the flux across the right
boundary at t . The plot shows the sensor combinations encountered in BO (each combination is connected
2
by a straight line) with the optimal combination shown in red; the expected utility value is indicated by color
intensity.
23

1.0
2.2
0.8 2.1
0.6 2.0
1.9
0.4
1.8
0.2
1.7
0.0
0.0 0.2 0.4 0.6 0.8 1.0
Figure 19: Convection-diffusion 3-sensor design: GO-OED where the predictive QoIs are the concentration at
ξ = (0.1,1.0) and flux across the right boundary at t . The plot shows the sensor combinations encountered
2
in BO (each combination is connected by a triangle) with the optimal combination shown in red; the expected
utility value is indicated by color intensity.
5 Conclusions
We presented a computational method for Bayesian GO-OED that estimates and optimizes the EIG
on the predictive QoIs under nonlinear observation and prediction models. This was achieve by
establishing a nested MC estimator for the QoIs’ EIG, which used MCMC for the necessary posterior
sampling. Posterior-predictive samples were then generated by propagating the posterior samples
throughthepredictionmodel, andsubsequentlyposterior-predictivePDFwasapproximatedviaKDE,
finally allowing the KL divergence to be computed from the QoIs’ prior-predictive distribution to
the posterior-predictive distribution. The GO-OED design was then found by maximizing the EIG
estimate in the design space using BO.
A number of numerical experiments were provided to illuminate different aspects of the GO-OED
framework. Theseincluded1DtestproblemsforvalidatingGO-OEDresultsagainstalternatecomput-
ingmethods,andexploringGO-OED’snumericalbehavior(e.g.,KDEbandwidth)insimple,controlled
settings. 2D examples then followed to demonstrate the effectiveness of BO. Multi-dimensional cases
were explored to examine how computational cost varies with sample size and dimensionality. Finally,
a problem of sensor placement in a convection-diffusion field involving physics-based modeling was
investigated to illustrate different predictive QoIs that included concentrations at various locations
and flux across a boundary, all at a future time. Throughout these examples, we demonstrated that
GO-OED and non-GO-OED design configuration may differ significantly.
A key limitations of this paper’s GO-OED is its dependence on MCMC and KDE. While MCMC
can be accelerated by initializing the walkers from the true sample-generating parameter values, it
can still be slow for complex posterior manifolds and high dimensional parameter spaces. This can
introduce high estimator variance. KDE in principle converges to the true density as sample size
increases, its finite approximation error can still greatly shift the optimal design locations. The
adaptive tuning of bandwidth is also not infallible (i.e., still leading to bias), and becomes expensive if
re-tuning is required frequently (e.g., for every MC sample). Promising directions of future work thus
entail seeking more efficient methods for estimating the EIG, for example through more sophisticated
densityestimationssuchasGaussianmixturemodels, transportmaps, andnormalizingflows; deriving
and optimizing bounds for EIG; and building density ratio estimators that can also accommodate
24

| implicit likelihood |     | situations. |     |     |     |
| ------------------- | --- | ----------- | --- | --- | --- |
Acknowledgments
WS, TC, and XH are supported in part by the U.S. Department of Energy, Office of Science, Office
of Office of Advanced Scientific Computing Research under Award Number DE-SC0021397. Sandia
National Laboratories is a multimission laboratory managed and operated by National Technology
and Engineering Solutions of Sandia, LLC, a wholly owned subsidiary of Honeywell International,
Inc., for the U.S. Department of Energy’s National Nuclear Security Administration under contract
DE-NA-0003525. This paper describes objective technical results and analysis. Any subjective views
or opinions that might be expressed in the paper do not necessarily represent the views of the U.S.
| Department | of Energy | or the United | States Government. |     |     |
| ---------- | --------- | ------------- | ------------------ | --- | --- |
References
[1] A. Alexanderian. Optimal experimental design for infinite-dimensional Bayesian inverse problems
| governed | by PDEs: | A review. | Inverse Problems, | 37(4):043001, | 2021. |
| -------- | -------- | --------- | ----------------- | ------------- | ----- |
[2] C. Andrieu, N. de Freitas, A. Doucet, and M. I. Jordan. An Introduction to MCMC for machine
| learning. | Machine | Learning, | 50:5–43, 2003. |     |     |
| --------- | ------- | --------- | -------------- | --- | --- |
[3] A. C. Atkinson, A. N. Donev, and R. D. Tobias. Optimum Experimental Designs, With SAS.
| Oxford | University | Press, 2007. |     |     |     |
| ------ | ---------- | ------------ | --- | --- | --- |
[4] A. Attia, A. Alexanderian, and A. K. Saibaba. Goal-oriented optimal design of experiments for
large-scale Bayesian linear inverse problems. Inverse Problems, 34(9):aad210, 2018.
[5] D. Barber and F. Agakov. The IM algorithm: A variational approach to information maxi-
mization. In Advances in Neural Information Processing Systems 16, pages 201–208. MIT Press,
2003.
[6] J. Beck, B. M. Dia, L. F. Espath, Q. Long, and R. Tempone. Fast Bayesian experimental design:
Laplace-based importance sampling for the expected information gain. Computer Methods in
| Applied | Mechanics | and Engineering, | 334:523–553, | 2018. |     |
| ------- | --------- | ---------------- | ------------ | ----- | --- |
[7] J.M.Bernardo. Expectedinformationasexpectedutility. The Annals of Statistics, 7(3):686–690,
1979.
[8] S. Brooks, A. Gelman, G. Jones, and X.-L. Meng, editors. Handbook of Markov Chain Monte
| Carlo. | Chapman | and Hall/CRC, | 2011. |     |     |
| ------ | ------- | ------------- | ----- | --- | --- |
[9] T. Butler, J. Jakeman, and T. Wildey. Combining push-forward measures and Bayes’ rule to con-
structconsistentsolutionstostochasticinverseproblems. SIAM Journal on Scientific Computing,
| 40(2):A984–A1011, |     | 2018. |     |     |     |
| ----------------- | --- | ----- | --- | --- | --- |
[10] T. Butler, J. Jakeman, and T. Wildey. Convergence of probability densities using approximate
modelsforforwardandinverseproblemsinuncertaintyquantification. SIAMJournalonScientific
| Computing, | 40(5):A3523–A3548, |     | 2018. |     |     |
| ---------- | ------------------ | --- | ----- | --- | --- |
[11] T. Butler, J. D. Jakeman, and T. Wildey. Optimal experimental design for prediction based on
push-forward probability measures. Journal of Computational Physics, 416:109518, 2020.
25

[12] R. Cao, A. Cuevas, and W. Gonz´alez Manteiga. A comparative study of several smoothing
methods in density estimation. Computational Statistics & Data Analysis, 17(2):153–176, 1994.
[13] T. A. Catanach and J. L. Beck. Bayesian updating and uncertainty quantification using se-
quential tempered MCMC with the rank-one modified Metropolis algorithm. arXiv preprint,
| arXiv:1804.08738, |     |     | 2018. |     |     |     |     |     |
| ----------------- | --- | --- | ----- | --- | --- | --- | --- | --- |
[14] K. Chaloner and I. Verdinelli. Bayesian experimental design: A review. Statistical Science,
| 10(3):273–304, |     |     | 1995. |     |     |     |     |     |
| -------------- | --- | --- | ----- | --- | --- | --- | --- | --- |
[15] N.ChopinandO.Papaspiliopoulos. AnIntroductiontoSequentialMonteCarloMethods. Springer
| Nature | Switzerland, |     |     | 2020. |     |     |     |     |
| ------ | ------------ | --- | --- | ----- | --- | --- | --- | --- |
[16] M. K. Cowles and B. P. Carlin. Markov chain Monte Carlo convergence diagnostics: A compar-
ative review. Journal of the American Statistical Association, 91(434):883–904, 1996.
[17] D.-L. Duong, T. Helin, and J. R. Rojo-Garcia. Stability estimates for the expected utility in
Bayesian optimal experimental design. Inverse Problems, 39(12):125008, 2023.
[18] D. J. Earl and M. W. Deem. Parallel tempering: Theory, applications, and new perspectives.
| Physical |     | Chemistry | Chemical |     | Physics, | 7(23):3910–3916, |     | 2005. |
| -------- | --- | --------- | -------- | --- | -------- | ---------------- | --- | ----- |
[19] Y. Englezou, T. W. Waite, and D. C. Woods. Approximate Laplace importance sampling for
the estimation of expected Shannon information gain in high-dimensional Bayesian design for
| nonlinear |     | models. | Statistics | and | Computing, |     | 32(5):82, | 2022. |
| --------- | --- | ------- | ---------- | --- | ---------- | --- | --------- | ----- |
[20] V. V. Fedorov. Theory of Optimal Experiments. Academic Press, 1972.
[21] C. Feng and Y. M. Marzouk. A layered multiple importance sampling scheme for focused optimal
Bayesian experimental design. arXiv preprint, arXiv:1903.11187, 2019.
[22] D. Foreman-Mackey, D. W. Hogg, D. Lang, and J. Goodman. emcee: The MCMC hammer.
Publications of the Astronomical Society of the Pacific, 125(925):306–312, 2013.
[23] A. Foster, M. Jankowiak, E. Bingham, P. Horsfall, Y. W. Teh, T. Rainforth, and N. Goodman.
Variational Bayesian optimal experimental design. In H. Wallach, H. Larochelle, A. Beygelzimer,
d'Alch´e-Buc,
F. E. Fox, and R. Garnett, editors, Advances in Neural Information Processing
| Systems |     | 32, pages | 14036–14047. |     | Curran | Associates, |     | 2019. |
| ------- | --- | --------- | ------------ | --- | ------ | ----------- | --- | ----- |
[24] P.I.Frazier. Bayesianoptimization. INFORMS TutORials in Operations Research,2018:255–278,
2018.
[25] J.GoodmanandJ.Weare. Ensemblesamplerswithaffineinvariance. Communications in Applied
| Mathematics |             | and | Computational |     | Science, |     | 5(1):65–80, | 2010. |
| ----------- | ----------- | --- | ------------- | --- | -------- | --- | ----------- | ----- |
| [26] R.     | B. Gramacy. |     | Surrogates.   |     | Chapman  | and | Hall/CRC,   | 2020. |
[27] X. Huan, J. Jagalur, and Y. Marzouk. Optimal experimental design: Formulations and compu-
| tations. |     | Acta Numerica, |     | 33:715–840, |     | 2024. |     |     |
| -------- | --- | -------------- | --- | ----------- | --- | ----- | --- | --- |
[28] X. Huan and Y. M. Marzouk. Simulation-based optimal Bayesian experimental design for non-
linear systems. Journal of Computational Physics, 232(1):288–317, 2013.
[29] X. Huan and Y. M. Marzouk. Gradient-based stochastic optimization methods in Bayesian ex-
perimental design. International Journal for Uncertainty Quantification, 4(6):479–510, 2014.
26

[30] D. R. Jones, M. Schonlau, and W. J. Welch. Efficient global optimization of expensive black-box
functions. Journal of Global Optimization, 13:455–492, 1998.
[31] M. C. Jones, J. S. Marron, and S. J. Sheather. A brief survey of bandwidth selection for density
estimation. Journal of the American Statistical Association, 91(433):401–407, 1996.
[32] S. Kleinegesse and M. U. Gutmann. Bayesian experimental design for implicit models by mutual
information neural estimation. In H. Daum´e and A. Singh, editors, Proceedings of the 37th Inter-
national Conference on Machine Learning (ICML 2020), volume 119 of Proceedings of Machine
Learning Research, pages 5316–5326. PMLR, 2020.
[33] J. Latz, J. P. Madrigal-Cianci, F. Nobile, and R. Tempone. Generalized parallel tempering on
Bayesian inverse problems. Statistics and Computing, 31(5):67, 2021.
[34] B. Leonard. A stable and accurate convective modelling procedure based on quadratic upstream
interpolation. Computer Methods in Applied Mechanics and Engineering, 19(1):59–98, 1979.
[35] D. V. Lindley. On a measure of the information provided by an experiment. The Annals of
Mathematical Statistics, 27(4):986–1005, 1956.
[36] Q.Long,M.Scavino,R.Tempone,andS.Wang. Fastestimationofexpectedinformationgainsfor
Bayesian experimental designs based on Laplace approximations. Computer Methods in Applied
Mechanics and Engineering, 259:24–39, 2013.
[37] J. Moˇckus. On Bayesian methods for seeking the extremum. In Optimization Techniques IFIP
Technical Conference, pages 400–404, 1975.
[38] J. Nocedal and S. J. Wright. Numerical Optimization. Springer New York, 2006.
[39] F. Nogueira. Bayesian Optimization: Open source constrained global optimization tool for
Python, 2014.
[40] A. M. Overstall, J. M. McGree, and C. C. Drovandi. An approach for finding fully Bayesian
optimal designs using normal-based approximations to loss functions. Statistics and Computing,
28:343–358, 2018.
[41] B. U. Park and J. S. Marron. Comparison of data-driven bandwidth selectors. Journal of the
American Statistical Association, 85(409):66–72, 1990.
[42] D. Paulin, A. Jasra, and A. Thiery. Error bounds for sequential Monte Carlo samplers for
multimodal distributions. Bernoulli, 25(1):310–340, 2019.
[43] F. Pedregosa, G. Varoquaux, A. Gramfort, V. Michel, B. Thirion, O. Grisel, M. Blondel, P. Pret-
tenhofer,R.Weiss,V.Dubourg,J.Vanderplas,A.Passos,D.Cournapeau,M.Brucher,M.Perrot,
and E. Duchesnay. Scikit-learn: Machine learning in Python. Journal of Machine Learning Re-
search, 12:2825–2830, 2011.
[44] M. Pelikan, D. E. Goldberg, and E. Cantu´-Paz. BOA: The Bayesian optimization algorithm. In
Proceedings of the 1st Annual Conference on Genetic and Evolutionary Computation (GECCO
1999), page 525–532, 1999.
[45] E. Pompe, C. Holmes, and K. L(cid:32) atuszyn´ski. A framework for adaptive MCMC targeting multi-
modal distributions. arXiv preprint, arXiv:1812.02609, 2018.
27

[46] B. Poole, S. Ozair, A. Van Den Oord, A. Alemi, and G. Tucker. On variational bounds of mutual
information. In Proceedings of the 36th International Conference on Machine Learning (ICML
2019), volume 97 of Proceedings of Machine Learning Research, pages 5171–5180. PMLR, 2019.
[47] T. Rainforth, A. Foster, D. R. Ivanova, and F. B. Smith. Modern Bayesian experimental design.
| Statistical | Science, | 39(1):100–114, |     | 2024. |
| ----------- | -------- | -------------- | --- | ----- |
[48] C. E. Rasmussen and C. K. I. Williams. Gaussian Processes for Machine Learning. The MIT
Press, 2006.
[49] C. P. Robert and G. Casella. Monte Carlo Statistical Methods. Springer New York, 2004.
[50] V. Roy. Convergence diagnostics for Markov chain Monte Carlo. Annual Review of Statistics and
| Its Application, |     | 7:387–412, | 2020. |     |
| ---------------- | --- | ---------- | ----- | --- |
[51] C.M.Ryan, C.C.Drovandi, andA.N.Pettitt. OptimalBayesianexperimentaldesignformodels
withintractablelikelihoodsusingindirectinferenceappliedtobiologicalprocessmodels. Bayesian
| Analysis, | 11(3):857–883, |     | 2016. |     |
| --------- | -------------- | --- | ----- | --- |
[52] E. G. Ryan, C. C. Drovandi, J. M. Mcgree, and A. N. Pettitt. A review of modern computational
algorithms for Bayesian optimal design. International Statistical Review, 84(1):128–154, 2016.
[53] K. J. Ryan. Estimating expected information gains for experimental designs with application to
the random fatigue-limit model. Journal of Computational and Graphical Statistics, 12(3):585–
603, 2003.
[54] B. Shahriari, K. Swersky, Z. Wang, R. P. Adams, and N. de Freitas. Taking the human out of
the loop: A review of Bayesian optimization. Proceedings of the IEEE, 104(1):148–175, 2016.
[55] S. A. Sisson, Y. Fan, and M. Beaumont. Handbook of Approximate Bayesian Computation.
| Chapman | and | Hall/CRC, | 2018. |     |
| ------- | --- | --------- | ----- | --- |
[56] X. Wang, Y. Jin, S. Schmitt, and M. Olhofer. Recent advances in Bayesian optimization. ACM
| Computing | Surveys, | 55(13s):1–36, |     | 2023. |
| --------- | -------- | ------------- | --- | ----- |
[57] K. Wu, P. Chen, and O. Ghattas. An efficient method for goal-oriented linear Bayesian optimal
experimental design: Application to optimal sensor placement. arXiv preprint, arXiv:2102.06627,
2021.
[58] D. Zhan and H. Xing. Expected improvement for expensive optimization: A review. Journal of
| Global | Optimization, | 78(3):507–544, |     | 2020. |
| ------ | ------------- | -------------- | --- | ----- |
28