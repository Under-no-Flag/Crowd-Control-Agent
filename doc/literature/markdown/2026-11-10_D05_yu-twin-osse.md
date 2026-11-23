OceanSci.,15,1801–1814,2019
https://doi.org/10.5194/os-15-1801-2019
©Author(s)2019.Thisworkisdistributedunder
theCreativeCommonsAttribution4.0License.
Evaluation of nonidentical versus identical twin approaches for
observation impact assessments: an ensemble-Kalman-filter-based
ocean assimilation application for the Gulf of Mexico
LiuqianYu1,2,KatjaFennel1,BinWang1,ArnaudLaurent1,KeithR.Thompson1,andLynnK.Shay3
1DepartmentofOceanography,DalhousieUniversity,Halifax,NovaScotia,Canada
2DepartmentofMathematics,TheHongKongUniversityofScienceandTechnology,HongKong,China
3RosenstielSchoolofMarineandAtmosphericScience,UniversityofMiami,Miami,Florida,USA
Correspondence:LiuqianYu(liuqianyu@ust.hk)
Received:9July2019–Discussionstarted:6August2019
Revised:29October2019–Accepted:24November2019–Published:20December2019
Abstract.Assessmentsofoceandataassimilation(DA)sys- DAapplicationsatbothregionalandglobalscaleshavebeen
temsandobservingsystemdesignexperimentstypicallyrely developedinsupportofoceanhindcasts,nowcasts,andfore-
onidenticalornonidenticaltwinexperiments.Theidentical casts(see,e.g.,recentreviewsinMooreetal.,2019andFen-
twinapproachhasbeenrecognizedasyieldingbiasedimpact neletal.,2019).Necessarily,thecredibilityofaDAsystem
assessmentsinatmosphericpredictions,buttheseshortcom- demands rigorous validation. It is straightforward to assess
ings are not sufficiently appreciated for oceanic DA appli- the assimilation impact (i.e., the differences between ocean
cations. Here we present the first direct comparison of the stateestimatesfromamodelrunwithandwithoutassimila-
nonidentical and identical twin approaches in an ocean DA tion),wherebyabetterfitofthemodelstatetoobservations
application. We assess the assimilation impact for both ap- following assimilation might be considered positive. But in
proachesinaDAsystemfortheGulfofMexicothatusesthe practice,thevalueofsuchanassessmentislimitedbecause
ensembleKalmanfilter.Ourcomparisonsshowthat,despite iteitherdoesnotconsiderindependentobservations(i.e.,ob-
areasonableerrorgrowthrateinbothapproaches,theiden- servationsthathavenotbeenassimilatedintothesystem)or
ticaltwinproducesabiasedskillassessment,overestimating has to reduce the quantity of the data used for assimilation
the improvement from assimilating sea surface height and whenreservingsomeforindependentassessment.
sea surface temperature observations while underestimating Analternativeassessmentapproachistoconducttwinex-
the value of assimilating temperature and salinity profiles. periments(e.g.,Andersonetal.,1996;Halliwelletal.,2014).
Suchbiasescanleadtoanundervaluationofsomeobserving Theessentialstepsofatwinexperimentareto(1)predefine
assets (in this case profilers) and thus a misguided distribu- asimulationasthe“truth”,(2)samplesyntheticobservations
tionofobservingsysteminvestments. fromthistruth,(3)assimilatetheseobservationsintoadiffer-
entsimulationreferredtoastheforecastrun,and(4)assess
the skill of this assimilative run against a non-assimilative
(“free”) run using independent observations sampled from
1 Introduction thetruth.Ifthechosentruthandforecastrunsarefromsame
model implementation but with perturbed initial, forcing or
Ocean data assimilation (DA), i.e., the incorporation of ob- boundaryconditions,themethodisreferredtoasthe“iden-
servations into ocean models to obtain the best possible es- tical twin” approach. If two different model types are used,
timate of the ocean state, has become standard practice for werefertothemethodasthe“nonidenticaltwin”approach.
improving the accuracy of model predictions and reanaly- We note that the intermediate approach in which the same
ses.Benefitingfromtherapidexpansionofoceanobserving model type is employed but with sufficiently different con-
platforms and advances in computing power, various ocean
PublishedbyCopernicusPublicationsonbehalfoftheEuropeanGeosciencesUnion.

1802 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
figurations(e.g.,differentphysicalparameterizationsand/or the subsurface circulation is also important. Utilizing twin
spatialresolution)isconventionallytermedthefraternaltwin experiments, we aim to examine the assimilation impact on
(Halliwelletal.,2014).InadditiontovalidatingDAsystems, thesubsurfacecirculation.
twin experiments are used for observing system simulation Towardthisobjectiveweimplementanadvancedensem-
experiments (OSSEs) that evaluate the impact of different bleDAtechnique,theensembleKalmanfilter(EnKF),fora
oceanobservingsystemdesignsonpredictiveskill(e.g.,Oke high-resolution(horizontalresolutionof5km)modelcover-
andO’Kane,2011;Halliwelletal.,2015,2017).Ideally,the ingtheentireGOM.TheEnKFutilizesflow-dependentback-
truthandforecastsimulationsinthetwinsystemusedforthe grounderrorcovariancesincontrasttothetime-invariantco-
OSSEshouldbefromtwodifferentmodels;i.e.,theyshould variance in optimal-interpolation- (OI) or variational-based
benonidenticaltwins. DAsystemsthathavepreviouslybeenusedintheGOM(e.g.,
The identical twin approach has been more commonly CounillonandBertino,2009a,b;Jacobsetal.,2014).Byrig-
usedinoceanicDAapplications(e.g.,CounillonandBertino, orously assessing the skill of the EnKF-based assimilative
2009b; Simon and Bertino, 2009; Srinivasan et al., 2011; model (with an emphasis on the subsurface fields) through
Songetal,2016a;Yuetal.,2018a)althoughitiswellknown nonidenticalandidenticaltwinexperimentsandOSSEs,we
from atmospheric OSSEs that this approach provides bi- demonstratehowtheidenticaltwinapproachyieldsmislead-
asedimpactassessmentswhentheerrorgrowthratebetween ingconclusionsinthispracticalapplication.Wealsoaddress
the truth and forecast runs is insufficient (e.g., Arnold and whetheranimprovedskillinreproducingthesurfacedynam-
Dey,1986;Atlas,1997;HoffmanandAtlas,2016).Thisfact icsoftheLCandassociatededdiestranslatesintoimproved
is not yet sufficiently recognized in applications of ocean skillinsimulatingthesubsurfacecirculation.
OSSEs and skill assessments of oceanic DA systems (Hal-
liwelletal.,2014).Toavoidthepotentialbiasinimpactas-
sessmentsassociatedwithidenticaltwinexperiments,Halli- 2 Modeldescriptionandexperimentalsetup
welletal.(2014)proposedapplyingacriterionthathaslong
been used in realistic atmospheric OSSEs. They suggested 2.1 Physicalmodel
thatthemodelfortheforecastrunshouldbeconfigureddif-
ferentlyenoughfromthatforthetruthrunsothattherateof The model is configured using the Regional Ocean Mod-
error growth between them has the same magnitude as that elling System (Haidvogel et al., 2008; ROMS, http://
between state-of-the-art ocean models and the true ocean. myroms.org, last access: 16 June 2016) for the GOM
They also suggested comparing the assimilation impact in (Fig.1a).Ithasahorizontalresolutionof5kmand36terrain-
thetwinframeworkwiththatinarealisticconfiguration;ifa followingverticallayerswithhigherresolutionnearthesur-
similarimpactisobtainedinbothtwinandrealisticconfigu- face and bottom. Vertical turbulent mixing is parameter-
rations,thetwinDAframeworkcanbeconsideredappropri- ized using the Mellor and Yamada (1982) level 2.5 closure
ateforassessingassimilationimpactandconductingOSSEs. scheme, and bottom friction is specified using a quadratic
Fraternal OSSEs have proven instructive for evaluating the drag formulation. The model utilizes a 3rd-order accurate,
assimilation impact of different observing platforms in the non-oscillatory advection scheme for tracers (HSIMT; Wu
Gulf of Mexico (Halliwell et al., 2015) and North Atlantic and Zhu, 2010), which is mass-conservative and positive–
(Halliwelletal.,2017). definite with low dissipation and no overshooting, and it is
However,adirectcomparisonoffraternalornonidentical forcedwiththeatmosphericforcingfieldsfromtheEuropean
andidenticaltwinapproacheshasnotyetbeenconductedfor Centre for Medium-Range Weather Forecasts (ECMWF)
anoceanapplicationtothebestofourknowledge.Motivated (https://apps.ecmwf.int/datasets/,lastaccess:15April2018).
bythis,weuseanoceanDAsystemfortheGulfofMexico River input is prescribed as in Xue et al. (2013), with daily
(GOM) to compare and contrast the nonidentical and iden- runoff from the US Geological Survey for rivers inside the
tical twin approaches in an assimilation impact assessment. USandlong-termclimatologicalestimatesforriversinMex-
The rationale for choosing the GOM as our test bed is that icoandCuba.Themodelisone-waynestedinsidethe1/12◦
the nondeterministic aspects of the circulation in the GOM, data-assimilative global Hybrid Coordinate Ocean Model
including the northward penetration of Loop Current (LC) (HYCOM) (Chassignet et al., 2009). Tidal forcing is ne-
intrusionsandtheassociatededdyshedding,requireDAfor glectedbecausetidesaresmallintheGOM.
accurately hindcasting and forecasting the circulation. The Previous studies have highlighted two important aspects
need for accurate nowcasts and predictions was particularly formodelskillintheGOM:asufficientlyhighhorizontalres-
acute during the 2010 Deepwater Horizon (DwH) oil spill. olutionforrepresentingthemesoscaledynamics(e.g.,Chas-
PreviousdataassimilationapplicationsintheGOMhavefo- signetetal.,2005)andanaccuraterepresentationoftheLC
cusedprimarilyonimprovementsofthesurfacecurrentfields inflowthroughtheStraitsofYucatán(e.g.,Oeyetal.,2003).
observablefromsatellitesordriftersbutdidnotexaminethe Ourmodelmeetsthetworequirements.The5kmhorizontal
assimilation impact on subsurface flow fields. As the DwH resolution is sufficient to resolve mesoscale processes (the
oil spill has shown, knowledge of model skill in simulating baroclinicRossbyradiusis30to40kminthecentralGOM;
OceanSci.,15,1801–1814,2019 www.ocean-sci.net/15/1801/2019/

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1803
Figure1.Modeldomainandbathymetry.TheredstardenotesthelocationoftheDwHoilrig.(a)Samplingschemefortwinexperiments
N2andI2.Thesymbolsrepresentstationswheretemperature(circles)andsalinity(magentadiamonds)profileswerecollectedbyShayet
al.(2011),withdeeptemperatureorsalinityprofiles(downto1000m)markedasfilledcirclesormagentadiamondsandshallowtemperature
profiles(downto400m)asopencircles.(b)SamplingschemeforN3andI3.Thedotsrepresentstationswheretemperatureandsalinity
profilesextendingto1000mofdepthweresampledfromthe“truth”run.
see Oey et al., 2005), and our ROMS model is nested in a requires perturbing observations to obtain an analysis error
data-assimilativeHYCOMmodelthatsimulatesanaccurate covariance consistent with that given by the Kalman filter,
structure of the LC and its eddies. Initial model–data com- the DEnKF updates the ensemble mean using the analysis
parisonsshowedthatthemodelhasskillinstatisticallysim- in Eq. (1) and ensemble anomalies with the same equation
ulating the main features of the LC intrusion, with a slight buthalftheKalmangainKwithoutperturbingobservations;
overestimationofitsnorthwardpenetrationduringthesimu- it is hence termed “deterministic”. Details on the DEnKF
lationperiod(Yu,2018). derivation and implementation can be found in Sakov and
Oke(2008).
2.2 Experimentalframework
2.2.1 Nonidenticaltwinexperiments
| The deterministic | formulation | of the          | EnKF (DEnKF),   | first |                 |      |              |     |           |              |     |
| ----------------- | ----------- | --------------- | --------------- | ----- | --------------- | ---- | ------------ | --- | --------- | ------------ | --- |
| introduced        | by Sakov    | and Oke (2008), | was implemented | in    |                 |      |              |     |           |              |     |
|                   |             |                 |                 |       | In nonidentical | twin | experiments, |     | the truth | is generated | by  |
theGOMmodel.TheDEnKFhasbeensuccessfullyusedin
interpolatingthedailyoutputsofthe1/12◦data-assimilative
| previous | ocean assimilation | applications | (e.g., Simon | et al., |     |     |     |     |     |     |     |
| -------- | ------------------ | ------------ | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |
2015; Jones et al., 2016; Yu et al., 2018a). The algorithm global HYCOM (Chassignet et al., 2009) onto the ROMS
consists of sequential forecast and analysis steps, wherein model grid. Synthetic observations are sampled from the
themodelensembleispropagatedforwardintimeduringthe truth, including sea surface height (SSH), sea surface tem-
|          |                  |                |              |       | perature (SST), | and | temperature |     | and salinity | profiles. | Typi- |
| -------- | ---------------- | -------------- | ------------ | ----- | --------------- | --- | ----------- | --- | ------------ | --------- | ----- |
| forecast | step and updated | with available | observations | using |                 |     |             |     |              |           |       |
theKalmanfilteranalysisequationduringtheanalysisstep. calGaussianobservationerrorsofN(0,2cm)forSSH,N(0,
Theanalysisequationisgivenas 0.3◦C)fortemperature(bothSSTandtemperatureprofiles),
N(0,
|     |     |     |     |     | and | 0.01) for | salinity | are | added to | the sampled | data. |
| --- | --- | --- | --- | --- | --- | --------- | -------- | --- | -------- | ----------- | ----- |
(cid:16) (cid:17)
xa=xf+K d−Hxf , (1) SSH and SST are sampled weekly at every fifth horizontal
|     |     |     |     |     | grid point | to yield | a spatial | resolution |     | of ∼1/4◦ | as such |
| --- | --- | --- | --- | --- | ---------- | -------- | --------- | ---------- | --- | -------- | ------- |
where x is the n×1 model state estimate vector (n is the an assimilation time window or spatial resolution has been
|     |     |     |     |     | adopted in | previous | realistic | DA  | applications | (e.g., | weekly |
| --- | --- | --- | --- | --- | ---------- | -------- | --------- | --- | ------------ | ------ | ------ |
numberofmodelstatevariablesatallgridpoints),thesuper-
griddedproductofSSHusedinMooreetal.,2011,andSong
| scripts a | and f represent | the analysis | and the forecast | esti- |     |     |     |     |     |     |     |
| --------- | --------------- | ------------ | ---------------- | ----- | --- | --- | --- | --- | --- | --- | --- |
mates,respectively,d isthem×1vectorofobservations(m et al., 2016b; weekly gridded product of SST in Hoteit et
|     |     |     |     |     | al., 2013). | SSH in | regions | shallower | than | 300m is not | used |
| --- | --- | --- | --- | --- | ----------- | ------ | ------- | --------- | ---- | ----------- | ---- |
isthenumberofavailableobservations),Histhelinearm×n
measurementoperatormappingthemodelstateontotheob- forassimilationbecausedynamicsinshelfareaswherewind
servations,andKisthen×mKalmangainmatrixgivenas and buoyancy forcing dominate could substantially deviate
|     |     |     |     |     | from the | geostrophic | state, | weakening |     | the correlation | be- |
| --- | --- | --- | --- | --- | -------- | ----------- | ------ | --------- | --- | --------------- | --- |
−1.
K=PfHT(HPfHT +R) (2) tween SSH and subsurface temperature and salinity fields.
ForSST,onlyregionsshallowerthan10mareexcluded.Im-
Pfisthen×nforecasterrorcovariancematrix(approximated
portantlywhenpreparingthesyntheticSSHobservations,the
by the forecast ensemble), R is the m×m observation er- meandynamictopography(MDT)oftheHYCOMtruthrun
ror covariance, and T denotes the matrix transpose. Differ- hadtoberemovedfromthesampledSSHdata,andtheMDT
ent from the traditional EnKF (Burgers et al., 1998), which oftheROMSmodelhadtobeadded.TheMDTsoftheHY-
| www.ocean-sci.net/15/1801/2019/ |     |     |     |     |     |     |     | OceanSci.,15,1801–1814,2019 |     |     |     |
| ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |

1804 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
COM and ROMS models were obtained by averaging their less of observation type) are assimilated simultaneously in
respectivedailySSHoutputsfrom2010to2016. onesinglestep.Afterthelastassimilationstepon3Septem-
Temperature and salinity profiles were sampled with two ber 2010, the ensemble is run without any data assimila-
differentsamplingschemes(seelocationsinFig.1a,b).The tion for 4 more weeks. Three assimilation experiments (re-
firstschemeadoptsthesamplingdatesandlocationsusedin ferred to as N1, N2, and N3) are conducted. N1 assimi-
thesurveydescribedinShayetal.(2011).Thekeyfeatures latesweeklySSHandSST,whileN2andN3assimilatethe
of this scheme are that the sampling is centered on the LC temperatureandsalinityprofilesfollowingthetwosampling
region,themajority(363outof472)oftemperatureprofiles schemesdescribedearlier(Fig.1a,b)inadditiontoSSHand
are limited to the upper 400m, and very few (34) salinity SST.Model–datamisfitisquantifiedbycomputingthemean
profileswerecollected.Inthesecondscheme,coveragewas absolute deviations (MADs), i.e., the average of the abso-
extendedsuchthattemperatureandsalinityprofilesaresam- lute deviations, of model simulations from the truth for the
pled simultaneously over the entire central GOM down to open gulf (defined as regions deeper than 300m). That is,
| 1000mofdepthon23insteadof9dates.                     |     |     |     |     |     |     |     |      | N                       |                        |     |     |     |
| ---------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ---- | ----------------------- | ---------------------- | --- | --- | --- |
|                                                      |     |     |     |     |     |     |     | MAD= | 1 (cid:80)|model −truth | |,wherei=1,...,NandNis |     |     |     |
|                                                      |     |     |     |     |     |     |     |      | i                       | i                      |     |     |     |
| Anon-assimilativerun,subsequentlyreferredtoasthefree |     |     |     |     |     |     |     |      | N                       |                        |     |     |     |
i=1
run,isinitializedon1April2010fromtheglobalHYCOM thenumberofdatapairs.Forensembleassimilationruns,the
andcomparedwiththedata-assimilativerunstoevaluatethe forecastensemblemeanatassimilationstepsisusedforcal-
| impactoftheassimilation. |     |     |     |     |     |     |     | culatingtheMAD. |     |     |     |     |     |
| ------------------------ | --- | --- | --- | --- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- |
IntheDAexperiments,20-memberensemblesarestarted
|                |            |                    |      |         |             |              |     | 2.2.2 Identicaltwinexperiments |     |     |     |     |     |
| -------------- | ---------- | ------------------ | ---- | ------- | ----------- | ------------ | --- | ------------------------------ | --- | --- | --- | --- | --- |
| from different |            | initial conditions |      | and     | forced      | by perturbed |     |                                |     |     |     |     |     |
| boundary       | conditions | and                | wind | fields. | The initial | conditions   |     |                                |     |     |     |     |     |
were created by using three-dimensional (3-D) fields from The identical twin experiments have a similar setup as the
|             |     |         |        |       |        |          |     | nonidentical | twin experiments |     | except | that the | truth is not |
| ----------- | --- | ------- | ------ | ----- | ------ | -------- | --- | ------------ | ---------------- | --- | ------ | -------- | ------------ |
| daily HYCOM |     | outputs | within | a 20d | window | centered | on  |              |                  |     |        |          |              |
the initialization date of 1 April 2010. The boundary con- takenfromHYCOMbutgeneratedfromaROMSsimulation
|         |                |     |             |        |        |                |       | that differs   | from the free | run only | in its    | initial | and bound-    |
| ------- | -------------- | --- | ----------- | ------ | ------ | -------------- | ----- | -------------- | ------------- | -------- | --------- | ------- | ------------- |
| ditions | were generated |     | by applying |        | a time | lag of         | up to |                |               |          |           |         |               |
|         |                |     |             |        |        |                |       | ary conditions | and wind      | forcing. | The truth | run     | is started on |
| ±10d to | the boundary   |     | condition   | (i.e., | the    | first member’s |       |                |               |          |           |         |               |
boundary conditions are 10d ahead) following Counillon 1April2010fromaninitialstatefromanearlierROMSsim-
|     |     |     |     |     |     |     |     | ulation and | is forced with | boundary | conditions |     | that are lag- |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | -------------- | -------- | ---------- | --- | ------------- |
andBertino(2009b).Theperturbedwindfieldswerecreated
by first conducting an empirical orthogonal function (EOF) gingbehindthoseofthefreerunby14dandwindfieldsre-
constructedfromthefirst10EOFsoftherealisticECMWF
| decomposition |     | of the wind | field  | and        | then | adding perturba- |        |             |                |              |     |         |             |
| ------------- | --- | ----------- | ------ | ---------- | ---- | ---------------- | ------ | ----------- | -------------- | ------------ | --- | ------- | ----------- |
|               |     |             |        |            |      |                  |        | wind. Since | the same model | architecture |     | is used | in the free |
| tions from    | the | mixture     | of the | first four | EOF  | modes            | to the |             |                |              |     |         |             |
wind field, whereby the four perturbation modes were mul- andtruthrunsfortheidenticaltwin,thereisnoneedtocor-
rectMDTwhensamplingSSHobservations.
tipliedwithzero-meanunit-variancerandomnumbersanda
scalefactorof0.5similartoThackeretal.(2012)andLiet Similar to the nonidentical twin setup, three assimilation
|     |     |     |     |     |     |     |     | experiments | are conducted | in the | identical | twin | framework |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ------------- | ------ | --------- | ---- | --------- |
al.(2016).
(I1,I2,andI3)thatassimilatethesamecombinationsofob-
| We used | an  | ensemble | of  | 20 as | it was | the largest | size |     |     |     |     |     |     |
| ------- | --- | -------- | --- | ----- | ------ | ----------- | ---- | --- | --- | --- | --- | --- | --- |
feasible given the computing resources available to us and servationsasinN1,N2,andN3.
foundthistoworkwellinourapplication.Thesameensem-
| ble size   | has also | been used | in     | previous       | studies | (e.g.,       | Hu et |           |     |     |     |     |     |
| ---------- | -------- | --------- | ------ | -------------- | ------- | ------------ | ----- | --------- | --- | --- | --- | --- | --- |
|            |          |           |        |                |         |              |       | 3 Results |     |     |     |     |     |
| al., 2012; | Mattern  | et al.,   | 2013). | Distance-based |         | localization |       |           |     |     |     |     |     |
with an influence radius of 50km was applied as described 3.1 Assessmentofthenonidenticalandidenticaltwin
| in Evensen | (2003) | to prevent |     | the potential |     | negative | effects |     |     |     |     |     |     |
| ---------- | ------ | ---------- | --- | ------------- | --- | -------- | ------- | --- | --- | --- | --- | --- | --- |
experimentsetup
| of spurious | correlations |     | between | distant | grid | points. | An in- |     |     |     |     |     |     |
| ----------- | ------------ | --- | ------- | ------- | ---- | ------- | ------ | --- | --- | --- | --- | --- | --- |
flationfactorof1.05wasappliedtotheensembleanomalies, Wefirstexaminethecredibilityofthenonidenticalandiden-
inflatingtheensemblespreadarounditsmeanateveryassim- ticaltwinsetupsbycomparingtheerrorgrowthratesinSSH
ilationstepasintroducedbyAndersonandAnderson(1999). between the free run and the truth for both twins (Fig. 2).
This accounts for the potential underestimation of the fore- Thenonidenticaltwinhasaslightlyhighererrorgrowthrate
|     |     |     |     |     |     |     |     | (0.048cmd−1) |     |     |     | (0.040cmd−1), |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- | ------------- | --- |
cast error covariance due to the small ensemble size. The than the identical twin but
choiceoflocalizationradiusandinflationfactorisbasedon bothareofasimilarmagnitudeasthatbetweenthefreerun
initialtestsandtakesintoaccountthefactthatthebaroclinic andrealobservations(0.042cmd−1).Thismeetstherequire-
RossbyradiusinthecentralGOMis30to40km(Oeyetal., mentsuggestedbyHalliwelletal.(2014)thattheerrorsbe-
2005)toavoidchoosingalocalizationradiusvaluethatistoo tweenthefreerunandthetruthshouldgrowatasimilarrate
| small. |     |     |     |     |     |     |     | aserrorsthatdevelopbetweenstate-of-the-artoceanmodels |     |     |     |     |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | ----------------------------------------------------- | --- | --- | --- | --- | --- |
Observations are assimilated weekly from 2 April to andthetrueocean.ThecomparisoninFig.3alsoshowsthat
3September2010,updatingthe3-Dtemperatureandsalinity differencesbetweenthetruthandfreerunsinSSHandsub-
fields. On each assimilation date, the observations (regard- surfacesalinityfieldsareobviousandqualitativelycompara-
| OceanSci.,15,1801–1814,2019 |     |     |     |     |     |     |     |     |     | www.ocean-sci.net/15/1801/2019/ |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- |

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1805
Figure 2. Time series of MAD error (cm) averaged over the open gulf (excluding shelf regions shallower than 300m) for the free run
SSH relative to the SSH from the satellite observation (black dashed line), the “truth” in the nonidentical (red) and identical (blue) twin
experiments,respectively.Thecorrespondingcoloredsolidlinesarelinearregressionsofthetimeseries,whereintheslopevaluesrepresent
| therespectiveMADerrorgrowthrate(cmd |     |     | −1). |     |
| ----------------------------------- | --- | --- | ---- | --- |
Figure3.Seasurfaceheight(SSH,cm)andtransectofsalinity(S)on28May2010.Panels(a)and(d)arefromHYCOMandusedasthe
“truth”inthenonidenticaltwinexperiments.Panels(b)and(e)arefromROMSandusedasthetruthinidenticaltwinexperiments.Panels(c)
and(f)arefromthefreeROMSrun.ThegraycontourintheSSHmapsmarksthebathymetricdepthof300m,andthereddashedlineshows
thepositionofthetransectinpanels(d)–(f).
blebetweenthenonidenticalandidenticaltwinexperiments. ferencesbetweenthefreeandtruthrunsfortheassimilation
| This satisfies | the other | requirements  | suggested in Halliwell   | methodtocorrect. |
| -------------- | --------- | ------------- | ------------------------ | ---------------- |
| et al. (2014), | namely    | that the free | run is able to reproduce |                  |
themainfeaturesofthesimulatedphenomenon(i.e.,theLC
intrusion)withsomerealismandthattherearesufficientdif-
www.ocean-sci.net/15/1801/2019/ OceanSci.,15,1801–1814,2019

1806 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
Figure4.TimeseriesofMADaveragedovertheopengulf(excludingshelfregionsshallowerthan300m)for(a)SSH(cm),(b)temperature
◦ −1)fromthefreerunandnonidenticaltwinruns.TheMADsofallphysicalvariablesexcept
(T, ),(c)salinity(S),and(d)velocity(U,ms
SSHwereaveragedovertheentirewatercolumn.Blackdashedlinesin(a),(b),and(c)denotethevaluesofobservationerrors.Grayvertical
linesindicatetheassimilationsteps.Thegrayareamarksthe4-weekperiodwithoutdataassimilation.
3.2 Impactofassimilationinnonidenticaltwin themostsignificantreductionsintheLCregion(Fig.5).The
experiments reductioninsalinityMADisrelativelysmallinN1butlarger
|     |     |     |     |     |     |     |     | inN3 forwhichadditionaltemperature |     |     | andsalinityprofiles |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------------------------------- | --- | --- | ------------------- | --- |
areassimilated(Fig.6).IncontrasttoSSH,temperature,and
TemporallyandspatiallyaveragedMADsbetweenthenon-
|           |          |              |     |           |     |          |          | velocity,   | the biggest impact | of assimilation | on the salinity    |     |
| --------- | -------- | ------------ | --- | --------- | --- | -------- | -------- | ----------- | ------------------ | --------------- | ------------------ | --- |
| identical | twin     | assimilation |     | runs and  | the | free run | are sum- |             |                    |                 |                    |     |
|           |          |              |     |           |     |          |          | field is on | the shelf where    | salinity is     | more variable than | in  |
| marized   | in Table | 1 (temporal  |     | evolution | is  | shown in | Fig. 4). |             |                    |                 |                    |     |
theopengulfbecauseofriverinputs.
| Assimilating | SSH | and | SST | in N1 | significantly | reduces | the |     |     |     |     |     |
| ------------ | --- | --- | --- | ----- | ------------- | ------- | --- | --- | --- | --- | --- | --- |
Vertically,thereductionsofspatiallyandtemporallyaver-
| MADs of | SSH | (by 51%) | as  | well as | temperature |     | (by 29%) |     |     |     |     |     |
| ------- | --- | -------- | --- | ------- | ----------- | --- | -------- | --- | --- | --- | --- | --- |
agedMADextendtonearly900mofdepthfortemperature
| and velocity | fields | (by | 25%), | and | it slightly | reduces | the |              |          |                    |                 |     |
| ------------ | ------ | --- | ----- | --- | ----------- | ------- | --- | ------------ | -------- | ------------------ | --------------- | --- |
|              |        |     |       |     |             |         |     | and velocity | and 500m | for salinity (Fig. | 7). The maximum |     |
MADsinsalinity(by11%)(Table1).Afterthelastassimi- reductionsinMADamountto0.6◦fortemperatureat200m,
| lation step, | MADs | remain | low | for | at least | 4 weeks | (Fig. 4). |                                    |     |     |                    |     |
| ------------ | ---- | ------ | --- | --- | -------- | ------- | --------- | ---------------------------------- | --- | --- | ------------------ | --- |
|              |      |        |     |     |          |         |           | 0.12forsurfacesalinity,and0.07ms−1 |     |     | forsurfacevelocity |     |
Assimilatingadditionaltemperatureandsalinityprofiles(in
(Fig.7).AssimilatingtemperatureandsalinityprofilesinN3
N2andN3)furtherbenefitstemperatureandespeciallysalin-
leadstogreaterreductionsoftemperatureandsalinityMAD,
| ity fields, | in particular |     | in N3 | for which | the | salinity | MAD is |     |     |     |     |     |
| ----------- | ------------- | --- | ----- | --------- | --- | -------- | ------ | --- | --- | --- | --- | --- |
primarilyintheupper300m,comparedtoN1.
reducedby23%,buthasalmostnoeffectonSSHandveloc-
|     |     |     |     |     |     |     |     | Next, | we assess the | impact of assimilation | on subsurface |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | ------------- | ---------------------- | ------------- | --- |
ityMAD.
temperatureandsalinityfields(Fig.8).The“true”spatialdis-
| In N1 | the MAD | in  | the | SSH, temperature, |     | and | velocity |     |     |     |     |     |
| ----- | ------- | --- | --- | ----------------- | --- | --- | -------- | --- | --- | --- | --- | --- |
tributionofmeantemperatureandsalinityat400mofdepth
| components                  | is  | reduced | for | almost | the entire | domain, | with |     |     |                                 |     |     |
| --------------------------- | --- | ------- | --- | ------ | ---------- | ------- | ---- | --- | --- | ------------------------------- | --- | --- |
| OceanSci.,15,1801–1814,2019 |     |         |     |        |            |         |      |     |     | www.ocean-sci.net/15/1801/2019/ |     |     |

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1807
Figure5.Thedifferenceinphysicalvariabletime-averaged(dailysnapshotsfrom1Aprilto1October)MADbetweennonidenticaltwinN1
andthefreerun.MADsoftemperatureandvelocitywereaveragedovertheentirewatercolumn.Negativevalues(coldcolors)correspond
toadecreaseinMADcomparedtothefreerun,whereaspositivevalues(warmcolors)correspondtoanincrease.Thegraycontourmarks
thebathymetricdepthof300m.
Figure6.Thedifferenceinphysicalvariabletime-andwater-column-averaged(dailysnapshotsfrom1Aprilto1October)MADbetween
nonidenticaltwinN3andthefreerun.Negativevalues(coldcolors)correspondtoadecreaseinMADcomparedtothefreerun,whereas
positivevalues(warmcolors)correspondtoanincrease.Thegraycontourmarksthebathymetricdepthof300m.
in August shows only a weak northward intrusion of warm truthshowsalimitednortheastwardextensionoftheLCwith
andsaltyLCwaterandadetachedanticycloniceddy.Com- twoeddiesshedding(Fig.9d).Asalreadymentionedabove,
pared to the truth, the free run overestimates the northward thefreerunoverestimatesthenorthwardextensionandsim-
extensionoftheLC(depictedbythe12◦ isothermand35.5 ulates a more energetic detached anticyclonic eddy that has
isohaline),andthedetachededdyismisaligned.Assimilation propagatedfurtherwest(Fig.9e).AssimilationinN1brings
corrects the extension and angle of the LC and the position the simulated shape, strength, and location of the LC and
of the eddy, significantly reducing the averaged MAD error LC eddies closer to the truth with an overall MAD reduc-
by47%and31%fortemperatureandsalinity,respectively, tion of ∼45% compared to the free run (Fig. 9f). A closer
intheN1runand52%and46%forthoseintheN3run. lookattheLCintrusionregion(Fig.9g,h,i)andthewestern
Lastly,weexaminetheassimilationimpactonsubsurface (Fig.9a,b,c)andnorthernshelfbreaks(Fig.9j,k,l)shows
circulation in a comparison of August mean circulation at that the greatest improvement in subsurface circulation is
400m of depth for the nonidentical twin runs (Fig. 9). The in the open gulf and LC region where mesoscale processes
www.ocean-sci.net/15/1801/2019/ OceanSci.,15,1801–1814,2019

1808 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
Table 1. Mean absolute deviation (MAD) from the “truth” of physical variables for free and data assimilation runs in nonidentical twin
andidenticalexperiments.TheMADswereaveragedoverallgridcellsexcludingtheshelves(definedbywaterdepths<300m)anddaily
snapshotsfrom1Aprilto1October2010.Atassimilationstepstheforecastensemblemeanwasusedforthecalculation.Thepercentage
changerelativetothefreerunispresentedinparentheses.
|     |     |     |     | SSH(cm) |     | T ( | ◦ ) |     | S   | U (ms | −1) |     |     |
| --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
Nonidenticaltwin
|     | Free              |     |     |           | 11  | 0.72       |            |     | 0.15       |     | 0.21 |     |     |
| --- | ----------------- | --- | --- | --------- | --- | ---------- | ---------- | --- | ---------- | --- | ---- | --- | --- |
|     | N1(satelliteonly) |     |     | 5.3(−51%) |     | 0.51(−29%) | 0.13(−11%) |     | 0.16(−25%) |     |      |     |     |
N2(satelliteandscheme1) 5.3(−52%) 0.50(−30%) 0.13(−13%) 0.16(−25%)
|     |     |     |     | 5.4(−51%) |     | 0.48(−33%) | 0.11(−23%) |     | 0.16(−26%) |     |     |     |     |
| --- | --- | --- | --- | --------- | --- | ---------- | ---------- | --- | ---------- | --- | --- | --- | --- |
N3(satelliteandscheme2)
Identicaltwin
|     | Free |     |     |           | 10  | 0.58       |             | 0.093 |            |     | 0.20 |     |     |
| --- | ---- | --- | --- | --------- | --- | ---------- | ----------- | ----- | ---------- | --- | ---- | --- | --- |
|     |      |     |     | 4.2(−59%) |     | 0.32(−45%) | 0.073(−21%) |       | 0.11(−46%) |     |      |     |     |
I1(satelliteonly)
I2(satelliteandscheme1) 4.1(−60%) 0.31(−47%) 0.072(−23%) 0.11(−47%)
I3(satelliteandscheme2) 4.4(−57%) 0.29(−50%) 0.068(−27%) 0.11(−46%)
|     |     |     |     |     |     | 11%, and | 25%,         | respectively, |             | in the | nonidentical |     | twin N1    |
| --- | --- | --- | --- | --- | --- | -------- | ------------ | ------------- | ----------- | ------ | ------------ | --- | ---------- |
|     |     |     |     |     |     | (Table   | 1). However, |               | the benefit | of     | assimilating |     | additional |
temperatureandsalinityprofilesinI2andI3fortemperature
|     |     |     |     |     |     | and salinity | fields | in  | the identical | twin | framework |     | is much |
| --- | --- | --- | --- | --- | --- | ------------ | ------ | --- | ------------- | ---- | --------- | --- | ------- |
smallerthaninthenonidenticaltwin(Table1).
|     |     |     |     |     |     | With         | respect      | to the          | simulated   | subsurface |         | circulation,    | the       |
| --- | --- | --- | --- | --- | --- | ------------ | ------------ | --------------- | ----------- | ---------- | ------- | --------------- | --------- |
|     |     |     |     |     |     | improvement  |              | by assimilating |             | SSH        | and SST | is              | also much |
|     |     |     |     |     |     | greater      | in identical | twin            | I1          | (Fig. 10)  | than    | in nonidentical |           |
|     |     |     |     |     |     |              |              |                 |             |            | ∼67%    |                 | ∼45%.     |
|     |     |     |     |     |     | twin N1,     | with         | a MAD           | reduction   | of         |         | versus          |           |
|     |     |     |     |     |     | In addition, | a            | remarkable      | improvement |            | in      | subsurface      | circu-    |
lationfollowingassimilationinI1isobservednotonlyinthe
| Figure 7. Profiles | of MAD averaged | over | the open | gulf | (exclud- |     |     |     |     |     |     |     |     |
| ------------------ | --------------- | ---- | -------- | ---- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
ing shelf regions shallower than 300m) and daily snapshots from LCintrusionregion(MADreductionof∼69%)butalsoon
|                      |              |             |     | ◦      |          | the shelves | (∼55% |     | and ∼63%, | respectively, |     | on  | the west- |
| -------------------- | ------------ | ----------- | --- | ------ | -------- | ----------- | ----- | --- | --------- | ------------- | --- | --- | --------- |
| 1 April to 1 October | 2010 for (a) | temperature | (T, | ), (b) | salinity |             |       |     |           |               |     |     |           |
−1)fromthefreerunandthenoniden-
(S),and(c)velocity(U,ms ernandnorthernshelves),includingtheregionneartheDwH
| ticaltwinruns.                                  |           |           |       |         |       | spillsite(Fig.10). |     |     |     |     |     |     |     |
| ----------------------------------------------- | --------- | --------- | ----- | ------- | ----- | ------------------ | --- | --- | --- | --- | --- | --- | --- |
| dominate(MADreductionof∼57%),whereastheimprove- |           |           |       |         |       | 4 Discussion       |     |     |     |     |     |     |     |
| ment in circulation                             | is weaker | along the | shelf | regions | where |                    |     |     |     |     |     |     |     |
submesoscale processes are important and the influences of WeimplementedtheEnKFtechniqueinahigh-resolutionre-
theopenocean,bathymetry,andlocalwindandriverforcing gionalmodelfortheGOM.Theskillofthisdata-assimilative
coexist(MADreductionsof∼25%and∼42%onthewest- system was assessed through a series of nonidentical and
ernandnorthernshelf,respectively).Specifically,thesmall- identical twin experiments assimilating data from different
scalecurrentssurroundingthespillsiteobservedinthetruth observing system configurations. The differences between
|     |     |     |     |     |     | the two | approaches | have | important |     | implications | for | observ- |
| --- | --- | --- | --- | --- | --- | ------- | ---------- | ---- | --------- | --- | ------------ | --- | ------- |
(i.e.,thestronganticycloniceddytotheeastofthespillsite
andcycloniceddytoitssouthwest)arenotsatisfactorilyrep- ingsystemdesignstudies.
resented in either the free run or N1. The results of N2 and ConsistentwithpreviousassimilationstudiesintheGOM
N3areverysimilartoN1. (e.g., Wang et al., 2003; Counillon and Bertino, 2009b;
|     |     |     |     |     |     | Hoteit | et al., | 2013), | our nonidentical |     | and | identical | twin ex- |
| --- | --- | --- | --- | --- | --- | ------ | ------- | ------ | ---------------- | --- | --- | --------- | -------- |
perimentsbothshowthatassimilatingaltimetrydatacancon-
3.3 Assimilationimpactinidenticalversus
nonidenticaltwins strainarangeoflarge-scaletomesoscalefeaturessuchasthe
|     |     |     |     |     |     | LC and | associated | eddies. | The | warmer | and | more | saline LC |
| --- | --- | --- | --- | --- | --- | ------ | ---------- | ------- | --- | ------ | --- | ---- | --------- |
AssimilatingSSHandSSTinidenticaltwinI1leadstoeven anditseddieshaveatemperatureandsalinitysignaturethat
largererrorreductionsthaninthenonidenticaltwinN1,with isdistinctfromtheso-calledGulfCommonWaterandhavea
domain-averaged MAD reductions in temperature of 45%, clearsignalofelevatedSSH.TheassimilationofSSHusing
salinityof21%,andvelocityfieldsof46%relativeto29%, the multivariate EnKF can therefore adjust temperature and
| OceanSci.,15,1801–1814,2019 |     |     |     |     |     |     |     |     | www.ocean-sci.net/15/1801/2019/ |     |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- |

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1809
Figure 8. August mean (a, b, c, d) temperature (T, ◦ ) and (e, f, g, h) salinity (S) at 400m from the “truth”, free, N1, and N3 run in
◦
nonidenticaltwinexperiments.ThewhitedotdenotesthelocationoftheDeepwaterHorizonoilrig.Thecontoursmarkthe12 isothermand
35.5isohaline,respectively;theblackcontoursdenotetheisothermorisohalineforthetruth,whileredcontoursdenotethosefortheactual
simulationineachpanel.Thehorizontaldomain-averagedMADandbiasvaluesat400mforeachexperimentrelativetothetrutharealso
presentedintherespectivepanels.
salinity profiles based on the SSH information. The assimi- profiles(experimentN2)onlyslightlyimprovessalinity;the
lationofSSHandSSTsubstantiallycorrectsthesubsurface inclusionofsalinityprofiles(experimentN3)ismoreeffec-
temperature,salinity,andvelocityfieldsfromthesurfaceto tiveinimprovingsalinity.Thishighlightsthevalueofassim-
depthsofupto900m,withclearimprovementsintheloca- ilatingsalinityprofilestoconstrainmodelsalinityfields.The
tionandintensityoftheLCandLCeddies. importanceofsalinitymeasurementshasalsobeenreported
The nonidentical twin experiments show that salinity is in the realistic DA configuration by Halliwell et al. (2015).
less constrained than temperature when assimilating only However, such additional benefits of assimilating tempera-
SSH and SST. The assimilation of additional temperature ture and salinity profiles for model-simulated temperature
www.ocean-sci.net/15/1801/2019/ OceanSci.,15,1801–1814,2019

1810 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
Figure9.Augustmeanvelocityat400minthe(a,d,g,j)“truth”,(b,e,h,k)free,and(c,f,i,l)N1runinnonidenticaltwinexperiments.
Panelsinthefirst,third,andfourthcolumnsarezoomedintothewesternshelf,centralgulf,andnorthernshelf,respectively.Thewhitedot
denotesthelocationoftheDwHoilrig,andgraycontoursmarkthebathymetricdepthsof300,1000,2000,and3000m,respectively.
Figure10.Augustmeanvelocityat400minthe(a,d,g,j)“truth”,(b,e,h,k)free,and(c,f,i,l)I1runinidenticaltwinexperiments.Panels
inthefirst,third,andfourthcolumnsarezoomedintothewesternshelf,centralgulf,andnorthernshelf,respectively.Thewhitedotdenotes
thelocationoftheDwHoilrig,andgraycontoursmarkthebathymetricdepthsof300,1000,2000,and3000m,respectively.
and salinity fields are not observed in the identical twin ex- between the truth and forecast model runs, making it easier
periments, which already yield much greater improvements to correct the subsurface model fields by assimilating SSH
when assimilating SSH and SST alone. It follows that the and SST alone. This close agreement of subsurface fields
additional information content in the subsurface observa- between the forecast model and truth necessarily reduces
tions(i.e.,profiles)withintheidenticaltwinsystemismuch theadditionalinformationcontentofsubsurfaceobservations
smaller than that for the nonidentical twin. We attribute duringassimilation.
this to the lack of intrinsic difference in the identical twin Another major difference between the nonidentical and
(e.g., physical model parameterizations, spatial resolution) identical twin approaches lies in the assimilation impact
OceanSci.,15,1801–1814,2019 www.ocean-sci.net/15/1801/2019/

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1811
on subsurface circulation. In the nonidentical twin experi- imentisfoundtobeverysimilartothatinarealisticassimi-
ments, assimilating satellite altimetry effectively constrains lationconfigurationpresentedinYu(2018).Thus,ourdirect
thelarge-scaletomesoscalestructuresontheorderof100km comparisonsofanidenticalversusnonidenticaltwinnotonly
that dominate the deep GOM. The improved circulation in lendsupporttotherecommendationofusingthenonidentical
the deep GOM has a positive but relatively limited impact overtheidenticaltwinapproach,butalsohintthatassessing
on the circulation near the DwH spill site, which is located error growth in just one ocean property is insufficient. Ad-
in the transition zone between the open gulf (where the cir- ditional criteria, such as a comparative assessment of skill
culation is dominated by the mesoscale LC and its eddies) betweentwinandrealisticassimilationconfigurationsasde-
andtheshelf(wherecurrentsarelargelydrivenbywindand scribedinHalliwelletal.(2014),areneededtoobtainamore
density forcing). The assimilation of SSH, SST, and addi- credibleimpactassessmentfromthetwinframework.
| tional temperature |          | and         | salinity   | profiles | (the    | spatial | distance    |               |     |     |     |     |     |     |
| ------------------ | -------- | ----------- | ---------- | -------- | ------- | ------- | ----------- | ------------- | --- | --- | --- | --- | --- | --- |
| between            | profiles | in the      | experiment |          | N3 is   | ∼70km)  | in our      |               |     |     |     |     |     |     |
| nonidentical       | twin     | experiments |            | provides | limited |         | constraints | 5 Conclusions |     |     |     |     |     |     |
onthesmall-scalecirculationfeaturesinthisregion.Thisis
Wepresentedadirectcomparisonofnonidenticalandidenti-
consistentwithWangetal.(2003),whofoundthatassimilat-
caltwinapproachesforassessingdataassimilationimpactin
ingSSHandSSTcouldnotaccuratelyresolvesmaller-scale
anEnKF-basedoceanDAsystemfortheGulfofMexico.To
| eddies in | the DeSoto |     | Canyon | region | near | the DwH | site. It |     |     |     |     |     |     |     |
| --------- | ---------- | --- | ------ | ------ | ---- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- |
thebestofourknowledge,thisisthefirstdirectcomparison
| has been | suggested | previously |     | that | higher-resolution |     | local- |     |     |     |     |     |     |     |
| -------- | --------- | ---------- | --- | ---- | ----------------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
ofnonidenticalandidenticaltwinapproachesforanoceanic
izedobservations(Linetal.,2007;Jacobsetal.,2014;Car-
DAsystemandfirstdemonstrationofhowtheidenticaltwin
| rier et al., | 2014; | Berta | et al., | 2015; | Muscarella | et  | al., 2015) |          |           |            |             |     |              |     |
| ------------ | ----- | ----- | ------- | ----- | ---------- | --- | ---------- | -------- | --------- | ---------- | ----------- | --- | ------------ | --- |
|              |       |       |         |       |            |     |            | approach | can yield | misleading | assessments |     | in practice. | Our |
andevenfinermodelresolution(<5km;Ledwelletal.,2016)
comparisonsshowthattheidenticaltwinapproachoveresti-
| are needed | to  | better constrain |     | these | submesoscale |     | features. |     |     |     |     |     |     |     |
| ---------- | --- | ---------------- | --- | ----- | ------------ | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
matestheimprovementinmodelskillresultingfromassim-
| In contrast | to  | the nonidentical |     | twin, | the | identical | twin I1, |             |     |                |     |                |     |          |
| ----------- | --- | ---------------- | --- | ----- | --- | --------- | -------- | ----------- | --- | -------------- | --- | -------------- | --- | -------- |
|             |     |                  |     |       |     |           |          | ilating SSH | and | SST, including | for | the subsurface |     | circula- |
whichassimilatesonlySSHandSST,yieldsremarkableim-
tion,whileunderestimatingthevalueofadditionalinforma-
provementsnotonlyinthemesoscalecirculationdominating
tionfromtemperatureandsalinityprofiles.Inthecontextof
| the open | GOM | but also | the | smaller-scale | processes |     | prevail- |     |     |     |     |     |     |     |
| -------- | --- | -------- | --- | ------------- | --------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
observingsystemdesign,suchbiasedassessmentsareprob-
ingalongtheshelfbreaks,includingtheDeSotoCanyonre-
lematicandcanleadtomisguideddecisionsonbalancingin-
gionwherethespillsiteislocated.Thisislargelybecausein
|               |      |        |     |           |       |            |        | vestments | between | different | observing | assets. | We  | conclude |
| ------------- | ---- | ------ | --- | --------- | ----- | ---------- | ------ | --------- | ------- | --------- | --------- | ------- | --- | -------- |
| the identical | twin | setup, | the | intrinsic | model | structures | (e.g., |           |         |           |           |         |     |          |
thatskillassessmentsandOSSEsfromidenticaltwinexper-
| subgrid-scale | parameterizations, |     |     | horizontal |     | and vertical | res- |     |     |     |     |     |     |     |
| ------------- | ------------------ | --- | --- | ---------- | --- | ------------ | ---- | --- | --- | --- | --- | --- | --- | --- |
imentsshouldbeavoidedor,atleast,regardedwithcaution.
| olution) | for the        | truth | and forecast   |     | model     | runs are | identical  |           |              |      |          |         |         |       |
| -------- | -------------- | ----- | -------------- | --- | --------- | -------- | ---------- | --------- | ------------ | ---- | -------- | ------- | ------- | ----- |
|          |                |       |                |     |           |          |            | While the | nonidentical | twin | approach | is more | robust, | ques- |
| so that  | an improvement |       | in large-scale |     | processes |          | due to the |           |              |      |          |         |         |       |
tionsremainabouthowtobestchooseacredibleframework.
assimilationofSSHandSSTcanreadilytranslatetoanim-
Inourcase,therateoferrorgrowthinSSHaloneappearsto
provementinthesimulatedsubgrid-scaleprocesses.
havebeenaninsufficientcriterion.
| These | results | provide | two | examples | of  | how the | identical |     |     |     |     |     |     |     |
| ----- | ------- | ------- | --- | -------- | --- | ------- | --------- | --- | --- | --- | --- | --- | --- | --- |
twinapproachyieldsmisleadingimpactassessments:(1)the
improvementinsubsurfacefieldsresultingfromassimilating
|         |     |                   |     |     |         |       |          | Codeanddataavailability. |                       | The | ROMS       | model | code    | can be ac-  |
| ------- | --- | ----------------- | --- | --- | ------- | ----- | -------- | ------------------------ | --------------------- | --- | ---------- | ----- | ------- | ----------- |
| SSH and | SST | is overestimated, |     | and | (2) the | value | of addi- |                          |                       |     |            |       |         |             |
|         |     |                   |     |     |         |       |          | cessed at                | http://www.myroms.com |     | (Haidvogel |       | et al., | 2008) (last |
tionalprofilesisunderestimated.Undervaluingtheinforma- access: 16 June 2016). ROMS data assimilation model out-
tionprovidedbyaclassofobservationalassetsisparticularly puts are publicly available through the Gulf of Mexico Re-
troublesomeinthecontextofOSSEs.Whilethisissueiswell
|     |     |     |     |     |     |     |     | search Initiative |     | Information | & Data | Cooperative | (GRIIDC) | at  |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ----------- | ------ | ----------- | -------- | --- |
known in the context of atmospheric OSSEs (e.g., Arnold https://doi.org/10.7266/n7-zc10-mz49(Yuetal.,2018b).HYCOM
andDey,1986;Atlas,1997;HoffmanandAtlas,2016),itis data can be downloaded at http://tds.hycom.org/thredds/catalog.
notyetsufficientlyrecognizedforoceanOSSEsandskillas- html(Chassignetetal.,2009)(lastaccess:9July2019).
sessmentsofoceanicDAsystems.TheHalliwelletal.(2014)
| set of design |        | criteria    | and evaluation |               | procedures |                  | for ocean |                      |             |                                    |     |               |     |           |
| ------------- | ------ | ----------- | -------------- | ------------- | ---------- | ---------------- | --------- | -------------------- | ----------- | ---------------------------------- | --- | ------------- | --- | --------- |
|               |        |             |                |               |            |                  |           | Authorcontributions. |             | LYandKFconceivedthestudy.LYcarried |     |               |     |           |
| OSSEs         | serves | as guidance |                | for designing |            | twin experiments |           |                      |             |                                    |     |               |     |           |
|               |        |             |                |               |            |                  |           | out themodel         | simulations | andanalysis.                       |     | BW assistedin |     | preparing |
foradata-assimilativesystem.Theirmaincriteriaincludethe
following:(1)therateoferrorgrowthbetweensimulatedand theHYCOMdataandvalidatingthefreemodelrun.AL,KRT,and
LKSprovidedinputstothemodelsetupanddataassimilationtech-
observedstatesmustbesimilarbetweenthetwinframework
niques.LYandKFdiscussedtheresultsandwrotethepaperwith
andreality,and(2)theassimilationimpactinthetwinframe-
contributionsfromallcoauthors.
workshouldbecomparabletothatofarealisticconfiguration
| assimilating | actual | observations. |     | We  | found | a similar | rate of |     |     |     |     |     |     |     |
| ------------ | ------ | ------------- | --- | --- | ----- | --------- | ------- | --- | --- | --- | --- | --- | --- | --- |
errorgrowthinSSHinbothtwinexperimentsandinreality,
andtheimpactofassimilationinthenonidenticaltwinexper-
| www.ocean-sci.net/15/1801/2019/ |     |     |     |     |     |     |     |     |     |     | OceanSci.,15,1801–1814,2019 |     |     |     |
| ------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------------- | --- | --- | --- |

1812 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
Competinginterests. Theauthorsdeclarethattheyhavenoconflict pp. 87–100), American Geophysical Union, Washington, DC,
| ofinterest. |     |     |     |     |     |     | 2005.       |        |           |        |          |        |           |     |
| ----------- | --- | --- | --- | --- | --- | --- | ----------- | ------ | --------- | ------ | -------- | ------ | --------- | --- |
|             |     |     |     |     |     |     | Chassignet, | E. P., | Hurlburt, | H. E., | Metzger, | E. J., | Smedstad, | O., |
Cummings,J.,Halliwell,G.,Bleck,R.,Baraille,R.,Wallcraft,A.
Acknowledgements. Data are publicly available through the Gulf J.,Lozano,C.,Tolman,H.L.,Srinivasan,A.,Hankin,S.,Cornil-
of Mexico Research Initiative Information & Data Cooperative lon,P.,Weisberg,R.,Barth,A.,He,R.,Werner,F.,andWilkin,
(GRIIDC) at https://data.gulfresearchinitiative.org/data/R5.x275. J.: US GODAE: Global ocean prediction with the HYbrid Co-
|          |               |             |        |         |             |     | ordinate | Ocean | Model | (HYCOM), | Oceanography, |     | 22, | 64–75, |
| -------- | ------------- | ----------- | ------ | ------- | ----------- | --- | -------- | ----- | ----- | -------- | ------------- | --- | --- | ------ |
| 000:0009 | (last access: | 18 December | 2019). | Liuqian | Yu acknowl- |     |          |       |       |          |               |     |     |        |
https://doi.org/10.5670/oceanog.2009.39,2009.
edgessupportfromtheNovaScotiaGraduateFellowshipprogram.
Theauthorswouldliketothanktwoanonymousrefereesfortheir Counillon, F. and Bertino, L.: Ensemble Optimal Interpolation:
constructivecomments. MultivariatepropertiesintheGulfofMexico,TellusA,61,296–
308,https://doi.org/10.1111/j.1600-0870.2008.00383.x,2009a.
Counillon,F.andBertino,L.:High-resolutionensembleforecasting
fortheGulfofMexicoeddiesandfronts,OceanDynam.,59,83–
| Financialsupport. | This | research | was made | possible | in part | by a |     |     |     |     |     |     |     |     |
| ----------------- | ---- | -------- | -------- | -------- | ------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
grantfromtheGulfofMexicoResearchInitiative(GoMRI-V-487). 95,https://doi.org/10.1007/s10236-008-0167-0,2009b.
This work used the Extreme Science and Engineering Discovery Evensen, G.: The Ensemble Kalman Filter: Theoretical formula-
tionandpracticalimplementation,OceanDynam.,53,343–367,
Environment(XSede)CometattheSanDiegoSupercomputerCen-
https://doi.org/10.1007/s10236-003-0036-9,2003.
terthroughallocation(TG-OCE170001).
|     |     |     |     |     |     |     | Fennel, K., | Gehlen,    | M., Brasseur, |          | P., Brown, | C. W., | Ciavatta,       | S., |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ---------- | ------------- | -------- | ---------- | ------ | --------------- | --- |
|     |     |     |     |     |     |     | Cossarini,  | G., Crise, | A.,           | Edwards, | C. A.,     | Ford,  | D., Friedrichs, |     |
M.A.M.,Gregoire,M.,Jones,E.,Kim,H.-C.,Lamouroux,J.,
| Reviewstatement. | ThispaperwaseditedbyEricJ.M.Delhezand |     |     |     |     |     |             |     |               |     |               |        |     |         |
| ---------------- | ------------------------------------- | --- | --- | --- | --- | --- | ----------- | --- | ------------- | --- | ------------- | ------ | --- | ------- |
|                  |                                       |     |     |     |     |     | Murtugudde, | R., | and Perruche, |     | C.: Advancing | Marine |     | Biogeo- |
reviewedbytwoanonymousreferees.
chemicalandEcosystemReanalysesandForecastsasToolsfor
|     |     |     |     |     |     |     | Monitoring | and | Managing | Ecosystem | Health, | Front. | Mar. | Sci., |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | -------- | --------- | ------- | ------ | ---- | ----- |
6,1–9,https://doi.org/10.3389/fmars.2019.00089,2019.
References
Haidvogel,D.B.,Arango,H.,Budgell,W.P.,Cornuelle,B.D.,Cur-
chitser,E.,DiLorenzo,E.,Fennel,K.,Geyer,W.R.,Hermann,
Anderson,D.L.T.,Sheinbaum,J.,andHaines,K.:Dataassimila- A.J.,Lanerolle,L.,Levin,J.,McWilliams,J.C.,Miller,A.J.,
tioninoceanmodels,Rep.Prog.Phys.,59,1209–1266,1996. Moore,A.M.,Powell,T.M.,Shchepetkin,A.F.,Sherwood,C.
Anderson, J. L. and Anderson, S. L.: A Monte Carlo im- R.,Signell,R.P.,Warner,J.C.,andWilkin,J.:Oceanforecast-
| plementation | of  | the nonlinear | filtering | problem |     | to pro- |     |     |     |     |     |     |     |     |
| ------------ | --- | ------------- | --------- | ------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
inginterrain-followingcoordinates:formulationandskillassess-
duce ensemble assimilations and forecasts, Mon. Weather mentoftheregionaloceanmodelingsystem,J.Comput.Phys.,
Rev., 127, 2741–2758, https://doi.org/10.1175/1520- 227,3595–3624,2008.
0493(1999)127<2741:AMCIOT>2.0.CO;2,1999. Halliwell,G.R.,Srinivasan,A.,Kourafalou,V.,Yang,H.,Willey,
Arnold, C. P. and Dey, C. H.: Observing-Systems Simulation Ex- D.,LeHénaff,M.,andAtlas,R.:Rigorousevaluationofafrater-
periments?:Past,Present,andFuture,Bull.Am.Meteorol.Soc.,
naltwinoceanOSSEsystemfortheopenGulfofMexico,J.At-
67,687–695,1986. mos.OceanTech.,31,105–130,https://doi.org/10.1175/JTECH-
Atlas,R.:Atmosphericobservationsandexperimentstoassesstheir D-13-00011.1,2014.
usefulnessindataassimilation,J.Meteorol.Soc.Japan,75,111– Halliwell, G. R., Kourafalou, V., Le Hénaff, M., Shay, L. K.,
130,1997. and Atlas, R.: OSSE impact analysis of airborne ocean sur-
Burgers, G., van Leeuwen, J. P., and Evensen, G.: Analy- veysforimprovingupper-oceandynamicalandthermodynami-
| sis scheme | in the | Ensemble | Kalman | Filter, | Mon. | Weather |     |     |     |     |     |     |     |     |
| ---------- | ------ | -------- | ------ | ------- | ---- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
calforecastsintheGulfofMexico,Prog.Oceanogr.,130,32–46,
Rev., 126, 1719–1724 https://doi.org/10.1175/1520- https://doi.org/10.1016/j.pocean.2014.09.004,2015.
0493(1998)126<1719:ASITEK>2.0.CO;2,1998. Halliwell, G. R., Mehari, M. F., Le Hénaff, M., Kourafalou, V.
Berta, M., Griffa, A., Magaldi, M. G., Ozgokmen, T. M., Poje, H., Androulidakis, I. S., Kang, H. S., and Atlas, R.: North At-
A. C., Haza, A. C., and Josefina Olascoaga, M.: Improved lantic Ocean OSSE system: Evaluation of operational ocean
| surface | velocity and | trajectory | estimates | in  | the Gulf | of Mex- |           |        |            |     |                  |     |          |     |
| ------- | ------------ | ---------- | --------- | --- | -------- | ------- | --------- | ------ | ---------- | --- | ---------------- | --- | -------- | --- |
|         |              |            |           |     |          |         | observing | system | components |     | and supplemental |     | seasonal | ob- |
ico from blended satellite altimetry and drifter data, J. Atmos. servations for potentially improving tropical cyclone predic-
OceanTech.,32,1880–1901,https://doi.org/10.1175/JTECH-D- tion in coupled systems, J. Oper. Oceanogr., 10, 154–175,
14-00226.1,2015. https://doi.org/10.1080/1755876X.2017.1322770,2017.
Carrier,M.J.,Ngodock,H.,Smith,S.,andJacobs,G.:Impactofas- Hoffman, R. N. and Atlas, R.: Future observing system simu-
similatingoceanvelocityobservationsinferredfromLagrangian
|     |     |     |     |     |     |     | lation experiments, |     | B.  | Am. Meteorol. |     | Soc., 97, | 1601–1616, |     |
| --- | --- | --- | --- | --- | --- | --- | ------------------- | --- | --- | ------------- | --- | --------- | ---------- | --- |
drifterdatausingtheNCOM-4DVAR,Mon.WeatherRev.,142, https://doi.org/10.1175/BAMS-D-15-00200.1,2016.
1509–1524,https://doi.org/10.1175/MWR-D-13-00236.1,2014. Hoteit, I., Hoar, T., Gopalakrishnan, G., Collins, N., Ander-
Chassignet,E.P.,Hurlburt,H.E.,Smedstad,O.M.,Barron,C.N., son, J., Cornuelle, B., Kohl, A., and Heimbach, P.: A MIT-
Ko, D. S., Rhodes, R. C., Shriver, J. F., Wallcraft, A. J., and gcm/DARTensembleanalysisandpredictionsystemwithappli-
Arnone,R.:Assessmentofdataassimilativeoceanmodelsinthe
cationtotheGulfofMexico,Dynam.Atmos.Oceans,63,1–23,
GulfofMexicousingoceancolor,in:CirculationintheGulfof https://doi.org/10.1016/j.dynatmoce.2013.03.002,2013.
| Mexico: | Observations | and | Models, edited | by: | Sturges, | W. and |     |     |     |     |     |     |     |     |
| ------- | ------------ | --- | -------------- | --- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
Lugo-Fernández,A.,GeophysicalMonographSeries(Vol.161,
| OceanSci.,15,1801–1814,2019 |     |     |     |     |     |     |     |     |     | www.ocean-sci.net/15/1801/2019/ |     |     |     |     |
| --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- |

L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments 1813
Hu, J., Fennel, K., Mattern, J. P., and Wilkin, J.: Data erational ocean model?, Mon. Weather Rev., 143, 1822–1832,
assimilation with a local Ensemble Kalman Filter ap- https://doi.org/10.1175/MWR-D-14-00164.1,2015.
plied to a three-dimensional biological model of the Oey,L.-Y.,Lee,H.-C.,andSchmitzJr.,W.J.:Effectsofwindsand
Middle Atlantic Bight, J. Marine Syst., 94, 145–156, CaribbeaneddiesonthefrequencyofLoopCurrenteddyshed-
https://doi.org/10.1016/j.jmarsys.2011.11.016,2012. ding:Anumericalmodelstudy,J.Geophys.Res.-Oceans,108,
Jacobs,G.A.,Bartels,B.P.,Bogucki,D.J.,Beron-Vera,F.J.,Chen, 3324.https://doi.org/10.1029/2002JC001698,2003.
S.S.,Coelho,E.F.,Curcic,M.,Griffa,A.,Gough,M.,Haus,B. Oey, L.-Y., Ezer, T., and Lee, H.-C.: Loop Current, rings and re-
K.,Haza,A.C.,Helber,R.W.,Hogan,P.J.,Huntley,H.S.,Iskan- lated circulation in the Gulf of Mexico: a review of numerical
darani,M.,Judt,F.,Kirwan,A.D.,Laxague,N.,Valle-Levinson, modelsandfuturechallenges,in:CirculationintheGulfofMex-
A., Lipphardt, B. L., Mariano, J. A., Ngodock, H. E., Novelli, ico:ObservationsandModels,editedby:Sturges,W.andLugo-
G., Olascoaga, M. J., Özgökmen, T. M., Poje, A. C., Reniers, Fernández,A.,GeophysicalMonographSeries(Vol.161,pp.87–
A.J.H.M.,Rowley,C.D.,Ryan,E.H.,Smith,S.R.,Spence, 100),AmericanGeophysicalUnion,Washington,DC,2005.
P.L.,Thoppil,P.G.,andWei,M.:Dataassimilationconsidera- Oke, P. R. and O’Kane, T. J. (Eds.): Observing system design
tionsforimprovedoceanpredictabilityduringtheGulfofMex- andassessment.OperationalOceanographyinthe21stCentury,
icoGrandLagrangianDeployment(GLAD),OceanModel.,83, Springer,Netherlands,123–151,2011.
98–117,https://doi.org/10.1016/j.ocemod.2014.09.003,2014. Sakov, P. and Oke, P. R.: A deterministic formulation of the en-
Jones, E. M., Baird, M. E., Mongin, M., Parslow, J., Skerratt, semble Kalman filter: an alternative to ensemble square root
J., Lovell, J., Margvelashvili, N., Matear, R. J., Wild-Allen, filters, Tellus A, 60, 361–371, https://doi.org/10.1111/j.1600-
K., Robson, B., Rizwi, F., Oke, P., King, E., Schroeder, T., 0870.2007.00299.x,2008.
Steven, A., and Taylor, J.: Use of remote-sensing reflectance Shay, L. K., Jaimes, B., Brewster, J. K., Meyers, P., McCaskill,
to constrain a data assimilating marine biogeochemical model E. C., Uhlhorn, E., Marks, F., Halliwell Jr., G. R., Smed-
of the Great Barrier Reef, Biogeosciences, 13, 6441–6469, stad, O. M., and Hogan, P.: Airborne ocean surveys of the
https://doi.org/10.5194/bg-13-6441-2016,2016. Loop Current complex from NOAA WP-3D in support of
Ledwell, J. R., He, R., Xue, Z., DiMarco, S. F., Spencer, L. the Deepwater Horizon oil spill, in: Monitoring and Model-
J., and Chapman, P.: Dispersion of a tracer in the deep ing the Deepwater Horizon Oil Spill: A Record-Breaking En-
Gulf of Mexico, J. Geophys. Res.-Oceans, 121, 1110–1132, terprise, edited by: Liu, Y., Macfadyen, A., Ji, Z.-G., and
https://doi.org/10.1002/2015JC011405,2016. Weisberg, R. H., Geophysical Monograph Series (Vol. 195,
Li,G.,Iskandarani,M.,Hénaff,M.L.,Winokur,J.,LeMaître,O. pp. 131-152), American Geophysical Union, Washington, DC,
P.,andKnio,O.M.:Quantifyinginitialandwindforcinguncer- https://doi.org/10.1029/2011GM001101,2011.
taintiesintheGulfofMexico,Comput.Geosci.,20,1133–1153, Simon,E.andBertino,L.:ApplicationoftheGaussiananamorpho-
https://doi.org/10.1007/s10596-016-9581-4,2016. sis to assimilation in a 3-D coupled physical-ecosystem model
Lin, X. H., Oey, L. Y., and Wang, D. P.: Altimetry and drifter oftheNorthAtlanticwiththeEnKF:atwinexperiment,Ocean
data assimilations of loop current and eddies, J. Geophys. Sci.,5,495–510,https://doi.org/10.5194/os-5-495-2009,2009.
Res.-Oceans,112,1–24,https://doi.org/10.1029/2006JC003779, Simon, E., Samuelsen, A., Bertino, L., and Mouysset, S.: Expe-
2007. riences in multiyear combined state-parameter estimation with
Mattern,J.P.,Dowd,M.,andFennel,K.:Particlefilter-baseddata an ecosystem model of the North Atlantic and Arctic Oceans
assimilationforathree-dimensionalbiologicaloceanmodeland using the Ensemble Kalman Filter, J. Mar. Syst., 152, 1–17,
satelliteobservations,J.Geophys.Res.-Oceans,118,2746–2760, https://doi.org/10.1016/j.jmarsys.2015.07.004,2015.
https://doi.org/10.1002/jgrc.20213,2013. Song,H.,Edwards,C.A.,Moore,A.M.,andFiechter,J.:Dataas-
Mellor,G.L.andYamada,T.:Developmentofaturbulenceclosure similation in a coupled physical-biogeochemical model of the
modelforgeophysicalfluidproblems,Rev.Geophys.,20,851– California Current System using an incremental lognormal 4-
875,1982. dimensional variational approach: Part 2-Joint physical and bi-
Moore, A. M., Arango, H. G., Broquet, G., Edwards, C. A., ologicaldatassimilationtwinexperiments,OceanModel.,106,
Veneziani,M.,Powell,B.S.,Foley,D.,Doyle,J.,Costa,D.,and 146–158,https://doi.org/10.1016/j.ocemod.2016.04.001,2016a.
Robinson, P.: The regional ocean modeling system (ROMS) 4- Song, H., Edwards, C. A., Moore, A. M., and Fiechter, J.:
dimensional variational data assimilation systems, Part II: per- Data assimilation in a coupled physical–biogeochemical
formanceandapplicationtothecaliforniacurrentsystem,Prog. model of the California Current System using an incre-
Oceanogr.,91,50–73,2011. mental lognormal 4-dimensional variational approach:
Moore, A. M., Martin, M. J., Akella, S., Arango, H. G., Bal- part 3 – assimilation in a realistic context using satellite
maseda, M., Bertino, L., Ciavatta, S., Cornuelle, B., Cum- and in situ observations, Ocean Model., 106, 159–172,
mings, J., Frolov, S., Lermusiaux, P., Oddo, P., Oke, P. R., https://doi.org/10.1016/j.ocemod.2016.04.001,2016b.
Storto, A., Teruzzi, A., Vidard, A., and Weaver, A.: Syn- Srinivasan, A., Chassignet, E. P., Bertino, L., Brankart, J.-M.,
thesis of ocean observations using data assimilation for op- Brasseur,P.,Chin,T.M.,Counillon,F.,Cummings,J.A.,Mari-
erational, real-time and reanalysis systems: a more complete ano,A.J.,Smedstad,O.M.,andThacker,W.C.:Acomparison
picture of the state of the ocean, Front. Mar. Sci., 6, 90, ofsequentialassimilationschemesforoceanpredictionwiththe
https://doi.org/10.3389/fmars.2019.00090,2019. HYbridCoordinateOceanModel(HYCOM):Twinexperiments
Muscarella, P., Carrier, M. J., Ngodock, H., Smith, S., Lipphardt, withstaticforecasterrorcovariances,OceanModel.,37,85–111,
B. L., Kirwan, A. D., and Huntley, H. S.: Do assimilated https://doi.org/10.1016/j.ocemod.2011.01.006,2011.
drifter velocities improve Lagrangian predictability in an op-
www.ocean-sci.net/15/1801/2019/ OceanSci.,15,1801–1814,2019

1814 L.Yuetal.:Nonidenticalversusidenticaltwinapproachesforobservationimpactassessments
Thacker, W. C., Srinivasan, A., Iskandarani, M., Knio, O. M., Yu, L., Fennel, K., Bertino, L., El, M., and Thompson, K. R.:
and Hénaff, M. L.: Propagating boundary uncertainties us- Insights on multivariate updates of physical and biogeochem-
ing polynomial expansions, Ocean Model., 43–44, 52–63, ical ocean variables using an Ensemble Kalman Filter and
https://doi.org/10.1016/j.ocemod.2011.11.011,2012. an idealized model of upwelling, Ocean Model., 126, 13–28,
Wang, D.-P., Oey, L.-Y., Ezer, T., and Hamilton, P.: Near-surface https://doi.org/10.1016/j.ocemod.2018.04.005,2018a.
currents in DeSoto Canyon (1997–99): comparison of cur- Yu, L., Fennel, K., Wang, B., Laurent, A., Thompson, K. R., and
rent meters, satellite observation, and model simulation, J. Shay,L.K.:GulfofMexicoregionaloceanmodelat5kmhor-
Phys. Oceanogr., 33, 313–326, https://doi.org/10.1175/1520- izontal resolution assimilating satellite and float data with En-
0485(2003)033<0313:NSCIDC>2.0.CO;2,2003. sembleKalmanFilter(EnKF)from2010-04-01to2010-10-01,
Wu,H.andZhu,J.:Advectionschemewith3rdhigh-orderspatial Distributedby:GulfofMexicoResearchInitiativeInformation
interpolationatthemiddletemporallevelanditsapplicationto andDataCooperative(GRIIDC),HarteResearchInstitute,Texas
saltwaterintrusionintheChangjiangEstuary,OceanModel.,33, A&M University-Corpus Christi, https://doi.org/10.7266/n7-
33–51,https://doi.org/10.1016/j.ocemod.2009.12.001,2010. zc10-mz49,2018b.
Yu,L.:Improvedpredictionoftheeffectsofanthropogenicstressors Xue, Z., He, R., Fennel, K., Cai, W.-J., Lohrenz, S., and Hopkin-
in the Gulf of Mexico through regional-scale numerical mod- son, C.: Modeling ocean circulation and biogeochemical vari-
ellinganddataassimilation,Ph.D.thesis,DalhousieUniversity, ability in the Gulf of Mexico, Biogeosciences, 10, 7219–7234,
Canada, http://hdl.handle.net/10222/75005 (last access: 18 De- https://doi.org/10.5194/bg-10-7219-2013,2013.
cember2019),2018.
OceanSci.,15,1801–1814,2019 www.ocean-sci.net/15/1801/2019/