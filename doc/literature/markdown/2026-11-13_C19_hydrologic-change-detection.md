WATERRESOURCES RESEARCH, VOL.46, W11544, doi:10.1029/2009WR008601,2010
| In      | lieu    | of the paired |            | catchment     |          | approach: | Hydrologic |             | model |     |     |     |     |
| ------- | ------- | ------------- | ---------- | ------------- | -------- | --------- | ---------- | ----------- | ----- | --- | --- | --- | --- |
| change  |         | detection     | at         | the catchment |          | scale     |            |             |       |     |     |     |     |
|         | Zégre,1 |               | Skaugset,2 |               |          | Som,3     |            | McDonnell,2 |       |     |     |     |     |
| Nicolas |         | Arne          | E.         |               | Nicholas | A.        | Jeffrey    | J.          |       |     |     |     |     |
| and     | Lisa M. | Ganio3        |            |               |          |           |            |             |       |     |     |     |     |
Received2September2009;revised22July2010;accepted6August2010;published23November2010.
[1] Thepairedcatchmentapproachhasbeenthepredominantmethodfordetectingthe
effectsofdisturbanceoncatchment‐scalehydrology.Notwithstanding,theutilityofthis
approachislimitedbyregressionmodelsamplesize,variabilitybetweenpairedcatchments,
typeIIerror,andtheinabilityoflocatingalong‐termsuitablecontrol.Anincreasingly
commonpracticeistouserainfall‐runoffmodelstodiscerntheeffectofdisturbanceon
hydrology,butfewhydrologicmodelstudies(1)considerproblemsassociatedwithmodel
identification,(2)useformalstatisticalmethodstoevaluatethesignificanceofhydrologic
changerelativetovariationsinrainfallandstreamflow,and(3)applychangedetection
modelstoundisturbedcatchmentstotesttheapproach.Wepresentanalternativemethod
tothepairedcatchmentapproachandimproveonstand‐alonehydrologicmodelingto
discerntheeffectsofforestharvestingatthecatchmentscale.Ourmethodcombinesrainfall‐
runoffmodelingtoaccountfornaturalfluctuationsindailystreamflow,uncertaintyanalyses
usingthegeneralizedlikelihooduncertaintyestimationmethodtoidentifyandseparate
hydrologicmodeluncertaintyfromunexplainedvariation,andGLSregressionchange
detectionmodelstoprovideaformalexperimentalframeworkfordetectingchangesin
dailystreamflowrelativetovariationsindailyhydrologicandclimaticdata.Weinclude
statisticalanalysesofclimatevariationandatwo‐partevaluationtoexploremodel
performanceandaccountforunexplainedvariation.Evaluationsconsistedofapplying
ourmethodtoacontrolcatchmentandtoaperiodpriortoharvestinginatreatedcatchment
todemonstratethatourmethodwascapableofcapturingtheabsenceoflandusechangeinan
undisturbedcatchmentandcapturingtheabsenceoflandusechangeduringaperiodof
nodisturbanceintheharvestedcatchment.Inaddition,weexplorethesensitivityofour
methodtomodelidentification,numberofsimulations,andlikelihoodthresholdsformodel
identification.Weshowthatanincreaseinthenumberofmodelsimulationsdoesnot
necessarilyresultinincreasedchangedetectionperformance.Ourmethodisapotentially
usefulalternativetothepairedcatchmentapproachwherereferencecatchmentsarenot
possibleandtostand‐alonehydrologicmodelingfordetectingtheeffectsoflandusechange
onhydrology.
Citation: Zégre,N., A.E. Skaugset, N.A.Som, J.J.McDonnell, andL. M.Ganio (2010), In lieuof the paired catchment
approach: Hydrologicmodel change detection atthe catchment scale,Water Resour.Res., 46,W11544,
doi:10.1029/2009WR008601.
process‐level
| 1.  | Introduction |     |     |     |     |     | resources | depends | on understanding |     | both | the |     |
| --- | ------------ | --- | --- | --- | --- | --- | --------- | ------- | ---------------- | --- | ---- | --- | --- |
changesinrunoffgeneration,storage,andmovementofwater
| [2]       | The impact | of forest    | management |          | on catchment‐scale |          |         |            |              |             |          |                |             |
| --------- | ---------- | ------------ | ---------- | -------- | ------------------ | -------- | ------- | ---------- | ------------ | ----------- | -------- | -------------- | ----------- |
|           |            |              |            |          |                    |          | through | catchments | and          | the ability | to       | detect changes | that        |
| hydrology |            | has remained | a central  | research | interest           | in water |         |            |              |             |          |                |             |
|           |            |              |            |          |                    |          | occur   | following  | disturbance. | Here        | we focus | on             | the second: |
resourcesforseveraldecades[e.g.,Bates,1921;Boschand catchment‐level
|          |       |       |               |        |       |           | the ability | to  | detect |     | changes | in  | hydrologic |
| -------- | ----- | ----- | ------------- | ------ | ----- | --------- | ----------- | --- | ------ | --- | ------- | --- | ---------- |
| Hewlett, | 1982; | Moore | and Wondzell, | 2005]. | There | is little |             |     |        |     |         |     |            |
behaviorfollowingdisturbance.
| doubt | of the | relationship | between | forests | and | hydrology |     |     |     |     |     |     |     |
| ----- | ------ | ------------ | ------- | ------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
[3] Inthisstudywepresentapotentiallyusefulalternative
| [Eisenbies |     | et al., 2007], | but | the sustainability |     | of water |             |        |              |            |           |          |            |
| ---------- | --- | -------------- | --- | ------------------ | --- | -------- | ----------- | ------ | ------------ | ---------- | --------- | -------- | ---------- |
|            |     |                |     |                    |     |          | to the      | paired | catchment    | approach   | to detect | the      | effects of |
|            |     |                |     |                    |     |          | disturbance |        | on catchment | hydrology. | The       | proposed | change     |
1Division of Forestry and Natural Resources, West Virginia detectionmethodcombineshydrologicmodeling,uncertainty
University,Morgantown,WestVirginia,USA. analysis, and time series regression to isolate the effects of
2DepartmentofForestEngineering,Resources,andManagement, forest harvesting from the large natural variability of daily
OregonStateUniversity,Corvallis,Oregon,USA. streamflow.Thespecificobjectivesofthisstudyare(1)touse
3Department
of Forest Ecosystems and Society, Oregon State hydrologic modeling to account for natural fluctuations in
University,Corvallis,Oregon,USA.
|     |     |     |     |     |     |     | daily | streamflow, | (2) to | use model | uncertainty |     | analysis to |
| --- | --- | --- | --- | --- | --- | --- | ----- | ----------- | ------ | --------- | ----------- | --- | ----------- |
Copyright2010bytheAmericanGeophysicalUnion. identify and separate model uncertainty from unexplained
0043‐1397/10/2009WR008601 variation,(3)toprovideaformalexperimentalframeworkfor
W11544
|     |     |     |     |     |     |     |     |     |     |     |     |     | 1 of 20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- |

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
detecting change in time series data, (4) to explore the sen- observed and predicted values for time j; and (4) perform
sitivity of model change detection to different likelihood changedetectiononresidualsbyevaluatingtheproportionof
thresholds,and(5)toexploretheinfluenceofsimulationsize postdisturbance residuals that exceed prediction limits. A
onchangedetection.Thereareavarietyoftermsusedinter- disproportionatenumberofpostdisturbanceresidualsexceed-
changeablyinstatisticalandhydrologicmodelingliterature. ing prediction limits is an indication of treatment effects
Wedefinethefollowingtermsforclarityofourpresentation: [Harretal.,1979].Forexample,using95%predictioninter-
modeluncertaintyisthevariationsinstreamflowsimulations vals, significant changes are detected if >5% of the post-
resultingfromerrorsinmodelstructure,modelidentification, disturbanceresidualsexceedthepredictionlimits.
andobservedinputdata;statisticaluncertaintyisthevariation [8] Important among several limitations of this approach
of statistical model parameters given the parameters are are the relatively few samples used for model development
estimatedusingsamplesofdataandthelackofmodelfitto and chronological pairing of events. Regression change
observedresponseandexplanatoryvariables(residuals);and detectionrequiresnormallydistributedandtemporallyinde-
residuals, (cid:1)^ j, are the difference between observations and pendent residuals, homoscedastic variance, and linearity
predictedvalues(y −^y)fromregression. between response and explanatory variables [Ramsey and
j j
Schafer, 2002]. In many cases these approaches are applied
2. Literature Review tohydrologicresponsevariablesmeasuredatannual[Harris,
1977] or storm‐based [Rothacher, 1973] time steps when
[4] Discerning the hydrologic responses of catchments to
observationsarelikelytomeettherequirementsofregression.
natural and anthropogenic disturbances are based either on
However,smallsamplesizeinmodeldevelopmentcaninflate
thepairedcatchmentapproach(section2.1)orontheuseof
typeIandtypeIIerrorpotentiallyobfuscatingthetrueeffects
rainfall‐runoff hydrologic models (section 2.2), but there is
ofdisturbancesonhydrologicbehavior.Alilaetal.[2009]
no consensus on the most satisfactory approach [Hewlett,
discussed problems that arise from chronological pairing of
1971;SchnorbusandAlila,2004;Alilaetal.,2009].Below
eventsanddemonstratedhowinappropriatepairingandsta-
we review how eachmethodis usedto detectchange at the
tisticalanalysisresultedinincorrectestimatesofchangesin
catchmentscale.
floodmagnitudebecauseneitherthepairingortestsaccount
for changes in variance or flood frequency. Chronological
2.1. Methods Based on Paired Catchment Approach pairing of floods is difficult because storms do not always
coincideintime,duration,intensity,orspatialextent[Thomas
[5] The paired catchment approach [Hewlett, 1971] has
andMegahan,1998]betweenthepairedcatchments.
beenthepredominantmethodfordetectingtheeffectsofforest
management of hydrology, starting with first experiment
[9] Advances in computational power and measurement
technology have permitted the development of regression
at Wagon Wheel Gap, Colorado, in 1910 [Bates, 1921].
modelsusingdatacollectedatgreatfrequencies[e.g.,Jackson
Reviews of this approach are given by Bosch and Hewlett
etal.,2001;Swanketal.,2001]butonlyafewstudiesaddress
[1982], Stednick [1996], Moore and Wondzell [2005]. The
problems associated with autocorrelation. For example,
paired catchment approach establishes statistical relation-
Watsonetal.[2001]usedOLSregressiontostudytheeffects
shipsforcatchmentoutletresponses(e.g.,peakflow)between
offorestharvestingonmonthlystreamflowbyadjustingre-
twopairedcatchmentsduringacalibrationperiod,whereboth
siduals using a first‐order (AR1) autocorrelation filter prior
catchmentsareundisturbed.Ideally,catchmentsaresimilarin
to computing prediction limits. Generalized least‐squares
size, locale, and share similar land use, climate, and physio-
(GLS) regression was used by Gomi et al. [2006] to fit
graphic attributes. Following calibration, land use treatments
preharvest daily stream temperatures in British Columbia
areappliedtoonecatchment(treated),whiletheothercatch-
andbyZégre[2009]todailystreamflowmodelsinOregonto
mentremainsunchanged(control)andhydrologicdifferences
evaluate the effects of forest harvesting in headwater catch-
between them are indicative of treatment effect. The control
ments. In both studies, model residuals were adjusted to
catchmentservesasaclimaticstandardtoaccountandcorrect
accountforuptothreeorders(AR3)ofautocorrelation.
experimentalresultsformeteorologicalinfluences.
[6] The standard approach for detecting change in the
[10] The primary objective of time series modeling is to
paired catchment design is through ordinary least‐squares detect and describe all sources of variation in the given
sequence of observations [Machiwal and Jha, 2008]. How-
(OLS)regression.Ifobservationsaretemporallyscaledsuch
ever, a trade‐off between the frequency of streamflow
thattheyareindependent,theregressionmodelis
observations used to develop time series models and the
abilitytodetectchangesinhydrologywasreportedbyZégre
y ¼(cid:3) þx(cid:3) þ(cid:1); ð1Þ
j 0 j 1 j [2009].Zégre[2009]wasnotabletodetectchangesinrunoff
followingclear‐cutharvesting(31%to65%basinharvested)
wherey istheobservedresponsevariableattimejfromthe
j inseveralexperimentalheadwatercatchmentusingdailyGLS
treatedcatchment;x isobservedexplanatoryvariableattime
j models. However, significant increases in runoff were
j from the control catchment; b’s are coefficients to be esti-
detectedusingmonthlystreamflowregressionmodels.Itwas
matedbyregression;and(cid:1) iserrorattimej,where(cid:1)∼N(0,s2).
j hypothesized that the inability to detect changes in runoff,
[7] Thisapproachincludesthefollowingsteps:(1)fitreg-
whenitwasplausibletoexpectsuchincreases(areaharvested
ression model (equation (1)) to predisturbance observations
>20% [Bosch and Hewlett, 1982]), was related to not fully
fromeachcatchment(calibration);(2)usecalibrationmodelto
accounting for all sources ofvariation between pairedcatch-
computepredictionintervalsandtopredictstreamflowinthe
ments. The ability to confidently detect change following
treated catchment based on observations from the control
disturbanceusingregressioninthepairedcatchmentapproach
during the postdisturbance period; (3) calculate model re-
is a function of discerning the degree of intercatchment and
sidualsfromequation(1)asy −(^y|x),wherey and(^y|x)are
j j j j j j intracatchmentvariabilityofprocessesandtimingbetweentwo
2 of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
paired catchments. Zégre [2009] attributed the unaccounted‐ catchmentsinAustralia.Theydevelopedregionalmodelswith
forvariationtoclimaticheterogeneity(e.g.,rainfalldistribu- several parameter sets calibrated in different agricultural
tion) and to the timing of runoff processes (e.g., catchment catchments to simulate streamflow at the beginning of their
residence time) that desynchronized measured streamflow studyandusedprecipitationdatatosimulatestreamflowover
atthecatchmentoutlets. theentirestudyperiodbasedontheregionalmodels.Residual
|              |     |       |               |     |        |     |     | errors were | calculated                                |      | as the difference |     | between   | observed |
| ------------ | --- | ----- | ------------- | --- | ------ | --- | --- | ----------- | ----------------------------------------- | ---- | ----------------- | --- | --------- | -------- |
|              |     |       |               |     |        |     |     | streamflow  | andmodeledstreamflow,simulatedfromdiffer- |      |                   |     |           |          |
| 2.2. Methods |     | Based | on Hydrologic |     | Models |     |     |             |                                           |      |                   |     |           |          |
|              |     |       |               |     |        |     |     | ent models. | Though                                    | this | study described   |     | variation | in simu- |
[11] Itisoftenimpracticaltoidentifyandestablishsuitable latedstreamflowsvis‐á‐visvaryingmodelparameters,itdid
| control catchments                                  |     | with | respect | to  | time, expense, |     | location, |                   |             |     |                   |     |             |        |
| --------------------------------------------------- | --- | ---- | ------- | --- | -------------- | --- | --------- | ----------------- | ----------- | --- | ----------------- | --- | ----------- | ------ |
|                                                     |     |      |         |     |                |     |           | not provide       | statistical |     | tests to evaluate | the | credibility | of the |
| andmarketpressures.Anincreasinglycommonpracticeisto |     |      |         |     |                |     |           | trendinresiduals. |             |     |                   |     |             |        |
usehydrologicmodelstodiscerntheeffectsofdisturbanceon [13] Thesecondapproachconsistsofcalibratingdifferent
catchment hydrology. Hydrologic models can be a useful modelsthatresemblestreamflowduringdifferentperiods.In
alternative to the paired catchment to detect changes under thiscase,amodeliscalibratedtopredisturbancestreamflow
variousdisturbances,climaticandphysiographicconditions,
conditionsusingobservedstreamflowandprecipitation,and
| and spatial | scales | [Andréassian |     | et al., | 2003]. | While | hydro- |     |     |     |     |     |     |     |
| ----------- | ------ | ------------ | --- | ------- | ------ | ----- | ------ | --- | --- | --- | --- | --- | --- | --- |
anewmodeliscalibratedtopostdisturbanceconditionsusing
logic models have been widely used to evaluate hydrologic observed streamflow and precipitation from the postdistur-
response to land use change, few change detection studies bance period. In the virtual reference discussed above, the
considerhydrologicmodeluncertaintyorincorporatehydrol- modelisusedtoreconstructstreamflow,whereasthissecond
| ogic modeling |          | into formal | statistical |       | frameworks | for | change    |          |      |           |             |         |     |           |
| ------------- | -------- | ----------- | ----------- | ----- | ---------- | --- | --------- | -------- | ---- | --------- | ----------- | ------- | --- | --------- |
|               |          |             |             |       |            |     |           | approach | uses | the model | to simulate | changes | in  | hydrology |
| detection.    | Further, | we          | are not     | aware | of studies |     | that have |          |      |           |             |         |     |           |
thatresultfromdisturbance.Twoexamplesfollow.(1)Kuczera
explored the influence of model simulation size on model et al. [1993] tested the structure of two lumped parameter
changedetection. catchment‐scalemodelsbyforcingthemodelstodescribethe
[12] Two common applications of hydrologic models in effectsofstripthinningofmountainashonwateryield.Both
| land use/land | change |     | studies | are to | (1) detect | changes |     | in     |                 |     |          |              |     |             |
| ------------- | ------ | --- | ------- | ------ | ---------- | ------- | --- | ------ | --------------- | --- | -------- | ------------ | --- | ----------- |
|               |        |     |         |        |            |         |     | models | were calibrated |     | during a | pretreatment |     | period with |
hydrologybycomparingsimulatedandobservedstreamflow
100%forestcover.Themodelparametersthatdescribeinter-
[e.g., Lørup et al., 1998] and (2) use the model to simulate ceptionandevapotranspirationweremodifiedtoaccountfor
changesinhydrologyfollowingdisturbance[e.g.,Postetal., the effect of strip thinning on water yield. Although this
1996]. The first approach (referred to as virtual control) approach does not provide formal statistical tests to detect
| consists | of calibrating |     | a before‐treatment |     | model |     | based on |         |         |         |                |       |     |            |
| -------- | -------------- | --- | ------------------ | --- | ----- | --- | -------- | ------- | ------- | ------- | -------------- | ----- | --- | ---------- |
|          |                |     |                    |     |       |     |          | change, | it does | provide | an interesting | means | of  | generating |
observedrainfallandstreamflowforuseasavirtualcontrol process‐level
|     |     |     |     |     |     |     |     | hypotheses | concerning |     |     | changes | in  | catchment |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | --- | ------- | --- | --------- |
catchment during the postdisturbance period to reconstruct hydrology.(2)Postetal.[1996]usedalumpedrainfall‐runoff
streamflow.Treatmenteffectsarediscernedasthedifferences modeltosimulatethehydrologicresponseofPicaninnyCreek
betweenobservedandsimulatedstreamflow.Anunderlying to clear‐cut harvesting. Daily rainfall, air temperature, and
| assumption | is that | catchment |     | behavior | is stationary |     | in both |             |      |          |      |         |           |            |
| ---------- | ------- | --------- | --- | -------- | ------------- | --- | ------- | ----------- | ---- | -------- | ---- | ------- | --------- | ---------- |
|            |         |           |     |          |               |     |         | streamflows | from | 36 years | were | used to | calibrate | seven pre- |
periods, but this assumption is seldom tested. Several harvestmodels,oneduring‐harvestmodel,and10postharvest
examplesofthisapplicationfollow.(1)Brandtetal.[1988]
models.Changesinhydrologywerediscernedbycomparing
rainfall‐runoff
used a semidistributed model to simulate the preharvest and postharvest model parameter sets and volu-
effectsofclear‐cutharvestinginsmallcatchmentsinSweden
metricchangesinstreamflow.
by calibrating the model to observed streamflow prior to [14] Seibert and McDonnell [2010] and Seibert et al.
harvestingandusedthecalibratedparametersandprecipita-
|     |     |     |     |     |     |     |     | [2010] | combined | both | approaches | discussed |     | above to |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | -------- | ---- | ---------- | --------- | --- | -------- |
tionafterclear‐cuttingtosimulatestreamflow.Thestudydid
|     |     |     |     |     |     |     |     | detect and | model | forest | harvesting | and | wildfire | effects |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ----- | ------ | ---------- | --- | -------- | ------- |
notincludestatisticalchangedetectionoruncertaintyanalysis. on streamflow using a rainfall‐runoff model applied to the
(2)Lavabreetal.[1993]usedalumpedrainfall‐runoffmodel
|     |     |     |     |     |     |     |     | H. J. Andrews |     | (Oregon) | and Entiat | (Washington) |     | Experi- |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | -------- | ---------- | ------------ | --- | ------- |
to assess the hydrologic response of a small Mediterranean mental Forests. Also introduced in these studies is the use
catchmenttowildfire.Theycalibratedatwo‐parametermodel model‐to‐model
|     |     |     |     |     |     |     |     | of a |     |     | approach | that compares |     | runoff sim- |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | -------- | ------------- | --- | ----------- |
usingpredisturbancemonthlystreamflowanduseditrecon-
|     |     |     |     |     |     |     |     | ulatedwithparameter |     |     | setscalibratedforperiodsbeforeand |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------- | --- | --- | --------------------------------- | --- | --- | --- |
struct the streamflow following wildfire. Change detection after land cover changes. This third approach allows
was assessed by calculating the residual difference between assessment of integrated catchment behavior rather than
observedandsimulatedstreamflowduringthepostfireperiod single parameters [Seibert and McDonnell, 2010]. In both
anddidnotincludestatisticalmethodsoranalysesofmodel
|              |     |         |     |            |      |               |     | studies,    | Monte | Carlo     | methods were | used         | to generate | large     |
| ------------ | --- | ------- | --- | ---------- | ---- | ------------- | --- | ----------- | ----- | --------- | ------------ | ------------ | ----------- | --------- |
| uncertainty. | (3) | Bowling | et  | al. [2000] | used | a distributed |     |             |       |           |              |              |             |           |
|              |     |         |     |            |      |               |     | populations | of    | parameter | sets         | and estimate |             | parameter |
mechanisticmodeltoevaluatetheeffectsofforestharvesting uncertainty. The nonparametric Wilcoxon rank‐sum test
and forest roads on peak flow events. The model was cali- was used to test for changes.
| bratedusing | preharvestclimate, |     |     | streamflow,and |     | land | cover |     |     |     |     |     |     |     |
| ----------- | ------------------ | --- | --- | -------------- | --- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- |
conditionsandusedtoreconstructstormflowresponseduring
|     |     |     |     |     |     |     |     | 3. Conceptual |     | Framework |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --------- | --- | --- | --- | --- |
postharvestperiods.Hydrologicchangeswereassessedasthe
|            |         |       |     |             |       |     |          | [15] Inthissectionwepresentageneralconceptualframe- |              |     |         |              |     |              |
| ---------- | ------- | ----- | --- | ----------- | ----- | --- | -------- | --------------------------------------------------- | ------------ | --- | ------- | ------------ | --- | ------------ |
| difference | between | model |     | simulations | based | on  | a single |                                                     |              |     |         |              |     |              |
|            |         |       |     |             |       |     |          | work of                                             | our proposed |     | method. | Our approach |     | differs from |
optimizedparametersetandobservedrunoffforeachstorm
andtestedusingtheMann‐Kendallnonparametrictest.Model
|     |     |     |     |     |     |     |     | previous | methods | in that | we combinehydrologicmodeling, |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------- | ------- | ----------------------------- | --- | --- | --- |
uncertaintywasnotdemonstratedinthisstudy.(4)Schreider uncertaintyanalysis,andregressionchangedetectiontoiso-
et al. [2002] used a lumped rainfall‐runoff model to detect latetheeffectsofforestharvestingfrominputerrors,model
the streamflow response to farm‐dam development in nine identification, and the large natural variability attributed to
|     |     |     |     |     |     |     |     | 3of 20 |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
daily streamflow. We use a hydrologic model in the virtual information other than differences in central tendency (e.g.,
referenceapproachtoreconstructstreamflow. Wilcoxon test), distribution, or changes in variance (e.g.,
Kolmogorov‐Smirnov)[HelselandHirsch,1992].Thefinal
3.1. Model Selection and Generation of Realizations stepinourapproachistouseregressionmethodstoevaluate
|          |           |          |           |     |          |        | the significance |     | of hydrologic |     | change | relative | to  | variations |
| -------- | --------- | -------- | --------- | --- | -------- | ------ | ---------------- | --- | ------------- | --- | ------ | -------- | --- | ---------- |
| [16] The | selection | of model | structure | is  | dictated | by the |                  |     |               |     |        |          |     |            |
ofmeasuredrainfallandrunofftimeseriesanduncertaintyin
| specific | research | objectives. | For | example, | if the goal | is to |     |     |     |     |     |     |     |     |
| -------- | -------- | ----------- | --- | -------- | ----------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
modeledstreamflow.Toachievethisweextendequation(1)
generatehypothesesofhowstreamflowgenerationprocesses
|                  |               |              |           |                 |             |        | to allow         | for temporally |        | autocorrelated |                | residuals |            | from our |
| ---------------- | ------------- | ------------ | --------- | --------------- | ----------- | ------ | ---------------- | -------------- | ------ | -------------- | -------------- | --------- | ---------- | -------- |
| change following |               | disturbance, | a more    | complex,        | mechanistic |        |                  |                |        |                |                |           |            |          |
|                  |               |              |           |                 |             |        | daily streamflow |                | models | and            | use behavioral |           | model      | simula-  |
| model is         | appropriate.  | If the       | objective | is to detect    | volumetric  |        |                  |                |        |                |                |           |            |          |
|                  |               |              |           |                 |             |        | tions as         | explanatory    |        | variables      | in             | our       | regression | models   |
| changes          | in streamflow | at the       | outlet    | of a catchment, | a           | simple |                  |                |        |                |                |           |            |          |
(Figure1)toascertainthesignificanceofhydrologicchange.
rainfall‐runoffmodelismoreappropriate.Thecriticalpointis
toselectamodelthatcapturesthetemporalvariationandsta-
| bilityoftherainfall‐runoffrelationshipinaspecificcatchment. |     |     |     |     |     |     | 4. Methods |     |     |     |     |     |     |     |
| ----------------------------------------------------------- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- |
[17] Iterativemethodscanbeusedtofindanoptimalset(s)
|          |            |     |             |          |        |         | 4.1. Study | Area | and | Hydrometric |     | Data |     |     |
| -------- | ---------- | --- | ----------- | -------- | ------ | ------- | ---------- | ---- | --- | ----------- | --- | ---- | --- | --- |
| of model | parameters | and | sensitivity | analysis | can be | used to |            |      |     |             |     |      |     |     |
evaluatetheinfluenceofindividualparametersonmodelper- [21] Fenton and DeMersseman Creeks are headwater
formance.However,uncertaintiesthatarisefrommodeliden- catchments of the Hinkle Creek Paired Watershed Study
tification, structure, boundary conditions, and measurement locatedonthefoothillsofthewestslopeofthesouthernOregon
CascadesMountains,USA(Figure2).FentonCreek(referred
errormakethesearchforaoptimalparametersetunrealisticor
|             |         |            |         |            |     |         | to as treated | catchment) |     | is a | 0.23km2 | catchment |     | witheleva- |
| ----------- | ------- | ---------- | ------- | ---------- | --- | ------- | ------------- | ---------- | --- | ---- | ------- | --------- | --- | ---------- |
| impractical | in most | hydrologic | systems | [McMichael |     | et al., |               |            |     |      |         |           |     |            |
2006]. Iterative methods, such as Monte Carlo, can be used tionsthatrangefrom615to815mandslopesthatrangefrom
km2
torandomlysampleacrossparameterrangestogeneratealarge 12% to 30%. DeMersseman Creek (control) is a 1.56
numberofmodelrealizationsthatareusedtoexploreparam- catchmentwithelevationsthatrangethatfrom650to1,260m
etersensitivityandgeneratepopulationsofacceptablemodels. and slopes that range from 14% to 54%. Hinkle Creek is
|                |     |               |        |     |     |     | located   | in the | rain‐snow       | transitional |        | zone | with      | a climate |
| -------------- | --- | ------------- | ------ | --- | --- | --- | --------- | ------ | --------------- | ------------ | ------ | ---- | --------- | --------- |
|                |     |               |        |     |     |     | dominated | by     | frontal         | Pacific      | storms | from | November  | to        |
| 3.2. Selection |     | of Acceptable | Models |     |     |     |           |        |                 |              |        |      |           |           |
|                |     |               |        |     |     |     | May and   | dry,   | warm conditions |              | during | the  | remainder | of the    |
[18] Performanceofmodelrealizationsisevaluatedonthe
|     |     |     |     |     |     |     | year. Mean | annual | precipitation |     | at  | 839 m | is approximately |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------ | ------------- | --- | --- | ----- | ---------------- | --- |
basisofalikelihood‐basedmeasureoftheagreementbetween
1,800mm,withameanannualtemperatureof8.5°C.Fenton
observed and simulated streamflow. Models that produce CreekisentirelyforestedwhileDeMerssemanCreekismostly
acceptable simulations based on the defined likelihood forested,withapproximately3%ofcatchmentareainroads.In
measure are retained as behavioral models. Acceptance of old,harvest‐
|     |     |     |     |     |     |     | bothcatchments, |     | slopes | areforestedby60 |     |     | year |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | ------ | --------------- | --- | --- | ---- | --- |
modelrealizationsbasedonalikelihoodcriteriaassumesthat
|            |           |            |     |            |          |        | regenerated | stands     | of  | Douglas | fir   | (Pseudotsuga |          | menziesii). |
| ---------- | --------- | ---------- | --- | ---------- | -------- | ------ | ----------- | ---------- | --- | ------- | ----- | ------------ | -------- | ----------- |
| population | of models | represents |     | the likely | behavior | of the |             |            |     |         |       |              |          |             |
|            |           |            |     |            |          |        | Riparian    | vegetation | in  | higher  | order | stream       | networks | is com-     |
catchment under scrutiny. By focusing our analysis on a posed mainly of overstory species such as red alder (Alnus
population of behavioral models rather than a single opti- rubra)andunderstoryspeciessuchashuckleberry(Vaccinium
| mized parameter |     | set, we | acknowledge | the | coexistence | of  |              |     |       |      |              |     |          |       |
| --------------- | --- | ------- | ----------- | --- | ----------- | --- | ------------ | --- | ----- | ---- | ------------ | --- | -------- | ----- |
|                 |     |         |             |     |             |     | parvifolium) | and | sword | fern | (Polystichum |     | munitum) | while |
alternativemodelsthatperformequallywellwhencompared low‐orderheadwatercatchmentsaredominatedbyDouglasfir.
toobservedcalibrationdata.
|     |     |     |     |     |     |     | [22] Contemporary |     |     | forest | harvesting | methods, |     | defined by |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | ------ | ---------- | -------- | --- | ---------- |
theOregonForestPracticeRules,wereusedtoclear‐cuthar-
3.3. Determination of Uncertainty Bounds vesttreesinthetreatedcatchment,whilethecontrolcatchment
mid‐July
[19] Simulation uncertainty bounds can be placed around remained untouched. Harvesting started in 2005
observedstreamflowtoestimatehowwellthepopulationof andcontinuedthroughJanuary2006andremovedtreesfrom
behavioralmodelsrepresentthesystemsunderconsideration. 65%(0.15km2)ofthewatershedareainFentonCreek.
|           |             |     |      |           |            |     | [23] Streamflow |      | was     | recorded | at   | 10 min | intervals  | from    |
| --------- | ----------- | --- | ---- | --------- | ---------- | --- | --------------- | ---- | ------- | -------- | ---- | ------ | ---------- | ------- |
| Simulated | streamflows | for | each | time step | are ranked | in  |                 |      |         |          |      |        |            |         |
|           |             |     |      |           |            |     | November        | 2003 | through | January  | 2008 | at     | the outlet | of each |
ascendingordertogiveacumulativedistributionofstream-
flowforeachtimestep.Quantilesarethencalculatedbasedon catchment using modified Parshall flumes equipped with
thecumulativedistributionstorepresentmodeluncertaintyat automated Druck 1830 pressure transducers and Campbell
eachtimestep.Forexample,simulatedstreamflowfromthe ScientificCR10xdataloggers.Climatedataweremeasuredat
upper 97.5th and lower 2.5th percentiles per day would be amicrometeorologicalstationlocatedbetweentheNorthFork
|     |     |     |     |     |     |     | andSouthForkexperimental |     |     |     | basins(Figure2).Airtemper- |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | -------------------------- | --- | --- | --- |
usedtocalculate95%uncertaintyboundsforadailystream-
ature,relativehumidity,precipitation,windspeed,andpho-
| flow model. | By  | plotting observed |     | daily streamflow |     | and the |     |     |     |     |     |     |     |     |
| ----------- | --- | ----------------- | --- | ---------------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
upper and lower simulations for each time step, we create tosyntheticactiveradiationwererecordedat10minintervals
fromDecember2003throughJanuary2008.Long‐termcli-
| uncertainty | bounds | that show | when | the hydrologic |     | model |     |     |     |     |     |     |     |     |
| ----------- | ------ | --------- | ---- | -------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
over‐orundersimulatesrelativetoobservedstreamflow. matedatafromanearbymeteorologicalstation(IdleyldPark
|     |     |     |     |     |     |     | COOP ID | 354126) | were | used | to  | supplement | climatic | data |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------- | ---- | ---- | --- | ---------- | -------- | ---- |
priortomonitoringintheexperimentalcatchments.
| 3.4. Discernment |     | of Hydrologic |     | Changes |     |     |     |     |     |     |     |     |     |     |
| ---------------- | --- | ------------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[20] Unlikethepairedcatchmentapproachwhichrelieson
formal statistical approaches to detect change, hydrologic 4.2. Hydrologic Model Description
Rainfall‐runoff
modeling studies seldom include statistical tests to evaluate [24] models have been widely used to
detectcatchment‐scalechanges
the significance of hydrologic change. Where present, the inhydrology [e.g.,Brandt
focus hasbeen on nonparametricmethods that offer limited et al., 1988; Post et al., 1996]. We chose a model with
|     |     |     |     |     |     | 4 of | 20  |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
|     |     |     |     |     |     |     | estimation |           | method    | that             | rejects | the concept |            | that there     | is a  |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --------- | --------- | ---------------- | ------- | ----------- | ---------- | -------------- | ----- |
|     |     |     |     |     |     |     | globally   | optimal   |           | parameter        | set     | and that    | multiple   | parameter      |       |
|     |     |     |     |     |     |     | sets       | have      | an equal  | likelihood       | of      | providing   | acceptable |                | simu- |
|     |     |     |     |     |     |     | lations    | of        | thesystem | in question.GLUE |         |             | has        | beencriticized |       |
|     |     |     |     |     |     |     | for        | not being | formally  | Bayesian         |         | [Vrugt      | et al.,    | 2009],         | sub-  |
jective[Blasoneetal.,2008],andfailstoproduceuncertainty
boundsthatcapturetheprecisionofestimatedparametersand
differencesbetweensimulationsandobservations[Stedinger
|     |     |     |     |     |     |     | et al., | 2008]. | However, |     | recent | studies | have | demonstrated |     |
| --- | --- | --- | --- | --- | --- | --- | ------- | ------ | -------- | --- | ------ | ------- | ---- | ------------ | --- |
Figure 1. Regressionmodelconstructfordetectingeffects similar estimates of model and parameter uncertainty using
of forest harvesting and characterizing the range of model GLUEandformalBayesianuncertaintyapproaches[Vrugt
uncertaintyondailystreamflow.GLSregressionmodelswere et al., 2009; Jin et al., 2010]. GLUE allows the conditional
developedusingmedianand95thpercentilestreamflowsimu- assessment of model uncertainty based on prior knowledge
ofmodelacceptabilitytoidentifydistributionsofbehavioral
lationsidentifiedusingGLUEbasedon850,000MonteCarlo
simulations. Daily observed streamflow were used as the models. Behavioral models are subjectively selected on the
responsevariableandsimulatedstreamflowwereusedasthe basis of likelihood criteria. We chose GLUE because of
explanatoryvariableinthreeseparateGLSregressionmodels. itsflexibilityindefiningthelikelihooddefinitionthatisused
|             |            |     |      |              |     |     | to                 | define | behavioral | models    |     | that allows    | for | having | no   |
| ----------- | ---------- | --- | ---- | ------------ | --- | --- | ------------------ | ------ | ---------- | --------- | --- | -------------- | --- | ------ | ---- |
|             |            |     |      |              |     |     | assumptions        |        | about      | the error | of  | our hydrologic |     | model  | [Jin |
| (1) readily | available, | low | data | requirements |     | and | whose etal.,2010]. |        |            |           |     |                |     |        |      |
(2)structurelentitselftoefficientlyaddressmodelsensitivity [28] Behavioral models are used to construct probability
anduncertaintyanalysis. distributions of model parameters and uncertainty bounds
[25] WeusedtheHBV‐ECmodel[Hamiltonetal.,2000],a [Beven and Binley, 1992]. GLUE rescales the likelihood
|          |         |        |          |     |       |             | weights | from | behavioral |     | models | to yield | cumulative |     | dis- |
| -------- | ------- | ------ | -------- | --- | ----- | ----------- | ------- | ---- | ---------- | --- | ------ | -------- | ---------- | --- | ---- |
| modified | version | of the | original | HBV | model | [Bergström, |         |      |            |     |        |          |            |     |      |
1995], to simulate daily streamflow during a preharvest tributions of streamflow simulations at the respective time
period and to reconstruct streamflows following a period of step [Freer et al., 1996]. Uncertainty bounds are calculated
forestharvesting.HBV‐ECisapartiallydistributedconcep- usingthespecifiedstreamflowpercentiles.AlthoughGLUE
tualmodelthatsimulatesstreamflowusingdailytimeseries providesestimatesforuncertaintyduetoparametersampling,
|                   |     |                  |     |     | long‐term |         | it does | not | provide | insight | on  | uncertainty |     | due to | model |
| ----------------- | --- | ---------------- | --- | --- | --------- | ------- | ------- | --- | ------- | ------- | --- | ----------- | --- | ------ | ----- |
| of precipitation, |     | air temperature, |     | and |           | monthly |         |     |         |         |     |             |     |        |       |
potentialevaporation[Bergström,1995].Basinsaredivided structure or errors in input variables. Therefore the GLUE
intosubcatchmentsbasedonelevationandlandusezonesto methodologyisboundtounderestimatetotaluncertainty.
representlateralclimaticandvegetationgradientsacrossthe [29] TheMonteCarloanalysistoolbox(MCAT)[Wagener
catchment. The HBV model consists of three components etal.,2004]wasusedtoimplementavariationofRSA[Freer
(Table 1): a snow routine for snow accumulation and melt et al., 1996] and GLUE to assess the impacts of parameter
basedonthedegree‐daymethod;asoilroutinethatcontrols
|     |     |     |     |     |     |     | sensitivity |     | and uncertainty |     | on daily | streamflow |     | simulations |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --------------- | --- | -------- | ---------- | --- | ----------- | --- |
usingtheHBV‐ECmodel.Initialmodelswereidentifiedby
theproportionofrainwaterandsnowmeltthatgeneratesexcess
water after considering soil moisture and evaporation generating850,000MonteCarlosimulationsforeachcatch-
requirements;andarunofftransferroutinethatconsistsofan ment conditioned on uniform parameter distributions for
upper,nonlinearreservoirthatrepresentsfastdischargeanda 15 parameters (Table 1). With little prior information about
thelikelydistributionsofeachparameter,wechoosetosam-
lowerlinearreservoirthatrepresentsslowdischargeorbase-
flow.DetaileddescriptionsoftheHBVmodelcanbefound, ple from independent uniform samples across parameter
forexample,inworkbyBergström[1995]andSeibert[1997]. ranges[Beven,2002].Uncertaintyboundswerebasedonthe
4.2.1. Model Identification, Calibration, 95th percentiles (2.5th and 97.5th) streamflow simulations
and Uncertainty Analysis Using the Generalized and conditioned on the posterior distributions for sensitive
Likelihood Uncertainty Estimation Method parametersidentifiedfromRSAandGLUE.
[26] Experimental catchments were delineated using the [30] The Nash and Sutcliffe [1970] likelihood measure,
EnSimHydrologicmodelingplatform[CanadianHydraulics R , was used to identify our populations of behavioral
eff
Centre, 2006] using the Hinkle Creek, OR USGS 10‐m models. The specified level of rejection criteria is arbitrary.
digital elevation model. Catchments were divided into five However, it is important to select a threshold to identify a
40melevationzones.Arecordofclimatedatafor1,618days population of behavioral models that captures the range of
spin‐up
was distributed into three periods; a model period natural variability and model uncertainty. We used three
(123 days), model calibration period (533 days), and post- different R thresholds (0.3, 0.4, and 0.6) to evaluate the
eff
harvestperiod(962days).Observedtimeseriesdataofdaily impactofbehavioralmodeldefinitiononourabilitytodetect
streamflowwereusedformodelcalibrationandevaluation. changeinthetreatedcatchmentonly.However,wefocusour
[27] Regionalsensitivityanalysis(RSA)[Hornbergerand discussion of the effects of forest harvesting on behavioral
Spear, 1981] and the generalized likelihood uncertainty modelsdefinedbyR eff >0.4.R eff iscalculatedby
| estimation | (GLUE) | [Beven | and | Binley, | 1992] | were used | to  |     |     |     |          |     |         |     |     |
| ---------- | ------ | ------ | --- | ------- | ----- | --------- | --- | --- | --- | --- | -------- | --- | ------- | --- | --- |
|            |        |        |     |         |       |           |     |     |     |     | P(cid:2) |     | (cid:3) |     |     |
characterize parameter sensitivity and model uncertainty. Q (cid:2)Q 2
obsj simj(cid:3)
GLUEhasbeenreviewedbyBeven[2002]andiswidelyused R eff ¼1(cid:2)P(cid:2) ð2Þ
|     |     |     |     |     |     |     |     |     |     |     | Q   | (cid:2)Q | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- |
inthehydrologicmodelingliterature[e.g.,Freeretal.,1996; obsj obs
| McMichael     | et al.,     | 2006] | due to | its ease    | of implementation, |     |        |     |                              |     |     |     |     |              |     |
| ------------- | ----------- | ----- | ------ | ----------- | ------------------ | --- | ------ | --- | ---------------------------- | --- | --- | --- | --- | ------------ | --- |
|               |             |       |        |             |                    |     | whereQ |     | isobservedstreamflowondayj,Q |     |     |     |     | obsisthemean |     |
| computational | efficiency, |       | and    | flexibility | of likelihood      |     | mea-   | obs |                              |     |     |     |     |              |     |
sure[Blasoneetal.,2008].GLUEisaBayesian‐likeparameter observed streamflow, j and Q is the simulated streamflow
sim
j
|     |     |     |     |     |     |     | 5of 20 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Figure 2. Location of the Hinkle Creek Paired Watershed Study (latitude 43°25′25″, longitude
123°02′17″). Fenton Creek is the treated catchment; DeMersseman Creek is the control catchment.
ondayjfromthehydrologicmodel.R rangesfromminus catchment studies fit regression models for preharvest data
eff
infinity to 1, with higher values indicating better agreement between control and treated catchments, we instead devel-
between observed and simulated streamflow [Legates and oped preharvest regression models between daily observed
GLUE‐
| McCabe,1999]. |     |     | streamflow | and simulated | streamflow | from | the |     |
| ------------- | --- | --- | ---------- | ------------- | ---------- | ---- | --- | --- |
generateduncertaintypercentiles.Tofitthesestatisticalmodels
|                |             |                      | we used   | GLS, because | in situations | where       | autocorrelated |        |
| -------------- | ----------- | -------------------- | --------- | ------------ | ------------- | ----------- | -------------- | ------ |
| 4.3. Detecting | the Effects | of Forest Harvesting |           |              |               |             |                |        |
|                |             |                      | residuals | occur, GLS   | regression is | appropriate | as it          | allows |
on Daily Streamflow
|     |     |     | the independence | assumption | required | of equation | (1) | to be |
| --- | --- | --- | ---------------- | ---------- | -------- | ----------- | --- | ----- |
[31] Ourmethodofchangedetectionreliesheavilyonthe
|     |     |     | relaxed | and incorporates | this correlation | structure |     | into the |
| --- | --- | --- | ------- | ---------------- | ---------------- | --------- | --- | -------- |
approachutilizedinpairedcatchmentstudies.Whereaspaired
|     |     |     | estimation | of linear model | parameters | [Myers, | 1990]. | GLS |
| --- | --- | --- | ---------- | --------------- | ---------- | ------- | ------ | --- |
6 of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Table 1. Initial andPosterior ModelParameters From850,000 Monte CarloSimulations UsingHBV‐ECfor Daily Streamflowa
PosteriorRange
|           |     |             |     |     |     |      |     |     | InitialRange |     | Treated |     | Control |
| --------- | --- | ----------- | --- | --- | --- | ---- | --- | --- | ------------ | --- | ------- | --- | ------- |
| Parameter |     | Explanation |     |     |     | Unit |     | Min |              | Max | Min Max | Min | Max     |
Routingroutine
| KF   | Fastreservoircomponent   |     |     |     |     | –   |     |     | 0   | 1   | 0.54 0.88 | 0.28 | 0.82 |
| ---- | ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---- | ---- |
| KS   | Slowreservoircomponent   |     |     |     |     | –   |     |     | 0   | 1   | 0.12 0.83 | 0.05 | 0.98 |
| FRAC | Fractionofrunoffdirected |     |     |     |     | –   |     | 0.1 |     | 1   | 0.12 0.9  | 0.19 | 0.9  |
tofastreservoir
| a   |                       |     |     |     |     | –   |     |     |     |     |           |     |          |
| --- | --------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | -------- |
|     | Fastreservoirexponent |     |     |     |     |     |     |     | 0   | 1   | 0.42 0.99 |     | 0.2 0.96 |
Soilroutine
| FC  | Soilfieldcapacity               |     |     |     |     | mm  |     | 100 |     | 400 | 120 360 |     | 150 380 |
| --- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | ------- |
| b   | Controlsrelationshipbetweensoil |     |     |     |     | –   |     |     | 0   | 2   | – –     |     | – –     |
infiltrationandsoilwaterrelease
| LP  | Soilmoisturecontentthreshold |     |     |     |     | –   |     |     | 0   | 1   | – – |     | – – |
| --- | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
whereevaporationbecomeslimited
Snowroutine
°Cmm−1d−1
| DC  | Snowmeltfactorforsummersolstice |     |     |     |     |     |     |     | 0   | 4   | 0.16 3.8 |     | 0.9 3.1 |
| --- | ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | ------- |
°Cmm−1d−1
| CRFR | Controlsrateatwhichliquid |     |     |     |     |     |     |     | 0   | 4   | 0.1 4 |     | 0.4 3.7 |
| ---- | ------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | ------- |
refreezesintosnowpack
Climate
| RFCF | Rainfallcorrectionfactor |     |     |     |     | –   |     |     | 1   | 2   | – – |     | – – |
| ---- | ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
–
| SFCF   | Snowfallcorrectionfactor          |     |     |     |     |     |     |       | 1   | 1.5  | 1.2 1.5 |     | 1 1.5 |
| ------ | --------------------------------- | --- | --- | --- | --- | --- | --- | ----- | --- | ---- | ------- | --- | ----- |
|        |                                   |     |     |     |     | –   |     |       |     |      | – –     |     | – –   |
| PGRADL | Fractionalincreaseinprecipitation |     |     |     |     |     |     | 0.001 |     | 0.01 |         |     |       |
withelevation
| TLAPSE | Temperaturelapserate         |     |     |     |     | °Cm−1 |     | 0.006 |     | 0.01 | – –       |       | – – |
| ------ | ---------------------------- | --- | --- | --- | --- | ----- | --- | ----- | --- | ---- | --------- | ----- | --- |
| TT     | Thresholdairtemperature      |     |     |     |     | °C    |     | −1.5  |     | 2.5  | –1.2 0.36 | –0.76 | 2.4 |
|        |                              |     |     |     |     | –     |     |       |     |      | – –       |       | – – |
| ETF    | Temperatureanomalycorrection |     |     |     |     |       |     |       | 0   | 1    |           |       |     |
ofpotentialevapotranspiration
aPosteriorparameterrangespresentedforsensitiveparametersarebasedonmodifiedRSA[Freeretal.,1996].
also allows us to use Akaike information criteria (AIC) in the traditional paired catchment approach. The median
[Padmanabhan and Rao, 1982] to determine the order of model was used to reconstruct streamflow during the
autoregressive (AR) models used to address the correlation postharvest period (18 July 2005 to 17 January 2008),
structureinmodelvariance[Salas,1993]. without harvesting effects. The lower and upper models
[32] The results from Monte Carlo simulations can be were used to explore how a hydrologic model that con-
under‐
processed in the regression framework in different ways. sistently or overestimates streamflow affects our
A first approach (approach a) is based on fitting an indi- abilitytodetectchangeusingregression.Thesethreemodel
vidual regression model to simulations for each behavioral outputswerethenusedaspredictorstoestimatepostharvest
model and aggregate the responses of all models to eval- streamflow without harvesting effects using regression
uate change. A second approach (approach b) aggregates parameters estimated from the preharvest GLS regression
simulations from all behavioral models into median and models (Figure 1). The residuals from these statistical
percentile streamflows that are then used in regression models were then used to discern treatment effects as
| analyses | to evaluate | change. | These | approaches |     | differ | in described |     | below. |     |     |     |     |
| -------- | ----------- | ------- | ----- | ---------- | --- | ------ | ------------ | --- | ------ | --- | --- | --- | --- |
that approach a gets more at the variations attributed to [34] To evaluate the statistical evidence of treatment
the sampling distributions of the different regression effects, we relied on the method described and applied by
models, whereas approach b gets at the uncertainty of Watson et al. [2001] and Gomi et al. [2006] for paired
hydrologic model output and the influence of hydrologic catchment studies. This method begins by filtering model
model uncertainty on our ability to detect change. The residuals using the AR time series model that leaves the
impact of regression model variation on change detection estimatedposttreatmentinnovations,(cid:4)^ j:
| have been | discussed | elsewhere | [Loftis | et  | al., 2001]; | here |     |     |     |     |     |     |     |
| --------- | --------- | --------- | ------- | --- | ----------- | ---- | --- | --- | --- | --- | --- | --- | --- |
we use approach b to focus on the impact of hydrol- (cid:4)^ ¼(cid:1)^(cid:2)(cid:5)^(cid:1)^ (cid:2)(cid:5)^(cid:1)^ (cid:2)...(cid:2)(cid:5)^(cid:1)^ ; ð3Þ
|            |             |        |     |         |     |            |     |     | j   | j 1 j(cid:2)1 | 2 j(cid:2)2 | k j(cid:2)k |     |
| ---------- | ----------- | ------ | --- | ------- | --- | ---------- | --- | --- | --- | ------------- | ----------- | ----------- | --- |
| ogic model | uncertainty | within | the | context | of  | regression |     |     |     |               |             |             |     |
change detection.
where(cid:5)^
[33] Preharvest regression models were developed using i istheestimatedautocorrelationcoefficientoferror
|                                                     |     |        |          |      |       |           | termatlagk.Fromequation(1),let(cid:1)                    |     |               |        | j=[(cid:1)                        | ,(cid:1) ,(cid:1) ,…,(cid:1) | ,…,(cid:1) ]′, |
| --------------------------------------------------- | --- | ------ | -------- | ---- | ----- | --------- | -------------------------------------------------------- | --- | ------------- | ------ | --------------------------------- | ---------------------------- | -------------- |
| daily streamflow                                    |     | from 1 | February | 2004 | to 17 | July 2005 |                                                          |     |               |        |                                   |                              |                |
|                                                     |     |        |          |      |       |           |                                                          |     |               |        |                                   | 1 2 3                        | j J            |
|                                                     |     |        |          |      |       |           | whereJisthetotalnumberoftimesteps.Thejthresidual,(cid:1) |     |               |        |                                   |                              | ,is            |
| (533days).Sinusoidaltrigonometrictermscanbeincluded |     |        |          |      |       |           |                                                          |     |               |        |                                   |                              | j              |
|                                                     |     |        |          |      |       |           | estimated                                                |     | as (cid:1)^ = | (y −^y | ), and(cid:1) is theresidualerror |                              | term           |
as covariates in time series regression to account for j j j j−k
|          |              |      |        |                |     |         | kdaysbeforedayj;(cid:5) |     |     | istheestimatedautocorrelationcoef- |     |     |     |
| -------- | ------------ | ---- | ------ | -------------- | --- | ------- | ----------------------- | --- | --- | ---------------------------------- | --- | --- | --- |
| temporal | dependencies | such | as lag | or seasonality |     | between |                         |     |     | i                                  |     |     |     |
responses but did not improve model performance and ficient of error term at lag k. Obtaining innovations is
were not included in our models. This is attributed to importantbecauseunderthenullhypothesisofnotreatment
climatic forcing in the rainfall‐runoff model and the use effects,innovationsareindependentandrandomlydistributed
|             |           |         |           |     |              |      | and(cid:4)^ | ∼N(0,s2),withthesames2 |     |     | asestimatedduringthe |     |     |
| ----------- | --------- | ------- | --------- | --- | ------------ | ---- | ----------- | ---------------------- | --- | --- | -------------------- | --- | --- |
| of a single | catchment | instead | of paired |     | observations | used |             | j                      |     |     |                      |     |     |
7of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
pretreatment phase of the experiment. The 95% prediction two‐part evaluation serves to test the assumption that, in
intervals,PI,attimejarecalculatedby the absence of disturbance, catchment behavior is similar
throughtime.
qffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffi
|     |     |                  |     | (cid:2) | (cid:3)  |     |     |            |     |     |     |     |     |     |
| --- | --- | ---------------- | --- | ------- | -------- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
|     |     | PI ¼0(cid:3)1:96 |     | Var     | (cid:4)^ |     | ð4Þ |            |     |     |     |     |     |     |
|     |     | j                |     |         | j        |     |     |            |     |     |     |     |     |     |
|     |     |                  |     |         |          |     |     | 5. Results |     |     |     |     |     |     |
whereVar((cid:4)^ [38] Observed streamflow and median simulated stream-
j)isthepredictionvarianceincorporatinguncer-
tainty associated with predicting future values, estimated flowsfromGLUEandprecipitationforthestudyperiodare
linear model, and autocovariance parameters. Comparing shown in Figure 3. Observed and simulated streamflow are
these posttreatment innovations to the prediction intervals consistently greater during the postharvest periods for the
|             |                  |        |              |          |             |        |      | treated and | control        | catchments. |        | The most precipitation |       | and      |
| ----------- | ---------------- | ------ | ------------ | -------- | ----------- | ------ | ---- | ----------- | -------------- | ----------- | ------ | ---------------------- | ----- | -------- |
| established | based            | on the | pretreatment |          | period      | allows | us   | to          |                |             |        |                        |       |          |
|             |                  |        |              |          |             |        |      | highest     | peak discharge |             | during | the 2 year             | study | occurred |
| ascertain   | if a significant |        | number       | of these | innovations |        | fall |             |                |             |        |                        |       |          |
duringthe2006wateryear(October1–September31),which
| above our | prediction |     | limits, | thus signaling |     | a significant |     |     |     |     |     |     |     |     |
| --------- | ---------- | --- | ------- | -------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
increaseinrunofffollowingforestharvestactivities. was the first year following harvesting in the harvest catch-
ment.ThetwolargestpeakflowmeasuredintheNorthFork
hadrecurrenceperiodsofapproximately8and3years(8and
4.4. Change Detection Evaluation 7 m3 s −1, respectively). Most of the storms had subannual
recurrenceperiods.
| [35] Control | catchments |     | are | used in | the paired | catchment |     |     |     |     |     |     |     |     |
| ------------ | ---------- | --- | --- | ------- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
designtoaccountforclimaticvariationbetweenexperimental
| catchments | overtime. | However, |     | the use | of controls |     | in mod- |            |                 |     |              |     |     |     |
| ---------- | --------- | -------- | --- | ------- | ----------- | --- | ------- | ---------- | --------------- | --- | ------------ | --- | --- | --- |
|            |           |          |     |         |             |     |         | 5.1. Model | Identification, |     | Calibration, |     |     |     |
elingstudiesareoftenoverlooked;thereforethemodelermust
|     |     |     |     |     |     |     |     | and Uncertainty |     | Analysis |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | -------- | --- | --- | --- | --- |
assumethatcatchmentbehaviorwouldbethesameovertime
Unaccounted‐for [39] Monte Carlo simulations were used to generate
| if there      | were no         | disturbances. |     |            |         |     | variation |         |           |        |     |                   |     |        |
| ------------- | --------------- | ------------- | --- | ---------- | ------- | --- | --------- | ------- | --------- | ------ | --- | ----------------- | --- | ------ |
|               |                 |               |     |            |         |     |           | 850,000 | candidate | models | for | model sensitivity | and | uncer- |
| from climatic | nonstationarity |               |     | or unknown | natural |     | shifts    | in      |           |        |     |                   |     |        |
taintyanalyses.Ofthe15modelparameterssampled,9showed
| hydrologic | behavior | can | obfuscate | or  | elevate | the effects | of  |     |     |     |     |     |     |     |
| ---------- | -------- | --- | --------- | --- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
sensitivity:KF,KS,FRAC,a,FC,DC,CRFR,SFCF,andTT
disturbance,resultingintherejectionofthenullhypothesis,
(Table1).ThetemperaturethresholdparameterTTandslow
| H ,wheninfactitistrue(typeIerror)oracceptingH |     |     |     |     |     |     | when |     |     |     |     |     |     |     |
| --------------------------------------------- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
| 0                                             |     |     |     |     |     |     | 0    |     |     |     |     |     |     |     |
itisfalse(typeIIerror). reservoir component KS showed the greatest sensitivity for
predictingstreamflowinourcatchments.
| [36] To | assess         | the | significance    | of  | climatic | variability |      |                  |     |          |     |           |       |         |
| ------- | -------------- | --- | --------------- | --- | -------- | ----------- | ---- | ---------------- | --- | -------- | --- | --------- | ----- | ------- |
|         |                |     |                 |     |          |             |      | [40] Uncertainty |     | analysis | was | estimated | using | GLUE by |
| between | the preharvest |     | and postharvest |     | periods, | total       | pre- |                  |     |          |     |           |       |         |
randomlysamplingparametervaluesconditionedonuniform
| cipitation | and mean | temperature |     | were | calculated |     | for each |     |     |     |     |     |     |     |
| ---------- | -------- | ----------- | --- | ---- | ---------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
parameterdistributionsfortheninesensitiveparameters.Of
| month within | each | experimental |     | phase. | Monthly | values | of  |     |     |     |     |     |     |     |
| ------------ | ---- | ------------ | --- | ------ | ------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
precipitation and temperature were temporally autocor- the850,000models,97,577and65,914wereretainedforthe
|     |     |     |     |     |     |     |     | treated and | control | catchments |     | based on a | rejection | criteria |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ------- | ---------- | --- | ---------- | --------- | -------- |
related,andwethereforereliedonGLStocomputettestson
|               |               |            |         |              |              |             |          | R > 0.4                                           | (Table | 2). 146,824 | and | 1,332 behavioral |     | models |
| ------------- | ------------- | ---------- | ------- | ------------ | ------------ | ----------- | -------- | ------------------------------------------------- | ------ | ----------- | --- | ---------------- | --- | ------ |
| total monthly | precipitation |            | and     | mean         | monthly      | temperature |          | eff                                               |        |             |     |                  |     |        |
|               |               |            |         |              |              |             |          | wereidentifiedforthetreatedcatchmentbasedonR      |        |             |     |                  |     | >0.3   |
| between       | these two     | periods.To |         | model        | the temporal |             | autocor- |                                                   |        |             |     |                  |     | eff    |
|               |               |            |         |              |              |             |          | and0.6,respectively(theimpactofdifferentlevelsofR |        |             |     |                  |     | on     |
| relation we   | considered    |            | a suite | of AR models |              | and chose   | AR       |                                                   |        |             |     |                  |     | eff    |
structuresbasedonAICvaluesoftheGLSmodelfits. detectingchangearediscussedinsection6.2.3).Uncertainty
Weusedatwo‐partevaluationtoexploremodelper- boundswerecalculatedusingthe2.5thand97.5thsimulated
[37]
|     |     |     |     |     |     |     |     | streamflowpercentiles.Observedstreamflowfell |     |     |     |     |     | withinthe |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------------------------------------- | --- | --- | --- | --- | --- | --------- |
formanceandaccountforunexplainedvariation.Specifically,
uncertaintybounds81%and73%ofdaysduringcalibration
weappliedourmethodtoacontrolcatchmenttodemonstrate
|          |        |             |     |              |     |             |     | period in | the treated | and | control | catchments, | respectively |     |
| -------- | ------ | ----------- | --- | ------------ | --- | ----------- | --- | --------- | ----------- | --- | ------- | ----------- | ------------ | --- |
| that our | method | was capable |     | of capturing |     | the absence | of  |           |             |     |         |             |              |     |
landusechangeinanundisturbedcatchment(hereinreferred (Figure 4). Observed streamflow that exceeded the 95th
|     |     |     |     |     |     |     |     | percentile | uncertainty | bounds |     | accounted for | approximately |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ----------- | ------ | --- | ------------- | ------------- | --- |
toasevaluation1)andtoaperiodpriortoharvestinginthe
4%(31mm)and5%(91mm)oftotalannualstreamflowin
| treated catchment |     | (evaluation |     | 2) to | demonstrate |     | that our |     |     |     |     |     |     |     |
| ----------------- | --- | ----------- | --- | ----- | ----------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
thetreatedandcontrolcatchments.
| method | was capable | of  | capturing | the | absence | of  | land use |                 |     |     |        |       |                 |     |
| ------ | ----------- | --- | --------- | --- | ------- | --- | -------- | --------------- | --- | --- | ------ | ----- | --------------- | --- |
|        |             |     |           |     |         |     |          | [41] Generally, |     | the | HBV‐EC | model | under‐simulated |     |
changeduringaperiodofnolandusechangeinthiscatchment.
Forevaluation1,weimposedahypotheticaltreatmentperiod (observed streamflow >97.5th bounds) streamflow in the
(Figure 3) similar to the period of harvesting in the treated treatedcatchmentduringMarchandMay,withthegreatest
errorsbyvolumeoccurringinMarch2005(9mm/∼1%).In
| catchment, | to partition |     | streamflow | records | into | two | testable |     |     |     |     |     |     |     |
| ---------- | ------------ | --- | ---------- | ------- | ---- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
thecontrol,under‐simulatederrorsoccurredduringMayand
populations.Sinceharvestingactivitieswerehypotheticalin
June,withthegreatesterrorsbyvolume(49mm/∼3%)inJune
| the control | catchment, |     | we expected | no  | difference |     | between |     |     |     |     |     |     |     |
| ----------- | ---------- | --- | ----------- | --- | ---------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
2004(Figure5).Errorsassociatedwithover‐simulationwere
preharvestandpostharvestperiods.Thedetectionofsignifi-
cant changes in the control would indicate errors in model consistentlyless,withthegreatesterrorbyvolumeoccurring
structure,statisticalerrors,and/orunaccounted‐forvariationin in May 2005 (6.7 mm/<1%) in the harvest catchment and
inMarch2005(16mm/1%)inthecontrol(Figure5).
climaticorhydrologicinputdata.Forevaluation2,asubsetof
| the preharvest | data | (450 | days; | 1 February | 2004 | to  | 25 April |     |     |     |     |     |     |     |
| -------------- | ---- | ---- | ----- | ---------- | ---- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
2005) for the treated catchment was used to develop new 5.2. Change Detection Results and Evaluation
| regression | models | based | on  | the lower, | median, | and | upper |         |           |     |        |             |             |     |
| ---------- | ------ | ----- | --- | ---------- | ------- | --- | ----- | ------- | --------- | --- | ------ | ----------- | ----------- | --- |
|            |        |       |     |            |         |     |       | [42] To | ascertain | the | impact | of climatic | variability | on  |
uncertainty streamflow time series. Change detection was changesindailystreamflow,weusedGLStocomputettests
| performed | on the | remaining | 80  | days from | the | original | pre- |     |     |     |     |     |     |     |
| --------- | ------ | --------- | --- | --------- | --- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- |
ontotalmonthlyprecipitationandmeanmonthlytemperature
| harvest data | set | (533 days) | to  | show | that our | method | was |     |     |     |     |     |     |     |
| ------------ | --- | ---------- | --- | ---- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
betweenthepreharvestandpostharvestperiods.GLSmodels
| capable | of capturing | the | absence | of land | use | change. | The |                   |     |                 |     |            |               |     |
| ------- | ------------ | --- | ------- | ------- | --- | ------- | --- | ----------------- | --- | --------------- | --- | ---------- | ------------- | --- |
|         |              |     |         |         |     |         |     | for precipitation |     | and temperature |     | exhibited, | respectively, |     |
|         |              |     |         |         |     |         |     | 8 of 20           |     |                 |     |            |               |     |

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Figure3. Dailyprecipitationandobservedandsimulatedstreamflowfor(a)treatedand(b)controlcatch-
mentsintheHinkleCreekexperimentalcatchments.Simulatedstreamflowsbasedonmediansimulations
fromGLUE.Actual(treated)andhypothetical(control)harvestingperiodsshaded.
fourth(AR4)andthirdorder(AR3)autoregressivevariance respectively. Results of the regression and autoregressive
structures. There was not statistical evidence to suggest modelingaresummarizedinTable2.
that either total monthly precipitation (p value = 0.2910) or 5.2.1. Detecting the Effects of Forest Harvesting
meanmonthlytemperature(pvalue=0.2376)differedbetween in the Treated Catchment
thepreharvestandpostharvestperiods. [44] Nine percent of the postharvest median model inno-
[43] Posterior parameter distributions derived from RSA vations exceeded the 95% prediction intervals, suggesting
andGLUEwereusedtoreconstructdailystreamflowinthe statisticallysignificantincreasesindailystreamflow(Table2
treated catchment and to simulate daily streamflow in the and Figure 6). Lower and upper models, based on the 2.5th
controlcatchment.Threeregressionmodelsweredeveloped and97.5thpercentiles,wereusedtocharacterizetherangeof
for each catchment using median simulations and the lower detectability under model uncertainty and similarly showed
andupperuncertaintypercentiles.AICwereusedtoidentify 9% of postharvest innovations exceededing the prediction
parsimonious autocorrelation structures for each model. All limits(Table2).
regression models exhibited a second‐order autoregressive [45] Estimated changes in streamflow following forest
(AR2)variancestructure;s ofregressionmodels(R >0.4) harvestingwerecalculatedastheresidualdifferencebetween
e eff
were 0.003 and 0.04 for treated and control catchments, observed and predicted streamflow. Deviations between
9of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Table 2. Relationship between Nash‐Sutcliffe [Nash‐Sutcliffe, peak flows, and the short observed streamflow and climate
1970] R Rejection Thresholds,PopulationofBehavioralMod- timeseriesusedformodelcalibration(∼1.5years)andsim-
eff
|                    |     |                     |           |       | ulation | (∼2.5 years). | Large | measurement |     | error | during low- |
| ------------------ | --- | ------------------- | --------- | ----- | ------- | ------------- | ----- | ----------- | --- | ----- | ----------- |
| els, StandardError | of  | GLSModels,andChange | Detection | Under |         |               |       |             |     |       |             |
Three Different Levels of Hydrologic Model Uncertainty for the flowconditionsareattributedtoflumedesignandinstallation;
TreatedandControlCatchmentsa flumesinHinkleCreekweredesignedtomeasurehydrology
|     |     |     |     |     | when a | larger | portion | of streamflow |     | volume | flows in the |
| --- | --- | --- | --- | --- | ------ | ------ | ------- | ------------- | --- | ------ | ------------ |
GLSModeld(%)
channel.Accuratestreamflowmeasurementsweremoredif-
| Thresholdb BehavioralModelsc |     |     |     |     |     |     |     |     |     |     |     |
| ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Lower Median Upper ficult during lowflow conditions when a larger proportion
Treated of streamflow volume is transported in the substrate below
0.30 146,824 8(0.004) 8(0.004) 8(0.004) thebaseoftheflumetherebybypassingpressuretransducers.
| 0.40 | 97,577 | 9(0.003)  | 9(0.003)  | 9(0.003)  |                   |     |              |            |             |                   |            |
| ---- | ------ | --------- | --------- | --------- | ----------------- | --- | ------------ | ---------- | ----------- | ----------------- | ---------- |
|      |        |           |           |           | Uncertainty       | is  | additionally | attributed |             | to the relatively | short      |
| 0.60 | 1,332  | 10(0.003) | 10(0.003) | 10(0.003) |                   |     |              |            |             |                   |            |
|      |        |           |           |           | model calibration |     | period.      | A short    | calibration |                   | period can |
Control
|                |             |                      |         |            | increase      | model      | uncertainty  | by not      | fully           | capturing  | the range  |
| -------------- | ----------- | -------------------- | ------- | ---------- | ------------- | ---------- | ------------ | ----------- | --------------- | ---------- | ---------- |
| 0.40           | 65,914      | 4(0.04)              | 4(0.04) | 4(0.04)    |               |            |              |             |                 |            |            |
|                |             |                      |         |            | of hydrologic |            | and climatic | variability |                 | that drive | model out- |
| aStatistically | significant | changes are detected | when    | >5% of the |               |            |              |             |                 |            |            |
|                |             |                      |         |            | come and      | exacerbate |              | parameter   | identification. |            | However,   |
postdisturbanceinnovationsexceedthe95%predictionintervals.
bR rejectioncriterionthreshold. thereisnoruleconcerningthelengthofthecalibrationperiod;
eff
cThenumberofbehavioralmodelsresultingfromspecifiedrejection the data should cover a range of significant events to find
criterionthreshold. stable model parameters [Bergström, 1991]. An exploration
dProportioncalculatedastheratioofpostharvestinnovations>95%
|     |     |     |     |     | of uncertainty |     | due to the | length | of our | calibration | period is |
| --- | --- | --- | --- | --- | -------------- | --- | ---------- | ------ | ------ | ----------- | --------- |
predictionintervalstototalpopulationofpostharvestinnovations.Standard
errorofGLSregressionmodel,s,isgiveninparentheses. beyondthescopeofthispaper.Wecontend,however,thata
e
longerpreharvestmodelcalibrationperiodwouldexertlittle
|     |     |     |     |     | influence | over | the results | of this | study. | The | influence of |
| --- | --- | --- | --- | --- | --------- | ---- | ----------- | ------- | ------ | --- | ------------ |
observed and predicted streamflow following harvesting different levels of hydrologic model uncertainty on change
varied by day,season, and year (Figure7). Maximum daily detectionisdiscussedinsection6.2.3.
streamflowincreasedbyasmuchas31mmforeachmodel. [49] By assessing the evidence that climate was similar
Averageseasonalincreasesbasedonallmodelsweregreatest betweenthepreharvestandpostharvestperiods,weareableto
during winter (485mm), followedby spring (146mm), fall attribute changes in streamflow response in the treated
(114mm),andthensummer(100mm)(Table3). catchment to harvesting or other sources of unexplained
5.2.2. Evaluation of the Change Detection Models variationratherthantoclimaticvariationsduringtheperiodof
two‐part
[46] A evaluation was used to assess change thisstudy.However,climatedataweremeasuredatasingle
detectionmodelperformance.Theobjectivewastoassessif station at an elevation of 839 m and used to simulate
ourmethodwascapableofcapturingtheabsenceoflanduse streamflowinbothcatchmentthathaveconsiderablydifferent
changes.Evaluation1consistedofapplyingourmethodtoa hypsometry and watershed area. Elevation in the treated
control catchment, where no harvesting took place; evalua- catchment ranges from 615 m at the outlet to 815 m at the
tion2wasappliedduringaperiodpriortoharvestinginthe drainage divide, with 100% of the total catchment area
(0.23km2)belowtheclimate
treatedcatchment.Followingthehypotheticalharvestperiod station. Incontrast,elevations
in the control catchment, approximately 4% of innovations andareainthecontrolcatchmentrangefrom658to1,260m,
fromevaluation1exceeded95%predictionintervalsforthe with85%ofthe1.56km2catchmentareaabovetheclimate
median,lower,anduppermodels,respectively(Figure8and station.TheparameterPGRADLisusedtoadjustprecipita-
Table 2). Evaluation 2 consisted of applying our method to tion forelevationdifferencebutshowedlittle sensitivity for
a period prior to harvesting in the treated catchment; 3% of either catchment. Additional heterogeneity is introduced in
the innovations exceeded the prediction limits for each the distribution of elevation bands, precipitation, and catch-
model (Figure 9). In both cases, innovations were not sig- mentattributes.Forexample,aspectinthetreatedcatchment
nificantlydifferentfromzero.Therefore,wehavenoreason is predominantly north facing, whereas it is predominantly
to reject the null hypothesis that preharvest and the hypo- southwestfacinginthecontrol.
thetical postharvest innovations differ in the control catch- 6.1.2. Model Structure and Identification
HBV‐EC
mentorduringtheevaluationperiodpriortoharvestinginthe [50] We used the model due to its relatively
treatedcatchment. simple structure and low data requirements. Though the
|     |     |     |     |     | structure | of this    | model      | has at | best a   | moderate | capacity to |
| --- | --- | --- | --- | --- | --------- | ---------- | ---------- | ------ | -------- | -------- | ----------- |
|     |     |     |     |     | simulate  | hydrologic | processes, |        | we found | the      | model to be |
6. Discussion
appropriateforconductinguncertaintyanalysesanddetecting
| 6.1. Sources | of Variation |     |     |     |     |     |     |     |     |     |     |
| ------------ | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
changesatthecatchmentscale.However,modelstructureand
[47] In general, the HBV‐EC model was better suited for identification arenot withouterror. Forexample, the HBV‐
simulating streamflow in the treated catchment than the ECmodelsystematically undersimulatedstreamflowduring
control. In the treated catchment, observed streamflow fell springandsummerperiodswhenhydrologyisdominatedby
withintheuncertaintyboundsapproximately81%ofthetime lowflowhydrologyandduringwinterwhenlargepeakflows
aredominatedbyrain‐on‐snowhydrology[JonesandPost,
duringcalibrationcomparedto73%inthecontrolcatchment.
Deviations between simulated and observed streamflows in 2004].LowflowhydrologyinthewesternCascadesaresus-
eachcatchmentwereattributedtoinputerrors, modelstruc- tained by baseflow that may be desynchronized from ante-
ture,andidentification. cedentsoilmoistureconditions[MooreandWondzell,2005].
6.1.1. Model Inputs and Observed Data [51] Alternatively, the snow routine in the HBV model is
[48] Input error is likely attributed to errors in measured more appropriate for high mountain regimes where snow
streamflow, particularly during summer lowflows and large accumulates during winter and melts during spring and
|     |     |     |     | 10of | 20  |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Figure 4. The 95th percentile uncertainty bounds (GLUE) for simulated streamflows and observed
streamflowduringmodelcalibration periodfor(a)treatedand(b)controlcatchments. GLUEanalysis
basedon850,000simulations.Theobservedstreamflowfellwithinuncertaintybounds81and73%of
daysduringthecalibrationperiodforthetreatedandcontrolcatchmentsandaccountedforrespectively
4%(31mm)and5%(91mm)oftotalannualstreamflowduringthecalibrationperiod.
summer. It is not well suited to modeling rain‐on‐snow insensitivitiesofmodelparameters,therebyavoidingtheneed
events, especially at a daily time step. Snowfall was not to sample from multivariate sets of correlated distributions
implicitlymeasuredinthisstudy.Rather,themodelclassifies [Freer et al., 1996]. Although not assessed in this study,
all precipitation as either rain or snow based on threshold additional field measurements such as isotopic hydrograph
valueTTandusesafixedtemperaturelapserate(TLAPSE) separation [Sklash and Farvolden, 1979] could be used to
thatincorrectlypredictssnowfallratherthanrainandmeltat furtherdescribeandidentifyparameterdistributionstomore
higher elevations when storms are associated with weather appropriatelymodelcatchmentprocesses,therebyincreasing
inversions [Moore, 1993]. This effect of temperature mis- modelperformance.
classification on simulated streamflow can be seen in [53] TT and KS were identified as critical parameters for
Figures4and5,whereunder‐andoversimulationpredomi- simulatingdailystreamflowinourcatchments.Seibert[1997]
nantlyoccurduringspring. reported similar sensitivity for TT in two Swedish catch-
[52] The aggregation of processes and interactions of ments, and Hamilton et al. [2000] for KS for a Canadian
parametersintheHBVmodelstructuremakesit difficultto catchment. The cumulative distributions of TT (not shown)
rely on field observations to adequately inform modeliden- for the control catchment showed higher spread than the
tificationandcalibration.Therefore,wereliedonsensitivity treated catchment, indicating higher model sensitivity
analysis to define parameter space and conditioned Monte [Wagener and Kollat, 2007]. Differences in parameter
Carlosamplingonuniformdistributions.Wechoseuniform distributions and sensitivity of TT values in this study are
distributionsduetothelackofinformationregardinginternal explained by elevational differences between catchments.
behavior [Wagener and Kollat, 2007] and process observa- OptimizedparametervaluesforTTrangedfrom−1.2to0.36
tions of the examined catchments as well as the ease of forthetreatedand−0.76to2.4forthecontrolandaresimilar
implementing such a distribution. The use of uniform sam- to ranges reported in other studies. For example, the lower
pling ensures that each set of chosen parameter values is and upper tails of our TT distributions are larger than those
evaluated as a set, implicitly reflecting interactions and reportedbyHamiltonetal.[2000](−0.20to0.80)butsmaller
11of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Figure 5. Monthly simulation errors for (a) treated and (b) control catchments during calibration
period. Error defined by streamflow observations not contained within the 95th percentile uncertainty
bounds. Errors are calculated as the difference between observed streamflow and nearest uncertainty
bound totaled by month. Undersimulation occurs when observed streamflow is above upper 97.5th
percentilebound;oversimulationoccurswhenobservedstreamflowisbelowlower2.5thpercentilebound.
thanthosereportedbySeibert[1997](−2.5to2.5)andSeibert method was not explored, but we would expect minimal
andMcDonnell[2010](−1.5to2.5).HundechaandBárdossy changes in the width of uncertainty bounds and the overall
[2004] and Seibert [1999] showed positive sensitivity for outcome of our study (see below). The effect of different
modelparametersthatcontrolledsoilwaterbalance(param- rejection criterion thresholds and number of simulations on
eterFC)andrunoffrouting(KS).Thedifferencesinparam- changedetectionarediscussedinsections6.2.3and6.2.4.
eterrangesbetweenthesestudiesandourstudyareexplained
bythedifferentmethodsofparameteroptimization,errorsin
|     |     |     |     |     |     |     | 6.2. Hydrologic | Model | Change Detection |     |     |
| --- | --- | --- | --- | --- | --- | --- | --------------- | ----- | ---------------- | --- | --- |
calibrationdataineachcatchment,andregionaldifferencesin
[55] Figure3showstheimportanceofusinga(1)control
climateandcatchmentprocesses.
catchmentanda(2)formalstatisticalframeworktoevaluate
| [54] The | percentage | of  | streamflow | observations |     | falling |     |     |     |     |     |
| -------- | ---------- | --- | ---------- | ------------ | --- | ------- | --- | --- | --- | --- | --- |
within the estimated uncertainty bounds and the proportion the significance of hydrologic changes in modeling studies.
of behavioral models identified in our study are similar to Inthisfigureweseethatourhydrologicmodelsconsistently
otherGLUE‐basedstudies[Freeretal.,1996;McMichael undersimulated streamflow compared to observed stream-
|                    |                      |                      |      |                 |       |           | flow. The      | most elementary | way to use     | a hydrologic | model |
| ------------------ | -------------------- | -------------------- | ---- | --------------- | ----- | --------- | -------------- | --------------- | -------------- | ------------ | ----- |
| et al., 2006].     | Previous             | studies              | have | explored        | the   | influence |                |                 |                |              |       |
|                    |                      |                      |      |                 |       |           | for discerning | the impact      | of disturbance | on hydrology | is to |
| of thechoice       | of likelihoodmeasure |                      |      | and/orthreshold |       | defini-   |                |                 |                |              |       |
|                    |                      |                      |      |                 |       |           | simply compare | observed        | and simulated  | streamflow.  | For   |
| tion on behavioral |                      | model identification |      | and             | width | of uncer- |                |                 |                |              |       |
taintyboundswithvaryingresults.Forexample,Freeretal. this case, we would conclude that streamflow increased in
[1996] showed that different likelihood measures had little both catchments, though harvesting only took place in the
effect on the width of uncertainty bounds because the pro- treated catchment. However, results from our regression
|     |     |     |     |     |     |     | analyses | show that postharvest | increases | in  | streamflow |
| --- | --- | --- | --- | --- | --- | --- | -------- | --------------------- | --------- | --- | ---------- |
cedureretainsonlythosemodelsconsideredbehavioralwith
|           |            |          |        |        |      |          | were significantly | greater | than the population | of  | preharvest |
| --------- | ---------- | -------- | ------ | ------ | ---- | -------- | ------------------ | ------- | ------------------- | --- | ---------- |
| different | likelihood | measures | having | common | sets | of simu- |                    |         |                     |     |            |
lations. Alternatively, McMichael et al. [2006] showed that streamflow in the treated catchment, whereas significant
different likelihood measures and thresholds can alter the changeswerenotdetectedinthecontrolcatchmentwhereno
numberofbehavioralmodelsaswellastheparticularmodels harvesting tookplace.The useof a formal statistical frame-
|                   |            |       |              |           |        |           | work allows | us to evaluate         | the significance | of  | hydrologic |
| ----------------- | ---------- | ----- | ------------ | --------- | ------ | --------- | ----------- | ---------------------- | ---------------- | --- | ---------- |
| selected          | from Monte | Carlo | simulations. | The       | impact | of dif-   |             |                        |                  |     |            |
|                   |            |       |              |           |        |           | changes     | relative to variations | in observed      | and | simulated  |
| ferent likelihood | measures   |       | on change    | detection |        | using our |             |                        |                  |     |            |
12of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Figure6. TimeseriesofinnovationsofGLSmodelresidualsforthetreatedcatchmentusingstreamflow
from the 2.5th, 50th, and 97.5th uncertainty simulations (model evaluation period horizontally shaded,
harvest period diagonally shaded). Statistically significant increases were detected for each level of
hydrologicmodeluncertainty;postharvestinnovationsexceedthe95%predictionintervals9%ofthetime
for all models. Monthly moving average shown to facilitate visualization of trend.
streamflow rather than by simply comparing observed and catchment(evaluation2),wewereabletocriticallyevaluate
simulatedstreamflow. overall change detection model performance and, more im-
6.2.1. Detecting the Absence of Land Use Change portantly, account for additional sources of variation. Sig-
[56] Control catchments are used in the traditional paired nificantchangeswerenotdetectedinthecontrolcatchmentat
catchmentapproachtoaccountforclimaticvariationbutare anytimeduringtheexperiment,norduringtheperiodpriorto
seldomusedinmodelingstudies.Byapplyingourmethodto harvesting in the treated catchment. Evaluation results cor-
twoperiodsofnolandusechange,ourmodeledcatchments roboratethettestsperformedontheclimatedata(section4.4)
serve as climatic controls. Through the application of our that climate variations in these catchments are similar
changedetectionmethodtothecontrolcatchment(evaluation between the preharvest and postharvest periods. Thus, in
1) and during a period of no disturbance in the treated thesecatchmentsduringthestudyperiod,naturalvariationsin
13of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Figure 7. Observedandpredicteddailystreamflowforthetreatedcatchmentusingthe2.5th,50th,and
97.5thuncertaintysimulationsinGLSregressionmodels.Dailystreamflowispredictedusingparameters
coefficientsfromlinearregressionmodeldevelopedusingsimulationsfromGLUE(explanatoryvariable)
andobservedstreamflow(responsevariable)(harvestingperiodshaded).
climatedonotcontributeadditionalvariationtotheresponse distinct seasonal trend with the largest increases during
signaldetectedfollowingharvestinginthetreatedcatchment. winter,followedbyspring,fall,andthensummer(Table3).
6.2.2. DetectingandEstimatingChangesinStreamflow Forest harvesting increases streamflow by reducing canopy
Following Forest Harvesting interception and transpiration, modifying soil moisture
[57] IndependentinnovationsfromGLSregressionmodels depletion [Hewlett and Hibbert, 1961], while seasonal
wereusedtodetectstreamflowchangeswhiletheestimated changesinhydrologyareattributedtoantecedentsoilmois-
effectsofforestharvestingonstreamflowwerecalculatedas ture conditions and effective precipitation. Streamflow
the residual difference between observed and predicted increases in this study are consistent with similar studies in
streamflow. Statistically significant increases in streamflow the Pacific Northwest that have shown greatest increases in
were detected following clear‐cut harvesting 65% of the streamflowduringwinterperiods.Forexample,Rothacher
treated catchment area. Increases in streamflow exhibit a [1970] showed that approximately 80% of water yield
14of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Table3. StreamflowChangesFollowingHarvestingintheTreated expectthatthedefinitionoftherejectionthresholdmayaffect
Catchmenta the width and locations of the uncertainty bounds predicted
byGLUE.
GLSModelb(mm)
Seasonand
|            |       |     |        |     |       |             |     | [60] For    | each set    | of behavioral |               | models, | the     | proportion | of  |
| ---------- | ----- | --- | ------ | --- | ----- | ----------- | --- | ----------- | ----------- | ------------- | ------------- | ------- | ------- | ---------- | --- |
| WaterYearc | Lower |     | Median |     | Upper | Average(mm) |     |             |             |               |               |         |         |            |     |
|            |       |     |        |     |       |             |     | postharvest | innovations |               | that exceeded |         | the 95% | prediction |     |
Winter intervals was significantly greater than the 5% (Table 2)
2005 NDd ND ND ND expected from natural variation alone, suggesting stati-
2006 751 727 744 741 stically significant changes in streamflow. Though the esti-
| 2007 |     | 420 | 401 |     | 414 |     | 412 |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2008 305 301 306 304 mates of streamflow change depends on the specified level
Average 492 476 488 485 of model uncertainty, the ability to detect changes in post-
Spring harvest innovations based on different levels of uncertainty
| 2005 |     | ND  | ND  |     | ND  |     | ND  | remainsconsistent. |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- |
2006 235 222 229 229 [61] Theseresultsarenotunexpectedfortworeasons:(1)
| 2007 |     | 69  | 56  |     | 64  |     | 63  |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
thestatisticaltestusedinthisstudyisperformedspecifically
| 2008 |     | ND  | ND  |     | ND  |     | ND  |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Average 152 139 147 146 on model innovations, the random noise component of the
| Summer |     |     |     |     |     |     |     | timeseriesmodel[Chatfield,2004],ratherthanonsimulated |     |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | ----------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
| 2005   |     | 50  | 49  |     | 53  |     | 51  |                                                       |     |     |     |     |     |     |     |
andobservedstreamflow.Theeffectofthisisthatmuchofthe
| 2006 |     | 185 | 185 |     | 190 |     | 187 |                 |        |            |            |       |              |     |        |
| ---- | --- | --- | --- | --- | --- | --- | --- | --------------- | ------ | ---------- | ---------- | ----- | ------------ | --- | ------ |
|      |     |     |     |     |     |     |     | model variation | due    | to         | hydrologic | model | uncertainty  |     | is     |
| 2007 |     | 60  | 60  |     | 65  |     | 62  |                 |        |            |            |       |              |     |        |
|      |     |     |     |     |     |     |     | incorporated    | in the | regression | model      | and   | is reflected |     | in the |
| 2008 |     | ND  | ND  |     | ND  |     | ND  |                 |        |            |            |       |              |     |        |
Average 98 98 102 100 estimatesofregressionmodelparameters.Thestandarderror
Fall
(s )ofGLSregressionmodelsdifferslittlebetweendifferent
| 2005    |     | ND  | ND  |     | ND  |     | ND  | e              |                     |                                   |               |            |       |            |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | -------------- | ------------------- | --------------------------------- | ------------- | ---------- | ----- | ---------- | --- |
|         |     |     |     |     |     |     |     | likelihood     | thresholds;         | s                                 | ranges        | from 0.003 | and   | 0.004      | for |
| 2006    |     | 92  | 89  |     | 93  |     | 91  |                |                     | e                                 |               |            |       |            |     |
|         |     |     |     |     |     |     |     | modelsbasedonR |                     | >0.60and<0.30,respectively.(2)The |               |            |       |            |     |
| 2007    |     | 164 | 161 |     | 164 |     | 163 |                |                     | eff                               |               |            |       |            |     |
|         |     |     |     |     |     |     |     | general        | lack of sensitivity |                                   | to behavioral |            | model | definition | is  |
| 2008    |     | 88  | 86  |     | 90  |     | 88  |                |                     |                                   |               |            |       |            |     |
| Average |     | 115 | 112 |     | 116 |     | 114 |                |                     |                                   |               |            |       |            |     |
alsorelatedtothefactthatonlyasmallnumberofsimulations
aGLSregressionmodelsweredevelopedbetweenobservedstreamflow will achieve the higher level thresholds; the majority of
andthelower,median,andupperstreamflowsimulationsidentifiedby parameters sets will fall in the tails of the cumulative dis-
GLUEusing850,000simulations.Estimatedeffectswerecalculatedasthe tributions of behavioral models and have little affect of the
residualdifferencebetweenobservedandGLS‐predictedstreamflow. locationofuncertaintyboundscalculatedbyGLUE[Lamb
bModelrespectivelymedian,2.5thpercentile,and97.5thpercentiles.
cSeasonsdefinedasfollows:winterismonths12,1,2,and3;springis et al., 1998]. However, it is likely that variations due to
months4,5,and6;summerismonths7,8,and9;andfallismonths10 poorerfittingmodelswilleventuallyoverwhelmtheabilityto
| and11. |     |     |     |     |     |     |     | detectchangewithincreasinggreaterlevelsofmodeluncer- |     |     |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
dNDmeansnodata(beyondstudyperiod). tainty. Furthermore, different likelihood measures (e.g.,
RMSE)couldchangethelocationofuncertaintyboundsand
|     |     |     |     |     |     |     |     | our ability | to detect | change, | though | this | was | not explored |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --------- | ------- | ------ | ---- | --- | ------------ | --- |
volume increases occurred during wet October to March inthisstudy.Intherangeoflikelihoodthresholdsevaluated
following 100% harvesting of a 0.96 km2 catchment in in this study, our method is functionally robust to the vary-
|     |     |     |     |     |     |     |     | ing levels | of hydrologic |     | model | uncertainty |     | and provides |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ------------- | --- | ----- | ----------- | --- | ------------ | --- |
westernOregon.
|          |      |            |        |     |               |             |     | a suitable | framework | for | detecting | change | using | hydrol- |     |
| -------- | ---- | ---------- | ------ | --- | ------------- | ----------- | --- | ---------- | --------- | --- | --------- | ------ | ----- | ------- | --- |
| [58] For | each | regression | model, |     | statistically | significant |     |            |           |     |           |        |       |         |     |
ogicmodels.
increasesinpostharvestinnovationsweredetected,butesti-
mates in streamflow varied considerably. As previously 6.2.4. Does the Number of Simulations Affect
| described,weusethemedianmodeltodetectanddescribethe |            |     |             |     |       |           |     | Change                                            | Detection? |     |     |     |     |     |     |
| --------------------------------------------------- | ---------- | --- | ----------- | --- | ----- | --------- | --- | ------------------------------------------------- | ---------- | --- | --- | --- | --- | --- | --- |
|                                                     |            |     |             |     |       |           |     | [62] Nostudyweareawareofhasexploredthesensitivity |            |     |     |     |     |     |     |
| effects of                                          | harvesting | on  | streamflow, |     | while | the lower | and |                                                   |            |     |     |     |     |     |     |
ofmodelchangedetectiontothenumberofsimulationsused
| upper models | are | used | to explore | how | varying | levels | of  |                 |       |             |     |         |     |                |     |
| ------------ | --- | ---- | ---------- | --- | ------- | ------ | --- | --------------- | ----- | ----------- | --- | ------- | --- | -------------- | --- |
|              |     |      |            |     |         |        |     | to characterize | model | uncertainty |     | and, in | our | case, identify |     |
hydrologicmodeluncertaintyimpactourabilitytodetectand
uncertaintytimeseriesusedinGLS‐basedchangedetection.
| estimate | change. | The | variability | in  | estimated | harvesting |     |     |     |     |     |     |     |     |     |
| -------- | ------- | --- | ----------- | --- | --------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
effectsonstreamflowisexpectedandrelatedtothedifferent Though several studies focusing specifically on uncertainty
|         |           |            |        |     |            |              |     | methodology | have | reported | simulations |     | on the | order | of 106 |
| ------- | --------- | ---------- | ------ | --- | ---------- | ------------ | --- | ----------- | ---- | -------- | ----------- | --- | ------ | ----- | ------ |
| models. | If we use | the upper, | 97.5th |     | percentile | simulations, |     |             |      |          |             |     |        |       |        |
[Brazieretal.,2000],themajorityofuncertaintystudiesare
| which by    | definition | represents |         | overprediction |     | of the | hydro- |              |        |        |        |          |     |      |        |
| ----------- | ---------- | ---------- | ------- | -------------- | --- | ------ | ------ | ------------ | ------ | ------ | ------ | -------- | --- | ---- | ------ |
|             |            |            |         |                |     |        |        | on the order | of 104 | (e.g., | 15,000 | [Blasone | et  | al., | 2008], |
| logic model | [Beven     | and        | Binley, | 1992],         | we  | would  | expect |              |        |        |        |          |     |      |        |
lower streamflow estimates. Alternatively, the lower 2.5th 100,000[Jinetal.,2010],150,000[Vrugtetal.,2009],and
percentile model generally overestimates streamflow chan- 500,000[Seibert,1997]).Thereisapropensitytogeneratean
|     |     |     |     |     |     |     |     | increasingly | larger | set of | model | runs to | explore | parameter |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------ | ------ | ------ | ----- | ------- | ------- | --------- | --- |
ges.StreamflowvaluesinTable3illustratetheinfluenceof
over‐ space, yet how the definition and population of behavioral
| hydrologic | model |     | and undersimulation |     |     | on estimated |     |     |     |     |     |     |     |     |     |
| ---------- | ----- | --- | ------------------- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
modelsaffectsmodelchangedetectionisnotknown.
changesinstreamflow.
6.2.3. What Is the Influence of Different Likelihood [63] To assess the influence of hydrologic model popula-
Measure Thresholds on Detecting Change? tionsizeontheabilitytodetectchangeusingourmethod,we
generatedtwoadditionalpopulationsof350,000and50,000
| [59] To | explore | the sensitivity |     | of our | method | to  | different |             |              |     |      |      |       |          |     |
| ------- | ------- | --------------- | --- | ------ | ------ | --- | --------- | ----------- | ------------ | --- | ---- | ---- | ----- | -------- | --- |
|         |         |                 |     |        |        |     |           | simulations | and repeated |     | GLUE | (R > | 0.40) | and GLS. | In  |
likelihood thresholds, we extended our analysis to include eff
bothcases,statisticallysignificantincreasesindailystream-
| simulationsusingbetterfitting(R |     |     |     | >0.60)andpoorerfitting |     |     |     |     |     |     |     |     |     |     |     |
| ------------------------------- | --- | --- | --- | ---------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
eff
(R < 0.30) behavioral models. The selected level of flow were detected following harvesting in the treated
eff
behavioralmodeldefinitionissomewhatarbitrary;onemight catchment, with 9% (350,000) and 8% (50,000) of posthar-
vestinnovationsexceeding95%predictionlimits(Table4).
|     |     |     |     |     |     |     | 15of | 20  |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Figure8. TimeseriesofinnovationsofGLSmodelresidualsforthecontrolcatchmentusingstreamflow
fromthe2.5th,50th,and97.5thuncertaintysimulations(hypotheticalharvestperioddiagonallyshaded).
Changes in hydrology were not detected for any level of hydrologic model uncertainty in the control
catchment;postharvestinnovationsexceedthe95%predictionintervalsduetonaturalvariation4%of
thetimeforeachmodel.Monthlymovingaverageshowntofacilitatevisualizationoftrend.
Theseresultswereidenticalandsimilartotheoriginalanal- variations in hydrologic model output in our catchments
ysis using 850,000 simulations. s for each model were duringthestudyperiod.
e
identicalacrosssimulationsizesandregressionmodelpara- 6.2.5. Overcoming Limitations of the Paired
meters,
(cid:3)^
0 and
(cid:3)^
1, exhibited little change between models Catchment Approach
(Table4).Differencesaresosmallbetweenthreepopulation [64] Thoughthepairedcatchmentstudycontinuestobethe
sizesbecause50,000simulationswaslargeenoughtocapture predominantmethodfordetectingandestimatinghydrologic
changes following disturbance, it has its limitations. (1) As
16of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
Figure 9. TimeseriesofinnovationsofGLSmodelappliedpriortoharvestinginthetreatedcatchment.
Thisevaluationisusedtotestwhetherourmethodiscapableofnotdetectingchangeinaperiodwithno
disturbance.Changesinhydrologywerenotdetectedduringthepreharvestperiodinthetreatedcatchment
foranylevelofhydrologicmodeluncertainty;postharvestinnovationsexceedthe95%predictionintervals
duetonaturalvariation3%ofthetimeforeachmodel(thefigureshowsevaluationperiodwithrespectto
studyperiod.)
the name suggests, this approach requires a control catch- unlessvarianceissmallandchangesaresmallrelativetothe
ment that serves as a climatic reference for the duration of mean[Loftisetal.,2001].Thoughtimeseriescanbeusedto
the experiment. However, suitable control catchments are increase sample size, time series data can increase temporal
seldom available due to harvesting schedules, market pres- variations in chronologically paired observations, thereby
sures,andtheidentificationof similarity incatchmentchar- increasingthewidthofpredictionlimitsandobfuscatingthe
acteristics to warrant pairing. (2) Long calibration periods the effects of disturbance on streamflow [Zégre, 2009]. (3)
andlargesamplesizesareneededtoreliablydetectchanges Chronological pairing of flood events and inappropriate
17of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
Table4. GLSRegressionandARModelingResultsfortheTreated approachremainsinaccordancewiththeoriginalprincipalsof
andControlCatchmentsa ANCOVA [Alila et al., 2009] as our alternative hypothesis is
that“postharvestinnovationsexceedpredictionlimits”;predic-
PercentPostharvest
Modelb d.f k (cid:5) 1 (cid:5) 2 (cid:3)^ 0 (cid:3)^ 1 s e Innovationsc tionlimitsarebasedonthevarianceofpredisturbancemodels.
Treated
7. Conclusion
850,000
M
Lo
e
w
di
e
a
r
n 5
5
3
3
1
1
2
2
0
0
.
.
7
7
6
9
−
−
0
0
.
.
1
1
7
4
0
0
.
.
0
0
0
0
1
2
1
1
.
.
5
5
0
0
.
.
0
0
0
0
3
3
9
9 [66] In this study we present an alternative to the paired
Upper 531 2 0.76 −0.16 0.001 1.5 0.003 9 catchment approach to detect the effects of disturbance on
350,000 catchment hydrology. Our method combines hydrologic
Lower 531 2 0.75 −0.17 0.005 1.6 0.003 9 modeling, uncertainty analysis, and regression time series
Median 531 2 0.76 −0.17 0.001 1.5 0.003 9 modelingtoisolatetheeffectsofforestharvestingfrominput
Upper 531 2 0.75 −0.16 0.001 1.5 0.003 9
errors,modelidentification, andthelarge naturalvariability
50,000
Lower 531 2 0.77 −0.16 0.002 1.3 0.003 8 attributed to daily streamflow. Specifically, we used hydro-
Median 531 2 0.76 −0.16 0.002 1.1 0.003 8 logic modeling to account for natural fluctuations in daily
Upper 531 2 0.76 −0.16 0.002 1.1 0.003 8 streamflow and GLUE to identify and separate uncertainty
from unexplained variation. Though GLUE does not pro-
Control
videinsightonstructuralorinputuncertainty,wedemonstrate
850,000
Lower 531 2 2 0.87 −0.21 0.02 1.69 4 theuseofGLUEtoestimatemodeluncertaintyandtheeffect
Median 531 2 2 0.87 −0.21 0.02 1.69 4 ofuncertaintyonchangedetection.Furthermore,weprovide
Upper 531 2 2 0.87 −0.21 0.02 1.69 4 a formal experimental framework to evaluate the signifi-
aCoefficients (cid:3)^ 0,(cid:3)^ 0 areestimatedbyregression,kistheorderof cance of hydrologic change relative to variations in rainfall
autocorrelation,(cid:5)^ 1and(cid:5)^ 2 areestimatedautocorrelationcoefficients andstreamflow.
selectedbyAIC,ands e isthestandarderroroftheestimate.Eighthundred [67] This study is unique from other modeling studies in
fiftythousandsimulationswereusedforchangedetectioninthetreated thatweevaluatethestationarityofclimaterecordsusingGLS
andcontrolcatchments.Toassesstheinfluenceofpopulationsizeonthe
tocomputettestsinautocorrelatedobservationstoassessthe
abilitytodetectchangeusingourmethod,twoadditionalpopulationsof
350,000and50,000weregeneratedforthetreatedcatchment.With impact of climate variations on detecting change and apply
selectedsignificancelevelofa=0.05,5%ofestimatedinnovationsshould ourchange detection methodto a control catchment(evalu-
fall outside of the 95% predictions intervals due to random error. ation1)andtoaperiodprior‐toforestharvestinginatreated
Statisticallysignificant changesarenotedifgreaterthen5%ofthe
catchment(evaluation2)todemonstratethatourmethodwas
innovationsexceedpredictionintervals.
bShownisthenumberofMonteCarlosimulations. capable of capturing not only land use changes when they
cPostharvestinnovationsexceedanceof95%predictionlimits;postharvest occurbutalsotheabsenceoflandusechange.Theseexercises
periodinthecontrolcatchmentishypotheticalforchangedetection serve to critically evaluate overall change detection model
evaluation(1). performance and, more importantly, account for additional
sources of variation that may ordinarily obfuscate or inflate
thetrueeffectsofdisturbance.Inaddition,weshowthatour
method was robust under different levels of model uncer-
use of statistical analysis can result in incorrect estimates
taintydefinedbythreelevelsofR andshowthatanincrease
of changes in flood magnitude because neither the pairing eff
in the number of model simulations does not necessarily
or statistical tests account for changes in variance or flood
resultinincreasedchangedetectionperformance.
frequency. Problems with chronological pairing of floods
resultsfromdifferencesintiming,duration,intensity,orspatial
[68] Theproposedmethodisapotentiallyusefulalternative
tothepairedcatchmentapproachfordetectingchangeusing
extent [Thomas and Megahan, 1998] between the paired
highlyvariabledailyhydrologydataandstand‐alonehydro-
catchments.
logic modeling. Further, this approach can be useful to
[65] Our change detection method is a useful alternative
constructvirtualcontrolcatchmentswhenitisimpossibleto
tothetraditionalpairedcatchmentapproachasitaddressesthese
issues.Byusingarainfall‐runoffmodeltoreconstructstream- establish reference catchments on the ground. Though
developed and tested for evaluating the effects of forest
flow, we generate a virtual controlthat can be used in lieu of
harvesting on hydrology, the proposed method may be
establishing an actual control on the ground. An individual
applicable to studies evaluating and forecasting change in
catchmentthereforeservesasthetreatedandcontrolcatchment
water resources resulting from fire, insect denudation,
thereby reducing spatial and temporal variations exhibited
urbanization,anddirectionalclimatechange.
betweenpairedcatchments.Thisisespeciallyusefulwhenusing
daily streamflow observations that tend to be desynchronized
between catchments. Our method overcomes the problems
[69] Acknowledgments. Fundingforthisresearchwasprovidedby
associated with chronological pairing in the paired catchment
theGiustinaInnovativeResearchGrantsProgramthroughtheCollegeofFor-
approach[Alilaetal.,2009]asourmethodfocusesonmeteo- estry,OregonStateUniversity,andtheOregonStateUniversityWatershed
rological pairing between modeled and observed streamflow ResearchCooperative.Theauthorsacknowledgetheongoingcommitment
responses within the same catchment. As a result, paired ofRoseburgForestProductstotheHinkleCreekPairedWatershedStudy.
WethankR.DanMooreoftheUniversityofBritishColumbiaforthoughtful
observationsofdailystreamflowfromthesamecatchmentdo
reviewsandcontributionstothispaper.Additionally,theauthorsthank
not exhibit lag as shown by the lack of statistical evidence to DavidHutchinsonofEnvironmentCanadaforEnSimHydrologicsupport
include sinusoidal covariates. Therefore, error is primarily andLeviKilcher(OregonStateUniversity)andMatthewThompson(U.S.
associatedwithhowwelltherainfall‐runoffmodelmimicsthe ForestService)forprogrammingandtechnicallanguagesupport.
behavior of the catchment under consideration. Further, our
18of 20

W11544 ZÉGREET AL.:IN LIEUOF THEPAIRED CATCHMENT APPROACH W11544
References Jin,X.,C.‐Y.Xu,Q.Zhang,andV.Singh(2010),Parameterandmodeling
uncertaintysimulatedbyGLUEandaformalBayesianmethodfora
Alila, Y., P. K. Kuras, M. Schnorbus, and R. Hudson (2009), Forests
andfloods:Anewparadigmshedslightonage‐oldcontroversies,Water conceptual hydrological model, J. Hydrol., 383, 1–4, doi:10.1016/
Resour.Res.,45,W08416,doi:10.1029/2008WR007207. j.jhydrol.2009.12.028.
Andréassian,V.,E.Parent,andC.Michel(2003),Adistribution‐freetestto Jones,J.A.,andD.A.Post(2004),Seasonalandsuccessionalstreamflow
responsetoforest cuttingandregrowthinthenorthwest andeastern
detectgradualchangesinwatershedbehavior,WaterResour.Res.,39(9),
United States, Water Resour. Res., 40, W05203, doi:10.1029/
1252,doi:10.1029/2003WR002081.
2003WR002952.
Bates,C.(1921),FirstresultsintheStreamflowExperiment,WagonWheel
Gap,Colorado,J.For.,19(4),402–408. Kuczera, G., G. P. Raper, N. S. Brah, and M. D. Jayasuriya (1993),
Bergström,S.(1991),Principlesandconfidenceinhydrologicmodelling, Modelling yield changes after strip thinning in a mountain ash
Nord.Hydrol.,22(2),123–136. catchment: An exercise in catchment model validation, J. Hydrol.,
150(2–4),433–457.
Bergström,S.(1995),TheHBVModel,inComputerModelsofWatershed
Hydrology,editedbyV.Singh,pp.443–470,WaterResour.Publ.,High- Lamb,R.,K.Beven,andS.Myrabø(1998),Useofspatiallydistributed
watertableobservationstoconstrainuncertaintyinarainfallrunoff
landsRanch,Colo.
model,Adv.WaterResour.,22(4),doi:10.1016/S0309-1708(98)00,020-7.
Beven,K.(2002),Uncertainty andthe detectionofstructuralchanges in
models of environmental systems, in Environmental Foresight and Lavabre,J.,D.S.Torres,andF.Cernesson(1993),Changesinthehydro-
Models: A Manifesto, edited by M. Beck, pp. 227–250, Elsevier, logicalresponseofasmallMediterraneanbasinayearafterawildfire,
J.Hydrol.,142(1),273–299.
Oxford,U.K.
Legates,D.R.,andG.J.McCabe(1999),Evaluatingtheuseofgoodness‐
Beven,K.,andA.Binley(1992),Thefutureofdistributedmodels:Model
calibrationanduncertaintyprediction,Hydrol.Processes,6(3),279–298.
of‐fitmeasuresinhydrologicandhydroclimaticmodelvalidation,Water
Blasone,R.‐S.,H.Madsen,andD.Rosbjerg(2008),Uncertaintyassess-
Resour.Res.,35(1),233–241.
mentofintegrateddistributedhydrologicalmodelsusingGLUEwith Loftis,J.C.,L.H.MacDonald,S.Streett,H.K.Iyer,andK.Bunte(2001),
MarkovchainMonteCarlosampling,J.Hydrol.,353,18–32. Detectingcumulativewatershedeffects:thestatisticalpowerofpairing,
J.Hydrol.,251(1–2),49–64.
Bosch,J.M.,andJ.D.Hewlett(1982),Areviewofcatchmentexperiments
Lørup,J.K.,J.C.Refsgaard,andD.Mazvimavi(1998),Assessingthe
todeterminetheeffectofvegetationchangesonwateryieldandevapo-
transpiration,J.Hydrol.,55(1),3–23. effectoflandusechangeoncatchmentrunoffbycombineduseofstatis-
ticaltestsandhydrologicalmodelling:CasestudiesfromZimbabwe,
Bowling,L.C.,P.Storck,andD.P.Lettenmaier(2000),Hydrologiceffects
J.Hydrol.,205(3–4),147–163.
oflogginginwesternWashington,UnitedStates,WaterResour.Res.,
36(11),3223–3240. Machiwal,D.,andM.Jha(2008),Comparativeevaluationofstatistical
Brandt,M.,S.Bergstrom,andM.Gardelin(1988),Modellingtheeffects testsfortimeseriesanalysis:Applicationtohydrologicaltimeseries,
ofclearcuttingonrunoff‐ExamplesfromcentralSweden,Ambio,17,
Hydrol.Sci.J.,53(2),353–366.
307–313. McMichael,C.E.,A.S.Hopeb,andH.A.Loaiciga(2006),Distributed
hydrologicalmodellinginCaliforniasemi‐aridshrublands:MIKESHE
Brazier,R.E.,K.J.Beven,J.Freer,andJ.S.Rowan(2000),Equifinality
modelcalibrationanduncertaintyestimation,J.Hydrol.,317,307–324.
anduncertaintyinphysicallybasedsoilerosionmodels:Applicationof
theGLUEmethodologytoWEPP(theWaterErosionPredictionProject) Moore,R. (1993), Application of a conceptual streamflow model in a
forsitesintheUKandUSA,EarthSurf.ProcessesLandforms,25(8),
glacierizeddrainagebasin,J.Hydrol.,150(1),151–168.
825–845. Moore,R.D.,andS.Wondzell(2005),Physicalhydrologyandtheeffects
offorestharvestinginthePacificNorthwest:Areview,J.Am.Water
Canadian Hydraulics Centre (2006), EnSim Hydrologic, Natl. Res.
Resour.Assoc.,41(4),763–784.
Counc.,Ottawa.
Myers,R.H.(1990),ClassicalandModernRegressionwithApplications,
Chatfield,C.(2004),TheAnalysisofTimeSeries:AnIntroduction,6thed.,
PWS‐Kent,Boston,Mass.
ChapmanandHall,BocaRaton,Fla.
Eisenbies,M.,W.Aust,J.Burger,andM.Adams(2007),Forestopera- Nash,J.,andJ.Sutcliffe(1970),Riverflowforecastingthroughconceptual
tions,extremefloodingevents,andconsiderationsforhydrologicmodel-
models.PartI:adiscussionofprinciples,J.Hydrol.,10,282–290.
ing in the Appalachians: A review, For. Ecol. Manage., 242(2–3), Padmanabhan,G.,andA.R.Rao(1982),OrderselectionofARModelsof
HydrologicTimeSeries,Nord.Hydrol.,13(2),93–104.
doi:10.1016/j.foreco.2007.01.051.
Post,D.,A.Jakeman,I.G.Littlewood,P.G.Whitehead,andM.D.A.Jayasuriya
Freer,J.,K.Beven,andB.Ambroise(1996),Bayesianestimationofuncer-
(1996),Modellingland‐cover‐inducedvariationsinhydrologicresponse:
taintyinrunoffpredictionandthevalueofdata:Anapplicationofthe
GLUEapproach,WaterResour.Res.,32(7),2161–2174. PicaninnyCreek,Victoria,Ecol.Modell.,86(2–3),177–182.
Gomi, T., R. D. Moore, and A. S. Dhakal (2006), Headwater stream Ramsey,F.,andD.Schafer(2002),TheStatisticalSleuth:ACoursein
temperature response to clear‐cut harvesting with different riparian MethodsofDataAnalysis,2nded.,Duxbury,PacificGrove,Calif.
Rothacher,J.(1970),Increasesinwateryieldfollowingclear‐cutloggingin
treatments,coastalBritishColumbia,Canada,WaterResour.Res.,42,
thePacificnorthwest,WaterResour.Res.,6(2),653–658.
W08437,doi:10.1029/2005WR004162.
Rothacher,J.(1973),DoesharvestinwestslopeDouglas‐firincreasepeak
Hamilton,A.S.,D.G.Hutchinson,andR.D.Moore(2000),Estimating
fow in small forest streams?, Tech. Rep. Res. Pap. PNW‐163, Pac.
winter streamflow usingconceptual streamflow model,J.ColdReg.
Eng.,14(4),158–175. NorthwestRes.Stn.,For.Serv.,U.S.Dep.ofAgric.,Portland,Oreg.
Salas, J. (1993), Analysis and modeling of hydrologic time series., in
Harr,D.R.,R.Fredriksen,andJ.Rothacher(1979),Changesinstreamflow
followingtimberharvestinSouthwesternOregon,Tech.Rep.PNW‐249, Handbook of Hydrology, edited by D. Maidement, pp. 19.1–19.72,
McGraw‐Hill,NewYork.
For.Serv.,U.S.Dep.ofAgric.,Washington,D.C.
Schnorbus, M., and Y. Alila (2004), Forest harvesting impacts on the
Harris,D.(1977),HydrologicchangesafterloggingintwosmallOregon
peakflowregimeintheColumbiaMountainsofsoutheasternBritish
coastal watersheds, U.S.Geol.Surv.Tech.Rep.Water SupplyPap.,
2037.
Columbia:Aninvestigationusinglong‐termnumericalmodeling,Water
Helsel, D., and R. M. Hirsch (1992), Statistical Methods in Water Resour.Res.,40,W05205,doi:10.1029/2003WR002918.
Schreider,S.Y.,A.J.Jakeman,R.A.Letcher,R.J.Nathan,B.P.Neal,and
Resources,Elsevier,Amsterdam.
S. G. Beavis (2002), Detecting changes in streamflow response to
Hewlett,J.D.(1971),Commentsonthecatchmentexperimenttodetermine
vegetaleffectsonwateryield,WaterResour.Bull.,7(2),376–381.
changesinnon‐climaticcatchmentconditions:farmdamdevelopment
intheMurray‐Darlingbasin,Australia,J.Hydrol.,262(1–4),84–98.
Hewlett,J.D.,andA.R.Hibbert(1961),Increasesinwateryieldafter
severaltypesofforestcutting,Q.Bull.Int.Assoc.Sci.Hydrol,,6,5–16. Seibert,J.(1997),EstimationofParameterUncertaintyintheHBVModel,
Hornberger,G.,andR.Spear(1981),Approachtothepreliminaryanalysis
Nord.Hydrol.,28(4/5),247–262.
ofenvironmentalsystems,J.Environ.Manage.,12(1),7–18.
Seibert,J.(1999),Regionalisationofparametersforaconceptualrainfall‐
runoffmodel,Agric.For.Meteorol.,98–99,279–293.
Hundecha,Y.,andA.Bárdossy(2004),Modelingoftheeffectoflanduse
Seibert,J.,andJ.McDonnell(2010),Land‐coverimpactsonstreamflow:
changesontherunoff generationofariverbasinthroughparameter
regionalizationofawatershedmodel,J.Hydrol.,292(1–4),281–295. Change‐detection modelling approach that incorporates parameter
uncertainty,Hydrol.Sci.J.,55(3),316–332.
Jackson, C., C. Sturm, and J. Ward (2001), Timber harvest impacts
onsmallheadwaterstreamchannelsinthecoastrangesofWashington, Seibert,J.,J.McDonnell,andR.Woodsmith(2010),Effectsofwildfireon
J.Am.WaterResour.Assoc.,37(6),1533–1550. catchmentrunoffresponses:Amodellingapproachtodetectchangesin
19of 20

W11544 ZÉGRE ETAL.: INLIEU OFTHE PAIREDCATCHMENT APPROACH W11544
snow‐dominatedforestedcatchments, Hydrol.Res., 41(5),378–390, toolbox, Environmental Modell. Software, 22(7), doi:10.1016/
| doi:10.2166/nh.2010.036. |     |     |     | j.envsoft.2006.06.017. |     |     |     |
| ------------------------ | --- | --- | --- | ---------------------- | --- | --- | --- |
Sklash,M.G.,andR.N.Farvolden(1979),Theroleofgroundwaterin Wagener,T.,H.S.Wheater,andM.J.Lees(2004),MonteCarloanalysis
stormrunoff,43(1–4),45–65.
toolbox,Pa.StateUniv.,UniversityPark.
Stedinger,J.R.,R.M.Vogel,S.U.Lee,andR.Batchelder(2008),Appraisal Watson,F.G.R.,R.Vertessy,T.McMahon,B.Rhodes,andI.Watson
ofthegeneralizedlikelihooduncertaintyestimation(GLUE)method, (2001),Improvedmethodstoassesswateryieldchangesfrompaired‐
WaterResour.Res.,44,W00B06,doi:10.1029/2008WR006822. catchmentstudies:applicationtotheMaroondahcatchments,For.Ecol.
Stednick,J.D.(1996),Monitoringtheeffectsoftimberharvestonannual Manage.,143(1–3),189–204.
wateryield,J.Hydrol.,176(1–4),79–95.
Zégre,N.P.(2009),Localanddownstreameffectsofcontemporaryforest
Swank,W.T.,J.M.Vose,andK.J.Elliott(2001),Long‐termhydrologic harvestingonstreamflowandsedimentyield,Ph.D.thesis,Oreg.State
| andwaterqualityresponsesfollowingcommercialclearcuttingofmixed |     |     |     | Univ.,Corvallis. |     |     |     |
| -------------------------------------------------------------- | --- | --- | --- | ---------------- | --- | --- | --- |
hardwoodsonasouthernAppalachiancatchment,For.Ecol.Manage.,
143(1–3),163–178.
|     |     |     |     | L. M. Ganio | and N. A. Som, Department | of Forest | Ecosystems |
| --- | --- | --- | --- | ----------- | ------------------------- | --------- | ---------- |
Thomas,R.B.,andW.F.Megahan(1998),Peakflowresponsestoclear‐
|     |     |     |     | andSociety,OregonState | University,321RichardsonHall,Corvallis, |     |     |
| --- | --- | --- | --- | ---------------------- | --------------------------------------- | --- | --- |
cuttingandroadsinsmallandlargebasins,westernCascades,Oregon:A
OR97331,USA.
secondopinion,WaterResour.Res.,34(12),3393–3403.
|     |     |     |     | J. McDonnell | and A. Skaugset, Department | of Forest | Engineering, |
| --- | --- | --- | --- | ------------ | --------------------------- | --------- | ------------ |
Vrugt,J.A.,C.J.F.terBraak,H.V.Gupta,andB.A.Robinson(2009), Resources,andManagement,OregonStateUniversity,204PeavyHall,
| Equifinality | of formal (DREAM) | and informal | (GLUE) Bayesian | Corvallis,OR97331,USA. |     |     |     |
| ------------ | ----------------- | ------------ | --------------- | ---------------------- | --- | --- | --- |
approaches in hydrologic modeling?, Stochastic Environ. Res. Risk N.Zégre,DivisionofForestryandNaturalResources,WestVirginia
Assess.,23(7),1011–1026,doi:10.1007/s00,477-008-0274-y.
|                        |                           |     |              | University, | PO Box 6125, Morgantown, | WV 26506, USA. | (nicolas. |
| ---------------------- | ------------------------- | --- | ------------ | ----------- | ------------------------ | -------------- | --------- |
| Wagener,T.,andJ.Kollat | (2007),Numericalandvisual |     | evaluationof |             |                          |                |           |
zegre@mail.wvu.edu)
hydrologicalandenvironmentalmodelsusingtheMonteCarloanalysis
|     |     |     | 20of | 20  |     |     |     |
| --- | --- | --- | ---- | --- | --- | --- | --- |