TYPEOriginalResearch
PUBLISHED07November2024
DOI10.3389/fbuil.2024.1447377
fl
|     | A hybrid |     | work |     |     | ow          | connecting |     |     |     | a   |
| --- | -------- | --- | ---- | --- | --- | ----------- | ---------- | --- | --- | --- | --- |
|     | network  |     | and  |     | an  | agent-based |            |     |     |     |     |
OPENACCESS
|     | model |     | for | predictive |     |     |     | pedestrian |     |     |     |
| --- | ----- | --- | --- | ---------- | --- | --- | --- | ---------- | --- | --- | --- |
EDITEDBY
GiuseppeVizzari,
UniversityofMilano-Bicocca,Italy
|     | movement |     |     | modelling |     |     |     |     |     |     |     |
| --- | -------- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
REVIEWEDBY
MinhKieu,
TheUniversityofAuckland,NewZealand
JarosławWas,
|     | Anita Ullrich1*, |     | Franziska |     | Hunger1, |     | Ioanna | Stavroulaki2, |     |     |     |
| --- | ---------------- | --- | --------- | --- | -------- | --- | ------ | ------------- | --- | --- | --- |
AGHUniversityofScienceandTechnology,
| Poland | Adam | Bilock3, | Klas | Jareteg3, | Yury | Tarakanov4, |     |     |     |     |     |
| ------ | ---- | -------- | ---- | --------- | ---- | ----------- | --- | --- | --- | --- | --- |
AlexanderGösta5,6,JohannesQuist1,MetaBerghauserPont2and
*CORRESPONDENCE
AnitaUllrich,
Fredrik Edelvik1
anita.ullrich@fcc.chalmers.se
RECEIVED11June2024
1FCC,Fraunhofer-ChalmersResearchCentre,Gothenburg,Sweden,2DivisionofUrbanDesignand
ACCEPTED13September2024
Planning,ChalmersUniversity,Gothenburg,Sweden,3IndustrialPathSolutionsAB,Gothenburg,
PUBLISHED07November2024 Sweden,4ViscandoAB,Gothenburg,Sweden,5Liljewallarkitekter,Gothenburg,Sweden,6RISEResearch
InstitutesofSwedenAB,Stockholm,Sweden
CITATION
UllrichA,HungerF,StavroulakiI,BilockA,
JaretegK,TarakanovY,GöstaA,QuistJ,
BerghauserPontMandEdelvikF(2024)Ahybrid
workflowconnectinganetworkandanagent-
|     | Pedestrian | movement |     | has always | been | one | of the | main | concerns | for | urban |
| --- | ---------- | -------- | --- | ---------- | ---- | --- | ------ | ---- | -------- | --- | ----- |
basedmodelforpredictivepedestrian
|     | planning | and design, | but | it has | become | more | important |     | within | the sustainable |     |
| --- | -------- | ----------- | --- | ------ | ------ | ---- | --------- | --- | ------ | --------------- | --- |
movementmodelling.
Front.BuiltEnviron.10:1447377.
|     | development |     | agenda, | as walking | is  | crucial | to reducing |     | urban | emissions | and |
| --- | ----------- | --- | ------- | ---------- | --- | ------- | ----------- | --- | ----- | --------- | --- |
doi:10.3389/fbuil.2024.1447377
|           | fostering | liveable | cities.       | Therefore, |     | urban   | planners | need     | to  | take pedestrian |     |
| --------- | --------- | -------- | ------------- | ---------- | --- | ------- | -------- | -------- | --- | --------------- | --- |
| COPYRIGHT |           |          |               |            |     |         |          | workflow |     |                 |     |
|           | movement  | into     | consideration |            | as  | part of | the      |          | of  | planning        | and |
©2024Ullrich,Hunger,Stavroulaki,Bilock,
|     | designing | cities. | This | study outlines |     | a comprehensive |     |     | workflow | tailored | for |
| --- | --------- | ------- | ---- | -------------- | --- | --------------- | --- | --- | -------- | -------- | --- |
Jareteg,Tarakanov,Gösta,Quist,Berghauser
|     | urban planners. |     | It proposes |     | a hybrid | model | that | integrates |     | an agent-based |     |
| --- | --------------- | --- | ----------- | --- | -------- | ----- | ---- | ---------- | --- | -------------- | --- |
PontandEdelvik.Thisisanopen-accessarticle
distributedunderthetermsoftheCreative
|     | model, | which | simulates | the micro-scale |     | movement |     | of  | pedestrians | in  | outdoor |
| --- | ------ | ----- | --------- | --------------- | --- | -------- | --- | --- | ----------- | --- | ------- |
CommonsAttributionLicense(CCBY).Theuse,
|     | urban environments, |     | with | a   | network | model, | which | predicts |     | the aggregated |     |
| --- | ------------------- | --- | ---- | --- | ------- | ------ | ----- | -------- | --- | -------------- | --- |
distributionorreproductioninotherforumsis
flows
permitted,providedtheoriginalauthor(s)and pedestrian on a macro-scale. The hybrid model is applied to a
thecopyrightowner(s)arecreditedandthatthe
|     | pedestrian | precinct | in  | the | city centre |     | of Gothenburg, |     | Sweden, |     | and is |
| --- | ---------- | -------- | --- | --- | ----------- | --- | -------------- | --- | ------- | --- | ------ |
originalpublicationinthisjournaliscited,in
|     | compared | to  | real-world | measurements. |     | The | reasonable |     | agreement |     | between |
| --- | -------- | --- | ---------- | ------------- | --- | --- | ---------- | --- | --------- | --- | ------- |
accordancewithacceptedacademicpractice.
Nouse,distributionorreproductionis the simulation results and the real-world data supports the reliability of the
permittedwhichdoesnotcomplywiththese proposed workflow, underscoring the model’s ability to statistically predict
terms.
|     | pedestrian   | movement     |           | on a            | large | scale        | and individually |              | on            | a local   | scale. |
| --- | ------------ | ------------ | --------- | --------------- | ----- | ------------ | ---------------- | ------------ | ------------- | --------- | ------ |
|     | Furthermore, |              | the model | enables         |       | the analysis |                  | of flow      | distributions |           | and    |
|     | movement     | restrictions |           | and facilitates |       | the analysis |                  | of different | design        | scenarios |        |
andspecificpedestrianbehaviour.Thisfunctionalityisvaluableforurbandesign
|     | and planning |     | practice, | contributing |     | to the | optimisation |     | of  | pedestrian | flow |
| --- | ------------ | --- | --------- | ------------ | --- | ------ | ------------ | --- | --- | ---------- | ---- |
dynamics.
KEYWORDS
|     | agent-based | modelling, |     | network | model, | sensor | data, | validation, | digitisation, |     | urban |
| --- | ----------- | ---------- | --- | ------- | ------ | ------ | ----- | ----------- | ------------- | --- | ----- |
planninganddesign
|     | Abbreviations: | GDPR, | general | data protection |     | regulation; | NM, | network | model; | ABM, agent-based |     |
| --- | -------------- | ----- | ------- | --------------- | --- | ----------- | --- | ------- | ------ | ---------------- | --- |
model;ODM,origin-destination-matrix;RWD,real-worlddata.
| FrontiersinBuiltEnvironment |     |     | 01  |     |     |     |     |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |

Ullrichetal. 10.3389/fbuil.2024.1447377
1 Introduction socioeconomic predictors that are not predefined in development
plans (e.g., income and age). Statistical network-based models are
Rapidurbanisationandclimatechangeposecriticalchallenges more parsimonious. Although they have moderate accuracy, they
for urban planners and architects who, using elaborated canbeappliedmoredirectlyinscenarioanalysisandassessmentto
measurement techniques, high-fidelity simulation models, and guidetheearlydesignandplanningstagessincetheyonlyrelyon
artificial intelligence, aim for deep insights and understanding of spatial predictors that can be affected by design, such as street
thebuiltenvironmentandurbanprocesses.Inthelightofclimate centrality and urban density (Stavroulaki, 2022; Sharmin and
change, walking has a crucial role in emission-free travelling and Kamruzzaman, 2018). The macroscopic network model (NM)
fostering liveable cities (Stratford et al., 2020; Litman, 2020). applied in this study is such a parsimonious statistical model, as
Furthermore, walking contributes to health and wellbeing (e.g., willbe describedin detailin themethodology section.
Roe et al., 2020; Bird et al., 2018), social co-presence, inclusion CommonmicroscopicmodellingmethodsidentifiedbyDuives
and cohesion (e.g., Legeby et al., 2015; Legeby, 2013), and the et al. (2013) for crowd and pedestrian movement are the cellular
resilience of cities due to a reduced dependency on energy automatamodelstudiedbyBlueetal.(1997),thesocialforcemodel
sources (Berghauser Pont et al., 2021). Moreover, pedestrian introduced by Helbing et al. (2000), the activity–choice model
flows are recognised as an important driver of local markets and (Hoogendoorn and Bovy, 2004), and velocity-based models (Paris
economies(e.g.,Hillieretal.,1993;Hillier,1996).Itisthusclearthat etal.,2007).Cellularautomatamodelsdividethewalkingspacefor
pedestrianmovementisanurbanprocessthatmustbeunderstood pedestriansintoadiscretegrid.Pedestriansmovethroughthisgrid
inordertoplananddesignmoresustainableandsaferdevelopment based on constraints defined in the model. In contrast, the social
paths forcities. forcemodelrepresentspedestriansinacontinuousspacewithforce-
Pedestrian movement has been studied using different based interactions and movements. The activity-choicemodel is a
approaches and on different scales for many decades. As well as continuationofthesocialforcemodel,addinganactiveroutechoice
controlledexperiments,wheregeneralbehaviourcanbestudiedin for pedestrians, whereas, in the velocity-based model, pedestrians
specific circumstances, field observation using pedestrian-sensing choosetheirpathbasedonaknowledgeofsurroundingobstaclesto
technologyiswidelyusedtocollectreal-worlddata.Videorecording reachtheirdestinationasdirectlyaspossible.Duringthelastdecade,
techniques with image recognition enable awell-resolved study of crowdmovementsimulationsbasedonneuro-evolutionhavebeen
localphenomena.Inaddition,theavailabilityofmobilephonesignal studiedbySongetal.(2018)andWangetal.(2015).Inthisstudy,an
data can be used to analyse pedestrian movement in large areas. agent-basedmodel(ABM)basedonthesocialforcemodelisapplied
Nevertheless, signal post-processing in conjunction with data for themicro-scale simulations.
anonymisation due to the general data protection regulation Whilepedestrianmodellingistypicallyconductedatthemicro-
(GDPR) can lead to a coarse time resolution. The interested ormacroscale,intermediateapproachesalsoexist.Examplesinclude
readeris referred toan exhaustive review byDonget al.(2020). thecontinuummodelpresentedbyHoogendoornetal.(2014),the
However, these measurement techniques cannot be used to mesoscopic model for pedestrian dynamics in two dimensions by
forecast pedestrian movement in planned or newly designed Tordeux et al. (2018), and the mesoscopic queue models used by
places. The same applies to geographical contexts where Crocianiet al.(2016)and Lämmelet al.(2014).
collecting data on pedestrians is prohibited due to local Severalattemptshavebeenmadetodevelophybridmodels.For
restrictions. Therefore, various models have been developed to example,Xiongetal.(2009)createdamulti-resolutionmodelthat
simulate pedestrian movement, which aresummarised asfollows. couples an ABM with a flow-based model. The flow-based model
Variousmacroscopicmodellingmethodshavebeendeveloped usespedestrianvelocitiesanddensitiesfromtheABMtoefficiently
tosimulatepedestrianflowsonstreetnetworks.Ontheonehand, simulate stabilised flow,while the ABM is guided by flowrates to
route-choice models based on a discrete-choice framework adapt simulateunstabilisedflow.Kneidletal.(2013)combinedagraph-
traffic-modellingmethodologiestosimulatepedestriantrajectories based macroscopic model with a cellular automata microscopic
from origin to destination on a street network (e.g., Basu and model, enhanced by a dynamic navigation field to control
Sevtsuk, 2022; Sevtsuk et al., 2021; Bongiorno et al. 2021; Prato pedestrian movement. Crociani et al. (2016) developed a multi-
2009).Ontheotherhand,statisticalmodelsbasedonstreetnetwork scale model that integrates a cellular automata model with a
modelling predict aggregated pedestrian flows on a street level mesoscopic queue model, where pedestrian movement is steered
(i.e., number of pedestrians on each street segment for a given viaaqueueingprocess,improvingperformanceinlow-densityareas.
time-frame) (e.g., Bolin et al., 2021; Stavroulaki et al., 2019; Likewise,Lämmeletal.(2014)introducedahybridmodellinkinga
Berghauser Pont et al., 2019a; Özbil et al., 2011; Dhanani and queuemodelwithanoptimalreciprocalcollisionavoidancemodel.
Vaughan, 2016; Özbil et al., 2015; Berghauser Pont and Marcus, OtherexamplesofhybridmodelsareABMsdevelopedwithinthe
2015;Nettoetal.,2012;Peponisetal.,2008;HillierandIida,2005; fieldofspacesyntaxwhereagents’randomwalksdependonboth
Penn et al., 1998; Peponis et al., 1997; Hillier et al., 1993). Such visualparameters(i.e.,angleandfieldofview)andthemacroscopic
models have mainly been developed within the field of urban configurational properties of the urban layout (Turner and Penn,
morphology and Space Syntax (Stavroulaki, 2022; Sharmin and 2002;PennandTurner,2002;Hanna,2021).Asimilarlymotivated
Kamruzzaman, 2018). While route-choice models have high approachwaspresentedbyMaetal.(2023),whereanABMbasedon
accuracy, they are very data-demanding and rely on many an origin–destination matrix included the visit frequencies of
predictors that cannot be estimated in the design phase of urban attractions and added walkability affordances of land cover in the
development planning (e.g., specific attractions, sidewalk width, model parameters (i.e., angle and depth of vision), resulting in a
street lighting, and exact land-use mix), or they include simulated pedestrian path system emerging from the collective
FrontiersinBuiltEnvironment 02 frontiersin.org

Ullrichetal. 10.3389/fbuil.2024.1447377
interactionsbetweentheagentsandenvironmentinabottom–up ABM for micro-scale simulations of pedestrian movement so that
manner. While numerous hybrid models have been developed urban planners can leverageexistingdatain their planning process
over past decades, macro-scale flow patterns in most models without further real-world data. Through the hybrid workflow
emerge bottom–up from the micro-scale movement; to our presented here, the combined insights from both models can
knowledge, none of the existing models incorporate the inform planners about daily patterns of pedestrian flows,
prediction of pedestrian volume. Therefore, this study crowdedness, pedestrian conflicts(e.g.,violation of personal space),
proposes a workflow where the aggregated macro-scale and movement restrictions, aiding design evaluation without
pedestrian flow informs the micro-scale agents’ movement in a additionaldatacollection.
top–down manner, coupling a statistically based NM with a Finally,thereliabilityoftheproposedworkflowisevaluatedin
social-force ABM. This workflow aims to provide a this study by comparison with real-world data of pedestrian
comprehensive and self-contained tool that can be used in movementin apedestrian precinct via acase study.
urban design and planning to estimate pedestrian movement
flowsinthestreetsandpublicspacesofplannedareastoassistin
2 Materials and methods
scenario analysis and support decision-making.
Human behaviour is very complex, and factors that influence it
includeethnicorigin,age,events,socialrelations,fitness,andweather To exemplify the proposed workflow, two specific
(Dridi, 2015; Kaup et al., 2008; Hansen, 2018). Thorough model implementations of the NM and ABM are applied; these are
validation is thus not straightforward. For agent-based pedestrian variations of established models known from literature, the
simulations, only a few attempts have been made to develop modelling details of which are described in Berghauser Pont
procedures on sensitivity analyses, calibration, validation, and et al. (2023). In the following section, we summarise the models
comparison to real-world data, such as Davidich and Köster (2012), andemphasisehowtheyareconnectedtoenableaseamlessstudyof
Zhou et al. (2015), and Sparnaaij et al. (2019). The reasons for the pedestrian movement ondifferent scales.
relativelysmallnumberofstudiespresentingcomparisonstoreal-world Thereafter, the material for a case study of a real-world
dataaremainlyattributedtotheneedformoredataandthecomplexity pedestrian precinct is presented, followed by the specific model
ofpedestrianmovementitself.However,severalstudiesaimtoestablish setup for the hybrid workflow for the simulation of pedestrian
an awareness of the importance of these steps, such as Duives et al. movementin thisprecinct.
(2013),whoderiveastrategytoassessthemodel’scapability.Asthe
modelsgenerallycannotcapture all the different behaviours with
onesetofparameters,calibrationcanbeperformedwithasingle 2.1 Numerical method
or several test cases relating to the scenario to be investigated.
Examples are by performing manual calibration (Porter et al., 2.1.1 Network model
2018;Rudloffetal.,2013)orutilisingageneticalgorithmanda TheNMusedinthehybridmodelpresentedinthispaperwas
threshold accepting algorithm (Voloshin et al., 2015; Davidich developedduringtheCrowdMovementresearchprojectandisfully
and Köster, 2012). Recently, a multi-objective calibration was presented inBerghauser Pontet al.(2023).
suggested by Campanella et al. (2011) and applied by Sparnaaij It is based on a machine learning model in Python1 using least
et al. (2019) and Liberto et al. (2020). The studies cited in this absolute shrinkage and selection operator (LASSO)2 regression that
paragraph mostly focus on crowd and emergency evacuations, predictspedestrianflows(i.e.,numbersofpedestriansinaday)onthe
and comparisons of the models were done with experimental streetsofurbanareas,bothexistingandplanned.LASSOwasselected
settings.Inthepresentstudy,however,weapplythesametypeof becauseitisaregressionanalysismethodthatperformsbothvariable
ABM as discussed in the literature above to daily movement in selectionandregularisationinordertoenhancethepredictionaccuracy
larger open spaces. Before doing so, the ABM applied in this andinterpretabilityoftheresultingstatisticalmodel(Stavroulakietal.,
study has been validated and calibrated as per Berghauser Pont 2024).Comparedtoothermethods(e.g.,ridgeregression,elasticnet,
et al. (2023). andstepwiseregression),LASSOistypicallypreferredwhentheaimis,
ABMstypicallyrelyonreal-worldstatisticaldatafortheinitial
agentdistributionandtheirdestinations;thisisnotavailablewhen
designing newareas. Theselimitationshinder ABM’susability for
urban design and planning practice. In such cases, the necessary
1 Code available on GitHub: https://github.com/SMoG-Chalmers/
inputtoABMcouldberetrievedfromamacroscopicNM,resulting
crowd-movement
in ahybrid model.
The objective of this study is to use an NM and an ABM to 2 LASSOisaregularisedregressionmethodthatconstrainsthesumofthe
provide a hybrid workflow (Figure 1) for predicting pedestrian absolutevaluesofthemodelcoefficients(i.e.,penalisationofcoefficients).
movement seamlessly on large and small scales, specifically for This results in a sparse model where some coefficients are exactly 0,
urban designers and planners. This workflow is only based on indicatingthattheydonotcontributetopredictingtheresponsevariable,
spatial parameters that can be defined in the early design phases, avoiding overfitting and handling redundant information and
suchasbuildinggeometries,streetnetworks,andmetadatalikeretail multicollinearity. Sowhilemany coefficients were initially testedinthe
andtransitlocations.Inourproposedworkflow,thesedatafeedinto modelbuilding(BerghauserPontetal.,2023),thefinalpredictorswere
anNM,whichstatisticallypredictsmacro-scaleaggregatedpedestrian onlyfour.Forthecompletelistoftestedcoefficients,pleaserefertothe
flows.Theseflowpredictions,alongsidearchitecturaldata,initialisean
originalpublication,Stavroulakietal.(2024).
FrontiersinBuiltEnvironment 03 frontiersin.org

| Ullrichetal. |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- |
FIGURE1
ProposedworkflowbasedonahybridmodelconnectinganNMandanABM.
first,toarriveatasimple,parsimonious,andeasilyinterpretablemodel coefficient R2(cid:1)0.52)
|     |     |     |     |     | pedestrian variation | (i.e., | of  | determination |     |     |
| --- | --- | --- | --- | --- | -------------------- | ------ | --- | ------------- | --- | --- |
with a few sets of predictors, and second, to avoid overfitting to the couldbepredictedwiththemodelwhentestedinanentirelynew
city,whichissufficientlyaccuratetoguidetheearlystagesofurban
trainingdatasothatitwillbettergeneralisetonewunobserveddataof
newareasandscenarios(e.g.Zhouetal.(2024)),bothofwhichareaims design projects in new areas where training a new model with
oftheproposedmodel. empiricaldataisnotpossible.Themodelisparsimoniousandwas
AsdescribedinStavroulakietal.(2024),theNMwasfittedon
|     |     |     |     |     | hence considered | appropriate | for the | hybrid model, | aiming | to be |
| --- | --- | --- | --- | --- | ---------------- | ----------- | ------- | ------------- | ------ | ----- |
data collected from 121 street segments in six central easily applicablein urban design andplanning projects.
| neighbourhoods | in  | Stockholm, | Sweden, in October | 2017 | and |     |     |     |     |     |
| -------------- | --- | ---------- | ------------------ | ---- | --- | --- | --- | --- | --- | --- |
which were tested in Gothenburg, Sweden by predicting full-day 2.1.1.1 Measureequation
pedestrian counts in 75 street segments in the city centre. It was The LASSOregression model isstated inEquation 1.
| tested against | real-world | observations | collected | by capturing |     |     |     |     |     |     |
| -------------- | ---------- | ------------ | --------- | ------------ | --- | --- | --- | --- | --- | --- |
anonymised wi-fi signals from mobile phones in October 2018 by ln(cid:1)FullDayCount(cid:3)(cid:1)β +β “Plot500”
0 1
| traffic                     |          | office      |               |              |     | +β “LMarkets500”+β |     | “SegLength”        |                 | (1) |
| --------------------------- | -------- | ----------- | ------------- | ------------ | --- | ------------------ | --- | ------------------ | --------------- | --- |
| the                         | planning |             | of Gothenburg | municipality |     |                    |     |                    |                 |     |
| (Trafikkontoret,            |          |             |               |              |     | +β 2 “SpeedLim”+β  |     | ln(“Bet2000”)+ϵ, 3 |                 |     |
|                             | 2019).   | The results | showed that   | 52% of       | the |                    |     |                    |                 |     |
|                             |          |             |               |              |     | 4                  |     | 5                  |                 |     |
| FrontiersinBuiltEnvironment |          |             |               |              | 04  |                    |     |                    | frontiersin.org |     |

| Ullrichetal. |     |     |     |     |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- | --- |
with β (cid:1)4.712,β (cid:1)−0.002,β (cid:1)0.007,β (cid:1)−0.010,β (cid:1)0.026, pedestrian is modelled as an agent; the ABM thus resolves the
|     | 0   |     | 1   | 2   | 3   |     | 4   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
β (cid:1)0.108.
|     |     |     |     |     |     |     |     | micro-scale |     | movementofthe | individual | pedestrians. |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ------------- | ---------- | ------------ | --- | --- | --- |
5
All the spatial predictors can be easily calculated in the early The ABM has been implemented as an extension to the particle
stages of an urban design project, making it directly applicable to solverDemify®(Quistetal.,2021)toefficientlyhandletheagentsand
practitioners. Below isthe detailedexplanation ofeachpredictor. their interaction partners. Pedestrians are represented by a particle
The angular betweenness centrality Bet2000 is a street network modelconsistingofthreespheres:body,head,andnose,wherethelatter
centralitymeasureintroducedinSpaceSyntax(HillierandIida,2005) indicates their orientation. The simulations require an
andtailoredtotheparticularitiesofpedestrianmovement,suchasusing origin–destination matrix (ODM) as input for a specified time
angulardistancetocalculatetheshortestpathbetweenstreetsegments interval; it indicates the distribution of pedestrians that move from
which correlates well to how pedestrians navigate and choose their onesectionofthedomaintoanother.Fortheinteractionwiththethree-
paths, and using street-based representations of the network for dimensional environment, geometries in the form of triangulated
calculation (e.g., Stavroulaki et al., 2017; Stavroulaki, 2022). meshesarerequiredtorepresentthebuildingsandground.
Bet2000 is angular betweenness calculated in a radius of 2000 m to Theimplementationofthemodelallowsforanextensionwith
indicatelocalstreetcentrality.Highangularbetweennesscentralityatthe more complex behavioural rules and tactical planning when, for
localscalemeansthatastreetmediatestheshortestpathsconnectingall example, empirical rules arepresent.
possibleoriginsanddestinationswithinthelocalcontextofeachstreet.
|     |             |     |            |             |            |     |          | 2.1.2.1 | Governing | equations |     |     |     |     |     |
| --- | ----------- | --- | ---------- | ----------- | ---------- | --- | -------- | ------- | --------- | --------- | --- | --- | --- | --- | --- |
|     | The formula |     | of angular | betweenness | centrality | is  | given in |         |           |           |     |     |     |     |     |
Equation 2as follows: Asocialforce(Equation4)isimplementedaccordingtoHelbing
|     |     |     |     |     |     |     |     | etal.(2000)toactbetweenthecentresoftwopedestrians.Letr |     |     |     |     |     | ijbethe |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------------------------------ | --- | --- | --- | --- | --- | ------- | --- |
σ (x)
|     |     |     |     |                 | s t |     |     | sumofthebodyradiigivenforagentiandagentjandletd |     |     |     |     |     |     |       |
| --- | --- | --- | --- | --------------- | --- | --- | --- | ----------------------------------------------- | --- | --- | --- | --- | --- | --- | ----- |
|     |     |     | B   | (cid:1) (cid:4) | ,   |     | (2) |                                                 |     |     |     |     |     | ij  | bethe |
|     |     |     | (x) |                 | σ   |     |     |                                                 |     |     |     |     |     |     |       |
s≠x≠t st distancebetweentheircentres.Then,thesocialforceisdefinedas
wheresandtareallnodes(i.e.,streetsegments)inthenetwork F (cid:1)k exp(cid:5)(cid:5)r −d (cid:6)(cid:7)k (cid:6), (4)
|                  |     |     |                                     |     |     |     |     |     |     | PSY | i   | ij  |     |     |     |
| ---------------- | --- | --- | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|                  |     |     |                                     |     |     |     |     |     |     |     | 1   |     | 2   |     |     |
| differentfromx,σ |     |     | isthenumberofshortestpathsfromstot, |     |     |     |     |     |     |     |     |     |     |     |     |
st
| andσ | (x)is |     |          |          | fromsto |     | tthat | wherek | ,k  | are empirical | constants. |     |     |     |     |
| ---- | ----- | --- | -------- | -------- | ------- | --- | ----- | ------ | --- | ------------- | ---------- | --- | --- | --- | --- |
|      | st    | the | numberof | shortest | paths   |     | pass  |        | 1   | 2             |            |     |     |     |     |
through x. Like the social force, a wall social force (Equation 5) between
The predictor LMarkets500 is the number of local markets (e.g., pedestrians and the building geometries is included for obstacle
|     |     |     |     |     |     |     |     | avoidance. |     | Let r be the | radius given | for pedestrian | i   | and d | the |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ------------ | ------------ | -------------- | --- | ----- | --- |
dailyservices,retail,cafes,andrestaurants)thatarereachedwithina i iW
|     |     |     |     |     |     |     |     |     |     | i   | W.  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
walkingdistanceof500m,andPlot500isthenumberofplotsthatare distance of pedestrian and wall Then, the wall social force is
definedas
| reached | within | the | same walking | distance | from each | street | segment. |     |     |     |     |     |     |     |     |
| ------- | ------ | --- | ------------ | -------- | --------- | ------ | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Both variables are based on the Place Syntax methodology that F (cid:1)k exp(cid:1)(r −d )(cid:8)k (cid:3), (5)
|          |     |               |          |     |                         |     |       |     |     | W   | W1 i | iW  | W2  |     |     |
| -------- | --- | ------------- | -------- | --- | ----------------------- | --- | ----- | --- | --- | --- | ---- | --- | --- | --- | --- |
| combines |     | accessibility | measures | to  | the pedestrian-oriented |     | Space |     |     |     |      |     |     |     |     |
k ,k
Syntax representations of the street network (Ståhle et al., 2005; where W1 W2 are empirical constants. The pedestrian can see
BerghauserPontetal.,2023). buildingsandobstaclesintheirfieldofview,whichisdeterminedby
|     |                                                      |     |     |     |     |     |     | araytracer.Theraytracerisbasedonn |     |     |                    | rayswithalengthofd |     |     |     |
| --- | ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --------------------------------- | --- | --- | ------------------ | ------------------ | --- | --- | --- |
|     | Tocalculatethenumberoflocalmarketsandplotswithin500m |     |     |     |     |     |     |                                   |     |     |                    | r                  |     |     | r   |
|     |                                                      |     |     |     |     |     |     |                                   |     |     | thefield ofviewofα |                    |     |     |     |
walking distance from each street segment, the equation used is which detectobstaclesin degrees.
statedin Equation3: Todrivethepedestrianstowardstheirassigneddestinationwiththeir
desiredspeed,amotiveforce(Equation6)asperLangstonetal.(2006)is
|     |     |     | AR (cid:1)(cid:4)(cid:1)f(a)ωD(o,a)(cid:3), |     |     |     | (3) |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
included,additionallyallowingpathplanningbyassigningseveralordered
0
|     |     |     | a∈A |     |     |     |     |              |     |                  |      |             |       |       | final |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | ---------------- | ---- | ----------- | ----- | ----- | ----- |
|     |     |     |     |     |     |     |     | destinations |     | to a pedestrian. | When | pedestrians | reach | their |       |
destination,theyareremovedfromthesimulation.LetV
where A is the set of reachable attractions (i.e., local markets, D denotethe
f(a) desiredandV itheactualvelocityofpedestriani,m ithemass,andτ ithe
| plots) | within | a   | given radius, |     | is the | attractions | value |     |     |     |     |     |     |     |     |
| ------ | ------ | --- | ------------- | --- | ------ | ----------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
characteristictimeofpedestriani;themotiveforceisthendefinedas
| associated |     | with attraction |     | a, or 1 | if no attraction | value | is used |     |     |     |     |     |     |     |     |
| ---------- | --- | --------------- | --- | ------- | ---------------- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
|            |     | D(o,a)          |     |         |                  |       | o       |     |     |     |     |     |     |     |     |
as in this case, is the shortest distance from origin to F (cid:1)m (V −V )(cid:8)τ i. (6)
|     |     |     |     |     |     |     |     |     |     | M   | i D | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
attractiona,andω(x)istheattenuationfunction(noattenuation
function is used in this case). Finally, a model to adapt pedestrian speed for tilting floors
Furthermore,SegLengthdenotesthestreetsegmentlength,and (Equation 7) is implemented as per Wang et al. (2013). Let the
SpeedLimthespeedlimitforthisstreet.Allthespatialpredictorscan horizontal velocity without the adaptation for tilting floors be v .
0
be easily calculated in the early stages of an urban design project, The adapted horizontalvelocity is thengivenby
making it directlyapplicable to practitioners. v (cid:1)v (1−ctan(θ)), (7)
h
Sincetheresponsevariableisstrictlypositiveanditsdistribution 0
|     |     |     |     |     |     |     |     |     | θ   |     | caconstant. |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- |
right skewed, a log transformation is applied to the predictor with theslopegradient and
| variables |     | before | fitting the | model. | In addition, | an  | inverse |     |     |     |     |     |     |     |     |
| --------- | --- | ------ | ----------- | ------ | ------------ | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
transform isperformed afterwards toavoid negative predictions. 2.1.2.2 Agent-based model parameters
ThepresentedABMhasbeenverifiedandvalidatedforoutdoor
2.1.2 Agent-based model scenarios;theinterestedreaderisreferredtoBerghauserPontetal.
AnABMbasedonthesocialforcemodelwasimplementedfor (2023). The parameter set deduced for outdoor environments is
this study to simulate micro-scale pedestrian movement. Each givenin Table1 and appliedin thisstudy.
| FrontiersinBuiltEnvironment |     |     |     |     |     |     |     | 05  |     |     |     |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |

| Ullrichetal. |     |     |     |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- |
TABLE1ChoiceofABMparametersforoutdoorenvironments. 2. Theorigin–destinationmatrixODMisassembledbasedonthe
NMpredictionswheretheentriesODM
ijgivethepercentage
| Parameter | Unit Value                                |     |     |     |     |     |             |                   |        |           |              |      |              |
| --------- | ----------------------------------------- | --- | --- | --- | --- | --- | ----------- | ----------------- | ------ | --------- | ------------ | ---- | ------------ |
|           |                                           |     |     |     |     |     | of the      | total pedestrians |        | in this   | domain       | with | origin i and |
| m         |                                           |     |     |     |     |     | destination | j, givenin        |        | Equation8 | as           |      |              |
| i         | kg Uniformlydistributedbetween63.0and77.0 |     |     |     |     |     |             |                   |        |           |              |      |              |
|           |                                           |     |     |     |     |     |             |                   | ⎧⎪⎪⎪⎪⎨ | 0         | ifi(cid:1)j, |      |              |
| r i       | m Uniformlydistributedbetween0.18and0.22  |     |     |     |     |     |             |                   |        |           |              |      |              |
w
|     |     |     |     |     |     |     |     | ODM | (cid:1) | ij  | ifi≠j, |     | (8) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | ------ | --- | --- |
(cid:3)V (cid:3) m/s Uniformlydistributedbetween1.0and2.0 ij ⎪⎪⎪⎪⎩
| D   |     |     |     |     |     |     |     |     |     | 1   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:4) S i
| c   |                  |     |     |     |     |     |            |          |               | 2        |           |     |             |
| --- | ---------------- | --- | --- | --- | --- | --- | ---------- | -------- | ------------- | -------- | --------- | --- | ----------- |
|     | - 1.6336         |     |     |     |     |     |            |          |               | i        |           |     |             |
| Δt  | s 10−4(timestep) |     |     |     |     |     | w          |          |               |          |           |     |             |
|     |                  |     |     |     |     |     | with       | ij being | the total     | weighted | number    | of  | pedestrians |
| τ   | - 0.1            |     |     |     |     |     | travelling | from     | ito j,givenin |          | Equation9 | as  |             |
k
| 1   | N 6 0   | 0.0 |     |     |     |     |     |     |     | 1 S j      |     |     |     |
| --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- |
|     |         |     |     |     |     |     |     |     | w   | (cid:1)    | S , |     | (9) |
|     |         |     |     |     |     |     |     |     | ij  | (cid:13) S | i   |     |     |
| k   | m 0 .3  |     |     |     |     |     |     |     |     | 2          | k   |     |     |
| 2   |         |     |     |     |     |     |     |     |     | k≠i        |     |     |     |
| k   | N 600.0 |     |     |     |     |     |     |     |     |            |     |     |     |
W1
wherethefactor1modelsthathalfofthepedestrianshavethe
| k   |     |     |     |     |     |     |     |     | 2   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
W2 m 0.053 line segment S as their origin and the other half as their
i
| n r | - 15    |     |     |     |     |     | destination. |             |             |         |              |             |              |
| --- | ------- | --- | --- | --- | --- | --- | ------------ | ----------- | ----------- | ------- | ------------ | ----------- | ------------ |
|     |         |     |     |     |     | 3.  | The ODM      | initialises |             | the ABM | simulations. |             | Intermediate |
| α   | deg 120 |     |     |     |     |     |              |             |             |         |              |             |              |
|     |         |     |     |     |     |     | targets      | are added   | to smoothly | guide   | the          | pedestrians | through      |
d
| r   | m 20 |     |     |     |     |     | thedomainbetweentheoriginanddestinationlinesegments, |                 |     |                |     |     |     |
| --- | ---- | --- | --- | --- | --- | --- | ---------------------------------------------------- | --------------- | --- | -------------- | --- | --- | --- |
|     |      |     |     |     |     |     | suchas                                               | at sharpcorners |     | or crosswalks. |     |     |     |
The parameters c and τ are universal and result from Adetailedexampleoftheconnectionbetweenthetwomodelsis
floor
calibrating the motive force and the tilting adaptation, givenin Section1 inthe supplement.
|               |                |          | Δt        |           |     |     | Notethatthisapproachsimplifiestheactualpedestrianmovement |     |     |     |     |     |     |
| ------------- | -------------- | -------- | --------- | --------- | --- | --- | --------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
| respectively. | The simulation | timestep | is chosen | to ensure | a   |     |                                                           |     |     |     |     |     |     |
stablesimulationresult.Themassm i,bodydiameter2r i,andthe sincedominantdirectionsonstreetsegmentscanexist—forexample,
(cid:3)V (cid:3)
desired velocity D are chosen to represent a general pedestrianswillonlymoveawayfromamallintheeveningatclosing
distribution of pedestrians, while the social and wall social timeandnonewillgotowardsit.TheNMpredictsthetotalpresenceof
force parameters are calibrated against measurements pedestrians in both directions, and to this day there has not been
(Berghauser Pont et al., 2019a) to model pedestrian movement generalisableempiricalevidencetosuggestmethodstoweighthetwo
in outdoor environments. The variation of the latter set of directionsdifferently.Case-specificcalibrationscouldbemade,butthe
specific
parameters enables studies of groups of pedestrians hybridmodelaimstoofferageneralisablemethodologythatdoesnot
(e.g., elderly people with a slower desired walking velocity) or requirethecollectionofreal-worlddata.Therefore,halfofthepredicted
certainscenarios(e.g.,varyingsocialforceparameterstoenforce pedestriansforalinesegmentareassumedtoenterthedomainfrom
a larger distance between pedestrians, as in pandemics). thatsegment,andtheotherhalfareassumedtoexitthroughthesame
|                  |            |     |           |        |     | segment. | Furthermore, |        | the segments | must | be       | chosen carefully | since  |
| ---------------- | ---------- | --- | --------- | ------ | --- | -------- | ------------ | ------ | ------------ | ---- | -------- | ---------------- | ------ |
| 2.1.3 Connection | of network |     | model and | agent- |     |          |              |        |              |      |          |                  |        |
|                  |            |     |           |        |     | paths    | in open      | spaces | or crossings | are  | modelled | as individual    | street |
based model segmentsintheNM,followingthestandardSpaceSyntaxmethodology
TheNMandABMareutilisedtogethertoachieveacomprehensive ofstreetnetworkmodelling.
| workflow |     |     | flow |     |     |     | workflow |     |     |     |     |     |     |
| -------- | --- | --- | ---- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
that gives information on the expected of pedestrians This allows urban planners to investigate different
and their resolved micro-scale movement for new district designs scenariosordesignsbasedontheinputsthatthemodelsreceive.As
(Figure 1). The NM predicts the full-day pedestrian counts on each illustrated in Figure 1, the NM receives information on spatial
streetsegment,whichcanbedirectlyusedbyurbanplannersfordesign parameters at the street level (street network centrality,
evaluation. However, this path is outside of the hybrid model accessibility to local markets and plots, speed limit, and segment
frameworkandisthusshowninpalecolours. length),andtheABMreceivesinputinformofbuildingandterrain
Since an ABM typically simulates pedestrian movement in a geometriesaswellasthespecifiedmodelparameterstocontrolthe
morelimitedtimeframe,acontext-specificfactormustfirstbeused
forceequations.Basedontheoutcomesofthehybridmodel,urban
|              |                     |     |             | specific |      | plannerscanthendecidewhethertheirdesignisofsufficientquality |     |     |     |     |     |     |     |
| ------------ | ------------------- | --- | ----------- | -------- | ---- | ------------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- |
| to calculate | the expected number | of  | pedestrians | in       | time |                                                              |     |     |     |     |     |     |     |
frames.Withthisfactor,thefull-daypedestriancountspredictedby considering pedestrian movement. If not, altered or new design
theNMareconvertedtotheaccumulatedflowsforthetimeframeto
|     |     |     |     |     |     | ideas | can be | evaluated | with | the hybrid | model, | which | allows the |
| --- | --- | --- | --- | --- | --- | ----- | ------ | --------- | ---- | ---------- | ------ | ----- | ---------- |
be considered. testingofdifferentdesignandplanningscenariosindifferentscales.
The connectionofthetwo models followsthree steps. Ifthereisachangeinthestreetnetwork,forinstance,byblocking
onestreetduetoconstruction,thentheNMwillchangetorepresent
1. TheNMpredictsthepedestriancountsforthelinesegmentsS iat thescenariowiththeremovedstreetandestimatetheeffectsofthis
contextualchangeintheinflowsandoutflowsofthedomain,which
thedomainboundary.Thesecountsareundirectedandrepresent
thetotalnumberofpedestrianspassinginbothdirectionsonthe will in turn affect the ABM. If, on the other hand, changes only
correspondinglinesegmentduringthechosentimeframe. appearonalocalscalenotaffectingthestreetnetwork,suchasnew
| FrontiersinBuiltEnvironment |     |     |     |     |     | 06  |     |     |     |     |     |     | frontiersin.org |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- |

| Ullrichetal. |     |     |                  |     |              |     | 10.3389/fbuil.2024.1447377 |     |     |
| ------------ | --- | --- | ---------------- | --- | ------------ | --- | -------------------------- | --- | --- |
|              |     |     | 2.2.1 Real-world |     | measurements |     |                            |     |     |
Measurementswereperformedwithgridsofsmartstationary
|     |     |     | sensors from   | Viscando      |     | AB3. These | sensors,      | based on | 3D vision    |
| --- | --- | --- | -------------- | ------------- | --- | ---------- | ------------- | -------- | ------------ |
|     |     |     | and artificial | intelligence, |     | detect,    | classify, and | track    | all types of |
roadusers20timespersecond.Trackdatafromseveralsensors
|     |     |     | are fused    | for large  | area           | measurements, | as                 | in this      | case. These  |
| --- | --- | --- | ------------ | ---------- | -------------- | ------------- | ------------------ | ------------ | ------------ |
|     |     |     | sensors      | process    | images         | in embedded   | computational      |              | units and    |
|     |     |     | permanently  | delete     | the            | images within | 20 mins            | of           | acquisition. |
|     |     |     | Only road    | user       | trajectories   | are           | stored. Therefore, |              | images are   |
|     |     |     | neither      | recorded   | nor            | transmitted,  | ensuring           | full         | GDPR         |
|     |     |     | compliance.  | These      | traffic        | measurement   | techniques         |              | with smart   |
|     |     |     | sensors      | provide    | individual,    | time-resolved |                    | trajectories | that are     |
|     |     |     | directly     | comparable | with           | simulation    | results            | from         | the ABM.     |
|     |     |     | Beyond       | that,      | post-processed | and           | integrated         | data         | of the       |
|     |     |     | measurements |            | also allow     | comparison    | with               | the          | simulation   |
|     |     |     | results of   | the NM.    |                |               |                    |              |              |
Theexperimentalrecordingsweretakenfrom26Juneto1July
2018.ThemeasurementsweremadefortheSwedishNationalRoad
F IG U R E 2
fi and TransportResearch Institute withintheEU’sCoExistproject.
Id e n ti cationofmaindirections:West,North,Crosswalk,Tram,
South,andMall.Visualisationofchoiceoforigin(red),destination(dark The goal was to obtain the basis for simulations of interactions
blue),andintermediatedestinationpoints(lightblue),underlaidwitha
betweenfutureautonomousvehiclesandpedestrians(Olstametal.,
sensorrecordingofthearea.Whitedomainsareobstacles
receivedfromthebuildinggeometry. 2020;Johansson etal., 2020).
|     |     |     | 2.2.2 Case-specific |                 |     | model       | setup   |     |           |
| --- | --- | --- | ------------------- | --------------- | --- | ----------- | ------- | --- | --------- |
|     |     |     | For                 | the comparison, |     | an ordinary | weekday | in  | the early |
publicartorseating,theABMenvironmentwillchangetorepresent afternoon—27 June 2018, 2:00–3:00 pm—was chosen. Note that
the new scenario to include the added obstacles to estimate the the recorded hourly number of pedestrians in the real-world
changeinthemovementpatterns.Inthiscase,theNMpartofthe measurements was approximately 3,000, while in the morning
hybridmodeldoesnotneedtochange.Thehybridmodelaimsto hours, approximately 1,000 were measured; a maximum was
enablethestudyofacertainstateratherthandynamicchangessince reached at 6:00 pm with approximately 5,000. The chosen period
theNMdoesnotpredictthepedestrianflowforspecificevents(e.g.a represents an average occupation, while more densely populated
football match) as the input data for the NM contain everyday scenarios couldalso bestudied using the evening hoursinstead.
pedestrianflow.Ifanurbanplannerisinterestedinaspecificstate,
the ABM and NM can be adapted as elaborated above. Dynamic 2.2.2.1 Network model
changescanbeprincipallyincludedintheABM—forexample,bya
FollowingtheoriginalNMmethodology(BerghauserPontetal.,
dynamic change of model parameters and boundary 2023;Stavroulakietal.,2024),thepredictorsforthecasestudywere
conditions—but are notconsidered in thepresent study. calculated using the place syntax tool for spatial analyses (PST)4.
Bet2000andSegLengthwerecalculatedforthenon-motorisedstreet
2.1.4 Real-world data collection for comparison network of Gothenburg (Stavroulaki et al., 2020), the predictor
| with the proposed | model |     |          |     |           |      |          |      | network5 |
| ----------------- | ----- | --- | -------- | --- | --------- | ---- | -------- | ---- | -------- |
|                   |       |     | SpeedLim | was | retrieved | from | the NVDB | road |          |
To evaluate the reliability of the proposed workflow, an (Nationell Vagdatabas, Sweden), and LMarkets500 and
assessment of the ability to predict and simulate the daily Plot500 were calculated for the non-motorised street network
movement of pedestrians is required. Thus, a comparison using two additional datasets: a point dataset of local market
between real-world measurements of pedestrian movement and uses6 (i.e., retail services, food, and drinks) and a polygonal
plots7
thehybrid model isperformed inthisstudy. dataset including the (i.e., properties). The NM predictions
| 2.2 Case study:     | real-world |     |     |     |     |     |     |     |     |
| ------------------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
| pedestrian precinct |            |     |     |     |     |     |     |     |     |
3 www.viscando.com
Toevaluatetheproposedworkflow,thecaseofapedestrianprecinct
4 PSTisanopen-sourcepluginforQGIS.Downloadfrom:https://www.
inthecentreoftheSwedishcityofGothenburgisconsidered,includinga smog.chalmers.se/projects/pst-plugin-for-qgis
tramstop,alargepedestriancrossing,asquare,andtheentrancetoa 5 https://lastkajen.trafikverket.se,dateofdownload2022–04–23.
pedestrianareabeingaspacesharedbycars,cyclists,andpedestrians,
although dominated by the latter (Figure 2). Note that the domain 6 CreatedbasedonOpenStreetMaps,PointsofInterest(POI)Codes:25XX:
retailandservices,23XX:foodanddrinks(https://download.geofabrik.de).
| sectionsinthisexamplehave | been chosensubjectivelyfromstudying |     |     |     |     |     |     |     |     |
| ------------------------- | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
real-world data as areas where pedestrians enter and leave the 7 Data retrieved from Spatial Morphology Group, SMoG, Chalmers
| simulationdomain.           |     |     | UniversityofTechnology.SeeBobkova(2019). |     |     |     |     |                 |     |
| --------------------------- | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --------------- | --- |
| FrontiersinBuiltEnvironment |     | 07  |                                          |     |     |     |     | frontiersin.org |     |

| Ullrichetal. |     |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- |
TABLE2NMpredictorsandresponsevariablespersegmentIDforthepedestrianprecinct.Basedonthefulldaypredictions,thepredictionsforthetime-
frame2:00–3:00p.m.areestimated.
| Segment | ID  |     |     | Predictorvariables |     |     |     | Response |     |     |
| ------- | --- | --- | --- | ------------------ | --- | --- | --- | -------- | --- | --- |
variable
Bet2000 Plot500 SegLength LMarkets500 SpeedLim Prediction Prediction
|        |     |              |     |     |        |     |     |     | FullDay | 14.00–15.00 |
| ------ | --- | ------------ | --- | --- | ------ | --- | --- | --- | ------- | ----------- |
| 171421 |     | 191,095.47   |     | 163 | 41.533 | 418 | 6   |     | 4,364   | 327.300     |
| 459503 |     | 61,854.44    |     | 159 | 37.274 | 413 | 50  |     | 12,836  | 927.700     |
| 625885 |     | 565,486.87   |     | 177 | 87.830 | 427 | 50  |     | 10,356  | 776.700     |
| 625886 |     | 565,823.25   |     | 174 | 37.567 | 428 | 5   |     | 5,372   | 402.900     |
| 625887 |     | 27,112.63    |     | 167 | 42.523 | 425 | 50  |     | 13,101  | 982.575     |
| 625888 |     | 35,831.94    |     | 176 | 26.719 | 440 | 50  |     | 16,400  | 1,230.000   |
| 549663 |     | 36,565.56    |     | 172 | 71.066 | 435 | 5   |     | 2,988   | 224.100     |
| 549664 |     | 1,164.56     |     | 174 | 23.329 | 439 | 5   |     | 3,440   | 258.000     |
| 625665 |     | 12,042.13    |     | 166 | 49.792 | 420 | 50  |     | 9,804   | 735.300     |
| 587008 |     | 35,032.25    |     | 173 | 35.112 | 440 | 5   |     | 4,446   | 333.450     |
| 625911 |     | 1,548,162.50 |     | 178 | 16.244 | 447 | 50  |     | 27,678  | 2,075.850   |
| 625910 |     | 1,545,686.75 |     | 177 | 74.010 | 451 | 50  |     | 15,775  | 1,183.125   |
| 591845 |     | 1,609,524.87 |     | 176 | 72.380 | 421 | 50  |     | 13,049  | 978.675     |
| 587009 |     | 199,253.90   |     | 172 | 60.320 | 431 | 50  |     | 12,741  | 955.575     |
3 Results
withvaluesforeachpredictorvariableandresponsevariableforeach
| streetsegment |     | arelisted in | Table2. |     |     |     |     |     |     |     |
| ------------- | --- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |
Based on this configuration, the NM predicted full-day Thehybridmodelwasappliedforthesimulationofthecase
flows
pedestrian for each street segment, IDs of which are shown of a pedestrian precinct (Section 2.2), and the results are
inFigure3A.Afactorof0.075wasthenusedtoobtainthehourly presented in this section together with a comparison to the
countforthetimeinterval2:00–3:00pmtoconvertthedataintoan
|                                                      |     |     |     |     |     | real-world        | data (RWD) | available | for the pedestrian | movement |
| ---------------------------------------------------- | --- | --- | --- | --- | --- | ----------------- | ---------- | --------- | ------------------ | -------- |
| ODMfortheABM.Theretrievedhourlypredictionsareshownin |     |     |     |     |     | in this precinct. |            |           |                    |          |
Figure3B.Thefactorwasbasedonaconsistenttrendinreal-world FromtheNM,accumulatedpedestrianflowscanbederivedat
(Trafikkontoret,
observations in central Gothenburg 2019). the chosen locations, and their agreement to the RWD is pre-
Measured on 75 street segments, the fraction “count evaluated in Section 3.1 to assess the quality of the input
| 2.00–3.00 |              | count” |     |          |           |                   |     |     |     |     |
| --------- | ------------ | ------ | --- | -------- | --------- | ----------------- | --- | --- | --- | --- |
|           | pm/total-day |        | had | a median | of 0.0751 | and a to the ABM. |     |     |     |     |
mean of0.0757. Notethat,asreportedintheoriginalstudies(BerghauserPont
|     |     |     |     |     |     | et al., 2023; | Stavroulaki | et al., | 2024), the NM has | a general model |
| --- | --- | --- | --- | --- | --- | ------------- | ----------- | ------- | ----------------- | --------------- |
performanceofR2(cid:1)0.52.Section2.2.1reportsthespecificprecinct
| 2.2.2.2Agent-based |     | model |     |     |     |     |     |     |     |     |
| ------------------ | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
FortheABM,informationaboutthebuiltenvironment(building andtimeframebycomparingtheNMpredictionstotheavailable
footprints, LiDaR point clouds of the terrain) was provided by the RWDinthisstudy.Sincethepurposeofthisstudywastoevaluate
SwedishNationalLandSurvey(Lantmäteriet).Therawdatawerethen the hybrid simulation, the comparison of the NM results to the
processedbytheDTCCBuilder(Loggetal.,2022;NaserentinandLogg, RWDwas keptbrief.
2022)togeneratebuildingandterraintrianglemesheswithoutdetailed Finally,inSection3.2,theresultsfromthehybridsimulationare
information about entrances, building types, or roads. Small objects presented and comparedto theavailable RWD.
| such | as benches | or greenery | were | not included | and must | be  |     |     |     |     |
| ---- | ---------- | ----------- | ---- | ------------ | -------- | --- | --- | --- | --- | --- |
modelledmanually.
Sixmaindirectionsofmovementwereidentifiedinthisprecinct, 3.1 Comparison of pedestrian counts
whichdefinetheoriginanddestinationareas(Figure2).Toguide
pedestrians,intermediatedestinationsinthesenseofrouteplanning The ODM of the RWD (Table 3) shows that the number of
areincluded (lightblue inFigure 2). pedestrians who move from and towards an area are similar,
justifies
The ABM simulation was performed over a 15-min interval, which the assumption of splitting the accumulated
scaled to the complete hour, since the statistical variation in the pedestrian flow in half for each direction for the input into
simulation issmall. the ABM (see the hybrid model description in Section 2.1.3).
| FrontiersinBuiltEnvironment |     |     |     |     |     | 08  |     |     |     | frontiersin.org |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- |

| Ullrichetal. |     |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- |
FIGURE3
DetailsoftheNMpredictionforthepedestrianprecinctwithstreetsegmentIDsin(A)andthepredicteddistributionofthenumberofpedestrians
in(B).
TABLE3Distributionofpedestriansin%fromoriginstodestinationpointsderivedfromRWD.Theboldvaluesindicatetheaccumulatedcolumnand/orrow
values.
Total
|     | From \To | South | Mall | West |     | North |     | Crosswalk | Tram |     |
| --- | -------- | ----- | ---- | ---- | --- | ----- | --- | --------- | ---- | --- |
8.7
|     | South | 0.6 | 2.9 | 0.6 |     | 2.4 |     | 0.9 | 1.3 |      |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
|     | Mall  | 5.1 | 0.1 | 0.9 |     | 3.7 |     | 1.4 | 2.1 | 13.4 |
|     | West  | 1.1 | 1.2 | 0.4 |     | 3.1 |     | 3.0 | 2.2 | 11.0 |
17.1
|     | North     | 2.7  | 3.0  | 4.1  |     | 0.2  |     | 0.8  | 6.4  |      |
| --- | --------- | ---- | ---- | ---- | --- | ---- | --- | ---- | ---- | ---- |
|     | Crosswalk | 1.5  | 1.7  | 2.5  |     | 1.6  |     | 0.7  | 14.9 | 22.9 |
|     | Tram      | 1.4  | 1.6  | 2.2  |     | 8.4  |     | 13.1 | 0.2  | 26.8 |
|     | Total     | 12.4 | 10.5 | 10.7 |     | 19.4 |     | 19.9 | 27.1 | 100  |
TABLE4Origin–destinationmatrixofpedestriansin%derivedfromtheNMgivenasinputboundaryconditionstotheABM.Theboldvaluesindicatethe
accumulatedcolumnand/orrowvalues.
Total
|     | From \To | South | Mall | West |     | North |     | Crosswalk | Tram |     |
| --- | -------- | ----- | ---- | ---- | --- | ----- | --- | --------- | ---- | --- |
18.9
|     | South | 0   | 3.6 | 1.0 |     | 5.4 |     | 4.4 | 4.5 |      |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
|     | Mall  | 3.4 | 0   | 0.8 |     | 4.2 |     | 3.4 | 3.5 | 15.3 |
|     | West  | 0.9 | 0.7 | 0   |     | 1.1 |     | 0.9 | 0.9 | 4.4  |
23.2
|     | North     | 5.7  | 4.6  | 1.3 |     | 0    |     | 5.7  | 5.8  |      |
| --- | --------- | ---- | ---- | --- | --- | ---- | --- | ---- | ---- | ---- |
|     | Crosswalk | 4.4  | 3.6  | 1.0 |     | 5.4  |     | 0    | 4.5  | 18.9 |
|     | Tram      | 4.5  | 3.7  | 1.1 |     | 5.6  |     | 4.5  | 0    | 19.3 |
|     | Total     | 18.9 | 16.1 | 5.2 |     | 21.6 |     | 18.9 | 19.2 | 100  |
Similarly, the ODM derived from the NM predictions is whichvisualisestheshareofpedestrianshavingeachdirection
summarised in Table 4. The total number of pedestrians as either origin (orange) or destination (blue). The RWD bars
predicted in the NM is 2,543, while 3,130 were measured for are given with a dashed contour line, and all bars are
thetimeframe2:00–3:00pm,resultinginreasonableagreement.
|     |     |     |     |     |     | transparent, | allowing | the overlap | to be seen | clearly. While |
| --- | --- | --- | --- | --- | --- | ------------ | -------- | ----------- | ---------- | -------------- |
Tofacilitateadirectcomparison,theODMpredictionsfrom the NM notably overpredicts the pedestrians at “South” and
the NM and the ODM from the RWD are given in Figure 4, underpredicts the pedestrians at “Tram”, the overall
| FrontiersinBuiltEnvironment |     |     |     |     | 09  |     |     |     |     | frontiersin.org |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- |

| Ullrichetal. |     |     |     |     |             |              |     |         |         | 10.3389/fbuil.2024.1447377 |              |     |
| ------------ | --- | --- | --- | --- | ----------- | ------------ | --- | ------- | ------- | -------------------------- | ------------ | --- |
|              |     |     |     |     | and towards | “Crosswalk”. |     | An      | overall | reasonable                 | agreement    |     |
|              |     |     |     |     | between the | simulation   |     | results | and the | RWD                        | is obtained. |     |
TheABMnowenablesanalysisofthelocalpedestrianflowand
|     |     |     |     |     | the identification |               | of pedestrian |                | conflicts,  | such      | as violations   | of        |
| --- | --- | --- | --- | --- | ------------------ | ------------- | ------------- | -------------- | ----------- | --------- | --------------- | --------- |
|     |     |     |     |     | personal           | space         | or the        | inability      | to          | move      | at their        | desired   |
|     |     |     |     |     | speed. Here,       | we            | computed      | the            | distance    | between   | the pedestrians |           |
|     |     |     |     |     | as well as         | the deviation |               | from           | the desired | speed     | and             | the mean  |
|     |     |     |     |     | strength of        | this          | deviation.    | The            | former      | represent | a violation     | of        |
|     |     |     |     |     | space while        | the           | latter allow  | evaluation     |             | when      | pedestrians     | were      |
|     |     |     |     |     | forced to          | slow          | down          | or even        | accelerate  | to        | avoid           | physical  |
|     |     |     |     |     | collision.         | These         | quantities    | can            | be used     | to        | identify        | critical  |
|     |     |     |     |     | situations         | in highly     | crowded       | events         | or indicate |           | that the        | design of |
|     |     |     |     |     | places requires    | alteration    |               | to             | allow for   | a mostly  | undisturbed     |           |
|     |     |     |     |     | pedestrian         | flow.         | Figure        | 6A illustrates |             | the share | of pedestrians  |           |
|     |     |     |     |     | who have           | a distance    | to            | another        | pedestrian  | of        | less than       | 1.5 m     |
|     |     |     |     |     | (marked black)     | or            | even          | less than      | 1.0 m       | (marked   | red).           | It can be |
FIGURE4
Comparisonofthetotalshareofpedestrianswitheachsectionas seen that approximately 15% of all pedestrians frequently have a
origin(From)anddestination(To)pointfromtheNMpredictions distance of less than 1.5 m to another pedestrian, but only
toRWD. approximately 5% have a distance of less than 1.0 m. Note,
|     |     |     |     |     | however,    | that this | result | is not      | only | a result | of the  | urban     |
| --- | --- | --- | --- | --- | ----------- | --------- | ------ | ----------- | ---- | -------- | ------- | --------- |
|     |     |     |     |     | environment | in which  | the    | pedestrians | move | but      | is also | caused by |
“North”,
distribution is captured with most pedestrians at the parameter set for the social force. Modifying this enables the
“Crosswalk”, “Tram”, studyofveryspecificsituationswhichcannotbeeasilyrealisedwith
|     | and | and | fewer pedestrians | at  | the |     |     |     |     |     |     |     |
| --- | --- | --- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
remaining directions, with fewest at “West”. Note that it is measurement data in real-world situations, such as enforcing that
onlyat“West”thathalvingthenumberofpedestriansisnota
|     |     |     |     |     | pedestrians | keepagreater |     | distance | thanusual. |     |     |     |
| --- | --- | --- | --- | --- | ----------- | ------------ | --- | -------- | ---------- | --- | --- | --- |
suitableassumption,whichisvisiblebythedeviationoftheNM The pedestrians are modelled so that each has a desired
prediction from the RWD. Nevertheless, the NM predicts a velocity which they desire to maintain. Thus, analysing the
somewhat more even distribution than seen in the RWD. need to deviate from this desired velocity also sheds light on
Deviations are to be expected, given that the NM has a thepedestrianflow.Figure6Cshowstheshareofpedestrianswho
generalregressioncoefficientof0.52whenpredictingfull-day
|     |     |     |     |     | needed to | change | their | velocity | on  | the left, | and the | mean |
| --- | --- | --- | --- | --- | --------- | ------ | ----- | -------- | --- | --------- | ------- | ---- |
counts in central Gothenburg (as described in the respective deviation from the desired speed is visualised in Figure 6B. It
section). However, a reasonable quantitative and qualitative isapparentthat,mostofthetime,approximately10%–30%ofthe
agreement of the pedestrian distribution is obtained which pedestrianshavetoadapttheirvelocityduetootherpedestrians
justifiesthereliabilityoftheproposedmodellingprocedurefor or obstacles. The plot on the right shows that the deviations
mostlyslowdownto50–80%ofthedesiredspeedwhileinonlya
| the urban | planning | and design | of new urban districts. | Given |     |     |     |     |     |     |     |     |
| --------- | -------- | ---------- | ----------------------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
the small sample of the measurements, conducting more feweventsdosinglepedestriansalsoacceleratetoavoidphysical
rigorous statistical correlations for the specific case study is contact.Thiscombinedanalysisshowsthatarelevantshareofthe
not feasible. pedestrians are in some interaction with others but few really
BasedontheNMresultsfromTable4,theODMfortheABMis exhibit a violation of personal space, which most often occurs
case-specific
derivedas described inthe model setup. when they round a corner.
| 3.2 Comparison |     | of hybrid | model results |     | 4 Discussion |     |     |     |     |     |     |     |
| -------------- | --- | --------- | ------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
model’s
Comparing the hybrid simulation results with the ThisstudydescribesahybridmodelthatcouplesanNMandan
ABM—two
measurements is performed using heat maps and trajectory plots existing well-used methodologies of pedestrian
in Figures 5A, B. modelling operating separately in different scales—to provide a
|     |     |     |     |     | workflow |     |     |     |     |     | specifically |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | ------------ | --- |
In the trajectory plot and heat map, real-world pedestrians holistic for predicting pedestrian movement
havemorechaoticbehaviourthanmodelledinsimulationsowing forurbandesignersandplannersbasedonspatialparametersthat
to the force-driven nature of the ABM, causing pedestrians to canbedefinedintheearlydesignphases.Thecomparisonwithreal-
take direct routes when possible. Nevertheless, important worlddatainapedestrianprecinctinthecitycentreofGothenburg,
characteristics are preserved, such as a wide sidewalk area Sweden,hasshownreasonableagreement,supportingthereliability
“Crosswalk”
occupied by pedestrians near and towards oftheproposed hybrid model.
“North”, sparse occupation on the central square, and a strong Currently, ABM has limited use in urban design and planning
concentrationof pedestriansinthe centralstreetof the domain practice since it relies on real-world data to define the number of
| FrontiersinBuiltEnvironment |     |     |     |     | 10  |     |     |     |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |

Ullrichetal. 10.3389/fbuil.2024.1447377
FIGURE5
Pedestriantrajectory(A)andheatmap(B)comparisonforsimulationresults(left)andmeasurements(right).(A)Pedestriantrajectorycomparison.(B)
Comparisonofheatmapsofpedestrianoccupancy.
pedestriansintheconsideredareaandtheirODM.Gatheringthesedatais simulation. In relation to the method proposed by Ma et al.
notfeasibleinplanned,yet-to-existareas.CouplingtheABMwithanNM (2023), where aggregate flow patterns emerge bottom-up from
solvesthisproblemandthusimprovestheusabilityofABMsforurban the agents’ movements (from micro to macro), our method
designersandplanners. builds in an opposite direction where the aggregate flow
Inrelationtopreviousapproachesofcombiningmacro-and patterns inform the micro-scale agent’s movement. This is in
micro-scale simulations, this study makes the following line with the purpose of the method, which is to inform
contributions. top–down urban design and planning in both scales and assist
Theproposedhybridapproachhasaffinitieswiththehybrid in design scenario analysis. The referenced hybrid models
modelspresentedbyHanna(2021)andTurnerandPenn(2002) (Turner and Penn, 2002; Hanna, 2021) are evaluated using
since it combines the space syntax measure of centrality statistical measures, similar to the calculation of the
(i.e., angular betweenness) as the main predictor of the NM coefficient of determination (R2) for the pure macro-scale
withthevisualparameters(i.e.,angleanddepthofvision)asthe model (i.e., NM). Since the suggested workflow includes a
main parameters of the ABM. However, our approach is a step flow of information from the NM to the ABM, the hybrid
forward because it includes more spatial predictors (e.g., model also inherits the coefficient of determination of the NM
accessibility to local markets and speed limit) for the macro- (i.e.0.52).Theproposedhybridmodelthusperformssimilarlyto
FrontiersinBuiltEnvironment 11 frontiersin.org

| Ullrichetal. |     |     |     | 10.3389/fbuil.2024.1447377 |     |
| ------------ | --- | --- | --- | -------------------------- | --- |
FIGURE6
Evaluationofspeeddeviationduringandshareofpedestrianswhoencounterconflictswithotherpedestrians.(A)Shareofpedestriansinclose
proximitytootherpedestrians.(B)Meandeviationfromthedesiredspeedofpedestriansincloseproximitytootherpedestrians.(C)Theshareof
pedestiansthatdeviatefromtheirdesiredspeed.
thehybridmodelsin8TurnerandPenn(2002)andHanna(2021) modelwhentheseparatemethodologiesoftheNMandABMare
refined
but with qualitative advantages that concern the applicability, improved. An example of a hybrid model with a ABM
flexibility, and increased potential use within urban design and includingthecuriosityofpedestriansisgiveninBerghauserPont
| planningpracticeindifferentscales.Ourapproachisacoupling | et al. (2023), | p. 23. |     |     |     |
| -------------------------------------------------------- | -------------- | ------ | --- | --- | --- |
of two separate models that follow well-established The proposed workflow enables a seamless study of
methodologies within the respective disciplines: rather than pedestrian movement by predicting aggregated pedestrian
flexibility flows
one new standalone model, we add and allow the on a large scale and individual pedestrian movement on
possibility of continuously adjusting and improving the hybrid asmallscale.TheNMforecastoftheaggregatedflowgivesafirst
|     | estimate    | of an average      | occupancy         | and can also      | provide   |
| --- | ----------- | ------------------ | ----------------- | ----------------- | --------- |
|     | information | about the          | average variation | during the        | day. This |
|     | enables     | the identification | of critical       | areas (e.g., with | a high    |
8 TurnerandPenn(2002)reportacoefficientofdeterminationR2(cid:1)0.53to
|     | pedestrian | density) that | can be analysed | in more detail | with |
| --- | ---------- | ------------- | --------------- | -------------- | ---- |
pedestrianflows(aggregatedforalldirections)onthestreetsoffivestudyareas theaccompaniedABMbasedontheaverageoccupationgivenby
in central London. The same model reaches R2(cid:1)0.58 when tested at a efficiency
|     | the NM, | thus enhancing | computational | by  | focusing |
| --- | ------- | -------------- | ------------- | --- | -------- |
smallerscaleataLondondepartmentstore.Hanna(2021)reportsamaximum detailed study only on areas of interest. The ABM individually
PearsoncorrelationofR(cid:1)0.74(approximatelyR2(cid:1)0.54).Notethattheiraim tracks pedestrians during the simulation, allowing for the
wastoprimarilymodelmovementonacity-widescale,andthemodelwas detailed and statistical analysis of instances such as potential
testedforthreeneighbourhoodsinLondon.Itwasnottestedformicro-scale collisions of pedestrians and the need to change direction or
simulationsofmovementtrajectoriesonamorelocalscale. deviate from their desired speed. Furthermore, micro-scale
| FrontiersinBuiltEnvironment | 12  |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --------------- | --- |

Ullrichetal. 10.3389/fbuil.2024.1447377
informationcanbeaccountedforintheABM,suchasbenches, Data availability statement
cycleracks,orstatuesthatpotentiallydivertpedestrianflow,or
theabilitytotraversesquares,asexemplifiedinthecasestudy. Network model
| As the ABM | presented | here | is granular, | it  | can be | refined with |     |     |     |
| ---------- | --------- | ---- | ------------ | --- | ------ | ------------ | --- | --- | --- |
“Non-motorised
moreavailableinformation,andbehaviouralrulesofthumbcan The network model was built using the
be implemented when applicable. Furthermore, the simulation streetnetworkofGothenburg”geodatawhichisavailableupon
is roughly real-time, which facilitates the integration of the request via the Swedish National Database9. The link to
simulation in a planning process. download the geodataset including documentation is https://
Moreover, the hybrid model allows various scenarios to be doi.org/10.5878/x49h-pv07.Thedatasetispublishedunderthe
tested,aselaboratedinSection2.1.3.Thesecanbechangeswithin Creative Commons license [CC BY-NC-SA 4.0]. For the full
the micro-scale domain (e.g., new benches), changes in the reference, see Stavroulaki et al. (2023).
|     |     |     |     | inflows | outflows |     |     |     |     |
| --- | --- | --- | --- | ------- | -------- | --- | --- | --- | --- |
macro-scale context that affect and to the Thesoftwareusedforspatialanalysisandforthecalculation
domain (e.g., street network and infrastructure), changes of of predictors Bet 2000, SegLength, LMarkets500, and
the agents’ behaviour to represent different groups of Plot500 for the case study was the open-source software PST
pedestrians (e.g., age, disability, and social distancing), or (Place Syntax Tool) available via GitHub10. PST is an open-
environmental changes (e.g., day, time, weather, and season). sourcepluginfortheopen-sourceGISsoftwareQGIS11.Forthe
Anexampleofamicro-scalescenarioisprovidedinSection2of calculations, PST version 3.2.4 and QGIS version
| the Supplement, | where | an  | additional | obstacle | was | introduced |     | 3.16 were used. |     |
| --------------- | ----- | --- | ---------- | -------- | --- | ---------- | --- | --------------- | --- |
that affects only the ABM simulation. This example illustrates The geodatasets used to calculate the predictors
how the hybrid model can be utilised to investigate LMarkets500 and Plot500, apart from the non-motorised street
various scenarios. network of Gothenburg mentioned previously (Stavroulaki et al.,
| Thus,      | the hybrid | model | can     | be applied | to  | understand    |     | 2020),were: |     |
| ---------- | ---------- | ----- | ------- | ---------- | --- | ------------- | --- | ----------- | --- |
| pedestrian | behaviour  | at    | various | times      | and | for different |     |             |     |
demographic groups, direct pedestrian flows, evaluate 1. Apointdatasetoflocalmarketuses(i.e.,retail,services,food,
traffic
bottleneck situations and safety, assess the dimension of and drinks) for the city of Gothenburg, made available upon
a public space, and evaluate the perception of a place. request by the Spatial Morphology Group12 at Chalmers
Additionally, visualising and demonstrating pedestrians University. The dataset was created by SMoG in 2017 using
moving in the considered area enhance the planning process the Open Street Maps dataset: Points of Interest (POI)
as well as comprehensive communication. (accessible viahttps://download.geofabrik.de) and selecting only
Whiletheseadvantagesjustifytheapplicationofsuchtoolsin thefeatureswithCodes25XX(retailandservices)and23XX(food
| the planning | process, |     | some | drawbacks | of  | the current |     | anddrinks). |     |
| ------------ | -------- | --- | ---- | --------- | --- | ----------- | --- | ----------- | --- |
implementation, hybrid models in general, and potential 2. A polygonal dataset including the plots (i.e., properties),
improvements need to be noted. The NM and the ABM have also made available upon request by the Spatial
individualshortcomingsandmodel-specific assumptions which Morphology Group (SMoG). The dataset was created by
official
canbeimprovedseparately.Thisis,however,notthetopicofthis Bobkova (2019) based on the property geodataset
discussion since we focus on the proposed workflow of includedin“Översiktskartan”(i.e.,generalmap)accessible
combining these two models, whereas the individual models via the Swedish Land Survey Authority.13 The dataset
can be substituted by other or improved implementations of cannot be published since this is not permitted by
similar types of models. Lantmateriet’s terms of use (https://www.lantmateriet.se/
Only scenarios corresponding to the input data used for vartsamordningsansvar). For more information about the
training the NM (which corresponds to everyday scenarios) processing of the property dataset, please see
can be analysed with the proposed hybrid model. Moreover, Bobkova (2019).
official
| different | sorts of | input data | are | required: | large-scale |     |     |     |     |
| --------- | -------- | ---------- | --- | --------- | ----------- | --- | --- | --- | --- |
network data of the pedestrian infrastructure for the NM and Finally,thepredictor“SpeedLimit”wasretrieveddirectlyfrom
resolvedgeometrydatafortheABM,whichmustbeconsistent. the NVDB road network dataset (Nationell Vägdatabas, Sweden)
accessibleviahttps://lastkajen.trafikverket.se[PublicDomainCC0].
Moreover,toconnectthetwomodels,wederivethedistribution
of the ODM based on half of the accumulated flow. This The datasetwas downloaded on 23-04-2022.
| assumption          | has been   | shown     | to be           | suitable | for the   | studied    | area |     |     |
| ------------------- | ---------- | --------- | --------------- | -------- | --------- | ---------- | ---- | --- | --- |
| (Section            | 3.1). More | studies   | in setups       | with     | different | complexity |      |     |     |
| and characteristics |            | supported | by measurements |          | are       | required   | to   |     |     |
refine
| this     | approach. |        |           |          |     |             |     |                         |     |
| -------- | --------- | ------ | --------- | -------- | --- | ----------- | --- | ----------------------- | --- |
| Finally, | in this   | study, | the focus | has been | on  | how the ABM |     | 9 SND,https://snd.gu.se |     |
obtains input from an NM. However, further research could 10 https://github.com/SMoG-Chalmers/PST or https://www.smog.
| explorethebenefitsofatwo-waycouplingbetweenanABMand |         |             |     |                 |     |            |     | chalmers.se/pst |     |
| --------------------------------------------------- | ------- | ----------- | --- | --------------- | --- | ---------- | --- | --------------- | --- |
| an NM                                               | and how | the results | of  | the microscopic |     | simulation |     |                 |     |
11 https://qgis.org
| improve | the macroscopic |     | modelling |     | regarding | spatial |     |     |     |
| ------- | --------------- | --- | --------- | --- | --------- | ------- | --- | --- | --- |
representations, spatial measures, and predictors on a 12 SMoG,https://www.smog.chalmers.se
| large scale.                |     |     |     |     |     |     |     | 13 Lantmateriet,https://zeus.slu.se/get/ |                 |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | ---------------------------------------- | --------------- |
| FrontiersinBuiltEnvironment |     |     |     |     |     |     | 13  |                                          | frontiersin.org |

| Ullrichetal. |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- |
The Python code of the machine learning model that was withintheEU’sCoExistproject.Thegoalwastoobtainabasisfor
usedforthemacro-simulationofthefull-daypedestriancounts simulationsofinteractionsbetweenfutureautonomousvehiclesand
ispublishedatGitHubbytheSpatialMorphologyGroup(SMoG)14. pedestrians (Olstam etal.,2020;Johansson etal., 2020).
There,thetworeal-worlddatasetsonpedestriancountsusedtofitand
evaluatethemacro-simulationmodelarereferenced.Thevalidating
|               |           |               |                |             | Author   | contributions |     |     |     |
| ------------- | --------- | ------------- | -------------- | ----------- | -------- | ------------- | --- | --- | --- |
| data were     | collected | in Gothenburg | in 2018by      | the Traffic | Planning |               |     |     |     |
| Office        |           |               | Trafikkontoret |             |          |               |     |     |     |
| in Gothenburg |           | municipality  |                | (2019) and  | were     |               |     |     |     |
processed by the SMoG. The training data were collected in AU: formal analysis, methodology, validation, visualization,
Stockholm in 2017 by the SMoG in collaboration with the private writing–original draft, and writing–review and editing. FH:
company Bumbee labs (https://bumbeelabs.com) (Stavroulaki and formal analysis, methodology, supervision, visualization,
BerghauserPont,2018). writing–original draft, writing–review and editing, and validation.
writing–original
The real-world data collected in Gothenburg were also IS: formal analysis, methodology, visualization,
provided to the authors by Gothenburg municipality and were draft, and writing–review and editing. AB: methodology,
further used to estimate the hourly count for the time slot 14: software, and writing–review and editing. KJ: software,
00–15:00usedinthecasestudy.Thedatasetcannotbepublished writing–review
|     |     |     |     |     | supervision, | and | and editing. | YT: data | curation, |
| --- | --- | --- | --- | --- | ------------ | --- | ------------ | -------- | --------- |
but can be requested from the Traffic Planning Office at formal analysis, and writing–review and editing. AG:
writing–review
Gothenburg municipality. conceptualization, investigation and and editing.
|                 |        |                     |                 |                  | JQ: supervision | and writing–review      | and editing.       | MBP:           | funding |
| --------------- | ------ | ------------------- | --------------- | ---------------- | --------------- | ----------------------- | ------------------ | -------------- | ------- |
|                 |        |                     |                 |                  | acquisition,    | project administration, | supervision,       | writing–review |         |
| Agent-based     |        | model               |                 |                  |                 | writing–original        |                    |                |         |
|                 |        |                     |                 |                  | and editing,    | and                     | draft. FE: funding | acquisition,   |         |
|                 |        |                     |                 |                  | supervision,    | and writing–review      | and editing.       |                |         |
| The agent-based |        | model               | was implemented | as a             | Python          |                         |                    |                |         |
| extension       | by the | Fraunhofer-Chalmers |                 | Centre15         | to the          |                         |                    |                |         |
| Demify® solver  | for    | the Discrete        | Element         | Method developed | by Funding      |                         |                    |                |         |
theFraunhofer-ChalmersCentreandIPSParticleTechnology16.
Both the extension and the code base for Demify® cannot be The authors declare that financial support was received for
publishedduetolicensingagreements.Micro-scaleinformation theresearch,authorship,and/orpublicationofthisarticle.This
about the built environment (building footprints, LiDaR point work is part of the Digital Twin Cities Centre supported by
cloudsoftheterrain)wasprovidedbytheSwedishNationalLand Sweden’s Innovation Agency Vinnova under Grant No.
| Survey,Lantmäteriet17.Therawdatawerethenprocessedbythe |       |          |                  |              | 2019-00041. |     |     |     |     |
| ------------------------------------------------------ | ----- | -------- | ---------------- | ------------ | ----------- | --- | --- | --- | --- |
| DTCC Builder                                           | to    | generate | two separate     | building and | terrain     |     |     |     |     |
| triangle meshes                                        | (Logg | et al.,  | 2022; Naserentin | and Logg     | 2022).      |     |     |     |     |
Conflict
of interest
| Making         | this dataset | publicly | available                         | is prohibited | by  |     |     |     |     |
| -------------- | ------------ | -------- | --------------------------------- | ------------- | --- | --- | --- | --- | --- |
| Lantmäteriet’s | terms        | of       | use (https://www.lantmateriet.se/ |               |     |     |     |     |     |
vartsamordningsansvar). AB and KJ were employed by the company Industrial
PathSolutionsAB.YTwasemployedbythecompanyViscandoAB.
Theremainingauthorsdeclarethattheresearchwasconducted
| Real-world | measurement |     | data |     |                    |                   | financial           |               |      |
| ---------- | ----------- | --- | ---- | --- | ------------------ | ----------------- | ------------------- | ------------- | ---- |
|            |             |     |      |     | in the absence     | of any commercial | or                  | relationships | that |
|            |             |     |      |     | could be construed | asapotential      | conflictofinterest. |               |      |
The measurement data of the two real-world cases were MBP declares that they were an editorial board member of
retrieved and gathered by Viscando AB18.The datawere analysed Frontiers,atthetimeofsubmission.Thishadnoimpactonthepeer
and the origin–destination matrices were manually extracted and review process and thefinaldecision.
arestatedinthemanuscriptforthecasestudy.Thefiguresbasedon
themeasurementswerecreatedbyViscandoAB.Thedatacannotbe
Publisher’s
|              |        | confidentiality |            |                |      | note |     |     |     |
| ------------ | ------ | --------------- | ---------- | -------------- | ---- | ---- | --- | --- | --- |
| published    | due to | a               | agreement. | In particular, | the  |      |     |     |     |
| measurements | for    | the real-world  | pedestrian | precinct were  | made |      |     |     |     |
for the Swedish National Road and Transport Research Institute Allclaimsexpressedinthisarticlearesolelythoseoftheauthors
anddonotnecessarilyrepresentthoseoftheiraffiliatedorganizations,
orthoseofthepublisher,theeditors,andthereviewers.Anyproduct
thatmaybeevaluatedinthisarticle,orclaimthatmaybemadebyits
manufacturer,isnotguaranteedorendorsedbythepublisher.
14 https://github.com/SMoG-Chalmers/crowd-movement
|     |     |     |     |     | Supplementary | material |     |     |     |
| --- | --- | --- | --- | --- | ------------- | -------- | --- | --- | --- |
15 https://www.fcc.chalmers.se/
16 https://industrialpathsolutions.com/
TheSupplementaryMaterialforthisarticlecanbefoundonline
17 https://zeus.slu.se/get/ at: https://www.frontiersin.org/articles/10.3389/fbuil.2024.1447377/
| 18 http://www.viscando.com/ |     |     |     |     | full#supplementary-material |     |     |                 |     |
| --------------------------- | --- | --- | --- | --- | --------------------------- | --- | --- | --------------- | --- |
| FrontiersinBuiltEnvironment |     |     |     |     | 14                          |     |     | frontiersin.org |     |

| Ullrichetal. |     |     |     |     |     |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- |
References
Basu,R.,andSevtsuk,A.(2022).Howdostreetattributesaffectwillingness-to-walk? organisedmacroscopicphenomena.Phys.AStat.Mech.itsAppl.416,684–694.doi:10.
| city-widepedestrianroutechoiceanalysisusingbigdatafrombostonandsanfrancisco. |     |     |     |     |     |     |     | 1016/j.physa.2014.07.050 |     |     |     |     |     |     |     |
| ---------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | --- | --- |
Transp.Res.partApolicyPract.163,1–19.doi:10.1016/j.tra.2022.06.007
Johansson,F.,Pereira,I.,Olstam,J.,Bernhardsson,V.,andIvari,M.(2020).“CoEXist
Berghauser Pont, M., Haupt, P., Berg, P., Alstäde, V., and Heyman, A. (2021). UseCase1–sharedspace:technicalreportontheapplicationofAV-readymodelling
Systematicreviewandcomparisonofdensificationeffectsandplanningmotivations. tools,”inTech.rep.(CoEXist).
Build.Cities2,378–401.doi:10.5334/bc.125
Kaup,D.,Clarke,T.L.,Oleson,R.,Malone,L.,andJentsch,F.G.(2008).Introducing
“What
Berghauser Pont, M., and Marcus, L. (2015). can typology explain that age-basedparametersintosimulationsofcrowddymanics,in2008wintersimulation
configuration cannot,” in Proceedings of the SSS10 10th international space syntax conference(IEEE),895–902.doi:10.1109/WSC.2008.4736154
symposium(London,UK),13–17.
Kneidl,A.,Hartmann,D.,andBorrmann,A.(2013).Ahybridmulti-scaleapproach
BerghauserPont,M.,Stavroulaki,G.,Hunger,F.,Ullrich,A.,Gösta,A.,Marcus,L.H., forsimulationofpedestriandynamics.Transp.Res.partCEmerg.Technol.37,223–237.
et al. (2023). Crowd movement - DTCC milestone project. Gothenburg, Sweden: doi:10.1016/j.trc.2013.03.005
ChalmersUniversityofTechnology.doi:10.13140/RG.2.2.26267.23846
Lämmel,G.,Seyfried,A.,andSteffen,B.(2014).Large-scaleandmicroscopic:afast
BerghauserPont,M.,Stavroulaki,G.,andMarcus,L.(2019a).Developmentofurban simulationapproachforurbanareas.Annu.Meet.Prepr.14,3890.
| types based | on network | centrality, | built | density | and their | impact | on pedestrian |              |               |               |                     |               |              |                   |               |
| ----------- | ---------- | ----------- | ----- | ------- | --------- | ------ | ------------- | ------------ | ------------- | ------------- | ------------------- | ------------- | ------------ | ----------------- | ------------- |
|             |            |             |       |         |           |        |               | L an gs t on | , P . A . , M | as l in g , R | . , a n d A s m a r | , B . N . ( 2 | 0 0 6 ). C r | o w d d y n a m i | c s d iscrete |
movement. Environ. Plan. B Urban Anal. city Sci. 46, 1549–1564. doi:10.1177/ –
|     |     |     |     |     |     |     |     | ele m en t m u | lt i- c ir c le | m o d e l. S a | f . S c i.4 4 , 3 9 5 | 41 7 . d o | i: 1 0 .1 01 6 / | j. ss ci. 2 0 0 5 .1 1 | . 00 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --------------- | -------------- | --------------------- | ---------- | ---------------- | ---------------------- | ------ |
2399808319852632
Legeby,A.(2013).Patternsofco-presence:spatialconfigurationandsocialsegregation.
Bird,E.L.,Ige,J.,Pilkington,P.,Pinto,A.,Petrokofsky,C.,andBurgess-Allen,J.
(2018).Builtandnaturalenvironmentplanningprinciplesforpromotinghealth:an Stockholm,Sweden:KTHRoyalInstituteofTechnology.Ph.D.thesis(Accessedoctober
29,2021).
umbrellareview.BMCpublichealth18–1013.doi:10.1186/s12889-018-5870-2
B l u e , V ., E m b re c ht s , M ., a n d A dl e r, J . (1 9 9 7 ). “C e l lu l a r a u t om ata m o de l in g o f L e g e b y, A ., P o n t, M . B . , a n d M a r c us , L. ( 2 0 15 ) . S tr e e t i n t e ra c t io n a n d so c i a l
|                    |                |             |             |                  |                |             |              | inc l u s io n . | Su b u rb . | u rb an i t e s | S ub u r b s l ife | h i g h S | t r. , 2 3 9 – | 2 6 2 d o i . d oi | :1 0 .23 0 7 / j . |
| ------------------ | -------------- | ----------- | ----------- | ---------------- | -------------- | ----------- | ------------ | ---------------- | ----------- | --------------- | ------------------ | --------- | -------------- | ------------------ | ------------------ |
| pe d e s tr ia n m | o v em e n t s | ,” in 1 9 9 | 7 IE E E    | i n te rn a t io | na l c o n f e | re n c e on | sy ste m s , | m a n ,          |             |                 |                    |           |                |                    |                    |
|                    |                |             |             |                  |                |             | 2320–2323.   | ctt1g69z0m.19    |             |                 |                    |           |                |                    |                    |
| and cybernetics.   | computational  |             | cybernetics | and              | simulation     | (Ieee),     |              |                  |             |                 |                    |           |                |                    |                    |
doi:10.1109/ICSMC.1997.6352723 Liberto,C.,Nigro,M.,Carrese,S.,Mannini,L.,Valenti,G.,andZarelli,C.(2020).
Simulationframeworkforpedestriandynamics:modellingandcalibration.IETIntell.
Bobkova,E.(2019).Towardsatheoryofnaturaloccupation:developingtheoretical, Transp.Syst.14,1048–1057.ScientificSeminaroftheItalian-Association-of-Transport-
methodologicalandempiricalsupportfortherelationbetweenplotsystemsandurban
Academicians(SIDT),UnivSalerno,Fisciano,ITALY,SEP,2019.doi:10.1049/iet-its.
processes.Gothenburg,Sweden:ChalmersUniversityofTechnology.Phdthesis.
2019.0677
Bolin,D.,Verendel,V.,BerghauserPont,M.,Stavroulaki,I.,Ivarsson,O.,andHåkansson,
Litman,T.(2020).Evaluatingactivetransportbenefitsandcosts.guidetovaluing
E.(2021).Functionalanovamodellingofpedestriancountsonstreetsinthreeeuropeancities.
J.R.Stat.Soc.Ser.AStatisticsSoc.184,1176–1198.doi:10.1111/rssa.12646 walkingandcyclingimprovementsandencouragementprograms
|     |     |     |     |     |     |     |     | Logg, A., | Naserentin, | V., | Wästerberg, | D., Eleutheriou, |     | O., Olsson, | A., and |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----------- | --- | ----------- | ---------------- | --- | ----------- | ------- |
Bongiorno,C.,Zhou,Y.,Kryven,M.,Theurel,D.,Rizzo,A.,Santi,P.,etal.(2021).
Vector-basedpedestriannavigationincities.Nat.Comput.Sci.1,678–685.doi:10.1038/ Annlöv, A. (2022). DTCC builder. Data processing, modeling and simulation
forthedigitalTwincitiesplatform.Availableat:https://gitlab.com/dtcc-platform/
s43588-021-00130-y
dtcc-builder.
| C a m p an e l | la , M ., H oo | g e n do or | n , S ., a n | d D aa m e | n , W . ( 2 0 | 1 1 ) . “ A | m e th o d o lo | gy t o |     |     |     |     |     |     |     |
| -------------- | -------------- | ----------- | ------------ | ---------- | ------------- | ----------- | --------------- | ------ | --- | --- | --- | --- | --- | --- | --- |
Ma,L.,Brandt,S.A.,Seipel,S.,andMa,D.(2023).Simpleagents–complexemergent
| cal ib r at e p e | d e st ria n w | a lk e r m o | d el s u s in | g m u lti p | l e- ob je c t iv | e s , ” i n | Pe d e st r ia n | an d |     |     |     |     |     |     |     |
| ----------------- | -------------- | ------------ | ------------- | ----------- | ----------------- | ----------- | ---------------- | ---- | --- | --- | --- | --- | --- | --- | --- |
evacuationdynamics,755–759.doi:10.1007/978-1-4419-9725-8_69 p a t h sy s t e m s : ag e n t - b a se d m o d e l li n g o f p ed es t r ia n m o v e m e n t.Environ.Plan.BUrban
|     |     |     |     |     |     |     |     | A n a l. C i t y | S c i. 5 1 , 4 | 7 9 – 4 95 . d | o i: 1 0 . 11 7 7 /2 39 | 9 8 0 8 32 3 | 1 1 8 48 8 4 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------- | -------------- | -------------- | ----------------------- | ------------ | ------------ | --- | --- |
Crociani,L.,Lämmel,G.,andVizzari,G.(2016).“Multi-scalesimulationforcrowd
management:acasestudyinanurbanscenario,”inAutonomousagentsandmultiagent N a s er en t in , V . , a n d L o gg, A . ( 2 0 22 ). D ig it a l t w i n sf o r c ity s im u lat i o n: a ut o m a ti c,
|     |     |     |     |     |     |     |     | effi c ie n t, a n | d r o b u s t | m e sh ge | n er a t io n fo r la | r g e- s c a le | c it y m od | e lin g a n d s | im u l at io n . |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------ | ------------- | --------- | --------------------- | --------------- | ----------- | --------------- | ---------------- |
systems:AAMAS2016workshops,Singapore,may9-10,2016,revisedselectedpapers
(Springer),147–162.doi:10.1007/978-3-319-46882-2_9 ArXivPrepr.arXiv:2210,05250.doi:10.48550/arXiv.2210.05250
Netto,V.,Saboya,R.,Vargas,J.C.,Figueiredo,L.,Freitas,C.,andPinheiro,M.(2012).
Davidich,M.,andKöster,G.(2012).Towardsautomaticandrobustadjustmentof
|     |     |     |     |     |     |     |     | “The convergence |     | of patterns | in the city:(isolating) |     | the effects | of architectural |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ----------- | ----------------------- | --- | ----------- | ---------------- | --- |
h u m a n b e h a v io r a l p a ra m et e r s in a p e d e s t r ia n streammodeltomeasureddata.Saf.Sci. activity,”
5 0 , 1 2 53 – 1 2 6 0 . d o i :1 0 .1 01 6 / j. ss ci. 20 1 1 . 1 2 . 0 2 4 m or p h o lo g y o n movement and in Eighth international space syntax
|     |     |     |     |     |     |     |     | sym p o s iu m | , 1– 3 2. |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --------- | --- | --- | --- | --- | --- | --- |
Dhanani,A.,andVaughan,L.(2016).“Towardsawalkabilitymodelforstrategic
evaluationofpolicyactionandurbanactivetransportinterventions,”in48thmeetingof Olstam,J.,Johansson,F.,Liu,C.,andPereira,I.(2020).CoEXistDeliverable4.2:
technicalreportontheapplicationofav-readymodellingtools.Tech.Rep.CoEXist.
theuniversitiesTransportstudygroup(UTSG).
Özbil,A.,Peponis,J.,andStone,B.(2011).Understandingthelinkbetweenstreet
Dong,H.,Zhou,M.,Wang,Q.,Yang,X.,andWang,F.-Y.(2020).State-of-the-art
connectivity,landuseandpedestrianflows.UrbanDes.Int.16,125–141.doi:10.1057/
| pedestrian                              | and evacuation | dynamics. |     | IEEE Trans. | Intelligent | Transp. | Syst. | 21,            |                  |                |                   |              |                |                        |                 |
| --------------------------------------- | -------------- | --------- | --- | ----------- | ----------- | ------- | ----- | -------------- | ---------------- | -------------- | ----------------- | ------------ | -------------- | ---------------------- | --------------- |
| 1849–1866.doi:10.1109/TITS.2019.2915014 |                |           |     |             |             |         |       | udi.2011.2     |                  |                |                   |              |                |                        |                 |
|                                         |                |           |     |             |             |         |       | Ö z b il , A . | , Y e ş i l te p | e , D ., a n d | A r g ın , G . (2 | 01 5 ) . M o | d e li n g w a | l k a b i li ty :t h e | ef fe c t s o f |
Dridi,M.H.(2015).Listofparametersinfluencingthepedestrianmovementand fi
pedestriandatabase.Int.J.Soc.Sci.Stud.3.doi:10.11114/ijsss.v3i4.870 str ee t d e s ig n , s t r e e t- n e t wo r k c on g u ra t io n an d l a n d- u s e o n p e d e s t ri a n m o v em e n t . A Z
ITUJ.Fac.Archit.12,189–207.
D u iv es , D . C . , D a am en , W . , a n d H o o ge n d o o rn , S. P . ( 2 0 1 3 ). S ta t e -o f - th e- a r t c ro w d “P
mo t io n s im u l at i o n m od el s .T r a n s p. R e s. P a r t C E m er g . T e c h n ol . 3 7 , 1 9 3 –2 0 9 . d o i: 10 . Pa r is , S ., P ett ré , J . , a n d D o n i k ia n , S .( 2 00 7 ). ed e str ia n r ea c tiv e n av iga t io n f or cr o w d
|     |     |     |     |     |     |     |     | sim u la t io n : | a p r e d i | c t iv e a p p r | o a ch , ” i n C o | m pu te r G | r ap h ic s | F o ru m ( W i | le y O n li n e |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | ----------- | ---------------- | ------------------ | ----------- | ----------- | -------------- | --------------- |
1016/j.trc.2013.02.005 Library),26,665–674.doi:10.1111/j.1467-8659.2007.01090.x
| H a n n a , S . | (2 0 2 1) . R an | d o m w a | l ks in u r | b an g r a p h | s : a m i n im | a l m o d e | l o f m o v e | m e n t .   |                |                   |                    |              |                |                  |                    |
| --------------- | ---------------- | --------- | ----------- | -------------- | -------------- | ----------- | ------------- | ----------- | -------------- | ----------------- | ------------------ | ------------ | -------------- | ---------------- | ------------------ |
|                 |                  |           |             |                |                |             |               | P en n ,A . | , H i ll ie r, | B ., B a n i s te | r , D ., a n d X u | , J .(1 9 98 | ) . C o n fi g | u ra t io n al m | o d e ll i n g o f |
En vi r o n . P la n . B U r b an A n a l. C it y Sc i.4 8 , 1 69 7 – 1 7 1 1 . d oi :1 0 .1 1 77 /2 3 9 9 8 0 8 32 0 9 4 6 7 6 6 –
|                                                                     |     |     |     |     |     |     |     | ur ba n m o v | e m e n t n | et w o r k s . | E n v ir o n . P la n | . B P la n | . D e s . 2 5 | , 5 9 84 . do | i :1 0 . 1 0 68 / |
| ------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------- | ----------- | -------------- | --------------------- | ---------- | ------------- | ------------- | ----------------- |
| Hansen,A.(2018).Ascopingreviewfortheparametersofcrowdmovement.Lund, |     |     |     |     |     |     |     | b250059       |             |                |                       |            |               |               |                   |
Sweden:LUTVDG/TVBB.
|                                                                             |     |     |     |     |     |     |     | Penn,A.,andTurner, |     | A. (2002). | Spacesyntax | basedagent |     | simulation.Springer- |     |
| --------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------------ | --- | ---------- | ----------- | ---------- | --- | -------------------- | --- |
| Helbing,D.,Farkas,I.,andVicsek,T.(2000).Simulatingdynamicalfeaturesofescape |     |     |     |     |     |     |     | Verlag.            |     |            |             |            |     |                      |     |
panic.Nature407,487–490.doi:10.1038/35035023
Peponis,J.,Bafna,S.,andZhang,Z.(2008).Theconnectivityofstreets:reachand
Hillier,B.(1996).Spaceisthemachine:aconfigurationaltheoryofarchitecture(Space directionaldistance.Environ.Plan.BPlan.Des.35,881–901.doi:10.1068/b33088
Syntax)
Peponis,J.,Ross,C.,andRashid,M.(1997).Thestructureofurbanspace,movement
Hillier, B., and Iida, S. (2005). “Network and psychological effects in urban and co-presence: the case of atlanta. Geoforum 28, 341–358. doi:10.1016/s0016-
| movement,” | in International | conference |     | on spatial | information | theory | (Springer), | 7185(97)00016-x |     |     |     |     |     |     |     |
| ---------- | ---------------- | ---------- | --- | ---------- | ----------- | ------ | ----------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
475–490.doi:10.1007/11556114_30
Porter,E.,Hamdar,S.H.,andDaamen,W.(2018).Pedestriandynamicsattransit
Hillier,B.,Penn,A.,Hanson,J.,Grajewski,T.,andXu,J.(1993).Naturalmovement: stations:anintegratedpedestrianflowmodelingapproach.Transp.ATransp.Sci.14,
or,configurationandattractioninurbanpedestrianmovement.Environ.Plan.BPlan. 468–483.doi:10.1080/23249935.2017.1378280
Des.20,29–66.doi:10.1068/b200029
|     |     |     |     |     |     |     |     | Prato, C. | G. (2009). | Route | choice modeling: | past, | present | and future | research |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---------- | ----- | ---------------- | ----- | ------- | ---------- | -------- |
directions.J.choiceModel.2,65–100.doi:10.1016/s1755-5345(13)70005-8
Hoogendoorn,S.P.,andBovy,P.H.(2004).Pedestrianroute-choiceandactivity
schedulingtheoryandmodels.Transp.Res.PartBMethodol.38,169–190.doi:10.1016/
Quist,J.,Jareteg,K.,Bilock,A.,andPersson,A.(2021).“Investigationoftheeffectof
S0191-2615(03)00007-9 sizesegregationonrollercompactionofunboundmaterials,”inTech.rep.(Gothenburg:
Hoogendoorn,S.P.,vanWageningen-Kessels,F.L.,Daamen,W.,andDuives,D.C. Fraunhofer-ChalmersCentreforIndustrialMathematics,ComputationalEngineering
(2014).Continuummodellingofpedestrianflows:frommicroscopicprinciplestoself-
andDesign).
| FrontiersinBuiltEnvironment |     |     |     |     |     |     |     | 15  |     |     |     |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |

| Ullrichetal. |     |     |     |     |     |     |     | 10.3389/fbuil.2024.1447377 |     |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- | --- |
Roe,J.,Mondschein,A.,Neale,C.,Barnes,L.,Boukhechba,M.,andLopez,S. Stavroulaki,I.,Ivarsson,O.,andBerghauserPont,M.(2024).“Fromexplanationsto
predicitons.developingapredictivemodelofpedestrianflowsonexistingandplanned
(2020).Theurbanbuiltenvironment,walkingandmentalhealthoutcomesamong
olderadults:apilotstudy.Front.publichealth8,575946.doi:10.3389/fpubh.2020. streets,”inProceedingsofthe14thInternationalSpaceSyntaxSymposium,Nicosia,
| 575946 |     |     |     |     | Cyprus,June2024. |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- |
Rudloff,C.,Schönauer,R.,andFellendorf,M.(2013).Comparingcalibratedshared Stavroulaki,I.,Marcus,L.,Pont,M.B.,andNilsson,L.C.S.(2017).Representationsof
spacesimulationmodelwithreal-lifedata.Transp.Res.Rec.2390,44–52.doi:10.3141/ streetnetworksinspacesyntaxtowardsflexiblemapsandmultiplegraphs.11thInt.
SpaceSyntax.Symp.SSS2017,Lisbon,Port.3-7July20175,174.1–174.16.
2390-05
Sevtsuk, A., Basu, R., Li, X., and Kalvo, R. (2021). A big data approach to Stratford,E.,Waitt,G.,andHarada,T.(2020).Walkingcitystreets:spatialqualities,
spatialjustice,anddemocratisingimpulses.Trans.Inst.Br.Geogr.45,123–138.doi:10.
| understanding                                          | pedestrian route | choice preferences: | evidence from | san francisco. |                 |     |     |     |     |     |     |
| ------------------------------------------------------ | ---------------- | ------------------- | ------------- | -------------- | --------------- | --- | --- | --- | --- | --- | --- |
| TravelBehav.Soc.25,41–51.doi:10.1016/j.tbs.2021.05.010 |                  |                     |               |                | 1111/tran.12337 |     |     |     |     |     |     |
Sharmin, S., and Kamruzzaman, M. (2018). Meta-analysis of the relationships Tordeux,A.,Lämmel,G.,Hänseler,F.S.,andSteffen,B.(2018).Amesoscopicmodel
between space syntax measures and pedestrian movement. Transp. Rev. 38, forlarge-scalesimulationofpedestriandynamics.Transp.Res.partCEmerg.Technol.
524–550.doi:10.1080/01441647.2017.1365101 93,128–147.doi:10.1016/j.trc.2018.05.021
Song, X., Han, D., Sun, J., and Zhang, Z. (2018). A data-driven neural network Trafikkontoret, G. S. (2019). Wifi-mätningar av fotgängarflöden i göteborgs
approachtosimulatepedestrianmovement.Phys.AStat.Mech.itsAppl.509,827–844.
innerstad-slutrapport,diarienummer5799/18
doi:10.1016/j.physa.2018.06.045
Turner,A.,andPenn,A.(2002).Encodingnaturalmovementasanagent-based
Sparnaaij, M., Duives, D. C., Knoop, V. L., and Hoogendoorn, S. P. (2019). system:aninvestigationintohumanpedestrianbehaviourinthebuiltenvironment.
Multiobjective calibration framework for pedestrian simulation models: a study on Environ.Plan.BPlan.Des.29,473–490.doi:10.1068/b12850
theeffectofmovementbasecases,metrics,anddensitylevels.J.Adv.Transp.2019,
1–18.doi:10.1155/2019/5874085 Voloshin, D., Rybokonenko, D., and Karbovskii, V. (2015). Optimization-based
|     |     |     |     |     | calibration for | micro-level agent-basedsimulation |     | of pedestrian |     | behavior | in public |
| --- | --- | --- | --- | --- | --------------- | --------------------------------- | --- | ------------- | --- | -------- | --------- |
Ståhle, A., Marcus, L., and Karlström, A. (2005). “Place syntax: geographic spaces.ProcediaComput.Sci.66,372–381.doi:10.1016/j.procs.2015.11.043
| accessibility | with axial lines in | gis,” in Fifth international | space syntax | symposium |           |                    |            |               |            |     |            |
| ------------- | ------------------- | ---------------------------- | ------------ | --------- | --------- | ------------------ | ---------- | ------------- | ---------- | --- | ---------- |
|               |                     |                              |              |           | Wang, L., | Liu, M., and Meng, | B. (2013). | Incorporating | topography | in  | a cellular |
(Stockholm,Sweden:TechnePress),131–144.
automatamodeltosimulateresidentsevacuationinamountainareainChina.Phys.A
Stavroulaki, G. (2022). “Directions in space syntax. space syntax modelling of Stat.Mech.itsAppl.392,520–528.doi:10.1016/j.physa.2012.09.019
pedestrian flows for sustainable urban development, keynote,” in Proceedings 13th “Controlling
|     |     |     |     |     | Wang, S., | Gain, J. E., and | Nistchke, | G. S. (2015). |     |     | crowd |
| --- | --- | --- | --- | --- | --------- | ---------------- | --------- | ------------- | --- | --- | ----- |
spacesyntaxsymposium,2022(Bergen,Norway:Bergen). simulations using neuro-evolution,” in Proceedings of the 2015 Annual
Stavroulaki,G.,andBerghauserPont,M.(2018).“Methodologyandresultsofan Conference on Genetic and Evolutionary Computation (ACM), 3, 353–360.
internationalobservationalstudyonpedestrianmovementtrackinganonymisedwi-fi
doi:10.1145/2739480.2754715
signalsfrommobilephones,”inAESOPannualcongress,makingspaceforhope.doi:10.
Xiong,M.,Cai,W.,Zhou,S.,Low,M.Y.H.,Tian,F.,Chen,D.,etal.(2009).“Acase
| 13140/RG.2.2.21825.20321 |     |     |     |     |                           |          |     | simulation,” |     |             |        |
| ------------------------ | --- | --- | --- | --- | ------------------------- | -------- | --- | ------------ | --- | ----------- | ------ |
|                          |     |     |     |     | study of multi-resolution | modeling | for | crowd        | in  | Proceedings | of the |
Stavroulaki,G.,Bolin,D.,BerghauserPont,M.,Marcus,L.,andHåkansson,E.(2019). 2009SpringSimulationMulticonference,1–8.
Statisticalmodellingandanalysisofbigdataonpedestrianmovement.Proc.12thInt.
SpaceSyntaxSymposium79,71–79. Z h o u , D . J ., C h ah al, R ., G o tl ib , I . H ., a nd L i u , S . ( 20 2 4 ) . C o m p a r i so n o f l a ss o a n d
|                                                                           |     |     |     |     | ste p w i se r e gr | e ss io n in p sy ch o lo | g ic a l d at a. | M et h o d o lo g y 2 | 0 , 1 2 1– 1 4 3 | . d o i: 10 .5 | 9 6 4 / m e th . |
| ------------------------------------------------------------------------- | --- | --- | --- | --- | ------------------- | ------------------------- | ---------------- | --------------------- | ---------------- | -------------- | ---------------- |
| Stavroulaki,I.,BerghauserPont,M.,Fitger,M.,Marcus,L.,Legeby,A.,andKoch,D. |     |     |     |     | 11523               |                           |                  |                       |                  |                |                  |
(2023).PSTDocumentation_v3,2.4_20230110.doi:10.13140/RG.2.2.23168.51208
|     |     |     |     |     | Zhou, Y., | Klein, W., and Mayer, | H.  | G. (2015). “Guideline | for | crowd evacuation |     |
| --- | --- | --- | --- | --- | --------- | --------------------- | --- | --------------------- | --- | ---------------- | --- |
simulationvalidationofapedestriansimulatorwithrimeatestscenarios,”inConference:
Stavroulaki,I.,BerghauserPont,M.,Marcus,L.,andSun,K.(2020).Non-motorised
networkofgothenburg[dataset].doi:10.5878/x49h-pv07 4thinternationalconferenceonsmartcitiesandgreenICTsystems.
| FrontiersinBuiltEnvironment |     |     |     |     | 16  |     |     |     |     | frontiersin.org |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- |