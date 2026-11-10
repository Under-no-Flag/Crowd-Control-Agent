| Dense | Crowd      |     | Dynamics |       | and    | Pedestrian |     | Trajectories: |     |     |
| ----- | ---------- | --- | -------- | ----- | ------ | ---------- | --- | ------------- | --- | --- |
| A     | Multiscale |     | Field    | Study | at the | Fête       |     | des Lumières  |     | in  |
Lyon
|             | Dufour1,*, |            | Dang2, |           | Cordes3,5,  |         | Korbmacher4, |            |         |     |
| ----------- | ---------- | ---------- | ------ | --------- | ----------- | ------- | ------------ | ---------- | ------- | --- |
| Oscar       |            | Huu-Tu     |        | Jakob     |             | Raphael |              |            | Mohcine |     |
| Chraibi3,*, |            | Gaudou2,*, |        |           | Nicolas1,*, |         |              | Tordeux4,* |         |     |
|             | Benoit     |            |        | Alexandre |             | and     | Antoine      |            |         |     |
1UniversiteClaudeBernardLyon1,CNRS,InstitutLumie`reMatie`re,UMR5306,F-69100,Villeurbanne,France
4202 tcO 2  ]hp-cos.scisyhp[  1v88250.0142:viXra 2UMR5505IRIT,Universite´
ToulouseCapitole,Toulouse,France
3InstituteofAdvancedSimulation,ForschungszentrumJu¨lichGmbH,Ju¨lich,Germany
4Fakulta¨tfu¨rMaschinenbauundSicherheitstechnik,BergischeUniversita¨tWuppertal,Wuppertal,Germany
5Institutfu¨rTheoretischePhysik,Universita¨tzuKo¨ln,Ko¨ln,Germany
*Correspondingauthors: OscarDufour(oscar.dufour@univ-lyon1.fr),MohcineChraibi(m.chraibi@fz-juelich.de),
BenoitGaudou(benoit.gaudou@ut-capitole.fr),AlexandreNicolas(alexandre.nicolas@cnrs.fr),AntoineTordeux
(tordeux@uni-wuppertal.de)
ABSTRACT
Thedynamicsofdensecrowdshavereceivedconsiderableattentionfromresearchersseekingfundamentalunderstanding
oraimingtodevelopdata-drivenalgorithmstopredictpedestriantrajectories. However, currentresearchmainlyrelieson
datacollectedincontrolledsettings. Wepresentoneofthefirstcomprehensivefielddatasetsdescribingdensepedestrian
dynamicsatdifferentscales,fromcontextualizedmacroscopiccrowdflowsoverhundredsofmeterstomicroscopictrajectories
(around7000individualtrajectories). Inaddition,asampleofGPStraces,somestatisticsofcontactsandpushes,andalistof
non-standardcrowdphenomenaobservedinthevideorecordingsareprovided. Datawerecollectedduringthe2022Festival
ofLightsinLyon,France,aspartoftheFrench-GermanMADRASproject,andcoverdensitiesupto4pedestrianspersquare
meter. Wesuggestusingthisextensivedataset,acquiredincomplexreal-worldsettings,tobenchmarkmodelsofpedestrian
dynamics.
Contents
| 1   | Background&Summary |     |     |     |     |     |     |     |     | 2   |
| --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2   | Methods            |     |     |     |     |     |     |     |     | 3   |
| 3   | DataRecords        |     |     |     |     |     |     |     |     | 7   |
3.1 Compositionandsizeofthecrowd;macroscopicflowsdirections . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 7
3.2 GlobalviewoftheflowpatternsonPlacedesTerreaux . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 8
3.3 Complexflowinaregionofhighdensitynearthecenterofthesquare. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 10
3.4 Unidirectionalandbidirectionalflowatdiversedensitiesalongthenorthernbuilding . . . . . . . . . . . . . . . . . . . . . . . 11
3.5 Identificationofsingularqualitativephenomena . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
Non-standardgeometryofthepremises•Diversityofgoalsandspeedpreferences•Markeddensityheterogeneities•Heterogeneityofthe
crowdcomposition
| 4          | TechnicalValidation |     |     |     |     |     |     |     |     | 20  |
| ---------- | ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5          | UsageNotes          |     |     |     |     |     |     |     |     | 22  |
| 6          | Codeavailability    |     |     |     |     |     |     |     |     | 22  |
| References |                     |     |     |     |     |     |     |     |     | 22  |

1 Background & Summary
Largegatheringsraisechallengesregardingpublicsafetyandflowmanagement;thesechallengestendtobeallthemoreacute
asthecrowdislargeanddense. Religiousfestivals,musicconcerts,andsignificantoutdooreventsarethereforeofparticular
concern,witharecordofpoorcrowdmanagementand,intheworstcases,deadlycrowdcrushes1–4. Beyondtherulesofthumb
thathavebeenrefinedovertheyears,adeeperfundamentalunderstandingofthedynamicsofdensecrowdswillbeinstrumental
formoreefficienteventplanningandcrowdmanagement. Here,acrowdwillbedescribedasdenseifitsdensityexceedsthe
arbitrarythresholdof1.5or2ped/m2,thusfallinginFruin’sLevelofServiceF5;criticalconditionswithextremedensities
(above8ped/m2),whichmustbeavoidedinpractice,areleftoutofourscope.
Thepresenttheoreticalgraspofdensecrowddynamicsmainlystemsfromcontrolledexperiments6,conductedinidealized
settings.Thisprotocolenablesresearcherstofinelycontrolvariablesandsettingstoobserveawholegamutofnone-too-common
scenarios,suchasemergencyevacuations7orhigh-densityflowsandcrossings. TheResearchCenterofJülich,inparticular,
hascollectednumerouspedestriantrajectoriesinawidearrayofsuchexperiments8,9. Letusalsomention,amongothers,the
datasetscollectedbythegroupsofHaghani10andZuriguel11toexplorecrowddynamicsduringemergencyevacuationdrills,
Murakamietal.12 toprobetheemergenceofunidirectionalandbidirectionalpedestrianflows. Anopen-accessdataarchivecan
befoundhere13. However,thecontrolledconditionsmaysubstantiallydifferfromreality,andtheparticipantsareawareoftheir
involvementintheresearch. Anotherdrawbackofcontrolledexperimentsisthattheydonotaffordacomprehensivepictureof
thecrowd;thebroadercontextinwhichthedynamicsoccurismissing.
Thethirstforfielddatatotraindata-basedmethods,suchasmachinelearningalgorithms,remainsunquenchedfordense
crowds: fieldstudiestypicallyinvolvesituationsoflowdensity. Forinstance,thewidelyusedETH14 andUCY15 datasets,
whichoriginatefromsurveillancevideos,capturepedestrianscenesatdensity0.1−0.5ped/m2,withmanyavoidancesituations.
In this regime, the pedestrian dynamics are believed to be governed by different mechanics than at higher density5,16,17.
Empiricaldatasetsoftenencompassaheterogeneousmixofroadusers,asintheStanfordDroneDataset(SDD)18,including
pedestrians,cyclists,skateboarders,cars,andbuses. Whilethesedatasetscapturesmallscenes,theGrandCentralStation
Dataset(GS)19,collectedinNewYork,coversavastarea. Althoughonescenecancontainhundredsofpedestrians,theaverage
densityisbelow0.2ped/m2duetotheregion’ssize. TheEdinburghInformaticsForumDataset(EIF)20providestrajectories
of92000peopleinauniversityplaygroundfromanoverheadcamera,withminuteaveragedensities(mostofthetimejust
afewpedestriansatatime). Alsoworthmentioningaremass-gatheringstudiesrelyingonasparsesampleofsmartphone
signals21. AlsoworthmentioningistheTechnicalUniversityofEindhovenandthegroupofToschiandCorbetta,whichhas
beencollectingextensivedatasetsofpedestriantrajectoriesintheEindhoventrainstationandontheuniversitycampusinthe
lastdecade22,23. Severalreviewsonexistingfieldstudiesofpedestriantrajectorieshaverecentlyappeared24–26.
Thepresentcontributionaimstomakeupforthelackoffielddataondensecrowdsbyprovidingacomprehensivepicture
ofpedestrianflowsatalargegatheringaroundahotspotofamajorculturalandentertainmentevent, the2022editionof
theFestivalofLights,whichtookplaceinLyon,France. Forthispurpose,wecollectedvariousdatarelevanttopedestrian
dynamicsandcrowdmanagement. Thesedatacoveranextensiverangeoflengthscales,byallstandardsinthefield,fromthe
globalflowpictureandcontextualelementsdowntoindividualpedestriantrajectoriesandsomestatisticsonphysicalcontacts.
Inthefollowing,anemphasisshallbeplacedonallobservationsthatdepartfromwhatistypicallyprescribedorobservedin
controlledexperiments,thusfurtherhighlightingtheaddedvalueofactualfielddata.
Lyon’syearlyFestivalofLightsisafour-eveningevent(fromDecember7to11in2022,mostlyfrom7pmto11pm)
whereinthecityislitupremarkably. OriginallyareligioustributetotheVirginMary,ithasbecomeamassiveinternational
festivalrenownedforitsinnovativelightshowsandartisticprojectionsonhistoricbuildings. Theeventattractsmillionsof
localandinternationalvisitors(morethan2millionofficiallyin202227). KeyattractionsincludePlacedesTerreauxandPlace
Saint-Jean,reportedlyattendedby150000and80000spectatorseverynight,respectively,in202227. Quiteinterestingly,for
ourpurposes,managingtheassociatedcrowdflowsisoneofthemostpricklyissuesfortheeventorganizers28. Theyaim
toensuresmoothflowsandreasonabledelaysforapleasantexperience. Still,aboveall,towardoffcrowdaccidents,after
adifficultsituationwitnessedinthe2000s1andthetragediesthathaveoccurredinmassiveentertainmenteventsaroundthe
world,e.g. attheLoveParadeinDuisburg,Germany,in20102 orduringHalloweenonthestreetsSeoul,Korea,in202229.
Thisisachievedbyregulatingflowsatdifferentscales: macroscopically,bysuggestingroutesthroughthecitytovisitthe
multiplelightinstallations,forinstance,startingatPlaceBellecour,movingtoPlacedesTerreaux,andthenexploringVieux
Lyon,especiallynearSaint-Jean’sCathedral;mesoscopically,byinstallingbarriersandsafetyagents,particularlynearPlace
desTerreauxandimposingunidirectionalflowsinmanystreetstoeasecongestionmicroscopicallybycontinuouslymonitoring
theeventwithCCTV.Ourmethodologyexploresthesethreescalesforcrowdflows,focusingonthemicroscopiconeatthe
centrallocationofPlacedesTerreaux. Thecrowd’smovementwasnotablymonitoredwithstrategicallyplacedcameras(Fig.
2)installedbyusorbythecityofLyon.
1Privatecommunicationwiththeorganizersoftheevent.
2/25

2 Methods
Thedatasets30–34 referencedinthisstudyinrelationwithdensepedestriandynamicsduringthe2022FestivalofLightsin
Lyon,France,arepubliclyavailableandcanbeaccessedviaZenodo30–34. Thedatasetsincludemacroscopiccrowdflows,
microscopicindividualtrajectories,GPStraces,andstatisticsoncrowdinteractions,providingavaluableresourceforfurther
researchinpedestriandynamics.
Generalorganizationofthedatacollectioncampaign
Approximatelytenstaffmembersplannedandcarriedoutthedatacollectioncampaign. Theaimwastocaptureacomplete
pictureofpedestrianmotionduringtheFestivalofLights. Forthatpurpose,wecombinedvariousmethodstargetingdifferent
scales. Macroscopically,weinspectedthebroadpatternsofmacroscopiccrowdflowsonthegroundaroundPlacedesTerreaux
andrecordedthescenewithabroadoverview. Wesurveyedpassers-byclosetotheentranceofthesquare,askingthemthe
followingquestions:
• ‘Howmanypeoplewerewithyou?’
• ‘Howmanychildrenwerewithyou?’
• ‘WhatwasthelastscreeningyouattendedbeforetheoneatPlacedesTerreaux?’
• ‘Whatscreeningdoyouplantoattendnext? (Youcananswerthatyoudon’tknow)’
Westrovetolimittheselectionbiasonthethe79respondentsbymakingnodistinctionaboutgeneralorphysicalappearance
andbyensuringthatweinterviewedasamplefromaroundthesquareandnotlimitedtoasinglestreet.
Mesoscopically,werecruitedparticipantswillingtosharetheirGPSdataandrecordhowoftentheybumpedintoother
people.
Microscopically,weinstalledseveralcamerasfilmingspecificzonesfromthetop(withallrequiredauthorizationstoensure
privacypreservation). Below,wemakeadistinctionbetweenTopViewcameras(labelled1,2,3,5,6,7,8)andLargeView
cameras(labelled4). AnoverviewofthedatacollectedinthisstudyispresentedinFig.1.
Figure1. Scalesprobedinthisstudyandsynthesisofthedatacollectedateachscale.
GPSdataofrecruitedparticipantsandcollisioncounts
Agroupof24undergraduateanddoctoralstudentsfromInstitutLumièreMatièreinLyonwereinvitedtoparticipateinthe
fieldstudy. Moreprecisely,theywereaskedtofollowageneralroute(fromthequeueattheentrancetothesquare,onRue
duPrésidentEdouardHerriottotheexitonRueLanterne,followingtheflowofthecrowd),behaveasastandardspectator.
Meanwhile,theirGPSpositionswererecordedontheirsmartphonesusingtheGeoTrackerapplication. Althoughtheaccuracy
ofthemeasurementsvariedfromphonetophone,thetrajectoriesobtainedweregenerallyreliable,withamarginoferrorof
around10metersonabsolutepositions. Besides,eachparticipantusedastopwatchontheirsmartphonetorecordeachtime
theycollidedwithanotherpedestrian. UponsynchronizationwiththeGPSdata,thismethodallowedustopreciselydetermine
thetimeandlocationofthecollisions. Eachparticipantwastaughtwhattoconsideracollision,whichwasdemonstratedby
jostlingthemhard. Therefore,minorrubbingoftheclothingwasnotrecorded. Ofthe24studentsinvolvedinthatexperiment,
16wereabletoprovideuswithadetailedlistofphysicalcontacts,amongwhicheightcouldbecoupledtoGPSdata(Dataset31).
Oureffortstoinvolveon-sitespectatorsinthecampaignprovedfruitless;nonemanagedtosendusGPSdata.
VideoprocessingandpedestriantrackingfortheTopView cameras
Toobtainafinerviewofpedestriantrajectories,wedeployedlightweightcamerasSJCAMA10instrategiclocationsaround
PlacedesTerreaux. Thesecamerasfilmedthescenefromazenithperspective. Thesecameraswereselectedfortheirnight
3/25

Figure2. ThethickcrowdgatheredinandaroundPlacedesTerreauxattheendofalightshowonDecember12,2022,at9:41
PM.Thefieldsofviewofthecamerasarehighlightedinblue;thepinkroundedsquaredelimitstheareawherepedestrianswere
exhaustively tracked in the large-view datasets32 (https://www.youtube.com/watch?v=jIC3dNOZsk0). Inset:
Zoomontwoexitstreetswherewemonitoredtheoutflow.
4/25

visioncapabilitiesandlongbatterylife;threeofthem,labeled1,2,and3inFig.3,wereplacedonthenorthsideofPlace
desTerreaux,protrudingfromthewindowsofanapartmentAirbnbandarestaurantonthesecondfloor. Theycapturedthe
bidirectionalmovementofpedestriansbelow. Anothercamera,numbered8,wasmountedatopanexistingpostinthesquare’s
South-Eastcornertomonitorincomingflows;however,itsnighttimefootagewasunusableduetolightingproblems. Two
additionalcameras,numbered5and6,wereplacedonRueConstantine,oneofthemainexitsafterthelightshow,hangingfrom
thebalconiesofanAirbnbapartmenttofilmthepedestrianegressfromabove. Afinalcameranumbered7wastemporarily
heldattheendofastickintheSouth-Westcornertoprovideacloserviewofthepedestrianoutflow. Overall,theportable
SJCAMA10camerasrecordednearly200GBofvideoat30framespersecond.
Fromthecollectedfootage, pedestriantrajectorieswereextractedfrom10excerpts(seeTable3andDataset34), using
thePeTracksoftware35,36. Thissoftwareiscommonlyusedtoautomaticallydetectandtrackpedestrianheadsincontrolled
experimental settings. The process notably involves calibrating the cameras to match pixel coordinates with real-world
coordinates,whichissplitintotwodistinctphases: internalandexternalcalibration. Internalcalibrationcorrectsthespecific
opticaldistortionsofeachcameralensbydeterminingtheoptimumparameterstotransformareferencepattern(suchasa
checkerboard)intoitsrecordedimage. Then,externalcalibrationyieldstheconversionbetweenreal-worldcoordinatesand
pixelcoordinatesusingthreesuccessiveoperations: arotationandatranslationofthereferenceframe,followedbyaprojection
tomovefromthecameraframetothescreenframe. Theparametersoftheseoperationsminimizethedifferencesbetweenthe
knownreal-worldcoordinatesofobjects(here,staffmembers)positionedatpredefinedpositions(here,atregularlyspaced
positionsonavirtual‘grid’)andtheassociatedpixelcoordinates. Suchcalibrationisonlyanapproximationiftherecorded
pedestriansareofunequalheights,especiallywithoutastereoscopiccameratoreconstructthesceneinthreedimensions. Still,
theinaccuracyisevenlowerasthecameraispositionedhigherandfilmsfromazenithalviewpoint. Here, weexpectthe
maximumuncertaintyduetounequalheightstobeoforder37δh·D,whereH≈12misthealtitudeofthecameraconcerning
H
theheads,D≈5−10misthemaximalhorizontalstretchbetweenthecameraaxisandpeopleontheperipheryofthescene,
andδh≲20cmistheheightdifferencebetweenfilmedpeopleandthestaffmemberwhoservedasreferenceforthecalibration;
hencebelow15cminmostcasesfordeployedSJCAMA10cameras. Theuncertaintyindetectingthecentralpointonthe
head(≲5cm)andtheerrorshouldbeaddedtothisbecausenotallpeoplestandperfectlyupright. Furthermore,occlusion
phenomenaduetotheperspectivecanincreasethemeasurementuncertaintyforsmallpedestrians.
Afterthecalibrationstep,thePeTracksoftwaresemi-automaticallydetectsandtrackspedestriansonthevideos. Compared
tocontrolledexperimentalconditions,somedifficultiesarose. Inourcase,thistaskwasmainlycomplicatedbythelighting
conditions. Thus,pedestrianheadswerefirstdetectedmanuallyandthentrackedfromframetoframeusingtheextended
pyramidaliterativeLucasKanadefeaturetrackerintegratedintoPeTrack. Althoughthismethodissurprisinglyrobust,manual
correctionswereoftenrequired,mainlywhentheilluminationsuddenlychangedfromdarktobrightareas.
VideoprocessingandpedestriantrackingfortheLargeView camera
InadditiontothepreviouslymentionedTopViewcameras,wehavegatheredextensivelarge-viewvideofootagefromcameras
that offer a bird’s-eye view of the entire square. Two of these cameras are located at Place Saint-Jean. Another camera
(numbered4inFig.3)capturesPlacedesTerreauxfromtheCityHalltower,approximately70metersabovegroundlevel.
Althoughallrecordingsareaccessible,onlythevideosfromPlacedesTerreauxhavebeenthoroughlyanalyzedanddiscussed
here.
Theexpansiveviewprovidedbythecamera,numbered4,alongwithvariationsinlighting,precludesautomatedtracking
usingPeTrack,infavorofalargelymanualapproach. Internalcalibrationwasdeemedunnecessarybecausethecameralens
exhibitedminimalopticaldistortion: straightlinesinrealityappearasstraightlinesonthevideo. Completeexternalcalibration
wasperformedbypositioningastaffmemberatpredefinedevenlyspacedpointsinthesquare32andapplyingthegeometric
transformationsoutlinedinSect.2. Theresultingprecisionforabsolutepositions,assessedusingindependentlycollected
positions(eitherofthesamestaffmemberorothers),rangedfrom10cmtoapproximately2metersatthefarthestendofthe
squareandover80metersfromthecamerahorizontally. Giventhatthisinaccuracyisprimarilygeometric,itisexpectedthat
thepositionsrelativebetweenpedestriansandtheirneighboursaresignificantlymoreprecise.
Initially,wemanuallyidentifiedthepositionsofallindividualsthroughoutthesquareataspecifictimepoint,occasionally
reviewingvideoframestolocatepedestrianstemporarilyobscuredfromview. Thiswasdoneafterashowcycle,aspeople
begantoexit,onThursday8December2022. Subsequently,wetrackedarandomsampleofapproximately270individualsover
severalseconds,witharound100ofthembeingtrackedforadurationof20seconds(Dataset32,file"LargeView_tracers.txt").
Finally,wefocusonaparticularareaofinterest,whereopposingflowsofpeoplewhodonotnecessarilyfollowtrafficdirections
meet. The area has a square shape (before the correction of the geometric distortion) and is located near the fountain, a
crucialconvergencepointofhighdensity. UsinghomemadePython-basedsoftware, wemanuallytrackedthetrajectories
of all observable people in this area over around 30 seconds, at a rate of typically two frames per second. Trajectories
wereupsampledto10HzbylinearinterpolationandexportedintoCSVfiles(dataset32,files"LargeView_zoom_A.txt"and
5/25

"LargeView_zoom_O.txt").
Itshouldbenotedthat,comparedtotheTopViewvideos,theseones(addressingamorecomplexflowscenario)areoflower
resolutionandquality. Combinedwiththevaryingillumination,thishinderedthedetectionofsomeindividuals,especially
childrenandshorterpeople,inspecificframes. Thedatasetsmaythusexhibitimperfections,suchassomeindividualsescaping
detectionandoccasionalswapsbetweentrajectories. However,oursubsequenttestshaveshownthattheyareaccuratetoavery
largedegreeandnearlycomprehensive(seeTechnicalvalidation).
Conversionintoglobalcoordinates
AlltrajectoriesweremappedtoglobalcoordinatesusingtheRGF-93Lambert-93coordinatereferencesystem(EPSG:2154)for
preciseglobalpositioning. Thistransformationinvolvedadjustingthepositionsofseverallandmarksvisibleinthevideosand
satelliteimagery. Thegeometricshapesandlocationsofallobstaclesinthesquare,includingthefountain,temporarycrowd
barrierssurroundingit,bollards,andBurencolumns,weredeterminedviadirectmeasurements,togetherwithsatelliteimagery
andphotographstakenon-site;theyareprovidedasanexternaldataset30.
Quantitativeindicators
Variousrelevantstaticanddynamicindicatorscanbecomputedusingthedetailedpedestriantrajectories.
Flowrate. TheoutflowrateduringanegressfromPlacedesTerreauxwasmeasuredbydrawingvirtualcross-sectionlines
atthetwomainexits,asshowninFig.2. Peoplecrossingtheselineswerecountedmanuallybywatchingtherecordedvideos.
Density field. To be useful, the extracted microscopic trajectories often need to be smoothed into continuous fields.
Specifically,thelocaldensityfield38,denotedasρ(r,t),isderivedbycomputingtheconvolutionofthemicroscopicparticle
densityρ (r,t)= 1∑ δ(r−r (t))—whereδ(·)istheDiracdeltafunctionandAisthesurfacearea—withaGaussian
| µ   | A j j |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- |
(cid:16) (cid:17)
kernelφ (r)∝exp − r2 whoseintegralisnormalizedto1,forachosenhalf-widthξ,viz.:
| ξ   | 2ξ2 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
(cid:90)
|         | (r−r′)φ | (r′)d2r′ |     |     |     |     |
| ------- | ------- | -------- | --- | --- | --- | --- |
| ρ(r,t)= | ρ µ ξ   |          |     |     |     | (1) |
A
Forfurthersmoothing,thetimedependencecanalsobecoarse-grainedbyaveragingthefieldoverashorttimewindow∆t:
t+∆ t
1 (cid:90) 2
| ρ¯(r,t)= | ρ(r,t′)dt′ |     |     |     |     | (2) |
| -------- | ---------- | --- | --- | --- | --- | --- |
∆t
t−∆t
2
|     |     |     |     | (cid:104) | (cid:105) |     |
| --- | --- | --- | --- | --------- | --------- | --- |
Velocityfield. Similarly,themicroscopicvelocitiesv (t)= 1 · r˜ (t+δt)−r˜ (t) ,estimatedfromthevectordifference
|     |     |     | j   | δt j | j   |     |
| --- | --- | --- | --- | ---- | --- | --- |
betweentwopositionsofpedestrian joverasmalltimeintervalδt (withδt=0.5or1secondinthiscontext),canbecoarse-
grained. Thetrajectoriesareinitiallysmoothedusingasecond-orderButterworthlow-passfilter. Trajectoriesthataretooshort
foreffectivefilteringremainunfiltered. Nearthestart(t s )andend(t e )ofeachtrajectory,linearinterpolationisappliedbetween
therawtrajectoryrandthefilteredtrajectoryr˜ toaddresstheButterworthfilter’slimitationswhenpastorfuturedatapoints
(cid:110) (cid:111)
are absent. This interpolation is expressed as2 r˜ (t)←α(t)r (t)+[1−α(t)]r˜ (t), where α(t)=max e−(t−ts), e−(te−t) .
|     |     |     | j   | j   | j   |     |
| --- | --- | --- | --- | --- | --- | --- |
Subsequently,thetrajectoriesaretransformedintoavelocityfieldthroughGaussianconvolution:
|         | ∑ v (t)φ (r−r˜ | (t)) |     |     |     |     |
| ------- | -------------- | ---- | --- | --- | --- | --- |
|         | j j ξ          | j    |     |     |     |     |
| v(r,t)= |                |      |     |     |     | (3) |
|         | ∑ φ (r−r˜ (t)) |      |     |     |     |     |
|         | j ξ j          |      |     |     |     |     |
Theresultingfieldexhibitsabruptvariationsduetomanyindividualsdeviatingfrom,orwalkingcounterto,theprimarylocal
flow direction. Like the density field, the velocity field can be averaged over a finite time interval ∆t to smooth out these
variations:
t
|          | 1 (cid:90) t+∆ |     |     |     |     |     |
| -------- | -------------- | --- | --- | --- | --- | --- |
| v¯(r,t)= | 2 v(r,t′)dt′   |     |     |     |     | (4) |
|          | ∆t t−∆t        |     |     |     |     |     |
2
Thecoarse-grainedpicturegivenbythesmoothvelocityfieldmaskspossiblecounterflowsandfluctuations,whosepresence
canbeascertainedbycomputingavariancefield:
|            | (cid:82) t + ∆ t | (cid:13)        |               | (cid:13) 2   |     |     |
| ---------- | ---------------- | --------------- | ------------- | ------------ | --- | --- |
|            | 2 ∑ φ (r−r       | (t′)) (cid:13)v | (t′)−v¯(r,t′) | (cid:13) dt′ |     |     |
|            | ∆ t j ξ          | j j             |               |              |     |     |
| Var (r,t)= | t − 2            |                 |               |              |     | (5) |
v
|     | (cid:82) t + ∆ | t   |     |     |     |     |
| --- | -------------- | --- | --- | --- | --- | --- |
2 ∑ φ (r−r (t′))dt′
t − ∆ t j ξ j
2
2Atthestart(t=ts)andend(t=te)ofthetrajectory,αiscloseto1,givingmoreweighttotheoriginaldata.Thishelpspreservethetrajectory’sendpoints.
Inthemiddle,αdecreases,givingmoreweighttothesmootheddata.Thebeginningandendoftherawtrajectoriesarethuspreserved,reducingartifactsfrom
filtering.
6/25

Trajectoriesofcounter-walkingpedestrians jsignificantlydeviatefromthecontinuousflow,thusexhibitingalargevariance
j
relativetothevelocityfield,denotedasVar . Moreprecisely,thevarianceiscomputedbyaveragingthesquareddifference
v
betweenpedestrian j’svelocityv (t)andthecoarse-grainedvelocityv¯(r (t),t)atthatposition,overtheentiredurationof
j j
pedestrian j’strajectory,i.e. Var v j =⟨ (cid:13) (cid:13)v j (t)−v¯(r j (t),t) (cid:13) (cid:13) 2 ⟩.
(cid:13) (cid:13)
Fundamentaldiagram. Thefundamentaldiagramisobtainedbyrelatingtheinstantaneouspedestrianspeeds(cid:13)v
j
(t)(cid:13)to
thelocaldensityρ (binnedincellsoflinearsize0.25mandduration0.5s).
Formoreinformationondefiningquantitativeindicators,refertothedocumentationoftheMADRAS-Streamlit39 and
PedPy40libraries.
3 Data Records
3.1 Compositionandsizeofthecrowd;macroscopicflowsdirections
PlacedesTerreauxiscentrallylocatedinLyonandisakeyattractionduringtheFestivalofLights. Pedestriantrafficaround
thesquareisregulated: spectatorsenterfromtheSouth-EastviaRueduPrésidentEdouardHerriot,typicallyremaininthe
squareforthedurationofoneshow(6minutesand30seconds),sometimestwo,andthenexiteithertotheSouth-WestviaRue
ConstantineortotheNorth-WestviaRued’Algérie,asillustratedinFig.3b.
Fieldsurveysconductedaround11pmonFridayrevealedthatmostspectatorshadpreviouslyseenlightanimationsjust
southofthesquare. UponenteringPlacedesTerreaux,manywereuncertainabouttheirnextdestinationorplannedtohead
home. Theselarge-scaleorigin-destinationflowsaredepictedinFig.3a. Spectatorsusuallybelongtosocialgroupsoftwoto
fourpeople;largergroups,uptotenpeople(andabove),alsoexist,butbecomelessfrequentasthegroupsizeincreases. Most
groupsdonotincludechildren,althoughgroupswithoneortwochildrenwereobservedseveraltimes,asshowninFig.4.
Figure3. MapsofthemacroscopiccrowdflowsduringtheFestivalofLights. (a)Pedestrianzoneadaptedfromtheofficial
map41indicatingthedistributionoforigins(inblue)anddestinations(ingreen)ofaround300people,justbeforeandjustafter
theshowonPlacedesTerreaux,obtainedbysurveying79passers-byaround11pmonFriday9December2022. (b)Local
mapshowingtheimposedflowdirectionsaroundPlacedesTerreaux. AllfiguresareorientedtotheNorthunlessotherwise
showninthefigure.
TheentrancetoPlacedesTerreauxismanagedbygatekeeperswhoensurethatthesquaredoesnotexceedapproximately
two-thirdofitsmaximumcapacity. Theyrestrictaccessbyclosingabarrierbeforethestartofeachshow,leadingtoaqueueof
peoplestandingonRueduPrésidentEdouardHerriotthatcanstretchoverseveralblocks. Duringalightshow,thenumberof
peopleinPlacedesTerreauxcansignificantlyexceed4000,accordingtoourmanualdetectionsandcountsononesnapshot
extractedfromthevideos(refertoTable1).
Thisattendancenumberiscorroboratedbythecumulativepedestrianoutflowmeasuredatthetwoexits,RueConstantine
andRuePaulChenavard,attheendofashow,from9:38pmto9:45pmonDecember9,2022(seeSec.2);thetotalevacuation
7/25

70
Children
Adults and children
60
50
40
30
20
10
0
0 2 4 6 8 10
Group Size
stnuoC
Figure4. Histogramofsocialgroupsizes,countingbothadultsandchildren(inblue)oronlythechildren(inlightred),as
reportedbysurveyrespondentsaround10:30pmto11pmonFridayDecember9,2022. Thesegroupswerepartofthecrowd
preparingtoenterPlacedesTerreaux. Thecountsrefertothenumberofgroups. Itisimportanttonotethatthesestatedvalues
(survey)containasignificantlyhighernumberofgroupswithatleastfourmemberscomparedtoestimatesmadebytheauthors
bymeansofdirectstreetobservations(Dataset33).
time was approximately 6.5 minutes. The evolution of pedestrian outflows over time is shown in Fig. 5. It displays the
raw,instantaneousvalues(depictedbydashedblacklines)andthesmoothercurves(solidblackline)obtainedbyapplying
aGaussianfilterwithakernelstandarddeviationof2.0. Themaximumoutflowexceeded11ped/sonRueConstantineand
nearlyreached10ped/sonRuePaulChenavard. Intotal,3833pedestrianswerecounted,with1803onRueConstantineand
2030onRuePaulChenavard.
Around4000peopleonthewholesquarecorrespondtoaglobaldensitybelowonepedestrianpersquaremeter. However,
aswewillobserve,theglobalaverageisnotparticularlyinsightfulduetosignificantspatialheterogeneity. Itisimportantto
notethatbothcountingmethodstendtounderestimatetheactualnumbers: onasnapshot,notallindividualsareclearlyvisible,
whiletheestimatebasedontheoutflowsdiscardsthespectatorswhodidnotleavethesquareaftertheshow. Besides,despitethe
regulatedinflow,variationsinthenumberofattendeesoccurduringeachcycle. However,quiteremarkably,visualinspection
oftheentranceandegressflowspointstoahighdegreeofregularityoftheflowsacrosscycles. Inparticular,obstaclesand
prohibitedareas(markedinblueinFig.7)visiblyaltertheflowpattern,creatingaconfluencezonebetweenthefountainand
thenorthernbuilding,alongwithcongestionpointsontheoppositesideofthefountain. Incontrast,thecrowdmovesalmost
freelyalongthesouthernside,whereprojectionsaredisplayedonabuildingduringtheshow,thusmakingthisviewpointless
attractivetospectators(seeFig.2).
TheGPStrajectoriescollectedfrominformedparticipants(Dataset31),asdepictedinFig.6,illustratepotentialroutesfrom
thesquare’sentrancetoitsexitandbeyond. Bysynchronizingthesetrajectorieswiththereportedtimesofpushesandstrong
contacts,weidentifiedwheretheseinteractionsoccurredandmarkedtheirlocationsasstarsonFig.6. Conspicuously,thetotal
numbersofreportedpushesvarysignificantlyamongparticipants,rangingfromnearlyzerotoapproximately100throughout
the trajectory, as noticeable in Fig. 6. These variations highlight the heterogeneity of the crowd packing, the diversity of
individualbehaviors,and,plausibly,differentappraisalsofwhatshouldbecountedasapush. Still,theorderofmagnitude
ofthefrequencyofstrongcontactsquestionsthecollision-freenavigationhypothesisattheheartofsomemodelsbasedon
velocityobstacles42,43,butalso,attheotherpole,thestrongroleplayedbycontactforcesatdensitiesbelow4ped/m2inother
(typicallyforce-based)force-basedmodels.
3.2 GlobalviewoftheflowpatternsonPlacedesTerreaux
To better understand the distribution of the crowd and the flow patterns during the evacuation of the square after a show,
weanalyzedtheLargeViewvideorecordings. Fromasnapshotcapturedatthestartoftherepeatedevacuationprocess,we
manuallyextractedthepositionsofallvisibleheadsinthecrowd. ThesepositionsarerepresentedassmallreddisksinFig.7a,
8/25

| 12  | Instant outflow | 12  | Instant outflow |
| --- | --------------- | --- | --------------- |
snairtsedep fo wolftuO Smoothed outflow snairtsedep fo wolftuO Smoothed outflow
| 10  |     | 10  |     |
| --- | --- | --- | --- |
| 8   |     | 8   |     |
| 6   |     | 6   |     |
| 4   |     | 4   |     |
| 2   |     | 2   |     |
| 0   |     | 0   |     |
21:39 21:40 21:41 21:42 21:43 21:44 21:45 21:38 21:39 21:40 21:41 21:42 21:43 21:44
Time Time
(a)RueConstantine (b)RuePaulChenavard
Figure5. PedestrianoutflowsmeasuredduringoneoftheperiodicegressesfromPlacedesTerreauxonDecember10,2022.
Figure6. Leftpanel: TenGPStracksarepairedwithcontactdata,witheachcontactmarkedbyaredstar. Clustersofred
starsappearattheentranceandexitofPlacedesTerreaux. Notethatthesatelliteviewtimingdoesnotmatchthedata,and
someGPStracksoverlapbuildingsduetovaryingGPSprecisionacrossdevices,providingageneralideaofcontactlocations.
Rightpanel: Ahistogramshowingthedistributionofcontactcountsalongthepathonalogarithmicscale,incorporatingdata
fromtheleftpanelandadditionalentrieswithoutGPStracks.
alongwiththeaccessiblegeometryofthesquare. Theheterogeneousspatialdistributionismanifestandbecomesevenmore
pronouncedinthecorrespondingdensityfieldshowninFig.7b,wherelocaldensitiesrangefromnearly0ped/m2to4ped/m2.
Thetrajectoriesofapproximately100randomlysampledpedestrianstrackedoverabout20secondsandshowninFig.7a(also
seeSupplementaryVideohttps://www.youtube.com/watch?v=jIC3dNOZsk0),alsoexhibitmarkedheterogeneity,
withasignificantportionofpedestrianshaltedandsomemovingcountertotheflow. Togetabroaderperspectiveonthis
heterogeneity,wemeasuredtheinitialvelocitiesofalargersampleof270peopleoverafewseconds,asshowninFig.7b
(Dataset32).
PlottingtheseresultsintermsofinitialspeedagainstlocaldensityprovidesthefundamentaldiagrampresentedinFig.8
(left). Comparedtoconventionalfundamentaldiagrams44,largelyobtainedincontrolledsettings,itexhibitsmuchmorescatter.
Inparticular,whilethelargestspeedsobservedatagivendensityformanenvelopecurvebroadlycompatiblewithWeidmann’s
(cid:104) (cid:16) (cid:17)(cid:105)
empiricalformula21v(ρ)=v · 1−exp −γ·(1 − 1 ) ,manyspeeddatapointsfallbetween0m/sandthiscurve. They
0 ρ ρmax
correspondtopeoplestrolling,sometimesbecausetheyaremovingalong(andpossiblychatting)withasocialgrouporwhoare
9/25

halted. Interestingly,atasuperficiallevel,thisobservationmirrorsthedoubtsontheuniqueness(i.e.,bijectivity)ofthemapping
betweenspeedanddensityinvehiculartrafficandtheargumentsinfavorofafundamentaldiagramspanningatwo-dimensional
regionoftheplane45.
Thatbeingsaid,generalflowpatternsarediscernibleduringtheevacuationsofPlacedesTerreaux. MostpeopleheadWest,
towardsthetwomainexits(locatedatthetopofthepictureinFig.7). Betweenthefountainandthenorthernbuilding(tothe
rightofthepicture),theflows(mainly,butnotexclusively,directedtotheWest)gothroughazoneofconvergence,whichwill
beprobedingreaterdetailbelow. Ontheroadalongthesouthernbuilding,mosttrajectoriesstretchlinearly,fromEasttoWest,
inalmostfree-flowingconditions. Incontrast,trajectoriesobservedclosertothefountainaresignificantlyshorteroverthesame
timeinterval,pointingtocongestionandmorediversebehaviors,withmanypeopleatastandstill.
File Date[UTC+1] Duration #InitialPositions #Long(∼20s)Tra- Mean / Median
jectories/All Speed[m/s]
LargeView December 8, 20s 4081 114/277 0.44/0.36
202220:13
Table1. BasicstatisticsfortheLargeViewdataset32inspectedoverthewholesquare.
Figure7. Comprehensiveoverviewofthecrowd’spositionsanddynamicsonPlacedesTerreaux. LeftPanel: Trajectoriesof
approximately100pedestrianstrackedoveraspanof20seconds. Smallreddisksmarktheinitialpositionsofallindividuals
inthesquare. Variousobstacles,suchasfountains,buildings,bollards,andbarriers,areshadedinblue(Dataset30). Right
Panel: Initialvelocitiesofaround270pedestrians,computedwithatimestepof∆t=1s. Thebackgroundfeaturesaheatmap
representingtheinitialdensityfield,computedusingaGaussiankernelwithahalf-widthofσ =0.5m.
3.3 Complexflowinaregionofhighdensitynearthecenterofthesquare
Letusdelvedeeperintothepedestrianflowsbyexaminingthecentralzone,highlightedbythepinkroundedsquareinFig.5.
This area, measuring 15 meters by 25 meters, exhibited complex patterns and high densities during two distinct periodic
egresses. Wetrackedallpedestrianswithinthiszonesemi-manually,limitedbythevideoresolutionandoccasionalocclusions
(seeSec.2fordetails). Theextractedtrajectoriescanbeusedtoconstructandanimatea‘digitaltwin’ofthecrowd. This
animation39doesnotaccountfortheheterogeneoussizesofpedestrians,representingallagentsasstandardadults,nordoesit
considertheirsocialrelationships. Atfirstglance,thereisanoticeableoverallflowtowardstheWest(thetopoftheimage).
However,theflowpatternisnon-uniform,featuringcounter-flows,individualssqueezingthroughthecrowd,andothersmoving
slowly.
10/25

1.6
1.4
1.2
1.0
0.8
0.6
0.4
0.2
0.0
0.0 0.5 1.0 1.5 2.0 2.5 3.0 3.5
Local density (ped/m²)
)s/m(
deepS
Weidmann
Figure8. Fundamentaldiagramsrelatingpedestrianspeedtothelocaldensity. Theleftpaneldepictsthisrelationshipacross
theentirePlacedesTerreaux,usingasampleofinitialvelocitiesasshowninFig.7(rightpanel). Therightpanelfocusesona
centralregionofthesquare,wherepedestrianswereexhaustivelytrackedforapproximately20seconds(seeFig.9). Dashedred
(cid:104) (cid:16) (cid:16) (cid:17)(cid:17)(cid:105)
lines: Weidmann’sempiricalformulav(ρ)=v · 1−exp −γ· 1 − 1 withparametersv =1.34m/s,γ =1.9m−2,
0 ρ ρmax 0
andρ =5.4ped/m2.
max
Thecomplexfeaturesthatobscurethegeneralcharacteristicscanbesimplifiedbycoarse-grainingtrajectoriesintosmooth
densityandvelocityfields,asillustratedintheleftpanelsofFig.9andFig.10. Thesesmoothfieldsrevealnoticeabledensity
heterogeneities,buttheflowpatternismorestreamlined:mostvelocityvectorsarealigned,directedtowardsthetopofthefigure,
andrarelyexceedhalfameterpersecond. Aslighttendencytonavigatearounddenselypopulatedareasisstillobservable.
Thesecoarse-grainedfieldscanbeinterpretedastheunderlyingbaseflow. Ontopofthisbaseflow,thevariabilityoftrajectories
canbereintroducedbycalculatinglocalvelocityvariances,asshownintherightpanelsofFig.9andFig.10,highlighting
trajectoriesthatsignificantlydeviatefromthebaseflow(seeSec.2). Thisdistinctionbetweenasmooth,streamlinedbase
flow and counter-walking agents may be beneficial from a modelling perspective, allowing for advancements beyond the
homogeneousflowspredictedbymacroscopicmodels.
Thefundamentaldiagramrelatingthespeed∥v∥(r,t)tothedensityρ(r,t)(withtimebinnedintointervalsof0.5seconds)
ispresentedinFig.8. Itisessentiallysimilartothatobtainedforasampleofpedestriansacrosstheentiresquare;themaximum
speedobservedatagivendensityexhibitsadownwardtrendwithincreasingdensity,butallspeedsbelowthisupperboundare
represented.
File Start Duration #trajectories Meandensity Mean / me- Median / Mean tra-
[UTC+1] [ped/m2] dian speed jectoryduration[s]
[m/s]
LargeView December8, 20s 740 1.92 0.30/0.29 17.50/17.98
Zoom_A 202220:16
LargeView December9, 45s 726 1.85 0.29/0.27 33.21/41.7
Zoom_O 202221:05
Table2. Basicstatisticsfortheexhaustivetrajectorydataset32extractedfromanareaofinterestintheLargeViewvideos.
3.4 Unidirectionalandbidirectionalflowatdiversedensitiesalongthenorthernbuilding
TheflowpatternalongthenorthernbuildingofPlacedesTerreaux(seeFig.2)lookslesscomplexcomparedtothepreceding
centralregion. Inparticular,thereisaprimaryEast-Westdirection. Besides,forthesetrajectories,theresolutionandorientation
ofthecamera(TopViewcamera2)affordhigher-qualitymicroscopicdata. Notwithstandingthisapparentrelativesimplicity,we
willseethatthecrowdflowsdepartfromtheiridealizationsasunidirectionalandbidirectionalflowsincontrolledexperiments,
buttodifferentextents. First,thefundamentaldiagramispresentedinFig.11,whichaveragesthespeedofthetrajectories
andtheglobaldensitylevelinone-secondintervals. Thisrelationshipdisplaysmuchlessscatterthanthemeasurementsatthe
11/25

Figure 9. Continuous description of the complex flow at the center of the Place des Terreaux at 20:15, recorded with a
LargeViewcamera(sameorientationasFig.7). Leftpanel: Localdensityfieldaveragedoverthetimewindowof10secondsin
ourlocalcoordinatesystem. Rightpanel: VariancefieldVar (r). Thedisplayedtrajectories(colouredfromredtoyellowas
v
timemoveson)arethoseof‘counter-walking’pedestrians,i.e.,thosewhosignificantlydeviatefromthecontinuousvelocity
fieldbyVari ⩾0.12m2/s2. Thearrowsrepresentthecontinuousvelocityfieldoverthesametimewindowof10s. Allfields
v
havebeensmoothedwithacharacteristiclengthscaleξ =0.75m.
12/25

Figure 10. ContinuousdescriptionofthecomplexflowatthecenterofthePlacedesTerreauxat21:05,recordedwitha
LargeViewcamera. RefertoFig.9fortherestofthecaption.
centerofPlacedesTerreaux(seeFig.8). Furthermore,Table3providesbasicstatisticsforeachoftheninetrajectorydatasets,
withthreesequencesselectedexplicitlyfordetailedanalysis.
Figure11. Fundamentaldiagramobtainedbyaveragingthespeedofthetrajectoriesandtheglobaldensitylevelinthescene
overone-secondtimesteps,fortheTopViewdatasets.
Unidirectionalpedestrianflow(TopView_2B). IntheTopView_2Bvideorecording,unidirectionalflowprevails. Amongthe
612collectedtrajectories,496pedestriansmovefromrighttoleft,60fromlefttoright,46frombottomtotop,and10from
13/25

File Start End #trajectories Meandensity Meanspeed Median / Mean tra-
[ped/m2]
|            | [UTC+1]  | [UTC+1]  |      |      | [m/s] | jectoryduration[s] |
| ---------- | -------- | -------- | ---- | ---- | ----- | ------------------ |
| TopView_1A | 22:40:45 | 22:44:15 | 965  | 1.13 | 0.57  | 13.23/12.27        |
| TopView_1B | 22:55:06 | 22:57:46 | 685  | 1.07 | 0.52  | 11.76/12.64        |
| TopView_1C | 23:10:33 | 23:13:58 | 673  | 0.65 | 0.78  | 9.2/9.03           |
| TopView_2A | 21:26:27 | 21:29:07 | 711  | 1.58 | 0.41  | 19.1/18.11         |
| TopView_2B | 21:40:39 | 21:43:25 | 612  | 1.11 | 0.58  | 11.17/13.18        |
| TopView_2C | 22:55:18 | 22:58:20 | 693  | 1.06 | 0.54  | 11.96/12.94        |
| TopView_2D | 23:10:16 | 23:12:57 | 529  | 0.64 | 0.75  | 8.83/8.96          |
| TopView_2E | 23:24:59 | 23:26:11 | 218  | 0.57 | 0.75  | 8.83/8.63          |
| TopView_2F | 23:54:59 | 23:56:30 | 183  | 0.37 | 0.95  | 6.8/6.92           |
|            |          | Total    | 5269 | 0.96 | 0.63  | 10.63/12.22        |
Table3. Basicstatisticsfortheexhaustivetrajectorydatasets34extractedfromTopViewvideos.
toptobottom. IntheleftpanelofFig.12,trajectoriesarecolour-codedbasedontheirentryandexitpoints: greenforentry
ontheleftandexitontheright,greyforentryontherightandexitontheleft,redforentryfromthebottomandexitatthe
top,andblueforentryfromthetopandexitatthebottom. Despitetheprevailingunidirectionality,itisnoteworthythatthe
streamlinesarenotstrictlyparallelinthisessentiallyunconstrainedgeometry,evenwhenfocusingsolelyonthegreytrajectories.
Examiningthedensityandspeedprofiles,computedusingGaussian-kernelfilters(seeEq.(3)andthedocumentationin39
and40),Fig.12(rightpanel)revealsthattheyarerelativelyuniform,exceptforafewpedestriansstandingintheupperleftof
thescene,whichresultsindensitypeaks.
Finally,Fig.13presentsatimeseriesofvariousglobalindicators. Thecumulativeinflowsfromthefourdirectionsconfirm
thedominanceofpedestriansmovingtotheright. Interestingly,thereisanoticeableevolutionofdensityovertime. From
t=30sonward,thedensitysteadilyincreasesfrom0.4to2.2ped/m2,asobservedinthesnapshotsofFig.14.
Theaverage
speedintheareamirrorsthistrend,decreasingsteadilyfromabout1to0.3m/s. Thesetrendsalignwithexpectationsbasedon
existingliteratureonunidirectionalflowincontrolledexperiments. Thereducedaveragespeedatlowdensitycanbeascribed
tostaticindividualsandthepresenceofsocialgroups,whichareknowntoreducewalkingspeed46.
Densityprofile
2.0
1.5
2m/1 /
1.0
0.5
Velocityprofile
1.0
0.8
s/m/v
0.6
0.4
Figure 12. Trajectories (left panel) with density and speed profiles (right panels) for the TopView_2B video recording
showingpredominantlyunidirectionalpedestriandynamics.
14/25

|     |     |     | =1.11±0.65/1/m2 | =0.58±0.23/m/s |     |
| --- | --- | --- | --------------- | -------------- | --- |
1.2
400 Right
Left
| 350 Top |     | 2.0 |     | 1.0 |     |
| ------- | --- | --- | --- | --- | --- |
Bottom
snairtsedep# 300
| 250 |     | 2m/1/ 1.5 |     | s/m/v 0.8 |     |
| --- | --- | --------- | --- | --------- | --- |
200
0.6
| 150 |     | 1.0 |     |     |     |
| --- | --- | --- | --- | --- | --- |
100
0.4
| 50  |     | 0.5 |     |     |     |
| --- | --- | --- | --- | --- | --- |
0
0.2
0 20 40 60 80 100 120 140 0 20 40 60 80 100 120 140 0 20 40 60 80 100 120 140
|     | t/s |     | t/s |     | t/s |
| --- | --- | --- | --- | --- | --- |
Figure13. Cumulativeflow,densityandmean-speedtimeseriesfortheTopView_2Bvideorecording. Thedensityincreases
overtimeforthisvideorecordingwhilethespeeddecreases.
|     | t=0                                                               |     | t=25s  | t=50s  |     |
| --- | ----------------------------------------------------------------- | --- | ------ | ------ | --- |
|     | t=75s                                                             |     | t=100s | t=125s |     |
|     | Figure14. SnapshotsoftheTopView_2Bvideorecordingatdifferenttimes. |     |        |        |     |
Unidirectionalflowwithstandingpedestriansasobstacles(TopView_2C). ThesequenceTopView_2C,inthesamezone,
featuresanadditionalperturbation:agroupofpedestriansstandingintheupperleftpartofthescene. Outofthe693trajectories,
603walktotheleft,68totheright,15upandsevendown;theflowisthuspredominantlyunidirectionalagain. However,the
staticgrouphasaconspicuouseffectonthetrajectories,forcingotherpedestrianstogoarounditandcausingcongestioninthe
dynamics(seeFig.15,leftpanel). Thedensityandspeedprofilesshowtwocongestedqueueswithreducedspeedamongthe
standinggroup(seeFig.15,rightpanels). Thestateisstationaryintime,withaglobaldensityfluctuatingbetween0.8and1.3
ped/m2andameanspeedbetween0.4and0.7m/s(seeFig.16). ThisisconfirmedbythesnapshotsinFig.17,whichshow
similarcrowdingsituations.
Unbalancedbirectionalflow(TopView_2D). Thelastrecordingthatweanalyze,Topview_2D,contains529pedestrian
trajectories,including396trajectoriestotheleft,109totheright,13upwardand13downward(seeFigure18,leftpanel).
Thecounter-walkingpedestrianscannolongerbeneglected. Theygenerateasubstantialcounterflowwithlaneformationby
direction,separatedbyagroupofstandingpedestriansinthecenterrightofthescene. Accordingly,wearedealingwithan
unbalanced(75%:21%)bidirectionalflow. Thedensityandspeedprofilesarerelativelyhomogeneous,althoughtheflowto
theleftisslightlymorecongested(seeFigure18,rightpanels). Again,thestateisrelativelystationaryintime,withaglobal
densityfluctuatinginbetween0.4and1ped/m2 andameanspeedbetween0.5and0.9m/s(seeFigure19). Thesnapshots
showthatthecrowdissparserthaninthepreviouslypresentedvideorecordings(seeFigure20).
3.5 Identificationofsingularqualitativephenomena
This section highlights key features passively observed during the real-world Festival of Lights, a complex scenario that
significantlydivergesfromcontrolledsettings. Manyofthesefeaturesareduetothemultidirectionalityoftheflowor,more
generally,thefactthatthepedestrianscomposingthecrowdhavedifferentgoals. Thesefeaturesnotablyinclude:
15/25

Densityprofile
2.0
1.5 2m/1 /
1.0
0.5
Velocityprofile
1.0
0.8
s/m/v
0.6
0.4
0.2
Figure15. Trajectories(leftpanel)withdensityandspeedprofiles(rightpanels)fortheTopView_2Cvideorecording. The
pedestriandynamicsarepredominantlyunidirectional,whilethesceneincludesstandingpedestriansintheupperleftcorner,
initiatingavoidancebehaviourandqueuing.
|       |     |     | =1.06±0.13/1/m2 | =0.54±0.07/m/s |     |
| ----- | --- | --- | --------------- | -------------- | --- |
| Right |     |     |                 | 0.8            |     |
| Left  |     | 1.4 |                 |                |     |
400 Top
| Bottom       |     | 1.3   |     | 0.7       |     |
| ------------ | --- | ----- | --- | --------- | --- |
| snairtsedep# |     | 1.2   |     |           |     |
| 300          |     | 2m/1/ |     |           |     |
|              |     | 1.1   |     | s/m/v 0.6 |     |
1.0
| 200 |     |     |     | 0.5 |     |
| --- | --- | --- | --- | --- | --- |
0.9
| 100 |     |     |     | 0.4 |     |
| --- | --- | --- | --- | --- | --- |
0.8
0.7
| 0   |     |     |     | 0.3 |     |
| --- | --- | --- | --- | --- | --- |
0.6
| 0 50 | 100 150 | 0   | 50 100 150 | 0 50 | 100 150 |
| ---- | ------- | --- | ---------- | ---- | ------- |
|      | t/s     |     | t/s        |      | t/s     |
Figure 16. Cumulative flow, density and mean-speed time series for the TopView_2C video recording. The situation is
relativelystationaryintime.
|     | t=0   |     | t=25s  | t=50s  |     |
| --- | ----- | --- | ------ | ------ | --- |
|     | t=75s |     | t=100s | t=125s |     |
Figure17. SnapshotsoftheTopView_2Cvideorecordingatdifferenttimeinstants.
• temporarilystaticgroupsofpeoplearoundwhichpassingpedestriansareforcedtocircumnavigate
• markedspatialvariationsofthedensity
16/25

Densityprofile
2.0
1.5 2m/1 /
1.0
0.5
Velocityprofile
1.0
0.9
0.8 s/m/v
0.7
0.6
Figure 18. Trajectories (left panel) with density and speed profiles (right panels) for the TopView_2D video recording
(counterflowpedestriandynamicswithlaneformation).
|           |     | =0.64±0.14/1/m2 |     | =0.75±0.08/m/s |     |
| --------- | --- | --------------- | --- | -------------- | --- |
| 350 Right |     |                 |     | 1.0            |     |
Left
| 300 Top |     | 1.0 |     | 0.9 |     |
| ------- | --- | --- | --- | --- | --- |
Bottom
snairtsedep#
| 250 |     |           |     | 0.8   |     |
| --- | --- | --------- | --- | ----- | --- |
|     |     | 2m/1/ 0.8 |     | s/m/v |     |
200
0.7
150
|     |     | 0.6 |     | 0.6 |     |
| --- | --- | --- | --- | --- | --- |
100
0.5
| 50  |     | 0.4 |     |     |     |
| --- | --- | --- | --- | --- | --- |
0.4
0
0 25 50 75 100 125 150 0 25 50 75 100 125 150 0 25 50 75 100 125 150
|     | t/s |     | t/s |     | t/s |
| --- | --- | --- | --- | --- | --- |
TopView_2D
Figure 19. Cumulative flow, density and mean-speed time-series for the video recording. The situation is
relativelystationaryintime.
|     | t=0                                                               |        | t=25s | t=50s  |     |
| --- | ----------------------------------------------------------------- | ------ | ----- | ------ | --- |
|     | t=75s                                                             | t=100s |       | t=125s |     |
|     | Figure20. SnapshotsoftheTopView_2Dvideorecordingatdifferenttimes. |        |       |        |     |
• theserpentinemotionofgroupsofpeoplefollowingeachotherthroughthecrowd,thusmovinglikesnakes(dubbed
‘crossingchannels’inacontrolledexperimentalstudy47exploringcrowdcrossing)
17/25

• variousnon-standardpedestrians: peoplepushingapushchair,pullingapieceofluggage,etc.
• acomplexgeometryofthepremisesthatcannotstrictlybereducedtotwodimensions
• ambulancescrossingthecrowd
Dependingontheirprevalenceandimpactonpedestrianflow,theseeffectsmayneedtobeincorporatedintomodelsto
achievefullypracticalapplications. Wecategorizethesedistinctivefeaturesintothreegroups: (i)non-standardgeometryof
thepremises,(ii)diversityofgoalsandspeedpreferences,(iii)heterogeneityofthecrowdcomposition. Additionally,we
identifythevideorecordingsandspecifictimeswhenthesefeaturescanbeobserved.
3.5.1 Non-standardgeometryofthepremises
Incontrasttothecommonrelianceonabinarygeometry,whichsetsabinarydistinctionbetweenaccessibleandinaccessible
spaces,thesquareunderstudyexhibitsregionsofvaryingattractiveness. Notably,thevicinityofthewallswhereshowsare
projectedisvisiblylessappealingtothecrowd. Somemodelingapproacheshavebeenproposedintheliteraturetocapturethis
heterogeneity48,49. Additionally,thegeometryisneithercomposedofstraightbordersnorfullytwo-dimensional. Knee-high
bollardsandwaist-highsteelcrowdbarriersrestrictmovement(andarethusassociatedwithlowerlocaldensity,asshown
inFig.7)butcanoverlapwithpedestriansinthreedimensions. Thecoordinatesofthesepartialobstaclesareprovidedin
Dataset30.
3.5.2 Diversityofgoalsandspeedpreferences
Previously,wealreadyhighlightedthecomplexityoftheflowpatternsinsomesequencesandthemultidirectionalityoftheflow.
Here,wefocusontheeffectsandconsequencesofthediversityofintentionsamongspectators,notablytheirdiversegoalsand
speedpreferences.
Staticgroupsofpeople Firstandforemost,numeroustemporarilystaticgroupsofpeoplecanbeobserved,oftenforcing
passingpedestrianstonavigatearoundthem. Thesegroups,typicallyconsistingof2to8individuals,werefoundthroughout
theareaofinterestintheTopViewrecordings. Twodistinctscenarioscanbeidentified: (i)agroupmoves,stops,andresumes
motion;(ii)agroupremainsstationaryfortheentirefootageduration. Thefirstscenarioisparticularlyintriguing,asitallows
ustostudytheeffectsofpeoplestopping,standing,andresumingmotionovertime. Table4summarizesourobservationsof
suchstaticgroups,excludingthosewhostopforlessthantwoseconds. Althoughthesegroupsarehardlyincludedincontrolled
experimentsofdifferentflowtypes,theydisruptthebaseflow,significantlyimpactingthedynamics. Unlikeclassicalobstacles,
thesegroupsaremorecomplexbecausetheyaretransient,appearanddisappear,andfluctuateinsizeandshapeovertime.
Thisvariabilitycanresultfromtheadditionofnewmembers(seeTable4,TopView_2Afile)orspecificbehavioursofgroup
members,suchasheckling(seeTable4,TopView_1Bfile). Additionally,thesplittingofagroupofstandingpeoplebywalking
pedestrianshasalsobeenwitnessed(seeTable4,TopView_1Cfile).
Runningpedestrians Conversely,wenoticedthatsomepeoplewererunningintheinstanceslistedinTable5.
3.5.3 Markeddensityheterogeneities
Giantdensityfluctuationsfarexceedingthefluctuationsexpectedinaphysicalsystematequilibriumarecommoninactive
matterassemblies50,51. Here,markeddensityheterogeneitiesareconspicuousforthespecificcaseofpedestrianassemblies.
Somedepletedregions(voids)arefoundnotfarfromthehigh-densityareasmadeoftightlypackedgroupsinthesamerecording
(Table6).
Linesofpeoplewormingtheirwaythroughthecrowd(‘serpentine’groups) Indenseregions,wehaveoftenobserved
peoplewormingtheirwaythroughastaticorcounter-movingcrowdandfollowingeachother,thusforminglinear,snake-like
structures(Table7). Peoplefolloweachotheralongtheselinearstructures,dubbedserpentinegroups,mostprobablyduetothe
depletedchannelsopenedinthewakeoftheirpredecessors52andtheirpossiblesocialrelationships.
Similarself-organizedstructureshavebeenobservedincontrolledexperimentsofpeoplecrossingstaticgroupsanddubbed
‘crossingchannels47,’butoverall,theyhavereceivedmuchlessattentionthanstablelanesinbidirectionalflowsorthestripes
formedattheintersectionoftwoflows. Indeed,theirfrequencyintheempiricaldatasetseemstoowemuchtothemultiple
directionsofpedestriansandthenon-stationarycharacteroftheflow. Wehypothesizethattheobservedtransient‘snakes’could
turnintostablelanesinstationaryconditionsandwithalimitednumberofdirections,withdistinctconsequencesontheflow
properties.
18/25

| File | Start End | Description |
| ---- | --------- | ----------- |
TopView_1B 0:00 2:40(end) groupof7standingontherightside. Peoplearesometimeshecklingor
fighting,whichmakestheshapeevolve(around0:45).
Between0:53and1:05,interactionsbetweenthestandinggroupanda
movinggroupofsimilarsize.
TopView_1C 0:00 0:56 groupof3people(2adultsandonechild)standinginthemiddle.
TopView_1C 0:25 0:50 groupof3peoplestopping,standingandrestartingmovinginthebottom
rightside.
TopView_1C
0:58 1:30 groupof2-standingpeoplestopping,standingandresumingmotionon
thetopside. Thisgroupissplitbypeoplepassingthrough.
TopView_2A 0:00 2:41(end) groupofstandingpeopleontheleft. Thegroupsizeevolvesfrom2to8
people.
| TopView_2B | 0:00 0:22 | groupof2standingpeopleontheleft |
| ---------- | --------- | ------------------------------- |
TopView_2B 0:45 1:12 agroupof2walkingpeoplestopsandstandsontheleft
TopView_2C 0:10 1:14 agroupof2walkingpeoplestopsandstandsontheleft
TopView_2E 0:00 0:35 2standinggroupsonthetop(withlimitedimpactonflow)
| TopView_2F | 0:00 0:53                                                         | standinggroupof3peopleontheleftborder |
| ---------- | ----------------------------------------------------------------- | ------------------------------------- |
|            | Table4. Situationsof(temporarily)staticgroupsobservedinDataset34. |                                       |
| File       | Start End                                                         | Nature                                |
TopView_1A 2:49 2:53 2peopleacceleratingtoreachaspeedhigherthanthemainflowfrom
middletorightside
| TopView_2B | 0:09 0:14 | 3peoplerunningfromlefttoright                      |
| ---------- | --------- | -------------------------------------------------- |
|            | Table5.   | InstancesofrunningpedestriansobservedinDataset34.  |
| File       | Start End | Nature                                             |
| TopView_1A | 1:09 1:18 | gap,high-densityintheleft                          |
| TopView_1B | 0:38 2:44 | high-densityinthetopleft(duetostandingpeople)      |
| TopView_2A | 0:02 0:27 | gap,high-densityinthetop(duetostandingpeople)      |
| TopView_2C | 0:00 3:02 | high-densityinthetopleft(duetostandingpeople)      |
|            | Table6.   | VoidsanddensityheterogeneitiesobservedinDataset34. |
3.5.4 Heterogeneityofthecrowdcomposition
Socialgroups Unlikethehomogeneouscrowdsofindividualagentstraditionallyconsideredbycrowdmodelers,thecrowd
attheFestivalofLightsprimarilyconsistsofsocialgroups. Somegroupsarequitelarge(seeFig.4),eventhoughtheymay
besplitinpractice,andsomearefamilieswithchildren. Naturally,thiscompositionisexpectedtoinfluence(atleast)the
microscopicdynamicsatplay.
Pushchairsandbikes Moreover,notallpedestriansfitthestandardimageofatypicalpedestrian. Somenavigatethrough
crowdsofvaryingdensitieswhilepushingstrollers,whileothersmaneuvertheirbicycles(Table8). Consequently,theshapeof
theagenttobemodeleddifferswidelyfromthatofastandardpedestrian. Additionally,thedensitytendstobehigherinfront
ofstrollersthanbehindthem,promptingpedestriansbehindthe‘pushers’tofrequentlytrytoovertakethem.
Ambulances Finally,weobservedinstanceswhereanambulanceneededtocrossthecrowd. Inresponse,achannelopened
inthecrowdaheadofthevehicletoletitthrough(https://www.youtube.com/watch?v=1zqpJRnAqsM).
19/25

| File       | Start | End  | Description              |     |     |     |
| ---------- | ----- | ---- | ------------------------ | --- | --- | --- |
| TopView_1A | 0:35  | 0:47 | laneformationonbothsides |     |     |     |
TopView_1A 1:11 1:28 mini-lanes: 3peoplewalkcountertothemainflow
TopView_1A
|     | 1:12 | 2:05 | serpentinegroupatthetop |     |     |     |
| --- | ---- | ---- | ----------------------- | --- | --- | --- |
TopView_1B 1:05 2:40(end) snake/lane formation from right to left side due to a standing group;
quitehighdensity.
TopView_2A 0:24 0:39 a group of 6 is worming their way through a dense counter-moving
crowd.
TopView_2B 0:27 0:40 agroupof7iswormingtheirwaythroughacrowdmovinginthesame
|     |     |     | direction. | Thegroupsplits(goingfrombottomtorightside). |     |     |
| --- | --- | --- | ---------- | ------------------------------------------- | --- | --- |
TopView_2B 1:12 2:00 alaneappearsonthetop,oppositethemainflow.
TopView_2C 0:27 0:40 aserpentinegroupof2-3peopleatmoderatelyhighdensity(fromright
toleft)
TopView_2C 0:00 0:15 aserpentinegroupof9atmediumdensity(fromrighttoleft)
Table7. Serpentinegroups(peoplewalkingcountertothemainflowandfollowingeachotherinline)observedinDataset34.
|     |         | File                                           | Start | End                      | Nature               |     |
| --- | ------- | ---------------------------------------------- | ----- | ------------------------ | -------------------- | --- |
|     |         | TopView_1B                                     | 0:01  | 0:13 pedestrianwithabike |                      |     |
|     |         | TopView_1B                                     | 1:33  | 1:48                     | pushchair            |     |
|     |         | TopView_1C                                     | 3:05  | 3:16                     | pushchair            |     |
|     |         | TopView_2A                                     | 1:25  | 1:53                     | pushchair            |     |
|     |         | TopView_2A                                     | 2:33  | 2:41(end)                | pushchair            |     |
|     |         | TopView_2B                                     | 0:49  | 1:12                     | pushchair            |     |
|     |         | TopView_2E                                     | 0:36  | 0:50                     | pushchair            |     |
|     |         | TopView_2F                                     | 0:59  | 1:06 pedestrianwithabike |                      |     |
|     | Table8. | Non-standardpedestrians(pushchairs,bikes,etc.) |       |                          | observedinDataset34. |     |
4 Technical Validation
TrajectorydatasetsfortheTopView recordings Alltrajectorydatasetswerevisuallyinspectedandmanuallycorrected
wherenecessary. Inaddition,comparingtheoverlappingtimeseriesofdensityandmeanspeedobtainedfromtheTopView_1B
andTopView_2Cvideorecordings,ontheonehand,andtheTopView_1CandTopView_2Dvideos,ontheotherhand,further
validatedtheresults(Fig.22). Thefieldsofviewofthesecamerasaresimilar(seeFig.21)andtheirrecordingsoverlapin
time(seeTable3). Wefindarelativelysmallroot-mean-squaredifferences(from5to10%)betweenoverlappingsequences,
bothforthemeanspeedandforthedensity(seeTable9). Nonetheless,asystematicbiasisobserved,inoppositedirections
forTopView_1B/TopView_2CandTopView_1C/TopView_2D.Thesebiasesmaybeexplainedbyperspectiveeffectsandpartly
biasedcorrectionofopticalandgeometricdistortions.
|     |     |     | RMSDMeanSpeed[m/s] |     | RMSDDensity[ped/m2] |     |
| --- | --- | --- | ------------------ | --- | ------------------- | --- |
File
|     | TopView_1B/TopView_2C |     |     | 0.02 |     | 0.05 |
| --- | --------------------- | --- | --- | ---- | --- | ---- |
|     | TopView_1C/TopView_2D |     |     | 0.05 |     | 0.07 |
Table9. Rootmeansquaredifferences(RMSD)betweenthepedestrianmeanspeedanddensitytimeseriesfortheTopView_1B
andTopView_2CvideorecordingsandtheTopView_1CandTopView_2Dvideorecordings,asshowninFig.22.
TrajectorydatasetsfortheLargeView recordings Asmentionedabove,owingtothelowerresolutionoftheLargeView
recordings,thequalityoftheextracteddataisnotquiteasgood. Occasionally,wemayhavefailedtodetectshorterindividuals
orswappedintersectingtrajectories. Despitethesechallenges,twostaffmembers(called‘coders’)independentlyextracted
20/25

Figure21. PointofviewfortheTopView_1BandTopView_2Ccameravideos,whichsimultaneouscapturedthesamescene
fromdifferentlocationsandangles.
| 07.0 | Topview1B |     |     |     | Topview1B |
| ---- | --------- | --- | --- | --- | --------- |
3.1
| ]s/m[deepsnaeM | Topview2C |     | ]2m/dep[ytisneD |     | Topview2C |
| -------------- | --------- | --- | --------------- | --- | --------- |
06.0
1.1
05.0
9.0
04.0
7.0
|     | 0 1000 2000 3000 | 4000 5000 |     | 0 1000 2000 3000 | 4000 5000 |
| --- | ---------------- | --------- | --- | ---------------- | --------- |
Frame Frame
|     |     |     | 0.1 | Topview1C |     |
| --- | --- | --- | --- | --------- | --- |
9.0
| ]s/m[deepsnaeM |     |     | ]2m/dep[ytisneD | Topview2D |     |
| -------------- | --- | --- | --------------- | --------- | --- |
8.0
8.0
7.0
6.0
6.0
5.0
|     |                  | Topview1C | 4.0 |                  |           |
| --- | ---------------- | --------- | --- | ---------------- | --------- |
| 4.0 |                  | Topview2D |     |                  |           |
|     | 0 1000 2000 3000 | 4000 5000 |     | 0 1000 2000 3000 | 4000 5000 |
Frame Frame
Figure22. Superpositionofthepedestrianmeanspeed(leftpanels)anddensity(rightpanels)timeseriesfortheTopView_1B
andTopView_2Cvideorecordings(upperpanels)andfortheTopView_1CandTopView_2Dvideorecordings(lowerpanels),
whichcapturethesamescenefromdifferentlocationsandanglesofview,andwhichpartlyoverlapintime.
trajectoriesfromdifferentrecordingsandthenanalyzedeachother’swork. Thecoderslargelyagreedontheextracteddata,
althoughtherewereoccasionaldisagreementsoruncertaintiesregardingsomedatapoints. Thecommontrendsobservedin
thedensityandvelocityfields,asshowninFigs.9-10,whichcorrespondtodifferentdaysofrecording,furthersupportthe
robustnessofthepresenteddata.
TofurthervalidatetheLargeViewtrajectorydataset,possibledetectionortrackingerrorswereanalyzedjointlybythetwo
codersinasecondstage. Errorswerecategorizedaseithermajororminor. Majorerrorsincludedomissionsofclearlyvisible
pedestriansandthecreationofnon-existentones. Minorerrorsinvolvedmisidentifyingorpossiblyswappingpedestriansas
wellasslightlyinaccurateclicksonapedestrian’shead. Thejointanalysisledtothedetectionof10majorerrors(1.3%)outof
21/25

∼740trajectoriesand6minorerrorsintheLargeViewZoom_Odataset,and3majorerrors(0.4%)outof∼740trajectories
and5minorerrorsintheLargeViewZoom_Adataset,over10seconds. (Alltheseerrorswerecorrectedinthefinaldataset.)
Inordertoassesserrorsonthelocaldensities,twosubregionsofrectangularshapeweredefinedatdistinctlocationsintime
andspace,eachmeasuring4×6m2,andthetwocodersseparatelycountedallpeopleintheseregions,includingflickering
appearanceswhowerelikelytobepeople,evenifthiswasnotcertain,inordertogetanupperbound. Theirrespectivecounts
typicallydifferedbylessthan10%,andexceededthenumberofactuallytrackedpedestriansby20%to30%intheLargeView
Zoom_Odatasetand9%to12%intheLargeViewZoom_Adataset,dependingonthelocationoftherectangle. Thisleadsto
theconclusionthatthelocaldensitiesgivenbyourdatasetunderestimatetheactualdensitiesbyatmostby9%to30%.
Mappingtoreal-worldcoordinates Tomapthepedestrianpositionsinpixelcoordinatestoreal-worldcoordinates,calibration
usingpeoplestandingatpredefinedpositionswasperformed;thedistancesbetweenthepredefinedpositionswerecarefully
measuredontheground. Inthemostdistantpartofthesquare,thecalibrationerroronthereal-worldcoordinates(butnot
therelativepositions)mayreachacoupleofmeters. Then,afterconversion,wesuccessfullycheckedthecompatibilityof
thecrowdpositionswiththegeometryofthepremisesobtainedfromGoogleEarthdataandourindependentpositioningof
obstacles.
Surveys Sixdistinctstaffmembersgaveoutoralsurveysaboutorigins,destinations,andgroupsizes. Inadditiontothe
collectedstatements,groupsizeswerealsopassivelyobservedonthefield.
5 Usage Notes
Onlineplatformtovisualisethedata39: Wehavereleasedanopenonlineplatformthatallowsuserstovisualizeandplot
mostofthecollecteddata.
Surveyresults: ThesurveyresultsareprovidedinaCSVfile,witheachlinerepresentingarespondent. AREADMEfileis
includedtohelpinterpretthecolumns.
Geometryofthepremises Thegeometryofthesquareandthe(temporary)obstaclesareprovidedasCSVfilesusingthe
WKTformatforgeometries.
GPStracesandstatisticsofphysicalcontacts: ContactdataarecompiledinaCSVfile, detailingtheduration, endtime,
andinstancesofcontact. AREADMEfileisincludedtoassistwithcolumninterpretation. GPSdatafor10individuals,
formattedinGPX,arelinkedwiththecontactdata. NotethatsomeindividualsinthecontactdatadidnotprovideGPS
trajectories.
Trajectorydata: Eachfileisidentifiedbyanumber,whichcorrespondstothecameraandrecordinglocation(seeFig.3),and
aletter,whichindicatesthesequence(i.e.,time). Thevideosfromwhichthetrajectorieswereextractedarealsoavailable.
Trajectoriesaregiveninreal-worldcoordinatesatafrequencyof10Hzafterallgeometriccorrectionsandinterpolation
havebeenapplied,butwithoutanysmoothingorfiltering. Theyareavailableinbothlocalcoordinates(suffix‘loc’),used
toplotmostfiguresinthischapter,andabsolutecoordinates(EPSG:2154)forgloballocation. Thetimereferenceisset
toFriday9December2022,at8pm,withtimegiveninsecondsbeforeorafterthisreference.
Additionalvideos: Manymorevideoswerecollectedthanwecouldanalyze. Wewelcomecontributionsfromvolunteersto
assistwiththetrackingefforts. Wehavemadeourtrackingandcameracalibrationscriptsavailabletosupportthis.
6 Code availability
Customcodewasdevelopedtogenerate,process,andanalyzethedatasetspresentedinthisstudy. Additionally,aStreamlit
applicationenablesinteractivedataexplorationandaccessunderspecificconditions. ThesourcecodeisavailableonGitHub39
undertheMITlicense,allowingnoncommercialuse,distribution,andmodificationwithproperattribution. Therepository
includes:
• Thescriptsandnotebooksusedfordatacollection,preprocessing,analysis,andvisualization.
• TheStreamlitapplicationcode,alongwithinstructionsforinstallationanddeployment39.
• A requirements.txt file specifying the versions of the software and libraries used to ensure compatibility. Essential
softwareversionsincludePedPy1.0.240asabackendforspeed,densityandflowcalculations.
Therepositoryalsoincludescomprehensivedocumentationthatdetailsthespecificvariables,parameters,andsettingsusedto
facilitatethereproductionoftheresultsandanalysespresentedinthisstudy. Thisencompassesbutisnotlimitedto,parameters
for data filtering and the statistical analysis methods applied. While the code is publicly accessible, we encourage users
to adhere to the terms of the license agreement, especially regarding non-commercial use and the requirement for proper
attribution.
22/25

References
1. Helbing,D.,Johansson,A.&Al-Abideen,H.Z. Dynamicsofcrowddisasters: Anempiricalstudy. Phys.reviewE75,
046109,https://doi.org/10.1103/PhysRevE.75.046109(2007).
2. Sieben,A.&Seyfried,A. Insidealife-threateningcrowd: Analysisoftheloveparadedisasterfromtheperspectiveof
eyewitnesses. Saf.science166,106229,https://doi.org/10.1016/j.ssci.2023.106229(2023).
3. Feliciani,C.,Corbetta,A.,Haghani,M.&Nishinari,K. Trendsincrowdaccidentsbasedonananalysisofpressreports.
Saf.science164,106174,https://doi.org/10.1016/j.ssci.2023.106174(2023).
4. Sharma,A.etal. Globalmassgatheringeventsanddeathsduetocrowdsurge,stampedes,crushandphysicalinjuries-
lessonsfromtheseoulhalloweenandotherdisasters. Travel.medicineinfectiousdisease52,https://doi.org/10.1016/j.
tmaid.2022.102524(2023).
5. Fruin,J.J. Designingforpedestrians: Alevel-of-serviceconcept. Highw.Res.Rec.355,1–15,https://onlinepubs.trb.org/
Onlinepubs/hrr/1971/355/355-001.pdf(1971). Presentedatthe50thAnnualMeeting.
6. Haghani,M. Empiricalmethodsinpedestrian,crowdandevacuationdynamics: Parti.experimentalmethodsandemerging
topics. Saf.science129,104743,https://doi.org/10.1016/j.ssci.2020.104760(2020).
7. Garcimartín, A. et al. Redefining the role of obstacles in pedestrian evacuation. New J. Phys. 20, 123025, https:
//doi.org/10.1088/1367-2630/aaf4ca(2018).
8. Zhang,J.&Seyfried,A. Comparisonofintersectingpedestrianflowsbasedonexperiments. Phys.A:Stat.Mech.itsAppl.
405,316–325,https://doi.org/10.1016/j.physa.2014.03.004(2014).
9. Cao,S.,Seyfried,A.,Zhang,J.,Holl,S.&Song,W. Fundamentaldiagramsformultidirectionalpedestrianflows. J.Stat.
Mech.TheoryExp.2017,033404,https://doi.org/10.1088/1742-5468/aa620d(2017).
10. Haghani, M., Sarvi, M. & Shahhoseini, Z. Evacuation behaviour of crowds under high and low levels of urgency:
Experimentsofreactiontime,exitchoiceandexit-choiceadaptation. Saf.science126,104679,https://doi.org/10.1016/j.
ssci.2020.104679(2020).
11. Pastor,J.M.etal. Experimentalproofoffaster-is-slowerinsystemsoffrictionalparticlesflowingthroughconstrictions.
Phys.Rev.E92,062817,https://doi.org/10.1103/PhysRevE.92.062817(2015).
12. Murakami,H.,Feliciani,C.,Nishiyama,Y.&Nishinari,K. Mutualanticipationcancontributetoself-organizationin
humancrowds. Sci.Adv.7,eabe7758,https://doi.org/10.1126/sciadv.abe7758(2021).
13. Forschungszentrum Jülich, Jülich Supercomputing Centre. Data archive of experiments on pedestrian dynamic, http:
//ped.fz-juelich.de/dataarchive. Accessed: 2021-08-01.
14. Pellegrini,S.,Ess,A.,Schindler,K.&VanGool,L. You’llneverwalkalone: Modelingsocialbehaviorformulti-target
tracking. In2009IEEE12thinternationalconferenceoncomputervision,261–268,https://doi.org/10.1109/ICCV.2009.
5459260(IEEE,2009).
15. Lerner, A., Chrysanthou, Y. & Lischinski, D. Crowds by example. In Computer graphics forum, vol. 26, 655–664,
https://doi.org/10.1111/j.1467-8659.2007.01089.x(WileyOnlineLibrary,2007).
16. Best,A.,Narang,S.,Curtis,S.&Manocha,D. Densesense: Interactivecrowdsimulationusingdensity-dependentfilters.
InSymposiumonComputerAnimation,97–102,https://doi.org/10.2312/sca.20141127(2014).
17. Cordes,J.,Schadschneider,A.&Nicolas,A. Dimensionlessnumbersrevealdistinctregimesinthestructureanddynamics
ofpedestriancrowds. PNASnexus3,pgae120,https://doi.org/10.1093/pnasnexus/pgae120(2024).
18. Robicquet,A.,Sadeghian,A.,Alahi,A.&Savarese,S. Learningsocialetiquette: Humantrajectoryunderstandingin
crowdedscenes. InComputerVision–ECCV2016: 14thEuropeanConference,Amsterdam,TheNetherlands,October
11-14,2016,Proceedings,PartVIII14,549–565,https://doi.org/10.1007/978-3-319-46484-8_33(Springer,2016).
19. Zhou, B., Wang, X. & Tang, X. Understanding collective crowd behaviors: Learning a mixture model of dynamic
pedestrian-agents. In2012IEEEConferenceonComputerVisionandPatternRecognition,2871–2878,https://doi.org/10.
1109/CVPR.2012.6248013(IEEE,2012).
20. Majecka,B. Statisticalmodelsofpedestrianbehaviourintheforum. Master’sthesis,Sch.Informatics,Univ.Edinb.(2009).
weblink.
21. Wirz, M. et al. Probing crowd density through smartphones in city-scale mass gatherings. EPJ Data Sci. 2, 1–24,
https://doi.org/10.1140/epjds17(2013).
23/25

22. Corbetta,A.,Bruno,L.,Muntean,A.&Toschi,F. Highstatisticsmeasurementsofpedestriandynamics. Transp.Res.
Procedia2,96–104,https://doi.org/10.1016/j.trpro.2014.09.013(2014).
23. Corbetta,A.,Schilders,L.&Toschi,F. High-statisticsmodelingofcomplexpedestrianavoidancescenarios. CrowdDyn.
Vol.2: Theory,Model.Appl.33–53,https://doi.org/10.1007/978-3-030-50450-2_3(2020).
24. Amirian, J. et al. Opentraj: Assessing prediction complexity in human trajectories datasets. In Asian Conference on
ComputerVision(ACCV),CONF,https://doi.org/10.1007/978-3-030-69544-6_34(Springer,2020).
25. Haghani,M. Empiricalmethodsinpedestrian,crowdandevacuationdynamics: Partii.fieldmethodsandcontroversial
topics. Saf.science129,104760,https://doi.org/10.1016/j.ssci.2020.104760(2020).
26. Korbmacher, R. & Tordeux, A. Review of pedestrian trajectory prediction methods: Comparing deep learning and
knowledge-basedapproaches. IEEETransactionsonIntell.Transp.Syst.23,24126–24144,https://doi.org/10.1109/TITS.
2022.3205676(2022).
27. LeProgrès. Fêtedeslumières2022: Plusde2millionsdevisiteurscetteannée. LeProgrès(2022). weblink.
28. Zuili,T. Fêtedeslumières: Colissuspects,foule,pannes...commentsepréparetclàlyon. ActuLyon(2023). weblink.
29. Liang,H.,Lee,S.,Sun,J.&Wong,S. Unravelingthecausesoftheseoulhalloweencrowd-crushdisaster. PLoSone19,
e0306764,https://doi.org/10.1371/journal.pone.0306764(2024).
30. Dufour,O.etal. DenseCrowdDynamicsandPedestrianTrajectories: AMultiscaleFieldStudyattheFêtedesLumières
inLyon»Geometry.csv,10.5281/zenodo.13830435,URLhttps://doi.org/10.5281/zenodo.13830435(2024).
31. Dufour,O.etal. DenseCrowdDynamicsandPedestrianTrajectories: AMultiscaleFieldStudyattheFêtedesLumières
inLyon»GPStracesandphysicalcontacts,10.5281/zenodo.13830435,URLhttps://doi.org/10.5281/zenodo.13830435
(2024).
32. Dufour,O.etal. DenseCrowdDynamicsandPedestrianTrajectories: AMultiscaleFieldStudyattheFêtedesLumières
inLyon»LargeViewtrajectories,10.5281/zenodo.13830435,URLhttps://doi.org/10.5281/zenodo.13830435(2024).
33. Dufour,O.etal. DenseCrowdDynamicsandPedestrianTrajectories: AMultiscaleFieldStudyattheFêtedesLumières
inLyon»Surveys,10.5281/zenodo.13830435,URLhttps://doi.org/10.5281/zenodo.13830435(2024).
34. Dufour,O.etal. DenseCrowdDynamicsandPedestrianTrajectories: AMultiscaleFieldStudyattheFêtedesLumières
inLyon»TopViewtrajectories,10.5281/zenodo.13830435,URLhttps://doi.org/10.5281/zenodo.13830435(2024).
35. Boltes,M.&Seyfried,A. Collectingpedestriantrajectories. Neurocomputing100,127–133,https://doi.org/10.1016/j.
neucom.2012.01.036(2013).
36. Boltes,M.etal. PeTrack. Zenodo,https://doi.org/10.5281/zenodo.6320753(2022).
37. Boltes,M.,Seyfried,A.,Steffen,B.&Schadschneider,A. Automaticextractionofpedestriantrajectoriesfromvideo
recordings. InPedestrianandevacuationdynamics2008,43–54,https://doi.org/10.1007/978-3-642-04504-2_3(Springer,
2010).
38. Johansson,A.,Helbing,D.,Al-Abideen,H.Z.&Al-Bosta,S. Fromcrowddynamicstocrowdsafety: avideo-based
analysis. Adv.ComplexSyst.11,497–527,https://doi.org/10.1142/S0219525908001854(2008).
39. Mohcine,C.&Dufour,O. MADRAS-data-app,10.5281/zenodo.10694867,URLhttps://go.fzj.de/madras-app(2024).
40. Schrödter,Tobias&ThePedPyDevelopmentTeam. Pedestriandynamics/pedpy: v1.0.2,https://doi.org/10.5281/zenodo.
10016938(2023).
41. FêtedesLumière2022OfficialMap. weblink.
42. VanDenBerg,J.,Guy,S.J.,Lin,M.&Manocha,D. Reciprocaln-bodycollisionavoidance. InRoboticsResearch: The
14thInternationalSymposiumISRR,3–19,https://doi.org/10.1007/978-3-642-19457-3_1(Springer,2011).
43. Karamouzas,I.,Sohre,N.,Narain,R.&Guy,S.J. Implicitcrowds: Optimizationintegratorforrobustcrowdsimulation.
ACMTransactionsonGraph.(TOG)36,1–13,https://doi.org/10.1145/3072959.3073705(2017).
44. Vanumu,L.D.,RamachandraRao,K.&Tiwari,G. Fundamentaldiagramsofpedestrianflowcharacteristics: Areview.
Eur.transportresearchreview9,1–13,https://doi.org/10.1007/s12544-017-0264-6(2017).
45. Jiang,R.etal. Trafficexperimentrevealsthenatureofcar-following. PloSone9,e94351,https://doi.org/10.1371/journal.
pone.0094351(2014).
46. Nicolas, A.&Hassan, F.H. Socialgroupsinpedestriancrowds: reviewoftheirinfluenceonthedynamicsandtheir
modelling. Transp.A:transportscience19,1970651,https://doi.org/10.1080/23249935.2021.1970651(2023).
24/25

47. Wang,J.,Lv,W.,Jiang,H.,Fang,Z.&Ma,J. Exploringcrowdpersistentdynamismfrompedestriancrossingperspective:
Anempiricalstudy. Transp.researchpartC:emergingtechnologies157,104400,https://doi.org/10.1016/j.trc.2023.104400
(2023).
48. Helbing, D., Keltsch, J. & Molnar, P. Modelling the evolution of human trail systems. Nature 388, 47–50, https:
//doi.org/10.1038/40353(1997).
49. Echeverría-Huarte,I.&Nicolas,A. Bodyandmind: Decodingthedynamicsofpedestriansandtheeffectofsmartphone
distractionbycouplingmechanicalanddecisionalprocesses. Transp.researchpartC:emergingtechnologies157,104365,
https://doi.org/10.1016/j.trc.2023.104365(2023).
50. Dey,S.,Das,D.&Rajesh,R. Spatialstructuresandgiantnumberfluctuationsinmodelsofactivematter. Phys.review
letters108,238001,https://doi.org/10.1103/PhysRevLett.108.238001(2012).
51. Manning,M.L. Essay: Collectionsofdeformableparticlespresentexcitingchallengesforsoftmatterandbiological
physics. Phys.Rev.Lett.130,130002,https://doi.org/10.1103/PhysRevLett.130.130002(2023).
52. Nicolas,A.,Kuperman,M.,Ibañez,S.,Bouzat,S.&Appert-Rolland,C. Mechanicalresponseofdensepedestriancrowds
tothecrossingofintruders. Sci.reports9,105,https://doi.org/10.1038/s41598-018-36711-7(2019).
Acknowledgements
WeacknowledgetheprecioushelpofClémentAlbin,DavidRodney,andNicolasVerstaevel,aswellasthatofthetechnical
municipalservicesofLyonandorganizersoftheFêtedesLumières(ChristopheDoucet, ThierryCourtot, LoïcMalacher,
AntonySabater). WearealsogratefultoMaikBoltesandAlessandroCorbettafortheiradviceonthechoiceofhardware
and to Tobias Schrödter for his support in using PeTrack. The authors acknowledge the Franco-German research project
MADRAS, funded in France by the Agence Nationale de la Recherche (ANR, French National Research Agency), grant
numberANR-20-CE92-0033,andinGermanybytheDeutscheForschungsgemeinschaft(DFG,GermanResearchFoundation),
grantnumber446168800.
Author contributions statement
Each team member played a significant role in various aspects of the project, including data collection, analysis, writing,
andtooldevelopment. Allauthorsreviewedthemanuscript,participatedindataacquisition,andensuredtheaccuracyofthe
collecteddata. Belowisasummaryofthecontributions:
O.D.: OrganizeddatacollectioninLyon,trackedLargeViewtrajectoriesmanually,collectedandanalyzedcontactnumbers,
GPStracks,andLargeViewtrajectories,contributedtotheFestivalofLightsdescriptionandgatheringmethodology,
calibratedLargeViewcamerasandcontributedtobuildaninteractiveappfordataexploration.
H.D.: Calibrated the TopView cameras, extracted TopView trajectories using PeTrack, and contributed to the gathering
methodology.
J.C.: Selectedtimesequencesandzonesforanalysis,extractedtrajectoriesusingPeTrack,andcontributedtothegathering
methodology.
R.K.: Participatedindataacquisition,extractedTopViewtrajectoriesusingPeTrackandcontributedtotheliteraturesurveyand
gatheringmethodology.
M.C.: Developedaninteractiveappfordataexploration,extractedTopViewtrajectoriesusingPeTrack,andcontributedtothe
analysisofquantitativetrajectorydata.
B.G.: Monitoredpedestrianflow,contributedtotheFestivalofLightsdescription.
A.N.: OrganizeddatacollectioninLyon,participatedindataacquisition,manuallycollectedandanalyzedLargeViewtrajecto-
ries,manuallytrackedheadsinthesquarescene,andcontributedtoidentifyingstatisticsandqualitativephenomena.
A.T.: Contributed to the literature survey, extracted TopView trajectories using PeTrack, quantitative data analysis, data
extractionvalidation,andindicators/measuresformulaedevelopment.
Competing interests
TheauthorshaveinteractedwiththeorganizersoftheFestivalofLights,buthavenotreceivedanyfundingfromthem. They
arehierarchicallyandfinanciallyindependentfromthemandarenotawareofanyothercompetinginterests.
25/25