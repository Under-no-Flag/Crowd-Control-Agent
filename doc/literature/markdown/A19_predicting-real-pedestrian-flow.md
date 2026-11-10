Predicting Pedestrian Flow: A Methodology and a Proof
of Concept Based on Real-Life Data
Maria Davidich1*, Gerta Ko¨ster2
1CorporateTechnology,SiemensAG,Munich,Bavaria,Germany,2DepartmentofComputerScience,MunichUniversityofAppliedSciences,Munich,Bavaria,Germany
Abstract
Building a reliable predictive model of pedestrian motion is very challenging: Ideally, such models should be based on
observations made in both controlled experiments and in real-world environments. De facto, models are rarely based on
real-worldobservationsduetothelackofavailabledata;instead,theyarelargelybasedonintuitionand,atbest,literature
valuesand laboratoryexperiments. Suchan approach isinsufficient forreliable simulationsofcomplex real-lifescenarios:
Forinstance,ouranalysisofpedestrianmotionundernaturalconditionsatamajorGermanrailwaystationrevealsthatthe
values for free-flow velocities and the flow-density relationship differ significantly from widely used literature values. It is
thus necessary to calibrate and validate the model against relevant real-life data to make it capable of reproducing and
predictingreal-lifescenarios.Inthisworkweaimatconstructingsuchrealisticpedestrianstreamsimulation.Basedonthe
analysisofreal-lifedata,wepresentamethodologythatidentifieskeyparametersandinterdependenciesthatenableusto
properlycalibratethemodel.Thesuccessoftheapproachisdemonstratedforabenchmarkmodel,acellularautomaton.
We show that the proposed approach significantly improves the reliability of the simulation and hence the potential
predictionaccuracy.Thesimulationisvalidatedbycomparingthelocaldensityevolutionofthemeasureddatatothatof
the simulated data. We find that for our model the most sensitive parameters are: the source-target distribution of the
pedestriantrajectories,thescheduleofpedestrianappearancesinthescenarioandthemeanfree-flowvelocity.Ourresults
emphasize theneedfor real-lifedata extraction and analysisto enablepredictive simulations.
Citation:DavidichM,Ko¨sterG(2013)PredictingPedestrianFlow:AMethodologyandaProofofConceptBasedonReal-LifeData.PLoSONE8(12):e83355.
doi:10.1371/journal.pone.0083355
Editor:TobiasPreis,UniversityofWarwick,UnitedKingdom
ReceivedJuly24,2013;AcceptedNovember1,2013;PublishedDecember27,2013
Copyright:(cid:2)2013Davidich,Ko¨ster.Thisisanopen-accessarticledistributedunderthetermsoftheCreativeCommonsAttributionLicense,whichpermits
unrestricteduse,distribution,andreproductioninanymedium,providedtheoriginalauthorandsourcearecredited.
Funding:ThisworkwaspartiallyfundedbytheGermanFederalMinistryofEducationandResearchthroughtheprojectsSinoVE,onprotectionofcritical
infrastructures(GrantNo.13N10094),andMEPKAonmathematicalcharacteristicsofpedestrianstreammodels(GrantNo.17PNT028)(http://www.bmbf.de/en/).
Thefundershadnoroleinstudydesign,datacollectionandanalysis,decisiontopublish,orpreparationofthemanuscript.
CompetingInterests:Dr.MariaDavidichisaSiemensAGemployee.SiemensAGhasprovidedtheclearancetopublishthepaperasitis.Thisdoesnotalterthe
authors’adherencetoallthePLOSONEpoliciesonsharingdataandmaterials.Themethodsdescribedinthefollowingpatentwereusedtoassignsourcesand
targetstopedestriansinthisstudy.However,thepatentisunrelatedtothecoresubjectofthestudy:M.Davidich‘‘Methodanddeviceforassigningsourcesand
sinkstoroutesofindividuals’’EPPatent2,447,882//USPatentApp.13/285,759,2011,Publicationdate2011/10/31.Thisdoesnotaltertheauthors’adherenceto
allthePLOSONEpoliciesonsharingdataandmaterials.
*E-mail:maria.davidich@siemens.com
Introduction reflects the real-life scenario being simulated. An accurate
reproductionofknowndata,withoutbeinganexactproof,would
Anunbrokentrendtourbanizationandagrowingtasteformass indicate that the simulator may be trusted for collecting virtual
eventsareamongthemanyreasonswhyweexperienceverydense experienceorforrealisticpredictions.Totransformabasicmodel
crowdsmoreandmoreoften.Thechallengeistoensuresafetyand into a model capable of reproducing real-life scenarios, it is thus
comfort for people in such situations. Pedestrian stream simula- necessarytocalibrateandvalidatethemodelagainsttherelevant
tions are nowadays considered a means to mitigate risk in dense real-life data.
crowds. Buildings and events can be planned with a focus on A number of pedestrian models have been proposed ranging
safety, making use of virtual experience gained from pedestrian from macroscopic to microscopic simulations [10]. However,
streams simulations [1–7]. With the help of a simulation tool, a constructionofreliablemodelssofarhasbeenhinderedbyalack
trainedusercanrunthroughmultiple‘‘what-if’’scenariostogain of sufficient data from real-life scenarios. Pedestrian motion
experience for situations where it is impossible, uneconomical or models neither always come straight from observations nor are
even unethical to gather real experience [8,9]. Moreover, since rigorously checked against them. Instead most models are
recently pedestrian stream models aim not only at simulating calibrated and validated only against literature values or labora-
‘‘what-if’’ scenarios, but also at short term prediction of real-life tory experiments [11]. They usually focus on a specific phenom-
scenarios.Shorttermsimulationpredictionscouldbeusedtowarn enon such as: deceleration with increasing density according to a
of critical situations suchasdanger ofhighdensities. givenfundamentaldiagram[12],laneformationsinbi-directional
Pedestrianstreamsimulationsareadvantageousonlyifcapable pedestrian flows [13–16], pedestrian dynamics near a bottleneck
ofcorrectlyreproducingpedestrianmotion.Ideally,themodelsfor [17],waitingzones[18],oscillationsofflow-directionatdoors[19]
socialornatural phenomenashould bedevelopedonthebasisof or dynamics within highly dense crowds in [20]. In the very best
observationsgatheredviacontrolledexperimentsandfieldstudies. case models are calibrated and validated against relatively small
Assoonasthebasicmodelisconstructed,oneshouldensurethatit and simple real-life scenarios [21] which in most cases again
PLOSONE | www.plosone.org 1 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
| represent     | some          | single,      | isolated | phenomenon. |               | The           | very few |     |     |     |     |     |     |     |
| ------------- | ------------- | ------------ | -------- | ----------- | ------------- | ------------- | -------- | --- | --- | --- | --- | --- | --- | --- |
| examples      | of simulation | calibration  |          | against     | real-life     | data          | include  |     |     |     |     |     |     |     |
| scenarios     | focused       | on entrances | into     | escalators  |               | [22], queuing | at a     |     |     |     |     |     |     |     |
| train station | [21],         | bottleneck   | gates    | at a        | train station | [23]          | and bi-  |     |     |     |     |     |     |     |
directionalflowinacorridor[24,25].Suchcalibrationapproachis
veryhelpfulandfullyjustifiedwhenoneseekstobetterunderstand
| an isolated | phenomenon. |       | However, |          | one cannot | expect | that     |     |     |     |     |     |     |     |
| ----------- | ----------- | ----- | -------- | -------- | ---------- | ------ | -------- | --- | --- | --- | --- | --- | --- | --- |
| calibration | solely      | based | on an    | isolated | phenomenon |        | would be |     |     |     |     |     |     |     |
sufficienttoreproduceacomplexreal-lifescenario.Here,amore
| holistic attempt | is              | necessary. | The          | authors   | are             | not aware | of any     |     |     |     |     |     |     |     |
| ---------------- | --------------- | ---------- | ------------ | --------- | --------------- | --------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
| publications     | oncomprehensive |            | calibration. |           |                 |           |            |     |     |     |     |     |     |     |
| In this          | paper           | we present | a method     |           | for calibrating |           | a cellular |     |     |     |     |     |     |     |
| automata-based   |                 | simulation | against      | a complex |                 | real-life | scenario   |     |     |     |     |     |     |     |
observedatamajorGermanrailwaystation.Basedonthisreal-life
| scenario    | we also       | examine | the applicability |         | of  | standard    | literature |     |     |     |     |     |     |     |
| ----------- | ------------- | ------- | ----------------- | ------- | --- | ----------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
| suggestions | for free-flow |         | velocity          | values  | and | fundamental | dia-       |     |     |     |     |     |     |     |
| grams. We   | calibrate     | our     | simulation        | against |     | pedestrian  | motion     |     |     |     |     |     |     |     |
parametersextractedfromvideodata.Thesuccessoftheproposed
| approach   | is demonstrated |              | by  | validation | of        | our | calibrated |           |           |                |     |     |                 |     |
| ---------- | --------------- | ------------ | --- | ---------- | --------- | --- | ---------- | --------- | --------- | -------------- | --- | --- | --------------- | --- |
|            |                 |              |     |            |           |     |            | Figure 1. | Schematic | representation |     | of  | the measurement |     |
| simulation | against         | the observed |     | real-life  | scenario. | The | validation |           |           |                |     |     |                 |     |
experiment:Whiteareacorrespondstothevisionfieldcamera
| is performed | by  | comparing | an  | aggregated | quantity | –   | pedestrian |         |        |       |             |        |         |           |
| ------------ | --- | --------- | --- | ---------- | -------- | --- | ---------- | ------- | ------ | ----- | ----------- | ------ | ------- | --------- |
|              |     |           |     |            |          |     |            | mounted | in the | upper | left corner | of the | figure. | There are |
density evolution inthearea ofobservation. platforms on the left side, and obstacles, such as food stalls, in the
This paper is organized as follows: The Results section starts middleandontherightside.
doi:10.1371/journal.pone.0083355.g001
| with an | Scenario and | observational |     | parameters: | a German | railway | station |     |     |     |     |     |     |     |
| ------- | ------------ | ------------- | --- | ----------- | -------- | ------- | ------- | --- | --- | --- | --- | --- | --- | --- |
subsectiononobservationsatamajorGermanrailwaystation.An
|     |     |     |     |     |     |     |     | hypothesis | on normal | distribution | of  | free-flow | velocities | based on |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --------- | ------------ | --- | --------- | ---------- | -------- |
overviewofassumptionsandrestrictionsofthebenchmarkmodel
|          |               |       |                |     |             |     |            | video analysis | data | (Figure | 4, Figure | 5). Our | analysis | shows that, |
| -------- | ------------- | ----- | -------------- | --- | ----------- | --- | ---------- | -------------- | ---- | ------- | --------- | ------- | -------- | ----------- |
| is given | in Simulation | tool. | In Methodology |     | we identify |     | parameters |                |      |         |           |         |          |             |
critical for calibrating simulations and suggest how to feed them the null hypothesis need not be rejected at the 0.5% level
into a simulation model. Then the calibrated benchmark according to the Cramer-van-Mises test (Figure 6, Figure 7).
simulation is compared with measurements in Proof of concept: Strictly speaking, assuming a normal distribution is wrong,
Validation and sensitivity study. The Discussion part summarizes the because we neither allow negative speeds nor speeds above the
results.AttheendtheMaterialsandmethodssectiongivesinsightinto current men’s world record for sprints (which is slightly below
|          |                    |     |         |     |     |     |     | 10m/s). | For the purpose |     | of the simulation, |     | however, | the error |
| -------- | ------------------ | --- | ------- | --- | --- | --- | --- | ------- | --------------- | --- | ------------------ | --- | -------- | --------- |
| thevideo | trackingtechnology |     | weused. |     |     |     |     |         |                 |     |                    |     |          |           |
seemstobeacceptablysmallandweassumeanormaldistribution.
Anotherassumptionconcernsloiterungandslowlymovingpeople.
Results
|     |     |     |     |     |     |     |     | Since it | is difficult | to distinguish | between |     | the two | we exclude |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------------ | -------------- | ------- | --- | ------- | ---------- |
Scenarioandobservationalparameters:aGermanrailway
|         |     |     |     |     |     |     |     | outliers in                                        | ourbenchmark |     | simulation. |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | -------------------------------------------------- | ------------ | --- | ----------- | --- | --- | --- |
| station |     |     |     |     |     |     |     | Weidmannclaimsthatpedestriansontheirwaytoworkinthe |              |     |             |     |     |     |
Ouranalysisofpedestrianmotionisbasedonvideorecordings morning are 0.2m/s slower than on their way home in the
atthemajorGermanrailwaystation.Thevideodatawascollected afternoon[12].Weobservedasimilardifferencebetweenmorning
at the station in the morning (7 a.m.) and in the afternoon and afternoon: In the morning the mean free-flow velocity was
|          |        |             |     |            |     |          |      | 0,9760.1m/s | compared |     | to 1,0460.1 | m/s | in the | afternoon. At |
| -------- | ------ | ----------- | --- | ---------- | --- | -------- | ---- | ----------- | -------- | --- | ----------- | --- | ------ | ------------- |
| (between | 4 p.m. | and 6 p.m.) | on  | a workday. | The | examined | area |             |          |     |             |     |        |               |
thesametime,evenintheafternoon,ourmeasurementsshoweda
coversseveralplatformsandapartofthestation’smainhall.The
videorecordingsshowdifferentscenariosattherailwaystation:A much lower mean free-flow velocity than 1.34m/s generally
| traindepartureandarrivalandpedestriansenteringthemainhall |     |     |     |     |     |     |     | assumed. |     |     |     |     |     |     |
| --------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
and heading towards further destinations such as exits and food To be more precise, in the morning we observed a normal
stalls. In all scenarios bi-directional or multi-directional flow was velocity distribution with the standard deviation of 0.29 m/s
| present.          | Figures1          | and 2show    | a              | schematicpicture |             | of observation |              |     |     |     |     |     |     |     |
| ----------------- | ----------------- | ------------ | -------------- | ---------------- | ----------- | -------------- | ------------ | --- | --- | --- | --- | --- | --- | --- |
| area highlighting |                   | the fact     | that one       | has              | to deal     | with hidden    | areas        |     |     |     |     |     |     |     |
| whenusing         | videorecordings   |              | data.          |                  |             |                |              |     |     |     |     |     |     |     |
| Trajectories      | of                | individual   | pedestrians    |                  | in time     | and            | space were   |     |     |     |     |     |     |     |
| extracted         | from the          | video        | recordings     | and              | then        | analyzed.      | We used      |     |     |     |     |     |     |     |
| partly automated  |                   | video        | tracking       | to extract       |             | pedestrian     | paths,       |     |     |     |     |     |     |     |
| walking           | speeds, schedules |              | of pedestrians |                  | appearances |                | and disap-   |     |     |     |     |     |     |     |
| pearances         | and pedestrian    |              | densities.     | Figure           | 3           | shows          | trajectories |     |     |     |     |     |     |     |
| extracted         | from one          | of the       | video          | recordings.      | The         | topology       | of the       |     |     |     |     |     |     |     |
| area of           | interest,         | the schedule |                | of pedestrians   |             | appearances    | and          |     |     |     |     |     |     |     |
disappearancesandthepathdistributionsarescenario-dependent.
| Walking | speeds | and flow-density |     | dependencies |     | have | a general |     |     |     |     |     |     |     |
| ------- | ------ | ---------------- | --- | ------------ | --- | ---- | --------- | --- | --- | --- | --- | --- | --- | --- |
character andare analyzedindetail below. Figure 2. Snapshot of the observation area from one of the
cameras.Left(A):Entireobservationarea:Thereareplatformsonthe
Distributions of free-flow velocities. In literature it is leftside,obstacles,suchasfoodstalls,inthemiddle,andawallonthe
mostly assumed that free-flow velocities are normally distributed rightside.Right(B):Focusonmovingpedestrians.Forprivacy’ssakethe
[12].Withtheavailabilityofreal-lifemeasurementsitmakessense secondsnapshotwasblurred.
to test the validity of this assumption: Here we test a null- doi:10.1371/journal.pone.0083355.g002
PLOSONE | www.plosone.org 2 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
Figure3.Exampleofarailwaystationscenario.Pedestriantrajectories(darkgraylines)wereextractedfromvideofootage.Green/redpoints
correspondtothefirst/lastdetectedpedestrianpositionsrespectively.Lightgrayrectanglesrepresentobstacles,lavenderareas–possibleentriesand
exits.Rectanglesinthemiddleleadtoescalators.
doi:10.1371/journal.pone.0083355.g003
around the mean of 0.97 m/s. There was only one outlier (a more diverse. We would like to point out that these observations
passengerwithavelocitybelow0.1m/sorabove4.0m/s)among maydependontheculturalbackgroundandthatevenqualitative
the 133 pedestrians with virtually no effect on the statistical results should not be carried over to other scenarios without
| outcome.                                          | In the afternoon | the | free-flow | velocities were | also   | verifying. |     |     |     |     |
| ------------------------------------------------- | ---------------- | --- | --------- | --------------- | ------ | ---------- | --- | --- | --- | --- |
| normallydistributedwiththestandarddeviationof0.51 |                  |     |           |                 | m/sand |            |     |     |     |     |
the mean of 1,04m/s. The situation remained unchanged after Currently prevailing density-flow relationship:
| exclusion | of outliers – 203   | data points | remained     | with the  | mean |             |         |     |     |     |
| --------- | ------------------- | ----------- | ------------ | --------- | ---- | ----------- | ------- | --- | --- | --- |
|           |                     |             |              |           |      | fundamental | diagram |     |     |     |
| free-flow | velocity of 1.10m/s | and         | the standard | deviation | of   |             |         |     |     |     |
Thedensity-flowrelationshipobservedonthevideorecordsalso
0.47 m/s(seeFigure6).Itshouldbenotedthattheoutliersdidnot deviated from the fundamental diagram provided by Weidmann
affect the overall dynamics neither in the morning nor in the which is usually associated with a mean free-flow velocity of
afternoon as they we were only observed in situations with very 1.34 m/s (Figure 8). The maximum difference in flow was
low densities andtherefore did not actas obstacles. 0.4 persons/ms at a density of a little less than 1 persons/m2.
| Compared        | to the benchmark | data           | in [12]   | with the mean | free- |     |     |     |     |     |
| --------------- | ---------------- | -------------- | --------- | ------------- | ----- | --- | --- | --- | --- | --- |
| flow velocity   | of 1.34 m/s      | and a standard | deviation | of 0.26m/s,   |       |     |     |     |     |     |
| the pedestrians | observed         | at the railway | station   | were slower   | and   |     |     |     |     |     |
Figure5.Histogramsoffree-flowvelocitiesat17:26p.m.ata
|     |     |     |     |     |     | German railway        | station. | Only trajectories | with a free      | path in the |
| --- | --- | --- | --- | --- | --- | --------------------- | -------- | ----------------- | ---------------- | ----------- |
|     |     |     |     |     |     | direction of movement | were     | considered.       | Obvious dawdlers | with a      |
Figure 4. Histogram of free-flow velocities at 17:26 p.m. at a velocitybelow0.1m/s and one runnerwith a velocityabove 4.0m/s
German railway station. All detected trajectories with free-path in wereexcludedasoutliers.Thus202samplesremained,resultinginthe
the direction of movement are considered (214 samples). The mean mean free-flow velocity of 1.08m/s and the standard deviation –
| free-flowvelocityis1.04m/sandthestandarddeviationis0.51m/s. |     |     |     |     |     | 0.42m/s. |     |     |     |     |
| ----------------------------------------------------------- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
doi:10.1371/journal.pone.0083355.g004 doi:10.1371/journal.pone.0083355.g005
PLOSONE | www.plosone.org 3 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
Figure6.Quantileplotsoffree-flowvelocitiescomparingthe Figure7.Quantileplotsoffree-flowvelocitiescomparingthe
distribution measured at 17:26 p.m. at a German railway distribution measured at 17:26 p.m. at a German railway
stationtoanormaldistribution.Alldetectedtrajectorieswithfree- stationtoanormaldistribution.Obviousdawdlerswithavelocity
pathinthedirectionofmovementareconsidered(214samples). below0.1m/sandonerunnerwithavelocityabove4.0m/swerealso
doi:10.1371/journal.pone.0083355.g006 excluded.Thus202of214samplesremained.
doi:10.1371/journal.pone.0083355.g007
Unfortunatelyhigherdensitiesdidnotoccurinthatscenario.90%
|                      |     |             |          |        |      |            |        | ansare extremelyreduced, |              |     | andthepedestrianmodel |     |     | isbasedon |
| -------------------- | --- | ----------- | -------- | ------ | ---- | ---------- | ------ | ------------------------ | ------------ | --- | --------------------- | --- | --- | --------- |
| of the measured      |     | data points | were     | within | 0.15 | persons/ms | of the |                          |              |     |                       |     |     |           |
|                      |     |             |          |        |      |            |        | very fewsimple           | assumptions: |     |                       |     |     |           |
| smooth approximation |     | of          | thedata. |        |      |            |        |                          |              |     |                       |     |     |           |
N
|            |         |        |         |            |     |         |            | Pedestrians  | ‘‘know’’    | the       | shortest | path.         | Limited       | vision of    |
| ---------- | ------- | ------ | ------- | ---------- | --- | ------- | ---------- | ------------ | ----------- | --------- | -------- | ------------- | ------------- | ------------ |
| Simulation | tool    |        |         |            |     |         |            |              |             |           |          |               |               |              |
|            |         |        |         |            |     |         |            | pedestrians  | is          | neglected | as well  | as incomplete |               | knowledge of |
| Pedestrian | stream  |        | models. | There      | are | various | models of  |              |             |           |          |               |               |              |
|            |         |        |         |            |     |         |            | the terrain. | Pedestrians |           | move     | from their    | current       | positions    |
| pedestrian | motion, | all of | them    | with their | own | merits  | [17,22,26– |              |             |           |          |               |               |              |
|            |         |        |         |            |     |         |            | towards      | individual  | targets   | along    | shortest      | obstacle-free | path,        |
34]. On www.ped-net.org alone, 65 different tools are listed, not unlesssuch apath isblockedby a fellowpedestrian.
| including | the tool | described | here. | For more | complete |     | surveys we | N    |         |            |           |        |     |               |
| --------- | -------- | --------- | ----- | -------- | -------- | --- | ---------- | ---- | ------- | ---------- | --------- | ------ | --- | ------------- |
|           |          |           |       |          |          |     |            | They | move at | individual | preferred | speeds | –   | the free-flow |
referto[35–39]withdescriptionsofalargenumberofapproaches
|                 |     |                    |     |            |     |     |     | velocities | – as | longas thepathisfree. |     |     |     |     |
| --------------- | --- | ------------------ | --- | ---------- | --- | --- | --- | ---------- | ---- | --------------------- | --- | --- | --- | --- |
| [9,36,40–46]for |     | modelingpedestrian |     | movements. |     |     |     | N          |      |                       |     |     |     |     |
Two particularly well established classes of pedestrian motion Each individual has a needfor private space that depends on
models,cellularautomatonbasedmodels[47–50]andsocialforce his/her current situation. This need is expressed in the
models,[22]bothembracesimilarideas:Bothuseinspirationfrom distances that individuals try to keep from each other. It also
|                  |     |         |      |        |         |           |        | makes | people | keep distances | fromobstaclessuch |     |     | aswalls. |
| ---------------- | --- | ------- | ---- | ------ | ------- | --------- | ------ | ----- | ------ | -------------- | ----------------- | --- | --- | -------- |
| similar physical |     | models, | such | as the | idea of | repulsive | forces | N     |        |                |                   |     |     |          |
between pedestrians to ensure that they keep a distance among Pedestriansdeceleratewhenthelocaldensityintheirdirection
each other. The mathematical formulations, however, are very of movementisincreased.
| different.   | Despite    | the differences, |             | the       | methodology      |            | presented |     |     |     |     |     |     |     |
| ------------ | ---------- | ---------------- | ----------- | --------- | ---------------- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- |
| further is   | suitable   | for both         | classes     | of models | and              | for        | any other |     |     |     |     |     |     |     |
| model that   | is able    | to calibrate     |             | according | to the           | parameters | and       |     |     |     |     |     |     |     |
| measurements | wedescribe |                  | below,      | asfor     | example,[51–53]. |            |           |     |     |     |     |     |     |     |
| Cellular     | automaton  | model            |             |           |                  |            |           |     |     |     |     |     |     |     |
| In this      | section    | we describe      | our         | benchmark |                  | simulation | tool. It  |     |     |     |     |     |     |     |
| has been     | introduced | by               | the authors | and       | by their         | colleagues | in        |     |     |     |     |     |     |     |
earlierpublications[54–56].Hence,werestrictthisdescriptionto
| the minimum | necessary |     | to understand |     | the paper. | Although | the |     |     |     |     |     |     |     |
| ----------- | --------- | --- | ------------- | --- | ---------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
methodologywepresenthereisindependentofthespecificmodel,
comprehendingthemainprinciplesofourmodelhelpstoidentify
howempiricalresultsmayserveasinput.Inparticular,weaimto
| identify     | the data | that     | can be | used   | directly | as input | from      |     |     |     |     |     |     |     |
| ------------ | -------- | -------- | ------ | ------ | -------- | -------- | --------- | --- | --- | --- | --- | --- | --- | --- |
| observations | and      | the data | that   | serves | as a     | basis    | for model |     |     |     |     |     |     |     |
calibration.
| Our goal | is to | construct | a simulation |     | model | that is | capable of |     |     |     |     |     |     |     |
| -------- | ----- | --------- | ------------ | --- | ----- | ------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
reproducingreal-lifescenariosandpreemptivelypredictingcritical
|     |     |     |     |     |     |     |     | Figure 8. | Measured | density-flow |     | relationship |     | at a German |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | -------- | ------------ | --- | ------------ | --- | ----------- |
situations,suchaslifethreateninglocaldensities,fasterthanreal-
|            |        |            |     |               |      |     |           | railway    | station | at 17:26 | p.m. on | a workday |         | compared to   |
| ---------- | ------ | ---------- | --- | ------------- | ---- | --- | --------- | ---------- | ------- | -------- | ------- | --------- | ------- | ------------- |
| time. That | is, it | must build | on  | observational | data | and | allow for |            |         |          |         |           |         |               |
|            |        |            |     |               |      |     |           | Weidmann’s | diagram | (dashed  | line).  | The       | maximum | difference in |
exceptionalcomputationalspeed.Ourbenchmarksimulationtool
flowbetweenWeidmann’sdata(alreadygiveninasmoothform)and
based on acellular automatonfulfills bothrequirements. the measured data was 0.4persons/ms. Densities above 1person/m2
Since we stick to measurable data, many psychological aspects didnotoccur.Thesolidlineisasmoothapproximationofthemeasured
| are neglected | in  | our model. | Differences |     | between | virtual | pedestri- | data. |     |     |     |     |     |     |
| ------------- | --- | ---------- | ----------- | --- | ------- | ------- | --------- | ----- | --- | --- | --- | --- | --- | --- |
doi:10.1371/journal.pone.0083355.g008
PLOSONE | www.plosone.org 4 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
N
All furtherindividuality,suchasageorfitness,iscaptured by note, however, that different approaches could be used for
thepersonal free-flow velocity. constructing thepotential fields [38,60].
N
Clearly, the behavior of pedestrians is strongly simplified with Each virtual person carries around his or her own potential
this approach. This has two major advantages: The number of givenbyaradiallysymmetricfunctionoftypeexp{ExE thatis
inputparametersthatmustbeprocuredfrommeasurementsislow almost zeroa fewcells away fromtheperson.
N
whereas the computational speed of the simulation tool is very Obstacles like walls are assigned positive potentials to make
high. Bothaspects areof extreme practicalimportance. ‘‘people’’ prefer tokeep adistance.
Cellular automaton. As in any cellular automaton model, N
The long–range attracting potential of a target is coded in a
thearea ofobservation isdividedintoa lattice ofcells (Figure9).
floorfieldthatcorrespondstothearrivaltimeofawavefront
Although square cells seem to be the most popular choice, we
travelingwithconstantspeedfromthetargetthroughthespace
preferahexagonalgridforitstwoadditionalnaturaldirectionsof
formed by the obstacles and boundaries of the scenario [55].
movementcomparedtothesquaregrid.Thecelldiameterissetto
This ensures that each pedestrian moves along the shortest
53cm to accommodate an average sized Caucasian male. This
pathtohisorhertargetaslongasthispathisfreefromother
parameter can be adapted to better fit e.g. Asian pedestrians or
pedestrians.
children.Eachcellateachtimestephasoneofthefollowingstates: N
Itisalsopossibletoincludeclumpsofpedestriansinthewayto
either empty or occupied by either a person, an obstacle or a
a target in the computation of the floor field thus adding a
target.
further dynamicaspect tothepotential [55].
Spatial dimensions and topology. Pedestrians move on a
singleplaneoronmultipleplanessuchasfloors.Thisallowsusto
When a virtual person steps ahead heor she selects the empty
consider two spatial dimensions only. Virtual persons enter and
neighbor cell with the steepest descent of the overall potential,
leave the scenario through sources and targets, namely entrances
thereby obstacles and other persons are successfully skirted. The
and exits. Sources and targets have three types of parameters –
repulsivepotentialofafellowpedestrianontheshortestpathleads
their positions, schedules of pedestrian generation/disappearence
toeitherevasion or slowingdown.
and, for the sources, also source-target distributions, that give
Sequential update scheme. Simulation dynamics follows a
probabilitiesforselectingpedestriandestinationswhengenerating
specific kind of sequential update scheme. Each person has an
pedestrians. All these parameters can be taken directly from
individual speed, the free-flow velocity, which he/she tries to
measurements andfed into thesimulation.
achieve – and indeed does achieve when the path is free. The
Potential fields. In many aspects, our model is similar to
value of the free-flow velocity prescribes how often the
other cellular automaton models based on potentials [43,48,57–
corresponding person will bechosen foran update: Ateach time
59]. In particular, we borrow the inspiration for the rules from
step all persons are identified that are allowed to move. Faster
electrostatics: Pedestrians are treated as negatively charged
persons are chosen more often so that on average each person
particles, say electrons. Pedestrians are attracted by positive
moveswiththeirprescribedspeedaslongasthepathisfree.The
charges, such as exits, and repelled by negative charges such, as
positions of the chosen pedestrians are updated in the order of
other pedestrians or obstacles. The forces between pedestrians,
their ‘‘life-time’’ in the simulation – that is, the time that has
targets and obstacles are expressed through suitable scalar
elapsed sincetheir generation.
functions,thepotentials,whicharesummeduptoformanoverall
potentialfield.Wechoosethepotentialdescribedinthefollowing,
Figure9.Cellularautomatonmodel:Pedestriansmovetowardsatargetonhexagonalcellgrid.Persons,targetsandobstaclesoccupy
cells.Positionsareupdatedsequentiallyineachsimulationstepsothatcollisionisimpossible.
doi:10.1371/journal.pone.0083355.g009
PLOSONE | www.plosone.org 5 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
Using the terminology in [57] our model is: microscopic, considered stationary for several prediction periods. On the scale
discrete and deterministic with stochastic aspects, rule-based but ofoursimulationscenario,theycanbeconsideredstationaryfora
potential-driven. fewminutes.Suchparametersoftendependonthetimeofdayor
|     |     |     |     |     |     |     | type of scenario. | We  | recommend |     | to store | typical | values | in a |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --------- | --- | -------- | ------- | ------ | ---- |
Methodology scenario data base and to use them as default starting values for
This section describes our methodology of comprehensive fast andyetaccurate calibration:
| calibration | against | a real-life | scenario. | The | first | step towards | N   |     |     |     |     |     |     |     |
| ----------- | ------- | ----------- | --------- | --- | ----- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
calibrationistoidentifythekeyparametersthatmustbeinputinto The Distribution of free-flow velocities is very often taken from
thesimulationprogram.Intheprevioussectionwehavedescribed literature following Weidmann’s suggestions [12] of a normal
the data required for our benchmark model: positions of sources distributionwiththemeanvelocity1,34m/sandthestandard
|              |        |     |           |               |     |              | deviation | of 0,26 | m/s. In     | Distributions |           | of free-flow | velocities | we  |
| ------------ | ------ | --- | --------- | ------------- | --- | ------------ | --------- | ------- | ----------- | ------------- | --------- | ------------ | ---------- | --- |
| and targets, | shapes | and | positions | of obstacles, |     | a pedestrian |           |         |             |               |           |              |            |     |
|              |        |     |           |               |     |              | described | how     | the results | of our        | free-flow | velocity     | measure-   |     |
appearanceschedule,source-targetdistributions,velocitydistribu-
|     |     |     |     |     |     |     | ments differ | from | literature |     | values | (Figure | 4, Figure | 5). |
| --- | --- | --- | --- | --- | --- | --- | ------------ | ---- | ---------- | --- | ------ | ------- | --------- | --- |
tionsandflow-densitydependency.Someoftheparameters,such
|                 |     |      |               |     |              |          | Therefore, | in contrast | to  | the | usually | assumed | distribution, |     |
| --------------- | --- | ---- | ------------- | --- | ------------ | -------- | ---------- | ----------- | --- | --- | ------- | ------- | ------------- | --- |
| as the location | and | form | of obstacles, | can | be extracted | from the |            |             |     |     |         |         |               |     |
weproposetoextractthedistributionofthefree-flowvelocities
| data sources | and | fed | directly | into the | simulation; | Other |     |     |     |     |     |     |     |     |
| ------------ | --- | --- | -------- | -------- | ----------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
parameters must be estimated by statistically analyzing the data. fromobservationsandtogeneratevirtualpedestrianvelocities
Some input even comes in the form of a function such as the according to the empiric distribution from the last measure-
density-velocity relation. ment. Note, if a scenario contains stairs, escalators or other
Most parameters change with time and must be calibrated at typesofnon-standardplanes,thefree-flowvelocitiesshouldbe
|                     |     |          |             |         |     |                  | measured | additionally | for | these | surfaces. | For | example, | for |
| ------------------- | --- | -------- | ----------- | ------- | --- | ---------------- | -------- | ------------ | --- | ----- | --------- | --- | -------- | --- |
| suitable intervals. |     | Here, we | distinguish | between |     | quasi-stationary |          |              |     |       |           |     |          |     |
stairsandescalatorsupanddownthefree-flowvelocityshould
| and dynamic | parameters:  |        | Dynamic | parameters |                 | change quickly |             |             |     |     |     |     |     |     |
| ----------- | ------------ | ------ | ------- | ---------- | --------------- | -------------- | ----------- | ----------- | --- | --- | --- | --- | --- | --- |
|             |              |        |         |            |                 |                | be measured | separately. |     |     |     |     |     |     |
| and have    | an immediate | strong | impact  | on         | the prediction; | Quasi-         |             |             |     |     |     |     |     |     |
N
stationaryparametersmustbere-calibratedatregularintervalsof Density-flow relation – often Weidmann’s diagram is used as
several prediction periods (whereas stationary input needs to be fundamental diagram to describe the density-flow relation.
adaptedondemandonly).Ingeneral,whatinputsarestationary, However,ourmeasurementssuggestthattherealbehaviorof
quasi-stationaryordynamicdependsonthescenario.Distinguish- pedestriansmaydiffer(Figure8).Therefore,weproposetouse
ingamongdifferentparametertypesisimportantsinceithelpsto
ameasuredflow-densityrelationinstead.Inparticular,todeal
determinehowoftenoneshouldadaptthesimulationwithrespect
|                |         |            |          |               |     |                 | with measured |          | scattered    | values,       | we propose |        | to use a     | smooth |
| -------------- | ------- | ---------- | -------- | ------------- | --- | --------------- | ------------- | -------- | ------------ | ------------- | ---------- | ------ | ------------ | ------ |
| to a certain   | type of | parameter. | In       | the following | we  | describe our    |               |          |              |               |            |        |              |        |
|                |         |            |          |               |     |                 | approximation |          | or piecewise | interpolation |            | of     | the measured |        |
| classification | which   | appears    | suitable | for           | our | railway station |               |          |              |               |            |        |              |        |
|                |         |            |          |               |     |                 | density-flow  | relation | as           | a reference   |            | curve, | or objective |        |
scenario.Still,theprincipleslistedbelowhaveageneralcharacter function, for calibration. This can be achieved robustly with
and canbeapplied tovariousscenarios. standard optimization methods [54,61]. We expect the
The typical duration of a simulated railway station scenario is relationship to be quasi-stationary which is a very desirable
severalminutesandtheclassificationintroducedfurtherisrelated quality to speed up the calibration process: The last set of
tothisduration.Wesuggestconstructinga‘‘basicscenario’’from
|                   |            |      |             |     |               |          | calibrated | parameters   | gives | an          | excellent | starting | position | for    |
| ----------------- | ---------- | ---- | ----------- | --- | ------------- | -------- | ---------- | ------------ | ----- | ----------- | --------- | -------- | -------- | ------ |
| the observations, | and        | then | calibrating | the | more volatile | informa- |            |              |       |             |           |          |          |        |
|                   |            |      |             |     |               |          | the next   | calibration; | thus, | calibration | time      | wouldnot |          | become |
| tion inshorter    | intervals: |      |             |     |               |          |            |              |       |             |           |          |          |        |
anissue.However,theassumptionofquasi-stationarityofthe
N density-flow relationship remains to be further substantiated
Stationaryinput–stationarydatacanbeexpectednottochange
throughmoreextensivemeasurements.Notethatsimilartothe
| over                                                 | a period | of time   | significantly | longer    | than | the scenario  |           |               |            |     |                  |             |              |     |
| ---------------------------------------------------- | -------- | --------- | ------------- | --------- | ---- | ------------- | --------- | ------------- | ---------- | --- | ---------------- | ----------- | ------------ | --- |
|                                                      |          |           |               |           |      |               | case of   | the free-flow | velocity,  |     | the density-flow |             | relationship |     |
| duration.                                            | For      | a railway | station,      | the input | is   | assumed to be |           |               |            |     |                  |             |              |     |
|                                                      |          |           |               |           |      |               | should be | measured      | separately |     | forstairs,       | escalators, | etc.         |     |
| stationaryifitdoesnotchangeinarangefromseveralhours, |          |           |               |           |      |               | N         |               |            |     |                  |             |              |     |
to days, weeks, or even months, etc., – for example, the Distance kept from walls – when moving, pedestrians keep a
locationsofpermanentstructuressuchasplatforms.However, certain distance from obstacles. In [62] movement of a single
|     |     |     |     |     |     |     | person in | the presence | of  | walls | is examined. |     | We propose | to  |
| --- | --- | --- | --- | --- | --- | --- | --------- | ------------ | --- | ----- | ------------ | --- | ---------- | --- |
eventhistypeofdatamustbecheckedinregularandrelatively
|       |           |         |                 |     |        |                | investigate | multiple | trajectories |     | to derive | a distribution |     | of the |
| ----- | --------- | ------- | --------------- | --- | ------ | -------------- | ----------- | -------- | ------------ | --- | --------- | -------------- | --- | ------ |
| short | intervals | because | any alterations |     | in the | infrastructure |             |          |              |     |           |                |     |        |
distanceskepttothewalls.Thisdistributioncanbetakenasa
| may | dramatically | impactthescenario. |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | ------------ | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
N
Topology – the area of observation could be divided into referencecurveaccordingtowhichthesimulationtoolcanbe
walkableandnon-walkableareas.Thelatterincludesobstacles calibrated.Thestatisticaldataonthedistancestowallsinour
|      |              |           |     |           |     |             | video footage | is  | under | investigation |     | at the | moment. | First |
| ---- | ------------ | --------- | --- | --------- | --- | ----------- | ------------- | --- | ----- | ------------- | --- | ------ | ------- | ----- |
| with | their types, | positions |     | and forms | and | areas where |               |     |       |               |     |        |         |       |
observationsindicatethattheinfluencerangeofawallisabout
| pedestrians | are | not allowed | to  | enter, | such as | railway tracks. |     |     |     |     |     |     |     |     |
| ----------- | --- | ----------- | --- | ------ | ------- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
2 m.
| This | data is | fed directly | into | the simulation |     | and can be | N   |     |     |     |     |     |     |     |
| ---- | ------- | ------------ | ---- | -------------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
assumed toremain stationary. Source-target relationship – to direct virtual pedestrians from
N
Positions of sources and targets – the topology also determines sources to targets in a way that fits the scenario, statistical
informationonmappingbetweensourcesandtargetsmustbe
possiblepositionsofsourcesandtargetsforvirtualpedestrians,
|     |     |     |     |     |     |     | extracted | from | video footage, |     | or any | other | type of | suitable |
| --- | --- | --- | --- | --- | --- | --- | --------- | ---- | -------------- | --- | ------ | ----- | ------- | -------- |
thatis,thelocationswherepeoplecomefromandwherethey
|     |     |     |     |     |     |     | sensor. The | analysis | of the | video | data | for our | railway | station |
| --- | --- | --- | --- | --- | --- | --- | ----------- | -------- | ------ | ----- | ---- | ------- | ------- | ------- |
goto.Forarailwaystationthesecanbe:Departureandarrival
|     |     |     |     |     |     |     | suggests | that the | distribution | differs | from | scenario | to  | scenario |
| --- | --- | --- | --- | --- | --- | --- | -------- | -------- | ------------ | ------- | ---- | -------- | --- | -------- |
platforms,entrancesandexists.Again,thisisdirectinputdata
|      |           |             |     |         |          |            | and depends | on  | time, however, |     | usually | it changes |     | on time |
| ---- | --------- | ----------- | --- | ------- | -------- | ---------- | ----------- | --- | -------------- | --- | ------- | ---------- | --- | ------- |
| that | is mostly | stationary. | One | should, | however, | check this |             |     |                |     |         |            |     |         |
information at some regular intervals since entries and exits intervals larger than the simulated period of time. Hence we
can getclosedat any time. propose to re-evaluate the target-source distribution at
|     |     |     |     |     |     |     | relatively | short | intervals | to direct | virtual | pedestrians |     | from |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ----- | --------- | --------- | ------- | ----------- | --- | ---- |
Quasi-stationary input. By quasi-stationary parameters we sources totargets ina waythat fits thescenario.
| mean parameters |     | which gradually |     | change | over time | but can be |     |     |     |     |     |     |     |     |
| --------------- | --- | --------------- | --- | ------ | --------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
PLOSONE | www.plosone.org 6 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
| Dynamic | input. | Dynamic | parameters |     | change | very | quickly |     |     |     |     |     |     |     |
| ------- | ------ | ------- | ---------- | --- | ------ | ---- | ------- | --- | --- | --- | --- | --- | --- | --- |
andthereforedemandconstantrecalibration.Anobviousexample
| are pedestrian | appearances |     | following, | e.g. | train | arrivals. | Neither |     |     |     |     |     |     |     |
| -------------- | ----------- | --- | ---------- | ---- | ----- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- |
arrivaltimesnortrainoccupanciesarepredictablewithprecision,
| so pedestrian       | appearances      |               | are            | volatile.          | Since       | this          | kind of |     |     |     |     |     |     |     |
| ------------------- | ---------------- | ------------- | -------------- | ------------------ | ----------- | ------------- | ------- | --- | --- | --- | --- | --- | --- | --- |
| information         | changes          | every         | few minutes,   |                    | it limits   | the maximum   |         |     |     |     |     |     |     |     |
| span of predictions |                  | intervals     | accordingly.   |                    | A permanent | readjust-     |         |     |     |     |     |     |     |     |
| ment process        | isnecessaryhere. |               |                |                    |             |               |         |     |     |     |     |     |     |     |
| Schedule            | of pedestrian    | appearances   |                | and disappearances |             | – how         | many    |     |     |     |     |     |     |     |
| pedestrians         | per              | second        | appear         | from               | a source?   | How           | many    |     |     |     |     |     |     |     |
| disappear           | at a sink        | or a          | target?        | This data          | is          | necessary     | to feed |     |     |     |     |     |     |     |
| virtual pedestrians |                  | into          | the simulation |                    | and         | remove them   | in      |     |     |     |     |     |     |     |
| accordance          | with             | the scenario. | At             | the same           | time        | this schedule | is      |     |     |     |     |     |     |     |
very volatile. Figure10.Snapshotofasimulatedscenario.Circlescorrespond
|     |     |     |     |     |     |     |     | to pedestrians. | Lines give | contours | of obstacles, |     | sources and | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | ---------- | -------- | ------------- | --- | ----------- | ------- |
locations.Therectanglecoveredbyagrid(lowerleftcorner)showsthe
| Proof of | concept: | validation |     | and sensitivity |     | study |     |     |     |     |     |     |     |     |
| -------- | -------- | ---------- | --- | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
areaofobservation.
In this section we describe the validation of the model by doi:10.1371/journal.pone.0083355.g010
| comparing   | simulation | results     | to       | measurements. |     | We also      | present |         |                    |     |        |            |          |     |
| ----------- | ---------- | ----------- | -------- | ------------- | --- | ------------ | ------- | ------- | ------------------ | --- | ------ | ---------- | -------- | --- |
| the results | of a       | sensitivity | analysis | conducted     |     | to determine | the     |         |                    |     |        |            |          |     |
|             |            |             |          |               |     |              |         | covered | by a grid as shown | in  | Figure | 10. Figure | 11 shows | the |
parameters,whosesmallchangeshaveasignificantimpactonthe
comparisonofdensities(simulatedtomeasured)inatimespanof3
simulation results. For sensitive parameters, accurate measure- minutes: The solid line corresponds to the video footage, the
mentsarecriticalifoneaimsatreproducingreal-lifescenarioand dashed linetothesimulation.
performing predictive simulations. Consider Figure 11: The simulation reproduces the scenario
Validation goal. The goal of validation is to make certain quitewell:Thepedestriandensitypeakoccursattheproperarea
that a model used to describe some complex real system well andtime,andithasthecorrectdurationandorderofmagnitude.
matchesthecharacteristicsofthissystem.Ourbenchmarkmodel However,thesimulationsomewhatoverestimatesthedensity.Part
| was first | validated | with respect | to  | a number | of  | phenomena | and |     |     |     |     |     |     |     |
| --------- | --------- | ------------ | --- | -------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
ofthedifferencecanbeexplainedbytheinfluenceofchance:The
| data from | laboratory | experiments |     | following | the | suggestions | for |            |               |        |        |          |     |          |
| --------- | ---------- | ----------- | --- | --------- | --- | ----------- | --- | ---------- | ------------- | ------ | ------ | -------- | --- | -------- |
|           |            |             |     |           |     |             |     | simulation | is subject to | random | input. | For each | new | seed the |
testsoftheRiMEAvalidationinitiative[63].Thenweconducted
resultsdiffersothatindividualvelocitiesandtrajectoriescannotbe
ourownvalidationtestsdescribedin[61]and[64].Inthissection
expectedtomatch.Onlyastatisticalmatchofmeasurementsand
wedescribethevalidationofourbenchmarkmodelforthereal-life simulation resultsispossible.
railway stationscenario. We also suspect that real pedestrians coordinate their move-
Quantities suitable for comparison. The simplest way to ments better than virtual pedestrians do: Our virtual pedestrians
validate a model against real-life data is to compare video are quite ‘‘short-sighted’’ and take steps to avoid collision only
recordings with simulation visually. This is a valuable plausibility whentheyactually‘‘feel’’ thepotential ofother pedestrians;Real
checktowhichvalidationhasbeenlargelyrestricted[9,65]sofar. pedestrians are more likely to plan ahead. This is a typical
As far as quantitative validation has been attempted in previous disadvantage of so-called greedy algorithms that rely on locally
| investigations,                       | it  | was performed |     | based | on trajectories,   |     | flow or |                                   |     |     |              |     |     |     |
| ------------------------------------- | --- | ------------- | --- | ----- | ------------------ | --- | ------- | --------------------------------- | --- | --- | ------------ | --- | --- | --- |
|                                       |     |               |     |       |                    |     |         | optimal choicestoenablehigh-speed |     |     | simulations. |     |     |     |
| velocity comparisons[24].Here,wewould |     |               |     |       | liketogofurtherand |     |         |                                   |     |     |              |     |     |     |
Theimportantquestioniswhethersuchsystematicoverestima-
identifyquantitiessuitableforforecastingcriticalsituationssuchas
|     |     |     |     |     |     |     |     | tion is acceptable. | In our | case | we are | interested | in a | warning |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------- | ------ | ---- | ------ | ---------- | ---- | ------- |
critical densities. For this, we pick thecrowd density as it evolves system for potentially dangerous densities. Therefore we believe
with time in the area of observation: It can be measured quite that a slight overestimation can be tolerated, whereas any
easily in both, real scenario and its virtual reenactment and is of underestimation wouldrender themodel unusable.
high practical interest since local high densities indicate hot spots Sofarthecomparisonwasrestrictedtoasinglerectangleinthe
where theriskforaccidents iselevated. area of observation. As a next step we look at the whole area of
Comparison of the real-life scenario with the virtual observation.TheresultsarerepresentedinFigure12.Weobserve
reenactment. As soon as adjustments and calibration against that the density magnitudes are very similar for both, the video
measured data have been performed, a predictive simulation can recordings and the calibrated simulation, in the whole area of
bestarted.Thevelocitydistribution,thedensity-flowrelation,the
|               |                |     |                    |     |     |              |         | observation. | The slight density     |      | overestimation |            | at the hot        | spot is  |
| ------------- | -------------- | --- | ------------------ | --- | --- | ------------ | ------- | ------------ | ---------------------- | ---- | -------------- | ---------- | ----------------- | -------- |
| schedule      | of appearances |     | and disappearances |     | of  | pedestrians, | the     |              |                        |      |                |            |                   |          |
|               |                |     |                    |     |     |              |         | also visible | (Figure 12, calibrated |      | simulation).   |            | Most importantly, |          |
| source-target | distribution   |     | and thepositions   |     | and | shapes of    | sources |              |                        |      |                |            |                   |          |
|               |                |     |                    |     |     |              |         | the position | of the density         | peak | in the         | simulation | is very           | close to |
and targets (s. Methodology) were extracted from video recordings the one in the video recordings. In contrast to that, the
and usedasinput. uncalibratedsimulationisnotcapableofreproducingtheobserved
For the model validation we choose the most challenging data. No high densities occur and the small spikes appear
| scenario (see | Figure | 10) where | the | highest | densities | together | with | randomly. |     |     |     |     |     |     |
| ------------- | ------ | --------- | --- | ------- | --------- | -------- | ---- | --------- | --- | --- | --- | --- | --- | --- |
multi-directional flow were observed: A train arrives, passengers Sensitivity analysis. We finally investigate how the uncer-
disembark and walk towards exits. There are also other taintyinourmodelinputaffectsitsoutput:Forwhichparameters
pedestrians walking in the main hall. At first, the pedestrian does a small change cause a significant change in the simulation
densityisrelativelylowuntilthebulkofpassengerspassesthrough results? These sensitive parameters should be measured very
theareaofobservation.Thenthedensitydecreasesagainuntilall
|            |          |          |       |     |     |     |     | carefully   | whereas non-sensitive |     | ones | require | only a | rough |
| ---------- | -------- | -------- | ----- | --- | --- | --- | --- | ----------- | --------------------- | --- | ---- | ------- | ------ | ----- |
| passengers | fromthat | trainare | gone. |     |     |     |     | estimation. |                       |     |      |         |        |       |
To compare the simulation and the data extracted from the We introduce a target function, the fitness, that quantifies the
video recordings let us first look at the density evolution in the precision of our simulation. The higher the fitness the better the
most busy and complicated area in the scenario: the rectangle matchbetween observationandsimulation issupposedtobe.To
PLOSONE | www.plosone.org 7 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
Figure11. Comparisonof densitiesmeasuredonvideofootage(solid line)tosimulateddensities(dashedlines)ontheareaof
observationshowninFig.10.Pedestriansarefedintothescenariowiththesourcetargetdistribution,free-flowvelocitiesandthedensity-flow
relationshipmeasuredatthestartofthescenario.180seconds(3minutes)aresimulated.
doi:10.1371/journal.pone.0083355.g011
calculate the fitness, we cover the scenario area with N pedestrians under natural conditions was very limited [66].
measurementtilesofunitsize1 m61 m.Ineachtilewemeasure Calibrationandvalidationinmanymodelswasmostlyperformed
the distance between the observed and simulated densities by for an isolated phenomenon observed in a controlled experiment
counting the number of pedestrians in each unit tile every two orforarelativesmallobservationareaincaseofreal-lifescenarios
seconds(thetwosecondintervalischoseninaccordancewiththe asin[22]etc.Therefore,thequestionwasopen:Howtocalibrate
observedvelocities).Thefitnessattimetisgivenbytheinverseof andvalidateapedestrianstreamsimulationagainstcomplexreal-
| thesum | overall        | measurementtiles: |          |                 |           |         | lifescenarios? |                 |            |               |            |          |              |
| ------ | -------------- | ----------------- | -------- | --------------- | --------- | ------- | -------------- | --------------- | ---------- | ------------- | ---------- | -------- | ------------ |
|        |                |                   |          |                 |           |         | To answer      | this            | question   | we addressed  |            | a number | of subques-  |
|        |                |                   | PN       |                 |           |         | tions:         |                 |            |               |            |          |              |
|        | Fitness(t)~1=( |                   |          | E(Dk(t){Dk(t)E) |           | ð1Þ     |                |                 |            |               |            |          |              |
|        |                |                   | k~1      | v               | s         |         | N              |                 |            |               |            |          |              |
|        |                |                   |          |                 |           |         | Are standard   |                 | values for | free-flow     | velocities | and      | density-flow |
|        |                |                   |          |                 |           |         | relations      | always          | valid?     |               |            |          |              |
| Here,  | N is the       | number            | of tiles | and Dt(t)       | and Dk(t) | are the | N              |                 |            |               |            |          |              |
|        |                |                   |          |                 | v s       |         |                |                 |            |               |            |          |              |
|        |                |                   |          |                 |           |         | What           | characteristics |            | of pedestrian |            | dynamics | should be    |
pedestriandensitiesobservedonthevideoandinthesimulationat
|                                                          |     |     |     |     |     |     | extracted | fromreal-life   |     | scenario | forsimulation | calibration? |            |
| -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --------- | --------------- | --- | -------- | ------------- | ------------ | ---------- |
| tilekatsampletimet.Overallfitnessisobtainedbysummingover |     |     |     |     |     |     | N         |                 |     |          |               |              |            |
|                                                          |     |     |     |     |     |     | Which     | characteristics |     | have     | a high impact | on           | simulation |
allsamplesintime.Thisapproachquantifieshowcloselythelocal
accuracy?
densitiesinthevideorecordingsandinthesimulationevolve.The
N
calibrated parameters gathered when applying our methodology How to calibrate a simulation based on characteristics of
yieldthebenchmark fitness. pedestrian dynamicsextracted fromvideo recordings?
N
Toconductthesensitivityanalysis,wecomparethefitnessofthe
|            |         |      |         |               |        |         | How tovalidatea |     | model | quantitatively |     | after calibration? |     |
| ---------- | ------- | ---- | ------- | ------------- | ------ | ------- | --------------- | --- | ----- | -------------- | --- | ------------------ | --- |
| simulation | outcome | when | varying | the parameter | values | by 10%. |                 |     |       |                |     |                    |     |
Toanswerthesequestionswefirstanalyzedvideorecordingsof
Figure13illustratestheinfluenceofthecrucialparametersonthe
quality of the match. The source-target distribution seems to be a real-life scenario at a major German railway station. We
the most sensitive parameter and should be measured very providedexperimentalevidencethatpeopleattherailwaystation
precisely for a scenario. Also the schedule of pedestrian walk significantly slower than standard literature suggests [12].
appearances on the scenario and the velocity distribution play a Theseresults support theidea that free-flow velocities depend on
very importantrole forthepredictive power ofthesimulation. the environment [22]. Pedestrians also decelerate more strongly
|            |        |             |     |          |             |         | than Weidmann9s |                | fundamental |                      | diagram  | indicates    | [12]. This    |
| ---------- | ------ | ----------- | --- | -------- | ----------- | ------- | --------------- | -------------- | ----------- | -------------------- | -------- | ------------ | ------------- |
|            |        |             |     |          |             |         | underlines      | the importance |             | of scenario-specific |          | measurements | as            |
| Discussion | and    | Conclusion  |     |          |             |         |                 |                |             |                      |          |              |               |
|            |        |             |     |          |             |         | input data      | and            | calibration | to                   | measured | data,        | especially if |
| Pedestrian | stream | simulations |     | are only | helpful for | gaining |                 |                |             |                      |          |              |               |
|            |        |             |     |          |             |         | predictive      | simulationsare |             | attempted.           |          |              |               |
virtualexperienceandforreal-timepredictionwhentheyareable
|              |     |               |           |           |         |         | Based on | data | extracted | from | video recordings |     | we suggested |
| ------------ | --- | ------------- | --------- | --------- | ------- | ------- | -------- | ---- | --------- | ---- | ---------------- | --- | ------------ |
| to reproduce | the | corresponding | real-life | scenario. | A vital | step to |          |      |           |      |                  |     |              |
andappliedamethodologyformodelcalibrationagainstourreal-
achieve this is calibration and validation of a model against the life scenario. The benchmark model was based on a cellular
real-life scenario. So far, the data on realistic behavior of automaton.Themostimportantaspectsandcharacteristicstaken
Figure 12. Comparison of pedestrian densities extracted from the video recordings with the predictive simulation. Densities are
averagedover6seconds.Snapshotistaken40secondsafteratrainarrival:attimewhenpedestriandensitypeakoccured.
doi:10.1371/journal.pone.0083355.g012
PLOSONE | www.plosone.org 8 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
Figure13.Sensitivityanalysisofparameters.Theinfluenceofparameterdeviationonfitness,i.e.accuracyofsimulation,isevaluated.The
upperbar‘‘Optimalparameters’’correspondstothefitnessreachedwithparametersgatheredbyapplyingtheproposedmethodology.Otherbars
showhowfitnesschangesifaparametervalueisdeviated10%fromoptimalvalue.
doi:10.1371/journal.pone.0083355.g013
intoaccountare:scenariotopology,sourcesandtargetspositions, train passengers should be allowed to disembark when a train
statistical distribution of trajectories between sources and targets, station isalready crowded.
schedule of pedestrian appearances and disappearances (in the Further steps to improve the method can include considering
scenario), distribution of free-flow velocities, prevailing density- group behavior: In our benchmark scenario single commuters
| flow relationship, |     | and distances |     | that pedestrians | keep | from      |              |                |         |                |     |
| ------------------ | --- | ------------- | --- | ---------------- | ---- | --------- | ------------ | -------------- | ------- | -------------- | --- |
|                    |     |               |     |                  |      | dominated | the crowd so | that there was | no need | to incorporate |     |
obstacles. Some of the parameters are direct input parameters groupbehaviorasin[56]and[67].However,ifgroupsarepresent
while others, like the density-flow relationship, are expressed ina crowd, theireffect cannotbe neglected [68].
| through target | functions | forparameter |     | adjustments. |     |     |     |     |     |     |     |
| -------------- | --------- | ------------ | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
We demonstrated that the proposed method significantly Materials and Methods
| improves | the quality | of simulation |     | and the | potential prediction |     |     |     |     |     |     |
| -------- | ----------- | ------------- | --- | ------- | -------------------- | --- | --- | --- | --- | --- | --- |
accuracy: The success of the proposed approach was tested by Data extraction from videos
comparing evolutions of simulated and observed pedestrian Alltrajectorieswereextractedfromthevideorecordingsusinga
densities. The simulation predicts the density evolution correctly, partly automated tool that allowed to ‘‘click’’ positions on the
|                    |     |     |                 |         |         | video recordings. | We analyzed | five recordings | in  | total, each | of  |
| ------------------ | --- | --- | --------------- | ------- | ------- | ----------------- | ----------- | --------------- | --- | ----------- | --- |
| both qualitatively |     | and | quantitatively: | Maximum | density | is                |             |                 |     |             |     |
somewhat overestimated but never underestimated, so that the which had a duration of at least 1.5 minutes. The number of
simulation can be used as a predictive warning system for pedestrians on each recording was about 400. One video
potentiallydangerouslocaldensities.Wealsofoundthatthemost recording was made at 7 a.m. in the morning of a workday,
sensitive parameters are the source-target distribution, the otherrecordingsweremadeintheafternoonbetween4p.m.and6
pedestrianappearancescheduleandthefree-flowvelocities.These p.m., alsoon a workday.
core parameters should be measured with high precision as they Foreachtrajectorydetectedonvideorecordings,itssourceand
strongly influence theaccuracy of thepedestrian simulations. its target were identified: usually the first and the last detectable
|              |     |        |            |              |               | position. Some | meaningful | sources and | targets | may have | been |
| ------------ | --- | ------ | ---------- | ------------ | ------------- | -------------- | ---------- | ----------- | ------- | -------- | ---- |
| The proposed |     | method | is a first | step towards | comprehensive |                |            |             |         |          |      |
calibration and adjustment of simulations to complex real-life obscuredbyobstaclesorhardlyvisiblefromthecameraangle.In
scenarios.Theproofofconceptwithabenchmarksimulationtool such cases we used additional information like the direction of
showsthatshorttermpredictivesimulationsarepossibleaslongas pedestrianmovementtoidentify,forexample,alikelyexit.Based
the crowd is sufficiently dense to allow statistical interpretation. onthisinformationweidentifiedhowlikelyapersoncomingfrom
This also defines the limits of pedestrian simulation: Individual source A is to choose target B thus collecting the source-target
behavior can only be captured and reproduced in a statistical statistics.Alsousingtheextractedtrajectoriesresolvedintime,we
sense. Dangers that are triggered by highly individual behavior wereabletoderivethescheduleofpedestrianappearanceateach
|        |              |     |        |              |              | sourceand | disappearanceat | each target | on thescenario. |     |     |
| ------ | ------------ | --- | ------ | ------------ | ------------ | --------- | --------------- | ----------- | --------------- | --- | --- |
| may be | investigated | as  | far as | their effect | on the crowd | is        |                 |             |                 |     |     |
concerned, but one cannot predict when they occur or whether Trajectoriesthatwerepartiallyobscuredfromthecameraview
they will occur at all. Furthermore, fast changes – sometimes or where the view was distorted by distance were only used to
within seconds – of very sensitive input data, such as pedestrians gathersource-targetstatistics.Detailedanalysesofvelocities,flows
appearance, make clear that longer-term forecasts can only be and distances to walls were conducted exclusively on the visible
understood as possible outcomes among other conceivable and undistorted parts of the trajectories to keep measurement
| scenarios.Theonlyusefulprocedurehereistosimulatescenarios |     |     |     |     |     | errors small. |     |     |     |     |     |
| --------------------------------------------------------- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- |
and observepossibleoutcomes togainvirtual experience. Whiletheprogramsweusedalsointroducederrors,weestimate
Hence, longer term simulations can be seen as valuable that they were small compared to the error committed by
contributions to risk analysis, while short-term simulations have manuallypinningdownthecenterpositionofeachperson’shead
the potential to support immediate decisions on safety issues. For when tracking pedestrian trajectories. We had no cost-effective
example, a short-term prediction could help to decide whether waytosystematicallyinvestigatethiserror.However,wethinkitis
PLOSONE | www.plosone.org 9 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
safe to assume that the head was always correctly identified, but DPA). Usage of such anonymized data is exempt from further
withadeviationfromthecenter.Inthiscase,anerrorinposition regulation underDPAas per 11 (2).
| wouldnotexceed9 | cm–theradiusofacircularapproximationof |     |     |     |                 |     |     |     |
| --------------- | -------------------------------------- | --- | --- | --- | --------------- | --- | --- | --- |
| a human head.   |                                        |     |     |     | Acknowledgments |     |     |     |
WewouldliketothankLevOlkhovichandFlorianWilhelmGeissfortheir
Ethics
support.
Noethicsstatementisrequiredforthiswork.Thevideofootage
| was recorded | by the train | station operator, | Die | Bahn, in |     |     |     |     |
| ------------ | ------------ | ----------------- | --- | -------- | --- | --- | --- | --- |
Author Contributions
| accordance | with 1 6b (1) | of the German         | Data Protection | Act          |           |                               |               |             |
| ---------- | ------------- | --------------------- | --------------- | ------------ | --------- | ----------------------------- | ------------- | ----------- |
|            |               |                       |                 |              | Conceived | and designed the experiments: | MD. Performed | the experi- |
| (DPA) and  | provided to   | us already anonymized |                 | (in very low |           |                               |               |             |
resolutionmakingnopersonalidentificationpossible,13(6)ofthe ments:MD.Analyzedthedata:MDGK.Contributedreagents/materials/
analysistools:MD.Wrotethepaper:MDGK.
References
1. Carsten O, Sherborne D, Rothengatter J (1998) Intelligent trafic signals for 24. Rudloff C, Matyus T, Seer S, Bauer D (2011) Can walking behavior be
pedestrians:evaluationoftrialsinthreecountries.TranspResPartCEmerg predicted? an analysis of the calibration and fit of pedestrian models.
Technol6:213–229. Transportstion Research Record Journal of Transportation Research Board:
| 2. LøvsGG(1998)Modelsofwayfindinginemergencyevacuations.EurJOper |     |     |     |     | 101–109. |     |     |     |
| ---------------------------------------------------------------- | --- | --- | --- | --- | -------- | --- | --- | --- |
Res105:371–389. 25. ZanlungoF,IkedaT,KandaT(2012)Socialnormmodeltoobtainrealistic
3. La¨mmelG,RieserM,NagelK(2008)Bottlenecksandcongestioninevacuation macroscopicvelocityanddensitypedestriandistributions.PLOSONE:e10047,
| scenarios:Amicroscopicevacuationsimulationforlarge-scaledisasters.In:5th |     |     |     |     | volume | =7,number=12. |     |     |
| ------------------------------------------------------------------------ | --- | --- | --- | --- | ------ | ------------- | --- | --- |
26. XiaY,WongSC,ShuCW(2009)Dynamiccontinuumpedestrianflowmodel
| Workshop | on Agents in Trafic | and Transportation | (ATT) | @ Autonomous |     |     |     |     |
| -------- | ------------------- | ------------------ | ----- | ------------ | --- | --- | --- | --- |
AgentsandMultiagentSystems(AAMAS)’08.pp.07–18. withmemoryeffect.PhysRevE79:066113.
4. Rahman K, Ghani NA, Kamil AA, Mustafa A, Chowdhury MAK (2013) 27. GuoRY,HuangHJ(1999)Simulationofpedestrianmovementinmicroscopic
Modelling pedestrian travel time and the design of facilities: A queuing modelswithcontiniousspacerepresentation.TranspResPartCEmergTechnol
| approach.PLOSONE8:e63503. |     |     |     |     | 24:50–61. |     |     |     |
| ------------------------- | --- | --- | --- | --- | --------- | --- | --- | --- |
5. PelechanoN,MalkawiA(2008)Evacuationsimulationmodels:Challengesin 28. HelbingD,MolnarP(1995)Socialforcemodelforpedestriandynamics.Phys
| modeling | high rise building | evacuation with | cellular automata | approaches. | RevE51:4282–4286. |     |     |     |
| -------- | ------------------ | --------------- | ----------------- | ----------- | ----------------- | --- | --- | --- |
AutomationinConstruction17:377–385. 29. HendersonL(1971)Thestatisticsofcrowdfluids.Nature229:381–383.
6. ShiwakotiN,SarviM,RoseG,BurdM(2010)Biologicallyinspiredmodeling 30. HoogendoornSP,BovyPHL(2000)Pedestrianspeeddensityfunctionsusing
approach for collective pedestrian dynamics under emergency conditions. gas-kineticmodelling.In:BovyPHL,ThijsR,editors,Estimatorsoftraveltime
TranspResRec2196:176–184. forroadnetworks.DelftUniversityPress,pp.107–130.
KretzT,GrobeA,HengstS,KautzschL,PohlmannA,etal.(2009)Quickest
| 7. Shiwakoti | N, Sarvi M, Rose | G, Burd M (2011) | Consequence | of turning | 31. |     |     |     |
| ------------ | ---------------- | ---------------- | ----------- | ---------- | --- | --- | --- | --- |
movements in pedestrian crowds during emergency egress. Transp Res Rec pathsinsimulationsofpedestrians.JStatMech03:P03012.
2234:97–104. 32. ChraibiM,WagoumAUK,SchadschneiderA,SeyfriedA(2011)Force-based
8. HaklayM,O’SullivanD,Thurstain-GoodwinM,SchelhornT(2001)‘‘Sogo modelsofpedestriandynamics.NHM6:425–442.
downtown’’: simulating pedestrian movement in town centres. Environ 33. Lakoba TI, Kaup DJ, Finkelstein NM (2005) Modifications of the helbing-
PlannBPlannDes28:343–359. molna´r-farkas-vicseksocialforcemodelforpedestrianevolution.Simulation81:
| 9. Klu¨glF,Rindsfu¨serG(2007)Large-scaleagent-basedpedestriansimulation.In: |     |     |     |     | 339–352. |     |     |     |
| --------------------------------------------------------------------------- | --- | --- | --- | --- | -------- | --- | --- | --- |
MATES.pp.145–156. 34. Yu W, Johansson A (2007) Modeling crowd turbulence by many-particle
10. SeyfriedA,SchadschneiderA(2011)Empiricalresultsforpedestriandynamics simulations.PhysRevE76:046105.
and their implications for modeling. Networks and Heterogeneous Media 6: 35. GwynneS,GaleaE,OwenM,LawrencePJ,FilippidisL(1999)Areviewofthe
545–560. methodologies used in the computer simulation of evacuation from the built
11. SchadschneiderA,EilhardtC,NowakS,WillR(2011)Towardsacalibrationof environment.BuildEnviron34:842–855.
thefloorfieldcellularautomaton.PedestrianandEvacuationDynamics:557– 36. Teknomo K (2006) Application of microscopic pedestrian simulation model.
| 566. |     |     |     |     | TranspResPartFTraficPsycholBehav9:15–27. |     |     |     |
| ---- | --- | --- | --- | --- | ---------------------------------------- | --- | --- | --- |
12. WeidmannU(1993)TransporttechnikderFussga¨nger.90.Zu¨rich:Schriften- 37. ZhengX,ZhongT,LiuM(2009)Modelingcrowdevacuationofabuilding
reihedesIVT. basedonsevenmethodologicalapproaches.BuildEnviron44:437–445.
13. Asano M, Sumalee A, Kuwahara M, Tanaka S (2007) Dynamic cell 38. Yamamoto K, Kokubo S, Nishinari K (2007) Simulation for pedestrian
transmission-basedpedestrian modelwithmultidirectionalflowsand strategic dynamicsbyreal-codedcellularautomata(RCA).PhysicaA379:654–660.
routechoices.TranspResRec2039:42–49. 39. AsanoM,IryoT,KuwaharaM(2010)Microscopicpedestriansimulationmodel
14. HoogendoornS,DaamenW(2005)Self-organizationinpedestrianflow.Trafic combined with a tactical model for route choice behaviour. Transp Res
| andGranularFlow3(4):373–382. |     |     |     |     | PartCEmergTechnol18:842–855. |     |     |     |
| ---------------------------- | --- | --- | --- | --- | ---------------------------- | --- | --- | --- |
15. JiangY,WongS,ZhangP,LiuR,DuanY,etal.(2012)Numericalsimulationof 40. AntoniniG,BierlaireM,WeberM(2006)Discretechoicemodelsofpedestrian
acontinuummodelforbi-directionalpedestrianflow.ApplMathComput218: walkingbehavior.TranspResPartBMethodol40:667–687.
6135–6143. 41. Batty M,DesyllasJ,DuxburyE,Batty M, Desyllas J,etal. (2003)Safety in
16. XiongT,ZhangP,WongS,ShuC,ZhangM(2011)Macroscopicapproachto numbers?Modellingcrowdsanddesigningcontrolforthenottinghillcarnival.
thelaneformationphenomenoninpedestriancounterflow.ChinesePhysLett UrbanStud40:1573–1590.
28:108901. 42. Funge J (1999) Representing knowledge within the situation calculus using
17. Kretz T, Gru¨nebohm A, Kaufman M, Mazur F, Schreckenberg M (2006) interval-valuedepistemicfluents.ReliableComputing5:35–61.
Experimental study of pedestrian counterflow in a corridor. J Stat Mech: 43. Klu¨pfel HL (2003) A Cellular Automaton Model for Crowd Movement and
P10001. EgressSimulation.Dissertation,UniversityDuisburg-Essen.
18. DavidichM,GeissF,MayerHG,PfaffngerA,RoyerC(2013)Waitingzonesfor 44. LernerA,ChrysanthouY,LischinskiD(2007)Crowdsbyexample.Comput
| realisticmodellingofpedestriandynamics:Acasestudyusingtwomajorgerman |     |     |     |     | GraphForum26:655–664. |     |     |     |
| -------------------------------------------------------------------- | --- | --- | --- | --- | --------------------- | --- | --- | --- |
railwaystationsasexamples.TranspResPartCEmergTechnol:Inpress. 45. RobinT,AntoniniG,BierlaireM,CruzJ(2009)Specification,estimationand
19. Helbing D, Molnar P, Farkas I, Bolay K (2001) Self-organizing pedestrian validationofapedestrianwalkingbehaviormodel.TranspResPartBMethodol
| movement.EnvironPlannBPlannDes28:361–383. |     |     |     |     | 43:36–56. |     |     |     |
| ----------------------------------------- | --- | --- | --- | --- | --------- | --- | --- | --- |
20. HelbingD,JohanssonA,Al-AbideenHZ(2007)Dynamicsofcrowddisasters: 46. Sud A, Andersen E, Curtis S, Lin MC, Manocha D (2008) Real-time path
Anempiricalstudy.PhyslRevE75:046109. planningindynamicvirtualenvironmentsusingmultiagentnavigationgraphs.
21. BerrouJ,BeechamJ,QuagliaP,KagarlisM,GerodimosA(2007)Calibration IEEETransVisComputGraph14:526–538.
andvalidationofthelegionsimulationmodelusingempiricaldata.Pedestrian 47. BlueVJ,AdlerJL(2001)Cellularautomatamicrosimulationformodelingbi-
andevacuationdynamics2005:167–181. directionalpedestrianwalkways.TranspResPartBMethodol35:293–312.
22. Johansson A, Helbing D, Shukla PK (2007) Specification of the social force 48. Burstedde C, Klauck K, Schadschneider A, Zittartz J (2001) Simulation of
pedestrian model by evolutionary adjustment to video tracking data. Adv pedestrian dynamics using a two-dimensional cellular automaton. Physica A
| ComplexSyst10:271–288. |     |     |     |     | 295:507–525. |     |     |     |
| ---------------------- | --- | --- | --- | --- | ------------ | --- | --- | --- |
23. HoogendoornS,DaamenW(2004)Designassessmentoflisbontransferstations 49. LachapelleA,WolframMT(2011)Onameanfieldgameapproachmodeling
using microscopic pedestrian simulation. In: Computers in railways IX congestionandaversioninpedestriancrowds.TranspResPartBMethodol15:
| (CongressProceedingsofCompRail2004).pp.135–147. |     |     |     |     | 1572–1589. |     |     |     |
| ----------------------------------------------- | --- | --- | --- | --- | ---------- | --- | --- | --- |
PLOSONE | www.plosone.org 10 December2013 | Volume 8 | Issue 12 | e83355

PredictingPedestrianFlowBasedonReal-LifeData
50. Nagel K, Schreckenberg M (1992) A cellular automaton model for freeway 60. DijkstraEW(1959)Anoteontwoproblemsinconnexionwithgraphs.Numer
trafic.JournaldePhysiqueI2:2221–2229.
Math1:269–271.
51. Seitz M, Ko¨ster G (2012) Natural discretization of pedestrian movement in 61. Davidich M, Ko¨ster G (2012) Towards automatic and robust adjustment of
continuousspace.PhysRevE86:046108. humanbehavioralparametersinapedestrianstreammodeltomeasureddata.
52. LangstonPA,MaslingR,AsmarBN(2006)Crowddynamicsdiscreteelement
SafSci50:1253–1260.
multi-circlemodel.SafSci44:395–417. 62. SchadschneiderA,EilhardtC,NowakS,WillR(2010)Towardsacalibrationof
| 53. Singh H, | Arter R, Dodd | L, Langston P, Lester | E, et | al. (2009) Modelling |     |     |     |     |     |     |
| ------------ | ------------- | --------------------- | ----- | -------------------- | --- | --- | --- | --- | --- | --- |
thefloorfieldcellularautomaton.PedestrianandEvacuationDynamics2012:
| subgroupbehaviourincrowddynamicsDEMsimulation.ApplMathModel33: |     |     |     |     |     | 557–566. |     |     |     |     |
| -------------------------------------------------------------- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
4408–4423. 63. RogschC(2012)Rimea-awaytodefineastandardforevacuationcalculations.
| 54. Davidich | M, Ko¨ster G (2010) | Towards automatic | and robust | adjustment | of  |     |     |     |     |     |
| ------------ | ------------------- | ----------------- | ---------- | ---------- | --- | --- | --- | --- | --- | --- |
PedestrianandEvacuationDynamics2012:Inpress.
humanbehavioralparametersinapedestrianstreammodeltomeasureddata. 64. Koester G, Treml F, Seitz M, Klein W (2012) Validation of crowd models
PedestrianandEvacuationDynamics2010:537–547.
includingsocialgroups.PedestrianandEvacuationDynamics2012:Inpress.
| 55. Hartmann | D (2010) Adaptive | pedestrian | dynamics based | on geodesics. |     |              |                      |             |            |                  |
| ------------ | ----------------- | ---------- | -------------- | ------------- | --- | ------------ | -------------------- | ----------- | ---------- | ---------------- |
|              |                   |            |                |               |     | 65. Butenuth | M, Burkert F, Kneidl | A, Borrmann | A, Schmidt | F, et al. (2011) |
NewJPhys12:043032. Integrating pedestrian simulation, tracking and event detection for crowd
56. Ko¨sterG,SeitzM,TremlF,HartmannD,KleinW(2011)Onmodellingthe
|     |     |     |     |     |     | analysis. | In: to appear in Proceedings | of 1st | IEEE Workshop | on Modeling, |
| --- | --- | --- | --- | --- | --- | --------- | ---------------------------- | ------ | ------------- | ------------ |
influenceofgroupformationsinacrowd.ContemporarySocialScience6:397–
| 414. |     |     |     |     |     | SimulationandVisualAnalysisofLargeCrowds.pp.150–157. |                 |                    |               |            |
| ---- | --- | --- | --- | --- | --- | ---------------------------------------------------- | --------------- | ------------------ | ------------- | ---------- |
|      |     |     |     |     |     | 66. Gonzalez                                         | MC, Hidalgo CA, | Barabasi AL (2008) | Understanding | individual |
57. SchadschneiderA,KlingschW,KluepfelH,KretzT,RogschC,etal.(2009)
humanmobilitypatterns.NatureLetters453:779–782.
Evacuationdynamics:Empiricalresults,modelingandapplications.Encyclope-
diaofComplexityandSystemsScience:3142–3176. 67. MoussaidM,PerozoN,GarnierS,HelbingD,TheraulazG(2010)Thewalking
behaviourofpedestriansocialgroupsanditsimpactoncrowddynamics.PLOS
| 58. Hamacher                                                     | HW, Tjandra | SA (2002) Mathematical | Modelling | of Evacuation |     |              |     |     |     |     |
| ---------------------------------------------------------------- | ----------- | ---------------------- | --------- | ------------- | --- | ------------ | --- | --- | --- | --- |
| Problems-AStateoftheArt.PedestrianandEvacuationDynamics2002:227– |             |                        |           |               |     | ONE5:e10047. |     |     |     |     |
266. 68. Moussaid M, Helbing D, Garnier S, Johansson A, Combe M, et al. (2009)
Experimentalstudyofthebehaviouralmechanismsunderlyingself-organization
| 59. Kinkeldey | C, Rose M (2003) | Fusˇga¨ngersimulation | auf der | basis rechseckiger |     |     |     |     |     |     |
| ------------- | ---------------- | --------------------- | ------- | ------------------ | --- | --- | --- | --- | --- | --- |
zellularer automaten. In: Kaapke K, Wulf A, editors, Forum Bauinformatik inhumancrowds.ProcBiolSci276:2755–2762.
2003:JungeWissenschaftlerforschen,Aachen:ShakerVerlag.pp.77–87.
PLOSONE | www.plosone.org 11 December2013 | Volume 8 | Issue 12 | e83355