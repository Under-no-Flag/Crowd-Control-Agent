| Safe Policy | Improvement |                     | by Minimizing |     | Robust     |
| ----------- | ----------- | ------------------- | ------------- | --- | ---------- |
|             |             | Baseline            | Regret        |     |            |
| MarekPetrik |             | MohammadGhavamzadeh |               |     | YinlamChow |
UniversityofNewHampshire AdobeResearch&INRIALille StanfordUniversity
| mpetrik@cs.unh.edu |     | ghavamza@adobe.com |     | ychow@stanford.edu |     |
| ------------------ | --- | ------------------ | --- | ------------------ | --- |
Abstract
Animportantprobleminsequentialdecision-makingunderuncertaintyistouse
limiteddatatocomputeasafepolicy,whichisguaranteedtooutperformagiven
| baseline | strategy. In | this paper, we develop | and analyze | a new | model-based |
| -------- | ------------ | ---------------------- | ----------- | ----- | ----------- |
approachthatcomputesasafepolicy,givenaninaccuratemodelofthesystem’s
| dynamicsandguaranteesontheaccuracyofthismodel. |     |     |     | Thenewrobustmethod |     |
| ---------------------------------------------- | --- | --- | --- | ------------------ | --- |
usesthismodeltodirectlyminimizethe(negative)regretw.r.t.thebaselinepolicy.
| Contrary | to existing approaches, | minimizing | the regret | allows one | to improve |
| -------- | ----------------------- | ---------- | ---------- | ---------- | ---------- |
thebaselinepolicyinstateswithaccuratedynamicsandtoseamlesslyfallback
| tothebaselinepolicy,otherwise.      |     | WeshowthatourformulationisNP-hardand |                                     |     |     |
| ----------------------------------- | --- | ------------------------------------ | ----------------------------------- | --- | --- |
| proposeasimpleapproximatealgorithm. |     |                                      | Ourempiricalresultsonseveraldomains |     |     |
furthershowthateventhesimpleapproximatealgorithmcanoutperformstandard
approaches.
1 Introduction
Many problems in science and engineering can be formulated as a sequential decision-making
problemunderuncertainty. Acommonscenarioinsuchproblemsthatoccursinmanydifferentfields,
suchasonlinemarketing,inventorycontrol,healthinformatics,andcomputationalfinance,istofind
agoodoranoptimalstrategy/policy,givenabatchofdatageneratedbythecurrentstrategyofthe
company(hospital,investor). Althoughtherearemanytechniquestofindagoodpolicygivenabatch
ofdata,onlyafewofthemguaranteethattheobtainedpolicywillperformwell,whenitisdeployed.
Sincedeployinganuntestedpolicycanberiskyforthebusiness,theproduct(hospital,investment)
managerdoesnotusuallyallowittohappen, unlessweprovideher/himwithsomeperformance
guaranteesoftheobtainedstrategy,incomparisontothebaselinepolicy(forexamplethepolicythat
iscurrentlyinuse).
Inthispaper, wefocusonthemodel-based approachtothisfundamentalprobleminthecontext
of infinite-horizon discounted Markov decision processes (MDPs). In this approach, we use the
batchofdataandbuildamodelorasimulatorthatapproximatesthetruebehaviorofthedynamical
system,togetherwithanerrorfunctionthatcapturestheaccuracyofthemodelateachstateofthe
system. Our goal is to compute a safe policy, i.e., a policy that is guaranteed to perform at least
aswellasthebaselinestrategy, usingthesimulatoranderrorfunction. Mostoftheworkonthis
topichasbeeninthemodel-freesetting,wheresafepoliciesarecomputeddirectlyfromthebatchof
data,withoutbuildinganexplicitmodelofthesystem[Thomasetal.,2015b,a]. Anotherclassof
model-freealgorithmsarethosethatuseabatchofdatageneratedbythecurrentpolicyandreturna
policythatisguaranteedtoperformbetter. Theyoptimizeforthepolicybyrepeatingthisprocess
untilconvergence[KakadeandLangford,2002;Pirottaetal.,2013].
Amajorlimitationoftheexistingmethodsforcomputingsafepoliciesisthattheyeitheradopta
newlylearnedpolicywithprovableimprovementsordonotmakeanyimprovementatallbyreturning
thebaselinepolicy.Theseapproachesmaybequitelimitingwhenmodeluncertaintiesarenotuniform
30thConferenceonNeuralInformationProcessingSystems(NIPS2016),Barcelona,Spain.

acrossthestatespace. Insuchcases,itisdesirabletoguaranteeanimprovementoverthebaseline
policybycombiningitwithalearnedpolicyonastate-by-statebasis. Inotherwords,wewanttouse
thelearnedpolicyatthestatesinwhicheithertheimprovementissignificantorthemodeluncertainty
(error function) is small, and to use the baseline policy everywhere else. However, computing a
learnedpolicythatcanbeeffectivelycombinedwithabaselinepolicyisnon-trivialduetothecomplex
effectsofpolicychangesinanMDP.Ourkeyinsightisthatthisgoalcanbeachievedbyminimizing
the(negative)robustregretw.r.t.thebaselinepolicy. Thisunifiesthesourcesofuncertaintiesinthe
learnedandbaselinepoliciesandallowsamoresystematicperformancecomparison. Notethatour
approach differs significantly from the standard one, which compares a pessimistic performance
estimateofthelearnedpolicywithanoptimisticestimateofthebaselinestrategy. Thatmayresultin
rejectingalearnedpolicywithaperformance(slightly)betterthanthebaseline,simplyduetothe
discrepancybetweenthepessimisticandoptimisticevaluations.
Themodel-basedapproachofthispaperbuildsonrobustMarkovdecisionprocesses[Iyengar,2005;
Wiesemannetal.,2013;AhmedandVarakantham,2013]. Themaindifferenceistheavailability
of the baseline policy that creates unique challenges for sequential optimization. To the best of
ourknowledge, suchchallengeshavenotyetbeenfullyinvestigatedintheliterature. Apossible
solutionistosolvetherobustformulationoftheproblemandthenaccepttheresultedpolicyonly
ifitsconservativeperformanceestimateisbetterthanthebaseline. Whileasimilarideahasbeen
investigatedinthemodel-freesetting(e.g.,[Thomasetal.,2015a]),weshowinthispaperthatitcan
beoverlyconservative.
Asthemaincontributionofthepaper,weproposeandanalyzeanewrobustoptimizationformulation
that captures the above intuition of minimizing robust regret w.r.t. the baseline policy. After a
preliminarydiscussioninSection2,weformallydescribeourmodelandanalyzeitsmainproperties
inSection3. Weshowthatinsolvingthisoptimizationproblem, wemayhavetogobeyondthe
standardspaceofdeterministicpoliciesandsearchinthespaceofrandomizedpolicies;wederivea
boundontheperformancelossofitssolutions;andweprovethatsolvingthisproblemisNP-hard.
Wealsoproposeasimpleandpracticalapproximatealgorithm. Then,inSection4,weshowthat
the standard model-based approach is really a tractable approximation of robust baseline regret
minimization. Finally,ourexperimentalresultsinSection5indicatethateventhesimpleapproximate
algorithmsignificantlyoutperformsthestandardmodel-basedapproachwhenthemodelisuncertain.
2 Preliminaries
Weconsiderproblemsinwhichtheagent’sinteractionwiththeenvironmentismodeledasaninfinite-
horizonγ-discountedMDP.Aγ-discountedMDPisatuple = , ,r,P,p ,γ ,where and
0
M (cid:104)X A (cid:105) X
arethestateandactionspaces,r(x,a) [ R ,R ]istheboundedrewardfunction,P( x,a)
max max
A ∈ − ·|
isthetransitionprobabilityfunction,p ()istheinitialstatedistribution,andγ (0,1]isadiscount
0
factor. WeuseΠ = π : ∆A a · ndΠ = π : todenotethe ∈ setsofrandomized
R D
anddeterministicstati { onary X M → arkovi } anpolicies, r { espec X tiv → ely A , w } here∆A isthesetofprobability
distributionsovertheactionspace .
A
Throughoutthepaper,weassumethatthetruerewardroftheMDPisknown,butthetruetransition
probabilityisnotgiven. Thegeneralizationtoincluderewardestimationisstraightforwardandis
omitted for the sake of brevity. We use historical data to build a MDP model with the transition
probabilitydenotedbyP(cid:98). Duetolimitednumberofsamplesandothermodelingissues,itisunlikely
thatP(cid:98)matchesthetruetransitionprobabilityofthesystemP(cid:63). Wealsorequirethattheestimated
modelP(cid:98)deviatesfromthetruetransitionprobabilityP(cid:63)asstatedinthefollowingassumption:
Assumption1. Foreach(x,a) ,theerrorfunctione(x,a)boundsthe(cid:96) differencebetween
1
∈X×A
theestimatedtransitionprobabilityandtruetransitionprobability,i.e.,
P(cid:63)( x,a) P(cid:98)( x,a)
1
e(x,a). (1)
(cid:107) ·| − ·| (cid:107) ≤
Theerrorfunctionecanbederivedeitherdirectlyfromsamplesusinghighprobabilityconcentration
bounds,aswebrieflyoutlineinAppendixA,orbasedonspecificdomainproperties.
To model the uncertainty in the transition probability, we adopt the notion of robust MDP
(RMDP)[Iyengar,2005;NilimandElGhaoui,2005;Wiesemannetal.,2013],i.e.,anextensionof
2

MDPinwhichnatureadversariallychoosesthetransitionsfromagivenuncertaintyset
|     |     | (cid:110) |     |     |     |     |     |     |     | (cid:111) |     |
| --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --------- | --- |
Ξ(P(cid:98),e)= ξ : ∆X : ξ( x,a) P(cid:98)( x,a) e(x,a), x,a .
1
|     |     | X   | ×A→ | (cid:107) | ·|  | −   | ·| (cid:107) | ≤   | ∀   | ∈X ×A |     |
| --- | --- | --- | --- | --------- | --- | --- | ------------ | --- | --- | ----- | --- |
From Assumption 1, we notice that the true transition probability is in the set of uncertain tran-
sition probabilities, i.e., P(cid:63) Ξ(P(cid:98),e). The above (cid:96) constraint is common in the RMDP litera-
|     |     |     | ∈   |     |     |     | 1   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ture(e.g.,[Iyengar,2005;Wiesemannetal.,2013;PetrikandSubramanian,2014]). Theuncertainty
set Ξ in RMDP is (x,a)-rectangular and randomized [Le Tallec, 2007; Wiesemann et al., 2013].
Oneofthemotivationsforconsidering(x,a)-rectangularsetsinRMDPisthattheyleadtotractable
solutionsintheconventionalrewardmaximizationsetting.However,intherobustregretminimization
problemthatweproposeinthispaper,evenifweassumethattheuncertaintysetis(x,a)-rectangular,
itdoesnotguaranteetractabilityofthesolution.Whileitisofgreatinteresttoinvestigatethestructure
ofuncertaintysetsthatleadtotractablealgorithmsinrobustregretminimization,itisbeyondthe
mainscopeofthispaperandweleaveitasfuturework.
Foreachpolicyπ Π R andnature’schoiceξ Ξ,thediscountedreturnisdefinedas
|     |     | ∈   |             |     |     | ∈   |     |     |          |     |     |
| --- | --- | --- | ----------- | --- | --- | --- | --- | --- | -------- | --- | --- |
|     |     |     | (cid:34)T−1 |     |     |     |     |     | (cid:35) |     |     |
(cid:88)
|     | ρ(π,ξ)= |     | lim E | γtr | (cid:0) X ,A | (cid:1) X | p , | A   | π(X ) | =p(cid:62)vξ, |     |
| --- | ------- | --- | ----- | --- | ------------ | --------- | --- | --- | ----- | ------------- | --- |
|     |         |     | ξ     |     | t            | t         | 0 0 | t   | t     | 0 π           |     |
|     |         | T→∞ |       |     |              | |         | ∼   | ∼   |       |               |     |
t=0
whereX andA arethestateandactionrandomvariablesattimet,andvξ isthecorresponding
|     | t t |     |     |     |     |     |     |     | π   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
valuefunction. Anoptimalpolicyforagivenξisdefinedasπ(cid:63) argmax ρ(π,ξ). Similarly,
|     |     |     |     |     |     |     |     | ξ   | π∈ΠR |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
∈
underthetruetransitionprobabilityP(cid:63),thetruereturnofapolicyπandatrulyoptimalpolicyare
definedasρ(π,P(cid:63))andπ(cid:63) argmax ρ(π,P(cid:63)),respectively. Althoughwedefinetheoptimal
|     |     |     | ∈   | π∈ΠR |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
policyusingargmax ,itisknownthateveryrewardmaximizationprobleminMDPshasat
π∈ΠR
| leastoneoptimalpolicyinΠ |     |     | .   |     |     |     |     |     |     |     |     |
| ------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
D
Finally,givenadeterministicbaselinepolicyπ B ,wecallapolicyπsafe,ifits"true"performanceis
guaranteedtobenoworsethanthatofthebaselinepolicy,i.e.,ρ(π,P(cid:63)) ρ(π ,P(cid:63)).
|     |     |     |     |     |     |     |     |     | ≥   | B   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
3 RobustPolicyImprovementModel
Inthissection,weintroduceandanalyzeanoptimizationprocedurethatrobustlyimprovesovera
givenbaselinepolicyπ . Asdescribedabove,themainideaistofindapolicythatisguaranteedto
B
beanimprovementforanyrealizationoftheuncertainmodelparameters. Thefollowingdefinition
formalizesthisintuition.
Definition 2 (The Robust Policy Improvement Problem). Given a model uncertainty set Ξ(P(cid:98),e)
andabaselinepolicyπ ,findamaximalζ 0suchthatthereexistsapolicyπ Π forwhich
|        |                     |     | B   |                  | ≥   |     |     |     |     | ∈ R |     |
| ------ | ------------------- | --- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- |
| ρ(π,ξ) | ρ(π ,ξ)+ζ,foreveryξ |     |     | Ξ(P(cid:98),e).1 |     |     |     |     |     |     |     |
B
|     | ≥   |     |     | ∈   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
TheproblemposedinDefinition2readilytranslatestothefollowingoptimizationproblem:
|     |     |     |     |         |     | (cid:16) |     |     | (cid:17) |     |     |
| --- | --- | --- | --- | ------- | --- | -------- | --- | --- | -------- | --- | --- |
|     |     |     | π   | arg max | min | ρ(π,ξ)   | ρ(π | ,ξ) | .        |     | (2) |
|     |     |     | S ∈ |         |     |          | −   | B   |          |     |     |
|     |     |     |     | π∈ΠR    | ξ∈Ξ |          |     |     |          |     |     |
Notethatsincethebaselinepolicyπ B achievesvalue0in(2),ζinDefinition2isalwaysnon-negative.
Therefore,anysolutionπ of(2)issafe,becauseunderthetruetransitionprobabilityP(cid:63) Ξ(P(cid:98),e),
S
| wehavetheguaranteethat |     |                |     |             |     |            |     |         |          | ∈   |     |
| ---------------------- | --- | -------------- | --- | ----------- | --- | ---------- | --- | ------- | -------- | --- | --- |
|                        |     |                |     |             |     | (cid:16)   |     |         | (cid:17) |     |     |
|                        |     | ρ(π,P(cid:63)) |     | ,P(cid:63)) |     |            |     |         |          |     |     |
|                        |     |                | ρ(π |             |     | min ρ(π,ξ) |     | ρ(π ,ξ) | 0.       |     |     |
|                        |     |                | −   | B           | ≥   |            | −   | B       | ≥        |     |     |
ξ∈Ξ
ItisimportanttohighlighthowDefinition2differsfromthestandardapproach(e.g.,[Thomaset
al.,2015a])ondeterminingwhetherapolicyπisanimprovementoverthebaselinepolicyπ B . The
standardapproachconsidersastatisticalerrorboundthattranslatestothetest: min ρ(π,ξ)
|     |     |     |     |     |     |     |     |     |     | ξ∈Ξ | ≥   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
max ρ(π ,ξ). Theuncertaintyparametersξ onbothsidesof(2)arenotnecessarilythesame.
| ξ∈Ξ | B   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Therefore, any optimization procedure derived based on this test is more conservative than the
problem in (2). Indeed when the error function in Ξ is large, even the baseline policy (π = π )
B
1Fromnowon,forbrevity,weomittheparametersP(cid:98)ande,anduseΞtodenotethemodeluncertaintyset.
3

a 11 2
x
11
ξ
1
a 12 3
a 1 π B a 1 0 ξ(cid:63) +10/γ
ξ π(cid:63)
x 1 2 1 start x 0 x 1 π a 1
B
a 2 2 π(cid:63) a 2 1 ξ 1 10/γ
−
Figure 1: (left) A robust/uncertain MDP used in Example 4 that illustrates the sub-optimality of
deterministicpoliciesinsolvingtheoptimizationproblem(2). (right)AMarkovdecisionprocess
withsignificantuncertaintyinthebaselinepolicy.
maynotpassthistest. InSection5.1,weshowtheconditionsunderwhichthisapproachfails. Our
approachalsodiffersfromotherrelatedworkinthatweconsiderregretwithrespecttothebaseline
policy,andnottheoptimalpolicy,asconsideredin[XuandMannor,2009].
Intheremainderofthissection,wehighlightsomemajorpropertiesoftheoptimizationproblem(2).
Specifically,weshowthatitssolutionpolicymaybepurelyrandomized,wecomputeaboundonthe
performancelossofitssolutionpolicyw.r.t.π(cid:63),andwefinallyprovethatitisaNP-hardproblem.
3.1 PolicyClass
Thefollowingtheoremshowsthatweshouldsearchforthesolutionsoftheoptimizationproblem(2)
inthespaceofrandomizedpoliciesΠ .
R
Theorem3. Theoptimalsolutiontotheoptimizationproblem(2)maynotbeattainedbyadetermin-
isticpolicy. Moreover,thelossduetoconsideringdeterministicpoliciescannotbebounded,i.e.,there
existsnoconstantc Rsuchthat
∈
(cid:16) (cid:17) (cid:16) (cid:17)
max min ρ(π,ξ) ρ(π ,ξ) c max min ρ(π,ξ) ρ(π ,ξ) .
B B
π∈ΠR ξ∈Ξ − ≤ ·π∈ΠD ξ∈Ξ −
Proof. TheprooffollowsdirectlyfromExample4. Theoptimalpolicyinthisexampleisrandomized
andachievesaguaranteedimprovementζ =1/2. Thereisnodeterministicpolicythatguaranteesa
positiveimprovementoverthebaselinepolicy,whichprovesthesecondpartofthetheorem.
Example4. Considertherobust/uncertainMDPontheleftpanelofFigure1withstates x ,x
1 11
{ }⊂
,actions = a ,a ,a ,a ,anddiscountfactorγ =1. Actionsa anda areshownassolid
1 2 11 12 1 2
X A { }
black nodes. A number with no state represents a terminal state with the corresponding reward.
Therobustoutcomes ξ ,ξ correspondtotheuncertaintysetoftransitionprobabilitiesΞ. The
1 2
{ }
baseline policy π is deterministic and is denoted by double edges. It can be readily seen from
B
themonotonicityoftheBellmanoperatorthatanyimprovedpolicyπ willsatisfyπ(a x ) = 1.
12 11
|
Therefore, we will only focus on the policy at state x . The robust improvement as a function of
1
π( x )andtheuncertainties ξ ,ξ isgivenasfollows:
1 1 2
·| { }
m ξ∈ i Ξ n (cid:0) ρ(π,ξ) − ρ(π B ,ξ) (cid:1) =m ξ∈ i Ξ n (cid:32)(cid:34) π a a \ 1 ξ ξ 3 2 1 ξ 1 2 2 (cid:35) − (cid:20) π a \ 1 ξ ξ 2 1 ξ 1 2 (cid:21)(cid:33) =0.
2
Thisshowsthatnodeterministicpolicycanachieveapositiveimprovementinthisproblem. However,
arandomizedpolicyπ(a x )=π(a x )=1/2returnsthemaximumimprovementζ =1/2.
1 1 2 1
| |
Randomized policies can do better than their deterministic counterparts, because they allow for
hedgingamongvariousrealizationsoftheMDPparameters. Example4showsaproblemsuchthat
thereexistsarealizationoftheparameterswithimprovementoverthebaselinewhenanydeterministic
policyisexecuted. Howeverinthisexample,thereisnosinglerealizationofparametersthatprovides
animprovementforallthedeterministicpoliciessimultaneously. Therefore,randomizingthepolicy
guaranteesanimprovementindependentoftheparameters’choice.
4

3.2 PerformanceBound
Generally,onecannotcomputethetrulyoptimalpolicyπ(cid:63)usinganimprecisemodel. Nevertheless,it
isstillcrucialtounderstandhowerrorsinthemodeltranslatestoaperformancelossw.r.t.anoptimal
policy. Thefollowingtheorem(provedinAppendixC)providesaboundontheperformancelossof
| anysolutionπ |     | totheoptimizationproblem(2). |     |     |     |     |     |     |     |     |     |
| ------------ | --- | ---------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
S
Theorem5. Asolutionπ totheoptimizationproblem(2)issafeanditsperformancelossisbounded
S
bythefollowinginequality:
|     |     |     |     |     | (cid:26) |     |          |     |          | (cid:27) |     |
| --- | --- | --- | --- | --- | -------- | --- | -------- | --- | -------- | -------- | --- |
|     | ∆   |     |     |     | 2γR      | max | (cid:16) |     | (cid:17) |          |     |
Φ(π )= ρ(π(cid:63),P(cid:63)) ρ(π ,P(cid:63)) min e + e ,Φ(π ) ,
|     | S   |     |     | S   | (1  | γ)2 | π(cid:63) 1,u(cid:63) | π(cid:63) πB(cid:107) 1,u(cid:63) |     | B   |     |
| --- | --- | --- | --- | --- | --- | --- | --------------------- | --------------------------------- | --- | --- | --- |
|     |     |     | −   | ≤   |     |     | (cid:107) (cid:107)   | (cid:107)                         | πB  |     |     |
−
| whereu(cid:63) | andu(cid:63) |     |     |     |     |     |     |     |     |     |     |
| -------------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
arethestateoccupancydistributionsoftheoptimalandbaselinepoliciesinthe
|        | π (cid:63)   | π B                                 |     |     |     |     |     |     |     |     |     |
| ------ | ------------ | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| trueMD | P P(cid:63). | Fu r thermore,theaboveboundistight. |     |     |     |     |     |     |     |     |     |
3.3 ComputationalComplexity
Inthissection,weanalyzethecomputationalcomplexityofsolvingtheoptimizationproblem(2)
and prove that the problem is NP-hard. In particular, we proceed by showing that the following
sub-problemof(2):
|     |     |     |     |        | (cid:16) |     | (cid:17) |     |     |     |     |
| --- | --- | --- | --- | ------ | -------- | --- | -------- | --- | --- | --- | --- |
|     |     |     |     | argmin | ρ(π,ξ)   | ρ(π | ,ξ) ,    |     |     |     | (3) |
B
|     |     |     |     | ξ∈Ξ |     | −   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
forafixedπ Π ,isNP-hard. Theoptimizationproblem(3)canbeinterpretedascomputinga
R
| policythatsimultaneouslyminimizesthereturnsoftwoMDPs,whosetransitionsinducedbypolicies |     | ∈   |     |     |     |     |     |     |     |     |     |
| -------------------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
πandπ . TheproofofTheorem6isgiveninAppendixD.
B
| Theorem6. |     | Bothoptimizationproblems(2)and(3)areNP-hard. |     |     |     |     |     |     |     |     |     |
| --------- | --- | -------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Althoughtheoptimizationproblem(2)isNP-hardingeneral,butitcanbetractableincertainsettings.
OnesuchsettingiswhentheMarkovchaininducedbythebaselinepolicyisknownprecisely,asthe
| followingpropositionstates. |     |     |     | SeeAppendixEfortheproof. |     |     |     |     |     |     |     |
| --------------------------- | --- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | --- | --- |
Proposition7. Assumethatforeachx ,theerrorfunctioninducedbythebaselinepolicyis
|     | (cid:0) |     | (cid:1) =0.2 | ∈   | X   |     |     |     |     |     |     |
| --- | ------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
zero,i.e.,e x,π B (x) Then,theop tim izationproblem(2)isequivalenttothefollowingrobust
MDP(RMDP)problemandcanbesolvedinpolynomialtime:
|     |     |     |     | arg | max min | ρ(π,ξ). |     |     |     |     | (4) |
| --- | --- | --- | --- | --- | ------- | ------- | --- | --- | --- | --- | --- |
|     |     |     |     |     | π∈ΠR    | ξ∈Ξ     |     |     |     |     |     |
3.4 ApproximateAlgorithm
Solvingfortheoptimalsolutionof(2)maynotbepossibleinpractice,sincetheproblemisNPhard.
In this section, we propose a simple and practical approximate algorithm. The empirical results
ofSection5indicatethatthisalgorithmholdspromiseandalsosuggestthattheapproachmaybea
goodstartingpointforbuildingbetterapproximatealgorithmsinthefuture.
Algorithm1:ApproximateRobustBaselineRegretMinimizationAlgorithm
input :Empiricaltransitionprobabilities: P(cid:98),baselinepolicyπ ,andtheerrorfunctione
B
| output:Policyπ˜ |         | S          |           |       |            |     |     |     |     |     |     |
| --------------- | ------- | ---------- | --------- | ----- | ---------- | --- | --- | --- | --- | --- | --- |
| 1 foreachx      |         | ,a         | do        |       |            |     |     |     |     |     |     |
|                 |         | ∈X(cid:26) | ∈A        |       |            |     |     |     |     |     |     |
|                 |         | e(x,a)     | whenπ     | (x)=a |            |     |     |     |     |     |     |
|                 | e˜(x,a) |            |           | B     |            |     |     |     |     |     |     |
| 2               |         |            |           |       | (cid:54) ; |     |     |     |     |     |     |
|                 |         | ← 0        | otherwise |       |            |     |     |     |     |     |     |
end
3
|            |        |      |                   | (cid:0) (cid:0) | (cid:1) | (cid:0) | (cid:1)(cid:1) |     |     |     |     |
| ---------- | ------ | ---- | ----------------- | --------------- | ------- | ------- | -------------- | --- | --- | --- | --- |
| 4 π˜       | argmax |      | min               | ρ π,ξ           |         | ρ π ,ξ  | ;              |     |     |     |     |
|            | S ←    | π∈ΠR | ξ∈Ξ(P(cid:98),e˜) |                 | −       | B       |                |     |     |     |     |
| 5 returnπ˜ | S      |      |                   |                 |         |         |                |     |     |     |     |
Algorithm 1 contains the pseudocode of the proposed approximate method. The main idea is to
useamodifieduncertaintymodelbyassumingnoerrorintransitionprobabilitiesofthebaseline
2NotethatthisisequivalenttopreciselyknowingtheMarkovchaininducedbythebaselinepolicyP(cid:63)
πB .
5

policy. Thenitispossibletominimizetherobustbaselineregretinpolynomialtimeassuggested
by Theorem 7. Assuming no error in baseline transition probabilities is reasonable because of
twomainreasons. First,inpractice,dataisoftengeneratedbyexecutingthebaselinepolicy,and
thus,wemayhaveenoughdataforagoodapproximationofthebaseline’stransitionprobabilities:
|     | (cid:0) |     | (cid:1) P(cid:63)(cid:0) |     | (cid:1) |     |     |     |     |
| --- | ------- | --- | ------------------------ | --- | ------- | --- | --- | --- | --- |
x ,P(cid:98) x,π (x) x,π (x) . Second,transitionprobabilitiesoftenaffectbaseline
| ∀ ∈X | ·|  | B   | ≈   | ·|  | B   |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
andimprovedpoliciessimilarly, andasaresult, havelittleeffectonthedifferencebetweentheir
| returns(i.e.,theregret). |     |     | SeeSection5.1foranexampleofsuchbehavior. |     |     |     |     |     |     |
| ------------------------ | --- | --- | ---------------------------------------- | --- | --- | --- | --- | --- | --- |
4 StandardPolicyImprovementMethods
InSection3,weshowedthatfindinganexactsolutiontotheoptimizationproblem(2)iscomputa-
tionallyexpensiveandproposedanapproximatealgorithm. Inthissection,wedescribeandanalyze
two standard methods for computing safe policies and show how they can be interpreted as an
approximationofourproposedbaselineregretminimization. Duetospacelimitations,wedescribe
anothermethod,calledreward-adjustedMDP,inAppendixH,butreportitsperformanceinSection5.
4.1 SolvingtheSimulator
Thesimplestsolutionto(2)istoassumethatoursimulatorisaccurateandtosolvetherewardmaxi-
mizationproblemofanMDPwiththetransitionprobabilityP(cid:98),i.e.,π argmax ρ(π,P(cid:98)).
|     |     |     |     |     |     |     |     | sim | π∈ΠR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
∈
| Theorem8quantifiestheperformancelossoftheresultedpolicyπ |     |     |     |     |     |     |     | sim . |     |
| -------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
Theorem 8. Let π sim be an optimal policy of the reward maximization problem of an MDP with
transitionprobabilityP(cid:98). ThenunderAssumption1,theperformancelossofπ isboundedby
sim
|     |     |     |     | ∆                         |     |             | 2γR |              |     |
| --- | --- | --- | --- | ------------------------- | --- | ----------- | --- | ------------ | --- |
|     |     |     | Φ(π | )= ρ(π(cid:63),P(cid:63)) | ρ(π | ,P(cid:63)) |     | max e        | .   |
|     |     |     | sim |                           |     | sim         | (1  | γ)2(cid:107) | ∞   |
|     |     |     |     |                           | −   |             | ≤   | (cid:107)    |     |
−
The proof is available in Appendix F. Note that there is no guarantee that π is safe, and thus,
sim
deployingitmayleadtoundesirableoutcomesduetomodeluncertainties.Moreover,theperformance
guaranteeofπ sim ,reportedinTheorem8,isweakerthanthatinTheorem5duetotheL ∞ norm.
4.2 SolvingRobustMDP
Anotherstandardsolution to theproblemin(2)isbasedon solvingtheRMDPproblem(4). We
provethatthepolicyreturnedbythisalgorithmissafeandhasbetter(sharper)worst-caseguarantees
thanthesimulator-basedpolicyπ . DetailsofthisalgorithmaresummarizedinAlgorithm2. The
sim
algorithmfirstconstructsandsolvesanRMDP.Itthenreturnsthesolutionpolicyifitsworst-case
performanceovertheuncertaintysetisbetterthantherobustperformancemax ρ(π ,ξ),andit
|                           |     |     |     |             |     |     |     |     | ξ∈Ξ B |
| ------------------------- | --- | --- | --- | ----------- | --- | --- | --- | --- | ----- |
| returnsthebaselinepolicyπ |     |     | B   | ,otherwise. |     |     |     |     |       |
Algorithm2:RMDP-basedAlgorithm
| input | :SimulatedMDPP(cid:98),baselinepolicyπ |     |     |     | B   | ,andtheerrorfunctione |     |     |     |
| ----- | -------------------------------------- | --- | --- | --- | --- | --------------------- | --- | --- | --- |
output:Policyπ
|     |        | R     |                  | (cid:0) | (cid:1) |     |     |     |     |
| --- | ------ | ----- | ---------------- | ------- | ------- | --- | --- | --- | --- |
| 1 π | argmax |       | m in             | ρ       | π,ξ ;   |     |     |     |     |
|     | 0 ←    | π∈ ΠR | ξ∈Ξ(P(cid:98),e) |         |         |     |     |     |     |
(cid:0) (cid:1)
| 2 ifmin |                  | ρ π | ,ξ >max | ρ(π | ,ξ)then | returnπ | elsereturnπ |     | ;   |
| ------- | ---------------- | --- | ------- | --- | ------- | ------- | ----------- | --- | --- |
|         | ξ∈Ξ(P(cid:98),e) |     | 0       | ξ∈Ξ | B       |         | 0           |     | B   |
Algorithm2makesuseofthefollowingapproximationtothesolutionof(2):
|     |     |         | (cid:16) |     | (cid:17) |               |     |        |      |
| --- | --- | ------- | -------- | --- | -------- | ------------- | --- | ------ | ---- |
|     |     | max min | ρ(π,ξ)   | ρ(π | ,ξ)      | max minρ(π,ξ) |     | maxρ(π | ,ξ), |
|     |     |         |          | −   | B ≥π∈ΠR  |               |     | −      | B    |
|     |     | π∈ΠR    | ξ∈Ξ      |     |          | ξ∈Ξ           |     | ξ∈Ξ    |      |
andguaranteessafetybydesigningπsuchthattheRHSofthisinequalityisalwaysnon-negative.
Theperformanceboundofπ isidenticaltothatinTheorem5andisstatedandprovedinTheorem12
R
in Appendix G. Although the worst-case bounds are the same, we show in Section 5.1 that the
| performancelossofπ |     |     | maybeworsethanthatofπ |     |     | byanarbitrarilylargemargin. |     |     |     |
| ------------------ | --- | --- | --------------------- | --- | --- | --------------------------- | --- | --- | --- |
|                    |     |     | R                     |     |     | S                           |     |     |     |
6

ItisimportanttodiscussthedifferencebetweenAlgorithms1and2. AlthoughbothsolveanRMDP,
theyusedifferentuncertaintysetsΞ. TheuncertaintysetusedinAlgorithm2isthetrueerrorfunction
inbuildingthesimulator,whiletheuncertaintysetusedinAlgorithm1assumesthattheerrorfunction
iszeroforalltheactionssuggestedbythebaselinepolicy. Asaresult,bothalgorithmsapproximately
solve(2)butapproximatetheproblemindifferentways.
5 ExperimentalEvaluation
Inthissection,weexperimentallyevaluatethebenefitsofminimizingtherobustbaselineregret. First,
wedemonstratethatsolvingtheproblemin(2)mayoutperformtheregularrobustformulationbyan
arbitrarilylargemargin. Then,intheremainderofthesection,wecomparethesolutionqualityof
Algorithm1withsimplermethodsinmorecomplexandrealisticexperimentaldomains. Thepurpose
ofourexperimentsistoshowhowsolutionqualitydependsonthedegreeofmodeluncertainties.
5.1 AnIllustrativeExample
ConsidertheexampledepictedontherightpanelofFigure1. Whitenodesrepresentstatesandblack
nodesrepresentstate-actionpairs. Labelsontheedgesoriginatedfromstatesindicatethepolicy
accordingtowhichtheactionistaken;labelsontheedgesoriginatedfromactionsdenotetherewards
and, ifnecessary, thenameoftheuncertaintyrealization. Thebaselinepolicyisπ , theoptimal
B
policyisπ(cid:63),andthediscountfactorisγ (0,1).
∈
Thisexamplerepresentsasettinginwhichthelevelofuncertaintyvariessignificantlyacrossthe
individualstates: thetransitionmodelispreciseinstatex anduncertaininstatex . Thebaseline
0 1
policyπ takesasuboptimalactioninstatex andtheoptimalactionintheuncertainstatex . To
B 0 1
preventbeingoverlyconservativeincomputingasafepolicy,oneneedstoconsiderthattherealization
ofuncertaintyinx influencesboththebaselineandimprovedpolicies.
1
UsingtheplainrobustoptimizationformulationinAlgorithm2,eventheoptimalpolicyπ(cid:63) isnot
consideredsafeinthisexample. Inparticular,therobustreturnofπ(cid:63)ismin ρ(π(cid:63),ξ)= 9,while
ξ
−
theoptimisticreturnofπ ismax ρ(π ,ξ)=+10. Ontheotherhand,solving(2)willreturnthe
B ξ B
optimalpolicysince: min ρ(π(cid:63),ξ) ρ(π ,ξ)=11 10= 9 ( 10)=1. Eventheheuristic
ξ B
− − − − −
methodofSection3.4willreturntheoptimalpolicy. Notethatsincethereward-adjustedformulation
(seeitsdescriptioninAppendixH)isevenmoreconservativethantherobustformulation,itwillalso
failtoimproveonthebaselinepolicy.
5.2 GridProblem
Inthissection,weuseasimplegridproblemtocomparethesolutionqualityofAlgorithm1with
simplermethods. Thegridproblemismotivatedbymodelingcustomerinteractionswithanonline
system. Statesintheproblemrepresentatwodimensionalgrid. Columnscapturestatesofinteraction
withthewebsiteandrowscapturecustomerstatessuchasoverallsatisfaction. Actionscanmove
customersalongeitherdimensionwithsomeprobabilityoffailure. Amoredetaileddescriptionof
thisdomainisprovidedinSectionI.1.
Ourgoalistoevaluatehowthesolutionqualityofvariousmethodsdependsonthemagnitudeofthe
modelerrore. Themodelisconstructedfromsamples,andthus,itsmagnitudeoferrordependson
thenumberofsamplesusedtobuildit. Weuseauniformrandompolicytogathersamples. Model
errorfunctioneisthenconstructedfromthissimulateddatausingboundsinSectionB.Thebaseline
policyisconstructed tobeoptimalwhenignoringtherowpartofstate; seeSectionI.1formore
details.
Allmethodsarecomparedintermsoftheimprovementpercentageintotalreturnoverthebaseline
policy. Figure 2 depicts the results as a function of the number of transition samples used in
constructingtheuncertainmodelandrepresentsthemeanof40runs.Methodsusedinthecomparison
areasfollows: 1)EXPrepresentssolvingthenominalmodelasdescribedinSection4.1,2)RWA
representthereward-adjustedformulationinAlgorithm3ofAppendixH,3)ROBrepresentsthe
robustmethodinAlgorithm2,and4)RBCrepresentsourapproximatesolutionofAlgorithm1.
Figure2showsthatAlgorithm1notonlyreliablycomputespoliciesthataresafe,butalsosignificantly
improvesonthequalityofthebaselinepolicywhenthemodelerrorislarge. Whenthenumberof
7

40
30
20
10
0
10 −
20 − 0 500 1000 1500 2000 2500 3000
NumberofSamples
)%(enilesaBrevotnemevorpmI
0.15
EXP
0.10
RWA
ROB 0.05
RBC
0.00
0.05
−
0.10
−
0.15 −
0.20
− 1000 1500 2000 2500 3000 3500 4000 4500 5000 5500
Numberofsamples
)%(enilesabrevotnemevorpmI
EXP
ROB
RBC
Figure2: Improvementinreturnoverthebaselinepolicyin: (left)thegridproblemand(right)the
energyarbitrageproblem. Thedashedlineshowsthereturnoftheoptimalpolicy.
samplesissmall,Algorithm1issignificantlybetterthanothermethodsbyrelyingonthebaseline
policyinstateswithalargemodelerrorandonlytakingimprovingactionswhenthemodelerroris
small. NotethatEXPcanbesignificantlyworsethanthebaselinepolicy,especiallywhenthenumber
ofsamplesissmall.
5.3 EnergyArbitrage
Inthissection,wecomparemodel-basedpolicyimprovementmethodsusingamorecomplexdomain.
Theproblemistodetermineanenergyarbitragepolicyingivenlimitedenergystorage(abattery)
andstochasticprices. Ateachtimeperiod,thedecision-makerobservestheavailablebatterycharge
andaMarkovstateofenergyprice,anddecidesontheamountofenergytopurchaseortosell.
Thesetofstatesintheenergyarbitrageproblemconsistsofthreecomponents: currentstateofcharge,
currentcapacity,andaMarkovstaterepresentingprice;theactionsrepresenttheamountofenergy
purchased or sold; the rewards indicate profit/loss in the transactions. We discretize the state of
chargeandactionsetsto10separatelevels. Theproblemisbasedonthedomainfrom[Petrikand
Wu,2015],whosedescriptionisdetailedinAppendixI.2.
Energyarbitrageisagoodfitformodel-basedapproachesbecauseitcombinesknownandunknown
dynamics. Physicsofbatterycharginganddischargingcanbemodeledwithhighconfidence,while
theevolutionofenergypricesisuncertain. Asaresult, usinganexplicitbatterymodel, theonly
uncertaintyisintransitionprobabilitiesbetweenthe10statesofthepriceprocessinsteadoftheentire
1000state-actionpairs. Thissignificantlyreducesthenumberofsamplesneeded.
Asinthepreviousexperiments,weestimatetheuncertaintymodelinadata-drivenmanner. Notice
thattheinherentuncertaintyisonlyinpricetransitionsandisindependentofthepolicyused(which
controlsthestoragedynamics). Heretheuncertaintysetoftransitionprobabilitiesisestimatedusing
themethodinAppendixA,buttheuncertaintysetisonlyanon-singletonw.r.t.pricestates. Figure2
showsthepercentageimprovementonthebaselinepolicyaveragedover5runs. Weclearlyobserve
thattheheuristicRBCmethod,describedinSection3.4,effectivelyinterleavesthebaselinepolicy(in
stateswithhighlevelofuncertainty)andanimprovedpolicy(instateswithlowlevelofuncertainty),
andresultsinthebestperformanceinmostcases. SolvingarobustMDPwithnobaselinepolicy
performedsimilarlytodirectlysolvingthesimulator.
6 Conclusion
In this paper, we study the model-based approach to the fundamental problem of learning safe
policiesgivenabatchofdata. Apolicyisconsideredsafe,ifitisguaranteedtohaveanimproved
performanceoverabaselinepolicy. Solvingtheproblemofsafetyinsequentialdecision-makingcan
immenselyincreasetheapplicabilityoftheexistingtechnologytoreal-worldproblems. Weshow
thatthestandardrobustformulationmaybeoverlyconservativeandformulateabetterapproach
thatinterleavesanimprovedpolicywiththebaselinepolicy,basedontheerrorateachstate. We
proposeandanalyzeanoptimizationproblembasedonthisidea(see(2))andprovethatsolvingitis
NP-hard. Furthermore,weproposeseveralapproximatesolutionsandexperimentallyevaluatedtheir
performance.
8

References
A. Ahmed and P Varakantham. Regret based Robust Solutions for Uncertain Markov Decision
Processes. Advancesinneuralinformationprocessingsystems,pages1–9,2013.
T. Hansen, P. Miltersen, and U. Zwick. Strategy iteration is strongly polynomial for 2-player
turn-based stochasticgames with a constantdiscount factor. Journal of the ACM, 60(1):1–16,
2013.
G.Iyengar. Robustdynamicprogramming. MathematicsofOperationsResearch,30(2):257–280,
2005.
S.KakadeandJ.Langford. Approximatelyoptimalapproximatereinforcementlearning. InProceed-
ingsofthe19thInternationalConferenceonMachineLearning,pages267–274,2002.
Y.LeTallec. Robust,Risk-Sensitive,andData-drivenControlofMarkovDecisionProcesses. PhD
thesis,MIT,2007.
A.NilimandL.ElGhaoui. RobustcontrolofMarkovdecisionprocesseswithuncertaintransition
matrices. OperationsResearch,53(5):780–798,2005.
M.PetrikandD.Subramanian. RAAM:Thebenefitsofrobustnessinapproximatingaggregated
MDPsinreinforcementlearning. InNeuralInformationProcessingSystems,2014.
M.PetrikandX.Wu. OptimalThresholdControlforEnergyArbitragewithDegradableBattery
Storage. InUncertaintyinArtificialIntelligence,pages692–701,2015.
M. Pirotta, M. Restelli, and D. Calandriello. Safe Policy Iteration. In Proceedings of the 30th
InternationalConferenceonMachineLearning,2013.
P. Thomas, G. Teocharous, and M. Ghavamzadeh. High Confidence Policy Improvement. In
InternationalConferenceonMachineLearning,pages2380–2388,2015.
P. Thomas, G. Theocharous, and M. Ghavamzadeh. High confidence off-policy evaluation. In
ProceedingsoftheTwenty-NinthConferenceonArtificialIntelligence,2015.
T. Weissman, E. Ordentlich, G. Seroussi, S. Verdu, and M. Weinberger. Inequalities for the L
1
deviationoftheempiricaldistribution. Hewlett-PackardLabs,Tech.Rep,2003.
W. Wiesemann, D. Kuhn, and B. Rustem. Robust Markov decision processes. Mathematics of
OperationsResearch,38(1):153–183,2013.
H.XuandS.Mannor. ParametricregretinuncertainMarkovdecisionprocesses. Proceedingsofthe
IEEEConferenceonDecisionandControl,pages3606–3613,2009.
9