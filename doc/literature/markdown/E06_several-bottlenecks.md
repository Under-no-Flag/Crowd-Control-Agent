|     |     |     |          | Pedestrian |     | flow   | through        | multiple |     | bottlenecks |              |     |     |     |     |
| --- | --- | --- | -------- | ---------- | --- | ------ | -------------- | -------- | --- | ----------- | ------------ | --- | --- | --- | --- |
|     |     |     |          | Ezaki,1,∗  |     |        | Yanagisawa,2,† |          |     |             | Nishinari3,‡ |     |     |     |     |
|     |     |     | Takahiro |            |     | Daichi |                |          | and | Katsuhiro   |              |     |     |     |     |
1Department
|     |     |     |                |     | of  | Aeronautics | and           | Astronautics, |     | School | of Engineering, |       |     |     |     |
| --- | --- | --- | -------------- | --- | --- | ----------- | ------------- | ------------- | --- | ------ | --------------- | ----- | --- | --- | --- |
|     |     |     | The University |     | of  | Tokyo,      | 7-3-1, Hongo, | Bunkyo-ku,    |     | Tokyo  | 113-8656,       | Japan |     |     |     |
2College
|     |     |     | of  | Science, | Ibaraki | University, | 2-1-1, | Bunkyo, |     | Mito, | Ibaraki, | 310-8512, | Japan |     |     |
| --- | --- | --- | --- | -------- | ------- | ----------- | ------ | ------- | --- | ----- | -------- | --------- | ----- | --- | --- |
3Research
|     |     |     |                |     |           | Center | for Advanced       |     | Science    | and Technology, |           |     |       |     |     |
| --- | --- | --- | -------------- | --- | --------- | ------ | ------------------ | --- | ---------- | --------------- | --------- | --- | ----- | --- | --- |
|     |     |     | The University |     | of Tokyo, |        | 4-6-1, Komaba,     |     | Meguro-ku, | Tokyo           | 153-8904, |     | Japan |     |     |
|     |     |     |                |     |           |        | (Dated: November5, |     | 2018)      |                 |           |     |       |     |     |
We investigate the dynamics of the evacuation process with multiple bottlenecks using the floor
2102 peS 31  ]hp-cos.scisyhp[  1v8772.9021:viXra
field model. To deal with this problem, we first focus on a part of the system and report its
microscopic behavior. The system is controlled by parameters of inflow and the competitiveness of
thepedestrians,andlargeinflowleadstoacongestedsituation. Throughsimulations,themetastable
state induced by conflicts of pedestrians is observed. The metastability is related to the phase
transition from free flow to congestion. The critical condition of the transition is theoretically
derived.
In addition, we give simulation results of situations with multiple bottlenecks. They imply that
local improvement of pedestrian flow sometimes adversely affects the total evacuation time, and
|     | that | thetotal | optimization |     | of  | thesystem | is not | straightforward. |     |     |     |     |     |     |     |
| --- | ---- | -------- | ------------ | --- | --- | --------- | ------ | ---------------- | --- | --- | --- | --- | --- | --- | --- |
I. INTRODUCTION rangeofpracticalproblems. In this study, different from
|                 |                                     |          |         |        |                |           |         | most    | other   | studies   | of              | networks, | each  | node itself | has a |
| --------------- | ----------------------------------- | -------- | ------- | ------ | -------------- | --------- | ------- | ------- | ------- | --------- | --------------- | --------- | ----- | ----------- | ----- |
|                 |                                     |          |         |        |                |           |         | complex |         | dynamics; | we              | therefore | begin | by focusing | on a  |
| Dynamical       | behavior                            |          | of      | crowds | has            | attracted | many    |         |         |           |                 |           |       |             |       |
|                 |                                     |          |         |        |                |           |         | single  | segment |           | of the network. |           |       |             |       |
| physicists      | over                                | the last | decades | for    | its nontrivial |           | charac- |         |         |           |                 |           |       |             |       |
| teristics[1,2]. | Themotionofpedestrianscanberegarded |          |         |        |                |           |         |         |         |           |                 |           |       |             |       |
asaproblemofamany-bodysystemof“self-driven”par-
| ticles.             | In order        | to investigate |             | the        | collective    | phenomena |            |     |     |     |     |     |     |     |     |
| ------------------- | --------------- | -------------- | ----------- | ---------- | ------------- | --------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
| of the system,      |                 | many           | microscopic |            | models        | have      | been de-   |     |     |     |     |     |     |     |     |
| veloped:            | the social      | force          | model       | [3],       | the           | floor     | field (FF) |     |     |     |     |     |     |     |     |
| model [4–12],       | the             | lattice        | gas         | model      | [13],         | etc. In   | addition   |     |     |     |     |     |     |     |     |
| to the simulations, |                 | much           | effort      | has        | also          | been      | devoted to |     |     |     |     |     |     |     |     |
| experimental        | studies         |                | [14, 15].   | In         | this research |           | field, the |     |     |     |     |     |     |     |     |
| evacuation          | of crowds       |                | has been    | vigorously |               | studied   | since      |     |     |     |     |     |     |     |     |
| it is of            | greatimportance |                | to          | design     | buildings     | properly  | for        |     |     |     |     |     |     |     |     |
thecaseofemergency,inthecontextofriskmanagement
[16]. Oneremarkablephenomenonobservedduringevac-
|     |     |     |     |     |     |     |     |     |     |     |     |     |     | (cid:5) (cid:4) (cid:6)(cid:7) (cid:8)(cid:9) (cid:10) (cid:11) (cid:12) (cid:13) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------------------------------------------------------------------- | --- |
uationistheclusteringofpedestriansatbottleneckssuch
|     |     |     |     |     |     |     |     |     |     | (cid:1) (cid:0) | (cid:2)(cid:3) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------- | -------------- | --- | --- | --- | --- |
as exits (arching). When more than one pedestrian tries (cid:14) (cid:15) (cid:16) (cid:17) (cid:18) (cid:19) (cid:20) (cid:21)(cid:22) (cid:23) (cid:24)(cid:25)(cid:26) (cid:27)
| tomovetothesameplace,theconflict |                 |     |     |            | occurs,decreasing |              |      |     |     |     |     |     |     |     |     |
| -------------------------------- | --------------- | --- | --- | ---------- | ----------------- | ------------ | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
| the outflow                      | of pedestrians. |     |     | The effect | of                | the conflict | is a |     |     |     |     |     |     |     |     |
dominant factor of total evacuation time; however, only FIG. 1. Schematic diagram of pedestrian evacuation from
a few theoretical analyses have been performed so far a building. A single segment enclosed with dotted lines is
[6–9]. In previous studies, the evacuation process from a mainly focused on.
| singleroomhasmainlybeeninvestigated. |     |     |     |     |     | However,inan |     |     |     |     |     |     |     |     |     |
| ------------------------------------ | --- | --- | --- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
actual emergency, the pedestrian flow experiences many In this paper, the overall argument is based on the
bottlenecks and mergestogether towardthe exit. To the FF model, which is one of the well-established cellular
| authors’ | knowledge, | no  | systematic |     | approach |     | to evacua- |     |     |     |     |     |     |     |     |
| -------- | ---------- | --- | ---------- | --- | -------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
automatamodelsfordescribingthepedestriandynamics.
tion from complex buildings has been proposed. This The model is convenientnot only for simplicity and ease
study provides a first step toward the understanding of of use, but for its extensibility [5–12].
| the problem. | First, | as  | illustrated |     | in Fig. | 1, we | abstract |     |            |     |              |     |       |             |        |
| ------------ | ------ | --- | ----------- | --- | ------- | ----- | -------- | --- | ---------- | --- | ------------ | --- | ----- | ----------- | ------ |
|              |        |     |             |     |         |       |          |     | The effect | of  | the conflict | was | first | implemented | in the |
the most important factors, i.e., bottlenecks and their FF model by introducing the friction parameter in Refs.
connectivity as a network. By considering this kind of [5, 6]. In the present study, we use a more general ver-
| a general | network, | one | can | apply | our results |     | to a broad |      |             |              |                |        |          |              |        |
| --------- | -------- | --- | --- | ----- | ----------- | --- | ---------- | ---- | ----------- | ------------ | -------------- | ------ | -------- | ------------ | ------ |
|           |          |     |     |       |             |     |            | sion | of          | the friction | parameter,     |        | namely,  | the friction | func-  |
|           |          |     |     |       |             |     |            | tion | which       | was          | first proposed |        | in Ref.  | [8]. The     | motion |
|           |          |     |     |       |             |     |            | of   | pedestrians |              | involved       | in the | conflict | is canceled  | with   |
∗ ezaki@jamology.rcast.u-tokyo.ac.jp a certain probability determined by the friction func-
† daichi@mx.ibaraki.ac.jp tion,whichcontrolsthestrengthofcloggingandsticking
| ‡ tknishi@mail.ecc.u-tokyo.ac.jp |     |     |     |     |     |     |     | among |     | pedestrians. |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | ------------ | --- | --- | --- | --- | --- |

2
In addition to exits, we set an entrance providing the
system with pedestrians with a certain probability every
timestep. Thestochasticentranceisconvenientforusto
controltheinflowofpedestrians[9,10],andbyregarding
it as inflow from an exit of the previous bottleneck, we
canevaluatetheeffectofconnectivityofthe bottlenecks.
The rest of this paper is organized as follows. Section
II gives the definition of the model. In Sec. III, sim-
ulation results are shown. To explain the phenomenon
analytically,weproposethesecond-orderclusterapprox-
imation in Sec. IV. Finally, we summarize the argument
in Sec. V.
II. MODEL
A. Floor field model
We consider a two-dimensional lattice representing a
roomwithanentranceandexit,consistingofN×N sites
labeled (i,j) (i,j = 1,2,···,N). Each site can contain
onlyonepedestrianatmost. Everytimesteppedestrians
choose one destination site out of their five neighboring
sites including the present site : (i,j), (i + 1,j), (i −
1,j), (i,j + 1), and (i,j − 1) (see Fig. 2), according
to two types of FFs. One of the FFs is the static FF
(S )describingtheshortestdistancetotheexitsite,and
ij
the other is the dynamic FF (D ) expressing the total
ij
number of pedestrians who have visited the site. The
dynamic FF has the dynamics of diffusion and decay,
unlike the static FF [4]. The transition probability p
ij
for a jump to the neighboringsite (i,j)is determined by
the following expression:
p =Zξ exp(−k S +k D ), (1)
ij ij s ij d ij
wherek andk arenon-negativesensitivityparameters,
s d
and Z stands for the normalization factor. ξ returns 0
for forbidden transitions such as to a wall, an obstacle,
and neighboring occupied sites, and returns 1 for other
transitions. In this paper, the static FF is given by the
L2 norm as
S = (x −x )2+(y −y )2, (2)
ij q ij ex ij ex
where (x ,y ) and (x ,y ) are the coordinates of the
ij ij ex ex
site (i,j) and the exit site, respectively. On the other
hand, we ignore the effect of the dynamic FF (k = 0)
d
sinceitdoesnotgreatlyaffecttheargumentsinthiswork
[17].
B. Conflict resolution
Duetotheuseofparallelupdateithappensthatmore
than one pedestrian tries to choose the same site, which
is called the conflict. The simplest solution of the con-
flictistochooseonepedestrianrandomlyto movetothe
K
H
G
F
I
C
./ 0
D
12
?
6
(cid:31) !"
(cid:28)(cid:29)(cid:30)
$%&’ (
@AB 3
L
7
#
4
8 9:;
)*
5
< =>
+ ,-
E
J
FIG. 2. Update rules. Each pedestrian can hop to its neigh-
boringsitesorstayatitspresentsiteinatimestep. Pedestri-
ans enter the area from the entrance with the probability α,
and leave thearea from the exit with theprobability β =1.
site, and keep other pedestrians at their present sites.
However, in actual situations, pedestrian flow is often
cloggedbymorethanonepedestrianmovingatthesame
time. To model this effect, the friction parameter has
been introduced [5, 6], and many significant results have
been obtained so far. In a recent study [8], the friction
function has been proposed to describe the effect more
precisely. Inthefrictionfunction,thenumberofpedestri-
ansinvolvedintheconflict,k,isreflectedtoitsresolution
probability. In this paper, we assume φ in the following
form as in Ref. [8, 9]:
φ(ζ,k)=1−(1−ζ)k−kζ(1−ζ)k−1. (3)
Here, ζ ∈[0,1] is the friction coefficient representing the
strengthofthecloggingirrelevanttok. Thisφisamono-
tonically increasing function of k and ζ. Note that this
choiceofφisoneofthepossibleexpressions. Ifonetakes
the friction function independent of k, it coincides with
the friction parameter.
Each conflict is resolved with probability 1−φ(ζ,k),
andoneofk pedestriansis randomlyselectedtomoveto
the site, otherwise, the conflict remains.
C. Entrance and exit
In each time step, a pedestrian is provided to an en-
trance site with the probability α ∈ [0,1] if the site is
empty, and removed from an exit site with probability
β. (See Fig. 2.) In this paper, we assume that each
room has enough space so that pedestrians at exit sites
are smoothly accepted to the next room, namely, β =1.

3
Q R S
(cid:7) (cid:3) (cid:1) (cid:253) œ (cid:247)
(cid:244)
LMN
# (cid:4)(cid:5) (cid:136)(cid:220)(cid:29) Æ(cid:153)(cid:160)¯(cid:204)P(cid:138)xØ(cid:21)(cid:28)˘(cid:247)ßWez(cid:150)V(cid:219),7CXju¶(cid:216)"[‰B(cid:158)»˝(cid:14)(cid:17)(cid:27)!*FL]‘y(cid:176)Øº(cid:239)(cid:242)(cid:4)Crx{(cid:211)(cid:217)Ø(cid:0)(cid:18)!hl(cid:142)(cid:144)(cid:146)ƒ¤›¿(cid:229)(cid:247)(cid:23)(cid:24)(cid:31)!oßOx(cid:137)‹(cid:215)œa^(cid:156)(cid:157)…(cid:201)ˇœ(cid:4)(cid:6)(cid:9)(cid:10)(cid:25)(6<R[vwx|(cid:127)'`˜˙¨(cid:224)(cid:243)(cid:1)(cid:8)(cid:17)(cid:20)(cid:23)/egm(cid:128)(cid:129)(cid:135)(cid:141)(cid:144)(cid:150)(cid:160)'•»¿˜(cid:201)(cid:229)(cid:237)(cid:253)(cid:6)%(GL^op(cid:129)(cid:134)(cid:153)(cid:157)§•(cid:209)(cid:212)(cid:213)º(cid:238)(cid:242)(cid:5)(cid:14)(cid:20)(cid:27)(cid:30) IJK (cid:3)K(cid:213)“¤“«(cid:176)–”˜(cid:228)(cid:230)ł(cid:5)(cid:11)(cid:12)(cid:16)(cid:20)(cid:21)(cid:26)(cid:30)".2C\{(cid:128)(cid:131)(cid:132)(cid:133)(cid:138)(cid:139)(cid:140)(cid:158)(cid:159)¡⁄†‡(cid:181)…˚(cid:221)(cid:229)(cid:238)(cid:13)(cid:14)(cid:15)(cid:26)%&-9=^clw(cid:137)(cid:151)(cid:153)(cid:154)(cid:157)(cid:158)¥«…ˇ(cid:215)(cid:221)Æ(cid:239)ıøœß(cid:252)(cid:255)(cid:1)(cid:4)(cid:20)(cid:26)(cid:28))?@BEZ_mwy(cid:131)(cid:132)(cid:140)(cid:141)(cid:148)“–†»‰(cid:190)(cid:192)˙˝˛(cid:211)(cid:219)(cid:220)(cid:222)(cid:228)œ(cid:253)(cid:11)(cid:13)(cid:25)(cid:26)(cid:30)…—‚vb(cid:240)(cid:210)(cid:230)(cid:6)˚ł(cid:2)(cid:23)(cid:26)(cid:143)!/hjp(cid:133)fi˘(cid:10)m(cid:146)¡§fl¿¯˚¸—(cid:218)(cid:220)(cid:223)ª(cid:229)(cid:236)ø(cid:1)(cid:13)(cid:19)(cid:23);=EIUZacdfk(cid:130)(cid:134)(cid:144)«›”´˛(cid:217)ª(cid:228)(cid:231)æ(cid:246)(cid:6)(cid:11)(cid:21)(cid:31)(,;BEJTU]_abijot(cid:133)(cid:134)(cid:147)(cid:148)(cid:149)(cid:156)”‰(cid:190)—(cid:209)(cid:213)(cid:216)(cid:226)(cid:243)(cid:254)(cid:13)(cid:16)(cid:21)(cid:25)(cid:30)-/34;FKSTUv(cid:139)(cid:149)(cid:150)(cid:151)(cid:152)(cid:154)⁄'‡·(cid:181)˘ˇ(cid:226)ªæø(cid:0)(cid:2)(cid:4)(cid:7)(cid:12)(cid:15)(cid:16)(cid:22)T†(cid:13)„(cid:211)+˝(cid:1)I(cid:224)¯º(cid:255)(cid:19)(cid:21)5Iu(cid:129)(cid:146)(cid:151)˜(cid:220)(cid:224)(cid:229)13FMd(cid:131)…˙(cid:255)(cid:22) %]qu(cid:129)(cid:134)(cid:137)(cid:160)'«›„ˆ(cid:216)(cid:238)(cid:30)*/56Safk(cid:136)(cid:152)£ƒ‹·(cid:181)¶˛(cid:221)(cid:222)(cid:231)(cid:237)(cid:238)(cid:240)(cid:252)(cid:7)(cid:15)%’/19HMTbhmprtu~(cid:129)(cid:149)(cid:152)(cid:155)£¥fi»(cid:190)¿(cid:192)(cid:201)ˇ(cid:212)(cid:213)(cid:215)Łı(cid:252)(cid:16)(cid:25)"#)0238@FILOS(cid:131)(cid:136)(cid:143)(cid:146)(cid:159)ƒ›†‡¯˘˙¸(cid:223)ª(cid:231)Œ(cid:236)(cid:240)(cid:5)(cid:8)(cid:10)(cid:23)(cid:27)(cid:31)#’+.05AVWeikz{(cid:127)(cid:130)(cid:133)(cid:136)(cid:137)(cid:143)(cid:158)(cid:159)(cid:160)¢”…´¯¨˚Æ(cid:231)(cid:252)(cid:9)(cid:17)(cid:243)<ps‡(cid:132)}˝œß(cid:3)(cid:29)%*/3Z^{(cid:158)⁄¥«·(cid:219)(cid:254)(cid:18)(cid:19)(cid:21)@jz(cid:151)(cid:152)(cid:156)–˛(cid:14)(cid:23)(cid:27)9:ABVW‘ix(cid:128)(cid:131)(cid:154)¡fl(cid:181)(cid:192)¨(cid:222)(cid:236)(cid:242)(cid:243)(cid:254)(cid:6)%+12IY‘bdjx(cid:139)(cid:149)(cid:159)¢⁄(cid:192)`ˆ(cid:215)(cid:216)(cid:239)æ(cid:242)ı(cid:22)(cid:29)(cid:31)#,38>@ABJOPlq(cid:137)(cid:141)(cid:154)ƒ¤‰—(cid:211)Æ(cid:226)Œ(cid:237)ł(cid:2)(cid:3)(cid:5)(cid:12)(cid:24)(cid:27)(cid:28)(cid:30)?DRWYhqsy}~(cid:130)(cid:140)(cid:145)(cid:155)¡¤“fifl„ˆ¨(cid:210)(cid:218)(cid:224)º(cid:3)(cid:7)(cid:14)(cid:17)(cid:29)$89:IJQR[cdfnt(cid:138)(cid:156)(cid:176)(cid:201)—(cid:217)(cid:221)(cid:230)ı(cid:246)(cid:3)(cid:10)f(cid:12)t(cid:29)(cid:144)v(cid:210)En(cid:157)(cid:231)(cid:19)1g(cid:154)Øy(cid:145)(cid:158)¶‚ß(cid:3)e(cid:156)–(cid:209)(cid:211)(cid:215)(cid:242)(cid:4)(cid:15)(cid:20)(cid:25)).6EG]co(cid:148)(cid:156)'(cid:181)‚ˆ(cid:201)(cid:204)(cid:230)(cid:239)(cid:9)(cid:14)(cid:20)(cid:22)(cid:30) 2?ACJPW]lq(cid:133)(cid:140)(cid:153)(cid:155)(cid:158)¥¶„”»˜—(cid:221)ÆªØ(cid:238)(cid:247)(cid:0)(cid:12)(cid:26)*+5>FPZ^_(cid:150)(cid:151)§‡¶˚(cid:212)(cid:213)(cid:219)Łø(cid:1)(cid:3)(cid:7)(cid:8)(cid:18)(cid:21)(cid:31)$’(,>CXZ\pw(cid:147)(cid:160)(cid:190)(cid:217)(cid:219)(cid:246)(cid:2)(cid:3)(cid:24)4QSgj(cid:143)(cid:148)(cid:151)‹˘¸(cid:216)(cid:222)(cid:223)(cid:236)(cid:10)(cid:18) $.>Q(cid:127)⁄‚`´˛(cid:230)(cid:238)æ(cid:244)(cid:9)(cid:15)(cid:19)(cid:24)"&6D(cid:128)¡£«fi˜Ł(cid:237)9§(cid:190)od(cid:145)ˇu(cid:128)L(cid:146)(cid:218)(cid:219)(cid:26)(cid:30)@˝(cid:246)ø(cid:255)#\(cid:13),-C`(cid:11)(cid:12)(cid:13)(cid:19)(cid:27)8Dy(cid:218)k(cid:139)(cid:147)ß(cid:254)CD(cid:159)(cid:212)Ø(cid:26)Ii†(cid:253)(cid:9)(cid:27)(cid:30)7MT(cid:216)(cid:17)GS(cid:148)(cid:149)(cid:213)(cid:221)(cid:228)(cid:229)Ø(cid:243)(cid:253)"8;PSY[emx(cid:128)(cid:130)(cid:138)(cid:140)(cid:145)(cid:147)fl”‰´(cid:210)(cid:216)Œ(cid:252)(cid:1)(cid:5)(cid:6)(cid:16)$&,-09:<DGXans(cid:127)(cid:135)(cid:139)(cid:141)(cid:147)(cid:160)¡¤¿ˆ˚¸(cid:210)(cid:219)(cid:220)ø(cid:1)(cid:9)(cid:10)(cid:19)(cid:20)(cid:31)’67bcfgkrz(cid:138)(cid:142)(cid:143)(cid:155)£⁄†‚»(cid:190)¯(cid:220)ª(cid:2)(cid:16)(cid:20)(cid:23)0=El(cid:129)(cid:137)(cid:150)(cid:151)•ŁØ(cid:253)(cid:255) 5?KVn(cid:142)¢“(cid:214)(cid:219)(cid:247)ø!*Hu|£§·(cid:204)(cid:228)(cid:246)a~‹(cid:215)(cid:218)(cid:223)(cid:239)ł(cid:255)(cid:253)(cid:15)1;?@M(cid:153)(cid:155)›»(cid:209)(cid:213)(cid:230)Ł(cid:254)(cid:6).6?Q^aj(cid:129)§«fi‰(cid:1)(cid:5)(cid:26)m(cid:149)•ˆ(cid:221)Ł(cid:238)(cid:253)28?q(cid:130)(cid:132)‰(cid:220)(cid:223)Æ(cid:238)ø(cid:2)(cid:5)(cid:10)(cid:16)(cid:27)’(7>CHQdklnrvw~(cid:127)(cid:134)(cid:136)(cid:137)(cid:139) (cid:141) (cid:149)(cid:150)(cid:160)‹„…—(cid:214)(cid:218)(cid:222)(cid:231)æ(cid:247)(cid:10)(cid:29)!’.5ENYZ_gikpy{(cid:129)(cid:132)(cid:138)(cid:142)(cid:146)ƒ§(cid:176)·•(cid:190)(cid:192)˝ˇ(cid:212)(cid:226)(cid:228)º(cid:236)æ(cid:246)ł(cid:252)(cid:4)(cid:6)(cid:7)(cid:24)".8<@TXmv}(cid:132)(cid:139)(cid:140)(cid:147)(cid:148)(cid:152)(cid:158)¥¤•´(cid:201)¸Ø(cid:240)(cid:247)łœ(cid:253) &.4HJMORhn|~(cid:130)(cid:131)(cid:132)(cid:138)(cid:142)(cid:144)(cid:148)´(cid:204)(cid:226)(cid:243)(cid:0)$)+7GY(cid:156)fl·(cid:244)(cid:0)(cid:22)<G‘dn(cid:11)< M P|`(cid:210)(cid:224)(cid:236)(cid:19)(cid:14)z(cid:239)D(cid:252)g(cid:246)(cid:0)(cid:17)4=PSch(cid:148)£†‚ˆ˙(cid:215)(cid:223)(cid:224)(cid:229)$37;Xt(cid:127)(cid:136)¶(cid:215)Æ(cid:18)(cid:21)3L|(cid:151)⁄¿˛(cid:213)(cid:226)(cid:236)ıø(cid:11)(cid:22)(cid:30)QUW‘gp(cid:139)(cid:147)§“†(cid:181)•ˆˇ—(cid:216)(cid:239)ł(cid:252)(cid:7)(cid:17)4BFJMUV _‘pqz(cid:154)“fi(cid:192)˛(cid:209)(cid:217)Æ(cid:237)(cid:240)(cid:244)(cid:4)(cid:8)(cid:15)(cid:31)(8IQUcmw(cid:128)(cid:136)(cid:149)(cid:159)£“«›‡(cid:181)¯(cid:201)(cid:209)(cid:218)(cid:222)(cid:230)(cid:231)Ł(cid:237)ß(cid:5)4;?KORYw(cid:141)(cid:153)¢·˙(cid:204)(cid:214)(cid:223)(cid:226)(cid:237)(cid:244)ı(cid:252)(cid:0)(cid:9)):;<@FNPTcgqr(cid:134)(cid:224)º„5:ł(cid:2)‘fl(cid:6)(cid:18)(cid:223)¤‡u(cid:237)(cid:130)(cid:132)0˝/(cid:158)¥·(cid:23)(cid:31)ı(cid:2)(cid:29)?L[-(cid:214)¥(cid:19)(cid:155)(cid:223)(cid:229)(cid:238)(cid:247)ł(cid:254)(cid:10)(cid:12)(cid:23)#,23:J_w(cid:141)(cid:144)(cid:150)„¸(cid:217)ø(cid:2)(cid:3)(cid:7)(cid:11)(cid:16)(cid:31) -AGN_w(cid:131)‹–•(cid:192)˚(cid:212)ª(cid:242)(cid:255)(cid:17)(cid:31)*AKSekot~(cid:141)(cid:147)¡ƒ›†˜(cid:231)(cid:254)(cid:5) #)39BNZuz(cid:140)(cid:142)(cid:176)” (cid:190)(cid:231)Ł(cid:237)(cid:247)(cid:9)(cid:11)(cid:12)(cid:14)#2<Rat|(cid:152)ƒ(cid:176)»¿¯˙¨(cid:215)Ł(cid:236)(cid:242)œ(cid:11)(cid:25)+/4;(cid:148)'‰¨(cid:217)(cid:223)(cid:229)(cid:239)(cid:242)(cid:253)(cid:3)(cid:15)(cid:16)(cid:21)$012H(cid:130)(cid:135)‹–˝(cid:224)Œº(cid:239)(cid:246)(cid:4)"9Vt{(cid:127)'fi˙¨:(cid:7)’KN¶(cid:12)*Y‚(cid:214)(cid:28) (cid:226) FGH (cid:127)(cid:152)(cid:159)fl(cid:211).(cid:152)(cid:221)Œ„(cid:226)Øº(cid:244)ı(cid:1)(cid:22)(EGNOR]^kqsu}(cid:131)(cid:137)§(cid:181)‰¨˝(cid:228)æ(cid:8)(cid:23)#)*4=>KMRTUy|(cid:134)(cid:138)(cid:141)(cid:146)¢ƒfl»˘(cid:204)(cid:209)(cid:216)Ł(cid:252)(cid:3)(cid:10)(+-2NVb(cid:129)(cid:134)(cid:138)(cid:154)fifl–‡´¯˘(cid:217)Æ(cid:12)(cid:20)/1;<[j(cid:141)(cid:157)(cid:160)¤`˛(cid:217)(cid:222)(cid:236)æ(cid:0)(cid:22) !+=?Ai(cid:155)¶(cid:212)(cid:221)ª(cid:228)ı(cid:0)=Vf}(cid:145)fl†‚˘(cid:211)(cid:11)#3LMU\ln|(cid:127)(cid:159)(cid:217)Æ(cid:229)(cid:230)(cid:255)(cid:5)(cid:26)(cid:28)!W]eo(cid:141)(cid:143)‡(cid:214)(cid:244)i ¶ (cid:210)(cid:22) >H}(cid:145)(cid:155)„ˆŒ(cid:244)(cid:151)æ(cid:254)ı–(cid:129)˚D(cid:240)œ(cid:12);GMXˆ7I[m(cid:132)ƒ$?H](cid:222).(cid:223)(cid:230)æ(cid:19)(cid:21)(cid:25)(cid:31))+09FTWXYZ\ipv(cid:142)(cid:145)(cid:152)(cid:154)(cid:160)⁄‹fi‡¶•(cid:190)´(cid:211)(cid:216)(cid:220)(cid:221)Œº(cid:237)(cid:238)(cid:240)(cid:243)(cid:247)ß(cid:14)\bcm~(cid:132)(cid:133)(cid:144)(cid:145)(cid:147)(cid:148)(cid:158)(cid:159)¥„˜—(cid:229)(cid:237)(cid:247)ø(cid:0)(cid:7)(cid:20)(cid:28) !%’DIQW]^_cghru(cid:131)(cid:136)(cid:142)(cid:148)¢¥»`(cid:211)(cid:214)(cid:223)ł(cid:255)(cid:7)(cid:18)(cid:19)(cid:21)(cid:27)(cid:28)(cid:29)$&ACDPikow{(cid:152)fl¶(cid:192)¸(cid:224)(cid:226)ª(cid:240)1KL\(cid:131)(cid:132)(cid:157)˘ˇ(cid:211)(cid:226)º7LO‘bv|~(cid:130)(cid:216)(cid:17)(cid:25))INSo{(cid:149)¿(cid:211)(cid:228)æ(cid:22)Gi‰(cid:18)0s(cid:135)(cid:147)(cid:157)–ˆ˝ (cid:253) (cid:29) Z ‹(cid:192)(cid:212)(cid:204)(cid:8)(cid:222)(cid:146)/(cid:135);“(cid:219)(cid:7)(cid:128)~(cid:23)*m(cid:138)(cid:244)(cid:18)(cid:25)Yc{(cid:141)(cid:142)(cid:147)(cid:158)‹(cid:209)(cid:215)(cid:217)(cid:219)(cid:231)(cid:246)(cid:10)(cid:16)(cid:30)/8<AS(cid:127)fi‰Ł(cid:237)(cid:246)ß‘v}`˝(cid:209)(cid:211)(cid:216)(cid:228)(cid:231)ø(cid:2)(cid:3)(cid:18)!*56Q[dflr(cid:139)(cid:140)(cid:143)¢¥¤'–·(cid:192)(cid:201)ˇ(cid:214)Æ(cid:252)(cid:255)(cid:4)(cid:12)(cid:27)CDY[f{(cid:137)(cid:139)(cid:142)(cid:153)(cid:176)(cid:181)”`¯¸(cid:211)(cid:213)(cid:214)(cid:217)(cid:219)ıł(cid:6)(cid:12)(cid:19)$)4@R[flpz}(cid:127)(cid:139)§'‹…—(cid:209)(cid:210)(cid:219)ªŒ(cid:246)(cid:247)(cid:0)(cid:8)(cid:23)(cid:31)(4>KLXYbv(cid:133)(cid:137)(cid:150)£'«„»…(cid:204)(cid:212)(cid:13)$-jy¸(cid:238)(cid:7)%*B(cid:157)¢ ` (cid:28)Jy(cid:157)(cid:215)(cid:17)(cid:25)3(cid:153)(cid:154)(cid:155)¥(cid:209)(cid:254)(cid:28)(cid:9)7Xp(cid:142)¢–˚(cid:222)Ł(cid:242)g(cid:15) (cid:228){(cid:220)(cid:223) P ø(cid:13)!&BRTk(cid:146)(cid:154)(cid:157)”(cid:229)º(cid:31)d§(cid:237)(cid:255)(cid:1)(cid:17)(cid:21)(cid:25)(cid:26)Fs(cid:139)‹(cid:242)7Lt(cid:139)(cid:156)(cid:158)¨Æ(cid:236)œß(cid:13)(cid:28)(cid:29)"&’-7Hbm{(cid:133)(cid:134)¡“`˘(cid:218)(cid:242)ı(cid:0)(cid:13)(cid:17)(cid:25)(cid:29)%,9BEFSVkz(cid:155)(cid:156)¡£⁄'…¿(cid:218)(cid:228)(cid:231)Œ(cid:238)(cid:243)(cid:246)(cid:8)(cid:13).018=>HJXjv(cid:133)(cid:137)(cid:143)(cid:152)(cid:224)(cid:229)º(cid:252)(cid:1)(cid:6)(cid:9)(cid:25)-5IO_ftx(cid:129)(cid:131)(cid:136)(cid:145)(cid:146)ƒ‹‡˙(cid:24)(cid:28),(cid:144)(cid:159)¡•">^h(cid:144)(cid:154)⁄fi(cid:204)(cid:224)(cid:243)(cid:18)eƒ7_(cid:135)(cid:140)&N}(cid:220)(cid:230)(cid:255)(cid:132)(cid:152)2Os(cid:135) (cid:243) (cid:127)‘(cid:221)Ø(cid:24)œiłX(cid:242)(cid:0)(cid:9)(cid:14)(cid:25)(cid:31))0L{(cid:142)'«‰(cid:201)˛—(cid:215)(cid:218)(cid:226)ŁØ(cid:243)(cid:29))*/2<FMVXlo(cid:128)(cid:129)«˜˚—(cid:211)(cid:228)(cid:236)(cid:247)(cid:4)(cid:5)(cid:6)(cid:22)(cid:23)(cid:27)(cid:29)*57ILUjmt(cid:129)(cid:137)⁄§(cid:176)`˜ˇ(cid:209)(cid:210)(cid:216)(cid:226)ª(cid:244)(cid:0)(cid:11)(cid:13)(cid:27)’<CEGJMPklw{(cid:130)(cid:143)(cid:148)»(cid:220)(cid:224)(cid:24)(cid:27) %/AKUago t zfl˚ª(cid:244)(cid:253)(cid:9)(cid:15)(cid:22)(cid:28)!&’5@HJOWhlv}(cid:135)(cid:149)¤“›‚˛(cid:226)º(cid:22)&EUi{(cid:128)(cid:157)£„”‰(cid:192)¸(cid:204)ˇ(cid:212)(cid:218)(cid:222)(cid:237)æ(cid:16)!%.7=EHMRV]^ads(cid:128)(cid:138)(cid:143)(cid:153)(cid:154)(cid:159)¢¨˚(cid:214)(cid:246)(cid:254)(cid:1)b}(cid:133)›(cid:213)(cid:243)ß(cid:253)(cid:24)6er(cid:150)(cid:254)&Qt~(cid:218)Q(cid:133)ŒX(cid:19)1fz](cid:254) :(cid:253)(cid:4)5<(cid:223)(cid:31)6¤(cid:212) (cid:15)(cid:13)(cid:252)(cid:2)(cid:15)(cid:27)(cid:28)#’.35=^uz(cid:134)(cid:135)(cid:136)(cid:176)…(cid:192)¸(cid:217)(cid:221)(cid:222)æı(cid:246)(cid:2) #1;KL_y}(cid:130)(cid:145)”`Æ(cid:226)(cid:239)æ(cid:243)(cid:11)3;=QY~(cid:140)(cid:145)(cid:147)¡£·¶´(cid:224)(cid:17)(cid:19)(cid:30)26?BFSUZdo(cid:129)(cid:131)(cid:138)(cid:149)ƒ(cid:201)—(cid:218)ªŒ(cid:239)(cid:240)(cid:242)(cid:255)(cid:4)(cid:5)(cid:6)(cid:20)(cid:30)>x(cid:127)(cid:158)¯(cid:204)(cid:210)(cid:219)ł(cid:21)eor(cid:128)(cid:160)´ˆ(cid:230)(cid:244)(cid:2)(cid:16)#GO‘(cid:135)(cid:144)(cid:153)(cid:156)(cid:159)(cid:181)˙˝(cid:215)Ø(cid:243)œ(cid:26)\cmr(cid:151)¡¿(cid:201)Œ(cid:18)&Ds(cid:135)(cid:17)(cid:27)T(cid:244)=G(cid:176)(cid:231)AKs(cid:8)D_§A\fl!(cid:244)«(cid:201)!7(cid:209)ßg(cid:214)fi(cid:181)„(cid:243)ı(cid:5)(cid:8)(cid:11)(cid:16)(cid:18)(cid:22)129:HJNOS[oq(cid:131)(cid:132)(cid:141)(cid:144)(cid:148)(cid:151)(cid:158)ƒ`(cid:209)(cid:212)(cid:219)(cid:224)(cid:228)Œ(cid:236)(cid:237)(cid:238)(cid:252)(cid:1)(cid:9)(cid:27)%(0BPRWeisv(cid:143)–†¶•„(cid:192)(cid:201)(cid:221)(cid:223)(cid:240)(cid:31)%9GKOPZ^fkp(cid:130)(cid:133)(cid:143)(cid:156)¢“(cid:212)(cid:213)Ø(cid:255)(cid:6)(cid:10)(cid:25)(cid:31)$)8IRnx(cid:134)(cid:135)(cid:140)(cid:151)(cid:154)(cid:155)›†´˜(cid:215)(cid:14)$L(cid:138)(cid:149)(cid:176)(cid:222)(cid:226)(cid:236)œ(cid:1)(cid:5)(cid:18)(cid:24)"/8:<u(cid:143)(cid:152)˙ˇ(cid:239)ß(cid:15)(cid:23)(cid:24)59<?BPYZa(cid:176)(cid:228)(cid:242)(cid:2)’,0Fly(cid:135)⁄‚˜˘(cid:143)(cid:153)`H´(cid:214)(cid:240)(cid:8)”(cid:221)ß(cid:15)-U (cid:145) (cid:240) 1 ˛(cid:253)i¤(cid:239)łC~ª_(cid:131)(cid:136)(cid:1)(cid:20)^(cid:137)(cid:141)‡|fi[jq(cid:142)ÆQ(cid:149)„ˆ(cid:247)(cid:253) Kps§łß(cid:6)(cid:29) $%,68E\b~(cid:147)(cid:149)(cid:156)¡£‹‚¿ˇ(cid:216)(cid:231)ß(cid:253)(cid:0)(cid:17)(cid:28)&-58:nz(cid:131)(cid:133)(cid:138)(cid:140)(cid:146)(cid:157)¡'›fl·¯¸ˇ(cid:213)(cid:218)(cid:229)Ø(cid:242)œ(cid:0)(cid:2)(cid:7)(cid:14)!01DRTaceu(cid:132)(cid:142)(cid:146)(cid:149)(cid:159)(cid:160)–”(cid:201)¸(cid:215)(cid:229)(cid:239)(cid:240)(cid:15)(cid:28)"%3=NTVXYh(cid:146)⁄fl(cid:176)·¿ˇ(cid:11)V(cid:147)ƒ«”¿˛—(cid:239)](cid:151)(cid:157)(cid:190)(cid:201)(cid:220)(cid:240)(cid:11)(cid:29)F(cid:150)«·(cid:190)(cid:239)(cid:244)(cid:13)"*(cid:155):NX(cid:223)(cid:134)(cid:136)(cid:156)˜}(cid:145) L(cid:26)PT(cid:176)`(cid:214)œ(cid:229)zˇ(cid:220)(cid:240)(cid:8) 3t(cid:151)Æ Ecj(cid:142)(cid:156)”æ(cid:246)(cid:25)Me(cid:151)(cid:152)¨(cid:5)(cid:18)$%C(cid:136)`(cid:209)(cid:219)ø(cid:19)(cid:22)y|¡¥'·ˆ˝(cid:218)(cid:244)(cid:3)(cid:17)-4C_dhrs|§(cid:181)»˘(cid:213)ø(cid:254)(cid:3)(cid:5)(cid:10)(cid:12)(cid:21)$34DEQ‘aqx(cid:136)(cid:151)(cid:159)‡(cid:181)…‰˙˛Łł(cid:253)(cid:254)(cid:3)(cid:13)(cid:19)(cid:20)’),BEW\‘hz|(cid:134)(cid:151)¥'‡¿ˆ˛(cid:217)Æ(cid:230)(cid:236)(cid:2)(cid:4)(cid:5)(cid:8)(cid:18)(cid:21)(cid:24)(cid:29)+,-01:acegu(cid:145)(cid:150)¥§¤'fi(cid:181)…‰¯˙(cid:222)(cid:8)(cid:135)…(cid:10)(+q·œ(cid:25)"\qw(cid:160)¤“:@hn›(cid:8)Œ (cid:254) q $ (cid:26)7(cid:129)„(cid:220)W¸ g (cid:237)(cid:255)(cid:22)QRdt(cid:133)(cid:150)†(cid:181)„(cid:215)(cid:218)(cid:9)<I(cid:231)(cid:237)(cid:242)(cid:4)(cid:6)Fo{‡˝(cid:216)(cid:217)(cid:221)(cid:1)Geu(cid:134)(cid:138)(cid:147)¤•…(cid:201)(cid:212)(cid:220)ª(cid:228)Ł(cid:236)(cid:238)æ(cid:247)(cid:255)(cid:26)‘clw}(cid:137)⁄“•´˜˚(cid:214)ª(cid:13)(cid:15)(cid:19)(cid:24)!’+.9=?@OSZtw(cid:135)(cid:137)(cid:149)(cid:150)(cid:152)(cid:153)(cid:154)(cid:155)¢»(cid:190)¿ˆ˘(cid:216)(cid:9)&+4@Vo(cid:141)(cid:153)(cid:154)(cid:157)•(cid:190)(cid:192)¨—(cid:211)(cid:219)(cid:223)º(cid:238)æ(cid:243)ı(cid:247)ø(cid:253)(cid:12)(cid:14)(cid:26)&5AK[]_mz|(cid:133)(cid:136)(cid:157)£‚”˘(cid:210)(cid:221).B(cid:136)˜d¨(cid:4)Csx(cid:130)(cid:140)(cid:230)(cid:4)(cid:10)(cid:24)+(cid:134)´£ • = (cid:128)(cid:139)(cid:230)˚(cid:204)i(cid:240)(cid:14) CDE (cid:28)$/U\(cid:131)(cid:132)(cid:138)(cid:139)(cid:146)(cid:148)(cid:149)'¶(cid:211)(cid:223)(cid:240)(cid:242)ø(cid:6)(cid:13)(cid:15)(cid:22)(cid:27)/BCEGY\k(cid:129)(cid:149)–‰´(cid:210)(cid:229)æß’(07OWZb|}(cid:128)(cid:131)(cid:137)(cid:144)(cid:145)(cid:156)£§¤(cid:176)•(cid:220)(cid:228)(cid:231)5@PS^k(cid:141)fi‚»`(cid:254)(cid:4)?@FIptvy(cid:143)¢‡¶˙(cid:242)(cid:6)(cid:7)(cid:16)(cid:20)(cid:22)(cid:26)AGNfjru(cid:160)´¨(cid:204)(cid:238)(cid:244)øß(cid:28)-dlqx{«(cid:181)‚˙(cid:231)œ(cid:252)#/4@DOQrs(cid:127)–(cid:190)(cid:192)ˆ(cid:214)(cid:217)(cid:252)(cid:9)eP(cid:130)(cid:236)(cid:14)6(cid:155)6|(cid:144) R # †(cid:176) (cid:152)(cid:6)(cid:144)(cid:236)(cid:15)gjtz(cid:131)(cid:159)¥¶…¸(cid:213)^‘dgp~¸(cid:7)(cid:13)(cid:16)rx(cid:136)⁄(cid:181)˜(cid:30)"LNPdfk}⁄¶(cid:214)(cid:215)(cid:222)(cid:224)!(cid:20) (cid:254)(cid:11)(cid:20)(cid:29)’-LSY~(cid:127)(cid:128)(cid:130)(cid:137)(cid:155)(cid:158)»`ˆÆ(cid:228)Ø(cid:238)(cid:243)ı(cid:252)(cid:1)(cid:11)(cid:12)(cid:16)(cid:29)(cid:31)#6;?FJLs(cid:146)(cid:160)¢›ˇ(cid:230)ø(cid:27)+3Jx(cid:141)(cid:159)(cid:160)«(cid:214)(cid:218)Œ(cid:254)(cid:10)(cid:21)(cid:25)%3;HORZ(cid:155)–‡(cid:211)(cid:213)(cid:7)(cid:21)AKQ]aegj(cid:133)(cid:145)–(cid:204)˝(cid:8)(cid:11)Jbkp(cid:127)(cid:134)(cid:156)£¥¤“(cid:176)‚˝(cid:212)(cid:224)Œ(cid:12) "JMrwy}(cid:144)(cid:150)(cid:155)(cid:158)›†»¯˘˝(cid:220)(cid:228)(cid:3)(cid:7)(cid:23)>jq~(cid:128)(cid:144)(cid:153)(cid:160)¡¢¶(cid:213)(cid:16)y(cid:156)(cid:20)2Znx(cid:150)dn(cid:220) (cid:142)) ( 6 (cid:236)(cid:26)-.œß((cid:240)(cid:247)>ƒp¨ß(cid:13)(cid:25)(cid:30)=>Oeghimqwxy(cid:141)(cid:145)(cid:152)(cid:157)(cid:159)¢(cid:176)¿˜¯˚˝—œ(cid:17)289HQ^fn{(cid:134)(cid:135)(cid:147)“fi¿`ˆ¯˚¸(cid:211)(cid:224)(cid:236)œ(cid:3)(cid:9)(cid:17)(cid:23)(cid:25)(cid:30))/48GPU]r(cid:150)(cid:154)(cid:157)¥ƒ¿´˘ˇ(cid:211)(cid:224)(cid:226)ı(cid:252)(cid:5)(cid:7)(cid:9)(cid:15)(cid:29)(cid:31)67?DMWdmn{}(cid:151)¢£‰(cid:215)(cid:217)(cid:224)(cid:229)(cid:237)(cid:20)(cid:30)+UWn(cid:153)fi†¯Æœ(cid:255)(cid:4)(cid:14)(cid:23)(cid:30)6>HT(cid:148)(cid:210)(cid:222)(cid:15)#6:iv(cid:214) ((cid:152)˚˛Ł‘(cid:146)(cid:140) h (cid:212) (cid:213) (cid:146) ¸ (cid:0)(cid:2) 7c(cid:253)(cid:1)(cid:0)(cid:17)(cid:18)(*.1458AHNPXbosv{(cid:129)(cid:134)(cid:135)(cid:151)(cid:154)£¥·•˙(cid:213)(cid:231)(cid:14)$%)@KO_ot(cid:137)(cid:139)(cid:154)¡§(cid:181)”(cid:204)˝(cid:220)Ø(cid:252)(cid:254)(cid:8)(cid:20)(cid:24)"-.26:<BLRX[^acehi(cid:129)(cid:133)(cid:135)(cid:139)(cid:155)“fl·¯(cid:201)˚—(cid:213)º(cid:236)(cid:238)(cid:8)(cid:12)(cid:30)!&’-:AFJQ[w(cid:150)(cid:160)›(cid:190)¿(cid:221)(cid:231)Œ(cid:10)(cid:24)">VYx(cid:139)(cid:150)›(cid:190)¨(cid:210)(cid:220),U\g(cid:144)⁄(cid:214)º(cid:24)(2(cid:138)„(cid:16)\f(cid:142)(cid:147)(cid:159)•(cid:204)(cid:26)8j(cid:246)(cid:30)(cid:210) : JT0 ‚ 4(cid:247) N z(cid:181)˘Ø(cid:20)7¥‹Œº(cid:16)(cid:29)#S]_bcr(cid:129)(cid:143)(cid:149)«·(cid:210)(cid:211)(cid:212)(cid:216)(cid:219)(cid:13)1478Uhz(cid:130)(cid:139)(cid:142)(cid:145)'(cid:252)(cid:2)(cid:21)(cid:22)(cid:28)"%+5>VZ^ch(cid:132)(cid:140)(cid:160)'¨¸(cid:244)ø(cid:20)%&?DW[eu(cid:144)(cid:147)(cid:148)“›–˜˝(cid:211)(cid:218)(cid:221)œ ZM»Ooø’¡(cid:5)(cid:6)(cid:8) )+2CVlp(cid:136)ƒ§›(cid:190)¨(cid:204)ˇ(cid:210)(cid:212)(cid:219)(cid:221)(cid:224)(cid:255)(cid:0)(cid:2)(cid:5)(cid:7)(cid:10)(cid:24)’15RW]cdpuxz(cid:128)(cid:132)(cid:145)(cid:153)(cid:157)⁄„(cid:192)(cid:215)(cid:217)(cid:223)Łº(cid:243)ł(cid:253)(cid:1)(cid:16)(cid:21)(cid:22)?IK‘nsuw~(cid:134)(cid:138)(cid:147)¡⁄†‰˛(cid:223)Æ(cid:239)(cid:242)(cid:0)(cid:2)(cid:4)(cid:11)(cid:14)(cid:20)(cid:27)#)09Y]ahrvxz(cid:127)(cid:128)(cid:129)(cid:130)(cid:135)(cid:137)(cid:139)(cid:144)(cid:153)(cid:157)fl†˘¨ˇ—(cid:209)(cid:1)Z¥]fiı(cid:18)X[b(cid:128)(cid:148)ł(cid:9)(cid:22)*9Hby(cid:212)~, ¢ (cid:209) (cid:9)d‘(cid:31)(cid:209)(cid:215)>`(cid:9)(cid:12)(cid:21)(cid:27):BDGIZfku(cid:153)“fl‡‚‰(cid:201)(cid:216)(cid:226)ª(cid:229)Ł(cid:239)(cid:247)(cid:4)(cid:20)(cid:21)(cid:23)(cid:30) +47=STVbv(cid:141)(cid:155)‹(cid:176)‚»(cid:209)(cid:218)(cid:240)(cid:244)ı(cid:12)(cid:14)(cid:29) &,19>ETV_kltvy(cid:140)(cid:148)(cid:158)'›‚(cid:190)˜˙¸(cid:215)(cid:229)Ł(cid:240)(cid:243)(cid:246)(12<CNbfgijq~(cid:132)(cid:133)(cid:140)(cid:143)(cid:145)(cid:158)“‹(cid:181)”´¯˚¸(cid:222)Æ(cid:230)<Pf(cid:140)(cid:160)·"h|Cn¤…(cid:218) ^ (cid:181) 3(cid:128)(cid:18)[(cid:243)(cid:5)(cid:25)(cid:246)łø(cid:255)(cid:1)(cid:12)(cid:14)(cid:24)=?Q^deimnsw{(cid:135)(cid:139)(cid:156)(cid:181)(cid:215)(cid:220)(cid:223)(cid:224)Æ(cid:230)(cid:231)Ł(cid:2)(cid:3)(cid:5)(cid:8)(cid:22)(cid:23)(cid:25),:RZc(cid:135)(cid:136)(cid:137)(cid:148)(cid:159)(cid:160)§`¯(cid:243)ł(cid:0)(cid:11)(cid:12)(cid:30),./23:@[nv|(cid:128)(cid:142)(cid:148)(cid:156)(cid:157)(cid:158)(cid:159)¢£§•‰¿(cid:204)(cid:236)(cid:237)(cid:239)(cid:242)(cid:10)(cid:21)(cid:24)#57ABJKRhopy{|~(cid:133)(cid:140)(cid:141)(cid:146)(cid:154)(cid:155)(cid:157)£fl„…˚(cid:204)(cid:216)(cid:217) \r(cid:131)(cid:254)$s(cid:181)˛(cid:209)(cid:243)(cid:255)>(cid:157)(cid:243)V(cid:136)'•ˆ(cid:3)(cid:7)(cid:23)"&3?KW]‘az(cid:140)(cid:147)(cid:160)–¸(cid:217)(cid:220)(cid:222)Œł(cid:254)(cid:18)(cid:28)(0:NU‘hlr}(cid:131)(cid:138)(cid:140)(cid:143)¥'†·•˙(cid:216)(cid:222)(cid:228)(cid:246)(cid:247)(cid:2)(cid:7)(cid:10)(cid:15)(cid:19)(cid:26)(cid:28)(cid:31)5;=@AMNYgq(cid:143)(cid:146)¢‹–”(cid:204)ª(cid:230)Ø(cid:16)(cid:17)",./4IUV\‘c(cid:142)(cid:154)(cid:156)(cid:159)⁄¶(cid:219)(cid:246)(cid:130) Ws M (cid:11)(cid:13)(cid:21)#’<>ep{(cid:142)(cid:144)(cid:150)(cid:176)”(cid:216)%0WZi{(cid:148)(cid:151)(cid:153)‚(cid:213)(cid:237)6;GPZi(cid:150)(cid:160)(cid:181)»¿(cid:211)(cid:219)(cid:31)k(cid:237)(cid:243)(cid:4)(cid:31)#%09;F¡¤…(cid:192)´˘˛(cid:19)!"&3>APa|(cid:127)(cid:136)£fl‡…(cid:212)(cid:213)Œ(cid:238)(cid:255)(cid:0)!*Sz(cid:127)(cid:151)(cid:152)(cid:210)(cid:237)(cid:3)(cid:18)(cid:28)*=LT(cid:136)«(cid:192)˙(cid:204)Ø^N‹ \ ,-8MT]m(cid:137)¢ƒ‹(cid:181)(cid:190)˙(cid:223)(cid:230)(cid:231)(cid:242)(cid:8)(cid:17)(cid:21)!(<Ikr(cid:138)(cid:143)(cid:154)¡“”ˆ¯—Œø(cid:18)(cid:28)*14ABIXpv(cid:147)(cid:204)(cid:210)(cid:220)(cid:229)Œ(cid:4)(cid:12)!DSqz~(cid:141)(cid:144)¢⁄¥”(cid:214)(cid:224)œ(cid:252)(cid:2)(cid:19)(cid:24),@MT[}(cid:143)(cid:230)(cid:244)(cid:253)(cid:3)*Z[wy~(cid:144)(cid:148)ƒ«(cid:190)(cid:201)—dfjm(cid:130)(cid:142)(cid:153)¶»¨(cid:222)æ(cid:244)(cid:255)(cid:13)(cid:24)lo(cid:131)(cid:146)(cid:149)ƒ˜(cid:230)(cid:132) S (cid:253)(cid:17)1(cid:127)(cid:226)œ(2=GJ(cid:204)^s‹fi·(cid:247)(cid:15)X»(cid:224)(cid:239)ı(cid:13)(cid:19)(cid:25)(cid:30)(cid:31)$’358<>ERYflp(cid:148)(cid:150)(cid:158)¢fi‡‰¿(cid:192)´˙(cid:222)(cid:226)(cid:236)(cid:15)(cid:17)*2>NXY\fk(cid:128)(cid:133)(cid:143)(cid:153)¢¥ƒˆ˚˝(cid:210)ª(cid:228)(cid:242)(cid:244)(cid:246)(cid:247)(cid:254)(cid:255)(cid:4)(cid:9)()*1Y\]loptw(cid:129)(cid:146)¡(cid:176)‡‚…`—(cid:210)(cid:216)(cid:217)(cid:224)(cid:243)ł(cid:3)(cid:4)(cid:5)4ISTUVXbgqrs(cid:132)(cid:142)¡¢(cid:176)‚(cid:192)`ˆ˘¸˛ˇ(cid:213)˛(cid:254)(cid:26)(cid:27)¿ (cid:30)$/45;?KO_ox|~(cid:132)(cid:133)(cid:145)(cid:147)(cid:152)£⁄–‰¯(cid:219)(cid:224)Ł(cid:236)(cid:255)(cid:3)(cid:11)(cid:23)(cid:26)1235L]o(cid:130)(cid:133)(cid:155)(cid:160)'„´˜(cid:218)(cid:219)(cid:226)(cid:239)(cid:244)ı(cid:254)(cid:22)(cid:30))9MRUWm|(cid:128)(cid:137)(cid:140)(cid:145)¢fl–‡¶˘(cid:201)ˇ(cid:213)(cid:217)(cid:218)(cid:231)(cid:253)(cid:3)(cid:14)(cid:19)(cid:23)(cid:28)&*.25GKPT[r(cid:129)(cid:134)(cid:152)(cid:158)(cid:159)fifl†‚»‰˜(cid:201)ˇ(cid:209)(cid:215)Œ(cid:236)ı(cid:10)(cid:14)(cid:16)6J^⁄(cid:214)º,D(cid:130)(cid:150)(cid:156)(cid:159)˜˘˛(cid:219)(cid:226)ª(cid:239)(cid:11)#H(cid:132)(cid:23)E_(cid:148)(cid:210)(cid:223)ºn(cid:6)(cid:8)(cid:17)(cid:18)(cid:24)(cid:25)(cid:27)(cid:31)%&)*JPXYfsy}(cid:130)(cid:135)(cid:138)(cid:139)(cid:156)(cid:159)(cid:160)¥¤'“‡·¶(cid:192)´ˆ(cid:201)˚(cid:212)(cid:220)(cid:222)ª(cid:229)º(cid:237)(cid:16)(cid:29)&,-;FGP_mtz}(cid:127)(cid:129)(cid:147)(cid:156)›†˙ˇ(cid:210)(cid:217)(cid:223)(cid:224)(cid:229)(cid:230)ºæł(cid:0)(cid:10)(cid:21)(cid:25)(cid:27)#’,/0=H\]jru(cid:132)(cid:146)(cid:155)(cid:158)(cid:159)¡•‚(cid:190)˙—(cid:212)(cid:223)ª(cid:237)æł(cid:252)(cid:254)(cid:5)(cid:21)(cid:26)$79LMOU\cpsx}(cid:131)(cid:132)(cid:133)(cid:157)£„¯(cid:204)(cid:212)(cid:216)(cid:217)(cid:221)(cid:222)(cid:223)(cid:231)(cid:240)(cid:242)<_r|(cid:144)fi(cid:8)(cid:158)¶p…(cid:192)(cid:26)+8B(cid:152)˛(cid:214)(cid:216) (cid:209) r @AB p(cid:7)(cid:240)(cid:22)*>@‘t£fl´˙(cid:244)(cid:12)(cid:16)(cid:21)fh{(cid:130)¡(cid:192)ø(cid:4)<S]b¡(cid:181)(cid:190)˚ˇ(cid:210)Ø(cid:242)(cid:244)(cid:246)(cid:2)(cid:12)&<lx}(cid:131)(cid:132)¡fl·„(cid:214)(cid:230)æ(cid:244)œ(cid:8)(cid:9)(cid:10)"67@FGIU‘h~(cid:128)(cid:136)(cid:138)(cid:146)¡ƒ›(cid:190)˜(cid:201)(cid:204)˛—(cid:209)(cid:218)(cid:221)ø(cid:252)(cid:255)(cid:7)(cid:9)(cid:18)+./09?IJL]jq(cid:138)(cid:147)(cid:156)(cid:157)£“‹›(cid:192)¨˛(cid:209)(cid:212)(cid:222)(cid:226)(cid:24)(cid:29)$’4;BLMdefj~(cid:130)(cid:134)(cid:137)(cid:139)(cid:143)¤«›”(cid:190)´˘˚˛(cid:209)(cid:211)(cid:218)(cid:238)(cid:6)(cid:7)(cid:27)(cid:31)!89=@CFGM\]^‘xz(cid:128)(cid:131)(cid:134)(cid:136)(cid:160)ƒ»¨— (cid:14)(cid:16)(cid:19)(cid:26)".23BCDEGILgnz(cid:134)(cid:136)(cid:141)(cid:143)(cid:146)‚„`˛ˇ(cid:210)Œ(cid:240)(cid:243)(cid:0)(cid:4)(cid:10)(cid:20)"#’).8=ABKUX^bdfqwy(cid:135)(cid:140)(cid:141)(cid:146)(cid:149)(cid:150)(cid:159)¤(cid:176)‡·(cid:190)(cid:192)¸(cid:204)(cid:216)(cid:240)(cid:4)(cid:13)(cid:20)(cid:23)!:FNSY[‘qsy(cid:130)(cid:133)(cid:136)(cid:141)(cid:143)⁄§‹(cid:176)†´˜¯¸(cid:222)Øº(cid:246)œß(cid:0)(cid:7)(cid:8)(cid:11)(cid:25)+,0:=ABR_bltuy(cid:127)(cid:135)(cid:137)(cid:142)(cid:147)(cid:149)(cid:155)¤–(cid:181)¿˘˝—(cid:246)«(cid:133)¤(cid:221)D>t(cid:8)(cid:10)(cid:20)(cid:22)+069UWabkqu(cid:127)(cid:140)(cid:157)¡§¸(cid:211)(cid:218)æ(cid:246)(cid:247)œ(cid:253)(cid:5)(cid:7)(cid:14)(cid:15)(cid:22)(cid:27)(cid:28)(cid:30)*+6:@SYgjl~(cid:136)(cid:137)(cid:144)(cid:145)(cid:158)¢⁄¥§fifl…‰`(cid:201)(cid:215)Ł(cid:238)œ(cid:253)(cid:3)(cid:9)(cid:12)(cid:14)(cid:15)(cid:19)$%&(-35<?DEJKTVafgnz{(cid:135)(cid:138)(cid:142)(cid:151)£¥'·„‰(cid:192)¨˚˝˛(cid:214)(cid:216)(cid:228)(cid:238)(cid:244)(cid:247)(cid:2)(cid:6)(cid:9)(cid:16)(cid:18)(cid:24)(cid:27)(cid:29)%68<CEFH]aiv|(cid:128)(cid:130)(cid:148)(cid:150)«‹…(cid:192)˚˛(cid:211)ªŁØº(cid:239)(cid:247)‹(cid:212)(cid:176)(cid:226)(cid:15)(cid:29) (QVhijw(cid:148)(cid:149)fi»˜˘¨(cid:209)(cid:213)(cid:215)(cid:221)(cid:226)Ø(cid:239)ø(cid:252)(cid:9)(cid:13)(cid:19)7?EJORT[ah|(cid:131)(cid:132)(cid:134)(cid:139)(cid:157)£ƒ«•˘˝(cid:211)(cid:220)(cid:221)Æ(cid:228)(cid:246)(cid:252)(cid:2)(cid:7)(cid:8)(cid:11)(cid:24)(cid:26) LQ_be(cid:152)(cid:153)¤“›…Łı(cid:255)(cid:30) "()/1?@IJWXY‘ehno(cid:139)(cid:143)(cid:145)(cid:156)ƒ§“(cid:176)‡˙(cid:213)(cid:226)(cid:228)øXm$ › }~(cid:133)(cid:26)c(cid:151)(cid:154)(cid:218)fl¤ł%&.HPUZ^(cid:133)(cid:137)(cid:145)'˛(cid:212)(cid:213)(cid:219)(cid:228)(cid:11).<BCEu§–•(cid:212)(cid:213)(cid:238)(cid:11)KTXZ(cid:133)(cid:134)(cid:154)(cid:155)⁄›`(cid:201)(cid:204)(cid:217)ªŒł(cid:254)(cid:9)(cid:17),:@ALTsy(cid:127)(cid:128)(cid:151)§fi(cid:176)†‚˜˘(cid:217)ª(cid:237)(cid:240)(cid:242)(cid:20)(cid:21)(cid:23)&01HJKNovx|(cid:140)(cid:145)(cid:151)(cid:153)(cid:154)(cid:155)£¤'¨˝(cid:229)Ø(cid:254)(cid:10)(cid:12)-@HVW_bm|}(cid:127)(cid:134)(cid:146)(cid:149)(cid:150)(cid:152)˙(cid:204)Æ(cid:230)Ł(cid:253)(cid:6)(cid:8)(cid:14)(cid:18)(cid:19)(cid:23)!&06=?CDXbgqy(cid:127)(cid:138)ƒ“–·(cid:192)˙(cid:221)(cid:222)(cid:223)(cid:246)(cid:247)(cid:0)(cid:2)(cid:11)(cid:25)(cid:26)(cid:28)$2HZn(cid:135)(cid:143)(cid:152)(cid:156)¥·(cid:181)´(cid:201)(cid:217) (cid:12)(cid:23):=FHRS[‘(cid:128)(cid:129)(cid:151)(cid:153)(cid:154)fl¿(cid:204)—(cid:214)Æıß(cid:1)(cid:18)(cid:25)(cid:31)9>HNQcenp(cid:142)¿(cid:222)(cid:247)ß(cid:16)2^cktwx}~(cid:127)(cid:129)(cid:139)(cid:144)(cid:148)(cid:156)ƒˆ(cid:221)(cid:226)(cid:236)(cid:242)(cid:13)(cid:15)(cid:17)(cid:22)34;fgjw{(cid:154)¶(cid:190)´¸(cid:238)\(cid:28)1AN^lv(cid:158)«›…˝(cid:217)(cid:228)ł(cid:12)(cid:24) /Vuvx(cid:152)‹–(cid:212)(cid:214)(cid:231)Ø(cid:236)(cid:242)8Cdh(cid:131)(cid:134)(cid:149)«fi”Æ(cid:230)(cid:239)(cid:240)(cid:1)(cid:10)(cid:20)-NQZm(cid:138)(cid:140)(cid:146)(cid:151)(cid:153)›¨(cid:210)(cid:218)(cid:219)Æ(cid:230)(cid:244)ł!@(cid:155)†•(cid:238)(cid:244)D\˚ª(cid:1)(cid:17)(cid:29)".7@l#^d(cid:160)·(cid:220)(cid:229)æ (cid:149)˜(cid:14):(cid:142)`(cid:16)⁄…(cid:201)Æª&.˙(cid:220)(cid:252)(cid:254)(cid:2)(cid:29)/?Yadpr(cid:136)(cid:142)(cid:157)˜(cid:204)(cid:215)(cid:217)(cid:229)Ł(cid:238)(cid:243)ø(cid:252)(cid:22)(cid:31)9>DFNPgtvx(cid:127)(cid:133)(cid:148)(cid:154)‹fi(cid:201)(cid:214)(cid:226)(cid:243)(cid:246)(cid:247)ł(cid:0)(cid:13)(cid:26)&+>IWnoy(cid:130)(cid:137)(cid:138)(cid:148)(cid:158)¢£¤(cid:218)(cid:223)(cid:224)(cid:240)(cid:252)(cid:255)(cid:19)(cid:24)"#)6NQUV‘cmruvz(cid:140)(cid:145)ƒ¤“(cid:190)¯˛Æ(cid:238)(cid:18)24O[\q(cid:141)“‹ˆ˘ºłß(cid:16)6;MSTa(cid:132)(cid:140)(cid:154)(cid:158)¤˘(cid:224)(cid:20)9W‘am(cid:133)(cid:141)(cid:144)(cid:147)‹†¶»¯(cid:201)(cid:219)æ>_ail(cid:130)§‹X(cid:144):DT'´(cid:216)(cid:219)(cid:30) 4Gˆ t(cid:2)(cid:6)C(cid:128)¨(cid:5)(cid:6)+(cid:154)(cid:224)4¶` %jk˘ßAs(cid:144)(cid:217)$E^x(cid:127)‰(cid:3)<r¿(cid:192)(cid:1)(cid:5)(cid:6)(cid:15)(cid:16)(cid:20)(cid:30)(IMcfk{~(cid:132)(cid:134)(cid:144)(cid:155)fi(cid:176)‚ˆ(cid:223)Œ(cid:237)(cid:242)(cid:253)(cid:2)(cid:8)&),/056@STVabenoqy|(cid:149)(cid:153)(cid:158)«(cid:176)…˜¨˚—(cid:221)(cid:222)(cid:229)(cid:1)(cid:7)(cid:8)(cid:15)(cid:24)(cid:25)=FGJ\pqz{(cid:135)ƒ§fl¶ˆ(cid:211)(cid:215)(cid:216)(cid:228)(cid:236)(cid:237)(cid:0)(cid:4)(cid:7)(cid:10)(cid:14)*1PYZ[^abei~(cid:139)(cid:146)(cid:147)”˙ˇ(cid:215)(cid:228)(cid:229)(cid:11)ABVXy(cid:142)(cid:152)⁄fl˚Œ(cid:6)(cid:14)KOPln(cid:155)⁄—(cid:1)(cid:10)(cid:17) 8<Nk(cid:131)(cid:149)(cid:23)<Qj(cid:150)(cid:153)(cid:158)fi•”(cid:16)pB~(cid:8)Eƒ”`(cid:26)(cid:252)6PQd“«ß(cid:134)(cid:190)0 =>? U(Ł|(cid:143)(cid:153)(cid:156)¯˘Ø’Qcz(cid:150)(cid:151)(cid:156)˙¸(cid:10)|(cid:238)æ(cid:1)(cid:11)7n(cid:130)…(cid:226)Z(cid:130)(cid:132)iÆ(cid:145)«$6Xbfgt(cid:192)´(cid:212)(cid:226)ł(cid:252)(cid:13)(cid:15)%-]fx(cid:133)(cid:136)(cid:145)¤˛(cid:210)(cid:213)(cid:228)’,A(cid:152)(cid:192)(cid:226)(cid:238)(cid:8)(cid:19)(cid:25)]cj(cid:156)›fl(cid:7)(cid:10)(cid:12)(cid:25)$-05;FRSbins(cid:154)(cid:160)⁄¥‹›·¶•„»—(cid:220)(cid:236)(cid:1)(cid:6)(cid:10)(cid:14)(cid:23)!:MWj(cid:131)⁄ƒ¤›¶‚(cid:190)`ˇª(cid:228)(cid:237)æ(cid:244)ß(cid:253)(cid:12)(cid:17)(cid:31)!().359ACDU_r(cid:128)(cid:132)(cid:152)(cid:156)–¿˘˝(cid:212)(cid:213)(cid:220)(cid:221)Æ(cid:231)(cid:18)(cid:20)>EFHKt|(cid:150)(cid:152)(cid:155)(cid:157)(cid:160)¶˚(cid:204)—(cid:209)(cid:210)(cid:216)(cid:220)(cid:222)(cid:22) ;L}(cid:144)(cid:160)†(cid:1)(cid:19)(cid:24){(cid:144)˜ˇıø(cid:3)fiœ(cid:1):(cid:127)(cid:159)(cid:210)(cid:22)k#(cid:142)(cid:29)(8[dwz(cid:138)(cid:143)»˚(cid:217)(cid:223)Œ(cid:238)(cid:254)(cid:6)(cid:7)(cid:12)KZ^b(cid:127)(cid:155)ƒfl(cid:221)(cid:254)(cid:6)(cid:8)9<Zw§´ˇŒø(cid:1)(cid:13)(cid:23) $6AI|(cid:128)(cid:130)(cid:139)(cid:146)(cid:155)¶(cid:190)(cid:210)(cid:213)(cid:221)(cid:224)(cid:226)(cid:238)œß(cid:3)(cid:26)#’2<_mqux(cid:128)(cid:129)(cid:138)(cid:139)(cid:158)(cid:159)¤˚(cid:216)(cid:218)(cid:222)ª(cid:240)(cid:254)(cid:0)(cid:9)(cid:17)(cid:29) $48?OXm~(cid:134)(cid:146)(cid:160)“†·‰¯(cid:210)(cid:220)(cid:224)(cid:231)ŁŒ(cid:240)(cid:242)(cid:2)(cid:6)(cid:14)(cid:23)(cid:27)#$%*8Bx(cid:127)(cid:131)(cid:143)(cid:147)(cid:150)(cid:157)(cid:192)(cid:214)(cid:226)º(cid:253)(cid:16)(cid:21)$-0;BCJOW\w(cid:136)(cid:137)(cid:138)(cid:142)(cid:148)(cid:156)(cid:158)¢–(cid:181)¿(cid:192)¨(cid:212)9D)(cid:181)´(cid:155)¥(cid:22)m¯(cid:209) %&’( )*+, -./0 1234 5678 •T(cid:216)ßQl~(cid:159)(cid:190)(cid:216))0K(cid:133)(cid:229)Ø(cid:18)J}(cid:224)(cid:239)*dp,tuv8R(cid:141)'(cid:129)(cid:211)u:´(cid:6)(cid:12)(cid:20)(cid:21)(cid:30)(cid:31)%13>JSYZaq(cid:134)(cid:158)'«·‰(cid:224)(cid:242)(cid:1) )*.27FGWhnu(cid:134)(cid:158)“(cid:211)(cid:222)(cid:231)æ(cid:244)(cid:10)(cid:25)&8FVv(cid:144)(cid:150)(cid:154)'‚(cid:204)(cid:209)(cid:221)(cid:239)(cid:18)NT^dy(cid:160)¥•„(cid:201)—(cid:219)(cid:223)(cid:19)(cid:24)"4679BN]g(cid:140)¢“¨(cid:214)ºı(cid:247)ł(cid:7)(cid:24)(cid:28)";I‘i(cid:209)(cid:230)œ(cid:5)(cid:22)(cid:28)"/2:?@LMRa(cid:140)¸—ıœ(cid:22).9=Dkp(cid:135)(cid:154)⁄´(cid:201)˝(cid:247)(cid:253)(cid:27)(cid:28)(cid:134)(cid:147)¡(cid:221)Ufl˝(cid:9)cv(cid:149)(cid:219)m¿˘(cid:214)œU¿(cid:4)(cid:17)(cid:224)(cid:9)(cid:16)(cid:18)(cid:27)(cid:28)’=Olnuvy(cid:132)(cid:133)(cid:146)(cid:152)(cid:154)(cid:156)⁄“(cid:176)(cid:190)˛(cid:220)(cid:228)(cid:239)(cid:244)(cid:11)(cid:24)/>JPQ[derty{|(cid:160)£›–·„(cid:201)˝(cid:214)(cid:226)(cid:237)(cid:243)ł(cid:255)(cid:15)(cid:24)#%*1ORTYy(cid:129)(cid:141)‹–(cid:181)¯(cid:217)(cid:218)(cid:220)(cid:222)(cid:237)(cid:240)æ(cid:4)(cid:12)7?Z\fg(cid:134)(cid:149)“‚¨¸(cid:211)(cid:236)ø(cid:4)(cid:9)(cid:23)(cid:28) ,AKLVhjl(cid:151)¸Æ(cid:230)(cid:4)(cid:13)(cid:19)(cid:20)%1r(cid:147)£”˛(cid:236)(cid:239)ı(cid:3)(cid:16)H‘w(cid:144)(cid:145)(cid:153)(cid:160)(cid:176)†¯¨Ł’/34MShjo¥«‡‰(cid:219)(cid:221)(cid:7)/M¯ (cid:26) G„ˆºı;OYw(cid:129)'‡ (cid:254)(cid:255) ‚Ø*(cid:23)!3bnt(cid:127)Œ^p(cid:130)(cid:148)«˝Kfo(cid:132)(cid:5)U(cid:6)(cid:13)(cid:24):<@FPRW‘m{~(cid:127)(cid:128)(cid:129)(cid:131)(cid:144)(cid:151)(cid:157)¤(cid:181)¿`˙¸(cid:211)(cid:213)(cid:218)(cid:221)(cid:222)(cid:229)œ(cid:255)(cid:3)(cid:4)(cid:17)(cid:18)(cid:20)(cid:21)(cid:23)(cid:26)(cid:30)"5(cid:131)(cid:137)(cid:138)(cid:148)¥«‹•‚”»¯˘(cid:204)(cid:224)º(cid:247)(cid:5)(cid:12)(cid:20)(cid:30) (;CGHLNot|(cid:130)(cid:136)(cid:137)(cid:138)(cid:142)(cid:146)(cid:147)(cid:157)(cid:160)fi‡„¿˝—(cid:230)(cid:236)ı(cid:254)(cid:0)(cid:10)#2=>@FGHOQo{(cid:148)(cid:150)(cid:154)ƒˆ(cid:218)Æº(cid:246)(cid:11)(cid:13)(cid:14)(cid:27)\vw(cid:135)–†˝(cid:246)(cid:255)(cid:3)(cid:18)l(cid:129)(cid:132)(cid:157)(cid:159)‡„»¿(cid:21)NVm(cid:136)(cid:141)(cid:146)(cid:151)‡˜(cid:219)(cid:222)(cid:8)!2?d(cid:149)•(cid:17)k(cid:137)ˇª(cid:247)(cid:0)3=r(cid:151)ØA_s(cid:139)˙.ln¢(cid:27)(cid:21)>V(cid:148)–(cid:27)9@(cid:138)¢·(cid:181)”¯ł(cid:254)(cid:1)(cid:2)(cid:14)(cid:29)17EV_chzƒfi(cid:213)(cid:228)(cid:15)(cid:20)(cid:29)"b(cid:135)(cid:157)⁄(cid:209)Ł(cid:244)łœ(cid:255)(cid:2)(cid:11)(cid:14))*.9HQ\]x(cid:130)(cid:139)(cid:141)(cid:147)(cid:153)§†‡¶(cid:201)(cid:204)ˇ—(cid:216)(cid:219)(cid:231)(cid:240)(cid:246)(cid:8)#+3Bjk(cid:128)(cid:130)(cid:141)(cid:176)†(cid:181)(cid:192)(cid:215)(cid:220)ÆŁ(cid:236)(cid:242)œ(cid:252)(cid:253)(cid:1)(cid:28)(cid:31)3:KP[k}(cid:134)(cid:155)¥¤¶(cid:215)(cid:231)ß(cid:252)(cid:253)(cid:6)(cid:14)(cid:21)!",3:BJSivw(cid:131)(cid:132)'(cid:176)·`˛(cid:212)(cid:214)(cid:228)(cid:230)(cid:231)(cid:247)(cid:255)8OX(cid:152)ß(cid:30)7U_w(cid:223)Y(cid:142)´(cid:230)%_(cid:129)(cid:231)ŁØ(cid:243)%Wu(cid:131)¿(cid:231)(cid:5)#7 G Ki}(cid:135)(cid:145) (cid:252) (cid:29)Q(cid:128)(cid:211) (cid:253)&¢(cid:2)-(cid:145)(cid:151)“(cid:210)(cid:212)_(cid:141)¡§(cid:218)(cid:254)g(cid:139)<(cid:25)I(cid:148)ŁS´’1D(cid:155)(cid:9)(cid:239)(cid:217)Q 4HMiy{(cid:146)ƒ„`˜Æ(cid:12)(cid:18)F˛(cid:20)&’8@Am(cid:154)†(cid:211)^s(cid:155)†ˆ¯(cid:239)(cid:8)(cid:19)!"4CDMNT^o(cid:137)¢‹›¨(cid:209)(cid:237)(cid:0)(cid:25)(cid:28)(48@DL‘ilmz}(cid:135)(cid:146)¡ˆ¨˚¸—ª(cid:230)(cid:0)(cid:4)(cid:11)(cid:14)(cid:17)(cid:21)(cid:26)(cid:29)4UWX_hisu(cid:131)(cid:149)¡(cid:176)·”ˆ(cid:11)(cid:16)(cid:22)+4X‘tz(cid:138)(cid:145)(cid:159)‹fi‡…‰(cid:209)(cid:215)(cid:222)(cid:242)CGW(cid:192)ˇ(cid:209)(cid:231)(cid:25)Rs¥˝(cid:215)Æº(cid:29)0O'f(cid:133)›(cid:213)(cid:218)(cid:127)§[oy(cid:25)-(cid:215)(cid:255)1E† /£ O (cid:30)\Ł(cid:158)(cid:226)Cƒ(cid:28);(cid:181)(cid:0) \ (cid:19)(cid:144)(cid:31)(cid:127)(cid:25)(05@FPWs¢(cid:181)—(cid:210)(cid:228)(cid:240)ı(cid:247)(cid:254)(cid:0)(cid:9)(cid:15)(cid:16)(cid:26)DPQVYcmt}(cid:127)(cid:147)(cid:150)§¤(cid:210)ºæ(cid:247)œ(cid:11)(cid:19)+,-=>BDQ^ps|(cid:145)(cid:148)(cid:155)¤(cid:176)¸˛(cid:215)º(cid:246)łø(cid:255)(cid:9)(cid:10)(cid:27)(24BNcjlnqtw(cid:146)(cid:147)¢'¶»(cid:3)(cid:7)?BGLVhr|(cid:136)(cid:142)(cid:150)(cid:155)¡(cid:214)æ(cid:10)(cid:27)$06=HMN\goqv~(cid:143)(cid:147)(cid:157)⁄fi…ˇ(cid:209)(cid:212)(cid:223)ı(cid:9)(cid:18)=Mp(cid:128)(cid:148)«¨˛(cid:228)(cid:229)Łº(cid:246)(cid:247)œ(cid:255)(cid:5)(cid:9)(cid:24)LPYbhpsx}(cid:129)(cid:136)(cid:137)(cid:140)(cid:158)«”˜¯˚˝(cid:243)ı!)+(cid:141)«‡(cid:221)(cid:5)#+-Hk (cid:138) ¢fl(cid:211);c(cid:149)‰˙((cid:159)(cid:211)C–(cid:141)«ß(cid:15)‰(cid:143)E64#)6BCJNUZ\d(cid:133)(cid:156)¡›fifl(cid:215)ª(cid:231)(cid:242)(cid:1)(cid:4)(cid:5)(cid:24)(cid:28)(cid:29))GJXbrs(cid:134)(cid:160)⁄'‚ÆŁ(cid:8)(cid:9)(cid:22)(cid:24)(cid:26)2Zbdx(cid:128)¥‡‚”¨˚(cid:214)(cid:219)(cid:221)Ø(cid:7)8:EHY]fimz|(cid:129)(cid:139)(cid:150)¤“–…˝(cid:240)(cid:247)(cid:0)(cid:10)(cid:17)(cid:22)(cid:23)(cid:25)&+,-;Ee(cid:159)ƒ¯(cid:236)(cid:243)ø(cid:2)(cid:31)<(cid:140)(cid:150)(cid:153)§˙ØŒ(cid:13)(cid:27))7Jrz(cid:139)†»˜˙˚(cid:224)(cid:242)ł(cid:2)(cid:20)(cid:30)%(cid:135)(cid:152)(cid:157)´(cid:204)Œ(cid:244)(cid:21)(cid:31)=Qo¡(cid:181)AK(cid:145)1(cid:129)(cid:139)ø5(cid:143)(cid:153)`a(cid:157)»(cid:11)(cid:201)æ(cid:142)H^ł"(cid:142)(cid:253)(cid:213)(cid:220)(cid:224)(cid:26)(cid:28),/279=XY‘aoquvz(cid:130)(cid:150)(cid:152)“«·•»(cid:190)¯˝Łłß(cid:2)(cid:7)(cid:11)(cid:17)(cid:19)(cid:20)(cid:21)#’0BLOWiwy~(cid:140)(cid:144)(cid:154)(cid:157)¶(cid:216)(cid:217)(cid:221)(cid:222)(cid:224)(cid:231)(cid:240)(cid:4)(cid:6)(cid:23)FL‘nrvw(cid:129)(cid:133)(cid:141)(cid:146)(cid:151)'‹¶ˆ(cid:201)(cid:209)ß(cid:252)(cid:16)&-1@FKP_py(cid:149)(cid:159)›fi‡(cid:190)`´(cid:210)(cid:212)(cid:217)Øº(cid:254)5Ks–…(cid:215)(cid:5)(cid:9)(cid:19)!’,9?IV_ac(cid:156)¶¿(cid:238)(cid:246)(cid:22)"6>?\‘gjm{(cid:132)(cid:133)(cid:140)(cid:219)(cid:244)(cid:15)(cid:29)-RW[q(cid:151)⁄†ˇª(cid:239)æ¿(cid:201)æ}(cid:255)(cid:19)-E ‚ (cid:3)(cid:23)+I]{£(cid:237) # e J S (cid:212) (cid:145)(cid:152)(cid:181)(cid:8)x…(cid:224)Œ(cid:30)$Gr(cid:151)(cid:154)˛(cid:31)"$-DGKLS]_l(cid:131)(cid:137)(cid:144)¥”…ˆ¨˚ˇ(cid:211)(cid:223)(cid:230)(cid:246)(cid:255)(cid:14)(cid:22)(cid:31)"$(8CMT\_aj(cid:149)¡¥“‹–‡„˜¨—(cid:212)(cid:214)(cid:219)(cid:236)(cid:242)(cid:246)(cid:252)(cid:0)(cid:10)(cid:12)(cid:16)(cid:25)!().5HWXky{(cid:134)(cid:136)(cid:138)(cid:140)(cid:156)“«fl(cid:181)„…˘˙(cid:216)Æ(cid:240)(cid:242)(cid:254)(cid:12)(cid:22)(cid:23)’6;CILZdu{}(cid:127)(cid:128)(cid:133)(cid:143)(cid:176)·„¸(cid:214)(cid:215)(cid:218)(cid:219)(cid:230)(cid:246)2}£”˝(cid:210)Æ(cid:230)ı(cid:247)(cid:22)(cid:132)(cid:190)˜(cid:229)(cid:240)(cid:3)(cid:23)2Dq`(cid:214)(cid:223)Ø(cid:26)(cid:31)8MU˘(cid:217)ey(cid:131)(cid:15)ˆ l (cid:159)(cid:209)(cid:229)(cid:13)¸(cid:223) * C E (cid:254) Al(cid:138)(cid:145)(cid:181)ˆÆ(cid:24)(cid:29)@t(cid:140)(cid:190)¿,9KLjflŁł(cid:2) :=(cid:160)£¨(cid:204)—(cid:219)Œ(cid:244)(cid:0)(cid:27)*8T[^(cid:134)(cid:139)(cid:143)(cid:153)(cid:154)£¤˛(cid:220)(cid:224)(cid:237)(cid:252) %*,13<KZ[klx(cid:135)(cid:136)(cid:152)(cid:159)fl(cid:190)˘(cid:218)(cid:220)ª(cid:228)(cid:238)ı(cid:3)(cid:15)(cid:31)$%*4:;NPSil~(cid:131)(cid:135)(cid:143)¡£›(cid:190)(cid:204)—(cid:218)(cid:230)Œı(cid:1)(cid:8)(cid:13)(cid:19))+,/9<?DRSTWXa~(cid:136)(cid:138)(cid:140)(cid:142)(cid:156)‚‰(cid:204)˛ˇ—(cid:213)(cid:220)ª(cid:228)(cid:236)(cid:238)(cid:242)(cid:5)/fiª1OR(cid:152)(cid:219)!@I(cid:135)(cid:156)¢¸(cid:147)(cid:153)(cid:216)3 (cid:146) ’ h s (cid:215) ’ ª (cid:239)j(cid:226)(cid:211)(cid:213)ek , &=xy(cid:139)(cid:155)‹‰(cid:217)(cid:220)(cid:224)(cid:254)(cid:0)(cid:20)0cp(cid:14)(cid:20)(cid:25)+-m(cid:150)(cid:218)(cid:244)(cid:255)(cid:1)(cid:4)’n(cid:140)(cid:156)›–”ˇ(cid:222)ª(cid:240)ß(cid:3)(cid:10)(cid:11)(cid:15)(cid:19)(cid:21)(cid:24)(cid:30)&A(cid:135)(cid:138)(cid:147)(cid:158)⁄§(cid:176)¸(cid:209)(cid:222)Øºæ(cid:253)(cid:10)46:?HNRU‘dfgvz(cid:129)(cid:155)(cid:158)fi(cid:176)†…‰¿(cid:192)`´(cid:201)(cid:226)(cid:229)(cid:230)Œ(cid:237)(cid:255)(cid:13)0MR[g}(cid:150)·(cid:192)`˜(cid:222)(cid:229)(cid:231)(cid:239)æ(cid:243)œ(cid:2)(cid:6)(cid:18)(cid:21)(cid:24)(cid:26)(cid:28)(cid:30) $35AM\hr(cid:130)(cid:132)(cid:134)(cid:144)¡£‹fl˚(cid:223)Æ(cid:237)ø(cid:4)iflº(cid:139)(cid:239)+n(cid:158)£›•(cid:27)/59CV–(cid:237)(cid:211) g » (cid:27) T (cid:153) (cid:226) ¢(cid:247)(cid:148)˜U(cid:17) (cid:244) ß(cid:252) CKV|(cid:131)“«–†„»…—(cid:221)œ(cid:6)(cid:23)(cid:25) -46=BVijln(cid:128)(cid:131)(cid:146)¤…(cid:216)(cid:228)Øø(cid:12)(cid:24)"NOW^v~(cid:129)(cid:137)£⁄§“(cid:176)•‚ˆ˚˛ˇ(cid:215)(cid:222)(cid:3)(cid:11)(cid:14)\gwz(cid:133)(cid:146)·(cid:213)(cid:223)(cid:226)Ł%+fgmp(cid:151)(cid:155)(cid:157)(cid:160)¶(cid:201)(cid:218)(cid:221)(cid:238)(cid:25)-.7;=Ahnu(cid:141)(cid:145)(cid:153)(cid:156)˙Ø(cid:239)(cid:243)(cid:21)(cid:27) "CT(cid:139)(cid:147)(cid:152)(cid:159)¢(cid:210)(cid:220)(cid:223)(cid:238)(cid:14)!#JV[gkvx(cid:153)(cid:154)ƒ(cid:216)(cid:229)(cid:231)Œ(cid:253)(cid:1)#0(cid:140)w'(cid:19)5]˘a§»(cid:135)q (cid:0) (cid:6) ‚ (cid:216) E Q (cid:151) %2;DNTsz(cid:128)¥ƒ§'(cid:176)´¯(cid:226)ŁŒ(cid:8)(cid:11)(cid:16)(cid:21)(cid:26)(cid:28)#237DFJ]bfmqs(cid:154)„˙(cid:201)(cid:212)(cid:246)(cid:13) BRZq(cid:159)·˘˙(cid:210)(cid:253)(cid:0)(cid:17)%1<@LZbovy(cid:129)´(cid:216)(cid:218)œ(cid:252).<hrx(cid:132)(cid:136)(cid:140)(cid:142)(cid:145)‹‚(cid:216)(cid:243)(cid:244)/2q(cid:137)(cid:146)(cid:151)ƒ›ˆ˚(cid:204)ˇ(cid:209)(cid:215)(cid:223)(cid:244)ß(cid:7)(cid:17)3GIqt(cid:153)(cid:158)(cid:160)⁄•‰´¯(cid:212)(cid:217)(cid:226)(cid:236)(cid:237)(cid:244)(cid:3)(cid:11)*.>e(cid:145)(cid:152)¥§•(cid:192)˙¨(cid:201)(cid:221)(cid:252)7(cid:160)ˆ;Y(cid:129)(cid:149)(cid:159)‰(cid:143)(cid:153)(cid:7) …Y (cid:141) (cid:27) (cid:29) + ¶ ‚ (cid:190) Œ (cid:13) ) ’ e "4@Edev(cid:140)(cid:142)(cid:143)(cid:144)(cid:148)(cid:152)(cid:158)(cid:159)(cid:160)·‚¿˜˘(cid:201)(cid:215)(cid:230)º(cid:236)æ(cid:244)(cid:247)(cid:19)!8ATUY_‘ox(cid:133)(cid:141)(cid:149)¢›fi”(cid:209)(cid:213)(cid:230)ŁŒ(cid:236)æ(cid:242)œ(cid:7)(cid:19)!*08>@EPV[_nw|(cid:132)(cid:153)‰`˜(cid:204)˝(cid:230)Ø(cid:237)(cid:246)œ(cid:7)(cid:9)(cid:28)!"#,.06DF]^fkt~(cid:139)(cid:148)(cid:149)¢⁄(cid:190)(cid:201)˚(cid:228)(cid:254)(cid:1)(cid:7)(cid:12)(cid:20);EOR|~(cid:149)(cid:192)(cid:213)(cid:217)(cid:236)(cid:8)(cid:23)(cid:30)!&+5>E]eo{»ø(cid:5)6J]ae(cid:144)(cid:157)˝(cid:253)GO(cid:151)¿æı(cid:15)(cid:135)„‡(cid:243) (cid:147) (cid:190) ( ) - . (cid:238) (cid:219) (cid:220) Œ (cid:231) (cid:253) (cid:137) ^(cid:138)$’(89OQUX[\_houw(cid:127)(cid:137)(cid:150)(cid:154)(cid:157)¢¤›fi(cid:190)`˚(cid:204)(cid:219)(cid:222)(cid:238)(cid:252)(cid:14)5KLPgrv(cid:134)(cid:150)(cid:155)(cid:176)†`¨˛(cid:220)Æ(cid:243)(cid:244)(cid:3)(cid:16)#%/;?ITUY]acisy(cid:127)(cid:130)(cid:133)(cid:136)(cid:138)(cid:140)(cid:143)(cid:144)¤‹fi†´(cid:209)(cid:214)(cid:219)(cid:236)(cid:240)æ(cid:247)(cid:252)(cid:18)(cid:19)(cid:21)/3EHMNTahmqx(cid:130)(cid:158)‰˙(cid:212)(cid:229)(cid:230)(cid:4)(cid:14)(cid:17)1?Ie}(cid:128)(cid:159)†‰(cid:212)(cid:229)(cid:239)ø(cid:3)S|(cid:131)(cid:142)•¸(cid:253)(cid:18)?OY–(cid:224)7(cid:131)(cid:141)(cid:181)”˘(cid:222)(cid:243)A_(cid:145)(cid:29)Eø a u(cid:127)[ (cid:140) (cid:142) (cid:240) (cid:28) (cid:31) v x fi fl (cid:176) • »(cid:218) (cid:150) (cid:154) ß (cid:14) (cid:15) ] (cid:129)t(cid:226)v(cid:150) N¨,-/GPRYj}(cid:147)(cid:151)fl˝˛(cid:212)(cid:229)(cid:239)(cid:243)(cid:246)øß(cid:2)(cid:4)(cid:7),.1?NX\y~(cid:132)(cid:138)(cid:139)(cid:151)(cid:156)(cid:159)¡§«‚(cid:192)˜¸(cid:224)(cid:231)(cid:254)(cid:1)(cid:6)(cid:15)(cid:18)(cid:26)(cid:31)$’7<=fpr(cid:135)(cid:149)(cid:154)(cid:156)(cid:158)¥›–”¨¸(cid:217)(cid:228)ı(cid:6)(cid:8)(cid:22)(cid:25)()+25;BJPW‘(cid:128)(cid:132)(cid:136)(cid:143)(cid:153)(cid:157)(cid:159)¡ƒ§¤'fi(cid:176)†•(cid:192)(cid:214)(cid:217)(cid:237)(cid:239)(cid:246)(cid:247)ł’(cid:129)(cid:204)(cid:132)(cid:213)(cid:28)9(cid:127)(cid:130)(cid:137)§»(cid:31)0=Q‘o(cid:137)(cid:160)ß¥S e (cid:210) i (cid:26) ” $ ” ‰ (cid:138) &()˜ (cid:144) 0(cid:139)(cid:135)Fł(cid:254)eŁ03<Baiknp(cid:129)(cid:141)(cid:146)(cid:156)(cid:192)(cid:209)(cid:214)(cid:218)(cid:223)(cid:228)(cid:240)(cid:255)(cid:9)(cid:10)(cid:12)(cid:15)(cid:22)(cid:30)+;<>EGR[^dz{}(cid:137)(cid:157)·´(cid:211)(cid:215)(cid:223)(cid:226)ł(cid:0)(cid:23)(cid:27)(cid:28)35DGMSX‘el{}(cid:134)(cid:146)(cid:147)(cid:155)(cid:157)(cid:160)‡»¯—(cid:212)(cid:223)(cid:229)º(cid:238)(cid:242)(cid:254)(cid:12)(cid:15)(cid:23)(cid:26)(cid:29)OXYcju(cid:137)(cid:141)(cid:142)(cid:144)(cid:145)(cid:152)¥«‹‡¶‚¯(cid:209)(cid:211)(cid:220)ÆØ(cid:236)æ(cid:242)(cid:5)(cid:8)(cid:13)cw(cid:141)‡˙(cid:219)I(cid:143)£j(cid:149)ˇª(cid:0) k (cid:3) • (cid:246) (cid:29) D O Ø - (cid:5)(cid:201)(cid:2) (cid:18) (cid:131)(cid:153)“%K(cid:154)(cid:220)ıł(cid:26)&e˜(cid:26)}fl—(cid:222)Œ*.>IMZfr~(cid:132)(cid:135)(cid:136)¡‡”˙(cid:216)(cid:242)(cid:1)(cid:3)(cid:17)(cid:31)%9COWau|(cid:135)(cid:143)(cid:147)(cid:153)⁄“–‡¶(cid:204)—(cid:217)(cid:219)(cid:222)(cid:238)(cid:255)(cid:5)(cid:11)(cid:29)(cid:30)).16:ACF\bdghtu(cid:128)(cid:142)(cid:152)¶„(cid:211)(cid:216)Æ(cid:243)(cid:10)(cid:13)(cid:16)78ISUV[p|}(cid:131)(cid:135)(cid:138)(cid:181)`ˆ˘¸(cid:221)(cid:29)' b (cid:130) (cid:143) • „ ” … ı B w † (cid:213) º R (cid:152) + u 24<JNce(cid:140)(cid:151)¢(cid:181)•‰(cid:215)Æ(cid:255)LW~(cid:129)(cid:144)¢»(cid:190)(cid:192)(cid:223)(cid:252)(cid:20)]bnw(cid:129)(cid:144)‰˙(cid:220)(cid:226)(cid:230)œ(cid:2)F(cid:146)(cid:20)(cid:26)+FJLW‘bm¨ˇª(cid:231)Ø(cid:237)ı:HIMZehw(cid:136)£ƒfl˚(cid:214)(cid:218)ªß(cid:252)(cid:17)(cid:21)&(HQz¡ƒ(cid:190)¿ø(cid:20)*9CQds{fl(cid:210)(cid:231)(cid:238)(cid:243)(cid:16)(cid:133)u(cid:211) c f ‰ (cid:139) j (cid:5) (cid:243) & (cid:214) (cid:240) (cid:228) (cid:12) ST_t{(cid:132)(cid:148)(cid:176)(cid:201)˝(cid:211)(cid:220)(cid:229)(cid:238)(cid:6)(cid:13)(cid:14)(cid:25)/8<HOcp(cid:146)(cid:153)–¶`¨(cid:209)ÆŒ(cid:236)(cid:247)(cid:17) 9CQX[hip(cid:127)(cid:151)(cid:157)”(cid:243)ø(cid:3)(cid:12)(cid:17)+3Hkz(cid:152)¡¥·•(cid:201)¸(cid:204)Æ(cid:253)(cid:7)!#):?Sgt{(cid:130)⁄¶(cid:13)(cid:27)$*Q(cid:129)(cid:130)(cid:158)(cid:160)¥•»˝(cid:210)(cid:229)(cid:240)(cid:247)(cid:139)(cid:141)(cid:145)(cid:148)'(cid:181)(cid:192)(cid:221)(cid:226)(cid:239)(cid:5)(cid:24)(cid:27)&4?(cid:147)(cid:150)“„…˝º(cid:13)« (cid:136) (cid:31) (cid:4) , æ – (cid:213) Ł (cid:17) * / EKV[\bfrv(cid:134)(cid:150)(cid:159)£¥«‹‚”¿˚¸(cid:216)(cid:228)(cid:236)(cid:2)(cid:7)(cid:15)(cid:19)&*2>AXYZ\s(cid:132)(cid:150)'‹´˙—(cid:224)Øº(cid:0)(cid:2)(cid:9)(cid:22)(cid:27)(cid:28)%=EP‘ty|~(cid:148)£§(cid:176)‡‚(cid:201)(cid:214)(cid:216)(cid:218)(cid:221)(cid:237)(cid:240)(cid:246)(cid:252)(cid:1)(cid:0)(cid:14)$*5:>CMQUY\nrw{(cid:130)(cid:153)¤›¿¯˘(cid:213)(cid:214)(cid:217)(cid:223)(cid:226)(cid:228)º(cid:240)(cid:246)ł(cid:254)(cid:17)(cid:19)(cid:28)157]q(cid:133)(cid:149)¸(cid:253)(cid:18)Sk'‰ˆ˘º(cid:237)ı(cid:2)(cid:9)(cid:10)(cid:22)2Jo«->l(cid:134)»ø(cid:6)(cid:18)/ (cid:148) (cid:150) ! " … (cid:238) F I (cid:228) d(cid:252) (cid:230) 89?@BFLMPQqw(cid:127)(cid:128)(cid:141)(cid:154)(cid:160)⁄'fi–†ˆ˘˙(cid:204)ˇ—(cid:209)(cid:218)(cid:219)(cid:221)(cid:231)ØŒ(cid:240)æß(cid:3)(cid:5)(cid:10)(cid:12)(cid:18)(cid:20)7DMSTbmnw(cid:134)(cid:148)(cid:155)¡⁄ƒ¤”ˆ(cid:212)(cid:217)(cid:238)(cid:246)ø(cid:1)(cid:6)(cid:7)(cid:12)(cid:13)(cid:18)(cid:24)(cid:31)(1<@BJNSVWdo(cid:131)(cid:132)(cid:145)(cid:153)(cid:156)«„´¯˘¨(cid:222)(cid:223)(cid:229)(cid:238)(cid:247)ß(cid:6)(cid:10)(cid:20)(cid:24)(cid:31)#%,<AK^‘stv|(cid:131)(cid:138)(cid:151)(cid:154)(cid:159)⁄“«‹˜˚(cid:224)(cid:236)(cid:243)ß(cid:255)(cid:1)(cid:4)(cid:5)(cid:6)(cid:14)(cid:23)(cid:25)c(cid:134)(cid:153)£•(cid:213)/¯(cid:221)(cid:151)ª(cid:231)AR_i¿ı(cid:253)(cid:255) Z(cid:137) (cid:30) „ A H (cid:214) (cid:16) ( 0 łø 57:AIUYZijklnps(cid:142)(cid:149)¡›fl·¶„(cid:223)(cid:224)Łı(cid:246)ø(cid:17)(cid:23)(cid:26)(+1;IJNPU_dhir|(cid:127)(cid:133)(cid:137)(cid:139)(cid:141)(cid:152)(cid:158)(cid:160)fi‡·„…‰˘ˇ(cid:215)(cid:218)(cid:219)(cid:229)(cid:231)(cid:242)(cid:243)(cid:255)(cid:23)+4;>Hamuz(cid:128)(cid:130)(cid:135)(cid:152)(cid:154)(cid:160)'‹fl·¶¸˛(cid:211)(cid:215)(cid:217)Øº(cid:236)(cid:242)(cid:5)(cid:16)(cid:18)(cid:29)!"(./2@RSWadhiy(cid:134)(cid:137)(cid:147)(cid:155)(cid:156)(cid:160)ƒfi(cid:176)(cid:181)”…´ˇ(cid:216)(cid:220)(cid:230)(cid:237)(cid:244)(cid:247)(cid:29)(cid:210)‹ˇ(cid:4)ke(cid:155) [ (cid:239) ’ ( F t ‡ · „ (cid:236) (cid:237) ª /1;=RW]‘|~(cid:136)(cid:137)(cid:146)(cid:152)(cid:156)ƒ‡˜¨˛(cid:242)œ(cid:0)(cid:24)(cid:29)(cid:30)!$,.56=BCEQR]agz(cid:128)(cid:142)(cid:145)(cid:147)¥fl(cid:176)•‚¯(cid:201)¸(cid:204)˛(cid:213)(cid:214)ª(cid:228)Ł(cid:240)(cid:254)(cid:15)(cid:21)!$*0356:KLMOTZ\cfklqr{}(cid:136)(cid:141)(cid:142)(cid:149)¡¢fi–(cid:181)(cid:190)˚(cid:204)—(cid:219)(cid:224)(cid:228)(cid:231)(cid:239)æ(cid:244)ı(cid:253)(cid:255)(cid:11)(cid:21)(cid:27)(cid:30))-079?BDL]_cjlmo(cid:132)(cid:136)(cid:144)(cid:157)£§'»‰(cid:210)(cid:211)ª(cid:231)æıœ(cid:10)(cid:15)(cid:16)(cid:18)(cid:22)(cid:30)(cid:211)ß(cid:215)(cid:9) (cid:149) (cid:242) (cid:30) (cid:239). 6DGOx}(cid:143)(cid:144)(cid:145)(cid:158)»…(cid:213)(cid:226)º(cid:237)(cid:239)ł(cid:252)(cid:254)(cid:4)(cid:9)(cid:16)(cid:22) #04:^flqvy{(cid:130)(cid:136)(cid:143)£“«›†˜˚˝(cid:210)(cid:222)(cid:237)(cid:244)œ(cid:3)(cid:4)(cid:8)(cid:11)(cid:29)#)./2?AGsx(cid:134)(cid:137)(cid:140)¿(cid:192)ˇ(cid:209)(cid:212)ª(cid:15)(cid:28)&EGIOPVXfgpq~(cid:127)(cid:128)(cid:135)(cid:140)(cid:143)(cid:149)(cid:150)†¶‚ˆ˝˛(cid:209)(cid:215)(cid:218)(cid:238)(cid:252)(cid:9)(cid:11) (cid:127)(cid:148)K f ß (cid:2) % (cid:229) ^ 3>admoyz(cid:130)(cid:135)§¤(cid:190)(cid:192)`(cid:214)(cid:230)(cid:243)(cid:247)(cid:253)(cid:8)(cid:28)"’9@F‘eoux(cid:138)(cid:140)(cid:149)(cid:151)(cid:181)(cid:230)(cid:5)(cid:30)"7Y(cid:133)(cid:138)(cid:146)(cid:155)(cid:158)(cid:159)⁄¥ƒ¤†•»ˆ˝Œ(cid:4)(cid:9)(cid:19)(cid:25)468=Z[b(cid:141)(cid:142)(cid:145)(cid:158)¢`(cid:221)(cid:229)Ø(cid:242)(cid:21)(cid:131) (cid:28)P CXhu(cid:133)(cid:147)(cid:157)¯(cid:210)(cid:212)ª(cid:244)(cid:1)(cid:11)(cid:31)3?GV}(cid:156)(cid:157)(cid:159)¿(cid:211)(cid:216)ß(cid:253)(cid:14)(cid:16)(cid:19)(cid:25)_j(cid:139)(cid:143)“›…(cid:210)(cid:213)Æ(cid:8)(cid:13)(cid:22)(cid:23)’1;Tux(cid:129)(cid:148)–‡„(cid:190)(cid:192)(cid:212)(cid:239)ø(cid:0)(cid:2)(cid:8)(cid:13)(cid:27)(cid:31) (cid:217) Hg´(cid:217)(cid:222)(cid:21)(cid:27)k(cid:131)æ(cid:10)’8DIU^g(cid:147)J(cid:133)(cid:139)˙(cid:219)(cid:3)(cid:12)(cid:24)(cid:155))-j§(cid:239),-R`(cid:7)[(cid:221)Ł
ı(cid:246)
(cid:229) (cid:230)(cid:231) Ł ØŒ º (cid:236)(cid:237) (cid:238) (cid:239)(cid:240)
(cid:6)
(cid:210)[; 9:;<
æ (cid:242)(cid:243)
T U V
. * ’ $ ! (cid:30)
(cid:27)
+, (cid:4)ß(cid:253)(cid:11)(cid:19)(cid:20)(cid:128)-_(cid:156)(cid:13)?…´(cid:12) 7l—œ(cid:1)(cid:0)(cid:2) hn(cid:160)(cid:252)Lg(cid:152)”(cid:214) Q W]j(cid:130)(cid:153)•(cid:18)LW ‘ g (cid:127)(cid:158)(cid:221)(cid:228)æ(cid:254):(cid:140)˚gi(cid:27)¥(cid:31)s(cid:129)(cid:220)(cid:222)!DF(cid:138)⁄(cid:176)‚(cid:255)(cid:23)(cid:31)8CZ(cid:157)ƒ»˙—(cid:218)(cid:221)(cid:229)Ł(cid:1)(cid:31)@NU^(cid:141)(cid:146)« flˇ(cid:215)Æ(cid:230)Ø(cid:238)˚(cid:8)»(cid:219)(cid:228)(cid:145)ł(cid:13)(cid:25)!#(;BNZ‘cov(cid:159)fl(cid:190)— (cid:211)(cid:215)æ(cid:242)ø(cid:253)(cid:2)(cid:6)(cid:19). 8>EHJW]kl(cid:134)(cid:136)(cid:159)(cid:160)ƒ…ˇ(cid:217) (cid:220)(cid:230)ı(cid:253)(cid:12) (cid:14)(cid:16)(cid:17) (cid:22)(cid:28)16GI^ctxz(cid:128)(cid:131)(cid:136)(cid:150)¶(cid:212)(cid:220)ª(cid:244)(cid:246)(cid:8)(cid:23)&-<D F f}(cid:130)(cid:136)(cid:138)§ “(cid:204)˝(cid:213)(cid:217)(cid:240)(cid:252) () (cid:152)”9(cid:149)(cid:151)¶˜(cid:133)(cid:147)“‹% (cid:150)‹(cid:210)º (cid:8)(cid:14)(cid:16) (cid:21)),12:>FVX[\mpt|(cid:132) (cid:134)(cid:143)(cid:148)(cid:149)(cid:151)(cid:158)‹„‰˚ ˝(cid:213)(cid:218)(cid:221)(cid:226)(cid:229)(cid:230)Øœ(cid:1)(cid:3)(cid:7)(cid:10)(cid:12) (cid:13)(cid:18)(cid:25)(cid:29)$KU‘fs(cid:132)(cid:139)(cid:145)˚(cid:2)(cid:18) (cid:24)%’), . 0LPRhlpv(cid:129)(cid:141)(cid:143)(cid:149)(cid:151)¡“«`(cid:209)(cid:211)(cid:231)Ø(cid:239)œß(cid:254)(cid:4)(cid:14)! =?V]er|~(cid:148) ¡ ¥–”»(cid:210)(cid:212)ªŒ(cid:242)0h&rN(cid:155)T(cid:236)/x(cid:176)(cid:190)ł(cid:253)H(cid:160)¯(cid:236)(cid:16)_(cid:160)Æ(cid:231)æ(cid:255)0(cid:137)¢§(cid:176)æ(cid:10)(cid:22)5678EJT^bj y(cid:133)(cid:145)(cid:146) (cid:150)(cid:153)£ †(cid:192)˜¨ ¸(cid:204)(cid:210)(cid:212)(cid:216)(cid:231)Œ(cid:240)(cid:244)(cid:8)(cid:20)(cid:24)(cid:28)(cid:30) "*0;?BPRTV^tu}(cid:135)(cid:140)(cid:143)(cid:146)(cid:158)¢ ¥‹fl‡·¶„´¯¨¸˝(cid:215)(cid:218)(cid:219)(cid:224)ŁØº(cid:236)(cid:238)ł(cid:1)(cid:20)(cid:21)" $(*+<DMO Y fw(cid:138)(cid:140)⁄§‹–†(cid:181)”˘(cid:201)˚(cid:217)(cid:219)(cid:223)(cid:228)ø(cid:252)(cid:253)(cid:20)"#*/039IJMRSadjqy (cid:131) (cid:147)(cid:152)(cid:154) (cid:155)(cid:156)(cid:160)›…´¯(cid:211)(cid:220)(cid:224)Ł(cid:255)ƒˆZ[¯(cid:212)(cid:151)(cid:152) ¿G_C•Œ(cid:3)›(cid:224)‘R28R]ab(cid:127)(cid:147)'—(cid:209)(cid:220) />]gk(cid:148)(cid:152)–ø(cid:7)(cid:20):=fnpy(cid:153)(cid:158) ⁄ ¤(cid:212)(cid:221) (cid:244)(cid:0) CLN(cid:128)(cid:131)¥»˛(cid:217)ª Ł(cid:18)(cid:23)(cid:28)-.4<HIRSdflqw(cid:136)(cid:141)(cid:144)(cid:156)¡¥'(cid:176)•‚´˙(cid:219)(cid:255)(cid:23)(cid:26)’+4679M\cdijprx|~(cid:128)(cid:137)(cid:149)(cid:154)(cid:157)¤'(cid:192)` ˘(cid:228) (cid:240) (cid:242)(cid:243)(cid:246)œ (cid:0) (cid:7) (cid:9)(cid:27)!&9:=BS[‘y(cid:133)(cid:139)(cid:142)(cid:146) (cid:147) (cid:148)(cid:156)¢£‚(cid:190)˜¯(cid:204)˛ˇ(cid:216)(cid:236) (cid:237)(cid:240)(cid:243)(cid:2)(cid:7)(cid:15)(cid:22)(cid:24)(cid:27)(cid:28)(cid:30)28> B_x(cid:128)(cid:132) (cid:133)(cid:137)(cid:144)(cid:150) £†¶•¿ ˜(cid:201)(cid:214)(cid:216)(cid:218) (cid:222)(cid:231)º(cid:243)(cid:244)(cid:246)(cid:247)ł(cid:239)æ(cid:30)⁄ ’?m~(cid:129)(cid:134)(cid:140)›‚(cid:210)(cid:215)(cid:224)(cid:228)ø(cid:13) !’+5:GSX\bcpz(cid:130)(cid:134)(cid:142)(cid:147)(cid:150)‹—(cid:238)(cid:243)(cid:3)(cid:10)+-< CJKM[\]dz(cid:130)(cid:150)–†·…˘Ł(cid:27)*.@Qot(cid:148)⁄ƒ'´˙(cid:237)œß(cid:4)(cid:24)(cid:29)(cid:30)03?DKQUYeg z{ ~(cid:130)(cid:138)(cid:140)(cid:155)⁄« ›·(cid:181)¿`˘˛(cid:224)º(cid:236)ı (cid:246)ß(cid:4)(cid:5)(cid:14)(cid:22)#&(/@hmqz (cid:129)(cid:148)(cid:153)fi(cid:204)˛(cid:209)(cid:212)(cid:213)(cid:223) Æ(cid:226)(cid:229)(cid:237)ø(cid:252)(cid:11)(cid:26)(cid:29) 4@E\dekmqr{|~(cid:127)(cid:134)(cid:144)¤fi(cid:176)·¨¸(cid:238)(cid:242)(cid:0)(cid:5)(cid:10)(cid:17)(cid:21)(cid:25)(cid:26)%,KTXhnoptz (cid:142)(cid:145)(cid:151)(cid:153)‹(cid:181)‚„(cid:190)ˆ˘¸(cid:237)ı9”ƒs…b(cid:133)Æ(cid:22) (cid:27) $ 15<@BJOT\_qtw(cid:128)(cid:135)(cid:142)(cid:148)fl–‡ˆ˘(cid:216)(cid:226)Ø(cid:236)(cid:239)(cid:20)(cid:31)",=CIORajlmqty(cid:129) (cid:141)(cid:146)(cid:153)¡(cid:176)†·•´˛(cid:213)(cid:218)(cid:231)Ø(cid:240)œ(cid:14)(cid:24)(cid:30) ./2 ?I‘(cid:128)(cid:146)„(cid:190)`ˇ(cid:222)ª ı œ(cid:2)(cid:7)(cid:12)(cid:15)(cid:16)(cid:25) (cid:28)7FUVfhpy}(cid:136)(cid:139)(cid:147)(cid:154) (cid:158)–(cid:181)…‰¨˚(cid:216)(cid:231)(cid:239)(cid:15) (cid:26) "*+ix}(cid:131)(cid:139)(cid:152)¤“¶(cid:214)(cid:223)(cid:228) (cid:238) (cid:254)(cid:9)(cid:16)(cid:27)<Obnw{(cid:127)(cid:142)(cid:144)(cid:147)(cid:150)£§“–†(cid:190)ˆ˙—(cid:210)ª(cid:239)(cid:254)(cid:10) (cid:19)(cid:30)/2;N bn(cid:132)(cid:154)(cid:158)(cid:159) ‡ ¿ (cid:192) (cid:210)(cid:226)(cid:6))+.56:ACHQik{(cid:134)(cid:135) (cid:143) (cid:157) ¢¤(cid:176)`(cid:226) &(cid:150)¤¨(cid:223),rtz(cid:145) »¸˛Œæ(cid:11) -2c(cid:147)(cid:155) »v(cid:134)(cid:176)˙(cid:26) (cid:28)"(7:;EFHZ‘lr|(cid:139)(cid:143)(cid:145)(cid:146)(cid:150)£ƒfi†»…‰¸ (cid:204) ı(cid:1)(cid:16)(cid:22)(cid:24)(cid:28)(cid:29)(cid:30)%36@FNw(cid:127)(cid:132)(cid:136)(cid:158)(cid:159)§›…ˇ(cid:209)(cid:230)(cid:239)(cid:244)(cid:247)(cid:253)(cid:4)(cid:6) (cid:8)(cid:11)(cid:15)(cid:17)(cid:21)(cid:23)(cid:25)(*,056BFQT XZegkq}(cid:132) (cid:134)(cid:141)(cid:142)(cid:144)(cid:154)fifl¿˚¸˝˛(cid:217)(cid:226)(cid:243)(cid:253)(cid:4)(cid:18)(cid:22)(cid:30)( 3HX[^ersu|~(cid:130)(cid:135)(cid:156) fl„(cid:201)(cid:224)(cid:226)(cid:240)ø (cid:1) (cid:2)(cid:5)(cid:6)$=AO]‡”(cid:201)ÆŁ(cid:243)ł(cid:17)%,12ISYZv(cid:130)›»˜(cid:216)(cid:6) 3 HVaou(cid:137)(cid:160)'‰(cid:222)(cid:230)Œæł(cid:11)(cid:16)Pbuv⁄ƒ·(cid:192)˛)[pwy(cid:129)(cid:212)ø(cid:21)efk}›(cid:190)(cid:215)(cid:216)78:We y (cid:132)(cid:176)(cid:221)(cid:230)œ(cid:5).08D‘z“›(cid:228)+4ALVW^ksu(cid:130) (cid:132)(cid:136)(cid:160)¢¤“‹„`¨˝˛ˇ(cid:213)(cid:218) ª(cid:238) (cid:246)œ(cid:252)(cid:2)(cid:4)(cid:6)(cid:10)(cid:12)(cid:14)(cid:17)*4;EL MTVWYZ ‘x~(cid:128)(cid:137) (cid:140)(cid:143) (cid:144)(cid:156)¤fi¿(cid:201)˚¸(cid:210)(cid:217)(cid:220)(cid:222)(cid:224)Œ(cid:246)(cid:2)(cid:12)(cid:18)(cid:28)!@GHS^ ahior{(cid:127)(cid:131)(cid:145)(cid:155)¡£«(cid:176)•»´˜— (cid:211)(cid:214) (cid:215)(cid:218)(cid:223)(cid:224)º(cid:236)(cid:1) (cid:14) (cid:17)(cid:20)(cid:21)(cid:26)(cid:29)$’-/48:EJPYacjvz(cid:129)(cid:134)(cid:138)(cid:155)(cid:157)(cid:159)¡ ‡¶¯˘(cid:204)˝(cid:211)(cid:219)Æ(cid:230)(cid:242)(cid:246)(cid:3)(cid:9)(cid:12)’@L(cid:142)(cid:154)(cid:239)5Xa(cid:247)5>FXg(cid:152)(cid:214)(cid:3)(4G\fi¨ (cid:223) ø 7ı(cid:0)&3IVc e(cid:142)'(cid:181)´ ˙(cid:209)(cid:213)(cid:221)(cid:229)(cid:4)(cid:26) ? B JL]dj(cid:143)(cid:152)“¯˝(cid:230)(cid:242)ı(cid:5)(cid:12)/01Xw|(cid:130)(cid:131)(cid:138)(cid:146)(cid:151)(cid:157)fi„(cid:190) ˆ¨ø (cid:9)(cid:20)(cid:28) *Uil{(cid:150)¡‹˘(cid:219)(cid:226)(cid:244)(cid:6)# *6>CDK NPXdj (cid:133) (cid:159)¥·´˜˙(cid:212)(cid:217)(cid:219)(cid:230)Łº(cid:237)(cid:240)(cid:242)(cid:243)(cid:7)(8^nu{|¢ƒ“‡”`˘¨(cid:211) (cid:214)(cid:221)(cid:223)ß(cid:252)(cid:0)(cid:26)(cid:31)3ADv(cid:136) (cid:138)(cid:140)(cid:148)(cid:151)(cid:156)¢§”ˆ¯(cid:210)(cid:213)Ø(cid:237)(cid:242) ß (cid:254)(cid:8)(cid:24)& 16;=A GKORWZdimw(cid:132)(cid:140) (cid:141)(cid:146)(cid:160)fi”(cid:190)ˆ˜(cid:214)(cid:220)(cid:221)(cid:229)ŒıP(cid:135) (cid:137) ¢fi…A(cid:133)‰ (cid:221) (cid:222)JU (cid:13)$ (cid:159)(cid:239) >(cid:244)=(cid:157)j2c(cid:157)(cid:139)>ˇ(cid:209) (cid:157) (cid:244)˝ 4(cid:27)ˆ(cid:0) (cid:131)ı¶•ov›(cid:238)< ª s (cid:229) (cid:141)(cid:128)(cid:157)ƒ:;?@\g h tv(cid:128) (cid:134)(cid:137)(cid:139)(cid:151)(cid:153)(cid:159)«‹fi·»…‰(cid:204)(cid:218)(cid:242)(cid:5)(cid:7)" %&- 357>DPTVghin(cid:138)(cid:155)(cid:156)¢⁄‹ (cid:192) ˚(cid:210)(cid:212)ªł(cid:9)(cid:14)(cid:18)(cid:30)(cid:31)BRY bx~(cid:141)(cid:145)‹·”¯ (cid:212)(cid:229)(cid:240)(cid:18),7HP _o(cid:146)‡ ·„ (cid:192) ¨(cid:215)(cid:224)(cid:230)(cid:236)æœß (cid:3) (cid:25)&,.MShv}(cid:154)(cid:155)(cid:156)§(cid:192)(cid:229)(cid:244)(cid:18)(cid:23)(cid:27).012 P fr(cid:131)(cid:138)£«(cid:181)‰(cid:190) (cid:204) (cid:216)(cid:228)Ł(cid:242)(cid:5) "#$)8NUVltx~(cid:135)(cid:143)ƒ‚(cid:201)(cid:204)(cid:247)(cid:6)(cid:10) (cid:11)(cid:31)9bn (cid:142)†—(cid:222) (cid:236)(cid:0)C»(cid:209) (cid:247)(cid:0) (cid:15) (cid:151)(cid:231)ß (cid:8) i¥flˆ (cid:213)(cid:247) (cid:29)Y(cid:139)‡‰ W(cid:155)(cid:254)(cid:255)(cid:135) ł_h·(cid:240) ( 6BFJ NSdnq x{|(cid:132)(cid:133)(cid:149) ¡¢›–(cid:192)ˇ(cid:237)(cid:252)(cid:23)!)02 8 AC H [‘ bqy(cid:127)(cid:136)(cid:140)(cid:147)(cid:151)(cid:158)£”(cid:213) (cid:222)Ł(cid:238)(cid:247)œ(cid:252)(cid:10)(cid:15) (cid:20) (cid:21) (cid:26)*;=>@ D F^‘fhnp(cid:136)(cid:142)(cid:148)¢‚‰´˘˙(cid:214)(cid:216)(cid:228)Œº(cid:4)(cid:6) (cid:8) (cid:23)(cid:31)"?EIRSTXgms|~(cid:136)(cid:139)(cid:141)(cid:144)(cid:145)(cid:148)(cid:151)(cid:152)(cid:154) 'fifl † ¶`´ ˛(cid:252)(cid:12)(cid:30)-9IUfpz{(cid:137)(cid:144)(cid:149)(cid:158)Æ(cid:254)(cid:3)(cid:9)(cid:11)(cid:21)(cid:26)$&) -DQ(cid:154)(cid:157)(cid:237)(cid:254)(cid:22)&4LRb ju | ' (cid:181) (cid:220)Œł (cid:9) (cid:19)"#DMT ] _kx(cid:144) (cid:149) “ (cid:192) (cid:212)(cid:215)(cid:218)(cid:228)(cid:252) /¯3[o¡¿(cid:5)-Aı(cid:219) %& ›6H (cid:139) (cid:29) &y (cid:181)> (cid:153)K (cid:176)(cid:247)_†(cid:228)(cid:237)(cid:252)(cid:16)(cid:18)(cid:236)(cid:142)(cid:181)¿˘(cid:12)#]`˙(cid:237)(cid:252)(cid:253)’+.0GMorz(cid:146) (cid:160) †`¯(cid:243)œ(cid:253)(cid:254)(cid:1) (cid:6)(cid:11)(cid:13)(cid:15)(cid:20)(cid:22) . 4<F KWpsx|¡¥«fl(cid:181) ¶ •‚(cid:214)(cid:226)º (cid:236)(cid:246)(cid:253)(cid:255)(cid:8)(cid:19)(cid:25)(cid:28)".<NPQiu}(cid:129)(cid:149)(cid:158)(cid:159)¡⁄ƒ†(cid:192)—(cid:224)ª(cid:237)(cid:246) (cid:10)-1K\hnr(cid:156)(cid:160)¢«(cid:190)ˆ(cid:201)(cid:220)(cid:222)(cid:223)ØŒł(cid:253)(cid:9) (cid:13)(cid:29)% /Yn(cid:153)(cid:222)Œ(cid:247)(cid:255)(cid:0) (cid:5)7 <? BJe⁄'(cid:192) º(cid:255) W(cid:137)¶¨(cid:209)(cid:216)(cid:230)(cid:239)(cid:240)(cid:246)(cid:252) ,‘(cid:127)¤«‚(cid:244)(cid:247) %k(cid:127)(cid:147)Q(cid:141)(cid:15)}(cid:155)(cid:215)º (cid:255)1E' 8CGa~(cid:144)(cid:148)(cid:150)(cid:176)`—(cid:19)(cid:29)/ Kfm(cid:149)(cid:159)(cid:226)Ł º(cid:237)(cid:13)(cid:19)-;h(cid:151)¢· •‚Æ(cid:238)9 O(cid:155)ˆ(cid:236)(cid:10)*1DEWX(cid:131)(cid:143)(cid:148)(cid:158)‡¶‚(cid:190)˜˘˛(cid:210)(cid:216)(cid:222)(cid:230)(cid:231)(cid:239)(cid:240)(cid:247)(cid:24)(cid:31)6 GMQSX^_u v{(cid:132)(cid:135) (cid:144)(cid:148)(cid:153)(cid:160) –·¿˜˘(cid:201)—(cid:221)(cid:228)(cid:231)Ø(cid:237) (cid:1)(cid:4)(cid:29)(), 9AO\o(cid:137)(cid:152) (cid:154) '–¿ (cid:209)(cid:210)(cid:217)(cid:218)(cid:220)(cid:236) (cid:242)ß(cid:3)(cid:16)(cid:21)(cid:26)( 5ABGJNZfp q t(cid:138)(cid:153)‚ ˚¸(cid:239) (cid:240)(cid:242)(cid:246)(cid:4) (cid:5)(cid:7) (cid:21) (cid:24)! Qo(cid:151) ⁄(cid:214)(cid:221) (cid:223) (cid:15)U d(cid:133)‚ ˆ ª(cid:1) (cid:19)(cid:29)’;m s (cid:152)(cid:157)(cid:219)ø (cid:5)2 5 \ · (cid:238) (cid:7)(cid:17)MWu(cid:21))Gy(cid:131)æ7s(cid:135)(cid:145)(cid:9)’;m(cid:129)(cid:149) (cid:2) (cid:132) ?Æ = ]£(cid:192)(cid:214)(cid:2)(cid:8)(cid:30)0sx }(cid:211)(cid:215)(cid:246)(cid:9)(cid:31)!0Gtv(cid:136)(cid:140)(cid:153)(cid:160)(cid:176) ‡ (cid:2)%7BR{(cid:150)¤(cid:214)(cid:215)(cid:247)(cid:2)(cid:6)(cid:23) $8HLO P QT]aju(cid:130)(cid:140)(cid:144) (cid:147)(cid:152)(cid:154)(cid:157)⁄§“¸—(cid:214)ªŁ(cid:236)ł(cid:25)(cid:28)*@INalo(cid:128)(cid:134)(cid:154)§¤fi¨ˇ (cid:254)(cid:0)(cid:16) CEKZ[tv(cid:156)§(cid:181)˜˝ˇ(cid:211)Æ(cid:226)ł):FQYcd(cid:129)ƒ•‰¿—(cid:212)(cid:213)(cid:229)(cid:231)ºø(cid:255)(cid:1)(cid:10)(cid:14)(cid:19)(cid:23) G (cid:138) (cid:231) (cid:19) (cid:25)#}˝(cid:215) (cid:226)ł 79 cw(cid:192) !BS l (cid:133)•(cid:27)=(cid:25)#_˙(cid:17)(cid:18)l4 § (cid:128)?BF Kjy(cid:130)(cid:138)(cid:147)(cid:151)‹ · „¿(cid:201)(cid:213)(cid:223)ªØ(cid:238)(cid:244)(cid:6)(cid:10)8MNZai(cid:130)(cid:138)(cid:144)‡¶˛(cid:229) (cid:230)(cid:4) (cid:15),Lbi(cid:144)(cid:159)ƒ«„ ˚ (cid:214)(cid:242)(cid:4)’k z(cid:135)(cid:154)(cid:156)‹…˘˚(cid:1)!Zfm~(cid:138)(cid:141)(cid:156)ƒ•(cid:201)(cid:211) (cid:219)(cid:220)(cid:224)(cid:228)Øß(cid:2)(cid:3)(cid:8)$/ 1 UZ\(cid:130)(cid:141) ´(cid:211)(cid:218)(cid:220)(cid:223) ß (cid:6)(cid:17)(cid:22)!$LS _a (cid:133) (cid:134)(cid:135)(cid:144)(cid:150)(cid:201)(cid:215) (cid:222) (cid:254) (cid:255) (cid:1) (cid:15)(cid:22)(cid:25)$+ / @O] a jwx(cid:128)(cid:130)(cid:135)(cid:140)(cid:155)(cid:159)£¤»…(cid:204) ˝(cid:210)(cid:214)(cid:237) (cid:243)(cid:2) (cid:17)(cid:18)(cid:20) (cid:31)3=(cid:131)K fl„˙(cid:229)æ(cid:13)%O(cid:149)+Ig`(cid:253)9–ˇ(cid:217)(cid:11)(cid:201)(cid:211)„c(cid:209) (cid:16)k(cid:127)(cid:160)(cid:247)(cid:19)3j\Œ14<HPotxz(cid:131)(cid:154)(cid:156) (cid:157)fi–•”ˆ¯(cid:218)(cid:231) (cid:243)(cid:5)(cid:17)(cid:24)7;E H OTX‘k u(cid:140) (cid:156)(cid:160)«”… (cid:238)(cid:30)4>AO P j pz(cid:129)(cid:146)(cid:154)(cid:158)¥(cid:190)(cid:192) ¸ (cid:209)(cid:220)º ł(cid:8) (cid:9)(cid:17)(cid:24)$& - @IS^iju(cid:140)(cid:147)(cid:158)(cid:160)–•»(cid:220)(cid:222)(cid:224)(cid:229)(cid:13)(cid:26)%,25 CRbk¿Œ(cid:238)æ(cid:246)(cid:12)(cid:14)(cid:29)+:~(cid:137)(cid:142)(cid:159) …(cid:217)(cid:240)(cid:2)(cid:7)#% 4ITV]mrz¥¤ “ ¸ ˛(cid:238)ı(cid:252)(cid:14);<>M [}(cid:142)(cid:143)(cid:149)(cid:158)(cid:181)(cid:211)(cid:217)(cid:238)(cid:201)æi(cid:135)(cid:155)¥ÆıE P Y(cid:129)(cid:159)‡(cid:229)(cid:13) ) q(cid:143)£(cid:223)Øa(cid:237)e«w (cid:30)(cid:147)˚9ALTVdr(cid:142)(cid:181)‚´˜¸(cid:204)(cid:210)(cid:212) (cid:216)Æ(cid:236)(cid:242)ı(cid:247)œ(cid:7) (cid:27) .R(cid:151)¡ƒ‹ (cid:190) ¿(cid:192)¯˘˙(cid:210)(cid:219)(cid:228)(cid:231)(cid:239)(cid:247)(cid:23) (cid:24) #$16:?EHQYgs|(cid:132)(cid:145)(cid:148)—(cid:228)(cid:230)œ(cid:18) , . 6 JKTW‘lpsx(cid:128)(cid:143)(cid:144) £ ⁄ ' “›„ ´¯ ¨¸ (cid:216)(cid:219)ÆØ(cid:242)(cid:254)(cid:4)(cid:8)(cid:29)"Y _ l(cid:127)¥ ˆ ˚(cid:217)(cid:226)(cid:0)(cid:30) m(cid:129)(cid:149)(cid:150)(cid:176)`(cid:204)Æ(cid:243)(cid:244)’3 5 Gd {` ˚(cid:219) (cid:223) (cid:231)Ł(cid:12) (cid:13)(cid:24) (cid:27) ’ =V^e(cid:218)(cid:221)(cid:8)(cid:15) [y¿ßA[s1 (cid:139)‰{ (cid:254) (cid:31)(cid:181)(cid:19) Z}< fl‡„›(cid:147) (cid:254)l(cid:149)‰Ł(cid:26)O (cid:218) (cid:132)Ø œ$*x(cid:138)¸ (cid:209)>Sklp(cid:133)(cid:143)“flˇ(cid:211)(cid:215)(cid:221)(cid:222)Œ (cid:246)(cid:15)(cid:21)(cid:31)()169<ADde h opy z~(cid:131)(cid:141)(cid:152)(cid:154)(cid:155)§“ fi(cid:176)„ »˜ ¨(cid:204) —(cid:209)(cid:218)(cid:222)(cid:224)Æ ªæß (cid:253)(cid:11) (cid:12) (cid:14)(cid:16)(cid:21) / 2INT U ^ dn w{(cid:128)(cid:138)(cid:143)⁄†¶…`¨˝(cid:211)(cid:218)(cid:224)(cid:231)ı(cid:15)(cid:25)(cid:26)(cid:30)2<AH\b nqw(cid:133)(cid:139)(cid:148) (cid:152) (cid:153)(cid:159) ¢˜˛ (cid:209)(cid:213)(cid:226)(cid:230)(cid:239) ł(cid:0) (cid:5) (cid:7)(cid:20)(cid:27)(cid:30)(cid:31)^(cid:136)£ (cid:215)Æ9OYc˙(cid:209)(cid:229) J M Ug (cid:128)«fl¶ (cid:17) u(cid:127) ”˜(cid:209) ª)(cid:141)(cid:211)_(cid:145)(cid:3)(cid:23)›¸(cid:213)(cid:243) (cid:240)!tu(cid:129)(cid:152)(cid:229)(cid:0)(cid:25)H Nm(cid:146)fi¸(cid:220)(cid:252)(cid:20)(cid:24)/Y h£¶˚(cid:31)f(cid:143)(cid:246)(cid:2)35DX[q|(cid:127)(cid:128)(cid:135)(cid:136)(cid:140)(cid:146)(cid:158)¢¥ « ¨(cid:224) Łæł(cid:253)(cid:4)(cid:25)(cid:26)$’4= @CL QYntv (cid:129) (cid:139)(cid:158)¤fl†‚˝ (cid:217)(cid:220)(cid:244) (cid:252)(cid:2)(cid:3)(cid:6)(cid:22)(cid:26)(cid:28)"+58R‘cqx}(cid:130)(cid:155)“‹ » ˜(cid:201)˛ (cid:210)(cid:213)(cid:226)(cid:229)ŁŒ(cid:239)(cid:240)ß(cid:255) (cid:14)(cid:20)(cid:22)(cid:27) *4>DFMZ [ (cid:129)(cid:132)(cid:146)(cid:149)§‰˝—(cid:210)(cid:212)(cid:238)(cid:246)(cid:3)(cid:11)(cid:12)(cid:24) #-7= (cid:145)(cid:155)(cid:176) ˝(cid:9) (cid:10)( ;w (cid:131) (cid:139) †(cid:24)(cid:27) &(cid:140)(cid:143) ‡(cid:204) ! #6L (cid:137)¥¯(cid:247)(cid:16) « ˙(cid:255)O RUy z˘(cid:212)(cid:214)(cid:217)(cid:244)(cid:9)(cid:28) ,@D c (cid:154)(cid:160)«‡æłø(cid:23)(cid:25)j(cid:144)¥(cid:176) (cid:223)(cid:224)(cid:253);RWY(cid:131)¢«fi¶”(cid:4)(cid:14)!I\ inu{(cid:132)(cid:134)(cid:145)(cid:149) (cid:152) ¡(cid:190)˘˚(cid:220)(cid:240)(cid:9) (cid:11) (cid:12) (cid:22)"&2>FGJ VW_bc(cid:132)(cid:142)(cid:147)(cid:148) (cid:150)› ‰ (cid:201) ˇ(cid:216) (cid:243)œ(cid:254) (cid:255)(cid:10) (cid:25)’ ( *37=BKXry~(cid:139)(cid:150)(cid:156)¡ › fifl ´(cid:216)(cid:219)Ø(cid:254)(cid:5)(cid:31)8N_cgmv|(cid:127) (cid:130)(cid:131)(cid:142)(cid:157)fl (cid:176)”(cid:192)(cid:204) (cid:218)ªŁº(cid:244)(cid:14)(cid:18)(cid:19)(cid:22)ºı(cid:146)(cid:219)(cid:224)(cid:239)(cid:23) + qØ(cid:243)(cid:244)(cid:7)%9CW(cid:157)ˇ (cid:216)Ł(cid:11)e :˙ A "# X“ –˙(cid:224)(cid:20)A ‘ f wz(cid:143)(cid:156)⁄¿(cid:204)(cid:223)(cid:224)(cid:239)(cid:242)(cid:254)(cid:12)(cid:14)"0<EMTm (cid:133) (cid:136)(cid:155)“†”¯(cid:220)2Skn(cid:127) (cid:128) (cid:139)(cid:159)'˘ˇ(cid:212)(cid:214)(cid:230)(cid:237)%2: JMegsv(cid:153)§»˝(cid:217)(cid:230)º (cid:239)øß # ,B S [ gqw(cid:134)(cid:136) £ ¥–˚(cid:212)Œø(cid:1)(cid:18)(cid:20)).FJSV[e(cid:133)(cid:134)(cid:149) (cid:157) £¤‰ˆ(cid:212)(cid:223)(cid:244) (cid:252)(cid:1)(cid:7)(cid:13)(cid:21)01 = CEP Q XYay(cid:138)¥ †¶(cid:228)(cid:243)øœ(cid:255)(cid:16) Ui} E‰ø(cid:3)?(cid:153)(cid:213) (cid:11) –(cid:0) DFLQYhk} (cid:141) (cid:148)(cid:159)¥§fi ·¨(cid:204)—(cid:239)(cid:246)œ(cid:2)# $&QV]ey(cid:129)(cid:131)(cid:138)(cid:158)'‰ ˘Ø(cid:238)(cid:246)(cid:5)(cid:16)(cid:29)3 S g v~› ˜ (cid:201)— (cid:214)(cid:215)(cid:219)(cid:222)ªº(cid:246) ł (cid:1) (cid:3)(cid:11)+6? GMNP^bgjr } ~(cid:129) (cid:136)¡(cid:190)(cid:236)œ(cid:3)(cid:9)(cid:11)(cid:12)(cid:29)+016 NQ^ cf h(cid:160) ƒ¤¶˛ (cid:209)(cid:219)(cid:226)(cid:1)(cid:20)(cid:28)% + -3 5 :P\lr|(cid:127)(cid:133) (cid:145)¢'´(cid:221)(cid:242)(cid:5)@W Z]fkm(cid:141) (cid:152) ”(cid:204)(cid:221) ª(cid:237) æ(cid:243)ø(cid:6)(cid:19)(cid:28)(cid:29)")/:Vd f(cid:145)(cid:151) fi‡¿ˇ(cid:223)Œæ(cid:15) (cid:21) s(cid:255)(cid:19)’(cid:133) (cid:13)£(cid:253)¡(cid:9) M(cid:25)\‘irx~(cid:127)(cid:134)(cid:151) (cid:158) (cid:160)ƒ(cid:190)˚ˇºæ(cid:4) (cid:22)!38>J Upsx(cid:135)(cid:139)(cid:150) (cid:151)(cid:152)(cid:155)(cid:159)£”(cid:192)˝˛(cid:210)(cid:229)(cid:236)œ(cid:4)(cid:18) (.1>OUprz|(cid:128)(cid:129)(cid:149)(cid:154)(cid:158) ¢ ‹fi–‡`(cid:204) ˛ (cid:216) Ł(cid:240)(cid:243)(cid:255)(cid:0) (cid:9) (cid:19)(cid:21)(cid:27)(cid:29) ’.5=BDILOch{(cid:146)(cid:152)(cid:153)(cid:160)ƒ¤“‡•˜ (cid:224) ªŒ(cid:238)(cid:242)(cid:252)(cid:16)(cid:22) (cid:31) &/@R‘m(cid:139)⁄(cid:0)^(cid:153)(cid:181)(cid:214)(cid:8) 9 < M l o(cid:135) §– ¯ (cid:215)(cid:222)(cid:236)(cid:246) (cid:0)(cid:3)(cid:23) 5 L(cid:134)(cid:137) ¡(cid:181)‚(cid:217) (cid:221) (cid:9)(cid:17)K # • fl˚ (cid:4)(cid:18) @Z[^bstw(cid:136)(cid:144)(cid:154)⁄'‹¶´ ˆ ¯(cid:201) (cid:213)(cid:219)(cid:231)(cid:236)(cid:242)(cid:6)(cid:12)(cid:14)(cid:16)(cid:31) 0 6 7 ?BIS[_dghlqrv{~(cid:130)(cid:132)(cid:141) –(cid:181) • „(cid:190)˙(cid:213)(cid:216)(cid:7)(cid:10)(cid:13) (cid:28), 2 :DIKRbd(cid:145) (cid:150)(cid:153)(cid:156)(cid:192)˝ (cid:209) (cid:213)(cid:217)Æ(cid:244)(cid:247)(cid:6)(cid:10)(cid:12)(cid:14)(cid:28)CEHZ\]‘v|(cid:132)(cid:144)(cid:148)(cid:157)·»˙(cid:201)˛—(cid:210) (cid:216)(cid:219)(cid:223)Łºæ(cid:244)(cid:6) $(-b(cid:23)! * IUj(cid:137)(cid:146)⁄·ˆ(cid:223)Ø(cid:7)(cid:29)\ (cid:131) (cid:137)ˇ(cid:217) + ;?Ueo ı (cid:25)(cid:28) „ ˙£‰Wß(cid:3)(cid:4)(cid:14)G(AGJOPWcf(cid:130)(cid:131) (cid:140) (cid:145)(cid:150) ¤†‡(cid:216)(cid:218)(cid:220)(cid:230)(cid:240)øß(cid:252)(cid:5)(cid:10)(cid:15)(cid:18)(cid:19)(cid:21)(cid:24)(cid:27)" ’(+4RXZt}(cid:133)(cid:148)¡“fl(cid:176)†·»¯¨˚(cid:214) ª(cid:230) (cid:231) Łº(cid:244)ß(cid:2)(cid:6)(cid:9)&*8@LWXZ]afikt(cid:138)(cid:140)(cid:160)¤' ‚» ‰ ¨ (cid:211)(cid:218)(cid:226)(cid:242)ı(cid:16)(cid:17)(49:Qa l (cid:130)(cid:135)£›fl (cid:211) (cid:215)(cid:228)ß (cid:253)(cid:24)(cid:28) "#.;UY(cid:129)(cid:159)‡…]{ ¸(cid:27)u(cid:127)(cid:147) '(cid:10)(cid:16)( ~ (cid:136) «(cid:190)ß(cid:135)'§ Y| (cid:142)›U(cid:237)œU(cid:144)fi ?IN] mno|(cid:128)(cid:132) (cid:135)(cid:139) (cid:146)(cid:153)« fl»˝ ˛(cid:222)(cid:228)(cid:237)ı(cid:255) (cid:3) (cid:23) (cid:29)(cid:30))-;< GPk n|(cid:134)(cid:136)(cid:140)(cid:144)(cid:149)¤`(cid:201)—(cid:209)(cid:215)(cid:221)Æ(cid:226)(cid:228)(cid:240)(cid:243)(cid:8) (cid:19)(cid:21)(cid:26)(cid:27)(cid:30) (cid:31) #%+59 [ ‘l{(cid:137)(cid:139)(cid:142)(cid:148)⁄§•ˆ(cid:210)(cid:236)(cid:237)(cid:239)(cid:2)(cid:22)!# )03JXqs(cid:134)(cid:150)(cid:151)(cid:158)–(cid:181)(cid:192)`¯¨(cid:213)(cid:218)(cid:222)(cid:239)(cid:243)(cid:247)ł(cid:254)(cid:1)(cid:7)(cid:8)(cid:17)(cid:27), (cid:137)˙(cid:3) (cid:14) •(cid:213)(cid:17)D(cid:247)(cid:253)(cid:11)G r(cid:231)k (cid:133)(cid:228)(cid:14)(cid:23)c“`(cid:218)(cid:240)"’S r(cid:130)(cid:142)(cid:153)(cid:28) 0 _p(cid:157)(cid:190)º(cid:12)BCv(cid:137)(cid:147)(cid:156)¢ › (cid:181)‚ „”…(cid:210) (cid:211) (cid:226)ª(cid:8)(cid:11)(cid:13)2CKWbjo(cid:142)¥‹¶‚´(cid:212) (cid:237)ı(cid:15)$’-;?CJPQceqx(cid:127)(cid:130)(cid:134)(cid:143)(cid:146)(cid:159)ƒ· (cid:181) (cid:190)´(cid:212)(cid:230)(cid:238)(cid:252)(cid:254)(cid:13) (cid:15), 8@KTU d mpy(cid:137)(cid:149)(cid:154)§‹(cid:176)´ (cid:220) Æ(cid:229)(cid:231)ø(cid:0)(cid:10)(cid:20)(cid:23) Ew'(cid:143)%C } (cid:141)(cid:201) łw(cid:134)(cid:138) «æ(cid:1)1D Xd(cid:154)(cid:156)(cid:160)fi¶´˝(cid:222)(cid:20) =>YZt(cid:129)(cid:143)(cid:204)(cid:214)(cid:230)(cid:236)(cid:244)(cid:253)(cid:30))\d(cid:141)‹˘(cid:8)(cid:22)(cid:28)8K Maep(cid:133)(cid:142) ¡`(cid:215)(cid:221)Æ(cid:253)(cid:254)(cid:7)(cid:17).15FT\a(cid:137)(cid:145)(cid:147)ƒ§… Œ (cid:247)(cid:255)(cid:11)(cid:17)67G(cid:141)(cid:151)(cid:152) «fl(cid:221)(cid:231) (cid:7)(cid:18)"%&->FVz(cid:140)¥(cid:221)Ø(cid:5)(cid:18)(cid:21)(cid:30)* O(cid:229)`(cid:211) x⁄¥(cid:181)˝(cid:239)(cid:240)(cid:255)*2JPQ_h{(cid:133)(cid:136)(cid:152)(cid:157)⁄–‚(cid:26)8[a(cid:148)(cid:151)⁄”»¿(cid:192)—(cid:217)(cid:226)(cid:246)(cid:20)(cid:22)(cid:24)(cid:26)(cid:31)!*3[k(cid:127)(cid:130)(cid:148)£ˆ˚(cid:221)(cid:228)Œ (cid:238)ł(cid:253)(cid:6)(cid:31)*/ 0 Vd(cid:138)• ¿ (cid:209)ØŒ(cid:238)* / E MY^i(cid:153)›ˇ(cid:211)(cid:217)(cid:222)(cid:1)(cid:3)(cid:22)4FHV^_nsuw(cid:131)(cid:157)„…¿ˇ(cid:228)(cid:229) ø7A[ei (cid:141)(cid:142)(cid:145)(cid:155)¿ˆ(cid:226)(cid:240)(cid:13)(cid:15)(cid:19) (cid:25)) ‰(cid:13)?3 Tc} (cid:141)(cid:144) (cid:145)(cid:147)(cid:148)(cid:154)¤ '¨(cid:213)(cid:215)(cid:230)(cid:252)(cid:10)(cid:22) !#$,569<SYu(cid:128)(cid:139)(cid:158)¢¥•„ ¿(cid:204)(cid:213)(cid:224)Ø æ(cid:246)ø(cid:252)(cid:0)(cid:2)(cid:9)(cid:19) (cid:23)(cid:27)DGMNdlpz{(cid:133)(cid:140)(cid:149)(cid:160)(cid:190)`˙˚(cid:228)Ø(cid:239)(cid:11) (cid:29) "-/26BD b quy{(cid:133)¿¨(cid:201)(cid:211)(cid:244)(cid:246)ß(cid:1)(cid:0)(cid:7)(cid:16)(cid:18),36<= ES_ q{(cid:143)(cid:155)¸(cid:243)%(cid:127)(cid:157) ˆ(cid:219)(cid:253)! B o}(cid:147)¡˘¸ß (cid:4)(cid:8)(cid:20)(cid:23) (cid:26)<o tu(cid:156)†‰ı(cid:26)a (cid:254)(cid:12)*+ (cid:31) & l ekŒøATNOS_gnpqsu vy{ (cid:140)(cid:156)(cid:160)ƒ‡¶ •(cid:192)ˆ˜¯˙—(cid:218)ÆØ(cid:247)ł(cid:253)(cid:2)(cid:9)(cid:12)(cid:16)(cid:19)B CGNpr s|(cid:132)¯˙ˇ(cid:229)(cid:237)(cid:243)ı(cid:254)(cid:10)(cid:11)(cid:13) $ ),26:;I L Q RXgy (cid:136)(cid:144)(cid:147)(cid:157)(cid:159)¡§‹(cid:181)´(cid:201)˛(cid:216)(cid:218) (cid:252)(cid:12)(cid:13)(cid:23)$1:NRX‘f(cid:132)(cid:139)(cid:153)⁄«(cid:176)†‡ „”»´¯(cid:204)˝˛Ł(cid:254)(cid:11)(cid:26)(cid:27)#&-g(cid:157)£(cid:192)˜(cid:1) 9 L u¢˜(cid:0)AN(cid:135)(cid:24)/_ w(cid:133) „ …˝(cid:217)’X]^abhik ~(cid:129)(cid:131) (cid:132)(cid:151)‹fl†…(cid:201) ˚˛(cid:214)(cid:216)(cid:229)Ł(cid:237)ıß(cid:3)(cid:8)(cid:11)(cid:13)(cid:15)(cid:18)(cid:24)(cid:25)(cid:26)(cid:27)(cid:30))/078EK‘abimot vx ~(cid:129)(cid:131)(cid:137)(cid:144)¡'‹›†…(cid:192)˘¸—(cid:210)(cid:214)(cid:215)(cid:216)(cid:217) (cid:221) (cid:223)(cid:226)ª(cid:239)(cid:247)(cid:253)(cid:3)!%49CFHJV^mv(cid:128)(cid:132)(cid:150)¤«˜˘(cid:213)(cid:220)(cid:221)(cid:238) (cid:243)(cid:0)(cid:2)(cid:7)(cid:10)(cid:18)(cid:21) #.57 <?QT]aegjlmvz~(cid:134)(cid:142)(cid:146) (cid:151)ƒ–• …`˜ˇ(cid:215)(cid:219)(cid:223)Æ(cid:229)(cid:236)(cid:240)(cid:2)(cid:5) (cid:10)(cid:13)(cid:24)(cid:30)!%19>H(cid:223)=)y(cid:5)(cid:25)‚(cid:204)(cid:255)MPQU\efjo(cid:136) (cid:139)(cid:153)¢(cid:176)–‚”(cid:190)`˘ˇ(cid:219)(cid:222)Œ(cid:238)(cid:242)(cid:5)(cid:20)(cid:28)(cid:31)"%RZ\kwz(cid:127)(cid:138)(cid:142)(cid:143)(cid:148)(cid:149)(cid:151)£ƒ§(cid:176)‡·»(cid:190)Æ(cid:231)Łº(cid:7)(cid:14)(cid:15)(cid:16)(cid:22)(cid:28) KOTWbcijn~(cid:134)(cid:146)(cid:152)(cid:154)¢£ˆ¯¨ˇ(cid:210)(cid:223)(cid:224)(cid:231)(cid:242)ł(cid:254)(cid:1)(cid:6)(cid:8) (cid:17) (cid:25)%+ @CIJ^hiostx|(cid:128)(cid:131)(cid:135)(cid:137)(cid:155)(cid:158)(cid:159)(cid:160)¤ (cid:181)¶˙(cid:214)(cid:218)(cid:224)ª(cid:237)(cid:247)œ(cid:255)(cid:4)(cid:15)(cid:17)(cid:19)(cid:20)(cid:29))⁄H<RVW‘mz(cid:158)fi·„¿(cid:212)(cid:221)(cid:226)(cid:231)(cid:236)(cid:246)œ(cid:6)(cid:29)(-.3:;> ? @ AFIOT]ef}(cid:140)(cid:146)(cid:147)(cid:153)(cid:159)”˜¨(cid:201)(cid:220)(cid:230)(cid:238)(cid:242)œ(cid:1)(cid:6)(cid:8)(cid:17)(cid:24)(cid:29) #&-.1AU‘hoqsux|(cid:131)(cid:145)ƒ›fi(cid:176)–†·•‚‰¸(cid:212)Æ ª(cid:255)(cid:5)(cid:16)(cid:19)&4;>EVWn(cid:129)(cid:143)(cid:145) (cid:147)(cid:154)¡›(cid:209)(cid:210)(cid:213)(cid:222)(cid:226)æ(cid:243)ı(cid:252)(cid:14)$.24=æZ[dlrt(cid:127)(cid:149)(cid:150)(cid:152)(cid:159)¡§ (cid:209)(cid:220)º(cid:244) (cid:4)=LMVgn(cid:134)(cid:135)(cid:155)«‰(cid:212)(cid:219)(cid:244)łß(cid:21)(cid:30)(cid:31)/35?@BP]w(cid:127)(cid:135)(cid:137)(cid:138)(cid:139)(cid:141)(cid:155)“‡…(cid:209)(cid:211)(cid:215)(cid:229)ºæ(cid:15)(,8FP}(cid:138)(cid:150)(cid:156)¢¥“·‚¸ (cid:212)(cid:216)Ø(cid:239) (cid:242)ø(cid:21); (cid:128) (cid:130)(cid:146)(cid:155) (cid:157)»´(cid:210)(cid:211)(cid:217)(cid:223)ø(cid:17)4jqy(cid:145)(cid:150)ˆ˛(cid:211)(cid:228)(cid:236)7E_f}(cid:156)(cid:158)¥¶(cid:219)(cid:222)Ł(cid:240)ı(cid:247)(cid:9)(cid:27)9=K L OSYZr(cid:136)(cid:140)(cid:152)'(cid:217)(cid:230) (cid:3)(cid:23)"’:(cid:135)(cid:137)(cid:143)“¸(cid:204)ª(cid:243)(cid:7)(cid:21) [^(cid:130)(cid:141)(cid:209)(cid:25)0\'fl„Hw(cid:149)§fl‰(cid:192)—(cid:231)(cid:9)57c(cid:0)+¤Œ(cid:255)(cid:5)(˝(cid:220)(cid:224)’(cid:181)’+
(cid:28)(cid:29)
(cid:3) (cid:4)(cid:5) (cid:6) (cid:7) (cid:8)(cid:9) (cid:10) (cid:11) (cid:12)(cid:13) (cid:14)
-
(cid:15) (cid:16)(cid:17) (cid:18) (cid:19) (cid:20)(cid:21) (cid:22) (cid:23) (cid:24)(cid:25) (cid:26)
FIG. 3. (Color online.) Fundamental diagram of the system in the competitive parameter regime [(a)ζ = 0.8] and the
cooperative parameter regime [(b)ζ = 0.0]. Each plot is obtained by setting the inflow probability α = 0.1,0.2,···,0.6 and
averaging thefluxand density over100 time steps.
sity before falling to the jammed state, and at the same
density we can see multiple fluxes corresponding to the
metastable state and jammed state, in a certain regime
of density. Interestingly, the metastability is observed
also in this problem. While in vehicular traffic flow, the
metastability comes fromthe effect ofinertia of vehicles;
inthiscase,theconflictplaysanimportantroleforpedes-
trian traffic. If the conflict occurs at the exit, outflow is
decreased;therefore,even for the small density ofpedes-
trians in the system, the jammed flux can be observed
FIG. 4. (Color online.) Snapshots of the simulations. A by the concentration of pedestrians at the exit. On the
greensite(atthetop)andaredsite(atthebottom)indicate
other hand, if the pedestrians are dispersed and in the
theentranceandexitsites,respectively. Withthesameinflow
state of free flow,the system cankeep large flux. This is
rate,onecanobservethefree-flowphase(left)andcongestion
the mechanism by which the metastability is induced in
phase (right) of pedestrians represented by bluecircles.
the pedestrian bottleneck . Consistent with these argu-
ments, the metastability cannot be observedwhen ζ =0
[Fig. 3(b)].
III. SIMULATIONS
Next, let us explain the fundamental behavior of the
system. First, the free-flow phase (see Fig. 4) can be
Inthefollowing,wesetk =10[18]. Thedimensionsof
s observedforeveryαandζ. Inthisphase,largeαdirectly
thesimulationareaare25×25,andoneentrancesiteand
leads to large flux, corresponding to the linear relation
one exit site are set at (13,25) and (13,1), respectively.
between q and ρ. On the other hand, when the conflict
In this section we see some simulation results, varying
occurs at the exit, the rate of outflow shrinks. If this
the inflow probability α and the conflict coefficient ζ.
outflow is smaller than inflow (for large α and ζ), the
densityofpedestriansincreasesleadingtocongestion[the
congestion phase shown in Fig. 4 (right)]. In contrast,
A. Metastability of pedestrian flow
if the inflow is not enough large, the conflict disappears,
recovering the free flow.
In Fig. 3, the average pedestrian outflow through the
Here, if we take α as a controllable parameter for a
exit, q, is plotted. Here, the density ρ is defined as the
givenζ, howcanweoptimize the inflowparameter? The
number of pedestrians in the room divided by the num-
answer is to keep the inflow lower than the critical rate,
ber of sites in the area, 25×25. We performed simu-
whichpreventsthe conflictatthe exitfromgrowing. We
lations for 100000 time steps for each inflow probability
discuss this issue in the following sections in detail.
α = 0.1,0.2,···,0.6 with the initial condition that no
pedestrian is set in the system. The simulation results
of the flux and density are averagedover every 100 time
B. Critical phenomenon related to α and ζ
steps. The relationbetween the flux and density is often
referredto as the fundamental diagram in the contextof
traffic flow, and in vehicular traffic the metastable state In this subsection, we analyze the phase transition
isobservedinthe fundamentaldiagram. Themetastable from free flow to congestion in detail. Figure 5 shows
state indicates anunstable state with high flux and den- thedensityandfluxinthesteadystateandthetransient

4
|     |     | › fifl W X Y | Z[ \ ]^ | b _‘a c |     |     |     | (cid:211) (cid:212)(cid:213) |     |     |     |     |     |     |
| --- | --- | ------------ | ------- | ------- | --- | --- | --- | ---------------------------- | --- | --- | --- | --- | --- | --- |
|     |     | d e f        | gh i jk | o lmn p |     |     |     |                              |     |     |     |     |     |     |
|     |     | “ «‹ q r s   | tu v wx | yz{     |     |     |     | — (cid:209)(cid:210)         |     |     |     |     |     |     |
| }
|     |     |                              | ~ (cid:127)                           | (cid:128)(cid:129) (cid:130) (cid:131) (cid:132) |     |     |     |              |     |     |     |     |     |     |
| --- | --- | ---------------------------- | ------------------------------------- | ------------------------------------------------ | --- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- |
|     |     | § ¤'                         | (cid:133)(cid:222) (cid:134)(cid:223) | (cid:135)(cid:136) (cid:137) (cid:138) (cid:139) |     |     |     | ˝ ˛ˇ         |     |     |     |     |     |     |
|     |     | –                            |                                       |                                                  |     |     |     | (cid:215)    |     |     |     |     |     |     |
|     |     | ⁄ ¥ƒ                         |                                       |                                                  |     |     |     | ˚ ¸(cid:204) |     |     |     |     |     |     |
|     |     | ¡ ¢£                         |                                       |                                                  |     |     |     | ˙ ¨(cid:201) |     |     |     |     |     |     |
|     |     | (cid:158) (cid:159)(cid:160) |                                       |                                                  |     |     |     | ˜ ¯˘         |     |     |     |     |     |     |
(cid:140) (cid:141)(cid:142) (cid:143) (cid:144)(cid:145) (cid:146) (cid:147)(cid:148) (cid:149) (cid:150)(cid:151) (cid:152) (cid:153)(cid:154) (cid:155) (cid:156)(cid:157) † ‡· (cid:181) ¶• ‚ „” » …‰ (cid:190) ¿(cid:192) ` ´ˆ
|     | (cid:216) (cid:217) (cid:218) |     |     |     |           |     | (cid:219) | (cid:220) (cid:221) |     |     |           |     |     |     |
| --- | ----------------------------- | --- | --- | --- | --------- | --- | --------- | ------------------- | --- | --- | --------- | --- | --- | --- |
|     |                               |     |     |     | (cid:176) |     |           |                     |     |     | (cid:214) |     |     |     |
FIG. 5. (Color online.) Pedestrian flux and density in thesteady state (st.) and transient state (tr.) vs α. Equations (5) and
(12) derivedinSec. IVarealso shownasq theo. andq theo.,respectively. Thecurvesareaddedtoimprovevisibilityin(b).
|     |                        |     |     |     |     | f c |           |           |                  |         |          |            |           |         |
| --- | ---------------------- | --- | --- | --- | --- | --- | --------- | --------- | ---------------- | ------- | -------- | ---------- | --------- | ------- |
|     |                        |     |     |     |     |     | t max     | =1100000. | For              | the st. | plots,we | adoptedthe |           | initial |
|     | (cid:7) (cid:0)(cid:2) |     |     |     |     |     |           |           |                  |         |          |            |           |         |
|     |                        |     |     |     |     |     | condition |           | that pedestrians |         | occupy   | all the    | available | sites   |
toensuretheoccurrenceofthecongestedsituationinthe
|     |                            |     |     | (cid:20) | (cid:21) (cid:22) (cid:23) (cid:24) | (cid:25) (cid:26) (cid:27) (cid:28) (cid:29) |               |      |            |       |         |         |      |         |
| --- | -------------------------- | --- | --- | -------- | ----------------------------------- | -------------------------------------------- | ------------- | ---- | ---------- | ----- | ------- | ------- | ---- | ------- |
|     | (cid:254) (cid:255)(cid:1) |     |     |          |                                     |                                              | corresponding |      | parameter  |       | regime. |         |      |         |
|     |                            |     |     |          | (cid:30) (cid:31)                   | ! "                                          |               |      |            |       |         |         |      |         |
|     |                            |     |     |          |                                     |                                              | In            | Fig. | 5 (b), the | lines | of the  | density | jump | at each |
criticalα,whichcorrespondtotheoccurrenceofthecon-
ß (cid:252)(cid:253) gestion. Corresponding to the fact, the flux of pedestri-
(cid:4) ans [Fig. 5 (a)] agrees with two types of lines: In the
|     |                      |                         |                                            |          |     |     | free-flow | phase,       | the             | flux       | is determined |               | only      | by the in- |
| --- | -------------------- | ----------------------- | ------------------------------------------ | -------- | --- | --- | --------- | ------------ | --------------- | ---------- | ------------- | ------------- | --------- | ---------- |
|     | ł øœ                 |                         |                                            |          |     |     | flow      | probability; | on              | the        | other hand,   | in            | the       | parameter  |
|     |                      |                         |                                            |          |     |     | regime    | of           | the congestion, |            | the flux      | is determined |           | by the     |
|     |                      | (cid:5) (cid:6) (cid:8) | (cid:9) (cid:10) (cid:11) (cid:12)(cid:13) | (cid:14) |     |     |           |              |                 |            |               |               |           |            |
|     |                      |                         |                                            |          |     |     | outflow.  | These        | two             | pedestrian | fluxes        | are           | evaluated | the-       |
|     | ı (cid:246)(cid:247) |                         |                                            |          |     |     |           |              |                 |            |               |               |           |            |
(cid:15) (cid:16) (cid:17) (cid:18) (cid:19) oretically in the next section. Moreover, the simulation
|     |                              |     |     |     |     |     | results | of the   | steady     | states | imply | that the    | situation | near       |
| --- | ---------------------------- | --- | --- | --- | --- | --- | ------- | -------- | ---------- | ------ | ----- | ----------- | --------- | ---------- |
|     |                              |     |     |     |     |     | the     | exit can | be assumed |        | to be | independent |           | of the in- |
|     | (cid:242) (cid:243)(cid:244) |     |     |     |     |     |         |          |            |        |       |             |           |            |
(cid:224) Æ(cid:226) ª (cid:228)(cid:229) (cid:230) (cid:231)Ł Ø Œº (cid:236) (cid:237)(cid:238) (cid:239) (cid:240)æ flowprobabilityinthe congestedsituation. Onthe other
|     |     |     |     |     |     |     | hand, | one | can see | the peak | of the | flux | in the | transient |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | ------- | -------- | ------ | ---- | ------ | --------- |
(cid:3)
state. Sincethesystemdoesnotalwayscausecongestion
|           |           |          |       |           |                 |          | even      | in the  | congestion | regime      | of        | parameters |             | (metasta-   |
| --------- | --------- | -------- | ----- | --------- | --------------- | -------- | --------- | ------- | ---------- | ----------- | --------- | ---------- | ----------- | ----------- |
| FIG.      | 6. (Color | online.) | Phase | diagram   | obtained        | by simu- |           |         |            |             |           |            |             |             |
|           |           |          |       |           |                 |          | bility),  | the     | expected   | flux        | is higher | than       | the         | congestion  |
| lations   | (st.).    | The red  | line  | indicates | the theoretical | critical |           |         |            |             |           |            |             |             |
|           |           |          |       |           |                 |          | flux      | for α   | around the | critical    | value.    | If         | the         | inflow rate |
| condition | (13).     |          |       |           |                 |          |           |         |            |             |           |            |             |             |
|           |           |          |       |           |                 |          | is large  | enough, | the        | probability | of        | the flux   | falling     | to the      |
|           |           |          |       |           |                 |          | congested |         | situation  | increases,  | and       | thus,      | the average | flux        |
decreases.
| state. | Here,          | the transient  |           | state   | is defined | as the state   |        |             |             |       |              |     |             |      |
| ------ | -------------- | -------------- | --------- | ------- | ---------- | -------------- | ------ | ----------- | ----------- | ----- | ------------ | --- | ----------- | ---- |
|        |                |                |           |         |            |                | Figure | 6           | shows the   | phase | diagram      | of  | the system. | For  |
| of the | system         | with free-flow |           | initial | conditions | (the room      |        |             |             |       |              |     |             |      |
|        |                |                |           |         |            |                | eachζ, | the         | upper limit | ofthe | inflowrateto |     | keepthe     | free |
| with   | no pedestrian) |                | at finite | time    | steps      | and introduced |        |             |             |       |              |     |             |      |
|        |                |                |           |         |            |                | flow   | is depicted | with        | the   | line derived | in  | Sec. IVC.   | From |
toincludetheprobabilityofthesystemhavingthephase
|             |     |             |           |     |        |                | a practical |     | standpoint, | it         | corresponds | to  | the | criteria for |
| ----------- | --- | ----------- | --------- | --- | ------ | -------------- | ----------- | --- | ----------- | ---------- | ----------- | --- | --- | ------------ |
| transition. |     | Even in the | parameter |     | regime | of the conges- |             |     |             |            |             |     |     |              |
|             |     |             |           |     |        |                | avoiding    | the | congested   | situation. |             |     |     |              |
tionthesystemmightkeepthemetastablestateforfinite
| time       | steps.  | Hence the       | expected   |           | value      | of the flux (den- |           |     |            |                  |     |             |            |     |
| ---------- | ------- | --------------- | ---------- | --------- | ---------- | ----------------- | --------- | --- | ---------- | ---------------- | --- | ----------- | ---------- | --- |
| sity)      | in the  | transient       | state      | is larger | (lower)    | than that in      |           |     |            |                  |     |             |            |     |
|            |         |                 |            |           |            |                   |           |     | TABLEI.    | Simulation       |     | conditions. |            |     |
| the        | steady  | state. These    | kinds      | of        | quantities | are also im-      |           |     |            |                  |     |             |            |     |
| portant    | because | the             | system     | does      | not always | reach the         |           |     |            |                  | st. |             |            | tr. |
| stationary |         | state in actual | evacuation |           | of         | crowds.           |           |     |            |                  |     |             |            |     |
|            |         |                 |            |           |            |                   | averaging |     | time steps | t=100000−1100000 |     |             | t=1−100000 |     |
Here,wesummarizethesimulationconditionsinTable
|     |     |     |     |     |     |     | numberof |     | samples |     | 1   |     |     | 100 |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | ------- | --- | --- | --- | --- | --- |
I. In the simulations, each plot of the transition state initial condition ρ=1 ρ=0
| (tr.) | is obtained | by   | averaging | the     | flux    | or density over |     |     |     |     |     |     |     |     |
| ----- | ----------- | ---- | --------- | ------- | ------- | --------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| t     | = 100000    | time | steps     | and 100 | samples | [19]. On the    |     |     |     |     |     |     |     |     |
max
| otherhand,plotsforthesteadystate(st.) |     |     |     |                     |     | arecalculated |     |     |     |     |     |     |     |     |
| ------------------------------------- | --- | --- | --- | ------------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
| byaveragingover1000000time            |     |     |     | stepsfromt=100000to |     |               |     |     |     |     |     |     |     |     |

5
#
&
$
’
%
(
inflowisreducedbyastrongbottleneck,thetotaloutflow
is improved conversely.
Thus, we can conclude that pedestrian flow should be
dispersednotonly spatially but alsotemporally, andthe
strong bottlenecks might be used for the total optimiza-
tion. Notethathereweconsideredthesituationsthatthe
effectiveinflowratetotheentrancehallislargerthanthe
exit capacity, namely, they are in the congestion phase
as a whole. If the exit has enough width, the local opti-
mization directly improves the total evacuation time.
IV. THEORETICAL ANALYSES
Let us analyze the pedestrian outflow in each phase
anditscriticalconditionsfocusingonasinglebottleneck.
In this section, we consider the limit k → ∞, where
s
pedestrians surely move to the most desirable site.
FIG.7. (Coloronline.) Snapshotsofthemerging. (a)Center
(ce) connection, (b) corner (co) connection.
A. Free-flow phase
C. Merging In the free-flow phase, the pedestrianflux is evaluated
by the inflow. First, we consider a balance equation at
Buildings have branches of passages, and the merg- the entrance site:
ing of the pedestrian flow is an important and complex
α(1−ρ )=ρ . (4)
problem in architectural design. In this subsection, we en en
present some simulation results to show a paradoxical
Here, ρ is the probabilityoffindingapedestrianatthe
effect of local improvement of the pedestrian flow. As en
entrance site. Since we assume k →∞, a pedestrian at
more macroscopic systems than those in previous sub- s
the entrance site surely leaves the site (with probability
sections, we consider the systems with three rooms and
1)inthenexttimestep. Bysolvingtheequation,wecan
twotypesofconnections: thecenter(ce)connection[Fig.
evaluate the flux q :
7(a)] and the corner (co) connection [Fig. 7(b)]. Here, f
two rooms are connected to a roomwith an exit site like α
q =α(1−ρ )= . (5)
an entrance hall, and we do not provide pedestrians to f en
1+α
each room after setting initial conditions. In Ref. [7],
it has been demonstrated that the exits at the corner This expression is shown in Fig. 5 (a) and well agrees
haslargercapacityofoutflowthanonesinthe centerbe- with the simulation results.
cause they haveonly two neighboringsites, and conflicts
are reduced. Therefore, at first sight, the corner connec-
tion seems to be better in the sense of swift evacuation. B. Congestion phase
In fact, however, it is quite opposite, as shown in Fig.
8. The simulations have been performed with an initial Inthe congestedsituation, the areanear the exitis al-
condition that 50 pedestrians are randomly distributed mostfully occupied. Thisfactenablesustoestimate the
in each of two rooms other than the entrance hall. As outflow in the steady state. In the previous studies, the
expected, the evacuationtime fromeachroomtothe en- pedestrian density at the neighboring sites of the exit is
trance hall is improved by setting the connection at the approximatelyassumedtobe1[6–8]. However,whenthe
corner, namely, t co < t ce ; however, the total evacuation effect of the conflict is strong, this assumption does not
time worsens as ζ increases. Accordingly, the rate of the give a good estimate. Especially in this paper, since the
local evacuation time t co /t ce decreases while that of the effect of the conflict depends on the number of pedestri-
total evacuation time T co /T ce increases. ansinvolved,wehavetotaketheconfigurationsofpedes-
This phenomenon is explained as follows. The total trians at the exit into consideration. Hence, we adopt
evacuation time is determined only by the outflow from a second-order approximation here. In the approxima-
theexit,andthelocalpedestrianflowtotheentrancehall tion, we assume the probability of finding a pedestrian
does not influence the total outflow directly. Further- at the site where the exit is accessible with two jumps
more, the large inflow to the entrance hall will increase (the secondneighboring site) to be 1 (see Fig. 9). Then,
the density of pedestrians near the exit, which leads to the states of the neighboring sites are characterized by
the decrease of the outflow. In other words, if the local four occupation numbers A,B,C, and E, which take 0

6
(cid:157) (cid:158)
X
T d
c
b
a
‘ P
_^
]
L
(cid:159)
Y
U
Q
M
Z
V
R
N
[
W
S
O
K
9 :;
) *+
123
/
7
< =>
,
456
-. 0
8
? @A
\
B CD E FG H IJ
(cid:160) ¡ ¢
(cid:153)
(cid:150)
(cid:147)
(cid:144)
(cid:141)
(cid:138)
(cid:135)
(cid:154)(cid:155)
(cid:151)(cid:152)
(cid:148)(cid:149)
(cid:145)(cid:146)
(cid:142)(cid:143)
(cid:139)(cid:140)
(cid:136)(cid:137)
u vw
e hi fg jk
l op mn qr
x yz
s
t
{ |}
(cid:156)
~ (cid:127)(cid:128) (cid:129) (cid:130)(cid:131) (cid:132) (cid:133)(cid:134)
FIG. 8. (Color online.) (a) Average evacuation time and (b) rates of evacuation time. T and t are the average total and local
evacuationtime,andthesubscripts“co”and“ce”standfortheconditionsofthecornerconnectionandthecenterconnection,
respectively. Each plot is calculated by averaging 1000 samples.
(empty)or1(occupied). Byconsideringtransitionprob- tem, the equations
abilities among these states, we can obtain the probabil-
ity distribution PE of finding each state in the steady
ABC P0 =P0 , (6)
state. Here, the superscript corresponds to the occupa- 100 001
tion number of the exit, and the subscripts indicate one P 1 0 10 =P 0 0 11 , (7)
ofitsneighboringsitesasshowninFig. 9. Toreducethe P1 =P1 , (8)
100 001
dimension of the transition matrix, we use the following P1 =P1 , (9)
facts. First, we can easily find P0 = 0 and P1 = 0. 110 011
000 111
Since no configuration of pedestrians can result in these
states in the next time step, they are not realized in the aresatisfied. Withthenormalizationcondition,thetran-
stationary state. Furthermore, by symmetry of the sys- sition matrix is summarized as follows:
P0 0 0 0 0 0 1φ2 1φ2 0 0 0 P0
 100   4 2 2 2  100 
P0 0 0 0 0 0 1φ2 0 φ2 0 0 P0
010 4 2 2 010
P0   0 0 φ2 0 0 1φ φ˜ 1φ φ˜ φ φ˜ φ 0 P0 
 110   2 2 2 2 2 2 2 2 2 2  110 
     P P 1 1 0 0 0 1 1 1     =      0 0 0 0 2φ 0 2 φ˜ 2 φ φ 2 2 φ φ˜ 3 3 φ 0 3 1 4 4 φ 3φ 3 ˜2 2 + + 1 2 1 4 φ φ 2 ˜ φ 3 ˜ 2 φ φ 3 ˜2 2 + + φ φ 2 ˜ φ 3 ˜ 2 φ˜ 0 2 2 2φ 0 ˜ 2 φ φ ˜ 3 3           P P 1 1 0 0 0 1 1 1      (10)
P1   φ2 φ2 0 0 0 0 0 0 0 0 P1 
 000   2 2  000 
P1   1φ + 1φ φ˜ φ φ˜ 1φ φ˜ 1φ˜ φ 0 0 0 0 0 0 P1 
 100   2 3 2 2 2 2 2 2 2 2 2 2 3  100 
 P 0 1 10     φ 2 φ˜ 2 0 φ 2 φ˜ 2 0 0 0 0 0 0 0    P 0 1 10  
   P 1 1 10       1 2 φ˜2 2 + 1 2 φ˜ 3 0 1 2 φ˜2 2 2 1φ˜ 2 φ˜ 3 1 3 φ˜ 3 0 0 0 0 0       P 1 1 10   
P1   0 φ˜2 φ˜2 0 1φ˜ 0 0 0 0 0 P1 
101 2 2 3 3 101
2P0 +P0 +2P0 +P0 +P0 +P1 +2P1 +P1 +2P1 +P1 =1. (11)
100 010 110 101 111 000 100 010 110 101
Notethatabbreviatednotationsφ =φ(ζ,2),φ =φ(ζ,3),φ˜ =1−φ ,andφ˜ =1−φ areused. Then,thepedestrian
2 3 2 2 3 3
flux is given by
q =P1 +2P1 +P1 +2P1 +P1 . (12) hand, when the effect of the conflict is not strong, the
c 000 100 010 110 101
approximationgives good evaluation.
This expression is illustrated with simulation results in
Fig. 5 (a). When the effect of the conflict is dominant,
theerrorbecomeslarge. Inthisparameterregion,pedes-
triansarenotprovidedsmoothlytothesecondneighbor-
ingsitesduetothestrongfriction,andthus,theassump-
tion of the approximation is not satisfied. On the other

7
|     |     |     |     |     |     |     |     | by securing | additional     |     | routes | and  | keeping | the     | total in- |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | -------------- | --- | ------ | ---- | ------- | ------- | --------- |
|     |     |     |     | –   |     |     |     | flow to     | one bottleneck |     | lower  | than | the     | outflow | in the    |
(cid:176) † ‡ · congested situation, the clustering at the exits can be
|     |     |     |     |     |     |     |     | avoided, | which | may | shorten | the | total evacuation |     | time. |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ----- | --- | ------- | --- | ---------------- | --- | ----- |
›
|     |     | ‹   |     | £ fi |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
V. CONCLUSIONS
|     |     | « ⁄ |     | ƒ   | fl  |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
¥
§ ¤ '“
|              |         |                |             |     |             |        |         | In this      | paper,         | we            | have        | taken      | a first       | step to          | treat the |
| ------------ | ------- | -------------- | ----------- | --- | ----------- | ------ | ------- | ------------ | -------------- | ------------- | ----------- | ---------- | ------------- | ---------------- | --------- |
|              |         |                |             |     |             |        |         | problems     | of multiple    |               | bottlenecks |            | in evacuation |                  | process.  |
|              |         |                |             |     |             |        |         | To consider  | the            | problems,     |             | we focused |               | on a part        | of the    |
| FIG. 9.      | Cluster | approximation. |             | The | probability | of     | finding |              |                |               |             |            |               |                  |           |
|              |         |                |             |     |             |        |         | bottlenecks, | using          | a             | stochastic  | entrance.  |               | Through          | sim-      |
| a pedestrian | on      | the second     | neighboring |     | sites       | of the | exit is |              |                |               |             |            |               |                  |           |
|              |         |                |             |     |             |        |         | ulations,    | the metastable |               | state       | of         | pedestrian    | flow             | arising   |
| assumed      | to be1. |                |             |     |             |        |         |              |                |               |             |            |               |                  |           |
|              |         |                |             |     |             |        |         | from the     | effect         | of pedestrian |             | conflicts  |               | is demonstrated. |           |
|              |         |                |             |     |             |        |         | Supported    | by             | approximate   |             | analyses   | we            | have derived     | the       |
C. Critical conditions expressions for the pedestrian flux in the free-flow phase
|        |          |              |     |     |           |            |     | and congestion  |     | phase,          | and | a critical   | condition |     | of the in-  |
| ------ | -------- | ------------ | --- | --- | --------- | ---------- | --- | --------------- | --- | --------------- | --- | ------------ | --------- | --- | ----------- |
|        |          |              |     |     |           |            |     | flow to prevent |     | the congestion. |     | Furthermore, |           |     | interesting |
| In the | previous | subsections, |     | we  | evaluated | pedestrian |     |                 |     |                 |     |              |           |     |             |
phenomenarelatedtothemergingofpedestrianflowhave
| flux in the                       | free-flow           | situation      |            | q f and   | congested            | situation |        |                                    |       |           |                   |         |             |                 |            |
| --------------------------------- | ------------------- | -------------- | ---------- | --------- | -------------------- | --------- | ------ | ---------------------------------- | ----- | --------- | ----------------- | ------- | ----------- | --------------- | ---------- |
|                                   |                     |                |            |           |                      |           |        | been reported.                     |       | The       | local improvement |         |             | of the          | pedestrian |
| q . Whenq                         | becomessmallerthanq |                |            |           | ,thesystemcannot     |           |        |                                    |       |           |                   |         |             |                 |            |
| c                                 | c                   |                |            |           | f                    |           |        | flow sometimes                     |       | causes    | more              | serious | congestion. |                 | We be-     |
| maintain                          | the free-flow       |                | situation; | therefore |                      | we can    | obtain |                                    |       |           |                   |         |             |                 |            |
|                                   |                     |                |            |           |                      |           |        | lieve we                           | could | give some | hints             | for     | designing   |                 | evacuation |
| the criticalconditionregardingthe |                     |                |            |           | inflowprobabilityfor |           |        |                                    |       |           |                   |         |             |                 |            |
|                                   |                     |                |            |           |                      |           |        | routesfromatheoreticalpointofview. |       |           |                   |         |             | Tovalidatethese |            |
| a given ζ                         | from                | the condition, |            | q =q      | :                    |           |        |                                    |       |           |                   |         |             |                 |            |
|                                   |                     |                |            | c         | f                    |           |        | characteristics,some               |       |           | experimental      |         | studies     | would           | also be    |
necessary.
q c
|     |     |     | α = | .   |     |     | (13) |                                                 |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | ----------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | cr  | 1−q |     |     |      | Inthispaper,onlysimplesituationshavebeenfocused |     |     |     |     |     |     |     |
c
|     |     |     |     |     |     |     |     | on to concentrate |     | on  | the essence |     | of the | problem. | How- |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | ----------- | --- | ------ | -------- | ---- |
This critical condition is compared with simulation re- ever, other factors such as the width of exits, multiple
sults in Fig. 6, and well describes the phase transition. entrances and/or exits, route choice of pedestrians, ob-
Using this expression, we can control the inflow, pre- stacles, etc., should also be investigated in combination
venting the occurrence of the congestion. For example, with our study in future works.
|     |     | APPENDIX: |     |     | EXPLICIT |     | EXPRESSION | OF  | q c FOR | A SIMPLE |     | CASE |     |     |     |
| --- | --- | --------- | --- | --- | -------- | --- | ---------- | --- | ------- | -------- | --- | ---- | --- | --- | --- |
Althoughwecanobtaintheexplicitexpressionofq c bysolvingEqs. (10)and(11),theexpressionisverycomplicated
in general. If we use the friction parameter µ [5–7] independent of the pedestrian number, namely, φ =φ =µ, the
2 3
expression will be relatively simple. Here we show the result in the second-order approximation for this case, q (µ),
2
and compare it with the previous result derived by first-order approximation [6]. From simultaneous Eqs. (10) and
| (11), we | can derive |     |     |     |     |     |     |     |     |     |     |     |     |     |     |
| -------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
48+72µ−132µ2−28µ3+140µ4−236µ5+131µ6+49µ7−91µ8+125µ9−126µ10+57µ11−9µ12
| q (µ)= |     |     |     |     |     |     |     |     |     |     |     |     |     |     | .   |
| ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2 96+192µ−144µ2−68µ3+240µ4−404µ5+78µ6+129µ7−166µ8+185µ9−117µ10+48µ11−9µ12
(14)
1−µ.
On the other hand, Ref. [6] presented the expression derived by the first-order approximation, q 1 (µ) = The
2−µ
| difference | between | these | equations |     | yields |     |     |     |     |     |     |     |     |     |     |
| ---------- | ------- | ----- | --------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(µ)−q
| q 2 | 1   | (µ) |     |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
µ5(32+16µ−84µ2+64µ3−10µ4−75µ5+75µ6−18µ7)
=
(2−µ)(96+192µ−144µ2−68µ3+240µ4−404µ5+78µ6+129µ7−166µ8+185µ9−117µ10+48µ11−9µ12)
| 1     | 1      |     |       |     |     |     |     |     |     |     |     |     |     |     |      |
| ----- | ------ | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
| = µ5− | µ6+··· |     | (µ≪1) |     |     |     |     |     |     |     |     |     |     |     | (15) |
| 6     | 6      |     |       |     |     |     |     |     |     |     |     |     |     |     |      |
| .     |        |     |       |     |     |     |     |     |     |     |     |     |     |     | (16) |

8
1−µ+1µ5+O(µ6)isasymptotictoq
Henceq (µ)= (µ)intheµ→0limit,andwecanconcludethatthesecond-order
| 2   | 2−µ 6 |     | 1   |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- |
approximation presented in this paper improves the prediction, especially when the effect of the conflicts is strong.
[1] T. Nagatani, Rep.Prog. Phys. 65, 1331 (2002). [14] T.Kretz,A.Gru¨nebohm,andM.Schreckenberg,J.Stat.
[2] D.Helbing, Rev.Mod. Phys. 73, 1057 (2001). Mech. 10014 (2006).
[3] D.HelbingandP.Molnar,Phys.Rev.E51,4282(1995). [15] A. Seyfried, T. Rupprecht, O. Passon, B. Steffen, W.
[4] C.Burstedde,K.Klauck,A.Schadschneider,andJ. Zit- Klingsch, and M.Boltes, Transportation Science43, 395
| tartz, | Physica A 295, | 507 (2001). |     | (2009). |     |     |     |
| ------ | -------------- | ----------- | --- | ------- | --- | --- | --- |
[5] A.Kirchner,H.Klu¨pfel,A.Schadschneider,K.Nishinari, [16] R. W. Perry, M. K. Lindell, and M. R. Greene, Evac-
and M. Schreckenberg,Physica A 324, 689 (2003). uation Planning in Emergency Management (Lexington
[6] A.Kirchner,K.Nishinari, andA.Schadschneider,Phys. Books, Toronto, 1981).
Rev.E 67, 056122 (2003). [17] The argumentsarebased on theflow rateofpedestrians
[7] D.YanagisawaandK.Nishinari,Phys.Rev.E76,061117 through entrances and exits, which is not greatly influ-
| (2007).            |            |             |              | encedbythedynamicfloorfieldinsimplecases.Seealso |     |     |     |
| ------------------ | ---------- | ----------- | ------------ | ------------------------------------------------ | --- | --- | --- |
| [8] D. Yanagisawa, | A. Kimura, | A. Tomoeda, | R. Nishi, Y. | [7–9].                                           |     |     |     |
Suma, K. Ohtsuka, and K. Nishinari, Phys. Rev. E 80, [18] Here we set kslarge enough to makeeach pedestrian al-
036110 (2009). mostsurelychoosethemostdesirablesiteeverytimestep
[9] D. Yanagisawa, R. Nishi, A. Tomoeda, K. Ohtsuka, A. and avoid irrational movement. On the other hand, we
Kimura, Y. Suma, and K. Nishinari, SICE Journal of will approximately assume k →∞ in theoretical analy-
s
Control, Measurement, and System Integration 3, 395 ses.Accordingly,thesimulationresultswithk =10and
s
|                |                |               |              |                      | k →    | ∞            |         |
| -------------- | -------------- | ------------- | ------------ | -------------------- | ------ | ------------ | ------- |
| (2010).        |                |               |              | theoretical analyses | with s | are compared | in Fig. |
| [10] T. Ezaki, | D. Yanagisawa, | K.Ohtsuka,and | K.Nishinari, | 5.                   |        |              |         |
Physica A 391, 291 (2012). [19] Strictly speaking, this quantity corresponds to the ‘av-
[11] Y. Suma, D. Yanagisawa, and K. Nishinari, Physica A eraged’ transient state, rather than the transient state
391, 248 (2012). at timestep t max. The quantity is dependent on t max
[12] C. M. Henein and T. White, Physica A 373, 694 (2007). and converges to that of the steady state in the limit
| [13] W.Song,X.Xu,B. | H.Wang,andS.Ni.PhysicaA |     | 363, | of t →∞. |     |     |     |
| ------------------- | ----------------------- | --- | ---- | -------- | --- | --- | --- |
max
492 (2006).