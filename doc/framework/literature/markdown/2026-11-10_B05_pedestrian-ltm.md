Dynamic Pedestrian Traffic Assignment with Link Transmission
Model for Bidirectional Sidewalk Networks
TanaponLilasathapornkita, MeeadSaberia,∗
aResearchCentreforIntegratedTransportInnovation(rCITI),SchoolofCivilandEnvironmentalEngineering,UniversityofNewSouthWales,
Sydney,NSW,Australia
ARTICLE INFO ABSTRACT
Keywords: Planningassessmentoftheurbanwalkinginfrastructurerequiresappropriatemethodologiesthat
Bidirectionalpedestrianflow cancapturethetime-dependentanduniquemicroscopiccharacteristicsofbidirectionalpedes-
Dynamicnetworkloading trianflow. Inthispaper,wedevelopasimulation-baseddynamicpedestriantrafficassignment
Linktransmissionmodel (DPTA)modelspecificallyformulatedforwalkingnetworks(e.g.sidewalks)withbidirectional
Dynamicuserequilibrium links. Themodelconsistsofadynamicuserequilibrium(DUE)basedroutechoiceandalink
transmissionmodel(LTM)fornetworkloading. TheformulatedDUEadoptsapedestrianvol-
umedelayfunction(pVDF)takingintoaccountthepropertiesofbidirectionalpedestrianstreams
suchasself-organization. TheadoptedLTMusesathree-dimensionaltriangularbidirectional
fundamentaldiagramaswellasageneralizedfirst-ordernodemodel. Theapplicabilityand
validityofthemodelisdemonstratedinhypotheticalsmallnetworksaswellasareal-world
large-scalenetworkofsidewalksinSydney. Themodelsuccessfullyreplicatesformationand
propagationofshockwavesinwalkingcorridorsandnetworksduetobidirectionaleffects.
1. Introduction
Potentialhealthandsocietalbenefitsofactivetransportationarebecomingmoreacknowledged. Manycitiesaround
the world are increasing their investment in walking infrastructure. However, overcrowded footpaths in some cities
duringpeakhourscreatepotentialsafetyrisksandincreasedelaysforpedestrians. Investmentinwalkinginfrastructure
isoftenmadeonanadhocmannerrarelysupportedbystrategiclarge-scalepedestriannetworkmodelssimilartowhat
iscommonlyusedforanalysisofvehiculartrafficsystems.
Urbanfootpathsorsidewalkscanbeviewedasanetworkofbidirectionalpedestrianlinks. Severalstudiesinthe
pasthavealreadyinvestigatedthebidirectionalcrowddynamicsusingthefundamentalrelationshipbetweenflowand
density (Seyfried et al. 2005, Zhang et al. 2012, Hänseler et al. 2014, Cao et al. 2017, Hänseler et al. 2017, Saberi
andMahmassani2014,Saberi,Aghabayk,andSobhani2015). Despiteitssignificanceandpracticalrelevance,very
littleefforthasbeenputintounderstandingandmodelingthenetwork-wideimpactofpedestriantrafficintheurban
contextforplanningapplications. Thisstudyaimstodevelopasimulation-baseddynamicpedestriantrafficassignment
(DPTA)frameworktomodellarge-scalefootpathorsidewalknetworks.
Researchonpedestrianflowmodelinganddynamicshasgrowninseveraldirectionsinthepastfewdecadesinclud-
ingdevelopmentofnovelapproachesinmicroscopicmodeling(Løvås1994,HelbingandMolnar1995,?,Moussaïd
et al. 2010, Huang et al. 2017, Tao and Dong 2017, Shahhoseini, Sarvi, and Saberi 2018), mesoscopic modeling
(Xiong et al. 2010, Cristiani, Piccoli, and Tosin 2011, Tordeux et al. 2018), and macroscopic simulation (Hughes
2002, Colombo, Garavello, and Lécureux-Mercier 2011, Schwandt, Huth, and Bärwolff 2013, Hoogendoorn et al.
2015,Hänseleretal.2017,Hoogendoornetal.2018,Taherifaretal.2019,AghamohammadiandLaval2020,Mous-
taidandFlötteröd2021,Molyneaux,Scarinci,andBierlaire2021). Foradetailedreviewoftheliteratureonpedestrian
crowddatacollectionandempiricalinsights,see(HaghaniandSarvi2018,Haghani2020a,b).
Simulation-baseddynamictrafficassignment(DTA)modelsareusedastoolstoprovideestimatesoftrafficcon-
ditionsfortransportationoperationsapplicationsandareincreasinglyappliedinstrategictransportationplanningto
support decision making of infrastructure investments. Two main reasons that have led to increasing popularity of
DTAdevelopmentsinpracticeinthepastfewdecadesareasfollows. Firstly,thestatictrafficassignmentmodeldoes
not sufficiently capture congestion dynamics in the network including oversaturation, formation of physical queues,
spillbacks, and shockwaves (Raadsen, Bliemer, and Bell 2016, Bliemer and Raadsen 2019). In a previous study by
Lilasathapornkit et al. (2020), a static traffic assignment modeling framework with bidirectional link performance
functionsisalreadyproposed. Secondly,implementationofasub-dailytrafficmodelrequiresanticipationofspatial
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page1of23
4202
raM
92
]CO.htam[
1v07100.4042:viXra

T. Lilasathapornkit et al.
and temporal changes in traffic conditions that could result in re-routing or traffic accumulation in certain areas of
thenetwork(Melsonetal.2018). Simulation-basedDTAmodelscapturetheessentialdynamicpropertiesoftraffic
flowincludingplannedinterruptionssuchassignalcontrol(ZhuandUkkusuri2015)orunplanneddisruptionssuch
ascapacityreductionduetoincidents(HeandLiu2012,Nogaletal.2016). Alargebodyofresearchalreadyexists
that looks into increasing the efficiency and accuracy of traffic simulation models in large-scale networks while re-
tainingthemostessentialcharacteristicsoftrafficflow(SaeedmaneshandGeroliminis2017,Yildirimoglu,Sirmatel,
andGeroliminis2018,BatistaandLeclercq2019,Han, Eve, andFriesz2019). AghamohammadiandLaval(2020)
providesacomprehensiveliteraturereviewonDTAmodelingforbothpedestriansandvehicles. Inthisstudy,webuild
upontherichliteratureofsimulation-basedDTAanddevelopthefirstdynamicsidewalknetworkmodelthattakesinto
accountthemicroscopicbehaviourofbidirectionalpedestriantrafficflowsuchasself-organization.
Network traffic user equilibrium (UE) problem can be formulated as Variational Inequality (VI) in the context
of static traffic assignment (Dafermos 1980) and dynamic networks (Friesz et al. 1993, Ran, Hall, and Boyce 1996,
Bliemer 2001, Friesz et al. 2011, Gentile 2016). However, the main difficulty with the analytical DTA approach is
addingrealistictrafficdynamicstoanalreadysophisticatedformulation. Reproducingtheformation,propagation,and
dissipationofphysicalqueuesacrossmultiplelinksarenotatrivialtask. TheseminalLWRmodelusesthekinematic
wave theory to address this limitation (Lighthill and Whitham 1955, Richards 1956). To solve the LWR problem,
Daganzo(1994,1995a)proposedthecelltransmissionmodel(CTM)thatdiscreticizestimeandspaceandprovides
approximatesolutions. AfewyearslaterYperman,Logghe,andImmers(2005)proposedthelinktransmissionmodel
(LTM)thatdiscriticizestimeandlinkboundaryconditionsbasedonNewell’ssimplifiedformulationofkinematicwave
theory (Newell 1993). LTM often yields a more accurate solution than CTM with the same time-step size and less
computationalcost(Jin2015). Duringthepastdecade,LTMhasbecomeanincreasinglypopularmodelfordynamic
networkloading(DNL)(Gentileetal.2010,Himpe,Corthout,andTampère2016,Raadsen,Bliemer,andBell2016,
Chakraborty et al. 2018, Bliemer and Raadsen 2019, Raadsen and Bliemer 2019). In this study, we adopt a similar
LTMapproachandintegrateitintoasimulation-basedDTAtomodelfootpathnetworkswithbidirectionallinks.
The main contributions of this study are as follows: (i) We formulate a DUE problem that adopts a travel cost
function appropriate for bidirectional pedestrian streams calibrated with data from controlled experiments; (ii) We
propose and calibrate new bidirectional three-dimensional pedestrian fundamental diagrams for traffic assignment
applications; (iii) We also propose a new node model to accommodate for the bidirectional pedestrian flows within
the LTM; (iv) We demonstrate the applicability and validity of the model in both small and large-scale pedestrian
networks. The paper provides a balance between mathematical rigor on one hand and realism on the other. The
proposed pedestrian simulation-based DTA framework adopts the classical DUE with flow-based cost functions for
the route choice model and the LTM for DNL. To the best knowledge of the authors, this is the first study in the
literaturethatpresentsalarge-scaleLTM-basedDPTAmodelforbidirectionalsidewalknetworks.
Theremainderofthepaperisorganizedasfollows. AreviewoftheliteratureonroutechoicemodelsandDNL
isprovidedinSection2.1andSection2.2. Section3presentsthenumericalresultsincludingasmallgridnetwork,
alongcorridorandalarge-scalesidewalknetworkofSydney. Section4summarizesthecontributionsandsuggests
futureresearchdirections.
2. Methodology
A DTA model consists of two general components: the route choice model and the DNL. In the following, we
describethemethodologicaldetailsofbothcomponentsinourdevelopedapproachasillustratedinFigure1.
2.1. Routechoicemodel
Linktraveltimesvaryovertimedependingontheprevailingtrafficconditions. Linktraveltimescanbeestimated
based on link inflow (Jang, Ran, and Choi 2005, Bliemer and Bovy 2003, Gentile 2016), occupancy (Lo and Szeto
2002, Daganzo 1995b), or horizontal difference between cumulative counts (Tong and Wong 2000, Nie and Zhang
2010, Friesz et al. 2013). In this study, we will use an inflow based link travel time function extended from our
previousworkonpedestrianvolumedelayfunctions(Lilasathapornkitetal.2020).
IntheearlyDTAmodels,equilibriumconditionswereoftenbasedoninstantaneouspathcost(Frieszetal.1993)as
instatictrafficassignmentmodels. However,morerecentimplementationsofDTAoftenincludeexperiencedpathcost
instead(Chiuetal.2011). Inthisstudy,travellersareassumedtohaveaperfectknowledgeofthenetworkincluding
currenttravelcosts(instantaneouspathcost), butdonothavetheknowledgeoftheiractualtravelcost(experienced
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 2 of 23

T. Lilasathapornkit et al.
Figure 1: An overview of the proposed DPTA model.
pathcost). Assignmentoftrafficbasedoninstantaneousroutetraveltimesisnotnecessarilyincorrect,butitisunder
assumptionthattravellersdecidetotaketheshortestrouteusingpre-triptravelinformation(Ran,Boyce,andLeBlanc
1993,Chiuetal.2011,ChenandRakha2014,YildirimogluandGeroliminis2013).
ADUEalgorithmiterativelyupdatesroutechoicesovertheentirenetworkuntilallusersgoingfromorigin𝑟to
destination𝑠attime𝑡sharethesameminimalexpectedtraveltime. SolvingDUEwithcontinuoustimevariablemay
notbepracticalinlarge-scalenetworks,sodiscretetimeformulationisoftenutilized(ChenandHsueh1998,Bliemer
and Bovy 2003). Yperman, Logghe, and Immers (2005) introduced the first LTM based on a simplified kinematic
wave theory with a discrete time. Several studies in the past aimed to reduce LTM computation time by proposing
efficientiterativealgorithms(Himpe,Corthout,andTampère2016),event-basedalgorithms(Raadsen,Bliemer,and
Bell2016),andcontinuousalgorithms(Han,Piccoli,andSzeto2016,Gentile2016,RaadsenandBliemer2019). In
thisstudy,weuseadiscrete-timeapproach.
Building upon the Wardop’s first principle (Wardrop 1952), we use the DUE condition in which travelers route
choiceisbasedontheminimuminstantaneousroutecosts. However,theDNL,aswillbedescribedlaterinthepaper,
estimateslinkandroutetraveltimesbasedonatriangularfundamentaldiagramthatestimatestheactual(experienced)
route travel costs. The two route travel time estimates are expected to be highly correlated as shown later in the
numericalexperimentssectionofthepaper.
2.1.1. DynamicUserEquilibrium.
Let𝐺 = (𝑁,𝐴)bethedirectedgraphconsistingofnodes𝑁 andlinks𝐴. Letcbethevectoroflinktraveltime
functions,ubethevectoroflinkflows,𝑢̄bethevectorofoptimizedlinkflow,𝑆 beasetoffeasiblelinkflowpatterns,
𝐾 bea setof discretedepartingtime instants, 𝑇 bea setof discretetimeinstants, 𝑢 bethe pedestrianflow onlink
𝑎
𝑎∈𝐴,𝑁 beasetofnodes,Π denotesthesetofpathsconnectingODpair(𝑟,𝑠)∈𝑊. Let𝑐 (𝑢 )bethewalking
𝑟𝑠 𝑎,𝑡 𝑎,𝑡
traveltimeonlink𝑎 ∈ 𝐴asafunctionofthelinkflow𝑢 attimeinstancet,𝑐𝑟𝑠 bethepathtraveltimeonpath𝑝at
𝑎,𝑡 𝑝,𝑘
thedeparturetime𝑘∈𝐾,𝛿𝑟𝑠 bethelink-pathincidencematrixattime𝑡,𝑓𝑟𝑠betheflowonpath𝑝atthedeparture
𝑎,𝑝,𝑘,𝑡 𝑘
time𝑘connectinganODpair(𝑟,𝑠) ∈ 𝑊,and𝑞𝑟𝑠 bethetraveldemandbetweenODpair(𝑟,𝑠)atthedeparturetime
𝑘
𝑘. Wardrop (1952)’s first principle states that at UE, no traveler has any incentive to unilaterally change its route.
Therefore, the traffic assignment problem (TAP) can be formulated as a variational inequality problem VI(c,S) that
findstheoptimallinkflows𝑢̄asexpressedinEquation(1).
c(𝑢̄)(u−𝑢̄)≥0 ∀u,𝑢̄ ∈𝑆 (1a)
∑ ∑ ∑ ∑
subjectto: 𝑢 = 𝛿𝑟𝑠 𝑓𝑟𝑠 ∀𝑎∈𝐴,∀𝑡∈𝑇 (1b)
𝑎,𝑡 𝑎,𝑝,𝑘,𝑡 𝑝,𝑘
𝑟∈𝑁𝑠∈𝑁𝑝∈Π𝑟𝑠 𝑘∈𝐾
∑
𝑓𝑟𝑠 =𝑞𝑟𝑠 ∀(𝑟,𝑠)∈𝑊,∀𝑘∈𝐾 (1c)
𝑝,𝑘 𝑘
𝑝∈Π𝑟𝑠
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 3 of 23

|     |     |     |     | T. Lilasathapornkit |     | et  | al.           |     |       |      |
| --- | --- | --- | --- | ------------------- | --- | --- | ------------- | --- | ----- | ---- |
|     |     | 𝑓𝑟𝑠 | ≥0  |                     |     |     | ∀(𝑟,𝑠)∈𝑊,∀𝑝∈Π |     | ,∀𝑘∈𝐾 | (1d) |
|     |     | 𝑝,𝑘 |     |                     |     |     |               |     | 𝑟𝑠    |      |
∑∑
|     |     | 𝑐𝑟𝑠 | = 𝑐 | 𝛿𝑟𝑠     |     |     | ∀𝑝∈Π | ,∀𝑘∈𝐾 |     | (1e) |
| --- | --- | --- | --- | ------- | --- | --- | ---- | ----- | --- | ---- |
|     |     | 𝑝,𝑘 | 𝑎,𝑡 | 𝑎,𝑝,𝑘,𝑡 |     |     |      | 𝑟𝑠    |     |      |
𝑎∈𝐴𝑡∈𝑇
2.1.2. Linktraveltimefunction
Here,weuseourpreviouslydevelopedpedestrianvolumedelayfunction(pVDF)inLilasathapornkitetal.(2020).
Considerapairoflink𝑎,𝑎′ ∈𝐴thatbelongstothesamebidirectionalstream. Let𝜏 denotesthefreeflowtraveltime
𝑎
oflink𝑎,𝐶 denotesthecapacityoflink𝑎,and𝛼and𝛽 bemodelparameters. Wedenote
𝑎
|         |      | (   | (𝑢  | )𝛽 ) |     |     |     |       |         |     |
| ------- | ---- | --- | --- | ---- | --- | --- | --- | ----- | ------- | --- |
| (       | )    |     | +𝑢  |      |     |     |     |       |         |     |
| 𝑐 𝑢 ,𝑢  | =𝜏   | 1+𝛼 | 𝑎,𝑡 | 𝑎′,𝑡 |     |     |     | ∀𝑎,𝑎′ | ∈𝐴,∀𝑡∈𝑇 | (2) |
| 𝑎,𝑡 𝑎,𝑡 | 𝑎′,𝑡 | 𝑎   |     |      |     |     |     |       |         |     |
𝐶
𝑎
the deterministic symmetric pVDF of link 𝑎 ∈ 𝐴 for time 𝑡 ∈ 𝑇. Equation (2) represents a pVDF with symmetric
linkinteractionsthatisextendedfromthewell-knownBPRfunctionwith𝛼 representingtheratiooftraveltimeper
unit distance at practical capacity to that at free flow while 𝛽 determines how fast the average travel time increases
from free-flow to congested conditions. Links from both directions of the same bidirectional stream have identical
traveltimes. Equation(2)alsoimpliesthatflowsfromeitherdirectionshaveequivalentimpactontraveltimeofboth
directions.
WealsoconsideranasymmetricpVDFasfollowswhere𝛼,𝛽,𝜇,𝜂 ,𝜆 ,𝜂 ,and𝜆 arethemodelparameters. We
|     |     |     |     |     |     |     | 𝑟 𝑟 | 𝑐 𝑐 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
denote
|              |     |      |             |     | (𝑢   | )2        | (𝑢      | )2    |         |     |
| ------------ | --- | ---- | ----------- | --- | ---- | --------- | ------- | ----- | ------- | --- |
|              |     | ( (𝑢 | 𝑎,𝑡 +𝑢 𝑎′,𝑡 | )𝛽) | 𝜂    | 𝑎 ,𝑡−𝜆 +𝜂 | 𝑎′ ,𝑡−𝜆 |       |         |     |
| 𝑐 (𝑢 ,𝑢      | )=𝜏 | 1+𝛼  |             | +𝜏  | 𝜇e 𝑟 | 𝐶 𝑟       | 𝑐 𝐶 𝑐   | ∀𝑎,𝑎′ | ∈𝐴,∀𝑡∈𝑇 | (3) |
| 𝑎,𝑡 𝑎,𝑡 𝑎′,𝑡 |     | 𝑎    |             |     | 𝑎    | 𝑎         | 𝑎       |       |         |     |
𝐶
𝑎
thedeterministicasymmetricpVDFoflink𝑎∈𝐴fortime𝑡∈𝑇.
ThefirstterminEquation(3)isthesameasthatinEquation(2). Thesecondterm,referredtoasthebidirectional
certainvalue(𝜂
term, captures thebidirectional pedestrianflow inwhichas pedestrianflows getcloser toa 𝑟 forthe
reference direction and 𝜂 for the counter direction), the travel time substantially increases. The bidirectional term
𝑐
becomesnegligiblewhenflowsarefurtherawayfromthesevalues(𝜂 and𝜂 ). Thetermconsistsoffiveparameters.
|     |     |     |     |     |     |     | 𝑟 𝑐 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
𝜇determinesthemagnitudeofthebidirectionalimpactforthebalancedflows. 𝜂 and𝜂 determinetherangeofflows
|     |     |     |     |     |     |     |     | 𝑟   | 𝑐   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
that exhibit bidirectional impact by regulating the width of a bell-shaped curve base. 𝜆 and 𝜆 determine the flow
|     |     |     |     |     |     |     |     |     | 𝑟 𝑐 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ratiosthathavethehighestcongestionlevelinthestream. Inthisstudy,weusetheproposedlinktraveltimefunctions
inLilasathapornkitetal.(2020)asthecostfunctionsintheroutechoicemodel. Theestimatedtraveltimeistreatedas
apre-tripexpectedtraveltimeusedtofindtheDUE.
2.1.3. Turningfraction
The distribution of flows from incoming links toward outgoing links is obtained from the total turning fraction.
Let𝜙𝑛 betheturningfractionfromincominglink𝑖towardoutgoinglink𝑗 throughnode𝑛∈𝑁. Wedenote
𝑖𝑗
| 0≤𝜙𝑛 ≤1, |     |     |     |     |     | ∀𝑖,𝑗 | ∈𝐴,∀𝑛∈𝑁 |     |     | (4a) |
| -------- | --- | --- | --- | --- | --- | ---- | ------- | --- | --- | ---- |
𝑖𝑗
∑
| 𝜙𝑛 =1, |     |     |     |     |     | ∀𝑖∈𝐴,∀𝑛∈𝑁 |     |     |     | (4b) |
| ------ | --- | --- | --- | --- | --- | --------- | --- | --- | --- | ---- |
𝑖𝑗
𝑗
WederivetheturningfractionsfromtheoutputoftheDUEbyconvertingallrouteflowstowardthesamedestination
intoasetofturningfractionsateachtimeinstant. Forexampleifwehave3originsand2destinations,2setsofturning
fractionswillbedetermined.
2.2. Dynamicnetworkloading
AfirstorderDNLmodelconsistsofalinkmodelandanodemodeloftenbasedonkinematicwavetheory(Lighthill
and Whitham 1955, Richards 1956) in which vehicles are represented as flows that propagate in the network. The
link model defines flow propagation within each link boundary while the node model regulates how upstream links
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 4 of 23

T. Lilasathapornkit et al.
distributeflowstowarddownstreamlinksateachnode. Here,weproposeapedestriantriangularfundamentaldiagram
thatcapturesbidirectionalinteractionsinwalkingstreams. TheDNLmodelloadsusersintoassociatedroutesthough
thenetworkfromtheoriginnodestowardsthedestinationnodes. WeuseLTMasourDNLmodelduetoitscalculation
efficiency(Yperman,Logghe,andImmers2005). LTMconsistsoftheflowmodelwhichfollowsamodifiedkinematic
wave theory (Newell 1993) and the node model that utilizes route choice to depict flow propagation throughout the
network. Networkusersmayencounteradifferentexperiencedtraveltimethantheexpectedtraveltimeasaresultof
theDNL.Ifmorethanonedestinationarepresent,amulti-commodityDNLisutilized.
Twomaincausescouldcreateapedestriantrafficshockwave. First,areductioninthelinkwidthleadstoreduction
inlinkcapacityandasaresult,ashockwaveforms. Infreewaytraffic,asuddencapacitydropmayleadtoshockwave
formation(WuandLiu2011). Similarlyashockwavecanemergeinunidirectionalpedestriantrafficaswell(Helbing
andMolnar1995,Zhangetal.2013). Inthisstudy,shockwavespeedisconstantanddoesnotvarybasedonthefree
flowspeed.
Secondly,pedestrianflowfromonedirectiondecreasestheeffectivecapacityoftheotherdirection. Thisphenom-
enaisn’tyetfullyunderstoodandhasonlybeenexploredinafewpaststudies(Zhang2015,Feliciani,Murakami,and
Nishinari2018,Fujitaetal.2019).
2.2.1. LinkModel
Long,Gao,andSzeto(2011)proposedlinktraveltimefunctionsthatareflowdependentaseitherastepfunctionor
alinearinterpolationfunction. Thefunction,however,doesnotcapturethespillbackeffect. Analternativeisusingthe
fundamentalrelationshipbetweenflowanddensity. FlötterödandLämmel(2015)proposedapedestrianbidirecional
fundamental diagram that was calibrated with empirical data. The fundamental diagram proposed by Flötteröd and
Lämmel(2015)providesagoodrepresentationofpedestrianbidirectionaldynamics. However, itcannotbeusedin
the original LTM framework (Yperman, Logghe, and Immers 2005, Yperman, Tampere, and Immers 2007) as the
originalLTMrequiresatriangularfundamentaldiagram(Newell1993)tokeeptrackofthetrafficstate. Severallater
studies extended the LTM formulations with piece-wise linear and concave FDs (Yperman, Tampere, and Immers
2007, Gentile et al. 2010, van der Gun, Pel, and van Arem 2017, Bliemer and Raadsen 2019, Raadsen and Bliemer
2019).
Here,weuseatriangularFDandproposesathree-dimensionalextensiontobidirectionalpedestrianstreamssimilar
towhatwaspreviouslyproposedinFlötterödandLämmel(2015). TheproposedtriangularbidirectionalFDcanbe
constructedfromfreeflowspeed𝑣 ,shockwavespeed𝜔,andjamdensity𝑘 asexpressedinEquation(5)-(9). The
𝑓 𝑗
densityratio𝜌 representstheratioofthedensityofthereferencedirectionoverthedensityoftheoppositedirectionin
𝑎
abidirectionalstream. Theeffectivejamdensity𝑘̂ representsthepracticaljamdensityofthereferencedirection
𝑗𝑎𝑚,𝑎
consideringthedensityfromtheoppositedirection. Similarly,theeffectivefreeflowspeed𝑣̂ representsthefreeflow
𝑓,𝑎
speedconsideringthebidirectionalityeffects. Considerapairoflinks𝑎,𝑎′ ∈𝐴whichbelongtothesamebidirectional
stream. Let𝑘 and𝑘 bedensityoflink𝑎and𝑎′,respectively. Let𝜌 bethedensityratioexpressedas
𝑎 𝑎′ 𝑎
𝑘
𝜌 = 𝑎 (5)
𝑎 𝑘 +𝑘
𝑎 𝑎′
Let𝑘̂ betheeffectivejamdensitywhichisproportionaltodensityratioandcanbedefinedas
𝑗𝑎𝑚,𝑎
𝑘̂ =𝜌 𝑘 (6)
𝑗,𝑎 𝑎 𝑗,𝑎
Let𝑘 bethecriticaldensitydefinedas
𝑐,𝑎
𝑘̂ 𝜔
𝑗,𝑎 𝑎
𝑘 = (7)
𝑐,𝑎 𝑣̂ +𝜔
𝑓,𝑎 𝑎
where𝜔 denotestheshockwavespeedoflink𝑎and𝑣̂ denotestheeffectivefreeflowspeedoflink𝑎thatcanbe
𝑎 𝑓,𝑎
definedindifferentwaysas
𝑣
𝑓,𝑎
𝑣̂ = (8a)
𝑓,𝑎 e1−𝜌
𝑎
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 5 of 23

T. Lilasathapornkit et al.
𝑣̂ =𝜌𝛾𝑣 (8b)
𝑓,𝑎 𝑎 𝑓,𝑎
where𝑣 denotesthefreeflowspeedoflink𝑎,𝛾denotesthemodelparameterforcalibration. Equation(8a)expresses
𝑓,𝑎
therelationshipbetweendensityratioandfreeflowspeedasalogisticfunctionwhileEquation(8b)expressesthere-
lationshipasapowerfunction. Thedensityratiodecreasesifthenumberofpedestriansfromthedirectionofinterest
decreasesorthenumberofpedestriansfromtheoppositedirectionincreases. Asdensityratioreduces,effectivespeed
becomes slower which is reflected in Equation (8). However, for unidirectional flows, the effective speed would be
identicalwithfreeflowspeedandbothEquation(8a)andEquation(8b)wouldbeequivalent. Thereductioninspeed
suggeststhatpedestriansexperiencealowermanoeuvrabilityandfreedomtomoveashighernumberofpedestrians
flow from the opposite direction. In this study, we assume that the shockwave speed remains constant independent
ofthedensityratio. Figure2providesacomparisonbetweentheFDproposedbyFlötterödandLämmel(2015)and
the proposed three dimensional triangular bidirectional FD in this study for use in the LTM. The three-dimensional
triangularbidirectionalFDsarecalibratedusingpedestriantrajectorydatafromasetofcontrolledbidirectionalexper-
iments(Zhangetal.2012,BoltesandSeyfried2013)withupto350participants. Pedestriantrafficdensityandflow
measurementsarethenestimatedusingextendedEdie’sdefinitionstothree-dimensionaltime-spacediagrams(Saberi
andMahmassani2014).
An upstream link boundary can either be at free flow state or congested state, implying either hypocritical or
hypercriticalflowstateinthefundamentaldiagram. Basedonthetrafficflowfundamentalidentity𝑞 =𝑣𝑘,weexpress
flowanddensityrelationshipasfollows
𝑞 (𝑘 )=𝑣̂ 𝑘 if𝑘 ≤𝑘 (9a)
𝑎 𝑎 𝑓,𝑎 𝑎 𝑎 𝑐,𝑎
𝑞 (𝑘 )=𝜔 (𝑘̂ −𝑘 ) if𝑘 >𝑘 (9b)
𝑎 𝑎 𝑎 𝑗𝑎𝑚,𝑎 𝑎 𝑎 𝑐,𝑎
The logistic function has its capacity closer to the capacity in Flötteröd and Lämmel (2015) FD, while the power
functionhasacloserjamdensity. Itismoreimportanttohaveaclosercapacitythanjamdensitysinceashockwave
occurrenceislesscommonthanacapacitatedflow. Thejamdensityisutilizedlessfrequentlythansendingflowisat
itscapacity. So,wedecidedtousethelogisticfunctioninthecasestudies.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 6 of 23

T. Lilasathapornkit et al.
Figure 2: Three dimensional bidirectional fundamental diagram based on (a) a logistic function (b) a power function (c)
the function proposed by Flötteröd and Lämmel (2015). Grey points represent empirical data used for calibration (d) A
comparison between three FDs for unidirectional flow when density ratio 𝜌 = 1.
𝑎
Yperman,Logghe,andImmers(2005)proposedanumericalsolutionfortheLTMthatestimatesthesendingflow
𝑆 𝑖 of an incoming link 𝑖 and the receiving flow 𝑅 𝑗 of an outgoing link 𝑗. Equation (10a) expresses the upstream
boundary condition at time 𝑡 as the outflow of incoming link 𝑖 to a node between time 𝑡 and 𝑡+Δ𝑡. Link capacity
conditionisdefinedasthemaximumflowthatcanbesentfromincominglink𝑖limitedtoitscapacityasexpressedin
Equation(10b). Sendingflow𝑆(𝑡)isrestrictedbybothconditionsasexpressedinEquation(10c).
𝑖
| 𝑆          | (𝑡)=𝑈(𝑡+Δ𝑡−𝐿∕𝑣̂ | )−𝑉(𝑡) |     |     |       |
| ---------- | --------------- | ------ | --- | --- | ----- |
| 𝑖,𝑏𝑜𝑢𝑛𝑑𝑎𝑟𝑦 | 𝑖               | 𝑖 𝑓,𝑖  | 𝑖   |     | (10a) |
| 𝑆 (𝑡)=𝐶Δ𝑡  |                 |        |     |     | (10b) |
| 𝑖,𝑙𝑖𝑛𝑘     | 𝑖               |        |     |     |       |
| 𝑆(𝑡)=𝑚𝑖𝑛(𝑆 | (𝑡),𝑆           | (𝑡))   |     |     | (10c) |
| 𝑖          | 𝑖,𝑏𝑜𝑢𝑛𝑑𝑎𝑟𝑦      | 𝑖,𝑙𝑖𝑛𝑘 |     |     |       |
where 𝑈(𝑡) denotes the cumulative number of pedestrians that pass through upstream of incoming link 𝑖 at time 𝑡.
𝑖
|     |     |     | 𝑡   | 𝑗   | 𝑡   |
| --- | --- | --- | --- | --- | --- |
Similarly the downstream boundary condition at time is the inflow of outgoing link from a node between time
and𝑡+Δ𝑡asexpressedinEquation(11a). Linkcapacityconditionisdefinedasthemaximumflowthatcanbesent
fromoutgoinglink𝑗 limitedtoitscapacityasexpressedinEquation(11b). Receivingflow𝑅 (𝑡)isrestrictedbyboth
𝑗
conditionsasexpressedinEquation(11c).
| 𝑅           | (𝑡)=𝑉 (𝑡+Δ𝑡−𝐿 | ∕𝑣̂ )+𝑘 | 𝐿 −𝑈 (𝑡) |     | (11a) |
| ----------- | ------------- | ------- | -------- | --- | ----- |
| 𝑗,𝑏𝑜𝑢𝑛𝑑𝑎𝑟𝑦  | 𝑗             | 𝑗 𝑤,𝑗   | 𝑗,𝑗 𝑗 𝑗  |     |       |
| 𝑅 (𝑡)=𝐶     | Δ𝑡            |         |          |     | (11b) |
| 𝑗,𝑙𝑖𝑛𝑘      | 𝑗             |         |          |     |       |
| 𝑅 (𝑡)=𝑚𝑖𝑛(𝑅 | (𝑡),𝑅         | (𝑡))    |          |     | (11c) |
| 𝑗           | 𝑗,𝑏𝑜𝑢𝑛𝑑𝑎𝑟𝑦    | 𝑗,𝑙𝑖𝑛𝑘  |          |     |       |
where𝑉 (𝑡)denotesthecumulativenumberofpedestriansthatpassthroughdownstreamofoutgoinglink𝑗 attime𝑡.
𝑗
Bothsendingandreceivingflowsareconstraintstolimithowmanyflowscantravelfrom/toanylink. Inthenext
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 7 of 23

|     |     |     |     | T. Lilasathapornkit | et al. |     |     |     |     |
| --- | --- | --- | --- | ------------------- | ------ | --- | --- | --- | --- |
subsection,actualflowsareregulatedbyanodemodeltomaximizethetotalflow𝑞𝑛 fromincominglinks𝑖tooutgoing
𝑖𝑗
| links𝑗 throughnode𝑛∈𝑁 |     | whilesatisfyingtheconstraints. |     |     |     |     |     |     |     |
| --------------------- | --- | ------------------------------ | --- | --- | --- | --- | --- | --- | --- |
2.2.2. NodeModel
Several studies in the literature have explored node merging and diverging behaviors (Daganzo 1995a, Bliemer
2007,Gentileetal.2010,Smitsetal.2015). Here,wefollowagenericclassoffirstordermacroscopicnodemodel
formulation(Tampèreetal.2011)thattransferstotalflowsconsistentlyoverallnodesinthenetwork(Himpe,Corthout,
|                                              |     |     |     |     | Let𝑁 beasetofnodesinthenetworkand𝑞𝑛 |     |     |               |     |
| -------------------------------------------- | --- | --- | --- | --- | ----------------------------------- | --- | --- | ------------- | --- |
| andTampère2016,Raadsen,Bliemer,andBell2016). |     |     |     |     |                                     |     |     | betheflowfrom |     |
𝑖𝑗
incominglink𝑖towardoutgoinglink𝑗 throughnode𝑛. Let𝑆𝑛 bethedemandconstraintasthemaximumflowthat
𝑖
|     | 𝑖   |     |     | 𝑛   |     |     |     | 𝑅   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
incoming link could possibly send if the node and outgoing link(s) impose no restriction. Let 𝑗 be the supply
constraintasthemaximumflowthatoutgoinglink𝑗couldpossiblyreceiveifthenode𝑛andincominglink(s)impose
norestriction. Let𝜙𝑛 betheturningfractionofnode𝑛fromtheincominglink𝑖towardtheoutgoinglink𝑗 whichis
𝑖𝑗
defined as the ratio of the total flow from the incoming link 𝑖 to the outgoing link 𝑗 over total incoming flows from
link𝑖. 𝑗′istheincominglinkofthesamebidirectionalstream. Thenodemodelisthenformulatedasamaximization
problemasfollows:
∑∑
| maximize |     |     | 𝑞𝑛  |     |     |     |     | ∀𝑛∈𝑁 | (12a) |
| -------- | --- | --- | --- | --- | --- | --- | --- | ---- | ----- |
𝑖𝑗
|            |     |     | 𝑖 𝑗 |     |     |     |     |      |       |
| ---------- | --- | --- | --- | --- | --- | --- | --- | ---- | ----- |
| subjectto: |     | 𝑞𝑛  | ≥0, |     |     |     |     | ∀𝑖,𝑗 | (12b) |
𝑖𝑗
∑
|     |     | 𝑞𝑛  | = 𝑞𝑛 | ≤𝑆𝑛, |     |     |     | ∀𝑖  | (12c) |
| --- | --- | --- | ---- | ---- | --- | --- | --- | --- | ----- |
|     |     |     | 𝑖    | 𝑖𝑗 𝑖 |     |     |     |     |       |
𝑗
|     |        |     |      | (         |             |       | )    |       |       |
| --- | ------ | --- | ---- | --------- | ----------- | ----- | ---- | ----- | ----- |
|     | 𝑞𝑛+𝑆̃𝑛 |     | ∑ 𝑞𝑛 |           |             |       | ≤𝑅𝑛, | ∀𝑗,𝑗′ |       |
|     |        | =   | +    | 𝑈 (𝑡+Δ𝑡−𝐿 | ∕𝑣 )−𝑈 (𝑡−𝐿 | ∕𝑣    | )    |       | (12d) |
|     | 𝑗      | 𝑗   | 𝑖𝑗   | 𝑗′        | 𝑗 𝑓,𝑖 𝑗′    | 𝑗 𝑓,𝑖 | 𝑗    |       |       |
𝑖
𝑆𝑛 𝑞𝑛
|     |     | 𝜙𝑛  | = 𝑖𝑗  | = 𝑖𝑗 , |     |     |     | ∀𝑖,𝑗 | (12e) |
| --- | --- | --- | ----- | ------ | --- | --- | --- | ---- | ----- |
|     |     |     | 𝑖𝑗 𝑆𝑛 | 𝑞𝑛     |     |     |     |      |       |
𝑖 𝑖
Equation(12b)imposesarestrictionthattrafficwouldneverflowbackwardasanon-negativityconstraint. Conser-
vationofflowisensuredwithEquation(12c)and(12d)asthedemandandsupplyconstraints,respectively. Thesupply
|     |     |     | ∑ 𝑞𝑛 |     |     |     |     |     |     |
| --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
constraint consists of two terms, represents the sum of all incoming link flows going toward outgoing link 𝑗.
𝑖 𝑖𝑗
Whiletheothertermrepresentsinflowofincominglinks𝑗′whichisonthesamebidirectionalstreamasoutgoinglink
𝑗, taking into account the “look ahead" behavior of the opposite direction prior to reaching node 𝑛. Equation (12e)
enforcesconservationofturningfractions(CTF)whichensurestheratioofpartialdemand𝑆𝑛 overthetotaldemand
𝑖𝑗
𝑆𝑛 is equal to the ratio of partial flow 𝑞𝑛 over the total flow 𝑞𝑛. CTF condition is equivalent to the first-in-first-out
| 𝑖   |     |     | 𝑖𝑗  |     | 𝑖   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(FIFO)condition(Tampèreetal.2011). Iftheflowisrestrictedbyoneoftheoutgoinglinks,thetotalflowswillbe
thescaled-downversionofthetotaldemand. Thisconditionpreventsnodemodelfromunrealisticallypreferringany
flows over others. Furthermore, the invariance principle condition is automatically satisfied since 𝑞 is derived by
𝑖𝑗
distributingsupplyandnotthedemand(Tampèreetal.2011).
Overall,thenodemodelregulateshowmanypedestrianspassthroughnode𝑛attime𝑘afterpedestriansalready
decide which paths to take. However, pedestrians that are traveling in the network may adjust their path based on
dynamicallychangingtrafficconditions.
Here, weprovideasimpleexampletodemonstratehowthenodemodelcanbeapplied. Astandardintersection
consistingoffourincomingandfouroutgoinglinksisconsideredasshowninFigure3. Fromthegivendemandin
Table1,thetotalflows𝑞𝑛 arerestrictedbyseveralconstraintsasexpressedinEquations(12b)-(12e).
𝑖𝑗
InTable1,thefirstcolumnrepresentsthedemandtowardlink𝑎′whichisoriginatedfromonlylink𝑏as𝑆
|     |     |     |     |     |     |     |     |     | 𝑏𝑎′ . From |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- |
Equation(12c),thedemandconstraintlimitstheflow𝑞 ≤𝑆 whichmustbelessthan1.5. Fromthesupplyconstraint
|     |     |     |     |     | 𝑏𝑎′ 𝑏 |     |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
Equation(12d),wecanrewritetheequationtodeterminethetotalflowas𝑞 ≤𝑅 −𝑆̃ . Sincethesupplyconstraint
|     |     |     |     |     |     | 𝑏𝑎′ | 𝑎′ 𝑎′ |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
isequalto3andthedemandonthesamebidirectionallink𝑎′canbeinterpretedas𝑆̃
| 𝑅   |     |     |     |     |     |     | =𝑆       | =1,thetotalflow𝑞 |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ---------------- | --- |
| 𝑎′  |     |     |     |     |     |     | 𝑎′ 𝑎     |                  | 𝑎′  |
|     |     |     |     |     |     |     | 𝑆 𝑖𝑗 𝑞 𝑖 | 𝑆 𝑏𝑎′𝑞 (1)(1.5)  |     |
willbenogreaterthan2. FromtheEquation(12e),wecanrewritethepartialflowas𝑞 = = 𝑏 = =1.
|                              |     |     |                                     |     |     |     | 𝑏𝑎′ 𝑆 | 𝑆   | 1.5 |
| ---------------------------- | --- | --- | ----------------------------------- | --- | --- | --- | ----- | --- | --- |
|                              |     |     |                                     |     |     |     | 𝑖     | 𝑏   |     |
| Thisshowsthatthepartialflow𝑞 |     |     | 𝑏𝑎′ islimitedbythedemandconstraint. |     |     |     |       |     |     |
The second column represents the demand toward link 𝑏′ which is originated from only link 𝑎 as 𝑆 . From
𝑎𝑏′
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 8 of 23

|             |            |         | T. Lilasathapornkit | et al. |     |     |     |
| ----------- | ---------- | ------- | ------------------- | ------ | --- | --- | --- |
| Figure 3: A | node model | example |                     |        |     |     |     |
Table1: Demand𝑆
𝑖𝑗
|     |     | 𝑎′  | 𝑏′  | 𝑐′  | 𝑑′  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 𝑆   |     |     |     |     |     | 𝑆   |     |
| 𝑖𝑗  |     |     |     |     |     | 𝑖   |     |
| 𝑎   |     | 0   | 1   | 0   | 0   | 1   |     |
| 𝑏   |     | 1   | 0   | 0   | 0.5 | 1.5 |     |
| 𝑐   |     | 0   | 0   | 0   | 1   | 1   |     |
| 𝑑   |     | 0   | 0   | 0   | 0   | 0   |     |
∑
| 𝑆   |     | 1   | 1   | 0   | 1.5 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 𝑖   | 𝑖𝑗  |     |     |     |     |     |     |
| 𝑆̃  |     | 1   | 1.5 | 1   | 0   |     |     |
𝑗
| 𝑅   |     | 3   | 2   | 2   | 1   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
𝑗
|     |     |     | Table2: Flow𝑞 |     |     |     |     |
| --- | --- | --- | ------------- | --- | --- | --- | --- |
𝑖𝑗
| 𝑞     |     | 𝑎′  | 𝑏′  | 𝑐′  | 𝑑′  | 𝑞   |     |
| ----- | --- | --- | --- | --- | --- | --- | --- |
| 𝑖𝑗    |     |     |     |     |     | 𝑖   |     |
| 𝑎     |     | 0   | 0.5 | 0   | 0   | 0.5 |     |
| 𝑏     |     | 1   | 0   | 0   | 0.5 | 1.5 |     |
| 𝑐     |     | 0   | 0   | 0   | 0.5 | 0.5 |     |
| 𝑑     |     | 0   | 0   | 0   | 0   | 0   |     |
| ∑ 𝑞   |     | 1   | 0.5 | 0   | 1   |     |     |
| 𝑖 𝑖𝑗  |     |     |     |     |     |     |     |
| ∑ +𝑆̃ |     |     |     |     |     |     |     |
| 𝑞     |     | 2   | 2   | 1   | 1   |     |     |
| 𝑖 𝑖𝑗  | 𝑗   |     |     |     |     |     |     |
≤𝑆
Equation(12c),thedemandconstraintlimitstheflow𝑞 𝑎𝑏′ whichmustbelessthan1. Fromthesupplyconstraint
𝑎
in Equation (12d), the total flow toward link 𝑏′ can be expressed as 𝑞 ≤ 𝑅 −𝑆̃ . Since the supply constraint
|     |     |     |     | 𝑎𝑏′ 𝑏′ | 𝑏′  |     |     |
| --- | --- | --- | --- | ------ | --- | --- | --- |
𝑅 isequalto2andthetotaldemandonthesamebidirectionalflowcanbeexpressedas𝑆̃ 𝑆 𝑆 +𝑆
| 𝑏′  |     |     |     |     | 𝑏′ = | 𝑏 = 𝑏𝑎′ | 𝑏𝑑′ = |
| --- | --- | --- | --- | --- | ---- | ------- | ----- |
1+0.5 = 1.5,thetotalflow𝑞 isnogreaterthan0.5. FromtheEquation(12e),thepartialflowcanbeexpressedas
𝑏′
| 𝑆 𝑞 | 𝑆 𝑎𝑏′𝑞 (1)(0.5) |     |     |     |     |     |     |
| --- | --------------- | --- | --- | --- | --- | --- | --- |
𝑞 = 𝑖𝑗 𝑖 = 𝑎 = =0.5. Thisshowsthatthepartialflow𝑞 islimitedbythesupplyconstraint.
| 𝑎𝑏′ 𝑆 | 𝑆   | 1   |     | 𝑎𝑏′ |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- |
| 𝑖     | 𝑎   |     |     |     |     |     |     |
The fourth column represents demand toward link 𝑑′ which are originated from link 𝑏 and 𝑐 as 𝑆 and 𝑆 ,
|     |     |     |     |     |     | 𝑏𝑑′ | 𝑐𝑑′ |
| --- | --- | --- | --- | --- | --- | --- | --- |
respectively. FromEquation(12c),thedemandconstraintlimitsthetotalflow𝑞 ≤ 𝑆 +𝑆 whichmustbeless
𝑑′ 𝑏𝑑′ 𝑐𝑑′
FromthesupplyconstraintinEquation(12d),thetotalflowtowardlink𝑑′canbeexpressedas𝑞 ≤𝑅 −𝑆̃
| than1.5. |     |     |     |     |     | 𝑑′ 𝑑′ | 𝑑′ . |
| -------- | --- | --- | --- | --- | --- | ----- | ---- |
Sincethesupplyconstraint𝑅 isequalto1andthetotaldemandonthesamebidirectionalflowcanbeexpressedas
𝑏′
| 𝑆̃ 𝑆 | 0,thetotalflow𝑞 |     |     |     |     |     |     |
| ---- | --------------- | --- | --- | --- | --- | --- | --- |
𝑑′ = 𝑑 = 𝑑′ isnogreaterthan1. FromtheEquation(12e),thepartialflowcanbeexpressedas
𝑞 = 𝑆 𝑏𝑑′𝑞 𝑏 = (0.5)(1.5) =0.5. Similarly,𝑞 = 𝑆 𝑐𝑑′𝑞 𝑐 = (1)(0.5) =0.5. Thepartialflow𝑞 islimitedbythesupply
| 𝑏𝑑′ |     |     | 𝑐𝑑′   |     | 𝑐𝑑′ |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- |
| 𝑆 𝑏 | 1.5 |     | 𝑆 𝑐 1 |     |     |     |     |
constraint. However,thepartialflow𝑞 islimitedbyboththedemandandsupplyconstraints.
𝑏𝑑′
BoththeroutechoicemodelandDNLmodelmustworktogethersuccessively. Theroutechoicemodelprovides
time-varyingturningfractionsspecificallyoneachdestination. ThentheDNLutilizesturningfractionstosimulatethe
propagationofpedestriansinthenetworkunderchangingtrafficstatesthroughoutthesimulation. Thefirstiteration
of the route choice model performs on the empty network, so no pedestrian has been loaded into the network. The
routechoicemodelisbasedonafreeflowroutetraveltimedirectlyproportionaltodistance. Inthiscase,undertaken
pathsaresimplytheshortestpaths. However,fromtheseconditeration,thenetworkhaspedestriansstillinthemiddle
oftheirjourneyonthenetwork. Inthiscase,theroutechoicemodeladjuststoconsiderpedestriantrafficdelaysfrom
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 9 of 23

|     |     |     | T.  | Lilasathapornkit | et al. |     |     |     |
| --- | --- | --- | --- | ---------------- | ------ | --- | --- | --- |
bidirectionaltrafficconditionsfollowingpVDFs.
3. NumericalExperiments
Thissectionprovidesnumericalexperimentsincludingtwohypotheticalnetworksandonereal-worldlarge-scale
networktodemonstratetheapplicabilityandvalidityoftheproposedpedestrianDTAmodelingframework. Table3
providesanoverviewsummaryofthesettingsforeachofthenumericalexperimentscenarios.
TodemonstratethattheobtainedflowassignmentsareconvergingtoDUE,weestimatetherelativegap(Chiuetal.
2011)asexpressedbelow
|     | ∑ ∑ | ∑ ∑           |         | ∑      | ∑ ∑     |        |     |      |
| --- | --- | ------------- | ------- | ------ | ------- | ------ | --- | ---- |
|     |     |               | 𝑓𝑟𝑠𝑢𝑟𝑠  | −      |         | 𝑞𝑘𝑢̂𝑟𝑠 |     |      |
|     | 𝑘∈𝐾 | 𝑟∈𝑁 𝑠∈𝑁 𝑝∈Π𝑟𝑠 | 𝑝,𝑘 𝑝,𝑘 | 𝑘∈𝐾    | 𝑟∈𝑁 𝑠∈𝑁 | 𝑟𝑠 𝑝,𝑘 |     |      |
| 𝑟𝑒𝑙 | =   |               |         |        |         |        |     | (13) |
| 𝑔𝑎𝑝 |     | ∑             | ∑ ∑     | 𝑞𝑘𝑢̂𝑟𝑠 |         |        |     |      |
|     |     | 𝑘∈𝐾           | 𝑟∈𝑁     | 𝑠∈𝑁 𝑟𝑠 | 𝑝,𝑘     |        |     |      |
where𝑢̂𝑟𝑠 denotestheshortestroutetraveltimeofpath𝑝atdeparturetime𝑘betweenorigin𝑟anddestination𝑠.
𝑝,𝑘
3.1. Smallgridnetwork
WefirstapplytheproposedDTAframeworkonasmallwalkingnetworkconsistingof9nodesand24linkswith
12pairsofbidirectionallinksfordemonstrationpurposes. Eachlinkinthenetworkis4mwideand2mlongasshown
inFigure4a. Weperformthreehypotheticalscenarios: Scenario1includespedestriantraveldemandforasingleOD
paironly,goingfromnode1tonode9asshowninFigure4b. Scenario2includespedestriantraveldemandfortwo
ODpairs,fromnode1tonode9andfromnode8tonode4asshowninFigure4c. Scenario3includesthesametravel
demandasinscenario1asshowninFigure4b;howeverafter20seconds,alargetravelcostisimposedonlink4-7until
theendofthesimulation,creatingahypotheticallinkclosureinthenetwork. Figure5revealstheconvergencepattern
inscenarios1,2and3. Theconvergenceofthebidirectionaltrafficinscenario2isslowerthantheunidirectionaltraffic
inscenario1and3.
We treat scenario 1 as the unidirectional baseline in which high pedestrian densities are likely to occur on links
emanatingfromtheoriginnode1andgoingtothedestinationnode9. AllpossiblepathsbetweenthesingleODpair
inevitablyincludeeitherlink1-4orlink1-2atthebeginningandlink6-9andlink8-9attheend. Allotherlinksinthe
networkwillnaturallyenduphavinglowerdensitiessinceflowswillbedistributeduniformlyacrossthenetworkin
unidirectionalstreams. Inscenario1,flowsaredistributedevenlyinthenetworkasshowninFigure6. Linkdensities
onpath1-2-3-6-9arealsoshowninFigure9a. Inscenario2,thenetworkisrelativelymorecongestedatthetoppart
(e.g.,node4,5,7,and8)asshowninFigure7. Linkdensitiesonpath1-2-3-6-9arehigherthanscenario1asshownin
Figure9b. Thepedestrianroutechoicepatternsinscenario3aresimilartoscenario1priorto𝑡=20secondsasshown
inFigure8and9c. Oncethelinkclosureat𝑡 = 20secondsisapplied,linkdensitiesonpath1-2-3-6-9increase. Ifa
pedestrianbeginsatripat𝑡=30seconds,theearliesttripcompletiontimeoccursinscenario1,followedbyscenario
3,andlastlyscenario2asshowninFigure9. Thenetworkinscenario2hasthehighestcongestionlevelcomparedto
theothertwoscenarios.
Overall,therearesixpossiblepathsconnectingnode1andnode9. AsshowninFigure10,between𝑡=8secand
𝑡=42sec,allpathflowsaddupto6pedestrians/second. Pathscoloredingreenincludelink1-4whilepathscolored
inpinkincludelink1-2. Forscenario1asshowninFigure10a,flowsonpinkandgreenpathsareroughlyequalas
expectedsincethegridnetworkistotallysymmetricandflowsareunidirectional. Forscenario2,Figure10bshows
thatthetotalflowsonpinkpathsaredominantcomparedtothegreenpathssuggestingthatpedestriansprefertogo
throughlink1-2ratherthanlink1-4. Thisreflectstheimpactofcongestionfrombidirectionalpedestrianflowsonlink
4-7andlink4-5becauseofthepresenceofpedestrianflowfromtheoppositedirectiononlink7-4andlink5-4. For
Table3: Summaryofthenumericalexperimentscenarios
| Scenario | 1   | 2   |     | 3∗  | 4   | 5   | 6   | Sydney |
| -------- | --- | --- | --- | --- | --- | --- | --- | ------ |
| Nodes    | 9   | 9   |     | 9   | 10  | 10  | 10  | 3,341  |
| Links    | 24  | 24  |     | 24  | 18  | 18  | 18  | 19,612 |
| ODpairs  | 1   | 2   |     | 1   | 1   | 2   | 2   | 21,762 |
∗SignificantlyincreasetraveltimeofLink7-8after20seconds
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 10 of 23

T. Lilasathapornkit et al.
(a) (b) (c)
Figure 4: Small network demonstration: (a) the grid network structure. Pink circles represent nodes and gray lines with
arrows represent directional links. (b) The demand profile for scenarios 1 and 3 with unidirectional flows. The black line
represents demand from node 1 to node 9. (c) The demand profile for scenario 2 with bidirectional flows. The black line
represents demand from node 1 to node 9 and the orange line represents demand from node 8 to node 4.
Figure 5: The convergence pattern in scenario 1, 2, and 3.
scenario3,Figure10cshowsthatafter𝑡=20sec,nopedestriantakespath1-4-7-8-9. Thisdemonstratesthesignificant
impactofintroducingthelinkclosureinthenetworkandhowpedestrianschoosealternativerouteswhenapartofthe
networkisblocked.
AsshowninFigure11a, inscenario1withunidirectionalflowsonly, bothlinks8-9and6-9areutilizedevenly.
However,inscenario2whenbidirectionalflowispresent,link6-9almostalwaysexperienceshigherflowcompared
withlink8-9suggestingthatpedestrianstendtoavoidthecongestedpathsduetothepresenceofflowfromtheopposite
direction. Figure11balsoshowsthatinscenario3after𝑡=20sec,nopedestrianuseslink7-8duetotheclosureof
link4-7. Whileinscenario1withoutimplementationofthelinkclosure,link7-8wasnormallyusedbypedestrians.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 11 of 23

|     | T. Lilasathapornkit et | al. |     |
| --- | ---------------------- | --- | --- |
| (a) | (b)                    | (c) | (d) |
Figure 6: Simulation outcomes for scenario 1 over time: (a) t = 3 sec (b) t =10 sec (c) t = 30 sec (d) t = 40 sec. The
arrow thickness and the indicated numbers represent link outflows ranging 0-4 ped/sec.
| (a) | (b) | (c) | (d) |
| --- | --- | --- | --- |
Figure 7: Simulation outcomes for scenario 2 over time: (a) t = 3 sec (b) t =10 sec (c) t = 30 sec (d) t = 40 sec. The
arrow thickness and the indicated numbers represent link outflows ranging 0-4 ped/sec.
| (a) | (b) | (c) | (d) |
| --- | --- | --- | --- |
Figure 8: Simulation outcomes for scenario 3 over time: (a) t = 3 sec (b) t =10 sec (c) t = 30 sec (d) t = 40 sec. The
arrow thickness and the indicated numbers represent link outflows ranging 0-4 ped/sec.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 12 of 23

T. Lilasathapornkit et al.
(a) (b) (c)
Figure 9: Simulation outcomes for path 1-2-3-6-9 for (a) scenario 1, (b) scenario 2 and (c) scenario 3. Time-space
diagramsoflinkdensityareshownin𝑝𝑒𝑑∕𝑚2. Greylinesrepresentexampleetrajectoriesenteringthenetworkatt=2sec
and t = 30 seconds.
(a) (b) (c)
Figure 10: Distribution of path flows for (a) scenario 1, (b) scenario 2 and (c) scenario 3.
(a) (b)
Figure 11: A comparative analysis of time-dependent link flows. Comparing scenario 1 with unidirectional flows shown in
black against (a) scenario 2 with bidirectional flows shown in red for links 6-9 and 8-9 and (b) scenario 3 for link 7-8.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 13 of 23

T. Lilasathapornkit et al.
3.2. Longcorridor
Inthissection,weapplythedevelopedDPTAframeworktoalongbidirectionalcorridortodemonstratetheimpact
ofdirectionalityonpedestrianflows. Thecorridorconsistsofstraightwalkinglinksthatare2mlongand4mwide.
We perform three hypothetical scenarios numbered continuously from the previous section: In scenario 4, we
decreasethewidthoflink9-10tocreateabottleneckandtotriggerformationofashockwave. Pedestriandemandin
scenario4graduallyincreasesfrom𝑡=1secto𝑡=4secreaching4pedestrians/second. From𝑡=5secto𝑡=80sec,
demandremainsconstantat4pedestrians/second. From𝑡=80secto𝑡=83sec,demandgraduallydropstozeroand
remainszerountiltheendofthesimulationasshowninFigure12b.
Scenario 5 represents a bidirectional stream with unbalanced flows consisting of pedestrian demand going from
node1tonode10asthemajorstreamanddemandfromnode10tonode1intheoppositedirectionastheminorstream.
Thedemandforthemajordirectionisidenticaltoscenario4. However,thedemandfortheminordirectiongradually
increasesbetween𝑡=1secand𝑡=4secreaching2pedestrians/second. From𝑡=5secto𝑡=50sec,demandremains
constantat2pedestrian/second. From𝑡=50secto𝑡=53secdemandgraduallydropstozeroandremainszerountil
theendofthesimulationasshowninFigure12c.
Scenario6representsabidirectionalstreamwithbalancedflowsatthebeginninggraduallyturningintoaunidi-
rectionalstreaminwhichdemandinbothdirectionspeakat4pedestrians/second. Thedemandfortheminordirection
beginstodropat𝑡=50secwhilethedemandforthemajordirectiondropslaterat𝑡=80secasshowninFigure12d.
SincethecorridorhasonlyonepathandonesingleODpair,themodelutilizesonlyoneiterationofroutechoice. In
scenario4,pedestrianswalkthroughthecorridorwiththemaximumflowof4pedestrians/secondfromnode1toward
node9. Oncepedestriansreachthebottleneckonlink9-10,flowbeginstodropasshowninFigure13b. Ashockwave
formsonlink8-9atdistance14-16mandpropagatesbackwardwiththespeedof0.18m/sasshowninFigure13a.
However,aftertime𝑡=85second,asnodemandloadsintothenetwork,aforwardrecoveryshockwaveformsonlink
5-6untiltheentirecrowdexitsthecorridor.
In scenario 5, pedestrians move through the corridor with the maximum flow of 4 pedestrians/second for the
majorstreamand2pedestrians/secondfortheminorstreamasshowninFigure14cand14d. Oncebothpedestrian
streamsmeetinthemiddleofthecorridoratdistance=8m, flowsfrombothdirectionssignificantlydrop. Forthe
majordirection,flowdropsto2pedestrians/secondfromdistance10-18mbecausetheminorstreamalreadyoccupies
the available space to accommodate the flow of 2 pedestrians/second. The minor direction flow drops significantly
at distance = 8 m as shown in Figure 14d. The walking speed in the minor direction also significantly reduces as
pedestriansslowlymaketheirwaythroughascanbeobservedfromthesharpreductioninthetrajectoriesslopeinthe
time-spacediagram. Oncetheminordirectionreachesnode1,itbeginstoblockthemajorstreamfromenteringthe
corridorasnotalltheflowcanloadintothenetworkasshowninFigure14c. Whenthetwooppositestreamsmeet,
pedestrianstaketurntraversingthrougheachnode. Twoshockwavesarealsoformed. Asflowbeginstodropinthe
majordirection,abackwardformingshockwaveformsandpropagatesfromdistance8masshowninFigure14a. As
theentirecorridorisaffectedbythemajordirection,theminordirectionstreamexhibitsaforwardformingshockwave
slowlypenetratingthroughthemajordirectionasshowninFigure14b. Inmicroscopicpedestrianmodels,gridlockisa
commonoccurrenceoncethebidirectionaltrafficconditionreachesthecriticaldensity,whichcausespedestrianstohalt
allmovements(Muramatsu,Irie,andNagatani1999,Nagatani2009,NowakandSchadschneider2012,2013,Taoand
Dong2017). However, thereisnoempiricalevidenceshowingtheexistenceofgridlockintheliterature. Inreality,
pedestrian movements have high degrees of freedom leading to space adaptation to avoid gridlock occurrence. To
overcomethistechnicallimitation,NowakandSchadschneider(2013)andTaoandDong(2017)proposemechanisms
tofixagridlock. Inourproposednodemodel,weproposeamechanismtoavoidgridlock. Equation(12d)introduces
alookaheadbehaviorthatpedestrianswhowanttogothroughanodewouldcheckintheoppositedirectiontoensure
that flows do not exceed the receiving flow. This mechanism causes stuttering behaviors in which pedestrians from
eachdirectiontakeaturngoingthroughanodetoavoidgridlock.
Inscenario6,fourshockwavesareformedinbothdirectionsasshowninFigure15aand15b.Abackwardforming
shockwaveisformedat𝑡=30secthatpropagatesupstreamduetosignificantincreaseinflowanddensityinthemajor
direction. Aforwardformingshockwaveisalsoformedat𝑡=30secthatpropagatesdownstreamaspedestriansfrom
theoppositedirectionmixintothemaindirectionflow. Tworecoveringshockwavesalsooccurinbothdirectionsafter
congestion begin to dissipate from 𝑡 = 60 sec. Flows in both directions significantly reduce once the two opposite
streamsmeetatdistance8m,thenbothdirectionstaketurnpassingthroughnodesasshowninFigure15cand15d.
The simulated bidirectional long corridor successfully exhibits the formation and propagation of shockwaves when
linkcapacitieschangeduetothebidirectionaleffectsorinclusionofabottleneck. Resultssuggestthattheproposed
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 14 of 23

T. Lilasathapornkit et al.
(a)
(b) (c) (d)
Figure12: (a)Networkstructureofthemodeledcorridor. Pinkcirclesrepresentnodesandgreylineswitharrowsrepresent
directional links. Simulated demand profiles for the long corridor: (b) Scenario 4 with a bottleneck, (c) Scenario 5 with
unbalancedbidirectionalflows,and(d)Scenario6withbalancedbidirectionalflows.Theblacklinerepresentsdemandfrom
node 1 to node 10, referred to as major stream, and the orange line represents demand from node 10 to node 1, referred
as the minor stream.
(a) (b)
Figure13: Time-spacediagramofscenario4wherepedestrianstravelfromnode1towardnode10: (a)densityin𝑝𝑒𝑑∕𝑚2
(b) flow in 𝑝𝑒𝑑∕𝑚∕𝑠.
DPTAmodelingframeworkreproducesreasonablyrealisticpedestriandynamicscomparedtoastatictrafficassignment
model.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 15 of 23

T. Lilasathapornkit et al.
(a) (b)
(c) (d)
Figure 14: Time-space diagram of scenario 5. (a) density in 𝑝𝑒𝑑∕𝑚2 of the major direction from node 1 toward node 10,
(b)densityin𝑝𝑒𝑑∕𝑚2 oftheminordirectionfromnode10towardnode1,(c)flowin𝑝𝑒𝑑∕𝑚∕𝑠ofthemajordirectionfrom
node 1 toward node 10, and (d) flow in 𝑝𝑒𝑑∕𝑚∕𝑠 of the minor direction from node 10 toward node 1.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 16 of 23

T. Lilasathapornkit et al.
(a) (b)
(c) (d)
Figure 15: Time-space diagram of scenario 6. (a) density in 𝑝𝑒𝑑∕𝑚2 of the major direction from node 1 toward node 10,
(b)densityin𝑝𝑒𝑑∕𝑚2 oftheminordirectionfromnode10towardnode1,(c)flowin𝑝𝑒𝑑∕𝑚∕𝑠ofthemajordirectionfrom
node 1 toward node 10, and (d) flow in 𝑝𝑒𝑑∕𝑚∕𝑠 of the minor direction from node 10 toward node 1.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 17 of 23

T. Lilasathapornkit et al.
3.3. Large-scalerealnetworkapplication: Sydneyfootpathnetwork
Here, we apply the proposed DPTA framework to model the sidewalk network in Sydney CBD as a large-scale
exampleconsistingof2,327nodesand8,062links. Wehaveestimatedatotaltraveldemandof28,414walkingtrips
duringa20-minutetimewindowinthemorningpeakfrom21,762ODpairsbasedoninformationobtainedfromlocal
transportauthoritiesreports(TransportforNSW2013)andcommerciallyavailabledatapurchasedfromDSparkbased
onpassivelycollectedmobilephonetraces. DSparkprovidesnumberoftripsdistinguishedbytravelmodebetween
origin-destinationpairsatthestatisticalarealevel1(SA1)aggregation. Inthisstudy,weonlyconsiderwalkingtrips
from/to the Sydney CBD area during an average weekday in October 2019 for a 20-minute interval in the morning
peak. Theorigin-destinationmatrixisdiscretizedfromtheSA1levelintosmallerblocklevelconsistentwithdesigned
centroids in the network. Since the focus of this study is on formulation and development of a DPTA model using
LTM,calibrationoftheODwalkingdemandremainsadirectionforfutureresearch. Forthisnumericalexperiment,
weonlyconducted3iterationsduetothesizeofthenetworkandcomputationallimitations.
Figure 16 shows the estimated link flows across the Sydney CBD network over time. At the beginning of the
simulation,onlyafewlinksclosertopublictransportationstations,asthemoresignificantoriginnodes,areusedas
showninFigure16aand16b. After5minutes,thefootpathnetworkbecomesmorecongestedasmorelinksarebeing
usedasshowninFigure16cand16d.
TheexpectedlinktraveltimehereiscalculatedfromthepVDFasshowninEquation(3),whiletheexperienced
linktraveltimeiscalculatedusingtheeffectivefreeflowspeedfromtheFDasexpressedpreviouslyinEquation(8).
The expected route travel time in the route choice model is calculated instantaneously, while the experienced route
travel time is calculated sequentially based on the entering time of each link. At the departure time, the expected
or instantaneous travel time is considered as pre-trip information. However, post-trip information is necessary to
determinetheexperiencedtraveltime(Chiuetal.2011). Weformulatedaninstantaneousroutetraveltimeasshown
inEquation(14a)andanexperiencedroutetraveltimeasshowninEquation(14b)similartoformulationsproposed
byYildirimogluandGeroliminis(2013).
𝐼
𝑐𝑟𝑠 (𝑘)= ∑∑ 𝑐 𝛿𝑟𝑠 = ∑ 𝑐𝑝𝑉𝐷𝐹 (𝑘) ∀𝑝∈Π ,∀𝑘∈𝐾 (14a)
𝑝,𝐼 𝑎,𝑡 𝑎,𝑝,𝑘,𝑡 𝑖 𝑟𝑠
𝑎∈𝐴𝑡∈𝑇 𝑖=𝑎
𝐼
∑
𝑐𝑟𝑠 (𝑘)= 𝑐𝐹𝐷(𝑘+𝑐𝑟𝑠(𝑘)) ∀𝑝∈Π ,∀𝑘∈𝐾 (14b)
𝑝,𝐼 𝑖 𝑝,𝑖 𝑟𝑠
𝑖=𝑎
where𝑐𝑟𝑠 (𝑘)denotesanaccumulatedtraveltimeonpath𝑝connectingODpair(𝑟,𝑠)exitinglink𝐼 atdeparturetime
𝑝,𝐼
𝑘,𝐴denotesasetoflinks,Π denotesthesetofpathsconnectingODpair(𝑟,𝑠) ∈ 𝑊,𝐾 denotesasetofdeparture
𝑟𝑠
time, path𝑝consistsofmultiplelinksfrom𝑎,...,𝐼 ∈ 𝐴(𝑎isthemostupstreamlinkand𝐼 isthemostdownstream
link), 𝑐𝑝𝑉𝐷𝐹 denotes the link travel time based on Equation (3), and 𝑐𝐹𝐷 denotes the link travel time derived from
𝑖 𝑖
Equation(8).
ThetwoareexpectedtohavehighcorrelationdespiteexhibitingslightlydifferentpatternsasshowninFigure17.
Atthebeginningofthesimulationwhenthenetworkisempty, experiencedroutetraveltimestendtobelargerthan
theexpectedroutetraveltimes. However,10minutesintothesimulationwhenthenetworkbecomesmorecongested,
experiencedroutetraveltimestendtobeevengreaterthantheexpectedroutetraveltimesasshowninFigure17(a).
ThedistributionofexperiencedroutetraveltimesagainstexpectedroutetraveltimesareshowninFigure17(b)for𝑡
=0secto𝑡=600secandinFigure17(c)for𝑡=600secto𝑡=1200sec. Theaverageexperiencedroutetraveltime
isgreaterthantheexpectedroutetraveltime. Thisresultsinawiderdistributionofpedestriansacrossavailablepaths
in the network, preventing gridlocks to happen as a common limitation in many large-scale simulation-based DTA
models(Mahmassani,Saberi,andZockaie2013). InFigure17,weshowtwotraveltimedistributionsnapshotsfrom𝑡
=1secand𝑡=601sectodemonstratehowtheexpectedandexperiencedroutetraveltimeschangeatdifferenttraffic
states. Thedifferencebetweentheexpectedandexperiencedtraveltimeat𝑡=1secthe𝑡=601secdoesnotappear
to be significant. We believe that the 28,414 trips used as travel demand might not be too high to produce heavily
congestedtrafficstates.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 18 of 23

|     | T. Lilasathapornkit et | al. |     |
| --- | ---------------------- | --- | --- |
| (a) | (b)                    | (c) | (d) |
Figure 16: Simulation results of the Sydney footpath network at different times. Line thickness represents link outflows
ranging from 0 - 3600 ped/hour. (a) t = 1 min (b) t = 3 min (c) t = 5 min (d) t = 14 min
Figure 17: A comparison of the expected route travel times against experienced route travel times from the Sydney CBD
footpathnetwork: (a)Comparativescatterplotat𝑡=1secand𝑡=601sec,(b)distributionofroutetraveltimesbetween
𝑡 = 1 and 𝑡 = 300 sec, and (c) distribution of route travel times between 𝑡 = 601 sec and 𝑡 = 900 sec.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 19 of 23

T. Lilasathapornkit et al.
4. Conclusion
Inthispaper,weproposedaDPTAframeworkspecificallyforpedestriannetworkswithbidirectionallinks. The
studyformulatedandpresentedtheDUEproblemforwalkingnetworksaccountingforthemicroscopiccharacteristics
ofbidirectionalpedestrianstreamsoftenobservedincrowdedsidewalksandcrossingssuchasdynamiclane-formation
andself-organization. To reproducerealistic formationand dissipationof shockwavesin thenetwork, wepresented
an adaptation of the LTM consisting of a link model and a node model. The link model regulates how pedestrians
traverse on any link, including how congestion due to bidirectional traffic affects the speed of pedestrians and how
a capacity drop creates shockwaves in both directions. The link model also captures the bidirectional impact using
a three-dimensional triangular bidirectional FD. The node model regulates how pedestrians go through any nodes
followingnon-negativity,conservationofbidirectionalflowsandturningfractionsconstraints.
We tested the developed DPTA modeling framework in a small grid network and a long corridor with strong
bidirectionaleffects. Resultsfromasmallgridnetworksuccessfullyreproducedthepedestrians’behaviorinavoiding
routes with high travel time caused by the bidirectional effects and link closure. The simulated bidirectional long
corridor successfully exhibited formation, propagation, and dissipation of shockwaves when link capacities change
due to the bidirectional effects or introduction of a bottleneck. The paper also presented results from a large-scale
sidewalknetworkmodelofSydneyCBD,demonstratingtheapplicabilityofthemodeltoreal-worldnetworks.
Future research could further explore development of stochastic route choice models (Gentile 2016), adapting
more efficient LTM algorithms (Raadsen and Bliemer 2019), developing network-wide pedestrian control strategies
(Molyneaux, Scarinci, and Bierlaire 2021) in the proposed DPTA context, and develop a route choice model under
systemoptimumconditiontoimproveoverallsafetyandefficiencyforlargepedestriancrowdevents.
Acknowledgement
ThisresearchwasfundedbytheAustralianGovernmentthroughtheAustralianResearchCouncil(projectnumber
DP220102382).
References
AghamohammadiR,LavalJA,2020Dynamictrafficassignmentusingthemacroscopicfundamentaldiagram:Areviewofvehicularandpedestrian
flowmodels.TransportationResearchPartB:Methodological137:99–118.
BatistaSF,LeclercqL,2019Regionaldynamictrafficassignmentframeworkformacroscopicfundamentaldiagrammulti-regionsmodels.Trans-
portationScience53(6):1563–1590.
Bliemer MC, 2007 Dynamic queuing and spillback in analytical multiclass dynamic network loading model. Transportation research record
2029(1):14–21.
BliemerMC,BovyPH,2003Quasi-variationalinequalityformulationofthemulticlassdynamictrafficassignmentproblem.TransportationRe-
searchPartB:Methodological37(6):501–519.
BliemerMC,RaadsenMP,2019Continuous-timegenerallinktransmissionmodelwithsimplifiedfanning,parti:Theoryandlinkmodelformula-
tion.TransportationResearchPartB:Methodological126:442–470.
BliemerMCJ,2001AnalyticalDynamicTrafficAssignmentwithInteractingUser-Classes-TheoreticalAdvancesandApplicationsusingaVaria-
tionalInequalityApproach.Ph.D.thesis,CivilEngineeringandGeosciences.
BlueVJ,AdlerJL,2001Cellularautomatamicrosimulationformodelingbi-directionalpedestrianwalkways.TransportationResearchPartB:
Methodological35(3):293–312.
BoltesM,SeyfriedA,2013Collectingpedestriantrajectories.Neurocomputing100:127–133,URLhttp://dx.doi.org/10.1016/j.neucom.
2012.01.036.
CaoS,SeyfriedA,ZhangJ,HollS,SongW,2017Fundamentaldiagramsformultidirectionalpedestrianflows.JournalofStatisticalMechanics:
TheoryandExperiment2017(3):033404.
ChakrabortyS,ReyD,MoylanE,WallerST,2018Linktransmissionmodel-basedlinearprogrammingformulationfornetworkdesign.Transporta-
tionResearchRecord0361198118774753.
ChenH,RakhaHA,2014Real-timetraveltimepredictionusingparticlefilteringwithanon-explicitstate-transitionmodel.TransportationResearch
PartC:EmergingTechnologies43:112–126.
ChenHK,HsuehCF,1998Amodelandanalgorithmforthedynamicuser-optimalroutechoiceproblem.TransportationResearchPartB:Method-
ological32(3):219–234.
ChiuYC,BottomJ,MahutM,PazA,BalakrishnaR,WallerS,HicksJ,2011Dynamictrafficassignment:Aprimer(transportationresearchcircular
e-c153).TransportationResearchE-Circular.
ColomboRM,GaravelloM,Lécureux-MercierM,2011Non-localcrowddynamics.ComptesRendusMathematique349(13-14):769–772.
CristianiE,PiccoliB,TosinA,2011Multiscalemodelingofgranularflowswithapplicationtocrowddynamics.MultiscaleModeling&Simulation
9(1):155–182.
DafermosS,1980Trafficequilibriumandvariationalinequalities.Transportationscience14(1):42–54.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 20 of 23

T. Lilasathapornkit et al.
DaganzoCF,1994Thecelltransmissionmodel: Adynamicrepresentationofhighwaytrafficconsistentwiththehydrodynamictheory.Trans-
portationResearchPartB:Methodological28(4):269–287,URLhttp://dx.doi.org/https://doi.org/10.1016/0191-2615(94)
90002-7.
DaganzoCF,1995aThecelltransmissionmodel,partii:networktraffic.TransportationResearchPartB:Methodological29(2):79–93.
DaganzoCF,1995bPropertiesoflinktraveltimefunctionsunderdynamicloads.TransportationResearchPartB:Methodological29(2):95–98.
FelicianiC,MurakamiH,NishinariK,2018Auniversalfunctionforcapacityofbidirectionalpedestrianstreams:Fillingthegapsintheliterature.
PloSone13(12):e0208496.
FlötterödG,LämmelG,2015Bidirectionalpedestrianfundamentaldiagram.TransportationresearchpartB:methodological71:194–212.
FrieszTL,BernsteinD,SmithTE,TobinRL,WieBW,1993Avariationalinequalityformulationofthedynamicnetworkuserequilibriumproblem.
Operationsresearch41(1):179–191.
FrieszTL,HanK,NetoPA,MeimandA,YaoT,2013Dynamicuserequilibriumbasedonahydrodynamicmodel.TransportationResearchPart
B:Methodological47:102–126.
FrieszTL,KimT,KwonC,RigdonMA,2011Approximatenetworkloadinganddual-time-scaledynamicuserequilibrium.TransportationResearch
PartB:Methodological45(1):176–207.
FujitaA,FelicianiC,YanagisawaD,NishinariK,2019Trafficflowinacrowdofpedestrianswalkingatdifferentspeeds.PhysicalReviewE
99(6):062307.
GentileG,2016Solvingadynamicuserequilibriummodelbasedonsplittingrateswithgradientprojectionalgorithms.TransportationResearch
PartB:Methodological92:120–147.
GentileG,etal.,2010Thegenerallinktransmissionmodelfordynamicnetworkloadingandacomparisonwiththeduealgorithm.Newdevelopments
intransportplanning:advancesinDynamicTrafficAssignment178:153.
HaghaniM,2020aEmpiricalmethodsinpedestrian,crowdandevacuationdynamics: Parti.experimentalmethodsandemergingtopics.Safety
science129:104743.
HaghaniM,2020bEmpiricalmethodsinpedestrian,crowdandevacuationdynamics:Partii.fieldmethodsandcontroversialtopics.Safetyscience
129:104760.
HaghaniM,SarviM,2018Crowdbehaviourandmotion:Empiricalmethods.TransportationresearchpartB:methodological107:253–294.
HanK,EveG,FrieszTL,2019Computingdynamicuserequilibriaonlarge-scalenetworkswithsoftwareimplementation.NetworksandSpatial
Economics19(3):869–902.
HanK,PiccoliB,SzetoW,2016Continuous-timelink-basedkinematicwavemodel: formulation,solutionexistence,andwell-posedness.Trans-
portmetricaB:TransportDynamics4(3):187–222.
HänselerFS,BierlaireM,FarooqB,MühlematterT,2014Amacroscopicloadingmodelfortime-varyingpedestrianflowsinpublicwalkingareas.
TransportationResearchPartB:Methodological69:60–80.
HänselerFS,LamWH,BierlaireM,LederreyG,NikolićM,2017Adynamicnetworkloadingmodelforanisotropicandcongestedpedestrianflows.
TransportationResearchPartB:Methodological95:149–168.
HeX,LiuHX,2012Modelingtheday-to-daytrafficevolutionprocessafteranunexpectednetworkdisruption.TransportationResearchPartB:
Methodological46(1):50–71.
HelbingD,MolnarP,1995Socialforcemodelforpedestriandynamics.PhysicalreviewE51(5):4282.
HimpeW,CorthoutR,TampèreMC,2016Anefficientiterativelinktransmissionmodel.TransportationResearchPartB:Methodological92:170–
190.
HoogendoornSP,DaamenW,KnoopVL,SteenbakkersJ,SarviM,2018Macroscopicfundamentaldiagramforpedestriannetworks:theoryand
applications.TransportationresearchpartC:emergingtechnologies94:172–184.
HoogendoornSP,vanWageningen-KesselsF,DaamenW,DuivesDC,SarviM,2015Continuumtheoryforpedestriantrafficflow: Localroute
choicemodellinganditsimplications.TransportationResearchPartC:EmergingTechnologies59:183–197.
HuangK,ZhengX,ChengY,YangY,2017Behavior-basedcellularautomatonmodelforpedestriandynamics.AppliedMathematicsandCompu-
tation292:417–424.
HughesRL,2002Acontinuumtheoryfortheflowofpedestrians.TransportationResearchPartB:Methodological36(6):507–535.
JangW,RanB,ChoiK,2005Adiscretetimedynamicflowmodelandaformulationandsolutionmethodfordynamicroutechoice.Transportation
ResearchPartB:Methodological39(7):593–620.
JinWL,2015Continuousformulationsandanalyticalpropertiesofthelinktransmissionmodel.TransportationResearchPartB:Methodological
74:88–103.
LighthillMJ,WhithamGB,1955Onkinematicwavesii.atheoryoftrafficflowonlongcrowdedroads.ProceedingsoftheRoyalSocietyofLondon.
SeriesA.MathematicalandPhysicalSciences229(1178):317–345.
LilasathapornkitT,ReyD,LiuW,SaberiM,2020Trafficassignmentproblemforfootpathnetworkswithbidirectionallinks.arXiv:2012.03389.
LoHK,SzetoWY,2002Acell-basedvariationalinequalityformulationofthedynamicuseroptimalassignmentproblem.TransportationResearch
PartB:Methodological36(5):421–443.
LongJ,GaoZ,SzetoW,2011Discretisedlinktraveltimemodelsbasedoncumulativeflows:formulationsandproperties.TransportationResearch
PartB:Methodological45(1):232–254.
LøvåsGG,1994Modelingandsimulationofpedestriantrafficflow.TransportationResearchPartB:Methodological28(6):429–443.
MahmassaniHS,SaberiM,ZockaieA,2013Urbannetworkgridlock: Theory,characteristics,anddynamics.Procedia-SocialandBehavioral
Sciences80:79–98.
MelsonCL,LevinMW,HammitBE,BoylesSD,2018Dynamictrafficassignmentofcooperativeadaptivecruisecontrol.TransportationResearch
PartC:EmergingTechnologies90:114–133.
MolyneauxN,ScarinciR,BierlaireM,2021Designandanalysisofcontrolstrategiesforpedestrianflows.Transportation48(4):1767–1807.
MoussaïdM,PerozoN,GarnierS,HelbingD,TheraulazG,2010Thewalkingbehaviourofpedestriansocialgroupsanditsimpactoncrowd
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 21 of 23

T. Lilasathapornkit et al.
dynamics.PloSone5(4):e10047.
MoustaidE,FlötterödG,2021Macroscopicmodelofmultidirectionalpedestriannetworkflows.TransportationresearchpartB:methodological
145:1–23.
MuramatsuM,IrieT,NagataniT,1999Jammingtransitioninpedestriancounterflow.PhysicaA:StatisticalMechanicsanditsApplications
267(3-4):487–498.
NagataniT,2009Freezingtransitioninbi-directionalcamodelforfacingpedestriantraffic.PhysicsLettersA373(33):2917–2921.
NewellGF,1993Asimplifiedtheoryofkinematicwavesinhighwaytraffic,parti:Generaltheory.TransportationResearchPartB:Methodological
27(4):281–287.
NieYM,ZhangHM,2010Solvingthedynamicuseroptimalassignmentproblemconsideringqueuespillback.NetworksandSpatialEconomics
10(1):49–71.
NogalM,O’ConnorA,CaulfieldB,Martinez-PastorB,2016Resilienceoftrafficnetworks:Fromperturbationtorecoveryviaadynamicrestricted
equilibriummodel.ReliabilityEngineering&SystemSafety156:84–96.
NowakS,SchadschneiderA,2012Quantitativeanalysisofpedestriancounterflowinacellularautomatonmodel.PhysicalreviewE85(6):066128.
NowakS,SchadschneiderA,2013Acellularautomatonapproachforlaneformationinpedestriancounterflow.TrafficandGranularFlow’11,
149–160(Springer).
RaadsenMP,BliemerMC,2019Continuous-timegenerallinktransmissionmodelwithsimplifiedfanning, partii: Event-basedalgorithmfor
networks.TransportationResearchPartB:Methodological126:471–501.
RaadsenMP,BliemerMC,BellMG,2016Anefficientandexactevent-basedalgorithmforsolvingsimplifiedfirstorderdynamicnetworkloading
problemsincontinuoustime.TransportationResearchPartB:Methodological92:191–210.
RanB,BoyceDE,LeBlancLJ,1993Anewclassofinstantaneousdynamicuser-optimaltrafficassignmentmodels.OperationsResearch41(1):192–
202.
RanB,HallRW,BoyceDE,1996Alink-basedvariationalinequalitymodelfordynamicdeparturetime/routechoice.TransportationResearchPart
B:Methodological30(1):31–46.
RichardsPI,1956Shockwavesonthehighway.Operationsresearch4(1):42–51.
Saberi M, Aghabayk K, Sobhani A, 2015 Spatial fluctuations of pedestrian velocities in bidirectional streams: Exploring the effects of self-
organization.PhysicaA:StatisticalMechanicsanditsApplications434:120–128,URLhttp://dx.doi.org/10.1016/j.physa.2015.
04.008.
SaberiM,MahmassaniHS,2014Exploringareawidedynamicsofpedestriancrowds:three-dimensionalapproach.Transportationresearchrecord
2421(1):31–40.
SaeedmaneshM,GeroliminisN,2017Dynamicclusteringandpropagationofcongestioninheterogeneouslycongestedurbantrafficnetworks.
Transportationresearchprocedia23:962–979.
SchwandtH,HuthF,BärwolffG,2013Amacroscopicmodelforintersectingpedestrianstreamswithtacticalandstrategicalredirection.AIP
ConferenceProceedings,volume1558,2209–2212(AmericanInstituteofPhysics).
SeyfriedA,SteffenB,KlingschW,BoltesM,2005Thefundamentaldiagramofpedestrianmovementrevisited.JournalofStatisticalMechanics:
TheoryandExperiment2005(10):P10002–P10002,URLhttp://dx.doi.org/10.1088/1742-5468/2005/10/p10002.
ShahhoseiniZ,SarviM,SaberiM,2018Pedestriancrowddynamicsinmergingsections:Revisitingthe“faster-is-slower”phenomenon.Physica
A:StatisticalMechanicsanditsApplications491:101–111.
SmitsES,BliemerMC,PelAJ,vanAremB,2015Afamilyofmacroscopicnodemodels.TransportationResearchPartB:Methodological74:20–39.
TaherifarN,HamedmoghadamH,SreeS,SaberiM,2019Amacroscopicapproachforcalibrationandvalidationofamodifiedsocialforcemodel
forbidirectionalpedestrianstreams.TransportmetricaA:TransportScience1–28.
TampèreCM,CorthoutR,CattrysseD,ImmersLH,2011Agenericclassoffirstordernodemodelsfordynamicmacroscopicsimulationoftraffic
flows.TransportationResearchPartB:Methodological45(1):289–309.
TaoY,DongL,2017Acellularautomatonmodelforpedestriancounterflowwithswapping.PhysicaA:StatisticalMechanicsanditsApplications
475:155–168.
TongC,WongS,2000Apredictivedynamictrafficassignmentmodelincongestedcapacity-constrainedroadnetworks.TransportationResearch
PartB:Methodological34(8):625–644.
TordeuxA,LämmelG,HänselerFS,SteffenB,2018Amesoscopicmodelforlarge-scalesimulationofpedestriandynamics.Transportationresearch
partC:emergingtechnologies93:128–147.
TransportforNSW,2013Sydneycitycentreaccessstrategy.NSWGovernment.
vanderGunJP,PelAJ,vanAremB,2017Extendingthelinktransmissionmodelwithnon-triangularfundamentaldiagramsandcapacitydrops.
TransportationResearchPartB:Methodological98:154–178.
WardropJG,1952Roadpaper.sometheoreticalaspectsofroadtrafficresearch.Proceedingsoftheinstitutionofcivilengineers1(3):325–362.
WuX,LiuHX,2011Ashockwaveprofilemodelfortrafficflowoncongestedurbanarterials.TransportationResearchPartB:Methodological
45(10):1768–1786.
XiongM,LeesM,CaiW,ZhouS,LowMYH,2010Hybridmodellingofcrowdsimulation.ProcediaComputerScience1(1):57–65.
YildirimogluM,GeroliminisN,2013Experiencedtraveltimepredictionforcongestedfreeways.TransportationResearchPartB:Methodological
53:45–63.
YildirimogluM,SirmatelII,GeroliminisN,2018Hierarchicalcontrolofheterogeneouslarge-scaleurbanroadnetworksviapathassignmentand
regionalrouteguidance.TransportationResearchPartB:Methodological118:106–123.
YpermanI,LoggheS,ImmersB,2005Thelinktransmissionmodel:Anefficientimplementationofthekinematicwavetheoryintrafficnetworks.
Proceedingsofthe10thEWGTMeeting,122–127(PoznanPoland).
YpermanI,TampereCM,ImmersB,2007Akinematicwavedynamicnetworkloadingmodelincludingintersectiondelays.Technicalreport,
KatholiekeUniversiteitLeuven.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 22 of 23

T. Lilasathapornkit et al.
ZhangJ,KlingschW,SchadschneiderA,SeyfriedA,2012Orderinginbidirectionalpedestrianflowsanditsinfluenceonthefundamentaldiagram.
JournalofStatisticalMechanics:TheoryandExperiment2012(02):P02002.
ZhangQ,2015Simulationmodelofbi-directionalpedestrianconsideringpotentialeffectaheadandbehind.PhysicaA:StatisticalMechanicsand
itsApplications419:335–348.
ZhangX,WengW,YuanH,ChenJ,2013Empiricalstudyofaunidirectionaldensecrowdduringarealmassevent.PhysicaA:StatisticalMechanics
anditsApplications392(12):2781–2791.
ZhuF,UkkusuriSV,2015Alinearprogrammingformulationforautonomousintersectioncontrolwithinadynamictrafficassignmentandconnected
vehicleenvironment.TransportationResearchPartC:EmergingTechnologies55:363–378.
T. Lilasathapornkit et al.: PreprintsubmittedtoElsevier Page 23 of 23