GEOPHYSICAL RESEARCH LETTERS, VOL.35,L14401,doi:10.1029/2008GL034648, 2008
An ensemble approach for attribution of hydrologic prediction
uncertainty
| Andrew | W. Wood1,2 | and | Dennis | P. Lettenmaier1 |     |     |     |     |     |     |     |     |
| ------ | ---------- | --- | ------ | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Received9May2008;revised19June2008;accepted24June2008;published30July2008.
[1] Hydrologic prediction errors arise from uncertainty in instance, in the atmospheric sciences [e.g., Gustaffson et al.,
initialmoisturestates(mainlysnowpackandsoilmoisture),in 1998].Lorenz[1975]termsthetwomajorsourcesofpredict-
boundary forcings (primarily future precipitation and ability in such systems as the ‘‘first’’ (related to ICs) and
temperature), and from model structure and parameter ‘‘second’’ (relatedtofutureboundaryforcings)kinds.Collins
uncertainty. We evaluate the relative importance of initial and Allen [2002] present a framework for comparing the
conditionandboundaryforcinguncertaintiesusingahindcast- magnitudes of each type of predictability and conversely
based framework that contrasts Ensemble Streamflow thepotentialforerrorsineachsourcetodiminishforecastskill.
Prediction (ESP) with an approach that we term ‘‘reverse- The framework contrasts the forecast variance arising from a
ESP’’.InESP,ahydrologicmodelwithassumedperfectinitial forecast ensemble based on small perturbations to the initial
conditions (ICs) is forced by a forecast ensemble resampled atmospheric states, and the forecast variance arising from an
from observed meteorological sequences; whereas reverse- ensembleofboundaryforcings,totheinternal,climatological
ESP combines an ensemble of resampled ICs with a perfect variance of the atmospheric system. The same perturbation
meteorologicalforecast.Theframeworkshowsthatinnorthern conceptcanprovideinsightsintothesourcesofpredictability
California,US,ICsyieldstreamflowpredictionskillforupto5 for hydrologic systems. Indeed, a major goal for hydrologic
monthsduringthetransitionbetweenthewetanddryseasons, science identified by National Research Council [1999] is to
whereas during the reverse transition, climate forecast improve our understanding of uncertainty in hydrologic sys-
information is critical. In southern Colorado, IC knowledge tems,includingasatechniquetheuseofhydrologicperturba-
| outweighsclimatepredictionskillforshorterperiodsduetoa |     |     |     |     |     | tionexperiments. |     |     |     |     |     |     |
| ------------------------------------------------------ | --- | --- | --- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- |
moreuniformprecipitationregime.Citation: [4] The response of the atmosphere to perturbations
Wood,A.W.,and
D. P. Lettenmaier (2008), An ensemble approach for attribution of differs from that of the land surface. Perturbations in
hydrologic prediction uncertainty, Geophys. Res. Lett., 35, L14401, atmospheric states often grow chaotically toward divergent
doi:10.1029/2008GL034648. outcomes [e.g., Shuka, 1981], whereas onthe landsurface,
negativefeedbacksoftenoutweighpositive,reinforcingfeed-
|     |     |     |     |     |     | backs, and | consequently |     | tend | to dampen | anomalies. | For |
| --- | --- | --- | --- | --- | --- | ---------- | ------------ | --- | ---- | --------- | ---------- | --- |
1. Introduction
|        |              |     |             |     |       | example, | soil drying | by  | evapotranspiration |     | and | percolation |
| ------ | ------------ | --- | ----------- | --- | ----- | -------- | ----------- | --- | ------------------ | --- | --- | ----------- |
| [2] In | regions such | as  | the western | US  | where | winter   |             |     |                    |     |     |             |
decreasestherateoffurtherdryingbythesemechanismsdueto
snowpack accumulation and melt dominates the surface reducedmoistureavailability.Wetsoilmoisturehasanoppo-
hydrologic cycle, seasonal streamflow volumes can be site effect: it increases the rate of drainage from the soil,
forecasted with useful accuracy at lead times of up to six decreasestheproportionofprecipitationthatinfiltratesintothe
| months.                  | Such accuracy | is        | due primarily |            | to the systematic |                     |     |              |                  |             |     |                |
| ------------------------ | ------------- | --------- | ------------- | ---------- | ----------------- | ------------------- | --- | ------------ | ---------------- | ----------- | --- | -------------- |
|                          |               |           |               |            |                   | soil column,        | and | can increase |                  | evaporation | in  | non-energy     |
| (physically-constrained) |               | evolution |               | of initial | land              | surface             |     |              |                  |             |     |                |
|                          |               |           |               |            |                   | limited situations, |     | all of       | which accelerate |             | the | restoration of |
moisture states from snow that accumulates in the winter soilmoisturetonormallevels.Positivefeedbacksonsurface
wet season and melts in spring and summer. This phenom- moisture also exist. Land-atmosphere coupling [e.g., Koster
enon has been exploited for well over 50 years in stream- andSuarez,2004],forexample,caninvolvetheaugmentation
| flow forecast | schemes         | that | use regression |            | or other methods |             |       |          |     |              |         |        |
| ------------- | --------------- | ---- | -------------- | ---------- | ---------------- | ----------- | ----- | -------- | --- | ------------ | ------- | ------ |
|               |                 |      |                |            |                  | of boundary | layer | moisture | by  | evaporation, | leading | to in- |
| to relate     | spring snowpack |      | to the         | subsequent | spring           | and         |       |          |     |              |         |        |
creasedprecipitationandfurtherincreasestosoilmoistureand
summer runoff [Pagano et al., 2004]. In contrast, land evaporation. These feedbacks are likely to be secondary in
surfaceinitialconditions(ICs)forforecastsmadefollowing magnitude to the negative internal feedbacks of the land
therelativelydrysummerperioddonotincludeasnowpack surface system, but the comparison has not been quantified.
| that influences | future       | hydrologic | fluxes. |               | As a result, | fore-       |         |             |            |           |           |            |
| --------------- | ------------ | ---------- | ------- | ------------- | ------------ | ----------- | ------- | ----------- | ---------- | --------- | --------- | ---------- |
|                 |              |            |         |               |              | The balance | of      | these land  | surface    | feedbacks |           | toward the |
| casts depend    | to a greater | extent     | on      | soil moisture | conditions   |             |         |             |            |           |           |            |
|                 |              |            |         |               |              | negative    | implies | that absent | a strongly |           | anomalous | meteoro-   |
and predictability in future meteorological inputs to the logical forecast, current drought and flood conditions will
hydrologic system [Maurer and Lettenmaier, 2003]. evolvetowardclimatologicalaverages.
[3] Understanding sourcesofforecastskillhaslongbeena [5] The importance of land surface moisture to hydro-
| topic of | interest in the | study | of geophysical |     | systems, | and |     |     |     |     |     |     |
| -------- | --------------- | ----- | -------------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
logicpredictioniswellestablished[Day,1985;Maurerand
| examples | of relevant | theory | and research |     | are prevalent, | for          |       |      |             |       |          |     |
| -------- | ----------- | ------ | ------------ | --- | -------------- | ------------ | ----- | ---- | ----------- | ----- | -------- | --- |
|          |             |        |              |     |                | Lettenmaier, | 2003; | Berg | and Mulroy, | 2006; | Mahanama | et  |
al.,2008].Advancesinseasonalclimatepredictionoverthe
|             |          |                   |     |              |            | last two   | decades   | have | motivated         | interest | in  | improving    |
| ----------- | -------- | ----------------- | --- | ------------ | ---------- | ---------- | --------- | ---- | ----------------- | -------- | --- | ------------ |
| 1Department | of Civil | and Environmental |     | Engineering, | University | of         |           |      |                   |          |     |              |
|             |          |                   |     |              |            | hydrologic | forecasts | via  | the incorporation |          | of  | climate pre- |
Washington,Seattle,Washington,USA.
2Nowat3TIER,Inc.,Seattle,Washington,USA. dictions into operational hydrologic prediction approaches.
Theseasonallyandgeographicallyvaryinginfluenceofland
Copyright2008bytheAmericanGeophysicalUnion. surface initial conditions relative to climate forcings on
0094-8276/08/2008GL034648
L14401
|     |     |     |     |     |     |     |     |     |     |     |     | 1 of 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |

L14401 WOODAND LETTENMAIER: HYDROLOGIC PREDICTION UNCERTAINTY L14401
| hydrologic     | predictability |                   | dictate |     | limits,    | however, |               | to the |     |     |     |     |     |     |     |
| -------------- | -------------- | ----------------- | ------- | --- | ---------- | -------- | ------------- | ------ | --- | --- | --- | --- | --- | --- | --- |
| potential      | value          | of improvements   |         |     | in climate | forecast |               | skill. |     |     |     |     |     |     |     |
| We demonstrate |                | an ensemble-based |         |     | approach   |          | for exploring |        |     |     |     |     |     |     |     |
theselimitsandcharacterizingtherelativeimportanceofthe
| two sources | of            | predictability |         | in        | hydrologic |             | systems.      | We    |     |     |     |     |     |     |     |
| ----------- | ------------- | -------------- | ------- | --------- | ---------- | ----------- | ------------- | ----- | --- | --- | --- | --- | --- | --- | --- |
| examine     | two           | hydroclimatic  |         | settings, | one        | that        | has strongly  |       |     |     |     |     |     |     |     |
| seasonal    | precipitation |                | typical | of much   | of         | the western |               | U.S., |     |     |     |     |     |     |     |
| and one     | that          | has a          | more    | uniform   | seasonal   |             | precipitation |       |     |     |     |     |     |     |     |
regime.
| 2. ESP             | and         | ‘‘Reverse-ESP’’ |              |                       |             |                 |             |        |     |     |     |     |     |     |     |
| ------------------ | ----------- | --------------- | ------------ | --------------------- | ----------- | --------------- | ----------- | ------ | --- | --- | --- | --- | --- | --- | --- |
| [6] To             | evaluate    | the             | relative     | importance            |             | of              | hydrologic  |        |     |     |     |     |     |     |     |
| initial conditions |             | and             | climate      | forecast              |             | error as        | sources     | of     |     |     |     |     |     |     |     |
| seasonal           | runoff      | forecast        | uncertainty, |                       | we          | use             | a framework |        |     |     |     |     |     |     |     |
| that contrasts     |             | Ensemble        | Streamflow   |                       | Prediction  |                 | (ESP)[Day,  |        |     |     |     |     |     |     |     |
| 1985] as           | developed   |                 | at the       | U.S.                  | National    | Weather         | Service     |        |     |     |     |     |     |     |     |
| (NWS)              | with        | an approach     |              | that                  | we term     | ‘‘reverse-ESP’’ |             |        |     |     |     |     |     |     |     |
| (revESP).          | Traditional |                 | ESP          | uses a                | hydrologic  | model           |             | driven |     |     |     |     |     |     |     |
| by observed        |             | meteorological  |              | forcings              |             | up to           | the time    | of     |     |     |     |     |     |     |     |
| forecast           | to estimate |                 | what         | are (unrealistically) |             |                 | considered  |        |     |     |     |     |     |     |     |
| error-free         | land        | surface         | initial      | moisture              | conditions, |                 | and         | then   |     |     |     |     |     |     |     |
| produces           | ensemble    | forecasts       |              | by running            |             | the model       | into        | the    |     |     |     |     |     |     |     |
| future using       |             | model           | forcings     | (primarily            |             | precipitation   |             | and    |     |     |     |     |     |     |     |
| temperature)       | resampled   |                 | from         | historical            |             | meteorology.    |             | Thus   |     |     |     |     |     |     |     |
ESPrepresentsforecastuncertaintyduetoboundaryforcing
| uncertainties | only, | a   | shortcoming |     | addressed | by  | Wood | and |     |     |     |     |     |     |     |
| ------------- | ----- | --- | ----------- | --- | --------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
Schaake[2008]amongothers.Boundaryforcinguncertainty
| also may | be underestimated |     |     | if a | short | historical | record | is  |     |     |     |     |     |     |     |
| -------- | ----------------- | --- | --- | ---- | ----- | ---------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
usedtosupplyfutureforcings.ESPisappliedoperationally
| by the             | NWS | River | Forecast | Centers |     | and    | other | water   |     |     |     |     |     |     |     |
| ------------------ | --- | ----- | -------- | ------- | --- | ------ | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
| management-focused |     |       | groups   | in both | the | public | and   | private |     |     |     |     |     |     |     |
sectors.Climatepredictionscanbereadilyincorporatedinto
| seasonal-leadESPbyadjustinghistoricalforcings |     |         |          |        |        |     | toreflect   |     |     |     |     |     |     |     |     |
| --------------------------------------------- | --- | ------- | -------- | ------ | ------ | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
| an alternative                                |     | climate | forecast | [e.g., | Perica | et  | al., 2000]. | In  |     |     |     |     |     |     |     |
practice,uncertaintiesinsimulatedICsforESParereduced
| by adjusting | model   |          | spin-up | forcings | or        | state | variables | to  |     |     |     |     |     |     |     |
| ------------ | ------- | -------- | ------- | -------- | --------- | ----- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
| bring model  | outputs |          | into    | closer   | agreement | with  | observa-  |     |     |     |     |     |     |     |     |
| tions [Seo   | et al., | 2003].   |         |          |           |       |           |     |     |     |     |     |     |     |     |
| [7] The      | revESP  | approach |         | reverses | the       | ESP   | construct | by  |     |     |     |     |     |     |     |
drivingthemodelwithresampledmeteorologicalensembles
duringthespinupperiod(uptothedateofforecast)tocreate
| an ensemble |     | of ICs | that | are each | paired | with | observed |     |     |     |     |     |     |     |     |
| ----------- | --- | ------ | ---- | -------- | ------ | ---- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
(assumedperfect)meteorologyinthefutureperiod.Where- Figure 1. Schematic illustrating hydrologic state evolution
as ESP derives its skill from ICs and the ensemble spread duringspinupandforecastusing(a)ESPapproach,(b)reverse
| comes | from | boundary | forcing |     | uncertainty, |     | revESP | skill |     |     |     |     |     |     |     |
| ----- | ---- | -------- | ------- | --- | ------------ | --- | ------ | ----- | --- | --- | --- | --- | --- | --- | --- |
ESPapproach,and(c)climatology.
comesfromboundaryforcingsandtheensemblespreadfrom
ICuncertainty.JustasESP’sfutureforcingsreflectclimato-
| logical | variations, | climatological |     |     | variations | are | represented |     |     |     |     |     |     |     |     |
| ------- | ----------- | -------------- | --- | --- | ---------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
withobservations(e.g.,ofstreamflow),theresultingerrorfor
inrevESP’sICensemble,whichconsistsofhydrologicstates
|     |     |     |     |     |     |     |     |     | both revESP | and | ESP includes |     | model error. | The ESP | and |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | ------------ | --- | ------------ | ------- | --- |
forthesamedayoftheyearfromahistoricalperiod.These
revESPhindcastscanalsobeevaluatedagainstretrospective
| two constructs |     | are | illustrated | in  | Figure | 1, along |     | with a |                   |     |              |     |        |                  |     |
| -------------- | --- | --- | ----------- | --- | ------ | -------- | --- | ------ | ----------------- | --- | ------------ | --- | ------ | ---------------- | --- |
|                |     |     |             |     |        |          |     |        | model simulations |     | of hydrology |     | driven | by observations, | in  |
depictionofclimatologytogenerateboththeICsandfuture
|     |     |     |     |     |     |     |     |     | which case | the | forecast | errors are | related | solely to | future |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | -------- | ---------- | ------- | --------- | ------ |
conditionsasa‘‘forecast’’.Climatologylacksknowledgeof
climateuncertaintyandthepredictabilityissolelyrelatedto
| either ICs | or  | future | forcings, | and | serves | as  | a reference |     |     |     |     |     |     |     |     |
| ---------- | --- | ------ | --------- | --- | ------ | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
knowledgeofinitialmoisturestate.Wetakethelatterroute,
forecastforassessmentofpredictabilityESPandrevESP.
anduseretrospectivemodelsimulationsforcomparison.
[8] TherevESPispatentlyartificial:inareal-timeforecast
setting,thefutureforcingisnotknown,andtheclimatolog-
|            |            |                    |               |     |               |          |             |      | 3. Case   | Study      | Evaluation     |        |             |             |     |
| ---------- | ---------- | ------------------ | ------------- | --- | ------------- | -------- | ----------- | ---- | --------- | ---------- | -------------- | ------ | ----------- | ----------- | --- |
| ical range | of ICs     | almost             | certainly     |     | overestimates |          | uncertainty |      |           |            |                |        |             |             |     |
| about the  | true       | moisture           | states.       | ESP | and           | revESP   | are         | here |           |            |                |        |             |             |     |
|            |            |                    |               |     |               |          |             |      | [9] We    | illustrate | the ESP/revESP |        | uncertainty | attribution |     |
| intended   | to provide |                    | the endpoints |     | in a          | hindcast | diagnosis   |      |           |            |                |        |             |             |     |
|            |            |                    |               |     |               |          |             |      | framework | at two     | locations      | in the | western     | U.S. shown  | in  |
| framework. | If         | the hindcast-based |               |     | ensembles     | are      | compared    |      |           |            |                |        |             |             |     |
|            |            |                    |               |     |               |          |             | 2    | of 5      |            |                |        |             |             |     |

L14401 WOODAND LETTENMAIER: HYDROLOGIC PREDICTION UNCERTAINTY L14401
Figure 2. Mean observed precipitation (P) and simulated water balance variables – soil moisture (SM), snow water
equivalent (SWE), runoff (RO) and evaporation (E)—for the two study basins. Model SM is reduced by the lowest mean
monthly value so that the plotted values shown only the active range.
Figure S1: the upper Sacramento River drainage to Shasta GrandeRiverdrainageexhibitsasimilarsnowaccumulation
Reservoir in northern California, and the Rio Grande River andmeltcycledrivenbywinterprecipitation,butalsoreceives
drainage upstream of Lobatos, Colorado (basin average summer precipitation that produces a minor runoff response
elevations of 1,475 and 2,870 meters, and drainage areas before the low streamflow period in the winter. The four
of 16,430 and 11,930 km2, respectively).1 The Variable initializationdatesfortheforecastscapturemarkedlydifferent
Infiltration Capacity hydrologic model [Liang et al., 1994] hydrologicconditionsandfutureclimateexpectations.
wasimplementedatadailytimestepasdescribedbyWood [11] To quantify predictability for the forecasts, we use a
et al. [2005], to which the reader is referred for details of ratioof variances framework [Collins andAllen,2002] that
model calibration, data sources and the generation of the compares the mean squared error (MSE) from each of the
retrospective forecast dataset that is used in the analysis two ensemble forecast approaches with the MSE resulting
presented here. In brief, the hindcast data set provides four whenclimatologyisusedasanensembleprediction, which
ESPandrevESPforecastensemblesperyear,fortheperiod is equivalent to the climatological variance. To specify the
1979–1999, with initialization dates on the 25th day of errorandpredictabilitymetrics,leth (t)bethehydrologic
sm
January,April,JulyandOctober,eachofleadapproximate- forecastvalue(e.g.,streamflow,soilmoisture)atleadtimet
ly6months.Eachforecastensemblecontained21members frominitial hydrologicstatesandboundarymeteorological
drawn from the period 1979–1999. forcingm.ICsarethehydrologicstatesforthesamedayof
[10] The observed precipitation and simulated monthly yearfromaperiodofSyears.Meteorologicalforcingsarein
hydrologic water balances of the two study basins are thiscasethedailytemperatureandprecipitationmodelinput
shown in Figure 2. The Shasta Reservoir drainage receives sequences from a period of M historical years, where the
precipitation predominantly in the winter months, most of startofeachsequencebeginsonthedayofyearoftheICs.
which is stored in the soil column and as snow water [12] Omitting the functional dependence on time (both
equivalent(SWE),andisdepletedasrunoffandevaporation leadtimeandinitializationdayoftheyear)fromsubsequent
duringthespringandsummer.Thelowestrunoffoccursinthe formulations, the mean squared error of ESP, the future
late summer and early fall (note, runoff is approximately meteorological condition ensemble forecast, is
equivalent to streamflow because channel routing lags are
minimal at a monthly time step for small basins). The Rio E½ESP(cid:2)¼ 1 X S " 1 X M ðh (cid:4)h Þ2 # ; ð1Þ
S M sm ss
s¼1 m¼1
1Auxiliary materials are available in the HTML. doi:10.1029/
2008GL034648.
3 of 5

L14401 WOODAND LETTENMAIER: HYDROLOGIC PREDICTION UNCERTAINTY L14401
Figure3. Theratiosofmeansquarederror(MSE)oftheESPandrevESP6-monthleadforecastensemblestoMSEfrom
using a climatological sample as a forecast, for two basins and for four starting dates.
the forecast error of revESP, the initial condition ensemble year, and implies that any hydrologic forecast skill must
forecast is come from knowledge of future climate.
[15] In contrast, for the Rio Grande River, and the same
E½revESP(cid:2)¼ M 1 X M " S 1 X S ðh sm (cid:4)h mm Þ2 # ; ð2Þ ( r l e a d t u e c O es ct t o h b e e f r o ) r f e o c r a e s c t a v st ar d i a a t n e c , e k f n o o r w u l p ed to ge fo o u f r I m Cs on (E th S s P , ) w g h r e e r a e t a ly s
m¼1 s¼1 knowledge of future forcings (revESP) has a much smaller
contribution to forecast skill for equivalent leads; and the
and the error of the na¨ıve climatology (Clim) forecast is
signals swap relative importance for leads 5 and 6 months.
Thisresultseemscounter-intuitive,giventhatSWEandsoil
" #
E½C lim(cid:2)¼ 1 X S 1 X S ðh (cid:4)h Þ2 : ð3Þ moisture are also relatively depleted in the basin at the
S S tt ss forecast initialization time (Figure 2). A number of points
s¼1 t¼1
are relevant. The late summer precipitation regime (not
present in the Shasta drainage) results in substantial varia-
[13] WhentheratiooftheMSEofeitherforecastensem-
tions in soil moisture, which then influence late fall and
ble to the MSE of the climatology is less [greater] than 1,
winter runoff. Also, the snow accumulation season begins
the forecast is more [less] skillful than a climatological
earlierthanintheShastaReservoirdrainage,withtheresult
forecast. Ratios greater than 1 arise from combinations of
that flows during the forecast period are mostly influenced
theICswithforcingensemblesthatproduceawiderrangeof
by soil moisture rather than by late fall and winter precip-
hydrologic responses than are present in the simulated
itation. Although late fall and winter runoff is a small
climatology.Theratioapproacheszeroforaperfectforecast.
fraction of spring snowmelt runoff, hence of lesser impor-
tance to water resources, significant forecast skill may be
4. Results attainablefromknowingICs(e.g.,ESP)forflowsintheRio
Grande drainage for this period.
[14] The ratios of MSE for ESP/Clim and revESP/Clim
for streamflow forecasts from the four initiation dates and
[16] The subsequent three forecasts in the Shasta Reser-
voir drainage show the increasing importance of knowing
for all monthly forecast lead times are plotted for both
ICs and decreasing importance of future climate prediction
locations in Figure 3. For the late October ESP forecast at
to hydrologic prediction skill, which is a result of the
the Shasta Reservoir location, the MSE at all lead times is
progressive accumulation of moisture in the soil and snow-
close to the climatology ensemble MSE, whereas the
pack and (for the late May and August forecasts) the onset
revESP forecast (known future meteorology with climato-
of the dry summer period. By October, for both late May
logical IC spread) leads to a nearly perfect hydrologic
and August forecasts, the contribution of ICs is gone, and
forecast.Thisresultisconsistentwiththedepletedmoisture
the effect of fall precipitation variability in determining
states(seeSWEandsoilmoistureinFigure2)atthistimeof
4 of 5

L14401 WOODAND LETTENMAIER: HYDROLOGIC PREDICTION UNCERTAINTY L14401
hydrologicresponsebecomespronounced,leadingtonearly semble Prediction Experiment (HEPEX) [Schaake et al.,
zero forecast variance given known future forcings 2007] are re-evaluating ensemble hydrologic prediction
(revESP). The January, April and August forecasts in the approaches to address IC and climate forecast related
RioGrandeRiver,incontrast,showanalternatinginfluence uncertainties. A central tenet of HEPEX is the requirement
of ICs versus climate forcings. Knowledge of late January that real-time forecasts be accompanied by hindcasts pro-
ICs (ESP) becomes less important than knowledge of duced via consistent methods. This article underscores the
climate during the transitional months from a baseflow importance of such hindcasts to quantification and attribu-
regime to a snowmelt regime (February to April), when tion of hydrologic prediction skill.
climatevariationdeterminesthetimingofmelt.Forthelate
April forecast start date, knowledge of ICs is again very [20] Acknowledgments. Weacknowledgethehelpfulsuggestionsof
important, as the strong melt-based generation of stream- FrankWeber,SarithMahanamaandoneanonymousreviewer.Thisarticle
wassupportedby3TIER,Inc.andbygrantstotheUniversityofWashington
| flow is  | underway. | Toward |               | the end | of the  | summer, | as   |                              |     |     |                          |     |     |     |
| -------- | --------- | ------ | ------------- | ------- | ------- | ------- | ---- | ---------------------------- | --- | --- | ------------------------ | --- | --- | --- |
|          |           |        |               |         |         |         |      | underNASAAgreementNNX06AE34G |     |     | andNOAACooperativeAgree- |     |     |     |
| snowmelt | effects   | wane,  | precipitation |         | regains | control | over |                              |     |     |                          |     |     |     |
mentsNAOAR50AR4310015andNA07OAR4310458.
| the hydrologic |     | response, | and | consequently |     | the | revESP |     |     |     |     |     |     |     |
| -------------- | --- | --------- | --- | ------------ | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
References
| forecast | again | provides | the | greater | reduction | in  | forecast |     |     |     |     |     |     |     |
| -------- | ----- | -------- | --- | ------- | --------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
error. Berg, A. A., and K. A. Mulroy (2006), Streamflow predictability in the
Saskatchewan/NelsonRiverbasingivenmacroscaleestimatesofthein-
itialsoilmoisturestatus,Hydrol.Sci.,51,642–654.
5. Discussion and Conclusions Collins,M.,andM.R.Allen(2002),Assessingtherelativerolesofinitial
andboundaryconditionsininterannualtodecadalclimatepredictability,
| [17] The | contrasting |     | results | of ESP | and | revESP | across |     |     |     |     |     |     |     |
| -------- | ----------- | --- | ------- | ------ | --- | ------ | ------ | --- | --- | --- | --- | --- | --- | --- |
J.Clim.,15,3104–3109,doi:10.1175/1520-0442(2002)015.
differentseasonsandlocationsindicatethelargevariationin Day, G. N. (1985), Extended streamflow forecasting using NWSRFS,
J.WaterResour.Plann.Manage.,111,157–170.
theinfluenceoferrorsininitialconditionsandtheinfluence
Gustafsson,N.,E.Kallen,andS.Thorsteinsson(1998),Sensitivityoffore-
of climate forecast skill on hydrologic prediction. In the cast errorstoinitialand lateralboundaryconditions,Tellus,Ser.A,50,
| Shasta Reservoir |     | drainage, |     | knowledge | of  | ICs | provides | 167–185. |     |     |     |     |     |     |
| ---------------- | --- | --------- | --- | --------- | --- | --- | -------- | -------- | --- | --- | --- | --- | --- | --- |
streamflow prediction skill for up to 5 months during the Koster,R. D.,and M. J.Suarez(2004), Suggestionsin theobservational
|     |     |     |     |     |     |     |     | record of | land–atmosphere | feedback | operating | at seasonal | time | scales, |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------------- | -------- | --------- | ----------- | ---- | ------- |
transitionfromthewettothedryseason,whereasduringthe
J.Hydrometeorol.,5,567–572.
reversetransition,climateforecastinformationiscritical.In Liang,X.,D.P.Lettenmaier,E.F.Wood,andS.J.Burges(1994),Asimple
hydrologicallybasedmodeloflandsurfacewaterandenergyfluxesfor
| the Rio Grande |     | River drainage, |     | two regimes |     | control | hydro- |     |     |     |     |     |     |     |
| -------------- | --- | --------------- | --- | ----------- | --- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- |
GSMs,J.Geophys.Res.,99,14,415–14,428.
| logic persistence. |     | The first | is  | a baseflow | regime | in  | winter, |     |     |     |     |     |     |     |
| ------------------ | --- | --------- | --- | ---------- | ------ | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
Lorenz,E.N.(1975),ClimatePredictability.ThePhysicalBasisofClimate
andthesecondisameltregimeinspring.Duringthewinter/
Modeling,WMOGARPPubl.Ser.,16,132–136.
spring transition, IC knowledge is more important than Mahanama,S.P.P.,R.D.Koster,R.H.Reichle,andL.Zubair(2008),The
roleofsoilmoistureinitializationinsubseasonalandseasonalstreamflow
climate information,asintheShastaReservoirinflowcase.
predictability:AcasestudyinSriLanka,Adv.WaterResour.,doi:10.1016/
The periods during which IC predictability dominates are j.advwatres.2008.06.004,inpress.
shorter than in California, however, because they are Maurer, E. P., and D. P. Lettenmaier (2003), Predictability of seasonal
followed by greater temporal variability in the climate- runoff in the Mississippi River basin, J. Geophys. Res., 108(D16),
8607,doi:10.1029/2002JD002555.
| runoff relationship |     | caused | in  | part the | late summer |     | precipi- |                  |     |                                               |     |     |     |     |
| ------------------- | --- | ------ | --- | -------- | ----------- | --- | -------- | ---------------- | --- | --------------------------------------------- | --- | --- | --- | --- |
|                     |     |        |     |          |             |     |          | NationalResearch |     | Council(1999),HydrologicScience:Prioritiesfor |     |     |     | the |
tation. The ratios of errors for each ensemble are indicative U.S. Global Change Research Program: An Initial Assessment, Natl.
Acad.Press,Washington,D.C.
ofthefractionalcontributionoftheunknownfeatureofthat
|     |     |     |     |     |     |     |     | Pagano, T., | D. Garen, | and D. Sorooshian | (2004), | Evaluation | of  | official |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --------- | ----------------- | ------- | ---------- | --- | -------- |
ensembletoforecasterrors.Forexample,theratioofnearly
|     |     |     |     |     |     |     |     | western | US seasonal | water supply | outlooks, | 1922–2002, | J. Hydrome- |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ----------- | ------------ | --------- | ---------- | ----------- | --- |
1fortheOctoberESPsshowthatfutureclimateuncertainty
teorol.,5,896–909.
almostcompletely controlsfutureflowforecastuncertainty. Perica,S.,J.C.Schaake,andD.-J.Seo(2000),Hydrologicapplicationof
globalensembleprecipitationforecasts,paperpresentedatConferenceon
[18] Whiletheseresultswillcomeasnosurprisetothose
Hydrology,Am.Meteorol.Soc.,LongBeach,Calif.
engaged in the practice of hydrologic prediction, they have Schaake,J.C.,T.M.Hamill,R.Buizza,andM.Clark(2007),HEPEX:The
important implications for hydrologic predictability that HydrologicalEnsemblePredictionExperiment,Bull.Am.Meteorol.Soc.,
| have not | generally | been | recognized. |     | Common |     | practices | 88,1541–1547. |     |     |     |     |     |     |
| -------- | --------- | ---- | ----------- | --- | ------ | --- | --------- | ------------- | --- | --- | --- | --- | --- | --- |
Seo,D.J.,V.Koren,andN.Cajina(2003),Real-timevariationalassimila-
| such as | aggregating | climate |     | forecast | assessments |     | across |     |     |     |     |     |     |     |
| ------- | ----------- | ------- | --- | -------- | ----------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
tionofhydrologicandhydrometeorologicaldataintooperationalhydro-
space and/or up to a season in the assessment of forecast logicforecasting,J.Hydrometeorol.,4,627–641.
|            |           |     |         |                |     |             |     | Shukla, J. | (1981), | Dynamical predictability |     | of monthly | means, J. | Atmos. |
| ---------- | --------- | --- | ------- | -------------- | --- | ----------- | --- | ---------- | ------- | ------------------------ | --- | ---------- | --------- | ------ |
| skill, for | instance, | may | obscure | the forecasts’ |     | performance |     |            |         |                          |     |            |           |        |
Sci.,38,2547–2572.
| at the scales | of  | spatial | and temporal |     | variability | that | matter |          |         |                       |            |        |               |     |
| ------------- | --- | ------- | ------------ | --- | ----------- | ---- | ------ | -------- | ------- | --------------------- | ---------- | ------ | ------------- | --- |
|               |     |         |              |     |             |      |        | Wood, A. | W., and | J. C. Schaake (2008), | Correcting | errors | in streamflow |     |
forhydrologicorotherenduses.TheESP/revESPconstruct
forecastensemblemeanandspread,J.Hydrometeorol.,9,132–148.
helps determine the tradeoff between improved ICs (e.g., Wood, A. W., A. Kumar, and D. P. Lettenmaier (2005), A retrospective
|     |     |     |     |     |     |     |     | assessment | of National | Centers for | Environmental |     | Prediction | climate |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ----------- | ----------- | ------------- | --- | ---------- | ------- |
vialanddataassimilation)versusimprovedclimateforecast
|     |     |     |     |     |     |     |     | model–based | ensemble | hydrologic | forecasting | in  | the western | United |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | -------- | ---------- | ----------- | --- | ----------- | ------ |
accuracy. States,J.Geophys.Res.,110,D04105,doi:10.1029/2004JD004508.
| [19] Our                                               | results | suggest | that | the | emphasis | placed | by  |                                                                                                                                                                   |     |     |     |     |     |     |
| ------------------------------------------------------ | ------- | ------- | ---- | --- | -------- | ------ | --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
| hydrologicforecastersonobtainingbetterinformationabout |         |         |      |     |          |        |     | (cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4)(cid:4) |     |     |     |     |     |     |
future climate versus initial conditions should vary during D.P.Lettenmaier,DepartmentofCivilandEnvironmentalEngineering,
UniversityofWashington,Seattle,WA98195-2700,USA.
theyearandbyforecastleadtime,yetcommonlyusedESP- A. W. Wood, 3TIER, Inc., Seattle, WA 98121, USA. (awood@
| type frameworks      |     | lack        | a mechanism |         | for representing |     | IC  | 3tiergroup.com) |     |     |     |     |     |     |
| -------------------- | --- | ----------- | ----------- | ------- | ---------------- | --- | --- | --------------- | --- | --- | --- | --- | --- | --- |
| errors. Fortunately, |     | initiatives |             | such as | the Hydrologic   |     | En- |                 |     |     |     |     |     |     |
|                      |     |             |             |         |                  |     |     | 5 of 5          |     |     |     |     |     |     |