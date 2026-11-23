| FEBRUARY2014 |     |     |     |     | JANJIC | (cid:1) ET AL. |     |     |     |     | 755 |
| ------------ | --- | --- | --- | --- | ------ | -------------- | --- | --- | --- | --- | --- |
Conservation of Mass and Preservation of Positivity with Ensemble-Type
|     |     |     |     |     | Kalman Filter | Algorithms |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------- | ---------- | --- | --- | --- | --- | --- |
(cid:1)
TIJANAJANJICANDDENNISMCLAUGHLIN
MassachusettsInstituteofTechnology,Cambridge,Massachusetts
STEPHENE.COHN
NASAGoddardSpaceFlightCenter,Greenbelt,Maryland
MARTINVERLAAN
DelftTechnicalUniversity,Delft,Netherlands
(Manuscriptreceived11February2013,infinalform13September2013)
ABSTRACT
Thispaperconsiderstheincorporationofconstraintstoenforcephysicallybasedconservationlawsin
theensembleKalmanfilter.Inparticular,constraintsareusedtoensurethattheensemblemembers
and the ensemble mean conserve mass and remain nonnegative through measurement updates. In
certain situations filtering algorithms such as the ensemble Kalman filter (EnKF) and ensemble
transformKalmanfilter(ETKF)yieldupdatedensemblesthatconservemassbutarenegative,even
thoughtheactualstatesmustbenonnegative.Insuchsituationsifnegativevaluesaresettozero,or
alogtransformisintroduced,thetotalmasswillnotbeconserved.Inthisstudy,massandpositivityare
bothpreservedbyformulatingthefilterupdateasasetofquadraticprogrammingproblemsthatin-
corporate nonnegativity constraints. Simple numerical experiments indicate that this approach can
haveasignificantpositiveimpactontheposteriorensembledistribution,givingresultsthataremore
physicallyplausiblebothforindividualensemblemembersandfortheensemblemean.Intwoexam-
ples,anupdatethatincludesanonnegativityconstraintisabletoproperlydescribethetransportof
a sharp feature (e.g., a triangle or cone). A number of implementation questions still need to be
addressed,particularlytheneedtodevelopacomputationallyefficientquadraticprogrammingupdate
forlargeensemble.
1. Introduction or, more strictly, nonnegativity) in every grid volume
|                |     |     |            |          |              | of a computational      | model | (e.g., | Lin      | and    | Rood 1996, |
| -------------- | --- | --- | ---------- | -------- | ------------ | ----------------------- | ----- | ------ | -------- | ------ | ---------- |
| The importance |     | of  | respecting | physical | conservation |                         |       |        |          |        |            |
|                |     |     |            |          |              | p. 2047). Smolarkiewicz |       | and    | Margolin | (1998, | p. 460)    |
principleshaslongbeenrecognizedinnumericalweather
|     |     |     |     |     |     | write in a | review paper | that | ‘‘the preservation |     | of sign |
| --- | --- | --- | --- | --- | --- | ---------- | ------------ | ---- | ------------------ | --- | ------- |
predictionmodeling(Arakawa1972;ArakawaandLamb
1977;Sadourny1975;Janji(cid:1)c1984;Janji(cid:1)cetal.2011;Janji(cid:1)c duringnumericaladvectionistheessentialaspectofthe
stabilityandaccuracyinmodelingwaterphase-changeor
andGall2012).Oneofthemostbasicoftheseprinciples
chemicalprocesses.’’Signpreservationshouldbeanim-
| is the need   | to      | conserve | the          | total mass | of air, water | in                 |     |               |     |           |          |
| ------------- | ------- | -------- | ------------ | ---------- | ------------- | ------------------ | --- | ------------- | --- | --------- | -------- |
|               |         |          |              |            |               | plicit requirement | in  | any numerical |     | algorithm | that at- |
| its different | phases, |          | and relevant | chemical   | species,      | in                 |     |               |     |           |          |
temptstoconservemass.Althoughmostoftheconcepts
| the latter | two | cases | accounting | properly | for sources |     |     |     |     |     |     |
| ---------- | --- | ----- | ---------- | -------- | ----------- | --- | --- | --- | --- | --- | --- |
describedinthispaperapplytotheconservationofother
| and sinks | while | maintaining |     | the proper | sign (positivity |             |                 |          |     |     |            |
| --------- | ----- | ----------- | --- | ---------- | ---------------- | ----------- | --------------- | -------- | --- | --- | ---------- |
|           |       |             |     |            |                  | quantities, | such as angular | momentum |     | and | energy, we |
focusonmassconservationtomakethediscussionmore
specificandtoillustrateideaswithsimpleexamples.
Correspondingauthoraddress:TijanaJanji(cid:1)c,HansErtelCentre
|     |     |     |     |     |     | When ensemble | Kalman | filters | are | used | for data as- |
| --- | --- | --- | --- | --- | --- | ------------- | ------ | ------- | --- | ---- | ------------ |
forWeatherResearch,DWD/LMU,Theresienstr.37,80333Munich,
|     |     |     |     |     |     | similation | two distinct | mass | conservation |     | issues arise. |
| --- | --- | --- | --- | --- | --- | ---------- | ------------ | ---- | ------------ | --- | ------------- |
Germany.
E-mail:tijana.janjic-pfander@dwd.de Massshouldbeconservedineachmember(replicate)of
DOI:10.1175/MWR-D-13-00056.1
(cid:1)2014AmericanMeteorologicalSociety

756 MONTHLY WEATHER REVIEW VOLUME142
the forecast ensemble produced by propagating states restriction could be relaxed by including uncertain
over time with a forecast model, and it should be con- sources/sinksforinstanceinthestatevectorsotheycan
served by the procedure used to update the ensemble beupdatedwhennewinformationbecomesavailable.
memberswithobservations.Conservationofmassdur- Going beyond mass conservation, Cohn (2009) has
ing the forecast is dependent on the time- and space- shown in the context of minimum variance state esti-
discretizedmethodusedtoobtainanumericalsolution mation that conservation of total energy requires in-
tothegoverningcontinuumequations.Althoughmassis cludingaspecialtermintheevolutionequationforthe
conserved by construction in the original differential state estimate that couples state and covariance evolu-
equations, it may not be conserved in the numerical tion. This requirement was subsequently formulated
solution. moregenerallyastheprincipleofenergeticconsistency,
Similarly, conservation of mass during the ensemble and was used to study certain pathological behavior of
filterupdatedependsontheparticularnumericalmethod ensemble-baseddataassimilationschemes(Cohn2010).
usedtogeneratethereplicatesoftheupdatedensemble Cohn (2010) shows that the mild energy dissipation
and to generate the mean of this ensemble (analysis typicalofnumericalweatherpredictionmodelscanlead
itself). Mass may not be conserved during the update to ensemble collapse through a feedback mechanism
even when the numerical forecast technique is mass introducedbytheassimilationofobservations,andthat
conservative.Anumberofmethodshavebeenproposed this dissipative behavior can in principle be eliminated
todealwiththisissue.Forexample,JacobsandNgodock by including an appropriately scale-selective, anti-
(2003)notedthatmassinasimplified1Doceanmodel dissipativeoperatorintheformulationoftheensemble
canbeconservedwhenthemodelerrorinarepresenter data assimilation scheme. Using such an operator to
algorithmisexpressedintermsofthemassfluxdueto maintainensemblespreadisageneralizationoftheco-
uncertaintyinoceandepthratherthanasadditiveerror variance inflation technique now commonly used in
in the continuity equation. In land surface hydrology, ensemble data assimilation schemes (Anderson and
PanandWood(2006)showedhowtoensureconserva- Anderson1999,p.2747).
tion of total water mass by imposing it as a ‘‘perfect One objective of data assimilation is to use observa-
observation’’inatwo-stepKalmanfilterapproach.Inan tions to correct forecast errors in the vicinity of well-
ocean data assimilation system, Brankart et al. (2003) defined natural features such as fronts, filaments of
imposed conservation of total mass, including positive chemicalconstituents,orplumesfromsurfaceemissions
layerthicknesses,throughanaposterioriadjustmentto of aerosols. But data assimilation schemes have not
the analyzed state. Positivity can also be ensured by traditionallybeenexplicitlyformulatedtopreservesuch
introducingachangeofstatevariables,usingtechniques sharp features and, in fact, they often tend to blur and
suchasGaussiananamorphosis(e.g.,SimonandBertino distortsharpinterfaces(e.g.,LawsonandHansen2005).
2009). In atmospheric data assimilation, nonnegativity Riishøjgaard(1998)proposedatypeofstate-dependent,
of the specific humidity has been imposed as a weak anisotropiccovariancemodelingasasimpleanddirect
constraint in a three-dimensional variational data as- analysisapproachinthepresenceofsharpfeatures;see
similation(3D-Var)implementation(LiuandXue2006; Liu and Xue (2006) for an implementation. Hoffman
Liuetal.2007). et al. (1995) approached feature analysis by defining
Itisreasonabletoaskifweshouldconservemassinan nontraditional, feature-based measures of spatial fore-
ensemble Kalman filter update if the total mass in the casterrorandminimizingthemexplicitlyinvariational
system is uncertain. Measurements introduced during dataassimilation;seeGillelandetal.(2010)forareview
the update may provide useful information about this offorecastverificationmethodsutilizingsuchmeasures
uncertainmass.Ifso,thisinformationshouldbeusedto of forecast error. Lawson and Hansen (2005) showed
adjust and improve mass estimates. But this does not that the performance of an ensemble Kalman filter in
changethefactthatafilteringalgorithmshouldbeable thepresenceofawell-definedfeaturecanbeimproved
topreserveaknownvalueoftotalmassthroughboththe dramatically by the use of alternative error models to
forecast and update steps. If the total mass is, in fact, redefinethestateestimationproblem.
unknownthenitshouldbetreatedasuncertainandes- All of these studies highlight the importance of con-
timated as part of an otherwise mass-conservative fil- serving known mass, maintaining nonnegativity, and
tering procedure. Thus, we distinguish the need to preservingfeaturegeometryduringdataassimilation.In
respect conservation laws from the need to properly an ensemble context it can be argued that individual
accountforuncertaintiesinconservedquantities.Inthe ensemblemembersaswellastheensemblemeanshould
simpleexamplesconsideredheretotalmassisaknown meet all of these requirements. Here we examine the
constant that does not need to be estimated, but this issuesofmassconservation,nonnegativity,andfeature

FEBRUARY2014 JANJIC (cid:1) ET AL. 757
preservation with two computational experiments that filteringasasequenceofstaticlinearestimationproblems
focus on simple features with well-defined shapes. In makestheincorporationofphysicallybasedconstraints
addition, we propose a new sequential ensemble data anaturalextensionoftheclassicalalgorithm.
assimilationalgorithm that enforces mass conservation It is useful to briefly distinguish the ensemble qua-
andmaintainsnonnegativitybyaddingconstraintstothe draticprogrammingapproachproposedherefromother
ensembleKalmanfilteringupdate. approachesthat share some of its features. Thereview
WecanviewtheclassicalKalmanupdateatanygiven article of Simon (2010) gives an overview of various
time as either an unconstrained regularized minimum methodsforincorporatingconstraintsintotheclassical
varianceestimatoror,ifwetakeaBayesianperspective, Kalman filter, including a version of quadratic pro-
as a method for generating the maximum a posteriori gramming.Theseclassicalmethodsareabletomaintain
(MAP) estimate when the a posteriori probability is mass conservation through the filter update but not
Gaussian.Ineithercase,theupdaterequiresthesolution duringtheforecastifthesystemdynamicsarenonlinear.
of an unconstrained optimization problem. When the Ourquadraticprogrammingapproachusesanensemble
measurement operator is linear the problem objective forecastthatisabletoconservemassandnonnegativity
functiondependsquadraticallyontheanalysis(whichis through the forecast step for each ensemble member,
thedecisionvariabletobedetermined).Inthiscasethe even for nonlinear problems, if the forecast model is
unconstrained optimization problem has a closed form properlyformulated.
solution given by the classical Kalman filter update Anotherensembledataassimilationtechniqueknown
equation. asrandomizedmaximumlikelihood(RML)alsosolves
IftheKalmanupdatedoesnotsatisfyphysicallybased an ensemble of optimization problems (Gu and Oliver
massconservationornonnegativityconditions,itisrea- 2007; Emerick and Reynolds 2013). In this case each
sonabletoenforcetheseconditionsbyaddingappropri- problem minimizes the batch mean-squared measure-
ate constraints to the original unconstrained problem mentmisfitcomputedoverallmeasurementtimes(per-
(Simon and Simon 2005). When the constraints are haps with an additional quadratic regularization term)
linear equalities and/or inequalities and the objective foraparticularreplicate.Theforecastandobservation
function Hessian is positive definite the resulting con- modelsareformulatedasnonlinearequalityconstraints
strained optimization problem is a convex quadratic and are incorporated into each optimization problem
programwithauniqueglobalminimum.Itisimportant through a set of derived objective function gradients.
toemphasizethatthisconstrainedoptimizationproblem Theproblemsolutionisobtainedwithanunconstrained
isaquadraticprogrameveniftheforecastmodelisnon- nonlinear programming procedure. Our approach uses
linear,solongastheconstraintsandobservationoperator adifferentobjectivefunctionateachmeasurementtime
arelinear. as well as for each ensemble member since it is formu-
It is possible to apply similar concepts to ensemble latedasasequenceofstaticupdatesratherthanasabatch
filtering problems, where we can obtain each member algorithm. This makes itpossibletoformulate the opti-
of the analysis ensemble by solving a replicate-specific mizationproblemasanefficientquadraticprogramming
quadraticprogrammingproblem,replacingtheforecast problem that readily accommodates inequality con-
mean with one of the forecast ensemble members and straints. It is also compatible with the time-recursive
adding random measurement errors to the actual ob- structureoftheclassicalensembleKalmanfilter.
servations.Thisprocedureisanalogoustotheensemble Other options for incorporating ensemble informa-
Kalman filter formulation proposed by Burgers et al. tionincludeanumberofdifferentensemblevariational
(1998). orhybriddataassimilationalgorithms(see,e.g.,Hamill
InourextensionoftheBurgersetal.(1998)ensemble andSnyder2000;Lorenc2003;Buehner2005;Zupanski
Kalman update we include nonnegativity constraints 2005;Wangetal.2007b,2008;Wang2010,2011;Isaksen
whencomputingthereplicatesoftheanalysisensemble. et al. 2010; Bonavita et al. 2012). These generally use
This ensures that the ensemble members are all physi- a forecastensemble to constructthehybridcovariance
cally plausible, making it more likely that sample sta- neededforavariationalupdate.Thedecisionvariables
tistics,suchasthecovarianceofthisensemble,arealso in the optimization problem can include the analysis
physically realistic. From a Bayesian perspective, the mean(Wangetal.2008;Wang2010,2011)orindividual
nonnegativity constraints provide additional prior in- ensemble members (Hamill and Snyder 2000; Isaksen
formation that is not included in the classical formula- etal.2010;Bonavitaetal.2012).Additionalinequalityor
tion of the ensemble filtering problem. Consequently, equality constraints such as those used in our quadratic
the analysis replicates are no longer Gaussian but are programmingapproacharetypicallynotincludedinthese
strictlynonnegative.OurformulationofensembleKalman hybrid methods. Despite these differences, our data

| 758 |     |     | MONTHLY | WEATHER |     | REVIEW |     |     |     |     |     | VOLUME142 |
| --- | --- | --- | ------- | ------- | --- | ------ | --- | --- | --- | --- | --- | --------- |
assimilation procedure shares important features with exactly conserves a discrete version of the total mass
| randomized | maximum likelihood |     | and ensemble | varia- | integral. |     |     |     |     |     |     |     |
| ---------- | ------------------ | --- | ------------ | ------ | --------- | --- | --- | --- | --- | --- | --- | --- |
tional methods (Hamill and Snyder 2000; Zupanski Inensembledataassimilationwetypicallyworkwith
2005)anditispossibletoimaginevariantsthatcombine anensembleofspatiallyandtemporallydiscretizedstate
aspectsofallthreeapproaches. n-vectorsw thatapproximaterealizationsofwatthen
k
In this paper we compare our constrained Kalman grid points of a computational grid that covers the do-
filteringalgorithmtoanensembleKalmanfilter(EnKF; main D, evaluated at the time t . The ensemble mem-
k
Evensen2009;HoutekamerandMitchell1998;Burgers bers are updated to incorporate information from
et al. 1998). Section 2 provides background and con- observationscollectedat specifiedmeasurementtimes.
siders mass conservation and sign preservation for en- In sequential assimilation algorithms, such as the en-
sembleKalmanfilters.Section3describestwonumerical semble Kalman filter, it is convenient to separate the
examples that illustrate the consequences of mass bal- assimilation process into two steps, carried out at each
anceerrorsinthisclassoffilters,usingresultsobtained measurement time: 1) a forecast step that uses a nu-
withtheEnKF.Thefirstexampleisimplementedboth merical model of Eq. (1) to propagate the analysis en-
with and without a log transform in order to explore semblefromthepreviousmeasurementtimeforwardto
the behavior of an anamorphosis-based approach for the current measurement time and 2) an analysis step
maintaining positivity. Section 4 introduces our con- thatcomputesanewanalysisensemblefromtheforecast
strained ensemble quadratic programming algorithm ensembleandcurrentmeasurements.Thefirstforecast
andsection5showshowthisalgorithmperformsonthe in this recursion is initialized with a set of specified
numericalexperimentsintroducedinsection3.Section6 random initial conditions and all subsequent forecasts
discussesbenefitsanddrawbacksoftheproposedalgo- areinitializedwiththemostrecentanalysisensemble.
rithmandidentifiessomeopenresearchissues. Thespecificoperationsusedtoderivetheanalysisen-
|     |     |     |     |     | semble  | at       | each | measurement |           | time depend |         | on the par- |
| --- | --- | --- | --- | --- | ------- | -------- | ---- | ----------- | --------- | ----------- | ------- | ----------- |
|     |     |     |     |     | ticular | updating |      | procedure   | selected. |             | Here we | consider    |
2. Problemformulation
theEnKFdescribedinEvensen(2009)andBurgersetal.
|     |     |     |     |     | (1998). | In  | the EnKF | update | step | the | analysis | ensemble |
| --- | --- | --- | --- | --- | ------- | --- | -------- | ------ | ---- | --- | -------- | -------- |
Considerascalarquantitywwhoseevolutionisgov-
a,iisobtainedbycombiningtheforecast(prior)
| erned by | the continuity | equation | with no sources | or  | memberw |     |     |     |     |     |     |     |
| -------- | -------------- | -------- | --------------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
k
|        |     |     |     |     | ensemble |     | member | wf ,i | with an | m vector | of  | perturbed |
| ------ | --- | --- | --- | --- | -------- | --- | ------ | ----- | ------- | -------- | --- | --------- |
| sinks: |     |     |     |     |          |     |        | k     |         | k        |     |           |
measurementswo,i,asdescribedbythefollowingupdate
k
| w   | 1$(cid:1)(vw)50, |     |     | (1) | equation: |     |     |     |     |     |     |     |
| --- | ---------------- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
t
)5w
w(x,t (x), for xinD, (2) w a,i5w f,i1K (wo ,i2ro 2H w f,i ), (5)
|     | 0 0 |     |     |     |     |     | k   | k   | k k | k   | k k |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
wherevisagivenvelocityfield,t istheinitialtime,and wherei51,...,N
|     |     |     | 0   |     |     |     |     | ens ,N | ens isthenumberofensemble |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ------------------------- | --- | --- | --- |
Disthespatialdomain,assumedeithercyclicortohave
|     |     |     |     |     | members, |     | and ro | is a | known | possibly | nonzero | mea- |
| --- | --- | --- | --- | --- | -------- | --- | ------ | ---- | ----- | -------- | ------- | ---- |
k
no mass flux through the boundaries. Then the total surement error mean. Following usual EnKF practice,
| integralofwoverDisconservedthroughtime: |     |     |     |     |      |           |     |             |     |        | wo,i |          |
| --------------------------------------- | --- | --- | --- | --- | ---- | --------- | --- | ----------- | --- | ------ | ---- | -------- |
|                                         |     |     |     |     | each | perturbed |     | measurement |     | vector | is   | a random |
k
|     | ð         | ð   |     |     | samplefromaspecifiedmultivariatenormalprobability |     |     |     |     |     |     |     |
| --- | --------- | --- | --- | --- | ------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|     | w(x,t)dx5 |     |     |     |                                                   |     |     |     |     |     |     | o   |
w (x)dx, (3) distribution with a mean equal to the m k vector w of
|                                |             |     | 0          |     |            |              |      |                                  |       |            |       | k      |
| ------------------------------ | ----------- | --- | ---------- | --- | ---------- | ------------ | ---- | -------------------------------- | ----- | ---------- | ----- | ------ |
|                                | D           | D   |            |     | actual     | measurements |      |                                  | and a | covariance | given | by the |
|                                |             |     |            |     | specifiedm |              | 3m   | observationerrorcovariancematrix |       |            |       |        |
| andifhidenotesexpectation,then |             |     |            |     |            |              | k    | k                                |       |            |       |        |
|                                |             |     |            |     | R          |              | nK   |                                  |       |            |       |        |
|                                |             |     |            |     | .Thegai    |              |      | is givenby                       |       |            |       |        |
|                                |             |     |            |     | k          |              | k    |                                  |       |            |       |        |
|                                | ð           | ð   |            |     |            |              |      |                                  |       |            |       |        |
|                                | hw(x,t)idx5 |     | hw (x)idx. |     |            |              |      |                                  |       |            | 21,   |        |
|                                |             |     |            | (4) |            |              | K 5P | fHT                              | (H P  | fHT 1R     | )     | (6)    |
|                                |             |     | 0          |     |            |              | k    | k k                              | k k   | k          | k     |        |
|                                | D           | D   |            |     |            |              |      |                                  |       |            |       |        |
Herethevalueoftheinitialstatew atanygivenloca- whereH isann3m observationmatrixandPf isthe
|     |     |     | 0   |     |     | k   |     | k   |     |     |     | k   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | 3   |     |     |     |     |     | wf. |     |
tion is random but we suppose that the total mass M n n forecast error covariance of The mean
k
oÐf the initial sÐtate is fixed and deterministic, so that w a51/N (cid:1)N e nswa ,ioftheanalysisensemble,calledthe
|            |          |     |     |     | k   | ens | i5 1 | k   |     |     |     |     |
| ---------- | -------- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
| hw (x)idx5 | (x)dx5M. |     |     |     |     |     |      |     |     |     |     |     |
0 w 0 Note that the spatial analysis,isoftenselectedasanestimateoftheuncertain
| D   | D   |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
distributionofmassattimesaftertheinitialtimewillbe state at t . When the new analysis ensemble at t is
|     |     |     |     |     |     |     | k   |     |     |     |     | k   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
random as a result of initial condition uncertainty. We computedonecycleofthefilterrecursioniscompleted
assume that we have access to a numerical model that andtheprocessrepeatsatt k11 .

FEBRUARY2014 JANJIC (cid:1) ET AL. 759
IntheEnKFtheforecasterrorcovarianceappearing Eq.(11)willdependonthegridofournumericalmodel
inEq.(6)iscalculatedasfollows: andthequadraturechosenforEq.(10).
We can define the total mass of each member in the
P k f 5 N en 1 s 21 N i (cid:1) 5 en 1 s [w k f,i2w k f ][w f k ,i2w k f ]T, (7) f M or k a e ,i c 5 as e t T a w n k a d ,i, a re n s a p ly e s c i t s iv e e n ly s . e I m n b a l p es pe a n s di M x k A f,i5 we eT sh w o k f w ,i t a h n a d t
both the EnKF and ETKF algorithms produce mass
where wf,i are the individual forecast ensemble mem- conservingcovariancesthatgivethesametotalmassM
k
bersfori51,...,N ,andwf istheforecastensemble foreachensemblememberthroughtheupdate.Thatis,
me O a t n he (i r .e v ., er w s k i f o 5 ns 1 o /N f e e t n n h s s e (cid:1) e N i n 5 e s 1 n e sw m k k f b ,i l ) e . Kalmanfilterupdate i e f T e w T k f w ,i k f 5 ,i5 eT M w k f f 5 or e e T a w ch k a,i f 5 or e e T ca w s k t a5 en M sem . blemember,then
include square root filters, which generate the analysis Nowsupposethatwisanonnegativescalar quantity
ensemblebyfirstcalculatingtheanalysisensemblemean such as humidity or the concentration of a chemical
andthenaddingarandomdeviationforeachreplicate. constituent. There is no guarantee that the analysis
These filters do not require the use of perturbed mea- mean or a given analysis replicate produced by an en-
surements.AnexampleistheensembletransformKalman semblefilterwillbenonnegativeeverywhere,evenwhen
filter(ETKF;Bishopetal.2001;Wangetal.2004,2007a; theforecastisnonnegativeeverywhereandtotalmassis
Hunt et al. 2007). Here we use the classical perturbed conserved.Infact,ensemblefiltersoftenconservemass
measurementEnKFforcomparisonwiththeensemble bycancelinglargepositivevalueswithnegativevalues.
quadraticprogrammingalgorithmintroducedinsection This is easily shown with examples such as those de-
4.ThisisconvenientbecausetheEnKFcanbeviewedas scribed in the next section. Various methods, such as
animportantspecialcaseofthequadraticprogramming truncationofnegativevaluestozeroorformulatingthe
algorithm. However, the discussion of mass conserva- update step in terms of log(w) can force nonnegativity
tion and nonnegativity that follows applies to all com- but theresultinganalysismeanandreplicatestypically
mon versions of the ensemble Kalman filter, including nolongerconservemass.Thus,itisfairlyeasytoobtain
boththeEnKFandtheETKF. either mass-conservative or nonnegative analyses but
FromEq.(4),werequirethatthecontinuousversion, much more difficult to obtain analyses that are both
wa(x,t )5hw(x,t)jwo, ...,woi of an analysis wa must mass conservative and nonnegative. The problem is il-
k 1 k k
satisfy lustratedbyexampleinsection3andapossiblesolution
ð ð ispresentedinsection4.
wa(x,t )dx5 hw (x)idx, (8)
k 0
D D 3. EnsembleKalmanfilterperformancefortwo
examples
andthattheanalysiserrorcovariancefunction,
We now consider two examples chosen to illustrate
Pa(x 1 ,x 2 ,t k ) how mass conservation and/or nonnegativity problems
[h[w(x ,t )2wa(x ,t )][w(x ,t )2wa(x ,t )]i, canarise duringthefilterupdatestep.These examples
1 k 1 k 2 k 2 k
focus on feature-oriented problems where ensemble
(9)
Kalmanfiltersmayhavedifficultygeneratingresultsthat
conservemassand/ormaintainthepropersign.
mustsatisfy
ð a. One-dimensionalstaticanalysiswithnon-Gaussian
Pa(x ,x ,t )dx 50, forall x . (10) backgroundandobservationerrors
1 2 k 1 2
D
In our first example the true feature is a static one-
dimensional hat (isosceles triangle) function (cf. with
Thelatterconditionreflectstherequirementthatevery
realizationofwa(x,t )mustconservetotalmass.Suchan thesmoothfunctionusedinLawsonandHansen2005)
k
ofunitheightandfivegridpointswideona1Dperiodic
analysiserrorcovarianceiscalled‘‘massconserving.’’In
thediscretecase,theanalysiserrorcovariancematrixPa domain. The state vector that describes this feature
k
consists of values defined at 40 uniformly spaced grid
ismassconservingif
points (see Fig. 1). The peak of the true feature is lo-
Pae50, (11) cated at grid point 20. In a virtual experiment we
k
generatenoisysyntheticobservationsofthetruestate
wheree5e n31 5[11...1]T.Theformofegivenhereis at a single time by summing the true (nonnegative)
chosenforsimplicity.Theexactformofthedefinitionin values at specified measurement locations and additive

760 MONTHLY WEATHER REVIEW VOLUME142
FIG.1.1Dstaticforecast/prior.Thetruestate(black),forecast/priormean(red),andforecast/
priorensemble(gray)areshown.Massoftrue,forecastmean,andeachforecastensemble
memberisequalto2.
lognormal random measurement errors (also nonnega- nonnegative features with sharp boundaries. Our pri-
tive),asfollows: mary interest here is in the filter’s ability to conserve
mass,maintainnonnegativity,andcapturetheshapeof
wo k 5Hw k 1ro k , (12) thetruetriangularfeature.
Withtheproblemsetupdescribedabovewefirstde-
where H 5 H is a time-invariant measurement matrix rive the analysis replicates using the traditional EnKF
k
that consists of appropriately located zeros and ones. described in Eq. (5). Figure 2 shows the true feature
The lognormal measurement error ro has a specified (blackline)andanalysismean(redline)andensemble
k
meanro (equalto0.02foreachelement)inthisexper- (light gray lines) generated by the EnKF when mea-
k
imentandadiagonalcovarianceR (variancevaluesare surements (green circles) aretaken at every other grid
k
equalto0.01).Themeasurementerrormeanisincluded point in the interval between locations 10 and 30. The
in the filter update expression, as indicated in Eq. (5). analysis and the ensemble replicates exhibit spurious
Thespatialconfigurationofthemeasurementsthatde- positive and negative lobes away from the true peak,
terminesHisdiscussedbelow. althoughthetotalmassisconservedbybothreplicates
Weassumethattheexactpositionofthetruetriangle and mean. The analysis ensemble replicates aregener-
peak is unknown. This uncertainty is reflected through allynotpositiveisoscelestriangles.Therelativelylarge
differences in the state vectors used to define the 50 anomalies shown in Fig. 2 appear to result from poor
forecast(orprior)ensemblemembers,eachbeingiden- interpolationofvaluestounmeasuredlocations.
tical to the true state except that the peak is located This effect is revealed in a different form in Fig. 3,
randomly,accordinglytoadiscreteuniformdistribution, where measurements are taken at every location over
overthegridpointsbetweenlocations10and30.Figure1 themore limited range from15 to 25. Inthis clustered
shows that the ensemble mean (red line) obtained by measurementcasepoorextrapolationyieldslargeanom-
averagingovertheforecastreplicates(lightgraylines)is alies outside the measured region. Figure 4 compares
nonnegativebutdoesnotpreservethetriangularshapeof thestandarddeviationoftheEnKFanalysisensemble
thetruefeature(blackline). to the root-mean-square error (RMSE) between the
Sinceneithertheforecastnormeasurementerrordis- analysisreplicatesandthetruestate,forthecasewith
tributions are normally distributed in this example the measurementgaps.Thiscomparisonindicatesthatthe
Kalmanfilteranalysisisnottheexactmeanoftheapos- analysisensemblegenerallycapturesthetruedegreeof
terioriprobabilitydistributionandtheanalysisreplicates variability,withsomeunderestimationatunmeasured
are not samples from this distribution. Consequently, locations.
fromaBayesianperspective,theensembleKalmanfilter TheproblemofmaintainingnonnegativityinaKal-
issuboptimalforthisproblem(SimonandBertino2009; man filter update lies in the underlying Gaussian as-
Bocquetetal.2010).Ensembleestimatorsarefrequently sumptions in Eqs. (5) and (A3) (Simon and Bertino
suboptimalinapplications,especiallythoseinvolving 2009;Bocquetetal.2010).Theseassumptionsarenot

FEBRUARY2014 JANJIC (cid:1) ET AL. 761
FIG.2.1DstaticanalysisresultsfortheEnKFwithmeasurementgaps.Thetruestate(black),
observations(green),analysisensemble(gray),andensemblemean(red)areshown.Massis
conserved by all analysis ensemble members and analysis mean, but there are significant
negativeanomalies.
applicableforestimationofastatethathasdiscontinu- where(cid:1)isasmallpositivenumberthatensuresafinite
ities,orforastatethatisnonnegative,orforproblems w~ valuewhenw 50andthesubscriptjreferstothe
kj kj
characterizedbyanerrorinthelocationofadisturbance jthscalarcomponentofw~ orw .Thistransformationis
k k
(Chen and Snyder 2007). There are several techniques an example of the anamorphosis approach taken by
formodifyingfilterstoenforcenonnegativity(Cohn1997; SimonandBertino(2009).Inourexperimentswetake
Lauvernet et al. 2009; Bocquet et al. 2010; Schneider (cid:1)510 23.ThelogtransformedEnKFworkswithavector
1984). One alternative is to use Gaussian anamorphosis w~o of transformed synthetic measurements with com-
k
(SimonandBertino2009),whichintroducesa nonlinear ponents w~o 5log(wo 1(cid:1)). The measurement equation
kj kj
changeofstatevariables,suchasalogtransformation, ofthelogtransformedEnKFassumesthatw~oisrelated
k
inordertomaketheanalysisstepmoreconsistentwith to the log transformed state w~ according to the fol-
k
Gaussianassumptions. lowingadditivemeasurementequation:
WenowconsideraversionoftheEnKF,formulated
in terms of the transformed state w~ kj 5log(w kj 1(cid:1)), w~o k 5Hw~ k 1~ro k , (13)
FIG.3.1DstaticanalysisresultsfortheEnKFwithclusteredmeasurements.Thetruestate
(black),observations(green),analysisensemble(gray),andensemblemean(red)areshown.
Mass is conserved by all analysis ensemble members and the analysis mean, but there are
significantnegativeanomalies.

| 762 |     |     | MONTHLY | WEATHER | REVIEW |     |     |     | VOLUME142 |
| --- | --- | --- | ------- | ------- | ------ | --- | --- | --- | --------- |
FIG.4.1DstaticanalysisresultsfortheEnKFwithmeasurementgaps.Comparisonofen-
semblestandarddeviation(solid)andRMSEbetweenanalysisensemblemembersandtrue
(circles). The EnKF variances are generally comparable to the RMSE, with some un-
derestimationatscatteredlocations.
where~ro is a vector of additive measurement errors in a uniform variance that can be adjusted to capture the
k
|              |            |        |                 | aggregate |     | effects of | measurement | error | on the log |
| ------------ | ---------- | ------ | --------------- | --------- | --- | ---------- | ----------- | ----- | ---------- |
| the observed | components | of the | log transformed | vari-     |     |            |             |       |            |
able w~ . This additive error equation for log trans- transformed measurements (Simon and Bertino 2009).
k
|     |     |     |     | The | need to | adjust these | measurement |     | error statistics |
| --- | --- | --- | --- | --- | ------- | ------------ | ----------- | --- | ---------------- |
formedvariablesisnotequivalenttotheadditiveerror
equationforuntransformedvariablesgiveninEq.(12) can be viewed as a limitation of the log transform ap-
but is required by the additive error assumption of proachsinceitisdifficulttoknowinadvancehowthey
shouldbeselected.
theEnKFifthestatesandmeasurementsareexpressed
as log transformed variables. Consequently, Eq. (13) ResultsforthelogtransformedEnKFwithmeasure-
|     |     |     |     | ment | gaps | are shown | in Figs. 5 | and 6. The | log trans- |
| --- | --- | --- | --- | ---- | ---- | --------- | ---------- | ---------- | ---------- |
shouldbeviewedasanalternativetoEq.(12).Thisal-
ternative is similar to the measurement error model formed filter is very sensitive to the variance specified
foritsassumedadditivemeasurementerror~ro
| describedbySimonandBertino(2009). |     |     |     |     |     |     |     |     | .InFig.5 |
| --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | -------- |
k
Theindividualelementsof~ro we have set thevariance of r~o equalto thevariance of
|     |     | areassumedtobemu- |     |     |     |     | k   |     |     |
| --- | --- | ----------------- | --- | --- | --- | --- | --- | --- | --- |
k
tually independent with a uniform mean of zero and the log of ro . This value is 1.81 for the experiments
k
FIG.5.1DstaticanalysisresultsforthelogtransformedEnKFwithmeasurementgapsand
additive log transformed measurement error variance set at the log of the additive un-
transformedsyntheticmeasurementerror.Thetruestate(black),observations(green),anal-
ysisensemble(gray),andensemblemean(red)areshown.Theanalysismeanmassis0.348,2.
Themassisnotconserved,buttheanalysismeanandallanalysisreplicatesarenonnegative.
Theanalysisdoesnotcapturethetriangularfeature.

FEBRUARY2014 JANJIC (cid:1) ET AL. 763
FIG.6.1DstaticanalysisresultsforthelogtransformedEnKFwithmeasurementgapsand
measurementerrorcovariancediagonalsetat0.1varianceofthelogmeasurementerror.The
truestate(black),observations(green),analysisensemble(gray),andensemblemean(red)are
shown.Theanalysismeanmassisequalto1.42,2isnotconserved,buttheanalysismeanand
allanalysisensemblemembersarenonnegative.Theensembleisgreatlyconstrainedbythe
measurementsandensemblevariabilityissmall.
describedhere.Ther~ovarianceusedtogenerateFig.6is The results for this simple one-dimensional example
k
0.181,one-tenthofthevalueusedinFig.5.Theanalysis showthedilemmaencounteredwithclassicalensemble
valuesinthehighermeasurementerrorvariancecaseof Kalmanfilteringforproblemswheremassconservation
Fig. 5 are small and the measurements have relatively and sign are both important. The classical EnKF con-
little impact. The mass of the analysis is 0.348, which servesmassiftheforecastsaremassconservativebutit
ismuchlowerthanthetruemassof2.Thelowermea- can produce unrealistic analyses (mean and ensemble)
surement error variance case shown in Fig. 6 is highly thatarenegative.Thelogtransformedfiltergivesnon-
constrained by the measurements, with minimal en- negativeanalysesbutdoesnotgenerallyconservemass.
semblespreadandananalysismassof1.42.Thisvalueis
b. Two-dimensionaldynamicanalysis
stillsignificantlylowerthanthetruemass.
In the limit of very low measurement error variance The previous example shows the behavior of the
the log transformed EnKF analysis ignores the fore- EnKF solution for only one measurement update. To
cast, giving a triangle with a smaller base and smaller estimate the effect of analysis errors through time and
totalmassthanthetrue.Themassconservationresults onforecasts,weperformasecondvirtualexperimentthat
are poorest for intermediate values of the measure- considerstwo-dimensionalsolid-bodyrotation(Tremback
ment error variance, when the analysis deviates from etal.1987;Janji(cid:1)cetal.2011).Inthisexperimentamoving
the forecast but fails to capture the shape of the true conecompletesafullclockwiserotationof2paboutthe
feature. Similar results are obtained for the clustered origin (domain center) every 48h. Synthetic observa-
measurement configuration, which is not shown here. tionsareassimilatedeveryquarterrevolution(4320time
Whenthemeasurementerrorrandomseedsarevaried steps)untilsevenforecast/analysiscyclesarecompleted
some of the analysis ensemble members can take on (time step 30241). The experiment is carried out on
positive values significantly higher than 1.0, even for auniformnumericalgridof101by101squarecells,each
small measurement error variances. Generally speak- ofsize8kmby8km.
ing,the log transform EnKFappearstobemarginally Theinitialensembleisspecifiedtobeasetofcones,
stable for this problem, requiring fine adjustments of eachwitharadiusof100kmatthebaseandaheightof
the measurement error variance to give reasonable 100 units. The true initial cone is centered at the grid
analysis results. In any case, although analysis ensem- pointwithindicesi533andj533.Thecentrallocation
ble members and the analysis are nonnegative every- ofeachconeinthe50-memberensembleisdescribedby
where,massisgenerallynotconserved. an angle and radius defined relative to the domain

| 764 |     |     |     | MONTHLY |     | WEATHER | REVIEW | VOLUME142 |
| --- | --- | --- | --- | ------- | --- | ------- | ------ | --------- |
FIG.7.Threemembersoftheinitial50-memberensemblegeneratedbyperturbingthelocation
ofthecenterofthecone.
origin. The angle is perturbed around the true cone preservedthroughtheEnKFanalysisstep.Althoughthe
angle by a random number normally distributed with totalmassisconserved,unrealisticnegativemassvalues
mean 0 and standard deviation of 0.5 radians. The dis- are obtained after the analysis. Figure 9 shows the
tanceoftheconefromthecenterofrotationisperturbed analysis and the three analysis ensemble members at
as well, with normally distributed random error with theendoftheexperiment(timestep30241)frombird’s-
mean 0 and standard deviation of 0.5km. The random eyeperspective.Theminimum,maximum,andRMSerror
angleandthedistancedefinethecenterofeachconein valuesoftheanalysisare211.2,98.4,and1.1,respectively.
theensemble.Theensembleofconesistransportedwith The analysis and each of the ensemble members show
pure advection by simply changing the angle of their spurious positive and unphysical negative values away
centersrelativetothedomainoriginattheappropriate from the cone structure. Negative values (depicted with
darkbluecontourlinesinFig.9)reach216.3intheen-
| rate. This | ensures | that | the solution | to  | the governing |     |     |     |
| ---------- | ------- | ---- | ------------ | --- | ------------- | --- | --- | --- |
equation given in Eq. (1) is exact, with no numerical semble. The ensemble members that have the lowest
dispersion or other numerical errors. Three of the en- (216.3)andthehighest(27.3)minimumvaluesareshown
semblemembersareshownattheinitialtimeinFig.7. in Fig. 9, together with an ensemble member with mini-
Thesyntheticobservationsareobtainedbyperturbing mumvalueof210.5.Thedifferencebetweenthechosen
the true solution with a small amount of log normally ensemblemembersisthelargestintheareaawayfrom
| distributed | noise | with | mean | 0.5 and | variance | 1. The |     |     |
| ----------- | ----- | ---- | ---- | ------- | -------- | ------ | --- | --- |
minimumobservationvalueis0.002.Inthisexperiment
theobservationoperatorH
k variesintime.Itusesevery
| 20th synthetic |                 | observation | at       | the locations | where | true     |     |     |
| -------------- | --------------- | ----------- | -------- | ------------- | ----- | -------- | --- | --- |
| cone would     | have            | values      | greater  | than zero.    | This  | corre-   |     |     |
| sponds         | to measurements |             | at 25    | grid points   | per   | analysis |     |     |
| time. The      | restriction     |             | of noisy | measurements  | to    | the re-  |     |     |
gionofthetrueconereflectsthefactthatmeasurements
| outside | this region | will | be small | compared | to the | cone |     |     |
| ------- | ----------- | ---- | -------- | -------- | ------ | ---- | --- | --- |
amplitudeandwouldnormallyberemovedbytruncat-
ingmeasurementsbelowanappropriatethreshold.
Theforecastmeanatthefirstupdatetimeiscomputed
| as an average |            | over the | ensemble | members,       | producing |         |     |     |
| ------------- | ---------- | -------- | -------- | -------------- | --------- | ------- | --- | --- |
| a much        | attenuated | field    | with     | a maximumvalue |           | of 46.7 |     |     |
andminimumvalueofzero(Fig.8).Notethat,although
everyensemblemembergeneratedattheinitialtimeis
aperfectconewiththedesiredproperties,thestructure
| of the cone | is  | not preserved |     | in the ensemble |     | average. |     |     |
| ----------- | --- | ------------- | --- | --------------- | --- | -------- | --- | --- |
Sincethemodelisexact,eachcopyoftheconerotates
| without | losing | its structure | or  | its minimum | and | maxi- |     |     |
| ------- | ------ | ------------- | --- | ----------- | --- | ----- | --- | --- |
FIG.8.Theforecastensemblemeanatthefirstmeasurementtime
mum values. However, the shape of the cone is not frombird’s-eyeperspective.

| FEBRUARY2014 |     |     | JANJIC | (cid:1) ET AL. |     |     | 765 |
| ------------ | --- | --- | ------ | -------------- | --- | --- | --- |
FIG.9.(topleft)Theanalysisattheendofthesolid-bodyrotationexperiment(timestep30241),obtainedwith
theEnKFalgorithmand50ensemblemembers.Ensemblemembersareshownasexamplesofreplicateswiththe
(topright)highestand(bottomleft)lowestminimumvalues.(bottomright)Anensemblememberwithaminimum
valuebetweenthetwoisdepicted.Contourlinesintherangefrom210to10areshowninstepsof1,andabove10in
stepsof10.
| the cone, | where spurious    | error structures | appear (see   |                   |             |                  |     |
| --------- | ----------------- | ---------------- | ------------- | ----------------- | ----------- | ---------------- | --- |
|           |                   |                  |               | wa,i5w f,i1argmin | 1 [dwiT(Pf) | 21dwi1fiTR21fi], |     |
| Fig. 9).  | The maximum value | of the true      | cone (100) is | k k               | 2           |                  |     |
dwi
slightlyunderestimatedintheensemblesincethemax-
(14)
imumoftheensemblemembersvariesbetween96.9and
| 100.5. Although | all ensemble | members show | the cone |     |     |     |     |
| --------------- | ------------ | ------------ | -------- | --- | --- | --- | --- |
structureintherightlocation,unphysicalnegativevalues where dwi5wa,i2wf,i isthe analysisincrement,which
k k
|     |     |     |     |     |     | fi5wo | ,i2H wa ,i2 |
| --- | --- | --- | --- | --- | --- | ----- | ----------- |
awayfromtheconearelarge.Bothpositiveandnegative serves as the decision variable, and k
|     |     |     |     | o5w o,i2H | f,i2H dwi2ro |     | k k |
| --- | --- | --- | --- | --------- | ------------ | --- | --- |
spuriousvaluesaffectalargeareaofthedomain. r w .NotethatPfisobtained
|     |     |     |     | k k | k k k | k   |     |
| --- | --- | --- | --- | --- | ----- | --- | --- |
fromtheforecastensemble,asindicatedinEq.(7).Also,
themeasurementsappearinginfiareperturbedasinEq.
4. Problemsolution
|     |     |     |     | (5).ThesolutionstotheN |     | optimizationproblemsde- |     |
| --- | --- | --- | --- | ---------------------- | --- | ----------------------- | --- |
ens
The update step of the ensemble Kalman filter de- finedinEq.(14)formtheanalysisensemble.Whenthere
scribedinBurgersetal.(1998)canbeposedastheso- arenoconstraintsinEqs.(5)and(6)giveaclosedform
lutiontoasetofregularizedleastsquaresoptimization solutiontotheensembleoptimizationprobleminEq.(14)
problems,oneproblemforeachmemberintheensem- (Zupanski2005;Wangetal.2007a).
ble. The problem associated with members i 5 1, ... , Our extension of this optimization formulation of
N attimet canbeexpressedusingthesamenotation the ensemble Kalman filter adds linear inequality con-
| ens | k   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
asinEqs.(5)and(6): straintsinordertoenforcenonnegativityintheupdate.

766 MONTHLY WEATHER REVIEW VOLUME142
The resulting constrained analysis step solves the fol- forecast ensemble members and the forecast ensemble
lowingquadraticprogrammingproblemforeachmem- mean.
beri51,...,N : We use the change of variables given in Eq. (17) to
ens
rewrite the constrained quadratic programming prob-
wa,i5w f,i1argmin 1 [dwiT(Pf) 21dwi1fiTR21fi]
lemintermsofhi:
k k dwi 2
(15) hi5 argmin 1 [hiThi1fiTR21fi], (19)
hi 2
subjecttothefollowingnonnegativityconstraint:
wherefi5wo,i2H wf,i2H Lhi2ro subjecttothefol-
k k k k k
lowingnonnegativityconstraint:
dwi$2w f,i . (16)
k
2Lhi#w f,i . (20)
k
Note that the inequality in Eq. (16) is equivalent to
w k a,i$0.IngeneraltheconstrainedsolutiontoEq.(15) Theanalysisensemblecanbederivedfromthesolution
cannotbeexpressedinclosedformbutmustbederived toEq.(19):
numerically.
The quadratic programming objective given above wa,i5w f,i1dwi5w f,i1Lhi. (21)
depends on the inverse of the sample covariance Pf, k k k
whichissingularwhenN 21,nand/ortheforecast
ens Theanalysisensembleanditsmeanalllieintheforecast
covarianceismassconserving.Thelow rankofPfal-
ensemblesubspacesincewf,ianddwilieinthisspaceby
lows us to transform the optimization problem by re- k
construction(seeappendixB).
ducingthenumberofdecisionvariablestor5Rank(Pf),
Once the analysis ensemble is calculated using
whichisnolargerthanN 21.AppendixBshowsthat
ens Eq. (21), it is propagated with the forecast model to
thequadraticprogrammingsolutionconservesmassif
obtain the new forecast ensemble, as in the classical
the forecast covariance is mass conservative and the
unconstrained ensemble Kalman filter. For easy refer-
decision variable dwi is chosen to lie in the r di-
ence, we call this ensemble data assimilation method
mensionalsubspacespannedbytheforecastensemble.
QPEns. The structure of the QPEns algorithm insures
Fortheunconstrainedcasethissolutionduplicatesthe
that the analysis and each member of the analysis en-
closedformEnKFsolutiongiveninEq.(5).
semble will have the desired mass conservation and
Ifdwiliesintheforecastensemblesubspaceitcanbe
positivity properties if the forecast ensemble is mass
expressed in terms of a r-dimensional transformed de-
conservative.
cisionvariablehiasfollows:
There are a number of QP algorithms available to
computetheoptimumforEqs.(19)–(20).Forexample,
dwi5Lhi, (17) theactive-setmethodcanbeviewedasanextensionof
thetraditionalEnKFanalysis.Thefirstiterationstarts
where the columns of the n 3 r dimensional matrix with an unconstrained optimization. If this solution
Lformabasisfortheforecastensemblesubspaceand satisfies all constraints, then the optimum is found.
the elements of hi can be viewed as the weights in If not, more iterations will follow, where in each it-
alinearcombinationofthebasisvectors.ThenPfcan eration some inequality constraints are converted to
be written in terms of the r 3 r dimensional covari- equalityconstraints(i.e.,madeactive)orremovedas
anceQofh: equalityconstraints(i.e.,madeinactive).Thenumber
of iterations depends on the problem at hand. For
the experiments in section 5a, we found that 10 iter-
Pf 5LQLT. (18)
ationsaresufficientonaverage.Formanyapplications,
obtainingtheensembleforecastwiththeforecastmodel
Since there is flexibility in defining L we select it to will dominate the computations, so the additional
satisfy the requirement that Pf 5 LLT, so that Q is the effortrequiredbytheQPEnsoptimizationwilllikely
r-dimensionalidentitymatrixandListhematrixsquare be affordable. There is much potential in future re-
root of Pf. This square root may be computed using search for developing more efficient optimization pro-
a singular value decomposition of the matrix whose cedures that exploit the special structure of the QPEns
columnsarethedifferencesbetweenthevectorsofthe problem.

FEBRUARY2014 JANJIC (cid:1) ET AL. 767
FIG.10.1DstaticanalysisresultsforQPwithpositivityconstraintandnominalassumed
measurementerrorvariance0.01.Truestate(black),observations(green),analysisensemble
(gray),andanalysisensemblemean(red).Theanalysisensemblemembersandtheirmean
conservemassandarealwaysnonnegative.Theanalysismeanunderestimatestrueatthepeak
inordertoconservetotalmasssincetheensemblemembersandmeanbothincludesomemass
intheregionwherethetruestateiszero.
5. Quadraticprogrammingperformancefortwo obtained for the same problem considered in Fig. 10
examples withthemeasurementerrorvarianceusedintheQPEns
algorithm reduced to one-quarter of the actual value
a. One-dimensionalstaticanalysiswithnon-Gaussian
(i.e.,from0.01to0.0025).Inthiscase,themeasurements
backgroundandobservationerrors
have more influence and the analysis mean and all the
This section considers the static one-dimensional ensemble members are very close to the true values.
problem discussed in section 3 when the analysis en- This behavior reflects the fact that, for this particular
semble is derived with the ensemble quadratic pro- problem, the low measurement error covariance qua-
grammingalgorithm(QPEns).Allresultswereobtained draticprogrammingobjectivesareminimizedwhenthe
withanactivesetMatlabquadraticprogrammingroutine. values at the peak and the two nearest measurement
Figure 10 shows the true state (black) and the analysis locations are as close as possible to the corresponding
mean(redline)andensemble(lightgraylines)generated measurements. Mass conservation and nonnegativity
by QPEns for the measurements already considered in canonlybesatisfiedifthevaluesatpointsfartherfrom
Fig.2(greencircles).Inthiscasethemeasurementerror the peak are all close to zero. It is interesting that the
varianceusedintheQPEnsissetequaltothevarianceof EnKF still gives significant negative values (not shown
theadditivelognormalsyntheticmeasurements,without here) for the low measurement error variance case. In
any adjustment. For our computational experiment the this example the nonnegativity constraint that distin-
meanandvarianceofthelognormalmeasurementerrors guishes the QPEns algorithm has an important impact
are0.02and0.01,respectively.Thesearethesamevalues onoverallaccuracyaswellassign.
used to generate the untransformed EnKF results pre- Figure12comparestheQPEnsstandarddeviationof
sented in section 3. The resulting QPEns analysis mean theanalysisensembletotheRMSEbetweentheanalysis
andensembleallconservemassandarenonnegativeev- ensemble and the true state, for the nominal specified
erywhere. Some of ensemblememberstakeon nonzero measurementerrorvariancevalue.Theanalysisensem-
values inregions where the true fieldis zero, leading to ble variances are generally comparable to the RMSE,
nonzeroanalysisvaluesintheseregions.Asaresult,the with some underestimation at a few locations near the
analysis mass near the true peak needs to decrease in true peak. Note that the RMSE values for QPEns are
ordertomaintainthecorrecttotalanalysismass(i.e.,the significantlylowerthantheEnKFvaluesplottedinFig.4,
areasundertheredandblackcurvesneedtobethesame). indicatingabettermatchtothetruefeature.
TheQPEnsresultsaresensitivetothespecifiedmea- Theresultsshownaboveindicatethattheconstrained
surementerrorcovarianceR.Figure11showstheresults QPEns algorithm provides a major improvement in

768 MONTHLY WEATHER REVIEW VOLUME142
FIG.11.1DstaticanalysisresultsforQPEnswithpositivityconstraintandloweredassumed
measurementerrorvariance(0.0025).Truestate(black),observations(green),analysisen-
semble (gray), and analysis ensemble mean (red). The analysis ensemble and their mean
conservemassandarealwaysnonnegative.Theanalysismeanandensemblemembersarevery
closetothetruevalues.
accuracy and physical realism over either an un- experiment are summarized in Fig. 13. The QPEns al-
transformed orlogtransformedEnKF,atleastforthe gorithm is able to recover the cone structure, with
problem we have considered. The QPEns conserves amaximumvalueof94.9andRMSEof0.4attheendof
mass, gives nonnegative values, and provides an accu- theexperiment(cf.Fig.9).AsinFig.9weshowanex-
ratedescriptionofthetruefeatureofinterest. ample of three ensemble members. Since the result of
the QPEns cannot be negative, we show the ensemble
b. Two-dimensionaldynamicanalysis
memberswithlowestandhighestmaximumvalues,and
In this section we use the QPEns algorithm to solve one with the maximum value in between. Maximum
thetwo-dimensionaldynamicdataassimilationproblem valuesofensemblemembersvaryintherangebetween
introduced in section 3b. For implementation of the 56.6 and 98.5. One of the depicted ensemble member
QPEns algorithm in this example, we constructed the (Fig.13,bottom-leftpanel)almostperfectlyrepresents
perturbedobservationsaswo1ro,i,wherero,iisavector thetrueconestructurewiththemaximumvalueof98.5.
k k k
normally distributed N(0, R ) and R is a diagonal Theensemblememberwiththelowestmaximumvalue
k k
matrix with 12 on the diagonal. The results of this differs from the true cone, with the errors primarily
FIG. 12. 1D static analysis results for the QPEns with positivity constraint and nominal
measurementerrorvariance.Comparisonofensemblestandarddeviation(solid)andRMSE
betweenanalysisensemblemembersandtrue(circles).TheQPEnsvariancesaregenerally
comparabletotheRMSE,withsomeunderestimationatafewlocationsnearthetruepeak.
RMSEvaluesfortheQPEnsaresignificantlylowerthanfortheEnKF(cf.Fig.4).

FEBRUARY2014 JANJIC (cid:1) ET AL. 769
FIG.13.(topleft)Theanalysisattheendofthesolid-bodyrotationexperiment(timestep30241),obtainedwith
the QPEns algorithm. Ensemble members are shown as examples of replicates with the (top right) lowest and
(bottomleft)highestmaximumvalues.(bottomright)Anensemblememberwithmaximumvaluebetweenthetwois
depicted.Contourlinesintherangefrom210to10areshowninstepsof1,andabove10instepsof10.
localizedaroundtheconeintherangefrom0to10.The todealwithsomephysicalrequirements,suchasmass
thirdensemblemembershowninFig.13hasamaximum conservation, through proper construction of the
value in between the lowest and highest. This member forecasterrorcovarianceandthesubsequentupdate.
hasaclearerconestructurethantheonewiththelowest Butthisdoesnotgenerallyinsurethatanalysisresults
maximalvaluebutpositiveerrorsarestillpresentaround are nonnegative. Conversely, it is possible to impose
the cone. In all cases, the analysis ensemble members nonnegativity by using transform methods such as
havethesamemassasthetrueconeandarenonnegative, anamorphosis, but these methods do not necessarily
resultinginamoreaccurateanalysismeanthanthetra- conserve mass. If the classical unconstrained ensem-
ditionalEnKF. bleKalmanfilterupdateisappropriatelyconstrained
itispossibletoconservemassandalsotomaintainthe
correctsign.
6. Discussionandconclusions
Whenmeasurementsarelinearlyrelatedtothestate,
Inthispaperweproposeusingconstraintstoenforce theensembleKalmanfilterupdatecanbeposedasaset
massconservation,nonnegativity,andotherphysicalre- ofunconstrainedquadraticprogrammingproblems,one
quirements in an ensemble Kalman filter update. Fore- foreachreplicate.Thesolutionstotheseunconstrained
castmeansandcovariancesconveyusefulbutsometimes problems can be expressed in closed form. The qua-
incompleteinformationaboutthephysicalrequirements dratic programming structure of the problem is main-
imposed by conservation laws. As a result, ensemble tained if linear equality and inequality constraints are
Kalman filter updates that rely only on these moments added,butthesolutionsmustgenerallybeobtainedfrom
andscatterednoisymeasurementscanproduceunphysical a numerical optimization procedure rather than from
analysesandanalysisensemblemembers.Itispossible aclosedformexpression.Fortunately,manyimportant

770 MONTHLY WEATHER REVIEW VOLUME142
physical constraints, including mass conservation and could require substantially greater computational
nonnegativity, are linear and fit into a quadratic pro- effort than the standard closed form ensemble Kalman
gramming framework. This makes it convenient to add filter update, especially for spatially distributed prob-
constraints to existing sequential data assimilation algo- lems with many degrees of freedom. However, the
rithmsbasedonensembleKalmanfilters.Thequadratic relative increase in overall computational effort may
programming formulation has a number of important not be significant because in many high-dimensional
advantages, including the availability of very efficient ensemble filtering problems computational effort
solutionalgorithmsandtheguaranteethattheproblem isdominatedbytheforecastratherthantheanalysis
hasauniqueminimumforlinearobservationoperators step. Larger problems will have to be investigated
whentheHessianofthequadraticobjectivefunctionis before we can assess the overall impact of solving a
positivedefinite. quadratic programming problem for every analysis
Thebenefits of includingconstraints to enforce non- ensemble member. It may be possible to reduce com-
negativity are apparent in the results obtained in our putational effort by taking advantage of the fact that
two synthetic experiments. In both cases, ensemble quadratic programming solutions for the different en-
quadraticprogrammingcapturestheshapeandmassof semblememberstendtobeclusteredaroundacommon
adistinctivespatialfeaturethroughafilterupdatewith mean.Also,thedifferentquadraticprogrammingsolu-
noisy measurements. The quadratic programming ap- tions required in the analysis step can be computed in
proach works much better than a classical ensemble parallel.
Kalmanfilter,whichgivesnegativeestimateseventhough Our quadratic programming approach for including
all measurements and forecasts are nonnegative. The constraints in an ensemble Kalman filter is related to
classical EnKF conserves total mass by generating in- other ensemble data assimilation methods including
flated positive masses in some locations in order to hybrid variational methods and randomized maximum
cancelnegativemassesgeneratedinotherlocations.The likelihood. These various approaches are complemen-
logtransformedEnKFisabletomaintainnonnegativity taryanditislikelythattheycouldbecombinedinvar-
but does not generally conserve mass and requires ad- iousways.Thedistinctiveaspectsofourapproacharean
justmentofitsmeasurementerrorcovarianceinorderto emphasis on the need to include physical constraints
obtainreasonableensemblemembersandtocapturethe duringtheupdateandaformulationthattakesadvantage
approximateshapeofthetruefeature. ofthecomputationalbenefitsofquadraticprogramming.
Thequadraticprogrammingapproachdescribedhere Together,theseprovideapracticalandeffectivewayto
has some limitations that are important to note. It is ensurethatdataassimilationresultssatisfyfundamental
appropriatewhentheobservationoperatorislinearand physicalrequirements.
when all constraints included in the update are linear.
The forecast model can be nonlinear, as in other en- Acknowledgments.TijanaJanji(cid:1)cisgratefultotheMax
semblefilteringmethodsthatcomputeforecaststatistics Kade foundation for providing partial support for this
bypropagatingensemblewithnonlineardynamicmodels. studyandtoHans-ErtelCentreforWeatherResearch.
The basic concept of constraining the Kalman filter This research network of universities, research in-
update can be extended to accommodate nonlinear stitutes, and the Deutscher Wetterdienst is funded by
measurement operators and constraints. However, the the BMVBS (Federal Ministry of Transport, Building
optimization must then be performed with a more ex- and Urban Development). Stephen E. Cohn gratefully
pensive nonlinear programming algorithm and there is acknowledgesthe supportof the NASAModeling and
no longer a guarantee of a unique minimum. It is pos- Analysis Program, provided through the Global Mod-
siblethatthequadraticprogrammingformulationadop- elingandAssimilationOfficecorefunding.
ted here could be retained for nonlinear measurement
operators if the objective function to be minimized is APPENDIXA
expressedintermsoftheanalysiserrorcovariancerather
than the forecast and observation error covariances
MassConservationinEnsembleKalmanFilters
(Zupanski 2005). Linear equality and inequality con-
straintscouldthenbeincludedasdescribedinsection4. InensembleKalmanfiltersthesampleforecasterror
As mentioned above, the ensemble quadratic pro- covariancematrixinEq.(7)isderivedfromanensemble
gramming approach requires numerical solution of a ofstatesproducedbyintegrationofanumericalmodel.
different quadratic programming problem at every Many numerical integration schemes can conserve the
analysis time, for every ensemble member. This is not total(global)massoftracers(e.g.,Schneider1984;Lin
a significant limitation for our simple examples but it andRood1997).Eachreplicateinaforecastensemble

FEBRUARY2014 JANJIC (cid:1) ET AL. 771
computed with a conservative scheme conserves total mass conserving if the forecast ensemble members
massandthesamplecovariancederivedfromthefore- conserve mass or, equivalently, if the forecast co-
cast ensemble is mass conserving. That is, eTwf,i5M varianceismassconserving.Forthisderivationwemade
k
for each ensemble member and the mean wf over any noassumptionsonlinearityofthemodeldynamics.The
k
numberofensemblemembershasthesamemassM,so dynamics can be nonlinear as long as the numerical
eT(wf,i2wf)50foralliandEq.(7)giveseTPf50. discretizationschemeconservesmass.
k k k
SinceeTPf50,Eq.(6)giveseTK 50anditfollows The proof that the analysis error covariance is mass
k k
from Eq. (5) that eTwa,i5eTwf,i5M for the classical conservingiftheforecasterrorcovarianceismasscon-
k k
EnKF. Therefore, the analysis ensemble and analysis serving is applicable to any mass conserving forecast
meanoftheEnKFallconservemassiftheforecasten- error covariance, not only those derived from an en-
semble members conserve mass or, equivalently, if the semble. Another example of a covariance formulation
forecastcovarianceismassconserving.Inthis casethe thatwouldconservemassisoneobtainedbyeigenvalue
EnKFanalysiscovarianceisalsomassconserving.This decomposition on a sample that has a constant spatial
covariancecanbeexpressed,foranyK ,as integral, since then e would be an eigenvector corre-
k
sponding to a zero eigenvalue of the covariance matrix
Pa5(I2K H )Pf (I2K H )T1K R KT. (A1) computed from the sample, and, therefore, would be
k k k k k k k k k
orthogonaltotheothereigenvectorsthatarepartofthe
Since Pf is mass conserving and the gain K satisfies low-rankmodeledcovariance.Sincethisisausualtech-
k k
eTK 50,thenfromEq.(A1)wehavethateTPa50,so niqueforinitializingensemblesquarerootKalmanfilter
k k
Pa ismassconserving. algorithms,weassumethatwestartinitiallywithamass
k
SimilarreasoningappliestotheETKF.Inthiscasethe conserving covariance matrix. Note that if the forecast
analysismeaniscomputeddirectlyfrom errorcovarianceismodeledinsuchawaythatallitsel-
ements are positive [Gaussian, second order autore-
wa5w f 1K (wo2ro2H w f ). (A2) gressive(SOAR),thirdorderautoregressive(TOAR)]or
k k k k k k k nonnegative,then itcannot be mass conserving, since e
cannot be a null vector of a matrix with all positive
Consequently, it follows that eTwa5eTwf. This in-
k k elements. Similarly, if localization is applied to the
dicatesthattheETKFanalysisismassconservingifthe
ensemble-derived forecast error covariance through a
forecastmodelconservesmass.
Schurmultiplication,thenthemasswillnotbeconserved.
TheETKFgeneratesitsanalysisensembleasfollows:
qffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffi
APPENDIXB
w a,i5wa1 N 21[WfT ] , (A3)
k k ens k k i
pffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffi MassConservativePropertiesoftheQPEnsAnalysis
whereWf51/ N 21[wf,12wf, ...,wf,Nens2wf]is
k ens k k k k
the n 3 N matrix of deviations of the forecast en- ThemassconservationpropertiesoftheQPEnsanal-
semblemem en b s ersfromtheirmean.WetaketheN 3 ysis are related to the properties of the r-dimensional
ens
N ens transformation matrix T k as in Wang et al. (2004, subspace spanned by the ensemble of N ens forecast en-
2007a)andHuntetal.(2007).Namely,ifC andD are semble members. This subspace is also spanned by the
the matrices of eigenvectors and correspon k ding ei k gen- ensemble of forecast deviations w k f,i2w k f, since the
values of the matrix (W k f)THT k R2 k 1H k W k f5C k D k (C k )T, mean w k f also lies in the same subspace as the forecast
respectively, then T 5C (I 1D ) 21=2CT is the ma- ensemblemembers.Theanalysisensembleproducedby
trix that transforms k devi k at N io en n s s of k foreca k st ensemble the QPEns algorithm or, equivalently, the analysis de-
members from the forecast mean into deviations of viations w k a,i2wa k , are constrained by construction to
alsolieintheforecastensemblesubspace[seeEq.(17)].
analysis ensemble members from the analysis mean.
Here,I denotestheN 3N identitymatrix. Sincetheanalysisdeviationslieinthesubspacespanned
N ens ens
ens bytheforecastdeviations,theymaybewrittenasalin-
The ETKF analysis error covariance can be shown to
be Pa5WfT TTWfT (Bishop et al. 2001; Wang et al. earcombinationofthefollowingform:
k k k k k
2007a).ItfollowsthattheETKFanalysiscovarianceismass
conserving since eTPa k 5eTWf k T k TT k W k fT and eTW k f50. wa,i2wa5 N (cid:1)ens a (w f,j2w f ), (B1)
Also,fromEq.(A3)wehaveeTw
k
a,i5eTw
k
a5M. k k j51 i,j k k
The above discussion indicates that the analysis en-
semble and analysis mean of both the EnKF and the wherethea ,i51,...,N andj51,...,N arethe
i,j ens ens
ETKFconservemassandtheiranalysiscovariancesare scalarcoefficientsofthelinearcombinationforreplicate

| 772             |     |                   |     | MONTHLY  |     | WEATHER   |     | REVIEW |     |     |     |     | VOLUME142 |     |
| --------------- | --- | ----------------- | --- | -------- | --- | --------- | --- | ------ | --- | --- | --- | --- | --------- | --- |
| i. This implies |     | that the analysis |     | ensemble | is  | mass con- |     |        |     |     |     |     |           |     |
——,2010:Theprincipleofenergeticconsistencyindataassimi-
servative if the forecast ensemble is mass conservative lation. Data Assimilation—Making Sense of Observations,
since W. Lahoz, R. Swinbank, and B. Khattatov, Eds., Springer-
Verlag,145–223.
Emerick,A.A.,andA.Reynolds,2013:Ensemblesmootherwith
N
eT(wa,i2wa)5eT (cid:1)ens a f,j2w f multipledataassimilation.Comput.Geosci.,55,3–15.
|     |     |     |     | (w  | )   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
k k i,j k k Evensen,G.,2009:DataAssimilation:TheEnsembleKalmanFil-
j51
ter.Springer,308pp.
|     |     | N            |        |       |        |      | Gilleland,E.,D.A.Ahijevych,B.G.Brown,andE.E.Ebert,2010: |            |           |            |       |       |         |           |
| --- | --- | ------------ | ------ | ----- | ------ | ---- | ------------------------------------------------------- | ---------- | --------- | ---------- | ----- | ----- | ------- | --------- |
|     |     | 5 (cid:1)ens | a eT(w | f,j2w | f )50. |      |                                                         |            |           |            |       |       |         |           |
|     |     |              |        |       |        | (B2) |                                                         | Verifying  | forecasts | spatially. | Bull. | Amer. | Meteor. | Soc., 91, |
|     |     |              | i,j    | k     | k      |      |                                                         |            |           |            |       |       |         |           |
|     |     | j51          |        |       |        |      |                                                         | 1365–1373. |           |            |       |       |         |           |
Gu,Y.,andD.S.Oliver,2007:AniterativeensembleKalman
The final equality is a mathematical statement of the filterformultiphasefluidflowdataassimilation.SPEJ.,12,
| assumption | that | the forecast | ensemble |     | is mass | conser- |     | 438–446. |     |     |     |     |     |     |
| ---------- | ---- | ------------ | -------- | --- | ------- | ------- | --- | -------- | --- | --- | --- | --- | --- | --- |
vative. Note that this result applies to any quadratic Hamill,T.M.,andC.Snyder,2000:AhybridensembleKalman
|             |     |              |     |        |          |          |     | filter-3D | variational | analysis | scheme. | Mon. | Wea. Rev., | 128, |
| ----------- | --- | ------------ | --- | ------ | -------- | -------- | --- | --------- | ----------- | -------- | ------- | ---- | ---------- | ---- |
| programming |     | problem with | a   | vector | decision | variable |     |           |             |          |         |      |            |      |
2905–2919.
| that is constructed |     | to lie | in the | forecast | ensemble | sub- |          |     |        |        |              |     |              |       |
| ------------------- | --- | ------ | ------ | -------- | -------- | ---- | -------- | --- | ------ | ------ | ------------ | --- | ------------ | ----- |
|                     |     |        |        |          |          |      | Hoffman, | R.  | N., L. | Zheng, | J.-F. Louis, | and | C. Grassoti, | 1995: |
space,asisdoneinEq.(17). Distortionrepresentationofforecasterrors.Mon.Wea.Rev.,
123,2758–2770.
|     |     |     |     |     |     |     | Houtekamer, |     | P. L., | and H. L. | Mitchell, | 1998: | Data assimilation |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ------ | --------- | --------- | ----- | ----------------- | --- |
REFERENCES
usinganensembleKalmanfiltertechnique.Mon.Wea.Rev.,
126,796–811.
| Anderson, | J. L., | and S. L. Anderson, |     | 1999: | A Monte | Carlo im- |     |     |     |     |     |     |     |     |
| --------- | ------ | ------------------- | --- | ----- | ------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
Hunt,B.R.,E.J.Kostelich,andI.Szunyogh,2007:Efficientdata
| plementation |               | of the nonlinear |                | filtering | problem | to produce |     |              |     |                |     |          |       |          |
| ------------ | ------------- | ---------------- | -------------- | --------- | ------- | ---------- | --- | ------------ | --- | -------------- | --- | -------- | ----- | -------- |
|              |               |                  |                |           |         |            |     | assimilation | for | spatiotemporal |     | chaos: A | local | ensemble |
| ensemble     | assimilations |                  | and forecasts. | Mon.      | Wea.    | Rev., 127, |     |              |     |                |     |          |       |          |
transformKalmanfilter.PhysicaD,230,112–126.
2741–2758.
Arakawa, A., 1972: Design of the UCLA general circulation Isaksen, L., M. Bonavita, R. Buizza, M. Fisher, J. Haseler,
model.Tech.Rep.,DepartmentofMeteorology,Universityof M.Leutbecher,andL.Raynaud,2010:Ensembleof data
California,LosAngeles,Tech.Rep.7,116pp. assimilationsatECMWF.Tech.Rep.,ECMWFTech.Memo.
| ——, and | V. R. | Lamb, 1977: | Computational |     | design | of the basic |     | 636,48pp. |     |     |     |     |     |     |
| ------- | ----- | ----------- | ------------- | --- | ------ | ------------ | --- | --------- | --- | --- | --- | --- | --- | --- |
dynamicalprocessesoftheUCLAgeneralcirculationmodel. Jacobs, G. A., and H. E. Ngodock, 2003: The maintenance of
MethodsComput.Phys.,17,173–265. conservative physical laws within data assimilation systems.
Bishop,C.H.,B.J.Etherton,andS.Majumdar,2001:Adaptive Mon.Wea.Rev.,131,2595–2607.
Janji(cid:1)c,
samplingwiththeensembletransformKalmanfilter.PartI: Z., 1984: Non-linear advection schemes and energy cas-
Theoreticalaspects.Mon.Wea.Rev.,129,420–436. cade on semi-staggered grids. Mon. Wea. Rev., 112, 1234–
| Bocquet,M.,C.A.Pires,andL.Wu,2010:BeyondGaussiansta- |     |     |     |     |     |     |     | 1245. |     |     |     |     |     |     |
| ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
tisticalmodelingingeophysicaldataassimilation.Mon.Wea. ——, and R. Gall, 2012: Scientific documentation of the NCEP
Rev.,138,2997–3023. nonhydrostatic multiscale model on the B grid (NMMB).
Bonavita,M.,L.Isaksen,andE.Holm,2012:OntheuseofEDA Part1:Dynamics.Tech.Rep.NCAR/TN-4891STR,NCAR
| backgrounderrorvariancesintheECMWF4D-Var.Quart. |     |     |     |     |     |     |     | Tech.Note,80pp. |     |     |     |     |     |     |
| ----------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- |
J.Roy.Meteor.Soc.,138(667),1540–1559,doi:10.1002/qj.1899. ——,T.Janji(cid:1)c,andR.Vasi(cid:1)c,2011:Aclassofconservativefourth-
Brankart, J.-M., C.-E. Testut, P. Brasseur, and J. Verron, 2003: orderadvectionschemesandimpactofenhancedformalac-
Implementationofamultivariatedataassimilationschemefor curacy on extended-range forecasts. Mon. Wea. Rev., 139,
| isopycnic | coordinate | ocean | models: | Application |     | to a 1993– |     | 1556–1568. |     |     |     |     |     |     |
| --------- | ---------- | ----- | ------- | ----------- | --- | ---------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
1996 hindcast of the North Atlantic Ocean circulation. Lauvernet,C.,J.-M.Brankart,F.Castruccio,G.Broquet,P.Brasseur,
J.Geophys.Res.,108,3074,doi:10.1029/2001JC001198. andJ.Verron,2009:AtruncatedGaussianfilterfordataas-
Buehner, M., 2005: Ensemble-derived stationary and flow de- similationwithinequalityconstraints:Applicationtothehy-
drostaticstabilityconditioninoceanmodels.OceanModell.,
pendentbackgrounderrorcovariances:Evaluationinaquasi-
| operational |     | NWP setting. | Quart. | J. Roy. | Meteor. | Soc., 131, |     | 27,1–17. |     |     |     |     |     |     |
| ----------- | --- | ------------ | ------ | ------- | ------- | ---------- | --- | -------- | --- | --- | --- | --- | --- | --- |
1013–1043. Lawson,W.G.,andJ.A.Hansen,2005:Alignmenterrormodels
Burgers,G.,P.J.vanLeeuwen,andG.Evensen,1998:Analysis andensemble-baseddataassimilation.Mon.Wea.Rev.,133,
| schemeintheensembleKalmanfilter.Mon.Wea.Rev.,126, |     |     |     |     |     |     |     | 1687–1709. |     |     |     |     |     |     |
| ------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
1719–1724. Lin,S.-J.,andR.B.Rood,1996:Multidimensionalflux-formsemi-
Chen,Y.,andC.Snyder,2007:Assimilatingvortexpositionwithan Lagrangian transport schemes. Mon. Wea. Rev., 124, 2046–
| ensembleKalmanfilter.Mon.Wea.Rev.,135,1828–1845. |     |     |     |     |     |     |     | 2070. |     |     |     |     |     |     |
| ------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
Cohn,S.E.,1997:Anintroductiontoestimationtheory.J.Meteor. ——,and——,1997:Anexplicitflux-formsemi-Lagrangianshallow-
Soc.Japan,75,257–288. water model on the sphere. Quart. J. Roy. Meteor. Soc., 123,
| ——,2009:Energeticconsistencyandcouplingofthemeanand |     |     |     |     |     |     |     | 2477–2498. |     |     |     |     |     |     |
| --------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
covariancedynamics.HandbookofNumericalAnalysis,R.M. Liu,H.,andM.Xue,2006:Retrievalofmoisturefromslant-path
Temam and J. J. Tribbia, Eds., Vol. XIV, Computational watervaporobservationsofahypotheticalGPSnetworkusing
MethodsfortheAtmosphereandtheOceans,Elsevier,443– athree-dimensionalvariationalschemewithanisotropicback-
| 478. |     |     |     |     |     |     |     | grounderror.Mon.Wea.Rev.,134,933–949. |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | ------------------------------------- | --- | --- | --- | --- | --- | --- |

FEBRUARY2014 JANJIC (cid:1) ET AL. 773
——, ——, R. J. Purser, and D. F. Parrish, 2007: Retrieval of Smolarkiewicz, P. K., and L. G. Margolin, 1998: MPDATA: A
moisturefromsimulatedGPSslant-pathwatervaporobser- finite-difference solver for geophysical flows. J. Comput.
vationsusing3DVARwithanisotropicrecursivefilters.Mon. Phys.,140,459–480.
Wea.Rev.,135,1506–1521. Tremback,C.J.,J.Powell,W.R.Cotton,andR.A.Pielke,1987:
Lorenc,A.C.,2003:ThepotentialoftheensembleKalmanfilter Theforward-in-timeupstreamadvectionscheme:Extension
forNWP—Acomparisonwith4D-Var.Quart.J.Roy.Meteor. tohigherorders.Mon.Wea.Rev.,115,540–555.
Soc.,129,3183–3203. Wang,X.,2010:IncorporatingensemblecovarianceintheGrid-
Pan,M.,andE.F.Wood,2006:Dataassimilationforestimatingthe pointStatisticalInterpolation(GSI)variationalminimization:
terrestrialwaterbudgetusingaconstrainedensembleKalman
Amathematicalframework.Mon.Wea.Rev.,138,2990–2995.
filter.J.Hydrometeor.,7,534–547.
——,2011:ApplicationoftheWRFhybridETKF-3DVARdata
Riishøjgaard, L.-P., 1998: A direct way of specifying flow de-
assimilationsystemforhurricanetrackforecasts.Wea.Fore-
pendent background error correlations for meteorological
casting,26,868–884.
analysissystems.Tellus,50A,42–57.
——,C.H.Bishop,andS.J.Julier,2004:Whichisbetter,anen-
Sadourny,R., 1975: The dynamics of finite-difference models
semble of positive-negative pairs or a centered spherical
of the shallow-water equations. J. Atmos. Sci., 32, 680–
simplexensemble?Mon.Wea.Rev.,132,1590–1605.
689.
——,T. M.Hamill,J. S. Whitaker,andC.H.Bishop,2007a:A
Schneider, H. R., 1984: A numerical transport scheme which
comparison of hybrid ensemble transform Kalman filter–
avoidsnegativemixingratios.Mon.Wea.Rev.,112,1206–
optimuminterpolationandensemblesquarerootfilteranalysis
1217.
schemes.Mon.Wea.Rev.,135,1055–1076.
Simon,D.,2010:Kalmanfilteringwithstateconstraints:Asurvey
——, C. Snyder, and T. M. Hamill, 2007b: On the theoretical
oflinearandnonlinearalgorithms.IETControlTheoryAppl.
IET,4,1303–1318,doi:10.1049/iet-cta.2009.0032. equivalence of differently proposed ensemble–3DVAR hy-
——,andD.L.Simon,2005:Aircraftturbofanenginehealthes- bridanalysisschemes.Mon.Wea.Rev.,135,222–227.
timation using constrained Kalman filtering. J. Eng. Gas ——, D. Barker, C. Snyder, and T. M. Hamill, 2008: A hybrid
TurbinesPower,127,323–328. ETKF–3DVARdataassimilationschemefortheWRFmodel.
Simon, E., and L. Bertino, 2009: Application of the Gaussian PartI:Observingsystemsimulationexperiment.Mon.Wea.
anamorphosis to assimilation in a 3-D coupled physical- Rev.,136,5116–5131.
ecosystemmodeloftheNorthAtlanticwiththeEnKF:Atwin Zupanski,M., 2005: Maximum likelihoodensemblefilter: Theo-
experiment.OceanSci.,5,495–510,doi:10.5194/os-5-495-2009. reticalaspects.Mon.Wea.Rev.,133,1710–1726.