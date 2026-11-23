Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
Bayesian Behavioural Model Estimation for Live Crowd
Simulation
∗
FumiyasuMakinoshima TetsuroTakahashi YusukeOishi
FujitsuLimited FujitsuLimited KyushuUniversity
Kawasaki,Japan Kawasaki,Japan Fukuoka,Japan
f.makinoshima@fujitsu.com takahashi.tet@fujitsu.com oishi.yusuke.492@m.kyushu-u.ac.jp
ABSTRACT
The increasing availability of real-time crowd observation data
enablesthedevelopmentofagent-basedcrowdsimulationsthat
incorporatereal-timedatafeeds,i.e.livecrowdsimulations,which
achieveaccuratecrowdforecastingforreal-timeinterventionsfor
improvedandsafermobility. Variousapproachesforlivecrowd
simulationshaverecentlybeenproposed.However,existingmeth-
odscannotofferlongforecastingleadtimes,whicharecrucialfor
planningandimplementingtimelyinterventions.Toaddressthis
issue, we develop a Bayesian behavioural model estimation for
livecrowdsimulationsthatsequentiallyestimatestheunderlying
behaviouralmodelassumedbehindtheobservedcrowdflows.In Figure1:SchematicviewofBayesianbehaviouralmodeles-
realcrowds,althoughapparentbehaviourschangeovertime,an timationforcrowdflowforecasting.
invariablerulethatdeterminesbehaviouroftenexistsbehindthe
crowd.Thedevelopedmethodestimatestheunderlyinginvariable
behaviouralmodelandprovidesreliablelong-termcrowdflowfore- disasters.AlthoughItaewoncrowdcrushin2022isarecentexample
casting.Theexperimentalresultsshowthatthedevelopedmethod ofamajorcrowddisaster,anumberofcrowddisastershasbeen
canaccuratelyforecastlong-termcrowdflowsusingaggregateob- continuouslyreportedworldwidefordecades[11].Duetothetrend
servations,whereasthestate-of-the-artforecastingmethodfails ofrapidurbanisationandincreasingpopulationdensity,therehas
toprovidereliableforecastingwhentheapparentbehaviouralten- beenaconsiderableriseincrowddisasterrisks.Thishasfacilitated
dencychanges.Wealsodemonstratethatthedevelopedmethod the need for methodological development to establish effective
canprovideforecastingresultsthataresufficienttoconsiderinter- crowdmanagementstrategiesinurbanenvironments.
ventions,eveninthepresenceofadata-modelmismatch. Agent-basedcrowdsimulationisapowerfultoolforsimulat-
ingcrowdmovementsandhasbeenusedtostudyfundamental
KEYWORDS crowddynamicsanddesignenvironmentsforimprovedcrowdmo-
bility[18].However,conventionalagent-basedsimulationshave
Agent-basedcrowdsimulation;Dataassimilation;Livesimulation;
beenrarelycombinedwithreal-timeobservationdataandhave
Crowdflowforecasting
beenlimitedtowhat-ifanalyses.Sincerealcrowdsoftenexhibitsig-
ACMReferenceFormat: nificantlydifferentmovementscomparedtothepredefinedmodel
FumiyasuMakinoshima,TetsuroTakahashi,andYusukeOishi.2024.Bayesian inwhat-ifanalyses,theconventionalcrowdsimulationshavethe
BehaviouralModelEstimationforLiveCrowdSimulation.InProc.ofthe
difficultyinprovidingusefulinformationforongoingevents.Less
23rdInternationalConferenceonAutonomousAgentsandMultiagentSystems
accurateforecastingcanleadtoinappropriatedecision-makingor
(AAMAS2024),Auckland,NewZealand,May6–10,2024,IFAAMAS,8pages.
interventionsbypolicymakers,whichmayworsenthesituation.
Live simulation is the recently proposed concept that repre-
1 INTRODUCTION
sentslarge-scaleagent-basedsimulationscoupledwithreal-time
Rapidglobalurbanisationhasledtopopulationconcentrationin
data[35].Byintegratingreal-timedatafeeds,livesimulationspro-
recent years, with over half of the world’s population living in
vide short-term forecasting of an ongoing event, which is vital
urbanareas[2].Whenthecrowddensityexceedsacertainthreshold
informationforreal-timeinterventions.Inrecentyears,real-time
inthesebuiltenvironments,thecrowditselfmaycauseinjuries
crowdobservationdatahavebecomereadilyavailablefromvar-
orfatalitieswithoutanyexternalhazards[16],resultingincrowd
iousobservationchannels,suchascameras[33],GPS[3],Wi-Fi,
andBluetooth[32].Thenumberofobservationchannelsforcrowd
∗WorkperformedwhileemployedatFujitsuLimited.
monitoringhasincreased,particularlyinsmartcities[29].Thus,the
availabledataarebecomingrich.Livecrowdsimulationsbasedon
ThisworkislicensedunderaCreativeCommonsAttribution
International4.0License. suchrichcrowdobservationsareexpectedtobeeffectivetoolsfor
preventingfuturecrowddisastersandimprovingmobilityinurban
Proc.ofthe23rdInternationalConferenceonAutonomousAgentsandMultiagentSystems environments. However, despite such advanced concepts, there
(AAMAS2024),N.Alechina,V.Dignum,M.Dastani,J.S.Sichman(eds.),May6–10,2024,
isalackofeffectivemethodologicaldevelopmenttoachievethis.
Auckland,NewZealand.©2024InternationalFoundationforAutonomousAgentsand
MultiagentSystems(www.ifaamas.org). Specifically,livecrowdsimulationsthatcanforecastlarge-scale
1355

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
microscopiccrowdflowswithlongforecastingleadtimesremain 2.3 LiveSimulation
achallenge.Alongleadtimeisessentialforrealapplicationsin Althoughthisfieldremainslargelyunexplored,somestudieshave
ordertoconsiderandimplementappropriateinterventionsina attemptedtodevelopmethodsforlivecrowdsimulations,anda
timelymanner.Suchmethodologicaldevelopmentshelpnotonly majorityarebasedondataassimilationtechniquesthathavebeen
toachievebetterreal-timecrowdmanagement,butalsotobuilda activelydevelopedandusedinatmosphericscienceforweather
digitaltwinofcities[39],whereanaccuratecrowdsimulationis forecasting[21].Dataassimilationformacroscopiccrowdsormo-
vitalforevaluatingurbanplanningandpolicymaking. bilityflowshasbeenstudied[6,24,31,34],whereinthemicroscopic
Inthispaper,wedevelopaBayesianbehaviouralmodelestima- interactionsamongagentsweresimplifiedusingnetwork-based
tion(BBME)forlivecrowdsimulations,enablingaccuratecrowd models.Suchsimplifiedsimulationscaninvolvearelativelylarge
forecastingwithlongforecastingleadtimes.AsshowninFig.1, number of agents, but cannot consider two-dimensional micro-
byusingreal-timeaggregatecrowdobservations,thedeveloped scopiccrowdinteractions,whichisessentialforprovidinguseful
methodcansequentiallyestimatethebehaviouralmodelbehindthe informationforcrowdmanagement.Somestudieshaveattempted
observedcrowdflow,whichenableshighlyreliablelong-termcrowd toapplydataassimilationtechniquestotwo-dimensionalmicro-
forecasting.Throughnumericalexperiments,wedemonstratethat scopiccrowds[7,8,27,38].However,theirresultsshowedthat
thedevelopedmethodcanprovideaccuratecrowdforecastingwith crowdforecastingforlargemicroscopiccrowdsisdifficultdueto
alongleadtime,whichissufficienttoconsiderinterventionsto theincreasedcomplexityassociatedwithalargenumberofinter-
achieveimprovedmobility,whereasastate-of-the-artassimilation actingagents.Asaresult,thenumberofagentsconsideredinthese
methodfailstoprovidereliablelong-termcrowdforecasting. studieswaslimited(e.g.tensofagents),whichisinsufficientforreal-
Ourcontributions:(i)Presenttheconceptandimplementation worldproblems.Recently,sequentiallatentparameterestimation
ofaBayesianbehaviouralmodelestimationforlivecrowdsim- (SLPE),whichenablesdataassimilationforlargebutmicroscopic
ulations.(ii)Clarifythelimitationsofthestate-of-the-artcrowd crowdflows,wasproposed[26].Withthismethod,microscopic
forecasting method in a realistic experimental setting, wherein crowdflowforecastinginvolvingthousandsofagentshasbeen
people’sapparentbehaviouraltendencieschangeovertime.(iii) presented.However,theirresultsindicatedthatthemethodpro-
Verify the performance of the developed method to provide ac- videsreliableforecastingwhenthebehaviouraltendencyofthe
curatecrowdforecastingwithsufficientforecastingleadtimein observingcrowdisstationary,suggestingthattheforecastingqual-
variousexperimentalsettings,includingapracticalscenario,i.e.a itydecreaseswithalongleadtime,duringwhichtheobserved
data-modelmismatchscenario. behaviouraltendencyofrealcrowdsoftenchanges.Consequently,
microscopiclarge-crowdforecastingwithalongforecastinglead
2 RELATEDWORK timeforinterventionsremainschallenging.
2.1 CrowdSimulation
3 METHODS
Microscopicagent-basedmodelsthatcanconsiderindividual-level
3.1 CrowdSimulationModel
behaviourarebecomingcommoninsimulatingcrowdflows.To
date,varioussimulationmodelssuchastheforce-basedmodels[17], Weemployedasimplifiedforce-basedcrowdsimulationmodel[25]
cellular automata-based models [4], discrete choice-based mod- tosimulatecrowdmovement.Themovementsoftheagentsare
els[1]andvelocity-basedmodels[37]havebeenproposed.These describedaccordingtothesocialforcemodel[17]asfollows:
modelscansimulatebasicindividualinteractions(e.g.avoidance)
a
cr
n
o
d
w
t
d
h
s
e
im
re
u
s
l
u
a
l
t
t
i
i
o
n
n
g
sh
co
av
ll
e
ec
b
t
e
iv
e
e
na
c
c
ro
ti
w
ve
d
ly
m
u
o
se
v
d
em
in
en
va
t
r
[
io
9
u
].
s
A
ap
cc
p
o
li
r
c
d
a
i
t
n
io
g
n
ly
s
,
,
d
d
v
𝑡
𝑖 = 𝑣 𝑖 0e𝑖
𝜏
0
𝛼
−v𝑖 + (cid:213) F𝑖𝑗 , (1)
𝑖≠𝑗
suchasevacuationsafetyevaluation[41]andlayoutdesign[12].
wherev𝑖 isthecurrentvelocity,𝑣 𝑖 0e𝑖 0 isthedesiredvelocity,𝜏 𝛼
2.2 ModelCalibration is the constant relaxation time, and F𝑖𝑗 is the interaction force
Forrealisticsimulations,crowdsimulationmodelsandparameters betweentheagents.Inthissimplifiedmodel,theeffectofobstacles
canbecalibratedagainstreal-worldobservations.Byusingcrowd
ismodelledbyno-entryrules,referencing1×1𝑚2grids,rather
observationssuchasindividualtrajectoriesandaggregatedensities, thancalculatingtheforcefromobstacles.TheinteractionforceF𝑖𝑗
crowdsimulationmodelparameterscanbecalibratedtobetterfit iscalculatedasfollows[22]:
thetargetobservations[19,20,40].Inadditiontothesimulation
model parameters, behavioural models for realistic simulations F𝑖𝑗 =−∇ r𝑖𝑗 (𝑘𝜏−2𝑒−𝜏/𝜏 0), (2)
canbeestimatedbasedontheobservationsorquestionnairesur-
veys[10,15,30].Suchcalibratedcrowdsimulationscanperform where𝜏 istheprojectedtimetocollision,whichiscalculatedusing
wellforthetargetcrowd;however,theirapplicabilitytodifferent linearextrapolationbasedontherelativevelocityv𝑖𝑗 = v𝑖 −v𝑗
crowdflowsisunclearduetothevariationsinherentinhuman andtherelativedisplacementsr𝑖𝑗 =r𝑖 −r𝑗,and𝑘 and𝜏 0arethe
behaviour.Suchuncertaintyinhumanbehaviourindifferentcases constants.Weemployedthismodelbecauseitwasvalidatedagainst
hasconventionallylimitedtheuseofcrowdsimulations,mostlyto variousfundamentaldiagrams[25];however,othermodelssimu-
what-ifanalyses.However,thishasmotivatedthemethodological latingrealisticcrowdmovements,suchasvelocity-basedmodels,
developmentoflivecrowdsimulations. canbeusedasalternativestoestimatecrowdflows.
1356

Full Research Paper   AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
3.2 BehaviouralModelling Algorithm1BayesianBehaviouralModelEstimation
A n a g en t’ s b e h a v io u ri s m o de lle d a s a c h o i c e b e h a v io u r ba s e d o n (𝑙 ) 𝑁
|     |     |     |     |     |     |     |     | 1: Generatinginitialdistribution{x |     |     |     | } withinitialagentstates |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------------------------- | --- | --- | --- | ------------------------ | --- | --- |
ra nd o m u t il it y t h e o ry [ 36 ]. W e a ss u m e t h a t t h e u t il it y f un ct i o n o f 0 | 0 𝑙 =1
andbehaviouralmodelparameters𝜽.
individual𝑖foralternative𝑛hasthefollowingform:
for𝑘 =1,···,𝑇
|     |                |                |               |           |             |                        |                 | 2:  |                                    | do                  |           |         |       |         |
| --- | -------------- | -------------- | ------------- | --------- | ----------- | ---------------------- | --------------- | --- | ---------------------------------- | ------------------- | --------- | ------- | ----- | ------- |
|     |                | 𝑈 =𝑉           | 𝑖𝑛(X𝑖𝑛;𝜽)+𝜖   |           | ,           |                        | (3)             |     |                                    |                     |           | (𝑙 )    | 𝑁     | (𝑙 )    |
|     |                | 𝑖𝑛             |               |           | 𝑖𝑛          |                        |                 | 3:  | Obtainingpredictivedistribution:{x |                     |           |         | } byx | =       |
|     |                |                |               |           |             |                        |                 |     |                                    |                     |           | 𝑘 | 𝑘−1 | 𝑙 =1  | 𝑘 | 𝑘−1 |
| w h | e r e 𝑉 i s th | e n o n -s t o | c h a s t i c | c o m p o | n e n t o f | u t i l i t y ,w h i c | h i s f u n c - |     | ( 𝑙 )                              |                     |           |         |       |         |
|     | 𝑖 𝑛            |                |               |           |             |                        |                 |     | 𝑓( x                               | ,u 𝑘 ) f o r 𝑙 = 1, | · · · , 𝑁 |         |       |         |
|     |                |                |               |           |             |                        |                 |     | 𝑘 − 1 |𝑘 −                         | 1                   |           |         |       |         |
t i o n o f t h e e x p l a n a t o r y v a r i a b l e s X 𝑖𝑛 a n d t h e p a r a m e te r s 𝜽 t o b e (𝑙) (𝑙
𝜖 C a lc u l a ti n g w e i g h t s of p a r ti c les: 𝜆 = 𝑝(y𝑘|x ) ) for
e s t i m a t e d , a n d 𝑖 𝑛 i s a r a n d o m te r m re p r e s e n ti n g th e u n o b s e r v e d 4: 𝑘 𝑘 | 𝑘−1
| components.Ifweassumethat𝜖 |     |     |     | 𝑖𝑛 isindependentlyandidenti- |     |     |     |     | 𝑙 =1,···,𝑁 |     |     |     |     |     |
| -------------------------- | --- | --- | --- | ---------------------------- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- |
|                            |     |     |     |                              |     |     |     |     |            |     |     | (𝑙) | (𝑙) | (𝐿) |
callyGumbeldistributed,theprobabilitythatindividual𝑖chooses Normalisingtheweightsoftheparticles:𝛽 =𝜆 /(cid:205) 𝜆
|                                          |     |     |     |     |     |     |     | 5:  |               |     |     | 𝑘   | 𝑘   | 𝐿 𝑘 |
| ---------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- |
| alternative𝑛canbeexpressedasfollows[28]: |     |     |     |     |     |     |     |     | for𝑙 =1,···,𝑁 |     |     |     |     |     |
(𝑙 ) 𝑁
e xp (𝑉 𝑖𝑛 ) 6: R e s am p l i n g to o b ta in p a r t ic le s { x } , a pp ro x i m atingfil-
|     |     | 𝜋 = |           |     | ,   |     | (4) |     |     |     |     | 𝑘 | 𝑘 𝑙 = 1 |       |     |
| --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ----- | --- |
|     |     | 𝑖𝑛  | (cid:205) | ( 𝑉 | 𝑖𝑚) |     |     |     |     |     |     |             | ( 𝑙 ) |     |
𝑚∈ 𝑀 e xp te r in g d i s tr ib ut io n 𝑝 (x 𝑘 | y :𝑘 ) (cid:39) 1 / 𝑁 (cid:205) 𝛿 ( x 𝑘 − x )
|     |     |     |     |     |     |     |     |     |     |     | 1   | 𝑙   | 𝑘 | 𝑘 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
where𝑀denotesthechoiceset.Theestimationprocedureforthe
7: endfor
behaviouralmodelisdescribedinthefollowingsub-section.
3.3 BayesianBehaviouralModelEstimation
Basedoncrowdobservations,weaimtosequentiallyestimatea
behaviouralmodelthatenablesaccuratelong-termcrowdforecast-
ing.Forthispurpose,wemodelthetransitionofcrowdflowsand
observationsasanonlinear,non-Gaussianstate-spacemodel[26]:
|     |     | x𝑘  | =𝑓(x𝑘−1 | ,u𝑘), |     |     | (5) |     |     |     |     |     |     |     |
| --- | --- | --- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | =ℎ(x𝑘   | ,n𝑘), |     |     |     |     |     |     |     |     |     |     |
|     |     | y𝑘  |         |       |     |     | (6) |     |     |     |     |     |     |     |
wherex𝑘andy𝑘arethestatevectorandtheobservationattime𝑘,𝑓
istheagent-basedcrowdsimulation,ℎisthefunctiontotransform
| a state | x𝑘 to | be consistent | with | an observation, |     | and u𝑘 | and n𝑘 |     |     |     |     |     |     |     |
| ------- | ----- | ------------- | ---- | --------------- | --- | ------ | ------ | --- | --- | --- | --- | --- | --- | --- |
arethesystemandobservationnoise,respectively.Here,thestate
vectorincludesnotonlytheagentstatus,suchastheirpositionsand
| velocities,butalsotheparameters𝜽 |     |     |     |     | fortheirbehaviouralmodel. |     |     |     |     |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thestochasticfactorsinsimulationscanbeconsideredassystem Figure 2: Simulation setup for numerical experiments.
noise.Theobservationnoisewasnotconsideredinthisstudy. Agents enter environment based on given flow rate and
Wecanthensequentiallyestimatethecrowdstate,including chooseeitherExits1or2.Orangeandpurpleparticlesrep-
behaviouralmodelparameters,usingaparticlefilter[14,23]as resentagentswhochoseExits1and2,respectively.
weobtainthecrowdobservations(Algorithm1).Inthisstudy,the
weightsoftheparticleswerecalculatedbasedonthesumofthe
errorsbetweentheobservedandsimulatedpopulationmaps,i.e. enteredtheenvironmentfromtheentranceandexitedthroughei-
𝜆 (𝑙) ∝ exp(−(cid:205)|y𝑘 −ℎ(xˆ𝑘)|/𝜎2),whereweset𝜎 = therExits1or2.Theagententryflowratechangedfromoneto
| 𝑘   |     |     |     |     |     | 60.Residual |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
fivepeople/soverthesimulationtime,whichresultedinvarious
systematicresampling[5]wasemployedasresamplingalgorithm.
crowdingconditions.Similartoanexistingstudy[8],theflowrate
| Similartoroughening[14],Gaussiannoise𝜖 |     |     |     |     |     | 𝜃 ∼ N(0,0.05) | was |     |     |     |     |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
isassumedtobeknownintheexperimentbecausesuchobjective
| added | to the | parameters | 𝜽 at | each assimilation |     | step to | explore |     |     |     |     |     |     |     |
| ----- | ------ | ---------- | ---- | ----------------- | --- | ------- | ------- | --- | --- | --- | --- | --- | --- | --- |
the various possible crowd states and maintain the diversityof informationcanbeobtainedfromvariousobservations,suchas
theensembles.Thenumberofparticles𝑁 thosefromcamerasinstalledinconnectingaisles.
=500wasconsistently
Althoughtheflowrateisknown,itisstilldifficulttoaccurately
employedinthisstudy.Thisestimationprocedurewasrunevery500
forecastthecrowdbecausewemustpredictthedecision-makingof
simulationtimesteps,whichisequivalentto5𝑠inreal-time.After
thepeople,i.e.thetendencyoftheexitchoiceinthiscase,whichis
| successive | estimations, |     | forward | simulations |     | with the estimated |     |     |     |     |     |     |     |     |
| ---------- | ------------ | --- | ------- | ----------- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- |
crowdstateandbehaviouralmodelprovidecrowdflowforecasting. apsychologicalprocessandthuscannotbedirectlyobserved.In
thisenvironment,Exit1waslocatedclosertotheentrancethan
4 EXPERIMENTALSETUP Exit2,andpeopleusuallypreferredExit1.However,somepeople
maypreferExit2toExit1ifExit1becomesovercrowded.Such
4.1 SimulationEnvironment decision-makingcertainlyexistsinourdailylives,butitcannot
Weconductedvariousnumericalexperimentstoverifycrowdfore- bedirectlyobserved.Foraccurateforecasting,wemustinferthese
castingmethods.Figure2showsthesimulationenvironmentand internaldecision-makingrules.Weaimtoestimatethistendency
theexperimentalsetup.Theenvironmenthasa10-m-wideentrance ofsubjectivedecision-makingsolelyfromobjectivecrowdobserva-
andtwoexitsthathave1mbottleneckwidth.Atotalof5,500agents tions.Astheavailableobservations,onlycrowdpopulationmaps
1357

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
withtheresolutionof10×10𝑚2wereconsideredinthisstudy.To 5 RESULTS
verifytheforecastingleadtime,theavailableobservationperiod
5.1 IdenticalTwinScenario
wasconsistentlysetto𝑡 ≤ 500𝑠,whichisonlythefirstquarter
Theforecastingresultswiththegroundtruthdataintheidentical
ofthetotalsimulationtime.Thesimulatedenvironmentandbe-
twinscenarioisvisualisedinFig.3.Here,wealsoranSLPE[26]
havioursaresimplified;however,similarsituationscanoftenbe
withthesameobservationdataandassimilationwindowasthe
observedintherealworld,suchasattrainstations.
state-of-the-artmethodforadetailedcomparison.FortheSLPE,
4.2 ExperimentalScenario wefollowedtheimplementationintheoriginalstudy[26],which
consideredanestimationofthesingleexitpreferenceparameter
WeassumethefollowingutilityfunctionforExits1and2toexplain
𝜃.Withintheassimilationperiod(𝑡 ≤ 500𝑠),boththeSLPEand
crowdmovements:
BBMEsuccessfullyestimatedthecrowdflows.Evenwiththecoarse
𝑉 𝑖𝑛 =𝜃 𝑖𝑛,0 +𝜃 𝑖𝑛,1 𝑋 𝑖𝑛 , (7) observationhavingtheresolutionof10×10𝑚2,boththeSLPE
where𝜃 𝑖𝑛,0isthealternative-specificconstantonlyvalidforExit andBBMEreproducedthecrowdstate,whichwasequivalentto
1owingtonormalisation(𝜃 𝑖2,0 =0),and𝜃 𝑖𝑛,1isthecoefficientfor thegroundtruthdensitymap(Fig.3(b)).However,theSLPEfailed
theperceiveddensity𝑋 𝑖𝑛,whichiscalculatedinthecountingarea toprovideaccuratecrowdflowforecasting,showinglesscrowd
densityatExit1andlargelyoverestimatingthecrowdextentat
visualisedinFig.2.Becausetheestimationofalargenumberof
Exit2(Fig.3(d)).Incontrast,theBBMEprovidedreliablelong-term
heterogeneousparametersisintractable,weassumedhomogeneous
parametersintheestimation(𝜃 𝑖1,0 =𝜃 0and𝜃 𝑖𝑛,1 =𝜃 1).Toprevent crowdflowforecasting,whichwasequivalenttothegroundtruth
densitymap(Fig.3(e)).
biasedestimations,theinitialbehaviouralmodelparameterswere
drawnfromuniform distributions, i.e.𝜃 0 ∼ U(−5,5) and𝜃 1 ∼ Foraquantitativeevaluation,thetimeseriesofthenumberof
U(−5,0).Althoughasimplebehaviouralmodel,suchasalinear peopleneartheexits(peopleinsidethecountingareavisualisedin
Fig.2)arecomparedinFig.4.Inthisfigure,themeanvaluesand90%
utilityfunction,isoftenspecifiedindiscretechoicemodellingas
credibleinterval(CI)oftheforecastingarepresentedalongwith
employedinthisstudy,inprinciple,amorecomplexbehavioural
groundtruthobservations(every5s).Asseeninthesnapshots,the
modelcanbeemployedinthedevelopedframework.
qualityofforecastingwiththeSLPEstartedtodegradeassoonasthe
Toverifytheforecastingmethods,weconsideredthefollowing
assimilationprocedureended.Asaresult,congestionforecasting
scenarioswithdifferentdecision-makingrules:
withtheSLPEwaslargelydivergedastheforecastingleadtime
IdenticalTwinScenario.Toverifytheperformanceofthedevel-
increased.InforecastingwiththeSLPE,therelativeerrorsofthe
opedmethod,anidenticaltwinapproach[7,8,27,38]wascon-
peakpopulationinthesecondcrowdwavewere25.1%and51.9%
sideredasthefirstscenario,whereintheobservationdatawere
forExits1and2,respectively.WiththeBBME,weobtainedmore
generatedfromthesamesystemusedforestimation.Tosynthe-
reliable crowd forecasting, even for long lead times. Even after
sise observation data, we ran a single forward simulation with
theassimilationperiod(𝑡 >500𝑠),themethodprovidedaccurate
Gaussian-distributedindividualheterogeneitywitha10%standard
deviation,i.e.𝜃
0
∼N(4.5,0.45)and𝜃
1
∼N(−2.5,0.25).Sincethis estimatesofactualcrowdflowswithanarrowCI.Whileensuring
sufficientleadtimeforinterventions,thesecondcongestionpeak
simulationforgeneratingdataincludesheterogeneousparameters
attheexitswasaccuratelyforecastedwiththerelativeerrorsof
fordifferentindividualsandprobabilisticchoices,themodelused
1.3%and14.6%forExits1and2,respectively.Theseresultsverify
fortheestimation,whichassumeshomogeneousparameters,does
thattheBBMEcanprovidereliablelong-termcrowdforecasting,
notexactlymatchthesyntheticdata.Nevertheless,thesystemused
whichissufficientfortimelyinterventionstomanagecongestion.
intheestimationiscapableofrepresentingthebehaviouraltenden-
TounderstandhowBBMEachievedthesesuccessfullong-term
ciesoftheobserveddata.
Data-Model Mismatch Scenario. In real applications, we can-
crowdforecasts,thetimeseriesoftheestimatedparameters𝜃 0and
notdeterminethetrueformoftheutilityfunctiontorepresent
𝜃 1wereinvestigatedwiththesnapshotsofthegroundtruth(Fig.5).
Here,themeanvaluesofthebehaviouralmodelparametersand
observedbehaviouralpatterns.Asaresult,agapexistsbetween
their90%CIarevisualisedasestimates.Intheearlyphaseofthe
realbehavioursandthemodelusedforanestimation,i.e.data-
modelmismatch[13].Assumingsuchchallengingsituationsinreal
assimilationperiod(𝑡 ≤50𝑠),𝜃 0increasedconstantly,whereas𝜃
1
remainsstable.FromthecrowdflowconcentratedatExit1,the
applications,wesynthesisedanotherobservationdatasetusinga
BBMEestimatedthatExit1hasahigherutilitythanExit2.Since
differentdecision-makingsystem,whereinagentshavetheirown
toleranceparameter𝛾 𝑖,representingtheacceptabledegreeofcon- peoplerarelyheadtoExit2,evenwhenExit1iscrowded,theBBME
gestionatExit1.Ifthenumberofpeopleinthecountingareaat
estimatedahigher𝜃 1,indicatingalowerweightforcrowddensity
Exit1exceeds𝛾
𝑖
whenagent𝑖enterstheenvironment,theagent
(𝑡 ≤100𝑠).WhenExit1becameovercrowdedandthenumberof
choosesExit2.Here,𝛾 𝑖 isdrawnfromamixeddistributionoftwo peoplechoosingExit2increased,alower𝜃 1wasestimatedtorepro-
Gaussian,i.e.N(200,50) andN(350,50),resultinginacomplex ducethecrowdflowtowardsExit2.Insuccessiveperiods,although
therewereapparentbehaviouralchanges,additionalinformationto
multimodaldistributionthatisdifficulttobeestimated.Inthissce-
determinebehaviouralmodelwasnotincludedintheobservations.
nario,thechoiceofExit2iscausedonlybythecongestionatExit
Consequently,theestimatedbehaviouralparameterswerestable.
1,andthecongestionatExit2doesnotaffectthechoice,whereas
TheBBMEachievedsuccessfullong-termcrowdflowforecasting
themodelassumesthatthedensityattheexitsaffectstheutility
equallythrough𝜃 1;therefore,thereisacleardata-modelmismatch, byestimatingtheinvariablebehaviouralmodelbehindthecrowd
solelyfromcoarseobservations.
inadditiontothecomplexparameterdistribution.
1358

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
Figure3:Forecastingresults(𝑡 =100,500,1000,1500and1800𝑠)intheidenticaltwinscenario.(a)Groundtruth(simulationview).
(b)Groundtruth(density).(c)Observation(density).(d)ForecastingresultswithSLPE.(e)ForecastingresultswithBBME.
Figure4:Forecastedexitcongestionintheidenticaltwinsce- Figure5:Estimatedbehaviouralmodelparameters(redline)
nario.Colouredrangerepresents90%CIoftheforecasting. andthe90%CI(greyrange)intheidentialtwinscenario.
1359

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
Figure6:Forecastingresults(𝑡 =100,500,1000,1500and1800𝑠)inthedata-modelmismatchscenario.(a)Groundtruth(simula-
tionview).(b)Groundtruth(density).(c)Observation(density).(d)ForecastingresultswithBBME.
5.2 Data-ModelMismatchScenario itfailedtoprovideanaccurateforecastoftheexitcongestion,es-
Figure6showstheforecastingresultswithgroundtruthdatainthe
peciallyforExit1.Aftertheassimilationperiod(𝑡 >500𝑠),thegap
data-modelmismatchscenario.Asobservedintheidenticaltwin betweenthegroundtruthandforecastingforExit1becameappar-
scenario,theBBMEreproducedthedensitymapthatisequivalentto ent,andthesecondcongestionpeakatExit1wasunderestimated.
thegroundtruthfromcoarseobservationswithintheassimilation TheobservederrorsforExit1indicatealimitationofthedeveloped
period (𝑡 ≤ 500𝑠) in the data-model mismatch scenario. Even method.
inthepresenceofthedata-modelmismatch,theBBMEprovided Thisperformancedegradationcanbeexplainedbythemismatch
a good prediction of the timing of crowd flowmoving towards betweentheobservationdataandthemodelusedfortheestimation.
Exit 2 (𝑡 ∼ 1500𝑠) after the assimilation period. The resulting InthebehaviouralmodelassumedintheBBME,thecrowddensity
extent of the congestion of the second peak of the crowd flow atExits1and2affectstheutilityoftheexitswithsharedweight
forecastedbytheBBMEalsoagreedwellwiththegroundtruthdata 𝜃 1.Incontrast,thesynthesisedchoicebehaivourinthedata-model
(𝑡 =1800𝑠).Overall,theBBMEcouldprovidequalitativelysufficient mismatchscenarioiscontrolledsolelybythetoleranceparameter
information to consider timely interventions for managing the 𝛾 𝑖 forExit1,andthecongestionatExit2doesnotaffectthechoice
forecastedcongestion. behaviour.Thus,toreproducetheobservedbehaviouralpatterns
Figure7showstheforecastedexitcongestioninthedata-model (bothcongestionatexitsandcrowdflowtowardsExit2)withthe
mismatchscenario.Similartotheresultsintheidenticaltwinsce-
assumedbehaviouralmodel,therelativeexit-specificconstant𝜃
0
nario,theBBMEfollowedtheobservationsandsuccessfullyrepro- hadtobeloweredtodecreasetheutilityforExit1.Toverifythis
ducedthetimeseriesofcongestionduringtheassimilationperiods explanation,behaviouralmodelparametersestimatedinthedata-
(𝑡 ≤ 500𝑠). However, some discrepancies between the ground modelmismatchscenariowereinvestigated,asshowninFig.8.As
truthandforecastingwereobservedinsuccessiveperiodsinthe discussed,although𝜃 0 wasstableintheidenticaltwinscenario
data-modelmismatchscenario.AlthoughtheBBMEprovidedgood (Fig.5),𝜃 0inthedata-modelmismatchscenariodecreasedinthe
estimatesofthecongestionatExit2fortheentiresimulationtime, latter phase of the assimilation period (𝑡 = 350 to 500𝑠) when
Exits1and2werecrowded.Thisestimatedlower𝜃 0 ledtothe
1360

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
comparison.Evenwithcoarseobservations,bothmethodscould
reproducefinedensitymaps,whichagreedsuccessfullywiththe
groundtruthdata.Inthesuccessiveperiodwithoutobservations,
whiletheSLPEfailedtoprovidereliablelong-termcrowdforecast-
ing,theBBMEofferedgoodestimatesofthefuturecrowdstate,
whichwassufficienttoplaneffectivetimelyinterventionsforbetter
crowdmanagement.
ThebehaviouralmodelassumedintheBBMEisthekeyforreli-
ablelong-termcrowdforecasting.Intheidenticaltwinscenario,the
SLPEestimatedtheexitpreferenceparametertoreproducetheap-
parentdistributedcrowdflowtowardsExits1and2.Consequently,
theforwardsimulationwiththeestimatedparameterresultsinthe
misestimationofcrowdflowstowardsExit2,evenwhenExit1
isnotcrowded.Theresultsdemonstratethatforecastingwiththe
SLPEiseffectivewhentheapparentbehaviouraltendencydoes
notchange,althoughsuchaconditionwouldrarelybeobservedin
realapplications.Incontrast,theBBMEestimatedtheinvariable
underlyingbehaviouralmodelandsuccessfullyprovidedreliable
long-term forecasting. The combined use of the discrete choice
modelandagent-basedcrowdsimulationhasbeenactivelystudied
Figure7:Forecastedexitcongestioninthedata-modelmis- inexistingstudies[10,15,30].However,inpreviousstudies,the
match scenario. Coloured range represents 90% CI of the individualbehaviouraldataforthemodelestimationwereobtained
forecasting. byidentifyingandtrackingindividuals,andtheestimationofthe
modelwasconductedofflineusingtheindividualobservationdata.
Incontrasttotheseapproaches,theBBMEeffectivelyestimates
thebehaviouralmodelinanonlinefashionusingprivacy-aware
coarseobservationsthatdonotlocateindividualsingrids.This
characteristicsupportstheapplicabilityoftheBBMEinreal-world
applications.
AnadditionaladvantageoftheBBMEistheflexibilityinthe
designoftheutilityfunction,whichisassumedintheestimation.A
linearutilityfunctionisoftenassumedindiscretechoicemodelling
fortheconvenienceofparameterestimation.Althoughthisstudy
similarlyemployedasimpleformoftheutilityfunctionbecause
theprimarypurposeofthisstudywastoverifythemethods,the
BBMEcanconsideramorecomplexformoftheutilityfunctionin
principle.Inaddition,becausetheBBMEdoesnotrequireindividual
Figure8:Estimatedbehaviouralmodelparameters(redline) observation, it can incorporate various forms of observation to
andthe90%CI(greyrange)inthedata-modelmismatchsce- estimatetheutilityfunction.Forexample,thenumberofpeople
nario. passingacertainaislemightbeconsideredasanobservationfor
estimatingroutechoicemodelstoreproduceandforecastcrowd
flows.FutureworkshouldinvestigatetheapplicabilityoftheBBME
observedunderestimationofthetimeseriesofcongestionatExit1, todifferentdataormodelsettings.
asshowninFig.7.Thedata-modelmismatchcauseddegradation Apersistingchallengeinreal-worldapplicationsisthespecifi-
oftheforecastingperformance;however,thesecondpeakofthe cationofthedecision-makingmodelassumedfortheestimation.
congestionwasforecastedwithreasonableerrors,i.e.therelative Whilethepotentialfactorsaffectingdecision-makingareclearin
errorsof13.2%and6.2%forExits1and2,respectively,whichis someconditions,suchasexitorroutechoiceproblems,thesefactors
stillsufficientforplanningeffectiveinterventions(e.g.guidance) arenotusuallyobviousinsomereal-worldapplications.Theex-
tomitigateexitcongestions. perimentalresultsshowedacceptableforecastingperformancefor
interventions,eveninthedata-modelmismatchscenario.However,
6 DISCUSSION
theresultsalsosuggestthattheforecastingperformancewould
WedevelopedtheBayesianbehaviouralmodelestimationforlive bedegradediftheassumedbehaviouralmodelwasseverelybi-
crowdsimulation,whichenableslongforecastingleadtimesfor asedormis-specified.Sincereliableparameterestimationwould
largecrowdflows.Wefurtherverifiedthemethodinbothiden- bedifficultinthedevelopedframeworkbasedonaparticlefilter
ticaltwinanddata-modelmismatchscenarios.Asastate-of-the- whenthenumberofparameterstobeestimatedbecomeslarge,it
artmethodforlargecrowdforecasting,theperformanceofthe isimportanttoconsidereffectiveexplanatoryvariablesaffecting
SLPE[26]wasalsoverifiedusingthesamenumericalsettingsfor decision-makingfrommanypotentialvariables.Thedevelopment
1361

Full Research Paper AAMAS 2024, May 6–10, 2024, Auckland, New Zealand
ofaless-biaseddata-drivendesignforthedecision-makingmodel, Waldau,PeterGattermann,HermannKnoflacher,andMichaelSchreckenberg
whichbroadenstheapplicabilityoftheforecastingmethod,isan (Eds.).SpringerBerlinHeidelberg,Berlin,Heidelberg,253–265.
[20] AndersJohansson,DirkHelbing,andPradyumnK.Shukla.2007.Specificationof
interestingchallengeforfuturestudies.
theSocialForcePedestrianModelbyEvolutionaryAdjustmenttoVideoTracking
Data.AdvancesinComplexSystems10,supp02(2007),271–288.
ACKNOWLEDGMENTS [21] EugeniaKalnay.2002.AtmosphericModeling,DataAssimilationandPredictability.
CambridgeUniversityPress.
ThecomputationalresourcesoftheAIBridgingCloudInfrastruc- [22] IoannisKaramouzas,BrianSkinner,andStephenJ.Guy.2014.UniversalPower
ture(ABCI)providedbytheNationalInstituteofAdvancedIndus- LawGoverningPedestrianInteractions.Phys.Rev.Lett.113(Dec2014),238701.
Issue23.
trialScienceandTechnology(AIST)wasused. [23] GenshiroKitagawa.1996.MonteCarloFilterandSmootherforNon-Gaussian
NonlinearStateSpaceModels.JournalofComputationalandGraphicalStatistics
REFERENCES 5,1(1996),1–25.
[24] JordanLueck,JasonH.Rife,SamarthSwarup,andNasimUddin.2019.Whogoes
[1] GianlucaAntonini,MichelBierlaire,andMatsWeber.2006.Discretechoicemod- there?Usinganagent-basedsimulationfortrackingpopulationmovement.In
elsofpedestrianwalkingbehavior.TransportationResearchPartB:Methodological 2019WinterSimulationConference(WSC).227–238.
40,8(2006),667–687. [25] FumiyasuMakinoshima,FumihikoImamura,andYoshiAbe.2018.Enhancing
[2] WorldBank.2022.Urbanpopulation(%oftotalpopulation).(2022). Availableat atsunamievacuationsimulationforamulti-scenarioanalysisusingparallel
https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS. computing.SimulationModellingPracticeandTheory83(2018),36–50.
[3] UlfBlanke,GerhardTröster,TobiasFranke,andPaulLukowicz.2014.Capturing [26] FumiyasuMakinoshimaandYusukeOishi.2022. Crowdflowforecastingvia
crowddynamicsatlargescaleeventsusingparticipatoryGPS-localization.In agent-basedsimulationswithsequentiallatentparameterestimationfromaggre-
2014IEEENinthInternationalConferenceonIntelligentSensors,SensorNetworks gateobservation.ScientificReports12,1(July2022),11168.
andInformationProcessing(ISSNIP).1–7. [27] NicolasMalleson,KevinMinors,Le-MinhKieu,JonathanA.Ward,AndrewWest,
[4] VictorJ.BlueandJeffreyL.Adler.1998.EmergentFundamentalPedestrianFlows andAlisonHeppenstall.2020.SimulatingCrowdsinRealTimewithAgent-Based
fromCellularAutomataMicrosimulation.TransportationResearchRecord1644,1 ModellingandaParticleFilter.JournalofArtificialSocietiesandSocialSimulation
(1998),29–36. 23,3(2020),3.
[5] MiodragBolic,PetarMDjuric,andSangjinHong.2003. Newresamplingal- [28] DanielMcFadden.1973.Conditionallogitanalysisofqualitativechoicebehavior.
gorithmsforparticlefilters.In2003IEEEInternationalConferenceonAcoustics, InEconomictheoryandmathematicaleconomics,PaulZarembka(Ed.).Academic
Speech,andSignalProcessing,2003.Proceedings.(ICASSP’03).,Vol.2.II–589. Press,NewYork,Chapter4,105–142.
[6] MingfeiCai,YanboPang,TakehiroKashiyama,andYoshihideSekimoto.2021. [29] AttilaM.NagyandVilmosSimon.2018.Surveyontrafficpredictioninsmart
SimulatingHumanMobilitywithAgent-BasedModelingandParticleFilterFol- cities.PervasiveandMobileComputing50(2018),148–163.
lowingMobileSpatialStatistics.InProceedingsofthe29thInternationalConference [30] RyoNishida,MasakiOnishi,andKoichiHashimoto.2023. CrowdSimulation
onAdvancesinGeographicInformationSystems(Beijing,China)(SIGSPATIAL’21). IncorporatingaRouteChoiceModelandSimilarityEvaluationUsingRealLarge-
AssociationforComputingMachinery,NewYork,NY,USA,411–414. ScaleData.InProceedingsofthe2023InternationalConferenceonAutonomous
[7] RobertClay,Le-MinhKieu,JonathanA.Ward,AlisonHeppenstall,andNick AgentsandMultiagentSystems(London,UnitedKingdom)(AAMAS’23).Interna-
Malleson.2020.TowardsReal-TimeCrowdSimulationUnderUncertaintyUsing tionalFoundationforAutonomousAgentsandMultiagentSystems,Richland,
anAgent-BasedModelandanUnscentedKalmanFilter.InAdvancesinPractical SC,2751–2753.
ApplicationsofAgents,Multi-AgentSystems,andTrustworthiness.ThePAAMSCol- [31] JasonH.Rife,SamarthSwarup,andNasimUddin.2019. ABehavior-Based
lection,YvesDemazeau,TomHolvoet,JuanM.Corchado,andStefaniaCostantini PopulationTrackerCanParseAggregateMeasurementstoDifferentiateAgents.
(Eds.).SpringerInternationalPublishing,Cham,68–79. In2019IEEEInternationalSymposiumonTechnologiesforHomelandSecurity(HST).
[8] RobertClay,JonathanA.Ward,PatriciaTernes,Le-MinhKieu,andNickMalle- 1–5.
son.2021. Real-timeagent-basedcrowdsimulationwiththeReversibleJump [32] LorenzSchauer,MartinWerner,andPhilippMarcus.2014.EstimatingCrowd
UnscentedKalmanFilter.SimulationModellingPracticeandTheory113(2021), DensitiesandPedestrianFlowsUsingWi-FiandBluetooth.InProceedingsof
102386. the11thInternationalConferenceonMobileandUbiquitousSystems:Computing,
[9] DorineC.Duives,WinnieDaamen,andSergeP.Hoogendoorn.2013.State-of-the- NetworkingandServices(London,UnitedKingdom)(MOBIQUITOUS’14).ICST
artcrowdmotionsimulationmodels.TransportationResearchPartC:Emerging (InstituteforComputerSciences,Social-InformaticsandTelecommunications
Technologies37(2013),193–209. Engineering),Brussels,BEL,171–177.
[10] DorineC.DuivesandHaniS.Mahmassani.2012.ExitChoiceDecisionsduring [33] JulioCezarSilveiraJacquesJunior,SoraiaRauppMusse,andClaudioRositoJung.
PedestrianEvacuationsofBuildings. TransportationResearchRecord2316,1 2010.CrowdAnalysisUsingComputerVisionTechniques.IEEESignalProcessing
(2012),84–94. Magazine27,5(2010),66–77.
[11] ClaudioFeliciani,AlessandroCorbetta,MiladHaghani,andKatsuhiroNishinari. [34] AkihitoSudo,TakehiroKashiyama,TakahiroYabe,HiroshiKanasugi,XuanSong,
2023.Trendsincrowdaccidentsbasedonananalysisofpressreports.Safety TomoyukiHiguchi,Shin’yaNakano,MasayaSaito,andYoshihideSekimoto.
Science164(2023),106174. 2016. ParticleFilterforReal-TimeHumanMobilityPredictionFollowingUn-
[12] TianFeng,Lap-FaiYu,Sai-KitYeung,KangKangYin,andKunZhou.2016.Crowd- precedentedDisaster.InProceedingsofthe24thACMSIGSPATIALInternational
DrivenMid-ScaleLayoutDesign.ACMTrans.Graph.35,4,Article132(jul2016), ConferenceonAdvancesinGeographicInformationSystems(Burlingame,Cali-
14pages. fornia)(SIGSPATIAL’16).AssociationforComputingMachinery,NewYork,NY,
[13] ThomasGaskin,GrigoriosA.Pavliotis,andMarkGirolami.2023.Neuralparam- USA,Article5,10pages.
etercalibrationforlarge-scalemultiagentmodels.ProceedingsoftheNational [35] SamarthSwarupandHenningS.Mortveit.2020.LiveSimulations.InProceedings
AcademyofSciences120,7(2023),e2216415120. ofthe19thInternationalConferenceonAutonomousAgentsandMultiAgentSystems
[14] NeilJGordon,DavidJSalmond,andAdrianFMSmith.1993.Novelapproachto (Auckland,NewZealand)(AAMAS’20).InternationalFoundationforAutonomous
nonlinear/non-GaussianBayesianstateestimation.InIEEproceedingsF(radar AgentsandMultiagentSystems,Richland,SC,1721–1725.
andsignalprocessing),Vol.140.IET,107–113. [36] LouisLThurstone.1927.Alawofcomparativejudgment.Psychol.Rev.34,4(July
[15] MiladHaghaniandMajidSarvi.2019.Laboratoryexperimentationandsimulation 1927),273–286.
ofdiscretedirectionchoices:Investigatinghypotheticalbias,decision-ruleeffect [37] JurvandenBerg,MingLin,andDineshManocha.2008.ReciprocalVelocityOb-
andexternalvaliditybasedonaggregatepredictionmeasures.Transportation staclesforreal-timemulti-agentnavigation.In2008IEEEInternationalConference
ResearchPartA:PolicyandPractice130(2019),134–157. onRoboticsandAutomation.1928–1935.
[16] DirkHelbing,LubosBuzna,AndersJohansson,andTorstenWerner.2005.Self- [38] MinghaoWangandXiaolinHu.2015.Dataassimilationinagentbasedsimulation
OrganizedPedestrianCrowdDynamics:Experiments,Simulations,andDesign ofsmartenvironmentsusingparticlefilters.SimulationModellingPracticeand
Solutions.TransportationScience39,1(2005),1–24. Theory56(2015),36–54.
[17] DirkHelbingandPéterMolnár.1995.Socialforcemodelforpedestriandynamics. [39] GaryWhite,AnnaZink,LaraCodeca,andSiobhanClarke.2021.Adigitaltwin
Phys.Rev.E51(May1995),4282–4286.Issue5. smartcityforcitizenfeedback.Cities110(2021),103064.
[18] DirkHelbing,PéterMolnár,IllésJFarkas,andKaiBolay.2001.Self-Organizing [40] DavidWolinski,StephenJ.Guy,Anne-HélèneOlivier,MingLin,DineshManocha,
PedestrianMovement.EnvironmentandPlanningB:PlanningandDesign28,3 andJulienPettré.2014. Parameterestimationandcomparativeevaluationof
(2001),361–383. crowdsimulations.ComputerGraphicsForum33,2(2014),303–312.
[19] SergeP.Hoogendoorn,Winnie.Daamen,andRamonLandman.2007.Microscopic [41] XiaopingZheng,TingkuanZhong,andMengtingLiu.2009. Modelingcrowd
calibrationandvalidationofpedestrianmodels—Cross-comparisonofmodels evacuationofabuildingbasedonsevenmethodologicalapproaches.Building
usingexperimentaldata.InPedestrianandEvacuationDynamics2005,Nathalie andEnvironment44,3(2009),437–445.
1362