|            |     | Comparing |     |            | Robust |       | Optimization   |             | Approaches |         |                |     | for |     |
| ---------- | --- | --------- | --- | ---------- | ------ | ----- | -------------- | ----------- | ---------- | ------- | -------------- | --- | --- | --- |
| Addressing |     |           |     | Hydrologic |        |       | Model          | Uncertainty |            | in      | Infrastructure |     |     |     |
|            |     | Planning: |     |            | A      | Green | Infrastructure |             |            | Example |                |     |     |     |
Jared D. Smith, Ph.D.1; Julianne D. Quinn, Ph.D.2; and Lawrence E. Band, Ph.D.3
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
Abstract: Water resources planning is dependent on hydrologic models to estimate flows and storage in candidate engineering designs.
However, such models are calibrated with limited flow data relative to the many model parameters. This may result in different equifinal
parameterizationsthatimplydifferentoptimaldesigns.Toassessifandhowthisuncertaintyshouldbeconsidered,wecomparethreemethods
formultiobjectiveoptimizationofgreeninfrastructure(GI):onethatdesignstothemostlikelyparameterizationandtworobustalternatives
thatuseseverallikelyparameterizationswith(1)likelihood-weightedobjectivefunctions,and(2)min-maxobjectivefunctions.Toevaluate
these methods, we set synthetic truevalues for model parameters, use them to simulate observed streamflow, and then use Bayesian cal-
ibrationtoestimateparametricuncertainty.Wecompareresultsfromoptimizationtothesyntheticparameterizationagainstthethreealter-
natives. The GI optimizations aim to minimize flooding, low-flow intensification, and cost. We find that the two robust methods provide
objectivevaluesanddecisionsthatareclosertothoseoptimizedtothesynthetictruth,demonstratingvalueinconsideringhydrologicmodel
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
DOI: 10.1061/JWRMD5.WRENG-6729. © 2025 American Society of Civil Engineers.
| uncertainty | in  | water resource |     | system designs. |     |     |     |     |     |     |     |     |     |     |
| ----------- | --- | -------------- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Introduction uncertainty of future changes (e.g., climate, population growth)
(WebberandSamaras2022).Althoughuncertaintyinfuturechange
| Water resources     |     | engineers | develop    | plans | for        | new water | manage-     |                 |          |        |        |               |     |               |
| ------------------- | --- | --------- | ---------- | ----- | ---------- | --------- | ----------- | --------------- | -------- | ------ | ------ | ------------- | --- | ------------- |
|                     |     |           |            |       |            |           |             | often dominates | thetotal | model  | output | uncertaintyat |     | longertime-   |
| ment infrastructure |     | and       | operations | using | hydrologic |           | models that |                 |          |        |        |               |     |               |
|                     |     |           |            |       |            |           |             | scales (Vaghefi | et al.   | 2019), | model  | uncertainty   | can | have a nonne- |
estimatewater flows, storage, and water quality for candidate de- gligible contribution to the total uncertainty in future simulations,
| signs. Hydrologic |     | models | are | subject | to a variety | of  | uncertainty |     |     |     |     |     |     |     |
| ----------------- | --- | ------ | --- | ------- | ------------ | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
particularlyinthenearterm(Lehneretal.2020)andforextremes
| sources | (Vrugt | 2016), | including | spatially | limited |     | observations |                 |        |        |     |     |     |     |
| ------- | ------ | ------ | --------- | --------- | ------- | --- | ------------ | --------------- | ------ | ------ | --- | --- | --- | --- |
|         |        |        |           |           |         |     |              | (Steinschneider | et al. | 2012). |     |     |     |     |
formodelcalibration,whichoftenleadstoequifinalityintheesti-
Robustoptimizationoverequifinalmodelparameterizationshas
mated model structure and parameters (Beven and Freer 2001). been used in a couple of studies to address model uncertainty in
| Equifinal | parameterizations |     | provide | similar | model | output | values |                  |     |            |     |        |                  |         |
| --------- | ----------------- | --- | ------- | ------- | ----- | ------ | ------ | ---------------- | --- | ---------- | --- | ------ | ---------------- | ------- |
|           |                   |     |         |         |       |        |        | decision-making. | Jia | and Culver |     | (2006) | used generalized | likeli- |
atlocationswithobservations,butcanprovidedifferentvalueselse-
|     |     |     |     |     |     |     |     | hood uncertainty | estimation |     | (GLUE) | (Beven | and | Binley 1992) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------- | ---------- | --- | ------ | ------ | --- | ------------ |
where(Smithetal.2022).Thiscouldhaveproximateconsequences
|     |     |     |     |     |     |     |     | to characterize | hydrologic | model |     | parameter | uncertainty, | followed |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | ---------- | ----- | --- | --------- | ------------ | -------- |
onengineeringdesignsifequifinalparameterizationsimplydiffer- byafuzzylikelihood-weightedmultiobjectiveoptimizationofspa-
entoptimalsitesordesignspecificationsduetotheuncertaintyin
tialpollutantloaddistributionstomeetwaterqualityrequirements.
modeloutputsacrossawatershed.Wepresentandcomparediffer-
Williamsetal.(2020)usedmultiobjectiveoptimizationtocalibrate
| ent optimization |     | methods | to  | discover | engineering |     | designs for |     |     |     |     |     |     |     |
| ---------------- | --- | ------- | --- | -------- | ----------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
anagent-basedmodeltomaximizefitanddiversityintheparameter
hydrologic models with uncertain parameters. space, then evaluated alternativemanagement plans across the di-
Characterizingmodeluncertaintyhasbeenstudiedfordecadesin
verseparameterizations.Neitherofthesestudiescomparetheirop-
| hydrological | sciences | (Herrera |     | et al. 2022), | yet | it is rarely | consid- |             |                |            |     |     |           |                  |
| ------------ | -------- | -------- | --- | ------------- | --- | ------------ | ------- | ----------- | -------------- | ---------- | --- | --- | --------- | ---------------- |
|              |          |          |     |               |     |              |         | timizations | to alternative | approaches |     | and | therefore | it is unclear if |
eredinrobustoptimizationstudieswithinthewaterresourceplan-
|     |     |     |     |     |     |     |     | using an | approach that | is robust | to  | different | model | parameteriza- |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------------- | --------- | --- | --------- | ----- | ------------- |
ning and management literature (Herman et al. 2020; Tebyanian tions leads to better decisions than optimizing to a single most
| et al. 2022), | where | the | focus of | robustness | analyses | is  | more com- |     |     |     |     |     |     |     |
| ------------- | ----- | --- | -------- | ---------- | -------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
likelyparameterization.Wethereforeaimtoaddressthefollowing
| monly on | discovering |     | designs | that perform | well | under | the deep |                    |     |              |     |            |      |               |
| -------- | ----------- | --- | ------- | ------------ | ---- | ----- | -------- | ------------------ | --- | ------------ | --- | ---------- | ---- | ------------- |
|          |             |     |         |              |      |       |          | research question: | Do  | optimization |     | approaches | that | are robust to |
modeledstreamflowuncertaintiesprovidebettersolutionsthanap-
1Visiting
Scholar, Dept. of Civil and Environmental Engineering, proaches that ignore streamflow uncertainties?
| Univ. of | Virginia, | Charlottesville, |     | VA 22904 | (corresponding |     | author). |     |     |     |     |     |     |     |
| -------- | --------- | ---------------- | --- | -------- | -------------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
Toaddressthisquestion,werelyonmanuallyselectedsynthetic
ORCID:https://orcid.org/0000-0003-3124-8255.Email:jared.d.smith485@
truevaluesforhydrologicmodelparameterssowecanevaluatethe
gmail.com
2Assistant performance of Pareto optimal solutions that are discovered from
|     | Professor, | Dept. | of  | Civil and | Environmental |     | Engineering, |     |     |     |     |     |     |     |
| --- | ---------- | ----- | --- | --------- | ------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
traditionalandrobustoptimizationapproachesrelativetothesolu-
| Univ. of | Virginia, | Charlottesville, |     | VA 22904. | ORCID: | https://orcid.org |     |     |     |     |     |     |     |     |
| -------- | --------- | ---------------- | --- | --------- | ------ | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- |
/0000-0001-7806-4416.Email: jdq6nn@virginia.edu tions discovered using the true parameterization. We define tradi-
3ErnestH.ErnProfessorofEnvironmentalScience,Dept.ofEnvironmental
tionaloptimizationasusingonlythemostlikelyparametervalues
Science, Dept. of Civil and Environmental Engineering, Univ. of Virginia, thatarediscoveredduringmodelcalibration.Weconsidertwocom-
Charlottesville,VA22904.Email:leb3t@virginia.edu petingrobustoptimizationstrategies:multiobjectiverobustoptimi-
Note.ThismanuscriptwassubmittedonJune17,2024;approvedon
|     |     |     |     |     |     |     |     | zation (MORO) | (Bartholomew |     | and | Kwakkel | 2020; | Shavazipour |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | ------------ | --- | --- | ------- | ----- | ----------- |
March19,2025;publishedonlineonJuly9,2025.Discussionperiodopen
etal.2021)acrossalikelihood-weightedaverageoftheobjectives
untilDecember9,2025;separatediscussionsmustbesubmittedforindi-
obtainedfromseverallikelyparameterizations,andamin-maxro-
vidualpapers.ThispaperispartoftheJournalofWaterResourcesPlan-
ning andManagement,©ASCE,ISSN0733-9496. bust optimization (MinMax) that considers minimizing the worst
| ©ASCE |     |     |     |     |     |     | 04025042-1 |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --------------------------- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

obtainedobjectivevalueacrossthelikelyparameterizations(Wald
1949).TheMinMaxapproachisalsoaMOROapproach;itsimply
differsinitsobjectiveweightingscheme.Theserobustoptimization
choicesaremotivatedbypreviousstudiesthatdemonstratemean-
ingfuldifferencesindiscoveredsolutionsfromthesetypesofprob-
lemformulations(Quinnetal.2017;GiulianiandCastelletti2016;
| McPhail        | et al.   | 2018).        |                |          |                       |                      |     |     |     |     |     |     |     |     |
| -------------- | -------- | ------------- | -------------- | -------- | --------------------- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| We consider    |          | as an example |                | a common | multiobjectiveproblem |                      |     |     |     |     |     |     |     |     |
| of controlling | flooding |               | in a watershed |          | using                 | green infrastructure |     |     |     |     |     |     |     |     |
(GI)(Fletcheretal.2015).Weuseahydrologicmodeltoestimate
flowsinthewatershed,andweareinterestedinGIportfolios(spa-
| tial allocations) |          | that are | robust  | to the    | uncertainty | in  | simulated    |     |     |     |     |     |     |     |
| ----------------- | -------- | -------- | ------- | --------- | ----------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
| streamflows.      | Numerous |          | studies | have been | published   |     | on the topic |     |     |     |     |     |     |     |
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
ofmultiobjectiveGIoptimization,oftenforuseaswaterquantityor
qualitycontrolmeasures;however,arecentreviewofsuchstudies
byTebyanianetal.(2022)foundonlytwoexamplesthatemployed
| multiobjective | robust     | optimization |              | and | neither | considered | robust-    |     |     |     |     |     |     |     |
| -------------- | ---------- | ------------ | ------------ | --- | ------- | ---------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
| ness to        | hydrologic | model        | uncertainty. |     | GI and  | other      | low-impact |     |     |     |     |     |     |     |
development strategies have become popular solutions for flood Fig. 1. (a) The three objectives usedfor our optimization study; and
| control while | increasing    |     | green   | space in    | communities, |                     | often at a |                  |     |           |               |     |              |     |
| ------------- | ------------- | --- | ------- | ----------- | ------------ | ------------------- | ---------- | ---------------- | --- | --------- | ------------- | --- | ------------ | --- |
|               |               |     |         |             |              |                     |            | (b) the expected |     | impact of | reforestation | on  | streamflows. |     |
| reduced       | cost compared |     | to more | traditional |              | gray infrastructure |            |                  |     |           |               |     |              |     |
| (Golden       | and Hoghooghi |     | 2018).  | GI helps    | reduce       | the                 | impact of  |                  |     |           |               |     |              |     |
urbanization onincreased impervioussurfacesand subsequent in- solutionbycomputingthedeviationfromthevalueobtainedforthe
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
| creases in | flood    | peaks, | with a   | recent study | estimating |     | that a 1%   |                   |     |          |                     |           |                        |     |
| ---------- | -------- | ------ | -------- | ------------ | ---------- | --- | ----------- | ----------------- | --- | -------- | ------------------- | --------- | ---------------------- | --- |
|            |          |        |          |              |            |     |             | parameterizations |     | usedin   | the optimizationand |           | thevalueobtained       |     |
| increase   | in urban | land   | leads to | an expected  | 2%–5%      |     | increase in |                   |     |          |                     |           |                        |     |
|            |          |        |          |              |            |     |             | from running      | the | solution | on the              | synthetic | true parameterization. |     |
floodmagnitudes(Blumetal.2020).Partlyinresponsetourbani-
|     |     |     |     |     |     |     |     | Each optimization |     | can be | described | generally | by Eq. (1) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ------ | --------- | --------- | ---------- | --- |
zation,municipalitiesacrosstheUnitedStateshavecreatedgoalsto
|          |            |     |        |            |         |            |     |     |     | D(cid:1) | ¼argminJfðDÞ |     |     | ð1Þ |
| -------- | ---------- | --- | ------ | ---------- | ------- | ---------- | --- | --- | --- | -------- | ------------ | --- | --- | --- |
| make the | percentage | of  | runoff | that flows | through | stormwater | GI  |     |     |          |              |     |     |     |
D
| about 10%–20%, |     | including | Baltimore |     | County, | Maryland, | where |     |     |     |     |     |     |     |
| -------------- | --- | --------- | --------- | --- | ------- | --------- | ----- | --- | --- | --- | --- | --- | --- | --- |
D(cid:1)
our example watershed is located (Pennino et al. 2016). where = matrix of the Pareto optimal set of decision variable
We consider reforestation as a type of GI that provides flood vectors(GIportfolios)fromthesetofpossiblevectorsD(defined
|          |            |           |        |               |          |               |             | in “Decision | Variables: |            | Possible         | Reforestation | Locations”);   | and |
| -------- | ---------- | --------- | ------ | ------------- | -------- | ------------- | ----------- | ------------ | ---------- | ---------- | ---------------- | ------------- | -------------- | --- |
| control  | (Penning   | et al.    | 2023). | In this       | study,   | reforestation | with        |              |            |            |                  |               |                |     |
|          |            |           |        |               |          |               |             | Jf = vector  | of         | objectives | for optimization |               | formulation f. |     |
| a native | needleleaf | evergreen |        | tree species, | Virginia |               | pine (Pinus |              |            |            |                  |               |                |     |
virginiana),istheonlytypeofGIconsidered,soweuseGItomean The objectives for the synthetic and traditional optimizations
reforestationthroughoutthepaper.Apossibleconsequenceofrefor- have a similar format. The synthetic optimization seeks to find
theParetosetusingthesynthetictrueparameterset,whilethetradi-
estingawatershedisexacerbatinglowflows(Buecheletal.2022),
|     |     |     |     |     |     |     |     | tional optimization |     | seeks | to find | the Pareto | set for the estimated |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------- | --- | ----- | ------- | ---------- | --------------------- | --- |
whichcouldcontributetoecologicalconsequences(Poffetal.1997)
|             |       |               |     |         |            |          |        | maximum | a posteriori | (MAP) | parameterization. |     | These objectives |     |
| ----------- | ----- | ------------- | --- | ------- | ---------- | -------- | ------ | ------- | ------------ | ----- | ----------------- | --- | ---------------- | --- |
| and earlier | onset | of hydrologic |     | drought | conditions | (Penning | et al. |         |              |       |                   |     |                  |     |
2023).Wethereforeexpecttrade-offsbetweenthesetwoobjectives are described mathematically by Eqs. (2) and (3)
andacostobjective.Anoverviewofthemodelingobjectivesforour
|     |     |     |     |     |     |     |     |     |     |     | JM AP ¼J |     |     | ð2Þ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- |
|     |     |     |     |     |     |     |     |     |     |     | i        | i;θ |     |     |
exampleoptimizationproblemisprovidedinFig.1.Furtherdetails MAP
a b o u t t h e o b j e c t iv e s a n d t h e e xp er im e n t a l d esign of the optimiza- JS yn
|     |     |     |     |     |     |     |     |     |     |     | ¼J  | i;θ |     | ð3Þ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ti o n s a r e p r o v i d e d i n t h e f o llo w in g se c t i o n . i Syn
|     |     |     |     |     |     |     |     | whereJ  | andJ           | =valuesoftheithobjectiveobtainedfrom |       |          |                       |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | -------------- | ------------------------------------ | ----- | -------- | --------------------- | --- |
|     |     |     |     |     |     |     |     |         | i;θ MAP        | i;θ Syn                              |       |          |                       |     |
|     |     |     |     |     |     |     |     | running | the hydrologic |                                      | model | with the | MAP parameterization, |     |
Methods θ , and synthetic parameterization, θ , respectively.
|     |     |     |     |     |     |     |     | MAP     |        |              |     |            | Syn          |      |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------ | ------------ | --- | ---------- | ------------ | ---- |
|     |     |     |     |     |     |     |     | The two | robust | optimization |     | approaches | are MORO and | Min- |
Experimental Design: Optimization Approaches Max. The MORO approach minimizes the likelihood-weighted
averageoftheobjectivevaluesobtainedfromasetoflikelyhydro-
Weaimtobenchmarktheperformanceoftworobustoptimization
|                                                           |     |     |     |     |     |     |     | logic model | parameterizations, |     |     | Θ, as shown | in Eq. (4) |     |
| --------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----------- | ------------------ | --- | --- | ----------- | ---------- | --- |
| approachesandatraditionaloptimizationapproachusinganexam- |     |     |     |     |     |     |     |             |                    |     | X   |             |            |     |
L
pleGIoptimizationproblem.Weallocatethesamecomputational JM ORO P θ J ð4Þ
|                                                          |     |     |     |     |     |     |     |     |     | i   | ¼   |     | i;θ |     |
| -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| timetoeachoptimizationapproachtoallowforafaircomparison. |     |     |     |     |     |     |     |     |     |     |     |     | L θ |     |
|                                                          |     |     |     |     |     |     |     |     |     |     | θ∈Θ | θ∈Θ |     |     |
Toenablebenchmarking,weselectsynthetictrueparametervalues
forahydrologicmodel(describedin“HydrologicModelDescrip- where J = value of the ith objective for the parameterization θ;
i;θ
tion:RHESSys”),andrunaGIoptimizationusingthisparameter- andL θ=likelihoodoftheparameterization.TheMinMaxapproach
|     |     |     |     |     |     |     |     | minimizes | [Eq. | (1)] the | maximum | (worst | case) objective | values |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---- | -------- | ------- | ------ | --------------- | ------ |
izationtoestimateasynthetictrueParetofrontofoptimalsolutions.
The other approaches first develop estimates of these true param- obtainedacrossseverallikelyhydrologicmodelparameterizations,
eters,andthenoptimizeGIportfoliosusingmodelrunswithoneor as shown in Eq. (5)
more estimated parameterizations. We evaluate how much the so- JM inMax ¼maxðJi;ΘÞ ð5Þ
i
lutionsdiscoveredbytheoptimizationapproachesdeviatefromthe
synthetic true solutions in terms of both their decisions (amount whereJi;Θ =vectorofvaluesfortheithobjectivethatisobtained
of GI and GI spatial locations) and objectives (flood reduction forasinglecandidateGIportfoliothatisevaluatedoneachofthe
Θ.
andlow-flowexacerbation).Wecompareobjectivevaluesforeach hydrologic model parameterizations in
| ©ASCE |     |     |     |     |     |     | 04025042-2 |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --------------------------- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

TheMOROapproachconsidersawidersampleofpossiblepa- from jobs that they allocate to workers that run the hydrologic
rameterizations than the MAPapproach while being weighted to- modelforeachcandidateGIportfolio.Thecomputationalresource
ward the MAP, whereas the MinMax approach is only concerned weusedhadnodeswith20totalcores whenwebeganthisstudy,
withtheworstcasescenario.Weconsidertheworstcasescenario andwecoulduseamaximumof45nodes.Weneededonecoreasa
independentlyforeachobjective,suchthatdifferentparameteriza- controller, two cores as managers, and the remaining cores were
tionscouldprovidetheworstcasefloodingandlow-flowobjective available as workers (448 and 449 per manager). The synthetic
values.Weexplorewhichparameterizationsprovidetheworstcase and MAP optimizations utilized all available workers to run the
scenarioforeachMinMaxParetosolutiontoguideinterpretationof hydrologicmodel,computeobjectives,andsendtheirvaluesback
the optimization results. to their managers. The robust optimizations used workers to spin
off parallel jobs that ran the hydrologic model with the selected
Selection of Likely Parameterizations
parameterizations (one job per parameterization) and sent the re-
Robust optimizations are limited by available computational re-
sulting objective values back to their manager. We made minor
sources, so considering a large number of posterior samples in
modifications to theBorgalgorithm to enable thefunctionality of
Θ may be infeasible. We used a method to reduce the estimated
therobustoptimizationmethod[e.g.,passingtheworkerIDnum-
posterior to several representative yet unique samples, which is
ber, manager ID number, and the number of function evaluation
similar in concept to diverse model calibration (DMC) presented
(NFE)tothesolver].BecauseeachevaluationofaGIsolutionus-
in Williams et al. (2020). We use a two-step approach: (1) model
ing the robust optimization approaches required nine model runs,
performance metric-based screening of parameterizations, and
one for each parameterization, we could complete about 1/9th as
(2) k-means clustering to discover clusters of parameterizations
manyevaluationsofGIsolutionswiththeseapproachesforafixed
with similar characteristics. We first selected higher performing computational time relative to the synthetic and MAP optimiza-
model parameterizations from the posterior using a threshold of
tions. We used a 3-day computational time on 900 cores for all
at least 0.7 Nash-Sutcliffe efficiency (NSE) (Nash and Sutcliffe
experiments, which was the maximum allowed on the Rivanna
1970) for the log of streamflow. We used the log of streamflow
HPCatthetimeofthisstudy.WeshowinFig.S6thateachofthe
becausetheNSEforlogshaslowervariabilityandislesssensitive optimizations were leveling off in their hypervolume indicator of
topoorlyfittingextremes(Lamontagneetal.2020).Thissteponly
convergencebeforethetotalNFEwasreached,whichsuggeststhat
removed14%oftheposteriorsamplesthatwerelargelyinthebe-
the reported Pareto solutions represent a converged front.
ginningoftheMarkovchainsusedforposteriorestimation,sothis
step effectively served as a performance-based burn-in method.
Wethenappliedk-meansclusteringtotheremainingparameter- Optimization Objectives
izations and evaluated the clustering performance using the total
The flooding and low-flow objectives rely on the summation of
within-cluster sum of squared errors for one (no clustering) to
flows belowand above a quantile threshold, as shown in Eqs. (6)
40clusters(Fig.S1).About50%reductioninerrorrelativetousing
and (7)
oneclusterwasachievedusing12clusters,andabout67%reduc-
tion was achieved using 40 clusters. There were small improve- XT
m th e e n U ts ni f v ro er m sit 2 y 0 of to V 4 ir 0 gi c n l i u a s ’s te R rs i . va W nn e a p H er i f g o h r - m P e e d rfo th rm e a o n p c t e im C i o za m ti p o u n tin on g Q Flood ðQÞ¼ t¼1 Q t 1ðQ t ≥Q θ 95 Þ ð6Þ
(HPC)cluster.Whenwebeganthisstudy,theRivannaHPChad20
corespernode.Tomaximizecomputationalefficiencyoftherobust XT
optimizationsundertheconfigurationofthiscluster,weconsidered Q LowFlow ðQÞ¼ Q t 1ðQ t ≤Q θ 5 Þ ð7Þ
using either 9 or 19 parameterizations (one or two worker cores t¼1
running 19 or 9 parallel computations, respectively). The runtime whereQ andQ =summationofsimulatedstreamflows,
of one simulation was close to 1 h for our problem, so we deter- Q t,over F T loo t d imestep L s ow t F h lo a w tmeetthefloodingandlow-flowthresh-
mined that about 7,000 function evaluations could be completed oldsdefinedbyQ θ andQ θ ,the95thand5thpercentiles,respec-
with nine parameterizations and 3,500 could be completed with tively. The indicato 95 r functio 5 n, 1, is equal to 1 when Q t meets the
19 parameterizations within the time limits of the HPC cluster. thresholdand0otherwise.TheQ θisthestreamflowfromahydro-
We decided to use nine parameterizations to increase the chance logicmodelparameterization,θ,withoutGIadded.Therefore,the
ofParetofrontconvergencewithintheallocatedtime.Nineclusters
valuesofthesequantilethresholdsvaryforeachmodelparameter-
reduced the within-cluster variance by 45% compared to a single
ization. The synthetic optimization uses the synthetic true param-
cluster. eterization,theMAPoptimizationusestheMAPparameterization,
To select the nine parameterizations, we computed the Euclid-
andtheMOROandMinMaxoptimizationsuseseveralparameter-
eandistancefrom eachparameterization inaclustertothecluster izations, with each objective computed relative to the Q θ for that
centerandselectedtheparameterizationwiththesmallestdistance.
parameterization.
The cluster with the MAP sample used the MAP instead of the
The flooding and low-flow objectives describe the relative
cluster center.
change caused by adding GI, as shown in Eqs. (8) and (9)
Computational Implementation
W mu e lt u io se b d jec th ti e ve m e u v lt o im lu a ti n o a n g a e r r y (m al a g s o t r e i r t ) hm imp fo le r m o e p n t t i a m tio iz n at o io f n th ( e H B ad o k rg a J Flood;θ ¼
Q
Flood
ðQ
Q G F I lo
Þ
o
−
d ðQ
Q
θ F Þ lood
ðQ θÞ
ð8Þ
andReed2013,2015).Ourapproachusedtwomanagersthatpro-
v
sh
id
o
e
w
d
n
si
t
m
o
u
o
l
u
ta
t
n
p
e
e
o
rf
u
o
s
rm
sea
m
rc
e
h
t
e
h
s
od
fo
s
r
th
P
a
a
t
re
u
to
til
s
iz
o
e
lut
o
i
n
o
e
ns
m
, w
an
h
a
ic
g
h
er
h
w
as
h
b
en
een
a J LowFlow;θ ¼
Q
LowFlow Q
ðQ
L G ow I
Þ
Fl
−
ow
Q
ðQ L θ ow Þ Flow
ðQ θÞ
ð9Þ
largenumber ofcores areavailable (Zatarain Salazar etal. 2017).
Forthis approach, a controllercore assembles global Paretosolu- whereJ Flood;θandJ LowFlow;θ=floodingandlow-flowobjectivesfor
tions from local solutions that are provided by each manager. parameterization θ, respectively; and Q = simulated streamflow
GI
The managers assemble local Pareto solutions that are provided with GI added. Finally, we consider the GI cost to be directly
©ASCE 04025042-3 J.WaterResour.Plann.Manage.
J. Water Resour. Plann. Manage., 2025, 151(9): 04025042
.62/21/11
no
ytisrevinU
ijgnoT
yb
gro.yrarbilecsa
morf
dedaolnwoD
.seigolonhcet
ralimis
ro
ecnegilletni
laicifitra
fo
gniniart
dna
gninim
atad
dna
txet
rof
sthgir
gnidulcni
,devreser
sthgir
lla
;ECSA
thgirypoC

proportional to the number of trees planted, N , as shown in physicallybasedspatiallydistributedhydrologicmodelinanopti-
GI
Eq. (10) mization with hundreds of decision variables could result in a
Pareto front that would not converge within our resource limits.
J ¼N ð10Þ
Cost GI So, we reduced the optimization domain to the two northernmost
hillslopes (Fig. 2), which have similar relative land cover propor-
Thecostisthesameforallhydrologicmodelparameterizations.
tions as the full watershed. We further simplified the number of
decision variables using elevation-based quantile cutoffs that
Decision Variables: Possible Reforestation Locations approximate upslope, midslope, and downslope areas [Fig. 2(b)].
These areas represent different local ecoregions within which the
Our example study uses the Baisman Run watershed, whose land
effectivenessofreforestationisexpectedtodiffer(Hungetal.2020;
coverandpossibleGIreforestationlocationsareprovidedinFig.2.
Fan et al. 2019).
The lower two-thirds of the watershed is primarily undeveloped
Theoptimizeddecisionvariablesaretheproportionofthearea
deciduousforest,whiletheupperthirdofthewatershedhasexur-
toreforestineachofthehillslopeecoregions,resultinginatotalof
bandevelopment[Fig.2(a)].Therearetwopowerlinesthatappear
assouthwest–northeasttrendinglineargrasscover.BaismanRunis six decision variables. This formulation of the decision variables
allows for more flexibility to implement the resulting solutions.
located about 20 km north-northwest of Baltimore, and is part of
However, using this approach, the same combination of decision
the larger Chesapeake Bay watershed. Baltimore County plans to
variables could lead to different objective values. We evaluated
have10%ofrunoffdrainthroughGIby2030(Penninoetal.2016),
the uncertainty in flooding and low-flow objectives [Eqs. (8)
which partly motivates the choice of this watershed.
and(9)]thatresultsfrom100randomallocationsofGIwithineach
We consider possible GI locations to be areas with at least
9 m2 square,contiguousgrasscoverwithina900 m2 modelpixel oftheecoregionsusingseveralhypotheticaldecisions(20%,40%,
60%, and 80% GI; Fig. S2) and account for uncertainty in these
[Fig. 2(b)]. Additional constraints placed on the GI locations
objectives in the optimization using an epsilon tolerance level
include (1) buffers around power lines (15 m), major roads (8 m)
(O’Neil-Dunne and Grove. 2004), and any existing infrastructure (Laumanns et al. 2002; Hadka and Reed 2013) on the objectives.
(2 m) based on local guidelines; and (2) a minimum of 150 m2 Thetoleranceleveldescribesthedifferenceinobjectivevaluesthat
totalareaforsepticsystemleachfields(modelpixelsnearhouses) is practically similar, in this case due to uncertainty in the GI lo-
based on typical water loadings for a five-person household cations. Basedon this experiment,we set theepsilon tolerance of
(InspectAPedia 2024). the flooding and low-flow objectives to 0.015. We also used an
While we could use every model pixel with a possible GI epsilon tolerance of one tree for the cost objective [Eq. (10)].
locationas adecisionvariableintheoptimization,itwould likely
be challenging to implement any discovered set of GI locations
Hydrologic Model Description: RHESSys at the modeled spatial scale due to factors not considered in
theoptimization(e.g.,localbuy-infromhomeowners,permitting). WeusedtheRegionalHydro-EcologicSimulationSystem(RHESSys)
Additionally, we thought the computation time needed to run a tosimulatestreamflowsacrossthewatershed(TagueandBand2004).
76.7W 76.68W
N94.93
N84.93
N74.93
Impervious
Forested
Grass
Possible GI Patches
Upslope
Suburban Hillslope Outline Midslope
N Selected for Optimization Downslope
WGS84 Stream No GI Possible
76.7W 76.68W
N94.93
N84.93
N74.93
N
WGS84
(a) (b)
Fig.2.TheBaismanRunwatershednearBaltimore,showing(a)1m2 resolutionlandcoverfrom2013to2014(ChesapeakeBayProgram2023);
and(b)900m2modelingresolutionshowingpossibleGIreforestationlocations.Theexurbanareaselectedforouroptimizationexperimentisthetwo
northernmostoutlinedsubwatersheds.Watershedandsubwatershedboundarylinesarefromshapefilesthatwecreatedwithwatersheddelineations
from the GIS2RHESSys software (Lin 2019a).
©ASCE 04025042-4 J.WaterResour.Plann.Manage.
J. Water Resour. Plann. Manage., 2025, 151(9): 04025042
.62/21/11
no
ytisrevinU
ijgnoT
yb
gro.yrarbilecsa
morf
dedaolnwoD
.seigolonhcet
ralimis
ro
ecnegilletni
laicifitra
fo
gniniart
dna
gninim
atad
dna
txet
rof
sthgir
gnidulcni
,devreser
sthgir
lla
;ECSA
thgirypoC

RHESSys provides spatially distributed water routing and uses parameters,asdescribedinSchoupsandVrugt(2010)andshown
coupledphysicallybasedprocessmodelsofwater,carbon,andni- in Eqs. (14) and (15)
trogencycleswithinvegetationandsoil.RHESSysmodelsforest
|     |     |     |     |     |     |     |     | LðΘ;η¼fσ |     | ;σ  | ;ξ;β;ϕ | ;μ bgjQÞ |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | ------ | -------- | --- | --- | --- | --- |
stands(areas)insteadofindividualtreestems,soourreportingof 0 1 1
m2
results as number of trees (9 canopy areas) reforested is for 2σ ω Xn Xn
|     |     |     |     |     |     |     |     |     | ¼nlog |     | ξ β | − logσ | −c  |     | ja ξ;tj2=ð1þβÞ | ð14Þ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | ------ | --- | --- | -------------- | ---- |
convenience and may not accurately reflect the total number of t β
|     |     |     |     |     |     |     |     |     |     | ξþ  | ξ− 1 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
trees in a forested area. We used a version of RHESSys adapted t¼1 t¼1
| for urbanwatershedsthat |     | includes | water | routingforstorm |     |     | drains |     |     |     |           |     |            |      |     |      |
| ----------------------- | --- | -------- | ----- | --------------- | --- | --- | ------ | --- | --- | --- | --------- | --- | ---------- | ---- | --- | ---- |
|                         |     |          |       |                 |     |     |        |     |     | a   | ¼ξ−signðμ | ξþσ | a tÞðμ ξþσ | a tÞ |     | ð15Þ |
(Lin 2019b; Lin 2021). We used GIS2RHESSys (Lin 2019a) to ξ;t ξ ξ
| process | spatial data to | the RHESSys |     | model | grid. | The workflow |     |     |     |     |     |     |     |     |         |     |
| ------- | --------------- | ----------- | --- | ----- | ----- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
|         |                 |             |     |       |       |              |     |     | μ   | σ   |     |     |     |     | ofξ;and | ω   |
thatweusedforrunningGIS2RHESSysandRHESSysontheUni- where ξ and ξ = mean and standard deviation β and
versityofVirginia’sRivannaHPCclusterisprovidedinthecode c β=standardexponentialpowerparametersthatarefunctionsofβ.
Werefertothesetoftheseerrormodelparametersasη.Pleaserefer
| repository | (Smith 2021). |     |     |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ---------- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
WeusedthestaticvegetationmodeofRHESSysbasedonthe to Schoups and Vrugt (2010) for a complete derivation of this
| findingsreportedin(Smithetal.2022)thatthedynamicmodecan |     |     |     |     |     |     |     | equation. |     |     |     |     |     |     |     |     |
| ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
generateunrealisticvegetationgrowthandmortalityforrandomly UsingthepriorsinTableS4andthelikelihoodinEq.(14),we
sampled parameter values that could occur in our Bayesian cali- useBayesiancalibrationtoestimatethejointposteriordistribution
|     |     |     |     |     |     |     |     | of hydrologic |     | model | parameters | as  | shown | in Eq. | (16) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ----- | ---------- | --- | ----- | ------ | ---- | --- |
bration.Wealsoreliedonthefindingsofaspatialglobalsensitivity
analysisofRHESSyswithintheBaismanRunwatershedinSmith
|               |           |               |     |               |     |              |     |     |     | pðΘ;ηjQÞ∝LðΘ;ηjQjÞpðΘ;ηÞ |     |     |     |     |     | ð16Þ |
| ------------- | --------- | ------------- | --- | ------------- | --- | ------------ | --- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | ---- |
| et al. (2022) | to inform | the selection |     | of parameters |     | to calibrate | in  |     |     |                          |     |     |     |     |     |      |
thisstudy’stwohillslopes.Atotalof19parameterswereselected,
wherepðΘ;ηjQÞ=jointposteriordistributionofhydrologicmodel
asshowninTableS4,whichalsogivestheboundsoftheuniform
|     |     |     |     |     |     |     |     | parameters |     | and residual | error | model | parameters; |     | and pðΘ;ηÞ | =   |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ------------ | ----- | ----- | ----------- | --- | ---------- | --- |
distribution used in the Bayesian calibration and references for forηarepro-
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD  priordistributionforbothsetsofparameters.Priors
| those bounds. | Hillslope | and | zone parameters |     | control | processes |     |     |     |     |     |     |     |     |     |     |
| ------------- | --------- | --- | --------------- | --- | ------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
videdinTableS1.Tolimitthenumberofparameterstocalibrate,
| over the | entire modeling | domain | (e.g., | groundwater |     | and | atmos- |               |     |     |            |      |          |         |            |     |
| -------- | --------------- | ------ | ------ | ----------- | --- | --- | ------ | ------------- | --- | --- | ---------- | ---- | -------- | ------- | ---------- | --- |
|          |                 |        |        |             |     |     |        | we simplified |     | the | estimation | of η | by using | maximum | likelihood |     |
phericproperties),whilelanduse,vegetation,andsoilparameters
estimation(MLE)foreachcandidatesetofΘvaluesthatwaspro-
| are specified | uniquely | by location. |     | To reduce | the | number | of  |     |     |     |     |     |     |     |     |     |
| ------------- | -------- | ------------ | --- | --------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
posedduringourBayesiancalibrationroutine.TheMLEweused
| parameters | to calibrate, | we modeled |     | all forests | that | were | not GI |              |     |          |      |                                   |     |     |     |     |
| ---------- | ------------- | ---------- | --- | ----------- | ---- | ---- | ------ | ------------ | --- | -------- | ---- | --------------------------------- | --- | --- | --- | --- |
|            |               |            |     |             |      |      |        | was slightly |     | modified | from | the generalizedLikelihoodFunction |     |     |     | in  |
asbroadleafdeciduoustreesanddidnotconsiderspecifictreespe-
thespotpyPythonpackage(Houskaetal.2015)andisprovidedin
ciesandtheircompositionacrossthewatershed(Linetal.2019).
|     |     |     |     |     |     |     |     | our code | repository. |     | We used | Sequential |     | Least | SQuares | Program- |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ----------- | --- | ------- | ---------- | --- | ----- | ------- | -------- |
Wesplitsoilparametersintoundevelopedordevelopedtoaccount
|              |             |       |     |          |           |         |     | ming | (SLSQP) | (Kraft | 1988) | in Python’s |     | scipy | library | with 500 |
| ------------ | ----------- | ----- | --- | -------- | --------- | ------- | --- | ---- | ------- | ------ | ----- | ----------- | --- | ----- | ------- | -------- |
| for possible | compaction. | Table | S3  | provides | all other | RHESSys |     |      |         |        |       |             |     |       |         |          |
startinglocationsandselectedtheηvaluesthatprovidedthemaxi-
| parameter | values and | structural | process | equation |     | choices | that |     |             |     |     |     |     |     |     |     |
| --------- | ---------- | ---------- | ------- | -------- | --- | ------- | ---- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
|           |            |            |         |          |     |         |      | mum | likelihood. |     |     |     |     |     |     |     |
we used.
|     |     |     |     |     |     |     |     | For      | Bayesian   | calibration, |         | we  | used the  | DiffeRential | Evolution |         |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ---------- | ------------ | ------- | --- | --------- | ------------ | --------- | ------- |
|     |     |     |     |     |     |     |     | Adaptive | Metropolis |              | (DREAM) |     | algorithm | with         | archive   | (z) and |
Bayesian Calibration
|     |     |     |     |     |     |     |     | snooker | update | (s) | adaptations |     | (DREAM | )   | (Laloy and | Vrugt |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------ | --- | ----------- | --- | ------ | --- | ---------- | ----- |
We assume that an observed streamflow time series can be pre- zs
|           |            |          |       |         |           |     |     | 2012) | for Markov |     | chain | Monte | Carlo | (MCMC) | estimation | of  |
| --------- | ---------- | -------- | ----- | ------- | --------- | --- | --- | ----- | ---------- | --- | ----- | ----- | ----- | ------ | ---------- | --- |
| dicted by | a model of | the form | shown | in Eqs. | (11)–(12) |     |     |       |            |     |       |       |       |        |            |     |
theposteriordistribution.DREAMhasbeenshowntoperformwell
ˆμþϵ ð11Þ for high-dimensional and multimodal parameter estimation prob-
Q¼Q
lems(Kavianihamedanietal.2024),whicharecommoninhydrol-
|     |     |     |     |     |     |     |     | ogy. | We used | four | sets of | 10 independent |     | chains | for a | total of |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | ------- | ---- | ------- | -------------- | --- | ------ | ----- | -------- |
Qˆ
μ ¼expðμ tÞ ð12Þ 48,000posterior samples. About athird ofthetotal samples were
t b
usedtoadaptthetransitionprobabilitiesusedwithintheDREAM
| whereQ=vectorofobservationsoveralltimesteps,t;Q |     |     |     |     |     | ˆ   | =vector |            |     |        |     |               |     |              |     |           |
| ----------------------------------------------- | --- | --- | --- | --- | --- | --- | ------- | ---------- | --- | ------ | --- | ------------- | --- | ------------ | --- | --------- |
|                                                 |     |     |     |     |     |     |         | algorithm, | and | nearly | all | those samples |     | were removed |     | using the |
ofsimulatedstreamflowsfromthehydrologicmodel;μ=vectorof
|     |     |     |     |                   |     |     |     | NSE-basedburn-inofthechains.OtherDREAM |     |     |     |     |     |     | hyperparameter |     |
| --- | --- | --- | --- | ----------------- | --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- | --- | -------------- | --- |
|     |     |     |     | μ b;andϵ=vectorof |     |     |     |                                        |     |     |     |     |     |     | zs             |     |
bias correctionsdefinedbyparameter resid- settings used the recommended default settings in the Bayesian-
uals. We chose to model theresiduals using ageneralized normal ToolsRpackage(Hartigetal.2017).Wemademinoreditstothis
distribution,calledtheskewexponentialpower(SEP)distribution,
packagetoworkforourproblemandprovidetheeditedcodeinour
| with a | heteroskedasticity | and | lag-1 | autoregressive |     | adjustment |     |      |             |     |       |          |     |                |     |           |
| ------ | ------------------ | --- | ----- | -------------- | --- | ---------- | --- | ---- | ----------- | --- | ----- | -------- | --- | -------------- | --- | --------- |
|        |                    |     |       |                |     |            |     | code | repository. | A   | table | of DREAM |     | hyperparameter |     | values is |
zs
(SchoupsandVrugt2010).Thenormaldistributionisaspecialcase provided in Table S2.
oftheSEPdistribution,whichallowsforskewnessandkurtosisto Foralloptimizationsexceptthesyntheticoptimization,wecom-
deviate from normal, as is common in hydrologic model simula- putedthefloodingandlow-flowobjectivesasthemeanvaluefrom
tions.Theadjustedresiduals,a t,followastandardSEPdistribution 1,000randomlysampledrealizationsoftheresidualerrors,ϵ,using
| (center of | zero and scale | of 1), | shown | in Eq. | (13) |     |     |               |     | η.  |        |      |                  |     |         |       |
| ---------- | -------------- | ------ | ----- | ------ | ---- | --- | --- | ------------- | --- | --- | ------ | ---- | ---------------- | --- | ------- | ----- |
|            |                |        |       |        |      |     |     | the estimated |     | We  | assume | that | the relationship |     | between | model |
parametersanderrormodelparametersisstationarywithchanging
|     |     | ϵ −ϵϕ |     |     |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
a t t 1∼SEPð0;1;ξ;βÞ ð13Þ landscape(GI),eventhoughlandcoverchangemayaltertheerror
t ¼
σ distribution. Future work could explore conditioning the error
t
|     |     |     |     |     |     |     |     | model | on such | landscape |     | characteristics. |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | ------- | --------- | --- | ---------------- | --- | --- | --- | --- |
σ
| where | t = heteroskedasticity |     | adjusted | standard | deviation |     | of the |     |     |     |     |     |     |     |     |     |
| ----- | ---------------------- | --- | -------- | -------- | --------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
residualsattimetthatisdescribedbyalinearfunctionofQ ˆ Generation of Synthetic True Observed Streamflow
with
interceptandslopeparametersσ 0 andσ 1;ξandβ =skewnessand We randomly generated the synthetic true parameterization as an
kurtosis parameters of a standard SEP distribution, respectively; independent sample of each parameter from within the bounds
and ϕ = lag-1 autoregressive parameter. The log-likelihood for showninTableS4.WethenranRHESSyswithobservedprecipi-
1
thesesixerrormodelparametersreliesonseveralstatisticsofthese tation from Oregon Ridge Park (Welty and Lagrosa 2018) and
| ©ASCE |     |     |     |     |     |     | 04025042-5 |     |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

National Oceanic and Atmospheric Administration (NOAA) justifies our comparison of traditional and robust optimization
| Global Historical | Climatology        |             | Network     | Daily     | temperature     | data      | approaches.  |     |         |     |     |     |     |     |
| ----------------- | ------------------ | ----------- | ----------- | --------- | --------------- | --------- | ------------ | --- | ------- | --- | --- | --- | --- | --- |
| from the          | Maryland Science   | Center      | station     | [obtained | using           | the R     |              |     |         |     |     |     |     |     |
| package           | rnoaa (Chamberlain |             | 2019)] from | November  |                 | 11, 1999, |              |     |         |     |     |     |     |     |
|                   |                    |             |             |           |                 |           | Optimization |     | Results |     |     |     |     |     |
| to September      | 30, 2013,          | to generate | a           | synthetic | true streamflow |           |              |     |         |     |     |     |     |     |
timeseriesfortheoutletofourmodeledportionofthewatershed.
|     |     |     |     |     |     |     | The Pareto | fronts | for the | four optimization |     | experiments |     | are pro- |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------ | ------- | ----------------- | --- | ----------- | --- | -------- |
This period experienced several large precipitation events for videdinFig.4.Figs.4(a–d)showtheobjectivevaluesofGIsolu-
whichfloodcontrolcouldbeevaluated.Weconsiderabout5years tionsfromeachapproachwhenevaluatedontheparameterizations
(November 11,1999, to September 30, 2004) as a spin-up period towhichtheywereoptimized.Figs.4(e–h)showtheobjectiveval-
during which RHESSys internal states can reach an equilibrium, uesofthesolutionsfromtheMAPandrobustoptimizationswhen
andweusedtheremainingportionofthetimeseriesforcalibration.
evaluatedonthesynthetictrueparameterset.Hypotheticalcompro-
In model calibrationsthat usereal observationdata,modelpa- >20% <−20%
|     |     |     |     |     |     |     | mise thresholds |     | of  | flood reduction |     | and |     | low-flow |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | --------------- | --- | --- | --- | -------- |
rameterizations may not be able to exactly replicate an observed changeareshown,withsolutionstotheupperrightoftheseachiev-
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
timeseries,sowegeneratedthefinalsyntheticobservedtimeseries ing objectivevalues that meet both thresholds. Histograms of the
byadding error tothemodeled time series.WeusedtheSEPdis- number of trees planted by solutions meeting these thresholds in
| tributioninEq.(13)togeneratenormallydistributedautoregressive |                          |     |          |     |                     |     | 4(a–d) |     |          |            |     |     |     |     |
| ------------------------------------------------------------- | ------------------------ | --- | -------- | --- | ------------------- | --- | ------ | --- | -------- | ---------- | --- | --- | --- | --- |
|                                                               |                          |     |          |     |                     |     | Figs.  | are | shown in | Fig. 4(e). |     |     |     |     |
| error with                                                    | a 0.7 lag-1 correlation, |     | no bias, | no  | heteroskedasticity, |     |        |     |          |            |     |     |     |     |
Asexpected,increasingthenumberoftreesreforestedgenerally
σ
and a constant standard deviation 0 of 0.05. We added one ran- resultsinadecreaseinfloodingandlowflows.Allfouroptimiza-
domly sampled error time series to the RHESSys simulated time tions show an almost piecewise linear relationship between the
series to get the final synthetic true observed time series, Q, for flooding and low-flow objectives, with an inflection point and
| the Bayesian | calibration. |     |     |     |     |     |                    |     |              |        | 30%–40% |     |                  |     |
| ------------ | ------------ | --- | --- | --- | --- | --- | ------------------ | --- | ------------ | ------ | ------- | --- | ---------------- | --- |
|              |              |     |     |     |     |     | higher variability |     | of solutions | around |         |     | flood reduction. |     |
Thesyntheticoptimizationshowsthattherearesomesolutionsthat
provideuptoabout10%reductioninfloodingwhilealsoincreas-
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
Results inglowflowsforsmallamountsoftreesreforested[Fig.4(a)].The
|     |     |     |     |     |     |     | MAP, MORO, |     | and MinMax | methods | also | find | solutions | in this |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ---------- | ------- | ---- | ---- | --------- | ------- |
Calibrated Parameter Sets for Optimization space when evaluated on the synthetic parameterization, but not
[Figs.4(b–d,f–h)].
|     |     |     |     |     |     |     | in their original |     | space |     |     | Similar | changes | in per- |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ----- | --- | --- | ------- | ------- | ------- |
Experiments
|     |     |     |     |     |     |     | ceived objective |     | values are | seen | with respect | to  | the compromise |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ---------- | ---- | ------------ | --- | -------------- | --- |
The Bayesian estimated marginal distributions for two example thresholds. Each of the MAP, MORO, and MinMax approaches
RHESSys parameters are provided in Fig. 3 and distributions estimate that more solutions meet these thresholds than using
forotherRHESSysparametersandlikelihoodparametersarepro-
thesyntheticoptimization[Fig.4(e)].TheMinMaxfindsthefewest
videdinFigs.S3andS4.MostoftheMAPestimatesarecloseto
compromisesolutions,yettheyareallconcentratedaroundtheso-
thesynthetictrueparametervaluesandhaveposteriordistributions
lutionsfoundforthesyntheticoptimization,suggestingthesemay
that have narrowed in range to more likely values, [e.g., septic providethemostaccurateobjectiveestimatesonthisproblem.The
waterloadinFig.3(a)].Otherposteriordistributionsdidnotchange MORO and MAP approaches have higher variability around the
muchfromtheirpriorsorhavemultiplemodes[e.g.,treerainwater
|          |                |         |            |             |             |     | solutions | found | for the synthetic | approach, |     | with | the MORO | solu- |
| -------- | -------------- | ------- | ---------- | ----------- | ----------- | --- | --------- | ----- | ----------------- | --------- | --- | ---- | -------- | ----- |
| capacity | in Fig. 3(b)]. | For the | vegetation | parameters, | differences |     |           |       |                   |           |     |      |          |       |
tionsbeingslightlymoreconcentratedaroundthenumberoftrees
fromthesynthetictruevaluecouldcompounduncertaintyinmod-
foundbythesyntheticoptimization.Therefore,thetworobustop-
eledstreamflowsastheGIoptimizationaddsevergreentreestothe timization approaches appear better than the MAP approach for
watershedthatinteractwiththebroadleafdeciduoustrees.Thisef- matching the total number of trees needed to meet these compro-
fectisconsideredbytherobustoptimizationapproachesbutnotby
|     |     |     |     |     |     |     | mise thresholds |     | (lower variance | and | bias). |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --------------- | --- | ------ | --- | --- | --- |
theMAPapproach.Forexample,theeightparameterizationsused
byourrobustoptimizationsspantherangeoflikelyvaluesforall
parameters and sample multiple modes of the posterior distribu- Analysis of Pareto Solutions
tions(Fig.3).Theseresultsdemonstratethathydrologicmodelcal-
Amongsolutionsfoundtobewithinthecompromiseregionbased
ibrationcanleadtocomplexposteriordistributions,whichfurther
|     |     |     |     |     |     |     | on their             | respective        | definitions         | of                            | the objectives, |                 | we investigated |           |
| --- | --- | --- | --- | --- | --- | --- | -------------------- | ----------------- | ------------------- | ----------------------------- | --------------- | --------------- | --------------- | --------- |
|     |     |     |     |     |     |     | where these          | solutionsallocate |                     | trees                         | within          | thewatershed    |                 | (Fig. 5). |
|     |     |     |     |     |     |     | The MAP,             | MORO,             | and MinMax          |                               | approaches      | all             | show the        | down-     |
|     |     |     |     |     |     |     | slope areas          | as                | the least forested, |                               | which           | is in agreement |                 | with the  |
|     |     |     |     |     |     |     | synthetic            | optimization.     |                     | The MAP,                      | MORO,           | and             | MinMax          | ap-       |
|     |     |     |     |     |     |     | proaches             | correctly         | allocate            | trees                         | to the          | northern        | midslope        | area,     |
|     |     |     |     |     |     |     | andoverallocate      |                   | thesouthern         | midslopeareacomparedtothesyn- |                 |                 |                 |           |
|     |     |     |     |     |     |     | thetic optimization. |                   | For upslope         | areas,                        | the             | MinMax          | optimization    |           |
getsthecorrectspatialallocation,whiletheMOROapproachflips
north–south
|     |     |     |     |     |     |     | the              |     | allocation | of trees | compared | to        | the synthetic | ap-     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | --- | ---------- | -------- | -------- | --------- | ------------- | ------- |
|     |     |     |     |     |     |     | proach; however, |     | the total  | amount   | of trees | allocated | to            | upslope |
areasissimilarforbothrobustoptimizationsandthesyntheticop-
|                    |           |               |         |            |           |           | timization.  | The | MAP optimization |     | overallocates |     | trees to | upslope  |
| ------------------ | --------- | ------------- | ------- | ---------- | --------- | --------- | ------------ | --- | ---------------- | --- | ------------- | --- | -------- | -------- |
| Fig. 3. Marginal   | posterior | distributions | of      | (a) septic | water     | load; and |              |     |                  |     |               |     |          |          |
|                    |           |               |         |            |           |           | areas. Based | on  | these results,   | the | allocation    | of  | trees to | upslope, |
| (b) tree rainwater | capacity, | two           | RHESSys | parameters | estimated | from      |              |     |                  |     |               |     |          |          |
midslope,anddownslopeareasamongcompromisesolutionsfrom
| the DREAM | method. Distributions |     | are | overlain | with the | synthetic |                                                         |     |     |     |     |     |     |     |
| --------- | --------------------- | --- | --- | -------- | -------- | --------- | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|           | zs                    |     |     |          |          |           | therobustoptimizationsarealsomoreoptimalthanundertheMAP |     |     |     |     |     |     |     |
trueparametervalues,theMAPestimate,andtheothereightparame-
optimization.
| terizations | that are selected | for | the robust | optimization | experiments. |     |     |     |     |     |     |     |     |     |
| ----------- | ----------------- | --- | ---------- | ------------ | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Switchingtoevaluationsoftheobjectives,Fig.6showsthedis-
The uniform priors are shown for reference. tributionsofthechangeinobjectivevaluesforeachoptimization’s
| ©ASCE |     |     |     |     |     | 04025042-6 |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |     |
| ----- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

0 10 20 30 40 50 60
Paretosolutionsrelativetothevaluesobtainedfromrunningthose parameterizationsforrobustoptimizationsbasedontheeffectspa-
solutions through the hydrologic model using the synthetic true rameterizations have on specific hydrologic processes. We see in
parameterset.Positivevaluesindicatethesolutionsperformworse Fig.7(c)thatusingourprocess-agnosticclusteringapproachtose-
onthesynthetictrueparameterizationthantheoptimizationobjec- lect parameterizations provides unique parameter combinations
tivesuggests.TheMinMaxapproachprovidesobjectivevaluesthat that could reflect different impacts on hydrologic processes.
are most similar to the values obtained when the solutions are For the flooding objective [Fig. 7(a)], parameterizations P1
evaluated with the synthetic true parameterization; however, it is (MAP) and P9 provide the majority of worst case values. These
also the most skewed for low flows. The skew is in the direction parameterizations have different effects on flood flows. Soils in
ofnegativedifferences,meaningtheobjectivesofthesesolutionsin P1 are thick and have low vertical and lateral hydraulic conduc-
optimization are conservative estimates of what can actually be tivity and small pore sizes [Fig. 7(c)]. These characteristics could
achievedonthesynthetictruth.Thismakesintuitivesensebecause lead to low soil infiltration rates that could result in quick runoff
theMinMaxapproachrepresentstheworstcasepossibilityforeach andfloodgenerationduringprecipitationevents.Thesepticwater
decision.TheMAPandMOROapproacheshavesimilarvariability load is also high for P1, which provides a higher baseflow value
and they are notably biased compared to the MinMax approach. and wetter soils that could increase the chance offlooding. How-
TheMAPapproachisslightlylessbiasedonthefloodingobjective ever,thesourceofsepticwaterisassumedtobefromdeepground-
thantheMOROapproach,andtheMOROapproachisslightlyless water(awell),whichcouldlimitcontributionsofdeepgroundwater
biased on the low-flow objective. Both MAP and MORO tend to tobaseflowandoffsetthegreateravailableshallowsoilwaterim-
estimatethatmorefloodreductionandlesslow-flowreductionwill pacts on saturation runoff. This may explain why P9 provides
occurthanactuallywould,whichcouldleadtounderdesigningthe slightly more worst case flood objective values than P1. P9 also
systemfor flood control and underestimating the impact ofGI on hasthelowesttreerainwatercapacityacrossthenineparameteriza-
low flows. Based on this analysis, risk-averse decision makers tions,whichwouldleadtolessinterceptionandmorewateravail-
would likely prefertheMinMax approach because itprovidesso- able as runoff. This result may explain why, as more trees are
lutions that are less variable and less biased than the MORO and added, P9 is more commonly providing the worst case flood ob-
MAPapproaches,eventhoughtheMinMaxapproachcouldleadto jective values.
overestimating the reduction of low flows. Forthelow-flowobjective[Fig.7(b)],parameterizationP7pro-
To further understand the MinMax approach, Figs. 7(a and b) videsthemajorityofworstcasevalues,followedbyP4,P3,andP8.
show which hydrologic model parameterizations provided the Parameter values in P7 tend to be located in the extremes of the
worstcasefloodingandlow-flowobjectivevaluesforeachPareto posteriordistributionandtheseextremevalueshavesubsequentef-
solution. The parameterizations differ by Pareto solution and fects on low flows [Fig. 7(c)]. Forexample, there is a low contri-
show a pattern with increasing number of trees (increased flood butionfromsepticloadsthatlowersthebaseflowandsoilmoisture,
reduction). This finding suggests that we could utilize perceptual alowsaturationtogroundwatercoefficientthatallowswatertobe
hydrologicmodelsofthesystem(McMillanetal.2023)andselect retained in soils and available for evapotranspiration, and a high
0
04−
08−
021−
Synthetic True Optimization
Flooding Reduction (%)
)%(
egnahC
wolF
woL
Num. Trees (thous.)
0 − <3
3 − <6
6 − <9
9 − <12
12 − <15
>15
Max GI
0 10 20 30 40 50 60
0
04−
08−
021−
MAP Optimization
0 10 20 30 40 50 60
Flooding Reduction (%)
0
04−
08−
021−
MORO Optimization
0 10 20 30 40 50 60
Flooding Reduction (%)
0
04−
08−
021−
Min−Max Optimization
Flooding Reduction (%)
Number of Trees
snoituloS
esimorpmoC
fo
rebmuN
4000 6000 8000 10000
01
8
6
4
2
0
Synthetic
MAP
MORO
MinMax
0 10 20 30 40 50 60
0
04−
08−
021−
Flooding Reduction (%)
)%(
egnahC
wolF
woL
0 10 20 30 40 50 60
0
04−
08−
021−
Synthetic Evaluation of Solutions
0 10 20 30 40 50 60
Flooding Reduction (%)
0
04−
08−
021−
(a) (b) (c) (d)
Flooding Reduction (%)
(e) (f) (g) (h)
Fig. 4. (a–d) Pareto fronts for the four optimization experiments; and (f–h) the Pareto solutions in (b)–(d) evaluated on the synthetic true para-
meterization.Forreference,solidlinesareshownineachpanelatobjectivevaluesof0%low-flowchangeand0%floodreduction.Dashedlines
onthesefiguresshowthelocationsofexamplecompromisethresholdsforthefloodingandlow-flowobjectives.Thesolutionwiththemaximum
possible GI is plotted with a triangular symbol. Note that the y-axis shows flow increases as positive values and decreases as negative values.
(e)Histogramsofthenumberoftrees(9m2 areas)plantedbysolutionsthatmeetcompromisethresholdsin(a)–(d).TheMAPandMOROlines
are transparent to seewhere both are present.
©ASCE 04025042-7 J.WaterResour.Plann.Manage.
J. Water Resour. Plann. Manage., 2025, 151(9): 04025042
.62/21/11
no
ytisrevinU
ijgnoT
yb
gro.yrarbilecsa
morf
dedaolnwoD
.seigolonhcet
ralimis
ro
ecnegilletni
laicifitra
fo
gniniart
dna
gninim
atad
dna
txet
rof
sthgir
gnidulcni
,devreser
sthgir
lla
;ECSA
thgirypoC

Mean Proportion
|     |     |     |     | Synthetic |     |     | MAP |     |     |
| --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- |
0 − 0.2
|     |     |     |     | Compromise |     | 0.2 − 0.4   | Compromise |     |     |
| --- | --- | --- | --- | ---------- | --- | ----------- | ---------- | --- | --- |
|     |     |     | N   |            |     | 0.4 − 0.6 N |            |     |     |
0.6 − 0.8
|     |     |     | 94.93  |     |     | 94.93  |     |     |       |
| --- | --- | --- | ------ | --- | --- | ------ | --- | --- | ----- |
|     |     |     | N      |     |     | N      |     |     |       |
|     |     |     | 584.93 |     |     | 584.93 |     |     |       |
|     |     |     | N      |     |     | N      |     |     |       |
|     |     |     |        |     |     | N      |     |     | N     |
|     |     |     | 84.93  |     |     | 84.93  |     |     |       |
|     |     |     |        |     |     | WGS84  |     |     | WGS84 |
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
|                                                                     |     |     |        | 76.71 W    | 76.7 W |         | 76.71 W    | 76.7 W |       |
| ------------------------------------------------------------------- | --- | --- | ------ | ---------- | ------ | ------- | ---------- | ------ | ----- |
|                                                                     |     |     |        |            | (a)    |         |            | (b)    |       |
|                                                                     |     |     |        | MORO       |        |         | Min−Max    |        |       |
|                                                                     |     |     |        | Compromise |        |         | Compromise |        |       |
|                                                                     |     |     | N      |            |        | N       |            |        |       |
|                                                                     |     |     | 94.93  |            |        | 94.93   |            |        |       |
|  .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD  |     |     | N      |            |        | N       |            |        |       |
|                                                                     |     |     | 584.93 |            |        | 584.93  |            |        |       |
|                                                                     |     |     | N      |            |        | N       |            |        |       |
|                                                                     |     |     | 84.93  |            |        | N 84.93 |            |        | N     |
|                                                                     |     |     |        |            |        | WGS84   |            |        | WGS84 |
|                                                                     |     |     |        | 76.71 W    | 76.7 W |         | 76.71 W    | 76.7 W |       |
|                                                                     |     |     |        |            | (c)    |         |            | (d)    |       |
Fig. 5. Average proportion of each decision variable’s area that is reforested for all Pareto solutions that meet the compromise thresholds in
Figs. 4(a–d). Black areas were not considered as possible reforestation locations. Please refer to Fig. 2(b) for reference to upslope, midslope,
and downslope areas. Other watershed and subwatershed boundary lines are from shapefiles we created with watershed delineations from the
|     | GIS2RHESSys | software | (Lin 2019a). |                    |     |     |                    |     |     |
| --- | ----------- | -------- | ------------ | ------------------ | --- | --- | ------------------ | --- | --- |
|     |             |          |              | Flooding Objective |     |     | Low Flow Objective |     |     |
xaMniM
:rof snoituloS
OROM
PAM
|     |     |     |     | −5                                        | 0   | 5   | −40 −20                                   | 0   | 20 40 |
| --- | --- | --- | --- | ----------------------------------------- | --- | --- | ----------------------------------------- | --- | ----- |
|     |     |     |     | Change from Synthetic Objective Value (%) |     |     | Change from Synthetic Objective Value (%) |     |       |
|     |     |     |     |                                           | (a) |     |                                           | (b) |       |
Fig.6.Changeofthefloodingandlow-flowobjectivevalueswhentheParetosolutionsareevaluatedinthehydrologicmodelusingthesynthetic
parameterization.Negativevaluesindicatethesolutionsperformbetter(i.e.,providemorefloodreductionorlesslow-flowreduction)onthesynthetic
parameterization thanthe optimizationobjectivessuggest.Anidealoptimization wouldprovideallsolutionswith 0%change, indicatingthatthe
objective functionvalues did not changewhen evaluated using the synthetic parameterization.
|     | ©ASCE |     |     |     |     | 04025042-8 |     |     | J.WaterResour.Plann.Manage. |
| --- | ----- | --- | --- | --- | --- | ---------- | --- | --- | --------------------------- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

Flood Parameter Sets for Min−Max Optimization Low Flow Parameter Sets for Min−Max Optimization
|     | 0   |     |     |     | 0   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | −30 |     |     |     | −30 |     |     |     |
Parameter Set
)%( egnahC wolF woL
1: MAP
Parameter Set
2
|                                                                                                                                                  |     |     |     | 3   |     |     |     | 3   |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- |
|                                                                                                                                                  |     |     |     | 4   |     |     |     | 4   |
|                                                                                                                                                  | −60 |     |     |     | −60 |     |     |     |
|                                                                                                                                                  |     |     |     | 5   |     |     |     | 7   |
|                                                                                                                                                  |     |     |     | 6   |     |     |     | 8   |
|  .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC |     |     |     | 7   |     |     |     |     |
9
|      | −90  |                     |       |      | −90 |                     |       |     |
| ---- | ---- | ------------------- | ----- | ---- | --- | ------------------- | ----- | --- |
| −120 |      |                     |       | −120 |     |                     |       |     |
|      | 0 10 | 20 30               | 40 50 |      | 0   | 10 20               | 30 40 | 50  |
|      |      | Flood Reduction (%) |       |      |     | Flood Reduction (%) |       |     |
|      |      | (a)                 |       |      |     | (b)                 |       |     |
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
L: Septic Water Load
H: GW Loss Coef.
Sd: Ksat
Sd: Soil Thickness
Sd: m
Sd: Air Entry Pres.
retemaraP sySSEHR
|     |     |     | Sd: Sat. to GW Coef. |     |     | Scaled Value |     |     |
| --- | --- | --- | -------------------- | --- | --- | ------------ | --- | --- |
Sd: vKsat
|     |     |     | Sd: Pore Size |     |     | 0.75 |     |     |
| --- | --- | --- | ------------- | --- | --- | ---- | --- | --- |
Su: Ksat
0.50
Su: Soil Thickness
|     |     |     | Su: m |     |     | 0.25 |     |     |
| --- | --- | --- | ----- | --- | --- | ---- | --- | --- |
Su: Air Entry Pres.
Su: Sat. to GW Coef.
Su: vKsat
Z: Windspeed
V: Tree Max. Stomatal Cond.
V: Tree Stomatal Fraction
V: Tree Rainwater Capacity
|     |     |     |     | MAP2 3 4 5 | 6 7 8 9Syn |     |     |     |
| --- | --- | --- | --- | ---------- | ---------- | --- | --- | --- |
Parameter Set
(c)
Fig.7.MinMaxParetosolutionscoloredbytheparameterizationthatprovidedtheworstobjectivevalues:(a)leastfloodreduction;(b)mostlow-flow
reduction(parameterizationcolorsarethesameineachpanel);and(c)therelativeparametervaluesforeachparameterization,toaidinterpretationof
the results.
groundwater loss coefficient that quickly transports water to deep thelow-flow and flooding objectives, and in howthe trees are al-
groundwater (and eventually routes water to riparian zones). P4 locatedtoupslope,midslope,anddownslopeareasasthetotalnum-
also has a high groundwater loss coefficient, low saturation to ber of trees increases (Fig. 8). Initially, there is a preference to
groundwatercoefficient,andlowtreerainwatercapacity,butthese allocatetresstomidslopeandthenupslopeareas[Fig.8(b)],which
parametervaluesarenotasextremeasP7.SolutionswhereP3and providesthelargestreductioninfloodflowsfortheleastreduction
P8providedthemostreductioninlowflowshadasmallamountof inlowflows[slopesoflinesinFig.8(a)].Upslopeareasarerefor-
added trees. estedinanearlyconstantproportionacrossParetosolutions,asin-
dicatedbyaconstantslopeinFig.8(b).Addingtreestodownslope
areasbeginsafterabout5,000treesarereforested,attheexpenseof
| Impact of | Optimization | Approach | on Making Informed |     |                  |           |              |                          |
| --------- | ------------ | -------- | ------------------ | --- | ---------------- | --------- | ------------ | ------------------------ |
|           |              |          |                    | a   | greater relative | reduction | in low flows | [inflection point in low |
Decisions
|     |     |     |     | flows | in Fig. | 8(a)]. After | about 10,000 trees | are planted across |
| --- | --- | --- | --- | ----- | ------- | ------------ | ------------------ | ------------------ |
WealsoevaluatedthediscoveredParetooptimalobjectivevaluesas the midslope and upslope areas, the midslope areas nearly reach
a function of the decisions made. Each of the optimization ap- their full capacity and downslope areas begin to be reforested in
proachesshowsimilartrendsinhowtheallocationoftreesaffects higherproportions.Asaresult,therelativereductioninlowflows
| ©ASCE |     |     |     | 04025042-9 |     |     | J.WaterResour.Plann.Manage. |     |
| ----- | --- | --- | --- | ---------- | --- | --- | --------------------------- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

becomesmoreextremeandtherelativereductioninfloodflowsis neural networks (Klotz et al. 2022), could allow for training
reduced. These results suggest that any of these optimization ap- on a large number of sites while learning the relationship be-
proaches would be able to discover that reforesting in midslope, tweenchangingcatchmentcharacteristicsandhydrologicerrors
then upslope, and then downslope areas could provide the best simultaneously.
compromise between flood reduction and low-flow exacerbation, 2. Robust optimization for a select few realizations from the un-
butrobustapproaches,particularlyMinMax,betterestimatethere- certainty distribution helps reduce computational complexity.
sulting impact of reforestation on streamflows. Our diagnostics of the MinMax approach suggest that the set
ofuncertainmodelparameterizationstouseinrobustoptimiza-
tions can be based on the effects each parameterization would
Discussion have on hydrologic processes that affect the study objectives.
Thiscouldbeinformedbyclusteringtodiscoversimilarparam-
Basedontheseresults,therobustoptimizationapproaches,particu- eterizations,asinthisstudy,diversemodelcalibration(Williams
larly the MinMax approach, seem better than the MAP approach et al. 2020), or model sensitivity analyses for the retrospective
for estimating objectives and decisions. Here, we explore the key andfutureperiodsofinterestforthedesignlifeoftheinfrastruc-
components of the multiobjective robust optimization approaches ture (Karimi et al. 2022).
andprovideguidanceonextensionsofthiswork.Thekeycompo- 3. Weexploredalikelihood-weightedapproach(MORO)andmin-
nents of the multiobjectiverobust optimization approaches in this max(MinMax)approachtoaggregateresults.Wefoundthatthe
study are (1) a model that provides uncertainty estimates, (2) a MORO approach tended to estimate more flood reduction and
methodtoselectrealizationsfromthemodel’suncertaintydistribu- lesslow-flowreductionthanactuallywouldoccur,whichcould
tionforuseintherobustoptimization,and(3)amethodtoaggre- leadtounderdesigningthesystemforfloodcontrolandunder-
gate results from each realization to compute the objectives. estimatingtheimpactonlowflows.Theseresultsaresimilarto
1. We used an ecohydrological process model to simulate hydro- notusingrobustoptimization,andsuggestthatusingaMORO
logic flows, and relied on Bayesian model calibration to approach that weights the objective values toward the most
estimateaposteriordistributionfromwhichstreamflowrealiza- likelymodelparameterizationmaynotbepreferableforthedis-
tionscouldbegenerated.Weassumedthattherelationship be- coveryofrobustsolutions.Comparingthesolutionsdiscovered
tweenhydrologicmodelparametersanderrormodelparameters from a MinMax approach and a likelihood-weighted approach
wasstationarywithachanginglandscape(GI),andfuturework could be good practice for informed decision-making. For
couldrelaxthisassumptionbyconditioningtheerrormodelon example, in this study, we found that each of the optimization
such landscape characteristics, similar to the dynamic error approachesshowedsimilartrendsinhowtheallocationoftrees
modelintroducedbyBrodeuretal.(2024)tocapturenonstation- affects the low-flow and flooding objectives, and in how the
ary model errors under climate change. To do sowould likely trees are allocated to upslope, midslope, and downslope areas
requirecalibratingthemodelonalargernumberofsitestolearn as the total number of trees increases. However, only the
the effect of landscape change on the model outputs and their MinMax approach provided unbiased objective values relative
errors.Processmodelswithlongruntimesmaybecomelessfea- to synthetic true values and had low variability. Comparing
sibleaslargerareasormultiplewatershedsneedtobecalibrated, solutionsfrommultipleoptimizationexperimentsisfurthersup-
so adopting machine learning (ML) models or integrating an ported by each method (MAP, MORO, and MinMax) contrib-
MLsolverfortheprocessmodel(Tsaietal.2021)maybead- uting approximately equal numbers of nondominated Pareto
vantageous. For example, directly estimating parameters of a optimal solutions to a combined Pareto front of all discovered
probability distribution for streamflow, as in mixture density solutions (Fig. S5).
noitcudeR
gnidoolF
06
05
04
03
02
01
0
Synthetic
MAP
MORO
MinMax
Sum Downslope Proportion
egnahC
wolF
woL
0 0.5 1 1.5 2
0
02−
06−
001−
6000
4000
2000
0
0 0.5 1 1.5 2 0 0.5 1 1.5 2
Sum Midslope Proportion Sum Upslope Proportion 5000 10000 15000
Total Trees
noitacoL
ni
seerT
Location
Upslope
Midslope
Downslope
(a) (b)
Fig. 8. (a) Flooding and low-flow objectives for Pareto solutions as a function of the GI reforestation decisions; and (b) total number of trees
(9m2 areas) by location in thewatershed, aggregated over all Pareto solutions from all models.
©ASCE 04025042-10 J.WaterResour.Plann.Manage.
J. Water Resour. Plann. Manage., 2025, 151(9): 04025042
.62/21/11
no
ytisrevinU
ijgnoT
yb
gro.yrarbilecsa
morf
dedaolnwoD
.seigolonhcet
ralimis
ro
ecnegilletni
laicifitra
fo
gniniart
dna
gninim
atad
dna
txet
rof
sthgir
gnidulcni
,devreser
sthgir
lla
;ECSA
thgirypoC

We provide a simple multiobjective optimization example to planning and management decision support analyses can be
evaluatethepotentialvalueofconsideringrobustnessofwatersys- beneficial for discovering more robust engineering designs and
| temsdesignstohydrologicmodeluncertainties.Ourfindingssug- |             |            |         |     |            |        |            |     | operations. |     |     |     |     |     |     |     |
| --------------------------------------------------------- | ----------- | ---------- | ------- | --- | ---------- | ------ | ---------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
| gest that                                                 | considering | robustness |         | can | lead to    | better | decisions  | and |             |     |     |     |     |     |     |     |
| better estimation                                         |             | of their   | impacts | on  | hydrologic | flows. | Therefore, |     |             |     |     |     |     |     |     |     |
thisstudysupportsadditionalstudiesonmorecomplexproblems.
|     |     |     |     |     |     |     |     |     | Data Availability |     | Statement |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --------- | --- | --- | --- | --- | --- |
Forexample,whilewefocusononlyonetypeofGIinthisstudy,
the multiobjective robust optimization methods can be used with Some or all data, models, or code generated during the study are
other types of green and gray infrastructure (e.g., Giacomoni available in a repository online in accordance with funder data
and Joseph 2017) or for other types of water resources systems retentionpolicies(GitHubandZenodocoderepository:https://doi
problems.Therearealsoopportunitiestoincludeadditionalobjec- .org/10.5281/zenodo.11894592; HydroShare data repository:
| tives for | cobenefits | of  | GI or | other infrastructure |     | that | we  | did not |     |     |     |     |     |     |     |     |
| --------- | ---------- | --- | ----- | -------------------- | --- | ---- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
https://doi.org/10.4211/hs.0f6be4446d0f47519753d85d0e908d42).
consider, such as water quality and societal benefits (Zhang et al. Someoralldata,models,orcodeusedduringthestudywerepro-
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC
2023,2020;vanMeerveldetal.2021).Ourwatersheddidnothave vided by a third party. Direct requests for these materials may be
a variety of demographic groups, so considering a social vulner- made to the provider as indicated in the Acknowledgments.
| ability or  | environmental |       | justice | objective  |      | would     | not have | been |     |     |     |     |     |     |     |     |
| ----------- | ------------- | ----- | ------- | ---------- | ---- | --------- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
| meaningful, | but           | other | studies | have found | that | including | such     | ob-  |     |     |     |     |     |     |     |     |
jectives can achieve similar hydrological benefits as approaches Acknowledgments
thatignorethem(Herbstetal.2023).Uncertaintiesformodelsthat
simulateeachoftheconsideredobjectives(e.g.,waterquantityand The authors thank Laurence Lin and members of the Quinn re-
quality models) can be integrated within the robust optimization. search group for constructive feedback on this work. The authors
|             |           |         |     |              |     |      |          |      | acknowledge | Research |     | Computing | at  | The University | of Virginia |     |
| ----------- | --------- | ------- | --- | ------------ | --- | ---- | -------- | ---- | ----------- | -------- | --- | --------- | --- | -------------- | ----------- | --- |
| Uncertainty | in future | changes |     | like climate | and | land | use over | time |             |          |     |           |     |                |             |     |
could also be considered as components of scenarios within a ro- for providing computational resources and technical support that
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
bust optimization (Webber and Samaras 2022). To date, there are have contributed to the results reported within this publication.
few studies that utilize multiobjective robustness to deep uncer- DataweresupportedbytheBaltimoreEcosystemStudy.Themulti-
taintyinGIoptimizations(Piscopoetal.2021)andnoknownstud- masterBorgalgorithmisfreelyavailabletoacademicandnoncom-
|                       |     |           |     |            |       |               |     |      | mercial | users | and may | be requested |     | from http://borgmoea.org |     |     |
| --------------------- | --- | --------- | --- | ---------- | ----- | ------------- | --- | ---- | ------- | ----- | ------- | ------------ | --- | ------------------------ | --- | --- |
| ies that additionally |     | integrate |     | hydrologic | model | uncertainties |     | into |         |       |         |              |     |                          |     |     |
such optimizations (Tebyanian et al.2022). Future research could /#download.ThepassNFEbranchofthecoderepositorywasused
| explorewhen,where,andforwhattypesofwatersystemsplanning |     |     |     |     |     |     |     |     | for this | study. |     |     |     |     |     |     |
| ------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------ | --- | --- | --- | --- | --- | --- |
andmanagementproblemstheintegrationofhydrologicmodeland
| futurescenarios(e.g.,climate,land |        |          |              | use)areimportantto |     |         |      | consider |        |               |     |     |     |     |     |     |
| --------------------------------- | ------ | -------- | ------------ | ------------------ | --- | ------- | ---- | -------- | ------ | ------------- | --- | --- | --- | --- | --- | --- |
| for more                          | robust | designs. |              |                    |     |         |      |          | Author | Contributions |     |     |     |     |     |     |
| Regarding                         | the    | example  | application, |                    | our | finding | that | the pre- |        |               |     |     |     |     |     |     |
ferred reforestation locations for flood control are midslope and JaredD.Smith:Conceptualization;Datacuration;Formalanalysis;
–
upslope areas before downslope areas is consistent with recent Methodology; Software; Validation; Visualization; Writing
|         |               |     |            |     |               |     |     |          | original           | draft; Writing | –       | review       | and editing. | Julianne     | D.  | Quinn:  |
| ------- | ------------- | --- | ---------- | --- | ------------- | --- | --- | -------- | ------------------ | -------------- | ------- | ------------ | ------------ | ------------ | --- | ------- |
| studies | that evaluate |     | the impact | of  | deforestation |     | on  | flooding |                    |                |         |              |              |              |     |         |
|         |               |     |            |     |               |     |     |          | Conceptualization; |                | Funding | acquisition; |              | Methodology; |     | Project |
(Hurtado-Pidaletal.2022),yetiscountertoimplementationguide-
administration;Resources;Software;Supervision;Writing–review
| lines(Bentrup | 2008)that |     | suggest | downslope |     | riparian | buffers | may |     |     |     |     |     |     |     |     |
| ------------- | --------- | --- | ------- | --------- | --- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
providebetterfloodcontrol.Reducingupsloperunoffcontributions and editing. Lawrence E. Band: Conceptualization; Resources;
–
duringmajorstormeventslimitsthedynamiccontributingareaof Software; Supervision; Writing review and editing.
thewatershed,whichshouldreducefloodingatthewatershedout-
let,aswefound.Downslopeareaswillgenerallybemoresaturated
andmorepronetocontributestormrunoff,eveniftheyhaveafor- Supplemental Materials
| ested riparian    | buffer. | Therefore, |         | reforesting |             | downslope | areas    | may |              |           |         |                        |      |              |               |     |
| ----------------- | ------- | ---------- | ------- | ----------- | ----------- | --------- | -------- | --- | ------------ | --------- | ------- | ---------------------- | ---- | ------------ | ------------- | --- |
|                   |         |            |         |             |             |           |          |     | Supplemental | materials |         | associated             | with | this article | are available |     |
| be less effective |         | for flood  | control | than        | reforesting |           | midslope | and |              |           |         |                        |      |              |               |     |
|                   |         |            |         |             |             |           |          |     | online in    | the ASCE  | Library | (www.ascelibrary.org). |      |              |               |     |
upslope areas.
References
Conclusions
“On
|     |     |     |     |     |     |     |     |     | Bartholomew, | E., | and J. H. | Kwakkel. | 2020. | considering | robustness |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --------- | -------- | ----- | ----------- | ---------- | --- |
Waterresourcesplanningandmanagementstudiestypicallydonot
|          |                 |     |               |     |        |           |     |          | in the | search | phase of | robust | decision-making: |     | A comparison | of  |
| -------- | --------------- | --- | ------------- | --- | ------ | --------- | --- | -------- | ------ | ------ | -------- | ------ | ---------------- | --- | ------------ | --- |
| consider | the uncertainty |     | in hydrologic |     | models | to inform |     | multiob- |        |        |          |        |                  |     |              |     |
many-objectiverobustdecision-making,multi-scenariomany-objective
jectiveengineeringdesigns,andthefewexamplesthatareavailable optimization.”
|     |     |     |     |     |     |     |     |     | robust | decision | making, | and | many objective | robust |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | -------- | ------- | --- | -------------- | ------ | --- | --- |
intheliteraturedonotdemonstrateifconsideringsuchuncertainty
Environ.Modell.Software127(May):104699.https://doi.org/10.1016
resultsinbetterdecisions.Weexploredthequestion:Dooptimiza- /j.envsoft.2020.104699.
tionapproachesthatarerobusttomodeledstreamflowuncertainties Bentrup, G. 2008. Conservation buffers: Design guidelines for buffers,
provide better solutions than approaches that ignore streamflow corridors,andgreenways.Asheville,NC:Dept.ofAgriculture,Forest
uncertainties? We found that the robust methods, particularly the Service, SouthernResearch Station.
“The
MinMaxmethod,doprovidebetterobjectivevaluesanddecisions Beven, K., and A. Binley. 1992. future of distributed models:
Modelcalibrationanduncertaintyprediction.”Hydrol.Process.6(3):
compared to methods that only consider the single most likely 279–298.https://doi.org/10.1002/hyp.3360060305.
modelparameterization.Furthermore,wedemonstratedthatignor- Beven,K.,andJ.Freer.2001.“Equifinality,dataassimilation,anduncer-
| ing model | uncertainty |     | could | lead to | underperformance |     | of  | designs |        |            |               |     |                                 |     |     |     |
| --------- | ----------- | --- | ----- | ------- | ---------------- | --- | --- | ------- | ------ | ---------- | ------------- | --- | ------------------------------- | --- | --- | --- |
|           |             |     |       |         |                  |     |     |         | tainty | estimation | inmechanistic |     | modellingofcomplexenvironmental |     |     |     |
forfloodcontrolandworsethanexpectedlowflows.Theseresults methodology.” (1–4): 11–29.
|     |     |     |     |     |     |     |     |     | systems | using | the glue |     |     | J. Hydrol. | 249 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----- | -------- | --- | --- | ---------- | --- | --- |
suggest that integrating model uncertainty into water systems https://doi.org/10.1016/S0022-1694(01)00421-8.
| ©ASCE |     |     |     |     |     |     |     | 04025042-11 |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

Blum, A. G., P. J. Ferraro, S. A. Archfield, and K. R. Ryberg. 2020. InspectAPedia. 2024. “Septic drainfield design: Septic size requirements
“Causal effect of impervious cover on annual flood magnitude for guide.”AccessedJune20,2024.https://inspectapedia.com/septic/Septic
theunitedstates.”Geophys.Res.Lett.47(5):e2019GL08648.https:// -Drainfield-Size.php.
doi.org/10.1029/2019GL086480. Jia,Y.,andT.B.Culver.2006.“Robustoptimizationfortotalmaximum
Brodeur, Z., S. Wi, G. Shabestanipour, J. Lamontagne, and dailyloadallocations.”WaterResour.Res.42(2):W02412.https://doi
S.Steinschneider.2024.“Ahybrid,non-stationarystochasticwatershed .org/10.1029/2005WR004079.
model (SWM) for uncertain hydrologic simulations under climate Karimi,T.,P.Reed,K.Malek,andJ.Adam.2022.“Diagnosticframework
change.”WaterResour.Res.60(5):e2023WR035042.https://doi.org for evaluating how parametric uncertainty influences agro-hydrologic
/10.1029/2023WR035042. modelprojectionsofcropyieldsunderclimatechange.”WaterResour.
| Buechel,   | M., L. Slater, | and | S. Dadson. |         | 2022. “Hydrological |                  | impact of |      |         |                |     |                                 |     |     |     |
| ---------- | -------------- | --- | ---------- | ------- | ------------------- | ---------------- | --------- | ---- | ------- | -------------- | --- | ------------------------------- | --- | --- | --- |
|            |                |     |            |         |                     |                  |           | Res. | 58 (6): | e2021WR031249. |     | https://doi.org/10.1029/2021WR0 |     |     |     |
| widespread | afforestation  |     | in Great   | Britain | using               | a large ensemble | of        |      |         |                |     |                                 |     |     |     |
31249.
modelledscenarios.”Commun.EarthEnviron.3(1):6.https://doi.org Kavianihamedani,H.,J.D.Quinn,andJ.D.Smith.2024.“Newdiagnostic
/10.1038/s43247-021-00334-0.
|     |     |     |     |     |     |     |     | assessment | of  | MCMC | algorithm | effectiveness, |     | efficiency, | reliability, |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ---- | --------- | -------------- | --- | ----------- | ------------ |
Chamberlain, S. 2019. “rnoaa: ‘NOAA’ weather data from R.” Accessed controllability.” 42385–42400.
|     |     |     |     |     |     |     |     | and |     | IEEE | Access | 12 (Mar): |     |     | https://doi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | ------ | --------- | --- | --- | ----------- |
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC June20,2019.https://cran.r-project.org/package=rnoaa.
.org/10.1109/ACCESS.2024.3378752.
| Chesapeake  | Bay Program. |                             | 2023. | Chesapeake | Bay      | Land Use | and Land |            |              |     |        |       |          |     |               |
| ----------- | ------------ | --------------------------- | ----- | ---------- | -------- | -------- | -------- | ---------- | ------------ | --- | ------ | ----- | -------- | --- | ------------- |
|             |              |                             |       |            |          |          |          | Klotz, D., | F. Kratzert, | M.  | Gauch, | A. K. | Sampson, | J.  | Brandstetter, |
| Cover(LULC) |              | database2022edition.Reston, |       |            | VA:USGS. |          |          |            |              |     |        |       |          |     |               |
G.Klambauer,S.Hochreiter,andG.Nearing.2022.“Uncertaintyes-
“Hillslope
Fan, Y., et al. 2019. hydrology in global change research and timationwithdeeplearningforrainfall-runoffmodeling.”Hydrol.Earth
|     | modeling.” |     |     |     |     | 1737–1772. |     |     |     |     |     |     |     |     |     |
| --- | ---------- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
earth system Water Resour. Res. 55 (2): Syst. Sci. 26 (6): 1673–1693. https://doi.org/10.5194/hess-26-1673
| https://doi.org/10.1029/2018WR023903. |     |     |     |     |     |     |     | -2022. |     |     |     |     |     |     |     |
| ------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
Fletcher,T.D.,etal.2015.“SUDS,LID,BMPS,WSUDandmore—The
Kraft,D.1988.Asoftwarepackageforsequentialquadraticprogramming.
evolutionandapplicationofterminologysurroundingurbandrainage.”
|     |     |     |     |     |     |     |     | Köln, | Germany: | Forschungsbericht- |     |     | Deutsche | Forschungs- | und |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | -------- | ------------------ | --- | --- | -------- | ----------- | --- |
525–542.
Urban Water J. 12 (7): https://doi.org/10.1080/1573062X Versuchsanstalt furLuft-undRaumfahrt.
.2014.916314. Laloy,E.,andJ.A.Vrugt.2012.“High-dimensionalposteriorexploration
Giacomoni,M.H.,andJ.Joseph.2017.“Multi-objectiveevolutionaryop-
|     |     |     |     |     |     |     |     | of hydrologic |     | models | using | multiple-try | dream | (zs) | and high- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | ------ | ----- | ------------ | ----- | ---- | --------- |
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD
timization and Monte Carlo simulation for placement of low impact performancecomputing.”WaterResour.Res.48(1):W01526.https://
developmentinthecatchmentscale.”J.WaterResour.Plann.Manage.
doi.org/10.1029/2011WR010608.
143 (9): 04017053. https://doi.org/10.1061/(ASCE)WR.1943-5452.00 Lamontagne, J. R., C. A. Barber, and R. M. Vogel. 2020. “Improved
00812.
2016.“Isrobustnessreallyrobust?How estimators of model performance efficiency for skewed hydrologic
Giuliani, M.,andA.Castelletti. data.”WaterResour.Res.56(9):e2020WR027101.https://doi.org/10
| different | definitions | of  | robustness | impact | decision-making |     | under |     |     |     |     |     |     |     |     |
| --------- | ----------- | --- | ---------- | ------ | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
climatechange.”Clim.Change135(3):409–424.https://doi.org/10.1007 .1029/2020WR027101.
Laumanns,M.,L.Thiele,K.Deb,andE.Zitzler.2002.“Combiningcon-
| /s10584-015-1586-9. |     |     |     |     |     |     |     |          |     |           |                 |     |                |     | optimization.” |
| ------------------- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --------- | --------------- | --- | -------------- | --- | -------------- |
|                     |     |     |     |     |     |     |     | vergence | and | diversity | in evolutionary |     | multiobjective |     |                |
Golden, H. E., and N. Hoghooghi. 2018. “Green infrastructure and its 263–282.
|                 |     |          |             |     |           |       |              | Evol. | Comput. | 10 (3): |     | https://doi.org/10.1162/106365602 |     |     |     |
| --------------- | --- | -------- | ----------- | --- | --------- | ----- | ------------ | ----- | ------- | ------- | --- | --------------------------------- | --- | --- | --- |
| catchment-scale |     | effects: | An emerging |     | science.” | Wiley | Interdiscip. |       |         |         |     |                                   |     |     |     |
760234108.
| Rev.:Water   | 5(1):                     | e1254.https://doi.org/10.1002/wat2.1254. |        |     |                       |                |     |             |           |             |       |               |       |           |             |
| ------------ | ------------------------- | ---------------------------------------- | ------ | --- | --------------------- | -------------- | --- | ----------- | --------- | ----------- | ----- | ------------- | ----- | --------- | ----------- |
|              |                           |                                          |        |     |                       |                |     | Lehner, F., | C. Deser, | N. Maher,   | J.    | Marotzke,     | E. M. | Fischer,  | L. Brunner, |
| Hadka, D.,   | and P.                    | Reed. 2013.                              | “Borg: | An  | auto-adaptive         | many-objective |     |             |           |             |       |               |       |           |             |
|              |                           |                                          |        |     |                       |                |     | R. Knutti,  | and       | E. Hawkins. | 2020. | “Partitioning |       | climate   | projection  |
| evolutionary | computingframework.”Evol. |                                          |        |     | Comput.21(2):231–259. |                |     |             |           |             |       |               |       |           |             |
|              |                           |                                          |        |     |                       |                |     | uncertainty | with      | multiple    | large | ensembles     | and   | cmip5/6.” | Earth Syst. |
https://doi.org/10.1162/EVCO_a_00075.
|            |        |             |              |     |                 |     |          | Dyn. | 11(2): 491–508.https://doi.org/10.5194/esd-11-491-2020. |     |     |     |     |     |     |
| ---------- | ------ | ----------- | ------------ | --- | --------------- | --- | -------- | ---- | ------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
| Hadka, D., | and P. | Reed. 2015. | “Large-scale |     | parallelization | of  | the borg |      |                                                         |     |     |     |     |     |     |
Lin,L.2019a.“GIS2RHESSys.”AccessedSeptember25,2019.https://
| multiobjective | evolutionary |     | algorithm |     | to enhance | the management | of  |     |     |     |     |     |     |     |     |
| -------------- | ------------ | --- | --------- | --- | ---------- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
github.com/laurencelin/GIS2RHESSys.
complexenvironmentalsystems.”Environ.Modell.Software69(Jul):
|     |     |     |     |     |     |     |     | Lin, L. 2019b. | “RHESSysEastCoast.” |     |     | Accessed | September |     | 13, 2019. |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | ------------------- | --- | --- | -------- | --------- | --- | --------- |
353–369.https://doi.org/10.1016/j.envsoft.2014.10.014.
https://github.com/laurencelin/RHESSysEastCoast.
| Hartig, F., | F. Minunno, | and | S. Paul. | 2017. | “BayesianTools: |     | General- |               |                         |     |     |     |       |            |         |
| ----------- | ----------- | --- | -------- | ----- | --------------- | --- | -------- | ------------- | ----------------------- | --- | --- | --- | ----- | ---------- | ------- |
|             |             |     |          |       |                 |     |          | Lin, L. 2021. | “RHESSys—EastCoast—Rral |     |     |     | urban | catchment: | Baisman |
purposeMCMCandSMCsamplersandtoolsforBayesianstatistics.”
|     |     |     |     |     |     |     |     | Run, | MD, U.S.” | Accessed | June | 14, 2021. | http://www.hydroshare.org |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --------- | -------- | ---- | --------- | ------------------------- | --- | --- |
AccessedDecember20,2017.https://github.com/florianhartig/Bayesian
/resource/424ff8bc247c43d09a168c2dbd808f52.
Tools.
Herbst, R. S., T. B. Culver, L. E. Band, B. Wilson, and J. D. Quinn. Lin,L.,L.E.Band,J.M.Vose,T.Hwang,C.F.Miniat,andP.V.Bolstad.
2019.“Ecosystemprocessesatthewatershedscale:Influenceofflow-
| 2023. | “Integrating | social | equity | into | multiobjective | optimization |     |     |     |     |     |     |     |     |     |
| ----- | ------------ | ------ | ------ | ---- | -------------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
of urban stormwater low-impact development.” J. Water Resour. path patterns of canopy ecophysiology on emergent catchment water
|     |     |     |     |     |     |     |     |     | cycling.” |     |     |     | 1–15. |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | ----- | --- | --- |
Plann.Manage.149(8):04023038.https://doi.org/10.1061/JWRMD5 and carbon Ecohydrology 12 (5): https://doi.org/10
| .WRENG-5981. |     |     |     |     |     |     |     | .1002/eco.2093. |     |     |     |     |     |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- | --- |
McMillan,H.,R.Araki,S.Gnann,R.Woods,andT.Wagener.2023.“How
Herman,J.D.,J.D.Quinn,S.Steinschneider,M.Giuliani,andS.Fletcher.
2020.“Climateadaptationasacontrolproblem:Reviewandperspec- dohydrologistsperceivewatersheds?Asurveyandanalysisofpercep-
tiveson dynamic water resources planning under uncertainty.” Water tual model figures for experimental watersheds.” Hydrol. Process.
Resour.Res.56(2):e24389.https://doi.org/10.1029/2019WR025502. 37 (3): e14845.https://doi.org/10.1002/hyp.14845.
Herrera,P.A.,M.A.Marazuela,andT.Hofmann.2022.“Parameteresti- McPhail,C.,H.R.Maier,J.H.Kwakkel,M.Giuliani,A.Castelletti,and
mation and uncertainty analysis in hydrological modeling.” WIREs S.Westra.2018.“Robustnessmetrics:Howaretheycalculated,when
Water 9(1): e1569.https://doi.org/10.1002/wat2.1569. should theybeusedandwhydotheygivedifferent results?”Earth’s
Houska,T.,P.Kraft,A.Chamorro-Chavez,andL.Breuer.2015.“Spotting Future6 (2):169–191.https://doi.org/10.1002/2017EF000649.
model parameters using a ready-made python package.” PLOS one Nash,J.,andJ.Sutcliffe.1970.“Riverflowforecastingthroughconceptual
modelsparti—Adiscussionofprinciples.”J.Hydrol.10(3):282–290.
| 10(12): | e0145180.https://doi.org/10.1371/journal.pone.0145180. |     |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ------- | ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Hung,F.,C.Harman,B.Hobbs,andM.Sivapalan.2020.“Assessmentof https://doi.org/10.1016/0022-1694(70)90255-6.
O’Neil-Dunne,J.,andM.Grove.2004.“GISshapefile:Transportation,ma-
climate,sizing,andlocationcontrolsongreeninfrastructureefficacy:A
framework.” jor roads, Baltimore city: GDT roads.” Accessed February 22, 2018.
| timescale |     |     | Water Resour. |     | Res. 56 (5): | e2019WR026141. |     |     |     |     |     |     |     |     |     |
| --------- | --- | --- | ------------- | --- | ------------ | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
https://doi.org/10.6073/pasta/3046b7191e6728ff387e27e40802eb5a.
https://doi.org/10.1029/2019WR026141.
Hurtado-Pidal, J., J. S. A. Triana, M. Aguayo, O. Link, B. G. Valencia, Penning, E., R. P. Burgos, M. Mens, R. Dahm, and K. de Bruijn. 2023.
| E.Espitia-Sarmiento,andB.Conicelli.2022.“Isforestlocationmore |     |     |     |     |     |     |     | “Nature-based |     |           |            |     |          |     |               |
| ------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --------- | ---------- | --- | -------- | --- | ------------- |
|                                                               |     |     |     |     |     |     |     |               |     | solutions | for floods | and | droughts | and | biodiversity: |
regulation?” Dowehavesufficientproofoftheirfunctioning?”CambridgePrisms:
| important | than | forest fragmentation |     | for | flood |     | Ecol. Eng. |     |     |     |     |     |     |     |     |
| --------- | ---- | -------------------- | --- | --- | ----- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
183(Oct): 106764.https://doi.org/10.1016/j.ecoleng.2022.106764. Water 1 (Jan):e11.https://doi.org/10.1017/wat.2023.12.
| ©ASCE |     |     |     |     |     |     | 04025042-12 |     |     |     |     | J.WaterResour.Plann.Manage. |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042

Pennino,M.J.,R.I.McDonald,andP.R.Jaffe.2016.“Watershed-scale Landscape Archit. 2022 (7): 549–560. https://doi.org/10.14627
| impacts | of stormwater | green | infrastructure |     | on hydrology, |     | nutrient | /537724052. |     |     |     |     |     |
| ------- | ------------- | ----- | -------------- | --- | ------------- | --- | -------- | ----------- | --- | --- | --- | --- | --- |
fluxes, and combined sewer overflows in the mid-Atlantic region.” Tsai,W.-P.,D.Feng,M.Pan,H.Beck,K.Lawson,Y.Yang,J.Liu,and
Sci. Total Environ. 565 (Sep): 1044–1053. https://doi.org/10.1016/j C.Shen.2021.“Fromcalibrationtoparameterlearning:Harnessingthe
.scitotenv.2016.05.101. scaling effects of big data in geoscientific modeling.” Nat. Commun.
Piscopo,A.N.,C.P.Weaver,andN.E.Detenbeck.2021.“Usingmulti- 12 (1): 5988.https://doi.org/10.1038/s41467-021-26107-z.
objectiveoptimizationtoinformgreeninfrastructuredecisionsaspartof Vaghefi, S. A., M. Iravani, D. Sauchyn, Y. Andreichuk, G. Goss, and
robustintegratedwaterresourcesmanagementplans.”J.WaterResour. M.Faramarzi.2019.“Regionalizationandparameterizationofahydro-
Plann. Manage. 147 (6): 04021025. https://doi.org/10.1061/(ASCE) logicmodelsignificantlyaffectthecascadeofuncertaintyinclimate-
WR.1943-5452.0001369. impactprojections.”Clim.Dyn.53(5–6):2861–2886.https://doi.org/10
.1007/s00382-019-04664-w.
| Poff, N. L., | J. D. | Allan, M. | B. Bain, | J. R. | Karr, K. | L. Prestegaard, |     |     |     |     |     |     |     |
| ------------ | ----- | --------- | -------- | ----- | -------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
B.D.Richter,R.E.Sparks,andJ.C.Stromberg.1997.“Thenatural vanMeerveld,H.J.I.,J.P.G.Jones,C.P.Ghimire,B.W.Zwartendijk,
flowregime.”Bioscience47(11):769–784.https://doi.org/10.2307/13 J.Lahitiana,M.Ravelona,andM.Mulligan.2021.“Forestregeneration
|     |     |     |     |     |     |     |     | can positively |     | contribute to | local hydrological | ecosystem | services: |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --- | ------------- | ------------------ | --------- | --------- |
13099.
 .seigolonhcet ralimis ro ecnegilletni laicifitra fo gniniart dna gninim atad dna txet rof sthgir gnidulcni ,devreser sthgir lla ;ECSA thgirypoC Quinn,J.D.,P.M.Reed,M.Giuliani,andA.Castelletti.2017.“Rivalfram- Implications for forest landscape restoration.” J. Appl. Ecol. 58 (4):
755–765.https://doi.org/10.1111/1365-2664.13836.
ings:Aframeworkfordiscoveringhowproblemformulationuncertain-
|            |      |            |            |          |           | systems.” |     | Vrugt,J.A.2016.“MarkovchainMonteCarlosimulationusingthedream |     |     |     |     |     |
| ---------- | ---- | ---------- | ---------- | -------- | --------- | --------- | --- | ------------------------------------------------------------ | --- | --- | --- | --- | --- |
| ties shape | risk | management | trade-offs | in water | resources |           |     |                                                              |     |     |     |     |     |
7208–7233. software package: Theory, concepts, and MATLAB implementation.”
| Water Resour. |     | Res. 53 (8): |     | https://doi.org/10.1002/2017 |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ------------ | --- | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Environ.Modell.Software75(Jan):273–316.https://doi.org/10.1016/j
WR020524.
.envsoft.2015.08.013.
| Schoups, G., | and | J. A. Vrugt.         | 2010. | “A formal     | likelihood | function | for    |                |              |          |             |            |               |
| ------------ | --- | -------------------- | ----- | ------------- | ---------- | -------- | ------ | -------------- | ------------ | -------- | ----------- | ---------- | ------------- |
|              |     |                      |       |               |            |          |        | Wald, A. 1949. | “Statistical | decision | functions.” | Ann. Math. | Stat. 20 (2): |
| parameter    | and | predictive inference |       | of hydrologic | models     | with     | corre- |                |              |          |             |            |               |
165–205.https://doi.org/10.1214/aoms/1177730030.
| lated, heteroscedastic, |     | and | non-Gaussian | errors.” | Water | Resour. | Res. |     |     |     |     |     |     |
| ----------------------- | --- | --- | ------------ | -------- | ----- | ------- | ---- | --- | --- | --- | --- | --- | --- |
Webber,M.K.,andC.Samaras.2022.“Areviewofdecisionmakingunder
| 46(10): | 2009WR008933.https://doi.org/10.1029/2009WR008933. |     |     |     |     |     |     |     |     |     |     |     |     |
| ------- | -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
deepuncertaintyapplicationsusinggreeninfrastructureforfloodman-
Shavazipour,B.,J.H.Kwakkel,andK.Miettinen.2021.“Multi-scenario
|     |     |     |     |     |     |     |     | agement.” | Earth’s | Future 10 | (7): e2021EF002322. | https://doi.org/10 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ------- | --------- | ------------------- | ------------------ | --- |
multi-objectiverobustoptimizationunderdeepuncertainty:Aposteriori
 .62/21/11 no ytisrevinU ijgnoT yb gro.yrarbilecsa morf dedaolnwoD  .1029/2021EF002322.
| approach.” | Environ. | Modell. | Software | 144 | (Oct): 105134. | https://doi |     |     |     |     |     |     |     |
| ---------- | -------- | ------- | -------- | --- | -------------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
Welty,C.,andJ.Lagrosa.2018.“Precipitationmeasurementsateightsta-
.org/10.1016/j.envsoft.2021.105134.
tionsfortheBaltimoreecosystemstudy.”AccessedFebruary26,2018.
| Smith, J. D.2021. |     | “RHESSys_ParamSA-Cal-GIOpt.” |     |     | Accessed |     | June 16, |     |     |     |     |     |     |
| ----------------- | --- | ---------------------------- | --- | --- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- |
https://doi.org/10.6073/pasta/56a2cd35bdd8aa1978529fe0404573ab.
2024.https://github.com/jds485/RHESSys_ParamSA-Cal-GIOpt.
|               |            |              |             |             |                   |           |          | Williams, T., | S.Guikema,   | D. Brown,and | A.              | Agrawal. 2020. | “Assessing     |
| ------------- | ---------- | ------------ | ----------- | ----------- | ----------------- | --------- | -------- | ------------- | ------------ | ------------ | --------------- | -------------- | -------------- |
| Smith, J. D., | L. Lin,    | J. D. Quinn, | and         | L. E. Band. | 2022.             | “Guidance | on       |               |              |              |                 |                |                |
|               |            |              |             |             |                   |           |          | model         | equifinality | for robust   | policy analysis | in             | complex socio- |
| evaluating    | parametric | model        | uncertainty | at          | decision-relevant |           | scales.” |               |              |              |                 |                |                |
environmentalsystems.”Environ.Modell.Software134(Dec):104831.
| Hydrol. | Earth | Syst. Sci. |     | 2519–2539. |     |     |     |     |     |     |     |     |     |
| ------- | ----- | ---------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
26 (9): https://doi.org/10.5194 https://doi.org/10.1016/j.envsoft.2020.104831.
/hess-26-2519-2022. ZatarainSalazar,J.,P.M.Reed,J.D.Quinn,M.Giuliani,andA.Castelletti.
Steinschneider, S., A. Polebitski, C. Brown, and B. H. Letcher. 2012. 2017.“Balancingexploration,uncertaintyandcomputationaldemands
“Towardastatisticalframeworktoquantifytheuncertaintiesofhydro-
|     |     |     |     |     |     |     |     | in many | objective | reservoir | optimization.” | Adv. | Water Resour. |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | --------- | --------- | -------------- | ---- | ------------- |
change.”
logic response under climate Water Resour. Res. 48 (11): 109(Nov):196–210.https://doi.org/10.1016/j.advwatres.2017.09.014.
W11525.https://doi.org/10.1029/2011WR011318. Zhang, J., Z. Yu, B. Zhao, R. Sun, and H. Vejre. 2020. “Links between
Tague,C.L.,andL.E.Band.2004.“RHESSys:RegionalHydro-Ecologic
greenspaceandpublichealth:Abibliometricreviewofglobalresearch
System—An
Simulation object-oriented approach to spatially distrib- trends and future prospects from 1901 to 2019.” Environ. Res. Lett.
uted modeling of carbon, water, and nutrient cycling.” Earth Interact 15 (6): 063001.https://doi.org/10.1088/1748-9326/ab7f64.
8(19):1–42.https://doi.org/10.1175/1087-3562(2004)8<1:RRHSSO>2 Zhang,R.,L.E.Band,andP.M.Groffman.2023.“Balancinguplandgreen
.0.CO;2. infrastructure andstream restoration to recover urbanstormwater and
Tebyanian,N.,H.Wu,L.Iulo,andK.Keller.2022.“Uncertaintyconsid- nitrateloadretention.”J.Hydrol.626(Nov):130364.https://doi.org/10
erations in green infrastructure optimization: A review.” J. Digital .1016/j.jhydrol.2023.130364.
| ©ASCE |     |     |     |     |     |     | 04025042-13 |     |     |     | J.WaterResour.Plann.Manage. |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --------------------------- | --- | --- |
 J. Water Resour. Plann. Manage., 2025, 151(9): 04025042