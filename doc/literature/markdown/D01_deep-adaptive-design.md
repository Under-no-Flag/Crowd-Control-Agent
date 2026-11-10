Deep Adaptive Design: Amortizing Sequential Bayesian Experimental Design
|     |     | AdamFoster*1 |     |     | DesiR.Ivanova*1 |     | IlyasMalik2 | TomRainforth1 |     |     |     |
| --- | --- | ------------ | --- | --- | --------------- | --- | ----------- | ------------- | --- | --- | --- |
Abstract using a likelihood p(y|θ,ξ) and a prior p(θ), where ξ is
|          |           |            |          |         |          |     | our controllable  | design                          | and θ | is the set | of parameters we |
| -------- | --------- | ---------- | -------- | ------- | -------- | --- | ----------------- | ------------------------------- | ----- | ---------- | ---------------- |
| We       | introduce | Deep       | Adaptive | Design  | (DAD),   |     |                   |                                 |       |            |                  |
|          |           |            |          |         |          |     | wishtolearnabout. | Wethenoptimizeξtomaximizetheex- |       |            |                  |
| a method | for       | amortizing | the      | cost of | adaptive |     |                   |                                 |       |            |                  |
pectedinformationgainedaboutθ(equivalentlythemutual
Bayesianexperimentaldesignthatallowsexper-
informationbetweenyandθ):
| iments | to be run | in  | real-time. | Traditional |     | se- |     |     |     |     |     |
| ------ | --------- | --- | ---------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
quentialBayesianoptimalexperimentaldesignap-
I(ξ):=E
p(θ)p(y|θ,ξ) [logp(y|θ,ξ)−logp(y|ξ)]. (1)
proachesrequiresubstantialcomputationateach
| stage | of the experiment. |     | This | makes | them | un- |     |     |     |     |     |
| ----- | ------------------ | --- | ---- | ----- | ---- | --- | --- | --- | --- | --- | --- |
ThetruepowerofBOEDisrealizedwhenitisusedtodesign
suitableformostreal-worldapplications,where
|                                      |     |     |     |     |     |     | asequenceofexperimentsξ |     | 1   | ,...,ξ T ,whereinitallowsus |     |
| ------------------------------------ | --- | --- | --- | --- | --- | --- | ----------------------- | --- | --- | --------------------------- | --- |
| decisionsmusttypicallybemadequickly. |     |     |     |     | DAD |     |                         |     |     |                             |     |
toconstructadaptivestrategieswhichutilizeinformation
| addresses | this | restriction | by  | learning | an amor- |     |     |     |     |     |     |
| --------- | ---- | ----------- | --- | -------- | -------- | --- | --- | --- | --- | --- | --- |
gatheredfrompastdatatotailoreachsuccessivedesignξ
t
tizeddesignnetworkupfrontandthenusingthis
|            |     |            |          |             |     |     | duringtheprogressoftheexperiment.   |     |     |     | Theconventional,    |
| ---------- | --- | ---------- | -------- | ----------- | --- | --- | ----------------------------------- | --- | --- | --- | ------------------- |
| to rapidly | run | (multiple) | adaptive | experiments |     |     |                                     |     |     |     |                     |
|            |     |            |          |             |     |     | iterative,approachforselectingeachξ |     |     |     | istofittheposterior |
t
at deployment time. This network represents a p(θ|ξ ,y )representingtheupdatedbeliefsaboutθ
|     |     |     |     |     |     |     | 1:t−1 | 1:t−1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | ----- | --- | --- | --- |
designpolicywhichtakesasinputthedatafrom
aftert−1iterationshavebeenconducted,andthensubstitute
previoussteps,andoutputsthenextdesignusinga
thisforthepriorin(1)(Ryanetal.,2016;Rainforth,2017;
singleforwardpass;thesedesigndecisionscanbe
|     |     |     |     |     |     |     | Kleinegesseetal.,2020). |     | Thedesignξ |     | t isthenchosenas |
| --- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | ---------- | --- | ---------------- |
madeinmillisecondsduringtheliveexperiment.
theonewhichmaximizestheresultingobjective.
Totrainthenetwork,weintroducecontrastivein-
formationboundsthataresuitableobjectivesfor Unfortunately,thisapproachnecessitatessignificantcom-
thesequentialsetting,andproposeacustomized putational time to be expended between each step of the
experimentinordertoupdatetheposteriorandcomputethe
networkarchitecturethatexploitskeysymmetries.
WedemonstratethatDADsuccessfullyamortizes nextoptimaldesign. Inparticular,I(ξ)isdoublyintractable
theprocessofexperimentaldesign,outperforming (Rainforthetal.,2018;Zhengetal.,2018)anditsoptimiza-
alternativestrategiesonanumberofproblems. tionconstitutesasignificantcomputationalbottleneck. This
canbeprohibitivetothepracticalapplicationofsequential
BOEDasdesigndecisionsusuallyneedtobemadequickly
| 1.Introduction |     |     |     |     |     |     | fortheapproachtobeuseful(Evans&Mathur,2005). |     |     |     |     |
| -------------- | --- | --- | --- | --- | --- | --- | -------------------------------------------- | --- | --- | --- | --- |
Togiveaconcreteexample,considerrunninganadaptive
Akeychallengeacrossdisciplinesasdiverseaspsychology
(Myungetal.,2013),bioinformatics(Vanlieretal.,2012), surveytounderstandpoliticalopinions(Pasek&Krosnick,
|              |      |         |       |             |           |     | 2010). Aquestionξ | isputtoaparticipantwhogivestheir |     |     |     |
| ------------ | ---- | ------- | ----- | ----------- | --------- | --- | ----------------- | -------------------------------- | --- | --- | --- |
| pharmacology | (Lyu | et al., | 2019) | and physics | (Dushenko |     |                   | t                                |     |     |     |
etal.,2020)istodesignexperimentssothattheoutcomes answer y t and this data is used to update an underlying
|     |     |     |     |     |     |     | modelwithlatentvariablesθ. |     |     | HeresequentialBOEDisof |     |
| --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- | ---------------------- | --- |
willbeasinformativeaspossibleabouttheunderlyingpro-
|     |     |     |     |     |     |     | immense value | because | previous | answers | can be used to |
| --- | --- | --- | --- | --- | --- | --- | ------------- | ------- | -------- | ------- | -------------- |
cess. Bayesianoptimalexperimentaldesign(BOED)isa
powerful mathematical framework for tackling this prob- guidefuturequestions,ensuringthattheyarepertinentto
|     |     |     |     |     |     |     | theparticularparticipant. |     | However,itisnotacceptableto |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------- | --- | --------------------------- | --- | --- |
lem(Lindley,1956;Chaloner&Verdinelli,1995).
havelengthydelaysbetweenquestionstocomputethenext
| In the BOED | framework, |     | outcomes | y are | modeled | in a |     |     |     |     |     |
| ----------- | ---------- | --- | -------- | ----- | ------- | ---- | --- | --- | --- | --- | --- |
design,precludingexistingapproachesfrombeingused.
| Bayesian | manner (Gelman |     | et al., | 2013; Kruschke, |     | 2014) |     |     |     |     |     |
| -------- | -------------- | --- | ------- | --------------- | --- | ----- | --- | --- | --- | --- | --- |
Toalleviatethisproblem,weproposeamortizingthecostof
| *Equalcontribution |     | 1DepartmentofStatistics,Universityof |     |     |     |     |     |     |     |     |     |
| ------------------ | --- | ------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
sequentialexperimentaldesign,performingupfronttraining
Oxford,UK2WorkundertakenwhilstattheUniversityofOxford.
beforethestartoftheexperimenttoallowveryfastdesign
Correspondenceto:AdamFoster<adam.foster@stats.ox.ac.uk>.
decisionsatdeployment,whentimeisatapremium. This
|             | 38th   |               |     |            |     |         | amortizationisparticularlyusefulinthecommonscenario |     |     |     |     |
| ----------- | ------ | ------------- | --- | ---------- | --- | ------- | --------------------------------------------------- | --- | --- | --- | --- |
| Proceedings | of the | International |     | Conference | on  | Machine |                                                     |     |     |     |     |
wherethesameadaptiveexperimentalframeworkwillbe
Learning,PMLR139,2021.Copyright2021bytheauthor(s).

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
deployednumeroustimes(e.g.havingmultipleparticipants theamountofinformationgarnered. TheBOEDframework,
inasurvey). Hereamortizationnotonlyremovesthecom- pioneeredbyLindley(1956),providesapowerfulmeansof
putationalburdenfromtheliveexperiment,italsoallows doingthisinaprincipledmanner. Itskeyideaistooptimize
forsharingcomputationacrossmultipleexperiments,analo- theexperimentaldesignξtomaximizetheexpectedamount
goustoinferenceamortizationthatallowsonetodealwith ofinformationthatwillbegainedaboutthelatentvariables
multipledatasets(Stuhlmu¨lleretal.,2013). ofinterest,θ,uponobservingtheexperimentoutcomey.
Ourapproach,calledDeepAdaptiveDesign(DAD),con- To implement this approach, we begin with the standard
structs a single design network which takes as input the Bayesianmodellingset-upconsistingofanexplicitlikeli-
designsandobservationsfrompreviousstages,andoutputs hoodmodelp(y|θ,ξ)fortheexperiment,andapriorp(θ)
thedesigntouseforthenextexperiment. Thenetworkis representing our initial beliefs about the unknown latent.
learnedbysimulatinghypotheticalexperimentaltrajectories Afterrunningahypotheticalexperimentwithdesignξand
and then using these to train the network to make near- observingy,ourupdatedbeliefsaretheposteriorp(θ|ξ,y).
optimaldesigndecisionsautomatically. Thatis,itlearnsa The amount of information that has been gained about θ
designpolicywhichmakesdecisionsasafunctionofthe canbemathematicallydescribedbythereductioninentropy
past data, and we optimize the parameters of this policy fromthepriortotheposterior
| ratherthananindividualdesign. |     | Oncelearned,thenetwork |     |     |     |     |     |
| ----------------------------- | --- | ---------------------- | --- | --- | --- | --- | --- |
IG(ξ,y)=H[p(θ)]−H[p(θ|ξ,y)].
| eliminatesthecomputationalbottleneckateachiterationof |     |     |     |     |     |     | (2) |
| ----------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
theexperiment, enablingittoberunbothadaptivelyand Theexpectedinformationgain(EIG)isformedbytaking
quickly;itcanalsobeusedrepeatedlyfordifferentinstanti-
theexpectationoverpossibleoutcomesy,usingthemodel
ationsoftheexperiment(e.g.differenthumanparticipants).
|     |     |     |     | itselftosimulatethese. | Namelywetakeanexpectationwith |     |     |
| --- | --- | --- | --- | ---------------------- | ----------------------------- | --- | --- |
∼p(y|ξ)=E
To allow for efficient, effective, and simple training, we respecttoy [p(y|θ,ξ)],yielding
p(θ)
showhowDADnetworkscanbelearnedwithoutanydirect
I(ξ):=E
[IG(ξ,y)]
| posteriorormarginallikelihoodestimation.Thisisachieved |     |     |     |     | p(y|ξ) |     |     |
| ------------------------------------------------------ | --- | --- | --- | --- | ------ | --- | --- |
=E
by reformulating the sequential BOED problem from its p(θ)p(y|θ,ξ) [logp(θ|ξ,y)−logp(θ)]
=E
conventional iterative form, to a single holistic objective p(θ)p(y|θ,ξ) [logp(y|θ,ξ)−logp(y|ξ)]
basedontheoverallexpectedinformationgainedfromthe
entireexperimentwhenusingapolicytomakeeachdesign which is the mutual information between y and θ un-
|     |     |     |     | der design | ξ. The optimal | design is defined | as ξ∗ = |
| --- | --- | --- | --- | ---------- | -------------- | ----------------- | ------- |
decisiondeterministicallygivenpreviousdesignoutcome
|                                                     |     |     |     | argmax | I(ξ),whereΞisthespaceoffeasibledesigns. |     |     |
| --------------------------------------------------- | --- | --- | --- | ------ | --------------------------------------- | --- | --- |
| pairs. Wethenderivecontrastiveboundsonthisobjective |     |     |     | ξ∈Ξ    |                                         |     |     |
thatallowforend-to-endtrainingofthepolicyparameters ItiscommoninBOEDsettingstobeabletorunmultiple
withstochasticgradientascent,therebysidesteppingboth experimentiterationswithdesignsξ ,...,ξ ,observingre-
|     |     |     |     |     |     | 1 T |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
theneedforinferenceandthedoubleintractabilityofthe
|     |     |     |     | spectiveoutcomesy | ,...,y | . Onesimplestrategyforthis |     |
| --- | --- | --- | --- | ----------------- | ------ | -------------------------- | --- |
|     |     |     |     |                   | 1      | T                          |     |
EIG objective. This approach has the further substantial caseisstaticdesign,alsocalledfixedorbatchdesign,which
| benefit of | allowing non-myopic | adaptive | strategies to be |               |                                      |     |        |
| ---------- | ------------------- | -------- | ---------------- | ------------- | ------------------------------------ | --- | ------ |
|            |                     |          |                  | selectsallξ 1 | ,...,ξ T beforemakinganyobservation. |     | Thede- |
learned,thatisstrategieswhichtakeaccountoftheirown signsareoptimizedtomaximizetheEIG,withy inplace
1:T
futuredecisions,unlikeconventionalapproaches. ofy andξ inplaceofξ, effectivelytreatingthewhole
1:T
sequenceofexperimentsasoneexperimentwithenlarged
Wefurtherdemonstrateakeypermutationsymmetryprop-
observationanddesignspaces.
| ertyoftheoptimaldesignpolicy, |     | andusethistopropose |     |     |     |     |     |
| ----------------------------- | --- | ------------------- | --- | --- | --- | --- | --- |
acustomizedarchitecturefortheexperimentaldesignnet-
2.1.ConventionaladaptiveBOED
| work. This       | is critical                          | to allowing effective | amortization |     |     |     |     |
| ---------------- | ------------------------------------ | --------------------- | ------------ | --- | --- | --- | --- |
| acrosstimesteps. | Theoverallresultofthetheoreticalfor- |                       |              |     |     |     |     |
Thisstaticdesignapproachisgenerallysub-optimalasit
mulation,novelcontrastivebounds,andneuralarchitecture
ignoresthefactthatinformationfrompreviousiterationscan
isamethodologywhichenablesustobringthepowerof
substantiallyaidinthedesigndecisionsatfutureiterations.
deeplearningtobearonadaptiveexperimentaldesign.
ThepoweroftheBOEDframeworkcanthusbesignificantly
increasedbyusinganadaptivedesignstrategythatchooses
WeapplyDADtoarangeofproblemsrelevanttoapplica-
tionssuchasepidemiology, physicsandpsychology. We eachξ dependentuponξ ,y . Thisenablesusto
|     |     |     |     | t   |     | 1:t−1 1:t−1 |     |
| --- | --- | --- | --- | --- | --- | ----------- | --- |
usewhathasalreadybeenlearnedinpreviousexperiments
findthatDADisabletoaccuratelyamortizeexperiments,
openingthedoortorunningadaptiveBOEDinrealtime. todesignthenextoneoptimally,resultinginavirtuouscycle
ofrefiningbeliefsandusingourupdatedbeliefstodesign
| 2.Background |     |     |     | goodexperimentsforfutureiterations. |     |     |     |
| ------------ | --- | --- | --- | ----------------------------------- | --- | --- | --- |
Becauseexperimentationisapotentiallycostlyendeavour,it Theconventionalapproachtocomputingdesignsadaptively
isessentialtodesignexperimentsinmannerthatmaximizes istofittheposteriordistributionp(θ|ξ ,y )ateach
|     |     |     |     |     |     | 1:t−1 | 1:t−1 |
| --- | --- | --- | --- | --- | --- | ----- | ----- |

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
step, and then optimize the EIG objective that uses this aθ ∼p(θ),then,foreacht=1,...,T,fixingξ =π(h )
t t−1
posteriorinplaceoftheprior(Ryanetal.,2016) (whereh =∅)andsamplingy ∼p(y|θ,ξ ). Thedensity
|         |                              |     |     |          |            |          |                                       | 0                  |     | t t         |     |
| ------- | ---------------------------- | --- | --- | -------- | ---------- | -------- | ------------------------------------- | ------------------ | --- | ----------- | --- |
|         |                              |     |     | (cid:20) |            | (cid:21) | ofthisgenerativeprocesscanbewrittenas |                    |     |             |     |
|         |                              |     |     |          | p(y t |θ,ξ | t )      |                                       |                    |     |             |     |
| I(ξ )=E |                              |     |     | log      |            | (3)      |                                       |                    |     |             |     |
| t       | p(θ|ξ1:t−1,y1:t−1)p(yt|θ,ξt) |     |     |          | p(y |ξ     | )        |                                       |                    |     | (cid:89)T   |     |
|         |                              |     |     |          | t          | t        |                                       | p(θ)p(h |θ,π)=p(θ) |     | p(y |θ,ξ ). | (5) |
|         |                              |     |     |          |            |          |                                       | T                  |     | t t         |     |
t=1
| wherep(y | |ξ )=E |     |     | [p(y |θ,ξ | )]. |     |     |     |     |     |     |
| -------- | ------ | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
t t p(θ|ξ1:t−1,y1:t−1) t t ThestandardsequentialBOEDapproachdescribedin§2.1
Despite the great potential of the adaptive BOED frame- now corresponds to a costly implicit policy π , that per-
s
work,thisconventionalapproachisverycomputationally formsposteriorestimationfollowedbyEIGoptimizationto
| expensive. | Ateachstagetoftheexperimentwemustcom- |     |     |     |     |     |                   |                               |     |     |     |
| ---------- | ------------------------------------- | --- | --- | --- | --- | --- | ----------------- | ----------------------------- | --- | --- | --- |
|            |                                       |     |     |     |     |     | chooseeachdesign. | Bycontrast,inDAD,wewilllearna |     |     |     |
putetheposteriorp(θ|ξ 1:t−1 ,y 1:t−1 ), whichiscostlyand deterministicπthatchoosesdesignsdirectly.
| cannotbedoneinadvanceasitdependsony |     |     |     |     |     | . Further- |     |     |     |     |     |
| ----------------------------------- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- |
1:t−1
more,theposterioristhenusedtoobtainξ Anotherwaytothinkaboutπ s isthatitisthepolicywhich
t bymaximizing
|     |     |     |     |     |     |     | piecewiseoptimizesthefollowingobjectiveforξ |     |     | |h  |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------------- | --- | --- | --- | --- |
the objective in (3), which is computationally even more t t−1
demandingasitinvolvestheoptimizationofadoublyin- (cid:20) (cid:21)
|     |     |     |     |     |     |     |     |         |     | p(y t |θ,ξ t ) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | -------------- | --- |
|     |     |     |     |     |     |     | I   | (ξ ):=E |     | log            | (6) |
tractablequantity(Rainforthetal.,2018;Fosteretal.,2019). ht−1 t p(θ|ht−1)p(yt|θ,ξt) p(y |h ,ξ )
|         |             |      |         |        |                 |     |     |     |     | t t−1 | t   |
| ------- | ----------- | ---- | ------- | ------ | --------------- | --- | --- | --- | --- | ----- | --- |
| Both of | these steps | must | be done | during | the experiment, |     |     |     |     |       |     |
meaningitisinfeasibletorunadaptiveBOEDinrealtime where p(y |h ,ξ ) = E [p(y |θ,ξ )]. It is thus
|     |     |     |     |     |     |     |     | t t−1 t | p(θ|ht−1) | t t |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | --------- | --- | --- |
theoptimalmyopicpolicy—thatisapolicywhichfailsto
experimentsettingsunlessthemodelisunusuallysimple.
reasonaboutitsownfutureactions—foranobjectivegiven
|     |     |     |     |     |     |     | bythesumofEIGsfromeachexperimentiteration. |     |     |     | Note |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------------ | --- | --- | --- | ---- |
2.2.Contrastiveinformationbounds
thatthisisnottheoptimaloverallpolicyasitfailstoaccount
InFosteretal.(2020),theauthorsnotedthatifξ ∈Ξiscon- forfuturedecisionmaking: somedesignsmayallowbetter
tinuous,approximateoptimizationoftheEIGateachstage futuredesigndecisionsthanothersthanothers(Gonza´lez
oftheexperimentcanbeachievedinasingleunifiedstochas- etal.,2016;Jiangetal.,2020).1
ticgradientprocedurethatbothestimatesandoptimizesthe
Tryingtolearnanefficientpolicythatdirectlymimicsπ
| EIGsimultaneously. |     | Akeycomponentofthisapproachis |     |     |     |     |     |     |     |     | s   |
| ------------------ | --- | ----------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
wouldbeverycomputationallychallengingbecauseofthe
| the derivation | of  | several | contrastive | lower | bounds | on the |     |     |     |     |     |
| -------------- | --- | ------- | ----------- | ----- | ------ | ------ | --- | --- | --- | --- | --- |
difficultiesofdealingwithbothinferenceandEIGestima-
EIG,inspiredbyworkinrepresentationlearning(vanden
|                                  |     |     |     |                   |     |     | tionateachiterationofthetraining. |     |     | Indeed,thenaturalway |     |
| -------------------------------- | --- | --- | --- | ----------------- | --- | --- | --------------------------------- | --- | --- | -------------------- | --- |
| Oordetal.,2018;Pooleetal.,2019). |     |     |     | Onesuchboundisthe |     |     |                                   |     |     |                      |     |
todothisinvolvesrunningafull,veryexpensive,simulated
PriorContrastiveEstimation(PCE)bound,givenby
sequentialBOEDprocesstogenerateeachtrainingexample.
|     |     | (cid:34) |       |     | (cid:35) |     |     |     |     |     |     |
| --- | --- | -------- | ----- | --- | -------- | --- | --- | --- | --- | --- | --- |
|     |     |          | p(y|θ | ,ξ) |          |     |     |     |     |     |     |
I(ξ)≥E log 0 (4) Weinsteadproposeanovelstrategythatreformulatesthe
(cid:80)L
1 p(y|θ ,ξ) sequentialdecisionprobleminawaythatcompletelyelimi-
|     |     |     | L+ 1 | (cid:96)=0 | (cid:96) |     |     |     |     |     |     |
| --- | --- | --- | ---- | ---------- | -------- | --- | --- | --- | --- | --- | --- |
natestheneedforcalculatingeitherposteriordistributions
| where θ  | ∼ p(θ) | is the | sample      | used to | generate | y ∼   |                                                   |     |     |     |     |
| -------- | ------ | ------ | ----------- | ------- | -------- | ----- | ------------------------------------------------- | --- | --- | --- | --- |
| 0        |        |        |             |         |          |       | orintermediateEIGs,whilealsoallowingfornon-myopic |     |     |     |     |
| p(y|θ,ξ) | and θ  | are L  | contrastive | samples | drawn    | inde- |                                                   |     |     |     |     |
1:L policies to be learned. This is done by exploiting an im-
pendentlyfromp(θ);asL→∞theboundbecomestight.
portantpropertyoftheEIG:thetotalEIGofasequential
ThePCEboundcanbemaximizedbystochasticgradient
experimentisthesumofthe(conditional)EIGsforeachex-
ascent(SGA)(Robbins&Monro,1951)toapproximatethe
perimentiteration.Thisisformalizedinthefollowingresult,
| optimaldesignξ. |     | Asdiscussedpreviously,inasequential |     |     |     |     |     |     |     |     |     |
| --------------- | --- | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
whichprovidesasingleexpressionfortheexpectedinfor-
settingthisstochasticgradientoptimizationisrepeatedT
|                               |     |     |     |       |           |     | mationgainedfromtheentiresequenceofT |                                          |               | experiments. |     |
| ----------------------------- | --- | --- | --- | ----- | --------- | --- | ------------------------------------ | ---------------------------------------- | ------------- | ------------ | --- |
| times,withp(θ)replacedbyp(θ|ξ |     |     |     | ,y    | )atstept. |     |                                      |                                          |               |              |     |
|                               |     |     |     | 1,t−1 | 1:t−1     |     |                                      |                                          |               |              |     |
|                               |     |     |     |       |           |     | Theorem1.                            | Thetotalexpectedinformationgainforpolicy |               |              |     |
|                               |     |     |     |       |           |     | πoverasequenceofT                    |                                          | experimentsis |              |     |
3.RethinkingSequentialBOED
|     |     |     |     |     |     |     |     |     | (cid:20) | (cid:21) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | -------- | --- |
(cid:88)T
ToenableadaptiveBOEDtobedeployedinsettingswhere I (π):=E I (ξ ) (7)
|     |     |     |     |     |     |     | T   | p(θ)p(hT|θ,π) |     | ht−1 t |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------ | --- |
t=1
| design decisions |     | must be | taken | quickly, | we first | need to |     |     |     |     |     |
| ---------------- | --- | ------- | ----- | -------- | -------- | ------- | --- | --- | --- | --- | --- |
=E
rethinkthetraditionaliterativeapproachtoproduceaformu- p(θ)p(hT|θ,π) [logp(h T |θ,π)−logp(h T |π)] (8)
lationwhichconsiderstheentiredesignprocessholistically.
|     |     |     |     |     |     |     | wherep(h | |π)=E  | [p(h |θ,π)]. |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------ | ------------ | --- | --- |
|     |     |     |     |     |     |     |          | T p(θ) | T            |     |     |
Tothisend,weintroducetheconceptofadesignfunction,
orpolicy,πthatmapsfromthesetofallpreviousdesign– 1Togiveanintuitiveexample,considertheproblemofplacing
observationpairstothenextchosendesign.
twobreakpointsontheline[0,1]toproducethemostevenlysized
segments.Theoptimalmyopicpolicyplacesitsfirstdesignat1/2
| Leth denotetheexperimentalhistory(ξ |     |     |     |     | ,y ),...,(ξ | ,y ). |     |     |     |     |     |
| ----------------------------------- | --- | --- | --- | --- | ----------- | ----- | --- | --- | --- | --- | --- |
t 1 1 t t anditssecondateither1/4or3/4. Thisissuboptimalsincethe
Wecansimulatehistoriesforagivenpolicyπ,bysampling
beststrategyistoplacethetwobreakpointsat1/3and2/3.

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
TheproofisgiveninAppendixA.Intuitively,I (π)isthe Algorithm1DeepAdaptiveDesign(DAD)
T
expectedreductioninentropyfromthepriorp(θ)tothefi-
Input: Priorp(θ),likelihoodp(y|θ,ξ),numberofstepsT
nalposteriorp(θ|h T ),withoutconsideringtheintermediate Output: Designnetworkπ
φ
posteriorsatall. Notehereacriticalchangefromprevious whiletrainingcomputebudgetnotexceededdo
| BOEDformulations: | I (π)isafunctionofthepolicy,not |     |     |     |     |         |                |     | =∅  |     |
| ----------------- | ------------------------------- | --- | --- | --- | --- | ------- | -------------- | --- | --- | --- |
|                   | T                               |     |     |     |     | Sampleθ | 0 ∼p(θ)andseth |     | 0   |     |
thedesignsthemselves,withthelatternowbeingrandom fort=1,...,T do
variables(duetotheirdependenceonpreviousoutcomes) Computeξ =π (h )
|     |     |     |     |     |     |     | t   | φ   | t−1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
that we take an expectation over. This is actually a strict Sampley t ∼p(y|θ 0 ,ξ t )
generalizationofconventionalBOEDframeworks: static Seth ={(ξ ,y ),...,(ξ ,y )}
|                                          |     |     |     |              |     |     | t   | 1 1 | t t |     |
| ---------------------------------------- | --- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- |
| designcorrespondstopolicythatconsistsofT |     |     |     | fixeddesigns |     | end |     |     |     |     |
with no adaptivity, for which (8) coincides with I(ξ 1:T ), ComputeestimatefordL T /dφasper§4.2
whileconventionaladaptiveBOEDapproximatesπ . Updateφusingstochasticgradientascentscheme
s
end
Byreformulatingourobjectiveintermsofapolicy,wehave
|     |     |     |     |     | At  | deployment, | π   | is fixed, | we take ξ | = π (h ), and |
| --- | --- | --- | --- | --- | --- | ----------- | --- | --------- | --------- | ------------- |
constructedasingleend-to-endobjectiveforadaptive,non- φ t φ t−1
eachy isobtainedbyrunninganexperimentwithξ .
|     |     |     |     |     |     | t   |     |     |     | t   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
myopicdesignandwhichrequiresnegligiblecomputation
| atdeploymenttime: | onceπislearned,itcanjustbedirectly |     |     |     |     |     |     |     |     |     |
| ----------------- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
evaluatedduringtheexperimentitself. fromhistoriestodesigns,werequireaneffectivearchitec-
|     |     |     |     |     | ture. | As  | we show later, | the | optimal policy | is invariant to |
| --- | --- | --- | --- | --- | ----- | --- | -------------- | --- | -------------- | --------------- |
4.DeepAdaptiveDesign theorderofthehistory,andweusethiskeysymmetryto
architectaneffectivedesignnetwork.
| Theorem1showedthattheoptimaldesignfunctionπ∗ |     |     |     | =   |     |     |     |     |     |     |
| -------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
argmax I (π)istheonewhichmaximizesthemutualin- 4.1.Contrastiveboundsforsequentialexperiments
| π T |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
formationbetweentheunknownlatentθandthefullrollout
|                                      |     |     |     |            | Ourhigh-levelaimistotrainπ |     |     |     | tomaximizethemutual |     |
| ------------------------------------ | --- | --- | --- | ---------- | -------------------------- | --- | --- | --- | ------------------- | --- |
| ofhistoriesproducedusingthatpolicy,h |     |     | T . | DADlooksto |                            |     |     |     | φ                   |     |
approximate π∗ explicitly using a neural network, which information I T (π φ ). In contrast to most machine learn-
we now refer to as the design network π , with trainable ing tasks, this objective is doubly intractable and cannot
φ
bedirectlyevaluatedorevenestimatedwithaconventional
| parametersφ. | Thispolicy-basedapproachmarksamajor |     |     |     |     |     |     |     |     |     |
| ------------ | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
break from existing methods, which do not represent de- MonteCarloestimator,exceptinveryspecialcases(Rain-
|     |     |     |     |     | forthetal.,2018). |     | Infact,itisextremelychallengingand |     |     |     |
| --- | --- | --- | --- | --- | ----------------- | --- | ---------------------------------- | --- | --- | --- |
signdecisionsexplicitlyasafunction,butinsteadoptimize
designsontheflyduringtheexperiment. costly to derive any unbiased estimate for it or its gradi-
|     |     |     |     |     | ents. | Totrainπ | withstochasticgradientmethods,wewill |     |     |     |
| --- | --- | --- | --- | --- | ----- | -------- | ------------------------------------ | --- | --- | --- |
φ
DADamortizesthecostofexperimentaldesign—bytrain- thereforeintroduceandoptimizelowerboundsonI (π ),
T φ
ingthenetworkparametersφ,thedesignnetworkistaught
buildingontheideasof§2.2.
| to make correct               | design decisions | across               | a   | wide range of |          |     |           |          |           |                     |
| ----------------------------- | ---------------- | -------------------- | --- | ------------- | -------- | --- | --------- | -------- | --------- | ------------------- |
|                               |                  |                      |     |               | Equation |     | (8) shows | that the | objective | function is the ex- |
| possibleexperimentaloutcomes. |                  | Thisremovesthecostof |     |               |          |     |           |          |           |                     |
adaptationfortheliveexperimentitself: duringdeployment pectedlogarithmofaratiooftwoterms. Thefirstisthelike-
|                    |             |          |        |            | lihoodofthehistory,p(h |     |     | |θ,π),andcanbedirectlyevalu- |     |     |
| ------------------ | ----------- | -------- | ------ | ---------- | ---------------------- | --- | --- | ---------------------------- | --- | --- |
| the design network | will select | the next | design | nearly in- |                        |     |     | T                            |     |     |
stantaneously with a single forward pass of the network. atedusing(5). Thesecondtermisanintractablemarginal
Further, it offers a simplification and streamlining of the p(h |π)thatisdifferentforeachsampleoftheouterexpec-
T
tationandmustthusbeestimatedseparatelyeachtime.
| sequentialBOEDprocess: | itonlyrequirestheupfrontend- |     |     |     |     |     |     |     |     |     |
| ---------------------- | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
to-endtrainingofasingleneuralnetworkandthusnegates
|                                |     |     |                   |     | Givenasampleθ |     | ,h  | ∼p(θ,h | |π),wecanperformthis |     |
| ------------------------------ | --- | --- | ----------------- | --- | ------------- | --- | --- | ------ | -------------------- | --- |
| theneedtosetupcomplexautomated |     |     | inferenceandopti- |     |               |     | 0   | T      | T                    |     |
estimationbyintroducingLindependentcontrastivesam-
mizationschemesthatwouldotherwisehavetoruninthe
|     |     |     |     |     | plesθ | 1:L | ∼p(θ). Wecanthenapproximatethelog-ratioin |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- | ----------------------------------------- | --- | --- | --- |
backgroundduringaliveexperiment.Ahigh-levelsummary
twodifferentways,dependingonwhetherornotweinclude
oftheDADapproachisgiveninAlgorithm1. θ inourestimateforp(h |π):
|                   |            |             |     |                | 0   |     |             | T   |          |       |
| ----------------- | ---------- | ----------- | --- | -------------- | --- | --- | ----------- | --- | -------- | ----- |
| Two key technical | challenges | still stand | in  | the way of re- |     |     |             |     |          |       |
|                   |            |             |     |                |     |     |             |     | p(h T |θ | 0 ,π) |
|                   |            |             |     |                |     | g   | (θ ,h )=log |     |          | (9)   |
alizingthepotentialofadaptiveBOEDinrealtime. First, L 0:L T 1 (cid:80)L
|     |     |     |     |     |     |     |     |     |     | p(h T |θ (cid:96) ,π) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------- |
whilsttheunifiedobjectiveI (π)doesnotrequirethecom- L+1 (cid:96)=0
T
putationofintermediateposteriordistributions,itremains p(h |θ ,π)
|     |     |     |     |     |     | f   | (θ ,h )=log |     | T         | 0 . (10) |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --------- | -------- |
|     |     |     |     |     |     | L   | 0:L T       |     | (cid:80)L |          |
anintractableobjectiveduetothepresenceofp(h |π). To 1 p(h |θ ,π)
|     |     |     |     | T   |     |     |     |     | L (cid:96)=1 | T (cid:96) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------ | ---------- |
dealwiththis,wederiveafamilyoflowerboundsthatare
Thesefunctionscanbothbeevaluatedbyrecomputingthe
appropriateforthepolicy-basedsettingandusethemtocon-
likelihoodofthehistoryundereachofthecontrastivesam-
| structstochasticgradienttrainingschemesforφ. |     |     |     | Second, |     |     |     |     |     |     |
| -------------------------------------------- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- |
plesθ .Wenotethatgcannotexceedlog(L+1),whereas
| toensurethatthisnetworkcanefficientlylearnamapping |     |     |     |     |     | 1:L |     |     |     |     |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
f ispotentiallyunbounded(seeAppendixAforaproof).

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
We now show that using g to approximate the integrand Ba,2014). Suchmethodsrequireustocomputeunbiased
leadstoalowerboundontheoverallobjectiveI (π),whilst gradientestimatesofthesPCEobjective(11). Throughout,
T
usingf leadstoanupperbound. Duringtraining,wefocus weassumethatthedesignspaceΞiscontinuous.
onthelowerbound,becauseitdoesnotleadtounbounded
|                                                    |     |     |     |     |     |     | WefirstconsiderthecasewhentheobservationspaceY |     |     |     |     |     |     | is  |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
| ratioestimatesandisthereforemorenumericallystable. |     |     |     |     |     | We  |                                                |     |     |     |     |     |     |     |
alsocontinuousandthelikelihoodp(y|θ,ξ)isreparametriz-
refertothisnewlowerboundassequentialPCE(sPCE).
|     |     |     |     |     |     |     | able. | Thismeansthatwecanintroducerandomvariables |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | ------------------------------------------ | --- | --- | --- | --- | --- | --- |
Theorem2(SequentialPCE). Foradesignfunctionπand (cid:15) ∼ p((cid:15)), which are independent of ξ and θ ,
|     |     |     |     |     |     |     | 1:T |     |     |     |     |     | 1:T | 0:L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
anumberofcontrastivesamplesL≥0,let
|        |         |                        |     |             |         |      | such        | that | y =   | y(θ ,ξ        | ,(cid:15) ). As                  | we already | have            | that |
| ------ | ------- | ---------------------- | --- | ----------- | ------- | ---- | ----------- | ---- | ----- | ------------- | -------------------------------- | ---------- | --------------- | ---- |
|        |         |                        |     |             |         |      |             |      | t     | 0             | t t                              |            |                 |      |
|        | (π,L)=E |                        |     |             |         |      | ξ           | = π  | (h ), | we see        | that h becomes                   |            | a deterministic |      |
|        | L T     | p(θ0,hT|π)p(θ1:L)      |     | [g L (θ 0:L | ,h T )] | (11) | t           | φ    | t−1   |               | t                                |            |                 |      |
|        |         |                        |     |             |         |      | functionofh |      | t−1   | given(cid:15) | t andθ 0 . Undertheseassumptions |            |                 |      |
| whereg |         | (θ ,h )isasper(9),andθ |     | ,h          | ∼p(θ,h  | |π), |             |      |       |               |                                  |            |                 |      |
L 0:L T 0 T T wecantakethegradientoperatorinsidetheexpectationand
| and | θ   | ∼ p(θ) independently. |     | Given | minor technical |     |                                                 |     |     |     |     |     |     |     |
| --- | --- | --------------------- | --- | ----- | --------------- | --- | ----------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|     | 1:L |                       |     |       |                 |     | applythelawoftheunconsciousstatisticiantowrite3 |     |     |     |     |     |     |     |
assumptionsdiscussedintheproof,wehave2
|     |     |           |          |     |     |      |     |     |     |                       | (cid:20) |       | (cid:21) |      |
| --- | --- | --------- | -------- | --- | --- | ---- | --- | --- | --- | --------------------- | -------- | ----- | -------- | ---- |
|     |     | L (π,L)↑I | (π)asL→∞ |     |     | (12) |     | dL  | T   |                       | d        |       |          |      |
|     |     | T         | T        |     |     |      |     |     | =E  |                       | g        | (θ ,h | ) .      | (14) |
|     |     |           |          |     |     |      |     | dφ  |     | p(θ0:L)p((cid:15)1:T) | dφ       | L 0:L | T        |      |
(cid:0) L−1(cid:1)
| atarateO |     | .   |     |     |     |     |     |     |     |           |          |          |           |     |
| -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | -------- | -------- | --------- | --- |
|          |     |     |     |     |     |     | We  | can | now | construct | unbiased | gradient | estimates |     |
TheproofispresentedinAppendixA.Forevaluationpur-
|                                                   |     |                             |     |     |     |     | by  | sampling |          | from | p(θ )p((cid:15) | ) and  | evaluating, |      |
| ------------------------------------------------- | --- | --------------------------- | --- | --- | --- | --- | --- | -------- | -------- | ---- | --------------- | ------ | ----------- | ---- |
| poses,itishelpfultopairsPCEwithanupperbound,which |     |                             |     |     |     |     |     |          |          |      | 0:L             | 1:T    |             |      |
|                                                   |     |                             |     |     |     |     | dg  | (θ       | ,h )/dφ. | This | gradient        | can be | easily      | com- |
|                                                   |     |                             |     |     |     |     |     | L 0:L    | T        |      |                 |        |             |      |
| weobtainbyusingf                                  |     | asourestimateoftheintegrand |     |     |     |     |     |          |          |      |                 |        |             |      |
putedviaanautomaticdifferentiationframework(Baydin
|     | U (π,L)=E |                   |     | [f (θ | ,h )]. | (13) | etal.,2018;Paszkeetal.,2019). |     |     |     |     |     |     |     |
| --- | --------- | ----------------- | --- | ----- | ------ | ---- | ----------------------------- | --- | --- | --- | --- | --- | --- | --- |
|     | T         | p(θ0,hT|π)p(θ1:L) |     | L 0:L | T      |      |                               |     |     |     |     |     |     |     |
WerefertothisboundassequentialNestedMonteCarlo Forthecaseofdiscreteobservationsy ∈Y,firstnotethat
(sNMC).Theorem4inAppendixAshowsthatU (π,L)sat- givenapolicyπ ,theonlyrandomnessinthehistoryh
|                                  |     |     |     |          | T             |     |                           |     |     | φ   |        |                  |     | T   |
| -------------------------------- | --- | --- | --- | -------- | ------------- | --- | ------------------------- | --- | --- | --- | ------ | ---------------- | --- | --- |
|                                  |     |     |     |          |               |     | comesfromtheobservationsy |     |     |     | ,...,y | ,sincethedesigns |     |     |
| isfiescomplementarypropertiestoL |     |     |     | T (π,L). | Inparticular, |     |                           |     |     |     | 1      | T                |     |     |
L (π,L) ≤ I (π) ≤ U (π,L)andbothboundsbecome are computed deterministically from past histories. One
| T   |     | T   | T   |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
monotonically tighter as L increases, becoming exact as approachtocomputingthegradientof(11)inthiscaseis
L → ∞ at a rate O(1/L). We can thus directly control to sum over all possible histories h T , integrating out the
thetrade-offbetweenbiasinourobjectiveandthecomputa- variablesy ,andtakegradientswithrespecttoφtogive
1:T
| tionalcostoftraining. |     | NotethatincreasingLhasnoimpact |     |     |     |     |     |     |          |     |     |     |          |     |
| --------------------- | --- | ------------------------------ | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | -------- | --- |
|                       |     |                                |     |     |     |     |     |     | (cid:34) |     |     |     | (cid:35) |     |
onthecostatdeploymenttime. Critically,aswewillsee dL (cid:88) d (cid:16) (cid:17)
|     |     |     |     |     |     |     |     | T   | =E  |     | p(h |θ )g | (θ ,h | )   | , (15) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----- | --- | ------ |
inourexperiments,wetendtoonlyneedrelativelymodest T 0 L 0:L T
|     |     |     |     |     |     |     |     | dφ  |     | dφ  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
hT
| valuesofLforL |     | (π,L)tobeaneffectiveobjective. |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T
IfusingasufficientlylargeLprovesproblematic(e.g.our wheretheexpectationisoverθ ∼p(θ). Unbiasedgradi-
0:L
entestimatescanbecomputedusingsamplesfromtheprior.
availabletrainingtimeisstrictlylimited),onecanfurther
tightentheseboundsforafixedLbyintroducinganamor- Unfortunately,thisgradientestimatorhasacomputational
|                |     |            |                           |     |     |     | cost                    | O(|Y|T) | and | is therefore | only                   | applicable | when | both |
| -------------- | --- | ---------- | ------------------------- | --- | --- | --- | ----------------------- | ------- | --- | ------------ | ---------------------- | ---------- | ---- | ---- |
| tizedproposal, |     | q(θ;h T ), | forthecontrastivesamplesθ |     |     | 1:L | ,                       |         |     |              |                        |            |      |      |
|                |     |            |                           |     |     |     | thenumberofexperimentsT |         |     |              | andthenumberofpossible |            |      |      |
ratherthandrawingthemfromtheprior,asinFosteretal.
(2020). ByappropriatelyadaptingL (π,L),theproposal outcomes|Y|arerelativelysmall.
T
andthedesignnetworkcanthenbetrainedsimultaneously Todealwiththecaseswhenitiseitherimpracticaltoenu-
withasingleunifiedobjective,inamannersimilartoavari-
|     |     |     |     |     |     |     | merate | all | possible | histories, | or Y | is continuous |     | but the |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | -------- | ---------- | ---- | ------------- | --- | ------- |
ationalautoencoder(Kingma&Welling,2014),allowing likelihoodp(h |θ,π )isnon-reparametrizable,wepropose
|                                           |     |     |     |     |            |     |     |     | T   | φ   |     |     |     |     |
| ----------------------------------------- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thebounditselftogettighterduringtraining. |     |     |     |     | Theresult- |     |     |     |     |     |     |     |     |     |
usingthescorefunctiongradientestimator,whichisalso
ingmoregeneralclassofboundsaredescribedindetailin
knownastheREINFORCEestimator(Williams,1992).The
Appendix B and may offer further improvements for the scorefunctiongradient,isgivenby
| DADapproach. |     | WefocusontrainingwithsPCEhereinthe |     |     |     |     |     |     |                  |     |     |          |     |     |
| ------------ | --- | ---------------------------------- | --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | -------- | --- | --- |
|              |     |                                    |     |     |     |     |     |     | (cid:34)(cid:32) |     |     | (cid:33) |     |     |
interestofsimplicityofbothexpositionandimplementation. dL p(h |θ ,π ) d
|     |     |     |     |     |     |     |     | T =E |     |            | T 0 φ        |        |     |               |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | ---------- | ------------ | ------ | --- | ------------- |
|     |     |     |     |     |     |     |     |      | log |            |              | logp(h |     | T |θ 0 ,π φ ) |
|     |     |     |     |     |     |     | dφ  |      |     | (cid:80)L  | p(h |θ ,π    | ) dφ   |     |               |
|     |     |     |     |     |     |     |     |      |     | (cid:96)=0 | T (cid:96) φ |        |     |               |
4.2.Gradientestimation
|     |     |     |     |     |     |     |     |     |     |          | L   | (cid:35) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | -------- | --- | --- |
|     |     |     |     |     |     |     |     |     | d   | (cid:88) |     |          |     |     |
Thedesignnetworkparametersφcanbeoptimizedusinga − log p(h |θ ,π ) (16)
|     |     |     |     |     |     |     |     |     |     |     | T (cid:96) | φ   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- |
dφ
| stochasticoptimizationschemesuchasAdam(Kingma& |                |                                      |     |     |     |     |     |                                                   |     | (cid:96)=0 |     |     |     |     |
| ---------------------------------------------- | -------------- | ------------------------------------ | --- | --- | --- | --- | --- | ------------------------------------------------- | --- | ---------- | --- | --- | --- | --- |
|                                                | 2x             |                                      |     |     |     |     |     | 3Weuse∂a/∂bandda/dbtorepresenttheJacobianmatrices |     |            |     |     |     |     |
|                                                | L ↑xmeansthatx | L isamonotonicallyincreasingsequence |     |     |     |     |     |                                                   |     |            |     |     |     |     |
inLwithlimitx. ofpartialandtotalderivativesrespectivelyforvectorsaandb.

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
where the expectation is over θ ,h ∼ p(θ,h |π) and (a) DAD (b) Fixed
|                                                |     |     | 0   | T   |     | T   |     |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| θ ∼p(θ),andunbiasedestimatesmayagainbeobtained |     |     |     |     |     |     | 3   |     |     |     |     |
1:L
2
| usingsamples. |     | Thisgradientisamenabletothewiderange |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1
ofexistingvariancereductionmethodssuchascontrolvari-
0
| ates (Tucker | et  | al., 2017; | Mohamed | et al., | 2020). | In our |     |     |     |     |     |
| ------------ | --- | ---------- | ------- | ------- | ------ | ------ | --- | --- | --- | --- | --- |
-1
experiments,however,wefoundthestandardscorefunction
-2
gradienttobesufficientlylowvariance.Forcompletederiva-
-3
|     |     |     |     |     |     |     | -3 -2 | -1 0 1 | 2 3 -3 -2 -1 | 0   | 1 2 3 |
| --- | --- | --- | --- | --- | --- | --- | ----- | ------ | ------------ | --- | ----- |
tionsofthegradientsestimatorsweuse,seeAppendixC.
|     |     |     |     |     |     |     | Signal intensity |     | Experiment order |     |       |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ---------------- | --- | ----- |
|     |     |     |     |     |     |     |                  | low | high             | 1   | 15 30 |
4.3.Architecture
Finally,wediscussthedeeplearningarchitectureusedfor Figure1.Anexampleofthedesignslearntby(a)theDADnetwork
and(b)thefixedbaselineforagivenθsampledfromtheprior.
π φ . Toallowefficientandeffectivetraining,wetakeintoac-
countakeypermutationinvarianceoftheBOEDproblemas
highlightedbythefollowingresult(provedinAppendixA).
5.RelatedWork
Considerapermu-
Theorem3(Permutationinvariance).
tation σ ∈ S acting on a history h1, yielding h2 = ExistingapproachestosequentialBOEDtypicallyfollow
|     | k   |     |     | k   |     | k   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(ξ ,y ),...,(ξ ,y ). Forallsuchσ,wehave the path outlined in § 2.1. The posterior inference per-
| σ(1) | σ(1) | σ(k) | σ(k) |     |     |     |     |     |     |     |     |
| ---- | ---- | ---- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
formedateachstageoftheconventionalapproachhasbeen
| (cid:34) T |     | (cid:12) | (cid:35) (cid:34) | T   | (cid:12) | (cid:35) |     |     |     |     |     |
| ---------- | --- | -------- | ----------------- | --- | -------- | -------- | --- | --- | --- | --- | --- |
(cid:88) (cid:12) (cid:88) (cid:12) doneusingsequentialMonteCarlo(DelMoraletal.,2006;
| E I | (ξ  | )(cid:12)h =h1 | =E  | I   | (ξ )(cid:12)h | =h2 |     |     |     |     |     |
| --- | --- | -------------- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- |
ht−1 t (cid:12) k k ht−1 t (cid:12) k k Drovandietal.,2014),populationMonteCarlo(Rainforth,
|     |     | (cid:12) |     |     | (cid:12) |     |     |     |     |     |     |
| --- | --- | -------- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
| t=1 |     |          |     | t=1 |          |     |     |     |     |     |     |
2017),variationalinference(Fosteretal.,2019;2020),and
suchthattheEIGisunchangedunderpermutation. Further, Laplaceapproximation(Lewietal.,2009;Longetal.,2013).
| theoptimalpoliciesstartinginh1 |     |     |     | andh2 | arethesame. |     |     |     |     |     |     |
| ------------------------------ | --- | --- | --- | ----- | ----------- | --- | --- | --- | --- | --- | --- |
|                                |     |     | k   | k     |             |     |     |     |     |     |     |
Theestimationofthemutualinformationobjectiveateach
|     |     |     |     |     |     |     | step has been | performed | by nested Monte | Carlo | (Myung |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --------- | --------------- | ----- | ------ |
Thispermutationinvarianceisanimportantandwell-studied
etal.,2013;Vincent&Rainforth,2017),variationalbounds
propertyofmanymachinelearningproblems(Bloem-Reddy
&Teh,2019). Theknowledgethatasystemexhibitsper- (Fosteretal.,2019;2020), Laplaceapproximation(Lewi
etal.,2009),ratioestimation(Kleinegesseetal.,2020),and
mutationinvariancecanbeexploitedinneuralarchitecture
designtoenablesignificantweightsharing. Onecommon hybridmethods(Senarathneetal.,2020). Theoptimization
overdesignshasbeenperformedbyBayesianoptimization
approachispooling(Edwards&Storkey,2016;Zaheeretal.,
|                             |     |     |                       |     |     |     | (Foster et | al., 2019; Kleinegesse | et al., | 2020), | interacting |
| --------------------------- | --- | --- | --------------------- | --- | --- | --- | ---------- | ---------------------- | ------- | ------ | ----------- |
| 2017;Garneloetal.,2018a;b). |     |     | Thisinvolvessummingor |     |     |     |            |                        |         |        |             |
otherwisecombiningrepresentationsofmultipleinputsinto particlesystems(Amzaletal.,2006),simulatedannealing
(Mu¨ller,2005),utilizingregretbounds(Zhengetal.,2020),
asinglerepresentationthatisinvarianttotheirorder.
orbanditmethods(Rainforth,2017).
| Using this | idea, | we represent | the | history | h with | a fixed |     |     |     |     |     |
| ---------- | ----- | ------------ | --- | ------- | ------ | ------- | --- | --- | --- | --- | --- |
t
Thereareapproachesthatsimultaneouslyestimatethemu-
dimensionalrepresentationthatisformedbypoolingrepre-
sentationsofthedistinctdesign-outcomepairsofthehistory tualinformationandoptimizeit,usingasinglestochastic
|     |     |     |           |       |     |      | gradientprocedure.                                | Examplesincludeperturbationanalysis |     |     |     |
| --- | --- | --- | --------- | ----- | --- | ---- | ------------------------------------------------- | ----------------------------------- | --- | --- | --- |
|     |     |     | (cid:88)t |       |     |      | (Huan&Marzouk,2014),variationallowerbounds(Foster |                                     |     |     |     |
|     | R(h | ):= | E         | (ξ ,y | ),  | (17) |                                                   |                                     |     |     |     |
|     |     | t   | k=1       | φ1 k  | k   |      |                                                   |                                     |     |     |     |
etal.,2020),ormulti-levelMonteCarlo(Godaetal.,2020).
| whereE         | isaneuralnetworkencoderwithparametersφ |           |             |                |     |        |                                                  |     |     |     |     |
| -------------- | -------------------------------------- | --------- | ----------- | -------------- | --- | ------ | ------------------------------------------------ | --- | --- | --- | --- |
|                | φ1                                     |           |             |                |     | 1      | Somerecentworkhasfocusedspecificallyonmodelswith |     |     |     |     |
| to be learned. |                                        | Note that | this pooled | representation |     | is the |                                                  |     |     |     |     |
intractablelikelihoods(Hainyetal.,2016;Kleinegesse&
| same if | we reorder | the | labels 1,...,t. | By  | convention, | the |                                      |     |     |              |     |
| ------- | ---------- | --- | --------------- | --- | ----------- | --- | ------------------------------------ | --- | --- | ------------ | --- |
|         |            |     |                 |     |             |     | Gutmann,2020;Kleinegesseetal.,2020). |     |     | Otherworkhas |     |
sumofanemptysequenceis0.
soughttolearnanon-myopicstrategyfocusingonspecific
We then construct our design network to make deci- tractablecases(Huan&Marzouk,2016;Jiangetal.,2020).
| sionsbasedonthepooledrepresentationR(h |     |     |     |     | )bysetting |     |     |     |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
t
| π φ (h t )=F | φ2 (R(h   | t )),whereF | φ2         | isalearnedemitternet- |      |          | 6.Experiments |     |     |     |     |
| ------------ | --------- | ----------- | ---------- | --------------------- | ---- | -------- | ------------- | --- | --- | --- | --- |
| work. The    | trainable |             | parameters | are φ                 | = {φ | ,φ }. By |               |     |     |     |     |
|              |           |             |            |                       | 1    | 2        |               |     |     |     |     |
combiningsimplenetworksinawaythatissensitivetothe WenowcompareDADtoanumberofbaselinesacrossa
permutationinvarianceoftheproblem,wefacilitateparam- range of experimental design problems. We implement
etersharinginwhichthenetworkE isre-usedforeach DAD by extending PyTorch (Paszke et al., 2019) and
φ1
inputpairandforeachtimestept. Thisresultsinsignif- Pyro(Binghametal.,2018)toprovideanimplementation
icantlyimprovedperformancecomparedtonetworksthat thatisabstractedfromthespecificproblem.Codeispublicly
areforcedtolearntherelevantsymmetriesoftheproblem. availableathttps://github.com/ae-foster/dad.

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
|                                           | Lowerbound,L |     | Upperbound,U |     |            | 11.5                           |       |             |     |     |     |     |
| ----------------------------------------- | ------------ | --- | ------------ | --- | ---------- | ------------------------------ | ----- | ----------- | --- | --- | --- | --- |
| Method                                    |              | 30  |              |     | 30         | dnuob rewol noitamrofni lautuM | DAD   | Random      |     |     |     |     |
| Random                                    | 8.303±0.043  |     | 8.322±0.045  |     |            |                                | Fixed | Variational |     |     |     |     |
| Fixed                                     | 8.838±0.039  |     | 8.914±0.038  |     |            | 10.5                           |       |             |     |     |     |     |
| DAD                                       | 10.926±0.036 |     | 12.382±0.095 |     |            |                                |       |             |     |     |     |     |
| Variational                               | 8.776±0.143  |     | 9.064±0.187  |     |            | 9.5                            |       |             |     |     |     |     |
| Table1.UpperandlowerboundsonthetotalEIG,I |              |     |              |     | (π),forthe | 8.5                            |       |             |     |     |     |     |
30
locationfindingexperiment.Errorsindicate±1s.e.estimatedover
256(variational)or2048(others)rollouts.
7.5
|     |     |     |     |     |     |     | 25  | 26 27 28 | 29  | 30 31 | 32 33 | 34 35 |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | ----- | ----- | ----- |
Experiment sequence length, T'
| As our aim | is to adapt designs |     | in real-time, | we  | primarily |     |     |     |     |     |     |     |
| ---------- | ------------------- | --- | ------------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
comparetostrategiesthatarefastatdeploymenttime. The Figure2.Generalizing sequence length for the location finding
experiment.TheDADnetworkandthefixedstrategyweretrained
simplestbaselineisrandomdesign,whichselectsdesigns
|     |     |     |     |     |     | toperformT |     | = 30experiments, |     | whilstotherstrategiesdonot |     |     |
| --- | --- | --- | --- | --- | --- | ---------- | --- | ---------------- | --- | -------------------------- | --- | --- |
uniformlyatrandom.Thefixedbaselinecompletelyignores
theopportunityforadaptationandusesstaticdesigntolearn require pre-training. The fixed strategy cannot be generalized
|           |                   |             |     |        |         | tosequenceslongerthanitstrainingregime.   |     |     |     |     | WepresentsPCE |     |
| --------- | ----------------- | ----------- | --- | ------ | ------- | ----------------------------------------- | --- | --- | --- | --- | ------------- | --- |
| a fixed ξ | ,...,ξ before the | experiment. |     | We use | the SG- |                                           |     |     |     |     |               |     |
| 1         | T                 |             |     |        |         | estimateswitherrorbarscomputedasinTable1. |     |     |     |     |               |     |
BOEDapproachofFosteretal.(2020)withthePCEbound
| tooptimizethefixeddesignξ |     | 1:T | . Wealsocomparetotailor- |     |     |     |     |     |     |     |     |     |
| ------------------------- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
madeheuristicsforparticularmodelsasappropriate.
visualizedinFigure1(a).Hereournetworklearnsacomplex
|     |     |     |     |     |     | strategythatinitiallyexploresinaspiralpattern. |     |     |     |     |     | Onceit |
| --- | --- | --- | --- | --- | --- | ---------------------------------------------- | --- | --- | --- | --- | --- | ------ |
Similarlytothenotionoftheamortizationgapinamortized
detectsastrongsignal,multipleexperimentsareperformed
inference(Cremeretal.,2018),onemightinitiallyexpect
toadropinperformanceofDADcomparedtoconventional close together to refine knowledge of that location (note
|     |     |     |     |     |     | thehighdensityofevaluationsnearthesources). |     |     |     |     |     | Thefixed |
| --- | --- | --- | --- | --- | --- | ------------------------------------------- | --- | --- | --- | --- | --- | -------- |
(non-amortized)BOEDmethodsthatusethetraditionaliter-
ativeapproachof§2.1.Toassessthiswealsoconsiderusing design strategy, displayed in Figure 1(b) must choose all
|     |     |     |     |     |     | design | locations | up front, | leading | to  | an evenly | dispersed |
| --- | --- | --- | --- | --- | --- | ------ | --------- | --------- | ------- | --- | --------- | --------- |
theSG-BOEDapproachofFosteretal.(2020)inatradi-
|                                     |     |     |                    |     |     | strategy | that | cannot “hone | in” | on the | critical | areas, thus |
| ----------------------------------- | --- | --- | ------------------ | --- | --- | -------- | ---- | ------------ | --- | ------ | -------- | ----------- |
| tionaliterativemannertoapproximateπ |     |     | ,referringtothisas |     |     |          |      |              |     |        |          |             |
s
thevariationalbaseline,notingthisrequiressignificantrun- gatheringlessinformation.
timecomputation. WealsolookatseveraliterativeBOED Table1reportsupperandlowerboundsonI (π)foreach
T
baselinesthatarespecificallytailoredtotheexamplesthat
strategyandconfirmsthatDADsignificantlyoutperforms
wechoose(Vincent&Rainforth,2017;Kleinegesseetal.,
|     |     |     |     |     |     | all the | considered | baselines. |     | DAD is | also orders | of mag- |
| --- | --- | --- | --- | --- | --- | ------- | ---------- | ---------- | --- | ------ | ----------- | ------- |
2020). Perhapssurprisingly,wefindthatDADisnotonly nitude faster to deploy than the variational baseline, the
competitivecomparedtothesenon-amortizedmethods,but
otheradaptivemethod,withDADtaking0.0474±0.0003
oftenoutperformsthem. Thisisdiscussedin§7. secstomakeall30designdecisionsonalightweightCPU,
ThefirstperformancemetricthatwefocusonistotalEIG, comparedto8963secsforthevariationalmethod.
| I T (π). When | no direct | estimate | of I T | (π) is | available, |     |     |     |     |     |     |     |
| ------------- | --------- | -------- | ------ | ------ | ---------- | --- | --- | --- | --- | --- | --- | --- |
we estimate both the sPCE lower bound and sNMC up- Varying the Design Horizon In practical situations the
perbound. Wealsopresentthestandarderrortoindicate exactnumberofexperimentstoperformmaybeunknown.
howtheperformancevariesbetweendifferentexperiment Figure2indicatesthatourDADnetworkthatispretrained
realizations(rollouts). Wefurtherconsiderthedeployment to perform T = 30 experiments can generalize well to
|            |                 |                |     |         |            | perform | T(cid:48) | (cid:54)= 30 experiments |     | at deployment |     | time, still |
| ---------- | --------------- | -------------- | --- | ------- | ---------- | ------- | --------- | ------------------------ | --- | ------------- | --- | ----------- |
| time (i.e. | the time to run | the experiment |     | itself, | after pre- |         |           |                          |     |               |     |             |
training); a critical metric for our aims. Full experiment outperformingthebaselines,indicatingthatDADisrobust
| detailsaregiveninAppendixD. |     |     |     |     |     | tothelengthoftrainingsequences. |     |     |     |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- | --- | --- |
6.1.Locationfindingin2D
|     |     |     |     |     |     | TrainingStability |     | Toassessthestabilitybetweendiffer- |     |           |     |           |
| --- | --- | --- | --- | --- | --- | ----------------- | --- | ---------------------------------- | --- | --------- | --- | --------- |
|     |     |     |     |     |     | ent training      |     | runs, we trained                   | 16  | different | DAD | networks. |
InspiredbytheacousticenergyattenuationmodelofSheng
Computingthemeanandstandarderrorofthelowerbound
&Hu(2005),weconsidertheproblemoffindingtheloca-
onI T (π)overthese16runsgave10.91±0.014,andthe
tionsofmultiplehiddensourceswhicheachemitsasignal
matchingupperboundswere12.47±0.046.Weseethatthe
whoseintensityattenuatesaccordingtotheinverse-square
varianceacrossdifferenttrainingseedsismodest,indicating
law. Thetotalintensityisasuperpositionofthesesignals.
|     |     |     |     |     |     | that DAD | reaches | designs | of  | a similar | quality | each time. |
| --- | --- | --- | --- | --- | --- | -------- | ------- | ------- | --- | --------- | ------- | ---------- |
Thedesignproblemistochoosewheretomakeobservations
ComparingwithTable1,weseethatthenaturalvariability
ofthetotalsignaltolearnthelocationsofthesources.
acrossrollouts(i.e.differentθ)withasingleDADnetwork
WetrainaDADnetworktoperformT = 30experiments tends to be larger than the variance between the average
with K = 2 sources. The designs learned by DAD are performanceofdifferentDADnetworks.

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
Method Deploymenttime(s) (a) Frye (b) Badapted (c) DAD
Fryeetal.(2016) 0.0902±0.0003
Kirby(2009) N/A
25
Fixed N/A
DAD 0.0901±0.0007 0
Badapted 25.2679±0.1854
-25
1 10 20 1 10 20 1 10 20
Table2.DeploymenttimesforHyperbolicTemporalDiscounting Question number, t
methods.WepresentthetotaldesigntimeforT =20questions,
taking the mean and ±1 s.e. over 10 realizations. Tests were
conductedonalightweightCPU(seeAppendixD).
Method Lowerbound Upperbound
Fryeetal.(2016) 3.500±0.029 3.513±0.029
Kirby(2009) 1.861±0.008 1.864±0.009
Fixed 2.518±0.007 2.524±0.007
DAD 5.021±0.013 5.123±0.015
Badapted 4.454±0.016 4.536±0.018
Table3.Finallowerandupperbounds onthetotalinformation
I (π)fortheHyperbolicTemporalDiscountingexperiment.The
T
boundsarefinitesampleestimatesofL (π,L)andU (π,L)with
T T
L=5000.Theerrorsindicate±1s.e.overthesampledhistories.
6.2.Hyperbolictemporaldiscounting
Inpsychology,temporaldiscountingisthephenomenonthat
theutilitypeopleattributetoarewardtypicallydecreases
the longer they have to wait to receive it (Critchfield &
Kollins,2001; Green &Myerson, 2004). For example, a
participant might be willing to trade £90 today for £100
inamonth’stime,butnotfor£100inayear. Acommon
parametricmodelfortemporaldiscountinginhumansisthe
hyperbolicmodel(Mazur,1987);westudyaspecificform
ofthismodelproposedbyVincent(2016).
We design a sequence of T = 20 experiments, each tak-
ing the form of a binary question “Would you prefer £R
today, or£100inD days?” withdesignξ = (R,D)that
mustbechosenateachstage. Asrealapplicationsofthis
modelwouldinvolvehumanparticipants,theavailabletime
to choose designs is strictly limited. We consider DAD,
theaforementionedfixeddesignpolicy,andstrategiesthat
have been used specifically for experiments of this kind:
Kirby (2009), a human constructed fixed set of designs;
Fryeetal.(2016),aproblem-specificadaptivestrategy;and
Vincent&Rainforth(2017),apartiallycustomizedsequen-
tialBOEDmethod,calledBadapted,thatusespopulation
MonteCarlo(Cappe´ etal.,2004)toapproximatethepos-
terior distribution at each step and a bandit approach to
optimizetheEIGoverpossibledesigns.
Webeginbyinvestigatingthetimerequiredtodeployeach
ofthesemethods. AsshowninTable2,thenon-amortized
Badapted method takes the longest time, while for DAD,
thetotaldeploymenttimeislessthan0.1seconds—totally
imperceptibletoaparticipant.
eulav
deviecrep
ni
ecnereffiD
Response
£Rtoday
£100inDdays
Figure3.Anexampleofthedesignslearntbytwooftheproblem-
specificbaselinesandDAD.Weplotthedifferenceinperceived
valueofthetwopropositions“£Rtoday”and“£100inDdays”
for a certain participant, represented by a specific value of the
latentvariableθ.Adifferenceof0indicatesthattheparticipantis
indifferentbetweenthetwooffers.
Table3showstheperformanceofeachmethod. Weseethat
DADperformsbest,surpassingbespokedesignmethodsthat
havebeenproposedforthisproblem,includingBadapted
whichhasaconsiderablylargercomputationbudget. Figure
3 demonstrates how the designs learnt by DAD compare
qualitativelywiththetwomostcompetitiveproblem-specific
baselines. AswithBadapted,DADdesignsrapidlycluster
neartheindifferencepoint.
ThisexperimentdemonstratesthatDADcansuccessfully
amortizetheprocessofexperimentaldesigninarealappli-
cationsetting. Itoutperformssomeofthemostsuccessful
non-amortizedandhighlyproblem-specificapproacheswith
afractionofthecostduringtherealexperiment.
6.3.Deathprocess
We conclude with an example from epidemiology (Cook
etal.,2008)inwhichhealthyindividualsbecomeinfected
at rate θ. The design problem is to choose observations
times ξ > 0 at which to observe the number of infected
individuals: weselectT =4designssequentiallywithan
independentstochasticprocessobservedateachiteration.
We compare to our fixed and variational baselines, along
with the adaptive SeqBED approach of Kleinegesse et al.
(2020).
First,weexaminethecomputetimerequiredtodeployeach
methodforasinglerunofthesequentialexperiment. The
timesillustratedinTable4showthattheadaptivestrategy
learned by DAD can be deployed in under 0.01 seconds,
many orders of magnitude faster than the non-amortized
methods,withSeqBEDtakinghoursforonerollout.
Next, we estimate the objective I (π) by averaging the
T
information gain over simulated rollouts. The results in
Table4revealthatDADdesignsaresuperiortobothfixed
designandvariationaladaptivedesign,tendingtouncover
moreinformationaboutthelatentθacrossmanypossible
experimentaltrajectories.ForcomparisonwithSeqBED,we
wereunabletoperformsufficientrolloutstoobtainahigh

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
|        |     |                   |     |             | I (π) |          |     |     |        |                               |     |     |
| ------ | --- | ----------------- | --- | ----------- | ----- | -------- | --- | --- | ------ | ----------------------------- | --- | --- |
| Method |     | Deploymenttime(s) |     |             | T     |          |     |     |        | noitamrofni lautum latoT 2.80 |     |     |
|        |     |                   |     |             |       | 2        | ξ1  | DAD | Myopic |                               |     |     |
| Fixed  |     |                   | N/A | 2.023±0.007 |       |          | ξ2  | DAD | Myopic | 2.75                          |     |     |
| DAD    |     | 0.0051±12%        |     | 2.113±0.008 |       | ngiseD 1 |     |     |        |                               |     |     |
2.70
0
| Variational |     | 1935.0  | ± 2% | 2.076±0.034 |     |     |     |     |     |      |     |     |
| ----------- | --- | ------- | ---- | ----------- | --- | --- | --- | --- | --- | ---- | --- | --- |
|             |     |         |      |             |     | -1  |     |     |     | 2.65 |     |     |
| SeqBED*     |     | 25911.0 |      | 1.590       |     |     |     |     |     |      |     |     |
-2
2.60
|     |     |     |     |     |     |     | 0   | 5   | 10  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Table4.Total EIG I T (π) and deployment times for the Death Observation, y1 DAD Myopic
| Process. | WepresenttheEIG±1s.e. |     | over10,000rollouts(fixed |     |     |     |     |     |     |     |     |     |
| -------- | --------------------- | --- | ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
andDAD),500rollouts(variational)or*1rollout(SeqBED).The Figure4.1Dlocationfindingwith1source, T = 2. [Left]the
IG can be efficiently evaluated in this case (see Appendix D). design function, dashed lines correspond to the first design ξ ,
1
RuntimescomputedasperTable2. whichisindependentofy .[Right]I (π),thetotalEIG±1s.e.
|     |     |     |     |     |     |     |     |     | 1   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
qualityestimateofI (π). Instead,weconductedasingle forT = 1inisolation,butleadstoabetteroveralldesign
T
rolloutofeachmethodwithθ = 1.5fixed. Theresulting strategythatfocusesonsearchingthepositiveregimeξ >
2
|                                                      |     |     |     |     |     | ξ inthesecondexperiment. |     |     |     | Figure4[Right]confirmsthat |     |     |
| ---------------------------------------------------- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | -------------------------- | --- | --- |
| informationgainsforthisonerolloutwere:1.590(SeqBED), |     |     |     |     |     | 1                        |     |     |     |                            |     |     |
1.719(Variational),1.678(Fixed),1.779(DAD). thepolicylearnedbyDADachieveshighertotalEIGfrom
thetwostepexperimentthantheexactmyopicapproach.
7.Discussion
|     |     |     |     |     |     | LimitationsandFutureWork |     |     |     | ThepresentformofDAD |     |     |
| --- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | ------------------- | --- | --- |
InthispaperweintroducedDAD—anewmethodutilizing
stillpossessessomerestrictionsthatfutureworkmightlook
thepowerofdeeplearningtoamortizethecostofsequential
|                                                       |           |                      |     |       |             | to address. | Firstly,  | it  | requires     | the | likelihood  | model to be |
| ----------------------------------------------------- | --------- | -------------------- | --- | ----- | ----------- | ----------- | --------- | --- | ------------ | --- | ----------- | ----------- |
| BOED                                                  | and allow | adaptive experiments |     | to be | run in real |             |           |     |              |     |             |             |
|                                                       |           |                      |     |       |             | explicit,   | i.e. that | we  | can evaluate |     | the density | p(y |θ,ξ ). |
| time. InallexperimentsDADperformedsignificantlybetter |           |                      |     |       |             |             |           |     |              |     |             | t t         |
Secondly,itrequirestheexperimentstobeconditionallyin-
| thanbaselineswithacomparabledeploymenttime. |     |     |     |     | Further, |     |     |     |     |     |     |     |
| ------------------------------------------- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
(cid:81)T
|     |     |     |     |     |     | dependentgivenθ,i.e. |     |     | p(y | |θ,ξ | )=  | p(y |θ,ξ ), |
| --- | --- | --- | --- | --- | --- | -------------------- | --- | --- | --- | ---- | --- | ----------- |
DADshowedcompetitiveperformanceagainstconventional 1:T 1:T t=1 t t
|     |     |     |     |     |     | which | may not | be the | case | for, e.g. | time | series models. |
| --- | --- | --- | --- | --- | --- | ----- | ------- | ------ | ---- | --------- | ---- | -------------- |
BOEDapproachesthatdonotuseamortization,butmake
|     |     |     |     |     |     | Thirdly,itrequiresthedesignsthemselves,ξ |     |     |     |     |     | t ,tobecontin- |
| --- | --- | --- | --- | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | -------------- |
costlycomputationsateachstageoftheexperiment.
|     |     |     |     |     |     | uoustoallowforgradient-basedoptimization. |     |     |     |     |     | Onanother |
| --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --------- |
Surprisingly,wefoundDADwasoftenabletooutperform note, DAD’suseofapolicytomakedesigndecisionses-
thesenon-amortizedapproachesdespiteusingatinyfraction
|     |     |     |     |     |     | tablishes | a critical | link | between | experimental |     | design and |
| --- | --- | --- | --- | --- | --- | --------- | ---------- | ---- | ------- | ------------ | --- | ---------- |
oftheresourcesatdeploymenttime.Wesuggesttworeasons model-based reinforcement learning (Sekar et al., 2020).
| forthis. | Firstly, | conventionalmethodsmustapproximate |     |     |     |     |     |     |     |     |     |     |
| -------- | -------- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ThoughDADisdistinctinseveralimportantways(e.g.the
theposterior p(θ|h t ) ateach stage. Ifthis approximation lackofobservedrewards),investigatingtheselinksfurther
is poor, the resulting design optimization will yield poor mightprovideaninterestingavenueforfuturework.
resultsregardlessoftheEIGoptimizationapproachchosen.
Carefultuningoftheposteriorapproximationcouldalleviate
|     |     |     |     |     |     | Conclusions |     | DADrepresentsanewconceptionofadap- |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----------- | --- | ---------------------------------- | --- | --- | --- | --- |
this,butwouldincreasecomputationaltimefurtheranditis
tiveexperimentationthatfocusesonlearningadesignpolicy
| difficulttodothisintherequiredautomatedmanner. |     |     |     |     | DAD |     |     |     |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
networkoffline,thendeployingitduringtheliveexperiment
sidestepsthisproblemaltogetherbyeliminatingtheneed
|     |     |     |     |     |     | toquicklymakeadaptivedesigndecisions. |     |     |     |     |     | Thismarksade- |
| --- | --- | --- | --- | --- | --- | ------------------------------------- | --- | --- | --- | --- | --- | ------------- |
fordirectlyapproximatingaposteriordistribution.
parturefromthewell-wornpathofmyopicadaptiveBOED
Secondly,thepolicylearntbyDADhasthepotentialtobe (Sec.2),eliminatingtheneedtoestimateintermediatepos-
non-myopic: itdoesnotchooseadesignthatisoptimalfor teriordistributionsoroptimizeoverdesignsduringthelive
thecurrentexperimentinisolation,buttakesintoaccount experimentitself; itrepresentsthefirstapproachtoallow
thefactthattherearemoreexperimentstobeperformedin adaptiveBOEDtoberuninreal-timeforgeneralproblems.
thefuture.Wecanseethisinpracticeinasimpleexperiment Assuch,webelieveitmaybebeneficialtopractitionersin
usingthelocationfindingexamplewithonesourcein1D anumberoffields,fromonlinesurveystoclinicaltrials.
| withpriorθ | ∼N(0,1)andwithT |     | =2steps. |     | Thissetting |     |     |     |     |     |     |     |
| ---------- | --------------- | --- | -------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
is simple enough to compute the exact one-step optimal Acknowledgements
| designvianumericalintegration. |     |     | Figure4[Left]showsthe |     |     |     |     |     |     |     |     |     |
| ------------------------------ | --- | --- | --------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
designfunctionlearntbyDADalongsidetheexactoptimal AF gratefully acknowledges funding from EPSRC grant
myopicdesign. Theoptimalmyopicstrategyfort = 1is no.EP/N509711/1. DRIissupportedbyEPSRCthrough
to sample at the prior mean ξ = 0. At time t = 2 the the Modern Statistics and Statistical Machine Learning
1
myopicstrategyselectsapositiveornegativedesignwith (StatML)CDTprogramme, grantno.EP/S023151/1. AF
equalprobability. Incontrast,thepolicylearntbyDADis wouldliketothankMartinJankowiakandAdamGolinski
tosampleatξ ≈−0.4,whichdoesnotoptimizetheEIG forhelpfuldiscussionsaboutamortizingBOED.
1

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
References Edwards,H.andStorkey,A. Towardsaneuralstatistician.
arXivpreprintarXiv:1606.02185,2016.
| Amzal, | B., Bois, | F. Y., | Parent, | E., | and | Robert, | C. P. |     |     |     |     |     |     |     |
| ------ | --------- | ------ | ------- | --- | --- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- |
Bayesian-optimal design via interacting particle sys- Evans, J.R.andMathur, A. Thevalueofonlinesurveys.
tems. Journal of the American Statistical association, Internetresearch,2005.
101(474):773–785,2006.
Foster,A.,Jankowiak,M.,Bingham,E.,Horsfall,P.,Teh,
Angelova,J.A. Onmomentsofsamplemeanandvariance. Y. W., Rainforth, T., and Goodman, N. Variational
Int.J.PureAppl.Math,79(1):67–85,2012. BayesianOptimalExperimentalDesign. InAdvancesin
|     |     |     |     |     |     |     |     | Neural | Information | Processing |     | Systems | 32, |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ----------- | ---------- | --- | ------- | --- | --- |
pp. 14036–
Baydin,A.G.,Pearlmutter,B.A.,Radul,A.A.,andSiskind,
14047.CurranAssociates,Inc.,2019.
| J.M. | Automaticdifferentiationinmachinelearning: |     |     |     |     |     | a   |     |     |     |     |     |     |     |
| ---- | ------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
survey. Journalofmachinelearningresearch,18,2018. Foster,A.,Jankowiak,M.,O’Meara,M.,Teh,Y.W.,and
|          |           |     |                |     |                |     |     | Rainforth,T.                          |     | Aunifiedstochasticgradientapproachto |     |     |             |     |
| -------- | --------- | --- | -------------- | --- | -------------- | --- | --- | ------------------------------------- | --- | ------------------------------------ | --- | --- | ----------- | --- |
| Bingham, | E., Chen, | J.  | P., Jankowiak, |     | M., Obermeyer, |     | F., |                                       |     |                                      |     |     |             |     |
|          |           |     |                |     |                |     |     | designingbayesian-optimalexperiments. |     |                                      |     |     | volume108of |     |
Pradhan,N.,Karaletsos,T.,Singh,R.,Szerlip,P.,Hors-
|                         |     |     |     |       |                    |     |     | Proceedings | of  | Machine | Learning |     | Research, | pp. 2959– |
| ----------------------- | --- | --- | --- | ----- | ------------------ | --- | --- | ----------- | --- | ------- | -------- | --- | --------- | --------- |
| fall,P.,andGoodman,N.D. |     |     |     | Pyro: | Deepuniversalprob- |     |     |             |     |         |          |     |           |           |
2969,Online,26–28Aug2020.PMLR.
| abilistic | programming. |     | Journal | of  | Machine | Learning |     |     |     |     |     |     |     |     |
| --------- | ------------ | --- | ------- | --- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Research,2018. Frye,C.C.,Galizio,A.,Friedel,J.E.,DeHart,W.B.,and
|              |     |     |         |     |               |     |      | Odum,                       | A. L. | Measuring | delay | discounting         |     | in humans |
| ------------ | --- | --- | ------- | --- | ------------- | --- | ---- | --------------------------- | ----- | --------- | ----- | ------------------- | --- | --------- |
| Bloem-Reddy, | B.  | and | Teh, Y. | W.  | Probabilistic |     | sym- |                             |       |           |       |                     |     |           |
|              |     |     |         |     |               |     |      | usinganadjustingamounttask. |       |           |       | JoVE(JournalofVisu- |     |           |
metry and invariant neural networks. arXiv preprint alizedExperiments),(107):e53584,2016.
arXiv:1901.06082,2019.
Garnelo,M.,Rosenbaum,D.,Maddison,C.J.,Ramalho,T.,
| Cappe´, | O., Guillin, | A., | Marin, | J.-M., | and | Robert, | C. P. |     |     |     |     |     |     |     |
| ------- | ------------ | --- | ------ | ------ | --- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- |
Saxton,D.,Shanahan,M.,Teh,Y.W.,Rezende,D.J.,and
| Populationmontecarlo. |     |     | JournalofComputationaland |     |     |     |     |           |                             |     |     |     |               |     |
| --------------------- | --- | --- | ------------------------- | --- | --- | --- | --- | --------- | --------------------------- | --- | --- | --- | ------------- | --- |
|                       |     |     |                           |     |     |     |     | Eslami,S. | Conditionalneuralprocesses. |     |     |     | arXivpreprint |     |
GraphicalStatistics,13(4):907–929,2004. arXiv:1807.01613,2018a.
Chaloner,K.andVerdinelli,I. Bayesianexperimentalde- Garnelo, M., Schwarz, J., Rosenbaum, D., Viola, F.,
| sign:       | Areview.    | StatisticalScience,pp.273–304,1995. |              |           |          |            |     |                                    |                                      |     |            |     |             |        |
| ----------- | ----------- | ----------------------------------- | ------------ | --------- | -------- | ---------- | --- | ---------------------------------- | ------------------------------------ | --- | ---------- | --- | ----------- | ------ |
|             |             |                                     |              |           |          |            |     | Rezende,D.J.,Eslami,S.,andTeh,Y.W. |                                      |     |            |     | Neuralpro-  |        |
|             |             |                                     |              |           |          |            |     | cesses.                            | arXivpreprintarXiv:1807.01622,2018b. |     |            |     |             |        |
| Cook, A.    | R., Gibson, | G.                                  | J., and      | Gilligan, | C.       | A. Optimal |     |                                    |                                      |     |            |     |             |        |
| observation | times       | in                                  | experimental |           | epidemic | processes. |     |                                    |                                      |     |            |     |             |        |
|             |             |                                     |              |           |          |            |     | Gelman,                            | A., Carlin,                          | J.  | B., Stern, | H.  | S., Dunson, | D. B., |
Biometrics,64(3):860–868,2008. Vehtari, A., and Rubin, D. B. Bayesian data analysis.
ChapmanandHall/CRC,2013.
| Cremer,  | C., Li,        | X., andDuvenaud, |               | D.  | Inferencesubopti- |     |        |           |           |     |             |     |             |      |
| -------- | -------------- | ---------------- | ------------- | --- | ----------------- | --- | ------ | --------- | --------- | --- | ----------- | --- | ----------- | ---- |
| mality   | in variational |                  | autoencoders. |     | In Proceedings    |     | of     |           |           |     |             |     |             |      |
|          |                |                  |               |     |                   |     |        | Goda, T., | Hironaka, | T., | and Kitade, |     | W. Unbiased | mlmc |
| the 35th | International  |                  | Conference    |     | on Machine        |     | Learn- |           |           |     |             |     |             |      |
stochasticgradient-basedoptimizationofbayesianexper-
ing,volume80ofProceedingsofMachineLearningRe- imentaldesigns. arXivpreprintarXiv:2005.08414,2020.
search,pp.1078–1086.PMLR,2018.
|              |       |              |     |       |          |           |     | Gonza´lez,J.,Osborne,M.,andLawrence,N.  |     |     |     |     | Glasses:     | Re- |
| ------------ | ----- | ------------ | --- | ----- | -------- | --------- | --- | --------------------------------------- | --- | --- | --- | --- | ------------ | --- |
| Critchfield, | T. S. | and Kollins, |     | S. H. | Temporal | discount- |     |                                         |     |     |     |     |              |     |
|              |       |              |     |       |          |           |     | lievingthemyopiaofbayesianoptimisation. |     |     |     |     | InArtificial |     |
ing: Basicresearchandtheanalysisofsociallyimportant IntelligenceandStatistics,pp.790–799.PMLR,2016.
| behavior. | Journal | of  | applied | behavior | analysis, |     | 34(1): |     |     |     |     |     |     |     |
| --------- | ------- | --- | ------- | -------- | --------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
101–122,2001. Green, L. and Myerson, J. A discounting framework for
|                                   |     |     |     |     |                 |     |     | choicewithdelayedandprobabilisticrewards. |     |     |     |     |     | Psycho- |
| --------------------------------- | --- | --- | --- | --- | --------------- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | ------- |
| DelMoral,P.,Doucet,A.,andJasra,A. |     |     |     |     | Sequentialmonte |     |     |                                           |     |     |     |     |     |         |
logicalbulletin,130(5):769,2004.
| carlosamplers. |     | JournaloftheRoyalStatisticalSociety: |     |     |     |     |     |                                       |     |     |     |     |             |     |
| -------------- | --- | ------------------------------------ | --- | --- | --- | --- | --- | ------------------------------------- | --- | --- | --- | --- | ----------- | --- |
|                |     |                                      |     |     |     |     |     | Hainy,M.,Drovandi,C.C.,andMcGree,J.M. |     |     |     |     | Likelihood- |     |
SeriesB(StatisticalMethodology),68(3):411–436,2006.
freeextensionsforbayesiansequentiallydesignedexperi-
Drovandi, C. C., McGree, J. M., and Pettitt, A. N. A se- ments. InKunert,J.,Mu¨ller,C.H.,andAtkinson,A.C.
quentialmontecarloalgorithmtoincorporatemodelun- (eds.), mODa11-AdvancesinModel-OrientedDesign
certaintyinbayesiansequentialdesign. JournalofCom- andAnalysis, pp.153–161.SpringerInternationalPub-
| putationalandGraphicalStatistics,23(1):3–24,2014. |     |     |     |     |     |     |     | lishing,2016. |     |     |     |     |     |     |
| ------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- |
Dushenko,S.,Ambal,K.,andMcMichael,R.D. Sequential Huan,X.andMarzouk,Y. Gradient-basedstochasticopti-
bayesianexperimentdesignforopticallydetectedmag- mizationmethodsinbayesianexperimentaldesign. In-
netic resonance of nitrogen-vacancy centers. Physical ternationalJournalforUncertaintyQuantification,4(6),
| ReviewApplied,14(5):054036,2020. |     |     |     |     |     |     |     | 2014. |     |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
Huan,X.andMarzouk,Y.M. Sequentialbayesianoptimal Mohamed, S., Rosca, M., Figurnov, M., and Mnih, A.
experimentaldesignviaapproximatedynamicprogram- Monte carlo gradient estimation in machine learning.
ming. arXivpreprintarXiv:1604.08320,2016. Journal of Machine Learning Research, 21(132):1–62,
2020.
| Jiang,S.,Chai,H.,Gonzalez,J.,andGarnett,R. |     |     | Binoculars |     |     |     |     |
| ------------------------------------------ | --- | --- | ---------- | --- | --- | --- | --- |
forefficient,nonmyopicsequentialexperimentaldesign. Mu¨ller,P. Simulationbasedoptimaldesign. Handbookof
In International Conference on Machine Learning, pp. Statistics,25:509–518,2005.
4794–4803.PMLR,2020.
|     |     |     |     | Myung,J.I.,Cavagnaro,D.R.,andPitt,M.A. |     |     | Atutorialon |
| --- | --- | --- | --- | -------------------------------------- | --- | --- | ----------- |
Kingma,D.P.andBa,J. Adam: Amethodforstochastic adaptivedesignoptimization. Journalofmathematical
optimization. arXivpreprintarXiv:1412.6980,2014. psychology,57(3-4):53–67,2013.
Kingma,D.P.andWelling,M. Auto-encodingvariational Nowozin, S. Debiasing evidence approximations: On
Bayes. InICLR,2014. importance-weighted autoencoders and jackknife vari-
|     |     |     |     | ationalinference. | InInternationalConferenceonLearn- |     |     |
| --- | --- | --- | --- | ----------------- | --------------------------------- | --- | --- |
Kirby,K.N. One-yeartemporalstabilityofdelay-discount ingRepresentations,2018.
| rates. Psychonomic | bulletin | & review, 16(3):457–462, |     |                          |     |                           |     |
| ------------------ | -------- | ------------------------ | --- | ------------------------ | --- | ------------------------- | --- |
| 2009.              |          |                          |     | Pasek,J.andKrosnick,J.A. |     | Optimizingsurveyquestion- |     |
nairedesigninpoliticalscience.InTheOxfordhandbook
Kleinegesse,S.andGutmann,M. Bayesianexperimental ofAmericanelectionsandpoliticalbehavior.2010.
| design for implicit | models | by mutual information | neu- |     |     |     |     |
| ------------------- | ------ | --------------------- | ---- | --- | --- | --- | --- |
ralestimation. InProceedingsofthe37thInternational Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J.,
Conference on Machine Learning, Proceedings of Ma- Chanan,G.,Killeen,T.,Lin,Z.,Gimelshein,N.,Antiga,
chineLearningResearch,pp.5316–5326.PMLR,2020. L.,Desmaison,A.,Kopf,A.,Yang,E.,DeVito,Z.,Raison,
URLhttp://proceedings.mlr.press/v119/ M., Tejani, A., Chilamkurthy, S., Steiner, B., Fang, L.,
kleinegesse20a.html. Bai, J., and Chintala, S. Pytorch: An imperative style,
|     |     |     |     | high-performance | deep | learning library. | In Advances |
| --- | --- | --- | --- | ---------------- | ---- | ----------------- | ----------- |
Kleinegesse,S.,Drovandi,C.,andGutmann,M.U. Sequen- inNeuralInformationProcessingSystems32,pp.8024–
tialbayesianexperimentaldesignforimplicitmodelsvia 8035.CurranAssociates,Inc.,2019.
| mutual information. | arXiv | preprint arXiv:2003.09379, |     |            |                                         |                      |         |
| ------------------- | ----- | -------------------------- | --- | ---------- | --------------------------------------- | -------------------- | ------- |
| 2020.               |       |                            |     | Poole, B., | Ozair, S., van                          | den Oord, A., Alemi, | A., and |
|                     |       |                            |     | Tucker,G.  | Onvariationalboundsofmutualinformation. |                      |         |
Kruschke,J. Doingbayesiandataanalysis: Atutorialwith In International Conference on Machine Learning, pp.
| r,jags,andstan. | 2014. |     |     | 5171–5180,2019. |     |     |     |
| --------------- | ----- | --- | --- | --------------- | --- | --- | --- |
Lewi,J.,Butera,R.,andPaninski,L. Sequentialoptimal AutomatingInference,Learning,andDesign
Rainforth,T.
designofneurophysiologyexperiments. NeuralCompu- usingProbabilisticProgramming.PhDthesis,University
| tation,21(3):619–687,2009. |                                    |     |     | ofOxford,2017. |     |     |     |
| -------------------------- | ---------------------------------- | --- | --- | -------------- | --- | --- | --- |
| Lindley,D.V.               | Onameasureoftheinformationprovided |     |     |                |     |     |     |
Rainforth,T.,Cornish,R.,Yang,H.,Warrington,A.,and
byanexperiment.TheAnnalsofMathematicalStatistics, Wood,F. Onnestingmontecarloestimators. InInterna-
pp.986–1005,1956. tionalConferenceonMachineLearning,pp.4267–4276.
PMLR,2018.
| Long, Q., Scavino, | M., Tempone, | R., and Wang, | S. Fast |     |     |     |     |
| ------------------ | ------------ | ------------- | ------- | --- | --- | --- | --- |
estimation of expected information gains for Bayesian Robbins, H. and Monro, S. A stochastic approximation
experimentaldesignsbasedonLaplaceapproximations. method. Theannalsofmathematicalstatistics,pp.400–
| ComputerMethodsinAppliedMechanicsandEngineer- |     |     |     | 407,1951. |     |     |     |
| --------------------------------------------- | --- | --- | --- | --------- | --- | --- | --- |
ing,259:24–39,2013.
|     |     |     |     | Ryan, E.G., | Drovandi, C.C., | McGree, J.M., | andPettitt, |
| --- | --- | --- | --- | ----------- | --------------- | ------------- | ----------- |
Lyu,J.,Wang,S.,Balius,T.E.,Singh,I.,Levit,A.,Moroz, A.N. Areviewofmoderncomputationalalgorithmsfor
Y. S., OMeara, M. J., Che, T., Algaa, E., Tolmachova, bayesianoptimaldesign.InternationalStatisticalReview,
K.,etal. Ultra-largelibrarydockingfordiscoveringnew 84(1):128–154,2016.
| chemotypes. | Nature,566(7743):224,2019. |     |     |     |     |     |     |
| ----------- | -------------------------- | --- | --- | --- | --- | --- | --- |
Sekar,R.,Rybkin,O.,Daniilidis,K.,Abbeel,P.,Hafner,D.,
Mazur,J.E. Anadjustingprocedureforstudyingdelayed andPathak,D. Planningtoexploreviaself-supervised
reinforcement. Commons, ML.; Mazur, JE.; Nevin, JA, worldmodels. InInternationalConferenceonMachine
| pp.55–73,1987. |     |     |     | Learning,pp.8583–8592.PMLR,2020. |     |     |     |
| -------------- | --- | --- | --- | -------------------------------- | --- | --- | --- |

DeepAdaptiveDesign:AmortizingSequentialBayesianExperimentalDesign
Senarathne, S., Drovandi, C., and McGree, J. A laplace-
basedalgorithmforbayesianadaptivedesign. Statistics
andComputing,30(5):1183–1208,2020.
Sheng, X. and Hu, Y. H. Maximum likelihood multiple-
sourcelocalizationusingacousticenergymeasurements
with wireless sensor networks. IEEE Transactions on
SignalProcessing,2005. ISSN1053587X. doi:10.1109/
TSP.2004.838930.
Stuhlmu¨ller, A., Taylor, J., and Goodman, N. Learning
stochastic inverses. In Advances in neural information
processingsystems,pp.3048–3056,2013.
Tucker, G., Mnih, A., Maddison, C. J., Lawson, D., and
Sohl-Dickstein,J. Rebar: Low-variance,unbiasedgradi-
entestimatesfordiscretelatentvariablemodels. arXiv
preprintarXiv:1703.07370,2017.
van den Oord, A., Li, Y., and Vinyals, O. Representa-
tionlearningwithcontrastivepredictivecoding. arXiv
preprintarXiv:1807.03748,2018.
Vanlier, J., Tiemann, C. A., Hilbers, P. A., and van Riel,
N.A.ABayesianapproachtotargetedexperimentdesign.
Bioinformatics,28(8):1136–1142,2012.
Vincent, B. T. Hierarchical bayesian estimation and hy-
pothesis testing for delay discounting tasks. Behavior
researchmethods,48(4):1608–1620,2016.
Vincent, B.T.andRainforth, T. TheDARCtoolbox: au-
tomated,flexible,andefficientdelayedandriskychoice
experimentsusingbayesianadaptivedesign. 2017.
Williams, R. J. Simple statistical gradient-following al-
gorithmsforconnectionistreinforcementlearning. Ma-
chineLearning,1992. ISSN0885-6125. doi: 10.1007/
bf00992696.
Zaheer, M., Kottur, S., Ravanbakhsh, S., Poczos, B.,
Salakhutdinov, R., and Smola, A. Deep sets. arXiv
preprintarXiv:1703.06114,2017.
Zheng, S., Pacheco, J., and Fisher, J. A robust approach
tosequentialinformationtheoreticplanning. InInterna-
tionalConferenceonMachineLearning,pp.5941–5949,
2018.
Zheng,S.,Hayden,D.,Pacheco,J.,andFisherIII,J.W. Se-
quentialbayesianexperimentaldesignwithvariablecost
structure. Advances in Neural Information Processing
Systems,33,2020.