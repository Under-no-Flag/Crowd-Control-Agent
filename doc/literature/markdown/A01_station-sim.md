| SIMULATING |     | CROWDS    |     | REAL | TIME     |        | AGENT-BASED |     |
| ---------- | --- | --------- | --- | ---- | -------- | ------ | ----------- | --- |
|            |     |           |     | IN   | WITH     |        |             |     |
|            |     | MODELLING |     |      | PARTICLE | FILTER |             | ∗   |
|            |     |           |     | AND  | A        |        |             |     |
APREPRINT
|     | NickMalleson† |     |     | KevinMinors |     |     | Le-MinhKieu |     |
| --- | ------------- | --- | --- | ----------- | --- | --- | ----------- | --- |
SchoolofGeography LeedsInstituteforDataAnalytics LeedsInstituteforDataAnalytics
9102 peS 02  ]AM.sc[  1v79390.9091:viXra
|     | UniversityofLeeds |     | UniversityofLeeds |     |     |     | UniversityofLeeds |     |
| --- | ----------------- | --- | ----------------- | --- | --- | --- | ----------------- | --- |
|     | Leeds,LS29JT,UK   |     | Leeds,LS29JT,UK   |     |     |     | Leeds,LS29JT,UK   |     |
n.s.malleson@leeds.ac.uk
|     | JonathanA.Ward      |     |     | AndrewA.West      |     |     | AlisonHeppenstall   |     |
| --- | ------------------- | --- | --- | ----------------- | --- | --- | ------------------- | --- |
|     | SchoolofMathematics |     |     | SchoolofGeography |     |     | AlanTuringInstitute |     |
|     | UniversityofLeeds   |     |     | UniversityofLeeds |     |     | BritishLibrary      |     |
|     | Leeds,LS29JT,UK     |     |     | Leeds,LS29JT,UK   |     |     | LondonNW12DB        |     |
September23,2019
ABSTRACT
Agent-based modelling is a valuable approach for systems whose behaviour is driven by the in-
teractions between distinct entities. They have shown particular promise as a means of modelling
crowds of people in streets, public transport terminals, stadiums, etc. However, the methodology
facesafundamentaldifficulty: therearenoestablishedmechanismsfordynamicallyincorporating
real-timedataintomodels. Thislimitssimulationsthatareinherentlydynamic,suchaspedestrian
movements,toscenariotestingof,forexample,thepotentialimpactsofnewarchitecturalconfigu-
rationsonmovements. Thispaperbeginstoaddressthisfundamentalgapbydemonstratinghowa
particlefiltercouldbeusedtoincorporaterealdataintoanagent-basedmodelofpedestrianmove-
mentsatruntime. Theexperimentsshowthatitisindeedpossibletouseaparticlefiltertoperform
online (real time) model optimisation. However, as the number of agents increases, the number
of individual particles (and hence the computational complexity) required increases exponentially.
Bylayingthegroundworkforthereal-timesimulationofcrowdmovements, thispaperhasimpli-
cationsforthemanagementofcomplexenvironments(bothnationallyandinternationally)suchas
transportationhubs,hospitals,shoppingcentres,etc.
Keywords Agent-basedmodelling·ParticleFilter·Dataassimilation·Crowdsimulation
1 Introduction
Agent-based modelling is a form of computer simulation that is well suited to modelling human systems [1, 2]. In
recentyearsithasemergedasanimportanttoolfordecisionmakerswhoneedtobasetheirdecisionsonthebehaviour
of crowds of people [3]. Such models, that simulate the behaviour of synthetic individual people (‘agents’), have
beenproventobeusefulastoolstoexperimentwithstrategiesforhumanitarianassistance[4],emergencyevacuations
[5, 6], religious festivals [7], crowd stampedes [8] etc. Although many agent-based crowd simulations have been
developed,thereisafundamentalmethodologicaldifficultythatmodellersface: therearenoestablishedmechanisms
∗This project has received funding from the European Research Council (ERC) under the European Union’s Horizon 2020
researchandinnovationprogramme(grantagreementNo.757455),throughaUKEconomicandSocialResearchCouncil(ESRC)
Future Research Leaders grant [number ES/L009900/1], and through an internship funded by the UK Leeds Institute for Data
Analytics(LIDA).
†Correspondingauthor

APREPRINT-SEPTEMBER23,2019
for incorporating real-time data into simulations [9–11]. Models are typically calibrated once, using historical data,
andthenprojectedforwardintimetomakeapredictionindependentlyofanynewdatathatmightarise. Althoughthis
makesthemeffectiveatanalysingscenariostocreateinformationthatcanbeusefulinthedesignofcrowdmanagement
policies,itmeansthattheycannotcurrentlybeusedtosimulaterealcrowdsystemsinrealtime.Withoutknowledgeof
thecurrentstateofasystemitisdifficulttodecideonthemostappropriatemanagementplanforemergingsituations.
Fortunately,methodsdoexisttoreliablyincorporateemergingdataintomodels.Dataassimilation(DA)isatechnique
thathasbeenwidelyusedinfieldssuchasmeteorology,hydrologyandoceanography,andisoneofthemainreasons
thatweatherforecastshaveimprovedsosubstantiallyinrecentdecades[12].Broadly,DAreferstoasuiteoftechniques
thatallowobservationaldatafromtherealworldtobeincorporatedintomodels[13]. Thismakesitpossibletomore
accuratelyrepresentthecurrentstateofthesystem,andthereforereducetheuncertaintyinfuturepredictions.
It is important to note the differences between the data assimilation approach used here and that of typical agent-
basedparameterestimation/calibration. Thefieldofoptimisation–findingsuitableestimatesfortheparametersof
algorithms–has(andcontinuestobe)anextremelywell-researchedfieldthatagent-basedmodellersoftendrawon.
For example, agent-based models regularly make use of sampling methods, such as Latin Hypercube sampling [14]
or evolutionary / heuristic optimisation algorithms such as simulated annealing [15], genetic algorithms, [16], and
approximateBayesiancomputation[17]. Therearealsonewsoftwaretoolsbecomingavailabletosupportadvanced
parameter exploration [18]. It is, however, worth noting that in most cases agent-based models are not calibrated
to quantitative data [14]. In the cases where parameter estimation does take place, it is typically performed as a
singlecalibrationstepinawaterfall-styledevelopmentprocess–e.g. design,implementation,calibration,validation.
Although there are some more recent studies that do attempt to re-calibrate model parameters dynamically during
runtime[e.g.19,20]thereisanother, morefundamental, differencetotypicalparameteroptimisation(beitstaticor
dynamic)andthedataassimilationapproach.
Evenifoptimalmodelparametershavebeenfound,therewillusuallybeadegreeofuncertaintyinthemodel. With
crowdsimulations,forexample,itisimpossibletoknowexactlyhowindividualswillbehaveinagivensituation–will
someoneturnleftorrightgiventwocompetingoptions? –norcanindividualparameterssuchaswalkingspeedever
beknownexactly. Dataassimilationalgorithmsuse‘stateestimation’tocalculatethedifferencebetweenthemodel
andthe‘true’stateoftheunderlyingsystematruntime. Theyarethenabletoadjustthecurrentmodelstateinorder
toconstrainamodel’scontinuedevolutionagainsttherealworld[11]. Althoughitispossibletore-calibratemodels
dynamicallyduringruntime(e.g. [19]),thiswouldnotreducethenaturaluncertaintythatarisesasstochasticmodels
evolve.
This paper is part of a wider programme of work3 whose main aim is to develop data assimilation methods that
can be used in agent-based modelling. The software codes that underpin the work discussed here are available in
full from the project code repository; see Appendix A. The work here focuses on one particular system – that of
pedestrianmovements–andoneparticularmethod–theparticlefilter. AparticlefilterisabruteforceBayesianstate
estimationmethodwhosegoalistoestimatethe‘true’stateofasystem,obtainedbycombiningamodelestimatewith
observationaldata,usinganensembleofmodelinstancescalledparticles. Whenobservationaldatabecomeavailable,
thealgorithmidentifiesthosemodelinstances(particles)whosestateisclosesttothatoftheobservationaldata, and
thenre-samplesparticlesbasedonthisdistance. Itisworthnotingthatonceanaccurateestimateofthecurrentstate
of the system has been calculated, predictions of future states should be much more reliable – c.f. the substantial
improvements in weather forecasting that have come about as a result of modern data assimilation methods [12].
Predictingfuturesystemstatesisbeyondthescopeofthispaperhowever.
Theoverallaimofthepaperisto:
quantifytheconditionsunderwhichatypicalparticlefilterisabletoreliablyestimatethe‘true’state
ofanunderlyingpedestriansystemthroughthecombinationofamodelledstateestimate,produced
usinganagent-basedmodel,andobservationaldata.
Thiswillbeachievedthroughanumberofexperimentsfollowingan‘identicaltwin’approach[10]. Theagent-based
modelisfirstexecutedtoproducehypotheticalrealdata–alsoknownaspseudo-truth[17]data–andthesedataare
assumed to be drawn from the real world. During data assimilation, observations are derived from the pseudo-truth
data. Thisapproachhastheadvantagethatthe‘true’systemstatecanbeknownprecisely,andsotheaccuracyofthe
particlefiltercanbecalculated. Inreality,thetruesystemstatecanneverbeknown.
Theagent-basedmodelunderstudyisdesignedtorepresentaverysimplepedestriansystem. Ithasbeenkeptinten-
tionally simple because the aim here is to experiment with the particle filter, not to accurately simulate a pedestrian
system. Were the model more complicated it would become more difficult to understand the internal uncertainties,
3http://dust.leeds.ac.uk/
2

APREPRINT-SEPTEMBER23,2019
whichwouldinturnmakeitmoredifficulttounderstandhowwelltheparticlefilterwasabletohandletheseuncer-
tainties. Themodelissufficientlycomplextoallowtheemergenceofcrowding, soitsdynamicscouldnotbeeasily
replicatedbyasimplermathematicalmodel–asper[9]and[11]–butisotherwiseassimpleaspossible. Crowding
occursbecausetheagentshaveavariablemaximumspeed,thereforesloweragentsholdupfasteroneswhoarebehind
them. Theonlyuncertaintyinthemodel,whichtheparticlefilteristaskedwithmanaging,occurswhenafasteragent
mustmakearandomchoicewhethertomoveroundasloweragenttotheleftorright.Withoutthatuncertainbehaviour
themodelwouldbedeterministic. Amorerealisticcrowdsimulation[e.g.8]wouldexhibitmuchmorecomplicated
behaviouraldynamics.
Thepaperisoutlinedasfollows: Section2reviewstherelevantliterature; Section3outlinesthemethods,including
adescriptionoftheagentbasedmodelandparticlefilter; Section4outlinestheexperimentsthatareconductedand
theirresults;andSection5drawsconclusionsandoutlinesopportunitiesforfuturework.
2 Background
2.1 Agent-BasedCrowdModelling
One of the core strengths of agent-based modelling is its ability to replicate hetereogeneous individuals and their
behaviours. Theseindividualscanbereadilyplacedwithinanaccuraterepresentationoftheirphysicalenvironment,
thus creating a potentially powerful tool for managing complex environments such as urban spaces. Understanding
how pedestrians are likely to move around different urban environments is an important policy area. Recent work
using agent-based models have shown value in simulating applications from the design of railway stations [22, 23],
theorganisationsofqueues[24],thedangersofcrowding[8]andthemanagementofemergencyevacuations[25].
However, a drawback with all agent-based crowd simulations – aside from a handful of exceptions discussed below
– is that they are essentially models of the past. Historical data are used to estimate suitable model parameters and
models are evolved forward in time regardless of any new data that might arise. Whilst this approach has value for
exploring the dynamics of crowd behaviour, or for general policy or infrastructure planning, it means that models
cannotbeusedtosimulatecrowddynamicsinrealtime. Thedriversofthesesystemsarecomplex,hencethemodels
arenecessarilyprobabilistic. Thismeansthatacollectionofmodels(oranensemble)willrapidlydivergefromeach
otherandfromtherealworldevenunderidenticalstartingconditions. Thisissuehasfosteredanemerginginterestin
themeansofbetterassociatingmodelswithempiricaldatafromthetargetsystem[see,e.g.,10,11,26].
2.2 Data-DrivenAgent-BasedModelling
TheconceptofData-DrivenAgent-BasedModelling(DDABM)emergedfrombroaderworkindata-drivenapplication
systems [27] that aims to enhance or refine a model at runtime using new data. One of the most well developed
modelsinthisdomainisthe‘WIPER’system[6]. Thisusesstreamingdatafrommobiletelephonetowerstodetect
crisis events and model pedestrian behaviour. When an event is detected, an ensemble of agent-based models are
instantiatedfromstreamingdataandthenvalidatedinordertoestimatewhichensemblemodelmostcloselycaptured
theparticularcrisisscenario[28].Althoughinnovativeinitsuseofstreamingdata,theapproachisotherwiseconsistent
withtraditionalmethodsformodelvalidationbasedonhistoricaldata[19]. Similarattemptshavebeenmadetomodel
solarpaneladoption[29], railtravel[30], crime[9], birdflocking[20]andaggregatepedestrianbehaviour[11], but
whilstpromising,thesemodelscontaintheirownlimitations. Forexample,theyeitherassumethatagentbehaviours
can be proxied by simple regression models [29] (which will make it impossible to use more advanced behavioural
frameworks to encapsulate the more interesting features of agent behaviour), are calibrated manually [30] (which is
infeasible in most cases), optimse model parameters dynamically but not the underlying model state (which might
havedivergedsubstantiallyfromreality)[20],oraresimpleenoughtobeapproximatedbyanaggregatemathematical
model[9,11],neglectingtheimportanceofusingagent-basedmodellinginthefirstplace.
Therearetwostudiesofdirectrelevance. Thefirstisthatof[31], whodevelopedanagent-basedmodelofanevac-
uationcoupledwithaparticlefiltertoconductreal-timedataassimilation. Thispaperpresentsanovelmathematical
approachthatcanmapobservationsfromasimpletoacomplexdomain. Intheauthors’example,simulateddatafrom
hypotheticalpopulationcountersaremappedtothecomplexagent-basedmodel,whichrepresentstheheterogeneous
locationsoftheindividualagents. Althoughitisbeyondthescopeofthestudyhere, theproposedmappingmethod
will be useful for future work that experiments with variations in the complexity of the observations that are drawn
fromtherealworld(e.g. examininghowwelltheparticlefiltercanperformwhenpresentedwithaggregatepopulation
countsratherthanindividualagentlocations).
The second study is that of [10] who investigated the viability of simulating individual movements in an indoor
environment using streams of real-time sensor data to perform dynamic state estimation. As with this paper, the
3

APREPRINT-SEPTEMBER23,2019
authors used an ‘identical twin’ experimental framework; the agent-based model is used to create pseudo-realistic
data rather than using those from real-world sensors. Next, an ensemble of models were developed to represent the
targetsystemwithaparticlefilterusedtoconstrainthemodelstothehypotheticalreality. Anewparticleresampling
method (‘component set resampling’) was also proposed that is shown to mitigate the particle deprivation problem
(seeSection2.3formoredetails). Theresearchpresentedwithinthispaperbuildson[10]by: (i)attemptingtoapply
data assimilation to a system that exhibits emergence; and (ii) performing more rigorous experiments to assess the
conditionsunderwhichaparticlefilterisappropriateforassimilatingdataintoagent-basedcrowdmodels.
2.3 DataAssimilationandtheParticleFilter
‘Dataassimilation’referstoasuiteofmathematicalapproachesthatarecapableofusingup-to-datedatatoadjustthe
state of a running model, allowing it to more accurately represent the current state of the target system. They have
beensuccessfullyusedinfieldssuchasmeteorology,whereinrecentyears7-dayweatherforecastshavebecomemore
accuratethan5-dayforecastswereinthe1990s[32];partlyduetoimprovementsindataassimilationtechniques[12].
Theneedfordataassimilationwasinitiallybornoutofdatascarcity; numericalweatherpredictionmodelstypically
have two orders of magnitude more degrees of freedom than they do observation data. Initially the problem was
addressedusinginterpolation[e.g.33,34],butthissoonprovedinsufficient[12]. Theeventualsolutionwastousea
combinationofobservationaldataandthepredictionsofshort-rangeforecasts(i.e. amodel)tocreatethefullinitial
conditions(the‘firstguess’)foramodelofthecurrentsystemstatethatcouldthenmakeforecasts. Ineffect,thebasic
premiseisthatbycombiningadetailedbutuncertainmodelofthesystemwithsparsebutlessuncertaindata,“allthe
availableinformation”canbeusedtoestimatethetruestateofthetargetsystem[35].
Aparticlefilterisonlyoneofmanydifferentmethodsthathavebeendevelopedtoperformdataassimilation. Others
includetheSuccessiveCorrectionsMethod, OptimalInterpolation, 3D-Var, 4D-Var, andvariousvariantsofKalman
Filtering [36], but it is beyond the scope of the paper to review all of these methods in detail. The particle filter
methodischosenherebecausetheyarenon-parametricmethodsandarebettersuitedtoperformingdataassimilation
in systems that have non-linear and non-Gaussian behaviour [26], such as agent-based models. In fact, agent-based
modelsaretypicallyformulatedascomputerprogramsratherthaninthemathematicalformsrequiredofmanydata
assimilationmethods,suchastheKalmanfilteranditsvariants[10].
TheparticlefilterisabruteforceBayesianstateestimationmethod.Thegoalistoestimateaposteriordistribution(i.e.
theprobabilitythatthesystemisinaparticularstateconditionedontheobserveddata)usinganensembleofmodel
instances, called particles. Each particle has an associated weight, normalised to sum to one, that are drawn from a
priordistribution. Inthedataassimilationstep(discussedshortly)eachparticleisconfrontedwithobservationsfrom
the(pseudo)realsystemandweightsareadjusteddependingonthelikelihoodthataparticlecouldhaveproducedthe
observations. Unlikemostotherdataassimilationmethods,aparticlefilterdoesnotactuallyupdatetheinternalstates
ofitsparticles. Instead,theworstperformingparticles–thosethatareleastlikelytohavegeneratedtheobservations
–areremovedfromsubsequentiterations,whereasbetterperformingparticlesareduplicated. Thishastheadvantage
that, when performing data assimilation on an agent-based model, it is not necessary to derive a means of updating
unstructured variables. For example, it is not clear how data assimilation approaches that have been designed for
mathematicalmodelsthatconsistofpurelynumericalvalueswillupdatemodelsthatcontainagentswithcategorical
variables.
Aparticlefilter(PF)P attimetwithN particlesistheset
t
P = (cid:8) (xi,wi):i∈{1,...,N} (cid:9) , (1)
t t t
wherexi isthestateofthei-thparticlewithassociatedweightwi,whicharesubjecttothecondition (cid:80)N wi = 1
t t i=1 t
for all t. The general method of the particle filter is to use P and new information in the form of observations to
t
determineP .
t+1
There are many different PF methods. The standard form is the sequential importance sampling (SIS) PF which
selectstheweightsusingimportancesampling[37,38]. Theparticlesaresampledfromanimportancedensity[39].
OnepitfalloftheSISPFisparticledegeneracy.Thisoccurswhentheweightsofalltheparticlestendtozeroexceptfor
oneparticlewhichhasaweightveryclosetoone. Thisresultsinthepopulationofparticlesbeingaverypoorestimate
for the posterior distribution. One method to prevent particle degeneracy is to resample the particles, duplicating
particleswithahighweightanddiscardingparticleswithalowweight. Theprobabilityofaparticlebeingresampled
isproportionaltoitsweight;knownasthesequentialimportanceresampling(SIR)PF.Theparticlescanberesampled
in a variety of different ways, including multinomial, stratified, residual, systematic, and component set resampling
[10, 40, 41]. Although resampling helps to increase the spread of particle weights, it is often not sufficient [36]. In
asimilarmannertoparticledegenerationintheSISPF,particlecollapsecanoccurintheSIRPF.Thisoccurswhen
onlyoneparticleisresampledsoeveryparticlehasthesamestate. OneofthemaindrawbackswithPFmethods,as
4

APREPRINT-SEPTEMBER23,2019
manystudieshavefound[e.g.36,42],isthatthenumberofparticlesrequiredtopreventparticledegeneracyorcollapse
growsexponentiallywiththedimensionalityofthemodel.Thisisanongoingproblemthatwillberevisitedthroughout
thepaper. ItisworthnothingthattherearemanyotherPFsincludingtheauxiliarySIRPFandtheregularisedPF[43],
the merging PF [44], and the resample-move PF [45]. In Section 3.3, we will consider a SIR PF with systematic
resamplingbecauseitrankshigherinresamplingqualityandcomputationalsimplicitycomparedtootherresampling
methods[41,46].
3 Method
3.1 TheAgent-BasedModel: StationSim
StationSimisasimpleagent-basedmodelthathasbeendesignedtoverylooselyrepresentthebehaviourofacrowdof
peoplemovingfromanentranceononesideofarectangularenvironmenttoanexitontheotherside.Thisisanalogous
toatrainarrivingatatrainstationandpassengersmovingacrosstheconcoursetoleave.Anumberofagents,N,which
variesinthelaterexperiments,arecreatedwhenthemodelstarts. Theyareabletoentertheenvironment(leavetheir
train) at a uniform rate through one of three entrances. They move across the ‘concourse’ and then leave by one of
the two exits. The entrances and exits have a set size, such that only a limited number of agents can pass through
theminanygiveniteration. Onceallagentshaveenteredtheenvironmentandpassedthroughtheconcoursethenthe
simulationends. ThemodelenvironmentisillustratedinFigure1,withthetrajectoriesoftwointeractingagentsfor
illustration.
Figure1: StationSimenvironmentwith3entranceand2exitdoors
.
The model has deliberately been designed to be extremely simple and does not attempt to match the behavioural
realism offered by more developed crowd models [8, 22, 23, 25]. The reason for this simplicity is so that: (1) the
modelcanexecuterelativelyquickly;(2)theprobabilisticelementsinthemodelarelimited(weknowpreciselyfrom
where probabilistic behaviour arises); (3) the model can be described fully using a relatively simple state vector, as
discussedinSection3.3.1. Importantly,themodelisabletocapturetheemergenceofcrowding. Thisresultsbecause
eachagenthasadifferentmaximumspeedthattheycantravelat. Therefore,whenafastagentapproachesaslower
one,theyattempttogetpastbymakingarandombinarychoicetomoveleftorrightaroundthem. Dependingonthe
agents in the vicinity, this behaviour can start to lead to the formation of crowds. To illustrate this, Figure 2 shows
the paths of the agents (2a) and the total agent density (2b) during an example simulation. The degree and location
ofcrowdingdependsontherandomallocationofmaximumspeedstoagentsandtheirrandomofdirectiontakento
avoidsloweragents;thesecannotbeestimatedapriori. Unlikeinpreviousworkwherethemodelsdidnotnecessarily
meetthecommoncriteriathatdefineagent-basedmodels[9,11,e.g.] thismodelrespectsthreeofthemostimportant
characteristics:
• individualheterogeneity–agentshavedifferentmaximumtravelspeeds;
• agentinteractions–agentsarenotallowedtooccupythesamespaceandtrytomovearoundsloweragents
whoareblockingtheirpath;
• emergence–crowdingisanemergentpropertyofthesystemthatarisesasaresultofthechoiceofexitthat
eachagentisheadingtoandtheirmaximumspeed.
Themodelcodeisrelativelyshortandeasytounderstand. ItiswritteninPython,andisavailableinitsentiretyatin
theprojectrepository[21].
5

APREPRINT-SEPTEMBER23,2019
(a)Individualtrailsshowingthepathstakenbyagents (b)Thetotalcrowddensityoverthesimulationrun.
Figure2: AnexampleofcrowdingintheStationSimmodel
3.2 DataAssimilation-IntroductionandDefinitions
DAmethodsarebuiltonthefollowingassumptions:
1. Although they have low uncertainty, observational data are often spatio-temporally sparse. Therefore there
are typically insufficient amounts of data to to describe the system in sufficient detail and a data-driven
approachwouldnotwork.
2. Modelsarenotsparse;theycanrepresentthetargetsystemingreatdetailandhencefillinthespatio-temporal
gapsinobservationaldatabypropagatingdatafromobservedtounobservedareas[36]. Forexample,some
parts of a building might be more heavily observed than others, so a model that assimilated data from the
observed areas might be able to estimate the state of the unobserved areas. However, if the underlying
systemsarecomplex,amodelwillrapidlydivergefromtherealsystemintheabsenceofuptodatedata[11].
3. Thecombinationamodelandup-to-dateobservationaldataallow“alltheavailableinformation”tobeused
todeterminethestateofthesystemasaccuratelyaspossible[35].
DA algorithms work by running a model forward in time up to the point that some new observational data become
available. Thisistypicallycalledthepredict step. Atthispoint,thealgorithmhasanestimateofthecurrentsystem
stateanditsuncertainty(theprior).Thenextstep,update,involvesusingthenewobservations,andtheiruncertainties,
toupdatethecurrentstateestimatetocreateaposteriorestimateofthestate. Astheposteriorhascombinedthebest
guessofthestatefromthemodelandthebestguessofthestatefromtheobservations,itshouldbeacloserestimate
ofthetruesystemstatethanthatwhichcouldbeestimatedfromtheobservationsorthemodelinisolation.
3.3 TheParticleFilter
Therearemanydifferentwaystoperformdataassimilation,asdiscussedinSection2.3.Here,apotentiallyappropriate
solution to the data assimilation problem for agent-based models is the particle filter – also known as a Bayesian
bootstrapfilterorasequentialMonteCarlomethod–whichrepresentstheposteriorstateusingacollectionofmodel
samples, called particles [10, 36, 47, 48]. Figure 3 illustrates the process of running a particle filter. Note that the
‘pseudo-truthmodel’isasingleinstanceoftheagent-basedmodelthatisusedasaproxyfortherealsystemasper
theidenticaltwinexperimentalframeworkthatwehaveadopted.
The data assimilation ‘window’ determines how often new observations are assimilated into the particle filter. The
sizeofthewindowisanimportantfactor–largerwindowsresultintheparticlesdeviatingfurtherfromtherealsystem
state–butherewefixthewindowat100iterations. Thesimulationterminateswhenallagentshaveleftthesystem.
3.3.1 TheStateVectorandTransitionFunction
Here, the state vector, at a time t, contains all the information that a transition function needs to iterate the model
→− →−
forward by one step, including all of the agent (i = {0,1,...,N}) parameters (p ) and variables (v ) as well as
i i
→−
globalmodelparameters P:
(cid:104) →− →− →− →− −→ −→ →− (cid:105)
S t = p 0 v 0 p 1 v 1 ... p N v N P (2)
6

APREPRINT-SEPTEMBER23,2019
Pseudo-
Observations
Truth (pseudo-
Model truth)
New set
Particles Reweight Resample of
Particles
Time (model
iterations) 0 1 2 . . . . . t-1 t Data Assimilation t t+1 t+2 . . . . . . .
Figure3: Flowchartofdataassimilationprocessusingaparticlefilter.
Asimilarstructure,theobservationvector,containsalloftheobservationsmadefromthe‘realworld’(inthiscasethe
→−
pseudo-truthmodel)atatimet. Here,theparticlefilterisonlyusedtoestimatethestateofthemodelsvariables(v ),
→− →− i
not any of the parameters (p and P) (although it is worth noting that parameter estimation is technically feasible
i
andwillbeexperimentedwithinfuturework). Also,thecurrentspeedofanagentcanbecalculatedfromitscurrent
location and the locations of the agents surrounding it, so in effect the observation vector only needs to include the
positionsoftheagentswiththeadditionofsomeGaussiannoise,(cid:15):
O =[ x y x y ... x y ] (3)
t 0 0 1 1 n n
Therefore in the experiments conducted here, all model parameters are fixed. Hence a further vector is required to
maptheobservationstothestatevectorthattheparticlescanactuallymanipulate. WedefinethepartialstatevectorS(cid:48)
tomatchtheshapeofO,i.e.:
S(cid:48) =[ x y x y ... x y ] (4)
t 0 0 1 1 n n
Thishastheeffectof‘pairing’agentsintheparticlestothoseinthepseudo-truthdata, inasimilarapproachtothat
takenby[10]. Itisworthnotingthat,becausetheparticlefilterwillnotbetaskedwithparameterestimation,thenthe
dataassimilationissomewhatsimplerthanitwouldbeinarealapplication. Forexample,oneoftheagentparameters
isusedtostorethelocationoftheexitoutoftheenvironmentthattheagentismovingtowards. Asthisparameteris
setaprioriforeachagent,thentheparticlefilterdoesnotneedtoestimatewheretheagentsareultimatelygoing,only
wheretheycurrentlyare.
3.3.2 Observationsfromthepseudo-truthdata
Inarealapplication,theparticlefilterwouldbeassimilatingdatainrealtimefromsensorsoftherealworld. Thisis
not the case here so instead, we take ‘observations’ from the pseudo-truth data (which are, as it happens, generated
by the StationSim model). Each particle evolves in time according to the StationSim dynamics and receives new
observations at regular intervals. Measurement error (i.e. noise, (cid:15)) is added to the observations (in the real world,
sensors observations will be noisy). Here, observations take the form of the (x,y) locations of all agents. This is
analogous to trackingall individuals in a crowd andproviding snapshots of their locationsat discrete points in time
totheparticlefilter. This‘syntheticobservation’isprobablymoredetailedthanreality, sofutureworkwillvarythe
amountofdetailprovidedtothealgorithm. Itwillfirstlyreducethenumberofagentswhoareobserved(e.g. tracking
onlysomepeople)andthenprovideonlyaggregatepopulationcounts(whichisanalogoustousingacameraorother
sensortocountthenumberofpeopleatacertainpoint).
3.3.3 ParticleWeights
Each particle in the particle filter has a weight associated with it that quantifies how similar a particle is to an ob-
servation. The weights are calculated at the end of each data assimilation window (i.e. when observations become
available). At the start of the following window the particles then evolve independently from each other [49]. The
weightsare,ineffect,theaveragedistancebetweenagentsinthatparticleandthecorrespondingagentsinStationSim
(recallthatthereisaone-to-onemappingbetweenagentsintheparticlesandagentsinthetruthmodel). Formally,let
xn(i,t)bethelocationofthei-thagentattimetinthen-thparticleforn∈{1,...,N}andletx(i,t)bethelocation
7

APREPRINT-SEPTEMBER23,2019
ofthei-thagentinStationSimfori∈{1,...,I}. Theerrorofthen-thparticle(cid:15)n(t)attimetisthengivenby
I
1(cid:88)
(cid:15)n(t)= |x(i,t)−xn(i,t)|, (5)
I
i=1
andtheparticlefiltererrorν(t)attimetisgivenby
N
1 (cid:88)
ν(t)= (cid:15)n(t),
N
n=1
(6)
N I
1 (cid:88)(cid:88)
= |x(i,t)−xn(i,t)|.
NI
n=1i=1
Itisworthnotingthat,becausetheagentlocationsaretheonlydatastoredinthepartialstatevector,theparticleerror
isequivalenttotheEuclideandistance(l -norm)betweentheparticlepartialstatevectorS(cid:48)andtheobservationvector
2 t
O ,
t
ν(t)=||S(cid:48)−O || . (7)
t t 2
Particleswithrelativelylargeerrorarelikelytoberemovedduringthesamplingprocedure(discussedinthefollowing
section),whereasthosewithlowerrorarelikelytobeduplicated.Inadditionfortheiruseinresampling,thepopulation
of particle weights can be used to gain insight into how well the particle filter is able to represent the ‘true’ system
stateoverall.
3.3.4 SamplingProcedure
Here,abootstrapfilterisimplementedwhichusessystematicresampling[10,26,36,41,50]. Thisbeginsbytaking
a random sample U from the uniform distribution on the interval [0,1/N] and then selecting N points Ui for i ∈
{1,...,N}ontheinterval[0,1]suchthat
Ui =(i−1)/N +U. (8)
Let the particles currently have locations x . Using the inversion method, we calculate the cumulative sum of the
i
normalisedparticleweightsw anddefinetheinversefunctionDofthiscumulativesum,thatis:
i
 
i−1 i
(cid:88) (cid:88)
D(u)=iforu∈ w
j
, w j. (9)
j=1 j=1
Finally,thenewlocationsoftheresampledparticlesaregivenbyx .
D(Ui)
AsdiscussedinSection2,awell-studiedissuethatparticlefiltersfaceisthatofparticledeprivation[42],whichrefers
totheproblemofparticlesconvergingtoasinglepointsuchthatallparticles,butone,vanish[51]. Here,theproblem
is addressed in two ways. Firstly by simply using large numbers of particles relative to the size of the state space
and,secondly,bydiversifyingtheparticles[52]–alsoknownasroughening,jittering,anddiffusing[53–55]. Ineach
iteration of the model we add Gaussian white noise to the particles’ state vector to increase their variance, which
increases particle diversity. This encourages a greater variety of particles to be resampled and therefore makes the
algorithmmorelikelytorepresentthestateoftheunderlyingmodel. Thismethodisaspecialcaseoftheresample-
movemethodpresentedin[45]. Theamountofnoisetoaddisakeyhyper-parameter–toolittleandithasnoeffect,
toomuchandthestateoftheparticlesmovesfarawayfromthetruestate–asdiscussedinthefollowingsection.
4 ExperimentalResults
4.1 OutlineoftheExperiments
Recall that the aim of the paper is to quantify the conditions under which a typical particle filter is able to reliably
estimate the ‘true’ state of an underlying pedestrian system through the combination of a modelled state estimate,
produced using an agent-based model, and observational data. By examining the error (i.e. the difference between
the particle filter estimate of the system state and the pseudo-truth data) under different conditions, the paper will
presentsomepreliminaryestimatesofthepotentialfortheuseofparticlefilteringinreal-timecrowdsimulation. In
particular,thepaperwillestimatetheminimumnumberofparticles(N )thatareneededtomodelasystemthathasa
p
givennumberofagents(N ). Althoughthedynamicsofthemodelusedherearesimplerthanthoseofmoreadvanced
a
8

APREPRINT-SEPTEMBER23,2019
crowdmodels,andhencetheparticlefilteristaskedwithaneasierproblemthanitwouldhavetosolveinareal-world
scenario,theseexperimentsprovidevaluableinsightintothegeneralpotentialofthemethodforcrowdsimulation.
Itiswellknownthatoneofthemaindrawbackswithaparticlefilteristhatthenumberofparticlesrequiredcanexplode
asthecomplexityofthesystemincreases[e.g.36,42]. Inthissystem,thecomplexityofthemodelisdeterminedby
thenumberofagents. AsoutlinedinSection3, randomnessisintroducedthroughagentinteractions. Thereforethe
fewer the number of agents, the smaller the chance of interactions occurring and the lower the complexity. As the
numberofagentsincreases,wefindthatthenumberofinteractionsincreasesexponentially(Figure5,discussedinthe
followingsection,willillustratethis). Thepaperwillalsoexperimentwiththeamountofparticlenoisethatneedsto
beincludedtoreducetheproblemofparticledeprivation(σ ),butthisisnotafocusoftheexperiments.
p
To quantify the ‘success’ of each parameter configuration – i.e. the number of particles N and amount of particle
p
noise σ that allow the particle filter to reliably represent a system of N agents – an estimate of the overall error
p a
associatedwithaparticularparticlefilterconfigurationisrequired. Thereareanumberofdifferentwaysthatthiserror
couldbecalculated. Here,wecalculatethemeanweightofeachparticleafterresamplingineverydataassimilation
window(theweightsvaryduringanexperimentbecauseinearlywindowstherearefewagentsandhenceverylittle
stochasticitysoparticleerrorsarelow).Thenwetakethemeanoftheseindividualparticleerrors.Inaddition,because
theresultsfromanindividualexperimentcanvaryslightly,eachparticleconfigurationisexecutedanumberoftimes,
M,andthemedianerroracrossexperimentsiscalculated.
Formally if ν(t,j) is the error of particle j in a data assimilation window t, and the total number of windows is T,
thenthetotalerrorofthatparticlefilterconfigurationacrossM experimentsis:
 
(cid:88)
Np (cid:80)T
ν(t)
E Np,σp,Na =median M t= T 1  (10)
j=1
wheremedian ()calculatesthemedianoverM experiments.
M
Insummary,theTable1outlinestheparametersthatareusedintheexperiments. Thereareanumberofothermodel
andparticlefilterparametersthatcanvary,butultimatelythesedonotinfluencetheresultsoutlinedhereandarenot
experimentedwith. Theparameters,andcode,areavailableinfullfromtheprojectrepository[21].
Table1: Mainparametersusedintheexperiments
Parameter Symbol Value/Range
Numberofagents N [2,40]
a
Numberofparticles N [1,10000]
p
Particlenoise σ [0.25,0.5]
p
Measurementnoise σ 1.0
m
Numberofexperiments(repetitions) M 20
Modeliterationsineachdataassimilationwindow - 100
4.2 Results
4.2.1 OverallError
Figure 4 plots the median of the mean error over all experiments to show how it varies with differing numbers of
agentsandparticles. Duetothecomputationaldifficultyinrunningexperimentswithlargenumbersofparticlesand
theneedforanexponentialincreaseinthenumberofparticleswiththenumberofagents(discussedindetailbelow),
therearefewerexperimentswithlargenumbersofparticlesandhencethetheexperimentsarenotdistributedevenly
acrosstheagents/particlesspace.Thustheerrorispresentedintheformofaninterpolatedheatmap.Broadlythereisa
reductioninerrorfromthebottom-rightcorner(fewparticles,manyagents)tothetopleftcorner(manyparticles,few
agents). Theresultsillustratethat,asexpected,thereisalargererrorwithincreasingnumbersofagentsbutthiscan
bemediatedwithlargernumbersofparticles. Notethelogarithmicscaleusedontheverticalaxis; anexponentially
greaternumberofparticlesisrequiredforeachadditionalagentincludedinthesimulation.
Therearetworeasonsforthisexponentialincreaseinthenumberofparticlesrequired.Firstly,asthenumberofagents
increasessodoesthedimensionalityofthestatespace. Also,andperhapsmoreimportantly,withadditionalagentsthe
chancesofcollisions, and hencestochasticbehaviour, increasesexponentially. ThisisillustratedbyFigure 5which
presentsthetotalnumberofcollisionsthatoccuracrossanumberofsimulationswithagivennumberofagents.
9

APREPRINT-SEPTEMBER23,2019
Figure4: Medianofthemeanerrorsafterresampling
Figure5: Thetotalnumberofcollisionsthatoccurgiventhenumberofagents. Thebluelinerepresentsapolynomial
regressionmodeloforder2with99%confidenceintervals.
Onitsown, theoverallparticlefiltererror(Figure4)revealslittleinformationaboutwhichconfigurationswouldbe
judged ‘sufficiently reliable’ to be used in practice. Therefore it is illuminating to visualise some of the results of
individual particle filter runs to see how the estimates of the individual agents’ locations vary, and what might be
consideredan‘acceptable’estimateofthetruestate. Figure6illustratesthestateofaparticlefilterwith10particles
and10agentsattheendofitsfirstdataassimilationwindow(afterresampling). Withonlytenagentsinthesystem
therearefew,ifany,collisionsandhenceverylittlestochasticity;allparticlesareabletorepresentthelocationsofthe
agentsaccurately.
Asthenumberofagentsincreases,collisionsbecomemuchmorelikelyandthechanceofaparticledivergingfromthe
pseudo-truthstateincreasesconsiderably. Itbecomesmorecommonthatnosingleparticlewillcorrectlycapturethe
behavioursofallagents. Thereforeevenafterresamplingtherearesomeagentswhoselocationstheparticlefilteris
10

APREPRINT-SEPTEMBER23,2019
100
80
60
40
20
0
0 25 50 75 100 125 150 175 200
X position
noitisop
Y
10 agents, 10 particles, 100 iterations
100
80
60
40
20
0
0 25 50 75 100 125 150 175 200
X position
noitisop
Y
10 agents, 10 particles, 200 iterations
Figure 6: State of a particle filter with 10 agents and 10 particles after 100 and 200 iterations (after resampling at
the end of the first and second data assimilation windows). Black squares illustrate the (pseudo) real locations of
theagentsandredcirclesrepresentthelocationsofthoseagentsaspredictedbyindividualparticles(inthiscaseall
particlespredicttheagents’locationsaccuratelyandhencetheredcirclesoverlap).
notabletoaccuratelyrepresent. Figure7illustratesafilterrunningwith40agentsandstillonly10particles. Thelong
blacklinesshowthelocationsofpseudo-realagentsandthecorrespondingagentsintheindividualparticles;itisclear
thatforsomeagentsnoneoftheparticleshavecapturedtheirpseudo-reallocations. Thisproblemcanbemediatedby
increasingthenumberofparticles. Figure4showedthatwithapproximately10,000particlestheerrorforsimulations
with40agentsdropstolevelsthatarecomparabletothesimulationsof10agents. Hencearuleofthumbisthatany
particlefilterwithanoverallerrorthatiscomparabletoaclearlysuccessfulfilter(i.e. Figure6)arereliablyestimating
thestateofthesystem.
100
80
60
40
20
0
0 25 50 75 100 125 150 175 200
X position
noitisop
Y
40 agents, 10 particles, 100 iterations
100
80
60
40
20
0
0 25 50 75 100 125 150 175 200
X position
noitisop
Y
40 agents, 10 particles, 200 iterations
Figure 7: State of a particle filter with 50 agents and 10 particles. Lines connecting black squares (the pseudo-real
agentlocations)toredcircles(particleestimateoftheagentlocation)showthatsomeparticleestimatesarealongway
fromthetrueagentlocations.
4.2.2 ImpactofResampling
Resamplingistheprocessofweightingallparticlesaccordingtohowwelltheyrepresentthepseudo-truthdata;those
with higher weights are more likely to be sampled and used in the following data assimilation window. This is
importanttoanalysebecauseitisthemeansbywhichtheparticlefilterimprovestheoverallqualityofitsestimates.
Figure8illustratestheimpactofresamplingontheerroroftheparticlefilter. Withfewerthan10agentsinthesystem
resamplingisunnecessarybecauseallparticlesareabletosuccessfullymodelthestateofthesystem. Withmorethan
10agents,however,itbecomesclearthatthepopulationofparticleswillrapidlydivergefromthepseudo-truthsystem
stateandresamplingisessentialforthefiltermanagetolimittheoverallerror.
11

APREPRINT-SEPTEMBER23,2019
Figure8: Medianofthemeanerrorsbeforeandafterresampling
4.2.3 ParticleVariance
As discussed in Section 3.3.4, the variance of the population of particles can be a reliable measure for estimating
whetherparticledeprivationisoccurring. Ifthereisverylittlevarianceintheparticles,thenitislikelythattheyhave
convergedclosetoasinglepointinthespaceofpossiblestates. Thisneedstobeavoidedbecause,insuchsituations,
itisextremelyunlikelythatanyparticleswillreliablyrepresentthestateoftherealsystem. Figure9illustratesthisby
visualisingthemeanerrorofallparticles,ν(t)(definedinEquation6),ineachdataassimilationwindow,t,andtheir
variance under different numbers of agents and particles. Note that each agent/particle configuration is executed 10
timesandtheresultsarevisualisedasboxplots. Also,simulationswithlargernumbersofagentsarelikelytorunfora
largernumberofiterations,butthelong-runningmodelsusuallyhaveveryfewagentsintheminlateriterations(most
haveleft,leavingonlyafewslowagents). Henceonlyerrorsupto600iterations,wheremostoftheagentshaveleft
theenvironmentinmostofthesimulations,areshown. ThegraphsinFigure9canbeinterpretedasfollows:
• With5agentsand10particlesthereisverylowerrorandlowvariance(solowthattheboxplotsaredifficult
tomakeoutonFigure9). Thissuggeststhatparticledeprivationisoccurring,buttherearesofewagentsthat
the simulation is largely deterministic so the particles are likely to simulate the pseudo-truth observations
accuratelyregardless.
• When the number of agents is increased to 30 agents and 10 particles, the errors are much larger. The
increasednon-linearityintroducedbythegreaternumberofagents(andhencegreaternumberofcollisions)
means that the population of particles, as a whole, is not able to simulate the pseudo-truth data. Although
particlevariancecanbehigh,noneoftheparticlesaresuccessfullysimulatingthetarget.
• Finally,with30agentsand10,000particles,theerrorsarerelativelylowincomparison,especiallyafterthe
firstfewdataassimilationwindows.
4.2.4 ParticleNoise
The number of particles (N ) is the most important hyper-parameter, but the amount of noise added to the particles
p
(σ ) is also important as this is the means by which particle deprivation is prevented. However, the addition of too
p
muchnoisewillpushaparticlealongwayawayfromthetrueunderlyingstate. Underthesecircumstances,although
particledeprivationisunlikelynoneoftheparticleswillbeclosetothetruestate. Toillustratethis,Figure10presents
the median error with a greater amount of noise (σ = 0.5). The overall pattern is similar to the equivalent graph
p
producedwithσ =0.25inFigure4–asthenumberofagentsinthesimulation(N )increasessodoesthenumberof
p a
particlesrequiredtomaintainlowerror(N )–buttheoverallerrorineachN /N combinationissubstantiallylarger
p a p
for the experiments with additional noise. Future work could explore the optimal amount of noise in more detail;
σ =0.25wasfoundtobethemostreliablethroughtrialanderror.
12

APREPRINT-SEPTEMBER23,2019
Figure9: Meanerrorandvarianceofparticlesunderdifferentcombinationsofthenumberofparticlesandnumberof
agents
5 DiscussionandFutureWork
5.1 Discussion
Thispaperhasexperimentedwiththeuseofasequentialimportanceresampling(SIR)particlefilter(PF)asameans
of dynamically incorporating data into a simple agent-based model of a pedestrian system. The results demonstrate
thatitispossibletouseaparticlefiltertoperformdynamicadjustmentofthemodel. However, theyalsoshowthat
(asexpected[36,56])asthedimensionalityofthesystemincreases,thenumberofparticlesrequiredtomaintainan
acceptableapproximationerrorgrowsexponentially. Thereasonforthisisbecause,asthedimensionalityincreases,
itbecomeslesslikelythatanindividualparticlewillhavethe‘correctcombination’ofvalues[26]. Inthiswork,the
dimensionalityisproportionaltothenumberofagents. Atmost10,000particleswereused,whichwassufficientfor
asimulationwith30-40agents. However,foramorecomplexandrealisticmodelcontaininghundredsorthousands
ofagents, thenumberofparticlesrequiredwouldmostlikelynumberinthemillions. Theparticlefilterusedinthis
studywasprovidedwithmoreinformationthanwouldnormallybeavailable. Forexample,informationwassupplied
asfixedparametersonwheneachagententeredthesimulation,theirmaximumspeeds,andtheirchosendestinations.
Thereforetheonlyinformationthattheparticlefilterwaslackingwastheactuallocationsoftheagentsandwhether
13

APREPRINT-SEPTEMBER23,2019
Figure10: Medianofthemeanerrorsafterresamplingwithadditionalnoise(σ =0.5).
they would chose to move left or right to prevents a collision with another agent. It is entirely possible to include
these agent-level parameters in the state vector, but this would further increase the size of the state space and hence
thenumberofparticlesrequired. Thisisanimportantcaveatasinareal-worldsituationitisveryunlikelythatsuch
detailwouldbeavailable. Futureworkshouldbegintoexperimentwiththenumberofparticlesthatwouldberequired
whenobservationaldatathataremoreakintothoseavailableintherealworldareused.
ThereareanumberofpossibleimprovementsthatcouldbemadetothebasicSIRparticlefiltertoreducethenumber
of particles required. For example, [10] propose component set resampling – details below – but exploring these
furtherisbeyondthescopeofthispaper. Overall, theseresultsreflectthoseofotherstudieswhichdemonstratethat
particlefilteringhasvalueforsimulationswithrelativelyfewagentsandinteractions[e.g.10,31,57]butthatthelarge
dimensionalityofapedestriansystemposesproblemsforthestandard(unmodified)bootstrapfilter.
5.2 Improvementstotheparticlefilter
Thereareanumberofadaptionstothemainparticlefilteringalgorithmthatmightmakethemethodmoreamenableto
usewithcomplexagent-basedmodels. TheaforementionedComponentSetResampling[10]approachproposesthat
individualcomponentsofparticlesaresampled,ratherthanwholeparticlesintheirentirety. Amorecommonlyused
approachistoreducethedimensionalityoftheprobleminthefirstplace. Withspatialagent-basedmodels,suchasthe
oneusedhere,spatialaggregationprovidessuchanopportunity. Inthedataassimilationstage,thestatevectorcould
beconvertedtoanaggregateform,suchasapopulationdensitysurface,andparticlefilteringcouldbeconductedon
theaggregatesurfaceratherthanontheindividuallocationsoftheagents. Afterassimilation, theparticlescouldbe
disaggregatedandthenrunasnormal. Thiswill,ofcourse,introduceerrorbecausetheexactpositionsofagentsinthe
particleswillnotbeknownwhendisaggregating,butthatadditionaluncertaintymightbeoutweighedbythebenefits
of a more successful particle filtering overall. In addition, the observations that could be presented to an aggregate
particle filter might be much more in line with those that are available in practice (as will be discussed shortly). If
theaimofreal-timemodelcalibrationistogivedecisionmakersageneralideaabouthowthesystemisbehavingin
realtime,thenthisadditionaluncertaintymightnotbeproblematic. Asimilarapproach,proposedby[56],couldbeto
divideupthespaceintosmallerregionsandthenapplythealgorithmlocallytotheseregions(i.e.adivide-and-conquer
approach). Althoughitisnotclearhowwelldivide-and-conquerwouldworkinanagent-basedmodel–forexample,
[26]developedthemethodforadiscretecellularautomatamodel–itwouldbeaninterestingavenuetoexplore.
5.3 Real-WorldImplicationsandFutureWork
It is important to note that, unlike other data assimilation approaches, the particle filter does not dynamically alter
the state of the running model. This could be advantageous because, with agent-based modelling, it is not clear
that the state of an agent should be manipulated by an external process. Agents typically have goals and a history,
and behavioural rules that rely on those features, so artificially altering an agent’s internal state might disrupt their
behaviourmakingit,atworst,nonsensical. Experimentswithalternative(potentiallymoreefficient)algorithmssuch
as4DVaroratheEnsembleKalmanFiltershouldbeconductedtotestthis.
14

APREPRINT-SEPTEMBER23,2019
Ultimatelytheaimofthisworkistodevelopmethodsthatwillallowsimulationsofhumanpedestriansystemstobe
optimisedinrealtime. Notonlywillsuchmethodsprovidedecisionmakerswithmoreaccurateinformationaboutthe
present,buttheycouldalsoallowforbetterpredictionsofthenearfuture[c.f.57]. Oneassumptionmadethroughout
thepaper,whichlimitsitsdirectreal-worlduse,isthatthelocationsofpseudo-realindividualsareknown,albeitwith
some uncertainty. Not only is this assumption unrealistic – it is rare for individuals to be tracked to this degree in
publicplaces–butwewouldalsoarguethattheprivacyimplicationsoftrackingindividualpeoplearenotoutweighed
by the benefits offered by better understanding the system. Therefore, immediate future work will test how well a
data assimilation algorithm would fare were it supplied only aggregate information such as the number of people
who pass through a barrier, or the number of people recorded by a CCTV camera within a particular area. Both of
thesemeasurescanbeusedinaggregateformandwouldbeentirelyanonymous. Itisunclearwhethersuchaggregate
datawouldbesufficienttoidentifya‘correct’agent-basedmodel,soexperimentsshouldexplorethespatio-temporal
resolutionoftheaggregatedataarerequired. Also,identifiability/equifinalityanalysismighthelpinitiallyasameans
ofestimatingwhethertheavailabledataaresufficienttoidentifyaseemingly‘correct’modelinthefirstplace. Inthe
end,suchresearchmighthelptoprovideevidencetopolicymakersforthenumber,andcharacteristics,ofthesensors
thatwouldneedtobeinstalledtoaccuratelysimulatethetargetsystem,andhowthesecouldbeusedtomaintainthe
privacyofthepeoplewhotheyarerecording.
References
[1] EBonabeau. Agentbasedmodeling:Methodsandtechniquesforsimulatinghumansystems. Proceedingsofthe
NationalAcademyofSciences,99(90003):7280–7287,2002.
[2] J.DoyneFarmerandDuncanFoley. Theeconomyneedsagent-basedmodelling. Nature,460(7256):685–686,
August2009.
[3] Colin M. Henein and Tony White. Agent-Based Modelling of Forces in Crowds. In David Hutchison, Takeo
Kanade, JosefKittler, JonM.Kleinberg, FriedemannMattern, JohnC.Mitchell, MoniNaor, OscarNierstrasz,
C.PanduRangan, BernhardSteffen, MadhuSudan, DemetriTerzopoulos, DoughTygar, MosheY.Vardi, Ger-
hardWeikum,PaulDavidsson,BrianLogan,andKeikiTakadama,editors,Multi-AgentandMulti-Agent-Based
Simulation,volume3415,pages173–184.SpringerBerlinHeidelberg,Berlin,Heidelberg,2005.
[4] Andrew T. Crooks and Sarah Wise. GIS and agent-based models for humanitarian assistance. Computers,
EnvironmentandUrbanSystems,41:100–111,2013.
[5] ChuanjunRen,ChenghuiYang,andShiyaoJin. Agent-BasedModelingandSimulationonEmergencyEvacu-
ation. InOzgurAkan,PaoloBellavista,JiannongCao,FalkoDressler,DomenicoFerrari,MarioGerla,Hisashi
Kobayashi, Sergio Palazzo, Sartaj Sahni, Xuemin (Sherman) Shen, Mircea Stan, Jia Xiaohua, Albert Zomaya,
GeoffreyCoulson,andJieZhou,editors,ComplexSciences,volume5,pages1451–1461.SpringerBerlinHei-
delberg,Berlin,Heidelberg,2009.
[6] TimothySchoenharlandGregMadey.DesignandImplementationofAnAgent-BasedSimulationforEmergency
ResponseandCrisisManagement. JournalofAlgorithms&ComputationalTechnology,5(4):601–622,2011.
[7] Zarita Zainuddin, Kumatha Thinakaran, and Ibtesam Abu-Sulyman. Simulating the Circumambulation of the
Ka’abausingSimWalk. EuropeanJournalofScientificResearch,38:454–464,2009.
[8] DirkHelbing,IllésFarkas,andTamásVicsek. Simulatingdynamicalfeaturesofescapepanic. Nature,407:487
EP–,September2000.
[9] DavidJ.B.Lloyd,NaratipSantitissadeekorn,andMartinB.Short. Exploringdataassimilationandforecasting
issues for an urban crime model. European Journal of Applied Mathematics, 27(Special Issue 03):451–478,
2016.
[10] MinghaoWangandXiaolinHu.Dataassimilationinagentbasedsimulationofsmartenvironmentsusingparticle
filters. SimulationModellingPracticeandTheory,56:36–54,2015.
[11] JonathanA.Ward,AndrewJ.Evans,andNicolasS.Malleson. Dynamiccalibrationofagent-basedmodelsusing
dataassimilation. RoyalSocietyOpenScience,3(4),2016.
[12] Eugenia Kalnay. Atmospheric Modeling, Data Assimilation and Predictability. Cambridge University Press,
2003.
[13] John M. Lewis, S. Lakshmivarahan, and Sudarshan Dhall. Dynamic Data Assimilation: A Least Squares Ap-
proach. CambridgeUniversityPress,Cambridge,2006.
[14] JanC.Thiele,WinfriedKurth,andVolkerGrimm. FacilitatingParameterEstimationandSensitivityAnalysisof
Agent-BasedModels:ACookbookUsingNetLogoand’R’.JournalofArtificialSocietiesandSocialSimulation,
17(3),2014.
15

APREPRINT-SEPTEMBER23,2019
[15] M.Pennisi,R.Catanuto,F.Pappalardo,andS.Motta. Optimalvaccinationschedulesusingsimulatedannealing.
Bioinformatics,24(15):1740–1742,August2008.
[16] A. J. Heppenstall, A.J. Evans, and M H Birkin. Genetic algorithm optimisation of an agent-based model for
simulatingaretailmarket. EnvironmentandPlanningB:PlanningandDesign,34:1051–1070,2007. Citedby
0018.
[17] JakobGrazzini,MatteoG.Richiardi,andMikeTsionas. Bayesianestimationofagent-basedmodels. Journalof
EconomicDynamicsandControl,77:26–47,April2017.
[18] Jonathan Ozik, Nicholson T. Collier, Justin M. Wozniak, Charles M. Macal, and Gary An. Extreme-Scale
Dynamic Exploration of a Distributed Agent-Based Model With the EMEWS Framework. IEEE Transactions
onComputationalSocialSystems,5(3):884–895,September2018.
[19] FrancisOlooandGudrunWallentin.AnAdaptiveAgent-BasedModelofHomingPigeons:AGeneticAlgorithm
Approach. ISPRSInternationalJournalofGeo-Information,6(1):27,January2017.
[20] Francis Oloo, Kamran Safi, and Jagannath Aryal. Predicting Migratory Corridors of White Storks, Ciconia
ciconia, to Enhance Sustainable Wind Energy Planning: A Data-Driven Agent-Based Model. Sustainability,
10(5):1470,2018.
[21] Dustprojectcoderepository,includingstationsim. XXXXgithuburl. Accessed: XX/XX/2019.
[22] FranziskaKlüglandGuidoRindsfüser. Large-ScaleAgent-BasedPedestrianSimulation. InPaoloPetta,JörgP.
Müller, MatthiasKlusch, andMichaelGeorgeff, editors, MultiagentSystemTechnologies, volume4687, pages
145–156.SpringerBerlinHeidelberg,Berlin,Heidelberg,2007.
[23] Xu Chen, Haiying Li, Jianrui Miao, Shixiong Jiang, and Xi Jiang. A multiagent-based model for pedestrian
simulationinsubwaystations. SimulationModellingPracticeandTheory,71:134–148,February2017.
[24] InhiKim,RonaldGaliza,andLuisFerreira. Modelingpedestrianqueuingusingmicro-simulation. Transporta-
tionResearchPartA:PolicyandPractice,49:232–240,March2013.
[25] C. Natalie van der Wal, Daniel Formolo, Mark A. Robinson, Michael Minkov, and Tibor Bosse. Simulating
Crowd Evacuation with Socio-Cultural, Cognitive, and Emotional Elements. In Jacek Mercik, editor, Trans-
actionsonComputationalCollectiveIntelligenceXXVII,volume10480,pages139–177.SpringerInternational
Publishing,Cham,2017.
[26] YuanLongandXiaolinHu. SpatialPartition-BasedParticleFilteringforDataAssimilationinWildfireSpread
Simulation. ACMTransactionsonSpatialAlgorithmsandSystems,3(2):1–33,August2017.
[27] FredericaDarema. Dynamicdatadrivenapplicationssystems: Anewparadigmforapplicationsimulationsand
measurements. InComputationalScience-ICCS2004,pages662–669.Springer,2004.
[28] TimothyW.SchoenharlandGregMadey. EvaluationofMeasurementTechniquesfortheValidationofAgent-
BasedSimulationsAgainstStreamingData. InMarianBubak,GeertDickvanAlbada,JackDongarra,andPeter
M.A.Sloot,editors,ComputationalScience–ICCS2008,number5103inLectureNotesinComputerScience,
pages6–15.SpringerBerlinHeidelberg,2008.
[29] HaifengZhang,YevgeniyVorobeychik,JoshuaLetchford,andKiranLakkaraju.Data-DrivenAgent-BasedMod-
eling, with Application to Rooftop Solar Adoption. In Proceedings of the 2015 International Conference on
Autonomous Agents and Multiagent Systems, AAMAS ’15, pages 513–521, Richland, SC, 2015. International
FoundationforAutonomousAgentsandMultiagentSystems.
[30] NasriBinOthman,ErikaFilleLegara,VickneshSelvam,andChristopherMonterola. Adata-drivenagent-based
modelofcongestionandscalingdynamicsofrapidtransitsystems. JournalofComputationalScience,10:338–
350,2015.
[31] Jordan Lueck, Jason H. Rife, Samarth Swarup, and Nassin Uddin. Who Goes There? Using an Agent-based
Simulation for Tracking Population Movement. In Winter Simulation Conference, Dec 8 - 11, 2019., National
Harbor,MD,USA,2019.
[32] Peter Bauer, Alan Thorpe, and Gilbert Brunet. The quiet revolution of numerical weather prediction. Nature,
525(7567):47–55,2015.
[33] R.A.Panofsky. ObjectiveWeather-MapAnalysis. JournalofMeteorology,6(6):386–392,1949.
[34] J. G. Charney. Dynamic Forecasting by Numerical Process. In Thomas F. Malone, editor, Compendium of
Meteorology,pages470–482.AmericanMeteorologicalSociety,Boston,MA,1951.
[35] OliverTalagrand. TheUseofAdjointEquationsinNumericalModellingoftheAtmosphericCirculation. InAn-
dreasGriewankandGeorgeF.Corliss,editors,AutomaticDifferentiationofAlgorithms:Theory,Implementation,
andApplication,pages169–180.SIAM,Philadelphia,PA,1991.
16

APREPRINT-SEPTEMBER23,2019
[36] AlbertoCarrassi,MarcBocquet,LaurentBertino,andGeirEvensen. Dataassimilationinthegeosciences: An
overview of methods, issues, and perspectives. Wiley Interdisciplinary Reviews: Climate Change, 9(5):e535,
September2018.
[37] Niclas Bergman. Recursive Bayesian Estimation: Navigation and Tracking Applications. Univ., Linköping,
1999. OCLC:186143552.
[38] Arnaud Doucet, Simon Godsill, and Christophe Andrieu. On sequential Monte Carlo sampling methods for
Bayesianfiltering. StatisticsandComputing,10(3):197–208,July2000.
[39] K.Uosaki,Y.Kimura,andT.Hatanaka.Nonlinearstateestimationbyevolutionstrategiesbasedparticlefilters.In
The2003CongressonEvolutionaryComputation,2003.CEC’03.,volume3,pages2102–2109Vol.3,December
2003.
[40] Jun S. Liu and Rong Chen. Sequential Monte Carlo Methods for Dynamic Systems. Journal of the American
StatisticalAssociation,93(443):1032–1044,September1998.
[41] Randal Douc, Olivier Cappé, and Eric Moulines. Comparison of Resampling Schemes for Particle Filtering.
arXiv:cs/0507025,July2005.
[42] Chris Snyder, Thomas Bengtsson, Peter Bickel, and Jeff Anderson. Obstacles to High-Dimensional Particle
Filtering. MonthlyWeatherReview,136(12):4629–4640,December2008.
[43] M.S.Arulampalam,S.Maskell,N.Gordon,andT.Clapp. Atutorialonparticlefiltersforonlinenonlinear/non-
GaussianBayesiantracking. IEEETransactionsonSignalProcessing,50(2):174–188,February2002.
[44] S.Nakano,G.Ueno,andT.Higuchi.Mergingparticlefilterforsequentialdataassimilation.NonlinearProcesses
inGeophysics,14(4):395–408,July2007.
[45] Walter R. Gilks and Carlo Berzuini. Following a moving target-Monte Carlo inference for dynamic Bayesian
models. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 63(1):127–146, February
2001.
[46] J. D. Hol, T. B. Schon, and F. Gustafsson. On Resampling Algorithms for Particle Filters. In 2006 IEEE
NonlinearStatisticalSignalProcessingWorkshop,pages79–82,September2006.
[47] N.J.Gordon,D.J.Salmond,andA.F.M.Smith. Novelapproachtononlinear/non-GaussianBayesianstateesti-
mation. IEEProceedingsFRadarandSignalProcessing,140(2):107,1993.
[48] J.Carpenter, P.Clifford, andP.Fearnhead. Improvedparticlefilterfornonlinearproblems. IEEProceedings-
Radar,SonarandNavigation,146(1):2–7,February1999.
[49] PaulFearnheadandHansR.Künsch. ParticleFiltersandDataAssimilation. AnnualReviewofStatisticsandIts
Application,5(1):421–449,2018.
[50] Arnaud Doucet, Nando Freitas, and Neil Gordon. An Introduction to Sequential Monte Carlo Methods. In
Arnaud Doucet, Nando Freitas, and Neil Gordon, editors, Sequential Monte Carlo Methods in Practice, pages
3–14.SpringerNewYork,NewYork,NY,2001.
[51] AugustineKong,JunS.Liu,andWingHungWong. SequentialImputationsandBayesianMissingDataProb-
lems. JournaloftheAmericanStatisticalAssociation,89(425):278–288,March1994.
[52] P. Vadakkepat and L. Jing. Improved Particle Filter in Sensor Fusion for Tracking Randomly Moving Object.
IEEETransactionsonInstrumentationandMeasurement,55(5):1823–1832,October2006.
[53] Tiancheng Li, Shudong Sun, Tariq Pervez Sattar, and Juan Manuel Corchado. Fight sample degeneracy and
impoverishment in particle filters: A review of intelligent approaches. Expert Systems with Applications,
41(8):3944–3954,June2014.
[54] NeilShephardandThomasFlury. Learningandfilteringviasimulation: Smoothlyjitteredparticlefilters. Tech-
nicalReport469,UniversityofOxford,DepartmentofEconomics,December2009.
[55] JuanJosePantrigo,AngelSanchez,KostasGianikellis,andAntonioS.Montemayor. CombiningParticleFilter
and Population-based Metaheuristics for Visual Articulated Motion Tracking. ELCVIA Electronic Letters on
ComputerVisionandImageAnalysis,5(3):68–83,November2005.
[56] Patrick Rebeschini and Ramon van Handel. Can local particle filters beat the curse of dimensionality? The
AnnalsofAppliedProbability,25(5):2809–2866,October2015.
[57] Le-MinhKieu,NicolasMalleson,andAlisonHeppenstall. Dealingwithuncertaintyinagent-basedmodelsfor
short-termpredictions. arXiv:1908.08288[cs],2019.
17

APREPRINT-SEPTEMBER23,2019
A InstructionsforRunningtheSourceCode
The source code to run the StationSim model and the particle filter experiments can be found in the main ‘Data
AssimilationforAgent-BasedModelling’(DUST)projectrepository:
github.com/urban-analytics/dust
Specifically,scriptsandinstructionstoruntheexperimentsareavailableat:
github.com/Urban-Analytics/dust/tree/master/Projects/ABM_DA/experiments/pf_experiments
18