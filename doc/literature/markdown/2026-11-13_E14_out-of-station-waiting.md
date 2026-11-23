CommunicationsinTransportationResearch2(2022)100052
ContentslistsavailableatScienceDirect
Communications in Transportation Research
journalhomepage:www.journals.elsevier.com/communications-in-transportation-research
Full Length Article
Quantifying out-of-station waiting time in oversaturated urban
metro systems
Kangli Zhua,b,1, Zhanhong Chenga,1, Jianjun Wub, Fuya Yuanb, Lijun Suna,*
aDepartmentofCivilEngineering,McGillUniversity,Montreal,Quebec,H3A0C3,Canada
bStateKeyLaboratoryofRailTrafficControlandSafety,BeijingJiaotongUniversity,Beijing,100044,China
A R T I C L E I N F O A B S T R A C T
Keywords: Metro systems in megacities such as Beijing, Shenzhen, and Guangzhou are under great passenger demand
Metrowaitingtime pressure. During peak hours, it is common to see oversaturated conditions (i.e., passenger demand exceeds
Smartcarddata networkcapacity)andapopularcontrolinterventionistorestricttheenteringratebysettingupout-of-station
Publictransport
queueingwithcrowdcontrolbarriers.Theout-of-stationwaitingcanmakeupasubstantialproportionoftotal
Crowdmanagement
traveltimebutisoftenignoredintheliterature.Quantifyingout-of-stationwaitingisimportanttoevaluatingthe
Gaussianprocesses
socialbenefitandcostofmetroservices;however,out-of-stationwaitingisdifficulttoestimatebecauseitleaves
no trace in smart card transactions of metros. In this study, we estimate the out-of-station waiting time by
leveragingtheinformationfromasmallgroupoftransferpassengers—thosewhotransferfromnearbybusroutes
tothemetrostation.Basedonthetransferintervalofthissmallgroup,weinfertheout-of-stationwaitingtimefor
allpassengersbyaGaussianProcessregressionandthenusetheestimatedout-of-stationwaitingtimetobuild
queueingdiagrams.WeapplyourmethodtotheTiantongyuanNorthstationofBeijingmetro;resultsshowthat
themaximumout-of-stationwaitingtimecanreach15min,andthemaximumqueuelengthcanbeover3000
passengers.Wefindout-of-stationwaitingcancausesignificanttravelcostsandthusshouldbeconsideredin
analyzingtransitperformance,modechoice,andsocialbenefits.Tothebestofourknowledge,thispaperisthe
firstquantitativestudyforout-of-stationwaitingtime.
1. Introduction integrating the metro network with the bus network to minimize the
impactofservicedisruptions(Jinetal.,2014,2015).
Asthebackboneoftransportationsystemsinmegacities,metrosys- Despite the tremendous efforts in increasing operational capacity,
tems play a critical role in meeting the increasing demand of urban somemetrosystemsarestilloperatedinanoversaturatedcondition(Shi
mobility.Forexample,theBeijingmetro—anetworkconsistsof22lines et al., 2019), which is purely due to the fact that even the optimized
and391stations—hasanaveragedailyridershipofmorethan10million capacitycannotsatisfytheburstofpassengerdemand.Asaresult,itis
bytheendof2019(Wikipediacontributors,2019a).Tobettersatisfythe commontoseeovercrowdedplatformswithleft-behindpassengerswho
massive passenger demand, numerous measures have been taken to havetowaitformorethanonetraintogetonboardduringpeakhours
maximizetheoperationalcapacity,suchasreducingpeak-hourheadway, (Zhuetal.,2018).Intheseextremescenarios,safetymeasuresneedtobe
increasingtrainspeed,andremovingseatsformorestandingspace.In takentopreventovercrowdednessontheplatformandoperationalrisks
addition to these engineering practices, recent research also shows andensurethe smoothoperationof the system.Flowcontrolis alsoa
increasinginterestindevelopingoptimizationstrategiesfortheopera- measuretokeepsafesocialdistancetopreventthespreadofinfectious
tionoflarge-scalemetrosystems,suchasdesigningbettertimetablesand diseaseinpublictransit(Ho€rcheretal.,2021).Acommonflow-control
schedules(NiuandZhou,2013;Sunetal.,2014;Yinetal.,2016),syn- measureisout-of-stationqueueing—passengersarecompelledtoqueue
chronizingdifferentlinestoreducetransfertime(Kangetal.,2015),and outside of a metro station before entering the metro station (see Guo
* Correspondingauthor.
E-mailaddresses:zhukangli@bjtu.edu.cn(K.Zhu),zhanhong.cheng@mail.mcgill.ca (Z.Cheng),jjwu1@bjtu.edu.cn(J.Wu),16114200@bjtu.edu.cn (F.Yuan),
lijun.sun@mcgill.ca(L.Sun).
1 Contributedequally.
https://doi.org/10.1016/j.commtr.2022.100052
Received23November2021;Receivedinrevisedform24January2022;Accepted24January2022
Availableonline9March2022
2772-4247/©2022TheAuthor(s).PublishedbyElsevierLtdonbehalfofTsinghuaUniversityPress.ThisisanopenaccessarticleundertheCCBY-NC-NDlicense
(http://creativecommons.org/licenses/by-nc-nd/4.0/).

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
et al., 2015; Bueno-Cadena and Mun~oz, 2017; Jiang et al., 2018; Zou 2. Literaturereview
etal.,2018;Xuetal.,2019).Itisreportedthattheout-of-stationwaiting
timeofafewmetrostationsinBeijing,Guangzhou,andShenzhencanbe Most modern metro systems adopt a fare gantry-based smart card
uptomorethan10minatpeakhours(Lin,2021;Li,2015). system, which generates a continuous flow of transactions registering
Quantifying passenger waiting time in metro systems is crucial for whenandwherepassengersstarttheirtrips(Pelletieretal.,2011).Given
evaluating service quality/performance and understanding passengers’ therichinformationcollected,smartcarddatahasbeenwidelyusedin
choicebehavior.Intermsoftheeconomicevaluationofpublictransport understanding individual travel behavior and enhancing the planning
services,waitingtimeisalsoacriticalcomponentinassessingthesocial and operationof metro systems (e.g., Niu and Zhou, 2013; Sun et al.,
benefit/costofdifferentplanningandoperationstrategies.Intheliter- 2014;Jinetal.,2014;Kangetal.,2015;Jinetal.,2015;Yinetal.,2016).
ature, many methods have been developed to estimate the in-station Inthe following,wereviewthe application ofsmartcarddatain esti-
waiting time or transfer time of metro systems using individual-based matingwaitingtimeandinferringroutechoicesinmetrosystems.
smartcardtransactions(Sunetal.,2012,2015;SunandXu,2012;Zhu Thewaitingtimeofametrosystemisacrucialindicatorfortransit
etal.,2018;Quetal.,2020).However,despitethatout-of-stationwaiting servicequality,anditisalsoakeydeterminantforpassengerroutechoice
maycoverasubstantialproportionofoveralltraveltimeandtheexpe- behavior (Wardman, 2004). Many methods have been developed to
rienceismuchmoreunpleasantthanwaitinginsidethetrainstation(e.g., estimatingwaitingtimesfromsmartcarddata.Typically,thesemethods
underbadweather(Zhangetal.,2021)),ithasreceivedlittleattentionin decompose the time interval between tapping-in (at origin) and
the research. This is primarily due to that out-of-station waiting time tapping-out(atdestination)intowaitingtime,onboardtime,andtransfer
cannot be inferred directly from smart card transactions of metro sys- time using certain regression techniques and side information (e.g.,
tems,sinceout-of-stationwaitinghappensbeforeapassengertapsintoa timetables of trains). In the meanwhile, these methods usually also
metro station. Although one can conduct field surveys to measure outputtheroutechoiceofeachtrip.Forexample,Kusakabeetal.(2010)
out-of-stationwaiting,thesurveyapproachisverytime-consumingandit combinedsmartcarddatawithtraintimetablestoestimatewhichtrainis
cannotcollectdatacontinuouslyforlong-termmonitoring. boardedbyeachindividualtraveler.Sunetal.(2012)proposedalinear
The goal of this research is to develop a data-driven method for regression model to decompose travel time and applied this model to
quantifyingout-of-stationwaitingtimeusingsmartcarddata.Toaddress estimatethespatiotemporalloadingprofileoftrains.SunandXu(2012)
theaforementionedchallenges,weproposeanaccessibleandaccurate used smart card data to study travel time reliability and proposed a
method by combining the smart card data from both bus and metro probabilistic mixture modelto inferpassengerroute choice.Sunet al.
systems. Our key idea is to considerthose passengers who transferred (2015) developed a probabilistic generative model of trip time obser-
fromanearbybusstoptothemetrostationasaproxy,whosetransfer vationscharacterizingboththerandomnessoflinktraveltimeandroute
timecanbeestimatedasthetimeintervalfromthefirsttapping-outon choicebehavior.Thismodelcanbeusedasapassengerflowassignment
the bus to the next tapping-in at the metro station. In detail, we first framework for service planning and operation. Krishnakumari et al.
identifythesetransferpassengersusingsmartcarddata.Next,thetime (2020)developedalinearregressionmethodthatestimatesthedelayat
intervalbetweenthebustap-outandthemetrotap-inisusedtoestimate eachmetrostation,link,andtransfer.
theout-of-stationqueueingtime.Tohandlethenoiseinthedataandto There is also research on the waiting time for buses and transfers.
extendtheestimationtoallpassengers,weassumethelatenttrueout-of- Earlyresearchersestimatedtheaveragebuswaitingtimeasafunctionof
stationwaitingtimeisacontinuousfunctionoftimeandestimateitwith bus headway (e.g., Osuna and Newell, 1972; Newell, 1974; Hickman,
aGaussianProcessregressionwithaStudent-tlikelihood.Moreover,the 2001) by assuming uniform passenger arrival and independent bus
estimatedout-of-stationwaitingtimeisusedtobuildqueueingdiagrams headway. Amin-Naseri and Baradaran (2015) relaxed the assumptions
forfurtheranalysis.WepresentacasestudyfortheTiantongyuanNorth regarding the passenger arrival and the independence of headway to
station of Beijing metro. We find the maximum out-of-station waiting improvetheformulation-basedmethod.Wepulanonetal.(2019)utilized
timeisaround15min,andthemaximumqueuelengthcanreach3000 thefirstandlastobservationbyWifidetectorsinstalledatbusstopsto
passengers.Lastly,weuseasimulationtotesttheaccuracyofthepro- estimatetheaveragewaitingtimeatbusstations.Intermsofmulti-modal
posedmethod. trips,moststudiesfocusonevaluatingthetransfertimeorwalkingtime.
Tothebestofourknowledge,thisisthefirstquantitativestudyfor Forexample,ChangandHsu(2001)proposedamathematicalmodelto
out-of-stationwaitingtimeestimation.Thecontributionofthispaperis analyzethewaitingtimeatintermodaltransitstations.Hsu(2010)found
three-fold. First, there is a lack of research on quantifying out-of- thetransferwaitingtimeismainlydeterminedbythecapacityandthe
station waiting time in metro systems; we use transfer passengers headway of connected services by a simulation. (Guo et al., 2011)
from the bus to the metro as a proxy and apply Gaussian Process developedamathematicalmodeltocalculatetheaveragewaitingtime
regressiontoestimatethemetroout-of-stationwaitingtime.Ourdata- forpassengerstransferringfromrailtobuses.(Wahaballaetal.,2021)
driven method can be used for large-scale and long-term monitoring. usedastochasticfrontiermodeltoestimatethetransferwalkingtimeand
Second, we combine out-of-station waiting time with a queueing dia- waiting time distributions between bus stops and rail stations. Eltved
gram to estimate more criteria like queue length and arrival rate, etal.(2021)usedsmartcarddatatoestimatethewalkingtimedistri-
supporting better service adjustments. Lastly, we show by real-world butionsfortransfersfrombustorailplatformwiththeconsiderationof
data that out-of-station waiting is a non-negligible part of the total possibleintermediateactivities.
traveltimeforover-saturatedmetrostations;moreattentionshouldbe Thewaitingtimeandroutechoiceinanoversaturatedmetrosystem
paid on this underestimated phenomenon. We also summarize poten- aremorecomplex.Forinstance,passengersmaytravelbackwardtoan
tial solutions for out-of-station queueing. uncrowdedstationtofindaseatandthentravelforward.Tirachinietal.
The rest of the paper is organized as follows. Section 2 reviews (2016)investigatedthisinterestingbackwardtravelingphenomenonand
relevantworksandpresentstheresearchgap.Section3introducesthe estimatedthedisutilityofsittingandstanding(andalsolevelofcrowd-
background and the problem. Section 4 presents the modeling frame- edness)inmetrotrains.Besides,passengersoftenhavetowaitformul-
workofout-of-stationwaitingtimeestimation.InSection5,wepresent tiple trains to get on board. Zhu et al. (2018) and Ma et al. (2019)
a case study of the Tiantongyuan metro stations in Beijing; a simula- developed data-driven methods to estimate the number of left-behind
tionisconductedtotesttheaccuracyoftheproposedmodel.Next,we passengersinmetrosystems.Quetal.(2020)alsostudiedthewaiting
discuss potential solutions for the out-of-station waiting in Section 6. timeofleft-behindpassengers;theyfoundpassengers’waitingtimein
Finally, Section 7 summarizes the paper and provides future research peak hours is much longer than the metro headway. Mo et al. (2020)
directions. proposed a performance monitoring framework that incorporates the
numberofleft-behindpassengers.
2

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Theaforementionedstudieshaveproposedvariousmethodstoesti- AsillustratedinFig.3,weseparatealltheincomingpassengersata
matethewaitingtime,transfertime,orroutechoicefromvariousdata metrostationintotwogroups:(G1)directpassengerswhodonothavea
sources. However, the out-of-station waiting time in metro trips is a previousbustransferand(G2)transferpassengersthatcomingfroma
specialphenomenoncausedbyoversaturateddemandandin-flowcon- nearbybusstop.Foradirectpassengeri,weonlyknowthetap-intime
trol, which is not evaluated in the literature. And most above models tin,iatthemetrofaregantry,butwehavenoinformationabouttheout-of-
(e.g., walking time estimation models) do not work under this special stationqueueing.Foratransferpassengeri,wecanknowthemetrotap-
scenario. Therefore, we developed a new approach that combines the intimetin,i,thebustap-outtimetout,i,andthetransferdurationdtransfer,i
¼tin,i (cid:2)tout,i(weusetforatimestampanddforatimeduration/interval).
smartcarddatafrombusandmetrosystemstoinfertheout-of-station
waitingtimeinthemetrosystem. In addition, we can estimate the out-of-station waiting duration for a
passengerinG2bysubtractingthewalkingtimedwalk,ibetweenthebus
| 3. Background |     |     |     |     |     |     |     | stopandthemetrostationfromthetransferduration. |                  |     |             |            |              |
| ------------- | --- | --- | --- | --- | --- | --- | --- | ---------------------------------------------- | ---------------- | --- | ----------- | ---------- | ------------ |
|               |     |     |     |     |     |     |     | Typically,                                     | G2 only accounts |     | for a small | percentage | of the total |
BeijingMetroisoneofthebusiestmetrosystemsintheworld.During boarding passengers. Therefore, we regard G2 as a small sample set
|             |               |     |          |          |              |     |                | drawn from | total passengers | and | use it to | estimate | the out-of-station |
| ----------- | ------------- | --- | -------- | -------- | ------------ | --- | -------------- | ---------- | ---------------- | --- | --------- | -------- | ------------------ |
| rush hours, | the ridership |     | at a few | stations | is extremely |     | high that pas- |            |                  |     |           |          |                    |
waitingprofileforallboardingpassengers.Indoingso,weneedto(1)
| sengers haveto | queueforquitealongtimeoutsidethe |     |     |     |     |     | stationbefore |     |     |     |     |     |     |
| -------------- | -------------------------------- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- |
accuratelyestimatetheout-of-stationwaitingtimeforallboardingpas-
enteringthemetrostation(seeFig.1).Forexample,theTiantongyuan
|     |     |     |     |     |     |     |     | sengers and | (2) develop | a method | to analyze | queueing | profile. We |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ----------- | -------- | ---------- | -------- | ----------- |
areaofBeijingisoneofthelargestresidentialhubsinChina;ithasatotal
populationof700000in2019(Wikipediacontributors,2019b).There introducethemethodologiesforthesetasksinSection4.
| are three metro | stations, |     | Tiantongyuan |     | North (TTY-N), |     | Tiantongyuan |     |     |     |     |     |     |
| --------------- | --------- | --- | ------------ | --- | -------------- | --- | ------------ | --- | --- | --- | --- | --- | --- |
(TTY),andTiantongyuanSouth(TTY-S),inthisarea.Duetothelarge 4. Modelingframework
| number of | commuting | passengers, |     | all three | stations | are | oversaturated |     |     |     |     |     |     |
| --------- | --------- | ----------- | --- | --------- | -------- | --- | ------------- | --- | --- | --- | --- | --- | --- |
duringmorningpeakhoursonweekdays.Inthispaper,weusetheTTY-N This section elaborates the methods for profiling the out-of-station
stationasanexampletodemonstrateourproposedsolutiontoquantify waiting time using smart card data. First, in Section 4.1, we illustrate
out-of-stationwaitingtime.ThelocationoftheTTY-Nstationisshownin theimpactofnoiseinthedataandproposeaGaussianProcessregression
fortheout-of-stationwaitingtimeestimation.Then,inSection4.2,we
Fig.2.BecausetheTTY-NstationisthenorthernterminusofMetroLine
|                     |     |                    |     |     |              |     |              | introduce | the idea of using | a queueing | diagram | to analyze | the out-of- |
| ------------------- | --- | ------------------ | --- | --- | ------------ | --- | ------------ | --------- | ----------------- | ---------- | ------- | ---------- | ----------- |
| 5, the boardingrate |     | inthemorningpeakis |     |     | controlledto |     | alleviatethe |           |                   |            |         |            |             |
stationwaiting.
| overcrowdedness | on  | the | platform | and to | prevent | the serviceat | down- |     |     |     |     |     |     |
| --------------- | --- | --- | -------- | ------ | ------- | ------------- | ----- | --- | --- | --- | --- | --- | --- |
streamstationsbeoverwhelmed;thisisalsooneofthereasonsforthe
out-of-station queueing. Without this flow-control intervention, the 4.1. Gaussianprocessforwaitingtimeestimation
trainswillbefullyloadedatdeparture,leavingnocapacityforpassengers
waitingatthesubsequent/downstreamstations. Theout-of-stationwaitingtimeofapassengeriinG2canberoughly
The public transit system in Beijing uses a distance-based fare estimatedbydtransfer,i (cid:2)dwalk,i, andwereferitasthe observedwaiting
scheme. Therefore, passengers need to tap their smartcards or tickets timeforsimplicity.Fig.4showstheobservedwaitingtimeatdifferent
whengettingonandoffabusandwhenenteringandleavingametro metrotap-intimes,whereweregardthewalkingtimedwalkasaconstant
station.UsefulinformationinsmartcarddataincludesanonymousIDs, anddetermineitbythemedianvalueofalldtransferduring12:00–4:00
origin/destination,andtimestampsoftapping-in/-out.Forbustrips,the p.m.(observingthatnoout-of-stationwaitingatoff-peakhours).Wecan
transactionsalsorecordtheIDofthebus.NotethatuserIDsareconsis- see the observed waiting time is much higher in the morning peak.
tentinbothmetroandbussystems,sothatwecanlinktripsfromboth However,thereissubstantialnoiseintheobservedwaitingtime.Evenin
significant
systemsforaparticularuser.Nextweshowhowtoestimatetheout-of- a short period of time, there are discrepancies between
station waiting time by combining the smart card data from both bus differentobservations.Sourcesofnoiseincludedifferentwalkingspeeds,
andmetrosystems. unsynchronized clocks between smart card readers, intermediate
Fig.1. ThequeueoutsidetheTiantongyuanmetrostation.Phototakenat8:14onThursday,October31,2019.
3

Fig.2. ThelocationoftheTiantongyuanNorthmetrostationandanearbybusstop.
Fig.3. Anillustrationofout-of-stationqueueingofa
metrostation.G1meansdirectpassengerswithouta
previous bus trip. G2 represents transfer passengers
comingfromapreviousbustrip.Rednumberstothe
left side give the bus tap-out time tout, and blue
numberstotherightsidegivethetap-intimetinofthe
metrostation.Weestimatetheout-of-stationqueueing
timeforbothG1andG2basedonthetinandtoutofG2.
(Forinterpretationofthereferencestocolourinthis
figurelegend,thereaderisreferredtotheWebversion
ofthisarticle.)
30
20
10
0
8:00 10:00 12:00 14:00 16:00 18:00 20:00
activities,andsomepassengersmay“tap-out”beforethebusarrivesat movingaverageis not agoodestimationbecauseofthe noise; awell-
thebusstoptospeedupthealighting.Amovingaverage(MA)estimation foundedmethodisrequiredforout-of-stationwaitingtimeestimation.
ofout-of-stationwaitingisshowninFig.4,wecanseethecurveisjagged WeuseaGaussianProcess(GP)regression(WilliamsandRasmussen,
(affectedbythebustimetable),andtheoff-peakhourshavesignificant 2006) to estimate the out-of-station waiting time. A GP is a
out-of-stationwaiting(notinlinewiththeactualsituation).Therefore, non-parametric Bayesian model that defines a distribution over
)nim(
emit
gnitiaw
devresbO
K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Observations
Moving average
Waiting=0
Fig.4. Theobservedout-of-stationwaitingtime(i.e.,dtransfer (cid:2)dwalk)andthemovingaverageofnearest30datapointsatdifferentmetrotap-intimesinaworkday.
4

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
functions. Gaussian processes are very flexible and can approximate and Rasmussen, 2006, Section 3.4; Vanhatalo et al., 2009) as imple-
complexfunctionsusingvariouskindsofkernelsandlikelihoods.Most mentedinGPy(GPy,since2012)fortheapproximateinference.Next,for
importantly,aGPisaprobabilisticapproachthatalsogivesconfidence newpassengerswithmetrotap-intimest*,wecancalculatetheposterior
intervalsfortheestimatedvalues.Inthepresenceofsuchahighlevelof distributionpðf jy;t;t Þoftheir“true”out-of-stationwaitingtime.The
|     |     |     |     |     |     |     |     |     |     | * * |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
noise,theconfidenceintervalsgivenbytheGPareparticularlyusefulfor posteriordistributionpðf jy;t;t ÞisamultivariateGaussian,butwhose
|     |     |     |     |     |     |     |     |     |     | *   | *   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
judgingwhethertheout-of-stationwaitingtimeestimationofacertain meanandvariancecanonlybeapproximatedobtained(e.g.,usingthe
periodisreliable;thisiswhywechooseGPforthistaskinsteadofother Laplaceapproximation,seeVanhataloetal.,2009;Jyl€ankietal.,2011).
^
machinelearningmodels.WereferreaderstothebookbyWilliamsand We use the posterior mean as a point estimation fðt Þ for the
*
Rasmussen(2006)formoreinformationaboutGaussianProcesses. out-of-stationwaitingtime,referredtoastheestimatedwaitingtimein
LetyðtÞbetheobservedwaitingtimeforapassengerwithmetrotap-
thefollowing.Andtheposteriorvarianceisusedtocalculateconfidence
intimet.Foreaseofdescription,thetimetinhereandaftermeansthe intervalsforestimatedwaitingtime.
metrotap-intimeifnototherwisespecified.Theobservedwaitingtime
canbedecomposedintoalatent“true”waitingtimef(t)andanoiseterm
|     |     |     |     |     |     |     |     | 4.2. | Queueingdiagram |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --------------- | --- | --- | --- | --- | --- |
ϵ:
yðtÞ¼fðtÞþϵ: The out-of-station waiting phenomenon at a metro station is a
(1)
|     |     |     |     |     |     |     |     | queueing |     | process with varying | arrival | rate and | service | rate. To better |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | -------------------- | ------- | -------- | ------- | --------------- |
“true” fðtÞ analyzethereasonandtheimpactoftheout-of-stationqueue,wefurther
| We assume | the | out-of-station |     | waiting | time | is a continuous |     |     |     |     |     |     |     |     |
| --------- | --- | -------------- | --- | ------- | ---- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
functionoftime.Weneedtoinferthelatent“true”waitingtimegiventhe establish a queueing diagram based on the estimated waiting time, as
observedwaitingtime.Indoingso,weimposeaGPpriortofðtÞ,meaning illustratedinthevirtualexampleofFig.5.
thefunction'svaluesfðtÞ¼½fðt Þ;fðt Þ;…;fðt Þ(cid:3)> foranyfinitecollection WeusedthevirtualexampleinFig.5toillustratehowtoestablisha
|     |     |     | 1 2 |     | n   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t¼½t ;t ;…;t (cid:3)> queueingdiagramfromtheestimatedout-of-stationwaitingtime.Fig.5
| of inputs | 1 2 | n   | have a joint | multivariate |     | Gaussian | distribu- |     |     |     |     |     |     |     |
| --------- | --- | --- | ------------ | ------------ | --- | -------- | --------- | --- | --- | --- | --- | --- | --- | --- |
(a)showsthequeueingdiagram,wherethedeparturecurveindicatesthe
tion.Wewillwrite
servicerateatthemetrogantries.BecausethesmartcarddatainBeijing
fðtÞ(cid:4)GPðμðtÞ;kðt;t0ÞÞ; containpassengers'tap-intimes, the departure curveis directlyrecon-
(2)
|     |     |     |     |     |     |     |     | structed | from | passengers’ metro | tap-in | records. | The passenger | arrival |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ---- | ----------------- | ------ | -------- | ------------- | ------- |
μðtÞ kðt;t0Þ curveisnotdirectlyavailablefromthedatabutcanbeinferredfromthe
| where | is the | mean function | and |     | is the | covariance/kernel |     |     |     |     |     |     |     |     |
| ----- | ------ | ------------- | --- | --- | ------ | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- |
function.Byconvention,themeanfunctionissettozero,i.e.,μðtÞ ¼0. metrotap-intimeandtheout-of-stationwaitingduration.Forexample,
|                    |     |           |           |     |          |      |          | the | point | B in Fig. 5 represents | a passenger |     | that tapped | in the metro |
| ------------------ | --- | --------- | --------- | --- | -------- | ---- | -------- | --- | ----- | ---------------------- | ----------- | --- | ----------- | ------------ |
| For the covariance |     | function, | we choose | the | commonly | used | squared- |     |       |                        |             |     |             |              |
^ fðt Þ
exponential(SE)kernel: stationattB;wecanestimatehis/herout-of-stationwaitingduration B
|     |     |     | !   |     |     |     |     | bytheGPmodeldescribedinSection4.1,asshowninFig.5(b).The |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
(cid:1) (cid:3) (cid:3)ℓ;λ2 (cid:4) ðt(cid:2)t0Þ2 segment|AB|inthequeueingdiagrammeanstheout-of-stationwaiting
| k t;t0 | ¼λ2exp | (cid:2) | ;   |     |     |     | (3) |     |     |     |     |     |     |     |
| ------ | ------ | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2ℓ2 duration,wecanthuscalculatethearrivaltimeforthispassenger(point
|     |     |     |     |     |     |     |     |       | (cid:2)^ | fðt Þ.Thearrivalcurvecanthusbeobtainedbyconnectingthe |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | -------- | ----------------------------------------------------- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     | A)byt | B        | B                                                     |     |     |     |     |
wherethelengthscaleℓandthevarianceλ2aretwohyperparameters
|     |     |     |     |     |     |     |     | estimated |     | arrival times of | all passengers. | Note | we use | the estimated |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | ---------------- | --------------- | ---- | ------ | ------------- |
thatshouldbecalibratedbydata.ThissimpleSEkernel(onlytwopa- waitingtimeinsteadoftheobservedwaitingtimeforbothG1andG2to
rameters) works pretty well for approximating continuous functions avoidtheimpactofnoiseinthedata.
(Micchellietal.,2006).ThecovarianceinEq.(3)islargerfortwoclosert The queueing diagram provides important information much more
andt0,indicatingpassengersthatenterthemetrostationataclosertime thanjustavisualization.Forexample,theslopeofthedeparturecurve
aremorelikelytohavemoresimilarwaitingtime.WecanseeaGPis representstheservicerateatthemetroentrance,theslopeofthearrival
fullyspecifiedbythemeanandcovariancefunctionsanddoesnotimpose curve means the arrival rate. The horizontal distance (e.g., |AB|) and
anyassumptionontheformofthefunctionfðtÞ. vertical distance (e.g., |AC|) between the two curves represent the
Whenusingani.i.d.Gaussiandistributionforthenoisetermϵ,the waitingtimeandthequeueinglength,respectively.Moreover,thearea
betweenthetwocurvesrepresentsthetotalwaitingtimeofallpassen-
posteriorofthelatentvariablef(t)canbesolvedanalytically.However,
thisconvenientapproachisverysensitivetooutliersandisnotappro- gers.Next,wewillbuildqueueingdiagramstoanalyzetheout-of-station
priateforourdata.Tomakearobustestimationforthe“true”waiting
queueingattheTTY-Nstation.
time,weassumethenoiseisazero-meani.i.d.Student-tdistributionwith
along-tailprobabilitydensityfunction(Jyl€ankietal.,2011):
|     |     |     |     |     |     |     |     | 5.  | Results |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
(cid:1) (cid:4)
|     |     | (cid:6) | (cid:7) (cid:2)νþ |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ------- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Γ ν þ 1 ϵ2 2 1 Inthissection,wepresenttheresultsfortheout-of-stationqueueing
| pðϵjν;σÞ¼ | (cid:1) (cid:4) p 2 ffiffiffiffiffi | 1þ  | ;   |     |     |     | (4) |     |     |     |     |     |     |     |
| --------- | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Γ ν πνσ νσ2 attheTTY-Nmetrostation.Firstly,thedataandthedemandpatternat
2
|     |     |     |     |     |     |     |     | the | TTY-N | station are introduced | in Section |     | 5.1. Next, | Section 5.2 ex- |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | ---------------------- | ---------- | --- | ---------- | --------------- |
where ν is the degreesof freedomandσ the scale parameter(Gelman hibits the out-of-station waiting time estimated by GP regressions.
Finally,weanalyzethequeueingprocessinthemorningpeakanddiscuss
etal.,2013).
Eqs.(1)–(4)describetheGPregressionwithaStudent-tlikelihood.
possiblesolutionsinSection5.3.
Givenasetofobservedwaitingtimesyatmetrotap-intimet,thefour
hyperparametersθ¼{ℓ,λ2,ν,σ}canbeoptimizedbymaximizingthelog
|     |     |     |     |     |     |     |     | 5.1. | Datadescription |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --------------- | --- | --- | --- | --- | --- |
marginallikelihood
|                 |     | Z                 |     |     |     |     |     |       | Basedontheavailabledata,weselectafive-dayperiodfromAugust |                  |                    |     |                 |              |
| --------------- | --- | ----------------- | --- | --- | --- | --- | --- | ----- | --------------------------------------------------------- | ---------------- | ------------------ | --- | --------------- | ------------ |
| logpðyjt;θÞ¼log |     | pðyjfÞpðfjt;θÞdf: |     |     |     |     |     |       |                                                           |                  |                    |     |                 |              |
|                 |     |                   |     |     |     |     | (5) | 3rd   | to 8th,                                                   | 2015, to analyze | the out-of-station |     | queueing        | at the TTY-N |
|                 |     |                   |     |     |     |     |     |       |                                                           | five-day         | reflects           |     |                 |              |
|                 |     |                   |     |     |     |     |     | metro | station.                                                  | This             | period             | a   | typical weekday | demand       |
Thelogmarginallikelihoodcannotbeexplicitlyobtainedwhenthenoise pattern.WehavefullsmartcarddatafortheTTY-Nstationinthisperiod.
Thetap-in/outinformationforallmetropassengers,includingthosewho
| is a Student-t | distribution. |     | Therefore, | approximate |     | inference | methods |     |     |     |     |     |     |     |
| -------------- | ------------- | --- | ---------- | ----------- | --- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- |
(Neal,1997;Vanhataloetal.,2009;Jyl€ankietal.,2011)weredeveloped usetickets,isregisteredinthedata.Besides,wealsohavesmartcarddata
tofithyperparameters.WeusetheLaplaceapproximation(seeWilliams from three different bus routes that pass through the TTY-N bus stop
(nexttotheTTY-Nsubwaystation).Thewalkingtimefromthebusstop
5

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Fig.5. Establishingaqueueingdiagrambytheestimatedout-of-stationwaitingtime–Avirtualexample.(a)Thequeueingdiagram.(b)Theestimatedout-of-station
waitingtime(onlyshows10%ofpassengersforclarity).
to the metro station is the same for the three bus routes. The whole profile at the TTY-N station. There are around one thousand observa-
analysisisbasedonthetap-outattheTTY-Nbusstopandthetap-inatthe tions of G2 per day in our data.
TTY-Nmetrostation.
If we detect the same smart card ID has an immediate metro trip 5.2. Estimatedout-of-stationwaiting
afterabustrip,andtheintervalbetweenthebustap-outandthemetro
tap-in is within 30 min, we regardthis ID as a passenger in G2. After Because the TTY-N station has a low boarding demand in off-peak
separatingpassengersintoG1andG2,theboardingdemandofG1and hours,thereisnoout-of-stationwaitingatoff-peakhours(basedonre-
G2 at the TTY-N station on a typical weekday is shown in Fig. 6. We ality).Therefore,weregardthewalkingtimeasaconstantanddetermine
canseetheTTY-Nstationservicesmorethantenthousandpassengers itbythemedianvalueofalldtransferduring12:00–4:00p.m.Next,wecan
perhourinthemorningpeak(7–8a.m.),andthedemandisverylow calculate the observed waiting time, as shown in the black points in
in the afternoon and evening, showing TTY-N is a typical residential- Fig.7.Wecanseethenoiseisveryhighfortheobservedwaitingtime.
type station. On the other hand, the number of passengers in G2 is Next,wefitaGPwithstudent-tlikelihoodforeachday.AGPatthe
much smaller than that in G1. This is becauseonly a small portion of scaleofthisstudycanbesolvedbyapersonalcomputerwithIntelCore
passengers are transferred from the bus stop. We use G2 as a small i7-8700 Processor in around 1 min. Sparse GP (e.g., Titsias, 2009;
sampledrawnfromallpassengerstorecovertheout-of-stationwaiting Gardner et al., 2018) can be used when the number of observations
Fig.6. ThenumberofboardingpassengersperhourattheTTY-Nstation(Monday,August3rd,2015).
6

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Fig.7. Theobservedwaitingtime,theGPposteriormean,andthe95%confidenceintervaloftheGPposteriormean.
becomestoobig.Fig.7showstheposteriormeanandconfidenceinterval
5.3. Queueinganalysis
oftheestimatedout-of-stationwaitingtime.WecanseetheGPwitha
Student-tlikelihoodisrobusttothenoise,andtheestimatedwaitingtime This section analyzes the out-of-station waiting by queueing dia-
makes intuitive sense. Despite the presence of outliers, the estimated grams.Wefirstsetnegativevaluesintheestimatedwaitingtimetozero.
waitingtimeingeneralwigglesaroundzerofrom5:00to7:00a.m.and FollowingtheillustrationinFig.5,wenextestablishqueueingdiagrams
after9:00a.m.,whichisconsistentwiththereal-lifesituation.Wealso forthefiveweekdays,asshowninFig.8.
see the confidenceintervalislargerinthe periodwithfewerobserva- TheupperhalfofFig.8showsthecumulativearrivalcurveandde-
tions.TheestimatedwaitingtimeonFridaynightisunusuallyhigh(also parturecurveattheTTY-Nmetrostation.Notethatthe“departure”means
confidence
with larger intervals), this could be caused by too few G2 enteringthemetrogantryratherthanboardingatrain.Thearrival/service
rateattimetisestimatedbytheaveragearrival/serviceratein[t(cid:2)5min,t
passengersduringthatperiod.Weexpecttheestimatedwaitingtimefor
þ5min],asshowninthelowerhalfofFig.8.Forallfivedays,wecansee
morningpeakstobemorereliablebecauseofthelargernumberofob-
confidence five
servations and narrower intervals. All weekdays have thearrivalratesarelargerthantheserviceratesfromaround7:00to7:50
significant out-of-station waiting from around 7:00 to 9:00 a.m. The a.m.,andqueuesarethereforeformed.Themaximumarrivalrateisoften
maximumwaitingtimeisaround15minforMondaytoThursday,and more than 300 people/min, while the maximum service rate is only
thewaitingtimeonFridayisrelativelyshorter.Thequantitativeresults around200people/min.Thequeuelengthsstarttodecreaseafteraround
forthewaitingtimeareshownintheTable1. 7:50a.m.andthequeuedissipatesataround9:00a.m.
Table1
Quantifyingtheout-of-stationqueueingfrom7:00to9:00a.m.
|                                | Monday | Tuesday | Wednesday | Thursday | Friday | Average |
| ------------------------------ | ------ | ------- | --------- | -------- | ------ | ------- |
| Totalnumberofpassengers        | 22740  | 23193   | 22964     | 23241    | 22524  | 22932   |
| Maximumwaitingtime(min)        | 15.1   | 15.0    | 15.3      | 13.5     | 11.1   | 14.0    |
| Totalwaitingtime(h)            | 3665   | 2984    | 3240      | 3006     | 2194   | 3018    |
| Averagewaitingtime(min)        | 9.7    | 7.7     | 8.5       | 7.8      | 5.8    | 7.9     |
| Maximumqueuelength(people)     | 3191   | 3188    | 3251      | 2893     | 2310   | 2967    |
| Maximumarrivalrate(people/min) | 295    | 384     | 319       | 302      | 280    | 316     |
| Maximumservicerate(people/min) | 212    | 220     | 219       | 220      | 215    | 217     |
| Thetimewiththelongestqueue     | 7:48   | 7:43    | 7:44      | 7:52     | 7:49   | 7:47    |
7

25000
20000
15000
10000
5000
0
Table1summarizesmajorindicesfortheout-of-stationqueueing.We
canseetheout-of-stationwaitinggreatlyimpactpassengers’travel.The
maximum arrival rate is 50% larger than the maximum service rate.
Whenthequeuehasamaximumlength,overthreethousandpassengers
arewaitinginthequeue,andittakesaround15minforapassengerto
enterthestation.Onaverage,everypassengerwaits8minoutsidethe
stationinthemorningpeak.Consideringthenumberofpassengers,the
totalout-of-stationwaitingtimeexceedsthreethousandhoursperdayat
theTTY-Nstation;thequeueingisabigwasteoftimeandefficiency.
5.4. Validationbyasimulation
Becausetherealout-of-stationwaitingtimeisunknown,wedesigna
numericalsimulationtoassesstheaccuracyoftheproposedmethod.The
simulationreproducesaqueueingprocessinthemorningfrom6:00to
9:00.Theparametersinthesimulationaresimplifiedfromthesmartcard
data.Wesettheservicerateatthemetroentrancetobe200people/min
andthe busheadwayto be5 min. We dividethe simulationintofour
periods,6:00–7:00,7:00–7:40,7:40–7:50,7:50–9:00,andusedifferent alsouseamovingaverage(MA)ofthenearest30datapointsforcom-
passenger arrival rate for these periods. The arrival of G1 passengers parison.WecanseetheestimationoftheGPregressionisprettycloseto
follows Poisson distributions with means of 100, 300, 180, and 120 therealwaitingtime.Infact,themaximumdifferencebetweentheGP
people/minforthefourperiods,respectively.WesetthenumberofG2 estimationandrealwaitingtimeisaround1min(54s).Incontrast,the
passengersperbustobe10,15,10,and8peopleforthefourperiods,
estimationoftheMAisaffectedbythenoiseandshowsasignificantbias.
respectively.Thebustap-outtimeofapassengerisuniformlydistributed Wealsocalculatetheroot-mean-squareerrors(RMSE)betweenthereal
inthe1-minperiodafterthearrivalofabus.Finally,weusetwosources andtheestimatedwaitingtime;itshowsthattheRMSEofGPregression
ofnoisetoimitatethecomplexnoisestructureintheobservedwaiting (0.258)ismuchsmallerthanthatoftheMA(0.802).Notethatwedidnot
time:(1)Weassumethewalkingtimedwalkfromthebusstationtothe use the student-t distribution in the simulation for the noise of the
metro station follows a normal distribution, i.e., observedwaitingtime,buttheGPregressionwithstudent-tlikelihood
(cid:1) (cid:4)
d (cid:4)N μ¼3;σ2¼0:52 .(2)Weassume20%oftheG2passengers stillshowsexcellentrobustnesstothenoise,indicatingourmodelhasa
walk
certain extent of generality for different types of noise. Although the
have intermediate activities in their bus-to-metro transfer and the ac-
simulationcannotcompletelyreproducethereal-worldqueueingprocess
tivity duration dtransfer follows a shifted exponential distribution, i.e.,
(e.g.,thearrivalandservicerateistime-varyingandthenoiseismore
ðd (cid:2) 1Þ(cid:4)Expðλ¼ 1Þ, where λ is the rate parameter. We use the
transfer 3 complex),theresultsofthesimulationgiveareferencefortheaccuracy
shiftedexponentialdistributionfortheactivitydurationbecausewefind
oftheGPregression.
itproducesasimilarnoisepatternasthereal-worlddata.
Usingtheaboveconfiguration,wecansimulateaqueueingprocess
6. Potentialsolutionsforout-of-stationqueueing
andcalculatethe“real”waitingtimeandtheobservedwaitingtimein
the simulation. Next,we applythe GP regressionwithstudent-t likeli-
Queueingoutsideofmetrostationshasasubstantialnegativeimpact
hoodtoestimatetheout-of-stationwaitingtimeandcompareitwiththe
onpassengertravelexperience.Inthissection,wediscussexistingand
realwaitingtime.TheestimationresultsareshowninFig.9,wherewe
sregnessap
evitalumuC
Monday Tuesday Wednesday Thursday Friday
300
200
100
0
7:00 8:00 9:00
etar
ecivres
ro
lavirrA
)nim/elpoep(
Arrival
Departure
Waiting
7:00 8:00 9:00 7:00 8:00 9:00 7:00 8:00 9:00 7:00 8:00 9:00
Metro tap-in time
Fig.8. Thequeueingprocessinthemorningpeak.
20
15
10
5
0
6:00 6:30 7:00 7:30 8:00 8:30 9:00
Metro tap-in time
)nim(
emit
gnitiaw
noitats-fo-tuO
K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Real waiting
MA, RMSE=0.802
GP, RMSE=0.258
Observed waiting
Fig. 9. The out-of-station waiting time estimation of GP and MA in
thesimulation.
8

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
potentialsolutionstothisproblem.Thefundamentalreasonfortheout- robusttothenoiseindataandprovidesareliableestimationforout-of-
of-station waiting is the mismatch between demand and supply. The station waiting time. We find that out-of-station waiting can be a big
commutingdemandisrootedintheurbanstructureandcanhardlybe burden—more than 15 min waiting time—for passengers in over-
changed. Many traffic congestion problems should be avoided in the saturatedmetrostations.Ourresultscouldhelptransitagenciesbetter
initialurbanplanningstage.However,wecanstillmanagethedemand understandserviceperformance.Consideringout-of-stationwaitingisa
fromatemporalaspect(Halvorsenetal.,2019).Forexample,providing recurring issue in megaticies like Beijing and Shenzhen, the accurate
reduced-rate fares to off-peak trips can flatten the peak-hour demand estimation of out-of-station waiting should be used to evaluate user
(e.g., shift peak-hour trips to pre-peak and after-peak hours). The utilityandsocialcost,whichcouldbefurtherusedtosupportdecision-
temporallydifferentiatedfareschemehasbeenstudiedinmuchresearch making,suchasdesigningbetterflow-controlstrategies.
(YangandTang,2018;Luetal.,2020;Lietal.,2018;MaandKoutso- Alimitationofthisworkisthelackofvalidationbyafieldsurvey.
poulos,2019;Adnanetal.,2020).Afewreal-worldpracticesshowthat Becausewecanonlyaccessthesmartcarddataof2015,buttheboarding
properly designed off-peak discounts can help reduce metro crowding demandattheTTY-Nstationhasdrasticallychangedsincethecomple-
(Halvorsen et al., 2016; Greene-Roesel et al., 2018). More generally, tion of the TTY-N Transportation Hub and the outbreak of COVID-19.
systematicpublictraveldemandmanagement(PTDM,Maetal.,2021) Nevertheless, the GP regression produces reasonable confidence in-
couldbedesignedtoinfluencepassengers’mobilitybehavior.Basedon tervals (validated in the off-peak hours),and we believethatour esti-
thequeueinganalysisofSection5.3,apotentialsolutionistodesigna mationshouldbeasolidreference.ThenumericalsimulationinSection
fareschemefortheTTY-Nmetrostationtoreducetheboardingdemand 5.4alsoverifiestheaccuracyoftheGPregression.Althoughonlyasmall
from 7:00 to 8:00 a.m. Overall, using a temporally differentiated fare sampleofdataisavailableforthisstudy,authoritiesthathaveaccessto
schemeisapotentialsolution,althoughtheeffectishardtoevaluatein datacanuseourmethodforlarge-scaleandlong-termmonitoring.
advance. There are several directions for future research. First, the perfor-
Beijingmetrohasmadealotofeffortsfromthesupplyside.Infact, manceofmetrosystemscanbere-evaluatedbytakingtheout-of-station
theminimumheadwayofmostmetrolinesofBeijinghasbeenreducedto waitingintoaccount.OurcasestudyshowsthatpassengersatTianton-
lessthan2mintoincreasenetworkcapacity.Moreover,theoriginalTTY- gyuanNorthsufferwhiledownstreampassengersbenefitfromtheflow-
N metro station has been integrated into Tiantongyuan North Trans- controlmeasures.Acriticalresearchquestionistobalancethetrade-off
portationHubsinceOctober13,2019.TheTTY-NTransportationHub and design optimized flow-control strategies based on passenger flow
integrates metro line 5, coaches, buses, and a PþR (Park and Ride) assignment when demand exceeds network capacity. Second, because
parkinglot.Thereisalarge-scalewaitinglobbyinthehub,andpassen- waiting in an open air is more vulnerable to extreme weather, it is
gersnolongerneedtoqueueintheopenair,whichishelpfulunderbad importanttoquantifythedisutilityofout-of-stationwaitingtime(Tira-
weather conditions. New transportation facilities are also under con- chinietal.,2016;Zhangetal.,2021).Furthermore,howthewaitingtime
structionorplanning.Forexample,theBeijingmetroline13A,whichis affectsmodechoiceisalsoworthyofinvestigation(SunandXu,2012).
expected to complete in 2023 (National Development and Reform Finally, an interesting and important research direction is to develop
Comission, 2019), can significantly relieve the commuting pressure of time- and station-dependent transit fare schemes to flatten peak hour
theTiantongyuanarea. demand and thus reduce the mismatch between demand and supply
Reducingperceivedwaitingtimecanalsoimprovethelevelofser- (YangandTang,2018;Luetal.,2020;Lietal.,2018;Adnanetal.,2020).
vice.Forexample,providingshelters(Fanetal.,2016)andimprovingthe
thermal environment(Zhanget al., 2021) can significantly reduce the Replicationdescription
perceived waiting time. Besides, it has been shown that providing
real-time information can reduce the anxiety for uncertainty and the ThesmartcarddatausedinthisresearchwereprovidedbyBeijing
perceivedwaitingtime(Watkinsetal.,2011;Brakewoodetal.,2014). Transportation Information Center. The code of this research can be
Therefore,providingreal-timequeueinginformationhasthepotentialto foundathttps://github.com/chengzhanhong/out-of-station-waiting.
improvetransitservices(Brakewoodetal.,2015).
Finally, using other transportation modes to share the metro's de- Declarationofcompetinginterest
mandisalsoasolution.Normally,thebicycleisnotanidealsubstitution
forthemetroconsideringitsshorttraveldistance.However,thereare The authors declare that they have no known competing financial
alwaysspecialcases.In2019,a6.5kmelevatedbicycle-onlypathwas interestsorpersonalrelationshipsthatcouldhaveappearedtoinfluence
builtinBeijingtosharetheextremelyhighcommutingdemandbetween theworkreportedinthispaper.
HuilongguanandShangdi,whereHuilongguanisanotherhigh-density
residential area suffering from out-of-station queueing. It is reported Acknowledgements
that cycling between Huilongguan and Shangdi takes around 30 min,
whileitcouldtakemorethan40mintocommutebymetrointherush ThisresearchissupportedbytheNationalNaturalScienceFounda-
hour(ChinaDaily,2021). tion of China (grant number 71890972/71890970, 72171020), the
Fonds de Recherche du Qu(cid:2)ebec-Soci(cid:2)et(cid:2)e et Culture (FRQSC) under the
7. Concludingremarks NSFC-FRQSCResearchProgramonSmartCitiesandBigData,theCanada
FoundationforInnovation(CFI)JohnR.EvansLeadersFundandthe111
This paper proposes a data-driven method to estimate the waiting Project(grantnumberB20071).
time outside of an oversaturated metro station due to flow control
measures. To the best of our knowledge, this paper presents the first References
quantitativestudytomeasurepassengers’out-of-stationwaitingtime.By
combining smart card data from the metro and bus system, we use Adnan,M.,Biran,B.-h.N.,Baburajan,V.,Basak,K.,Ben-Akiva,M.,2020.Examining
impactsoftime-basedpricingstrategiesinpublictransportation:astudyof
transferpassengersasaproxytoquantifythequeueingtimeoutsideofa Singapore.Transport.Res.Pol.Pract.140,127–141.
metrostation.AprobabilisticapproachbyGaussianProcessregressionis Amin-Naseri,M.R.,Baradaran,V.,2015.Accurateestimationofaveragewaitingtimein
developed to infer the out-of-station waiting time for all passengers.
publictransportationsystems.Transport.Sci.49(2),213–222.
Brakewood,C.,Barbeau,S.,Watkins,K.,2014.Anexperimentevaluatingtheimpactsof
Besides,weproposetoanalyzethequeueingprocessbyaqueueingdi-
real-timetransitinformationonbusridersintampa,Florida.Transport.Res.Pol.
agram.IntheTTY-Nmetrostationcasestudy,resultsshowourmethodis Pract.69,409–422.
9

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Brakewood,C.,Macfarlane,G.S.,Watkins,K.,2015.Theimpactofreal-timeinformation Neal,R.M.,1997.MonteCarloImplementationofGaussianProcessModelsforBayesian
onbusridershipinNewYorkcity.Transport.Res.CEmerg.Technol.53,59–75. RegressionandClassification.TechnicalReport9702.Dept.ofstatisticsandDept.of
Bueno-Cadena,C.,Mun~oz,J.C.,2017.Reducingmetrotriptimesandenergyconsumption ComputerScience,UniversityofToronto.
throughspeedcontrol,holdingandboardinglimits.Transportmetrica:Transport.Sci. Newell,G.F.,1974.Controlofpairingofvehiclesonapublictransportationroute,two
13(9),767–793. vehicles,onecontrolpoint.Transport.Sci.8(3),248–264.
Chang,S.J.,Hsu,C.-L.,2001.Modelingpassengerwaitingtimeforintermodaltransit Niu,H.,Zhou,X.,2013.Optimizingurbanrailtimetableundertime-dependentdemand
stations.Transport.Res.Rec.1753(1),69–75. andoversaturatedconditions.Transport.Res.CEmerg.Technol.36,212–230.
ChinaDaily,2021.Bike-onlyroadwayconnectsBeijingcommunities.URL.http Osuna,E.E.,Newell,G.F.,1972.Controlstrategiesforanidealizedpublictransportation
s://www.chinadaily.com.cn/a/201905/31/WS5cf0765ea3104842260beca3.html. system.Transport.Sci.6(1),52–72.
(Accessed19May2021). Pelletier,M.-P.,Tr(cid:2)epanier,M.,Morency,C.,2011.Smartcarddatauseinpublictransit:a
Eltved,M.,Lemaitre,P.,Petersen,N.C.,2021.Estimationoftransferwalkingtime literaturereview.Transport.Res.CEmerg.Technol.19(4),557–568.
distributioninmultimodalpublictransportsystemsbasedonsmartcarddata. Qu,H.,Xu,X.,Chien,S.,2020.Estimatingwaittimeandpassengerloadinasaturated
Transport.Res.CEmerg.Technol.132,103332. metronetwork:adata-drivenapproach.J.Adv.Transport.2020.
Fan,Y.,Guthrie,A.,Levinson,D.,2016.Waitingtimeperceptionsattransitstopsand Shi,J.,Yang,L.,Yang,J.,Zhou,F.,Gao,Z.,2019.Cooperativepassengerflowcontrolin
stations:effectsofbasicamenities,gender,andsecurity.Transport.Res.Pol.Pract. anoversaturatedmetronetworkwithoperationalriskthresholds.Transport.Res.C
88,251–264. Emerg.Technol.107,301–336.
Gardner,J.,Pleiss,G.,Weinberger,K.Q.,Bindel,D.,Wilson,A.G.,2018.Gpytorch: Sun,L.,Jin,J.G.,Lee,D.-H.,Axhausen,K.W.,Erath,A.,2014.Demand-driventimetable
blackboxmatrix-matrixGaussianprocessinferencewithgpuacceleration.Adv. designformetroservices.Transport.Res.CEmerg.Technol.46,284–299.
NeuralInf.Process.Syst.31. Sun,L.,Lee,D.-H.,Erath,A.,Huang,X.,2012.Usingsmartcarddatatoextractpassenger's
Gelman,A.,Carlin,J.B.,Stern,H.S.,Dunson,D.B.,Vehtari,A.,Rubin,D.B.,2013. spatio-temporaldensityandtrain'strajectoryofmrtsystem.In:Proceedingsofthe
BayesianDataAnalysis.CRCpress. ACMSIGKDDInternationalWorkshoponUrbanComputing.ACM,pp.142–148.
GPy.GPy:Agaussianprocessframeworkinpython.since2012.http://github.com/Sheffi Sun,L.,Lu,Y.,Jin,J.G.,Lee,D.-H.,Axhausen,K.W.,2015.Anintegratedbayesian
eldML/GPy. approachforpassengerflowassignmentinmetronetworks.Transport.Res.CEmerg.
Greene-Roesel,R.,Castiglione,J.,Guiriba,C.,Bradley,M.,2018.Bartperks:using Technol.52,116–131.
incentivestomanagetransitdemand.Transport.Res.Rec.2672(8),557–565. Sun,Y.,Xu,R.,2012.Railtransittraveltimereliabilityandestimationofpassengerroute
Guo,J.,Jia,L.,Qin,Y.,Zhou,H.,2015.Cooperativepassengerinflowcontrolinurban choicebehavior:analysisusingautomaticfarecollectiondata.Transport.Res.Rec.
masstransitnetworkwithconstraintoncapacityofstation.DiscreteDynamNat.Soc. 2275(1),58–67.
2015. Tirachini,A.,Sun,L.,Erath,A.,Chakirov,A.,2016.Valuationofsittingandstandingin
Guo,S.,Yu,L.,Chen,X.,Zhang,Y.,2011.Modellingwaitingtimeforpassengers metrotrainsusingrevealedpreferences.TransportPol.47,94–104.
transferringfromrailtobuses.Transport.Plann.Technol.34(8),795–809. Titsias,M.,2009.VariationallearningofinducingvariablesinsparseGaussianprocesses.
Halvorsen,A.,Koutsopoulos,H.N.,Lau,S.,Au,T.,Zhao,J.,2016.Reducingsubway In:ArtificialIntelligenceandStatistics.PMLR,pp.567–574.
crowding:analysisofanoff-peakdiscountexperimentinHongKong.Transport.Res. Vanhatalo,J.,Jyl€anki,P.,Vehtari,A.,2009.Gaussianprocessregressionwithstudent-t
Rec.2544(1),38–46. likelihood.Adv.NeuralInf.Process.Syst.22,1910–1918.
Halvorsen,A.,Koutsopoulos,H.N.,Ma,Z.,Zhao,J.,2019.Demandmanagementof Wahaballa,A.M.,Kurauchi,F.,Schmo€cker,J.-D.,Iwamoto,T.,2021.Estimationof
congestedpublictransportsystems:aconceptualframeworkandapplicationusing transfertimedistributionparameterswithautomaticfarecollectiondata:stochastic
smartcarddata.Transportation1–29. frontiermodel.J.Transport.Eng.,PartA:Systems147(7),04021031.
Hickman,M.D.,2001.Ananalyticstochasticmodelforthetransitvehicleholding Wardman,M.,2004.Publictransportvaluesoftime.TransportPol.11(4),363–377.
problem.Transport.Sci.35(3),215–237. Watkins,K.E.,Ferris,B.,Borning,A.,Rutherford,G.S.,Layton,D.,2011.Whereismybus?
Ho€rcher,D.,Singh,R.,Graham,D.J.,2021.Socialdistancinginpublictransport: impactofmobilereal-timeinformationontheperceivedandactualwaittimeof
mobilisingnewtechnologiesfordemandmanagementunderthecovid-19crisis. transitriders.Transport.Res.Pol.Pract.45(8),839–848.
Transportation1–30. Wepulanon,P.,Sumalee,A.,Lam,W.H.,2019.Temporalsignaturesofpassivewi-fidata
Hsu,S.C.,2010.Determinantsofpassengertransferwaitingtimeatmulti-modal forestimatingbuspassengerwaitingtimeatasinglebusstop.IEEETrans.Intell.
connectingstations.Transport.Res.ELogist.Transport.Rev.46(3),404–413. Transport.Syst.21(8),3366–3376.
Jiang,Z.,Fan,W.,Liu,W.,Zhu,B.,Gu,J.,2018.Reinforcementlearningapproachfor Wikipediacontributors,2019a.Beijingsubway.URL.https://en.wikipedia.org/wiki/Beiji
coordinatedpassengerinflowcontrolofurbanrailtransitinpeakhours.Transport. ng_Subway.(Accessed18July2019).
Res.CEmerg.Technol.88,1–16. Wikipediacontributors,2019b.Tiantongyuan.URL.https://en.wikipedia.org/wiki/Tiant
Jin,J.G.,Tang,L.C.,Sun,L.,Lee,D.-H.,2014.Enhancingmetronetworkresiliencevia ongyuan.(Accessed18July2019).
localizedintegrationwithbusservices.Transport.Res.ELogist.Transport.Rev.63, Williams,C.K.,Rasmussen,C.E.,2006.GaussianProcessesforMachineLearning.TheMIT
17–30. Press.
Jin,J.G.,Teo,K.M.,Odoni,A.R.,2015.Optimizingbusbridgingservicesinresponseto Xu,X.,Li,H.,Liu,J.,Ran,B.,Qin,L.,2019.Passengerflowcontrolwithmulti-station
disruptionsofurbantransitrailnetworks.Transport.Sci.50(3),790–804. coordinationinsubwaynetworks:algorithmdevelopmentandreal-worldcasestudy.
Jyl€anki,P.,Vanhatalo,J.,Vehtari,A.,2011.RobustGaussianprocessregressionwitha TransportmetricaB:TransportDynam.7(1),446–472.
student-tlikelihood.J.Mach.Learn.Res.12(11). Yang,H.,Tang,Y.,2018.Managingrailtransitpeak-hourcongestionwithafare-reward
Kang,L.,Wu,J.,Sun,H.,Zhu,X.,Gao,Z.,2015.Acasestudyonthecoordinationoflast scheme.Transp.Res.PartBMethodol.110,122–136.
trainsforthebeijingsubwaynetwork.Transp.Res.PartBMethodol.72,112–127. Yin,J.,Tang,T.,Yang,L.,Gao,Z.,Ran,B.,2016.Energy-efficientmetrotrain
Krishnakumari,P.,Cats,O.,vanLint,H.,2020.Estimationofmetronetworkpassenger reschedulingwithuncertaintime-variantpassengerdemands:anapproximate
delayfromindividualtrajectories.Transport.Res.CEmerg.Technol.117,102704. dynamicprogrammingapproach.Transp.Res.PartBMethodol.91,178–210.
Kusakabe,T.,Iryo,T.,Asakura,Y.,2010.Estimationmethodforrailwaypassengers'train Zhang,M.,Xu,C.,Meng,L.,Meng,X.,2021.OutdoorComfortLevelImprovementinthe
choicebehaviorwithsmartcardtransactiondata.Transportation37(5),731–749. TrafficWaitingAreasbyUsingaMistSpraySystem:anExperimentand
Li,H.,Li,X.,Xu,X.,Liu,J.,Ran,B.,2018.Modelingdeparturetimechoiceofmetro QuestionnaireStudy.SustainableCitiesandSociety,p.102973.
passengerswithasmartcorrectedmixedlogitmodel-acasestudyinbeijing. Zhu,Y.,Koutsopoulos,H.N.,Wilson,N.H.,2018.Inferringleftbehindpassengersin
TransportPol.69,106–121. congestedmetrosystemsfromautomateddata.Transport.Res.CEmerg.Technol.94,
Li,P.,2015.Sixmoresubwaystationstolimitrushhourcrowds.TheBeijinger.URL.http 323–337.
s://www.thebeijinger.com/blog/2015/01/12/five-more-subway-stations-limit-rush Zou,Q.,Yao,X.,Zhao,P.,Dou,F.,Yang,T.,2018.Managingrecurrentcongestionof
-hour-crowds.(Accessed25May2021). subwaynetworkinpeakhourswithstationinflowcontrol.J.Adv.Transport.2018.
Lin,W.,2021.Afterexperiencingthemorningpeakofnanshanscienceandtechnology
park,mymentalitycollapsed.MINEWS.May25,2021.URL.https://min.news/en
/news/06f5d575e0557c7b52fa3ad7bbdabb85.html.
KangliZhureceivedherB.S.degreeintrafficengineeringfrom
Lu,X.-S.,Zhang,X.,Long,J.,Li,Y.,2020.Managingrailtransitpeak-hourcongestion
withstepfareschemes.Transportmetrica:Transport.Sci.16(3),1490–1511. DalianUniversityofTechnologyin2015.SheisnowaPh.D.
candidateintheSchoolofTrafficandTransportationatBeijing
Ma,Z.,Koutsopoulos,H.N.,2019.Optimaldesignofpromotionbaseddemand
JiaotongUniversity.Herresearchinterestsincludecomplexity
managementstrategiesinurbanrailsystems.Transport.Res.CEmerg.Technol.109,
155–173. of passenger flow in urban rail transit and travel behavior
modeling.
Ma,Z.,Koutsopoulos,H.N.,Chen,Y.,Wilson,N.H.,2019.Estimationofdeniedboarding
inurbanrailsystems:alternativeformulationsandcomparativeanalysis.Transport.
Res.Rec.2673(11),771–778.
Ma,Z.,Koutsopoulos,H.N.,Halvorsen,A.,Zhao,J.,2021.Demandmanagementinurban
railwaysystems:strategy,design,evaluation,monitoringandtechnology.In:
HandbookofPublicTransportResearch.EdwardElgarPublishing.
Micchelli,C.A.,Xu,Y.,Zhang,H.,2006.Universalkernels.J.Mach.Learn.Res.7(12).
Mo,B.,Ma,Z.,Koutsopoulos,H.N.,Zhao,J.,2020.Capacity-constrainednetwork
performancemodelforurbanrailsystems.Transport.Res.Rec.2674(5),59–69.
NationalDevelopmentandReformComission,2019.Replyonadjustingtheplanning
schemeforthesecondphaseofbeijingurbanrailtransit(No.1904).URL.
https://www.ndrc.gov.cn/xxgk/zcfb/tz/201912/t201912231216003.html.
(Accessed19May2021).
10

K.Zhuetal. CommunicationsinTransportationResearch2(2022)100052
Zhanhong Cheng received his B.S. and M.S. degrees from Fuya Yuan received her B.S. degree from Beijing Jiaotong
HarbinInstituteofTechnology.HeisnowaPh.D.candidatein University.SheisnowaPh.D.candidateintheSchoolofTraffic
theDepartmentofCivilEngineeringatMcGillUniversity.His andTransportationatBeijingJiaotongUniversity.Herresearch
researchinterestsincludepublictransportation,travelbehavior interests include public transportation, passenger flow man-
modeling,trafficforecasting,andspatiotemporalmodeling. agementandcontrol,andspatiotemporalmodeling.
JianjunWureceivedhisPh.D.degreeinplanningandman- LijunSunreceivedtheB.S.degreeinCivilEngineeringfrom
agement of traffic and transportation from Beijing Jiaotong TsinghuaUniversity,Beijing,China,in2011,andPh.D.degree
University,Beijing,China,in2008.HehasbeenaProfessor inCivilEngineering(Transportation)fromNationalUniversity
withtheStateKeyLaboratoryofRailTrafficControlandSafety, ofSingaporein2015.HeiscurrentlyanAssistantProfessor
BeijingJiaotongUniversity,since2015.Hehaspublishedover withtheDepartmentofCivilEngineeringatMcGillUniversity,
60refereedpapersinleadingacademicjournals.Hisresearch Montreal, QC, Canada. His research centers on intelligent
interests include optimization of urban transit system, transportation systems, machine learning, spatiotemporal
complexityoftransportationnetwork,transportplanning,and modeling,travelbehavior,andagent-basedsimulation.
bigdataintransportationsystem.
11