CARLA: An Open Urban Driving Simulator
AlexeyDosovitskiy1,GermanRos2,3, FelipeCodevilla1,3,AntonioLo´pez3,andVladlenKoltun1
1IntelLabs 2ToyotaResearchInstitute 3ComputerVisionCenter,Barcelona
Abstract: WeintroduceCARLA,anopen-sourcesimulatorforautonomousdriv-
ingresearch. CARLAhasbeendevelopedfromthegrounduptosupportdevel-
opment, training, and validation of autonomous urban driving systems. In ad-
dition to open-source code and protocols, CARLA provides open digital assets
(urban layouts, buildings, vehicles) that were created for this purpose and can
be used freely. The simulation platform supports flexible specification of sensor
suites and environmental conditions. We use CARLA to study the performance
of three approaches to autonomous driving: a classic modular pipeline, an end-
to-endmodeltrainedviaimitationlearning,andanend-to-endmodeltrainedvia
reinforcement learning. The approaches are evaluated in controlled scenarios of
increasing difficulty, and their performance is examined via metrics provided by
CARLA,illustratingtheplatform’sutilityforautonomousdrivingresearch.
Keywords: Autonomousdriving,sensorimotorcontrol,simulation
1 Introduction
Sensorimotor control in three-dimensional environments remains a major challenge in machine
learning and robotics. The development of autonomous ground vehicles is a long-studied instan-
tiation of this problem [22, 26]. Its most difficult form is navigation in densely populated urban
environments[21]. Thissettingisparticularlychallengingduetocomplexmulti-agentdynamicsat
traffic intersections; the necessity to track and respond to the motion of tens or hundreds of other
actors that may be in view at any given time; prescriptive traffic rules that necessitate recognizing
streetsigns,streetlights,androadmarkingsanddistinguishingbetweenmultipletypesofotherve-
hicles; the long tail of rare events – road construction, a child running onto the road, an accident
ahead,aroguedriverbarrelingonthewrongside;andthenecessitytorapidlyreconcileconflicting
objectives,suchasapplyingappropriatedecelerationwhenanabsent-mindedpedestrianstraysonto
theroadaheadbutanothercarisrapidlyapproachingfrombehindandmayrear-endifonebrakes
toohard.
Research in autonomous urban driving is hindered by infrastructure costs and the logistical diffi-
cultiesoftrainingandtestingsystemsinthephysicalworld. Instrumentingandoperatingevenone
roboticcarrequiressignificantfundsandmanpower. Andasinglevehicleisfarfromsufficientfor
collectingtherequisitedatathatcoverthemultitudeofcornercasesthatmustbeprocessedforboth
trainingandvalidation. Thisistrueforclassicmodularpipelines[21,8]andevenmoresofordata-
hungrydeeplearningtechniques. Trainingandvalidationofsensorimotorcontrolmodelsforurban
drivinginthephysicalworldisbeyondthereachofmostresearchgroups.
Analternativeistotrainandvalidatedrivingstrategiesinsimulation. Simulationcandemocratize
researchinautonomousurbandriving. Itisalsonecessaryforsystemverification,sincesomesce-
nariosaretoodangeroustobestagedinthephysicalworld(e.g.,achildrunningontotheroadahead
ofthecar).Simulationhasbeenusedfortrainingdrivingmodelssincetheearlydaysofautonomous
drivingresearch[22]. Morerecently,racingsimulatorshavebeenusedtoevaluatenewapproaches
to autonomous driving [28, 3]. Custom simulation setups are commonly used to train and bench-
markroboticvisionsystems[2,9,10,11,20,25,27,29]. Andcommercialgameshavebeenused
toacquirehigh-fidelitydatafortrainingandbenchmarkingvisualperceptionsystems[23,24].
Whilead-hocuseofsimulationinautonomousdrivingresearchiswidespread,existingsimulation
platformsarelimited. Open-sourceracingsimulatorssuchasTORCS[28]donotpresentthecom-
1stConferenceonRobotLearning(CoRL2017),MountainView,UnitedStates.

Figure 1: A street in Town 2, shown from a third-person view in four weather conditions. Clock-
wise from top left: clear day, daytime rain, daytime shortly after rain, and clear sunset. See the
supplementaryvideoforrecordingsfromthesimulator.
plexity of urban driving: they lack pedestrians, intersections, cross traffic, traffic rules, and other
complicationsthatdistinguishurbandrivingfromtrackracing. Andcommercialgamesthatsimu-
lateurbanenvironmentsathighfidelity,suchasGrandTheftAutoV[23,24],donotsupportdetailed
benchmarkingofdrivingpolicies: theyhavelittlecustomizationandcontrolovertheenvironment,
limitedscriptingandscenariospecification, severelylimitedsensorsuitespecification, nodetailed
feedbackuponviolationoftrafficrules,andotherlimitationsduetotheirclosed-sourcecommercial
natureandfundamentallydifferentobjectivesduringtheirdevelopment.
In this paper, we introduce CARLA (Car Learning to Act) – an open simulator for urban driving.
CARLAhasbeendevelopedfromthegrounduptosupporttraining,prototyping,andvalidationof
autonomous driving models, including both perception and control. CARLA is an open platform.
Uniquely, thecontentofurbanenvironmentsprovidedwithCARLAisalsofree. Thecontentwas
created from scratch by a dedicated team of digital artists employed for this purpose. It includes
urbanlayouts,amultitudeofvehiclemodels,buildings,pedestrians,streetsigns,etc.Thesimulation
platformsupportsflexiblesetupofsensorsuitesandprovidessignalsthatcanbeusedtotraindriving
strategies, such as GPS coordinates, speed, acceleration, and detailed data on collisions and other
infractions. Awiderangeofenvironmentalconditionscanbespecified,includingweatherandtime
ofday. AnumberofsuchenvironmentalconditionsareillustratedinFigure1.
WeuseCARLAtostudytheperformanceofthreeapproachestoautonomousdriving. Thefirstisa
classicmodularpipelinethatcomprisesavision-basedperceptionmodule,arule-basedplanner,and
amaneuvercontroller. Thesecondisadeepnetworkthatmapssensoryinputtodrivingcommands,
trainedend-to-endviaimitationlearning. Thethirdisalsoadeepnetwork, trainedend-to-endvia
reinforcement learning. We use CARLA to stage controlled goal-directed navigation scenarios of
increasingdifficulty. Wemanipulatethecomplexityoftheroutethatmustbetraversed,thepresence
oftraffic,andtheenvironmentalconditions. Theexperimentalresultsshedlightontheperformance
characteristicsofthethreeapproaches.
2 SimulationEngine
CARLA has been built for flexibility and realism in the rendering and physics simulation. It is
implementedasanopen-sourcelayeroverUnrealEngine4(UE4)[7],enablingfutureextensionsby
2

thecommunity. Theengineprovidesstate-of-the-artrenderingquality,realisticphysics,basicNPC
logic,andanecosystemofinteroperableplugins. Theengineitselfisfreefornon-commercialuse.
CARLAsimulatesadynamicworldandprovidesasimpleinterfacebetweentheworldandanagent
that interacts with the world. To support this functionality, CARLA is designed as a server-client
system,wheretheserverrunsthesimulationandrendersthescene. TheclientAPIisimplemented
in Python and is responsible for the interaction between the autonomous agent and the server via
sockets. Theclientsendscommandsandmeta-commandstotheserverandreceivessensorreadings
in return. Commands control the vehicle and include steering, accelerating, and braking. Meta-
commandscontrolthebehavioroftheserverandareusedforresettingthesimulation,changingthe
properties of the environment, and modifying the sensor suite. Environmental properties include
weatherconditions,illumination,anddensityofcarsandpedestrians. Whentheserverisreset,the
agentisre-initializedatanewlocationspecifiedbytheclient.
Environment. Theenvironmentiscomposedof3Dmodelsofstaticobjectssuchasbuildings,veg-
etation,trafficsigns,andinfrastructure,aswellasdynamicobjectssuchasvehiclesandpedestrians.
Allmodelsarecarefullydesignedtoreconcilevisualqualityandrenderingspeed:weuselow-weight
geometricmodelsand textures, butmaintainvisualrealism bycarefullycraftingthematerials and
makinguseofvariablelevelofdetail. All3Dmodelsshareacommonscale,andtheirsizesreflect
those of real objects. At the time of writing, our asset library includes 40 different buildings, 16
animatedvehiclemodels,and50animatedpedestrianmodels.
We used these assets to build urban environments via the following steps: (a) laying out roads
and sidewalks; (b) manually placing houses, vegetation, terrain, and traffic infrastructure; and (c)
specifying locations where dynamic objects can appear (spawn). This way we have designed two
towns: Town1withatotalof2.9kmofdrivableroads,usedfortraining,andTown2with1.4km
ofdrivableroads,usedfortesting. Thetwotownsareshowninthesupplement.
One of the challenges in the development of CARLA was the configuration of the behavior of
non-player characters, which is important for realism. We based the non-player vehicles on the
standard UE4 vehicle model (PhysXVehicles). Kinematic parameters were adjusted for realism.
We also implemented a basic controller that governs non-player vehicle behavior: lane following,
respectingtrafficlights,speedlimits,anddecisionmakingatintersections. Vehiclesandpedestrians
candetectandavoideachother. Moreadvancednon-playervehiclecontrollerscanbeintegratedin
thefuture[1].
Pedestrians navigate the streets according to a town-specific navigation map, which conveys a
location-based cost. This cost is designed to encourage pedestrians to walk along sidewalks and
markedroadcrossings,butallowsthemtocrossroadsatanypoint. Pedestrianswanderaroundtown
inaccordancewiththismap,avoidingeachotherandtryingtoavoidvehicles. Ifacarcollideswith
a pedestrian, the pedestrian is deleted from the simulation and a new pedestrian is spawned at a
differentlocationafterabrieftimeinterval.
To increase visual diversity, we randomize the appearance of non-player characters when they are
addedtothesimulation. Eachpedestrianisclothedinarandomoutfitsampledfromapre-specified
wardrobe and is optionally equipped with one or more of the following: a smartphone, shopping
bags, a guitar case, a suitcase, a rolling bag, or an umbrella. Each vehicle is painted at random
accordingtoamodel-specificsetofmaterials.
We have also implemented a variety of atmospheric conditions and illumination regimes. These
differinthepositionandcolorofthesun,theintensityandcolorofdiffuseskyradiation,aswellas
ambientocclusion,atmosphericfog,cloudiness,andprecipitation.Currently,thesimulatorsupports
twolightingconditions–middayandsunset–aswellasnineweatherconditions,differingincloud
cover,levelofprecipitation,andthepresenceofpuddlesinthestreets. Thisresultsinatotalof18
illumination-weathercombinations. (Inwhatfollowswerefertotheseasweather,forbrevity.) Four
oftheseareillustratedinFigure1.
Sensors.CARLAallowsforflexibleconfigurationoftheagent’ssensorsuite.Atthetimeofwriting,
sensors are limited to RGB cameras and to pseudo-sensors that provide ground-truth depth and
semanticsegmentation. TheseareillustratedinFigure2. Thenumberofcamerasandtheirtypeand
positioncanbespecifiedbytheclient. Cameraparametersinclude3Dlocation,3Dorientationwith
respecttothecar’scoordinatesystem,fieldofview,anddepthoffield. Oursemanticsegmentation
3

Figure 2: Three of the sensing modalities provided by CARLA. From left to right: normal vision
camera,ground-truthdepth,andground-truthsemanticsegmentation. Depthandsemanticsegmen-
tationarepseudo-sensorsthatsupportexperimentsthatcontrolfortheroleofperception.Additional
sensormodelscanbepluggedinviatheAPI.
pseudo-sensorprovides12semanticclasses: road,lane-marking,trafficsign,sidewalk,fence,pole,
wall,building,vegetation,vehicle,pedestrian,andother.
Inadditiontosensorandpseudo-sensorreadings,CARLAprovidesarangeofmeasurementsassoci-
atedwiththestateoftheagentandcompliancewithtrafficrules. Measurementsoftheagent’sstate
include vehicle location and orientation with respect to the world coordinate system (akin to GPS
andcompass), speed, accelerationvector, andaccumulatedimpactfromcollisions. Measurements
concerningtrafficrulesincludethepercentageofthevehicle’sfootprintthatimpingesonwrong-way
lanesorsidewalks,aswellasstatesofthetrafficlightsandthespeedlimitatthecurrentlocationof
thevehicle. Finally,CARLAprovidesaccesstoexactlocationsandboundingboxesofalldynamic
objectsintheenvironment. Thesesignalsplayanimportantroleintrainingandevaluatingdriving
policies.
3 AutonomousDriving
CARLAsupportsdevelopment,training,anddetailedperformanceanalysisofautonomousdriving
systems. We have used CARLA to evaluate three approaches to autonomous driving. The first is
amodularpipelinethatreliesondedicatedsubsystemsforvisualperception,planning,andcontrol.
This architecture is in line with most existing autonomous driving systems [21, 8]. The second
approach is based on a deep network trained end-to-end via imitation learning [4]. This approach
represents a long line of investigation that has recently attracted renewed interest [22, 16, 4]. The
thirdapproachisbasedonadeepnetworktrainedend-to-endviareinforcementlearning[19].
Webeginbyintroducingnotationthatiscommontoallmethodsandthenproceedtodescribeeach
in turn. Consider an agent that interacts with the environment over discrete time steps. At each
time step, the agent gets an observation o and must produce an action a . The action is a three-
t t
dimensionalvectorthatrepresentsthesteering,throttle,andbrake. Theobservationo isatupleof
t
sensoryinputs. Thiscanincludehigh-dimensionalsensoryobservations,suchascolorimagesand
depthmaps,andlower-dimensionalmeasurements,suchasspeedandGPSreadings.
Inadditiontomomentaryobservations,allapproachesalsomakeuseofaplanprovidedbyahigh-
leveltopologicalplanner. Thisplannertakesthecurrentpositionoftheagentandthelocationofthe
goalasinput,andusestheA∗ algorithmtoprovideahigh-levelplanthattheagentneedstofollow
in order to reach the goal. This plan advises the agent to turn left, turn right, or keep straight at
intersections. Theplandoesnotprovideatrajectoryanddoesnotcontaingeometricinformation. It
isthusaweakerformoftheplanthatisgivenbycommonGPSnavigationapplicationswhichguide
humandriversandautonomousvehiclesinthephysicalworld. Wedonotusemetricmaps.
3.1 Modularpipeline
Ourfirstmethodisamodularpipelinethatdecomposesthedrivingtaskamongthefollowingsub-
systems: (i)perception,(ii)planning,and(iii)continuouscontrol. Sincenometricmapisprovided
asinput,visualperceptionbecomesacriticaltask. Localplanningiscompletelydependentonthe
scenelayoutestimatedbytheperceptionmodule.
Theperceptionstackusessemanticsegmentationtoestimatelanes,roadlimits,anddynamicobjects
andotherhazards.Inaddition,aclassificationmodelisusedtodetermineproximitytointersections.
4

Thelocalplannerusesarule-basedstatemachinethatimplementssimplepredefinedpolicestuned
for urban environments. Continuous control is performed by a PID controller that actuates the
steering,throttle,andbrake. Wenowdescribethemodulesinmoredetail.
Perception. Theperceptionstackwedescribehereisbuiltuponasemanticsegmentationnetwork
basedonRefineNet[17]. Thenetworkistrainedtoclassifyeachpixelintheimageintooneofthe
followingsemanticcategories: C ={road,sidewalk,lane marking,dynamic object,
miscellaneous static}. The network is trained on 2,500 labelled images produced in the
trainingenvironmentusingCARLA.Theprobabilitydistributionsprovidedbythenetworkareused
toestimatetheego-lanebasedontheroadareaandthelanemarkings. Thenetworkoutputisalso
usedtocomputeanobstaclemaskthataimstoencompasspedestrians,vehicles,andotherhazards.
In addition, we estimate the likelihood of being at an intersection by using a binary scene classi-
fier (intersection/no intersection) based on AlexNet [15]. This network is trained on 500 images
balancedbetweenthetwoclasses.
Localplanner.Thelocalplannercoordinateslow-levelnavigationbygeneratingasetofwaypoints:
near-termgoalstatesthatrepresentthedesiredpositionandorientationofthecarinthenearfuture.
Thegoaloftheplanneristosynthesizewaypointsthatkeepthecarontheroadandpreventcolli-
sions. The localplanner is based on a state machinewith the following states: (i) road-following,
(ii) left-turn, (iii) right-turn, (iv) intersection-forward, and (v) hazard-stop. Transitions between
statesareperformedbasedonestimatesprovidedbytheperceptionmoduleandontopologicalin-
formationprovidedbytheglobalplanner. Furtherdetailscanbefoundinthesupplement. Thelocal
planintheformofwaypointsisdeliveredtothecontroller,alongwiththevehicle’scurrentposeand
speed.
Continuous controller. We use a proportional-integral-derivative (PID) controller [6] due to its
simplicity, flexibility, and relative robustness to slow response times. Each controller receives the
currentpose,speed,andalistofwaypoints,andactuatesthesteering,throttleandbrake,respectively.
Wetargetacruisespeedof20km/h. Controllerparametersweretunedinthetrainingtown.
3.2 Imitationlearning
Our second method is conditional imitation learning, a form of imitation learning that uses high-
levelcommandsinadditiontoperceptualinput[4]. Thismethodutilizesadatasetofdrivingtraces
recordedbyhumandriversinthetrainingtown. ThedatasetD ={(cid:104)o ,c ,a (cid:105)}consistsoftuples,
i i i
each of which contains an observation o , a command c , and an action a . The commands are
i i i
providedbydriversduringdatacollectionandindicatetheirintentions,akintoturnsignals. Weuse
a set of four commands: follow the lane (default), drive straight at the next intersection, turn left
atthenextintersection,andturnrightatthenextintersection. Theobservationsareimagesfroma
forward-facing camera. To increase the robustness of the learned policies, we inject noise during
datacollection. Thedatasetisusedtotrainadeepnetworktopredicttheexpert’sactionagivenan
observationoandacontrolcommandc. FurtherdetailsareprovidedbyCodevillaetal.[4].
Wehavecollectedaround14hoursofdrivingdatafortraining. Thenetworkwastrainedusingthe
Adam optimizer [14]. To improve generalization, we performed data augmentation and dropout.
Furtherdetailsareprovidedinthesupplement.
3.3 Reinforcementlearning
Our third method is deep reinforcement learning, which trains a deep network based on a reward
signalprovidedbytheenvironment,withnohumandrivingtraces. Weusetheasynchronousadvan-
tageactor-critic(A3C)algorithm[19]. Thisalgorithmhasbeenshowntoperformwellinsimulated
three-dimensional environments on tasks such as racing [19] and navigation in three-dimensional
mazes [19, 13, 5]. The asynchronous nature of the method enables running multiple simulation
threads in parallel, which is important given the high sample complexity of deep reinforcement
learning.
WetrainA3Congoal-directednavigation. Ineachtrainingepisodethevehiclehastoreachagoal,
guided by high-level commands from the topological planner. The episode is terminated when
the vehicle reaches the goal, when the vehicle collides with an obstacle, or when a time budget is
exhausted. The reward is a weighted sum of five terms: positively weighted speed and distance
5

traveledtowardsthegoal,andnegativelyweightedcollisiondamage,overlapwiththesidewalk,and
overlapwiththeoppositelane. Furtherdetailsareprovidedinthesupplement.
Thenetworkwastrainedwith10parallelactorthreads,foratotalof10millionsimulationsteps.We
limittrainingto10millionsimulationstepsbecauseofcomputationalcostsimposedbytherealistic
simulation. Thiscorrespondtoroughly12daysofnon-stopdrivingat10framespersecond. This
is considered limited training data by deep reinforcement learning standards, where it is common
to train for hundreds of millions of steps [19], corresponding to months of subjective experience.
Toensurethatoursetupisfairandthat10millionsimulationstepsaresufficientforlearningtoact
inacomplexenvironment, wetrainedacopyofourA3Cagenttonavigateinathree-dimensional
maze(taskD2fromDosovitskiyandKoltun[5]). Theagentreachedascoreof65outof100after
10millionsimulationsteps–agoodresultcomparedto60outof100reportedbyDosovitskiyand
Koltun[5]after50millionsimulationstepsforA3Cwithlessoptimizedhyperparameters.
4 Experiments
Weevaluatethethreemethods–modularpipeline(MP),imitationlearning(IL),andreinforcement
learning (RL) – on four increasingly difficult driving tasks, in each of the two available towns, in
six weather conditions. Note that for each of the three approaches we use the same agent on all
four tasks and do not fine-tune separately for each scenario. The tasks are set up as goal-directed
navigation: anagentisinitializedsomewhereintownandhastoreachadestinationpoint. Inthese
experiments,theagentisallowedtoignorespeedlimitsandtrafficlights. Weorganizethetasksin
orderofincreasingdifficultyasfollows:
• Straight:Destinationisstraightaheadofthestartingpoint,andtherearenodynamicobjects
intheenvironment. Averagedrivingdistancetothegoalis200minTown1and100min
Town2.
• Oneturn: Destinationisoneturnawayfromthestartingpoint;nodynamicobjects. Aver-
agedrivingdistancetothegoalis400minTown1and170minTown2.
• Navigation: No restriction on the location of the destination point relative to the starting
point, no dynamic objects. Average driving distance to the goal is 770 m in Town 1 and
360minTown2.
• Navigationwithdynamicobstacles: Sameastheprevioustask, butwithdynamicobjects
(carsandpedestrians).
Experiments are conducted in two towns. Town 1 is used for training, Town 2 for testing. We
considersixweatherconditionsfortheexperiments,organizedintwogroups. TrainingWeatherSet
wasusedfortrainingandincludesclearday,clearsunset,daytimerain,anddaytimeafterrain. Test
WeatherSetwasneverusedduringtrainingandincludescloudydaytimeandsoftrainatsunset.
Foreachcombinationofatask,atown,andaweatherset,testingiscarriedoutover25episodes. In
eachepisode,theobjectiveistoreachagivengoallocation. Anepisodeisconsideredsuccessfulif
theagentreachesthegoalwithinatimebudget. Thetimebudgetissettothetimeneededtoreach
thegoalalongtheoptimalpathataspeedof10km/h. Infractions,suchasdrivingonthesidewalk
orcollisions,donotleadtoterminationofanepisode,butareloggedandreported.
5 Results
Table1reportsthepercentageofsuccessfullycompletedepisodes underfourdifferentconditions.
Thefirstisthetrainingcondition: Town1,TrainingWeatherSet. Notethatstartandgoallocations
aredifferentfromthoseusedduringtraining: onlythegeneralenvironmentandambientconditions
are the same. The other three experimental conditions test more aggressive generalization: to the
previouslyunseenTown2andtopreviouslyunencounteredweatherfromtheTestWeatherSet.
Results presented in Table 1 suggest several general conclusions. Overall, the performance of all
methods is not perfect even on the simplest task of driving in a straight line, and the success rate
furtherdeclinesformoredifficulttasks. Generalizationtonewweatheriseasierthangeneralization
to a new town. The modular pipeline and the agent trained with imitation learning perform on
paronmosttasksandconditions. Reinforcementlearningunderperformsrelativetotheothertwo
approaches. Wenowdiscussthesefourkeyfindingsinmoredetail.
6

Trainingconditions Newtown Newweather Newtown&weather
Task MP IL RL MP IL RL MP IL RL MP IL RL
Straight 98 95 89 92 97 74 100 98 86 50 80 68
Oneturn 82 89 34 61 59 12 95 90 16 50 48 20
Navigation 80 86 14 24 40 3 94 84 2 47 44 6
Nav.dynamic 77 83 7 24 38 2 89 82 2 44 42 4
Table 1: Quantitative evaluation of three autonomous driving systems on goal-directed navigation
tasks.Thetablereportsthepercentageofsuccessfullycompletedepisodesineachcondition.Higher
isbetter.
Performance on the four tasks. Surprisingly, none of the methods performs perfectly even on
the simplest task of driving straight on an empty street in the training conditions. We believe the
fundamentalreasonforthisisvariabilityinthesensoryinputsencounteredbytheagents. Training
conditions include four different weather conditions. The exact trajectories driven during training
arenotrepeatedduringtesting. Thereforeperformingperfectlyonthistaskrequiresrobustgeneral-
ization,whichischallengingforexistingdeeplearningmethods.
On more advanced tasks the performance of all methods declines. On the most difficult task of
navigationinapopulatedurbanenvironment,thetwobestmethods–modularpipelineandimitation
learning – are below 90% success in all conditions and are below 45% in the test town. These
results clearly indicate that performance is far from saturated even in the training conditions, and
thatgeneralizationtonewenvironmentsposesaseriouschallenge.
Generalization.Westudytwotypesofgeneralization:topreviouslyunseenweatherconditionsand
to a previously unseen environment. Interestingly, the results are dramatically different for these
two. For the modular pipeline and for imitation learning, the performance in the “New weather”
conditionisveryclosetoperformanceinthetrainingcondition,andsometimesevenbetter. How-
ever, generalization to a new town presents a challenge for all three approaches. On the two most
challenging navigation tasks, the performance of all methods falls by at least a factor of 2 when
switchingtothetesttown. Thisphenomenoncanbeexplainedbythefactthatthemodelshavebeen
trainedinmultipleweatherconditions,butinasingletown. Trainingwithdiverseweathersupports
generalizationtopreviouslyunseenweather,butnottoanewtown,whichusesdifferenttexturesand
3D models. The problem can likely be ameliorated by training in diverse environments. Overall,
ourresultshighlighttheimportanceofgeneralizationforlearning-basedapproachestosensorimotor
control.
Modular pipeline vs end-to-end learning. It is instructive to analyze the relative performance
of the modular pipeline and the imitation learning approach. These systems represent two gen-
eralapproachestodesigningintelligentagents,andCARLAenablesadirectcontrolledcomparison
betweenthem.
Surprisingly,theperformanceofbothsystemsisverycloseundermosttestingconditions: theper-
formanceofthetwomethodstypicallydiffersbylessthan10%. Therearetwonotableexceptions
tothisgeneralrule. Oneisthatthemodularpipelineperformsbetterunderthe“Newweather”con-
dition than under the training conditions. This is due to the specific selection of training and test
weathers: theperceptionsystemhappenstoperformbetteronthetestweathers. Anotherdifference
betweenthetwoapproachesisthatMPunderperformsonnavigationinthe“Newtown”condition
andongoingstraightin“Newtown&weather”. Thisisbecausetheperceptionstackfailssystem-
atically under complex weather conditions in the context of a new environment. If the perception
stack is not able to reliably find a drivable path, the rules-based planner and the classic controller
areunabletonavigatetothedestinationinaconsistentway. Theperformanceisthereforebimodal:
if the perception stack works, the whole system works well; otherwise it fails completely. In this
sense,MPismorefragilethantheend-to-endmethod.
Imitationlearningvsreinforcementlearning. Wenowcontrasttheperformanceofthetwoend-
to-endtrainedsystems:imitationlearningandreinforcementlearning.Onalltasks,theagenttrained
withreinforcementlearningperformssignificantlyworsethantheonetrainedwithimitationlearn-
ing. ThisisdespitethefactthatRLwastrainedusingasignificantlylargeramountofdata: 12days
7

Trainingconditions Newtown Newweather Newtown&weather
Task MP IL RL MP IL RL MP IL RL MP IL RL
Oppositelane 10.2 33.4 0.18 0.45 1.12 0.23 16.1 57.3 0.09 0.40 0.78 0.21
Sidewalk 18.3 12.9 0.75 0.46 0.76 0.43 24.2 >57 0.72 0.43 0.81 0.48
Collision-static 10.0 5.38 0.42 0.44 0.40 0.23 16.1 4.05 0.24 0.45 0.28 0.25
Collision-car 16.4 3.26 0.58 0.51 0.59 0.41 20.2 1.86 0.85 0.47 0.44 0.37
Collision-pedestrian 18.9 6.35 17.8 1.40 1.88 2.55 20.4 11.2 20.6 1.46 1.41 2.99
Table2: Averagedistance(inkilometers)traveledbetweentwoinfractions. Higherisbetter.
ofdriving, comparedto14hoursusedbyimitationlearning. WhydoesRLunderperform, despite
strongresultsontaskssuchasAtarigames[18,19]andmazenavigation[19,5]? Onereasonisthat
RLisknowntobebrittle[12],anditiscommontoperformextensivetask-specifichyperparameter
search, such as 50 trials per environment as reported by Mnih et al. [19]. When using a realistic
simulator,suchextensivehyperparametersearchbecomesinfeasible. Weselectedhyperparameters
basedonevidencefromtheliteratureandexploratoryexperimentswithmazenavigation. Another
explanation is that urban driving is more difficult than most tasks previously addressed with RL.
Forinstance,comparedtomazenavigation,inadrivingscenariotheagenthastodealwithvehicle
dynamicsandmorecomplexvisualperceptioninacluttereddynamicenvironment.Finally,thepoor
generalizationofreinforcementlearningmaybeexplainedbythefactthatincontrastwithimitation
learning,RLhasbeentrainedwithoutdataaugmentationorregularizationsuchasdropout.
Infractionanalysis. CARLAsupportsfine-grainedanalysisofdrivingpolicies. Wenowexamine
thebehaviorofthethreesystemsonthehardesttask:navigationinthepresenceofdynamicobjects.
We characterize the approaches by average distance traveled between infractions of the following
five types: driving on the opposite lane, driving on the sidewalk, colliding with other vehicles,
collidingwithpedestrians,andhittingstaticobjects. Detailsareprovidedinthesupplement.
Table2reportstheaveragedistance(inkilometers)drivenbetweentwoinfractions. Allapproaches
perform better in the training town. For all conditions, IL strays onto the opposite lane least fre-
quently, and RL is the worst in this metric. A similar pattern is observed with regards to veering
ontothesidewalk. Surprisingly,RLcollideswithpedestriansleastoften,whichcouldbeexplained
bythelargenegativerewardincurredbysuchcollisions. However,thereinforcementlearningagent
isnotsuccessfulatavoidingcollisionswithcarsandstaticobjects,whilethemodularpipelinegen-
erallyperformsbestaccordingtothismeasure.
Theseresultshighlightthesusceptibilityofend-to-endapproachestorareevents:breakingorswerv-
ingtoavoidapedestrianisarareoccurrenceduringtraining.WhileCARLAcanbeusedtoincrease
the frequency of such events during training to support end-to-end approaches, deeper advances
in learning algorithms and model architectures may be necessary for significant improvements in
robustness[3].
6 Conclusion
WehavepresentedCARLA,anopensimulatorforautonomousdriving. Inadditiontoopen-source
code and protocols, CARLA provides digital assets that were created specifically for this purpose
and can be reused freely. We leverage CARLA’s simulation engine and content to test three ap-
proachestoautonomousdriving: aclassicmodularpipeline,adeepnetworktrainedend-to-endvia
imitation learning, and a deep network trained via reinforcement learning. We challenged these
systemstonavigateurbanenvironmentsinthepresenceofothervehiclesandpedestrians. CARLA
provided us with the tools to develop and train the systems and then evaluate them in controlled
scenarios. The feedback provided by the simulator enables detailed analyses that highlight partic-
ular failure modes and opportunities for future work. We hope that CARLA will enable a broad
community to actively engage in autonomous driving research. The simulator and accompanying
assetswillbereleasedopen-sourceathttp://carla.org.
8

Acknowledgements
CARLAwouldnothavebeenpossiblewithoutthedevelopmentteamattheCVCinBarcelona. The
authorsareparticularlygratefultoNestorSubiron,theprincipalprogrammer,andFranciscoPerez,
theleaddigitalartist,fortheirtirelesswork. WesincerelythankartistsIrisSaezandAlbertoAbal,
FXprogrammerMarcGarcia, andtrafficbehaviorprogrammerFranciscoBosch. Wethankartists
Mario Gonzalez, Juan Gonzalez, and Ignazio Acerenza for their contributions, and programmer
FranciscoMoleroforhissupport.AntonioM.Lo´pezandFelipeCodevillaacknowledgetheSpanish
MINECOprojectTRA2014-57088-C2-1-RandtheSpanishDGTprojectSPIP2017-02237,aswell
astheGeneralitatdeCatalunyaCERCAProgramanditsACCIOagency. FelipeCodevillawassup-
portedinpartbyFIgrant2017FI-B1-00162. TheauthorsthankEpicGamesforsupportconcerning
theuseofUE4.
References
[1] A.Best,S.Narang,D.Barber,andD.Manocha. AutonoVi:Autonomousvehicleplanningwithdynamic
| maneuversandtrafficconstraints. |     | InIntelligentRobotsandSystems(IROS),2017. |
| ------------------------------- | --- | ----------------------------------------- |
[2] D.H.Biedermann,M.Ochs,andR.Mester. EvaluatingvisualADAScomponentsontheCOnGRATS
| dataset. | InIEEEIntelligentVehiclesSymposium,2016. |     |
| -------- | ---------------------------------------- | --- |
[3] C.Chen,A.Seff,A.L.Kornhauser,andJ.Xiao. DeepDriving:Learningaffordancefordirectperception
| inautonomousdriving. | InInternationalConferenceonComputerVision(ICCV),2015. |     |
| -------------------- | ----------------------------------------------------- | --- |
[4] F.Codevilla, M.Mu¨ller, A.Dosovitskiy, A.Lo´pez, andV.Koltun. End-to-enddrivingviaconditional
| imitationlearning. | arXiv:1710.02410,2017. |     |
| ------------------ | ---------------------- | --- |
[5] A.DosovitskiyandV.Koltun. Learningtoactbypredictingthefuture. InInternationalConferenceon
LearningRepresentations(ICLR),2017.
[6] M.T.Emirler,I.M.C.Uygan,B.A.Gu¨venc¸,andL.Gu¨venc¸. RobustPIDsteeringcontrolinparameter
| spaceforhighlyautomateddriving. |     | InternationalJournalofVehicularTechnology,2014. |
| ------------------------------- | --- | ----------------------------------------------- |
https://www.unrealengine.com.
| [7] EpicGames. | UnrealEngine4.     |                                           |
| -------------- | ------------------ | ----------------------------------------- |
| [8] U.Franke.  | Autonomousdriving. | InComputerVisioninVehicleTechnology.2017. |
[9] A.Gaidon,Q.Wang,Y.Cabon,andE.Vig. Virtualworldsasproxyformulti-objecttrackinganalysis. In
ComputerVisionandPatternRecognition(CVPR),2016.
[10] V.Haltakov, C.Unger, andS.Ilic. Frameworkforgenerationofsyntheticgroundtruthdatafordriver
| assistanceapplications. | InGermanConferenceonPatternRecognition(GCPR),2013. |     |
| ----------------------- | -------------------------------------------------- | --- |
[11] A.Handa, R.A.Newcombe, A.Angeli, andA.J.Davison. Real-timecameratracking: Whenishigh
| frame-ratebest? | InEuropeanConferenceonComputerVision(ECCV),2012. |     |
| --------------- | ------------------------------------------------ | --- |
[12] P.Henderson,R.Islam,P.Bachman,J.Pineau,D.Precup,andD.Meger. Deepreinforcementlearning
| thatmatters. | arXiv:1709.06560,2017. |     |
| ------------ | ---------------------- | --- |
[13] M.Jaderberg,V.Mnih,W.M.Czarnecki,T.Schaul,J.Z.Leibo,D.Silver,andK.Kavukcuoglu. Rein-
forcementlearningwithunsupervisedauxiliarytasks. InInternationalConferenceonLearningRepre-
sentations(ICLR),2017.
[14] D.P.KingmaandJ.Ba. Adam: Amethodforstochasticoptimization. InInternationalConferenceon
LearningRepresentations(ICLR),2015.
[15] A.Krizhevsky, I.Sutskever, andG.E.Hinton. ImageNetclassificationwithdeepconvolutionalneural
| networks. | InNeuralInformationProcessingSystems(NIPS),2012. |     |
| --------- | ------------------------------------------------ | --- |
[16] Y.LeCun,U.Muller,J.Ben,E.Cosatto,andB.Flepp. Off-roadobstacleavoidancethroughend-to-end
| learning. | InNeuralInformationProcessingSystems(NIPS),2005. |     |
| --------- | ------------------------------------------------ | --- |
[17] G.Lin,A.Milan,C.Shen,andI.Reid. RefineNet: Multi-pathrefinementnetworksforhigh-resolution
| semanticsegmentation. | InComputerVisionandPatternRecognition(CVPR),2017. |     |
| --------------------- | ------------------------------------------------- | --- |
[18] V.Mnih,K.Kavukcuoglu,D.Silver,A.A.Rusu,J.Veness,M.G.Bellemare,A.Graves,M.Riedmiller,
A.K.Fidjeland,G.Ostrovski,S.Petersen,C.Beattie,A.Sadik,etal. Human-levelcontrolthroughdeep
| reinforcementlearning. | Nature,518(7540),2015. |     |
| ---------------------- | ---------------------- | --- |
9

[19] V. Mnih, A. P. Badia, M. Mirza, A. Graves, T. P. Lillicrap, T. Harley, D. Silver, and K. Kavukcuoglu.
Asynchronousmethodsfordeepreinforcementlearning.InInternationalConferenceonMachineLearn-
ing(ICML),2016.
[20] M. Mu¨ller, N. Smith, and B. Ghanem. A benchmark and simulator for UAV tracking. In European
ConferenceonComputerVision(ECCV),2016.
[21] B.Paden,M.Ca´p,S.Z.Yong,D.S.Yershov,andE.Frazzoli. Asurveyofmotionplanningandcontrol
techniquesforself-drivingurbanvehicles. IEEETransactionsonIntelligentVehicles,1(1),2016.
[22] D.Pomerleau. ALVINN:Anautonomouslandvehicleinaneuralnetwork. InNeuralInformationPro-
cessingSystems(NIPS),1988.
[23] S.R.Richter,V.Vineet,S.Roth,andV.Koltun. Playingfordata:Groundtruthfromcomputergames. In
EuropeanConferenceonComputerVision(ECCV),2016.
[24] S.R.Richter,Z.Hayder,andV.Koltun. Playingforbenchmarks. InInternationalConferenceonCom-
puterVision(ICCV),2017.
[25] G. Ros, L. Sellart, J. Materzynska, D. Va´zquez, and A. Lo´pez. The SYNTHIA dataset: A large col-
lectionofsyntheticimagesforsemanticsegmentationofurbanscenes. InComputerVisionandPattern
Recognition(CVPR),2016.
[26] D. Silver, J. A. Bagnell, and A. Stentz. Learning from demonstration for autonomous navigation in
complexunstructuredterrain. InternationalJournalofRoboticsResearch,29(12),2010.
[27] J.Skinner,S.Garg,N.Su¨nderhauf,P.I.Corke,B.Upcroft,andM.Milford. High-fidelitysimulationfor
evaluatingroboticvisionperformance. InIntelligentRobotsandSystems(IROS),2016.
[28] B.Wymann,E.Espie´,C.Guionneau,C.Dimitrakakis,R.Coulom,andA.Sumner. TORCS,TheOpen
RacingCarSimulator. http://www.torcs.org.
[29] Z.Zhang,H.Rebecq,C.Forster,andD.Scaramuzza. Benefitoflargefield-of-viewcamerasforvisual
odometry. InInternationalConferenceonRoboticsandAutomation(ICRA),2016.
10

SupplementaryMaterial
S.1 SimulatorTechnicalDetails
S.1.1 ClientandServerInformationExchange
CARLAisdesignedasaclient-serversystem. TheserverrunsandrenderstheCARLAworld. The
clientprovidesaninterfaceforuserstointeractwiththesimulatorbycontrollingtheagentvehicle
andcertainpropertiesofthesimulation.
Commands. Theagentvehicleiscontrolledby5typesofcommandssentviatheclient:
• Steering:Thesteeringwheelangleisrepresentedbyarealnumberbetween-1and1,where
-1and1correspondtofullleftandfullright,respectively.
• Throttle: Thepressureonthethrottlepedal,representedasarealnumberbetween0and1.
• Brake: Thepressureonthebrakepedal,representedasarealnumberbetween0and1.
• HandBrake: Abooleanvalueindicatingwhetherthehandbrakeisactivatedornot.
• ReverseGear: Abooleanvalueindicatingwhetherthereversegearisactivatedornot.
Meta-commands. Theclientisalsoabletocontroltheenvironmentandthebehavioroftheserver
withthefollowingmetacommands:
• NumberofVehicles: Anintegernumberofnon-playervehiclestobespawnedinthecity.
• NumberofPedestrians: Anintegernumberofpedestrianstobespawnedinthecity.
• Weather Id: An index of the weather/lighting presets to use. The following are currently
supported:ClearMidday,ClearSunset,CloudyMidday,CloudySunset,SoftRainMidday,
Soft Rain Sunset, Medium Rain Midday, Cloudy After Rain Midday, Cloudy After Rain
Sunset, Medium Rain Sunset, Hard Rain Midday, Hard Rain Sunset, After Rain Noon,
AfterRainSunset.
• Seed Vehicles/Pedestrians: A seed that controls how non-player vehicles and pedestrians
arespawned.Itispossibletohavethesamevehicle/pedestrianbehaviorbysettingthesame
seed.
• Set of Cameras: A set of cameras with specific parameters such as position, orientation,
fieldofview,resolutionandcameratype. AvailablecameratypesincludeanopticalRGB
camera,andpseudo-camerasthatprovideground-truthdepthandsemanticsegmentation.
Measurementsandsensorreadings. Theclientreceivesfromtheserverthefollowinginformation
abouttheworldandtheplayer’sstate:
• PlayerPosition:The3Dpositionoftheplayerwithrespecttotheworldcoordinatesystem.
• PlayerSpeed: Theplayer’slinearspeedinkilometersperhour.
• Collision: Cumulative impact from collisions with three different types of objects: cars,
pedestrians,orstaticobjects.
• Opposite Lane Intersection: The current fraction of the player car footprint that overlaps
theoppositelane.
• Sidewalk Intersection: The current fraction of the player car footprint that overlaps the
sidewalk.
• Time: Thecurrentin-gametime.
• Player Acceleration: A 3D vector with the agent’s acceleration with respect to the world
coordinatesystem.
• PlayerOrientation: Aunit-lengthvectorcorrespondingtotheagentcarorientation.
• Sensorreadings: Thecurrentreadingsfromthesetofcamerasensors.
• Non-Client-Controlledagentsinformation:Thepositions,orientationsandboundingboxes
forallpedestriansandcarspresentintheenvironment.
• TrafficLightsinformation: Thepositionandstateofalltrafficlights.
• SpeedLimitSignsinformation: Positionandreadingsfromallspeedlimitsigns.
11

S.1.2 Environment
CARLAprovidestwotowns:Town1andTown2. FigureS.1showsmapsofthesetownsandrepre-
sentativeviews.AlargevarietyofassetswereproducedforCARLA,includingcarsandpedestrians.
FigureS.2demonstratesthisdiversity.
S.2 DrivingSystemsTechnicalDetails
Inthissectionweprovideadditionaltechnicaldetailsfortheautonomousdrivingsystemswehave
tested.
S.2.1 ModularPipeline
Perception module. Training of the semantic segmentation network was performed using
Adam[14]withlearningrateλ =10−6 for300epochswithbatchsize2. Theback-endResNetis
0
pre-trainedonImageNetandfrozenduringtraining. Nodataaugmentationisused.
Theintersectionclassifiernetworkistrainedon500imagesbalancedbetweenthetwoclasses. We
usedAdamwithlearningrateλ = 10−3 for500epochswithbatchsize5. Nopre-trainingordata
0
augmentationareused.
Local planning for modular pipeline. In the road-following state, the local planner uses
theego-lanemaskcomputedfromthesemanticsegmentationtoselectpointsthatmaintainafixed
distance with the right edge of the road. The left-turn at intersections is more complex due
to the temporary absence of lane markings, the longer distance to the target lane, and the limited
field of view of the forward-facing camera. To deal with these challenges, we first compute way-
points towards the center of the intersection with a predefined skew angle; this helps improve the
visibility of the target lane. An auxiliary camera (along with its computed semantic segmentation
map) is used to determine the shape and alignment of the vehicle with respect of the target lane.
In the second step, the waypoints are laid out to yield a smooth trajectory from the center of the
intersectiontothetargetlane. Theright-turnstateusesasimilarstrategy. However,asturning
rightiseasiergiventhetargetlaneproximity,thenumberofwaypointsneededislowerandonlythe
forward-facinginformationisrequired.Theintersection-forwardstateishandledsimilarly
toroad-following. Thehazard-stopmodeisactivatedwhenthedynamicobstaclemappresents
acumulativeprobabilityofobstacleaboveapredefinedthreshold. Inthiscase,thesystemgenerates
aspecialwaypointtorequestanemergencybreakfromthecontroller.
S.2.2 ImitationLearning
Architecture. Table S.1 details the configuration of the network used in the imitation learning
approach [4]. The network is composed of four modules: a perception module that is focused on
processingimageinputs,ameasurementmodulethatprocessesthespeedinput,ajointinputmodule
thatmergestheperceptionandmeasurementinformation,andacontrolmodulethatproducesmotor
commandsfromthejointinputrepresentation. Thecontrolmoduleconsistsof4identicalbranches:
command-conditionalmodulesforpredictingthesteeringangle, brake, andthrottle–oneforeach
ofthefourcommands. Oneofthefourcommand-conditionalmodulesisselectedbasedontheinput
command. Theperceptionmoduleisimplementedbyaconvolutionalnetworkthattakesa200×88
imageasinputandoutputsa512-dimensionalvector. Allothermodulesareimplementedbyfully-
connectednetworks. Themeasurementmoduletakesasinputameasurementvectorandoutputsa
128-dimensionalvector.
Trainingdetails. WetrainedallnetworkswithAdam[14]. Weusedmini-batchesof120samples.
Webalancedthemini-batches,usingthesamenumberofsamplesforeachcommand. Ourstarting
learningratewas0.0002anditwasmultipliedby0.5every50,000mini-batchiterations.Wetrained
for294,000iterationsintotal. Momentumparametersweresettoβ =0.7andβ =0.85. Weused
1 2
noweightdecay,butperformed50%dropoutafterhiddenfully-connectedlayersand20%dropout
onconvolutionallayers.Tofurtherreduceoverfitting,weperformedextensivedataaugmentationby
addingGaussianblur,additiveGaussiannoise,pixeldropout,additiveandmultiplicativebrightness
variation, contrast variation, and saturation variation. Before feeding a raw 800 × 600 image to
12

Town1Map Town2Map
FigureS.1: ThetwoCARLAtowns. Left: viewsandamapofCARLATown1. Right: viewsand
amapofCARLATown2.
13

FigureS.2: DiversityofcarsandpedestrianscurrentlyavailableinCARLA.
14

|     | module | inputdimension |     | channels | kernel | stride |     |     |
| --- | ------ | -------------- | --- | -------- | ------ | ------ | --- | --- |
|     |        | 200×88×3       |     | 32       | 5      | 2      |     |     |
|     |        | 98×48×32       |     | 32       | 3      | 1      |     |     |
|     |        | 96×46×32       |     | 64       | 3      | 2      |     |     |
|     |        | 47×22×64       |     | 64       | 3      | 1      |     |     |
|     |        | 45×20×64       |     | 128      | 3      | 2      |     |     |
Perception
|     |             | 22×9×128 |         | 128 | 3   | 1   |     |     |
| --- | ----------- | -------- | ------- | --- | --- | --- | --- | --- |
|     |             | 20×7×128 |         | 256 | 3   | 2   |     |     |
|     |             | 9×3×256  |         | 256 | 3   | 1   |     |     |
|     |             |          | 7·1·256 | 512 | −   | −   |     |     |
|     |             |          | 512     | 512 | −   | −   |     |     |
|     |             |          | 1       | 128 | −   | −   |     |     |
|     | Measurement |          | 128     | 128 | −   | −   |     |     |
|     |             |          | 128     | 128 | −   | −   |     |     |
|     | Jointinput  |          | 512+128 | 512 | −   | −   |     |     |
|     |             |          | 512     | 256 | −   | −   |     |     |
|     | Control     |          | 256     | 256 | −   | −   |     |     |
|     |             |          | 256     | 1   | −   | −   |     |     |
TableS.1: Exactconfigurationsofallnetworkmodulesfortheimitationlearningapproach.
thenetwork, wecropped171pixelsatthetopand45atthebottom, andthenresizedtheresulting
800×384imagetoaresolutionof200×88.
Training data. The expert training data was collectedfrom two sources: an automated agent and
humandriverdata. Theautomatedagenthasaccesstoprivilegedinformationsuchaslocationsof
dynamicobjects,ego-lane,statesoftrafficlights. 80%ofthedemonstrationswereprovidedbythe
automatedagentand20%byahumandriver.
Inordertoimprovetherobustnessofthelearnedpolicy,weinjectednoiseintotheexpert’ssteering
during training data collection. Namely, at random points in time we added a perturbation to the
steeringangleprovidedbythedriver. Theperturbationisatriangularimpulse: itincreaseslinearly,
reachesamaximalvalue, andthenlinearlydeclines. Thissimulatesgradualdriftfromthedesired
trajectory,similartowhatmighthappenwithapoorlytrainedcontroller. Thetriangularimpulseis
|     |     |     | ∈R+,signσ |     |     |     | ∈R+: |     |
| --- | --- | --- | --------- | --- | --- | --- | ---- | --- |
parametrizedbyitsstartingtimet ,durationτ ∈{−1, +1},andintensityγ
0
|     |         |           | (cid:18) | (cid:18) (cid:12) |      | (cid:12)(cid:19)(cid:19) |     |     |
| --- | ------- | --------- | -------- | ----------------- | ---- | ------------------------ | --- | --- |
|     |         |           |          | (cid:12) 2(t−     | t )  | (cid:12)                 |     |     |
|     | s       | (t)=σγmax | 0,       | 1−                | 0 −1 | .                        |     | (1) |
|     | perturb |           |          | (cid:12)          |      | (cid:12)                 |     |     |
|     |         |           |          | (cid:12)          | τ    | (cid:12)                 |     |     |
Everysecondofdrivingwestartedaperturbationwithprobabilityp . Weusedp =0.1
|     |     |     |     |     | perturb |     | perturb |     |
| --- | --- | --- | --- | --- | ------- | --- | ------- | --- |
inourexperiments.Thesignofeachperturbationwassampledatrandom,thedurationwassampled
uniformlyfrom0.5to2seconds,andintensitywasfixedto0.15.
S.2.3 ReinforcementLearning
We base our A3C agent on the network architecture proposed by Mnih et al. [18]. The input to
the network consists of two most recent images observed by the agent, resized to 84×84 pixels,
as well as a vector of measurements. The measurement vector includes the current speed of the
car, distance to goal, damage from collisions, and the current high-level command provided by
the topological planner, in one-hot encoding. The inputs are processed by two separate modules:
imagesbyaconvolutionalmodule,measurementsbyafully-connectednetwork. Theoutputsofthe
twomodulesareconcatenatedandfurtherprocessedjointly. WetrainedA3Cwith10parallelactor
threads,foratotalof10millionenvironmentsteps.Weused20-steprollouts,followingJaderberget
al.[13],withinitiallearningrate0.0007andentropyregularization0.01. Learningratewaslinearly
decreasedtozerooverthecourseoftraining.
Therewardisaweightedsumoffiveterms: distancetraveledtowardsthegoaldinkm,speedv in
km/h,collisiondamagec,intersectionwiththesidewalks(between0and1),andintersectionwith
theoppositelaneo(between0and1).
r =1000(d −d )+0.05(v −v )−0.00002(c −c )−2(s −s )−2(o −o ). (2)
| t   | t−1 t | t t−1 |     | t   | t−1 t | t−1 | t t−1 |     |
| --- | ----- | ----- | --- | --- | ----- | --- | ----- | --- |
15

S.3 ExperimentalSetup
S.3.1 TypesofInfractions
Wecharacterizetheapproachesbyaveragedistancetravelledbetweeninfractionsofthefollowing
fivetypes:
• Oppositelane: Morethan30%ofthecar’sfootprintisoverwrong-waylanes.
• Sidewalk: Morethan30%ofthecar’sfootprintisoverthesidewalk.
• Collisionwithstaticobject:Carmakescontactwithastaticobject,suchaspoleorbuilding.
• Collisionwithcar: Carmakescontactwithanothercar.
• Collisionwithpedestrian: Carmakescontactwithapedestrian.
Thedurationofeachviolationislimitedto2seconds,soifthecarremainsonthesidewalkfor10
seconds,thiswillbecountedas5violations,notone.
16