On structural and practical identifiability
Franz-GeorgWielanda,b,c,AdrianL.Haubera,b,MarcusRosenblatta,b,ChristianTo¨nsinga,b,c,JensTimmera,b,c,∗
aInstituteofPhysics,UniversityofFreiburg,Hermann-Herder-Str.3,79104Freiburg,Germany
bFreiburgCenterforDataAnalysisandModelling(FDM),UniversityofFreiburg,Ernst-Zermelo-Str.1,79104Freiburg,Germany
cCentreforIntegrativeBiologicalSignallingStudies(CIBSS),UniversityofFreiburg,Scha¨nzlestr.18,79104Freiburg,Germany
Abstract
Wediscussissuesofstructuralandpracticalidentifiabilityofpartiallyobserveddifferentialequationswhichareoften
applied in systems biology. The development of mathematical methods to investigate structural non-identifiability
hasalongtradition. Computationallyefficientmethodstodetectandcureithavebeendevelopedrecently. Practical
non-identifiability on the other hand has not been investigated at the same conceptually clear level. We argue that
practical identifiability is more challenging than structural identifiability when it comes to modelling experimental
data. We discuss that the classical approach based on the Fisher information matrix has severe shortcomings. As
analternative, weproposeusingtheprofilelikelihood, whichisapowerfulapproachtodetectandresolvepractical
non-identifiability.
Highlights
• Withrecentadvances,identifyingstructuralidentifiabilityisnolongeramajorissue
• Practicalidentifiabilityisstillchallenging
• Fisherinformationmatrixismisleading
• Profilelikelihoodcansolvepracticalidentifiabilitychallenge
Keywords: Identifiability,Structuralidentifiability,Practicalidentifiability,Profilelikelihood,Fisherinformation
matrix,Non-lineardynamics,ODEmodels,Experimentaldesign,Modelreduction,Observability
∗Correspondingauthor
Emailaddress:jeti@fdm.uni-freiburg.de(JensTimmer)
PreprintsubmittedtoCurrentOpinioninSystemsBiology March15,2021
1202
raM
21
]EM.tats[
2v00150.2012:viXra

Graphicalabstract
Introduction
BiologicalmodellingandBox’sstatement
Traditionalbiologicalreasoningoftenisratherqualitative,descriptive,andstatic,whichresultse.g.incellbiology
in so-called “pathway cartoons”. Mathematical models based on differential equations can help to turn these into a
quantitative, predictive, and dynamic understanding of the underlying system. Discussing modelling in general, in
1979, George E.P. Box coined his famous statement: “All models are wrong, but some are useful” [1]. While the
formerpartofthequoteisintuitivelyclear,sinceeverymodelnecessarilyposesasimplificationofreality,thelatter
highlightstheimportanceofassessingwhatconstitutesausefulmodel.
Bad,goodandusefulmodels
Threepropertiescompriseausefulmodel. Firstly,ithastocapturethemaineffectsofthequestionofinterest,i.e.
describethedatawithreasonableaccuracy,andneglecttherest. Secondly,ausefulmodelhastomakeexperimentally
falsifiablepredictionsinordertobetestable. Modelsthatexhibitthesetwopropertiesaregood models. Thirdly,the
modelshouldenabletogatherinsightsaboutthebiologicalsystem. Inatypicalmodellingprocess,onestartsoffwith
aninitialmodelbasedoncurrentbiologicalknowledge. Usually,thismodelcannotexplainthedataandthereforeis
abadmodel. Basedonbiologicalintuitionandtrial-and-error,oneincreasesthemodelcomplexityuntilthedatacan
2

befitted. Often,thisleadstoanover-parameterisedmodelthatover-fitsthedata. Theparametersofsuchamodeland
inturnitspredictionsarenotwell-determinedanditthusremainsabadmodel.
The path from such a bad model towards a good model is laborious: additional data needs to be measured and
integrated, the model complexity needs to be reduced and balanced to the available data, or a combination of both.
Thisprocessneedstobeiterateduntilagoodmodelisfound,whichhaswelldeterminedparametersandpredictions.
However,suchagoodmodelalsoneedstodeliverbiologicalinsightsinordertobeuseful.Onlythisthirdproperty
turns a good model into a useful model. In this sense, the final goal of mathematical modelling in systems biology
isnotthemodelitselfbuttousethemodeltounderstandbiology. Oneexampleofhowamodelcanbeusedtogain
biologicalinsight,whichwouldbeunattainablebymerelyassessingthedatabyitself,wasgivenbyBeckeretal.[2].
Parameteridentifiability
Theconceptofidentifiabilityisstronglylinkedtothetransitionfrombadmodelstogoodmodels. Identifiability
analysis is necessary to create good models that can describe the data and have well-determined parameters and
predictions. It is especially important when modelling biological systems because the limited amount and quality
oftheexperimentaldatawithlargemeasurementnoiseinonlypartiallyobservedsystemsoftenleadstobad models
duringthemodellingprocess. Concerningidentifiability,onedistinguishesbetweenstructuralidentifiabilitydealing
withinherentlyindeterminableparametersduetothemodelstructureitself,andpracticalidentifiability,dealingwith
insufficientlyinformativemeasurementstodeterminetheparameterswithadequateprecision.
Partiallyobserveddynamicalsystems
Abiologicalsystemistranslatedintoordinarydifferentialequations(ODEs)
x˙= f(x,p,u), (1)
comprising n model states x(t), unknown parameters p to be estimated from time-resolved experimental data, and
externalstimuliu(t).Sincedataisoftenrecordedonarelativescale,scalingandoffsetparametersforbackgroundcor-
rectionsneedtobeestimatedinparallel. Furthermore,intypicalapplicationsnotallcomponentsofacell-biological
systemcanbemeasured,e.g.becauseofthelimitedavailabilityorrestrictedcapabilityofantibodiestodiscriminate
betweenun-phosphorylated,i.e.inactive,andphosphorylated,i.e.active,proteins. Thus,anobservationfunctiong(·)
isrequiredthatmapstheinternalstatesxtotheobservations:
y=g(x,p,t). (2)
Typically, the dimension m of y is smaller than the dimension n of x. We are therefore dealing with parameter
estimation in partially observed systems. Moreover, in systems biology, these ODE models are typically stiff, non-
linear,sparseandnon-autonomous,andthediscretetimeobservationsarenoisy.
3

Parameter estimation is usually performed based on the weighted residual sum of squares, the negative log-
likelihoodassumingGaussianerrors
|         | (cid:88)m (cid:88)dk  |  2     |     |
| ------- | ---------------------- | ------- | --- |
|         |  y D − g (p,t     | )  |     |
| χ2 (p)= | k l k                  | l ,     | (3) |
res
|     | σ D        |     |     |
| --- | ---------- | --- | --- |
|     | k=1 l=1 kl |     |     |
todeterminetheagreementofexperimentaldatawiththemodeltrajectories,whereyDandσDrepresentd datapoints
kl kl k
andmeasurementerrorsattimepointst foreachobservable. Acommonpointestimateforthebestparametervector
l
isthemaximumlikelihoodestimator
(cid:104) (cid:105)
| =argmin | χ2    |     |     |
| ------- | ----- | --- | --- |
| pˆ      | (p) . |     | (4) |
res
Structuralidentifiability
Definitionofstructuralidentifiabilityandconnectiontoobservability
Partiallyobserveddynamicalsystemsoftenexhibitstructuralnon-identifiability. Amodelisstructurallyidentifi-
able,ifauniqueparameterisationexistsforanygivenmodeloutput.Aparameterp isgloballystructurallyidentifiable
i
| [3],ifforallparametervectors | p,itholds        |     |     |
| ---------------------------- | ---------------- | --- | --- |
| y(p)=y(p(cid:48))            | ⇒ p = p(cid:48). |     | (5) |
|                              | i i              |     |     |
An individual parameter p i is structurally non-identifiable, if changing the parameter does not necessarily alter the
model trajectory y, because the changes can be fully compensated by altering other parameters. Local structural
identifiabilityofaparameterisdefinedbyreducingthedefinitiontoaneighbourhoodv(p)insteadoftheentireparam-
eter space. A model isstructurally identifiable, ifall of its parameters arestructurally identifiable. Multiple related
definitionsforstructuralidentifiabilityexist,foracomprehensivediscussionseearecentoverview[4].
Astructurallynon-identifiableparameterimpliestheexistenceofamanifoldinparameterspaceuponwhichthe
trajectory y is unchanged. However, on this manifold the dynamic variables x of the model can change, e.g. by a
scalingfactor,andarethusnotuniquelydeterminable. Thisisdenotedasnon-observability,aconceptcloselyrelated
toparameternon-identifiability[5,6,7,8,9].
Apriorianalysisofstructuralidentifiability
Two basic approaches exist to assess structural identifiability of non-linear dynamic models. A priori methods
onlyusethemodeldefinition, whileaposteriorimethodsusetheavailabledatatofindnon-identifiableparameters.
Many a priori algorithms have been developed based on a variety of approaches. Powerful methods use Lie group
theory, since non-identifiabilities are closely related to symmetries in the system [10, 11, 12, 13]. Furthermore, a
variety of notable methods exist, which are based on power series expansion [14], generating series [15, 16], semi-
numerical approaches [17, 18], differential algebra [19, 20, 21, 22, 23, 24, 25, 26, 27], differential geometry [28],
4

and numerical algebraic geometry [29]. For reviews of some of these approaches, see [28, 30, 31]. Many of these
approaches,especiallytheearlydevelopedmethods,canonlybeappliedtoratherlow-dimensionalsystemsbecause
oftheircomputationalcomplexity. Thus,recentdevelopmentshavemainlyfocusedonimprovingthecomputational
efficiencyofthealgorithms,e.g.bylocalsensitivitycalculations.
Asapromisingexample,Joubertetal.[32]proposedacomprehensiveandcomputationallyfastpipelinetocure
structural non-identifiabilities by re-parameterisation of the model in a five-step procedure: (i) a numerical identi-
fiability analysis based on sensitivities, (ii) symbolic identifiability calculations for the low-dimensional candidates
from (i), this renders the procedure fast, (iii) computation of new model parameters, this step is not unique, but re-
quiresdecisionsofthemodeler,(iv)simplifytheoriginalmodelleadingtoalowerdimensionalparametervector,and
finally (v) check the identifiability of the re-parameterised model. In an application to a model with 21 states and
75parameters, twogroupsofnon-identifiableparametersweredetectedandthemodelwasre-parameterisedwithin
minutes.
Analysisofstructuralidentifiabilityusingexperimentaldata
Incontrasttotheaforementionedmethods,aposteriorimethodsusetheavailabledatatoperformidentifiability
analysis.Theyinferstructuralnon-identifiabilitybasedonmodelfitstoexperimentaldata.Similartosomesensitivity-
basedaprioriapproaches,theseapproachesonlyassesslocalstructuralidentifiability.
OneapproachbyHengletal.[33]suggestedtoperformnumerousfitsandinvestigatenon-parametricallywhether
the final parameter estimates form a low-dimensional manifold in parameter space. This approach also allows to
disentangledifferentsetsofcouplednon-identifiableparameters.
Aninformativeandsuccessfulmethodisbasedontheprofilelikelihood[34]. Theideaoftheprofilelikelihoodis
tovaryoneparameter p aftertheotheraroundthemaximumlikelihoodestimate(Equation(4))andre-optimisethe
i
remainingones
(cid:104) (cid:105)
PL(p)=min χ2 (p) . (6)
i res
pj(cid:44)i
Forthetwo-parameterexamplesinFigure1,thebluedashedlinesshowthepathintheparameterspacedeterminedby
Equation(6). Figure1Ashowstheprofilelikelihoodofanidentifiableparameter. Forastructurallynon-identifiable
parametertheprofilelikelihoodyieldsaflatlineasshowninFigure1B.Plottingtheremainingparametersalongthe
profiledparameterrevealswhichparametersarecoupledtothenon-identifiableone[35]. Theprofilelikelihoodwas
recently extended to include two-dimensional profiles to allow for the identification of parameter interdependence
[36].
Profile likelihood calculation can be computationally demanding for larger systems due to the numerical re-
optimisation. Addressing this issue, a fast a posteriori method to test identifiability without the need to calculate
completeprofilesusingradialpenalisationwasrecentlydeveloped[37].
5

Figure1: Illustrativeexampleoflikelihoodcontourplotsandprofilelikelihoodforanidentifiableparameterandstructurallyandprac-
ticallynon-identifiableparameters. Subfigures(A),(B),and(C)showcontourplotsofχ2 aboveaswellastheprofilelikelihoodversusthe
res
parameterbelow. Lightercoloursinthecontourplotssignifyalowervalueofχ2 . Thresholdsforconfidenceintervalscorrespondingtoacon-
res
fidencelevelof95%areshowninredandplottedbothinthecontourplotsandtheprofilelikelihoodplots. Thelowestvalueofχ2 isdenoted
res
byagreyasteriskinboththecontourplotandtheprofilelikelihoodplot. Fortheidentifiableparameter(A)theprofilelikelihoodreachesbothan
upperandlowerthresholdthusleadingtoafiniteconfidenceinterval. Forthestructurallynon-identifiableparameter(B)theprofilelikelihoodis
completelyflat,thusyieldinginfiniteconfidenceintervals. Inthecontourplotthistranslatestoaflatpath,alongwhichχ2 doesnotchange.The
res
practicallynon-identifiableparameter(C)showsaninfiniteextensionofthelowχ2 regionforlowervaluesoftheparameter,neverreachingthe
res
95%confidenceintervalthreshold.Incontrast,afiniteupperconfidenceboundcanbederived.
Structural non-identifiability can also be investigated a posteriori by a Bayesian Markov chain Monte Carlo
(MCMC) sampling approach. However, for non-identifiable systems efficient mixing and thus convergence of the
Markovchainsisdifficult[38]. Thisproblemcanbecuredbyinformativepriorsbutthesewouldmasktheproblem
and should only be implemented if they are based on actual biological insights and prior information. One recent
applicationinthefieldidentifiedaminimalsubsetofreactionsinasignallingnetworkwithacombinationofparallel
temperingandLASSOregressionmethods[39].
Re-parameterisingstructurallynon-identifiablemodels
Giventherecentadvancesinthecomputationalefficiencyofmethods,weessentiallyconsiderdeterminingstruc-
tural identifiability no longer a bottleneck in the modelling of non-linear dynamic systems with ODEs. For models
withahighnumberofconnectedstructurallynon-identifiableparameters,findingandresolvingthesestructuralnon-
identifiabilitiescanstillbechallenging. Thisisoftenthecaseifthenumberofobservedstatesismuchlowerthanthe
numberofdynamicstates. Whenthestructurallynon-identifiableparametersaredetermined,theproblemisusually
6

fixedbyare-parameterisationofthemodel. Inthesimplestcasethisisaccomplishedbyfixingsomeoftheinvolved
parameterstoacertainvalue.Thepricetobepaidistypicallythattheinformationaboutthescaleofsomecomponents
islostwhichcanlimitthepredictivepowerofthemodel. Nevertheless,biologicallymeaningfulre-parameterisation
ofthemodelsafterfindingnon-identifiabilitesremainsachallengingtask(G.Massonisetal.,arXiv:2012.09826v2).
Practicalidentifiability
Fromstructuraltopracticalidentifiability
Structuralidentifiabilityimpliespracticalidentifiabilityonlyforaninfiniteamountofdatawithzeronoise. Prac-
tical identifiability is important for obtaining precise parameter estimates. Moreover, it is especially crucial to en-
sure that model predictions are well-determined. It is analyzed increasingly often to judge a model’s predictivity
[40,41,42,43,44]. Thenotionofpracticalidentifiabilityhasbeenrathervagueintheliterature,mainlyreferringto
large confidence intervals [45, 46, 47]. Some approaches exist that define practical identifiability as a combination
ofmodelstructureandexperimentalprotocolwithoutactualdata[48,49]. Incontrast,weconsideracombinationof
modelanddataaspracticallyidentifiableiftheconfidenceintervalsofallestimatedparametersareoffinitesize[35].
Parameterconfidenceintervalsandidentifiability
Theprofilelikelihood(Equation(6))providesaproperassessmentofconfidenceintervalsofestimatedparameters
inODEmodels(Figure1)by
CI (p)=(cid:8) p |PL(p)≤χ2 (pˆ)+∆ (cid:9) , (7)
PL i i i res α
where∆ denotestheαquantileoftheχ2 distributionwithdf = 1degreesoffreedomforpoint-wiseconfidence
α
intervals[34].
ThetraditionalmethodfordeterminingconfidenceintervalsbasedontheFisherinformationmatrix(FIM)leads
to accurate confidence intervals for linear regression models. Since the solutions of all nontrivial ODE models are
non-linearintheirparameters,usingthismethodforanalysingidentifiabilityofsuchmodelsisquestionable[50].Fur-
thermore, in contrast to FIM-based confidence intervals, profile likelihood-based confidence intervals can be asym-
metricandareinvariantunderre-parameterisationsofthemodel,e.g.theoftenappliedlogarithmictransformationof
theparameters. Figure2showsfiveparameterswithFIM-andprofilelikelihood-basedconfidenceintervals,mainly
takenfromapplicationsinsyntheticbiology[51,52].
Identifiability is obtained if all estimated parameters are structurally and practically identifiable, i.e. have finite
confidence intervals. A non-identifiable parameter is called practically non-identifiable if the confidence interval
becomes finite for a given confidence level by adding additional measurements for the existing observables (Figure
1C).Byaddingenoughdata,apracticallynon-identifiableparametercanbemadeidentifiable.
7

Figure2:ParameterconfidenceintervalsbasedonFisherinformationmatrixandprofilelikelihood.Confidenceintervalsforfiveparameters
basedonprofilelikelihood(blue)andonquadraticapproximationusingtheFisherinformationmatrix(FIM)(orange). FIM-basedconfidence
intervalshavetwomajorproblems. Firstly,duetothenon-linearityoftheunderlyingsystems,theCrame´r-Raoboundontheerrorisinvalidand
thustheFIM-basedconfidenceintervalsbecomeuncontrollableforafiniteamountofmeasurements.Whilein(A)theFIM-basedintervalislarger
thantheprofilelikelihood-basedinterval,in(B)itissmaller.Secondly,FIMbasedintervalsareinsensitivetopracticalnon-identifiabilities.In(C),
theFIM-basedconfidenceintervalisfiniteandthusthepracticallynon-identifiableparameterisnotdetected.In(D),thepracticallynon-identifiable
parameterleadstoaflatFIM-basedinterval,wronglysuggestingstructuralnon-identifiability. Whilethestructurallynon-identifiableparameter
in(E)iscorrectlydetected, similarlyto(D)thecalculationoftheFIMischallengingduetoitssingularityinflatlikelihoodlandscapes. The
parameters(A)-(D)areadaptedfromtwoapplicationsinsyntheticbiology((A),(B),(C)fromSchneideretal.[52],(D)fromOchoa-Fernandez
etal.[51]).Parameter(E)isfromaminimalnon-identifiabletoymodel.Greyasteriskssignifythemaximumlikelihoodestimateoftheparameter.
Bayesianmethodsforidentifiabilityanalysis
Bayesian sampling approaches, e.g. MCMC, can be used to assess practical identifiability [53, 54, 55]. This,
howeverisonlyfeasibleifthemodelisstructurallyidentifiable,sincestructuralnon-identifiabilitieswillleadtobad
mixing of the sampling algorithms. Given a structurally identifiable model, MCMC sampling yields similar results
as the profile likelihood analysis [38]. However, a recent application in a spatio-temporal reaction–diffusion model
8

showed that it is one order of magnitude slower than the profile likelihood [56]. To the best of our knowledge, a
comprehensivebenchmarkstudycomparingthetwomethodsissofarmissing.
Experimentaldesignandmodelreduction
Modelpredictions
Totestthepredictivepowerofamodel,confidenceintervalsforthepredictionscanbecomputed.Forthispurpose,
forwardevaluationsofthemodelareutilized,e.g.bootstrapapproaches[57]orsensitivityanalysis[58].Theytypically
requirelargenumericaleffortsinthecontextofnon-linearbiologicalmodelswithahigh-dimensionalparameterspace.
Amorepowerfulapproachisthepredictionprofilelikelihood
(cid:104) (cid:105)
PPL(z)= min χ2 (p) , (8)
p∈{p|gpred(p)=z} res
whichisobtainedbyminimisingχ2 (p)(Equation(3))undertheconstraintthatthemodelresponseg (p)isequal
res pred
to the prediction z. The prediction profile likelihood propagates the uncertainty from the experimental data to the
predictionbyexploringthepredictionspaceinsteadoftheparameterspace[59].
Model predictions have to be sufficiently precise to produce insights. For special cases, this can be achieved
withoutidentifiability[60,61]. Ifthemodelpredictionsarenotofsufficientprecision,onehastwoprincipaloptions
totailorthemodelcomplexitytotheinformationcontentofthedata: (i)measureadditionaldata,correspondingtoan
increaseofthedimensionoftheobservationfunctionginEquation(2),or(ii)reducethemodelcomplexityaccording
totheavailabledata,correspondingtoadecreaseofthedimensionoftheparameterspaceand/oroftheODEsystem
f inEquation(1). Bothoptionsincreasethepracticalidentifiabilityofthemodel.
Achievingpracticalidentifiabilitybynewmeasurementswithoptimalexperimentaldesign
Practicalidentifiabilitycanbeachievedbyaddingnewdata[44,62]. Theprocessofdeterminingthemostinfor-
mativetargetsandtimepointsforthenewmeasurementsisknownasoptimalexperimentaldesignandisfrequently
applied in different modelling fields, e.g. metabolic models [63], animal science [64], linear perturbation networks
[65]orsyntheticbiology[66]. Thetaskisrelatedtothesearchofanadditionalmeasurementthatcontainsthemax-
imalinformationaboutthesystemorpartsofit. Forimprovingtheidentifiabilityofaspecificparameter,themodel
trajectoriesalongthecorrespondingparameterprofilecanbeinvestigated[67,68]. Thereby,measurementpointswith
maximalinformationcontentfortheparameterofinterestcanbedetermined,whichcorrespondstotrajectorieswith
high spread. Similarly, the prediction profile likelihood (Equation (8)) determines the prediction uncertainty of the
model at a potential new measurement time point [59] thus promoting the identifiability of the whole model. Mea-
surementpointswithhighpredictionuncertaintyareeffectivetoconstrainthemodelfurther,whereasmeasurements
withalowpredictionuncertaintyarebettersuitedformodelselectionpurposes.
9

Achievingpracticalidentifiabilitybyreducingmodelcomplexity
If measuring additional data is not feasible, the complexity of the model has to be reduced. One way is to fix
parameter values or ratios of parameters by means of prior knowledge [69], sensitivity analysis [70, 71] or profile
likelihood[72]. However,fixingparameterscandecreasetheinterpretativerelevanceofthemodel’spredictions.
Takingthisintoaccount,asystematicmodelreductionstrategythattailorsmodelcomplexitytotheavailabledata
was suggested by Maiwald et al. [73]. Based on likelihood profiles, they discuss four basic scenarios that are dis-
criminatedbasedontheprofilelikelihoodbythecombinationsof: either(i)theprofileflattensoutforalogarithmised
parameter going to infinity or (ii) to minus infinity, and either other parameters are (a) coupled to the investigated
oneor(b)not. Forallfourpossiblecombinations,thereisacure. Forcase(i/a),onedifferentialequationisreplaced
by an algebraic equation, for (i/b), states can be lumped, for (ii/a), a variable is fixed, leading to a structural non-
identifiability that can be cured by the methods discussed above, and for (ii/b), a reaction can be removed from the
model. Thismodelreductionstrategyhasbeenappliede.g.in[51,52,74]. Independentoftheappliedmethod,model
reduction steps, and in particular the conclusions thereof, should always be documented together with the model
accordingtogoodscientificpracticetofacilitatereproducibility.
Conclusions
Giventhemultitudeofrecentlydevelopedmethods[13,16,27,32],weconsiderthefileofidentifyingstructurally
non-identifiableparametersasclosed. Futureresearchinthisfieldcouldfocusonidentifyingbiologicallyplausible
re-parameterisationsofthemodel,forwhichnocomprehensivemethodyetexiststoourknowledge. Furthermore,the
extensionoftheconceptofidentifiabilitytodifferentmodeltypes,e.g.mixedeffectsmodels[75,76],isofinterest.
Achievingpracticalidentifiabilityformodelanddataismorelaboriousinpractice. Practicalnon-identifiabilities
can be detected reliably, e.g. by the profile likelihood method [31]. In order to achieve identifiability, the model
complexity has to be reduced or additional data must be added. Profile likelihood-based model reduction [73] and
optimal experimental design [68] provide valuable methods for these purposes. A flowchart locating structural and
practicalidentifiabilityanalysisasdiscussedinthisreviewwithintheentiremodellingprocessisgiveninFigure3.
Althoughtheavailabilityofadvancedmethodsforthedetectionandcureofstructuralandpracticalnon-identifiabilities
ispromising,tworelatedchallengesremain. Inmanyapplicationsidentifiabilityanalysisisnotperformedwithstate-
of-the-artmethods. Particularly,identifiabilityanalysisbasedontheFisherinformationmatrixcanbemisleadingin
typical applications in systems biology. We propose a more consequent use of the discussed methods for structural
identifiability and especially profile likelihood for practical identifiability analysis in order to check the limitations
andpredictivepowerofmathematicalmodels. Insummary,webelievethefocalpointofresearchinsystemsbiology
shouldalwaysremainonthebiologicalinsightsthatcanbegainedfrommathematicalmodelswhicharestructurally
andpracticallyidentifiable.
10

Figure3:Flowchartoftheentiremodellingprocessfrominitialtofinalmodelincludingidentifiabilityanalysis.Themodellingprocessbegins
withtheinceptionofaninitialmodelbasedonpriorknowledgeandtheunderlyingbiologicalresearchquestion. Itendswiththefinalvalidated
modelandthebiologicalinsightsitprovides. Theflowchartshows,howidentifiabilityanalysisisembeddedintotheoverallmodellingworkflow.
Thetopicsdiscussedinthisreviewrelatedtostructuralidentifiability(blue)andpracticalidentifiability(red)arehighlightedwithcoloursinthe
flowchart. Theremainingtilesingrayrepresentaspectsthatarebeyondthescopeofthisreview. Theintricacyoftheflowchartshows,thatthe
pathtobiologicalinsightsrequiresmultipleiterationsofdifferentmethods. Identifiabilityanalysisisanintegralpartofthisworkflowandshould
beperformedtogaininsightsfrompredictivemodelswithwell-determinedparameters.Furthermore,methodsdealingwithstructuralandpractical
identifiabilityshouldalwaysbefocusedonultimatelyprogressingalongthepathtowardsbiologicalinsights.
Conflictofintereststatement
The authors declare that they have no known competing financial interests or personal relationships that could
haveappearedtoinfluencetheworkreportedinthispaper.
11

Acknowledgements
This work was supported by the German Research Foundation (DFG) under Germany’s Excellence Strategy
(CIBSS–EXC-2189–ProjectID390939984),theGermanResearchFoundation(DFG)throughgrant272983813/TRR
179,theDeutscheKrebshilfe(grant70112355),theGermanFederalMinistryforEducationandResearchwithinthe
researchnetworkSystemsMedicineoftheLiver(LiSyM;grant031L0048),andbythestateofBaden-Wu¨rttemberg
throughbwHPCandtheGermanResearchFoundation(DFG)throughgrantINST35/1134-1FUGG.
TheauthorsthankHansStigterforinsightfulfeedbackonthemanuscriptandDanielLillforhishelpinthewriting
process.
ThegraphicalabstractandFigure3werecreatedwithdraw.io.
References
[1] G.E.P.Box, Robustnessinthestrategyofscientificmodelbuilding, in: R.L.Launer,G.N.Wilkinson(Eds.),RobustnessinStatistics,
AcademicPress,NewYork,1979,pp.201–236.doi:10.1016/b978-0-12-438150-6.50018-2.
[2] V.Becker,M.Schilling,J.Bachmann,U.Baumann,A.Raue,T.Maiwald,J.Timmer,U.Klingmu¨ller, Coveringabroaddynamicrange:
Informationprocessingattheerythropoietinreceptor,Science328(2010)1404–1408.doi:10.1126/science.1184913.
[3] E.Walter,L.Pronzato,IdentificationofParametricModelsfromExperimentalData,Springer,London,U.K.,1997.
[4] F.Anstett-Collin,L.Denis-Vidal,G.Mille´rioux, Aprioriidentifiability: Anoverviewondefinitionsandapproaches, AnnualReviewsin
Control50(2020)139–149.doi:10.1016/j.arcontrol.2020.10.006.
*Rigorouslyassessing21definitionsofaprioriidentifiability,theauthorsprovideanoverviewoveranalyticalandalgebraic
definitionsaswellaslocalandglobaldefinitionsandtheirdependencies.
[5] R.Kalman,Onthegeneraltheoryofcontrolsystems,IRETransactionsonAutomaticControl4(1959)110–110.doi:10.1109/TAC.1959.
1104873.
[6] R.Bellman,K.Åstro¨m,Onstructuralidentifiability,MathematicalBiosciences7(1970)329–339.doi:10.1016/0025-5564(70)90132-X.
[7] M.J.Chappell,K.R.Godfrey,S.Vajda,Globalidentifiabilityoftheparametersofnonlinearsystemswithspezifiedinputs:acomparisonof
methods,Math.Biosciences102(1990)41–73.doi:10.1016/0025-5564(90)90055-4.
[8] A.F.Villaverde,N.Tsiantis,J.R.Banga,Fullobservabilityandestimationofunknowninputs,statesandparametersofnonlinearbiological
models,JournalofTheRoyalSocietyInterface16(2019)20190043.doi:10.1098/rsif.2019.0043.
*Acomprehensiveapproachtoobservabilityanalysisisprovidedinthispaper.Thisincludesassessinginputs,statesandpa-
rameters.Structuralparameteridentifiabilityisassessedwithanapproachbasedondifferentialgeometry.
[9] T.Schmitt,B.Ritter,Data-basedidentifiabilityandobservabilityassessmentfornonlinearcontrolsystemsusingtheprofilelikelihoodmethod,
in:21stIFACWorldCongress,Germany,2020.doi:10.25534/tuprints-00011713.
[10] J.W.Yates,N.D.Evans,M.J.Chappell, Structuralidentifiabilityanalysisviasymmetriesofdifferentialequations, Automatica45(2009)
2585–2591.doi:10.1016/j.automatica.2009.07.009.
[11] B.Merkt,D.Kaschek,J.Timmer, Higher-orderLiesymmetriesinidentifiabilityandpredictabilityanalysisofdynamicmodels, Physical
ReviewE92(2015)012920.doi:10.1103/PhysRevE.92.012920.
[12] A.F.Villaverde,N.D.Evans,M.J.Chappell,J.R.Banga, Input-dependentstructuralidentifiabilityofnonlinearsystems, IEEEControl
SystemsLetters3(2019)272–277.doi:10.1109/LCSYS.2018.2868608.
[13] G.Massonis,A.F.Villaverde,FindingandbreakingLiesymmetries:Implicationsforstructuralidentifiabilityandobservabilityinbiological
modelling,Symmetry12(2020)469.doi:10.3390/sym12030469.
12

**TheauthorsprovideanimprovedalgorithmtofindmodelsymmetriesusingLiealgebrathatiscomputationallymoreefficient
andthusapplicabletohigherdimensionalmodels.
[14] H.Pohjanpalo, Systemidentifiabilitybasedonthepowerseriesexpansionofthesolution, MathematicalBiosciences41(1978)21–33.
doi:10.1016/0025-5564(78)90063-9.
[15] E.Walter,Y.Lecourtier,Globalapproachestoidentifiabilitytestingforlinearandnonlinearstatespacemodels,MathematicsandComputers
inSimulation24(1982)472–482.doi:10.1016/0378-4754(82)90645-0.
[16] T.S.Ligon, F.Fro¨hlich, O.T.Chis¸, J.R.Banga, E.Balsa-Canto, J.Hasenauer, GenSSI2.0: Multi-experimentstructuralidentifiability
analysisofSBMLmodels,Bioinformatics34(2018)1421–1423.doi:10.1093/bioinformatics/btx735.
*Theauthorsprovideanopen-sourceMatlabtoolboxforstructuralidentifiabilityanalysisandthereparametrizationofstruc-
turallynon-identifiablemodels.TheyusethegeneratingseriesapproachandsupportSystemsBiologyMarkupLanguageim-
port.
[17] A.Sedoglavic,Aprobabilisticalgorithmtotestlocalalgebraicobservabilityinpolynomialtime,JournalofSymbolicComputation33(2002)
735–755.doi:10.1006/jsco.2002.0532.
[18] J.Karlsson,M.Anguelova,M.Jirstrand,Anefficientmethodforstructuralidentifiabilityanalysisoflargedynamicsystems,IFACProceed-
ingsVolumes45(2012)941–946.doi:10.3182/20120711-3-BE-2027.00381.
[19] L. Ljung, T. Glad, On global identifiability for arbitrary model parametrizations, Automatica 30 (1994) 265–276. doi:10.1016/
0005-1098(94)90029-9.
[20] M.P.Saccomani,S.Audoly,L.D’Angio`,Parameteridentifiabilityofnonlinearsystems:Theroleofinitialconditions,Automatica39(2003)
619–632.doi:10.1016/S0005-1098(02)00302-3.
[21] G.Bellu,M.P.Saccomani,S.Audoly,L.D’Angio`,DAISY:Anewsoftwaretooltotestglobalidentifiabilityofbiologicalandphysiological
systems,ComputerMethodsandProgramsinBiomedicine88(2007)52–61.doi:10.1016/j.cmpb.2007.07.002.
[22] N.Meshkat,C.E.-Z.Kuo,J.DiStefano, Onfindingandusingidentifiableparametercombinationsinnonlineardynamicsystemsbiology
modelsandCOMBOS:Anovelwebimplementation,PLoSONE9(2014)e110261.doi:10.1371/journal.pone.0110261.
[23] K.Thomaseth,M.P.Saccomani, LocalidentifiabilityanalysisofnonlinearODEmodels:Howtodetermineallcandidatesolutions, IFAC-
PapersOnLine51(2018)529–534.doi:10.1016/j.ifacol.2018.03.089.
[24] A.Varghese, S.Narasimhan, N.Bhatt, Aprioriparameteridentifiabilityincomplexreactionnetworks, IFAC-PapersOnLine51(2018)
760–765.doi:10.1016/j.ifacol.2018.09.162.
[25] M.P.Saccomani, G.Bellu, S.Audoly, L.D’Angio´, AnewversionofDAISYtoteststructuralidentifiabilityofbiologicalmodels, in:
ComputationalMethodsinSystemsBiology,2019,pp.329–334.doi:10.1007/978-3-030-31304-3_21.
[26] H.Hong,A.Ovchinnikov,G.Pogudin,C.Yap, SIAN:SoftwareforstructuralidentifiabilityanalysisofODEmodels, Bioinformatics35
(2019)2873–2874.doi:10.1093/bioinformatics/bty1069.
[27] H.Hong,A.Ovchinnikov,G.Pogudin,C.Yap, Globalidentifiabilityofdifferentialmodels, CommunicationsonPureandAppliedMathe-
matics73(2020)1831–1879.doi:10.1002/cpa.21921.
**Combiningaprobabilisticandanalyticalcriterioninonealgorithm, theauthorsperformaprioristructuralidentifiability
analysisefficientlyandquickly.ThealgorithmisavailableintheSIANMaplesoftwarepackage.
[28] A.F.Villaverde, Observabilityandstructuralidentifiabilityofnonlinearbiologicalsystems, Complexity2019(2019)1–12.doi:10.1155/
2019/8497093.
[29] D.J.Bates,J.D.Hauenstein,N.Meshkat,Identifiabilityandnumericalalgebraicgeometry,PLOSONE14(2019)e0226299.doi:10.1371/
journal.pone.0226299.
[30] O.T.Chis,J.R.Banga,E.Balsa-Canto, Structuralidentifiabilityofsystemsbiologymodels:Acriticalcomparisonofmethods, PLoSONE
6(2011)e27755.doi:10.1371/journal.pone.0027755.
13

[31] A.Raue,J.Karlsson,M.P.Saccomani,M.Jirstrand,J.Timmer,Comparisonofapproachesforparameteridentifiabilityanalysisofbiological
systems,Bioinformatics30(2014)1440–1448.doi:10.1093/bioinformatics/btu006.
[32] D.Joubert,J.D.Stigter,J.Molenaar, Anefficientproceduretoassistinthere-parametrizationofstructurallyunidentifiablemodels, Mathe-
maticalBiosciences323(2020)108328.doi:10.1016/j.mbs.2020.108328.
**Usingacombinationofnumericalandalgebraicmethods, theauthorsprovideanincrediblyfastalgorithmforassessing
structuralidentifiability.Theirapproachusessensitivityanalysistoprovidecandidatesforfurthersymbolicanalysis,before
computingnewalgebraicrelationsforthenon-identifiableparameters.
[33] S.Hengl,C.Kreutz,J.Timmer,T.Maiwald, Data-basedidentifiabilityanalysisofnon-lineardynamicalmodels, Bioinformatics23(2007)
2612–2618.doi:10.1093/bioinformatics/btm382.
[34] S.A.Murphy,A.W.vanderVaart, Onprofilelikelihood, JournaloftheAmericanStatisticalAssociation95(2000)449.doi:10.2307/
2669386.
[35] A. Raue, C. Kreutz, T. Maiwald, J. Bachmann, M. Schilling, U. Klingmu¨ller, J. Timmer, Structural and practical identifiability anal-
ysis of partially observed dynamical models by exploiting the profile likelihood, Bioinformatics 25 (2009) 1923–1929. doi:10.1093/
bioinformatics/btp358.
[36] O.M.Brastein,B.Lie,R.Sharma,N.-O.Skeie,Parameterestimationforexternallysimulatedthermalnetworkmodels,EnergyandBuildings
191(2019)200–210.doi:10.1016/j.enbuild.2019.03.018.
*Extensionoftheprofilelikelihoodmethodfor2Dlikelihoodprofilesthatallowforanalysisofpairwiseparameterinterdepen-
dence.
[37] C.Kreutz,Aneasyandefficientapproachfortestingidentifiability,Bioinformatics34(2018)1913–1921.doi:10.1093/bioinformatics/
bty035.
**Fastalternativemethodtoteststructuralandpracticalidentifiabilitywithouttheneedtocalculatetheprofilelikelhoodfor
eachmodelparameter.
[38] A.Raue,C.Kreutz,F.J.Theis,J.Timmer,JoiningforcesofBayesianandfrequentistmethodology:Astudyforinferenceinthepresenceof
non-identifiability,Phil.Trans.Roy.Soc.A371(2013)20110544.doi:10.1098/rsta.2011.0544.
[39] S.Gupta,R.E.C.Lee,J.R.Faeder,ParalleltemperingwithLASSOformodelreductioninsystemsbiology,PLOSComputationalBiology
16(2020)e1007669.doi:10.1371/journal.pcbi.1007669.
[40] K.Busch, K.Klapproth, M.Barile, M.Flossdorf, T.Holland-Letz, S.M.Schlenner, M.Reth, T.Ho¨fer, H.-R.Rodewald, Fundamental
propertiesofunperturbedhaematopoiesisfromstemcellsinvivo,Nature518(2015)542–546.doi:10.1038/nature14242.
[41] I.David,A.Ricard,Aunifiedmodelforinclusiveinheritanceinlivestockspecies,Genetics212(2019)1075–1099.doi:10.1534/genetics.
119.302375.
[42] R.Duchesne,A.Guillemin,F.Crauste,O.Gandrillon, Calibration,selectionandidentifiabilityanalysisofamathematicalmodelofthein
vitroerythropoiesisinnormalandperturbedcontexts,InSilicoBiology13(2019)55–69.doi:10.3233/ISB-190471.
[43] W.Zhou,R.Huang,K.Liu,W.Zhang, Anovelinterval-basedapproachforquantifyingpracticalparameteridentifiabilityofalithium-ion
batterymodel,InternationalJournalofEnergyResearch44(2020)3558–3573.doi:10.1002/er.5118.
[44] K.E.Johnson,G.R.Howard,D.Morgan,E.A.Brenner,A.L.Gardner,R.E.Durrett,W.Mo,A.Al’Khafaji,E.D.Sontag,A.M.Jarrett,
T.E.Yankeelov,A.Brock, Integratingtranscriptomicsandbulktimecoursedataintoamathematicalframeworktodescribeandpredict
therapeuticresistanceincancer,PhysicalBiology18(2020)016001.doi:10.1088/1478-3975/abb09c.
*Theauthorsemphasisepracticalidentifiabilityasacentralrequirementforthevalidityoftheirmodelpredictions.Itisachieved
byinclusionofsingle-cellRNA-SeqdataintotheODEmodelviaamachinelearningalgorithm.
[45] M.Nihtila¨,J.Virkkunen,Practicalidentifiabilityofgrowthandsubstrateconsumptionmodels,BiotechnologyandBioengineering19(1977)
1831–1850.doi:10.1002/bit.260191208.
14

[46] A.Holmberg,OnthepracticalidentifiabilityofmicrobialgrowthmodelsincorporatingMichaelis-Mententypenonlinearities,Mathematical
Biosciences62(1982)23–43.doi:10.1016/0025-5564(82)90061-X.
[47] H.Miao,X.Xia,A.S.Perelson,H.Wu,OnidentifiabilityofnonlinearODEmodelsandAapplicationsinviraldynamics,SIAMReview53
(2011)3–39.doi:10.1137/090757009.
[48] C.Gontier,J.-P.Pfister, Identifiabilityofabinomialsynapse, FrontiersinComputationalNeuroscience14(2020).doi:10.3389/fncom.
2020.558477.
*AnalternativedefinitionofpracticalidentifiabilityisprovidedbyGontierandPfisterwhichisindependentofthespecificdata
realization.Thismethodallowstostudyhowpracticalidentifiabilityisaffectedbydifferentexperimentalprotocols.However,
itrequiresanestedhierarchyofcompetingmodelswhichisnotclearaprioriforcomplexmodelsasusedfrequentlyinsystems
biology.
[49] M.P.Saccomani,K.Thomaseth, Theunionbetweenstructuralandpracticalidentifiabilitymakesstrengthinreducingoncologicalmodel
complexity:Acasestudy,Complexity2018(2018)1–10.doi:10.1155/2018/2380650.
[50] M.C.Neale,M.B.Miller, Theuseoflikelihood-basedconfidenceintervalsingeneticmodels, BehaviorGenetics27(1997)113–120.
doi:10.1023/A:1025681223921.
[51] R.Ochoa-Fernandez,N.B.Abel,F.-G.Wieland,J.Schlegel,L.-A.Koch,J.B.Miller,R.Engesser,G.Giuriani,S.M.Brandl,J.Timmer,
W.Weber,T.Ott,R.Simon,M.D.Zurbriggen, Optogeneticcontrolofgeneexpressioninplantsinthepresenceofambientwhitelight,
NatureMethods17(2020)717–725.doi:10.1038/s41592-020-0868-y.
[52] N. Schneider, F.-G. Wieland, D. Kong, A. A. M. Fischer, M. Ho¨rner, J. Timmer, H. Ye, W. Weber, Liquid-liquid phase separation of
light-inducibletranscriptionfactorsincreasestranscriptionactivationinmammaliancellsandmice, ScienceAdvances7(2021)eabd3568.
doi:10.1126/sciadv.abd3568.
[53] I.Siekmann,J.Sneyd,E.J.Crampin,MCMCcandetectnonidentifiablemodels,BiophysicalJournal103(2012)2275–2286.doi:10.1016/
j.bpj.2012.10.024.
[54] K.E.Hines, T.R.Middendorf, R.W.Aldrich, Determinationofparameteridentifiabilityinnonlinearbiophysicalmodels: ABayesian
approach,JournalofGeneralPhysiology143(2014)401–416.doi:10.1085/jgp.201311116.
[55] Y.Zuo,S.Sarkar,M.T.Corwin,K.Olson,R.D.Badawi,G.Wang, Structuralandpracticalidentifiabilityofdual-inputkineticmodelingin
dynamicPETofliverinflammation,PhysicsinMedicine&Biology64(2019)175023.doi:10.1088/1361-6560/ab1f29.
[56] M.J.Simpson,R.E.Baker,S.T.Vittadello,O.J.Maclaren, Practicalparameteridentifiabilityforspatio-temporalmodelsofcellinvasion,
JournalofTheRoyalSocietyInterface17(2020)20200055.doi:10.1098/rsif.2020.0055.
*Bymeansofspatio-temporalmodels, theauthorsshowthatprofilelikelihoodleadstothesameresultsastheestablished
MCMCapproachwhilebeingoneorderofmagnitudefastertocompute.
[57] M.Joshi,A.Seidel-Morgenstern,A.Kremling,Exploitingthebootstrapmethodforquantifyingparameterconfidenceintervalsindynamical
systems,MetabolicEngineering8(2006)447–455.doi:10.1016/j.ymben.2006.04.003.
[58] L.Sachs,AppliedStatistics,SpringerSeriesinStatistics,SpringerNewYork,NewYork,NY,1984.doi:10.1007/978-1-4612-5246-7.
[59] C.Kreutz,A.Raue,J.Timmer, Likelihoodbasedobservabilityanalysisandconfidenceintervalsforpredictionsofdynamicmodels, BMC
SystemsBiology6(2012)120.doi:10.1186/1752-0509-6-120.
[60] G.Cedersund, Predictionuncertaintyestimationdespiteunidentifiability:Anoverviewofrecentdevelopments, in:UncertaintyinBiology,
2016,pp.449–466.doi:10.1007/978-3-319-21296-8_17.
[61] K.Rateitschak,F.Winter,F.Lange,R.Jaster,O.Wolkenhauer, Parameteridentifiabilityandsensitivityanalysispredicttargetsforenhance-
mentofSTAT1activityinpancreaticcancerandstellatecells, PLoSComputationalBiology8(2012)e1002815.doi:10.1371/journal.
pcbi.1002815.
[62] S.S.Bhonsale, B.Stokbroekx, J.VanImpe, Assessmentoftheparameteridentifiabilityofpopulationbalancemodelsforairjetmills,
Computers&ChemicalEngineering143(2020)107056.doi:10.1016/j.compchemeng.2020.107056.
15

[63] H.G.Frøysa,H.J.Skaug,G.Alendal, Experimentaldesignforparameterestimationinsteady-statelinearmodelsofmetabolicnetworks,
MathematicalBiosciences319(2020)108291.doi:10.1016/j.mbs.2019.108291.
[64] R.Mun˜oz-Tamayo,L.Puillet,J.B.Daniel,D.Sauvant,O.Martin,M.Taghipoor,P.Blavy,Review:Tobeornottobeanidentifiablemodel.
Isthisarelevantquestioninanimalsciencemodelling?,Animal12(2018)701–712.doi:10.1017/S1751731117002774.
[65] T.Gross,N.Blu¨thgen, Identifiabilityandexperimentaldesigninperturbationstudies, Bioinformatics36(2020)i482–i489.doi:10.1093/
bioinformatics/btaa404.
[66] L.Bandiera,D.Gomez-Cabeza,J.Gilman,E.Balsa-Canto,F.Menolascina,Optimallydesignedmodelselectionforsyntheticbiology,ACS
SyntheticBiology9(2020)3134–3144.doi:10.1021/acssynbio.0c00393.
[67] A.Raue,V.Becker,U.Klingmu¨ller,J.Timmer, Identifiabilityandobservabilityanalysisforexperimentaldesigninnonlineardynamical
models,Chaos20(2010)45105.doi:10.1063/1.3528102.
[68] B.Steiert,A.Raue,J.Timmer,C.Kreutz, Experimentaldesignforparameterestimationofgeneregulatorynetworks, PLoSONE7(2012)
e40052.doi:10.1371/journal.pone.0040052.
[69] A.Tivay,X.Jin,A.K.-Y.Lo,C.G.Scully,J.-O.Hahn,Practicaluseofregularizationinindividualizingamathematicalmodelofcardiovas-
cularhemodynamicsusingscarcedata,FrontiersinPhysiology11(2020).doi:10.3389/fphys.2020.00452.
[70] Q.P.He,J.Wang, Applicationofsystemsengineeringprinciplesandtechniquesinbiologicalbigdataanalytics: Areview, Processes8
(2020)951.doi:10.3390/pr8080951.
[71] Z.Zi,Sensitivityanalysisapproachesappliedtosystemsbiologymodels,IETSystemsBiology5(2011)336–346.doi:10.1049/iet-syb.
2011.0015.
[72] A.Pironet,P.D.Docherty,P.C.Dauby,J.G.Chase,T.Desaive, Practicalidentifiabilityanalysisofaminimalcardiovascularsystemmodel,
ComputerMethodsandProgramsinBiomedicine171(2019)53–65.doi:10.1016/j.cmpb.2017.01.005.
[73] T.Maiwald,H.Hass,B.Steiert,J.Vanlier,R.Engesser,A.Raue,F.Kipkeew,H.H.Bock,D.Kaschek,C.Kreutz,J.Timmer, Drivingthe
modeltoitslimit:Profilelikelihoodbasedmodelreduction,PLoSONE11(2016)e0162366.doi:10.1371/journal.pone.0162366.
[74] C.To¨nsing,J.Timmer,C.Kreutz, Profilelikelihood-basedanalysesofinfectiousdiseasemodels, StatisticalMethodsinMedicalResearch
27(2018)1979–1998.doi:10.1177/0962280217746444.
*Thisstudyappliesprofilelikelihood-basedidentifiabilityanalysistoinfectiousdiseasesmodels, whicharebasedonODE
models similarlyto systems biologycontext. Using profile likelihood, a stepwisedata-based model reductionprocedure is
shownforaZikavirusmodel.
[75] L.Cucurull-Sanchez, M.J.Chappell, V.Chelliah, S.Y.AmyCheung, G.Derks, M.Penney, A.Phipps, R.S.Malik-Sheriff, J.Timmis,
M.J.Tindall,P.H.Graaf,P.Vicini,J.W.T.Yates, Bestpracticestomaximizetheuseandreuseofquantitativeandsystemspharmacology
models: RecommendationsfromtheUnitedKingdomquantitativeandsystemspharmacologynetwork, CPT:Pharmacometrics&Systems
Pharmacology8(2019)259–272.doi:10.1002/psp4.12381.
[76] D.L.Janze´n,M.Jirstrand,M.J.Chappell,N.D.Evans,Threenovelapproachestostructuralidentifiabilityanalysisinmixed-effectsmodels,
ComputerMethodsandProgramsinBiomedicine171(2019)141–152.doi:10.1016/j.cmpb.2016.04.024.
16