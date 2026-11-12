sensors
Article
HyPedSim: A Multi-Level Crowd-Simulation
†
Framework—Methodology, Calibration, and Validation
Huu-TuDang* ,BenoitGaudou andNicolasVerstaevel
UMR5505IRIT,UniversitéToulouseCapitole,31000Toulouse,France;benoit.gaudou@ut-capitole.fr(B.G.);
nicolas.verstaevel@ut-capitole.fr(N.V.)
* Correspondence:huu-tu.dang@ut-capitole.fr
† Thisworkisanextensionofourpreviouslypublishedconferencepaper“AMulti-levelDensity-BasedCrowd
SimulationArchitecture”inPAAMS2023.
Abstract:Large-scalecrowdphenomenaarecomplextomodelbecausethebehaviourofpedestrians
needs to be described at both strategic, tactical, and operational levels and is impacted by the
densityofthecrowd.Microscopicmodelsmanagetomimicthedynamicsatlowdensities,whereas
mesoscopic models achieve better performances in dense situations. This paper proposes and
evaluatesanovelagent-basedmodeltoenableagentstodynamicallychangetheiroperationalmodel
basedonlocaldensity.Theabilitytocombinemicroscopicandmesoscopicmodelsformulti-scale
simulation is studied through a use case of pedestrians at the Festival of Lights, Lyon, France.
Pedestrianoutflowdataareextractedfromvideorecordingsofexitingcrowdsatthefestival.The
hybridmodeliscalibratedandvalidatedusingageneticalgorithmthatoptimisesthematchbetween
simulatedandobservedoutflowdata. Additionally,alocalsensitivityanalysisisthenconducted
to identify the most sensitive parameters in the model. Finally, the performance of the hybrid
modeliscomparedtodifferentmodelsintermsofdensitymapandcomputationtime.Theresults
demonstratethatthehybridmodelhasthecapacitytoeffectivelysimulatepedestriansacrossvaried
densityscenarioswhileoptimisingcomputationalperformancecomparedtoothermodels.
Keywords:agent-basedmodel;multi-levelbehaviour;pedestrianmodelling;multi-scalesimulation
Citation:Dang,H.-T.;Gaudou,B.;
Verstaevel,N.HyPedSim:A
Multi-LevelCrowd-Simulation 1. Introduction
Framework—Methodology,
Pedestriansimulationisaneffectivetooltomodelandstudythebehaviourofpedestri-
Calibration,andValidation.Sensors
ansinvariouscontexts,fromoptimisationofpedestrianflowstosafetyissues[1].Pedestrian
2024,24,1639. https://doi.org/
behaviourcancommonlybemodelledintoathree-layerlevelarchitecture[2]:
10.3390/s24051639
• Strategiclevel: pedestriansdeterminealistofactivities(ortargets)andwhenthey
AcademicEditor:RaffaeleGravina wanttoperformtheseactivities.
• Tactical level: pedestrians choose a path to the predefined destinations based on
Received:31January2024
informationabouttheenvironment.
Revised:28February2024
Accepted:29February2024 • Operationallevel:pedestriansadjusttheirlocalmovementssuchascollisionavoidance
Published:2March2024 toadapttothesurroundingarea.
In order tobuild a pedestriansimulation, modellershave to effectivelyinstantiate
theirmodelforatleastoneofthethreelayers,thatistosayatleastonestrategicmodel
(alsoreferredtoasgoalselectionmodel)[3,4],oronetacticallevelmodel(alsoknownas
Copyright: © 2024 by the authors.
pathplanningmodel)[5,6],oroneoperationallevelmodel[7,8]. Themajorityofresearch
Licensee MDPI, Basel, Switzerland.
contributestotheoperationallevelbecausethisleveladdressestheimmediate,physical
Thisarticleisanopenaccessarticle
behaviorofpedestrianssuchascollisionavoidanceorlocalmovements. Thispaperfocuses
distributed under the terms and
onselectingtheproperalgorithmfortheoperationallevelwhichcomputesthevelocities
conditionsoftheCreativeCommons
Attribution(CCBY)license(https:// andspeedofeachpedestrianbasedonlocalinformation.
creativecommons.org/licenses/by/ Manytypesofoperationalmodelsexistintheliterature,eachmodelbeingbuiltto
4.0/). capture and mimic a specific phenomenon [9]. Therefore, their performance differs if
Sensors2024,24,1639.https://doi.org/10.3390/s24051639 https://www.mdpi.com/journal/sensors

Sensors2024,24,1639 2of19
theyareputintocontextsforwhichtheyhavenotbeendesigned. Microscopicmodels
areusuallyusedtosimulatepedestriansinlow-andmedium-densitysituations,where
the density level is less than 2 ped/m2 [1]. These models encounter specific problems
whenappliedtohigh-densitysituations,suchasabnormalvibrationswiththeSocialForce
Model[10],congestionindensebidirectionalflowwiththeVelocityObstacleModel[11],
andunrealisticresultsintermsofcollisionmetricswiththedata-drivenmodels[12,13].
On the other hand, pedestrian dynamics in high-density situations are similar to fluid
flow [14], and fluid-like equation models [14,15] are particularly appropriate for these
scenarios due to their assumption of the continuousness of pedestrian flow. Given the
observedvariabilityintheperformanceofpedestrian-simulationmodelsacrossdifferent
crowddensities,theintegrationofmultiplemodelsisrequiredtoaccommodatethefull
spectrumofpotentialscenarios.
This contribution proposes and evaluates an agent-based model to enable agents
todynamicallychangetheiroperationalmodelbasedonlocaldensitytoadapttotheir
dynamicenvironments. Anagent-basedapproachisselectedasitisacommonmethodto
modelpedestriansinwhichagentsrepresentpedestrianswithdecision-makingcapabilities,
personalcharacteristics,andvariedlevelsofoperationsandinteractions[16]. Localdensity
estimation is achieved through predefined regions in the environment, which enables
contextualandstructuredadaptationtovariousenvironments. Additionally,theuseofpre-
definedareascanfacilitatetheimplementationofthemodelbyprovidingamoreintuitive
andmanageableapproachtoestimatingdensity. Theabilitytocombinemicroscopicand
mesoscopicmodelsformulti-scalesimulationisstudiedthroughausecaseofpedestrian
crowdsattheFestivalofLights,Lyon,France—theso-calledHyPedSimframework. This
casestudydemonstratestheutilityoftheframeworkwithrespecttointegratingdifferent
models in order to enable festival organisers to test various experiments of large-scale
crowdsimulationforsafetyplanningandcontrol.
The paper is organised as follows. Related works are summarised in Section 2.
Section3describesourproposedagent-basedmodelforthemulti-levelbehaviourofpedes-
trians. Next, Section 4 illustrates the ability to couple models through the applications
ofsimulatingpedestriancrowdsattheFestivalofLights. Theperformanceofthehybrid
modelincomparisontoothermodelsisthendemonstratedinSection5. Finally,thepaper
endswithaconclusionanddiscussioninSection6.
2. RelatedWork
Hybridmodellingisamethodologythatincorporatesdifferentmodellingtechniques
into a single framework. In pedestrian modelling, a hybrid model usually integrates
macroscopicormesoscopicmodelswithmicroscopicmodels[17].Thiscombinationenables
thehybridmodeltoexploitthestrengthsofbothapproaches,therebyachievingabalance
between simulating global crowd dynamics with reasonable computational cost while
preservingthedetailedrepresentationofindividualbehaviour.
Theclassificationofhybridmodelsreliesonthecommunicationmechanismbetween
differentsimulationmodels,whichcanbecategorisedintotwomaintypes: auto-switch
modelsandregion-basedmodels. Auto-switchmodels[18–20]allowonlyonemodeltorun
atatimebutcanswitchfromamacroscopicmodeltoamicroscopicmodelandviceversa
basedonatriggercondition. Incontrast,theregion-basedmodel[21,22]assignscertain
areasintheenvironmentforeachmodelandrunsthesemodelsconcurrently. Amechanism
fortheaggregationanddisaggregationofcrowdsisrequiredforhybridmodelstohavea
consistenttransitionbetweenthemacroscopicandmicroscopiclevels.
Ontheotherhand,thecalibrationofpedestrian-simulationmodelsisanessentialstep
toimprovetherealismofsimulationresults. Thisstepinvolvesfine-tuningtheparame-
tersofapedestrian-simulationmodeltoensurethatsimulationoutputsmatchobserved
data[23]. Varioustechniqueshavebeenusedtocalibratesimulationmodelssuchasgenetic
algorithm[24],Bayesianinference[25],andmaximumlikelihoodestimation[26]. However,
calibratinghybridmodelsrequiresgreatercomplexity,astherearemoreparametersacross

Sensors2024,24,1639 3of19
multipleconstituentmodels. Anotherdifficultyspecifictocrowdmodelsisthelackofem-
piricalpedestriandatainhigh-densitysituationsduetochallengesinaccuratelyextracting
pedestrianfeaturesfromvideorecordingsofcrowds[27].
Currently,thereisalackofageneralframeworkformodellingmulti-levelpedestrian
behaviourthatallowsagentstodynamicallychangetheiroperationalmodels. Although
Curtis et al. [28] proposed the Menge framework, a crowd simulator that aggregates
different modelling algorithms for each level of pedestrian behaviour, this framework
only allows one modelling technique to be implemented at the operational level in the
simulation. Totacklethischallenge,ourworkfocusesondevelopinganagent-basedmodel
thatsimulatesmulti-levelpedestrianbehaviourandiscompatiblewithvariousmodelling
algorithms at each level. Furthermore, this model enables pedestrian agents to switch
theiroperationalmodelsinresponsetochangesinlocaldensity. Adetaileddescriptionis
providedinthefollowingsection.
3. HyPedSimFramework
This section presents HyPedSim, a framework that allows agents to dynamically
changetheiroperationalmodels. Notethatwhileourprimaryfocusisattheoperational
level,thetacticallevelcomponentisalsodescribedtodemonstratethatthisapproachis
extensibletomodelthehigherlevelsofpedestrianbehavior.
3.1. GeneralOverview
Theenvironmentisdividedintodifferentzones,witheachzonecomprisingwalkable
spaceandpotentialobstacles. Thisdivisionoftheenvironmentcanbebasedonexpert
knowledgeorparticularcrowdcharacteristicsandenvironmentalcriteria. Figure1illus-
tratesanexampleoftheenvironmentseparatedintofourdistinctzoneswhileaconcrete
exampleofzonesisdisplayedinSection4. Anappropriatepedestrian-simulationmodel,
suchastheSocialForceModel[7]orContinuumCrowdsModel[15],isselectedtosimulate
pedestriansineachzonedependingoncrowddensity. Eachzoneisassociatedwithspecific
triggeringrulesandtransitionfunctions.
Thetriggeringrulesevaluatepedestrianandenvironmentalcharacteristicswithinthe
respectivezonetoselectsuitablemodelsforpedestriansimulation. Duetothevarying
performanceofpedestrianmodelsacrossdifferentcrowddensities, theserulesidentify
appropriate models to accurately capture the dynamics within each area. When new
individualsenterazone,thetransitionfunctionsareactivatedtoadapttheirinformation,
facilitatingasmoothtransitionfromtheirpreviouszonetothecurrentone.
Whenenteringanewzone,pedestriansadjusttheirtacticalandoperationalmodelsto
alignwiththerequirementsofthecorrespondingzone. Toensureagenericandextensible
approachforvariouspedestrian-simulationmodels,anagent-basedmodelisproposed
inSection3.2tomodelthemulti-levelbehaviourofpedestrians. Thisagent-basedmodel
enablespedestrianstodynamicallyselecttheappropriatemodellingalgorithmateachlevel
ofbehaviour.
Figure1.Generaloverview.

Sensors2024,24,1639
4of19
3.2. Agent-BasedModelforMulti-LevelBehaviour
Todevelopanagent-basedmodelformulti-levelpedestrianbehaviour,anabstraction
isfirstintroducedtodescribetheproblemofpedestrianmodelling. Theproblemisdivided
into two subproblems: tactical and operational subproblem (the integration of a strategic
= {E,A},whereEand
| subproblemisnotinthescopeofthispaper). |     |     | SupposethatS |     | Aare |
| -------------------------------------- | --- | --- | ------------ | --- | ---- |
theenvironmentandthesetofagentsinsimulation,respectively. Thetacticalsubproblem
S×t×R2 → R2,
can be formalised by the function T, T : which maps the simulation
R2.
state,time,andtheagents’destinationtothelocaltargetwhichisin Theoperational
|            |                   |             | S×t×R2×{0,1} → | R2.          |     |
| ---------- | ----------------- | ----------- | -------------- | ------------ | --- |
| subproblem | can be formalised | as follows: | O :            | The function | O   |
mapsthelocalsimulationstateS,time,andlocaltarget,andabinaryvalue(1ifagentsare
R2,
inhigh-densityzonesor0otherwise)toafeasiblevelocityin whichisthenusedto
updateagents’locationsinthenextsimulationstep. Ingeneral,theproblemofpedestrian
modellingcanbestatedviathefollowingmathematicalformulation:
|     |     | v (t)   | =O(T(t))        |     | (1) |
| --- | --- | ------- | --------------- | --- | --- |
|     |     | i       | i i             |     |     |
|     |     | p (t+1) | = p (t)+v (t)∆t |     | (2) |
|     |     | i       | i i             |     |     |
wherev (t)andp (t)arethevelocityandthelocationofagentiinthexy-coordinatesystem
|     | i i |     |     |     |     |
| --- | --- | --- | --- | --- | --- |
attimet,respectively,and∆tisthedurationofasimulationstep.
Giventhedescriptionabove,anagent-basedmodelisdesignedasshowninFigure2.
To include different modelling algorithms, each subproblem is represented by an ab-
stractclass(“class”referstotheclassicaldefinitionintheObjectOrientedProgramming
paradigm).ThetacticalsubproblemispresentedviatheTacticallevelwhiletheOperationallevel
classpresentstheoperationalsubproblem.Eachabstractclasscancontaindifferentinheritance
subclasses,whereeachsubclassrepresentsaspecificmodeltosimulatevariousbehaviours
dependingonthesituation(strategypattern). ThePedestrianclasshastwoattributes,which
aretactical_level andoperational_level,thatareresponsibleforcommunicatingwiththe
TacticallevelandOperationallevel. Thepedestrianagentsareonlyallowedtopresentone
modelforeachlevelofbehaviouratatime,butthatmodelmaybechangedbasedonthe
stateoftheenvironmentinwhichthepedestrianagentsareoperating.
Figure2.Agent-basedmodelformulti-levelpedestrianbehaviour.

Sensors2024,24,1639 5of19
Eachmodellingalgorithmforeachlevelneedstoinheritthecorrespondingabstract
class. The Tactical level and Operational level classes return the local target and feasible
velocity for pedestrians, respectively. What should be noted here is that in the simula-
tion environment, excluding the Pedestrian class, only one single instance of each class
is created (singleton pattern). Therefore, our model does not increase complexity but
improvestheflexibilityofsimulation. Furthermore,itispossibletochangethemodelling
algorithmateachlevelofbehaviourbysimplyupdatingthevariablestactical_level and
operational_levelinthePedestrianclass.
3.3. PedestrianActivityDiagram
Figure3illustratestheactivitydiagramofpedestrianagentsateachsimulationstep.
Initially,theagentsperceivetheirsurroundingenvironmenttoidentifyneighbouringagents.
Subsequently,iftheagentshaveeitherreachedtheircurrentlocaltargetordonothavea
localtarget,theyexecutedefinelocaltargetbehaviourwhichinvokestheircorresponding
inheritance model from the Tactical level class to assign a new local target. Afterward,
pedestrian agents perform the move behaviour using the returned velocity from their
respectiveinheritancemodelintheOperationallevelclass.
Aftermovingtonewlocations,pedestrianscheckwhethertheyhavearrivedattheir
destination. Ifyes,theirmovementiscompleted. Otherwise,theydetermineiftheyhave
transitionedintoanewzone. Insuchcases,pedestrianagentsneedtoupdatetheirstates
bysendingarequesttothezoneentitytoobtaininformationaboutthetacticalandopera-
tionalmodelsemployedinthisnewzone. Thisqueryreturnstheresultstactical_level
new
and operational_level , which represent the operational and tactical in use within the
new
zone, respectively. Pedestrians then updatetheir attributes by setting theiroperational
variableoperational_leveltooperational_level andtheirtacticalvariabletactical_levelto
new
tactical_level .
new
Thiscontinuousprocessofperceivingtheenvironment,defininglocaltargets,moving,
andupdatingstatesbasedonzonetransitionsenablespedestrianagentstonavigatethrough
the simulation space effectively. This dynamic approach allows for the modelling of
complexscenariosandinteractionsbetweenagents,accountingforvaryingtacticaland
operationalmodelsacrossdifferentzones.

Sensors2024,24,1639 6of19
Figure3.Pedestrianactivitydiagramateachsimulationstep.
4. ApplicationtotheFestivalofLights
ThissectiondemonstratesthecapacityoftheHyPedSimframeworktomodellarge,
dense crowds in mass-gathering events such as the Festival of Lights. The festival is
first introduced, followed by a discussion of empirical data collection. The pedestrian-
simulationmodelsandtheircouplingusedintheHyPedSimframeworkarethendescribed
indetail. Finally,thecalibrationoftheframeworkusingageneticalgorithmalongwiththe
validationandsensitivityanalysisofthecalibrationresultsarepresented.
4.1. FestivalofLights
TheFestivalofLights[29]isanannualartfestivalinLyon,France. DuringtheFestival
ofLights,visitorsgathertowatchlightshowsprojectedontothewallsofthecity’smost
beautiful monuments. Figure 4 shows pedestrians watching a light show in Place des
Terreaux(ashighlightedbytheredrectangle),thefestival’scentralplazaandmostcrowded
area. Aftertheshowends,pedestriansheadtowardsthetwopre-configuredexitroads
(ConstantineRoadandChenavardRoad)designedforsafetymanagement,asillustrated
viathebottom-leftbluearrows.

Sensors2024,24,1639 7of19
Figure4. AscreenshotofpedestrianswatchingtheshowatthePlacedesTerreauxin2022(https:
//www.fetedeslumieres.lyon.fr/fr/oeuvre/grand-mix-au-musee-des-beaux-arts-de-lyon(accessed
on30January2024))andmaincirculationoftheexitingcrowd.
4.2. DataCollection
Twocamerasareusedtorecordthecrowdexiting,witheachcameracorrespondingto
oneexitroad. Subsequently,thepedestrianoutflowoneachroadismanuallycalculated.
Figure5showstheinstantoutflowofpedestriansovertimeonConstantineandChenavard
Roads. Atotalof3833pedestriansarecounted,with1803pedestriansonConstantineRoad
and2030pedestriansonChenervardroad. Theexittimeofthecrowdisalmost400s. The
Gaussianfiltermethodwithastandarddeviationof2.0fortheGaussiankernelisapplied
toreducefluctuationerrorandimprovetheconsistencyoftheoutflow.
(a) (b)
Figure5.Empiricaloutflowofpedestrians.(a)TheoutflowofConstantineRoad.(b)Theoutflowof
ChenavardRoad.
4.3. Pedestrian-SimulationModels
During the pedestrian exit process, the plaza experiences high density, while the
two exit roads exhibit lower density. Our proposed agent-based model can effectively
simulatethesesituationswheredensityvariesspatiallyandtemporally. Toachievethis,
twopedestrian-simulationmodels—theSocialForceModel[7]andtheContinuumCrowds
Model[15],aswellastheirhybridisationinHyPedSim—areincorporatedattheoperational
leveloftheframeworktosimulatedensecrowdexitscenariosattheFestivalofLights.

Sensors2024,24,1639
8of19
4.3.1. SocialForceModel
ThissectionpresentsthesimplifiedSocialForceModel(SFM)[7]usedintheframe-
work,whichdescribespedestrianmotionasdrivenbysocialforces. Theseforcesresult
frombothinternalfactors,suchasanindividual’sattractiontowardsapersonalgoal,and
external factors, like repulsion from neighbouring pedestrians. The SFM is formulated
basedonNewton’ssecondlaw:
|     |       | pref −v | (t) |           | (t)   |     |     |
| --- | ----- | ------- | --- | --------- | ----- | --- | --- |
|     |       | v       | i ∑ |           | − dij |     |     |
|     | a (t) | = i     | +   | n (t)Aexp | B     |     | (3) |
|     | i     | τ       |     | ij        |       |     |     |
j∈N(i)
where a (t),v (t) are the acceleration vector and velocity vector of pedestrian i at time
i i
|     | pref |     |     |     |     | Vpref ∥vpref∥ |     |
| --- | ---- | --- | --- | --- | --- | ------------- | --- |
t, respectively. Let v denote preferred velocity of pedestrian i, and =
i
representthepreferredspeedofpedestrians. ThefirsttermofEquation(3)accountsfor
the acceleration from the current velocity to the preferred velocity within the reaction
timeτ. ThesecondterminEquation(3)describesdistance-basedrepulsionforceswith
otherpedestriansintheneighboursetN(i),where A,Baretheparameterscontrollingthe
strengthandrangeoftherepulsionforcesand:
|       |            |         |          |       | x (t)−x    | (t)    |     |
| ----- | ---------- | ------- | -------- | ----- | ---------- | ------ | --- |
| d (t) | = ∥x (t)−x | (t)∥−(r | +r ) and | n (t) | = j        | i      | (4) |
| ij    | i          | j       | i j      | ij    |            |        |     |
|       |            |         |          |       | ∥x i (t)−x | j (t)∥ |     |
wherex (t)andr arethepositionattimetandradiusofpedestriani,respectively. d (t)is
| i i |     |     |     |     |     |     | ij  |
| --- | --- | --- | --- | --- | --- | --- | --- |
theseparationdistancebetweenpedestrianiand j,andn (t)istheunitvectorpointing
ij
fromx (t)tox (t). Figure6illustratesintuitivelytherepulsionforcef betweenpedestrian
| j i |     |     |     |     |     | ij  |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
iandj.
TheSFMhasbeendemonstratedtorealisticallyreproduceself-organisationphenom-
enainlow-densitysituationssuchaslaneformationandarc-shapedcloggingatbottle-
necks[7]. TherearefourparametersoftheSFMforcalibrationincluding: A,B,Vpref,τ.
Figure6.Descriptionofrepulsionforce f ij betweenpedestrianiandj.
4.3.2. ContinuumCrowdsModel
Ontheotherhand,Treuilleetal.[15]proposedtheContinuumCrowds(CC)Model,
whichtreatspedestrianflowsimilarlyasacontinuumwithouttakingintoaccountindivid-
ualdifferences. Globalnavigationismanagedviadynamicpotentialfieldusingtheeikonal
equation(Equation(5)):
|     | ∥∇ϕ(x)∥ | =C  |     |     |     |     | (5) |
| --- | ------- | --- | --- | --- | --- | --- | --- |
∇ϕ(x)
|     |     | v = −f(x,θ) |     |     |     |     | (6) |
| --- | --- | ----------- | --- | --- | --- | --- | --- |
∥∇ϕ(x)∥

Sensors2024,24,1639 9of19
where ϕ represents the potential function and C denotes the estimated unit cost in the
directionofthegradient∇ϕ. Thecostvaluetothegoalsisevaluatedbasedondistance,
time,anddiscomfortfactors. Pedestrianvelocityisdeterminedbythedirectionopposite
thegradient,withthemagnitudedependingonthespeedfield f(x,θ)evaluatedatposition
xwithmovingdirectionθ.
TheCCmodelissuitableforsimulatinglargecrowdsinextreme-densitysituations
with computational efficiency. To apply the CC model, the environment is discretised
into cells. Pedestrians in the same cells, with the same target, have the same velocity.
Themagnitudeofvelocityineachcell,assumingthattheenvironmentaltopographyis
characterisedwithnoeffectofslope,isdefinedbasedonlocaldensity:
ρ(x+rn )−ρ
f(x,θ) = f − θ min(f − f (x,θ)) (7)
max ρ −ρ max flow
max min
whereρ , ρ arethemaximumandminimumdensitythresholdsaffectingthespeed
max min
value,respectively. f (x,θ)representstheaverageflowspeedinthedirectionθatthe
flow
positionx. Likewise,ρ(x+rn )denotesthelocaldensityevaluatedatthepointx+rn
θ θ
whichisatdistancerfromxinthedirectionθ.
Figure 7 describes the relationship between density and pedestrian speed. Pedes-
trianspeedreachesitsmaximumvaluewhenthedensityisbelowρ . Incontrast,ifthe
min
density exceeds ρ , pedestrian speed is limited to the average flow speed of crowds.
max
Theminimumvalueofaverageflowspeedissetat f . Betweenthesedensitythresh-
min
olds,pedestrianspeedlinearlydecreasesfromitsmaximumvaluetoitsminimumvalue.
Therefore,theparametersthatneedtobecalibratedare: f , f ,ρ ,ρ .
min max min max
Figure7.ParametersofCCmodel.
4.3.3. HybridModel
PedestrianagentsfollowtheactivitydiagramdepictedinFigure3ingeneral,with
additionaldetailswhenspecificallyappliedtosimulatingcrowdsattheFestivalofLights.
Specificationofoperationallevelmodels: Duringthepedestrianexitprocessatthe
PlacedesTerreaux,theplazaexperienceshighdensity,whilethetwoexitroadsexhibit
lowerdensity. Tohandlethesemulti-densitydynamics,theenvironmentisdividedinto
threedistinctzones(asillustratedviathethreerectanglesinFigure4).Theplazaisspecified
asahigh-densityzone(redrectangle)andtwoexitroadsarespecifiedaslow-densityzones
(bluerectangles). Eachzoneischaracterisedbyonespecificoperationallevelmodelfor
pedestriansimulation. Thespecificationsoftheoperationallevelmodelsforthesezones
areasfollows:
• TheCCmodel[15]forasingletargetcellisusedtosimulatepedestriansinthehigh-
densityzoneduetoitseffectivenessindensescenarios. Thisapproachleadstofurther
discretisation into cells, each storing information about the environment and the
pedestrians,suchasaveragevelocityandlocaldensity.

Sensors2024,24,1639 10of19
• TheSFM[7]isappliedtothetwolow-densityzonestosimulatepedestrianswhohave
exitedtheplazatooneofthetwoexitroads,asitcanrealisticallysimulatepedestrians
inlow-densitysituations.
Criteriatotransitionoperationallevelmodels:Thetransitioncriteriaareactivatedas
soonaspedestrianagentsmoveoutofthehigh-densityzoneintoanew,low-densityzone.
Whenthisoccurs,thetransitionruleisapplied,whichsetsthevariableoperational_level =SFM.
Additionally,theparametert isintroducedtoprovidebettercontroloverthetransitionby
delay
causingpedestrianstostandstillforashortperiodafterexitingthehigh-densityzone.
Exitchoicebehaviour: Oncepedestriansmeetthetransitioncriteria,theyprobabilisti-
callyselectoneofthetwoavailableexitroads. Theprobabilityofchoosinganexitroad
dependsonthedistancetoeachoftheexitroadsatthattime:
• IfpedestriansareclosertoConstantineRoad,theychooseConstantineRoadasthe
exitroadwiththeprobabilityofαandChenavardRoadwiththeprobabilityof1−α.
• Conversely,ifpedestriansareclosertoChenavardRoad,theychooseChenavardRoad
astheexitroadwiththeprobabilityofβandConstantineRoadwiththeprobabilityof
1−β.
Itisimportanttoacknowledgethatcombiningmicroscopicmodelsandmacroscopic
modelsoftenrequiresfurtheraggregationordisaggregationofindividualstoconvertand
transform individual information between these models. However, our hybrid model
usesamesoscopicmodelandamicroscopicmodel,bothofwhichretainrepresentation
attheindividuallevel. Therefore,ourmodelsidestepsthisadditionalstepasindividual
informationsuchaspositionandvelocityarepreservedwhentheytransitiontoanewzone.
4.4. ModelCalibration
Calibration of the framework is needed to realistically reproduce the pedestrian
outflowofthecrowdexitingduringtheFestivalofLights. Threetypesofparametersinthe
frameworkarespecifiedforcalibration:
• Hybridisation: t ,α,β.
delay
• ParametersofSFM: A,B,Vpref,τ.
• ParametersofCC: f , f ,ρ ,ρ .
min max min max
TheGeneticAlgorithm(GA)isusedtocalibratetheframeworkduetothelargeand
non-linearsearchspace. Theobjectivefitnessfunctioniscalculatedasmeannormalised
absoluteerror:
fitness = 1 ∑ N ( |f i obs− f i sim| ) +( |f i obs− f i sim| ) (8)
N fobs Constantine fobs Chenavard
i=1 i i
where fobs, fsim are the observed and simulated pedestrian outflow, respectively. The
objective fitness function measures the similarity between the simulated and observed
outflowacrossNobservations,withlowerfitnessvaluesindicatingbetteragreement. The
GAisoperatedthroughthefollowingsteps:
• Initialisation: A population of 128 individuals is initialised, with each individual
representingachromosomeconsistingof11genescorrespondingto11parametersfor
calibration. Eachparametergenewasinitialisedviarandomsamplingfromadefined
rangeofminimumtomaximumvaluesspecifictothatparameter. Thevalueinterval
oftheparametersforeachpedestrian-simulationmodelischosenbasedonsettings
commonlyusedintheliterature[7,15]. Letϕ denotetheithparametergeneineach
i
chromosome,whereϕmin andϕmax aretheminimumandmaximumallowablevalues
i i
oftheparameterϕ,respectively.Table1depictstherangeofvaluesfortheparameters.
i

Sensors2024,24,1639
11of19
Table1.Listofparametersandtheirranges.
| Type | Parameterϕi | ϕ min | ϕ max |
| ---- | ----------- | ----- | ----- |
|      |             | i     | i     |
|      | t           | 0.0   | 1.0   |
delay
| Hybrid | α   | 0.0 | 1.0 |
| ------ | --- | --- | --- |
|        | β   | 0.0 | 1.0 |
|        | A   | 0.5 | 5.0 |
|        | B   | 0.1 | 0.5 |
SFM
Vpref
|     |     | 0.8  | 1.5  |
| --- | --- | ---- | ---- |
|     | τ   | 0.4  | 0.6  |
|     | f   | 0.05 | 0.25 |
min
|     | fmax | 0.8 | 1.6 |
| --- | ---- | --- | --- |
CC
|     | ρ   | 0.05 | 0.5 |
| --- | --- | ---- | --- |
min
|     | ρmax | 6.0 | 8.0 |
| --- | ---- | --- | --- |
• Fitness evaluation: The fitness of individuals in the population is evaluated by
comparingthesimulatedoutflowdata,extractedfromsimulationsofacrowdexitingat
theFestivalofLights,withobservedoutflowusingthefitnessfunctioninEquation(8).
AtotalofN =20observationsareselectedviasystematicsampling. Implementation
detailsofthesimulationsaredescribedinthenextsection.
• Selection:Thisprocessreferstochoosingindividualswiththebestfitnessvaluesfrom
thepopulationtoserveasparentsforgeneratingoffspringforthenextgeneration. In
thiswork,50%ofindividualswiththelowestfitnessvaluesineachgenerationare
selectedasparentsforcrossoverandretainedforthenextgeneration.
• Crossover: Pairsofparentindividualsinthebest-selectedsetarecombinedtorepro-
duceoffspring. Uniformcrossoverisusedwitheachgeneofanoffspring’schromo-
somehavinga0.5probabilityoforiginatingfromthecorrespondinggeneofeither
parent,asshowninFigure8.
Figure8.Crossover.
• Mutation: Themutationoperatorrandomlyalterschromosomestopreventconverg-
ingtoalocallyoptimalsolution. Amutationrateof0.01isappliedtoeachgeneina
| chromosome. Ifamutationoccursfortheparametergeneϕ: |     |     |     |
| -------------------------------------------------- | --- | --- | --- |
i
|     | = ϕmin+γ(ϕmax−ϕmin), | 0≤ ≤1. |     |
| --- | -------------------- | ------ | --- |
|     | ϕ i                  | γ      | (9) |
|     | i i                  | i      |     |
whereγisarandomvaluebetween0and1.
Figure9presentstheflowofthecalibrationprocessexecutedusingtheGA.Anindi-
vidual,whichrepresentsasetofparameters,isinputintothecrowdexitingsimulationon
theGAMAplatform[30]toevaluatefitness. TheGAstopswhenthenumberofgenerations
exceeds150.

Sensors2024,24,1639 12of19
Figure9.Flowofthecalibrationprocess.
4.5. SimulationDetails
Theexperimentconfigurationforsimulatingthecrowdexitscenarioisasfollows:
• Thesimulationisconductedwithatimestep∆t =0.1s,with3883agents.
• Pedestriansareinitialisedwithauniformdistributionacrossthehigh-densityzone.
• AllsimulationsareconductedusingtheGAMAplatform[30]onaM1MacBookPro
with32GBofmemory.
4.6. CalibrationResults
Figure 10 shows the average fitness value and best fitness value of the population
over150generations. Itcanclearlybeseenthattheaveragefitnessexhibitsanexponential
decreaseinthefirst10generations. Then,itdeclinesgraduallyuntilgeneration35,where
itstabilisesfortheremainingduration. Similarly,thebestfitnessvalueofthepopulation
dropsrapidlyuntilgeneration30beforereachingastablestate.

Sensors2024,24,1639 13of19
Figure10.Averageandbestfitnessvaluesoverthegenerations.
Table2presentstheoptimalparametervaluesobtainedthroughthecalibrationprocess.
Thecalibratedαandβvaluesindicatethatpedestriansaremorelikelytochoosetheclosest
roadtoexit. However,βislowerthanα. Thiscanbeexplainedbythefactthatthereare
morepedestriansnearChenavardRoadthanConstantineRoadatthetimewhentheexit
choicebehaviourisperformed.
Table2.Optimalparametervaluesobtainedviathecalibrationprocess.
Parameterϕ t α β A B Vpref τ f f ρ ρ
i delay min max min max
Bestvalue 0.9 0.91 0.76 1.83 0.45 1.25 0.57 0.15 1.35 0.11 6.36
4.7. ModelValidation
Thecalibratedparametersareusedtoreproducethepedestrianoutflowofthecrowd
exitingattheFestivalofLights. Atotalof90simulationsareconductedwiththecalibrated
parameters. Thesimulatedoutflowisextractedandtheaverageiscomputedwitha95%
confidenceinterval. Figure11presentsacomparisonofsimulatedoutflowandobserved
outflowforthetwoexitroads.Asillustrated,thesimulatedoutflowexhibitsclosealignment
withtheobservedoutflowdata.
(a) (b)
Figure11.Comparisonofobservedandsimulatedoutflowforthetwoexitroads.(a)Constantine
Road.(b)ChenavardRoad.

Sensors2024,24,1639 14of19
4.8. SensitivityAnalysis
Itisimportanttounderstandhowdifferentparametersinthecalibratedmodelcan
influence the simulation results. A local sensitivity analysis is therefore conducted by
individuallyvaryingthevalueofoneparameteratatimearounditscalibratedvaluewhile
holdingallotherparametersconstant. Thevaluesvaryfrom−25%to25%inincrements
of5%aslongastheyfallwithintheircorrespondingpermissibleranges,exceptfort
delay
becauseofitsdependenceondiscretetimestepvalue. Foreachcombinationofparameter
values, 40 simulations are run to compute the average pedestrian outflow and its 95%
confidenceinterval.
Figure 12 presents the local sensitivity analysis results for each parameter. For all
hybridisationparameters,thefitnessfunctiongenerallyreachestheoptimalvalueatthe
calibratedvalueofeachparameter. Theparameterβdemonstratesthestrongestsensitivity
tothesimulationresults,withthefitnessvalueincreasingsharplyasβmovesawayfrom
0.75. Incontrast,althought andαdisplaysimilartrends,theireffectsonfitnessvalues
delay
arelesspronouncedthanthoseofβ.
Ontheotherhand,fortheparametersofthepedestrian-simulationmodels,thesensi-
tivityresultsdifferbetweentheSFMandCCmodels. FortheparametersoftheSFM,the
fitnessvaluesremainlargelyunchanged,indicatingthattheSFMparametervariationsdo
notsubstantiallyaffectthefitnessvalueandtheoutflowresults. Fortheparametersofthe
CCmodel,onlythoseparametersspecifyingpedestrianspeed,including f and f ,
min max
exhibitstrongsensitivitytothefitnessvalues,witharapidincreasewhentheseparameters
deviatefromtheircalibratedvalues. Incontrast,theparametersρ andρ havealmost
min max
noimpactonthefitnessvalue.
(a) (b) (c)
Figure12.Cont.

Sensors2024,24,1639 15of19
(d) (e) (f)
(g) (h) (i)
(j) (k)
Figure 12. Local sensitivity analysis for different parameters. (a) t , (b) α, (c) β, (d) A, (e) B,
delay
(f)Vpref,(g)τ,(h) f
min
,(i) fmax,(j)ρ
min
,(k)ρmax.
5. PerformanceAnalysis
Thissectiondemonstratestheperformanceofthehybridmodelinsimulatingalarge
numberofpedestrianagents.Assuch,thehybridmodeliscomparedtothreeothers:
• SFM-onlymodel: theSFMisappliedinallthreezones.
• 3-CC-1 model: consists of three separate CC models, each with one target cell for
simulatingonesinglezone.
• 1-CC-2model: oneCCmodelforsimulatingtheentireenvironment,withtwodesig-
natedtargetcellsrepresentingtwoexitroads. Thisconfigurationincreasescomputa-
tionalcomplexitycomparedtousingonlyonetargetcell.
Foreachsimulation,twoindicatorsarecomputed,andanaverageisdeterminedfrom
atotalof15simulationsforeachmodel:
• Densitymap(inped/m2)ofpedestriandensitydistributionacrossthesimulationarea.
• Computationtime(ins)requiredtocalculateonesimulationstep.
Figure 13 presents the density maps of various models over different time steps
(t=60s,150s,240s). IntheSFM-onlymodel,thehighestdensityarea,withamaximum
density of 3.5 ped/m2, is observed in both the plaza and the two exits. Similarly, the
3-CC-1modeland1-CC-2modelcansimulateextremelyhighdensitiesof6–8ped/m2,
buttheseextremelyhigh-densityareasalsoappearinboththeplazaandthetwoexits. In
contrast,thehybridmodelexhibitsacleardifferenceindensitylevelsbetweentheplaza
andthetwoexits. Theseresultsindicatethatthehybridmodelcaneffectivelysimulate
pedestriansinenvironmentswithamixoflow-andhigh-densitysituations. Furthermore,
akeyadvantageofthismodelisitsgenericnatureandflexibility,asitcanaccommodate

Sensors2024,24,1639 16of19
anycombinationofzonesandmodels,enablingthemodellingofvariousscenariosand
crowddynamics.
s06=t
s051=t
s042=t
SFM-only 1-CC-2 3-CC-1 Ourmodel
Figure13.Densitymapsamongdifferentmodelswith6000simulatedagents.
Next, various numbers of pedestrian agents (3 K to 15 K) are used to evaluate the
simulation time of different models. Figure 14a displays the simulation of 6000 agents
atPlacedesTerreauxusingthehybridmodel,withpedestriansinthehigh-densityzone
representedinredandpedestriansinthelow-densityzonesshowninblue. Theresults,
shown in Figure 14b, indicate that the SFM-only and 3-CC-1 models have the longest
simulationtimes,whichincreasesignificantlyasthenumberofpedestriansgrows,while
the1-CC-2modelhasasimilarsimulationtimetothematfirstbutdropsasthenumberof
agentsincreases. Incontrast,ourmodeldemonstratessuperiorperformanceintermsof
simulationtime,withalargedifferencefromtheothermodelsobservedasthenumberof
pedestriansgrows. Thisfindingindicatesthatusingmesoscopicmodelsforlow-density
regionsisunnecessary,andtheycanbereplacedwithmicroscopicmodels. Theseresults
suggestthathavingdifferentmodellingalgorithmsateachlevelnotonlyimprovesthe
varietyofbehaviourobservedinvariousscenariosbutalsoenhancesoverallperformance
comparedtousingonlymicroscopicmodelsormultiplemesoscopicmodels.
(a) (b)
Figure14.Simulationresults.(a)Simulationof6000agentsatthePlacedesTerreauxusingthehybrid
modelwithpedestriansinthehigh-densityzoneinredandthoseinthelow-densityzonesinblue.
(b)Comparisonofperformancefordifferentmodels.

Sensors2024,24,1639 17of19
6. ConclusionsandDiscussion
Large-scalecrowdphenomenaarecomplextomodelasthebehaviourofpedestrians
needs to be described at strategic, tactical, and operational levels and it is impacted by
the density of the crowd. Particularly in the operational level modelling, each model
canonlysimulateasingletypeofpedestriandynamic,whilepedestriandynamicsvary
significantlydependingonthedensityoftheenvironment. Thispaperproposesanagent-
based model for simulating the multi-level behaviour of pedestrians, where agents are
abletodynamicallychangetheiroperationalmodelbasedonlocaldensity. Theabilityto
combinedifferentmodelsoftheproposedagent-basedmodelformulti-scalesimulationis
evaluatedthroughausecaseofpedestriansattheFestivalofLights,Lyon,France.
The hybrid model is calibrated using a genetic algorithm that utilises pedestrian
outflowdataextractedfromvideorecordingsofexitingcrowdsatthefestival. Simulation
resultsofthecalibratedmodelshowamatchbetweensimulatedandobservedpedestrian
outflowovertime. Furthermore,alocalsensitivityanalysisisthenconductedtoidentify
themostsensitiveparametersinthemodel. Finally,theperformanceofthehybridmodel
is compared to different models in terms of density map and computation time. The
comparison results demonstrate that the hybrid model has the capacity to effectively
simulate pedestrians across varied density scenarios while optimising computational
performancecomparedtoothermodels.
Theproposedframeworkisusefulforsimulatingabroadrangeofpedestriandynamics
throughitscapacitytointegratevariouspedestrian-simulationmodelsandtheircoupling.
Thecombinationofthesemodelscanbeusedforlarge-scaleandmultilayeredsimulations
ofcrowdsacrossnumerousscenarios. Additionally,theframeworkfacilitatescomparative
analysis of the performance of different pedestrian-simulation models. Moreover, the
proposedframeworkisnotonlygenericinthedomainofpedestrianmodellingbutalso
extensibletootherrelateddomainssuchastrafficsimulationandsocialsimulation.
Ourfutureworkaimstoincorporateagreatervarietyofmodellingalgorithmsforeach
levelofbehaviour,particularlyattheoperationallevel. Then,theselectionofanoptimal
algorithmateachlevelofbehaviourandthecriteriaforswitchingthesealgorithmsmustbe
definedbasedonthedensityofeachregion.Anotherpromisingdirectioninvolvesapplying
density-based clustering algorithms to pedestrian coordinates in order to dynamically
estimatethelocaldensityofenvironments.
AuthorContributions: H.-T.D.:Conceptualisation,Methodology,Software,Formalanalysis,Datacu-
ration,Visualisation,Writing—Originaldraft,Writing—Reviewandediting;B.G.:Conceptualisation,
Methodology,Writing—Reviewandediting,Fundingacquisition,Supervision;N.V.:Conceptualisa-
tion,Methodology,Writing—Reviewandediting,Fundingacquisition,Supervision.Allauthorshave
readandagreedtothepublishedversionofthemanuscript.
Funding:TheauthorsacknowledgetheFranco-GermanresearchprojectMADRASfundedinFrance
bytheAgenceNationaledelaRecherche(ANR,FrenchNationalResearchAgency),grantnumber
ANR-20-CE92-0033, and in Germany by the Deutsche Forschungsgemeinschaft (DFG, German
ResearchFoundation),grantnumber446168800.
InstitutionalReviewBoardStatement:Notapplicable.
InformedConsentStatement:Notapplicable.
DataAvailabilityStatement: Thedatathatsupportthefindingsofthisstudyareavailablefromthe
correspondingauthor,Huu-TuDang,uponreasonablerequest.
ConflictsofInterest:Theauthorsdeclarenoconflictsofinterest.

Sensors2024,24,1639 18of19
Abbreviations
Thefollowingabbreviationsareusedinthismanuscript:
SFM SocialForceModel
CC ContinuumCrowds
GA GeneticAlgorithm
References
1. Duives,D.C.;Daamen,W.;Hoogendoorn,S.P.State-of-the-artcrowdmotionsimulationmodels.Transp.Res.PartCEmerg.Technol.
2013,37,193–209.[CrossRef]
2. Hoogendoorn,S.P.;Bovy,P.H.L.PedestrianRoute-choiceandactivityschedulingtheoryandModels.Transp.Res.PartBMethodol.
2004,38,169–190.[CrossRef]
3. Haghani,M.;Sarvi,M.Humanexitchoiceincrowdedbuiltenvironments: Investigatingunderlyingbehaviouraldifferences
betweennormalegressandemergencyevacuations.FireSaf.J.2016,85,1–9.[CrossRef]
4. Kielar,P.M.;Borrmann,A.Modelingpedestrians’interestinlocations:Aconcepttoimprovesimulationsofpedestriandestination
choice.Simul.Model.Pract.Theory2016,61,47–62.[CrossRef]
5. vanToll,W.G.;Cook,A.F.;Geraerts,R.Real-timedensity-basedcrowdsimulation.Comput.Animat.VirtualWorlds2012,23,59–69.
[CrossRef]
6. Jiang,Y.;Chen,B.;Li,X.;Ding,Z.DynamicnavigationfieldintheSocialForceModelforpedestrianevacuation. Appl. Math.
Model.2020,80,815–826.[CrossRef]
7. Helbing,D.;Farkas,I.;Vicsek,T.SimulatingdynamicalfeaturesofEscapepanic.Nature2000,407,487490.[CrossRef][PubMed]
8. vandenBerg,J.;Guy,S.J.;Lin,M.;Manocha,D.ReciprocalN-bodycollisionavoidance.InRoboticsResearch:The14thInternational
SymposiumISRR;Springer:Berlin/Heidelberg,Germany,2011;pp.3–19.
9. Papadimitriou,E.;Yannis,G.;Golias,J.Acriticalassessmentofpedestrianbehaviourmodels.Transp.Res.PartFTrafficPsychol.
Behav.2009,12,242–255.[CrossRef]
10. Pelechano,N.;Allbeck,J.;Badler,N.ControllingIndividualAgentsinHigh-DensityCrowdSimulation.InProceedingsofthe
Eurographics/SIGGRAPHSymposiumonComputerAnimation,SanDiego,CA,USA,2–4August2007;pp.99–108.
11. Zhao,M.;Zhong,J.;Cai,W.Arole-dependentdata-drivenapproachforhigh-densitycrowdbehaviormodeling. ACMTrans.
Model.Comput.Simul.2018,28,1–25.[CrossRef]
12. Korbmacher,R.;Dang,H.-T.;Tordeux,A.Predictingpedestriantrajectoriesatdifferentdensities: Amulti-criteriaempirical
analysis.Phys.AStat.Mech.ItsAppl.2024,634,129440.[CrossRef]
13. Dang,H.-T.;Korbmacher,R.;Tordeux,A.;Gaudou,B.;Verstaevel,N.TTC-SLSTM:Humantrajectorypredictionusingtime-to-
collisioninteractionenergy.InProceedingsofthe202315thInternationalConferenceonKnowledgeandSystemsEngineering
(KSE),Hanoi,Vietnam,18–20October2023;pp.1–6.
14. Helbing,D.AFluidDynamicModelfortheMovementofPedestrians.ComplexSyst.1992,6,391–415.
15. Treuille,A.;Cooper,S.;Popovic´,Z.Continuumcrowds.ACMTrans.Graph.2006,25,1160–1168.[CrossRef]
16. Martinez-Gil,F.;Lozano,M.;García-Fernández,I.;Fernández,F.Modeling,evaluation,andscaleonartificialpedestrians: A
literaturereview.ACMComput.Surv.2017,50,1–35.[CrossRef]
17. Siyam,N.;Alqaryouti,O.;Abdallah,S.Researchissuesinagent-basedsimulationforpedestriansevacuation.IEEEAccess2020,8,
134435–134455.[CrossRef]
18. Göttlich,S.;Pfirsching,M.Amicro-macrohybridmodelwithapplicationformaterialandpedestrianflow.CogentMath.Stat.
2018,5,1476049.[CrossRef]
19. Xiong,M.; Cai,W.; Zhou,S.; Low,M.; Tian,F.; Chen,D.; Ong,D.; Hamilton,B.Acasestudyofmulti-resolutionmodeling
forcrowdsimulation.InProceedingsofthe2009SpringSimulationMulticonference,SanDiego,CA,USA,22–27March2009;
pp.1–8.
20. Xiong,M.;Tang,S.;Zhao,D. Ahybridmodelforsimulatingcrowdevacuation.NewGener.Comput.2013,31,211–235.[CrossRef]
21. Xiong,M.;Lees,M.;Cai,W.;Zhou,S.;Low,M.Y.Hybridmodellingofcrowdsimulation. ProcediaComput. Sci. 2010,1,57–65.
[CrossRef]
22. Biedermann,D.H.;Clever,J.;Borrmann,A.Agenericanddensity-sensitivemethodformulti-scalepedestriandynamics.Autom.
Constr.2021,122,103489.[CrossRef]
23. Sparnaaij,M.;Duives,D.C.;Knoop,V.L.;Hoogendoorn,S.P.Multiobjectivecalibrationframeworkforpedestrian-simulation
models:Astudyontheeffectofmovementbasecases,metrics,anddensitylevels.J.Adv.Transp.2019,2019,1–18.[CrossRef]
24. Zeng,W.;Chen,P.;Yu,G.;Wang,Y.Specificationandcalibrationofamicroscopicmodelforpedestriandynamicsimulationat
signalizedintersections:Ahybridapproach.Transp.Res.PartCEmerg.Technol.2017,80,37–70.[CrossRef]
25. Gödel,M.; Bode,N.; Köster,G.; Bungartz,H.-J.Bayesianinferencemethodstocalibratecrowddynamicsmodelsforsafety
applications.Saf.Sci.2022,147,105586.[CrossRef]
26. Hoogendoorn,S.P.;Daamen,W.;Landman,R.Microscopiccalibrationandvalidationofpedestrianmodels—Cross-comparison
ofmodelsusingexperimentaldata.InPedestrianandEvacuationDynamics2005;Springer:Vienna,Austria,2005;pp.253–265.

Sensors2024,24,1639 19of19
27. Feng,Y.;Duives,D.;Daamen,W.;Hoogendoorn,S.Datacollectionmethodsforstudyingpedestrianbehaviour:Asystematic
review.Build.Environ.2021,187,107329.[CrossRef]
28. Curtis,S.;Best,A.;Manocha,D.Menge: Amodularframeworkforsimulatingcrowdmovement. Collect. Dyn. 2016,1,1–40.
[CrossRef]
29. FestivalofLights.Availableonline:https://www.fetedeslumieres.lyon.fr(accessedon30January2024).
30. Taillandier,P.;Gaudou,B.;Grignard,A.;Huynh,Q.-N.;Marilleau,N.;Caillou,P.;Philippon,D.;Drogoul,A.Building,composing
andexperimentingcomplexspatialmodelswiththeGamaPlatform.GeoInformatica2018,23,299–322.[CrossRef]
Disclaimer/Publisher’sNote: Thestatements, opinionsanddatacontainedinallpublicationsaresolelythoseoftheindividual
author(s)andcontributor(s)andnotofMDPIand/ortheeditor(s).MDPIand/ortheeditor(s)disclaimresponsibilityforanyinjuryto
peopleorpropertyresultingfromanyideas,methods,instructionsorproductsreferredtointhecontent.