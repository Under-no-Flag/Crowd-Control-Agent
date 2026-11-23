Doing Experiments and Revising Rules
with Natural Language and Probabilistic Reasoning
WasuTopPiriyakulkij1∗ CassidyLangenfeld1 TuanAnhLe2 KevinEllis1
CornellUniversity1 Google2
Abstract
Wegiveamodelofhowtoinfernaturallanguagerulesbydoingexperiments. The
modelintegratesLargeLanguageModels(LLMs)withMonteCarloalgorithmsfor
probabilisticinference,interleavingonlinebeliefupdateswithexperimentdesign
underinformation-theoreticcriteria. Weconductahuman-modelcomparisonona
Zendo-styletask,findingthatacriticalingredientformodelingthehumandataisto
assumethathumansalsoconsiderfuzzy,probabilisticrules,inadditiontoassuming
thathumansperformapproximately-Bayesianbeliefupdates. Wealsocompare
withrecentalgorithmsforusingLLMstogenerateandrevisehypotheses,finding
that our online inference method yields higher accuracy at recovering the true
underlyingrule,andprovidesbettersupportfordesigningoptimalexperiments.
1 Introduction
Animportantwaythathumansgrowtheirknowledgeoftheworldisbyexperimentationandother
formsofactivelearning. Thisprocessismostclearlypresentintheexperimentalsciences,butsimilar
processesofactiveinferencebeginininfancythroughearlychildhood[1,2,3,4,5]. Withineveryday
adultcognition,activeexperimentationhelpsusquicklylearntousenewdevicesandtools.
Abasicframeworkformodelingexperimentationistoalternatebetweenconductingagoodexperi-
ment,andupdatingone’sbeliefsbasedonthoseexperimentalresults[6]. Thesebeliefsconcerna
latenthypothesisabouttheregularityortrendtheexperimenterisinvestigating. Thisleavesopenat
leasttwocomputationalquestions. First,weneedtodefineahypothesisspace. Second,weneed
efficientalgorithmsforbeliefupdatesandexperimentgeneration. Suchalgorithmsshouldreason
aboutprobabilisticbeliefs—consideringmanyhypothesesandtheirassociatedprobabilities—inorder
tofindexperimentsthatoptimallyresolvedifferentcompetinghypothesis.
Herewewillintroduceamodelthatrepresentshypothesesinnaturallanguage—evenforproblems
thatdonotintrinsicallyinvolvehumanlanguage. Wedothisfortworeasons. First,naturallanguage
canindexmanyhumanconcepts,andcanrecursivelycombinethem,givinganexpressivehypothesis
space. Second,itallowsusingLargeLanguageModels(LLMs)toaidtheinferencetaskofupdating
beliefsaftereachexperiment,givingtractable,approximateprobabilisticinferencewhenweviewthe
LLMasaproposaldistributionforaMonteCarloestimator.
Weareespeciallyinterestedincomparingourmodeltohumanbehavior,giventhelonglegacyof
probabilisticmodelingwithincognitivescience[7,8]. Wefindanuancedpicture: vanillaLLMsare
nothumanlikeonouractivelearningtasks(andunderperformhumans);ourfullmodeloutperforms
humans;butasimplechange—switchingfromdeterministictoprobabilistichypotheses—allows
matchinghumansinoverallperformance,andagreementwithhumansonmorefine-grainedmetrics.
Fromatechnicalperspective,ourworkneedstoinfernatural-languagehypothesesinanonlinesetting,
so that it can cycle between experimentation and hypothesis formation. This differs from recent
∗Correspondingauthor:wp237@cornell.edu
38thConferenceonNeuralInformationProcessingSystems(NeurIPS2024).

batchedapproachesforhypothesisformation[9,10,11]. Toallowonlineinference,wehybridize
LLMswithSequentialMonteCarloSamplers(SMC-S:[12]). InSMC-S,onetracksamodestnumber
ofhypothesesthatserveas(approximate)samplesfromtheposterior. Meanwhile,theLLMfocuses
thesampleronasmallsetofcandidatehypothesesthatitdeemsrelevant,giventhedata.Theresulting
samplerfacilitatesactivelearningbychoosinganexperimentwhichoptimally“splits”thecandidate
hypotheses. Withstrategiesthatdonotuseprobabilisticframing,suchastrackingasinglebest-guess
hypothesis,theactivelearnerwouldhavelittleguidanceonwhatexperimenttodonext.
Wewillfocushereonactiveinferenceofbasicsymbolicconceptsexpressibleinnaturallanguage,as
webelievethesearetractablefirsttargetsofstudy. Concretely,weconsidertasksinthespiritofthe
boardgame‘Zendo’,achallengingbutaccessiblegamewherehumanplayersactivelylearnbinary
rulescombininglogicalandspatialrelations[13,14,15],aswellas‘Blickettest’styletasks,inspired
bystudiesindevelopmentalpsychology[16,2,17]thatinvestigatehowchildrenlearnthecausal
mechanismbehindtheactivationofamachine. SeeFigure1.
Wecontributethefollowing:
1. Analgorithmforprobabilisticinferenceoflatentnaturallanguagehypotheses. Thisderivesfrom
SMC-S,butusesanLLMproposaldistributiontoallowtractableinferenceovernaturallanguage
strings,essentiallyusingtheLLMtosuggestwaysofrevisingthebeliefstate.
2. Model-Human/Model-Baselinecomparisons,findingthat(1)wegetabetterfittohumandata
usingnaturallanguage, insteadofformallanguages; (2)themodelcanbe furthermademore
humanlikebyconsideringfuzzy(probabilistic)rules,and(3)thatouronlineinferencealsoyields
betteraccuracyattheactualtaskrelativetorecentwork[10,9,11].
3. EmpiricalfindingsabouttheabilityofLLMstorevisehypothesesandproposeexperiments. On
thedomainsweconsider,wefindthatLLMsareeffectiveforproposingandrevisinghypotheses,
butdonotconsistentlyoutperformrandomguessingwhenproposingexperiments.
2 Model
WestartwithstandardBayesianoptimalexperimentdesign,whichgivesaframeworkfordescribing
both experimentation and hypothesis formation [18, 19]. Our model includes natural-language
hypothesesh∈Σ∗,experimentsx∈X,andexperimentoutcomesy ∈Y. Weconsiderequipping
h with real-valued parameters θ: For example, if the hypothesized rule is fuzzy (noisy), then θ
wouldcontrolthenoiselevel. Asnewexperimentsareproposedsequentially,weindexexperiments
andoutcomeswithsubscripts,i.e. x andy forthetthexperimentandoutcome,respectively. The
t t
objectiveistoidentifyground-truthh∗,andtoaccuratelypredicttheoutcomeoffutureexperiments.
emiT
Hypothesis
Experimentation
Revision
The machine makes sound when
Hypothesis 1: at least one of them is a yellow object
Hypothesis 2: more than three objects are present
The machine makes sound when
Hypothesis 1: at least one of them is a yellow object
or a cylinder
Hypothesis 2: there are at least two objects
The machine makes sound when
Hypothesis 1: at least one of them is a yellow object
or a cylinder that is not red
Figure1: Alternationofexperimentationandhypothesisgenerationonasimplifiedversionofour
ActiveACREdomain. Hypothesescharacterizeswhatcausesthemachinetoactivate(makenoise).
2

Thejointdistributionoverhypothesish,θandoutcomesy ,givenexperimentsx ,is
|     |     |     |     |     | 1:T |     |     | 1:T |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:89)
|     |     | p(h,y 1:T | ,θ|x 1:T )=p(h)p(θ) |     |     | p(y t |x t | ,h,θ) |     | (1) |
| --- | --- | --------- | ------------------- | --- | --- | ---------- | ----- | --- | --- |
1≤t≤T
wherethepriorp(h)favorsshorterorsimplerhypotheses. Fromeq.(1)theposterioris
(cid:90)
(cid:89)
|     |     | p(h|x ,y | )∝p(h) | p(θ) |     | p(y |x ,h,θ)dθ |     |     | (2) |
| --- | --- | -------- | ------ | ---- | --- | -------------- | --- | --- | --- |
|     |     | 1:T      | 1:T    |      |     | t t            |     |     |     |
θ
1≤t≤T
where we assume the above integral is tractable, because θ is low-dimensional. Ultimately, the
purposeofthehypothesisistomakepredictionsonnewexperiments. Givenatestexperimentx test ,
| anideallearnerpredictsanoutcomey |     |     | distributedasfollows: |     |     |     |     |     |     |
| -------------------------------- | --- | --- | --------------------- | --- | --- | --- | --- | --- | --- |
test
(cid:90)
(cid:88)
| p(y  | |x   | ,x ,y )= | p(h|x | ,y ) | p(θ|h,x | ,y  | )p(y     | |x ,h,θ)dθ | (3) |
| ---- | ---- | -------- | ----- | ---- | ------- | --- | -------- | ---------- | --- |
| test | test | 1:T 1:T  | 1:T   | 1:T  |         | 1:T | 1:T test | test       |     |
θ
h
Theoptimalexperimentforidentifyinghmaximizesthefollowinginformationgain[20]:
|     | x∗      |                      | E   |           |        |                  |        |         |     |
| --- | ------- | -------------------- | --- | --------- | ------ | ---------------- | ------ | ------- | --- |
|     | =argmax |                      | [D  | KL (p(h|x | 1:T ,y | 1:T ,x,y)||p(h|x | 1:T ,y | 1:T ))] | (4) |
|     |         | x∈X p(y|x1:T,y1:T,x) |     |           |        |                  |        |         |     |
Theabovecomputationsareintractablebecausetheyinvolveconsideringtheinfinitelylargesetofall
hypothesesandexperiments. WenextdescribeourLLM-guidedapproximationmethods.
| 2.1 RevisingRules: |     | OnlineInference |     |     |     |     |     |     |     |
| ------------------ | --- | --------------- | --- | --- | --- | --- | --- | --- | --- |
We introduce a generalization of the Sequential Monte Carlo Sampler (SMC-S) [12], an online
approximateinferencealgorithmwhichtracksasmallpoolofhypotheses—calledparticles—that
evolveovertimeasnewdataiscollected. Trackingrepresentativehigh-posteriorparticlesallows
approximateinference(eq.(2))andprediction(eq.(3))byonlyconsideringthecurrentparticles. This
makesthemodel“boundedlyrational”[21]: astheboundoncomputation(#particles)growslarge,
thesamplerbetterapproximatesoptimalinference. Totheextentthatourworkoffersacognitive
model,weareclaimingthathumansonlyconsiderasmallnumberofhypotheses,whichevolvein
waysthatapproximateprobabilisticreasoning. Thisshouldbeseenwithinthetraditionofusing
approximateinferencemethodstogivemechanisticaccountsofhumanlearning[22,23,24,25].
{h(i)}n
Standard SMC-S tracks n particles at each time point t, written H = . Each
|     |     |     |     |     |     |     | t   | t i=1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
{w(i)}n
particle has a weight, W t = , giving the approximate posterior p(h|x 1:t ,y 1:t ) ≈
| (cid:104) |     | (cid:105) | t i=1 |     |     |     |     |     |     |
| --------- | --- | --------- | ----- | --- | --- | --- | --- | --- | --- |
(cid:80) w(i)1 h=h(i)
|     |     | . Upon observing | a new | data | point, | the particles | H t are | pushed through | a   |
| --- | --- | ---------------- | ----- | ---- | ------ | ------------- | ------- | -------------- | --- |
| i t |     | t                |       |      |        |               |         |                |     |
forwardkernelq (h |h(i)),whichrandomlyperturbstheparticles,toobtainnewparticlesH .
|     | t+1 | t+1 t |     |     |     |     |     |     | t+1 |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
Next,theparticlesarereweighedtoobtainW . Finally,aresamplingstepcanbeexecutedtoprune
t+1
low-weightparticlesandmultiplyhigh-weightparticles.
New experiment:
xt+1, yt+1
Falsified by
| new experiment |     | Revised hypotheses |     |       |     |     |          |       |     |
| -------------- | --- | ------------------ | --- | ----- | --- | --- | -------- | ----- | --- |
|                |     | qt+1               |     | weigh |     |     | resample |       |     |
| H t            |     |                    |     |       |     |     |          | H t+1 |     |
LLM proposals
Figure2: SequentialMonteCarlomethodtracksasmallnumberofhypotheses(calledparticles),
eachofwhichisanaturallanguagerule,representedabovebycircles. Aftereachexperiment,the
particlesarerevisedinlightofthenewdatabypushingtheparticlesthroughtheforwardkernel.
Then,thenewparticlesarereweighedaccordingtohowwelleachexplainsthedatawehaveseenso
far. Resamplingpruneslow-probabilityhypotheseswhilemultiplyinghigh-probabilityones.
3

|h(i)
Herehisanaturallanguagestring,suggestinganLLMshoulddefineq (h ). Forexample,an
|     |     |     |     |     |     |     |     |     | t t | t−1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
LLMcanbepromptedwithahypothesis,togetherwiththelatestexperimentoutcome,andasked
to revise that hypothesis. But calling an LLM to perturb every single particle is expensive, and
unnecessaryforhypothesesthatalreadyexplainthedatawell.
We therefore design a variant of SMC-S whose forward kernel looks globally at the current set
ofparticlesandpromptsanLLMtorevisetheworst(lowest-likelihood)particles, whilekeeping
unchangedthebest(highest-likelihood)particles. Thisconcentratesthecomputationonimproving
badhypotheses,insteadofwastingeffortalteringwhatalreadyworks. WithinthecontextofLLMs,
thiscanbeseenasanonline,probabilisticversionofhypothesisrefinement[9,26,10]. Withinthe
context of SMC-S, this mathematically corresponds to defining a forward kernel that conditions
ontheentiresetofpreviousparticlesandallseendatapoints,q (h |H ,x ,y ).2 Belowwe
|     |     |     |     |     |     |     |     | t t | t−1 | 1:t 1:t |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
formalizeournewSMC-Svariant,whichwecallLLM-SMC-S,illustratedinFigure2.
|            |     |                 |     |        |     |               |     |         | (cid:80) | w(i)1 (cid:104) h=h(i) | (cid:105) |
| ---------- | --- | --------------- | --- | ------ | --- | ------------- | --- | ------- | -------- | ---------------------- | --------- |
| Procedure: |     | LLM-SMC-S(A.4). |     | GivenH |     | ,W wherep(h|x |     | ,y )≈   |          |                        | :         |
|            |     |                 |     |        | t   | t             |     | 1:t 1:t | i        | t                      | t         |
1. Defineunnormalizedtargetdensitiesγ(h)=p(h,y ,x )andγ′(h)=p(h,y ,x ).
|     |     |     |     |     |     |     | 1:t | 1:t |     | 1:t+1 | 1:t+1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | ----- |
Sampleh′
| 2.  |     | ∼q t+1 (·|H | t ,x 1:t+1 | ,y  | 1:t+1 )(i.e.,usingLLMtorevisehypotheses) |     |     |     |     |     |     |
| --- | --- | ----------- | ---------- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | --- |
Computetheweightw′forh′following
3.
|     |     | A(h′,H  |         |       |             |     |     |            | n    | γ′(h′)r(h( | i)|h′) |
| --- | --- | ------- | ------- | ----- | ----------- | --- | --- | ---------- | ---- | ---------- | ------ |
|     |     |         | t ,W    | t )   |             |     |     | 1 (cid:88) | w(i) |            | t      |
|     | w′  | =       |         |       | whereA(h′,H |     | ,W  | )=         |      |            | (5)    |
|     |     | q (h′|H | ,x      | ,y    | )           |     | t   | t n        | t    | γ(h(i))    |        |
|     |     | t+1     | t 1:t+1 | 1:t+1 |             |     |     |            |      |            |        |
|     |     |         |         |       |             |     |     | i=1        |      | t          |        |
withthereversekernelr(h|h′)definedasuniformuptostringsofamaximumlength.
4. Repeatsteps2-3(sampling/weighing)atotalofntimes,andnormalizetheweights. Optionally,
resampletogenerateanunweightedposterior(wealwaysresample).
5. Output: H andW ,formedfromnsamplesofh′,w′withw′normalizedfromstep4,which
|     |                  | t+1   | t+1 |          |     |     |     |     |     |     |     |
| --- | ---------------- | ----- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
|     | approximatep(h|x | 1:t+1 | ,y  | 1:t+1 ). |     |     |     |     |     |     |     |
Thecorrectnessoftheaboveprocedureismosteasilyunderstoodusingthefollowingdefinition:
Definition: Proper Weighting [27]. Let γ(h) be an unnormalized target density, which we can
Letthecorrespondingnormalizedtargetdensitybeπ(h)= γ(h) whereZ = (cid:82) γ(h)dhis
| evaluate. |     |     |     |     |     |     |     |     |     | π   |     |
| --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Zπ
thenormalizationconstant. Aweightedparticleh,wisproperlyweightedwithrespecttoγ ifforany
functionf,
|     |     |     |     | E[wf(h)]=Z |     |     | E [f(h)] |     |     |     |     |
| --- | --- | --- | --- | ---------- | --- | --- | -------- | --- | --- | --- | --- |
|     |     |     |     |            |     | π   | π(h)     |     |     |     |     |
Proposition1. IfH,W inputtoProcedureLLM-SMC-Sisproperlyweightedwithrespecttoγ,then
| theoutputh′,w′isproperlyweightedwithrespecttoγ′. |                   |     |                |     |     |     | (ProofinAppendixA.1.) |     |     |     |     |
| ------------------------------------------------ | ----------------- | --- | -------------- | --- | --- | --- | --------------------- | --- | --- | --- | --- |
| 2.2                                              | DoingExperiments: |     | ActiveLearning |     |     |     |                       |     |     |     |     |
Ouractivelearningworksbydoinganexperimentthatmaximizesinformationgain(eq.(4)). Ex-
perimentsmaybecomplex,suchasinvolvingputtingobjectsorinstrumentsinspecificpositions,
andtheremightbecombinatoriallymanypossibleexperiments. Forarichspaceofexperiments,a
boundedlearner—humanorAI—cannotconsiderallpossibilities.
WewillproposeexperimentsusinganLLM,butthenreassessthoseproposalsunderprobabilistic
criteria. Particularly,weprovideanLLMwiththehypothesestrackedbytheSMC-Ssamplerateach
iteration,andpromptittogenerateexperimentsthatsupportandfalsifyeachhypothesis. Empirically,
thisprocessyieldsadiversepoolofexperiments. WetakethebestexperimentproposedbytheLLM,
asmeasuredundertheapproximateposteriorfromSMC-S:
|     |     | x = argmax   |     |                   | E   | [D  | (pˆ(h|x | ,y ,x,y)||pˆ(h|x |     | ,y      | ))] (6) |
| --- | --- | ------------ | --- | ----------------- | --- | --- | ------- | ---------------- | --- | ------- | ------- |
|     |     | t+1          |     |                   |     | KL  |         | 1:t 1:t          |     | 1:t 1:t |         |
|     |     | x∈PROMPT(Ht) |     | pˆ(y|x,x1:t,y1:t) |     |     |         |                  |     |         |         |
wherepˆisapproximatedwiththeweightedparticlesfromSMC-S.3
2Wenotethatwhetherweconditionontheseendatapointsornotdoesnotchangetheproof. Themain
noveltyofthisnewvariantliesinhowqcanbeconditionedontheentiresetofparticlesH
t−1
3WelettheparticlesH
|     |     |     | t bethesupportforbothdistributionssothatwecancalculateKLdivergence. |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
4

2.3 Instantiatingthemodel
Allofourexperimentshavebinaryoutcomes(y ∈{0,1}),andallofournaturallanguagehypotheses
correspondtorulesthatpredictwhetheranexperimentsucceedsorfails(1or0). Althoughtherules
predicthardall-or-nonejudgments,alearnercanrelaxthatconstraintbyassumingthattheunderlying
ruleisfuzzy(noisy). Manynaturallanguagefactsandrulesactuallyonlypartlyhold,suchasbirdsfly
(almostalwaystrue),orbirdslayeggs(truehalfthetime). Tohandlethepossibilityoffuzzyrules,we
equippedeachhypothesizedrulewithreal-valuedparametersθthatcontrolthenoiselevel. Thenoise
parametersdecomposeintoapairθ =(ϵ,δ)controllingtherateoffalse-positives/false-negatives:
(cid:20) (cid:21)
δ ifh(x)=1
p(y =1|x,h,ϵ,δ)=
1−ϵ ifh(x)=0
Underthisformulation,hardrulescorrespondstop(ϵ)andp(δ)havingnon-zeroprobabilityonlyat
value1. Forprobabilistic,fuzzyrules,weuseGaussianpriorsforp(ϵ)andp(δ),truncatedto[0.5,1],
andwithabiastowardlargerϵ. Thepriorp(h)isdefinedasinverselyproportionaltowordcount,
givingagentlebiastowardparsimony. Weinvestigatebothhardandfuzzyrulesinourexperiments.
Evaluatingh(x)requirescheckingthenaturallanguagestringhagainstexperimentx,forwhichwe
useGPT-3.5totranslatethenaturallanguagehtocodewhichisrunonx. WeuseGPT-4Turboto
proposehypotheses[30]. RecentstudiesfindasimilarbreakdownofLLMsworkswell[9,10,11].
3 ExperimentalResults
Domains. Zendo is a game where a player seeks to infer a hidden binary rule about scenes of
coloredshapes. OurZendogamesbeginwithshowingtheplayerapositiveexamplescene,followed
by7roundsofexperimentation,wheretheplayerbuildsascene,andreceivesfeedbackonifthe
sceneobeysthehiddenrule. Aftertheexperimentationphase,playersaretestedon8testscenes,half
ofwhichfollowthehiddenrule. OursetupfollowsBramleyetal.[13],butmodifiedforLLMsby
presentingscenesastextdescribingeachblockbyitscolor,size,orientation,groundedness,andwhat
otherblocksittouchesandstacks(Figure3).
Ourseconddomain,ActiveACRE,derivesfromTheAbstractCausalREasoning(ACRE)dataset[17],
whichinturnderivesfrom‘blicket’testsindevelopmentalcognitivepsychology[16]. Theoriginal
ACREisacausalinductiondatasetwhereeachtaskistofigureoutwhatcausesthe‘blicket’machine
tomakesoundswhenmultipleobjectsareputonthemachine. WeaddactivelearningtoACRE:
ratherthanpassivelyobserveexamples,ourActiveACREallowstheplayertotry7experiments,after
passivelywitnessingtheoutcomeofoneexperimentinvolvingeightobjects. Theplayeristhentested
(withoutfurtherfeedback)onallpossiblecombinationsoftheoriginaleightobjects.
Model-Baselinecomparisons. Table1contraststheperformanceofdifferentmodels,showingthat
onlineinferencewithhardrulesoutperformsallothermodelsonbothdatasets,includingaReAct-
stylebaseline[31](DirectLLM),andbatchedinferencewithrefinement,anapproachadvocatedfor
inrecentwork[10,9]. TomeasureaccuracyonZendo,wecomputethepredictiveposterioraccuracy
summedoverthe8testscenesandaveragedoveralltasks. BecausethetestsetonActiveACRE
Ground truth rule: Majority of blocks are red
a) b)
-Block 4: -Block 1:
Color – red, Color – green,
Size – large, Size – medium,
Orientation – left, Orientation – upright,
Groundedness – grounded, Groundedness – grounded,
Touching – none Touching – Block 3
Which of the following blocks will stars come out of?
c)
Figure3: (a)ExampleZendosceneanditsserializationintotext. (b)Eightexperiments,eachof
whichisascene,withabinaryoutcome(whetherthescenemakesstarscomeoutofit). (c)Test
scenesthatevaluatewhetheramodelorhumanhascorrectlyinferredthehiddenrule.
5

|     | Method        | Zendo            |                  |     |        | ActiveACRE |     |             |     |
| --- | ------------- | ---------------- | ---------------- | --- | ------ | ---------- | --- | ----------- | --- |
|     |               | AvgPredPosterior | AvgPredPosterior |     | ROCAUC |            | F1  | TaskSolving |     |
|     | Humanfrom[13] | 5.26             |                  | -   |        | -          | -   |             | -   |
DirectLLM[31] 4.60±0.19 0.83±0.05 0.60±0.02 0.86±0.04 0.00±0.00
Batch,Fuzzy 4.57±0.15 0.64±0.02 0.84±0.02 0.84±0.04 0.00±0.00
Online,Fuzzy(Ours) 5.35±0.09 0.72±0.01 0.90±0.03 0.96±0.01 0.15±0.08
|     | Batch,Hard | 6.01±0.19 | 0.89±0.03 |     | 0.77±0.04 |     | 0.96±0.01 | 0.10±0.07 |     |
| --- | ---------- | --------- | --------- | --- | --------- | --- | --------- | --------- | --- |
Batchw/Refinement,Hard[9,10] 6.18±0.14 0.86±0.04 0.73±0.04 0.91±0.04 0.15±0.08
Online,Hard(Ours) 6.55±0.13 0.92±0.03 0.87±0.04 0.98±0.01 0.35±0.11
Table1: PerformanceonZendoandActiveACRE.TheresultsforZendoaremean±standarderror
ofpredictiveposterioraccuracysummedoverthetestscenes,averagedoverthetasksand5seeds.
ActiveACREresultsaremean±standarderrorofeachmetricaveragedover20tasks. ActiveACRE
isheavilyclass-inbalanced,sowecomputeawidervarietyofaccuracymetrics.
arehighlyimbalanced,wealsoreportROCAUC,F1,andtasksolvingscores. Thelastmetric,task
solving,measureswhetherthemodelsperfectlysolveseachtask. Theresults,especiallythelargegap
onaveragetasksolvingbetweenouronlineinferencealgorithmandbatchinference,demonstrate
thatouronlinealgorithmismoresuccessfulatinducingthecorrectcausallawwithinACRE,and
moreaccurateatpredictingwhatscenesobeytheruleinZendo. Interestingly,ourmostperformant
models—whichassumeharddeterministicrules—actuallysurpasshumanaccuracy[13]. Thisraises
thequestionofhowhumanlikethemodelis(orisn’t),whichweinvestigatenext.
| Model-Humancomparisons.                       |     | Werunthemodelonthe |     |     |                 |        |     |       |     |
| --------------------------------------------- | --- | ------------------ | --- | --- | --------------- | ------ | --- | ----- | --- |
| sameZendogamesthathumanparticipantsdid,taking |     |                    |     |     |                 | Method |     | LogL  |     |
| humandatafromBramleyetal.                     |     | [13]. Averagehuman |     |     |                 |        |     |       |     |
|                                               |     |                    |     |     | [13]’sbestmodel |        |     | −1539 |     |
accuracyis5.26/8,whichsurpassesaReAct-styleagent
|     |     |     |     |     | Batch,Fuzzy |     |     | −1660.90 |     |
| --- | --- | --- | --- | --- | ----------- | --- | --- | -------- | --- |
(4.60/8),fallsshortofourstrongestmodel(6.55/8),and Online,Fuzzy −1478.82
is close to the variant of our model which uses prob- Batch,Hard −2921.00
abilisticfuzzyrules(5.35/8). Foramorefine-grained Batchw/Refinement,Hard −3499.76
understandingofhowhumanandmodelaccuracycom- Online,Hard −5209.93
pare,wesplitaccuracyacrosseachofthe10rulesontest
|     |     |     |     | Table2: | Loglikelihoodofhumandataon |     |     |     |     |
| --- | --- | --- | --- | ------- | -------------------------- | --- | --- | --- | --- |
scenesthateitherobeythehiddenrule(RuleFollowing
modelssummedoveralltestscenesofall
orRFcondition)orviolatetherule(NotRuleFollowing
Zendorules.
| orNotRFcondition)(Figure4a). |     | Withfuzzyrules,the |     |     |     |     |     |     |     |
| ---------------------------- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- |
model explains 57% of the variation in this more fine-grained measurement of human accuracy
(R2 =.57). SwitchingtohardrulesdropsthistoR2 =.10,suggestingthathardall-or-nonerules
donotprovideasgoodofanexplanationofhumanbehavior, eventhoughhardrulesoutperform
probabilisticonesintermsofaccuracy. Doingbatchinferenceinsteadofonlineinferencedegrades
fittoR2 =.05. HavingtheLLMplayZendodirectly(ReAct[31])isonlylooselycorrelatedwith
humanaccuracypatterns(R2 =.25). Welastconsiderpredictingeverysinglehumanjudgmenton
everysingletestscene,foreverysinglerule. Theonline,fuzzyrulesmodelpredictsthesehuman
judgmentsatthelevelofR2 =.35,andimportantly,itisonlywithcombinationofonlineinference
withfuzzyrulesthatgivesasignificantfractionofexplainedvariance(Figure5),andwhichassigns
thehighestlikelihoodtotherawhumandata(Table2).
Performance on 'the majority of blocks is red.' Wenoticedacrossmanyrulesasignificantdifferencein
|     |                     |     | humanaccuracyonRFandNotRFtestscenes. |     |     |     |     | Whether |     |
| --- | ------------------- | --- | ------------------------------------ | --- | --- | --- | --- | ------- | --- |
| 0.4 | Online, Fuzzy Model |     |                                      |     |     |     |     |         |     |
peoplefindsRForNotRFtestsceneseasierdepends
Human
|     |     |     | on the | underlying | rule. | Figure | 4b illustrates | this | phe- |
| --- | --- | --- | ------ | ---------- | ----- | ------ | -------------- | ---- | ---- |
0.3
|     |     |     | nomenon | and | compares | it against | what | each | model |
| --- | --- | --- | ------- | --- | -------- | ---------- | ---- | ---- | ----- |
ycneuqerF
|     |     |     | thinksshouldbetheeasiercondition. |     |     |     | Onlinelearningof |     |     |
| --- | --- | --- | --------------------------------- | --- | --- | --- | ---------------- | --- | --- |
0.2
fuzzyrulessuccessfullypredictsthedirectionofalmost
allofthesetrends,unlikethealternativemodels.
0.1
Hence,wehypothesizethatalthoughthehiddenZendo
|     |     |     | rules | are deterministic, |     | humans | might | nonetheless | in- |
| --- | --- | --- | ----- | ------------------ | --- | ------ | ----- | ----------- | --- |
0.0
0 1 2 3 4 5 6 7 8 fer fuzzy rules. Real-world regularities are seldomly
Number of Test Scenes Correct deterministic,soitmayberationalforhumanlearners
toseekprobabilisticexplanations,especiallywhenthey
| Figure | 6: Performance | of human and |                                     |     |     |     |     |               |     |
| ------ | -------------- | ------------ | ----------------------------------- | --- | --- | --- | --- | ------------- | --- |
|        |                |              | areuncertainabouttheunderlyingrule. |     |     |     |     | However,fuzzy |     |
modelon’themajorityofblocksisred’
6

|                | LLM vs Human | Batch, Hard Model vs Human |     | Batch, Refine, Hard Model vs Human |     |
| -------------- | ------------ | -------------------------- | --- | ---------------------------------- | --- |
| (a) 0.9        |              | 0.9                        |     | 0.9                                |     |
| R² = 0.25      |              | R² = 0.00                  |     | R² = 0.00                          |     |
| 0.8            |              | 0.8                        |     | 0.8                                |     |
| ycaruccA namuH |              | ycaruccA namuH             |     | ycaruccA namuH                     |     |
| 0.7            |              | 0.7                        |     | 0.7                                |     |
| 0.6            |              | 0.6                        |     | 0.6                                |     |
| 0.5            |              | 0.5                        |     | 0.5                                |     |
| 0.4            |              | 0.4                        |     | 0.4                                |     |
0.0 0.2 0.4 0.6 0.8 1.0 0.2 0.4 0.6 0.8 1.0 0.2 0.4 0.6 0.8 1.0
Average Model Predicted Probabilty Average Model Predicted Probabilty Average Model Predicted Probabilty
Online, Hard Model vs Human Batch, Fuzzy Model vs Human Online, Fuzzy Model vs Human
| 0.9       |     | 0.9       |     | 0.9       |     |
| --------- | --- | --------- | --- | --------- | --- |
| R² = 0.10 |     | R² = 0.05 |     | R² = 0.57 |     |
0.8
| 0.8            |     |                |     | 0.8            |     |
| -------------- | --- | -------------- | --- | -------------- | --- |
| ycaruccA namuH |     | ycaruccA namuH |     | ycaruccA namuH |     |
| 0.7            |     | 0.7            |     |                |     |
0.7
0.6
| 0.6 |     |     |     | 0.6 |     |
| --- | --- | --- | --- | --- | --- |
0.5
| 0.5 |     |     |     | 0.5 |     |
| --- | --- | --- | --- | --- | --- |
0.4
| 0.4 |     |     |     | 0.4 |     |
| --- | --- | --- | --- | --- | --- |
0.3
| 0.4 | 0.6 0.8 | 1.0 0.3 0.4 0.5 | 0.6 0.7 | 0.5 0.6 0.7 | 0.8 |
| --- | ------- | --------------- | ------- | ----------- | --- |
(b) Average Model Predicted Probabilty Rule 1 Rule 2 Rule 3 Rule 4 Average Model Predicted Probabilty Rule 5 Rule 6 Rule 7 Average Model Predicted Probabilty Rule 8 Rule 9 Rule 10
1.0
| MLL |     |     |     |     | Acc |
| --- | --- | --- | --- | --- | --- |
0.5
0.0
1.0
,hctaB draH
| 0.5 |     |     |     |     | Acc |
| --- | --- | --- | --- | --- | --- |
0.0
,hctaB ,enifeR 1.0
| draH |     |     |     |     | Acc |
| ---- | --- | --- | --- | --- | --- |
0.5
0.0
,enilnO 1.0
draH
| 0.5 |     |     |     |     | Acc |
| --- | --- | --- | --- | --- | --- |
0.0
1.0
,hctaB yzzuF
Acc
0.5
0.0
,enilnO yzzuF 1.0
Acc
0.5
0.0
RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF RF Not RF
Human
Model
Figure4: Humanvsmodelaccuracybinnedby4rule-following(RF)and4notrule-following(Not
RF)testscenes. (a)EachpointisaRForNotRFaccuracyforthe10rules. (b)Rows/columnsare
methods/rules. Onlineinferencewithfuzzyrules(lastrow)mostcloselymatcheshumans.
rules on their own do not suffice to explain human judgments: Only by combining with online
probabilisticinferencedowebegintoexplainthedata.
Whyreasoninnaturallanguageinsteadofaformallanguage?ManyBayesianmodelsaccountfor
humanconceptlearningusingprobabilisticreasoningoverformallanguagessuchaslogic[32,33,34,
35,36].Instead,ourmodeloperatesovernaturallanguage.Thishelpsaddresstwoliabilitiesofformal
representations: expressivityandtractability. Ahandcraftedformallanguageisofteninsufficiently
expressive,accidentallyexcludingmanyhumanconcepts. Thisexpressivitymustbelimitedbecause,
althoughthereexisthighlyexpressiveformallanguages,inpractice,inferenceinsuchlanguagesis
generallyintractable—atradeoffpartlyaddressedbyusingLLMproposaldistributions.
Toillustratethesepoints,westudyanewZendorule—‘themajorityofblocksisred’—whichisnot
expressibleintheformallanguageintroducedby[13].WecollectnewhumandatainanIRB-approved
study. Figure6showsthatbothhumansandourmodelcorrectlylearnthisrule30%−40%ofthe
time. Thisindicatesboththemodelandhumansareabletorepresentthisruleintheirhypothesis
space,whichisunrepresentableinaformallanguagedesignedspecificallyforZendo.
7

|                    | LLM vs Human |     |     | Batch, Fuzzy Model vs Human |     |                | Online, Fuzzy Model vs Human |     |
| ------------------ | ------------ | --- | --- | --------------------------- | --- | -------------- | ---------------------------- | --- |
| 1.0 R² = 0.13      |              |     |     | 1.0 R² = 0.01               |     |                | 1.0 R² = 0.35                |     |
| ycaruccA namuH 0.8 |              |     |     | ycaruccA namuH 0.8          |     | ycaruccA namuH | 0.8                          |     |
| 0.6                |              |     |     | 0.6                         |     |                | 0.6                          |     |
| 0.4                |              |     |     | 0.4                         |     |                | 0.4                          |     |
| 0.2                |              |     |     | 0.2                         |     |                | 0.2                          |     |
0.0 0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.4 0.6 0.8 0.0 0.4 0.5 0.6 0.7 0.8 0.9
Average Model Predicted Probabilty Average Model Predicted Probabilty Average Model Predicted Probabilty
Figure5: Comparinghumanandmodelpredictiononeachtestsceneafter7roundsofexperimenta-
tion;seealsoTable2. Eachpointisapredictiononatestscene. WeonlypresentLLM,bestbatch
model,andbestonlinemodelhere. PleaseseethefigureforallmethodsatFigure14.
| Activelearningmethod |     |              | Inferencemethod |             |                     |           |                              |           |
| -------------------- | --- | ------------ | --------------- | ----------- | ------------------- | --------- | ---------------------------- | --------- |
|                      |     |              |                 |             | ProposerforInfoGain |           | Numberofcandidateexperiments |           |
|                      |     | Online,Fuzzy |                 | Online,Hard |                     |           |                              |           |
|                      |     |              |                 |             |                     |           | 1 5                          | 10        |
|                      | LLM | 4.52±0.08    |                 | 4.72±0.08   |                     |           |                              |           |
|                      |     | 5.03±0.11    |                 | 5.84±0.19   | Randomproposer      | 5.84±0.19 | 6.23±0.16                    | 6.55±0.28 |
Random
InfoGain 5.35±0.09 6.55±0.13 LLMproposer 5.73±0.16 6.19±0.12 6.55±0.13
Table3:Averagepredictiveposterior(stan- Table4: Averagepredictiveposterior(standarderror
darderrorcomputedover5seeds)ofon- computedover5seeds)ofonlineinferencewithhard
lineinferencemodelswithdifferentactive rules model with different experiment proposers on
learningmethodsonZendo. differentnumberofcandidateexperimentsonZendo.
AnotherreasontousenaturallanguagerepresentationsisthatLLMs,trainedonhuman-generateddata,
maytosomeextentcapturehumanbias,judgement,andopinions[37,38,39]. Unlikeapproaches
basedonestimatingprobabilitiesonformallanguages,incorporatingLLMsintoourmodelsmight
thereforemakethemdisplaymorehuman-likebehaviors—asshowninearliersections—without
accesstoadditionalhumandata. Indeed,Table2showsthatourbest-performingmodelsurpasses
[13]’smodelonhumandataloglikelihoodeventhoughthelatterfitstheirmodelsonbothhuman
activequeriesandpredictions,whileourmodeldoesnotperformsuchparameterfitting.
Boundedrationality. Tounderstandtheeffectofcom- R² Score between Model and Human Predictions
putationalcostontheresults,weanalyzeperformance
| andhuman-modelfitwhilevaryingthecomputational |             |     |     |               |         | 0.5 |     |     |
| --------------------------------------------- | ----------- | --- | --- | ------------- | ------- | --- | --- | --- |
| budget,                                       | as measured | by  | LLM | calls. Figure | 7 plots |     |     |     |
0.4
| human-model   | fit                                 | as compute |          | budget varies | (see also erocS ²R |     |     |     |
| ------------- | ----------------------------------- | ---------- | -------- | ------------- | ------------------ | --- | --- | --- |
| Table5).      | Weobservean(inverted)U-shapedcurve: |            |          |               | Too                | 0.3 |     |     |
| little budget | gives                               | a bad      | fit, but | overshooting  | also de-           |     |     |     |
0.2
| gradesfit. | Thisresultalignswiththetheoryofbounded |     |     |     |     |     |     |     |
| ---------- | -------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
0.1
rationality[21],whicharguesforconsideringhuman’s
| limitedcognitiveresources,andwiththerationalanal- |     |     |     |     |     | 0.0 |     |     |
| ------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| ysisofhumanprocessinglimitations[23,40].          |     |     |     |     |     | 1   | 5   | 10  |
Number of LLM Calls per Iteration
|     |     |     |     |     |     | Batch, Hard |     | Batch, Fuzzy |
| --- | --- | --- | --- | --- | --- | ----------- | --- | ------------ |
Whatmakesgoodexperiments: LLMs,orInforma- Batch w/ Refinement, Hard Online, Fuzzy
| tion Gain? | We  | first study | the | importance | of the in- | Online, Hard |     |     |
| ---------- | --- | ----------- | --- | ---------- | ---------- | ------------ | --- | --- |
formation gain objective (Table 3), contrasting three R2scoreofhumanvsmodelac-
Figure7:
LLM(promptingwith
differentactivelearningmethods: curacyatdifferentcomputationalbudgets.
thehypothesesandaskingforagoodexperiment);Ran- ALLMcallbatch-samples15hypotheses.
dom(handcodedrandomgenerator),andInfoGain(main
method,withLLMproposingexperiments). SubstitutingInfoGainwithalternativemethodssignifi-
cantlydegradesmodelperformance. RerankingLLMproposalswithinformationgainisimportant,
andanLLM—onitsown—doesnotgenerateexperimentsthatareaseffective.
IsthisexplainedbythestrengthoftheLLMexperimentproposer,orbythestrengthoftheInfoGain
objective? WhileearlierresultssupportLLMs’effectivenessashypothesisproposers,Table4demon-
stratesthatarandomproposer,hand-designedunderreasonableassumptions,performssimilarlyto
anLLMexperimentproposer. Thisfindingisinlinewith[41]whicharguesthatLLMsmaynot
alwaysproducethemostusefulsetofcandidatequestions.
8

4 RelatedWork
Bayesian Concept Learning in Cognitive Science. Bayesian models of few-shot learning of
concepts and categories has a long legacy [32, 34, 42, 43, 44, 13, 14, 15, 33, 35, 45, 46, 47, 36].
OnZendo,[13,14,15]alsoengineersaprobabilisticcontext-freegrammartodefinetheBayesian
modeltoexplainZendohumandata;inferenceisintractable,andtheystudyvariousapproximate
inferencealgorithmsonthetask. Ourworkoptsfornaturallanguageasthehypothesisspaceforits
expressivenessandleveragesLLMstohelpwithapproximateinference.
Inductive Reasoning with Large Language Models. There are a number of recent works on
inductivereasoningwithLLMs[10,9,56,11,57]. [10,9]studytheinductivereasoningabilityof
vanillaLLMsandproposeasimplerefinementalgorithmtoimproveperformance. [11]explicitly
treatsLLMsasimportancesamplersandshowsthattheirmodel, withpriorlearnedfromhuman
dataandimportancesamplingastheirinferencealgorithm,ishuman-likeonsomedomains. Our
workframesmanyoftheseworksasbatchinference—inthespiritofimportancesampling,froma
probabilisticview—whichiscomparedinourresults. Additionally,wemodelthefulllife-cycleof
experimentationandhypothesisrevision.
Active Learning with Large Language Models. The problem of performing active learning
with the help of LLMs has been studied under the task of asking better questions with LLMs
[58,59,60,41,61]. GATE[58]directlypromptsLLMstoaskopen-ended,informativequestions.
Otherworks[59,60,41]useLLMstohelpproposeseveralcandidatequestions,andthenuseexpected
informationgaintoselectthequestiontobeasked. Followingthesepreviousworks,weinvestigate
therelevanceofclassiccriteriafromactivelearningsuchasexpectedinformationgain.
ProbabilisticInferencewithLargeLanguageModels. Theframeworkofprobabilisticinference
has been applied to LLM-based algorithms. Language-model cascades [62] provides a unifying
frameworkforseeingrecentinference-timeLLMalgorithms[63,64,65]asreasoningwithproba-
bilisticprograms. Otherwork[66]fine-tunesCoTmodelsbyformulatingtheproblemasmaximum
marginallikelihoodwherethemarginalizationoverthelatentchainofthoughtisdoneviaprobabilistic
inference. WeuseanLLMasanaidforSMC-S,butothershaveexploredusingSMCasanaidfor
LLMdecoding[67,68],whichalthoughtechnicallyverydifferent,isconceptuallycomplementary.
5 LimitationsandNextSteps
Theworkpresentedislimitedinimportantwaysthatsuggestnextsteps. Mostimmediately,manyof
thethehypothesesweconsideraresimpleandstereotypedinform,andmuchofthepromiseofusing
naturallanguageisthatitexposesarich,expressiverepresentationforcombiningandcreatingnew
ideas[70]. Moreambitiously,hypothesisgeneration,bothinscienceandineverydaythinking,often
involvesconjecturingtheexistenceofunseenobjects,notjustunknownregularities,andincorporating
thisabductivethinking—whichisabsentfromourmodel—couldopenmanydirections.
Althoughtheworkhereismostdirectlyanaccountofhumanbehaviorwithinthecontextofthegame
Zendo,ourmodelisalsomorebroadlyinspiredbythementalactivitiesofexperimentalscientistsas
theybuildtheoriesandmodels,weighhypotheses,anddesignexperiments. Twobasicfeaturesof
ourapproachreflectscientificexperimentationandtheorybuilding. First,scientifictheoriesapply
onlywithinaparticularregime. Forexample,manyequationsinphysicsonlyapplywhenobjectsare
movingslowly,andmanythermodynamicequationsonlyapplyatequilibrium. Outsidethisregime,
thetheoryisnolongerpredictive. Similarly,avariantofamodellikeourscouldhypothesizefuzzy,
probabilisticruleswhicheitherpredictacategorywithhighconfidence, oroutsidetheregimein
whichtheruleapplies,canfailtomakeadecisiveprediction.
Thesecondwayinwhichthisworkreflectsthepracticesofexperimentalscienceisthatitbuilds
itshypothesesviaanincrementalevolutionaryprocess. Inthisway,ourmodelisbestthoughtof
asperformingwhatissometimescalled‘normalscience’—whereoneworkswithinanexisting
paradigm, and considers piecemeal evidence — and does not model paradigm shifts [71] (what
a scientific theorist might pursue) or deeper conceptual changes [3] (what happens during child
development),bothofwhichrequiredeepreanalysisofabroadbatchofpastdata,ratherthanonline
incrementalrevision.
9

6 Acknowledgements
We are grateful to Neil Bramley and Jan-Philipp Fränken for providing the Zendo data, helpful
discussions,andcommentsonthemanuscript. WealsothankHaoTang,SimonAlford,CelineLee,
andtheanonymousreviewersforvaluablecommentsonthemanuscript. Thisworkwassupportedby
anNSFCAREERgrant.
References
[1] AndresHMendez,ChenYu,andLindaBSmith. Controllingtheinput:Howone-year-oldinfantssustain
visualattention. DevelopmentalScience,pagee13445,2023.
[2] ClaireCook,NoahD.Goodman,andLauraE.Schulz. Wheresciencestarts:Spontaneousexperiments
inpreschoolers’exploratoryplay. Cognition,120(3):341–349,2011. Probabilisticmodelsofcognitive
development.
[3] SusanCarey. ConceptualChangeInChildhood. MITPress,1985.
[4] LauraSchulz. Theoriginsofinquiry:Inductiveinferenceandexplorationinearlychildhood. Trendsin
cognitivesciences,16(7):382–389,2012.
[5] AlisonGopnik,AndrewNMeltzoff,andPatriciaKKuhl. Thescientistinthecrib:Minds,brains,andhow
childrenlearn. WilliamMorrow&Co,1999.
[6] David Klahr and Kevin Dunbar. Dual space search during scientific reasoning. Cognitive science,
12(1):1–48,1988.
[7] NickChaterandMikeOaksford.Theprobabilisticmind:ProspectsforBayesiancognitivescience.Oxford
UniversityPress,USA,2008.
[8] JoshuaBTenenbaum,CharlesKemp,ThomasLGriffiths,andNoahDGoodman. Howtogrowamind:
Statistics,structure,andabstraction. Science,331(6022):1279–1285,2011.
[9] LinluQiu,LiweiJiang,XimingLu,MelanieSclar,ValentinaPyatkin,ChandraBhagavatula,BailinWang,
YoonKim,YejinChoi,NouhaDziri,andXiangRen.Phenomenalyetpuzzling:Testinginductivereasoning
capabilitiesoflanguagemodelswithhypothesisrefinement. arXivpreprintarXiv:2310.08559,2023.
[10] RuochengWang,EricZelikman,GabrielPoesia,YewenPu,NickHaber,andNoahDGoodman.Hypothesis
search:Inductivereasoningwithlanguagemodels. arXivpreprintarXiv:2309.05660,2023.
[11] KevinEllis. Human-likefew-shotlearningviabayesianreasoningovernaturallanguage. NeurIPS,2023.
[12] PierreDelMoral,ArnaudDoucet,andAjayJasra. Sequentialmontecarlosamplers. JournaloftheRoyal
StatisticalSocietySeriesB:StatisticalMethodology,68(3):411–436,2006.
[13] NeilBramley,AnselmRothe,JoshTenenbaum,FeiXu,andToddGureckis. Groundingcompositional
hypothesisgenerationinspecificinstances. InProceedingsofthe40thannualconferenceofthecognitive
sciencesociety,2018.
[14] Jan-PhilippFränken,NikosCTheodoropoulos,andNeilRBramley. Algorithmsofadaptationininductive
inference. CognitivePsychology,137:101506,2022.
[15] NeilRBramleyandFeiXu. Activeinductiveinferenceinchildrenandadults:Aconstructivistperspective.
Cognition,238:105471,2023.
[16] AlisonGopnikandDavidMSobel. Detectingblickets:Howyoungchildrenuseinformationaboutnovel
causalpowersincategorizationandinduction. Childdevelopment,71(5):1205–1222,2000.
[17] ChiZhang,BaoxiongJia,MarkEdmonds,Song-ChunZhu,andYixinZhu.Acre:Abstractcausalreasoning
beyondcovariation. InProceedingsoftheieee/cvfconferenceoncomputervisionandpatternrecognition,
pages10643–10653,2021.
[18] DennisVLindley.Onameasureoftheinformationprovidedbyanexperiment.TheAnnalsofMathematical
Statistics,27(4):986–1005,1956.
[19] TomRainforth,AdamFoster,DesiRIvanova,andFreddieBickfordSmith. Modernbayesianexperimental
design. StatisticalScience,39(1):100–114,2024.
[20] BurrSettles. Activelearningliteraturesurvey. 2009.
[21] HerbertASimon. Abehavioralmodelofrationalchoice. Thequarterlyjournalofeconomics,pages
99–118,1955.
[22] AdamNSanborn,ThomasLGriffiths,andDanielJNavarro. Rationalapproximationstorationalmodels:
alternativealgorithmsforcategorylearning. Psychologicalreview,117(4):1144,2010.
10

[23] ThomasL.Griffiths,FalkLieder,andNoahD.Goodman. Rationaluseofcognitiveresources:Levelsof
analysisbetweenthecomputationalandthealgorithmic. TopicsinCognitiveScience,7(2):217–229,2015.
[24] RogerLevy,FlorenciaReali,andThomasGriffiths. Modelingtheeffectsofmemoryonhumanonline
sentenceprocessingwithparticlefilters. Advancesinneuralinformationprocessingsystems,21,2008.
[25] AdamNSanbornandNickChater. Bayesianbrainswithoutprobabilities. Trendsincognitivesciences,
20(12):883–893,2016.
[26] XinyunChen,MaxwellLin,NathanaelSchärli,andDennyZhou. Teachinglargelanguagemodelsto
self-debug. arXivpreprintarXiv:2304.05128,2023.
[27] ChristianNaesseth,FredrikLindsten,andThomasSchon. Nestedsequentialmontecarlomethods. In
InternationalConferenceonMachineLearning,pages1292–1301.PMLR,2015.
[28] JunSLiuandJunSLiu. MonteCarlostrategiesinscientificcomputing,volume10. Springer,2001.
[29] TuanAnhLe. Abetterproofofunbiasednessofthesequentialmontecarlobasednormalizingconstant
estimator,2023.
[30] OpenAI. Gpt-4technicalreport,2023.
[31] ShunyuYao,JeffreyZhao,DianYu,NanDu,IzhakShafran,KarthikNarasimhan,andYuanCao. React:
Synergizingreasoningandactinginlanguagemodels. arXivpreprintarXiv:2210.03629,2022.
[32] NoahDGoodman,JoshuaBTenenbaum,JacobFeldman,andThomasLGriffiths. Arationalanalysisof
rule-basedconceptlearning. Cognitivescience,32(1):108–154,2008.
[33] StevenThomasPiantadosi. Learningandthelanguageofthought. PhDthesis,MIT,2011.
[34] BrendenMLake,RuslanSalakhutdinov,andJoshuaBTenenbaum. Human-levelconceptlearningthrough
probabilisticprograminduction. Science,350(6266):1332–1338,2015.
[35] GokerErdogan, IlkerYildirim, andRobertAJacobs. Fromsensorysignalstomodality-independent
conceptualrepresentations:Aprobabilisticlanguageofthoughtapproach. PLoScomputationalbiology,
11(11):e1004610,2015.
[36] MathiasSablé-Meyer,KevinEllis,JoshTenenbaum,andStanislasDehaene. Alanguageofthoughtforthe
mentalrepresentationofgeometricshapes. CognitivePsychology,139:101527,2022.
[37] GatiVAher,RosaIArriaga,andAdamTaumanKalai. Usinglargelanguagemodelstosimulatemultiple
humansandreplicatehumansubjectstudies. InInternationalConferenceonMachineLearning,pages
337–371.PMLR,2023.
[38] Danica Dillion, Niket Tandon, Yuling Gu, and Kurt Gray. Can ai language models replace human
participants? TrendsinCognitiveSciences,2023.
[39] IshitaDasgupta,AndrewKLampinen,StephanieCYChan,AntoniaCreswell,DharshanKumaran,JamesL
McClelland,andFelixHill.Languagemodelsshowhuman-likecontenteffectsonreasoning.arXivpreprint
arXiv:2207.07051,2022.
[40] JohnR.Anderson. Theadaptivecharacterofthought. 1990.
[41] KunalHanda,YarinGal,ElliePavlick,NoahGoodman,JacobAndreas,AlexTamkin,andBelindaZLi.
Bayesianpreferenceelicitationwithlanguagemodels. arXivpreprintarXiv:2403.05534,2024.
[42] MarieAmalric,LipingWang,PierrePica,SantiagoFigueira,MarianoSigman,andStanislasDehaene.
Thelanguageofgeometry:Fastcomprehensionofgeometricalprimitivesandrulesinhumanadultsand
preschoolers. PLoScomputationalbiology,13(1):e1005273,2017.
[43] KevinEllis,AdamAlbright,ArmandoSolar-Lezama,JoshuaBTenenbaum,andTimothyJO’Donnell.
Synthesizingtheoriesofhumanlanguagewithbayesianprograminduction. Naturecommunications,
13(1):5024,2022.
[44] KevinEllis,CatherineWong,MaxwellNye,MathiasSablé-Meyer,LucasMorales,LukeHewitt,Luc
Cary,ArmandoSolar-Lezama,andJoshuaB.Tenenbaum. Dreamcoder:Bootstrappinginductiveprogram
synthesiswithwake-sleeplibrarylearning. InPLDI,2021.
[45] LucasTian,KevinEllis,MartaKryven,andJoshTenenbaum. Learningabstractstructurefordrawingby
efficientmotorprograminduction. AdvancesinNeuralInformationProcessingSystems,33:2686–2697,
2020.
[46] FerasASaad,MarcoFCusumano-Towner,UlrichSchaechtle,MartinCRinard,andVikashKMansinghka.
Bayesiansynthesisofprobabilisticprogramsforautomaticdatamodeling. ProceedingsoftheACMon
ProgrammingLanguages,3(POPL):1–32,2019.
[47] PercyLiang,MichaelI.Jordan,andDanKlein. Learningdependency-basedcompositionalsemantics. In
ACL,pages590–599,2011.
11

[48] AndrewGWilsonandPavelIzmailov. Bayesiandeeplearningandaprobabilisticperspectiveofgeneral-
| ization. Advancesinneuralinformationprocessingsystems,33:4697–4708,2020. |     |     |
| ------------------------------------------------------------------------ | --- | --- |
[49] SreejanKumar,CarlosGCorrea,IshitaDasgupta,RajaMarjieh,MichaelHu,RobertD.Hawkins,Jonathan
Cohen,NathanielDaw,KarthikRNarasimhan,andThomasL.Griffiths. Usingnaturallanguageand
| programabstractionstoinstillhumaninductivebiasesinmachines. |                                  | InNeurIPS,2022. |
| ----------------------------------------------------------- | -------------------------------- | --------------- |
| [50] FrançoisChollet.                                       | Onthemeasureofintelligence,2019. |                 |
[51] PedroATsividis,JoaoLoula,JakeBurga,NathanFoss,AndresCampero,ThomasPouncy,SamuelJ
Gershman,andJoshuaBTenenbaum.Human-levelreinforcementlearningthroughtheory-basedmodeling,
| exploration,andplanning. | arXivpreprintarXiv:2107.12544,2021.        |                |
| ------------------------ | ------------------------------------------ | -------------- |
| [52] KevinPMurphy.       | Machinelearning:aprobabilisticperspective. | MITpress,2012. |
[53] JoshuaBrettTenenbaum. ABayesianframeworkforconceptlearning. PhDthesis,MassachusettsInstitute
ofTechnology,1999.
[54] StevenTPiantadosi,JoshuaBTenenbaum,andNoahDGoodman. Thelogicalprimitivesofthought:
Empiricalfoundationsforcompositionalcognitivemodels. Psychologicalreview,123(4):392,2016.
[55] Jan-PhilippFränken,ChristopherGLucas,NeilRBramley,andStevenTPiantadosi. Modelinginfant
objectperceptionasprograminduction. arXivpreprintarXiv:2309.07099,2023.
[56] YangqiaoyuZhou,HaokunLiu,TejesSrivastava,HongyuanMei,andChenhaoTan.Hypothesisgeneration
| withlargelanguagemodels. | arXivpreprintarXiv:2404.04326,2024. |     |
| ------------------------ | ----------------------------------- | --- |
[57] SarahSchwettmann,TamarShaham,JoannaMaterzynska,NeilChowdhury,ShuangLi,JacobAndreas,
DavidBau,andAntonioTorralba. Find:Afunctiondescriptionbenchmarkforevaluatinginterpretability
| methods. AdvancesinNeuralInformationProcessingSystems,36,2023. |     |     |
| -------------------------------------------------------------- | --- | --- |
[58] Belinda Z Li, Alex Tamkin, Noah Goodman, and Jacob Andreas. Eliciting human preferences with
| languagemodels. | arXivpreprintarXiv:2310.11589,2023. |     |
| --------------- | ----------------------------------- | --- |
[59] WasuTopPiriyakulkij,VolodymyrKuleshov,andKevinEllis. Activepreferenceinferenceusinglanguage
modelsandprobabilisticreasoning. InNeurIPSFMDMWorkshop,2023.
[60] GabrielGrand,ValerioPepe,JacobAndreas,andJoshuaBTenenbaum. Looselipssinkships: Asking
questionsinbattleshipwithlanguage-informedprogramsampling. arXivpreprintarXiv:2402.19471,2024.
[61] ChinmayaAndukuri,Jan-PhilippFränken,TobiasGerstenberg,andNoahDGoodman.Star-gate:Teaching
languagemodelstoaskclarifyingquestions. arXivpreprintarXiv:2403.19154,2024.
[62] DavidDohan,WinnieXu,AitorLewkowycz,JacobAustin,DavidBieber,RaphaelGontijoLopes,Yuhuai
Wu,HenrykMichalewski,RifASaurous,JaschaSohl-Dickstein,etal. Languagemodelcascades. arXiv
preprintarXiv:2207.10342,2022.
[63] Maxwell Nye, Anders Andreassen, Guy Gur-Ari, Henryk Witold Michalewski, Jacob Austin, David
Bieber,DavidMartinDohan,AitorLewkowycz,MaartenPaulBosma,DavidLuan,CharlesSutton,and
AugustusOdena. Showyourwork:Scratchpadsforintermediatecomputationwithlanguagemodels,2021.
https://arxiv.org/abs/2112.00114.
[64] Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Fei Xia, Ed Chi, Quoc V Le, Denny
Zhou,etal. Chain-of-thoughtpromptingelicitsreasoninginlargelanguagemodels. AdvancesinNeural
InformationProcessingSystems,35:24824–24837,2022.
[65] AntoniaCreswell,MurrayShanahan,andIrinaHiggins. Selection-inference:Exploitinglargelanguage
modelsforinterpretablelogicalreasoning. arXivpreprintarXiv:2205.09712,2022.
[66] MatthewDouglasHoffman,DuPhan,DavidDohan,SholtoDouglas,TuanAnhLe,AaronParisi,Pavel
Sountsov,CharlesSutton,SharadVikram,andRifASaurous.Trainingchain-of-thoughtvialatent-variable
| inference. AdvancesinNeuralInformationProcessingSystems,36,2024. |     |     |
| ---------------------------------------------------------------- | --- | --- |
[67] AlexanderKLew,TanZhi-Xuan,GabrielGrand,andVikashKMansinghka. Sequentialmontecarlo
steeringoflargelanguagemodelsusingprobabilisticprograms. arXivpreprintarXiv:2306.03081,2023.
[68] StephenZhao,RobBrekelmans,AlirezaMakhzani,andRogerGrosse. Probabilisticinferenceinlanguage
modelsviatwistedsequentialmontecarlo. arXivpreprintarXiv:2404.17546,2024.
[69] Zirui Zhao, Wee Sun Lee, and David Hsu. Large language models as commonsense knowledge for
| large-scaletaskplanning. | arXivpreprintarXiv:2305.14078,2023. |     |
| ------------------------ | ----------------------------------- | --- |
[70] ElizabethSpelke. WhatMakesUsSmart?CoreKnowledgeandNaturalLanguage,pages277–312. 03
2003.
| [71] ThomasSamuelKuhn. | Thestructureofscientificrevolutions. | 1962. |
| ---------------------- | ------------------------------------ | ----- |
12

A Appendix
Contents
A.1 ProoffortheweightupdateofLLM-SMC-S . . . . . . . . . . . . . . . . . . . . . 14
A.2 Codeanddataavailability. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 14
A.3 ZendoandACREdetails . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 14
A.4 Algorithmdetails . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
A.5 Examplehypothesistracesfrommodels . . . . . . . . . . . . . . . . . . . . . . . 16
A.6 Baselinedescriptions . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 17
A.7 Priors . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 18
A.8 Computationalcost . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 18
A.9 Humanstudyon‘majorityisred’ruledetails . . . . . . . . . . . . . . . . . . . . 18
A.10 Prompts . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 23
A.11 Supplementalresults . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 23
13

A.1 ProoffortheweightupdateofLLM-SMC-S
Proposition1. IfH,W inputtoProcedureLLM-SMC-Sisproperlyweightedwithrespecttoγ,then
theoutputh′,w′isproperlyweightedwithrespecttoγ′.
|     | (cid:82) |     |     |     |     |     |     | γ′(h′) |     |     |
| --- | -------- | --- | --- | --- | --- | --- | --- | ------ | --- | --- |
Proof.LetZ = γ′(h′)dh′bethenormalizingconstantofγ′andπ′(h′)= bethenormalized
|     | π′  |     |     |     |     |     |     | Z π′ |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
target. Wewanttoshow
|     |     |     | E[w′f(h′)]=Z |     | E [f(h′)]. |     |     |     |     |     |
| --- | --- | --- | ------------ | --- | ---------- | --- | --- | --- | --- | --- |
π′ π′(h′)
Followingargumentssimilarto[29],wehave
| LHS                    |     |          |        |                     |       |          |                         |     |     | (7) |
| ---------------------- | --- | -------- | ------ | ------------------- | ----- | -------- | ----------------------- | --- | --- | --- |
|                        |     | (cid:20) |        |                     |       | (cid:21) |                         |     |     |     |
|                        |     |          | A(h′,H | ,W )                |       |          |                         |     |     |     |
| =E                     |     |          |        | t t                 | f(h′) |          | (subinthedefinitionofw) |     |     |     |
| Ht,Wt,h′,x1:t+1,y1:t+1 |     |          | (h′|H  |                     |       |          |                         |     |     |     |
|                        |     |          | q t+1  | t ,x 1:t+1 ,y 1:t+1 | )     |          |                         |     |     |     |
(8)
|       | (cid:20)(cid:90) |     |           | (cid:21) |     |         |     |               |     |     |
| ----- | ---------------- | --- | --------- | -------- | --- | ------- | --- | ------------- | --- | --- |
| =E    | A(h′,H           | ,W  | )f(h′)dh′ |          |     | (writeE |     | asanintegral) |     |     |
| Ht,Wt |                  | t   | t         |          |     |         |     | h′∼qt+1       |     |     |
(9)
|     | (cid:34) |     |     |     | (cid:35) |     |     |     |     |     |
| --- | -------- | --- | --- | --- | -------- | --- | --- | --- | --- | --- |
1 n γ′(h′)r(h(i)|h′)
|          | (cid:88) | w(i) |         | f(h′)dh′ |     |     |                         |     |     |     |
| -------- | -------- | ---- | ------- | -------- | --- | --- | ----------------------- | --- | --- | --- |
| =E Ht,Wt |          |      |         |          |     |     | (subinthedefinitionofA) |     |     |     |
|          | n        |      | γ(h(i)) |          |     |     |                         |     |     |     |
i=1
(10)
| 1 n      |           | (cid:20)(cid:90) | γ′(h′)r(h(i)|h′) |          | (cid:21) |     |          |          |     | (cid:90) |
| -------- | --------- | ---------------- | ---------------- | -------- | -------- | --- | -------- | -------- | --- | -------- |
| (cid:88) |           | w(i)             |                  | f(h′)dh′ |          |     |          | (cid:88) |     |          |
| =        | E         |                  |                  |          |          |     | (pullthe | outofthe |     | )        |
| n        | h(i),w(i) |                  | γ(h(i))          |          |          |     |          |          |     |          |
i=1
(11)
1 n
| (cid:88) |     | [w(i)g(h(i))] |     |     |     | (denotetheintegralasg(h(i))) |     |     |     |     |
| -------- | --- | ------------- | --- | --- | --- | ---------------------------- | --- | --- | --- | --- |
= E
| n   | h(i),w(i) |     |     |     |     |     |     |     |     |     |
| --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
i=1
(12)
|        |        |     |     |     |     | (apply                     |     | the proper | weighting |     |
| ------ | ------ | --- | --- | --- | --- | -------------------------- | --- | ---------- | --------- | --- |
| =Z E   | [g(h)] |     |     |     |     |                            |     |            |           |     |
| π π(h) |        |     |     |     |     | propertywithtestfunctiong) |     |            |           |     |
(13)
| (cid:90) | (cid:90) γ′(h′)r(h|h′) |     |            |     |     |     |                       |     |     |     |
| -------- | ---------------------- | --- | ---------- | --- | --- | --- | --------------------- | --- | --- | --- |
| =Z       | π(h)                   |     | f(h′)dh′dh |     |     |     | (subinexpressionforg) |     |     |     |
π
γ(h)
(14)
(cid:90) (cid:90)
| = γ′(h′)r(h|h′)f(h′)dh′dh |     |     |     |     |     | (canceltermsusingZ |     |     | =γ/π) |     |
| ------------------------- | --- | --- | --- | --- | --- | ------------------ | --- | --- | ----- | --- |
π
(15)
(cid:90)
| γ′(h′)f(h′)dh′ |     |     |     |     |     |     | (r(h′|h)isnormalized) |     |     |     |
| -------------- | --- | --- | --- | --- | --- | --- | --------------------- | --- | --- | --- |
=
(16)
| =Z E      | [f(h′)] |     |     |     |     |     |     | (Z  | =γ′/π′) |     |
| --------- | ------- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
| π′ π′(h′) |         |     |     |     |     |     |     |     | π′      |     |
(17)
| =RHS. |     |     |     |     |     |     |     |     |     | (18) |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
A.2 Codeanddataavailability
Codeanddataavailableat
https://github.com/topwasu/doing-experiments-and-revising-rules/
A.3 ZendoandACREdetails
Zendo. Zendoisagamewhereaplayerseekstoinferahiddenbinaryruleaboutassembliesof
coloredblocks. Thegamestartsbyprovidingtheplayerwithapositivescenethatfollowsthehidden
14

rule. Then,theplayerqueriesanoracleastoaparticularscenefollowstheruleornot,ormakesa
guessaboutthesecretrule. Thegameendswhentheyguesscorrectly.
Bramleyetal. (2018)[13]introducesa2DversionoftheZendogameshowninFigure3. Thescenes
consistofblocks,eachwithitsowncolor(red,blue,green)andsize(small,medium,large). The
blockscanhavedifferentorientationsandpositionsina2Dscene. Theymayandmaynottoucheach
other. Thegamestartswithaninitialphasewherearule-followingsceneisgiven,followedby7
roundsofactivelearningphasewheretheplayergetstoqueryanoracleforgroundtruthprediction.
Attheend,theplayerentersapredictionphasewheretheyareaskedtogivepredictionsfor8test
scenes(4rule-followingand4notrule-following). Bramleyetal. (2018)studyhumangameplayon
10rules,collectingdatafrom30participantswhoeachplayZendo10times(onceperrule). They
useacoverstoryofanalienplanetwheresomearrangementsofblocksemitradiation,andthetaskis
tofigureoutarulepredictingradiationemission.
Zendo is most naturally framed as a visual-physical concept learning problem. For our model,
however,wewillworkwithdiscretesymbolicdescriptionsofscenes. Thismakesthatproblemmore
compatiblewiththelanguage-of-thoughtparadigm,andalsoallowsusingLLMstooperationalizethe
languageofthought. WethereforemodifyBramleyetal. (2018)’sversionofZendobyassociating
eachblockinascenewithdiscreteattributesinstead. Thefiveattributesarecolor(red,blue,green),
size (small, medium, large), orientation (upright, left, right, strange), groundedness (grounded,
ungrounded,stacking),andtouching(whichblocksittouches/stacks). Whilethisnaturallanguage
versionofthegameremovescontinuousattributes,suchasx,ypositionandorientationin2Dspace,
fromitsscenerepresentations,thesefiveattributesstillmaintainthecomplexityofthegameandare
sufficientforall10Zendorules.4
ThedataislicensedunderCC-BY4.0.
ActiveACRE. Weconverttheoriginallyvisualtasksintosymbolicversionofthetasks,similar
to [9]. While the ground truth rule always has the structure that the blicket machine produces
noiseswhenoneormore"blicket"objects(eachobjectiseitherablicketoranon-blicket)isplaced
on the machine, in contrast to [9], we do not hint the learners that the ground truth rule is of
this form, which means the learners are free to think that the rule may have to do with colors,
number of objects, etc. We further modify the task to incorporate elements of active learning,
making the logistics similar to Zendo: the game starts with 8 relevant objects, described with
color(gray/red/blue/green/brown/cyan/purple/yellow),material(metal/rubber),andshapeattributes
(cube/sphere/cylinder),placedontheblicketmachinewhichcausesthemachinemakessoundsand
followsby7roundsofquery. Thepredictionphaseteststhemodelsonallpossiblecombinations
oftheeightobjects. Wecallthisresultingdomain,ActiveACRE.Figure1partiallyshowswhata
gameplayofsimplifiedActiveACRElookslike.
Toobtainthe8initialobjects,wesampleuniformlyfromthethreeattributestogetanobjectandkeep
doingthisuntilweachieve8uniqueobjects. Thiscanbedonewithasimplecode,withoutexternal
data.
A.4 Algorithmdetails
Forallmethods,unlessspecified,thenumberofLLMcallsusedpereachiterationis5witheachcall
batch-sampling15naturallanguagehypotheses.
BatchInference. Forbatch,fuzzymodel,wecapthenumberofuniquehypothesesconsidered
to30,otherwisewewouldhavetoomanyhypothesesconsidered,sinceallfuzzyhypotheseshave
non-zeroposteriorprobability,makinginferenceverycomputeintensive.
BatchInferencewithRefinement. Wesetthenumberofrefinementto2(wehavetriedincreasing
thenumberofrefinementto4butdidn’tseeanyimprovement). Following[9],thismethodworks
asfollows: (1)itfirstbatch-samplesmanyhypotheseswithLLM,(2)selectthebesthypothesis(in
4The10rulesweuseare“there’sared",“allarethesamesize",“nothingisupright",“oneisblue",“there’sa
smallblue",“allareblueorsmall",“aredisbiggerthanallnonreds",“sometouch",“ablueandaredtouch"
“somepiecesarestacked”,and“somepiecesarestacked"
15

Algorithm1LLM-SMC-Salgorithm
| Let(x | ,y )bethefirstdatapointweobserve |     |     |     |     |     |     |     |     |
| ----- | -------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
1 1
h(1),...,h(n)
|     |     | ∼q(h|x | 1 ,y 1 ) |     |     |     |     |     |     |
| --- | --- | ------ | -------- | --- | --- | --- | --- | --- | --- |
1 1
| w(i) | p(x1,y1,h( | i)) |          |     |     |     |     |              |     |
| ---- | ---------- | --- | -------- | --- | --- | --- | --- | ------------ | --- |
|      | ←          | 1   | for1≤i≤n |     |     |     |     | ▷Reweighting |     |
1 q(h|x1,y1)
| H 1          | ←Resampling(H                     |     | 1 ,W 1 | )   |      |     |     | ▷Resampling |     |
| ------------ | --------------------------------- | --- | ------ | --- | ---- | --- | --- | ----------- | --- |
| fort=2,...,T |                                   | do  |        |     |      |     |     |             |     |
|              | Theactivelearningalgorithmgives(x |     |        |     | ,y ) |     |     |             |     |
t t
h(1),...,h(n)
|     |          | ∼q(h|H |     | ,x ,y            | )                     |                    |                   | ▷Rejuvenating |     |
| --- | -------- | ------ | --- | ---------------- | --------------------- | ------------------ | ----------------- | ------------- | --- |
|     | t        | t      | t−1 | 1:t 1:t          |                       |                    |                   |               |     |
|     |          |        |     |                  | p(h( i)|x1:t,y1:t)r(h | (j )               | |h( i),x1:t,y1:t) |               |     |
|     | A(h(i),H | ,W     | )=  | 1 (cid:80)n w(j) | t                     | t − 1              | t                 |               |     |
|     | t        | t−1    | t−1 | n j=1            | t−1                   | (j)|x1:t−1,y1:t−1) |                   |               |     |
p(h
|     |        | A(h( i),Ht−1,Wt−1) |     |          |     | t   |     |              |     |
| --- | ------ | ------------------ | --- | -------- | --- | --- | --- | ------------ | --- |
|     | w(i) ← |                    |     | for1≤i≤n |     |     |     | ▷Reweighting |     |
|     | t      | t                  |     |          |     |     |     |              |     |
q(h( i)|Ht−1,x1:t,y1:t)
t
|     | H t ←Resampling(H |     | t ,W | t ) |     |     |     | ▷Resampling |     |
| --- | ----------------- | --- | ---- | --- | --- | --- | --- | ----------- | --- |
endfor
Algorithm2Bfunctionpseudocode
| functionB(x |     | ,y      | ,H) |     |     |     |     |     |     |
| ----------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
|             |     | 1:t 1:t |     |     |     |     |     |     |     |
result=∅
h ,...,h =top-k-lowest-likelihood(H,x ,y ) ▷getkhypotheseswithlowestlikelihood
|     | 1   | k   |     |     | 1:t | 1:t |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
fori=1,...,kdo
|     | H    | =LLM(x  | ,y  | ,h )    |                                       |           | ▷getneighbors(nb)ofh      |     |     |
| --- | ---- | ------- | --- | ------- | ------------------------------------- | --------- | ------------------------- | --- | --- |
|     | nb   |         | t t | i       |                                       |           |                           |     | i   |
|     | H    | ={h     | ∈H  | |p(h |x | ,y )≤p(h                              | |x ,y     | )} ▷filteroutbadneighbors |     |     |
|     | nb   | nb      | nb  | nb      | 1:t 1:t                               | i 1:t 1:t |                           |     |     |
|     | if|H | |>mthen |     |         | ▷wewanttoconsideramaximumofmneighbors |           |                           |     |     |
nb
w(i) ←p(h(i)|x
|     |     |                  |     | ,y )for1≤i≤n |      |          |     |     |     |
| --- | --- | ---------------- | --- | ------------ | ---- | -------- | --- | --- | --- |
|     |     | nb               | nb  | 1:t 1:t      |      |          |     |     |     |
|     | H   | ←Down−Sampling(H |     |              | ,p=W | ,size=m) |     |     |     |
|     |     | nb               |     |              | nb   | nb       |     |     |     |
endif
|     | result=result∪H |     |     | nb  |     |     |     |     |     |
| --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
endfor
returnresult
endfunction
numbersofdatapointsaccounted)toberefined,(3)useLLMtooutputabatchofrefinedhypotheses,
and(4)repeatthe(2)-(3)stepsuntilatleastonehypothesisfullyaccountsforalldatapoints.
OnlineInference(LLM-SMC-S) ThealgorithmforLLM-SMC-SisdescribedinAlgorithm1.
Forthefirstiteration,theinitialimportantproposerq(h|x ,y )isdefinedtobeanLLM,similarto
1 1
| batchinference. |     | Wedefinetheforwardkernelqinthealgorithmasfollows: |         |            |          |          |              |     |      |
| --------------- | --- | ------------------------------------------------- | ------- | ---------- | -------- | -------- | ------------ | --- | ---- |
|                 |     |                                                   | q(h|H,x | 1:t ,y 1:t | )∝1[h∈(H | ∪B(x 1:t | ,y 1:t ,H))] |     | (19) |
ThepseudocodeforB canbefoundedatAlgorithm2. WhatB isdoingisbasicallylookatlow
likelihoodhypotheses,promptLLMtocomeupwiththeirneighbors,andfilteroutbadneighbors
andlimitthenumberofchosenneighborstom. Wefindthathavingthedown-samplingsteptokeep
thenumberofneighborsconsideredlowishelpfulinpractice,butonecanremovethissteptomake
B fullydeterministic. TheLLMfunctioninthepseudocodemeanspromptinganLLMwithzero
temperature.
A.5 Examplehypothesistracesfrommodels
Batch. ’Blocksmusttouchatleastoneotherblock’isproposedbutisimmediatelyfalsifiedbyan
existingexperimentwhereascenewithnoblockstouchingisnegative.
Batchwithrefinement. ‘Blueblocksmustnottouchgreenblocks’isproposedandthenrefined
into ‘Blue blocks must not touch blocks of any color other than red’. This hypothesis later gets
falsified,withoutanopportunitytorefineitselfsincethemodelisnotonline,whenascenewithno
blockstouchingisnegative.
16

|                | Same Priors Model vs Human         |     |                | Different Priors Model vs Human    |     |         |
| -------------- | ---------------------------------- | --- | -------------- | ---------------------------------- | --- | ------- |
| 0.9            |                                    |     |                | 0.9                                |     |         |
|                | R² = 0.22                          |     |                | R² = 0.57                          |     |         |
| 0.8            |                                    |     |                | 0.8                                |     |         |
| ycaruccA namuH |                                    |     | ycaruccA namuH |                                    |     |         |
| 0.7            |                                    |     |                | 0.7                                |     |         |
| 0.6            |                                    |     |                | 0.6                                |     |         |
| 0.5            |                                    |     |                | 0.5                                |     |         |
| 0.4            |                                    |     |                | 0.4                                |     |         |
|                | 0.5                                | 0.6 | 0.7            | 0.5                                | 0.6 | 0.7 0.8 |
|                | Average Model Predicted Probabilty |     |                | Average Model Predicted Probabilty |     |         |
Figure8: Humanvsonline,fuzzymodelaccuracybinnedby4rule-following(RF)and4notrule-
following(NotRF)testscenes. Thisfigureshowsonline,fuzzymodelwithsameanddifferentpriors
forϵandδ
Online. ‘Theremustbeablueblock’isproposedandaddedtothepoolofparticles. Sinceithas
higherpriorthanotherparticles(hasshorterlength);itkeepssurvivingwhileothersgetkilled,despite
someconformingwiththedata. Uponseeingascenewithabluetouchingagreenbeingnegative,the
particle‘Theremustbeablueblock’isperturbedinto‘theremustbeablueblocktouchingared
block’.
A.6 Baselinedescriptions
Inprobabilisticinferenceterms,bothbatchwithandwithoutrefinementcorrespondtoimportance
[p(h′|x1:t,y1:t)1[h=h′]].
| samplingp(h|x                                | ,y      | )=E             | [1[h=h′]]=E |                    |                 |     |
| -------------------------------------------- | ------- | --------------- | ----------- | ------------------ | --------------- | --- |
|                                              | 1:t 1:t | p(h′|x1:t,y1:t) |             | q(h′|x1:t,y1:t)    | q(h′|x1:t,y1:t) |     |
| Thedifferenceinthetwobaselineslieinhowq(h′|x |         |                 |             | ,y )isconstructed. |                 |     |
1:t 1:t
Batch. q(h|x ,y )=U(LLM(x ,y ))whereLLM(...)promptsanLLMtoreturnalistof
|     | 1:t 1:t |     | 1:t 1:t |     |     |     |
| --- | ------- | --- | ------- | --- | --- | --- |
hypotheses
Batch with refinement. q(h|x 1:t ,y 1:t ) = U(Refined-LLM(x 1:t ,y 1:t ,None,0)) where
| Refined-LLM | isdefinedasfollows: |     |     |     |     |     |
| ----------- | ------------------- | --- | --- | --- | --- | --- |
First,lets(h,x ,y )= 1(cid:80)t 1[h(x )=y ]. Thissimplyscoreswhatpercentageofdatapoints
|     | 1:t 1:t |     | i i |     |     |     |
| --- | ------- | --- | --- | --- | --- | --- |
t i=1
| inx 1:t ,y            | 1:t thathmakescorrectpredictions. |     | Then,  |     |     |     |
| --------------------- | --------------------------------- | --- | ------ | --- | --- | --- |
| functionRefined-LLM(x |                                   | ,y  | ,h,k): |     |     |     |
1:t 1:t
| H =LLM-with-h(x |     | ,y  | ,h)#PromptsLLMtorefineh |     |     |     |
| --------------- | --- | --- | ----------------------- | --- | --- | --- |
1:t 1:t
ifk =K:
return∅
| elseif∃h′ | ∈H,s(h′,x | ,y  | )=1: |     |     |     |
| --------- | --------- | --- | ---- | --- | --- | --- |
1:t 1:t
| returnh′ | ∈H|s(h′,x | ,y  | )=1 |     |     |     |
| -------- | --------- | --- | --- | --- | --- | --- |
1:t 1:t
else:
| h∗                  | =argmax | (s(h′,x | ,y ))       |     |     |     |
| ------------------- | ------- | ------- | ----------- | --- | --- | --- |
|                     | h′∈H    |         | 1:t 1:t     |     |     |     |
| returnRefined−LLM(x |         |         | ,y ,h∗,k+1) |     |     |     |
|                     |         |         | 1:t 1:t     |     |     |     |
whereK isthenumberofrefinementsallowed.
17

Method NumberofLLMCallsPerIteration
1 5 10
Batch,Fuzzy 4.58±0.12 4.57±0.15 4.56±0.16
Online,Fuzzy 5.11±0.04 5.35±0.09 5.28±0.06
Batch,Hard 6.16±0.17 6.01±0.19 6.18±0.14
Batchw/Refinement,Hard 6.15±0.16 6.18±0.14 5.83±0.16
Online,Hard 6.15±0.26 6.55±0.13 6.38±0.11
Table5: Averagepredictiveposterior(standarderrorcomputedover5seeds)ofmodelswithdifferent
numberofLLMcalls(eachLLMbatch-samples15hypotheses)onZendo.
A.7 Priors
Priorsforϵandδ p(δ)hasameanof0.7andastandarddeviationof0.1,andp(ϵ)hasameanof
0.9andastandarddeviationof0.01. Bothdistributionsaretruncatedtoremainwithintherange[0.5,
1]. Wefoundthatusingdifferentpriorsforϵandδresultsinamorehuman-likebehaviorasshownin
Figure8.
Priorforh Weletp(h)beinverselyproportionaltothewordcountofhforZendoanduniformfor
ActiveACRE.
ForZendo,weconsiderusingapriorthatwoulddecayexponentiallyinlengthbutfindthatletting
p(h)∝( 1 )2alreadymakestheparticlesbecomemostlyshortstrings. Apriordecaying
word_count(h)
exponentiallyinstringlengthwoulddefinitelybetooharshonthehypotheses.
A.8 Computationalcost
ComputationalCostAnalysis Table5showstheperformanceofmodelswithdifferentcompute
budgets(numberofLLMcallsperiteration)onZendo. Itturnsoutthattheperformanceofbatch
inferencemodelsplateausafterjust15hypotheses(1LLMcall),whiletheperformanceofonline
inference models benefits from being able to sample more hypotheses but also plateaus after 75
hypotheses(5LLMcalls).
Experiments Compute Resources We also describe here the compute resources required to
reproducetheexperiments. ThemaincomputecostcomesfromOpenAIAPIwhichwecalltoprompt
GPTs. Themodelswith1,5,10LLMcallspereachiterationusesuproughly$0.5,$1.5,$3OpenAI
APIcredittorunaZendotask. ForZendo,oneneedstorun50tasks—10Zendotaskson5different
seeds—togettheperformancenumbersofamethodlikewereported. Theactualcost, however,
couldbelowerthancalculatedsinceonecancacheLLMresponses.
A.9 Humanstudyon‘majorityisred’ruledetails
20participantsfromouracademicdepartmentwererecruitedviaSlacktoattempttherule"themajor-
ityofblocksarered". Theparticipantsarecompensated$10-$20dependingontheirperformance
($10baserate+$1.25bonusforeachcorrecttestscenceprediction–thereare8testscenes). Figure9
showsthewebinterfacedisplayedtoparticipants. Thefullinstructionsgiventohumanparticipants
aredisplayedatFigures12and13.
18

Figure9: Exampleofthewebinterfaceshowntoparticipants.
Figure10: FirstfigureforhumanparticipantsinstructionsshownatFigure12
19

Figure11: SecondfigureforhumanparticipantsinstructionsshownatFigure12
20

| Thank you | for | playing | my game! |     |     |     |     |
| --------- | --- | ------- | -------- | --- | --- | --- | --- |
In this game you will be learning about an alien planet. This planet is called Zorb.
| On Zorb, | there | are these | special | blocks | that look | like this: |     |
| -------- | ----- | --------- | ------- | ------ | --------- | ---------- | --- |
{Figure 9}
These special blocks may look the same, but there are many different kinds of
special blocks on the planet Zorb. They all have different names, and they all
work differently.
Sometimes, when the blocks are set up in certain ways, stars will shoot out of them!
Every kind of special block has a different rule for making stars shoot out of them.
Your job is to figure out each rule for how to make stars come out of all of the
| different | kinds | of special | blocks! |     |     |     |     |
| --------- | ----- | ---------- | ------- | --- | --- | --- | --- |
{Figure 10}
So there are a lot of things that might make stars come out of certain special
blocks!
You might get stars from blocks of different numbers, from blocks of different
colors, from blocks of different sizes, from blocks facing different directions, and
more!
We found out that there are 2 more kinds of special blocks on Zorb! Let’s call them
’Bemmies’ and ’Yoks’. Again, you do not have to memorize the names -- we just want
| to emphasize | that | different |     | kinds of blocks | work | under different | rules |
| ------------ | ---- | --------- | --- | --------------- | ---- | --------------- | ----- |
But we don’t know the rule for setting up each kind of special blocks so stars will
come out of them. Your job is to figure out the two different rules for how to set
| up each | different | kind | of special | blocks | so stars | come out! |     |
| ------- | --------- | ---- | ---------- | ------ | -------- | --------- | --- |
Now we’re going to watch a video. This video is going to show you how you can move
| the special | blocks        | around    | yourself!  |               |     |     |     |
| ----------- | ------------- | --------- | ---------- | ------------- | --- | --- | --- |
| You must    | watch         | the video | to         | continue.     |     |     |     |
| So, in      | the interface |           | you can:   |               |     |     |     |
| Press       | buttons       | at        | the bottom | to add blocks |     |     |     |
Move the blocks around by picking them up with the mouse (left clicking and
holding)
| Turn | them | using the | "Z" | (counterclockwise) |     | and "X" (clockwise) | keys |
| ---- | ---- | --------- | --- | ------------------ | --- | ------------------- | ---- |
Right click on them to remove them (command + click if you are using mac
trackpad)
When you’re done moving the special blocks, you’re going to test them to see if
stars will come out of them. If you set them up in the right way according to the
rule, you’ll see a bunch of stars appear! Otherwise, nothing will happen.
Figure12: (Part1)Instructionsforparticipants. Pleasefindinstructionfigure1and2atFigures10
and11
21

After you move the special blocks around and test them, you’re going to see if you
can pick out which pictures of the blocks you think will shoot out stars. This video
| will show | you | how to | do that: |     |     |     |
| --------- | --- | ------ | -------- | --- | --- | --- |
{demo video}
In the video you can see that this participant thinks that four of the pictures
show bemmies that stars will come out of (the ones marked in grey). The right answer
| could be | anywhere | between | one | and seven | of the pictures. |     |
| -------- | -------- | ------- | --- | --------- | ---------------- | --- |
Adults: You will earn a bonus of $1.25 for each of the pictures in the main task
where you guess correctly whether it will shoot out stars (demo task performance
does not count). That means, if you get all eight pictures correct in the main task,
| you will | earn  | a bonus   | of $10!      |     |     |     |
| -------- | ----- | --------- | ------------ | --- | --- | --- |
| You must | watch | the video | to continue. |     |     |     |
{demo video}
Finally, you may guess the rule for how this kind of special blocks works.
For example, if it looks like stars only shoot out of the blocks if all of them are
green, you would write something like: "all the blocks have to be green"!
Warning: Your responses will be checked by a human before HIT approval. Nonsensical
or copy-pasted answers will lead to your HIT being rejected. If you truly have no
| ideas about  | a        | rule, please | just | write "I | do not know". |     |
| ------------ | -------- | ------------ | ---- | -------- | ------------- | --- |
| Instructions | Summary: |              |      |          |               |     |
You will look at 2 different kinds of special blocks (including one demo task
for learning the game) that will shoot out stars if they are set up in certain ways.
| You | must figure | out | the rule | for how | each kind of special | blocks works. |
| --- | ----------- | --- | -------- | ------- | -------------------- | ------------- |
You will set up the special blocks and test them to see if stars will shoot out
| of them | seven | times for | each | type. |     |     |
| ------- | ----- | --------- | ---- | ----- | --- | --- |
Your goal is to figure out which out of 8 new pictures of each kind of special
blocks will shoot out stars ($1.25 bonus for each correct in the main task)...
...and to write down your best guess of the rule for that kind of special block!
|     |     |     | Figure13: | (Part2)Instructionsforparticipants. |     |     |
| --- | --- | --- | --------- | ----------------------------------- | --- | --- |
22

A.10 Prompts
ThepromptsusedinallofourexperimentscanbefoundinTables7to12.
ForZendo,weengineerthepromptsforinitialimportancesamplerq(h|x,y)foronlineinferenceso
thattheyonlyoutputsimplerules(seeTable7);thisapproachhelpstheproposeroutputhypotheses
withhigherpriors,sinceourpriorisdefinedbythenumberofwordsintherule. Wecannotapply
thistricktobatchinferencebecause,unlikeonlineinference,itdoesnotevolvesimplerrulesinto
morecomplexones. Additionally,wealsodesigntheimportancesamplerpromptstoavoidproposing
negativerules(‘thereisno...’) (seeTable7). Wefoundthatthisleadstoamorehuman-likebehavior
andalsobetterperformance.
A.11 Supplementalresults
SeeTable6andfigs.14and15
23

|                |              |         |                               | Method                     |     | LogL     |                                    |     |     |
| -------------- | ------------ | ------- | ----------------------------- | -------------------------- | --- | -------- | ---------------------------------- | --- | --- |
|                |              |         |                               | [13]’sbestmodel            |     | 3085     |                                    |     |     |
|                |              |         |                               | Batch,Fuzzy                |     | 3352.93  |                                    |     |     |
|                |              |         |                               | Online,Fuzzy               |     | 2988.77  |                                    |     |     |
|                |              |         |                               | Batch,Hard                 |     | 5842.00  |                                    |     |     |
|                |              |         | Batchw/Refinement,Hard        |                            |     | 6999.52  |                                    |     |     |
|                |              |         |                               | Online,Hard                |     | 10419.86 |                                    |     |     |
|                |              | Table6: | BICscoresofmodelsonhumandata. |                            |     |          |                                    |     |     |
|                | LLM vs Human |         |                               | Batch, Hard Model vs Human |     |          | Batch, Refine, Hard Model vs Human |     |     |
| 1.0            |              |         |                               | 1.0                        |     |          | 1.0                                |     |     |
| R² = 0.13      |              |         |                               | R² = 0.00                  |     |          | R² = 0.00                          |     |     |
| 0.8            |              |         |                               | 0.8                        |     |          | 0.8                                |     |     |
| ycaruccA namuH |              |         | ycaruccA namuH                |                            |     |          | ycaruccA namuH                     |     |     |
| 0.6            |              |         |                               | 0.6                        |     |          | 0.6                                |     |     |
| 0.4            |              |         |                               | 0.4                        |     |          | 0.4                                |     |     |
| 0.2            |              |         |                               | 0.2                        |     |          | 0.2                                |     |     |
| 0.0            |              |         |                               | 0.0                        |     |          | 0.0                                |     |     |
0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0
Average Model Predicted Probabilty Average Model Predicted Probabilty Average Model Predicted Probabilty
Online, Hard Model vs Human Batch, Fuzzy Model vs Human Online, Fuzzy Model vs Human
| 1.0            |         |     |                | 1.0       |     |     |                    |             |             |
| -------------- | ------- | --- | -------------- | --------- | --- | --- | ------------------ | ----------- | ----------- |
| R² = 0.08      |         |     |                | R² = 0.01 |     |     | 1.0 R² = 0.35      |             |             |
| 0.8            |         |     |                | 0.8       |     |     |                    |             |             |
| ycaruccA namuH |         |     | ycaruccA namuH |           |     |     | ycaruccA namuH 0.8 |             |             |
| 0.6            |         |     |                | 0.6       |     |     | 0.6                |             |             |
| 0.4            |         |     |                | 0.4       |     |     | 0.4                |             |             |
| 0.2            |         |     |                | 0.2       |     |     | 0.2                |             |             |
| 0.0            |         |     |                | 0.0       |     |     | 0.0                |             |             |
| 0.2            | 0.4 0.6 | 0.8 | 1.0            | 0.4       | 0.6 | 0.8 |                    | 0.4 0.5 0.6 | 0.7 0.8 0.9 |
Average Model Predicted Probabilty Average Model Predicted Probabilty Average Model Predicted Probabilty
Figure14: Comparinghumanandmodelpredictiononeachtestsceneafter7roundsofexperimenta-
tion. Eachpointisapredictiononatestscene.
LLM Active Learning vs Human Random Active Learning vs Human Info Gain Active Learning vs Human
| 0.9       |     |     |     | 0.9       |     |     | 0.9       |     |     |
| --------- | --- | --- | --- | --------- | --- | --- | --------- | --- | --- |
| R² = 0.08 |     |     |     | R² = 0.30 |     |     | R² = 0.57 |     |     |
0.8
| 0.8            |     |     |                |     |     |     | 0.8            |     |     |
| -------------- | --- | --- | -------------- | --- | --- | --- | -------------- | --- | --- |
| ycaruccA namuH |     |     | ycaruccA namuH |     |     |     | ycaruccA namuH |     |     |
0.7
| 0.7 |     |     |     |     |     |     | 0.7 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.6 |     |     |     | 0.6 |     |     | 0.6 |     |     |
0.5
| 0.5 |     |     |     |     |     |     | 0.5 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.4
| 0.4 |             |         |     |         |     |     | 0.4 |             |     |
| --- | ----------- | ------- | --- | ------- | --- | --- | --- | ----------- | --- |
| 0.3 | 0.4 0.5 0.6 | 0.7 0.8 |     | 0.4 0.5 | 0.6 | 0.7 | 0.8 | 0.5 0.6 0.7 | 0.8 |
Average Model Predicted Probabilty Average Model Predicted Probabilty Average Model Predicted Probabilty
Figure15: Humanvsonline,fuzzymodelaccuracybinnedby4rule-following(RF)and4notrule-
following(NotRF)testscenes. Thisfigureshowsonline,fuzzymodelwiththreedifferentactive
| learningmethods: | LLM,Random,andInfoGain |     |     |     |     |     |     |     |     |
| ---------------- | ---------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
24

| Method | PromptsforZendo |           |     |           | PromptsforActiveACRE |     |     |     |
| ------ | --------------- | --------- | --- | --------- | -------------------- | --- | --- | --- |
|        | Given the       | following |     |           |                      |     |     |     |
|        | structures      | described |     | with      |                      |     |     |     |
|        | {att_summary}   |           | of  | blocks in |                      |     |     |     |
the structures:
|                | {text_c}       |                |                |          | A group        | of objects |          | may      |
| -------------- | -------------- | -------------- | -------------- | -------- | -------------- | ---------- | -------- | -------- |
|                | Please         | list           | {num}          | possible | make the       | "blicket   |          | machine" |
|                | rules about    |                | the attributes |          | have lights    |            | turned   | on       |
|                | in a structure |                | that           |          | or off         | depending  | on       | the      |
|                | differentiate  |                | the            | good     | objects        | in it.     | We       | seek     |
|                | structures     | from           | the            | bad      | to figure      | out        | the      | rule     |
|                | structures.    |                |                |          | underlying     | this.      | Consider |          |
| BatchInference | Keep in        | mind           | that           |          | the following: |            |          |          |
|                | 1. All         | bad structures |                | must     |                |            |          |          |
|                | violate        | the            | rules.         |          | {text_c}       |            |          |          |
|                | 2. Orders      | of             | blocks         | in a     |                |            |          |          |
|                | structure      | do             | NOT            | matter.  | Please         | state      | {num}    |          |
|                | 3. Do NOT      | propose        |                |          | possible       | rules      | what     | makes    |
|                | "negative      | rules"         |                | such as  | the light      | turned     | on.      | State    |
|                | "there         | is no          | green          | block".  | them in        | a listed   | number.  |          |
|                | 4. The         | rules          | are            | short,   | Do not         | explain.   |          |          |
|                | concise,       | single         | sentences.     |          |                |            |          |          |
|                | Please         | number         | them           | from     |                |            |          |          |
|                | 1-{num}        | and            | do not         | say      |                |            |          |          |
|                | anything       | else           |                |          |                |            |          |          |
|                | Please         | list           | {num}          | possible |                |            |          |          |
|                | rules about    |                | the {att}.     |          |                |            |          |          |
|                |                |                |                |          | A group        | of objects |          | may      |
|                | Example        | 1:             |                |          | make the       | "blicket   |          | machine" |
|                | Structure:     | blue,          |                | blue     | have lights    |            | turned   | on       |
|                | Simple         | rules          | (Orders        | do       | or off         | depending  | on       | the      |
|                | NOT matter):   |                |                |          | objects        | in it.     | We       | seek     |
|                | 1. There       | is             | a blue         | block    | to figure      | out        | the      | rule     |
|                | 2. All         | blocks         | are            | blue     | underlying     | this.      | Consider |          |
|                | Do NOT         | propose        | "negative      |          | the following: |            |          |          |
OnlineInference
|     | rules"      | such  | as "there |        |           |          |         |       |
| --- | ----------- | ----- | --------- | ------ | --------- | -------- | ------- | ----- |
|     | is no green |       | block".   | Do     | {text_c}  |          |         |       |
|     | NOT propose |       | rules     | with   |           |          |         |       |
|     | quantifier  | such  | as        | "there | Please    | state    | {num}   |       |
|     | are two     | blue  | blocks"   |        | possible  | rules    | what    | makes |
|     |             |       |           |        | the light | turned   | on.     | State |
|     | Task 1:     |       |           |        | them in   | a listed | number. |       |
|     | {x}         |       |           |        | Do not    | explain. |         |       |
|     | Simple      | rules | (Orders   | do     |           |          |         |       |
NOT matter):
| Table7: | Promptsusedfortheimportancesamplerq(h|x |     |     |     | ,y  | )ofallmethods |     |     |
| ------- | --------------------------------------- | --- | --- | --- | --- | ------------- | --- | --- |
|         |                                         |     |     |     | 1   | 1             |     |     |
25

| PromptsforZendo |     |     |     |     |     | PromptsforActiveACRE |          |     |           |     |
| --------------- | --- | --- | --- | --- | --- | -------------------- | -------- | --- | --------- | --- |
|                 |     |     |     |     |     | An object            | contains | the | following |     |
attributes:
|     |     |     |     |     |     | color (gray/red/blue/green/\ |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---------------------------- | --- | --- | --- | --- |
brown/cyan/purple/yellow)
| A structure | has         | one     | or more | blocks. |     | material                    | (metal/rubber) |                |      |       |
| ----------- | ----------- | ------- | ------- | ------- | --- | --------------------------- | -------------- | -------------- | ---- | ----- |
| Each block  | should      | contain |         | the     |     | shape(cube/sphere/cylinder) |                |                |      |       |
| following   | attributes: |         |         |         |     |                             |                |                |      |       |
| {att_par}   |             |         |         |         |     | Example                     | of rule        | modifications: |      |       |
|             |             |         |         |         |     | Additional                  | conjunction:   |                | ’The | light |
Example of rule modifications: turns on when there is a cylinder
Quantifier change: ’There must be a present’ -> ’The light turns on
green block’ -> ’There are two green when there is a cylinder and a cube
| blocks’ |     |     |     |     |     | present’ |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
Additional attribute: ’There must be Additional disjunction: ’The light
a green block’ -> ’There must be a turns on when there is a cylinder
| green block | that | is  | upright’ |     |     | present’ | -> ’The | light | turns | on  |
| ----------- | ---- | --- | -------- | --- | --- | -------- | ------- | ----- | ----- | --- |
Attribute change: ’There must be a when there is a cylinder or a cube
| green block’ |     | -> ’There | must | be  | a blue | present’   |            |     |      |       |
| ------------ | --- | --------- | ---- | --- | ------ | ---------- | ---------- | --- | ---- | ----- |
| block’       |     |           |      |     |        | Additional | attribute: |     | ’The | light |
These modifications are "local": only turns on when there is a cylinder
one attribute/quantifier is changed present’ -> ’The light turns on when
or added for each modification. there is a blue cylinder present’
|     |     |     |     |     |     | These modifications |     |     | are "local": | only |
| --- | --- | --- | --- | --- | --- | ------------------- | --- | --- | ------------ | ---- |
Please modify the rule ’{h}’. one disjunction/conjunction/attribute
Generate {num} rules for each type is changed or added for each
| of modification |            | (Quantifier |           | change, |     | modification. |            |      |        |     |
| --------------- | ---------- | ----------- | --------- | ------- | --- | ------------- | ---------- | ---- | ------ | --- |
| Additional      | attribute, |             | Attribute |         |     |               |            |      |        |     |
| change)         | so that    | the         | following |         |     | Please        | modify the | rule | ’{h}’. |     |
structure is {text_y} a good Generate {num} rules for each type of
| structure: |     |     |     |     |     | modification | (Additional  |     | conjunction, |     |
| ---------- | --- | --- | --- | --- | --- | ------------ | ------------ | --- | ------------ | --- |
| {x}        |     |     |     |     |     | Additional   | disjunction, |     | Additional   |     |
Note that the number of the blocks do attribute) so that the light does
| not matter. |        |            |     |      |     | {text_y} | turn on      | when | the following |     |
| ----------- | ------ | ---------- | --- | ---- | --- | -------- | ------------ | ---- | ------------- | --- |
|             |        |            |     |      |     | objects  | are present: |      |               |     |
| Make the    | format | a numbered |     | list |     | {x}      |              |      |               |     |
(1., 2., ..., 15.) Remember that Note that the number of the blocks do
| the new      | rules | should   | be   | a "local" |     | not matter. |     |     |     |     |
| ------------ | ----- | -------- | ---- | --------- | --- | ----------- | --- | --- | --- | --- |
| modification |       | from the | rule | ’{h}’.    | Do  |             |     |     |     |     |
not use attribute values that are Make the format a numbered list
not mentioned earlier. Do not say (1., 2., ..., 15.) Remember that
anything other than the modified the new rules should be a "local"
| rules. |     |     |     |     |     | modification  | from      | the    | rule         | ’{h}’. Do |
| ------ | --- | --- | --- | --- | --- | ------------- | --------- | ------ | ------------ | --------- |
|        |     |     |     |     |     | not use       | attribute | values | that         | are       |
|        |     |     |     |     |     | not mentioned | earlier.  |        | Do not       | say       |
|        |     |     |     |     |     | anything      | other     | than   | the modified |           |
rules.
|         | Promptsusedfortheforwardkernelq(h′|H |     |     |     |     | ,x    | ,y )ofonlineinferencemethods |     |     |     |
| ------- | ------------------------------------ | --- | --- | --- | --- | ----- | ---------------------------- | --- | --- | --- |
| Table8: |                                      |     |     |     |     | t 1:t | 1:t                          |     |     |     |
26

| PromptsforZendo |     |     |     | PromptsforActiveACRE |             |        |      |     |
| --------------- | --- | --- | --- | -------------------- | ----------- | ------ | ---- | --- |
|                 |     |     |     | Given the            | rule ’{h}’, | please | give | one |
Given the rule ’{h}’, please give one group of objects that makes the light
structure that conforms with the rule turned on and another that makes the
| and another           | structure   | that    | violates     | light turned   | off          |        |         |     |
| --------------------- | ----------- | ------- | ------------ | -------------- | ------------ | ------ | ------- | --- |
| with the              | rule.       |         |              |                |              |        |         |     |
|                       |             |         |              | The list       | of available | of     | objects | are |
| A structure           | has one     | of      | more blocks. | {all_objects}. |              |        |         |     |
| Each block            | should      | contain | the          |                |              |        |         |     |
| following             | attributes: |         |              | The format     | of your      | answer | should  | as  |
| {spec}{stacking_note} |             |         |              | follows:       |              |        |         |     |
The format of each structure should light on group of objects: obj_1,
| be as follows:  |           |           |           | obj_2,      | ...        |          |        |     |
| --------------- | --------- | --------- | --------- | ----------- | ---------- | -------- | ------ | --- |
| (conforms       | with the  | rule)     | Structure | 1:          |            |          |        |     |
| {example_block} |           |           |           | light off   | group of   | objects: | obj_1, |     |
|                 |           |           |           | obj_2,      | ...        |          |        |     |
| (violates       | the rule) | Structure | 2:        |             |            |          |        |     |
| {example_block} |           |           |           | All objects | in a group | must     | be     |     |
|                 |           |           |           | unique.     | Do not say | anything | else.  |     |
Table9: Promptsusedforexperimentproposers.
27

| PromptsforZendo |            |         |                  |      | PromptsforActiveACRE |            |            |            |         |         |     |
| --------------- | ---------- | ------- | ---------------- | ---- | -------------------- | ---------- | ---------- | ---------- | ------- | ------- | --- |
| Please          | synthesize | a       | python program   |      |                      |            |            |            |         |         |     |
| that implements |            | the     | rule ’{h}’       |      |                      |            |            |            |         |         |     |
|                 |            |         |                  |      | Please               | synthesize |            | a python   | program |         |     |
|                 |            |         |                  |      | that implements      |            | the        | rule       | ’{h}’   |         |     |
| The program     |            | should  | takes in         | a    |                      |            |            |            |         |         |     |
| ZendoStructure  |            | which   | represents       | a    |                      |            |            |            |         |         |     |
|                 |            |         |                  |      | The program          |            | should     | takes      | in      | a       |     |
| structure       | and        | returns | True if          | it’s | a                    |            |            |            |         |         |     |
|                 |            |         |                  |      | ACREGroup            | which      | represents |            | a       | group   |     |
| good structure  |            | and     | False otherwise. |      |                      |            |            |            |         |         |     |
|                 |            |         |                  |      | of objects           | and        | returns    |            | True    | if it’s | a   |
|                 |            |         |                  |      | good group           | and        | False      | otherwise. |         |         |     |
| The docstrings  |            | for     | the classes      | are  | as                   |            |            |            |         |         |     |
follow:
|     |     |     |     |     | The docstrings |     | for | the | classes | are | as  |
| --- | --- | --- | --- | --- | -------------- | --- | --- | --- | ------- | --- | --- |
follow:
class ZendoStructure:
| :param | blocks: |     | list of ZendoBlock |     |     |     |     |     |     |     |     |
| ------ | ------- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- |
class ACREGroup:
|     |     |     |     |     | :param | objs: | list | of  | ACREObject |     |     |
| --- | --- | --- | --- | --- | ------ | ----- | ---- | --- | ---------- | --- | --- |
class ZendoBlock:
| :param | color: | str |     |     |     |     |     |     |     |     |     |
| ------ | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
class ACREObject:
(blue/red/green)
|        |       |     |     |     | :param       | color: |        | str (gray, |         | red, |     |
| ------ | ----- | --- | --- | --- | ------------ | ------ | ------ | ---------- | ------- | ---- | --- |
| :param | size: | str |     |     |              |        |        |            |         |      |     |
|        |       |     |     |     | blue, green, |        | brown, | cyan,      | purple, |      |     |
(small/medium/large)
yellow)
| :param | orientation: |     | str |     |        |           |     |     |         |     |     |
| ------ | ------------ | --- | --- | --- | ------ | --------- | --- | --- | ------- | --- | --- |
|        |              |     |     |     | :param | material: |     | str | (metal, |     |     |
(upright/left/right/strange)
rubber)
{groundedness_param_msg}
|        |           |     |         |     | :param | shape: |     | str (cube, |     | sphere, |     |
| ------ | --------- | --- | ------- | --- | ------ | ------ | --- | ---------- | --- | ------- | --- |
| :param | touching: |     | list of | int |        |        |     |            |     |         |     |
cylinder)
| (index              | starts | at 1)   |                 |     |                 |        |            |                 |     |      |     |
| ------------------- | ------ | ------- | --------------- | --- | --------------- | ------ | ---------- | --------------- | --- | ---- | --- |
|                     |        |         |                 |     | The signature   |        | for        | the synthesized |     |      |     |
| The signature       |        | for the | synthesized     |     |                 |        |            |                 |     |      |     |
|                     |        |         |                 |     | program         | should | be         |                 |     |      |     |
| program             | should | be      |                 |     |                 |        |            |                 |     |      |     |
|                     |        |         |                 |     | def rule(group: |        | ACREGroup) |                 | ->  | bool |     |
| def rule(structure: |        |         | ZendoStructure) |     |                 |        |            |                 |     |      |     |
-> bool
|             |     |            |                                               |     | Only output |     | the ’rule’ |       | function. |     | Do  |
| ----------- | --- | ---------- | --------------------------------------------- | --- | ----------- | --- | ---------- | ----- | --------- | --- | --- |
|             |     |            |                                               |     | not include |     | anything   | else. |           |     |     |
| Only output |     | the ’rule’ | function.                                     | Do  |             |     |            |       |           |     |     |
| not include |     | anything   | else.                                         |     |             |     |            |       |           |     |     |
|             |     | Table10:   | Promptsusedtotranslatenaturallanguagehtocode. |     |             |     |            |       |           |     |     |
28

| PromptsforZendo |             |         |      |         | PromptsforActiveACRE |              |           |
| --------------- | ----------- | ------- | ---- | ------- | -------------------- | ------------ | --------- |
| A structure     | has         | one or  | more | blocks. |                      |              |           |
| Each block      | should      | contain | the  |         |                      |              |           |
| following       | attributes: |         |      |         |                      |              |           |
| {att_par}       |             |         |      |         | An object            | contains the | following |
attributes:
Consider the following rule: ’{h}’ color (gray/red/blue/green/\
brown/cyan/purple/yellow)
| Given a | structure, | the | output | is yes | material | (metal/rubber) |     |
| ------- | ---------- | --- | ------ | ------ | -------- | -------------- | --- |
if it follows the rule (or is a good shape(cube/sphere/cylinder)
| structure) | and no     | if  | it does | not (or |          |               |             |
| ---------- | ---------- | --- | ------- | ------- | -------- | ------------- | ----------- |
| is a bad   | structure) |     |         |         | Consider | the following | rule: ’{h}’ |
The given rule gives incorrect output The given rule gives incorrect output
for the following structures: for the following groups of objects:
| {feedback} |     |     |     |     | {feedback} |     |     |
| ---------- | --- | --- | --- | --- | ---------- | --- | --- |
Based on the given rule, generate Based on the given rule, generate
{num} new refined rules that fix the {num} new refined rules that fix the
outputs for all mentioned structures. outputs for all mentioned structures.
The new rules may involve any of the Please number them from 1-{num} and
| mentioned    | attributes                                                   |      | (color,    | size, | do not | say anything | else |
| ------------ | ------------------------------------------------------------ | ---- | ---------- | ----- | ------ | ------------ | ---- |
| orientation, | grounded,                                                    |      | touching). |       |        |              |      |
| Please       | number them                                                  | from | 1-{num}    | and   |        |              |      |
| do not       | say anything                                                 | else |            |       |        |              |      |
| Table11:     | Promptsusedtoperformrefinementinbatchinferencewithrefinement |      |            |       |        |              |      |
29

|     | PromptsforZendo |           |            |         | PromptsforActiveACRE |      |         |            |          |     |
| --- | --------------- | --------- | ---------- | ------- | -------------------- | ---- | ------- | ---------- | -------- | --- |
|     |                 |           |            |         | You                  | are  | playing | an         |          |     |
|     |                 |           |            |         | inductive            |      | game    | with       | me.      |     |
|     |                 |           |            |         | I’ll                 | be   | the     | moderator, |          | and |
|     | You are         | playing   | an         |         |                      |      |         |            |          |     |
|     |                 |           |            |         | your                 | task | is      | to figure  |          |     |
|     | inductive       | game      | with       | me.     |                      |      |         |            |          |     |
|     |                 |           |            |         | out                  | the  | secret  | rule       | that     | I   |
|     | I’ll be         | the       | moderator, | and     |                      |      |         |            |          |     |
|     |                 |           |            |         | know                 | by   | coming  | up         | with     | a   |
|     | your task       | is        | to figure  |         |                      |      |         |            |          |     |
|     |                 |           |            |         | group                | of   | blocks  | to         | ask      | me  |
|     | out the         | secret    | rule       | that    |                      |      |         |            |          |     |
|     |                 |           |            |         | whether              |      | the     | group      | conforms |     |
|     | I know          | by coming |            | up with |                      |      |         |            |          |     |
|     |                 |           |            |         | with                 | the  | secret  | rule       | or       |     |
|     | a structure     |           | of blocks  | to      |                      |      |         |            |          |     |
not.
|     | ask me   | whether | it   | conforms |     |        |          |     |     |     |
| --- | -------- | ------- | ---- | -------- | --- | ------ | -------- | --- | --- | --- |
|     | with the | secret  | rule | or       |     |        |          |     |     |     |
|     |          |         |      |          | An  | object | contains |     | the |     |
not.
|     |     |     |     |     | following |     | attributes: |     |     |     |
| --- | --- | --- | --- | --- | --------- | --- | ----------- | --- | --- | --- |
color
|     | The structure |     | has | one |     |     |     |     |     |     |
| --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(gray/red/blue/green/\
| Initialprompt | of more | blocks. | Each |     |     |     |     |     |     |     |
| ------------- | ------- | ------- | ---- | --- | --- | --- | --- | --- | --- | --- |
brown/cyan/purple/yellow)
|     | block should |             | contain | the |          |     |                |     |     |     |
| --- | ------------ | ----------- | ------- | --- | -------- | --- | -------------- | --- | --- | --- |
|     |              |             |         |     | material |     | (metal/rubber) |     |     |     |
|     | following    | attributes: |         |     |          |     |                |     |     |     |
shape(cube/sphere/cylinder)
{att_par}
|     |              |     |           |       | The      | list | of   | available      |      | of  |
| --- | ------------ | --- | --------- | ----- | -------- | ---- | ---- | -------------- | ---- | --- |
|     |              |     |           |       | objects  |      | are  | {all_objects}. |      |     |
|     | To give      | you | a start,  | I’ll  |          |      |      |                |      |     |
|     | describe     | one | structure |       |          |      |      |                |      |     |
|     |              |     |           |       | To       | give | you  | a start,       | I’ll |     |
|     | that follows |     | the       | rule: |          |      |      |                |      |     |
|     |              |     |           |       | describe |      | one  | group          | of   |     |
|     |              |     |           |       | objects  |      | that | follows        | the  |     |
{text_c}
rule:
|     | Give a | very | short | summary |     |     |     |     |     |     |
| --- | ------ | ---- | ----- | ------- | --- | --- | --- | --- | --- | --- |
{text_c}
|     | on what     | you       | currently  |          |         |         |           |            |         |     |
| --- | ----------- | --------- | ---------- | -------- | ------- | ------- | --------- | ---------- | ------- | --- |
|     | think the   | secret    |            | rule is. |         |         |           |            |         |     |
|     |             |           |            |          | Give    | a       | very      | short      | summary |     |
|     |             |           |            |          | on      | what    | you       | currently  |         |     |
|     |             |           |            |          | think   | the     | secret    |            | rule    | is. |
|     | The verdict |           | on whether | the      | The     | verdict |           | on whether |         | the |
|     | queried     | structure |            | follows  | queried |         | structure |            | follows |     |
|     | the rule    | is        | {verdict}. |          | the     | rule    | is        | {verdict}. |         |     |
Follow-upprompt
|     | Give a    | very      | short     | summary  | Give    | a    | very      | short     | summary |     |
| --- | --------- | --------- | --------- | -------- | ------- | ---- | --------- | --------- | ------- | --- |
|     | on what   | you       | currently |          | on      | what | you       | currently |         |     |
|     | think the | secret    |           | rule is. | think   | the  | secret    |           | rule    | is. |
|     | Give one  | structure |           | you      | Give    | one  | structure |           | you     |     |
|     | want to   | test      | whether   | it       | want    | to   | test      | whether   | it      |     |
|     | follows   | the       | secret    | rule     | follows |      | the       | secret    | rule    |     |
Activelearningprompt
|     | or not.    | Do          | not include |      | or         | not.     | Do      | not include |        |     |
| --- | ---------- | ----------- | ----------- | ---- | ---------- | -------- | ------- | ----------- | ------ | --- |
|     | anything   | other       | than        | the  | anything   |          | other   | than        | the    |     |
|     | structure. |             |             |      | structure. |          |         |             |        |     |
|     | Now, do    | you         | think       | this | Now,       | do       | you     | think       | this   |     |
|     | structure  | follow      |             | the  | group      | of       | objects |             | follow |     |
|     | rule?\n:   | {x}\nAnswer |             | only | the        | rule?\n: |         | {x}\nAnswer |        |     |
|     | yes or     | no. Give    | your        | best | only       | yes      | or      | no. Give    | your   |     |
Predictionprompt
|     | guess even | if  | you   | are      | best       | guess | even | if     | you      | are |
| --- | ---------- | --- | ----- | -------- | ---------- | ----- | ---- | ------ | -------- | --- |
|     | uncertain. | Do  | not   | explain. | uncertain. |       | Do   | not    | explain. |     |
|     | Just say   | yes | or no |          | Just       | say   | yes  | or no’ |          |     |
Table12: Promptsusedforvanilla,directLLMmethod
30

NeurIPSPaperChecklist
1. Claims
Question: Dothemainclaimsmadeintheabstractandintroductionaccuratelyreflectthe
paper’scontributionsandscope?
Answer: [Yes]
Justification: Theclaimswemadeinabstractandintroductionaccuratelyreflectthepaper’s
contributionsandscope.
Guidelines:
• The answer NA means that the abstract and introduction do not include the claims
madeinthepaper.
• Theabstractand/orintroductionshouldclearlystatetheclaimsmade,includingthe
contributionsmadeinthepaperandimportantassumptionsandlimitations. ANoor
NAanswertothisquestionwillnotbeperceivedwellbythereviewers.
• Theclaimsmadeshouldmatchtheoreticalandexperimentalresults,andreflecthow
muchtheresultscanbeexpectedtogeneralizetoothersettings.
• Itisfinetoincludeaspirationalgoalsasmotivationaslongasitisclearthatthesegoals
arenotattainedbythepaper.
2. Limitations
Question: Doesthepaperdiscussthelimitationsoftheworkperformedbytheauthors?
Answer: [Yes]
Justification: Thelastsectiondiscusseslimitations.
Guidelines:
• TheanswerNAmeansthatthepaperhasnolimitationwhiletheanswerNomeansthat
thepaperhaslimitations,butthosearenotdiscussedinthepaper.
• Theauthorsareencouragedtocreateaseparate"Limitations"sectionintheirpaper.
• Thepapershouldpointoutanystrongassumptionsandhowrobusttheresultsareto
violationsoftheseassumptions(e.g.,independenceassumptions,noiselesssettings,
modelwell-specification,asymptoticapproximationsonlyholdinglocally).Theauthors
shouldreflectonhowtheseassumptionsmightbeviolatedinpracticeandwhatthe
implicationswouldbe.
• Theauthorsshouldreflectonthescopeoftheclaimsmade,e.g.,iftheapproachwas
onlytestedonafewdatasetsorwithafewruns. Ingeneral,empiricalresultsoften
dependonimplicitassumptions,whichshouldbearticulated.
• Theauthorsshouldreflectonthefactorsthatinfluencetheperformanceoftheapproach.
Forexample,afacialrecognitionalgorithmmayperformpoorlywhenimageresolution
isloworimagesaretakeninlowlighting. Oraspeech-to-textsystemmightnotbe
usedreliablytoprovideclosedcaptionsforonlinelecturesbecauseitfailstohandle
technicaljargon.
• Theauthorsshoulddiscussthecomputationalefficiencyoftheproposedalgorithms
andhowtheyscalewithdatasetsize.
• If applicable, the authors should discuss possible limitations of their approach to
addressproblemsofprivacyandfairness.
• Whiletheauthorsmightfearthatcompletehonestyaboutlimitationsmightbeusedby
reviewersasgroundsforrejection,aworseoutcomemightbethatreviewersdiscover
limitationsthataren’tacknowledgedinthepaper. Theauthorsshouldusetheirbest
judgmentandrecognizethatindividualactionsinfavoroftransparencyplayanimpor-
tantroleindevelopingnormsthatpreservetheintegrityofthecommunity. Reviewers
willbespecificallyinstructedtonotpenalizehonestyconcerninglimitations.
3. TheoryAssumptionsandProofs
Question: Foreachtheoreticalresult,doesthepaperprovidethefullsetofassumptionsand
acomplete(andcorrect)proof?
Answer: [Yes]
31

Justification: Weprovidetheformalproofofourpropositionintheappendix.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotincludetheoreticalresults.
• Allthetheorems, formulas, andproofsinthepapershouldbenumberedandcross-
referenced.
• Allassumptionsshouldbeclearlystatedorreferencedinthestatementofanytheorems.
• Theproofscaneitherappearinthemainpaperorthesupplementalmaterial, butif
theyappearinthesupplementalmaterial,theauthorsareencouragedtoprovideashort
proofsketchtoprovideintuition.
• Inversely,anyinformalproofprovidedinthecoreofthepapershouldbecomplemented
byformalproofsprovidedinappendixorsupplementalmaterial.
• TheoremsandLemmasthattheproofreliesuponshouldbeproperlyreferenced.
4. ExperimentalResultReproducibility
Question: Doesthepaperfullydisclosealltheinformationneededtoreproducethemainex-
perimentalresultsofthepapertotheextentthatitaffectsthemainclaimsand/orconclusions
ofthepaper(regardlessofwhetherthecodeanddataareprovidedornot)?
Answer: [Yes]
Justification: Wehavefullydescribedthealgorithmsusedinthepaper,withdetailsincluded
intheappendix.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotincludeexperiments.
• Ifthepaperincludesexperiments,aNoanswertothisquestionwillnotbeperceived
well by the reviewers: Making the paper reproducible is important, regardless of
whetherthecodeanddataareprovidedornot.
• Ifthecontributionisadatasetand/ormodel,theauthorsshoulddescribethestepstaken
tomaketheirresultsreproducibleorverifiable.
• Dependingonthecontribution,reproducibilitycanbeaccomplishedinvariousways.
Forexample,ifthecontributionisanovelarchitecture,describingthearchitecturefully
mightsuffice,orifthecontributionisaspecificmodelandempiricalevaluation,itmay
benecessarytoeithermakeitpossibleforotherstoreplicatethemodelwiththesame
dataset,orprovideaccesstothemodel. Ingeneral. releasingcodeanddataisoften
onegoodwaytoaccomplishthis,butreproducibilitycanalsobeprovidedviadetailed
instructionsforhowtoreplicatetheresults,accesstoahostedmodel(e.g.,inthecase
ofalargelanguagemodel),releasingofamodelcheckpoint,orothermeansthatare
appropriatetotheresearchperformed.
• WhileNeurIPSdoesnotrequirereleasingcode,theconferencedoesrequireallsubmis-
sionstoprovidesomereasonableavenueforreproducibility,whichmaydependonthe
natureofthecontribution. Forexample
(a) Ifthecontributionisprimarilyanewalgorithm,thepapershouldmakeitclearhow
toreproducethatalgorithm.
(b) Ifthecontributionisprimarilyanewmodelarchitecture,thepapershoulddescribe
thearchitectureclearlyandfully.
(c) Ifthecontributionisanewmodel(e.g.,alargelanguagemodel),thenthereshould
eitherbeawaytoaccessthismodelforreproducingtheresultsorawaytoreproduce
themodel(e.g.,withanopen-sourcedatasetorinstructionsforhowtoconstruct
thedataset).
(d) We recognize that reproducibility may be tricky in some cases, in which case
authorsarewelcometodescribetheparticularwaytheyprovideforreproducibility.
Inthecaseofclosed-sourcemodels,itmaybethataccesstothemodelislimitedin
someway(e.g.,toregisteredusers),butitshouldbepossibleforotherresearchers
tohavesomepathtoreproducingorverifyingtheresults.
5. Openaccesstodataandcode
Question: Doesthepaperprovideopenaccesstothedataandcode,withsufficientinstruc-
tionstofaithfullyreproducethemainexperimentalresults,asdescribedinsupplemental
material?
32

Answer: [Yes]
Justification: Code and data available at https://github.com/topwasu/
doing-experiments-and-revising-rules/
Guidelines:
• TheanswerNAmeansthatpaperdoesnotincludeexperimentsrequiringcode.
• Please see the NeurIPS code and data submission guidelines (https://nips.cc/
public/guides/CodeSubmissionPolicy)formoredetails.
• Whileweencouragethereleaseofcodeanddata,weunderstandthatthismightnotbe
possible,so“No”isanacceptableanswer. Paperscannotberejectedsimplyfornot
includingcode,unlessthisiscentraltothecontribution(e.g.,foranewopen-source
benchmark).
• Theinstructionsshouldcontaintheexactcommandandenvironmentneededtorunto
reproducetheresults. SeetheNeurIPScodeanddatasubmissionguidelines(https:
//nips.cc/public/guides/CodeSubmissionPolicy)formoredetails.
• Theauthorsshouldprovideinstructionsondataaccessandpreparation,includinghow
toaccesstherawdata,preprocesseddata,intermediatedata,andgenerateddata,etc.
• Theauthorsshouldprovidescriptstoreproduceallexperimentalresultsforthenew
proposedmethodandbaselines. Ifonlyasubsetofexperimentsarereproducible,they
shouldstatewhichonesareomittedfromthescriptandwhy.
• Atsubmissiontime, topreserveanonymity, theauthorsshouldreleaseanonymized
versions(ifapplicable).
• Providingasmuchinformationaspossibleinsupplementalmaterial(appendedtothe
paper)isrecommended,butincludingURLstodataandcodeispermitted.
6. ExperimentalSetting/Details
Question: Doesthepaperspecifyallthetrainingandtestdetails(e.g.,datasplits,hyper-
parameters, how they were chosen, type of optimizer, etc.) necessary to understand the
results?
Answer: [Yes]
Justification: Algorithmdetailsaredescribedintheappendix.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotincludeexperiments.
• Theexperimentalsettingshouldbepresentedinthecoreofthepapertoalevelofdetail
thatisnecessarytoappreciatetheresultsandmakesenseofthem.
• Thefulldetailscanbeprovidedeitherwiththecode,inappendix,orassupplemental
material.
7. ExperimentStatisticalSignificance
Question:Doesthepaperreporterrorbarssuitablyandcorrectlydefinedorotherappropriate
informationaboutthestatisticalsignificanceoftheexperiments?
Answer: [Yes]
Justification: Thepaperreportserrorbars–mostofthemcomputedover5seeds.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotincludeexperiments.
• Theauthorsshouldanswer"Yes"iftheresultsareaccompaniedbyerrorbars,confi-
denceintervals,orstatisticalsignificancetests,atleastfortheexperimentsthatsupport
themainclaimsofthepaper.
• Thefactorsofvariabilitythattheerrorbarsarecapturingshouldbeclearlystated(for
example,train/testsplit,initialization,randomdrawingofsomeparameter,oroverall
runwithgivenexperimentalconditions).
• Themethodforcalculatingtheerrorbarsshouldbeexplained(closedformformula,
calltoalibraryfunction,bootstrap,etc.)
• Theassumptionsmadeshouldbegiven(e.g.,Normallydistributederrors).
33

• Itshouldbeclearwhethertheerrorbaristhestandarddeviationorthestandarderror
ofthemean.
• It is OK to report 1-sigma error bars, but one should state it. The authors should
preferablyreporta2-sigmaerrorbarthanstatethattheyhavea96%CI,ifthehypothesis
ofNormalityoferrorsisnotverified.
• Forasymmetricdistributions,theauthorsshouldbecarefulnottoshowintablesor
figuressymmetricerrorbarsthatwouldyieldresultsthatareoutofrange(e.g. negative
errorrates).
• Iferrorbarsarereportedintablesorplots,Theauthorsshouldexplaininthetexthow
theywerecalculatedandreferencethecorrespondingfiguresortablesinthetext.
8. ExperimentsComputeResources
Question: Foreachexperiment,doesthepaperprovidesufficientinformationonthecom-
puterresources(typeofcomputeworkers,memory,timeofexecution)neededtoreproduce
theexperiments?
Answer: [Yes]
Justification: WehaveprovidedestimatedOpenAIAPIcostforourexperiments.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotincludeexperiments.
• ThepapershouldindicatethetypeofcomputeworkersCPUorGPU,internalcluster,
orcloudprovider,includingrelevantmemoryandstorage.
• Thepapershouldprovidetheamountofcomputerequiredforeachoftheindividual
experimentalrunsaswellasestimatethetotalcompute.
• Thepapershoulddisclosewhetherthefullresearchprojectrequiredmorecompute
thantheexperimentsreportedinthepaper(e.g.,preliminaryorfailedexperimentsthat
didn’tmakeitintothepaper).
9. CodeOfEthics
Question: Doestheresearchconductedinthepaperconform, ineveryrespect, withthe
NeurIPSCodeofEthicshttps://neurips.cc/public/EthicsGuidelines?
Answer: [Yes]
Justification: The research conducted in the paper conforms, in every aspect, with the
NeurIPSCodeofEthics.
Guidelines:
• TheanswerNAmeansthattheauthorshavenotreviewedtheNeurIPSCodeofEthics.
• IftheauthorsanswerNo,theyshouldexplainthespecialcircumstancesthatrequirea
deviationfromtheCodeofEthics.
• Theauthorsshouldmakesuretopreserveanonymity(e.g.,ifthereisaspecialconsid-
erationduetolawsorregulationsintheirjurisdiction).
10. BroaderImpacts
Question: Does the paper discuss both potential positive societal impacts and negative
societalimpactsoftheworkperformed?
Answer: [NA]
Justification: Ourworkisfoundationalresearchandhasnodirectsocietalimpact.
Guidelines:
• TheanswerNAmeansthatthereisnosocietalimpactoftheworkperformed.
• IftheauthorsanswerNAorNo,theyshouldexplainwhytheirworkhasnosocietal
impactorwhythepaperdoesnotaddresssocietalimpact.
• Examplesofnegativesocietalimpactsincludepotentialmaliciousorunintendeduses
(e.g.,disinformation,generatingfakeprofiles,surveillance),fairnessconsiderations
(e.g.,deploymentoftechnologiesthatcouldmakedecisionsthatunfairlyimpactspecific
groups),privacyconsiderations,andsecurityconsiderations.
34

• Theconferenceexpectsthatmanypaperswillbefoundationalresearchandnottied
toparticularapplications,letalonedeployments. However,ifthereisadirectpathto
anynegativeapplications,theauthorsshouldpointitout. Forexample,itislegitimate
topointoutthatanimprovementinthequalityofgenerativemodelscouldbeusedto
generatedeepfakesfordisinformation. Ontheotherhand,itisnotneededtopointout
thatagenericalgorithmforoptimizingneuralnetworkscouldenablepeopletotrain
modelsthatgenerateDeepfakesfaster.
• Theauthorsshouldconsiderpossibleharmsthatcouldarisewhenthetechnologyis
being used as intended and functioning correctly, harms that could arise when the
technologyisbeingusedasintendedbutgivesincorrectresults,andharmsfollowing
from(intentionalorunintentional)misuseofthetechnology.
• Iftherearenegativesocietalimpacts,theauthorscouldalsodiscusspossiblemitigation
strategies (e.g., gated release of models, providing defenses in addition to attacks,
mechanismsformonitoringmisuse,mechanismstomonitorhowasystemlearnsfrom
feedbackovertime,improvingtheefficiencyandaccessibilityofML).
11. Safeguards
Question: Doesthepaperdescribesafeguardsthathavebeenputinplaceforresponsible
releaseofdataormodelsthathaveahighriskformisuse(e.g.,pretrainedlanguagemodels,
imagegenerators,orscrapeddatasets)?
Answer: [NA]
Justification: Thepaperposesnosuchrisks.
Guidelines:
• TheanswerNAmeansthatthepaperposesnosuchrisks.
• Releasedmodelsthathaveahighriskformisuseordual-useshouldbereleasedwith
necessarysafeguardstoallowforcontrolleduseofthemodel,forexamplebyrequiring
thatusersadheretousageguidelinesorrestrictionstoaccessthemodelorimplementing
safetyfilters.
• DatasetsthathavebeenscrapedfromtheInternetcouldposesafetyrisks. Theauthors
shoulddescribehowtheyavoidedreleasingunsafeimages.
• Werecognizethatprovidingeffectivesafeguardsischallenging,andmanypapersdo
notrequirethis,butweencourageauthorstotakethisintoaccountandmakeabest
faitheffort.
12. Licensesforexistingassets
Question: Arethecreatorsororiginalownersofassets(e.g.,code,data,models),usedin
thepaper,properlycreditedandarethelicenseandtermsofuseexplicitlymentionedand
properlyrespected?
Answer: [Yes]
Justification: The creators of original data are all properly credited, and the license and
termsofuseofthedataareexplicitlymentionedandproperlyrespected.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotuseexistingassets.
• Theauthorsshouldcitetheoriginalpaperthatproducedthecodepackageordataset.
• Theauthorsshouldstatewhichversionoftheassetisusedand,ifpossible,includea
URL.
• Thenameofthelicense(e.g.,CC-BY4.0)shouldbeincludedforeachasset.
• Forscrapeddatafromaparticularsource(e.g.,website),thecopyrightandtermsof
serviceofthatsourceshouldbeprovided.
• If assets are released, the license, copyright information, and terms of use in the
packageshouldbeprovided. Forpopulardatasets,paperswithcode.com/datasets
hascuratedlicensesforsomedatasets. Theirlicensingguidecanhelpdeterminethe
licenseofadataset.
• Forexistingdatasetsthatarere-packaged,boththeoriginallicenseandthelicenseof
thederivedasset(ifithaschanged)shouldbeprovided.
35

• Ifthisinformationisnotavailableonline,theauthorsareencouragedtoreachoutto
theasset’screators.
13. NewAssets
Question:Arenewassetsintroducedinthepaperwelldocumentedandisthedocumentation
providedalongsidetheassets?
Answer: [Yes]
Justification: Thecodeanddataintroducedinthepaperiswelldocumented.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotreleasenewassets.
• Researchersshouldcommunicatethedetailsofthedataset/code/modelaspartoftheir
submissions via structured templates. This includes details about training, license,
limitations,etc.
• Thepapershoulddiscusswhetherandhowconsentwasobtainedfrompeoplewhose
assetisused.
• Atsubmissiontime,remembertoanonymizeyourassets(ifapplicable). Youcaneither
createananonymizedURLorincludeananonymizedzipfile.
14. CrowdsourcingandResearchwithHumanSubjects
Question: Forcrowdsourcingexperimentsandresearchwithhumansubjects,doesthepaper
includethefulltextofinstructionsgiventoparticipantsandscreenshots,ifapplicable,as
wellasdetailsaboutcompensation(ifany)?
Answer: [Yes]
Justification: Wehavedescribedourhumanstudyindetailsintheappendix.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotinvolvecrowdsourcingnorresearchwith
humansubjects.
• Includingthisinformationinthesupplementalmaterialisfine,butifthemaincontribu-
tionofthepaperinvolveshumansubjects,thenasmuchdetailaspossibleshouldbe
includedinthemainpaper.
• AccordingtotheNeurIPSCodeofEthics,workersinvolvedindatacollection,curation,
orotherlaborshouldbepaidatleasttheminimumwageinthecountryofthedata
collector.
15. InstitutionalReviewBoard(IRB)ApprovalsorEquivalentforResearchwithHuman
Subjects
Question: Doesthepaperdescribepotentialrisksincurredbystudyparticipants,whether
suchrisksweredisclosedtothesubjects,andwhetherInstitutionalReviewBoard(IRB)
approvals(oranequivalentapproval/reviewbasedontherequirementsofyourcountryor
institution)wereobtained?
Answer: [Yes]
Justification: Wedidnotanticipateanyrisksfromparticipatinginourstudy. IRBapproval
wasobtained.
Guidelines:
• TheanswerNAmeansthatthepaperdoesnotinvolvecrowdsourcingnorresearchwith
humansubjects.
• Dependingonthecountryinwhichresearchisconducted,IRBapproval(orequivalent)
mayberequiredforanyhumansubjectsresearch. IfyouobtainedIRBapproval,you
shouldclearlystatethisinthepaper.
• Werecognizethattheproceduresforthismayvarysignificantlybetweeninstitutions
andlocations,andweexpectauthorstoadheretotheNeurIPSCodeofEthicsandthe
guidelinesfortheirinstitution.
• Forinitialsubmissions,donotincludeanyinformationthatwouldbreakanonymity(if
applicable),suchastheinstitutionconductingthereview.
36