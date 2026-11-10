IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 1
| NWPU-Crowd: |     |       |     |     | A        | Large-Scale |     |     |              | Benchmark |     |     |     |     | for |
| ----------- | --- | ----- | --- | --- | -------- | ----------- | --- | --- | ------------ | --------- | --- | --- | --- | --- | --- |
|             |     | Crowd |     |     | Counting |             |     | and | Localization |           |     |     |     |     |     |
Qi Wang, Senior Member, IEEE, Junyu Gao, Student Member, IEEE, Wei Lin,
|     |     |     |     |     |     | Xuelong | Li*, | Fellow, IEEE |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------- | ---- | ------------ | --- | --- | --- | --- | --- | --- | --- |
Abstract—Inthelastdecade,crowdcountingandlocalizationattractmuchattentionofresearchersduetoitswide-spread
applications,includingcrowdmonitoring,publicsafety,spacedesign,etc.ManyConvolutionalNeuralNetworks(CNN)aredesignedfor
tacklingthistask.However,currentlyreleaseddatasetsaresosmall-scalethattheycannotmeettheneedsofthesupervised
CNN-basedalgorithms.Toremedythisproblem,weconstructalarge-scalecongestedcrowdcountingandlocalizationdataset,
0202 guA 4  ]VC.sc[  4v06330.1002:viXra NWPU-Crowd,consistingof5,109images,inatotalof2,133,375annotatedheadswithpointsandboxes.Comparedwithother
real-worlddatasets,itcontainsvariousilluminationscenesandhasthelargestdensityrange(0∼20,033).Besides,abenchmark
websiteisdevelopedforimpartiallyevaluatingthedifferentmethods,whichallowsresearcherstosubmittheresultsofthetestset.
Basedontheproposeddataset,wefurtherdescribethedatacharacteristics,evaluatetheperformanceofsomemainstream
state-of-the-art(SOTA)methods,andanalyzethenewproblemsthatariseonthenewdata.What’smore,thebenchmarkisdeployed
athttps://www.crowdbenchmark.com/,andthedataset/code/models/resultsareavailableat
https://gjy3035.github.io/NWPU-Crowd-Sample-Code/.
IndexTerms—Crowdcounting,crowdlocalization,crowdanalysis,benchmarkwebsite.
(cid:70)
1 INTRODUCTION total of 1.25 million annotated instances, which is still unable to
meettheneedsofcurrentdeeplearningmethods.Moreover,some
| C ROWD        | analysis | is       | an essential |     | task in the | field   | of video |                                                           |     |     |     |     |     |     |     |
| ------------- | -------- | -------- | ------------ | --- | ----------- | ------- | -------- | --------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|               |          |          |              |     |             |         |          | works [9],[15]focusonthecrowdlocalizationtaskthatproduces |     |     |     |     |     |     |     |
| surveillance. |          | Accurate | analysis     |     | for crowd   | motion, | human    |                                                           |     |     |     |     |     |     |     |
point-wisepredictionsforeachinstance.However,thetraditional
behavior,populationdensityiscrucialtopublicsafety,urbanspace datasets do not contain box-level labels, which makes it hard to
design,etc.Crowdcountingandlocalizationarefundamentaltasks
evaluatethelocalizationperformanceusingauniformmetric.Fur-
inthefieldofcrowdanalysis,whichservehigh-leveltasks,suchas
|     |     |     |     |     |     |     |     | thermore, | there | is not | an impartial | evaluation |     | benchmark, | which |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ----- | ------ | ------------ | ---------- | --- | ---------- | ----- |
crowdflowestimation[1]andpedestriantracking[2].Duetothe
potentiallyrestrictsfurtherdevelopmentofcrowdcounting.Bythe
importanceofcrowdcounting,manyresearchers[3],[4],[5]pay way,somemethods1
mayusemistakenlabelstoevaluatemodels,
attentiontoitandachievequiteafewsignificantimprovementsin
|             |             |            |     |      |                 |     |         | which is | also not | accurate. | Reviewing |     | some | benchmarks | in other |
| ----------- | ----------- | ---------- | --- | ---- | --------------- | --- | ------- | -------- | -------- | --------- | --------- | --- | ---- | ---------- | -------- |
| this field. | Especially, | benefiting |     | from | the development |     | of deep |          |          |           |           |     |      |            |          |
fields,CityScapes[16]andMicrosoftCOCO[13],theyallowthe
| learning | in computer |          | vision,         | the counting | performance |     | on the   |             |           |       |               |           |          |              |             |
| -------- | ----------- | -------- | --------------- | ------------ | ----------- | --- | -------- | ----------- | --------- | ----- | ------------- | --------- | -------- | ------------ | ----------- |
|          |             |          |                 |              |             |     |          | researchers | to submit |       | their results | of        | the test | set and      | impartially |
| datasets | [6], [7],   | [8], [9] | is continuously |              | refreshed   | by  | Convolu- |             |           |       |               |           |          |              |             |
|          |             |          |                 |              |             |     |          | evaluate    | them,     | which | facilitates   | the study | of       | methodology. | Thus,       |
tionalNeuralNetworks(CNN)-basedmethods[10],[11],[12].
anequitableevaluationplatformisimportantforthecommunity.
| The            | CNN-based    | methods    | need        | to             | learn discriminate |               | features |             |               |              |           |           |             |              |           |
| -------------- | ------------ | ---------- | ----------- | -------------- | ------------------ | ------------- | -------- | ----------- | ------------- | ------------ | --------- | --------- | ----------- | ------------ | --------- |
|                |              |            |             |                |                    |               |          | Considering |               | the problems | mentioned |           | above,      | in this      | paper, we |
| from a         | multitude    | of labeled | data,       | so             | a large-scale      | dataset       | can      |             |               |              |           |           |             |              |           |
|                |              |            |             |                |                    |               |          | construct   | a large-scale |              | crowd     | counting  | and         | localization | dataset,  |
| effectively    | promote      | the        | development |                | of visual          | technologies. |          | It          |               |              |           |           |             |              |           |
|                |              |            |             |                |                    |               |          | named as    | NWPU-Crowd,   |              | and       | develop   | a           | benchmark    | website   |
| is verified    | in many      | existing   | tasks,      | such           | as object          | detection     | [13]     |             |               |              |           |           |             |              |           |
|                |              |            |             |                |                    |               |          | to boost    | the community |              | of crowd  | analysis. |             | Compared     | with the  |
| and semantic   | segmentation |            | [14].       | However,       | the currently      |               | released |             |               |              |           |           |             |              |           |
|                |              |            |             |                |                    |               |          | existing    | congested     | datasets,    | the       | proposed  | NWPU-Crowd  |              | has the   |
| crowd counting |              | datasets   | are         | so small-scale | that               | most          | deep-    |             |               |              |           |           |             |              |           |
|                |              |            |             |                |                    |               |          | following   | main          | advantages:  | 1)        | This is   | the largest | crowd        | counting  |
learning-based methods are prone to overfit the data. According andlocalizationdataset,consistingof5,109imagesandcontain-
| to the statistics, |     | UCF-QNRF | [9] | is the | largest released | congested |     |     |     |     |     |     |     |     |     |
| ------------------ | --- | -------- | --- | ------ | ---------------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ing2,133,375annotatedinstances;2)Itintroducessomenegative
crowdcountingdataset.Still,itcontainsonly1,535samples,ina
|     |     |     |     |     |     |     |     | samples | like high-density |     | crowd | images | to assess | the | robustness |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----------------- | --- | ----- | ------ | --------- | --- | ---------- |
ofmodels;3)InNWPU-Crowd,thenumberofannotatedobjects
• XuelongLiisthecorrespondingauthor. range,0 ∼ 20,033.MoreconcretefeaturesaredescribedinSec-
• QiWang,JunyuGao,WeiLin,andXuelongLiarewiththeSchoolofCom- tion3.3.Table1illustratesthedetailedstatisticsoftenmainstream
puterScienceandwiththeCenterforOpticalImageryAnalysisandLearn-
real-worlddatasetsandtheproposedNWPU-Crowd.
| ing (OPTIMAL), |     | Northwestern |     | Polytechnical | University, | Xi’an | 710072, |     |     |     |     |     |     |     |     |
| -------------- | --- | ------------ | --- | ------------- | ----------- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
Shaanxi,China.E-mails:crabwq@gmail.com,gjy3035@gmail.com,elon- BasedontheproposedNWPU-Crowd,severalexperimentsof
lin24@gmail.com,li@nwpu.edu.cn. some classical and state-of-the-art methods are conducted. After
• (cid:13)c20XXIEEE.Personaluseofthismaterialispermitted.Permissionfrom further analyzing their results, an interesting phenomenon on the
IEEEmustbeobtainedforallotheruses,inanycurrentorfuturemedia,
includingreprinting/republishingthismaterialforadvertisingorpromo- proposed dataset is found: diverse data makes it difficult for
tionalpurposes,creatingnewcollectiveworks,forresaleorredistribution counting networks to learn useful and distinguishable features,
toserversorlists,orreuseofanycopyrightedcomponentofthisworkin
otherworks.
1.https://github.com/gjy3035/Awesome-Crowd-Counting/issues/78

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 2
TABLE1:StatisticsofthetenmainstreamcrowdcountingdatasetsandNWPU-Crowd.
|     |     | Number | Avg.Resolution |     | CountStatistics |     | Extreme | Unseen |     | Category-wise | Box-level |     |
| --- | --- | ------ | -------------- | --- | --------------- | --- | ------- | ------ | --- | ------------- | --------- | --- |
Dataset
|     |     | ofImages | (H×W) |     | Total | Min Ave | Max Congestion | TestLabels |     | Evaluation | Label |     |
| --- | --- | -------- | ----- | --- | ----- | ------- | -------------- | ---------- | --- | ---------- | ----- | --- |
UCSD[6] 2,000 158×238 49,885 11 25 46 (cid:55) (cid:55) (cid:55) (cid:55)
Mall[17] 2,000 480×640 62,325 13 31 53 (cid:55) (cid:55) (cid:55) (cid:55)
WorldExpo’10[8] 3,980 576×720 199,923 1 50 253 (cid:55) (cid:55) (cid:52) (cid:55)
ShanghaiTechPartB[7] 716 768×1024 88,488 9 123 578 (cid:55) (cid:55) (cid:55) (cid:55)
|     |                |        | 840×1342 |         |     |            | (cid:55) |     | (cid:55) | (cid:55) | (cid:55) |     |
| --- | -------------- | ------ | -------- | ------- | --- | ---------- | -------- | --- | -------- | -------- | -------- | --- |
|     | Crowd Surv[18] | 13,945 |          | 386,513 |     | 2 35 1,420 |          |     |          |          |          |     |
UCF CC 50[19] 50 2101×2888 63,974 94 1,279 4,543 (cid:52) (cid:55) (cid:55) (cid:55)
ShanghaiTechPartA[7] 482 589×868 241,677 33 501 3,139 (cid:52) (cid:55) (cid:55) (cid:55)
|     |             |       |           |           |     |               | (cid:52) |     | (cid:55) | (cid:55) | (cid:55) |     |
| --- | ----------- | ----- | --------- | --------- | --- | ------------- | -------- | --- | -------- | -------- | -------- | --- |
|     | UCF-QNRF[9] | 1,535 | 2013×2902 | 1,251,642 |     | 49 815 12,865 |          |     |          |          |          |     |
GCC(synthetic) [20] 15,212 1080×1920 7,625,843 0 501 3,995 (cid:52) (cid:55) (cid:52) (cid:55)
JHU-CROWD++[21],[22] 4,372 910×1430 1,515,005 0 346 25,791 (cid:52) (cid:55) (cid:52) (cid:52)
NWPU-Crowd 5,109 2191×3209 2,133,375 0 418 20,033 (cid:52) (cid:52) (cid:52) (cid:52)
which does not appear or is ignored in the previous datasets. game (Grand Theft Auto V, GTA V), a total of 15,212 images.
Specifically, 1) there are many error estimations on negative ThemainadvantageofGCCisthatitcanprovideaccuratelabels
samples;2)thedataofdifferentsceneattributes(densityleveland (point and mask) and diverse environments. However, there are
luminance) have a significant influence on each other. Therefore, manydomainshifts/gapsbetweensyntheticandrealdata,limiting
itisaresearchtrendonhowtoalleviatetheabovetwoproblems. their practical values. Therefore, it is necessary to build a large-
What’smore,forlocalizationtask,wedesignareasonablemetric scale real-world dataset. Compared with GCC, the advantages of
andprovidesomesimplebaselinemodels. NWPU-Crowdare:morenaturalpersonmodels,crowdscenesand
In summary, we believe that the proposed large-scale dataset environment(weathers,light,etc.).
willpromotetheapplicationofcrowdcountingandlocalizationin In addition to the aforementioned datasets, there are also
practiceandattractmoreattentiontotacklingtheaforementioned other crowd counting datasets with their specific characteristics.
problems. SmartCity [24] focuses on some typical scenes, such as sidewalk
|           |       |     |     |     |     | and subway. | ShanghaiTechRGBD |        |     | [25] records  | the RGBD      | crowd |
| --------- | ----- | --- | --- | --- | --- | ----------- | ---------------- | ------ | --- | ------------- | ------------- | ----- |
|           |       |     |     |     |     | images      | with a stereo    | camera | for | concentrating | on pedestrian |       |
| 2 RELATED | WORKS |     |     |     |     |             |                  |        |     |               |               |       |
countsandlocalization.Fudan-ShanghaiTech[26]andVenice[27]
The existing crowd counting datasets mainly contain two types: capturethevideosequencesfortemporalcrowdcounting.
surveillance-scenedatasetsandgeneral-scenedatasets.Theformer Droneview. Forsomebigscenes(suchasstadium,plaza)orsome
commonly records crowd in particular scenarios, of which the largerallyevents(ceremony,hajj,etc.),theabovetraditionalfixed
data consistency is obvious. For the latter, the crowd samples surveillancecameraisnotsuitableduetoitssmallfieldofview.To
are collected from the Internet. Thus, there are more perspective tacklethisproblem,someotherdatasetsarecollectedthroughthe
variations, occlusions, and extreme congestion in these datasets. DroneorUnmannedAerialVehicle(UAV).Benefitingfromtheir
|                      |           |        |                   |     |        | higher altitudes, | more | flexible | view | and | free flight, more | large |
| -------------------- | --------- | ------ | ----------------- | --- | ------ | ----------------- | ---- | -------- | ---- | --- | ----------------- | ----- |
| Tabel 1 demonstrates | a summary | of the | basic information |     | of the |                   |      |          |      |     |                   |       |
mainstream crowd counting datasets, and in the following parts, scenescanberecordedcomparedwiththetraditionalsurveillance
theiruniquecharactersarebrieflyintroduced. camera. There are two crowd counting datasets with the drone
view,DLR-ACDDataset[28]andDroneCrowdDataset[29].The
|     |     |     |     |     |     | former consists | of  | 33 images | with | 226,291 | annotated | persons, |
| --- | --- | --- | --- | --- | --- | --------------- | --- | --------- | ---- | ------- | --------- | -------- |
2.1 Surveillance-sceneDataset
|     |     |     |     |     |     | including | some mass | events: | sports, | concerts, | trade fair, | etc. The |
| --- | --- | --- | --- | --- | --- | --------- | --------- | ------- | ------- | --------- | ----------- | -------- |
Surveillance view. Surveillance-viewdatasetsaimtocollectthe latterconsistsof70crowdscenes,withatotalof33,600drone-
crowdimagesinspecificindoorscenesorsmall-areaoutdoorloca-
|     |     |     |     |     |     | view image | sequences. | Due | to the | Bird’s-Eye | View (BEV), | the |
| --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | ------ | ---------- | ----------- | --- |
tions,suchasmarketplace,walkingstreet,andstation.Thenumber
|     |     |     |     |     |     | whole body | of pedestrians |     | can not | be seen | except their | heads, so |
| --- | --- | --- | --- | --- | --- | ---------- | -------------- | --- | ------- | ------- | ------------ | --------- |
ofpeopleusuallyrangesfrom0to600.UCSDisatypicaldataset theperspectivechangerarelyappearsintheabovetwodatasets.
| for crowd analysis.  | It contains | 2,000             | image sequences, |            | which |                          |     |     |     |     |     |     |
| -------------------- | ----------- | ----------------- | ---------------- | ---------- | ----- | ------------------------ | --- | --- | --- | --- | --- | --- |
| records a pedestrian | walk-way    | at the University | of               | California | at    |                          |     |     |     |     |     |     |
|                      |             |                   |                  |            |       | 2.2 General-sceneDataset |     |     |     |     |     |     |
SanDiego(UCSD).Mall[17]iscapturedinashoppingmallwith
more perspective distortion. However, these two datasets contain Inadditiontotheabovecrowdimagescapturedinspecificscenes,
only a single scene, lacking data diversity. Thus, Zhang et al. therearealsomanygeneral-scenecrowdcountingdatasets,which
[8] build a multi-scene crowd counting dataset, WorldExpo’10, are collected from the Internet. A remarkable aspect of general-
consistingof108surveillancecameraswithdifferentlocationsin scene is that the crowd density varies significantly, which ranges
Shanghai2010WorldExpo,e.g.,entrance,ticketoffice.Consider- from0to20,000.Besides,diversifiedscenarios,lightandshadow
ingthepoorresolutionoftraditionalsurveillancecameras,Zhang conditions,andunevencrowddistributioninonesingleimageare
et al. [7] construct a high-quality crowd dataset, ShanghaiTech alsodistinctiveattributesofthesedatasets.
PartB,containing782imagescapturedinsomefamousresortsof The first general-scene dataset for crowd counting,
Shanghai, China. To remedy the occlusion problem in congested UCF CC 50 [19], is presented by Idrees et al. in 2013. It only
scenes,amulti-viewdatasetisdesignedbyZhangandChan[23]. contains50images,whichissosmalltotrainarobustdeeplearn-
Byequipping5camerasatdifferentpositionsforaspecificview, ingmodel.Consequently,alargercrowdcountingdatasetbecomes
the data can be recorded synchronously. For getting rid of the more significant nowadays. Zhang et al. propose ShanghaiTech
manually labeling process, Wang et al. [20] construct a large- Part A [7], which is constructed of 482 images crawled from the
scalesyntheticdataset(GCC).Bysimulatingtheperspectiveofa Internet. Although its average number of labeled heads in each
surveillancecamera,theycapture400crowdscenesinacomputer imageissmallerthanUCV CC 50,itcontainsmorepicturesand

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 3
Fig. 1: The display of the proposed NWPU-Crowd dataset. Column 1 shows some typical samples with normal lighting. The second
and third column demonstrate the crowd scenes under the extreme brightness and low-luminance conditions, respectively. The last
columnillustratesthenegativesamples,includingsomesceneswithdenselyarrangedotherobjects.
TABLE2:Thequerykeywordsonsometypicalsearchengines.
| larger number | of labeled |     | head points. | For | further research | on the |     |     |     |     |     |     |     |     |
| ------------- | ---------- | --- | ------------ | --- | ---------------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
extremelycongestedcrowdcounting,UCF-QNRF[9]ispresented
|     |     |     |     |     |     |     | DataSource |     |     |     | Keywords |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | -------- | --- | --- | --- |
by Idrees et al. It is composed of 1,525 images with more than Crowd NegativeSample
1,251,642 label points. The average number of pedestrians per crowd,congestion,hundreds/thousandsofpeople, dense,migration,
google,baidu,
imageis815,andthemaximumnumberreaches12,865.Aiming bing,pxhere, speech,conference,ceremony,stadium,gathering, fishschool,
|     |     |     |     |     |     |     |     | parade,demonstration,protest,carnival,beerfestival, |     |     |     |     |     | emptyscenes, |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------------------------------------------- | --- | --- | --- | --- | --- | ------------ |
pixabay...
atthesmallsizeofcrowdimages,CrowdSurveillance[18]build hajj,NBA,WorldCup,NFL,EPL,SuperBowl,etc. flowers,etc.
|               |             |            |          |         |             |             |              | 人   | 群 ， 拥 挤 ， | 春 运 ， 军 训 | ， 典 礼 ，   | 祭 祀 ， 庙 | 会 ， 礼堂 | ， 动 物 迁 徙 ，   |
| ------------- | ----------- | ---------- | -------- | ------- | ----------- | ----------- | ------------ | --- | --------- | --------- | --------- | ------- | ------ | ------------- |
| a large-scale | dataset     | containing | 13,945   | images, | which       | provides    | baidu,weibo, |     |           |           |           |         |        |               |
|               |             |            |          |         |             |             |              | 游   | 客 ， 万 人   | ， 千 人 ， 大 | 赛 ， 运 动 会 | ， 候 车 厅 | ， 花    | 海 ， 动 漫 人 物 ， |
| regions       | of interest | (ROI)      | for each | image   | to keep out | these blobs | sogou,so,    |     |           |           |           |         |        |               |
音乐会/节，见面会，人从众，黄金周，招聘会，餐厅，空无一人，
|     |     |     |     |     |     |     | wallhere... | 万人空巷，人山人海，摩肩接踵，水泄不通…… |     |     |     |     |     | 密集排列…… |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --------------------- | --- | --- | --- | --- | --- | ------ |
thatareambiguousfortrainingortesting.Inadditiontotheabove
| datasets,       | Sindagi et    | al. introduce | a            | new dataset | for      | unconstrained  |                    |     |           |               |     |                 |      |             |
| --------------- | ------------- | ------------- | ------------ | ----------- | -------- | -------------- | ------------------ | --- | --------- | ------------- | --- | --------------- | ---- | ----------- |
| crowd counting, | JHU-CROWD,    |               | including    |             | 4,250    | samples. All   |                    |     |           |               |     |                 |      |             |
| images          | are annotated | from          | the image    | and         | head     | level. For the |                    |     |           |               |     |                 |      |             |
|                 |               |               |              |             |          |                | Data Deduplication |     |           | and Cleaning. | We  | employ          | four | individuals |
| former          | level, they   | label         | the scenario | (mall,      | stadium, | etc.) and      |                    |     |           |               |     |                 |      |             |
|                 |               |               |              |             |          |                | to download        |     | data from | the Internet  | on  | non-overlapping |      | websites.   |
weatherconditions.Fortheheadlevel,theannotationinformation
Evenso,therearestillsomeimagesthatcontainthesamecontent.
includesnotonlyheadlocationsbutalsoocclusion,size,andblur
|     |     |     |     |     |     |     | Besides, | some | congested | datasets | (UCF | CC  | 50, Shanghai | Tech |
| --- | --- | --- | --- | --- | --- | --- | -------- | ---- | --------- | -------- | ---- | --- | ------------ | ---- |
attributes.
PartA,andUCF-QNRF),arealsocrawledfromtheInternet,e.g.,
|              |     |     |         |     |     |     | Flickr,  | Google, | etc.    | For avoiding | the      | problem       | of data | duplica-   |
| ------------ | --- | --- | ------- | --- | --- | --- | -------- | ------- | ------- | ------------ | -------- | ------------- | ------- | ---------- |
|              |     |     |         |     |     |     | tion, we | perform | an      | effective    | strategy | to measure    | the     | similarity |
| 3 NWPU-CROWD |     |     | DATASET |     |     |     |          |         |         |              |          |               |         |            |
|              |     |     |         |     |     |     | between  | two     | images, | which is     | inspired | by Perceptual |         | Loss [30]. |
ThissectiondescribestheproposedNWPU-Crowdfromfourper-
Specifically,foreachimage,thelayer-wiseVGG-16[31]features
| spectives: | data collection/specification, |     |     | annotation | tool, | statistical |       |       |          |          |                |     |       |             |
| ---------- | ------------------------------ | --- | --- | ---------- | ----- | ----------- | ----- | ----- | -------- | -------- | -------------- | --- | ----- | ----------- |
|            |                                |     |     |            |       |             | (from | conv1 | to conv5 | 3 layer) | are extracted. |     | Given | two resized |
analysis,datasplitandevaluationprotocol. samplesi andi withtheresolutionof224×224,thesimilarity
|     |     |     |     |     |     |     |     | x   | y   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
isdefinedasfollows:
3.1 DataCollectionandSpecification
|     |     |     |     |     |     |     |     |     |     | (cid:88) | 1   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
D a t a S o u rc e .O u r d a t a ar e c o l le c te d fr o m se lf- s h oo t i n g a n d th e In - D(ix,iy)= (cid:107)ψj(ix)−ψj(iy)(cid:107)2 , (1)
|     |     |     |     |     |     |     |     |     |     | CjH | jWj |     | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
j ∈L
| t er n e t. F | o r th e fo r m | e r , ∼ 2 | , 0 0 0 i m a | ge s a nd | ∼ 2 0 0 v i | d e o s e qu e nc | es    |      |         |             |            |       |     |             |
| ------------- | --------------- | --------- | ------------- | --------- | ----------- | ----------------- | ----- | ---- | ------- | ----------- | ---------- | ----- | --- | ----------- |
|               |                 |           |               |           |             |                   | where | L is | the set | of the last | activation | layer | in  | five groups |
| are captured  | in some         | populous  | Chinese       | cities,   | including   | Beijing,          |       |      |         |             |            |       |     |             |
Shanghai, Chongqing, Xi’an, and Zhengzhou, containing some of VGG-16 network, namely L = {ψ j |j =1,2,...,5} =
|     |     |     |     |     |     |     | {relu1 | 2,relu2 | 2,relu3 | 3,relu4 | 3,relu5 |     | 3}. | ψ (i ) and |
| --- | --- | --- | --- | --- | --- | --- | ------ | ------- | ------- | ------- | ------- | --- | --- | ---------- |
typicalcrowdscenes,suchasresort,walkingstreet,campus,mall, j x
|     |     |     |     |     |     |     | ψ (i ) | denote | layer | ψ ’s outputs | (feature | maps) | for | sample i |
| --- | --- | --- | --- | --- | --- | --- | ------ | ------ | ----- | ------------ | -------- | ----- | --- | -------- |
plaza, museum, station. However, extremely congested crowd j y j x
|     |     |     |     |     |     |     | i   |     |     | C H | W   |     |     | ψ (i ) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
scenes are not the norm in real life, which is hard to capture via and y , respectively. j , j and j are the size of j x at
self-shooting. Therefore, we also collect ∼8,000 samples from three axes: channel, height and width. If D(i ,i ) < 5, these
x y
|            |        |         |          |        |       |               | two samples |     | are considered | to  | have similar | contents. |     | As a result, |
| ---------- | ------ | ------- | -------- | ------ | ----- | ------------- | ----------- | --- | -------------- | --- | ------------ | --------- | --- | ------------ |
| some image | search | engines | (Google, | Baidu, | Bing, | Sougou, etc.) |             |     |                |     |              |           |     |              |
via the typical query keywords related to the crowd. Table 2 lists oneofthetwoisremovedfromthedataset.
theprimarydatasourcewebsitesandthecorrespondingkeywords. Thenremoveexcesssimilarimagesbycomputingthedistance
The third row in the table records some Chinese websites and of the feature between any two samples. Furthermore, some
keywords.Finally,bytheabovetwomethods,10,257rawimages blurred images that are difficult to recognize the head location
areobtained. arealsoremoved.Consequently,weobtain5,109validimages.

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 4
3.2 DataAnnotation
2065
2000
Annotationtools:Forconvenientlyannotatingheadpointsinthe crowd images, an online efficient annotation tool is developed 1500 1500 1434
based on HTML5 + Javascript + Python. This tool supports two 1000 1090 883
760
t t y h p e e a s nn o o f ta la ti b o e n l p f r o o r c m e , ss n , a e m ac e h ly im po a i g n e t i a s n fl d ex b i o b u ly nd z i o n o g m b e o d x. in D /o u u r t in t g o 500 351 397 580 460 489504
annotateheadwithdifferentscales,anditisdividedinto16×16 0 6 0 0 3020 135 171 143 129111124 13 402816 0 12 3 4 0
0 (0,100] (100,250] (250,500] (500,2k] (2k,5k] [5k,10k] >10k
small blocks at most, which allows annotators to label the head
underfivescales:2i (i=0,1,2,3,4)timessizeoftheoriginalimage.
It effectively prompts annotation speed and quality. The more
detailed description is shown in the video demo of our provided
supplementarymaterial.
Point-wise annotation: The entire annotation process has two
stages: labeling and refinement. Firstly, there are 30 annotators
involved in the initial labeling process, which costs 2,100 hours
totally to annotate all collected images. After this, 6 individuals
are employed to refine the preliminary annotations, which takes
150hoursperrefiner.Intotal,theentireannotationprocesscosts
3,000humanhours.
Box-level annotation and generation: There are three steps to
annotate box labels: 1) for each image, manually select ∼ 10%
typical points to draw their corresponding boxes, which can
representthescalevariationinthewholescene;2)foreachpoint
withoutboxlabel,adoptalinearregressionalgorithmtoobtainits
boxsizebasedonits8-nearestbox-labeledneighbors;3)manually
refinethepredictionboxlabels.Step1)and2)takes1,000human
hoursintotal.
Here, the step 2) is described as below: For a head point
P without box label, its 8-nearest box-labeled neighbors (P ) 0 18
are utilized to fit a linear regression algorithm [32], in which
the vertical axis coordinates are variable, and the box size is
the dependent variable. According to the linear function and the
vertical axis coordinate of P , the box size corresponding to P 0 0
can be obtained. We assume each box has a shape of a square,
and the point coordinates are its center, and then the box can
be obtained. Obviously, the linear regression is not reliable, so
we should manually refine the predicted box labels again in Step
3). Then the linear regression and the manually refine will loop
continuously until all boxes seem qualified. In the annotation
stage,Step2)and3)arerepeatedfourtimes.
Discussion on annotation qualityInthefieldofcrowdcounting
andlocalization,itisimportanthowtoensurehigh-qualityannota-
tion,especiallyinsomeextremelycongestedscenes.Inthiswork,
we attempt to alleviate it from the two aspects: 1) the proposed
toolssupportzoominginoroutonanimagewith1x16xonline.
For congested region, the annotator can easily draw a box on a
tiny or occluded object using zooming operation; 2) we conduct
two stages of refinement in the point annotation, and repeat four
times for linear estimation and refinement to minimize labeling
errorsintheboxannotation.
3.3 DataCharacteristic
NWPU-Crowddatasetconsistsof5,109images,with2,133,375
annotated instances. Compared with the existing crowd counting
datasets,itisthelargestfromtheperspectiveofimageandinstance
level. Fig. 1 respectively demonstrates four groups of typical
samples from Row 1 to 4 in the dataset: normal-light, extreme-
light, dark-light, and negative samples. Fig. 2(a) compares the
number distribution of different counting range on four datasets:
NWPU-Crowd, JHU-CROWD++ [21],[22], UCF-QNRF [9],
sega
mI
fo reb
mu N
NW PU-Crowd
JHU-CRO W D++ UCF-Q NRF ShangHaiTechA
N um ber R ange
(a) Thedistributionofcountsonthefourdatasets.
1.5x106
1.2x106 1247457
9.0x105
6.0x105 604806 634196
453528 3.0x105 341367
154001 0.0 11357 89220 74960 16817 4706 1003
[0,1] (1,2] (2,3] (3,4] (4,5] >5
sexo
B fo
reb
mu N
NW PU-Crowd
JHU-CO RW D++
A rea R ange
(b) Thedistributionofthearea(pixels)ofheadregion.
Fig. 2: The statistical histogram of image-level counts and box-
level area. The number in x axis of Fig.(b) denotes 10x. For
example,[0,1]representstherangeofboxareais[100,101].
and ShanghaiTech Part A [7]. Except the bin of (0,100], the
number of images on NWPU-Crowd is much larger than that
on the other three datasets. Fig. 2(b) shows the distributions
of the box area in NWPU-Crowd and JHU-CROWD. From the
orange bars, more than 50% of boxes areas are in the range of
(102,103]pixels.SincetheaverageresolutionofNWPU-Crowdis
is higher than that of JHU-CROWD, the numbers of large-scale
heads are more. The larger scale provides more detailed head-
structure information, which will aid the model to achieve better
performance.
Inadditiontodatavolumeandscaledistribution,therearefour
moreadvantagesinNWPU-Crowd:
1) Negative Samples.NWPU-Crowdintroduces351nega-
tive samples (namely nobody scenes), which are similar
to congested crowd scenes in terms of texture features.
It effectively improves the generalization of counting
models while applied in the real world. These samples
contain animal migration, fake crowd scenes (sculpture,
Terra-Cotta Warriors, 2-D cartoon figure, etc.), empty
hall,andothersceneswithdenselyarrangedobjectsthat
arenottheperson.
2) Fair Evaluation. For a fair evaluation, the labels of the
test set are not public. Therefore, we develop an online
evaluation benchmark website that allows researchers
to submit their estimation results of the test set. The
benchmark can calculate the error between presented
resultsandgroundtruth,andlistthemonascoreboard.
3) Higher Resolution. The proposed dataset collects high-
quality and high-resolution scenes, which is entailed for
extremely congested crowd counting. From Table 1, the
average resolution of NWPU-Crowd is 2191 × 3209,
which is larger than that of other datasets. Specifically,
themaximumimagesizeis4028×19044.
4) Large Appearance Variation. The number of people
rangesfrom0to20,033,whichmeanslargeappearance
variationswithinthedata.Notably,thesmallestheadoc-

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 5
cupiesonly4pixels,butthelargestheadcovers1.2×107 √height h, we define two threshold σ
s
= min(w,h)/2 and σ
l
=
pixels. In the whole dataset, the ratio of the area of the w2+h2/2.Theformerisastrictercriterionthanthelatter.
largestandsmallestheadinthesameimageis3.8×105. Similartothecategory-wisecountingevaluationattheimage
level, we propose a scale-sensitive evaluation scheme at the box
In summary, NWPU-Crowd is one of the largest and most
level for the localization task. To be specific, all heads are
challengingcrowdcounting/localizationdatasetsatpresent.
divided into six categories according to their corresponding box
areas: [100,101], (101,102], (102,103], (103,104], (104,105],
3.4 DataSplitandEvaluationProtocol and more than 105. For each category, the Recall is calculated
NWPU-Crowd Dataset is randomly split into three parts, namely separately.
training, validation and test sets, which respectively contain Differentfromthepreviouslocalizationmetrics [9],[15],the
3,109, 500 and 1,500 images. To be specific, each image σ in this paper is adaptive, which is defined by the real head
is randomly assigned to a specific set with the corresponding area. In addition, the performance on different scale classes are
probability (followed by 0.6, 0.1 and 0.3 for the three subsets) reported,whichhelpsresearchersanalyzethemodelmoredeeply.
until the number reaches the upper bound. This strategy ensures Insummary,ourevaluationismorereasonablethanthetraditional
that the statistics (such as data distribution, the average value of methods.
resolutions/counts)ofthesubsetarealmostthesame.
Counting Metrics Following some previous works, we adopt 4 EXPERIMENTS ON COUNTING
three metrics to evaluate the counting performance, which are
In this section, we train ten mainstream open-sourced methods
Mean Absolute Error (MAE), Mean Squared Error (MSE), and
on the proposed NWPU-Crowd and submit their results on the
meanNormalizedAbsoluteError(NAE).Theycanbeformulated
evaluation benchmark. Besides, the further experimental analysis
asfollows:
andvisualizationresultsonthevalidationsetarediscussed.
MAE= 1 (cid:88) N (cid:12)(cid:12)yi−yˆi (cid:12)(cid:12),MSE=
(cid:118)(cid:117)(cid:117)(cid:117)(cid:116)
1 (cid:88) N (cid:12)(cid:12)yi−yˆi (cid:12)(cid:12)2,NAE= 1 (cid:88) N (cid:12)(cid:12)yi−yˆi (cid:12)(cid:12) , 4.1 MainstreamMethodsInvolvedinEvaluation
Ni=1 Ni=1 Ni=1 yi
(2) MCNN[7]:Multi-ColumnConvolutionalNeuralNetwork.Itisa
where N is the number of images, y i is the counting label of classical and lightweight counting model, proposed by Zhang et
peopleandyˆ i istheestimatedvalueforthei-thtestimage.Since al. in 2016. Different from the original MCNN, the RGB images
NWPU-Crowd contains quite a few negative samples, NAE’s arefedintothenetwork.
calculationdoesnotcontainthemtoavoidzerodenominators. SANet [33]: Scale Aggregation Network. SANet is an efficient
Inadditiontotheaforementionedoverallevaluationonthetest encoder-decoder network with Instance Normalization for crowd
set,wefurtherassessthemodelfromdifferentperspectives:scene counting,whichcombinestheMSElossandSSIMlosstooutput
levelandluminance.Theformerhavefiveclassesaccordingtothe thehigh-qualitydensitymap.
numberofpeople:0,(0,100],(100,500],(500,5000],andmore PCC Net [34]: Perspective Crowd Counting Network. It is a
than5000.Thelatterhavethreeclassesbasedonluminancevalue multi-task network, which tackles the following tasks: density-
intheYUVcolorspace:[0,0.25],(0.25,0.5],and(0.5,0.75].The level classification, head region segmentation, and density map
twoattributelabelsareassignedtoeachimageaccordingtotheir regression. The authors provide two versions, a lightweight from
annotatedcountingnumberandimagecontents.Foreachclassin scratchandVGG-16backbone.
a specific perspective, MAE, MSE, and NAE are applied to the Reg+Det Net [35]: a subnet of DecideNet. It consists of two
correspondingsamplesinthetestset.Taketheluminanceattribute branches: Regression and Detection Network. The former is a
as an example, the average values of MAE, MSE, and NAE at light-weightnetworkfordensityestimation,andthelatterfocuses
thethreecategoriescanreflectcountingmodels’sensitivitytothe onheaddetectionviaonFasterR-CNN(ResNet-101) [36].
luminance variation. Similar to the overall metrics, the negative C3F-VGG [37]: A simple baseline based on VGG-16 backbone
samplesareexcludedduringthecalculationofNAE. for crowd counting. C3F-VGG consists of the first 10 layers of
LocalizationMetrics Forthecrowdlocalizationtask,weadopt VGG-16 [31] as image feature extractor and two convolutional
the box-level Precision, Recall and F1-measure to evaluate the layerswithakernelsizeof1forregressingthedensitymap.
localization performance. Given two point sets from prediction CSRNet [10]: Congested Scene Recognition Network. CSRNet
results P p and ground truth P g , we firstly construct a Bipartite is a classical and efficient crowd counter, proposed by Li et al.
Graph G p,s for the two sets. Secondly, we compute the distance in2016.TheauthorsdesignaDilatationModuleandaddittothe
matrix of P p and P p . If the distance between p p ∈ P p and p g ∈ topoftheVGG-16backbone.Thisnetworksignificantlyimproves
P g is less than the predefined distance threshold σ, we think p p performanceinthefieldofcrowdcounting.
and p g are successfully matched. Corresponding to each element CANNet [38]: Context-Aware Network. CANNet combines the
of the distance matrix, we obtain a boolean match matrix (True features of multiple streams using different respective field sizes.
and False denote matched and non-matched). Finally, we can get It encodes the multi-scale contextual information of the crowd
a Maximum Bipartite Matching for G p,s by implementing the scenesandyieldsanewrecordonthemainstreamdatasets.
Hungarianalgorithm2 thematchmatrixandcountthenumberof SCAR [39]: Spatial-/Channel-wise Attention Regression Net-
True Positive (TP), False Positive (FP) and False Negative (FN). works.SCARutilizestheself-attentionmodule[40]onthespatial
In our evaluation, for each head with the size of width w and andchannelaxistoencodethelarge-rangecontextualinformation.
The well-designed attention models effectively extracts discrimi-
2.NotethatHungarianalgorithm’smatchingresultisnotunique.However, nativefeaturesandalleviatesmistakenestimations.
thenumberofTP,FPandFNisthesamefordifferentmatchingresults.Con-
BL [41]: Bayesian Loss for Crowd Count Estimation. Different
sideringthatforsavingcomputationtime,weperformHungarianalgorithmon
matchmatrixinsteadofthedistancematrix. fromthetraditionalstrategyforthegenerationofgroundtruth,BL

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 6
Image Id: 3348 3509 3254 3367 3394 3250 3353 3234
GT:
12924
GT:0 GT:0 GT:15 GT:185 GT:417 GT:1270 GT:7122
MCNN Est:
2811.55
Est: 3578.00 Est: 641.14 Est: 14.97 Est: 108.08 Est: 123.00 Est: 736.23 Est: 1096.95
PRCegC+NDeett lNigehtt Est:
2781.93
Est: 3303.13 Est: 766.93 Est: 57.38 Est: 110.18 Est: 264.99 Est: 850.99 Est: 1750.70
CSRNet Est:
4804.07
Est: 421.74 Est: 235.04 Est: 27.36 Est: 201.94 Est: 368.36 Est: 1247.39 Est: 4512.97
SCAR Est:
4883.13
Est: 198.47 Est: 103.61 Est: 12.88 Est: 234.78 Est: 438.19 Est: 1255.57 Est: 5252.88
SFCN+ Est:
782.61
Est: 623.94 Est: 229.78 Est: 15.94 Est: 208.08 Est: 468.37 Est: 1230.71 Est: 3927.36
Fig.3:Theeightgroupsofvisualizationresultsofsomeselectedmethodsonthevalidationset.
design a loss function to directly using head point supervision. It evaluating the quality of the density map, two popular criteria
achievesstate-of-the-artperformanceontheUCF-QNRFdataset. are adopted, Peak Signal-to-Noise Ratio (PSNR) and Structural
SFCN† [20] Spatial Fully Convolutional Network with ResNet- Similarity in Image (SSIM) [45]. Since BL [41] is supervised by
101 [42]. SFCN† is the only crowd counting model that uses point locations instead of density maps, PSNR and SSIM are not
ResNet-101asabackbone,whichshowsthepowerfulcapacityof reported. In the calculation of PSNR, the negative samples are
densityregressiononthecongestedcrowdscenes. excludedtoavoidzerodenominators.
TABLE3:Theperformanceofdifferentmodelsonthevalset.
4.2 ImplementationDetails
Intheexperiments,forPCCNet3andBL4,themodelsaretrained
thevalidationset
Method
usingtheofficialcodesandthedefaultparameters.ForSANet,we MAE MSE PSNR SSIM
implementtheC3 Framework[37]andfollowthecorresponding MCNN 218.53 700.61 28.558 0.875
parameters to train them on NWPU-Crowd dataset. For DetNet, SANet 171.16 471.51 29.228 0.886
Reg+DetNet 245.8 700.3 28.862 0.751
wetrainaheaddetectorusingthiscode5.
PCC-Net-light 141.37 630.72 29.745 0.937
For other models, namely MCNN, RegNet, CSRNet, C3F-
C3F-VGG 105.79 504.39 29.977 0.918
VGG, CANNet, SCAR, and SFCN†, they are reproduced in our CSRNet 104.89 433.48 29.901 0.883
counting experiments, which is developed based on C3 Frame- PCC-Net-VGG 100.77 573.19 30.565 0.941
work[37],anopen-sourcedcrowdcountingprojectusingPyTorch CANNet 93.58 489.90 30.428 0.870
SCAR 81.57 397.92 30.356 0.920
[43]. In the data pre-processing stage, the high-resolution images
BL 93.64 470.38 - -
are resized to the 2048-px scale with the original aspect ratio.
SFCN† 95.46 608.32 30.591 0.952
The density map is generated by a Gaussian kernel with a fixed
size of 15 and the σ of 4. For augmenting the data, during the
From the table, we find SCAR [39] attains the best counting
trainingprocess,allimagesarerandomlycroppedwiththesizeof
performance, MAE of 81.57 and MSE of 397.92. SFCN† [20]
576×768,flippedhorizontally,transformedtogray-scaleimages,
produces the most high-quality density maps, PSNR of 30.591
andgammacorrectedwitharandomvaluein[0.4,2].Tooptimize
and SSIM of 0.952. For the three light models (MCNN, SANet,
the above counting networks, Adam algorithm [44] is employed.
PCC-Net-light), we find that the last achieves the best SSIM
Other parameters (such as learning rate, batch size) are reported
(0.937), which even surpasses the SSIMs of some other VGG-
inhttps://github.com/gjy3035/NWPU-Crowd-Sample-Code.
based algorithms, such as C3F-VGG, CSRNet, CANNet, and
SCAR. Similarly, PCC-Net-VGG is the best SSIM in the VGG-
4.3 ResultsAnalysisontheValidationSet
backbonemethods.
Quantitative Results. Here, we list the counting performance
VisualizationResults.Fig.3demonstratessomepredicteddensity
and density quality of all participation methods in Table 3. For
maps of the eight methods. The first two columns are negative
samples,andothersarecrowdsceneswithdifferentdensitylevels.
3.https://github.com/gjy3035/PCC-Net
4.https://github.com/ZhihengCV/Bayesian-Crowd-Counting From the first two columns, almost all models perform poorly
5.https://github.com/ruotianluo/pytorch-faster-rcnn fornegativesamples,especiallydenselyarrangedobjects.Forhu-

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 7
mans,wecaneasilyrecognizethatthetwosamplesaremuraland 650.00 175.00
|                                                          |     |     |     |     |     |     |     | 666444999...444666        |     |     |     |     | MAE |        |     |
| -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- | ------ | --- |
| stones.Butforthecountingmodels,theycannotunderstandthem. |     |     |     |     |     |     |     |                           |     |     |     |     | MSE |        |     |
|                                                          |     |     |     |     |     |     |     | 620.00 111555888...333555 |     |     |     |     |     | 160.00 |     |
Forthethirdcolumn,althoughthepredictionsofthesemethodsare 666111555...999999 666111000...666666
111555000...000111
555888888...555222
good,therearestillmanymistakenerrorsinbackgroundregions. 590.00 111444222...000222 145.00
111333666...777222 555777222...666
For the last two images that are extremely congested scenes, the 111333222...333444 111333000...444666
|     |     |     |     |     |     |     |     | 560.00 |     |     |     |     |     | 130.00 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | ------ | --- |
estimationcountsarefarfromthegroundtruth.SCARisthemost 555444444...222333 111222555...222111
|     |     |     |     |     |     |     |     |        |     |     |     | 555333999...111444 111111888...111222 |     |        |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | ------------------------------------- | --- | ------ | --- |
|     |     |     |     |     |     |     |     | 530.00 |     |     |     | 555222444...111222                    |     | 115.00 |     |
accurate method on the validation set, but it is about 1,900 and 111111000...888222 555111555...555777
111000555...777999 555000444...333999
8,000peopleawayfromthelabels,respectively.Fortheextreme- 500.00 100.00
|           |               |       |       |     |        |           |       | 10% | 20% 30% | 40% | 50% 60% | 70% 80% | 90% 100% |     |     |
| --------- | ------------- | ----- | ----- | --- | ------ | --------- | ----- | --- | ------- | --- | ------- | ------- | -------- | --- | --- |
| luminance | scenes (Image | 3367, | 3250, | and | 3353), | there are | quite |     |         |     |         |         |          |     |     |
Fig.4:Theresultsunderdifferentvolumesofthetrainingdataon
| a few estimation | errors | in the | high-light |     | or dark-light | regions. | In  |     |     |     |     |     |     |     |     |
| ---------------- | ------ | ------ | ---------- | --- | ------------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
thevalidationset.
| general, | the ability of | the current |     | models | to cope | with the | above |     |     |     |     |     |     |     |     |
| -------- | -------------- | ----------- | --- | ------ | ------- | -------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
hardsamplesneedstobefurtherimproved.
|                 |     |     |     |     |     |     | Phenomenon | 2.         | For | the second |     | issue, we        | train | the counting |     |
| --------------- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | ---------- | --- | ---------------- | ----- | ------------ | --- |
| 4.4 Leaderboard |     |     |     |     |     |     |            |            |     |            |     |                  |       | S1, S2,      |     |
|                 |     |     |     |     |     |     | models     | only using | the | data with  | a   | single category, |       |              | and |
Table 4 reports the results of five methods on the test set. It lists S3+S4respectively.Removingtheimpactsofthenegativesam-
the overall performance (MAE, MSE, and NAE), category-wise ples,themodelistrainedonthedataofS1+S2+S3+S4.The
| MAE on | the attribute | of scene | level | and | luminance, | model | size,    |             |     |                |     |          |              |     |        |
| ------ | ------------- | -------- | ----- | --- | ---------- | ----- | -------- | ----------- | --- | -------------- | --- | -------- | ------------ | --- | ------ |
|        |               |          |       |     |            |       | concrete | performance |     | is illustrated |     | in Table | 5. According |     | to the |
speed (inference time) and floating-point operations per second results, training each class individually is far better than training
(FLOPs) 6. Compared with the results of the validation set, we together.Tobespecific,MAEdecreasesby36.6%,25.7%,22.2%
find that the ordering has changed significantly. Although SCAR and 12.7% on the four classes, respectively. The main reason is
attains the best results of MAE and MSE on the validation set, that NWPU-Crowd contains more diverse crowd scenes than the
the performance on the test set is not good. For the primary key previous datasets. There are large appearance variations in the
(overallMAE),BL,SFCN† andCANNetoccupythetopthreeon dataset, especially the scales of the head. At present, the existing
| thetestset.  |                   |     |         |       |           |           | modelscannottacklethisproblemwell. |     |     |     |     |     |     |     |     |
| ------------ | ----------------- | --- | ------- | ----- | --------- | --------- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| From         | the category-wise |     | results | of    | Scene     | Level, we | find                               |     |     |     |     |     |     |     |     |
| that all     | methods perform   |     | poorly  | in S0 | (negative | samples), | S3                                 |     |     |     |     |     |     |     |     |
| ((500,5000]) |                   | (≥  | 5000),  |       |           |           |                                    |     |     |     |     |     |     |     |     |
and S4 which causes that the average 4.6 TheEffectivenessofNegativeSamples
| value of | category-wise | MAE | is  | larger | than the | overall | MAE        |      |            |      |     |          |         |       |     |
| -------- | ------------- | --- | --- | ------ | -------- | ------- | ---------- | ---- | ---------- | ---- | --- | -------- | ------- | ----- | --- |
|          |               |     |     |        |          |         | In Section | 3.3, | we mention | that | the | Negative | Samples | (“NS” | for |
(SFCN†:712.7v.s.105.7).Besides,thisphenomenonshowsthat
negativesamplesandcongestedscenesaremorechallengingthan short) can effectively improve the generalization ability of the
model.Here,weconductfourgroupsofcomparativeexperiments
| sparse crowd | images. | Similarly, |     | for the | luminance | classes, | the           |     |         |        |      |          |       |           |       |
| ------------ | ------- | ---------- | --- | ------- | --------- | -------- | ------------- | --- | ------- | ------ | ---- | -------- | ----- | --------- | ----- |
|              |         |            |     |         |           |          | using C3F-VGG |     | [37] to | verify | this | opinion. | To be | specific, | there |
MAEofL0([0,0.25])islargerthanthatofL1andL2.Inother
arefourtypesoftrainingdata:S1,S2,S3+S4andS1+...+S4.
words,thecountersworkbetterunderthestandardluminancethan
|     |     |     |     |     |     |     | We respectively |     | train the | models | for | them | using NS | and without |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --------- | ------ | --- | ---- | -------- | ----------- | --- |
underthelow-luminancescenes.Moredetailedresultsareshown
NS.Inotherwords,weaddS0totheabovefourtypesoftraining
inhttps://www.crowdbenchmark.com/nwpucrowd.html.
|     |     |     |     |     |     |     | data. The  | concrete | results       | are | reported | in  | Table 5.      | After    | intro- |
| --- | --- | --- | --- | --- | --- | --- | ---------- | -------- | ------------- | --- | -------- | --- | ------------- | -------- | ------ |
|     |     |     |     |     |     |     | ducing NS, | the      | category-wise |     | MAEs     | are | significantly | reduced. |        |
4.5 PerformanceImpactbetweenDifferentScenes Take the last six rows as the examples, the MAE is respectively
|     |     |     |     |     |     |     | decreased | by 21.7%, |     | 2.0%, | 6.1% | and 17.4% | on  | the category- |     |
| --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --- | ----- | ---- | --------- | --- | ------------- | --- |
FromSection4.3and4.4,wefindthattwointerestingphenomena
worth attention: 1) Negative samples are prone to be mistakenly wise evaluation. The main reason is that NS contains diverse
estimated; 2) The data with different scene attributes (namely background objects with different structured information, which
density level) significantly affect each other. In this section, we can prompt the counting models to learn more discriminative
conduct two experiments using a simple baseline model, C3F- featuresthaneverbefore.
VGG[37],toexploretheaboveproblems.
| Phenomenon | 1. For | the | firth problem, |     | the main | reason | is that |     |     |     |     |     |     |     |     |
| ---------- | ------ | --- | -------------- | --- | -------- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
the negative samples contain densely arranged objects, which is 4.7 ImpactofDataVolumeonPerformance
| similar to | the congested   | crowd | scenes. |         | As we       | all know, | most      |           |       |         |     |            |          |      |      |
| ---------- | --------------- | ----- | ------- | ------- | ----------- | --------- | --------- | --------- | ----- | ------- | --- | ---------- | -------- | ---- | ---- |
|            |                 |       |         |         |             |           | Generally | speaking, | large | amounts |     | of diverse | training | data | will |
| existing   | counting models | focus | on      | texture | information | and       | local     |           |       |         |     |            |          |      |      |
promptthemodeltolearnmorerobustfeatures,andthenperform
patternsforcongestedregions.Toverifyourthoughts,wedesign
|              |                |     |     |         |       |         | better in | the wild. | This | is also | our | original | intention | to build | a   |
| ------------ | -------------- | --- | --- | ------- | ----- | ------- | --------- | --------- | ---- | ------- | --- | -------- | --------- | -------- | --- |
| three groups | of experiments |     | to  | explore | which | samples | affect    |           |      |         |     |          |           |          |     |
large-scalecrowdcountingandlocalizationdataset.Inthissection,
| the performance | of       | negative | samples.  | To          | be specific, | we       | train      |     |        |              |     |      |         |             |     |
| --------------- | -------- | -------- | --------- | ----------- | ------------ | -------- | ---------- | --- | ------ | ------------ | --- | ---- | ------- | ----------- | --- |
|                 |          |          |           |             |              |          | we explore | the | impact | of different |     | data | volumes | on counting |     |
| three C3F-VGG   | counters | on       | different | combination |              | training | data:      |     |        |              |     |      |         |             |     |
performance.Tobespecific,wetraintenC3F-VGGmodelsusing
S0+S1,S0+S2,andS0+S3+S4(consideringthatthenumber
|              |                |            |       |           |         |                | 10%, 20%,      | 30%,     | ...,         | 100%       | training | data,     | respectively. |            | Then |
| ------------ | -------------- | ---------- | ----- | --------- | ------- | -------------- | -------------- | -------- | ------------ | ---------- | -------- | --------- | ------------- | ---------- | ---- |
| of S4 is     | small, so we   | integrate  | S3    | and S4).  | Then    | the evaluation |                |          |              |            |          |           |               |            |      |
|              |                |            |       |           |         |                | evaluate       | them     | on the       | validation | set.     | The       | performances  | (MAE       |      |
|              | the            | validation |       | set.      |         |                |                |          |              |            |          |           |               |            |      |
| is performed | on             |            |       | Finally,  | the     | corresponding  |                |          |              |            |          |           |               |            |      |
|              |                |            |       |           |         |                | and MSE)       | are      | demonstrated |            | in Fig.  | 4. From   | the figure,   | with       | the  |
| performance  | is listed      | in Table   | 5.    | From it,  | the MAE | on Negative    |                |          |              |            |          |           |               |            |      |
|              |                |            |       |           |         |                | gradual        | increase | of training  | data,      | the      | errors    | on the        | validation | set  |
| Sample       | (S0) increases | from       | 18.54 | to 147.53 | as      | the density    | of             |          |              |            |          |           |               |            |      |
|              |                |            |       |           |         |                | also gradually |          | decrease     | overall.   | By       | comparing | the           | MAEs       | when |
positivesamplesincreases.
|     |     |     |     |     |     |     | using the   | 10% | and 100% | data,     | the      | error is | significantly | reduced    |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | -------- | --------- | -------- | -------- | ------------- | ---------- | --- |
|     |     |     |     |     |     |     | from 158.35 | to  | 105.79   | (relative | decrease | of       | 33.2%).       | Therefore, | a   |
6.ForPCC-Net,weremovetheuselesslayers(classificationandsegmenta-
large-scaledatasetisverynecessaryforthecommunity.
tionmodules)tocomputethelastthreeitems:modelsize,speedandFLOPs.

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 8
TABLE 4: The leaderboard of the counting performance on the NWPU-Crowd test set. In the ranking strategy, the Overall MAE is
the primary key. “FS” represents that the model is trained From Scratch. S0∼S4 respectively indicates five categories according to
the different number range: 0, (0,100], ..., ≥ 5000. L0∼L2 respectively denotes three luminance levels on the test set: [0,0.25],
(0.25,0.5], and (0.5,0.75]. Limited by the paper length, only MAE are reported in the category-wise results. The speed and FLOPs
arecomputedontheinputsizeof576×768.Theboldandunderlinefontsrespectivelyrepresentthefirstandsecondplace.
Overall SceneLevel(onlyMAE) Luminance(onlyMAE) Model Speed
Method Backbone GFLOPs
MAE MSE NAE Avg. S0∼S4 Avg. L0∼L2 Size(M) (fps)
MCNN FS 232.5 714.6 1.063 1171.9 356.0/72.1/103.5/509.5/4818.2 220.9 472.9/230.1/181.6 0.133 129.0 11.867
SANet FS 190.6 491.4 0.991 716.3 432.0/65.0/104.2/385.1/2595.4 153.8 254.2/192.3/169.7 1.389 10.8 40.195
Reg+DetNet Hybrid 264.9 759.0 1.770 1242.5 443.0/125.5/140.5/461.5/5036.6 313.6 464.2/267.4/209.1 189.6 4.2 263.079
PCC-Net-light FS 167.4 566.2 0.444 944.9 85.3/25.6/80.4/424.2/4108.9 141.2 253.1/167.9/144.9 0.504 12.6 72.797
C3F-VGG VGG-16 127.0 439.6 0.411 666.9 140.9/26.5/58.0/307.1/2801.8 127.9 296.1/125.3/91.3 7.701 47.2 123.524
CSRNet VGG-16 121.3 387.8 0.604 522.7 176.0/35.8/59.8/285.8/2055.8 112.0 232.4/121.0/95.5 16.263 26.1 182.695
PCC-Net-VGG VGG-16 112.3 457.0 0.251 777.6 103.9/13.7/42.0/259.5/3469.1 111.0 251.3/111.0/82.6 10.207 24.0 145.157
CANNet VGG-16 106.3 386.5 0.295 612.2 82.6/14.7/46.6/269.7/2647.0 102.1 222.1/104.9/82.3 18.103 22.0 193.580
SCAR VGG-16 110.0 495.3 0.288 718.3 122.9/16.7/46.0/241.7/3164.3 102.3 223.7/112.7/73.9 16.287 24.5 182.856
BL VGG-19 105.4 454.2 0.203 750.5 66.5/8.7/41.2/249.9/3386.4 115.8 293.4/102.7/68.0 21.449 34.7 182.186
SFCN† ResNet-101 105.7 424.1 0.254 712.7 54.2/14.8/44.4/249.6/3200.5 106.8 245.9/103.4/78.8 38.597 8.8 272.763
TABLE5:TheMAEofthedifferenttrainingdataonthevalset.
localizationresultsofσ areworsethanthatofσ .Fromthetable,
s l
we find that the Precision of Faster RCNN is better than others,
thevalidationset
Combination but they miss quite a few objects. RAZ Loc produces the best
S0 S1 S2 S3 S4
S0+...+S4 61.25 28.53 51.91 188.66 3730.56 localization result, but its counting error is far from VGG+GPR.
S1+...+S4 - 33.12 68.63 238.88 3997.57 Detection-basedmethods’countingperformanceisthepoorestin
S0+S1 18.54 16.44 - - - allplans.
S1 - 21.00 - - -
S0+S2 64.68 - 49.97 - - TABLE 6: The performance on the val set. F1-m, Pre, Rec are
S2 - - 51.01 - -
shortforF1-measure,PrecisionandRecall,respectively.
S0+S3+S4 147.53 - - 174.49 2882.23
S3+S4 - - - 185.87 3488.25
localization counting
Method
F1-m/Pre/Rec(%) MAE/MSE/NAE
5 EXPERIMENTS ON LOCALIZATION FasterRCNN σ
σ
s
l:
:
7
6
.
.
3
8
/
/
9
9
6
0
.
.
4
0
/
/
3
3
.
.
8
5 377.3/1051.2/0.798
Considering that the box-level labels are provided, we evaluate TinyFaces σ l:59.8/54.3/66.6 240.4/736.2/0.962
fourcrowdlocalizationmethodsinthissection.What’smore,we
σs:55.3/50.2/61.7
analyzethequantitativeandqualitativeresultsofthem. VGG+GPR σ
σ
s
l:
:
5
4
6
6
.
.
3
0
/
/
6
4
1
9
.
.
0
9
/
/
5
4
2
2
.
.
2
7 105.8/504.4/0.931
RAZ Loc
σ l:62.5/69.2/56.9
128.7/665.4/0.508
σs:54.5/60.5/49.6
5.1 MethodsandImplementationDetails
FasterRCNN [36]:ageneralobjectdetectionframework,based
onResNet-101.Itdirectlydetectstheheadboxes,ofwhichcenter Faster RCNN TinyFaces VGG+GPR RAZ_Loc
ID: 3111 Pre: 100 Rec: 6.1 Pre: 84.0 Rec: 81.9 Pre: 85.6 Rec: 77.3 Pre: 78.3 Rec: 89.9
is the prediction head location. We follow the original training
parameters of this code 7. In the forward process, the thresholds
ofconfidenceandnmsaresetas0.8and0.3,respectively.
ID: 3144 Pre: 100 Rec: 100 Pre: 69.4 Rec: 96.2 Pre: 55.0 Rec: 42.3 Pre: 100 Rec: 100
TinyFaces [46]:atinyobjectdetectionframework,whichfocuses
on tiny faces detection. We implement the third-party code 8 to
train a detector using the default parameters. The thresholds of ID: 3582 Pre: 100 Rec: 4.4 Pre: 45.2 Rec: 84.6 Pre: 59.8 Rec: 67.4 Pre: 55.1 Rec: 75.8
confidenceandnmsaresetas0.8and0.3,respectively.
VGG+GPR [47]: a two-stage method that consists of density
mapregressionandpointreconstructionbasedonGaussian-kernel
priors. C3F-VGG’s [37] training is the same as Section 4 and Fig. 5: The three groups of qualitative localization results on the
GPRusingstandardGaussiankernelwithasizeof15. validationset.TheGreenpointistruepositive,whichisinsidethe
RAZ Loc [15]: the localization branch of RAZNet, which con- greencircle(itscenteristhegroundtruthpositionanditsradiusis
sists of localization map classification and point post-processing σ );theredpointsandthecorrespondingcirclesarefalsenegative;
l
based on finding high-confidence peaks. The training details themagentapointsarefalsepositive.(Forabettercomparison,we
followsRAZNet,andclassificationthresholdissetas0.5. transformRGB-colorimagestogray-scaleimages.)
5.2 ResultsAnalysisontheValidationSet To intuitively understand the performance of crowd localiza-
tion,Fig.5demonstratesthevisualizationresultsoffourmethods
Table 6 lists the localization and counting performance of four
onsometypicalsamples.Forthefirstsample,containingdifferent-
methodsonthevalidationset.Foreachhead,itsσ islessthanσ ,
s l scale heads, Faster RCNN almost misses all small objects. The
whichmeansthattheformerismorestrictthanthelatter.Thus,the
otherthreemethodsperformbetterforthisscenethanit.Forlarge-
7.https://github.com/ruotianluo/pytorch-faster-rcnn scaleobjects(suchasthesecondsample),FasterRCNNproduces
8.https://github.com/varunagrawal/tiny-faces-pytorch theperfectresultsof100%precisionand100%recall.TinyFaces

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 9
TABLE 7: The leaderboard of the localization performance on the NWPU-Crowd test set. In the ranking strategy, the Overall F1-
measureistheprimarykeyunderσ ,whichisboldfontinRow2ofthetable.A0∼A4respectivelyindicatessixcategoriesaccording
l
to the different head area ranges: [100,101], (101,102], (102,103], (103,104], (104,105], and > 105. More detailed results will be
reportedinhttps://www.crowdbenchmark.com/nwpucrowdloc.html,whichisunderdeployment.
*:Sincethecountsistransformedtointegerdata,theperformanceisslightlydifferentfromTable4.
Method Backbone
TrainingLabels Overall(σl) BoxLevel(onlyRecunderσl)(%)
Point Box F1-m/Pre/Rec(%) MAE/MSE/NAE Avg. A0∼A5
FasterRCNN ResNet-101 (cid:55) (cid:52) 6.7/95.8/3.5 414.2/1063.7/0.791 18.2 0/0.002/0.4/7.9/37.2/63.5
TinyFaces ResNet-101 (cid:55) (cid:52) 56.7/52.9/61.1 272.4/764.9/0.750 59.8 4.2/22.6/59.1/90.0/93.1/89.6
VGG+GPR VGG-16 (cid:52) (cid:55) 52.5/55.8/49.6 127.3/439.9/0.410* 37.4 3.1/27.2/49.1/68.7/49.8/26.3
RAZ Loc VGG-16 (cid:52) (cid:55) 59.8/66.6/54.3 151.5/634.7/0.305 42.4 5.1/28.2/52.0/79.7/64.3/25.1
is the second, and the other two methods miss quite a few heads Thus,theperformanceonnegativesamplesisvitalinthe
to different extents. In congested crowd scenes (e.g., Sample counting,whichrepresentsthemodels’robustness.
3), VGG+GPR and RAZ Loc obtain good results though they 2) How to remedy the performance impact between dif-
produce some false positives in the background regions. Faster ferentscenes?Duetothelargeappearancevariations,the
RCNNandTinyFacesworknotwellforthiscase:theformermiss training with all data results in an obvious performance
95.4% heads, and the latter yields many false positives. Besides, reductioncomparedwiththeindividualtrainingforeach
we also find TinyFaces produces more false positives than other category. Hence, it is essential to prompt the counting
methods. model’scapacityforappearancerepresentations.
In summary, there is no method to tackle the crowd local- 3) Howtoreducetheestimationerrorsintheextremely
ization problem well: 1) the traditional general object detection congested crowd scenes? Because of head occlusions,
methods can not detect small-scale objects; 2) TinyFaces outputs small objects, and lack of structured information, the
quiteafewfalsepositives;3)theexistingregression-/classification existing models can not work well in the high-density
methods can not handle large-range scale variations and mis- regions.
estimationsonthebackground. 4) How to accurately locate the tiny-size and large-
scaleheadstogether?Thecurrentdetection-/regression-
/classification-basedmethodscannothandletheproblem
5.3 Leaderboard
of large-range scale variation in real crowd scenes. Per-
Table 7 reports the results of four methods on the test set. It
haps researchers need to design scale-aware models or
lists the overall localization performance (F1-measure, Precision,
hybridmethodstolocatetheheadpositionaccurately.
and Recall) under σ and counting performance (MAE, MSE,
l
NAE), category-wise Recall on the different head scales (Box In the future, we will continue to focus on handling the
Level). Compared with the results of the validation set, we find aboveissuesanddedicatetoimprovingtheperformanceofcrowd
that the rankings are consistent. For the primary key (overall F1- countingandlocalizationintherealworld.
measure),RAZ Locattainsthefirstplace.Fromthecategory-wise
resultsofBoxLevel,wefindthatallmethodsperformpoorlyfor
REFERENCES
tiny heads (area range is [1,10]). The main reason is that the
current feature extractor loses spatial information (usually, 8× or [1] S.AliandM.Shah,“Alagrangianparticledynamicsapproachforcrowd
flow segmentation and stability analysis,” in Proc. Conf. Comput. Vis.
16×downsamplingareadopted).Forextremelylarge-scaleheads
PatternRecognit. IEEE,2007,pp.1–6.
(area is more than 105), detection-based methods is better than [2] S.-I.Yu,D.Meng,W.Zuo,andA.Hauptmann,“Thesolutionpathalgo-
regression-/classificationmethods.Themainreasonisthelatter’s rithmforidentity-awaremulti-objecttracking,”inProc.Conf.Comput.
labelissosmall(VGG+GPR:15×15,RAZ Loc:3×3)thatcan Vis.PatternRecognit.,2016,pp.3871–3879.
[3] V.A.SindagiandV.M.Patel,“Generatinghigh-qualitycrowddensity
notcoverenoughsemanticheadregions.
mapsusingcontextualpyramidcnns,”inProc.IEEEInt.Conf.Comput.
Vis.,2017,pp.1879–1888.
[4] X. Liu, J. Van De Weijer, and A. D. Bagdanov, “Exploiting unlabeled
6 CONCLUSION AND OUTLOOK data in cnns by self-supervised learning to rank,” IEEE Trans. Pattern
Anal.Mach.Intell.,2019.
In this paper, a large-scale NWPU-Crowd counting dataset is
[5] J.Wan,W.Luo,B.Wu,A.B.Chan,andW.Liu,“Residualregression
constructed,whichhasthecharacteristicsofhighresolution,neg- with semantic prior for crowd counting,” in Proc. Conf. Comput. Vis.
ative samples, and large appearance variation. At the same time, PatternRecognit.,2019,pp.4036–4045.
[6] A. B. Chan, Z.-S. J. Liang, and N. Vasconcelos, “Privacy preserving
we develop an online benchmark website to fairly evaluate the
crowdmonitoring:Countingpeoplewithoutpeoplemodelsortracking,”
performance of counting models. Based on the proposed dataset,
inProc.Conf.Comput.Vis.PatternRecognit.,2008,pp.1–7.
we perform the fourteen typical algorithms and rank them from [7] Y.Zhang,D.Zhou,S.Chen,S.Gao,andY.Ma,“Single-imagecrowd
the perspective of the counting and localization performance, the countingviamulti-columnconvolutionalneuralnetwork,”inProc.Conf.
Comput.Vis.PatternRecognit.,2016,pp.589–597.
densitymapquality,andthetimecomplexity.
[8] C.Zhang,K.Kang,H.Li,X.Wang,R.Xie,andX.Yang,“Data-driven
According to the quantitative and qualitative results, we find crowdunderstanding:abaselineforalarge-scalecrowddataset,”IEEE
someinterestingphenomenaandsomenewproblemsthatneedto Trans.onMulti.,vol.18,no.6,pp.1048–1061,2016.
beaddressedontheproposeddataset: [9] H.Idrees,M.Tayyab,K.Athrey,D.Zhang,S.Al-Maadeed,N.Rajpoot,
andM.Shah,“Compositionlossforcounting,densitymapestimationand
1) How to improve the robustness of the models? In localizationindensecrowds,”arXivpreprintarXiv:1808.01050,2018.
[10] Y. Li, X. Zhang, and D. Chen, “Csrnet: Dilated convolutional neural
therealworld,thecountersmayencountermanyunseen
networksforunderstandingthehighlycongestedscenes,”inProc.Conf.
data,givingincorrectestimationforbackgroundregions. Comput.Vis.PatternRecognit.,2018,pp.1091–1100.

IEEETRANSACTIONSONPATTERNANALYSISANDMACHINEINTELLIGENCE,VOL.XXX,NO.XXX,XXXXXX 10
[11] V.Ranjan,H.Le,andM.Hoai,“Iterativecrowdcounting,”arXivpreprint [37] J. Gao, W. Lin, B. Zhao, D. Wang, C. Gao, and J. Wen, “C3 frame-
arXiv:1807.09959,2018. work:Anopen-sourcepytorchcodeforcrowdcounting,”arXivpreprint
[12] L.Liu,Z.Qiu,G.Li,S.Liu,W.Ouyang,andL.Lin,“Crowdcounting arXiv:1907.02724,2019.
withdeepstructuredscaleintegrationnetwork,”inProc.IEEEInt.Conf. [38] W.Liu,M.Salzmann,andP.Fua,“Context-awarecrowdcounting,”in
Comput.Vis.,2019,pp.1774–1783. Proc.Conf.Comput.Vis.PatternRecognit.,2019,pp.5099–5108.
|            |         |        |              |     |          |         |             | [39] J. Gao, | Q. Wang, | and | Y. Yuan, | “Scar: Spatial-/channel-wise | attention |
| ---------- | ------- | ------ | ------------ | --- | -------- | ------- | ----------- | ------------ | -------- | --- | -------- | ---------------------------- | --------- |
| [13] T.-Y. | Lin, M. | Maire, | S. Belongie, | J.  | Hays, P. | Perona, | D. Ramanan, |              |          |     |          |                              |           |
P. Dolla´r, and C. L. Zitnick, “Microsoft coco: Common objects in regressionnetworksforcrowdcounting,”Neurocomputing,vol.363,pp.
| context,”inProc.Eur.Conf.Comput.Vis.,2014,pp.740–755. |     |     |     |     |     |     |     | 1–8,2019. |     |     |     |     |     |
| ----------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- |
[14] G. Neuhold, T. Ollmann, S. Rota Bulo, and P. Kontschieder, “The [40] X.Wang,R.Girshick,A.Gupta,andK.He,“Non-localneuralnetworks,”
inProc.Conf.Comput.Vis.PatternRecognit.,2018,pp.7794–7803.
mapillaryvistasdatasetforsemanticunderstandingofstreetscenes,”in
[41] Z.Ma,X.Wei,X.Hong,andY.Gong,“Bayesianlossforcrowdcount
Proc.IEEEInt.Conf.Comput.Vis.,2017,pp.4990–4999.
estimationwithpointsupervision,”inProc.IEEEInt.Conf.Comput.Vis.,
| [15] C. Liu, | X. Weng, | and | Y. Mu, | “Recurrent | attentive | zooming | for joint |     |     |     |     |     |     |
| ------------ | -------- | --- | ------ | ---------- | --------- | ------- | --------- | --- | --- | --- | --- | --- | --- |
2019,pp.6142–6151.
| crowd | counting | and precise | localization,” |     | in Proc. | Conf. | Comput. Vis. |     |     |     |     |     |     |
| ----- | -------- | ----------- | -------------- | --- | -------- | ----- | ------------ | --- | --- | --- | --- | --- | --- |
PatternRecognit.,2019,pp.1217–1226. [42] K.He,X.Zhang,S.Ren,andJ.Sun,“Deepresiduallearningforimage
|     |     |     |     |     |     |     |     | recognition,” | in  | Proc. Conf. | Comput. | Vis. Pattern Recognit., | 2016, pp. |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ----------- | ------- | ----------------------- | --------- |
[16] M.Cordts,M.Omran,S.Ramos,T.Rehfeld,M.Enzweiler,R.Benenson,
770–778.
U.Franke,S.Roth,andB.Schiele,“Thecityscapesdatasetforsemantic
|     |     |     |     |     |     |     |     | [43] A. Paszke, | S.  | Gross, | F. Massa, | A. Lerer, J. Bradbury, | G. Chanan, |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | ------ | --------- | ---------------------- | ---------- |
urbansceneunderstanding,”inProc.Conf.Comput.Vis.PatternRecog-
|     |     |     |     |     |     |     |     | T. Killeen, | Z.  | Lin, N. | Gimelshein, | L. Antiga et | al., “Pytorch: An |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ------- | ----------- | ------------ | ----------------- |
nit.,2016,pp.3213–3223. imperativestyle,high-performancedeeplearninglibrary,”inAdv.Neural
[17] K.Chen,C.C.Loy,S.Gong,andT.Xiang,“Featureminingforlocalised Inf.Process.Syst.,2019,pp.8024–8035.
crowdcounting.”inProc.Brit.Mach.Vis.Conf.,vol.1,no.2,2012,p.3. [44] D.P.KingmaandJ.Ba,“Adam:Amethodforstochasticoptimization,”
[18] Z. Yan, Y. Yuan, W. Zuo, X. Tan, Y. Wang, S. Wen, and E. Ding, arXivpreprintarXiv:1412.6980,2014.
“Perspective-guidedconvolutionnetworksforcrowdcounting,”inProc.
|                                           |     |     |     |     |     |     |     | [45] Z. Wang, | A.          | C. Bovik, | H. R.            | Sheikh, and E. P. | Simoncelli, “Image |
| ----------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------- | ----------- | --------- | ---------------- | ----------------- | ------------------ |
| IEEEInt.Conf.Comput.Vis.,2019,pp.952–961. |     |     |     |     |     |     |     |               |             |           |                  |                   | IEEE               |
|                                           |     |     |     |     |     |     |     | quality       | assessment: | from      | error visibility | to structural     | similarity,”       |
[19] H.Idrees,I.Saleemi,C.Seibert,andM.Shah,“Multi-sourcemulti-scale transactionsonimageprocessing,vol.13,no.4,pp.600–612,2004.
countinginextremelydensecrowdimages,”inProc.Conf.Comput.Vis. [46] P.HuandD.Ramanan,“Findingtinyfaces,”inProc.Conf.Comput.Vis.
PatternRecognit.,2013,pp.2547–2554. PatternRecognit.,2017,pp.1522–1530.
[20] Q. Wang, J. Gao, W. Lin, and Y. Yuan, “Learning from synthetic data [47] J.Gao,T.Han,Q.Wang,andY.Yuan,“Domain-adaptivecrowdcounting
for crowd counting in the wild,” in Proc. Conf. Comput. Vis. Pattern viainter-domainfeaturessegregationandgaussian-priorreconstruction,”
Recognit.,2019,pp.8198–8207. arXivpreprintarXiv:1912.03677,2019.
| [21] V. A. | Sindagi, | R. Yasarla, | and | V. M. | Patel, “Pushing |     | the frontiers | of  |     |     |     |     |     |
| ---------- | -------- | ----------- | --- | ----- | --------------- | --- | ------------- | --- | --- | --- | --- | --- | --- |
unconstrainedcrowdcounting:Newdatasetandbenchmarkmethod,”in
Proc.IEEEInt.Conf.Comput.Vis.,2019,pp.1221–1231.
| [22] V. Sindagi, |          | R. Yasarla, | and | V. Patel,   | “Jhu-crowd++: |     | Large-scale    |     |     |     |     |     |     |
| ---------------- | -------- | ----------- | --- | ----------- | ------------- | --- | -------------- | --- | --- | --- | --- | --- | --- |
| crowd            | counting | dataset     | and | a benchmark | method,”      |     | arXiv preprint |     |     |     |     |     |     |
arXiv:2004.03597,2020.
[23] Q.ZhangandA.B.Chan,“Wide-areacrowdcountingviaground-plane
densitymapsandmulti-viewfusioncnns,”inProc.Conf.Comput.Vis.
PatternRecognit.,2019,pp.8297–8306.
| [24] L. Zhang, | M.  | Shi, and | Q. Chen, | “Crowd | counting | via | scale-adaptive |     |     |     |     |     |     |
| -------------- | --- | -------- | -------- | ------ | -------- | --- | -------------- | --- | --- | --- | --- | --- | --- |
convolutionalneuralnetwork,”inProc.IEEEWinterConf.Appl.Comput.
Vis.,2018,pp.1113–1121.
[25] D.Lian,J.Li,J.Zheng,W.Luo,andS.Gao,“Densitymapregression
guideddetectionnetworkforrgb-dcrowdcountingandlocalization,”in
Proc.Conf.Comput.Vis.PatternRecognit.,2019,pp.1821–1830.
| [26] Y. Fang, | B. Zhan,    | W.      | Cai, S. | Gao, and    | B. Hu,     | “Locality-constrained |               |     |     |     |     |     |     |
| ------------- | ----------- | ------- | ------- | ----------- | ---------- | --------------------- | ------------- | --- | --- | --- | --- | --- | --- |
| spatial       | transformer | network | for     | video crowd | counting,” |                       | in Proc. IEEE |     |     |     |     |     |     |
Int.Conf.Multi.Expo,2019,pp.814–819.
[27] W.Liu,M.Salzmann,andP.Fua,“Context-awarecrowdcounting,”in
Proc.Conf.Comput.Vis.PatternRecognit.,2019,pp.5099–5108.
| [28] R. Bahmanyar, |                | E. Vig, | and P.    | Reinartz,  | “Mrcnet:  | Crowd | counting and   |     |     |     |     |     |     |
| ------------------ | -------------- | ------- | --------- | ---------- | --------- | ----- | -------------- | --- | --- | --- | --- | --- | --- |
| density            | map estimation |         | in aerial | and ground | imagery,” |       | arXiv preprint |     |     |     |     |     |     |
arXiv:1909.12743,2019.
[29] L.Wen,D.Du,P.Zhu,Q.Hu,Q.Wang,L.Bo,andS.Lyu,“Drone-based
jointdensitymapestimation,localizationandtrackingwithspace-time
multi-scaleattentionnetwork,”arXivpreprintarXiv:1912.01811,2019.
[30] J.Johnson,A.Alahi,andL.Fei-Fei,“Perceptuallossesforreal-timestyle
| transferandsuper-resolution,”inProc.Eur.Conf.Comput.Vis. |     |     |     |     |     |     | Springer, |     |     |     |     |     |     |
| -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
2016,pp.694–711.
[31] K.SimonyanandA.Zisserman,“Verydeepconvolutionalnetworksfor
large-scaleimagerecognition,”arXivpreprintarXiv:1409.1556,2014.
N.R.DraperandH.Smith,Appliedregressionanalysis.
| [32] |     |     |     |     |     |     | JohnWiley& |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
Sons,1998,vol.326.
| [33] X. Cao, | Z. Wang, | Y. Zhao, | and | F. Su, | “Scale aggregation |     | network for |     |     |     |     |     |     |
| ------------ | -------- | -------- | --- | ------ | ------------------ | --- | ----------- | --- | --- | --- | --- | --- | --- |
accurateandefficientcrowdcounting,”inProc.Eur.Conf.Comput.Vis.,
2018,pp.734–750.
[34] J.Gao,Q.Wang,andX.Li,“Pccnet:Perspectivecrowdcountingvia
spatialconvolutionalnetwork,”IEEETrans.CircuitsSyst.VideoTechnol.,
2019.
[35] J.Liu,C.Gao,D.Meng,andA.G.Hauptmann,“Decidenet:Counting
| varying      | density | crowds | through       | attention | guided  | detection  | and density |     |     |     |     |     |     |
| ------------ | ------- | ------ | ------------- | --------- | ------- | ---------- | ----------- | --- | --- | --- | --- | --- | --- |
| estimation,” | in      | Proc.  | Conf. Comput. | Vis.      | Pattern | Recognit., | 2018, pp.   |     |     |     |     |     |     |
5197–5206.
| [36] S. Ren, | K. He, | R. Girshick, | and | J. Sun, | “Faster | r-cnn: | Towards real- |     |     |     |     |     |     |
| ------------ | ------ | ------------ | --- | ------- | ------- | ------ | ------------- | --- | --- | --- | --- | --- | --- |
timeobjectdetectionwithregionproposalnetworks,”inAdv.NeuralInf.
Process.Syst.,2015,pp.91–99.