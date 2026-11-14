| Confounding-Robust              |     |     |     | Policy |                                 | Improvement |     |     |
| ------------------------------- | --- | --- | --- | ------ | ------------------------------- | ----------- | --- | --- |
| NathanKallus                    |     |     |     |        |                                 | AngelaZhou  |     |     |
| CornellUniversityandCornellTech |     |     |     |        | CornellUniversityandCornellTech |             |     |     |
| NewYork,NY                      |     |     |     |        |                                 | NewYork,NY  |     |     |
| kallus@cornell.edu              |     |     |     |        | az434@cornell.edu               |             |     |     |
Abstract
Westudytheproblemoflearningpersonalizeddecisionpoliciesfromobservational
datawhileaccountingforpossibleunobservedconfoundinginthedata-generating
| process. Unlike                                     |                        | previous       | approaches    | that           | assume       | unconfoundedness, |                  | i.e., no     |
| --------------------------------------------------- | ---------------------- | -------------- | ------------- | -------------- | ------------ | ----------------- | ---------------- | ------------ |
| unobserved                                          | confounders            |                | affected      | both treatment | assignment   |                   | and outcomes,    | we           |
| calibrate policy                                    | learning               |                | for realistic | violations     | of this      | unverifiable      |                  | assumption   |
| with uncertainty                                    |                        | sets motivated |               | by sensitivity | analysis     | in causal         | inference.       | Our          |
| framework                                           | for confounding-robust |                |               | policy         | improvement  | optimizes         | the              | minimax      |
| regret of a                                         | candidate              | policy         | against       | a baseline     | or reference |                   | “status          | quo” policy, |
| overanuncertaintysetaroundnominalpropensityweights. |                        |                |               |                |              |                   | Weprovethatifthe |              |
uncertaintysetiswell-specified,robustpolicylearningcandonoworsethanthe
| baseline,andonlyimproveifthedatasupportsit. |     |     |     |     | Wecharacterizetheadversarial |     |     |     |
| ------------------------------------------- | --- | --- | --- | --- | ---------------------------- | --- | --- | --- |
subproblemanduseefficientalgorithmicsolutionstooptimizeoverparametrized
| spacesofdecisionpoliciessuchaslogistictreatmentassignment. |     |     |     |     |     |     | Weassessour |     |
| ---------------------------------------------------------- | --- | --- | --- | --- | --- | --- | ----------- | --- |
methodsonsyntheticdataandalargeclinicaltrial,demonstratingthatconfounded
selectioncanhinderpolicylearningandleadtounwarrantedharm,whileourrobust
approachguaranteessafetyandfocusesonwell-evidencedimprovement.
1 Introduction
Theproblemoflearningpersonalizeddecisionpoliciestostudy“whatworksandforwhom”inareas
suchasmedicineande-commerceoftenendeavorstodrawinsightsfromobservationaldata,since
datafromrandomizedexperimentsmaybescarceandcostlyorunethicaltoacquire[12,3,30,6,
13]. TheseandotherapproachesfordrawingconclusionsfromobservationaldataintheNeyman-
Rubinpotentialoutcomesframeworkgenerallyappealtomethodologiessuchasinverse-propensity
weighting,matching,andbalancing,whichcompareoutcomesacrossgroupsconstructedsuchthat
assignmentisalmostasifatrandom[23]. Thesemethodsrelyonthecontroversialassumptionof
unconfoundedness,whichrequiresthatthedataaresufficientlyinformativeoftreatmentassignment
suchthatnounobservedconfoundersjointlyaffecttreatmentassignmentandindividualresponse[24].
Thiskeyassumptionmaybemadetoholdexantebydirectlycontrollingthetreatmentassignment
policy as sometimes done in online advertising [4], but in other domains of key interest such as
personalizedmedicinewhereelectronicmedicalrecords(EMRs)areincreasinglybeinganalyzedex
post,unconfoundednessmaynevertrulyholdinfact.
Assumingunconfoundedness,alsocalledignorability,conditionalexogeneity,orselectiononobserv-
ables,iscontroversialbecauseitisfundamentallyunverifiablesincethecounterfactualdistribution
isnotidentifiedfromthedata,thusrenderinganyinsightsfromobservationalstudiesvulnerableto
thisfundamentalcritique[11]. Ifthedataistrulyunconfounded,itwouldbeknownbyconstruction
becauseitwouldcomefromanRCTorloggedbandit;anydatawhoseunconfoundednessisuncertain
mustbeconfoundedtosomeextent. Thegrowingavailabilityofricherobservationaldatasuchas
foundinEMRsrendersunconfoundednessmoreplausible,yetitstillmayneverbefullysatisfiedin
practice. Becauseunconfoundednessmayfailtohold,existingpolicylearningmethodsthatassume
itcanleadtopersonalizeddecisionpoliciesthatseektoexploitindividual-leveleffectsthatarenot
32ndConferenceonNeuralInformationProcessingSystems(NeurIPS2018),Montréal,Canada.

reallythere,mayintervenewherenotnecessary,andmayinfactleadtonetharmratherthannet
good. Suchdangersconstituteobviousimpedimentstotheuseofpolicylearningtoenhancedecision
makinginsuchsensitiveapplicationsasmedicine,publicpolicy,andcivics.
To address this deficiency, in this paper we develop a framework for robust policy learning and
improvementthatcanensurethatapersonalizeddecisionpolicyderivedfromobservationaldata,
whichinevitablymayhavesomeunobservedconfounding,doesnoworsethanacurrentpolicysuchas
thestandardofcareandinfactdoesbetterifthedatacanindeedsupportit. Wedosobyrecognizing
andaccountingforthepotentialconfoundinginthedataandrequirethatthelearnedpolicyimprove
uponabaselinenomatterthedirectionofconfounding. Thus,wecalibratepersonalizeddecision
policiestoaddresssensitivitytorealisticviolationsoftheunconfoundednessassumption. Forthe
purposesofinformingreliableandpersonalizeddecision-makingthatleveragesmodernmachine
learning,pointidentificationofindividual-levelcausaleffects,whichpreviousapproachesrelyon,
maynotbeatallnecessaryforsuccess,butaccountingforthelackofidentificationis.
Functionally,ourapproachistooptimizeapolicytoachievethebestworst-caseimprovementrelative
to a baseline treatment assignment policy such as treat all or treat none, where the improvement
ismeasuredusingaweightedaverageofoutcomesandweightstakevaluesinanuncertaintyset
aroundthenominalinversepropensityweights(IPW).ThisgeneralizesthepopularclassofIPW-
basedapproachestopolicylearning,whichoptimizeanunbiasedestimatorforpolicyvalueunder
unconfoundedness[15,28,27]. Unlikestandardapproaches,inourapproachthechoiceofbaseline
ismaterialandchangestheresultingpolicychosenbyourmethod. Thisframingsupportsreliable
decision-makinginpractice,asoftenapractitionerisseekingevidenceofsubstantialimprovement
uponthestandardofcareoradefaultoption,and/ortheinterventionunderconsiderationintroduces
riskoftoxicityoradverseeffectsandshouldnotbeappliedwithoutstrongevidence.
Ourcontributionsareasfollows: weprovideaframeworkforperformingpolicyimprovementwhich
is robust in the face of unobserved confounding. Our framework allows for the specification of
data-drivenuncertaintysets,basedonthesensitivityparameter�describingapointwisemultiplica-
tivebound,aswellasallowingforaglobaluncertaintybudgetwhichrestrictsthetotaldeviation
proportionallytothemaximal` discrepancybetweenthetruepropensitiesandnominalpropensities.
1
Leveragingtheoptimizationstructureoftherobustsubproblem,weprovidealgorithmsforperforming
policyoptimization. Weassessperformanceonasyntheticexampleaswellasalargeclinicaltrial.
2 ProblemStatementandPreliminaries
Weassumetheobservationaldataconsistsoftuplesofrandomvariables (X ,T ,Y ):i=1,...,n ,
i i i
{ }
comprising of covariates X , assigned treatment T 1,1 , and real-valued outcomes
i i
2X 2 {� }
Y
i
R. UsingtheNeyman-Rubinpotentialoutcomesframework,weletY
i
( 1)andY
i
(1)denote
2 �
thepotentialoutcomesofapplyingtreatment 1and1,respectively. Weassumethattheobserved
�
outcomeispotentialoutcomefortheobservedtreatment,Y =Y (T ),encapsulatingnon-interference
i i i
and consistency, also known as SUTVA [25]. We also use the convention that the outcomes Y
i
correspondstolossessothatloweroutcomesarebetter.
Weconsiderevaluatingandlearninga(randomized)treatmentassignmentpolicymappingcovariates
to the probability of assigining treatment, ⇡ : [0,1]. We focus on a policy class ⇡ of
X! 2F
restrictedcomplexity. Examplesincludelinearpolicies⇡
�
(X)=I[�|x],logisticpolicies⇡
�
(X)=
�(�|x) where �(z) = 1/(1+e
�
z), or decision trees of a bounded certain depth. We allow the
candidatepolicy⇡tobeeitherdeterministicorstochastic,anddenotetherandomvariableindicating
therealizationoftreatmentassignmentforsomeX tobeaBernoullirandomvariableZ⇡ suchthat
i i
⇡(X )=Pr[Z⇡ =1 X ].
i i | i
Thegoalofpolicyevaluationistoassessthepolicyvalue,
V(⇡)=E[Y(Z⇡)]=E[⇡(X
i
)Y(1)+(1 ⇡(X
i
))Y( 1)],
� �
thepopulationaverageoutcomeinducedbythepolicy⇡. Theproblemofpolicyoptimizationseeks
tofindthebestsuchpolicyovertheparametrizedfunctionclass . Bothofthesetasksarehindered
F
byresidualconfoundingsincethenV(⇡)cannotactuallybeidentifiedfromthedata.
Motivatedbythesensitivitymodelin[22]andwithoutlossofgenerality,weassumethatthereisan
additionalbutunobservedcovariateU suchthatunconfoundednesswouldholdifweweretocontrol
i
for both X
i
and U
i
, that is, such that E[Y
i
(t) X
i
,U
i
,T
i
] = E[Y
i
(t) X
i
,U
i
] for t 1,1 .
| | 2 {� }
2

Equivalently, we can treat the data as collected under an unknown logging policy that based its
assignmentonbothX andU andthatassignedT = 1withprobabilitye(X ,U ) = Pr[T = 1
|     |     | i   | i   |     | i   |     |     | i i | |   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
X ,U ]. Here,e(X ,U )ispreciselythetruepropensityscoreofuniti. Sincewedonothaveaccess
| i i |     | i i |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
toU weinsteadpresumethatwehaveaccessonlytonominalpropensitieseˆ(X ) =
| i inourdata, |     |     |     |     |     |     |     |     | i   |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Pr[T =1 X i ],whichdonotaccountforthepotentialunobservedconfounding.Theseareeitherpart
|
ofthedataorcanbeestimateddirectlyfromthedatausingaprobabilisticclassificationmodelsuchas
logisticregression. Forcompactness,wedenoteeˆ (X )= 1(1+T )eˆ(X )+1(1 T )(1 eˆ(X ))
|            |           |       |               |     | Ti      | i 2   | i i      | 2 � i � | i   |
| ---------- | --------- | ----- | ------------- | --- | ------- | ----- | -------- | ------- | --- |
|            |           | 1(1+T |               | 1(1 |         |       |          |         |     |
| ande Ti (X | i ,U i )= |       | i )e(X i ,U i | )+  | T i )(1 | e(X i | ,U i )). |         |     |
|            |           | 2     |               | 2   | �       | �     |          |         |     |
2.1 RelatedWork
Ourworkbuildsupontheliteraturesonpolicylearningfromobservationaldataandonsensitivity
analysisincausalinference.
Sensitivity analysis. Sensitivity analysis in causal inference tests the robustness of qualitative
conclusionsmadefromobservationaldatatomodelspecificationorassumptionssuchasunconfound-
edness. Inthiswork,wefocusonstructuralassumptionsboundinghowunobservedconfounding
affectsselection,withoutrestrictiononhowunobservedconfoundingaffectsoutcomes. Inparticular,
wefocusontheimplicationsofconfoundingonpersonalizedtreatmentdecisions.
Rosenbaum’smodelforsensitivityanalysisassessestherobustnessofmatched-pairsrandomization
inferencetothepresenceofunobservedconfoundingbyconsideringauniformbound�ontheimpact
ofconfoundingontheoddsratiooftreatmentassignment[22]. Motivatedbyalogisticspecification,
inthismodel,theodds-ratiofortwounitswiththesamecovariatesX i =X j ,whichdiffersduetothe
units’differentvaluesU ,U fortheunobservedconfounder,iselog(�)(Ui� Uj),andU ,U [0,1]
|     |     | i   | j   |     |     |     |     | i j |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2
maybearbitrary. Weconsideravariant,alsocalledthe“marginalsensitivitymodel"in[34],which
| insteadboundsthelog-oddsratiobetweene(X |     |     |     |     | i ),e(X | i ,U i ). |     |     |     |
| --------------------------------------- | --- | --- | --- | --- | ------- | --------- | --- | --- | --- |
In the sampling literature, the weight-normalized estimator for population mean is known as the
Hajekestimator,andAronowandLee[1]derivesharpboundsontheestimatorarisingfromauniform
boundonthesamplingweights,showingaclosed-formsolutionforthesolutiontothefractional
uniform
linear program for a bound on the sampling probabilities. [34] considers bounds on the
Hajekestimator,butimposesaparametricmodelonthetreatmentassignmentprobability.
Sensitivity analysis is also related to the literature on partial identification of treatment effects
[17]. Similarboundsstudiedin[33]inthetransferlearningsettingrelyonnoknowledgebutthe
law of total probability. Our approach instead uses sensitivity analysis based on the estimated
propensitiesasastartingpointandleveragesadditionalinformationabouthowfaritisfromtrue
propensitiestoachievetighterboundsthatinterpolatebetweenthefully-unconfoundedandarbitrarily-
confoundedregimes. [19]considerstighteningtheboundsfromtheHajekestimatorbyaddingshape
constraints, suchaslog-concavity, onthecumulativedistributionofoutcomesY. [18]considers
sharppartiallyidentifiedboundsundertheassumptionofanuniformboundonnominalpropensities,
sup Pr[T =1 X] Pr[T =1 X,U] c. Wefocusontheimplicationsofsensitivityanalysis
U|
|     | |   | �   | |   | |  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
forpolicy-learningbasedapproachesforlearningoptimaltreatmentpoliciesfromobservationaldata.
Policy learning from observational data under unconfoundedness. A variety of approaches
for learning personalized intervention policies that maximize causal effect have been proposed,
but all under the assumption of unconfoundedness. These fall under regression-based strate-
gies [21] or reweighting-based strategies [3, 12, 13, 28], or doubly robust combinations thereof
[6, 30]. Regression-based strategies estimate the conditional average treatment effect (CATE),
E[Y(1) Y( 1) X], eitherdirectlyorbydifferencingtworegressions, anduseittoscorethe
| �   | �   | |   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
policy. Without unconfoundedness, however, CATE is not identifiable from the data and these
methodshavenoguarantees.
Reweighting-basedstrategiesuseinverse-probabilityweighting(IPW)tochangemeasurefromthe
outcomedistributioninducedbyaloggingpolicytothatinducedbythepolicy⇡. Specifically,these
methodsusethefactthat,underunconfoundedness,VˆIPW(⇡)isunbiasedforV(⇡)[15],where
|     |     |     | VˆIPW(⇡)= | 1   | n (1+Ti | (2 ⇡ (X    | i) 1))Yi |     | (1) |
| --- | --- | --- | --------- | --- | ------- | ---------- | -------- | --- | --- |
|     |     |     |           |     | i=1     |            | �        |     |     |
|     |     |     |           | n   |         | 2 eˆ Ti (X | i )      |     |     |
P
Optimizing VˆIPW(⇡) can be phrased as a we ighted classification problem [3]. Since dividing by
propensitiescanleadtoextremeweightsandhighvarianceestimates,additionalstrategiessuchas
3

clippingtheprobabilitiesawayfrom0andnormalizingbythesumofweightsasacontrolvariate
are typically necessary for good performance [27, 32]. With or without these fixes, if there are
unobservedconfounders,noneoftheseareconsistentforV(⇡)andlearnedpoliciesmayintroduce
moreharmthangood.
A separate literature in reinforcement learning considers the idea of safe policy improvement by
minimizing the regret against a baseline policy, forming an uncertainty set around the presumed
unknowntransitionprobabilitiesbetweenstatesasin[29],orformingatrustregionforsafepolicy
explorationviaconcentrationinequalitiesontheimportance-reweightedestimatesofpolicyrisk[20].
3 Robustpolicyevaluationandimprovement
Our framework for confounding-robust policy improvement minimizes a bound on policy regret
againstaspecifiedbaselinepolicy⇡ ,R (⇡) = V(⇡) V(⇡ ). Ourboundisachievedbymaxi-
|                                                                                         |     |     |     | 0   | ⇡0  |     |     | 0   |     |     |
| --------------------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mizingareweighting-basedregretestimateoveranuncertaintysetaroundthenominalpropensities. |     |     |     |     |     |     | �   |     |     |     |
Thisensuresthatwecannotdoanyworsethan⇡ 0 andmaydobetter,evenifthedataisconfounded.
The baseline policy ⇡ can be any fixed policy that we want to make sure not to do worse than,
0
ordeviatefromunnecessarily. Thisisusuallythecurrentstandardofcare,establishedfromprior
evidence,andcanbeapolicythatactuallydependsonx. Generally,wethinkofthisasthepolicy
that always assigns control. Alternatively, if a reliable estimate of the average treatment effect,
E[Y(1) Y( 1)],isavailablethen⇡ 0 canbetheconstant⇡ 0 (x)=I[E[Y(1) Y( 1)]<0]. Inan
| �                 | �   |                                      |     |     |     |     |     |          | � � |     |
| ----------------- | --- | ------------------------------------ | --- | --- | --- | --- | --- | -------- | --- | --- |
| agnosticextreme,⇡ |     | canbethecompleterandomizationpolicy⇡ |     |     |     |     |     | (x)=1/2. |     |     |
|                   |     | 0                                    |     |     |     |     |     | 0        |     |     |
3.1 Confounding-robustpolicylearningbyoptimizingminimaxregret
If we had oracle access to the true inverse propensities W = 1/e (X ,U ) we could form the
|     |     |     |     |     |     |     | i⇤  | Ti i | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
correctIPWestimatebyreplacingnominalwithtruepropensitiesineq.(1). Wemaygoastepfurther
and,recognizingthatE[1/e (X ,U )]=2,usetheempiricalsumoftruepropensitiesasacontrol
|     |     |     | Ti  | i i |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
variatebynormalizingourIPWestimatebythem. ThisgivesrisetothefollowingHajekestimators
| ofV(⇡)andcorrespondinglyR |     |     |     | ⇡0 (⇡) |     |     |     |     |     |     |
| ------------------------- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
n
|     |     | Vˆ (⇡)= |     | i=1 W i⇤(1+ | T i ( 2⇡ | (Xi) 1))Yi, |     |     |     |     |
| --- | --- | ------- | --- | ----------- | -------- | ----------- | --- | --- | --- | --- |
|     |     | ⇤       |     |             | n W      | �           |     |     |     |     |
|     |     |         | P   |             | i = 1    | i⇤          |     |     |     |     |
n
|     |     | Rˆ (⇡)=Vˆ |     | (⇡) | PVˆ (⇡ | )= 2 i=1 | W i⇤(⇡( | X i) ⇡0(Xi))TiYi |     |     |
| --- | --- | --------- | --- | --- | ------ | -------- | ------- | ---------------- | --- | --- |
|     |     | ⇡⇤        |     | ⇤   | ⇤ 0    |          |         | n W �            |     |     |
|     |     | 0         |     | �   |        | P        |         | i= 1 i⇤          |     |     |
ItfollowsbySlutsky’stheoremthattheseestimatesremaincPonsistent(ifweknowW
i⇤ ). Notethat
hadweknownW ,boththenormalizationandchoiceof⇡ wouldhaveamountedtoconstantshifts
|     | i⇤  |     |     |     |     |     | 0   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
andscalestoRˆ (⇡)thatwouldnothavechangedthechoiceof⇡tominimizetheregretestimate.
⇡⇤
0
Thiswillnotbetrueofourbound,whereboththenormalizationandthechoiceof⇡ 0 willbematerial.
SincetheoracleweightsW areunknown,weinsteadminimizetheworst-casepossiblevalueofour
i⇤
regretestimate,byrangingoverthespaceofpossiblevaluesfore (X ,U )thatareconsistentwith
|     |     |     |     |     |     |     |     | Ti i i |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- |
theobserveddataandourassumptionsabouttheconfoundeddata-generatingprocess. Specifically,
ourmodelrestrictstheextenttowhichunobservedconfoundingmayaffectassignmentprobabilities.
We first consider an uncertainty set motivated by the odds-ratio characterization in [22], which
restrictshowfartheweightscanvarypointwisefromthenominalpropensities. Givenabound�>1,
theodds-ratiorestrictionone(x,u)isthatitsatisfythefollowinginequalities
|     |     |     |     | �   | 1 ( 1   | eˆ ( x) )e ( x ,u | ) �. |     |     | (2) |
| --- | --- | --- | --- | --- | ------- | ----------------- | ---- | --- | --- | --- |
|     |     |     |     | �   | eˆ (x � | ) ( 1 e ( x ,u    | ) )  |     |     |     |
|     |     |     |     |     |        | �                 |     |     |     |     |
Thisrestrictionismotivatedby(butmoregeneralthan)consideringalogisticmodelwheree(x,u)=
�(g(x)+�u),gisanyfunction,u [0,1]isboundedwithoutlossofgenerality,and � log(�).
|     |     |     |     | 2   |     |     |     |     | | | |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
Suchamodelwouldnecessarilygiverisetoeq.(2). Thisrestrictionalsoimmediatelyleadstoan
uncertaintysetforthetrueinversepropensitiesofobservedtreatmentsofeachunit, 1/e(X ,U ),
i i
whichwedenoteasfollows
|     |     | � = W |       | n : a� | W   | b� i=1,...,n |     | , where     |      |     |
| --- | --- | ----- | ----- | ------ | --- | ------------ | --- | ----------- | ---- | --- |
|     | Un  |       | R     | + i    | i   | i            |     |             |      |     |
|     |     |       | 2     |        |   | 8            |     |             |      |     |
|     |     | 1     | eˆ (X | )+�ˆe  | (X  | )            | �(1 | eˆ (X ))+eˆ | (X ) |     |
|     | a�  | =�    | Ti    | i      | Ti  | i b�         |     | T i i Ti    | i    |     |
|     |     | �     |       |        |     | , =          | �   |             |      |     |
|     |     | i     | �ˆe   | (X     | )   | i            |     | eˆ (X )     |      |     |
|     |     |       |       | Ti     | i   |              |     | Ti i        |      |     |
4

ThecorrespondingboundonempiricalregretisR ⇡0 (⇡; Un �),whereforany U⇢ R n + wedefine
R ⇡0 (⇡; U )=sup W 2U 2 P n i=1 Wi(⇡( n i X = i 1 ) W � ⇡ i 0(Xi))TiYi
P
Wethenchoosethepolicy⇡inourclassthatminimizesthisregretbound,i.e.,⇡( , �,⇡ ),where
F Un 0
⇡( , ,⇡ ) argmin R (⇡; ) (3)
F U 0 2 ⇡ 2F ⇡0 U
Inparticular,forourestimateR (⇡; �),weightnormalizationiscrucialforonlyenforcingrobust-
⇡0 Un
nessagainstconsequentialrealizationsofconfoundingwhichaffecttherelativeweightingofpatient
outcomes;otherwiserobustnessagainstconfoundingwouldsimplyassignweightstotheirhighest
possibleboundsforpositiveY T . Ifthebaselinepolicyisinthepolicyclass ,italreadyachieves0
i i
F
regret;thus,minimizingregretnecessitateslearningregionsofpolicytreatmentassignmentwhere
evidencefromobservedoutcomessuggestsbenefitsintermsofdecreasedloss. Differentbaseline
policies ⇡ = 0,1 structurally change the solution to the adversarial subproblem by shifting the
0
contributionofthelosstermY T (⇡(X ) ⇡ )toemphasizeimprovementuponthebaseline.
i i i 0
�
Budgeteduncertaintysetstoaddress“local”confounding. Ourapproachcanbepessimisticin
ensuringrobustnessagainstworst-caserealizationsofunobservedconfounding“globally”foreach
unit,whereasconcernsaboutunobservedconfoundingmayberestrictedtoasubsetofthepopulation,
duetosubgroupriskfactorsoroutliers. FortheRosenbaummodelinhypothesistesting,thishas
beenrecognizedby[7,9]whoaddressitbylimitingtheaverageoftheunobservedpropensitiesbyan
additionalsensitivityparameter. Motivatedbythis,wenextconsideranalternativeuncertaintyset,
wherewefixabudget⇤forhowmuchtheweightscandivergefromthenominalinversepropensity
weightsintotal. Specifically,lettingWˆ
i
=1/eˆTi (Xi),weconstructtheuncertaintyset
Un �,⇤ = W 2 R n + : n i=1| W i � Wˆ i | ⇤, a� i  W i  b� i 8 i=1,...,n
n o
P
Whenpluggedintoeq.(3),thisprovidesanalternativepolicychoicecriterionthatislessconservative.
We suggest to calibrate ⇤ as a fraction ⇢< 1 of the total deviation allowed by �. Specifically,
Un
⇤= ⇢ n max(Wˆ a�,b� Wˆ ). Thisistheapproachwetakeinourempiricalinvestigation.
i=1 i � i i � i
P
3.2 TheImprovementGuarantee
Wenextprovethatifweappropriatelyboundedthepotentialhiddenconfoundingthenourworst-case
empiricalregretobjectiveisasymptoticallyanupperboundonthetruepopulationregret. Ontheone
hand,sinceourobjectiveisnecessarilynon-positiveif⇡ ,thissayswedonoworse. Onthe
0
2F
otherhand,ifourobjectiveisnegative,whichwecancheckbyjustevaluatingit,thenweareassured
somestrictimprovement. Ourresultisgenericforboth �and �,⇤.
Un Un
Ourupperbounddependsonthecomplexityofourpolicyclass. DefineitsRademachercomplexity:
R ( )= 1 sup 1 n ✏ ⇡(X )
n F 2n ✏ 2{� 1,+1 } n ⇡ 2F n i=1 i i
P � P �
Allthepolicyclassesweconsiderhavepn-vanishingcomp�lexities,i.e.,R (� )=O(n 1/2).
n �
F
Theorem1. Supposethat(1/e(X 1 ,U 1 ),...,1/e(X n ,U n )) andthat⌫ e(x,u) 1 ⌫ for
some⌫> 0and Y C forsomeC 1. Thenforany�> 2 0 U suchthatn  ⌫ 2log(  5/�) � /2,we
�
| | � �
havethatwithprobabilityatleast1 �,
�
R (⇡)=V(⇡) V(⇡ ) R (⇡; )+2R ( )+ C 8log(5/�) ⇡ (4)
⇡0 � 0  ⇡0 U n F ⌫ n 8 2F
q
Inparticular,ifwelet⇡ =⇡( , ,⇡ )beasineq.(3)theneq.(4)holdsfor⇡,whichminimizesthe
0
F U
righthandside. So,iftheobjectiveR (⇡; )isnegative,weare(almost)assuredofgettingsome
⇡0
U
improvementon⇡ . Atthesametime,solongas⇡ ⇧,theobjectiveisnecessarilynon-positive,
0 0
2
sowearealso(almost)assuredofdoingnoworsethan⇡ . Ourguaranteeofimprovementholds,
0
underwell-specification,withoutrequiringeffectidentificationduetohiddenconfounding. Thus,
Theorem1exactlycapturestheappealofourapproach.
5

3.3 Calibrationoftheuncertaintyparameter�
Inourframework,appropriatechoiceof�isbothimportantforensuringthatweavoidharmandwill
becontext-dependent. Theassumptionthatthereexistsafinite� < thatsatisfyeq.(2)isitself
1
untestable,justlikeunconfoundedness(whichcorrespondsto�=1). Sincewefocusonenabling
safe policy learning in domains where one errs toward safety in case of ignorance, if absolutely
nothingisknownthen�= istherightchoiceandthereisnohopeforstrictlysafeimprovement.
1
However,practitionersgenerallyhavedomain-levelknowledgeonthemissingvariablesthatmay
impactselection. Thiscanguidethechoiceof�< ,whichourmethodleveragestooffersome
1
improvementwhileensuringsafety. Inparticular,onewaythatthevalueof�canbecalibratedis
byjudgingitsvalueagainstthediscrepanciesinestimatedpropensitiesthatareinducedbyomitting
observedvariables[10].Then,determiningareasonableupperboundfor�canbephrasedintermsof
whetheronethinksonehasomittedavariablethatcouldhaveincreasedordecreasedtheprobability
oftreatmentbyasmuchasaparticularobservedvariable. Forexample,aboundfor�canbeimplied
by claiming one has not omitted a variable with as much impact on treatment as does, say, age,
ifagewereobserved. Additionally,whenalternativeoutcomedataisavailable,otherapproaches
suchasnegativecontrolscanbeusedtoprovidealowerboundfor�[16]. Ifoneknowsthatthe
treatmentdoesnothaveaneffectonaparticularoutcomebutoneisobservedinthedata, then�
mustbesufficientlylargetoinvalidatethatobservedeffect. Thesetoolscanbecombinedtoderivea
reasonablerangefor�inpractice. Sinceourfocusisonsafety,wesuggesttoerrtowardlarger�.
4 OptimizingRobustPolicies
Wenextdiscusshowtooptimizethepolicyoptimizationproblemineq.(3).Wefocusondifferentiable
parametricpolicies, = ⇡( ;✓):✓ ⇥ ,suchaslogisticpolicies. Wefirstdiscusshowtosolve
F { · 2 }
theworst-caseregretsubproblemforafixedpolicy,whichwewillthenusetodevelopouralgorithm.
4.1 DualFormulationofWorst-CaseRegret
Theminimizationineq.(3)for = �involvesaninnersupremum,namelyR (⇡; �). Moreover,
U Un ⇡0 Un
thissupremumoverweightsW doesnotonthefaceofitappeartobeconvex. Wenextproceedto
characterizethissupremum,formulateitasalinearprogram,and,bydualizingit,provideanefficient
procedureforfindingthepessimalweights.
Forcompactnessandgenerality,weaddresstheoptimizationproblemQ(r; �)parameterizedbyan
arbitraryrewardvectorr R n,where
Un
2
Q(r; U )=max W 2U n i=1 riWi/ n i=1 Wi . (5)
TorecoverR (⇡; ),wewouldsimplysetr =2 P (⇡(X ) P⇡ (X ))T Y . Since �involvesonly
linearconstra ⇡ i 0 ntso U nW,eq.(5)for = � i i salinearf i ra � ctio 0 nalp i rog i ra i m. Wec U an n reformulateit
U Un
asalinearprogrambyapplyingtheCharnes-Coopertransformation[5],requiringweightstosum
to1,andrescalingthepointwiseboundsbyanonnegativescalefactort. Weobtainthefollowing
equivalentlinearprogram,whereweletw R n denotethenormalizedweights:
2 +
Q(r; �)=max n r w : n w =1; ta� w tb�, i=1,...,n (6)
Un t,w � 0 i=1 i i i=1 i i  i  i 8
Thedualproblemtoeq.(6)�h
P
asdualvariab
P
les� Rfortheweightnormalizationconstr aintand
u,v R n forthelowerboundandupperboundco 2 nstraintsonweights,respectively,andisgivenby
2 +
min � : b|v+a|u 0, v u +� r i=1...n (7)
u,v � 0,� 2 R{ � i � i � i 8 }
Weusethistoshowthatsolvingtheadversarialsubproblemrequiresonlysortingthedataandternary
searchtooptimizeaunimodalfunction,generalizingtheresultofAronowandLee[1]forarbitrary
pointwiseboundsontheweights. Crucially,thealgorithmicallyefficientsolutionwillallowforfaster
subproblemsolutionswhenoptimizingourregretboundoverpoliciesinagivenpolicyclasses.
Theorem2(Normalizedoptimizationsolution). Let(i)denotetheorderingsuchthatr r
(1) (2)
 
r . Then,Q(r; �)=�(k ),wherek =inf k =1,...,n+1:�(k)<�(k 1) and
··· (n) Un ⇤ ⇤ { � }
�(k)= i<k
a�
(i) a
r(
�
i)+
+ i � k
b
b
�
( � i)
r(i)
(8)
P i<k (i) Pi k (i)
�
Moreover,�(k)isadiscreteconcaveunimodPalfunctionP.
6

NextweconsiderQ(r; �,⇤). Writeanextendedformulationfor �,⇤usingonlylinearconstraints:
Un Un
Un �,⇤ = W 2 R n + : 9 ds.t. n i=1 d i  ⇤, d i � W i � Wˆ i , d i � Wˆ i � W i , a� i  W i  b� i 8 i
n o
ThisimmediatelyshowsthatQP(r; �,⇤)remainsafractionallinearprogram. Indeed,letting,w0 =
Un
n Wˆ asimilarCharnes-Coopertransformationasusedabovewiththeadditionalnormalization
i=1 i
d =d tyieldsanon-fractionallinearprogrammingformulation:
0i i
P
d ⇤t 0, w =1, a t w b t i
Q(r; Un �,⇤)=
d,
m
w,
a
t �
x
0 ⇢
n i=1 w i r i :
P
i
�
0i d �
0i �
 w
i
+w
P
0
i
t i , i
�
d
0i 
w i
i

�
w i 0
i
t  ,
8
i i 8
�
P
Thecorrespondingdualproblemis:
v u+g h+� r, v g+h
g,h,u,v
m
,⌫
i
�
n
0,� 2 R⇢
� :
�
b| � v+a|u �
�
⇤⌫+ � g|w0+h � |w0 =0
�
AsQ(r; �,⇤)remainsalinearprogram,wecaneasilysolveitusingoff-the-shelfsolvers.
Un
4.2 OptimizingParametricPolicies
We next consider the case where = ⇡(;✓) : ✓ ⇥ , ⇥ is convex (usually ⇥= R m), and
F { · 2 }
⇡(x;✓) is differentiable with respect to ✓. We suppose that ⇡(x;✓) is given as an evaluation
✓
r
oracle. Anexampleislogisticpolicieswhere⇡(X;↵,�) = �(↵+�|X)and⇥= R d+1. Since
� (z)=�(z)(1 �(z)),evaluatingderivativesissimple.
0
�
Ourmethodfollowsaparametricoptimizationapproach[26]. NotethatQ(r; )isconvexinrsince
U
itisamaximumoverlinearfunctionsinr. Correspondingly,itssubdifferentialatrisgivenbythe
argmaxset:
@ Q(r; )= W :W , n i=1 Wiri Q(r; ).
r U n i=1 Wi 2U P n i=1 Wi � U
If we set r (✓) = 2(⇡(X ;✓) ⇡ n P(X ))T Y , so that QP(r; ) = R (⇡(;✓ o ); ), then @ri(✓) =
i i � 0 i i i U ⇡0 · U @✓j
2T Y @⇡(Xi;✓). AlthoughF(✓):=R (⇡(;✓); )maynotbeconvexin✓,thissuggestsasubgradi-
i i @✓j ⇡0 · U
entdescentapproach. Let
g(✓;W)= r ✓ 2 P n i=1 Wi(⇡(X n i= i; 1 ✓ W ) � i ⇡0(Xi))TiYi = 2 P n i=1 WiT n i= iY 1 i W r i ✓⇡(Xi;✓) .
Notethatwhenever@ Q(r(✓); )= WP/ n W isasingletonthePng(✓;W)isinfactagradient
r U { i=1 i }
ofF(✓).
P
Ateachstep,ouralgorithmstartswithacurrentvalueof✓,thenproceedsbyfindingtheweightsW
thatrealizeR (⇡( ;✓)byusinganefficientmethodasintheprevioussection,andthentakesastep
⇡0
·
inthedirectionof g(✓;W). Usingthismethod,wecanoptimizepoliciesoverboththeunbudgeted
uncertaintyset �� andthebudgeteduncertaintyset �,⇤. Becausedescentisnotalwaysguaranteed
Un Un
ateachstep,attheend,wereturnthevalueof✓thatcorrespondstothebestobjectivevalueseenso
far. OurmethodissummarizedinAlg. 1.
5 Experiments
Simulateddata. Wefirstconsiderasimplelinearmodelspecificationdemonstratingthepossible
effectsofsignificantconfoundingoninverse-propensityweightedestimators.
⇠ Bern(1/2), X N(µ
x
,I
5
), U =I[Y
i
(1)<Y
i
( 1)]
⇠ ⇠ �
Y(t)=�
0
|x+1/2(t+1)�
t
|
reat
x+↵1/2(t+1)+⌘⇠t+!⇠+✏
Theconstanttreatmenteffectis2.5withthelinearinteraction� =[ 1.5,1, 1.5,1,0.5]. The
treat
� �
covariate mean is µ = [ 1,.5, 1,0, 1]. The noise term ⇠ affects outcomes with coefficients
x
� � �
⌘ = 2,! =1,inadditiontoauniformnoiseterm✏ N(0,1). Weletthenominalpropensitiesbe
� ⇠
logisticinX,eˆ(X )=�(�|x)with� =[0,.75, .5,0, 1,0],andwegenerateT accordingtothe
i i
� �
truepropensities,whichwesettoe(X i ,U i )= 4+5U+ 6 eˆ eˆ ( ( X X i i ) ) (2 � 5U).
Wecomparethepolicieslearnedbyavarietyofmethods. Weconsidertwocommonplacestandard
methods that assume unconfoundedness: the logistic policy minimizing the IPW estimate with
7

Algorithm1:ParametricSubgradientMethod
|     |     |     | 1:  | Input: | step size | ⌘ , step-schedule |     | exponent  |
| --- | --- | --- | --- | ------ | --------- | ----------------- | --- | ---------- |
0 2
|     |     |     | (0,1],initialiterate✓ |     |     | ,numberofiterationsN |     |     |
| --- | --- | --- | --------------------- | --- | --- | -------------------- | --- | --- |
0
|     |     |     |     | fort=0,...,N |     | 1do: |     |     |
| --- | --- | --- | --- | ------------ | --- | ---- | --- | --- |
2:
|     |     |     |     |     |         | �            |        |                      |
| --- | --- | --- | --- | --- | -------- | ------------ | ------ | -------------------- |
|     |     |     | 3:  | ⌘ t | ⌘ 0 t �  |              |        | .Updatestepsize      |
|     |     |     |     |     |          | n            |        |                      |
|     |     |     | 4:  | `   | max 2    | i=1 Wi(⇡(X   | i ; ✓t | ) ⇡0(Xi))TiYi        |
|     |     |     |     | t   |          |              | n      | W �                  |
|     |     |     |     |     | W        | P            | i = 1  | i                    |
|     |     |     |     |     | 2 U      | n            |        |                      |
|     |     |     | 5:  | W   | ar g max | 2 i=1PWi(⇡(X |        | i ; ✓t ) ⇡0(Xi))TiYi |
n W �
|                                      |     |     |     |          | W           | P        |       | i = 1 i  |
| ------------------------------------ | --- | --- | --- | -------- | ----------- | -------- | ----- | -------- |
|                                      |     |     |     |          | 2o          | U        |       |          |
|                                      |     |     | 6:  | ✓        | P r         | j ection | (✓ P⌘ | g(✓ ;W)) |
|                                      |     |     |     | t +1     |             |          | ⇥ t � | t t      |
| Figure1:Outofsamplepolicyperformance |     |     |     | retu r n | ✓ a rgm i n | l        |       |          |
t t
onsyntheticdata,wherethetruegenerating
log(�)⇤ =1.5.
nominalpropensities1 andthedirectcomparisonpolicygottenbyestimatingCATEusingcausal
forests and comparing it to zero [CF; 31]. We compare these to our methods with a never-treat
baselinepolicy⇡ (x)=0: ourrobustlogisticpolicyusingtheunbudgeteduncertaintyset,ourrobust
0
logistic policy using the budgeted uncertainty set and multipliers ⇢ = 0.5,0.3,0.2. For each of
thesewevarytheparameter�in 0.3,0.4,...,1.6,1.7,2,3,4,5 . Thecausalforestpolicyachieves
|     |     | {   |     |     |     | }   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
slightlybetterregretthantheIPWpolicy,butremainsconfounded. Byconstruction,forlog(�)very
small(leftendofplot),theconfounding-robustapproachtracksIPWwiththenominalpropensities
andincurssomeregretrelativetocontrol. Whenweaddrobustness,ourpoliciesachievesubstantial
improvements. Aslog(�)increases,thelearnedrobustlogisticpoliciesareabletoachievenegative
regret,meaningweimproveupon⇡ Aslog(�)growsverylarge(rightendofplot),wearevery
0 .
robusttoanysizeofconfoundingandalmostalwaysdefaultto⇡ 0 asapolicythatensuresnever
doingworseandourtrueregretconvergesto0. Eveninthisextremeexampleofconfoundingwhere
thetruepropensitiesachievetheodds-ratiobounds, thebudgetedversionisabletoattainsimilar
improvementstotheunbudgetedversionfor⇢ = 0.3,0.2,anduniformlybetterimprovementsfor
⇢ = 0.5. These improvementsare relativelyinsensitive to the exact value of ⇢ and thebudgeted
versionisabletoachieveimprovementevenwhenthebudgeteduncertaintysetismisspecified. The
best improvements for the parametric policies are achieved at log(�) = 1.5, consistent with the
modelspecification.
| AssessmentwithClinicalData: |     | InternationalStrokeTrial. |     |     |     |     |     |     |
| --------------------------- | --- | ------------------------- | --- | --- | --- | --- | --- | --- |
Webuildanevaluationframeworkforourmethodsfromreal-worlddata,wherethecounterfactualsare
notknown,bysimulatingconfoundedselectionintoatrainingdataset,andestimatingout-of-sample
policy regret on a held-out “test set” from the completely randomized controlled trial. We study
the International Stroke Trial (IST), restricting attention to two treatment arms from the original
factorialdesign: thetreatmentarmofbothaspirinandheparin(highdose)(T =1)vs. onlyaspirin
(T = 1)treatmentarms,numbering7233caseswithPr[T =1]=1/3[8]. Wedefersomedetails
�
aboutthedatasettoAppendixC.Findingsfromthestudysuggestclearreductioninadverseevents
(recurrentstrokeordeath)fromaspirin,whereasheparinefficacyisinconclusivesincesmall(non-
significant)benefitonratesofdeathat6monthswasoffsetbygreaterincidenceofotheradverse
events such as hemorrhage or cranial bleeding. We construct an evaluation framework from the
datasetbyfirstsamplingasplitintoatrainingsetS andaheld-outtestsetS ,andsubsampling
|     |     |     |     | train |     |     |     | test |
| --- | --- | --- | --- | ----- | --- | --- | --- | ---- |
a final set of initial patients, whose data is then used to train treatment assignment policies. We
generatenominalselectionprobabilitiesintothefinaltrainingset,lettingZ =1denoteinclusion,as
Pr[Z =1 X ]=0.6+0.2X ,whereX [0,1]isrescaled. Thenthenominalpropensities
|     | | age | age | age | 2   |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- |
oftreatmentassignmentinthefinaltrainingsetarePr[Z = 1,T = 1 X] = 0.2+0.1X . We
|     |     |     |     |     |     |     | |   | age |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
introduceconfoundingbycensoringthetreatedpatientswiththeworst10%ofoutcomes,andthe
10%bestpatientsinthecontrolgroup.
Theoriginaltrialmeasuredasetofclinicaloutcomesincludingdeath,strokerecurrence,adverseside
effect,andfullrecoveryatsixmonths: wescalarizetheseoutcomesasacompositelossfunction. A
1Wealsotriedtheself-normalizedvariantofSwaminathanandJoachims[27]andreporttheresultsinSec.B
intheappendix.
8

a.Out-of-samplepolicyregret
b.%ofpatientswith⇡(X)>0.4 c.Avgdeathprognosisintreated
Figure2: Comparisonofpolicyperformanceonclinicaltrial(IST)dataas�increases
difference-in-meansestimateoftheATEforthecompositescoreinfulldataissignificantat0.13,
suggestingthatheparinisoverallharmful. Withoutaccesstothetruecounterfactualoutcomesfor
patients,ouroracleestimatesareIPW-basedestimatesfromtheheld-outRCTdatawithprobabilities
of treatment assignment as p = 2 and p = 1. We use an out-of-sample Horvitz-Thompson
estimate of policy regret rela � ti 1 ve to 3 ⇡ (x) 1 = 0 3 based on the held-out dataset S , Rtest(⇡) =
0 test ⇡0
1 Y T ⇡(X ) 1 . InFig.2a,weevaluateon10drawsfromthedataset,comparingour
|
Stest| i
2
Stest i i i pTi
policiPesagainstthevanillaIPWestimator
i
Yi
P
P
r[
r
T
[⇡
=
i=
Ti
T
]
i]withaprobabilisticpolicy,andassigning
basedonthesignoftheCATEpredictionfromcausalforests[31].Theselecteddatasetsaverageasize
P
ofn =2430. Weevaluatelogisticparametricpolicies(CRLogit)andbudgeted(CRLogit.L1)
train
with ⇢ = 0.5. For the parametric policies, we optimize with the same parameters as earlier. We
evaluatelog(�)=0.1,0.2,every0.025between0.25and0.45,every0.2betweenlog(�)=0.5,1.5
and�=2. Forsmallvaluesoflog(�),ourmethodsperformsimilarlyasIPW.Aslog(�)increases,
ourmethodsachievepolicyimprovement,thoughtheL1-budgetedmethod(CRLogit.L1)achieves
worseperformance. Forlog(�)>0.9,therobustpolicyessentiallylearnstheall-controlpolicy;our
finite-sampleregretestimatorsimplyindicatesgoodregretforanegliblenumberofpatients(5-6).
InFigs.2b-2c,westudythebehavioroftherobustpolicies. TheISTtrialrecordedaprognosisscore
ofprobabilityofdeathat6monthsforpatients,usinganexternallyvalidatedmodel,whichwedonot
includeinthetrainingdata,butusetoassessthevalidityofourrobustpolicy. InFig.2c,weconsider
theaverageprognosisscoreofdeathforamongpatientstreatedwith⇡(X) > 0.4. InFig.2b,for
log(�) [0.3,0.5],thepolicyconsiderstreating1 20%ofpatientsandthesubsequentaverage
2 �
prognosisscoreofthepopulationunderconsiderationincreases,indicatingthatthepolicyislearning
andtreatingonappropriateindicatorsofseverityfromtheavailablecovariates. Forlog(�)>0.9,the
noiseintheprognosisscoreisduetothesmalltreatedsubgroups(whiletheunbudgetedpolicydoes
notlearnapolicythatimprovesuponcontrol,sowedefaulttocontrolandtruncatetheplot).
Ourlearnedpoliciessuggestthatimprovementsfromheparinmaybeseeninthehighest-riskpatients,
consistentwiththefindingsof[2],asystematicreviewcomparinganticoagulantssuchasheparin
againstaspirin. Theyconcludefromastudyofanumberoftrials,includingIST,thatheparinprovides
littletherapeuticbenefit,withthecaveatthatthetrialevidencebaseislackingforthehighest-risk
patientswhereheparinmaybeofbenefit. Thus,ourrobustmethodappropriatelytreatsthose,and
onlythose,whostandtobenefitfromthemoreaggressivetreatmentregime.
6 Conclusion
We developed a framework for estimating and optimizing for robust policy improvement, which
optimizestheminimaxregretofacandidatepersonalizeddecisionpolicyagainstabaselinepolicy.
Weoptimizeoveruncertaintysetscenteredatthenominalpropensities,andleveragetheoptimization
structureofnormalizedestimatorstoperformpolicyoptimizationefficientlybysubgradientdescent
ontherobustrisk. Assessmentsonsyntheticandclinicaldatademonstratethebenefitsofrobust
policyimprovement.
9

Acknowledgments
ThismaterialisbaseduponworksupportedbytheNationalScienceFoundationunderGrantNo.
1656996. AngelaZhouissupportedthroughtheNationalDefenseScience&EngineeringGraduate
FellowshipProgram.
References
[1] P.AronowandD.Lee. Intervalestimationofpopulationmeansunderunknownbutbounded
probabilitiesofsampleselection. Biometrika,2012.
[2] E.BergeandP.A.Sandercock. Anticoagulantsversusantiplateletagentsforacuteischaemic
stroke. TheCochraneLibraryofSystematicReviews,2002.
[3] A.BeygelzimerandJ.Langford. Theoffsettreeforlearningwithpartiallabels. Proceedings
ofthe15thACMSIGKDDinternationalconferenceonKnowledgediscoveryanddatamining,
2009.
[4] L. Bottou, J. Peters, J. Quinonero-Candela, D. X. Charles, D. M. Chickering, E. Portugaly,
D.Ray,P.Simard,andE.Snelson. Counterfactualreasoningandlearningsystems. Journalof
MachineLearningResearch,2013.
[5] A.CharnesandW.Cooper. Programmingwithlinearfractionalfunctionals. NavalResearch
LogisticsQuarterly,1962.
[6] M.Dudik,D.Erhan,J.Langford,andL.Li. Doublyrobustpolicyevaluationandoptimization.
StatisticalScience,2014.
[7] C.FogartyandR.Hasegawa. Anextendedsensitivityanalysisforheterogeneousunmeasured
confounding. 2017.
[8] I.S.T.C.Group. Theinternationalstroketrial(ist): arandomisedtrialofaspirin,subcutaneous
heparin,both,orneitheramong19435patientswithacuteischaemicstroke.internationalstroke
trialcollaborativegroup. Lancet,1997.
[9] R.HasegawaandD.Small. Sensitivityanalysisformatchedpairanalysisofbinarydata: From
worstcasetoaveragecaseanalysis. Biometrics,2017.
[10] J.Y.HsuandD.S.Small.Calibratingsensitivityanalysestoobservedcovariatesinobservational
studies. Biometrics,69(4):803–811,2013.
[11] G. Imbens and D. Rubin. Causal Inference for Statistics, Social, and Biomedical Sciences.
CambridgeUniversityPress,2015.
[12] N.Kallus. Recursivepartitioningforpersonalizationusingobservationdata. Proceedingsofthe
Thirty-fourthInternationalConferenceonMachineLearning,2017.
[13] T.KitagawaandA.Tetenov. Empiricalwelfaremaximization. 2015.
[14] M. Ledoux and M. Talagrand. Probability in Banach Spaces: isoperimetry and processes.
Springer,1991.
[15] L.Li,W.Chu,J.Langford,andX.Wang. Unbiasedofflineevaluationofcontextual-bandit-
basednewsarticlerecommendationalgorithms. ProceedingsofthefourthACMinternational
conferenceonwebsearchanddatamining,2011.
[16] M.Lipsitch,E.T.Tchetgen,andT.Cohen. Negativecontrols: Atoolfordetectingconfounding
andbiasinobservationalstudies. Epidemiology,2010.
[17] C.Manski. SocialChoicewithPartialKnoweldgeofTreatmentResponse. TheEconometric
InstituteLectures,2005.
[18] M.MastenandA.Poirier. Identificationoftreatmenteffectsunderconditionalpartialindepen-
dence. Econometrica,2018.
10

[19] L.W.Miratrix,S.Wager,andJ.R.Zubizarreta. Shape-constrainedpartialidentificationofa
populationmeanunderunknownprobabilitiesofsampleselection. Biometrika,2018.
[20] M.Petrik,M.Ghavamzadeh,andY.Chow. Safepolicyimprovementbyminimizingrobust
baselineregret. 29thConferenceonNeuralInformationProcessingSystems,2016.
[21] M.QianandS.A.Murphy. Performanceguaranteesforindividualizedtreatmentrules. Annals
ofstatistics,39(2):1180,2011.
[22] P.Rosenbaum. ObservationalStudies. SpringerSeriesinStatistics,2002.
[23] P.R.RosenbaumandD.B.Rubin. Thecentralroleofthepropensityscoreinobservational
studiesforcausaleffects. Biometrika,1983.
[24] D.Rubin. Estimatingcausaleffectoftreatmentsinrandomizedandnonrandomizedstudies.
JournalofEducationalPsychology,1974.
[25] D. B. Rubin. Comments on “randomization analysis of experimental data: The fisher ran-
domizationtestcomment”. JournaloftheAmericanStatisticalAssociation,75(371):591–593,
1980.
[26] G.Still. Lecturesonparametricoptimization: Anintroduction. OptimizationOnline,2018.
[27] A.SwaminathanandT.Joachims. Theself-normalizedestimatorforcounterfactuallearning.
ProceedingsofNIPS,2015.
[28] A. Swaminathan and T. Joachims. Counterfactual risk minimization. Journal of Machine
LearningResearch,2015.
[29] P. Thomas, G. Theocharous, and M. Ghavamzadeh. High confidence policy improvement.
Proceedingsofthe32ndInternationalConferenceonMachineLearning,2015.
[30] S.WagerandS.Athey. Efficientpolicylearning. 2017.
[31] S. Wager and S. Athey. Estimation and inference of heterogeneous treatment effects using
randomforests. JournaloftheAmericanStatisticalAssociation,(just-accepted),2017.
[32] Y.-X.Wang,A.Agarwal,andM.Dudik.Optimalandadaptiveoff-policyevaluationincontextual
bandits. ProceedingsofNeuralInformationProcessingSystems2017,2017.
[33] J. Zhang and E. Bareinboim. Transfer learning in multi-armed bandits: A causal approach.
InProceedingsoftheTwenty-SixthInternationalJointConferenceonArtificialIntelligence,
IJCAI-17,pages1340–1346,2017. doi: 10.24963/ijcai.2017/186. URLhttps://doi.org/
10.24963/ijcai.2017/186.
[34] Q. Zhao, D. S. Small, and B. B. Bhattacharya. Sensitivity analysis for inverse probability
weightingestimatorsviathepercentilebootstrap. ArXiv,2017.
11