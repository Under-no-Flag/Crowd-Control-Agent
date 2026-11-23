TransportationResearchPartB45(2011)490–506
ContentslistsavailableatScienceDirect
Transportation Research Part B
journal homepage: www.elsevier.com/locate/trb
Collection, spillback, and dissipation in pedestrian evacuation:
A network-based method
Ren-Yong Guoa, Hai-Jun Huangb,⇑ , S.C. Wongc
aCollegeofComputerScience,InnerMongoliaUniversity,Hohhot010021,China
bSchoolofEconomicsandManagement,BeijingUniversityofAeronauticsandAstronautics,Beijing100191,China
cDepartmentofCivilEngineering,TheUniversityofHongKong,PokfulamRoad,HongKong,China
a r t i c l e i n f o a b s t r a c t
Articlehistory: Wepresentamethodofpredictingpedestrianroutechoicebehaviorandphysicalconges-
Received19February2010 tion during the evacuation of indoor areas with internal obstacles. Under the proposed
Receivedinrevisedform22September method, a network is first constructed by discretizing the space into regular hexagonal
2010
cells and giving these cells potentials before a modified cell transmission model is
Accepted22September2010
employedtopredicttheevolutionofpedestrianflowinthenetworkovertimeandspace.
Severalpropertiesofthiscelltransmissionmodelareexplored.Themethodcanbeusedto
predicttheevolutionofpedestrianflowovertimeandspaceinindoorareaswithinternal
Keywords:
obstaclesandtoinvestigatethecollection,spillback,anddissipationbehaviorofpedestri-
Pedestrianevacuation
anspassingthroughabottleneck.Thecelltransmissionmodelisfurtherextendedtoimi-
Evolutionarynetwork
Collection tate the movements of multiple flows of pedestrians with different destinations. An
Spillback algorithmbasedongeneralizedcellpotentialisalsodevelopedtoassignthepedestrian
Dissipation flow.
(cid:2)2010ElsevierLtd.Allrightsreserved.
1.Introduction
Walkingisatripmodeinvolvedinmostdailyhumanactivitiessuchascrossingtheroad,shopping,andcomingtogether
forgroupactivities.Withpopulationincreasesandrapidurbanization,thereisincreasingpressureonexistingurbanroads
andtheenergyresourcesrequiredforvehiculartransportarebecomingscarcer.Asaresult,walkingiscomingtoplayan
increasinglyimportantroleinthedevelopmentofsuccessfulsustainabletransportation(Cerveroetal.,2009;Waltonand
Sunseri,2010).Researchonpedestrianshasrecentlyattractedasignificantlevelofinterestintransport-planningsocieties.
Pedestrianevacuationisastrategycommonlyusedtohandleemergencysituations.Iftheinternalconditionofabuilding
evacuatedinanemergencyisnotsuitablefortheevacuationprocessorifpedestrianbehaviorcannotbecontrolledorguided
effectively,thentheramificationsoftheemergencysituationcannotbealleviatedandadditionallossesarelikelytoensue.
Thus,itisessentialthatformalscientificanalysisofthepedestrianevacuationprocess,andofpedestrianevacuationbehav-
iorinparticular,becarriedouttoreduceandavoidlossesinemergencysituations.
Severalcomputermodelshavebeendevelopedtosimulatetheevacuationpatternsofpedestriansandpredictevacuation
performancewithaviewtogeneratingvaluableinformationfortheassessment,evaluation,anddesignofbuildingevacu-
ationsystems.Thesemodelscangenerallybedividedintotwocategoriesaccordingtomodeofimplementation.
Allnetwork-basedmodelscanbeplacedin thefirstcategory(e.g.,Cepolina,2005,2009;Asanoetal.,2007;Linetal.,
2008;ChenandFeng,2009;Yuanetal.,2009;PursalsandGarzón,2009).Inthisclassofmodels,thespatiallayoutofabuild-
ing is represented by a network based on the building’s actual structure. Accordingly, each node in the network may
⇑
Correspondingauthor.Tel.:+861082316608;fax:+861082328037.
E-mailaddress:haijunhuang@buaa.edu.cn(H.-J.Huang).
0191-2615/$-seefrontmatter(cid:2)2010ElsevierLtd.Allrightsreserved.
doi:10.1016/j.trb.2010.09.009

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 491
representaroom,lobby,orsectionofcorridorirrespectiveofitsphysicaldimensions.Thesenodesareconnectedbyarcsthat
representtheactualopeningsbetweenseparatecomponents.Thisclassofmodelsisgenerallyusedtocalculateevacuation
planperformancemeasures.Anotherapplicationofthesemodelsisintheformulationofsolutionstooptimizationproblems.
Solutionstotheseproblemsaimtominimizetheevacuationtimeofpedestriansleavingthebuildinglastorthetotaltime
takentoevacuateallpedestriansfromabuilding,ortomaximizethenumberofpedestriansleavingthebuildinginacertain
timeinterval.
Thesecondcategorycomprisesthearea-basedmodels.Thesemodelssimulatepedestriandynamicsinclosedareassuch
asrooms,corridors,andsupermarkets.Inthisclassofmodels,eitheracrowdisregardedasafluidorcontinuumthatre-
spondstolocalinfluences(e.g.,ThompsonandMarchant,1995;Hughes,2002;Xiaetal.,2008,2009;Huangetal.,2009)
or pedestrians are treated as discrete individuals (e.g., Helbing and Molnár, 1995; Helbing et al., 2000; Burstedde et al.,
2001;KirchnerandSchadschneider, 2002;Langstonetal.,2006;Guoetal.,2010). Thereisnodoubtthatthearea-based
models give more accurate predictions and more detailed information on evacuation processes than the network-based
models.However,thisclassofmodelsisunsuitablefortall,large,orcomplexbuildingsduetotheircomplexinternalcon-
structionandthelargeamountofcomputingtimerequired.
Bothcategoriesofmodelsinvolvetwotasksthatarerelativelydifficulttoaccomplish.Thefirstistheconstructionofa
plausibleframeworkforpedestrianmovementroutechoicebehaviorwhenpedestriansattempttoleaveclosedareaswith
internalobstacles.Thesecondistheformulationofphysicalcongestionandinteractionamongpedestrians.Thepurposeof
thispaperistodesignanddevelopamethodthatreproducesthepedestrianevacuationprocessinareaswithinternalobsta-
clesandpredictsthecollection,spillback,anddissipationbehaviorofpedestriansnearexitsorobstacles.Thisworkischal-
lengingbecausethetwotasksmustberesolvedsimultaneously,itisdifficulttogenerateagoodspacerepresentationinthe
presenceofinternalobstacles,andpedestrianmovementisflexibleintwo-dimensionalspace.
Intheproposedmethod,thepedestrianevacuationspaceisrepresentedbyanetworkusingtheso-calledpotentialdis-
tributionofthespace.Anumberofexistingdynamictrafficassignmentmethodscanthenbeapplieddirectlytosolvethe
pedestrianevacuationproblem.Inthispaper,acelltransmissionmodelisdevisedtoformulatethemovementsoftheflow
ofpedestriansinthenetwork.Simulationresultsindicatethatourmethodcanmimicthepedestrianevacuationprocessin
areaswithinternalobstaclesandcanmodelthecollection,spillback,anddissipationbehaviorofpedestriansnearexits.Fur-
thermore,thecelltransmissionmodelisextendedtoformulatethecollection,dissipation,andpropagationbehaviorofmul-
tipleflowsofpedestrianstargetingdifferentexitsinaclosedareawithmultipleexitsduringevacuation.Analgorithmbased
ongeneralizedcellpotentialthatconsidersboththeroutedistancetothedestinationandthecongestionofpedestriansin
frontroutesisalsodevelopedtoassignpedestrianflowinspace.
Theremainderofthispaperisorganizedasfollows.Section2introducesthemethodproposedforconvertingthepedes-
trianevacuationproblemintoanetworkproblemandtheflowpropagationmodeldevelopedtoformulatepedestrianmove-
ment.Inthissection,wealsointroducethemethodusedtopredicttheevolutionofpedestrianflowovertimeandspacein
indoorareaswithinternalobstaclesandtomodelthecollection,spillback,anddissipationbehaviorofpedestrianspassing
throughbottlenecks.InSection3,amodifiedcelltransmissionmodelisproposedtoformulatethemovementofmultiple
flowsofpedestrianstargetingdifferentexits.Section4describesthealgorithmdevelopedonthebasisofgeneralizedcell
potential.Section5concludesthepaper.ThepropertiesofthepropagationmodelarepresentedinAppendixA.
2.Method
2.1.Networkrepresentationofthepedestrianevacuationproblem
Consideranindoorareawithinternalobstaclessuchasfurniture,shelves,devices,andelectricalappliances.Regardlessof
thesizeandpositionoftheobstacles,theentirespaceintheindoorareaisdiscretizedintoregularhexagonalcellswithaside
lengths(seeFig.1).Thecellstructureisisotropic,allowingforthepedestrianflowintoneighboringcellstobedefinedin
identicalterms.Ifsquarecellswereadopted,formulatingthepedestrianflowintodiagonalneighboringcellswouldbecome
1
s
r
d
2 3
Fig.1. Apedestrianspacewiththreecells(theshadedrectangledenotesanobstacle).

492 R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506
difficult.Eachcellcanaccommodateacertainmaximumnumberofpedestriansinproportiontotheareaoffreespaceinthe
cell,andpedestriansineachcellmaymoveintosixneighboringcells.Thestatesofthepedestriansareupdatedateachtime
intervalDt.Notethatthedistanced(¼ pffi 3 ffiffi s)betweenthecentersoftwocellsissetsothatd=v Dt,wherev isthefree-flow
0 0
velocityofthepedestrians.
Non-connectiveandconnectivecellsaredefined.Ifthereareobstaclesattheboundarybetweentwoneighboringcellsand
pedestrianmovementbetweenthesetwocellsiscompletelyblocked,thenthetwocellsarereferredtoasnon-connective
cells. Fig. 1 illustrates a pedestrian space with three cells and an obstacle. Cells 1 and 3 are non-connective and cells 1
and2areconnective.
Thepotentialofeachcellisdefinedandusedtoapproximatetheroutedistancetothetargetexitandtoreflectthenumber
ofminimalmovementstothetargetexit(HuangandGuo,2008;GuoandHuang,2010).Thepotentialincreaseswiththe
distancetotheexit.Itisassumedthatpedestriansselecttargetcellsatthenexttimesteptoreducethepotentialtotheir
destination at each time step. This means that pedestrians consider the route distance to each exit in selecting their
movement routes. Empirical evidence indicates that although pedestrians frequently choose the shortest route, they are
seldomawarethattheyareminimizingthedistanceasaprimarystrategyinroutechoice(SenevaranteandMorall,1985;
HoogendoornandBovy,2004a).Itissufficientforapedestrianmodelbasedonthisassumptiontoprovidevaluableinfor-
mationfordesigningandadjustingtheinternallayoutandexitpositionofbuildings.
Let C be the set of cells in the entire pedestrian space, Ce the set of cells near exit e, Cn the set of cells that are non-
connectivewithall six neighboringcells, and Pe thepotential ofcell i corresponding to exite. The potentialsofthe cells
i
arecomputedbythefollowingalgorithm:
Step1: Forallcellsi2CnCe,setPe¼0;forallcellsjeCe,setPe¼1.Setl=1.
i j
Step2: ForeachcellieCwithPe¼l,checkitsadjacentcelljinallsixdirections.IfPe¼0andcellsiandjareconnective,
i j
thenletPe¼lþ1.
j
Step3: IfPe>0holdsforanyonecelli2CnCn,thengotostep4;otherwisesetl l+1andgotostep2.
i
Step4: ForeachcellieCwithPe¼1,setPe¼1.Setl=2.
i i
Step5: ForeachcellieCwithPe¼l,checkitsadjacentcellsinallsixdirections.IfjXej¼1andj2Xe,thensetPe¼Peþ1;if
i i i i j
Step6: I jX fl e i j ¼ > m 1 a , x th fP en eji s 2 et C P g e i ,s ¼ to P p; j2 o Xe it P h e j e = r j w X i e i s j e þ s h e . t H l e re l , + X 1 e i ¼ an f d jjc g e o ll t s os j t a e n p d 5 i . areconnective;andPe j ¼l(cid:2)1gandhe(0,1].
i
Intheforegoingcomputation,parameterPe measuresthenumberofminimalmovementsalongthecellstoexite.Itis
i
used to determine the sequence in which the potentials of cells are obtained. The potential of a cell is computed using
thepotentialsofoneormorecellsforwhichthepotentialswerecomputedinthepreviousstep.Toapproximatetheroute
distancefromacelltothetargetexitaccordingtothepotentialofthecellwithahigherdegreeofconnectivity,thepotential
ofthecelliscomputedintwocases.Thesecasesaredifferentiatedbythenumberofcellsforwhichthepotentialswerecom-
putedinthepreviousstep.Ifthenumberisone,thatis,jXej¼1,thepotentialofthecellincreasesforone;ifthenumberis
i
morethanone,thatis,jXej>1,thepotentialofthecellincreasesforahvalueofnotmorethanone.Thevalueoftheparam-
i
eterhcanbecalibratedbyusingtheleastsquaremethodsothatthepotentialsofthecellsapproximatetheroutedistanceto
eachtargetexitfromcellswithahigherdegreeofconnectivity.Inaddition,thisparametercanalsobecalibratedbyformu-
latingtheshapeofthecrowdnearanexit.Theshapeofthecrowdisapproximatelysemicircular,reflectingacommonlyob-
servedscenario(seenumericalsimulationsinSection2.3).
Fig.2givesthepotentialsofallofthecellsinaroomwithoneexitandtwointernalobstacleswhenh=0.8.Itcanbeseen
thatthecellsclosesttotheexithavealowerpotential.Thus,theirpotentialcanbeusedtodeterminepedestrianroutesdur-
ingevacuation.
Oncethepotentialsofthecellshavebeendetermined,thecellsinsetCnCncanberegardedasnodesinanetwork.Each
pairofconnectivecellsarelinkedbyadirectedarcinwhichthecellwiththelargerpotentialisatoneendandthecellwith
Fig.2. Aroomwithoneexitandtwointernalobstaclesdenotedbyshadedrectanglesandthepotentialsofallcellscorrespondingtotheexitwhenh=0.8.
Thenumberineachcellisthepotentialofthecell.

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 493
0
1
2 2 2
3 3 3 2.8 3
4 3.8 3.7 4
5 4.8 4.8 4.65
6 5.8 5.8 5.65
6.7 6.8 6.65
Fig.3. NetworkrepresentationoftheroomshowninFig.2.Thenumberineachnodeisthepotentialofthecorrespondingcellandthenodewithapotential
of0isavirtualdestinationnode.
thesmallerpotentialisattheotherend.Thedirectionofthearcindicatesthemovementofpedestriansfromacellwitha
largerpotentialtoaconnectivecellwithasmallerpotential.Allnodescorrespondingtocellsnearanexitarelinkedtoa
virtual destination node. In this way, the pedestrian space is converted into a network. For instance, the room in Fig. 2
canberepresentedbythenetworkshowninFig.3.
Usingthisnetworkrepresentation,someexistingmodelsandsolutionmethodsdevelopedforthestudyofstaticordy-
namicvehicletrafficassignment(e.g.,HuangandLam,2002;LoandSzeto,2002;SzetoandLo,2004,2006)canbeapplied
directlytopedestrianevacuationproblems.ThecelltransmissionmodeldevelopedbyDaganzo(1994,1995)hasbeenused
toloadtrafficflowondynamicnetworksandhasbeenshowntobecapableofcapturingtrafficdynamicssuchasshock-
waves, queue formation, and queue dissipation. The following section proposes a cell transmission model for pedestrian
movementthatcapturesthepedestriandynamicsintheaforementionednetwork.
2.2.Pedestrianpropagationmodel
Acelltransmissionmodelisproposedtoformulatepedestrianpropagationinindoorareas.First,themaximumflowsof
thearcsandthecapacitiesofthenodesintheevacuationnetworkmustbedefined.LetQ (t)denotethemaximumnumberof
ij
pedestrianswhomovetonodejfromnodeiinintervalDtbetweentimestepstandt+1.Foradestinationnodej andthe
0
upstreamlinkednodei ,themaximumnumberQ ðtÞisregardedasthenumberofpedestrianspassingthroughtheexitin
0 i0j0
intervalDtbetweentimestepstandt+1.Fortwonodesiandj,whichcorrespondtotwoneighboringcells,itisassumed
thatthemaximumnumberQ (t)isproportionaltothesizer (t)oftheopeningavailablebetweenthetwocellsinintervalDt
ij ij
betweentimestepstandt+1,thatis,
r ðtÞ
Q ðtÞ¼ ij Q; ð1Þ
ij s
wheresisthesidelengthoftheregularhexagonalcellsandQ isthemaximumnumberofpedestriansexitingthroughthe
openingbetweenthetwocellsinintervalDt.ThesizeoftheopeningavailablebetweentwocellsisillustratedinFig.1.For
instance,r =rforcells2and3inthefigure,whereasr =0forcells1and3.
23 13
LetN(t)denotethemaximumnumberofpedestrianspresentatnodeiattimestept.Foreachdestinationnodei ,set
i 0
N ðtÞ¼þ1.Fornodei,whichcorrespondstoacell,themaximumnumberN(t)isproportionaltotheareaa(t)ofthespace
i0 i i
inthecellunoccupiedbyobstaclesattimestept,or
aðtÞ
NðtÞ¼ i N; ð2Þ
i c

| 494 |     |     | R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 |     |     |
| --- | --- | --- | -------------------------------------------------------- | --- | --- |
pffi
ffiffi
wherec¼ð3 3 =2Þs2 istheareaofthecellandNisthemaximumcapacityofanemptycelltoaccommodatepedestrians.
Severalothervariablesareusedinthepropagationmodel.Letn(t)bethenumberofpedestriansatnodeiattimestept
i
andletD (t)betheproportionofpedestriansatnodeiwhocanmovetotheadjacentdownstreamnodejinintervalDtbe-
ij
tweentimestepstandt+1.ItisassumedthatD (t)ispositivelyproportionaltotheproductofthenumberofpedestrians
ij
accommodatedbytheemptyspaceatnodejattimestept,N(t)(cid:2)n(t),andthedifferencebetweenthepotentialsofthetwo
j j
| cellscorrespondingtonodesiandj,P |     |     | (cid:2)P.Wethereforehave |     |     |
| -------------------------------- | --- | --- | ------------------------ | --- | --- |
i j
ðP (cid:2)PÞ½NðtÞ(cid:2)nðtÞ(cid:3)
| D ðtÞ¼P |     | i j j | j ; |     | ð3Þ |
| ------- | --- | ----- | --- | --- | --- |
ij
|     | k2Ri | f ðP i (cid:2) P k Þ ½N | k ðtÞ(cid:2) n k ðtÞ(cid:3)g |     |     |
| --- | ---- | ----------------------- | ---------------------------- | --- | --- |
whereR isthesetofneighboringnodesdownstreamofnodei.Hill(1982)concludesthatlikemostwalkingprocesses,the
i
routeselectionstrategiesofpedestriansarelargelysubconscious.Ourmodelassumesthatpedestriansselecttargetnodesat
thenexttimestepbyconsideringnotonlythemovementdistance,butalsobytakingintoaccountthedegreeoflocalcon-
gestioninthefrontnodes.Letw (t)bethenumberofpedestrianswhocanbesenttonodejfromtheadjacentupstreamnode
ij
iinintervalDtbetweentimestepstandt+1.Thisgives
| w   | ðtÞ¼minfD | ðtÞnðtÞ;Q | ðtÞg: |     | ð4Þ |
| --- | --------- | --------- | ----- | --- | --- |
| ij  |           | ij i      | ij    |     |     |
Itisunlikelythattheemptyspaceatanodecanaccommodateallofthepedestrianscanbesenttothenodefromadjacent
upstreamnodes.Itisthereforeassumedthattheproportionofemptyspaceatanodethatcanreceivepedestriansfroman
adjacentupstreamnodeispartlyrelatedtothenumberofpedestrianswhocanbesenttothenodefromupstreamnodes.
ThenumberofpedestrianswhomovefromnodeitotheadjacentdownstreamnodejinintervalDtbetweentimestepstand
t+1,y (t),isthengivenby
ij
|     | 8   |      | Pw                   |     |     |
| --- | --- | ---- | -------------------- | --- | --- |
|     | w   | ðtÞ; | ðtÞ6NðtÞ(cid:2)nðtÞ; |     |     |
|     | >>< | ij   | kj j                 | j   |     |
k2Sj
| y ðtÞ¼ |       |                                 |            | ;   | ð5Þ |
| ------ | ----- | ------------------------------- | ---------- | --- | --- |
| ij     |       | Njð t Þ (cid:2) nj ð t Þ w ðtÞ; | otherwise; |     |     |
|        | >>: P | ij                              |            |     |     |
w k j ð tÞ
k 2 S j
whereS isthesetofneighboringnodesupstreamofnodej.Eq.(5)canberewrittenas
j
|     |     | (   | )   |     |     |
| --- | --- | --- | --- | --- | --- |
NðtÞ(cid:2)nðtÞ
|              |     | j           | j          |     |     |
| ------------ | --- | ----------- | ---------- | --- | --- |
| y ij ðtÞ¼min |     | w ij ðtÞ; P | w ij ðtÞ : |     | ð6Þ |
|              |     |             | w kj ðtÞ   |     |     |
k2Sj
Basedontheforegoingdefinitions,thepropagationofpedestrianflowintheevacuationnetworkcanbedescribedbythe
followingequationforallnodesandtimesteps:
|              |     | X    | X                 |     |     |
| ------------ | --- | ---- | ----------------- | --- | --- |
| nðtþ1Þ¼nðtÞþ |     | y    | ðtÞ(cid:2) y ðtÞ: |     | ð7Þ |
| i            |     | i ki | ij                |     |     |
|              |     | k2Si | j2Ri              |     |     |
SeveralpropertiesoftheabovepropagationmodelareprovidedinAppendixA.
2.3.Numericalsimulations
TheproposedmodelingapproachisappliedtothetwosimulationscenariosshowninFig.4aandb.Thesetwoscenarios
are thesamein termsofsize andexits,buthavedifferentinternalconfigurations.Thereare noobstaclesinscenario(a),
whereastherearesixobstaclesinscenario(b).Forbothscenarios,theindoorareasarediscretizedinto19(cid:4)6+20(cid:4)5cells
andanexitisplacedinthenorthwall.Thefollowingparametersareusedintheexperiments:thetimeintervalDt=1.2,the
widthofthecellss=1.0,themaximumnumberofpedestrianspassingthroughtheopeningbetweentwocellsinatime
intervalQ ¼10,themaximumcapacityofanemptycelltoaccommodatepedestriansN¼16,andthemaximumnumber
ofpedestriansmovingfromanupstreamlinkednodei toadestinationnodej ineachtimeinterval(i.e.,themaximum
0 0
numberofpedestrianspassingthroughtheexitinonetimeinterval)Q ðtÞ¼15.
i0j0
Oneofthemostremarkablecharacteristicsofanimalgroupssuchasflocksofbirds,schoolsoffish,andswarmsoflocusts
ishowtheybehaveinformingsuchgroups(e.g.,ParrishandEdelstein-Keshet,1999;Couzinetal.,2002,2005;Cuckerand
Smale,2007).Sometypesofcollectivebehaviorexhibitedbyanimalgroupscanberegardedastheresultofcompetition
amonggroupmembersforlimitedresources.Whenalargenumberofpedestrianspassthroughabottlenecktogether,an
irregularsuccessionofarch-likecrowdscanbeobservednearthebottleneck.Thistypeofcollectivebehaviorhasbeenrepro-
ducedinmicroscopicpedestrianmodelssuchasthesocialforcemodel(Helbingetal.,2000)andthecellularautomatamodel
(KirchnerandSchadschneider,2002).Weuseourproposedmethodtoinvestigatethecollectivebehaviorofpedestriansnear
exitsduringevacuation.
Fig.5showspseudo-colorplotsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellin
scenario(a)attimesteps10,40,and80inthesimulation.Theratioofthenumberofpedestriansineachcelltothecapacity
ofthecellattheinitialtimeis0.35,andtheparameterhinthealgorithmusedtocomputethepotentialofeachcelltakesthe
valuesof0.5,0.7,0.9,0.95,and1.0,respectively.Althoughournetwork-basedmodelneedslesscomputationtimethanmost

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 495
(a) (b)
(c) (d)
Fig.4. Foursimulationscenariosidenticalinsizebutwithdifferentexitsandinternalconfigurations.Forallscenarios,theindoorareasarediscretizedinto
19(cid:4)6+20(cid:4)5cells.(a)Anexitinthenorthwallandnoobstaclesintheindoorarea.(b)Anexitinthenorthwallandsixobstaclesdenotedbytheshaded
rectanglesintheindoorarea.(c)Fourexitsandnoobstaclesintheindoorarea.(d)Anexitinthenorthwallandtwoobstaclesintheindoorarea.
microscopicpedestrianmodels,theappearanceanddisappearanceofarchingcrowdsneartheexitisclearlydiscerniblein
thefigureforeachhvalue.
Itcanalsobeseenthatwhenh=0.5,theverticalanddiagonaldimensionsofthecrowdarerelativelylargeandthehor-
izontaldimensionisrelativelysmall.Asthehvalueincreases,theverticalanddiagonaldimensionsofthecrowddecrease
andthehorizontaldimensionincreases.Whenh=0.9and0.95,theshapeofthecrowdisapproximatelysemicircular,reflect-
ingacommonlyobservedscenario.Whenthehvalueincreasesto1.0,anunreasonablecrowdshapewithlargerhorizontal
andobliquedimensionsandasmallerverticaldimensionemerges.Whenh=1,thepotentialsofthecellsareequaltothe
numberofminimalmovementsalongthecellstotheexits.Amongcellsequallydistantfromanexit,thoseinthehorizontal
andobliquedirectionshavesmallerpotential.Asaresult,mostpedestriansgatherinthehorizontalandobliquedirections
andanodd-shapedcrowdforms.Thus,itissuggestedthatthehvalueshouldbewithintherange[0.9,0.99].
Wenowinvestigatethecollectivebehaviorofpedestriansneartheexitinanindoorareawithinternalobstaclesduring
evacuation.Fig.6displayspseudo-colorplotsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityof
thecellinscenario(b)attimesteps5,20,40,60,80,and100duringanevacuationprocess.Thenumberofpedestriansat
eachnodeattheinitialtimestepis0.35ofthecapacityandtheparameterhtakesthevalueof0.9.Thefigureshowsthatin
theprocessofevacuation,pedestriansbypasstheseobstaclestomoveforwardtotheexitandcollectivebehavioroccursnear
theexit.Thisindicatesthatourmethodcanbeappliedtomodeltheevacuationofpedestriansfromindoorareaswithinter-
nalobstacles.
Itcanalsobeseenthattwooftheobstaclesclosetotheexitblocktheobliquepathstotheexitandthatpedestrians
approachingtheexitcanmovealongthehorizontalandverticalpathsonly.Becausethenumberofpedestriansaccumulating
ontheverticalpathsisgreaterthanthenumberofpedestrianscomingtogetheronthehorizontalpaths,thepedestrianson
theverticalpathstakemoretimetoleavetheareaduetocongestion.Pedestriansgatherinthecellsneartheexitalongthe
horizontalandverticalpathssimultaneouslybeforeacertaintimestep.Afterthattimestep,pedestriansonthehorizontal
pathshavealreadylefttheindoorarea,whereasthoseontheverticalpathshavenot.Thismeansthatthespecificbottleneck
spaceintheroomhasbeenidentified.
Wenowinvestigatespillbackanddissipationamongpedestriansonlines1–8(seeFig.4)asthefinalpartoftheinitial
analysis.Ateachtimestep,pedestriansnotonlymovealongthequeuesoneachline,butalsomoveintooroutofthequeues.
Thespillbackanddissipationbehaviorofthesepedestriansisdifferentfromthatofvehicletrafficonasinglelane.Fig.7a–d
showstime–spacediagramsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellonlines
1–4whenh=0.9andn(0)=0.25N(0)(whereiisanynode).Itcanbeseenthattheevolutionofthepedestrianflowonthese
i i
linesovertimeisdividedintothreephases.Inphaseone,theendsofthefreeflowinthecellsrelativelydistantfromtheexit

496 R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506
θ = 0.5, t = 10 θ = 0.5, t = 40 θ = 0.5, t = 80 1.0
0.8
0.6
0.4
0.2
0
θ = 0.7, t = 10 θ = 0.7, t = 40 θ = 0.7, t = 80 1.0
0.8
0.6
0.4
0.2
0
θ = 0.9, t = 10 θ = 0.9, t = 40 θ = 0.9, t = 80 1.0
0.8
0.6
0.4
0.2
0
θ = 0.95, t = 10 θ = 0.95, t = 40 θ = 0.95, t = 80 1.0
0.8
0.6
0.4
0.2
0
θ = 1.0, t = 10 θ = 1.0, t = 40 θ = 1.0, t = 80 1.0
0.8
0.6
0.4
0.2
0
Fig.5. Pseudo-colorplotsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellattimesteps10,40,and80duringan
evacuationprocessinscenario(a)whenni(0)=0.35Ni(0)(whereiisanynode)andtheparameterh=0.5,0.7,0.9,0.95,and1.0.(Forinterpretationofthe
referencestocolourinthisfigurelegend,thereaderisreferredtothewebversionofthisarticle.)
θ = 0.9, t = 5 θ = 0.9, t = 20 θ = 0.9, t = 40 1.0
0.8
0.6
0.4
0.2
0
θ = 0.9, t = 60 θ = 0.9, t = 80 θ = 0.9, t = 100 1.0
0.8
0.6
0.4
0.2
0
Fig.6. Pseudo-colorplotsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellattimesteps5,20,40,60,80,and100
duringevacuationinscenario(b)whenni(0)=0.35Ni(0)(whereiisanynode)andh=0.9.(Forinterpretationofthereferencestocolourinthisfigurelegend,
thereaderisreferredtothewebversionofthisarticle.)
dissipateandthecongestedflowinthecellsrelativelyclosetotheexitpropagatestobothendsofthelines.Asaresult,the
endsofthepedestrianqueuesmovetothemiddleofthelinesandpedestrianscometogetherinthecorrespondingportions
ofthecells.Inphasetwo,thecellsoccupiedbypedestriansaresaturatedandthecongestedflowinthesecellsremainsun-
changedforsometime.Inphasethree,thecongestedflowinthecellattheendofeachqueueeasesandthelengthofthe

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 497
| 120 |     | 120 |     |     |     |
| --- | --- | --- | --- | --- | --- |
| (a) |     |     | (b) |     |     |
| 100 |     | 100 |     |     | 0.8 |
| 80  |     | 80  |     |     |     |
0.6
| 60  |     | 60  |     |     |     |
| --- | --- | --- | --- | --- | --- |
| t   |     | t   |     |     |     |
0.4
| 40  |     | 40  |     |     |     |
| --- | --- | --- | --- | --- | --- |
0.2
| 20  |       | 20   |      |       |     |
| --- | ----- | ---- | ---- | ----- | --- |
| 1   |       | 1    |      |       |     |
| 1 5 | 10 15 | 20 1 | 5 10 | 15 20 |     |
|     | h     |      | h    |       |     |
| 120 |       | 120  |      |       |     |
| (c) |       |      | (d)  |       |     |
| 100 |       | 100  |      |       |     |
0.8
| 80  |     | 80  |     |     |     |
| --- | --- | --- | --- | --- | --- |
0.6
| 60  |     | 60  |     |     |     |
| --- | --- | --- | --- | --- | --- |
| t   |     | t   |     |     |     |
0.4
| 40  |       | 40   |      |       |     |
| --- | ----- | ---- | ---- | ----- | --- |
| 20  |       | 20   |      |       | 0.2 |
| 1   |       | 1    |      |       |     |
| 1 5 | 10 15 | 20 1 | 5 10 | 15 20 |     |
|     | h     |      | h    |       |     |
Fig.7. Time–spacediagramsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellonlines(a)1,(b)2,(c)3,and(d)4in
Fig.4whenh=0.9andni(0)=0.25Ni(0)(whereiisanynode).hdenotesthehorizontalcoordinatesofthecellsonlines1–4.
| 90  |     | 90  |     |     |     |
| --- | --- | --- | --- | --- | --- |
| (a) |     | (b) |     |     |     |
| 80  |     | 80  |     |     |     |
0.8
| 60  |     | 60  |     |     |     |
| --- | --- | --- | --- | --- | --- |
0.6
| t   |     | t   |     |     |     |
| --- | --- | --- | --- | --- | --- |
| 40  |     | 40  |     |     |     |
0.4
| 20  |       | 20   |      |       | 0.2 |
| --- | ----- | ---- | ---- | ----- | --- |
| 1   |       | 1    |      |       |     |
| 1 5 | 10 15 | 20 1 | 5 10 | 15 20 |     |
|     | h     |      | h    |       |     |
| 90  |       | 90   |      |       |     |
| (c) |       | (d)  |      |       |     |
| 80  |       | 80   |      |       |     |
0.8
| 60  |     | 60  |     |     |     |
| --- | --- | --- | --- | --- | --- |
0.6
| t   |     | t   |     |     |     |
| --- | --- | --- | --- | --- | --- |
| 40  |     | 40  |     |     |     |
0.4
| 20  |       | 20   |      |       | 0.2 |
| --- | ----- | ---- | ---- | ----- | --- |
| 1   |       | 1    |      |       |     |
| 1 5 | 10 15 | 20 1 | 5 10 | 15 20 |     |
|     | h     |      | h    |       |     |
Fig.8. Time–spacediagramsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellonlines(a)5,(b)6,(c)7,and(d)8in
Fig.4whenh=0.9andni(0)=0.25Ni(0)(iisanynode).hdenotesthehorizontalcoordinatesofthecellsonlines5–8.

| 498 |     |     | R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 |     |     |     |     |
| --- | --- | --- | -------------------------------------------------------- | --- | --- | --- | --- |
pedestrianqueue decreases.Oncephase one has occurred,phases two and threealternate until allof the pedestrians on
theselineshavedissipated.
Thequeuesonthelinesclosetotheexitrequiremoretimetodissipate.Inphaseone,thecongestedflowonline1,which
isrelativelydistantfromtheexit,propagatestothetwoendsofthelineattwopositionsdeviatingfromthemiddleofthe
line,whereasthecongestedflowineachoflines2–4,whicharerelativelyclosetotheexit,propagatesatonepositioninthe
middleoftheline.
Fig.8a–distime–spacediagramdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellin
lines5–8whenh=0.9andn(0)=0.25N(0)(iisanynode).Thethreephasesalreadydescribedcanagainbeobserved.How-
|     |     | i   | i   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
ever,therearetwomaindifferencesbetweenFigs.7and8.Onlines5and6,whicharerelativelyclosetoobstacles,thedis-
sipationoftheendsofthefreeflowandthepropagationofthecongestedflowinphaseoneareirregularduetotheobstacles.
Thetimerequiredtoemptythecellsoneithersideofthemiddleoftheselinesisdifferent.Thetimerequiredtoemptythe
cellontheleft-handsideislessthanthatrequiredtoemptythecorrespondingcellontheright-handsideduetotheexis-
tenceofobstaclesandthegeometryofthespace.
3.Propagationmodelformultipleflowsofpedestrians
3.1.Modeldescription
Thecelltransmissionmodelproposedintheprevioussectionconsidersaflowofpedestrianswithonedestination,i.e.,the
modelisusedtopredictthepropagationofpedestriansinindoorareaswithonlyoneexit.Inthissection,themodelisex-
tendedtoformulatethepropagationofmultipleflowsofpedestrianstargetingdifferentdestinationsorexits.Thenotations
usedforthepotentialsofcellscorrespondingtoeachexit,themaximumflowsofthearcs,andthecapacitiesofthenodesin
theevacuationnetworkarethesameasthoseemployedinSection2.2.Othervariablesarenotatedasfollows.LetEdenote
thesetofdestinationnodescorrespondingtotheexits,neðtÞthenumberofpedestrianstargetingdestinationnodeeatnodei
i
attimestept,andDeðtÞtheproportionofpedestrianstargetingdestinationnodeeatnodeiwhocanmovetotheadjacent
ij
nodejinintervalDtbetweentimestepstandt+1.
Fortheadjacentdownstreamnodej,DeðtÞisassumedtobeinproportiontotheproductofthenumberofpedestrians
ij
attimestept,NðtÞ(cid:2)P
accommodatedbytheemptyspaceatnodej j nmðtÞ, andthedifferencebetweenthepotentials
| ofthetwonodescorrespondingtodestinationnodee,Pe(cid:2)Pe.Itfollowsthat: |     |     |     |     |     | m2E j |     |
| ----------------------------------------------------------------------- | --- | --- | --- | --- | --- | ----- | --- |
|                                                                         |     |     |     |     | i j |       |     |
|                                                                         | 8   | h   | i   |     |     |       |     |
P
|         | >>< ð P e i (cid:2) P | e j Þ N j ð t Þ(cid:2)           | n m ð t Þ            |         |      |     |     |
| ------- | --------------------- | -------------------------------- | -------------------- | ------- | ---- | --- | --- |
|         | (cid:3)               |                                  | m 2E j (cid:4)       | j 2 R e |      |     |     |
| De ðtÞ¼ | P                     | e e                              | P m                  | i       | ;    |     | ð8Þ |
| ij      | k2 R e ð              | P i (cid:2)P k Þ ½ N kðtÞ(cid:2) | m 2 E n k ðtÞ(cid:3) |         |      |     |     |
|         | >>: i                 |                                  |                      |         |      |     |     |
|         | 0                     |                                  |                      | ot h er | wise |     |     |
whereRe
i isthesetofneighboringnodesdownstreamofnodeicorrespondingtodestinationnodee.
LetweðtÞbethenumberofpedestrianstargetingdestinationnodeewhocanbesenttonodejfromnodeiinintervalDt
ij
betweentimestepstandt+1.Itisassumedthatthemaximumnumberofpedestrianstargetingdestinationnodeeand
movingtonodejfromnodeiinintervalDtbetweentimestepstandt+1ispositivelyproportionaltothenumberofpedes-
trianstargetingdestinationnodeeatnodeiwhocanmovetonodejintheintervalDt.weðtÞisthenformulatedas
ij
|            | (        |       |      | DeðtÞneðtÞ   |                    | )   |     |
| ---------- | -------- | ----- | ---- | ------------ | ------------------ | --- | --- |
| we ðtÞ¼min | De ðtÞne | ðtÞ;Q | ðtÞP | ij           | i                  | :   | ð9Þ |
| ij         | ij       | i     | ij   | ½DmðtÞn mðtÞ | þDmðtÞnmðtÞ(cid:3) |     |     |
|            |          |       | m2E  | ij i         | ji                 | j   |     |
Furthermore,itisassumedthattheproportionofemptyspaceatanodethatcanreceivepedestriansfromanadjacent
upstreamnodeispartlyrelatedtothenumberofpedestrianswhocanbesenttothenodefromupstreamnodes.Thenumber
ofpedestrianstargetingdestinationnodeewhomovefromnodeitonodejinintervalDtbetweentimestepstandt+1,
yeðtÞ,isthenwrittenas
ij
|            | (       |               | P         | )      |     |     |      |
| ---------- | ------- | ------------- | --------- | ------ | --- | --- | ---- |
|            |         | NðtÞ(cid:2) j | nmðtÞ     |        |     |     |      |
| ye ðtÞ¼min | we ðtÞ; |               | m 2 E j   | we ðtÞ | ;   |     | ð10Þ |
| ij         | ij      | P             | P w m ðtÞ | ij     |     |     |      |
|            |         | m2E           | k2 Sm k j |        |     |     |      |
j
whereSe isthesetofneighboringnodesupstreamofnodejcorrespondingtodestinationnodee.
j
Basedontheabovedefinitions,thepropagationofmultipleflowsofpedestrianstargetingdifferentexitsintheevacuation
networkwithmultipledestinationnodescanbedescribedby
|                |     | X            | X      |     |     |     |      |
| -------------- | --- | ------------ | ------ | --- | --- | --- | ---- |
| neðtþ1Þ¼neðtÞþ |     | yeðtÞ(cid:2) | yeðtÞ; |     |     |     | ð11Þ |
| i              | i   | ki           | ij     |     |     |     |      |
|                |     | k2Se         | j2Re   |     |     |     |      |
|                |     | i            | i      |     |     |     |      |
forallnodesandtimesteps.
Inthefollowingsection,weapplythepropagationmodeltoasimulationscenarioinvolvingmultipleexits.

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 499
3.2.Numericalsimulations
Thepropagationmodelformultipleflowsofpedestriansisusedtosimulatepedestrianevacuationinthescenarioshown
inFig.4c.Theindoorareasarediscretizedinto19(cid:4)6+20(cid:4)5cells,therearenoobstaclesinthisscenario,andthefourwalls
| θ = 0.9, t = 10 |     | θ = 0.9, t = 40 | θ = 0.9, t = 80 |     |
| --------------- | --- | --------------- | --------------- | --- |
1.0
0.8
0.6
0.4
0.2
0
Fig.9. Pseudo-colorplotsdelineatingtheratioofthetotalnumberofpedestriansineachcelltothecapacityofthecellattimesteps10,40,and80during
anevacuationprocessinscenario(c)whenne ð0Þ¼0:15Nið0Þ(whereiisanynodeandeeE)andtheparameterh=0.9.(Forinterpretationofthereferences
i
tocolourinthisfigurelegend,thereaderisreferredtothewebversionofthisarticle.)
| θ = 0.9, t = 10 |     | θ = 0.9, t = 40 | θ = 0.9, t = 70 |     |
| --------------- | --- | --------------- | --------------- | --- |
1.0
0.8
0.6
0.4
0.2
0
Fig.10. Pseudo-colorplotsdelineatingtheratioofthenumberofpedestrianstargetingexit1ineachcelltothecapacityofthecellattimesteps10,40,and
70duringanevacuationprocessinscenario(c)whenne ð0Þ¼0:15Nið0Þ(whereiisanynodeandeeE)andtheparameterh=0.9.(Forinterpretationofthe
i
referencestocolourinthisfigurelegend,thereaderisreferredtothewebversionofthisarticle.)
| 120 |     | 120 |     |     |
| --- | --- | --- | --- | --- |
| (a) |     | (b) |     |     |
| 100 |     | 100 |     |     |
0.8
| 80  |     | 80  |     |     |
| --- | --- | --- | --- | --- |
0.6
| t 60 |     | 60  |     |     |
| ---- | --- | --- | --- | --- |
t
0.4
| 40   |       | 40  |          |     |
| ---- | ----- | --- | -------- | --- |
| 20   |       | 20  |          | 0.2 |
| 5 10 | 15 20 | 5   | 10 15 20 |     |
| h    |       |     | h        |     |
| 120  |       | 120 |          |     |
| (c)  |       | (d) |          |     |
| 100  |       | 100 |          |     |
0.8
| 80  |     | 80  |     |     |
| --- | --- | --- | --- | --- |
0.6
| 60  |     | 60  |     |     |
| --- | --- | --- | --- | --- |
| t   |     | t   |     |     |
0.4
| 40  |     | 40  |     |     |
| --- | --- | --- | --- | --- |
|     |     | 20  |     | 0.2 |
20
| 5 10 | 15 20 | 5   | 10 15 20 |     |
| ---- | ----- | --- | -------- | --- |
| h    |       |     | h        |     |
Fig.11. Time–spacediagramsdelineatingtheratioofthetotalnumberofpedestriansineachcelltothecapacityofthecellonlines(a)9,(b)10,(c)11,and
ð0Þ¼0:15Nið0Þ(whereiisanynodeandeeE).hdenotesthehorizontalcoordinatesofthecellsonlines9–12.
(d)12inFig.4whenh=0.9andne i

500 R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506
eachhouseoneexit.Thefollowingparameterstakevaluesthesameasthoseusedinthenumericalsimulationspresentedin
Section2.3.Inotherwords,thetimeintervalDt=1.2,thewidthofthecellss=1.0,themaximumnumberofpedestrians
passingthroughtheopeningbetweentwocellsinatimeintervalQ ¼10,themaximumcapacityofanemptycelltoaccom-
modatepedestriansN¼16,andthemaximumnumberofpedestriansmovingtoeachdestinationnodej fromupstream
0
linkednodei ineachtimeintervalQ ðtÞ¼15.
0 i0j0
Fig.9displayspseudo-colorplotsdelineatingtheratioofthetotalnumberofpedestriansineachcelltothecapacityofthe
cellinscenario(c)attimesteps10,40,and80inthesimulation.Here,theratioofthenumberofpedestrianstargetingeach
ofthefourexitsineachcelltothecapacityofthecellattheinitialtimeis0.15andtheparameterhinthealgorithmusedto
computethepotentialsis0.9.Pedestrianstargetingdifferentexitsaffecteachotherandanumberofpedestriansslowdown
duetoconfrontingotherstargetingtheotherexits.Asaresult,crowdsappearnotonlynearthefourexits,butalsoatthe
centeroftheroom.Neareachexit,pedestrianstargetingtheexitcompetewitheachotherforthelimitedspaceavailable
togothroughtheexit.However,atthecenteroftheroom,pedestrianstargetingdifferentexitssharethepathstoeachexit.
Thesimulationresultsrevealthecollectivebehaviorofpedestrianstargetingthesameexit.Fig.10showspseudo-color
plotsdelineatingtheratioofthenumberofpedestrianstargetingexit1ineachcelltothecapacityofthecellattimesteps10,
40,and70inthisscenario.ComparisonofFigs.5and10showsthatforthesamehvalueof0.9,thecrowdneartheexitinthe
northwalltakesadifferentshapeineachofthetwoscenarios.Thisisunderstandableduetopedestriansonverticalpaths
approachingtheexitataslowerspeedthanthoseonhorizontalpathsinscenario(c),leadingtothehorizontaldimensionof
thecrowdbeinglargerthantheverticaldimension.
The spillback and dissipation of pedestrians in this scenario are also investigated. Fig. 11 shows time–space diagrams
delineatingthe ratio of the total numberof pedestriansin each cell tothe capacity of the cell on lines 9–12 (see Fig. 4).
Onecanseethatonline9,twotransitionzonesinwhichthepedestriandensitylevelisrelativelylowemergeandbecome
largerastimeelapsesoverthecourseoftheevacuationprocess.Asaresult,thepedestrianqueueonthelineisdividedinto
threeshortqueues,twoneareachofthetwoexitsandoneinthemiddleoftheline.Whenthequeueinthemiddleoftheline
disappears,thetwotransitionzonesalsodisappear.Fortheotherthreelines,thethreephasesdescribedinSection2.3can
alsobeobserved.Furthermore,thethreephasesbecomemoreobviousonthelineadjacenttoexit1.
4.Potentialconsideringpedestriancongestion
4.1.Computationprocess
ThemodelproposedinSection2canbeusedtoprovidevaluableinformationfordesigningandadjustingtheinternal
layoutofandthepositionsofexitsinbuildings.Forabuildingwithanexistinglayoutofinternalobstaclesandexitpositions,
anothermodelisrequiredtoassignpedestrianflowanddeterminepedestrianmovementrouteswithinthebuildingspace.
Indynamicvehicletrafficassignment,itisgenerallyassumedthatvehicleschoosetravelroutesonthebasisoftheircom-
parativetime-varyingtravelcosts.Travelcostconsistsoffree-flowcostandthecostduetovehiclecongestionontheroute.It
iscomputedinanestedform(HuangandLam,2002)andthecomputationalprocessisrelativelycomplex.Here,thegeneral-
izedpotentialofeachcellisdefinedandusedtomeasurethevalueoftherespectiveweightingsassignedtotheroutedistance
from the cell to the target exits and the congestiondisutility caused by front pedestrians on the exit routes. Suppose all
pedestriansselecttargetcellsatthenexttimesteptoreducethegeneralizedpotentialofeachsuchcelltowardthedesti-
nation.Thisimpliesthatinselectingmovementroutestotargetexits,pedestriansconsidernotonlyroutedistancestodif-
ferenttargetexits,butalsotakeintoaccountthecongestioncostscausedbyfrontpedestriansonsuchroutes(Hoogendoorn
andBovy,2004a,b;Kretz,2009;Xiaetal.,2009;Hartmann,2010).
Analgorithmforcomputingthegeneralizedpotentialsofcellsisdeveloped.Someofthenotationsforthealgorithmare
givenasfollows.LetCdenotethesetofcellsintheentirepedestrianspace,Cethesetofcellsnearexite,n thenumberof
i
pedestriansincelli,andP~e thegeneralizedpotentialofcellitowardexite.LetUe representwhethercelliisassignedthe
i i
generalizedpotentialtowardexite.Ittakesthevalueof0ifcelliisnotassignedthepotential;1ifcelliwillbeassigned
thepotential;and2ifcellihasbeenassignedthepotential.Letm(cid:2) denotethenumberofcellsthatwillbeassignedthepo-
tential.Thegeneralizedpotentialsarecomputedbythefollowingalgorithm:
Step1: Forallcellsi2CnCe,setUe¼0;forallcellsjeCe,setUe¼1andP~e¼1.Setm(cid:2) ¼jCejandl=1.
i j j
Step2: Ifm(cid:2) ¼0,stop;otherwisegotostep3.
Step3: ForeachcellieVe,setUe¼2,whereVe¼fiji2C;Ue¼1andP~e6lg.Setm(cid:2) m(cid:2) (cid:2)jVej;
i i i
Step4: For each cell ieC with the Ue value updated at step 3, check its adjacent cells in all six directions: for each
i
cell j that is connective with cell i and Ue¼0, set Ue¼1, m(cid:2) m(cid:2) þ1 and, if jWej¼1, let P~e¼P~eþ1þsn; if
s jW P e j j> 0; 1, let P~e j ¼P k2We j P~e k =jWe j jþhþsn j . H j ere, We j ¼f j i (cid:5) (cid:5)cells iandjareconnective j ;andUe i ¼2 j g, h i e(0,1], j and
Step5: Setl l+1andgotostep2.
Inthealgorithm,parameterhhasthesamemeaningasinthealgorithmpresentedinSection2.1andthemeaningofsetWeis
j
similartothatofsetXe.Parametersisusedtoweighttheeffectofthenumberoffrontpedestriansonexitroutesonthe
j

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 501
potentialvalueofacell.Alargersvalueindicatesthatpedestrianspaymoreattentiontothecongestiondisutilitycausedby
frontpedestriansonexitroutes.Inthefollowingsection,weusethealgorithmdevelopedtoinvestigatepedestrianroute
choicebehaviortakingcongestiondisutilityintoaccount.
4.2.Numericalsimulations
ThealgorithmusedtocomputegeneralizedpotentialisappliedtothesimulationscenarioshowninFig.4d.Theindoor
areasarediscretizedinto19(cid:4)6+20(cid:4)5cells,therearetwoobstaclesinthescenario,andoneexitislocatedinthenorth
wall. The input parameters take the same values as those used in previous numerical simulations, i.e., the time interval
Dt=1.2,thewidthofthecellss=1.0,themaximumnumberofpedestrianspassingthroughtheopeningbetweentwocells
inatimeintervalQ ¼10,themaximumcapacityofanemptycelltoaccommodatepedestriansN¼16,andthemaximum
numberofpedestriansmovingfromupstreamlinkednodei tothedestinationnodej ineachtimeintervalQ ðtÞ¼15.
0 0 i0j0
Wenowinvestigatehowcongestiondisutilityonfrontroutestakenbypedestriansaffectstheirroutechoicebehavior.
TheratioofthenumberofpedestriansineachcelltothecapacityofthecellattheinitialtimeisshowninFig.12andh
inthealgorithmtakesthevalueof0.9.Fig.13showspseudo-colorplotsdelineatingtheratioofthenumberofpedestrians
ineachcelltothecapacityofthecellattimestep20wherethevalueofsvariesfrom0to0.08withanintervalof0.01.
Inthisscenario,therearetworoutesapproachingtheexit,i.e.,routes1and2,runningfromthewestandtheeast,respec-
tively(seeFig.4).Attheinitialtime,mostpedestrianscongregateincellsonroute2.Fig.13showsthatwithanincreaseins,
thenumberofpedestriansselectingroute1increasesandthenumberofpedestriansinthecrowdonroute2declines.This
phenomenonisanalyzedfurtherthroughFig.14.
Fig.14displaystheevolutionaryprocessofthenumberofpedestriansselectingroutes1and2,respectively,intheabove
simulations.Onecanseethatasthesvalueincreases,thenumberofpedestriansselectingroute1increasesandthetime
takenforallpedestrianstoleavetheroomfalls.Inaddition,anincreasingsvalueaffectstherateofdeclineinthenumber
ofpedestriansonroute2.Whenthesvalueislargerthan0.05,thetimetakenforallpedestrianstoleavetheroomviaeachof
thetworoutesisvirtuallythesameandastateofequilibriumisreached.
θ = 0.9, t = 0 1.0
0.8
0.6
0.4
0.2
0
Fig.12. Aclassofinitialpedestriandistributionsinscenario(d)inFig.4.
θ = 0.9, τ = 0, t = 20 θ = 0.9, τ = 0.01, t = 20 θ = 0.9, τ = 0.02, t = 20 1.0
0.8
0.6
0.4
0.2
0
θ = 0.9, τ = 0.03, t = 20 θ = 0.9, τ = 0.04, t = 20 θ = 0.9, τ = 0.05, t = 20 1.0
0.8
0.6
0.4
0.2
0
θ = 0.9, τ = 0.06, t = 20 θ = 0.9, τ = 0.07, t = 20 θ = 0.9, τ = 0.08, t = 20 1.0
0.8
0.6
0.4
0.2
0
Fig.13. Pseudo-colorplotsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellattimestep20duringanevacuation
processinscenario(d)ofFig.4whenhtakesthevalueof0.9andsvariesfrom0to0.08withanintervalof0.01.Theratioofthenumberofpedestriansin
eachcelltothecapacityofthecellattheinitialtimeisshowninFig.12.(Forinterpretationofthereferencestocolourinthisfigurelegend,thereaderis
referredtothewebversionofthisarticle.)

| 502 |     | R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 |     |     |     |     |     |     |
| --- | --- | -------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500
|     | τ = 0 | route 1 |     | τ = 0.01 | route 1 |     | τ = 0.02 | route 1 |
| --- | ----- | ------- | --- | -------- | ------- | --- | -------- | ------- |
|     |       | route 2 |     |          | route 2 |     |          | route 2 |
| 400 |       |         | 400 |          |         | 400 |          |         |
| 300 |       |         | 300 |          |         | 300 |          |         |
| 200 |       |         | 200 |          |         | 200 |          |         |
| 100 |       |         | 100 |          |         | 100 |          |         |
| 0   |       |         | 0   |          |         | 0   |          |         |
| 20  | 50    | 100 150 | 20  | 50       | 100 150 | 20  | 50 100   | 150     |
|     | Time  |         |     | Time     |         |     | Time     |         |
snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500
|     | τ = 0.03 | route 1 |     | τ = 0.04 | route 1 |     | τ = 0.05 | route 1 |
| --- | -------- | ------- | --- | -------- | ------- | --- | -------- | ------- |
| 400 |          | route 2 | 400 |          | route 2 | 400 |          | route 2 |
| 300 |          |         | 300 |          |         | 300 |          |         |
| 200 |          |         | 200 |          |         | 200 |          |         |
| 100 |          |         | 100 |          |         | 100 |          |         |
| 0   |          |         | 0   |          |         | 0   |          |         |
| 20  | 50       | 100 150 | 20  | 50       | 100 150 | 20  | 50 100   | 150     |
|     | Time     |         |     | Time     |         |     | Time     |         |
snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500 snairtsedep fo rebmun ehT 500
|     | τ = 0.06 | route 1 |     | τ = 0.07 | route 1 |     | τ = 0.08 | route 1 |
| --- | -------- | ------- | --- | -------- | ------- | --- | -------- | ------- |
| 400 |          | route 2 | 400 |          | route 2 | 400 |          | route 2 |
| 300 |          |         | 300 |          |         | 300 |          |         |
| 200 |          |         | 200 |          |         | 200 |          |         |
| 100 |          |         | 100 |          |         | 100 |          |         |
| 0   |          |         | 0   |          |         | 0   |          |         |
| 20  | 50       | 100 150 | 20  | 50       | 100 150 | 20  | 50 100   | 150     |
|     | Time     |         |     | Time     |         |     | Time     |         |
Fig.14. Theevolutionaryprocessofthenumberofpedestriansselectingroutes1and2,respectively,ineachsimulationinscenario(d)ofFig.4whenh
takesthevalueof0.9andsvariesfrom0to0.08withanintervalof0.01.Theratioofthenumberofpedestriansineachcelltothecapacityofthecellatthe
initialtimeisshowninFig.12.
|     | (a) |     |     |     | (b) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 80  |     |     | 80  |     |     |     |     |
0.8
|     | 60  |      |     | 60  |      |     | 0.6 |     |
| --- | --- | ---- | --- | --- | ---- | --- | --- | --- |
|     | t   |      |     | t   |      |     |     |     |
|     | 40  |      |     | 40  |      |     | 0.4 |     |
|     | 20  |      |     | 20  |      |     | 0.2 |     |
|     |     | 5 10 | 15  | 20  | 5 10 | 15  | 20  |     |
|     |     | h    |     |     | h    |     |     |     |
Fig.15. Time–spacediagramsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecellonlines(a)13,and(b)14inFig.4
whenh=0.9,s=0.06,andtheratioofthenumberofpedestriansineachcelltothecapacityofthecellattheinitialtimeisthesameasthatshowninFig.12.
hdenotesthehorizontalcoordinatesofthecellsonlines13and14.
Inthefinalpartoftheanalysis,weinvestigatethespillbackanddissipationofpedestriansonlines13and14(seeFig.4).
Fig.15showstime–spacediagramsdelineatingtheratioofthenumberofpedestriansineachcelltothecapacityofthecell
onlines13and14whenh=0.9,s=0.06,andtheratioofthenumberofpedestriansineachcelltothecapacityofthecellat

R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 503
theinitialtimeisthesameasthatshowninFig.12.Itcanbeseenthattheevolutionofthepedestrianflowonline13over
timeisdividedintotwophases.Inphaseone,thedissipationandpropagationofthepedestrianflowoccursimultaneously
and a congested group of pedestrians splits into two groups with mixed flows on routes 1 and 2. In phase two, the two
groupsofpedestrianswithmixedflowsgraduallydissipate.Theevolutionofthepedestrianflowonline14overtimeisdi-
videdintofourphases.Twopedestrianflowsemergeinthefirsttwophases,thefirstbeingarelativelydensegroupofpedes-
trians that dissipates and the second being a relatively low-density group that propagates. In phase three, the overall
pedestrianflowcontinuestodissipateandpropagatesimultaneouslyandthetwogroupsofmixedflowsonroutes1and
2convergeintoonecongestedflow.Thecongestedflowgraduallydissipatesinphasefour.
5.Conclusions
Thispaperpresentsaninnovativemethodofconstructingaplausibleframeworktostudypedestrianmovementroute
choicebehaviorandpredictthephysicalcongestionofpedestriansattemptingtoevacuatefromaclosedareawithinternal
obstacles.Thisisachievedbyconvertingthepedestrianevacuationproblemintoanetworkproblemandapplyingthecell
transmissionmodelproposedtodeterminethepropagationofpedestrianflow.Inthisway,mostcurrentdynamictraffic
assignmenttechniquescanbeuseddirectlytosolvethepedestrianevacuationproblem.Theproposedmethodisextended
toexaminethecollection,dissipation,andpropagationbehaviorofmultipleflowsofpedestrianstargetingdifferentexitsand
toassignpedestrianflowinspaceduringtheevacuationprocess.
Thenetwork-basedmodelproposedinthispaperdiffersfromtraditionalnetwork-basedmodelsinseveralaspects.First,
becauseourmodeldiscretizeseachroom,lobby,andcorridorindetailandusesmultiplenodestorepresentthem,itallows
forcarefulconsiderationoftheinternalobstaclesinabuildingandthephysicalcongestionofpedestrians.Second,thedivi-
sionofpedestrianspaceintoisotropichexagonalcellsallowsfortheflowofpedestriansintoneighboringcellstobedefined
inidenticalterms.Third,anovelfeatureofthemodelliesintheuseofpotentialtodetermineroutechoicebehavioramong
pedestrians.Wedevelopedtwoalgorithmstocomputethetwoclassesofpotential.Oneclassmeasurestheroutedistanceto
thetargetexitandtheotherreflectsthevalueoftherespectiveweightingsassignedtotheroutedistancetothetargetexit
andthecongesteddisutilitycausedbyfrontpedestriansonexitroutes.
HoogendoornandBovy(2004a,b)proposeapedestrianmodelbasedontheconceptofutilitymaximizationthatcanbe
usedtopredicttheroutechoicesandactivityschedulingofpedestrians.Theydevelopedanapproachforthedynamicassign-
mentofpedestrianflowsincontinuoustimeandspace.Ourmodeldiffersfromtheirsonseveralcounts.First,theirmodel
treatspedestriansasdiscreteindividuals,whereaspedestriansinacertainareacanberegardedasanentityunderourmod-
el.Second,theirmodelreliesontheoptimalcontroltheoryindepictingtheroutechoicesandactivityschedulingofpedes-
trians.Incontrast,ourmodeldeterminespedestrianroutechoiceonthebasisofpotential, a measurereflectingboththe
routedistancetothedestinationandpedestriancongestion.Third,thetwomodelsaredesignedtoservedifferentpurposes.
Theirmodelismainlyusedtoassignpedestrianflowandpredictroutechoiceandactivityschedulingamongpedestrians,
whereasthemainapplicationofourmodelistoinvestigatethecollection,spillback,anddissipationbehaviorofpedestrians
andassignpedestrianflowinspace.
Thesimulationresultsforthefourscenariosexaminedinthispapershowthattheproposedmethodcanbeusedtopre-
dicttheevolutionofpedestrianflowovertimeandspaceinindoorareaswithinternalobstacles.Itcanalsobeusedtomodel
collection,propagation,anddissipationbehavioramongpedestrians,andinparticulartoevaluatetheshapeandextentof
congestion near exits. This allows for bottlenecks caused by obstacles on an evacuation route to be identified and for
propagation–dissipationprocessestobeexplored.
Issuesworthyofinvestigationinfutureresearchaimedatextendingthemethodproposedinthispaperincludehowthe
pedestrianevacuationprocessunfoldswhenconditionsinindoorareas(e.g.,themaximumnumberofpedestriansallowedin
eachcellandthemaximumflowofpedestriansbetweencells)changeovertimeandspace.Inaddition,theproposedmethod
couldalsobeappliedinstudiesoftheemergenceofcollectivestatesinsystemssuchasflocksofbirds,schoolsoffish,and
swarmsoflocusts.
Acknowledgements
Weextendoursincerethankstotheanonymousrefereesfortheirconstructivecomments.Theworkdescribedinthis
paperwasjointlysupportedbygrantsfromtheNationalNaturalScienceFoundationofChina (70821061and71001047),
theNationalBasicResearchProgramofChina(2006CB705503),theProgramofHigher-levelTalentsofInnerMongoliaUni-
versity (Z20090113),andtheResearchGrantsCounciloftheHongKongSpecialAdministrativeRegion,China(HKU7184/
10E).
AppendixA
A.1.Modelproperties
ThepedestrianpropagationmodeldiscussedinSection2.2hasthefollowingproperties:

| 504 |     |     |     | R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 |     |                   |     |     |     |     |     |     |
| --- | --- | --- | --- | -------------------------------------------------------- | --- | ----------------- | --- | --- | --- | --- | --- | --- |
|     |     | P   |     |                                                          |     | NðtÞ(cid:2)nðtÞPP |     |     |     | P   |     |     |
Property 1. When w ðtÞ6NðtÞ(cid:2)nðtÞ, then y ðtÞ holds; when w ðtÞ>NðtÞ(cid:2)nðtÞ, then
| NðtÞ(cid:2)nðtÞ¼P |     |         | k 2 S j kj    | j   | j   | j   | j   | k2Sj kj |     |     | k2Sj kj j | j   |
| ----------------- | --- | ------- | ------------- | --- | --- | --- | --- | ------- | --- | --- | --------- | --- |
|                   |     | y       | ð t Þ ho lds. |     |     |     |     |         |     |     |           |     |
| j                 | j   | k2Sj kj |               |     |     |     |     |         |     |     |           |     |
Proof.
|     | X ðtÞ6NðtÞ(cid:2)nðtÞ) |     |     | X         | X    | ðtÞ6NðtÞ(cid:2)nðtÞ: |         |     |     |     |     |     |
| --- | ---------------------- | --- | --- | --------- | ---- | -------------------- | ------- | --- | --- | --- | --- | --- |
|     | w kj                   | j   | j   | y kj ðtÞ¼ |      | w kj                 | j j     |     |     |     |     |     |
|     | k2Sj                   |     |     | k2Sj      | k2Sj |                      |         |     |     |     |     |     |
|     |                        |     |     |           |      | "                    | #       |     |     |     |     |     |
|     | X                      |     |     | X         | X    | N ðtÞ(cid:2)         | n ð t Þ |     |     |     |     |     |
w ðtÞ>N ðtÞ(cid:2)n ðtÞ) y ðtÞ¼ j j w ðtÞ ¼N ðtÞ(cid:2)n ðtÞ: h
|     | kj   | j   | j   | kj   |      | P      | kj       | j   | j   |     |     |     |
| --- | ---- | --- | --- | ---- | ---- | ------ | -------- | --- | --- | --- | --- | --- |
|     |      |     |     |      |      | i2Sj w | ij ð t Þ |     |     |     |     |     |
|     | k2Sj |     |     | k2Sj | k2Sj |        |          |     |     |     |     |     |
Property1indicatesthatwhentheemptyspaceatanodeatagiventimestepcanaccommodateallofthepedestrians
sentfromadjacentupstreamnodesintheintervalbetweenthattimestepandthenexttimestep,thenumberofpedestrians
accommodatedbytheemptyspaceatthenodeatthattimestepisnotlessthanthenumberofpedestriansmovingintothe
nodefromupstreamnodesinthetimeinterval.Whentheseemptyspacescannotaccommodatethesepedestrians,thetwo
numbersofpedestriansareidentical.
|     |     |     | nðtÞPP |     |     |     |     |     |     | P   |     |     |
| --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Property 2. The relation i y ij ðtÞ holds; furthermore, when $ j2R, i s.t. w kj ðtÞ>NðtÞ(cid:2)nðtÞ, j j then
| nðtÞ>P |         |           |     | j2Ri |     |     |     |     |     |     | k2Sj |     |
| ------ | ------- | --------- | --- | ---- | --- | --- | --- | --- | --- | --- | ---- | --- |
| i      | y       | ðtÞholds. |     |      |     |     |     |     |     |     |      |     |
|        | k2Ri ik |           |     |      |     |     |     |     |     |     |      |     |
Proof.
|     | X ðtÞ6X |     | ðtÞ6X |                          |     | X   |                |     |     |     |     |     |
| --- | ------- | --- | ----- | ------------------------ | --- | --- | -------------- | --- | --- | --- | --- | --- |
|     | y       | w   | ij ½D | ij ðtÞnðtÞ(cid:3)¼nðtÞ i |     | i D | ij ðtÞ¼nðtÞ: i |     |     |     |     |     |
ij
|     | j2Ri | j2Ri | j2Ri |     |     | j2Ri |     |     |     |     |     |     |
| --- | ---- | ---- | ---- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
X
|     | w ðtÞ>NðtÞ(cid:2)nðtÞ)y |     |     | ðtÞ<w | ðtÞ: |     |     |     |     |     |     |     |
| --- | ----------------------- | --- | --- | ----- | ---- | --- | --- | --- | --- | --- | --- | --- |
|     | kj                      | j   | j   | ij    | ij   |     |     |     |     |     |     |     |
k2Sj
| Insimilarfashion,P |     |      | y ðtÞ<nðtÞ. | h   |     |     |     |     |     |     |     |     |
| ------------------ | --- | ---- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|                    |     | k2Ri | ik          | i   |     |     |     |     |     |     |     |     |
Property2meansthatthenumberofpedestriansatanodeatagiventimestepisnotlessthanthenumberofpedestrians
movingawayfromthenodetodownstreamnodesintheintervalbetweenthattimestepandthenexttimestep.Further-
more,whenthereisatleastonenodedownstreamofthenodewithemptyspaceatagiventimestepthatcannotaccom-
modateallofthepedestrianssentfromadjacentupstreamnodesinthetimeinterval,theformernumberisgreaterthanthe
latternumber.
|     | TheequationP |     |     |     | P   |     |     |     |     |     |     |     |
| --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Property3. nðtþ1Þ¼ nðtÞholds,whereC isthesetofallnodesintheevacuationnetwork.
|     |     |     | i2C i |     | i2C | i   |     |     |     |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proof. P nðtþ1Þ¼ P nðtÞþ P P y ðtÞ(cid:2) P P y ðtÞ¼ P nðtÞ. h
|     | i2C i |     | i2C i | i2C | k2Si ki | i2C | j2Ri ij | i2C i |     |     |     |     |
| --- | ----- | --- | ----- | --- | ------- | --- | ------- | ----- | --- | --- | --- | --- |
Property 3 shows that the number of pedestrians in the entire space is conservatively estimated in the propagation
process.
|     | WhenP |     |     |     |     |     |     | P ðtÞholds;whenP |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | --- | --- |
Property4. w ðtÞ6NðtÞ(cid:2)nðtÞ,thennðtþ1Þ6NðtÞ(cid:2) y w ðtÞ>NðtÞ(cid:2)nðtÞ,then
| nðtþ1Þ¼NðtÞ(cid:2)P |     | k2Sj | k j         | j   | j   | j   | j   | k2Rj jk |     |     | k2Sj kj j | j   |
| ------------------- | --- | ---- | ----------- | --- | --- | --- | --- | ------- | --- | --- | --------- | --- |
|                     |     |      | y ð tÞholds | .   |     |     |     |         |     |     |           |     |
| j                   | j   | k2Rj | jk          |     |     |     |     |         |     |     |           |     |
h
Proof. ThesetworesultsaredirectlydeducedfromEq.(7)andProperty1.
Property4indicatesthatwhentheemptyspaceatanodeatagiventimestepcanaccommodateallofthepedestrians
sentfromadjacentupstreamnodesintheintervalbetweenthattimestepandthenexttimestep,thenumberofpedestrians
atthenodeatthenexttimestepisnotmorethanthedifferencebetweenthemaximumnumberofpedestriansatthenodeat
theinitialtimestepandthenumberofpedestriansmovingawayfromthenodetodownstreamnodesinthetimeinterval.
Whentheseemptyspacescannotaccommodatethesepedestrians,thenumberofpedestriansisequaltothisdifference.
Property 5. The relation nðtþ1ÞPP y ðtÞ holds. Furthermore, when $ j2R, s.t. P w ðtÞ>NðtÞ(cid:2)nðtÞ, then
|          |                                                       |             | i   |     | k2Si ki |     |     |     | i   |     | k2Sj kj j | j   |
| -------- | ----------------------------------------------------- | ----------- | --- | --- | ------- | --- | --- | --- | --- | --- | --------- | --- |
| nðtþ1Þ>P |                                                       | y ðtÞholds. |     |     |         |     |     |     |     |     |           |     |
| i        | k2Si                                                  | ki          |     |     |         |     |     |     |     |     |           |     |
| Proof.   | TheseresultsaredirectlydeducedfromEq.(7)andProperty2. |             |     |     |         |     |     | h   |     |     |           |     |
Property5meansthatthenumberofpedestriansatanodeatagiventimestepisnotlessthanthenumberofpedestrians
movingtothenodefromupstreamnodesintheintervalbetweentheprevioustimestepandthattimestep.Furthermore,
whenthereisatleastonenodedownstreamofthenodewithemptyspaceatthattimestepthatcannotaccommodateallof
thepedestrianssentfromadjacentupstreamnodesinthetimeinterval,theformernumberisgreaterthanthelatternumber.

|     |     |     | R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506 |     |     |     |     |     | 505 |
| --- | --- | --- | -------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
Fig.16. Acorridordiscretizedinto4(cid:4)2+5(cid:4)3cells.Thedirectionofthearrowindicatesthemovementdirectionofpedestrians.Thethreenumbersin
eachpairofbracketsdenotethepotentialandmaximalcapacityofthecorrespondingcellandthenumberofpedestriansinthecellattimestept,
respectively.
WhennðtÞP0and"jeR,NðtÞPnðtÞ,thennðtþ1Þ6NðtÞholds.
| Property6. |     | i    | i j | j    | i                  | i   |           |             |     |
| ---------- | --- | ---- | --- | ---- | ------------------ | --- | --------- | ----------- | --- |
|            |     | jeR, |     | jeR, | ðtÞP0)NðtÞ(cid:2)P |     | ðtÞ6NðtÞ. | nðtþ1Þ6NðtÞ |     |
Proof. nðtÞP0 i and " i NðtÞPnðtÞ)" j j i y i y i By Property 4, i i
|     |     |     |     |     | ij  |     | j2Ri ij |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- |
holds. h
Property7. When"keS,n ðtÞP0and"jeR ,NðtÞPnðtÞ,thennðtþ1ÞP0holds.
|     |     | i k |     | k j | j   | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proof. "keS,n ðtÞP0and"jeR ,NðtÞPnðtÞ)"keS,y ðtÞP0.ByProperty5,nðtþ1ÞP0holds. h
|     | i k |     | k j | j   | i ki |     | i   |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
Properties6and7illustratethatifthenumberofpedestriansatanyonenodeatagiventimestepiswithinacertain
range,thenthe numberofpedestriansatany onenode in thesubsequenttime stepisguaranteedtoremainwithinthat
range.
Empiricalstudiesshowthataspedestriandensityincreases,pedestrianflowincreasesfromzerotoovercapacityandthen
returnstonearzero.Clearly,thismeansa‘‘K”flow–densityrelationshipexists(VirklerandElayadath,1994;Daamenand
Hoogendoorn,2007).Wenowverifywhetherthemodelisconsistentwitha‘‘K”flow–densityrelationship.Theflow–density
relationshipformulatedbythemodelforthecorridorshowninFig.16istheninvestigated.Inthecorridordiscretizedinto
4(cid:4)2+5(cid:4)3cells,pedestriansmovefromlefttoright.Letthesetofneighboringcellsupstreamoftheopeningodenotedby
azigzaglinebeUandthesetofdownstreamneighboringcellsbeX.Thepotentialandmaximumcapacityofthecellsinsets
UandXandthenumberofpedestriansinthesecellsattimesteptareshowninFig.16.Themaximumnumberofpedes-
triansmovingintoanyonecelljeXfromanothercellieU\S intheintervalDtbetweentimestepstandt+1isQ (t)=Q.
|     |     |     |     |     | j   |     |     |     | ij  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ThefollowingequationcanbededucedfromEqs.(3)and(4):
| w   | ðtÞ¼minfn=2;Qg | 8j2Xandi2U\S: |     |     |     |     |     |     | ð12Þ |
| --- | -------------- | ------------- | --- | --- | --- | --- | --- | --- | ---- |
| ij  |                |               |     | j   |     |     |     |     |      |
Thus,thenumberofpedestriansmovingintocelljeXfromcellieU\S intheintervalDtbetweentimestepstandt+1,
j
y (t),iswrittenas
ij
| y ðtÞ¼minfn=2;Q;ðN(cid:2)nÞ=2g |     |     | j2Xandi2U\S: |     |     |     |     |     | ð13Þ |
| ------------------------------ | --- | --- | ------------ | --- | --- | --- | --- | --- | ---- |
| ij                             |     |     |              |     | j   |     |     |     |      |
LettheratioofthetotalnumberofpedestriansintheregioncoveringallofthecellsinsetsUandXattimettothecapac-
ityoftheregionbeq,i.e.,q=n/N.LetthenumberofpedestrianspassingthroughtheopeningointheintervalDtbetween
timestepstandt+1beC(q).Clearly,wehave
| CðqÞ¼minf4Nq;8Q;4Nð1(cid:2)qÞg: |     |     |     |     |     |     |     |     | ð14Þ |
| ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
Themodelisthusconsistentwitha‘‘K”flow–densityrelationship.

506 R.-Y.Guoetal./TransportationResearchPartB45(2011)490–506
References
Asano,M.,Sumalee,A.,Kuwahara,M.,Tanaka,S.,2007.Dynamiccelltransmission-basedpedestrianmodelwithmultidirectionalflowsandstrategicroute
choices.TransportationResearchRecord2039,42–49.
Burstedde,C.,Klauck,K.,Schadschneider,A.,Zittartz,J.,2001.Simulationofpedestriandynamicsusingatwo-dimensionalcellularautomaton.PhysicaA:
StatisticalMechanicsanditsApplications295(3–4),507–525.
Cepolina,E.M.,2005.Amethodologyfordefiningbuildingevacuationroutes.CivilEngineeringandEnvironmentalSystems22(1),29–47.
Cepolina,E.M.,2009.Phasedevacuation:anoptimisationmodelwhichtakesintoaccountthecapacitydropphenomenoninpedestrianflows.FireSafety
Journal44(4),532–544.
Cervero,R.,Sarmiento,O.L.,Jacoby,E.,Gomez,L.F.,Neiman,A.,2009.Influencesofbuiltenvironmentsonwalkingandcycling:lessonsfromBogotá.
InternationalJournalofSustainableTransportation3(4),203–226.
Chen,P.H.,Feng,F.,2009.Afastflowcontrolalgorithmforreal-timeemergencyevacuationinlargeindoorareas.FireSafetyJournal44(5),732–740.
Couzin,I.D.,Krause,J.,James,R.,Ruxton,G.D.,Franks,N.R.,2002.Collectivememoryandspatialsortinginanimalgroups.JournalofTheoreticalBiology218
(1),1–11.
Couzin,I.D.,Krause,J.,Franks,N.R.,Levin,S.A.,2005.Effectiveleadershipanddecision-makinginanimalgroupsonthemove.Nature433(3),513–516.
Cucker,F.,Smale,S.,2007.Emergentbehaviorinflocks.IEEETransactionsonAutomaticControl52(5),852–862.
Daamen,W.,Hoogendoorn,S.P.,2007.Flow-densityrelationsforpedestriantraffic.In:TrafficandGranularFlow’05.Springer,Berlin,Heidelberg,pp.315–
322.
Daganzo,C.F.,1994.Thecelltransmissionmodel:asimpledynamicrepresentationofhighwaytraffic.TransportationResearchPartB28(4),269–287.
Daganzo,C.F.,1995.ThecelltransmissionmodelpartII:networktraffic.TransportationResearchPartB29(2),79–93.
Guo,R.Y.,Huang,H.J.,2010.Logit-basedexitchoicemodelofevacuationinroomswithinternalobstaclesandmultipleexits.ChinesePhysicsB19(3),
030501(7pages).
Guo,R.Y.,Wong,S.C.,Huang,H.J.,Zhang,P.,Lam,W.H.K.,2010.Amicroscopicpedestrian-simulationmodelanditsapplicationtointersectingflows.Physica
A:StatisticalMechanicsanditsApplications389(3),515–526.
Hartmann,D.,2010.Adaptivepedestriandynamicsbasedongeodesics.NewJournalofPhysics12(4),043032(13pages).
Helbing,D.,Molnár,P.,1995.Socialforcemodelforpedestriandynamics.PhysicalReviewE51(5),4282–4286.
Helbing,D.,Farkas,I.,Vicsek,T.,2000.Simulatingdynamicalfeaturesofescapepanic.Nature407(28),487–490.
Hill,M.R.,1982.Spatialstructureanddecision-makingofpedestrianrouteselectionthroughanurbanenvironment.Ph.D.Thesis,UniversityMicrofilms
International.
Hoogendoorn,S.P.,Bovy,P.H.L.,2004a.Pedestrianroute-choiceandactivityschedulingtheoryandmodels.TransportationResearchPartB38(2),169–190.
Hoogendoorn,S.P.,Bovy,P.H.L.,2004b.Dynamicuser-optimalassignmentincontinuoustimeandspace.TransportationResearchPartB38(7),571–592.
Huang,H.J.,Guo,R.Y.,2008.Staticfloorfieldandexitchoiceforpedestrianevacuationinroomswithinternalobstaclesandmultipleexits.PhysicalReviewE
78(2),021131(6pages).
Huang,H.J.,Lam,W.H.K.,2002.Modelingandsolvingthedynamicuserequilibriumrouteanddeparturetimechoiceprobleminnetworkwithqueues.
TransportationResearchPartB36(3),253–273.
Huang,L.,Wong,S.C.,Zhang,M.,Shu,C.W.,Lam,W.H.K.,2009.RevisitingHughes’dynamiccontinuummodelforpedestrianflowandthedevelopmentofan
efficientsolutionalgorithm.TransportationResearchPartB43(1),127–141.
Hughes,R.L.,2002.Acontinuumtheoryfortheflowofpedestrians.TransportationResearchPartB36(6),507–535.
Kirchner,A.,Schadschneider,A.,2002.Simulationofevacuationprocessesusingabionics-inspiredcellularautomatonmodelforpedestriandynamics.
PhysicaA:StatisticalMechanicsanditsApplications312(1–2),260–276.
Kretz,T.,2009.Pedestriantraffic:onthequickestpath.JournalofStatisticalMechanics:TheoryandExperiment,P03012(31pages).
Langston,P.A.,Masling,R.,Asmar,B.N.,2006.Crowddynamicsdiscreteelementmulti-circlemodel.SafetyScience44(5),395–417.
Lin,P.,Lo,S.M.,Huang,H.C.,Yuen,K.K.,2008.Ontheuseofmulti-stagetime-varyingquickesttimeapproachforoptimizationofevacuationplanning.Fire
SafetyJournal43(4),282–290.
Lo,H.K.,Szeto,W.Y.,2002.Acell-basedvariationalinequalityformulationofthedynamicuseroptimalproblem.TransportationResearchPartB36(5),421–
443.
Parrish,J.K.,Edelstein-Keshet,L.,1999.Complexity,pattern,andevolutionarytrade-offsinanimalaggregation.Science284(2),99–101.
Pursals,S.C.,Garzón,F.G.,2009.Optimalbuildingevacuationtimeconsideringevacuationroutes.EuropeanJournalofOperationalResearch192(2),692–
699.
Senevarante,P.N.,Morall,J.F.,1985.Analysisoffactorsaffectingthechoiceofrouteofpedestrians.TransportationPlanningandTechnology10(2),147–159.
Szeto,W.Y.,Lo,H.K.,2004.Acell-basedsimultaneousrouteanddeparturetimechoicemodelwithelasticdemand.TransportationResearchPartB38(7),
593–612.
Szeto,W.Y.,Lo,H.K.,2006.Dynamictrafficassignment:propertiesandextensions.Transportmetrica2(1),31–52.
Thompson,P.A.,Marchant,E.W.,1995.Computerandfluidmodellingofevacuation.SafetyScience18(4),277–289.
Virkler,M.R.,Elayadath,S.,1994.Pedestrianspeed–flow–densityrelationships.TransportationResearchRecord1438,51–58.
Walton, D., Sunseri, S., 2010. Factors influencing the decision to drive or walk short distances to public transport facilities. International Journal of
SustainableTransportation4(4),212–226.
Xia,Y.,Wong,S.C.,Zhang,M.,Shu,C.W.,Lam,W.H.K.,2008.AnefficientdiscontinuousGalerkinmethodontriangularmeshesforapedestrianflowmodel.
InternationalJournalforNumericalMethodsinEngineering76(3),337–350.
Xia,Y.,Wong,S.C.,Shu,C.W.,2009.Dynamiccontinuumpedestrianflowmodelwithmemoryeffect.PhysicalReviewE79(6),066113(8pages).
Yuan,J.P.,Fang,Z.,Wang,Y.C.,Lo,S.M.,Wang,P.,2009.Integratednetworkapproachofevacuationsimulationforlargecomplexbuildings.FireSafety
Journal44(2),266–275.