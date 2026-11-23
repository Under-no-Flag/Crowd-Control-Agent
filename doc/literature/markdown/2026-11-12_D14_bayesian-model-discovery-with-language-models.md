Bayesian Model Discovery with Language Models:
Closing the Loop between Hypotheses and Experiments
JooKyungYuh1 ByungminPark1,∗ EunseoChoi1,∗
JinheonBaek2 JunmoCho2 KyuHyunChoi3
SungJuHwang2 KyongHwanJin1,† HaeBeomLee1,†
1KoreaUniversity 2KAIST 3KETI
∗Equalcontributionassecondauthors. †Correspondingauthors.
JooKyungYuh:johnlu0410@korea.ac.kr HaeBeomLee:haebeomlee@korea.ac.kr
Abstract withthemoleculetheenzymeactsonorattaches
elsewhereontheenzyme. Bothmodelsmayfitthe
Scientificmodeldiscoveryrequiresproposing initialmeasurementsequallywell,butthescientist
candidatemodelsofanunknownsystemand
cantellthemapartwithanexperimentthataddsa
designingexperimentsthatdiscriminateamong
largeamountofthismolecule,asthetwopredict
them. However,LLM-basedapproachestypi-
differentreactionrates. Recently,LargeLanguage
callyrelyonin-contextlearningtopredictout-
Models(LLMs)haveshownpromiseinautomating
comesandselectexperiments,lackingexplicit
model evaluation to systematically guide hy- thisprocess(Boikoetal.,2023;Romera-Paredes
pothesis search, while Bayesian approaches etal.,2024;Yangetal.,2024;Luetal.,2024;Sho-
enable principled model comparison but are jaeeetal.,2025;Baeketal.,2025),owingtotheir
confined to a predefined candidate set which
broadscientificknowledgeandreasoningabilities.
resultsinlimitedsearchspaces.Tothisend,we
One common approach is in-context learning
introduceBayesianModelDiscovery(BMD),
(ICL)(Brownetal.,2020),wheretheLLMdirectly
whichclosestheloopbetweenLLM-drivenhy-
predicts responses and selects experiments from
pothesisgenerationandBayesianexperimental
design. Specifically,anLLMproposesmodel observations(Gandhietal.,2025). Whilethisap-
families,whileanumericalenginefitstheirpa- proach exploits the prior knowledge of LLMs, it
rameters,weighsthembymodelevidence,and does not commit to explicit models fitted to data,
averagestheirpredictions.Then,BMDchooses leaving the LLM to make every prediction and
thenextexperimentalconditionsbymaximiz-
chooseexperimentswithoutquantifyingwhichex-
ing the joint expected information gain over
planationsremainplausible(Guptaetal.,2025).
families and their parameters, while feeding
Incontrast,explicitprobabilisticmodelsaddress
the updated beliefs and residual diagnostics
bothissuesbyexpressingeachcandidateexplana-
back to the LLM to guide its next proposals.
Across four scientific discovery benchmarks, tionasanequation,calledamodelfamily,whose
BMDachieveslowerfinalpredictionerrorthan functionalform(e.g.,competitiveinhibition)con-
in-contextlearningandLLM-basedscientific tainsunknownparameters(e.g.,themaximumre-
agentswhilerecoveringexactfunctionalforms
action rate). Specifically, once these parameters
moreoften,withablationssupportingnumeri-
areestimated,theequationcanpredictresponses
calfeedbackandthejointobjective.
at untested conditions, allowing a suitable fam-
ily to generalize from few observations. In ad-
1 Introduction
dition,thesemodelsguideexperimentselection,as
Many scientific advances take the form of math- Bayesianinferencequantifieshowplausibleeach
ematical models that describe how a system re- familyanditsparametersremain(KassandRaftery,
spondstoexperimentalconditions(Langleyetal., 1995; Hoeting et al., 1999), which Bayesian ex-
1987; Schmidt and Lipson, 2009; Wang et al., perimental design (Lindley, 1956; Chaloner and
2023). Discoveringsuchmodelsalternatesbetween Verdinelli, 1995; Rainforth et al., 2024) uses to
proposingcandidatemodelsanddesigningexperi- selectthemostinformativeexperimenttorunnext.
mentsthatdiscriminateamongthem(BoxandHill, However, explicit modeling alone is not suffi-
1967;Blei,2014). Forexample,ascientiststudying cient, as Gandhi et al. (2025) find no consistent
howadrugslowsdownanenzymemayconsider benefitfromaugmentinganLLMwithastatistical
two candidate models: the drug either competes model. Moreover,Bayesianinferenceoverafixed
1
6202
tcO
91
]GL.sc[
1v74752.0162:viXra

Runtheexperimentandadditsresponse
Proposeforms
| Observations   |     |     | Fithypotheses       |     |     |              |     | Updatethepool      |     |     | Chooseatest     |     |
| -------------- | --- | --- | ------------------- | --- | --- | ------------ | --- | ------------------ | --- | --- | --------------- | --- |
| Acquiredinputs |     |     |                     |     |     | Ateachround, |     |                    |     |     | Informationgain |     |
|                |     |     | Parameterposteriors |     |     |              |     | Validate,fit,and   |     |     |                 |     |
| andresponsesD  |     |     |                     |     |     | usefitsand   |     |                    |     |     | selectsx        |     |
|                |     | t   | andmodelevidence    |     |     | residuals    |     | retainalternatives |     |     |                 | t+1 |
Figure1: OverviewofBayesianModelDiscovery. GiventheobservationsD ,thenumericalenginefitseach
t
candidatefamilyandreturnstheresultingbeliefsandresidualdiagnosticstotheLLM,whichproposesnewfamilies.
Theseproposalsarevalidated,fitted,andcomparedwiththeexistingfamilies,afterwhichtheupdatedpoolselects
thenextexperimentalconditionsx bymaximizingthejointexpectedinformationgain.
t+1
setofcandidatescannotrecoverafamilymissing modelfittingandexperimentaldesign,ratherthan
fromit,whileLLMscanproposenewfamilies(Li asstandalonepredictorsofexperimentalresults.
| et al., 2024; | Shojaee |                              | et al., 2025) | that | remain | un- |               |     |     |     |     |     |
| ------------- | ------- | ---------------------------- | ------------- | ---- | ------ | --- | ------------- | --- | --- | --- | --- | --- |
|               |         |                              |               |      |        |     | 2 RelatedWork |     |     |     |     |     |
| verifieduntil |         | theyarefittedagainstthedata. |               |      |        | The |               |     |     |     |     |     |
centralchallenge,therefore,liesinconnectingfam-
|             |           |     |            |     |            |     | LLM-assisted | model |     | discovery. | Symbolic | re- |
| ----------- | --------- | --- | ---------- | --- | ---------- | --- | ------------ | ----- | --- | ---------- | -------- | --- |
| ily search, | parameter |     | inference, | and | experiment |     |              |       |     |            |          |     |
gressionsearchesforinterpretableequationsfrom
selectionsuchthateachstepinformstheothers.
|     |     |     |     |     |     |     | observations | (Schmidt |     | and Lipson, |     | 2009; Brun- |
| --- | --- | --- | --- | --- | --- | --- | ------------ | -------- | --- | ----------- | --- | ----------- |
Toaddressthis,wepresentBayesianModelDis-
|        |        |             |     |             |     |      | ton et al., | 2016; | Cranmer, | 2023). | LLM-SR | com- |
| ------ | ------ | ----------- | --- | ----------- | --- | ---- | ----------- | ----- | -------- | ------ | ------ | ---- |
| covery | (BMD), | a framework |     | that closes | the | loop |             |       |          |        |        |      |
bineslanguage-modelproposalswithnumericalpa-
| between | LLM-driven |     | hypothesis | generation |     | and |     |     |     |     |     |     |
| ------- | ---------- | --- | ---------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
rameteroptimization(Shojaeeetal.,2025),while
| Bayesianexperimentaldesign(Figure1). |     |     |     |     | Ourkey |     |     |     |     |     |     |     |
| ------------------------------------ | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
BoxLMiteratesprobabilistic-programgeneration,
insightisthatLLMsandBayesianinferencehave
|                                 |         |          |                  |           |               |     | fitting, | and criticism    |              | (Li et | al., 2024).    | Other        |
| ------------------------------- | ------- | -------- | ---------------- | --------- | ------------- | --- | -------- | ---------------- | ------------ | ------ | -------------- | ------------ |
| complementarystrengths:         |         |          | LLMscandrawondo- |           |               |     |          |                  |              |        |                |              |
|                                 |         |          |                  |           |               |     | methods  | weight           | LLM-proposed |        | models         | by their     |
| main knowledge                  |         | to       | propose          | plausible | functional    |     |          |                  |              |        |                |              |
|                                 |         |          |                  |           |               |     | marginal | likelihood       | (Domke,      |        | 2025;          | Wahl et al., |
| forms,                          | whereas | Bayesian | inference        |           | can quantify  |     |          |                  |              |        |                |              |
|                                 |         |          |                  |           |               |     | 2026).   | Box’s Apprentice |              | and    | LLM-AutoSciLab |              |
| howwelleachformexplainsthedata. |         |          |                  |           | Specifically, |     |          |                  |              |        |                |              |
extendmodel-basedreasoningtointeractiveexperi-
| BMD employs |     | an LLM | to  | propose | model | fami- |           |                                     |     |     |     |     |
| ----------- | --- | ------ | --- | ------- | ----- | ----- | --------- | ----------------------------------- | --- | --- | --- | --- |
|             |     |        |     |         |       |       | mentation | (Gandhietal.,2025;Kabraetal.,2026). |     |     |     |     |
lies,whileanumericalenginefitstheirparameters,
Otherclosed-loopapproachesselectexperiments
weighseachfamilybyitsmodelevidence,andav-
byinformationgainoverLLM-proposedhypothe-
| eragestheirpredictions. |             |     | Then,sinceanewobser- |           |     |        |           |                     |     |     |                     |     |
| ----------------------- | ----------- | --- | -------------------- | --------- | --- | ------ | --------- | ------------------- | --- | --- | ------------------- | --- |
|                         |             |     |                      |           |     |        | ses, such | as natural-language |     |     | rules (Piriyakulkij |     |
| vation can              | distinguish |     | competing            | families, |     | refine |           |                     |     |     |                     |     |
etal.,2024)orcognitivemodels(Prystawskietal.,
| their parameters, |     | or         | both, BMD | chooses    | the | next  |             |              |     |                      |            |      |
| ----------------- | --- | ---------- | --------- | ---------- | --- | ----- | ----------- | ------------ | --- | -------------------- | ---------- | ---- |
|                   |     |            |           |            |     |       | 2026).      | BMD searches |     | over functional-form |            | fam- |
| experimental      |     | conditions | by        | maximizing | the | joint |             |              |     |                      |            |      |
|                   |     |            |           |            |     |       | ilies using | numerical    |     | parameter            | posteriors | and  |
expectedinformationgainoverfamiliesandtheir
evidence-weightedpredictions.
| parameters | (Borth, |     | 1975; McGree, | 2017), |     | while |     |     |     |     |     |     |
| ---------- | ------- | --- | ------------- | ------ | --- | ----- | --- | --- | --- | --- | --- | --- |
feeding the updated beliefs and residual diagnos- Bayesianexperimentaldesign. Bayesianexper-
ticsbacktotheLLMtoinformitsnextproposals.
|     |     |     |     |     |     |     | imental | design selects |     | observations | to  | reduce un- |
| --- | --- | --- | --- | --- | --- | --- | ------- | -------------- | --- | ------------ | --- | ---------- |
We validate BMD on four scientific discov- certainty(Lindley,1956;ChalonerandVerdinelli,
ery benchmarks, namely ChemBench (Kabra 1995;Rainforthetal.,2024). Establishedcriteria
et al., 2026), BoxingGym (Gandhi et al., 2025), includejointmodeldiscriminationandparameter
ForceBench(Wiemannetal.,2026),andNewton- estimation (Hill et al., 1968; Borth, 1975; Mc-
Bench (Zheng et al., 2026). BMD achieves the Gree,2017),andexpectedpredictiveinformation
lowest final prediction error on every benchmark gain(EPIG)(BickfordSmithetal.,2023). BMD
against direct ICL and recent LLM-based scien- uses joint EIG within an evolving pool of LLM-
tificagents,whilealsorecoveringexactfunctional proposedfamiliestovaluebothmodeldiscrimina-
formsmoreoften. Ouranalysesfurthershowthat tion and parameter refinement. We also evaluate
numericalfeedbacktotheLLMimprovespredic- EPIG,whichinsteadtargetspredictionsatinputs
tion and that the joint objective outperforms tar- ofinterest. RecentworkalsoappliesEIGtoLLM
getingeitherfamiliesorparametersalone. These question asking, but estimates it from the predic-
findingssuggestthatLLMsaremosteffectiveashy- tivedistributionoftheLLMitselfratherthanfrom
pothesisgeneratorswithinaclosedloopofexplicit fittedmodels (Choudhuryetal.,2026).
2

Concurrent work: Model Discovery Agent. agent chooses x t ∈ X using D t−1 and observes
Model Discovery Agent (MDA; Murphy, 2026) y ∼ p⋆(· | x ). The available data are then
|     |     |     |     |     |     |     | t   |     | t   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
similarly combines LLM proposals, Bayesian in- D = D ∪{(x ,y )}t . Thegoalsareaccurate
|     |     |     |     |     |     |     | t   | 0   | s s | s=1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ference,adaptiveexperimentation,andnumerical predictionatuntesteddesignsaswellasrecovery
feedback. The cited MDA implementation uses oftheunderlyingtruefunctionalformm⋆ andits
| a variance-based        |     | surrogate |                     | for EIG, | including | a   | parameterθ⋆. |     |     |     |     |     |     |
| ----------------------- | --- | --------- | ------------------- | -------- | --------- | --- | ------------ | --- | --- | --- | --- | --- | --- |
| parameter-awarevariant. |     |           | BMDinsteadestimates |          |           |     |              |     |     |     |     |     |     |
3.2 Parameterinferenceandmodelevidence
jointmodel–parameterEIGfromfittedpredictive
| likelihoods. | Aseconddifferenceisthecontextsup- |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------ | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
UnlikepreviousICL-basedapproaches,ourBMD
| pliedtotheproposer. |     |     | MDAconditionsproposals |     |     |     |     |     |     |     |     |     |     |
| ------------------- | --- | --- | ---------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
separatestherolesoftheLLMandnumericalinfer-
on domain context, whereas we anonymize vari- ence. TheLLMproposescandidatemodelfamilies,
ablenamesandwithholdtaskdescriptionsandse-
whilethenumericalengineestimatestheparameter
manticmetadataonChemBench,BoxingGym,and
posteriorandmodelevidenceforeachcandidate.
| NewtonBench. |     | Numerical |     | ranges | and the | model- |     |     |     |     |     |     |     |
| ------------ | --- | --------- | --- | ------ | ------- | ------ | --- | --- | --- | --- | --- | --- | --- |
Wefirstdiscussposteriorinferenceofmodelpa-
inginterfaceremainavailable;ForceBenchretains rameterswithineachcandidatemodelfamily. We
| physicaltaskmetadata(Section4). |      |              |     |     | Thisevaluates |      |                |          |         |                             |     |        |       |
| ------------------------------- | ---- | ------------ | --- | --- | ------------- | ---- | -------------- | -------- | ------- | --------------------------- | --- | ------ | ----- |
|                                 |      |              |     |     |               |      | specifyapriorπ |          | (θ      | )usingfixedcoefficient-role |     |        |       |
|                                 |      |              |     |     |               |      |                |          | m m     |                             |     |        |       |
| discovery                       | from | observations |     | and | feedback      | with |                |          |         |                             |     |        |       |
|                                 |      |              |     |     |               |      | rules.         | Examples | include | N(0,1)                      | for | signed | coef- |
fewersupplieddomaincues. ficients and LogNormal(0,1) for positive coeffi-
cients. Thenumericalengineassumesconditional
3 Approach
independenceofresponsesgiventheirdesignsand
OurBayesianModelDiscovery(BMD)combines
parameters,givingthelikelihood
theflexibilityofLLMsinproposingdiversefunc-
(cid:89)
tionalformswiththestrengthsofBayesianinfer- L (θ ) = p (y | x,θ ). (1)
|     |     |     |     |     |     |     |     | m,t | m   | m   |     | m   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
enceinevaluatinghypothesesandquantifyingun-
(x,y)∈Dt
| certainty. | Byintegratingthesecomplementaryca- |     |     |     |     |     |     |     |     |     |     |     |     |
| ---------- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
pabilities, BMD iteratively discovers and refines Then, Bayes’ rule yields the parameter posterior
|            |        |         |     |            |             |     | and its | normalizing | constant |     | Z = | p(D | | m), |
| ---------- | ------ | ------- | --- | ---------- | ----------- | --- | ------- | ----------- | -------- | --- | --- | --- | ----- |
| scientific | models | through |     | hypothesis | generation, |     |         |             |          |     | m,t |     | t     |
numerical evaluation, and experimental design calledthemodelevidence:
(Figure1;Algorithm1).
|                             |     |     |     |     |     |     |     |     | π     | m (θ m )L | m,t (θ | m ) |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --------- | ------ | --- | --- |
|                             |     |     |     |     |     |     | p(θ | | D | ,m) = |           |        | ,   |     |
| 3.1 Problemsetupandoverview |     |     |     |     |     |     | m   | t   |       |           |        |     |     |
Z m,t
(cid:90)
| An experimental                        |              | design | x                    | ∈ X    | specifies  | control- |               |      |            |        |           |        |        |
| -------------------------------------- | ------------ | ------ | -------------------- | ------ | ---------- | -------- | ------------- | ---- | ---------- | ------ | --------- | ------ | ------ |
|                                        |              |        |                      |        |            |          |               | Z    | =          | π (θ   | )L        | (θ )dθ | .      |
|                                        |              |        |                      |        |            |          |               |      | m,t        | m m    | m,t       | m      | m      |
| lable conditions,                      |              | where  | X                    | is the | set of     | allowed  |               |      |            |        |           |        |        |
| designs.                               | Theresponsey |        | istheoutcomemeasured |        |            |          |               |      |            |        |           |        | (2)    |
|                                        |              |        |                      |        |            |          | The posterior |      | p(θ |      | D ,m)  | describes | the    | uncer- |
| underdesignxandcanbemulti-dimensional. |              |        |                      |        |            |          |               |      | m          | t      |           |        |        |
|                                        |              |        |                      |        |            |          | tainty        | of θ | within the | family | m, given  | the    | data   |
| A model                                | family       | m      | specifies            | a      | functional | form,    |               | m    |            |        |           |        |        |
such as a linear or saturating function. θ de- D t . The evidence Z m,t measures its support by
m
|                   |     |        |            |     |      |       | averagingthelikelihoodovertheprior. |     |     |     |     | Evidence |     |
| ----------------- | --- | ------ | ---------- | --- | ---- | ----- | ----------------------------------- | --- | --- | --- | --- | -------- | --- |
| notes a parameter |     | vector | associated |     | with | m. We |                                     |     |     |     |     |          |     |
thusdependsonthespecifiedprioraswellasthe
| assume that | likelihood |     | family | is      | fixed      | for each |            |       |          |            |     |        |        |
| ----------- | ---------- | --- | ------ | ------- | ---------- | -------- | ---------- | ----- | -------- | ---------- | --- | ------ | ------ |
|             |            |     | m,     | θ       |            |          | functional | form. | We use   | sequential |     | Monte  | Carlo  |
| task (e.g., | Gaussian). |     |        | m , and | likelihood | to-      |            |       |          |            |     |        |        |
|             |            |     |        |         |            |          | (SMC)      | (Del  | Moral et | al., 2006) | to  | obtain | poste- |
getherdefinetheconditionalresponsedistribution
|            |                                  |     |     |     |     |     | riorsamplesandanevidenceestimateZ(cid:98)m,t |     |     |     |     | .   | Those |
| ---------- | -------------------------------- | --- | --- | --- | --- | --- | -------------------------------------------- | --- | --- | --- | --- | --- | ----- |
| p (y | x,θ | ),expressedasaprobabilitydensity |     |     |     |     |     |                                              |     |     |     |     |     |       |
| m          | m                                |     |     |     |     |     |                                              |     |     |     |     |     |       |
Foreachtask,thetruefamilym⋆ posterior samples and evidence estimate are the
ormassfunction.
and its parameter vector θ⋆ remain fixed and we coreingredientsofBMD,whichweexplaininthe
|     |     |     |     |     |     |     | nextsubsections. |     | AppendixBgivesthenumerical |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | -------------------------- | --- | --- | --- | --- |
candefine
settings.
|     | p⋆(y | | x) | := p | (y | x,θ⋆). |     |     |     |     |     |     |     |     |     |
| --- | ---- | ---- | ---- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
m⋆
3.3 Modelcomparisonandprediction
Theagentobservessamplesfromthisdistribution
| butisnotgivenm⋆ |     | orθ⋆. |     |     |     |     |     |     |     |     |     |     |     |
| --------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Wenextdiscussposteriorinferenceovercandidate
The initial dataset D contains n observed model families to assess which functional forms
|     |     |     | 0   |     | 0   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
design–response pairs. With a budget of B ad- aremoreplausiblegiventheobservations. Forthe
ditional experiments, at round t = 1,...,B, the retainedpoolM ,equalfamily-levelpriorweights
t
3

Algorithm1BayesianModelDiscovery(BMD) Joint model–parameter EIG. For a candidate
Require: InitialdataD , designspaceX, budgetB, pool design x, let M be a random family drawn from
0
capacityK. M withprobabilitiesw . ConditionalonM =
t m,t
1: InitializecandidatesetC withLLMproposalsfrom
m, draw its parameter vector Θ from p(θ |
D . M m
0
D ,m),andthendrawahypotheticalresponseY
2: fort=0,...,Bdo t x
3: Fithypotheses: inferparameterposteriorsand from p (· | x,Θ ). Its marginal distribution is
M M
modelevidenceforCusingD .
t q (· | x). Using I for mutual information, joint
t
4: Proposeforms:fort≥1,expandCwithfit-and
EIGis
diagnostic-guidedLLMproposals.
5: Updatethepool:fitnewproposalsandretainup
a (x) = I(Y ;M,Θ | D )
toKhighest-evidencefamiliesasM . t x M t
t
7 6 : : i F f o t rm < t B he t p h r e e n dictivemixtureq t overM t . = E (cid:20) log p M (Y x | x,Θ M ) (cid:21) , (6)
q (Y | x)
8: Chooseatest: optimizea overX toselect t x
t
x .
t+1 where the expectation is over these draws. The
9: Observey andadd(x ,y )toD to
t+1 t+1 t+1 t
obtainD . numeratorevaluatesanoutcomeunderonefamily
t+1
10: SetC ←M t . and parameter setting; the denominator averages
11: endif
overthealternatives. Theexpectedlogratio,a (x),
12: endfor t
13: returnq ,M ,anditshighest-evidencefamily. thusmeasureshowinformativeanobservationat
B B
xwouldbeaboutthemodelfamilyanditsparame-
ters.
givetheposteriormodelprobabilities
Themutual-informationchainruleseparatesthe
twoinformationsources:
Z(cid:98)m,t
w = , m ∈ M , (3)
m,t (cid:80)
j∈Mt
Z(cid:98)j,t t a
t
(x) = I
(cid:124)
(Y
x
;M
(cid:123)(cid:122)
| D
t
(cid:125)
)
Theseprobabilitiesaredefinedwithinthecurrent informationaboutthefamily (7)
fixed-sized model pool, rather than over all pos- + I(Y x ;Θ M | M,D t ) .
(cid:124) (cid:123)(cid:122) (cid:125)
sible functional forms. Restricting inference to a
informationaboutitsparameters
finitepoolmakesmodelcomparisontractable,al-
Thefirsttermfavorsdesignsthatdistinguishfami-
thoughthetruefamilyneednotbelongtothepool.
lies,suchasthelinearandsaturatingformsabove.
Section3.5explainshowthepoolevolvesthrough
The second favors designs that reduce parameter
LLM-generatedproposals.
uncertaintywithineachfamily,weightedbyitspos-
Topredictwhileaccountingforparameteruncer-
terior model probability w . We estimate joint
tainty,eachfamilyaveragesitslikelihoodoverits m,t
EIGa (x)byMonteCarloaveragingtheloglike-
posterior,givingtheposteriorpredictivedistribu- t
lihoodratios,usingSMCposteriorsamplestoap-
tionq :
m,t
proximatetheevidence-weightedpredictivedistri-
(cid:90)
bution in the denominator. See Appendix F for
q (y | x) = p (y | x,θ )
m,t m m
(4) estimatinga .
t
×p(θ | D ,m)dθ .
m t m
Designoptimization. Foreachround,weseek
Bayesian model averaging (BMA) also accounts
x ∈ argmaxa (x). (8)
for uncertainty about the family (Hoeting et al., t+1 t
x∈X
1999):
Weoptimizetheestimatedacquisitiona overthe
(cid:88) t
q (y | x) = w q (y | x). (5)
t m,t m,t feasibledesignspace,keepingthefittedpoolfixed
m∈Mt throughouteachsearch. Forinstance,weperform
Formean-responsetargets,BMDpredictswiththe gradientascentfromfiverandominitializationsand
meanofq . Forstructuralevaluation,itreturnsthe pickthebestone. SeeAppendixBformoredetails
t
highest-evidencefamily. about solving Eq. (8). See Algorithm 1 for the
overallprocedureofBMD.
3.4 Information-basedexperimentaldesign
3.5 LLM-guidedmodelpoolexpansion
BMDselectsexperimentsusingjointexpectedin-
formationgain(EIG),whichtargetsuncertaintyin The preceding sections describe parameter and
boththemodelfamilyanditsparameters. modelinference,BMAprediction,andinformation-
4

Benchmark Scientificsetting Design→observation Evaluationtarget
ChemBench Enzymekinetics Reactionconditions→rate Noise-freeobservationmean(nMSLE)
Taskinputs→noisyresponses
BoxingGym Ecological/statisticalprocesses Noise-freeresponsemean(nMSE)
ForceBench Forceandmotionlaws Conditions→trajectories Shifted-designtrajectories(nMSE)
NewtonBench Counterfactualphysicallaws Settings→physicalresponses Noise-freegoverninglaw(nMSLE)
|                           |     |     | Table1: | Overviewofthefourscientificdiscoverybenchmarks. |     |     |               |     |     |     |     |     |     |
| ------------------------- | --- | --- | ------- | ----------------------------------------------- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- |
| basedexperimentselection. |     |     |         | However,alltheseop-                             |     |     | 4 Experiments |     |     |     |     |     |     |
erationsaredefinedwithinthecurrentmodelpool.
|     |     |     |     |     |     |     | We first | evaluate | BMD’s | predictive |     | accuracy | and |
| --- | --- | --- | --- | --- | --- | --- | -------- | -------- | ----- | ---------- | --- | -------- | --- |
Ifthetruefunctionalformismissing,updatingpos-
functional-formrecovery,thenexaminethesource
| teriors | and collecting |     | further | observations |     | do  | not |     |     |     |     |     |     |
| ------- | -------------- | --- | ------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ofperformanceimprovements.
| bythemselvesintroduceit. |     |     |     | Discoverythereforere- |     |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | --- | --------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
quiresamechanismforproposingnewfunctional
|        |     |     |     |     |     |     | Benchmarks |            | and baselines. |     | We          | use four | sim-  |
| ------ | --- | --- | --- | --- | --- | --- | ---------- | ---------- | -------------- | --- | ----------- | -------- | ----- |
| forms. |     |     |     |     |     |     | ulated     | scientific | discovery      |     | benchmarks: |          | Chem- |
Bayesian inference can be extended to search Bench(Kabraetal.,2026),BoxingGym(Gandhi
oversymbolicexpressions,butsuchmethodstyp- etal.,2025),ForceBench(Wiemannetal.,2026),
|             |     |              |     |         |     |         | and NewtonBench |     | (Zheng |     | et al., | 2026). | Table 1 |
| ----------- | --- | ------------ | --- | ------- | --- | ------- | --------------- | --- | ------ | --- | ------- | ------ | ------- |
| ically rely | on  | a predefined |     | grammar |     | and can | be              |     |        |     |         |        |         |
computationally expensive. BMD instead draws summarizesthesebenchmarks. Forbaselines,we
onanLLM’slearnedmathematicalknowledgeto firstconsiderin-contextlearning(ICL),whichse-
proposenewformswithoutexhaustivelyenumerat- lectsexperimentsandpredictsdirectlyfromobser-
|                 |     |                               |     |     |     |     | vationswithoutfittingexplicitmodels. |     |     |     |     | Ourprimary |     |
| --------------- | --- | ----------------------------- | --- | --- | --- | --- | ------------------------------------ | --- | --- | --- | --- | ---------- | --- |
| ingexpressions. |     | Numericalfeedbackissuppliedin |     |     |     |     |                                      |     |     |     |     |            |     |
context to guide these proposals toward what the baseline,LLM-AutoSciLab(Kabraetal.,2026),
currentcandidatesfailtoexplain. maintainsLLM-proposedhypothesesbutfitsthem
byregressionandselectsexperimentsbyprediction
| Ateachroundt |     |        | ≥ 1,   | afteracquiringanewob- |     |      |              |     |             |          |     |          |     |
| ------------ | --- | ------ | ------ | --------------------- | --- | ---- | ------------ | --- | ----------- | -------- | --- | -------- | --- |
|              |     |        |        |                       |     |      | disagreement |     | rather than | evidence |     | and EIG. | We  |
| servation,   | the | engine | refits | the families          |     | in M |              |     |             |          |     |          |     |
t−1
alsocomparewithBox’sApprentice(Gandhietal.,
| ontheupdateddatasetD |     |     | t   | . TheLLMthenreceives |     |     |     |     |     |     |     |     |     |
| -------------------- | --- | --- | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2025)andDP-Agent(Wiemannetal.,2026),the
theaccumulatedobservations,candidatefunctional
referenceagentsofBoxingGymandForceBench,
| forms, | and two | types | of  | numerical | feedback: |     | be-           |     |                               |     |     |     |     |
| ------ | ------- | ----- | --- | --------- | --------- | --- | ------------- | --- | ----------------------------- | --- | --- | --- | --- |
|        |         |       |     |           |           |     | respectively. |     | AllmethodsuseClaudeOpus5.5for |     |     |     |     |
liefinformation,includingmodelevidence,poste-
| riormodelprobabilities,parameterposteriorsum- |     |     |     |     |     |     | theirLLMcalls. |     |     |     |     |     |     |
| --------------------------------------------- | --- | --- | --- | --- | --- | --- | -------------- | --- | --- | --- | --- | --- | --- |
maries,andone-steppredictivelogscores;anddi-
|     |     |     |     |     |     |     | Informationsuppliedtotheagents. |     |     |     |     | BMDand |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- | ------ | --- |
agnostics,includingmodel-wisestandardizedresid-
|     |     |     |     |     |     |     | all baselines |     | receive | the same | numerical |     | ranges |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------- | -------- | --------- | --- | ------ |
uals. Belief information indicates which models of the design variables, with variable names
| the data          | support, | while | diagnostics |     | reveal   | where   |                  |     |                                  |     |     |     |     |
| ----------------- | -------- | ----- | ----------- | --- | -------- | ------- | ---------------- | --- | -------------------------------- | --- | --- | --- | --- |
|                   |          |       |             |     |          |         | anonymized.      |     | Taskdescriptionsandsemanticmeta- |     |     |     |     |
| their predictions |          | fall  | short.      | For | example, | system- |                  |     |                                  |     |     |     |     |
|                   |          |       |             |     |          |         | dataarewithheld. |     | Thiseliminatesexplicitdomain-    |     |     |     |     |
atic curvature in a linear model’s residuals may specific semantic cues, allowing us to better as-
| motivate | a nonlinear |     | alternative. |     | The | LLM | uses |     |     |     |     |     |     |
| -------- | ----------- | --- | ------------ | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
sessmodeldiscoverydrivenprimarilybyobserva-
thisfeedbacktoproposenewfunctionalforms.
|     |     |     |     |     |     |     | tions and | numerical | feedback. |     | The | exception | is  |
| --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --------- | --- | --- | --------- | --- |
The engine validates and deduplicates the pro- ForceBench,whichisspecificallydesignedtouse
posals and fits them on the same D . It retains physicaltaskmetadata. Weretainthisinformation
t
uptoK highest-evidencefamiliesfromtheexist- forallmethodstopreservetheintendedbenchmark
| ing and | newly | proposed |     | candidates | to  | form | M ,        |                                      |     |     |     |     |     |
| ------- | ----- | -------- | --- | ---------- | --- | ---- | ---------- | ------------------------------------ | --- | --- | --- | --- | --- |
|         |       |          |     |            |     |      | t setting. | AppendixAdetailstheinformationandob- |     |     |     |     |     |
whereK isthepoolcapacity. Modelprobabilities servationinterfacesforeachagentandbenchmark.
| and BMA | predictions |     | are | then | recomputed, |     | and |     |     |     |     |     |     |
| ------- | ----------- | --- | --- | ---- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
Evaluationprotocol.
ThemainBMDrunsuse
| the updated |     | mixture | guides | the | next experiment. |     |            |     |        |       |         |     |           |
| ----------- | --- | ------- | ------ | --- | ---------------- | --- | ---------- | --- | ------ | ----- | ------- | --- | --------- |
|             |     |         |        |     |                  |     | joint EIG. | We  | report | error | against | the | total ob- |
Theresultingobservationinformsthenextround
|                  |      |           |            |         |             |     | servation   | count, | using   | normalized |               | mean | squared  |
| ---------------- | ---- | --------- | ---------- | ------- | ----------- | --- | ----------- | ------ | ------- | ---------- | ------------- | ---- | -------- |
| of numerical     |      | inference | and        | LLM     | proposals,  |     | clos-       |        |         |            |               |      |          |
|                  |      |           |            |         |             |     | logarithmic | error  | (nMSLE) |            | or normalized |      | mean     |
| ing the          | loop | between   | hypothesis |         | generation  |     | and         |        |         |            |               |      |          |
|                  |      |           |            |         |             |     | squared     | error  | (nMSE)  | for the    | targets       | in   | Table 1. |
| experimentation. |      | Appendix  |            | B gives | implementa- |     |             |        |         |            |               |      |          |
AppendixAspecifiesbaselineschedules,missing-
tiondetails,includingperiodicreconsiderationof
runexclusions,metrics,andaggregation.
retiredmodels;AppendixGprovidestheprompts.
5

101
10−1
10−3
10−5
3 13 23 33
observations
)tegrat
noitavresbo(
ELSMn
ChemBench
102
101
100
10−1
10−2
2 12 22 32
observations
)naem
eerf-esion(
ESMn
BoxingGym
100
10−1
10−2
10−3
10−4
10−5
2 6 10 14 18
observations
)sngised
detfihs(
ESMn
ForceBench
100
10−2
10−4
10−6
4 14 24 34
observations
)wal
eerf-esion(
ELSMn
NewtonBench
Ours ICL AutoSciLab Box's Apprentice DP-Agent
Figure2: Predictiveperformance. Lowerisbetter. Linesshowgeometric-meanpredictionerror,aggregatedover
seedswithineachtaskandthenacrosstasks. Shadedbandsindicateseeddispersioninlogspace. Thex-axisshows
thetotalnumberofobservations. AutoSciLabcurvesstartlaterbecauseadditionalobservationsarerequiredbefore
itsfirstexecutablemodelisavailable. AppendixAdetailstheevaluationprotocol,aggregation,andexclusions.
1.00
0.75
0.50
0.25
0.00
3 13 23 33
observations
etar
yrevocer
1-poT
ChemBench BoxingGym ForceBench NewtonBench
1.00 1.00 1.00
0.75 0.75 0.75
0.50 0.50 0.50
0.25 0.25 0.25
0.00 0.00 0.00
2 12 22 32 2 6 10 14 18 4 14 24 34
observations observations observations
BMD exact form BMD contains true form AutoSciLab exact form AutoSciLab contains true form
Figure 3: Strict recovery and ground-truth containment. Each curve shows the fraction of runs in which
the selected top-1 model satisfies the corresponding criterion. Strict recovery (solid lines) requires structural
equivalencetotheground-truthfunctionalform. Containment(dottedlines)countsmoregeneralmodelfamilies
thatcanrepresentthegroundtruthasaspecialcase. Forexample,aquadraticfamilycontainsalinearfamilywhen
itsquadraticcoefficientissettozero. Thus,containmentdoesnotnecessarilyimplyrecoveryoftheexactfunctional
form. AppendixCdetailstheevaluationcriteria,includingnumericalchecks.
4.1 Predictiveperformanceandsample highest-evidence family and LLM-AutoSciLab’s
efficiency current hypothesis under both criteria. Figure 3
reportsthefractionofrunsthatsatisfyeachcrite-
We evaluate predictive performance and sample
rion,denotedasTop-1recoveryrate. AppendixC
efficiencybytrackingpredictionerrorasobserva-
providestheevaluationdetails.
tionsaccumulate(Figure2). Acrossallfourbench-
BMD demonstrates a clear advantage in exact-
marks,BMDgenerallyachieveslowererroratcom-
formdiscovery. OnBoxingGym,ForceBench,and
parable observation budgets while also attaining
NewtonBench, BMD successfully recovers true
thelowestfinalerror. Overall,theseresultsdemon-
functionalforms,whereasAutoSciLabachievesno
strateBMD’ssuperiorpredictiveperformanceand
strict recovery. On ChemBench, BMD identifies
sampleefficiency.
the correct structure much earlier and maintains
4.2 Recoveryoffunctionalforms higher strict recovery at the final budget. BMD
alsoachieveshighercontainmentonBoxingGym
Accurate prediction alone does not establish that
andNewtonBench. TheNewtonBenchresultsare
an agent has identified the underlying law. We
therefore evaluate strict recovery (solid lines), particularlyrevealing: AutoSciLabfrequentlyse-
lectsfamiliesthatcontainthegroundtruthbutnever
which requires certified structural equivalence to
thetruefamily,andground-truthcontainment(dot- passesthestrictcriterion,whereasBMDachieves
high recovery under both criteria. These results
tedlines),whichalsoacceptsabroaderfamilyca-
demonstratethatBMD’sadvantageextendsbeyond
pableofrepresentingthetruelaw.
predictiveaccuracytostructuralrecovery.
Ateachobservationbudget,weevaluateBMD’s
6

|     |     | Components |     |     | Relativeerror(A=1,↓) |     |     |     |     | GTidentification(%,↑) |     |     |     |
| --- | --- | ---------- | --- | --- | -------------------- | --- | --- | --- | --- | --------------------- | --- | --- | --- |
Model Explicit SMCfit Evidence Chem Boxing Force Newton Overall Chem Boxing Force Newton Overall
| A   |     | X   | X   | X 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | –   | –   | –   | –   | –   |
| --- | --- | --- | --- | ------- | ----- | ----- | ----- | ----- | --- | --- | --- | --- | --- |
B O X X 0.917 0.868 0.230 0.777 0.613 98.9 18.5 50.0 90.0 79.3
C O O X 0.351 1.388 0.174 0.219 0.369 98.9 18.5 50.0 90.0 79.3
D O O O 0.349 0.667 0.036 0.247 0.214 96.7 63.0 83.3 78.6 84.8
Table2: Theroleofnumericalmodelevaluation. Themethodsprogressivelyintroduce(B)explicitmodel-based
predictionusinganLLM-selectedfamilyandparameters,(C)BayesianparameterfittingviaSMCforthefamily
selectedbyB,and(D)evidence-basedselectioninsteadofLLMselection. Predictionerrorsarenormalizedby
directICL(A)withineachbenchmark;Overallisthegeometricmeanacrossbenchmarks.
)noissimda tsrfi fo redro( ytitnedi ledoM oflaborimprovesupontheLLM’sownparameter
|     | 31  | kX 1    |     |     |     |     | estimatesandmodelchoices. |     |     |     |     |     |     |
| --- | --- | ------- | --- | --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- | --- |
|     | √1+ | (k X1)2 |     |     |     |     |                           |     |     |     |     |     |     |
26 1−e−kX1
|     |       |                |     |     |     |     | Experimentalsetup.                    |           |     | Foreachworld–seedpair, |          |          |       |
| --- | ----- | -------------- | --- | --- | --- | --- | ------------------------------------- | --------- | --- | ---------------------- | -------- | -------- | ----- |
|     | X1    | (c + dX 1 )    |     |     |     |     | wecollect20random-designobservations. |           |     |                        |          |          | Using |
|     | 21 1+ | X 1( c+ d X 1) |     |     |     |     |                                       |           |     |                        |          |          |       |
|     |       |                |     |     |     |     | only                                  | the first | 10, | Claude                 | Opus 5.5 | proposes | 11    |
16
|     |     |     |     |     |                |          | alternative                             |     | families,                     | which | we combine | with | the |
| --- | --- | --- | --- | --- | -------------- | -------- | --------------------------------------- | --- | ----------------------------- | ----- | ---------- | ---- | --- |
|     |     |     |     |     |                | ekX1−1   | ground-truth(GT)familyintoafixedpoolofK |     |                               |       |            |      | =   |
|     | 11  |     |     |     |                | ekX1−1+c |                                         |     |                               |       |            |      |     |
|     |     |     |     |     | X1ebX1         |          | 12candidates.                           |     | Allmethodssharethispoolandthe |       |            |      |     |
|     | 6   |     |     |     | X1ebX1+c(X1+d) |          |                                         |     |                               |       |            |      |     |
|     |     |     |     |     |                | X1 b     | fullobservationset.                     |     |                               |       |            |      |     |
b+c
|     | 1   |     |     |     |     | X1  |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2 3 4 5 6 7 8 9 10 11 12 13 14 Models. Weconsiderthefollowingmethods.
Observations n
|     |     |         |             |             |         |     | • A | (Direct | ICL): | The LLM | predicts | responses |     |
| --- | --- | ------- | ----------- | ----------- | ------- | --- | --- | ------- | ----- | ------- | -------- | --------- | --- |
|     | 0.0 | 0.2 0.4 | 0.6 0.8 1.0 | 0.0 0.2 0.4 | 0.6 0.8 | 1.0 |     |         |       |         |          |           |     |
Evidence weight, Evidence weight, directlyfromtheobservationsandthepool.
|     |     | other active models |     | models equivalent to GT |     |     |     |     |     |     |     |     |     |
| --- | --- | ------------------- | --- | ----------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Active model, not equivalent to the ground truth • B(LLMmodelselection+LLMparameters):
Active model equivalent to the ground-truth law TheLLMselectsafamilyfromthepoolandspec-
Not in the pool
Maximum-weight model of the checkpoint ifies its parameter values based on the observa-
Figure4: Exploringthemodelpool. Rowsfollowfirst- tions;theresultingmodelisusedforprediction.
| admission |     | order; | shading gives | normalized | evidence |     |     |     |     |     |     |     |     |
| --------- | --- | ------ | ------------- | ---------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
• C(LLMmodelselection+Bayesianparame-
| weights. |     | Red marks | ground-truth-equivalent |     |     | models, |              |     |                                   |     |     |     |     |
| -------- | --- | --------- | ----------------------- | --- | --- | ------- | ------------ | --- | --------------------------------- | --- | --- | --- | --- |
|          |     |           |                         |     |     |         | terfitting): |     | RetainsB’sselectedfamilybutinfers |     |     |     |     |
blueotheractivemodels,andwhiteabsencefromthe
itsparameterposteriorusingSMCandpredicts
| pool. | Blackdotsmarkthehighest-weightmodel. |     |     |     |     | An- |     |     |     |     |     |     |     |
| ----- | ------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
withtheposteriorpredictivemean.
| notationsshowcandidatefunctionalforms; |     |     |     |     | X   | isthe |     |     |     |     |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
1
anonymizedinput,andlettersdenotecoefficients. • D(Evidence-basedmodelselection+Bayesian
|                       |     |     |     |                    |     |     | parameterfitting): |       |            | Selectsthehighest-evidence |            |     |      |
| --------------------- | --- | --- | --- | ------------------ | --- | --- | ------------------ | ----- | ---------- | -------------------------- | ---------- | --- | ---- |
|                       |     |     |     |                    |     |     | family             | among | SMC-fitted |                            | candidates | and | pre- |
| Adiscoverytrajectory. |     |     |     | Figure4showshowthe |     |     |                    |       |            |                            |            |     |      |
dictswithitsposteriorpredictivemean.
| candidatepoolevolvesthroughexperiments. |     |     |     |     |     | The |     |     |     |     |     |     |     |
| --------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
B–Ccomparesparameterinferencewithinthesame
poolinitiallydoesnotcontaintheground-truthfam-
family,whileC–Dcomparesmodelselectionunder
| ily,butatn  |     | = 9itintroducestheground-truthfam- |     |     |     |     |     |      |                       |     |     |            |     |
| ----------- | --- | ---------------------------------- | --- | --- | --- | --- | --- | ---- | --------------------- | --- | --- | ---------- | --- |
| ily1−e−kX1. |     |                                    |     |     |     |     | the | same | SMC parameter-fitting |     |     | procedure. | We  |
Thiscandidatebecomesthehighest-
reporterroronsharedheld-outpointsandGTiden-
evidencemodel,remainsinthepoolwhenanother
tificationbystructuralequivalenceoftheselected
candidatetemporarilyleads,andlaterreturnstothe
family.
top. ThisexampleillustrateshowBMDintroduces
missingfunctionalformsandrevisestheirsupport Results. Table2showsprogressivelylowercross-
asobservationsaccumulate.
benchmarkgeometric-meanerrorfromAtoBtoC
toD,revealingthreecomplementarybenefits.
4.3 Theroleofnumericalmodelevaluation
First,A–Bshowsthatpredictingthroughanex-
BMDusestheLLMtoproposemodelfamiliesbut
plicitmodelimprovesupondirectICL,evenwhen
delegatesparameterfittingandmodelcomparison theLLMitselfselectsthefamilyandspecifiesits
toanumericalengine. Complementingtheend-to- parameters. Second,B–CshowsthatBayesianpa-
endresultsinFigure2,wetestwhetherthisdivision
rameterfittingfurtherimprovespredictionwithout
7

10−4
10−5
13 18 23 28 33
observations
)tegrat
noitavresbo(
ELSMn
ChemBench 10−3
10−4
10−5
2 6 10 14 18
observations
)sngised
detfihs(
ESMn
ForceBench 10−3
10−4
10−5
13 18 23 28 33
observations
Joint EIG Parameter-only
Model-only Random
Figure5: JointEIGanditsinformationcomponents.
)tegrat
noitavresbo(
ELSMn
ChemBench
10−3
10−4
10−5
2 6 10 14 18
observations
)enildaeh(
ESMn
ForceBench
Belief + Diagnostics Diagnostics only
Belief only No feedback
Figure6: Beliefanddiagnosticfeedback.
changingtheselectedfamily,highlightingtheim- 4.5 Whatfeedbackhelpshypothesis
portanceofnumericalparameterinference. Third, discovery?
C–D shows that replacing LLM model selection
Finally, beyond fitting and comparing candidate
withevidence-basedmodelselectionimprovesag-
models, BMD feeds numerical inference results
gregatepredictionandpooledtop-1GTidentifica-
back to the LLM to guide subsequent hypothesis
tion(79.3%to84.8%).
generation. Weexaminewhetherthisfeedbackim-
Overall, Dreducespredictionerrorbyafactor
provesdiscoverythrougha2×2ablation: Full(be-
of 4.7 relative to A. These results show that pre-
lief+diagnostics),Belief-only,Diagnostics-only,
dictingthroughexplicitmodelsimprovesaggregate
andNofeedback. Belieffeedbackincludesmodel
accuracy over direct ICL. Once such models are
evidence, posterior weights, and parameter sum-
introduced,however,selectingtherightfamilyand
maries,whilediagnosticsprovidemodel-wisepre-
fitting its parameters become critical. Numerical
dictiveresiduals. Allvariantssharethesameinitial-
parameterfittingandevidence-basedselectionfur-
izationandretainBayesianinferenceandjoint-EIG
therimproveperformanceovertheLLM’sownesti-
experimentaldesign.
matesandchoices. ThismotivatesBMD’sdivision
Figure 6 shows that Full achieves the lowest
oflabor: theLLMproposesfunctionalforms,while
final prediction error on both ChemBench and
thenumericalenginefitsandcomparesthem.
ForceBench, while No feedback performs worst.
Eitherfeedbacktypegenerallyimprovesprediction,
4.4 ThevalueofjointEIG
although their relative contributions vary across
Aninformativeexperimentmaydistinguishcom-
benchmarks. Theseresultssuggestthatnumerical
petingmodelfamilies,refinetheirparameters,or
inference is valuable not only for evaluating ex-
both. Figure 5 compares our Joint EIG acquisi-
isting hypotheses but also for guiding the LLM
tionfunctionagainstModel-onlyEIG,Parameter-
toward better subsequent proposals, supporting
onlyEIG,andRandomdesign(randomselection
BMD’sclosed-loopdesign.
of the next design point x ). Model-only EIG
t+1
andParameter-onlyEIGcorrespondtothetermsin 5 Conclusion
Equation(7).
BMD connects LLM hypothesis generation,
Joint EIG achieves the lowest final prediction
Bayesian model evaluation, and information-
error on both benchmarks. On ChemBench, it
theoretic experimental design. Across four sim-
maintains a clear advantage over the alternatives
ulatedbenchmarks,itimprovesprediction,sample
through much of the later observation budgets.
efficiency, and exact-form recovery. Controlled
On ForceBench, Joint EIG reduces prediction er-
comparisons favor explicit modeling over direct
rorsubstantiallyfasteratintermediatebudgets,al-
ICL,withfurthergainsfromBayesianfittingand
thoughtheothermethodseventuallyapproachits
evidence-basedselection. Acquisitioncomparisons
performance. Theseresultshighlightthebenefitof
favorjointmodel–parameterEIG,whilefeedback
jointlytargetingmodeldiscriminationandparame-
ablationsshowthatreturningnumericalbeliefsand
terrefinement,suggestingthataccountingforboth
diagnosticstotheLLMimprovesdownstreampre-
sources of uncertainty can lead to more effective
diction,reinforcingBMD’sclosed-loopdesign.
experimentaldesigns.
8

Limitations
|     |     |     |     |     |     |     | DavidM.Borth.1975. |     |     | Atotalentropycriterionforthe |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------ | --- | --- | ---------------------------- | --- | --- | --- |
dualproblemofmodeldiscriminationandparameter
Our experiments focus on simulated scientific estimation. JournaloftheRoyalStatisticalSociety:
SeriesB(Methodological),37(1):77–87.
| tasks; validation       |     | in real-world |                     | experimental |     | set- |                            |     |     |     |                     |     |     |
| ----------------------- | --- | ------------- | ------------------- | ------------ | --- | ---- | -------------------------- | --- | --- | --- | ------------------- | --- | --- |
| tingsremainsfuturework. |     |               | Suchevaluationwould |              |     |      |                            |     |     |     |                     |     |     |
|                         |     |               |                     |              |     |      | G.E.P.BoxandW.J.Hill.1967. |     |     |     | Discriminationamong |     |     |
helpassessrobustnessbeyondtheobservationmod-
|                      |     |            |     |            |     |       | mechanisticmodels. |          |     | Technometrics,9(1):57–71. |      |        |         |
| -------------------- | --- | ---------- | --- | ---------- | --- | ----- | ------------------ | -------- | --- | ------------------------- | ---- | ------ | ------- |
| els and experimental |     | conditions |     | considered |     | here. |                    |          |     |                           |      |        |         |
|                      |     |            |     |            |     |       | Tom Brown,         | Benjamin |     | Mann,                     | Nick | Ryder, | Melanie |
BMD’suncertaintyestimatesareconditionalonits
Subbiah,JaredD.Kaplan,PrafullaDhariwal,Arvind
currentfinitecandidatepoolratherthanthespace
Neelakantan,PranavShyam,GirishSastry,Amanda
| of all possible | laws. | Although |     | the | pool | evolves |         |          |     |          |       |               |     |
| --------------- | ----- | -------- | --- | --- | ---- | ------- | ------- | -------- | --- | -------- | ----- | ------------- | --- |
|                 |       |          |     |     |      |         | Askell, | Sandhini |     | Agarwal, | Ariel | Herbert-Voss, |     |
through LLM proposals, discovery still depends Gretchen Krueger, Tom Henighan, Rewon Child,
AdityaRamesh,DanielZiegler,JeffreyWu,Clemens
| on generating | suitable |     | model | families, | and | our |     |     |     |     |     |     |     |
| ------------- | -------- | --- | ----- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
structural-recoveryevaluationcoversonlytargets Winter,and12others.2020. Languagemodelsare
|     |     |     |     |     |     |     | few-shotlearners. |     | InAdvancesinNeuralInformation |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ----------------------------- | --- | --- | --- | --- |
expressibleinthemodelinginterface.
|     |     |     |     |     |     |     | Processing | Systems, |     | volume | 33, | pages 1877–1901. |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | --- | ------ | --- | ---------------- | --- |
CurranAssociates,Inc.
EthicalConsiderations
|     |     |     |     |     |     |     | Steven L. | Brunton, | Joshua | L.  | Proctor, | and | J. Nathan |
| --- | --- | --- | --- | --- | --- | --- | --------- | -------- | ------ | --- | -------- | --- | --------- |
Our experiments are conducted in simulated sci- Kutz.2016. Discoveringgoverningequationsfrom
databysparseidentificationofnonlineardynamical
| entific environments |     | without |     | human | participants. |     |          |             |     |        |          |         |     |
| -------------------- | --- | ------- | --- | ----- | ------------- | --- | -------- | ----------- | --- | ------ | -------- | ------- | --- |
|                      |     |         |     |       |               |     | systems. | Proceedings |     | of the | National | Academy | of  |
WhileBMDaimstoassistscientificdiscovery,au-
Sciences,113(15):3932–3937.
tomaticallygeneratedhypothesesmaybeinaccu-
rate or misleading, potentially leading to incor- Kathryn Chaloner and Isabella Verdinelli. 1995.
|                 |              |     |            |     |     |          | Bayesian | experimental |     | design: | A   | review. | Statisti- |
| --------------- | ------------ | --- | ---------- | --- | --- | -------- | -------- | ------------ | --- | ------- | --- | ------- | --------- |
| rect scientific | conclusions. |     | Real-world |     |     | applica- |          |              |     |         |     |         |           |
calScience,10(3):273–304.
tionsshouldthereforeinvolveindependentvalida-
tionofdiscoveredmodelsandappropriatehuman DeeproChoudhury,SineadWilliamson,AdamGolin´ski,
oversightbeforeconductingconsequentialexperi- NingMiao,FreddieBickfordSmith,MichaelKirch-
| ments. |     |     |     |     |     |     | hof,YizheZhang,andTomRainforth.2026. |     |     |     |     |     | BED- |
| ------ | --- | --- | --- | --- | --- | --- | ------------------------------------ | --- | --- | --- | --- | --- | ---- |
LLM:IntelligentinformationgatheringwithLLMs
|     |     |     |     |     |     |     | andBayesianexperimentaldesign. |     |            |     |             | InTheFourteenth |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------ | --- | ---------- | --- | ----------- | --------------- | --- |
|     |     |     |     |     |     |     | International                  |     | Conference |     | on Learning | Representa-     |     |
References
tions,pages84375–84405.
| Jinheon Baek,        | Sujay | Kumar | Jauhar,        | Silviu | Cucerzan, |           |                    |      |      |                              |                        |     |     |
| -------------------- | ----- | ----- | -------------- | ------ | --------- | --------- | ------------------ | ---- | ---- | ---------------------------- | ---------------------- | --- | --- |
|                      |       |       |                |        |           |           | MilesCranmer.2023. |      |      | Interpretablemachinelearning |                        |     |     |
| andSungJuHwang.2025. |       |       | Researchagent: |        |           | Iterative |                    |      |      |                              |                        |     |     |
|                      |       |       |                |        |           |           | for science        | with | PySR | and                          | SymbolicRegression.jl. |     |     |
researchideagenerationoverscientificliteraturewith arXivpreprintarXiv:2305.01582.
| largelanguagemodels. |     |     | InProceedingsofthe2025 |     |     |     |     |     |     |     |     |     |     |
| -------------------- | --- | --- | ---------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ConferenceoftheNationsoftheAmericasChapterof
|                                            |     |     |     |     |     |     | Pierre Del | Moral,     | Arnaud | Doucet, |                 | and Ajay | Jasra.  |
| ------------------------------------------ | --- | --- | --- | --- | --- | --- | ---------- | ---------- | ------ | ------- | --------------- | -------- | ------- |
| theAssociationforComputationalLinguistics: |     |     |     |     |     | Hu- |            |            |        |         |                 |          |         |
|                                            |     |     |     |     |     |     | 2006.      | Sequential |        | monte   | carlo samplers. |          | Journal |
manLanguageTechnologies,NAACL2025-Volume
|     |     |     |     |     |     |     | oftheRoyalStatisticalSociety: |     |     |     | SeriesB(Statistical |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------- | --- | --- | --- | ------------------- | --- | --- |
1: Long Papers, Albuquerque, New Mexico, USA, Methodology),68(3):411–436.
April29-May4,2025,pages6709–6738.Associa-
tionforComputationalLinguistics.
|     |     |     |     |     |     |     | Justin Domke. |           | 2025.       | Large | language   | Bayes. | In Ad-   |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --------- | ----------- | ----- | ---------- | ------ | -------- |
|     |     |     |     |     |     |     | vances        | in Neural | Information |       | Processing |        | Systems, |
FreddieBickfordSmith,AndreasKirsch,SebastianFar- volume 38, pages 7149–7211. Curran Associates,
| quhar,YarinGal,AdamFoster,andTomRainforth. |     |     |     |     |     |     | Inc. |     |     |     |     |     |     |
| ------------------------------------------ | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
2023. Prediction-orientedbayesianactivelearning.
InProceedingsofthe26thInternationalConference
KanishkGandhi,MichaelY.Li,LyleGoodyear,Agam
onArtificialIntelligenceandStatistics,volume206
|     |     |     |     |     |     |     | Bhatia, | Louise | Li, | Aditi Bhaskar, |     | Mohammed | Za- |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------ | --- | -------------- | --- | -------- | --- |
ofProceedingsofMachineLearningResearch,pages man, and Noah D. Goodman. 2025. BoxingGym:
7331–7348.PMLR. Benchmarking progress in automated experimen-
|                   |     |                                |     |     |     |     | tal design | and | model | discovery. |     | arXiv | preprint |
| ----------------- | --- | ------------------------------ | --- | --- | --- | --- | ---------- | --- | ----- | ---------- | --- | ----- | -------- |
| DavidM.Blei.2014. |     | Build,compute,critique,repeat: |     |     |     |     |            |     |       |            |     |       |          |
arXiv:2501.01540.
| Data analysis | with | latent | variable | models. |     | Annual |     |     |     |     |     |     |     |
| ------------- | ---- | ------ | -------- | ------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
ReviewofStatisticsandItsApplication,1:203–232. Rushil Gupta, Jason Hartford, and Bang Liu. 2025.
|     |     |     |     |     |     |     | LLMs | for Bayesian |     | optimization |     | in scientific | do- |
| --- | --- | --- | --- | --- | --- | --- | ---- | ------------ | --- | ------------ | --- | ------------- | --- |
Daniil A. Boiko, Robert MacKnight, Ben Kline, and mains: Arewethereyet? InFindingsoftheAssoci-
GabeGomes.2023. Autonomouschemicalresearch ationforComputationalLinguistics: EMNLP2025,
withlargelanguagemodels. Nature,624(7992):570– pages15482–15510,Suzhou,China.Associationfor
| 578. |     |     |     |     |     |     | ComputationalLinguistics. |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- | --- |
9

WilliamJ.Hill,WilliamG.Hunter,andDeanW.Wich- Tom Rainforth, Adam Foster, Desi R. Ivanova, and
ern.1968. Ajointdesigncriterionforthedualprob- Freddie Bickford Smith. 2024. Modern Bayesian
lemofmodeldiscriminationandparameterestima- experimentaldesign. StatisticalScience,39(1):100–
| tion. Technometrics,10(1):145–160. |     |     |     |     |     | 114.       |                 |     |     |              |     |     |
| ---------------------------------- | --- | --- | --- | --- | --- | ---------- | --------------- | --- | --- | ------------ | --- | --- |
|                                    |     |     |     |     |     | Bernardino | Romera-Paredes, |     |     | Mohammadamin |     |     |
JenniferA.Hoeting,DavidMadigan,AdrianE.Raftery,
andChrisT.Volinsky.1999. Bayesianmodelaverag- Barekatain, Alexander Novikov, Matej Balog,
ing: Atutorial. StatisticalScience,14(4):382–417. M.PawanKumar,EmilienDupont,FranciscoJ.R.
|     |     |     |     |     |     | Ruiz, JordanS.Ellenberg, |     |     |     | PengmingWang, |     | Omar |
| --- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | ------------- | --- | ---- |
Sanchit Kabra, Nikhil Abhyankar, Saaketh Desai, Fawzi,PushmeetKohli,andAlhusseinFawzi.2024.
Prasad Iyer, and Chandan K. Reddy. 2026. LLM- Mathematicaldiscoveriesfromprogramsearchwith
Nature,625(7995):468–475.
AutoSciLab: Closed-loop scientific discovery via largelanguagemodels.
| activeexperimentationwithLLMs. |     |     |     | arXivpreprint |     |                                  |     |     |     |     |                 |     |
| ------------------------------ | --- | --- | --- | ------------- | --- | -------------------------------- | --- | --- | --- | --- | --------------- | --- |
|                                |     |     |     |               |     | MichaelSchmidtandHodLipson.2009. |     |     |     |     | Distillingfree- |     |
arXiv:2605.24043.
|                                      |     |     |     |           |     | formnaturallawsfromexperimentaldata. |     |     |     |     |     | Science, |
| ------------------------------------ | --- | --- | --- | --------- | --- | ------------------------------------ | --- | --- | --- | --- | --- | -------- |
| RobertE.KassandAdrianE.Raftery.1995. |     |     |     | Bayesfac- |     | 324(5923):81–85.                     |     |     |     |     |     |          |
tors. JournaloftheAmericanStatisticalAssociation,
90(430):773–795. Parshin Shojaee, Kazem Meidani, Shashank Gupta,
AmirBaratiFarimani,andChandanK.Reddy.2025.
LLM-SR:Scientificequationdiscoveryviaprogram-
PatrickW.Langley,HerbertA.Simon,GaryBradshaw,
|                      |     |                          |     |     |     | mingwithlargelanguagemodels. |     |     |     | InTheThirteenth |     |     |
| -------------------- | --- | ------------------------ | --- | --- | --- | ---------------------------- | --- | --- | --- | --------------- | --- | --- |
| andJanM.Zytkow.1987. |     | ScientificDiscovery:Com- |     |     |     |                              |     |     |     |                 |     |     |
putationalExplorationsoftheCreativeProcess. MIT International Conference on Learning Representa-
| Press. |     |     |     |     |     | tions. |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
MichaelY.Li,EmilyFox,andNoahGoodman.2024. StefanWahl,RaphaelaSchenk,AliFarnoud,JakobH.
|     |     |     |     |     |     | Macke, | and Daniel | Gedon. |     | 2026. | A probabilistic |     |
| --- | --- | --- | --- | --- | --- | ------ | ---------- | ------ | --- | ----- | --------------- | --- |
Automatedstatisticalmodeldiscoverywithlanguage
|         |                |        |      |               |     | frameworkforLLM-basedmodeldiscovery. |     |     |     |     |     | arXiv |
| ------- | -------------- | ------ | ---- | ------------- | --- | ------------------------------------ | --- | --- | --- | --- | --- | ----- |
| models. | In Proceedings | of the | 41st | International |     |                                      |     |     |     |     |     |       |
preprintarXiv:2602.18266.
| Conference | on Machine | Learning, | volume |     | 235 of |     |     |     |     |     |     |     |
| ---------- | ---------- | --------- | ------ | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
ProceedingsofMachineLearningResearch,pages
|     |     |     |     |     |     | Hanchen | Wang, | Tianfan | Fu, | Yuanqi | Du, | Wenhao |
| --- | --- | --- | --- | --- | --- | ------- | ----- | ------- | --- | ------ | --- | ------ |
27791–27807.PMLR.
|                         |                            |                      |     |     |     | Gao, Kexin    | Huang,      |                 | Ziming   | Liu,    | Payal        | Chandak, |
| ----------------------- | -------------------------- | -------------------- | --- | --- | --- | ------------- | ----------- | --------------- | -------- | ------- | ------------ | -------- |
|                         |                            |                      |     |     |     | ShengchaoLiu, |             | PeterVanKatwyk, |          |         | AndreeaDeac, |          |
| D.V.Lindley.1956.       | Onameasureoftheinformation |                      |     |     |     |               |             |                 |          |         |              |          |
|                         |                            |                      |     |     |     | Anima         | Anandkumar, |                 | Karianne | Bergen, |              | Carla P. |
| providedbyanexperiment. |                            | TheAnnalsofMathemat- |     |     |     |               |             |                 |          |         |              |          |
Gomes,ShirleyHo,PushmeetKohli,JoanLasenby,
icalStatistics,27(4):986–1005.
|     |     |     |     |     |     | JureLeskovec, |     | Tie-YanLiu, |     | ArjunManrai, |     | and11 |
| --- | --- | --- | --- | --- | --- | ------------- | --- | ----------- | --- | ------------ | --- | ----- |
ChrisLu,CongLu,RobertTjarkoLange,JakobFoer- others.2023. Scientificdiscoveryintheageofartifi-
ster,JeffClune,andDavidHa.2024. TheAIscien- cialintelligence. Nature,620(7972):47–60.
tist: Towardsfullyautomatedopen-endedscientific
|            |                                |     |     |     |     | Matt L. Wiemann, |     | Lindsay        |     | M. Smith, | Peter  | Mel-   |
| ---------- | ------------------------------ | --- | --- | --- | --- | ---------------- | --- | -------------- | --- | --------- | ------ | ------ |
| discovery. | arXivpreprintarXiv:2408.06292. |     |     |     |     |                  |     |                |     |           |        |        |
|            |                                |     |     |     |     | chior, Siddharth |     | Mishra-Sharma, |     |           | Andrew | Gordon |
Wilson,PavelIzmailov,andCarolinaCuesta-Lázaro.
| J.M.McGree.2017. | Developmentsofthetotalentropy |              |     |             |      |                        |     |            |              |     |       |          |
| ---------------- | ----------------------------- | ------------ | --- | ----------- | ---- | ---------------------- | --- | ---------- | ------------ | --- | ----- | -------- |
|                  |                               |              |     |             |      | 2026. DiscoverPhysics: |     |            | Benchmarking |     |       | LLMs for |
| utility function | for the                       | dual purpose |     | of model    | dis- |                        |     |            |              |     |       |          |
|                  |                               |              |     |             |      | out-of-the-box         |     | scientific | thinking.    |     | arXiv | preprint |
| crimination      | and parameter                 | estimation   |     | in Bayesian |      |                        |     |            |              |     |       |          |
ComputationalStatistics&DataAnalysis, arXiv:2605.26087. Version2,August31,2026.
design.
113:207–225.
ZonglinYang,XinyaDu,JunxianLi,JieZheng,Sou-
|               |       |                 |     |        |      | janya Poria, | and | Erik | Cambria. | 2024. |     | Large lan- |
| ------------- | ----- | --------------- | --- | ------ | ---- | ------------ | --- | ---- | -------- | ----- | --- | ---------- |
| Kevin Murphy. | 2026. | Model discovery |     | agent: | LLM- |              |     |      |          |       |     |            |
guagemodelsforautomatedopen-domainscientific
assistedbayesianexperimentdesignfordata-efficient
|           |                |       |         |     |       | hypotheses | discovery. |     | In Findings |     | of the | Associa- |
| --------- | -------------- | ----- | ------- | --- | ----- | ---------- | ---------- | --- | ----------- | --- | ------ | -------- |
| discovery | of mechanistic | world | models. |     | arXiv |            |            |     |             |     |        |          |
tionforComputationalLinguistics:ACL2024,pages
| preprint | arXiv:2608.09696. |     |         |              |     |              |     |          |                         |     |     |     |
| -------- | ----------------- | --- | ------- | ------------ | --- | ------------ | --- | -------- | ----------------------- | --- | --- | --- |
|          |                   |     | Version | 5; versioned |     |              |     |          |                         |     |     |     |
|          |                   |     |         |              |     | 13545–13565, |     | Bangkok, | Thailand.Associationfor |     |     |     |
protocolcomparison.
ComputationalLinguistics.
WasuTopPiriyakulkij,CassidyLangenfeld,TuanAnh
|                        |     |                     |     |     |     | Tianshi Zheng, |         | Kelvin  | Kiu-Wai | Tam,        | Newt | Hue-      |
| ---------------------- | --- | ------------------- | --- | --- | --- | -------------- | ------- | ------- | ------- | ----------- | ---- | --------- |
| Le,andKevinEllis.2024. |     | Doingexperimentsand |     |     |     |                |         |         |         |             |      |           |
|                        |     |                     |     |     |     | Nam K.         | Nguyen, | Baixuan |         | Xu, Zhaowei |      | Wang, Ji- |
revisingruleswithnaturallanguageandprobabilis-
ayangCheng,HongTingTsang,WeiqiWang,Jiaxin
| tic reasoning. | In Advances | in  | Neural | Information |     |     |     |     |     |     |     |     |
| -------------- | ----------- | --- | ------ | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
Bai,TianqingFang,YangqiuSong,GinnyY.Wong,
ProcessingSystems,volume37,pages53102–53137.
|     |     |     |     |     |     | andSimonSee.2026. |     |     | NewtonBench: |     | Benchmark- |     |
| --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | ------------ | --- | ---------- | --- |
CurranAssociates,Inc.
|                 |        |            |        |          |     | ing generalizable |                                        | scientific |     | law discovery |     | in LLM |
| --------------- | ------ | ---------- | ------ | -------- | --- | ----------------- | -------------------------------------- | ---------- | --- | ------------- | --- | ------ |
|                 |        |            |        |          |     | agents.           | InTheFourteenthInternationalConference |            |     |               |     |        |
| Ben Prystawski, | Kushin | Mukherjee, | Daniel | Wurgaft, |     |                   |                                        |            |     |               |     |        |
onLearningRepresentations.
LinasNasvytis,MichaelY.Li,NoahD.Goodman,
| and Michael | C. Frank. | 2026. | auto-psych: |     | Au- |     |     |     |     |     |     |     |
| ----------- | --------- | ----- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
tomatingthescienceofmindusingagent-driventhe-
| orydiscoveryandexperimentation. |     |     |     | arXivpreprint |     |     |     |     |     |     |     |     |
| ------------------------------- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
arXiv:2606.26460.
10

A ExperimentalProtocolandMetrics poser. InBMD’sdiscoveryruns, allinitialcandi-
dates are LLM proposals; assigning a canonical
Tasks, runs, and observation counts. A task
cataloguenametoamatchingexpressiondoesnot
specifies a generating mechanism; a world also
insert that expression. The fixed-pool diagnostic
fixesitsparametersandobservationprocess. Arun
in Section 4.3 is the explicit exception: it inserts
is one execution with a particular seed. Table 3
theGTfamilytoseparatemodelevaluationfrom
liststhetasksetsforthesequentialpredictionand
candidate-generationsuccess.
recoveryexperimentsinSections4.1and4.2. The
shared-candidatestudyinSection4.3usesasepa- Baselineinterfacesandschedules. Allmethods
rate 217-run cohort, specified in Appendix D; its use Claude Opus 5.5 for their LLM calls. LLM-
runcountsshouldnotbesubstitutedforthoseofthe AutoSciLab uses an every-round variant for pre-
sequentialexperiments. ChemBench,ForceBench, dictivecurves: oneexperimentandoneequation-
and NewtonBench keep each task’s law and con- learning step per round, with the same LLM
stants fixed across seeds. BoxingGym instead and reasoning effort as BMD. It follows the
drawsparametersforeachtask–seedworld. Seeds sameanonymizationandmetadatapolicydescribed
controlnumericalrandomnessand,whererandom- above: inparticular,itdoesnotreceivenativevari-
ized,initialobservations. Thethreestandardseeds able names or chemical task metadata on Chem-
are 31, 37, and 41; BoxingGym uses 31, 41, and Bench. ItsNewtonBenchrecoverycurveusesthe
47 for peregrines and 43, 53, and 61 for survival. releasedschedule,withthefirstlawatn = 16.
Theperegrinessubstitutionavoidsdegenerateini- TheForceBenchcomparisonsusethererunwith
tialdata. a common information and observation interface
Withn 0 initialobservationsandtadditionalre- forBMD,directICL,LLM-AutoSciLab,andDP-
sponses, the plotted count is n = n 0 + t. One Agent. Allreceivethesamephysicaltaskmetadata
ForceBenchtrajectorycountsasoneobservation, anddesignconstraints,observetrajectoriesthrough
not one observation per time point. Repeated de- the same interface, and are evaluated using the
signs generate fresh noise on BoxingGym and sametargetsandscorer. Eachtrajectorycountsas
ForceBench,butreturnthesameresponseonChem- oneobservationforeverymethod. Theagentsmay
BenchandNewtonBench,whosenoiseisadeter- choose different designs and hence observe dif-
ministic function of the input. These simulator ferentresponses,buttheydonotreceivedifferent
rulesdifferfromtheconditional-independenceas- typesofexperimentalmeasurements.
sumptionusedfornumericalfitting. Box’sApprenticeonBoxingGymandDP-Agent
onForceBenchalsouseevery-roundvariants. Di-
Informationsuppliedtotheagents. BMDand
rect ICL chooses experimental designs from its
all baselines receive the same numerical ranges
observation history and receives separate predic-
of the design variables, with variable names
tion requests at each observation count; these
anonymizedonallfourbenchmarks. Taskdescrip-
requests do not change that history. Different
tionsandsemanticmetadataarewithheldonChem-
experiment-selectionpoliciesarepartofthecom-
Bench, BoxingGym, and NewtonBench; BMD’s
parison, whereas Section 4.3 holds the realized
modelinginterfaceremainsavailable. ForceBench
observations and candidate families fixed across
istheexceptiontometadatawithholding: allmeth-
methods.
odsretainthesamephysicaltaskmetadatatopre-
servetheintendedbenchmarksetting,whilevari-
Prediction targets. Let Q be the empirical dis-
able identifiers remain anonymized. There, the
tributionofevaluationinputs,h(x)theevaluation
interface identifies separation, elapsed time, and
target, and µ (x) the prediction after n observa-
(cid:98)n
inertial mass, and specifies how a force expres-
tions. Fornonnegativetargets,
sion produces trajectories. For position vector r,
thedeclaredaccelerationis−f /X alongr/∥r∥, E [(log(1+µ )−log(1+h))2]
m 3 Q (cid:98)n
nMSLE = .
where f m is the proposed expression and X 3 is Q Var Q [log(1+h)]
the inertial-mass input. The initial position and (9)
velocityandthevelocity-Verletgrid(∆t = 0.005) ThenMSEdividesthemeansquarederrorbythe
aresupplied. Eachtrajectorycontainstwocoordi- benchmark’sfixedvariancenormalizer,averaging
nates at ten measurement times. No world name, overtheprescribedcoordinatesandtimepointsfor
forcelaw,orlawcatalogueissuppliedtothepro- trajectories. Normalizersarespecifictothetarget
11

Table3: Mainexperimentaltasksandbudgets. Structuralrecoveryusesonlytargetsrepresentableintheinterface;
| predictiveevaluationretainsalltasks. |     |           |     | Eachtaskhasthreeseeds. |           |     |     |     |            |     |             |     |     |
| ------------------------------------ | --- | --------- | --- | ---------------------- | --------- | --- | --- | --- | ---------- | --- | ----------- | --- | --- |
|                                      |     | ChemBench |     |                        | BoxingGym |     |     |     | ForceBench |     | NewtonBench |     |     |
Tasks Michaelis–Menten, Death,dugongs, Gravity,Yukawa, Magneticforce,Fourier,
productinhibition, hyperbolic,peregrines, Coulomb(easy), Snell,radioactivedecay,
|     |     | ping-pong;each   |     |     | survival |     |     |     | oscillator,extra |     | Malus,soundspeed,    |     |     |
| --- | --- | ---------------- | --- | --- | -------- | --- | --- | --- | ---------------- | --- | -------------------- | --- | --- |
|     |     | easy/medium/hard |     |     |          |     |     |     | dimensions       |     | Hooke,Bose–Einstein, |     |     |
heattransfer(medium)
| BMDruns               |     | 27      |     |     | 15      |     |     |     | 15      |     | 27      |     |     |
| --------------------- | --- | ------- | --- | --- | ------- | --- | --- | --- | ------- | --- | ------- | --- | --- |
| Recoveryruns          |     | 27      |     |     | 12      |     |     |     | 9       |     | 24      |     |     |
| n 0 /additional/final |     | 3/30/33 |     |     | 2/30/32 |     |     |     | 2/16/18 |     | 4/30/34 |     |     |
n
Designspace 7continuousreaction Task-specific; 2continuousparameters Task-specificcontinuous
in[0.1,10]2
|     |     | conditions |     |     | hyperbolichas3integer |     |     |     |     |     | inputs |     |     |
| --- | --- | ---------- | --- | --- | --------------------- | --- | --- | --- | --- | --- | ------ | --- | --- |
inputs,survivala
discretepatientmenu
Predictionscored Afterproposals Beforeproposals Beforeproposals Afterproposals
| andevaluationset. |     |     |     |     |     |     | simulatorcalls. |     |     |     |     |     |     |
| ----------------- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- |
ChemBenchevaluatesthenoise-freeobservation
|           |     |                                |     |     |     |     | Curveaggregation.              |     |     |     | Formethoda, | lete          | (n)   |
| --------- | --- | ------------------------------ | --- | --- | --- | --- | ------------------------------ | --- | --- | --- | ----------- | ------------- | ----- |
| meang⋆(x) | =   | f⋆(x)s(T,pH),includingenviron- |     |     |     |     |                                |     |     |     |             |               | a,j,s |
|           |     |                                |     |     |     |     | betheerroroftaskjandseeds,andS |     |     |     |             | j itsincluded |       |
mentaleffectss,ratherthantheprimarykineticlaw
|     |     |     |     |     |     |     | seeds. | WithJ |     | tasks,define |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | ----- | --- | ------------ | --- | --- | --- |
f⋆
| alone. | BoxingGym |     | uses | noise-free | response- |     |     |     |     |     |     |     |     |
| ------ | --------- | --- | ---- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
1
| mean nMSE,                                 |     | including | survival. | NewtonBench |     |     |     |       |     | (cid:88) |           |     |     |
| ------------------------------------------ | --- | --------- | --------- | ----------- | --- | --- | --- | ----- | --- | -------- | --------- | --- | --- |
|                                            |     |           |           |             |     |     |     | ℓ (n) | =   |          | loge (n), |     |     |
|                                            |     |           |           |             |     |     |     | a,j   | |S  | |        | a,j,s     |     |     |
| evaluatesitsnoise-freegoverninglawbynMSLE. |     |           |           |             |     |     |     |       |     | j        |           |     |     |
s∈Sj
ChemBenchandNewtonBenchuse256fixedeval-
J
|                                            |     |     |     |     |     |     |     |        | 1   | (cid:88) |      |     |      |
| ------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | ------ | --- | -------- | ---- | --- | ---- |
| uationinputspertask,sharedacrossmethodsand |     |     |     |     |     |     |     | ℓ¯ (n) | =   | ℓ        | (n), |     |      |
|                                            |     |     |     |     |     |     |     | a      |     | a,j      |      |     | (11) |
| seeds. BoxingGymdraws256inputsperworldand  |     |     |     |     |     |     |     |        | J   |          |      |     |      |
j=1
| excludesobserveddesigns. |     |     | ForceBenchevaluates |     |     |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
J
|     |     |     |     |     |     |     |     |     |     | 1 (cid:88) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- |
trajectory nMSE on six fixed parameter settings, v (n) = Var [loge (n)].
|                 |                                      |     |                           |     |     |     |                 | a   | J2  |      | s∈Sj            | a,j,s |          |
| --------------- | ------------------------------------ | --- | ------------------------- | --- | --- | --- | --------------- | --- | --- | ---- | --------------- | ----- | -------- |
| p ∈ {3,4,5}andp |                                      |     | ∈ {3,5},insidetheacquisi- |     |     |     |                 |     |     |      |                 |       |          |
| 1               |                                      |     | 2                         |     |     |     |                 |     |     | j=1  |                 |       |          |
| tionbox.        | Thesesettingsareourevaluationset,not |     |                           |     |     |     |                 |     |     |      |                 |       | √        |
|                 |                                      |     |                           |     |     |     | Linesshowexp(ℓ¯ |     |     |      | bandsshowexp(ℓ¯ |       |          |
|                 |                                      |     |                           |     |     |     |                 |     |     | a ); |                 | a     | ± v a ). |
thebenchmark’sthreestandardscoringdesigns;the
|     |     |     |     |     |     |     | Variance |     | is the | sample | variance within | each | task |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | ------ | ------ | --------------- | ---- | ---- |
normalizeristhebenchmark’sper-worldvariance
|     |     |     |     |     |     |     | (zeroforasingleincludedseed). |     |     |     | Thesebandssum- |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------- | --- | --- | --- | -------------- | --- | --- |
constant,withafixedscoringseed.
marizeseeddispersion,notconfidenceintervalsfor
| Thetargetsmatter: |       |                  | lowobservation-meanerror |          |         |           |                                              |        |               |     |                           |              |        |
| ----------------- | ----- | ---------------- | ------------------------ | -------- | ------- | --------- | -------------------------------------------- | ------ | ------------- | --- | ------------------------- | ------------ | ------ |
|                   |       |                  |                          |          |         |           | pairedimprovements.                          |        |               |     | Eachplottedpointrequiresa |              |        |
| need not          | imply | low              | primary-law              | error.   | For     | u =       |                                              |        |               |     |                           |              |        |
|                   |       |                  |                          |          |         |           | predictionfromeveryincludedrun.              |        |               |     |                           | AutoSciLab’s |        |
| log(1+f⋆),v       |       | = log(1+g⋆),andv |                          | =        | log(1+µ | ),        |                                              |        |               |     |                           |              |        |
|                   |       |                  |                          | (cid:98) |         | (cid:98)n |                                              |        |               |     |                           |              |        |
|                   |       |                  |                          |          |         |           | curves                                       |        | can therefore |     | begin after the           | initial      | obser- |
| E (v−u)2          |       | E                | (v−v)2+E                 | (v−u)2   |         |           |                                              |        |               |     |                           |              |        |
|                   |       | =                |                          |          |         |           | vationbudgetbecauseitneedsadditionalobserva- |        |               |     |                           |              |        |
| Q (cid:98)        |       | Q                | (cid:98)                 | Q        |         |           |                                              |        |               |     |                           |              |        |
|                   |       |                  |                          |          |         | (10)      | tions                                        | before | proposing     |     | its first executable      |              | model. |
|                   |       | +2E              | [(v−v)(v−u)].            |          |         |           |                                              |        |               |     |                           |              |        |
Q (cid:98)
Thefixed-poolcomparisoninsteadusesthenormal-
Thecrosstermcanhaveeithersign;AppendixH izationandaggregationinAppendixD.
givesaconcreteexample. AtthefirstForceBenchobservationbudget,pre-
dictionsusethefittedinitialLLMproposalsbefore
| Evaluationtiming.         |            |     | Predictionusesthestatein |        |      |         |                                  |      |                |     |                          |             |     |
| ------------------------- | ---------- | --- | ------------------------ | ------ | ---- | ------- | -------------------------------- | ---- | -------------- | --- | ------------------------ | ----------- | --- |
|                           |            |     |                          |        |      |         | anyadaptiveexperimentisselected. |      |                |     |                          | Performance |     |
| Table 3;                  | structural |     | recovery                 | always | uses | the re- |                                  |      |                |     |                          |             |     |
|                           |            |     |                          |        |      |         | at                               | that | point reflects |     | the initial observations |             | and |
| tainedpoolafterproposals. |            |     | Bothareevaluatedin-      |        |      |         |                                  |      |                |     |                          |             |     |
fittedpool,notaneffectofanEIG-selectedexperi-
dependentlyateachobservationcount,notasbest-
ment.
| so-far scores. |     | Ground-truth |     | forms | are excluded |     |     |     |     |     |     |     |     |
| -------------- | --- | ------------ | --- | ----- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
from the discovery loop, and held-out evaluation Missingandearly-terminatedruns. BMDand
responsesareexcludedfromallfittinganddesign. ICLuseallrunsinTable3. AutoSciLab’spredic-
The GT-containing diagnostic is specified sepa- tive curves use 26/27 ChemBench and 8/15 Box-
ratelyinAppendixD.Hypotheticalacquisitionre- ingGym runs; Box’s Apprentice uses 10/15 Box-
sponsescomefromthefittedmodel,notadditional ingGym runs. All plotted methods use the full
12

ForceBench and NewtonBench sets. The exclu- fitsretaintheirfailurereasonsratherthanreceiving
| sionsare:     |     |           |     |           |         | anartificialevidencevalue. |     |     |     |     |                 |     |
| ------------- | --- | --------- | --- | --------- | ------- | -------------------------- | --- | --- | --- | --- | --------------- | --- |
| • AutoSciLab: |     | ChemBench |     | ping-pong | medium, |                            |     |     |     |     |                 |     |
|               |     |           |     |           |         | Proposalandpoolsettings.   |     |     |     |     | Theproposeruses |     |
seed37;BoxingGymdeath(allthreeseeds),sur-
|     |     |     |     |     |     | Claude | Opus | 5.5 | with | medium | reasoning | effort, |
| --- | --- | --- | --- | --- | --- | ------ | ---- | --- | ---- | ------ | --------- | ------- |
vival61(firstlawtoolate),hyperbolic31(over-
|     |     |     |     |     |     | 16,000 | output | tokens, |     | and a 120-second |     | timeout. |
| --- | --- | --- | --- | --- | --- | ------ | ------ | ------- | --- | ---------------- | --- | -------- |
flow),andperegrines31/41(nofinitevalues).
SDKretriesaredisabled;avalidationfailureper-
| • Box’sApprentice: |     |     | death41,dugongs31,andall |     |     |                    |     |     |                              |     |     |     |
| ------------------ | --- | --- | ------------------------ | --- | --- | ------------------ | --- | --- | ---------------------------- | --- | --- | --- |
|                    |     |     |                          |     |     | mitsonerepairturn. |     |     | Initializationrequests12can- |     |     |     |
threehyperbolicruns;hyperbolic31terminated
|     |     |     |     |     |     | didatesandpermitstworefillwaves. |     |     |     |     | Laterrounds |     |
| --- | --- | --- | --- | --- | --- | -------------------------------- | --- | --- | --- | --- | ----------- | --- |
atitscostcap.
|     |     |     |     |     |     | request | three | candidates |     | without | refill. | The pool |
| --- | --- | --- | --- | --- | --- | ------- | ----- | ---------- | --- | ------- | ------- | -------- |
Thussomecurvessummarizedifferenttask–seed
retainsupto12validfittedmodelfamiliesbyevi-
sets. FiveNewtonBenchAutoSciLabrunsstopped
|                         |     |     |             |     |             | dence,withequalfamily-levelpriorweights. |     |     |     |     |     | Every |
| ----------------------- | --- | --- | ----------- | --- | ----------- | ---------------------------------------- | --- | --- | --- | --- | --- | ----- |
| with a confidence-based |     |     | termination |     | after 12–20 |                                          |     |     |     |     |     |       |
fifthround,theproposermaynominateuptotwo
observations(Snell31,Malus31,soundspeed37,
retiredcandidates;eachisrefittedfromitsoriginal
| Hooke | 31/37); | their | last law is | carried | to n = 34 |     |     |     |     |     |     |     |
| ----- | ------- | ----- | ----------- | ------- | --------- | --- | --- | --- | --- | --- | --- | --- |
prioronallcurrentdatabeforecompetingforreten-
| forpredictiveevaluation. |     |     | CrashedBMDrunswere |     |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
tion. Allfailedproposalsandretirementsremain
rerununderthesameseedwiththecauserecorded.
inthearchive.
Missingpredictionswerenotassignedzeroerror.
Proposalrejection,fitfailure,andunavailableagent Role priors and observation models. Chem-
predictionsarerecordedseparately. Bench and BoxingGym’s death, dugongs, pere-
grines,andsurvivaltasksuseindependentdefault
Theavailable-runcountsaboveconcernthese-
| quentialexperimentsonly. |     |     | The90/27/30/70runsin |     |     | rolepriors: |     |     |     |     |     |     |
| ------------------------ | --- | --- | -------------------- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- |
Table2belongtotheseparatefixed-pooldiagnos-
N(0,22),
|     |     |     |     |     |     |     |     | θ intercept | ∼   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- |
tic;theyarenotareviseddenominatorforFigures2
|       |     |     |     |     |     |     |     | θ      | ∼ N(0,1), |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | ------ | --------- | --- | --- | --- |
| and3. |     |     |     |     |     |     |     | signed |           |     |     |     |
(12)
|     |     |     |     |     |     |     |     | θ   | ∼ LogNormal(0,1), |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | --- |
positive
B NumericalImplementation
|     |     |     |     |     |     |     |     | θ shape | ∼ Gamma(2,1). |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------------- | --- | --- | --- |
Modelrepresentationandvalidation. Eachcan- Gamma uses shape and rate. NewtonBench
didatespecifiesafunctionalexpressionanditsco-
|     |     |     |     |     |     | and | BoxingGym’s |     | hyperbolic |     | task | use a wide |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ---------- | --- | ---- | ---------- |
efficientrolesanddomains. AsinSection3.1,the N(0,42), N(0,22),
|     |     |     |     |     |     | prior: | intercept |     |     | signed |     | pos- |
| --- | --- | --- | --- | --- | --- | ------ | --------- | --- | --- | ------ | --- | ---- |
observation-distribution family is fixed for each itive LogNormal(0,2), and shape Gamma(2, 1).
2
| task;itisnotahypothesis-searchdimension. |     |     |     |     | The |     |     |     |     |     |     |     |
| ---------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ForceBenchusesthetwopriorsinTable4.
taskinterfacesuppliesthislikelihoodandthelink
|     |     |     |     |     |     |     | For a LogNormal |     | response, |     | let η m | be the log- |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --------- | --- | ------- | ----------- |
or forward model. Prediction uses the response- linkexpressionands theresponseunitcomputed
0
| space conditional |     | mean, | not | the raw | expression | fromD | .   | Then |     |     |     |     |
| ----------------- | --- | ----- | --- | ------- | ---------- | ----- | --- | ---- | --- | --- | --- | --- |
0
| when the                                      | link       | is nonlinear. | ChemBench,   |     | Boxing-    |     |                  |     |                |     |      |      |
| --------------------------------------------- | ---------- | ------------- | ------------ | --- | ---------- | --- | ---------------- | --- | -------------- | --- | ---- | ---- |
|                                               |            |               |              |     |            |     | µ (x;θ           | )   | = s exp{η      |     | (x;θ | )},  |
| Gym,andNewtonBenchallow+,−,×,/,∗∗and          |            |               |              |     |            |     | m                | m   | 0              | m   | m    |      |
| exp, log,                                     | sqrt,      | tanh,         | square,      |     | and power, |     |                  |     | Y | x,θ        | ,m  |      |      |
|                                               |            |               |              |     |            |     |                  |     |                | m   |      | (13) |
| withatmostsixexpressioncoefficientsandfifteen |            |               |              |     |            |     |                  |     |                | −σ2 |      |      |
|                                               |            |               |              |     |            |     | ∼ LogNormal(logµ |     |                |     | /2,σ | ),   |
|                                               |            |               |              |     |            |     |                  |     |                | m   | m    | m    |
| operators.                                    | ForceBench |               | additionally |     | allows cos |     |                  |     |                |     |      |      |
|                                               |            |               |              |     |            |     |                  | σ ∼ | HalfNormal(1). |     |      |      |
m
| and sin, | but | its engine | enforces | three | free con- |     |     |     |     |     |     |     |
| -------- | --- | ---------- | -------- | ----- | --------- | --- | --- | --- | --- | --- | --- | --- |
stantsandtenoperators. Noiseparametersarenot Hereµ istheresponsemean,notthemedian. The
m
countedasexpressioncoefficients. responseunitistheinitialsamplemeanonChem-
Validationcheckssyntax,coefficientroles,con- Bench and BoxingGym’s positive-response path,
sistency with the fixed task likelihood, and finite and the initial geometric mean on NewtonBench.
predictionsunder64priordraws(onBoxingGym, Itremainsfixed,soevidenceisconditionalonthis
| at 16 probe | inputs). |     | Canonicalization |     | normal- | initialcalibration. |     |     |     |     |     |     |
| ----------- | -------- | --- | ---------------- | --- | ------- | ------------------- | --- | --- | --- | --- | --- | --- |
izes expression syntax, roles, and family, includ- ChemBench and NewtonBench use the fixed
ingequivalentpowernotations. ForceBenchalso LogNormalobservationfamily. BoxingGymuses
checksnumericalduplicatesonaprobegrid. These thelikelihoodassignedtoeachtask; ForceBench
online duplicate tests are not the full structural usesthetask’sfixedlikelihoodontrajectorycoordi-
judgeofAppendixC.Rejectedproposalsandfailed nates. Candidatesdonotchangethisdistributional
13

Table4: Benchmark-specificsettingsforthemainBMDruns. CommonproposalandSMCsettingsaregiveninthe
text. AppendicesEandFspecifyanalysis-specificdifferences.
|     |     | ChemBench |     | BoxingGym |     | ForceBench |     |     | NewtonBench |     |     |
| --- | --- | --------- | --- | --------- | --- | ---------- | --- | --- | ----------- | --- | --- |
Initialdata 3fixeddesigns 2randomdesigns 2trajectories 4randomdesigns
Coefficientprior Default Default;hyperbolic: SignedN(0,1); Wide
|     |     |     |     | wide |     | positive |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | -------- | --- | --- | --- | --- | --- |
LogNormal(0,1)
Observationfamily FixedLogNormal Fixedpertask Fixedtrajectory FixedLogNormal
likelihood
Archivereview Every5roundsto30 Every5roundsto30 Rounds5,10,15 Every5roundsto30
EIGdraws 128posteriordraws 128;counttasksuse 128outerand128inner 128posteriordraws
|     |     |     |     | outcometables |     | draws |     |     |     |     |     |
| --- | --- | --- | --- | ------------- | --- | ----- | --- | --- | --- | --- | --- |
Searchstarts 5uniform 5bestcandidatedesigns; 5uniform 5uniform
survivalenumerated
Optimizer Projectedfinite Compasssearch;atmost Adam,learningrate AsChemBench
|     |     | differences;20–500 |     | 40steps |     | 0.15;40steps |     |     |     |     |     |
| --- | --- | ------------------ | --- | ------- | --- | ------------ | --- | --- | --- | --- | --- |
steps
| Paid-callcap |     | 160 |     | 100 |     | 100 |     |     | 160 |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
family, although parameters of the specified like- Point predictions average conditional response
lihood can be inferred. The fitted likelihood can meansovertheseparticlesandthenoverfamilies
differ from the simulator noise; ChemBench, for usingevidenceweights.
| example,generatesrelativeGaussiannoise. |     |     |     | Equiv- |                               |     |     |     |     |            |     |
| --------------------------------------- | --- | --- | --- | ------ | ----------------------------- | --- | --- | --- | --- | ---------- | --- |
|                                         |     |     |     |        | Joint-EIGestimationandsearch. |     |     |     |     | Theestima- |     |
alentexpressionsneednotinduceequivalentpriors
whenthesamenumericalrolepriorisusedundera tor samples a family, posterior parameters, and
|     |     |     |     |     | a hypothetical |     | outcome, |     | then compares |     | its con- |
| --- | --- | --- | --- | --- | -------------- | --- | -------- | --- | ------------- | --- | -------- |
differentparameterization.
|         |             |     |             |           | ditional | likelihood |     | with         | the weighted | predictive  |     |
| ------- | ----------- | --- | ----------- | --------- | -------- | ---------- | --- | ------------ | ------------ | ----------- | --- |
| SMC and | prediction. |     | SMC bridges | densities |          |            |     |              |              |             |     |
|         |             |     |             |           | mixture. | Density    |     | calculations | use          | log-sum-exp |     |
proportional to π (θ )L (θ )β, increasing β arithmetic. Invalid components are tracked; an
|     |     | m   | m m,t m |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
from zero to one (Del Moral et al., 2006). Each all-invalidqueryisafailure,notzeroinformation.
refitstartsfromtheoriginalpriorandusesallcur-
|     |     |     |     |     | Negative | finite-sample |     | estimates |     | are not | clipped. |
| --- | --- | --- | --- | --- | -------- | ------------- | --- | --------- | --- | ------- | -------- |
rent data. All benchmarks use 500 particles per ThecomponentestimatorsappearinAppendixF.
chain and two chains, with an effective-sample- ChemBench and NewtonBench start five
| sizetargetof0.5N |     | andresamplingateachtemper- |     |     |     |     |     |     |     |     |     |
| ---------------- | --- | -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
searchesuniformlyinthescaledunitboxandselect
| ingstage. | ChemBench,BoxingGym,andNewton- |     |     |     |                                     |     |     |     |     |     |         |
| --------- | ------------------------------ | --- | --- | --- | ----------------------------------- | --- | --- | --- | --- | --- | ------- |
|           |                                |     |     |     | thebestendpointunderthesearchdraws. |     |     |     |     |     | The256- |
Bench use PyMC 5.13.1, two worker cores, and pointpoolsdeclaredforothercomparisonmethods
independent-Metropolismoveswithadaptivemove arenotusedbytheseruns. ChemBenchuseslogco-
| counts | (correlation | threshold | 0.01). | Fit timeouts |     |     |     |     |     |     |     |
| ------ | ------------ | --------- | ------ | ------------ | --- | --- | --- | --- | --- | --- | --- |
ordinatesfordesignatedpositiveinputsandaffine
are600secondsonChemBenchandNewtonBench;
|                            |       |           |             |                | coordinatesotherwise.             |     |     | Foriterationk,itsrandom- |     |      |     |
| -------------------------- | ----- | --------- | ----------- | -------------- | --------------------------------- | --- | --- | ------------------------ | --- | ---- | --- |
| BoxingGymhasnosuchtimeout. |       |           |             |                | signfinite-differenceschedulesare |     |     |                          |     |      |     |
| ForceBench                 |       | uses JAX, | runs the    | chains sequen- |                                   |     |     |                          |     |      |     |
| tially, and                | takes | three     | random-walk | Metropolis     |                                   |     | 0.2 |                          |     | 0.05 |     |
|                            |       |           |             |                |                                   | a = |     |                          | , c | =    | ,   |
|                            |       |           |             |                |                                   | k   |     |                          | k   |      |     |
moves per tempering stage. The fitting configu- (10+k)0.602 k0.101
rationspecifiesa5,000-stage/1,800-secondlimit.
ForC chains,thedocumentedcombinationrule withclippedprobesandupdates,20–500steps,and
|     |     |     |     |     | aten-stepmovementwindow. |     |     |     | BoxingGymscores |     |     |
| --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | --------------- | --- | --- |
averagesevidenceestimates,nottheirlogarithms:
a100-pointcandidatepool(75forhyperbolic)and
|     |     |     |     | (c ) |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
logZ(cid:98)m,t = logsumexpC logZ(cid:98) −logC. startscompasssearchfromthebestfivepoints;itre-
|     |     |     | c=1 | m , t |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
evaluatesthepoolmaximumandsearchendpoints
(14)
Posterior particles are concatenated with equal together. Survivalinsteadscoreseveryunobserved
| weights. | WithN | storedparticles,thefamilypre- |     |     | patient. |     |     |     |     |     |     |
| -------- | ----- | ----------------------------- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
m
| dictiveis |     |     |     |     | ForceBenchusesfiveuniformstartsandAdam |     |     |     |     |     |     |
| --------- | --- | --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- | --- |
ascent. Onesetofrandomdrawsissharedacross
Nm
|     |      | 1    | (cid:88) |            | allstartsandstepswithinaround;endpointsarere- |     |     |     |     |     |     |
| --- | ---- | ---- | -------- | ---------- | --------------------------------------------- | --- | --- | --- | --- | --- | --- |
| q   | (y | | x) ≃ | p (y     | | x,θ(k)). |                                               |     |     |     |     |     |     |
| m,t |      |      | m        | m          |                                               |     |     |     |     |     |     |
|     |      | N    | m        |            | estimatedwithindependentdrawsbeforeselection. |     |     |     |     |     |     |
k=1
14

Every search respects the design constraints and actualfittedcoefficientsoroftheobservation-noise
| keepsthefittedmodelpoolfixed. |     |     |                        |     |     |     | distribution.                |     |     |         |                |     |       |
| ----------------------------- | --- | --- | ---------------------- | --- | --- | --- | ---------------------------- | --- | --- | ------- | -------------- | --- | ----- |
|                               |     |     |                        |     |     |     | Stringidentityisunnecessary. |     |     |         | Forpositivedo- |     |       |
| EPIGimplementation.           |     |     | Theseparateexploratory |     |     |     |                              |     |     |         |                |     |       |
|                               |     |     |                        |     |     |     | mains,ax/(b+x)               |     | =   | x/(θ +θ | x)withθ        |     | = b/a |
|                               |     |     |                        |     |     |     |                              |     |     | 1       | 2              | 1   |       |
EPIG comparison in Appendix F uses the same and θ = 1/a is an invertible reparameterization.
2
| predictive-mixture |              | construction |     |          | and feasible | do-       |              |                               |     |     |                    |        |     |
| ------------------ | ------------ | ------------ | --- | -------- | ------------ | --------- | ------------ | ----------------------------- | --- | --- | ------------------ | ------ | --- |
|                    |              |              |     |          |              |           | Bycontrast,c | x2+c                          |     | x+c | containsax+bbyset- |        |     |
|                    |              |              |     |          |              |           |              | 2                             | 1   | 0   |                    |        |     |
| main.              | Its settings | below        |     | describe | that         | auxiliary |              |                               |     |     |                    |        |     |
|                    |              |              |     |          |              |           | tingc        | = 0,buthasafreequadraticterm. |     |     |                    | Thede- |     |
2
comparison,notareplacementforjointEIGinthe
claredcoefficientdomainsmatter;smallestimated
| main runs. | BoxingGym |     | samples |     | 32 target | inputs |     |     |     |     |     |     |     |
| ---------- | --------- | --- | ------- | --- | --------- | ------ | --- | --- | --- | --- | --- | --- | --- |
coefficientsarenotdeletedafterfitting.
onceperrunfromitsevaluation-inputdistribution,
|     |     |     |     |     |     |     | Equivalenceandcontainmentchecks. |     |     |     |     | Adeter- |     |
| --- | --- | --- | --- | --- | --- | --- | -------------------------------- | --- | --- | --- | --- | ------- | --- |
disjointfromevaluationpoints(128targetsonhy-
ministicjudge(version1.3)firstappliesthetask’s
| perbolic; | uniform | resampling |     | of  | the 100-patient |     |     |     |     |     |     |     |     |
| --------- | ------- | ---------- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
poolonsurvival). Searchusesthesamecompass link,inputtransformations,andtargetconventions.
procedure, or enumeration on survival. Continu- ItusesneitheranLLMnortheagents’held-outpre-
|     |     |     |     |     |     |     | dictionscores. |     | Strictequivalencerequiresmatch- |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- | ------------------------------- | --- | --- | --- | --- |
ousoutcomesuse64predictive-quantileintervals
including tails. Bounded counts are enumerated; ingcanonicalexpressiontrees,acoefficientmap-
unboundedcountsareenumeratedto100,000with pingsolvedinbothdirections, a30-digitnumeri-
|               |     |         |           | 10−12 |     |       | calspotcheck, |     | andadmissiblecoefficientsrepro- |     |     |     |     |
| ------------- | --- | ------- | --------- | ----- | --- | ----- | ------------- | --- | ------------------------------- | --- | --- | --- | --- |
| an aggregated |     | tail at | tolerance |       | and | a 256 |               |     |                                 |     |     |     |     |
ducingthetrueanddiagnosticparametersettings.
| MiBworking-memorylimit. |     |     |     | Theresultingmutual |     |     |     |     |     |     |     |     |     |
| ----------------------- | --- | --- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
informationiscomputedonfiniteprobabilitytables. Canonicalization splits exponentials of sums and
|     |     |     |     |     |     |     | logarithms | of  | products, | merges | powers, | normal- |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --------- | ------ | ------- | ------- | --- |
ForceBenchuses32uniformtargetdesigns,Adam
izesfractions,extractsleadingcoefficients,andap-
search,and128×128nestedMonteCarlodraws
without a quantile grid. No evaluation responses pliestrigonometricadditionformulas. Diagnostic
areusedineitheracquisition. settings comprise the true setting plus two addi-
tionalsettingsonChemBench,NewtonBench,and
C StrictRecoveryandGround-Truth ForceBench,orthreeonBoxingGym.
| Containment |     |     |     |     |     |     | Thejudgemarksnon-equivalenceforincompati- |     |     |     |     |     |     |
| ----------- | --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --- |
bleinputdependence,coefficient-Jacobianrank,or
| Criteriaandselectedmodels. |     |     |     | Thetwocurvesin |     |     |             |          |     |                |     |           |     |
| -------------------------- | --- | --- | --- | -------------- | --- | --- | ----------- | -------- | --- | -------------- | --- | --------- | --- |
|                            |     |     |     |                |     |     | coefficient | domains, |     | or for failure | to  | reproduce | a   |
Figure3evaluatethesametop-1modelateachob-
|                  |     |                               |     |     |     |     | targetmemberwithin10−3                |     |     | underaneight-startre- |     |           |     |
| ---------------- | --- | ----------------------------- | --- | --- | --- | --- | ------------------------------------- | --- | --- | --------------------- | --- | --------- | --- |
| servationbudget: |     | BMD’shighest-evidenceretained |     |     |     |     |                                       |     |     |                       |     |           |     |
|                  |     |                               |     |     |     |     | fit. Containmentisrecordedseparately. |     |     |                       |     | Itschecks |     |
familyorAutoSciLab’scurrenthypothesis. They includeupto60simplifyingsubstitutions(coeffi-
neithersearchthearchiveforabetteranswernor
cientssetto0,1,oralimiting∞,ortiedtogether),
| countearliersuccessescumulatively. |     |     |     |     | BMDbreaks |     |     |     |     |     |     |     |     |
| ---------------------------------- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
asolvedmappingintoahigher-dimensionalfamily,
evidencetiesbythesmallestcanonicalmodeliden- andwidercoefficientdomains. Whennosymbolic
| tifier. A | missing | AutoSciLab |     | law | counts | as no |     |     |     |     |     |     |     |
| --------- | ------- | ---------- | --- | --- | ------ | ----- | --- | --- | --- | --- | --- | --- | --- |
witnessisfound,anumericalcheckfitsdiagnostic
recovery;directICLhasnostructuraloutput,soits membersandrequireserrorwithin10−6
onsepa-
recoveryisnotapplicableratherthanzero.
|     |     |     |     |     |     |     | rate check | inputs. | This | last | check is | evidence | of  |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------- | ---- | ---- | -------- | -------- | --- |
F⋆
For run i, let be the target family over its numerical representability on those inputs, not a
i
| admissiblecoefficientdomainandF |     |     |     |     | (m)thecan- |     |                                     |     |     |     |     |     |     |
| ------------------------------- | --- | --- | --- | --- | ---------- | --- | ----------------------------------- | --- | --- | --- | --- | --- | --- |
|                                 |     |     |     |     | i          |     | symbolicproofofinclusioneverywhere. |     |     |     |     |     |     |
didatefamilyonthebenchmark’scomparisonscale.
|     |     |     |     |     |     |     | Symbolically |     | unproved, |     | numerically | ambigu- |     |
| --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --------- | --- | ----------- | ------- | --- |
Theintendedrelationsare ous, timed-out, or non-identifiable cases remain
|     |     |         |     |       |     |      | unresolved.  | Theyfailstrictrecoverybutcanpass |     |        |      |          |     |
| --- | --- | ------- | --- | ----- | --- | ---- | ------------ | -------------------------------- | --- | ------ | ---- | -------- | --- |
|     |     | strict: | F   | (m) = | F⋆, |      |              |                                  |     |        |      |          |     |
|     |     |         | i   |       | i   |      |              |                                  |     |        |      |          |     |
|     |     |         |     |       |     | (15) | the separate | containment                      |     | check. | Thus | counting |     |
F⋆
|     | containment: |     |     | ⊆ F | i (m). |     |                                                  |     |     |     |     |     |     |
| --- | ------------ | --- | --- | --- | ------ | --- | ------------------------------------------------ | --- | --- | --- | --- | --- | --- |
|     |              |     | i   |     |        |     | strictcertificatesisconservative;failuretoobtain |     |     |     |     |     |     |
acertificatedoesnotitselfprovenon-equivalence.
Theplottedindicatorsrecordtheoutcomesofthe
Thesetruth-assistedchecksareevaluation-onlyand
| checksbelow. |     | Containmentincludesstrictsuccess, |     |     |     |     |     |     |     |     |     |     |     |
| ------------ | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
neveralterthediscoveredcandidatesortheirfitted
sothecurvegapcountsacceptedcontainmentcases
predictions.
| withoutcertifiedstrictequivalence. |     |     |     |     | Someofthese |     |     |     |     |     |     |     |     |
| ---------------------------------- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
comparisonsremainsymbolicallyunresolved;the Benchmarktargetsandexclusions. Thecounts
gap is not a count of proven non-equivalent fam- belowrefertothesequentialrecoveryexperiment
ilies. Neither criterion requires recovery of the inFigure3. Theseparatefixed-poolstudyusesthe
15

|     |     |     |     |     |     |     | D NumericalEvaluationonShared |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------- | --- | --- | --- | --- | --- | --- |
samenotionofstructuralequivalence,withitsown
| evaluationcohortanddenominators(AppendixD). |        |     |             |     |         |        | Candidates      |     |     |                             |     |     |     |
| ------------------------------------------- | ------ | --- | ----------- | --- | ------- | ------ | --------------- | --- | --- | --------------------------- | --- | --- | --- |
| ChemBench                                   | judges |     | the primary |     | kinetic | law up |                 |     |     |                             |     |     |     |
|                                             |        |     |             |     |         |        | Purposeanddata. |     |     | Section4.3separatesexplicit |     |     |     |
| toapositiveoverallfactorontheslicepH        |        |     |             |     |         | = 7and |                 |     |     |                             |     |     |     |
prediction,parameterinference,andmodelselec-
| T = 310K | (the | latter | is not | fixed | for Arrhenius |     |     |     |     |     |     |     |     |
| -------- | ---- | ------ | ------ | ----- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
tionfromdifferencesinhypothesisgenerationand
tasks). Candidatenuisancetermsarerecordedbut
|            |                       |     |     |     |     |     | experimentaldesign. |     |     | Foreachworld–seedpair,we |     |     |     |
| ---------- | --------------------- | --- | --- | --- | --- | --- | ------------------- | --- | --- | ------------------------ | --- | --- | --- |
| notjudged. | All27runsareincluded. |     |     |     |     |     |                     |     |     |                          |     |     |     |
collect20random-designobservations,denotedby
BoxingGym judges the expression behind the D. Thisbudgetappliestoallfourbenchmarksin
| link: 1−e−θx                    | fordeath,a−bcx |     |     | fordugongs,the |      |       |                                       |     |           |     |             |     |             |
| ------------------------------- | -------------- | --- | --- | -------------- | ---- | ----- | ------------------------------------- | --- | --------- | --- | ----------- | --- | ----------- |
|                                 |                |     |     |                |      |       | this diagnostic,                      |     | including |     | ForceBench; |     | it is sepa- |
| cubiclog-meanforperegrines,andλ |                |     |     |                | teβm | onthe |                                       |     |           |     |             |     |             |
|                                 |                |     |     |                | 0    |       | ratefromthesequentialbudgetsinTable3. |     |           |     |             |     | There-      |
logit scale for survival at both treatment values. portedcohortcontains90ChemBench,27Boxing-
Hyperbolicrequiresthenormalcumulativedistri- Gym,30ForceBench,and70NewtonBenchruns,
butionfunction,absentfromthegrammar,leaving
|     |     |     |     |     |     |     | for a total | of  | 217. | A–D share | the | same | data and |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ---- | --------- | --- | ---- | -------- |
12representableruns. evaluation inputs within each run. No additional
ForceBenchjudgesaccelerationF/p asafunc- observationsoradaptiveexperimentsareacquired
2
tion of separation, time, and the two parameters. duringthiscomparison.
Simulatorforcesofteningandperiodicbackground
|                                  |          |         |                  |         |            |       | Candidateconstruction. |     |        |                      | Givenonlythefirst10 |          |           |
| -------------------------------- | -------- | ------- | ---------------- | ------- | ---------- | ----- | ---------------------- | --- | ------ | -------------------- | ------------------- | -------- | --------- |
| terms are                        | excluded | from    | the              | target; | candidates |       |                        |     |        |                      |                     |          |           |
|                                  |          |         |                  |         |            |       | observations,          |     | Claude | Opus                 | 5.5                 | proposes | 11 alter- |
| addingthemcancountascontainment. |          |         |                  |         | Yukawa’s   |       |                        |     |        |                      |                     |          |           |
|                                  |          |         |                  |         |            |       | nativemodelfamilies.   |     |        | Wecombinethemwiththe |                     |          |           |
| Bessel function                  |          | and the | extra-dimensions |         |            | image |                        |     |        |                      |                     |          |           |
|                                  |          |         |                  |         |            |       | ground-truth           |     | (GT)   | family               | to form             | a fixed  | candi-    |
sumareoutsidetheinterface,leaving9runs.
|             |     |        |     |           |     |           | date list | L of | size | K = | 12. The | GT  | insertion |
| ----------- | --- | ------ | --- | --------- | --- | --------- | --------- | ---- | ---- | --- | ------- | --- | --------- |
| NewtonBench |     | judges | the | law after | its | log link, |           |      |      |     |         |     |           |
makesthecorrectfunctionalformavailableforse-
uptoapositivefactor,withliteralexponentsfixed
lection;itdoesnotselectthatfamilyonbehalfof
| andnamedconstantsfree. |     |     | Malusrequiressineand |     |     |     |            |                                  |     |     |     |     |     |
| ---------------------- | --- | --- | -------------------- | --- | --- | --- | ---------- | -------------------------------- | --- | --- | --- | --- | --- |
|                        |     |     |                      |     |     |     | anymethod. | Allmethodsthenreceivethesamelist |     |     |     |     |     |
cosine,absentfromthisgrammar,leaving24runs.
|     |     |     |     |     |     |     | and use | all 20 | observations. |     | The | pool | can differ |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------ | ------------- | --- | --- | ---- | ---------- |
SnellandBose–Einsteinusesmall-argumentsurro- betweenworld–seedpairsbutisfixedacrossA–D
| gatecomparisonsonthetestedinputboxes: |     |     |     |     |     | these |              |     |                                    |     |     |     |     |
| ------------------------------------- | --- | --- | --- | --- | --- | ----- | ------------ | --- | ---------------------------------- | --- | --- | --- | --- |
|                                       |     |     |     |     |     |       | withinapair. |     | Likelihoodfamiliesarefixedpertask, |     |     |     |     |
canpasscontainmentwhileremainingunresolved
asinSection3.1.
| forstrictrecovery. |     | Theyarenotexact-lawcertifi- |     |     |     |     |     |     |     |     |     |     |     |
| ------------------ | --- | --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
cates. All excluded structural targets remain in LLM prediction and selection. A predicts re-
predictiveevaluation. sponsesdirectlyfromtheobservationsandcandi-
|     |     |     |     |     |     |     | date list. | B jointly |     | selects | a family | m   | ∈ L and |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --------- | --- | ------- | -------- | --- | ------- |
L
|       |           |     |                 |     |     |     | estimatesitsparametersθ(cid:101)mL |     |                |     | ;theresultingmodel |     |          |
| ----- | --------- | --- | --------------- | --- | --- | --- | ---------------------------------- | --- | -------------- | --- | ------------------ | --- | -------- |
| Agent | schedules | and | interpretation. |     |     | Au- |                                    |     |                |     |                    |     |          |
|       |           |     |                 |     |     |     | is executed                        | at  | the evaluation |     | inputs.            | A   | and B do |
toSciLabusesevery-roundupdatesonChemBench,
BoxingGym, and ForceBench, but its released notuseSMCparameterestimates,modelevidence,
|             |            |         |          |     |             |        | orresidualfeedback. |            |        | Areceivespredictionqueries, |        |            |             |
| ----------- | ---------- | ------- | -------- | --- | ----------- | ------ | ------------------- | ---------- | ------ | --------------------------- | ------ | ---------- | ----------- |
| NewtonBench | schedule   |         | produces |     | no law      | before |                     |            |        |                             |        |            |             |
|             |            |         |          |     |             |        | whereas             | B produces |        | an executable               |        | model.     | Thus        |
| n = 16.     | This       | differs | from     | the | every-round |        |                     |            |        |                             |        |            |             |
|             |            |         |          |     |             |        | A–B compares        |            | direct | numerical                   |        | prediction | with        |
| NewtonBench | predictive |         | curve.   |     | Recovery    | uses   |                     |            |        |                             |        |            |             |
|             |            |         |          |     |             |        | prediction          | through    |        | an explicit                 | model, |            | not an iso- |
theafter-proposalmodelrecordedateachbudget.
latedchangetotheLLM’sinternalrepresentation.
| Averaging | per-seed-slot |     | fractions |     | equals | pooling |     |     |     |     |     |     |     |
| --------- | ------------- | --- | --------- | --- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- |
becauseeachslothasthesamenumberofeligible Sharedfitsandpredictions. Thenumericalen-
runs. Acorrectearliermodelcanlaterbedisplaced,
|             |     |           |       |        |     |          | ginefitseverycandidateonthefullD |     |     |     |     | usingSMC |     |
| ----------- | --- | --------- | ----- | ------ | --- | -------- | -------------------------------- | --- | --- | --- | --- | -------- | --- |
| so recovery | can | decrease. | These | curves |     | alone do |                                  |     |     |     |     |          |     |
andthetaskpriors,independentlyofB’sparameter
not distinguish failure to propose a target family estimates. Foracandidatem,defineitsconditional
fromfailuretoselectit. Section4.3addressesthe responsemeanµ (x;θ ) = E[Y | x,θ ,m]and
|     |     |     |     |     |     |     |     |     | m   | m   |     |     | m   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
latterquestionbyincludingtheGTfamilyinevery
itsposteriorpredictivemean
candidatepool,withoutchangingtheshared-pool
E
selection problem. The earlier primary-family µ (x) = [µ (x;θ )]. (16)
|            |         |          |     |      |         |      |     | m   |     | θm|D,m | m   | m   |     |
| ---------- | ------- | -------- | --- | ---- | ------- | ---- | --- | --- | --- | ------ | --- | --- | --- |
| classifier | used in | Appendix |     | H is | broader | than |     |     |     |        |     |     |     |
this strict criterion and its results are reported Let Z(cid:98)(m) denote its estimated marginal likeli-
| separately. |     |     |     |     |     |     | hoodandletm |     | ∈   | argmax |     | logZ(cid:98)(m)bethe |     |
| ----------- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | ------ | --- | -------------------- | --- |
|             |     |     |     |     |     |     |             |     | E   |        | m∈L |                      |     |
16

evidence-selectedfamily. Thethreeexplicitpredic- andTable6givestheidentificationcounts. Values
| torsare |     |           |     |                 |     |      | are shown                                   | at                 | the precision |     | supplied | in       | the result |
| ------- | --- | --------- | --- | --------------- | --- | ---- | ------------------------------------------- | ------------------ | ------------- | --- | -------- | -------- | ---------- |
|         |     | µ (x)     | = µ | (x;θ(cid:101)mL | ),  |      | summaries.                                  |                    |               |     |          |          |            |
|         |     | (cid:98)B | mL  |                 |     |      |                                             |                    |               |     |          |          |            |
|         |     | µ (x)     | = µ | (x),            |     | (17) |                                             |                    |               |     |          |          |            |
|         |     | (cid:98)C | mL  |                 |     |      | Top-1                                       | GT identification. |               |     | A hit    | requires | struc-     |
|         |     | µ (x)     | = µ | (x).            |     |      |                                             |                    |               |     |          |          |            |
|         |     | (cid:98)D | mE  |                 |     |      | turalequivalenceoftheselectedfamilytotheGT, |                    |               |     |          |          |            |
C retains B’s selected family. C and D reuse the usingthecriterioninAppendixC;merelycontain-
|             |        |            |            |           |              |      | ingtheGTasaspecialcaseisnotsufficient. |           |                |     |          |     | Band    |
| ----------- | ------ | ---------- | ---------- | --------- | ------------ | ---- | -------------------------------------- | --------- | -------------- | --- | -------- | --- | ------- |
| same        | fitted | candidates | and        | posterior | predictions, |      |                                        |           |                |     |          |     |         |
|             |        |            |            |           |              |      | C have                                 | identical | identification |     | outcomes |     | because |
| so matching |        | family     | selections | give      | identical    | pre- |                                        |           |                |     |          |     |         |
dictions. Posteriorpredictionaveragesconditional theyselectthesamefamily. Disevaluatedusing
responsemeans, notparametersbeforenonlinear its highest-evidence family. Identification is not
applicabletoA,whichdoesnotreturnaselected
| execution. |       | B–Cthereforecompareswithin-family |         |      |        |        |        |             |     |            |     |     |           |
| ---------- | ----- | --------------------------------- | ------- | ---- | ------ | ------ | ------ | ----------- | --- | ---------- | --- | --- | --------- |
|            |       |                                   |         |      |        |        | model. | The overall |     | rate pools | all | 217 | runs: B/C |
| inference, | while | C–D                               | changes | only | family | selec- |        |             |     |            |     |     |           |
tion. D uses one family; it is neither Bayesian identify the GT in 172/217 runs (79.3%), and D
|     |     |     |     |     |     |     | in 184/217 | (84.8%). |     | Unlike | the | error | aggregate, |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | --- | ------ | --- | ----- | ---------- |
modelaveragingnorarunofthecompleteBMD
thisoverallrateisweightedbyeachbenchmark’s
discoveryloop.
numberofruns.
| Prediction |          | targets. | All      | four methods |        | use the |                 |     |     |                 |     |     |           |
| ---------- | -------- | -------- | -------- | ------------ | ------ | ------- | --------------- | --- | --- | --------------- | --- | --- | --------- |
|            |          |          |          |              |        |         | Interpretation. |     | The | cross-benchmark |     |     | error de- |
| same       | held-out | inputs,  | targets, | and          | scorer | within  |                 |     |     |                 |     |     |           |
eachrun. ChemBenchandNewtonBenchuse256 creasesfromAtoBtoCtoD.Thepairedcompar-
isonssupportexplicitmodelexecutionoverdirect
evaluationinputswithnMSLE;BoxingGymuses
|            |     |            |            |     |      |      | ICL, Bayesian |     | fitting | within | the | selected | family, |
| ---------- | --- | ---------- | ---------- | --- | ---- | ---- | ------------- | --- | ------- | ------ | --- | -------- | ------- |
| 256 inputs |     | with nMSE. | ForceBench |     | uses | nMSE |               |     |         |        |     |          |         |
over two-dimensional trajectories at 10 measure- andevidence-basedcomparisonoffittedfamilies,
ment times under six evaluation designs. The re- respectively. Together,theysupportthedivisionof
|     |     |     |     |     |     |     | labordescribedinSection4.3. |     |     |     | TheGT-containing |     |     |
| --- | --- | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- | ---------------- | --- | --- |
sponsetargetsandmetricnormalizersfollowAp-
poolmakesthisatestofmodelevaluationwhena
pendixA.Inparticular,theBoxingGymsummary
usesnMSEthroughout,ratherthanmixingnMSE correctcandidateisavailable,ratherthanatestof
generatingthatcandidateorchoosingexperiments.
andBrierscores.
Error aggregation and normalization. For E BeliefandDiagnosticFeedback
| benchmark |                              | b, let       | W be its | number | of       | evaluated |         |           |             |     |         |     |           |
| --------- | ---------------------------- | ------------ | -------- | ------ | -------- | --------- | ------- | --------- | ----------- | --- | ------- | --- | --------- |
|           |                              |              | b        |        |          |           | Purpose | and       | conditions. |     | Section |     | 4.5 tests |
| worlds,   | S b,j                        | the included |          | seeds  | of world | j, and    |         |           |             |     |         |     |           |
|           |                              |              |          |        |          |           | whether | numerical | feedback    |     | helps   | the | LLM pro-  |
| e         | thepredictionerrorofmethoda. |              |          |        |          | Thebench- |         |           |             |     |         |     |           |
a,b,j,s
posesubsequenthypotheses,beyondthenumerical
markaggregateis
engine’sroleinfittingandcomparingexistingmod-
|     |     | 1   |          |     |     |         | els. Let | b,d ∈ | {0,1} | indicate | whether |     | belief and |
| --- | --- | --- | -------- | --- | --- | ------- | -------- | ----- | ----- | -------- | ------- | --- | ---------- |
|     |     |     | (cid:88) |     |     | ,10−6), |          |       |       |          |         |     |            |
| ℓ   | =   |     | logmax(e |     |     |         |          |       |       |          |         |     |            |
a,b,j |S | a,b,j,s diagnostic feedback are exposed to the proposer.
b,j
s∈S
|     |     |     | b,j          |     |     |     | The2×2ablationcomparesFull(1,1),Belief-only |     |     |        |     |        |          |
| --- | --- | --- | ------------ | --- | --- | --- | ------------------------------------------- | --- | --- | ------ | --- | ------ | -------- |
|     |     |    |              |    |     |     |                                             |     |     |        |     |        |          |
|     |     |     | W            |     |     |     | (1,0), Diagnostics-only                     |     |     | (0,1), |     | and No | feedback |
|     |     |    | 1 (cid:88) b |    |     |     |                                             |     |     |        |     |        |          |
E a,b = exp ℓ a,b,j . (0,0). Allvariantsretainparameterinference,evi-
W
|     |     |    | b   |    |     |     |                                            |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------------ | --- | --- | --- | --- | --- | --- |
|     |     |     | j=1 |     |     |     | denceweighting,Bayesianmodelaveraging,can- |     |     |     |     |     |     |
(18)
|     |     |     |     |     |     |     | didategeneration,andjoint-EIGdesign. |     |     |     |     |     | Onlythe |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------ | --- | --- | --- | --- | --- | ------- |
Errorsarefirstgeometricallyaveragedoverseeds
|        |      |        |           |         |     |             | feedback | available | to  | the | proposer | changes; | “No |
| ------ | ---- | ------ | --------- | ------- | --- | ----------- | -------- | --------- | --- | --- | -------- | -------- | --- |
| within | each | world, | then over | worlds. |     | Table 2 re- |          |           |     |     |          |          |     |
feedback”doesnotremovethenumericalengine.
| ports | relative | errors | R   | = E | /E  | , making |     |     |     |     |     |     |     |
| ----- | -------- | ------ | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
|       |          |        | a,b | a,b | A,b |          |     |     |     |     |     |     |     |
directICLequaltooneineverybenchmark. The Feedback masking. Table 7 specifies the feed-
overallrelativeerroris backbundles. Candidatesandarchiveentriesare
|     |     |     |          |          |     |          | listedincanonical-identifierorder. |         |          |     |           | Removingbe- |            |
| --- | --- | --- | -------- | -------- | --- | -------- | ---------------------------------- | ------- | -------- | --- | --------- | ----------- | ---------- |
|     |     |     | (cid:40) | 4        |     | (cid:41) |                                    |         |          |     |           |             |            |
|     |     |     | 1        | (cid:88) |     |          | lief also                          | removes | evidence |     | rankings, |             | best-model |
Roverall
|     |     | =   | exp | logR | a,b | . (19) |                                               |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | ------ | --------------------------------------------- | --- | --- | --- | --- | --- | --- |
|     | a   |     | 4   |      |     |        | annotations,andevidence-basedretirementexpla- |     |     |     |     |     |     |
b=1
|     |     |     |     |     |     |     | nations | from structured |     | fields, | prose, | and | conver- |
| --- | --- | --- | --- | --- | --- | --- | ------- | --------------- | --- | ------- | ------ | --- | ------- |
This gives equal weight to each benchmark, not sation history. Retired-model evidence values re-
toeveryrunacrossallbenchmarks. Table5gives main only when belief is visible. The composi-
thereportedabsoluteerrorsbeforenormalization, tion and archive-review instructions use neutral
17

Table5: Absolutepredictionerrorsfortheshared-candidatestudyinTable2,beforenormalizationbyA.Entriesare
geometricmeansoverseedswithinworldsandthenoverworlds;theoverallrowisthereportedgeometricmean
| acrossbenchmarks. |     | Lowerisbetter. |     |     |     |     |           |           |     |     |           |     |           |
| ----------------- | --- | -------------- | --- | --- | --- | --- | --------- | --------- | --- | --- | --------- | --- | --------- |
| Benchmark(metric) |     |                |     |     |     |     | A         |           | B   |     | C         |     | D         |
|                   |     |                |     |     |     |     | 8.47×10−4 | 7.77×10−4 |     |     | 2.97×10−4 |     | 2.96×10−4 |
ChemBench(nMSLE)
|     |     |     |     |     |     |     | 4.17×10−2 | 3.62×10−2 |     |     | 5.79×10−2 |     | 2.78×10−2 |
| --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --- | --- | --------- | --- | --------- |
BoxingGym(nMSE)
| ForceBench(nMSE)   |     |     |     |     |     |     | 1.00×10−3 | 2.30×10−4 |     |     | 1.74×10−4 |     | 3.58×10−5 |
| ------------------ | --- | --- | --- | --- | --- | --- | --------- | --------- | --- | --- | --------- | --- | --------- |
| NewtonBench(nMSLE) |     |     |     |     |     |     | 9.34×10−6 | 7.26×10−6 |     |     | 2.05×10−6 |     | 2.31×10−6 |
|                    |     |     |     |     |     |     | 7.58×10−4 | 4.65×10−4 |     |     | 2.80×10−4 |     | 1.62×10−4 |
Overall(geomean)
Table6: Top-1GTidentificationinthefixed-poolstudy
|     |     |     |     |     |     |     | This | is a sequential |     | feedback |     | ablation, | not the |
| --- | --- | --- | --- | --- | --- | --- | ---- | --------------- | --- | -------- | --- | --------- | ------- |
(correct / evaluated runs). B and C select the same fixed-datacomparisonofSection4.3. Subsequent
family. Ahasnostructuraloutput.
|     |           |     |     |     |     |     | datasets | and            | model | pools | need          | not match, | even      |
| --- | --------- | --- | --- | --- | --- | --- | -------- | -------------- | ----- | ----- | ------------- | ---------- | --------- |
|     |           |     |     |     |     |     | though   | initialization |       | and   | the numerical |            | inference |
|     | Benchmark |     | B/C | D   |     |     |          |                |       |       |               |            |           |
anddesignproceduresareshared.
|     | ChemBench |     | 89/90 | 87/90 |     |     |     |     |     |     |     |     |     |
| --- | --------- | --- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
BoxingGym 5/27 17/27 Evaluation and interpretation. The horizon-
ForceBench 15/30 25/30 tal axis is the total number of observations.
|     | NewtonBench |     | 63/70 | 55/70 |     |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ChemBenchusesobservation-meannMSLE,and
|     | Overall |     | 172/217 | 184/217 |     |     |            |             |            |        |          |             |            |
| --- | ------- | --- | ------- | ------- | --- | --- | ---------- | ----------- | ---------- | ------ | -------- | ----------- | ---------- |
|     |         |     |         |         |     |     | ForceBench | uses        | trajectory |        | nMSE     | on          | the shared |
|     |         |     |         |         |     |     | evaluation | designs.    |            | The    | target   | definitions | and        |
|     |         |     |         |         |     |     | geometric  | aggregation |            | follow | Appendix |             | A. The     |
wording(AppendixG).Diagnosticsprovidemodel-
|     |     |     |     |     |     |     | ChemBench | panel |     | displays | observations |     | 13–33; |
| --- | --- | --- | --- | --- | --- | --- | --------- | ----- | --- | -------- | ------------ | --- | ------ |
wiseresidualsratherthanselectingonlyapreferred
ForceBenchdisplays2–18.
| model. | Removing | a bundle | does | not | remove | the |           |     |      |         |        |       |          |
| ------ | -------- | -------- | ---- | --- | ------ | --- | --------- | --- | ---- | ------- | ------ | ----- | -------- |
|        |          |          |      |     |        |     | In Figure | 6,  | Full | has the | lowest | final | error on |
observeddata,candidateidentities,oractive-pool
bothbenchmarks,whileNofeedbackhasthehigh-
membership.
|     |     |     |     |     |     |     | est. Either | feedback |     | bundle | generally |     | improves |
| --- | --- | --- | --- | --- | --- | --- | ----------- | -------- | --- | ------ | --------- | --- | -------- |
One-step predictive scores are computed from predictionoverNofeedback. Theseresultssupport
| predictions | made | before | the | corresponding |     | re- |     |     |     |     |     |     |     |
| ----------- | ---- | ------ | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
returningnumericalbeliefsandresidualdiagnostics
| sponse | is observed. | Residuals |     | use each | model’s |     |     |     |     |     |     |     |     |
| ------ | ------------ | --------- | --- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
totheLLM,ratherthanusingnumericalinference
| predictive | scale.    | Even | with explicit | belief   |              | fields |                                          |     |     |     |     |             |     |
| ---------- | --------- | ---- | ------------- | -------- | ------------ | ------ | ---------------------------------------- | --- | --- | --- | --- | ----------- | --- |
|            |           |      |               |          |              |        | onlytoscoreitsexistinghypotheses.        |     |     |     |     | Becausepro- |     |
| removed,   | residuals | can  | reveal        | relative | fit quality, |        |                                          |     |     |     |     |             |     |
|            |           |      |               |          |              |        | posalsandobservationssubsequentlyevolve, |     |     |     |     |             | the |
andpoolmembershipreflectsnumericalselection.
measuredeffectisondownstreampredictioninthe
Theablationthereforeteststhesefeedbackbundles,
|     |     |     |     |     |     |     | discovery | loop, | not | an isolated |     | score | of individ- |
| --- | --- | --- | --- | --- | --- | --- | --------- | ----- | --- | ----------- | --- | ----- | ----------- |
not the elimination of all indirect evidence about ualproposalquality. Theplottedbandssummarize
candidatequality.
seeddispersion,notconfidenceintervalsforpaired
gains.
| Initializationandexecution. |     |     |     | Figure6compares |     |     |     |     |     |     |     |     |     |
| --------------------------- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
nineChemBenchtasksandfiveForceBenchworlds, F JointEIGandItsInformation
eachwiththreeseeds(27and15runspervariant).
Components
Withineachtask–seedgroup,allfourvariantsstart
fromthesameinitialobservationsD ,initialcan- Objectivesandestimator. Withafixeddataset
0
didate pool, and fitted state, including parameter andfittedpool,thecomparedobjectivesare
| posteriorsandevidenceestimates. |     |     |     | Asavedround-0 |     |     |       |       |      |     |     |     |     |
| ------------------------------- | --- | --- | --- | ------------- | --- | --- | ----- | ----- | ---- | --- | --- | --- | --- |
|                                 |     |     |     |               |     |     | a (x) | = I(Y | ;M,Θ |     | | D | ),  |     |
state is replayed to keep this initialization identi- J,t x M t
|            |           |                       |              |                 |         |     | a (x) | = I(Y    | ;M  | | D | ),  |        |       |
| ---------- | --------- | --------------------- | ------------ | --------------- | ------- | --- | ----- | -------- | --- | --- | --- | ------ | ----- |
| cal. From  | the       | first feedback-guided |              | proposal        |         | on- | M,t   |          | x   |     | t   |        |       |
| ward, each | variant   | follows               | its          | own trajectory: |         | it  |       | (cid:88) |     |     |     |        |       |
|            |           |                       |              |                 |         |     | a (x) | =        | w   | I(Y | ;Θ  | | D ,M | = m). |
|            |           |                       |              |                 |         |     | P,t   |          | m,t |     | x m | t      |       |
| proposes   | families, | chooses               | experiments, |                 | obtains |     |       |          |     |     |     |        |       |
m
| observations, |     | and updates | its | fitted pool. | Likeli- |     |     |     |     |     |     |     | (20) |
| ------------- | --- | ----------- | --- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- | ---- |
hoods, priors, grammar, pool capacity, proposal Parameter-onlyaveragesoverallfamilies;Model-
counts,andarchive-revieweligibilityareotherwise only uses parameter-integrated predictions, not
| keptfixed. |     |     |     |     |     |     | point estimates. |     | Random |     | samples | from | the de- |
| ---------- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ------ | --- | ------- | ---- | ------- |
18

Table7: Informationshowntotheproposerinthefeedbackablation. Numericalinferenceremainsactiveinallfour
variants.
| Bundle |     | Contents |     |     |     |     |     |     |     | Visiblein |     |
| ------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- |
Common Observations, task interface, candidate expressions, coefficient roles, grammar, Allvariants
structuralduplicatehistory,syntax/repairstatus,andeligibleretiredidentifiers
Belief Logevidence,modelweights,best-modelmarker,parameterposteriorsummaries, b=1
pre-observationpredictivelogscores,andarchivedevidencevalues
Diagnostics Standardizedpredictiveresidualsforeveryactivemodelattheacquiredobservations, d=1
identifiedbymodel
clared design distribution. For S shared draws as described in Section 4.4. The comparison
(m s ,θ s ,y s ), define r s = p ms (y s | x,θ s ), u s = usesnineChemBenchtasksandfiveForceBench
q (y | x),andv = q (y | x). Theestimates worlds with three seeds each. Candidate gener-
| ms,t | s   | s   | t   | s   |     |     |                 |          |          |            |     |
| ---- | --- | --- | --- | --- | --- | --- | --------------- | -------- | -------- | ---------- | --- |
| are  |     |     |     |     |     |     | ation, Bayesian | fitting, | evidence | weighting, | and |
(cid:88)
|     |     | a = S−1 |     | log(r /v | ),  |     |     |     |     |     |     |
| --- | --- | ------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
(cid:98) J,t s s posterior prediction are retained in every variant;
|     |     |     | s   |     |     |     | the experimental-design |     | objective | changes. | The |
| --- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | --------- | -------- | --- |
(cid:88)
a = S−1 log(u /v ), parameter-only objective averages within-family
|     |     | (cid:98)M,t |     | s   | s   | (21) |                                            |     |     |     |     |
| --- | --- | ----------- | --- | --- | --- | ---- | ------------------------------------------ | --- | --- | --- | --- |
|     |     |             | s   |     |     |      | informationusingthesamemodelweights,rather |     |     |     |     |
(cid:88)
|     |     | a = S−1     |     | log(r /u | ).  |     | thanconditioningonasingleselectedfamily. |     |     |     |     |
| --- | --- | ----------- | --- | -------- | --- | --- | ---------------------------------------- | --- | --- | --- | --- |
|     |     | (cid:98)P,t |     | s        | s   |     |                                          |     |     |     |     |
Eachacquisitionpolicychoosesdesignsinthe
s
feasiblespaceandupdatesitsownobservationsand
| Identical | draws | and | density | evaluations | preserve |     |     |     |     |     |     |
| --------- | ----- | --- | ------- | ----------- | -------- | --- | --- | --- | --- | --- | --- |
a = a +a up to arithmetic error. Separately candidatepool. Holdingthefittedstatefixedwhile
| (cid:98)J | (cid:98)M | (cid:98)P |     |     |     |     |     |     |     |     |     |
| --------- | --------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
clipping estimates or removing different invalid optimizingonenextexperimentshouldnotbecon-
fusedwithfixingthatstatefortheentiresequential
componentsbreaksthisidentity;theidentityitself
|     |     |     |     |     |     |     | run. TheChemBenchpaneldisplaysobservations |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------------ | --- | --- | --- | --- |
doesnotestablishconvergence.
13–33,andForceBenchdisplays2–18;targetsand
Prediction-orientedEPIG. Expectedpredictive geometricaggregationfollowAppendixA.Thefig-
informationgain(EPIG)targetsresponsesatinputs
uresupportsthebenefitofjointlytargetingmodel
| ofinterest |               | (BickfordSmithetal.,2023). |       |         | Letx′        | ∼   |               |              |       |               |     |
| ---------- | ------------- | -------------------------- | ----- | ------- | ------------ | --- | ------------- | ------------ | ----- | ------------- | --- |
|            |               |                            |       |         |              |     | and parameter | uncertainty: | Joint | EIG maintains |     |
| ν          | be a feasible | target                     | input | sampled | as specified |     |               |              |       |               |     |
lowererrorthroughmuchofthelaterChemBench
inAppendixB.Theprospectiveresponseatxand
budgetsandreducesForceBencherrorfasteratin-
targetresponseatx′sharethesamesampledfamily
termediatebudgets,withcloserperformanceatthe
andparametersbutareconditionallyindependent
end.
giventhem:
|     |           |         |     |     |      |         | SeparateexploratoryEPIGcomparison.             |     |     |     | The |
| --- | --------- | ------- | --- | --- | ---- | ------- | ---------------------------------------------- | --- | --- | --- | --- |
| q   | (2) (y,y′ | | x,x′) |     |     |      |         |                                                |     |     |     |     |
|     | t         |         |     |     |      |         | suppliedauxiliaryacquisitionresultsalsocompare |     |     |     |     |
|     | E         | (cid:2) |     | (y′ | x′,Θ | (cid:3) |                                                |     |     |     |     |
= p (y | x,Θ )p | ) . EPIG with the EIG objectives. Table 8 reports
|     | M,ΘM | M   | M   | M   |     | M   |     |     |     |     |     |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(22)
|      |        |        |     |               |     |      | these earlier                                 | runs separately:            |            | 27 ChemBench, | 15     |
| ---- | ------ | ------ | --- | ------------- | --- | ---- | --------------------------------------------- | --------------------------- | ---------- | ------------- | ------ |
| Then |        |        |     |               |     |      | BoxingGym,                                    | and 15                      | ForceBench | runs per      | evalu- |
|      |        | E      |     | ;Y′           |     |      | atedobjective.                                | EPIGwasevaluatedonBoxingGym |            |               |        |
|      | a      | (x) =  | I(Y | | D           | )   |      |                                               |                             |            |               |        |
|      | EPIG,t | x′∼ν   |     | x x′          | t   |      |                                               |                             |            |               |        |
|      |        |        |     |               |     |      | andForceBench,notChemBench.                   |                             |            | Thisauxiliary |        |
|      |        |        | (2) |               |     | (23) |                                               |                             |            |               |        |
|      |        |        | q   | (y,y′ | x,x′) |     |      |                                               |                             |            |               |        |
|      |        | = Elog | t   |               |     | .    | studyusestheearlierfeedbackconfiguration,with |                             |            |               |        |
q (y | x)q (y′ | x′) residualsforthebestmodel,evidence-orderedcan-
t t
didates,andtheoriginalcompositionandarchive
| Thesecondexpectationsamplesx′          |     |                                  |     |     | ∼ ν andthen |       |               |                                  |         |                  |     |
| -------------------------------------- | --- | -------------------------------- | --- | --- | ----------- | ----- | ------------- | -------------------------------- | ------- | ---------------- | --- |
|                                        |     | (2)                              |     |     |             |       | instructions. | ItsForceBenchrunspredatethelater |         |                  |     |
| (y,y′)                                 | ∼ q | . Independentlatentdrawswouldre- |     |     |             |       |               |                                  |         |                  |     |
|                                        |     | t                                |     |     |             |       | SMC fit       | limit. These                     | are not | the runs plotted | in  |
| movethepredictivedependenceofinterest. |     |                                  |     |     |             | These |               |                                  |         |                  |     |
Figure5orFigure6.
| responses |     | are hypothetical; |     | EPIG does | not | query |     |     |     |     |     |
| --------- | --- | ----------------- | --- | --------- | --- | ----- | --- | --- | --- | --- | --- |
Withinthisauxiliarystudy,likelihoodsettings,
held-outlabels.
priors,proposalrules,fittingresources,anddesign-
Currentjoint-EIGcomparison. Figure5com- searchsettingsareheldfixedapartfromtheacqui-
paresJointEIG,Model-onlyEIG,Parameter-only sition objective. Each variant generates its own
EIG,andRandomonChemBenchandForceBench, initialpool,sotherealizedpools,subsequentdata,
19

Table8: Earlierauxiliaryacquisitioncomparison,sep- ForceBenchincludescosandsin;theengineap-
aratefromFigure5. Entriesarefinalgeometric-mean
pliesitstask-specificlimitsofthreefreeconstants
errors;ChemBenchusesn=33,BoxingGymn=32,
and ten operators. The generic base text below
andForceBenchn = 18. Thefeedbackandinitializa-
includesthesix-coefficient/fifteen-operatorlimits
tionconfigurationisdescribedinthetext.
usedfortheotherinterfaces. Thetask-specificcon-
straintblockandvalidationenforcetheapplicable
Objective ChemBench BoxingGym ForceBench
limits. Parameterpriorsareassignedbycoefficient
JointEIG 1.47×10−5 0.0101 8.8×10−8
Model-only 1.93×10−5 0.0111 8.2×10−6 roleratherthanwrittennumericallybytheLLM.
Parameter-only 1.63×10−5 0.0168 3.6×10−6
Random 2.98×10−5 0.0570 3.6×10−5 Initializationandfeedbackvariants. Discovery
EPIG — 0.0132 9.5×10−7 initializationrequestscandidateformsfromtheini-
tialobservations,withthecandidate/refillsettings
in Appendix B. The GT-containing pool of Sec-
andproposalsneednotcoincide. Thevaluesbelow
tion4.3isaseparatecontrolledconstruction,nota
are retained as the supplied separate EPIG evalu-
promptusedtoinitializetheend-to-enddiscovery
ation,notasfinalvaluesforthecurrentjoint-EIG
runs. In the feedback ablation, all four variants
figureorasmeasurementsfromtheunifiedbaseline
replay the same initial fitted state before receiv-
rerun.
ingtheirrespectivefeedbackbundles. Belief-only
In this auxiliary comparison, EPIG has lower
removes model-wise residuals; Diagnostics-only
final error than Random on BoxingGym and
removes belief fields and their ranking cues; No
ForceBench,whileJointEIGhaslowererrorthan
feedbackremovesbothbundles. Themaskingcov-
EPIG.Theseresultssupplementthecomparisonof
ersstructuredfields,accompanyingprose,andhis-
informationobjectives;theyshouldnotbeusedto
toryasspecifiedinAppendixE.Theobserveddata,
reconstructthecurvesoreffectsizesofthecurrent
candidateidentities,andmodelinginterfaceremain
mainexperiments. No NewtonBench acquisition
available.
resultisreported.
Full-feedbackbaseprompt.
G ProposerPromptComponents # prompt_version: v2.9.FA-C-R
Propose one new candidate model for the
Theproposercombinesthesuppliedfull-feedback process described only by the data
baseinstruction(FA–C-R)withthethree-candidate and the structured fields in the
user message. A Bayesian engine fits
andarchive-reviewextensionsbelow. Eachrequest
and scores every candidate.
alsosuppliesthetaskinterface,observations,feed-
The user message is a JSON belief packet:
back,andtask-specificconstraints. Thebaseasks
interface (outcome type and support,
foronecandidate;thecompositionextensionover- input names and ranges, the fixed
ridesthisoutputformatwith{limit}settothree. link), observations (all public data
so far), pool (each active model
FA–C-R provides residuals for all active models.
with expression, family, evidence
TheauxiliarycomparisoninAppendixFusesthe weight, log evidence, one-step
olderFA–Cbaseandearlierextensions,whichdif- predictive log-score history, and
posterior mean and sd of each
ferfromthecurrentfull-feedbackconfiguration.
coefficient), residuals_by_model (
for every active model, the
Taskconstraintsandterminology. Inthesup-
standardized residual of each public
pliedpromptschema,thefieldnamedfamilyde- observation under that model’s
posterior predictive, keyed by model
notestheobservation-distributionfamily,whereas
id and sorted by input), archive (
“model family” in the paper denotes the func-
every earlier proposal in this run
tional form. The experiments described in Sec- with its outcome), and constraints.
Nothing in the packet comes from
tion 3.1 hold the observation-distribution family
held-out data. A large fitted
fixed per task. Accordingly, the schema’s condi- dispersion makes standardized
tionalsupportforfamily_expansiondoesnot residuals look small even when the
mean form is wrong.
makelikelihood-familysearchpartofthereported
method: this flag is disabled, and family must Propose the one (expression, family)
matchthetask’sfixeddistribution. pair that you judge most likely to
have generated all of the
Taskconstraintsalsospecifycoefficientroles,ex-
observations and that is not in the
pressionoperators,andthelinkorforwardmodel. pool or the archive; if your first
20

choice is already there, propose initial_family.
your next. Judge a form by how much - Your whole reply is one raw JSON
of the data it would leave object - its first character is {
unexplained, not by how few edits and its last is } - with the keys {"
separate it from the current best expression": ..., "family": ..., "
model. Inputs may combine through parameters": {...}, "
products, ratios or nested functions predicted_diagnostic": {...}, "
as well as through sums of separate closest_archived_model": ...}: no
terms. code fence and no text before or
after it. If it fails validation you
Link receive the error once and may
- Under a log link, expression is log( reply once more.
mean / response_unit): a factor f of
the mean enters expression as + log Three-candidateextension.
(f) and a divisor g as - log(g).
Inside log a raw input with a wide Return a JSON array of exactly {limit}
positive range is safe; outside log, candidate objects, each with exactly
such an input times a coefficient, the keys specified above and
or raised to a coefficient power, nothing else. Propose three distinct,
can overflow exp and is rejected. non-equivalent hypotheses. At least
two of the three candidates should
Checks differ meaningfully in their primary
- predicted_diagnostic: where your model functional composition, rather than
should fit the observations better merely in parameterization or by
than the current best model, as {" adding or removing a correction term.
input": <one input name>, "low": < At most one candidate may be a
number>, "high": <number>}. The two nested or incremental refinement of
fitted models are compared on the a model already in the pool, and
observations whose value of that only if the public observations
input lies between low and high. specifically call for that
- closest_archived_model: the expression refinement.
in the pool or the archive that is
most similar to yours, copied
exactly. Archive-reviewextension. Everyfifthround,the
extensionbelowalsoallowsuptotworetiredmodel
Rules
- expression is the argument of the IDs. Each nominated model is refitted from its
fixed link. Use only coefficient prioroncurrentdata,ratherthanrestoredwithan
names declared in parameters, the
oldevidencevalue.
input names given in interface, real
literals, the operators + - * / **, This is an archive review round. Besides
and exp, log, sqrt, tanh, square, your {limit} new candidates, you
power(x, k). At most 6 coefficients may ask for up to two archived
and 15 operators. models to be re-fit: choose only
- Count operators as the engine does: among archive entries whose outcome
each +, -, *, /, ** and each unary is retired and whose form you now
minus counts 1, and each call of exp, judge likely given all current
log, sqrt, tanh, square or power public observations. Each model you
counts 1; names and numbers count 0. name is re-fit from its prior on all
For example c*tanh(w) counts 2, and current public data and takes part
each further term c*f(x + k) added in the pool like any other model.
to a sum costs 4. If your count is Reply with one raw JSON object {"
above 15, simplify the expression candidates": [...], "revive": [...]}:
before replying. candidates is the array described
- parameters maps every coefficient used above, and revive lists the chosen
in expression to exactly one of: archive model_id strings exactly as
intercept, signed, positive, shape ( given, or is empty when nothing in
at most one intercept). Priors are the archive deserves another fit.
fixed by these labels; never write
numeric priors. Family dispersion
parameters belong to the family; H EarlierChemBenchDiagnostics
never list them.
- family must be one of constraints.
Scope. TheseearlierChemBenchdiagnosticsex-
allowed_families. If constraints.
structure_expansion is false, aminepredictiontargets,parameterfitting,andcal-
expression must be verbatim one of ibration in a separate development cohort. They
constraints.initial_structures and
are not the runs underlying Figures 2–6 or Ta-
only family may change. If
constraints.family_expansion is ble 2, and their longer budgets, aggregation, and
false, family must equal constraints. supplied-form controls should not be substituted
21

forthecurrentexperimentalprotocols. Theycover model changes 29–44 times. All 54 runs in the
Michaelis–Menten (c0), product inhibition (c2), largerdevelopmentsetendwith12activemodels
andping-pongbi-substrate(c5),eachatthreedif- and none of their original models. These counts
ficulties,withseeds31,37,and41andthreeICL describepoolturnover,notadditionalrecoveries.
repetitions. Runsusethreeinitialand60additional On the 1,000-input ping-pong-easy set, the ex-
observations(n = 63). Tasktablesuse256evalua- act observation mean itself has primary nMSLE
tioninputs;detailedping-pongreconstructionsand 2.78377×10−4. ThefinalEIGprimaryerrorsare
supplied-formcontrolsusetheofficial1,000-input nearthisvaluedespitemuchlowerobservationer-
set. ror. Thisexplainsatarget-dependentplateau,nota
lowerbound: omittingnuisanceeffectscanbringa
Prediction target and aggregation. Table 9
predictionclosertotheprimarylaw.
gives arithmetic seed means for each task. De-
velopment aggregates take their geometric mean, Supplyingtheformversusfittingitsconstants.
unlikethemainfigures,whichaveragelogerrors Table 11 uses 27 frozen 63-observation histo-
over seeds first. Observation-target aggregates riesperdifficulty(nineprompt/designconditions
are EIG 4.52×10−6, Random 2.69×10−5, and and three seeds). These earlier histories used a
ICL 3.92 × 10−4, with EIG lowest on all nine gpt-4oproposerratherthanOpus;noproposeris
tasks. Primary-targetaggregatesare2.15×10−4, calledduringthesupplied-formfits. Thesupplied
3.76×10−4,and2.97×10−4,withthelowesterror log-meanis
on 4, 1, and 4 tasks, respectively. EIG improves
b +log(Enz)+logC +logC
observationerroroverRandomin19/27seedcom- 0 A B
parisons, not every seed. Removing the product- −log(b 1 C B +b 2 C A +C A C B ),
inhibitionhardtaskinarecordedsensitivitycheck
where C ,C are substrates and Enz is enzyme
changestheEIG/Randomratiofrom0.571to0.941 A B
input. Thefreeconditionestimatesb ,b ;thefixed
fortheprimarytargetandfrom0.168to0.362for 1 2
conditionsuppliesthembutstillfitsb andnoise.
theobservationtarget. Thetaskremainsincluded. 0
Inthehardcase,medianerroris3.11×10−2 with
Adiscoveredfamilyanditsfittedpredictor. Ta- free constants versus 9.54 × 10−6 with supplied
ble 10 records first admission of a ping-pong pri- constants. Fortheconstantwhosetruthis50,poste-
mary family. This older classifier accepts addi- riormediansrange10.70–27.61andall27reported
tionalnuisancetermsandisacontainmentdiagnos- 5th–95thpercentileintervalsexclude50. Thiscon-
tic, not the current strict judge. For EIG seed 31, cerns the combined prior, parameterization, data,
theround-9expression(n = 12)is andinferenceprocedure,notSMCalone.
η(x) = a+logX +logX +logX Prediction versus calibration. On ping-pong-
5 1 3
(24) easy (seed 31), EIG and Random have held-
−log{KX +X (X +K )},
3 1 3 a
out negative log likelihoods (NLLs) of −5.173
where X ,X are substrate inputs and X is en- and −5.167, 90% interval coverages of 0.771
1 3 5
zymeconcentration;itslinkisEquation(13). Pos- and 0.901, and mean widths of 0.03917 and
teriormeansK = 1.032andK = 2.060areclose 0.05506, respectively. Across three seeds, EIG-
a
to true values 1 and 2, with particle standard de- minus-Random NLL differences are −0.00546,
viations0.061and0.140. Familyweightexceeds −0.00765, and −0.00235 nats per observation.
0.9999996atfirstadmissioninallsixhistories. These point-error and log-score gains do not es-
Areconstructionof26savedfitsreproducespri- tablishcalibrateduncertaintyacrossworlds.
maryscoreswithin1.11×10−16. Admissioncoin-
cideswithnewdataandrefitting,soerrorchanges
do not isolate its causal effect. The illustration
usesthelowestseed,notarandomsuccess. Stable
dominancerequirestotalclassified-familyweight
toremainatleast0.5thereafter,notcontinuedre-
tention of one expression: the first EIG seed-31
model retires at round 28. Across six histories,
46–66 models enter the pool and the top-weight
22

Table9: EarlierChemBenchdiagnosticnMSLEatn=63on256evaluationinputs. Thesearenotper-taskvalues
forthecurrentmainfigure.
Task PrimaryEIG Primaryrandom PrimaryICL Obs.EIG Obs.random Obs.ICL
|     |     | 2.13×10−4 |     | 2.14×10−4 | 2.08×10−4 |     | 1.69×10−6 |     | 1.11×10−5 | 1.96×10−4 |     |
| --- | --- | --------- | --- | --------- | --------- | --- | --------- | --- | --------- | --------- | --- |
c0easy
c0medium 2.18×10−4 2.79×10−4 2.29×10−5 2.88×10−6 1.36×10−5 2.45×10−4
c0hard 2.17×10−4 2.46×10−4 2.99×10−5 5.99×10−6 8.62×10−6 2.81×10−4
c2easy 1.95×10−4 2.01×10−4 3.65×10−4 5.78×10−6 6.26×10−6 6.62×10−5
c2medium 2.01×10−4 2.25×10−4 1.72×10−4 8.72×10−7 1.22×10−5 2.02×10−4
c2hard 1.94×10−4 1.85×10−2 2.29×10−4 6.71×10−6 1.82×10−2 1.57×10−4
|     |     | 2.41×10−4 |     | 2.18×10−4 | 3.69×10−3 |     | 9.35×10−6 |     | 1.26×10−5 | 3.56×10−3 |     |
| --- | --- | --------- | --- | --------- | --------- | --- | --------- | --- | --------- | --------- | --- |
c5easy
|     |     | 2.16×10−4 |     | 2.30×10−4 | 3.60×10−4 |     | 9.88×10−6 |     | 1.18×10−5 | 3.18×10−4 |     |
| --- | --- | --------- | --- | --------- | --------- | --- | --------- | --- | --------- | --------- | --- |
c5medium
c5hard 2.41×10−4 2.43×10−4 6.68×10−3 8.67×10−6 2.72×10−5 6.78×10−3
EntriesarearithmeticmeansofthreealgorithmseedsorICLreplicates.c0isMichaelis–Menten,c2productinhibition,and
c5ping-pongbi-substrate.AlgorithmseedsdonotchangetheChemBenchtruthworldinthiscohort.
Table10: Earlierping-pong-easyfittedhistoriesontheofficial1,000-inputset. Entryandstabledominanceconcern
thebroaderprimary-familyclassifier. AllerrorsarenMSLE.Finalvaluesusen = 63; admissionroundscount
| observationsacquiredaftern |     |     | =3. |     |     |     |     |     |     |     |     |
| -------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0
|        |      |     | Entry | Stable | Primaryerroratadmission |        |           |       |     | Finalerror |             |
| ------ | ---- | --- | ----- | ------ | ----------------------- | ------ | --------- | ----- | --- | ---------- | ----------- |
| Policy | Seed |     | round | round  |                         | Before |           | After |     | Primary    | Observation |
| EIG    | 31   |     | 9     | 9      | 8.18×10−1               |        | 1.64×10−4 |       |     | 2.72×10−4  | 2.90×10−6   |
| EIG    | 37   |     | 7     | 7      | 8.48×10−1               |        | 4.84×10−4 |       |     | 2.86×10−4  | 1.29×10−5   |
|        |      |     |       |        | 3.12×10−3               |        | 4.65×10−5 |       |     | 2.78×10−4  | 1.04×10−5   |
| EIG    | 41   |     | 18    | 18     |                         |        |           |       |     |            |             |
|        |      |     |       |        | 1.31×10−1               |        | 9.29×10−5 |       |     | 2.76×10−4  | 1.05×10−5   |
| Random | 31   |     | 9     | 9      |                         |        |           |       |     |            |             |
|        |      |     |       |        | 5.65×10−1               |        | 5.27×10−5 |       |     | 2.29×10−4  | 1.39×10−5   |
| Random | 37   |     | 5     | 17     |                         |        |           |       |     |            |             |
| Random | 41   |     | 7     | 7      | 2.66×10−1               |        | 2.07×10−4 |       |     | 2.55×10−4  | 1.19×10−5   |
Table11: Previouslycompletedsupplied-primary-formcontrolsonfrozenc5histories,evaluatedon1,000inputs.
AllentriesareprimarynMSLE.
|     | Difficulty |     | Control            |     | Histories | Minimum      |     |           | Median | Maximum   |     |
| --- | ---------- | --- | ------------------ | --- | --------- | ------------ | --- | --------- | ------ | --------- | --- |
|     | Easy       |     | Constantsestimated |     |           | 27 7.20×10−7 |     | 1.20×10−5 |        | 6.02×10−5 |     |
|     |            |     |                    |     |           | 1.22×10−9    |     | 8.21×10−6 |        | 4.08×10−5 |     |
|     | Easy       |     | Constantssupplied  |     |           | 27           |     |           |        |           |     |
|     |            |     |                    |     |           | 9.19×10−3    |     | 3.11×10−2 |        | 6.82×10−2 |     |
|     | Hard       |     | Constantsestimated |     |           | 27           |     |           |        |           |     |
|     | Hard       |     | Constantssupplied  |     |           | 27 3.85×10−7 |     | 9.54×10−6 |        | 4.44×10−5 |     |
Thesame27savedhistoriesperdifficultyareusedineachfree/fixedpair.Thescale/interceptandobservationnoiseremain
fittedinthesupplied-constantscondition. Theseoldercontrolsarenotcurrent-cohortmeasurements; theyarereported
separatelyfromthemainexperiments.
23