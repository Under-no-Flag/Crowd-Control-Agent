Journal of Intelligent Transportation Systems
Technology, Planning, and Operations
ISSN: 1547-2450 (Print) 1547-2442 (Online) Journal homepage: www.tandfonline.com/journals/gits20
Controlling passenger flow to mitigate the effects
of platform overcrowding on train dwell time
Sunhyung Yoo, Hyun Kim, Wongil Kim, Namsun Kim & Jinwoo (Brian) Lee
To cite this article: Sunhyung Yoo, Hyun Kim, Wongil Kim, Namsun Kim & Jinwoo (Brian)
Lee (2022) Controlling passenger flow to mitigate the effects of platform overcrowding
on train dwell time, Journal of Intelligent Transportation Systems, 26:3, 366-381, DOI:
10.1080/15472450.2020.1853539
To link to this article: https://doi.org/10.1080/15472450.2020.1853539
Published online: 07 Dec 2020.
Submit your article to this journal
Article views: 1123
View related articles
View Crossmark data
Citing articles: 24 View citing articles
Full Terms & Conditions of access and use can be found at
https://www.tandfonline.com/action/journalInformation?journalCode=gits20

JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS
2022,VOL.26,NO.3,366–381
https://doi.org/10.1080/15472450.2020.1853539
REVIEW
Controlling passenger flow to mitigate the effects of platform overcrowding
| on train | dwell |        | time |     |          |      |          |      |       |        |         |     |      |     |     |
| -------- | ----- | ------ | ---- | --- | -------- | ---- | -------- | ---- | ----- | ------ | ------- | --- | ---- | --- | --- |
|          | Yooa  |        | Kimb |     |          | Kimc |          | Kimd |       |        |         |     | Leea |     |     |
| Sunhyung |       | , Hyun |      |     | , Wongil |      | , Namsun |      | , and | Jinwoo | (Brian) |     |      |     |     |
aCity Planning,School ofBuilt Environment, Faculty ofBuilt Environment, University ofNew SouthWales,Sydney, NSW,Australia;
bIndustryAcademic CooperationFoundation, KoreaNational Universityof Transportation,Chungju, SouthKorea;cR&DProject
Planning Group7, InnovativeGrowth Department,Korea Agency for InfrastructureTechnology Advancement(KAIA), Anyang, South
Korea; dDepartment ofPoliceScience Institute, Korea NationalPoliceUniversity, Yongin,SouthKorea
| ABSTRACT |     |     |     |     |     |     |     |     |     |     |     | ARTICLEHISTORY |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --- | --- | --- |
This paper presents a cost-effective strategy to reduce train delays by controlling passenger Received25February2020
Revised13November2020
flow at the station entry. When a scheduled dwell time delay is likely to occur, the strategy
Accepted17November2020
reduces the number of passengers entering the platform by slowing down the opening
speed of the automated fare collection (AFC) gates. The dwell time of the next train is pre-
KEYWORDS
dicted to enable proactive passenger flow control. A linear dwell time model is developed
Passengerflowcontrol;rail
for the control strategy using empirical data from the Gangdong-Gu Office station of Seoul platformcrowding;train
Metro, South Korea. The strategy is tested using simulation in two different settings against delays;traindwelltime
the base case with no passenger flow control. The results show the passenger flow control
reduced the frequency of scheduled dwell time delays, butit also caused severe congestion
in the AFC gate area. While the strategy appears to transfer the location of the overcrowd-
ing problem, it is safer and easier to manage congestion in the gate area than on the plat-
form. Coordinating the passenger flow control strategy across a network could reduce
scheduled dwell time delays and passenger travel times and improve rail capacity and reli-
abilitymorecost-effectivelythaninfrastructuresolutions.
1. Introduction passengers including safety and security, anxiety and
|              |                  |          |              |          |              |                 |          | stress,          | feelings | of exhaustion, |       |          | invasion | of personal |         |
| ------------ | ---------------- | -------- | ------------ | -------- | ------------ | --------------- | -------- | ---------------- | -------- | -------------- | ----- | -------- | -------- | ----------- | ------- |
| The high     | and              | growing  | passenger    |          | demand       | for             | urban    |                  |          |                |       |          |          |             |         |
|              |                  |          |              |          |              |                 |          | space, potential |          | ill-health,    | and   | late     | arrival  | at workpla- |         |
| rail travel  | can              | cause    | significant  | delays   | in           | services        | that     |                  |          |                |       |          |          |             |         |
|              |                  |          |              |          |              |                 |          | ces (Cheng,      | 2010;    | Cox            | et    | al.,     | 2006;    | Doggett     | et al., |
| affect       | the reliability, |          | punctuality, |          | and          | capacity        | of       |                  |          |                |       |          |          |             |         |
|              |                  |          |              |          |              |                 |          | 2004; Fickling   |          | et al.,        | 2008; | Gripsrud | &        | Hjorthol,   | 2012;   |
| metropolitan | rail             | systems. |              | The      | implications |                 | of train |                  |          |                |       |          |          |             |         |
|              |                  |          |              |          |              |                 |          | Li & Wong,       | 1994;    | Mahudin        |       | et al.,  | 2011;    | Wardman     | &       |
| delay        | are relatively   |          | well         | explored | in           | the literature. |          |                  |          |                |       |          |          |             |         |
Delays can spread to the following trains and reduce Whelan, 2011). In general, the utility or competitive-
|                        |       |           |          |        |              |        |         | ness of        | public | transit |     | declines |     | as overcrowd- |     |
| ---------------------- | ----- | --------- | -------- | ------ | ------------ | ------ | ------- | -------------- | ------ | ------- | --- | -------- | --- | ------------- | --- |
| the passenger-carrying |       |           | capacity |        | of an        | entire | line or |                |        |         |     |          |     |               |     |
|                        |       |           |          |        |              |        |         | ing increases. |        |         |     |          |     |               |     |
| network                | (Yuan | & Hansen, |          | 2007). | An empirical |        | study   |                |        |         |     |          |     |               |     |
by Sørensen et al. (2017) on Norwegian Dovre Line Train delay may be the result of rail infrastructure
|           |            |        |         |          |             |     |          | problems | such    | as train, | track,        |     | and     | signaling | faults. |
| --------- | ---------- | ------ | ------- | -------- | ----------- | --- | -------- | -------- | ------- | --------- | ------------- | --- | ------- | --------- | ------- |
| showed    | that about | 30%    | of      | knock-on | delays      |     | involved |          |         |           |               |     |         |           |         |
|           |            |        |         |          |             |     |          | External | factors | such      | as unexpected |     | extreme | weather   |         |
| more than | three      | trains | causing | an       | exponential |     | increase |          |         |           |               |     |         |           |         |
in the delay time and decrease in capacity utilization. conditions or accidents sometimes cause train delays
Inefficient capacity utilization negatively affects the (Preston et al., 2009). However, most delays occur
|         |             |     |           |     |         |            |     | during | passenger | service | (boarding |     | and | alighting) | at  |
| ------- | ----------- | --- | --------- | --- | ------- | ---------- | --- | ------ | --------- | ------- | --------- | --- | --- | ---------- | --- |
| service | reliability | and | stability |     | of rail | operations |     |        |           |         |           |     |     |            |     |
(Goverde, 2010). busy railway stations (Olsson & Haugland, 2004). The
Train delay not only increases the travel time and length of train dwell time at a station is related to
|           |     |              |     |        |      |            |     | many variables, |     | but the | two | dominant |     | factors | are the |
| --------- | --- | ------------ | --- | ------ | ---- | ---------- | --- | --------------- | --- | ------- | --- | -------- | --- | ------- | ------- |
| wait time | of  | train users, |     | but it | also | influences | the |                 |     |         |     |          |     |         |         |
degree of congestion in train carriages and on plat- number of boarding passengers and the number of
forms. As a related impact, overcrowded stations and alighting passengers (Lam et al., 1998; Wiggenraad,
trains can cause personal and social problems for 2001). Congestion in train carriages or on platforms
CONTACTJinwoo(Brian)Lee brian.j.lee@unsw.edu.au CityPlanning,SchoolofBuiltEnvironment,FacultyofBuiltEnvironment,UniversityofNew
SouthWales,Sydney2052,NSW,Australia.
(cid:1)2020Taylor&FrancisGroup,LLC

|     |     |     |     |     |     |     |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     |     |     |     | 367 |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --- |
also has a major impact on train dwell time (Douglas, widely used for payment in stations across the world.
2012; Lee et al., 2018; Lin & Wilson, 1992; Puong, Passenger flow can be controlled by adjusting the
2000; Weston, 1989). Harris (1994) and Li et al. entry speed of AFC gates. This strategy determines
(2016) also showed that train design factors such as the passenger entry flow (into the platform area) so
the types of trains and widths of doors affect the rate that predicted train dwell time does not exceed the
of alighting and boarding. scheduled dwell time. A linear dwell time model is
The literature covers both the causes and implica- developed for the control strategy using empirical data
tions of train delay, but there has been relatively little collected from the Gangdong-Gu Office station of
|           |        |     |          |        |           |     |     | Seoul Metro, | South Korea. |     |     |     |     |     |
| --------- | ------ | --- | -------- | ------ | --------- | --- | --- | ------------ | ------------ | --- | --- | --- | --- | --- |
| attention | on how | to  | mitigate | delay. | Solutions |     | can |              |              |     |     |     |     |     |
include infrastructure improvements, pricing to man- The paper is organized as follows. Section 2 is a lit-
age demand, and passenger behavioral change. erature review on passenger management and dwell
|            |         |           |     |           |     |            |     | time models. | Section | 3 describes |     | the empirical |     | data |
| ---------- | ------- | --------- | --- | --------- | --- | ---------- | --- | ------------ | ------- | ----------- | --- | ------------- | --- | ---- |
| Increasing | service | frequency |     | is simple | and | effective, |     |              |         |             |     |               |     |      |
but it usually requires an expansion of railway infra- and presents a train dwell time model. Section 4
structure which is costly and has a long lead time to presents the passenger flow control strategy and tests
order more trains (Abril et al., 2008; Andersson et al., it on a virtual simulation model to validate its effect-
2014; Douglas, 2012; Saulwick, 2014). Alternatively, iveness. Section 5 provides and discusses the simula-
|            |     |      |          |     |               |     |     | tion results | including | practical | applications |     |     | of the |
| ---------- | --- | ---- | -------- | --- | ------------- | --- | --- | ------------ | --------- | --------- | ------------ | --- | --- | ------ |
| the demand | for | rail | services | can | be controlled |     | by  |              |           |           |              |     |     |        |
adjusting fares by time of day to achieve peak spread- strategy and limitations. Section 6 concludes with rec-
ing (Litman, 2017; McCollom & Pratt, 2004; Paulley ommendations for future research.
et al., 2006).
| Passengers’   | behavior      |                | on   | platforms  | can    | contribute   | to  |               |            |                |     |       |        |        |
| ------------- | ------------- | -------------- | ---- | ---------- | ------ | ------------ | --- | ------------- | ---------- | -------------- | --- | ----- | ------ | ------ |
|               |               |                |      |            |        |              |     | 2. Literature | review     |                |     |       |        |        |
| train delay   | as passengers |                | tend | to         | spread | out unevenly |     |               |            |                |     |       |        |        |
|               |               |                |      |            |        |              |     | 2.1. Train    | dwell time | models         |     |       |        |        |
| on platforms. |               | In particular, |      | passengers |        | waiting      | on  |               |            |                |     |       |        |        |
| platforms     | prefer        | to position    |      | themselves | near   | platform     |     |               |            |                |     |       |        |        |
|               |               |                |      |            |        |              |     | Train dwell   | time, or   | train standing |     | time, | refers | to the |
entrances near stairs or escalators rather than spread- duration of time from the moment of train arrival at
| ing evenly | along      | the | platform |            | (Krstanoski, |           | 2014; |           |                    |     |            |      |            |      |
| ---------- | ---------- | --- | -------- | ---------- | ------------ | --------- | ----- | --------- | ------------------ | --- | ---------- | ---- | ---------- | ---- |
|            |            |     |          |            |              |           |       | a station | to the moment      | of  | departure. | It   | is defined | as   |
| Wirasinghe | & Szplett, |     | 1984).   | At outdoor |              | stations, | pas-  |           |                    |     |            |      |            |      |
|            |            |     |          |            |              |           |       | the sum   | of two components: |     | function   | time | and        | pas- |
sengers prefer to position themselves under shelters senger service time. Function time is a time buffer
| (Hale & | Miller, | 2013). | Ahn | et al. | (2016) | proposed | a   |          |                   |     |        |         |     |      |
| ------- | ------- | ------ | --- | ------ | ------ | -------- | --- | -------- | ----------------- | --- | ------ | ------- | --- | ---- |
|         |         |        |     |        |        |          |     | allowing | for door opening, |     | safety | checks, | and | door |
real-time guidance strategy to inform passengers about closing. Passenger service time is typically the period
platform positions where the occupancy of arriving from door opening to the completion of passenger
| train carriages |     | is low | to  | reduce | passenger | boarding |     |          |                |          |      |     |         |      |
| --------------- | --- | ------ | --- | ------ | --------- | -------- | --- | -------- | -------------- | -------- | ---- | --- | ------- | ---- |
|                 |     |        |     |        |           |          |     | boarding | and alighting. | Function | time | is  | usually | pre- |
time. The uneven passenger distribution on railway sented as a fixed figure in a dwell time model. On the
platforms must be considered when addressing other hand, passenger service time varies from one
train delay.
|     |     |     |     |     |     |     |     | train door | to another | due to | numerous | factors |     | includ- |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | ------ | -------- | ------- | --- | ------- |
Scheduled dwell time delays and their impacts on ing the number of boarding passengers and the num-
rail systems is a significant issue recognized in the lit- ber of alighting passengers. The dwell time models in
erature. The literature also provides insights into the the literature typically aim to predict the length of
passenger behaviors likely to be related to the dwell passenger service time to help scheduling and timeta-
| time length | (Ahn | et  | al., 2016; | Hale | &   | Miller, | 2013; |            |               |     |         |       |     |         |
| ----------- | ---- | --- | ---------- | ---- | --- | ------- | ----- | ---------- | ------------- | --- | ------- | ----- | --- | ------- |
|             |      |     |            |      |     |         |       | bling (Guo | et al., 2017; | Lam | et al., | 1998; | Sun | et al., |
Krstanoski, 2014; Wirasinghe & Szplett, 1984). 2019; Wiggenraad, 2001; Wirasinghe & Szplett, 1984).
Conventional solutions such as infrastructure Earlier dwell time models only reflected the num-
| improvements |     | are costly, |     | and the | existing | literature |     |        |               |          |            |     |     |         |
| ------------ | --- | ----------- | --- | ------- | -------- | ---------- | --- | ------ | ------------- | -------- | ---------- | --- | --- | ------- |
|              |     |             |     |         |          |            |     | ber of | alighting and | boarding | passengers |     | to  | predict |
rarely explores cost-effective approaches to mitigate passenger service time (Lam et al., 1998; Wirasinghe
delays by improving railway and station operations. & Szplett, 1984). Wirasinghe and Szplett (1984) pre-
This paper presents a new approach to address sented a linear regression model to estimate the pas-
train delay by controlling passenger flow at the entry senger service time for each train door. The
to stations. The number of boarding passengers is a maximum service time from all the doors was then
dominant factor that determines the length of train added to the function time to estimate a train’s dwell
dwell time, so the train dwell time can be managed by time. A similar model was proposed by Lam et al.
controlling the passenger flow entering the platform (1998) for passenger service time prediction with an
area. Automated fare collection (AFC) gates are assumption of spatially uniform distribution of

368 S.YOOETAL.
boarding and alighting passengers across the train National Audit Office of London (Burr et al., 2008)
doors. Later, Jong and Chang (2011) proposed two reported that in 2006–2007 nearly 800,000 train delays
different dwell time models by separating trains into caused 14 million minutes of travel time delays and
commuting and express lines. more than £1,000 million of increased travel costs to
Other studies attempted to capture the congestion users of the railway network of Great Britain. These
effect as an interference factor between conflicting estimates calculated how many minutes of people’s
passenger movements of alighting and boarding. This time would be saved without delays, and the calcu-
congestion factor was firstly proposed for the London lated times were multiplied by the monetary value
Underground Limited (LUL) model by Weston each person made while not delayed. Stringer (2017)
(1989). Other researchers including Lin and Wilson estimated that the economic cost of subway delays in
(1992), Puong (2000), and Douglas (2012) extended New York could be as high as US$389 million per
the idea to other types of conflicts with standing pas- year if passengers need to wait 20min for a major
sengers in a train carriage or waiting passengers on delay calculated using the average New York City
the platform. wage of US$34 per hour.
Harris (1994) and Li et al. (2016) also included a Overcrowded trains and railway platforms can also
design factor in a dwell time model. Harris (1994) have many sensory, psychological, and social impacts
included the width of train doors to reflect its effect on passengers. Possible impacts include the percep-
on the rate of passenger alighting and boarding. Li tions of growing anxiety (Cheng, 2010), risk to per-
et al. (2016) attempted to predict train dwell time by sonal safety and security like sexual assaults (Cox
using information that is readily available in real time. et al., 2006), an invasion of privacy (Wardman &
Their linear regression model contained explanatory Whelan, 2011), stress and feeling of exhaustion
variables such as the length of the train, the dwell (Mahudin et al., 2011, 2012), late arrival at work
times of the arriving train at previous stations, and (Mahudin et al., 2011), possible ill-health (Cox et al.,
the dwell times of previous trains at the cur- 2006; Doggett et al., 2004; Li & Wong, 1994; Mahudin
rent station. et al., 2011), and a possible loss in productivity for
passengers who cannot work while standing on a train
(Fickling et al., 2008; Gripsrud & Hjorthol, 2012). For
2.2. Demand and passenger management
the last and transfer station of a metro line, Munoz
Frequent train delays from a high number of passen- et al. (2018) suggested a way to clear the platform
gers urge railway operators to provide extra services more quickly by separating two different groups of
to meet the demand (Olsson & Haugland, 2004; passengers with a platform gate.
Sørensen et al., 2017). Railway operators may have to To address overcrowding issues in busy stations,
hire more staff to deal with possible safety issues on different solutions have been suggested in the litera-
congested platforms as delayed services naturally ture including infrastructure, and demand manage-
increase the number of waiting passengers. Olsson ment through pricing and behavior change. Increasing
and Haugland (2004) found that a crowded station service frequency is a simple short-term solution, and
platform could influence train dwell time and service perhaps the most effective, to serve more passengers.
punctuality. Delayed dwell time causes a knock-on However, increasing service frequency usually has
delay to the following trains (Yuan & Hansen, 2007). high costs to purchase new rolling stock, or may be
Over time, passengers may switch to an alternative restricted by safety requirements if existing train con-
travel mode due to poor rail service and travel time trol and signaling technology does not allow higher
reliability, reducing revenue for railway operators, and frequency (Abril et al., 2008). Double-decker com-
increasing social and environmental impacts. muter trains carry more passengers than single-deck
For passengers, train delays increase in-vehicle trains (Andersson et al., 2014; Douglas, 2012), but this
travel time and wait time. Sun et al. (2016) endea- could be costly as it may require new infrastructure
vored to estimate the influence of common disrup- across an existing network such as wider or taller tun-
tions such as station closures, train delays, and nels or stronger bridges (Saulwick, 2014).
mechanical problems on rail networks. Haywood et al. Rail passenger demand decreases as the price of
(2018) estimated that the current patronage of the fares increases (Litman, 2017; McCollom & Pratt,
Paris subway exceeded the system’s capacity by 9% 2004; Paulley et al., 2006). Increasing fares can be an
and quantified its impact at 64.6 million euros per effective and aggressive countermeasure to control
year for the entire Paris subway network. The demand by shifting train users to other travel modes.

|     |     |     |     |     |     |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     |     |     |     |     | 369 |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
Halvorsen et al. (2016, 2019) showed the positive into the control model to improve its practicality. Xu
impact of an off-peak discount on crowding level of et al. (2014) introduced an analytical model to meas-
passenger’s
Hong Kong railway system. However, this approach ure a station capacity by considering gath-
may only be applicable in very limited cases where ering and scattering process. Later, Ingvardson et al.
the competing travel modes have sufficient capacity to (2018) developed a realistic estimation model for pas-
absorb extra traffic. Increasing congestion on the road senger waiting times at stations depending on ser-
| network     | is an   | obvious   | adverse    | consequence |       | of increas- | vice headways. |     |         |      |       |     |     |     |
| ----------- | ------- | --------- | ---------- | ----------- | ----- | ----------- | -------------- | --- | ------- | ---- | ----- | --- | --- | --- |
| ing transit | fares   | (Chen     | et al.,    | 2011).      |       |             |                |     |         |      |       |     |     |     |
| Some        | studies | in the    | literature | reported    |       | that train  |                |     |         |      |       |     |     |     |
|             |         |           |            |             |       |             | 3. Passenger   |     | service | time | model |     |     |     |
| passengers  | are     | generally | loaded     | onto        | train | carriages   |                |     |         |      |       |     |     |     |
unequally, so occupancy varies from one car to A key input for our control strategy to mitigate the
|         |       |          |       |     |           |       | delay problem |     | is predicted | passenger |     | service | time. | A   |
| ------- | ----- | -------- | ----- | --- | --------- | ----- | ------------- | --- | ------------ | --------- | --- | ------- | ----- | --- |
| another | along | a four-, | six-, | or  | eight-car | train |               |     |              |           |     |         |       |     |
(Krstanoski, 2014; Wirasinghe & Szplett, 1984). prediction model is developed using empirical data
Passengers also tend to board or alight from trains collected through a field study. A variety of factors
near the platform entrances near stairs and escalators may influence the length of passenger service time.
or near shelters or protection on outdoor platforms Only variables with readily available data or which
rather than spread equally along a platform. Passenger can be estimated in real time were included as
distribution models on railway platforms were devel- explanatory variables in the model.
| oped by   | recent        | studies    | on Hammersmith |         | &          | City line  |            |      |          |     |     |     |     |     |
| --------- | ------------- | ---------- | -------------- | ------- | ---------- | ---------- | ---------- | ---- | -------- | --- | --- | --- | --- | --- |
| of London | Underground   |            | (Fang          | et      | al., 2019) | and a      |            |      |          |     |     |     |     |     |
|           |               |            |                |         |            |            | 3.1. Study | site | and data |     |     |     |     |     |
| Dutch     | rail corridor | (H€anseler |                | et al., | 2020).     | Ahn et al. |            |      |          |     |     |     |     |     |
(2016) proposed a strategy to provide waiting passen- To test the effectiveness of the proposed strategy using
|           |           |     |             |     |        |           | real-world | data, | a   | field study | was | conducted |     | at  |
| --------- | --------- | --- | ----------- | --- | ------ | --------- | ---------- | ----- | --- | ----------- | --- | --------- | --- | --- |
| gers with | real-time |     | information |     | on the | occupancy |            |       |     |             |     |           |     |     |
level of each train carriage to encourage them to Gangdong-Gu Office station on Line 8 of Seoul Metro
board the carriages which are less congested. Bueno- in Seoul, South Korea, on 5 February 2016. As one of
|        |           |        |           |     |         |         | the busiest | metro | stations | of  | the | line, | more | than |
| ------ | --------- | ------ | --------- | --- | ------- | ------- | ----------- | ----- | -------- | --- | --- | ----- | ---- | ---- |
| Cadena | and Munoz | (2017) | developed |     | a model | to con- |             |       |          |     |     |       |      |      |
trol train on a metro line distributing passengers 20,000 passengers board or alight each day through
more evenly along platforms. In Brisbane, more than this station (Seoulmetro, 2017). This metro station
77% of surveyed train users (Ahn et al., 2016) agreed was suffering from serious overcrowding and train
that the information would be useful, but the actual delay issues during the peak hours. Our control strat-
|                |     |           |                 |     |     |           | egy can     | address | these | issues | by  | reducing |     | dwell |
| -------------- | --- | --------- | --------------- | --- | --- | --------- | ----------- | ------- | ----- | ------ | --- | -------- | --- | ----- |
| influence      | on  | passenger | decision-making |     |     | is yet to |             |         |       |        |     |          |     |       |
| be determined. |     |           |                 |     |     |           | time delay. |         |       |        |     |          |     |       |
Developing effective railway timetables can improve Gangdong-Gu Office station has a side platform
|               |     |             |             |     |             |        | structure | (see Figure |     | 1), so boarding |     | passengers |     | are |
| ------------- | --- | ----------- | ----------- | --- | ----------- | ------ | --------- | ----------- | --- | --------------- | --- | ---------- | --- | --- |
| train service |     | reliability | (Khoshniyat |     | & Peterson, | 2017). |           |             |     |                 |     |            |     |     |
An assessment framework was presented by Corman separated by their travel direction: the northbound
et al. (2014) to evaluate railway timetables against dis- platform serves trains heading to Cheon-Ho station
|           |      |              |     |          |       |           | whereas | the southbound |     | platform | serves |     | trains | head- |
| --------- | ---- | ------------ | --- | -------- | ----- | --------- | ------- | -------------- | --- | -------- | ------ | --- | ------ | ----- |
| turbances | such | as inclement |     | weather, | track | blockage, |         |                |     |          |        |     |        |       |
and other operational failures. Later, Cao et al. (2019) ing to Mong-Chon station. The metro line operates
developed an optimal scheduling model for a large- six-carriage trains with four doors on each side of the
sized network smoothing transfers without long wait- carriage with a total of 24 entry/exit doors for
| ing times. |     |     |     |     |     |     | each train. |     |     |     |     |     |     |     |
| ---------- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
For a rail transit network level, Gallo et al. (2019) The data were collected for 2h in the morning
estimated passenger flows by using a mathematical peak period from 7 am to 9 am. Seoul Metro has a
method of Artificial Neural Networks based on count- weighing scale at every metro station, which measures
ing records of AFC gates. A recent research by Yuan the carriage weight after door closing and before train
et al. (2020) also developed a passenger flow control departure. The weight data of each train carriage were
model for a network level to minimize the total wait- provided by Seoul Metro. A total of 24 video cameras
ing time of all the involved passengers. The control (12 on the southbound platform and 12 on the north-
model reduced the total waiting time of the passengers bound platform) were installed so that each camera
from experimental results on a Beijing urban railway could capture passenger boarding and alighting move-
network, but some factors like walking time between ments at different door locations. All data except the
the station entrance and platforms must be regarded train carriage data were derived from the video

370 S.YOOETAL.
| Figure 1. | Side platform |     | layout of | Gangdong-Gu | Office | station, | Seoul. |     |     |     |     |     |     |     |
| --------- | ------------- | --- | --------- | ----------- | ------ | -------- | ------ | --- | --- | --- | --- | --- | --- | --- |
recordings. The number of boarding passengers and passengers in a train car to boarding and alighting
the number of alighting passengers were counted for (Douglas, 2012; Lee et al., 2018; Lin & Wilson, 1992;
each door separately. The passenger service time was Puong, 2000; Weston, 1989).
measured from the moment of the first passenger When a train n arrives at a station, its dwell time
alighting (or boarding) until the moment of the last (DT) is determined by the passenger service times
passenger boarding. In the 2h, 24 trains in each direc- (DS) at each door location and the function time
tion were counted as a train passes every 5min. Detail (DF). The function time is a uniform constant, but
descriptive statistics are found in the following Section passenger service times vary across the 24 doors. The
3.2 along with Table 2. sum of the longest passenger service time and the
|     |           |       |      |        |         |         | function | time | is  | the dwell | time | of  | the train | as  |
| --- | --------- | ----- | ---- | ------ | ------- | ------- | -------- | ---- | --- | --------- | ---- | --- | --------- | --- |
| The | scheduled | dwell | time | at the | station | was 25s | in       |      |     |           |      |     |           |     |
the morning peak, and the function time was meas- expressed below.
ured as 10s for 95% of the trains. This implies that ¼maxDSi þDF
|               |           |         |      |         |            |     |          |      | DT        |       |          |     |     | (1)    |
| ------------- | --------- | ------- | ---- | ------- | ---------- | --- | -------- | ---- | --------- | ----- | -------- | --- | --- | ------ |
|               |           |         |      |         |            |     |          |      |           | n i2I | n        |     |     |        |
| the passenger |           | service | time | should  | not exceed | 15s | to       |      |           |       |          |     |     |        |
| prevent       | scheduled | dwell   | time | delays. |            |     |          |      |           |       |          |     | DSi |        |
|               |           |         |      |         |            |     | where DT | n is | the dwell | time  | of train | n,  | and | is the |
n
|            |           |       |          |           |     |       | passenger | service | time       | at  | door i    | of train  | n. Passenger |     |
| ---------- | --------- | ----- | -------- | --------- | --- | ----- | --------- | ------- | ---------- | --- | --------- | --------- | ------------ | --- |
|            |           |       |          |           |     |       | service   | time is | a function |     | of three  | variables | as follows:  |     |
| 3.2. Model | variables |       |          |           |     |       |           |         |            |     | (cid:1)   | (cid:3)   |              |     |
|            |           |       |          |           |     |       |           |         | DSi        | ¼   | li, ki,xj |           |              |     |
| The dwell  | time      | model | provides | estimated |     | dwell | time      |         |            | f   |           |           |              | (2) |
|            |           |       |          |           |     |       |           |         |            | n   | n n       | n         |              |     |
lengths. The existing estimation models of dwell times where li is the number of alighting passengers at
n
ki
are compared in Table 1. The types of train carriages door i of train n, is the number of boarding pas-
n
| passing | Gangdong-Gu |     | Office | station | in  | the study |         |         |      |       |        | xj   |              |     |
| ------- | ----------- | --- | ------ | ------- | --- | --------- | ------- | ------- | ---- | ----- | ------ | ---- | ------------ | --- |
|         |             |     |        |         |     |           | sengers | at door | i of | train | n, and | n is | the measured |     |
period are all identical, so the dwell time model for weight of carriage j of train n.
this study does not include the train carriage configur- Table 2 presents the descriptive statistics of the var-
ation factors such as the width of doors, the number iables of interest. The data clearly show that the
of doors, and the interior layout. The model was demand for southbound services is much higher than
| designed | to enable | dwell | time | prediction | in  | real | time       |     |                |     |           |     |     |         |
| -------- | --------- | ----- | ---- | ---------- | --- | ---- | ---------- | --- | -------------- | --- | --------- | --- | --- | ------- |
|          |           |       |      |            |     |      | the demand |     | for northbound |     | services. |     | The | average |
using only data readily available or which can be gross weight of a southbound train carriage is 9.61
obtained through a simple estimation. The model has tons, and 4.09 tons for a northbound carriage. The
three input items: the number of boarding passengers weight of an empty train carriage without any passen-
| (k), |     |     |     |     | (l), |     |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the number of alighting passengers and the gers is approximately 0.5tons. The average gross
(x).
weight of the train carriage The train weight data weights indicate that the average passenger occupancy
are used as a proxy measure of the passenger occu- is approximately 58 passengers in a northbound train
pancy or congestion level in the train carriage. Train carriage and 145 passengers in a southbound train
car occupancy has been commonly used in dwell time carriage assuming an average weight of 64.25kg for
models to reflect the disturbance by standing an adult (KOSIS, 2013). The mean passenger service

|          |            |             |     |            |         |     |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     |     |     |     | 371 |
| -------- | ---------- | ----------- | --- | ---------- | ------- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --- |
| Table 1. | Comparison | of existing |     | dwell time | models. |     |     |                                           |     |     |     |     |     |     |
Inputvariables
Author/s Modeltype Alightingpassengers Boardingpassengers Standingpassengers Otherfactors
| Wirasingheand |     | Linearregression |     |     |     | O   |     | O   |     |     | X   |     |     |     |
| ------------- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Szplett(1984)
| Weston(1989)       |     | Non-linearregression |     |     |     | O   |     | O   |     |     | O   |     |     |     |
| ------------------ | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LinandWilson(1992) |     | Non-linearregression |     |     |     | O   |     | O   |     |     | O   |     |     |     |
(cid:5)
| Harris(1994) |     | Non-linearregression |     |     |     | O   |     | O   |     |     | O   |     | Widthofdoor |     |
| ------------ | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- |
(cid:5)
Numberofdoors
(cid:5) Numberofseats
| Lametal.(1998) |     | Linearregression     |     |     |     | O   |     | O   |     |     | X   |     |     |     |
| -------------- | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Puong(2000)    |     | Non-linearregression |     |     |     | O   |     | O   |     |     | O   |     |     |     |
(cid:5)
| Jongand       |     | Linearregression     |     |     |     | O   |     | O   |     |     | X   |     | Commuting/   |     |
| ------------- | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- |
| Chang(2011)   |     |                      |     |     |     |     |     |     |     |     |     |     | expresslines |     |
| Douglas(2012) |     | Non-linearregression |     |     |     | O   |     | O   |     |     | O   |     |              |     |
Lietal.(2016) Non-linearregression X X X (cid:5) Lengthoftrain
(cid:5) Dwelltimesat
arrivingtrainat
previousstations
(cid:5) Dwelltimesof
previoustrainsat
thecurrentstation
(cid:5)
| Leeetal.(2018) |     | Linearregression |     |     |     | O   |     | O   |     |     | O   |     | Timeseries |     |
| -------------- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- |
clusteringof
traindoors
time is 9.61s for a northbound train and 12.83s for a final model had sound goodness of fit with an
southbound train. adjusted R2 value of 0.796. Three independent varia-
|             |             |               |        |             |              |             | bles       | were          | statistically | significant, |         | with     | two at | the 99% |
| ----------- | ----------- | ------------- | ------ | ----------- | ------------ | ----------- | ---------- | ------------- | ------------- | ------------ | ------- | -------- | ------ | ------- |
|             |             |               |        |             |              |             | confidence |               | level.        |              |         |          |        |         |
| 3.3. Model  | development |               |        |             |              |             |            |               |               |              |         |          |        |         |
| A linear    | model       | was developed |        | to estimate |              | the passen- |            |               |               |              |         |          |        |         |
|             |             |               |        |             |              |             | 4.         | The passenger |               | flow         | control | strategy |        |         |
| ger service | time        | per           | train. | The crowd   | (congestion) |             |            |               |               |              |         |          |        |         |
level on a train car could disrupt both alighting and The main objective of the control strategy is to ensure
boarding flows. In Equation (3), the train car weight that actual train dwell time does not exceed the sched-
is multiplied by the number of boarding passengers uled dwell time by adjusting passenger flow from the
(kixj
n ) and by the number of alighting passengers entry area to the station platforms. The passenger ser-
n
(lixj ) in two different terms. vice time model presented in the previous section is
n n
|        |     |               |     |               |         |       | embedded |     | in the   | control  | strategy |     | to predict | the |
| ------ | --- | ------------- | --- | ------------- | ------- | ----- | -------- | --- | -------- | -------- | -------- | --- | ---------- | --- |
| DSi ¼b | þðb | (cid:2)liÞþðb |     | (cid:2)kiÞþðb | (cid:2) | lixjÞ |          |     |          |          |          |     |            |     |
| n      | 0   | 1 n           | 2   | n             | 3       | n n   | capacity | of  | the next | arriving | train.   |     |            |     |
þðb (cid:2)kixjÞ
|     |     |     |     |     |     | (3) |     | The control | objective |     | is expressed | as  | follows: |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --------- | --- | ------------ | --- | -------- | --- |
4 n n
|             |              |            |          |           |         |               |     |     |     | maxDSi | (cid:3)DT | (cid:4)DF |     |     |
| ----------- | ------------ | ---------- | -------- | --------- | ------- | ------------- | --- | --- | --- | ------ | --------- | --------- | --- | --- |
| A step-wise |              | regression | analysis | was       | carried | out to        |     |     |     |        |           |           |     | (5) |
|             |              |            |          |           |         |               |     |     |     | i2I    | n         |           |     |     |
| derive      | the best-fit | model      | and      | to remove |         | statistically |     |     |     |        |           |           |     |     |
DSi
insignificant variable(s). The modeling results are pre- where is the passenger service time at door i of
n
|                  |             |          |       |           |             |            | train    | n;      | DT is    | the scheduled |              | dwell time; | DF          | is the |
| ---------------- | ----------- | -------- | ----- | --------- | ----------- | ---------- | -------- | ------- | -------- | ------------- | ------------ | ----------- | ----------- | ------ |
| sented           | in Equation | (4)      | and   | Table 3.  | Train       | weight (or |          |         |          |               |              |             |             |        |
|                  |             |          |       |           |             |            | function |         | time. In | general,      | a particular |             | door always | has    |
| train congestion |             | level)   | has a | more      | significant | impact     |          |         |          |               |              |             |             |        |
|                  |             |          |       |           |             |            | the      | longest | service  | time,         | but multiple | doors       | have        | simi-  |
| on passenger     |             | boarding | than  | alighting | and         | the term   |          |         |          |               |              |             |             |        |
(lixj lar rates of boarding passenger distribution (Figure 3)
| )   | was removed | as  | a result. |     |     |     |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n n
|     |     |                |     |          |     |     | at  | Gangdong-Gu  |      | Office | station | changing        | the | location |
| --- | --- | -------------- | --- | -------- | --- | --- | --- | ------------ | ---- | ------ | ------- | --------------- | --- | -------- |
|     | DSi | ¼1:042þ0:807li |     | þ0:932ki |     |     |     |              |      |        |         |                 |     |          |
|     |     |                |     |          |     |     | of  | the critical | door | varies | over    | the simulation. |     |          |
|     |     | n              |     | n        |     | n   |     |              |      |        |         |                 |     |          |
þ0:008kixj ðR2 The scheduled dwell time was 25s in the morning
|     |     |         | n   | n   |     |     |      |          |     |         |         |                |            |      |
| --- | --- | ------- | --- | --- | --- | --- | ---- | -------- | --- | ------- | ------- | -------------- | ---------- | ---- |
|     |     |         |     |     |     |     | peak | during   | the | study   | period, | and the        | function   | time |
|     |     | ¼0:796Þ |     |     |     | (4) |      |          |     |         |         |                |            |      |
|     |     |         |     |     |     |     | was  | measured | as  | 10s for | 95%     | of the trains. | Therefore, |      |
According to the model, an additional boarding the passenger service time should not exceed 15s to
|           |           |               |           |           |         |           | prevent | scheduled   |     | dwell    | time delays. | Equation |           | (4) can |
| --------- | --------- | ------------- | --------- | --------- | ------- | --------- | ------- | ----------- | --- | -------- | ------------ | -------- | --------- | ------- |
| passenger | increases | the           | passenger |           | service | time by   |         |             |     |          |              |          |           |         |
|           |           |               |           |           |         |           | be      | transformed |     | as below | to           | derive   | passenger | flow    |
| 0.932s    | while     | an additional |           | alighting |         | passenger |         |             |     |          |              |          |           |         |
control.
| increases | the | passenger | service | time | by  | 0.807s. The |     |     |     |     |     |     |     |     |
| --------- | --- | --------- | ------- | ---- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |

372 S.YOOETAL.
| Table 2. Descriptive |     | statistics. |     |     |     |     |     |     |     |     |     |     |
| -------------------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Variables Traindirection Range N % Mean SD Coefficientofvariation
| Traincarriageweight(xj |     |     |             |     | 0–5tons |     |       |      |      |     |      |     |
| ---------------------- | --- | --- | ----------- | --- | ------- | --- | ----- | ---- | ---- | --- | ---- | --- |
|                        |     | n)  | North-bound |     |         | 102 | 70.83 | 4.09 | 2.00 |     | 0.49 |     |
|                        |     |     |             |     | 5–10    | 42  | 29.17 |      |      |     |      |     |
|                        |     |     |             |     | Over10  | 0   | 0.00  |      |      |     |      |     |
|                        |     |     | South-bound |     | 0–5tons | 11  | 7.64  | 9.61 | 3.02 |     | 0.31 |     |
5–10
|     |     |     |     |     |        | 60  | 41.67 |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | Over10 | 73  | 50.69 |     |     |     |     |     |
Numberofpassengersonboarda North-bound 0–75people 104 72.22 55.93 31.19 0.56
|     |     |     |     |     | 76–150  | 40  | 27.78 |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | Over150 | 0   | 0.00  |     |     |     |     |     |
0–75people
|     |     |     | South-bound |     |     | 15  | 10.42 | 141.79 | 47.02 |     | 0.33 |     |
| --- | --- | --- | ----------- | --- | --- | --- | ----- | ------ | ----- | --- | ---- | --- |
76–150
|     |     |     |     |     |         | 64  | 44.44 |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | Over150 | 65  | 45.14 |     |     |     |     |     |
Numberofboardingpassengers(ki n) North-bound 0–5people 340 59.03 6.93 4.56 0.66
|     |     |     |     |     | 6–10   | 117 | 20.31 |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | Over11 | 119 | 20.66 |     |     |     |     |     |
0–5people
|     |     |     | South-bound |     |        | 142 | 24.65 | 10.03 | 5.19 |     | 0.52 |     |
| --- | --- | --- | ----------- | --- | ------ | --- | ----- | ----- | ---- | --- | ---- | --- |
|     |     |     |             |     | 6–10   | 169 | 29.34 |       |      |     |      |     |
|     |     |     |             |     | Over11 | 265 | 46.01 |       |      |     |      |     |
Numberofalightingpassengers(li) North-bound 0–5people 501 86.98 2.89 2.09 0.72
|                          |     | n   |             |     | 6–10      |     |       |      |      |     |      |     |
| ------------------------ | --- | --- | ----------- | --- | --------- | --- | ----- | ---- | ---- | --- | ---- | --- |
|                          |     |     |             |     |           | 72  | 12.50 |      |      |     |      |     |
|                          |     |     |             |     | Over11    | 3   | 0.52  |      |      |     |      |     |
|                          |     |     | South-bound |     | 0–5people | 542 | 94.10 | 2.45 | 1.84 |     | 0.75 |     |
|                          |     |     |             |     | 6–10      | 34  | 5.90  |      |      |     |      |     |
|                          |     |     |             |     | Over11    | 0   | 0.00  |      |      |     |      |     |
| PassengerservicetimeðDSi |     | Þ   |             |     | 0–5s      |     |       |      |      |     |      |     |
|                          |     | n   | North-bound |     |           | 130 | 22.57 | 9.61 | 4.57 |     | 0.48 |     |
6–10
|     |     |     |             |     |        | 247 | 42.88 |       |      |     |      |     |
| --- | --- | --- | ----------- | --- | ------ | --- | ----- | ----- | ---- | --- | ---- | --- |
|     |     |     |             |     | 11–15  | 119 | 20.66 |       |      |     |      |     |
|     |     |     |             |     | Over16 | 80  | 13.89 |       |      |     |      |     |
|     |     |     | South-bound |     | 0–5s   | 70  | 12.15 | 12.83 | 5.67 |     | 0.44 |     |
6–10
|     |     |     |     |     |     | 145 | 25.17 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |
11–15
|     |     |     |     |     |        | 153 | 26.56 |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | Over16 | 208 | 36.11 |     |     |     |     |     |
aNote:Estimatedbasedontraincarriageweight.
| Table 3. Regression |     | model results. |     |     |     |     |     |     |     |     |     |     |
| ------------------- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
AdjustedR2¼0.796,F(3,987)¼1284.781,p<0.0001
|     |     |     |     |     |     | B   |     |     | SEB |     | Beta(b) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
Variables
(cid:6)(cid:6)(cid:6)
| (Constant) |     |     |     |     |     | 1.042                   |     | 0.105 |     |     |     |     |
| ---------- | --- | --- | --- | --- | --- | ----------------------- | --- | ----- | --- | --- | --- | --- |
|            |     | l i |     |     |     | (cid:6) (cid:6) (cid:6) |     |       |     |     |     |     |
N u m b e r o f a l i g h ti n g p a s s e n g e r s ( n ) 0 . 8 0 7 0 . 0 1 9 0 . 4 0 2
|     |     | k i |     |     |     | (cid:6) (cid:6) (cid:6) |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----------------------- | --- | --- | --- | --- | --- | --- |
N u m b e r o f b o a rd i n g p a s s e n g e r s ( n ) 0 . 9 3 2 0 . 0 5 0 0 . 8 1 3
[N o . o f b o ar d i n g p a ss e n g e r s ] (cid:7) [t r a in carriageweight](ki xj n) 0 . 0 0 8 (cid:6) 0 . 0 0 4 0 . 0 8 0
n
Note:B¼unstandardizedregressionweights;SEB¼standarderrorfortheunstandardizedregressionweights.
(cid:6)(cid:6)(cid:6)p<0.001,
(cid:6)(cid:6)p<0.01,
(cid:6)p<0.05.
c i ¼1:042þ0:807 li þ0:932 ^ki þ0:008 ^ki xj boarding passengers for door i of train n. The max-
| D S |     |     |     |     |     |             |       |          |       | k_i: |              |       |
| --- | --- | --- | --- | --- | --- | ----------- | ----- | -------- | ----- | ---- | ------------ | ----- |
| n   |     | n   | n   |     | n n |             |       |          |       |      |              |       |
|     |     |     |     |     |     | imum value  | can   | be named | as    | It   | is important | to    |
|     |     |     |     |     | (6) |             |       |          |       | n    |              |       |
|     |     |     |     |     |     | keep actual | dwell | times    | under | the  | scheduled    | dwell |
ci
where DS is the passenger service time at door i of time. Continually extending the scheduled dwell time
|     | n   |     |     |     | ^ki |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
train n as a result of passenger flow control and is is not a long-term solution because long dwell time
n
the number of boarding passengers for door i of train decreases travel speed and increases total travel time
| n passing | through | the controlled              | AFC        | gates.  | Since  |                 |        |        |               |         |              |           |
| --------- | ------- | --------------------------- | ---------- | ------- | ------ | --------------- | ------ | ------ | ------------- | ------- | ------------ | --------- |
|           |         |                             |            |         |        | for passengers. |        |        |               |         |              |           |
| passenger | service | time must                   | not exceed | 15s per | train, |                 |        |        |               |         |              |           |
| Equation  | (6) can | be reformulated             | as below.  |         |        |                 |        |        |               |         |              |           |
|           |         |                             |            |         |        | 4.1. Lagging    | effect | of     | the passenger |         | flow control |           |
|           |         | 15 (cid:4)1:042(cid:4)0:807 | li         |         |        |                 |        |        |               |         |              |           |
|           | ^ki     | (cid:3) (cid:1)             | (cid:3) n  |         |        |                 |        |        |               |         |              |           |
|           |         |                             |            |         | (7)    | AFC systems     | are    | widely | used          | in most | metro        | stations. |
n 0:932þ0:008xj
|     |     |     | n   |     |     |                |     |                 |     |        | station’s |      |
| --- | --- | --- | --- | --- | --- | -------------- | --- | --------------- | --- | ------ | --------- | ---- |
|     |     |     |     |     |     | As illustrated | in  | the Gangdong-Gu |     | Office |           | lay- |
^ki
must be equal or lesser than the right-hand side out (Figures 1 and 2), passengers pass through an
n
of Equation (7) to avoid exceeding the scheduled AFC gate then walk through a passageway and then
dwell time. When the two sides of Equation (7) are use stairs or escalators to access the platform area. An
^ki
equal, represents the maximum number of important consideration for passenger flow control is
n

|                         |     |              |      |          |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     | 373 |
| ----------------------- | --- | ------------ | ---- | -------- | --- | ----------------------------------------- | --- | --- | --- |
| Figure 2. Laggingeffect |     | of passenger | flow | control. |     |                                           |     |     |     |
dðiÞ:
| Figure 3. Distributionof |     | boarding | passengers | by 24 | train doors | in percentage, |     |     |     |
| ------------------------ | --- | -------- | ---------- | ----- | ----------- | -------------- | --- | --- | --- |
passengers’
walking time from the gates to the plat- influenced by the crowd levels of the pathways
form. The passenger flow control operations at the (H€anseler et al., 2020). A field survey along the path-
AFC gates will be effective when those passengers ways must be carried out for the realistic walking
| passing through  | the | gates     | arrive on   | the platform.  | This |                  |          |     |     |
| ---------------- | --- | --------- | ----------- | -------------- | ---- | ---------------- | -------- | --- | --- |
|                  |     |           |             |                |      | speeds in future | studies. |     |     |
| delay or lagging |     | effect of | the control | is illustrated | in   |                  |          |     |     |
Figure 2.
|               |     |              |     |                  |     | 4.2. Passenger | distribution |     |     |
| ------------- | --- | ------------ | --- | ---------------- | --- | -------------- | ------------ | --- | --- |
| The passenger |     | flow control | for | train n arriving | at  |                |              |     |     |
C must start at t to reflect the walking time, w. The Passengers passing through the AFC gates spread
| n            |       | 0      |           |     |            |                |              |         |                 |
| ------------ | ----- | ------ | --------- | --- | ---------- | -------------- | ------------ | ------- | --------------- |
|              |       |        | nþ1       |     |            | unevenly along | the platform | because | of individuals’ |
| control must | start | at t 1 | for train | and | at t 2 for |                |              |         |                 |
train nþ2. The walking time from the AFC gates to preference for waiting positions. In general, a large
the platform entry points in Gangdong-Gu Office sta- number of boarding passengers prefer to use the train
tion was 40s on average assuming a normal walking door locations close to stairs, escalators, or elevators
speed of 5km per hour. The proposed approach of at boarding stations (Krstanoski, 2014; Wirasinghe &
the static walking time from AFC gates to the plat- Szplett, 1984). Figure 3 illustrates the spatial distribu-
form has limitations because walking speeds can be tion of waiting passengers by train door locations,

374 S.YOOETAL.
averaged from the empirical data of the video record- control period n (h ) can be recalculated by reflecting
n
ings (two peak hours from 7 am to 9 am). On the Equation (9); the modified equation is as follows:
(cid:4) (cid:5)
northbound platform, the most preferred area of the
platform was in front of door #5 where more than min
k_i
n
6.62% of the total passengers concentrated. On the Q (cid:2) ¼k
dðiÞ
k (10)
n h (cid:2)G
southbound platform, the most preferred area was in n
front of door #21 with 6.58% of passengers and the
When Equation (10) is used for passenger flow
least preferred area was in front of door #2 with only
control, the number of AFC gates opened for entering
2.24% of passengers. Passenger distribution along the
passengers is generally less than the output of
platform changes by day or hour. The spatial distribu-
Equation (8). Closing some of the AFC gates can
tion of waiting passengers in Figure 3 is created based
result in congestion at the gates causing inconvenience
on the observation of morning peak period. However,
to passengers. The final equation for the passenger
the critical passenger door normally remains between
flow control should be chosen depending on the con-
few busy door locations.
gestion rate around the AFC gates.
This study assumed that the boarding passengers
To implement the passenger flow control strategy
were released from the AFC gates following the distri-
in real life, two elements must be estimated in
bution pattern on platforms as shown in Figure 3.
advance. These elements are the number of alighting
From Equation (7), the maximum number of board-
passengers (li) and the maximum number of board-
ing passengers can be calculated to avoid scheduled
ing passenger
n
s
(k_i
). The number of alighting passen-
dwell time delays for each door location. The trains n
gers at door i can be estimated from the carriage
serving Gangdong-Gu Office station have six carriages
weight and historical data. Our control strategy
with four doors on each side of the carriage, making
24 doors. The maximum total number of boarding focuses on commuter passengers in the peak periods.
passengers for train n can be calculPated by summing Estimating alighting passengers can be reliable under
the passengers at each door, namely
k_i:
such circumstances. The weight of carriages can be
i n
The number of passengers passing through a single measured in real-time as Seoul Metro has imple-
AFC gate per minute is defined as G (passengers/ mented. The maximum number of boarding passen-
minutes). The number of AFC gates allowed to open gers at door i can be calculated with the reformed
for boarding passengers (Q ) can be computed with dwell time estimation model (Equation (7)).
n
G, the total Pmaximum allowable number of boarding
passengers (
k_i
), and the passenger flow control
i n 5. Simulation analysis
period (h ); the equation is as follows:
n
P To test the effectiveness of the passenger control strat-
k_i
Q ¼k i nk (8) egy, a simulation testbed was developed to model
n h (cid:2)G
n Gangdong-Gu Office station. The testbed was built
In reality, boarding passengers do not distribute using a microsimulation software, Viswalk, which is
ideally to meetPthe limit of the scheduled dwell time widely used for pedestrian modeling and is able to
at all doors, so
k_i
can still be high to calculate the reflect the psychology of human walking behaviors
i n
allowable number of AFC gates at some doors. The such as spontaneously stopping, changing directions,
door preference of boarding passengers must be con- or making sudden turns (Galiza et al., 2011;
sidered to control passenger flows at AFC gates. The Hoogendoorn, 2003; Huynh et al., 2013; Ishaque &
door preference for passengers boarding at door i is Noland, 2009; Kim et al., 2013; Klu€gl & Rindsfu€ser,
defined as dðiÞ, and the maximum number of board- 2007; Kretz, 2007, 2014; Lee & Lam, 2008;
ing passengers allowed at door i is defined as
k_i:
The Monteleone et al., 2008; Teknomo, 2006; Yue et al.,
n
maximum number of boarding passengers allowed 2010; Zhang et al., 2008). The microsimulation soft-
through the AFC gates can be modified as the follow- ware of Viswalk allows us to simulate passenger
ing:
movements under the passenger flow control strategy.
" #
k_i By using the Viswalk software, this study not only cal-
min n (9) culates the reduced passenger service times under the
dðiÞ
passenger flow control, but also investigate the level of
The number of AFC gates allowed to open for service (LOS) in particular areas. The Viswalk is also
(cid:2)
entering passengers (Q ) during the passenger flow integrated with Vissim, which allows the developed
n

|     |     |     |     |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     | 375 |
| --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- |
Table 4. Simulation results of passenger flow control: the longest passenger service time of the 24 doors.
|     |     |     | Northboundplatform |     |     | Southboundplatform |     |     |
| --- | --- | --- | ------------------ | --- | --- | ------------------ | --- | --- |
Train# Nocontrol(sec) Control#1(sec) Control#2(sec) Nocontrol(sec) Control#1(sec) Control#2(sec)
|     |     |     |       |       |       | 15.9a | 15.5a |       |
| --- | --- | --- | ----- | ----- | ----- | ----- | ----- | ----- |
| 1   |     |     | 13.5  | 13.1  | 13.3  |       |       | 14.9  |
| 2   |     |     | 12.3  | 12.8  | 13.0  | 14.1  | 14.0  | 14.6  |
| 3   |     |     | 13.4  | 13.6  | 13.9  | 14.1  | 14.2  | 14.7  |
| 4   |     |     | 15.2a | 14.9  | 14.5  | 16.8a | 16.3a | 15.3a |
| 5   |     |     | 12.5  | 13.5  | 13.5  | 12.9  | 13.7  | 15.0  |
|     |     |     | 18.0b | 16.5a | 15.5a | 18.8b | 16.6a | 15.2a |
6
| 7                                     |     |     | 14.2  | 15.0  | 14.9  | 14.6  | 16.0a | 15.6a |
| ------------------------------------- | --- | --- | ----- | ----- | ----- | ----- | ----- | ----- |
| 8                                     |     |     | 14.7  | 14.9  | 15.3a | 13.1  | 13.3  | 15.1a |
| 9                                     |     |     | 15.7a | 15.5a | 15.2a | 15.1a | 15.0  | 15.2a |
| 10                                    |     |     | 18.3b | 16.5a | 14.7  | 20.8b | 16.7a | 15.5a |
|                                       |     |     |       |       |       |       | 16.5a | 15.2a |
| 11                                    |     |     | 11.6  | 14.0  | 14.6  | 12.1  |       |       |
| 12                                    |     |     | 14.4  | 14.7  | 14.9  | 15.7a | 16.0a | 14.9  |
| 13                                    |     |     | 13.4  | 13.6  | 14.8  | 15.2a | 15.4a | 15.4a |
| 14                                    |     |     | 17.2b | 16.5a | 15.0  | 19.9b | 16.8a | 15.4a |
| 15                                    |     |     | 17.7b | 16.4a | 14.9  | 19.6b | 16.7a | 15.3a |
|                                       |     |     | 18.0b | 16.5a |       | 19.3b | 16.7a | 15.2a |
| 16                                    |     |     |       |       | 15.0  |       |       |       |
| 17                                    |     |     | 12.5  | 14.3  | 14.5  | 14.0  | 16.5a | 15.0  |
| 18                                    |     |     | 13.5  | 14.0  | 14.5  | 13.6  | 16.4a | 14.5  |
| 19                                    |     |     | 14.2  | 14.3  | 15.2a | 14.5  | 16.0a | 14.5  |
| 20                                    |     |     | 16.8a | 16.5a | 15.3a | 15.2a | 15.6a | 14.3  |
|                                       |     |     | 18.4b | 16.4a |       | 17.6b | 16.3a |       |
| 21                                    |     |     |       |       | 14.8  |       |       | 14.9  |
| 22                                    |     |     | 12.5  | 14.2  | 14.8  | 13.6  | 14.7  | 14.6  |
| 23                                    |     |     | 12.4  | 12.6  | 15.1a | 12.3  | 12.6  | 15.3a |
| 24                                    |     |     | 14.0  | 14.2  | 14.8  | 13.0  | 13.1  | 15.1a |
| Trainswithpassengerservicetimeover15s |     |     | 9     | 8     | 6     | 12    | 16    | 13    |
| Trainswithpassengerservicetimeover17s |     |     | 6     | 0     | 0     | 6     | 0     | 0     |
| Totaldelaytime(s)                     |     |     | 20.3  | 10.8  | 1.6   | 29.9  | 20.0  | 3.8   |
aNote:Servicetimedelay(>15s).
bservicetimedelay(>17s).
simulation testbed to use in a variety of different scen- The proposed strategy is tested for a 2-h period
arios with other transit modes. compared to the base scenario with no passenger flow
The simulation testbed covers the whole station control. The proposed algorithm is tested for two con-
structure including all the passageways, stairs, escala- trol options: control #1, which aims to maintain pas-
tors, AFC gates, and other obstacles such as columns senger service time under 17s, and control #2 to
and walls. The default setting and parameters were maintain time under 15s. Although the scheduled
used to model passenger characteristics such as gender passenger service time is 15s at Gangdong-Gu Office
and age. In the simulation model, passengers select station, applying strict passenger flow control may
their walking paths to minimize walking time to their cause significant delay and extend passenger queues at
destination (waiting position) on the platform. the AFC gates. Control #1 allows more passengers to
A train service is simulated to arrive every 5min to the platform area, compared to control #2, but with
follow the actual service headway of the morning peak increased passenger service times as a tradeoff. These
period. During the simulation, the number of passen- two different control scenarios help determine the
gers on board in each train carriage and the number relationship between the control rate and the LOS at
| of alighting | passengers | at each door | were followed | the the | gate area. |     |     |     |
| ------------ | ---------- | ------------ | ------------- | ------- | ---------- | --- | --- | --- |
actual numbers from the empirical data. The number For each test scenario, ten simulation replications
of passengers accessing Gangdong-Gu Office station were run with stochastic inputs of alighting passen-
was also modeled to follow the actual number of gers, boarding passengers, and train carriage weights.
boarding passengers obtained from the empirical data. These inputs were randomly generated based on a
Once these boarding passengers enter the station normal distribution. The distribution’s mean and
through the AFC gates, they are divided into two standard deviation were calculated with the actual val-
groups walking either to the northbound platform or ues of 24 trains at each door or carriage from the
the southbound platform. The passengers arriving at empirical data. The multiple replications of experi-
the platform then distribute themselves to different ments prove the validity and feasibility of the pro-
door locations. The distribution rates follow the posed control strategy. Table 4 presents the averaged
observed spatial variations (Figure 3), but the distribu- simulation results of the ten replications.
tion rates vary over the simulation time using the Without passenger flow control, the passenger ser-
average and standard deviation. vice time exceeded the scheduled time of 15s for 9 of

376 S.YOOETAL.
Figure 4. Simulation result: passenger service time.
the 24 trains on the northbound platform and for 12 was reduced at similar levels on the southbound plat-
of the 24 trains on the southbound platform. form by 33.1% (from 29.9 to 20.0s) using passenger
Passenger service times exceeded 17s for 6 of the 24 flow control #1 and by 87.3% (from 29.9 to 3.8s)
trains on both the northbound and southbound plat- using control #2.
forms. Both passenger flow controls effectively On the northbound platform, the total number of
reduced long service delays of over 17s from six times service delays decreased from 9 to 8 of 24 trains by
to none on both the northbound and southbound adopting passenger flow control #1, and from 8 to 6
platforms. The total delay times were calculated by by replacing it with passenger flow control #2.
summing any delay times above the scheduled time of However, both passenger flow controls resulted in an
15s of all the trains for each test scenario. On the increased number of passenger service delays on the
northbound platform, the total delay time above the southbound platform. The proposed passenger flow
scheduled time per train during the 2-h analysis control is only able to delay the arrival of heavy pas-
period was reduced by 46.7% (from 20.3 to 10.8s) by senger flows rather than completely remove or divert
passenger flow control #1 and by 92.1% (from 20.3 to them. When the passenger demand exceeds the nor-
1.6s) using control #2. The total delay time per train mal level for an extended time, long passenger queues

JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS 377
Figure 5. Level of service at AFCs with and without passenger flow controls.
and congestion occur at the AFC gates. The queued Transit Capacity and Quality of Service Manual (KFH
passengers released from the AFC gates increase the Group, 2013). Figure 5 illustrates the change in the
passenger service time for the next trains. LOS during the analysis period under three
This pattern is highlighted in Figure 4 on the test scenarios.
southbound platform. The passenger service time was The simulation results indicate that the base case
significantly longer for train #10 with no passenger scenario maintains the passenger LOS at reasonably
flow control. Passenger flow control #1 effectively good levels of between LOS A (highest) and LOS C.
reduced the service time for that train, but the service The service level slightly declines with passenger flow
time for the next three trains exceeded the scheduled control #1 and the highest passenger density is found
time as a result. Control #2 was more effective in at around 2.6 passengers per square meter under this
reducing the passenger service time, and it maintained scenario. The LOS drops substantially to E and even F
the actual service time at around the target of 15s with passenger flow control #2. The service level falls
per train. to E for more than 40min in the 2h, and it exceeds
The pedestrian density at the AFC gates was also the maximum density (LOS F) for about 10min,
measured. Passenger flow control #2 applies a stricter which implies severe discomfort for passengers. The
regulation over the other test scenarios and, therefore, highly queued passengers at AFCs with passenger flow
it is expected to increase the pedestrian density or control #2 is because the number of passengers
congestion at the AFC gates. Lengthy queues and wait incoming to the station is higher than the number of
time at the AFC gates may cause significant incon- boarding passengers allowed to pass the AFCs for
venience to passengers, so this measure of pedestrian about 40min (45–105min of the simulation time).
density indicates the feasibility of applying the pro- The simulation results indicate that the slowing
posed passenger flow control at busy stations. passenger flow at AFC gates can address the conges-
The passenger flow control naturally increases the tion problem at busy rail stations and its negative
wait time and queue size at the AFC gates, which impact on dwell time and operation capacity and reli-
increases the passenger density in the AFC gate area. ability. The results also demonstrated that the strategy
To quantify this effect, the passenger density is quan- might cause severe discomfort to passengers at the
tified in the station’s gate area as number of passen- AFC gates if applied too strictly. The congestion level
gers/m2. The computed density is used to determine in the gate area can be monitored through CCTVs,
the LOS for passengers using the method of the and it must be considered in the use of passenger

378 S.YOOETAL.
flow control to avoid excessive delays and discomfort platform which has moving trains. Applying passenger
for passengers. Although the simulation for this study flow control at already overcrowded stations requires
used independent train arrivals at every 5min, the careful consideration and monitoring of the actual
headway can be shortened when no dwell time delays congestion level in the AFC entry area. The passenger
are guaranteed leading to higher passenger loading flow control strategy developed in this study was
capacity. The passenger flow control strategy in a tested at only one metro station, and further research
coordinated system at multiple stations could also is needed in other contexts. Using the control strategy
improve the rail capacity across an entire network. To at stations in a coordinated system across a network
increase its reliability and practicality, the complicated could reduce scheduled dwell time delays and improve
passenger flow at transfer stations must be controlled rail capacity more cost-effectively than expensive and
differently (Xu et al., 2016, 2019). slow infrastructure projects.
This study contributes to the relevant literature by
providing a framework to control number of passen-
6. Conclusion
gers in the station platform when dwell time delay is
This paper presented a passenger flow control strategy anticipated. Although the simulation results demon-
to address platform congestion at busy railway sta-
strated that the algorithms may perform well when
tions and its negative impact on scheduled dwell time
installed in the selected metro station, proper
and operation capacity and reliability. The strategy
improvements and modifications must be made to
aims to regulate the passenger flow entering the plat-
apply to other metro stations particularly if the pas-
form area to prevent scheduled dwell time delays due
senger movement pattern is different (e.g., major
to overcrowded platforms. The strategy uses a passen-
transfer stations). Additional studies to observe pas-
ger service time model, which was developed using
senger movement patterns and boarding/unboarding
empirical data from Gangdong-Gu Office station in
characteristics will be essential (Xu et al., 2016, 2019).
Seoul, South Korea. The model consists of three inde-
pendent variables: the number of boarding passengers,
Disclosure statement
the number of alighting passengers, and the weight of
train carriages, which reflect occupancy. The model No potential conflict of interest was reported by
showed a reasonably reliable prediction capabil- the author(s).
ity (R2
¼0:796
).
The passenger flow control strategy was designed
ORCID
to control the number of boarding passengers by
Sunhyung Yoo http://orcid.org/0000-0002-6952-5054
adjusting the number of open AFC gates and the
Hyun Kim http://orcid.org/0000-0002-5676-7556
speed rate of open/close AFC gates for each passenger.
Wongil Kim http://orcid.org/0000-0001-9286-9560
It aims to reduce the passenger flow when the pre-
Namsun Kim http://orcid.org/0000-0002-7982-5181
dicted train dwell time is likely to exceed the sched- Jinwoo (Brian) Lee http://orcid.org/0000-0002-4148-4115
uled dwell time length. Passengers tend to distribute
themselves to different door locations along a plat-
References
form due to their preferences. We examined passen-
gers’ spatial distribution across 24 door locations from Abril, M., Barber, F., Ingolotti, L., Salido, M. A., Tormos,
P., & Lova, A. (2008). An assessment of railway capacity.
the empirical data and used the observed distribution
Transportation Research Part E: Logistics and
pattern for the simulation test. The performance of
Transportation Review, 44(5), 774–806. https://doi.org/10.
the strategy was evaluated using simulation software.
1016/j.tre.2007.04.001
The simulation results clearly showed the effectiveness Ahn, S., Kim, J., Bekti, A., Cheng, L. C., Clark, E.,
of the strategy in reducing the frequency of passenger Robertson, M., & Salita, R. (2016). Real-time information
service time delays. system for spreading rail passengers across train carriages:
The simulation results also revealed that the pas- Agent-based simulation study. Australasian Transport
senger flow control strategy to reduce passenger flow Research Forum 2016 Proceedings, Melbourne, Australia,
November 16–18.
to the platform might cause severe congestion and
Andersson, E., Fro€idh, O., Stichel, S., Bustad, T., &
discomfort in the AFC gate area. While it appears to
Tengstrand, H. (2014). Green train: Concept and technol-
just transfer the location of the overcrowding prob-
ogy overview. International Journal of Rail
lem, it is safer and easier for operators to manage Transportation, 2(1), 2–16. https://doi.org/10.1080/
congestion in the gate area rather than on the 23248378.2013.878291

JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS 379
Burr, T., Merrifield, S., Duffy, D., Griffiths, J., Wright, S., & Guo, X., Sun, H., Wu, J., Jin, J., Zhou, J., & Gao, Z. (2017).
Barker, G. (2008). Reducing passenger rail delays by better Multiperiod-based timetable optimization for metro tran-
management of incidents. National Audit Office for the sit networks. Transportation Research Part B:
Office of Rail Regulation, UK. Methodological, 96, 46–67. https://doi.org/10.1016/j.trb.
Bueno-Cadena, C. E. & Mun~oz, J. C., (2017). Reducing 2016.11.005
metro trip times and energy consumption through speed Halvorsen, A., Koutsopoulos, H. N., Lau, S., Au, T. & Zhao,
control, holding and boarding limits. Transportmetrica A: J., (2016). Reducing subway crowding: analysis of an off-
Transport Science, 13(9), 767–793. peak discount experiment in Hong Kong. Transportation
Cao, Z., Ceder, A., Li, D., & Zhang, S. (2019). Optimal syn- Research Record, 2544(1), 38–46.
chronization and coordination of actual passenger-rail Halvorsen, A., Koutsopoulos, H. N., Ma, Z. & Zhao, J.,
timetables. Journal of Intelligent Transportation Systems, (2019). Demand management of congested public trans-
23(3), 231–249. https://doi.org/10.1080/15472450.2018. port systems: a conceptual framework and application
1488132 using smart card data. Transportation, 1–29.
Chen, C., Varley, D., & Chen, J. (2011). What affects transit Hale, C. A., & Miller, M. (2013). Amenity and opportunity
ridership? A dynamic analysis involving multiple factors, at rail stations. Australian Planner, 50(1), 44–54. https://
lags and asymmetric behaviour. Urban Studies, 48(9), doi.org/10.1080/07293682.2012.703679
1893–1908. https://doi.org/10.1177/0042098010379280 H€anseler, F. S., van den Heuvel, J. P., Cats, O., Daamen,
Cheng, Y. H. (2010). Exploring passenger anxiety associated W., & Hoogendoorn, S. P. (2020). A passenger-pedestrian
with train travel. Transportation, 37(6), 875–896. https:// model to assess platform and train usage from automated
doi.org/10.1007/s11116-010-9267-z data. Transportation Research Part A: Policy and Practice,
Corman, F., D’Ariano, A., & Hansen, I. A. (2014). 132, 948–968. https://doi.org/10.1016/j.tra.2019.12.032
Evaluating disturbance robustness of railway schedules. Harris, N. (1994). Increased realism in modelling public
Journal of Intelligent Transportation Systems, 18(1), transport services. Transportation Planning Methods:
106–120. https://doi.org/10.1080/15472450.2013.801714 Volume 11. Proceedings of Seminar Held at the 22nd
Cox, T., Houdmont, J., & Griffiths, A. (2006). Rail passen- PTRC European Transport Forum, University of
ger crowding, stress, health and safety in Britain. Warwick, Coventry, UK, September 12–16 (Vol. P380).
Transportation Research Part A: Policy and Practice, Haywood, L., Koning, M., & Prud’Homme, R. (2018). The
40(3), 244–258. https://doi.org/10.1016/j.tra.2005.07.001 economic cost of subway congestion: Estimates from
Doggett, M., Douglas, N., & McGregor, G. (2004). The spa- Paris. Economics of Transportation, 14, 1–8. https://doi.
tial profile of rail trips within the Sydney CBD. 27th org/10.1016/j.ecotra.2017.10.001
Australasian Transport Research Forum, Adelaide, SA, Hoogendoorn, S. P. (2003). Microscopic simulation of pedes-
Australia, September 9–October 1. trian flows. 82nd Annual Meeting of the Transportation
Douglas, N. (2012). Modelling train and passenger capacity. Research Board, Washington, DC, USA, January 12–16.
Douglas Economics. Huynh, D. N., Boltze, M., & Vu, A. T. (2013). Modelling
Fang, J., Fujiyama, T., & Wong, H. (2019). Modelling pas- mixed traffic flow at signalized intersection using social
senger distribution on metro platforms based on passen- force model. Journal of the Eastern Asia Society for
gers’ choices for boarding cars. Transportation Planning Transportation Studies, 10, 1734–1749.
and Technology, 42(5), 442–458. https://doi.org/10.1080/ Ingvardson, J. B., Nielsen, O. A., Raveau, S., & Nielsen,
03081060.2019.1609218 B. F. (2018). Passenger arrival and waiting time distribu-
Fickling, R., Gunn, H., Kirby, H., Bradley, M., Heywood, C. tions dependent on train service frequency and station
(2008). The productive use of rail travel time and value of characteristics: A smart card data analysis. Transportation
travel time saving for travellers in the course of work. Research Part C: Emerging Technologies, 90, 292–306.
Proceedings of the European Transport Conference, https://doi.org/10.1016/j.trc.2018.03.006
Leeuwenhorst Conference Centre, Noordwijkerhout, the Ishaque, M. M., & Noland, R. B. (2009). Pedestrian and
Netherlands, October 6–8. vehicle flow calibration in multimodal traffic microsimu-
Galiza, R. J., Ferreira, L., Charles, P. (2011). Estimating the lation. Journal of Transportation Engineering, 135(6),
effects of older people in pedestrian flow: A micro-simula- 338–348. https://doi.org/10.1061/(ASCE)0733-
tion approach. Proceedings of the 90th Annual Meeting 947X(2009)135:6(338)
of the Transportation Research Board, Washington, DC, Jong, J., & Chang, E. (2011). Investigation and estimation of
USA, January 23–27 (pp. 1–13). train dwell time for timetable planning. Proceedings of
Gallo, M., De Luca, G., D’Acierno, L., & Botte, M. (2019). 9th World Congress on Railway Research, Lille, France,
Artificial neural networks for forecasting passenger flows May 22–26.
on metro lines. Sensors, 19(15), 3424. https://doi.org/10. KFH Group. (2013). Transit capacity and quality of service
3390/s19153424 manual (TCRP Report No. 165). Transit Cooperative
Goverde, R. M. (2010). A delay propagation algorithm for Research Program.
large-scale railway traffic networks. Transportation Khoshniyat, F., & Peterson, A. (2017). Improving train ser-
Research Part C: Emerging Technologies, 18(3), 269–287. vice reliability by applying an effective timetable robust-
https://doi.org/10.1016/j.trc.2010.01.002 ness strategy. Journal of Intelligent Transportation
Gripsrud, M., & Hjorthol, R. (2012). Working on the train: Systems, 21(6), 525–543. https://doi.org/10.1080/
From ‘dead time’ to productive and vital time. 15472450.2017.1326114
Transportation, 39(5), 941–956. https://doi.org/10.1007/ Kim, I., Galiza, R., & Ferreira, L. (2013). Modeling pedes-
s11116-012-9396-7 trian queuing using micro-simulation. Transportation

380 S.YOOETAL.
Research Part A: Policy and Practice, 49, 232–240. https:// pricing and fares (Transit Cooperative Research Program,
doi.org/10.1016/j.tra.2013.01.018 TCRP Report No. 95). Transportation Research Board.
| Klu€gl, | Rindsfu€ser, |     |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
F., & G. (2007). Large-scale agent-based Monteleone, M., Veraart, N., Chough, S., & Aviles, W.
pedestrian simulation. In P. Petta, J. P. Mu€ller, M. (2008). Pedestrian simulation modeling study for World
Klusch, & M. Georgeff (Eds.), Multiagent System Trade Center memorial. Transportation Research Record:
Technologies. MATES 2007. Lecture Notes in Computer Journal of the Transportation Research Board, 2073(1),
|     |     |     | 145–156). |     |     |     |     | 49–57. |     |     |     |     |     |     |     |
| --- | --- | --- | --------- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
Science (Vol. 4687, pp. Springer. https://doi.org/10.3141/2073-06
KOSIS. (2013). National Survey on Physical Activity. Mun~oz, J. C., Soza-Parra, J., Didier, A., & Silva, C. (2018).
Ministry of Culture, Sports and Tourism, South Korea. Alleviating a subway bottleneck through a platform gate.
http://kosis.kr/statHtml/statHtml.do?orgId=113&tblId=
|     |     |     |     |     |     |     |     | Transportation |     | Research | Part | A: Policy | and | Practice, | 116, |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------- | --- | -------- | ---- | --------- | --- | --------- | ---- |
446–455.
DT_113_STBL_1020215&conn_path=I2
Kretz, T. (2007). Pedestrian traffic: Simulation and experi- Olsson, N. O., & Haugland, H. (2004). Influencing factors
ments. Faculty of Physics, University of Duisburg. on train punctuality—Results from some Norwegian
Kretz, T. (2014). The effect of integrating travel time. In U. 387–397.
|         |     |           |     |      |               |     |         | studies. | Transport | Policy, | 11(4), |     | https://doi.org/ |     |     |
| ------- | --- | --------- | --- | ---- | ------------- | --- | ------- | -------- | --------- | ------- | ------ | --- | ---------------- | --- | --- |
| Kirsch, | U.  | Weidmann, |     | & M. | Schreckenberg |     | (Eds.), |          |           |         |        |     |                  |     |     |
10.1016/j.tranpol.2004.07.001
Pedestrian and Evacuation Dynamics 2012 (pp. Paulley, N., Balcombe, R., Mackett, R., Titheridge, H.,
1013–1027).
Springer. Preston, J., Wardman, M., Shires, J., & White, P. (2006).
| Krstanoski,                | N.      | (2014).      | Modelling     | passenger |          | distribution     | on          |             |        |                 |                                    |     |             |           |        |
| -------------------------- | ------- | ------------ | ------------- | --------- | -------- | ---------------- | ----------- | ----------- | ------ | --------------- | ---------------------------------- | --- | ----------- | --------- | ------ |
|                            |         |              |               |           |          |                  |             | The         | demand | for public      | transport:                         |     | The effects | of        | fares, |
| metro                      | station | platform.    | International |           |          | Journal          | for Traffic |             |        |                 |                                    |     |             |           |        |
|                            |         |              |               |           |          |                  |             | quality     | of     | service, income | and                                | car | ownership.  | Transport |        |
| and Transport              |         | Engineering, |               | 4(4),     | 456–465. | https://doi.org/ |             |             |        |                 |                                    |     |             |           |        |
|                            |         |              |               |           |          |                  |             | Policy,     | 13(4), | 295–306.        | https://doi.org/10.1016/j.tranpol. |     |             |           |        |
| 10.7708/ijtte.2014.4(4).08 |         |              |               |           |          |                  |             | 2005.12.004 |        |                 |                                    |     |             |           |        |
Lam, W. H., Cheung, C., & Poon, Y. (1998). A study of Ib(cid:2)an~ez,
|                |     |         |             |      |                 |              |        | Preston, | J., Wall, | G., Batley, |          | R.,            | J., | & Shires,       | J.  |
| -------------- | --- | ------- | ----------- | ---- | --------------- | ------------ | ------ | -------- | --------- | ----------- | -------- | -------------- | --- | --------------- | --- |
| train dwelling |     | time    | at the      | Hong | Kong            | mass transit | rail-  |          |           |             |          |                |     |                 |     |
|                |     |         |             |      |                 |              |        | (2009).  | Impact    | of delays   | on       | passenger      |     | train services: |     |
| way system.    |     | Journal | of Advanced |      | Transportation, |              | 32(3), |          |           |             |          |                |     |                 |     |
|                |     |         |             |      |                 |              |        | Evidence |           | from Great  | Britain. | Transportation |     | Research        |     |
285–295.
https://doi.org/10.1002/atr.5670320303 Record: Journal of the Transportation Research Board,
| Lee, J., Yoo, | S.,   | Kim,        | H., & | Chung,    | Y. (2018).    |               | The spatial |            | 14–23.     |                                 |      |               |              |           |         |
| ------------- | ----- | ----------- | ----- | --------- | ------------- | ------------- | ----------- | ---------- | ---------- | ------------------------------- | ---- | ------------- | ------------ | --------- | ------- |
|               |       |             |       |           |               |               |             | 2117(1),   |            | https://doi.org/10.3141/2117-03 |      |               |              |           |         |
| and temporal  |       | variation   | in    | passenger | service       | rate          | and its     |            |            |                                 |      |               |              |           |         |
|               |       |             |       |           |               |               |             | Puong,     | A. (2000). | Dwell                           | time | model         | and analysis |           | for the |
| impact        | on    | train dwell | time: |           | A time-series |               | clustering  |            |            |                                 |      |               |              |           |         |
|               |       |             |       |           |               |               |             | MBTA       | red        | line (Memo).                    |      | Massachusetts |              | Institute | of      |
| approach      | using | dynamic     |       | time      | warping.      | International |             |            |            |                                 |      |               |              |           |         |
|               |       |             |       |           |               |               |             | Technology |            | Research.                       |      |               |              |           |         |
725–736.
| Journal                                       | of Sustainable |      | Transportation, |         |            | 12(10), |            |           |            |                                   |     |        |     |         |     |
| --------------------------------------------- | -------------- | ---- | --------------- | ------- | ---------- | ------- | ---------- | --------- | ---------- | --------------------------------- | --- | ------ | --- | ------- | --- |
|                                               |                |      |                 |         |            |         |            | Saulwick, | J.         | (2014). Double-decker             |     | trains | a   | mistake | for |
| https://doi.org/10.1080/15568318.2018.1432731 |                |      |                 |         |            |         |            |           | O’Farrell. |                                   |     |        |     |         |     |
|                                               |                |      |                 |         |            |         |            | Sydney    |            | http://www.smh.com.au/nsw/double- |     |        |     |         |     |
| Lee, J. Y.,                                   | &              | Lam, | W. H.           | (2008). | Simulating |         | pedestrian |           |            |                                   |     |        |     |         |     |
decker-trains-a-mistake-for-sydney-ofarrell-20140324-
| movements |     | at signalized |     | crosswalks |     | in Hong | Kong. |     |     |     |     |     |     |     |     |
| --------- | --- | ------------- | --- | ---------- | --- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
35dau.html
| Transportation |     | Research |     | Part | A: Policy | and | Practice, |     |     |     |     |     |     |     |     |
| -------------- | --- | -------- | --- | ---- | --------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
1314–1325. Seoulmetro. (2017). The number of alighting and boarding
| 42(10), |     |     | https://doi.org/10.1016/j.tra.2008.06. |     |     |     |     |            |     |                  |     |       |        |       |        |
| ------- | --- | --- | -------------------------------------- | --- | --- | --- | --- | ---------- | --- | ---------------- | --- | ----- | ------ | ----- | ------ |
|         |     |     |                                        |     |     |     |     | passengers |     | per each station | on  | Seoul | Metro. | Seoul | Metro, |
009
|                 |     |     |            |     |     |         |            | South | Korea. | http://www.seoulmetro.co.kr/kr/board. |     |     |     |     |     |
| --------------- | --- | --- | ---------- | --- | --- | ------- | ---------- | ----- | ------ | ------------------------------------- | --- | --- | --- | --- | --- |
| Li, D., Daamen, |     | W., | & Goverde, | R.  | M.  | (2016). | Estimation |       |        |                                       |     |     |     |     |     |
do?menuIdx=548&bbsIdx=2204536.
| of train | dwell | time | at short | stops | based | on track | occupa- |     |     |     |     |     |     |     |     |
| -------- | ----- | ---- | -------- | ----- | ----- | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
tion event data: A study at a Dutch railway station. Sørensen, A. Ø., Landmark, A. D., Olsson, N. O., & Seim,
|         |     |          |                 |     |     |        | 877–896. | A. A.          | (2017). | Method   | of analysis | for     | delay propagation |          | in  |
| ------- | --- | -------- | --------------- | --- | --- | ------ | -------- | -------------- | ------- | -------- | ----------- | ------- | ----------------- | -------- | --- |
| Journal | of  | Advanced | Transportation, |     |     | 50(5), |          |                |         |          |             |         |                   |          |     |
|         |     |          |                 |     |     |        |          | a single-track |         | network. | Journal     | of Rail | Transport         | Planning |     |
https://doi.org/10.1002/atr.1380
|            |         |     |            |     |               |     |            | & Management, |     | 7(1–2), | 77–97. |     |     |     |     |
| ---------- | ------- | --- | ---------- | --- | ------------- | --- | ---------- | ------------- | --- | ------- | ------ | --- | --- | --- | --- |
| Li, S. M., | & Wong, | F.  | C. (1994). | The | effectiveness |     | of differ- |               |     |         |        |     |     |     |     |
ential pricing on route choice. Transportation, 21(3), Stringer, S. M. (2017). The economic cost of subway delays.
| 307–324. |     |     |     |     |     |     |     | Bureau | of  | Budget, | USA. | https://comptroller.nyc.gov/ |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | ------- | ---- | ---------------------------- | --- | --- | --- |
https://doi.org/10.1007/BF01099216
reports/the-economic-cost-of-subway-delays/
| Lin, T. M., | &         | Wilson, | N. H.    | (1992). | Dwell          | time | relation- |          |     |         |          |     |        |     |         |
| ----------- | --------- | ------- | -------- | ------- | -------------- | ---- | --------- | -------- | --- | ------- | -------- | --- | ------ | --- | ------- |
|             |           |         |          |         |                |      |           | Sun, H., | Wu, | J., Wu, | L., Yan, | X., | & Gao, | Z.  | (2016). |
| ships       | for light | rail    | systems. |         | Transportation |      | Research  |          |     |         |          |     |        |     |         |
Record, 1361, 287–295. Estimating the influence of common disruptions on
Litman, T. (2017). Understanding transport demands and urban rail transit networks. Transportation Research Part
|               |     |        |     |       |         |        |        | A: Policy | and | Practice, | 94, 62–75. | https://doi.org/10.1016/ |     |     |     |
| ------------- | --- | ------ | --- | ----- | ------- | ------ | ------ | --------- | --- | --------- | ---------- | ------------------------ | --- | --- | --- |
| elasticities: | How | prices | and | other | factors | affect | travel |           |     |           |            |                          |     |     |     |
j.tra.2016.09.006
| behavior. | Victoria | Transport |     | Policy | Institute. |     |     |     |     |     |     |     |     |     |     |
| --------- | -------- | --------- | --- | ------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Mahudin, N. D. M., Cox, T., & Griffiths, A. (2011). Sun, H., Wu, J., Ma, H., Yang, X., & Gao, Z. (2019). A bi-
Modelling the spillover effects of rail passenger crowding objective timetable optimization model for urban rail
on individual well being and organisational behaviour. transit based on the time-dependent passenger volume.
|          |              |     |     |           |              |     |      | IEEE | Transactions | on  | Intelligent | Transportation |     | Systems, |     |
| -------- | ------------ | --- | --- | --------- | ------------ | --- | ---- | ---- | ------------ | --- | ----------- | -------------- | --- | -------- | --- |
| WIT      | Transactions |     | on  | the Built | Environment, |     | 116, |      |              |     |             |                |     |          |     |
| 227–238. |              |     |     |           |              |     |      |      | 604–615.     |     |             |                |     |          |     |
https://doi.org/10.2495/UT110201 20(2), https://doi.org/10.1109/TITS.2018.
| Mahudin, | N.  | D. M., | Cox, | T., | & Griffiths, |     | A. (2012). | 2818182 |     |     |     |     |     |     |     |
| -------- | --- | ------ | ---- | --- | ------------ | --- | ---------- | ------- | --- | --- | --- | --- | --- | --- | --- |
Measuring rail passenger crowding: Scale development Teknomo, K. (2006). Application of microscopic pedestrian
and psychometric properties. Transportation Research simulation model. Transportation Research Part F: Traffic
|     |     |     |     |     |     |     | 38–51. |     |     |     |     | 15–27. |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | ------ | --- | --- | --- |
Part F: Traffic Psychology and Behaviour, 15(1), Psychology and Behaviour, 9(1), https://doi.org/10.
https://doi.org/10.1016/j.trf.2011.11.006 1016/j.trf.2005.08.006
McCollom, B. E., & Pratt, R. H. (2004). Traveler response to Wardman, M., & Whelan, G. (2011). Twenty years of rail
transportation system changes. Chapter 12—Transit crowding valuation studies: Evidence and lessons from

|     |     |     |     |     |     |     | JOURNALOFINTELLIGENTTRANSPORTATIONSYSTEMS |     |     |     |     |     | 381 |
| --- | --- | --- | --- | --- | --- | --- | ----------------------------------------- | --- | --- | --- | --- | --- | --- |
British experience. Transport Reviews, 31(3), 379–398. Xu, X., Li, H., Liu, J., Ran, B., & Qin, L. (2019). Passenger
https://doi.org/10.1080/01441647.2010.519127 flow control with multi-station coordination in
Weston, J. (1989). Train service model – Technical guide subway networks: Algorithm development and real-
(London Underground Operational Research Note 89/ world case study. Transportmetrica B: Transport
|             |     |             |          |     |     |     | Dynamics, | 7(1), | 446–472. |     | https://doi.org/10.1080/ |     |     |
| ----------- | --- | ----------- | -------- | --- | --- | --- | --------- | ----- | -------- | --- | ------------------------ | --- | --- |
| 18). London |     | Underground | Limited. |     |     |     |           |       |          |     |                          |     |     |
21680566.2018.1434020
| Wiggenraad, | P.  | (2001). | Alighting and | boarding | times | of pas- |     |     |     |     |     |     |     |
| ----------- | --- | ------- | ------------- | -------- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- |
sengers at Dutch railway stations. TRAIL Research Yuan, J., & Hansen, I. A. (2007). Optimizing capacity
|     |     |     |     |     |     |     | utilization | of  | stations | by  | estimating | knock-on |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | --- | -------- | --- | ---------- | -------- | --- |
School.
|             |             |            |            |          |               |        | train           | delays. | Transportation  |     | Research                   | Part | B:  |
| ----------- | ----------- | ---------- | ---------- | -------- | ------------- | ------ | --------------- | ------- | --------------- | --- | -------------------------- | ---- | --- |
| Wirasinghe, | S.,         | & Szplett, | D. (1984). | An       | investigation | of     |                 |         |                 |     |                            |      |     |
|             |             |            |            |          |               |        | Methodological, |         | 41(2), 202–217. |     | https://doi.org/10.1016/j. |      |     |
| passenger   | interchange |            | and train  | standing | time          | at LRT |                 |         |                 |     |                            |      |     |
trb.2006.02.004
| stations: | (ii) | Estimation | of standing |     | time. Journal | of  |     |     |     |     |     |     |     |
| --------- | ---- | ---------- | ----------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
13–24. Yuan, F., Sun, H., Kang, L., & Wu, J. (2020). Passenger flow
| Advanced | Transportation, |     | 18(1), |     | https://doi.org/10. |     |                    |     |           |      |                   |         |     |
| -------- | --------------- | --- | ------ | --- | ------------------- | --- | ------------------ | --- | --------- | ---- | ----------------- | ------- | --- |
|          |                 |     |        |     |                     |     | control strategies |     | for urban | rail | transit networks. | Applied |     |
1002/atr.5670180103
|            |      |            |           |               |          |     | Mathematical | Modelling, |     | 82, 168–188. | https://doi.org/10. |     |     |
| ---------- | ---- | ---------- | --------- | ------------- | -------- | --- | ------------ | ---------- | --- | ------------ | ------------------- | --- | --- |
| Xu, X. Y., | Liu, | J., Li, H. | Y., & Hu, | J. Q. (2014). | Analysis | of  |              |            |     |              |                     |     |     |
1016/j.apm.2020.01.041
subway station capacity with the use of queueing theory. Yue, H., Guan, H., Zhang, J., & Shao, C. (2010). Study on bi-
| Transportation |     | Research | Part C: | Emerging | Technologies, |     |     |     |     |     |     |     |     |
| -------------- | --- | -------- | ------- | -------- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
directionpedestrianflowusingcellularautomatasimulation.
| 38, 28–43. | https://doi.org/10.1016/j.trc.2013.10.010 |            |              |     |                   |     |            |             |           |     |                   |     |         |
| ---------- | ----------------------------------------- | ---------- | ------------ | --- | ----------------- | --- | ---------- | ----------- | --------- | --- | ----------------- | --- | ------- |
|            |                                           |            |              |     |                   |     | Physica A: | Statistical | Mechanics | and | Its Applications, |     | 389(3), |
| Xu, X. Y., | Liu,                                      | J., Li, H. | Y., & Jiang, | M.  | (2016). Capacity- |     |            |             |           |     |                   |     |         |
527–539.https://doi.org/10.1016/j.physa.2009.09.035
oriented passenger flow control under uncertain demand: Zhang, Q., Han, B., & Li, D. (2008). Modeling and simula-
Algorithm development and real-world case study. tion of passenger alighting and boarding movement in
| Transportation |     | Research | Part     | E:  | Logistics | and |               |           |     |                |          |      |     |
| -------------- | --- | -------- | -------- | --- | --------- | --- | ------------- | --------- | --- | -------------- | -------- | ---- | --- |
|                |     |          |          |     |           |     | Beijing metro | stations. |     | Transportation | Research | Part | C:  |
|                |     |          | 130–148. |     |           |     |               |           |     | 635–649.       |          |      |     |
Transportation Review, 87, https://doi.org/10. Emerging Technologies, 16(5), https://doi.org/10.
| 1016/j.tre.2016.01.004 |     |     |     |     |     |     | 1016/j.trc.2007.12.001 |     |     |     |     |     |     |
| ---------------------- | --- | --- | --- | --- | --- | --- | ---------------------- | --- | --- | --- | --- | --- | --- |