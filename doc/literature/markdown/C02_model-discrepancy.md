Learning about physical parameters: The importance of model
discrepancy
Jenny´ Brynjarsdo´ttir1 and Anthony O’Hagan2
June 9, 2014
Abstract
Science-basedsimulationmodelsarewidelyusedtopredictthebehaviorofcomplex
physical systems. It is also common to use observations of the physical system to solve
the inverse problem, i.e. to learn about the values of parameters within the model, a
process often called calibration. The main goal of calibration is usually to improve the
predictive performance of the simulator but the values of the parameters in the model
may also be of intrinsic scientific interest in their own right.
In order to make appropriate use of observations of the physical system it is impor-
tant to recognise model discrepancy, the difference between reality and the simulator
output. We illustrate through a simple example that an analysis that does not account
for model discrepancy may lead to biased and over-confident parameter estimates and
predictions.
The challenge with incorporating model discrepancy in statistical inverse problems
is the confounding with calibration parameters, which will only be resolved with mean-
ingful priors. For our simple example, we model the model-discrepancy via a Gaus-
sian Process and demonstrate that by accounting for model discrepancy our prediction
within the range of data is correct. However, only with realistic priors on the model
discrepancy do we uncover the true parameter values. Through theoretical arguments
weshowthatthesefindingsaretypicalofthegeneralproblemoflearningaboutphysical
parametersandtheunderlyingphysicalsystemusingscience-basedmechanisticmodels.
Keywords: Computer models, Uncertainty Quantification, Model inadequacy, Model er-
ror, Model form error, Model bias, Structural uncertainty, Calibration, Extrapolation, Sim-
ulation model.
1Case Western Reserve University, Cleveland, Ohio (email: jenny.brynjarsdottir@case.edu)
2The University of Sheffield, United Kingdom (email: a.ohagan@sheffield.ac.uk)
1

1 Introduction
Simulation models are used across almost all areas of physical science, engineering, envi-
ronmental, social and health sciences to study, predict and control the behavior of complex
physicalsystems. Suchmodelsaregenerallybasedoncurrentscientificunderstanding,often
involving large systems of differential equations and implemented in complex computer pro-
grams. We call these simulators and here we are concerned with deterministic simulators,
i.e. ones that do not inherently model stochasticity and there exists a single true underlying
solution. Deterministicsimulatorsareincreasinglybeingemployedindecision-makingatall
levels from individual companies through national governments to international agencies,
and as a result there is a growing emphasis on understanding the uncertainties in their
outputs.
The field of study that has in recent years acquired the name ‘Uncertainty Quantifica-
tion’, or simply ‘UQ’, has primarily been concerned with propagating uncertainty about
the inputs in order to infer the uncertainty in the simulator output. However, another
important component of uncertainty is model discrepancy, defined as the difference between
the simulator output and the real physical system value that the simulator is intended to
predict. Simply propagating input uncertainty to infer output uncertainty is clearly only
a partial quantification of uncertainty about the physical system value as it does not take
into account model discrepancy (and other sources of uncertainty).
Model discrepancy was formally introduced as a source of uncertainty in simulator pre-
dictions by Kennedy and O’Hagan (2001), who referred to it as model inadequacy (other
commonly used names include model error, model form error, model bias and structural
uncertainty). They considered the problem of using observations of the real physical sys-
tem to learn about uncertain input parameters, a process usually known as calibration, and
showed how to account for model discrepancy in calibration and in subsequent predictions
of the physical system. Since then, their inferential ideas and modeling framework have
been widely adopted and further developed, e.g. Higdon et al. (2004, 2008); Qian and Wu
(2008); Goldstein and Rougier (2009); Bayarri et al. (2007); Gramacy and Lee (2008).
Furthermore, the sometimes called “Kennedy-and-O’Hagan approach” has been applied in
diverse fields such as ecology (Arhonditsis et al., 2008), hydrology (Reichert and Mieleitner,
2009), engineering (Apley et al., 2006; Bayarri et al., 2009), health sciences (Strong et al.,
2012), nuclear reactors (Unal et al., 2011), experimental physics (Lee et al., 2008), astro-
physics (Habib et al., 2007) and climate modeling (Murphy et al., 2007; Stainforth et al.,
2007; Rougier, 2007; Sans´o and Forest, 2009).
2

Modeling of model discrepancy uncertainty by Kennedy and O’Hagan (2001) was simple
but they claimed that by recognising this additional source of uncertainty the resulting
predictionswerenotover-confident. Weconsiderheretheroleofmodeldiscrepancyinmore
detail, usinggeneralargumentsandsupportingthoseargumentswithasimpleexample. We
show that while the original claim of Kennedy and O’Hagan (2001) may be correct when
we consider predictions in the region where we have data, i.e. interpolation, the situation
is more complex when it comes to learning about the true values of physical parameters in
the model and when our interest is in extrapolation.
Our principal findings concerning the use of observations of the physical system to learn
about parameters or to make predictions are:
• if model discrepancy is ignored, predictions (both interpolations and extrapolations)
and inferences about parameters are biased, and this bias persists with increasing
numbers of observations;
• if model discrepancy is modelled in a simple, uninformative way, interpolations are
unbiased but extrapolations and inferences about parameters will still typically be
biased;
• inordertoobtainrealisticlearningaboutmodelparameters, ortoextrapolateoutside
therangeoftheobservations,itisimportantnotjusttoincorporatemodeldiscrepancy
but to model carefully the available prior information about it.
We do not claim that these findings are entirely novel; certainly many researchers work-
ing with the Kennedy-and-O’Hagan approach are aware of some or all of these results.
Nevertheless, there has not previously been a full exposition of these findings in the statis-
tics literature, let alone in applied mathematics journals. Our claim to originality lies in
the careful and thorough exposition of the importance of model discrepancy and of prior
information about model discrepancy, aided by a simple and intuitive example.
We begin in Section 2 by formulating the calibration problem in general terms. Section
3 introduces a simple example to motivate the principal findings above, then in Section
4 we present the general theory. In Section 5 we summarise the findings and argue that
the development of techniques for modelling prior knowledge about model discrepancy is
possibly the highest priority topic for research in UQ today.
3

2 Calibration
2.1 Notation
We formulate calibration using the terminology and notation of Kennedy and O’Hagan
(2001). A simulator will typically have some inputs, known as control variables, whose
values define the particular instance of the physical system to be predicted, e.g. location,
time, machine setting etc. It also has inputs known as calibration parameters whose values
are uncertain. We represent the simulator as η(x,u), where x denotes the control variables
andurepresentsthecalibrationparameters. Wesupposethatwehavenobservationsofthe
physical system, denoted by z 1 ,z 2 ,...,z n . The i-th observation z i is of an instance of the
physical system associated with control inputs x , and we assume that the x s are known.
|          |          |             |     |                    | i   |     | i   |     |
| -------- | -------- | ----------- | --- | ------------------ | --- | --- | --- | --- |
| We model | the i-th | observation | as  |                    |     |     |     |     |
|          |          |             |     | z = ζ(x )+(cid:15) | ,   |     |     | (1) |
|          |          |             |     | i i                | i   |     |     |     |
where ζ(x ) is the true value of the physical system at control variable value x and the (cid:15) s
|     | i   |     |     |     |     |     | i   | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
are independent observation errors. Model discrepancy now enters through the equation
| linking | reality to the | simulator: |     |                    |     |     |     |     |
| ------- | -------------- | ---------- | --- | ------------------ | --- | --- | --- | --- |
|         |                |            |     | ζ(x) = η(x,θ)+δ(x) |     | ,   |     | (2) |
where θ is the true but unknown value of the calibration parameter vector u. Combining
| equations | (1) and (2), | we have |     |                   |              |     |     |     |
| --------- | ------------ | ------- | --- | ----------------- | ------------ | --- | --- | --- |
|           |              |         | z   | i = η(x i ,θ)+δ(x | i )+(cid:15) | i , |     | (3) |
whichexpressestheobservationasthesumofthreeterms—thesimulatoroutputevaluated
at the relevant values x of the control variables and the true values θ of the calibration
i
| parameters, | the model | discrepancy |     | at x and observation |     | error. |     |     |
| ----------- | --------- | ----------- | --- | -------------------- | --- | ------ | --- | --- |
i
We take a Bayesian approach, that is, prior distributions are assigned to θ and the model
discrepancy function δ(·), and these are updated to posterior distributions conditional on
the observations. A posterior predictive distribution for the value of the physical system
ζ(x) at any given x can then be derived from (2). We will show that if model discrepancy
is ignored then the posterior distributions of θ and ζ(x) will not have desirable properties,
and in particular will not converge on the true values as the sample size n goes to infinity.
4

2.2 Physical parameters and tuning parameters
It is sometimes useful to identify two types of calibration parameters. Physical parameters
have meaning within the science underlying the simulation model. Learning about the
values of physical parameters can contribute to the underlying science. Tuning parameters,
however, do not have physical meaning. Their role is often to act as a simplified surrogate
forsomemorecomplexprocessthatisnotmodelledinthesimulator. Theyaretheretohelp
the model to predict reality more accurately and their ‘true’ values are whatever enable the
model to fit best to reality. Although learning about the values of tuning parameters may
have limited scientific value, for instance to learn something about the practical impact
of processes not directly modelled or resolved in the simulator, they are not of scientific
interest in their own right.
Physical parameters are also important for extrapolation. Simulators are typically cali-
brated using observations at x values for which it is feasible to make such observations,
i
but the simulator is generally required to predict the behaviour of the physical system at
control variable values where we cannot readily observe it. Tuning parameters do not help
to make the leap from where we have data to where we do not, because the best fitting
values of tuning parameters will typically be different. Because physical parameters have
fixed values independent of the context of the simulator’s application, learning about their
values with observations at some x s should improve prediction at other values of x.
i
3 A motivating example
Wepresentthefollowinganalysisofasimpleexampletointroduceandmotivatethegeneral
analysis in Section 4.
3.1 The simple machine
Imagine a machine where the amount of work delivered depends on the amount of effort we
put into it. Our somewhat naive simulator for this machine is that work is proportional to
effort, i.e.
η(x,θ) = θx (4)
where x is effort and θ is the efficiency of the machine. The parameter θ is unknown and
our interest is in both learning about θ and then using this model to predict work for a
given amount of effort. In the notation of Section 2, x is a control input, θ is a physically
5

|     |     | 4                | (   | )       |     |     |
| --- | --- | ---------------- | --- | ------- | --- | --- |
|     |     | Simple Machine h |     | x, 0.65 |     |     |
|     |     | True process z   | ( ) |         |     |     |
x
3 l Observations
kroW
l
|     |     | 2   |     | l   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
l l
l
l
|     |     | 1   | l   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
l
l
l
0 l
|     |     | 0   | 1 2 | 3 4 | 5 6 |     |
| --- | --- | --- | --- | --- | --- | --- |
X (Effort)
Figure 1: The Simple Machine for the true value of θ: η(x,0.65) = 0.65x, the true process
| ζ(x) and | the dataset | with 11 observations. |     |     |     |     |
| -------- | ----------- | --------------------- | --- | --- | --- | --- |
meaningful calibration parameter and there are no tuning parameters. This simulator has
obvious deficiencies in that any losses in efficiency (e.g. due to friction) are not accounted
for. We therefore have model-discrepancy that needs to be acknowledged and dealt with.
We produced synthetic experimental data by simulating, with random error, from the true
process;
|     |     | z = | ζ(x )+(cid:15) , | i = 1,...,n |     | (5) |
| --- | --- | --- | ---------------- | ----------- | --- | --- |
|     |     | i   | i i              |             |     |     |
where the measurement errors (cid:15) are i.i.d. N(0,0.012) and the inputs x ,...,x were evenly
i 1 n
| spaced over | the interval | [0.2,4]. The | underlying | true process | is  |     |
| ----------- | ------------ | ------------ | ---------- | ------------ | --- | --- |
θx
|     |     |     | ζ(x) = |     |     | (6) |
| --- | --- | --- | ------ | --- | --- | --- |
1+x/a
where θ = 0.65 and a = 20. To illustrate the effect of sample size we produced three
datasets that have n = 11, 31 and 61, where the smaller datasets are subsets of the larger
datasets. Figure 1 shows the Simple Machine for the true value of θ, i.e. η(x,0.65), the true
| process ζ(x) | and the | dataset with | eleven observations. |     |     |     |
| ------------ | ------- | ------------ | -------------------- | --- | --- | --- |
Our computer model is simple, yet it is a sensible model for the process. The θ parameter
in the Simple Machine (4) is the same physical parameter as in true process (6). That is,
for small x the true process is roughly θx and θ is the gradient of the true process at zero.
It is the theoretical efficiency of the machine, and as such it is a physical parameter that is
of intrinsic interest to the machine’s designers. From now, we will act as though we do not
knowthetrueprocessin(6)exactly. Weonlyusethesyntheticdatasetsandthemorevague
information about the discrepancy between ζ(x) and η(x,θ) that “losses are not accounted
for”.
6

| 3.2 Analysis | without | accounting |     | for | model discrepancy |     |     |
| ------------ | ------- | ---------- | --- | --- | ----------------- | --- | --- |
For the Simple Machine, if we ignore the model discrepancy term in (3) we have
|     |     | z = η(x | ,θ)+(cid:15) | = θx | +(cid:15) , i = | 1,...,n , | (7) |
| --- | --- | ------- | ------------ | ---- | --------------- | --------- | --- |
|     |     | i       | i            | i i  | i               |           |     |
where (cid:15) are i.i.d. N(0,σ2). This is just a linear regression through the origin, and we
| i   |     | (cid:15) |     |     |     |     |     |
| --- | --- | -------- | --- | --- | --- | --- | --- |
estimate θ using the usual method of Bayesian regression. We assume the joint improper
prior distribution p(θ,σ2) ∝ σ−2 and so posterior inference on θ is based on the Student’s
|                |      | (cid:15) | (cid:15) |     |     |     |     |
| -------------- | ---- | -------- | -------- | --- | --- | --- | --- |
| t distribution | (see | Appendix | A).      |     |     |     |     |
n−1
The posterior densities of θ for the three different datasets are shown in Figure 2 a). The
| posterior means | and | 90% credible     | intervals | are   |                |     |     |
| --------------- | --- | ---------------- | --------- | ----- | -------------- | --- | --- |
|                 |     | 11 observations: |           | 0.562 | (0.551,0.573), |     |     |
|                 |     | 31 observations: |           | 0.564 | (0.557,0.571)  | and |     |
|                 |     | 61 observations: |           | 0.565 | (0.560,0.569)  | .   |     |
In this simple example, it is easy to see why we under-estimate θ. The straight line through
the origin that best fits the data in Figure 1 will clearly have a slope less than the true
θ = 0.65, which is the gradient at the origin. It is important to recognise that the bias,
which will clearly persist for any number of observations, is due to model discrepancy.
Not only is θ under-estimated but the posterior credible intervals are not even close to
covering the true parameter value. This is in part because we have fixed the observation
error variance σ2 at a small value, so the posterior variance of θ is quite small even with
(cid:15)
only 11 observations. However, even if we had used a larger error variance, with more data
the posterior variance will become arbitrarily small and so credible intervals will always fail
to cover the true value for sufficiently large n. Quite simply, with more and more data from
the true process we become more and more sure about the wrong value for θ.
Figures 3 a) and 5 a) show the posterior density of ζ(x ), which since we are ignoring model
0
discrepancy is the same as θx , at x = 1.5 (interpolation) and x = 6 (extrapolation) for
|     |     |     | 0   | 0   |     | 0   |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
the three sample sizes. The corresponding true values are ζ(1.5) = 0.65×1.5/(1+1.5/20) =
0.907 and ζ(6) = 3.0. In every case the posterior density fails to cover the true value (even
for interpolation) and with more data we only become more and more sure about the wrong
value.
7

| 3.3 | Accounting |     | for | model |     | discrepancy | —   | methods |     |     |     |
| --- | ---------- | --- | --- | ----- | --- | ----------- | --- | ------- | --- | --- | --- |
We present two analyses that account for model discrepancy but differ in the prior that is
| assumed |            | for the | discrepancy |     | term.       |            |       |         |     |     |     |
| ------- | ---------- | ------- | ----------- | --- | ----------- | ---------- | ----- | ------- | --- | --- | --- |
| For     | our Simple | Machine |             | the | observation | equation   | (3)   | becomes |     |     |     |
|         |            |         |             | z   | = x θ+δ(x   | )+(cid:15) | , i = | 1,...,n | ,   |     | (8) |
|         |            |         |             | i   | i           | i          | i     |         |     |     |     |
where the (cid:15) s are independent N(0,σ2) and we now explicitly acknowledge model discrep-
|     |     | i   |     |     |     | (cid:15) |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- |
ancy. Following Kennedy and O’Hagan (2001), we represent the model discrepancy term
| δ(x) | as a | zero-mean | Gaussian |     | process | (GP):              |     |     |     |     |     |
| ---- | ---- | --------- | -------- | --- | ------- | ------------------ | --- | --- | --- | --- | --- |
|      |      |           |          |     | δ(·)    | ∼ GP(0,σ2c(·,·|ψ)) |     | ,   |     |     | (9) |
withthesquaredexponentialcorrelationfunction(alsocalledtheGaussiancorrelationfunc-
tion):
|     |     |     |     |     |     | (cid:32) |     |     | (cid:33) |     |     |
| --- | --- | --- | --- | --- | --- | -------- | --- | --- | -------- | --- | --- |
(cid:18) (cid:19)2
x 1 −x 2
|     |     |     |     | c(x | ,x  | |ψ) = exp | −   |     | .   |     | (10) |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | ---- |
1 2
ψ
It is important to understand how such a representation might formulate prior knowl-
edge about the discrepancy function δ. A GP is a probability distribution for a function.
Equation (9) says that at any point x the prior probability distribution of δ(x) is normal
(Gaussian) with mean zero and variance σ2c(x,x | ψ), which from (10) is just σ2. The zero
mean says that we do not have a prior expectation that δ(x) is more likely to be positive or
σ2
more likely to be negative. The variance expresses a prior belief that δ(x) is not likely to
be outside the range ±2σ, so it measures the strength of prior information about δ(x). The
fact that the variance is the same for all x implies that we do not have a prior expectation
that |δ(x)| is likely to take larger values for some x values than for others. The correlation
function (10) expresses a prior belief that δ(x) will be a smooth function, with the value of
δ(x ) being close to that of δ(x ) if x is close to x . The parameter ψ determines how far
|     | 1   |     |     |     | 2   | 1   | 2   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
apart x and x need to be before δ(x ) can be very different from δ(x ).
|     | 1   | 2   |     |     |     | 1   |     |     |     | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Our first analysis using model discrepancy adopts this simple representation, as originally
proposed by Kennedy and O’Hagan (2001). Figure 6 (first column) shows a few realizations
of this prior. We know in advance that this is not a realistic prior for the model discrepancy
in the Simple Machine example because it goes against some of the things we know a priori.
We know that our Simple Machine does not account for friction so the real process will be
less than what our Simple Machine predicts (using the true θ). Hence, we know that δ(x)
is always negative (except at x = 0) which is not reflected in the zero-mean GP prior. Also,
we know that the friction will increase slowly and smoothly as the effort x increases so δ(x)
8

| a)  |     |       |     |     | b)  |                |     |     | c)  |                        |     |     |
| --- | --- | ----- | --- | --- | --- | -------------- | --- | --- | --- | ---------------------- | --- | --- |
|     |     | No MD |     |     |     | GP prior on MD |     |     |     | Constr. GP prior on MD |     |     |
051
|                   |     | 11 obs. |     |     |                   | 04 11 obs. |     |     |                   | 04 11 obs. |     |     |
| ----------------- | --- | ------- | --- | --- | ----------------- | ---------- | --- | --- | ----------------- | ---------- | --- | --- |
|                   |     |         |     | q*  |                   |            |     | q*  |                   |            |     | q*  |
|                   |     | 31 obs. |     |     |                   | 31 obs.    |     |     |                   | 31 obs.    |     |     |
|                   |     | 61 obs. |     |     |                   | 61 obs.    |     |     |                   | 61 obs.    |     |     |
| ytisned roiretsoP |     |         |     |     | ytisned roiretsoP |            |     |     | ytisned roiretsoP |            |     |     |
|                   | 001 |         |     |     |                   | 03         |     |     |                   | 03         |     |     |
|                   |     |         |     |     |                   | 02         |     |     |                   | 02         |     |     |
05
|     |      |      |      |      |     | 01   |           |      |     | 01   |           |      |
| --- | ---- | ---- | ---- | ---- | --- | ---- | --------- | ---- | --- | ---- | --------- | ---- |
|     | 0    |      |      |      |     | 0    |           |      |     | 0    |           |      |
|     | 0.45 | 0.55 | 0.65 | 0.75 |     | 0.45 | 0.55 0.65 | 0.75 |     | 0.45 | 0.55 0.65 | 0.75 |
|     |      |      | q    |      |     |      | q         |      |     |      | q         |      |
Figure2: Posteriordensitiesofθ forthethreecases: a)Analysiswithoutmodel-discrepancy
(MD),b)assumingaGaussianProcess(GP)priorontheMDandc)assumingaconstrained
GP prior on the MD. The true value of θ (0.65) is indicated with a vertical line.
is a smooth and monotonically decreasing function. At the other end, friction will tend to
zero when x tends to zero and in fact we know that δ(0) = 0. Any serious analysis would
respect these properties in a prior distribution for the model discrepancy.
As a second approach we therefore incorporate our prior knowledge about the model dis-
crepancybyconditioningtheprocessanditsderivativesatpre-specifiedpoints. Whatmakes
this possible is that derivatives of a Gaussian process are still a Gaussian process. More
σ2c(x
specifically, if δ(x) is a GP with mean function m(x) and covariance function ,x )
|     |     |     |     |     |     |     |     |     |     |     |     | 1 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
djδ(x)
| then | all derivatives |     | δj(x) | =   |     | are jointly | normal | with |     |     |     |     |
| ---- | --------------- | --- | ----- | --- | --- | ----------- | ------ | ---- | --- | --- | --- | --- |
dxj
djm(x)
|     |     |     |     |     |     | E(δj(x)) | =   |     | and |     |     |     |
| --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
dxj
|     |     |     |     |          |     |        |      | dj+ic(x | ,x ) |     |     |     |
| --- | --- | --- | --- | -------- | --- | ------ | ---- | ------- | ---- | --- | --- | --- |
|     |     |     |     | Cov(δj(x |     | ),δi(x | σ2   |         | 1 2  |     |     |     |
|     |     |     |     |          |     |        | )) = |         |      |     |     |     |
|     |     |     |     |          |     | 1      | 2    | dxjdxi  |      |     |     |     |
1 2
given that the above derivatives exist (O’Hagan, 1992; Adler, 2010). Therefore, after con-
ditioning on specific values of the process and/or its derivatives at fixed points we still have
| joint | normality. |     | Here | we condition |      | on  |                  |     |     |     |     |      |
| ----- | ---------- | --- | ---- | ------------ | ---- | --- | ---------------- | --- | --- | --- | --- | ---- |
|       |            |     |      |              | δ(0) | = 0 | and δ(cid:48)(0) | =   | 0 . |     |     | (11) |
These constraints reflect that δ(x) tends to zero when x tends to zero as well as being zero
at the origin. The constraint that δ(cid:48)(0) = 0 is very important because it is through this
condition that we express the true physical meaning of θ as the slope of ζ(x) at x = 0. We
alsoknowthatδ(x) ≤ 0andδ(cid:48)(x) ≤ 0(model-discrepancyismonotone)forallx. Wecannot
impose such global inequality constraints and still enjoy the computational convenience of
9

a Gaussian Process. However we can introduce inequality constraints at a finite number of
points which leads to (multivariate) truncated normal distributions. Examples of imposing
constraints on the derivatives of a Gaussian Process include Riihim¨aki and Vehtari (2010)
and Wang and Berger (2011). More discussions on this topic can for example be found in
Da Veiga and Marrel (2012) and references therein.
Figure6(secondcolumn)showsrealizationsofaGaussianprocessconditionedontheequal-
ity constraints in (11) and two inequality constraints
δ(cid:48)(0.5) < 0 and δ(cid:48)(1.5) < 0 . (12)
We see how the effects of the locations of the inequality constraints and the correlation
length ψ interact. If the process is smooth (ψ is large) then only a few constraints of the
form δ(cid:48)(x ) < 0 are needed to keep the realizations negative. If ψ is small the realizations
i
are free to wander off between the locations of the inequality constraints. In our case we
know that the model discrepancy is smooth, which will be reflected in our prior on the
correlation length ψ, so it should be enough to include only a few inequality constraints to
impose monotonicity.
Wefitthemodelin(8)forthesetwocases, theunconstrainedcaseandtheconstrainedcase,
applying the four constraints in (11) and (12). We assume the same prior distributions for
unknown parameters in both cases. We assume a flat improper prior for θ, imposing no
prior knowledge on θ. In practice there may be some prior knowledge about the physical
parameters (range, order of magnitude), but our focus here is on learning θ and on priors
for model discrepancy. We use Inverse-Gamma priors for σ2 and σ2. We assume that the
(cid:15)
measurement error is fairly well known and choose a mean of 0.012 and mode 0.0092 for
the prior of σ2 (recall that the synthetic data were simulated with σ2 = 0.012). Less is
(cid:15) (cid:15)
known about σ2 and we choose the Inverse-Gamma distribution with mean 0.32 and mode
0.22 based on the order of magnitude of the work produced. We know that the model
discrepancy is smooth and with that in mind we assume a Gamma prior distribution for
ψ with mean 1 and variance 0.2. Due to numerical problems in the MCMC algorithm we
truncate this prior distribution at ψ = 4.
In both cases we obtain approximate samples from the posterior distribution via Gibbs
sampling with a Metropolis-Hastings step for ψ. Full conditional distributions are given in
Appendix B. Since we are interested in inference about the shape of the model discrepancy
function we sample the δ(x) process at points of interest as well as other parameters. One
problem that arises is that when ψ is large the covariance matrices become numerically
singular which creates problems for the Gibbs sampler. We remedy that by sampling δ(x )
i
only at 6 observation points, δ , and set the rest of δ(x )’s equal to their conditional
o j
10

| a)                |      |         |           | b)                |                |                | c)                     |         |                |
| ----------------- | ---- | ------- | --------- | ----------------- | -------------- | -------------- | ---------------------- | ------- | -------------- |
|                   |      | No MD   |           |                   | GP prior on MD |                | Constr. GP prior on MD |         |                |
|                   |      | 11 obs. |           |                   | 11 obs.        |                |                        | 11 obs. |                |
|                   | 051  | 31 obs. |           | 051               | 31 obs.        |                | 051                    | 31 obs. |                |
|                   |      | 61 obs. |           |                   | 61 obs.        |                |                        | 61 obs. |                |
| ytisned roiretsoP |      |         |           | ytisned roiretsoP |                |                | ytisned roiretsoP      |         |                |
|                   |      | z*(1.5) |           |                   |                | z*(1.5)        |                        |         | z*(1.5)        |
|                   | 001  |         |           | 001               |                |                | 001                    |         |                |
|                   | 05   |         |           | 05                |                |                | 05                     |         |                |
|                   | 0    |         |           | 0                 |                |                | 0                      |         |                |
|                   | 0.80 | 0.85    | 0.90 0.95 |                   | 0.80           | 0.85 0.90 0.95 | 0.80                   |         | 0.85 0.90 0.95 |
|                   |      |         | ( )       |                   |                | ( )            |                        |         | ( )            |
|                   |      | z       | 1.5       |                   |                | z 1.5          |                        |         | z 1.5          |
Figure 3: Posterior densities of the true process at x = 1.5 (interpolation) for the three
0
cases: a) Analysis without model-discrepancy (MD), b) assuming a Gaussian Process (GP)
prior on the MD and c) assuming a constrained GP prior on the MD. The true value of
| ζ(1.5) | is indicated |     | with a vertical | line. |     |     |     |     |     |
| ------ | ------------ | --- | --------------- | ----- | --- | --- | --- | --- | --- |
mean, given δ . The details are given in Appendix B. For the unconstrained case we
o
obtained 80,000 samples from the posterior and discarded the first 20,000 as burn-in. In
the constrained case the parameters showed slower mixing so we obtained 200,000 samples
and discarded the first 50,000 as burn-in. Traceplots of parameters did not indicate lack of
convergence.
| 3.4 | Analysis |     | with model | discrepancy |     | — results |     |     |     |
| --- | -------- | --- | ---------- | ----------- | --- | --------- | --- | --- | --- |
In Figure 2 (second two columns) we show estimated posterior densities of θ for the three
datasets and both the constrained and unconstrained prior distributions for δ(·). The
unconstrained GP prior on the discrepancy yields the following posterior means and 90%
| credible | intervals: |     |     |               |     |                      |     |     |     |
| -------- | ---------- | --- | --- | ------------- | --- | -------------------- | --- | --- | --- |
|          |            |     | 11  | observations: |     | 0.552 (0.477,0.626), |     |     |     |
|          |            |     | 31  | observations: |     | 0.535 (0.459,0.609)  | and |     |     |
|          |            |     | 61  | observations: |     | 0.533 (0.458,0.607)  | .   |     |     |
As in the analysis without model discrepancy, we see that the posterior distribution is
biased downwards; with increasing sample size the posterior mean is too low and the true
physical value of 0.65 is always out in the extreme tail of the distribution. However, unlike
the previous analysis the posterior uncertainty does not degenerate with more data. The
width of the credible interval does not tend to zero but seems to have stabilised by around
n = 31. Turning to the posterior densities from the constrained GP prior (see last column
11

|     |     | Unconstrained |     | prior | on  | the model |     | discrepancy |     |
| --- | --- | ------------- | --- | ----- | --- | --------- | --- | ----------- | --- |
|     |     |               | ψ   |       |     | σ         |     |             | σ   |
(cid:15)
11 obs. 1.94 (1.08, 2.89) 0.20 (0.13, 0.30) 0.0111 (0.0088, 0.0142)
31 obs. 2.11 (1.34, 2.96) 0.20 (0.14, 0.30) 0.0120 (0.0100, 0.0143)
61 obs. 2.14 (1.46, 2.89) 0.21 (0.14, 0.31) 0.0114 (0.0099, 0.0131)
|     |     | Constrained |     | prior | on the | model | discrepancy |     |     |
| --- | --- | ----------- | --- | ----- | ------ | ----- | ----------- | --- | --- |
|     |     |             | ψ   |       |        | σ     |             |     | σ   |
(cid:15)
11 obs. 2.02 (1.13, 2.95) 0.25 (0.16, 0.38) 0.0110 (0.0087, 0.0139)
31 obs. 2.22 (1.47, 3.11) 0.27 (0.18, 0.42) 0.0119 (0.0100, 0.0142)
61 obs. 2.23 (1.59, 3.02) 0.28 (0.18, 0.42) 0.0114 (0.0100, 0.0130)
Table 1: Posterior means and 90% credible intervals for ψ, σ2 and σ2 for different cases.
(cid:15)
in Figure 2) we see that these do cover the true value of θ although concentrated slightly
| to the | left of it. | The | posterior | means         | and 90% | credible       | intervals | are |     |
| ------ | ----------- | --- | --------- | ------------- | ------- | -------------- | --------- | --- | --- |
|        |             |     | 11        | observations: | 0.631   | (0.610,0.661), |           |     |     |
|        |             |     | 31        | observations: | 0.641   | (0.624,0.665)  |           | and |     |
|        |             |     | 61        | observations: | 0.638   | (0.624,0.659)  |           | .   |     |
Like the analysis with the unconstrained prior, with increasing n the width of the credible
interval stabilises without tending to zero, although they are now much narrower because
| of the | extra information |     | that | the constraints |     | imply | about | δ(·). |     |
| ------ | ----------------- | --- | ---- | --------------- | --- | ----- | ----- | ----- | --- |
Posterior means and 90% credible intervals for the range parameter, ψ, and the standard
deviations σ and σ are shown in Table 1 and posterior densities of ψ are shown in Figure
(cid:15)
4. The posterior inference of these parameters are very similar for the unconstrained and
| constrained | cases. |     |     |     |     |     |     |     |     |
| ----------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
Nowconsiderinferenceaboutthetrueprocessζ(x 0 )atanx 0 whereithasnotbeenobserved.
In Section 3.2 we saw that without model discrepancy the posterior distributions failed to
cover the true value, both for interpolation at x = 1.5 and for extrapolation at x = 6.
0 0
Estimatedposteriorpredictivedensitiesforζ(1.5)areshowninFigure3. Comparedwiththe
case without model discrepancy in Figure 3 panel a), panels b) and c) show that accounting
for model-discrepancy leads to a dramatic improvement. The posterior predictive densities
not only cover the true value of ζ(1.5) = 0.907 they become centered around the true value
when sample size increases. However, introducing model discrepancy is far less effective
when we consider extrapolation. Figure 5 shows estimated predictive posterior densities of
ζ(6). In all cases we completely over shoot the true value and only in the unconstrained
| case do | the densities |     | reach | the true value. |     |     |     |     |     |
| ------- | ------------- | --- | ----- | --------------- | --- | --- | --- | --- | --- |
12

|     |     |     |                   | GP prior on MD |         |                   | Constr. GP prior on MD |     |         |     |     |
| --- | --- | --- | ----------------- | -------------- | ------- | ----------------- | ---------------------- | --- | ------- | --- | --- |
|     |     |     |                   |                | 11 obs. |                   |                        |     | 11 obs. |     |     |
|     |     |     | 8.0               |                | 31 obs. |                   | 8.0                    |     | 31 obs. |     |     |
|     |     |     | ytisned roiretsoP |                | 61 obs. | ytisned roiretsoP |                        |     | 61 obs. |     |     |
|     |     |     | 6.0               |                |         |                   | 6.0                    |     |         |     |     |
|     |     |     | 4.0               |                |         |                   | 4.0                    |     |         |     |     |
|     |     |     | 2.0               |                |         |                   | 2.0                    |     |         |     |     |
|     |     |     | 0.0               |                |         |                   | 0.0                    |     |         |     |     |
|     |     |     | 0                 | 1              | 2 3     | 4                 | 0 1                    | 2   | 3 4     |     |     |
|     |     |     |                   |                | y       |                   |                        | y   |         |     |     |
Figure 4: Posterior densities of the range parameter, ψ, of the Gaussian Process (GP)
modeling the model-discrepancy (left) and the constrained GP (right).
| a)                |          |       |         | b)                |                |     |         | c)                |                        |     |         |
| ----------------- | -------- | ----- | ------- | ----------------- | -------------- | --- | ------- | ----------------- | ---------------------- | --- | ------- |
|                   |          | No MD |         |                   | GP prior on MD |     |         |                   | Constr. GP prior on MD |     |         |
|                   | 03       |       |         |                   | 0.3            |     |         |                   | 0.3                    |     |         |
|                   |          |       | 11 obs. |                   |                |     | 11 obs. |                   |                        |     | 11 obs. |
|                   |          |       | 31 obs. |                   |                |     | 31 obs. |                   |                        |     | 31 obs. |
|                   | 52 z*(6) |       | 61 obs. |                   | 5.2 z*(6)      |     | 61 obs. |                   | 5.2 z*(6)              |     | 61 obs. |
| ytisned roiretsoP |          |       |         | ytisned roiretsoP |                |     |         | ytisned roiretsoP |                        |     |         |
|                   | 02       |       |         |                   | 0.2            |     |         |                   | 0.2                    |     |         |
|                   | 51       |       |         |                   | 5.1            |     |         |                   | 5.1                    |     |         |
|                   | 01       |       |         |                   | 0.1            |     |         |                   | 0.1                    |     |         |
|                   |          |       |         |                   | 5.0            |     |         |                   | 5.0                    |     |         |
5
|     |     |     |     |     | 0.0 |     |     |     | 0.0 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0
|     | 2.5 | 3.0 3.5 | 4.0 | 4.5 | 2.5 3.0 | 3.5 | 4.0 | 4.5 | 2.5 3.0 | 3.5 | 4.0 4.5 |
| --- | --- | ------- | --- | --- | ------- | --- | --- | --- | ------- | --- | ------- |
|     |     | (       | )   |     |         | (   | )   |     |         | (   | )       |
|     |     | z       | 6   |     |         | z   | 6   |     |         | z   | 6       |
Figure 5: Posterior densities of the true process at x = 6 (extrapolation) for the three
0
cases: a) Analysis without model-discrepancy (MD), b) assuming a Gaussian Process (GP)
prior on the MD and c) assuming a constrained GP prior on the MD. The true value of
| ζ(6) | is indicated |     | with a vertical |     | line. |     |     |     |     |     |     |
| ---- | ------------ | --- | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- |
13

|              |     | y  = 0.3 |     |              |     | y  = 0.3 |     |
| ------------ | --- | -------- | --- | ------------ | --- | -------- | --- |
| snoitazilaeR | 5.0 |          |     | snoitazilaeR | 3   |          |     |
2
|     | 0.0  |     |     |     | 1   |     |     |
| --- | ---- | --- | --- | --- | --- | --- | --- |
|     | 5.0− |     |     |     | 1−  |     |     |
3−
|              | 0 1 | 2    | 3   | 4            | 0   | 1 2  | 3 4 |
| ------------ | --- | ---- | --- | ------------ | --- | ---- | --- |
|              |     | x    |     |              |     | x    |     |
|              |     | y    |     |              |     | y    |     |
|              |     |  = 1 |     |              |     |  = 1 |     |
| snoitazilaeR | 5.0 |      |     | snoitazilaeR | 3   |      |     |
2
1
0.0
|     | 5.0− |     |     |     | 1−  |     |     |
| --- | ---- | --- | --- | --- | --- | --- | --- |
3−
|     | 0 1 | 2   | 3   | 4   | 0   | 1 2 | 3 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
|     |     | x   |     |     |     | x   |     |
Figure 6: Realizations of a Gaussian process with mean function zero, covariance function
squared exponential, σ2 = 1 and correlation length ψ = 0.3 (first row) or ψ = 1 (second
row). First column is the unconstrained process, in the second column we have constrains
δ(cid:48)(0)
| δ(0) = | 0, = 0, | δ(0.5) < 0 | and δ(1.5) | < 0. |     |     |     |
| ------ | ------- | ---------- | ---------- | ---- | --- | --- | --- |
Introducing model discrepancy has clearly had mixed results for the Simple Machine and
| can be | summarized | as follows: |     |     |     |     |     |
| ------ | ---------- | ----------- | --- | --- | --- | --- | --- |
• It seems that in order to make good inferences about the physical parameter θ we
need to do more than just introduce the model discrepancy term. In this example,
it is only when we add constraints which represent genuine prior information about
model discrepancy that the posterior credible intervals cover the true value.
• When we look at interpolation, adding model discrepancy in this example produces
|     | good inferences, | even with | the unconstrained |     | GP  | prior. |     |
| --- | ---------------- | --------- | ----------------- | --- | --- | ------ | --- |
• For extrapolation, introducing model discrepancy does not appear to have made good
inferencespossible. Furthermore,inthisexampleitseemsthatintroducingconstraints
on δ(x) in the range of the data does not help (and may even make inferences worse
than with the simple unconstrained prior) when extrapolating outside that range.
In the next section we explain these findings and show that they are typical of what we
should expect to find in general when trying to use science-based mechanistic models to
| learn | about physical | parameters | and | the underlying | physical | system. |     |
| ----- | -------------- | ---------- | --- | -------------- | -------- | ------- | --- |
14

| 4 The | general     |     | case    |     |       |             |     |     |     |
| ----- | ----------- | --- | ------- | --- | ----- | ----------- | --- | --- | --- |
| 4.1   | Calibration |     | without |     | model | discrepancy |     |     |     |
Consider the general model (3) for observations, where model discrepancy δ(x ) is included
i
| explicitly. | We  | could | write | it as |     |           |     |     |      |
| ----------- | --- | ----- | ----- | ----- | --- | --------- | --- | --- | ---- |
|             |     |       |       |       | z = | η(x ,θ)+e |     | ,   | (13) |
|             |     |       |       |       | i   | i         | i   |     |      |
where model discrepancy has now been absorbed into the new error term e = δ(x )+(cid:15) .
i i i
However, it is important to recognise that whereas the original observation errors (cid:15) i are
independent this will not be true of the e s because it would require the discrepancy terms
i
δ(x ) and δ(x ) to be independent for all i (cid:54)= j. Independence clearly cannot hold if the
| i   |     | j   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
i-th and j-th observations are made at the same control values, because then δ(x ) must
i
equal δ(x ). Furthermore, model discrepancy will generally be a continuous function of x,
j
and therefore δ(x ) and δ(x ) will be correlated whenever x is sufficiently close to x .
|     |     | i   |     | j   |     |     |     | i   | j   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
The traditional approach to calibration ignores model discrepancy. As in Section 3.2 for
the Simple Machine example, it is usual to assume (13) but to treat the e s as simple
i
independent observation errors (cid:15) . That is, traditional calibration uses the model
i
|     |     |     |     |     | z i = | η(x i ,θ)+(cid:15) | i   | ,   | (14) |
| --- | --- | --- | --- | --- | ----- | ------------------ | --- | --- | ---- |
N(0,σ2)
and generally assumes that the (cid:15) i s are independent errors. In Section 3.2 this
(cid:15)
reduced to the linear regression model (7). In general, (14) is a nonlinear regression model.
With weak prior information, the posterior distribution of θ will be centred on the best
θˆwhich
| fitting | value |     | minimises |     | the residual | mean | square |     |     |
| ------- | ----- | --- | --------- | --- | ------------ | ---- | ------ | --- | --- |
n
|     |     |     |     |       | 1 (cid:88)(cid:110) |        |     | (cid:111)2 |     |
| --- | --- | --- | --- | ----- | ------------------- | ------ | --- | ---------- | --- |
|     |     |     |     | S(θˆ) | =                   | z −η(x |     | ,θˆ) .     |     |
|     |     |     |     |       |                     | i      | i   |            |     |
n
i=1
Because the correct representation of the z s is (3), this estimate will be biased, even if the
i
| sample | size is | large. |     |     |     |     |     |     |     |
| ------ | ------- | ------ | --- | --- | --- | --- | --- | --- | --- |
Tounderstandthiseffectitishelpfultoconsiderthelimitasthenumberofobservationsgoes
to infinity. Suppose, therefore, that we have effectively an infinite number of observations
with x values filling some subspace X of the space of possible values of x. Then in the
|       | i    |        |          |       | obs   |     |     |     |     |
| ----- | ---- | ------ | -------- | ----- | ----- | --- | --- | --- | --- |
| S(θˆ) |      |        |          | (θˆ), |       |     |     |     |     |
| limit | will | become | σ2+S     |       | where |     |     |     |     |
|       |      |        | (cid:15) | ∞     |       |     |     |     |     |
(cid:90)
|     |     |     |     |      | (cid:110) |              |     | (cid:111)2 |      |
| --- | --- | --- | --- | ---- | --------- | ------------ | --- | ---------- | ---- |
|     |     |     | S   | (θˆ) | =         | ζ(x)−η(x,θˆ) |     | p(x)dx ,   | (15) |
∞
X obs
15

where p(x) denotes the density of the observations over X . The posterior mean of θ will
obs
be the value of θˆ which minimises S (θˆ). If we substitute the true value θˆ= θ into (15)
∞
we obtain (cid:82) δ(x)2p(x)dx, which is not zero, and in general it will be possible to reduce
X
obs
the integral (15) with a different value of θˆ. This best-fitting value depends on the model
discrepancy, andwill also be different fordifferentX (andevenfor different densitiesp(x)
obs
of observations over X ). This is easy to see in the Simple Machine example, Figure 1,
obs
where the slope of the best fitting straight line through the origin would clearly be different
if we had observations over the range [4,6] instead of in [0.2,4].
Consider now the limiting posterior uncertainty around the asymptotic best fitting θˆ. We
suppose first that θ is identifiable (using observations over χ ) in the nonlinear regression
obs
model (14). Then the posterior variance will go to zero, so as the sample size increases,
the posterior density converges more and more tightly around the best-fitting value and we
become more and more certain that θ lies in some arbitrarily small neighbourhood of this
estimate. Prior information about θ has no effect because it is ultimately overwhelmed by
the evidence from the observations. If θ consists entirely of tuning parameters, then these
findings give no cause for concern; calibration will be correctly identifying the best fitting
values of these parameters. If, however, there are physical parameters then the posterior
inference will in general be biased and unable to identify their true physical values.
Prediction (both interpolation and extrapolation) is equally bad. With an infinitely large
sample, the posterior distribution of ζ(x) is centred on η(x,θˆ), with zero variance. Again,
as the sample size increases we become increasingly certain that ζ(x) lies in an arbitrarily
small neighbourhood of η(x,θˆ), which for almost all x will not equal the true value ζ(x).
Now consider the case where θ is not identifiable in the model (14). This situation is not
uncommon in the use of simulation models, and is sometimes referred to as equifinality; see,
for example, Beven and Freer (2001). In this case there will not be a unique θˆminimising
(15)butasetofsuchvalues,andtheposteriordistributionwillinthelimitassignprobability
onetothisset. Butbecauseofmodeldiscrepancy, thetruephysicalvalueofθ willingeneral
not lie in this set. Consequently, the conclusion in this case is essentially the same: as the
sample size increases we become more and more certain that θ lies in an arbitrarily small
region around a set of values that does not contain the true value. Prediction is in general
unaffected by equifinality, so the conclusion here is exactly as before.
In summary, calibration without explicit recognition of model discrepancy treats all cali-
bration parameters as tuning parameters. In that case it is not possible to learn the true
values of physical parameters, nor to predict accurately the real system ζ(x). With increas-
ing amounts of data we converge with increasing certainty on false values.
16

| 4.2 Calibration |     | with | model discrepancy |     |     |     |
| --------------- | --- | ---- | ----------------- | --- | --- | --- |
Now suppose that we use the correct model (3). The model discrepancy δ(·) is unknown
and in principle could be almost any function. We will therefore suppose that a prior dis-
tribution is assigned for δ(·) with support that is dense over the space of possible functions.
The Gaussian process is one of many forms of prior distribution with this property. In
| conventional | statistics | terms, | (3) is a nonparametric | regression | model. |     |
| ------------ | ---------- | ------ | ---------------------- | ---------- | ------ | --- |
Again consider calibration with an infinite number of observations spread over the subspace
X . Since the model is nonparametric and can adapt to any possible form of δ(·) we will
obs
learn the true system function ζ(x) for all x ∈ X . There is therefore no difficulty with
obs
interpolation; the posterior distribution of ζ(x 0 ) converges to the true value with increasing
certainty for all x ∈ X . However, this does not necessarily mean that we can learn the
|             |             | 0 obs      |                    |           |     |      |
| ----------- | ----------- | ---------- | ------------------ | --------- | --- | ---- |
| true values | of physical | parameters | or extrapolate     | reliably. |     |      |
| We can      | rewrite (2) | as         |                    |           |     |      |
|             |             |            | δ(x) = ζ(x)−η(x,θ) | .         |     | (16) |
Although we may learn reality ζ(·) perfectly, for any value of θ there is a δ(·) given by (16)
that agrees perfectly with that reality. There is redundancy in the model; ζ(·) is identifiable
fromobservations,butθ andδ(·)arenot. Calibrationproducesajointposteriordistribution
for θ and δ(·) but as the sample size increases we become more and more certain that θ and
| δ(·) lie in | the manifold |                |               |         |             |      |
| ----------- | ------------ | -------------- | ------------- | ------- | ----------- | ---- |
|             |              | M ζ ={(θ,δ(·)) | : η(x,θ)+δ(x) | = ζ(x); | x ∈ X obs } | (17) |
defined by the true physical system function ζ(·) and equation (16). All values of θ can be
found on that manifold and so the marginal posterior distribution of θ is not degenerate.
Even with an infinite quantity of observational data we cannot learn θ precisely.
Figure 7 shows the confounding between θ and δ(·) in the Simple Machine example for the
case of the unconstrained prior with n = 61. Figure 7(c) shows the posterior distribution
for ζ(·), obtained by plotting a subsample of the MCMC sample realisations from this
distribution. We see that after 61 observations we have effectively learned ζ(·) over the
range of the data with very little posterior uncertainty. Increasing n would simply make
the distribution even tighter and eventually degenerate. Figure 7(b) shows the posterior
distribution of δ(·), obtained in the same way by plotting MCMC samples. We see that
even with 61 observations we have by no means learnt the true model discrepancy function,
and increasing n would not change this plot appreciably. Even with an infinite amount
of data we cannot learn δ(·) because it is not identifiable. Figure 7(a) plots the posterior
17

Figure 7: Confounding between θ and δ(x) for the unconstrained prior and n = 61. a)
Posterior density of θ showing the color coding of samples from light green (low θ values)
to dark blue (high θ values). b) Posterior ensembles of the model-discrepancy δ(x) color
coded by the value of θ. Red dashed line shows the true δ(x). c) Posterior ensembles of the
true process ζ(x) color coded by the value of θ. d) Close-up of c), red dashed line shows
the true ζ(x).
18

density of θ and again this will not become appreciably narrower with more data. To show
the confounding between θ and δ(·), the MCMC sample realisations of δ(·) in panel (b) are
coloured withgreenwhen they are accompaniedby low sampled values ofθ, shading to blue
wherethey areaccompanied byhigh valuesofθ. Thecolour-codingis shownbyshadingthe
density of θ in panel (a). We see a clear colour gradient in panel (b), with high trajectories
for δ(·) corresponding to low values of θ, and vice versa. This is the manifold M for the
ζ
Simple Machine; when θ is lower, the simulator predictions θx are low and in order for the
predicted ζ(x) to agree with the observations (16) says that δ(x) must be higher. Figure
7(d) shows part of the posterior distribution shown in panel (c), magnified so that we can
see the realisations, which have also been colour-coded in the same way. We do not see
a clear colour gradient in this distribution, showing that accurate interpolation of ζ(·) is
obtained for all θ values across the manifold.
Returning to the general case, all points on M have equal likelihood and the posterior
ζ
distribution is determined here completely by the prior distribution. The posterior density
will be high for the true values of θ and δ(·) only if those values have high prior density
relative to other solutions of (16). With a finite sample size, the posterior distribution is
not degenerate on M but concentrates increasingly around this set at n increases. We now
ζ
distinguish between two types of prior distributions.
Case 1. Weak prior information about θ and a diffuse, zero-mean prior distribution for
δ(·).
This was the approach used in Kennedy and O’Hagan (2001). In this case the posterior
distribution will be rather flat over the set of (θ,δ(·)) pairs that give functions ζ(·) which
fit the observations, but will generally assign more probability to pairs where δ(x) is nearer
zero for x ∈ X since the prior mean of δ(x) is zero. As a result, the posterior distribution
obs
ofθ willcentrearounda‘posteriorbestfit’valuethatissimilartoθˆ. Theposteriorvariance
of θ will not tend to zero but may not be large enough for credible intervals to cover the
true physical θ value. A similar situation holds for extrapolation. For x sufficiently far from
X the posterior distribution of δ(x) will be almost the same as the prior distribution, and
obs
in particular will have zero mean. Therefore extrapolation will be centred on η(x,θ), with
θ set at its posterior best fit value, and so will again be biased. The posterior variance of
ζ(x) will not tend to zero, but again may not be large enough for credible intervals to cover
the true value.
The unconstrained prior in the Simple Machine example corresponds to Case 1 and we see
these theoretical findings confirmed in the example. In particular, the posterior mean of
θ is 0.533, relatively close to the least squares fit value 0.565 from the analysis without
19

Figure8: Confoundingbetweenθandδ(x)fortheconstrainedpriorandn = 61. a)Posterior
density of θ showing the color coding of samples from light green (low θ values) to dark blue
(high θ values). b) Posterior ensembles of the model-discrepancy δ(x) color coded by the
value of θ. Red dashed line shows the true δ(x). c) Posterior ensembles of the true process
ζ(x) color coded by the value of θ. d) Close-up of c), red dashed line shows the true ζ(x).
20

model discrepancy and in this instance is even further from the true physical value of
0.65. The posterior distribution of θ does not become degenerate with increasing data, but
nevertheless in this example the posterior credible interval does not come close to including
the true value. The nonparametric prior distribution allows accurate inference about ζ(x)
within the range of the data (interpolation) but extrapolation is again poor.
Case 2. Realistic prior information about δ(·) and/or θ.
Stronger prior information will in general lead to a tighter posterior distribution over M .
ζ
Of course, if that information is wrong in the sense that it assigns low prior probability to
the true (θ,δ(·)) pair relative to other points on M , then that posterior distribution may
ζ
again fail to cover the true values. The more accurate the prior information, in the sense
of assigning relatively high prior probability to the true (θ,δ(·)) pair, the closer posterior
estimates will be to those true values and the greater the chance of posterior credible
intervals covering the true values. Notice that this does not mean that in order to get good
posteriorinferencewehavealmosttoknowthetruevaluesa priori. Thedatawillreducethe
space of plausible (θ,δ(·)) pairs, ultimately to M given enough data, and we only require
ζ
the prior information to favour the true values over other pairs in that plausible space.
However, although we can hope to learn about the true physical parameter θ, accurate
extrapolation is more challenging. The posterior distribution of ζ(x ) for x outside the
0 0
observed data now depends on the prior distribution of δ(x ) conditional on what we have
0
learnt about δ(x) in the range of the data.
In the Simple Machine example, the constrained prior is intended to provide the kind of
realistic prior information which might be available in a real example, and so corresponds
to Case 2. Figure 8 shows the same information for this case as Figure 7 does for the un-
constrained prior. Comparing the two figures, we see that panels (c) and (d) are essentially
the same in both cases, showing that we learn about ζ(·) over the range of the data for any
nonparametric model discrepancy prior, and that there is no posterior correlation with θ.
In panels (a) and (b) the shading again illustrates the strong posterior correlation between
θ and δ(·), but now the posterior distribution of θ in Figure 8(a) is quite different from
that in Figure 7(a). It is centred close to the true physical value of 0.65 and comfortably
includes that value. Figure 8(b) provides the explanation because we see here the effect of
the prior constraints. The posterior distribution of δ(·) is now quite tightly concentrated
on functions that have the right properties and covers the true model discrepancy function
(shown in red) over this range.
However, even with this constrained prior, extrapolation to x = 6 does not capture the
0
truevalueofζ(6), as wesawin Figure5. Figure9 showswhat ishappeningin thisexample.
21

Figure 9: Posterior ensembles of the model-discrepancy, δ(x), at both observation points
and prediction points for the constrained case with n = 61.
Assoonasx issufficientlyfarfrom4(relativetothecorrelationhyperparameterψ)sothat
0
the δ(x ) is independent of δ(4), the posterior distribution of δ(x ) will be the same as its
0 0
prior distribution, which is centred on zero in this case. So although we are quite accurately
capturing the simulator output term θx for the true physical value of θ the observations
0
and the prior distribution have not enabled us to learn about the model discrepancy at
x = 6.
0
Inordertoobtainrealisticextrapolationweneedrealisticpriorinformationaboutδ(·),both
in the range of the data and out to the control variable values that we wish to predict.
5 Discussion
We have shown, through a simple numerical example and from general theoretical argu-
ments, that calibration without any explicit recognition of model discrepancy is dangerous
and leads to poor posterior inference about calibration parameters and poor predictive in-
ference. However, simply introducing model discrepancy with weak prior information, as
was done in Kennedy and O’Hagan (2001), is only a partial remedy. It can give accu-
rate interpolation but does not enable learning about physical parameters or extrapolation.
Wherever there is interest in learning about the values of physical parameters, or in extrap-
olating to contexts outside those for which we have observations of the physical system, it
is important to incorporate the best and most realistic prior information available about
the parameters and the model discrepancy function.
22

We model the model discrepancy as an additive correlated error term in this paper (a
natural approach for the Simple Machine). Other approaches are of course possible, in fact
Kennedy and O’Hagan (2001) included a multiplicative model error term as well although
that approach has not been widely adopted in practice. Furthermore, the Gaussian Process
is not the only way to model a model discrepancy function, although in our view it is one
of the more flexible and convenient tools.
InourSimpleMachineexample, theconstrainedpriorintroducedrealisticpriorinformation
about the nature of the model discrepancy. Without giving any specific prior information
aboutthemagnitudeofmodeldiscrepancy(whichmightinpracticebeavailable),wesimply
constrainedtheshapeofδ(·)tobeconvexanddecreasingfromδ(0) = 0. Thepriorinforma-
tionreflectedthephysicaldefinitionoftheparameterθ asthegradientofthetrueprocessat
the origin. We found that constraining the model discrepancy function in this way enabled
realistic inference about θ and about δ(x) for x in the range of the data, i.e. x ∈ [0.2,4].
However, the prior information was not enough to enable good extrapolation just a short
distance from those data, at x = 6. We could have added further constraints of the form
δ(cid:48)(x) < 0 for larger x values, but although this would ensure that the posterior mean of
δ(6) did not return to zero it would stay close to δ(4) and so would have limited value for
extrapolation in practice. Alternative Gaussian process models for the model discrepancy
might be considered that would more naturally express a prior belief that the magnitude
of the model discrepancy should increase with x. For instance, the posterior mean of δ(·)
would not return zero as we extrapolate away from x = 4 if the prior discrepancy model
were a Gaussian random walk process, and the increasing variance of extroplation in this
case would also be more realistic. It is tempting to introduce a drift into such a model
with a negative mean for the increments, to be estimated from the data, but this would
be confounded with θ and would compromise the latter’s physical meaning. A model such
as the localised regression model of O’Hagan (1978) could also be considered. The Simple
Machine example serves not only to illustrate the dangers of failing to acknowledge model
discrepancy but also to show that realistic modelling of model discrepancy is a challenge.
TheSimpleMachineexample,albeitaverysimplesimulator,doesagoodjobofbringingout
the issues we wished to convey in this paper, without adding unnecessary detail. In more
complicated calibration/inverse problems the same issues of confounding between model
discrepancy and parameters will arise. In addition, more complicated simulators bring
even more challenges both computational and by introducing other sources of uncertainty
(e.g. emulator error and discretization error) that need to be addressed in concert with
model discrepancy and parameter uncertainty. How well these other sources of uncertainty
are distinguishable from model discrepancy is not entirely clear and is subject to further
research. For example, discretization/numeric error may not be formally distinguishable
from model discrepancy. However, this source of error is often well understood and such
23

prior information may help to separate it from model discrepancy. Currently, discretization
error is rarely characterized in a probabilistic way; a notable exception is Chkrebtii et al.
(2014).
Prior information about physical parameters can be included, and there are formal tech-
niques of elicitation which can be deployed to express the knowledge of scientists or other
experts as probability distributions. However, such information will generally add little
because the essence of calibration is generally to learn about parameters whose values are
poorly known a priori. We believe that formulating prior information about model discrep-
ancy is the key to realistic calibration. In most cases modellers have some idea about what
physics or processes the simulator is missing, and we need to use the best judgements of
modellers and model users about how the simulator’s deficiencies will translate into model
discrepancy. However, this is a much more difficult task than eliciting prior distributions
for physical parameters. We have illustrated one approach through conditioning a simple
Gaussian process, but we have also discussed alternative models for the Simple Machine
example which might be able to model the prior knowledge more realistically, and in partic-
ular might enable better extrapolation. Prior information can take many forms and other
prior modelling approaches will undoubtedly be needed for other contexts. Research is
needed into tools for formulating prior knowledge about model discrepancy, and in view of
theimportanceofcalibratingsimulatorswearguethatthedevelopmentofsuchtoolsshould
be a priority area for research in this field.
It must also be recognised that however well we tackle the calibration problem we cannot
ever learn the true values of physical parameters, or predict the true process in regions
outside X , where we have no observational data, to arbitrary accuracy no matter how
obs
many observations we make for x ∈ X . The calibration parameters and the model
obs
discrepancy function are not identifiable and the accuracy of such inferences is limited by
the strength and accuracy of prior information over the manifold M defined by (17). This
ζ
is a fundamental limitation to the use of mechanistic models.
When prior knowledge is available about what the simulator is missing, one might argue
that such information should then be incorporated in the simulator rather than using it
to inform a prior distribution on model discrepancy. While changing the simulator may
be the right thing to do in many cases, there are also many situation where that is not
possible or even advisable. Firstly, it may not be practical to further complicate simulators
that take days or weeks to evaluate for one input setting. Secondly, prior knowledge is
sometimes of a more qualitative nature which is not easy to model. For example, the prior
knowledge that our simulator for the Simple Machine “does not account for losses” is not
readily converted into a mathematical form. Thirdly, the available prior knowledge may be
uncertain or conflicting (e.g. from different experts). Then rather than putting all our eggs
24

inonebasketbychoosingoneofthepossibilitieswetakethisuncertaintyintoaccountinour
priordistributionformodeldiscrepancy. Weemphasizethatwearecertainlynotadvocating
ignoring opportunities to improve simulators. On the contrary, modelling is fundamentally
an iterative process. By challenging models with observational data we learn about their
deficienccies and this information may help the modeller to identify the next improvements
to the simulator. It is our view that recognising the existence of model discrepancy, and
carefully characterising prior information about the nature of the discrepancy, is not only
essential for scientific learning about physical parameters and for extrapolation, it is also
| an  | intrinsic | part of | this iteration. |     |     |     |     |
| --- | --------- | ------- | --------------- | --- | --- | --- | --- |
Here the famous quote of George E. Box comes to mind: “Essentially, all models are wrong,
but some are useful” (Box and Draper, 1987). But a model that is wrong can only be
useful if we acknowledge the fact that it is wrong. We argue that model discrepancy is an
important part of uncertainty quantification and must not be ignored, even though it may
| be  | hard to | account | for. |     |     |     |     |
| --- | ------- | ------- | ---- | --- | --- | --- | --- |
Acknowledgements
This material was based upon work partially supported by the National Science Foundation
under Grant DMS-1127914 to the Statistical and Applied Mathematical Sciences Institute.
Any opinions, findings, and conclusions or recommendations expressed in this material
are those of the authors and do not necessarily reflect the views of the National Science
Foundation.
| A   | Analysis |     | without | Model | discrepancy |     |     |
| --- | -------- | --- | ------- | ----- | ----------- | --- | --- |
For the linear model in (7) and the prior p(θ,σ2) ∝ σ−2, the posterior distribution of θ is
|         |     |               |       |              |        | (cid:15)  | (cid:15) |
| ------- | --- | ------------- | ----- | ------------ | ------ | --------- | -------- |
| related | to  | the Student’s | t n−1 | distribution | in the | following | way:     |
(cid:124) X)1/2(θ−θˆ)
(X
∼ t (18)
n−1
S
|       | θˆ= | (cid:124) | (cid:124) | 1    | (Z−Xθˆ) | (cid:124) (Z−Xθˆ). |     |
| ----- | --- | --------- | --------- | ---- | ------- | ------------------ | --- |
| where |     | (X X)−1X  | Z and     | S2 = |         |                    |     |
n−1
25

| B   | MCMC |     | methods |     |     | for | analysis |     | with Model |     | Discrepancy |     |
| --- | ---- | --- | ------- | --- | --- | --- | -------- | --- | ---------- | --- | ----------- | --- |
For the analysis that accounts for model-discrepancy (MD) we obtain approximate samples
from the posterior via a Gibbs sampler with a Metropolis-Hastings step for the correlation
lengthψ. Herewegivethefullconditionaldistributionsforboththeunconstrainedapproach
(Appendix B.1) and the constrained approach (Appendix B.2). First we establish some
| common |     | notation. |     |     |     |     |     |     |     |     |     |     |
| ------ | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Notation:
| Z:  | Observations. |     |        | n dim.        | vector, | n   | = 11,  | 31 or   | 61.     |       |     |     |
| --- | ------------- | --- | ------ | ------------- | ------- | --- | ------ | ------- | ------- | ----- | --- | --- |
| x:  | Locations     |     | of the | observations. |         |     | n dim. | vector, | n = 11, | 31 or | 61. |     |
(cid:124)
δ o : MD at points, x o = (0.2,0.96,1.72,2.48,3.24,4.00) . n o = 6 dim. vector.
| δ   | : MD        | at           | the remaining |                | locations,     |         | x .          | n =    | n−n dim. | vector. |         |     |
| --- | ----------- | ------------ | ------------- | -------------- | -------------- | ------- | ------------ | ------ | -------- | ------- | ------- | --- |
|     | r           |              |               |                |                |         | r            | r      | o        |         |         |     |
| δ   | : MD        | at           | additional    | prediction     |                | points. |              | n dim. | vector.  |         |         |     |
|     | p           |              |               |                |                |         |              | p      |          |         |         |     |
| δ   | =           | (δ(cid:48)(x | ),δ(cid:48)(x | )) (cid:124) : | Constrained    |         | case         | only.  | x = 0.5, | x =     | 1.5     |     |
|     | q           | 1            |               | 2              |                |         |              |        | 1        | 2       |         |     |
|     | Derivatives |              | of            | MD,            | for inequality |         | constraints. |        | n =      | 2 dim.  | vector. |     |
q
(cid:124)
| δ   | =   | (δ(0),δ(cid:48)(0)) |     | : Constrained |     | case | only. |     |     |     |     |     |
| --- | --- | ------------------- | --- | ------------- | --- | ---- | ----- | --- | --- | --- | --- | --- |
c
|     | MD  | and | its derivatives, |     | for | equality |     | constraints. | n   | = 2 dim. | vector |     |
| --- | --- | --- | ---------------- | --- | --- | -------- | --- | ------------ | --- | -------- | ------ | --- |
c
We sample the posterior distributions of δ and δ (in the constrained case) and the δ is
|     |     |     |     |     |     |     |     | o   | q   |     |     | p   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
sampled simultaneously for convenience. The δ vector is not sampled and the δ vector is
|     |       |        |             |     |      |       |     | c   |                  |     | r       |     |
| --- | ----- | ------ | ----------- | --- | ---- | ----- | --- | --- | ---------------- | --- | ------- | --- |
| set | equal | to the | conditional |     | mean | given | δ o | .   |                  |     |         |     |
|     |       |        |             |     |      |       |     |     | (cid:0) 0,σ2Λ(ψ) |     | (cid:1) |     |
Thejointpriordistributionofδ o ,δ r ,δ p ,δ q andδ c isN whereΛ(ψ)iscalculated
using the Gaussian correlation function and ψ represents correlation length. Partitions of
Λ(ψ) and subsequent conditional matrices will be denoted with o,r,p,q,c as needed. Let
|     | (σ2,ψ,σ2). |     |     |     | (cid:2) | (cid:3) |     |     |     |     |     |     |
| --- | ---------- | --- | --- | --- | ------- | ------- | --- | --- | --- | --- | --- | --- |
θ = The notation “ X ” stands for “the probability density function of X”.
(cid:15)
| B.1        | Unconstrained |             |     |     | GP prior        |            |          |           |          |          |     |      |
| ---------- | ------------- | ----------- | --- | --- | --------------- | ---------- | -------- | --------- | -------- | -------- | --- | ---- |
| A complete |               | formulation |     | of  | the model       |            | is the   | following |          |          |     |      |
|            |               |             |     | Z|δ | ,θ ∼            | N(Xθ+H(ψ)δ |          |           | ,σ2I)    |          |     |      |
|            |               |             |     |     | o               |            |          | o         | (cid:15) |          |     |      |
|            |               |             |     |     |                 | (cid:0)    |          | (cid:1)   |          |          |     |      |
|            |               |             |     | δ   | |θ ∼            | N 0,σ2Λ(ψ) |          |           |          |          |     |      |
|            |               |             |     |     | o               |            |          | o,o       |          |          |     |      |
|            |               |             |     |     | (cid:2) (cid:3) |            |          |           |          |          |     |      |
|            |               |             |     |     | θ ∝             | 1, σ2      | ∼ IG(a   | ,b        | ), σ2 ∼  | IG(a,b), |     |      |
|            |               |             |     |     |                 |            | (cid:15) | (cid:15)  | (cid:15) |          |     |      |
|            |               |             |     |     | ψ ∼             | trGamma    |          | (a        | ,b )     |          |     | (19) |
|            |               |             |     |     |                 |            | (0,4)    | ψ         | ψ        |          |     |      |
26

where trGamma denotes the Gamma distribution truncated to the interval (0,4). The
(0,4)
matrixH(ψ)istheidentitymatrixfortherowscorrespondingtox andequaltoΛ(ψ) Λ(ψ)−1
o r,o o,o
for the other rows, i.e. the conditional mean of δ given δ .
r o
Note that for high values of ψ the covariance matrix Λ(ψ) becomes numerically singular.
Also, θ and δ mix very slowly which is not surprising since there is an non-identifiability
o
issue between these parameters. To deal with this we jointly sample θ, δ and δ .
o p
The joint full conditional distribution of θ,δ
o
and δ
p
given Z and θ is N(Σ(cid:101) −1m,Σ(cid:101) −1) where
 
m =   σ 1 1 (cid:15) 2 H X (cid:124) (cid:124) Z Z   and Σ(cid:101) = (cid:32) σ 1 (cid:15) 2 X (cid:124) X σ 1 (cid:15) 2 X (cid:124) A (cid:33) (20)
σ (cid:15) 2  1 A (cid:124) X 1 A (cid:124) A+ 1 Λ−1
0 σ (cid:15) 2 σ (cid:15) 2 σ2 op,op
np
(cid:16) (cid:17)
where A = H 0 . Note that both H and Λ depend on ψ but that is omitted
n×(no+np)
from the notation here for clarity. By utilizing formulas for the inverse of a partitioned
matrixs and the Sherman-Morrison-Woodbury formula (twice) we only need inverses of
matrices of size n
o
×n
o
= 6×6 to calculate Σ(cid:101) −1.
The full conditional distributions of the variances σ2 and σ2 are
(cid:15)
(cid:18) (cid:19)
n 1
σ2|Z,δ ,θ,σ2,ψ ∼ IG a+ o , b+ ||δ ||2 (21)
o (cid:15) 2 2 o Λ(ψ)− o, 1 o
(cid:18) (cid:19)
n 1
σ2|Z,δ ,θ,σ2,ψ ∼ IG a + , b + ||Z−Xθ−H(ψ)δ ||2 (22)
(cid:15) o (cid:15) 2 (cid:15) 2 o
We need a Metropolis-Hastings step for ψ. The full conditional distribution of ψ is
(cid:26) (cid:27)
(cid:2) ψ|Z,δ ,θ,σ2,σ2(cid:3) ∝ 1 exp − 1 ||δ ||2
o (cid:15) |Λ(ψ) o,o |1/2 2σ2 o Λ(ψ)− o, 1 o
(cid:26) (cid:27)
1
×exp − ||Z−Xθ−H(ψ)δ ||2 ψa ψ −1e−b ψ ψ
2σ2 o
(cid:15)
Let ω = log(ψ). Let ωt−1 be the last sample for ω and let ω∗ be the new proposed value,
sampled from N(ωt−1,τ2) truncated above by log(4), where τ2 is set in advance. We accept
the proposed value with probability min(1,r) where
1 (cid:16)(cid:12) (cid:12)(cid:17) 1 (cid:16)(cid:12) (cid:12)(cid:17)
log(r) = log (cid:12)Λ(eωt−1 ) (cid:12) − log (cid:12)Λ(eω∗ ) (cid:12) +(ω∗−ωt−1)a −(eω∗ −eωt−1 )b
2 (cid:12) o,o(cid:12) 2 (cid:12) o,o(cid:12) ψ ψ
1 (cid:16) (cid:17)
− δ (cid:124) Λ(eω∗ )−1−Λ(eωt−1 )−1 δ
2σ2 o o,o o,o o
1 (cid:12)(cid:12) (cid:12)(cid:12)2 1 (cid:12)(cid:12) (cid:12)(cid:12)2
− (cid:12)(cid:12)Z−Xθ−H(eω∗ )δ (cid:12)(cid:12) + (cid:12)(cid:12)Z−Xθ−H(eωt−1 )δ (cid:12)(cid:12) . (23)
2σ2 (cid:12)(cid:12) o(cid:12)(cid:12) 2σ2 (cid:12)(cid:12) o(cid:12)(cid:12)
(cid:15) (cid:15)
27

| B.2 | Constrained |     | GP prior |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
We used a similar Gibbs sampler for the case a constrained GP prior on the model discrep-
ancy, except we condition on δ = 0 up front and need to sample the δ vector (the vector
|     |     |     |     | c   |     |     |     |     |     | q   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ofconstrainedmodeldiscrepancy). Thepriorconditionaldistributionofδ , δ , δ , δ given
|     |                         |     |               |     |     |     |     |     |     | o r | p q |
| --- | ----------------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| δ = | 0 is N (cid:0) 0,σ2Σ(ψ) |     | (cid:1) where |     |     |     |     |     |     |     |     |
c
|     |     | Σ(ψ) | = Λ(ψ) |           | −Λ(ψ) |     | Λ(ψ)−1Λ(ψ) |     | .      |     |     |
| --- | --- | ---- | ------ | --------- | ----- | --- | ---------- | --- | ------ | --- | --- |
|     |     |      |        | orpq,orpq |       |     | orpq,c     | cc  | c,orpq |     |     |
TheΛ(ψ)covariancematrixiscalculatedbyusingtheGaussiancorrelationfunctionc(x ,x )
1 2
in (10) and the covariance between derivatives of δ(x) when appropriate:
|            |             |     |        |          |        |            | (cid:26)           |     | )2(cid:27) |            |      |
| ---------- | ----------- | --- | ------ | -------- | ------ | ---------- | ------------------ | --- | ---------- | ---------- | ---- |
|            |             |     |        |          | 2(x    | −x         | ) (x               | −x  |            |            |      |
|            | Cov(δ1(x    |     | ),δ(x  | )) = −σ2 |        | 1 2        | exp −              | 1   | 2          |            | (24) |
|            |             |     | 1 2    |          |        |            |                    |     |            |            |      |
|            |             |     |        |          |        | ψ2         |                    | ψ2  |            |            |      |
|            |             |     |        |          |        | (cid:26)   | )2(cid:27)(cid:18) |     |            | )2(cid:19) |      |
|            |             |     |        |          | 2      |            | (x −x              |     | 2(x −x     |            |      |
|            | Cov(δ1(x    |     | ),δ1(x | )) = σ2  | exp    | −          | 1 2                | 1−  | 1          | 2          | (25) |
|            |             | 1   | 2      |          |        |            |                    |     |            |            |      |
|            |             |     |        |          | ψ2     |            | ψ2                 |     | ψ2         |            |      |
| A complete | formulation |     | of the | model    | is the | following: |                    |     |            |            |      |
,σ2I)
|     | Z|δ o ,δ | c = 0,θ | ∼ N(Xθ+H(ψ)δ |     | o   |     |     |     |     |     |     |
| --- | -------- | ------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:15)
|     |             |         | (cid:0) |         | Σ(ψ)−1δ   | ,σ2(Σ(ψ) |     |       | Σ(ψ)−1Σ(ψ) |     | (cid:1) |
| --- | ----------- | ------- | ------- | ------- | --------- | -------- | --- | ----- | ---------- | --- | ------- |
|     | δ o |δ q ,δ | c = 0,θ | ∼ N     | Σ(ψ) oq |           | q        | oo  | −Σ(ψ) | oq         |     | qo )    |
|     |             |         |         |         | qq        |          |     |       |            | qq  |         |
|     | δ |δ        | = 0,θ   | ∼ trN   |         | (0,σ2Σ(ψ) |          | )   |       |            |     |         |
|     | q           | c       |         | (−∞,0)  |           | qq       |     |       |            |     |         |
(cid:2) (cid:3)
|     |     | θ   | ∝ 1,        | σ2 ∼     | IG(a     | ,b ),    | σ2 ∼ IG(a,b), |     |     |     |      |
| --- | --- | --- | ----------- | -------- | -------- | -------- | ------------- | --- | --- | --- | ---- |
|     |     |     |             | (cid:15) | (cid:15) | (cid:15) |               |     |     |     |      |
|     |     |     | ψ ∼ trGamma |          | (a       | ,b )     |               |     |     |     | (26) |
|     |     |     |             |          | (0,4)    | ψ ψ      |               |     |     |     |      |
The matrix H(ψ) is the identity matrix for the rows corresponding to x and equal to
o
Σ(ψ) Σ(ψ)−1 for the other rows, i.e. δ is set equal to its conditional mean given δ .
|     | r,o o,o |     |     |     | r   |     |     |     |     |     | o   |
| --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Unlike in the unconstrained case we update the δ vectors and θ separately. The full condi-
|     |     | (cid:2) |     |     | (cid:3) |     |     |     |     |     |     |
| --- | --- | ------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- |
tional distribution δ ,δ ,δ |Z,δ = 0,θ is normal with covariance matrix and mean
|     |      | o       | p q      | c              |            |     |                |                 |     |          |      |
| --- | ---- | ------- | -------- | -------------- | ---------- | --- | -------------- | --------------- | --- | -------- | ---- |
|     |      |         | (cid:32) |                |            |     |                |                 |     | (cid:33) |      |
|     |      |         |          | (cid:124) (σ2I | +σ2HΣ      |     | (cid:124) )−1H |                 |     |          |      |
|     |      |         |          | H              |            |     | H              | 0               |     |          |      |
|     | Σ˜ = | σ2Σ−σ4Σ |          | (cid:15)       |            | oo  |                | no×(np+nq)      |     | Σ        | (27) |
|     |      |         |          |                | 0          |     |                | 0               |     |          |      |
|     |      |         |          |                | (np+nq)×no |     |                | (np+nq)×(np+nq) |     |          |      |
 
Σ˜
oo
1
|     | µ˜ = | Σ˜ | H  | (cid:124) (Z−Xθ) | .   |     |     |     |     |     | (28) |
| --- | ---- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- | ---- |
 po
σ2
(cid:15) Σ˜
qo
where Σ is the rows and columns of Σ that correspond to δ , i.e. the covariance matrix of
|     | oo  |     |     |     |     |     |     | o   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
δ |δ = 0,θ. The dependence of H and Σ on ψ has been omitted from the notation. Again,
o c
by using the Sherman-Morrison-Woodbury formula we only need to calculate inverses of
28

| matrices  | of size | 6×6.    |        |        |         |     |     |     |     |     |     |
| --------- | ------- | ------- | ------ | ------ | ------- | --- | --- | --- | --- | --- | --- |
| We update | δ , δ   | and δ   | in two | steps. |         |     |     |     |     |     |     |
|           | o       | p       | q      |        |         |     |     |     |     |     |     |
|           |         | (cid:2) |        |        | (cid:3) |     |     |     |     |     |     |
Step 1: Sample δ |δ ∈ Q,Z,δ = 0,θ , where Q = (−∞,0)×(−∞,0). We do this one
|         |            | q q |     | c   |     |     |     |     |     |     |     |
| ------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| element | at a time: |     |     |     |     |     |     |     |     |     |     |
,Σ˜
| 1. Sample | d   | ∼ trN  | (µ˜      |        | )     |       |        |      |       |       |          |
| --------- | --- | ------ | -------- | ------ | ----- | ----- | ------ | ---- | ----- | ----- | -------- |
|           | 2   | (−∞,0) |          | q,2    | qq,22 |       |        |      |       |       |          |
|           |     |        | (cid:16) |        |       |       |        |      |       |       | (cid:17) |
| 2. Sample | d   | ∼ trN  |          | µ˜ +Σ˜ |       | /Σ˜   | (d −µ˜ | ),Σ˜ |       | −Σ˜2  | /Σ˜      |
|           | 1   | (−∞,0) |          | q,1    | qq,12 | qq,22 | 2      | q,2  | qq,11 | qq,12 | qq,22    |
Operationally, if the mean µ˜ is negative we sample the normal distribution until we get
q,j
a negative number, otherwise we use the rejection sampling algorithm of Robert (1995).
|     |     | (cid:2) |     |     |     | (cid:3) |     |     |     |     |     |
| --- | --- | ------- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
Step 2: Sample δ ,δ |δ = d,δ = c,Z,θ where d = (d ,d ) (cid:124) from step 1. This
|              |           | o    | p q  |      | c        |          |     |     | 1   | 2   |     |
| ------------ | --------- | ---- | ---- | ---- | -------- | -------- | --- | --- | --- | --- | --- |
| distribution | is normal | with | mean | and  | variance |          |     |     |     |     |     |
|              |           |      |      |      | +Σ˜      | Σ˜−1(d−m |     |     |     |     |     |
|              |           |      |      | µ¯ = | m op     | op,q     |     | q ) |     |     |     |
q,q
|     |     |     |     | Σ¯ = | Σ˜    | −Σ˜  | Σ˜−1Σ˜ |      |     |     |     |
| --- | --- | --- | --- | ---- | ----- | ---- | ------ | ---- | --- | --- | --- |
|     |     |     |     |      | op,op | op,q | q,q    | q,op |     |     |     |
Other parameters:
The full conditional distribution of θ is normal with mean and variance
|     | µ   | = (X (cid:124) | X)−1X | (cid:124) (Z−H(ψ)δ |     | )   | and | σ2 = | σ2(X     | (cid:124) X)−1 | .   |
| --- | --- | -------------- | ----- | ------------------ | --- | --- | --- | ---- | -------- | -------------- | --- |
|     |     | θ              |       |                    |     | o   |     | θ    | (cid:15) |                |     |
The full conditional distributions of the variances σ2 and σ2 are the following:
(cid:15)
|     |          |     |          |     | (cid:18) | n +n       |            | 1         | (cid:12) (cid:12) (cid:104)δ (cid:105)(cid:12) | (cid:12) 2            | (cid:19) |
| --- | -------- | --- | -------- | --- | -------- | ---------- | ---------- | --------- | ---------------------------------------------- | --------------------- | -------- |
|     | σ2|Z,δ   |     | ,θ,σ2,ψ  |     |          | o          | q          |           | (cid:12) (cid:12)                              | (cid:12) (cid:12)     |          |
|     |          | ,δ  |          | ∼   | IG a+    |            | ,          | b+        | o                                              |                       |          |
|     |          | o q | (cid:15) |     |          | 2          |            | 2         | (cid:12)(cid:12) δ                             | (cid:12)(cid:12) Σ− 1 |          |
|     |          |     |          |     |          |            |            |           | q                                              | oq ,oq(ψ)             |          |
|     |          |     |          |     | (cid:18) | n          | 1          |           |                                                |                       | (cid:19) |
|     | σ2|Z,δ   |     | ,θ,σ2,ψ  |     |          |            |            |           |                                                | ||2                   |          |
|     |          | ,δ  |          | ∼   | IG a     | + ,        | b +        | ||Z−Xθ−Hδ |                                                |                       | .        |
|     | (cid:15) | o q |          |     |          | (cid:15) 2 | (cid:15) 2 |           |                                                | o                     |          |
WedoaMetropolis-Hastingsstepforψand,asbefore,weuseanormalproposaldistribution
for ω = log(ψ). We accept a proposed value ω∗ over the last value ωt−1 with probability
29

| min(1,r) | where |                  |     |                    |                  |     |                  |     |     |
| -------- | ----- | ---------------- | --- | ------------------ | ---------------- | --- | ---------------- | --- | --- |
|          | 1     | (cid:16)(cid:12) |     | (cid:12)(cid:17) 1 | (cid:16)(cid:12) |     | (cid:12)(cid:17) |     |     |
log(r) = log (cid:12)Σ(eωt−1 ) (cid:12) − log (cid:12)Σ(eω∗ ) (cid:12) +(ω∗−ωt−1)a −(eω∗ −eωt−1 )b
|     |     | (cid:12)                   | oq,oq(cid:12)              |       | (cid:12)               | oq,oq(cid:12)                |                              | ψ                      | ψ   |
| --- | --- | -------------------------- | -------------------------- | ----- | ---------------------- | ---------------------------- | ---------------------------- | ---------------------- | --- |
|     | 2   |                            |                            | 2     |                        |                              |                              |                        |     |
|     |     | 1 (cid:104)δ               | (cid:105)(cid:124)(cid:16) |       |                        |                              | (cid:17)(cid:104)δ (cid:105) |                        |     |
|     |     | −                          | 0 Σ(eω∗                    | )−1   | −Σ(eωt−1               | )−1                          | 0                            |                        |     |
|     |     | δ                          |                            | oq,oq |                        | oq,oq                        | δ                            |                        |     |
|     |     | 2σ2                        | q                          |       |                        |                              | q                            |                        |     |
|     |     | 1 (cid:12)(cid:12)         |                            |       | (cid:12)(cid:12)2      | 1 (cid:12)(cid:12)           |                              | (cid:12)(cid:12)2      |     |
|     |     | (cid:12)(cid:12)Z−Xθ−H(eω∗ |                            |       | (cid:12)(cid:12)       | (cid:12)(cid:12)Z−Xθ−H(eωt−1 |                              | (cid:12)(cid:12)       |     |
|     |     | −                          |                            |       | )δ o(cid:12)(cid:12) + |                              |                              | )δ o(cid:12)(cid:12) . |     |
|     |     | 2σ2 (cid:12)(cid:12)       |                            |       |                        | 2σ2 (cid:12)(cid:12)         |                              |                        |     |
|     |     | (cid:15)                   |                            |       |                        | (cid:15)                     |                              |                        |     |
References
| Adler, | R. J. | (2010), The | Geometry | of  | Random | Fields, | SIAM. |     |     |
| ------ | ----- | ----------- | -------- | --- | ------ | ------- | ----- | --- | --- |
Apley, D. W., Liu, J., and Chen, W. (2006), “Understanding the Effects of Model Uncer-
tainty in Robust Design With Computer Experiments,” Journal of Mechanical Design,
128, 945–958.
Arhonditsis, G. B., Papantou, D., Zhang, W., Perhar, G., Massos, E., and Shi, M. (2008),
“Bayesian calibration of mechanistic aquatic biogeochemical models and benefits for en-
| vironmental |     | management,” |     | Journal | of Marine | Systems, | 73, 8–30. |     |     |
| ----------- | --- | ------------ | --- | ------- | --------- | -------- | --------- | --- | --- |
Bayarri, M. J., Berger, J. O., Kennedy, M. C., Kottas, A., Paulo, R., Sacks, J., Cafeo, J. A.,
Lin, C., and Tu, J. (2009), “Predicting Vehicle Crashworthiness: Validation of Computer
Models for Functional and Hierarchical Data,” Journal of the American Statistical Asso-
| ciation, | 104, | 929–943. |     |     |     |     |     |     |     |
| -------- | ---- | -------- | --- | --- | --- | --- | --- | --- | --- |
Bayarri, M. J., Berger, J. O., Paulo, R., Sacks, J., Cafeo, J., Cavendish, J., Lin, C., and Tu,
J.(2007), “Aframeworkforvalidationofcomputermodels,” Technometrics, 49, 138–154.
Beven, K. J. and Freer, J. (2001), “Equifinality, data assimilation, and uncertainty estima-
tion in mechanistic modelling of complex environmental systems,” Journal of Hydrology,
249, 11–29.
Box, G. E. P. and Draper, N. R. (1987), Empirical Model-Building and Response Surfaces,
| John | Wiley | & Sons, | New York, | NY. |     |     |     |     |     |
| ---- | ----- | ------- | --------- | --- | --- | --- | --- | --- | --- |
Chkrebtii, O. A., Campbell, D. A., Girolami, M. A., and Calderhead, B. (2014),
“Bayesian Uncertainty Quantification for Differential Equations,” In Review. Available
at arXiv:1306.2365v2.
Da Veiga, S. and Marrel, A. (2012), “Gaussian process modeling with inequality con-
straints,” Annales de la Facult´e des Sciences de Toulouse, 21, 529–555.
Goldstein,M.andRougier,J.(2009),“ReifiedBayesianmodellingandinferenceforphysical
systems,” Journal of Statistical Planning and Inference, 139, 1221–1239.
30

Gramacy, R. B. and Lee, H. K. H. (2008), “Bayesian Treed Gaussian Process Models With
an Application to Computer Modeling,” Journal of the American Statistical Association,
103, 1119–1130.
Habib, S., Heitmann, K., Higdon, D., Nakhleh, C., and Williams, B. (2007), “Cosmic
calibration: Constraints from the matter power spectrum and the cosmic microwave
background,” Physical Review D, 76, 083503.
Higdon, D. M., Gattiker, J., Williams, B., and Rightley, M. (2008), “Computer Model
Calibration Using High-Dimensional Output,” Journal of the American Statistical Asso-
ciation, 103, 570–583.
Higdon, D. M., Kennedy, M. C., Cavendish, J. C., Cafeo, J. A., and Ryne, R. D. (2004),
“Combining field data and computer simulations for calibration and prediction,” SIAM
Journal on Scientific Somputing, 26, 448–466.
Kennedy, M. C. and O’Hagan, A. (2001), “Bayesian calibration of computer models,” Jour-
nal of the Royal Statistical Society B, 63, 425–464.
Lee, H. K. H., Sans´o, B., Zhou, W., and Higdon, D. M. (2008), “Inference for a Proton
Accelerator Using Convolution Models,” Journal of the American Statistical Association,
103, 602–613.
Murphy, J. M., Booth, B. B. B., Collins, M., Harris, G. R., Sexton, D. M. H., and Webb,
M.J.(2007),“Amethodologyforprobabilisticpredictionsofregionalclimatechangefrom
perturbed physics ensembles,” Philos Transact A Math Phys Eng Sci, 365, 1993–2028.
O’Hagan, A. (1978), “Curve Fitting and Optimal Design for Prediction,” Journal of the
Royal Statistical Society B, 40, 1–42.
— (1992), “Some Bayesian Numerical Analysis,” in Baysian Statistics 4, eds. Bernardo,
J. M., Berger, J. O., Dawid, A. P., and Smith, A. F. M., Oxford University Press, pp.
345–363.
Qian, P. Z. G. and Wu, C. F. J. (2008), “Bayesian Hierarchical Modeling for Integrating
Low-Accuracy and High-Accuracy Experiments,” Technometrics, 50, 192–204.
Reichert, P. and Mieleitner, J. (2009), “Analyzing input and structural uncertainty of non-
linear dynamic models with stochastic, time-dependent parameters,” Water Resources
research, 45, W10402, doi:10.1029/2009WR007814.
Riihim¨aki, J. and Vehtari, A. (2010), “Gaussian processes with monotonicity information,”
Journal of Machine Learning Research: Workshop and Conference Proceedings, 9, 645–
652.
31

Robert,C.P.(1995),“Simulationoftruncatednormalvariables,”Statistics and Computing,
5, 121–125.
Rougier, J. (2007), “Probabilistic inference for future climate using an ensemble of climate
| model evaluations,” | Climatic | Change, 81, | 247–264. |
| ------------------- | -------- | ----------- | -------- |
Sans´o, B. and Forest, C. (2009), “Statistical calibration of climate system properties,”
| Journal | of the Royal Statistical | Society | C, 58, 485–503. |
| ------- | ------------------------ | ------- | --------------- |
Stainforth, D. A., Allen, M. R., Tredger, E. R., and Smith, L. A. (2007), “Confidence,
uncertainty and decision-support relevance in climate predictions,” Philosophical Trans-
actions of The Royal Society A - Mathematical Physical and Engineering Sciences, 365,
2145–2161.
Strong, M., Oakley, J. E., and Chilcott, J. (2012), “Managing structural uncertainty in
health economic decision models: a discrepancy approach,” Journal of the Royal Statis-
| tical Society | C, 61, 25–45. |     |     |
| ------------- | ------------- | --- | --- |
Unal, C., Williams, B., Hemez, F., Atamturktur, S. H., and McClure, P. (2011), “Improved
best estimate plus uncertainty methodology, including advanced validation concepts, to
license evolving nuclear reactors,” Nuclear Engineering and Design, 241, 1813–1833.
Wang, X. and Berger, J. O. (2011), “Estimating Shape Constrained Functions Using Gaus-
sian Processes,” in JSM Proceedings, Section on Nonparametric Statistics, American Sta-
| tistical | Association, Alexandria, | VA, pp. | 5162–5171. |
| -------- | ------------------------ | ------- | ---------- |
32