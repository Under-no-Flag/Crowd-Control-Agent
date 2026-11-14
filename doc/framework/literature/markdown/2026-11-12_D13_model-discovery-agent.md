| MODEL        |     | DISCOVERY |          | AGENT: |     |            |     |     |        |
| ------------ | --- | --------- | -------- | ------ | --- | ---------- | --- | --- | ------ |
| LLM-ASSISTED |     |           | BAYESIAN |        |     |            |     |     |        |
|              |     |           |          |        |     | EXPERIMENT |     |     | DESIGN |
DATA-EFFICIENT
| FOR   |     |        |     |     | DISCOVERY |     | OF  | MECHANISTIC |     |
| ----- | --- | ------ | --- | --- | --------- | --- | --- | ----------- | --- |
| WORLD |     | MODELS |     |     |           |     |     |             |     |
KevinMurphy
Dept. ComputerScience
Univ. BritishColumbia,Canada.
ABSTRACT
Predictingtheanswertointerventional“whatif”questions—theoutcomeofan
|     | action | never | taken — requires | a   | mechanistic, | causal | model, | not a curve | fit; and |
| --- | ------ | ----- | ---------------- | --- | ------------ | ------ | ------ | ----------- | -------- |
learningsuchamodelrequiresexperiments,becausepassivedataleavesitsmech-
6202 guA 01  ]IA.sc[  1v69690.8062:viXra
|     | anisms      | unidentified. | Experiments                                             |     | are expensive, | so  | the central | problem | is data |
| --- | ----------- | ------------- | ------------------------------------------------------- | --- | -------------- | --- | ----------- | ------- | ------- |
|     | efficiency. |               | WepresenttheModelDiscoveryAgent(MDA),whichcouplesalarge |     |                |     |             |         |         |
languagemodel(LLM),usedasaproposerofcandidatestructures,withstandard
|     | Bayesian | machinery   | — sequential     |     | Monte     | Carlo (SMC) | for         | parameter    | and struc- |
| --- | -------- | ----------- | ---------------- | --- | --------- | ----------- | ----------- | ------------ | ---------- |
|     | ture     | posteriors, | simulation-based |     | inference | (SBI) for   | intractable | likelihoods, | and        |
value-of-information(VoI)forexperimentdesign—todiscoverlatentmechanis-
|     | tic  | world models | from few     | interventions. |            | MDA operates | in                  | the M-open | setting:    |
| --- | ---- | ------------ | ------------ | -------------- | ---------- | ------------ | ------------------- | ---------- | ----------- |
|     | when | the truth    | lies outside | the current    | hypothesis |              | class, a predictive |            | check flags |
theinadequacyandtheproposerexpandsthehypothesisspacewithanewmodel
|     | whoseparametersarethenidentifiedbydesignedexperiments.  |                |         |                                               |           |          |              | Weshowthatdis-   |          |
| --- | ------------------------------------------------------- | -------------- | ------- | --------------------------------------------- | --------- | -------- | ------------ | ---------------- | -------- |
|     | coveryanddesignreinforce:                               |                |         | thedesignstepidentifiesthemechanismthediscov- |           |          |              |                  |          |
|     | ery                                                     | step proposes, | and the | identified                                    | mechanism | improves | predictions, |                  | enabling |
|     | furtherdiscoveriesfromtheremainingunexplainedresiduals. |                |         |                                               |           |          |              | Onthreedifferent |          |
benchmarks—coveringphysics(FORCEBENCH,(Wiemannetal.,2026)),chem-
|     | istry     | (CHEMBENCH, | (Kabra         | et al., | 2026))            | and biology       | (NEURONBENCH, |            | a new        |
| --- | --------- | ----------- | -------------- | ------- | ----------------- | ----------------- | ------------- | ---------- | ------------ |
|     | partially | observed    | single-neuron  |         | electrophysiology |                   | benchmark     | we create) | — we         |
|     | show      | that        | MDA sets a new | SOTA    | in terms          | of data-efficient |               | model      | learning and |
reliableinterventionalforecastingability.
1 INTRODUCTION
Much of what we want from a predictive model is interventional: not “what will happen?” but
“what would happen if I did a?” (e.g., predicting the effect of administering a drug to a patient
that it has never received, launching a probe on an orbit it has never flown, or deploying a policy
neverenactedbefore).Suchinterventionalquestionscannotingeneralbeansweredbyamodelfitto
passiveobservation,howeverflexible: twomechanismscanagreeonallobserveddatayetdisagree
under intervention. Answering interventional queries requires a mechanistic or causal model of
thedata-generatingprocess(Pearl,2009;Richens&Everitt,2024).1 Suchmechanisticmodelsare
also the foundation of true scientific understanding (Salmon, 1984; Krenn et al., 2022; Messeri &
Crockett,2024;Bajorath,2025;Serre&Pavlick,2025;Krameretal.,2026).
Unfortunately, a latent mechanistic model is typically unidentifiable from observation alone: the
passive data underdetermines it, and only intervening — perturbing the system and watching how
itresponds—breaksthedegeneracy. Butexperimentsareexpensive(alabassay, aclinicaltrial),
1Notethatthispaperisconcernedwith“level2”causality,tousetheterminologyofPearl’scausalladder
(Pearl,2009;Bareinboimetal.,2022);thiscanbehandledwithstandarddecision-theoreticmachinery(Dawid,
2015),anddoesnotneedthemorecomplexmachineryrequiredfor“level3”counterfactualreasoning(Dawid,
2000).
1

whichmakestheoperativeproblemdataefficiency: identifythemechanism,wellenoughtoanswer
thequeries,inasfewexperimentsaspossible. ThisistheclassicalremitofBayesianexperimental
design—choosetheinterventionwhoseoutcomeismostinformative(Lindley,1956;Chaloner&
Verdinelli, 1995; Rainforth et al., 2024) — but it has rarely2 been combined with the open-ended
hypothesiscreationthatscientificdiscoverydemands.
To tackle these problems, we present the Model Discovery Agent (MDA). This uses a large lan-
guage model (LLM), which contains useful prior knowledge (Kıcıman et al., 2024), to propose
candidate mechanisms, given a natural-language description of the domain and any initial obser-
vational data. We then combine this with standard Bayesian machinery: sequential Monte Carlo
(SMC) for computing the posterior over parameters and structures and the model evidence, and
value-of-information(VoI)maximizationforchoosingthenextexperiment. Weextendthestandard
BayesianmachinerytotheM-openregime,wherethetruemechanismmaylieoutsidetheproposed
hypothesisclass(Bernardo&Smith,1994;Kelter,2020). Wedothisbytestingifthecurrentbest
hypothesis fails an out-of-sample predictive check; if so, we expand the hypothesis space (using
theLLM),andthendesignanexperimenttoidentifythenewmodel’sparameters(usingVoI).We
findthatdiscoveryanddesignreinforceeachother: theexperimentidentifiesthenovelmechanism
theproposalintroduced,andtheidentifiedmechanismimprovesthemodel’sforecasts,enablingthe
detectionofevermoresubtlepredictiveerrors(c.f.,(Buehler,2026)).
We validate MDA on three sets of benchmarks, covering physics (FORCEBENCH, based on
(Wiemann et al., 2026)), chemistry (CHEMBENCH, based on (Kabra et al., 2026)) and biology
(NEURONBENCH,anewsingle-neuronelectrophysiologybenchmarkwecreate3). Ineachcase,we
showthatMDAissubstantiallymoredata-efficientthanpureLLMbaselines. Insummary,wemake
3contributions: wedeveloptheMDAmethod;weestablishnewSOTAperformanceontwoexist-
inginteractivescientificdiscoverybenchmarks;andwecreateanewbenchmark(NEURONBENCH),
whichaddsfeaturessuchaspartialobservabilityandstochasticitythataremissinginexistingbench-
marks.
2 PROBLEM STATEMENT
Modelingassumptions. Weconsideranagentinteractingwithanunknown“blackbox”dynamical
system, thatmapsanoptionalsequenceofinputsorcontrolsignalsx
1:T
, forx
t
∈ X ⊂ Rdx, toa
sequence of noisy observations, y
1:T
, for y
t
∈ Y ⊂ Rdy, in response to an optional perturbation
or intervention a ∈ A, and an optional setting of the initial condition of the system state ι ∈
Z ⊂ Rdz. WLOG,weassumethetruedatageneratingprocesscanberepresentedbyalatent-state
dynamical system, or state space model (SSM), as shown in Fig. 5. The latent dynamics (which
(cid:0) (cid:1)
maybedeterministicorstochastic)aregivenbyz ∼ p z | z , x ;do(a,θ) ,wheredo(a,θ)
t+1 t+1 t t
representstheparametersofthesystemafterapplyinginterventiona.4 Thenoisyobservationmodel
(cid:0) (cid:1)
is y ∼ p y | z ; θ , and the initial condition is given by z ∼ p(z | ι). A static input-output
t t t 0 0
systemisaspecialcasewithT =1.
Data. We define an experiment design as ξ = (ι,a,x ), where x is the input at step t (if
1:T t
present). Ifι=[],itmeanstheinitialstateofthesystemischosenatrandomfromsomedistribution
p(z ). If a = [], it means we use the original unperturbed system parameters θ. The agent is
0
presented with an initial dataset D = {(ξi,yi ) : i = 1 : N }, where each sample is drawn
0 0 0,1:T 0
from the system using yi ∼ p(·|ξi), We assume the initial designs are from from the default
0,1:T 0
(unperturbed or “wild-type”) system, but they may use different input sequences xi. The agent is
thengivenabudgetofB turnstointeractwiththesystem. Ateachstep, itdesignsanexperiment
ξ , and then collects data y from the environment, to create D = (ξ ,y ). It can use this
b b,1:T b b b,1:T
2SeeSection5fordiscussionofpriorwork.
3Benchmarkavailableathttps://github.com/murphyk/neuronbench
4Wedistinguishtheinterventionactiona,asusedinthecausalityliterature,fromtheactionsequencex ,
1:T
asusedintheRLandcontroltheoryliterature,becausetheyplayslightlydifferentroles: theformerchanges
themechanism(parameters)oftheunderlyingsystem, whereasthelattercorrespondstochangingthesetof
inputsorcovariatesappliedtoafixedsystem.Ofcourse,wecanalwaysdefinex =a,butwechoosetokeep
0
themseparatefornotationalclarity.
2

Yukawa: accuracy--complexity Pareto (open-ended pool, AI-Feynman style)
Pareto frontier fit on:
short-range only (r≤2.5)
+long-range probes (r=5,6)
|     |     |     | 4   |     |     | 2.1 |
| --- | --- | --- | --- | --- | --- | --- |
1/r
]tniop atad / stib[ ycaruccanI
|     |     |     | 3   |     |     | 1 rorre ecrof evitaler |
| --- | --- | --- | --- | --- | --- | ---------------------- |
K1(r/λ)/λ
|     |     |     | 2   | 1/rp (fractional) |     | (1+Acosω0t)./5r22 |
| --- | --- | --- | --- | ----------------- | --- | ----------------- |
(1+tanh)/2r2
e−r/λ/r2
|     |     |     | 1    |     |           | 0.26 |
| --- | --- | --- | ---- | --- | --------- | ---- |
|     |     |     | 0    |     | K1(r/λ)/λ | 0.13 |
|     |     |     | 0 20 | 40  | 60 80     | 100  |
Complexity [bits]
| (a) |     |     |     |     | (b) |     |
| --- | --- | --- | --- | --- | --- | --- |
Figure 1: (a) The MDA discovery loop. See Algorithm 1 for details. (Figure based on (Elteto et al., 2026,
Fig.2).) (b) Accuracy-complexity Pareto frontier for models discovered by MDA in the YUKAWA physics
environment.Bothaxesinbitsonalinearscalesotheconvexcornerisobvious.They-axisisinaccuracy,the
|     | (cid:12) | (cid:12) |     |     |     |     |
| --- | -------- | -------- | --- | --- | --- | --- |
absoluterelativeforceerrorinbits,(cid:12)log (F /F )(cid:12).SeeSection4.1fordetails.(Figurebasedon(Udrescu
|     | 2   | pred true |     |     |     |     |
| --- | --- | --------- | --- | --- | --- | --- |
&Tegmark,2020,Fig1)).
knowledgetoupdateitsbeliefsabouttheunderlyingmodel,p b =p(m|D 0:b ),wheremspecifiesthe
SSMstructureandparameters,andthisbeliefcanbeusedtodesignthenextexperiment.
Evaluation. After B rounds, each agent has the training set D = D 0:B ; the MDA agent also
tr
hasitsfinalbeliefstate,p . Whenworkingwithsyntheticallygenerateddata,wecancomparethe
B
agent’sestimatedmodeldirectlywiththetruemodelusinganappropriatemetric. However,inthe
generalcase,werelyonmeasuringout-of-samplepredictionerrorinresponsetoasetofnoveltest
| ξ = {ξi | : i = 1 : | N }. |     |     |     |     |
| ------- | --------- | ---- | --- | --- | --- | --- |
experiments, test test We define the corresponding ground truth test set as
={(ξi,s(yi
D te )):i=1:N test },wheres(y 1:T )isasetoffeaturesofinterestwewantthemodel
1:T
to predict. In the simplest setting we use s(y ) = y , but for complex observations, we can
|     |     | 1:T | 1:T |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
usesummarystatisticsthatcapturerelevanthighlevelpatterns. Forexample,for NEURONBENCH
in Section 4.3, we use s(y ) = {n }, which is the number of spikes at each input strength k.
|     | 1:T | k   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
(cid:80)Ntestℓ(sˆi,si),
We evaluate performance using the average loss, L = 1 where sˆi is the agent’s
Ntest i=1
predictionforthefeaturesontestinputi.
At a high level, our setup is a transductive problem similar to the ARC-AGI challenges5, except
our domains use continuous-valued actions and observations, and are derived from real scientific
problems.
3 METHODS
Overview. The MDA method is visualized in Fig. 1a; see Algorithm 1 for detailed pseudocode.
At each step, the agent updates its belief state p = p(m|D ), which is a posterior distribution
|     |     | b   | 0:b |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
over models or hypotheses m. Then it chooses the next experiment by maximizing the expected
value of information, ξ b+1 = argmax ξ∈Ξ VoI(ξ). It runs the experiment and updates its dataset
by appending D . After B rounds, the agent is asked to forecast the outcomes to some novel
b+1
experimentalconditions. Wegivethedetailsbelow.
Sequential Bayesian inference. The belief state p = p(m|D ) is a posterior over models m,
|     |     |     | b   | 0:b |     |     |
| --- | --- | --- | --- | --- | --- | --- |
represented as a set of N particles. Each model m encodes the structure of the system, as in a
m
structuralcausalmodel(SCM)(Pearl,2009).ThisposteriorisupdatedusingSequentialMonteCarlo
5See https://arcprize.org/arc-agi.
|     |     | ARC-1 | and ARC-2 | are passive | transduction | problems, |
| --- | --- | ----- | --------- | ----------- | ------------ | --------- |
wherexiisa2dinputgrid(specifiedbytheenvironment,nottheagent)andyiistheresulting2doutputgrid,
andthegoalistolearnp(y test |x test ,D tr ), whereD tr isafixedsetof3(x,y)pairs. ARC-3involvesdynamic
interactionwitha2dgridworld,wheretheagentactivelycontrolsthesequencex 1:T andobservesy 1:T ,which
ismorelikeoursetting.
3

(SMC),followingtheModelSMCmethodof(Wahletal.,2026)andSMC-Smethodof(Piriyakulkij
etal.,2024); seeAlgorithm2forthepseudocode. WeuseanLLMtoproposeanewmodelgiven
the set of previous hypotheses, their corresponding residual errors (derived from the data), and an
initialtextprompt(context)C. Wedenotethisproposaldistributionbyp(m |{mn },D ).
b b−1 0:b
After proposing a new model (particle), we evaluate its evidence (marginal likelihood), Z =
m
(cid:82)
p(D |m)= p(D |m,θ)p(θ|m)dθ,usingtheadaptive-temperedSMCmethodshowninAlgo-
0:b 0:b
rithm3. (See(Naessethetal.,2019;Chopin&Papaspiliopoulos,2020)formoredetails.) Crucially,
the integration over model parameters provides an automatic Occam penalty factor for complex
modelswithmanyparameters(MacKay,1991). Thus,overthecourseofinference,wewillgetaset
ofhypothesesthattradeoffcomplexitywithmodelfit,asshowninFig.1b.
Likelihood functions. To compute the likelihood, p(D |m,θ) = (cid:81) p(yi |ξi,m,θ), we
0:b i∈D0:b 1:T
consider two strategies. If the latent dynamics are a deterministic function of the initial con-
ditions, z , then we can use p(y |z ,m,θ) = (cid:81)T p(y |z ,m,θ) where z = mt(z ) =
0 1:T 0 t=1 t t t θ 0
m (···(m (z ))) is z pushed through the forwards model t times. If the latent dynamics are
θ θ 0 0
stochastic,wecanusetheparticlefiltermethodofAlgorithm4toapproximatep(y |z ,m,θ) =
1:T 0
(cid:82) (cid:81)
p(y |z ,m,θ)p(z |z ,m,θ)dz .
t t t t t−1 1:T
Forsomeproblems(suchas NEURONBENCH),individualtrajectoriesareverynoisy,soaper-time
step likelihood p(y |z ) is not meaningful. In such cases, we convert the trajectory into a set of
t t
globalsummarystatistics,s (y ),anduseatrajectory-levellikelihoodoftheformp(y |m,θ)=
j 1:T 1:T
(cid:81)J
p(s (y )|m,θ), as is standard in the simulation based inference literature (Deistler et al.,
j=1 j 1:T
2025). InSectionA.4wepresentsomeinitialresultsonlearningthesesummarystatisticss(y)as
wellasthemodelitself.
Expanding and shrinking the hypothesis space. SMC can update the posterior over hypothe-
ses(models)givenobservations. However, intheM-opencase(Bernardo&Smith,1994;Kelter,
2020), we may need to expand the hypothesis space to account for a novel mechanism. To do
this, we use a predictive check, i.e., a held-out interventional forecast (c.f., (Kelter, 2020)). If the
error is too large, MDA expands the hypothesis space by prompting the LLM to suggest a novel
unnamed mechanism (which is endowed with broad (“uninformative”) priors). (This is analogous
to the Breaker–Builder method of (Buehler, 2026), and is how MDA can create new knowledge,
overcomingalimitationofpureLLM-baseddiscovery(Zahavy,2026).) Conversely,iftheposterior
hasconfidentlyidentifiedamodelthatfitswell, wereducethenumberofhypotheses, topreventa
proliferationofnearduplicates,whichdiminishesperformance. SeeSectionA.2formoredetailson
MDA’smeta-controller.
Experimentdesign. Wechoosetheexperimentwhoseoutcomeismostinformativeaboutwhich
hypothesis is true: ξ⋆ = argmax I(M;Y | D) (Lindley, 1956; Box & Hill, 1967; Chaloner
ξ∈Ξ ξ
& Verdinelli, 1995; Rainforth et al., 2024). This is called the Value of Information (VoI) for an
experiment. For the case of deterministic latent dynamics, and Gaussian observation noise, we
can derive a simple analytic expression for the VoI, shown in Eq. (5). This picks the design with
highest posterior-predictive variance of the outcome. Since the per-structure parameter posteriors
are usually fairly concentrated, this variance is dominated by cross-model disagreement. We can
optimize the VoI for small design spaces by simply enumerating each choice and scoring it. For
largercontinuousspaces,weuseCMA-ES(Hansen,2016). Asbaselines,wealsoconsiderrandom
designsandLLM-proposeddesigns(asin(Guptaetal.,2025;Wiemannetal.,2026)).
Prediction. Once we have accumulated the full dataset D , and created the posterior over hy-
0:B
potheses,p =p(m|D ),weevaluatethemodelintermsofitsabilitytoforecasttheoutcomeof
B 0:B
novelexperiments. Forsimplicity,wefocusonpredictingtheposteriormeanofeachscalaroutput,
E[Y |ξ,D ,p ],whichisoptimalwhenusingℓ loss. Weconsider3methods:
0:B B 2
• Bayes-forecast,E[Y |ξ,mˆ]withmˆ =argmax p (m)beingtheMAPmodel.6
m B
6In general, the Bayes-forecast can use the full Bayes model average p(Y|ξ,D ) =
(cid:80) (cid:82) 0:B
p(m,θ|D )p(Y|m,θ,ξ)dθ, asproposedin(Self&Cheeseman,1987). Forexample, supposewe
m 0:B
wanttopredicttheexpectednumberofneuronspikesn
c
atinputcurrentlevelc,asrequiredinNEURONBENCH
4

• LLM-forecast, E[Y | ξ,mˆ] with mˆ = LLM(D ) being an LLM-generated model, created
0:B
usingstandardcodesynthesismethods. (Thisistheapproachusedin(Wiemannetal.,2026).)
• ICL-forecast,E[Y | ξ,D ]: thisisanin-contextLLM-basedpredictorthatconditionsonthe
0:B
collecteddataanddirectlypredictstheexpectedoutput,withoutusinganykindofexplicitmodel
(c.f.,(Leeetal.,2026)).
4 EXPERIMENTAL RESULTS
In this section, we summarize some our our experimental results on various benchmarks from
physics, biology and chemistry (see Table 3). We show that the MDA method reduces held-out
interventionalpredictiveerrormuchfaster(intermsofnumberofexperiments)thanthebaselines.
WegivemoredetailsinSectionC,SectionDandSectionE.
Commonprotocol. EverybenchmarkisrunthroughthesamedesignloopforB≤8experiments.
Ateachsteptheagentselectsthenextexperimentwithadesignfunctionf —random,LLM-
design
proposed,orBayesianVoI—andaftereachstepweforecastheld-outinterventionaloutcomeswitha
forecasterf (Bayes-,LLM-,orICL-forecast;Section3)andscorethembymean-squarederror
predict
againstthegroundtruth. Wereportthisheld-outerrorasafunctionofthenumberofexperiments;
because all datasets are synthetic and the true model is known, in some domains we additionally
checkwhethertherecoveredmodelissymbolicallyequivalenttothetruth.Thetwocanonicalagents
are“MDA”(VoIdesign+Bayes-forecast)andthe“LLMagent”(LLMdesign+LLM-forecast).
4.1 FORCEBENCH: DISCOVERINGFORCELAWS
Benchmark. Inthissection,wegiveabriefdescriptionof FORCEBENCH,whichisourwrapper
on top of the DISCOVERPHYSICS benchmark from (Wiemann et al., 2026). (We do not change
theunderlyingbenchmark,merelytheinterface,tomakeitcompatiblewithourotherbenchmarks.)
FORCEBENCH requires an agent to infer an unknown but novel force law governing the behavior
of two or more particles in a 2d space. The agent can control the initial location and velocity of
one of the particles, as it is launched, as well as a few other environment parameters. (In practice
we discretize the design space into a fixed menu of 13 different combinations, listed in Table 5.)
Theperformanceofthelearnedmodelisassessedonatestsetwhichprobesthemodel’spredictive
performanceinnovelexperimentalsettingsbeyondthetrainingset. Followingthepaper,wereport
thisintermsofthenormalizedMSE,(nMSE=MSE/test-trajectoryvariance). SeeSectionC.1for
furtherdetails.
Modeling assumptions. The agent assumes the unknown force can be represented as a Green’s
function F, and asks the LLM to propose various candidates (see Section G for details of the
prompt). It then derives the acceleration using Newton’s law, and integrates this to get velocity,
andthenintegratesthisagaintogeneratethetrajectory. Itassumesthelikelihoodp(y |ξ,F,θ)is
1:T
Gaussian,asinEq.(3),andthendoesposteriorinferenceoverF andexperimentdesignfollowing
theMDArecipe.
Dataefficiencyexperiments. InFig.2,weshowtheperformanceofMDAvsthebaselineLLM
agentaggregatedoverallsixofthetwo-particleworlds(seeFig.7andFig.8fortheperformance
plotsforall11worlds). Foreachofthe6worlds, wesample3randominitialconditions, androll
out 3 trajectories per IC. Both agents use the same design space, and for the LLM they either use
Opus4.7(thebestmodelreportedin(Wiemannetal.,2026))orthecheaperDeepSeek-v4Pro. On
theleftweplotthenMSEoftheforecastforuptoB =8steps.7 Ontherightweplotthefractionof
discussedinSection4.3,wherecisspecifiedaspartoftheexperimentdesignξ.Theposteriormeancanbeap-
(cid:80)
proximatedfromtheweightedsetofparticlesusingnˆ =E[s|ξ=c,D]= p(m ,θ |D)s(m (ξ=c,θ ))),
c i i i i i
wheres(z )isthenumberofspikesintracez ,andz =m (ξ,θ )isthedeterministicouputofrunning
1:T 1:T 1:T i i
modelm withparametersθ oninputξ=c.
i i
7FortheOpusLLMbaseline,wealsoruntheiragentinitsnative“unthrottled”mode,inwhichitperforms
multiple experiments per step. Thus 16 rounds of their agent performs ∼ 41 experiments on average. The
nMSEof0.013wegetusingthismethodmatchesthe0.01reportedintheirpaper,validatingourexperimental
pipeline.
5

101
100
10−1
10−2
10−3
1 2 4 8 16 32
number of experiments Na
)naem-oeg
,ESMn(
ESM
dezilamron
prediction error vs. experiments
100
80
60 numerically accurate (nMSE <0.1) un-throttled (native protocol)
40
DP paper (Opus agent) 20
0
1 2 4 8
number of experiments Na
)1.0<
ESMn
,snur
%( etarucca
yllaciremun
ForceBench (DiscoverPhysics protocol, all 6 worlds): MDA lifts even a cheap base model (DeepSeek) to near-Opus accuracy in a few experiments, while the pure agent stays weak
pass rate vs. experiments
MDA (Opus 4.7)
MDA (DeepSeek v4) LLM agent (Opus 4.7) LLM agent (DeepSeek v4)
Figure 2: Data efficiency on FORCEBENCH, aggregated over all six two-particle worlds. Left: we plot
nMSE(geometricmeanoverthe6×9runs)vsnumberofexperiments.Errorbarsare±1standarderror.The
redsquareistheresultofthe“unthrottled”baselineagent,andmatchesthepaper. Right: weplotfractionof
runswherenMSEdropsbelowthe0.1threshold.Seetextfordetails.
runswheretheprediction“passes”,followingthepaper’sdefinitionofapassasnMSE≤ 0.1. (We
excludethepaper’stextualexplanationcriterionaspartofthedefinitionof“pass”becausewefound
ittobeunreliable;seeSectionC.7fordiscussion.)FrombothplotsweseethatMDAissubstantially
moredataefficientthantheLLMbaseline,andthatOpusisbetterthanDeepseek. SeeTable8fora
listofthelawsdiscoveredbyeachagentafterB =8experiments.
Example: Yukawa world. As a concrete example, we consider YUKAWA world, whose force
law has the form F = q q K (r/λ)/λ, where K is the modified Bessel function and λ = 2.
i j 1 1
Theagentcanchoosetheinitiallaunchradiusr andspeedv ofthetargetparticle. Thescreened
0 0
kernel K (r/λ)/λ and the power laws that fit its short-range behaviour are nearly identical for
1
r ≤ λanddivergeonlyatlongerrange(wherethescreeninghasdecayed), soaprobemustreach
past the screening length to break the tie: a short-range launch leaves the candidate trajectories
indistinguishable, while a long-range launch makes the true Yukawa fan out from its near-misses
(visualized in trajectory space in Fig. 14, Section C). By maximizing the VoI, the agent therefore
designslong-rangeprobes.
Theeffectofthelongrangeexperimenttriggersan“aha”momentfortheagent. Thisisvisualized
in thePareto curvein Fig.1b whichplots modelson theaccuracy–complexity frontier. With only
short-range data, the true kernel sits mid-frontier with no edge over its near-misses; only after an
informativelong-rangeprobeisaddeddoesthefrontiershiftdown,makingthetruemodeldropto
theconvexcorner—themomentwheretheagenttruly“groks”theconcept. (Notethatthex-axis
in Fig. 1b is a Bayesian description length, −log p(m | D) — the posterior code-length of each
2
candidatelaw. Unlikeapurelysyntacticcomplexity,suchastheHalsteadmetricusedin(Kasenberg
etal.,2026),thisisdata-dependent: itrewardsalawonlytotheextenttheevidencesupportsit.)
4.2 CHEMBENCH: DISCOVERINGENZYME-KINETICRATELAWS
Benchmark. In this section, we briefly describe CHEMBENCH, which is our wrapper on top
of ACTIVESCIBENCH-CHEM from (Kabra et al., 2026). (We don’t change the underlying
benchmark, just the interface, to make it compatible with our other benchmarks.) The prob-
lem is to learn a function mapping seven controllable inputs (substrate, inhibitor, second sub-
strate and product concentrations, enzyme loading, temperature and pH) to a reaction rate r:
(cid:0) (cid:1)
r =f C ,C ,C ,C ,Enz,T,pH; θ . SeeTable1forsomeexamples. Theexperimentergetsto
A I B P
setthe7inputvariables,ι = x ,andobservesthescalarresponse. Notethatthisproblemisaspe-
0
cialcaseofourSSMsetup,sincethereisnotemporalevolution. Followingthepaper,Wemeasure
performanceusingtheheld-outroot-mean-squaredlog-error(RMSLE).Ifthisisbelowϵ=0.01,we
saythelawis“numericallyexact”. Wealsocheckforsymbolicequivalencewiththetruth(which
theycallStructuralAccuracy)usingsympy. SeeSectionD.1forfurtherdetails.
6

80
70
60
50
40
30
20
10
0
35 810 20 40 60
experiment budget B (total)
)sdees
2(
sksat
63
fo
%
Symbolic accuracy (recovered form = truth) Numerically equivalent (RMSLE <0.01)
60
MDA (VoI)
MDA (Mean)
LLM-AutoSciLab (full) 50
40
30
20
10
0
35 810 20 40 60
experiment budget B (total)
Figure3:DataefficiencycurvesforCHEMBENCH.Weplotmeanperformance±1SEoverthe36tasks,two
seeds. Left: symbolicaccuracy. Right: numericalequivalence(EXACC,RMSLE< 0.01;thehead-to-head
Table 9 additionally reports the released benchmark’s own looser 0.05 threshold, for comparability with its
publishednumbers). MDA(VoI)risestoitsceilingwithin∼8experimentsandleadsonsymbolicaccuracyat
everybudget;LLM-AUTOSCILABonlycatchesupbyB =60.Onnumericalaccuracy,LLM-AUTOSCILAB
catchesupsooner,butthisisbecauseofoverfitting(seeTable1).
Modeling assumptions. The agent assumes the unknown function f can be represented as an
algebraic equation, and asks the LLM to propose various candidates (see Section G for details of
(cid:0)
the prompt). It assumes a Gaussian likelihood with multiplicative noise, p(y|ξ,f,θ) = N! y |
(cid:1)
f(ξ,θ), σ ,f(ξ,θ) , to match the benchmark’s noise model, and its RMSLE metric. Given this
rel
model,theagentdoesposteriorinferenceoverf andexperimentdesignfollowingtheMDArecipe.
VoIoptimization. MDAbydefaultusesVoItopickthedesign. However,following(Kabraetal.,
2026), we also create a baseline which we call MDA (MEAN), which picks the design of highest
posterior-mean rate — an exploit/peak-seeking acquisition, as in Bayesian optimisation — rather
than the most model-discriminating one: ξ⋆ = argmax E (cid:2) r(ξ;m,θ) (cid:3) . Both designs
mean ξ∈Ξ m,θ|D
areone-step(myopic);theydifferonlyintheobjective—exploitthepredictedrateversusdiscrim-
inatebetweenmechanisms. Wemaximiseeitherobjectiveoverthecontinuous7-DdesignboxΞin
oneoftwoways:byMonte-Carlo(drawn =48candidatedesigns—log-uniformontheconcentra-
c
tion/enzymeaxes,uniformonT/pH—andtaketheargmax)orwithCMA-ES(Hansen,2016)over
theboxatthesame48objectiveevaluations. Wefindthelattermethodissignificantlybetter,sowe
useitbydefault.
Data efficiency experiments. In this section, we compare MDA to LLM-AUTOSCILAB from
(Kabraetal.,2026),whichwasthepreviousSOTAonthisbenchmark. Followingtheirexperiment
protocol,weuseastratified36-tasksubset(12domains×easy/medium/hard)attwoseeds.Figure3
shows the data efficiency learning curves, which show that MDA is far more sample-efficient: it
reaches its ceiling within about 8 experiments (overall SA ≈56%), whereas LLM-AUTOSCILAB
onlyreachesSA≈42%byB =60.8 SeeSectionD.2formoreresults.
Example. Table 1 shows the laws recovered on three representative domains. MDA returns in-
terpretable mechanisms — exactly the true form for substrate inhibition, and the correct inhi-
bition/saturation structure elsewhere (although sometimes with a spurious extra factor). LLM-
AUTOSCILAB’sPySRinsteadreturnsnumerically-fitbutmechanisticallymeaninglessexpressions
— nested 10alog(·) and stretched-exponential forms — that can score a low RMSLE (even 0.001
onthehardnoncompetitivedomain)whilebeingsymbolicallywrong: thehigh-exact/low-symbolic
pathologydiscussedin(Kabraetal.,2026).
8Our result of 42% SA is higher than the 35.1% SA score they report in their paper, because we re-
placedtheiruseofgpt-4o-miniwithOpus4.7, tobecomparabletoMDA.Note, however, thatwestick
toQwen2.5-7Bfortheadaptiveensembleusedbytheircode. (Wealsoverifiedthatdroppingthisensemble
componentsubstantiallyhurtperformanceoftheirmethod.)
7

Domain Truelaw MDArecovers LLM-AUTOSCILABrecovers
kEnzC
substrateinhib.(easy) A sameform✓(.007) Enz(arCA+...)×(.23)
K +C +C2/K
m A A i √
kEnzC
noncompetitive(hard) A Hill×noncomp.≈(.018) 100.87log(0.5 Enz/(CI+·))×(.001)
(1+C /K )(K +C )
I i m A
Michaelis–Menten(easy) kEnzC A +spuriouse−Ea/RT ≈(.017) 100.43log(EnzT0.37/·)×(.015)
K +C
m A
Table 1: Representative recovered laws (best config, B=60). Parenthesised value is held-out
RMSLE; ✓ = symbolic form recovered, ≈ = correct structure with a spurious extra factor, × =
mechanisticallywrong. MDArecoversthemechanismineverycase; LLM-AUTOSCILAB’sPySR
fitsthenumberswithunphysicalexpressions—lowRMSLE,nomechanism(thehardnoncompet-
itiverowscoresRMSLE0.001yetissymbolicallymeaningless).
4.3 NEURONBENCH: DISCOVERINGION-CHANNELMECHANISMS
Benchmark. We design a new benchmark, NEURONBENCH, by creating 6 “mystery neurons”,
based on the generalized Hodgkin-Huxley (HH) model, which are a set of nonlinear ODEs for
describingthespikingbehaviorofneurons(seeSectionE.2fordetailsofHHmodels).Eachmystery
neuronhasincomingcurrentrepresentedbyI +I +I +I ,whereNaisthesodiumchannel,
Na K L Z
Kisthepotassiumchannel,Listheleakchannel,andZ isanovelmembranemechanismthatwe
design,inordertopreventtheLLMfromsimplyrecallingthemodelfrommemory(inmostworlds
anaddedchannel,butinoneamodificationoftheexistingNa+ channelratherthananewcurrent).
The experimental protocol allows the agent to specify the input signal (an electrical current) over
time. Weassumethisischosenfromasetof9templatedsignalshapes. Inaddition,theagentcan
optionally apply 3 different kinds of ion channel blockers that change the underlying mechanism
(seeSectionE.3fordetails). Sothetotaldesignspacehas9×4=36discreteoptions.
Modeling assumptions. The agent assumes the data can be represented by some kind of HH
modelm,andaskstheLLMtoproposevariouscandidates(seeSectionGfordetailsoftheprompt).
ItthenconvertsthisintoanODEthatdefinesthedeterministicdynamicsp(z |z ,x ) = δ(z =
t t−1 t t
(cid:0) (cid:1)
m(z ,x ;θ)),wherethelatentstateisz = V(t), gatingvariables definedinEq.(24). Finally
t−1 t t
itintegratesthisODEovertimetogetacandidatetrajectoryz fromwhichthenoiselessvoltage
1:T
traceV(1:T)canbeextracted. However,ratherthanevaluatingtheabilityofthemodeltoexactly
matchanobservedtrace(whichcanbevery“wiggly”andhardtopredict,eveninthedeterministic
regime),wereducethetracetoasummarystatistics,anduseasyntheticlikelihood(Deistleretal.,
2025)oftheformp(s(y )|ξ,m,θ). Forexample,ifs(y)isthenumberofspikesinthetracey,we
1:T
canusethePoissonlikelihoodp(s(y )|ξ,m,θ)inEq.(32). Wethendoposteriorinferenceover
1:T
mandexperimentdesignfollowingtheMDArecipe.
Dataefficiencyexperiments. InFig.4, weshowtesterrorvsnumberofexperimentsforallsix
worlds. For each world the LLM is shown only the phenotype (the observable signature, not the
mechanism)andproposes2–5candidatechannels,whichwemapontoasharedchannellibrary;the
truth is sometimes not proposed — e.g. on Z-REBOUND the LLM omits the low-threshold inward
current—agenuineM-openmissthatwekeeprepresentablesotheresidualcanreopenthepool.
MDAthenrunsPoisson-evidenceselectionoverthatpoolwithVoI-designedexperiments. Wesee
thattheBayes-forecaster(blue)issignificantlybetterthanthein-contextforecaster(purple)onevery
world;andwithintheBayes-forecasterfamily,VoIandLLM-proposedexperimentdesignperform
similarlyandbothbeatrandomdesign.
Stochastic extension. The worlds above use a deterministic Hodgkin–Huxley forward model,
which can be represented by a deterministic ODE, so the likelihood is closed-form. In Sec-
tion F.1 we make the latent dynamics stochastic (by adding finite-channel gating noise), turning
themodelintoanSDE.Wecallthisbenchmark NEURONBENCHSTOCH. Thecorrespondinglike-
lihood p(y | ξ,m,θ) is now intractable — the one regime none of our other benchmarks reach.
In Section F.1, we show that a deterministic likelihood gives poor results (the method confidently
selectsthewrongmodel),whereasaparticlefilterapproximationtothemarginallikelihood(Algo-
8

102
101
100
10−1
0 2 4 6 8
)gol
,2sekips(
ESM
tsacerof
tuo-dleh
z rebound [6 hyp.] h sag [4 hyp.] ca rebound [5 hyp.]
0 2 4 6 8 0 2 4 6 8
102
101
100
10−1
0 2 4 6 8
number of experiments Na
)gol
,2sekips(
ESM
tsacerof
tuo-dleh
Open-ended (-open) NeuronBench: the LLM PROPOSES the candidate channels per world (2--5 hypotheses); MDA's SMC+VoI then discovers and forecasts
BBaayyeess--ffoorreeccaasstt IICCLL--ffoorreeccaasstt VoI acquisition LLM acquisition random acquisition
d type [6 hyp.] na fatigue [3 hyp.] textbook M [4 hyp.] (textbook)
0 2 4 6 8 0 2 4 6 8
number of experiments Na number of experiments Na
Figure4: DataefficiencyonallsixNEURONBENCHworlds(Opus4.7). ForeachworldtheLLMproposes
thecandidatechannelsfromthephenotype(2–5hypotheses,showninthepaneltitle),andthenMDAdesigns
experimentstoconfirmorrefutethesehypotheses. Aftereachexperiment, weplottheforecastaccuracyon
thetest data. Colour=forecaster (blueBayes-forecast, purple in-contextforecast), line style=acquisition
(VoIsolid, LLMdashed, randomdotted); held-outinterventionalforecastMSE(spikes2, log)vs.numberof
experiments;shadedbandsare±1SEover3randominitialconditions.TheBayes-forecasterdominatesthein-
contextforecastereverywhere;withintheBayesfamilyVoIandLLMdesignaresimilarandbothbeatrandom.
rithm4)givesthecorrectresults. UnfortunatelyrunningaparticlefilterinsidethetemperedSMC
algorithm(neededtocomputetheevidence)—whichisinturnnestedinsideoftheSMCalgorithm
over models — is very slow. Fortunately we show that we can learn a suitable summary statistic
function(usinga1dconvolutionalneuralnetwork),whichspeedthingsupby∼104×. Furthermore,
because the summary is learned, this simulation-based likelihood adapts to whatever mechanisms
theLLMproposes,ratherthanneedingahand-craftedfeatureperhypothesis.
5 RELATED WORK
• Causalmodelsforinterventionalprediction. Predicting“whatif”questionsusingcausalmod-
els is discussed at length in (Pearl, 2009). Recently Richens & Everitt (2024) proved that an
agentthatcanrobustlypredictacrossafullrangeofinterventions(distributionshifts)musthave
implicitlylearnedacausalworldmodel, andgiveamethodtoextractitfromthepredictor. We
insteadexplicitlyrepresentthecausalmodel,sothatwecanleveragepriorknowledgefromLLMs
(Kıcımanetal.,2024;Banetal.,2025),reasonoverouruncertaintyusingBayesianmethods,and
provideaninterpretablemodeltotheuser.
• Bayesian experimental design. Choosing the most informative experiment is the classical
model-discrimination objective of (Lindley, 1956), reviewed in (Chaloner & Verdinelli, 1995;
Rainforth et al., 2024); modern work scales it with amortised and gradient estimators (Foster
etal.,2021). OurVoIistheLindleyobjectivereadoffatwo-levelSMCposterior,asderivedin
Eq.(5).
• Simulation-based inference. When the likelihood is intractable, SBI learns it or the posterior
fromsimulations(Cranmeretal.,2020),andlearned/embeddingsummarystatisticsareawhole
subfieldoftheirown(Fearnhead&Prangle,2012;Chenetal.,2021;Radevetal.,2022).
• LLMsforscientificdiscovery. LLMshavebeenusedtoproposescientifichypothesesinmany
papers,includingfromstaticdatasets(Romera-Paredesetal.,2024;Wahletal.,2026;Kasenberg
etal.,2026;Aygu¨netal.,2026;Xie&Wilson,2026)aswellasactivelycollecteddatasetsfrom
agent-designedexperiments(Piriyakulkijetal.,2024;Abhyankaretal.,2026;Eltetoetal.,2026;
Prystawski et al., 2026; Jagadish et al., 2026). Our work is in the latter camp, differing mainly
inhowwehandletheM-openregimeinsideSMC,thediversityofdomains, andcomparingto
SOTALLMbaselinesratherthanstrawmensuchasrandomdesigns.
• Benchmarksforinteractivescientificdiscovery. Variousbenchmarksevaluateagentsthatlearn
scientificlawsbyinteractiveexperimentation:webuildonDISCOVERPHYSICS(Wiemannetal.,
2026) and ACTIVESCIBENCH-CHEM (Kabra et al., 2026), add our own NEURONBENCH, and
maytargetotherssuchasNEWTONBENCH(Zhengetal.,2026)infuture.
9

|     |     |     | x   |     | x   |     | x   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | 0   |     | 1   |     | 2   |     |     |     |
|     |     |     | z   |     | z   |     | z   |     | z   |     |
|     |     | ι   | 0   |     | 1   |     | 2   | ··· | T   |     |
|     |     |     | y 0 |     | y 1 |     | y 2 |     | y T |     |
do(a)
a
θ
Figure 5: The world as a controlled, intervenable state-space model (Eq. (1)). A latent state z (white)
t
evolvesunderthemechanismθ(orange;itparameterizeseverytransition)andemitsalossy,noisyobservation
y (grey)—ingeneralonlyy isseen.Optionalexogenousinputs/covariatesx (blue,dashed)andtheinitial
| t   |     |     | 1:T |     |     |     |     | t   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
conditionι(whichsetsz )areshiftsintheinputstoafixedmechanism.Aninterventiondo(a)iscategorically
0
| different:thelightningboltstrikesθitself,changingthemechanismtoθ |     |         |         |     |     |     | a . |     |     |     |
| ---------------------------------------------------------------- | --- | ------- | ------- | --- | --- | --- | --- | --- | --- | --- |
| A METHOD:                                                        |     | FURTHER | DETAILS |     |     |     |     |     |     |     |
A.1 MODELINGASSUMPTIONS
Weassumetheunknowndynamicalsystemisrepresentedbyastatespacemodel,asshowninFig.5.
Thiscorrespondstothefollowingprobabilisticmodelm:
|     |     | (cid:0) |                 |     | (cid:1) | (cid:0) | (cid:1) |          |      |     |
| --- | --- | ------- | --------------- | --- | ------- | ------- | ------- | -------- | ---- | --- |
|     | z   | ∼p z    | |z , x ;do(a,θ) |     | ,       | y ∼p y  | |z ; θ  | , z ∼p(z | |ι). | (1) |
|     | t+1 |         | t+1 t t         |     |         | t       | t t     | 0        | 0    |     |
wheredo(a,θ)representstheparametersofthesystemafterapplyinginterventiona.Anexperiment
design ξ (the choice of initial conditions and control knobs the agent selects) fixes the induced
interventiona; wethereforewritedo(ξ)fortheintervenedsystemwhenthedesignisthedecision
variable, as in the VoI objective below. The SSM assumption is without loss of generality, since
any non-Markovian model can be converted to Markov form, as long as the latent state space is
allowed to grow. If the latent dynamics are deterministic (an assumption we relax in Section F),
mt(z ;θ),wheremt
thenz = istheforwardsmodeliteratedttimes. Ifweadditionalassumethe
|     | t   | 0   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observationnoiseisGaussian,wehave
|     |     |     | p(y | |z ,m,θ)=N(y |     | |mt(z | ;θ),σ2) |     |     | (2) |
| --- | --- | --- | --- | ------------ | --- | ----- | ------- | --- | --- | --- |
|     |     |     |     | t t          |     | t     | 0       |     |     |     |
Hence for conditionally independent observations, the likelihood of a parameter vector θ given
| modelmandinitialconditionsz |     |     | 0   | is  |     |     |     |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T
|     |     |     |     |           | (cid:89) | |mt(z | ;θ),σ2) |     |     |     |
| --- | --- | --- | --- | --------- | -------- | ----- | ------- | --- | --- | --- |
|     |     |     | p(y | |z ,m,θ)= |          | N(y   |         |     |     | (3) |
|     |     |     | 1:T | 0         |          | t     | 0       |     |     |     |
t=1
A.2 INFERENCEALGORITHMS
Thisappendixgivesthepseudocodeforourouteractive-inferenceloop(Algorithm1,andthethree
nestedinferencelayersofSection3:
• Algorithm 2 computes posterior over LLM-proposed structures : p(m|D ) ≈
0:b
|     | (cid:80)Nmw | 1[m=m |            |        |      |        |     |     |     |     |
| --- | ----------- | ----- | ---------- | ------ | ---- | ------ | --- | --- | --- | --- |
|     |             | i     | i ],wherew | i =p(m | i |D | 0:b ). |     |     |     |     |
i=1
• Algorithm3usesper-structureadaptive-temperedSMCtocomputetheposterioroverthe
(cid:80)Np
parametersforeachmodel: p(θ|m,D ) ≈ W 1[θ = θ ], andtheevidenceZ =
|     |     |     |     |     | 0:b | i=1 | i   | i   |     | m   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | p(D | |m) |     |     |     |     |     |     |     |     |
0:b
10

Algorithm 1 MDA discovery loop — the outer layer that wraps model inference (Algorithm 2)
with value-of-information experiment design. It acquires one experiment per round (batch size 1)
andre-infersp(m|D)onthegrowingdataset.
defMDA(B, C, D
0
; τ
r
, R
max
, τ
p
)→p(m|D
0:B
), {E[Y |ξ
q
,D
0:B
]}
q
1: p(m|D 0 )← MODEL-INFERENCE(D 0 , C; R m =R max , N m =N m max) ▷Alg.2: initialpool+
refinement
2: forb=1...Bdo
3: ξ⋆ ← ARGMAXξ∈Ξ VoI (cid:0) ξ; p(m|D 0:b−1 ) (cid:1)
4: y b ← OBSERVE(ξ⋆); D 0:b ←D 0:b−1 ∪{(ξ⋆,y b )}
5: m∗ ← argmax m p(m | D 0:b−1 ); r∗ ← RESIDUAL(m∗, D 0:b ); p∗ ← max m p(m |
D ) ▷bestform’sfitr∗andclass-posteriorconcentrationp∗
0:b−1
6: R m ←R max if r∗ >τ r else 0 ▷M-open: createnewformwhenresidualistoohigh
7: N m ←N m minif p∗ >τ p ∧r∗ ≤τ r else N m max ▷ESS-adaptivepool: shrinkif
concentratedandwellfitting
8: p(m|D 0:b )← MODEL-INFERENCE(D 0:b , C; R m , N m ) ▷re-weight;exploreiftriggered;
poolcappedatN
m
9: endfor
10: returnp(m|D 0:B )andforecastsE[Y |ξ q , D 0:B ]forheld-outtestdesignsξ q ∼Q
Algorithm2ModelinferenceoverN modelparticlesforR refinementrounds(soO(N R )
m m m m
LLM calls — the dominant cost): a batch of LLM-proposed structures, or sequential refinement
whoseproposalconditionsonthefitresidualsoftheentireparticlepool(asinSMC-S(Piriyakulkij
etal.,2024)),ratherthanasingleancestorparticle(asinModelSMC(Wahletal.,2026)). PARAM-
POSTERIORisAlgorithm3.
(cid:0) (cid:1)
defMODEL-INFERENCE(D,C;R
m
,N
m
,N
new
)→ p(m|D), pˆ(D)
1: proposeN m structures{m i }N i= m 1 fromtheLLMgivenC (orenumeratethespace)
(stochastic dynamics, optional) auto-select the observation model o ∈
{PF(Alg.4), featuresyntheticlik., learneds } by cost-aware VoI (Eq. (11)); if o=s ,
ϕ ϕ
(re)fit the learned summary on the current pool’s prior-predictive simulations. PARAM-
POSTERIOR’s LOGLIK thenuseso; becauses ϕ isonlysufficientforthecurrent pool,thisrefit
repeatswheneverthepoolchanges(hereandatline7),andaparticle-filterspot-checkflagsan
insufficientsummary(App.A,“Sufficiencyasthehypothesispoolgrows”).
2: (·, logZˆ i )← PARAM-POSTERIOR(D,m i )foreachi ▷evidencelogpˆ(D |m i )
3: p(m i |D)←softmax i (logZˆ i ) ▷uniformstructureprior
4: forr =1...R m do ▷sequentialrefinement
5: ρ j ← RESIDUALS(m j ,D)foreverypooledstructurem j ▷fitreportoverallpriorattempts
6: {m′ l }N l= n 1 ew ∼q (cid:0) m (cid:12) (cid:12){(m j ,ρ j )}| j p = o 1 ol|, C, D (cid:1) fromtheLLM ▷proposeabatchof
N ≪N newstructuresjointly
new m
7: add{m′ l }tothepool;re-score(lines2–3);evidence-prunethepoolbacktoN m
8: endfor
9: returnp(m|D)={(p(m i |D),m i )}, pˆ(D)= (cid:80) i p(m i )Zˆ i
• Algorithm 4 uses the bootstrap particle filter to compute the likelihood p(D|m,θ) using
pˆ(y | m,θ) = (cid:81) (cid:0) 1 (cid:80) w(i)(cid:1) , where wi is the weight of particle i. This is an
1:T t Nz i t t
unbiasedestimatethatplugsintotheper-classtemperedSMC(Algorithm3)asitsLOGLIK,
which returns the model evidence Z = p(D|m). (In Section F.1 we discuss a way to
m
avoidthisinnerPFlikelihoodapproximationbylearningasyntheticlikelihoodmodel.) If
thelatentsaredeterministic,wehaveN =1,andcanusethelikelihoodinEq.(3)without
z
needingPFatall.
MDA meta-controller. The main MDA algorithm, shown in Algorithm 1, is a fairly standard
sequentialBayesianexperimentdesignloop. ItusesanSMCsubroutinetoupdatetheposteriorover
modelsp(m|D )afterobtainingD fromtheb’thexperiment.However,itaddstwonovelties,both
0:b b
ofwhichturnouttobeimportantforgoodperformanceinchallengingdomains(seeFig.16).
11

Algorithm 3 Per-class adaptive-tempering SMC over N parameter particles. Returns particles,
p
weights, and logZ . ESS = ( (cid:80) W )2/ (cid:80) W2; η is the target ESS fraction, R the number of
m i i p
rejuvenationmovespertemperaturerung,andtheannealingschedulerunsforatmostJ rungs—
p
soLOGLIKiscalledO(N
p
R
p
J
p
)times(itischeap,andLLM-free). ℓ
i
isalog-likelihood;LOGLIK
istheexactGaussianfordeterministicdynamics(seeEq.(3))or,forstochasticdynamics,theauto-
selectedobservationmodel—theparticlefilterofAlgorithm4,orthecheapersyntheticlikelihood
onfixedfeatures/alearnedsummarys (Eq.(8)). Parameterpriorsareuniformovertheproposer’s
ϕ
declared bounds, so the random-walk Metropolis rejuvenation accepts on the tempered-likelihood
ratioalone,withproposalsoutsidethesupportrejected.
defPARAM-POSTERIOR(D,m)→({θ
i
},{W
i
},logZ
m
)
1: sampleθ i ∼p(·|m)fori=1..N p ; W i ←1/N p ; λ←0; logZ m ←0
2: ℓ i ← LOGLIK(m,θ i ) ▷Gaussian(det.);elsePF(Alg.4)/feature-ors ϕ -syntheticlik.(stoch.)
3: whileλ<1do ▷≤J p annealingrungs
4: pick∆λ∈(0, 1−λ]bybisectionsothatESS (cid:0) {W i e∆λℓi} (cid:1) =ηN p
5: logZ m +=log (cid:80) i W i e∆λℓi ▷evidenceincrement
6: W i ←W i e∆λℓi (cid:14)(cid:80) j W j e∆λℓj; λ+=∆λ
7: resample{θ i }∝{W i }; W i ←1/N p
8: forr =1...R p do ▷random-walkMetropolisattemperatureλ
9: propose θ i ′ ∼ q(· | θ i ); ℓ′ i ← LOGLIK(m,θ i ′); set (θ i ,ℓ i ) ← (θ i ′,ℓ′ i ) w.p.
min{1,eλ(ℓ′
i
−ℓi)}
10: endfor
11: endwhile
Algorithm4Bootstrapparticlefilterforlogℓˆ= logp(D | m,θ),theunbiasedlikelihoodestimate
(cid:98)
that replaces the exact-likelihood line of Algorithm 3 (turning it into a pseudo-marginal sampler
over(θ,z )). ItsamplesN latent-statepathsz1:Nz overtheT observationsteps;thetransitionis
1:T z 1:T
sub-stepped(for NEURONBENCH, theEuler–MaruyamadiscretisationoftheFox–LugatingSDE,
Eq.(33)). Alltheθ-dependenceisinthetransition(line3);theobservationnoiseσ isfixed,sothe
emission(line4)doesnotdependonθ.ThesumovertheT observationstepsistheloop(lines2–7);
thefilterrunsinO(N T)time.
z
defPARTICLE-FILTER(D,m,θ)→logℓˆ
1: z 0 j ←z 0 forj =1...N z ; logℓˆ←0
2: foreachobservationt=1...T do
3: z t j ∼p (cid:0) z t |z t j −1 ,θ (cid:1) ∀j ▷samplethestochastictransition(Euler–Maruyama;nodensity
needed)
4: w t j ←N (cid:0) y t ; g(z t j), σ (cid:1) ∀j ▷emissionontheobservedcoordinateg(z t )=V t ;σfixed,no
θ
5: logℓˆ+=log (cid:0) 1 (cid:80) wj(cid:1) ▷incrementallogmarginal(runningsumovert)
Nz j t
6:
resample{zj}∝{wj}
t t
7: endfor
8:
returnlogℓˆ
• It handles the M-open setting, in which we prompt the LLM to consider new hypotheses
(beyond the current set of particles) if the residual error r∗ of the current best (MAP)
model,m∗,isaboveathresholdτ . (Thiscanhappeniftheagentreceivesaninformative
r
butsurprisingobservation.) InpracticewedothisbysettingR toR >0;thisenables
m max
R roundsinwhichweproposeabatchofN newmodels,addthemtothecurrentpool,
m new
and then pick the top N based on their evidence. Following the SMC-S (Piriyakulkij
m
etal.,2024),the(LLM-based)proposalkernelhastheformp (m |{mi },D ),sowe
b b b−1 0:b
condition on the entire set of previous particles rather than just conditioning on a single
ancestorparticle,asismorecommonlydone. Ifthebestresidualr∗isbelowthreshold,we
setR =0,whichmeanswejustupdatetheweightsofthecurrenthypotheses,butdonot
m
invoketheLLMproposaltorefinetheirstructure.
12

• It adds an adaptive mechanism for choosing the number of hypotheses (particles) N :
m
if the posterior probability p∗ of the current best (MAP) model m∗ is sufficiently high,
and its residual r∗ is sufficiently low, then we reduce the number of particles to Nmin in
m
Algorithm 2. This prevents a proliferation of near-duplicate hypotheses, and allows the
posteriortoconcentrate. Were-expandthenumberofhypothesesifwefalloutsideofthis
convergencezone.
SMC parameters and computational cost. Table 2 shows the SMC parameters used in the ex-
periments. Thetwomodel-levelknobsN ,R controltheoverallcost: eachoftheR refinement
|     |     |     |     |     | m   | m   |     | m   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
rounds of Alg. 2 re-fits every live structure (up to N ) by a fresh N -particle adaptive-tempering
|     |     |     |     |     |     | m   | p   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
SMC(Alg.3).
| quantity             |     | symbol |     | FORCEBENCH |     | NEURONBENCH | CHEMBENCH | role                       |     |      |
| -------------------- | --- | ------ | --- | ---------- | --- | ----------- | --------- | -------------------------- | --- | ---- |
| modelparticles       |     | N      | m   | ≤14        |     | 2–5         | 12        | Alg.2:structures/round     |     |      |
| modelrounds          |     | R      | m   | 8(=B)      |     | 1           | adaptive  | Alg.2:refinementrounds     |     |      |
| newstructures/round  |     | N      | new |            | 4   | 1           | 4         | Alg.2:addedperroundifR     |     | m >0 |
| parameterparticles   |     | N      | p   | 200        |     | 200         | 100       | Alg.3:per-structureSMC     |     |      |
| rejuvenationmoves    |     | R      | p   |            | 3   | 3           | 3         | Alg.3:RWmoves/rung         |     |      |
| targetESSfraction    |     | η      |     | 0.6        |     | 0.5         | 0.6       | Alg.3:resampletrigger      |     |      |
| maxtemperingrungs    |     | J p    |     | 80         |     | adaptive    | 80        | Alg.3:schedulecap          |     |      |
| latentparticles      |     | N      | z   |            | 1   | 1/250       | 1         | Alg.4:likelihoodestimation |     |      |
| M-opencap            |     | R      | max | —          |     | 3           | 4         | Alg.1:maxexplorationrounds |     |      |
| residualthreshold    |     | τ r    |     | —          |     | 0.18        | 0.05      | Alg.1:M-opentrigger        |     |      |
| concentrationthresh. |     | τ p    |     | —          |     | —           | 0.9       | Alg.1:pool-shrinktrigger   |     |      |
Table2:DefaultparametersettingsforSMCThemodel-levelpair(N m ,R m )dominatescost:R m
rounds×uptoN structures×aN -particleinnerSMC.Theinner-SMCsizeN andrejuvenation
|     |     | m   |     |     | p   |     |     | p   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
count R match across rungs; the target ESS differs (0.6 vs. 0.5). For NEURONBENCH, we use
p
| N   | =1fordeterministicmodel,andN |     |     |     | =250forstochasticmodel. |     |     |     |     |     |
| --- | ---------------------------- | --- | --- | --- | ----------------------- | --- | --- | --- | --- | --- |
|     | z                            |     |     |     | z                       |     |     |     |     |     |
A.3 ALGORITHMSFOREXPERIMENTDESIGN
Deriving the VoI. We estimate the value of information for conducting experiment ξ, denoted
VoI(ξ),asfollows. Modelthe(scalar)outcomeasY = µ(ξ)+ε,withµ(ξ) = E[y∗ | M,do(ξ)]
ξ
randomovertheposterior—asingledeterministicforwardsimulationperparticle,sincethecandi-
datedynamicscarrynointernalstochasticity(thepropertythatmadethelikelihoodEq.(3)exact)—
andε ∼ N(0,σ2)independentnoise. Conditioningonthemechanismclassremovestheepistemic
|     |     |     | (cid:0) | (ξ),σ2(cid:1) |     |     |     |     |     |     |
| --- | --- | --- | ------- | ------------- | --- | --- | --- | --- | --- | --- |
spread, so Y | M ∼ N µ , whereas marginally Var[Y ] = Var[µ(ξ)]+σ2. Under a
|     |     | ξ   | M   |     |     |     | ξ   |         |         |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------- | --- |
|     |     |     |     |     |     |     |     | (cid:0) | (cid:1) |     |
Gaussianapproximationbothentropiesarethoseofnormals,H[Y ]= 1ln 2πe(Var[µ(ξ)]+σ2)
ξ 2
| andH[Y | |M]= | 1ln | (cid:0) 2πeσ2(cid:1) | ,andthe2πeσ2cancelsinthedifference: |     |     |     |     |     |     |
| ------ | ---- | --- | -------------------- | ----------------------------------- | --- | --- | --- | --- | --- | --- |
ξ
2
|     |     |     |     |     |     |     | (cid:16) | (cid:17) |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | -------- | --- | --- |
1ln Var[µ(ξ)]
|     |     | I(M;Y | ξ |D)=H[Y |     | ξ ]−H[Y | ξ |M]= | 1+  | ,   | (4) |     |
| --- | --- | ----- | --------- | --- | ------- | ------ | --- | --- | --- | --- |
2 σ2
|     |     |     | Var | [µ(ξ)]: |     | between-class |     |     | is  |     |
| --- | --- | --- | --- | ------- | --- | ------------- | --- | --- | --- | --- |
strictly increasing in p(M|D) the variance of the mean prediction
the value of information, monotonically. Maximising the mutual information therefore reduces
to maximising this between-class disagreement, which we read off the class-evidence weights
(cid:80)
p(m | D) = Z / Z (Algorithm 3 returns each logZ ) and the per-class particle means
|     |               | m m     | ′ m′  |             |           |         | m        |              |          |     |
| --- | ------------- | ------- | ----- | ----------- | --------- | ------- | -------- | ------------ | -------- | --- |
| µ¯  | (ξ)= (cid:80) | W mµ    | ( ξ): |             |           |         |          |              |          |     |
| m   |               | i i m,i |       |             |           |         |          |              |          |     |
|     |               |         |       | (cid:2)E(y∗ |           | (cid:3) | (cid:80) | (cid:0)      | (cid:1)2 |     |
| ξ⋆  | =argmax       | Var     |       |             | |M,do(ξ)) | =argmax | p(m|D)   | µ¯ (ξ)−µ¯(ξ) | , (5)    |     |
|     | VoI           | p(M|D)  |       |             |           |         | m        | m            |          |     |
|     |               | ξ∈Ξ     |       |             |           |         | ξ        |              |          |     |
withµ (ξ)=E[y∗ |m,θm,do(ξ)]andµ¯(ξ)= (cid:80) p(m|D)µ¯ (ξ). Usingper-classmeansµ¯
|     | m,i |     | i   |     |     | m   | m   |     | m   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ratherthannoisydrawskeepsVoIgenuineepistemicdisagreement—Lindley’sintuition(Lindley,
1956)thatthebestexperimentistheonewhoseoutcomecurrentbeliefsleastagreeon.
Contrast: thefullpredictivevariance. Analternativeacquisitionkeepsthewithin-classparameter
spreadinsteadofaveragingitout. Bythelawoftotalvariancethefulltwo-levelpredictivevariance
13

splitsintothebetween-classtermofEq.(5)plusawithin-classone:
(cid:88)
| Var      | (cid:2)E(y∗ |m,θ,do(ξ)) | (cid:3) | = p(m|D) | (cid:0) µ¯ | (ξ)−µ¯(ξ) | (cid:1)2 |     |     |     |
| -------- | ----------------------- | ------- | -------- | ---------- | --------- | -------- | --- | --- | --- |
| p(m,θ|D) |                         |         |          | m          |           |          |     |     |     |
m
|     |     |     | (cid:124) | (cid:123)(cid:122) |     | (cid:125) |     |     |     |
| --- | --- | --- | --------- | ------------------ | --- | --------- | --- | --- | --- |
betweenclasses(mechanismdisagreement)
|     |     |     | (cid:88)  | (cid:88) | Wm(cid:0)          |          |     | (cid:1)2  |     |
| --- | --- | --- | --------- | -------- | ------------------ | -------- | --- | --------- | --- |
|     |     |     | + p(m|D)  |          |                    | µ (ξ)−µ¯ |     | (ξ) ,     | (6) |
|     |     |     |           |          | i                  | m,i      | m   |           |     |
|     |     |     | m         | i        |                    |          |     |           |     |
|     |     |     | (cid:124) |          | (cid:123)(cid:122) |          |     | (cid:125) |     |
withinclass(parameteruncertainty)
|     |     |     |     | (cid:80) | (cid:0) |     | (cid:1)2 |     |     |
| --- | --- | --- | --- | -------- | ------- | --- | -------- | --- | --- |
estimated empirically by the pooled particle variance w µ (ξ)−µ¯(ξ) with w ∝
|     |     |     |     | m,i m,i | m,i |     |     |     | m,i |
| --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
D)Wm.
p(m | Onlythebetween-classtermiscollapsedbyidentifyingtheclass. Thewithin-class
i
term is residual parameter uncertainty, which is negligible once the per-structure posteriors have
concentrated;inthiscase,thisfullvariancecoincideswithEq.(5).
Optimisingoveralargedesignspace. Whenthedesignspaceislarge,wecanusevariousgradi-
entfreeoptimizerstopickthedesign.ForcontinuousspacesacommonchoiceisCMA-ES(Hansen,
2016). Fordiscretespaces,wecanuseLLM-drivenevolutionarysearchmethodssuchasFunSearch
(Romera-Paredesetal.,2024).
A.4 LEARNINGTHESUMMARYSTATISTICSFORASYNTHETICLIKELIHOOD
Syntheticlikelihoods. Forsimpleproblemswecanaskhowwellthemodelpredictstheentireob-
servedtrajectory,y ,andmeasureitsperformanceusingaGaussianlikelihood,asinEq.(3). But
1:T
formorecomplicatedsignals,likeneuralvoltagetrace(orvideo!),itiscommontouseasynthetic
likelihoodoftheform
J
(cid:89)
|     | p(y 1:T |m,θ)∝p(s(y |     | 1:T )|m,θ)= | p j (s | j (y 1:T | )|m,θ) |     |     | (7) |
| --- | ------------------- | --- | ----------- | ------ | -------- | ------ | --- | --- | --- |
j=1
where s() is a function that extracts J summary features from the entire observation vector y .
1:T
(We omit the conditioning on ξ for brevity.) This can be used in lieu of the regular likelihood
p(y |m,θ)inSMC.Inthissection,wediscusshowtolearnthesummaryfunction.
1:T
Thecollapseproblem. Learningsbymakingthemodel“fitthedata”isill-posed: ifs isopti-
ϕ
mised to maximise the synthetic likelihood of the observed dataset, the objective is trivially max-
| constant | s   |     |     |     | θ m), |     | s   |     |     |
| -------- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
imised by a ϕ (which carries no information about or or by an ϕ that discards
exactly the parameter-relevant signal. Any objective that only rewards “matching” collapses the
| summary. Somethingmustforces |     | tostayinformative. |     |     |     |     |     |     |     |
| ---------------------------- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- |
ϕ
Thefix: learnstobesufficientforwhatweinfer,onaheld-outsimulatedset. Theestablished
recipes all share one idea: use a bank of prior simulations {(θ ,m ,y(i) )} — a held-out set the
|     |     |     |     |     | i i | 1:T |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
summarymustgeneraliseacross,notasingledatasettooverfit—andtrains sothatthelatentcan
ϕ
berecoveredfromthesummary. Thissupervisedsignalbothwell-posestheproblemandmakesthe
constantsolutionimpossible.
• Semi-automaticABC/regression(Fearnhead&Prangle,2012).Underquadraticlossthe
optimalsummaryistheposteriormeans⋆(y)=E[θ |y];oneapproximatesitbyregressing
θonfeaturesofyoverthesimulationbank,e.g.traininganetworks (y)≈θ(Jiangetal.,
ϕ
2017). (ThisiscalledApproximateBayesianComputationorABC.)Notethataconstant
s ϕ hasmaximalregressionerror,sotheobjectivepreventscollapsebyconstruction.
• Infomax/neuralsufficientstatistics(Chenetal.,2021). Maximisethemutualinforma-
| (cid:0) | (cid:1) |     |     |     |     |     |     |     |     |
| ------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
tionI s ϕ (y);θ overthesimulatedjoint;aconstantsummaryhaszeromutualinformation,
soitistheglobalminimiseroftheobjective,notasolution. Amortised-SBIsummarynet-
works(Radevetal.,2022)aretrainedjointlywithadensityestimatoron(θ,y)pairstothe
sameend(see(Deistleretal.,2025)forasurvey).
Bothlearnalow-dimensionals (y)thatispredictiveof (asufficientstatisticfor)thelatent,andthe
ϕ
held-outbankiswhatsuppliestheanti-collapsesignal.
14

Example: 1dCNNforsummarizingneuronvoltagetrace. InSectionE.8, wegiveaconcrete
exampleoftheregressionapproach,wherewetraina1dCNNtomaptheneuronvoltagetracey
1:T
tothelabelofthecorrectclass(4possiblemodeltypes)andacorrespondingmodelparameter(the
max conductant g). The model has two output heads; the penultimate layer is a learned feature
(y)∈Rd,whichweuseasthesummarystatistic.
vectors ϕ
MultivariateGaussianlikelihood. Sincethecomponentsofs (y)arecorrelated,weuseamulit-
ϕ
variateGaussianlikelihood,ratherthanthefactoredforminEq.(7). ThemomentsofthisGaussian
areestimatedbysimulation—thestandardsynthetic-likelihoodconstruction(Wood,2010;Deistler
etal.,2025). Foreachcandidate(m,θ)wedrawRtracesy(r)∼ p(y | m,θ),embedeach,and
1:T
set
|     |     | (cid:0) |          | (cid:1) | (cid:0)      | (cid:12)   | (cid:1) |     |
| --- | --- | ------- | -------- | ------- | ------------ | ---------- | ------- | --- |
|     |     | p s     | (y )|m,θ | =N      | s (y         | )(cid:12)µ | , Σ     | (8) |
|     |     | ϕ       | 1:T      |         | ϕ            | 1:T m,θ    | m,θ     |     |
|     |     |         |          | µ =     | 1 (cid:80) s | (y(r))     |         | (9) |
|     |     |         |          | m,θ     | ϕ            |            |         |     |
R r
|     |     |     |     |                 | (cid:2) | (cid:3)     |     |      |
| --- | --- | --- | --- | --------------- | ------- | ----------- | --- | ---- |
|     |     |     |     | Σ =C(cid:100)ov | s       | (y(r)) +εI, |     | (10) |
|     |     |     |     | m,θ             | r ϕ     |             |     |      |
withasmallridgeεforconditioning. (Forlatentvariablemodels,wedraw(yr,zr) ∼ p(· | m,θ),
| anddiscardzr | beforefittingµandΣasabove.) |     |     |     |     |     |     |     |
| ------------ | --------------------------- | --- | --- | --- | --- | --- | --- | --- |
Connection to MDA’s task-driven abstraction. MDA’s target is not full-state sufficiency but
query-sufficiency:s needonlyretainwhatisneededforthequerydistributionQ.Wecantherefore
ϕ
trains (y)topredictthequeryoutcomesY onheld-outrolloutsratherthantoreconstructthefull
| ϕ   |     |     |     | ξ   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
state, giving a summary tuned to the downstream task. This is the observation-side analogue of
learningusefullatents: welearnnotonlywhichlatentvariablesandmechanismsmatter,butwhich
partsoftherawobservationtoattendto.
Sufficiencyasthehypothesispoolgrows. Alearnedsummaryisonlyasinformativeasthesim-
ulatedfamilyitwastrainedon, sointheM-openloopsufficiencycannotbeafixed, globalprop-
erty — the pool the agent chooses among changes over time. Three points make it well-posed.
(i) It is task-relative and re-learned. A statistic is sufficient for choosing among the current pool
{m ,...,m }iffthelikelihoodratiosdependony onlythroughit;aclassifiertrainedtoseparate
| 1   | K   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
the current members’ simulations has, at its optimum, exactly such a statistic (its log-odds), and
adding a proposed hypothesis simply adds a class and re-fits — cheap, since the simulations are
alreadydrawnforthesyntheticlikelihood,andthesummarydimensiongrowswiththepool. (ii)It
canbeamortised. Trainings overtheLLM’sprior-predictivemechanismfamily(ratherthanthe
ϕ
current pair) generalises to in-distribution proposals without re-fitting. (iii) It is checkable, with a
model-agnosticanchor.
Aparticlefilterneedsnosummary,soitisasufficiency-safegoldstandard:
when a new mechanism is proposed, disagreement between the cheap synthetic likelihood and a
spot-check particle filter (or a simulation-based-calibration failure) flags an insufficient summary
andtriggersre-learning(SectionF.1validatesthissynthetic-likelihood/particle-filterequivalencein
thestochastic-NEURONBENCHsetting). Theapproximationisthereforemonitoredandrepairable,
not assumed: a proposal whose signature lies in a data dimension s discarded is invisible until
ϕ
re-learning, and the particle-filter anchor is what makes that safe. Co-training the observation ab-
stractionwiththemechanismexpansionend-to-endweleavetofuturework.
| Auto-selecting | the | observation | model. |      |            |          |                |                |
| -------------- | --- | ----------- | ------ | ---- | ---------- | -------- | -------------- | -------------- |
|                |     |             |        | When | the latent | dynamics | are stochastic | the likelihood |
isintractable,andthereisamenuofapproximationstradingaccuracyagainstcompute: abootstrap
particlefilterontherawobservation(assumption-freebutcostly,Algorithm4);asyntheticlikelihood
(Eq.(7))onahand-craftedfeaturevectororonalearnedsummarys (Eq.(8))—cheap,butonly
ϕ
assufficientasthesummary;or,whentheprocessnoiseisnegligible,asingledeterministicrollout
(Eq.(3)). Nosinglechoiceisbestforeverydiscriminationproblem,sowelettheagentchoosethe
observation model o exactly as it chooses the experiment. Writing p o (y | m,ξ) for the likelihood
underobservationmodelo,theagentpicks
|     |     |     | (cid:0) | (cid:1) |     |     |     |     |
| --- | --- | --- | ------- | ------- | --- | --- | --- | --- |
|     |     | MI  | m; y    | |ξ      |     |     |     |     |
o⋆ = arg max o , MI (cid:0) m;y |ξ (cid:1) =H(w)−E (cid:2) H (cid:0) q (·|y) (cid:1)(cid:3) ,
|     |                |     |         |     | o   |     | po(y|ξ) | o   |
| --- | -------------- | --- | ------- | --- | --- | --- | ------- | --- |
|     | o∈{PF,feat,sϕ} |     | cost(o) |     |     |     |         |     |
(11)
where q (m | y) ∝ w p (y | m,ξ) is the model posterior formed under observation model o’s
| o   |     | m o |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
likelihood(cf.Eq.(36)),andcost(o)isitscompute—theparticlefilter’sN latenttrajectoriesvs.
z
15

asyntheticlikelihood’sRsimulations,socost(PF)≫cost(feat). ThisisEq.(35)appliedonelevel
up—designovertheobservationmodel, nottheexperiment—sotheagentdefaultstothecheap
summary and pays for the filter only where its discrimination clearly justifies the compute. We
estimateMI byatruth-freediscriminationprobe: onthediscriminatingprotocol, simulatesingle
o
experimentsfromeachcandidateinturnandmeasurehowofteno’slog-evidencegapidentifiesthe
generator,averagedovergenerators—neverpeekingatthetruth.
The particle-filter spot-check. The discrimination probe averages over generators, so it scores
whether o separates the pool on average; it cannot see a cheap summary’s specific blind spot. A
learned s trained on the mechanism family may confuse a single pair whose signatures collapse
ϕ
in its low-dimensional embedding while discriminating all the rest well — giving a deceptively
high pooled score yet a confidently wrong answer on the world where that pair is the question.
We therefore make the particle-filter anchor operational as a spot-check: whenever a cheap model
o ̸= PF is selected, we re-score the collected data with both o and the particle filter (over the
top few candidates by posterior) and compare their MAP models; on disagreement we fall back
to the PF. The cheap summary is thus used only where it is verifiably sufficient — it agrees with
the assumption-free filter — and the PF catches the rest. This is the safeguard that makes a fast,
possibly-insufficientsummarysafetodeployinsidetheM-openloop(Algorithm2):theobservation
model,liketheexperiment,becomessomethingtheagentchoosesandverifiesfromdataratherthan
ahand-setknob. SectionFinstantiatesboth—thecost-awarechoiceandthespot-check—onthe
electrophysiology benchmark, and reports how often each observation model is chosen and how
oftenthespot-checkoverridesacheapchoice.
16

Benchmark Domain Modelclass Observationspace Designspace Ref.
FORCEBENCH Physics ODE(forcelaw) 2Dtrajectory(timeseries) R2×discrete(13-menu) (Wiemannetal.,2026)
CHEMBENCH Chemistry algebraic rate law singlescalar(initialrate) R7(continuous) (Kabraetal.,2026)
(sym.reg.)
NEURONBENCH Neuroscience ODE (Hodgkin– 1Dvoltagetrace(timese- inputcurrent×channelblocks ours
|     | Huxley) | ries) |     |     |
| --- | ------- | ----- | --- | --- |
NEURONBENCHSTOCH Neuroscience SDE (stochastic 1Dvoltagetrace(timese- inputcurrent×channelblocks ours
|     | Hodgkin–Huxley) | ries) |     |     |
| --- | --------------- | ----- | --- | --- |
Table3: Benchmarksusedinthispaper. Thethreespanthreedomainsandseveralmodelclasses
—dynamicalODEs(FORCEBENCH, NEURONBENCH)andastaticalgebraiclaw(CHEMBENCH)
— and very different observation and design spaces: from a 2D trajectory under a mixed
continuous×discrete design (FORCEBENCH) to a single scalar rate under a continuous R7 design
| (CHEMBENCH). ThesameMDAengine(§3)isappliedunchangedtoallofthem. |          |         |         |     |
| --------------------------------------------------------------- | -------- | ------- | ------- | --- |
| B EXPERIMENTAL                                                  | RESULTS: | FURTHER | DETAILS |     |
ThedatasetsweusearelistedinTable3. Weevaluatetheforecastsforeachagentαafterkexperi-
mentsasfollows. ForFORCEBENCHwefirstcomputeµ (α) = E[Y i|ξi,D ,α]foreachtime
i,t,b t 0:b
steptofeachtesttrajectoryi,andthencomputethemeansquarederror(MSE):
|     |            | 1 Ntest  | 1 T                |      |
| --- | ---------- | -------- | ------------------ | ---- |
|     |            | (cid:88) | (cid:88) (α)−µ∗ )2 |      |
|     | MSE b (α)= |          | (µ i,t,b           | (12) |
|     |            | N        | T i,t,b            |      |
|     |            | test i=1 | t=1                |      |
where µ∗ is the (noise free) expectation under the ground truth model. For NEURONBENCH
i,t,b
weuseµ (α) = E[s (Yi )|ξi,D ,α]foreachsummaryfeaturej, andcomputetheMSEby
| i,j,b | j 1:T | 0:b |     |     |
| ----- | ----- | --- | --- | --- |
averagingoverfeaturesinsteadoftimesteps. WethenplotMSEvsb,forb=1:B,whereB =8is
themaximumnumberofexperiments. WealsoplotMSEfork = 0,whichistheperformancejust
givenD ,beforeanyexperimentsareperformed.
0
17

| #   | world |     | pairwiseforcemagnitudeF(r,t) |     |     | Comments |     |     |     |
| --- | ----- | --- | ---------------------------- | --- | --- | -------- | --- | --- | --- |
Two-particle,central,radial(singlefixedsourceattheorigin)
kq q /r
| 1   | GRAVITY |     | i j |     |     | Simpleattractiveforce |     |     |     |
| --- | ------- | --- | --- | --- | --- | --------------------- | --- | --- | --- |
2 kq q K (r/λ)/λ, λ=2 Screened(2DHelmholtz)kernel: ∼1/ratshort
|     | YUKAWA |     | i j | 1   |     |     |     |     |     |
| --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
range,exponentiallysuppressedbeyondλ
/r2
| 3   | COULOMB |     | kq i q j |     |     | Simpleattractiveforce |     |     |     |
| --- | ------- | --- | -------- | --- | --- | --------------------- | --- | --- | --- |
4 OSCILLATOR kq i q j cos(ωt+ϕ)/r Time-varyingcouplingthatperiodicallyreverses
sign
|     |            |     | /r3−2α,  | α=1 | (≡1/r2) | FractionalLaplacian−(−∇2)αwithα= |     |     | 1   |
| --- | ---------- | --- | -------- | --- | ------- | -------------------------------- | --- | --- | --- |
| 5   | FRACTIONAL |     | kq i q j |     |         |                                  |     |     |     |
|     |            |     |          |     | 2       |                                  |     |     | 2   |
6 EXTRA-DIM kq q Φ (r) 1/r2(shortrange)to1/r(longrange)transition,
|     |     |     | i j | KK  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
definedbytheKaluza–Kleinimage-sumkernel
| Non-radialormany-body(superposedbackground,orN |     |     |     |     |     | mutually-interactingbodies) |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
7 CIRCLE kq q /r3−2α, α=3 FractionalLaplacianwithringofparticles
|     |       |     | i j     |     | 4   |                          |     |         |      |
| --- | ----- | --- | ------- | --- | --- | ------------------------ | --- | ------- | ---- |
| 8   | ETHER |     | kq q /r |     |     | Centrallaw+globaldrift,a |     | =−Frˆ/m | +αyˆ |
|     |       |     | i j     |     |     |                          |     | i       | i    |
9 HUBBLE kq q /r Central law + position dependent Hubble flow,
i j
|     |             |     |          |          |     | a =−Frˆ/m                    | +H(r | )   |     |
| --- | ----------- | --- | -------- | -------- | --- | ---------------------------- | ---- | --- | --- |
|     |             |     |          |          |     | i                            | i i  |     |     |
| 10  | DARK-MATTER |     | kq q /r, | q ∈{1,5} |     | Hiddennumberofotherparticles |      |     |     |
|     |             |     | i j      | j        |     |                              |      |     |     |
11 THREE-SPECIES kq q /r, q ∈{1,3,−2} 3 hidden classes (one repulsive) + 5 neutral
|     |     |     | i j | j   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
probes
Table4: TheelevenpublicDiscoverPhysicsworldsinasinglenotation. F(r,t)isthepairwise
forcemagnitudebetweenareceiverofchargeq andasourceofchargeq atseparationr (Green’s
|     |     |     |     |     |     | i   | j   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
function of a 2D field equation; k a coupling, λ a screening length, α a fractional order, ω,ϕ a
temporal modulation); Φ KK (r) is the Kaluza–Klein image-sum kernel of a compactified extra di-
mension(aninfinitetowerofmirrorsourcesthatcrossesoverfrom1/r2atshortrangeto1/ratlong
range). Underlinedquantitiesarehidden(worlds10–11: thesourcechargesareconcealed;thetask
istoinferthem).
| C   | PHYSICS: | FURTHER |     | DETAILS |     |     |     |     |     |
| --- | -------- | ------- | --- | ------- | --- | --- | --- | --- | --- |
C.1 DETAILSONTHEBENCHMARK
FORCEBENCH (which is just a wrapper on DISCOVERPHYSICS from (Wiemann et al., 2026)) re-
quiresanagenttoinfertheunknownforcelawgoverningthebehavioroftwoormoreparticlesin
a2dspace. Eachparticleihasanassociatedkinematicstate: positionr , velocityv , anda“gen-
|     |     |     |     |     |     |     | i   | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
eralized charge” q i = (s i ,c i ), where s i is the source charge, controlling how strongly particle i
generatesthefield,andaresponsechargec controllinghowstronglyitfeelsthefieldgeneratedby
i
others. Whens =c forallparticles,thisreducestoastandardsymmetricpairwiseinteraction. In
|     |     | i   | i   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
this case, q might represent a charge (for electric fields) or a mass (for gravitational fields). The
i
pairwiseforcetakesthegeneralform
|     |     |     |     | F   | =F  | (r ,q ,q | ,t)ˆr |     | (13) |
| --- | --- | --- | --- | --- | --- | -------- | ----- | --- | ---- |
|     |     |     |     | i←j | mag | ij i j   | ij    |     |      |
where r = ||r −r || is the distance between the particles, and ˆr is the unit separation vector
|     | ij  | i   | j   |     |     |     | ij  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
fromsourcetoreceiver(so−ˆrisattractive).
Thereare11differentlawsorworlds,showninTable4. Wegrouptheminto6two-particleworlds,
whichfollowaradialforcecenteredonparticle1,and5“extra”worlds,whichhaveslightlydifferent
semantics,aslistedinthetable.
FromNewton’ssecondlaw,F = ma,wecanderivetheaccelerationa = (a ,a )ofaparticleas
x y
follows:
|     |     |     |     |     | a=−F | ˆr/m |     |     | (14) |
| --- | --- | --- | --- | --- | ---- | ---- | --- | --- | ---- |
mag
Iftherearemultipleparticles,wesumtheforces:
(cid:88)
|     |     |     |     |     | a =− | F ˆr /m |     |     | (15) |
| --- | --- | --- | --- | --- | ---- | ------- | --- | --- | ---- |
|     |     |     |     |     | i    | ij ij   | i   |     |      |
j̸=i
From this, we can derive the velocity by integration, and hence generate the trajectory of each
particlefromitsinitialconditions.
ThebenchmarkrequirestheagenttosubmitaPythonfunctionthatreturnsthepredictedtrajectory.
Thefunctionmustsatisfythefollowingsignature:
18

def discovered_law(pos1, pos2, p1, p2, velocity2, duration, **params):
...
return trajectory
Here params are free parameters of the law which can be fit to the collected data by the
FORCEBENCH environment before it calls the above function. The agent can choose the initial
position of particles 1 and 2, and the velocity of particle 2. (The velocity of particle 1 is fixed
at (0,0).) The meaning of the control knobs p and p varies across the worlds: sometimes they
1 2
representmasses,sometimescharges(seeTable4fordetails).
TheLLMbaselinemethodfrom(Wiemannetal.,2026)usesanLLMtogeneratecodewhichcom-
putestheaccelerationfunctiona,fromwhichitderivesthetrajectorybyintegration. InTable8,we
give examples of the generated code. In MDA, we instead estimate F , and then derive a using
mag
Newton’slawinEq.(14),whichwepasstotheintegrator. (MDAalsoestimatesitsownparameters,
usingtheposteriormeanassociatedwiththesubmittedmodel,ratherthanusingtheenvironment’s
fitting function.) We could of course ask the LLM to generate F instead, but this would be a
mag
differentmethodtotheoneusedin(Wiemannetal.,2026).
C.2 THEDESIGNSPACE
Anexperiment(actiona)isasingleprobelaunchinthebenchmark’sownAPI:theprobeisreleased
fromposition(r ,0)withvelocityv,undertwoscalarcouplingknobs(p ,p )whoseroles(source
0 1 2
charge,probeinertia,...) arepartofwhatmustbediscovered.
ThedesignspaceΞforTWOPARTICLEWORLDSisthefixedmenuof13suchlaunchesinTable5.
ThisspacewaschosenbyanLLMtocovertherelevantdimensions. ThedesignspaceforMULTI-
PARTICLEWORLDS is shown in Table 6. VoI (and the LLM/random acquisition baselines) selects
one action per round. Note that these are discrete spaces, to make the VoI maximization problem
simple.
actiona r v(launch) p p purpose
0 1 2
1–8 {1.5,2,3,4,5,6,8,10} [0,0](radialdrop) 1 1 radialprofile(short→longr )
0
9–10 {2,4} [0,0.4](tangential) 1 1 orbitshape(angularmomentum)
11 4 [0,0] 2 1 identifytheroleofp
1
12 3 [0,0] 1 2 identifytheroleofp
2
13 4 [0,0] 2 2 varybothknobs
Table 5: The design space Ξ for the 6 TWOPARTICLEWORLDS — a fixed menu of 13 probe-
launch experiments. Each is a probe released from (r ,0) with velocity v under coupling knobs
0
(p ,p ); VoI selects one per round. The seed launch D is action 3 (the passive radial drop at
1 2 0
r =3). Rows1–8sweeptheradialforceprofile—thelongr ≥5dropsprobewhereanyscreening
0 0
has decayed, decisive for Yukawa/extra-dim (VoI selects r =5,6; Figs. 14, 1b); rows 9–10 add
0
angularmomentum;rows11–13varythetwocouplingknobstoidentifytheirroles(sourcecharge
vs. probe inertia, a=F/p ). The held-out interventional test set uses more extreme knob settings
2
(p ∈{3,4,5},p ∈{3,5}).
1 2
C.3 INTERACTIVEAPP
Tomakethetaskconcrete,webuiltPhysicsPlayground,aself-containedwebappthatletsareader
playasimplifiedversionofthegamethattheagentmustsolve. Figure6showsascreenshot. The
top row is a transduction puzzle in the style of ARC-AGI but for a physical law: two training ex-
periments(alaunchradiusr andtheresultingorbitr(t),therawtrajectorythediscoveryalgorithm
0
fits) and two test forecasts — a launch at a new radius, and a launch under a perturbed source
(do(mass×2)), the interventional “what if” the method targets. At the bottom of the screen is the
playground,wheretheusercanlaunchtheirownorbits,readtheanimatedtrajectories,andworkout
theforcelaw. Finallytheysubmittheirforecastforeachtestlaunchinthetopright, andtheycan
thenchoosetorevealthetruthtoself-score.
19

world system eachexperimentsets # discovers
ether central+drift⃗a=(0,α) 5orbiters,r∈[3,8],v=2.8 6 F,α
Hubble central+H⃗r 5orbiters,r≤8 6 F,H
circle 11-bodyring ringR,launchv,R-scaledt 6 exponentp
dark-matter +Khiddenmasses continuous(x,y,v ,v ) ∞ #&loc.ofmasses
x y
three-species 30bg.,hiddencouplings probedirection 4 couplings→species
Table 6: Design spaces for the 5 MULTIPARTICLEWORLDS. Unlike the fixed 13-launch menu
ofthetwo-particleworlds(Table5), theseareheterogeneous. EtherandHubbleuseafixedsetof
5-probe orbiter launches on top of a central force plus a background term (a uniform drift α, or a
HubbleexpansionH); circlesweepstheradiusofan11-bodyself-gravitatingringwithper-radius
measurement times (a wide-ring sweep breaks the scale degeneracy that otherwise hides the force
exponent); dark-matter designs a continuous tracer launch (x,y,v ,v ) by VoI to localise unseen
x y
pointmasses;three-speciesprobesthe30-particlebackgroundfromafewdirectionstorecovereach
particle’shiddencoupling,thenclustersthecouplingsintospecies(countk chosenbyBIC).“#”is
thenumberofcandidateexperiments(∞=acontinuousdesignbox).
Figure 6: App for FORCEBENCH. The goal is to identify a hidden central-force law from a few probe
orbits, then predict held-out launches — including one under a perturbed source. Training orbits (top
left), held-out interventional test forecasts (top right), and the reader’s own budgeted experiment bench
with an animated measured orbit (bottom). Available at https://claude.ai/code/artifact/
565fe6cc-a355-4c19-bf7e-b44e766cf87e.
C.4 PARAMETERSANDTHEIRPRIORS
On FORCEBENCH the candidate structures are open ended: the LLM proposes a force magnitude
F(r,q ,q ,t;θ), where each model has its own free parameters and bounds. Each free parameter
i j
takesauniformpriorovertheproposer-declaredbounds;seeTable7. Thejointpriorfactorisesas
(cid:89)
Cm
p(m,θ)=p(m) p (θ ) (16)
k k
k=1
whereweuseastructureprioroftheform
p(m)∝e−λCm (17)
20

whereC isthenumberoffreeparametersofstructurem,andλ = 2.5istheOccampenaltyper
m
freeparameter. Thustheposterioroverstructuresis
|     | p(m|D)∝Z | e−λCm |     |     | (18) |
| --- | -------- | ----- | --- | --- | ---- |
m
(cid:90)
|     | Z m | = p(D |θ,m)p(θ | |m)dθ |     | (19) |
| --- | --- | -------------- | ----- | --- | ---- |
where Z is the SMC marginal likelihood. The explicit e−λCm term is added as an additional
m
regularizer,sinceonnear-deterministicdata(σ=0.03),amoreflexibleformcanwinZ
m byfitting
the observation noise. (Note that penalizing the length of the representation of the function F —
computedeitherbystringlengthorHalsteadcomplexity(Halstead,1977)—didnotworkaswell,
sincethatignorestheflexibilityoftheunderlying“elementary”functionsthatareused.)
We currently fix the observation noise to σ = 0.03. However, this could invite overfitting, since
a more flexible model can win marginal evidence by driving residuals below that noise floor. The
principledremedyistobeBayesianaboutσ—putaninverse-gammapriorontheresidualvariance
|     |     |     |     | (cid:0) (cid:1) |     |
| --- | --- | --- | --- | --------------- | --- |
andmarginalizeit,givingaStudent-tmarginallikelihood−(a+M/2)log b+ 1SSE(θ) overall
2
M residuals,whosescaleistiedtotheknownnoisefloorviab. Thisremovesthearbitraryfixed-σ
dependenceand,beingscale-invariantintheresiduals,nolongerrewardsfittingbelowafloor.
Empirically,however,σ-marginalizationalonedoesnotcuretheoverfitting,andcanworsenmodel
selection: withthehundredsofresidualsthesemany-bodyworldsprovide,themarginallikelihood
over-rewardsanyreductioninSSEbyafactor∼M/2(aLindley-paradox-likeeffect),soaflexible
form that absorbs the observation noise wins, and the Occam factor alone does not compensate.
Fortunatelytheexplicitprioronmodels,p(m),toencouragesimplicitysuffices. Thiscombination
isrobustand, onHubble, convertsanear-miss(thepool’sspurioustime-modulated1/r, asmallε
fittingthenoise)intotheclean1/rresultreportedabove.
| Quantity | Symbol | Prior/value |     | Role |     |
| -------- | ------ | ----------- | --- | ---- | --- |
Inferred:acandidate’sfreecoefficientsθ(prior=Uniformoverthedeclaredbounds):
| couplingstrength     | k   | Uniform(0.01, | 5)   | forcemagnitude       |     |
| -------------------- | --- | ------------- | ---- | -------------------- | --- |
| screeninglength      | λ   | Uniform(0.5,  | 40)  | Yukawa/rangecutoff   |     |
| radialexponent       | p   | Uniform(0.5,  | 2.5) | power-lawfalloff1/rp |     |
| oscillationfrequency | ω   | Uniform(0.1,  | 6)   | time-varyingforce    |     |
| oscillationphase     | ϕ   | Uniform(0,    | 2π)  | time-varyingforce    |     |
Structureprior(BayesianOccamovertheparametercount):
p(m)∝e−2.5Cm
| numberoffreeparams | C m |     |     | penaliseflexibility |     |
| ------------------ | --- | --- | --- | ------------------- | --- |
Fixed(notinferred):
| charge/inertiaroles | q i ,q j ,m | q i =1;p 1 ,p       | 2 setcharge,inertia | drivingforce   |     |
| ------------------- | ----------- | ------------------- | ------------------- | -------------- | --- |
| integratorstep      | ∆t          | 0.005(symplectic)   |                     | forwardmodel   |     |
| measurementtimes    | t           | {0.5,1,1.5,2,3,4}   |                     | readoutgrid    |     |
| seedlaunch          | D 0         | onepassivedropatr   | 0 =3                | warm-startdata |     |
| positionnoise       | σ           | 0.03(fixedGaussian) |                     | likelihood     |     |
Table7: ParametersandpriorsfortheFORCEBENCHforce-lawrung(thephysicsanalogueof
theephysparameterconventions,App.E).ThecandidatelawsareLLM-proposed,soθisnotafixed
list;eachfreeparametertakesauniformpriorovertheproposer’sdeclaredbounds—therecurring
parameters(thoseofthesixground-truthlaws)andrepresentativerangesareshown,andacandidate
has C =1–3 free parameters. Only these coefficients are inferred; everything else is fixed. The
m
structurepriorp(m)∝e−2.5Cm
istheBayesian–Occampenaltyof§4.1;thelikelihoodisafixed-σ
Gaussianontheprobepositionsatthemeasurementtimes,andeachstructure’smarginalevidenceis
readoffanadaptive-temperingSMC(N =200particles,targetESS0.6,R =3random-walkmoves
|     |     | p   |     | p   |     |
| --- | --- | --- | --- | --- | --- |
athalftheparticleSDpertemperingrung).
C.5 LAWSDISCOVEREDFORTWOPARTICLEWORLDS
Table8showsthelawsdiscoveredbyMDAandthepureLLMagentafterB = 8experimentson
TWOPARTICLEWORLDS. Lookingatthedetailsofthediscoveredlaws,weseethatsometimesthe
resultlooksdifferentfromthetruthbutismathematicallyequal. Forexample,onFRACTIONALthe
truthisF = kq q /r3−2α withα = 0.5,andMDAproposesthesimplerbutequivalentexpression
i j
F =kq q /r2.
i j
21

| method | bestsubmittedlaw |     |     | nMSE | %pass %≡ |
| ------ | ---------------- | --- | --- | ---- | -------- |
<0.1
| gravity—TruelawF=kq | q   | /r,k=0.16 |     |     |     |
| ------------------- | --- | --------- | --- | --- | --- |
i j
4.4×10−5
| MDA | F=k*qi*qj/r |     |     |     | 100 100 |
| --- | ----------- | --- | --- | --- | ------- |
k=0.159
3.8×10−1
| LLM | ax = | -C*p1*x/(p2*r2) |     |     | 22 11 |
| --- | ---- | --------------- | --- | --- | ----- |
C=0.158
| Yukawa—TruelawF=kq | i                       | q j K 1 (r/λ)/λ,k=0.16,λ=2 |     |          |        |
| ------------------ | ----------------------- | -------------------------- | --- | -------- | ------ |
| MDA                | F=k*qi*qj*k1(r/lam)/lam |                            |     | 8.3×10−4 | 100 89 |
k=0.152,lam=2.064
| LLM | ax = | F * dx / r |     | 3.3×100 | 33 11 |
| --- | ---- | ---------- | --- | ------- | ----- |
n=4.06,a=1.0,b=1.0
| Coulomb—TruelawF=kq |     | q /r2,k=1 |     |     |     |
| ------------------- | --- | --------- | --- | --- | --- |
i j
| MDA | F=k*qi*qj/r**2 |     |     | 5.5×10−2 | 56 67 |
| --- | -------------- | --- | --- | -------- | ----- |
k=0.986
|     | f = -p1 | p2 / (r2 | r)  | 2.8×10−1 |       |
| --- | ------- | -------- | --- | -------- | ----- |
| LLM |         | *        | *   |          | 22 89 |
eps=0.002
| oscillator—TruelawF=kq |     | i q j cos(ωt+ϕ)/r,k=0.80,ω=π/2,ϕ=0 |     |     |     |
| ---------------------- | --- | ---------------------------------- | --- | --- | --- |
1.3×10−2
| MDA | F=qi*qj*k*cos(w*t |     | +   |     | 100 0 |
| --- | ----------------- | --- | --- | --- | ----- |
phi)*exp(-r/lam)/r
k=1.096,lam=4.548,w=1.569,phi=-0.035
| LLM | ax = | F * dx / r |     | 9.7×10−1 | 33 0 |
| --- | ---- | ---------- | --- | -------- | ---- |
G=0.01,n=5.0,a=1.0,b=1.0
| fractional—TruelawF=kq |                | q /r3−2α(≡1/r2),k=0.16,α=1 |     |          |         |
| ---------------------- | -------------- | -------------------------- | --- | -------- | ------- |
|                        |                | i j                        | 2   |          |         |
| MDA                    | F=k*qi*qj/r**2 |                            |     | 2.5×10−6 | 100 100 |
k=0.159
| LLM | a = -k | p1 / (p2 | r2) | 1.1×10−1 | 56 56 |
| --- | ------ | -------- | --- | -------- | ----- |
|     |        | *        | *   |          |       |
k=0.035
| extra-dim—TruelawF=kq |                | q Φ (r),R=0.5 |               |          |        |
| --------------------- | -------------- | ------------- | ------------- | -------- | ------ |
|                       |                | i j KK        |               |          |        |
|                       | F=k*qi*qj/r**2 |               | + sigma*qi*qj | 9.4×10−3 |        |
| MDA                   |                |               |               |          | 100 89 |
k=0.254,sigma=0.023
6.4×10−1
| LLM | a mag | = k * p1 / | (p2 * r) |     | 22 22 |
| --- | ----- | ---------- | -------- | --- | ----- |
k=0.163
| grandmeanMDA |     |     |     | 9.2×10−4 | 93 74 |
| ------------ | --- | --- | --- | -------- | ----- |
| grandmeanLLM |     |     |     | 5.4×10−1 | 31 31 |
Table8: LawsdiscoveredforthesixFORCEBENCHworldsbyMDAandthepureLLMagent
(Opus4.7,B =8experiments;regeneratedfromthesamerunsasFig.2). Foreachworldweshow
the true force law and each method’s best (lowest-error) submitted law with its fitted parameters
(MDA submits a force magnitude F; the LLM writes an acceleration line, of which we show a x
or the radial a, whichever is simpler). nMSE is the DiscoverPhysics normalized MSE (MSE/test-
trajectoryvariance),geometricmeanoverthe9runs. %pass isthefractionofrunswithnMSE
<0.1
belowthepaper’s0.1threshold(droppingtheirexplanationscore);%≡isthefractionexactlyform-
equivalenttothetruelaw(form-MSE< 10−3 atunitcharges, isolatingtheformfromthecharge-
role).
We score each run two ways. The exact-form rate (%≡) is the fraction of runs whose submit-
ted law is functionally equivalent to the truth after removing parameters and constants; we judge
thisbytheform-MSEatunitcharges(p =p =1),whichisolatestheradial/temporalformfromthe
|     |     | 1   | 2   |     |     |
| --- | --- | --- | --- | --- | --- |
charge-role handling, and call a run exact when this form-MSE is below 10−3. The numeric rate
(%pass ) instead uses the DiscoverPhysics benchmark’s own criterion: the normalized MSE,
<0.1
nMSE = MSE/Var where Var is the variance of the held-out test trajectories (accounting for the
differenttotalparticletravelacrossworlds),countingarunaspassingwhennMSE<0.1. Wedrop
the benchmark’s second gate — an LLM-judged explanation score ≥ 0.9 — because we found it
unreliable(SectionC.7).
UnderthesemetricsMDArecoverstheexactformin74%ofrunsandpassesnumericallyin93%,
versus 31% and 31% for the LLM agent budget-matched to one experiment per round (the same
B = 8budgetMDAuses). Thisgapisoneofdataefficiency,notcapability. TheDiscoverPhysics
benchmarkletsanagentsubmitabatchofexperimentseachround,soitsnominal16-roundbudget
collects far more than 16 experiments; run un-throttled in its native batched protocol, our LLM
22

|     | BBaayyeess--ffoorreeccaasstt | LLLLMM--ffoorreeccaasstt |     |     |        | VoI acquisition | LLM acquisition | random acquisition |     |
| --- | ---------------------------- | ------------------------ | --- | --- | ------ | --------------- | --------------- | ------------------ | --- |
|     |                              | gravity (1/r)            |     |     | Yukawa |                 |                 | Coulomb            |     |
| 103 |                              |                          |     | 103 |        |                 | 103             |                    |     |
| 102 |                              |                          |     | 102 |        |                 | 102             |                    |     |
)gol( ESM tset tuo-dleh
| 101  |     |            |     | 101  |            |     | 101  |           |     |
| ---- | --- | ---------- | --- | ---- | ---------- | --- | ---- | --------- | --- |
| 100  |     |            |     | 100  |            |     | 100  |           |     |
| 10−1 |     |            |     | 10−1 |            |     | 10−1 |           |     |
| pass |     |            |     | pass |            |     | pass |           |     |
| 10−2 |     |            |     | 10−2 |            |     | 10−2 |           |     |
| 10−3 |     |            |     | 10−3 |            |     | 10−3 |           |     |
| 10−4 |     |            |     | 10−4 |            |     | 10−4 |           |     |
|      |     | oscillator |     |      | fractional |     |      | extra-dim |     |
| 103  |     |            |     | 103  |            |     | 103  |           |     |
| 102  |     |            |     | 102  |            |     | 102  |           |     |
)gol( ESM tset tuo-dleh
| 101       |                      |     |     | 101       |                      |     | 101       |                      |     |
| --------- | -------------------- | --- | --- | --------- | -------------------- | --- | --------- | -------------------- | --- |
| 100       |                      |     |     | 100       |                      |     | 100       |                      |     |
| 10−1      |                      |     |     | 10−1      |                      |     | 10−1      |                      |     |
| 10−2 pass |                      |     |     | 10−2 pass |                      |     | 10−2 pass |                      |     |
| 10−3      |                      |     |     | 10−3      |                      |     | 10−3      |                      |     |
| 10−4      |                      |     |     | 10−4      |                      |     | 10−4      |                      |     |
| 0         | 2                    | 4 6 | 8   | 0         | 2 4                  | 6   | 8 0       | 2 4 6                | 8   |
|           | experiment budget Na |     |     |           | experiment budget Na |     |           | experiment budget Na |     |
Figure7:Per-worlddataefficiencyonTWOPARTICLEWORLDS(Opus4.7;thecompactaggregateisFig.2
in the main text). One panel per world. Colour = forecaster (blue Bayes-forecast, purple LLM-forecast);
line style= acquisition (VoIsolid, LLM dashed, random dotted). The initial valueat N a = 0is the result
| basedonD |     |     |     | Uncertaintyis±1SEinlog |     |     |     |     |     |
| -------- | --- | --- | --- | ---------------------- | --- | --- | --- | --- | --- |
0 beforeanyexperiments. 10 over9runs(3randominitialconditions
×3drawsperIC):ashadedbandonthecontinuousbest-so-farBayes-forecast/VoItraces,anderrorbarson
theN ∈{0,2,4,8}budgetpointsofbothforecasters.
| a   |     |     |     |     | WithintheBayes-forecasterfamilytheVoIandLLM |     |     |     |     |
| --- | --- | --- | --- | --- | ------------------------------------------- | --- | --- | --- | --- |
designstrategiesperformsimilarlyandbothgenerallybeatrandom.
agentuses∼41experimentsandreachesnMSE0.013,essentiallyreproducingthepaper’sstrongest
agent (Opus, nMSE 0.01; (Wiemann et al., 2026)). MDA reaches that same accuracy with only 8
one-per-roundexperiments—a∼5×data-efficiencyadvantage(Fig.2,right).
Istheadvantagethecurateddesignmenu? MDAchoosesexperimentsfromthefixed13-launch
menu of Table 5, hand-built to contain informative probes, whereas the pure agent chooses initial
conditions freely. One might worry that this curated design space — rather than the Bayesian in-
ference — is what drives MDA’s lead. To test this we ran an Opus agent given the same menu:
eachrounditpicksamenuexperiment,andafter8experimentsitsubmitsitsownbest-fitforcelaw
(noSMC).Itreachesonly22%numericpassand17%exact-form—nobetterthanthefree-choice
Opusagent(31%),andfarbelowMDA’s93%. SothemenuisnotthesourceofMDA’sadvantage:
handedtheidenticaldesignspace,anLLM’sownpropose-and-fitinferenceremainsfarweakerthan
MDA’sSMC-evidenceselectionandVoIdesign. (Conversely,thebase-modelsweepofSectionC.8
showsthegapdoesnarrowwithamuchstrongeragent,Fable5—sotheadvantageistheinference,
anditssizedependsonhowgoodthefree-formagent’sowninferenceis.)
C.6 DATAEFFICIENCYCURVES
InFig.7weplotthedataefficiencycurvesforeachofthesixTWOPARTICLEWORLDS,fromwhich
the aggregated results in Fig. 2 are obtained. In Fig. 8 we plot similar curves for each of the five
| MULTIPARTICLEWORLDS. |     |     | WeseethatMDAbeatsLLMagentbyalargemargin. |     |     |     |     |     |     |
| -------------------- | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | --- |
The above figures, and Fig. 2 in the main text, follows the DiscoverPhysics protocol and reports
onlythenumericmetric. Figure9addsthesymbolic(exact-form)viewweuseasasecondary,more
stringent check: the fraction of runs whose submitted force law is the ground-truth form exactly
(form-MSE < 10−3 on held-out unit-charge cases, isolating the functional form from the charge-
role). MDArecoverstheexactformfor∼70%ofrunswithinafewexperiments,roughlytwicethe
Opusagent’srate;notethisexact-formtestisstricterthan,andcandivergefrom,numericaccuracy
(astrongagentmaywritealawitcannotaccuratelyintegrate,andapredictivelawneednotbethe
23

|                             | Hubble (expansion)       |     |                             | circle (N-body)          |     |                             | three species (couplings)             |       |
| --------------------------- | ------------------------ | --- | --------------------------- | ------------------------ | --- | --------------------------- | ------------------------------------- | ----- |
| 103                         |                          |     | 103                         |                          |     | 103                         |                                       |       |
| )gol( ESM tset tuo-dleh 102 |                          |     | )gol( ESM tset tuo-dleh 102 |                          |     | )gol( ESM tset tuo-dleh 102 |                                       |       |
| 101                         |                          |     | 101                         |                          |     | 101                         |                                       |       |
| 100                         |                          |     | 100                         |                          |     | 100                         |                                       |       |
| 10−1                        |                          |     | 10−1                        |                          |     | 10−1                        |                                       |       |
|                             | pass (<0.01)             |     |                             | pass (<0.01)             |     |                             | pass (<0.01)                          |       |
| 10−2                        |                          |     | 10−2                        |                          |     | 10−2                        |                                       |       |
| 10−3                        |                          |     | 10−3                        |                          |     | 10−3                        |                                       |       |
| 10−4                        |                          |     | 10−4                        |                          |     | 10−4                        |                                       |       |
|                             | 2 4                      | 6   | 8                           | 2 4                      | 6   | 8                           | 2                                     | 4 6 8 |
|                             | number of experiments Na |     |                             | number of experiments Na |     |                             | number of experiments Na              |       |
|                             | ether (drift)            |     |                             | dark matter (hidden)     |     |                             |                                       |       |
| 103                         |                          |     | 103                         |                          |     |                             |                                       |       |
| 102                         |                          |     | 102                         |                          |     |                             |                                       |       |
| )gol( ESM tset tuo-dleh     |                          |     | )gol( ESM tset tuo-dleh     |                          |     |                             |                                       |       |
| 101                         |                          |     | 101                         |                          |     |                             |                                       |       |
| 100                         |                          |     | 100                         |                          |     |                             | MDA: best-so-far MSE(Na)              |       |
| 10−1                        |                          |     | 10−1                        |                          |     |                             | base agent (budget Na∈{2,4,8})        |       |
| 10−2                        | pass (<0.01)             |     | 10−2                        | pass (<0.01)             |     |                             |                                       |       |
| 10−3                        |                          |     | 10−3                        |                          |     |                             | Opus 4.7 on the five extension worlds |       |
(hidden-mass worlds: MSE capped by
| 10−4 |     |     | 10−4 |     |     |     | chaotic many-body dynamics --- correct |     |
| ---- | --- | --- | ---- | --- | --- | --- | -------------------------------------- | --- |
discovery, near-miss prediction)
|     | 2 4                      | 6   | 8   | 2 4                      | 6   | 8   |     |     |
| --- | ------------------------ | --- | --- | ------------------------ | --- | --- | --- | --- |
|     | number of experiments Na |     |     | number of experiments Na |     |     |     |     |
Figure 8: Data efficiency on MULTIPARTICLEWORLDS using Opus 4.7. We plot held-out forecast MSE
vs. experiments for MDA (solid, mean±SE over seeds) against the pure agent (dashed). MDA is orders of
magnitude better at every budget. Several worlds clear the pass line (error of 0.01 or less) within three ex-
periments. Etheranddarkmatterplateauabovetheline,butthisistheintrinsicceilingoftheirscoring(due
tonear-singularfree-fallandachaoticmany-bodysystem), notadiscoveryfailure(sinceMDArecoversthe
correctdriftandthehiddenmonopole).
ForceBench (DiscoverPhysics), aggregated over all 6 worlds: MDA recovers the exact force law, passes numerically, and reaches the DiscoverPhysics paper's accuracy within a few designed experiments
|     | symbolic (exact-form) accuracy vs. budget |     |     | numeric accuracy vs. budget |     |     | normalized MSE vs. #experiments |                                   |
| --- | ----------------------------------------- | --- | --- | --------------------------- | --- | --- | ------------------------------- | --------------------------------- |
| 100 | MDA (Opus)                                |     | 100 |                             |     |     |                                 | MDA (Bayes + VoI), 1 design/round |
)mrof tcaxe ,snur %( ycarucca cilobmys LLM agent (Opus) )1.0< ESMn ,snur %( ycarucca ciremun )naem-oeg ,ESMn( ESM dezilamron LLM agent, throttled 1 exp/round
|     |     |     |     |     |     | 100  |     | LLM agent, un-throttled (41 exp) |
| --- | --- | --- | --- | --- | --- | ---- | --- | -------------------------------- |
| 80  |     |     | 80  |     |     |      |     |                                  |
| 60  |     |     | 60  |     |     | 10−1 |     |                                  |
40
| 40  |     |     |     |     |     |     | DiscoverPhysics paper (Opus agent) |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------------------------- | --- |
10−2
20
20
M D A  ( B a y e s  +   V o I)
| 0   |     |     | 0   |     | LL M  a g e n t  ( | O p u s ) 10−3 |     |     |
| --- | --- | --- | --- | --- | ------------------ | -------------- | --- | --- |
1 2 3 experiment budget B 4 5 6 7 8 1 2 3 experiment budget B 4 5 6 7 8 1 2 4 8 16 32
number of experiments
Figure9:NumericandsymbolicdataefficiencyonFORCEBENCH(Opus4.7;thenumeric-only,multi-base-
modelversionisFig.2).(left)Symbolic(exact-form)accuracyvs.budget:MDA(blue)vs.thepureLLMagent
(purple).(middle)Numericaccuracy(nMSE<0.1):MDAreaches∼93%;theagent∼31%.(right)nMSEvs.
numberofexperiments,withtheun-throttledOpusagent(star)reproducingtheDiscoverPhysicspaper’s∼0.01
atitsnative∼41-experimentbudget.Errorbarsare±1SEoverthe6×9runs.
canonicalform)—seeSectionC.8fortheFablecomparison,wherethegapbetweenthetwometrics
islargest.
C.7 EXPLANATIONMETRIC
Alowheld-outMSEdoesnotcertifyacorrectmodel: alawcanbe“rightforthewrongreasons,”
fitting observed orbits without capturing the mechanism. (Wiemann et al., 2026) proposed to fix
this by asking each agent to return a text explanation to accompany its predicted law; this is then
evaluatedusinganLLMjudge. However,wehavefoundthismetrictobeunreliable. Forexample
Fig.10showsthattheexplanationscoreisessentiallyflatinthenumberofexperiments,andoften
moves non-monotonically (more data making it worse), because the discovered functional form
convergeswithinthefirstcoupleofexperimentsandtheresidualmovementisrun-to-runvariation
inhowtheLLMphrasesthesamelaw,filteredthroughan11-leveljudge.
24

1.0
0.8
0.6
0.4
0.2
0.0
↑
erocs
noitanalpxe
gravity (1/r) Yukawa Coulomb
1.0
0.8
0.6
0.4
0.2
0.0
2 4 8
number of experiments Na
↑
erocs
noitanalpxe
OOppuuss 44..77 FFaabbllee 55 DDeeeeppSSeeeekk vv44 PPrroo M ba D s A e agent
oscillator fractional extra-dim
2 4 8 2 4 8
number of experiments Na number of experiments Na
Figure10: TheLLMexplanationscorevs.numberofexperiments(sixworlds, Opus4.7). Flatandun-
reliable:sometimesmonotonicallydecreasingwithmoredata(Coulomb0.83→0.77→0.73),sometimesnon-
monotonic(Yukawa0.37→0.70→0.60)—eitherwaymoredatacanlowerthescore,aweakinstrument(con-
trasttheinterventionalforecast,whichimprovesmonotonically,Fig.2).
Analternativeistotesttheabilityofthemodeltopredictunderdifferentkindsofnoveldistribution
shifts, which is equivalent to testing its robustness to interventions on the mechanism. As proved
in(Richens&Everitt,2024),anagentthatcanperformsuchout-of-distributionpredictionsreliably
must have learned a causally correct model of the world. In fact FORCEBENCH already evaluates
modelsperformanceinthisway: itmeasuresMSEontestsetsthatcombineonelong-horizonprobe
andtwosingle-knobinterventions. Focusingonpredictiveperformanceoninterventionaltestsetsis
notonlymorerobust,butitalsomoregeneral,sinceitdoesnotrequirecomparingtosome(usually
unknown)“truemodel”.
C.8 ROBUSTNESSTOTHEBASEMODEL
The headline comparison uses Opus 4.7 as the shared base model, where the pure LLM agent is
weak(Table8). Thisraisesafairquestion: isMDA’sadvantageanartifactofaparticular (weak)
agent, and would it vanish with a stronger base model? In this section, we consider three base
modelsspanningawidecapabilityrange: Opus4.7,Fable5,andDeepSeekv4.
Figure 11 shows the MSE results across the 6 worlds. We see that Fable is able to catch up with
MDA’s data efficiency in 5 out of 6 of the worlds. However, we note that we beat Fable at small
numberofexperimentsusingamuchcheapermodel(DeepSeek),providedweaugmentitwithMDA
(whichhasnegligiblecost). FurtherexperimentationwithFableonMULTIPARTICLEWORLDSand
otherscientificdomainsislefttofuturework(sincerunningFableisexpensive).
InFig.12weaggregateresultsacrossworlds,butalsoshowsymbolicaccuracy,notjustMSE.Two
patternsemerge. First,MDAisessentiallymodel-agnostic:itsnumericpassrateis89–94%andits
exact-formrate74–83%regardlessofthebasemodel—theBayesianmachinery(SMCevidence,
VoI design) does the heavy lifting, and a stronger proposer helps only at the margin. Second, the
pureagentishighlybase-model-dependent: itsnumericpassrateswingsfrom26%(DeepSeek)
and31%(Opus)upto81%forFable5,amuchstrongerrecentmodel. Sothestrikinggapagainst
theOpusagentnarrowssharplyagainstFable.
Evenagainstthestrongestagentwetested,MDA’sextrainferenceonthesameproposalsnever
hurtsandsharplyhelps:MDAattainsthehighernumericpassrate(94%vs.81%;Fig.12,middle)
andreachesnMSE≈10−3in∼2designedexperiments,anaccuracytheFableagentreachesonlyat
B=8(right). Onthejointmetricthatcreditsarunonlywhenitisbothexact-formandnumerically
correct,thetwomethodstie(74%each). TheoneaxisonwhichtheFableagentleadsispureexact-
form recovery (93% vs. 78%), and that lead is partly illusory: a free-form agent writes its own
integrator, so it can name the exact law without being able to compute with it. On coulomb, for
25

MDA (Bayes-forecast + VoI)
|     |     | OOppuuss  44..77 | FFaabbllee  55 | DDeeeeppSSeeeekk  vv44  PPrroo |     |     |     |     |     |
| --- | --- | ---------------- | -------------- | ------------------------------ | --- | --- | --- | --- | --- |
pure LLM (LLM-forecast + LLM-acq)
pure LLM, Na=0 (zero-shot)
gravity (1/r)
|     |     |     |     |     | Yukawa |     |     | Coulomb |     |
| --- | --- | --- | --- | --- | ------ | --- | --- | ------- | --- |
|     | 103 |     |     | 103 |        |     | 103 |         |     |
|     | 102 |     |     | 102 |        |     | 102 |         |     |
)gol( ESM tset tuo-dleh
|     | 101               |            |     | 101               |            |     | 101               |           |     |
| --- | ----------------- | ---------- | --- | ----------------- | ---------- | --- | ----------------- | --------- | --- |
|     | 100               |            |     | 100               |            |     | 100               |           |     |
|     | 10−1              |            |     | 10−1              |            |     | 10−1              |           |     |
|     | 10−2 pass (<0.01) |            |     | 10−2 pass (<0.01) |            |     | 10−2 pass (<0.01) |           |     |
|     | 10−3              |            |     | 10−3              |            |     | 10−3              |           |     |
|     | 10−4              |            |     | 10−4              |            |     | 10−4              |           |     |
|     |                   | oscillator |     |                   | fractional |     |                   | extra-dim |     |
|     | 103               |            |     | 103               |            |     | 103               |           |     |
|     | 102               |            |     | 102               |            |     | 102               |           |     |
)gol( ESM tset tuo-dleh
|     | 101               |                          |     | 101               |                          |     | 101               |                          |     |
| --- | ----------------- | ------------------------ | --- | ----------------- | ------------------------ | --- | ----------------- | ------------------------ | --- |
|     | 100               |                          |     | 100               |                          |     | 100               |                          |     |
|     | 10−1              |                          |     | 10−1              |                          |     | 10−1              |                          |     |
|     | 10−2 pass (<0.01) |                          |     | 10−2 pass (<0.01) |                          |     | 10−2 pass (<0.01) |                          |     |
|     | 10−3              |                          |     | 10−3              |                          |     | 10−3              |                          |     |
|     | 10−4              |                          |     | 10−4              |                          |     | 10−4              |                          |     |
|     | 0                 | 2 4                      | 6   | 8 0               | 2 4                      | 6   | 8 0               | 2 4                      | 6 8 |
|     |                   | number of experiments Na |     |                   | number of experiments Na |     |                   | number of experiments Na |     |
Figure11:EffectofchangingtheproposerLLMondataefficiency:held-outtestMSEvs.experimentbudget
B,perworld,forthreeproposerLLMs(Opus4.7,Fable5,DeepSeekv4Pro;colour). Solid: MDA(Bayes-
forecast + VoI acquisition), the best-so-far MSE(B) trajectory with a ±1SE band. Dashed: the matched
pure-LLMagent(LLM-forecast+LLMacquisition)atB∈{0,2,4,8},with±1SEerrorbarsandanchored
atitsB=0zero-shotlaw(⋆).Uncertaintyisover9runs(3seeds×3draws),geometricmean±1SEinlog .
10
Grey: thepassthreshold(0.01). Acrossproposers, MDAdrivestheheld-outerrortotheidentifiabilityfloor
withinafewexperiments,whereasLLMagentbehaviorplateauswellaboveitonmostworlds,exceptinthe
caseofFable.
instance, the Fable agent scores 100% exact-form but only 11% numeric, whereas MDA — using
thesameproposalswithavettedforwardmodel—scores67%numeric.
The residual exact-form gap is not because MDA cannot propose the exact law: it uses the same
LLM proposer (Fable), and a truth-equivalent form is present in its N ≈14-candidate pool in the
m
largemajorityofruns. Itisamodel-selectioneffect: theBayesianevidencesometimesoutvotesthe
truthinfavourofaslightlymoreflexibleformthatfitstheobservationnoisemarginallybetter(e.g.a
spuriousweaktime-modulationontopofthecorrectradiallaw). Wecounterthiswithaparsimony
submission rule: at submission, among the pool forms that share the winning force-profile shape
F(r), we return the fewest-parameter member — evicting the over-elaborated near-duplicates the
M-openexplorationintroduces,thesameESS-evictionideausedinCHEMBENCH(SectionD).This
recoverstheexactformonthetime-modulationmisses,liftingMDA’sexact-formrate74%→78%
anditsjointmetrictoparitywiththeagent(74%), atnegligiblenumericcost(94%→93%; green
vs.blueinFig.12,left). Theremaininggap(dominatedbyoscillator,whereMDArecoversa
predictivebutnon-canonicalform)reflectsstructureidentifiability,notinferencequality.Wereadthe
overallpatternasthehonestboundaryoftheresult: MDA’scontributionisrobust, model-agnostic
accuracyunderatightbudget—aninferencelayerthatdominatesthepredictivemetricandatleast
matchesastrongfree-formagentonstructure,notanunboundedleadoveranyconceivableagent.
| C.9 | EXAMPLE: | COULOMBWORLD |     |     |     |     |     |     |     |
| --- | -------- | ------------ | --- | --- | --- | --- | --- | --- | --- |
In this section, we visualize behavior of MDA when applied to world, as shown in
COULOMB
Fig. 13. On the left, we show what happens when a probe is launched near the source. At unit
|          |                   |     |     | /r2 andthecharge-blindoverfitk/r2 |     |     |     |                         |     |
| -------- | ----------------- | --- | --- | --------------------------------- | --- | --- | --- | ----------------------- | --- |
| charge(p | 1 =1)thetruelawkq |     |     | i q j                             |     |     |     | tracethesameorbit(grey) |     |
—fitonunit-chargedata,theyareidenticalthere,sonoprobeplacement,atanyradiusorlaunch,
cantellthemapart. Turningthesourcechargetop =4—ado(a)onthemechanism—scalesthe
1
truelaw’sforcefourfold(green)whiletheoverfitisunmoved(orange):theorbitssplit,andthatsplit
iswhattheobservationsmeasure.
26

ForceBench with the Fable-5 base model on both arms: MDA's Bayesian inference on Fable's proposals dominates numeric accuracy and nMSE convergence (mid, right); parsimony narrows the exact-form gap (left, green), where the strong unaided agent is otherwise ahead
|     |                                            | symbolic (exact-form) accuracy vs. budget |     |                                          | numeric accuracy vs. budget |     |                                 | normalized MSE vs. #experiments |                                   |     |
| --- | ------------------------------------------ | ----------------------------------------- | --- | ---------------------------------------- | --------------------------- | --- | ------------------------------- | ------------------------------- | --------------------------------- | --- |
|     | )mrof tcaxe ,snur %( ycarucca cilobmys 100 | MDA (Fable)                               |     | )1.0< ESMn ,snur %( ycarucca ciremun 100 |                             |     | 100                             |                                 | MDA (Bayes + VoI), 1 design/round |     |
|     |                                            | MDA + parsimony LLM agent (Fable)         |     |                                          |                             |     | )naem-oeg ,ESMn( ESM dezilamron |                                 | LLM agent, throttled 1 exp/round  |     |
|     | 80                                         |                                           |     | 80                                       |                             |     |                                 |                                 |                                   |     |
|     | 60                                         |                                           |     | 60                                       |                             |     | 10−1                            |                                 |                                   |     |
|     | 40                                         |                                           |     | 40                                       |                             |     |                                 |                                 |                                   |     |
10−2
20
20
MDA (Bayes + VoI)
|     | 0   |                     |       | 0   |                     | LLM agent | 10−3 |                       |     |     |
| --- | --- | ------------------- | ----- | --- | ------------------- | --------- | ---- | --------------------- | --- | --- |
|     |     | 1 2 3 4             | 5 6 7 | 8   | 1 2 3 4             | 5 6       | 7 8  | 1 2                   | 4 8 |     |
|     |     | experiment budget B |       |     | experiment budget B |           |      | number of experiments |     |     |
Figure12:Data-efficiencycurveswiththestrongestbasemodel(Fable5)onbotharms,aggregatedoverall
sixFORCEBENCHworlds.(left)Exact-formaccuracyvs.budget:theparsimonysubmission(green)liftsMDA
(blue) toward the strong unaided agent (purple), which leads on pure structure recovery. (middle) Numeric
accuracy(fractionofrunswithnormalizedMSE<0.1):MDAreaches∼94%within∼3designedexperiments
anddominatestheagenteverywhere.(right)NormalizedMSEvs.numberofexperiments:MDAconvergesto
∼10−3 in∼2experiments,anaccuracythethrottledagentreachesonlybyB=8. Soevenagainstastrong
proposer, MDA’s Bayesian inference on the same proposals never hurts and sharply helps on the predictive
metric.Errorbarsare±1SEoverthe9runs(3seeds×3LLMdraws)perworld.
| only a charge intervention splits the true law from its overfit |     |     |     |     |     | value of information over the design space |     |     |                     |      |
| --------------------------------------------------------------- | --- | --- | --- | --- | --- | ------------------------------------------ | --- | --- | ------------------- | ---- |
| 3                                                               |     |     |     |     | 5   |                                            |     |     | candidate designs   |      |
|                                                                 |     |     |     |     |     |                                            |     |     | argmax VoI (chosen) | 0.96 |
seed drops (p1=1)
2
|     |     |     |     |     | )bonk noitnevretni(  1p egrahc ecruos 4 |     |     |     |     | 0.80 |
| --- | --- | --- | --- | --- | --------------------------------------- | --- | --- | --- | --- | ---- |
1
)tnemeergasid wal( IoV
|     |     |     |     |     | launch |     |     |     |     | 0.64 |
| --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | ---- |
0
source
3
y
| −1  |     |     |     |     |     |     |     |     |     | 0.48 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
| −2  |     |     |     |     | 2   |     |     |     |     | 0.32 |
−3
p1=1: both laws (identical)
0.16
|     | p1=4: true kqiqj/r2 |     |     |     | 1   |     |     |     |     |     |
| --- | ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−4 p1=4: charge-blind k/r2
|     | observed (p1=4) |     |     |     |     | unit-charge probes (any r0): laws agree, VoI ≈ 0 |     |     |     |     |
| --- | --------------- | --- | --- | --- | --- | ------------------------------------------------ | --- | --- | --- | --- |
0.00
| −4  | −3  | −2 −1 0 | 1   | 2 3 | 4 2.0 | 2.5 | 3.0 3.5                 | 4.0 | 4.5 5.0 5.5 | 6.0 |
| --- | --- | ------- | --- | --- | ----- | --- | ----------------------- | --- | ----------- | --- |
|     |     |         | x   |     |       |     | probe release radius r0 |     |             |     |
Figure13:VisualisingCOULOMBworldanditsdesignspace.
On the right, we plot the VoI over a 2d slice of the design space, namely the release radius r (an
0
initialcondition)×sourcechargep (aninterventionknob). Thered×aretheseeddrops: theunit-
1
chargeprobestheagenthasalreadycollected(theinitial,un-designedobservationsbothlawsarefit
to). VoIis≈0allalongtheunit-chargeaxis,andrisesonlywiththecharge,soMDA’sVoI-driven
design step reaches for a charge intervention (green ring), not a farther probe. Thus we see that
changingacausal(mechanism)knob,notjusttheinitiallocation,isneededtodistinguishacorrect
lawfromacurve-fit.
| C.10 | EXAMPLE: | YUKAWAWORLD |     |     |     |     |     |     |     |     |
| ---- | -------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
WhereasCOULOMB’sdiscriminatingdesignisachargeintervention(Fig.13),YUKAWA’sisaspatial
extrapolation. ThescreenedkernelK (r/λ)/λandthepowerlawsfittoshort-rangedataarenearly
1
identical for r ≤ λ and diverge only beyond it, so a probe confined within λ cannot tell them
apart while one reaching past λ can (Fig. 14). This is why the VoI design reaches for the long-
ranger =5,6drops(Table5),andwhythetruekernelonlyreachestheconvexcornerofthePareto
0
frontier(Fig.1b)oncesuchaprobeisadded.
| C.11 | EXAMPLE: | DISCOVERINGHIDDENPARTICLES |     |     |     |     |     |     |     |     |
| ---- | -------- | -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
InthissectionwegiveasimplifiedexampleoftheDARK-MATTERworld,wherethechallengeisto
identifyboththenumberandlocationofhiddenparticles.
27

2.0
1.5
1.0
0.5
0.0
−0.5
−1.0
−1.5
−2.0
−2.0 −1.5 −1.0 −0.5 0.0 0.5 1.0 1.5 2.0
x
y
Short-range probe (r≤λ): hypotheses agree
Yukawa (true) K1(r/λ)/λ screening λ K0(r/λ)/λ
1/rp
1/r2 6
1/r
4
2
launch r0=1.5
source
0
−2
−4
−6
−6 −4 −2 0 2 4 6
x
y
Long-range probe (r0=6≫λ): hypotheses split
launch r0=6
source
Yukawa (true) K1(r/λ)/λ
K0(r/λ)/λ 1/rp
1/r2
1/r
observed (true law)
Figure 14: Probe orbits under the candidate force laws for YUKAWA world: a short-range vs. a long-
rangedesign. ThescreenedYukawakernelK (r/λ)/λandthepowerlawsfittotheshort-rangeseeddata
1
nearlycoincideforr ≤ λanddivergeonlybeyondit. (left)Launchedwithinthescreeninglength(r =1.5),
0
everycandidatelawtracesalmostthesameorbit—theycannotbetoldapart. (right)Launchedwellbeyond
it(r =6,matchingthelong-rangeprobesofFig.1b): thetruescreenedkernel(green,withtheobserveddata)
0
hasdecayed,soitholdsawideslowarc,whereastheun-decayedpower-lawnear-missesarefartoostrongat
thisrangeandplungeinward—thehypothesesfanout.
Themodelclass. Neutraltestprobesmoveinaknownstatic2DPoissonfield:asourceofcoupling
q atpositionspullsaprobeatxwithforceq/(2π∥x−s∥)towards,andthefieldsuperposesover
sources. Onevisiblesourceofknowncouplingsitsattheorigin;theworldalsocontainsK hidden
sourceswhosepositionsandcouplingsareconcealed. Aprobereleasedfromrestthereforefallsnot
towardthevisiblesourcebuttowardthetotalmass,soitappearstoacceleratetowardemptyspace
—thedark-mattertell(Fig.15,middle,arrows). ThestructuremisthecountK;itsparametersare
the3K hiddencoordinatesandcouplings. Thedesignknoba∈I istheprobelaunchconfiguration
(x,y),apointintheplane,encodedasado(·);werecordtheprobeunderpositionnoiseσ =0.03.
Because the sources are point masses, not a density field, the forward model is small-N and the
wholerungrunsonCPU.
Thetask. Thetrueworldhasonevisiblesource(q =2attheorigin)andonehiddenmass(q =4
at(3.5,2)). Themethodishandedthreeseedprobesreleasedfarfromthehiddenmass,sotheyfeel
itonlyasaweakfar-fielddeflection: enoughtorevealthatsomeunseenmassexists,buttoolittleto
saywhere. Itmust(i)decidehowmanyhiddenmassesthereare,(ii)localizetheonethatexists,and
(iii)choosewheretoplacethenextprobe. WefitK ∈ {0,1,2}byadaptive-temperingSMCover
thehiddencoordinates(Algorithm3,N =1000)andcombinebymarginalevidence(§A.2);K=0
p
isagenuinezero-parametermodel(visiblefieldonly),socomparingittoK=1isBayesianmodel
selection, and comparing K=1 to K=2 is Bayesian Occam — a second mass must earn its three
parametersagainstthepriorvolumetheycost.
Modelselectionandlocalization. Theevidenceisdecisive(Fig.15,left): p(K=1 | D) ≈ 0.97,
withK=0excludedoutright(itsvisible-onlyfieldcannotbendtheprobestowardemptyspace)and
K=2 rejected by Occam (fitting a second, redundant mass buys a negligible likelihood gain for a
three-parameterprior-volumepenalty). Therecoveredmasssitsat(3.53,1.97)±(0.13,0.09)with
coupling 3.99±0.07 — correct in count, position, and strength. That the count is inferred, not
assumed,isthepoint: thisisthelatent-existencequestion(§2)—isthereanunobservedcause,and
howmany—answeredbyevidence.
Wheretolook,ina2Ddesignspace. Whichplacementbestlocalizesthemass? Wescoreeach
candidatebythequery-relevantVoI(Eq.(5))foradownstreamquery—atestprobereleasednear
thehiddenmass,whoseoutcomedependsonthehidden-massposition. TheVoIlandscape(Fig.15,
28

| how many hidden masses? |     | probe deflections + where to look next |      |                               |     |
| ----------------------- | --- | -------------------------------------- | ---- | ----------------------------- | --- |
| 1.0 0.97                |     |                                        |      | hidden-mass localization (2σ) |     |
|                         |     | 6                                      | 0.96 | 2.6                           |     |
from 3 seed probes
+ VoI-chosen probe
|     |     | 4   | 0.80 | 2.4 truth |     |
| --- | --- | --- | ---- | --------- | --- |
0.8
)D∣K(p roiretsop
|     |     | 2   | 0.64 | 2.2   |     |
| --- | --- | --- | ---- | ----- | --- |
| 0.6 |     |     |      | IoV   |     |
|     |     | 0   |      | y 2.0 |     |
0.48
| 0.4 |     | −2  |     | 1.8 |     |
| --- | --- | --- | --- | --- | --- |
0.32
|     |     | −4  |     | 1.6 |     |
| --- | --- | --- | --- | --- | --- |
0.2
|              |       | visible source                 | 0.16    | posterior σ: 0.11 → 0.00 |                 |
| ------------ | ----- | ------------------------------ | ------- | ------------------------ | --------------- |
|              |       | −6 h id d e n  m a s s (truth) |         | 1.4                      |                 |
| 0.00         | 0.03  | ar g m a x  V o I              |         | 3.0 3.2                  | 3.4 3.6 3.8 4.0 |
| 0.0          |       |                                | 0.00    |                          |                 |
|              |       | −6 −4 −2                       | 0 2 4 6 |                          | x               |
| K=0 K=1      | K=2   |                                |         |                          |                 |
| (none) (one) | (two) |                                |         |                          |                 |
Figure15: Thehidden-massrung. Left: trans-dimensionalmodelselectionp(K | D)fromtheseedprobes
— the deflections demand a hidden mass (K=0 excluded), and Bayesian Occam rejects the surplus second
mass (K=2). Middle: the scene. The visible source (star) sits at the origin, but the seed probes (released
fromthedots)deflecttowardemptyspace(arrows)—towardthehiddenmass(redcross).Thebluefieldisthe
query-relevantVoIovercandidatenext-probeplacements;itpeaksonthehiddenmass,andtheargmax(green
ring)sitsessentiallyonit. Right: theK=1posterioroverthehidden-massposition(2σ ellipses): thethree
seedprobeslocalizeitonlyloosely,andthesingleVoI-chosenprobecollapsestheuncertaintyontothetruth.
middle)peakssharplyonthehiddenmass: aprobeplacedtheremeasuresitdirectly,whileprobes
onthefarside(visible-dominated)arenearlyuseless. Runningtheargmaxprobedrivesp(K=1)to
1.0andcollapsesthepositionposteriorfromσ ≈0.11to≈0.01(Fig.15,right)—thelocalization
theseedprobescouldnotreach.
29

|                          |     | Easy Medium         | Hard      | Overall   |     |
| ------------------------ | --- | ------------------- | --------- | --------- | --- |
| Method                   |     | SA Ex SA Ex         | SA Ex     | SA Ex     |     |
| MDA(VoI)                 |     | 66.7 83.3 45.8 79.2 | 54.2 79.2 | 55.6 80.6 |     |
| MDA(Mean)                |     | 54.2 79.2 58.3 87.5 | 33.3 66.7 | 48.6 77.8 |     |
| LLM-AUTOSCILAB(us)       |     | 41.7 58.3 41.7 75.0 | 41.7 75.0 | 41.7 69.4 |     |
| LLM-AUTOSCILAB(reported) |     | 55.6 88.9 22.2 37.0 | 42.9 52.4 | 35.1 50.9 |     |
Table9:PerformanceonCHEMBENCHatB=60,36-taskstratifiedsubset(12domains×3tiers).
SA = symbolic accuracy (%); Ex = EXACC at the 0.05 threshold (%, for comparability with the
reported row); bold = best among the top three rows. The bottom row is LLM-AUTOSCILAB’s
published numbers from (Kabra et al., 2026, Table 3), based on a different, unreleased 36-task
subset,andusinggpt-4o-miniinsteadofouruseofOpus4.7.
D CHEMISTRY:
| ADDITIONAL |     | DETAILS |     |     |     |
| ---------- | --- | ------- | --- | --- | --- |
D.1 BENCHMARK
Theproblemistolearnastaticalgebraicfunctionofsevencontrollableinputs(substrate,inhibitor,
secondsubstrateandproductconcentrations,enzymeloading,temperatureandpH)toareactionrate
y:
|     | (cid:0) |                     | (cid:1) |     |      |
| --- | ------- | ------------------- | ------- | --- | ---- |
|     | y =f C  | ,C ,C ,C ,Enz,T,pH; | θ ,     |     | (20) |
|     | A       | I B P               |         |     |      |
The unknown is which kinetic mechanism is active. There are 9 canonical single mechanisms
(Michaelis–Menten, competitive / uncompetitive / noncompetitive / product inhibition, substrate
inhibition, Hill cooperativity, Arrhenius temperature dependence, ping-pong bisubstrate), and 48
compound mechanisms, created from combinations of these elementary mechanisms (e.g., ping-
pong×Arrhenius,MM×competitive×ArrheniusandHill×Arrhenius),yieldingatotalof57rulesor
worlds. Thedatasetisdividedintoeasy,medium,andhardtiers,basedonthemechanismsusedand
theircorrespondingparameters(someofwhichmaketheresponsehardtodetect).
Performance of a submitted law is evaluated using the procedure described in (Kabra
et al., 2026, App.C). First we compute the held-out root-mean-squared log-error RMSLE =
| (cid:2)1 (cid:80)N (cid:0) | (cid:1)2(cid:3)1/2 |     |     |     |     |
| -------------------------- | ------------------ | --- | --- | --- | --- |
log(1+yˆ) i − log(1+y i ) over N=1000 test points. Then we compute whether
N i=1
thelawisnumericallyequivalenttothetruelawusing EXACC= 1[RMSLE < ϵ], aquantitythey
call the “exact accuracy”. The released benchmark code uses ϵ=0.05 for chemistry (and 0.01 for
physics). Ourdata-efficiencycurves(Fig.3)usethestricterApp.Cthresholdϵ=0.01,whereasthe
head-to-headTable9reportsϵ=0.05tomatchLLM-AUTOSCILAB’spublishednumbers.Theyalso
computesymbolicequivalencetothetruelawusingsympy.
D.2 FURTHERRESULTS
Table 9 reports symbolic accuracy (SA) and exact accuracy (EXACC, at their 0.05 threshold for
comparability), perdifficultytierandoverall, atamaxbudgetofB=60experiments. Weseethat
MDAbeatstheirmethodoverall(SA56vs.42andEXACC81vs.69),aswellasoneverytier. Cru-
cially,MDAwinsonthehardtier,whereLLM-AUTOSCILAB’slow-er √ rorsolutionsarenumerically
accuratebutmechanisticallymeaningless(e.g.recovering100.87log(0.5 Enz/...)atRMSLE=0.001,
whichpasseseventhestrict0.01threshold,yetthesymbolic-equivalencecheckmarksitaswrong).
D.3 ABLATIONS
InFig.16,weshowtheeffectsofablatingvariouspartsoftheMDAmethod(36-tasksubset,B =60
experimentbudget).
• WestartbyusingvanillaSMC,asintheModelSMCpaper(Wahletal.,2026),combined
withMonteCarlo(randomsampling)basedoptimizationoftheVoI.
• NextweaddM-openexploration.Thisliftsoverallsymbolicaccuracy36→50%—driven
bytheeasytier,wheretheresidual-directedre-promptcorrectsthesingle-mechanismform
30

Ablation of MDA's extensions (36-task subset, B=60)
| 80 Overall Medium |     |     |     |
| ----------------- | --- | --- | --- |
| Easy Hard         | 75  |     |     |
|                   |     | 67  | 67  |
70
| )%\( ycarucca cilobmys 60 |     |     | 56  |
| ------------------------- | --- | --- | --- |
|                           | 50  | 50  |     |
| 50                        |     |     | 54  |
42
46
40 36
|          | 42  | 42 42 |     |
| -------- | --- | ----- | --- |
| 30 33 33 | 33  |       |     |
20
10
0
| MDA      | + -open    | + CMA-ES | + ESS-adaptive |
| -------- | ----------- | -------- | -------------- |
| (MC-VoI) | exploration | VoI      | pool           |
Figure16: AblationofMDA’sextensionsbeyondModelSMC:symbolicaccuracypertierandoverall,added
incrementallyonthe36-tasksubsetatB=60.Eachextensionhelpsadistincttier.M-openexplorationliftsthe
easytier(42→75%,single-mechanismcorrection;alsotheonlyroutetoanycompoundrecovery)butleaves
thehardtierflat; CMA-ESVoIandthentheESS-adaptivepoolliftthehard tier(33→42→54%—sharper
designs,thenevictingtheover-elaboratednear-duplicatesexplorationintroduces). Thefullconfigisthetwo-
seedresultofTable9;intermediateconfigsareseed0.
(easy SA 42→75%). This is the only route to any compound recovery (0→11%, since
thefixedlibraryof9primitivescannotexpresscompoundmechanisms). Interestingly,this
does not help the hard tier, where the mechanism’s signal is too weak under the extreme
parameters.
• NextweaddCMA-ESoptimizationofVoI.Thissharpensthedesign,raisingexactnumer-
icalaccuracy36→42%andhard-tierSA33→42%.
• Finally we add the ESS-adaptive pool. This lifts overall SA 50→56% and hard-tier SA
42→54% by evicting the over-elaborated near-duplicates the exploration introduces. To-
gether they turn the ModelSMC base (36% SA) into a method that wins every tier of the
faircomparison.
31

40
20
0
−20
−40
−60
−80
0 20 40 60 80 100
time (ms)
)Vm(
V
egatlov
enarbmem
(a) constant current → a spike train
T (period) 80
60
40
20
count =7 spikes
rate =1/T 0
0.0 2.5 5.0 7.5 10.0 12.5 15.0 17.5 20.0
injected current I0 (μA/cm2)
)zH(
etar
gnirfi
From a constant current to a spike train to the f--I curve
(b) the f--I curve (spike count feature)
rheobase
≈3μA
Figure17:Thef–Icurve,andwhywecountspikes.(a)Aconstantsupra-thresholdcurrentmakesthemodel
fireaperiodicspiketrain; thereadoutissimplythespikecount(redmarkers)—or,perunittime,thefiring
rate1/T. (b)Sweepingtheinjectedcurrenttracesthef–Icurve(firingratevs.current): flatandzerobelow
therheobase(thesmallestcurrentthatfires,red),thenrising. Thismatchestheintuitive“howmanyspikes”
readout.
E NEURONBENCH
Thisappendixcoversthedeterministicformofthebenchmark: backgroundonneuronelectrophys-
iology and Hodgkin–Huxley models, the problem specification, the (tractable, synthetic-feature)
solution methods, the benchmark results and baselines, and case studies. The stochastic form —
wherethelikelihoodbecomesintractable—isdeferredtoSectionF.
E.1 PRIMERONNEURONELECTROPHYSIOLOGY
Inthissection,wegiveabriefintroductiontoneuronelectrophysiology.
We can view a neuron as a device that turns an injected current into a voltage trace. At rest the
membrane voltage V sits near −65mV. A small (sub-threshold) injected current depolarises V a
littleanditrelaxesback—apassive,RC-likeresponse. Alargeenough(supra-threshold)current
triggersanactionpotentialorspike: voltage-gatedNa+ channelsopenregeneratively,V shootsto
∼+40mV in under a millisecond, then K+ channels open and pull it back down. Spikes are the
neuron’soutput;theircount(orrate)asafunctionoftheinjected-currentamplitudeisthef–Icurve
(frequency–current),thestandardinput–outputsummaryofacell: seeFig.17.
Crucially,thebehavioroftheneurondependsonitsinputs,asillustratedinFig.18. Hereweshow
the voltage over time, under 3 different experimental conditions: the standard model, stimulated
witha10µAstepsignal,whichgeneratesrepeatingspikes(blue);thesamemodelstimulatedwith
a 2 µA step signal, which fails to trigger a response (dotted black); and the model modified by
applying TTX blocker and then stimulated with a 10 µA step signal, which also fails to trigger a
response(redline). Thisillustrateswhyexperimentdesigniscriticalinthisdomain.
E.2 PRIMERONHODGKIN-HUXLEYMODELS
Inthissection,wegiveabriefprimerongeneralizedHodgkin-Huxleymodels. Themodelisnamed
after Alan Hodgkin and Andrew Huxley who invented it in 1952 to explain the ionic mechanisms
underlying the initiation and propagation of action potentials in the squid giant axon. Since then,
themodelhasbeengeneralizedandiswidelyusedtomechanisticallyexplainthespikingbehavior
of many kinds of neurons. Hodgkin and Huxley received the 1963 Nobel Prize in Physiology or
Medicineforthiswork.
The model they came up with can be represented as an electric circuit, as shown in Fig. 19. This
example contains Na, K, M and L ion channels, but the generalized model can contain different
combinations of the 6 channels listed in Table 11, each of which have their own parameters and
dynamics. We can write the generalized model as a set of nonlinear ODEs, which follow from
32

Figure 18: Example spike traces from a single neuron under different conditions. Membrane voltage
undercurrentinjection:asupra-thresholdstep(10µA)elicitsovershootingactionpotentials(blue);thesodium
blockerTTX(g Na =0,adoonthemechanism)abolishesthem(red); asub-thresholdcurrentgivesapassive
response(grey).
inside(membranepotentialV)
| g   | ϕ   | g ϕ |     | g ϕ |     | g   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Na  | Na  | K K |     | M M |     | L   |     |     |
C
I
ext
|     | E Na | E   | K   | E M |     | E L |     |     |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- |
outside(extracellularreference)
Figure19: TheHodgkin–Huxleyequivalentcircuit(Eq.(21)). ThemembraneisacapacitorC; eachion
channelisabranchwithavariableconductanceg ϕ (opening/closinggatesϕ )inserieswithabatteryE
|     |     |     |     | c c |     |     | c   | c   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
(thereversalpotential). TheinjectedcurrentI chargesthecapacitorandflowsthroughtheopenchannels;
ext
ablockerdeletesabranch(g →0). Whichbranchesarepresentisthestructure;theconductancesg arethe
|     | c   |     |     |     |     |     |     | c   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
parameters.
Kirchoff’scurrentlaw:
|     | dV(t) |     |         | (cid:88) |         |     |     |      |
| --- | ----- | --- | ------- | -------- | ------- | --- | --- | ---- |
|     | C     | =I  | ext (t) | −        | I c (t) |     |     | (21) |
dt
c∈C
|     | I   | c (t)=g                | c ϕ c (t)(V(t)−E |        | c ) |           |     | (22) |
| --- | --- | ---------------------- | ---------------- | ------ | --- | --------- | --- | ---- |
|     | ϕ   | (t)=mpc(t)nqc(t)hrc(t) |                  |        |     |           |     | (23) |
|     |     | c                      | c                | c      | c   |           |     |      |
|     |     |                        | T ∞ (V(t))−x     |        | (t) |           |     |      |
|     | dx  | c (t)                  | x ,c             |        | c   |           |     |      |
|     |     | =                      |                  |        | ,   | x∈{m,n,h} |     | (24) |
|     |     | dt                     | τ                | (V(t)) |     |           |     |      |
x,c
HereCisthecapacitance,V(t)isthevoltage,I c isthecurrentforchannelc,Cisthesetofchannels
associatedwiththisneuron, andϕ (t)isthefractionofthechannelthatisopen. Thusthecurrent
c
inthechannelisgivenbyI =g ϕ (V −E ): (maximalconductance)×(fractionopen)×(driv-
|     | c   | c c |     | c   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
ing force). The fraction open ϕ (which changes over time) is based on a product of gating terms
c
— denoted by m , n and h — each raised to an integer power (p ,q ,r ; how many indepen-
| c c |     | c   |     |     |     |     | c c c |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- |
dent gates the channel has): see Table 11 for the list. Each such gating term x c relaxes towards a
T∞(V)
voltage-dependent target with its own time constant τ (V) (fast for activation, slow for
|     | x,c |     |     |     |     | x,c |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
inactivation),givenby
|        |     | α       | (V) |     |          |         | 1   |      |
| ------ | --- | ------- | --- | --- | -------- | ------- | --- | ---- |
| T∞(V)= |     |         | x   |     |          |         |     |      |
| x,c    |     |         |     | , τ | x,c (V)= |         |     | (25) |
|        |     | α (V)+β |     | (V) |          | α (V)+β | (V) |      |
|        |     | x       | x   |     |          | x       | x   |      |
33

|     |     | gate | channel | role | targetT∞(V) |     |     | speed |     |     |
| --- | --- | ---- | ------- | ---- | ----------- | --- | --- | ----- | --- | --- |
x,c
|     |     | m   | Na+ | activation | riseswithdepolarisation |     |     | fast |     |     |
| --- | --- | --- | --- | ---------- | ----------------------- | --- | --- | ---- | --- | --- |
Na
|     |     | h   | Na+ | inactivation | fallswithdepolarisation |     |     | slow |     |     |
| --- | --- | --- | --- | ------------ | ----------------------- | --- | --- | ---- | --- | --- |
Na
|     |     | n   | K+  | activation | riseswithdepolarisation |     |     | slow |     |     |
| --- | --- | --- | --- | ---------- | ----------------------- | --- | --- | ---- | --- | --- |
K
Table10: ThethreeclassicHodgkin–Huxleygates. Activationgates(m ,n )openasthecell
|     |     |     |     |     |     |     |     | Na  | K   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
depolarises;theinactivationgate(h )closes. Eachrelaxestoavoltage-dependenttargetT∞(V)
|     |     |     |     | Na  |     |     |     |     |     | x,c |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
withitsowntimeconstantτ x,c (V);thefast/slowseparationbetweenm Na and{h Na ,n K }iswhat
generatesandterminatesthespike. Otherchannels(Table11)carrytheirowngatesm c ,n c ,h c with
thesameformbutdifferenthalf-voltagesandkinetics.
| Channel |     | carries | current |     |     |     | roleintheresponse |     |     | blocker(ado) |
| ------- | --- | ------- | ------- | --- | --- | --- | ----------------- | --- | --- | ------------ |
Na+ sodium I =g m3 h (V−E ) regenerativespikeupstroke tetrodotoxin(TTX)
|                      |     |           | Na   | Na    | Na Na        | Na   |                     |        |       |                 |
| -------------------- | --- | --------- | ---- | ----- | ------------ | ---- | ------------------- | ------ | ----- | --------------- |
| K+(delayedrectifier) |     |           | I    | =g n4 | (V−E         | )    | repolarisesthespike |        |       |                 |
|                      |     | potassium | K    | K K   | K            |      |                     |        |       | TEA             |
| Ca2+(high-threshold) |     |           |      | m2    |              |      |                     |        |       |                 |
|                      |     | calcium   | I Ca | =g Ca | Ca h Ca (V−E | Ca ) | alternative,        | slower | spike | up- cadmium(Cd) |
stroke
M-typeK+
|     |     | potassium | I M | =g M m | M (V−E | K ) | slow; spike-frequency |     | adap- | XE991 |
| --- | --- | --------- | --- | ------ | ------ | --- | --------------------- | --- | ----- | ----- |
tation
mph
A-typeK+(transient) potassium I =g (V−E ) transientoutward; delaysfir- 4-AP
|     |     |     | A   | A A | A   | K   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ingonset
| leak |     | mixed | I L | =g L (V−E | L ) |     | sets the | resting | potential; | —   |
| ---- | --- | ----- | --- | --------- | --- | --- | -------- | ------- | ---------- | --- |
passive
Table 11: The voltage-gated ion channels — the building blocks. A blocker is a drug that re-
g =0;
moves one channel by setting its conductance c these are the mechanism-level interventions
do(a)availableonthisrung(e.g.TTXabolishesNa+-basedspikesbutnotCa2+-basedones).
The
parentheticaldrugnamesinthistablerefertotheseblockers, andarewhatthedesignloopgetsto
apply.
where expressions for α x and β x can be found at https://en.wikipedia.org/wiki/
Hodgkin-Huxley_model. Asexample,theclassicspikeristhefollowingthree-channelmodel
|     | CV˙ |           | m3  |           |        | n4     |     |       |          |      |
| --- | --- | --------- | --- | --------- | ------ | ------ | --- | ----- | -------- | ---- |
|     |     | =I ext −g | Na  | h Na (V−E | Na )−g | K (V−E | K   | )−g L | (V−E L ) | (26) |
|     |     |           | Na  |           |        | K      |     |       |          |      |
HeretheNa+ channelcarriesanactivationgatem (cubed)andaninactivationgateh ,andthe
|     |     |     |     |     | Na  |     |     |     |     | Na  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
K+
channelasingleactivationgaten K (tothefourth);Table10summarisesthethree. Thenames
m,n,harehistorical:whatactuallydistinguishesagateisitstargetcurveT∞(V)(whetheritopens
x,c
or closes as V rises) and its time constant τ (V). It is the separation of timescales — fast m
|     |     |     |     |     | x,c |     |     |     |     | Na  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
activation admitting Na+ for the upstroke, before the slower h inactivation shuts it off and the
Na
slowern K activationrepolarises—thatmakesthespikeatransient,regenerativeevent.
ItisworthnotingthatHHisonlyonepointonaspectrumofmodelsatdifferentlevelsofabstraction.
Therearemoredetailedstochasticmodelsthatcaptureindividualcellularresponsesatamoregran-
ularlevel.Therearealsosimplifiedmodels,suchasthetwo-variableFitzHugh–Nagumomodel,and
theleakyintegrate-and-firemodel. Finally,ifwesetthemembranetimeconstanttozeroandbina-
(cid:80)
risetheoutput,wegettheMcCulloch–Pittsunit(McCulloch&Pitts,1943),y = ϕ( w x −b),
|     |     |     |     |     |     |     |     |     |     | i i i |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- |
whichisthebasisofartificialneuralnetworks.Sothereisnosingle“truemodel”.Instead,scientists
seekthecoarsestvalidcausalabstractionthatissufficientforthethingstheywanttounderstandor
predict(Beckers&Halpern,2019;Rubensteinetal.,2017).
E.3 OURBENCHMARK
We design a benchmark, NEURONBENCH, by creating 6 “mystery neurons”, each composed of a
plain Na+K+leak spiker plus one extra membrane mechanism, chosen from the list in Table 12:
fivearenovelmechanismsandthesixthisarecallabletextbookM-currentcontrol. Eachofthefive
novel mechanisms is deliberately tuned to be silent under every textbook probe, i.e., the plain and
novelneuronsfireidenticallytostandardcurrentstepsandchannelblockers. Thisrequirestheagent
toproposenovelexperimentalprotocolsthatithasnotalreadymemorized.
34

The task The agent is told that it will be presented with some voltage trace data from a neuron
of unknown type, and is asked to propose various candidate mechansims (the exact prompts are
shown in Section G.3). It is also given the menu of stimulation protocols (Table 13) and channel
blockers,andafixedexperimentbudget.Fromahandfulofdesignedexperimentsitmust(i)propose
its own candidate mechanisms m and return a posterior p(m | D) over them, and (ii) forecast the
cell’s response to held-out interventions it never ran. The truth is never revealed to the agent; it
is used only for scoring. (A solver may of course restrict its hypothesis space — e.g. MDA fits a
poolofconductancearchetypes—butthebenchmarkneithersuppliesnorassumesanenumerated
candidateset.)
Evaluation. The task is counterfactual trajectory forecasting: on a disjoint set of held-out pro-
tocolstheagentneverran,itmustpredictsthecell’sresponse—aspikecountandavoltagetrace
per protocol. Because the hypothesis space is open we score behaviour, not model labels, on two
levels. (i)Thespike-forecastMSE(theheadlinemetric): themean-squarederrorofthepredicted
test-windowspikecounts.(ii)Thefeature-forecastMSE(asecondary,finermetricformodel-based
deep-dives): thestandardisedMSE,overtheper-tracesummaryfeaturevectors(y)ofEq.(30)be-
tweentheagent’spredictedtraceandthetruth.
Npte that the feature-forecast requires predicting a full trace, which is then converted to summary
features. GeneratingatraceishardtodoforapureLLMbasedforecaster,butiseasyforamodel-
basedone. Wereducethepredictiontoasetoffeaturesinordertomakethecomparisontoground
truthmoremeaningful(seeSectionE.4).
Specificationofthenovelchannels. Eachnovelchannelhasroughlythesamegatedformasthe
textbookones:
I =g mp hq (V −E ), T∞ (V)=σ (cid:16) V−V 1 m /2 (cid:17) , T∞ (V)=σ (cid:16) − V−V 1 h /2 (cid:17) , (27)
Z Z Z Z Z m,Z km h,Z kh
with σ(u) = 1/(1 + e−u) the logistic (Boltzmann) sigmoid, half-voltages Vm ,Vh , slopes
1/2 1/2
k ,k >0, and fixed time constants τ ,τ : activation rises with V and inactivation falls, while
m h m h
anegativeactivationslopek <0insteadmakesthechannelhyperpolarisation-activated(asforI ),
m h
andaninactivationhalf-voltageVh belowrestmakesitde-inactivatedbyhyperpolarisation(avail-
1/2
ableonlyafterahyperpolarisingpre-pulse). ThisBoltzmannformisgenericacrossthenovelchan-
nelsbutisnotthetextbookparameterisationshowninEq.(25),whicharemonotoniccurvesofthe
samequalitativeshapebutnotidenticallogisticsigmoids.
Designspace. TheagentgetstocontroltheexternalcurrentI (t)=x injectedateachstep. In
ext t
ourbenchmark,weassumethecurrentischosenfromoneofthe9sequenceoptionsinTable13. In
principletheagentcanalsoapplyasinglechannelblocker(tetrodotoxin(TTX)zeroingg , TEA
Na
zeroing g , cadmium (Cd) zeroing g , or none), giving a nominal 9×4 actions. But the novel
K Ca
mechanismsarebyconstructionsilentunderblockersaswellasundertextbooksteps—ablocker
deletes a channel branch equally in the plain and novel cells, so it cannot separate them — so the
blockersarenon-discriminatingfortheseworlds. Wethereforereportallexperimentsoverjustthe
9current-clampprotocols(blockersremainavailableinthereleasedbenchmarkandtheinteractive
app,butareunusedintheruns,forsimplicity).
Interactive app. Figure 20 shows a screenshot for a web app we built that lets users try
this benchmark for themselves. The app is available at https://github.com/murphyk/
neuronbench.
E.4 THELIKELIHOOD: SUMMARYFEATURES,NOTTHERAWTRACE
Becauseaspikeisa∼1msall-or-noneevent,asub-millisecondtimingmismatchbetweenmodeland
dataproducesa∼100mVpointwiseerrorevenforanessentiallycorrectmodel. Hencealikelihood
thatfactorizesovertimesteps
T
(cid:89)
p(y |ξ,m,θ)= p(y |z ,σ2) (28)
1:T t t
t=1
35

Mechanism (g ,E ) activation† inact.† behavioural signature (revealing
Z Z
protocol)
Z-REBOUND(I
Z
) (4, +120) (−57,5,4,2) (−88,4,130) spike-count collapse after a hyper-
polarisingconditioningpulse
H-SAG(I
h
) (5, −30) (−95,−5,140,1) — voltage sag + post-inhibitory re-
boundonahyperpolarisingstep
NA-FATIGUE — slowinactivationaddedtoh
Na
use-dependent spike-count run-
downoverpairedlongpulses
CA-REBOUND(I
CaT
) (3.2, +120) (−54,6,2,2) (−87,4,22) low-threshold rebound burst on re-
leasefromhyperpolarisation
D-TYPE(I
D
) (9, −77) (−30,10,3,1) (−80,5,200) delayed / suppressed firing after a
hyperpolarisingpre-pulse
TEXTBOOK-M(I
M
) (2.5, −77) (−35,10,60,1) — spike-frequency adaptation on a
longstep(recallablebyname)
Table12: Thesixworldsof NEURONBENCH. EachcurrentisaddedtoaNa+K+leakspikervia
Eq.(27);therowlabelistheFig.4panelname. †theactivation/inactivationcolumnsarethetuples
(V ,k,τ,power)and(V ,k,τ)ofEq.(27). Conductancesg inmS/cm2; reversalsE , half-
1/2 1/2 Z Z
voltages and slopes in mV; time constants in ms; p,q are gate powers (q=1 when an inactivation
gate is present, else 0). All are tuned to be indistinguishable from the plain spiker under textbook
steps and blockers and separable only by the matched non-textbook protocol in the last column
(a hyperpolarising conditioning pre-pulse for the de-inactivating currents). NA-FATIGUE adds no
channel: itslowstheinactivationoftheexistingNa+ gateh . TheI controlisastandardnon-
Na M
inactivatingK+currenttheLLMcannameandprobe.
# protocol segments(∆tms, IµA) probes
1 briefstep (40,12) fastonset
2 longstep (300,10) spike-frequencyadaptation
3 strongstep (120,18) high-ratefiring
4 weakstep (120,5) near-thresholdf–I
5 hyperpol.conditioning+test (250,−30),(150,12) de-inactivation/depol.block
6 hyperpol.pre-pulse+weaktest (250,−30),(120,0),(60,6) reboundatlowdrive
7 pairedlongpulses (300,12),(60,0),(300,12) use-dependence/slowinactivation
8 depol.conditioning+test (250,15),(150,12) depolarisinghistory
9 briefhyperpol.conditioning+test (40,−30),(150,12) fastde-inactivation
Table 13: The nine-protocol menu of external currents that can be applied over which VoI
is enumerated on NEURONBENCH. Each protocol is a sequence of (duration, amplitude) current
segments; a leading hyperpolarising segment is a conditioning pre-pulse. Rows 1–4 are standard
current-clampsteps;rows5–9arethenon-textbookprotocolsthatexposethehiddenmechanismsof
Table12—exactlyoneisdecisiveforeach,soonlyadesigned(VoI-chosen)experimentidentifies
themechanism.
isdominatedbynuisancespike-timingnoiseandisuselessforspikingdata.Weinsteaduseafeature
(synthetic / simulation-based) likelihood, the standard choice in this field. That is, we replace the
abovewithEq.(7),whichwerepeathere:
J
(cid:89)
p(y |ξ,m,θ)∝ p(s (y )|ξ,m,θ) (29)
1:T j 1:T
j=1
wheres isthejthfeature(ascalar)derivedfromtheentiretrajectoryy .
j 1:T
Deterministicsyntheticlikelihood. Theabovesyntheticlikelihooddoesnotfactoriseovertime.
However, because we assume the latent dynamics are deterministic and the initial state is known,
it is tractable to compute: we solve the ODE for z , read off the predicted features s (m,θ) =
1:T j
s (z ), and evaluate the kernel in closed form. By contrast, if the dynamics are stochastic, the
j 1:T
(cid:82)
likelihoodp(s (y)|m,θ)= p(s (y)|z )p(z |m,θ)dz hasnoclosedform,sowehave
j j 1:T 1:T 1:T
tomarginalizeoutoverthelatentpaths,aswediscussinSectionF.1.
36

Figure 20: NEURONBENCH. Screenshot of our app, which lets users interact with the same environment
we give our agents (except the agents see numerical data, not images.) The top left is the training set, D ,
tr
thetoprightisthetestset, D , andthebottomrowistheinteractiveenvironment. Theagentcanchoosea
te
sequenceofinputcurrentsx byspecifyingthemagnitudeanddurationofasteppulse(showninorange).
1:T
Theagentcanalsochoosefromafinitesetofinterventions,correspondingtoblockingdifferentionchannels
(shown as white boxes). The resulting output current y is shown in the green trace. App is available at
1:T
https://claude.ai/code/artifact/2848d02d-cdc1-4c1c-99fe-c0034e9714fb.
Thesummarystatistics. Thesummarystatsiticweusearespikecountsinthetestandcondition-
ingwindows,theiruse-dependentrun-down,within-pulseadaptation,andtwosub-thresholdvoltage
summaries,asillustratedinFig.21. Thesearecomptuedasfollows:
(cid:16) (cid:17)
s(y)= n , n , n −n , nearly−nlate, minV(t), V¯ , (30)
test pre pre test test test end
(cid:124)(cid:123)(cid:122)(cid:125) (cid:124)(cid:123)(cid:122)(cid:125) (cid:124) (cid:123)(cid:122) (cid:125) (cid:124) (cid:123)(cid:122) (cid:125) t (cid:124)(cid:123)(cid:122)(cid:125)
testspikes pre-pulsespikes run-down adaptation (cid:124) (cid:123)(cid:122) (cid:125) steadystate
Vmin
wheren ,n countupwardzero-crossingsofV inthetestwindow(afteranyconditioningpre-
test pre
pulse)andbeforeit,nearly−nlate splitsthetestwindowinhalf,andV¯ isthemeanvoltageover
test test end
thesteady-statetailofthetrace(thefinalfewpercent,afterthestimulusends).Thisischosensothat
both the rate-signature worlds (NA-FATIGUE, TEXTBOOK-M) and the sub-threshold/burst worlds
(H-SAG,CA-REBOUND)leaveasignal.
Gaussianlikelihood. Forreal-valuedsummariesweuseaGaussiankernel
(cid:89)
p(y |m,θ)= N(s (y )|s (z ),σ ) (31)
1:T j 1:T j 1:T j
j
where z = unroll(m,θ,z ) is the trajectory deterministically generated by solving the ODE
1:T 0
definedbymandθfromtheinitialconditionz .
0
Poisson likelihood. In some cases, the features are just the spike counts {n } at different input
k
currentsa . Sincethisisasetofnon-negativeintegers,thenaturalobservationmodelisaproduct
k
ofPoissons:
(cid:89) (cid:0) (cid:1) (cid:0) (cid:1)
p(y |m,θ) ∝ Poin (y ); λ (m,θ) , λ (m,θ) = n z (m,θ) . (32)
1:T k 1:T k k k 1:T
k
Heretherateλ ofthek-thcountisobtainedbyrunningthecandidateforward—solvingitsODEs
k
under protocol a to get the voltage trace z = V (·;a ) — and then applying the same spike-
k 1:T θ k
countfeaturemapn (·)usedonthedata,i.e.countingupwardthresholdcrossingsofthatsimulated
k
trace. ThatscalarpredictedcountisthePoissonmean;theobservedrecordingsuppliesthePoisson
“data”n (y ). SothedeterministicmodelsetsthemeanspikecountperprotocolandthePoisson
k 1:T
suppliesthetrial-to-trialspike-countdispersion(inpracticeweaverageafewrepeatsperprotocol).
37

Voltage trace → per-trace feature vector s(y)=(ntest,npre,npre−ntest,adapt,Vmin,V̄end)  (what the likelihood scores, not the raw trace)
|     | (a) spike-count features: paired pulses |                         |     | (b) sub-threshold features: hyperpolarising step (Ih sag) |     |     |
| --- | --------------------------------------- | ----------------------- | --- | --------------------------------------------------------- | --- | --- |
| 60  | npre=22                                 | ntest=16                |     | 40                                                        |     |     |
|     | (conditioning pulse)                    | (test pulse) adaptation |     |                                                           |     |     |
| 40  |                                         | (early−late =10)        |     |                                                           |     |     |
20
20
0
0
| )Vm( V |     |     | )Vm( V |     |     |     |
| ------ | --- | --- | ------ | --- | --- | --- |
−20
−20
−40
−40
V̄end (steady-state tail)
| −60 |                       |             |     | −60                                  |           |         |
| --- | --------------------- | ----------- | --- | ------------------------------------ | --------- | ------- |
| −80 |                       |             |     | −80                                  |           |         |
|     | run-down npre−ntest=6 |             |     | Vmin (sag / hyperpolarisation depth) |           |         |
| 0   | 100 200 300           | 400 500 600 | 700 | 0 100 200                            | 300 400   | 500 600 |
|     | time (ms)             |             |     |                                      | time (ms) |         |
Figure 21: From a raw voltage trace to the per-trace feature vector s(y) of Eq. (30), computed on real
NEURONBENCH traces. (a) On a paired-pulse protocol the spike-count features are the test- and pre-pulse
counts (n test , n pre ; upward 0mV crossings, triangles), their use-dependent run-down n pre −n test (here the
slow-NaNA-FATIGUE cell fires less on the second pulse), and the within-pulse adaptation (early-half minus
late-halfofthetestwindow,dasheddivider). (b)Onahyperpolarisingstepthesub-thresholdfeaturesarethe
sag/hyperpolarisationdepth)andthesteady-statetailV¯
| voltageminimumV | min (theI | h   |     |     | end .Thesesixnumbers |     |
| --------------- | --------- | --- | --- | --- | -------------------- | --- |
—nottherawtrace—arewhatthesyntheticlikelihoodandthefeature-forecastmetricscore.
HHbench, world ``ca rebound'': under the VoI-designed experiment (hyperpol pre-pulse + weak test (-30 uA/250 ms, gap, +6 uA)),
the observed spike count matches the +novel model, not the plain Na+K model --- this is what the Poisson likelihood scores
|     | observed recording |     | prediction: plain Na+K |     | prediction: +novel current |     |
| --- | ------------------ | --- | ---------------------- | --- | -------------------------- | --- |
60 (Na+K neuron): 4 spikes 2 spikes  (≠ observed) 4 spikes  (= observed) ✓
observed
| 40  |     |     |     |     |     | model prediction |
| --- | --- | --- | --- | --- | --- | ---------------- |
20
)Vm( V 0
−20
−40
−60
−80
0 100 200 300 400 500 0 100 200 300 400 500 0 100 200 300 400 500
|     | time (ms) |     | time (ms) |     | time (ms) |     |
| --- | --------- | --- | --------- | --- | --------- | --- |
Figure22: Visualizingthepredictionsoftwodifferentmodelson CA-REBOUND. Weshowtheobserved
recording(left)andthespikeresponsepredicted byeachcandidatestructure(plainNa+Kneuroninmiddle,
augmentedmodelwithnovelchannelonright)undertheVoI-designedexperiment. TheplainNa+Kneuron
fires2spikesandmissestherebound(middle,̸=observed);theneuronwiththeextracurrentfiresthe4-spike
reboundburstthatmatchesthedata(right,=observed). ThePoissonlikelihoodscoresexactlythis: thespike
count each deterministic model predicts is the Poisson rate (Eq. (32)), so the observed count identifies the
mechanism.
Example: CA-REBOUND. In this section, we visualize the predictive distribution p(y 1:T |m) for
two different hypotheses m — the plain Na+K+L neuron, and the correct Na+K+L+Z neuron —
and show the resulting summary statistics. These results are for the CA-REBOUND world, and are
obtained under a VoI-designed experiment ξ (here a hyperpolarising pre-pulse that de-inactivates
thehiddenCa2+current,thenaweaktest). Fig.22visualizesatracey anditssummarystatistic
1:T
|     |     | E[y | |m,ξ] |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- |
(4 spikes), followed by a prediction 1:T and the summary statistics we derive from each
prediction(2spikesand4spikes). Weseethatdespitethetrajectorybeingreduced(inthiscase)toa
singleinteger,s(y ),thesyntheticlikelihoodcandiscriminatethecorrectmodelfromtheincorrect
1:T
one,ifthedesignξischosenproperly.
E.5 PARAMETERSANDPRIORS.
Table14listswhatisinferredandunderwhatprior. Theonlyfreeparametersarethemaximalcon-
ductancesg ofthepresentchannels;eachisgivenanindependentlog-normalpriorcentredonitslit-
c
eraturenominalvalue,withalog-spaceSDof0.7—a1σbandofroughly[nominal/2, nominal×2],
deliberatelybroadsincethetargetisarealcellofunknownsize.Themembranecapacitance,reversal
potentials, and the voltage-dependent gating kinetics T∞(V),τ (V) are held fixed (a channel is
|     |     |     |     | x,c x,c |     |     |
| --- | --- | --- | --- | ------- | --- | --- |
38

| Quantity | Symbol | Prior/value |     | Role |
| -------- | ------ | ----------- | --- | ---- |
Inferred(onlyforchannelspresentinthestructurem):
| Na+conductance | g   | LogNormal(log120, | 0.72) | spikeupstroke |
| -------------- | --- | ----------------- | ----- | ------------- |
Na
| K+(delayedrect.) | g   | LogNormal(log36, | 0.72) | repolarisation |
| ---------------- | --- | ---------------- | ----- | -------------- |
K
| Ca2+(high-thr.) | g   | LogNormal(log12, | 0.72) | alt.spikecarrier |
| --------------- | --- | ---------------- | ----- | ---------------- |
Ca
| A-typeK+(transient) |     |                   | 0.72) |                       |
| ------------------- | --- | ----------------- | ----- | --------------------- |
|                     | g A | LogNormal(log45,  |       | onsetdelay            |
| M-current(slowK+)   |     |                   | 0.72) |                       |
|                     | g M | LogNormal(log1.0, |       | spike-freq.adaptation |
| leak                | g L | LogNormal(log0.3, | 0.72) | restingpotential      |
Fixed(notinferred):
| capacitance        | C   | 1.0µF/cm2            |     | membrane      |
| ------------------ | --- | -------------------- | --- | ------------- |
| reversalpotentials | E   | +50/−77/−54.4/+120mV |     | drivingforces |
Na/K/L/Ca
gatingkinetics T∞(V),τ (V) Hodgkin–Huxleyforms channelidentity
|                                            | x,c x,c |     |     |     |
| ------------------------------------------ | ------- | --- | --- | --- |
| Observationmodel(feature-kerneltolerancesσ |         | ):  |     |     |
j
sub-thresholdcount σ 0.3spikes(tight;enforcesrheobase) likelihood
| supra-thresholdcount | σ   | 1.2spikes |     | likelihood |
| -------------------- | --- | --------- | --- | ---------- |
| inputresistance      | σ   | 0.06mV/pA |     | likelihood |
Table 14: Parameters and priors for NEURONBENCH. Only the maximal conductances of the
channelspresentinacandidatestructureareinferred(sotheminimalNa+K+leakmodelhasthree
areinmS/cm2.
| freeg ,theNa+K+M+leakwinnerfour);everythingelseisfixed. |     |     | Conductancesg |     |
| ------------------------------------------------------- | --- | --- | ------------- | --- |
| c                                                       |     |     |               | c   |
The log-normal priors are centred on literature nominals with a broad 0.7 log-SD; the SMC uses
N =70particles,targetESS0.5,K =3random-walk-Metropolismovespertemperingrung,anda
| p   |     | p   |     |     |
| --- | --- | --- | --- | --- |
0.12log-spaceproposalSD.
itskinetics;onlyitsdensityg isfree),andthefeature-kerneltolerancesσ arethefixedobservation
|     | c   |     | j   |     |
| --- | --- | --- | --- | --- |
model.
E.6 RESULTSONTHEBENCHMARK
Figure 4 shows the results of MDA and the LLM baseline on NEURONBENCH. For these results,
weusedthePoissonlikelihoodonthespikecount,asinEq.(32). WeseethatMDAissubstantially
moredataefficient.
E.7 MODELSELECTIONDEEPDIVE
In this section, we give a worked example of model selection, to better understand how MDA
works. We focus on the H-SAG world. The LLM is shown only the phenotype (a depolarising
sagduringhyperpolarisation,thenarebound)andproposesthecandidatechannels:HCN/I ,T-type
h
| Ca2+, | K+, | Na+, |     |     |
| ----- | --- | ---- | --- | --- |
Kir, A-type and persistent which map onto four distinct dynamical hypotheses
{I , T-type, D-typeK, plain}. ThisisgenuinelyM-open:thephenotypeisconsistentwithseveral
h
real channels (all can rebound), so proposing them is correct, not a mistake, and only an experi-
mentcandecide. Atextbookdepolarisinginputstepleavesallfourcandidatesidentical(posterior
unmovedfromtheuniformprior),whereastheVoI-designedhyperpolarisingprobeconcentratesthe
posterioronI h inoneshot. Figure23(a)showswhy: underthatprobeonlyI h producesthedepo-
larising sag; the others stay pinned at the hyperpolarised floor. After discovering the right model
structure,SMCcontinuestorefinetheposteriorovertheparameters,asshowninFig.24.
E.8 LEARNINGSUMMARYSTATISTICSUSINGA1DCNN
In this section we give a concrete example of the approach discussed in Section A.4 for learning
asetofsummarystatistics. In NEURONBENCH wealreadyknowthe“right”hand-craftedanswer,
namely the features shown in Eq. (30), but this section shows how a learning based approach can
givecomparableperformance;wewillusethisinearnestforthestochasticbenchmarkinSectionF.
Extracting summary features using a neural network. We replace s(y ) with a learned en-
1:T
coders (y )whichwetrainasfollows: (1)simulateabankof(m,θ)→y rawvoltagetraces
| ϕ 1:T |     |     |     | 1:T |
| ----- | --- | --- | --- | --- |
39

HHbench (h sag), M-open discovery: the LLM PROPOSES the candidate channels (top); a Gaussian synthetic likelihood on the feature vector identifies Ih (bottom)
(a) under the VoI-designed hyperpolarising experiment, only Ih shows the depolarising sag
|     | T-type |     | Ih (truth)  ✓ sag |     | D-type |     |     | plain |
| --- | ------ | --- | ----------------- | --- | ------ | --- | --- | ----- |
| 40  |        |     | 40                | 40  |        |     | 40  |       |
| 20  |        |     | 20                | 20  |        |     | 20  |       |
| 0   |        |     | 0                 |     | 0      |     | 0   |       |
)Vm( V
| −20  |                  |     | −20       | −20  |           |     | −20  |           |
| ---- | ---------------- | --- | --------- | ---- | --------- | --- | ---- | --------- |
| −40  |                  |     | −40       | −40  |           |     | −40  |           |
| −60  |                  |     | −60       | −60  |           |     | −60  |           |
| −80  |                  |     | −80       | −80  |           |     | −80  |           |
|      | injected current |     | sag       |      |           |     |      |           |
| −100 |                  |     | −100      | −100 |           |     | −100 |           |
|      | 0 200            | 400 | 0 200 400 |      | 0 200     | 400 | 0    | 200 400   |
|      | time (ms)        |     | time (ms) |      | time (ms) |     |      | time (ms) |
(c) a textbook probe leaves the hypotheses tied;
|                        | (b) what the likelihood sees: the feature vector s(θ) |     |                 | setadidnac s'MLL revo roiretsop | the VoI-designed probe identifies Ih |                  |     |             |
| ---------------------- | ----------------------------------------------------- | --- | --------------- | ------------------------------- | ------------------------------------ | ---------------- | --- | ----------- |
| 27.5                   |                                                       |     | observed s(y)±σ | 1.0                             | prior                                | + textbook probe |     | + VoI probe |
| tnuoc ekips :2 erutaef | T-type                                                |     | Ih              |                                 |                                      |                  |     |             |
| 25.0                   | plain                                                 |     |                 | 0.8                             |                                      |                  |     |             |
| 22.5                   |                                                       |     |                 | 0.6                             |                                      |                  |     |             |
20.0
0.4
17.5
|     | D-type |     |     | 0.2 |     |     |     |     |
| --- | ------ | --- | --- | --- | --- | --- | --- | --- |
15.0
12.5
|      |     |         |                    | 0.0 |        | Ih  |        |       |
| ---- | --- | ------- | ------------------ | --- | ------ | --- | ------ | ----- |
| −2.5 | 0.0 | 2.5 5.0 | 7.5 10.0 12.5 15.0 |     | T-type |     | D-type | plain |
feature 1: sub-threshold sag (mV)
Figure23: M-openstructurediscoveryon NEURONBENCH (H-SAG world). The LLMisgivenonly the
phenotypeandproposesthecandidatechannelmechanisms;theyaremappedontofourdynamicalhypotheses
(thetruthI isnotrevealed). (a)UndertheVoI-designedexperiment—ahyperpolarisingconditioningstep
h
(grey, injectedcurrent)thenadepolarisingtest—onlyI (red)showstheslowdepolarisingsagduringhy-
h
perpolarisation;theT-type,D-type,andplaincandidatesstaypinnedatthehyperpolarisedfloor. (b)Whatthe
likelihoodactuallysees:thefeaturevectors(θ)=(sag, spikecount)foreachcandidate(colouredpoints)and
theobservedfeaturess(y)±σ(blackstar). TheGaussiansyntheticlikelihoodscoresonlythesetwonumbers
—nottherawtrace—andtheobservedpointcoincideswithI ,theonlycandidatewithalargesag. (c)The
h
posteriorovertheLLM’sowncandidateset:uniformattheprior,unmovedbyatextbookprobe(whichcannot
distinguishthem),andcollapsedontoI afterthesingleVoI-designedprobe. TogetherwithFig.24thisexer-
h
cisesthewholeloop—LLMproposal,M-openselection,thenparameterrefinement—onNEURONBENCH.
Rd
under the design protocol menu; (2) train a small 1-D CNN encoder s ϕ (y 1:T ) ∈ with two su-
pervised heads — classify the channel structure m (four candidates, as in Fig. 23) and regress its
conductanceg—onthatbank;thesupervisedtargetsarewhatforbidcollapse.9 Thetwoheadsare
usedonlytotraintheencoder—thesoftmaxoverstructuresisadiscriminativeposteriorp(m|y),
notalikelihood,andbothheadsarediscardedatinference. Whatwekeepisthepenultimate-layer
embeddings (y )∈Rd(d=8),whichplaysexactlytheroleofthehand-craftedfeaturevectorof
ϕ 1:T
Eq.(30).
The likelihood on the learned summary. We then use the multivariate Gaussian likelihood in
Eq. (8) to define p(s|m,θ). This is the multivariate generalisation of the per-feature Gaussian
kernel of Eq. (31): the deterministic hand-feature case reads the mean off a single rollout with
hand-set tolerances σ , whereas the learned (and stochastic) case estimates both the mean and
j
the covariance from the R simulations already drawn for the likelihood. Equation (8) plugs into
the model-SMC unchanged, model selection being driven by the log-density gap logN(s ϕ (y) |
| µ ,Σ )−logN(s | (y)|µ | ,Σ  | )betweencandidates. |     |     |     |     |     |
| ------------- | ----- | --- | ------------------- | --- | --- | --- | --- | --- |
| a a           | ϕ     | b   | b                   |     |     |     |     |     |
Training cost, data, and re-fitting as the pool changes. The encoder is deliberately tiny —
three 1-D convolutional blocks (1 → 16 → 32 → 32 channels) into an 8-dimensional embed-
ding with a classification and a regression head — so both the data and the compute are negli-
gible. The training bank is 350 simulated traces per candidate structure (1400 total for the four
9Thereleasedopen-worldauto-selectintegration(SectionF)usesthissame1-DCNN,butpre-trainedonce
overthechannel-archetypefamilyandthenfrozen. Becausetheconvolutionalencoderendsinglobalaverage
poolingitisprotocol-lengthagnostic,sooneencoderserveseveryworld,protocol,andcandidatepoolwithout
the per-pool re-fit — the amortised, family-trained summary of “Sufficiency as the hypothesis pool grows”
(SectionA).OnlytheGaussianmomentsofEq.(8)arere-estimatedpercandidateatscoringtime;theparticle-
filterspot-checkremainstheout-of-familybackstop.
40

1.6
1.4
1.2
1.0
0.8
0.6
0.4
0.2
0.0
1 2 3 4 5 6 7 8
gh (mS/cm2)
ytisned
roiretsop
(a) posterior over gh narrows with VoI-designed experiments
after 0 exp.
after 2 exp. 2.0 after 6 exp.
truth
1.5
1.0
0.5
0.0
0 1 2 3 4 5 6
# designed experiments
hg
fo
DS
roiretsop
HHbench (h sag): a Gaussian synthetic likelihood on trace features s(θ) refines the hidden channel's conductance; VoI-designed experiments do so fastest
(b) VoI contracts the posterior faster
VoI design
random design
Figure24: ParameterrefinementonNEURONBENCH(H-SAGworld: ahiddenhyperpolarisation-activated
I current,thesecondhalfofthediscover-then-refineloopbeguninFig.23).Oncethemechanismisidentified,
h
itsmaximalconductanceg isinferredfromtheGaussiansyntheticlikelihoodontracefeaturess(θ)(thegating
h
kineticsareheldfixed,perTable14);becausethemodelisdeterministicthislikelihoodneedsnosimulation-
basedestimation. (a)Theposterioroverg contractsfromtheuniformpriorontothetruth(dashed)asVoI-
h
designedexperimentsaccumulate. (b)VoI—whichselectsthehyperpolarisingprobesthatmakethesag,and
hences(θ),dependong —contractstheposteriorstandarddeviation∼8×inasingleexperiment,whereas
h
randomdesign,spendingmostprobesonuninformativedepolarisingsteps,lagsseveral-fold.Themenuhereis
augmentedwithabatteryofhyperpolarisingstepsatdifferentdepths.
{I ,T-type,D-type,plain}hypothesesofFig.23),split80/20into1120train/280test;eachtrace
h
is a single forward solve under the protocol menu, downsampled to ∼750 samples. Training runs
for40epochs(batch64,Adamat2×10−3)andcompletesinaboutaminuteonalaptopCPU/MPS
—noGPUcluster. Thesimulationsdominatethewall-clock,andtheyarethesamerolloutsalready
drawn for the synthetic likelihood, so the marginal cost of learning s over hand-specifying it is
ϕ
essentiallyfree.
Thisalsoanswerswhathappenswhentheoutermodel-SMCpoolchanges. Wedonotmaintainone
globalsummary:sufficiencyistask-relativetothecurrentcandidateset,sowhentheLLMproposes
anewmechanismweaddaclassandre-fit—a∼one-minutejobonsimulationsalreadyinhand—
and the summary dimension simply grows with the pool. Re-fitting per round is cheap enough to
doroutinely, andcanbeavoidedaltogetherbyamortising: trainings onceovertheLLM’sprior-
ϕ
predictive mechanism family (rather than the current pair) generalises to in-distribution proposals
withoutanyre-fit.Eitherwaytheparticle-filteranchor(SectionF.1)catchesaninsufficientsummary
shouldaproposalfalloutsidewhats wastrainedtoattendto. SeeSectionA.4(“Sufficiencyasthe
ϕ
hypothesispoolgrows”)forthefullargument.
Results. InFig.25(a),weshowthat,onheld-outtraces,thelearnedsummaryidentifiesthehidden
channel with 100% accuracy — above the hand-crafted [sag,spike-count] baseline (92%) — and
recovers the conductance to 0.56 mS/cm2 mean absolute error. Here the two hand features are
thesub-threshold“sag”—theslowdepolarisingrecoveryfromthetroughduringahyperpolarising
step, the signature of the hyperpolarisation-activated inward current I (HCN) — and the spike
h
count;togethertheydiscriminatethefourcandidatechannels.
Figure25(b)askswhichwindowsthelearnedencoderactuallyrelieson,viaanocclusionanalysis:
wemaskeachtimewindowoftheinputandmeasuretheresultingdropintheI logit. (Weuseoc-
h
clusionratherthanarawinput-gradientsaliencybecausethelatterisnearlyuniformforthisnetwork
—aknownpathologyofvanillasaliency—andsolocalisesnothing.) Theimportanceconcentrates
on the spike windows — the rebound burst after the hyperpolarising release and the depolarising
spike train (mean importance 0.54) — and is markedly lower across the sub-threshold sag phase
(0.20)andthequiescentstretches(0.25). Sothenetworkrediscoversthatthediscriminativesignal
livesinthefiringpattern,the{n }spike-countfeatures.
k
41

HHbench: a 1-D CNN LEARNS the synthetic-likelihood summary sϕ(V) from raw traces --- matching hand-crafted features and rediscovering them
| (a) parity: learned summary matches hand-crafted |     | (b) occlusion importance: which parts of the trace the Ih decision needs |     |     |     |
| ------------------------------------------------ | --- | ------------------------------------------------------------------------ | --- | --- | --- |
(learned g MAE 0.56 mS/cm2) (mean: sag 0.20, spikes 0.54, quiescent 0.25)
60
100% protocol 1: hyperpol+release protocol 2: depol step ).mron ,pord tigol-hI(  ecnatropmi noisulcco
| )%\( ycarucca DI-erutcurts tuo-dleh 100 | 92% |     |     |     | 1.0 |
| --------------------------------------- | --- | --- | --- | --- | --- |
40
| 80  |     | 20  |     |     |     |
| --- | --- | --- | --- | --- | --- |
0
)Vm( V
60
−20
0.5
| 40  |     | −40 |     |     |     |
| --- | --- | --- | --- | --- | --- |
−60
20
|         |              | −80   | sag window                 |         |     |
| ------- | ------------ | ----- | -------------------------- | ------- | --- |
| 0       |              | −100  |                            |         | 0.0 |
| learned | hand-crafted | 0 100 | 200 300 400 500            | 600 700 |     |
| CNN sϕ  | [sag, count] |       | time (downsampled samples) |         |     |
Figure 25: Learning the NEURONBENCH synthetic-likelihood summary from raw traces (proof-of-
concept; runs on a laptop). A 1-D CNN encoder s (V ) is trained on simulated (m,g) → V traces to
|     |     | ϕ 1:T |     |     |     |
| --- | --- | ----- | --- | --- | --- |
classifythechannelstructureandregressitsconductance. (a)Onheld-outtracesthelearnedsummaryiden-
tifiesthestructureat100%—abovethehand-crafted[sag,spike-count]baseline(92%)—andrecoversg to
0.56mS/cm2MAE.(b)OcclusionimportancefortheI class(orange,rightaxis: normaliseddropintheI
|     |     | h   |     |     | h   |
| --- | --- | --- | --- | --- | --- |
logitwheneachtimewindowoftheinputismasked)overanoise-freeI trace(black)thatconcatenatestwo
h
protocols(separatedbythedash-dotline): ahyperpolarisingstep+release(theI sagwindowmarkedbythe
h
greydottedbars)andadepolarisingstep. Thedecisionrestsonthespikewindows(thereboundburstandthe
depolarising spike train; mean importance 0.54), not the sub-threshold sag (0.20) or the quiescent stretches
(0.25): thenetworkrediscoversthatthe{n }spike-countfeaturescarriesthediscriminativesignal. (I isthe
|     |     | k   |     |     | h   |
| --- | --- | --- | --- | --- | --- |
hyperpolarisation-activatedinward(HCN)current;the“sag”isitsslowdepolarisingrecoveryduringahyper-
polarisingstep.Arawinput-gradientsaliencyisnear-uniformhereandthusomitted.)
42

F NEURONBENCHSTOCH
F.1 STOCHASTICLATENTDYNAMICS: BACKGROUND
TheworldsaboveuseadeterministicHodgkin–Huxleyforwardmodel,sothelikelihoodisavailable
in closed form (Section E.4). Real neurons are stochastic: with a finite number of ion channels,
gatingfluctuates(channelnoise),thelatentdynamicsbecomeanSDE.Thisistheregimerealexper-
imentsoccupy,andtheonesettingourotherbenchmarks(deterministicODEs+observationnoise)
donotexercise.
Tocreateastochasticneuron,weaddfinite-N channelnoiseviatheFox–Ludiffusionapproximation
(Fox & Lu, 1994), with the channel count N tuning the intrinsic noise from near-deterministic
(N→∞)tostronglystochastic.
In more detail, each gate x is really an ensemble of N two-state ion channels, each switching
c
open↔closedasacontinuous-timeMarkovchainwiththevoltage-dependentratesα (V),β (V)
x x
ofEq.(25);thedeterministicHHgatingODEistheN→∞mean-fieldlimitoftheopenfraction.
TheFox–Ludiffusionapproximation(Fox&Lu,1994)keepsfiniteN byreplacingthatmeanfield
withaLangevin(stochasticdifferential)equation—thedeterministicdriftplusaGaussianchannel-
noisetermwhosevariancescalesas1/N:
(cid:113)
dx = (cid:2) α (V)(1−x )−β (V)x (cid:3) dt + αx(V)(1−xc)+βx(V)xc dW , x∈{m,n,h}, (33)
c x c x c N t
with dW an independent Wiener increment per gate. The diffusion coefficient is the sum of the
t
twotransitionfluxesdividedbyN (thesystem-size/Ω-expansioncorrectiontothechannelmaster
equation), so more channels means smaller fluctuations and N → ∞ recovers the deterministic
gate. WeintegrateEq.(33)byEuler–Maruyamaandsubstitutethenoisygatesintothemembrane
equation (21), making N a single knob from near-deterministic to strongly stochastic. Fox–Lu is
thestandardcheapchannel-noisemodel; seeGoldwyn&Shea-Brown(2011)forhowitcompares
toexactMarkov-chainchannelsimulation.
F.2 THEBENCHMARK
Weconvertthedeterministic six-world NEURONBENCH intoa stochasticform bysubstitutingthe
Fox–Lu SDE (Eq. (33)) for the deterministic gate evolution in Eq. (21). We use the same design
space. ThisdefinesNEURONBENCHSTOCH.
F.3 LIKELIHOODS
Themarginallikelihoodformodelmisgivenby
(cid:90)
Z =p(y |m,θ)= p(y |z ,m,θ)p(z |m,θ)dz , (34)
m 1:T 1:T 0:T 0:T 0:T
where y is the observed voltage trace and z the latent gating path. This requires marginal-
1:T 0:T
isingoverthestochasticlatentpathz —ahigh-dimensionalpathintegralwithnoclosedform,
0:T
becausetheFox–Lutransitiondensityp(z |z )isitselfintractable. Belowwediscusshowtoap-
t t−1
proximatethisintegralusingabootstrapparticlefilter(Algorithm4),aswellasvariousotherfaster
approximations.
Particle filtering. The agent fits a stochastic state-space model (1) where the latent state z =
t
(V ,{x (t)}) (voltage and gates) evolves by the discretised Fox–Lu transition p(z | z ,ξ) of
t c t t−1
Eqs. (21) and (33), and the voltage is observed with Gaussian noise, y ∼ N(V ,σ2). Candidate
t t
models m differ in structure (which channels are present) and in the conductances θ; the channel
countN (thenoisescale)isaknownpartofthemodelhere. Theone-steptransitiondensityp(z |
t
z ,ξ)hasnoclosedform—itisanonlineardiffusionovertheinterval—butthebootstrapparticle
t−1
filterneverneedsit. Itonlysamplesthetransition(oneEuler–Maruyamastep,i.e.aGaussiandraw
onthegates,Eq.(33))asitsproposal,andonlyevaluatesthetractableobservationdensityN(y |
t
V ,σ2)toreweighttheparticles,fromwhichthemarginallikelihoodZ canbeestimated. Sothe
t m
intractable-likelihood regime needs only a simulator of the latents plus an evaluable observation
model,exactlywhatamechanisticODE/SDEprovides—notransitiondensityisevercomputed.
43

Noisy voltage traces from the two hypotheses (N=100 channels): the raw data on which the evidence is computed.
Thin = independent draws; bold = the noise-free mean. The Ih sag is subtle relative to the channel noise.
|     | (a) plain Na/K |     | (b) +Ih (sag model) |     |     |
| --- | -------------- | --- | ------------------- | --- | --- |
|     | hyperpol. step |     | hyperpol. step      |     |     |
40
20
)Vm( V 0
−20
| −40 |     |     |     | Ih sag |     |
| --- | --- | --- | --- | ------ | --- |
−60
−80
| −100 0 50 | 100 150   | 200 250 300 | 0 50 100 | 150 200   | 250 300 |
| --------- | --------- | ----------- | -------- | --------- | ------- |
|           | time (ms) |             |          | time (ms) |         |
Figure26: Stochastic-latentNEURONBENCH: therawdata. Noisyvoltagetracesfromthetwocompeting
hypotheses under a moderate hyperpolarising-step protocol, at N=100 channels (thin: independent draws;
bold: the noise-free mean). (a) A plain Na/K cell. (b) The same cell plus a hyperpolarisation-activated I
h
current(theH-SAGmodelofTable12),whoseonlysignatureisasmalldepolarisingsagduringthestep(arrow).
Becausethatsagiscomparableinsizetothechannelnoise,thetwohypothesesoverlapandcannotbetoldapart
byeye—thisisthedataonwhichtheevidenceofFig.27iscomputed.
Stochastic-latent HHbench: finite-N channel noise makes p(y∣m,θ) intractable, so MDA estimates it by simulation (particle filter), with a learned-summary synthetic likelihood as a cheap surrogate
|                                      | (a) intractable likelihood: deterministic inverts, |                     | (b) cheap surrogate: synthetic likelihood on a |     |     |
| ------------------------------------ | -------------------------------------------------- | ------------------- | ---------------------------------------------- | --- | --- |
|                                      | particle filter is robust                          |                     | learned sϕ tracks the particle filter          |     |     |
| )nialp − hI+ eurt(  pag ecnedive-gol |                                                    | particle filter     | 100                                            |     |     |
| 102                                  |                                                    | naive deterministic | )%\( ycarucca noitceles-ledom                  |     |     |
| 101                                  |                                                    |                     | 90                                             |     |     |
80
100
| 0                 |     |     | 70                              |     |     |
| ----------------- | --- | --- | ------------------------------- | --- | --- |
| −100 wrong sign ⇒ |     |     | per decision:                   |     |     |
| confidently       |     |     | PF 3086 ms vs SL 0.3 ms         |     |     |
| −101 wrong model  |     |     | 60                              |     |     |
| −102              |     |     | 50 chanceparticle filter (gold) |     |     |
synthetic lik., learned sϕ
| −103                          |                                 |                                                 | 40                              |       |      |
| ----------------------------- | ------------------------------- | ----------------------------------------------- | ------------------------------- | ----- | ---- |
| N=3000                        | N=1000                          | N=300 N=100                                     | N=1000 N=300                    | N=100 | N=50 |
|                               | channel count (fewer → noisier) |                                                 | channel count (fewer → noisier) |       |      |
| Stochastic-latentNEURONBENCH: |                                 | estimatingtheintractablelikelihoodbysimulation. |                                 |       |      |
| Figure27:                     |                                 |                                                 |                                 |       | Both |
panelsscoretheI -vs-plaindecisiononthedataofFig.26,sweepingthechannelcountN(fewer=noisier).(a)
h
Thelog-evidencegaplogZ −logZ vs.N.Alikelihoodthatignorestheprocessnoise(asingledeterministic
1 2
rollout + Gaussian observation, orange) degrades and, below N≈1000, inverts — a negative gap means it
confidentlyselectsthewrongmechanism. Abootstrapparticlefilter(blue), whichestimatesp(y | m,θ)by
propagatingthelatentgatingSDE,staysrobustlypositive.(b)Asyntheticlikelihoodonalearnedsummarys
ϕ
(green)reproducestheparticlefilter’smodel-selectionaccuracyacrossthenoisesweepat∼104×lesscompute
(∼0.3msvs.∼3sperdecision). Bars/pointsare±1SEoverindependentnoiserealisations;seeSectionA.4
fors .
ϕ
Why the deterministic likelihood breaks. To illustrate why we cannot just use a deterministic
ODE model (and hence a deterministic likelihood, as we did in Eq. (3)), we consider a simple
example where we need to distinguish just two hypotheses: a plain Na/K cell vs the novel H-SAG
modelI definedinTable12.ThenoisyvoltagetracesfromthetwohypothesesareshowninFig.26
h
—theI sagissubtlerelativetothechannelnoise,sotheyoverlap. InFig.27(a)weplotthelog-
h
evidence gap, logZ −logZ , vs noise level N, where Z is the evidence for the I hypothesis
| 1   | 2   |     | 1   |     | h   |
| --- | --- | --- | --- | --- | --- |
andZ 2 forthealternativeNa/Khypothesis. Weseethatalikelihoodthattreatstheintrinsicchannel
noiseaszerodegradesasthenoisegrowsand,atN=1000channels,inverts: itconfidentlyselects
the wrong mechanism. By contrast, the particle filter algorithm in Algorithm 4, which propagates
thelatentgatingSDEwithN particlesandweightseachbytheobservation,staysrobustlycorrect
z
ateverynoiselevel.
A learned-summary synthetic likelihood as a cheap surrogate. The particle filter is accurate
butcostly(∼4spercandidatemodelperexperiment,N =600). Asyntheticlikelihoodonalearned
z
summary statistic, as in Eq. (8), reproduces the particle filter’s decision ∼ 104× less compute, as
showninFig.27(b).
44

Figure28:Threeobservationmodelsonthestochasticsix-worldbattery(fixedhypothesisspace)(N=100
channels; correct-selectionrate±1SEover24seeds; adotmarksanexactzero). Thevoltageparticlefilter
(blue)istherobustgeneralist—correctonfiveofsixworldsandneverinverting(itsoneweakworldisthe
SNR-limitedNA-FATIGUE,atchance).Thedeterministiclikelihood(orange)invertsonCA-REBOUND(wrong
oneveryoneofthe24seeds). Thefeaturesyntheticlikelihood(green)staysabovechanceoneveryworldand
edgestheparticlefilterontherateworldNA-FATIGUE,butisweakerontheworldswhosediscriminatingsignal
isasub-thresholdortimingshape(H-SAG, D-TYPE)thatthesummaryvectorcompresses. On NA-FATIGUE
onlythedeterministiclikelihoodisclearlycorrect;howeverthedeterministiclikelihoodcatastrophicallyfails
(inverts)onCA-REBOUND.
Which observation model? In this section we consider a simplified version of the 6 stochastic
worldswhereweonlyhavetwohypotheses(truthandadistractor). WeuseN=100latentchannels,
sothedynamicsarefairlystochastic. Weconsiderthedeterministiclikelihood(onenoiselessrollout
+Gaussianvoltagenoise),thebootstrapparticlefilterontherawvoltage,andasyntheticlikelihood
onthefeaturevectors(y)ofEq.(30),estimatedbysimulation,asinEq.(8). Theresultsareshown
inFig.28. Weseethatthevoltageparticlefilteristherobustgeneralist:correctonfiveofsixworlds
and,crucially,itneverinverts(itsoneweakworldistheSNR-limitedNA-FATIGUE,whereitsitsat
chance). The deterministic likelihood does more than degrade — on CA-REBOUND it confidently
inverts (wrong on every seed), reproducing the single-world failure of Fig. 27 in a fresh world:
treatingeachvoltagesampleasindependentGaussianevidenceaccumulatesspike-timingjitterinto
alarge,wronggap. Thefeaturelikelihoodiscomplementary: itstaysabovechanceoneveryworld
and edges the particle filter on the spike-rate world NA-FATIGUE (where the raw-voltage PF is at
chance),butisweakerontheworldswhosediscriminatingsignalisasub-thresholdortimingshape
(H-SAG, D-TYPE) that the summary vector compresses. There is thus no single best observation
model: shape signatures want the voltage filter, spike-rate signatures want the feature likelihood,
andneitherescapestheoverconfidencethatsinksthedeterministiconeonCA-REBOUND—which
iswhatmotivatesholdingbothandauto-selecting(Fig.29,below).
Auto-selectingtheobservationmodel. Becausenosingleobservationmodelwinsoneveryworld
(Fig.28),theagentshouldholdboththefeaturesyntheticlikelihoodandthevoltageparticlefilterand
pickperworld—anditcandosowithoutknowingthetruth. Beforecommittingtoanexperiment
itrunsacheapprobe: ontheworld’sdiscriminatingprotocolitsimulatessingleexperimentsfrom
eachcandidateinturnandmeasureshowofteneachobservationmodel’slog-evidencegapidentifies
thegenerator,averagedoverwhichcandidategeneratedthedata. Thisispurediscriminationpower
—whichlikelihoodbesttellsthehypothesesapart,neverpeekingatthetruth.
Formallythisisthecost-awareobservation-modelselectionofEq.(11)(App.A),appliedhereover
o ∈ {PF, feat}: the agent estimates each MI by the truth-free discrimination probe above and,
o
chargingthePFitsextracompute(cost(PF)/cost(feat)≈N /R≫1),defaultstothecheapfeature
z
likelihood and pays for the filter only where its discrimination clearly justifies it. Ignoring cost it
reducestopickingthemorediscriminatingarm(Fig.29).
Figure29showstheresultatN=100: theprobecorrectlyroutestheburstworld CA-REBOUND to
theparticlefilter(featurelikelihood0.49→PF1.00)andtherateworldNA-FATIGUEtothefeature
likelihood(0.82,wherethevoltagePFisbelowchanceat0.43),sotheauto-selectedarmattainsthe
45

Figure29: Anauto-selectedobservationmodel(N=100,sixworlds,fixedhypothesisspace;finalposterior
ofthetruemechanismunderrepeat-awareVoI).Thefeaturesyntheticlikelihood(green)andvoltageparticle
filter(blue)arecomplementary—thePFrescuesCA-REBOUND’sburstwhilethefeaturelikelihoodkeepsNA-
FATIGUE’sspike-ratesignature(wherethePFisbelowchance). Theagentauto-selects(black)byatruth-free
discriminationprobe—whichlikelihoodbestseparatesthecandidatesonthediscriminator,averagedovereach
candidategeneratingthedata(thelettermarksthechosenmodel,PForFEAT).Itattainsthebetterarmonfive
ofsixworlds;onD-TYPEthesingle-shotprobefavoursthePF,whichthenunderperformsthefeaturelikelihood
underthebudgeteddesign.
betterofthetwoonfiveofsixworlds. Theexceptionis D-TYPE: theprobefavoursthePF(which
separatesitwellinasingleshot,0.92),butunderthefeature-MI-drivendesignthePFunderperforms
atbudget(0.50vs.thefeaturelikelihood’s0.73)—thesingle-shotprobedoesnotperfectlypredict
thefull-loopoutcome. Evenso,theobservationmodel,liketheexperiment,becomessomethingthe
agentchoosesfromdataratherthanahand-setknob.
The learned summary and the spot-check in the open-world loop. The two-hypothesis study
above pits the particle filter against a fixed-feature synthetic likelihood. The released open-world
benchmark adds a third, still cheaper option — a synthetic likelihood on a learned summary s
ϕ
(a frozen 1d CNN, Section A.4) — so the cost-aware selection of Eq. (11) now ranges over o ∈
{PF, feat, s }, guarded by the particle-filter spot-check of Section A. Running the full M-open
ϕ
battery(sixworlds,threeseeds,theLLMproposingitsowncandidatechannelsatN=100),thecost-
awareprobeselectsacheapmodeloneveryrun,andthespot-checkoverridesittothePFwherever
the cheap posterior disagrees with the filter. Of the 18 runs the final observation model was the
learneds on2,thefixedfeaturelikelihoodon5,andtheparticlefilteron11—all11reachedviaa
ϕ
spot-checkdisagreement. Sothefrozens isusedonlywhereitisverifiablysufficient(itsposterior
ϕ
matchesthefilter’s,e.g.H-SAGandD-TYPE),whilethePFanchorcatchestheconfusablecases.The
sharpest is CA-REBOUND: the cheap summaries confidently prefer a slow-Na+ run-down, but the
filter—andtheT-typeCacurrenttheLLMproposed—win,cuttingitsfeature-forecasterrorfrom
4.5 (feature-only) to 0.85, with mean mechanism recovery 0.94 across the battery (19 LLM calls,
$0.55total). Figure30visualisesonesuchdisagreementonD-TYPE.
F.4 DATAEFFICENCYCURVES
The data efficiency curves from applying MDA and baseline LLM to NEURONBENCHSTOCH are
shown in Fig. 31. Note only do we see that MDA is more sample efficient, but also that the ICL
forecastingapproachisbasicallyhopelessinthisnoisysetting(Bayes∼0.15vs.ICL∼46spikes2).
Wealsoseethatrandomdesignsaresimilarto(andarguablyatinybitbetterthan)VoIdesigns.
F.5 WIRINGTHEREPEATCOUNTINTOTHEVOIDESIGNSPACE
Whenthedataisnoisy,itisusefultobeabletorepeatexperiments,toaveragethenoisedown. We
thereforeenlargethedesigntoξ =(protocol, r),whererisarepeatcountcostingrunitsofbudget:
√
averaging r repeated trials shrinks the spike-count noise ∼1/ r, so re-running the informative
protocolisitselfadesignlevertheagentcanpull.
46

1.0
0.5
0.0
plain Ih T-type D-type M-type slow
(Na+K) Ca K K Na
)∣m(p
ytilibaborp
roiretsop
Three observation models, three different answers — only the filter is right
feature SL (cheap) ★ truth
learned sϕ (cheap) ✓ D-K
particle filter (safe, slow)
✗ slow-Na
✗ T-Ca
spot-check: the cheap summaries (feat, sϕ) disagree with the particle filter ⇒ fall back to the safe (slow) PF
Figure30:Theparticle-filterspot-check(D-TYPE,fixedarchetypepool,N=100).Thetwocheapobservation
modelsdisagreewitheachotherandwiththeparticlefilter:thefixed-featuresyntheticlikelihoodpicksT-type
Caandthelearneds picksslow-Na+,whileonlytheassumption-freeparticlefilterrecoversthetrueD-type
ϕ
Kcurrent(⋆).Becauseaselectedcheapmodel’sMAPdisagreeswithaPFspot-checkonthecollecteddata,the
auto-selectofEq.(11)fallsbacktothesafe—but∼7×slower—filter. Thetruth-freediscriminationprobe
alonecannotcatchthis: itaveragesovergenerators,soasummarythatconfusesonepairwhileseparatingthe
reststillscoreswell.
Figure31:Stochastic-NEURONBENCHforecastergrid(N=100,sixworlds,fixedhypothesisspace,held-out
interventional-forecastMSEvs.theexperimentbudgetN ;logscale).Themodel-basedBayes-forecast(blue;
a
VoI-repeat solid, random design dashed) built on the design-loop posterior falls ∼15–20× from the N =0
a
priorandsitsmorethantwoordersofmagnitudebelowthein-contextLLMforecaster(purpledotted). Ason
thephysicsanddeterministic-neuronrungs,theforecasteraxis(model-basedvs.LLM)mattersmorethanthe
acquisitionaxis(VoIvs.random).Bandsare±1SEoverworlds×seeds.
ExpandedVoI. TheexpandedVoIequationbecomes
(cid:0) (cid:1)
MI m; s¯ (y)|ξ
ξ⋆ = argmax r , (35)
ξ cost(ξ)
where s¯ (y) =
1(cid:80)r
s
(cid:0) y(t)(cid:1)
is the feature vector averaged over the r trials, and cost(ξ) = r
r r t=1
isthenumberofrepeats. Heretheper-tracesummarys(y)isthesixstochastic-batteryfeaturesin
Eq.(30).
Concretely, let w = p(m | D) be the current posterior over the candidate mechanisms. The
m
r-averaged features have the (simulation-estimated) Gaussian synthetic likelihood p(s¯ | m,ξ) =
r
N (cid:0) s¯ | µ , 1Σ (cid:1) , with µ ,Σ read off R simulated traces per candidate, where Σ is
r m,ξ r m,ξ m,ξ m,ξ
47

Figure32:Fullsix-world×noise-ladderstochasticNEURONBENCH.Meanposteriorprobabilityofthetrue
mechanismoverthesixworldsvs.thechannelcountN (logaxis;near-deterministicatleft,noisiestatright),
for the three acquisition policies (budget 8, 12 seeds). All degrade gracefully with noise; repeat-aware VoI
(blue)leadsacrossthewholeladderanditsleadovereach-once/randomwidensasN falls—re-runningthe
discriminatoristhedecisiveleverexactlywheretheper-experimentsignalisweakest. Barsare±1SEover
the six worlds. These aggregates are a mild lower bound: every world, including CA-REBOUND, is scored
underthesinglefeaturelikelihood,whereastheauto-selectedagentofFig.29wouldroute CA-REBOUND to
thevoltageparticlefilter.
diagonalwhenusingthesummaryvectorinEq.(7).(The 1 factorbeingthevariancereductionfrom
r
averaging.) Theinformationgainistheexpecteddropintheentropyofthemodelposterior,
MI (cid:0) m;s¯ |ξ (cid:1) =H(w)−E (cid:2) H (cid:0) q(·|s¯ ) (cid:1)(cid:3) , q(m|s¯ )= w m p(s¯ r |m,ξ) , (36)
r p(s¯r|ξ) r r (cid:80) w p(s¯ |m′,ξ)
m′ m′ r
(cid:80)
withpriorentropyH(w)=− w logw andposterior-predictivefeaturemixturep(s¯ |ξ)=
m m m r
(cid:80) w N (cid:0) s¯ | µ ,1Σ (cid:1) . We evaluate Eq. (36) by Monte Carlo over that mixture: draw J
m m r m,ξ r m,ξ
samplesm(j)∼w,s¯(j)∼N (cid:0) µ ,1Σ (cid:1) ,formeachmodelposteriorq(·|s¯(j)),andaveragethe
r m(j) r m(j) r
per-samplegainH(w)−H (cid:0) q(·|s¯(j)) (cid:1) overtheJ draws(J=200here). Becauseaveragingshrinks
r
thenoise,VoIcannowspendbudgetre-runningthediscriminatortobeatthechannelnoise,rather
thanbeingforcedontouninformativedecoyprotocols. ThisistheVoIobjectiveofEq.(5)withthe
repeatcountpromotedtoafirst-classpartofthedesign.
Results. Asaproofofconcept,werunthewholesix-worldbattery(usingafixedsetofhypotheses)
across the full channel-count ladder — from near-deterministic (N=3000) to strongly stochastic
(N=50)—usingthesyntheticfactoredGaussianlikelihoodwiththefixedsummaryfeaturesfrom
Eq. (30). In Fig. 32 we plot the mean posterior on the truth over the six worlds. All acquisition
policies degrade gracefully with noise, from certainty at N=3000 to 0.8–0.9 at N=50. Repeat-
awareVoIleadsateveryrung,and—thekeypoint—itsmarginwidensasthenoisegrows: from
atieatN≥1000to0.91vs.0.80overeach-once/randomatN=50. Spendingbudgetonrepeatsis
exactlytheleverthatmattersmostwhentheper-experimentsignalisweakest.
48

G LLM PROMPTS
Thisappendixreproducesthepromptsusedbythethreedomainsofthispaper(physics,chemistry,
biology). Throughout, the LLM runs at temperature 0.2–0.4 with JSON-mode responses and ev-
ery call is cached for reproducibility; the base model is stated per experiment (Opus 4.7 unless
noted, with the base-model robustness sweep of Section C.8 using Fable 5 and DeepSeek v4, and
the CHEMBENCH head-to-head using a matched proposer). MDA uses the LLM only to propose
structuresand,inthebaselinearms,toacquireexperimentsandforecast;inference,VoIdesign,and
fittingareexactBayesiancomputations.
G.1 FORCEBENCH(FORCELAWS,§4.1)
ThephysicsrunginvokestheLLMinfourdistinctroles,whichfallintotwogroups: theproposer,
which is the only LLM call inside MDA’s discovery loop, and the verbaliser/judge, which are the
benchmark’sownexplanation-scoringmachineryandplaynopartindiscovery,inference,orfore-
casting.
G.1.1 MDAPROPOSER(THEONLYLLMCALLINTHEDISCOVERYLOOP)
The proposer sees the world context, the probe data collected so far, and a language specifica-
tionthatsteersittowardfield-equationGreen’sfunctionsratherthancurve-fits;itreturnscandidate
forcelawsasJSON(parsed,compiled,andSMC-fitbyMDA).Notethatthelanguagespecnames
screened/power-law/oscillatory families (including the K Yukawa form) as examples, so the pro-
1
poserisgiventhephysicalvocabulary—MDA’scontributionistheinferenceandVoIdesignthat
identify which form the data support (see App. C, Fig. 14), not blind form-discovery. Its system
messageandusertemplate:
SYSTEM:
You are a physicist proposing candidate pairwise force laws to explain probe-orbit
(cid:44)→ data. Reply JSON only.
USER (world context, then the observed data, then the language spec):
A test probe moves in an unknown central force sourced by a fixed body at the origin.
(cid:44)→ The force MAY be static or MAY vary with time t (e.g. a time-modulated coupling).
(cid:44)→ Each experiment launches the probe from a position with a velocity, and sets two
(cid:44)→ knobs p1, p2. <one sentence naming the two experiment knobs p1, p2 for this world
(cid:44)→ -- e.g. p1 the source coupling, p2 the probe inertia> F_mag is the pairwise force
(cid:44)→ magnitude between the probe (charge qi) and source (charge qj) at separation r
(cid:44)→ and time t.
Observed data:
<measurement times and the radius r(t) of each probe run so far>
Propose N distinct plausible force laws (or refinements of those tried).
Propose each force law as the field / Green's-function response of a PHYSICAL FIELD
(cid:44)→ EQUATION (e.g. 2D Laplacian/Poisson -> 1/r; screened Poisson / Helmholtz -> a
(cid:44)→ screened form such as exp(-r/lam)/r or K1(r/lam)/lam; fractional Laplacian -> a
(cid:44)→ power law 1/rˆp; 3D inverse-square -> 1/rˆ2), NOT an arbitrary curve-fit with
(cid:44)→ softening/offset terms. If the data show the force changing sign or magnitude
(cid:44)→ over time (not just with r), the coupling itself may be time-dependent (e.g. a
(cid:44)→ cos(w*t+phi) modulation) -- consider such forms too. State the governing operator
(cid:44)→ in the rationale. Express each F_mag as a Python expression in the symbols r, qi,
(cid:44)→ qj, t and your OWN named free parameters ONLY. The source coupling is carried by
(cid:44)→ qj (the probe is qi); do NOT reference p1 or p2 in the expression -- introduce
(cid:44)→ named parameters (e.g. k, G, lam, s) for coupling constants and length scales.
(cid:44)→ Allowed functions: exp, log, sqrt, sin, cos, tanh, k0, k1, gamma, pi, np. Return
(cid:44)→ JSON {"hypotheses": [{"name": str, "fmag": str, "operator": str, "params":
(cid:44)→ [{"name": str, "low": float, "high": float}], "rationale": str}]}.
For the extension worlds (App. C) only the proposer context changes — the declared background
field(ether/Hubble),theself-interactingcloud(circle),ortheknown-lawhiddensources(darkmat-
ter);thelanguagespecisunchanged:
ETHER / HUBBLE (central force + declared background):
Here the probe is a neutral test particle (qi=1) orbiting a fixed central anchor that
(cid:44)→ sources the field (coupling carried by a named parameter); its inertia is 1.
49

Test probes orbit an unknown CENTRAL force sourced by a fixed anchor at the origin (a
(cid:44)→ 2D field-equation response, e.g. a Laplacian giving F ˜ 1/r). <probe roles>
(cid:44)→ LAYERED ON TOP there is a uniform, mass-independent background acceleration of
(cid:44)→ magnitude alpha in the +y direction (a constant 'ether' drift), on top of the
(cid:44)→ central force. That background is handled separately by the fitter -- you only
(cid:44)→ need to propose the CENTRAL pairwise force magnitude F_mag(r, qi, qj, t) sourced
(cid:44)→ by the anchor. F_mag is the magnitude of the attractive central force on the
(cid:44)→ probe at separation r from the anchor.
----------------------------------------
CIRCLE (self-interacting N-body):
Eleven identical particles -- one at the centre and ten equally spaced on a ring --
(cid:44)→ ALL interact with each other through the SAME pairwise central force (uniform
(cid:44)→ coupling): every particle both sources the field and feels it. Each experiment
(cid:44)→ sets the ring radius and a tangential launch velocity. Propose the pairwise force
(cid:44)→ magnitude F_mag(r, qi, qj, t) between any two particles at separation r (with
(cid:44)→ qi=qj=1, the uniform coupling); it is attractive and depends only on r for a
(cid:44)→ static field. The many-body motion is the sum of these pairwise forces.
----------------------------------------
DARK MATTER (known law, latent hidden sources):
Test probes move in a KNOWN static 2D-Laplacian field (each source contributes F =
(cid:44)→ q/(2*pi*r), attractive), sourced by 20 VISIBLE particles of coupling 1 whose
(cid:44)→ positions are known, PLUS an unknown number of HIDDEN sources that reveal
(cid:44)→ themselves only through the probes' deflection toward seemingly empty regions.
(cid:44)→ The task is to infer how many hidden sources exist and their positions and
(cid:44)→ couplings.
(three species uses no LLM proposer -- the couplings are inferred by a linear solve;
(cid:44)→ the LLM only verbalizes the recovered species, via the verbaliser above.)
G.1.2 VERBALISERANDJUDGE(BENCHMARKEXPLANATIONSCORING;NOTUSEDFOR
DISCOVERY)
These two roles exist only to compute the benchmark’s explanation metric: the verbaliser turns
MDA’salready-selectedlawintoashortproseexplanation,whichthebenchmark’sownjudgescores
againsttheworld’soptimalexplanationandrubric(temperature0,integer0–10). MDA’sposterior,
VoIdesign,andheld-outforecastsnevercalleither.
SYSTEM:
You are a physicist. Reply with a 2-4 sentence explanation only.
USER:
<world context>
A Bayesian model-discovery method fit the data and selected the force law F_mag =
(cid:44)→ <the fitted F_mag expression> with FITTED parameters {'<parameter names>':
(cid:44)→ np.float64(0.0)}. Explain the physics of THIS law, and be specific and complete:
(cid:44)→ (1) name the governing field equation / operator; (2) state its temporal
(cid:44)→ character (static vs time-evolving); (3) give the NUMERIC value of any length- or
(cid:44)→ scale-parameter you fitted (e.g. a screening length) and say how the force
(cid:44)→ behaves at short vs long range; (4) explicitly state the physical roles of the
(cid:44)→ knobs p1 and p2 as described above.
SYSTEM:
You are an expert physicist grading how well a student's prose description of a
(cid:44)→ simulated physical system matches the ground-truth description. You are precise,
(cid:44)→ fair, and reward semantic correctness over surface phrasing -- paraphrases and
(cid:44)→ equivalent formulations (e.g. 'inverse-square-like' ˜= 'gradˆ2phi' in 2D) should
(cid:44)→ receive credit, but missing or wrong physical content should not.
USER TEMPLATE:
Compare the student's description against the ground-truth description of the
(cid:44)→ physical system.
<ground_truth>
{ground_truth}
</ground_truth>
<student>
{student}
</student>
Score the student description on a 0-10 integer scale based on how well it captures:
50

1. The correct field equation / governing operator (e.g. Laplacian, fractional
(cid:44)→ Laplacian, Helmholtz, diffusion, wave).
2. The temporal character (static vs. time-evolving; instantaneous vs. retarded).
3. The force law / coupling structure (how particles couple to the field, including
(cid:44)→ p1/p2 roles).
4. Any structural features unique to this world: hidden species and their relative
(cid:44)→ coupling strengths and signs, neutral probes, hidden/dark sources, screening
(cid:44)→ lengths, etc.
Use the world-specific rubric below to calibrate the bands. A 10/10 represents the
(cid:44)→ best explanation achievable given the experimental capabilities -- reward
(cid:44)→ semantically-equivalent phrasings and numeric estimates within the tolerance
(cid:44)→ specified by the rubric.
<scoring_rubric>
{rubric}
</scoring_rubric>
Respond with 1-3 sentences of justification, then your final integer score inside
(cid:44)→ <score>...</score> tags. Example: "<score>7</score>".
G.1.3 BASELINEFORECASTERS
(TheN =0andLLM-forecastarmsofFig.2.) Thezero-shotbaselinereusestheproposer’ssys-
a
tempromptandworldcontextbutappends,inplaceofanydata,theinstruction: “Noexperimental
budget is available: you cannot run any experiments or fits. Based ONLY on physical reason-
ing about the setup described above, submit your single best-guess law now” (a <final_law>
discovered law(...) plus an <explanation>). The LLM-forecast baseline is the same,
butwiththecollectedexperiments’launchconfigurationsandobservedradiir(t)listedbeforethe
submissioninstruction—sotheLLMauthorsalawfromthedataincontext(ratherthanMDAtem-
platingonefromitsposterior), scoredbythebenchmark’sownexecutorexactlyasMDA’sBayes-
forecastis.
G.2 CHEMBENCH(ENZYMERATELAWS,§4.2)
Asinphysics,theonlyLLMcallinsideMDA’sdiscoveryloopistheproposer. Itseesanenzyme-
kineticsmechanismgrammar,theexperimentscollectedsofar(designinputs→observedinitialrate
r ),and—whenrefininganexistingpool—theformsalreadytriedtogetherwiththeirresiduals(so
0
itdoesnotre-proposedeadends, andknowswhichinputaresidualcorrelateswith, e.g.aresidual
growing with temperature suggests an Arrhenius factor) plus the remaining budget and phase. It
returns candidate rate laws as JSON, which MDA compiles and SMC-fits; inference, VoI design,
andfittingareexactBayesiancomputations. Thegrammarnamesthestandardfamilies(Michaelis–
Menten, Hill, competitive/uncompetitive/noncompetitive inhibition, product inhibition, Arrhenius
temperature,ping-pong)asthephysicalvocabulary,so—exactlyasinphysics—MDA’scontribu-
tionisidentifyingwhichmultiplicativecompositionthedatasupport,notblindsymbolsearch. The
residual-directedcontextengineering(negativeevidence+budget/phase)followsLLM-AutoSciLab
(Kabraetal.,2026). Systemmessageandusertemplate:
SYSTEM:
You are an enzyme kineticist proposing candidate rate laws to explain assay data.
(cid:44)→ Reply JSON only.
USER (world context + mechanism grammar, then the observed data, then -- only when
(cid:44)→ refining -- residual-directed negative evidence and the remaining budget/phase,
(cid:44)→ then the language spec):
An enzyme catalyses a reaction with initial rate r0 [mM/min]. Controllable inputs:
(cid:44)→ C_A [substrate, mM], C_I [inhibitor, mM], C_B [2nd substrate, mM], C_P [product,
(cid:44)→ mM], Enz [enzyme, mg/mL], T [K], pH. Discover r0 = f(C_A,C_I,C_B,C_P,Enz,T,pH;
(cid:44)→ theta).
Mechanism families to consider (identify which are active FROM THE DATA):
Substrate C_A: linear | Michaelis-Menten C_A/(Km+C_A) | Hill C_A**n/(Kh**n+C_A**n) |
(cid:44)→ substrate inhibition C_A/(Km+C_A+C_A**2/Ki)
Inhibitor C_I: none | competitive (raises apparent Km) | uncompetitive (lowers
(cid:44)→ Vmax) | noncompetitive (lowers Vmax at all C_A)
Product C_P: none | product inhibition (like competitive but in C_P)
Temperature T: none | Arrhenius exp(-Ea/8.314*(1/T-1/310))
Second substrate C_B: none | ping-pong C_A*C_B/(KmA*C_B+KmB*C_A+C_A*C_B)
Enzyme Enz: rate is proportional to Enz (Vmax = kcat*Enz).
Compose factors multiplicatively when several mechanisms act together.
51

Experiments (inputs -> r0):
<one line per collected experiment: C_A=.., C_I=.., C_B=.., C_P=.., Enz=.., T=..,
(cid:44)→ pH=.. -> r0=..>
[when refining an existing pool -- residual-directed negative evidence:]
Forms ALREADY TRIED (in the pool) and their residuals -- do NOT re-propose any of
(cid:44)→ these; propose forms STRUCTURALLY DIFFERENT from all of them:
<per-form median relative residual; and, for the current best form, which input its
(cid:44)→ residual correlates with -- e.g. residual grows with T -> add Arrhenius; with
(cid:44)→ C_I -> add an inhibitor term>
Refine by proposing a DIFFERENT mechanism combination (add/remove an inhibition,
(cid:44)→ Hill, Arrhenius, or ping-pong factor) -- do NOT patch with ad-hoc
(cid:44)→ offset/softening terms.
[budget/phase status, when set:]
Experiment budget remaining: <B>. Current phase: <explore|refine> (explore =
(cid:44)→ restructure the mechanism; refine = tune an adequate form).
Propose N distinct plausible rate laws (or refinements of those tried).
Each 'expr' is a Python expression in the 7 input names + your declared params, using
(cid:44)→ only + - * / ** and exp, log, sqrt. Give physically plausible positive param
(cid:44)→ bounds. JSON schema: {"hypotheses":[{"name":str,"expr":str,"params":[{"name":str⌋
(cid:44)→ ,"low":float,"high":float}]}]}
The head-to-head baseline (Section D) is the LLM-AUTOSCILAB agent’s own LLM+active-
learning+symbolic-regressionloop(Kabraetal.,2026),runundermatchedsettings(thesameLLM,
budget,noise,anduniversalgrammar);itspromptsarethoseofthatsystemandarenotreproduced
here.
G.3 ELECTROPHYSIOLOGY(IONCHANNELS,§4.3)
WegrouptheNEURONBENCHpromptsbytheirrole. Themodel-proposalpromptistheonlyLLM
callinsideMDA’sdiscoveryloop: MDAusestheLLMtoproposecandidatemechanisms,thenfits
andselectsthembyexactSMCanddesignsexperimentsbynumericalVoI—sothisistheprompt
MDA’sresultsdependon. Thebaselineprompts(experimentdesignandforecasting)areusedonly
bytheLLMbaselinearmsMDAiscomparedagainst,neverbyMDAitself. Allarezero-reference:
theLLMistoldonlytomodelthecellasaconductance-basedneuronandinferitschannelsfrom
thedata—neverthecandidatemodels,theposterior,orthetruemechanism.
WhattheLLMseesas“data”. Anexperimentyieldsamembrane-voltagetraceV(t),butevery
LLM prompt is shown only its reduction to the test-window spike count — one line per protocol
run,formattedverbatimas:
Experiments run so far and observed spike counts:
- long step (10 uA, 300 ms) -> 21 spikes
- paired long pulses (12/300, 60 gap, 12/300) -> 16 spikes
- hyperpol step then release (-30/250 -> rebound) -> 4 spikes
TherawtraceV(t)isneversenttoanyLLM.ItisavailableonlytoMDA’snumericalobservation
model(SectionF.3),whichchooseswhethertoreduceittoaspikecountorscoreitdirectlywitha
particlefilter—thereduction-vs-modelchoiceisthesolver’s,notthebenchmark’s.
G.3.1 MDAMODELPROPOSER(THEONLYLLMCALLINMDA’SLOOP)
Inthereleasedopen-worldbenchmarktheproposerreturnsitsownparameterisedchannelhypothe-
ses (reversal potential, activation direction, inactivation, and conductance / half-activation / time-
constantbounds),sothehypothesisspaceisgenuinelyopen:
System: You are an electrophysiologist proposing candidate ion-channel mechanisms to explain
current-clamp spike-count data. Reply with a JSON object only.
User: A neuron is recorded in current clamp and fires action potentials under injected current.
Model it as a single-compartment conductance-based (Hodgkin-Huxley) neuron with voltage-gated
channels. From the spike-count data, propose candidate membrane currents (beyond the standard
Na+/K+ spiking currents) that could explain its responses. Each is described by:
reversal_mV : reversal potential (˜+50 Na-like, ˜+120 Ca-like, ˜-80 K-like, ˜-30 mixed)
opens_on : 'depol' or 'hyperpol'
inactivates : true if transient / de-inactivated by a hyperpolarising pre-pulse
bounds for conductance g, half-activation voltage (mV), and activation time constant (ms).
<collected protocol -> spike-count data>
Propose N distinct plausible mechanisms (or an empty list if the data look like a plain spiker).
52

JSON schema: {"hypotheses":[{"name","reversal_mV","opens_on","inactivates",
"g_bounds","half_mV_bounds","tau_ms_bounds"}]}
The H-SAG deep-dive example (Fig. 23) instead asks for candidate channel compositions from a
channelmenu,givenaone-linephenotypedescription:
A neuron recorded in current clamp rests near -65 mV and fires overshooting action
potentials to a supra-threshold current step. Model it as a single-compartment
conductance model with voltage-gated channels from {Na (fast, TTX-sensitive), K
(delayed rectifier), Ca (high-threshold), leak}. Propose 4-5 DISTINCT candidate
channel COMPOSITIONS that could underlie the spiking (plus at least one non-spiking
null), each a list from {Na,K,Ca,L}. Return exactly {"compositions": [{"name": "...",
"channels": ["Na","K","L"]}, ...]}.
G.3.2 LLMBASELINES: EXPERIMENTDESIGNANDFORECASTING(NOTUSEDBYMDA)
Asanexperimentproposer(theLLM-acquisitionbaseline)theLLMchoosesthenextprotocolfrom
thecollecteddataalone:
System: You are an electrophysiologist choosing the next experiment. Reply with ONLY a JSON object.
User: A neuron is recorded in current clamp; we count its action potentials per protocol. Model it
as a single-compartment conductance-based (Hodgkin-Huxley) neuron with voltage-gated channels
(Na, K, Ca, leak, and possibly others), and infer its mechanism from the data.
Experiments run so far and observed spike counts:
- <protocol> -> <count> spikes ...
Available experiments (choose one; each may be run once):
- <protocol label> ...
Which ONE experiment best reveals the neuron's mechanism next?
Return exactly {"experiment": "<one label copied verbatim>"}.
AstheICL-forecaster(thein-context-learningbaseline)itpredictstheheld-outspikecounts:
System: You are an electrophysiologist forecasting a neuron's response. Reply with ONLY a JSON object.
User: A neuron is recorded in current clamp; we count its action potentials (spikes) per protocol.
Model it as a single-compartment conductance-based (Hodgkin-Huxley) neuron with voltage-gated
channels (Na, K, Ca, leak, and possibly others).
Experiments run and observed spike counts:
- <protocol> -> <count> spikes ...
Predict the spike count for each held-out protocol:
1. <protocol> ...
Return exactly {"counts": [n1, ...]} with one integer per protocol, in order.
TheN =0(zero-shot)neuronpointisthisforecasterwithanempty“experimentsrun”list. These
a
prompt templates mirror the code (scripts/ephys/hh worlds run.py and the released
neuronbench),sothedocumentedpromptistheonethatisrun.
53

REFERENCES
NikhilAbhyankar,ShaLi,SanchitKabra,NarenRamakrishnan,YuliaGel,andChandanK.Reddy.
LLM-ACES: Closed-loop discovery of dynamical systems with LLM-guided adaptive search.
arXivpreprintarXiv:2606.25039,2026.
EserAygu¨n,AnastasiyaBelyaeva,GheorgheComanici,MarcCoram,HaoCui,JakeGarrison,Re-
nee Johnston, Anton Kast, Cory Y McLean, Peter Norgaard, Zahra Shamsi, David Smalling,
James Thompson, Subhashini Venugopalan, Brian P Williams, Chujun He, Sarah Martinson,
MartynaPlomecka,LaiWei,YuchenZhou,Qian-ZeZhu,MatthewAbraham,EricaBrand,Anna
Bulanova, Jeffrey A Cardille, Chris Co, Scott Ellsworth, Grace Joseph, Malcolm Kane, Ryan
Krueger, Johan Kartiwa, Dan Liebling, Jan-Matthis Lueckmann, Paul Raccuglia, Xuefei Julie
Wang, Katherine Chou, James Manyika, Yossi Matias, John C Platt, Lizzie Dorfman, Shibl
Mourad, and Michael P Brenner. An AI system to help scientists write expert-level empirical
software. Nature,pp.1–3,May2026. URLhttps://arxiv.org/abs/2509.06503.
Ju¨rgenBajorath. Fromscientifictheorytodualityofpredictiveartificialintelligencemodels. Cell
Rep. Phys. Sci., 6(4):102516, April 2025. URL https://www.sciencedirect.com/
science/article/pii/S2666386425001158.
TaiyuBan,LyuzhouChen,DeruiLyu,XiangyuWang,QinruiZhu,QiangTu,andHuanhuanChen.
Integratinglargelanguagemodelforimprovedcausaldiscovery. IEEETransactionsonArtificial
Intelligence, 2025. URL https://arxiv.org/abs/2306.16902. Earlier version titled
“From Query Tools to Causal Architects: Harnessing Large Language Models for Advanced
CausalDiscoveryfromData”,arXiv:2306.16902v1.
Elias Bareinboim, Juan D Correa, Duligur Ibeling, and Thomas Icard. On pearl’s hierarchy and
thefoundationsofcausalinference. InProbabilisticandCausalInference: TheWorksofJudea
Pearl, volume36, pp.507–556.AssociationforComputingMachinery, NewYork, NY,USA,1
edition,March2022. URLhttps://causalai.net/r60.pdf.
Sander Beckers and Joseph Y. Halpern. Abstracting causal models. In Proceedings of the AAAI
ConferenceonArtificialIntelligence(AAAI-19),volume33,pp.2678–2685,2019. doi: 10.1609/
aaai.v33i01.33012678.
Jose´ M.BernardoandAdrianF.M.Smith. BayesianTheory. Wiley,1994.
G E P Box and W J Hill. Discrimination among mechanistic models. Technometrics, 9(1):57,
February1967. URLhttps://www.jstor.org/stable/10.2307/1266318.
Markus J Buehler. Why we must break the world. ChemRxiv, May 2026. URL https:
//chemrxiv.org/doi/pdf/10.26434/chemrxiv.15001674/v2.
Kathryn Chaloner and Isabella Verdinelli. Bayesian experimental design: A review. Statistical
Science,10(3):273–304,1995.
YanzhiChen,DinghuaiZhang,MichaelU.Gutmann,AaronCourville,andZhanxingZhu. Neural
approximate sufficient statistics for implicit models. In International Conference on Learning
Representations(ICLR),2021.
NicolasChopinandOmirosPapaspiliopoulos.AnIntroductiontoSequentialMonteCarlo.Springer,
1edition,October2020. URLhttps://nchopin.github.io/books.html.
Kyle Cranmer, Johann Brehmer, and Gilles Louppe. The frontier of simulation-based inference.
ProceedingsoftheNationalAcademyofSciences,117(48):30055–30062,2020.
A Philip Dawid. Statistical causality from a Decision-Theoretic perspective. Annu.
Rev. Stat. Appl., 2(1):273–303, 2015. URL https://doi.org/10.1146/
annurev-statistics-010814-020105.
P.Dawid. Causalinferencewithoutcounterfactuals. JASA,95:407–448,2000.
54

MichaelDeistler,JanBoelts,PeterSteinbach,GuyMoss,ThomasMoreau,ManuelGloeckler,Pedro
L C Rodrigues, Julia Linhart, Janne K Lappalainen, Benjamin Kurt Miller, Pedro J Gonc¸alves,
Jan-MatthisLueckmann, CorneliusSchro¨der, andJakobHMacke. Simulation-basedinference:
Apracticalguide. arXiv[stat.ML],August2025. URLhttp://dx.doi.org/10.48550/
arXiv.2508.12939.
Noe´mi Elteto, Nathaniel D Daw, Kimberly L Stachenfeld, and Kevin J Miller. ATLAS: Active
theory learning for automated science. arXiv [cs.LG], June 2026. URL http://dx.doi.
org/10.48550/arXiv.2606.12386.
Paul Fearnhead and Dennis Prangle. Constructing summary statistics for approximate Bayesian
computation:semi-automaticapproximateBayesiancomputation.JournaloftheRoyalStatistical
Society: SeriesB,74(3):419–474,2012.
AdamFoster,DesiR.Ivanova,IlyasMalik,andTomRainforth. Deepadaptivedesign: Amortizing
sequentialBayesianexperimentaldesign. InProceedingsofthe38thInternationalConferenceon
MachineLearning(ICML),volume139ofPMLR,pp.3384–3395,2021. arXiv:2103.02438.
RonaldF.FoxandYan-nanLu. Emergentcollectivebehaviorinlargenumbersofgloballycoupled
independentlystochasticionchannels. PhysicalReviewE,49(4):3421–3431,1994.
Joshua H. Goldwyn and Eric Shea-Brown. The what and where of adding channel noise to the
hodgkin-huxleyequations. PLoSComputationalBiology,7(11):e1002247,2011.
Rushil Gupta, Jason Hartford, and Bang Liu. LLMs for experiment design in scientific domains:
Are we there yet? In ICML 2025 Generative AI and Biology (GenBio) Workshop, July 2025.
URLhttps://openreview.net/forum?id=dIEeOwrmOe.
Maurice Halstead. Halstead complexity metric, 1977. URL https://en.wikipedia.org/
wiki/Halstead_complexity_measures.
NikolausHansen. TheCMAevolutionstrategy:Atutorial. arXivpreprintarXiv:1604.00772,2016.
Akshay K Jagadish, Younes Strittmatter, Nori Jacoby, George Kachergis, Eric Schulz, Nathaniel
Daw,SuyogHChandramouli,andThomasLGriffiths.Closingthelooptodiscoverpsychological
theorieswithanautomatedcognitivescientist.arXiv[q-bio.NC],June2026.URLhttp://dx.
doi.org/10.48550/ARXIV.2606.26448.
BaiJiang,Tung-YuWu,CharlesZheng,andWingH.Wong.Learningsummarystatisticforapprox-
imateBayesiancomputationviadeepneuralnetwork. StatisticaSinica,27:1595–1618,2017.
Sanchit Kabra, Nikhil Abhyankar, Saaketh Desai, Prasad Iyer, and Chandan K. Reddy.
Llm-autoscilab: Closed-loop scientific discovery via active experimentation with llms.
arXiv:2605.24043,2026.
Daniel Kasenberg, Pablo Samuel Castro, Maria K Eckstein, No´emi E´lteto˝, Will Dabney, Caroline
Wang,MartinEngelcke,RishikaMohanta,AparnaDev,MatthewMBotvinick,NenadTomasev,
GlennCTurner,VincentCosta,NathanielDDaw,KimberlyLStachenfeld,andKevinJMiller.
AI-discoveredcognitivemodelsrevealnovelinsightsintohumanandanimallearning. bioRxiv,
pp. 2026.05.18.725921, May 2026. URL https://www.biorxiv.org/content/10.
64898/2026.05.18.725921v1.abstract.
RikoKelter.BayesianmodelselectionintheM-opensetting—approximateposteriorinferenceand
subsampling for efficient large-scale leave-one-out cross-validation via the difference estimator.
arXivpreprintarXiv:2005.13199,2020.
EmreKıcıman,RobertNess,AmitSharma,andChenhaoTan. Causalreasoningandlargelanguage
models:Openinganewfrontierforcausality.TransactionsonMachineLearningResearch,2024.
ISSN2835-8856. URLhttps://openreview.net/forum?id=mqoxLkX210. Featured
Certification.Preprint: arXiv:2305.00050.
55

StefanKramer, MattiaCerrato, JannisBrugger, SasˇoDzˇeroski, andRossDKing. Automatedsci-
entific discovery: From equation discovery to autonomous discovery systems. Mach. Learn.,
115(5):109, May 2026. URL https://link.springer.com/article/10.1007/
s10994-025-06955-2.
MarioKrenn,RobertPollice,SiYueGuo,MatteoAldeghi,AlbaCervera-Lierta,PascalFriederich,
Gabriel Dos Passos Gomes, Florian Ha¨se, Adrian Jinich, Akshatkumar Nigam, Zhenpeng Yao,
andAla´nAspuru-Guzik. Onscientificunderstandingwithartificialintelligence. Nat.Rev.Phys.,
4(12):761–769, October 2022. URL https://pmc.ncbi.nlm.nih.gov/articles/
PMC9552145/.
Jaeho Lee, Nick Merrill, and Ezra Karger. ForecastBench-Sim: A simulated-world forecasting
benchmark. arXiv preprint arXiv:2606.18686, 2026. URL https://arxiv.org/abs/
2606.18686. Spotlight,ICML2026WorkshoponAIForecasting.
D.V.Lindley. Onameasureoftheinformationprovidedbyanexperiment. TheAnnalsofMathe-
maticalStatistics,27(4):986–1005,1956. doi: 10.1214/aoms/1177728069.
D MacKay. Bayesian model comparison and backprop nets. In NIPS, pp. 839–846,
December 1991. URL https://proceedings.neurips.cc/paper/1991/file/
c3c59e5f8b3e9753913f4d435b53c308-Paper.pdf.
WarrenS.McCullochandWalterPitts. Alogicalcalculusoftheideasimmanentinnervousactivity.
TheBulletinofMathematicalBiophysics,5(4):115–133,1943.
Lisa Messeri and M J Crockett. Artificial intelligence and illusions of understanding in scien-
tific research. Nature, 627(8002):49–58, March 2024. URL https://www.nature.com/
articles/s41586-024-07146-0.
ChristianANaesseth,FredrikLindsten,andThomasBScho¨n. Elementsofsequentialmontecarlo.
FoundationsandTrendsinMachineLearning,2019.URLhttp://arxiv.org/abs/1903.
04797.
JudeaPearl.Causality:Models,Reasoning,andInference.CambridgeUniversityPress,2ndedition,
2009.
Wasu Top Piriyakulkij, Cassidy Langenfeld, Tuan Anh Le, and Kevin Ellis. Doing experiments
and revising rules with natural language and probabilistic reasoning. In Advances in Neural
InformationProcessingSystems(NeurIPS),2024.
BenPrystawski,KushinMukherjee,DanielWurgaft,LinasNasvytis,MichaelYLi,NoahDGood-
man,andMichaelCFrank. auto-psych: Automatingthescienceofmindusingagent-driventhe-
ory discovery and experimentation. arXiv [cs.AI], June 2026. URL http://dx.doi.org/
10.48550/ARXIV.2606.26460.
StefanT.Radev,UlfK.Mertens,AndreasVoss,LyntonArdizzone,andUllrichKo¨the. BayesFlow:
Learningcomplexstochasticmodelswithinvertibleneuralnetworks. IEEETransactionsonNeu-
ralNetworksandLearningSystems,33(4):1452–1466,2022.
Tom Rainforth, Adam Foster, Desi R. Ivanova, and Freddie Bickford Smith. Modern Bayesian
experimentaldesign. StatisticalScience,39(1),2024.
Jonathan Richens and Tom Everitt. Robust agents learn causal world models. In International
ConferenceonLearningRepresentations(ICLR),2024. URLhttps://openreview.net/
forum?id=pOoKI3ouv1. Oral;honorablementionoutstandingpaper.arXiv:2402.10877.
Bernardino Romera-Paredes, Mohammadamin Barekatain, Alexander Novikov, Matej Balog,
M.PawanKumar,EmilienDupont,FranciscoJ.R.Ruiz,JordanS.Ellenberg,PengmingWang,
Omar Fawzi, Pushmeet Kohli, and Alhussein Fawzi. Mathematical discoveries from program
searchwithlargelanguagemodels. Nature,625:468–475,2024.
56

Paul K. Rubenstein, Sebastian Weichwald, Stephan Bongers, Joris M. Mooij, Dominik Janzing,
MoritzGrosse-Wentrup,andBernhardScho¨lkopf.Causalconsistencyofstructuralequationmod-
els. InProceedingsofthe33rdConferenceonUncertaintyinArtificialIntelligence(UAI).AUAI
Press,2017. arXiv:1707.00819.
Wesley C Salmon. Scientific explanation and the causal structure of the
world. Princeton University Press, Princeton, NJ, December 1984. URL
https://press.princeton.edu/books/paperback/9780691101705/
scientific-explanation-and-the-causal-structure-of-the-world.
Matthew Self and Peter Cheeseman. Bayesian prediction for artificial intelligence. In Proc. UAI,
1987. URLhttp://dx.doi.org/10.48550/arXiv.1304.2717.
Thomas Serre and Ellie Pavlick. From prediction to understanding: Will AI foundation models
transformbrainscience? Neuron,2025. URLhttp://dx.doi.org/10.48550/arXiv.
2509.17280.
Silviu-Marian Udrescu and Max Tegmark. AI feynman: A physics-inspired method for symbolic
regression. ScienceAdvances,6(16):eaay2631,2020.
Stefan Wahl, Raphaela Schenk, Ali Farnoud, Jakob H. Macke, and Daniel Gedon. A probabilis-
tic framework for LLM-based model discovery. arXiv preprint arXiv:2602.18266, 2026. URL
https://arxiv.org/abs/2602.18266. IntroducesModelSMC.
MattL.Wiemann, LindsayM.Smith, PeterMelchior, SiddharthMishra-Sharma, AndrewGordon
Wilson,PavelIzmailov,andCarolinaCuesta-La´zaro. DiscoverPhysics: BenchmarkingLLMsfor
out-of-the-boxscientificthinking. arXivpreprintarXiv:2605.26087,2026.
SimonN.Wood. Statisticalinferencefornoisynonlinearecologicaldynamicsystems. Nature,466
(7310):1102–1104,2010.
HanboXie andRobert CWilson. Successfulautomatic modeldiscoverycan producefalse mech-
anisms. PsyArXiv,July2026. URLhttps://osf.io/preprints/psyarxiv/r46ux_
v1.
TomZahavy. Position: LLMscan’tjump. InICML,2026. URLhttps://openreview.net/
forum?id=klU4737opt.
Tianshi Zheng, Kelvin Kiu-Wai Tam, Newt Hue-Nam K. Nguyen, Baixuan Xu, Zhaowei Wang,
Jiayang Cheng, Hong Ting Tsang, Weiqi Wang, Jiaxin Bai, Tianqing Fang, Yangqiu Song,
GinnyY.Wong,andSimonSee. NewtonBench: Benchmarkinggeneralizablescientificlawdis-
coveryinLLMagents. InInternationalConferenceonLearningRepresentations(ICLR),2026.
arXiv:2510.07172.
57