SafetyScience147(2022)105586
ContentslistsavailableatScienceDirect
SafetyScience
journalhomepage:www.elsevier.com/locate/safety
Bayesianinferencemethodstocalibratecrowddynamicsmodelsforsafety
applications
MarionGödela,b,∗,NikolaiBodec,∗∗,GertaKösterb,Hans-JoachimBungartza
aDepartmentofInformatics,TechnicalUniversityofMunich,Boltzmannstraße3,85748Garching,Germany
bDepartmentofComputerScienceandMathematics,MunichUniversityofAppliedSciences,Lothstraße64,80335München,Germany
cDepartmentofEngineeringMathematics,UniversityofBristol,AdaLovelaceBuilding,UniversityWalk,Bristol,BS81TW,UnitedKingdom
A R T I C L E I N F O A B S T R A C T
Keywords: Crowdsimulationisacrucialtooltoassessrisksandengineercrowdsafetyateventsandinbuiltinfrastructure.
Crowddynamics Simulations can be used for what-if studies, for real-time predictions, as well as to develop regulations for
Pedestriansafety crowdsafety.Areliablepredictionrequiresacarefullycalibratedmodel.Modelparametersareoftencalibrated
Modelcalibration aspointestimates,singleparametervaluesforwhichthemodelevaluationfitsgivendatabest.Incontrast,
Bayesianinference
Bayesian inference provides a full posterior distribution for the fitted parameters that includes the residual
Bottleneck
uncertaintyaftercalibration.Inthiswork,wecalibrateamicroscopicmodelandanemulatorderivedfroma
Safetyengineering
microscopic model for crowd dynamics using point estimates and Approximate Bayesian Computation. We
calibrate on data measuring the flow through a key scenario of crowd safety: a bottleneck. We vary the
bottleneckwidthanddemonstrateviathreecasestudiestheadvantagesandshortcomingsofthetwocalibration
techniques. In a case with a unimodal posterior, both methods yield similar results. However, one safety-
relevantcasestudy,thatmimicsthedynamicsofevacuatingpeoplesqueezingthroughanopening,exhibits
afaster-is-slowerdynamicwheremultiplefree-flowspeedsleadtothesameflow.Inthiscase,onlyBayesian
inference reveals the true bimodal shape of the posterior distribution. For multidimensional calibration, we
illustratethatBayesianinferenceallowsaccuratecalibrationbydescribingparameterrelations.Weconclude
that, in practice, point estimation often seems sufficient, but Bayesian inference methods are necessary to
captureimportantstructuralinformationabouttheuncertainparameters,andthusthephysicsofsafety.
1. Introduction to automated alignment using quantitative simulation results. For au-
tomated calibration, point estimates such as maximum likelihood es-
Microscopiccrowdsimulationsareacommontooltoevaluateevac- timatesareacommonapproachinpedestriandynamics(Daamenand
uation concepts for new buildings, check safety concepts for events Hoogendoorn,2012;HoogendoornandDaamen,2006,2007;Koetal.,
or increase comfort and capacities in infrastructure. For a reliable 2013; Lovreglio et al., 2015). While point estimates are easy to im-
prediction,carefulcalibrationofthemodelparametersisessential.We plement and relatively cheap to evaluate, one drawback is that they
understandcalibrationastheprocessofadjustingmodelparametersso provide,bydefinition,asingleparameterestimate.Whenaparameter
thatapredefinedsimulationoutcomematchesobserveddata.Sincethe is influential, even relatively small changes of the parameter value
readersofthismanuscriptmayhavediversebackgrounds,weinclude likely have a significant impact on the quantity of interest. If we
ashortglossaryofkeytermsusedinthismanuscriptinTable1. use a point estimate for such a parameter for our subsequent studies,
neglectingtheuncertaintyintheresultofthecalibration,theresultsof
1.1. Motivation ourstudiesmayappearmorecertainthantheyare.
We propose to apply Bayesian inference methods that provide a
Often,parametersthatcannotbemeasureddirectlyarecalibrated. full posterior distribution of the uncertain parameters instead. While
Calibration can be performed in different ways, from manual adjust- Bayesianinferencemethodsarecomputationallymorecostlythanmost
ment by visual comparison of simulation outcomes and observations point estimates, the posterior comprises uncertainty about the data
∗ Correspondingauthorat:DepartmentofComputerScienceandMathematics,MunichUniversityofAppliedSciences,Lothstraße64,80335München,Germany.
∗∗ Correspondingauthor.
E-mailaddresses: marion.goedel@hm.edu(M.Gödel),nikolai.bode@bristol.ac.uk(N.Bode),gerta.koester@hm.edu(G.Köster),bungartz@in.tum.de
(H.-J.Bungartz).
https://doi.org/10.1016/j.ssci.2021.105586
Received28June2021;Receivedinrevisedform6October2021;Accepted10November2021
Availableonline7December2021
0925-7535/©2021TheAuthors.PublishedbyElsevierLtd.ThisisanopenaccessarticleundertheCCBYlicense(http://creativecommons.org/licenses/by/4.0/).

M.Gödeletal.
SafetyScience147(2022)105586
Table1
Keytermsforcalibrationastheyareunderstoodinthismanuscript.
|     |     |     | Term                |     |     | Description                                            |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------------------- | --- | --- | ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | Frequentistapproach |     |     | Parameterstobecalibratedarefixedbutpossiblyunknown.The |     |     |     |     |     |     |     |     |     |
estimatorfortheparameterisarandomvariablewithmean,
(co-)varianceanddistribution.
|     |     |     | Bayesianinference |     |     | Parameterstobecalibratedareconsideredrandomvariables |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ----------------- | --- | --- | ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
followingaprobabilitydistributionthatincludesanyknowledgeon
theparameter.
|     |     |     | Priordistribution |     |     | Probabilitydistributionoftheuncertainparametersthat |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ----------------- | --- | --- | --------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
incorporatesanyinformationontheparameterbeforeincorporating
theobservations.
|     |     |     | Posteriordistribution |     |     | Probabilitydistributionoftheuncertainparametersafterthe |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --------------------- | --- | --- | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observationshavebeentakenintoaccount.
|     |     |     | Calibration |     |     | Theprocessofadjustingmodelparameterssothattheymatch |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ----------- | --- | --- | --------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
observationsforapredefinedsimulationoutcome.
|     |     |     | Microscopiccalibration |     |     | Observeddatasetusedforcalibrationconsistsofmicroscopic |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ---------------------- | --- | --- | ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
quantities,oftenindividualtrajectories.
|     |     |     | Macroscopiccalibration |     |     | Observeddatasetusedforcalibrationconsistsofobservationson |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ---------------------- | --- | --- | --------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
macroscopicquantitiessuchasdensityorflow.
|     |     |     | Distancemeasure |     |     | Ametricusedforquantitativecalibrationwhichindicatesthe |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --------------- | --- | --- | ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
differencebetweenobservationsandthemodelresponseatagiven
parametervalue.
set used for calibration. This enables us to handle the uncertainty in ofinterestbyadjustingmodelparameters.Comparingsimulationout-
the parameter after calibration. Bayesian inference methods are not comeswithobservationsisastepalsotakenforvalidation.However,
commonlyemployedincrowddynamicsyetandhaveonlybeenused the purpose of calibration and validation are different: Validation
in a few publications (Bode, 2020; Bode et al., 2019; Corbetta et al., ensuresthatthemodelcapturestherelevantbehavioursofpedestrians
2015;SongandLovreglio,2021). while calibration aims to find the best set of parameter values given
Inthiswork,weperformcalibrationforabottleneckscenario.Bot- data.Therefore,calibrationandvalidationshouldbeclearlyseparated,
|     |     |     |     |     |     |     | and ideally | performed |     | based on | different | data | sets. From | a machine |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --------- | --- | -------- | --------- | ---- | ---------- | --------- | --- |
tlenecksarekeyelementsinmanytopographies,e.g.whenlookingat
|     |     |     |     |     |     |     | learning | perspective, | calibration |     | could | be understood |     | as the learning |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------------ | ----------- | --- | ----- | ------------- | --- | --------------- | --- |
ingressoregresssituations.Theconstrictioncanleadtohighdensities
|          |             |             |      |             |     |           | phase in | which | the model | is trained | to  | resemble | labelled | data | well, |
| -------- | ----------- | ----------- | ---- | ----------- | --- | --------- | -------- | ----- | --------- | ---------- | --- | -------- | -------- | ---- | ----- |
| that can | potentially | be harmful. | Many | experiments |     | have been | carried  |       |           |            |     |          |          |      |       |
outforbottlenecks(HaghaniandSarvi,2018)andtheyareoftenused whereasvalidationteststhegeneralizationofthetrainedalgorithmon
for calibration (Hoogendoorn and Daamen, 2007; Liu et al., 2014; aseparatetestset.
von Sivers, 2016). Especially the flow through bottlenecks is often of Approachesforcalibrationcanberoughlycategorizedbythedata
interest (Daamen and Hoogendoorn, 2010; Liao et al., 2014; Liddle used for calibration, the uncertain parameters to be calibrated, and
et al., 2009, 2011; Rupprecht et al., 2011; Seyfried et al., 2009). For the method. The classification into microscopic and macroscopic cal-
|     |     |     |     |     |     |     | ibration by | Schadschneider |     | (2001) | is  | based | upon the | data set: | For |
| --- | --- | --- | --- | --- | --- | --- | ----------- | -------------- | --- | ------ | --- | ----- | -------- | --------- | --- |
example,whencorridorwidthsinguidelinesaresuggestedtoensurea
|     |     |     |     |     |     |     | microscopic | calibration, |     | the data | set | consists | of individual | trajecto- |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ------------ | --- | -------- | --- | -------- | ------------- | --------- | --- |
certainflow.Toobtainreliablesimulationresults,weneedtoconsider
|     |     |     |     |     |     |     | ries while | for macroscopic |     | calibration, |     | aggregate | measures | such | as  |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --------------- | --- | ------------ | --- | --------- | -------- | ---- | --- |
uncertaintiesaftercalibration.
|                |     |      |            |          |     |             | density or | flow | measurements |     | form the | data | set. The | grouping | into |
| -------------- | --- | ---- | ---------- | -------- | --- | ----------- | ---------- | ---- | ------------ | --- | -------- | ---- | -------- | -------- | ---- |
| We demonstrate |     | on a | bottleneck | scenario | how | Approximate |            |      |              |     |          |      |          |          |      |
microscopicandmacroscopicstemsfromvalidation:Microscopicvali-
BayesianComputation(ABC),aflexibletechniquetoperformBayesian
dationisnecessarytoensurethatthemicroscopicmodellingintroduces
| model calibration, |     | can be | employed | for calibrating |     | crowd dynamics |     |     |     |     |     |     |     |     |     |
| ------------------ | --- | ------ | -------- | --------------- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
models.ABCisalikelihood-freeapproachwhichisbeneficialsincethe valid information about the local effects while macroscopic valida-
likelihoodofcomputermodelsistypicallynotknown.Wecomparethe tionassuresthattheemergingpatternsfromobservationalsodevelop
|           |                |                |                  |          |              |              | in the simulation. |        | In crowd      | dynamics,     |       | microscopic    | and    | macroscopic |     |
| --------- | -------------- | -------------- | ---------------- | -------- | ------------ | ------------ | ------------------ | ------ | ------------- | ------------- | ----- | -------------- | ------ | ----------- | --- |
| Bayesian  | method         | to a classical | point            | estimate | in three     | case studies | to                 |        |               |               |       |                |        |             |     |
|           |                |                |                  |          |              |              | often refer        | to the | scale         | of modelling. |       | In microscopic |        | modelling,  | in- |
| highlight | the advantages | of             | a full posterior |          | distribution | over a       | single             |        |               |               |       |                |        |             |     |
|           |                |                |                  |          |              |              | dividual           | agents | are simulated |               | while | macroscopic    | models | propagate   |     |
pointestimate:Inthefirstexample,weshowthatpointestimatesand
|         |               |                 |     |              |           |      | aggregate    | measures    | such | as flow | or density. | While | calibration |        | is also |
| ------- | ------------- | --------------- | --- | ------------ | --------- | ---- | ------------ | ----------- | ---- | ------- | ----------- | ----- | ----------- | ------ | ------- |
| ABC are | both suitable | for calibrating |     | a stochastic | simulator | when | the          |             |      |         |             |       |             |        |         |
|         |               |                 |     |              |           |      | relevant for | macroscopic |      | models, | we focus    | on    | microscopic | models | in      |
posteriorisaunimodalsymmetricdistribution.Inthesecondexample,
|             |               |     |           |              |      |                | this manuscript. |     | Therefore, | the | terms | microscopic | and | macroscopic |     |
| ----------- | ------------- | --- | --------- | ------------ | ---- | -------------- | ---------------- | --- | ---------- | --- | ----- | ----------- | --- | ----------- | --- |
| ABC reveals | a multi-modal |     | posterior | distribution | that | arises because |                  |     |            |     |       |             |     |             |     |
solelyrefertothescaleofthequantityofinteresthere.
| several parameter |     | values lead | to the | same | value for | the quantity | of  |     |     |     |     |     |     |     |     |
| ----------------- | --- | ----------- | ------ | ---- | --------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Trajectoriesformicroscopiccalibrationaretypicallyobtainedfrom
interest,inthiscase,theflowinaforce-basedsimulatorwithafaster-
|             |          |           |                |     |           |             | video footage. | Antonini |             | et al. (2006), |     | Berrou | et al. (2007), | Ko               | et al. |
| ----------- | -------- | --------- | -------------- | --- | --------- | ----------- | -------------- | -------- | ----------- | -------------- | --- | ------ | -------------- | ---------------- | ------ |
| is-slower   | dynamic. | The point | estimate,      | on  | the other | hand, finds | by             |          |             |                |     |        |                |                  |        |
|             |          |           |                |     |           |             | (2013), Robin  | et       | al. (2009), | Tang           | and | Jia    | (2011)         | use trajectories |        |
| design only | a single | mode.     | For subsequent |     | studies,  | this can    | lead to        |          |             |                |     |        |                |                  |        |
obtainedbymanualannotationforcalibrationwhileDiasandLovreglio
| too low egress | times | indicating | a more | efficient | egress | and therefore |     |     |     |     |     |     |     |     |     |
| -------------- | ----- | ---------- | ------ | --------- | ------ | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(2018),Ruggieroetal.(2018),HoogendoornandDaamen(2007),Zeng
potentiallyharmingpedestrians.Inthethirdexample,weinfermultiple
|             |             |          |                   |              |              |               | et al. (2017)   | employ   | trajectory |            | data | (semi-)automatically |               | extracted |        |
| ----------- | ----------- | -------- | ----------------- | ------------ | ------------ | ------------- | --------------- | -------- | ---------- | ---------- | ---- | -------------------- | ------------- | --------- | ------ |
| parameters. | ABC         | provides | a joint posterior |              | distribution | that contains |                 |          |            |            |      |                      |               |           |        |
|             |             |          |                   |              |              |               | using software. |          | For the    | comparison | of   | individual           | trajectories, |           | either |
| additional  | information | such     | as parameter      | correlations |              | and how       | well            |          |            |            |      |                      |               |           |        |
|             |             |          |                   |              |              |               | only one        | agent is | simulated  | while      | the  | others               | are moved     | according | to     |
parametersareinformedbythedata.
theobservedtrajectories(Zengetal.,2017),ortheagentsareallplaced
|     |     |     |     |     |     |     | at the observed |     | positions | of the | agents | and then | only | one simulation |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --------- | ------ | ------ | -------- | ---- | -------------- | --- |
1.2. State-of-theartcalibrationincrowdsimulation stepissimulatedforallagents(Wolinskietal.,2014).Thechallenges
|     |     |     |     |     |     |     | of microscopic | calibration |     | lie | within | the definition |     | of the distance |     |
| --- | --- | --- | --- | --- | --- | --- | -------------- | ----------- | --- | --- | ------ | -------------- | --- | --------------- | --- |
Incrowdsimulation,calibrationofmodelparametersisanessential
|     |     |     |     |     |     |     | measure | (explanation | in  | Table | 1) (Guy | et al., | 2012; | Wolinski | et al., |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------------ | --- | ----- | ------- | ------- | ----- | -------- | ------- |
step,yetthereisnostandardizedapproach(Lovreglioetal.,2015).As 2014)andthepotentiallylargeimpactoferrorsinthetrajectorieson
statedbefore,weunderstandcalibrationasaprocessthataimstoadjust the calibration result (Rudloff et al., 2014). Macroscopic calibration,
simulation response and observation based on a predefined quantity on the other hand, means that aggregate simulation outcomes such
2

M.Gödeletal.
SafetyScience147(2022)105586
as density, speed, or flow are compared (Berrou et al., 2007; Chu, theevidenceinherentinavailabledataduringtheinversion.Theresult
2009; Steiner et al., 2007; Wolinski et al., 2014). In this work, cali- isaninformeddistribution,theso-calledposteriordistribution.Inshort,
brationisperformedagainstamacroscopicquantity,theflowthrough sampling methods provide a full posterior distribution instead of a
abottleneck. singlepointestimate.Samplingmethodscanbedividedintolikelihood-
Whenwetakealookattheparametersthatarecalibrated,wecan based and likelihood-free approaches. The former require a explicit
separate them into physical and non-physical parameters. The former likelihood function which indicates the probability of a parameter
aremeasurableparameterssuchastheaveragetorsosizeofpedestrians set given the data. A popular likelihood-based sampling approach
inacertainpopulationwhilethelatterareparametersthatcannotbe areMarkovchainMonteCarlomethodslikeMetropolis–Hastingalgo-
measureddirectly.Wearguethatthefree-flowspeedordesiredspeed, rithms(Metropolisetal.,1953)orGibbssampling(GemanandGeman,
which we calibrate in this study, lies in between the two extremes of 1984).Forcomputationalmodels,suchasindividual-basedcrowdsim-
physical and non-physical parameters. On the one hand, the speed of ulationtools,thelikelihoodisoftenunknownorintractable.Therefore,
anindividualcanbemeasuredand,insomeexperiments,participants we choose a likelihood-free method, Approximate Bayesian Compu-
areaskedtomovethroughatopographyinordertoestimatetheirfree- tation (ABC) (Tavaré et al., 1997; Beaumont et al., 2002). Bayesian
flowspeed.Ontheotherhand,inexperimentsparticipantsareobserved approaches can also be used to obtain point estimates such as the
andmaythereforechangetheirbehaviour(observereffect)suggesting maximum a posteriori estimator (MAP) or conditional mean (Smith,
| that an intrinsic  |            | free-flow  | speed cannot | be          | measured  | without      | bias. | 2014).                |                   |                     |               |                     |        |
| ------------------ | ---------- | ---------- | ------------ | ----------- | --------- | ------------ | ----- | --------------------- | ----------------- | ------------------- | ------------- | ------------------- | ------ |
|                    |            |            |              |             |           |              |       | Anadditionalchallenge |                   | forcalibrationisthe |               | stochasticityinmost |        |
| When physical      | parameters |            | are measured | directly    | from      | available    | data  |                       |                   |                     |               |                     |        |
|                    |            |            |              |             |           |              |       | microscopic           | crowd simulations |                     | due to random | initialization      | of the |
| without evaluating |            | the model, | we           | refer to it | as direct | calibration, | as    |                       |                   |                     |               |                     |        |
inHusseinandSayed(2018),TangandJia(2011),Zengetal.(2014). agent’s position and speed. There are a few ways to cope with the
Indirect calibration, in contrast, requires the evaluation of the model stochasticity:eitherseveralsimulationsareaveragedinordertoreduce
bycomparingsimulationandobservation,andthereforealsotypically orremovethestochasticityintheoutput(Chu,2009;Taherifaretal.,
requires a distance metric for quantifying the disagreement. A well- 2019), or the noise is set to zero (Daamen et al., 2013), or the seed
studied example for indirect calibration is the parameters associated forthepseudo-randomnumbergeneratorisfixedwhichisequivalent
with the interaction forces in Social Force based models (Daamen toasinglerealizationoftherandomvariables.Inthelattercase,there
etal.,2013;Diasetal.,2018;HoogendoornandDaamen,2006,2007; are two main shortcomings. First, the single realization may deviate
Johanssonetal.,2007;Seeretal.,2014a;Steineretal.,2007;Taherifar strongly from the average response, and second, depending on how
et al., 2019; Tang and Jia, 2011; Voloshin et al., 2015; Zeng et al., therandomnumbersaredrawninthesimulation,varyingparameters
2017). These are similar to the personal space strength and obstacle mighthaveanimpactonmoreattributesthanexpectedunlessmultiple
|     |     |     |     |     |     |     |     | seeds are | used for speed, | position, | and so on. | Approximate | Bayesian |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------------- | --------- | ---------- | ----------- | -------- |
repulsionwhichwecalibratelaterinthisstudy.
Computationcancopewithstochasticmodelssothatwecanavoidall
| Finally, | we group | the | methods | used for | calibration. | The | biggest |     |     |     |     |     |     |
| -------- | -------- | --- | ------- | -------- | ------------ | --- | ------- | --- | --- | --- | --- | --- | --- |
workarounds.
differenceiswhetherthecalibrationisquantitativeorqualitative.Qual-
itativecalibrationheremeansvisualcomparisonimplyingmanualwork
| sinceitiscomplextoformalizevisualcomparisonforsoftware.While |        |             |      |        |           |     |            | 2. Methods |     |     |     |     |     |
| ------------------------------------------------------------ | ------ | ----------- | ---- | ------ | --------- | --- | ---------- | ---------- | --- | --- | --- | --- | --- |
| we believe                                                   | manual | calibration | is a | common | approach, | the | literature |            |     |     |     |     |     |
on it is sparse. We are not aware of any publications that formalize 2.1. Simulatingflowthroughabottleneck
theprocessofvisualcomparison.Withinquantitativecalibration,either
a manual comparison or (semi-)automatized methods can be applied. In the following, we describe two models for the flow through a
Centraltoallofthemisametricthatcomparesmodelevaluationsto bottleneck: A model based on optimization of a utility function, the
observations, here called distance measure. For manual quantitative Optimal Steps Model, and an emulator for a force-based model, the
SocialForceModel,specificallyforthebottleneck.ThePythonroutines
| calibration, | typically | a one-at-a-time |     | approach | is utilized | where | one |     |     |     |     |     |     |
| ------------ | --------- | --------------- | --- | -------- | ----------- | ----- | --- | --- | --- | --- | --- | --- | --- |
usedforthisstudyarepubliclyavailable.1
parameterisvariedwhileallothersarefixed.Thisapproachcaneasily
| miss global | minimain | the | distance | measure | when | several parameters |     |                           |     |     |     |     |     |
| ----------- | -------- | --- | -------- | ------- | ---- | ------------------ | --- | ------------------------- | --- | --- | --- | --- | --- |
|             |          |     |          |         |      |                    |     | 2.1.1. Bottleneckscenario |     |     |     |     |     |
arecalibrated.
|     |     |     |     |     |     |     |     | We use | different data | for | calibration of | the two | models. For the |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | -------------- | --- | -------------- | ------- | --------------- |
Popularautomatedmethodsareregressionwithleastsquares(Guo
et al., 2012; Johansson et al., 2007; Tang and Jia, 2011; Seer et al., calibration, we reconstruct the bottleneck experiments performed by
2014b) and maximum likelihood estimation (Antonini et al., 2006; Seyfried et al. (2009) in the Vadere framework (Kleinmeier et al.,
Campanella et al., 2011; Daamen and Hoogendoorn, 2012; Hoogen- 2019).Intheseexperiments,theflowofpedestrianswasstudiedin18
doornandDaamen,2006,2007;Koetal.,2013;Lovreglioetal.,2015; runs in which the width of the bottleneck was varied between 0.8m
Robin et al., 2009; Zeng et al., 2014). In addition, recently a few and 1.2m (in 0.1m increments) and the number of participants was
studieshavebeenpublishedinwhichBayesianinferencemethodsare 20,40,and60participants.Fig.1showsthescenariosetupusedforthe
simulation.Thewidthofthebottleneckincreasesfrom0.8montheleft
employedforcalibration(Bode,2020;Bodeetal.,2019;Corbettaetal.,
to1.2montherightaccordingtotheexperiment.
2015;SongandLovreglio,2021).Inthispaper,wecomparetheresults
|     |     |     |     |     |     |     |     | In Seyfried | et al. (2009) | the | flow of the | pedestrians | through the |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ------------- | --- | ----------- | ----------- | ----------- |
ofBayesianinferencetopointestimationandpointoutthebenefitsand
bottleneckismeasuredby
limitationsofbothapproaches.
𝛥𝑁
|                                             |            |            |     |          |               |      |       | 𝐽 = |     |     |     |     | (1) |
| ------------------------------------------- | ---------- | ---------- | --- | -------- | ------------- | ---- | ----- | --- | --- | --- | --- | --- | --- |
| 1.3. Bayesianinferencemethodsforcalibration |            |            |     |          |               |      |       | 𝛥𝑡  |     |     |     |     |     |
| Maximum                                     | likelihood | estimation |     | as, well | as regression | with | least |     |     |     |     |     |     |
1
squares, are examples of frequentist approaches to parameter estima- ScriptsforparameterestimationwithApproximateBayesianComputation
tion.Centraltobothmethodsistheoptimizationofadistancemeasure. andpointestimation:
uq/inversion/run_inversion_ABC_bottleneck_1d.py(casestudy1),
| For Bayesian | inference, | sampling |     | methods | are common. | They | find |     |     |     |     |     |     |
| ------------ | ---------- | -------- | --- | ------- | ----------- | ---- | ---- | --- | --- | --- | --- | --- | --- |
uq/inversion/run_inv_ABC_bottleneck_SFMemulator.py(casestudy2),
samplesoftheposteriordistributionoftheuncertainparametersbased
uq/inversion/run_inversion_ABC_bottleneck_3d.py(casestudy3),
onauser-definedpriordistribution.Thepriordistributionreflectsthe Scriptsforpropagation:
initial guess on the parameter distribution. In the absence of prior uq/propagation/run_propagation_abc_vs_pe_OSM.py(casestudy1),
knowledge,so-callednoninformativepriors,closeorequaltoauniform uq/propagation/run_propagation_abc_vs_pe_SFMEmulator.py(casestudy2)
distribution,canbeused.Thispriordistributionisthenupdatedwith availableathttps://gitlab.lrz.de/vadere/uncertainty-quantification/.
3

M.Gödeletal.
SafetyScience147(2022)105586
|     |     |     |     |     |     |     | to construct | our emulator. | We  | derive the | flow for | the five | different |
| --- | --- | --- | --- | --- | --- | --- | ------------ | ------------- | --- | ---------- | -------- | -------- | --------- |
bottleneckwidthsfromthespecificflow.ThedesiredspeedintheSocial
ForceModelisequivalenttothefree-flowspeedintheOptimalSteps
|     |     |     |     |     |     |     | Model. In     | addition, we | add a Gaussian | noise     | (0,0.01)     | to       | the model.  |
| --- | --- | --- | --- | --- | --- | --- | ------------- | ------------ | -------------- | --------- | ------------- | -------- | ----------- |
|     |     |     |     |     |     |     | The resulting | relationship | between        | free-flow | speed         | and flow | can be      |
|     |     |     |     |     |     |     | seen in Fig.  | 2. Fig. 2(b) | also shows     | the       | data set used | for      | calibrating |
themodel.ForcalibratingtheSocialForceModelemulator,weusethe
|     |     |     |     |     |     |     | artificialdataset𝑑 | 2 =[0.974,1.105,1.235,1.323,1.486]1/s. |            |               |                  |                  |          |
| --- | --- | --- | --- | --- | --- | --- | ------------------ | -------------------------------------- | ---------- | ------------- | ---------------- | ---------------- | -------- |
|     |     |     |     |     |     |     | Analogously,       | we create                              | an         | emulator for  | the relationship |                  | between  |
|     |     |     |     |     |     |     | desired speed      | and egress                             | time,      | named leaving | times            | in Helbing       | et al.   |
|     |     |     |     |     |     |     | (2000), which      | we use                                 | for one    | exemplary     | propagation      | (we              | refer to |
|     |     |     |     |     |     |     | simulations        | based on                               | calibrated | parameter     | values           | as propagation). |          |
BasedonthedatapresentedinHelbingetal.(2000),weperformcubic
|     |     |     |     |     |     |     | interpolationandaddazero-meanGaussiannoisewithvariance𝜎2 |     |     |     |     |     | =   |
| --- | --- | --- | --- | --- | --- | --- | -------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
25.TheresultingemulatorispresentedinFig.3,thecubicinterpolation
inFig.3(a)andtheemulatorincludingthenoiseterminFig.3(b).
Fig.1. Snapshotofsimulationofbottleneckscenarioat12s.Bottleneckwidthincreases
from0.8m(left)to1.2m(right).Theflowthroughthebottleneckismeasuredatthe 2.2. Methodsandmeasuresforcalibration
endofthebottleneck(redline).(Forinterpretationofthereferencestocolourinthis
figurelegend,thereaderisreferredtothewebversionofthisarticle.)
Wedefinetheinverseproblemasthetasktoidentifytheparameter
|          |               |                 |        |             |     |       | 𝑥ofamodel𝑓 | givendata𝑑 | foradefinednorm‖⋅‖suchthat |     |     |     |     |
| -------- | ------------- | --------------- | ------ | ----------- | --- | ----- | ---------- | ---------- | -------------------------- | --- | --- | --- | --- |
| where 𝛥𝑁 | is the number | of participants | in the | experiments | and | 𝛥𝑡 is | 𝑑=𝑓(𝑥)+𝜂   |            |                            |     |     |     |     |
(2)
| the time | difference | between the | last and the first | participant | crossing |     |                       |     |                                   |     |     |     |     |
| -------- | ---------- | ----------- | ------------------ | ----------- | -------- | --- | --------------------- | --- | --------------------------------- | --- | --- | --- | --- |
|          |            |             |                    |             |          |     | inthepresenceofnoise𝜂 |     | whichcanbemeasurementnoiseormodel |     |     |     |     |
themeasurementline.Themeasurementlineisplacedaboutonemetre
error,orboth.
beforetheendoftheconstriction.Wemeasuretheflowinthesimula-
|     |     |     |     |     |     |     | We use | two techniques | for | the estimation | of the | parameter: | Ap- |
| --- | --- | --- | --- | --- | --- | --- | ------ | -------------- | --- | -------------- | ------ | ---------- | --- |
tioninthesamemanner.Intheexperimentalsetup,for60participants
proximateBayesianComputation(ABC)(Tavaréetal.,1997)andpoint
| the flow | measurements | were 𝑑 | = [1.288,1.674,1.900,2.123,2.364]1/s. |     |     |     |     |     |     |     |     |     |     |
| -------- | ------------ | ------ | ------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1 estimation.IntheBayesiansense,theresultofparameterestimationis
WeusethisdatasettocalibratetheOptimalStepsModel.
|           |             |                  |                   |        |             |       | an informed   | and therefore | updated | posterior  | distribution | 𝑝(𝑥|𝑑) | from      |
| --------- | ----------- | ---------------- | ----------------- | ------ | ----------- | ----- | ------------- | ------------- | ------- | ---------- | ------------ | ------ | --------- |
| For the   | calibration | of the second    | model, the        | Social | Force       | Model |               |               |         |            |              |        |           |
|           |             |                  |                   |        |             |       | a given prior | distribution  | 𝑝(𝑥),   | an initial | guess about  | the    | uncertain |
| emulator, | we use      | a different data | set, as described | in     | more detail | in    |               |               |         |            |              |        |           |
Section2.1.3afterthismodelisintroduced. parameters, based on the observations. That means the result of the
inversionisnotonlythebestvalueforparameter𝑥,butadistribution
for𝑥.Bayes’theorem
2.1.2. OptimalStepsModel
TheOptimalStepsModel(OSM)(Kleinmeieretal.,2019;Seitzand
|     |     |     |     |     |     |     |     | 𝑝(𝑥 )𝑝 (𝑑 |𝑥) |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- |
Köster,2012;vonSiversandKöster,2015)isamicroscopiccrowddy- 𝑝(𝑥|𝑑)= ∝𝑝(𝑥)⋅𝑝(𝑑|𝑥)
|     |     |     |     |     |     |     |     | 𝑝 (𝑑 ) |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
namicsmodel.ThebasisoftheOSMisabalanceofgoals:Reachingthe
nextgeographicaltargetwhilekeepingacertaindistancetoobstacles statesthattheposteriordistribution𝑝(𝑥|𝑑)isproportionaltotheprod-
andotheragents.Eachagenthasinformationaboutthetopographyin uct of prior distribution 𝑝(𝑥) and the likelihood 𝑝(𝑑|𝑥) without the
the form of a navigational field that encodes the geodesic distance of evidence𝑝(𝑑).Thelikelihoodat𝑥 , 𝑝(𝑑|𝑥=𝑥 ),describestheprobabil-
|     |     |     |     |     |     |     |     |     |     | 0   | 0   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
eachpointinthetopographytotheagent’snexttarget.Thedistanceto ityofobservingthegivendata𝑑atparametervalue𝑥 .Thelikelihood
0
thenexttargetisobtainedbysolvingtheeikonalequationonaregular is often unknown in applications since it reflects the distributions of
mesh. The navigational field represents the utility of each position. errorwhichcanusuallyonlybeassumed.
| Obstacles | andother | agents arerepresented | bydips | in theutility. |     | The |     |     |     |     |     |     |     |
| --------- | -------- | --------------------- | ------ | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
totalutilityincludesinformationforallthreegoals. 2.2.1. Pointestimate
TheOSMisanagent-basedmodel(ABM)sinceeachagenthasindi- As a reference, we use a point estimate. Point estimation such as
vidualattributes.OnecommonattributeinABMsforcrowdsimulation maximum likelihood estimation has already been used in pedestrian
is the free-flow speed at which an agent moves when no obstacles or dynamicsforparametercalibration(DaamenandHoogendoorn,2012;
other agents are present. In addition, each agent is assigned an indi- Hoogendoorn and Daamen, 2006, 2007; Ko et al., 2013; Lovreglio
vidualsteppingfrequency.Thisfrequencyisusedfortheevent-driven et al., 2015). While Bayesian inference methods such as ABC obtain
updateofthemodel:Foreachagent,steppingeventsareregisteredin a posterior distribution of the uncertain parameter, point estimation
an event queue according to its stepping frequency. At each stepping provides only the single best parameter value. We derive the point
event, the agent finds its next position by maximizing the utility. We estimate from the model evaluations obtained during ABC rejection:
𝑥
use the OSM implementation from the Vadere framework, a more We choose the parameter value 𝑐 closest to the data in terms of the
detaileddescriptioncanbefoundinKleinmeieretal.(2019). distancemeasure,𝑓 𝑑 ,theposteriormode𝑥 𝑝𝑒 =argmin 𝑥𝑐 𝑓 𝑑 (𝑥 𝑐 ).This
isknownasthemaximumaposteriori(MAP)estimate.
2.1.3. SocialForceModelemulatorforthebottleneck
In addition to the simulations of the bottleneck scenario with the 2.2.2. Inversionmethod:ApproximateBayesiancomputation(ABC)
OptimalStepsModel,wedemonstratecalibrationwithBayesianinfer- Approximate Bayesian Computation is a so-called likelihood-free
ence using an approximation based on a Social Force Model. Helbing method i.e. the likelihood is calculated implicitly instead of being
etal.(2000)presentaSocialForceModelbasedsimulationofabottle- explicitlyfedtothemethod.Thismethodisoftenappliedtoecological
neckthatshowsafaster-is-slowerdynamicwhichmeansthatmultiple orbiologicalmodels(Beaumont,2010).ABCissuitedwellforcomputer
free-flow speeds lead to the same flow. Instead of implementing the models for which likelihood functions are not available and in which
model, we use the output presented in Helbing et al. (2000). We stochastic terms might be present. ABC requires prior distributions
perform a cubic interpolation on the data shown for the relationship for the uncertain input parameters, a distance measure 𝑓 𝑑 (𝑥) and a
| betweenthedesiredspeedandspecificflow.Thisinterpolationisused |     |     |     |     |     |     | tolerance𝜖. |     |     |     |     |     |     |
| ------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- |
4

M.Gödeletal.
SafetyScience147(2022)105586
Fig. 2. Social Force emulator for five different bottleneck widths, constructed with flow data from Helbing et al. (2000) including an additive zero-mean Gaussian noise with
variance𝜎2=10−4.In(b),additionally,thedatausedforthecalibrationisshown.
Fig. 3. Social Force emulator for leaving times or egress times for a room with 200 people, constructed with egress times from Helbing et al. (2000) including an additive
zero-meanGaussiannoisewithvariance𝜎2=25.
ThereareseveralsamplingstrategiesforABC(Tonietal.,2009).We at the point estimate. Since there is some stochasticity in the model,
chooseABCrejectionbecauseithasalowernumberofparameters,and morespecificallyinitsinitialization,multipleevaluationsatthesame
iseasytoimplementandparallelizesinceitisnotaniterativemethod. parametervalueyielddifferentoutcomes.Asaresult,weobtain5⋅𝑀
In the rejection sampler, candidates 𝑥 are drawn based on the prior flowvaluesforthefivebottleneckwidthsforeachmethod.
𝑐
distribution𝑝(𝑥).Ateachcandidate,thedistancemeasureiscomputed For the first case study, we fit a generalized linear model to the
byevaluatingtheunderlyingmodelatthecandidate𝑓(𝑥 ).Thedistance flowresults,separatelyfortheposteriorsamplesandthepointestimate.
𝑐
Theconfidenceintervalofthefittedslopeparameteristhenusedasa
measuredescribesthedistancebetweenthecandidateandthedata𝑑.
|                                  |                                                     |            |                 |              | 2                |     | measureofthevariation.Alargeconfidenceintervalindicatesalarge |     |     |     |     |
| -------------------------------- | --------------------------------------------------- | ---------- | --------------- | ------------ | ---------------- | --- | ------------------------------------------------------------- | --- | --- | --- | --- |
| WeuseanEuclideandistancemeasure𝑓 |                                                     |            | 𝑑 (𝑥 𝑐 )=‖𝑑−𝑓(𝑥 |              | 𝑐 )‖ .Candidates |     |                                                               |     |     |     |     |
|                                  |                                                     |            |                 |              | 2                |     | variationaftercalibrationandviceversa.                        |     |     |     |     |
| forwhich𝑓                        | 𝑑 (𝑥 𝑐 )=0aresamplesoftheposterior.Weapproximatethe |            |                 |              |                  |     |                                                               |     |     |     |     |
| posterior by                     | keeping all                                         | candidates | for which       | the distance | measure          | is  |                                                               |     |     |     |     |
3. Resultsanddiscussion
| lowerthanthetolerance,𝑓 |     | (𝑥  | )<𝜖,asposteriorsamples𝑥 |     | ∼𝑝̂(𝑥|𝑑). |     |     |     |     |     |     |
| ----------------------- | --- | --- | ----------------------- | --- | --------- | --- | --- | --- | --- | --- | --- |
|                         |     | 𝑑 𝑐 |                         |     | 𝑠         |     |     |     |     |     |     |
Thisweakerrequirementallowsustoreducethenumberofcandidates
|     |     |     |     |     |     |     | We perform | calibration | with Approximate | Bayesian Computation |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ----------- | ---------------- | -------------------- | --- |
𝑁 andthereforethenumberofmodelevaluations.Theapproximation
andthepointestimateinthreecases:First,wecalibratethefree-flow
isasymptoticallyexactgivenasuitabledistancemeasurei.e.for𝜖→0
|     |     |     |     |     |     |     | speed in | the Optimal | Steps Model for | five bottlenecks against | flow |
| --- | --- | --- | --- | --- | --- | --- | -------- | ----------- | --------------- | ------------------------ | ---- |
and𝑁→∞weobtainthetrueposterior𝑝(𝑥|𝑑).
measurementsfromanexperiment.Second,weinferthedesiredspeed
intheSocialForceModelemulatorfromartificialflowmeasurements.
2.2.3. Measuringtheresidualuncertaintyaftercalibration Finally, we use Bayesian inference and point estimation to estimate
The result of Bayesian inference is a posterior distribution of the free-flow speed, personal space strength, and obstacle repulsion in
uncertainparameters.Thisdistributionisabasisforsubsequentstudies the Optimal Steps Model from the flow measured in an experiment.
to quantify the uncertainty in the simulation outcome. The impact of Bayesian inference provides a set of posterior samples. For each use
thevariationintheposteriorisevaluatedbylookingatthedistribution case,wecomparethehistogramoftheposteriorsamplestothepoint
ofthequantityofinterest.
estimate.ThepriordistributionsusedforBayesianinferencearelisted
| We analyse | the remaining |     | uncertainty in | the parameter | after | cali- |          |                   |                |                     |      |
| ---------- | ------------- | --- | -------------- | ------------- | ----- | ----- | -------- | ----------------- | -------------- | ------------------- | ---- |
|            |               |     |                |               |       |       | in Table | 2. The parameters | of the uniform | prior distributions | were |
brationbypropagatingtheposteriorfromBayesianinferenceandthe
determinedasfollows.Therangeforthefree-flowspeedmeanisbased
| point estimate, | respectively. | Propagation | of  | a posterior | distribution |     |     |     |     |     |     |
| --------------- | ------------- | ----------- | --- | ----------- | ------------ | --- | --- | --- | --- | --- | --- |
onWeidmann(1993,p.83).Bothobstaclerepulsionandpersonalspace
| meansevaluatingthemodel𝑓 |     |     | attheposteriorsamplesobtainedwith |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
strengtharenon-physicalparameters,whichcomplicatesthechoiceof
ABC rejection. In the case of the point estimate, we obtain the best theprior.Theintervalswerefoundbymanualpre-calibration.Forboth,
parameter value 𝑥 𝑝𝑒 at which we run the simulation to obtain 𝑓(𝑥 𝑝𝑒 ). wechooselargeintervalsinordertoassurethatthereisnoposterior
We use the 𝑀 posterior samples obtained with ABC and propagate density outside the chosen interval. Bayesian inference can only find
thesethroughthemodel.Inaddition,weevaluateourmodel𝑀 times posteriordensityinareaswherethepriorisnon-zero.
5

M.Gödeletal.
SafetyScience147(2022)105586
Fig.4. Relationshipbetweenfree-flowspeedmeanandflowforthefivebottleneckswithdifferentwidths(105modelevaluations).Bottleneckwidthincreasesfrom0.8m(left)to
1.2m(right).
| Table2 |     |     |     |     |     |     |     | Table3 |     |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
Priordistributionsfortheuncertainparametersforthethreecasestudies. Confidenceintervalsfortheslopeoflinearregressionsforobservations,andpropagated
pointestimateandfullABCposterior.
| Section | Model             |     |     | Parameter          |     |     | Prior      |     |     |     |      |     |               |              |     |
| ------- | ----------------- | --- | --- | ------------------ | --- | --- | ---------- | --- | --- | --- | ---- | --- | ------------- | ------------ | --- |
|         |                   |     |     |                    |     |     |            |     |     |     | Data |     | Pointestimate | ABCposterior |     |
| 3.1     | OptimalStepsModel |     |     | Free-flowspeedmean |     |     | (0.5,2.5) |     |     |     |      |     |               |              |     |
(0.5,2.5)
3.2 SocialForceModelemulator Desiredspeed Confidenceinterval(CI) [2.251,2.951] [1.651,2.990] [1.595,3.080]
|     |                   |     |     | Free-flowspeedmean |     |     | (0.5,2.5)  | SizeofCI |     |     | 0.699 |     | 1.338 | 1.485 |     |
| --- | ----------------- | --- | --- | ------------------ | --- | --- | ----------- | -------- | --- | --- | ----- | --- | ----- | ----- | --- |
| 3.3 | OptimalStepsModel |     |     | Obstaclerepulsion  |     |     | (1.0,12.0) |          |     |     |       |     |       |       |     |
(1.0,12.0)
Personalspacestrength
|     |     |     |     |     |     |     |     | data set | when adapting |     | to all five | bottlenecks | at  | once. | This could |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------------- | --- | ----------- | ----------- | --- | ----- | ---------- |
haveseveralreasons:First,therelationshipbetweenbottleneckwidth
3.1. Unimodalposterior(OptimalStepsModel):pointestimateissufficient
andflowmaydifferbetweenexperimentsandsimulation.Second,the
measurementerrorintheobservationaldataissolargethatitaffects
Forthefirstcasestudy,wesimulatethefivebottlenecksofwidths
therelationshipbetweenbottleneckwidthandflowsignificantly.Third,
| from 0.8m | to 1.2m | in  | Fig. 1 with | the Optimal | Steps | Model. | Fig. 4 |     |     |     |     |     |     |     |     |
| --------- | ------- | --- | ----------- | ----------- | ----- | ------ | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
theremaybeunderlyingeffectsintheexperimentssuchasalearning
showsthemonotonicallyincreasinginput–outputrelationshipbetween
effectorasharedidentityamongtheparticipantsthatarenotreflected
| the uncertain | parameter, |     | the free-flow | speed, | and | the | quantity of |     |     |     |     |     |     |     |     |
| ------------- | ---------- | --- | ------------- | ------ | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
inthesimulation,leadingtoslightlydifferentdynamics.
interest,theflow.Weobservethat,asexpected,theflowincreaseswith
Inordertoevaluatethevariationinthedistributionofthequantity
| increasing | speed | and also | with | increasing | width of | the bottleneck. | In  |     |     |     |     |     |     |     |     |
| ---------- | ----- | -------- | ---- | ---------- | -------- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ofinterestforallfivebottlenecks,wecalculatetheconfidenceintervals
| addition, | the model | evaluations |     | show the | stochasticity | in  | the system. |              |        |        |        |          |                    |     |          |
| --------- | --------- | ----------- | --- | -------- | ------------- | --- | ----------- | ------------ | ------ | ------ | ------ | -------- | ------------------ | --- | -------- |
|           |           |             |     |          |               |     |             | of the slope | of the | linear | fit as | a metric | for the variation. |     | For com- |
Repeatedevaluationsforagivenparametervalueyielddifferentresults.
|     |     |     |     |     |     |     |     | parability | of the | confidence | intervals | for | the observed | data | set, ABC |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ------ | ---------- | --------- | --- | ------------ | ---- | -------- |
Thesizeofthevariationinthequantityofinterest,theflow,increases
|     |     |     |     |     |     |     |     | posterior | and point | estimate, | we  | perform | a linear | fit through | the five |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --------- | --- | ------- | -------- | ----------- | -------- |
withthefree-flowspeedmean.
flowvalues.ForpointestimateandABCposterior,weperformafixed
ABCisbasedonthedistancemeasurewhichevaluatesthedistance
|                                                             |     |     |      |           |          |         |          | number     | of 𝑁 =   | 200 linear | fits    | to a set     | of five | randomly | selected |
| ----------------------------------------------------------- | --- | --- | ---- | --------- | -------- | ------- | -------- | ---------- | -------- | ---------- | ------- | ------------ | ------- | -------- | -------- |
| betweenamodelevaluationatacandidatefortheuncertainparameter |     |     |      |           |          |         |          |            | 𝑎𝑣       |            |         |              |         |          |          |
|                                                             |     |     |      |           |          |         |          | flows, one | for each | width.     | For the | experimental | data    | set, we  | perform  |
| and the observations.                                       |     | In  | Fig. | 5(a), the | distance | measure | is shown |            |          |            |         |              |         |          |          |
asinglefit,asthereisonlyonedataset.Foreachfit,wecalculatethe
| for the five | bottlenecks |     | simulated | with the | OSM. | Since the | trend of |     |     |     |     |     |     |     |     |
| ------------ | ----------- | --- | --------- | -------- | ---- | --------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
the input–output relationship is strictly monotonically increasing for confidenceintervaloftheestimatedslopeparameter.Then,weaverage
each bottleneck width, the distance measure for calibrating a single the confidence intervals over all iterations and present the average
bottleneck must have a single minimum. We choose a tolerance of confidenceinterval.InFig.7,theregressionisshownexemplarilyfor
𝜖 = 0.0685 so that we keep 1% of the candidates as samples of the thepropagatedABCposterior.
|           |           |     |             |      |           |           |        | When     | we evaluate | the           | size of | the confidence | interval | of      | the slope   |
| --------- | --------- | --- | ----------- | ---- | --------- | --------- | ------ | -------- | ----------- | ------------- | ------- | -------------- | -------- | ------- | ----------- |
| posterior | (Beaumont | et  | al., 2002). | Fig. | 5(b) is a | histogram | of the |          |             |               |         |                |          |         |             |
|           |           |     |             |      |           |           |        | from the | regression  | for different |         | tolerances     | 𝜖, as in | Fig. 8, | the results |
posteriorsamples.Theirmeanandmodeareabout1.14m/sandtheir
|     |     |     |     |     |     |     |     | depend strongly |     | on the | tolerance. | The | width of | the ABC | posterior |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | ------ | ---------- | --- | -------- | ------- | --------- |
standarddeviationis0.027m/s.
|        |     |               |     |               |     |               |     | and therefore | the | width | of the | histogram | of the | flow samples | after |
| ------ | --- | ------------- | --- | ------------- | --- | ------------- | --- | ------------- | --- | ----- | ------ | --------- | ------ | ------------ | ----- |
| We now | use | the posterior |     | obtained from | ABC | and propagate | it  |               |     |       |        |           |        |              |       |
propagatingtheposteriordependhighlyonthetolerance𝜖.According
| through the | system | to quantify |     | the uncertainty | in  | the simulation | out- |     |     |     |     |     |     |     |     |
| ----------- | ------ | ----------- | --- | --------------- | --- | -------------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
totheory,withinfinitelysmalltoleranceandinfinitesamplesize𝑁,we
come.Inaddition,wepropagatethepointestimatethroughthesystem.
Sinceourmodelhassomestochasticityintheinitializationprocess,we obtain the true posterior. In reality, however, the infinite sample size
performthesamenumberofpropagationsforboththeABCposterior is not feasible and the tolerance is at least limited by the numerical
andthepointestimate.Fig.6depictsthehistogramoftheflowforeach precision.Whenusingrealdataforthecalibration,theremayalsobe
bottleneck.Eventhoughweuseasingleparametervalueforthepoint anerrorbetweenthebestmodelevaluationandthedata.Inthiscase,
estimate, there is a significant variation in the flow values obtained the choice of the tolerance is even more restricted and the optimal
fromthesimulations.Thewidthofthehistogramoftheflowsamples toleranceisnotclear(Alahmadietal.,2020).
afterpropagatingthepointestimate1000timesissimilartothewidth Wecomparetheresultsforatoleranceof𝜖=0.0685forABCtothe
|                  |     |         |         |          |                  |     |          | results using | the | point estimate |     | and the | data in Table | 3. The | size of |
| ---------------- | --- | ------- | ------- | -------- | ---------------- | --- | -------- | ------------- | --- | -------------- | --- | ------- | ------------- | ------ | ------- |
| of the histogram |     | of flow | samples | obtained | from propagating |     | the full |               |     |                |     |         |               |        |         |
ABCposterior. theconfidenceintervalusingthepointestimateandthefullposterior
The histograms in Fig. 6 also reveal that the propagation of both, areofthesamemagnitude,withtheABCconfidenceintervalbeinga
the point estimate and the ABC posterior, deviate from the observed bit larger. Both are significantly larger than the confidence interval
6

M.Gödeletal.
SafetyScience147(2022)105586
Fig.5. ResultsofBayesianinferencewithABCthreshold𝜖=0.068(acceptancerate=1%).
Fig.6. Histogramofflowvaluesobtainedfromthepropagationofpointestimate(PE,1000repetitions)andABCposterior(ABC,𝜖=0.0685).Bottleneckwidthincreasesfrom
0.8m(left)to1.2m(right).
Fig.7. RegressionforpropagatedABCposterior(𝜖=0.0685).Aboxplotoftheflow Fig.8. Sizeoftheconfidenceintervalofslope(linearfit)fordifferentABCtolerances
samplesresultingfrompropagationisshowntogetherwiththelinearregression. (𝜖).Fortolerancesbelow0.0685,lessthan1000posteriorsamplesarepropagated(grey
markers).
| obtained | from the data. | This should always | be the case. | Otherwise, |     |     |     |     |     |
| -------- | -------------- | ------------------ | ------------ | ---------- | --- | --- | --- | --- | --- |
the simulation with the calibrated parameter would present a lower 3.2. Bimodalposterior(SocialForceModelemulator):ABCrevealsbimodal
posterior
variancethantheobservationsusedforthecalibration.
Insummary,forthismonotonicallyincreasingrelationshipbetween
Forthesecondcasestudy,wefocusonasetupoffivebottlenecks
| the uncertain | input parameter | and quantity | of interest | through a |           |                     |                 |              |          |
| ------------- | --------------- | ------------ | ----------- | --------- | --------- | ------------------- | --------------- | ------------ | -------- |
|               |                 |              |             |           | simulated | with a Social Force | Model emulator. | The emulator | is built |
stochasticsimulator,theresultsofABCandthepointestimatearesim- foranegressscenarioinwhich200pedestriansexitaroom.TheSFM
ilarafterpropagation.Therefore,inthesecases,apointestimateissuf-
|     |     |     |     |     | simulations | exhibit a faster-is-slower | phenomenon: | the flow | increases |
| --- | --- | --- | --- | --- | ----------- | -------------------------- | ----------- | -------- | --------- |
ficient.Forpracticalpurposes,thisisadvantageous,becauseBayesian
|           |                             |            |          |          | with the desired | speed up | to a certain point | (here about | 1.5m/s) |
| --------- | --------------------------- | ---------- | -------- | -------- | ---------------- | -------- | ------------------ | ----------- | ------- |
| inference | methods are computationally | expensive. | However, | the next |                  |          |                    |             |         |
andthendecreases.Thiseffectisalsocapturedbytheemulator.That
two subsections demonstrate, in which cases it can be problematic to means the emulator function that describes the relationship between
relyonpointestimatesonly. desired speed and flow is not bijective, but only surjective - a value
7

M.Gödeletal.
SafetyScience147(2022)105586
|     |     |     |     |     | Fig.9. ResultsofBayesianinferencewithABCtolerance𝜖=0.00128. |     |                 |              |               |               |         |               |       |
| --- | --- | --- | --- | --- | ----------------------------------------------------------- | --- | --------------- | ------------ | ------------- | ------------- | ------- | ------------- | ----- |
|     |     |     |     |     |                                                             |     | This example    | highlights   | that Bayesian | inference     | methods | are           | suit- |
|     |     |     |     |     |                                                             |     | able to capture | even unusual | posterior     | distributions | of      | the uncertain |       |
parameters,suchasbimodaldistributions,wherepointestimatesmust
|     |     |     |     |     |     |     | fail by design. | In our experience, | calibration |     | is typically | performed |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | ------------------ | ----------- | --- | ------------ | --------- | --- |
againstonequantityofinterest,oftenaflow–densityrelationship,and
thenthecalibratedparametersareusedforvariousstudies.Inthiscase,
theresultsaftercalibrationthroughpointestimationmaygiveafalse
senseofcertainty.
|     |     |     |     |     |     |     | 3.3. Multivariateposterior(OptimalStepsModel):ABCrevealsparameter |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
relations
Finally,wediscussanexampleforamultidimensionalcalibration.
Fig.10. EgresstimeswhenpropagatingthepointestimateandthefullABCposterior Asinthefirstcasestudy,weusetheOptimalStepsModeltosimulate
intheSocialForceModelemulatorforegresstimes. five bottlenecks of different widths ranging from 0.8m to 1.2m. In
|     |     |     |     |     |     |     | addition to | the free-flow | speed, we also | calibrate | the | personal | space |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ------------- | -------------- | --------- | --- | -------- | ----- |
strengththatreflectsthenaturaldistancethattwopedestrianswhoare
of the function can be reached by multiple parameter values. Hence, notinagroupnaturallykeepfromeachother.Asthethirdparameter,
the parameter is not identifiable and can therefore not be uniquely wecalibratetheobstaclerepulsionthatassuresthattheagentskeepa
estimated. certain distance to walls. Again, we use the flow measurements from
thebottleneckexperimentdescribedinSeyfriedetal.(2009).
Inordertocalibratethedesiredspeedtoasetoffiveflowmeasure-
ments from the emulator, we calculate the distance measure for the First, we evaluate the distance measure which is a scalar function
SFM emulator as shown in Fig. 9. The distance measure displays two thatdependsonthethreeuncertainparameters.InFig.11(a),weshow
localminimacorrespondingtothetwointersectionsbetweenthedata theevaluationsofthedistancemeasureagainsteachparameter.These
pointsandthemodelevaluationsinFig.2(b).Wechoosethetolerance evaluationswereobtainedduringthecalibration,whichmeansthatall
𝜖=0.00128sothatwekeep1%ofthecandidatesasposteriorsamples. parameters are varied simultaneously which causes a large variation.
Basedonthedistancemeasure,wesetthetoleranceto𝜖=0.07342246
| Bayesian | inference | reveals | a bimodal | posterior | distribution | while |     |     |     |     |     |     |     |
| -------- | --------- | ------- | --------- | --------- | ------------ | ----- | --- | --- | --- | --- | --- | --- | --- |
sothatwekeep1%ofthecandidatesasposteriorsamples.Weobtain
| the point          | estimate,    | by design,  | finds      | only one  | of the two          | parameter |                       |                |                     |     |                |                |         |
| ------------------ | ------------ | ----------- | ---------- | --------- | ------------------- | --------- | --------------------- | -------------- | ------------------- | --- | -------------- | -------------- | ------- |
|                    |              |             |            |           |                     |           | a three-dimensional   | posterior      | distribution.       | In  | Fig. 11,       | the univariate |         |
| locations (compare |              | Fig. 9(b)). | The        | impact of | this limitation     | becomes   |                       |                |                     |     |                |                |         |
|                    |              |             |            |           |                     |           | marginal distribution | that           | is the distribution |     | of a single    | variable       | is      |
| clear when         | we perform   | simulations |            | based     | on the calibration. | In this   |                       |                |                     |     |                |                |         |
|                    |              |             |            |           |                     |           | shown for             | each parameter | together with       | the | point estimate |                | for the |
| case, when         | we propagate |             | the single | point     | estimate or the     | bimodal   |                       |                |                     |     |                |                |         |
parameter.Asforthedistancemeasure,themultivariateposteriorhas
posteriordistributionthroughthemodel,weobserveasimilardistribu-
toomanydimensionsforasingleplot.
tionofouroriginalquantityofinterest,theflow.Then,thedifference
|     |     |     |     |     |     |     | Additionally, | we evaluate | the bivariate | marginal | posterior |     | distri- |
| --- | --- | --- | --- | --- | --- | --- | ------------- | ----------- | ------------- | -------- | --------- | --- | ------- |
betweenpointestimateandfullABCposteriordependsmainlyonthe
|     |     |     |     |     |     |     | butions (Fig. | 12). These | are the joint | distributions | of  | two out | of the |
| --- | --- | --- | --- | --- | --- | --- | ------------- | ---------- | ------------- | ------------- | --- | ------- | ------ |
choiceofthetolerance𝜖,asinthepreviousexamplewiththeunimodal
threeparameters.Theshapeoftheunivariateposteriordistributionsfor
| distribution. | The variation |     | in the | distribution | of the flow values | after |     |     |     |     |     |     |     |
| ------------- | ------------- | --- | ------ | ------------ | ------------------ | ----- | --- | --- | --- | --- | --- | --- | --- |
thefree-flowspeed(Fig.11(b))andtheobstaclerepulsion(Fig.11(d))
propagationismainlydrivenbythestochasticityinthemodel.
varysignificantlyfromtheiruniformpriordistributions.Weconclude
However,ifweevaluateanotherquantityofinterest,thesituation
|                     |     |     |              |        |                      |     | that these       | two parameters | are well informed |     | by the   | data. For     | the |
| ------------------- | --- | --- | ------------ | ------ | -------------------- | --- | ---------------- | -------------- | ----------------- | --- | -------- | ------------- | --- |
| changes profoundly: |     | The | distribution | of the | quantity of interest | for |                  |                |                   |     |          |               |     |
|                     |     |     |              |        |                      |     | third parameter, | the personal   | space strength,   |     | however, | the posterior |     |
the point estimate may differ drastically from the one produced by distribution (Fig. 11(c)) is closer to its prior distribution and hence
propagating a full ABC posterior. As an example, we use the second the parameter is less informed which also means that it has less
emulatorfortheegresstimepresentedinSection2.1.3.Theegresstime impact regarding this data set. There is a strong correlation between
is the time that it takes for 200 pedestrians to leave the room. If we the first and third parameter, the free-flow speed and the obstacle
evaluatetheegresstimesforthefullABCposterior,theyvarybetween repulsion, concerning the data (Fig. 12(b)). Both parameters have a
about 110s and 330s, whereas for the point estimate we obtain only clearimpactontheflow:Theflowincreaseswiththefree-flowspeed
| about 330s | (compare | Fig. | 10). In | this case, | we obtain a conservative |     |                  |                 |          |            |     |        |        |
| ---------- | -------- | ---- | ------- | ---------- | ------------------------ | --- | ---------------- | --------------- | -------- | ---------- | --- | ------ | ------ |
|            |          |      |         |            |                          |     | and it decreases | with increasing | obstacle | repulsion. |     | With a | higher |
estimate for the egress times. If the point estimate finds the other obstacle repulsion, pedestrians keep a higher distance to the walls.
extremum at about 1.2m/s, leaving times would vary around 110s Consequently,theeffectivebottleneckwidthdecreaseswithincreasing
indicatingtooefficientegresscomparedtothefullposterior. obstaclerepulsion.Thecorrelationbetweentheparametersshowsthat
8

M.Gödeletal. SafetyScience147(2022)105586
Fig.11. ResultsofBayesianinferencewithABCthresholdof0.07342246(acceptancerate1%).
Fig.12. BivariateposteriorhistogramsobtainedwithABC(𝜖=0.07342246).
9

M.Gödeletal. SafetyScience147(2022)105586
thedataisbestrepresentedwhentheparametervaluefortheobstacle noninformative priors are often assumed due to a lack of knowledge.
repulsion is not chosen independently from the free-flow speed but Contrarytopointestimation,Bayesianinferencecanunveiltheshapeof
ideallywhenbotharesmallatthesametime. theposterior,evenfromanoninformativepriordistribution.Whenthe
NotethatthebasisforABCisthedistancemeasurewhichcompares posteriordistributionissymmetricandunimodal,apointestimatemay
allfivedatapointsoftheexperiments,correspondingtofivebottleneck be sufficient, provided that models include a stochastic component.
widths,withsimulations.Consequently,allevaluationsarerelativeto Nevertheless, if there is reason to doubt that the posterior is sym-
thedistancemeasure.Thismakesitmoredifficulttodrawconclusions metric and unimodal, we recommend performing Bayesian inference
ontheparameters.Itisalsoimportanttounderlinethattheparameter forcalibration.Ingeneral,theposteriordistributionsobtainedthrough
relationsdonotholdingeneral,butonlywithrespecttotheparticular Bayesianinferencecontainadditionalinformationabouttheparameter
datasetweusedforcalibration. and the calibration process that are pertinent to correctly assessing
This example is intended as a demonstration of principle. In our safetyrisksandthusneedtobeconsideredforsubsequentstudies.
example, we use five measures of the flow to calibrate three parame-
ters.Wesuggestusingmoredatainpracticalapplicationsforreliable CRediTauthorshipcontributionstatement
calibration.
Often experimental data is used to calibrate parameters that are MarionGödel:Conceptualization,Methodology,Software,Valida-
subsequently transferred to a different setting. Our results highlight tion, Formal analysis, Investigation, Data curation, Writing – original
thatthisapproachislimitedbytheamountofinformationcontainedin draft,Writing–review&editing,Visualization,Projectadministration,
thedata.Inthelastcasestudy,thepersonalspacestrengthisnotwell Funding acquisition. Nikolai Bode: Conceptualization, Methodology,
informed.Asafetyengineerwouldbeill-advisedtoapplythepersonal Writing–review&editing.GertaKöster:Writing–review&editing,
spacestrengthparameterobtainedfromthefivebottleneckstoasafety Supervision,Fundingacquisition.Hans-JoachimBungartz:Writing–
scenario where one expects a strong influence of people’s need for review&editing,Supervision.
personalspace.
Declarationofcompetinginterest
4. Conclusionandoutlook
The authors declare that they have no known competing finan-
In this work, we showed the benefits and limitations of using cial interests or personal relationships that could have appeared to
Bayesianinferencemethodsforcalibratingpedestriansimulationmod- influencetheworkreportedinthispaper.
els to empirical data at the example of Approximate Bayesian Com-
putation. We chose a bottleneck scenario because of its importance Acknowledgements
tosafetyengineeringandtheavailabilityofexperimentaldataforthe
calibration. M.G. would like to thank the German Academic Exchange Service
First, we calibrated the free-flow speed parameter of the Optimal (DAAD)andtheresearchofficeFORWINatMunichUniversityofAp-
StepsModel.Wecomparedtheresultstoacommonapproachforcali- pliedSciencesforprovidingfundingfortheresearchstayatUniversity
bration,thepointestimate.Whenpropagatingboth,thepointestimate of Bristol for the collaboration with N.B. All authors have read and
andthefullposteriorthroughthemodel,thevariationinthequantity agreedtothepublishedversionofthemanuscript.
ofinterestdependedmainlyonacentralparameterofABC,theuser-
defined tolerance 𝜖. Qualitatively, there was no significant difference Funding
between point estimate and Bayesian inference and therefore a point
estimateappearedsufficient. M.G. was supported by the German Federal Ministry of Education
Second,weadaptedthedesiredspeedinaSocialForceemulatorin and Research through the project S2 UCRE (grant no. 13N14463).
anegressscenariowithafaster-is-slowerdynamic.Bayesianinference G.K.wassupportedbytheGermanFederalMinistryofEducationand
revealedabimodalposteriordistributionthatthepointestimatecould ResearchthroughtheprojectOPMoPS(grantno.13N14562).TheAPC
notrecover.Consequently,apartoftheposteriordistributionwaslost was funded by the research office FORWIN at Munich University of
whenwereliedonpointestimation.Weevaluatedtheegresstimesfor AppliedSciencesHM.
theABCposteriorandthepointestimatetoemphasizetheimportance
of considering the full posterior distribution for subsequent studies. References
For the point estimate, the egress times only varied around a single
valueinsteadofdisplayingthecorrectbimodalshape.Thismeansthat Alahmadi,A.A.,Flegg,J.A.,Cochrane,D.G.,Drovandi,C.C.,Keith,J.M.,2020.Acom-
thephysicsofsafetyismisjudged,thategresstimesaremiscalculated, parisonofapproximateversusexacttechniquesforBayesianparameterinferencein
nonlinearordinarydifferentialequationmodels.R.Soc.OpenSci.7(3),191315.
and,evenworse,thataharmfulsideeffectofrushingevacueesmaybe
http://dx.doi.org/10.1098/rsos.191315.
completelyoverlookedbythesafetyengineerincharge.
Antonini, G., Bierlaire, M., Weber, M., 2006. Discrete choice models of pedestrian
Finally, we performed a multidimensional calibration with three walking behavior. Transp. Res. B 40 (8), 667–687. http://dx.doi.org/10.1016/j.
parameters, the free-flow speed, the personal space strength, and the trb.2005.09.006.
obstaclerepulsionintheOptimalStepsModel.Theuni-andbivariate Beaumont,M.A.,2010.ApproximateBayesiancomputationinevolutionandecology.
Annu.Rev.Ecol.Evol.Syst.41(1),379–406.http://dx.doi.org/10.1146/annurev-
posteriordistributionobtainedwithABCshowedthattwoparameters,
ecolsys-102209-144621.
free-flow speed and obstacle repulsion, were well informed by the Beaumont, M.A., Zhang, W., Balding, D.J., 2002. Approximate Bayesian computation
data, while the third parameter, the personal space strength, was not inpopulationgenetics.Genetics162(4),2025–2035,URL:https://www.genetics.
informed to the same degree. This exposes a need for caution when org/content/162/4/2025.
transferringcalibratedparametersfromonesafetyscenariotothenext. Berrou, J.L., Beecham, J., Quaglia, P., Kagarlis, M.A., Gerodimos, A., 2007. Cali-
bration and validation of the legion simulation model using empirical data. In:
In addition, the multivariate posterior revealed a strong correlation
Waldau,N.,Gattermann,P.,Knoflacher,H.,Schreckenberg,M.(Eds.),Pedestrian
betweenfree-flowspeedandobstaclerepulsion. andEvacuationDynamics2005.SpringerBerlinHeidelberg,Berlin,Heidelberg,pp.
Insummary,ourresultsshowthatusingBayesianinferencemethods 167–181.
for calibration make the application of crowd models more reliable Bode,N.,2020.Parametercalibrationincrowdsimulationmodelsusingapproximate
Bayesiancomputation.Collect.Dyn.5,http://dx.doi.org/10.17815/cd.2020.68.
even though Bayesian inference is computationally more demanding
Bode, N.W., Chraibi, M., Holl, S., 2019. The emergence of macroscopic interactions
thanpointestimationandthechoiceofpriordistributionsforparam-
betweenintersectingpedestrianstreams.Transp.Res.B119,197–210.http://dx.
eters as well as the choice of tolerances can be complex. In practice, doi.org/10.1016/j.trb.2018.12.002.
10

M.Gödeletal. SafetyScience147(2022)105586
Campanella, M.C., P.Hoogendoorn, S., Daamen, W., 2011. A methodology to cal- Metropolis, N., Rosenbluth, A.W., Rosenbluth, M.N., Teller, A.H., Teller, E., 1953.
ibrate pedestrian walker models using multiple-objectives. In: Peacock, R.D., Equation of state calculations by fast computing machines. J. Chem. Phys. 21,
Kuligowski,E.D.,Averill,J.D.(Eds.),PedestrianandEvacuationDynamics.Springer 1087–1092.
US,Boston,MA,pp.755–759. Robin, T., Antonini, G., Bierlaire, M., Cruz, J., 2009. Specification, estimation and
Chu, C.-Y., 2009. A computer model for selecting facility evacuation design using validationofapedestrianwalkingbehaviormodel.Transp.Res.B43(1),36–56.
cellular automata. Comput.-Aided Civ. Infrastruct. Eng. 24 (8), 608–622. http: http://dx.doi.org/10.1016/j.trb.2008.06.010.
//dx.doi.org/10.1111/j.1467-8667.2009.00619.x. Rudloff,C.,Matyus,T.,Seer,S.,2014.Comparisonofdifferentcalibrationtechniqueson
Corbetta, A., Muntean, A., Vafayi, K., 2015. Parameter estimation of social forces in simulateddata.In:Weidmann,U.,Kirsch,U.,Schreckenberg,M.(Eds.),Pedestrian
pedestriandynamicsmodelsviaaprobabilisticmethod.Math.Biosci.Eng.12(2), and Evacuation Dynamics 2012. Springer International Publishing, Cham, pp.
http://dx.doi.org/10.3934/mbe.2015.12.337. 657–672.
Daamen, W., Campanella, M., Hoogendoorn, S.P., 2013. Calibration of nomad pa- Ruggiero,L.,Charitha,D.,Xiang,S.,Lucia,B.,2018.Investigatingpedestriannavigation
rameters using empirical data. In: Kozlov, V.V., Buslaev, A.P., Bugaev, A.S., inindooropenspaceenvironmentsusingbigdata.Appl.Math.Model.62,499–509.
Yashina,M.V.,Schadschneider,A.,Schreckenberg,M.(Eds.),TrafficandGranular http://dx.doi.org/10.1016/j.apm.2018.06.014.
Flow’11.SpringerBerlinHeidelberg,Berlin,Heidelberg,pp.109–120. Rupprecht,T.,Klingsch,W.,Seyfried,A.,2011.Influenceofgeometryparameterson
Daamen, W., Hoogendoorn, S., 2010. Capacity of doors during evacuation condi- pedestrianflowthroughbottleneck.In:Peacock,R.D.,Kuligowski,E.D.,Averill,J.D.
tions.ProcediaEng.3,53–66.http://dx.doi.org/10.1016/j.proeng.2010.07.007,1st (Eds.),PedestrianandEvacuationDynamics.SpringerUS,pp.71–80.http://dx.doi.
ConferenceonEvacuationModelingandManagement. org/10.1007/978-1-4419-9725-8_7.
Daamen, W., Hoogendoorn, S., 2012. Calibration of pedestrian simulation model for Schadschneider,A.,2001.Cellularautomatonapproachtopedestriandynamics-theory.
emergency doors by pedestrian type. Transp. Res. Rec. 2316 (1), 69–75. http: In:Schreckenberg,M.,Sharma,S.D.(Eds.),PedestrianandEvacuationDynamics.
//dx.doi.org/10.3141/2316-08. Springer,pp.75–86.
Dias, C., Iryo-Asano, M., Nishiuchi, H., Todoroki, T., 2018. Calibrating a social Seer, S., Brändle, N., Ratti, C., 2014a. Kinects and human kinetics: A new approach
force based model for simulating personal mobility vehicles and pedestrian for studying pedestrian behavior. Transp. Res. C 48, 212–228. http://dx.doi.org/
mixed traffic. Simul. Model. Pract. Theory 87, 395–411. http://dx.doi.org/10. 10.1016/j.trc.2014.08.012.
1016/j.simpat.2018.08.002, URL: https://www.sciencedirect.com/science/article/ Seer, S., Rudloff, C., Matyus, T., Brändle, N., 2014b. Validating social force based
pii/S1569190X18301096.
modelswithcomprehensiverealworldmotiondata.Transp.Res.Procedia2,724–
Dias, C., Lovreglio, R., 2018. Calibrating cellular automaton models for pedestrians 732.http://dx.doi.org/10.1016/j.trpro.2014.09.080,TheConferenceonPedestrian
walkingthroughcorners.Phys.Lett.A382(19),1255–1261.http://dx.doi.org/10.
and Evacuation Dynamics 2014 (PED 2014), 22-24 October 2014, Delft, The
1016/j.physleta.2018.03.022.
Netherlands.
Geman,S.,Geman,D.,1984.Stochasticrelaxation,gibbsdistributions,andtheBayesian
Seitz,M.J.,Köster,G.,2012.Naturaldiscretizationofpedestrianmovementincontin-
restorationofimages.IEEETrans.PatternAnal.Mach.Intell.PAMI-6(6),721–741.
uousspace.Phys.Rev.E86(4),046108.http://dx.doi.org/10.1103/PhysRevE.86.
http://dx.doi.org/10.1109/TPAMI.1984.4767596.
046108.
Guo,R.-Y.,Huang,H.-J.,Wong,S.,2012.Routechoiceinpedestrianevacuationunder
Seyfried, A., Passon, O., Steffen, B., Boltes, M., Rupprecht, T., Klingsch, W., 2009.
conditionsofgoodandzerovisibility:Experimentalandsimulationresults.Transp.
Newinsightsintopedestrianflowthroughbottlenecks.Transp.Sci.43,395–406.
Res.B46(6),669–686.http://dx.doi.org/10.1016/j.trb.2012.01.002.
http://dx.doi.org/10.1287/trsc.1090.0263.
Guy,S.J.,vandenBerg,J.,Liu,W.,Lau,R.,Lin,M.C.,Manocha,D.,2012.Astatistical
Smith, R.C., 2014. Uncertainty Quantification: Theory, Implementation, and
similarity measure for aggregate crowd dynamics. ACM Trans. Graph. 31 (6),
Applications. In: Computational Science and Engineering, Society for Industrial
190:1–190:11.http://dx.doi.org/10.1145/2366145.2366209.
andAppliedMathematics,URL:http://www.cambridge.org/de/academic/subjects/
Haghani,M.,Sarvi,M.,2018.Crowdbehaviourandmotion:Empiricalmethods.Transp.
mathematics/mathematical-modelling-and-methods/uncertainty-quantification-
Res.B107,253–294.http://dx.doi.org/10.1016/j.trb.2017.06.017.
theory-implementation-and-applications.
Helbing,D.,Farkas,I.,Vicsek,T.,2000.Simulatingdynamicalfeaturesofescapepanic.
Song,X.B.,Lovreglio,R.,2021.Investigatingpersonalizedexitchoicebehaviorinfire
Nature407,487–490.http://dx.doi.org/10.1038/35035023.
accidents using the hierarchical Bayes estimator of the random coefficient logit
Hoogendoorn,S.P.,Daamen,W.,2006.Microscopicparameteridentificationofpedes-
model. Anal. Methods Accid. Res. 29, 100140. http://dx.doi.org/10.1016/j.amar.
trianmodelsandimplicationsforpedestrianflowmodeling.Transp.Res.Rec.1982
2020.100140.
(1),57–64.http://dx.doi.org/10.1177/0361198106198200108.
Steiner,A.,Philipp,M.,Schmid,A.,2007.Parameterestimationforapedestriansimula-
Hoogendoorn, S.P., Daamen, W., 2007. Microscopic calibration and validation of
tionmodel.In:SwissTransportResearchConference.URL:https://digitalcollection.
pedestrianmodels:Cross-comparisonofmodelsusingexperimentaldata.In:Schad-
zhaw.ch/handle/11475/14141.
schneider,A.,Pöschel,T.,Kühne,R.,Schreckenberg,M.,Wolf,D.E.(Eds.),Traffic
Taherifar,N.,Hamedmoghadam,H.,Sree,S.,Saberi,M.,2019.Amacroscopicapproach
andGranularFlow’05.SpringerBerlinHeidelberg,Berlin,Heidelberg,pp.329–340.
for calibration and validation of a modified social force model for bidirectional
Hussein,M.,Sayed,T.,2018.Amethodologyforthemicroscopiccalibrationofagent-
pedestrianstreams.Transp.A:Transp.Sci.15(2),1637–1661.http://dx.doi.org/
based pedestrian simulation models. In: 2018 21st International Conference on
10.1080/23249935.2019.1636156.
Intelligent Transportation Systems. ITSC, pp. 3773–3778. http://dx.doi.org/10.
Tang,M.,Jia,H.,2011.Anapproachforcalibrationandvalidationofthesocialforce
1109/ITSC.2018.8569395.
pedestrianmodel.In:Proceedings2011InternationalConferenceonTransportation,
Johansson,A.,Helbing,D.,Shukla,P.,2007.Specificationofthesocialforcepedestrian
modelbyevolutionaryadjustmenttovideotrackingdata.Adv.ComplexSyst.10, Mechanical,andElectricalEngineering.TMEE,pp.2026–2031.http://dx.doi.org/
271–288.http://dx.doi.org/10.1142/S0219525907001355. 10.1109/TMEE.2011.6199614.
Tavaré,S.,Balding,D.J.,Griffiths,R.C.,Donnelly,P.,1997.Inferringcoalescencetimes
Kleinmeier, B., Zönnchen, B., Gödel, M., Köster, G., 2019. Vadere: An open-source
simulationframeworktopromoteinterdisciplinaryunderstanding.Collect.Dyn.4, fromDNAsequencedata.Genetics145(2),505–518,URL:https://www.genetics.
http://dx.doi.org/10.17815/CD.2019.21. org/content/145/2/505.
Ko, M., Kim, T., Sohn, K., 2013. Calibrating a social-force-based pedestrian walking Toni,T.,Welch,D.,Strelkowa,N.,Ipsen,A.,Stumpf,M.P.,2009.ApproximateBayesian
model based on maximum likelihood estimation. Transportation 40 (1), 91–107. computation scheme for parameter inference and model selection in dynamical
http://dx.doi.org/10.1007/s11116-012-9411-z. systems.J.R.Soc.Interface6(31),187–202.http://dx.doi.org/10.1098/rsif.2008.
Liao,W.,Seyfried,A.,Zhang,J.,Boltes,M.,Zheng,X.,Zhao,Y.,2014.Experimental 0172.
study on pedestrian flow through wide bottleneck. Transp. Res. Procedia 2, 26– Voloshin, D., Rybokonenko, D., Karbovskii, V., 2015. Optimization-based calibration
33. http://dx.doi.org/10.1016/j.trpro.2014.09.005, The Conference on Pedestrian for micro-level agent-based simulation of pedestrian behavior in public spaces.
and Evacuation Dynamics 2014 (PED 2014), 22-24 October 2014, Delft, The Procedia Comput. Sci. 66, 372–381. http://dx.doi.org/10.1016/j.procs.2015.11.
Netherlands. 043,4thInternationalYoungScientistConferenceonComputationalScience.
Liddle,J.,Seyfried,A.,Klingsch,W.,Rupprecht,T.,Schadschneider,A.,Winkens,A., vonSivers,I.,2016.ModellierungsozialpsychologischerFaktoreninPersonenstromsim-
2009. An experimental study of pedestrian congestions: Influence of bottleneck ulationen-InterpersonaleDistanzundsozialeIdentitäten.(Ph.D.thesis).Technische
widthandlength.arXiv0911.4350(v2),URL:http://arxiv.org/abs/0911.4350. Universität München, URL: https://mediatum.ub.tum.de/doc/1303742/1303742.
Liddle,J.,Seyfried,A.,Steffen,B.,Klingsch,W.,Rupprecht,T.,Winkens,A.,Boltes,M., pdf.
2011.Microscopicinsightsintopedestrianmotionthroughabottleneck,resolving vonSivers,I.,Köster,G.,2015.Dynamicstridelengthadaptationaccordingtoutility
spatialandtemporalvariations.arXiv1105.1532(v1),URL:http://arxiv.org/abs/ and personal space.Transp. Res. B 74, 104–117.http://dx.doi.org/10.1016/j.trb.
1105.1532. 2015.01.009.
Liu, S., Lo, S., Ma, J., Wang, W., 2014. An agent-based microscopic pedestrian flow Weidmann, U., 1993. Transporttechnik Der FussgäNger, second ed. In: Schriftenreihe
simulationmodelforpedestriantrafficproblems.IEEETrans.Intell.Transp.Syst. des IVT, vol. 90, Institut für Verkehrsplanung, Transporttechnik, Strassen- und
PP(99),1–10. Eisenbahnbau(IVT)ETH,Zürich,http://dx.doi.org/10.3929/ethz-b-000242008.
Lovreglio,R.,Ronchi,E.,Nilsson,D.,2015.Calibratingfloorfieldcellularautomaton Wolinski,D.,J.Guy,S.,Olivier,A.-H.,Lin,M.,Manocha,D.,Pettré,J.,2014.Parameter
modelsforpedestriandynamicsbyusinglikelihoodfunctionoptimization.Physica estimation and comparative evaluation of crowd simulations. Comput. Graph.
A438,308–320.http://dx.doi.org/10.1016/j.physa.2015.06.040. Forum33(2),303–312.http://dx.doi.org/10.1111/cgf.12328.
11

M.Gödeletal. SafetyScience147(2022)105586
Zeng, W., Chen, P., Yu, G., Wang, Y., 2017. Specification and calibration of a Zeng,W.,Nakamura,H.,Chen,P.,2014.Amodifiedsocialforcemodelforpedestrian
microscopicmodelforpedestriandynamicsimulationatsignalizedintersections:A behavior simulation at signalized crosswalks. Procedia - Soc. Behav. Sci. 138,
hybridapproach.Transp.Res.C80,37–70.http://dx.doi.org/10.1016/j.trc.2017. 521–530. http://dx.doi.org/10.1016/j.sbspro.2014.07.233, The 9th International
04.009. ConferenceonTrafficandTransportationStudies(ICTTS2014).
12