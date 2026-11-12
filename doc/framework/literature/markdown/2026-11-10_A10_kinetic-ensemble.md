DATA-DRIVEN CROWD DYNAMICS USING KINETIC THEORY AND
ENSEMBLE-BASED DATA ASSIMILATION
APREPRINT
Santiago Rosa
FacultaddeMatemática,Astronomía,FísicayComputación,UniversidadNacionaldeCórdoba
InstitutodeFísicaEnriqueGaviola,CONICET
santiago.rosa@mi.unc.edu.ar
Manuel Pulido
FacultaddeCienciasExactas,NaturalesyAgrimensura,UniversidadNacionaldelNordeste
InstitutodeModeladoeInnovaciónTecnológica,CONICET
Orlando Billoni
FacultaddeMatemática,Astronomía,FísicayComputación,UniversidadNacionaldeCórdoba
InstitutodeFísicaEnriqueGaviola,CONICET
JuanMartín Guerrieri
FacultaddeCienciasExactas,NaturalesyAgrimensura,UniversidadNacionaldelNordeste
InstitutodeModeladoeInnovaciónTecnológica,CONICET
JuanPablo Agnelli
FacultaddeMatemática,Astronomía,FísicayComputación,UniversidadNacionaldeCórdoba
CentrodeInvestigaciónyEstudiosdeMatemática,CONICET
May29,2026
ABSTRACT
Understandingpedestriandynamicsiscriticalformitigatingcrowd-relatedrisksandimprovingpublic
safety. Inthiswork,weproposeadata-drivenmesoscopicmodelingframeworkthatcombinesthe
kinetictheoryofactiveparticleswithdataassimilationtechniques. Theframeworkusesanensemble
Kalmanfiltertosequentiallyestimatethetime-dependentspatialdistributionofpedestriansandmodel
parametersbyfusingobservationswiththemesoscopicforwardmodelstate. Throughaseriesoftwin
experiments,weshowthatthepanicfactor—akeybehavioralparameter—isidentifiablewithinthis
framework. Wealsoevaluatetherobustnessoftheapproachbyassimilatingsyntheticobservations
generatedbyanagent-basedmodel(ABM).Thissetupintroducesstructuralmodelerrorbecause
theABMisgovernedbymicroscopicrulesthatdifferfundamentallyfromthemesoscopickinetic
equations. Despite this discrepancy, the ensemble Kalman filter, through the observation-based
innovationterm,successfullydrivesthekineticmodeltotracktheobservedpedestriandensitywhile
simultaneouslyrecoveringthepanicfactor.Inthisframework,observationsactasaphysicalconstraint
ontheevolutionofthekineticmodel. Crowd-dynamicsmodels,includingABMsandkineticmodels,
oftenrelyonphenomenologicaltermstodescribesocialinteractions,withparametersthatarehighly
uncertain. Ourfindingsindicatethatinsuchsystems,free-runningsimulationsinevitablymaydiverge
from the true state, whereas an online data-driven approach effectively constrains the system’s
trajectorytoitsunderlyingdynamicalmanifold.
Keywords Dataassimilation Kinetictheory
·
6202
yaM
82
]hp-cos.scisyhp[
1v86992.5062:viXra

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
1 Introduction
Inrecentyears,themodelingofcrowddynamicshasemergedasanessentialtoolforurbanplanningandpublicsafety
[1,2]. Itisusedtoquantifythecomplexemergentbehaviorsthatarisewhenindividualdecision-makinginteracts
withspatialandsocialconstraints,especiallyduringhigh-stresssituationssuchasfiresoraccidents. Duringpanic
events,socialinteractionsbetweenindividualsarealteredandcanberepresentedasafunctionofpsychologicalstress
orfear,leadingtocompetitivebehaviorthatproducesabruptslowdownsorflowjamming[3,4]. Modelscanpredict
theformationofdangerouscrowdingatexitpoints,allowingengineerstodesignstructuralinterventionsthatfacilitate
moreefficientevacuationduringdisasters[5].
Pedestriandynamicscanbemodeledfromamicroscopictoamacroscopicscaleperspective[6]. Agent-BasedModels
(ABMs)simulatecrowdsassystemsofautonomousagentswithdistinctcharacteristicsandbehavioralrules,suchasthe
socialforcemodel[7]orcellularautomata[8]. Incontrast,macroscopichydrodynamicmodelstreatacrowdasafluid,
definingstatevariablessuchasdensityandvelocityfieldswhosetheevolutionisgovernedbythecontinuityequation
[6]. Thesemodelsareparticularlyeffectiveatidentifyingshockwaves[9],whicharelocalizedsurgesindensitythat
propagatethroughacrowdandareobservedduringdisasters.
Inaddition, mesoscopicmodelscanberegardedasintermediatebetweenthemicroscopicandmacroscopicscales.
Inparticular,thekinetictheoryforactiveparticles(KTAP)[10]providesamathematicalframeworkfordescribing
theevolutionofcomplexsystemsofinteractingindividuals, andhasbeensuccessfullyappliedtocrowddynamics
[11,12,13,14]. AkeyfeaturedistinguishingKTAPfromclassicalkinetictheoriesforinertmatteristhattheinteracting
entities,referredtoasactiveparticles,possessaninternalmicro-statethatevolvesovertime. Thisevolutionisgoverned
bystochastic, game-theoreticinteractionrulesdesignedtocapturebehavioraltraits, ratherthanpurelymechanical
interactions. Suchaformulationenablesthemodelingofcomplexphenomenatypicaloflivingsystems,including
socialcontagion(e.g.,thespreadoffearorstress[15,16]). Consequently,KTAPprovidesapowerfulframeworkfor
theanalysisofhigh-densityevacuationscenarios,wherehumanbehaviorandirrationalresponsesmayplayacrucial
role[13].
Tobridgethegapbetweentheoreticalsimulationsandreal-worldobservations,recentstudieshaveincreasinglyadopted
data-drivenapproachestomodelpedestriandynamics. Pouwetal. [17]utilizedamodelbasedonLangevindynamics
tosimulatepedestrianmovementsacrossvariousscenarios,calibratingitwithempiricaldataviastatisticalfieldtheories
toparameterizeinteractionpotentials. Morerecently, Kimetal. (2025)[18]consideredakineticmodelofcrowd
evacuationproposedinAgnellietal. (2014)[13],andformulatedaninverseproblemtoestimateapanicparameter
thatplaysakeyroleinthemodel. Thisapproachcanbeviewedasaconstrainedoptimizationproblem,inwhichthe
kineticmodelactsasaconstraint,andtheobjectivefunctionalmeasuresthemismatchbetweentheobservedandthe
model-predicteddensities.
Ensemble-baseddataassimilation(DA)offersastatisticalframeworkforsynchronizingsimulationswithsequential
observations,enablingcontinuousstateupdateswhileaccountingforuncertainty[19]. Inparticular,theEnsemble
KalmanFilter(EnKF)[20]enablesparameterestimationviastateaugmentation[21]. Bytreatinguncertainmodel
parametersaspartoftheevolvingstatevector,thesystemcandynamicallyself-calibratetheparametersconsideringtheir
covarianceswiththestateevolution. WhilepriorworkhasappliedDAtoABMsofpedestriandynamics[22,23,24],
theapplicationofthedataassimilationframeworktomesoscopickineticmodelsremainslargelyunderexplored.
Thisworkproposesadata-driventechniquebasedontheLocalizedEnsembleTransformKalmanFilter(LETKF[25]),
whichcombinespedestriantrajectoryobservationssuchasthoseobtainedfromvideosurveillance,withthemesoscopic
modelofAgnellietal. (2014)[13],tojointlyestimatethecrowddensityfieldandthemodel’spanicfactor. Similarto
Kimetal. (2025)[18],weestimateakeybehavioralparameterforamesoscopickineticmodel. However,ourapproach
differsinseveralaspects. First,sinceweemployensemble-baseddataassimilationwithanaugmentedstate,thisenables
thesimultaneousreal-timeestimationofthesystemstateandthemodelparameters. Second,theensembleformulation
explicitlyaccountsforuncertaintiesintheobservations,modelpredictionsandparameters. Inaddition,ourmethod
doesnotrequireaknownreferencesolution,remainingeffectiveinthepresenceofnoisyobservationaldata. Moreover,
itcanoperatesuccessfullywithasurrogatedmodelunderthepresenceofstructuralmodelerrors[26],whilethesystem
stateiscontinuouslysynchronizedwiththeobservedpedestriandynamics. Thismakestheframeworkparticularlywell
suitedforrealisticscenarios,wheredataareinherentlynoisyandtheunderlyingpedestriandynamicsareonlypartially
capturedbythemodel.
Theoutlineofthisworkisasfollows. Sec.2describesthekineticmodelandintroducesthedataassimilationframework.
Sec. 3 details the numerical solver and the experimental setup, including a twin experiment and an experiment in
whichsyntheticobservationsaregeneratedfromanABMsimulation. Sec.4presentsanddiscussestheresultsofboth
experiments. Finally,inSec.5wedrawtheconclusions.
2

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
2 Methods
2.1 Aspatialkineticmodelofcrowdevacuation
Thisworkfocusesondata-drivenconstraintsappliedtoaKTAPframeworkthatmodelscrowdevacuationdynamics.
We adopt the model introduced by Agnelli et al. (2014) [13], which describes the evacuation of a crowd from a
boundeddomainwithspecifiedexits. Withinthismodel,pedestriansaretreatedasactiveparticleswhosemicro-states
aredefinedbytheirpositionandvelocitydirection. Theglobalstateofthesystemischaracterizedbyadistribution
functionoverthesemicro-states. Furthermore,themodelaccountsforvelocitytransitions—affectingbothspeedand
direction—governedbyaspecificdecision-makingstrategy.
FollowingAgnellietal. (2014)[13], weconsiderpedestrianmotionwithinaboundedspatialdomain, denotedby
Ω R2. Theboundaryofthisdomain,∂Ω,ispartitionedintoaprescribedexitregionE ∂Ωandtheremaining
⊂ ⊂
portion,whichconstitutesthewall,W ∂Ω,asillustratedinFig.1.
⊂
Eachpedestrianisconsideredanactiveparticle,havinganintrinsicmicroscopicstate. Consistentwiththeframework
established in Agnelli et al. (2014) [13], the model incorporates hybrid continuous-discrete features. Specifically,
thepositionvectorr = (r ,r )istreatedasacontinuousvariabledefinedinΩ. Thevelocityisexpressedinpolar
x y
coordinatesasv = v (cosθ,sinθ). Thevelocitymagnitude, v, ismodeledasacontinuous, deterministicvariable
whoseevolutionisgovernedbymacroscopicinfluencesderivedfromtheoverallsystemdynamics. Conversely,the
directionθismodeledasadiscretevariablethatcanassumevalueswithinadefinedfiniteset
(cid:26) (cid:27)
h 1
I = θ = − 2π : h=1,...,N , (1)
θ h θ
N
θ
whereN denotesitscardinality.
θ
Theoverallstateofthepedestriansischaracterizedbythedistributionfunctionf (t,r)=f(t,r,θ ). Undersuitable
h h
integrabilityconditions,f (t,r)drrepresentsthenumberofindividualswho,attimetandpossessingvelocity direction
h
θ ,arelocatedwithintheinfinitesimalrectangle[r ,r +dr ] [r ,r +dr ]. Fromthisdistributionfunction,various
h x x x y y y
×
macroscopicquantitiesofinterestcanbederived. Forinstance,thelocalpedestriandensityatpositionrisobtainedby
(cid:88)
Nθ
ρ(t,r)= f (t,r), (2)
h
h=1
whilethetotalpopulationwithintheentiredomainisgivenby
(cid:90)
N(t)= ρ(t,r)dr. (3)
Ω
Allphysicalvariablesarenon-dimensionalizedbyscalingthemwithsuitablecharacteristicscales. Inparticular,letL
denotethedomaindiameter,V themaximumpedestrianspeedunderoptimalconditions,T =L/V thereference
M M
time,andρ themaximumadmissibledensity. Thecorrespondingdimensionlessvariablesaredefinedasˆr=r/L,
M
tˆ=t/T,vˆ=v/V ,andfˆ=f/ρ ,althoughthehatsareomittedhereafterforsimplicity. Underthisnormalization,
M M
thelocaldensitydefinedinEq.(2)isboundedby1,representingthemaximalattainabledensity.
The proposed framework accounts for both pedestrian–environment and pedestrian–pedestrian interactions. The
underlyingmathematicalstructureisderivedfromamassbalanceofparticleswithinanelementaryvolumeofthephase
space. Byconsideringthenetfluxintothisvolume,arisingfrombothtransportphenomenaandinteractiondynamics,
weobtainthefollowingsystemofpartialdifferentialequations
∂ f (t,r)+div (v [ρ](t,r)f (t,r))= [f](t,r), (4)
t h r h h h
J
forh=1,...,N ,withv [ρ]=v[ρ](cosθ ,sinθ ). Here,thesquarebracketsdenotefunctionaldependenceonthe
θ h h h
localdensityρoronitsspatialgradient. Theleft-handsidedescribesthetransportofpedestrians,whilethesourceterm
[f]quantifiesthenetchangeinthedistributionofpedestriansmovingindirectionθ duetobehavioralinteractions.
h h
J
The model proposes that pedestrians adjust their speed based on local congestion levels; specifically, the velocity
magnitudevisafunctionofthelocaldensityρ. Consequently,higherdensitiesreducewalkingspeeds,whilelower
densitiesallowforfasterpedestrianmovement. Inparticular,pedestriansmoveatamaximalspeedwithinlow-density
regimes(free-flowconditions)uptoacriticaldensitythresholdρ . Forρ>ρ ,thespeeddecreasesprogressivelyto
c c
zero,whichismodeledthroughapolynomialdependenceonρ;seeSec.2.3ofAgnellietal. (2014)[13].
Regardingvelocitydirections,pedestrianmovementismodeledasanon-deterministicdecision-makingprocess. Rather
thanfollowingrigidrules,pedestriansupdatetheirwalkingdirectionsbyparticipatinginastochasticgamewherethe
3

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
|     |     |           | ¯r ⃗τ(¯r,θ ) |     |     |     |
| --- | --- | --------- | ------------ | --- | --- | --- |
|     |     |           | W ℓ          |     |     |     |
|     | d W | (¯r,θ ℓ ) |              |     |     |     |
θ ℓ
¯r
E
⃗ν(r)
d E (r)
r
Ω
| ∂Ω  |     |     |     |     | W   |     |
| --- | --- | --- | --- | --- | --- | --- |
Figure1: GeometryoftheboundeddomainΩwithboundary∂Ω = W E. Forapedestrianlocatedatr,d (r)
|     |     |     | ∪   |     |     | E   |
| --- | --- | --- | --- | --- | --- | --- |
denotestheshortestdistancetotheexit,and⃗ν(r)istheunitvectorpointingtowardit. Apedestrianat¯rmovingin
directionθ isexpectedtocollidewiththewallat¯r ;itthenselectsthetangentialdirection,⃗τ(¯r,θ ),to∂Ωat¯r that
| ℓ   |     | W   |     |     | ℓ   | W   |
| --- | --- | --- | --- | --- | --- | --- |
leadstowardtheexit.
payoffreflectstheirabilitytobalancetwocompetingbehavioraltendencies: onerelatedtotheenvironmentandthe
othertosocialinteractions. Accordingly,theinteractionsourceterminEq.(4)canbedecomposedas
|     |     | =    | G+ P, |     |     |     |
| --- | --- | ---- | ----- | --- | --- | --- |
|     |     | h Jh | Jh    |     |     |     |
J
where Gdenotesthecontributionarisingfrompurelypedestrian–environment(geometric)interactions,while P
| Jh  |     |     |     |     |     | Jh  |
| --- | --- | --- | --- | --- | --- | --- |
representsthecontributionduetopedestrian–pedestrianinteractions.
2.1.1 Dynamicsinducedbypedestrian–environmentinteractions
Inanevacuationprocess,thegeometryofthedomainplaysacrucialroleindeterminingthetrajectoriesadoptedby
pedestrians. Theinteractionbetweenpedestriansandtheenvironmentismodeledasthecombinedeffectofattraction
towardtheexitandrepulsionfromwallsandotherphysicalboundaries.
Pedestriansaimtoreachthedesignatedexitbyfollowingtheshortestpossiblepath. Forapedestrianlocatedatr,the
distancetotheexitisdefinedas
|     |     | d (r)= min | r r∗ , |     |     | (5) |
| --- | --- | ---------- | ------ | --- | --- | --- |
E
|     |     | r∗∈E∥ | − ∥ |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- |
where denotestheEuclideannorminR2. Thecorrespondingunitdirectionvectorfromrtotheexitisdenotedby
⃗ν(r)(seeFig.1). ∥·∥
Ifapedestrianatposition¯rmovesinadirectionθ ℓ thatdoesnotleadtowardtheexit,acollisionwithawallmayoccur
atthepoint¯r (¯r,θ ),locatedatadistanced (¯r,θ ); seeFig.1. Topreventthis,thepedestrianadjuststheirpath
| W ℓ |     | W ℓ |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
alongtheunittangentvector⃗τ(¯r,θ )to∂Ωat¯r whichischosentoleadthemtowardtheexit.
|     | ℓ   | W   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
Takingintoaccountthatenvironmentaleffectscombineattractiontowardtheexitwiththeavoidanceofwalls,and
thatthesetendenciesbecomestrongeraspedestriansapproachtheexitandtheboundary,respectively,wedefinea
geometricallypreferredvectoras
|     | (r,θ        | (r)]⃗ν(r)+[1 | (r,θ )]⃗τ(r,θ |      |     | (6) |
| --- | ----------- | ------------ | ------------- | ---- | --- | --- |
|     | ω⃗ G ℓ )=[1 | d E          | d W ℓ         | ℓ ). |     |     |
|     |             | −            | −             |      |     |     |
4

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
Thedirectionθ ofthisvectorrepresentsthegeometricallypreferreddirection.
G
However,directionupdatesarerestrictedtoadjacentdirectionswithinthediscretesetI . Moreprecisely,apedestrian
θ
movingindirectionθ mayonlytransitiontoθ ,θ ,orθ ,withprobabilitiesthatfavorthedirectionclosestto
| ℓ   |     | ℓ−1 | ℓ ℓ+1 |     |     |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- |
. Thesetransitionprobabilitiesareencodedbythetableofgames ,where (h)denotesthe
| θ G |     |     |     |     | = ℓ (h) ℓ,h=1,...,Nθ |     | ℓ   |     |
| --- | --- | --- | --- | --- | -------------------- | --- | --- | --- |
|     |     |     |     | G   | {G }                 |     | G   |     |
probabilitythatapedestrianmovingindirectionθ ℓ switchestodirectionθ h duetoenvironmentaleffects.
The source term accounting for purely pedestrian–environment interactions is formulated based on the transition
| probabilitiesfromthecurrentdirectionθ |     | toθ as |             |     |     |          |     |     |
| ------------------------------------- | --- | ------ | ----------- | --- | --- | -------- | --- | --- |
|                                       |     | ℓ h    |             |     |     |          |     |     |
|                                       |     |        | (cid:32) Nθ |     |     | (cid:33) |     |     |
(cid:88)
|     | G[f](t,r)=µ[ρ] |     |        | (t,r) | (t,r) |     |     | (7) |
| --- | -------------- | --- | ------ | ----- | ----- | --- | --- | --- |
|     | Jh             |     | ℓ (h)f | ℓ     | f h   | ,   |     |     |
|     |                |     | G      |       | −     |     |     |     |
ℓ=1
whereµrepresentstheinteractionfrequencybetweenpedestriansandthedomainboundaries.Thisfrequencyisassumed
todecreasewiththelocaldensity,aslowerdensitiesallowpedestrianstomoreeasilyperceivethepresenceofwallsand
| exits. Thus,wemodelthisbehaviorbysettingµ[ρ]=1 |     |     | ρ.  |     |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
−
2.1.2 Dynamicsinducedbypedestrian–pedestrianinteractions
Beyond the influence of the physical geometry, the decision-making process of a pedestrian is also affected by
interactions with other pedestrians. These social interactions reflect two main behavioral tendencies: congestion
avoidanceandalignmentwiththelocalflow.
Ontheonehand,pedestriansopttomovetowardlesscongestedareasinordertofacilitatetheirmotion. Thisbehavior
ismodeledbytheunitvector⃗γ(θ ,ρ),whichidentifiesthedirectionthatminimizesthedirectionalderivativeofthe
ℓ
densityρatthepedestrian’scurrentpositionr. Conversely,pedestriansmaybaseitsmovementonsocialalignment. In
particular,wheninteractingwithanotherindividualmovingindirectionθ ,apedestrianmayadoptthatdirection. This
m
| effectisrepresentedbytheunitvector⃗σ |     | m =(cosθ | m ,sinθ m ). |     |     |     |     |     |
| ------------------------------------ | --- | -------- | ------------ | --- | --- | --- | --- | --- |
Combiningthesetwotendencies,pedestrian-pedestrianinteractionsarerepresentedbythevector
|     |     | ω⃗ (θ ,θ | ,ρ)=ε⃗σ +(1 | ε)⃗γ(θ | ,ρ), |     |     | (8) |
| --- | --- | -------- | ----------- | ------ | ---- | --- | --- | --- |
|     |     | P ℓ m    | m           |        | ℓ    |     |     |     |
−
whosedirectionθ definestheinteraction-basedpreferreddirection. Theparameterε [0,1]balancestherelative
P
| importanceofalignmentanddispersion. |     |     |     |     |     | ∈   |     |     |
| ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Asinthecaseofpedestrian-environmentinteractions,directionupdatesaremodeledasprobabilistictransitionsrestricted
to adjacent states. These transitions are described by the game table = (h) , where (h)
|     |     |     |     |     | P {P ℓm | } ℓ,m,h=1,...,Nθ |     | P ℓm |
| --- | --- | --- | --- | --- | ------- | ---------------- | --- | ---- |
denotestheprobabilitythatapedestrianinitiallymovingindirectionθ switchestodirectionθ afterinteractingwith
|     |     |     |     |     | ℓ   | h   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
anotherpedestrianmovingindirectionθ . Thetransitionprobabilitiesfavordirectionsclosertoθ ,givenbyEq.(8).
|     |     | m   |     |     |     |     | P   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thesourcetermaccountingforpedestrian-pedestrianinteractionsisgivenby
(cid:32)
Nθ
|     | P[f](t,r)=η[ρ] |     | (cid:88) |         |              |     |     |     |
| --- | -------------- | --- | -------- | ------- | ------------ | --- | --- | --- |
|     |                |     |          | (h)[ρ]f | (t,r)f (t,r) |     |     |     |
|     | Jh             |     | P ℓm     |         | ℓ m          |     |     |     |
|     |                |     | ℓ,m=1    |         |              |     |     | (9) |
(cid:33)
f (t,r)ρ(t,r)
h
−
whereη denotestheinteractionrate,i.e.,thefrequencyofbinaryencountersperunittime. Thisrateisassumedto
increasewiththelocaldensity,reflectingthefactthatinteractionsbecomemorefrequentincrowdedareas;hence,we
takeη[ρ]=ρ.
Theparameterε [0,1]inEq.(8)controlstherelativeimportanceofthetwocompetingeffects,reinforcing
Remark1
∈
oneortheotherdependingonthescenariounderconsideration. Avalueofε=0correspondstopurelydensity-driven
behavior, in which only the tendency to move toward less congested areas is taken into account, whereas ε = 1
correspondstopurelyalignment-drivenbehavior,inwhichonlythetendencytofollowthestreamisconsidered. As
notedbyAgnellietal. (2014)[13],thisparametercanbeinterpretedasameasureofthepaniclevel. Itplaysacrucial
roleinthenumericalexperiments. Hereinafter,εisreferredtoasthepanicparameter.
2.2 Ensemble-baseddataassimilation
Themainaimofdataassimilationistoestimatethestatevectorx RNx attimet ofaphysicalsystem,usingan
|     |     |     |     | k   |     | k   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
approximatenumericalmodel andgivenpartialandnoisyobservat ∈ ionsy RNy. Sinceobservationsareavailable
k
|     | M   |     |     |     | ∈   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
5

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
atdiscretetimest ,weusethesubscriptktodenotetime-discretevariables. Wealsointroduceanobservationoperator
k
,whichmapsthestatespaceintotheobservationspace. Neitherthenumericalmodelnortheobservationoperatoris
H
perfect: theformerinvolvessimplificationsandnumericalapproximationsoftheunderlyingphysicalsystem,whilethe
latterintroducesinherentuncertaintiesinthemeasurementprocess. Accordingly,bothareassumedtobeaffectedby
additiveerrors,leadingtothefollowinghiddenMarkovmodel
|     |     |     |     |     |     | x = | (x )+η | ,   |     |     |     | (10) |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | ---- |
|     |     |     |     |     |     | k+1 | k      | k   |     |     |     |      |
M
|        |     |     |     |     |     | y = | (x )+κ                                          | ,   |     |     |     | (11) |
| ------ | --- | --- | --- | --- | --- | --- | ----------------------------------------------- | --- | --- | --- | --- | ---- |
|        |     |     |     |     |     | k   | H k                                             | k   |     |     |     |      |
| whereη |     |     |     |     |     |     | (0,Q)(anormaldistributionwithmean0andcovariance |     |     |     |     |      |
k ,themodelerror,isassumedtobearealizationof
N
| matrixQ),andκ |     |     | k ,theobservationerror,isassumedtobearealizationof |     |     |     |     |     | (0,R). |     |     |     |
| ------------- | --- | --- | -------------------------------------------------- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
N
Inensemble-baseddataassimilation[19],oneassumesthatthepriorinformationofthesystemstateisgivenbyan
xf,(j),
ensemble of numerical model predictions where the superscript ‘f’ denotes the forecast and j the ensemble
k
member index. The solution for the estimation problem is the posterior probability density given the sequence of
(cid:110) (cid:111)Ne
observations,p(x y , ...,y ),whichisapproximatedviaaMonteCarloapproachbyanensemble xa,(j) ofN
|     |     |     | k k 0 |     |     |     |     |     |     |     | k   | e   |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | |     |     |     |     |     |     |     |     | j=1 |     |
possiblestates,wherethesuperscript‘a’denotestheanalysisorestimate.
Inthiswork,weusetheLocalEnsembleTransformKalmanFilter(LETKF)[25].Incontrasttostandardensemble-based
dataassimilation[20],whichrequiresinvertinganN N forecasterrorcovariancematrix,theLETKFperformsthe
|     |     |     |     |     |     | x × | x   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
analysisintheensemblesubspace. Inthatsubspace,thecovariancematricesareordersofmagnitudesmaller,with
sizeN N ,whereN N N . However,becauseN N ,thesamplecovariancematrixisrank-deficient,
|                                                                                                        | e   | e                                                        | e y | x   |     |     | e   | x   |     |     |     |     |
| ------------------------------------------------------------------------------------------------------ | --- | -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| introducingspuriouslong-rangecorrelationsduetosamplingerrorsandleadingtoanunderestimationoftheanalysis | ×   |                                                          | ≪   | ≤   |     |     | ≪   |     |     |     |     |     |
| covariance.                                                                                            |     | TheLETKFaddressesthisissuethroughdomainlocalization[25]. |     |     |     |     |     |     |     |     |     |     |
Ateachtimet ,weperformadataassimilationstepateverygridpointr ,usingonlynearbyobservations. Lety
|     |     | k   |     |     |     |     |     |     | i   |     |     | k   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
denotethefullobservationvectorattimet ,correspondingtoobservationlocationsr ,ℓ = 1,...,N . Weassume
|     |     |     |     |     | k   |     |     |     |     | ℓ   | y   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observationsinallgridpoints,sothegridsizeisN andisdefinedforboththestatevectorandtheobsevationalfields.
y
| Foreachgridpointr  |     |                               | ,wedefinealocalizedobservationvectory |     |     |         |          |                       |     |                            |     |     |
| ------------------ | --- | ----------------------------- | ------------------------------------- | --- | --- | ------- | -------- | --------------------- | --- | -------------------------- | --- | --- |
|                    |     |                               | i                                     |     |     |         |          | i,k ,whosecomponentsy |     | iℓ,k correspondonlytothose |     |     |
| observationpointsr |     |                               | ℓ locatedwithinadistanceR             |     |     | L fromr | i ,i.e., |                       |     |                            |     |     |
|                    |     |                               |                                       |     |     | r       | r <R     | ,                     |     |                            |     |     |
|                    |     |                               |                                       |     |     | i       | ℓ        | L                     |     |                            |     |     |
|                    |     |                               |                                       |     |     | ∥ −     | ∥        |                       |     |                            |     |     |
| whereR             |     | denotesthelocalizationradius. |                                       |     |     |         |          |                       |     |                            |     |     |
L
Fromnowoninthissubsection,wedropthetimeindexktoavoidclutteringtheequations,thoughallvariablesremain
implicitlytime-dependent.
Foreachgridpointr i ,wealsodefinealocalizedstatevector x i ,whichrepresentstherestrictionofthefullmodel
state to a local domain around r . Each ensemble member is associated with a localized forecast state xf,(j), for
|     |          |     |     | i   |     |     |     |     |     |     |     | i   |
| --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| j   | =1,...,N | e . |     |     |     |     |     |     |     |     |     |     |
IntheLETKF,weworkwiththeforecastensembleanomalies(orperturbations)inthestatespace,definedasthematrix
Xf whosej-thcolumnis
i
xf,(j)
x¯f
|     |     |     |     |     |     | Xf,(j) = | i   | − i, |     |     |     | (12) |
| --- | --- | --- | --- | --- | --- | -------- | --- | ---- | --- | --- | --- | ---- |
i
|     |     |     |     |     |     |     | √N e | 1   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
−
wherex¯f istheensemblemeanofthelocalizedforecaststatesgivenby
i
1 (cid:88) Ne
|     |     |     |     |     |     | x¯f | xf,(j) |     |     |     |     |      |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | ---- |
|     |     |     |     |     |     | =   |        | .   |     |     |     | (13) |
|     |     |     |     |     |     | i   | N      | i   |     |     |     |      |
e j=1
| Foreachgridpointr |     |     |                                             |     |     |     |     |     | ,whichmapsalocalizedstatevectorx |     |     |      |
| ----------------- | --- | --- | ------------------------------------------- | --- | --- | --- | --- | --- | -------------------------------- | --- | --- | ---- |
|                   |     |     | i ,weintroducealocalizedobservationoperator |     |     |     |     |     | i                                |     |     | i to |
H
thecorrespondinglocalizedobservationspace,makingitdirectlycomparablewiththelocalizedobservationvectory i
| definedabove. |     | Foreachensemblememberwedefine |     |     |        |          |          |            |     |     |     |      |
| ------------- | --- | ----------------------------- | --- | --- | ------ | -------- | -------- | ---------- | --- | --- | --- | ---- |
|               |     |                               |     |     |        | (cid:16) | (cid:17) |            |     |     |     |      |
|               |     |                               |     |     | yf,(j) | xf,(j)   |          |            |     |     |     |      |
|               |     |                               |     |     |        | =        | ,        | j =1,...,N | ,   |     |     | (14) |
|               |     |                               |     |     | i      | H i i    |          |            | e   |     |     |      |
whichrepresentstheprojectionofthelocalizedforecaststateontothelocalizedobservationspace. Thecorresponding
forecastanomalymatrixY andmeanforecastvectory¯finobservationspacearedefinedanalogouslytotheirstate-space
|     |     |     | i   |     |     | i   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
counterpartsin(12)and(13),respectively.
6

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
WeseekananalysisupdatesimilartotheoriginalKalmanfilter[27],butperformedintheensemblespace.
Theanalysisupdatefortheensemblemeanintheensemblespaceisgivenby
x¯a =x¯f +Xfwa, (15)
|     |     |     | i i i | i   |     |     |
| --- | --- | --- | ----- | --- | --- | --- |
wheretheweightvectorwaiscomputedas
i
|     |     | wa =T−1Y | ⊤R−1(cid:0) yf | y¯f(cid:1) |     |      |
| --- | --- | -------- | -------------- | ---------- | --- | ---- |
|     |     |          | i              | ,          |     | (16) |
|     |     | i        | i i            | i− i       |     |      |
and
|     |     | (cid:16) |          | (cid:17)−1/2 |     |      |
| --- | --- | -------- | -------- | ------------ | --- | ---- |
|     |     | T I      | +Y ⊤R−1Y |              |     | (17) |
|     |     | i = Ne   | i i      | i ,          |     |      |
is the ensemble transform matrix with I being the identity matrix of dimension N N and R the localized
|                              |     | Ne  |     |     | e e | i   |
| ---------------------------- | --- | --- | --- | --- | --- | --- |
| observationcovariancematrix. |     |     |     |     | ×   |     |
Finally,thefullanalysisensembleisconstructedbyaddingtheupdatedanomaliestotheupdatedmean
|     |     | xa,(j) =x¯a+ | (cid:112) 1XfT(j) |     |     |      |
| --- | --- | ------------ | ----------------- | --- | --- | ---- |
|     |     |              | N                 | ,   |     | (18) |
|     |     | i            | i e −             | i i |     |      |
whereT(j)representsthej-thcolumnoftheensembletransformmatrix.
i
Whiletheanalysisisperformedlocallyateachgridpointi,onlytheupdatedstateatthatspecificlocationisretained
fromeachlocalanalysis–thecorrectionstothesurroundinggridpointsarediscarded. Thisprocedureisthenrepeated
independentlyforeverygridpointinthespatialdomainsothattheglobalanalysisstateisassembledbycollectingthe
localanalysisateachgridpoint. Theresultingmeanglobalanalysis,x¯a,providesourbestpointestimateofthesystem
state.
AdetailedderivationoftheLETKFmethodfromfirstprinciplesmaybefoundinHuntetal. (2007)[25].
2.3 State-parameterestimation
Thestatevectorx containsalltheinformationaboutthesystemattimet . Inthecontextofthespatialkineticmodel
|     | k   |     |     | k   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
forcrowdevacuation,thediscretemodelstate,whichwedenoteasf k ,consistsofthedistributionfunctionsf h (t k ,r l )
forh=1,...,N andl=1,...,N . Withintheensemble-baseddataassimilationframework,weadoptanaugmented
|     | θ   | y   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
stateapproach,inwhichthemodelparametersψareestimatedjointlywiththemodelstatevariables. Tothisend,we
| definetheaugmentedstatevectorasx |     | =[f ,ψ ]. |     |     |     |     |
| -------------------------------- | --- | --------- | --- | --- | --- | --- |
|                                  |     | k k k     |     |     |     |     |
Throughthisaugmentationapproach,themodelparametersareestimatedsimultaneouslywiththestatevariablesvia
theLETKF.Inthisframework, theparametersψ actanalogouslytounobservedstatevariables: althoughtheyare
notdirectlyobserved,theyarecorrectedthroughthecross-correlationsbetweentheobservedstatevariablesandthe
parametersencodedintheaugmentedforecastcovariancematrix. Thisjointestimationstrategyindataassimilationis
extensivelydiscussedbyRuizetal. (2013)[21]. Thesuccessofthisapproachdependsonanaccuratecharacterization
oftheaugmentedforecastcovarianceoftheensemblecalculatedinEq.(18).
Inthiswork,theparametervectorψreducestoasinglescalarparameterε,representingtheglobalpanicfactor,although
themethodologynaturallyuseslocalparametersanditisreadilyextendedtouseanynumberofparameterssubjectto
itsidentifiability.
TheLETKFframeworkassumesthatallstatevariablesarelocal. However,theparameterεisdefinedglobally,which
requires special treatment in order to be incorporated into the framework. To address this, we introduce a local
representationbydefiningaparameterε l ateachgridpointr l . Theselocalparametersarethenupdatedthroughthe
Thefinalglobalparameterestimate,εa,isdefinedasthespatialaverageofthe
filtercorrectionsateachvalidgridpoint.
| localestimates,εa | (cid:80)Ny εa/N | .   |     |     |     |     |
| ----------------- | --------------- | --- | --- | --- | --- | --- |
|                   | = l=1 l         | y   |     |     |     |     |
εa
The local parameters are updated only at grid points where the local density observation exceeds a prescribed
l
threshold(sethereto0.05). Gridpointsthatdonotsatisfythisconditionareexcludedfromtheparameterupdate,
astheyareassumedtocontaininsufficientobservationalinformation. Thisrestrictionpreventsspuriousupdatesin
low-densityregions.
2.4 Obervationsandobservationoperator
Theincreasingdeploymentofhigh-resolutionvideosurveillanceinpublictransithubsandurbancentersprovides
anunprecedentedopportunitytoapplydata-drivenmethodologiestocrowdflows. Data-drivenframeworksallowa
7

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
shiftawayfrompurelytheoreticalnumericalsimulationsbyusingtrajectorydatatocalibrateandvalidatecomplex
evacuationmodels.Real-timecrowdobservationscanbeusedtotrackindividualsandreconstructpedestriantrajectories
framebyframe.
Inthisstudy,weassumethatthepositionsofpedestriansateachtimeframeareavailablefromvideosurveillance,
withoutidentifyingindividualsortrackingtheirtrajectories. Theobservationsthereforeconsistofadiscretesetof
positionsforeachpedestrianj attimet ,denotedby rj(t ),rj(t ) .
k { x k y k } j=1,...,N0
Totransformthesepedestriantrajectoriesintoacontinuousfield, weapplykerneldensityestimation(KDE)using
Gaussian kernels with a suitably chosen bandwidth. This procedure yields a smooth approximation of the crowd
densityfromtherawpositionpedestriandata,whichservesasanobservationdensityfieldρo(t,r). Thereconstructed
densityfieldisevaluatedattheobservationgridpointsr ,ℓ = 1,...,N toconstructtheobservationvectory =
ℓ y k
[ρo(t ,r )] .
k ℓ ℓ=1,...,Ny
Themappingfromtheaugmentedstatevectortotheobservationalspace–definedbytheobservationoperator–isgiven
bythesumofthedistributionfunctions,thatis
 (cid:80)Nθ
f (t ,r )

h=1 h k 1
H
(x
k
)=

. .
.

∈
RNy. (19)
(cid:80)Nθ
f (t ,r )
h=1 h k Ny
Theobservationoperatordefinedaboveislinear.
2.5 Inflationfactor
Evenwithlocalization, thefinite-sizeensembleleadstosamplingerrorsthatcausetheensembletosystematically
underestimateforecastuncertainty,sothatthespreadcollapsesoverthecycles[28]andthefiltermayeventuallydiverge.
To prevent this, we apply multiplicative inflation, in which the ensemble perturbations are scaled by an empirical
inflationfactorλ:
xa,(j) xa,(j)+λ(xa,(j) x¯a). (20)
→ −
Withintheaugmentedstateformulation,differentinflationfactorsareappliedtothestatecomponentsf (t ,r )andto
h k l
theparametersψ,motivatedbytheirdifferentdynamicalbehavior: whiletheformerevolveaccordingtotheunderlying
dynamicalsystem,thelatterremainunchangedduringtheforecaststepandareonlyupdatedthroughassimilation.
Usingasingleinflationfactorforallcomponentswouldthereforecausearapidcollapseoftheparameterensemble
spreadandfilterdivergence[29].
3 Experimentaldetails
Eq.(4)issolvednumericallyusinganoperatorsplittingmethod[30].Specifically,thegoverningequationisdecomposed
intoatwo-dimensionaltransportequationandanonhomogeneousordinarydifferentialequationintimeaccounting
for the source term. The homogeneous transport equation is solved using the Python library PyMPDATA [31], a
high-performanceimplementationoftheMPDATAalgorithmoriginallyintroducedbySmolarkiewiczetal.[32]. The
non-homogeneousequationissolvedusingtheexplicitEulermethod.
Inallnumericalexperiments,weconsiderasquaredomainofsidelength10m,representingaroomwithasingleexit
doorofwidth1.5mlocatedontherightboundary;seeFig.1,andthevelocityspaceiscomposedofN =8directions.
θ
AnondimensionalformulationisadoptedbyscalingspatialcoordinateswiththedomaindiameterL=10√2,while
densityandvelocityarenormalizedwithrespecttoρ =7ped/m2 andV =2m/s,respectively. Thenumerical
M M
solutionofEq.(4)isobtainedusingauniformspatialdiscretizationwith∆r = ∆r = 1/(100√2),resultingina
x y
discretizedstatef
k
RNθ×Ny,whereN
θ
N
y
=80000. Thenumericaltimestepissetto∆t=0.01s.
∈ ×
3.1 Twinexperiments
ThefirstexperimentconductedtoevaluatetheconvergenceandparameteridentifiabilityoftheDAframeworkconsists
ofattemptingtoreproducesyntheticobservations. Theseobservationsaregeneratedbyaddingnoisetothestategiven
bytheevolutionofthenaturemodel,Eq.(4),usingfixedparameters. Thepredictionmodelusedinthedataassimilation
processisidenticaltothenaturemodel;however,itisinitializedwithdifferentinitialconditionsforthedensityand
theparameterε. Thisimpliesthatboththeinitialstateandεaretreatedasunknownvariables. Inthecontextofdata
8

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
assimilation,thissetupisformallyknownastwinexperiments. Theseexperimentsareusefulforevaluatingwhether
thedensityandεestimatesconvergetothetruevaluesthroughouttheassimilationcycles. Tothisend,the“nature”
evolutionisdefinedusingε=0.35andatotalpopulationofN =46pedestrians,dividedintotwogroups. Thesetwo
0
groupsareinitiallylocatedonoppositesidesoftheroomandfollowspatialGaussianpattern,withinitialvelocities
alignedwiththedirectionsθ 3 andθ 7 ,respectively(directedtowardeachother). Settingthecoordinateoriginatthe
lower-leftcorner,thetwogroupsarecenteredatr 1 =(3.0,2.0)mandr 2 =(2.0,6.5)m,bothwithaspatialstandard
deviationof2.2m.
TheensembleiscomposedofN = 40members,generatedbyintroducingrandomperturbationstothemeanand
e
standarddeviationofthetrueinitialdistribution. Theensemblemembermeanpositionsofthetwogroups,denoted
byr(j)andr(j),aresampledfromthebivariatenormaldistributions
|     |     |     |     |     |     | (r ,σ2I)and | (r ,σ2I),respectively,where |     |
| --- | --- | --- | --- | --- | --- | ----------- | --------------------------- | --- |
| 1 2 |     |     |     |     |     | 1           | 2                           |     |
σ = 0.6mandIdenotesthe2 2identitymatrix. Thespatialstandarddeviationofeachgroupineachensemble N N
memberissampledfrom (cid:0) × m,0.04m2(cid:1) . Theparameterεisdrawnfrom (0.6,0.01).
2.2
| N   |     |     |     |     |     | N   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Weperform300assimilationstepsover1800modeltimesteps(oneobservationevery6forecasts),whichcorresponds
toatotalassimilatedtimelengthof18s.
Forthetwinexperiments,thetrueunderlyingdynamicsofthestudiedsystemareknown,sothereisnoneedtouse
theKDEobservationtreatmentofSec.2.4. Therefore,theobservationsaregenerateddirectlyfromthetruedensity
ρt(t
k ,r l )ateachobservationtimeandgridpointaddingamultiplicativeGaussiannoise:
|     |     | y =ρo(t | ,r  | )=(1+ξ | )ρt(t | ,r ), |     | (21) |
| --- | --- | ------- | --- | ------ | ----- | ----- | --- | ---- |
|     |     | k,l     | k l |        | k,l   | k l   |     |      |
wherethenoiseξ issampledfromthedistribution (0,0.01). UnliketheadditivenoiseformulationinEq.(11),a
k,l N
multiplicativeapproachensuresthatthenoiseamplitudeismodulatedbythelocaldensity. Thispreventsthesignal
frombeingdominatedbynoiseinregionswherethedensityiszeroornear-zero,therebymaintainingaphysically
consistentobservationerroracrossthedomain.
Theinflationfactorsaresettoλ = 1.05forthedensityvariablesandλ = 1.02forthepanicparameterε,whilethe
localizationradiusissettoR =1m. Thesevalueswereobtainedthroughabrute-forcesearch,selectingtheinflation
L
factorsandlocalizationradiusthatyieldedthebestfilterperformance.
3.2 ABM-generatedobservationexperiments
Toevaluatetheperformanceoftheensemble-baseddataassimilationframeworkinanenvironmentwhereobservations
donotoriginatefromtheKTAPequations,weemulatepedestrianevacuationtrajectoriesusinganagent-basedmodel
(ABM)togeneratesyntheticobservations. Inthissetting,theKTAPequationsserveasasurrogatemodel,anddataare
assimilatedinthepresenceofstructuralmodelerrors.
TheABMsimulatesthespatialmovementofindividualswithinthecrowd,accountingforinteractionsbothamong
pedestrians and with the surrounding environment. The position of each agent in the domain, denoted by rj for
j =1,...,N ,whereN istheinitialnumberofagents,evolvesaccordingtothefollowingsystemofequations:
| 0 0 |             |     |                |         |         |              |     |      |
| --- | ----------- | --- | -------------- | ------- | ------- | ------------ | --- | ---- |
|     | j(t+∆t)=r   |     | j(t)+vj(cid:2) | ρ(t,rj) | (cid:3) | (θj ,θj      |     |      |
|     | r x         |     | x              |         | g x     | )∆t,         |     |      |
|     |             |     |                |         |         | G P          |     | (22) |
|     |             |     | j(t)+vj(cid:2) |         | (cid:3) |              |     |      |
|     | r j(t+∆t)=r |     |                | ρ(t,rj) | g       | (θj ,θj )∆t, |     |      |
|     | y           |     | y              |         | x       | G P          |     |      |
with
|     |     | (θj ,θj | )=wcosθj |     | w)cosθj |     |     |      |
| --- | --- | ------- | -------- | --- | ------- | --- | --- | ---- |
|     |     | g x     |          | +(1 |         | ,   |     |      |
|     |     | G       | P        | G   | −       | P   |     | (23) |
|     |     | (θj ,θj | )=wsinθj |     | w)sinθj |     |     |      |
|     |     | g       |          | +(1 |         | .   |     |      |
|     |     | y G     | P        | G   | −       | P   |     |      |
θj θj
Here and denote the geometrical and interaction-based preferred directions of agent j, respectively. These
G P
directions are obtained analogously to Eq. (6) and Eq. (8) but use a discrete approximation and stochastic rules.
Furthermore,∆tisthetimestepandvj isthevelocitymagnitudeofpedestrianj,whichdecaysexponentiallywiththe
localdensityρ(t,r). Theparameterwweightsthebalancebetweentheinteraction-basedandgeometricaldirections.
The spatial room dimensions of the ABM are the same as the kinetic model, but due to the random nature of its
dynamics,itachievesdifferentmacroscopiccrowdbehaviors. Similarmodelshavebeenimplementedforinstance
byKnopoffet. al(2025)[33]. Theobjectiveofthisexperimentistoestimatethestateofthecrowdandthepanic
parameterinamorerealisticsituation. TheobservationsaregeneratedusingtheKDEmethoddescribedinSec.2.4.
Oncethemacroscopicdensityfieldisobtainedfromagenttrajectories,weaddrandomnoiseaccordingtoEq.(21).
ForthisassimilationexperimentwithABMobservations,thenumberofpedestrians,theinitialensembleconditions,
theobservationtimesandthelocalizationradiusarekeptthesameasinSec.3.1. Theinflationfactorsusedinthis
9

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
experimentareλ=1.07forallstatevariables,andλ=1.015forthepanicparameterε,whichwereobtainedviaa
brute-forcesearch.
4 Results
4.1 Twinexperiments
We first evaluate the framework’s ability to simultaneously reconstruct the crowd state and identify the unknown
parameterεinthetwinexperiments. Figure2comparesthecrowddensityatdifferenttimesforthreecases: thefree
kineticmodelinitializedwithε=0.6(upperpanels,a–c),thefilterestimates(middlepanels,d–f),andthesynthetic
observations(lowerpanels,g–i),generatedfromthenaturemodelwithε=0.35.
|     | t=0s | t=5.22s | t=10.44s |
| --- | ---- | ------- | -------- |
| a   |      | b       | c        |
ledomeerF
| d   |     | e   | f   |
| --- | --- | --- | --- |
noitalimissA
| g   |     | h   | i   |
| --- | --- | --- | --- |
noitavresbO
|     | 0.0 | 0.2 0.4 0.6 | 0.8 1.0 |
| --- | --- | ----------- | ------- |
Figure2: Evolutionofthecrowddensityatdifferenttimes(t=0,5.22,and10.40,s)forthefreekineticmodelwith
ε=0.6(a-c),thefilterestimates(d-f),andtheobservations(g-i).
Largevaluesofεproduceahighlyorganizedcrowd,characterizedbyastrongtendencyto“followtheflock”dynamics,
whereassmallervaluesleadtomoreunorganizeddynamics,withpedestriansspreadingoutandutilizingthefullwidth
of the exit. Despite the significant dynamical differences between the free model (ε = 0.6) and the observations
(ε=0.35),thefiltersuccessfullysteersthemodelstatetoaccuratelyreproducetheobservationsprovidingsmoother
fieldsthanthenoisyobservations(Fig.2d–f).
10

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
0.5
0.0
ρ
05,57
a
0.5
0.0
ρ
05,58
b
0.5
0.0
ρ
05,59
c
0.75
0.50
0.25
0 5 10 15
Time(s)
ε
d
obs mean,ε=0.6
free,ε=0.6 mean,ε=0.3
free,ε=0.2 mean,ε=0.4
true,ε=0.35 mean,ε=0.5
Figure3: Evolutionofthepedestriandensityatthreeselectedgridpoints(ρ ,ρ ,andρ )asafunctionof
75,50 85,50 95,50
timeduringthetwinexperiment(a-c). Thegraycurvesdenotetheensemblemembers,theorangecurvetheirmean,the
blacksolidcurvethereference(true)solution,andthereddotstheobservations. Theblackdashedanddash-dotdotted
curvescorrespondtofreemodelsimulationswithfixedpanicvaluesε=0.6andε=0.2,respectively. Thetemporal
evolutionoftheestimatedpanicparameterεispresentedin(d). Theblacksolidcurveindicatesthetruevalue,while
theadditionalcurves(greendotted,purplelong-dashed,andcyandash-dotted)correspondtoestimatesobtainedfrom
differentinitializationsofε.
Figure 3(a–c) show the temporal evolution of the pedestrian density ρ(r,t) at three selected grid points ((75,50),
(85,50),and(95,50))nearthecenteroftheexit,whichwedenotebyρ ,ρ ,andρ . Figure3(d)displays
75,50 85,50 95,50
thecorrespondingestimatesofthepanicparameterasafunctionoftime. Inallsubfigures,thegraycurvesrepresentthe
ensemblemembers,theorangecurvedenotestheensemblemean,theblacksolidcurverepresentsthereference(true)
solution,andthereddotsindicatetheobservations. Theblackdashedandblackdash-dot-dottedcurvescorrespondto
integrationsofafreemodelinitializedwiththesameinitialpedestriandistributionofthetruemodel,butwithfixed
valuesofε=0.6andε=0.2,respectively.
Thedensityevolutionshowninpanels(a–c)firstlyrevealsthatthetwofreesimulationsdivergesignificantlyfrom
the reference solution, highlighting the strong influence of the panic parameter on pedestrian dynamics: different
values of ε lead to markedly distinct crowd behaviors. Besides, the results demonstrate that the data assimilation
framework accurately reconstructs the density evolution, with the filter effectively tracking the observations and
providingaccurateestimatesofthestate. Figure3(d)showsthattheestimateoftheparameterεconvergestothetrue
value(ε = 0.35)atapproximatelyt = 6s. Inaddition, weconductedindependentassimilationexperimentsusing
differentinitialguessesforthepanicparameter(greendotted,purplelong-dashed,andcyandash-dottedcurves),all
ofwhichsuccesfullyconvergedtothetruevalue. Thisdemonstratesthatthepanicparameterisidentifiablewithin
the ensemble-based data assimilation framework and that its estimation is robust with respect to the initial guess.
Furthermore,asmoreobservationsareassimilated,theparameternotonlyconverges,butitsuncertainty—quantifiedby
theensemblespread—alsodecreasesovertime.
11

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
Figure4(a–c)showthespatialcorrectionthatthefilterperformsonεatdifferentsimulationtimes,εa εf . Itis
k,l− k,l
observedthatcorrectionstotheparameteroccurwithgreaterintensityatpointswheredensityishigh. Asthesimulation
progresses,themagnitudeofthecorrectiondecreasesastheparameterconvergestothetruevalue. Negativevaluesin
Fig.4(a–c)indicatethattheestimatedvalueofεdecreases,andpositivevaluesindicatethattheestimatedparameter
increaseswithrespecttotheforecastvalue. Thenetglobalparametercorrectionsarepositiveatt = 0,butoverall
negativeatintermediatetimes. ThiseffectinDAisknownasspin-up,whichisanadjustmentprocesscausedbythe
differencebetweenobsevationsandtheforecastmodel[34]. Thespin-uptimecanbeseeninFig.3(d),wherethe
parametercorrectionstartsafterafewsecondsbeforestabilizing.
t=0s
a
noitcerrocε
t=5.22s t=10.44s 0.002
b c
0.001
0.001
0.000
-0.001
-0.002
-0.003
Figure4: Spatialcorrectionεa εf ofthepanicparameterεgiventhecrowdobservations. Thefilterisinitialized
k,l− k,l
withameanvalueε=0.6.
Figure5(a)comparesthetemporalevolutionoftheRMSEforthedensityestimationunderdifferentinitializationsof
theparameterε(greendotted,purplelong-dashed,andcyandash-dottedcurves),withrespecttothetruestate. All
assimilationexperimentsusingdifferentinitialguessvaluesofεexhibitsimilaroverallerrors. Forreference,theblack
dashedcurverepresentstheRMSEofthefreesimulationwithafixedpanicparameterofε=0.6,respectively. Since
thissimulationisinitializedwiththetrueinitialpedestriandistribution,itsRMSEiszeroinitially;however,astime
progresses,thefreesimulationdivergesfromthetruestate,whereasalltheDAexperimentsgivesmallerRMSEsand
similarbetweenthemindependentlyoftheinitialparameter. Figure5(b)showstheRMSEofthepanicparameter
estimationunderdifferentinitialguessparametervalues. Thegreendotted,purplelong-dashed,cyandot-dashedand
orangecurvescorrespondtoε=0.3,ε=0.4,ε=0.5andε=0.6initializations,respectively. Inallcases,theRMSE
decreasesovertimeastheparameterconvergestowardthetruevalue,consistentwiththeresultsshowninFig.3(d).
10 2
−
10 3
−
0.0 2.5 5.0 7.5 10.0 12.5 15.0 17.5
Time(s)
ρESMR
a
0.2
0.1
0.0
0.0 2.5 5.0 7.5 10.0 12.5 15.0 17.5
Time(s)
εESMR
b
free ε=0.3 ε=0.5
ε=0.6 ε=0.4
Figure5: Rootmeansquareerror(RMSE)oftheestimateddensity(a)andthepanicparameterε(b)comparedtothe
truestate, asafunctionoftimeinthetwinexperiment. Differentcolorsandlinestylescorrespondtoassimilation
experimentswithdifferentfixedvaluesofε. Theblackdashedcurveinpanel(a)representstheRMSEofthefree
simulationwithε=0.6.
12

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
4.2 ExperimentswithABM-generatedsyntheticobservations
Figure6(a–c)comparetheevolutionofthedensityattimest=0,t=5.22andt=10.44softhefreekineticmodel
initializedwithε=0.6,thefiltercorrection(d–f),andtheABMobservations(g–i). Examiningthedifferencesbetween
thereferencesimulationsinFigure2(g–i)andFigure6(g–i),weobservethatthemesoscopicmodeltendstoaccumulate
densityoverawiderareabutclosertotheexit. Incontrast,theABMdensitypatternremainsmoreextendedfurther
fromtheexitandisdirectlyalignedwiththephysicalwidthoftheexit. Despitetheseunderlyingdynamicaldifferences,
thefiltersuccessfullysteerthemodelstatetoaccuratelyreproducetheobservationsFig.6d–f).
t=0s t=5.22s t=10.44s
a b c
d e f
g
ledomeerF
noitalimissA
noitavresbO
h i
0.0 0.2 0.4 0.6 0.8 1.0
Figure6: Densityevolutionisshownattimest=0,t=5.22,andt=10.44sforthefreemesoscopicsimulationwith
afixedparameterε=0.6(a–c);thedensityestimatedbytheDAfilter(d–f);andtheABMpedestrianlocationsalong
withthecorrespondingderivedobservationfields(g–i).
Figure7(a–c)showthetemporalevolutionofthepedestriandensityρ(r,t)atthethreeselectedgridpoints(ρ ,
75,50
ρ ,andρ ),whilepanel(d)displaystheestimatedparameterε. Thecurvestylesandcolorconventionsfollows
85,50 95,50
thosedefinedforthetwinexperiment. Asexpected,thediscrepanciesbetweenthetwofreemesoscopicsimulationsand
theABMobservationsareevenmorepronouncedinthisexperimentcomparedtothetwinexperiment,owingtothe
presenceofstructuralmodelerror. Ingeneral,thefilteraccuratelytrackstheobservations;butdiscrepanciesemerge
atsomelocationsandlongtimesasseeninFig.7(a)). Thisisprimarilyaconsequenceoftheintrinsicdifferences
intheunderlyingdynamics,themesoscopicmodelconcentratingthedensitypatternclosertotheexitatlongtimes
t > 11s. Thefilterisnotabletofullycorrectthesedifferences. Figure7(d)showsthattheparameterεconverges
towardalow,nearlyconstantvalueacrossdifferentinitializationsintheABMexperiment. Thissuggeststhatsmaller
valuesofεallowthekineticmodeltobetterreproducethedensitypatternsgeneratedbytheABM.Thiseffectively
optimizedparametervaluemaybecompensatingforotherunresolvedphysicaldiscrepanciesbetweentheABMandthe
mesoscopicframework,suchasadistincttendencyinthelattertoalteralignmentdynamicsinlow-parameterregimes.
Parametercorrectionsmayfrequentlycompensateforstructuraldifferencesbetweenasurrogatemodelandthetrue
naturesystem[26].
13

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
0.5
0.0
ρ
05,57
a
0.5
0.0
ρ
05,58
b
0.5
0.0
ρ
05,59
c
0.50
0.25
0.00
0 5 10 15
Time(s)
ε
d
obs mean,ε=0.3
free,ε=0.6 mean,ε=0.4
free,ε=0.2 mean,ε=0.5
mean,ε=0.6
Figure7:Evolutionofthepedestriandensityatthreeselectedgridpoints(ρ ,ρ andρ )asafunctionoftime
75,50 75,50 95,50
fortheABMobservationexperiment(a-c). Graycurvesrepresenttheensemblemembers,theorangecurveindicates
theirmean,reddotsdenotetheobservationsandtheblackdashedandblackdash-dot-dottedcurvesarereferencefree
runswithafixedpanicvalueofε = 0.6andε = 0.2, respectively. Thetemporalestimationoftheparameterεis
presentedin(d),wheretheadditionalcurves(greendotted,purplelong-dashed,andcyandash-dotted)representthe
estimatesobtainedfromalternativeinitializationsofε.
Figure8(a–c)showthespatialanalysiscorrectionperformedbythefilterontheparameterεatthreefixedtimes. The
netglobalparametercorrectionsarenegativeatt=0. Atintermediatetimes,however,theestimatedparametershows
a slight increase, with corresponding net positive corrections at t = 5.22, followed by a slight net decrease. This
behaviormatchestheparameterestimationobservationsofRosaetal. (2025)[35],whereasetofcriticalparametersfor
acomportmentalepidemiologicalmodelwasestimatedusinganEnsembleKalmanFilter(EnKF).Inthatstudy,the
authorsnotedthatcertainparametersexhibitedatemporaltendencyreminiscentofadampedoscillation—undergoing
transientfluctuationsandcorrections—priortoachievingconvergence.
t=0s
a
noitcerrocε
t=5.22s t=10.44s 0.035
b c
0.024
0.012
0.000
-0.013
-0.027
-0.040
Figure8: Spatialcorrectionεa εf ofthepanicparameterεgiventhecrowdobservations. Thefilterisinitialized
k,l− k,l
withameanvalueofε=0.6,intheABMobsevationsexperiment.
14

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
Wealsoconductedaseriesofsensitivityexperimentstoevaluatetheimpactofparameterestimationonfilterperformance.
Intheseexperiments,thedensityfieldisestimatedwithinthefilterwhilethepanicparameterεremainsfixed,rather
thanbeingdynamicallyupdatedwithintheaugmentedstatespace. Figure9showsthetemporalevolutionoftheRMSE
for the density estimation across these experiments. The case where ε is dynamically estimated (orange curve) is
contrastedagainstscenarioswhereεisheldfixedat0.6(cyandashed-dottedcurve),0.4(purpledashedcurve),and0.2
(greendottedcurve). Additionally,theblackdashedandblackdash-dot-dottedcurvesprovidebaselines,representing
theRMSEofafreerunofthekineticmodelwithafixedpanicvalueofε = 0.6andε = 0.2,respectively,without
dataassimilation. TheassimilationwithparameterestimationgivestheminimumRMSEwithrespecttothefixed
parameterassimilations. Theexperimentwithhighpanicparameterε=0.6(cyancurve)significantlycompromisesthe
overalldensityestimation,whiletheexperimentwithaparameterclosetotheoptimalone(ε=0.2,greencurve)gives
comparableRMSEforlongtimes. Crucially,whilecalibrationtechniquesarefundamentallylimitedtoidentifyinga
single,staticparametervaluefortheentiresimulationwindow,theaugmented-stateestimationframeworksuccessfully
tracksatime-varyingparameter. Thiscapabilityallowsthesystemtocapturetransientbehavioralshiftsinthecrowd
dynamicsthatafixed,pre-calibratedvaluecannotrepresent.
Figure 9 also shows the impact of assimilating observations into a complex system using an approximated model.
Thefreesimulationwithafixedε = 0.6isshownbythedashedblackcurve,whilethecyancurvecorrespondsto
the assimilation experiment using the same fixed parameter value. As can be seen, the free simulation exhibits a
significantlylargerRMSE(muchlargerthaninthetwinexperiment,seeFig.5),whichisadirectproductofstructural
modelerror(andnonoptimalparameters). Asimilaranalysisholdsforthecomparisonbetweenthefreesimulation
with ε = 0.2 (black dash-dot-dotted curve) and the assimilation experiment with the same fixed parameter (green
dottedcurve)ortheestimatedparameter(orangecurve). Whilethesedynamicaldiscrepancieshighlighttheinherent
limitationsofthesurrogatemodel,thedataassimilationframeworksuccessfullydrivesthesystemstatetowardthe
observations. By correcting the forecast states based on observation-driven innovation terms, the filter effectively
synchronizestheapproximatedmodelevolutionwiththeobservedpedestriandynamics. Thisabilitytocompensatefor
modeldeficienciesandmaintainatrajectoryclosetothenaturalevolutionisakeyadvantagewhenestimatingcomplex
interactionparameters.
0.10
0.05
0.0 2.5 5.0 7.5 10.0 12.5 15.0 17.5
Time(s)
ESMR
εest. free,ε=0.2 ε=0.4
free,ε=0.6 ε=0.2 ε=0.6
Figure9: RMSEoftheestimateddensitywithrespecttotheobservationsasafunctionoftimeintheABM-generated
observationexperiment. Theorangecurvecorrespondstothecaseinwhichtheparameterεisdynamicallyestimated,
whilethecyandash-dotted,purpledashedandgreendottedcurvesrepresentassimilationexperimentswithfixedvalues
ε = 0.6,0.4,and0.2,respectively. Theblackdashedandblackdash-dot-dottedcurvesshowtheRMSEofthefree
kineticmodelwithε=0.6andε=0.2,respectively.
5 Conclusions
Inthekinetictheoryofactiveparticles,thesystemisdescribedbytransport-typepartialdifferentialequationsinwhich
microscopic interactions are accounted for through suitable source terms. In this work, we propose a data-driven
frameworktomodelKTAPsystemsbasedonanensemble-baseddataassimilationtechnique. Withinthisapproach,
thegoverningequationsaresequentiallycoupledtotheobservationaldataasthesystemevolves; namelythestate
iscorrectedateachobservationtimeusingacombinationofmodelandobservationerrorstatistics. Thisrecursive
processresultsinanestimatedstatetrajectorythatisconstrainedtothegroundtruthdynamicalmanifold. Because
theunderlyingmodelisgovernedbyspatio-temporalpartialdifferentialequations,ensemble-baseddataassimilation
15

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
providesanaturalandeffectiveframeworkforintegratingmodelpredictionswithobservationaldata. Theproposed
methodologyispresentedandassessedthroughtworepresentativenumericalexperiments.
Theproposedframeworkisdesignedtojointlyestimatethedensityfieldandaglobalpanicparameterwithinthekinetic
crowdmodel. Theparameterestimationwasachievedusinganovelaugmentedstatetechniquethatreliesexclusively
onlocalobservations. Throughtwinexperiments,wedemonstratedtheidentifiabilityofthepanicparameterandthe
stableconvergenceofthemethodtothetruevalue. Crucially,theestimationofthispanicparameterisalsorobustto
differentinitialguessparametervalues,allexperimentsconvergingtothetruevaluewithinthesametimescale. The
resultsshowthattheDAsystemeffectivelysteersthemesoscopicmodeltowardtheobservedstates.
To further validate the approach, we assimilated synthetic observations generated by an ABM that simulates a
realisticroomevacuationthroughindividualdecision-makingagents. TheDAframeworksuccessfullyconstrained
thekineticmodeltotracktheABMobservations,effectivelyovercomingtheinherentdynamicaldifferencesbetween
themicroscopicandmesoscopicscalesofthetwoinvolvedmodels. Ultimately, thejointestimationofthedensity
fieldandthepanicparameterachievedstableconvergencetothegroundtruthtrajectoryandsubstantiallyreducedthe
overallestimationerrorcomparedtofreeKTAPsimulations,leadingtodynamicsthatdiffersignificantlyfromthoseof
afree-runningmodel. ThisdemonstratesthattheDAframeworkcaneffectivelybridgethegapbetweenindividual-level
stochastic behaviors and the continuous density representations of the kinetic theory. Furthermore, the successful
recoveryofthepanicparametersuggeststhatthemethodiscapableofidentifyinglatentbehavioralparametersthatare
otherwisedifficulttomeasuredirectlyfromsurvelliancedata.
Both the inverse problem approach developed by Kim et al. (2025)[18] and the proposed ensemble-based data
assimilationaimtoaccountforadata-drivenformulationwithinKTAPframework. ThemethodologyinKimetal.
(2025)[18]treatsparameterestimationasaconstrainedoptimizationproblem,wherethekineticmodelactsasaformal
constrainttominimizethediscrepancybetweensimulatedandobserveddensityfields. Intheirapproach,thepanic
parameterisoptimizedacrossbothspaceandtime. Incontrast,ourensemble-basedtechniqueutilizesanaugmented
statethatincorporatesboththesystemstateandthemodelparameters. Thisframeworkexplicitlyaccountsforthe
uncertaintyintheobservations,modelpredictionsandparameters,withthelattertwobeingdynamicallyquantifiedvia
theempericalcovarianceoftheensemblerepresentation. Thismakestheensembleframeworkparticularlyeffective
for validating kinetic models against noisy surveillance data, as it can effectively steer the surrogate mesoscopic
kineticrepresentationtotrackmicroscopictrajectoriesdespitetheinherentdynamicaldifferencesarisingfrommodel
simplifications.
Apromisingdirectionforfutureworkinvolvestheobjectiveestimationofthefunctionalformswithintheinteraction
operators. Pulido et al [36] presented a methodology based on ensemble-based data assimilation to determine the
functionalformsofsourcetermsinthesystemequations. Thismethodologyoffersameanstoinfertheunderlying
physicsofpedestrianmovementdirectlyfromdata. Applyingthismethodologywouldenable,forinstance,thedirect
estimation of the functional dependence of pedestrian speed v[ρ] as a function of density using surveillance data.
Suchanextensionwouldtransitionthemodelfromusingpredefinedbehavioralrulestoamoreflexible,data-driven
representationofthegeometric-pedestrianandpedestrian-pedestrianinteractiontermsofthesourceoperator, [f].
h
J
Acknowledgments
TheauthorsacknowledgetheHigh-PerformanceComputingCenter(CECONEA)atUNNEforprovidingthecomputa-
tionalresourcesthatsupportedthiswork.
References
[1] Y.Zhang,S.Wu,Z.Zhao,X.Yang,andZ.Fang.Anurbancrowdflowmodelintegratinggeographiccharacteristics.
Scientificreports,13(1):1695,2023.
[2] H.Jiang,X.Zhang,Y.Dong,andJ.Wang. Data-drivenpredictivemodelingofcitywidecrowdflowforurban
safetymanagement: Acasestudyofbeijing,china. JournalofForecasting,44(2):730–752,2025.
[3] Dirk Helbing, Illés Farkas, and Tamás Vicsek. Simulating dynamical features of escape panic. Nature,
407(6803):487–490,2000.
[4] D.Helbing,L.Buzna,A.Johansson,andT.Werner. Self-organizedpedestriancrowddynamics: Experiments,
simulations,anddesignsolutions. Transportationscience,39(1):1–24,2005.
[5] N.ShiwakotiandM.Sarvi. Enhancingthepanicescapeofcrowdthrougharchitecturaldesign. Transportation
researchpartC:emergingtechnologies,37:260–267,2013.
16

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
[6] R.L.Hughes. Acontinuumtheoryfortheflowofpedestrians. TransportationResearchPartB:Methodological,
36(6):507–535,2002.
[7] D.HelbingandP.Molnar. Socialforcemodelforpedestriandynamics. PhysicalreviewE,51(5):4282,1995.
[8] Y.Li, B.Hu, D.Zhang, J.Gong, Y.Song, andJ.Sun. Floodevacuationsimulationsusingcellularautomata
andmultiagentsystems-ahuman-environmentrelationshipperspective. InternationalJournalofGeographical
InformationScience,33(11):2241–2258,2019.
[9] A.Johansson,D.Helbing,H.Z.Al-Abideen,andS.Al-Bosta.Fromcrowddynamicstocrowdsafety:avideo-based
analysis. AdvancesinComplexSystems,11(04):497–527,2008.
[10] LuisaArlotti,NicolaBellomo,andElenaDeAngelis. Generalizedkinetic(boltzmann)models: mathematical
structuresandapplications. MathematicalModelsandMethodsinAppliedSciences,12(04):567–591,2002.
[11] Nicola Bellomo and Abdelghani Bellouquid. On the modeling of crowd dynamics: Looking at the beautiful
shapesofswarms. NetworksandHeterogeneousMedia,6(3):383–399,2011.
[12] NicolaBellomo,AbdelghaniBellouquid,andDamianKnopoff. Fromthemicroscaletocollectivecrowddynamics.
MultiscaleModeling&Simulation,11(3):943–963,2013.
[13] J.Agnelli,F.Colasuonno,andD.Knopoff. Akinetictheoryapproachtothedynamicsofcrowdevacuationfrom
boundeddomains. M3AS,25:109–129,2014.
[14] DaewaKimandAnnalisaQuaini. Akinetictheoryapproachtomodelpedestriandynamicsinboundeddomains
withobstacles. KineticandRelatedModels,12(6):1273–1296,2019.
[15] D.KimandA.Quaini. Akinetictheoryapproachfor2dcrowddynamicswithemotionalcontagion. Mathematical
ModelsandMethodsinAppliedSciences,31(05):855–884,2021.
[16] JuanPabloAgnelli, ClaudioArmas, andDamiánA.Knopoff. Spatialkineticmodelingofcrowdevacuation:
Couplingsocialbehaviorandinfectiousdiseasecontagion. Symmetry,17(1),2025.
[17] C.A.Pouw,G.G.vanderVleuten,A.Corbetta,andF.Toschi. Data-drivenphysics-basedmodelingofpedestrian
dynamics. PhysicalReviewE,110(6):064102,2024.
[18] D."Kim,D.Labate,K.Mily,andA."Quaini. Data-drivenlearningtoenhanceakineticmodelofdistressedcrowd
dynamics. MathematicalModelsandMethodsinAppliedSciences,35(07):1609–1636,2025.
[19] AlbertoCarrassi,MarcBocquet,LaurentBertino,andGeirEvensen. Dataassimilationinthegeosciences: An
overviewofmethods,issues,andperspectives. WileyInterdisciplinaryReviews: ClimateChange,9(5):e535,2018.
[20] B.Burgers,P.J.vanLeeuwen,andG.Evensen. Analysisschemeintheensemblekalmanfilter. Mon.Wea.Rev.,
126:1719–1724,1998.
[21] J.J.Ruiz,M.Pulido,andT.Miyoshi. Estimatingmodelparameterswithensemble-baseddataassimilation: A
review. JournaloftheMeteorologicalSocietyofJapan.Ser.II,91(2):79–99,2013.
[22] J.A.Ward,A.J.Evans,andN.S.Malleson. Dynamiccalibrationofagent-basedmodelsusingdataassimilation.
RoyalSocietyopenscience,3(4),2016.
[23] R.Clay,J.A.Ward,P.Ternes,L.M.Kieu,andN.Malleson. Real-timeagent-basedcrowdsimulationwiththe
reversiblejumpunscentedkalmanfilter. SimulationModellingPracticeandTheory,113:102386,2021.
[24] T.J.Cocucci,M.Pulido,J.P.Aparicio,J.Ruiz,M.I.Simoy,andS.Rosa. Inferenceinepidemiologicalagent-based
modelsusingensemble-baseddataassimilation. Plosone,17(3):e0264892,2022.
[25] B.R.Hunt,E.J.Kostelich,andI.Szunyogh. Efficientdataassimilationforspaciotemporalchaos:Alocalensemble
transformkalmanfilter. PhysicaD.,230:112–126,2007.
[26] J.RuizandM.Pulido. Parameterestimationusingensemble-baseddataassimilationinthepresenceofmodel
error. MonthlyWeatherReview,143(5):1568–1582,2015.
[27] R.E.Kalman. Anewapproachtolinearfilteringandpredictionproblems. J.BasicEng.,82(1):35–45,1960.
[28] JeffreySWhitakerandThomasMHamill. Ensembledataassimilationwithoutperturbedobservations. Monthly
weatherreview,130(7):1913–1924,2002.
[29] J.J. Ruiz, M. Pulido, and T. Miyoshi. Estimating model parameters with ensemble-based data assimilation:
Parametercovariancetreatment. Jou.oftheMet.Soc.ofJap.,91(2):79–99,2013.
[30] HelgeHolden,KennethHKarlsen,andKnut-AndreasLie. Splittingmethodsforpartialdifferentialequations
withroughsolutions: AnalysisandMATLABprograms. EuropeanMathematicalSociety,EMSPublishingHouse
Zürich,2010.
17

Data-DrivenCrowdDynamicsusingKineticTheoryandEnsemble-basedDataAssimilationAPREPRINT
[31] Pympdata. https://github.com/open-atmos/PyMPDATA.
[32] P.K.SmolarkiewiczandL.G.Margolin. Mpdata: Afinite-differencesolverforgeophysicalflows. J.Comp.Phys.,
140(2):459–480,1998.
[33] DamiánAKnopoff,JieLiao,QianhongMa,andXiongfengYang. Individual-basedcrowddynamicswithsocial
interaction. MathematicalModelsandMethodsinAppliedSciences,35(07):1637–1660,2025.
[34] E.Kalnay. Atmosphericmodeling,dataassimilationandpredictability. Cambridgeuniversitypress,2003.
[35] S.Rosa,M.APulido,J.J.Ruiz,andT.J.Cocucci. Transmissionmatrixparameterestimationofcovid-19evolution
withagecompartmentsusingensemble-baseddataassimilation. PloSOne,20(4):e0318426,2025.
[36] PulidoM,SchefflerG,RuizJJ,LuciniMM,andTandeoP. Estimationofthefunctionalformofsubgrid-scale
parametrizationsusingensemble-baseddataassimilation: asimplemodelexperiment. QuarterlyJournalofthe
RoyalMeteorologicalSociety,142(701):2974–2984,2016.
18