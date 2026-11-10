Early Warning of Human Crowds Based on Query Data
from Baidu Map: Analysis Based on Shanghai Stampede
∗
Jingbo Zhou, Hongbin Pei and Haishan Wu
BaiduResearch–BigDataLab,Beijing,China
ABSTRACT The management of human crowd in public events is sig-
nificantly important for public safety. The 2014 Shanghai
Withoutsufficientpreparationandon-sitemanagement,the
stampede, where 36 people were killed and 49 were injured
massscaleunexpectedhugehumancrowdisaseriousthreat
in celebration of the New Year’s Eve on December 31th
to public safety. A recent impressive tragedy is the 2014
2014, was blamed for insufficient preparation and poor on-
Shanghai Stampede, where 36 people were killed and 49
sitemanagementoflocalofficials[1]. Similartoothercrowd wereinjuredincelebrationoftheNewYear’sEveonDecem-
disasters, one of major reasons of this tragedy is due to the
ber 31th 2014 in the Shanghai Bund. Due to the innately
wrong estimation of the human flow and human density by
stochastic and complicated individual movement, it is not
management officials [1][9]. As the potential risk is increas-
easytopredictcollectivegatherings,whichpotentiallyleads
ing rapidly with the increment of unexpected mass scale
tocrowdevents. Inthispaper,withleveragingthebigdata
huge crowd, inadequate emergency response preparedness
generated on Baidu map, we propose a novel approach to
may lead to a disaster. It is clear that the primary factor
earlywarningsuchpotentialcrowddisasters,whichhaspro-
in assuring a safe environment for crowd is a feasible emer-
foundpublicbenefits. Aninsightfulobservationisthat,with
gencyactionplanforpotentialcrowdevents,whichcanhelp
theprevalenceandconvenienceofmobilemapservice,users
preventing such terrible crowd disasters from happening.
usually search on the Baidu map to plan a routine. There-
Preventing crowd disasters is a challenging task which
fore,aggregatingusers’querydataonBaidumapcanobtain
essentially depends on accurately predicting crowd anom-
priori and indication information for estimating future hu-
aly. Although many exiting works have tried to model and
manpopulationinaspecificareaaheadoftime. Ourcareful
predict individuals’ trajectory, most of them focus on pre-
analysis and deep investigation on the Baidu map data on
dicting human daily routine trajectory [3][10][11][12]. How-
various events also demonstrates a strong correlation pat-
ever crowd anomaly is generally caused by infrequent col-
tern between the number of map query and the number of
lective activities (e.g. celebration, religious gatherings and
positioningusersinanarea. Basedonsuchobservation,we
sportstournaments). Participatingtheseactivitiesisanon-
propose a decision method utilizing query data on Baidu
routine but stochastic behavior for most people, therefore,
map to invoke warnings for potential crowd events about
1∼3 hours in advance. Then we also construct a machine the movement of participators is much different from their
daily routine and more like a random walk [6]. Thus, there
learningmodelwithheterogeneousdata(suchasquerydata
isnoexistingapproachtohandlingsuchcrowdanomalypre-
and mobile positioning data) to quantitatively measure the
diction very well by far, to the best of our knowledge.
riskofthepotentialcrowddisasters. Weevaluatetheeffect-
Traditionalmethodforcrowdanomalydetectionisbased
iveness of our methods on the data of Baidu map.
on video sensor and computer vision technology [8][5][2][7].
Whereas, three limitations of this kind of methods cannot
Keywords beovercome: 1)theyaretoosensitivetonoiseofvisualen-
vironment,e.g. rapidlyilluminationchangingmayletthem
Emergency early warning; Crowd anomaly prediction; Map
fail;2)theareaswithdeployedvideosensorsareverylimited
query; Stampede
in a city; and 3) the detection methods cannot provide sig-
nificant long enough preparation time (e.g. hours level) for
1. INTRODUCTION emergency management before crowd anomaly happening.
Inthiswork,weproposeaneffectiveearlywarningmethod
∗
Corresponding author, e-mail: wuhaishan@baidu.com. for crowd anomaly, as well as a machine learning model for
crowd density prediction. Both of them are derived from a
novel prospect by leveraging query data from Baidu map,
the largest mobile map app in China provided by Baidu 1.
Inspired by a widespread custom that people usually plan
their trip on Baidu map before departure, we find a strong
correlation pattern between the number of map query and
thenumberofsubsequentpositioningusersinanarea. That
istosay,mapquerybehaviorinsomesenseisaniceleading
1http://map.baidu.com/
6102
raM
22
]IS.sc[
1v08760.3061:viXra

indicator and predictor for crowd dynamics. Therefore, We number”during a time interval (typically it is one hour)
dividetheearlywarningtaskintotwoparts: first,detecting to denote the total number of queries whose destination is
map query dynamics of an area and sending early warn- locatedinaspecificarea(liketheShanghaiBund)onBaidu
ing when there is a map query number anomaly, and then map. Meanwhile, we denote the number of users (though
quantitativelypredictingcrowddensityfromhistoricalmap all the users are anonymous) with enabling the positioning
query data and mobile positioning data of this area. The function of Baidu map during a time interval in a specific
framework is illustrated in figure 1. Our approach can reli- area as the“positioning number”. The position number
ablyprovideearlywarningforcrowdanomalyfor1-3hours canbetreatedasanapproximationofthehumanpopulation
whichwouldfacilitateanearlyinterventionforadministrat- density whichisthenumberofpersonspersquarewithinan
iveagencytopreventacrowddisasterfromhappening. Be- area during a fixed time interval. Note that the map query
sides, it is worth noting that there is no user privacy issue numberandpositioningnumberareonlytheaggregatedin-
for the proposed method since we only use the aggregated formation on Baidu map.
| information      | on  | the Baidu   | map | and        | it is impossible |     | to use |               |                                  |     |     |     |     |
| ---------------- | --- | ----------- | --- | ---------- | ---------------- | --- | ------ | ------------- | -------------------------------- | --- | --- | --- | --- |
|                  |     |             |     |            |                  |     |        | Observation1: | Humanpopulationdensityofthestam- |     |     |     |     |
| this information |     | to identify | any | individual | user.            |     |        |               |                                  |     |     |     |     |
pedeareawashigherthanothers.
|          |                                    |     |           |     |          |             |     | High human        | population          | density       | is a        | necessary | condition     |
| -------- | ---------------------------------- | --- | --------- | --- | -------- | ----------- | --- | ----------------- | ------------------- | ------------- | ----------- | --------- | ------------- |
|          |                                    |     |           |     |          |             |     | for the stampede. | Figure              | 2             | illustrates | the human | density       |
|          |                                    |     |           |     |          |             |     | heat map          | between 23:00-24:00 |               | on Dec.     | 31th      | 2014 based on |
|          |                                    |     |           |     |          |             |     | the positioning   | number.             | It is         | obvious     | that the  | Bund, which   |
|          |                                    |     |           |     |          |             |     | is the disaster   | area of             | 2014 Shanghai | Stampede,   |           | had higher    |
|          |                                    |     |           |     |          |             |     | human density     | than the            | rest parts    | of the      | city.     |               |
| Figure1: | Theframeworkofearlywarningforcrowd |     |           |     |          |             |     |                   |                     |               |             |           |               |
| anomaly  | based                              | on  | map query |     | data and | positioning |     |                   |                     |               |             |           |               |
data.
| The main | contributions |     | of  | this work | are listed | as  | follows: |     |     |     |     |     |     |
| -------- | ------------- | --- | --- | --------- | ---------- | --- | -------- | --- | --- | --- | --- | --- | --- |
• Weprovideaninspiringperspectivetopredictthecrowd
| anomaly |     | according | to mass | map | query | behavior. |     |     |     |     |     |     |     |
| ------- | --- | --------- | ------- | --- | ----- | --------- | --- | --- | --- | --- | --- | --- | --- |
• Weproposeasimplebuteffectiveearlywarningmethod
| for       | crowd | anomaly    | based   | on map | query       | data | and po- |     |     |     |     |     |     |
| --------- | ----- | ---------- | ------- | ------ | ----------- | ---- | ------- | --- | --- | --- | --- | --- | --- |
| sitioning |       | data. Case | studies | and    | experiments |      | on real |     |     |     |     |     |     |
datademonstratethattheproposedmethodcanachieve
| an  | early | warning | for anomaly |     | 1-3 hours | ahead. |     |          |                                     |     |     |     |     |
| --- | ----- | ------- | ----------- | --- | --------- | ------ | --- | -------- | ----------------------------------- | --- | --- | --- | --- |
|     |       |         |             |     |           |        |     | Figure2: | Humanpopulationdensitybetween23:00- |     |     |     |     |
• Wedevelopamachinelearningmodelforcrowddens-
|     |     |     |     |     |     |     |     | 24:00 on | Dec. 31th | 2014. |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --------- | ----- | --- | --- | --- |
itypredictionbasedonhistoricalmapquerydataand
| positioning |       | data.          | Experiments |         | on real | data show | that |             |          |            |     |         |             |
| ----------- | ----- | -------------- | ----------- | ------- | ------- | --------- | ---- | ----------- | -------- | ---------- | --- | ------- | ----------- |
| the         | model | can accurately |             | predict | crowd   | density   | in a |             |          |            |     |         |             |
|             |       |                |             |         |         |           |      | Observation | 2: Human | population |     | density | of the dis- |
| specific    | area  | one            | hour ahead. |         |         |           |      |             |          |            |     |         |             |
asterareawashigherthantheonesatothertimes.
The rest of this paper is organized as follows. First, Human population density when the disaster happened
we give a detailed analysis of the 2014 Shanghai Stampede was also higher than the ones at other times. Figure 3
based on positioning data and map query data in Section shows the positioning number on Baidu map on the Bund
2. Then, the details of the proposed model and the ex- over one week. During the disaster time, the positioning
|            |         |     |           |     |         |             |     | number on | Baidu map | was about | 9 times | of peak | values at |
| ---------- | ------- | --- | --------- | --- | ------- | ----------- | --- | --------- | --------- | --------- | ------- | ------- | --------- |
| perimental | results | are | described | in  | Section | 3. Finally, | we  |           |           |           |         |         |           |
conclude this work in Section 4. other times. Furthermore, Figure 4 exhibits that the user
positioningnumberontheShanghaiBundoftheNearYear
2. CASESTUDYOFTHESHANGHAISTAM- Eve of 2014 was also higher than other festivals/holidays
(InFigure4,thefestivals/holidaysareAugust23th(acom-
PEDE
monweekendof2014),theMid-autumneve(September7th,
theeveningbeforeatraditionalChinafestival),theNational
| 2.1 Observations |     |     | from | the | data of | the | Shang- |     |     |     |     |     |     |
| ---------------- | --- | --- | ---- | --- | ------- | --- | ------ | --- | --- | --- | --- | --- | --- |
Day(October1st)andtheNewYearEve(December31th)).
haiStampede
|     |     |     |     |     |     |     |     | Observation | 3: Human | flow | directions | of  | the disaster |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | -------- | ---- | ---------- | --- | ------------ |
Inthissection,wepresentseveralimportantobservations
areaweremorechaotic.
| from the | human | mobility | data | about | the | 2014 Shanghai |     |     |     |     |     |     |     |
| -------- | ----- | -------- | ---- | ----- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- |
Stampede obtained from Baidu map, which can provide We also observe that human flow directions in the dis-
someinsightsforhumanflowandcrowdanomalyprediction. aster time were more chaotic that the ones at other times.
The Shanghai Stampede happened at the Bund in Shang- Figure 5 illustrates the human flow directions in different
hai on Dec. 31th 2014. Hereafter, we use the“map query festivals/holidays from 22:00 to 24:00 in the disaster area.

Figure 5: Human flow direction distribution in Chenyi Square (the specific disaster area of 2014 Shanghai
Stampede)from22:00to24:00in: A–acommonweekend(Aug. 23th2014); B–theeveoftheMid-Autumn
Festival (Sept. 7th 2014); C – the China’s National Day (Oct. 1st 2014) and D – New Year’s Eve of 2014
| Figure |     | 3: The users’ | positioning | number |     | in Baidu |     |     |     |     |     |     |
| ------ | --- | ------------- | ----------- | ------ | --- | -------- | --- | --- | --- | --- | --- | --- |
mapontheBund(thedisasterareaof2014Shanghai Figure 4: The positioning number in Baidu map on
Stampede) over one week. the Bund (the disaster area of 2014 Shanghai Stam-
|     |     |     |     |     |     |     | pede)                       | in different | festivals/holidays |            | of 2014,         | which |
| --- | --- | --- | --- | --- | --- | --- | --------------------------- | ------------ | ------------------ | ---------- | ---------------- | ----- |
|     |     |     |     |     |     |     | areacommonweekend(Aug.      |              |                    | 23th2014), | theeveof         |       |
|     |     |     |     |     |     |     | theMid-AutumnFestival(Sept. |              |                    |            | 7th2014,theeven- |       |
Comparedwithothersub-figures,theFigure5(D)indicates
|      |          |                   |             |              |     |          | ing before | a traditional | China | festival),  | the        | China’s |
| ---- | -------- | ----------------- | ----------- | ------------ | --- | -------- | ---------- | ------------- | ----- | ----------- | ---------- | ------- |
| that | the      | disaster area had | more        | chaos during | the | New Year |            |               |       |             |            |         |
|      |          |                   |             |              |     |          | National   | Day (Oct.     | 1st   | 2014) and   | New Year’s | Eve     |
| Eve  | of 2014, | which implies     | a potential | accident.    |     |          |            |               |       |             |            |         |
|      |          |                   |             |              |     |          | of 2014,   | respectively. | All   | the numbers | are        | divided |
2.2 HowBaidu’sdatacanhelppreventcrowd by the standard deviation of the position number of
|     | disasters     |       |         |               |            |     | the eve | of the | Mid-Autumn | Festival. |     |     |
| --- | ------------- | ----- | ------- | ------------- | ---------- | --- | ------- | ------ | ---------- | --------- | --- | --- |
|     | Our objective | is to | utilize | the big data, | especially | the |         |        |            |           |     |     |
query data, generated by Baidu map’s users to avoid such being perceptible to human beings.
crowddisasters. Ifwithoutpriorinformation,theindividual Figure 6 illustrates the time series of positioning number
movement appears as a random walk [6], leading to the and the one of the map query number of the Baidu map in
unavoidable impediment to predict unknown human crowd the last a few of days of 2014. This figure exposures the
event. However, nowadays before a user leaving for a des- high correlation between the positioning number and the
tination, he or she usually uses a mobile map app to plan a mapquerynumber. Withamorecarefulinspection,wecan
routine. Therefore,aggregatingandscrutinizingthemassive also observe that the peak value of the map query number
query data on Baidu map provides an intelligent approach appears,generally,severalhoursbeforethepeakvalueofthe
topredictingcrowdanomalyaswellasavoidingsuchcrowd positioning number in each day.
| disasters. |     | With taking | more than | 70% market | share | overall |     |     |     |     |     |     |
| ---------- | --- | ----------- | --------- | ---------- | ----- | ------- | --- | --- | --- | --- | --- | --- |
Weexpoundmoreinvestigationstojustifythemapquery
| in  | China, | Baidu map | has innate | advantage | to  | tackle this |     |     |     |     |     |     |
| --- | ------ | --------- | ---------- | --------- | --- | ----------- | --- | --- | --- | --- | --- | --- |
numberasaleadingindicatorofhumanflowfromtheprac-
problem. ticalandandtheoreticalperspectives,whichareintroduced
|       | After | analyzing the | data on | the Shanghai | Stampede  | and     | as follows: |     |     |     |     |     |
| ----- | ----- | ------------- | ------- | ------------ | --------- | ------- | ----------- | --- | --- | --- | --- | --- |
| other | crowd | events (like  | game    | events and   | concerts) | in dif- |             |     |     |     |     |     |
ferent places, we find that there usually are an abnormally • First, as shown in Figure 7, we exhibits the distribu-
largenumberofqueriesonBaidumapaboutthecrowdevent tionofthetimelags(inhours)betweenthepeakvalue
placesemerging0.5-2hoursbeforetheabnormalcrowdevent ofthemapquerynumberandthepositioningnumber

| Figure | 7: The distribution | of the | lags (in | hours) |     |     |     |     |     |     |     |     |
| ------ | ------------------- | ------ | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
of the peak values between the map query num- Figure 8: The mutual information between the
ber and the positioning number within the area time series of the map query number and the po-
of the Shanghai Bund in 2014. The negative lag sitioning number within the area of the Shanghai
meansthepeakofthemapquerynumberappears Bund with different lags (in hours) in 2014.
| ahead of | the positioning | number. |     |     |                                         |         |                 |            |              |        |             |       |
| -------- | --------------- | ------- | --- | --- | --------------------------------------- | ------- | --------------- | ---------- | ------------ | ------ | ----------- | ----- |
|          |                 |         |     |     | map                                     | query   | number          | can        | help predict | the    | positioning |       |
|          |                 |         |     |     | numberwiththemutualinformationanalysis. |         |                 |            |              |        | Asshown     |       |
|          |                 |         |     |     | in Figure                               |         | 8, knowing      | the        | map query    | number | with        | one   |
|          |                 |         |     |     | hour                                    | ahead   | can             | reduce the | uncertainty  |        | (a.k.a the  | en-   |
|          |                 |         |     |     | tropy)                                  | of      | the positioning |            | number,      | which  | can empower |       |
|          |                 |         |     |     | our                                     | ability | to predict      | the        | future       | human  | density     | in an |
area.
|     |     |     |     |     | 2.3 ThegeneralusabilityofBaidumapdata |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
Wealsoexploretherelationsbetweenthemapquerynum-
berandthepositioningnumberonBaidumapinmanydif-
ferentplacestodemonstratethegeneralusabilityofthemap
|     |     |     |     |     | query data    | of Baidu | map            | for predicting |         | crowd        | anomaly. | In      |
| --- | --- | --- | --- | --- | ------------- | -------- | -------------- | -------------- | ------- | ------------ | -------- | ------- |
|     |     |     |     |     | this section, | we       | investigate    | three          | types   | of such      | Points   | of      |
|     |     |     |     |     | Interest      | (POIs)   | in Beijing,    | which          | are:    | public       | event    | place,  |
|     |     |     |     |     | landmark,     | and      | transportation |                | node.   | The selected |          | repres- |
|     |     |     |     |     | entative      | places   | of them        | are the        | Beijing | Workers’     | Stadium, |         |
Figure 6: The time series of map query number and the Forbidden City, and the Beijing West Railway Station,
| the positioning | number | on Baidu map | from | Dec. | respectively. |     |     |     |     |     |     |     |
| --------------- | ------ | ------------ | ---- | ---- | ------------- | --- | --- | --- | --- | --- | --- | --- |
28th 2014 to Dec. 31th 2014 on the Shanghai Bund The statistical relation analysis, which is the same with
(Both data are normalized by dividing their stand- theonesinFigure7andFigure8ofSection2.2,isexhibited
ard deviation). An interesting observation is that in Figure 9 and Figure 10. All the analysis demonstrates
the peak values of the map query number usually that the map query number can help predict the crowd an-
appear several hours before the peak value of the omalyinanarea. Itisalsoworthwhiletonotethatdifferent
positioning number in each day. places may also have different characters for such relations.
Forexample,intheForbiddenCity,thepeaksofmapquery
numberconcentrateontwoandthreehoursbeforethepeaks
ontheShanghaiBundineachdayoveroneyear. The of the positioning numbers. A more interesting observation
negative lag means the peak value of the map query oftheForbiddenCityisshowninFigure11. IntheForbid-
number appears ahead of the one of the positioning dencity,foreachdaytherearetwopeaksofthetimeseries
number. As we can see from Figure 7, about 80% of of the map query number before the peak of the position-
daysin2014thepeakvalueofthemapquerynumber ing number emerging. This reflects the complex dynamics
appearsonehourbeforethepeakvalueoftheposition- ofhumanbehavioursanddiverseenvironmentconditionsof
| ing number,  | and with more    | than 50%        | of days | in 2014 | different                      | places. |     |     |     |     |     |     |
| ------------ | ---------------- | --------------- | ------- | ------- | ------------------------------ | ------- | --- | --- | --- | --- | --- | --- |
| the peak     | value of the map | query number    | appears | two     |                                |         |     |     |     |     |     |     |
| hours before | the one of       | the positioning | number. |         |                                |         |     |     |     |     |     |     |
|              |                  |                 |         |         | 3. PREVENTINGCROWDDISASTERWITH |         |     |     |     |     |     |     |
BAIDUMAPDATA
| • Second, | Figure 8 theoretically | demonstrates |     | that the |     |     |     |     |     |     |     |     |
| --------- | ---------------------- | ------------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |

(a) Beijing Workers’ Stadium (b) Forbidden City (c) Beijing West Railway Station
Figure 9: The distribution of the lags of the peak values between the map query number and the positioning
numberwithintheareaofdifferentPOIsin2014. Thenegativelagmeansthepeakofthemapquerynumber
| appears | ahead of | the one | of the | positioning |     | number. |     |     |     |     |     |     |     |
| ------- | -------- | ------- | ------ | ----------- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
(a) Beijing Workers’ Stadium (b) Forbidden City (c) Beijing West Railway Station
Figure 10: The mutual information between the 1-year time series of the map query number and the posi-
| tioning number | within |     | the area | of different | POIs | in  | 2014. |     |     |     |     |     |     |
| -------------- | ------ | --- | -------- | ------------ | ---- | --- | ----- | --- | --- | --- | --- | --- | --- |
Inthissection,wedetailhowtoutilizetheBaidumapdata
|     |     |     |     |     |     |     | to prevent | the potential |     | crowd | disasters. | We  | first present |
| --- | --- | --- | --- | --- | --- | --- | ---------- | ------------- | --- | ----- | ---------- | --- | ------------- |
aqualitativedecisionmethodforcrowdanomalyprediction
|     |     |     |     |     |     |     | solelybasedonthemapquerydataonBaidumap. |     |     |     |     |     | Thenwe |
| --- | --- | --- | --- | --- | --- | --- | --------------------------------------- | --- | --- | --- | --- | --- | ------ |
constructamachinelearningmodelwithheterogeneousdata
|     |     |     |     |     |     |     | to quantitatively |     | measure | the risk | of  | the potential | crowd |
| --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ------- | -------- | --- | ------------- | ----- |
disasters.
|     |     |     |     |     |     |     | 3.1 Adecisionmethodforcrowdanomalypre- |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- | --- |
dictionwithmapquerydata
|            |                                  |       |          |            |          |      | The general      | idea            | of        | the decision    | method      | for     | crowd an-    |
| ---------- | -------------------------------- | ----- | -------- | ---------- | -------- | ---- | ---------------- | --------------- | --------- | --------------- | ----------- | ------- | ------------ |
|            |                                  |       |          |            |          |      | omaly prediction |                 | is that,  | if the          | number      | of map  | query per    |
|            |                                  |       |          |            |          |      | hour of          | a specific      | area is   | larger          | than a      | warning | line (a cer- |
|            |                                  |       |          |            |          |      | tain threshold), |                 | we will   | invoke          | an anomaly  | warning | about        |
|            |                                  |       |          |            |          |      | the possible     | crowdeventinthe |           | followingserval |             |         | hours. This  |
|            |                                  |       |          |            |          |      | decision         | method          | is based  | on relation     | analysis    |         | between the  |
| Figure11:  | Themapquerynumberandtheposition- |       |          |            |          |      |                  |                 |           |                 |             |         |              |
|            |                                  |       |          |            |          |      | map query        | number          | and       | the positioning |             | number  | discussed    |
| ing number | of Baidu                         | map’s |          | users from | Dec.     | 28th |                  |                 |           |                 |             |         |              |
|            |                                  |       |          |            |          |      | in Section       | 2, which        | indicates | that            | a large     | number  | of map       |
| 2014toDec. | 31th2014intheForbiddenCity(Both  |       |          |            |          |      |                  |                 |           |                 |             |         |              |
|            |                                  |       |          |            |          |      | query number     | subsequently    |           | imply           | a potential | large   | number       |
| data are   | normalized                       | by    | dividing | their      | standard | de-  |                  |                 |           |                 |             |         |              |
viation). For each day, the time series of the map of human population in a few of hours in a specific area .
query number has two peaks before the peak of po- Thewarninglineforthemapquerynumberisstatistically
|           |         |     |     |     |     |     | computed     | with         | the peak  | values | of the         | map query  | number      |
| --------- | ------- | --- | --- | --- | --- | --- | ------------ | ------------ | --------- | ------ | -------------- | ---------- | ----------- |
| sitioning | number. |     |     |     |     |     |              |              |           |        |                |            |             |
|           |         |     |     |     |     |     | per hours    | in every     | days      | under  | the log-normal |            | probability |
|           |         |     |     |     |     |     | distribution | model.       | Formally, | let    | us denote      | the        | time series |
|           |         |     |     |     |     |     | of map       | query number | per       | hours  | onthe          | Baidumapby | M =         |

m(t),t∈N . For a given date d, we first calculate the peak Wedemonstrateseveralexamplesforcrowdeventpredic-
0
value of the map query number as pm(d): tionbasedonLemma3.1indifferentPOIsofseveralChina
|     |     |     |     |     |     |     |     | cities. | Figure | 12 illustrates |     | such | decision | method | on the |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------ | -------------- | --- | ---- | -------- | ------ | ------ |
24(d+1)
pm(d)= max m(t) data about the public crowd anomaly prediction of Shang-
t=24d
haiandShenzhen(whichcanbecomparedwithFigure13).
In our method, we consider pm(d) as random variable and AswecanseefromFigure12,awarningabouttheabnormal
assume it follows log-normal distribution, i.e.: crowdeventcanbeinvoked1−3hoursbeforethepositioning
|     |     |                     |     |     |     |     |     | number | surpassing | a warning |     | line. | Figure | 14 demonstrates |     |
| --- | --- | ------------------- | --- | --- | --- | --- | --- | ------ | ---------- | --------- | --- | ----- | ------ | --------------- | --- |
|     |     | ϕ(d)=log(pm(d))∼N(µ |     |     | ,σ  | 2 ) | (1) |        |            |           |     |       |        |                 |     |
pm p m similar results for the abnormal crowd event prediction in
|     |         |           |        |         |           |        |     | Beijing. | To sum | up, with | monitoring |     | the | map query | num- |
| --- | ------- | --------- | ------ | ------- | --------- | ------ | --- | -------- | ------ | -------- | ---------- | --- | --- | --------- | ---- |
| We  | use one | year time | series | data of | map query | number | to  |          |        |          |            |     |     |           |      |
berforeachhour,itispossibletogiveaveryearlywarning
| obtain | an unbiased |        | estimation | of µ     | and | σ   | which are |         |          |       |       |          |       |            |     |
| ------ | ----------- | ------ | ---------- | -------- | --- | --- | --------- | ------- | -------- | ----- | ----- | -------- | ----- | ---------- | --- |
|        |             |        |            |          | pm  | pm  |           | for the | abnormal | crowd | event | to avoid | crowd | disasters. |     |
| sample | mean        | µˆ and | sample     | variance | σˆ2 | :   |           |         |          |       |       |          |       |            |     |
|        |             | pm     |            |          | pm  |     |           |         |          |       |       |          |       |            |     |
3.1.2 Performanceevaluationofthedecisionmethod
|     |     | 1   | (cid:88) 364 |     |     |     |     |                                                  |     |     |     |     |     |     |     |
| --- | --- | --- | ------------ | --- | --- | --- | --- | ------------------------------------------------ | --- | --- | --- | --- | --- | --- | --- |
|     | µˆ  | =   | log(pm(d))   |     |     |     | (2) |                                                  |     |     |     |     |     |     |     |
|     | pm  |     |              |     |     |     |     | Wealsoemployaperformanceevaluationforthedecision |     |     |     |     |     |     |     |
365
|     |     |     | d=0        |     |     |     |     | method.                           | InthesixPOIsofFigure12andFigure14,wefirst |     |     |     |                   |     |     |
| --- | --- | --- | ---------- | --- | --- | --- | --- | --------------------------------- | ----------------------------------------- | --- | --- | --- | ----------------- | --- | --- |
|     |     |     | 364        |     |     |     |     | selectallthetimepointswhereq(t)>ω |                                           |     |     |     | ,andconsiderthese |     |     |
|     | 2   |     | 1 (cid:88) |     |     | )2  |     |                                   |                                           |     |     |     | q                 |     |     |
σˆ = (log(pm(d))−µˆ pm (3) pointsasthegroundtruthofcrowdeven ts. Thenweuseour
|     | p   | m 365 | −1  |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
d=0 decision method introduced in Lemma 3.1 to try to predict
|              |     |             |      |        |     |       |           | the possible | crowd    | events. | In     | other     | words, | for a monitored   |      |
| ------------ | --- | ----------- | ---- | ------ | --- | ----- | --------- | ------------ | -------- | ------- | ------ | --------- | ------ | ----------------- | ---- |
| Accordingly, |     | the warning | line | of the | map | query | number is |              |          |         |        |           |        |                   |      |
|              |     |             |      |        |     |       |           | POI, if      | the map  | query   | number | is larger |        | than a predefined |      |
| determined   |     | as          |      |        |     |       |           |              |          |         |        |           |        |                   |      |
|              |     |             |      |        |     |       |           | warning      | line, we | will    | invoke | a warning | that   | there will        | be a |
ω =µˆ +ασˆ , (4) crowd event in the following 1−3 hours. We exhibit the
|     |     |     | m pm | pm  |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
whereαisamodelparameterandα>0. Theeffectofαis precision, recall and F1-score of six POIs in Figure 16. As
|           |     |         |        |     |     |     |     | we can        | see from | the Figure  | 16,   | there | is a       | trade-off | between |
| --------- | --- | ------- | ------ | --- | --- | --- | --- | ------------- | -------- | ----------- | ----- | ----- | ---------- | --------- | ------- |
| evaluated | in  | Section | 3.1.2. |     |     |     |     |               |          |             |       |       |            |           |         |
|           |     |         |        |     |     |     |     | the precision |          | and recall, | which | is    | controlled | by the    | times   |
Similarly,wecanalsoobtainawarninglineoftheposition-
|             |     |           |          |        |     |          |        | of the standard |     | deviations | (i.e.  | α   | in Eqn.  | (4)).      | We also |
| ----------- | --- | --------- | -------- | ------ | --- | -------- | ------ | --------------- | --- | ---------- | ------ | --- | -------- | ---------- | ------- |
| ing number. |     | We define | the time | series | of  | position | number |                 |     |            |        |     |          |            |         |
|             |     |           |          |        |     |          |        | aggregate       | the | precision, | recall | and | F1-score | of the six | POIs    |
asQ={q(t)},andthepeakvalueofpositioningnumberfor
|     |     |     |     |     |     |     |     | together, | and | illustrate | the average |     | measures | in Figure | 17. |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | ---------- | ----------- | --- | -------- | --------- | --- |
date d is pq(d):
|     |     |     |     |     |     |     |     | 3.2 Machine |     | learning |     | model | for | risk control |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | -------- | --- | ----- | --- | ------------ | --- |
24(d+1)
|     |     |     | pq(d)= | max q(t) |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------ | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ofthepotentialcrowddisasters
t=24d
We also assume that pq(d) follows log-normal distribution, We also develop a machine learning model to utilize the
i.e.: map query data, historical positioning data and other in-
|     |     |     |     |     |     |     |     | formation | available | in  | Baidu | map to | predict | the future | hu- |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --- | ----- | ------ | ------- | ---------- | --- |
2
φ(d)=log(pq(d))∼N(µ pq ,σ p q ) (5) mandensityinanarea. Suchpredicteddensitycanbetaken
|     |         |            |            |     |     |         |     | as a quantitative |     | measure | to  | assess | the potential | risk | of a |
| --- | ------- | ---------- | ---------- | --- | --- | ------- | --- | ----------------- | --- | ------- | --- | ------ | ------------- | ---- | ---- |
| and | we have | the sample | estimation | of  | µˆ  | and σˆ2 | :   |                   |     |         |     |        |               |      |      |
pq pq crowd disaster. The intuition is that the probability of a
364 crowd disasters is directly related with the human density:
1 (cid:88)
µˆ = log(pq(d)) (6) thehumandensityisanecessary(thoughnotsufficient)con-
pq 365
|     |     |     |     |     |     |     |     | dition for | a crowd | disaster. |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ------- | --------- | --- | --- | --- | --- | --- |
d=0
1 364
|     | σˆ2 | =   | (cid:88) | (log(pq(d))−µˆ |     | )2  | (7) | 3.2.1 | Problemdefinition |     |     |     |     |     |     |
| --- | --- | --- | -------- | -------------- | --- | --- | --- | ----- | ----------------- | --- | --- | --- | --- | --- | --- |
|     |     | pq  |          |                |     | pq  |     |       |                   |     |     |     |     |     |     |
365−1
|     |     |     | d=0 |     |     |     |     | Let us | denote | M   | = m(t) | and | Q = | q(t),t ∈ | [0,...,t ] |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | ------ | --- | ------ | --- | --- | -------- | ---------- |
|     |     |     |     |     |     |     |     |        |        | tc  |        |     | tc  |          | c          |
astimeseriesofmapquerynumberandtimeseriesofposi-
Inthispaper,thewarninglineofpositioningnumberisfixed
|      |          |           |     |     |     |     |     | tioningnumberbeforetimet |                  |     |        | inaspecificarea,respectively. |      |                   |     |
| ---- | -------- | --------- | --- | --- | --- | --- | --- | ------------------------ | ---------------- | --- | ------ | ----------------------------- | ---- | ----------------- | --- |
| as ω | q =µˆ pq | +3σˆ pq . |     |     |     |     |     |                          |                  |     | c      |                               |      |                   |     |
|      |          |           |     |     |     |     |     | We set                   | time granularity |     | to one | hour                          | with | a fine resolution |     |
Finally,ourdecisionmethodcanbeformallydescribedby
|           |        |     |     |     |     |     |     | and statistical |       | significance. | And      | let    | f(M | ,Q ) denote  | the |
| --------- | ------ | --- | --- | --- | --- | --- | --- | --------------- | ----- | ------------- | -------- | ------ | --- | ------------ | --- |
| following | lemma: |     |     |     |     |     |     |                 |       |               |          |        | tc  | tc           |     |
|           |        |     |     |     |     |     |     | prediction      | model | with          | two time | series | as  | inputs, then | the |
Lemma positioning number at next time q(t +1) can be estimated
|     | 3.1. | Ifm(t)≥ω | m ,thenwehaveq(t+∆)≥ω |     |     |     | q and |     |     |     |     |     | c   |     |     |
| --- | ---- | -------- | --------------------- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
as:
| 1≤∆≤T |     | with high | probability, | where | T   | is a limited | time |     |     |     |     |     |     |     |     |
| ----- | --- | --------- | ------------ | ----- | --- | ------------ | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
period.
|                                                   |     |     |     |     |     |     |     |     | q(t | c +1)≈qˆ(t | c +1)=f(M |     | tc  | ,Q tc ) | (8) |
| ------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --------- | --- | --- | ------- | --- |
| Inourfollowingdemonstrationsandevaluations,wesetT |     |     |     |     |     |     | =   |     |     |            |           |     |     |         |     |
Thus,ourobjectiveistotrainapredictionmodelf(·),based
3 (hours).
onhistoricalmapquerydataandpositioningdata,toaccur-
|       |                                  |     |     |     |     |     |     | atelypredictthepositioningnumberinnexttimeq(t |     |     |     |     |     |     | +1). |
| ----- | -------------------------------- | --- | --- | --- | --- | --- | --- | --------------------------------------------- | --- | --- | --- | --- | --- | --- | ---- |
| 3.1.1 | Demonstrationofthedecisionmethod |     |     |     |     |     |     |                                               |     |     |     |     |     |     | c    |
3.2.2 ModelandFeatureselection
2http://www.goal.com/en-za/match/
real-madrid-vs-milan/2032786/report Thepositioningnumberpredictiontaskcanbemodeledas
3http://www.springcocoon.com/html/CN/ssyc/hdgl/ aregressionproblem,wherethepositioningnumberinnext
201504/07847.html hourq(t +1)isthetargetvalue. AGBDT(GradientBoost-
c
4http://www.n-s.cn/ssyc/1/ ing Decision Tree) model, which is an effective and widely
5http://lplive.net/shows/db/2015/20150726 adopted ensemble machine learning technique, is employed

(a)ShanghaiBundin2014/12/31 (b)ShanghaiStadiumin2015/07/30 (c)ShenzhenBaySportsCenterin2015/04/25
Figure 12: An illustration of the decision method for crowd anomaly prediction with map query data on
Baidu map in Shanghai and Shenzhen. If the map query number is larger than a warning line, we will invoke
a warning for crowd anomaly in the following several hours (see Lemma 3.1). From the figure we can see
that the event warning can be sent 1∼3 hours before the positioning number surpassing its warning line. The
corresponding events are (a) 2014 Shanghai Stampede, (b) the International Champions–Real Madrid vs AC
Milan1 and (c) TVXQ! special live tour T1story in Shenzhen 2.
(a)ShanghaiBundin2014/12/31 (b)ShanghaiStadiumin2015/07/30 (c)ShenzhenBaySportsCenterin2015/04/25
Figure13: ThemapquerynumberandthepositioningnumberontheBaidumapcorrespondingtotheevents
of Shanghai and Shenzhen shown in Figure 12.
(a)ForbiddenCityin2015/05/01 (b)BeijingNationalStadiumin2015/10/07 (c)BeijingWorkers’Stadiumin2015/07/26
Figure 14: An illustration of the decision method for crowd anomaly prediction with map query data on
Baidu map in Beijing (similar with Figure 12). If the map query number is larger than a warning line, we
will invoke a warning for crowd event in the following several hours (see Lemma 3.1). From the figure we
can see that the event warning can be sent 1∼3 hours before the positioning number surpassing its warning
line. The corresponding events are (a) International Workers’ Day, (b) Finals of the Voice of China3 and (c)
the Hunting Party Chinese Tour4.
(a)ForbiddenCityin2015/05/01 (b)BeijingNationalStadiumin2015/10/07 (c)BeijingWorkers’Stadiumin2015/07/26
Figure 15: The map query number and positioning number on the Baidu map corresponding to the events
of Beijing shown in Figure 14.

(a) Shanghai Bund (b) Shanghai Stadium (c) Shenzhen Bay Sports Center
(d) Forbidden City (e) Beijing National Stadium (f) Beijing Workers’ Stadium
Figure 16: The precision, recall and F1-score for crowd anomaly prediction with map query data in different
| places | with different |            | times | (i.e.  | α) of standard |          | deviations. |          |             |          |               |              |                 |     |
| ------ | -------------- | ---------- | ----- | ------ | -------------- | -------- | ----------- | -------- | ----------- | -------- | ------------- | ------------ | --------------- | --- |
|        |                |            |       |        |                |          |             |          | Table 1:    | Feature  | Instruction   |              |                 |     |
|        |                |            |       |        |                |          |             | ID Name  | Feature     | describe |               |              |                 |     |
|        |                |            |       |        |                |          |             | 1 PN1    | positioning | number   |               | 1 hour ago   |                 |     |
|        |                |            |       |        |                |          |             | .... ... | ...         |          |               |              |                 |     |
|        |                |            |       |        |                |          |             | 4 PN4    | positioning | number   |               | 4 hours ago  |                 |     |
|        |                |            |       |        |                |          |             | 5 PNS1   | positioning | number   |               | at same hour | 1 day           | ago |
|        |                |            |       |        |                |          |             | ... ...  | ...         |          |               |              |                 |     |
|        |                |            |       |        |                |          |             | 11 PNS7  | positioning | number   |               | at same hour | 7 day           | ago |
|        |                |            |       |        |                |          |             | 12 MQ1   | map query   | number   |               | 1 hour ago   |                 |     |
|        |                |            |       |        |                |          |             | 13 MQ2   | map query   | number   |               | 2 hour ago   |                 |     |
|        |                |            |       |        |                |          |             | 14 MQY   | map query   | number   |               | in 20:00 -   | 24:00 yesterday |     |
|        |                |            |       |        |                |          |             | 15 CT1   | current     | time     | is 1 o’clock  | (bool)       |                 |     |
|        |                |            |       |        |                |          |             | ... ...  | ...         |          |               |              |                 |     |
|        |                |            |       |        |                |          |             | 38 CT24  | current     | time     | is 24 o’clock | (bool        | value)          |     |
|        |                |            |       |        |                |          |             | 39 TW1   | today is    | Monday   | (bool         | value)       |                 |     |
|        |                |            |       |        |                |          |             | ... ...  | ...         |          |               |              |                 |     |
| Figure | 17: The        | precision, |       | recall | and            | F1-score | for         |          |             |          |               |              |                 |     |
|        |                |            |       |        |                |          |             | 45 TW7   | today is    | Sunday   | (bool         | value)       |                 |     |
| crowd  | anomaly        | prediction |       | with   | map            | query    | data        |          |             |          |               |              |                 |     |
|        |                |            |       |        |                |          |             | 46 WD    | today is    | weekend  | (bool         | value)       |                 |     |
averaged in six POIs (which are Shanghai Bund, 47 HD today is holiday (bool value)
| Shanghai       | Stadium, |           | Shenzhen |          | Bay | Sports  | Cen- |     |     |     |     |     |     |     |
| -------------- | -------- | --------- | -------- | -------- | --- | ------- | ---- | --- | --- | --- | --- | --- | --- | --- |
| ter, Forbidden |          | City,     | Beijing  | National |     | Stadium | and  |     |     |     |     |     |     |     |
| Beijing        | Workers’ | Stadium). |          |          |     |         |      |     |     |     |     |     |     |     |
Foraforementioned6differentPOIs(ShanghaiBund,Shang-
|         |          |          |     |        |            |     |          | hai Stadium, | Shenzhen          | Bay     | Sports | Center, Forbidden |           | City, |
| ------- | -------- | -------- | --- | ------ | ---------- | --- | -------- | ------------ | ----------------- | ------- | ------ | ----------------- | --------- | ----- |
|         |          |          |     |        |            |     |          | Beijing      | National Stadium, | Beijing |        | Workers’          | Stadium), | we    |
| for the | task. In | the GBDT |     | model, | we extract | 47  | features |              |                   |         |        |                   |           |       |
train6distinctivepositioningnumberpredictionmodelsfor
| from two | time | series M | and | Q for | the | prediction | task. |     |     |     |     |     |     |     |
| -------- | ---- | -------- | --- | ----- | --- | ---------- | ----- | --- | --- | --- | --- | --- | --- | --- |
tc tc them based on the data in 60 days before the event in each
| The details | of the | features | is  | describe | in Table | 1.  |     |            |                 |        |           |               |              |     |
| ----------- | ------ | -------- | --- | -------- | -------- | --- | --- | ---------- | --------------- | ------ | --------- | ------------- | ------------ | --- |
|             |        |          |     |          |          |     |     | POI. As    | we can see from | Figure | 18,       | the predicted | position-    |     |
|             |        |          |     |          |          |     |     | ing number | of our model    | is     | very near | to the        | real number. |     |
3.2.3 Experiments
Thatistosay,themodelprovidesareliableonehourahead

(a)ShanghaiBundin2014/12/31 (b)ShanghaiStadiumin2015/07/30 (c)ShenzhenBaySportsCenterin2015/04/25
(d)ForbiddenCityin2015/05/01 (e)BeijingNationalStadiumin2015/10/07 (f)BeijingWorkers’Stadiumin2015/07/26
Figure 18: The predicted positioning number and real positioning number on the Baidu map corresponding
| to the aforementioned |              | events.                       |       |     |     |     |     |
| --------------------- | ------------ | ----------------------------- | ----- | --- | --- | --- | --- |
| predictioninthe6POIs. |              | Webelievethepositioningnumber |       |     |     |     |     |
| prediction            | model can be | extended to other             | POIs. |     |     |     |     |
Figure 19: The feature importance rankings in pre- Figure 20: The Mean Absolute Error (MAE) of the
diction model.
|     |     |     |     | predictionmodel. | Redlineistheresultofthemodel |     |     |
| --- | --- | --- | --- | ---------------- | ---------------------------- | --- | --- |
withfeaturesinTable1,andbluelineistheonewith
| Furthermore,  | we evaluated        | the importance   | of all        | features  |               |                 |               |
| ------------- | ------------------- | ---------------- | ------------- | --------- | ------------- | --------------- | ------------- |
|               |                     |                  |               | features  | in Table 1    | but without map | query related |
| in prediction | model. The          | top 10 important | features      | is illus- |               |                 |               |
|               |                     |                  |               | features, | and y denotes | the MAE         | score         |
| trated in     | Figure 19 (feature  | description      | is in Table   | 1). We    |               |                 |               |
| calculate     | the Gini importance | score for        | each feature: | the       |               |                 |               |
| higher the    | score is, the more  | important        | the feature   | is [4].   |               |                 |               |
As we can see from Figure 19,“PN1 (positioning number 1 FromtheimportancerankinginFigure19,wecanseefea-
hour ago)”and“MQ1 (map query number 1 hour ago)”are tures from map query data are a vital part for positioning
twomostimportantfeaturesinourmodel,whichisconsist- number prediction. In order to test the essentiality of map
ent with our intuition. It is worth noting that“MQY (map querydatafortheprediction,wefurtherdesignacomparat-
querynumberin20:00-24:00yesterday)”isalsoanimport- ive experiment where two prediction models are evaluated:
ance feature as many people prefer to planing their routine one with features extracted from map query data and the
in the night before. other without. Then, we can directly capture the import-

anceofmapquerydatabyquantitymeasuretheprediction [4] L. Breiman. Random forests. Machine learning,
error of two models. We use Mean Absolute Error (MAE) 45(1):5–32, 2001.
| as evaluation | metrics |     | to measure | how | close | predictions | are |                   |             |                |             |
| ------------- | ------- | --- | ---------- | --- | ----- | ----------- | --- | ----------------- | ----------- | -------------- | ----------- |
|               |         |     |            |     |       |             |     | [5] A. C. Gallup, | J. J. Hale, | D. J. Sumpter, | S. Garnier, |
to the real positioning numbers. As the experiment result A. Kacelnik, J. R. Krebs, and I. D. Couzin. Visual
showninFigure20,theperformanceofmodelwiththemap attention and the acquisition of information in human
query features is superior than the model without the map crowds. Proceedings of the National Academy of
query features. To sum up, map query features play a vital Sciences, 109(19):7245–7250, 2012.
role in accurate positioning number prediction. [6] M. C. Gonzalez, C. A. Hidalgo, and A.-L. Barabasi.
|     |     |     |     |     |     |     |     | Understanding | individual | human mobility | patterns. |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------- | ---------- | -------------- | --------- |
4. CONCLUSION
|     |     |     |     |     |     |     |     | Nature, 453(7196):779–782, |     | 2008. |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------------------- | --- | ----- | --- |
Themanagementofunexpectedhugehumancrowdevents [7] P. J. Harding, S. Gwynne, and M. Amos. An early
isachallengingbutseriousproblemforpublicsafety,whereas warning method for crush. arXiv preprint
poor management of such events may led to unfortunate arXiv:1008.2160, 2010.
deadly stampedes. With the help of the big data gener- [8] D. Helbing, A. Johansson, and H. Z. Al-Abideen.
|                   |       |         |         |             |          |               |     | Dynamics | of crowd disasters:     | An empirical | study. |
| ----------------- | ----- | ------- | ------- | ----------- | -------- | ------------- | --- | -------- | ----------------------- | ------------ | ------ |
| ated on           | Baidu | map, we | propose | a           | solution | for improving |     |          |                         |              |        |
|                   |       |         |         |             |          |               |     | Physical | review E, 75(4):046109, | 2007.        |        |
| the effectiveness |       | of the  | crowd   | management. |          | The novelty   | of  |          |                         |              |        |
the solution lies in an objective fact that many people will [9] M. Pretorius, S. Gwynne, and E. R. Galea. Large
search on Baidu map to plan their itineraries. This inform- crowd modelling: an analysis of the duisburg love
ation indicated by anonymous users of Baidu map provides parade disaster. Fire and Materials, 2013.
promising and compelling advantages for us to invoke early [10] C. M. Schneider, V. Belik, T. Couronn´e, Z. Smoreda,
warning for possible crowd events. Thus, we deploy a deep and M. C. Gonz´alez. Unravelling daily human
studyforthecrowdanomalypredictionwithresortingtothe mobility motifs. Journal of The Royal Society
| helpoftheBaidumapdata. |     |     | Ourproposedsolutionincludes |     |     |     |     |            |                  |       |     |
| ---------------------- | --- | --- | --------------------------- | --- | --- | --- | --- | ---------- | ---------------- | ----- | --- |
|                        |     |     |                             |     |     |     |     | Interface, | 10(84):20130246, | 2013. |     |
aqualitativedecisionmethodtoperceivethecrowdanomaly
|     |     |     |     |     |     |     |     | [11] J.ZhengandL.M.Ni.Anunsupervisedframeworkfor |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------------------------------------ | --- | --- | --- |
aswellasaquantitativepredictionmethodtoassesstherisk
|     |     |     |     |     |     |     |     | sensing individual | and cluster | behavior | patterns from |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------ | ----------- | -------- | ------------- |
ofthecrowdevent. Webelievethesuccessfuldeploymentof human mobile data. In Ubicomp, pages 153–162, 2012.
our method can bring many benefits to our society. [12] J. Zhou, K. A. Tung, W. Wu, and W. S. Ng. A
It is worth mentioning that we have developed an early semi-lazy approach to probabilistic path prediction in
warning system for human crowds based on the aforemen- dynamic environments. In KDD, pages 748–756, 2013.
| tioned decision |          | method    | and prediction |           | model.  | A complete |        |     |     |     |     |
| --------------- | -------- | --------- | -------------- | --------- | ------- | ---------- | ------ | --- | --- | --- | --- |
| demonstration   |          | video of  | the system     |           | can be  | visited5,  | and a  |     |     |     |     |
| snapshot        | is shown | in Figure | 21.            |           |         |            |        |     |     |     |     |
| Figure          | 21: A    | snapshot  | of             | the early | warning |            | system |     |     |     |     |
| for human       | crowds   |           |                |           |         |            |        |     |     |     |     |
5. REFERENCES
| [1] Investigation |     | report | of 2014 | shanghai | stampede |     | event. |     |     |     |     |
| ----------------- | --- | ------ | ------- | -------- | -------- | --- | ------ | --- | --- | --- | --- |
http://www.shjcw.gov.cn/2015jjw/n2230/n2237/
u1ai51007.html.
| [2] S. Ali     | and   | M. Shah.           | Floor | fields      | for tracking | in          | high |     |     |     |     |
| -------------- | ----- | ------------------ | ----- | ----------- | ------------ | ----------- | ---- | --- | --- | --- | --- |
| density        | crowd | scenes.            | In    | ECCV,       | pages        | 1–14. 2008. |      |     |     |     |     |
| [3] K. Ashok.  |       | Estimation         | and   | prediction  | of           |             |      |     |     |     |     |
| time-dependent |       | origin-destination |       |             | flows.       | PhD thesis, |      |     |     |     |     |
| Massachusetts  |       | Institute          | of    | Technology, |              | 1996.       |      |     |     |     |     |
6http://www.iqiyi.com/w%5f19rrpwo1mt.html#vfrm=2-3-
0-1