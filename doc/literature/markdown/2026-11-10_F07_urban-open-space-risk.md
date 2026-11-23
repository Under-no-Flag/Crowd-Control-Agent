sustainability
Article
Risk Assessment of Crowd-Gathering in Urban Open Public
Spaces Supported by Spatio-Temporal Big Data
YichengYang1,JiaYu1,2,*,ChenyuWang1andJiahongWen1
1 SchoolofEnvironmentalandGeographicalSciences,ShanghaiNormalUniversity,Shanghai200234,China;
yangyicheng100@foxmail.com(Y.Y.);Caricherrina@outlook.com(C.W.);jhwen@shnu.edu.cn(J.W.)
2 KeyInnovationGroupofDigitalHumanitiesResourceandResearch,ShanghaiNormalUniversity,
Shanghai200234,China
* Correspondence:yujia@shnu.edu.cn
Abstract:Theurbanopenpublicspacesaretheareaswherepeopletendtogathertogether,which
mayleadtogreatcrowd-gatheringrisk.Thispaperproposesanewmethodtoassesstherankand
spatialdistributionofcrowd-gatheringriskinopenpublicspacesinalargeurbanarea. Firstly,a
crowddensityestimationmethodbasedonTencentuserdensity(TUD)dataisbuiltfordifferent
times in open public spaces. Then, a reasonable crowd density threshold is delimited to detect
criticalcrowdsituationsinopenpublicspacesandfindoutthekeyopenpublicspacesthatneedto
haveintensivecrowd-gatheringprevention. Forestimatingthecrowd-gatheringriskinkeyopen
publicspaces,thequantifiedriskassessmentapproachisconductedbasedontheclassicalrisktheory
thatsimultaneouslyconsiderstheprobabilityofanaccidentoccurring,theseverityoftheaccident
consequence,andtheriskaversionfactor. AcasestudyoftheareawithintheOuter-ringRoadof
Shanghaiwasconductedtodeterminethefeasibilityofthenewmethod. Thethematicmapsthat
describetheranksandspatialdistributionofcrowd-gatheringriskweregenerated.Accordingtothe
riskmaps,thegovernmentcandeterminethecrowdcontrolmeasuresindifferentareastoreducethe
crowd-gatheringriskandpreventdangerousevents.
Citation:Yang,Y.;Yu,J.;Wang,C.;
Wen,J.RiskAssessmentof Keywords: openpublicspace;crowd-gatheringrisk;crowddensity;Tencentuserdensity(TUD);
Crowd-GatheringinUrbanOpen
Shanghai
PublicSpacesSupportedby
Spatio-TemporalBigData.
Sustainability2022,14,6175.
https://doi.org/10.3390/su14106175
1. Introduction
AcademicEditor:JianFeng
Withworldwideurbanization,theproportionofurbanpopulationisprojectedtoreach
66%by2050[1]. Theremarkablygrowingpopulationismakingcitiesevenmorecrowded
Received:13April2022
Accepted:17May2022 and increases the crowd-gathering risks [2]. According to incomplete global statistics,
Published:19May2022 thousandsofpeopledieintheemergenciesoccurringincrowd-gatheringactivitiesper
year[3]. Inopenpublicspaces, whichareopen-boundaryplaces, crowdaccessingand
Publisher’sNote:MDPIstaysneutral
leavingareunregulated,makingthemmorelikelytohavelargeandriskycrowd-gatherings
withregardtojurisdictionalclaimsin
comparedtootherplaces. Duetothehighdensityofthecrowd,onceacrowdaccident
publishedmapsandinstitutionalaffil-
occurs,itwillcauseseverecasualties[4–6]. Forexample,intheLoveParadeaccidentof
iations.
2010inDuisburg,Germany,21peoplediedandmorethan500peoplewereinjured[7];in
thestampedethatoccurredintheChenyiSquareofShanghai,36peoplediedand49people
were injured [8]. The rising number of these accidents has begun to arouse people’s
Copyright: © 2022 by the authors. attentiontocrowdsafetyinopenpublicspaces. Studyontheemergencymanagementof
Licensee MDPI, Basel, Switzerland. publicsecurityinopenpublicspaceswithhighcrowdshasgraduallybecomeafocusarea
This article is an open access article inacademia[9].
distributed under the terms and Urban open public spaces are the open spaces in cities that are open to all urban
conditionsoftheCreativeCommons residentsandwithoutspecificboundaries[10]. Openpublicspacesareusuallylocatednear
Attribution(CCBY)license(https:// thetrafficfacilitiesorcommercialfacilitiesinthecenterofacity,wherecrowd-gathering
creativecommons.org/licenses/by/ situationseasilyoccur. Moreover,becauseoftheopen-boundarycharacteristic,thecrowd
4.0/).
Sustainability2022,14,6175.https://doi.org/10.3390/su14106175 https://www.mdpi.com/journal/sustainability

Sustainability2022,14,6175 2of25
flowsinopenpublicspaceshavehighuncertaintyandcrowdcongestionseasilyoccurat
bottleneckplaces,whichrisestheriskofstampedeaccidents.
Existingstudiesoncrowdsafetyinopenpublicspacesmainlyfocusontheobserva-
tionandmeasurementofcrowdtraffic,computersimulationofcrowdmovements,and
performance-baseddesignofbuildings[11]. Forinstance,Helbingetal.[12]proposedthe
socialforcemodel(SFM)tosimulateandanalyzethepedestrianmovementcharacteristics
inbothnormalandevacuationsituations. LiuandKaneda[13]usedanagent-basedsimu-
lationmodeltotesttheefficiencyofdifferentspatialoperationsormanagementplansand
improvecrowdsafetyinhigh-densityenvironments. Moreover,somescholarshavecon-
ductedstudiesonriskassessmentofcrowd-gathering. Huetal.[14]utilizedtwomethods,
nodeaccessfrequencymethod(NAFM)andcombinedcriticalclustermodel(CCCM),to
identifykeynodeswithhighcrowd-gatheringriskinanopenpublicspaceinBeijing. Still
etal.[15]proposedacrowdsafetyassessmentmodeltoestimatethecrowdsafetyinthe
publicspacesofassembly. Accordingtotheclassicalrisktheory,Liuetal.[16]selectedfour
evaluationfactorstobuildaquantitativecrowd-gatheringriskassessmentmodelforurban
publicspaces. Zhangetal.[17]proposedamethodtoevaluatecrowdsafetybasedonfuzzy
inferencethatconsideredthenumberofpedestriansandthedistributionuniformityastwo
kindsofattributesofacrowd. Thecrowd-gatheringriskinopenpublicspacesisdifferent
fromthatofotherpublicspacesthathavespecificboundariesandfences. Theriskisclosely
relatedtotheinternalandexternalenvironmentsoftheopenpublicspaces. Forexample,
theseriouscasualtiescausedbythestampedeinShanghaiin2014werenotonlybecause
ofthehighcrowddensityinChenyiSquare. Thehighpopulationdensityonthenearby
roadsandthehighcrowddensityintheadjacentopenpublicspaces,suchastheNanjing
RoadPedestrianStreet, madeitverydifficulttoevacuatetheinternalcrowd. Thiswas
alsoanimportantcontributingfactortothestampedeaccident. However,previousstudies
mostlyfocusedonaspecificpublicspacewithoutsimultaneouslyconsideringinternaland
externalriskfactorsofcrowd-gathering,andrarelyfocusedonthecrowd-gatheringriskin
alargeregion. Understandingthedynamicspatialdistributionofcrowd-gatheringrisk
onacityscaleisofgreatsignificancetoimproveurbanplanningandreducetheriskof
crowd-gathering.
Thepredictionandearlywarningbasedonthestatusofcrowd-gatheringthrough
measurableparametersofthecrowdisthemaintechnicalmethodtoreducethecrowd-
gatheringrisk[11]. Thecrowddensity,i.e.,thenumberofpeopleperunitarea,hasbeen
identifiedasoneofthemostimportantfactorstoassesstheriskofcrowd-gatheringinopen
publicspaces[18–20]. However,thetraditionalcrowddensityestimationapproacheshave
theirlimitationswhenappliedtoopenpublicspaces. Forinstance, thefieldsurveyap-
proachistime-consumingandlaborious,anditisdifficulttouseforopenpublicspacesina
largeregion. Thesensordetectionapproachisanothertraditionalcrowddensityestimation
method. Thisapproachrequirestheallocationofsensorstocounttheenteringpersonnel,
which is more suitable for public spaces with access control. However, in open public
spaces,peoplecanenterandleaveatwill. Therefore,itisdifficulttousethisapproachto
countthenumberofpeopleataspecifictimeandestimatethecrowddensity. Thethird
exampleof atraditionalmethod isthevideo-based approach. Italso haslimitationsin
thatthelow-lightconditionsmakeitdifficulttoobtainanaccurateestimationofthecrowd
densityandthewholepublicspaceisunlikelytobecovered[21,22]. Inrecentyears,with
thedevelopmentofwirelessnetworktechnology,mobiledevices,suchassmartphones,
have been popularized. Spatio-temporal big data based on mobile devices have been
increasinglyconsideredformonitoringthecrowddensity[21,23]. Tencentuserdensity
(TUD)dataarebigdatageneratedbythelocationofsmartphoneuserswhouseTencent
applications[24]. TUDdatahavebeenwidelyutilizedinresearchconsideringurbanpopu-
lationdistributionmapping[25–27],identificationofurbanfunctionalareas[28],parkuse
measurement[29,30],estimationofpotentialvictimsofburglary[31],measuringpolycen-
tricurbanstructures[32],urbanlanduseclassification[33],andinotherstudies[24,34,35].

Sustainability2022,14,6175 3of25
TUDdatacancoverawiderangeareawithhightemporalandspatialresolution. Hence,
TUDdatahavethepotentialtoestimatethecrowddensitiesinurbanopenpublicspaces.
Consideringthelimitationsofexistingstudies,anewmethodtoassesstherankand
spatial distribution of crowd-gathering risk in open public spaces is proposed in this
study. Thismethodfirstproposesanewapproachtoestimatethecrowddensitybasedon
spatio-temporalbigdatainurbanopenpublicspaces. Then,thecrowddensityestimation
approachisintegratedinthespatio-temporalcrowd-gatheringriskassessmentmethodas
animportantfactor. Thecrowd-gatheringriskassessmentmethodintegrativelyconsiders
theoccurrenceprobabilityofcrowd-gatheringevents,theseverity,andtheriskaversion
factor,whichisonthebasisoftheclassicalrisktheory. Thematicmapsdescribingtheranks
and spatial distribution of crowd-gathering risk can be generated. A case study of the
areawithintheOuter-ringRoadofShanghaiwasconductedtodeterminethefeasibility
of the new method. The structure of this paper is organized as follows: the proposed
methodologyisintroducedinSection2. InSection3, thecasestudyisimplementedto
verifytheapplicabilityofthemethod. Theresultsofriskassessmentofcrowd-gathering
anddiscussionarepresentedinSection4. Theconclusionsandanoutlooktothefutureare
giveninSection5.
2. Methodology
Todevelopthemethodologyofthisstudy,aTUD-data-basedcrowddensityestimation
methodforopenpublicspaceswasfirstbuilt. Becauseitisdifficulttoassessthedynamic
crowddensitymerelybytheTUDdata,aTUD–populationcalibrationmethodwasbuilt
to describe the relation between the TUD data and the population data in residential
land parcels, and calibrate the TUD data by a linear regression function. Utilizing the
method, thedynamiccrowddensityintheurbanopenpublicspacescanbeeffectively
estimated. Afterthecrowddensityestimation,areasonablecrowddensitythresholdcan
bedelimitedtodetectcriticalcrowdsituationsinopenpublicspacesanddeterminethe
keyopenpublicspacesthatneedtohaveintensivecrowd-gatheringprevention. Secondly,
thequantifiedriskassessmentmethodofcrowd-gatheringforurbanopenpublicspaces
was built on the basis of classical risk theory. Thematic maps that describe rank and
spatialdistributionofcrowd-gatheringriskscanbegenerated. Therisklevelsandspatial
distributioncharacteristicsprovidedinthemapscanhelpthegovernmentandrelevant
departmentsdeterminethecrowdcontrolmeasuresindifferentopenpublicspacesand
regionstoreducethecrowd-gatheringrisk.
Figure1showstheworkflowofthemethod. Theworkflowmainlyconsistsoftwoma-
jorparts(Figure1): (1)crowddensityestimationforopenpublicspaces;(2)riskassessment
ofcrowd-gatheringinopenpublicspaces.
2.1. CrowdDensityEstimationforOpenPublicSpaces
2.1.1. TUD–PopulationCalibrationMethod
TheTencentuserdensity(TUD)data,providedbyTencentCompanyinChina(https:
//www.qq.com,accessedon31August2019),isakindofspatio-temporalbigdatawith
finespatialandtemporalresolution. Thedatacanreflectthedensityofsmartphoneusers
usingTencentapplications. AccordingtotherecentreportsfromTencent,whichisone
of the largest Internet companies in the world, the proportion of Tencent users in the
totalpopulationinChinaisover70%andthisproportionismorethan90%inChinese
first-tier cities. In the Tencent data, the geographic space is divided into many square
grids. Thelocationsofuserscanberecorded,andthenumberofusersineachgridcanbe
convertedintoadensityweight,whichcanprovideadynamicuserdensitydistribution
intheurbanarea. TheTUDdatahavebeenproventohavehighcorrelationwithurban
populationdistribution.

Sustainability2022,14,6175 4of25
Sustainability 2022, 14, x FOR PEER REVIEW 4 of 26
FFigiguurere1 1..T Thheem meeththooddoolologgyyf rfraammeewwoorrkki nint hthisiss stutuddyy..
2.1. CHroowwde vDeern,dsiutye Etostitmheateionnc rfoyrp Otiopenno PfutbhleicT SUpaDceds ata,theTUDvaluesdonotrepresent
th2.e1.r1e. aTlUuDse–rPnoupmulbaetirosn. CMaelaibnrwathioilne ,Maeltthhooudg h the TUD data have high correlation with
the population distribution, the TUD value of a grid cannot be directly utilized as the
The Tencent user density (TUD) data, provided by Tencent Company in China
populationorcrowdnumberofthatgrid. Accordingtoafieldinvestigationfromanother
(https://www.qq.com, accessed on 31 August 2019), is a kind of spatio-temporal big data
paper [29], about 20–30% of the park users are not included in the TUD data, such as
with fine spatial and temporal resolution. The data can reflect the density of smart phone
children and others without mobile devices and those who do not use Tencent Apps.
users using Tencent applications. According to the recent reports from Tencent, which is
Hence, the TUD data do not include everyone’s location information. Hence, a TUD–
one of the largest Internet companies in the world, the proportion of Tencent users in the
populationcalibrationmethodisindispensabletoestimatethecrowddensityoftheopen
total population in China is over 70% and this proportion is more than 90% in Chinese
publicspaces. Thecalibrationmethodcanprovidethedescriptionoftherelationbetween
first-tier cities. In the Tencent data, the geographic space is divided into many square

Sustainability2022,14,6175 5of25
theTUDdataandtherealspatialpopulationdistribution. Twoassumptionsweremade
asfollows:
(1)Atnighttime(21:00–22:00inthisstudy),theurbanresidentsarealldistributedon
residentiallandparcels: Itisofhighprobabilitythatpeopleareinresidentialbuildings
during this period at nighttime. The floating population on residential land parcels is
not considered in this study because of its random distribution and relatively smaller
populationsizecomparedtothepermanentpopulation.
(2) For the estimated period in daytime and nighttime in this study, the relation
betweentheTUDdataandtherealspatialpopulationdistributionisstable.
Basedontheseassumptions,theTUD–populationcalibrationmethod,whichbuildsa
linearregressionfunctionbetweenthecensuspopulationdataandnighttimeTUDdata,is
representedbyEquation(1)asfollows:
P = b +b TUD +e (1)
SD(i) 0 1 SD(i)
wherethedependentvariableP isthepopulationofthei-thsubdistrict;independent
SD(i)
variableTUD isthetotalTUDvaluescountontheresidentiallandparcelsofthei-th
SD(i)
subdistrict;b istheconstantvalue;b isthecoefficientforthetotalTUDvaluescountof
0 1
thei-thsubdistrict. ThereasonwhythenighttimeTUDdataareusedhereisthattheurban
residentsaremostlyinresidentialareasinthenighttime. Inotherwords,thenighttime
TUDdatahavethehighestcorrelationwiththeurbanresidentialpopulation.
The regression analysis can be executed to estimate the mathematic relation be-
tweentheTUDdataandtheurbanpopulation. Aftertestingandverifyingthemethod,
Equation(2)canbeusedtodistributethepopulationineachtime. Whencalculatingthe
populationineachgrid,theestimatedgridpopulationwillbebiasediftheconstantvalue
b ofthegivensubdistrictisaveragelyassignedtoeachgrid[27]. Toavoidthisproblem,the
0
constantvalueb ofthegridswithinthegivensubdistrictcanbedistributedaccordingto
0
thenumericalvalueoftheTUDgrid,i.e.,thegridswithlargerTUDvaluescontributemore
totheconstant,whilethegridswithsmallerTUDvaluescontributeless. Themathematical
equationisasfollows:
(cid:16) (cid:17)
yˆ = b × TUD /TUD +b TUD (2)
(i,j) 0 (i,j) SD(i) 1 (i,j)
where yˆ is the population of the j-th grid in the i-th subdistrict; TUD is the TUD
(i,j) (i,j)
valueofthej-thgridinthei-thsubdistrict.
Figure2describestheapplicationprocessoftheTUD–populationcalibrationmethod.
First,anoverlayanalysisonthreekindsofspatialdata(nighttimeTUDdata,residential
landparcels,andsubdistrictboundary)isconductedtoobtainthetotalTUDvalueson
residential land parcels of each subdistrict. Because the population of each subdistrict
can be acquired from census data, a linear regression function can be built to describe
themathematicrelationbetweenthepopulationcensusdataandthenighttimeTUDdata.
Utilizingthefunction,theTUDdataintheestimatedtimeperiodscanbecalibratedbythe
methodtoassessthecrowdnumberdataforeachgridinthestudyarea.

SustSauinsatabiinliatybi 2li0ty222,0 1242,, x1 4F,O6R17 P5EER REVIEW  6 of 626o f25

Figure 2. The application process of TUD–population calibration method.
Figure2.TheapplicationprocessofTUD–populationcalibrationmethod.
2.1.22..1 C.2r.oCwrdow DdenDseitnys iEtystiEmstaimtioanti on
BasBeads oedn othnet hTeUTDU–pDo–ppuolpautiloanti ocanlicbarlaibtiroant imonetmhoetdh, otdhe, trheealr epaolppuolpatuiloant ioinn eianceha gchridg rid
canc abne ebsetiemstaimtedat, eadn,da nthdetnh tehnet thoetatol tnaulmnubmerb oefr poefoppeloe pinle eianceha ochpeonp epnubpluicb slipcascpea ccaenc abne be
obtoabinteadin tehdrothurgohu gsphastpiaalt oiavleorvlaeyr laanyaalnysailsy sbiestwbeetewne tehnet phoeppuolpautiloanti oasnseassssmesesnmt ernetsurelts ualntda nd
thet shpeastpiaalt diaaltda aotfa thofe tohpeeonp peunbpliucb slpicacspesa.c Tehs.eT chroewcrdo wdedndsietny siinty thine t𝑘h-ethk -otpheonp penubpluicb slpicascpea ce
at taimttei m𝑡 ectacna bneb oebotabitnaeinde bdyb EyqEuqautiaotnio (n3)( 3a)sa fsoflloollwows: s:
|     |     |     |                 | ∑ ∑ (cid:3015) N 𝑦 (cid:3548)        |         |     |     |      |
| --- | --- | --- | --------------- | ------------------------------------ | ------- | --- | --- | ---- |
|     |     |     | 𝐶(cid:3554)     | (cid:3037) ( y(cid:3037)ˆ,(cid:3038) | )       |     |     |      |
|     |     |     | 𝐷 ˆD (𝑡 ( , 𝑘 ) | ) = = j                              | (j , k) |     |     | (3)  |
|     |     |     | C t ,k          | 𝐴 𝑟 𝑒 𝑎                              |         |     |     | (3)  |
Are(cid:3038)a
k
where 𝐶(cid:3554)𝐷(𝑡,𝑘) is the estimated crowd density of the 𝑘-th open public space at time 𝑡;
ˆD (t )
𝑦(cid:3548) w   h i e s r  t e h C e  po p , u k l a i t s io t n h   e o e f  s t t h im e  a𝑗- te th d  g c r r i o d w  i d n  d th e e n   s𝑘it - y th o  o f p th e e n  k p - u th bl o i p c  e s n pa p c u e b ;  l𝐴ic𝑟s𝑒p𝑎a c   e is a  t t h t e im  ar e e t a ;   y o ˆ (fj ,k)
((cid:3037),(cid:3038) ) (cid:3038)
isthepopulationofthej-thgridinthek-thopenpublicspace; Area istheareaofthek-th
the 𝑘-th open public space.  k
openpublicspace. The correlation coefficient (CC) and mean absolute error (MAE), which are well-
Thecorrelationcoefficient(CC)andmeanabsoluteerror(MAE),whicharewell-known
known accuracy assessment indexes of population mapping, were selected to comprehen-
accuracyassessmentindexesofpopulationmapping,wereselectedtocomprehensively
sively assess the accuracy of the crowd density estimation result. The CC and MAE are
assesstheaccuracyofthecrowddensityestimationresult. TheCCandMAEarecalculated
calculated by comparing the estimated crowd density and the crowd density samples gen-
bycomparingtheestimatedcrowddensityandthecrowddensitysamplesgeneratedby
erated by the official released real-time passenger flow data or by field surveys. The equa-
theofficialreleasedreal-timepassengerflowdataorbyfieldsurveys. Theequationsfor
tions for these indexes are as follows:
theseindexesareasfollows:
|     |                      | ∑(cid:3015)                      | (𝐶𝐷 −𝐶𝐷                                              | )(𝐶(cid:3554)𝐷                                    | −𝐶(cid:3554)𝐷        |                                              | )                                                       |          |
| --- | -------------------- | -------------------------------- | ---------------------------------------------------- | ------------------------------------------------- | -------------------- | -------------------------------------------- | ------------------------------------------------------- | -------- |
| CC= |                      | ∑(cid:3036)(cid:2880)N(cid:2869) | (cid:3036)                                           | (cid:3040) (cid:3032)(cid:3028)(cid:3041)         | (cid:0) (cid:3036)ˆD | (cid:3040) Cˆ(cid:3032) (cid:3028)(cid:3041) | (cid:1)                                                 |          |
|     |                      |                                  | (C D −C                                              | D m e a n )                                       | C −                  | D m                                          | e a n                                                   |          |
| CC= |                      | i=                               | 1 i                                                  |                                                   | i                    |                                              |                                                         | (4) (4)  |
|     | (cid:3493)(cid:113)∑ | (cid:3015) (𝐶 𝐷                  | − 𝐶𝐷                                                 | )(cid:2870) (cid:3495) (cid:113)∑ (cid:3015)      | (𝐶(cid:3554)𝐷        | − 𝐶(cid:3554) 𝐷                              | )(cid:2870)                                             |          |
|     | ∑                    | (cid:3036)(cid:2880)N(cid:2869)  | (cid:3036) (cid:3040) (cid:3032)(cid:3028)(cid:3041) | 2 (cid:3036)(cid:2880)∑(cid:2869)N                | (cid:0)(cid:3036)    | ˆD                                           | (cid:3040) (cid:3032) ˆD (cid:3028) (cid:3041) (cid:1)2 |          |
|     |                      | ( C                              | D − C D                                              | mean )                                            | C                    | −                                            | C mean                                                  |          |
|     |                      | i=1                              | i                                                    |                                                   | i=1                  | i                                            |                                                         |          |
|     |                      |                                  | ∑∑                                                   | (cid:3015) (cid:3627)N𝐶(cid:12) 𝐷 − −𝐶(cid:3554)𝐷 | (cid:3627)ˆD         | (cid:12)                                     |                                                         |          |
|     |                      |                                  |                                                      | (cid:3036) (cid:12) C(cid:3036)D                  | C(cid:3036)          | (cid:12)                                     |                                                         |          |
|     |                      |                                  | M MA A E E ==                                        | i i                                               |   i                  |                                              |                                                         | (5)  (5) |
𝑁
N
where 𝐶𝐷 is the actual crowd density of the i-th sample, 𝐶𝐷  is the mean value of
(cid:3036) (cid:3040)(cid:3032)(cid:3028)(cid:3041)
the actual crowd density of all samples, 𝐶(cid:3554)𝐷 is the estimated crowd density of the i-th
(cid:3036)

Sustainability2022,14,6175 7of25
whereCD istheactualcrowddensityofthei-thsample,CD isthemeanvalueofthe
i mean
actualcrowddensityofallsamples,CˆD istheestimatedcrowddensityofthei-thsample,
i
CˆD isthemeanvalueoftheestimatedcrowddensitiesofallsamples, and N isthe
mean
numberofsamplesforaccuracyassessment.
2.2. RiskAssessmentofCrowd-GatheringinOpenPublicSpace
Asmentionedintheintroductionsection,theriskassessmentsofcrowd-gathering
in previous studies mostly focused on a single public space from the microcosmic per-
spective. To our knowledge, no previous studies measured the spatial distribution of
crowd-gatheringriskmicrocosmicallyandspatio-temporallyinlargeregionsbecauseofthe
lackofeffectivemodelsanddata. However,forthegovernmentandrelevantdepartments,
it will be of great help if the key urban open public spaces that need to have intensive
crowd-gatheringpreventioncanbeidentifiedandtheriskrankofcrowd-gatheringcan
beprovidedforpublicsafetymanagement. Therefore, wedevelopedanewmethodto
assesstheriskofcrowd-gatheringinalargeareasupportedbymultisourcegeospatialbig
data. Thismethodtakesintoaccountvariouscharacteristicsofpublicspacesandcrowds.
Firstly,thekeyopenpublicspacesthatneedtohaveintensivecrowd-gatheringprevention
can be determined based on the crowd density threshold. Then, the crowd-gathering
risksofthekeyopenpublicspacesofdifferenttimescanbequantitativelyassessedbythe
crowd-gatheringriskassessmentmethod. Ariskmapwhichdescribesthecrowd-gathering
riskrankofvariousopenpublicspacescanbeproduced.
2.2.1. IdentificationofKeyOpenPublicSpaces
Whenanemergencyoccurs,individualsinacrowdedopenpublicspacemayhave
psychologicalpanicandabnormalbehaviorssuchasscreaming,shoving,andfalling,which
maycausethewholecrowdtofallintochaos[36].Therefore,itisnecessarytoidentifythese
openpublicspaceswithhighcrowddensities. Accordingtotheliteratureonthecrowd
densitystudiesofopenpublicspaces,whenthecrowddensityexceeds40–300people/ha,
thepersonnelinopenpublicspacenolongerfeelsafeandcomfortable. Whenthecrowd
densityexceeds1000–5000people/ha,thecrowdwillbeinacrowdedstate[37]. Inthis
paper,thecrowddensitythresholdof1000and300people/hawastakenasforidentifying
keyopenpublicspacesandsecondarykeyopenpublicspaces,respectively. Thespecific
identificationmethodisshowninEquations(6)and(7)asfollows.
CD =max(CD(t)) (6)
max
t

none if CD <300
 max
Key(PS) = secondaykeyopen publicspace if 300≤CD <1000 (7)
max
keyopen
publicspace if CD >1000
max
whereCD(t)istheaveragepopulationdensityoftheopenpublicspacePSattimet;CD
max
isthemaximumcrowddensityoftheopenpublicspacePSinthewholeperiodoftime;
Key(PS)isafunctiontojudgewhetherPSisakeypublicspaceorasecondarykeyopen
publicspace.
2.2.2. Crowd-GatheringRiskAssessment
Inpreviousstudies,thecrowd-gatheringriskwasusuallyassessedbasedonfactors
suchasplacecharacteristics,managementmeasures,andcrowdcharacteristics[16],since
thesefactorsdirectlyrelatetotheprobabilityandconsequencesoftheaccidents. However,
mostofthesestudiesignoredtheimpactofexternalspacesoncrowds-gatheringrisk. The
importanceofconsideringthefactorsofexternalenvironmentshasbeenexplainedinthe
Introductionsection.
Ingeneral, riskisusuallydescribedasacombinationoftheconsequencesderived
fromtherangeofpossibleaccidentsandthelikelihoodoftheseaccidents[38,39]. Inthe

Sustainability2022,14,6175 8of25
fieldofcrowd-gatheringrisk,scholarsusuallydescribethecrowd-gatheringriskbythe
possibilityofthecrowdaccidentoccurringandtheconsequencesofaccidentscausedby
crowd[11,16,40].Forexample,Liuetal.expressedthecrowd-gatheringriskinurbanpublic
spacesbythequantifiedequation“R = P×S”,wherePistheoccurringpossibilityandS
istheconsequencesofcrowdaccidents. Hence,basedonrisktheoryandpreviousstudies,
thecrowd-gatheringriskofopenpublicspacesinthisstudyisexpressedasfollows[16]:
R = P×S×A (8)
whereRisthecrowd-gatheringriskofanopenpublicspace;Prepresentstheprobability
ofanaccidentoccurringinanopenpublicspaceunderthecrowd-gatheringcondition;S
representstheseverityoftheaccidentconsequenceofanopenpublicspace; Aistherisk
aversionfactor.
ProbabilityoftheCrowdAccidentOccurrence
Theprobabilityofanaccidentoccurringinanopenpublicspacecanberepresented
bythecumulativeweightedvaluesoffourfactors: thecrowddensity,gatheringtendency,
placedangerousness,andthetrafficsituationoftheexternalenvironments. Theweightof
eachfactorisdeterminedbytheanalytichierarchyprocess(AHP)method. Thespecific
equationisasfollows:
P = α CD+α GT+α PD+α TS (9)
1 2 3 4
wherePistheprobabilityofthecrowdaccidentoccurring;CD, AT,PD,andTSrepresent
thecrowddensity,gatheringtendency,placedangerousness,andtrafficsituation,respec-
tively;α ,α ,α ,andα aretheweightsofthefourfactors.Fortheintegrationofthevarious
1 2 3 4
factors,normalizationisusedtodistributevaluesofthesefactorsbetween0and1.
(1) GatheringTendency
Thegatheringtendencyofthecrowdisbuiltbasedonthechangeofcrowddensityin
apublicspaceatdifferenttimes,whichcanbeexpressedbyafunctionofthemaximum
crowddensityandthechangerateofcrowddensityinthisperiod,showninEquation(10)
asfollows:
GT T =max(D(t i ),D(t i−1 ))× (D(t i t ) i − − t D i− ( 1 t i−1 )) (10)
whereTisthetimeperiodfromt i−1 tot i ;GT T isthegatheringtendencyofthetimeperiod
T;D(t )isthecrowddensityatthetimet.
i i
(2) PlaceDangerousness
Theplacedangerousnessisalsoanimportantfactorintheriskassessmentofcrowd-
gathering.InspiredbythestudiesofLiuetal.[16]andYeetal.[41],theplacedangerousness
factorintegrativelyconsidersthecriteriaofthefollowingfourcategories(Table1): (1)num-
berofobstacles,(2)affecteddegreeofsteps,(3)affecteddegreeofslopes,and(4)affected
degreeofgroundpavements/materials. Thevalueoftheplacedangerousnessiscalculated
bythecumulativescoresofthefourcriteriainTable1. Theabovecriteriaofthefourcate-
goriesarecollectedandassessedfromhigh-resolutionremotesensingimages,photosof
openpublicspacesobtainedfromsocialmediaplatformsandfieldsurveys. Eachcriterion
isassignedavaluefromthescore0–5. Thevalueassignmentsaredeterminedaccordingto
thespecificsituationsoftheopenpublicspacesinthestudyarea.

Sustainability2022,14,6175 9of25
Table1.Criteriaofplacedangerousnessforopenpublicplaces.
Criteria Score
Numberofobstacles 5:agreatmany;4:many;3:median;2:alittle;1:little;0:None
Affecteddegreeofsteps 5:veryhigh;4:high;3:median;2:low;1:verylow;0:None
Affecteddegreeofslopes 5:veryhigh;4:high;3:median;2:low;1:verylow;0:None
Affecteddegreeofground
5:veryhigh;4:high;3:median;2:low;1:verylow;0:None
pavements/materials
(3) TrafficSituationoftheExternalEnvironment
Urbanopenpublicspacesarequitedifferentfromotherurbanplaces,suchasresi-
dentialcommunitiesorschools. Mosturbanopenpublicspacesarecloselyrelatedtothe
externalenvironment,suchasthestreetsandroadsinthesurroundingareas. Whenan
emergency occurs, the traffic situation of the external roads affects the situation of the
internalcrowd-gatheringoftheopenpublicspace. Congestedtrafficmakesrescuingmore
difficultastherescuevehiclescannotenterthecrowdaccidentarea. Therefore,inthisstudy,
theaveragetrafficcongestiondegreeofthesurroundingroadsofanopenpublicspaceis
takenasthetrafficsituationfactoroftheopenpublicspace. Thetrafficsituationofthe
externalenvironmentforanopenpublicspaceiscalculatedasfollows:
1 ∑ N
TS = ts (11)
i
N
i=1
where N is the total number of adjacent roads of an open public space; ts is the traffic
i
situationofthei-thadjacentroad. Thetrafficsituationofeachroadisdividedintofour
levels: 0—unknown,1—expedite,2—congested,and3—blocked.
SeverityIndex
Theseverityofaccidentsinopenpublicspacesisrelatedtothecrowd-gatheringsize
exposedtotheaccidentandthecrowdstructure(suchasgenderandage). Thegreater
thecrowd-gatheringsizeexposedtotheaccident,thehighertheproportionofvulnerable
groups,andtheaccidentcasualtiesarelikelytobemoreserious. However,itisdifficultto
obtainthedataofcrowdstructureandthespecificlocationoftheaccidentsinopenpublic
spaces. Therefore,relevantstudieshavemostlyusedcrowd-gatheringsizetoindicatethe
severityofaccidents[42]. Inthisstudy,thehighcrowdmobilityinsideandoutsidethe
openpublicspaceisalsoconsidered. Peopleoutsidethepublicspacemayalsobeaffected
bythecrowd-gatheringaccident. Therefore,theweightedsumofthenumberofpeople
insidethepublicspaceandthenumberofpeopleoutsidethepublicspaceisusedtoexpress
theseverityoftheaccidentconsequenceasfollows:
S = β C +β C (12)
1 in 2 out
where C and C represent the number of people inside and outside the open public
in out
space,respectively;β andβ aretheweightcoefficientsofC andC ,respectively.
1 2 in out
RiskAversionFactor
The risk aversion factor is also an important factor in the risk assessment. Risk
assessmentshouldconsidernotonlytheextentofthedirectdamage(suchasthenumber
offatalitiesormonetarycosts), butalsotheindirectimpactoftheaccident(suchasthe
socialandeconomicimpact)[43]. Bothdirectandindirecteffectsshouldbeincludedinthe
quantitativeriskassessment,whichcanbequantitativelyrepresentedbytheriskaversion
factorinthisstudy. Theriskaversionfactordependsontwofactorsasfollows:
A =1+0.1×(γ F+γ M) (13)
1 2

Sustainability2022,14,6175 10of25
Inthisequation,Frepresentstheinfluenceofthereputationofanopenpublicspace
ontheriskaversionfactor. Crowd-gatheringaccidentsoccurringinapublicspacethathas
ahighreputationorisnearwell-knownplaces(suchasalargeconferencesite)willcause
greatersocialimpactcomparedtothoseoccurringinthepublicspacesthatarenotwell
known. TheseaccidentswillhavehighervaluesofF. Mrepresentstheinfluenceofpublic
spacetypeontheriskaversionfactor. γ andγ aretheweightcoefficientsoftwofactors.
1 2
ThevalueevaluationstandardofFfordifferentopenpublicspacesisshowninTable2.
Thesocialmediausercommentdataareusedtoevaluatethereputationofopenpublic
spaces. Thespatialdistanceanalysisisusedtoevaluatetheproximityofopenpublicspaces
towell-knownplaces.
Table2. Theinfluenceofthereputationofanopenpublicspaceontheriskaversionfactor(F)for
differenturbanopenpublicspaces.
Standard ValueofF
Apublicspacehasaveryhighreputationitself 5
Apublicspacehasahighreputationitself 4
Apublicspacelocatednearawell-knownplace 3
Apublicspacelocatedinthevicinityofawell-knownplace 2
Noneoftheabove 1
Theinfluenceofpublicspacetypeontheriskaversionfactor(M)isevaluatedaccord-
ingtothestandardinTable3.
Table3.Theinfluenceofpublicspacetypeontheriskaversionfactor(M)fordifferenttypesofurban
openpublicspaces.
Standard ValueofM
Botanicalgarden,zoo,orscenicpark 3
OtherPark 2
Square 1
Theaboveequations,includingEquations(8)to(13),areintegratedtocalculatethe
valueofcrowd-gatheringriskinopenpublicspacesquantitatively. Afterrankingtherisk
ofdifferentopenpublicspaces,ariskmapcanbegeneratedtodescribetherankandspatial
distributionofcrowd-gatheringrisk. Basedontheinformationprovidedinthemap,the
governmentandrelativeadministrativedepartmentscandiscriminatethekeyopenpublic
spacesthatneedtohaveintensivecrowd-gatheringpreventionanddeterminethecrowd
controlmeasurestoreducethecrowd-gatheringrisk.
3. CaseStudy
3.1. StudyArea
We conducted a case study in the area within the Outer-ring Road of Shanghai,
China. Shanghai is the world-famous financial, shipping, and trading center in China.
The total area of Shanghai is over 6300 km2. At the end of 2019, it had 16 districts and
215subdistricts[44]. TheareawithintheOuter-ringRoadisthecoreareaandthemost
denselypopulatedregioninShanghai. Ithasnearlyhalfofthepopulationinabout10%
of the total area of Shanghai. The proportion of Tencent users in the whole population
inthisareaishigh. Therefore,theTUDdatainthisareaareofhighquality. Takingthe
above-mentionedreasonsinconsideration,weselectedtheareawithintheOuter-ringRoad
ofShanghaiasourstudyarea(Figure3).

Sustainability 2022, 14, x FOR PEER REVIEW 11 of 26
high. Therefore, the TUD data in this area are of high quality. Taking the above-mentioned
Sustainability2022,14,6175 reasons in consideration, we selected the area within the Outer-ring Road of Shang1h1aoif a2s5
our study area (Figure 3).
FFiigguurree 33.. TThhee aarreeaa wwiitthhiinn tthhee OOuutteerr--rriinngg RRooaadd ooff SShhaanngghhaaii,, CChhiinnaa..
33..22.. DDaattaa AAccqquuiissiittiioonn aanndd PPrroocceessssiinngg
TToo ccoonndduucctt tthheer risiskka asssessessmsmenentto focf rcorwowd-dg-agthatehreinrginign iunr buarnbaonp eonpepnu bpluicbslipca scpesacinest hine
studyarea,differentdatawereacquiredforthecasestudy,includingtheresidentialland
the study area, different data were acquired for the case study, including the residential
parceldata,theopenpublicspacedata,theTUDdata,thecensusdata,andthereal-time
land parcel data, the open public space data, the TUD data, the census data, and the real-
trafficsituationdata.
time traffic situation data.
The residential land parcel data in this case study were interpreted based on 2013
The residential land parcel data in this case study were interpreted based on 2013
aerialimageswithaspatialresolutionof0.25m.
aerial images with a spatial resolution of 0.25 m.
The open public space data were obtained by visual interpretation based on the
The open public space data were obtained by visual interpretation based on the
pointsofinterest(POIs)ofopenpublicspacesfromAmapmapdata(https://ditu.amap.
points of interest (POIs) of open public spaces from Amap map data
com,accessedon10October2019). Amapisoneofthebiggestmapserviceprovidersin
(https://ditu.amap.com, accessed on 10 October 2019). Amap is one of the biggest map
China,whosemapdatahavebeenwidelyusedinurbanstudies[45]. Amongalltypesof
service providers in China, whose map data have been widely used in urban studies [45].
POIs,only“scenicspots”,“parksquare”,“park”,and“citysquare”wereselected,which
Among all types of POIs, only “scenic spots”, “park square”, “park”, and “city square”
wereconfirmedtobepublicspaces. Then,theAmapmapdatawerefurtherutilizedto
were selected, which were confirmed to be public spaces. Then, the Amap map data were
distinguish the boundaries of these public spaces. Finally, after artificial proofreading,
further utilized to distinguish the boundaries of these public spaces. Finally, after artificial
307openpublicareas(Figure3)wereconfirmedandtheirareaswerecalculated.
proofreading, 307 open public areas (Figure 3) were confirmed and their areas were cal-
TheTUDdata(Figure4)inthestudyareawerecrawledfromthe“Easygo”websiteby
culated.
awebcrawlerbasedonPythonlanguage. Forthisstudy,from25Augustto31Augustin
The TUD data (Figure 4) in the study area were crawled from the ‘‘Easygo’’ website
2019,weaccessedtheTUDdatahourlyfrom5a.m.to10p.m.(18timesadaytotally). From
by a web crawler based on Python language. For this study, from 25 August to 31 August
3Novemberto9Novemberin2019,wecrawledthedatafrom9a.m. to5p.m. (9timesa
in 2019, we accessed the TUD data hourly from 5 a.m. to 10 p.m. (18 times a day totally).
daytotally). Amongthese14days,25,31Augustand3,9Novemberwereweekends,and
From 3 November to 9 November in 2019, we crawled the data from 9 a.m. to 5 p.m. (9
therestwereworkdays. TheTUDdatawereconvertedtospatialrasterdatawithaspatial
times a day totally). Among these 14 days, 25, 31 August and 3, 9 November were week-
resolutionof27m[46],witheachgridintherasterdatahavingavaluerepresentingthe
ends, and the rest were workdays. The TUD data were converted to spatial raster data
numberofusers.
with a spatial resolution of 27 m [46], with each grid in the raster data having a value
Thecensusdataatthesubdistrictscalewereacquiredfromthe6thNationalPopulation
representing the number of users.
CensusofShanghaiin2010. SincetheTUDdatawerein2019,toobtainthepopulationin
2019,populationchangewasconsideredtoextrapolatethepopulationdatafrom2010to
2019. ThenaturalgrowthrateofeachsubdistrictwascalculatedbasedontheShanghai
StatisticalYearbookof2019,andtheresidentialpopulationofeachsubdistrictwasderived.
Moreover, when the TUD data were obtained, we fetched the real-time passenger
flowdatainscenicareasreleasedby“ShanghaiMunicipalAdministrationofCultureand
Tourism”fromthe“ShanghaiFabu”website(theauthorityinformationreleaseplatform
oftheShanghaigovernment)atthesametime,whichrecordedthereal-timenumbersof
peopleindifferentscenicareas. Thereal-timepassengerflowdatacanbeusedtorepresent
theactualreal-timecrowdnumberinopenpublicspaces. Thereare5openpublicspaces
thathavebothreal-timepassengerflowdataobtainedfrom“ShanghaiFabu”websiteand

Sustainability2022,14,6175 12of25
Sustainability 2022, 14, x FOR PEER REVIEW 12 of 26
estimatedcrowdnumberdata. Therefore,thepassengerflowdatainthese5openpublic
spaceswereusedtoassesstheaccuracyoftheestimatedcrowddensityresult.
FFiigguurree 44.. ((aa)) TThhee ttrraaffffiicc ssiittuuaattiioonn ddaattaa ((1188::0000 2266 AAuugguusstt 22001199)) aanndd ((bb)) tthhee kkeerrnneell ddeennssiittyy ooff TTUUDD ddaattaa
((2222::0000 2255 AAuugguusstt 22001199)) iinn rreessiiddeennttiiaall llaanndd ppaarrcceellss..
TRheea lc-etinmsuest rdaaftfiac ast itthuea tsiuobnddisattraic(tF sicgaulere w4e)rew aecrqeuailrseod ofrbotmain tehde 6frtohm NathtieonAaml PaoppAulPaI-,
twiohni cCheinnsculus dofe Sshroanadghcaoin ind i2ti0o1n0.i Snidnecxe tahned TrUeaDl- dtiamtae wveehreic ilne 2s0p1e9e,d toi nofbotramina tthioen p.oBpausleadtioonn
iPny 2th0o19n, lpanopguualagteio,an ccrhaawnlgeer wwaass dcoensisgindeedretdo troe terxietvraepaonldatpe rtohcee spsotphueladtaitoana dtathtae fsraomme 2ti0m10e
two h2e0n19c.r aTwheli nngattuhreaTl UgrDowdathta r.aTteh eoft reaafcfihc ssiutubdatiisotnricotf weaacsh craolcaudlawteads dbiavsiedde donin tthoef oSuhranlegvhealsi:
S0t—atuisntikcnalo wYena,r1b—ooekx poef d2i0te1,9,2 —ancdo nthgee srteesdid,eanntdia3l —pobplouclkateido.n Foofr etahcehr osuabddwisittrhicut nwkanso dwen-
rriovaedd.co ndition,theroadconditionwasassumedtobe1—expedite.
MThoereeovvaelur,a twiohneno ftphlea cTeUdDa ndgaetrao uwsenrees sowbtaasinbeads,e dweo nfehticghhe-dre tshoelu rteioaln-triemmeo pteassseennsginegr
filmowag deas,tap ihno stcoesnoicf aorpeeans rpeluebalsiecds pbya c“eSshoabntgahinaie dMufrnoimcipsaolc Aiadlmmiendisitaraptliaotnf oorfm Csulatnudrefi aenldd
surveysoftheopenpublicspaces. Thecriterion“numberofobstacles”wasevaluatedby
Tourism” from the “Shanghai Fabu” website (the authority information release platform
countingthenumbersofobstaclesineachopenpublicspace. Thenumbersofobstaclesper
of the Shanghai government) at the same time, which recorded the real-time numbers of
unitareainopenpublicspacesinthestudyareawerecalculated,andtheyweredivided
people in different scenic areas. The real-time passenger flow data can be used to repre-
intofivelevelscorrespondingtothescores0–5inTable1. Thecriterionvalueof“number
sent the actual real-time crowd number in open public spaces. There are 5 open public
ofobstacles”ofanopenpublicspacewasassignedaccordingtoitsactuallevelofobstacle
spaces that have both real-time passenger flow data obtained from “Shanghai Fabu” web-
s
n
i
u
te
m
a
b
n
e
d
r
e
p
s
e
t
r
im
u
a
n
t
i
e
t
d
a r
c
e
r
a
o
.
w
T
d
h e
n
c
u
r
m
ite
b
r
e
ia
r d
v
a
a
t
l
a
u.e s
T
o
h
f
e
“
re
a
f
f
o
fe
r
c
e
t
,
e
t
d
he
d
p
eg
a
r
s
e
s
e
en
o
g
f
e
s
r
te
f
p
lo
s
w
”a
d
n
a
d
ta
“
i
a
n
ff
t
e
h
c
e
te
s
d
e 5
d e
o
g
p
r
e
e
n
e
of slopes” were also evaluated by the same method. The criterion “affected degree of
public spaces were used to assess the accuracy of the estimated crowd density result.
groundpavements/materials”wasevaluatedbyexpertjudgementonthebasisofacquired
Real-time traffic situation data (Figure 4) were also obtained from the Amap API,
groundpavementproportionandmaterialdataoftheopenpublicspaces. Thereputations
which includes road condition index and real-time vehicle speed information. Based on
ofopenpublicspaceswerecollectedbasedonthesocialmediausercommentdataonthe
Python language, a crawler was designed to retrieve and process the data at the same time
DianpingWebsite(https://www.dianping.com,accessedon31August2019),whichisa
when crawling the TUD data. The traffic situation of each road was divided into four lev-
well-knownsocialmediaplatforminChina. Inthisstudy,thenumbersofusercomments
els: 0—unknown, 1—expedite, 2—congested, and 3—blocked. For the road with unknown
fordifferentopenpublicspaceswereutilizedtoevaluatethereputationsoftheseopen
road condition, the road condition was assumed to be 1—expedite.
public spaces. The greater the number of user comments, the higher the reputation of
The evaluation of place dangerousness was based on high-resolution remote sensing
theopenpublicspace. Furthermore,ifanurbanopenpublicspacedidnothaveahigh
images, photos of open public spaces obtained from social media platforms and field sur-
reputationitself,thenearbywell-knownplacesthathavehighreputationsweresearched
veys of the open public spaces. The criterion “number of obstacles” was evaluated by
basedonspatialdistanceanalysis. ThesearchingresultdeterminedthevalueofFofthe
counting the numbers of obstacles in each open public space. The numbers of obstacles
openpublicspace.
per unit area in open public spaces in the study area were calculated, and they were di-
v4i.dReeds uinlttso afnivde Dleivseculss scioornresponding to the scores 0–5 in Table 1. The criterion value of
“4n.1u.mTUbeDr –oPf oopbuslataticolnesC”a olifb arant ioonpeRne spuultblic space was assigned according to its actual level
of obstacle number per unit area. The criteria values of “affected degree of steps” and
Atnight,thedistributionofurbanpopulationismorestablethanthatinthedaytime.
“affected degree of slopes” were also evaluated by the same method. The criterion “af-
WecalculatedtheaveragenighttimeTUDdatabetween21:00–22:00. TheTUDdatawere
fected degree of ground pavements/materials” was evaluated by expert judgement on the
basis of acquired ground pavement proportion and material data of the open public
spaces. The reputations of open public spaces were collected based on the social media

Sustainability 2022, 14, x FOR PEER REVIEW 13 of 26
user comment data on the Dianping Website (https://www.dianping.com, accessed on 31
August 2019), which is a well-known social media platform in China. In this study, the
numbers of user comments for different open public spaces were utilized to evaluate the
reputations of these open public spaces. The greater the number of user comments, the
higher the reputation of the open public space. Furthermore, if an urban open public space
did not have a high reputation itself, the nearby well-known places that have high repu-
tations were searched based on spatial distance analysis. The searching result determined
the value of F of the open public space.
4. Results and Discussion
4.1. TUD–Population Calibration Result
Sustainability2022,14,6175 13of25
At night, the distribution of urban population is more stable than that in the daytime.
We calculated the average nighttime TUD data between 21:00–22:00. The TUD data were
overlaid with the residential land data in each subdistrict in the study area. Then, the sum
overlaid with the residential land data in each subdistrict in the study area. Then, the
of the TUD values in each subdistrict was calculated and the total TUD value of each sub-
sumoftheTUDvaluesineachsubdistrictwascalculatedandthetotalTUDvalueofeach
district was generated. The total TUD value of each subdistrict and the residential popu-
subdistrict was generated. The total TUD value of each subdistrict and the residential
lation of each subdistrict were imported in the TUD–population calibration method to
populationofeachsubdistrictwereimportedintheTUD–populationcalibrationmethodto
estimate the crowd number at each grid in the study area. The experiment results showed
estimatethecrowdnumberateachgridinthestudyarea. Theexperimentresultsshowed
that the coefficients 𝑏 and 𝑏 of the TUD–population calibration method (Equation (2))
thatthecoefficients b(cid:2868) and b(cid:2869) oftheTUD–populationcalibrationmethod(Equation(2))
0 1
were 27,654 and 55.4, respectively. The fitting results showed that the R-square of the re-
were 27,654 and 55.4, respectively. The fitting results showed that the R-square of the
gression equation was 0.76 (Figure 5). All the parameters used in the equation were sig-
regression equation was 0.76 (Figure 5). All the parameters used in the equation were
nificant at the 0.05 confidence level in the t-test, indicating that the fitting effect was good.
significantatthe0.05confidencelevelinthet-test,indicatingthatthefittingeffectwasgood.
Figure5.ThelinearregressionfittingresultoftheTUDdataandtheresidentialpopulationofeach
Figure 5. The linear regression fitting result of the TUD data and the residential population of each
subdistrictintheareawithintheOuter-ringRoadofShanghai,China.
subdistrict in the area within the Outer-ring Road of Shanghai, China.
Afterexaminingthefittingeffect,thefittingparameterswereinputintoEquation(2)
Sustainability 2022, 14, x FOR PEER REVIEWA fter examining the fitting effect, the fitting parameters were input into Equat1io4 no f( 22)6
andappliedtoeachgridinthestudyareatoobtaintheestimatedpopulationrasterdataof
and applied to each grid in the study area to obtain the estimated population raster data
thestudyarea(Figure6).
of the study area (Figure 6).
FFiigguurree 66.. TThheec aclailbirbartaetdedp oppouplautliaotniorna strearstdeart adiantath iens ttuhdey satruedaya ta9r:e0a0 oant 295:0A0u ognu st252 01A9u(greussatm 2p0l1e9d
(troes1a0m0pmlerde stool 1u0ti0o mn) .resolution).
4.2. CrowdDensityEstimationResultinUrbanOpenPublicSpace
4.2. Crowd Density Estimation Result in Urban Open Public Space
To generate the crowd number of the open public spaces, an overlay analysis was
To generate the crowd number of the open public spaces, an overlay analysis was
conductedbetweentheopenpublicspacesspatialdataandthecalibratedpopulationraster
conducted between the open public spaces spatial data and the calibrated population ras-
dataintheestimatedtimeperiods. Then, thecrowddensityineachopenpublicspace
ter data in the estimated time periods. Then, the crowd density in each open public space
wascalculatedbasedontheareaandthecrowdnumberofeachopenpublicspace. The
was calculated based on the area and the crowd number of each open public space. The
passengerflowdatainthefiveopenpublicspaceslocatedinthestudyareathatmonitored
passenger flow data in the five open public spaces located in the study area that monitored
by “Shanghai Fabu” were employed to assess the accuracy of the estimated crowd density.
The accuracy estimation results are shown in Figure 7 and Table 4.
The CCs of the three selected times (9:00, 12:00, and 15:00 from 25 August to 31 Au-
gust in 2019) in Figure 7 are all over 0.5, respectively. The MAE is 27, 27, and 37 person/ha,
respectively. The estimated crowd density is highly correlated with the passenger flow
data, which demonstrates that the proposed method is feasible to estimate the crowd den-
sity of the urban public spaces.
Figure 7. The accuracy estimation results of the crowd density at three times from 25 August to 31
August in 2019.
Table 4. The accuracy estimation results of the crowd density at different times from 25 August to
31 August in 2019.
Time CC MAE
9 0.80 27.0
10 0.21 40.0

Sustainability 2022, 14, x FOR PEER REVIEW  14 of 26

Figure 6. The calibrated population raster data in the study area at 9:00 on 25 August 2019
(resampled to 100 m resolution).
4.2. Crowd Density Estimation Result in Urban Open Public Space
To generate the crowd number of the open public spaces, an overlay analysis was
conducted between the open public spaces spatial data and the calibrated population ras-
ter data in the estimated time periods. Then, the crowd density in each open public space
was calculated based on the area and the crowd number of each open public space. The
passenger flow data in the five open public spaces located in the study area that monitored
by “Shanghai Fabu” were employed to assess the accuracy of the estimated crowd density.
The accuracy estimation results are shown in Figure 7 and Table 4.
Sustainability2022,14,6175 The CCs of the three selected times (9:00, 12:00, and 15:00 from 25 August to 3114 oAfu25-
gust in 2019) in Figure 7 are all over 0.5, respectively. The MAE is 27, 27, and 37 person/ha,
respectively. The estimated crowd density is highly correlated with the passenger flow
data, which demonstrates that the proposed method is feasible to estimate the crowd den-
by“ShanghaiFabu”wereemployedtoassesstheaccuracyoftheestimatedcrowddensity.
sity of the urban public spaces.
TheaccuracyestimationresultsareshowninFigure7andTable4.

FFiigguurree 77.. TThhee aaccccuurraaccyy eessttiimmaattiioonn rreessuullttss ooff tthhee ccrroowwdd ddeennssiittyy aatt tthhrreeee ttiimmeess ffrroomm 2255 AAuugguusstt ttoo 3311
AAuugguusstt iinn 22001199..
TTaabbllee 44.. TThhee aaccccuurraaccyye esstitmimaatitoionnr erseusultlstso fofth tehec rcorwowddd ednesnitsyityat adt idffiefrfeenretntitm tiemsefrso fmrom25 2A5u Aguusgtutsot 3to1
A31u Aguusgtuinst2 i0n1 290.19.
| Time  Time | CC  CC | MAE  MAE |
| ---------- | ------ | -------- |
| 9          | 0.80   | 27.0     |
| 9          | 0.80   | 27.0     |
| 10         | 0.21   | 40.0     |
| 10         | 0.21   | 40.0     |
| 11         | 0.41   | 32.0     |
| 12         | 0.53   | 27.0     |
| 13         | 0.66   | 24.0     |
| 14         | 0.57   | 29.0     |
| 15         | 0.57   | 37.0     |
| 16         | 0.50   | 52.0     |
| 17         | 0.64   | 32.0     |
| 18         | −0.08  | 75.0     |
TheCCsofthethreeselectedtimes(9:00,12:00,and15:00from25Augustto31August
in2019)inFigure7areallover0.5, respectively. TheMAEis27, 27, and37person/ha,
respectively.Theestimatedcrowddensityishighlycorrelatedwiththepassengerflowdata,
whichdemonstratesthattheproposedmethodisfeasibletoestimatethecrowddensityof
theurbanpublicspaces.
Toexplorethedifferenceincrowddensitydistributionintheopenpublicspacesat
different times, three times on a weekday and another three times on a weekend were
selectedforthematicmapping,respectively. Thecrowddensitiesinvariousopenpublic
spacesexhibitsignificantdifferences. Fromtheurbancenterareatotheurbanfringe,the
crowddensityofopenpublicspaceshowsadownwardtrend.
Theestimatedspatialdistributionofcrowddensityintheopenpublicspacesatthree
differenttimeson27August2019(Tuesday)isshowninFigure8.At9:00,thehighestcrowd
density of an open public space was 3928 person/ha, and the lowest was 0 person/ha.
Theaveragecrowddensityoftheopenpublicspaceswas163person/ha. At12:00,the
highestcrowddensityofanopenpublicspacewas8586person/ha,andthelowestwas
0person/ha. Theaveragecrowddensityoftheopenpublicspaceswas190person/ha.
At 15:00, the highest crowd density of an open public space was 2741 person/ha, and
thelowestwas0person/ha. Theaveragecrowddensityoftheopenpublicspaceswas
195person/ha. Theopenpublicspacesthathadhighcrowddensitiesweremostlynear
businessdistrictsandtransportationfacilities.

Sustainability 2022, 14, x FOR PEER REVIEW 15 of 26
11 0.41 32.0
12 0.53 27.0
13 0.66 24.0
14 0.57 29.0
15 0.57 37.0
16 0.50 52.0
17 0.64 32.0
18 −0.08 75.0
To explore the difference in crowd density distribution in the open public spaces at
different times, three times on a weekday and another three times on a weekend were
selected for thematic mapping, respectively. The crowd densities in various open public
spaces exhibit significant differences. From the urban center area to the urban fringe, the
crowd density of open public space shows a downward trend.
The estimated spatial distribution of crowd density in the open public spaces at three
different times on 27 August 2019 (Tuesday) is shown in Figure 8. At 9:00, the highest
crowd density of an open public space was 3928 person/ha, and the lowest was 0 per-
son/ha. The average crowd density of the open public spaces was 163 person/ha. At 12:00,
the highest crowd density of an open public space was 8586 person/ha, and the lowest
was 0 person/ha. The average crowd density of the open public spaces was 190 person/ha.
At 15:00, the highest crowd density of an open public space was 2741 person/ha, and the
lowest was 0 person/ha. The average crowd density of the open public spaces was 195
Sustainability2022,14,6175 15of25
person/ha. The open public spaces that had high crowd densities were mostly near busi-
ness districts and transportation facilities.
Figure 8. Spatial distribution of crowd density in urban public spaces in the area within the Outer-
Figure8.SpatialdistributionofcrowddensityinurbanpublicspacesintheareawithintheOuter-ring
ring Road of Shanghai at 9:00, 12:00, and 15:00 on 27 August 2019.
RoadofShanghaiat9:00,12:00,and15:00on27August2019.
Figure 9 shows the estimated spatial distribution of crowd density in the open public
Figure9showstheestimatedspatialdistributionofcrowddensityintheopenpublic
spaces at three different times on 25 August 2019 (Sunday). At 9:00, the highest crowd
spacesatthreedifferenttimeson25August2019(Sunday). At9:00, thehighestcrowd
density of an open public space was 9123 person/ha, and the lowest was 0 person/ha. The
density of an open public space was 9123 person/ha, and the lowest was 0 person/ha.
Tavheeraavgee rcargoewcdr odwendsidtyen osfi ttyheo foptheen oppuebnlicp uspbaliccess pwaacse s18w7a pse1r8so7np/ehras.o Ant/ 1h2a:.00A, tth1e2 :h0i0g,htehset
hcriogwheds tdcernoswitdy doef nasnit yopoefna npuopbleinc sppuabcleic wspaas c2e3w05a spe2r3s0o5np/hears, oann/dh tah,ea nlodwtehset lwowase s0t wpears-
0sopne/rhsao. nT/hhea a.vTehraegaev cerroawgde cdreonwsidtyd oefn tshiety oopfenth peuobpliecn sppaucbelsic wsapsa 1ce8s5 wpearsso1n8/5hpa.e Arsto 1n5/:0h0a,.
Athte1 h5i:g00h,estht ecrhoiwghde dstencrsoitwy dofd aenn soitpyeno fpaunbloicp esnpapcue bwliacss 2p0a6c0e pwearsso2n0/6h0a,p aenrsdo nth/eh lao,wanesdt
twhaesl o0 wpeersstown/ahsa0. Tpheers aovne/rahgae. cTrhoewadv dereangseitycr oofw thded oepnesnit pyuobflitch sepoapceens wpausb 1li6c9s ppearcseosnw/haas.
1D6i9ffpereernsot nfr/ohma. tDheif wfeereenktdfaryosm, tthhee owpeeenk pduabylsi,c tshpeaocpese nthpaut bhlaidc shpigache csrtohwatdh daednhsiitgihesc irno wthde
dweeneskiteineds iwnethree mweoesktleyn pdawrkesr,e bmecoasutlsye poafr tkhse, breecsaiduesnetos’f rthecerreeastiidoenn dtse’mreacnredast ioonn rdeesmt daanydss.
oTnher ecsrtodwayds .dTehnesictireosw idn dSehnasnitgihesaii nBSohtaannigchala iGBaortdaennic, aSlhGaanrgdheani, SZhoaon, gShhaainZgohoa,iS Chaenngtuhrayi
Sustainability 2022, 14, x FOR PEER RCPEVaeIrnEktWu, ar yndP amrka,nayn odtmhearn pyaorkthse irnp tahrek swienetkheenwdse ewkeerned ssigwneirfeicsaingtnlyifi hcaignhtleyr hthigahne rthtohsaen1 6it nho fot hs2ee6
iwnetehkedwayese.k days.
FFiigguurree 99.. SSppaattiiaall ddiissttrriibbuuttiioonno offc rcorowwddd denesnistyityin inu rubrabnapnu pbulibclsicp aspceasciens tihne tahree aarweait hwiniththine Othuet eOru-rtienrg-
ring Road of Shanghai at 9:00, 12:00, and 15:00 on 25 August 2019.
RoadofShanghaiat9:00,12:00,and15:00on25August2019.
TTiimmee ddiissttrriibbuuttiioonno offp pooppuulaltaitoinonin inth tehoep oepnepnu pbulibclsicp ascpeascveas rvieasribeest wbeetewnetehne twheee wkdeaeyks-
danadysw aenedk wenedeske(Fnidgsu (rFeig1u0)r.eT 1h0e). pTehaek pheoaukr hsoounrsw oene kweenedkseanpdps eaaprpedeaaretd7 :a0t0 7a:n00d a1n9d:0 109.:O00n.
wOnor wkdoaryksd,atyhse, ptheea kpehaoku hrsoauprsp eaaprpeedaaretd7 :a0t0 7a:0n0d a1n8d:0 01.8:00.
4.3. TheIdentificationoftheKeyOpenPublicSpaces
Referringtothecrowddensitystandardsinrelevantstudies[37,47],thethresholds
of300person/haand1000person/hawereusedinthiscasestudy. Anopenpublicspace
withacrowddensityhigherthan300person/haandlowerthan1000person/hainany
periodoftimeisregardedasasecondarykeyopenpublicspace,whichneedsintensive
crowd-gatheringprevention,whileanopenpublicspacewithacrowddensityhigherthan
1000person/hainanyperiodoftimeisregardedasakeyopenpublicspace.
Figure 10. The crowd number variations in all open public spaces in the study area.
4.3. The Identification of the Key Open Public Spaces
Referring to the crowd density standards in relevant studies [37,47], the thresholds
of 300 person/ha and 1000 person/ha were used in this case study. An open public space
with a crowd density higher than 300 person/ha and lower than 1000 person/ha in any
period of time is regarded as a secondary key open public space, which needs intensive
crowd-gathering prevention, while an open public space with a crowd density higher than
1000 person/ha in any period of time is regarded as a key open public space.
The weekdays and weekends showed different numbers and spatial distributions for
key open public places (Figures 11–14). In the 307 open public spaces, the numbers of the
secondary key open public spaces on weekdays and weekends were 46 and 53, the num-
bers of the key open public spaces on weekdays and rest days were 8 and 22, which is
16.3% and 24.4% of the total, respectively. The number of key open public places in Puxi
(the west side of Huangpu River) was obviously more than that in Pudong (the east side
of Huangpu River). The number of key open public spaces on the weekends showed a big
increase compared with that on the weekdays, but the increase of the secondary key open
public spaces is not significant.
As mentioned in Figures 11–14, Pudong, Jing’an, and Huangpu Districts had the larg-
est number of key and secondary key open public spaces on weekdays and weekends.
Changning, Jing’an, and Pudong had the largest increment of key and secondary key open
public spaces on weekends compared with weekdays. The prevention and control of these
areas need to be strengthened.

Sustainability 2022, 14, x FOR PEER REVIEW 16 of 26
Figure 9. Spatial distribution of crowd density in urban public spaces in the area within the Outer-
ring Road of Shanghai at 9:00, 12:00, and 15:00 on 25 August 2019.
Time distribution of population in the open public spaces varies between the week-
Sustainability2022,14,6175 days and weekends (Figure 10). The peak hours on weekends appeared at 7:00 and 1196:o0f02. 5
On workdays, the peak hours appeared at 7:00 and 18:00.
Figure10.Thecrowdnumbervariationsinallopenpublicspacesinthestudyarea.
Figure 10. The crowd number variations in all open public spaces in the study area.
Theweekdaysandweekendsshoweddifferentnumbersandspatialdistributionsfor
4.3. The Identification of the Key Open Public Spaces
key open public places (Figures 11–14). In the 307 open public spaces, the numbers of
theRseecfoenrrdinagry tok etyheo cpreonwpdu dbelincssitpya csetasnodnarwdes eiknd raeylesvaanndt swtuedekieesn [d3s7,w47e]r, eth4e6 tahnrdes5h3o,ldthse
onf u3m00b peresrsoofnt/hheak aenydo 1p0e0n0p puebrlsiocns/phaac ewseorne wuseeedk dina ytshiasn cdasrees sttduadyys. wAenr eop8eann dpu2b2l,iwc shpicahcei s
w1i6t.h3 %a carnodw2d4 .d4e%nsoiftyth heigtohtearl ,trheasnp e3c0t0iv peleyr.sTonh/ehnau amndb elroowfekre tyhaonp e1n00p0u bpleircsponla/cheas iinn aPnuyx i
p(ethrieodw eosft tsimidee oisf rHeugaanrdgepdu aRsi vae sre)cwoansdoabryv ikoeuys loypmenor peuthbalinc tshpaatcien, Pwuhdicohn gne(tehdese iansttesnisdieveo f
crHouwadn-ggpauthReriivnegr )p.rTehveenntuiomnb, werhoilfek aeny ooppeenn ppuubblilci cspspacaec ewsiothn at hcreowwede dkeennsdistys hhoigwheedr tahabnig
Sustainability 2022, 14, x FOR PEER REVIEW 17 of 26
1i0n0c0r epaesresoconm/hpa airne danwy ipthertihoadt oofn ttihmeew ise reekgdaarydse,db uats tah keeiyn corpeaesne poufbthliec ssepcaocned. arykeyopen
pubTlihces pwaeceeksdisaynso tansidg nwifieeckanent.ds showed different numbers and spatial distributions for
key open public places (Figures 11–14). In the 307 open public spaces, the numbers of the
secondary key open public spaces on weekdays and weekends were 46 and 53, the num-
bers of the key open public spaces on weekdays and rest days were 8 and 22, which is
16.3% and 24.4% of the total, respectively. The number of key open public places in Puxi
(the west side of Huangpu River) was obviously more than that in Pudong (the east side
of Huangpu River). The number of key open public spaces on the weekends showed a big
increase compared with that on the weekdays, but the increase of the secondary key open
public spaces is not significant.
As mentioned in Figures 11–14, Pudong, Jing’an, and Huangpu Districts had the larg-
est number of key and secondary key open public spaces on weekdays and weekends.
Changning, Jing’an, and Pudong had the largest increment of key and secondary key open
public spaces on weekends compared with weekdays. The prevention and control of these
areas need to be strengthened.
FFigiguurere 1111. .KKeyey ooppenen ppuubblilci cspspacaecse soonn wweeekekddaayys.s .
Figure 12. Key open public spaces on weekends.

Sustainability 2022, 14, x FOR PEER REVIEW 17 of 26
Sustainability2022,14,6175 17of25
Figure 11. Key open public spaces on weekdays.
Sustainability 2022, 14, x FOR PEER REVIEW 18 of 26
Sustainability 2022, 14, x FOR PEER REVIEW 18 of 26
FFigiguurer e121.2 K.Keye yopoepne npupbulbicli scpsapcaecse osno nwweeekeeknednsd. s.
Figure 13. The comparison of key open public spaces on weekdays and weekends in each district.
Figure13.Thecomparisonofkeyopenpublicspacesonweekdaysandweekendsineachdistrict.
Figure 13. The comparison of key open public spaces on weekdays and weekends in each district.
Figure14.Thecomparisonofsecondarykeyopenpublicspacesonweekdaysandweekendsineach
Figure 14. The comparison of secondary key open public spaces on weekdays and weekends in each
district.
dFiisgturircet .1 4. The comparison of secondary key open public spaces on weekdays and weekends in each
district.
4.4. Risk Assessment Results of Crowd-Gathering in Key Open Public Spaces
4.4. Risk Assessment Results of Crowd-Gathering in Key Open Public Spaces
4.4.1. The Calculation Results of Probability, Severity, Risk Aversion Factor, and Crowd-
G4.a4t.1h.e Trihneg CRaislcku lation Results of Probability, Severity, Risk Aversion Factor, and Crowd-
Gathering Risk
Firstly, the analytic hierarchy process (AHP) method was used to generate the weight
coeffiFciiresntltys., tThhee a nAaHlyPti c[ 4h8i]e rias rach wy ipdreolyce usss e(Ad HmPu) lmticertihteordia w taesc hunseiqdu teo. gTehniesr aatpep trhoea wche icgahnt
dcoeeteffrimciiennet sc.r Titherei aA wHePig [h4t8s] biys aa swseisdseinlyg uthseed r emlautilvtiec riimteprioar ttaencchen ioqfu teh.e Tseh icsr iateprpiar o[a4c9h]. c𝛼an,
(cid:2869)
𝛼de,t e𝛼rm, i𝛼ne cwrietreer i0a. 3w1e, i0g.2h7ts, 0b.y21 a, s0s.e2s1s. in𝛽g, th𝛽e rwelearteiv 0e.8 i4m, p0.o1r6t.a n𝛾c,e 𝛾of twheesree 0cr.5it8e,r 0ia.4 [24. 9T].h e𝛼n,,
(cid:2870) (cid:2871) (cid:2872) (cid:2869) (cid:2870) (cid:2869) (cid:2870) (cid:2869)
a𝛼cc, o𝛼rd,i n𝛼g two ethree 0E.3q1u,a 0ti.2o7n,s 0 (.291),, (01.22)1 .a n𝛽d, (𝛽13 )w, tehree p0.r8o4b, a0b.1il6it. y𝛾, s,e 𝛾ve rwitye raen 0d.5 r8i,s 0k. 4a2v.e Trshieonn,
(cid:2870) (cid:2871) (cid:2872) (cid:2869) (cid:2870) (cid:2869) (cid:2870)
faaccctoorrd oifn agl lt toh teh kee Ey qoupaetnio pnusb (l9ic), s (p1a2c)e asn ind d(1if3fe),r ethnet tpimroebsa wbielirtey c, aslecvuelaritteyd .a nFdig ruirsek 1a5v sehrosiwons
tfhacet coarl ocuf alallt itohne rkeesyu oltps efnor p 7u ab.lmic .s tpoa 8c eas. min. doinff 2e6re Antu tgimusets 2 w01e9r.e T chalec umlaotrendin.g F ipgeuarke o1n5 swheoewks-
dthaey sc aislc nuolat toionnly r tehseu lmtso fronri n7 ga .emxe. rtcoi s8e a t.imm.e o fno r2 t6h Ae uelgduesrtl y2,0 b1u9.t Talhseo mthoer pneinagk pcoemakm ount ew teimeke-
fdoary osf fisic neo wt oornklyer tsh. eP meooprlnei gnagt hexeer racnisde dtiimspee frosre tqhuei cekldlye rilny t, hbeu pt aulbsloic t hspe apceeask c oconmnemctuetde wtimithe
tfhoer oreffsiicdee wntoiarkl elarns.d Pse aonpdle t rgaaftfhice rf aacnildit dieiss,p werhsiec hq uthicekrleyf oinre t hhea vpeu ba lhici gsph arciseks coof ncnroewctedd-g watihth-
ethrien rge (sFidigeunrtiea 1l 5la).n ds and traffic facilities, which therefore have a high risk of crowd-gath-
ering (Figure 15).

Sustainability2022,14,6175 18of25
As mentioned in Figures 11–14, Pudong, Jing’an, and Huangpu Districts had the
largestnumberofkeyandsecondarykeyopenpublicspacesonweekdaysandweekends.
Changning,Jing’an,andPudonghadthelargestincrementofkeyandsecondarykeyopen
publicspacesonweekendscomparedwithweekdays. Thepreventionandcontrolofthese
areasneedtobestrengthened.
4.4. RiskAssessmentResultsofCrowd-GatheringinKeyOpenPublicSpaces
4.4.1. TheCalculationResultsofProbability,Severity,RiskAversionFactor,and
Crowd-GatheringRisk
Firstly,theanalytichierarchyprocess(AHP)methodwasusedtogeneratetheweight
coefficients. TheAHP[48]isawidelyusedmulticriteriatechnique. Thisapproachcan
determinecriteriaweightsbyassessingtherelativeimportanceofthesecriteria[49]. α ,
1
α , α , α were0.31, 0.27, 0.21, 0.21. β , β were0.84, 0.16. γ , γ were0.58, 0.42. Then,
2 3 4 1 2 1 2
accordingtotheEquations(9),(12)and(13),theprobability,severityandriskaversionfactor
ofallthekeyopenpublicspacesindifferenttimeswerecalculated. Figure15showsthe
calculationresultsfor7a.m. to8a.m. on26August2019. Themorningpeakonweekdays
isnotonlythemorningexercisetimefortheelderly,butalsothepeakcommutetimefor
officeworkers. Peoplegatheranddispersequicklyinthepublicspacesconnectedwiththe
Sustainability 2022, 14, x FOR PEER REVIEW 19 of 26
residentiallandsandtrafficfacilities,whichthereforehaveahighriskofcrowd-gathering
(Figure15).
Figure15.ThecalFciugluarteio 1n5.r eTshuel ctsalocfuplartoiobna breisliutylt,ss oefv perroitbya,briilsiktya, vseevrseiroitny,f raicstko ar,vaenrsdiocnr ofawctdo-rg, aatnhde crrinogwd-gathering
risk for urban open public spaces in the area within the Outer-ring Road of Shanghai.
riskforurbanopenpublicspacesintheareawithintheOuter-ringRoadofShanghai.
The open public spaces that have a high probability of crowd accident occurrence are
widely distributed. The high-severity areas appear in the open public spaces with both
interior and exterior crowding, which are mostly distributed in Huangpu, Hongkou, and
Changning districts.
Calculations were then conducted according to Equation (8) to generate the crowd-
gathering risk values for all the key open public spaces. The risk values were classified
into four classes according to the quantile classification method: low, middle–low, mid-
dle–high, high. The open public spaces with high risk level are mostly distributed in
Huangpu, Xuhui, Changning, Jing’an, and Hongkou districts.
4.4.2. Spatio-Temporal Distribution of Crowd-Gathering Risk in Open Public Spaces
As shown in Figure 16, the sum of crowd-gathering risk values of all the key and
secondary key open public spaces in the study area was calculated for each time from 7:00
to 19:00. In the morning of the weekends, the risk exceeded or equaled that of the week-
days. In the afternoon of the weekends, the risk was far less than that of the weekdays. In
the evening, the change of the risk values on the weekdays and weekends showed the
opposite trends. The risk on the weekdays tends to grow in the evening, while the risk on

Sustainability2022,14,6175 19of25
Theopenpublicspacesthathaveahighprobabilityofcrowdaccidentoccurrenceare
widelydistributed. Thehigh-severityareasappearintheopenpublicspaceswithboth
interiorandexteriorcrowding,whicharemostlydistributedinHuangpu,Hongkou,and
Changningdistricts.
CalculationswerethenconductedaccordingtoEquation(8)togeneratethecrowd-
gatheringriskvaluesforallthekeyopenpublicspaces. Theriskvalueswereclassifiedinto
fourclassesaccordingtothequantileclassificationmethod: low,middle–low,middle–high,
high. The open public spaces with high risk level are mostly distributed in Huangpu,
Xuhui,Changning,Jing’an,andHongkoudistricts.
4.4.2. Spatio-TemporalDistributionofCrowd-GatheringRiskinOpenPublicSpaces
As shown in Figure 16, the sum of crowd-gathering risk values of all the key and
secondary key open public spaces in the study area was calculated for each time from
Sustainability 2022, 14, x FOR PEER RE7V:I0E0Wt o19:00. Inthemorningoftheweekends, theriskexceededorequaledtha2t0 ooff t2h6e
weekdays. Intheafternoonoftheweekends,theriskwasfarlessthanthatoftheweekdays.
Intheevening,thechangeoftheriskvaluesontheweekdaysandweekendsshowedthe
oppositetrends. Theriskontheweekdaystendstogrowintheevening,whiletheriskon
the weekends tends to reduce. The time that had the highest risk value on the weekdays
theweekendstendstoreduce. Thetimethathadthehighestriskvalueontheweekdays
was 13:00, and the time on the weekends was 17:00.
was13:00,andthetimeontheweekendswas17:00.
Figure 16. Temporal distribution of total crowd-gathering risk in the open public spaces in the
Figure 16. Temporal distribution of total crowd-gathering risk in the open public spaces in the study
a
s
re
tu
a
d
.
yarea.
Thedifferenceincrowd-gatheringriskbetweentheweekdaysandweekendsissignifi-
The difference in crowd-gathering risk between the weekdays and weekends is sig-
cantatcertaintimes. Forexample,at17:00,theaveragecrowd-gatheringriskinHuangpu’s
nificant at certain times. For example, at 17:00, the average crowd-gathering risk in
open public spaces on the weekends was 1.8 times higher than that on the weekdays.
Huangpu’s open public spaces on the weekends was 1.8 times higher than that on the
However, at 13:00, the average crowd-gathering risk in Huangpu’s open public spaces
weekdays. However, at 13:00, the average crowd-gathering risk in Huangpu’s open public
onweekdayswas1.7timeshigherthanthatontheweekends. Therefore, differentpre-
spaces on weekdays was 1.7 times higher than that on the weekends. Therefore, different
ventionandcontrolstrategiesarenecessaryforweekendsandweekdays. Throughthe
prevention and control strategies are necessary for weekends and weekdays. Through the
crowd-gatheringriskassessmentresultsofthispaper,itcanbedeterminedwhichdistricts
crowd-gathering risk assessment results of this paper, it can be determined which districts
needtotakedifferentpreventivemeasuresonweekendsandweekdays.
need to take different preventive measures on weekends and weekdays.
4.5. Discussion
44.5.5. .D1.isTcuhsesVioanl ueofCrowd-GatheringAssessmentResultsinUrbanEmergency
ManagementandDecision-Making
4.5.1. The Value of Crowd-Gathering Assessment Results in Urban Emergency Manage-
ment aTnhde Dcreocwisdio-ng-aMthaekriinngg assessmentresultscanbefurtheranalyzedtosupporturban
emergencymanagementanddecision-making. Takingthecrowd-gatheringassessment
The crowd-gathering assessment results can be further analyzed to support urban
result at a time (7:00 a.m. on 26 August 2019) as an example, the global Moran’s I was
emergency management and decision-making. Taking the crowd-gathering assessment
used to explore the gathering trend of crowd-gathering risk in the open public spaces.
result at a time (7:00 a.m. on 26 August 2019) as an example, the global Moran’s I was used
Thedistancesbetweenopenpublicspaceswereusedasthespatialweightsmatrix. The
to explore the gathering trend of crowd-gathering risk in the open public spaces. The dis-
analysisresultshowedthattheglobalMoran’sIinthestudyareawas0.17.Whentheglobal
tances between open public spaces were used as the spatial weights matrix. The analysis
Moran’sIisgreaterthan0,itindicatesthatthedatapresentaglobalspatialautocorrelation.
result showed that the global Moran’s I in the study area was 0.17. When the global Mo-
ran’s I is greater than 0, it indicates that the data present a global spatial autocorrelation.
On the one hand, it showed that the distribution of high-risk open public spaces in the
study area had a cluster tendency, and on the other hand, it also showed that the crowd-
gathering risks in open public spaces were similar in adjacent areas. In other words, sim-
ilar external environmental factors will lead to high risks of crowd-gathering in adjacent
open public spaces.
Through the overall analysis of the crowd-gathering risk in the open public spaces,
this paper found that the areas at high risk of crowd-gathering were concentrated in sev-
eral key areas of the study area. By the investigation of the main urban functions in these
areas, it can be found that most of these areas have concentrated, abundant commercial
and leisure facilities. In the past urban development and construction, the monocentric
urban development pattern led to the excessive concentration of urban functions in some
individual regions and a relative increase the crowd-gathering risk. Hence, on how to re-
duce the risk of crowd-gathering in open public spaces in the downtown area, this paper
puts forward the following suggestions for the government: (1) Speed up the implemen-

Sustainability2022,14,6175 20of25
Ontheonehand, itshowedthatthedistributionofhigh-riskopenpublicspacesinthe
studyareahadaclustertendency,andontheotherhand,italsoshowedthatthecrowd-
gatheringrisksinopenpublicspacesweresimilarinadjacentareas. Inotherwords,similar
externalenvironmentalfactorswillleadtohighrisksofcrowd-gatheringinadjacentopen
publicspaces.
Throughtheoverallanalysisofthecrowd-gatheringriskintheopenpublicspaces,
thispaperfoundthattheareasathighriskofcrowd-gatheringwereconcentratedinseveral
keyareasofthestudyarea. Bytheinvestigationofthemainurbanfunctionsintheseareas,
it can be found that most of these areas have concentrated, abundant commercial and
leisurefacilities. Inthepasturbandevelopmentandconstruction,themonocentricurban
developmentpatternledtotheexcessiveconcentrationofurbanfunctionsinsomeindi-
vidualregionsandarelativeincreasethecrowd-gatheringrisk. Hence,onhowtoreduce
theriskofcrowd-gatheringinopenpublicspacesinthedowntownarea,thispaperputs
forwardthefollowingsuggestionsforthegovernment: (1)Speeduptheimplementation
of the polycentric urban development plan, ease the urban functions of the downtown
area,acceleratetheconstructionofsubsidiarycenters,anddispersethelivingandworking
populationinthemaincenterofthecity. Suchmeasurescanreducethecrowd-gathering
risk in some key open public spaces; (2) Optimize the road network structure to avoid
traffic congestion and guarantee traffic flow safety adjacent to the open public spaces;
(3)Optimizethespatiallayoutofemergencyfacilitiesandtheallocationoftheemergency
rescuepersonneltoimprovetherescueefficiencyinemergenciesforopenpublicspaces.
4.5.2. TheApplicationValueoftheCrowd-GatheringRiskAssessmentintheRisk
PreventionforaSpecificOpenPublicSpace
The crowd-gathering risk assessment method in this paper can assess the crowd-
gatheringriskintheopenpublicspacesandprovidesupportformacroscopicdecisions.
Meanwhile, it can also provide valuable decision-making data for risk prevention and
controlofthespecificopenpublicspacesinthestudyarea. TakingtheJing’anSculpture
Park(Figure17)asanexample, itwasidentifiedasasecondarykeyopenpublicspace.
Duringthetimeperiodinthisstudy(from25Augustto31August2019),89%ofthetime
periods had high crowd-gathering risks. The quantitative risk value on weekends was
significantly higherthan that on weekdays. Therefore, three representative times (8:00,
14:00,and18:00)on31August2019(aweekendday)wereselectedforfurtheranalysis.
Figure18showstheexternaltrafficsituation,andtheinternalandexternalcrowd-gathering
situation of the park. The crowd-gathering risk of the park reached its lowest point of
the day at 8:00. Only small amounts of people gathered inside the park. At 14:00, the
crowd-gathering risk reached its highest point and the risk rank was the “high” level
(Table5). Althoughthecrowd-gatheringinsidetheparkwasnotasobviousattheother
twomoments,largecrowdsgatheredinthesurroundingareas,suchasattheShanghai
NaturalHistoryMuseum. Anothertimeatwhichthecrowd-gatheringriskreachedthe
“high”levelwasat18:00(Table5). Duetothefairweatheronthatday,alargenumberof
peoplegatheredinthepark. Thecrowdgatheredmainlyatthesouthernentranceandthe
southeastofthepark. Somesurroundingroadsalsoshowedacongestedtrafficsituation.
Table 5. The risk ranks of the Jing’an Sculpture Park at three times (8:00, 14:00, 18:00) on 31
August2019.
8:00 14:00 18:00
Crowd-gatheringRisk middle–high high high
Probability high high middle–high
Severity high high high

Sustainability 2022, 14, x FOR PEER REVIEW 21 of 26
tation of the polycentric urban development plan, ease the urban functions of the down-
town area, accelerate the construction of subsidiary centers, and disperse the living and
working population in the main center of the city. Such measures can reduce the crowd-
gathering risk in some key open public spaces; (2) Optimize the road network structure
to avoid traffic congestion and guarantee traffic flow safety adjacent to the open public
spaces; (3) Optimize the spatial layout of emergency facilities and the allocation of the
emergency rescue personnel to improve the rescue efficiency in emergencies for open
public spaces.
4.5.2. The Application Value of the Crowd-Gathering Risk Assessment in the Risk Pre-
vention for a Specific Open Public Space
The crowd-gathering risk assessment method in this paper can assess the crowd-
gathering risk in the open public spaces and provide support for macroscopic decisions.
Meanwhile, it can also provide valuable decision-making data for risk prevention and
control of the specific open public spaces in the study area. Taking the Jing’an Sculpture
Park (Figure 17) as an example, it was identified as a secondary key open public space.
During the time period in this study (from 25 August to 31 August 2019), 89% of the time
periods had high crowd-gathering risks. The quantitative risk value on weekends was
significantly higher than that on weekdays. Therefore, three representative times (8:00,
14:00, and 18:00) on 31 August 2019 (a weekend day) were selected for further analysis.
Figure 18 shows the external traffic situation, and the internal and external crowd-gather-
ing situation of the park. The crowd-gathering risk of the park reached its lowest point of
the day at 8:00. Only small amounts of people gathered inside the park. At 14:00, the
crowd-gathering risk reached its highest point and the risk rank was the “high” level (Ta-
ble 5). Although the crowd-gathering inside the park was not as obvious at the other two
moments, large crowds gathered in the surrounding areas, such as at the Shanghai Natu-
ral History Museum. Another time at which the crowd-gathering risk reached the “high”
level was at 18:00 (Table 5). Due to the fair weather on that day, a large number of people
Sustainability2022,14,6175 21of25
gathered in the park. The crowd gathered mainly at the southern entrance and the south-
east of the park. Some surrounding roads also showed a congested traffic situation.
Sustainability 2022, 14, x FOR PEER REVIEW 22 of 26
Figure 17. The location of the Jing’an Sculpture Park.
Figure17.ThelocationoftheJing’anSculpturePark.
Figure 18. The crowd-gathering condition and the external road traffic situation of the Jing’an Sculp-
Figure 18. The crowd-gathering condition and the external road traffic situation of the Jing’an
ture Park at three times (8:00, 14:00, 18:00) on 31 August 2019.
SculptureParkatthreetimes(8:00,14:00,18:00)on31August2019.
TablTeh 5r. oTuhge hristkh eraannkas loyfs tihseo Jfintgh’aenc Srcouwlpdt-ugrae tPhaerrki natg thrirseke tiinmeths e(8J:0in0,g 1’a4:n00S, c1u8:l0p0t)u orne 3P1a Arku,-it
cagnusbt e20c1o9n. cludedthat(1)itislikelytocausecrowd-gatheringinsomeinternalarea,such
astheentranceregionofthepark. Atthesametime,alargenumberofpeopleareoften
8:00 14:00 18:00
distributedoutsidethepark. Whenanemergencyoccurs,theevacuationefficiencyofthe
crowCdrowwidll-gbaethreedriuncge dandthetimecostofevacuationwillbeincreased. (2)TheJing’an
middle–high high high
SculpturePRaisrkk islocatednearseveralmajorroads.Atsometimes,theroadtrafficsituations
Probability high high middle–high
Severity high high high
Through the analysis of the crowd-gathering risk in the Jing’an Sculpture Park, it can
be concluded that (1) it is likely to cause crowd-gathering in some internal area, such as
the entrance region of the park. At the same time, a large number of people are often dis-
tributed outside the park. When an emergency occurs, the evacuation efficiency of the
crowd will be reduced and the time cost of evacuation will be increased. (2) The Jing’an
Sculpture Park is located near several major roads. At some times, the road traffic situa-
tions easily falls into a congested state. In the event of an emergency, the dense traffic flow
will block the rapidly evacuating crowd and impede the entry of rescue vehicles.
According to the crowd-gathering assessment results of this paper, the following
suggestions are put forward according to the situation of the Jing’an Sculpture Park: (1)
The risk assessment results can be used to establish the management plans for the park in
different time periods. When the crowd-gathering risk is in the states of “medium high”
and “high”, different numbers of personnel on duty can be arranged. When in a “high”
risk state, patrols can be strengthened in the park where crowds are likely to gather, and
the spatial distribution of personnel on duty can be reasonably allocated. It can be found
that crowds in Jing’an Sculpture Park tend to gather at the south and southwest entrances,
and it is suggested to strengthen the allocation of personnel on duty in these locations. (2)
In terms of the design optimization of park facilities, except for considering the beauty of

Sustainability2022,14,6175 22of25
easilyfallsintoacongestedstate. Intheeventofanemergency,thedensetrafficflowwill
blocktherapidlyevacuatingcrowdandimpedetheentryofrescuevehicles.
According to the crowd-gathering assessment results of this paper, the following
suggestionsareputforwardaccordingtothesituationoftheJing’anSculpturePark:(1)The
risk assessment results can be used to establish the management plans for the park in
differenttimeperiods. Whenthecrowd-gatheringriskisinthestatesof“mediumhigh”
and“high”,differentnumbersofpersonnelondutycanbearranged. Whenina“high”risk
state,patrolscanbestrengthenedintheparkwherecrowdsarelikelytogather,andthe
spatialdistributionofpersonnelondutycanbereasonablyallocated. Itcanbefoundthat
crowdsinJing’anSculptureParktendtogatheratthesouthandsouthwestentrances,and
itissuggestedtostrengthentheallocationofpersonnelondutyintheselocations. (2)In
termsofthedesignoptimizationofparkfacilities, exceptforconsideringthebeautyof
thegardenlandscape,attentionalsoneedstobegiventotheimpactofparkfacilitieson
crowd-gatheringrisk. Effectivemeasuresoflayoutoptimizationshouldbeundertakento
dispersethecrowdintheareaswherepeopletendtogather. Otherimprovementmeasures
canalsobetaken,suchaswideningtheinternalroadsegmentswheretherearebottleneck
pointsandremovingtheobstaclesthathinderthecrowdevacuation. (3)Accordingtothe
influenceofexternalfactors,suchasthesurroundingroadtrafficconditions,reasonable
evacuationroutesandschemesshouldbepre-arrangedwithconsiderationofthedifficulty
and efficiency of evacuation. Crowd evacuation drills should be carried out regularly
toimprovetheefficiencyofcrowdevacuationwhenemergenciesoccur. Forexample,at
18:00,thecrowdmostlygatheredatthesouthandsoutheastentranceofthepark,andthe
roadsinthenorthandeastoftheparkwerealsoinacongestedstate. Therefore, when
emergencies occur, the crowd in the park can be guided to go out from the southwest
entranceandbeevacuatedtothesouthandwestsaferegionsalongWestBeijingRoadand
SecondShimenRoad.
5. Conclusions
Thisstudyproposesanewapproachsupportedbymultisourcegeospatialbigdatato
measurethecrowd-gatheringriskinurbanopenpublicspaces.Firstly,anewcrowddensity
estimationmethodbasedonTencentuserdensity(TUD)dataisproposed. Inthismethod,
TUDdatacanbecalibratedbytheresidentialpopulationusingalinearregressionfunction.
Then, the dynamic crowd density in the urban open public spaces can be accurately
estimated. Secondly, a spatio-temporal crowd-gathering risk measurement method for
urban public spaces is presented. Key open public spaces that need intensive crowd-
gatheringpreventioncanbedeterminedbasedonreasonablecrowddensitythresholds.
For these key open public spaces, the quantified crowd-gathering risk assessment can
beconductedonthebasisofrisktheory, whichconsiderstheoccurrenceprobabilityof
crowd-gatheringevents,severity,andtheriskaversionfactor. Detailedriskrankscanbe
spatiallydescribedonthematicmaps. Theadvantagesofthisstudylieintotwoaspects:
(1)Inthisstudy,fine-scalecrowddensityinurbanopenpublicspacesinlargeareascanbe
estimatedbycalibratingthespatio-temporalbigdata(TUDdata),whichovercomesthe
shortagesoftraditionalestimationmethods. (2)Theproposedriskassessmentmethod
of crowd-gathering in urban open public spaces simultaneously considers the internal
andexternalenvironmentsoftheopenpublicspaces. Differentexternalriskfactors,such
as the traffic situation and the number of people outside the open public spaces, are
takenintoconsideration,whichmakesthecrowd-gatheringriskassessmentmorerational
andcomprehensive.
AcasestudyintheareawithintheOuter-ringRoadofShanghai,Chinawasconducted
todemonstratethefeasibilityoftheproposedmethod. ByutilizingtheproposedTUD–
populationcalibrationmethod,thecrowddensitiesatdifferenttimeswerecalculatedfor
eachopenpublicspaceinthestudyarea. Thecrowddensityinvariousopenpublicspaces
presentedsignificantdifferencesontheweekdaysandweekends. Fromthecenterareato
theurbanfringe,thecrowddensitiesofopenpublicspacesshowedatendencytodecrease.

Sustainability2022,14,6175 23of25
Keyandsecondarykeyopenpublicspacesthatneedintensivecrowd-gatheringprevention
wereidentifiedbythecrowddensitythresholds. Utilizingtheproposedcrowd-gathering
riskassessmentmethod,thespatialandtemporaldistributionofcrowdgatheringriskin
urbanopenpublicspacesinthestudyareawasdescribedonthematicmaps. Thekernel
densityanalysisshowedasimilarpolycentricspatialdistributionofcrowd-gatheringrisk
forweekdaysandweekends. Accordingtotheriskrankandspatialdistributionprovided
inthemap,governmentscandeterminethecrowdcontrolmeasurestobetakenindifferent
openpublicspaces,makereasonablearrangementsoffieldstaffs,andoptimizethesign
designtoreducethecrowd-gatheringriskandpreventtheoccurrenceofdangerousevents.
Limited by the availability of data, the proposed method in this paper has some
inadequacies. (1)ConsideringthespatialresolutionoftheTUDdata(thesizeofapixelin
thestudyareais27m×27m),thepeopleinthenearbyparcels,suchasofficebuildings,
maybecountedinthecrowddensityestimationofopenpublicspaces,whichreducesthe
accuracyoftheestimation. (2)Thispaperadoptsanartificialmethod,insteadofsimulation
methods,toscoretheplacedangerousnessfactorsofopenpublicspaces,whichmaynot
fully represent the impact of obstacles on the crowd-gathering risk. (3) Moreover, this
studyusestheofficiallyissuedreal-timepassengerflowdatatoverifytheprecisionofthe
crowddensityestimation;however,onlyasmallnumberofscenicareashavesuchofficially
issueddata. Inthefuture,thecrowddensitiesobtainedfromvideofootagerecordedby
video cameras or field surveys in open public spaces can be used to verify the crowd
densityestimation.
AuthorContributions: Conceptualization,Y.Y.andJ.Y.;methodology,Y.Y.andJ.Y.;software,Y.Y.;
datacuration,C.W.;writing—originaldraftpreparation,Y.Y.andJ.Y.;writing—reviewandediting,
J.Y.andJ.W.Allauthorshavereadandagreedtothepublishedversionofthemanuscript.
Funding:ThisresearchwasfundedbyChineseNationalNaturalScienceFoundation,grantnumber
[72074151],ShanghaiNaturalScienceFoundation,grantnumber[20ZR1441500]andChineseNational
SocialScienceFoundation,grantnumber[18ZDA105].
ConflictsofInterest:Theauthorsdeclarenoconflictofinterest.
References
1. UN.WorldUrbanizationProspects:The2014Revision-Highlights;UnitedNations:NewYork,NY,USA,2014.
2. Li,X.H.;Zhou,J.N.;Chen,F.;Zhang,Z.ClusterRiskofWalkingScenariosBasedonMacroscopicFlowModelandCrowding
Forceanalysis.Sustainability2018,10,385.[CrossRef]
3. Lee,R.S.C.;Hughes,R.L.Predictionofhumancrowdpressures.Accid.Anal.Prev.2006,38,712–722.[CrossRef]
4. Zhou,H.; Zheng,Z.; Cen,X.; Huang,Z.; Wang,P.AData-DrivenUrbanMetroManagementApproachforCrowdDensity
Control.J.Adv.Transp.2021,2021,6675605.[CrossRef]
5. Yin,J.;Bi,Y.;Zheng,X.M.;Tsaur,R.C.SafetyForecastingandEarlyWarningofHighlyAggregatedTouristCrowdsinChina.
IEEEAccess2019,7,119026–119040.[CrossRef]
6. Xu,Z.J.;Hou,L.Y.;Zhang,Y.Y.;Zhang,J.Q.PassengerFlowPredictionofScenicSpotUsingAGCN–RNNModel.Sustainability
2022,14,3295.[CrossRef]
7. Helbing,D.;Mukerji,P.Crowddisastersassystemicfailures:AnalysisoftheLoveParadedisaster.EPJDataSci.2012,1,1–40.
[CrossRef]
8. ShanghaiBundChenYiSquarecrowdedstampedeinvestigationCommittee.InvestigationReportontheCrowdedandStampedein
ChenYiSquareontheBundon31December2015;ShanghaiBundChenYiSquarecrowdedstampedeinvestigationCommittee:
Shanghai,China,2015.
9. Kurdi,H.;Alzuhair,A.;Alotaibi,D.;Alsweed,H.;Almoqayyad,N.;Albaqami,R.;Althnian,A.;Alnabhan,N.;Islam,A.B.M.A.A.
CrowdEvacuationinHajjStoningArea:PlanningthroughModelingandSimulation.Sustainability2022,14,2278.[CrossRef]
10. Wei,H.J.;Li,Z.G.;Chi,J.J.;Che,S.Q.StructuremodelsandoptimizationstrategiesofpublicopenspacesinShanghaicityproper.
J.ShanghaiJiaotongUniv.Agric.Sci.2016,34,91–98.
11. Li,J.F.;Wang,L.;Tang,S.C.;Zhang,B.;Zhang,Y.B.Risk-basedcrowdmassingearlywarningapproachforpublicplaces:Acase
studyinChina.Saf.Sci.2016,89,114–128.[CrossRef]
12. Helbing,D.;Molnar,P.Socialforcemodelforpedestriandynamics.Phys.Rev.E1995,51,4282.[CrossRef]
13. Liu,Y.Y.;Kaneda,T.Usingagent-basedsimulationforpublicspacedesignbasedontheShanghaiBundwaterfrontcrowddisaster.
AiEdam-Artif.Intell.Eng.Des.Anal.Manuf.2020,34,176–190.[CrossRef]

Sustainability2022,14,6175 24of25
14. Hu,C.;Guo,J.T.;Li,Q.;Chen,J.Methodforevaluatingcrowdriskandidentifyingcriticalnodesinopenpublicplaces.ChinaSaf.
Sci.J.2015,25,164–169.[CrossRef]
15. Still,K.;Papalexi,M.;Fan,Y.;Bamford,D.Placecrowdsafety,crowdscience?Casestudiesandapplication.J.PlaceManag.Dev.
2020,13,385–407.[CrossRef]
16. Liu,X.F.;Lin,T.;Zheng,Q.H.;Chen,Y.K.;Jia,Y.Q.Quantitativeriskassessmentofcrowdsafetyinurbanpublicspaceinstreet
form.ChinaSaf.Sci.J.2016,26,134–139.[CrossRef]
17. Zhang,X.;Yu,Q.;Wang,Y.FuzzyEvaluationofCrowdSafetyBasedonPedestrians’NumberandDistributionEntropy.Entropy
2020,22,832.[CrossRef]
18. Zhang,M.H.;Yao,Y.;Xie,K.F.PredictionandDiversionMechanismsforCrowdManagementBasedonRiskRating.Engineering
2017,9,377–387.[CrossRef]
19. Lee,R.S.;Hughes,R.L.ExploringTramplingandCrushinginaCrowd.J.Transp.Eng.2005,131,575–582.[CrossRef]
20. Federico,B.;Susannah,M.H.;Tobias,P.QuantifyingcrowdsizewithmobilephoneandTwitterdata. R.Soc. OpenSci. 2015,
2,150162.
21. Wirz,M.;Franke,T.;Roggen,D.;Mitleton-Kelly,E.;Lukowicz,P.;Tröster,G.Probingcrowddensitythroughsmartphonesin
city-scalemassgatherings.EPJDataSci.2013,2,1–24.[CrossRef]
22. Zhang, J.J.; Shi, Z.G.; Li, J.C. Current researches and future perspectives of crowd counting and crowd density estimation
technology.Comput.Eng.Sci.2018,40,282–291.
23. Hara,H.;Fujita,Y.;Tsuda,K.PopulationestimationbyrandomforestanalysisusingSocialSensors.ProcediaComput.Sci.2020,
176,1893–1902.[CrossRef]
24. Liu,S.;Lai,S.Q.;Liu,C.;Jiang,L.Whatinfluencedthevitalityofthewaterfrontopenspace?AcasestudyofHuangpuRiverin
Shanghai,China.Cities2021,114,103197.
25. Yao,Y.;Liu,X.P.;Li,X.;Zhang,J.B.;Liang,Z.T.;Mai,K.;Zhang,Y.T.Mappingfine-scalepopulationdistributionsatthebuilding
levelbyintegratingmultisourcegeospatialbigdata.Int.J.Geogr.Inf.Sci.2017,31,1220–1244.[CrossRef]
26. Zhang,X.D.;Yu,J.;Chen,Y.;Wen,J.H.;Chen,J.Y.;Yin,Z.E.Supply-demandanalysisofurbanemergencysheltersbasedon
spatiotemporalpopulationestimation.Int.J.DisasterRiskSci.2020,11,519–537.[CrossRef]
27. Wu,Z.Y.;Xu,H.W.;Hu,Z.M.Fine-ScalePopulationSpatializationBasedonTencentLocationBigData:ACaseStudyofMoling
Subdistrict,JiangningDistrict,Nanjing.Geogr.Geo-Inf.Sci.2019,35,61–65.
28. Tao,Z.Y.;Quan,L.Q.;Wei,T.;Ke,M.;Yao,Y.;Yong,C.Y.Functionalurbanlanduserecognitionintegratingmulti-sourcegeospatial
dataandcross-correlations.Comput.Environ.UrbanSyst.2018,78,101374.
29. Chen,Y.Y.;Liu,X.P.;Gao,W.X.;Wang,R.Y.;Li,Y.;Tu,W.Emergingsocialmediadataonmeasuringurbanparkuse.UrbanFor.
UrbanGreen.2018,31,130–141.[CrossRef]
30. Jiang,J.Y.;Su,C.;Hu,J.C.;Zhang,J.H.InquiryintotheActivityTimeandJob-residenceLocationofUrbanParkVisitorsataBlock
ScalewithaComparisonofSpatialandTemporalDifference.J.Environ.Inf.Sci.2020,2019,25–36.[CrossRef]
31. Zhang,Z.F.;Liu,L.;Cheng,S.S.MeasurementofPotentialVictimsofBurglaryattheMesoscale:ComparisonofCensus,Phone
Users,andSocialMediaData.ISPRSInt.J.Geo-Inf.2021,10,280.[CrossRef]
32. Duan,Y.M.;Liu,Y.;Liu,X.H.;He,D.MeasuringpolycentricurbanstructureusingEasygobigdata:AcasestudyofChongqing
metropolitanarea.Prog.Geogr.2019,38,1957–1967.[CrossRef]
33. Liu,X.P.;He,J.L.;Yao,Y.;Zhang,J.B.;Liang,H.L.;Wang,H.;Hong,Y.Classifyingurbanlandusebyintegratingremotesensing
andsocialmediadata.Int.J.Geogr.Inf.Sci.2017,31,1675–1696.[CrossRef]
34. He,J.;Li,X.;Liu,P.;Wu,X.;Zhang,J.;Zhang,D.;Liu,X.;Yao,Y.AccurateEstimationoftheProportionofMixedLandUseatthe
Street-BlockLevelbyIntegratingHighSpatialResolutionImagesandGeospatialBigData.IEEETrans.Geosci.RemoteSens.2021,
59,6357–6370.[CrossRef]
35. Gao,F.;Huang,G.P.;Li,S.Y.;Huang,Z.W.;Chai,L.IntegratingtheEigendecompositionApproachandk-MeansClusteringfor
InferringBuildingFunctionswithLocation-BasedSocialMediaData.ISPRSInt.J.Geo-Inf.2021,10,834.[CrossRef]
36. Chen,P.;Chen,J.G.;Hu,X.F.AnalysisandThoughtsonDisasterMechanismofHugeCrowdsStampedeIncidents.J.UESTCSoc.
Sci.Ed.2016,18,25–29.[CrossRef]
37. Baud-Bovy, M.; Lawson, F. Tourism and Recreation: Handbook of Planning and Design; Butterworth-Heinemann Ltd.: Oxford,
UK,1998.
38. Aven,T.Riskassessmentandriskmanagement:Reviewofrecentadvancesontheirfoundation.Eur.J.Oper.Res.2016,253,1–13.
[CrossRef]
39. Li,J.F.;Zhang,B.;Tang,S.C.;Tong,R.P.Arisk-basedapproachanditsapplicationonland-useplanningincrowdmassingpublic
places.GeoriskAssess.Manag.RiskEng.Syst.Geohazards2014,8,92–105.[CrossRef]
40. Sun, Y.; Fang, D.P.; Wang, S.Q.; Dai, M.D.; Lv, X.Q.SafetyRiskIdentificationandAssessmentforBeijingOlympicVenues
Construction.J.Manag.Eng.2008,24,40–47.[CrossRef]
41. Ye,R.K.;Chen,J.W.;Ni,W.M.;You,L.J.Riskassessmentofpublicsafetyinurbancrowdgatheringareas. Urban. Probl. 2020,
97–103.[CrossRef]
42. Zuo,L.Y.StudyonQuantitativeAssessmentofCrowdRiskandSpaceOptimizationStrategyinUrbanPublicSpace—ACase
StudyofChongqingZoo.Master’sThesis,ChongqingUniversity,Chongqing,China,2019.
43. Plattner,T.Anintegrativemodelofnaturalhazardriskevaluation.Manag.Inf.Syst.2004,9,649–658.

Sustainability2022,14,6175 25of25
44. ShanghaiLocalRecordsOffice.ShanghaiYearbook2020.Availableonline:http://www.shtong.gov.cn/dfz_web/DFZ/Info?
idnode=262774&tableName=userobject1a&id=450560(accessedon12April2022).
45. Cai,M.; Lan,Z.Q.; Zhang,Z.W.; Wang,H.B.Evaluationofroadtrafficnoiseexposurebasedonhigh-resolutionpopulation
distributionandgrid-levelnoisedata.Build.Environ.2019,147,211–220.[CrossRef]
46. Rao,Y.X.;Li,X.AccurateExtractionofSpatialDistributionofPopulationFlowBasedonPopulationThermalMapandLandUse
Classification.Geomat.Spat.Inf.Technol.2019,42,36–39.
47. Fang,J.;Wang,D.;Xie,D.C.;Wang,C.;Wang,H.Y.;Wu,M.;Ye,X.Y.;Duan,Z.Y.Researchondynamicchangeandearlywarning
oflargetouristflowbasedonmobilesignaldataanalysis:AcasestudyofGucunParkSakuraFestivalinShanghai.CityPlan.Rev.
2016,40,43–51.
48. Saaty,T.L.;Vargas,L.G.Prediction,ProjectionandForecasting:ApplicationsoftheAnalyticHierarchyProcessinEconomics,Finance,
Politics,GamesandSports;Springer:Dordrecht,TheNetherlands,1991.
49. Yu,J.;Chen,Y.;Wu,J.P.;Khan,S.Cellularautomata-basedspatialmulti-criterialandsuitabilitysimulationforirrigatedagriculture.
Int.J.Geogr.Inf.Sci.2011,25,131–148.[CrossRef]