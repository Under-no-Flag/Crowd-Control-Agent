MOTSynth: How Can Synthetic Data Help Pedestrian Detection and Tracking?
MatteoFabbri1,3 GuillemBraso´2 GianlucaMaugeri1 OrcunCetintas2 RiccardoGasparini1,3
Aljos˘aOs˘ep2 SimoneCalderara1 LauraLeal-Taixe´2 RitaCucchiara1
1UniversityofModenaandReggioEmilia,Italy 2TechnicalUniversityofMunich,Germany
1 2
{firstname.lastname}@unimore.it {firstname.lastname}@tum.de
3GoatAIS.r.l.
3
{firstname.lastname}@goatai.it
Figure 1: We propose MOTSynth, a large and diverse dataset for pedestrian detection, re-identification and multi-object
tracking. Duetohighdiversity,weareabletoobtainstate-of-theartperformancebytrainingmodelssolelyonsyntheticdata.
Abstract standing research history, with applications ranging from
autonomous driving to visual surveillance. Since the ad-
Deep learning-based methods for video pedestrian de- ventofdeeplearning,thecommunityhasbeeninvestigating
tectionandtrackingrequirelargevolumesoftrainingdata howtoeffectivelyleverageneuralnetworks[41,45,54,69,
toachievegoodperformance. However,dataacquisitionin 13, 65, 42, 25, 75, 6, 10, 78, 80, 38] to advance the field.
crowdedpublicenvironmentsraisesdataprivacyconcerns However, all these approaches are data-hungry, and data
–wearenotallowedtosimplyrecordandstoredatawith- collectionandlabelingarenotoriouslydifficultandexpen-
out the explicit consent of all participants. Furthermore, sive. Moreover, datasetcollectioninpublicenvironments1
the annotation of such data for computer vision applica- raises privacy concerns. In fact, European Union already
tions usually requires a substantial amount of manual ef- passed privacy-protecting laws such as General Data Pro-
fort, especiallyinthevideodomain. Labelinginstancesof tectionRegulations(GDPR[2])toprotecttheprivacyofits
pedestriansinhighlycrowdedscenarioscanbechallenging citizensthatprohibittheacquisitionofpersonalvisualdata
evenforhumanannotatorsandmayintroduceerrorsinthe without authorization; ethical issues regarding privacy are
trainingdata. Inthispaper,westudyhowwecanadvance alsocriticalintheUS,wheredatasetsfortrainingpersonre-
differentaspectsofmulti-persontrackingusingsolelysyn- identificationmodulessuchasDukeMTMC[62]weretaken
thetic data. To this end, we generate MOTSynth, a large, offlineduetoprivacyconcerns[33].
highly diverse synthetic dataset for object detection and A possible solution for the aforementioned issues is to
tracking using a rendering game engine. Our experiments employvirtualworlds. Thecommunityhasalreadyrecog-
showthatMOTSynthcanbeusedasareplacementforreal nized the potential of synthetic data, successfully used for
dataontaskssuchaspedestriandetection,re-identification, benchmarking[44]ortocompensateforthelackoftraining
segmentation,andtracking. data[3,9]. Tothebestofourknowledge, sofar, synthetic
data could fully replace recorded data only for low-level
taskssuchasopticalflowestimation[21]. Forhigher-level
1.Introduction tasks, such as object detection, tracking and segmentation,
Objectdetectionandtrackingincrowdedreal-worldsce- 1Crowded public scenes are especially difficult to record during the
narios are challenging and difficult problems with long- COVID-19pandemic.
110849

existingmethodsusuallyneedmixedsyntheticandrealdata 2.RelatedWork
| and employ | alternate | training |     | scheme | [3] | or domain | adap- |          |     |          |        |           |        |        |
| ---------- | --------- | -------- | --- | ------ | --- | --------- | ----- | -------- | --- | -------- | ------ | --------- | ------ | ------ |
|            |           |          |     |        |     |           |       | Advances | in  | computer | vision | have been | driven | by the |
tation[9]andrandomization[72]techniques.
|         |        |        |           |     |             |           |     | constant | growth | of available | datasets |       | and benchmarks, |       |
| ------- | ------ | ------ | --------- | --- | ----------- | --------- | --- | -------- | ------ | ------------ | -------- | ----- | --------------- | ----- |
| In this | paper, | we aim | to answer | a   | challenging | question: |     |          |        |              |          |       |                 |       |
|         |        |        |           |     |             |           |     | such as  | Pascal | VOC [22],    | ImageNet | [64], | COCO            | [49], |
Canweadvancestate-of-the-artmethodsinpedestriande-
CityScapes[15]andMOTChallenge[18].
| tectionandtrackingusingonlysyntheticdata? |           |     |         |           |         | Tothisend, |        |              |          |        |     |          |               |     |
| ----------------------------------------- | --------- | --- | ------- | --------- | ------- | ---------- | ------ | ------------ | -------- | ------ | --- | -------- | ------------- | --- |
|                                           |           |     |         |           |         |            |        | Multi-object | tracking | (MOT). |     | In terms | of autonomous |     |
| we created                                | MOTSynth, |     | a large | synthetic | dataset | for        | pedes- |              |          |        |     |          |               |     |
triandetection,tracking,andsegmentation,designedtore- driving, the pioneering MOT benchmark is the KITTI
place recorded data. MOTSynth comes in a bundle with benchmark [28] that provides labels for object detection
temporallyconsistentboundingboxesandinstancesegmen- and tracking in the form of bounding boxes and segmen-
tation labels, pose occlusion information, and depth maps. tation masks [75]. However, sequences were collected in
|          |        |       |          |               |     |          |      | a single | city in | clear weather | conditions |     | from | a camera |
| -------- | ------ | ----- | -------- | ------------- | --- | -------- | ---- | -------- | ------- | ------------- | ---------- | --- | ---- | -------- |
| As shown | in the | field | of robot | reinforcement |     | learning | [72] |          |         |               |            |     |      |          |
andvision[73],syntheticdatasetsshouldsignificantlyvary mounted on a car. The recently proposed BDD100k [81]
in terms of lighting, pose, and textures to ensure that the covers over 100K videos with high geographic, environ-
neural network learns all invariances present in the real mental, and weather diversity. Several recent automotive
world. Based on these insights, we generate a large and tracking datasets and benchmarks are LiDAR-centric, pro-
|     |     |     |     |     |     |     |     | viding labels | in  | form of | 3D bounding | boxes | [12, | 57, 70]. |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------- | ----------- | ----- | ---- | -------- |
diversedatasetthatvariesintermsofenvironments,camera
viewpoints, object textures, lighting conditions, weather, TherecentlyproposedTAOdataset[17]providesbounding
seasonalchanges,andobjectidentities(seeFig.1). Ourex- boxlabelsforover800objectclasses.
perimentalevaluationconfirmsthatdiversityplaysapivotal Visual surveillance centric datasets focus on crowded
roleinbridgingthesynthetic-to-realgap. scenarios where pedestrians are interacting and often oc-
|     |            |     |           |       |     |          |     | cluding each | other. | MOTChallenge |     | [18] | benchmark | suite |
| --- | ---------- | --- | --------- | ----- | --- | -------- | --- | ------------ | ------ | ------------ | --- | ---- | --------- | ----- |
| The | main focus | of  | our study | is on | how | MOTSynth | can |              |        |              |     |      |           |       |
help us to advance pedestrian detection, re-identification, playedapivotalroleinbenchmarkingmulti-objecttracking
methodsandprovidingconsistentlylabeledcrowdedtrack-
| and tracking | by  | studying | how | different |     | aspects | of these |     |     |     |     |     |     |     |
| ------------ | --- | -------- | --- | --------- | --- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- |
tasks can benefit from our data. To this end, we first ing sequences. In particular, MOT17 [54] provides chal-
|               |                  |     |        |     |                |     |        | lenging sequences                 |     | of crowded | urban | scenes,           | capturing | se- |
| ------------- | ---------------- | --- | ------ | --- | -------------- | --- | ------ | --------------------------------- | --- | ---------- | ----- | ----------------- | --------- | --- |
| train several | state-of-the-art |     | models |     | for pedestrian |     | detec- |                                   |     |            |       |                   |           |     |
|               |                  |     |        |     |                |     |        | vereocclusionsandscalevariations. |     |            |       | MOTS[75]Thelatest |           |     |
tion,segmentation,re-identification,frame-to-frameregres-
sion and association on synthetic data and evaluate their release,MOT20[19]pushesthelimitsbyprovidinglabeled
|             |     |                |     |            |     |          |         | sequencescapturedinextremelydensescenarios. |     |     |     |     |     | Interms |
| ----------- | --- | -------------- | --- | ---------- | --- | -------- | ------- | ------------------------------------------- | --- | --- | --- | --- | --- | ------- |
| performance | on  | the real-world |     | pedestrian |     | tracking | dataset |                                             |     |     |     |     |     |         |
MOTChallenge [18]. Our experiments show that mod- of car surveillance, UA-DETRAC [77] consists of 100 se-
|              |     |           |      |            |      |               |     | quences | recorded | from a | high viewpoint |     | with | the goal of |
| ------------ | --- | --------- | ---- | ---------- | ---- | ------------- | --- | ------- | -------- | ------ | -------------- | --- | ---- | ----------- |
| els, trained | on  | synthetic | data | are on-par | with | state-of-the- |     |         |          |        |                |     |      |             |
vehicletracking.
| art on MOTChallenge |     |     | MOT17&MOT20, |     |     | while extremely |     |     |     |     |     |     |     |     |
| ------------------- | --- | --- | ------------ | --- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
crowdedMOT20stillrequirefine-tuning. Second,weshow Object tracking is deeply entwined with person re-
|            |           |          |     |          |     |              |     | identification | (ReID), | as  | several | state-of-the-art |     | tracking |
| ---------- | --------- | -------- | --- | -------- | --- | ------------ | --- | -------------- | ------- | --- | ------- | ---------------- | --- | -------- |
| that prior | synthetic | datasets |     | [24, 43] | are | not suitable | for |                |         |     |         |                  |     |          |
bridgingthesynth-to-realgapforthetaskofpedestriande- methods [6, 10] rely on learned ReID features. Since
tectionandtracking. Moreover, weconfirmthatthediver- DukeMTMC dataset was taken offline due to privacy con-
cerns[33],themostcommonlyusedReIDdatasetsareMar-
sityinMOTSynthisakeyforbridgingthisgap–andisfar
moreimportantthanthesheeramountofdata.Inadditionto ket1501 [83] and CUHK03 [47]. With this work, we aim
|     |     |     |     |     |     |     |     | to replace | recorded | data | for training | object | detection, | re- |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | ---- | ------------ | ------ | ---------- | --- |
athoroughexperimentalanalysis,MOTSynthalsoopensthe
doortofutureresearchonhowdifferentcomponents, such identification,andtrackingwithsyntheticdata.
| as depth | and human | pose, | can | be used | to  | advance | multi- |           |           |      |            |         |     |           |
| -------- | --------- | ----- | --- | ------- | --- | ------- | ------ | --------- | --------- | ---- | ---------- | ------- | --- | --------- |
|          |           |       |     |         |     |         |        | Synthetic | datasets. | Data | collection | usually |     | demands a |
objecttrackinginawell-controlledenvironment. tremendousamountofmanualwork. Asmoredataiscon-
To summarize, the main contributions of this paper are stantly required to train ever-growing models, the cost of
the following: (i) we open source the largest synthetic labeling such datasets is becoming prohibitive. This bur-
datasetforpedestriandetectionandtrackingwithmorethan den can either limit the quality or the quantity of avail-
1.3milliondenselyannotatedframesand40millionpedes- able data and hinder progress. A possible solution to
trianinstances;(ii)weshowthatsuchadiversedatasetcan the aforementioned problems is to employ virtual worlds.
be a complete substitute for real-world data for high-level Such simulated environments have been successfully ap-
tasks such as pedestrian detection and tracking in several plied to low-level tasks, such as feature descriptor com-
scenarios,aswellasre-identificationandtrackingwithseg- putation [40], visual odometry [30, 32, 82, 60], optical
mentation; (iii) we provide a comprehensive analysis on flow estimation [5, 11, 60, 52, 44, 53] and depth esti-
howsuchsyntheticworldscanbeusedtoadvancethestate- mation [44, 53]. Simulated worlds have also been re-
of-the-artinpedestriantrackinganddetection. centlyutilizedforhigher-leveltaskslikesemanticsegmen-
10850

|     | (a)Boundingboxesandpose |     |     |     |     | (b)Segmentationmasks |     |     |     |     | (c)Depthmaps |     |     |
| --- | ----------------------- | --- | --- | --- | --- | -------------------- | --- | --- | --- | --- | ------------ | --- | --- |
Figure 2: MOTSynth labels. From left to right: bounding boxes and pose, instance segmentation masks, and depth. Best
viewedonscreen.
tation [74, 31, 63, 37, 60, 44, 61, 43], multi-object track- We relied on the collision avoidance algorithm to obtain
ing[27,24,71,36],handtracking[67],humanposeestima- natural pedestrian behavior for each agent. For this step,
tion[68,24,29,23],pedestrianandcardetection[51,3,39], we utilized the mod proposed in [24] in order to optimize
and as virtual environments for robot reinforcement learn- the process. The screenplay generation was the only man-
ing [72]. The aforementioned works mainly leverage syn- ualprocedureinthecreationofMOTSynthandtookintotal
theticdataforevaluationinscenarioswherepreciseground- only16hours.Toobtaindiverseactors,werandomlyvaried
truth data is difficult to obtain [44] or as means for pre- generativeattributesof579pedestrianmodels,providedby
trainingdata-hungrydeeplearningmodels. However,apart the GTA-V game, e.g., different clothes, backpacks, bags,
from optical flow [21], none of those attempts of using masks, hair and beard styles, yielding over 9,519 unique
simulated environments was able to replace manually la- pedestrianidentitiesintotal. Thus,ourgeneratedpedestri-
beled data completely. In contrast, we focus on bridging ansaresuitablefortrainingReIDmodels. Wemanuallyset
the synth-to-real gap for pedestrian detection, ReID, and 256 screenplays and combined them with 128 screenplays
tracking and perform a thorough analysis of the effect of from[24]2,totalling384screenplays.
| theamountoftrainingdatavs. |     |     |     | diversity. |     |     |               |                                         |     |            |           |       |        |
| -------------------------- | --- | --- | --- | ---------- | --- | --- | ------------- | --------------------------------------- | --- | ---------- | --------- | ----- | ------ |
|                            |     |     |     |            |     |     | Rendering.    | Aftersettingupscreenplays,wecansimulate |     |            |           |       |        |
|                            |     |     |     |            |     |     | virtual world | dynamics                                |     | and render | different | views | of the |
3.MOTSynthDataset
|     |     |     |     |     |     |     | simulated | environments. |     | To obtain | as  | diverse renderings |     |
| --- | --- | --- | --- | --- | --- | --- | --------- | ------------- | --- | --------- | --- | ------------------ | --- |
MOTSynth is a large, synthetic dataset specifically de- as possible, we randomized weather conditions and day-
|        |     |                 |     |                |            |        | timeoftherecordings. |     | Weatherconditionscapturedonour |     |     |     |     |
| ------ | --- | --------------- | --- | -------------- | ---------- | ------ | -------------------- | --- | ------------------------------ | --- | --- | --- | --- |
| signed | for | training models |     | for pedestrian | detection, | track- |                      |     |                                |     |     |     |     |
ing and segmentation. In the following, we detail the datasetareclear,extrasunny,cloudy,overcast,rainy,thun-
datasetgenerationprocess(Sec.3.1)andperformstatistical der, smog, foggy, and blizzard. We recorded each screen-
|                    |     |            |     |                  |     |           | play twice,                           | one | during the | day  | and one | during the     | night, |
| ------------------ | --- | ---------- | --- | ---------------- | --- | --------- | ------------------------------------- | --- | ---------- | ---- | ------- | -------------- | ------ |
| analysis           | and | comparison | to  | other real-world | and | synthetic |                                       |     |            |      |         |                |        |
| datasets(Sec.3.2). |     |            |     |                  |     |           | totaling768generateddiversesequences. |     |            |      |         |                |        |
|                    |     |            |     |                  |     |           | Label generation.                     |     | Every      | clip | comes   | with a precise | 3D     |
3.1.DatasetGeneration
|     |     |     |     |     |     |     | annotation | of visible | and | occluded | body | parts, temporally |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | -------- | ---- | ----------------- | --- |
To generate MOTSynth, we follow prior work [60, 43, consistent 2D bounding boxes and segmentation mask la-
24] and we utilize Grand Theft Auto V (GTA-V) video- belsforpedestrians,anddepthmaps(seeFig.2). Whilewe
game,whichsimulatesacityanditsinhabitantsinathree- donotexploitdepthmapsinthiswork,thesearecuesoften
dimensionalworld.Moreprecisely,weutilizedScriptHook usedinMOT[46,56,36,50].Hence,webelievetheycanbe
Vlibrary[1] usedtofurtheradvancethefield. Intermsofcompleteness,
|                       |     |     |                               |     |     |     | MOTSynth | exceeds | any | other dataset | in  | terms of scenario |     |
| --------------------- | --- | --- | ----------------------------- | --- | --- | --- | -------- | ------- | --- | ------------- | --- | ----------------- | --- |
| Settingupscreenplays. |     |     | Thefirstpartofrecordinggener- |     |     |     |          |         |     |               |     |                   |     |
variability,numberofentities,andtypesofannotations.
| ationisthescenario(scene)creation. |     |     |     |     | Tothisend,weman- |     |     |     |     |     |     |     |     |
| ---------------------------------- | --- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- |
130km2
| ually | explored |     | (about | an eighth | of  | Los Angeles |     |     |     |     |     |     |     |
| ----- | -------- | --- | ------ | --------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
3.2.StatisticalAnalysis
| County) | of  | the GTA-V | virtual | world.            | To generate | screen-     |     |     |     |     |     |     |     |
| ------- | --- | --------- | ------- | ----------------- | ----------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
| plays,  | we  | manually  | placed  | camera viewpoints |             | to selected |     |     |     |     |     |     |     |
MOTSynthsequenceswererenderedasaFullHDvideo
scenarios and set people behavior-related settings, such as at 25 FPS. Each video sequence contains 29.5 people per
| the | number | of pedestrians |     | per scenario, | performed | actions |     |     |     |     |     |     |     |
| --- | ------ | -------------- | --- | ------------- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- |
frameonaverage,withamaximumof125people,totaling
| (suchasstanding,sittingorrunning),andpathstraveled. |     |     |     |     |     | In  |             |     |                       |     |     |              |     |
| --------------------------------------------------- | --- | --- | --- | --- | --- | --- | ----------- | --- | --------------------- | --- | --- | ------------ | --- |
|                                                     |     |     |     |     |     |     | morethan40M |     | boundingboxesover1.3M |     |     | denselyanno- |     |
ordertosimulatedynamicsspecifictothemostcrowdedar- tated frames. The distance of the actors from the camera
eas,wemanuallypre-plannedpedestrianflowsbydefining
asetoftrajectoriesthatgroupsofpedestrianshavetofollow. 2Wethanktheauthorsof[24]forsharingtheirscreenplays.
10851

4.1.ExperimentalSetting
| Dataset | #Frames |     | #Inst. | 3D Pose | Segm. | Depth |     |     |     |     |     |     |     |     |
| ------- | ------- | --- | ------ | ------- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
PoseTrack[4] 46k 276k ✓ We evaluate all trained models on the MOTChallenge
|            |     |     |      |     | ✓   |     | evaluationsuite.Toevaluatepedestriandetectionandtrack- |           |      |     |       |      |           |     |
| ---------- | --- | --- | ---- | --- | --- | --- | ------------------------------------------------------ | --------- | ---- | --- | ----- | ---- | --------- | --- |
| MOTS[75]   |     | 2k  | 26k  |     |     |     |                                                        |           |      |     |       |      |           |     |
|            |     |     |      |     |     |     | ing, we                                                | use MOT17 | [18] | and | MOT20 | [19] | datasets. | We  |
| MOT-17[54] |     | 11k | 292k |     |     |     |                                                        |           |      |     |       |      |           |     |
MOT-20[19] 13k 1,652k evaluate our ReID models on MOT17. Finally, we evalu-
atemulti-objecttrackingandsegmentationusingMOTS20
| VIPER[43] |     | 254k | 2,750k | ✓   | ✓   |     |     |     |     |     |     |     |     |     |
| --------- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
dataset[75].
| GTA[44] |     | 250k | 3,875k |     | ✓   | ✓   |               |     |     |      |                 |     |     |        |
| ------- | --- | ---- | ------ | --- | --- | --- | ------------- | --- | --- | ---- | --------------- | --- | --- | ------ |
|         |     |      |        |     |     |     | To understand |     | how | well | the performance |     | of  | models |
✓ ✓
JTA[24] 460k 15,341k trained using synthetic data transfers to the real scenes of
MOTSynth 1,382k 40,780k ✓ ✓ ✓ ✓ MOTChallenge, we train the models using the following
|          |          |        |          |           |          |     | datasetsforcomparison. |     |     | Wemakeacontrolledstudyusing |     |     |     |     |
| -------- | -------- | ------ | -------- | --------- | -------- | --- | ---------------------- | --- | --- | --------------------------- | --- | --- | --- | --- |
| Table 1: | Overview | of the | publicly | available | datasets | for |                        |     |     |                             |     |     |     |     |
thelarge-scaleCOCOdataset[49]fordetectionandtrack-
| pedestriandetectionandtracking. |     |     |     | Foreachdataset,were- |     |     |                                   |     |     |     |     |               |     |     |
| ------------------------------- | --- | --- | --- | -------------------- | --- | --- | --------------------------------- | --- | --- | --- | --- | ------------- | --- | --- |
|                                 |     |     |     |                      |     |     | ing,andCrowdHuman[66]fortracking. |     |     |     |     | ForReID,weem- |     |     |
portthenumbersofannotatedframesandinstances,aswell
ployedtworeal-worldReIDdatasetsMarket1501[83]and
astheavailabilityofdifferentlabels.
CUHK03[47].
|     |     |     |     |     |     |     | We further | compare |     | training | on MOTSynth |     | with | other |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------- | --- | -------- | ----------- | --- | ---- | ----- |
ranges between 0 and 101 meters, resulting in (projected) syntheticdatasetsdepictinghumans,namely,JTA[24]and
boundingboxesheightsbetween0and1,080pixels. VIPER [60]. To perform a fine-grained evaluation of
MOTSynth-to-MOTChallengetransfercapabilities,wesplit
WesplitMOTSynthintotrainingandvalidationsets,con-
taining 576 and 192 clips, respectively. We ensured that MOTSynthintofour(inclusive)subsetsof72,144,288and
thesesplitswereroughlybalancedintermsofweathercon- 576 sequences, named MOTSynth-1 to MOTSynth-4. This
ditions, daytime, and density and that no unique person alsoallowsustostudytheeffectoftheamountofdatanec-
identityappearsacrossthesesplits. essary to bridge the synth-to-real gap. For all experiments
reportedinthispaper,weinitializethenetworkswithIma-
InTab1,wesummarizeMOTSynthstatisticsinrelation
to other real and synthetic datasets. In terms of size, the geNet[20]pre-trainedweights.
numberofinstancesandlabels,MOTSynthissuperiortoall
4.2.PeopleDetection
| the previously | proposed | datasets. |     | For a | detailed | compari- |     |     |     |     |     |     |     |     |
| -------------- | -------- | --------- | --- | ----- | -------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
son,werefertothesupplementarymaterial.
|     |     |     |     |     |     |     | To understand |     | how | training | on MOTSynth |     | compares | to  |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | -------- | ----------- | --- | -------- | --- |
IncontrasttoVIPER[43]andGTA[44],MOTSynthfo- large-scale real-world datasets, we perform a series of ex-
| cuses on | crowded | pedestrian | scenarios. |     | It is larger | than |           |           |      |               |     |        |            |     |
| -------- | ------- | ---------- | ---------- | --- | ------------ | ---- | --------- | --------- | ---- | ------------- | --- | ------ | ---------- | --- |
|          |         |            |            |     |              |      | periments | involving | four | heterogeneous |     | object | detectors: |     |
pedestrian-focused JTA [24] and additionally provides in- Faster RCNN [59] and Mask RCNN [34] as two-stage de-
| stancesegmentationandscenedepthinformation. |         |         |          |     |             | Thekey |            |                                         |      |               |     |      |                 |     |
| ------------------------------------------- | ------- | ------- | -------- | --- | ----------- | ------ | ---------- | --------------------------------------- | ---- | ------------- | --- | ---- | --------------- | --- |
|                                             |         |         |          |     |             |        | tectors,   | YOLOv3                                  | [58] | and CenterNet |     | [85] | as single-stage |     |
| difference                                  | between | JTA and | MOTSynth |     | lies in the | volume |            |                                         |      |               |     |      |                 |     |
|                                             |         |         |          |     |             |        | detectors. | Foreachdetector,wecompareMOTSynthtrain- |      |               |     |      |                 |     |
of data, diversity of scenarios, and people variability that, ingagainstCOCOtrainingbytestingonMOTChallenge.
| as we experimentally |     | show, | allows | us to | bridge | the synth- |     |     |     |     |     |     |     |     |
| -------------------- | --- | ----- | ------ | ----- | ------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
Wereporttheresultsintermsofaverageprecision(AP),
to-realgap.
multi-objectdetectionaccuracy(MODA[7]),andthefalse-
| MOTSynth             | contains | 40M  | bounding |     | boxes with | track-    |              |                |           |        |        |            |         |     |
| -------------------- | -------- | ---- | -------- | --- | ---------- | --------- | ------------ | -------------- | --------- | ------ | ------ | ---------- | ------- | --- |
|                      |          |      |          |     |            |           | positive     | ratio measured |           | by the | number | of false   | alarms  | per |
| ing and segmentation |          | mask | labels,  | one | to three   | orders of |              |                |           |        |        |            |         |     |
|                      |          |      |          |     |            |           | frame (FAF). | In             | addition, | we     | report | precision, | recall, | and |
magnitudemorecomparedtomanuallylabeledMOTChal- the absolute number of true positives (TP), false positives
| lenge dataset | suite | (containing |     | 292,733 | bounding | boxes |           |                 |     |       |                    |     |     |         |
| ------------- | ----- | ----------- | --- | ------- | -------- | ----- | --------- | --------------- | --- | ----- | ------------------ | --- | --- | ------- |
|               |       |             |     |         |          |       | (FP), and | false negatives |     | (FN). | For implementation |     |     | details |
1,652,040
in MOT17, bounding boxes in MOT20, and on these experiments, we refer to the supplementary. We
| 26,894segmentationmasksinMOTS20dataset). |                |     |        |         |         | Thisdif- |            |                |     |       |         |        |      |        |
| ---------------------------------------- | -------------- | --- | ------ | ------- | ------- | -------- | ---------- | -------------- | --- | ----- | ------- | ------ | ---- | ------ |
|                                          |                |     |        |         |         |          | will focus | the discussion |     | on AP | as this | is the | most | widely |
| ference is                               | most prominent |     | in the | case of | MOTS20, | where    |            |                |     |       |         |        |      |        |
useddetectionmetric.
pixel-preciselabelsforpedestriansarehardtoobtain,even
|     |     |     |     |     |     |     | Synth-to-realtransfer. |     |     | AscanbeseeninTab.2,bytrain- |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------------- | --- | --- | --------------------------- | --- | --- | --- | --- |
withsemi-automatedtools[75].
|     |     |     |     |     |     |     | ing the models | on  | MOTSynth, |     | we consistently |     | outperform |     |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- | --------- | --- | --------------- | --- | ---------- | --- |
modelstrainedonCOCO.Whenevaluatingthesemodelson
4.ExperimentalEvaluation
+2.49AP
|     |     |     |     |     |     |     | MOT17, | we observe |     |     | improvement |     | for YOLOv3 |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | ---------- | --- | --- | ----------- | --- | ---------- | --- |
In this section, we experimentally validate whether withMOTSynth–4comparedtoCOCO,+3.48APwithCen-
MOTSynth can be used as a full proxy for (i) pedestrian terNet, +2.3AP with Faster R-CNN, and +1.87AP with
detection(Sec.4.2),(ii)pedestrianre-identification(ReID) MaskR-CNN.Weconcludethattheimprovementsarecon-
(Sec. 4.3), (iii) multi-object tracking (Sec. 4.4), and (iv) sistentacrossdifferentobjectdetectors.
multi-objecttrackingandsegmentation(Sec.4.6). These differences are further accentuated on MOT20,
10852

Dataset AP↑ MODA↑ FAF↓ TP↑ FP↓ FN↓ Rec.↑ Pr.↑ Dataset AP↑ MODA↑ FAF↓ TP↑ FP↓ FN↓ Rec.↑ Pr.↑
COCO 69.76 62.02 1.25 47824 6650 18569 72.03 87.79 COCO 42.42 35.10 6.88 381635 61446 530602 41.84 86.13
3vOLOY MOTSynth–1 62.66 52.36 1.43 42378 7613 24015 63.83 84.77 3vOLOY MOTSynth–1 35.83 31.15 2.57 307127 22956 605110 33.67 93.05
MOTSynth–2 63.08 56.67 1.22 44116 6489 22277 66.45 87.18 MOTSynth–2 44.49 38.01 3.25 375739 29033 536498 41.19 92.83
MOTSynth–3 63.13 60.60 1.13 46264 6029 20129 69.68 88.47 MOTSynth–3 44.68 42.89 3.56 423029 31797 489208 46.37 93.01
MOTSynth–4 71.90 64.51 1.07 48500 5673 17893 73.05 89.53 MOTSynth–4 53.69 48.87 2.87 471395 25621 440842 51.67 94.85
COCO 67.01 44.38 3.37 47398 17935 18995 71.39 72.55 COCO 39.39 28.75 12.38 372835 110537 539402 40.87 77.13
| teNretneC |     |     |     |     |     |     |     | teNretneC |     |     |     |     |     |     |
| --------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
MOTSynth–1 61.82 49.34 2.04 43626 10866 22767 65.71 80.06 MOTSynth–1 43.35 30.84 16.21 426095 144781 486142 46.71 74.64
MOTSynth–2 62.32 54.90 1.66 45269 8820 21124 68.18 83.69 MOTSynth–2 43.76 40.23 7.27 431932 64971 480305 47.35 86.92
MOTSynth–3 62.45 55.82 1.72 46177 9117 20216 69.55 83.51 MOTSynth–3 34.08 24.29 6.72 281596 60002 630641 30.87 82.43
| 71TOM MOTSynth–4 |     |     |     |     |     |     |     | 02TOM MOTSynth–4 |     |     |     |     |     |     |
| ---------------- | --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- |
70.68 57.39 1.81 47748 9646 18645 71.92 83.19 51.70 42.18 9.72 471592 86787 440645 51.70 84.46
NNC-RretsaF COCO 76.68 53.86 3.45 54127 18364 12266 81.52 74.67 NNC-RretsaF COCO 43.67 40.55 5.90 422649 52698 489588 46.33 88.91
MOTSynth–1 76.80 39.02 5.19 53507 27603 12886 80.59 65.97 MOTSynth–1 52.96 46.72 8.80 504790 78575 407447 55.34 86.53
MOTSynth–2 77.47 50.62 3.82 53893 20287 12500 81.17 72.65 MOTSynth–2 52.56 46.96 7.91 498967 70609 413270 54.70 87.60
MOTSynth–3 78.31 49.75 4.22 55474 22441 10919 83.55 71.20 MOTSynth–3 53.37 51.38 6.36 525547 56799 386690 57.61 90.25
MOTSynth–4 78.98 54.96 3.51 55121 18634 11272 83.02 74.74 MOTSynth–4 53.90 56.03 3.724 544416 33259 367821 59.67 94.25
COCO 76.96 55.55 3.31 54502 17620 11891 82.09 75.57 COCO 43.73 41.99 6.39 440081 57046 472156 48.24 88.52
| NNC-RksaM |     |     |     |     |     |     |     | NNC-RksaM |     |     |     |     |     |     |
| --------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
MOTSynth–1 77.58 38.43 5.51 54817 29299 11576 82.56 65.17 MOTSynth–1 52.75 44.98 10.28 502154 91819 410483 55.05 84.54
MOTSynth–2 77.88 50.01 4.09 54930 21724 11463 82.73 71.66 MOTSynth–2 53.13 50.17 6.63 516896 59225 395341 56.66 89.72
MOTSynth–3 78.08 49.85 4.14 55096 21998 11297 82.98 71.47 MOTSynth–3 53.51 52.27 5.76 528230 51408 384007 57.90 91.13
MOTSynth–4 78.83 56.61 3.17 54461 16874 11932 82.03 76.35 MOTSynth–4 54.03 55.69 4.11 544703 36715 367534 59.71 93.69
Table2: Toperformsynth-to-realcontrolexperiment,wetrainseveralobjectdetectormodelsonCOCOdatasetandonfour
MOTSynth subsets. We evaluate all models on MOTChallenge MOT17 (left) and MOT20 (right) detection datasets. We
observeacleartrendwithallobjectdetectors: bypurelytrainingonsyntheticdata,weobtainbetterperformancecompared
totrainingonareal-worlddataset.
Dataset AP↑ MODA↑ FAF↓ TP↑ FP↓ FN↓ Rec.↑ Pr.↑ Thus,bydecreasingthesamplingrates,weincreasethedi-
|               |     |             |      |       |            |       |       | versity as                          | we sample | images | from       | a larger | number            | of dif- |
| ------------- | --- | ----------- | ---- | ----- | ---------- | ----- | ----- | ----------------------------------- | --------- | ------ | ---------- | -------- | ----------------- | ------- |
| VIPER         |     | 26.65 22.02 | 0.16 | 15447 | 838 50910  | 23.28 | 94.85 |                                     |           |        |            |          |                   |         |
| 3vOLOY JTA    |     | 53.18 48.77 | 0.79 | 36578 | 4200 29815 | 55.09 | 89.70 |                                     |           |        |            |          |                   |         |
|               |     |             |      |       |            |       |       | ferent sequences.                   |           | When   | evaluating | on       | the smallest      | MOT-    |
| MOTSynth–256  |     | 62.99 62.31 | 0.58 | 44458 | 3090 21935 | 66.96 | 93.50 |                                     |           |        |            |          |                   |         |
|               |     |             |      |       |            |       |       | Synth–1subset,weobserveacleartrend: |           |        |            |          | diversitymatters. |         |
| MOTSynth-full |     | 71.90 64.51 | 1.07 | 48500 | 5673 17893 | 73.05 | 89.53 |                                     |           |        |            |          |                   |         |
Whensamplingwith1/10rate,wereach76.8APandmatch
| VIPER |     | 44.58 36.92 | 1.24 | 31122 | 6611 35271 | 46.88 | 82.48 |     |     |     |     |     |     |     |
| ----- | --- | ----------- | ---- | ----- | ---------- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
teNretneC
JTA 60.15 45.38 2.32 42435 12308 23958 63.91 77.52 theCOCOmodel’sperformance(76.69AP).However,with
| MOTSynth–256  |     | 61.82 50.11 | 2.03 | 44067 | 10795 22326 | 66.37 | 80.32 |            |           |      |         |           |      |            |
| ------------- | --- | ----------- | ---- | ----- | ----------- | ----- | ----- | ---------- | --------- | ---- | ------- | --------- | ---- | ---------- |
|               |     |             |      |       |             |       |       | denser and | therefore | less | diverse | sampling, | this | is not the |
| MOTSynth-full |     | 70.49 55.25 | 2.11 | 47883 | 11204 18510 | 72.12 | 81.04 |            |           |      |         |           |      |            |
case(70AP).Wereportdetailedresultsfordifferentobject
| NNC-RretsaF VIPER |     | 60.93 42.87 | 2.87 | 43707 | 15241 10593 | 65.82 | 74.14 |     |     |     |     |     |     |     |
| ----------------- | --- | ----------- | ---- | ----- | ----------- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
JTA 69.69 38.38 5.12 52726 27242 13667 65.93 79.41 detectorsinthesupplementary.
| MOTSynth–256 |     | 58.65 |      | 55441 |             | 83.50 |       |     |     |     |     |     |     |     |
| ------------ | --- | ----- | ---- | ----- | ----------- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
|              |     | 78.61 | 3.10 |       | 16504 10952 |       | 77.06 |     |     |     |     |     |     |     |
MOTSynth-full 78.98 54.96 3.51 55121 18634 11272 83.02 74.74 Comparisonofsyntheticdatasets. Asdemonstrated,we
Table3: ComparisononMOT17againstsyntheticdatasets. wereabletobridgethesynth-to-realgapusingMOTSynth.
|          |          |              |          |                |        |          |      | Isthisalsothecaseforothersyntheticdatasets? |       |         |           |                |     | Toanswer    |
| -------- | -------- | ------------ | -------- | -------------- | ------ | -------- | ---- | ------------------------------------------- | ----- | ------- | --------- | -------------- | --- | ----------- |
| where we | observe  | a consistent |          | and remarkable |        | improve- |      |                                             |       |         |           |                |     |             |
|          |          |              |          |                |        |          |      | this question,                              | we    | conduct | a similar | experiment     |     | by training |
| ment of  | +10.97AP | and          | +12.31AP | on             | YOLOv3 | and      | Cen- |                                             |       |         |           |                |     |             |
|          |          |              |          |                |        |          |      | models on                                   | VIPER | [43]    | and JTA   | [24] datasets. |     | As can be   |
terNet, respectively, and +10.23AP (Faster R-CNN) and seen in Tab. 3, MOTSynth-based training clearly outper-
+10.3AP(MaskR-CNN).
|            |     |          |            |     |            |     |         | forms alternative |     | synthetic | datasets         | consistently. |             | In par- |
| ---------- | --- | -------- | ---------- | --- | ---------- | --- | ------- | ----------------- | --- | --------- | ---------------- | ------------- | ----------- | ------- |
| We observe |     | that for | both MOT17 |     | and MOT20, |     | single- |                   |     |           |                  |               |             |         |
|            |     |          |            |     |            |     |         | ticular, YOLOv3   |     | trained   | on MOTSynth-full |               | outperforms |         |
stage detectors benefit from the full MOTSynth dataset, VIPER-trainedmodelsby+45.25APandJTAtrainedmod-
| while two-stage |     | detectors | improve | marginally |     | from | MOT- |     |     |     |     |     |     |     |
| --------------- | --- | --------- | ------- | ---------- | --- | ---- | ---- | --- | --- | --- | --- | --- | --- | --- |
elsby+18.72AP.WeobserveasimilartrendwithCenter-
Synth–1 to MOTSynth–4 (+0.12 and +0.62 improvement Net. Weobtain+25.91APimprovementwithMOTSynth-
onMOT17and+0.94and+1.28improvementonMOT20
|          |       |             |       |     |      |        |     | full-trained | models | over    | the VIPER | model    | and  | +10.34AP  |
| -------- | ----- | ----------- | ----- | --- | ---- | ------ | --- | ------------ | ------ | ------- | --------- | -------- | ---- | --------- |
| in terms | of AP | with Faster | R-CNN | and | Mask | R-CNN, | re- |              |        |         |           |          |      |           |
|          |       |             |       |     |      |        |     | improvement  | over   | the JTA | model.    | Finally, | with | Faster R- |
spectively). Apossibleexplanationisthatsingle-stagede- CNN, we observe +18.05 improvement over the VIPER
| tectors have | to  | learn a | more complex |     | function | than | two- |     |     |     |     |     |     |     |
| ------------ | --- | ------- | ------------ | --- | -------- | ---- | ---- | --- | --- | --- | --- | --- | --- | --- |
modeland+18.29overtheJTAmodel.
| stagedetectors,splittingtheproblemintotwosimplertasks |     |     |     |     |     |     |     |     |     |     |     |     |     | Whatis |
| ----------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
Theseobservationsbegthefollowingquestion:
andconsequentlyrequiringmoredatatotraineffectively.
theadvantageofMOTSynthoverpedestrian-orientedJTA–
Data volume vs. diversity. To understand the impact of is it the diversity or sheer amount of data? To answer this
increasingdatasetdiversityversusincreasingtheamountof question, we conduct the following experiment. We train
training data, we perform the following experiment. We each detector using the subset of MOTSynth, MOTSynth–
keep the number of training images fixed and sample im- 256 (i.e., MOTSynth–1), containing only 256 sequences,
ages from sequences using two different sampling rates generated from the 128 screenplays provided by the au-
(1/60 and 1/10). The higher the sampling rate, the more thorsof[24]. TheonlydifferencebetweenJTAandMOT-
images we sample from a given sequence, and vice versa. Synth–256 is in people appearance variation – high per-
10853

Dataset AP↑ MODA↑ FAF↓ TP↑ FP↓ FN↓ Rec.↑ Pr.↑ Dataset Split mAP Rank1
| ZIZOM[48] |     | 0.81 | 72.0 | 2.2 95414 | 12990 19139 | 83.3 88.0 |                     |     |     |     |     |     |      |      |
| --------- | --- | ---- | ---- | --------- | ----------- | --------- | ------------------- | --- | --- | --- | --- | --- | ---- | ---- |
|           |     |      |      |           |             |           | laeR Market1501[83] |     |     |     |     | –   | 64.6 | 91.9 |
| SDP[79]   |     | 0.81 | 76.9 | 1.3 95699 | 7599 18865  | 83.5 92.6 |                     |     |     |     |     |     |      |      |
71TOM DPM[26] 0.61 31.2 7.1 78007 42308 36557 68.1 64.8 Market1501[83]+CUHK03[47] – 69.1 91.9
| FRCNN[59] |     | 0.72 | 68.5 | 1.7 88601 | 10081 25963 | 77.3 89.8 |     |     |     |     |     |     |     |     |
| --------- | --- | ---- | ---- | --------- | ----------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
FRCNNMOTSynth 0.80 66.7 3.7 98164 21748 16400 81.9 83.7 1 71.3 91.4
| FRCNNMOTSynth+FT |     | 0.80 | 71.0 | 3.5 102341         | 20989 12223 | 89.3 83.0 | citehtnyS |     |     |     |     |     |      |      |
| ---------------- | --- | ---- | ---- | ------------------ | ----------- | --------- | --------- | --- | --- | --- | --- | --- | ---- | ---- |
|                  |     |      |      |                    |             |           |           |     |     |     |     | 2   | 73.1 | 91.8 |
| GNNSDT[76]       |     | 0.81 | 79.3 | 7.1 304236         | 31677 39288 | 88.6 90.6 | MOTSynth  |     |     |     |     |     |      |      |
| 02TOM            |     |      |      |                    |             |           |           |     |     |     |     | 3   | 74.2 | 92.6 |
| VIPeD20[14]      |     | 0.80 | 46.0 | 31.1 297101 139111 | 46277       | 86.5 68.1 |           |     |     |     |     |     |      |      |
FRCNNMOTSynth 0.62 52.0 6.3 206902 28202 136622 60.2 88.0 4 75.2 92.8
| FRCNNMOTSynth+FT |     | 0.72 | 63.3 | 5.2 241056 | 23465 102468 | 70.2 91.1 |     |     |     |     |     |     |     |     |
| ---------------- | --- | ---- | ---- | ---------- | ------------ | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
Table 4: We train Faster R-CNN on MOTSynth with Table5: PersonReIDexperimentsonMOT17.
and without fine-tuning and evaluate on MOTChallenge by treating each sequence as a separate dataset. To do so,
MOT17andMOT20pedestriandetectiontestsets.
|     |     |     |     |     |     |     | we randomly | select | one | ground | truth | box | per track | to ob- |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ------ | --- | ------ | ----- | --- | --------- | ------ |
tainaquerysetandusetheremainingsetofboxes,sampled
| son appearance |            | variety                              | was        | one of the   | key        | goals when |                          |           |                                    |                           |            |             |          |            |
| -------------- | ---------- | ------------------------------------ | ---------- | ------------ | ---------- | ---------- | ------------------------ | --------- | ---------------------------------- | ------------------------- | ---------- | ----------- | -------- | ---------- |
|                |            |                                      |            |              |            |            | at 10 FPS,               | as        | a gallery                          | set.                      | We compute |             | standard | ReID       |
| generating     | MOTSynth   |                                      | sequences. | As           | can be     | seen, with |                          |           |                                    |                           |            |             |          |            |
|                |            |                                      |            |              |            |            | metricsforeverysequence: |           |                                    | meanaverageprecision(mAP) |            |             |          |            |
| YOLOv3         | and Faster | R-CNN                                |            | MOTSynth–256 |            | models, we |                          |           |                                    |                           |            |             |          |            |
|                |            |                                      |            |              |            |            | and Rank-1               | accuracy, |                                    | and report                | their      | average     | overall  | se-        |
| +9.81AP        |            |                                      | +8.92AP    |              |            |            |                          |           |                                    |                           |            |             |          |            |
| obtain         |            | and                                  |            | improvements |            | over JTA   |                          |           |                                    |                           |            |             |          |            |
|                |            |                                      |            |              |            |            | quences.                 | All       | models                             | are trained               | with       | a ResNet-50 |          | back-      |
| trainedmodels. |            | ThisconfirmsthattheMOTSynthdiversity |            |              |            |            |                          |           |                                    |                           |            |             |          |            |
|                |            |                                      |            |              |            |            | bone, followed           |           | by a fully                         | connected                 |            | layer       | and      | a standard |
| in terms       | of people  | appearance                           |            | is a crucial | ingredient | for        |                          |           |                                    |                           |            |             |          |            |
|                |            |                                      |            |              |            |            | cross-entropyloss.       |           | Forimplementationdetails,wereferto |                           |            |             |          |            |
bridgingthedomaingap.
thesupplementary.
Benchmarkresults. Finally, weevaluateourMOTSynth- AscanbeseeninTab.5,bytrainingpurelyonMOTSynth
traineddetectionmodels’generalizationcapabilitybysub- data using the first split, we already outperform models
mittingourresultstotheMOTChallengeMOT17&MOT20 trainedonrealdataintermsofmAP(+6.9forMarket1501
benchmarks. Weevaluatetwovariants: nofine-tuning,i.e., and +2.5 for combined datasets). In terms of Rank1, we
trainedonlyonMOTSynth,andwithfine-tuning(+FT)on obtain+1.6relativetotheMarket1501-onlymodel. How-
the respective MOTChallenge dataset. We summarize our ever, whentrainingonMOTSynthusingthefirsttwosplits
resultsinTab.4.Ascanbeseen,onMOT17,weoutperform
(50%oftotaldata),wenoticeanimprovementof+8.6and
(FRCNN MOTSynth, 0.8AP) the baseline Faster R-CNN +4.2intermsofmAPand+3.5and+1intermsofRank1,
(FRCNN, 0.72AP) by +0.08AP. Interestingly, fine-tuning respectively. This suggests synthetic datasets can be used
ontheMOTChallengetrainingsetdoesnotsignificantlyim- as a full replacement for ReID datasets, which are often a
pacttheMOTSynthmodelintermsofAP.Itdoes,however, subjectofcontroversy[33].
| improveintermsofMODA(66.7vs. |     |     |     | 71MODAafterfine- |     |     |     |     |     |     |     |     |     |     |
| ---------------------------- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
4.4.Multi-objectTracking
tuning),forwhichaspecificthresholdneedstobeselected.
| During the | experiments, |     | we kept | the original | threshold. | It  |     |     |     |     |     |     |     |     |
| ---------- | ------------ | --- | ------- | ------------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Inthissection,weanalyzethevalueofMOTSynthforthe
is important to note that more recent object detectors, ZI- taskofpedestrianmulti-objecttracking.WereportCLEAR-
ZOM[48]andSDP[79]onlymarginallyimproveoverour
|     |     |     |     |     |     |     | MOT [7] | and | IDF1 [62] | metrics | and | focus | the analysis | on  |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | --------- | ------- | --- | ----- | ------------ | --- |
MOTSynth-trainedFasterR-CNNmodels(+0.01AP).
|                 |        |             |        |                   |         |           | the most | widely    | used      | Multiple | Object   | Tracking |               | Accuracy |
| --------------- | ------ | ----------- | ------ | ----------------- | ------- | --------- | -------- | --------- | --------- | -------- | -------- | -------- | ------------- | -------- |
| Unlike          | MOT17, | fine-tuning |        | has a significant |         | effect on |          |           |           |          |          |          |               |          |
|                 |        |             |        |                   |         |           | (MOTA)   | and       | Identity  | F1 Score | (IDF1).  |          | We experiment |          |
| MOT20 (+0.1AP): |        | we          | assume | this is           | because | in MOT-   |          |           |           |          |          |          |               |          |
|                 |        |             |        |                   |         |           | with two | different | trackers, |          | Tracktor | [6] and  | recently      | pro-     |
Synth we do not have the extremely crowded scenes that posedCenterTrack[84]. Weevaluateallourmodelsonthe
| are the focus | of  | MOT20. | Generating | denser | synthetic | se- |             |      |            |     |          |          |          |     |
| ------------- | --- | ------ | ---------- | ------ | --------- | --- | ----------- | ---- | ---------- | --- | -------- | -------- | -------- | --- |
|               |     |        |            |        |           |     | most widely | used | pedestrian |     | tracking | dataset, | MOTChal- |     |
quencescouldfurtherhelptobridgethegaponMOT20and lenge MOT17 [18], with and without fine-tuning (FT) on
remainsourfuturework.Finally,wenotethatdetectorsspe- theMOT17trainingset. FollowingtheCenterTrackvalida-
cializedinpedestriandetectionincrowdedscenes[14,76]
tionscheme,wefine-tunethenetworksusingonlythefirst
outperformourfine-tunedMOTSynthFasterR-CNNmodel halfofMOT17sequencesandvalidateonthesecondhalf.
byonly+0.08AP.
Tracktor.
|     |     |     |     |     |     |     |      | We      | train    | detection/tracking |               | [6] | model    | on (i) |
| --- | --- | --- | --- | --- | --- | --- | ---- | ------- | -------- | ------------------ | ------------- | --- | -------- | ------ |
|     |     |     |     |     |     |     | COCO | dataset | [49] and | (ii)               | full MOTSynth |     | dataset. | We     |
4.3.PersonRe-Identification
|     |     |     |     |     |     |     | note that | for Tracktor, |     | we do | not need | to  | do any | training |
| --- | --- | --- | --- | --- | --- | --- | --------- | ------------- | --- | ----- | -------- | --- | ------ | -------- |
To evaluate the re-identification (ReID) model per- on sequences, as this method leverages bounding box re-
formance, we train three models, (i) trained on Mar- gressionfunctionalitytofollowtargets. Tracktoralsorelies
ket1501 [83], (ii) trained on Market1501 [83] and ontheReIDmodelstobridgetrajectorygaps. Tothisend,
CUHK03 [47] and, finally, trained only on four subsets we experiment with two ReID models, one trained on real
MOTSynth. We evaluate all three models out-of-the-box data(Market1501)andonetrainedonsyntheticdata(MOT-
| (withoutfine-tuning)ontheMOTChallengeMOT17dataset |     |     |     |     |     |     | Synth). |     |     |     |     |     |     |     |
| ------------------------------------------------- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
10854

Dataset FT ReID MOTA↑ MOTP↑ IDF1↑ TP↑ FP↓ FN↓ IDS↓ Dataset sMOTSA↑ MOTSA↑ MOTSP↑ IDF1↑ TP↑ FP↓ FN↓ IDS↓
| COCO | ✗ ✗          | 43.5 | 0.192 | 49.6 26783 | 2816 27259  | 467 |              |       |     |       |             |           |          |
| ---- | ------------ | ---- | ----- | ---------- | ----------- | --- | ------------ | ----- | --- | ----- | ----------- | --------- | -------- |
|      |              |      |       |            |             |     | ]57[ Several | 52.74 |     | 66.90 | 80.16 51.19 | 19202 894 | 7692 315 |
| COCO | ✗ Market1501 | 44.0 | 0.192 | 55.1 26783 | 2816 27259  | 179 |              |       |     |       |             |           |          |
| COCO | ✓ Market1501 | 48.3 | 0.193 | 58.1 29218 | 27259 24824 | 185 |              |       |     |       |             |           |          |
]6[rotkcarT ✗ ✗ COCO 55.58 68.80 81.93 63.24 19677 1016 7217 159
| MOTSynth |     | 45.0 | 0.197 | 51.2 28749 | 3992 25293 | 458 |     |     |     |     |     |     |     |
| -------- | --- | ---- | ----- | ---------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
MOTSynth ✗ Market1501 45.5 0.197 56.8 28749 3992 25293 161 ]6[ MOTSynth 55.54 68.73 81.93 63.09 19626 987 7268 155
|          | ✗        |      |       |            |            |     | MOTSynth† | 56.10 |     | 69.52 | 81.67 67.53 | 19690 850 | 7204 143 |
| -------- | -------- | ---- | ----- | ---------- | ---------- | --- | --------- | ----- | --- | ----- | ----------- | --------- | -------- |
| MOTSynth | MOTSynth | 45.5 | 0.197 | 56.8 28749 | 3992 25293 | 160 |           |       |     |       |             |           |          |
| MOTSynth | ✓ ✗      | 49.8 | 0.199 | 53.8 30588 | 3264 23454 | 411 |           |       |     |       |             |           |          |
MOTSynth ✓ Market1501 50.3 0.199 59.8 30588 3264 23454 167 ]53[ COCO 53.59 67.53 81.52 73.31 20279 2026 6615 92
|                        |            |      |       |            |            |     | MOTSynth | 54.09 |     | 68.07 | 81.49 73.48 | 20304 1912 | 6590 86  |
| ---------------------- | ---------- | ---- | ----- | ---------- | ---------- | --- | -------- | ----- | --- | ----- | ----------- | ---------- | -------- |
| MOTSynth               | ✓ MOTSynth | 50.3 | 0.199 | 59.9 30588 | 3264 23454 | 165 |          |       |     |       |             |            |          |
|                        |            |      |       |            |            |     | COCO     | 53.93 |     | 67.49 | 81.68 58.4  | 19919 1488 | 6975 279 |
| ]48[.rTretneC ImageNet | ✓ –        | 60.7 | 0.190 | 62.7 35443 | 2179 18447 | 564 | ]48[     |       |     |       |             |            |          |
|                        | ✗          |      |       |            |            |     | MOTSynth | 53.88 |     | 67.37 | 81.74 58.19 | 19876 1497 | 7018 260 |
| CrowdHuman             | –          | 52.2 | 0.218 | 53.8 32486 | 3604 21404 | 728 |          |       |     |       |             |            |          |
CrowdHuman ✓ – 66.1 0.179 64.2 38604 2442 15286 528 ]01[ COCO 48.50 62.41 81.34 69.03 20061 3177 6833 99
✗
MOTSynth – 54.3 0.205 57.7 33504 3601 20386 666 MOTSynth 49.17 63.03 81.44 69.40 20079 3047 6815 82
| MOTSynth | ✓ – | 67.9 | 0.179 | 66.5 38681 | 1606 15209 | 508 |          |              |     |          |                   |     |       |
| -------- | --- | ---- | ----- | ---------- | ---------- | --- | -------- | ------------ | --- | -------- | ----------------- | --- | ----- |
|          |     |      |       |            |            |     | Table 7: | Multi-object |     | tracking | and segmentation. |     | Masks |
Table6:Multi-objecttrackingresultsperformedonMOT17
|     |     |     |     |     |     |     | were generated |     | using | Mask | R-CNN model, |     | trained on |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- | ----- | ---- | ------------ | --- | ---------- |
trainingset.
|              |           |             |      |            |             |         | COCO             | and MOTSynth. |                                  | Baselines: | Track | R-CNN | [75], |
| ------------ | --------- | ----------- | ---- | ---------- | ----------- | ------- | ---------------- | ------------- | -------------------------------- | ---------- | ----- | ----- | ----- |
|              |           |             |      |            |             |         | Tracktor[6],Lift |               | T[35],CenterNet[84],MPNTrack[10] |            |       |       |       |
| CenterTrack. | For       | CenterTrack | [84] | we report  | the         | results |                  |               |                                  |            |       |       |       |
| from the     | paper. In | particular, | we   | report (i) | CenterTrack |         |                  |               |                                  |            |       |       |       |
MOTAand+4.3IDF1,suggestingthatMOTSynthismore
modeltrainedonMOT17directly,themodeltrainedon(ii)
|                |         |      |       |                |     |        | suitable | for pre-training |     | pedestrian | detection | and | tracking |
| -------------- | ------- | ---- | ----- | -------------- | --- | ------ | -------- | ---------------- | --- | ---------- | --------- | --- | -------- |
| the CrowdHuman | dataset | [66] | using | a static-image |     | train- |          |                  |     |            |           |     |          |
modelscomparedtoCOCOdataset.
ingscheme,andfinally,we(iii)reporttheresultsweobtain
|                            |               |     |                           |         |        |        | When                                   | using      | ReID | models,    | we observe  | consistent | im-         |
| -------------------------- | ------------- | --- | ------------------------- | ------- | ------ | ------ | -------------------------------------- | ---------- | ---- | ---------- | ----------- | ---------- | ----------- |
| with CenterTrack           | trained       | on  | MOTSynth                  | instead | of     | Crowd- |                                        |            |      |            |             |            |             |
|                            |               |     |                           |         |        |        | provementsonbothMOTSynthandCOCOmodels. |            |      |            |             |            | Inpar-      |
| Human.                     | We train only | on  | the MOTSynth–1            |         | subset | using  |                                        |            |      |            |             |            |             |
|                            |               |     |                           |         |        |        | ticular,                               | we observe | a    | consistent | improvement |            | in terms of |
| fullsequences(everyframe). |               |     | Inthiscase,wetrainforfour |         |        |        |                                        |            |      |            |             |            |             |
MOTA,whichweattributetoasignificantreduction(∼250)
epochsusingthesametrain/evalhyperparametersfromthe
|     |     |     |     |     |     |     | in the number |     | of IDS. | Interestingly, | we  | observe | identical |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------- | -------------- | --- | ------- | --------- |
CenterTrackpaper.
|              |     |      |          |     |             |     | improvements |     | with both | ReID | models, | trained | on MOT- |
| ------------ | --- | ---- | -------- | --- | ----------- | --- | ------------ | --- | --------- | ---- | ------- | ------- | ------- |
| Fine-tuning. | We  | also | evaluate | how | fine-tuning | on  |              |     |           |      |         |         |         |
SynthandMarket1501,andconcludethattheReIDmodel,
MOTChallengeaffectsthefinalperformanceofeachmodel. trainedonMOTSynthisanadequatereplacementformod-
In the case of CenterTrack, we employ a slightly modified elstrainedontherealdata.
pre-training scheme to fully utilize the scene diversity of CenterTrack reports 60.7 MOTA and 62.7 IDF1 when
MOTSynth.InsteadoftrainingonlyonMOTSynth–1subset, training directly on MOT17, and 52.2 MOTA and 53.8
wetrainonallMOTSynthsequences.However,duetocom-
|     |     |     |     |     |     |     | IDF1 on | MOT17 | when | training | on CrowdHuman |     | using |
| --- | --- | --- | --- | --- | --- | --- | ------- | ----- | ---- | -------- | ------------- | --- | ----- |
putationalconstraints,weonlyuseasubsetofframes(1/8 thestatic-imagetrainingschemeandevaluatingdirectlyon
ofeachvideo)withineachsequence. Thisway,weincrease MOT17. Weobtainnotablybetterresultswhentrainingon
thescenediversitywhilekeepingthetrainingtimereason- MOTSynthandevaluatingonMOT17: 54.3MOTA(+2.1)
able. After training with this subset of MOTSynth for 10 and57.7IDF1(+3.9). Afterfine-tuningtheCrowdHuman
epochs,wefine-tuneournetworkonMOT17sequencesfor
|     |     |     |     |     |     |     | model on | MOT17, | we  | obtain | 66.1 MOTA | and | 64.2 IDF1, |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------ | --- | ------ | --------- | --- | ---------- |
28 epochs. Throughout fine-tuning and validation, we use and even better performance when fine-tuning MOTSynth
the same training and evaluation hyper-parameters as re- model: 67.9MOTAand66.5IDF1.
portedin[84,6]. While[84]reportsperforming70epochs Overall, synthetic training always performs favorably,
ontheCrowdHumandataset,westoppedtrainingonMOT- indicatingthatMOTSynthcancompletelyreplacemanually
Synthearlierasweobservedourmodelstartedover-fitting.
annotateddatasetswhileincreasingperformance.
Forfurtherimplementationdetailsoftheseexperiments,we
refertothesupplementary. 4.5.Multi-objectTrackingandSegmentation
Results. We report our findings in Tab. 6. First, we an- In this section, we analyze multi-object tracking and
alyze Tracktor performance. When not performing any segmentation (MOTS) [75]. We report CLEARMOT met-
fine-tuning or using ReID model, we obtain 45.0 MOTA rics [7], adapted for MOTS as proposed in [75]. Different
and51.2IDF1withourMOTSynthtrainedmodel,yielding from MOT, object tracks are localized with segmentation
+3.5MOTAand+1.6IDF1improvementovertheCOCO- masksinsteadofboundingboxes.
trainedmodel(43.5MOTAand49.6IDF1). Afterwefine- For these experiments, we first take the tracking out-
tunebothmodelsonMOT17,theMOTSynth-trainedmodel putsofseveralstate-of-the-artMOTmethodsthatusepub-
(49.8 MOTA, 53.8 IDF1) improves by +4.8 in terms of licSDP[79]detectorandpredictsegmentationmaskswith
MOTAand+2.6intermsofIDF1.Similarly,thefine-tuned aMaskR-CNN,trainedeitheronCOCOorMOTSynth. We
COCO trained model (48.3 MOTA, 58.1 IDF1) improves performtheexperimentsontheMOTS20trainsetandper-
by +4.8 MOTA and +8.5 IDF1. After fine-tuning, the form no fine-tuning on these sequences. In particular, we
improvementofMOTSynthoverCOCOincreasesby+1.5 analyzeTracktor[6],Lift T[35],CenterNet[84],andMP-
10855

NTrack[10]. ForTracktor,weperformanadditionalexper- Method MOTA↑ MOTP↑ IDF1↑ FP↓ FN↓ IDS↓
iment. WeturnMaskR-CNNtrainedonMOTSynthintoa
|          |               |          |               |     |          |      | Tracktor-MOTSynth    |     |     | 56.9 78.0 | 56.9 | 20852 220273 | 2012 |
| -------- | ------------- | -------- | ------------- | --- | -------- | ---- | -------------------- | --- | --- | --------- | ---- | ------------ | ---- |
|          |               |          |               |     |          |      | Tracktor-MOTSynth+FT |     |     | 59.1 79.3 | 58.8 | 22231 206062 | 2323 |
| Tracktor | that directly | produces | pixel-precise |     | tracking | out- |                      |     |     |           |      |              |      |
|          |               |          |               |     |          |      | Tracktor[6]          |     |     | 53.5 78.0 | 52.3 | 12201 248047 | 2072 |
put(denotedwith†). Forreference,wealsoreportTrackR- Tracktorv2[6] 56.3 78.8 55.1 8866 235449 1987
71TOM
CNN [75], trained on COCO [49], Mapillary Vistas [55] CenterTrack-MOTSynth 59.7 77.4 52.0 39707 181471 6035
|            |     |     |     |     |     |     | CenterTrack-MOTSynth+FT |     |     | 65.1 79.9 | 57.9 | 11521 180901 | 4377 |
| ---------- | --- | --- | --- | --- | --- | --- | ----------------------- | --- | --- | --------- | ---- | ------------ | ---- |
| andMOTS20. |     |     |     |     |     |     | CenterTrack[84]         |     |     | 61.5 78.9 | 59.6 | 14076 200672 | 2583 |
We report our findings in Tab. 7. Comparing COCO LifT[35] 60.5 78.3 65.6 14966 206619 1189
|     |     |     |     |     |     |     | LPC[16] |     |     | 59.0 78.0 | 66.8 | 23102 206948 | 1122 |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --------- | ---- | ------------ | ---- |
and MOTSynth models, we observe 0.5 point increase in MPNTrack[10] 58.8 78.6 61.7 17413 213594 1185
| sMOTSA, | MOTSA, | and IDF1 | for | Lif T | and MPNTrack |     |                   |     |     |           |      |              |      |
| ------- | ------ | -------- | --- | ----- | ------------ | --- | ----------------- | --- | --- | --------- | ---- | ------------ | ---- |
|         |        |          |     |       |              |     | Tracktor-MOTSynth |     |     | 43.7 75.1 | 39.7 | 15933 271814 | 3467 |
in favor of MOTSynth. However, for CenterTrack and Tracktor-MOTSynth+FT 56.5 78.8 52.8 11377 211772 1995
|     |     |     |     |     |     |     | Tracktorv2[6] |     |     | 52.6 79.9 | 52.7 | 6930 236680 | 1648 |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | --------- | ---- | ----------- | ---- |
Tracktor,weobserveaminimaldropinperformance(−0.1 02TOM CenterTrack-MOTSynth 39.7 72.9 37.2 47066 259274 5872
points). Interestingly, Mask R-CNN Tracktor (†), trained CenterTrack-MOTSynth+FT 41.9 80.2 38.2 36594 258874 5313
|     |     |     |     |     |     |     | MPNTrack[10] |     |     | 57.6 79.0 | 59.1 | 16953 201384 | 1210 |
| --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --------- | ---- | ------------ | ---- |
directly on MOTSynth outperforms Tracktor v2++ for +4 LPC[16] 56.3 79.7 62.5 11726 213056 1562
IDF1,+0.5sMOTSAand+0.7MOTSA.Thisisourbest- SORT20[8] 42.7 78.5 45.1 27521 264694 4470
performing entry on MOTS20. It is important to note that Table 8: Benchmark results on MOT17 and MOT20. We
thismodelistrainedonlyonsyntheticdata,whereasother refertosupplementaryforthefullversion.
| methods | reported | were trained | using | MOTChallenge, |     | or  |        |         |        |        |       |         |          |
| ------- | -------- | ------------ | ----- | ------------- | --- | --- | ------ | ------- | ------ | ------ | ----- | ------- | -------- |
|         |          |              |       |               |     |     | Method | sMOTSA↑ | MOTSA↑ | MOTSP↑ | IDF1↑ | TP↑ FP↓ | FN↓ IDS↓ |
severaldatasetsinthecaseofTrackR-CNN.Wereportim-
Tracktor†-MOTSynth
plementation details for these experiments in the supple- 55.1 70.2 79.6 63.9 23994 1128 8275 200
|     |     |     |     |     |     |     | TrackRCNN[75] |     | 40.6 55.2 | 76.1 | 42.4 | 19628 1261 | 12641 567 |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --------- | ---- | ---- | ---------- | --------- |
mentary.
|     |     |     |     |     |     |     | Table9: | BenchmarkresultsonMOTS20dataset. |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------- | -------------------------------- | --- | --- | --- | --- | --- |
4.6.BenchmarkResults
|     |     |     |     |     |     |     | MOT17 | and MOTS | datasets | to achieve | state-of-the-art |     | re- |
| --- | --- | --- | --- | --- | --- | --- | ----- | -------- | -------- | ---------- | ---------------- | --- | --- |
Finally, we evaluate our models on MOTChallenge sults. However, on the MOT20 dataset, fine-tuning is still
MOT17, MOT20, and MOTS20 test sets using the public neededtoreachstate-of-the-artresults. Weassumethatthis
benchmark. isduetothefactthatsyntheticsequencesmorecloselyre-
sembleMOT17sequencesthanextremelycrowdedMOT20
| MOT17. | AsshowninTab.8,weobtainhighlycompetitive |     |     |     |     |     |     |     |     |     |     |     |     |
| ------ | ---------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
resultswhensolelytrainingusingsyntheticdata. Infact,on sequences. This hints that MOTSynth has future potential
|     |     |     |     |     |     |     | in closing | this | gap by simulating |     | similarly | dense | environ- |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ---- | ----------------- | --- | --------- | ----- | -------- |
MOT17,Tracktor–MOTSynthoutperformsTracktor,trained
ments.
onCOCO,andfine-tunedonMOT17by+3.4MOTAand
+4.6IDF1!
Fine-tuningonMOT17furtherimprovesmet-
5.Conclusion
| rics by +2.2  | MOTA | and +1.9     | IDF1. | Similarly, | Center-     |     |     |     |     |     |     |     |     |
| ------------- | ---- | ------------ | ----- | ---------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
| Track trained | only | on synthetic | data  | achieves   | competitive |     |     |     |     |     |     |     |     |
WepresentedMOTSynth,amassivesyntheticdatasetfor
| results(59.7MOTA,52.0IDF1). |     |     | Themodel,fine-tunedon |     |     |     |            |           |     |          |          |            |     |
| --------------------------- | --- | --- | --------------------- | --- | --- | --- | ---------- | --------- | --- | -------- | -------- | ---------- | --- |
|                             |     |     |                       |     |     |     | pedestrian | detection | and | tracking | in urban | scenarios. | We  |
MOT17,furtherimprovesperformance,establishinganew
stateoftheartwith65.1MOTAand57.9IDF1. experimentallydemonstratedthatsyntheticdatacouldcom-
pletelysubstituterealdataforhigh-levelin-the-wildscenar-
MOT20. On MOT20, Tracktor and CenterTrack trained ios,suchaspedestriandetection,re-identificationtracking,
| solely on     | MOTSynth | are not    | yet on-par | with   | state-of-the- |     |                   |        |              |     |          |               |           |
| ------------- | -------- | ---------- | ---------- | ------ | ------------- | --- | ----------------- | ------ | ------------ | --- | -------- | ------------- | --------- |
|               |          |            |            |        |               |     | and segmentation. |        | Remarkably,  | we  | obtained | state-of-the- |           |
| art. However, | when     | fine-tuned | on         | MOT20, | these models  |     |                   |        |              |     |          |               |           |
|               |          |            |            |        |               |     | art results       | on the | MOTChallenge |     | MOT17    | dataset       | by train- |
surpassTracktorv2by+3.9MOTAand+0.1IDF1.
|     |     |     |     |     |     |     | ingrecentmethodsusingsolelysyntheticdata. |     |     |     |     | Webelieve |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --------- | --- |
MOTS20. We show MOTS20 benchmark results3 in thispaperwillpavetheroadforfutureeffortsinreplacing
Tab. 9. Our Tracktor† Mask R-CNN trained only on syn- costlydatacollectionwithsynthinotherdomains.
theticdatasignificantlyoutperformsTrackR-CNN[75],that
|            |          |           |        |      |            |     | Acknowledgments.                               |     |     | The authors | would | like to thank | Tim     |
| ---------- | -------- | --------- | ------ | ---- | ---------- | --- | ---------------------------------------------- | --- | --- | ----------- | ----- | ------------- | ------- |
| is trained | on COCO, | Mapillary | Vistas | [55] | and MOTS20 |     |                                                |     |     |             |       |               |         |
|            |          |           |        |      |            |     | Meinhardtforhishelpfulcommentsonourmanuscript. |     |     |             |       |               | Forpar- |
training set. In particular, we improve sMOTSA for tial funding of this project, GB, AO, OC, and LLT would like
+14.45,MOTSAfor+15.04,MOTSPfor+3,47andIDF1 toacknowledgetheHumboldtFoundationthroughtheSofjaKo-
for +21.47. This confirms our intuition that MOTSynth is valevskaja Award. MF, GM, RG, SC, and RC would like to
especiallybeneficialinthescarcedataregime,asisthecase acknowledge the InSecTT project, funded by the ECSEL Joint
fortheMOTStask. Undertaking (JU) under GA 876038. The JU receives support
fromtheEUH2020ResearchandInnovationprogrammeandAU,
| These | experiments | confirm | that | top-ranked | MOTChal- |     |           |         |      |           |          |           |     |
| ----- | ----------- | ------- | ---- | ---------- | -------- | --- | --------- | ------- | ---- | --------- | -------- | --------- | --- |
|       |             |         |      |            |          |     | SWE, SPA, | IT, FR, | POR, | IRE, FIN, | SLO, PO, | NED, TUR. | The |
lengemodelscanbetrainedpurelyonsyntheticdataonthe
documentreflectsonlytheauthor’sviewandtheCommissionis
3In the time of submission, there is only one published entry in notresponsibleforanyusethatmaybemadeoftheinformationit
| MOTS20benchmark. |     |     |     |     |     |     | contains. |     |     |     |     |     |     |
| ---------------- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
10856

References [16] PengDai,RenliangWeng,WongunChoi,ChangshuiZhang,
|     |     |     |     |     | ZhangpingHe,andWeiDing. |     |     | Learningaproposalclassifier |     |     |     |
| --- | --- | --- | --- | --- | ----------------------- | --- | --- | --------------------------- | --- | --- | --- |
[1] Script hook v. http://www.dev-c.com/gtav/ for multiple object tracking. In IEEE Conf. Comput. Vis.
| scripthookv/.      | Accessed:2021-03-08. |            | 3               |     |                     |       |         |          |                 |     |          |
| ------------------ | -------------------- | ---------- | --------------- | --- | ------------------- | ----- | ------- | -------- | --------------- | --- | -------- |
|                    |                      |            |                 |     | PatternRecog.,2021. |       |         | 8        |                 |     |          |
| [2] 2018 reform    | of eu data           | protection | rules. https:// |     |                     |       |         |          |                 |     |          |
|                    |                      |            |                 |     | [17] Achal          | Dave, | Tarasha | Khurana, | Pavel Tokmakov, |     | Cordelia |
| gdpr-info.eu,2018. | 1                    |            |                 |     |                     |       |         |          |                 |     |          |
Schmid,andDevaRamanan.TAO:Alarge-scalebenchmark
[3] Giuseppe Amato, Luca Ciampi, Fabrizio Falchi, Claudio fortrackinganyobject. InEur.Conf.Comput.Vis.,2020. 2
| Gennaro, | and Nicola Messina. | Learning | pedestrian | detec- |              |            |         |        |       |        |        |
| -------- | ------------------- | -------- | ---------- | ------ | ------------ | ---------- | ------- | ------ | ----- | ------ | ------ |
|          |                     |          |            |        | [18] Patrick | Dendorfer, | Aljosˇa | Osˇep, | Anton | Milan, | Konrad |
tionfromvirtualworlds.InInt.Conf.onImageAnalysisand
Schindler,DanielCremers,IanReid,andStefanRothLaura
Process.,2019.
|     | 1,2,3 |     |     |     | Leal-Taixe´. |     | Motchallenge: | Abenchmarkforsingle-camera |     |     |     |
| --- | ----- | --- | --- | --- | ------------ | --- | ------------- | -------------------------- | --- | --- | --- |
[4] Mykhaylo Andriluka, Umar Iqbal, Eldar Insafutdinov, multipletargettracking. Int.J.Comput.Vis.,2020. 2,4,6
| Leonid Pishchulin, | Anton | Milan, Juergen | Gall, | and Bernt |                        |     |                   |     |     |             |       |
| ------------------ | ----- | -------------- | ----- | --------- | ---------------------- | --- | ----------------- | --- | --- | ----------- | ----- |
|                    |       |                |       |           | [19] PatrickDendorfer, |     | HamidRezatofighi, |     |     | AntonMilan, | Javen |
Schiele.Posetrack:Abenchmarkforhumanposeestimation
|     |     |     |     |     | Shi, | Daniel | Cremers, | Ian Reid, | Stefan | Roth, | Konrad |
| --- | --- | --- | --- | --- | ---- | ------ | -------- | --------- | ------ | ----- | ------ |
and tracking. In IEEE Conf. Comput. Vis. Pattern Recog., Schindler, and Laura Leal-Taixe´. Mot20: A benchmark
| 2018. 4 |     |     |     |     | formultiobjecttrackingincrowdedscenes. |     |     |     |     | arXivpreprint |     |
| ------- | --- | --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | ------------- | --- |
[5] Simon Baker, Daniel Scharstein, JP Lewis, Stefan Roth, arXiv:2003.09003,2020. 2,4
| MichaelJBlack,andRichardSzeliski. |     |     | Adatabaseandeval- |     |               |     |          |         |           |        |             |
| --------------------------------- | --- | --- | ----------------- | --- | ------------- | --- | -------- | ------- | --------- | ------ | ----------- |
|                                   |     |     |                   |     | [20] J. Deng, | W.  | Dong, R. | Socher, | L.-J. Li, | K. Li, | and L. Fei- |
uation methodology for optical flow. Int. J. Comput. Vis., Fei. ImageNet: A large-scale hierarchical image database.
| 2011. 2                          |                |     |                    |              | InIEEEConf.Comput.Vis.PatternRecog.,2009. |              |           |          |          |      | 4           |
| -------------------------------- | -------------- | --- | ------------------ | ------------ | ----------------------------------------- | ------------ | --------- | -------- | -------- | ---- | ----------- |
| [6] Philipp Bergmann,            | Tim Meinhardt, | and | Laura              | Leal-Taixe´. |                                           |              |           |          |          |      |             |
|                                  |                |     |                    |              | [21] Alexey                               | Dosovitskiy, |           | Philipp  | Fischer, | Eddy | Ilg, Philip |
| Trackingwithoutbellsandwhistles. |                |     | InInt.Conf.Comput. |              |                                           |              |           |          |          |      |             |
|                                  |                |     |                    |              | Hausser,                                  | Caner        | Hazirbas, | Vladimir | Golkov,  |      | Patrick Van |
Vis.,2019. 1,2,6,7,8 Der Smagt, Daniel Cremers, and Thomas Brox. Flownet:
[7] Keni Bernardin and Rainer Stiefelhagen. Evaluating mul- Learningopticalflowwithconvolutionalnetworks. InIEEE
tiple object tracking performance: the clear mot metrics. Conf.Comput.Vis.PatternRecog.,2015. 1,3
EURASIPJournalonImageandVideoProcessing,2008:1–
[22] MarkEveringham,SMAliEslami,LucVanGool,Christo-
10,2008. 4,6,7 pherKIWilliams,JohnWinn,andAndrewZisserman. The
[8] AlexBewley, ZongyuanGe, LionelOtt, FabioRamos, and pascalvisualobjectclasseschallenge: Aretrospective. Int.
BenUpcroft. Simpleonlineandrealtimetracking. InIEEE J.Comput.Vis.,2015. 2
Int.Conf.ImageProcess.,2016.
|     |     | 8   |     |     | [23] MatteoFabbri,FabioLanzi,SimoneCalderara,StefanoAl- |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
[9] Konstantinos Bousmalis, Nathan Silberman, David Dohan, letto,andRitaCucchiara. Compressedvolumetricheatmaps
Dumitru Erhan, and Dilip Krishnan. Unsupervised pixel- formulti-person3dposeestimation. InIEEEConf.Comput.
level domain adaptation with generative adversarial net- Vis.PatternRecog.,2020. 3
works. In IEEE Conf. Comput. Vis. Pattern Recog., 2017. [24] Matteo Fabbri, Fabio Lanzi, Simone Calderara, Andrea
| 1,2 |     |     |     |     | Palazzi, | RobertoVezzani, |     | andRitaCucchiara. |     |     | Learningto |
| --- | --- | --- | --- | --- | -------- | --------------- | --- | ----------------- | --- | --- | ---------- |
[10] Guillem Braso´ and Laura Leal-Taixe´. Learning a neural detectandtrackvisibleandoccludedbodyjointsinavirtual
solverformultipleobjecttracking. InIEEEConf.Comput. world. InEur.Conf.Comput.Vis.,2018. 2,3,4,5
Vis.PatternRecog.,2020. 1,2,7,8 [25] Kuan Fang, Yu Xiang, Xiaocheng Li, and Silvio Savarese.
[11] Daniel J Butler, Jonas Wulff, Garrett B Stanley, and Recurrent autoregressive networks for online multi-object
MichaelJBlack. Anaturalisticopensourcemovieforopti- tracking. InIEEEWint.Conf.App.Comput.Vis.,2018. 1
| calflowevaluation. | InEur.Conf.Comput.Vis.,2012. |     |     | 2   |     |     |     |     |     |     |     |
| ------------------ | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[26] P.Felzenszwalb,D.Mcallester,andD.Ramanan.Adiscrim-
[12] HolgerCaesar,VarunBankiti,AlexHLang,SourabhVora, inativelytrained,multiscale,deformablepartmodel.InIEEE
VeniceErinLiong,QiangXu,AnushKrishnan,YuPan,Gi- Conf.Comput.Vis.PatternRecog.,2008. 6
ancarlo Baldan, and Oscar Beijbom. nuscenes: A multi- [27] Adrien Gaidon, Qiao Wang, Yohann Cabon, and Eleonora
modaldatasetforautonomousdriving. InIEEEConf.Com- Vig. Virtualworldsasproxyformulti-objecttrackinganal-
put.Vis.PatternRecog.,2020. 2 ysis. InIEEEConf.Comput.Vis.PatternRecog.,2016. 3
[13] QiChu,WanliOuyang,HongshengLi,XiaogangWang,Bin [28] AndreasGeiger, PhilipLenz, andRaquelUrtasun. Arewe
Liu, and Nenghai Yu. Online multi-object tracking using readyforautonomousdriving?theKITTIvisionbenchmark
|     |     |     |     |     | suite. | InIEEEConf.Comput.Vis.PatternRecog.,2012. |     |     |     |     | 2   |
| --- | --- | --- | --- | --- | ------ | ----------------------------------------- | --- | --- | --- | --- | --- |
cnn-basedsingleobjecttrackerwithspatial-temporalatten-
tionmechanism. Int.Conf.Comput.Vis.,2017. 1 [29] Thomas Golda, Tobias Kalb, Arne Schumann, and Ju¨rgen
[14] LucaCiampi,NicolaMessina,FabrizioFalchi,ClaudioGen- Beyerer.Humanposeestimationforreal-worldcrowdedsce-
naro, and Giuseppe Amato. Virtual to real adaptation of narios. InIEEEInt.Conf.Advan.VideoSignalBasedSurv.,
|                      |                           |     |     |     | 2019. | 3   |     |     |     |     |     |
| -------------------- | ------------------------- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
| pedestriandetectors. | Sensors,20(18):5250,2020. |     |     | 6   |       |     |     |     |     |     |     |
[15] Marius Cordts, Mohamed Omran, Sebastian Ramos, Timo [30] Ankur Handa, Richard A Newcombe, Adrien Angeli, and
Rehfeld, Markus Enzweiler, Rodrigo Benenson, Uwe AndrewJDavison.Real-timecameratracking:Whenishigh
Franke, Stefan Roth, and Bernt Schiele. The cityscapes frame-ratebest? InEur.Conf.Comput.Vis.,2012. 2
dataset for semantic urban scene understanding. In IEEE [31] AnkurHanda,VioricaPatraucean,VijayBadrinarayanan,Si-
Conf.Comput.Vis.PatternRecog.,2016. 2 monStent,andRobertoCipolla. Understandingrealworld
10857

indoor scenes with synthetic data. In IEEE Conf. Comput. [48] Chunze Lin, Jiwen Lu, Gang Wang, and Jie Zhou.
Vis.PatternRecog.,2016. 3 Graininess-awaredeepfeaturelearningforpedestriandetec-
[32] Ankur Handa, Thomas Whelan, John McDonald, and An- tion. InEur.Conf.Comput.Vis.,2018. 6
drewJDavison. Abenchmarkforrgb-dvisualodometry,3d [49] Tsung-YiLin,MichaelMaire,SergeBelongie,JamesHays,
reconstruction and slam. In IEEE Int. Conf. Robotics and PietroPerona,DevaRamanan,PiotrDolla´r,andC.Lawrence
Autom.,2014. 2 Zitnick. MicrosoftCOCO:Commonobjectsincontext. In
[33] Adam Harvey and Jules LaPlace. Megapixels: origins, Eur.Conf.Comput.Vis.,2014.
2,4,6,8
| ethics, | and privacy |     | implications | of publicly | available | face |                                                       |     |     |     |     |     |      |
| ------- | ----------- | --- | ------------ | ----------- | --------- | ---- | ----------------------------------------------------- | --- | --- | --- | --- | --- | ---- |
|         |             |     |              |             |           |      | [50] JonathonLuiten,PaulVoigtlaender,andBastianLeibe. |     |     |     |     |     | Pre- |
recognitionimagedatasets. Megapixels,2019. 1,2,6 mvos: Proposal-generation, refinement and merging for
[34] K. He, G. Gkioxari, P. Dolla´r, and R. Girshick. Mask R- video object segmentation. In Asian Conf. Comput. Vis.,
| CNN.        | InInt.Conf.Comput.Vis.,2017. |     |                   |     | 4               |     |                   |     |                |     |                 |     |          |
| ----------- | ---------------------------- | --- | ----------------- | --- | --------------- | --- | ----------------- | --- | -------------- | --- | --------------- | --- | -------- |
|             |                              |     |                   |     |                 |     | 2018.             | 3   |                |     |                 |     |          |
| [35] Andrea | Hornakova,                   |     | Roberto Henschel, |     | Bodo Rosenhahn, |     |                   |     |                |     |                 |     |          |
|             |                              |     |                   |     |                 |     | [51] JavierMarin, |     | DavidVa´zquez, |     | DavidGero´nimo, |     | andAnto- |
and Paul Swoboda. Lifted disjoint paths with application nioMLo´pez. Learningappearanceinvirtualscenariosfor
inmultipleobjecttracking.InIEEEInt.Conf.Mach.Learn.,
|       |     |     |     |     |     |     | pedestrian   | detection. |     | In IEEE | Conf. | Comput. | Vis. Pattern |
| ----- | --- | --- | --- | --- | --- | --- | ------------ | ---------- | --- | ------- | ----- | ------- | ------------ |
| 2020. | 7,8 |     |     |     |     |     |              |            |     |         |       |         |              |
|       |     |     |     |     |     |     | Recog.,2010. |            | 3   |         |       |         |              |
[36] Hou-NingHu,Qi-ZhiCai,DequanWang,JiLin,MinSun,
|         |               |     |                 |     |             |           | [52] Nikolaus                                      | Mayer, | Eddy | Ilg, Philipp | Fischer, | Caner | Hazir- |
| ------- | ------------- | --- | --------------- | --- | ----------- | --------- | -------------------------------------------------- | ------ | ---- | ------------ | -------- | ----- | ------ |
| Philipp | Kra¨henbu¨hl, |     | Trevor Darrell, | and | Fisher      | Yu. Joint |                                                    |        |      |              |          |       |        |
|         |               |     |                 |     | InInt.Conf. |           | bas,DanielCremers,AlexeyDosovitskiy,andThomasBrox. |        |      |              |          |       |        |
monocular3dvehicledetectionandtracking.
Whatmakesgoodsynthetictrainingdataforlearningdispar-
| Comput.Vis.,2019. |     |     | 3   |     |     |     |                              |     |     |     |                         |     |     |
| ----------------- | --- | --- | --- | --- | --- | --- | ---------------------------- | --- | --- | --- | ----------------------- | --- | --- |
|                   |     |     |     |     |     |     | ityandopticalflowestimation? |     |     |     | Int.J.Comput.Vis.,2018. |     |     |
[37] Yuan-TingHu,Hong-ShuoChen,KexinHui,Jia-BinHuang,
2
| andAlexanderGSchwing. |     |     | Sail-vos: | Semanticamodalin- |     |     |     |     |     |     |     |     |     |
| --------------------- | --- | --- | --------- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
stance level video object segmentation-a synthetic dataset [53] NikolausMayer, EddyIlg, PhilipHausser, PhilippFischer,
InIEEEConf.Comput.Vis.PatternRecog., DanielCremers,AlexeyDosovitskiy,andThomasBrox. A
andbaselines.
|       |     |     |     |     |     |     | large | dataset | to train | convolutional | networks | for | disparity, |
| ----- | --- | --- | --- | --- | --- | --- | ----- | ------- | -------- | ------------- | -------- | --- | ---------- |
| 2019. | 3   |     |     |     |     |     |       |         |          |               |          |     |            |
opticalflow,andsceneflowestimation.InIEEEConf.Com-
| [38] YanruHuang, |            | FeiyuZhu, | ZheniZeng,     |            | XiQiu, YuanShen, |            |                             |     |     |     |     |     |     |
| ---------------- | ---------- | --------- | -------------- | ---------- | ---------------- | ---------- | --------------------------- | --- | --- | --- | --- | --- | --- |
|                  |            |           |                |            |                  |            | put.Vis.PatternRecog.,2016. |     |     |     | 2   |     |     |
| and              | Jianan Wu. | Sqe:      | a self quality | evaluation |                  | metric for |                             |     |     |     |     |     |     |
parameters optimization in multi-object tracking. In IEEE [54] AntonMilan,Laura.Leal-Taixe´,IanReid,StefanRoth,and
|                                     |     |     |     |     |     |     | Konrad    | Schindler.                          |     | MOT16: A | benchmark | for | multi-object |
| ----------------------------------- | --- | --- | --- | --- | --- | --- | --------- | ----------------------------------- | --- | -------- | --------- | --- | ------------ |
| Conf.Comput.Vis.PatternRecog.,2020. |     |     |     |     | 1   |     |           |                                     |     |          |           |     |              |
|                                     |     |     |     |     |     |     | tracking. | arXivpreprintarXiv:1603.00831,2016. |     |          |           |     | 1,2,4        |
[39] MatthewJohnson-Roberson,CharlesBarto,RounakMehta,
Sharath Nittur Sridhar, Karl Rosaen, and Ram Vasudevan. [55] GerhardNeuhold, TobiasOllmann, SRotaBulo, andPeter
Driving in the matrix: Can virtual worlds replace human- Kontschieder. TheMapillaryVistasdatasetforsemanticun-
generatedannotationsforrealworldtasks? IEEEInt.Conf. derstandingofstreetscenes.InInt.Conf.Comput.Vis.,2017.
| RoboticsandAutom.,2017. |     |     | 3   |     |     |     | 8   |     |     |     |     |     |     |
| ----------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[40] BilianaKaneva,AntonioTorralba,andWilliamTFreeman. [56] AljosˇaOsˇep,WolfgangMehner,MarkusMathias,andBas-
Evaluation of image features using a photorealistic virtual tian Leibe. Combined image- and world-space tracking in
world. InInt.Conf.Comput.Vis.,2011. 2 trafficscenes.InIEEEInt.Conf.RoboticsandAutom.,2017.
| [41] Chanho | Kim, | Fuxin | Li, Arridhana | Ciptadi, | and | James M. |     |     |     |     |     |     |     |
| ----------- | ---- | ----- | ------------- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
3
Rehg. Multiplehypothesistrackingrevisited. InInt.Conf. [57] AbhishekPatil,SrikanthMalla,HaimingGang,andYi-Ting
Comput.Vis.,2015. 1 Chen. Theh3ddatasetforfull-surround3dmulti-objectde-
| [42] Chanho | Kim, | Fuxin | Li, and James | M.  | Rehg. Multi-object |     |                                         |     |     |     |     |     |            |
| ----------- | ---- | ----- | ------------- | --- | ------------------ | --- | --------------------------------------- | --- | --- | --- | --- | --- | ---------- |
|             |      |       |               |     |                    |     | tectionandtrackingincrowdedurbanscenes. |     |     |     |     |     | InIEEEInt. |
trackingwithneuralgatingusingbilinearlstm.InEur.Conf.
|                             |                            |          |                 |                 |      |           | Conf.RoboticsandAutom.,2019. |        |                                     |              | 2              |     |             |
| --------------------------- | -------------------------- | -------- | --------------- | --------------- | ---- | --------- | ---------------------------- | ------ | ----------------------------------- | ------------ | -------------- | --- | ----------- |
| Comput.Vis.,2018.           |                            |          | 1               |                 |      |           |                              |        |                                     |              |                |     |             |
|                             |                            |          |                 |                 |      |           | [58] Joseph                  | Redmon | and                                 | Ali Farhadi. | Yolov3:        | An  | incremental |
| [43] Dahun                  | Kim,                       | Sanghyun | Woo, Joon-Young |                 | Lee, | and In So |                              |        |                                     |              |                |     |             |
|                             |                            |          |                 |                 |      |           | improvement.                 |        | arXivpreprintarXiv:1804.02767,2018. |              |                |     | 4           |
| Kweon.                      | Videopanopticsegmentation. |          |                 | InIEEEConf.Com- |      |           |                              |        |                                     |              |                |     |             |
|                             |                            |          |                 |                 |      |           | [59] Shaoqing                | Ren,   | Kaiming                             | He,          | Ross Girshick, | and | Jian Sun.   |
| put.Vis.PatternRecog.,2020. |                            |          | 2,3,4,5         |                 |      |           |                              |        |                                     |              |                |     |             |
FasterR-CNN:Towardsreal-timeobjectdetectionwithre-
| [44] PhilippKra¨henbu¨hl. |     |     | Freesupervisionfromvideogames. |     |     | In  |     |     |     |     |     |     |     |
| ------------------------- | --- | --- | ------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
IEEEConf.Comput.Vis.PatternRecog.,2018. gion proposal networks. In Adv. Neural Inform. Process.
1,2,3,4
|            |                                            |     |                         |     |     |        | Syst.,2015.  |     | 4,6      |         |         |             |         |
| ---------- | ------------------------------------------ | --- | ----------------------- | --- | --- | ------ | ------------ | --- | -------- | ------- | ------- | ----------- | ------- |
| [45] Laura | Leal-Taixe´,                               |     | Cristian Canton-Ferrer, |     | and | Konrad |              |     |          |         |         |             |         |
|            |                                            |     |                         |     |     |        | [60] Stephan | R   | Richter, | Zeeshan | Hayder, | and Vladlen | Koltun. |
| Schindler. | Learningbytracking:Siamesecnnforrobusttar- |     |                         |     |     |        |              |     |          |         |         |             |         |
|            |                                            |     |                         |     |     |        |              |     |          | Int.    | Conf.   | Comput.     | Vis.,   |
getassociation. CVPRWorkshops,2016. 1 Playing for benchmarks. In 2017.
| [46] Bastian | Leibe,  | Konrad                                | Schindler, | Nico | Cornelis, | and     | 2,3,4                                                   |         |     |       |        |            |          |
| ------------ | ------- | ------------------------------------- | ---------- | ---- | --------- | ------- | ------------------------------------------------------- | ------- | --- | ----- | ------ | ---------- | -------- |
|              |         |                                       |            |      |           |         | [61] StephanRRichter,VibhavVineet,StefanRoth,andVladlen |         |     |       |        |            |          |
| LucVanGool.  |         | Coupledobjectdetectionandtrackingfrom |            |      |           |         |                                                         |         |     |       |        |            |          |
|              |         |                                       |            |      |           |         | Koltun.                                                 | Playing | for | data: | Ground | truth from | computer |
| static       | cameras | and moving                            | vehicles.  | IEEE | Trans.    | Pattern |                                                         |         |     |       |        |            |          |
Anal.Mach.Intell.,30(10):1683–1698,2008. 3 games. InEur.Conf.Comput.Vis.,2016. 3
[47] WeiLi,RuiZhao,TongXiao,andXiaogangWang. Deep- [62] ErgysRistani,FrancescoSolera,RogerZou,RitaCucchiara,
reid: Deep filter pairing neural network for person re- andCarloTomasi. Performancemeasuresandadatasetfor
identification. In IEEE Conf. Comput. Vis. Pattern Recog., multi-target, multi-cameratracking. InEur.Conf.Comput.
| 2014. | 2,4,6 |     |     |     |     |     | Vis.,2016. |     | 1,6 |     |     |     |     |
| ----- | ----- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
10858

[63] German Ros, Laura Sellart, Joanna Materzynska, David [76] YongxinWang,XinshuoWeng,andKrisKitani.Jointdetec-
Vazquez,andAntonioMLopez.Thesynthiadataset:Alarge tion and multi-object tracking with graph neural networks.
collectionofsyntheticimagesforsemanticsegmentationof InIEEEConf.Comput.Vis.PatternRecog.,2020. 6
urban scenes. In IEEE Conf. Comput. Vis. Pattern Recog., [77] Longyin Wen, Dawei Du, Zhaowei Cai, Zhen Lei, Ming-
| 2016. | 3   |     |     |     |     |     | Ching | Chang, | Honggang | Qi, | Jongwoo | Lim, Ming-Hsuan |     |
| ----- | --- | --- | --- | --- | --- | --- | ----- | ------ | -------- | --- | ------- | --------------- | --- |
[64] OlgaRussakovsky,JiaDeng,HaoSu,JonathanKrause,San- Yang,andSiweiLyu.Ua-detrac:Anewbenchmarkandpro-
jeevSatheesh,SeanMa,ZhihengHuang,AndrejKarpathy, tocolformulti-objectdetectionandtracking. arXivpreprint
Aditya Khosla, Michael Bernstein, et al. Imagenet large arXiv:1511.04136,2015.
2
scalevisualrecognitionchallenge.Int.J.Comput.Vis.,2015. [78] YihongXu,AljosˇaOsˇep,YutongBan,RaduHoraud,Laura
| 2   |     |     |     |     |     |     | Leal-Taixe´,andXavierAlameda-Pineda. |     |     |     |     | Howtotrainyour |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------------------ | --- | --- | --- | --- | -------------- | --- |
[65] SamuelSchulter,PaulVernaza,WongunChoi,andManmo- deepmulti-objecttracker. InIEEEConf.Comput.Vis.Pat-
| hanKrishnaChandraker.Deepnetworkflowformulti-object |                                           |     |     |     |     |     | ternRecog.,2020.                                      |     | 1   |     |     |               |     |
| --------------------------------------------------- | ----------------------------------------- | --- | --- | --- | --- | --- | ----------------------------------------------------- | --- | --- | --- | --- | ------------- | --- |
| tracking.                                           | InIEEEConf.Comput.Vis.PatternRecog.,2017. |     |     |     |     |     |                                                       |     |     |     |     |               |     |
|                                                     |                                           |     |     |     |     |     | [79] JianweiYang,DeviParikh,andDhruvBatra.            |     |     |     |     | Jointunsuper- |     |
| 1                                                   |                                           |     |     |     |     |     | visedlearningofdeeprepresentationsandimageclusters.In |     |     |     |     |               |     |
[66] Shuai Shao, Zijian Zhao, Boxun Li, Tete Xiao, Gang Yu, IEEEConf.Comput.Vis.PatternRecog.,2016. 6,7
| Xiangyu | Zhang, | and Jian | Sun. | Crowdhuman: |     | A bench- |     |     |     |     |     |     |     |
| ------- | ------ | -------- | ---- | ----------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
[80] JunboYin,WenguanWang,QinghaoMeng,RuigangYang,
| mark                   | for detecting | human | in  | a crowd. | arXiv | preprint |                                     |     |       |           |                 |     |          |
| ---------------------- | ------------- | ----- | --- | -------- | ----- | -------- | ----------------------------------- | --- | ----- | --------- | --------------- | --- | -------- |
|                        |               |       |     |          |       |          | and Jianbing                        |     | Shen. | A unified | object motion   | and | affinity |
| arXiv:1805.00123,2018. |               |       | 4,7 |          |       |          |                                     |     |       |           |                 |     |          |
|                        |               |       |     |          |       |          | modelforonlinemulti-objecttracking. |     |       |           | InIEEEConf.Com- |     |          |
[67] TobySharp,CemKeskin,DuncanRobertson,JonathanTay- put.Vis.PatternRecog.,2020. 1
lor,JamieShotton,DavidKim,ChristophRhemann,IdoLe-
|                                     |     |     |     |     |                  |     | [81] Fisher | Yu, Haofeng | Chen, | Xin      | Wang, Wenqi | Xian, | Yingy- |
| ----------------------------------- | --- | --- | --- | --- | ---------------- | --- | ----------- | ----------- | ----- | -------- | ----------- | ----- | ------ |
| ichter,AlonVinnikov,YichenWei,etal. |     |     |     |     | Accurate,robust, |     |             |             |       |          |             |       |        |
|                                     |     |     |     |     |                  |     | ing Chen,   | Fangchen    | Liu,  | Vashisht | Madhavan,   | and   | Trevor |
andflexiblereal-timehandtracking.InACMconf.onhuman
|                            |     |     |     |     |     |     | Darrell.                | Bdd100k: | A   | diverse driving            | dataset | for heteroge- |     |
| -------------------------- | --- | --- | --- | --- | --- | --- | ----------------------- | -------- | --- | -------------------------- | ------- | ------------- | --- |
| factorsincomput.sys.,2015. |     |     | 3   |     |     |     |                         |          |     |                            |         |               |     |
|                            |     |     |     |     |     |     | neousmultitasklearning. |          |     | InIEEEConf.Comput.Vis.Pat- |         |               |     |
[68] Jamie Shotton, Ross Girshick, Andrew Fitzgibbon, Toby ternRecog.,2020. 2
| Sharp, | Mat | Cook, Mark | Finocchio, | Richard | Moore, | Push- |     |     |     |     |     |     |     |
| ------ | --- | ---------- | ---------- | ------- | ------ | ----- | --- | --- | --- | --- | --- | --- | --- |
[82] ZichaoZhang,HenriRebecq,ChristianForster,andDavide
| meet | Kohli, | Antonio Criminisi, |     | Alex Kipman, |     | et al. Effi- |             |     |                                          |     |     |     |     |
| ---- | ------ | ------------------ | --- | ------------ | --- | ------------ | ----------- | --- | ---------------------------------------- | --- | --- | --- | --- |
|      |        |                    |     |              |     |              | Scaramuzza. |     | Benefitoflargefield-of-viewcamerasforvi- |     |     |     |     |
cienthumanposeestimationfromsingledepthimages.IEEE
|     |     |     |     |     |     |     | sual odometry. |     | In IEEE | Int. | Conf. Robotics | and | Autom., |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- | ------- | ---- | -------------- | --- | ------- |
Trans.PatternAnal.Mach.Intell.,2012.
|                |                                           |               |            |               | 3              |        | 2016.               | 2      |                              |                                  |                |       |       |
| -------------- | ----------------------------------------- | ------------- | ---------- | ------------- | -------------- | ------ | ------------------- | ------ | ---------------------------- | -------------------------------- | -------------- | ----- | ----- |
| [69] JeanySon, | MooyeolBaek,                              |               | MinsuCho,  |               | andBohyungHan. |        |                     |        |                              |                                  |                |       |       |
|                |                                           |               |            |               |                |        | [83] Liang          | Zheng, | Liyue Shen,                  | Lu                               | Tian, Shengjin | Wang, | Jing- |
| Multi-object   |                                           | tracking with | quadruplet | convolutional |                | neural |                     |        |                              |                                  |                |       |       |
|                |                                           |               |            |               |                |        | dongWang,andQiTian. |        |                              | Scalablepersonre-identification: |                |       |       |
| networks.      | InIEEEConf.Comput.Vis.PatternRecog.,2017. |               |            |               |                |        |                     |        |                              |                                  |                |       |       |
|                |                                           |               |            |               |                |        | Abenchmark.         |        | InInt.Conf.Comput.Vis.,2015. |                                  |                | 2,4,6 |       |
1
|               |        |              |     |        |            |          | [84] Xingyi | Zhou, | Vladlen | Koltun, | and Philipp | Kra¨henbu¨hl. |     |
| ------------- | ------ | ------------ | --- | ------ | ---------- | -------- | ----------- | ----- | ------- | ------- | ----------- | ------------- | --- |
| [70] Pei Sun, | Henrik | Kretzschmar, |     | Xerxes | Dotiwalla, | Aurelien |             |       |         |         |             |               |     |
Trackingobjectsaspoints.InEur.Conf.Comput.Vis.,2020.
Chouard,VijaysaiPatnaik,PaulTsui,JamesGuo,YinZhou,
6,7,8
YuningChai,BenjaminCaine,etal.Scalabilityinperception
|     |     |     |     |     |     |     | [85] XingyiZhou,DequanWang,andPhilippKra¨henbu¨hl. |     |     |     |     |     | Ob- |
| --- | --- | --- | --- | --- | --- | --- | -------------------------------------------------- | --- | --- | --- | --- | --- | --- |
forautonomousdriving:Waymoopendataset.InIEEEConf.
|                                |      |                |     |         |                    |           | jectsaspoints. |     | arXivpreprintarXiv:1904.07850,2019. |     |     |     | 4   |
| ------------------------------ | ---- | -------------- | --- | ------- | ------------------ | --------- | -------------- | --- | ----------------------------------- | --- | --- | --- | --- |
| Comput.Vis.PatternRecog.,2020. |      |                |     | 2       |                    |           |                |     |                                     |     |     |     |     |
| [71] ShiJie                    | Sun, | Naveed Akhtar, |     | XiangYu | Song,              | HuanSheng |                |     |                                     |     |     |     |     |
| Song,AjmalMian,andMubarakShah. |      |                |     |         | Simultaneousdetec- |           |                |     |                                     |     |     |     |     |
tionandtrackingwithmotionmodellingformultipleobject
| tracking. | InEur.Conf.Comput.Vis.,2020. |     |     |     | 3   |     |     |     |     |     |     |     |     |
| --------- | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[72] JoshTobin,RachelFong,AlexRay,JonasSchneider,Woj-
| ciechZaremba, |     | andPieterAbbeel. |     | Domainrandomization |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ---------------- | --- | ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
fortransferringdeepneuralnetworksfromsimulationtothe
| realworld.                              | 2017.     | 2,3      |          |             |              |           |     |     |     |     |     |     |     |
| --------------------------------------- | --------- | -------- | -------- | ----------- | ------------ | --------- | --- | --- | --- | --- | --- | --- | --- |
| [73] Jonathan                           | Tremblay, | Aayush   | Prakash, | David       | Acuna,       | Mark      |     |     |     |     |     |     |     |
| Brophy,                                 | Varun     | Jampani, | Cem      | Anil, Thang | To,          | Eric Cam- |     |     |     |     |     |     |     |
| eracci,ShaadBoochoon,andStanBirchfield. |           |          |          |             | Trainingdeep |           |     |     |     |     |     |     |     |
networkswithsyntheticdata:Bridgingtherealitygapbydo-
| mainrandomization. |               | InCVPRWorkshops,2018. |        |         |         | 2    |     |     |     |     |     |     |     |
| ------------------ | ------------- | --------------------- | ------ | ------- | ------- | ---- | --- | --- | --- | --- | --- | --- | --- |
| [74] Gul           | Varol, Javier | Romero,               | Xavier | Martin, | Naureen | Mah- |     |     |     |     |     |     |     |
mood,MichaelJBlack,IvanLaptev,andCordeliaSchmid.
| Learning                            | from          | synthetic | humans. | In IEEE           | Conf.       | Comput.  |     |     |     |     |     |     |     |
| ----------------------------------- | ------------- | --------- | ------- | ----------------- | ----------- | -------- | --- | --- | --- | --- | --- | --- | --- |
| Vis.PatternRecog.,2017.             |               |           | 3       |                   |             |          |     |     |     |     |     |     |     |
| [75] Paul                           | Voigtlaender, | Michael   | Krause, | Aljos¨a           | Os¨ep,      | Jonathon |     |     |     |     |     |     |     |
| Luiten,                             | B.B.G         | Sekar,    | Andreas | Geiger,           | and Bastian | Leibe.   |     |     |     |     |     |     |     |
| MOTS:                               | Multi-object  | tracking  |         | and segmentation. |             | In IEEE  |     |     |     |     |     |     |     |
| Conf.Comput.Vis.PatternRecog.,2019. |               |           |         |                   | 1,2,4,7,8   |          |     |     |     |     |     |     |     |
10859