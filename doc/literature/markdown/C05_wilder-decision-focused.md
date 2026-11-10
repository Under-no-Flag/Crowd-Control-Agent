Melding the Data-Decisions Pipeline: Decision-Focused Learning for
|     |     |     |     |     | Combinatorial |     | Optimization |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
BryanWilder,BistraDilkina,MilindTambe
CenterforArtificialIntelligenceinSociety,UniversityofSouthernCalifornia
{bwilder,dilkina,tambe}@usc.edu
8102 voN 12  ]GL.sc[  2v40550.9081:viXra
Abstract unknownquantities;optimizationalgorithmsusethesepre-
dictionstoarriveatadecisionwhichmaximizessomeobjec-
Creating impact in real-world settings requires artificial in- tive.Ourconcernhereiscombinatorialoptimization,which
telligence techniques to span the full pipeline from data, to is ubiquitous in real-world applications of artificial intelli-
predictive models, to decisions. These components are typ- gence, ranging from matching applicants to public housing
| ically | approached | separately: |     | a machine | learning | model is |              |     |        |           |     |            |     |          |
| ------ | ---------- | ----------- | --- | --------- | -------- | -------- | ------------ | --- | ------ | --------- | --- | ---------- | --- | -------- |
|        |            |             |     |           |          |          | to selecting | a   | subset | of movies | to  | recommend. |     | We focus |
firsttrainedviaameasureofpredictiveaccuracy,andthenits
|     |     |     |     |     |     |     | on common | classes | of  | combinatorial |     | problems | which | have |
| --- | --- | --- | --- | --- | --- | --- | --------- | ------- | --- | ------------- | --- | -------- | ----- | ---- |
predictionsareusedasinputintoanoptimizationalgorithm
well-structuredcontinuousrelaxations,e.g.,linearprograms
whichproducesadecision.However,thelossfunctionusedto
andsubmodularmaximization.Avastliteraturehasbeende-
trainthemodelmayeasilybemisalignedwiththeendgoal,
votedtocombinatorialoptimization(Korteetal.2012).Im-
| which | is to make | the | best decisions | possible. |     | Hand-tuning |     |     |     |     |     |     |     |     |
| ----- | ---------- | --- | -------------- | --------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
thelossfunctiontoalignwithoptimizationisadifficultand portantly though, optimization is often insufficient without
error-proneprocess(whichisoftenskippedentirely). the broader pipeline because the objective function is un-
We focus on combinatorial optimization problems and in- knownandmustpredictedviamachinelearning.
troduce a general framework for decision-focused learning, Whilemachinelearninghaswitnessedincrediblegrowth
wherethemachinelearningmodelisdirectlytrainedincon-
|          |            |                  |     |                  |            |            | in recent | years,     | the two | pieces  | of       | the pipeline |       | are treated |
| -------- | ---------- | ---------------- | --- | ---------------- | ---------- | ---------- | --------- | ---------- | ------- | ------- | -------- | ------------ | ----- | ----------- |
| junction | with       | the optimization |     | algorithm        | to produce | high-      |           |            |         |         |          |              |       |             |
|          |            |                  |     |                  |            |            | entirely  | separately | by      | typical | training | approaches.  |       | That is,    |
| quality  | decisions. | Technically,     |     | our contribution |            | is a means |           |            |         |         |          |              |       |             |
|          |            |                  |     |                  |            |            | a system  | designer   | will    | first   | train    | a predictive | model | using       |
ofintegratingcommonclassesofdiscreteoptimizationprob-
|     |     |     |     |     |     |     | some standard |     | measure | of accuracy, |     | e.g., | mean squared | er- |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------- | ------------ | --- | ----- | ------------ | --- |
lemsintodeeplearningorotherpredictivemodels,whichare
rorforaregressionproblem.Then,themodel’spredictions
typicallytrainedviagradientdescent.Themainideaistouse
acontinuousrelaxationofthediscreteproblemtopropagate aregivenasinputtotheoptimizationalgorithmtoproducea
gradientsthroughtheoptimizationprocedure.Weinstantiate decision.Suchtwo-stageapproachesareextremelycommon
thisframeworkfortwobroadclassesofcombinatorialprob- across many domains (Wang et al. 2006; Fang et al. 2016;
lems:linearprogramsandsubmodularmaximization.Experi- Mukhopadhyay et al. 2017; Xue et al. 2016). This process
mentalresultsacrossavarietyofdomainsshowthatdecision- isjustifiedwhenthepredictivemodelisperfect,ornear-so,
focusedlearningoftenleadstoimprovedoptimizationperfor-
sincecompletelyaccuratepredictionsalsoproducethebest
mancecomparedtotraditionalmethods.Wefindthatstandard
|     |     |     |     |     |     |     | decisions. | However, | in  | complex | learning |     | tasks, | all models |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | --- | ------- | -------- | --- | ------ | ---------- |
measuresofaccuracyarenotareliableproxyforapredictive
|         |         |                  |     |         |          |            | will make | errors | and | the training |     | process | implicitly | trades |
| ------- | ------- | ---------------- | --- | ------- | -------- | ---------- | --------- | ------ | --- | ------------ | --- | ------- | ---------- | ------ |
| model’s | utility | in optimization, |     | and our | method’s | ability to |           |        |     |              |     |         |            |        |
offwheretheseerrorswilloccur.Whenpredictionandopti-
specifythetruegoalasthemodel’strainingobjectiveyields
mizationareseparate,thistradeoffisdivorcedfromthegoal
substantialdividendsacrossarangeofdecisionproblems.
ofthebroaderpipeline:tomakethebestdecisionpossible.
|     |     |     |     |     |     |     | We propose |     | a decision-focused |     |     | learning |     | framework |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ------------------ | --- | --- | -------- | --- | --------- |
Introduction whichmeldsthedata-decisionspipelinebyintegratingpre-
|          |         |            |     |              |     |                | diction | and optimization |     | into | a single | end-to-end |     | system. |
| -------- | ------- | ---------- | --- | ------------ | --- | -------------- | ------- | ---------------- | --- | ---- | -------- | ---------- | --- | ------- |
| The goal | in many | real-world |     | applications | of  | artificial in- |         |                  |     |      |          |            |     |         |
telligence is to create a pipeline from data, to predictive That is, the predictive model is trained using the quality
|                   |               |          |           |                     |        |             | of the decisions |           | which        | it induces |          | via the | optimization | al-        |
| ----------------- | ------------- | -------- | --------- | ------------------- | ------ | ----------- | ---------------- | --------- | ------------ | ---------- | -------- | ------- | ------------ | ---------- |
| models,           | to decisions. |          | Together, | these steps         | enable | a form      |                  |           |              |            |          |         |              |            |
|                   |               |          |           |                     |        |             | gorithm.         | Similar   | ideas        | have       | recently | been    | explored     | in the     |
| of evidence-based |               | decision | making    | which               | has    | transforma- |                  |           |              |            |          |         |              |            |
|                   |               |          |           |                     |        |             | context          | of convex | optimization |            | (Donti,  | Amos,   |              | and Kolter |
| tive potential    | across        | domains  |           | such as healthcare, |        | scientific  |                  |           |              |            |          |         |              |            |
2017),buttoourknowledgeoursisthefirstattempttotrain
| discovery, | transportation, |     | and | more (Horvitz |     | and Mitchell |     |     |     |     |     |     |     |     |
| ---------- | --------------- | --- | --- | ------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
2010; Horvitz 2010). This pipeline requires two technical machine learning systems for performance on combinato-
rialdecision-makingproblems.Combinatorialsettingsraise
components:machinelearningmodelsandoptimizational-
newtechnicalchallengesbecausetheoptimizationproblem
| gorithms. | Machine | learning | models | use | the data | to predict |              |          |     |         |          |         |     |             |
| --------- | ------- | -------- | ------ | --- | -------- | ---------- | ------------ | -------- | --- | ------- | -------- | ------- | --- | ----------- |
|           |         |          |        |     |          |            | is discrete. | However, |     | machine | learning | systems |     | (e.g., deep |
neuralnetworks)areoftentrainedviagradientdescent.
| Copyright(cid:13)c | 2019,AssociationfortheAdvancementofArtificial |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------------ | --------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Intelligence(www.aaai.org).Allrightsreserved. Ourfirstcontributionisageneralframeworkfortraining

machinelearningmodelsviatheirperformanceoncombina- manceontheunderlyingoptimizationtask.Definex∗(θ)=
torialproblems.Thestartingpointistorelaxthecombinato- argmax f(x,θ) to be the optimal x for a given θ. The
x∈X
rialproblemtoacontinuousone.Then,weanalyticallydif- endgoalofthedata-decisionspipelineistomaximize
ferentiatetheoptimalsolutiontothecontinuousproblemas
afunctionofthemodel’spredictions.Thisallowsustotrain
|         |            |       |     |              |     |          |         |     |     | E   | [f(x∗(m(y)),θ)] |     |     |     | (1) |
| ------- | ---------- | ----- | --- | ------------ | --- | -------- | ------- | --- | --- | --- | --------------- | --- | --- | --- | --- |
| using a | continuous | proxy | for | the discrete |     | problem. | At test |     |     |     |                 |     |     |     |     |
y,θ∼P
time,weroundthecontinuoussolutiontoadiscretepoint.
|            |     |              |     |                |     |                |     | The classical |       | approach     | to this | problem |         | is a two-stage |     |
| ---------- | --- | ------------ | --- | -------------- | --- | -------------- | --- | ------------- | ----- | ------------ | ------- | ------- | ------- | -------------- | --- |
| Our second |     | contribution | is  | to instantiate |     | this framework |     |               |       |              |         |         |         |                |     |
|            |     |              |     |                |     |                |     | method        | which | first learns | a model |         | using a | task-agnostic  |     |
fortwobroadclassesofcombinatorialproblems:linearpro-
gramsandsubmodularmaximizationproblems.Linearpro- loss function (e.g., mean squared error) and then uses
grammingencapsulatesanumberofclassicalproblemssuch the learned model to solve the optimization problem. The
as shortest path, maximum flow, and bipartite matching. model class will have its own parameterization, which we
|     |     |     |     |     |     |     |     | denote by | m(y,ω). | For | instance, | the | model | class | could |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ------- | --- | --------- | --- | ----- | ----- | ----- |
Submodularmaximization,whichreflectstheintuitivephe-
|        |                |     |          |         |             |     |          | consist of | deep | neural | networks | where |     | ω denotes | the |
| ------ | -------------- | --- | -------- | ------- | ----------- | --- | -------- | ---------- | ---- | ------ | -------- | ----- | --- | --------- | --- |
| nomena | of diminishing |     | returns, | is also | ubiquitous; |     | applica- |            |      |        |          |       |     |           |     |
tions range from social networks (Kempe, Kleinberg, and weights. The two-stage approach first solves the problem
E
Tardos 2003) to recommendation systems (Viappiani and min ω y,θ∼P [L(θ,m(y,ω))], where L is a loss function.
Boutilier 2010). In each case, we resolve a set of technical Suchalossfunctionmeasurestheoverall“accuracy”ofthe
|     |     |     |     |     |     |     |     | model’s | predictions | but | does not | specifically |     | consider | how |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----------- | --- | -------- | ------------ | --- | -------- | --- |
challengestoproducewell-structuredrelaxationswhichcan
mwillfarewhenusedfordecisionmaking.Thequestionwe
beefficientlydifferentiatedthrough.
addressiswhetheritispossibletodobetterbyspecifically
| Finally, | we  | give an | extensive | empirical |     | investigation, |     |     |     |     |     |     |     |     |     |
| -------- | --- | ------- | --------- | --------- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
comparing decision-focused and traditional methods on a trainingthemodeltoperformwellonthedecisionproblem.
seriesofdomains.Decision-focusedmethodsoftenimprove
Previouswork
performanceforthepipelineasawhole(i.e.,decisionqual-
ity)despiteworsepredictiveaccuracyaccordingtostandard There is a growing body of research at the interface of
measures. Intuitively, the predictive models trained via our machine learning and discrete optimization (Vinyals, For-
approachfocusspecificallyonqualitieswhichareimportant tunato, and Jaitly 2015; Bertsimas and Dunn 2017; Khalil
formakinggooddecisions.Bycontrast,moregenericmeth-
|     |     |     |     |     |     |     |     | et al. 2017b; | Khalil | et al. | 2017a). | However, |     | previous | work |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | ------ | ------ | ------- | -------- | --- | -------- | ---- |
ods produce predictions where error is distributed in ways largelyfocusesoneitherusingdiscreteoptimizationtofind
whicharenotalignedwiththeunderlyingtask. anaccuracy-maximizingpredictivemodelorusingmachine
learningtospeedupoptimizationalgorithms.Here,wepur-
Problemdescription sue a deeper synthesis; to our knowledge, this work is the
firsttotrainpredictivemodelsusingcombinatorialoptimiza-
| We consider | combinatorial |     | optimization |     |     | problems | of the |     |     |     |     |     |     |     |     |
| ----------- | ------------- | --- | ------------ | --- | --- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
tionperformancewiththegoalofimprovingdecisionmak-
| form max                                            |                      | f(x,θ),  | where    | X is       | a discrete      | set     | enumer- |             |        |                |                  |            |          |           |       |
| --------------------------------------------------- | -------------------- | -------- | -------- | ---------- | --------------- | ------- | ------- | ----------- | ------ | -------------- | ---------------- | ---------- | -------- | --------- | ----- |
|                                                     | x∈X                  |          |          |            |                 |         |         | ing.        |        |                |                  |            |          |           |       |
| atingthefeasibledecisions.Withoutlossofgenerality,X |                      |          |          |            |                 |         | ⊆       |             |        |                |                  |            |          |           |       |
|                                                     |                      |          |          |            |                 |         |         | The closest | work   | to ours        | in               | motivation | is       | (Donti,   | Amos, |
| {0,1}n                                              | and the              | decision | variable | x          | is a binary     | vector. | The     |             |        |                |                  |            |          |           |       |
|                                                     |                      |          |          |            |                 |         |         | and Kolter  | 2017), | who            | study task-based |            | convex   | optimiza- |       |
| objectivef                                          | dependsonaparameterθ |          |          |            | ∈Θ.Ifθwereknown |         |         |             |        |                |                  |            |          |           |       |
|                                                     |                      |          |          |            |                 |         |         | tion. Their | aim    | is to optimize | a                | convex     | function | which     | de-   |
| exactly,                                            | a wide               | range of | existing | techniques |                 | could   | be used |             |        |                |                  |            |          |           |       |
pendsonalearnedparameter.Asintheirwork,weusethe
| to solve | the problem.    |     | In this    | paper, | we consider |     | the chal- |                         |       |             |     |            |             |           |      |
| -------- | --------------- | --- | ---------- | ------ | ----------- | --- | --------- | ----------------------- | ----- | ----------- | --- | ---------- | ----------- | --------- | ---- |
|          |                 |     |            |        |             |     |           | idea of differentiating |       | through     |     | the KKT    | conditions. |           | How- |
| lenging  | (but prevalent) |     | case where | θ      | is unknown  |     | and must  |                         |       |             |     |            |             |           |      |
|          |                 |     |            |        |             |     |           | ever, their             | focus | is entirely | on  | continuous |             | problems. | Our  |
beinferredfromdata.Forinstance,inbipartitematching,x
discretesettingraisesnewtechnicalchallenges,highlighted
| represents | whether | each | pair | of nodes | were | matched | and θ |     |     |     |     |     |     |     |     |
| ---------- | ------- | ---- | ---- | -------- | ---- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
below.ElmachtoubandGrigas(2017)alsoproposeameans
| contains | the reward | for | matching | each | pair. | In many | appli- |                |            |     |                   |     |     |          |       |
| -------- | ---------- | --- | -------- | ---- | ----- | ------- | ------ | -------------- | ---------- | --- | ----------------- | --- | --- | -------- | ----- |
|          |            |     |          |      |       |         |        | of integrating | prediction |     | and optimization; |     |     | however, | their |
cations,theseaffinitiesarelearnedfromhistoricaldata.
|     |     |     |     |     |     |     |     | method applies |     | strictly | to linear | optimization |     | and | focuses |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --- | -------- | --------- | ------------ | --- | --- | ------- |
Specifically,thedecisionmakerobservesafeaturevector
onlinearpredictivemodelswhileourframeworkappliesto
| y ∈ Y |     |     |     | θ.  |     |     |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
which is correlated with This introduces a learn- nonlinear problems with more general models (e.g., neu-
ingproblemwhichmustbesolvedpriortooptimization.As
|                                                |     |     |     |     |     |     |      | ral networks). | Finally, | some              | work | has         | noted | that two-stage |          |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | ---- | -------------- | -------- | ----------------- | ---- | ----------- | ----- | -------------- | -------- |
| inclassicalsupervisedlearning,weformallymodely |     |     |     |     |     |     | andθ |                |          |                   |      |             |       |                |          |
|                                                |     |     |     |     |     |     |      | methods        | lead to  | poor optimization |      | performance |       | in             | specific |
asdrawnfromajointdistributionP.Ouralgorithmwillob-
domains(BeygelzimerandLangford2009;Fordetal.2015).
| serve training | instances |     | (y ,θ | )...(y | ,θ  | ) drawn | iid from |     |     |     |     |     |     |     |     |
| -------------- | --------- | --- | ----- | ------ | --- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
1 1 N N Our work is also related to recent research in structured
| P. At test | time, | we are | give a | feature | vector | y correspond- |     |            |            |       |     |          |     |       |        |
| ---------- | ----- | ------ | ------ | ------- | ------ | ------------- | --- | ---------- | ---------- | ----- | --- | -------- | --- | ----- | ------ |
|            |       |        |        |         |        |               |     | prediction | (Belanger, | Yang, | and | McCallum |     | 2017; | Tu and |
ingtoanunobserved θ.Ouralgorithmwillusey topredict Gimpel 2018; Niculae et al. 2018; Djolonga and Krause
| a parameter | value | θˆ. Then, | we  | will | solve | the optimization |     |              |      |         |              |     |       |      |          |
| ----------- | ----- | --------- | --- | ---- | ----- | ---------------- | --- | ------------ | ---- | ------- | ------------ | --- | ----- | ---- | -------- |
|             |       |           |     |      |       |                  |     | 2017). which | aims | to make | a prediction |     | lying | in a | discrete |
f(x,θˆ)toobtainadecisionx∗.Ourutilityis
problemmax set. This is fundamentally different than our setting since
x
the objective value that x∗ obtains with respect to the true their goal is to predict an external quantity, not to optimize
butunknownparameterθ,f(x∗,θ). andfindthebestdecisionpossible.However,structuredpre-
Let m : Y → Θ denote a model mapping observed diction sometimes integrates a discrete optimization prob-
features to parameters. Our goal is to (using the training lem as a module within a larger neural network. The clos-
data) find a model m which maximizes expected perfor- est such work technically to ours is (Tschiatschek, Sahin,

andKrause2018),whodesignadifferentiablealgorithmfor
| submodularmaximization                               |     |     | inorderto | predictchoices |     |     | made |     |             |     |                   |        |     |     |     |
| ---------------------------------------------------- | --- | --- | --------- | -------------- | --- | --- | ---- | --- | ----------- | --- | ----------------- | ------ | --- | --- | --- |
|                                                      |     |     |           |                |     |     |      |     | df(x(θˆ),θ) |     | df(x(θˆ),θ)dx(θˆ) |        |     | dθˆ |     |
| byusers.Theirapproachistointroducenoiseintothestan-  |     |     |           |                |     |     |      |     |             |     | =                 |        |     |     |     |
|                                                      |     |     |           |                |     |     |      |     |             |     |                   | dx(θˆ) | dθˆ |     |     |
| dardgreedyalgorithm,makingtheprobabilityofoutputting |     |     |           |                |     |     |      |     |             | dω  |                   |        |     | dω  |     |
agivensetdifferentiable.Therearetwokeydifferencesbe-
tweenourapproaches.First,theirapproachdoesnotapplyto The first term is just the gradient of the objective with
the decision-focused setting because it maximizes the like- respect to the decision variable x, and the last term is the
|     |     |     |     |     |     |     |     | gradient | of the | model’s | predictions | with | respect | to  | its own |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------ | ------- | ----------- | ---- | ------- | --- | ------- |
lihoodofafixedsetbutcannotoptimizeforfindingthebest
internalparameterization.
set.Second,exactlycomputinggradientsfortheiralgorithm
|     |     |     |     |     |     |     |     | The | key is | computing | the | middle | term, which | measures |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --------- | --- | ------ | ----------- | -------- | --- |
requiresmarginalizingoverthek!possiblepermutationsof
theitems,forcingaheuristicapproximationtothegradient. how the optimal decision changes with respect to the pre-
Ourapproachallowsclosed-formdifferentiation. dictionθˆ.Forcontinuousproblems,theoptimalcontinuous
decisionxmustsatisfytheKKTconditions(whicharesuf-
| Some | deep | learning | architectures |     | differentiate | through |     |     |     |     |     |     |     |     |     |
| ---- | ---- | -------- | ------------- | --- | ------------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
gradient descent steps, related to our approach in the sub- ficient for convex problems). The KKT conditions define a
systemoflinearequationsbasedonthegradientsoftheob-
| modular | setting. | Typically, | previous | approaches |     | explicitly |     |     |     |     |     |     |     |     |     |
| ------- | -------- | ---------- | -------- | ---------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
jectiveandconstraintsaroundtheoptimalpoint.Isisknown
unrollT iterationsofgradientdescentinthecomputational
|     |     |     |     |     |     |     |     | that by | applying | the | implicit | function | theorem, | we  | can dif- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | -------- | --- | -------- | -------- | -------- | --- | -------- |
graph(Domke2012).However,thisapproachisusuallyem-
|            |               |     |          |       |      |           |     | ferentiate | the    | solution | to this    | linear | system | (Gould       | et al. |
| ---------- | ------------- | --- | -------- | ----- | ---- | --------- | --- | ---------- | ------ | -------- | ---------- | ------ | ------ | ------------ | ------ |
| ployed for | unconstrained |     | problems | where | each | iteration | is  |            |        |          |            |        |        |              |        |
|            |               |     |          |       |      |           |     | 2016;      | Donti, | Amos,    | and Kolter | 2017). | In     | more detail, | re-    |
asimplegradientstep.Bycontrast,ourcombinatorialprob-
callthatourcontinuousproblemisoverconv(X),thecon-
| lems are | constrained, |     | requiring | a projection | step | to enforce |     |     |     |     |     |     |     |     |     |
| -------- | ------------ | --- | --------- | ------------ | ---- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
vexhullofthediscretefeasiblesolutions.Thissetisapoly-
| feasibility. | Unrolling |     | the projection | step | may | be difficult, |     |             |     |                |     |            |            |     |        |
| ------------ | --------- | --- | -------------- | ---- | --- | ------------- | --- | ----------- | --- | -------------- | --- | ---------- | ---------- | --- | ------ |
|              |           |     |                |      |     |               |     | tope, which | can | be represented |     | via linear | equalities |     | as the |
andwouldincuralargecomputationalcost.Weinsteadex-
set{x:Ax≤b}forsomematrixAandvectorb.Let(x,λ)
| ploit the | fact that | gradient | ascent | converges | to  | a local | opti- |     |     |     |     |     |     |     |     |
| --------- | --------- | -------- | ------ | --------- | --- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
bepairofprimalanddualvariableswhichsatisfytheKKT
mumandanalyticallydifferentiateviatheKKTconditions.
conditions.Thendifferentiatingtheconditionsyieldsthat
Generalframework (cid:20) ∇2f(x,θ) AT (cid:21)(cid:20)dx(cid:21) (cid:20)d∇xf(x,θ)(cid:21)
|     |     |     |     |     |     |     |     |          | x   |            |     | dθ  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | ---------- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     |          |     |            |     | dλ  | =   | dθ  | (2) |
|     |     |     |     |     |     |     |     | diag(λ)A |     | diag(Ax−b) |     |     |     | 0   |     |
dθ
Ourgoalistointegratecombinatorialoptimizationintothe
loop of gradient-based training. That is, we aim to directly By solving this system of linear equations, we can ob-
dx.
trainthepredictivemodelmbyrunninggradientstepsonthe tain the desired term However, the above approach is
dθ
objectiveinEquation1,whichintegratesbothpredictionand a general framework; our main technical contribution is to
instantiateitforspecificclassesofcombinatorialproblems.
optimization.Theimmediatedifficultyisthedependenceon
|     |     |     |     |     |     |     |     | Specifically, | we  | need | (1) an | appropriate | continuous |     | relax- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ---- | ------ | ----------- | ---------- | --- | ------ |
x∗(m(y,ω)).Thistermisproblematicfortworeasons.First,
itisadiscretequantitysincex∗ isadecisionfromabinary ation, along with a means of solving the continuous opti-
set. This immediately renders the output nondifferentiable mization problem and (2) efficient access to the terms in
withrespecttothemodelparametersω.Second,evenifx∗ Equation 2 which are needed for the backward pass (i.e.,
gradientcomputation).Weprovidebothingredientsfortwo
| were continuous, |     | it is | still defined | as the | solution | to  | an op- |     |     |     |     |     |     |     |     |
| ---------------- | --- | ----- | ------------- | ------ | -------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
broadclassesofproblems:linearprogrammingandsubmod-
| timization | problem, | socalculating |     | a gradient |     | requires | us to |     |     |     |     |     |     |     |     |
| ---------- | -------- | ------------- | --- | ---------- | --- | -------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
differentiatethroughtheargmaxoperation. ularmaximization.Ineachsetting,thehigh-levelchallenge
istoensurethatthecontinuousrelaxationisdifferentiable,a
| We resolve | both | difficulties |     | by considering |     | a continuous |     |     |     |     |     |     |     |     |     |
| ---------- | ---- | ------------ | --- | -------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
featurenotsatisfiedbynaivealternatives.Wealsoshowhow
relaxationofthecombinatorialdecisionproblem.Weshow
toefficientlycomputetermsneededforthebackwardpass,
| that for | a broad | class | of combinatorial |     | problems, | there | are |     |     |     |     |     |     |     |     |
| -------- | ------- | ----- | ---------------- | --- | --------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
especiallyforthemoreintricatesubmodularcase.
appropriatecontinuousrelaxationssuchthatwecananalyti-
callyobtainderivativesofthecontinuousoptimizerwithre-
Linearprogramming
| spect to | the model | parameters. |     | This allows | us  | to train | any |     |     |     |     |     |     |     |     |
| -------- | --------- | ----------- | --- | ----------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
differentiable predictive model via gradient descent on a Thefirstsettingthatweconsideriscombinatorialproblems
continuous surrogate to Equation 1. At test time, we solve which can be expressed as a linear program with equality
thetruediscreteproblembyroundingthecontinuouspoint. andinequalityconstraintsintheform
| Morespecifically,werelaxthediscreteconstraintx |     |     |     |     |     |     | ∈ X |     |     |     |     |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
tothecontinuousonex∈conv(X)whereconvdenotesthe
|        |           |      |          |           |        |     |        |     |     | maxθTx | s.t. | Ax=b, | Gx≤h |     | (3) |
| ------ | --------- | ---- | -------- | --------- | ------ | --- | ------ | --- | --- | ------ | ---- | ----- | ---- | --- | --- |
| convex | hull. Let | x(θ) | = argmax | x∈conv(X) | f(x,θ) |     | denote |     |     |        |      |       |      |     |     |
theoptimalsolutiontothecontinuousproblem.Totrainour Exampleproblemsincludeshortestpath,maximumflow,
predictivemodel,wewouldliketocomputegradientsofthe bipartite matching, and a range of other domains. For in-
whole-pipelineobjectivegivenbyEquation1,replacingthe stance, in a shortest path problem θ contains the cost for
discretequantityx∗ withthecontinuousx.Wecanobtaina traversing each edge, and we are interested in problems
stochasticgradientestimatebysamplingasingle(y,θ)from where the true costs are unknown and must be predicted.
thetrainingdata.Onthissample,thechainrulegives Since the LP can be regarded as a continuous problem (it

justhappensthattheoptimalsolutionsintheseexampledo- Continuous relaxation: We employ the canonical con-
mains are integral), we could attempt to apply Equation 2 tinuous relaxation for submodular set functions, which as-
anddifferentiatethesolution.Thisapproachrunsintoanim- sociates each set function f with its multilinear extension
mediatedifficulty:theoptimalsolutiontoanLPmaynotbe F (Calinescu et al. 2011). We can view a set function as
differentiable (or even continuous) with respect to θ. This defined on the domain {0,1}|V|, where each element is an
is because the optimal solution may “jump” to a different indicatorvectorwhichtheitemscontainedintheset.Theex-
vertex.Formally,theleft-handsidematrixinEquation2be- tensionF isacontinuousfunctiondefinedonthehypercube
comessingularsince∇2f(x,θ)isalwayszero.Weresolve [0,1]|V|. We interpret a given fraction vector x ∈ [0,1]|V|
x
thischallengebyinsteadsolvingtheregularizedproblem asgivingthemarginalprobabilitythateachitemisincluded
in the set. F(x) is the expected value of f(S) when each
item i is included in S independently with probability x .
maxθTx−γ||x||2 s.t. Ax=b, Gx≤h (4) (cid:80) (cid:81) (cid:81) i
2 Inotherwords,F(x)= S⊆V f(S) i∈S x i i(cid:54)∈S 1−x i .
While this definition sums over exponentially many terms,
which introduces a penalty proportional to the squared
arbitrarily close approximations can be obtained via ran-
norm of the decision vector. This transforms the LP into a
domsampling.Further,closedformsareavailableformany
strongly concave quadratic program (QP). The Hessian is
given by ∇2f(x,θ) = −2γI (where I is the identity ma- cases of interest (Iyer, Jegelka, and Bilmes 2014). Impor-
x tantly, well-known rounding algorithms (Calinescu et al.
trix), which renders the solution differentiable under mild
2011) can convert a fractional point x to a set S satisfying
conditions(seesupplementforproof):
E[f(S)]≥F(x);i.e.,theroundingislossless.
Theorem 1. Let x(θ) denote the optimal solution of Prob- As a proxy for the discrete problem max f(S), we
|S|≤k
lem4.ProvidedthattheproblemisfeasibleandallrowsofA
can instead solve max F(x), where X = {x ∈
x∈conv(X)
arelinearlyindependent,x(θ)isdifferentiablewithrespect {0,1}|V| : (cid:80) x ≤ k}.Unfortunately,F isnotingeneral
to θ almost everywhere. If A has linearly dependent rows, i i
concave.Nevertheless,manyfirst-orderalgorithmsstillob-
removing these rows yields an equivalent problem which is
tainaconstantfactorapproximation.Forinstance,avariant
differentiablealmosteverywhere.Whereverx(θ)isdifferen-
of the Frank-Wolfe algorithm solves the continuous maxi-
tiable,itsatisfiestheconditionsinEquation2.
mization problem with the optimal approximation ratio of
Moreover,wecancontrolthelossthatregularizationcan (1−1/e)(Calinescuetal.2011;Bianetal.2017).
causeontheoriginal,linearproblem: However, non-concavity complicates the problem of dif-
Theorem2. DefineD = max ||x−y||2 asthe ferentiating through the continuous optimization problem.
x,y∈conv(X) Any polynomial-time algorithm can only be guaranteed to
squareddiameterofthefeasiblesetandOPT tobetheop-
timalvalueforProblem3.Wehaveθ(cid:62)x(θ)≥OPT −γD. output a local optimum, which need not be unique (com-
pared to strongly convex problems, where there is a single
Together, these results give us a differentiable surrogate global optimum). Consequently, the algorithm used to se-
whichstillenjoysanapproximationguaranteerelativetothe lect x(θ) might return a different local optimum under an
integral problem. Computing the backward pass via Equa- infinitesimalchangetoθ.Forinstance,theFrank-Wolfeal-
tion2isnowstraightforwardsincealltherelevanttermsare gorithm (the most common algorithm for continuous sub-
easilyavailable.Since∇ θ(cid:62)x=θ,wehave d∇xf(x,θ) =I. modularmaximization)solvesalinearoptimizationproblem
x dθ
Allothertermsareeasilycomputedfromtheoptimalprimal- ateachstep.Since(asnotedabove),thesolutiontoalinear
dualpair(x,λ)whichisoutputbystandardQPsolvers.We problem may be discontinuous in θ, this could render the
canalsoleveragearecentQPsolver(AmosandKolter2017) outputoftheoptimizationproblemnondifferentiable.
which maintains a factorization of the KKT matrix for a Weresolvethisdifficultythroughacarefulchoiceofopti-
faster backward pass. At test time, we simply set γ = 0 mizationalgorithmfortheforwardpass.Specifically,weuse
toproduceanintegraldecision. applyprojectedstochasticgradientascent(SGA),whichhas
recently been shown to obtain a 1-approximation for con-
2
Submodularmaximization tinuoussubmodularmaximization(Hassani,Soltanolkotabi,
andKarbasi2017).AlthoughSGAisonlyguaranteedtofind
We consider problems where the underlying objective to
alocaloptimum,eachiterationappliespurelydifferentiable
maximizeasetfunctionf : 2V → R,whereV isaground
computations (a gradient step and projection onto the set
setofitems.AsetfunctionissubmodularifforanyA⊆B
conv(X)),and sothe finaloutput after T iterationswill be
andanyv ∈V\B,f(A∪{v})−f(A)≥f(B∪{v})−f(B).
differentiable as well. Provided that T is sufficiently large,
We will restrict our consideration to submodular functions
this output will converge to a local optimum, which must
which are monotone (f(A∪{v})−f(A) ≥ 0 ∀A,v) and
satisfy the KKT conditions. Hence, we can apply our gen-
normalized f(∅) = 0. This class of functions contains
eral approach to the local optimum returned by SGA. The
many combinatorial problems which have been considered
followingtheoremshowsthatthelocaloptimaofthemulti-
in machine learning and artificial intelligence (e.g., influ-
linearextensionaredifferentiable:
ence maximization, facility location, diverse subset selec-
tion,etc.).Wefocusonthecardinality-constrainedoptimiza- Theorem3. Supposethatx∗isalocalmaximumofthemul-
tion problem max f(S), thoughour frameworkeasily tilinearextension,i.e,.,∇ F(x∗,θ)=0and∇2F(x∗,θ)(cid:31)
|S|≤k x x
accommodatesmoregeneralmatroidconstraints. 0.Then,thereexistsaneighborhoodI aroundx∗ suchthat

themaximizerofF(·,θ)withinI∩conv(X)isdifferentiable andwecanobtaintheexpression
almost everywhere as a function of θ, with dx(θ) satisfying
theconditionsinEquation2. dθ (cid:40) (cid:81)
d −θ x 1−x θ ifk (cid:54)=i
∇ F(x,θ)= ij k (cid:96)(cid:54)=i,k (cid:96) (cid:96)j
We remark that Theorem 3 requires a local maximum, dθ xi (cid:81) 1−x θ otherwise.
whilegradientascentmayintheoryfindsaddlepoints.How- kj k(cid:54)=i k kj
ever, recent work shows that random perturbations ensure
Experiments
thatgradientascentquicklyescapessaddlepointsandfinds
We conduct experiments across a variety of domains in or-
anapproximatelocaloptimum(Jinetal.2017).
dertocompareourdecision-focusedlearningapproachwith
Efficient backward pass: We now show how the terms
traditional two stage methods. We start out by describing
needed to compute gradients via Equation 2 can be effi-
the experimental setup for each domain. Then, we present
ciently obtained. In particular, we need access to the opti-
mal dual variable λ as well as the term d∇xF(x,θ). These resultsforthecompletedata-decisionspipelineineachdo-
dθ main (i.e., the final solution quality each method produces
were easy to obtain in the LP setting but the submodular
ontheoptimizationproblem).Wefindthatdecision-focused
setting requires some additional analysis. Nevertheless, we
learning almost always outperforms two stage approaches.
showthatbothcanbeobtainedefficiently.
Toinvestigatethisphenomenon,weshowmoredetailedre-
Optimal dual variables: SGA only produces the opti-
sults about what each model learns. Two stage approaches
malprimalvariablex,notthecorrespondingdualvariableλ
typically learn predictive models which are more accurate
whichisrequiredtosolveEquation2inthebackwardpass.
according to standard measures of machine learning ac-
We show that for cardinality-constrained problems, we can
curacy. However, decision-focused methods learn qualities
obtaintheoptimaldualvariablesanalyticallygivenaprimal
which are important for optimization performance even if
solution x. Let λL be the dual variable associated with the
constraintx ≥ 0 i ,λU withx ≤ 1andλS with (cid:80) x ≤ k. thisleadstoloweraccuracyinanoverallsense.
i i i i i Budget allocation: We start with a synthetic domain
BydifferentiatingtheLagrangian,anyoptimumsatisfies
which allows us to illustrate how our methods differ from
traditionalapproachesandexplorewhenimproveddecision
∇ f(x)−λL+λU +λS =0 ∀i making is achievable. This example concerns budget allo-
xi i i i
cation, a submodular maximization problem which models
where complementary slackness requires that λL = 0 if
i anadvertiser’schoiceofhowtodivideafinitebudgetk be-
x > 0 and λU = 0 if x < 1. Further, it is easy to see
i i i tween a set of channels. There is a set of customers R and
that for all i with 0 < x < 1, ∇ f(x) must be equal. (cid:80) (cid:81)
Otherwise,xcouldnotbe i (locally)o x p i timalsincewecould theobjectiveisf(S) = v∈R 1− u∈S (1−θ uv ),where
θ is the probability that advertising on channel u will
uv
increasetheobjectivebyfindingapairi,j with∇ f(x)>
xi reachcustomerv.Thisistheexpectednumberofcustomers
∇ f(x), increasing x , and decreasing x . Let ∇ denote
xj i j ∗ reached.Variantsonthisproblemhavebeenthesubjectofa
thesharedgradientvalueforfractionalentries.Wecansolve
greatdealofresearch(Alon,Gamzu,andTennenholtz2012;
theaboveequationandexpresstheoptimaldualvariablesas
Somaetal.2014;Miyauchietal.2015).
Inourproblem,thematrixθisnotknowninadvanceand
λS =−∇ , λL =λS −∇ f, λU =∇ f −λS mustbelearnedfromdata.Thegroundtruthmatriceswere
∗ i xi i xi
generated using the Yahoo webscope (Yahoo 2007) dataset
where the expressions for λL and λU apply only when
i i whichlogsbidsplacedbyadvertisersonasetofphrases.In
x = 0andx = 1respectively(otherwise,complementary
i i ourproblem,thephrasesarechannelsandtheaccountsare
slacknessrequiresthesevariablesbesetto0).
customers. Each instance samples a random subset of 100
Computing d ∇ F(x,θ): We show that this term can
dθ x channelsand500customers.Foreachedge(u,v)presentin
beobtainedinclosedformforthecaseofprobabilisticcov-
the dataset, we sample θ uniformly at random in [0,0.2].
uv
eragefunctions,whichincludesmanycasesofpracticalin-
For each channel u, we generate a feature vector from that
terest (e.g. budget allocation, sensor placement, facility lo-
channel’srowofthematrix,θ viacomplexnonlinearfunc-
u
cation,etc.).However,ourframeworkcanbeappliedtoarbi-
tion.Specifically,θ ispassedthrougha5-layerneuralnet-
u
trarysubmodularfunctions;wefocushereoncoveragefunc-
workwithrandomweightmatricesandReLUactivationsto
tionsjustbecausetheyareparticularlycommoninapplica-
obtainafeaturevectory .Thelearningtaskistoreconstruct
u
tions. A coverage function takes the following form. There
θ fromy .Theoptimizationtaskistoselectk channelsin
asetofitemsU,andeachj ∈ U hasaweightw .Theal- u u
j ordertomaximizethenumberofcustomersreached.
gorithm can choose from a ground set V of actions. Each
Bipartite matching: This problem occurs in many do-
actiona coverseachitemj independentlywithprobability
i mains; e.g., bipartite matching has been used to model the
θ .Weconsiderthecasewheretheprobabilitiesθarebeun-
ij problemofapublichousingprogramsmatchinghousingre-
knownandmustbepredictedfromdata.Forsuchproblems,
sources to applicants (Benabbou et al. 2018) or platforms
themultilinearextensionhasaclosedform
matchingadvertiserswithusers(BellurandKulkarni2007).
Ineachofthesecases,therewardtomatchinganytwonodes
(cid:32) (cid:33)
(cid:88) (cid:89) isnotinitiallyknown,butisinsteadpredictedfromthefea-
F(x,θ)= w 1− 1−x θ
j ij ij tures available for both parties. Bipartite matching can be
j∈U i∈V formulated as a linear program, allowing us to apply our

Table1:Solutionqualityofeachmethodforthefulldata-decisionspipeline.
|     |     |     |     | Budgetallocation |     |     | Matching |     | Diverserecommendation |     |     |     |
| --- | --- | --- | --- | ---------------- | --- | --- | -------- | --- | --------------------- | --- | --- | --- |
|     | k=  | 5   |     | 10               |     | 20  | −        |     | 5                     |     | 10  | 20  |
NN1-Decision 49.18±0.24 72.62±0.33 98.95±0.46 2.50±0.56 15.81±0.50 29.81±0.85 52.43±1.23
NN2-Decision 44.35±0.56 67.64±0.62 93.59±0.77 6.15±0.38 13.34±0.77 26.32±1.38 47.79±1.96
NN1-2Stage 32.13±2.47 45.63±3.76 61.88±4.10 2.99±0.76 4.08±0.16 8.42±0.29 19.16±0.57
NN2-2Stage 9.69±0.05 18.93±0.10 36.16±0.18 3.49±0.32 11.63±0.43 22.79±0.66 42.37±1.02
RF-2Stage 48.81±0.32 72.40±0.43 98.82±0.63 3.66±0.26 7.71±0.18 15.73±0.34 31.25±0.64
Random 9.69±0.04 18.92±0.09 36.13±0.14 2.45±0.64 8.19±0.19 16.15±0.35 31.68±0.71
decision-focused approach. The learning problem is to use we randomly divided the instances into 80% training and
nodefeaturestopredictwhethereachedgeispresentorab- 20%test.Allresultsareaveragedover30randomsplits.Our
sent(aclassificationproblem).Theoptimizationproblemis decision-focused framework was instantiated using feed-
tofindamaximummatchinginthepredictedgraph. forward,fullyconnectedneuralnetworksastheunderlying
|     |             |     |          |         |         |            | predictive | model. All | networks | used | ReLU activations. | We  |
| --- | ----------- | --- | -------- | ------- | ------- | ---------- | ---------- | ---------- | -------- | ---- | ----------------- | --- |
| Our | experiments | use | the cora | dataset | (Sen et | al. 2008). |            |            |          |      |                   |     |
Thenodesarescientificpapersandedgesrepresentcitation. experimentedwithnetworkswith1layer,representingare-
Eachnode’sfeaturevectorindicatingwhethereachwordin stricted class of models, and 2-layer networks, where the
avocabularyappearedinthepaper(thereare1433suchfea- hiddenlayer(ofsize200)givesadditionalexpressivepower.
|         |             |       |     |             |          |         | We compared      | two      | training | methods.       | First, | the decision- |
| ------- | ----------- | ----- | --- | ----------- | -------- | ------- | ---------------- | -------- | -------- | -------------- | ------ | ------------- |
| tures). | The overall | graph | has | 2708 nodes. | In order | to con- |                  |          |          |                |        |               |
|         |             |       |     |             |          |         | focused approach | proposed |          | above. Second, | a      | two stage ap- |
structinstancesforthedecisionproblem,wepartitionedthe
completegraphinto27instances,eachwith100nodes,us- proach that uses a machine learning loss function (mean
ingmetis(KarypisandKumar1998).Wedividedthenodes squared error for regression tasks and cross-entropy loss
in each instance into the sides of a bipartite graph (of 50 for classification). This allows us to isolate the impact of
thetrainingmethodsincebothusethesameunderlyingar-
| nodes | each)      | such that    | the number | of edges   | crossing | sides      |             |                 |     |                 |     |                |
| ----- | ---------- | ------------ | ---------- | ---------- | -------- | ---------- | ----------- | --------------- | --- | --------------- | --- | -------------- |
|       |            |              |            |            |          |            | chitecture. | We experimented |     | with additional |     | layers but ob- |
| was   | maximized. | The learning |            | problem is | much     | more chal- |             |                 |     |                 |     |                |
lengingthanbefore:unlikeinbudgetallocation,thefeatures served little benefit for either method. All networks were
donotcontainenoughinformationtoreconstructthecitation trained using Adam with learning rate 10−3. We refer to
network. However, a decision maker may still benefit from the 1-layer decision focused network as NN1-Decision and
leveragingwhateversignalisavailable. the 1-layer two stage network as NN1-2Stage (with analo-
gousnamesforthe2-layernetworks).Wealsocomparedtoa
| Diverse | recommendation: |     |     | One application |     | of submod- |     |     |     |     |     |     |
| ------- | --------------- | --- | --- | --------------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
ular optimization is to select diverse sets of item, e.g. for randomforestensembleof100decisionstrees(RF-2Stage).
recommendationsystemsordocumentsummarization.Sup- Gradient-basedtrainingcannotbeappliedtorandomforests,
|     |     |     |     |     |     |     | so benchmark | represents | a   | strong predictive |     | model which |
| --- | --- | --- | --- | --- | --- | --- | ------------ | ---------- | --- | ----------------- | --- | ----------- |
posethateachitemiisassociatedwithasetoftopicst(i).
canbeusedbytwostageapproachesbutnotbyourframe-
| Then,                                     | we aim | to select | a set | of k items | which            | collectively      |                                                  |     |     |     |     |     |
| ----------------------------------------- | ------ | --------- | ----- | ---------- | ---------------- | ----------------- | ------------------------------------------------ | --- | --- | --- | --- | --- |
|                                           |        |           |       |            | (cid:12)(cid:83) | (cid:12)          | work.Lastly,weshowperformanceforarandomdecision. |     |     |     |     |     |
| coverasmanytopicsaspossible:f(S)=(cid:12) |        |           |       |            |                  | t(i)(cid:12).Such |                                                  |     |     |     |     |     |
i∈S
formulations have been used across recommendation sys- Solutionquality: Table1showsthesolutionqualitythat
tems (Ashkan et al. 2015), text summarization (Takamura each approaches obtains on the full pipeline; i.e., the ob-
andOkumura2009),websearch(Agrawaletal.2009)and jectivevalueofitsdecisionevaluatedusingthetrueparam-
imagesegmentation(Prasad,Jegelka,andBatra2014). eters. Each value is the mean (over the 30 iterations) and
Inmanyapplications,theitem-topicassociationst(i)are a bootstrapped 95% confidence interval. For the budget al-
not known in advance. Hence, the learning task is to pre- location and diverse recommendation tasks, we varied the
budgetk.Thedecision-focusedmethodsobtainthehighest-
| dict | a binary | matrix θ | where | θ ij is 1 if | item i covers | topic |     |     |     |     |     |     |
| ---- | -------- | -------- | ----- | ------------ | ------------- | ----- | --- | --- | --- | --- | --- | --- |
j and 0 otherwise. The optimization task is to find a set of performance across the board, tied with random forests on
kitemsmaximizingthenumberoftopicscoveredaccording thesyntheticbudgetallocationtask.
toθ.Weconsiderarecommendationsystemsproblembased
|     |     |     |     |     |     |     | We now | consider | each individual |     | domain, | starting with |
| --- | --- | --- | --- | --- | --- | --- | ------ | -------- | --------------- | --- | ------- | ------------- |
ontheMovielensdataset(GroupLens2011)inwhich2113
|     |     |     |     |     |     |     | budget allocation. |     | Both decision-focused |     | methods | substan- |
| --- | --- | --- | --- | --- | --- | --- | ------------------ | --- | --------------------- | --- | ------- | -------- |
usersrate10197movies(thoughnoteveryuserratedevery tially outperform the two-stage neural networks, obtaining
movie). The items are the movies, while the topics are the atleast37%greaterobjectivevalue.Thisdemonstratesthat
top500actors.Inourproblem,themovie-actorassignments with fixed predictive architecture, decision-focused learn-
areunknown,andmustbepredictedonlyfromuserratings. ingcangreatlyimprovesolutionquality.NN1-Decisionper-
Thisisamultilabelclassificationproblemwhereweattempt
formssomewhatbetterthanNN2-Decision,suggestingthat
topredictwhichactorsareassociatedwitheachmovie.We thesimplerclassofmodelsiseasiertotrain.However,NN1-
randomly divided the movies into 101 problem instances, 2Stage performs significantly worse than NN1-Decision,
eachwith100movies.Thefeaturematrixycontainstherat- indicating that alignment between training and the deci-
ingsgivenbyeachofthe2113usersforthe100moviesin sionproblemishighlyimportantforsimplemodelstosuc-
theinstance(withzeroswherenoratingispresent).
ceed.RF-2StageperformsessentiallyequivalentlytoNN1-
Algorithms and experimental setup: In each domain, Decision. This is potentially surprising since random for-

Table2:Accuracyofeachmethodaccordingtostandardmeasures.
|     |     | Budgetallocation |     |     |     |     | Matching |     |     |     | Diverserecommendation |     |     |     |     |
| --- | --- | ---------------- | --- | --- | --- | --- | -------- | --- | --- | --- | --------------------- | --- | --- | --- | --- |
|     |     |                  | MSE |     |     | CE  |          | AUC |     |     |                       | CE  |     | AUC |     |
NN1-Decision 0.8673e-02±1.83e-04 0.994±0.002 0.501±0.011 1.053±0.005 0.593±0.003
NN2-Decision 1.7118e-02±2.65e-04 0.689±0.004 0.560±0.006 1.004±0.022 0.577±0.008
NN1-2Stage 0.0501e-02±2.67e-06 0.696±0.001 0.499±0.013 0.703±0.001 0.389±0.003
NN2-2Stage 0.0530e-02±2.27e-06 0.223±0.005 0.498±0.007 0.690±0.000 0.674±0.004
RF-2Stage 0.0354e-02±4.17e-06 0.693±0.000 0.500±0.000 0.689±0.000 0.500±0.000
15
| a   |     |     |     |     |     |     |     | hturt dnuorG |     | r2=0.94 |     | hturt dnuorG |     | r2=0.64 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | ------- | --- | ------------ | --- | ------- | --- |
20
0.175
10
|     |     |     |     |     |     | 0.150 |     |     |     |     |     | 10  |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
5
|     |     |     |     |     |     | 0.125 |     | 0                    |           |      |      | 0    |                      |           |      |
| --- | --- | --- | --- | --- | --- | ----- | --- | -------------------- | --------- | ---- | ---- | ---- | -------------------- | --------- | ---- |
| b   |     |     |     |     |     |       |     | 13.0                 | 13.5 14.0 | 14.5 | 15.0 | 0.00 | 0.05                 | 0.10 0.15 | 0.20 |
|     |     |     |     |     |     |       |     | Predicted out-weight |           |      |      |      | Predicted out-weight |           |      |
0.100
|     |     |     |     |     |     |     |     | Figure 2: | Left: our | method’s | predicted |     | total | out-weight | for |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- | -------- | --------- | --- | ----- | ---------- | --- |
0.075
eachitem.Right:predictionsfromtwostagemethod.
0.050
c
0.025
showmeansquarederror(MSE).Forbudgetallocationand
|     |     |     |     |     |     | 0.000 |     | diverserecommendation,wefixedk |     |         |      | =10.      |     |        |          |
| --- | --- | --- | --- | --- | --- | ----- | --- | ------------------------------ | --- | ------- | ---- | --------- | --- | ------ | -------- |
|     |     |     |     |     |     |       |     | The two-stage                  |     | methods | are, | in almost | all | cases, | signifi- |
Figure1:(a)groundtruth(b)NN1-2Stage(c)NN1-Decision
cantlymoreaccuratethanthedecision-focusednetworksde-
|                |      |            |       |        |     |         |     | spite their     | worse              | solution | quality.         | Moreoever, |          | no accuracy |      |
| -------------- | ---- | ---------- | ----- | ------ | --- | ------- | --- | --------------- | ------------------ | -------- | ---------------- | ---------- | -------- | ----------- | ---- |
|                |      |            |       |        |     |         |     | measure         | is well-correlated |          | with             | solution   | quality. | On          | bud- |
| est are a much | more | expressive | model | class. | As  | we will |     |                 |                    |          |                  |            |          |             |      |
|                |      |            |       |        |     |         |     | get allocation, | the                | two      | decision-focused |            | networks | have        | the  |
seelater,muchoftherandomforest’ssuccessisduetothe
worstMSEbutthebestsolutionquality.Onbipartitematch-
factthatthefeaturesinthissyntheticdomainareveryhigh-
|     |     |     |     |     |     |     |     | ing, NN2-2Stage |     | has | better | cross-entropy |     | loss but | much |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | ------ | ------------- | --- | -------- | ---- |
signal; indeed, they suffice for near-perfect reconstruction. worse solution quality than NN2-Decision. On diverse rec-
Thenexttwodomains,bothbasedonrealdata,explorelow- ommendation,NN2-2StagehasthebestAUCbutworseso-
signalsettingswherehighlyaccuraterecoveryisimpossible.
lutionqualitythaneitherdecision-focusednetwork.
In bipartite matching, NN2-Decision obtains the high- Thisincongruityraisesthequestionofwhatdifferentiates
est overall performance, making nearly over 70% more the predictive models learned via decision-focused train-
matches than the next best method (RF-2Stage, followed ing. We now show more a more detailed exploration of
| closely by NN2-2Stage). |            |     | Both 1-layer | models       | perform  | ex- |     |              |              |      |        |           |              |            |        |
| ----------------------- | ---------- | --- | ------------ | ------------ | -------- | --- | --- | ------------ | ------------ | ---- | ------ | --------- | ------------ | ---------- | ------ |
|                         |            |     |              |              |          |     |     | each model’s | predictions. |      | Due    | to space  | constraints, |            | we fo- |
| tremely poorly,         | indicating |     | that the     | more complex | learning |     |     |              |              |      |        |           |              |            |        |
|                         |            |     |              |              |          |     |     | cus on the   | simpler      | case | of the | synthetic | budget       | allocation |        |
problem requires a more expressive model class. However, task,comparingNN1-DecisionandNN1-2Stage.However,
thehighlyexpressiveRF-2Stagedoesonlymarginallybetter thehigher-levelinsightsgeneralizeacrossdomains(seethe
thanNN2-2Stage,demonstratingthecriticalroleofaligning supplementformoredetailedvisualizations).
traininganddecisionmaking.
|     |     |     |     |     |     |     |     | Figure | 1 shows | each | model’s | predictions |     | on an example |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ------- | ---- | ------- | ----------- | --- | ------------- | --- |
In the diverse recommendation domain, NN1-Decision instance.Eachheatmapshowsapredictedmatrixθ,where
has the best performance, followed closely by NN2- darkentriescorrespondtoahighpredictionandlightentries
Decision.NN2-2Stagetrailsby23%,andNN1-2Stageper- tolow.Thefirstmatrixisthegroundtruth.Thesecondma-
| forms extremely | poorly. | This | highlights | the | importance | of  |     |             |            |      |     |             |     |               |     |
| --------------- | ------- | ---- | ---------- | --- | ---------- | --- | --- | ----------- | ---------- | ---- | --- | ----------- | --- | ------------- | --- |
|                 |         |      |            |     |            |     |     | trix is the | prediction | made | by  | NN1-2Stage, |     | which matches |     |
thetrainingmethodwithinthesameclassofmodels:NN1-
theoverallsparsityofthetrueθbutfailstorecoveralmostall
Decision obtains approximately 2.7 times greater objective ofthetrueconnections.ThelastmatrixcorrespondstoNN1-
valuethanNN1-2Stage.RF-2Stagealsoperformspoorlyin Decision and appears completely dissimilar to the ground
this domain, and is seemingly unable to extract any signal truth.Nevertheless,theseseeminglynonsensicalpredictions
whichboostsdecisionqualityabovethatofrandom. leadtothebestqualitydecisions.
Exploration of learned models: We start out by show- To investigate the connection between predictions and
ingtheaccuracyofeachmethodaccordingtostandardmea- decision, Figure 2 aggregates each model’s predictions at
sures,summarizedinTable2.Forclassificationdomains(di- the channel level. Formally, we examine the predicted out-
verse recommendation, matching), we show cross-entropy weightforeachchannelu,i.e.,thesumoftherowθ .This
u
loss(whichisdirectlyoptimizedbythetwostagenetworks) is a coarse measure of u’s importance for the optimiza-
andAUC.Forregression(thebudgetallocationdomain),we tionproblem;channelswithconnectionstomanycustomers

are more likely to be good candidates for the optimal set. [DjolongaandKrause2017] Djolonga, J., and Krause, A.
Surprisingly,NN1-Decision’spredictedout-weightsareex- 2017. Differentiable learning of submodular models. In
tremely well correlated with the ground truth out-weights NIPS,1013–1023.
(r2 =0.94).However,theabsolutemagnitudeofitspredic-
|           |         |     |                  |     |          |           | [Domke2012]                 |     | Domke, | J. 2012. |                             | Generic | methods | for |
| --------- | ------- | --- | ---------------- | --- | -------- | --------- | --------------------------- | --- | ------ | -------- | --------------------------- | ------- | ------- | --- |
| tions are | skewed: | the | bulk of channels |     | have low | outweight |                             |     |        |          |                             |         |         |     |
|           |         |     |                  |     |          |           | optimization-basedmodeling. |     |        |          | InArtificialIntelligenceand |         |         |     |
(lessthan1),butNN1-Decision’spredictionsareallatleast
Statistics,318–326.
13.BycontrastNN1-2Stagehaspoorercorrelation,making
|     |     |     |     |     |     |     | [Donti,Amos,andKolter2017] |     |     |     | Donti, | P.; Amos, | B.; | and |
| --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- | --- | ------ | --------- | --- | --- |
itlessusefulforidentifyingtheoutlierswhichcomprisethe
|            |               |     |                   |        |            |          | Kolter, J.                | Z. 2017. | Task-based |         | end-to-end |     | model learning |     |
| ---------- | ------------- | --- | ----------------- | ------ | ---------- | -------- | ------------------------- | -------- | ---------- | ------- | ---------- | --- | -------------- | --- |
| optimal    | set. However, |     | it better matches |        | the values | of low   |                           |          |            |         |            |     |                |     |
|            |               |     |                   |        |            |          | instochasticoptimization. |          |            | InNIPS. |            |     |                |     |
| out-weight | channels      | and | hence attains     | better | MSE.       | This il- |                           |          |            |         |            |     |                |     |
lustrates how aligning the model’s training with the opti- [ElmachtoubandGrigas2017] Elmachtoub,A.N.,andGri-
mization problem leads it to focus on qualities which are gas,P. 2017. Smart“predict,thenoptimize”. arXivpreprint
arXiv:1710.08005.
specificallyimportantfordecisionmaking,evenifthiscom-
promisesaccuracyelsewhere. [Fangetal.2016] Fang,F.;Nguyen,T.H.;Pickles,R.;Lam,
| Acknowledgments: |     |     | This work | was | supported | by the |        |           |     |         |            |     |        |     |
| ---------------- | --- | --- | --------- | --- | --------- | ------ | ------ | --------- | --- | ------- | ---------- | --- | ------ | --- |
|                  |     |     |           |     |           |        | W. Y.; | Clements, | G.  | R.; An, | B.; Singh, | A.; | Tambe, | M.; |
ArmyResearchOffice(MURIW911NF1810208)andaNa-
|     |     |     |     |     |     |     | Lemieux,A.;etal. |     | 2016. | Deployingpaws:Fieldoptimiza- |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ----- | ---------------------------- | --- | --- | --- | --- |
tionalScienceFoundationGraduateResearchFellowship.
|     |     |     |     |     |     |     | tionoftheprotectionassistantforwildlifesecurity. |     |     |     |     |     | InIAAI, |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------------------ | --- | --- | --- | --- | --- | ------- | --- |
3966–3973.
References
|                    |     |                                    |     |     |     |     | [Fordetal.2015]    |     | Ford, | B.; Nguyen, |                          | T.; Tambe, | M.; | Sintov, |
| ------------------ | --- | ---------------------------------- | --- | --- | --- | --- | ------------------ | --- | ----- | ----------- | ------------------------ | ---------- | --- | ------- |
|                    |     |                                    |     |     |     |     | N.;andDelleFave,F. |     |       | 2015.       | Bewarethesoothsayer:From |            |     |         |
| [Agrawaletal.2009] |     | Agrawal,R.;Gollapudi,S.;Halverson, |     |     |     |     |                    |     |       |             |                          |            |     |         |
attackpredictionaccuracytopredictivereliabilityinsecurity
| A.; and | Ieong, | S. 2009. | Diversifying |     | search | results. In |     |     |     |     |     |     |     |     |
| ------- | ------ | -------- | ------------ | --- | ------ | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
WSDM,5–14. ACM. games. InInternationalConferenceonDecisionandGame
TheoryforSecurity.
| [Alon,Gamzu,andTennenholtz2012] |     |     |     | Alon, | N.; | Gamzu, I.; |     |     |     |     |     |     |     |     |
| ------------------------------- | --- | --- | --- | ----- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
and Tennenholtz, M. 2012. Optimizing budget allocation [Gouldetal.2016] Gould, S.; Fernando, B.; Cherian, A.;
|                              |     |     |           |     |         |             | Anderson,        | P.;           | Cruz, R.    | S.; and       | Guo, | E.         | 2016. On       | dif- |
| ---------------------------- | --- | --- | --------- | --- | ------- | ----------- | ---------------- | ------------- | ----------- | ------------- | ---- | ---------- | -------------- | ---- |
| amongchannelsandinfluencers. |     |     | InWWW.    |     |         |             |                  |               |             |               |      |            |                |      |
|                              |     |     |           |     |         |             | ferentiating     | parameterized |             | argmin        |      | and argmax | problems       |      |
| [AmosandKolter2017]          |     |     | Amos, B., | and | Kolter, | J. Z. 2017. |                  |               |             |               |      |            |                |      |
|                              |     |     |           |     |         |             | with application |               | to bi-level | optimization. |      |            | arXiv preprint |      |
Optnet:Differentiableoptimizationasalayerinneuralnet- arXiv:1607.05447.
works. InICML.
|                   |       |                                    |     |     |     |     | [GroupLens2011]                         |     | GroupLens. |          | 2011. | Movielensdataset. |          |     |
| ----------------- | ----- | ---------------------------------- | --- | --- | --- | --- | --------------------------------------- | --- | ---------- | -------- | ----- | ----------------- | -------- | --- |
| [Ashkanetal.2015] |       | Ashkan,A.;Kveton,B.;Berkovsky,S.;  |     |     |     |     |                                         |     |            |          |       |                   |          |     |
|                   |       |                                    |     |     |     |     | [Hassani,Soltanolkotabi,andKarbasi2017] |     |            |          |       |                   | Hassani, | H.; |
| andWen,Z.         | 2015. | Optimalgreedydiversityforrecommen- |     |     |     |     |                                         |     |            |          |       |                   |          |     |
|                   |       |                                    |     |     |     |     | Soltanolkotabi,                         |     | M.; and    | Karbasi, | A.    | 2017.             | Gradient |     |
dation. InIJCAI,1742–1748.
|                                 |     |     |                                   |           |     |           | MethodsforSubmodularMaximization. |     |     |          |     | InNIPS. |           |     |
| ------------------------------- | --- | --- | --------------------------------- | --------- | --- | --------- | --------------------------------- | --- | --- | -------- | --- | ------- | --------- | --- |
| [Belanger,Yang,andMcCallum2017] |     |     |                                   | Belanger, |     | D.; Yang, |                                   |     |     |          |     |         |           |     |
|                                 |     |     |                                   |           |     |           | [HorvitzandMitchell2010]          |     |     | Horvitz, |     | E., and | Mitchell, | T.  |
| B.;andMcCallum,A.               |     |     | 2017. End-to-endlearningforstruc- |           |     |           |                                   |     |     |          |     |         |           |     |
turedpredictionenergynetworks. InICML. 2010. From data to knowledge to action: A global enabler
|                         |     |             |           |     |               |     | forthe21stcentury. |     | ComputingCommunityConsortium1. |                |      |             |                |      |
| ----------------------- | --- | ----------- | --------- | --- | ------------- | --- | ------------------ | --- | ------------------------------ | -------------- | ---- | ----------- | -------------- | ---- |
| [BellurandKulkarni2007] |     |             | Bellur,   | U., | and Kulkarni, | R.  |                    |     |                                |                |      |             |                |      |
|                         |     |             |           |     |               |     | [Horvitz2010]      |     | Horvitz,                       | E. 2010.       | From | data        | to predictions |      |
| 2007. Improved          |     | matchmaking | algorithm |     | for semantic  | web |                    |     |                                |                |      |             |                |      |
|                         |     |             |           |     |               |     | and decisions:     |     | Enabling                       | evidence-based |      | healthcare. |                | Com- |
servicesbasedonbipartitegraphmatching.InICWS,86–93.
putingCommunityConsortium6.
IEEE.
|                     |     |     |                                |     |     |     | [Iyer,Jegelka,andBilmes2014] |     |     |     | Iyer,R.K.;Jegelka,S.;and |     |     |     |
| ------------------- | --- | --- | ------------------------------ | --- | --- | --- | ---------------------------- | --- | --- | --- | ------------------------ | --- | --- | --- |
| [Benabbouetal.2018] |     |     | Benabbou,N.;Chakraborty,M.;Ho, |     |     |     |                              |     |     |     |                          |     |     |     |
Bilmes,J.A.2014.Monotoneclosureofrelaxedconstraints
X.-V.;Sliwinski,J.;andZick,Y.2018.Diversityconstraints
|                            |     |     |                  |     |         |          | insubmodularoptimization. |     |                                         | InUAI. |     |     |     |     |
| -------------------------- | --- | --- | ---------------- | --- | ------- | -------- | ------------------------- | --- | --------------------------------------- | ------ | --- | --- | --- | --- |
| inpublichousingallocation. |     |     | InAAMAS,973–981. |     |         |          |                           |     |                                         |        |     |     |     |     |
|                            |     |     |                  |     |         |          | [Jinetal.2017]            |     | Jin,C.;Ge,R.;Netrapalli,P.;Kakade,S.M.; |        |     |     |     |     |
| [BertsimasandDunn2017]     |     |     | Bertsimas,       |     | D., and | Dunn, J. |                           |     |                                         |        |     |     |     |     |
2017. Optimal classification trees. Machine Learning and Jordan, M. I. 2017. How to escape saddle points effi-
ciently. InICML.
106(7):1039–1082.
[BeygelzimerandLangford2009] Beygelzimer, A., and [KarypisandKumar1998] Karypis,G.,andKumar,V.1998.
|             |       |                                     |     |     |     |     | A fast and | high    | quality | multilevel | scheme |            | for partitioning |     |
| ----------- | ----- | ----------------------------------- | --- | --- | --- | --- | ---------- | ------- | ------- | ---------- | ------ | ---------- | ---------------- | --- |
| Langford,J. | 2009. | Theoffsettreeforlearningwithpartial |     |     |     |     |            |         |         |            |        |            |                  |     |
|             |       |                                     |     |     |     |     | irregular  | graphs. | SIAM    | Journal    | on     | Scientific | Computing        |     |
labels. InKDD.
20(1):359–392.
| [Bianetal.2017]   |            | Bian,A.A.;Mirzasoleiman,B.;Buhmann, |                  |      |            |     |                                 |             |     |       |            |        |            |        |
| ----------------- | ---------- | ----------------------------------- | ---------------- | ---- | ---------- | --- | ------------------------------- | ----------- | --- | ----- | ---------- | ------ | ---------- | ------ |
|                   |            |                                     |                  |      |            |     | [Kempe,Kleinberg,andTardos2003] |             |     |       |            | Kempe, | D.;        | Klein- |
| J. M.; and        | Krause,    | A.                                  | 2017. Guaranteed |      | non-convex | op- |                                 |             |     |       |            |        |            |        |
|                   |            |                                     |                  |      |            |     | berg, J.;                       | and Tardos, | E´. | 2003. | Maximizing |        | the Spread | of     |
| timization:       | Submodular |                                     | maximization     | over | continuous | do- |                                 |             |     |       |            |        |            |        |
| mains. InAISTATS. |            |                                     |                  |      |            |     | InfluenceThroughaSocialNetwork. |             |     |       |            | InKDD. |            |        |
[Calinescuetal.2011] Calinescu, G.; Chekuri, C.; Pa´l, M.; [Khaliletal.2017a] Khalil,E.B.;Dai,H.;Zhang,Y.;Dilk-
andVondra´k,J. 2011. Maximizingamonotonesubmodular ina, B.; and Song, L. 2017a. Learning combinatorial opti-
|          |         |              |             |     |      |            | mizationalgorithmsovergraphs. |     |     |     | InNIPS. |     |     |     |
| -------- | ------- | ------------ | ----------- | --- | ---- | ---------- | ----------------------------- | --- | --- | --- | ------- | --- | --- | --- |
| function | subject | to a matroid | constraint. |     | SIAM | Journal on |                               |     |     |     |         |     |     |     |
Computing40(6):1740–1766. [Khaliletal.2017b] Khalil, E. B.; Dilkina, B.; Nemhauser,

G. L.; Ahmed, S.; and Shao, Y. 2017b. Learning to run Hessian matrix is γI and hence guaranteed to be positive
heuristicsintreesearch. InIJCAI. definite.
WhenAhaslinearlydependentrows,wearguethatthese
[Korteetal.2012] Korte, B.; Vygen, J.; Korte, B.; and Vy-
rowscanberemovedwithoutchangingthefeasibleregion.
gen, J. 2012. Combinatorial optimization, volume 2.
Consider two rows a and a such that for all x, a(cid:62)x =
Springer. i j i
ca(cid:62)x for some scalar c. We are guaranteed that the prob-
[Miyauchietal.2015] Miyauchi, A.; Iwamasa, Y.; Fuku- j
lem is feasible, meaning that there exists an x which sat-
naga,T.;andKakimura,N.2015.Thresholdinfluencemodel
isfies both constraints simultaneously. For this x, we have
forallocatingadvertisingbudgets. InICML,1395–1404.
a(cid:62)x = b anda(cid:62)x = b .Butsincea(cid:62)x = ca(cid:62)x,wemust
i i j j i j
[Mukhopadhyayetal.2017] Mukhopadhyay, A.; Vorobey- have b = cb . Accordingly, constraint i is satisfied if and
i j
chik,Y.;Dubey,A.;andBiswas,G. 2017. Prioritizedallo- onlyifconstraintj issatisfied,andsoremovingoneofthe
cationofemergencyrespondersbasedonacontinuous-time constraintsleavesthefeasiblesetunchanged.Applyingthis
incidentpredictionmodel. InAAMAS,168–177. argumentinductivelyyieldsthetheorem.
[Niculaeetal.2018] Niculae, V.; Martins, A. F.; Blondel,
ProofofTheorem2. Let x = argmax ||y||2.
M.;andCardie,C. 2018. Sparsemap:Differentiablesparse max y∈conv(X)
Wehavethat
structuredinference. InICML.
[Prasad,Jegelka,andBatra2014] Prasad, A.; Jegelka, S.; θ(cid:62)x(θ)=max (cid:2) θ(cid:62)y−γ||y||2(cid:3) +||x(θ)||2
y
andBatra,D. 2014. Submodularmeetsstructured:Finding
diverse subsets in exponentially-large structured item sets. ≥max (cid:2) θ(cid:62)y (cid:3) −γ||x max ||2+γ||x(θ)||2
y
InNIPS.
=max (cid:2) θ(cid:62)y (cid:3) +γ (cid:0) ||x(θ)||2−||x ||2(cid:1)
[Senetal.2008] Sen,P.;Namata,G.;Bilgic,M.;Getoor,L.; max
y
Galligher,B.;andEliassi-Rad,T. 2008. Collectiveclassifi-
≥OPT −γ||x(θ)−x ||2
cationinnetworkdata. AImagazine29(3):93. max
≥OPT −γD
[Somaetal.2014] Soma, T.; Kakimura, N.; Inaba, K.; and
Kawarabayashi,K.-i.2014.Optimalbudgetallocation:The- where the second inequality uses the reverse triangle in-
oretical guarantee and efficient algorithm. In ICML, 351– equality.
359.
ProofofTheorem3. SinceX = {x ∈ {0,1}|V| : (cid:80) x ≤
[TakamuraandOkumura2009] Takamura, H., and Oku- i i
k}, conv(X) is described by the two inequality constraints
mura,M. 2009. Textsummarizationmodelbasedonmaxi-
−Ix≤0and1(cid:62)x≤k.Itiseasytoseethatthecorrespond-
mumcoverageproblemanditsvariant. InEACL.
ing constraint matrix A has full row rank. Even though F
[Tschiatschek,Sahin,andKrause2018] Tschiatschek, S.; is not concave, any stationary point (x,λ) must satisfy the
Sahin,A.;andKrause,A. 2018. Differentiablesubmodular KKTconditions.Byapplyingtheimplicitfunctiontheorem
maximization. InIJCAI. todifferentiatetheseequations,wegettheform
[TuandGimpel2018] Tu,L.,andGimpel,K. 2018. Learn- (cid:20)
∇2F(x,θ) AT
(cid:21)(cid:20)dx(cid:21) (cid:20)d∇xf(x,θ)(cid:21)
ing approximate inference networks for structured predic- x dθ = dθ
tion. InICLR. diag(λ)A diag(Ax−b) d d λ θ 0
[ViappianiandBoutilier2010] Viappiani, P., and Boutilier, So long as the right hand side matrix is invertible al-
C. 2010. Optimal bayesian recommendation sets and my- most everywhere, the implicit function theorem guarantees
opicallyoptimalchoicequerysets. InNIPS. that dx exists in a neighborhood of x and satisfies the
dθ
[Vinyals,Fortunato,andJaitly2015] Vinyals,O.;Fortunato, above conditions. Note that at a local maximum, we have
M.;andJaitly,N. 2015. Pointernetworks. InNIPS. ∇2 x F(x,θ) (cid:31) 0, implying that the Hessian matrix must be
invertible.Accordingly,itiseasytoshowthattheRHSma-
[Wangetal.2006] Wang, H.; Xie, H.; Qiu, L.; Yang, Y. R.;
trixisnonsingularbyapplyingthesamelogicas(Amosand
Zhang,Y.;andGreenberg,A. 2006. Cope:trafficengineer-
Kolter2017)(Theorem1).
ingindynamicnetworks. InSigcomm,volume6,194.
[Xueetal.2016] Xue,Y.;Davies,I.;Fink,D.;Wood,C.;and Visualizations
Gomes,C.P. 2016. Avicaching:Atwostagegameforbias
Wenowshowmoredetailedanalysisofthepredictionsmade
reductionincitizenscience. InAAMAS,776–785.
byeachmodelintheothertwodomains:diverserecommen-
[Yahoo2007] Yahoo. 2007. Yahoo!webscopedatasetydata- dation and bipartite matching. The general trends are sim-
ysm-advertiser-bids-v10. http://research.yahoo. ilar to those observed in the main paper for budget alloca-
com/Academic_Relations.
tion(althoughtheresultsaresomewhatmessierforthereal-
datadomains).Weseethatthedecision-focusedneuralnet-
Proofs work makes apparently nonsensical predications. However,
the out-weight that it predicts for each item is better corre-
ProofofTheorem1. We start with the case where all rows
lated with the ground truth than for the two stage method.
of A are linearly independent. Here, the result follows eas-
ily from Theorem 1 of (Amos and Kolter 2017) since the

Figure 3: Diverse recommendation predictions. Top to
bottom: ground truth, our method’s prediction (by NN2-
Decision),twostageprediction(byNN2-2Stage)
10.0
7.5
5.0
2.5
0.0
250 300 350 400
Predicted out-weight
hturt
dnuorG
10.0
r2=0.34
7.5
5.0
2.5
0.0
250 251 252 253 254
Predicted out-weight
hturt
dnuorG
r2=0.18
Figure 4: Diverse recommendation predicted outweight ac-
cordingtoNN2-Decision(right)andNN2-2Stage(left).
Figure 5: Bipartite matching predictions. Left to right:
ground truth adjacency matrix, our method’s prediction
(NN2-Decision),twostageprediction(NN2-2Stage).
10
5
0
25.0 25.5 26.0
Predicted out-weight
hturt
dnuorG
r2=0.13
10
5
0
2 4 6
Predicted out-weight
hturt
dnuorG
r2=-0.0
Figure6:Bipartitematchingpredictedoutweightaccording
toNN2-Decision(right)andNN2-2Stage(left).