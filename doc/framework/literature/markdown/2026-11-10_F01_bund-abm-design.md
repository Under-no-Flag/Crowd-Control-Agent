Artificial Intelligence for Using agent-based simulation for public space
Engineering Design, Analysis
design based on the Shanghai Bund waterfront
and Manufacturing
crowd disaster
cambridge.org/aie
Yuanyuan Liu and Toshiyuki Kaneda
GraduateSchoolofEngineering,NagoyaInstituteofTechnology,Room428,KanedaLaboratory,Building16,
Research Article Nagoya466-8555,Japan
Citethisarticle:LiuY,KanedaT(2020).Using Abstract
agent-basedsimulationforpublicspace
Withgrowingcitydensityandmassgatheringsheldallovertheworldinurbanspaces,crowd
designbasedontheShanghaiBund
waterfrontcrowddisaster.ArtificialIntelligence disastershavebeenhappeningeachyear.Inconsideringtheavoidanceofcrowddisastersand
forEngineeringDesign,Analysisand the reduction of fatalities, it is important to analyze the efficient spatial layout of the public
Manufacturing34,176–190.https://doi.org/
space in situations of high crowd density. Compared with traditional empirical design
10.1017/S0890060420000049
methods,computationalapproacheshavebetterabilitiesforquantitativeanalysisandaregra-
Received:31January2019 dually being adopted in the planning and management of the urban public space. In this
Revised:14November2019 paper, we investigated the official documents, publiclyavailable videos, and materials of the
Accepted:14November2019 Shanghai waterfront crowd disaster which happened on December 31, 2014. Based on the
Firstpublishedonline:29January2020
investigation, a detailed site survey was conducted and pedestrian flow data were acquired.
Keywords: To test the influence of different spatial layouts, an agent-based simulator is built, following
Agent-basedsimulation;computer-aided theASPFver4.0(AgentSimulatorofPedestrianFlow)pedestrianwalkingrules.Withthesur-
design;crowddisaster;ShanghaiBund veyed pedestrian flow data, the original spatial layout of the Shanghai Bund waterfront
waterfront;urbanpublicspace
together with five other comparison scenarios are tested, including both space design and
Authorforcorrespondence:YuanyuanLiu, crowd management improvements. In the simulation results, the efficiencies of different
Email:liuyuanyuan330@gmail.com spacedesignandcrowdmanagementsolutionsarecompared.Theresultsshowthatevensim-
ple crowd control measures such as capacity reserve and more proper route planning will
allow fora positive improvement in crowd safety. The results also compare the efficiencyof
different spatial operations and give general suggestionsto the problems urban public space
designers should consider in high-densityenvironments.
Introduction
Asourcitiesbecomedenserandmassgatheringshappenallovertheworld,crowdaccidents,
including stampedes and other secondary problems, are occurring in increasing numbers.
Crowd safety in urban public spaces has become a new topic for both urban designers and
managers.
Thispaperquestionshowthecombinationofdifferentspatialseparationelements,suchas
columnsandpillars,willaffectthecrowdsafetyinabottleneckareaofthepublicopenspace
andmakeshypothesesaboutspatiallayoutsandmanagementplansthatwillimprovethesit-
uation.Throughadetailed analysis oftheShanghai Bund crowddisasterasacase study,this
paperattemptstointroduceanewdesignmethodtourbanplannersandmanagers,consider-
ing crowd science to be more specific about dangerous space layout plans dealing with large
crowds. This paper uses an agent-based simulation model developed previously in our labo-
ratory,andtheresearchdataarebasedonthefieldsurveyofthesiteofShanghaiBundwater-
front conducted by the authors.
Theresearchbackgroundrelatingtothispaperisintroducedinthesection“Researchback-
ground”. In the section “Shanghai Bund waterfront”, the official investigation results and the
media reports about the Shanghai Bund crowd disaster are reviewed, along with a detailed
introductionoftheoverallsituation.Inthesection“Methodology”,theresearchmethodology
isintroduced.Thesection“Datacollection”introducesthedatacollectionthroughthesurvey
©CambridgeUniversityPress2020.Thisisan of the site. The simulation platform artisoc 4.0 and our simulation model are introduced
OpenAccessarticle,distributedunderthe briefly in the section “Modeling approach and simulation software”. In the section
termsoftheCreativeCommonsAttribution “Evaluation criteria”, evaluation criteria chosen to examine crowd safety are explained. In
licence(http://creativecommons.org/licenses/
by/4.0/),whichpermitsunrestrictedre-use,
thesection“Scenariodevelopment”,thesettingsofsimulationscenariodesignareintroduced
distribution,andreproductioninanymedium, with the practical and theoretical reasons explained. In the section “Results and discussion”,
providedtheoriginalworkisproperlycited. the original space layout of Shanghai Bund in 2014 and alternative scenarios are tested.
Comparisonfiguresoftheresultsofdifferentspacesandmanagementoperationsareprovided.
IntheConclusionsection,thespaceoperationsthatshouldbeadoptedoravoidedintheurban
public space are concluded and further research directions for applying crowd science into
engineering practice are discussed.
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 177
Research background seriouscrowddisasteroccurredinfrontofastaircasewhichcaused
36deathsand49injures.Amediavideorecordedthemomentthe
Traditionally, the public space design for events and other mass
Shanghai crowd disaster happened and the pedestrians were in a
gatheringsfollowsdifferentdesignstandardstooperationalguid-
fluid condition (Nan-fang Metropolis Daily, 2015). There was an
ance. The Level-of-Service (LoS) concept developed by Fruin, in
obvious human wave forced by huge pressure pushing down the
particular, has defined the criteria for many pedestrian design
staircase to cause people to fall on each other, although nobody
standards (Fruin, 1971).
was doing this on purpose.
However, since the 1990s, many pedestrian self-organization
phenomena in ordinary and emergency conditions have been
Site description
revealed (Helbing and Molnar, 1998; Helbing et al., 2002,
2005). It was found that pedestrian data observed under normal
The Bund Scenic Area
situations do not necessarily suit pedestrian behavior in high-
In the past hundred years, the Bund waterfront has been recon-
densityoremergencysituations.Inrecentyears,pedestrianwalk- structed several times to adapt to the city’s development. In
ingbehaviortendstobeunderstoodasatypicalcomplexsystem:
1990, the flood defense wall was shifted outwards and the inside
theindividualroutechoicesshapethecrowdsandareaffectedby
was converted to parking and its top to aviewing platform (Wu
thecrowdsinturn.Thereasonanalysisofvariouscrowddisasters
et al., 2011; Xi and Xu, 2011). This plan partially satisfied the
also indicates that pedestrian behavior is an indispensable factor
function of transportation, flood defense, and pedestrian activ-
for space safety (Helbing and Mukerji, 2012; Pretorius et al.,
ities. However, the cityand thewaterfront were separated by the
2013). Even in a public space that fully meets design standards,
heightdifferenceoftheflooddefensewall,whilebusyvehicletraf-
a crowd incident can be triggered because of competition or
ficoccupiedalargepartofthewaterfrontspaceandthelackofthe
avoidance behavior at a certain spot. Also, the understanding of
publicactivityspacemadetheareapotentiallydangerousforhigh
the mechanism of crowd incidents changed from single cause to
pedestrian density. With the opportunity of the 2010 Shanghai
systematic failure (Helbing and Mukerji, 2012). In addition to
WorldExpoandthebuildingoftheBundTunnel,reconstruction
the complexity of crowd psychology and the irreproducibility of
waspossibleagainintheBundareawiththeintentionofreturn-
accidents,simpleobservationscannotmeettheneedsofquantita-
ing more waterfront space to pedestrians. High-intensity vehicle
tiveresearch.Inmanycasessuchascrowdaccidents,directobser-
traffic was channeled underground, and the ground roadways
vation isnot possiblefor bothpractical and ethical reasons. As a
were reduced from 11 lanes to 4, plus 2 spare lanes, which
result, computer simulation becomes one way to achieve the
increased the accessible pedestrian ground space by 40%.
research analysis and assessment of these real-world scenarios. Currently, the Bund has an area of 3.1km2, as shown in
In accordance with the theoretical development, a series of
Figure 1. Compared with the previous plan, a middle layer of
computationalmodelswereproposed.Amongthem,macromod-
4.7m squares was set between the 3.5m sidewalk and the 6.9m
elssuchasallkindsofphysicalmodels,micromodelslikethecel-
flood defense wall. The three layers, as can be seen in Figure 2,
lularautomata model, and agent-based modeling (ABM) are the
are designed to form threewalking passages along the north and
mainrepresentatives.ABM,comparedwiththepreviousobserva-
south to relieve the high-density flows in rush hours (Xi and
tional experiments and other simulation models, has proved to Xu, 2011). The sidewalk was widened from 2.5–9 to 10–15m. A
have a better ability to describe the detailed behavior of pedes-
facility belt is also set in the middle of the sidewalk to avoid
trians (Bandini et al., 2009).
obstruction. Squares are set in the main pedestrian flow intersec-
Although ABM has achieved much in terms of technology, it
tions and good viewing sites to accommodate large gatherings
hasmuchlesspracticalapplicationinthefieldofurbanplanning
and to provide event venues. Staircases and a few large slopes
and crowd management. Currently, there are only a few cases
with angles between 3% and 5% were designed, combining the
where ABM has been applied for the analysis of crowd disasters
squaresandtheviewingplatform, whichtook intoaccountsafety
and the testing of space designs, such as the examination of
in high-density situations. Beside the staircases, the viewing plat-
improved design solutions of pedestrian facilities (Helbing et al.,
form on the top of the flood defense wall was partially widened
2005); the analysis of the crowd disaster at the Duisburg Love
to provide better vision acrossthe riverand resting spaces.
Parade electronic music festival (Helbing and Mukerji, 2012;
Pretorius et al., 2013); and the design of the new Jamarat Chen Yi Square
Bridge in Mecca (Al-Kodmany, 2013). LocatedinthemiddleoftheBundScenicArea(Fig.2andareaA
inFig.1),ChenYiSquarewasdoubledinthe2010reconstruction
Shanghai Bund waterfront
andnowhasapublicactivityareaof2877m2(XiandXu,2011).
Chen Yi Square is connected to the viewing platform with stair-
Overview of the situation
cases on both the north and south sides (a detailed plan can be
TheShanghaiBundScenicAreaisadowntownlinearwalkingspace seen inFig. 3). The viewing platform inthe Chen YiSquare sec-
alongtheHuangpuRiver.Withthecombinationofexotichistorical tion is considered to be the best viewing position of the Bund
buildings,commercialleisure,andwaterfrontviewing,itattractsup area.Inaddition,ChenYiSquareisaround580mawayfromsub-
toonemilliontouristsperdayduringholidays.From2011,aNew way lines 2 and 10 and is the area of the highest crowd density
Yearcountdown together with alightshow was held for 3 years in and pedestrian flows. Waitan Yuan, around 550m away from
thisareaandthenumberofvisitorsincreasedyearbyyear.In2014, ChenYiSquare,wastheactualeventsitefortheNewYearlight-
thelocationofthelightshowwaschangedintoanearbyplacethat showat night (area B in Fig. 1).
requiredticketsinthelastfewdaysoftheyearforsafetyconsidera-
tions. However, there were still large crowds of people unaware of Accident site
the venue change or people simply gathered at the previous site Thecrowdaccidenthappenedinfrontandonthestaircaseinthe
for the New Year countdown. At 23:35 on December 31, 2014, a southeastcornerofChenYiSquare.Thestaircaseismadeoftwo
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

178 Yuanyuan Liu andToshiyuki Kaneda
Fig.1.BundScenicArea,A:ChenYiSquare,B:WaitanYuan,theactualeventlocation(drawnbyoneoftheauthorsbasedonthedetailedplanoftheurbandesign
andsiteplanofShanghaiBundwaterfrontbyXiandXu(2011)).
Fig.2.Threeelevationsoftheroad,square,andviewingplatformofChenYiSquare(snapshotfromthesurveyvideobyoneoftheauthors).
groupsof17stepsintotal,andthereisa2.3mplatformbetween extractthecrucialpointsofthisreportinourownwordsandcon-
them. The staircase is 6.2m in width and 8.4m in depth. The clude the timeline of the accident in Table 1.
highest point of the stair wall is 3.5m from the ground and is The visitor number was obtained through a comprehensive
equipped with steel strip armrests on both sides. The original dataanalysisofthecommunicationdepartment,thepublicsecur-
plan had no column to divide the up and down flows. ity department, and the subwayoperating enterprise. Therewere
around120,000peoplefrom20:00to21:00,160,000peoplefrom
21:00 to 22:00, and 240,000 people from 22:00 to 23:00 in the
Crowd accident Bund area. From 23:00 to 23:35, when the accident happened,
Aftertheaccident,theShanghaiMunicipalGovernmentformeda there were around 310,000 people. However, since visitors are
JointInvestigationTeamamongdifferentcitydepartments.After not distributed evenly in the Bund area, the accident area had
the comprehensive analysis, an investigation report was released extremely high density. According to a media report, witnesses
on January 20, 2015 (Shanghai Bund Chen Yi Square Crowd estimated the density at the accident site were around 6–7per-
Accident Investigation Committee, 2015). In the following, we sons/m2 (Sohu News, 2015).
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 179
Fig.3.Simulationarea,agentgenerationareas(fromAtoJ),andthewaypointnetwork(drawnbyoneoftheauthorsbasedonthesatellitemap).
|     |     |     |     |     | - The change | of  | the event | was | not well-enough |     | publicized. | The |
| --- | --- | --- | --- | --- | ------------ | --- | --------- | --- | --------------- | --- | ----------- | --- |
Table1.TimelineoftheBundcrowdaccidenta
|       |                                   |       |     |     | New Year | countdown |             | was officially |              | announced     | on       | December   |
| ----- | --------------------------------- | ----- | --- | --- | -------- | --------- | ----------- | -------------- | ------------ | ------------- | -------- | ---------- |
|       |                                   |       |     |     | 30, just | 1 day     | before      | the event.     | The          | pronunciation |          | of the     |
| Time  |                                   | Event |     |     |          |           |             |                |              |               |          |            |
|       |                                   |       |     |     | Bund is  | “Waitan”  | in Chinese, |                | while        | the new       | location | is read    |
| 20:00 | MoreinflowsthanoutflowsintheBund. |       |     |     | “Waitan  | Yuan”.    |             |                |              |               |          |            |
|       |                                   |       |     |     | as       |           | Many        | of             | the visitors | did           | not      | know about |
Alargenumberofvisitorsgatheredontheviewing
|     |     |     |     |     | the change | orcould | not | tell the | difference. |     |     |     |
| --- | --- | --- | --- | --- | ---------- | ------- | --- | -------- | ----------- | --- | --- | --- |
platformandthecrowdsweregathering.
|     |     |     |     |     | - Since the | actual | event | site was | changed, | the | security | along the |
| --- | --- | --- | --- | --- | ----------- | ------ | ----- | -------- | -------- | --- | -------- | --------- |
20:27 Setonepoliceevery10minNanjingRoad. Bund was not set to the event level.
One-waybeltwassetontheentranceoftheviewing - There was not enough monitoring of the pedestrian flow
platform.
change.
| 22:37 | One-waybelttowardtheviewingplatformwasbroken, |     |     |     |     |     |     |     |     |     |     |     |
| ----- | --------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
largenumbersofvisitorsmovedintotheviewingplatform.
|     |     |     |     |     | After | the accident, | a   | few facility | improvements |     | and | manage- |
| --- | --- | --- | --- | --- | ----- | ------------- | --- | ------------ | ------------ | --- | --- | ------- |
22:44 SetaninterceptionlinealongNanjingRoadtoreduce ment plans were adapted and will be discussed in detail in the
|        | visitors.                                       |     |     |     | scenario | development | section. |     |     |     |     |     |
| ------ | ----------------------------------------------- | --- | --- | --- | -------- | ----------- | -------- | --- | --- | --- | --- | --- |
| 23:23– | Afterconstantcollisions,theupwardanddownward    |     |     |     |          |             |          |     |     |     |     |     |
| 23:33  | pedestrianflowsstalematedinthemiddleofthestairs |     |     |     |          |             |          |     |     |     |     |     |
andthenformeda“wave”.
Methodology
| 23:35 | Thedownwardpressureofthestalematesuddenly |     |     |     |     |     |     |     |     |     |     |     |
| ----- | ----------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Theaccidentinvestigationreportshowstheoverallvisitornumber
increased,causingsomeoneatthebottomtofalldown.
|     |     |     |     |     | of the site | by the | hour | and a | density | range | can be | concluded. |
| --- | --- | --- | --- | --- | ----------- | ------ | ---- | ----- | ------- | ----- | ------ | ---------- |
Afterthefirstpersonfell,peoplestartedtofalldownon
|     |     |     |     |     | However, | the investigation |     | report | does | not mention | spatial | anal- |
| --- | --- | --- | --- | --- | -------- | ----------------- | --- | ------ | ---- | ----------- | ------- | ----- |
eachother.Astampedeensued.
|     |     |     |     |     | ysis or pedestrian |     | flowpatterns. |     | Inthiscase, | many | different | flow |
| --- | --- | --- | --- | --- | ------------------ | --- | ------------- | --- | ----------- | ---- | --------- | ---- |
aTheauthorssummarybasedontheinvestigationreportonShanghaiBundChenYiSquare
crowdaccident(2015). patterns could happen inside the site. For urban designers who
|     |     |     |     |     | usually do  | not         | deal with | actual | disaster   | situations |           | and do not |
| --- | --- | --- | --- | --- | ----------- | ----------- | --------- | ------ | ---------- | ---------- | --------- | ---------- |
|     |     |     |     |     | have enough | information |           | about  | pedestrian | flow       | patterns, | how        |
Intheinvestigationreport,thisaccidentwasdefinedasastam- cantheydesignanurbanpublicspacethatsatisfiescrowdsafety?
| pede caused | by insufficient | preparation | and management. | The |     |     |     |     |     |     |     |     |
| ----------- | --------------- | ----------- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Whatismoreimportant,eventhoughdesignersprovidecapacity
main reasons were given asthe following: for the public space, the urban space users gather and use the
|     |     |     |     |     | urban spaces | according |     | to their | own preferences. |     | The | Shanghai |
| --- | --- | --- | --- | --- | ------------ | --------- | --- | -------- | ---------------- | --- | --- | -------- |
- Whentheeventlocationchanged,therewasnoriskevaluation Bund crowd accident, for example, could be called as a sponta-
about possible crowd gatherings. neous gathering rather than an event, as the actual New Year
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

| 180 |     |     |     |     |     |     |     |     |     |     | Yuanyuan |     | Liu andToshiyuki |     | Kaneda |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | ---------------- | --- | ------ |
Table2.Averageentryvisitornumberofsurveyedarea(persons/min)a
| Entry    |     | A   |     | B   | C   |     | D   | E    | F    |     | G   | H   |     | I   | J   |
| -------- | --- | --- | --- | --- | --- | --- | --- | ---- | ---- | --- | --- | --- | --- | --- | --- |
| Visitor  |     | 119 |     | 44  | 2   |     | 13  | 5    | 51   |     | 14  | 38  |     | 48  | 10  |
| Width(m) |     | 4.4 |     | 2.4 | 2.8 |     | 12  | 24.4 | 10.4 |     | 3.6 | 12  |     | 24  | 5.6 |
aAccordingtotheaerialviewvideosurveyconductedbyoneoftheauthorsin2017.
countdown event was relocated to a nearby place. The focus of is made up of a model tree, variables, and rules, as can be seen
ouranalysisisnotontheresponsibilitiesofdesignersormanage- in Figure4. Different agents exist and interact with otheragents
ment institutions but to offer a practical method to examine the and the environment in the space under the universal variable
| crowd safety | of  | the spatial | layout | and | to arrange | management |     | settings. |     |     |     |     |     |     |     |
| ------------ | --- | ----------- | ------ | --- | ---------- | ---------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
plans and improve spatial facilities according to the simulation From this point, the Shanghai Bund simulation model devel-
results in urban high-density situations. With the above consid- oped for this research is introduced. There are four agent types
erations,ourmethodcollectspedestrianflowdatainanordinary inthemodel:pedestrianagent,wallobject,waypoint,andgenera-
day and uses the data as a crowd safety coefficient for the space tionobject.Onlypedestrianagentsmoveinthespacemap,while
safety examination. other agent types are stationary. A pedestrian agent is generated
Basedonthefindingsfromtheofficialaccidentreportandthe with the surveyed visitor entry rate at a generation object
surveyofthesite,asimulationmodelwasdeveloped.Unlikethe (many generation objects form one entry depending on the
general evacuation models on the market, which have limited entry width) and moves toward a preset exit. The pedestrian
ability regarding route circulation and social influence among agent moves following the shortest path principlewhile avoiding
occupants, the simulation model used in this paper is agent- other agents and wall objects. Waypoints are temporary walking
basedandcanreflecttheinteractionsbetweenagentsandobsta- targets set based on the directly visible principle. The simulation
cles.Insteadofanalyzingtheextremedensitiesdirectly,thelocal area,agentgenerationareas,andthewaypointnetworkareshown
density growth character of each space layout and management inFigure3.Achoice-makingspherearoundeachwaypointisset
planisstressed,asitshowstheabilityofavoidingtheformation according to actual observation. When the agent reaches the
of pedestrian blockage and considering the limitations of an choice-making sphere, it updates its temporary target to the
ABMmodel.Toachievethisgoal,pedestrianflowdataweresur- next waypoint until it findsthe exit. Asthe agent keeps avoiding
veyed in the Shanghai Bund waterfront and used as a basic other agents and wall objects, it will recalculate the direction
pedestrian flow parameter. The spot where the crowd accident between itself and the current target every few steps. The agent
happened was set as the key measurement area, and the areas disappears when it reaches the sphere of the preset exit.
close to it were measured as well. To analyze the simulation The space presentation in artisoc is two-dimensional and is
results,evaluationcriteriaweredecidedbyreviewingtherelevant divided into cell-grid spaces of 0.4 m per side. Though the
literature. space is cell-grid, the agent moves in the environment using an
|     |     |     |     |     |     |     |     | absolute | coordinate | system | and | avoids | other | agents | and wall |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ---------- | ------ | --- | ------ | ----- | ------ | -------- |
Datacollection objects using a relative coordinate system, as shown in
|     |     |     |     |     |     |     |     | Figure | 5a,b. In | the relative | coordinate |     | system | of the | cell space, |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | -------- | ------------ | ---------- | --- | ------ | ------ | ----------- |
Anaerialviewvideosurveywasconductedfrom15:00to16:00on
|     |     |     |     |     |     |     |     | the Y axis | represents | the | walking | direction | of  | pedestrians. | With |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | ------- | --------- | --- | ------------ | ---- |
aweekdayinSeptember2017intheareashowninFigure3.There
|               |                       |            |                     |         |               |                  |           | the above  | setting,       | the         | agent is    | able to     | move          | in 360°      | directions  |
| ------------- | --------------------- | ---------- | ------------------- | ------- | ------------- | ---------------- | --------- | ---------- | -------------- | ----------- | ----------- | ----------- | ------------- | ------------ | ----------- |
| are 10 places | where                 | the        | visitors            | can     | enter freely, | and              | they are  |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | without    | the limitation |             | of cells.   | Under       | this          | setting,     | ASPFver.4   |
| named as      | entry A               | to J.      | The visitor         | numbers | for           | each entry       | were      |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | pedestrian | behavior       | rules       | are applied |             | to the model. | This         | enabled     |
| counted       | for5minand            |            | theaveragewastaken, |         |               | asseen inTable2. |           |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | the same   | pedestrian     | behavior    |             | rules to    | be applied    | to           | pedestrians |
| Entries       | A and                 | B are      | on East             | Nanjing | Road,         | which            | is in the |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | walking    | in different   | directions. |             | More        | complete      | descriptions | and         |
| direction     | of the subwaystation. |            |                     | Almost  | half of       | the surveyed     | visi-     |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | figures    | can be         | seen in     | Kaneda      | and Okayama |               | (2007).      | The speed   |
| tors were     | coming                | from       | this direction      |         | and went      | to the           | viewing   |            |                |             |             |             |               |              |             |
|               |                       |            |                     |         |               |                  |           | setting    | of agents      | follows     | Henderson’s |             | survey        | result       | of a base   |
| platform.     | This main             | pedestrian |                     | stream  | was around    | 90°              | to the    |            |                |             |             |             |               |              |             |
casualdistributionofanaveragespeedof1.34m/sandastandard
viewingplatformandwastightenedbythestaircaselikeanhour-
deviationof0.26m/s(Henderson,1971).Individualdifferencesof
glass.VisitorsfromentriesEandFarefromthenorthsideofthe
thewalkingspeedcanberepresentedwiththeforwardcellmove-
| viewing    | platform,   | accounting |           | for 16.3% | of              | the total | visitors. |          |             |            |            |       |            |           |          |
| ---------- | ----------- | ---------- | --------- | --------- | --------------- | --------- | --------- | -------- | ----------- | ---------- | ---------- | ----- | ---------- | --------- | -------- |
|            |             |            |           |           |                 |           |           | ment, as | shown       | in Figure  | 5a.        |       |            |           |          |
| Visitors   | from entry  | H          | were from | the       | south side      | of the    | viewing   |          |             |            |            |       |            |           |          |
|            |             |            |           |           |                 |           |           | Agent    | Simulator   | of         | Pedestrian | Flows | (ASPF),    | developed | by       |
| platform,  | accounting  | for        | 11%       | of the    | total visitors. | These     | three     |          |             |            |            |       |            |           |          |
|            |             |            |           |           |                 |           |           | Kaneda   | and         | others, is | introduced | as    | behavioral | rules     | in this  |
| directions | of visitors | were       | meeting   | at        | the platform    | beyond    | the       |          |             |            |            |       |            |           |          |
|            |             |            |           |           |                 |           |           | model.   | ASPFver.4.0 | has        | a total    | of 36 | rules:     | 6 basic   | behavior |
stairs.
|          |          |     |            |     |          |     |     | rules, 8   | slow-down | rules,        | 4 avoidance |        | rules, 3       | high-density | flow       |
| -------- | -------- | --- | ---------- | --- | -------- | --- | --- | ---------- | --------- | ------------- | ----------- | ------ | -------------- | ------------ | ---------- |
|          |          |     |            |     |          |     |     | rules, 1   | pattern   | cognition     | rule,       | and 14 | wall avoidance |              | rules. In  |
| Modeling | approach | and | simulation |     | software |     |     |            |           |               |             |        |                |              |            |
|          |          |     |            |     |          |     |     | each step, | each      | agent selects | one         | rule   | from the       | ASPF         | ruleset by |
Thesimulationsoftwarethisresearchusesisartisoc4.0(Artisoc, followingthegivenpriorityorder.Ruleexplanationsandadapta-
Kozo Keikaku Engineering Inc). Unlike evacuation simulators, tionprioritiesareshowninTable3andruleillustrationisshown
whichcanonlycreatesimpleandtypicalmodels,artisocisaflex- in Figure 5c. ASPFver.4 added wall avoidance rules based on
ible multi-agent simulator developed to create social phenom- ASPFver.3. More complete descriptions and figures can be seen
enon models and run simulations, which has been proved to in Kaneda (2007), Kaneda and Okayama (2007), Kaneda and
have the ability to create complex models. A model in artisoc He (2009), and Kaneda et al. (2010).
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 181
Fig.4.Visualframeworkofthesimulationmodelinartisoc.
The ASPF model essentially is implemented as a stochastic Evaluation criteria
simulation model. Even though the adaptation of rulesets is Five measurement areas are set, as can be seen in Figure 6a. The
| sequential, | there | are threewaysthat | use random numbers | in the |                 |     |          |        |        |          |     |             |
| ----------- | ----- | ----------------- | ------------------ | ------ | --------------- | --- | -------- | ------ | ------ | -------- | --- | ----------- |
|             |       |                   |                    |        | actual accident |     | spot was | on the | ground | in front | of  | the stairs, |
model:
|     |     |     |     |     | which is | the key | density     | area this | research | is    | focusing | on, and  |
| --- | --- | --- | --- | --- | -------- | ------- | ----------- | --------- | -------- | ----- | -------- | -------- |
|     |     |     |     |     | has been | set as  | measurement | area      | K. The   | areas | that are | close to |
thekeydensityareasinthenorthandsouthweresetasmeasure-
| - A random | number  | will be compared  | with the generation | rate      |            |     |            |     |                 |     |       |         |
| ---------- | ------- | ----------------- | ------------------- | --------- | ---------- | --- | ---------- | --- | --------------- | --- | ----- | ------- |
|            |         |                   |                     |           | ment areas | N1, | S1 and N2, | S2. | The measurement |     | areas | are all |
| per step   | in each | generation object | in the simulation   | to decide |            |     |            |     |                 |     |       |         |
if an agent will be generated. This ensures that the appearing squares and have the same width as the staircase. The density
|         |            |                   |                     |     | in N1 and | S1         | will directly | tell if     | the density | in     | the key | area has |
| ------- | ---------- | ----------------- | ------------------- | --- | --------- | ---------- | ------------- | ----------- | ----------- | ------ | ------- | -------- |
| rate of | the agents | to the simulation | map is not uniform; |     |           |            |               |             |             |        |         |          |
|         |            |                   |                     |     | a trend   | to extend, | while         | the density | in          | N2 and | S2 will | show if  |
- Theright/leftdirectionturnofagentsinASPErulesisrandom
|     |     |     |     |     | the areas | around | the bottleneck |     | area | are sufficiently |     | utilized. |
| --- | --- | --- | --- | --- | --------- | ------ | -------------- | --- | ---- | ---------------- | --- | --------- |
with 50:50;
|     |     |     |     |     | The scaled | density | in Chen | Yi Square |     | is not measured |     | because |
| --- | --- | --- | --- | --- | ---------- | ------- | ------- | --------- | --- | --------------- | --- | ------- |
- Theupdatingorderofmovesofeachagentwithineachsimula-
tion step is random sequential in artisoc. a large portion of it will not be accessed by pedestrians, as can
|     |     |     |     |     | be seen | from Figure | 2.        |       |        |     |            |     |
| --- | --- | --- | --- | --- | ------- | ----------- | --------- | ----- | ------ | --- | ---------- | --- |
|     |     |     |     |     | Before  | examining   | different | space | layout | and | management |     |
With the capabilityof the absolute coordinate system and the plans, evaluation criteria needed to be identified. Fruin has
0.4m cell-grid space in the current model, density under defined the comfort and safety standards for crowd gathering
6.25persons/m2
can be calculated accurately. Because of the in public places and established a LoS concept for horizontal
application of the relative coordinate system, density above roadsandstairs,asshowninTable4(Fruin,1971).InLoSstan-
6.25persons/m2 can be simulated. However, since the current dards, when the density is above 0.7persons/m2 on horizontal
model does not consider body deformation in high density, the roads and 1.1persons/m2 on stairs, the free walking speed can-
density values higher than 6.25persons/m2 are simply listed as not be guaranteedandconflicts are possible. The body template
male’s
trends. Fruin chose, which covered 95% of an adult bodysize, is
Theoutputofeachsimulationincludesthelocaldensityoffive questioned as too loose and not suited to high-density environ-
density measurement areas, the pedestrian agent number in the ments(Still,2000).Moreover,theLoSstopsinservicelevelF,at
map, total pedestrian entry number, and total pedestrian exit 2.5persons/m2,but the pedestrianmovementdoesnotstopand
number. thedensitywillcontinuetoincrease,whichmakestheriskofthe
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

182 Yuanyuan Liu andToshiyuki Kaneda
Fig.5.ExplanationofcoordinatesystemsandpedestrianbehaviorrulesofASPF(KanedaandOkayama,2007).
high-density pedestrian movement far exceed the measurement 4persons/m2, the pedestrians slowly move forward and conges-
of LoS. tion gradually forms (Japanese Architecture Society, 1980). The
By comparing different research, when the crowd density is ability of the human body to withstand stress depends on chest
less than 1person/m2, the pedestrian walking speed is close to pressure. From the research of Okada (2011), people start to
free walking; when the crowd density is close to 3persons/m2, feelconstantpressureatadensityofapproximately7persons/m2.
the highest flow rate is achieved and the pedestrian walking Tofacilitatethelateranalysis,thedensitylowerthan1person/
speed gradually slows down; when the crowd density is close to m2isconsideredtobethefreewalkingstage,thedensitybetween
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 183
Table3.ExplanationsofASPFrulesetsandruleadaptprioritiesa Afewshortfencesareaddedtodividepedestriansfromdifferent
directions.
Ruleset(rule Adapt
number) priority Explanation
(Sc. 3) Scenario 3: pillar
Basicbehavior 1 Appliedwhenanagentiswalking
rules(6) inalow-densitysituation Research has shown that in evacuation experiments, the arching
(density≤2persons/m2).
phenomenon is observed because everyone tends to move faster.
Nottooverlapwithoneanother.
When an obstacle is added in front of the exit, the evacuation
Todecidethespeedaccordingto
thesurroundingdensity. speed increases. Pillars can also be considered to have a similar
function to conventional wave breakers and absorb pressure in
Slow-downrules 2 Whenslowingdowninresponseto
thecrowds(Helbingetal.,2005).Toexamine ifaddingobstacles
(8) otheragents,inlow-density,the
agentkeepsadistancefrom to divide pedestrian flows is useful in the open space as well as
agentsbehindandinfront. evacuationexperiments,scenario3situatesfivepillarsintheposi-
tions where congestion easily forms, as shown in Figure 6c.
Avoidancerules 3 Whenavoidingagents,in
(4) low-density,therulesmaintaina
distancebetweenagentsonthe
(Sc. 4) Scenario 4: belt separation
leftandrightsides.
High-densityflow 4 Incaseofdensity≥2persons/m2, Aftertheaccident,expandableironfenceswereaddedintheposi-
rules(3) toreducespantofrontand tion shown in Figure 6d and stone divisions were added on the
backwardagentsratherthanright staircasetodivideupanddownpedestrians.Thisdesignimprove-
andleft.
ment directly blocked the funnel shape of pedestrian flows in
Patterncognition 5 Scanningthesightzone,decideto front of the staircase. This scenario is set to examine the crowd
rule(1) followoravoidthecrowd. safety performance of the current space layout, as shown in
Wallavoidance 6 Toavoidawallbychangingthe Figure 6d.
rules(14) directionofmovement.
aDetailedexplanationsandfiguresseeKaneda(2007),KanedaandOkayama(2007),Kaneda (Sc. 5) Scenario 5: reserve capacity
andHe(2009),andKanedaetal.(2010).
ManagementexperienceoftheHajjshowsthatthereservecapac-
ityinlocationswherepedestrianseasilyaccumulateandopening
1and 3persons/m2is considered tobethe densityaccumulation
the space when the crowd situation is growing risky will be a
stage, and the density between 3 and 4persons/m2 is considered
solution (Al-Kodmany, 2013). The capacity reserve area can
to be the congestion-forming stage, while with a density above
also be designed to combine with an emergency aid route. In
4persons/m2,acrushconditionmaypotentiallyoccurandiscon-
the few days after the accident, a reserve capacity area with a
sidered to be the high-risk stage.
width around 2 m was set along the green belt on the viewing
platform, as shown in Figure 6e. The evacuation route function
Scenario development isunquestioned;however,thisareaisrelativelyfarfromthecon-
gestion area and the ability to lower the crowd density is still
This section develops six scenarios, including the original under testing. In this scenario, the fences of the capacity reserve
ShanghaiBundspacelayoutin2014,threedesignswithdifferent areadisappearatthe900secondmark,whichishalfofthesimu-
separation facilities, one plan with the reserve capacity, and one lation period.
management plan with proper route control measures, as can
be seen in Table 5 and Figure 6. All the scenarios share the
(Sc. 6) Scenario 6: route control
same variables and parameters with different waypoint network
settings. Scenario 6 set more proper route control measures compared to
other design improvements, as shown in Figure 6f. The visitors
(Sc. 1) Scenario 1: base case are led to the north staircase to go up to the viewing platform,
while the south staircase where the accident happened is only
The original space plan is set as the base case, as shown in used by visitors going downwards.
Figure 6a. The staircase has no column to divide the up and
down pedestrians. The density will be measured in area K and
Results and discussion
four densityspread zones as well as in each scenario.
Aspreviouslymentioned,thesurveyedvisitordataconsideredto
beasafetycoefficientwereinputintothesimulationmodelsfrom
(Sc. 2) Scenario 2: rotary traffic
one to four times to examine the crowd performance.
Research has shown that when two pedestrian streams intersect Considering the stochastic character of the simulation model,
each other, pedestrian streams will form stripes to facilitate the each scenario was run 20 times to achieve a 95% confidence
movementofbothsides.However,whenthreeormoreflowdirec- interval.Onesimulationstepwassetas0.5sandeachsimulation
tionsintersect,therewillbechaosratherthananykindofstripes was run for 1800s.
(Helbing et al., 2005). As can be seen from Figure 2, the survey Figure 7 shows the snapshots of simulations run at twice the
shows many pedestrian streams in different directions meet on surveyed pedestrian flow-in value of each scenario. When the
the square platform on top of the stairs. Scenario 2 aims to simulation ends, there are a different number of agents left in
form rotary traffic to avoid congestion, as shown in Figure 6b. the simulation map caused by different congestion levels and
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

184 Yuanyuan Liu andToshiyuki Kaneda
Fig.6.Scenariosettings((a)theoriginalspacelayoutin2014,(b)useseparationfacilitiestoformrotarytraffic,(c)addpillarstodividepedestriantraffic,(d)add
beltseparationfacilitiesafterthecrowdaccident,(e)setthecapacityreserveareaalongtheviewingplatform,and(f)theroutecontrolplanimplementedafterthe
crowdaccident).
differentroutechoices.Aspacethathasahigherpassingabilityis Thelocaldensities areanalyzed,andaccording tofourstages,
relatively safer. The average visitor number results are shown in we divided in the evaluation criteria section: free walking stage
Table 6 as a reference. (lower than 1person/m2), density accumulation stage (from 1
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 185
Table4.RelationshipsbetweenthepedestrianstatusanddensityinLoS
LoSa Density(persons/m2)
Pedestrianwalkingstatus
Freewalking
Horizontal Stairs speed Freetoexceedtheothers Possibilityofconflicts Flowstatus(uni-direction,stairs)
| A 0.3 | 0.5 Completely | Free | None | –   |     |
| ----- | -------------- | ---- | ---- | --- | --- |
guaranteed
| 0.3–0.45 | 0.5–0.7 |     |     | 5stepsspaceinfrontandback,0.9– |     |
| -------- | ------- | --- | --- | ------------------------------ | --- |
B Mostlyguaranteed Freemovementinthesame Crossroads/counterflow,
|     |     | direction/somedifficultyon | occurslightly | 1.2mgapinleftandright |     |
| --- | --- | -------------------------- | ------------- | --------------------- | --- |
stairs
C 0.45–0.7 0.7–1.1 Somerestrictions Somerestrictions Crossroads/counterflow, 4–5stepsspaceinfrontandback,
|     |     |     | verylikelytooccur | 0.9mgapinleftandright |     |
| --- | --- | --- | ----------------- | --------------------- | --- |
D 0.7–1.1 1.1–1.5 Mostlycannotbe Mostlycannotbeguaranteed/ Crossroads/counterflow, 3–4stepsspaceinfrontandback,0.6–
guaranteed verydifficultonstairs highpossibilitytooccur 0.9mgapinleftandright
E 1.1–2.0 1.5–2.5 Allpeoplecannot Allpeoplecannot Verylikelytooccur 2–4stepsspaceinfrontandback,
0.6mgapinleftandright,intermittent
flow
F >2.0 >2.5 Extremely Allpeoplecannot Cannotmovewithout Unstableparalysisorcessation,very
|     | restricted |     | touchingothers | dangerous |     |
| --- | ---------- | --- | -------------- | --------- | --- |
aLoS:Level-of-ServicesconceptdevelopedbyFruin(1971).
Table5.Simulationscenariosettings
Columnsonthestaircase Shortfencesontheviewingplatform Pillars Ironbelt Warningline(soft)
Theoriginallayout
| Sc.1Basecase | ×   | ×   |     | × × | ×   |
| ------------ | --- | --- | --- | --- | --- |
Separationfacilities
|                   | √   | √   |     |     |     |
| ----------------- | --- | --- | --- | --- | --- |
| Sc.2Rotarytraffic |     |     |     | × × | ×   |
|                   | √   |     |     | √   |     |
| Sc.3Pillar        |     | ×   |     | ×   | ×   |
√ √
| Sc.4Beltseparation |     | ×   |     | ×   | ×   |
| ------------------ | --- | --- | --- | --- | --- |
Reservecapacity
√
| Sc.5Reservecapacity | ×   | ×   |     | × × |     |
| ------------------- | --- | --- | --- | --- | --- |
Managementplan
| Sc.6Routecontrol | ×   | ×   |     | × × | ×   |
| ---------------- | --- | --- | --- | --- | --- |
to3persons/m2),congestion-formingstage(from3to4persons/ IntheKarea,allthescenariosreducedthedensityintheacci-
m2), 4persons/m2).
and high-risk stage (above dent spot, as the flow-in value increased. The route control sce-
Figure 8 shows the simulation results of the local density by nario (Sc. 6) as a management plan has the best ability to
measurement areas and it is easy to compare the density value. reducethedensityintheKarea,followedbythereservecapacity
The density areas are: (a) N2 and N1 areas, the space in front scenario (Sc. 5) and separation facility scenarios (Sc. 2–4).
oftheaccidentarea;(b)Karea,toseethedensityoftheaccident In the S1 area, all the scenarios reduced the density on the
area; (c) S1 area, to see the density on the staircase; and (d) S2 staircase. The route control scenario (Sc. 6) as a management
area, to see the density on top of the staircase, which is the planhasthebestabilitytoreducethedensityonthestaircase,fol-
platform. lowedbytheseparationfacilityscenarios(Sc.2–4)andthereserve
Figure 9 showsthe results byscenarios and it is easy to com- capacityscenario(Sc.5).ThisdiffersfromthefigureoftheKarea,
parethedensitydifferencearoundtheaccidentspot.Thefocused possiblybecausethecapacityreserveareaistooclosetothecon-
densitydifferencesare:(a)N2,N1,andKareas,toseeiftheareas gestion area on the platform.
infrontoftheaccidentareasarefullyapplicableasdensityrelease In the S2 area, all the scenarios except the route control sce-
areas;(b)KandS1areas,toseeifpressurecomesfromthelackof narioincreasedthedensityontheplatformontopofthestaircase
balanceinfrontofthestaircase;and(c)S1andS2areas,toseeif comparedwiththebasecase.Thisdemonstratesthatwhenadding
pressure comes from the congestion on top of the stairs. hardfacilitiestoseparatethepedestrians,specialattentionshould
From Figure 8, we can see that: be paid to not making the already congested area worse.
InN2andN1areas,beltseparation(Sc.4)istheonlyscenario From Figure 9, we can see that:
thatstoppedthefunnelshapeofpedestriansinfrontofthestair- InSc.1,thebasecase,thelargedensitydifferencebetweenN2,
case.Whileinotherscenarios,N2andN1areasarealwaysinthe N1, and K means that they did not function as a density release
freewalking stage. area for the key location. The absence of a large difference
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

186 Yuanyuan Liu andToshiyuki Kaneda
Fig.7.Snapshotsofsimulationsintwo-timessurveyedpedestrianflow-invalueindifferentscenarios.
between K and S1 areas means that the densities in front of and causedbychaoticflowscomingfromdifferentdirectionsandwill
on the staircase are quite balanced. The density difference lead to a downward pressure. When the people in front of the
between S1 and S2 areas increases as the flow-in value grows. stairscannolongersustainthepressure,someonewillultimately
The highdensityaccumulatingontop ofthestaircaseis possibly fall and will cause a domino effect. The video recorded by the
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 187
|     |     |     |     | media confirmed |     | this inference |     | (Nan-fang | Metropolis | Daily, |
| --- | --- | --- | --- | --------------- | --- | -------------- | --- | --------- | ---------- | ------ |
2015).
|     |     | 4.058,7 4.277,7 6.386,7 2.082,8 | 4.708,7 8.507,7 |     |     |     |     |     |     |     |
| --- | --- | ------------------------------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
ehtnO
dleif InSc.2, rotarytraffic, thedensitydifferences between N2, N1,
|     |     |     |     | and K are       | not as      | large as  | the base | case. The  | density  | difference   |
| --- | --- | --- | --- | --------------- | ----------- | --------- | -------- | ---------- | -------- | ------------ |
|     |     |     |     | between         | K and S1    | increases | compared | to         | the base | case. The S2 |
|     |     |     |     | area (platform) | accumulated |           | higher   | densities, | which    | will lead to |
2.821,73 8.903,73 2.173,73 6.167,63 6.633,73 8.413,73 a higher downward pressure than the base case and makes the
eulavdeyevrussemitruoF egarevA
|     |     |     |     | crowd situation |     | even riskier. | This | scenario, | designed | to make |
| --- | --- | --- | --- | --------------- | --- | ------------- | ---- | --------- | -------- | ------- |
tixe
|     |     |     |     | the congestion | area    | orderly,    | proved      | to be a | riskysolution. |           |
| --- | --- | --- | --- | -------------- | ------- | ----------- | ----------- | ------- | -------------- | --------- |
|     |     |     |     | In Sc.3,       | pillar, | the density | differences | between | N2,            | N1, and K |
aremuchlowerthanthebasecase.Thedensitydifferencesbetween
8.879,44 2.280,54 8.450,54 8.140,54 6.020,54 K and S1 are larger than the base case, which will cause pressure
|     | egarevA |     | 441,54 |     |     |     |     |     |     |     |
| --- | ------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
retne fromthelackofbalanceinfrontofthestaircase.TheS2area(plat-
|     |     |     |     | form) accumulated |     | a higher | density | than | the S1 area | compared |
| --- | --- | --- | --- | ----------------- | --- | -------- | ------- | ---- | ----------- | -------- |
withthebasecase,whichwillleadtoahigherdownwardpressure
|     |     |     |     | and makes | the crowd | situation | risky. | The | reason | for this result |
| --- | --- | --- | --- | --------- | --------- | --------- | ------ | --- | ------ | --------------- |
6.369,4 6.288,4 6.237,4 2.980,5 4.439,4 4.527,4 could be that in evacuation experiments with pillars, occupants
ehtnO
|     | dleif |     |     | moveinthesamedirectiontotheexitandthenumberofevacuees |     |     |     |     |     |     |
| --- | ----- | --- | --- | ----------------------------------------------------- | --- | --- | --- | --- | --- | --- |
islimited,andthearchingeffectcanbeavoidedinthisway.Inthe
|                         |         |                            |                   | open public      | space,       | visitors   | move in | different | directions  | and form    |
| ----------------------- | ------- | -------------------------- | ----------------- | ---------------- | ------------ | ---------- | ------- | --------- | ----------- | ----------- |
|                         |         |                            |                   | more complicated |              | congestion | rather  | than      | an arch     | at the same |
| eulavdeyevrussemiteerhT |         | 4.978,82 2.620,92 4.111,92 | 6.589,82 6.859,82 |                  |              |            |         |           |             |             |
|                         |         |                            |                   | time that        | new visitors | keep       | flowing | into the  | area. Along | with the    |
|                         | egarevA | 177,82                     |                   |                  |              |            |         |           |             |             |
tixe densities increasing, the pillar may increase congestion and the
|     |         |                   |               | uneven distribution |                  | of visitorsthen |               | cause fatalities. |         |                 |
| --- | ------- | ----------------- | ------------- | ------------------- | ---------------- | --------------- | ------------- | ----------------- | ------- | --------------- |
|     |         |                   |               | In Sc.4,            | belt separation, |                 | more visitors | are               | led to  | N2 and N1       |
|     |         |                   |               | areas and           | the densities    | in              | N2, N1,       | and               | K areas | from one to     |
|     |         |                   |               | three times         | flow-in          | value           | are quite     | balanced.         | The     | density differ- |
|     | egarevA | 8.809,33 2.068,33 |               |                     |                  |                 |               |                   |         |                 |
|     |         | 348,33 448,33     | 029,33 486,33 |                     |                  |                 |               |                   |         |                 |
retne ence between K and S1 is quite balanced within three times
|     |       |                                     |          | flow-in values.  | The       | S2 area       | (platform) | reaches      | the           | congestion-    |
| --- | ----- | ----------------------------------- | -------- | ---------------- | --------- | ------------- | ---------- | ------------ | ------------- | -------------- |
|     |       |                                     |          | forming          | stage and | the high-risk | stage      | first        | and increases | greatly        |
|     |       |                                     |          | compared         | to the    | S1 area       | with three | times        | the           | flow-in value. |
|     |       |                                     |          | Comparing        | Sc. 2–4   | shows         | that       | the density  | accumulates   | very           |
|     | ehtnO | 8.727,2 2.757,2                     | 4.385,2  |                  |           |               |            |              |               |                |
|     | dleif | 397,2 338,2                         | 547,2    |                  |           |               |            | persons/m2.  |               |                |
|     |       |                                     |          | quickly when     | the       | density       | is abover  | 4            |               | No matter      |
|     |       |                                     |          | what the         | density   | release plan  | is chosen, | crowds       | in            | the high-risk  |
|     |       |                                     |          | stage should     | not       | last long.    | The        | results of   | this scenario | are a          |
|     |       |                                     |          | good combination |           | of not        | overly     | high density | on            | the staircase  |
|     |       | 2.157,91 4.797,91 8.007,91 2.867,91 | 6.778,91 |                  |           |               |            |              |               |                |
egarevA 229,91 and a not overly large density difference between the top of the
eulavdeyevruseciwT tixe staircaseandthefrontofthestaircase.Thisshowsthatthecurrent
|     |     |     |     | separation  | fences  | added after | the crowd   | disaster    | make | a positive  |
| --- | --- | --- | --- | ----------- | ------- | ----------- | ----------- | ----------- | ---- | ----------- |
|     |     |     |     | improvement | in the  | original    | space       | plan.       |      |             |
|     |     |     |     | In Sc.5,    | reserve | capacity,   | the density | differences |      | between N2, |
egarevA 6.455,22 8.394,22 2.106,22 6.226,22 4.505,22 N1,andKaremuchlowerthanthebasecase.Thedensitydiffer-
974,22
retne
|     |     |     |     | ence between       | K and | S1 is    | higher than | the      | base case, | which may      |
| --- | --- | --- | --- | ------------------ | ----- | -------- | ----------- | -------- | ---------- | -------------- |
|     |     |     |     | lead to downward   |       | pressure | coming      | from     | a lack of  | balance. The   |
|     |     |     |     | density difference |       | between  | S1 and      | S2 areas | is         | getting higher |
thanthebasecase,whichwillleadtoadownwardpressurecom-
ehtnO 6.150,1 6.301,1 6.150,1 ingfromcongestionontopofthestaircase.Thereisnodoubtthat
|     |     | 150,1 321,1 | 720,1 |     |     |     |     |     |     |     |
| --- | --- | ----------- | ----- | --- | --- | --- | --- | --- | --- | --- |
dleif
|     |     |     |     | the current | capacity | reserve | plan | is functional | to  | reduce over- |
| --- | --- | --- | --- | ----------- | -------- | ------- | ---- | ------------- | --- | ------------ |
eulavgniretnenairtsedepdeyevruS
asoiranecstnereffidnitnuomatnegA.6elbaT density and is able to function as an emergency plan, but when
decidingalocationforthecapacityreservespace,thealreadycon-
.hcraesersihtnistlusernoitalumisotgnidroccAa
|     |         |                                     |                   | gested area                                          | should | be avoided. |     |     |     |     |
| --- | ------- | ----------------------------------- | ----------------- | ---------------------------------------------------- | ------ | ----------- | --- | --- | --- | --- |
|     |         | 4.391,01 8.781,01 8.411,01 2.931,01 | 8.851,01 2.621,01 |                                                      |        |             |     |     |     |     |
|     | egarevA |                                     |                   | InSc.6,routecontrol,N2andN1arealwaysinthefreewalking |        |             |     |     |     |     |
tixe
|     |     |     |     | stage and | the K | area in front | of the | staircase | maintains | a stable |
| --- | --- | --- | --- | --------- | ----- | ------------- | ------ | --------- | --------- | -------- |
person/m2.
|     |     |     |     | low density | at around   | 1    |             | All the | areas     | are generally |
| --- | --- | --- | --- | ----------- | ----------- | ---- | ----------- | ------- | --------- | ------------- |
|     |     |     |     | below 4     | persons/m2. | The  | density     | on the  | staircase | (S1) and on   |
|     |     |     |     | top of the  | staircase   | (S2) | mirror each | other,  | which     | means that    |
egarevA 8.832,11 8.732,11 8.242,11 4.012,11 2.351,11 there is no obvious downward pressure.
542,11
retne
Inconclusion,intheShanghaiBundcrowddisaster,thereason
|     |     |     |     | for the accident |          | technically | may    | not have    | been | caused by the  |
| --- | --- | --- | --- | ---------------- | -------- | ----------- | ------ | ----------- | ---- | -------------- |
|     |     |     |     | upward and       | downward | flows       | of the | pedestrians | on   | the staircase, |
1.cS 2.cS 3.cS 4.cS 5.cS 6.cS but because the multi-direction flows meeting on the platform
|     |     |     |     | created afatal | downward |     | pressure. |     |     |     |
| --- | --- | --- | --- | -------------- | -------- | --- | --------- | --- | --- | --- |
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

188 Yuanyuan Liu andToshiyuki Kaneda
Fig.8.Localdensitysimulationresultsshownbydensitymeasurementareas.
Fig.9.Localdensitysimulationresultsshownbyscenarios.
Comparedwiththeabilityofloweringthedensitiesincrucial - (Sc.1)Safetydesignutilizingcomputationalsimulationcanhelp
areas, like the staircase and the high-density mixed flow area, find the weakness of a space plan, which makes more proper
more efficient crowd management measures such as planning crowd management planning possible. In this case, experts
capacityreserveinadvance(Sc.5)andchangingtherouteplan- tend to consider the approximately 90-degrees relationship
ning (Sc. 6) will have a better effect than design improvement between the main stream from the subway and the Bund led
measures. However, this does not mean that the design toacontractioninfrontofthestairs,butthesimulationresults
improvement should be neglected. The reasons for this are as from Sc.1–5 show that the density on top of the stairs is the
follows: main reason leading to the accident.
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

Artificial Intelligence forEngineering Design, AnalysisandManufacturing 189
- (Sc.2)Evenknowingthathigh-density flowsaredangerous,in References
somemass-gatheringandlimitedspaceenvironments,itisuna-
Al-KodmanyK(2013)Crowdmanagementandurbandesign:newscientific
voidable.Whenmakingdetourplans,increasingthecongestion approaches.UrbanDesignInternational18,282–295.
ofthecrucialareashouldbeavoided.Thebestwayistoalways
Artisoc,KozoKeikakuEngineeringInc.Availableat:https://www.kke.co.jp/
keep the density low in the first place. en/solution/theme/artisoc.html
- (Sc.3)Animproperdetailinahigh-densitycrowdcanbefatal. BandiniS,ManzoniSandVizzariG(2009)Agentbasedmodelingandsimu-
In addition, the evacuation approaches should be subjected to lation:aninformaticsperspective.JournalofArtificialSocietiesandSocial
adaptability testing before being applied in an open public Simulation12,4.
space. Forexample, using pillarsto divide crowds will increase Fruin JJ (1971) Pedestrian Planning and Design. New York: Metropolitan
the congestion and the instability of the crowds. AssociationofUrbanDesignersandEnvironmentalPlanners,Inc.
HelbingDandMolnarP(1998)Self-organizationphenomenainpedestrian
- (Sc.4)Itisalsoimportanttomaintainastableoveralldensity.It
crowds.Accessedat:https://arxiv.org/abs/cond-mat/9806152
can be very dangerous if a low-densityarea is located in a dis-
HelbingDandMukerjiP(2012)Crowddisastersassystemicfailures:analysis
advantageous location, worse than having equally high density oftheloveparadedisaster.EPJDataScience1,1–40.
on both sides.
HelbingD,FarkasIJ,MolnarPandVicsekT(2002)Simulationofpedes-
trian crowds in normal and evacuation situations. In Schreckenberg M
IntheShanghaicase,theseparationbeltfacilitiesaddedafter and Sharma SD (eds), Pedestrian and Evacuation Dynamics. Springer,
the accident have been proved to be a positive improvement. Berlin.
Reserve capacity and route control measures can be applied as Helbing D, Buzna L, Johansson A and Werner T (2005) Self-organized
amanagementplantogetherwithspatialimprovement.Anysta- pedestriancrowddynamics:experiments,simulations,anddesignsolutions.
tionary obstacles and stoppers in the areas where congestion
TransportationScience39,1–24.
HendersonLF(1971)Thestatisticsofcrowdfluids.Nature229,381–383.
forms easily should be avoided in high-density situations.
Japanese Architecture Society (1980) Integration of Architectural Design 3,
Moreover, the conditions on top of the stairs should be moni-
UnitSpaceI,50–57.MaruzenPublishingCo.,Ltd,Tokyo(inJapanese).
tored closely. When congestion forms in this area, the
KanedaT(2007)Developingapedestrianagentmodelforanalyzinganover-
downward-movingpedestriansshouldbeledtoleavetheviewing
pass accident. In Waldau N, Gattermann P, Knoflacher H and
platform from the south exit to reduce the downward pressure Schreckenberg M (eds), Pedestrian and Evacuation Dynamics 2005.
on the stairs. Berlin,Heidelberg:Springer,pp.273–284
Kaneda Tand He Y (2009) Modeling and developmentof an autonomous
pedestrianagent–asasimulationtoolforcrowdanalysisforspatialdesign.
In: Terano T., Kita H., Takahashi S., Deguchi H. (eds) Agent-Based
Conclusions
Approaches in Economic and Social Complex Systems V, 107–118.
This paper presented research about improving the crowd con- Agent-BasedSocialSystems,vol6.Springer,Tokyo.
gestion condition based on a previous crowd disaster site in Kaneda Tand Okayama D (2007)A pedestrian agent model using relative
Shanghai. An agent-based simulation model was built to make coordinate systems. In: Terano T., Kita H., Deguchi H., Kijima K. (eds)
Agent-BasedApproachesinEconomicandSocialComplexSystemsIV,63–
the analysis quantifiable, which made it easier to consider
70.Agent-BasedSocialSystems,vol3.Springer,Tokyo.
crowd science in urban space design. The test results revealed
Kaneda T, Yoshida T, He Y, Tamada M and Kitakami Y (2010) Adding
a different possible reason for the crowd disaster, which may
higherintelligentfunctionstopedestrianagentmodel.InKlingschWWF,
have been caused by the congestion on top of the staircase
Rogsch C, Schadschneider A and Schreckenberg M (eds), Pedestrian and
instead of the contraction in front of it. By comparing the EvacuationDynamics2008.Berlin,Heidelberg:Springer,pp.529–535.
local density in each scenario, we generalized some common Nan-fang Metropolis Daily (2015). Accessed at: https://www.iqiyi.com/
aspects that need to be avoided in public space design dealing w_19rxvc0zed.html
with mass gatherings. However, the simulation examination is Okada K (2011) Safety Technology for Crowds. Kajima Institute Publishing
still necessary for specific public spaces dealing with specific Co.,Ltd,Tokyo(inJapanese).
crowds to discover the hidden risks. High-density crowds are a PretoriusM,GwynneSandGaleaER(2013)Largecrowdmodeling:ananal-
ysisoftheDuisburgLoveParadeDisaster.FireandMaterials39,301–322.
magnifier for hidden dangers in the urban space. Sometimes,
ShanghaiBundChenYiSquareCrowdAccidentInvestigationCommittee.
with only a few separation facilities and a more proper crowd
(2015).InvestigationreportonShanghaiBundChenYisquarecrowdacci-
management plan, significant losses of life can be avoided. It
dent (in Chinese). Accessed at: http://cpc.people.com.cn/n/2015/0121/
alsomeansthatfatalitiescanhappenbecauseofminorimproper
c64387-26424620.html
design details. SohuNews(2015).Accessedat:http://news.sohu.com/20150102/n407479756.
Thecurrentmodelcannotconsiderthespreadofforceamong shtml
pedestrians in high-density conditions, and this is the main rea- Still GK (2000) Crowd Dynamics. (Ph.D. thesis). University of Warwick,
son why many current models are invalid for high density England.
crowd simulations. In the future study, understanding the pres-
WuW,XiWandXiD(2011)Toreturnthespacetothepublic–landscape
sure inside crowds may be a way to better understand what transformation design of Shanghai Bund waterfront. Chinese Landscape
Architecture 2011(7),22–25(inChinese).
space functions and facilities cities require. Moreover, due to
Xi W and Xu W (2011) Remodeled classic, the centenary Shanghai Bund:
the non-reproducibility and ethical issues regarding crowd acci-
detailedplanoftheurbandesign&siteplanofShanghaiBundwaterfront.
dents, the verification and validation of many crowd accident UrbanismandArchitecture 2011(2),42–45(inChinese).
analyses still need to be improved.
Acknowledgements. This research is partially based on the research con- Yuanyuan Liu is a Ph.D candidate of Urban Planning at Architecture and
ducted as LIU’s collaboration master thesis between Tongji University and Design course in the Graduate School of Engineering at Nagoya Institute
Nagoya Institute of Technology. This research is sponsored by the China of Technology. She graduated from the Architecture and Planning School
Scholarship Council, identification number: 201806260268 and Japan at Shandong Architecture University in 2015 and obtained one
SocietyforthePromotionofScience,KAKENHIGrantNumber:18H03825. ArchitectureandoneEngineeringdegreeinadualdegreeprogrambetween
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press

| 190 |     |     |     |     |     | Yuanyuan Liu | andToshiyuki | Kaneda |
| --- | --- | --- | --- | --- | --- | ------------ | ------------ | ------ |
TongjiUniversityandNagoyaInstituteofTechnologyfrom2016to2018. of Technology. He graduated Planning School at Tokyo Institute of
Her research interests cover the application of planning theories, crowd Technology in 1983andhad thedegreeofEngineeringatTokyoInstitute
dynamictheories,agent-basedsimulation,andmachinelearningtosupport of Technology in 1988. He was the President of Japan Association for
urbanpublicspacedesign,especiallyinhigh-densityscenarios. SimulationandGamingfrom2011to2013.Hisresearch interests include
|     |     |     |     | planning theory, | simulation    | and gaming and urban | system analysis,   | and   |
| --- | --- | --- | --- | ---------------- | ------------- | -------------------- | ------------------ | ----- |
|     |     |     |     | ABM. Especially  | in the recent | two decades, he      | published over two | dozen |
Toshiyuki Kaneda is a professor of Urban Planning at Architecture and agent-basedpedestrianmodelingresearches.
| Design course | in the Graduate School | of Engineering | at Nagoya Institute |     |     |     |     |     |
| ------------- | ---------------------- | -------------- | ------------------- | --- | --- | --- | --- | --- |
https://doi.org/10.1017/S0890060420000049 Published online by Cambridge University Press