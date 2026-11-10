sensors
Article
Pedestrian Origin–Destination Estimation Based on
Multi-Camera Person Re-Identification
YanLi1,2,MajidSarvi1,KouroshKhoshelham1 ,YuyangZhang3,4,*andYazhenJiang2,*
1 DepartmentofInfrastructureEngineering,UniversityofMelbourne,Melbourne,VIC3010,Australia
2 StateKeyLaboratoryofResourcesandEnvironmentInformationSystem,InstituteofGeographicSciences
andNaturalResourcesResearch,ChineseAcademyofSciences,Beijing100101,China
3 DepartmentofUrbanPlanningandLandscape,NorthChinaUniversityofTechnology,Beijing100144,China
4 DepartmentofUrbanPlanning,TsinghuaUniversity,Beijing100084,China
* Correspondence:yuyond@ncut.edu.cn(Y.Z.);jiangyz@lreis.ac.cn(Y.J.)
Abstract: Pedestrianorigin–destination(O–D)estimatesthatrecordtrafficflowsbetweenorigins
anddestinations,areessentialforthemanagementofpedestrianfacilitiesincludingpedestrianflow
simulationintheplanningphaseandcrowdcontrolintheoperationphase.However,currentO–D
datacollectiontechniquessuchassurveys,mobilesensingusingGPS,Wi-Fi,andBluetooth,and
smartcarddatahavethedisadvantagethattheyareeithertimeconsumingandcostly,orcannot
providecompleteO–Dinformationforpedestrianfacilitieswithoutentrancesandexitsorpedestrian
flowinsidethefacilities.DuetothefullcoverageofCCTVcamerasandthehugepotentialofimage
processingtechniques, weaddressthechallengesofpedestrianO–Destimationandproposean
image-basedO–Destimationframework.Byidentifyingthesamepersonindisjointcameraviews,
theO–Dtrajectoryofeachidentitycanbeaccuratelygenerated.Then,state-of-the-artdeepneural
networks (DNNs) for person re-ID at different congestion levels were compared and improved.
Finally,anO–Dmatrixbasedontrajectorieswasgeneratedandtheresidenttimewascalculated,
whichprovidesrecommendationsforpedestrianfacilityimprovement. Thefactorsthataffectthe
Citation:Li,Y.;Sarvi,M.; accuracyoftheframeworkarediscussedinthispaper,whichwebelievecouldprovidenewinsights
Khoshelham,K.;Zhang,Y.;Jiang,Y. andstimulatefurtherresearchintotheapplicationoftheInternetofcamerastointelligenttransport
PedestrianOrigin–Destination infrastructuremanagement.
EstimationBasedonMulti-Camera
PersonRe-Identification.Sensors Keywords: pedestrian origin–destination estimation; multi-view video surveillance; pedestrian
2022,22,7429. https://doi.org/ trajectories;personre-identification
10.3390/s22197429
AcademicEditor:AntonioGuerrieri
Received:8September2022 1. Introduction
Accepted:27September2022
Understandingpedestrianflowcharacteristicsisimportantforthemanagementof
Published:30September2022
transportinfrastructuresuchastransportationhubs, airports, etc. Attheplanningand
Publisher’sNote:MDPIstaysneutral design phase of pedestrian facilities, pedestrian O–D matrices are the main inputs for
withregardtojurisdictionalclaimsin microscopicpedestriansimulationmodelsthathelptoidentifythebottleneckofpedestrian
publishedmapsandinstitutionalaffil- infrastructureandevaluatealternativedesigns[1]. Attheoperationstage,pedestrianO–D
iations.
andtraveltimeestimationindicatereal-timetraveldemands[2]andcanbeappliedfor
pedestriandestinationprediction[3].
TherearefourmajormethodstocollectpedestrianO–Dtrafficdata: surveys,mobile
sensing,smartcarddata,andvideoanalysis[4]. Surveys[5]aretraditionalpedestrianO–D
Copyright: © 2022 by the authors.
acquisitionmethods,mainlythroughon-siteinvestigationordistributedviatheInternet,
Licensee MDPI, Basel, Switzerland.
whicharelessdifficulttoimplementbuthavethedisadvantagesofbeingcostly,incomplete
This article is an open access article
andstatic;mobilesensorssuchasglobalpositioningsystem(GPS),Wi-Fi,andBluetooth
distributed under the terms and
areusedtoobtaintheusers’locationsandreconstructtheirtrajectoriesduetotherapid
conditionsoftheCreativeCommons
Attribution(CCBY)license(https:// developmentofinformationandcommunicationstechnology[6–10]. Whilethiscaptures
creativecommons.org/licenses/by/ largeamountsofhigh-frequencydata,itissubjecttotheusers’privacyconcernsandreluc-
4.0/). tancetosharetheirlocation;smartcarddatarecordedbyautomaticfarecollection(AFC)
Sensors2022,22,7429.https://doi.org/10.3390/s22197429 https://www.mdpi.com/journal/sensors

Sensors2022,22,7429 2of13
systemsofpassengersenteringandexitingtrainstationsorbusstopsarewidelyusedto
analysepassengertravelpatternsinurbanrailandbusnetworks[11,12],butthesedata
arenotsuitableforestimatingO–Dinformationforpedestrianfacilitieswithoutentrances
andexitsorpedestrianflowinsidethefacilities. Ubiquitouscamerasovercomemanyof
thesedrawbacks. Meanwhile,duetothehugesuccessofdeeplearningmethodsinimage
understanding,evenbetterthanhumans,camera-basedanddeeplearninganalyticshave
beenusedwidelyforpedestrianlocationandtrajectorydatacollection[13–15]. Onamicro-
scopiclevel,pedestriandetectionandtrackingtechniquesareappliedtotrackindividuals
andcollecttrajectories,fromwhichpedestrianO–Dmatricescanbegenerated[13,15,16].
Onamacroscopiclevel,overallcrowdmotioninformation,forexample,thecrowdsources
(potentialorigins)andsinks(potentialdestination)canbeextractedbyopticalflowmod-
els, where the crowds are treated as a set of moving particles, from which the particle
trajectoriesaregeneratedandclustered[14,17].
Although many image-based methods and applications have been developed in
recent years, there is still a gap in the current research on pedestrian O–D estimation
acrossmultipledisjointcameras. Whilemultiplecamerasareusuallynecessarytohave
completecoverageinlargetransporthubs,existingmethodslacktheabilitytoreconstruct
acompletetrajectoryacrossmultipleviews. Specifically, whenthetrackingfailsinone
cameraview,itischallengingtore-identifythepedestrianinanotherviewandreconstruct
thecompletetrajectory.
To fill in this gap, we propose a novel pedestrian O–D estimation framework and
addressthechallengefromthreeaspects:
(1) WedevelopandtestanovelpedestrianO–Destimationframeworkbasedonmulti-
camerapedestrianre-identification(re-ID).Byidentifyingthesamepersonindifferent
cameraviews,theO–Dofeachidentitycanbegenerated.
(2) Wecomparethestate-of-the-artdeepneuralnetworksforpedestrianre-IDatdifferent
congestionlevelsandimprovetheaccuracyincrowdedscenariosbyemployingdata
augmentationtechniques.
(3) WegenerateanO–Dmatrixbasedonthetrajectoriesandcalculatetheresidenttime,
whichprovidesrecommendationsforpedestrianfacilityimprovement.
Therestofthearticleisorganisedasfollows. Section2describestherelatedworks
onpedestrianO–Destimationandpedestrianre-ID.Section3explainsthedetailsofthe
proposedframework. Section4evaluatestheframeworkandconductsapreliminaryO–D
analysisbasedontheframework. Thelastsectiondrawsourconclusionsandproposes
futuredirectionsofthisresearch.
2. RelatedWork
Pedestrian O–D estimation is mainly based on trajectories. Pedestrian tracking for
trajectory estimation in single camera views has been a topic of intensive research in
computer vision. The authors in [13] discussed the methods of collecting pedestrian
trajectoriesunderlaboratorysettingswhereoverheadcamerasperpendiculartothefloor
allowforaviewwithoutocclusion. Ref [15]localisedpedestriansofsmallgroupsinthe
realenvironmentforanalysingpedestrianwalkingbehaviour. Duetotheinsufficiencyof
singleviewtrackinginlarge-scalepedestrianfacilities,pedestriantrackingacrossdisjoint
camerashavedevelopedtoanindependenttopicpedestrianre-identification(re-ID).Unlike
pedestriantracking,thekeychallengeinpedestrianre-IDistomatchtwoimagesofaperson
withoutspatialandtemporalcorrelationsbutwithintensiveappearancechangessuchas
lighting,pose,andviewpoint.
Generally,pedestrianre-IDiscomposedoftwomainprocedures: first,togenerate
uniquepersondescriptors,andsecondtocomparethedescriptorsofaquerywithoneor
twoimagesinthegallerytoinfereitheramatchoranon-match.Descriptorsaredescriptions
ofthevisualfeaturesofthepedestriansinimagessuchasshape,colour,texture,andmotion
information,whichareusuallyintheformoffeaturevectors. Dependingonthecategories
ofdescriptors,thepedestrianre-IDsystemcanbedividedintohand-craftedsystemsand

Sensors2022,22,7429 3of13
deep learning based systems [18]. In hand-crafted systems, colour information is most
frequentlyused,representedbycolourhistograms,andtexturefeaturescanbeextractedby
filtertemplates. Ashand-craftedfeaturesarevariantindifferentcameraenvironments,a
gooddistancemetricisquiteimportantformatchinginhand-craftedsystems. Thepurpose
of distance metric learning is to keep all of the feature vectors of the same class closer
while vectors of different classes fall apart. The most popular formulation is based on
Mahalanobisdistance,whichcalculatestheEuclideandistancebetweenfeaturevectorsfor
generatingapairwisedistancematrixbetweenthequeryandeachgalleryimage,andthen
findingthepairwiththeminimumdistance[19].
Asdeepneuralnetworks(DNN)outperformhumansinimagerecognitiontasks,they
havebeenappliedtoextractaccurateandrobustpersondescriptorsinpedestrianre-ID.
TwotypesofDNNshavebeenemployedforpersonre-ID:(1)imageclassificationmodels;
and(2)Siamesemodelsbasedonpairortripletcomparisons. Undertheconditionofhow
manyidentities(class)areavailable,apedestrianre-IDmodelbasedonimageclassification
determinestheindividualidentitythatthequeryimagebelongsto. Alimitationofthis
methodisthatitrequiresafairlylargenumberoftrainingimagestoavoidtheover-fitting
problem,whichcanaffecttheperformanceofthemethod. Siamesenetworkshavebeen
proposedtosolvetheproblemoftheinsufficiencyoftrainingsamples. ASiamesenetwork
isatypeofneuralnetworkstructurethatcontainstwoormoreidenticalsub-networks.Pair-
wisemodelstaketwoimagesasinputandtwosub-networksareconnectedwithpairwise
lossfunctionwhiletripletmodelstakethreeimagesasinputandthreesub-networksare
connectedbytripletlossfunction[20].
Toovercomethechallengesofpedestrianre-IDincludingvariationsinhumanpose
and illumination, occlusion, and background clutter, learning robust features is quite
important. Threetypesoffeatureshavebeendiscussedintheliterature: globalfeatures,
localfeatures,andattributes. Ingeneral,globalfeaturesemphasisemoreonthecolourand
texturefeaturesforallregions. ResNet-50[21],aresiduallearningframework,hasbeen
proposedtolearnglobalfeaturesandmoreimportantly,toeasethetrainingofnetworksthat
aresubstantiallydeeperthanthoseusedpreviouslyandgainaccuracyfromaconsiderably
increaseddepth. Ref[22]arguedthatbothhigh-andmid-levelglobalfeaturesarerelevant
forcross-domaininstancematching,andproposedaunifiedframeworkbasedonResNet-50
tofusethehigh-levelfeaturesandmiddle-levelfeaturesintheearlylayersforclassification.
Recentstudieshavefocusedonimprovingglobalrepresentationbyleveraginglocal
features extracted from human body parts [23–26]. The authors in [23] regarded the
pedestrian as a sequence of body parts from head to foot, and applied long short-term
memory(LSTM)inanend-to-endfashiontotakeintoaccountthecontextualinformation
betweenbodyparts,enhancingthediscriminativecapacityoflocalfeature,whichaligns
bettertoafullperson. In[24],theyproposedanetworknamedpart-basedconvolutional
baseline (PCB), which conducts uniform partition on the conv-layer for learning local
features. In[25],theyhandledthebodypartmisalignmentproblem,thatis,bodyparts
are misaligned across human detections due to pose/viewpoint change and unreliable
detection,andshowsthatthepart-alignedrepresentationleadstoarobustimagematching
similarity. Unlikepreviousstudiesbasedonboundingboxdetection[26],adoptedhuman
semantic parsing to segment accurate body regions, namely foreground, head, upper-
body, lower-body, and shoes, and then used them to exploit local cues for person re-
identification. Other research works such as [27,28] developed attention-based models
toautomaticallyselectmorediscriminativebodyparts. In[28],theyproposedanend-to-
endtrainableframeworktolearncontext-awarefeaturesequencesandperformattentive
sequencecomparisonsimultaneouslywithdualattentionmechanism,while[27]presented
anovelharmoniousattentionconvolutionalneuralnetwork(HA-CNN)forjointlearning
ofattentionselectionandfeaturerepresentationsinanend-to-endfashion.
Attributes such as middle-level representations of pedestrians have been popular
recently. In [29], the authors proposed a multi-level factorisation net (MLFN), a CNN
architecture that factorises the visual appearance of a person into latent discriminative

Sensors 2022, 22, x FOR PEER REVIEW 4 of 13
trainable framework to learn context-aware feature sequences and perform attentive se-
quence comparison simultaneously with dual attention mechanism, while [27] presented
a novel harmonious attention convolutional neural network (HA-CNN) for joint learning
of attention selection and feature representations in an end-to-end fashion.
Attributes such as middle-level representations of pedestrians have been popular re-
cently. In [29], the authors proposed a multi-level factorisation net (MLFN), a CNN archi-
tecture that factorises the visual appearance of a person into latent discriminative factors
at multiple semantic levels without manual annotations. The factors such as gender, car-
rying, clothing, texture, colour, etc., are computed at different levels of the network corre-
sponding to latent attributes of different semantic levels.
Although many methods have been proposed to tackle the problem of pedestrian re-
ID, whether they can handle diverse complicated scenes with diverse densities and be
applied for crowd congestion management remains unsolved. To fill this gap, in this
study, we evaluated these state-of-the-art methods in diverse congestion levels and im-
proved the performances of the models by data augmentation techniques.
3. Materials and Methods
3.1. Data
The dataset used in this study is a public dataset, DukeMTMC-reID [30]. It contains
85-min high-resolution videos recorded with eight cameras on the Duke University cam-
pus, as shown in Figure 1. The location was around the Duke University Chapel, an iconic
chapel in the centre of the campus (the cruciform roof on the right side of Figure 1). The
eight cameras covered all of the sidewalks in front of the chapel to capture the pedestrian
flows in and out of the chapel.
In the DukeMTMC dataset, the bounding boxes of pedestrians are provided. The da-
taset contains cropped pedestrian images from the videos every 120 frames, yielding in
Sensors2022,22,7429 total 36,411 bounding boxes with identit4iofe13s. There are 1404 identities appearing in more
than two cameras and 408 identities (distractor ID) who appear in only one camera. The
factorsatmultiplesemanticlevelswithoutmanualannotations. Thefactorssuchasgender,
Dcaruryiknge, cMlothiTng,MtextCure ,dcoaloutra, estc.e, atr ehcoampsu tpedratodivffeirednteledvel stohf tehe npetrwoorkjective matrices, so we applied the matrices di-
correspondingtolatentattributesofdifferentsemanticlevels.
recAtllthyou gthom atnryamnethsofdsohravme be etnhpreop oismed taogtacekl ecthoe pororbdleminofapetdeesstri aon f the pedestrian’s feet to world coordinates.
re-ID,whethertheycanhandlediversecomplicatedsceneswithdiversedensitiesandbe
appliedforcrowdcongestionmanagementremainsunsolved. Tofillthisgap,inthisstudy,
Although the dataset has provided the image frames and bounding box of all pedes-
weevaluatedthesestate-of-the-artmethodsindiversecongestionlevelsandimprovedthe
performancesofthemodelsbydataaugmentationtechniques.
trians, which could save our efforts in the first two procedures, in order to test the feasi-
3. MaterialsandMethods
b3.1i.lDiattay of applying the methodology to new videos, we implemented the whole methodol-
Thedatasetusedinthisstudyisapublicdataset,DukeMTMC-reID[30]. Itcontains
ogy to the raw videos and also proposed new approaches to achieve the first two proce-
85-minhigh-resolutionvideosrecordedwitheightcamerasontheDukeUniversitycampus,
as shown in Figure 1. The location was around the Duke University Chapel, an iconic
dchuaperleinsth.e centreofthecampus(thecruciformroofontherightsideofFigure1). The
eightcamerascoveredallofthesidewalksinfrontofthechapeltocapturethepedestrian
flowsinandoutofthechapel.
Figure1.TheDukeMTMCdatasetwith8disjointcameraviews.Satelliteimagesource:GoogleEarth.
Figure 1. The DukeMTMC dataset with 8 disjoint camera views. Satellite image source: Google
In the DukeMTMC dataset, the bounding boxes of pedestrians are provided. The
Edaatarsetthco.n tainscroppedpedestrianimagesfromthevideosevery120frames,yieldingin
total36,411boundingboxeswithidentities. Thereare1404identitiesappearinginmore
thantwocamerasand408identities(distractorID)whoappearinonlyonecamera. The
DukeMTMC dataset has provided the projective matrices, so we applied the matrices
3di.re2ct.ly Mtotreantshforomdthse imagecoordinatesofthepedestrian’sfeettoworldcoordinates.
Althoughthedatasethasprovidedtheimageframesandboundingboxofallpedestri-
ans,whichcouldsaveoureffortsinthefirsttwoprocedures,inordertotestthefeasibility
ofapplyinTgthheem etphodroolopgyotosneewdvid efosr,awemimpelewmenoterdkthe wfhoolrem eptheoddoloegysttorian O–D estimation across multiple disjoint
therawvideosandalsoproposednewapproachestoachievethefirsttwoprocedures.
cameras is shown in Figure 2 and described below:
3.2. Methods
The proposed framework for pedestrian O–D estimation across multiple disjoint
camerasisshowninFigure2anddescribedbelow:

Sensors 2022, 22, x FOR PEER REVIEW 5 of 13
Sensors2022,22,7429 5of13
Figure 2. The flow chFiagrut roef2 t.hTeh emfleotwhocdha. rItmoafgthee smoeutrhcoed:. DImuakgeeMsoTuMrceC: DduaktaesMeTt.M Cdataset.
(1) Frame extract(1io)n Farnadm seyenxtcrharcotinonisaantidonsy. nTchhreo nimisaatgioen f.rTahmeeims angaemfreadm ebsyn farmamedeb nyufrmambeern umber
areextractedfromthevideofootage. Framesynchronisationistoensurethatallof
are extracted from the video footage. Frame synchronisation is to ensure that all of
thevideosareonthesametimeline,sothatwecanassociatetheframesofthesame
the videos are on the same timeline, so that we can associate the frames of the same
timeindifferentcameraviews.
time in different camera views.
(2) Detectionofcandidatepedestrians. Thisstepisapre-processforpedestrianre-ID.In
(2) Detection of candiodradteer tpoerdemesotvrieatnhse. cTluhtitse rsetdepba icsk agr pouren-dp,rthoeceresgsi foonr-o pf-eindteesretrsita(nRO reI)-IoDfp. eIdne strians
order to remove thaere clduettteecrteedd ubsaicnkggtrhoeudnedfo, rtmhea brelegpioanrt-omf-oidnetler(DesPtM (R)OanI)d opfe pdeedsterisatnriaimnsa ges are
croppedfromtheimageframesbasedontheboundingboxes. Allofthepedestrian
are detected using the deformable part model (DPM) and pedestrian images are
candidateimagesarecollectedinagallery,whichwouldbeusedformatching.
cropped from the image frames based on the bounding boxes. All of the pedestrian
(3) Pedestrianre-identification(re-ID).Thepurposeofthisstepistoclassifythedetections
candidate images are collected in a gallery, which would be used for matching.
intodifferentidentities. Theapproachistoinitiallygeneratethetrajectoriesinthe
(3) Pedestrian re-idenstaimficeactaimoner (ar,ec-aIlDcu)l.a Ttehteh epauvrepraogseed ofef atthuirse ssftoerpe iasc htotr caljeacstsoirfyy, atnhde tdheentemc-atchthe
tions into differenfte aidtuernetsiaticerso.s sTdhieff earpenptrcoaamcher aiss .to initially generate the trajectories in
the same cam(e4r)a, Mcaalcpuplinagtet htheeim aavgeeracogoerdd ifneaatetusrtoesw foorrl deacocohr dtrinaajetecstoarnyd, gaennde rtahtienng mtheatpcehd estrian
O–Dflows. Theimagecoordinatesofthepedestrian’sfeetareconvertedtoworld
the features across different cameras.
coordinatestoobtainallofthehistoricallocationsofthepedestrian. Byorganising
(4) Mapping the image coordinates to world coordinates and generating the pedestrian
thedetectioninachronologicalorder,pedestrianO–Dflowscanbecalculatedbased
O–D flows. The image coordinates of the pedestrian’s feet are converted to world
ontheaccumulatedtrajectories.
coordinates to obtain all of the historical locations of the pedestrian. By organising
Moredetailsofeachprocedureareexplainedinthefollowingsections.
the detection in a chronological order, pedestrian O–D flows can be calculated based
on the accum3u.l2a.1t.eFdr atrmaejeEcxtotrraicetsio. nandSynchronisation
More details of eaFcihrs tp,rtohceeidmuargee afrraem eexspalareineexdtr ainct etdhef rfoomllovwidienogf osoetcatgioenbsa.s ed on a certain frame
intervalusingOpenCVpackages. Theframeintervalwassetas120inthisstudy,which
isequalto2sataframerateof60fps. Then,alloftheframesarenamedaftertheframe
3.2.1. Frame Extraction and Synchronisation
countnumberusingthenativepackagefunction. Twoseconds(i.e.,120frames)waschosen
First, the imaagset hferafrmamese ainrtee revxatlrbaecctaeuds efroofmth evhiidgehoc ofmooptuatgaeti obnaaslecdo sotonf aex ctrearcttaining tfhreampeed estrian
interval using OpefenaCtuVre psafrcokmagaellsf. rTamhee sfrinamthee vinidteerovaanld wthaes pseertf oarsm 1a2n0c eino fththies asltguodriyth, mwhisicdhe graded
due to the presence of a large amount of noise [31]. Key frame extraction is to retain
is equal to 2 s at a frame rate of 60 fps. Then, all of the frames are named after the frame
onlyonefeatureinasimilarfeaturesetanduseonlysomeofthediscriminativefeatures
count number using the native package function. Two seconds (i.e., 120 frames) was cho-
forrecognitiontoimprovetherecognitionaccuracyandefficiency;generally,keyframes
sen as the frame interval because of the high computational cost of extracting the pedes-
areframeswithdifferentviewsordifferentpedestrianpostureswithinthevideo. Inthe
trian features fromob asellr vfartaiomneosf pined tehster ivanidweaolk ainngdp othsteu rpee,irtfiosrnmotaedncthea otpf etdhees tarilagnosrwitahlkmw iitsh dalet-ernating
graded due to thef oportemseonvceem eonft sa, wlahrigceh haamsooubvnito uosf pneoriiosed ic[3it1y,].a nKdeyth efrtaimmeef eeaxtturraecstaiorene ims bteod dedin
retain only one feathteusreew ianl kain sgimcyicllaers (fceiatattuiornes )se[3t2 a],nwdh iucshei nodniclayt essotmhaet tohfe twhael kdinisgccryimcleincaantibvee usedas
thesmallestunittodividethevideodata,whichisaboutchangingthewalkingposture
features for recognition to improve the recognition accuracy and efficiency; generally, key
frames are frames with different views or different pedestrian postures within the video.
In the observation of pedestrian walking posture, it is noted that pedestrians walk with
alternating foot movements, which has obvious periodicity, and the time features are em-
bedded in these walking cycles (citations) [32], which indicates that the walking cycle can
be used as the smallest unit to divide the video data, which is about changing the walking
posture once in 2 s, so the pedestrian features every 2 s must be the most distinct and can
be used as key frames.

Sensors2022,22,7429 6of13
oncein2s,sothepedestrianfeaturesevery2smustbethemostdistinctandcanbeused
askeyframes.
Since each camera has its own local time starting at frame 1, in order to locate the
sameframeindifferentcameraviews,amastercameraisselected,andothercamerasare
synchronisedtothemastercamera.Forexample,“frame_1.jpg”incamera1issynchronised
to“frame_5543.jpg”incamera5. Analternativeapproachisthatalloftheframescanbe
named after the local time, for example, “frame_20160408_195010.jpg” means that this
framewascapturedat19:50:10on8April2016. Iftherecordingstarttimeofeachcamera
andtheframecountnumberareknown,thecapturetimeofeachframecanbeinferred.
Then,itispossibletoretrievetheframesatthesametimestamp.
3.2.2. PedestrianDetectionandGenerationofGalleryImages
The cluttered background in different camera views could cause confusion in the
matching process. The general approach is to detect the region-of-interest (ROI) of the
pedestrians from the image frames and generate the bounding box of each pedestrian.
Then,thepedestriancandidateimagescanbecroppedaccordingtotheboundingboxes.
Allofthecandidateimagesarecollectedinthegalleryforpersonre-IDinthenextstep.
Thedeformablepartmodel(DPM)[33]isappliedtogeneratetheROIautomatically.
TheDPMmodelisverysuccessfulinpedestriandetection,whichrepresentsobjectsbycom-
ponentpartsarrangedinadeformableconfigurationandislesssensitivetotransformations
inobjectpose,viewpoint,andnonrigiddeformations.
3.2.3. PedestrianRe-Identification
1. Dataaugmentationatdifferentcongestionlevels
Considering the practical needs of crowd management, we wanted to experiment
with images of crowds at different levels of congestion. However, a dataset with such
imagesdoesnotcurrentlyexistandwecannotobtainasufficientnumberoftrainingimages
fordifferentcongestionlevelsfromonedataset. Toovercomethisissue,weenlargedthe
datasets by creating pedestrian images at different congestion levels, often referred to
asdataaugmentation. Dataaugmentationtechniquestypicallyincludeflipping,rotating,
scaling,cropping,translating,addingGaussiannoise,orapplyinggenerativeadversarial
networks(GAN)totransformtheimages. Incongestedscenes,onlytheupperbodypartof
thepedestrianisvisible,andthelowerpartisoccludedbythesurroundingpeople. Based
onthisidea,weappliedimagecroppingandcutthelowerpartofthepedestrianimageto
simulatetheeffectsofdifferentcongestionlevels.
Todeterminethepercentageofcropping,weapproximatelycalculatedthepercent-
ageofthevisiblebodyatdifferentcongestionlevels. Level-of-service(LOS)isthemost
commonlyusedindicatortomeasurecongestion. Accordingto[34],LOSisdefinedasthe
averagepedestrianspaceS(ft2/p,squarefeetperperson),aslistedinthefirstcolumnin
Table1. Assumingarectangularareasurroundingthepedestrian,thedistancebetweenthe
pedestriansisthesquarerootoftheaveragepedestrianspace. Sincethesideofthedistance
andthesideofthevisiblebodypartformaright-angledtriangle,asshowninFigure3,the
percentageofthevisiblebodypcanbecalculatedbasedonEquation(1).
tanδ×D
p = (1)
H
whereδisthecameratiltangle;Distheaveragedistance;Histheheightoftheperson.Since
theheightofeachpedestrianandcameratiltanglecannotbeobtained,inourexperiments,
we assumed an average pedestrian height of 1.70 m and an approximate tilt angle of
45degrees. Thefinalcalculatedvalueoftheimagecroppingpercentagecanbeseenin
Table1.

Sensors2022,22,7429 7of13
Table1.TherelationshipbetweentheLOSandthepercentageofvisiblebodyparts.
LOS Avg.Space(S,ft2/p) Avg.Distance(D,Meter) VisibleBodyParts(P)
A >35 >1.803 Wholebody
B 25–35 1.524–1.803 >90%body
C 15–25 1.180–1.524 70–90%body
Sensors 2022, 22, x FOR PEER REVIEW 7 of 13
D 10–15 0.964–1.180 57–70%body
E 5–10 0.682–0.964 40–57%body
F <5 <0.682 <40%body
FFigiugreu3r.eT h3e. iTdehaeof icdalecuala toinfg cthaelcpeurcleanttaignego ftvhiseib lpeebordcyenpatrat.gIem aogfe svoiusrcieb:lDeu bkeo-dy part. Image source: Duke-MTMC
MTMCdataset.
dataset.
Withthisdataaugmentation,foreachpedestrianimage,wegeneratedsixnewimages,
each representing one level of congestion, which extend the original dataset and were
tan𝛿 × 𝐷
appliedtotrainthedeepneuralnetworks.
𝑝 = (1)
2. Deeplearningarchitecturesforpersonre-ID 𝐻
wh
A
e
S
r
ia
e
m e𝛿se n
i
e
s
u ra
t
l
h
n
e
et w
c
o
a
rk
m
is
e
em
ra
pl o
t
y
i
e
l
d
t
t
a
o
n
de
g
te
l
r
e
m
;
in
D
eif t
i
w
s
o
t
o
h
r
e
m o
a
re
v
p
e
ed
r
e
a
s
g
tri
e
an
d
im
i
a
s
g
t
e
a
s
nce; H is the height of the person.
matchandcanbeassignedthesameID.Thenetworkconsistsofthreeparts: thefirstpart
uSseisndceeep tnheuera hlneeitwgohrkts o(DfN eNasc)hfor pfeeatdureesexttrriaactnio na,tnhedn tchaemseceonrdap tairlttp earfnorgmlse cannot be obtained, in our exper-
feature tracking in the single camera view and calculates the average feature of each
iments, we assumed an average pedestrian height of 1.70 m and an approximate tilt angle
trajectory,andfinally,thelossfunctionisusedtomatchinmultipleviews.
of I4n5th edfiersgtpraerte,tsh.a tTish,thee froibnuastlf ecataulreceuxtlraactteiodn, wveaelvualuea toedf atnhdeco mimparaedgtehr eceropping percentage can be seen in
typesofDNNsforfeatureextraction,asdescribedinrelatedwork.Wechosestate-of-the-art
RTesaNbetl-e50 1[2.1 ],ResNet50-fc512,andResNet50-mid[22]fortheglobalfeatureextraction,
HA-CNN[27]forlocalfeatureextraction,andMLFN[29]fortheattributebasedmodels.
With this data augmentation, for each pedestrian image, we generated six new im-
Beforeapplyingthefeaturesforfinalmatching,weperformedanin-camerafeature
maegrgeinsg,, wehaicchhw arsetpogreensereantettihnegtra joecntoeri esleofveeaclh oIDf incosinnggleecsamtieoranv,i ewwsh, aincdh extend the original dataset and
thencalculatedtheaveragefeaturesofeachtrajectory. Theadvantageofperformingthis
were applied to train the deep neural networks.
step is that, on one hand, the trajectory-based features have proven to be more robust
thanthefeaturesofasinglepedestrianimage,whileontheotherhand,pedestrianre-ID
2. Deep learning architectures for person re-ID
insinglecamerascanalsobeusedforpedestriantrackinginsinglecameraviews,which
hasshowngoodperformanceintheMOTpedestriantrackingbenchmark[35]. Basedon
A Siamese neural network is employed to determine if two or more pedestrian im-
thiswork,first,theboundingboxesofadjacentframesweremergedintotrackletsbythe
Kaughne–sM munkaratscahlg aornithdm cinaans mbaell awsinsdiogwn. Tehden ,thhieer asrcahmicalec lIuDste.r iTnghwea snuesetdwtoork consists of three parts: the first
mergethetrackletsintotrajectories. Finally,theaveragedre-IDfeaturesofthetrajectories
part uses deep neural networks (DNNs) for feature extraction, then the second part per-
werecalculatedforallofthetrajectoriesinallthecameras.
forms feature tracking in the single camera view and calculates the average feature of each
trajectory, and finally, the loss function is used to match in multiple views.
In the first part, that is, the robust feature extraction, we evaluated and compared
three types of DNNs for feature extraction, as described in related work. We chose state-
of-the-art ResNet-50 [21], ResNet50-fc512, and ResNet50-mid [22] for the global feature
extraction, HA-CNN [27] for local feature extraction, and MLFN [29] for the attribute
based models.
Before applying the features for final matching, we performed an in-camera feature
merging, which was to generate the trajectories of each ID in single camera views, and
then calculated the average features of each trajectory. The advantage of performing this
step is that, on one hand, the trajectory-based features have proven to be more robust than
the features of a single pedestrian image, while on the other hand, pedestrian re-ID in
single cameras can also be used for pedestrian tracking in single camera views, which has
shown good performance in the MOT pedestrian tracking benchmark [35]. Based on this
work, first, the bounding boxes of adjacent frames were merged into tracklets by the
Kuhn–Munkras algorithm in a small window. Then, hierarchical clustering was used to
merge the tracklets into trajectories. Finally, the averaged re-ID features of the trajectories
were calculated for all of the trajectories in all the cameras.
In the last part, that is, the matching in disjoint camera views, pairwise and triplet
loss functions were compared. Cross-entropy was used for the pair-wise network, while
triplet loss [20] was used for the triplet network.
3.2.4. O–D Flow Generation
After retrieving all of the matching pedestrians, the location and time information of
the pedestrian at the time it was captured need to be extracted. For the location infor-
mation, the position of the pedestrian in the picture is converted to the position on the
planar map by projection transformation using at least three pairs of reference points in

Sensors2022,22,7429 8of13
Sensors 2022, 22, x FOR PEER REVIEW Inthelastpart,thatis,thematchingindisjointcameraviews,pairwiseandtripletloss 8 of 13
functionswerecompared. Cross-entropywasusedforthepair-wisenetwork,whiletriplet
loss[20]wasusedforthetripletnetwork.
3.2.4. O–DFlowGeneration
the image and the real-world map. Time information can be obtained by naming the
Afterretrievingallofthematchingpedestrians,thelocationandtimeinformationof
fthreapmedeess toriafn thatitsh eimtimaegitew. ascapturedneedtobeextracted.Forthelocationinformation,
thepositionofthepedestrianinthepictureisconvertedtothepositionontheplanarmap
After extracting the location and time information of each pedestrian’s observed
byprojectiontransformationusingatleastthreepairsofreferencepointsintheimageand
point, all of the locations are connected chronologically to generate the pedestrian’s tra-
thereal-worldmap. Timeinformationcanbeobtainedbynamingtheframesofthisimage.
jectoArftyer dexatrtaac.t iInng toherdloecart itoon apnedrtifmoerminf otrhmea tfioonlloofweacihnpge dOes–trDian a’snoablsyersviesd mpoionrt,e efficiently, the points
allofthelocationsareconnectedchronologicallytogeneratethepedestrian’strajectory
were classified as three types including the first point, transition point, and last point, as
data. In order to perform the following O–D analysis more efficiently, the points were
sclhasosiwfiend aisnt hFreigetuyrpees 4in. cTluhdien gptoheinfitrs twpohientr,etr atnhseit iopnepdoeinstt,rainadnl awstpaosi nitd,aesnsthiofwiend first was regarded as
tinhFei gfuirrset4 .pTohienpto. iTnthweh peroeitnhet pwedheestrreia tnhwea psieddenetsifitrediafinr swtwaass irdegeanrdteifdieasdt hleasfitr swt as regarded as the last
point. Thepointwherethepedestrianwasidentifiedlastwasregardedasthelastpoint.
point. Other points where the pedestrian appeared were treated as transition points.
Otherpointswherethepedestrianappearedweretreatedastransitionpoints.
FFiigguurer4e. T4h. eTtrhaeje cttroaryjedcattoarsytru dctautrae osfterauchctpuedrees torifa ne.ach pedestrian.
4. Results
44..1 .RTreasinuinlgtsS trategies
Thenumberofidentitiesinthetrainingandtestsetswerethesame,bothwere702. In
4.1. Training Strategies
thetestingset,oneimageforeachidentityineachcamerawasselectedasthequeryimage
andthTeohthee nriummagbesewr eoref pidlaecendtiintitehse g in all e t r h y.eT threatirnaiinningg apanrdam teetesrts suesetds twoterarien tahlle same, both were 702.
ofthemodelsincludedtheimageheightandwidth(256 × 128),optimiser(AMSGrad),
In the testing set, one image for each identity in each camera was selected as the query
learning rate (0.0003), epoch (60), step size (20 40), train batch size (32), and test batch
ismizea(g10e0 )a. nThde itnhpeu toimthaeger siimzeaagndesep wocehrfeor pthleaHceAd-C iNnN thweer egdaliflfeerryen. t,Twhheic thrwaienreing parameters used to
160×64and300epochs,respectively.
train all of the models included the image height and width (256 × 128), optimiser (AMS-
G4.2r.aMdo)d,e llEevaarlunaitniong rate (0.0003), epoch (60), step size (20 40), train batch size (32), and test
batcIhn osridzeer t(o1e0v0a)lu. aTtehteh einmpoudetl si,mwaegfiene s-tiuznee danthde mepodoeclshf oflolorw tihnge thHeAsta-CndNarNd were different, which
proceduresforallmodelsandreportedthetop-krankingrate. Thetop-krankingrateis
were 160 × 64 and 300 epochs, respectively.
equaltothecorrectmatchingratethattherightmatchappearsinthetop-kpredictions.
Thecumulativematchingcharacteristic(CMC)curveisaprecisioncurvethatistypically
4us.2ed. Mtopordoevli dEevdaeltuecatitoinonor recognitionprecisionforeachrank,fromthetop-1totop-20,
asshowninFigure5.
In order to evaluate the models, we fine-tuned the models following the standard
procedures for all models and reported the top-k ranking rate. The top-k ranking rate is
equal to the correct matching rate that the right match appears in the top-k predictions.
The cumulative matching characteristic (CMC) curve is a precision curve that is typically
used to provide detection or recognition precision for each rank, from the top-1 to top-20,
as shown in Figure 5.

Sensors 2022, 22, x FOR PEER REVIEW 9 of 13
Sensors2022,22,7429 9of13
(a)
(b)
FiguFreig5.uTreh e5C. MThCec CurMveCo fctuhreviem oagf et-hbea siemdamgeet-hboadsseudn mdeertdhioffderse nutncdonegr edstiifofnerleenvet lcs.o(nag)Peastiri-owni sleevels. (a) Pair-
netwworiks.e( bn)eTtwripolrekt.n (ebtw) Torrkip. let network.
Whenevaluatingwhichfeaturesaremorerobust,wefoundthatwhenthecongestion
When evaluating which features are more robust, we found that when the congestion
levelislowandpedestriansareunobscured(maximum10%obscured),forexample,atLOS
level is low and pedestrians are unobscured (maximum 10% obscured), for example, at
AandB,allmodelsshowedsimilarperformanceandthefivecurveswereclose,asshown
LOS A and B, all models showed similar performance and the five curves were close, as
inFigure5. However,whenthecongestionlevelbecamehigherandthepedestrianswere
partsiahlloywoncc ilund Feidgu(1r0e– 350. %Haorweaevocecrl,u wdehde)n,f tohree xcaomngpeles,tLioOnS lCevaenld bDec,athmeep herifgohrmera annced the pedestri-
betwaenesn wtheerdei fpfearretnitamllyo doeclcslbuedgeadn t(o10d–if3fe0r%. O avreeraal lo,cthcelumdoedde)l,s fboars eedxaomngplloeb, aLlOfeSat uCr easnd D, the per-
suchfoasrmReasnNceet 5b0e,tRweseNenet -tfch5e1 2d,iRffeesrNeent5t 0m-moiddeslhso wbeegdabne ttteor dpeifrffeorrm. Oanvceertahlal,n tthhee lmocoaldels based on
featugrleo-baanld faetatrtiuburetes- bsauscedh maos dRelessaNtheitg5h0,L ORSes(fNroemt-fLcO51S2C, tRoeFs)N.Tehti5s0i-smdeidsp istehothweefadc tbetter perfor-
thatthelocalfeature-basedmodelHA-CNNandattribute-basedmodelMLFNarespecifi-
mance than the local feature- and attribute-based models at high LOS (from LOS C to F).
callydesignedmodelsforpedestrianre-ID.Therefore,improvingtheperformanceofthese
This is despite the fact that the local feature-based model HA-CNN and attribute-based
modelsincongestedscenariosshouldbeonepossibledirectionforfutureimprovements.
model MLFN are specifically designed models for pedestrian re-ID. Therefore, improving
the performance of these models in congested scenarios should be one possible direction
for future improvements.
The evaluation of loss functions showed that the performance of ResNet50 is unfa-
vourably affected by the triplet loss function. The ResNet-50 model with cross entropy
performed better than the model with triplet loss, as shown in Table 2. Conversely, other

| Sensors2022,22,7429 |     |     |     |     |     |     |     |     |     | 10of13 |
| ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
The evaluation of loss functions showed that the performance of ResNet50 is un-
favourably affected by the triplet loss function. The ResNet-50 model with cross en-
tropyperformedbetterthanthemodelwithtripletloss,asshowninTable2. Conversely,
other models with triplet loss showed slightly higher precision than the models with
crossentropy.
Table2.Themodelperformanceusingpair-wiseandtripletnetworks.
|            |     |         |     | LOS | LOS | LOS | LOS |     | LOS | LOS |
| ---------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
| Categories |     | Methods |     |     |     |     |     |     |     |     |
|            |     |         |     | A   | B   | C   | D   |     | E   | F   |
Pair-wisenetwork
|     |     | ResNet50 |     | 78.3 | 71.2 | 50.9 | 39.9 |     | 24.0 | 5.9 |
| --- | --- | -------- | --- | ---- | ---- | ---- | ---- | --- | ---- | --- |
Global
|            |     | ResNet-fc512 |     | 81.0 | 75.1 | 61.4 | 44.6 |     | 10.4 | 0.5 |
| ---------- | --- | ------------ | --- | ---- | ---- | ---- | ---- | --- | ---- | --- |
|            |     | ResNet50-mid |     | 81.6 | 74.1 | 59.6 | 44.0 |     | 19.1 | 1.3 |
| Local      |     | HA-CNN       |     | 80.1 | 72.2 | 39.0 | 20.5 |     | 9.7  | 3.6 |
| Attributes |     | MLFN         |     | 81.1 | 69.7 | 36.0 | 14.9 |     | 5.4  | 1.3 |
Tripletnetwork
|     |     | ResNet50 |     | 77.7 | 67.8 | 36.6 | 19.9 |     | 9.6 | 3.2 |
| --- | --- | -------- | --- | ---- | ---- | ---- | ---- | --- | --- | --- |
Global
|            |     | ResNet-fc512 |     | 80.5 | 75.9 | 64.0 | 48.2 |     | 21.8 | 1.9 |
| ---------- | --- | ------------ | --- | ---- | ---- | ---- | ---- | --- | ---- | --- |
|            |     | ResNet50-mid |     | 81.5 | 75.0 | 59.0 | 38.3 |     | 20.6 | 2.4 |
| Local      |     | HA-CNN       |     | 79.7 | 72.2 | 39.0 | 20.5 |     | 9.7  | 3.6 |
| Attributes |     | MLFN         |     | 80.4 | 69.4 | 37.1 | 20.1 |     | 8.6  | 2.4 |
4.3. O–DFlowEstimation
Usingthetransitionpoints,wecoulddeterminewherethepedestrianscamefromand
wheretheywent. InordertogenerateanO–Dtable,thetrajectoriesbetweentheoriginand
destinationwereaggregated. Table3presentsanO–Dtablegeneratedusingtheextracted
transitionpoints. Weobservedthatthetotalinflowandoutflowinthesurveillanceareaof
camera2wererelativelyhigh,exceeding600trips,whilethoseincamera4wererelatively
low,around160trips. Theflowbetweencamera1andcamera2wasmuchhigherthanthat
betweentheothercameras,morethan300. Fromthecameramap,wecaninferthatthe
roadconnectingthesetwocameraviewsisthemostfrequentlyusedaroundthechapel.
Table3.Origin–destination(O–D)table.
Destination
|     |      | Cam1 | Cam2 | Cam3 | Cam4 | Cam5 | Cam6 | Cam7 | Cam8 | Sum |
| --- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | --- |
|     | Cam1 | 0    | 336  | 0    | 0    | 12   | 0    | 4    | 24   | 376 |
|     | Cam2 | 310  | 0    | 166  | 0    | 144  | 0    | 2    | 15   | 637 |
|     | Cam3 | 0    | 158  | 0    | 160  | 38   | 1    | 2    | 0    | 359 |
|     | Cam4 | 0    | 1    | 147  | 0    | 7    | 0    | 0    | 0    | 155 |
Origin
|     | Cam5 | 20  | 151 | 45  | 6   | 0   | 148 | 23  | 9   | 402  |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
|     | Cam6 | 0   | 0   | 0   | 0   | 161 | 0   | 174 | 0   | 335  |
|     | Cam7 | 4   | 0   | 0   | 0   | 38  | 248 | 0   | 155 | 445  |
|     | Cam8 | 113 | 9   | 0   | 0   | 10  | 0   | 213 | 0   | 345  |
|     | Sum  | 443 | 655 | 358 | 166 | 410 | 396 | 418 | 194 | 3040 |
DynamicO–Dflowsoverdifferenttimeperiodscanbevisualisedusingmigrationflow
graphs,asshowninFigure6. Thepedestrians’originsanddestinationsarerepresentedby

Sensors2022,22,7429 11of13
Sensors 2022, 22, x FOR PEER REVIEW thedifferentcolouredsegmentsofcircles. Theestimatedsizeoftheflowisindicatedby 11 of 13
thewidthofthelinklineandcanbereadbythetickmarksontheoutsideofthecircular
segments. Thedirectionofthepedestrianflowisdeterminedbythecolourofthelinkand
thecodingofthecolourattheotherend. Wecanseethattheflowfromcamera1tocamera
within the coverage of camera 2 was the largest, as indicated by the longest arc length.
2increasedinthesecondhalfhour,asindicatedbythelargerwidthofthebluearc. From
Futrhtehfleorwmsocraele, sairnocuen dthteh erecidrc aler,cw leencagnthal bsoecoabmserev sehthoarttethre, tthotea ltofltoawl pweitdheinsttrhieanco fvleorwag ein the cov-
eraogfcea amreeraa o2fw caasmtheerala 7rg reesdt,uasceindd iinca ttehde bsyecthoenldo nhgaelsft haorculre,n agsth i.nFduirctahteerdm obrye ,tshine csehtohreter length
of rtehdea rrecdle nargcth. becameshorter,thetotalpedestrianflowinthecoverageareaofcamera7
reducedinthesecondhalfhour,asindicatedbytheshorterlengthoftheredarc.
(a) (b)
FigFuigruer e6.6 P.Peeddeessttrriiaann OO––DDfl folwowin itnh ethfiers ftihrsatl fhhaoluf rh(oa)uarn (da)t haensdec tohned sheaclof(nbd) ohfatlhfe (vbi)d oeof .the video.
5. Conclusions
5. Conclusions
In this study, we proposed a novel pedestrian O–D estimation framework based
In this study, we proposed a novel pedestrian O–D estimation framework based on
onmulti-camerapedestrianre-identification(re-ID).Combinedwiththeapplicationsin
mutrlatni-scpaomrteirnafr apsetrduecstutrrieamn arnea-gidemenetnitf,icwaetioevna l(uraet-eIdDa)n. dCcoommbpianreedd thweitshta tteh-oef -tahpep-alritcations in
tramnosdpeolsrto finpefrdaessttrriuanctruer-IeD matadnifafegreemntecnont,g ewsteio nevleavleulsa.tTedhe adnatda acuogmmpenatraetdio nthteec hsntiaqtuee-of-the-art
mwodaselasp polfi epdetdoeimstpriraonv erteh-eIDac cautr adciyffienrcernotw cdoendgsecesntiaornio sl.eWveelsb.e lTiehvee tdhaattath aisuwgomrkencatantion tech-
providenewinsightsintoautomatedpedestrianflowestimationandstimulatetheresearch
nique was applied to improve the accuracy in crowded scenarios. We believe that this
onintelligenttransportinfrastructuremanagement.
work can provide new insights into automated pedestrian flow estimation and stimulate
Infuturework,thisresearchwillbecontinuedandextendedinseveralways:
the research on intelligent transport infrastructure management.
(1) Theentirenetworkformulti-viewpedestrianre-IDcanbedesignedinanend-to-end
In future work, this research will be continued and extended in several ways:
fashion. Since the pedestrian detection and the pedestrian re-ID were processed
(1) Thseep eanratitreely nientwthiosrakr tfiocrle m,thuelyti-mvaieywsh paeredtehsetrsiaamn ereb-aIcDk bcoanne bfoer dfeeastiugrneeedx tirna catnio enn, d-to-end
fawshhiiochn.c aSninmceak tehteh peefrdaemsetwriaornk dmeoterecteifofinci eanntdw thheen pperodceesstsreidanon rlein-eID. T wheeerxet rparcotecdessed sep-
arfaetaetluyr eisnc tahnisb earutsiecdlen, othteoynl mytaoyg sehnearraet eththee sbaomune dbiancgkbbooxnoef afopre fdeeastturiraen ,ebxutrtaaclstoion, which
forsubsequentmatching.
can make the framework more efficient when processed online. The extracted fea-
(2) Anadditionalinputchannelcanbeapplied,thatis,thedepthinformationcollectedby
tures can be used not only to generate the bounding box of a pedestrian, but also for
thedepthsensors,andtheinformationintegratedintothecurrentstructure.Thedepth
subsequent matching.
imagecontainsinformationrelatingtothedistanceofthesurfacesofpedestriansfrom
(2) Ana vaidewdpitoioinntafrlo imnpwuhti cchhtahnensekle lceatonn binef oarpmpaltiieodn, atnhdata nisth, rtohpeo mdeeptrtich minefaosurmremateinotns collected
byo ftthhee dpeedpetshtr isaennsscoanrsb, eaenxdtr atchteed i,nwfohricmhahtaivoenb einentepgrroavteendt oinbetom tohree rcoubrursetnthta sntrthuecture. The
deapptphe airmanacgeef ecaotnurteasinesx tirnafcoterdmfraotmionR GreBlacatimnegr atos itnhdei fdfeisretanntccaem oefr taheen vsuirrofnamceesn tos.f pedestri-
(3) State-of-the-artpedestrianre-IDtechniquestaketheboundingboxesofpedestrians
ans from a viewpoint from which the skeleton information and anthropometric
as inputs. Since the background is useless in the pedestrian re-id process, image
measurements of the pedestrians can be extracted, which have been proven to be
segmentationcanbecombinedwithpedestriandetectiontogenerateamoreaccurate
more robust than the appearance features extracted from RGB cameras in different
pedestrianshapeandcompletelyremovethebackground.
camera environments.
(3) State-of-the-art pedestrian re-ID techniques take the bounding boxes of pedestrians
as inputs. Since the background is useless in the pedestrian re-id process, image seg-
mentation can be combined with pedestrian detection to generate a more accurate
pedestrian shape and completely remove the background.
Author Contributions: Conceptualisation, Y.L., M.S. and K.K.; Methodology, Y.L.; Validation, Y.L.;
Formal analysis, Y.L.; Investigation, Y.L., M.S. and K.K.; Data curation, Y.L.; Writing—original draft
preparation, Y.L.; Writing—review and editing, Y.L., M.S., K.K., Y.Z. and Y.J.; Visualisation, Y.L.;
Supervision, M.S. and K.K.; Funding acquisition, Y.L., Y.Z. and Y.J. All authors have read and
agreed to the published version of the manuscript.

Sensors2022,22,7429 12of13
AuthorContributions:Conceptualisation,Y.L.,M.S.andK.K.;Methodology,Y.L.;Validation,Y.L.;
Formalanalysis,Y.L.;Investigation,Y.L.,M.S.andK.K.;Datacuration,Y.L.;Writing—originaldraft
preparation, Y.L.; Writing—reviewandediting, Y.L., M.S., K.K., Y.Z.andY.J.; Visualisation, Y.L.;
Supervision,M.S.andK.K.;Fundingacquisition,Y.L.,Y.Z.andY.J.Allauthorshavereadandagreed
tothepublishedversionofthemanuscript.
Funding:ThisworkwassupportedbyagrantfromStateKeyLaboratoryofResourcesandEnviron-
mentalInformationSystem.
Acknowledgments:Wethanktheanonymousreviewersfortheircarefulreadingofourmanuscript
andtheirmanyinsightfulcommentsandsuggestions.
ConflictsofInterest:Theauthorsdeclarenoconflictofinterest.
References
1. Haghani,M.;Sarvi,M.Simulatingpedestrianflowthroughnarrowexits.Phys.Lett.A2019,383,110–120.[CrossRef]
2. Hnseler,S.F.;Molyneaux,N.A.;Bierlaire,M.Estimationofpedestrianorigin-destinationdemandintrainstations.Transp.Sci.
2017,51,981–997.[CrossRef]
3. Alahi,A.;Ramanathan,V.;Li,F.-F.Socially-AwareLarge-ScaleCrowdForecasting.InProceedingsofthe2014IEEEConference
onComputerVisionandPatternRecognition,Columbus,OH,USA,23–28June2014.
4. Li,Y.;Sarvi,M.;Khoshelham,K.Pedestrianorigin-destinationestimationinemergencyscenarios.InProceedingsofthe20199th
InternationalConferenceonFireScienceandFireProtectionEngineering(ICFSFPE),Chengdu,China,18–20October2019;IEEE:
Piscataway,NJ,USA,2019.
5. Soltsz,T.;Attila,A.;Miklós,B.;Miklós,K.PFSmethodforpedestrianorigin-destinationsurveysofenclosedareas.Transp.Res.
Procedia2017,27,680–687.[CrossRef]
6. Farooq,B.;Beaulieu,A.;Ragab,M.;Ba,V.D.Ubiquitousmonitoringofpedestriandynamics:Exploringwirelessadhocnetwork
ofmulti-sensortechnologies.InProceedingsofthe2015IEEESENSORS,Busan,Korea,1–4November2015.
7. Lesani, A.; Miranda-Moreno, L. Development and Testing of a Real-Time WiFi-Bluetooth System for Pedestrian Network
Monitoring,Classification,andDataExtrapolation.IEEETrans.Intell.Transp.Syst.2018,20,1484–1496.[CrossRef]
8. Pouke,M.;Goncalves,J.;Ferreira,D.;Kostakos,V.Practicalsimulationofvirtualcrowdsusingpointsofinterest.Comput.Environ.
UrbanSyst.2016,57,118–129.[CrossRef]
9. Shlayan,N.;Kurkcu,A.;Ozbay,K.ExploringpedestrianBluetoothandWiFidetectionatpublictransportationterminals. In
Proceedingsofthe2016IEEE19thInternationalConferenceonIntelligentTransportationSystems(ITSC),RiodeJaneiro,Brazil,
1–4November2016.
10. Chen,X.;Wu,S.;Shi,C.;Huang,Y.;Yang,Y.;Ke,R.;Zhao,J.Sensingdatasupportedtrafficflowpredictionviadenoisingschemes
andANN:Acomparison.IEEESens.J.2020,20,14317–14328.[CrossRef]
11. Yang,X.;Yin,H.;Wu,J.;Qu,Y.;Gao,Z.;Tang,T.RecognizingtheCriticalStationsinUrbanRailNetworks:AnAnalysisMethod
BasedontheSmart-CardData.IEEEIntell.Transp.Syst.Mag.2019,11,29–35.[CrossRef]
12. Ma,X.;Xian,Z.;Xin,L.;Wang,X.;Xu,Z.Impactsoffree-floatingbikesharingsystemonpublictransitridership.Transp.Res.Part
DTransp.Environ.2019,76,100–110.[CrossRef]
13. Boltes,M.;Seyfried,A.Collectingpedestriantrajectories.Neurocomputing2013,100,127–133.[CrossRef]
14. Khan,S.D.;Stefania,B.;Saleh,B.;Giuseppe,V.Analyzingcrowdbehaviorinnaturalisticconditions:Identifyingsourcesand
sinksandcharacterizingmainflows.Neurocomputing2016,177,543–563.[CrossRef]
15. Zaki,M.H.;Sayed,T.AutomatedAnalysisofPedestrianGroupBehaviorinUrbanSettings.IEEETrans.Intell.Transp.Syst.2017,
19,1880–1889.[CrossRef]
16. Lui,A.K.-F.;Chan,Y.-H.;Leung,M.-F.ModellingofDestinationsforData-drivenPedestrianTrajectoryPredictioninPublic
Buildings.InProceedingsofthe2021IEEEInternationalConferenceonBigData(BigData),Orlando,FL,USA,15–18December
2021;IEEE:Piscataway,NJ,USA,2019.
17. Widhalm,P.;Brandle,N.LearningMajorPedestrianFlowsinCrowdedScenes.InProceedingsofthe201020thInternational
ConferenceonPatternRecognition,Istanbul,Turkey,23–26August2010.
18. Zheng,L.;Yang,Y.;Hauptmann,A.G.Personre-identification:Past,presentandfuture.arXiv2016,arXiv:1610.02984.
19. Yang, L.; Jin, R.DistanceMetricLearning: AComprehensiveSurvey; MichiganStateUniversity: EastLansing, MI,USA,2006;
Volume2,p.4.
20. Hermans,A.;Beyer,L.;Leibe,B.Indefenseofthetripletlossforpersonre-identification.arXiv2017,arXiv:1703.07737.
21. He,K.; Zhang,X.; Ren,S.; Sun,J.Deepresiduallearningforimagerecognition. InProceedingsoftheIEEEConferenceon
ComputerVisionandPatternRecognition,LasVegas,NV,USA,27–30June2016.
22. Yu,Q.;Chang,X.;Song,Y.;Xiang,T.;Hospedales,T.M.TheDevilisintheMiddle: ExploitingMid-levelRepresentationsfor
Cross-DomainInstanceMatching.arXiv2017,arXiv:1711.08106.
23. Bai, X.; Yang, M.; Huang, T.; Dou, Z.; Yu, R.; Xu, Y. Deep-Person: Learning Discriminative Deep Features for Person Re-
Identification.arXiv2017,arXiv:1711.10658.[CrossRef]

Sensors2022,22,7429 13of13
24. Sun,Y.;Zheng,L.;Yang,Y.;Tian,Q.;Wang,S.Beyondpartmodels: Personretrievalwithrefinedpartpooling(andastrong
convolutionalbaseline). InProceedingsoftheEuropeanConferenceonComputerVision(ECCV),Munich,Germany,8–14
September2018.
25. Suh,Y.;Wang,J.;Tang,S.;Mei,T.;Lee,K.M.Part-AlignedBilinearRepresentationsforPersonRe-identification. arXiv2018,
arXiv:1804.07094.
26. Kalayeh,M.M.;Basaran,E.;Gokmen,M.;Kamasak,M.E.;Shah,M.HumanSemanticParsingforPersonRe-identification.In
ProceedingsoftheIEEEConferenceonComputerVisionandPatternRecognition,SaltLakeCity,UT,USA,18–23June2018.
27. Li,W.;Zhu,X.;Gong,S.Harmoniousattentionnetworkforpersonre-identification.InProceedingsoftheComputerVisionand
PatternRecognitionConference(CVPR),SaltLakeCity,UT,USA,18–23June2018.
28. Si,J.;Zhang,H.;Li,C.-G.;Kuen,J.;Kong,X.;Kot,A.C.;Wan,G.DualAttentionMatchingNetworkforContext-AwareFeature
SequencebasedPersonRe-Identification.InProceedingsoftheConferenceonComputerVisionandPatternRecognition(CVPR),
SaltLakeCity,UT,USA,18–23June2018.
29. Chang,X.;Hospedales,T.M.;Xiang,T.Multi-levelfactorisationnetforpersonre-identification.InProceedingsoftheConference
onComputerVisionandPatternRecognition(CVPR),SaltLakeCity,UT,USA,18–23June2018.
30. Ristani,E.;Solera,F.;Zou,R.S.;Cucchiara,R.;Tomasi,C.PerformanceMeasuresandaDataSetforMulti-Target,Multi-Camera
Tracking.InProceedingsoftheEuropeanConferenceonComputerVisionWorkshoponBenchmarkingMulti-TargetTracking,
Amsterdam,TheNetherlands,8–16October2016.
31. Hassen, Y.H.; Ayedi, W.; Ouni, T.; Jallouli, M. Multi-shot person re-identification approach based key frame selection. In
Proceedings of the Eighth International Conference on Machine Vision (ICMV 2015), Tokyo, Japan, 18–22 May 2015; SPIE:
Bellingham,WA,USA,2015.
32. Gao, C.; Wang, J.; Liu, L.; Yu, J.; Sang, N. Superpixel-Based Temporally Aligned Representation for Video-Based Person
Re-Identification.Sensors2019,19,3861.[CrossRef]
33. Felzenszwalb,P.;McAllester,D.;Ramanan,D.Adiscriminativelytrained,multiscale,deformablepartmodel.InProceedingsof
the2008IEEEComputerSocietyConferenceonComputerVisionandPatternRecognition(CVPR2008),Anchorage,AK,USA,
24–26June2008.
34. Fruin,J.J.PedestrianPlanningandDesign.Ph.D.Thesis,TheUniversityofMichigan,AnnArbor,MI,USA,1971.
35. Zhang, Z.; Wu, J.; Zhang, X.; Zhang, C.Multi-target, multi-cameratrackingbyhierarchicalclustering: Recentprogresson
DukeMTMCProject.arXiv2017,arXiv:1712.09531.