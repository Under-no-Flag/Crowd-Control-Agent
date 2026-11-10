Likelihood based observability analysis and confidence intervals for predictions of
|     |     |     |     |          |           | dynamic        | models      |            |          |        |     |     |     |     |
| --- | --- | --- | --- | -------- | --------- | -------------- | ----------- | ---------- | -------- | ------ | --- | --- | --- | --- |
|     |     |     |     | Clemens  | Kreutz,∗  | Andreas        | Raue,       | and        | Jens     | Timmer |     |     |     |     |
|     |     |     |     | Freiburg | Centre    | for Biosystems |             | Analysis   | (ZBSA),  |        |     |     |     |     |
|     |     |     |     | Freiburg | Institute | for Advanced   |             | Studies    | (FRIAS), |        |     |     |     |     |
|     |     |     |     | BIOSS    | Centre    | for Biological |             | Signalling | Studies, |        |     |     |     |     |
|     |     |     |     |          |           | Physics        | Department, |            |          |        |     |     |     |     |
|     |     |     |     |          |           | University     | of Freiburg |            |          |        |     |     |     |     |
|     |     |     |     |          | 79104     | Freiburg,      | Germany     |            |          |        |     |     |     |     |
1102 nuJ 92  ]na-atad.scisyhp[  1v3100.7011:viXra
Mechanistic dynamic models of biochemical networks such as Ordinary Differential Equations
(ODEs)containunknownparameterslikethereaction rateconstantsandtheinitial concentrations
of thecompounds. Thelarge numberof parameters as well as theirnonlinear impact on themodel
responses hamper the determination of confidence regions for parameter estimates. At the same
time,classicalapproachestranslatingtheuncertaintyoftheparametersintoconfidenceintervalsfor
|     | model | predictions |     | are hardly | feasible. |     |     |     |     |     |     |     |     |     |
| --- | ----- | ----------- | --- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
In this article it is shown that a so-called prediction profile likelihood yields reliable confidence
intervals for model predictions, despite arbitrarily complex and high-dimensional shapes of the
confidence regions for the estimated parameters. Prediction confidence intervals of the dynamic
statesallowadata-basedobservabilityanalysis. Theapproachrenderstheissueofsamplingahigh-
dimensionalparameterspaceintoevaluatingone-dimensionalpredictionspaces. Themethodisalso
applicable if there are non-identifiable parameters yielding to some insufficiently specified model
predictions that can be interpreted as non-observability. Moreover, a validation profile likelihood is
introduced that should beapplied when noisy validation experimentsare to be interpreted.
The properties and applicability of the prediction and validation profile likelihood approaches
are demonstrated by two examples, a small and instructiveODEmodel describing two consecutive
reactions, and a realistic ODE model for the MAP kinase signal transduction pathway. The pre-
sented general approach constitutes a concept for observability analysis and for generating reliable
confidenceintervalsofmodel predictions,notonly,butespecially suitablefor mathematical models
|     | of  | biological | systems. |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ---------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
I. INTRODUCTION research,chemistry, engineering, and physics.
|           |       |        |         |                 |     |      |         | The mere | estimation |                | of parameters |      | is often    | not the     |
| --------- | ----- | ------ | ------- | --------------- | --- | ---- | ------- | -------- | ---------- | -------------- | ------------- | ---- | ----------- | ----------- |
|           |       |        |         |                 |     |      | final   | aim      | of an      | investigation. |               | More | frequently, | it is       |
| The major | steps | of the | process | of mathematical |     | mod- |         |          |            |                |               |      |             |             |
|           |       |        |         |                 |     |      | desired |          | to utilize | the            | parametrized  |      | model       | to generate |
eling comprise model discrimination, i.e. identification model predictions such as the dynamic behavior of un-
| of an appropriate |     | model      | structure, | model       | calibration, |            |                     |     |     |     |                 |     |             |        |
| ----------------- | --- | ---------- | ---------- | ----------- | ------------ | ---------- | ------------------- | --- | --- | --- | --------------- | --- | ----------- | ------ |
|                   |     |            |            |             |              |            | observedcomponents. |     |     |     | Classically,the |     | uncertainty | in the |
| i.e. estimation   |     | of unknown | model      | parameters, |              | as well as |                     |     |     |     |                 |     |             |        |
modelparametersisattemptedtobetranslatedintocor-
| predictionandmodelvalidation. |           |             |            | Forallthesetopicsitis |              |          |            |        |            |     |              |            |             |            |
| ----------------------------- | --------- | ----------- | ---------- | --------------------- | ------------ | -------- | ---------- | ------ | ---------- | --- | ------------ | ---------- | ----------- | ---------- |
|                               |           |             |            |                       |              |          | responding |        | prediction |     | confidence   | intervals. |             | For models |
| essential                     | to have   | appropriate |            | methods               | assessing    | the cer- |            |        |            |     |              |            |             |            |
|                               |           |             |            |                       |              |          | that       | depend | linearly   |     | on the model |            | parameters, | as it oc-  |
| tainty or                     | ambiguity | of          | any result | for given             | experimental |          |            |        |            |     |              |            |             |            |
cursinclassicalregressionmodels,thisiswellstudiedand
information.
|     |     |     |     |     |     |     | known   | as  | propagation   |     | of uncertainty |     | based | on standard    |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | ------------- | --- | -------------- | --- | ----- | -------------- |
|     |     |     |     |     |     |     | errors. |     | This approach |     | is appropriate |     | and   | sufficient for |
Forparameterestimation,thereareseveralapproaches
to derive confidence intervals, like standard intervals many applications. However, e.g. for biochemical net-
which are based on an estimate of the covariance ma- works, the model responses depend nonlinearly on the
|         |               |     |           |              |     |           | model | parameters. |     |     | Here, the | boundaries | of  | the param- |
| ------- | ------------- | --- | --------- | ------------ | --- | --------- | ----- | ----------- | --- | --- | --------- | ---------- | --- | ---------- |
| trix of | the parameter |     | estimates | [Sachs1984], |     | bootstrap |       |             |     |     |           |            |     |            |
based confidence intervals [Davison1997, DiCiccio1987, eter confidence region can exhibit arbitrarily complex
Joshi2006], as well as likelihood based confidence inter- shape and are usually difficult to translate into bound-
vals [Venzon1988, Raue2009]. For model discrimination, aries for the prediction confidence intervals. Therefore,
|              |            |     |     |             |     |             | established |     | approachesaim |     | to  | scan | the entire | parameter |
| ------------ | ---------- | --- | --- | ----------- | --- | ----------- | ----------- | --- | ------------- | --- | --- | ---- | ---------- | --------- |
| significance | statements |     | can | be obtained | by  | statistical |             |     |               |     |     |      |            |           |
tests. However, for model predictions, there are still de- subspace which is in a sufficient agreement with the ex-
mandsfor methodologythatisapplicable formathemat- perimental data to propagate the parameters confidence
|     |     |     |     |     |     |     | regions |     | into confidence |     | intervals | for | the model | predic- |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | --------------- | --- | --------- | --- | --------- | ------- |
icalmodelslikeODEsusedtodescribethedynamicsofa
systeminavarietyofscientificfieldse.g.inmolecularbi- tions. The major challenge is the complex nonlinear
ology [Hlavacek2009, Swameye2003], but also in medical interrelation between parameters and model responses
whichrequiresthattheparameterspacehastobedensely
|     |     |     |     |     |     |     | sampled |        | to capture |      | all scenarios | of  | model         | predictions. |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------ | ---------- | ---- | ------------- | --- | ------------- | ------------ |
|     |     |     |     |     |     |     | For     | models | with       | tens | to hundreds   |     | of parameters | this is      |
∗Electronicaddress: ckreutz@fdm.uni-freiburg.de numerically demanding or even infeasible because high

2
dimensional spaces cannot be densely sampled. This is is extended to obtain confidence intervals for validation
| issue often | referred       | to the        | curse       | of dimensionality |      |              | in lit- | experiments. |     |     |         |     |     |     |
| ----------- | -------------- | ------------- | ----------- | ----------------- | ---- | ------------ | ------- | ------------ | --- | --- | ------- | --- | --- | --- |
| erature     | [Marimont1979, |               | Scott1991]. |                   |      |              |         |              |     |     |         |     |     |     |
| There       | are            | several       | methods     | for               | an   | approximate  |         |              |     |     |         |     |     |     |
| sampling    | of             | the parameter |             | space,            | e.g. | the          | Markov  |              |     | II. | RESULTS |     |     |     |
| Chain       | Monte          | Carlo (MCMC)  |             | methods           |      | [Gelman2003, |         |              |     |     |         |     |     |     |
Kass1998], and bootstrap based approaches [Joshi2006, A. Small illustration model
| Molinaro2005]. |     | However, | for | the ODE | models |     | used to |     |     |     |     |     |     |     |
| -------------- | --- | -------- | --- | ------- | ------ | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
describe interactionnetworks,these methods are numer- First,asmallbutillustrativemodeloftwoconsecutive
| ically very | demanding | and | provide | only | very | rough | ap- |     |     |     |     |     |     |     |
| ----------- | --------- | --- | ------- | ---- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
reactions
| proximations. |                        | Therefore,itisdifficulttocontrolthecov- |          |                    |            |           |         |            |            |        |        |         |             |            |
| ------------- | ---------------------- | --------------------------------------- | -------- | ------------------ | ---------- | --------- | ------- | ---------- | ---------- | ------ | ------ | ------- | ----------- | ---------- |
| erage of      | the prediction         | confidence                              |          | intervals          |            | for these | ap-     |            |            |        |        |         |             |            |
|               |                        |                                         |          |                    |            |           |         |            |            | A      | → θ1 B | → θ2 C  |             | (1)        |
| proaches.     | Moreover               | non-identifiable                        |          |                    | parameters |           | are not |            |            |        |        |         |             |            |
| explicitly    | consideredhamperingthe |                                         |          | convergenceofthese |            |           |         |            |            |        |        |         |             |            |
|               |                        |                                         |          |                    |            |           |         | with rates | θ 1 =      | 0.05,θ | 2 =    | 0.1 and | initial     | conditions |
| sampling      | techniques             | and                                     | yielding | results            | that       | are       | ques-   |            |            |        |        |         |             |            |
|               |                        |                                         |          |                    |            |           |         | A(0) =     | θ = 1,B(0) | =      | 0,C(0) | = 0     | is utilized | to illus-  |
3
tionable and difficult to interpret [Bayarri2004]. trate our approach. For this purpose, it is assumed that
| Conceptually  |     | related   | to the | prediction |     | profile   | likeli- |         |           |                    |     |     |          |           |
| ------------- | --- | --------- | ------ | ---------- | --- | --------- | ------- | ------- | --------- | ------------------ | --- | --- | -------- | --------- |
|               |     |           |        |            |     |           |         | C(t) is | measured  | at t=0,10,...,100. |     |     |          |           |
| hood approach |     | presented | here,  | [Raue2009, |     | Raue2010] |         |         |           |                    |     |     |          |           |
|               |     |           |        |            |     |           |         | For the | simulated | measurements,      |     |     | Gaussian | noise ε ∼ |
presented an approach for the determination of confi- N(0,σ2) with σ = 0.1 has been assumed which corre-
| dence intervals |     | for the             | model | parameters |       | by sampling |     |                 |              |                 |      |       |              |              |
| --------------- | --- | ------------------- | ----- | ---------- | ----- | ----------- | --- | --------------- | ------------ | --------------- | ---- | ----- | ------------ | ------------ |
|                 |     |                     |       |            |       |             |     | sponds          | to a typical | signal-to-noise |      | ratio | for          | applications |
| the parameter   |     | profile likelihood. |       | For        | their | approach    | the |                 |              |                 |      |       |              |              |
|                 |     |                     |       |            |       |             |     | in cell biology | of           | around          | 10%. | If an | experimental | setup        |
problems concerning identifiability are resolved and the wouldnotallowfornegativemeasurements,alog-normal
computationis feasible alsofor high-dimensionalparam- distributionofthe observationalnoise couldbe more ap-
| eter spaces. | Nevertheless,the |     |     | direct | translationto |     | confi- |            |          |                                 |     |     |     |     |
| ------------ | ---------------- | --- | --- | ------ | ------------- | --- | ------ | ---------- | -------- | ------------------------------- | --- | --- | --- | --- |
|              |                  |     |     |        |               |     |        | propriate. | Then,the | Gaussiansettingisobtainedaftera |     |     |     |     |
denceintervalsofthemodeltrajectoriesonlyworksasan
|     |     |     |     |     |     |     |     | log-transformationofthedata[Kreutz2007]. |     |     |     |     |     | Suchtrans- |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | ---------- |
approximationyieldingacoverageratethatissometimes formations and preprocessing procedures would have to
| lower than | desired. |     |     |     |     |     |     |              |        |     |          |         |     |     |
| ---------- | -------- | --- | --- | --- | --- | --- | --- | ------------ | ------ | --- | -------- | ------- | --- | --- |
|            |          |     |     |     |     |     |     | be performed | before | the | analysis | starts. |     |     |
The idea of the prediction profile likelihood presented Panel (a) in Fig. 1 shows the dynamics of A(t), B(t),
here is to determine prediction confidence without an and C(t) as well as a typical noise realization. Such
| explicit  | sampling   | strategy    | for | the parameter |        | space.  | In-  |               |      |              |         |            |              |             |
| --------- | ---------- | ----------- | --- | ------------- | ------ | ------- | ---- | ------------- | ---- | ------------ | ------- | ---------- | ------------ | ----------- |
|           |            |             |     |               |        |         |      | simulated     | data | realizations | are     | utilized   | to calculate | the         |
| stead, a  | certain    | fixed value | for | a prediction  |        | is used | as a |               |      |              |         |            |              |             |
|           |            |             |     |               |        |         |      | prediction-   | and  | validation   | profile | likelihood |              | for the dy- |
| nonlinear | constraint | and         | the | parameter     | values | are     | cho- | namic states. |      |              |         |            |              |             |
sen via constraint optimization of the likelihood. This Panel (b) shows, as an example, the prediction pro-
| does neither | require | a unique |     | solution | in terms |     | of iden- |     |     |     |     |     |     |     |
| ------------ | ------- | -------- | --- | -------- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
filelikelihoodandthevalidationprofilelikelihoodforthe
tifiability nor confidence intervals for the parameter es- same noise realization for predicting A(t) at time point
timates. The constraint maximum likelihood approach t =10. The validation profile likelihood has been calcu-
| checks | the agreement | of  | a predicted |     | value | with | the ex- |     |     |     |     |     |     |     |
| ------ | ------------- | --- | ----------- | --- | ----- | ---- | ------- | --- | --- | --- | --- | --- | --- | --- |
latedforvalidationdatawith10%measurementnoise,as
| perimental | data. | By repeating |     | this | procedure | for | con- |     |     |     |     |     |     |     |
| ---------- | ----- | ------------ | --- | ---- | --------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
itwasassumedforthemeasurementsTheverticalaxisis
tinuous variations of the predicted value, a prediction minus two times the log-likelihoodwhich corresponds to
| profile-likelihood |     | is obtained. |     | Thresholding |     | the | predic- |                          |     |     |                             |     |     |     |
| ------------------ | --- | ------------ | --- | ------------ | --- | --- | ------- | ------------------------ | --- | --- | --------------------------- | --- | --- | --- |
|                    |     |              |     |              |     |     |         | theresidualsumofsquares. |     |     | Forillustrationpurposes,the |     |     |     |
tion profile likelihood yields statistically accurate confi- LL∗
|     |     |     |     |     |     |     |     | minimum | of the | log-likelihood |     |     | is shifted | to zero in |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------ | -------------- | --- | --- | ---------- | ---------- |
denceintervals. Thedesiredlevelofconfidencewhichco- allfigures. Threethresholdscorrespondingto 68%,90%,
incides with the level of agreementwith the experiments and99%confidence levelsareplottedashorizontallines.
| is controlled | by  | the threshold. |     |     |     |     |     |                  |     |                               |     |     |     |     |
| ------------- | --- | -------------- | --- | --- | --- | --- | --- | ---------------- | --- | ----------------------------- | --- | --- | --- | --- |
|               |     |                |     |     |     |     |     | Asexplainedinthe |     | section‘MaterialsandMethods’, |     |     |     | the |
The theoretical background of the prediction profile projections to the horizontal axis yields the respective
likelihood, also called predictive likelihood has been al- confidence intervals for a prediction or for a validation
| ready studied |     | [Hinkley1979]. |     | Moreover, |     | related | ideas |             |     |            |     |              |           |     |
| ------------- | --- | -------------- | --- | --------- | --- | ------- | ----- | ----------- | --- | ---------- | --- | ------------ | --------- | --- |
|               |     |                |     |           |     |         |       | experiment. | The | constraint |     | optimization | procedure | is  |
are already applied in the context of generalized lin- infeasible for A(t)≤0 and therefore the PCIs automati-
ear mixed models [Booth1998], unobserved data points cally account for strictly positive values of A.
[Butler1986]. Thelinearapproximationhasbeenapplied The calculation of the prediction and validation con-
in nonlinear regression analyses [Cooley1989]. A review fidence intervals has been repeated for t = 0,10,...,100
of prediction profile likelihood approaches and a modi- and all three dynamic states A(t), B(t), C(t). In pan-
fication to sufficiency-based predictive likelihood is pro- els (c)-(e), the respective prediction confidence intervals
vided in [Bjornstad1990].
|     |     |     |     |     |     |     |     | (PCIs) | are plotted | as well | as  | the prediction |     | profile like- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ----------- | ------- | --- | -------------- | --- | ------------- |
In this paper, this concept is applied to ODE models lihood. The corresponding validation profile likelihood
occurring in mechanistic dynamic models, e.g. in molec- functions and the respective validation confidence inter-
ular and systems biology. In this context the approach valsare showninthe supplementalinformation(SI). For
allows a data-based observability analysis. Moreover, it plotting the confidence intervals along the time axis, the

3
FIG.1: Thethreefiguresinpanel(a)showthedynamicsandmeasurementrealizationforthesmallmodelusedforillustration
purpose. C(t) is measured and the dynamics of all states, i.e. A(t), B(t), and C(t), is intended to be predicted. Panel (b)
showsasanexamplethepredictionprofilelikelihood(graydashedcurve)andvalidationprofilelikelihood (blackdashedcurve)
of A(t=10). Thresholding yields confidence intervals for prediction (gray vertical lines) and validation (black vertical lines).
The three thresholds and the respective projections correspond to α=68%, 90%, and 99% confidence intervals. The VCIs are
largerthanthePCIs,becausetheyaccountforthemeasurementerrorofavalidationdatapoint. Panels(c)-(e)showprediction
confidence intervals (gray) for the unobserved states A(t), B(t), as well as for the measured state C(t). The prediction profile
likelihood functions are plotted as black curves in vertical direction. Non-observability is illustrated in panels (f)-(h). Panel
(f) shows a realization of the measurements for a design which does not provide sufficient information about the steady state
of C. This leads to a flat prediction profile likelihood for large values for A(t) as shown in panel (g), as well as for B(t) for
t>0 as plotted in panel (h). A flat prediction profile likelihood in turn yields unbounded prediction and validation confidence
intervals and non-observability of A(t)and B(t) as indicated by thegray shaded regions.
PCIs evaluated the eleven time points have been inter- val. Forour example,it willbe demonstratedthat confi-
connected by cubic piecewise interpolation. The dis- denceintervalsusingtheasymptoticthresholdsometimes
playedconfidence intervals constitute the propagationof yieldslightlyconservativeintervals. Alsoanalgorithmto
information from the measurements of C(t) to predic- improve the threshold is provided which yields slightly
tions of the dynamics of the compound concentrations. smaller confidence intervals with the correct coverage.
Because C is the measured compound in our example, To illustrate the effect of non-observability, the as-
thepredictionconfidenceintervalsforC aremuchsmaller sumption about the available experimental information
thanforAandB. However,alsoAandB yieldbounded is slightly changed. The measurements are simulated
prediction confidence intervals which can be interpreted for earlier and closer time steps, i.e. for t = 0,2,...,20.
as observability of these dynamic states. Panel (f) of Fig. 1 shows that these time points sam-
In the Appendix, the reliability of our confidence in- ple only the transient increase of C(t). Hence, such a
tervalsisinvestigatedbycalculatingthe coverage,i.e.by design does not provide sufficient information about the
comparing the confidence level with the frequency that steady state level of C. In other words, the modification
the true value is inside the prediction confidence inter- limits the available information about the total amounts

4
of the compounds. This, in turn, makes A(t) and B(t) tration dynamics is only predicted within rather large
non-observable. intervals which for most time points nearly span a range
Panel (g) shows the prediction confidence intervals between zero and 100 nM.
for A(t). In the chosen setting, the predictions are The largest absolute size of the prediction confidence
unbounded towards infinity and therefore A(t) is non- interval of 176 nM is obtained for Erk∗∗ after 181 sec-
observable. In panel (h), it is also shown that B(t) is onds. This is the point in time where the negative feed-
non-observable. According to the model definition, B(0) back is activated. Additional experimental investigation
is known to be zero, but for t > 0, unbounded predic- ofthisconditionisveryinformativetofurtherspecifythe
tionconfidenceintervalsareobtainedwhichindicatenon- dynamic behavior of the MAP kinase cascade in our ex-
observability of B(t). ample. Further considerations concerning experimental
planning are provided in detail in the Appendix.
B. MAP kinase signaling model
III. DISCUSSION
Next,anODEmodelofcellularsignaltransductionhas
been used to illustrate our method in a realistic setting. Existingapproachesforpredictionconfidenceintervals
Forthispurpose,amodelofthemitogen-activatedprotein likeMCMC[Marjoram2003]orbootstrapproceduresare
(MAP)kinases whichisoneofthemostextensivelystud- based on forward evaluations of the model for many pa-
ied signal transduction pathway, is utilized. The chosen rameter values. This works reasonably well for a low
model[Kholodenko2000]consistsofeightdynamicstates dimensional parameter space and if the target density
describingthetime dependencyoftheMAPkinasesRaf, function, i.e. the parameter space to be sampled, is
Raf∗, Mek, Mek∗, Mek∗∗, Erk, Erk∗, and Erk∗∗ which well-behaved [Bayarri2004]. However, sampling nonlin-
play a very prominent role in many cellular processes, earhigh-dimensionalspacesdensely isimpracticalandit
e.g. in cell proliferation. A star ‘*’ denotes phosphoryla- is almost impossible to ensure that sampling the param-
tion of the protein which biologically acts as activation. eter space covers all prediction scenarios. Especially in
Panel (a) in Fig. 2 provides a summary of the MAP biologicalapplicationsthetargetdistributionsfrequently
kinase signaling pathway. The enzymatic reactions in inherit strong and nonlinear functional relations. In the
the ODE model are described as Michaelis-Menten rate caseofnon-identifiability,theparameterspacetobesam-
equations,i.e.eachreactionis parametrizedwitha max- pled is not restricted rendering convergence near to im-
imal enzymatic rate and a Michaelis constant. As in the possible.
original publication, the parameters of the two consecu- In this paper, we applied a contrary procedure. The
tivephosphorylationanddephosphorylationstepsofMek modelpredictionspaceissampleddirectlyandthecorre-
and Erk are assumed to be identical and the initial con- spondingmodelparametersaredeterminedbyconstraint
centrations are assumed to be known. In this setting, maximum likelihood to check the agreement of the pre-
14 parameters are estimated out of three times eleven dictions with the data. This concept yields the predic-
datapoints. Details aboutthemodelareprovidedinthe tion profile likelihood which constitutes the propagation
Appendix. of uncertainty from experimental data to predictions.
It is assumedthat the total amountof the phosphory- If a comprehensiveprior,i.e. forall parameters,would
lated forms for each protein, i.e. Raf∗, the sum of Mek∗ be available, a Bayesian procedure like MCMC where
and Mek∗∗ as well as the sum of Erk∗ and Erk∗∗, are marginalization,i.e.integrationoverthenuisancedimen-
measured. This observational assumption holds for ex- sions is feasible could have superior performance. How-
ample for phospho-specific antibodies such as utilized ever,incell biologyapplications,priorknowledgeis very
for Western blotting. The measurement times are set restricted because kinetic rates and concentrations are
to 0,100,...,1000 seconds. Again, additive Gaussian highlydependentonthe celltype andbiologicalcontext,
noise is assumed. The standard deviation has been set e.g. on the cellular environment and biochemical state
to σ =10 nM. of a cell. Therefore, there is usually at most some prior
In panel (b) of Fig. 2 a typical noise realization is dis- information for few parameters available. Such prior in-
played. Panel (c) shows the prediction confidence inter- formation can be incorporated in our procedure with-
vals (dark gray) and the validation confidence intervals outrestrictingitsapplicabilitybygeneralizingmaximum
(light gray) for this noise realization calculated for all likelihoodestimationtomaximuma-posteriorestimation
dynamic states. The size of the confidence intervals is as discussed in the Appendix.
plotted as a dashed-dotted line. In general, generating prediction confidence intervals
Thepredictionconfidenceintervalsshowhowprecisely given the uncertainty in the high-dimensional nonlin-
the dynamics is inferredby the available data. The tem- ear parameter space requires large numerical efforts.
poral behavior of Raf, Raf∗ is quite well determined, However, this complication primarily originates from
i.e. the size of the PCI is below 40 nM. Similarly, the the complexity of the issue itself rather than from the
unphosphorylated states of Mek and Erk have narrow methodological choice. In fact, the aim is approached
prediction confidence intervals. For Mek∗ the concen- by the prediction profile likelihood in a very efficient

5
FIG. 2: Panel (a) shows the MAP kinase model according to [Kholodenko2000]. It is assumed that the phosphorylated
compounds are measured. The dynamics of all compounds is intended to be predicted to illustrate the prediction profile
likelihood approach. In panel (b) the dynamics of the MAP kinase model as well as simulated data set are plotted. The 90%
confidence intervals of the dynamic variables for predictions (dark gray) and for validation experiments (light gray) for this
noise realization are plotted in panel (c). The size of the PCI is plotted as a dashed-dotted line. In absolute concentrations,
thedynamics of Erk∗∗ has thelargest PCI at t=181 seconds, i.e. when thenegative feedback is activated. Also, thedynamics
∗
of Mek is only badly observable in our example. Measurements of both would be very informative for better calibrating the
model.
manner because scanning the parameter space by the The prediction profile likelihood also provides a con-
constrained optimization procedure to explore the data- ceptforexperimentalplanning. Experimentalconditions
consistentpredictionsismoreefficientthansamplingpa- withaverynarrowpredictionconfidenceintervalarevery
rameter space without considering the predictions like accuratelyspecifiedbythe availabledata. New measure-
it is performed for MCMC. Instead of sampling a high- ments for such a condition on the one hand does not
dimensional parameters space, only the prediction space provide very much additional information to better cali-
hastobeexploredforcalculatingapredictionprofilelike- bratethemodelparameters,andhenceisfromthispoint
lihood, i.e. the optimization of the parameters reduces ofviewabadchoiceforadditionalmeasurements. Onthe
the high-dimensional sampling problem to exploring a other hand, it very precisely predicts the model behav-
single dimension. For the parameter profile likelihood, iorunder these certainconditionsandis therefore avery
it has been demonstrated [Raue2009] that the compu- powerfulcandidatesettingforvalidatingthemodelstruc-
tational effort only scales slightly super-linear with the ture. Contrarily,large predictionconfidence intervals in-
number of parameters. This result does, due to the sim- dicateconditionswhichareweaklyspecifiedbytheexist-
ilarity of the computations, carry over to the prediction ingdataandthereforeconstituteinformativeexperimen-
profile likelihood. tal designs for better calibrating the model. Because a
The prediction confidence regions introduced above designoptimization onthe basis of the prediction profile
has to be interpretedpoint-wise. This means that a con- likelihood does not require any linearity approximation
fidencelevelαcontrolserrorsoftype1whichistheprob- like common experimental design techniques, e.g. based
ability that the model response for the true parameters on the Fisher information [Kreutz2009], the presented
is inside the prediction confidence interval for a single procedure couldbe veryvaluable for ODE models which
prediction condition if many realizations of the experi- are typically highly nonlinear.
mentaldataandthecorrespondingpredictionconfidence Another potential of the prediction profile likelihood
intervals are considered. shown in this article is its interpretation in terms of ob-
In contrast, if a single data set is utilized to gener- servability. This term is very commonly used in control
ate many prediction intervals, e.g. predictions for sev- theorytocharacterizewhetherthedynamicsofsomeun-
eral points in time as performed above, the results are observed variables can be inferred by the set of feasible
statistically dependent, i.e. the realization of the PCI of experiments. The theory in this field is based on analyt-
a neighboring time point is very similar and therefore ical calculations, i.e. the limited amount and inaccuracy
correlated. Therefore, the prediction confidence inter- of the data is usually not considered. In this article, it
valsfor acompoundfortwoadjacentpoints intime very has been shown that the prediction profile likelihood al-
likely both contain the true value, or neither. In such lowsfor a generaldata-basedapproachto checkwhether
an example, a common prediction confidence region for there is enough information about unobserved dynamic
two statistically dependent predictions would require a statesinthegivenexperimentaldesignandrealizationof
two-dimensionalpredictionprofilelikelihood. Thistopic, measurements. Therefore,in analogyto the terminology
however, is beyond the scope of this article. of practical identifiability [Raue2009], we would suggest

6
totermobservabilityforagivendataset,i.e.arestricted V. METHODOLOGY
| prediction   | confidence |               | interval, | as   | practical    | observability. |          |              |     |                |       |             |            |      |       |
| ------------ | ---------- | ------------- | --------- | ---- | ------------ | -------------- | -------- | ------------ | --- | -------------- | ----- | ----------- | ---------- | ---- | ----- |
|              |            |               |           |      |              |                |          |              | A.  | The prediction |       | profile     | likelihood |      |       |
| Finally,     | it should  | be            | noted,    | that | a prediction |                | could be |              |     |                |       |             |            |      |       |
| any function | of         | the compounds |           | and  | the          | parameters.    | In       |              |     |                |       |             |            |      |       |
|              |            |               |           |      |              |                |          | For additive |     | Gaussian       | noise | ε ∼ N(0,σ2) |            | with | known |
applications,e.g.aratiooftwocompoundconcentrations
|                                 |     |     |     |                           |       |         |        | variance | σ2, two | times | the negative |     | log-likelihood |     |     |
| ------------------------------- | --- | --- | --- | ------------------------- | ----- | ------- | ------ | -------- | ------- | ----- | ------------ | --- | -------------- | --- | --- |
| is acharacteristicsofinterest.  |     |     |     | Inprinciplealsointegrals, |       |         |        |          |         |       |              |     |                |     |     |
| peak positionsandotherfunctions |     |     |     |                           | ofthe | dynamic | states |          |         |       |              |     |                |     |     |
,u,θ))2
|     |     |     |     |     |     |     |     |     |     |     | (y i −F(t | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- |
can be considered as predictions which could be targets −2LL(y|θ)= +const. (2)
σ2
| for observability |     | considerations |     | as  | well as | for the | calcu- |     |     |     |     |     |     |     |     |
| ----------------- | --- | -------------- | --- | --- | ------- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
X i
| lation of | prediction | and | validation |     | confidence | intervals. |     |                  |     |                    |          |     |            |        |          |
| --------- | ---------- | --- | ---------- | --- | ---------- | ---------- | --- | ---------------- | --- | ------------------ | -------- | --- | ---------- | ------ | -------- |
|           |            |     |            |     |            |            |     | of the data      | y   | for the parameters |          | θ   | is except  | a      | constant |
|           |            |     |            |     |            |            |     | offset identical |     | to the             | residual | sum | of squares | RSS(θ) | =        |
,u,θ))2/σ2.
|     |     |     |     |     |     |     |     | (y −F(t         |     |               | In  | this case,  | maximum |               | likeli- |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | ------------- | --- | ----------- | ------- | ------------- | ------- |
|     |     |     |     |     |     |     |     | i i             | i   |               |     |             |         |               |         |
|     |     |     |     |     |     |     |     | hood estimation |     | is equivalent |     | to standard |         | least-squares |         |
P estimation
θˆ=argmax
|     |     |     |         |     |     |     |     |         |            | LL(y|θ)≡argmin |          |     | RSS(θ),     |     | (3) |
| --- | --- | --- | ------- | --- | --- | --- | --- | ------- | ---------- | -------------- | -------- | --- | ----------- | --- | --- |
|     |     | IV. | SUMMARY |     |     |     |     |         |            | θ              |          |     | θ           |     |     |
|     |     |     |         |     |     |     |     | i.e. to | minimizing | the            | residual | sum | of squares. |     | F = |
g(x(t,u,θ),θ)denotesthemodelresponsewhichisinour
Generatingmodelpredictionsisamajortaskinmath-
|          |           |     |     |         |             |     |        | case given | after | integration |     | of a system |     | of differential |     |
| -------- | --------- | --- | --- | ------- | ----------- | --- | ------ | ---------- | ----- | ----------- | --- | ----------- | --- | --------------- | --- |
| ematical | modeling. | For | the | dynamic | mechanistic |     | models |            |       |             |     |             |     |                 |     |
equations
| as they                          | are applied |     | e.g. in | molecular | and                | systems    | biol- |     |     |                      |     |     |     |     |     |
| -------------------------------- | ----------- | --- | ------- | --------- | ------------------ | ---------- | ----- | --- | --- | -------------------- | --- | --- | --- | --- | --- |
| ogy, the                         | confidence  |     | regions | from      | parameter          | estimation |       |     |     |                      |     |     |     |     |     |
|                                  |             |     |         |           |                    |            |       |     |     | x˙(t)=f(x(t),u(t),θ) |     |     |     |     | (4) |
| canhavearbitrarilycomplexshapes. |             |     |         |           | Therefore,itisvery |            |       |     |     |                      |     |     |     |     |     |
difficultorevenimpossibletosampletheparameterspace
withanexternallycontrolledinputfunctionuandamap-
| appropriatelyto |         | generateconfidence |         |              | intervalsforpredic- |               |     |         |                |                      |            |            |     |     |     |
| --------------- | ------- | ------------------ | ------- | ------------ | ------------------- | ------------- | --- | ------- | -------------- | -------------------- | ---------- | ---------- | --- | --- | --- |
|                 |         |                    |         |              |                     |               |     | ping to | experimentally |                      | observable | quantities |     |     |     |
| tions. This     | in      | turn               | impedes | a data-based |                     | observability |     |         |                |                      |            |            |     |     |     |
| analysis        | for the | dynamic            | states. |              |                     |               |     |         |                | y(t)=g(x(t),θ)+ε(t). |            |            |     |     | (5) |
In this article, the prediction profile likelihood ap- Theparametervectorθcomprisesthekineticparameters
| proachis | presentedas |     | a methodology |     | whichdirectly |     | cal- |           |     |                 |                     |     |     |     |         |
| -------- | ----------- | --- | ------------- | --- | ------------- | --- | ---- | --------- | --- | --------------- | ------------------- | --- | --- | --- | ------- |
|          |             |     |               |     |               |     |      | as wellas | the | initial values, | andadditionaloffset |     |     |     | orscal- |
culates the set of model predictions which are consistent ing parameters for the observations.
with existing measurements. This concept constitutes a It has been shown [Raue2009] that the profile likelihood
| powerful | tool | for assessing |     | model | predictions, |     | perform- |     |     |     |     |     |     |     |     |
| -------- | ---- | ------------- | --- | ----- | ------------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
ingobservabilityanalyses,andexperimentaldesign. The PL(θ i )=maxLL(θ|y) (6)
θj6=i
methodisfeasibleforarbitrarydimensionsoftheparam-
| eter space.                                       | It           | only requires |            | a proper | calculation |             | of the |                 |           |         |        |     |          |          |      |
| ------------------------------------------------- | ------------ | ------------- | ---------- | -------- | ----------- | ----------- | ------ | --------------- | --------- | ------- | ------ | --- | -------- | -------- | ---- |
|                                                   |              |               |            |          |             |             |        | for a parameter |           | θ given | a data | set | y yields | reliable | con- |
| maximumlikelihoodvalue,i.e.anumericallyworkingpa- |              |               |            |          |             |             |        |                 |           | i       |        |     |          |          |      |
|                                                   |              |               |            |          |             |             |        | fidence         | intervals |         |        |     |          |          |      |
| rameter                                           | optimization |               | procedure. | The      | task        | of sampling | a      |                 |           |         |        |     |          |          |      |
high-dimensional parameter space reduces to scanning a CI (θ |y)= θ | −2PL(θ )≤−2LL(y)∗+icdf(χ2,α)
|                                 |     |     |     |     |                       |     |     | α i |     | i   | i   |     |     |     | 1   |
| ------------------------------- | --- | --- | --- | --- | --------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one-dimensionalpredictionspace. |     |     |     |     | It thereforeallowsthe |     |     |     |     |     |     |     |     |     |     |
(7)
|     |     |     |     |     |     |     |     |     | (cid:8) |     |     |     |     |     | (cid:9) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | ------- |
calculation of confidence intervals for model predictions for the estim ation of a single parameter. Here, α is th e
as well as confidence intervals for the outcome of valida- confidence level and icdf(χ2,α) denotes the α quantile
1
tion experiments.
|                   |     |     |              |     |     |            |     | ofthe chi-squaredistributionwithonedegreeoffreedom |       |                   |         |         |            |                |      |
| ----------------- | --- | --- | ------------ | --- | --- | ---------- | --- | -------------------------------------------------- | ----- | ----------------- | ------- | ------- | ---------- | -------------- | ---- |
|                   |     |     |              |     |     |            |     | which is                                           | given | by the respective |         | inverse | cumulative |                | den- |
| The applicability |     | of  | the approach |     | has | been shown | by  |                                                    |       |                   |         |         |            |                |      |
|                   |     |     |              |     |     |            |     | sity function.                                     |       | LL∗ is the        | maximum |         | of the     | log-likelihood |      |
a small but instructive system of two consecutive reac- function after all parameters are optimized. In [6], the
| tions and    | a published  |            | model         | for               | MAP kinase   | signaling.  |          |                 |          |                     |              |                |        |           |         |
| ------------ | ------------ | ---------- | ------------- | ----------------- | ------------ | ----------- | -------- | --------------- | -------- | ------------------- | ------------ | -------------- | ------ | --------- | ------- |
|              |              |            |               |                   |              |             |          | optimization    |          | is performed        | for          | all parameters |        | except    | θ i .   |
| For the      | smallsystem, |            | it has        | been              | shown that   | the         | predic-  |                 |          |                     |              |                |        |           |         |
|              |              |            |               |                   |              |             |          | The analogy     |          | of likelihood-based |              | parameter      |        | and       | predic- |
| tion profile | likelihood   |            | yields        | desired           | coverage     | properties. |          |                 |          |                     |              |                |        |           |         |
|              |              |            |               |                   |              |             |          | tion confidence |          | intervals           | is discussed |                | in the | Appendix. |         |
| Moreover,    | a setting    | inducing   |               | non-observability |              |             | has been |                 |          |                     |              |                |        |           |         |
|              |              |            |               |                   |              |             |          | The desired     | coverage |                     |              |                |        |           |         |
| investigated | which        | is         | characterized |                   | by unbounded |             | pre-     |                 |          |                     |              |                |        |           |         |
| diction      | confidence   | intervals. |               | For the           | MAP          | kinase      | model,   |                 |          |                     |              |                |        |           |         |
|              |              |            |               |                   |              |             |          |                 |          | Prob(θ              | i ∈CI        | α (θ i ))=α    | ,      |           | (8)     |
| prediction   | confidence   |            | intervals     | and               | validation   | confidence  |          |                 |          |                     |              |                |        |           |         |
intervals for all dynamic states have been determined on i.e. the probability that the true parameter value is in-
the basis of measurements of the phosphorylated pro- sidetheconfidenceinterval,holdsfor[7]ifthemagnitude
teins. In addition, the applicability of the approach for of the decrease of the residual sum of squares by fitting
experimental planning has been demonstrated. of θ i is χ2 distributed. This is given asymptotically as
1

7
wellasforlinearparametersandisagoodapproximation In analogy to profile likelihood for parameter estimates,
under weak assumptions [Feder1968, Seber1989]. If the the significance level determines the threshold for the
assumptions are violated, the distribution of the mag- PPL, which is given asymptotically by the quantiles [7]
nitude of the decrease has to be generated empirically, of the χ2 distribution [Meeker1995]. In the Appendix, a
1
i.e. by Monte-Carlo simulations, as discussed in the Ap- Monte-Carlo algorithm is presented which can be used
pendix. to calculate the threshold in cases where the asymptotic
The experimental design D = {t,g,u} comprises all en- assumption is violated.
vironmental conditions which can be controlled by the
experimenter like the measurement times t, the observ-
ables g, and the input functions u. A prediction z = B. The validation profile likelihood
F(D ,θ) is the response of the model F for a predic-
pred
tion condition D pred = {t pred ,g pred ,u pred } specifying a Likelihood-basedconfidenceintervallike[7]or[11]cor-
prediction observable g pred evaluated at time point t pred respondto the regionwherea likelihoodratiotestwould
given the externally controlled stimulation u pred . not reject the model. Having a prediction confidence in-
In some cases the observable g pred corresponds to mea- terval, the question arises whether a model has to be
suringadynamicvariablex(t)directly,i.e.itcorresponds rejected if a validation measurement is outside the pre-
toacompoundwhoseconcentrationdynamicsismodeled dicted interval. This, in fact, would hold if a “perfect”
by the ODEs. In a more general setting the observable validation measurement would be available, i.e. a data
is defined by an observational function g (x(t),θ) de- pointwithout measurementnoise. Forvalidationexperi-
pred
pending onseveraldynamic variablesx. Therefore,g pred ments,however,theoutcomeisalwaysnoisyandisthere-
does neither have to coincide with a dynamic variable foreexpectedtobemorefrequentlyoutsidethePCIthan
norwithanobservationalfunctiongofthemeasurements the true value. Hence, the prediction confidence interval
performed to build the model. [11] has to be generalized for application to a validation
In analogy to [8], the desired property of a prediction experiment.
confidence interval PCI α (D|y) derived from an experi- Foravalidationexperiment,wethereforeintroduceaval-
mentaldatasetywithagivensignificancelevelαisthat idation profile likelihood VPL and a corresponding val-
the probability idation confidence interval VCISD in the following. In
α
sucha setting, a confidence intervalshouldhavea cover-
Prob(F(D ,θ )∈PCI (D|y))=α (9)
pred true α age
that the true value of F(D pred ,θ true ) is inside the pre- Prob(z ∈VCIα (D |y))=α (12)
diction confidence interval PCI is equal to α. In other SD vali
α
words, the PCI covers the model response for the true for the validation data point z ∼ N(µ,SD2) with ex-
parameters with a proportion α of the noise realizations pectation µ = F(D vali ,θ true ) and variance SD2. Here,
which would yield different data sets y. D vali denotes the design for the validation experiment.
The prediction profile likelihood A validation confidence interval satisfying [12] allows a
rejection of the model if a noisy validation measurement
PPL(z)= max LL(y|θ) (10) with error SD is outside the interval.
θ∈{θ|F(Dpred,θ)=z} VCISD for validation data can be calculated by relaxing
α
is obtained by maximization over the model parame- the constraint [10] used to compute the prediction pro-
ters satisfying the constraint that the model response filelikelihood. Becauseinthiscase,themodelprediction
F(D,θ∗) after fitting is equals to the considered value doesnotnecessarilyhavetocoincidewiththe datapoint
z for the prediction. The prediction confidence interval z. Instead, the deviation from the validation data point
is in analogy to [7] given by is penalized equivalently to the data y. The agreement
ofthemodelwiththedatay andthevalidationmeasure-
PCIα (D pred |y)= z| −2PPL(z)≤−2LL∗(y)+icdf(χ2 1 ,α) , ment z is then given by
(11)
i.e. the set of pr (cid:8) edictions z = F(D ,θ) for which (cid:9) y −F(D ,θ) 2 z−F(D ,θ) 2
pred i i vali
the PPL is below a threshold given by the χ2 1 distribu-
LL(z,y|θ)=
σ
+
SD
tion. In analogy to likelihood based confidence intervals X i (cid:18) (cid:19) (cid:18) (cid:19)
(13)
for parameters, such PCI yields the smallest unbiased
We now define the validation profile (log-)likelihood
confidence intervals for predictions for given coverage α
[Cox1994]. VPLSD(z|y)=LL∗(z,y)=LL(z,y|θ∗) (14)
Insteadofsamplingahigh-dimensionalparameterspace,
with θ∗ = θ∗(z,y) = argmax LL(z,y|θ) as the maxi-
the prediction profile likelihood calculation comprises θ
mized joint log-likelihood in [13] read as a function of z.
samplingofaone-dimensionalpredictionspacebyevalu-
Thecorrespondingvalidationconfidenceintervalisgiven
ating several predictions z. Evaluating the maximum of
by
thelikelihoodsatisfyingthepredictionconstraintdoesin
generalnotrequireanunambiguouspointintheparame- VCIS
α
D(D
vali
|y)= z|−2VPLSD(z|y)≤−2LL∗(z,y)+icdf(χ2
1
,α) .
ter spaceasinthe caseofstructuralnon-identifiabilities. (15)
(cid:8) (cid:9)

8
.
Optimization of the likelihood [13] minimizes both, the
contribution of the data RSS(y), and the mismatch
with the fixed prediction value z. The model response
F(D ) obtained after this parameter optimization
pred,θ∗
can be interpreted as a prediction z′ satisfying the con-
straint optimization problem [10] consideredfor the pre-
diction profile likelihood. It holds
1(z−F(D ,θ∗))2
LL∗(z,y;SD>0)− vali =LL∗(z′,y;SD=0),
2 SD2
(16)
i.e. the validation profile likelihood LL∗ can be scaled to
the prediction likelihood via
1(z′−z)2
PPL(z′|y)=VPLSD(z|y)− (17)
2 SD2
where z′ =F(θ∗(z,y,SD>0)) is the model response for
θ∗ estimated from z and y.
Optimizationwith nonlinearconstraintsis anumerically
challenging issue. Therefore, [17] provides a helpful way
to omit constraint optimization. The VPL can be cal-
culated with SD > 0 like a common least-squares min-
imization and is then afterwards rescaled to obtain the
PCI for the true value.
Acknowledgments
The authors thank our long-term experimental col-
laboration partners, especially Dr. Maria Bartolome-
RodriguezandProf.UrsulaKlingmu¨llerandtheirgroups
for their support and their experience in practically rel-
evant issues. In addition, the authors acknowledge fi-
nancial support provided by the bmbf-grants 0315766-
VirtualLiver, 0315415E-LungSysand 0313921-FRISYS.

9
Appendix A: Supplementary information
1. Re-parametrization
Parameter estimation, i.e. the prediction of a param-
eter value out of experimental data, can be seen as a
special case of a model prediction. Then, the parame-
terprofilelikelihoodcoincideswiththe predictionprofile
likelihoodandtherespectiveparameterconfidenceinter-
valscorrespondtopredictionconfidenceintervals. Inthis
sense,thepredictionprofilelikelihoodgeneralizesthepa-
rameterprofilelikelihood. Infact,theideaofthe predic-
tion profile likelihood and the calculation of prediction
confidence intervals, e.g. the choice of the threshold, is FIG. 3: A Monte-Carlo algorithm for calculating the profile
very intuitive for this special case. likelihoodthresholdempirically. Newnoiserealizationsyi(D)
Inothersituations,ananalogstrategywouldrequirea are utilized to calculate the distribution of PPLi(ztrue) −
re-parametrizationofthemodelinawaythatthedesired PPL ∗ i. The α quantile of this distribution can be used as
a threshold for prediction confidence intervals instead of the
modelpredictionisunambiguouslygivenbythevalueofa
single new parameter. Then, again the profile likelihood asymptotic threshold, i.e. instead of the α quantile of the χ2 1
distribution.
for the new parameter would give a confidence interval
fortheprediction. Inthiscase,withoutlossofgenerality
such a parameter can be denoted by θ′. Then, the re- A(2) B(2) C(2)
1 5 5 5
parametrization would be a transformation
1 1 1
0.2 0.2 0.2
T :{θ 1 ,...,θ np }→{θ 1 ′,...,θ n ′ p } (A1) 0.05 0.05 0.05
0.01 0.01 0.01
of the n parameters θ to new parameters θ′,...,θ′ 0.010.050.2 1 5 0.010.050.2 1 5 0.010.050.2 1 5
p 1 np A(10) B(10) C(10)
where all predictions for the condition D pred satisfy 5 5 5
1 1 1
F′(D pred ,θ′)=F′(D pred ,θ 1 ′) . (A2) 0.2 0.2 0.2
0.05 0.05 0.05
Here,F′ =F◦T−1denotesthemodelforthetransformed 0.01 0.01 0.01
0.010.050.2 1 5 0.010.050.2 1 5 0.010.050.2 1 5
parameters. For a transformation satisfying [A2], any A(50) B(50) C(50)
changeoftheparametersθ′,...,θ′ wouldnotaffectF′, 5 5 5
becauseT ischoseninawa 2 ythatt n h p eeffectofθ ,...,θ 1 1 1
2 nθ
0.2 0.2 0.2
is orthogonal to the effects of θ .
1 0.05 0.05 0.05
However,becauseODEsystemscanonlybesolvedan- 0.01 0.01 0.01
0.010.050.2 1 5 0.010.050.2 1 5 0.010.050.2 1 5
alyticallyforspecialcases,suchare-parametrizationcan-
not be found explicitly for most realistic models. This
restriction can be resolved numerically by an implicit
re-parametrization which is obtained by a constrained
nonlinear optimization procedure. This idea yields the
prediction profile likelihood
PPL(z)= max LL(y|θ) (A3)
θ∈{θ|F(Dpred,θ)=z}
which is obtained by maximization over the model pa-
rameters satisfying the constraint that the model re-
sponse F(D,θ∗) after fitting is equals to the considered
valuez fortheprediction. Inthis case,the‘newparame-
ter’ is the predicted value itself, i.e. z ≡θ′ and F′ is the
1
identity function.
Equation [A3] also resolves the formal issue which oc-
cursifthere isnotaunique parametersetθ givenbythe
constraint F(D ,θ) = z. If there are several such pa-
pred
rameter sets,the ambiguities either vanish by taking the
parameter set with maximize the log-likelihood, or they
arenotrelevantbecauseonlythevalueofthe maximized
log-likelihood enters the calculation.
dlohserht
laciripme
asymptotic threshold
FIG. 4: The Monte-Carlo approach allows a comparison of
the asymptotic thresholds with the empirically calculated,
i.e.thecorrectthresholds. Here,thethresholdscorresponding
to 0.05,0.1,...,0.95,0.99 confidencelevels havebeen plotted
for nine different prediction scenarios. In our example, the
asymptoticthresholdsareslightly toolargeforpredictionsof
A(t) and B(t) which makes the asymptotic confidence inter-
vals conservative.
2. Profile likelihood threshold
Asuitableparametertransformationmakesthepredic-
tionprofilelikelihoodequivalenttothe parameterprofile
likelihood. Therefore, the following discussion holds for
both, for parameter and for prediction confidence inter-
vals.
In general, fitting a model to experimental data re-
duces the residual sum of squares RSS. In the asymp-

10
toticcase,i.e.foralargenumberofdatapoints,itcanbe A(2) B(2) C(2)
shownthatthedecreaseofRSSduetofittingoneparam- 1 1 1
eterischi-squaredistributedwithonedegreeoffreedom.
0.5 0.5 0.5
Thisresultalsoholdsexactlyinthe non-asymptoticcase
for linear parameters. This outcome is utilized to define 0 0 0
0 0.5 1 0 0.5 1 0 0.5 1
theasymptoticthresholdforprofilelikelihoodconfidence
A(10) B(10) C(10)
intervals [Raue2009]. 1 1 1
For nonlinear parameters, the distribution of the de-
0.5 0.5 0.5
crease of the residual sum of squares by the parame-
ter estimation procedure, has not yet been derived for
0 0 0
the general setting. However, since the profile likelihood 0 0.5 1 0 0.5 1 0 0.5 1
A(50) B(50) C(50)
based confidence intervals are independent on bijective 1 1 1
transformations of the parameter space [Cox1994], the
assumption also holds if there is such a transformation, 0.5 0.5 0.5
which makes the parameter of interest linear at least
0 0 0
withinitsconfidenceinterval. Suchatransformationonly 0 0.5 1 0 0.5 1 0 0.5 1
has to exist, it is not required to derive it analytically. confidence level
A situation where such a transformation does not ex-
ist occurs if the nonlinearity yields a non-monotone de-
pendency of the profile likelihood, i.e. there are several
local minima in the confidence interval. In this case,
there is a larger decrease of the residual sum of squares
and the standard threshold yields conservative results,
i.e. the calculated confidence intervals are too large for
the desired confidence level α.
In Fig. 3, a procedure is presented for checking the
standard threshold. It is a Monte-Carlo analysis of the
impact of the nonlinear constraint used to calculate the
prediction profile likelihood on the magnitude of overfit-
ting. In Fig. 4, the asymptotic thresholds corresponding
to α = 0.05,0.1,...,0.95,0.99, i.e. the quantiles of the
χ2 distribution, are compared with the empirically cal-
1
culated thresholds for several prediction scenarios. For
the model
A → B → C (A4)
the asymptotic thresholds are slightly too large for pre-
dicting A(t) and B(t) on the basis of measurements of
C(t). This makes the asymptotic confidence intervals
conservative. The impact on the coverageis discussedin
the following section.
3. Coverage
The coverage
C =Prob(F(D ,θ )∈PCI (D|y)) (A5)
pred true α
is the probability that the PCI (z|y) contains the true
α
value F(D ,θ ). A desired property of any con-
pred true
fidence interval is that the coverage coincides with the
confidence level α.
Fig. 5 shows the estimated coverage of the predic-
tionconfidenceintervalscalculatedforninedifferentpre-
diction scenarios. In these scenarios A(2), B(2), C(2),
A(10),B(10),C(10),A(50),B(50),C(50)havebeenpre-
dicted, i.e. all three dynamic variables are predicted for
egarevoc
FIG.5: Coverageofthepredictionconfidenceintervalsforthe
consecutivemodel. Thehorizontalaxisistheconfidencelevel
α = {0.05,0.1,...,0.95,0.99} which constitutes the desired
coverage of the confidence intervals. The vertical axis is the
realized coverage obtained for 100 data realizations. The red
errorbarsaretheresultobtainedfortheasymptoticthreshold
whichyieldconservativeoutcomesforpredictionsofA(t)and
B(t). TheblackerrorbarsindicatetheresultsfortheMonte-
Carlo thresholds which shows almost perfect agreement with
theconfidencelevel in all prediction scenarios.
an early, an intermediate, and a late point in time. For
thisanalysis,ahundrednoiserealizationshavebeenana-
lyzed. Theerrorbarsplottedinthis figurearebootstrap
confidence intervals of the mean coverage.
The coverage obtained for the asymptotic threshold
(red) tends to be conservative, i.e. the true model re-
sponse is inside the confidence interval more frequently
as specified by the confidence level α. This means that
there are more false negatives than intended which does
not constitute a serious problem in terms of validity of
conclusions. In contrast, an anti-conservative coverage
wouldconstitute anissuebecauseanincreasedfalse pos-
itive rate could lead to invalid reasoning.
The coverage obtained by the adjusted thresholds ob-
tainedbytheMonte-CarloalgorithmshowninFig.3are
displayedbytheblackerrorbarsinFig.5. Here,thecov-
erage coincides with the confidence level which confirms
the validity respective the prediction profile likelihood
based confidence intervals.
4. Comparison of PCI and VCI
The validation profile likelihood satisfies
1(z −z)2
VPLSD(z|y)≤PPL(z |y)+ alt ∀z (A6)
alt 2 SD2 alt

11
Panel (A) shows the comparison for SE>SD. In this
case, the boundaries of the VCI and the PCI differ only
by a value around0.38. InPanel(B), SE is chosenequal
to SD. In Panels (C) and (D) SE is further decreased.
This corresponds to more informative data for predict-
ing the exact value of z. In these cases, the optimum of
thePPLisnarrowincomparisontovalidationdataerror
SD. Then, during fitting the model, a mismatch z−z∗
is predominantly explained by the observation error of
the validation data point. The difference of the bound-
aries of the confidence intervals increase and approach
the10%quantileoftheGaussiandistribution,i.e.avalue
icdf(N(0,SD=1),.95)=1.64 which is the one-sided 5%
confidence interval for a validation data point for a con-
stant model prediction, i.e. for SE→0.
5. Prior information
FIG. 6: Comparison of prediction and validation confidence
intervals. Panel(A)showsapredictionprofilelikelihood (red
If prior information about parameters is available,
line)with aratherflatshape. Here,thecurvatureofthepre-
e.g. a prior distribution π(θ), maximum likelihood esti-
dictionprofilelikelihoodcorrespondstoapredictionstandard
mation is replaced by maximum a-posteriori (MAP) es-
error SE = 2. In this case, the prediction confidence inter-
timation
vals are large (red shaded) and theincrease of the validation
confidence intervals (gray) is smaller than indicated by the
θˆ = argmaxρ(y|θ)π(θ) (A9)
validation data error SD. If the data is more informative, MAP
θ
i.e. SE decreases (panels B-D),theslope of prediction profile
= argmax(LL(y|θ)+log(π(θ))) , (A10)
likelihoodincreasesyieldinglargerdifferencebetweenthePCI θ
and VCI.
i.e. the parameters are estimated by maximizing the a-
posteriorprobability of the data andthe parameteresti-
i.e.theVPLSD(z|y)issmallerthantherighthandsideof
mates. Formostcommonpriors,MAPestimationcanbe
theinequalityforanyalternativepredictedvaluez alt . On performed by MLE using a penalized likelihood. As an
the one hand, the inequality can be utilized to interpret example, a log-normal prior for a parameter component
a difference between the respective confidence intervals. θ′ yields
Furthermore,theequationcanbeutilizedforconsistency
checks,e.g.toprovethenumericallycalculatedVPLand 1(log(θ′)−hθ′i)2
PPL. Small differences between the size of the VCISD LL prior =LL− 2 Var(θ′) +const . (A11)
andPCI indicate a flatpredictionprofilelikelihoodclose
to the threshold whereas deviations of the confidence in- Toincorporatepriorknowledge,thepresentedprediction
tervalsintheorderofmagnitudeofSD occurifthePPL profilelikelihoodapproachhastobegeneralizedtoMAP
hasalargeslope. This aspectis illustratedinthe follow- estimation and the penalized likelihood [A11] is used in-
ing. stead of the standard log-likelihood LL.
For illustration purpose, a quadratic prediction profile To illustrate the incorporation of prior knowledge for
likelihood parameter values, the initial concentration A(0) = θ is
3
assumed to be drawn from a log-normal distribution
z2
−2PPL(z)= (A7)
SE2
θ ∼logN(0,1) (A12)
3
with SE∈{0.1, 0.5, 1, 2} has been assumed. These four
with expectation hlog(θ )i = 0 and variance
settingsareshowninFig.6. Thepredictionprofilelikeli- 3
Var(log(θ )) = 0.1. For parameter estimation, this
hoodisshownasaredline. Forseveralz ,thequadratic 3
alt
is accounted for by using the penalized likelihood [A11],
term in [A6] is plotted by blue curves attached to the
i.e. by adding an additional term to the residual sum of
PPL. The VPL constitutes the infimum of these curves
squares.
which in this special case can be calculated analytically
As in the example in the main text, the calculation
and is given by
of the prediction and validation confidence intervals has
2beenrepeatedfort=0,10,...,100andallthreedynamic
z2SE2 z zSE2
−2VPLSD(z)= + − s.tates A(t), B(t), C(t). In this example, the true value
SD2+SE2 2 SD SD SD2+SE2 ! ofA(0)≡θ hasbeen drawnaccordingto the prior from
3
(A8) the log-normaldistribution [A12].
(cid:0) (cid:1) (cid:0) (cid:1)

12
Fig.7 shows the predictionprofile likelihoodfunctions the calculation of prediction and validation confidence
as curves in vertical direction as well as the respective intervals.
90% prediction confidence intervals as dark gray shaded Fig. 10 shows the long-term dynamics of this model,
regions. The prediction confidence intervals plotted in i.e.theoscillations. Inouranalysisonlytheinitialphase,
light color are obtained if θ is estimated without prior i.e. the first 1000 seconds have been considered. This
3
information. Because C is the measured compound in time interval is characterized by strong nonlinearity of
ourexample,thepredictionconfidenceintervalsforC are the model response with respect to the parameters and
much smaller than for A and B. However,also A and B constitutesacompromisesettingbetweenatransientand
yield bounded prediction confidence intervals which can an oscillatory dynamics.
be interpreted as observability of these dynamic states. Tab.1 summarizesthe modelparametersasthey have
Omitting the prior information yields larger prediction beenpublishedin[Kholodenko2000]. The Hillcoefficient
confidence intervals, especially for the unobserved states n is assumed to be equal to one. For the observational
A(t) and B(t). noiseofthevalidationdata,thesamenoiselevelasforthe
experimental data has been assumed, i.e. σ =SD=10.
6. Validation profile likelihood for the consecutive
reaction model 9. Experimental design conclusions
In the main text, prediction confidence intervals have The size of prediction confidence interval can be uti-
been shown for the consecutive reaction model. Fig. 8 lized to figure out informative experimental designs. If
shows the corresponding validation profile and the re- the information of a single data points is intended to be
spectivevalidationconfidenceintervalsforthesamenoise evaluated,thenthevalidationconfidenceintervalsareap-
realizationforalldynamicvariablesA(t),B(t),andC(t). propriate. If many experimental replicates are feasible,
Validation confidence intervals account for the measure- the average observation will have a small standard error
ment noise in a validation experiment. Therefore, they and then prediction confidence intervals can be used to
arelargerthanthe predictionconfidenceintervalsshown assess a design.
in the main text in Fig. 1, panels (c)-(e). Fig.11showsthesizeofthe90%predictionconfidence
Because Gaussian noise ε ∼ N(µ,SD2) has been as- intervals (upper row), i.e. the difference between the up-
sumed,thevalidationconfidenceintervalscoversnegative per and lower boundary, and the size of the validation
values if the true model response µ = F(D pred ,θ true ) is confidenceintervals(lowerrow)alongthetimeaxis. The
close to zero. sizeisplottedinabsoluteconcentrations(leftpanels)and
relativetothetotalamountoftheprotein(rightpanels).
Independently from the way of the assessment, Erk
7. Observability of the long-term dynamics (blue lines) yields the smallest prediction and validation
confidence intervals for 300<t≤1000. Therefore, mea-
surements of Erk in this time interval constitute very
In the main text, it has been discussed how to exploit
informative experimental designs for testing the model.
the prediction profile likelihood for observability analy-
As discussed in the main text, such a setting which is
ses. For the two step model
appropriate for validating the whole model is not infor-
mative for improving the model parameters. For such a
A →
θ1
B →
θ2
C (A13)
purpose, new experimental data has to be generated for
designs in which the model behavior is not yet precisely
it has been shown that measurements of the compound
specified, i.e. for a setting with large prediction or vali-
C which sample only the transient increase and there-
dation confidence intervals. In these terms, Erk∗∗ (gray
fore doesnot provideinformationaboutthe steady state
lines) is most informative in absolute units between 100
levelleadtonon-observabilityofA(t),andB(t)fort>0.
and 200 seconds. Also absolute measurements of Mek∗
In addition to that result, Fig. 9 shows prediction confi-
(red lines) and Mek∗∗ (green lines) along the whole time
dence intervals for C(t) for times much larger than the
axis are informative.
measurement times t = 0,2,...,20. C(t) becomes prac-
Ifonlytheamountofaphosphorylatedformrelativeto
tically non-observable for times which are much larger
the total concentration of the protein is experimentally
than the time sampling interval.
accessible, then the panels on the right should be eval-
uated to assess the power of a design. In our example,
the outcome for the prediction profile likelihood is very
8. Characteristics of the MAP kinase model
similar to the results obtained for absolute concentra-
tions. Again,Erkfort<200aswellasMek∗ andMek∗∗
To demonstrate the applicability of our approach in are most informative. For the validation confidence in-
a realistic setting, the published model of MAP kinase tervals, Raf and Raf∗ appear as informative because the
signaling[Kholodenko2000]hasbeenutilizedtoillustrate totalconcentrationofRafisthreetimessmallerthanthe

13
|     |     | symbol | description |     |     |     | value | lower boundary |     | upperboundary |     | units |     |     |     |
| --- | --- | ------ | ----------- | --- | --- | --- | ----- | -------------- | --- | ------------- | --- | ----- | --- | --- | --- |
nMs−1
|     |     | V1  | max.      | enzymerate  |                |     | 2.5   | 1e-8    |     | 1e6 |     |     |     |     |     |
| --- | --- | --- | --------- | ----------- | -------------- | --- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
|     |     | n   | Hill      | coefficient | of thefeedback |     |       | 1 1     |     |     | 1   |     | 1   |     |     |
|     |     | KI  | Michaelis |             | constant       |     |       | 9 1e-8  |     | 1e6 |     | nM  |     |     |     |
|     |     | K1  | Michaelis |             | constant       |     |       | 10 1e-8 |     | 1e6 |     | nM  |     |     |     |
|     |     | V2  | max.      | enzymerate  |                |     | 0.25  | 1e-8    |     | 1e6 |     | nMs | −1  |     |     |
|     |     | K2  | Michaelis |             | constant       |     |       | 8 1e-8  |     | 1e6 |     | nM  |     |     |     |
|     |     | k3  | catalytic |             | rate constant  |     | 0.025 | 1e-8    |     | 1e6 |     | nMs | −1  |     |     |
K3
|     |     |     | Michaelis |     | constant |     |     | 15 1e-8 |     | 1e6 |     | nM  |     |     |     |
| --- | --- | --- | --------- | --- | -------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
−1
|     |     | k4  | catalytic |     | rate constant |     | 0.025 | 1e-8    |     | 1e6 |     | nMs |     |     |     |
| --- | --- | --- | --------- | --- | ------------- | --- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
|     |     | K4  | Michaelis |     | constant      |     |       | 15 1e-8 |     | 1e6 |     | nM  |     |     |     |
nMs−1
|     |     | V5  | max.      | enzymerate |               |     | 0.75  | 1e-8    |     | 1e6 |     |       |     |     |     |
| --- | --- | --- | --------- | ---------- | ------------- | --- | ----- | ------- | --- | --- | --- | ----- | --- | --- | --- |
|     |     | K5  | Michaelis |            | constant      |     |       | 15 1e-8 |     | 1e6 |     | nM    |     |     |     |
|     |     | V6  | max.      | enzymerate |               |     | 0.75  | 1e-8    |     | 1e6 |     | nMs−1 |     |     |     |
|     |     | K6  | Michaelis |            | constant      |     |       | 15 1e-8 |     | 1e6 |     | nM    |     |     |     |
|     |     | k7  | catalytic |            | rate constant |     | 0.025 | 1e-8    |     | 1e6 |     | nMs   | −1  |     |     |
K7
|     |     |     | Michaelis |     | constant |     |     | 15 1e-8 |     | 1e6 |     | nM  |     |     |     |
| --- | --- | --- | --------- | --- | -------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
−1
|     |     | k8  | catalytic |     | rate constant |     | 0.025 | 1e-8    |     | 1e6 |     | nMs |     |     |     |
| --- | --- | --- | --------- | --- | ------------- | --- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
|     |     | K8  | Michaelis |     | constant      |     |       | 15 1e-8 |     | 1e6 |     | nM  |     |     |     |
−1
|     |     | V9    | max.      | enzymerate    |          |        | 0.5    | 1e-8               |     | 1e6                  |     | nMs |     |     |     |
| --- | --- | ----- | --------- | ------------- | -------- | ------ | ------ | ------------------ | --- | -------------------- | --- | --- | --- | --- | --- |
|     |     | K9    | Michaelis |               | constant |        |        | 15 1e-8            |     | 1e6                  |     | nM  |     |     |     |
|     |     | V10   | max.      | enzymerate    |          |        | 0.5    | 1e-8               |     | 1e6                  |     | nMs | −1  |     |     |
|     |     | K10   | max.      | enzymerate    |          |        |        | 15 1e-8            |     | 1e6                  |     | nM  |     |     |     |
|     |     | TABLE |           | I: Parameters | of       | theMAP | kinase | model as published |     | in [Kholodenko2000]. |     |     |     |     |     |
total amount of Mek and Erk. natinglyoptimizedonthelogarithmicscaleaswellasthe
|                        |        |         |                |     |         |              |     | common              | linear      | scale until | the     | optimizer      |         | converged      | to a    |
| ---------------------- | ------ | ------- | -------------- | --- | ------- | ------------ | --- | ------------------- | ----------- | ----------- | ------- | -------------- | ------- | -------------- | ------- |
|                        |        |         |                |     |         |              |     | common              | value       | on both     | scales. |                |         |                |         |
|                        |        | 10.     | Implementation |     |         |              |     |                     |             |             |         |                |         |                |         |
|                        |        |         |                |     |         |              |     | For the             | calculation |             | of the  | validation     | profile | likelihood,    |         |
|                        |        |         |                |     |         |              |     | 30 test predictions |             | z within    |         | the reasonable |         | range          | of pre- |
| The                    | cvodes | package | from           | the | Suite   | of Nonlinear |     |                     |             |             |         |                |         |                |         |
|                        |        |         |                |     |         |              |     | dictions            | given by    | the model   |         | structure      | and     | SD have        | been    |
| Differential/Algebraic |        |         | Equation       |     | Solvers | (SUNDIALS)   |     |                     |             |             |         |                |         |                |         |
|                        |        |         |                |     |         |              |     | evaluated           | to obtain   | an          | initial | guess          | of      | the likelihood |         |
[Hindmarsh2005]hasbeenusedforthenumericalintegra-
|             |           |               |     |             |                   |               |       | shape.                                         | Then the      | grid                               | is iteratively |            | refined | and/or   | en-      |
| ----------- | --------- | ------------- | --- | ----------- | ----------------- | ------------- | ----- | ---------------------------------------------- | ------------- | ---------------------------------- | -------------- | ---------- | ------- | -------- | -------- |
| tion of     | the ODEs  | and           | the | sensitivity | equations.        |               | MAT-  |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             |                   |               |       | larged until                                   | a smooth      |                                    | validation     | likelihood |         | covering | the      |
| LAB’s       | fmincon   | optimizer     | was | used        | to estimate       | the           | pa-   |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             |                   |               |       | whole confidence                               |               | interval                           | is             | obtained   | and     | local    | minima   |
| rameters.   | The       | gradient      | and | the Hessian | of                | the objective |       |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             |                   |               |       | havebeenremoved.                               |               | Forasingleprofilelikelihood,around |                |            |         |          |          |
| function    | have      | been provided |     | for the     | optimizer         | using         | the   |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             |                   |               |       | 102 to 103                                     | optimizations |                                    | were           | required.  |         |          |          |
| sensitivity | equations | [Leis1988]    |     | and         | the approximation |               |       |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             |                   |               |       | For the                                        | prediction    | profile                            |                | likelihood | the     | initial  | guess is |
|             |           | ∂2            |     | 1           | ∂F ∂F             |               |       |                                                |               |                                    |                |            |         |          |          |
|             |           |               |     |             | i i               |               |       | obtainedfromtheVPLbyequation[17]inthemaintext. |               |                                    |                |            |         |          |          |
|             |           |               | LL≈ |             |                   |               | (A14) |                                                |               |                                    |                |            |         |          |          |
∂θ ∂θ σ 2 ∂θ ∂θ The gaps in this guess are then filled by nonlinear con-
|     |     | j k |     | i i | j k |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
X
|     |     |     |     |     |     |     |     | strainedoptimization. |     |     | Iftheconstraintoptimizationpro- |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------------- | --- | --- | ------------------------------- | --- | --- | --- | --- |
of the second derivatives [Press1992]. Within a single ceduredidnotconverge,thevalidationdataerrorSDhas
optimization procedure, the parameters have been alter- beeniterativelydecreasedbyfactors100,10−1,...,10−5.
[Bayarri2004] M. J. Bayarri and J. O. Berger. The interplay [Cooley1989] T. F. Cooley, W. R. Parke, and S. Chib . Pre-
of Bayesian and frequentist analysis. Statistical Science, dictiveefficiencyforsimplenonlinearmodels. Journal of
| 1:58–80 | 2004. |     |     |     |     |     |     | Econometrics, |     | 40(1):33–44, |     | 1989. |     |     |     |
| ------- | ----- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------------ | --- | ----- | --- | --- | --- |
[Bjornstad1990] J. F.Bjornstad. Predictivelikelihood: A re- [Cox1994] D. Cox and D. V. Hinkley. Theoretical Statistics.
view. Statistical Science, 2:242–254 1990. Chapman & Hall, London, 1994.
[Booth1998] J.G.BoothandJ.P.Hobert.Standarderrorsof [Davison1997] A. C. Davison and D. V. Hinkley. Bootstrap
predictioningeneralizedlinearmixedmodels. Journalof methods and their application. Cambridge University
the American Statistical Association, 93:262–267, 1998. Press, Cambridge, 1997.
[Butler1986] R. W. Butler. Predictive likelihood inference [DiCiccio1987] T.DiCiccioandR.Tibshirani.Bootstrapcon-
with applications. Journal of the Royal Statistical So- fidenceintervals and bootstrap approximations. Journal
ciety, Series B, 48(1):1–38, 1986. oftheAmericanStatisticalAssociation,82(397):163–170,

14
1987. est Neighbour searches and the curse of dimensionality.
[Feder1968] P. I. Feder. On the distribution of the Log Like- Journal of the Institute of Mathematics and its Applica-
lihood Ratio test statistic when the true parameter is tions, 24: 59–70, 1979.
”near”theboundariesofthehypothesisregions. TheAn- [Marjoram2003] P. Marjoram, J. Molitor, V. Plagnol, and
nals of Mathematical Statistics, 39(6):2044–2055, 1968. S. Tavare. Markov Chain Monte Carlo without likeli-
[Gelman2003] A. Gelman and J. B. Carlin and H. S. Stern hoods. PNAS, 100(26): 15324–15328, 2003.
and D. B. Rubin Bayesian data analysis, Second Edi- [Meeker1995] W. Meeker and L. Escobar. Teaching about
tion(Chapman&Hall/CRCTextsinStatisticalScience). approximateconfidenceregionsbased on maximumlike-
Chapman & Hall, London, 2003. lihoodestimation. TheAmericanStatistician,49(1): 48–
[Hindmarsh2005] A. C. Hindmarsh, C. S. Woodward et al. 53, 1995.
SUNDIALS:Suiteofnonlinearanddifferential/algebraic [Molinaro2005] A.M.Molinaro,R.Simon,andR.M.Pfeiffer.
equation solvers. ACM Transactions on Mathematical Predictionerrorestimation: Acomparisonofresampling
Software, 31(3):363–396, 2005. methods. Bioinformatics, 21(15):3301–3307, 2005.
[Hinkley1979] D. Hinkley. Predictive likelihood. The Annals [Swameye2003] I.Swameye,T.Mu¨ller,J.Timmer,O.Sandra,
of Statistics, 7(4):718–728, 1979. and U. Klingmu¨ller. Identification of nucleocytoplasmic
[Hlavacek2009] W.S.Hlavacek. Howtodealwithlargemod- cycling as a remote sensor in cellular signaling by data-
els? Molecular Systems Biology, 5:240–242, 2009. based modeling. PNAS, 100(3):1028-1033, 2003.
[Joshi2006] M. Joshi, A. Seidel-Morgenstern, and A. Krem- [Press1992] W. H. Press, B. P. Flannery, S. A. Saul, and
ling. Exploiting the bootstrap method for quantify- W. T. Vetterling. Numerical recipes. Cambridge Uni-
ingparameterconfidenceintervalsindynamicalsystems. versity Press, Cambridge, 1992.
Metabolic Engineering, 8(5):447–455, 2006. [Raue2009] A. Raue, U. Klingmu¨ller et al, and J. Timmer.
[Kass1998] R. E. Kass, B. P. Carlin, A. Gelman, and Structural and practical identifiability analysis of par-
R. M. Neal. Markov Chain Monte Carlo in practice: tially observed dynamical models by exploiting the pro-
A roundtable discussion. The American Statistician, file likelihood. Bioinformatics, 25:1923–1929, 2009.
52(2):93–100, 1998. [Raue2010] A.Raue,V.Becker,U.Klingmu¨ller, andJ. Tim-
[Kholodenko2000] B. N. Kholodenko. Negative feedback mer. Identifiability and observability analysis for exper-
and ultrasensitivity can bring about oscillations in the imental design in non-linear dynamical models. Chaos,
mitogen-activated protein kinase cascades. European 20(4):045105, 2010.
Journal of Biochemistry, 267(6):1583–1588, 2000. [Sachs1984] L. Sachs. Applied statistics: A handbook of tech-
[Kreutz2007] C. Kreutz, J. Timmer et al. An error model niques. Springer,New York,1984.
for protein quantification. Bioinformatics, 23(20):2747– [Scott1991] D.W.Scott,W.David,andM.P.Wand.Feasibil-
2753, 2007. ityofmultivariatedensityestimates.Biometrika,78:197–
[Kreutz2009] C.Kreutz,andJ.Timmer.Systemsbiology: ex- 205, 1991.
perimentaldesign. FEBSJournal,276(4):923–942, 2009. [Seber1989] G.A.F.SeberandC.J.Wild. Nonlinear regres-
[Leis1988] J.LeisandM.Kramer. Thesimultaneoussolution sion. Wiley, New York,1989.
andsensitivityanalysisofsystemsdescribedbyordinary [Venzon1988] D.J.VenzonandS.H.Moolgavkar. Amethod
differentialequations. ACM Transactions on Mathemat- for computing profile-likelihood-based confidence inter-
ical Software, 14(1):45–60, 1988. vals. Applied Statistics, 37(1):87–94, 1988.
[Marimont1979] R. B. Marimont and M. B. Shapiro. Near-

15
FIG. 7: The curvesin vertical direction are the prediction profile likelihood functions for A(t)(left panel), B(t) (middle),and
C(t) (right panel) if a log-normal prior for θ3 is assumed. The respective 90% confidence intervals are plotted in dark gray.
The light gray regions indicate the90% confidence intervals if theparameter θ3 is estimated without prior information.
FIG.8: TheleftpanelshowsthevalidationconfidenceintervalsfortheunobservedstateA(t). Thevalidationprofilelikelihood
functionsareplottedascurvesinverticaldirection. Fortheplottingtheconfidenceintervalsalongthetimeaxis,theVCIshave
beeninterconnectedbycubicpiecewiseinterpolation. Validationconfidenceintervalsandvalidationprofilelikelihoodfunctions
for the intermediate unobserved state B(t) are shown in the middleand for C(t) in theright panel.
| FIG. 9:        | Prediction | confidence      |      | intervals       | for the extrapolation |             |
| -------------- | ---------- | --------------- | ---- | --------------- | --------------------- | ----------- |
| of C(t)        | to time    | points          | much | larger than     | the measurement       |             |
| times. Because |            | in this example |      | theexperimental |                       | design does |
notprovidesufficientinformationaboutthesteadystatelevel
| of C(t),     | the prediction |         | confidence | intervals       | diverge | and the |
| ------------ | -------------- | ------- | ---------- | --------------- | ------- | ------- |
| steady state | C(t)           | for t→∞ | is         | non-observable. |         |         |

16
Raf Raf*
50 50
0 0
0 5000 0 5000
Mek Mek* Mek**
200 200
50
100 100
0 0 0
0 5000 0 5000 0 5000
Erk Erk* Erk**
200 50 200
100 100
0 0 0
0 5000 0 5000 0 5000
time
noitartnecnoc
FIG. 10: The long-term dynamics of the MAP kinase model
shows regular oscillations. In our analysis, thefirst 1000 sec-
onds,ashighlightedbygraybackgroundcolor,havebeenan-
alyzed as a compromise between a transient and oscillatory
dynamics.
150
100
50
0
200 400 600 800 1000
ezis
ICP
abs. size [nM] rel. to total conc.
Raf
0.5
Raf*
0.4 Mek
0.3 Mek*
0.2 Mek**
Erk
0.1
Erk*
0
200 400 600 800 1000 Erk**
150
100
50
0
200 400 600 800 1000
ezis
ICV
0.6
0.5
0.4
0.3
0.2
0.1
0
200 400 600 800 1000
time [s]
FIG. 11: Size of the prediction confidence intervals for the
dynamic states of the MAP kinase model. The left panels
showthesize oftheconfidenceintervalsin absoluteunits. In
thepanelsontheright,thesizeisplottedrelativetothetotal
concentration of a protein. The upper row shows the results
for the prediction confidence intervals, the lower row for the
validation confidenceintervals.