JOURNALOFTHEOPERATIONALRESEARCHSOCIETY
https://doi.org/10.1080/01605682.2023.2189002
ORIGINAL ARTICLE
Using infinite server queues with partial information for occupancy
prediction
Nikki Sonenberga , Victoria Volodinab, Peter G. Challenorb,c and Jim Q. Smithc,d
aUniversityof Bristol,Bristol,UK;bUniversity ofExeter, Exeter,UK;cThe Alan TuringInstitute, London, UK;dUniversity of Warwick,
Coventry, UK
ABSTRACT ARTICLEHISTORY
Motivated by demand prediction for the custodial prison population in England and Wales, Received9November2021
this paper describes an approach to the study of service systems using infinite server Accepted25February2023
queues, where the system has non-empty initial state and the elapsed time of individuals
KEYWORDS
initially present is not known. By separating the population into initial content and new
Queuing;decisionsupport
arrivals, we can apply several techniques either separately or jointly to those sub-popula-
systems;government;
tions, to enable both short-term queue length predictions and longer-term considerations
healthservices
such as managing congestionandanalysing theimpactof potentialinterventions.The focus
in the paper is the transient behaviour of the M t =G=1 queue with a non-homogeneous
Poisson arrival process and our analysis considers various possible simplifications, including
approximation. We illustrate the approach in that domain using publicly available data in a
Bayesianframeworktoperformmodelinference.
1. Introduction parole guidelines and the use of community service
arrangements. This intent to support policy makers
This work is motivated by the problem of predicting
leads to a focus on the strategic level of decision sup-
short and longer-term implications of policy changes
port (Grieco et al., 2021; Hulshof et al., 2012), and to
on the custodial elements of the prison system in
some considerations on the development of models
England and Wales. The model described here was
expressed in terms that are interpretable by policy mak-
developed following consultation with the Ministry of
ers and can enable “what if?” studies, including quanti-
Justice (MoJ) to add to their methods of forecasting the
fication of the impact of prospective policy change
prison population, to help analyse the implications of
(Bravo et al., 2019; Dong & Perry, 2020; Kegel et al.,
changing external factors accounting for the prison
2017; Petris et al., 2009; Tuominen et al., 2022).
population such as government guidelines and sentenc-
The value of decision support tools that can analyse
ing policies, and to consider the uncertainty involved in
the impact of interventions linked to policy change has
the model and its predictions.
been demonstrated in care pathways in health services
The nature of the prison system is such that arrivals
(Demir & Southern, 2017). While modelling flows
can’t be turned away, hence infinite server queueing
through a prison system has not been widely studied,
models are directly applicable as they support the
there has been some work using queueing models to
assumption of no queueing delay for service. While
study the relationship between policy changes and
such models have been widely used in modelling ser-
prison occupancy. For example, Usta and Wein (2015)
vice systems, including call centres (Ibrahim et al., used a queueing network model of the jail system and
2016), hospital staffing (Pender, 2016), software reliabil- a simulation approach to study the optimal mix of pre-
ity (Huang & Huang, 2008) and insurance claims trial release and forms of sentencing to minimise the
(Cheung et al., 2019), the assumptions relevant to our amount of recidivism, subject to constraints on the
scenario lead us to consider some less well-known available prison occupancy; and Master et al. (2018)
results from the queueing systems literature and discuss used a M=M=c=c queueing system to assess perform-
how they can be useful in this setting. ance of alternative pretrial release policies, and of sen-
In this domain, matters of capacity management tences with a split of custodial and supervised
and overcrowding at individual institutions have to be outcomes.
handled by adjustments involving medium term sys- Using public data, we study a single phase of a
tem-wide considerations such as sentencing patterns, prisoner’s journey through the prison system, as it
CONTACTNikkiSonenberg nikki.sonenberg@bristol.ac.uk UniversityofBristol,Bristol,UK.
(cid:1)2023TheAuthor(s).PublishedbyInformaUKLimited,tradingasTaylor&FrancisGroup
This is an Open Access article distributed under the terms of the Creative Commons Attribution License (http://creativecommons.org/licenses/by/4.0/), which permits
unrestricteduse,distribution,andreproductioninanymedium,providedtheoriginalworkisproperlycited.Thetermsonwhichthisarticlehasbeenpublishedallow
thepostingoftheAcceptedManuscriptinarepositorybytheauthor(s)orwiththeirconsent.

2 N.SONENBERGETAL.
is well out of scope to model the full system. Our Another key choice in formulating a queueing the-
analysis is both informed by, and limited by, the ory model is the assumptions regarding service time.
availability of service system data: the size of the The available data suggest a heavy tailed service time
prison population is collected and recorded on a (Ministry of Justice, 2020b). Hence, we are led to the
monthly basis, but the time served and the remaining M t =G=1 model as it is well recognised that there is
length of stay (service times) of those individuals are an effect on the performance of the queue of the tail of
not. Indeed for custodial sentence admissions, even the distribution as it becomes less exponential
within offence types (the 12 main offence groups are (Goldberg & Whitt, 2008).
listed in Table 1), sentence lengths differ, and there is To employ our model as a prediction tool, we must
a difference between a court imposed sentence length also consider the uncertainty involved as we are consid-
and the actual service time, so the model cannot ering behaviour beyond the sample of the original data
set used to estimate the model parameters (Gans et al.,
assume remaining service times for those individuals
2003). Incorporating parameter uncertainty as part of
present at a given time, even if their formal sentence
model inference is an important step to avoid overcon-
lengths are known. This contrasts with, for example,
fidence in our results (Aktekin & Soyer, 2011). We
work on bed demand in an intensive care unit that
consider parameter uncertainty involved in the predic-
considered existing patients as well as arrivals, but
tion of the system size using estimates from aggregate
could use knowledge of the length of stay of existing
historical data. Techniques typically rely on summary
patients (Pagel et al., 2017).
observable data such as queue lengths, visit counts and
Queueing model analyses typically assume the sys-
response times, but perform inference in different ways
tem begins in an empty state (Li et al., 2019) and then,
(Spinner et al., 2015). A common approach is by
assuming a Poisson arrival process, the well-known
Jongbloed and Koole (2001) using a Poisson mixture
results of Eick et al. (1993) mean that the queue length
model and a recent survey on forecasting of the arrival
exhibits a Poisson distribution with a mean derivable
process is by Ibrahim et al. (2016). We employ a
from properties of the service time distribution. The
Bayesian framework to perform model inference and
scenario motivating the work in this paper involves the
prediction (Aktekin & Soyer, 2011; Xie et al., 2014).
less well-studied situation where there are n>0 indi-
The Bayesian framework allows us to incorporate
viduals initially present and where the elapsed time at
expert knowledge about the system into prior distribu-
t¼0 of each individual is not known (Goldberg &
tions of model parameters, which is particularly import-
Whitt, 2008; Korhan Aras et al., 2017; Weber, 2005). In
ant since we have limited historical data available to us
this case, the departure process is no longer Poisson,
(O’Hagan, 1998).
but the queue dynamics can be analysed as a combin-
In summary, we study the transient behaviour of the
ation involving those already in service at t¼0 and time-varying infinite server queue, M=G=1, fed by a
t
those who subsequently arrive, and the departure pro-
non-homogeneous Poisson arrival process whose occu-
cess is the superposition of a binomial and a Poisson
pancy is observed at discrete points in time, but the
process (Weber, 2005). This separation into initial con-
time in service to that point is not known. The contri-
tent and new input allow these sub-populations to be
butions of this paper are: (i) the novel synthesis of
analysed jointly or separately.
results from several authors about transient and station-
As pointed out by Pagel et al. (2017), in contrast ary behaviour of the M=G=1 queue; and (ii) applica-
t
to much research involving applications of queueing
tion of the approach, using Bayesian inference, to the
systems that rely on steady state distributions, when real-world domain of prison occupancy—a domain that
considering the use of models for informing short
has not been well-studied in the literature.
term consequences associated with operational deci- The structure of this paper is as follows: in
sion making, results involving transient distributions Section 2 we describe the motivating application;
of queueing systems become relevant. Section 3 outlines relevant results from the literature
As highlighted in a recent review of major health- for analysing an observed M=G=1 queue; Section
t
care applications of infinite server queuing models 4 presents a Bayesian framework for the estimation
(Worthington et al., 2020), time-inhomogeneous infin- of the model parameters using domain data to illus-
ite server models have been used both for predictive trate the use of the model to both short-term and
modelling (e.g., ward capacity planning (Bekker & de longer-term predictions, and includes a discussion
Bruin, 2010)) and for investigating the impact of policy of the mathematical assumptions of the model. In
changes (e.g., the introduction of specialised treatment Section 5 we provide concluding remarks, with
centres for specified illnesses (Utley et al., 2008)). Our comments comparing the presented queueing theor-
ambition to support the analysis of both short and lon- etic approach with time-series based estimation
ger-term policy change means we also consider time- methods. The Appendices contain further informa-
varying arrivals. tion about the prison system (Appendix A), use of

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 3
the theory (Appendix B), and some examples of
how analysis with our model compares with using a
time-series based ARIMA model (Appendix C).
2. Motivating application: Prison occupancy
The study in this paper was produced following
consultation with the Ministry of Justice (MoJ). We
briefly describe the custodial elements of the prison Figure 1. Phases of the prison system.
system, that is, those that require accommodation,
with more details in Appendix A. Data on the
prison population is collected and managed by MoJ community. A broader view of the prison system
and the HM Prison and Probation Service and its constraints would include, for example, the
(HMPPS). Statistics are regularly released as well as number of offenders on probation, staffing resources
projections of the prison population (Ministry of required for supervision, demands on the courts
Justice, 2018). and parole hearing frequencies (Crowhurst &
Attributes of the application domain that guided Harwich, 2016; Ministry of Justice, 2016, 2018).
our modelling choices include: a large system of
multiclass arrivals with a high offered load, no aban- 3. An observed M t =G=‘ queue
donments, input parameters that are subject to
Motivated by obtaining a prediction of the popula-
change and operation over a long time scale.
tion given partial information, we describe results
Further, the domain data suggests the use of a non-
applicable to an infinite server system with Poisson
exponential service time distribution and that a sta-
arrivals and general service times observed at time
tionarity assumption is reasonable over short time
s>0, under the assumption that we have no infor-
frames, which allowed us to take advantage that sev-
mation on when the n individuals present at this
eral questions of interest have more tractable solu-
time each began their service, namely an observed
tions under the assumptions of a stationary model.
M=G=1 queue. We define the infinite server queue
Factors such as the conviction rate (the propor- t
in Section 3.1 and then present results for the con-
tion of those arriving to court that are convicted
ditional distribution for the observed queue in
and sentenced) and the custody rate (the proportion
Section 3.2. As the n individuals initially observed at
of those sentenced that are given custodial senten-
time s complete service, this sub-population will go
ces) influence the sentenced population. Hence the
to zero as t !1: Arrivals after time s will occur
size and composition of the prison population is
according to the Poisson dynamics described in
subject to policy and legislation changes, for
Section 3.1. These results are used in our empirical
example, changes in Home Office (government
study in Section 4.
department) resources that can affect charge rates
and modifications to the sentencing guidelines
3.1. The M =G=‘ queue
(MoJ, 2019). Patterns in the published data illustrate t
how policy and legislative changes have had subse- The M=G=1 queue is a service system in which
t
quent impacts on prison occupancy. Hence, from a
individuals arrive according to a non-homogeneous
policy maker’s perspective, being able to adjust Poisson process with rate function kðtÞ, for (cid:2)1<
model parameters to allow, for example, for a more t <1 and where the service times are independent
serious mix of offence groups coming before the
and identically distributed (i.i.d.) and independent
courts reflects the importance of reviewing model
of the arrival process (Eick et al., 1993). Let S be the
parameters over time.
service time and denote by G its cumulative distri-
Of course, describing the dynamics of the prison
bution function (cdf) and g its density. Assume
system is beyond the scope of this paper, but from a E½S(cid:3)<1, kðtÞ is bounded and integrable and define
modelling perspective it requires only some reason- the associated random variable S , the stationary
e
able assumptions to treat the flow of prisoners as an excess of the service time, with cdf G ðtÞ¼PðS (cid:4)tÞ
e e
M t =G=1 queue (Schwarz et al., 2016). Figure 1 dis- for t (cid:5)0,
plays our model of a simplified prisoner journey ð
1 t
with the prison population divided into three main G ðtÞ¼ GcðuÞdu, (1)
e E½S(cid:3)
holding phases (displayed percentages are as of June 0
2019) (MoJ, 2019): (i) on remand (11%), (ii) sen- where GcðuÞ¼1(cid:2)GðuÞ:
tenced prisoners (79%) and (iii) on recall (9%). Let Q(t) represent the number of busy servers at
Prisoners within the licence phase are in the time t and let mðtÞ¼E½QðtÞ(cid:3):

4 N.SONENBERGETAL.
Theorem 3.1. (Eick et al., 1993, Theorem 1) For an stochastic process f(t) cut at an observation time s,
M t =G=1 queue that was initially empty at t ¼ – 1, define the past process ^ fðtÞ¼fðtÞ if t <s and
for each t, Q( " t) has a Pois # son distribution with mean ^ fðtÞ¼0 if t (cid:5)s, and define the future process as
ð t (cid:2) fðtÞ¼0, if t <s and (cid:2) fðtÞ¼fðtÞ if t (cid:5)s: The past
mðtÞ¼E kðuÞdu ¼E½kðt(cid:2)S e Þ(cid:3)E½S(cid:3): (2) process can be thought of as an M=G=1 process in
t
t(cid:2)S which arrivals are terminated at time s, so we are
The departure process is a Poisson process with able to draw on results by Goldberg and Whitt
time dependent rate function k(cid:2)ðtÞ, where (2008) who, motivated by a model of a two-stage
k(cid:2)ðtÞ¼E½kðt(cid:2)SÞ(cid:3): (3) item inspection process, studied the distribution of
the last departure time from a queue of a terminat-
For each t, Q(t) is independent of the departure ing arrival process.
process in the interval ð(cid:2)1,t(cid:3): For the analysis of the observed queue, we separ-
ate the contributions of the sub-populations of those
The impact of the service time beyond its mean
observed at time s and those arriving later. It is use-
can be seen from E½S (cid:3)¼1E½S(cid:3)ðc2þ1Þ where c2 ¼
e 2 s s ful to consider the regions describing arrival and
VarðSÞ=E½S(cid:3)2 is the squared coefficient of vari-
service pairs as depicted in Figure 2, where for each
ation (SCV).
individual arriving to the system, a point is placed
For kðtÞ¼k, the approach to the steady state is
at (u, v), with the u-axis recording arrival times and
given by
v-axis recording service times. For example, Region
mðtÞ¼kG ðtÞE½S(cid:3), (4) (1) corresponds to individuals arriving and depart-
e
ing by s, and the region A ¼fðu,vÞju(cid:4)
where the steady state has the insensitivity property, ð2[3Þ
as mð1Þ¼kE½S(cid:3): Similarly, the transient behaviour s,uþv(cid:5)sg corresponds to individuals arriving on
or before time s. Denote by N(A) the number of
of a stationary model that has been terminated, that
is, for t<0, kðtÞ¼k and zero otherwise, is mðtÞ¼ arrival-service pairs in a region A. As per Theorem
kGcðtÞE½S(cid:3): 3.1, the Poisson arrivals and general service times
e generate a Poisson process on the plane with the
In an empty system, the approach to steady state
intensity of a point occurring at (u, v) being
is seen from Equation (4). For a non-empty system
observed at time s, we note a result by Mandjes and ðkðuÞ,gðvÞÞ: As independent splitting of Poisson
processes results in Poisson processes, the numbers
Uraniewski (2011) who analysed the approach to
of points in two disjoint regions are independent
steady state identifying a function that behaves as
Poisson random variables. For example, consider
the difference between the transient and stationary
A ¼fðu,vÞju(cid:4)s,uþv(cid:5)sþdg, corresponding
distributions in the limit, and of relevance in the ð3Þ
to individuals arriving by s and present at sþd:
following Section 3.2.
Then the proportion of individuals present at time s
Example 3.2. We use the Pareto distribution as it whose remaining service time from that point is at
exhibits the heavy tailed non-exponential survival least d, is clearly NðA Þ=NðA Þ: This geometric
ð3Þ ð2[3Þ
times observed in the prison domain, and we draw
depiction is captured in the following result.
upon this later. For G(cid:6)Paðh,aÞ with shift param-
eter h>0 and shape parameter a>0, for x (cid:5)0, Theorem 3.3. (Goldberg & Whitt, 2008, Theorem
GcðxÞ¼ha ðxþhÞ(cid:2)a:
The high variability of G is
2.1) Conditional on there being n individuals in the sys-
tem at time s, the remaining service times are i.i.d.,
indicated by the fact that the tail decays as a
power instead of exponentially. For a>1, E½S(cid:3)¼
each distributed as a random variable Xs with ccdf
hða(cid:2)1Þ(cid:2)1, otherwise if a(cid:4)1 then S has infinite
mean and GcðxÞ is not a directly integrable function.
For a>2, Var½S(cid:3)¼h2aða(cid:2)1Þ(cid:2)2ða(cid:2)2Þ(cid:2)1, for 1<
a(cid:4)2 the variance is infinite, and for a otherwise
the variance is undefined. For a>1, GcðxÞ¼
e
ha(cid:2)1ðxþhÞ1(cid:2)a: If a>2 then the SCV is c2 ¼
s
aða(cid:2)2Þ(cid:2)1, then E½S (cid:3)¼hða(cid:2)2Þ(cid:2)1:
e
3.2. Conditional distribution
Denote by s the observation time, by sþd the
prediction time, and define the vector of the past
arrival intensity, ^k ¼fkðtÞ:0(cid:4)t (cid:4)sg: For a Figure 2. Regions describing arrival and service pairs (u, v).

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 5
ð
Gc
s
ðxÞ¼PðXs >xÞ¼
(cid:2)
1
s (cid:2)
s
1
kðuÞGcðsþx(cid:2)uÞdu: w
an
it
d
h m
va
e
r
a
i
n
an
E
ce
½Qð
V
s
a
þ
r½
d
Q
Þ
ð
jQ
sþ
ðsÞ
dÞ
¼
jQ
n
ð
(cid:3)
s
¼
Þ¼
np
n
s
Þ
ð
(cid:3)
d
¼
Þþ
np
m(cid:2)
sð
ð
d
s
Þ
þ
ð1
d
(cid:2)
Þ,
(5)
psðdÞÞþ m(cid:2)ðsþdÞ:
where m ð ean (cid:2) s is given by ð The departure process of the observed M t =G=1
s 1 queue at time sþd will be the superposition of
(cid:2) s ¼ kðuÞGcðs(cid:2)uÞdu¼ kðs(cid:2)uÞGcðuÞdu: a Poisson process with intensity k(cid:2)ðsþdÞ¼
(cid:2)1 0 Ð
(6)
dkðsþd(cid:2)uÞgðuÞdu
and a binomial process with
0
It directly follows that if kðtÞ¼k for t (cid:5)0, and
parameters n and 1(cid:2)psðdÞ (Weber, 2005). A conse-
quence of which is that the Poisson-in-Poisson-out
kðtÞ¼0 for t<0, then (cid:2) s ¼kE½S(cid:3)G e ðsÞ and feature of the unobserved M=G=1 system does not
t
GcðxÞ¼ G e ðsþxÞ(cid:2)G e ðxÞ : (7) hold.
s G e ðsÞ Under a high load, the binomial process will be
the superposition of several point processes and will
The above result provides an expression for the
be approximately Poisson: for large n,
remaining service time distribution in Equation (5),
(cid:4) (cid:5)
which is required to calculate the conditional distri- P Q ~ ðsþdÞ¼yjQ ~ ðsÞ¼n
bution in the following result. (cid:4) (cid:5)
¼P PoðnpsðdÞþm(cid:2)ðsþdÞÞ¼y : (11)
Theorem 3.4. (Weber, 2005, Theorem 6) The random
variable QðsþdjsÞ with QðsÞ¼n can be expressed as Thus considering the system began with an initial
(cid:2) (cid:3)
population drawn from a Poisson distribution with
QðsþdjsÞ¼Bi n,psðdÞ þPoðm(cid:2)ðsþdÞÞ, (8)
meannandweemploythisapproximationinSection4.
where
(cid:4) (cid:5)
m(cid:2)ðsþdÞ¼E (cid:2)kðsþd(cid:2)S Þ E½S(cid:3) 3.2.1. Last departure time
e
ð The behaviour of the decay of the initial population
d ^
¼ kðsþd(cid:2)uÞGcðuÞdu, (9) QðtÞ can be described by results of Goldberg and
0 Whitt (2008). Suppose n individuals are observed at
where psðdÞ¼Gc
s
ðdÞ is given in Equation (5), and time s and consider the time of the last departure.
Poð(cid:7)Þ and Bið(cid:7),(cid:7)Þ are the Poisson and Binomial ran- Define M ¼maxfX1,:::,Xng, where each Xi is dis-
n s s s
dom variables, respectively. tributed according to Equation (5), then P½M (cid:4)x(cid:3)¼
n
The process QðsþdÞ can be written as Qðsþ
GsðxÞn: Now consider the case where the arrival pro-
cess is terminated at time c, but where an observation
dÞ¼Q ^ ðsþdÞþQ (cid:2) ðsþdÞ, where Q ^ ðtÞ has arrival
is not made. Following Goldberg and Whitt (2008), let
rate
^kðtÞ
and Q
(cid:2)
ðtÞ has arrival rate
(cid:2)kðtÞ:
As con-
D be the last departure time and define T ¼
structed above, QðsþdjsÞ will be the number of ðD(cid:2)cÞþ, the remaining time after c until the last
points in regions ð3[5Þ of Figure 2. NðA Þ has
ð5Þ departure. To determine the distribution of T, let N ¼
Poisson distribution with mean given in Theorem 3.1
and the result for Q (cid:2) ðsþdjsÞ is given by Equation (9). h N a c vi b n e g m a e r a a n nd (cid:2) o c m , th v e a n ria T b d le dM w N ith : a Poisson distribution
The distribution of NðA Þ is binomial with n trials
ð3Þ For any random variable Y with continuous cdf,
and parameter psðdÞ given in Equation (5). let its quantile function be q (cid:8)q ðxÞ such that the
Y Y
Depending on the size of d relative to s, either number P½T (cid:4)q ðxÞ(cid:3)¼x: Write fðxÞ(cid:6)gðxÞ as
Y
existing or new arrivals can dominate the predic- x !1 when fðxÞ=gðxÞ!1 as x !1:
tion. The calculations can reveal the contribution of
Theorem 3.6. (Goldberg & Whitt, 2008, Theorem
each component to future demand requirements.
2.2) For any x>0,
For some quantities of interest the two sub-proc-
esses QðtÞ¼ðQ ^ ðtÞ,Q (cid:2) ðtÞÞ, from the expression in P½T (cid:4)x(cid:3)¼e(cid:2)(cid:2) tGc cðxÞ: (12)
Equation (8) can be studied separately. The results
extend easily to multiple classes, i, fQðsÞ¼ng as
Then as x !1, P½T >x(cid:3)(cid:6)(cid:2) cGc
c
ðxÞ, and for
i i e(cid:2)(cid:2) c <x <1,
each class is treated independently. !
logð1=xÞ
Proposition 3.5. The conditional distribution is q ðxÞ¼q 1(cid:2) : (13)
(cid:4) (cid:5) T Xc (cid:2)
c
P QðsþdÞ¼yjQðsÞ¼n
The moments of which can be calculated by
miXnfn,yg (cid:4) (cid:2) (cid:3) (cid:5) Ð
¼ P Bi n,psðdÞ ¼k (10) E½Tk(cid:3)¼ 0 1 kxk(cid:2)1E½T >x(cid:3)dx:
(cid:4) k¼0 (cid:5) Example 3.7. For G(cid:6)Paðh,a), and with kðtÞ¼k
P Poðm(cid:2)ðsþdÞÞ¼y(cid:2)k , for t 2ð(cid:2)1,s(cid:3),

6 N.SONENBERGETAL.
(cid:6) (cid:7)
ða(cid:2)1ÞlogðxÞ Table 1. Offence groups.
q ðxÞ¼q 1þ , (14)
T Xs kh 1. Violenceagainsttheperson 7. Possessionofweapons
2. Sexualoffences 8. Publicorderoffences
with 3. Robbery 9. Miscellaneouscrimes
againstsociety
(cid:6) (cid:7)
ha(cid:2)1 a(cid:2) 1 1 4. TheftOffences 10. FraudOffences
q ðxÞ¼ (cid:2)h: (15) 5. Criminaldamageandarson 11. SummaryNon-Motoring
Xs 1(cid:2)x 6. Drugoffences 12. Summarymotoring
In Figure 9 for fixed E½S(cid:3)¼3, we illustrate varying
For a large system, define the mean function
values ðk,c2 s Þ: The effect of increasing the SCV is MðsþdÞ¼E½Q ~ ðsþdÞ(cid:3) using Equation (11), and
seen in the quantiles of the last departure time T.
Pareto ðh,aÞ distribution as in Example 3.2, we have
These results can be employed in the application
domain to study the decreasing content of a prison
ðb þb sÞh b h2
population with no new arrivals.
vs ¼ 0
a(cid:2)1
1 (cid:2)
ða(cid:2)1Þ
1
ða(cid:2)2Þ
, (16)
(cid:8) (cid:9)
b d
4. Empirical study and simulations
psðdÞ¼ha(cid:2)1ðdþhÞ1(cid:2)a 1þ
ðb
0
þb
1
sÞð2
1
(cid:2)aÞþb
1
h
,
(17)
T
be
h
e
e
n
s
s
ta
tu
ti
d
st
ie
ic
d
al
g
i
i
n
ve
fe
n
re
v
n
a
c
r
e
io
o
u
f
s
i
t
n
y
f
p
in
es
ite
of
se
in
rv
c
e
o
r
m
q
p
u
le
e
t
u
e
es
da
h
t
a
a
s
: m(cid:2)ðsþdÞ¼
ðb
0
þb
1
sÞ (cid:4)
ha ðdþhÞ1(cid:2)a (cid:2)h
(cid:5)
1(cid:2)a
(i) queue length data (Goldenshluger & Koops,
b
2019; Picklands, 1997); (ii) unmatched arrival and þ 1 (18)
ð1(cid:2)aÞð2(cid:2)aÞ
service times (Blanghaps et al., 2013); (iii) busy (cid:4) (cid:5)
period data (Hall & Park, 2004); and (iv) arrival and
ha ðdþhÞ2(cid:2)a (cid:2)h2(cid:2)dhð2(cid:2)aÞ :
departure counts (Li et al., 2019).
We specify prior distributions for arrival rate
In this section, we present a method to generate
function and service distribution time parameters
predictions that consider the parameter uncertainty fb ,b ,a,hg, where arrival data is used to specify
0 1
using Bayesian inference, considering queue length
informative priors for arrival rate function. We
data from March 2015 to March 2019 on the
define a Bayesian model for the monthly numbers
Adult/Male sentenced population (MoJ, 2020b,
of arrivals with non-informative priors. Denote by
Table 1.2b: Sentenced to immediate custody). We
Q ðsþdÞ(cid:2)Q ðsÞ the number of individuals that
a a
refer to the MoJ documentation for details on
arrive in ½s,sþd) and is Poisson distributed with
counting processes, but we interpret this as the sen- Ð
mean sþd ðb þb uÞdu: We extract the posterior
tenced population and only consider data from 2015 s 0 1
samples of b and b . Since both posterior densities
due to changes in the reporting processes. 0 1
are bell-shaped, we define normal priors for b and
We aim to provide a demonstration of the esti- 0
b centred on the mean of posterior samples and
mation approach for the model parameters using 1
simulated monthly counts generated from published standard deviation equal to the scaled posterior
quarterly data, as the data is not sufficient to per- sample standard deviation for the model. We use a
form Bayesian inference about the system and scaled posterior sample standard deviation in order
model parameters. To generate monthly counts we: to fully explore the parameter space during Markov
(i) divide the quarterly counts to obtain a monthly chain Monte Carlo (MCMC). We specify a uniform
mean count; (ii) fit a smoothing spline to produce prior for a(cid:6)Uniform½2:5,10(cid:3), where the lower
monthly predictions; (iii) add noise equal to the bound avoids infinite variance and the upper bound
residual standard error from a linear model fit. ensures good convergence and mixing of the
Markov chains. In practice, we observe that increas-
ing the upper bound of a leads to non-identifiabil-
4.1. Bayesian analysis of the sentenced
ity. We use RStan to perform full Bayesian statistical
population
inference by adopting the Hamiltonian Monte Carlo
To specify the model, we adopt a linear arrival rate of (HMC) and no-U-turn samplers (NUTS) (Carpenter
the form kðtÞ¼b þb t and assume that the service et al., 2017).
0 1
time distribution for each offence group is Pareto, and We demonstrate long-term (k-step ahead predic-
can be adequately estimated from historical data (over tion) and short-term (one-step ahead prediction)
a much longer time interval than the prediction lead forecasts. The long-term forecasts are useful in
time). Using public data (MoJ, 2020a, July 2018: June informing long-term planning decisions in relation
2019) for the mean sentence length for each offence to the prison system capacity, whereas short-term
group, we specify that the service time is 50% of the forecasts could provide the insight needed for the
sentence length for this demonstration. day-to-day prison system operation. To generate

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 7
predictions about the system behaviour, we perform 1Þ: We set two Markov chains with 10,000 iterations
the following steps: for each chain (including warmup).
In Figure 3, we produce the density plots of mar-
(1) Sample ðbð 0 kÞ ,bð 1 kÞ ,aðkÞ,hðkÞÞ from the posterior ginal posterior distributions for model parameters.
distribution ½b 0 ,b 1 ,a,hjns(cid:3) using RStan, where We observe that the posterior sample density of b 0
ns ¼ðn 1 ,:::,nsÞ with n i ,i¼1,:::,s being the is bell shaped and centered around 677.4 and the
number of individuals present in the system at standard deviation of posterior samples is 17.76.
time i. Similarly, the values of b is centred around (cid:2)3.77
1
(2) For each k¼1,:::,N compute MðkÞðsþdÞ and with posterior standard deviation 0.54. We observe
sample Q ~ðkÞ ðsþdÞ from PoðMðkÞðsþdÞÞ: that under our model specification the number of
P
arrivals in Theft Offence group gradually decreases
(3) Compute sample mean l ~ðsþdÞ¼ 1 N
Q N k¼1 over time. The distributions of posterior samples for
Q ~ðkÞ ðsþdÞ, which is our prediction. h and a are less informative, since we included the
(4) Compute sample standard deviation, r ~ðsþdÞ¼ mean of service time in our prior specification.
qffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiQ In Figure 4 we illustrate long and short term
P
1 N ðQ ~ðkÞ ðsþdÞ(cid:2)l ~ðsþdÞÞ2, which predictions from August 2019 to March 2020. We
N k¼1 Q
note that the short-term projections are more
represents uncertainty about our prediction.
computationally expensive as in order to obtain a
new observation, we update the posterior distribu-
4.2. Predictions and simulation results
tion by re-running a Stan programme. The left
panel plot in Figure 4 shows the long-term fore-
Example 4.1. We demonstrate the Bayesian model cast (for 8months). The number of offenders in
specification to predict the number of prisoners in Theft offence category is expected to decrease
the Theft offence group where E½S(cid:3)¼5:22 months. over time. Our predictions slightly underestimate
From the arrival count data, we obtain the posterior the true values, however the true values lie within
sample for b with mean 1376.5 and standard devi- two standard deviation prediction interval. We
0
ation 9.7. Similarly, the mean and standard devi- observe that uncertainty about our projections
ation of posterior sample for b are -11.5 and 0.3 increases with time. The right panel plot in Figure
1
respectively. We then specify the priors: b (cid:6) 4 shows the short-term forecasts. The predictions
0
Normalð1376:5,10(cid:9)9:7Þ, b (cid:6)Normalð(cid:2)11:5,10(cid:9) are closer to the true values together with the
1
0:3Þ and a(cid:6)Uniform½2:5,10(cid:3), with h¼5:22ða(cid:2) slightly lower uncertainty about our predictions.
Figure 3. Left to right: density plots of marginal posterior distributions for parameters b , b , a and h.
0 1

8 N.SONENBERGETAL.
Figure 4. Prediction of the number of prisoners in the Theft offences group from August 2019 to March 2020. Left panel:
long-term projections (red line) together with two standard deviation prediction interval (grey shaded region). Right panel:
short-term projections (red line) together with two standard deviation prediction interval (grey shaded region). The observed
| values are | in black. |     |     |     |     |     |     |     |     |
| ---------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
Figure 5. Prediction of the number of prisoners in the Sexual offences (top row) and Public order offences (bottom row)
groups from August 2019toMarch2020.Left panel: long-term projections (red line)together with twostandarddeviationpre-
diction interval (grey shaded region). Right panel: short-term projections (red line) together with two standard deviation pre-
| diction interval | (grey shaded    | region). | The observed | values are | in black. |      |     |     |     |
| ---------------- | --------------- | -------- | ------------ | ---------- | --------- | ---- | --- | --- | --- |
| To access        | the performance | of the   | proposed     | model,     |           |      |     |     |     |
|                  |                 |          |              |            | Example   | 4.2. |     |     |     |
we use the Root Mean Square Error (RMSE): Adopting a similar approach as in
qffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffiffi
|             | P             |                         |              |         | Example         | 4.1, we consider | the number      | of offenders |        |
| ----------- | ------------- | ----------------------- | ------------ | ------- | --------------- | ---------------- | --------------- | ------------ | ------ |
|             | q             | ðnsþd(cid:2)l ~ðsþdÞÞ2, |              |         |                 |                  |                 |              |        |
| RMSE¼       | q(cid:2)1 d¼1 |                         |              | where a |                 |                  |                 |              |        |
|             |               | Q                       |              |         | for two further | offence          | groups: Sexual  | offences     | and    |
| lower value | indicates     | a better model          | performance. |         |                 |                  |                 |              |        |
|             |               |                         |              |         | Public order    | offences.        | The predictions | for          | Public |
The RMSE for long-term predictions is 53.08, order offences are illustrated in Figure 5. For Sexual
| whereas | for short-term | predictions | is 20.9. |     |          |          |               |          |          |
| ------- | -------------- | ----------- | -------- | --- | -------- | -------- | ------------- | -------- | -------- |
|         |                |             |          |     | offences | the RMSE | for long-term | forecast | is 7.16, |

|     |     |     |     |     |     |     |     | JOURNALOFTHEOPERATIONALRESEARCHSOCIETY |     |     |     |     | 9   |
| --- | --- | --- | --- | --- | --- | --- | --- | -------------------------------------- | --- | --- | --- | --- | --- |
Figure 6. Example 4.3. Sentencing policy modification for Theft offences group where E½So(cid:3)¼5:22: The red line is associated
|     |     |     |     |     |     |     | E½Sm(cid:3)¼8 |     |     | E½Sm(cid:3)¼3: |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------------- | --- | --- | -------------- | --- | --- | --- |
with unchanged parameters, the blue line is associated with and the green line with Solid line is the pre-
| dictor. | Dashed lines | represent |     | two standard | deviation | predictionintervals. |     |     |     |     |     |     |     |
| ------- | ------------ | --------- | --- | ------------ | --------- | -------------------- | --- | --- | --- | --- | --- | --- | --- |
whereas for short-term forecast is 5.10. For Public ARIMA models (Shumway et al., 2000) can predict
order offences: the RMSE for long-term forecast is the future prison population by describing the auto-
2.97, whereas for short-term forecast is 1.89. correlation in the data. A direct comparison, using
|         |                |                |       |         |               |         | the data      | from       | Section       | 4.1,         | is presented | in       | Appendix  |
| ------- | -------------- | -------------- | ----- | ------- | ------------- | ------- | ------------- | ---------- | ------------- | ------------ | ------------ | -------- | --------- |
| In      | the next       | example        | we    | reuse   | the posterior | sam-    |               |            |               |              |              |          |           |
|         |                |                |       |         |               |         | C, and        | in Section | 5             | we provide   | some         | comments | on        |
| ples of | model          | parameters     |       | derived | in Examples   | 4.1     |               |            |               |              |              |          |           |
|         |                |                |       |         |               |         | the different |            | approaches    | to           | forecasting. |          |           |
| and 4.2 | to demonstrate |                | how   | the     | model can     | provide |               |            |               |              |              |          |           |
|         |                |                |       |         |               |         | We            | now        | briefly       | discuss      | the          | impact   | of the    |
| insight | into policy    | modifications. |       |         |               |         |               |            |               |              |              |          |           |
|         |                |                |       |         |               |         | assumptions   |            | of the        | mathematical |              | model    | described |
| Example | 4.3.           | A change       | point | can     | be studied,   | repre-  |               |            |               |              |              |          |           |
|         |                |                |       |         |               |         | in Section    | 3.         | It is assumed |              | that the     | time     | served by |
senting switching from one kind of service to individuals at the observation point t¼0 is
|     |     | s   |     |     |     |     |     |     |     |     |     |     | :i¼ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
another at time (that does not involve an observa- unknown, but if the elapsed service times fy
i
tion), the model is an M =Go,G (cid:2)=1, (Korhan Aras 1,:::,ng ^
|         |              |     | t               |     |       |                 |           | of  | the observed |      | population |     | Q ðtÞ are |
| ------- | ------------ | --- | --------------- | --- | ----- | --------------- | --------- | --- | ------------ | ---- | ---------- | --- | --------- |
| et al., | 2017) (using |     | the superscript |     | o for | old and (cid:2) |           |     |              |      |            |     |           |
|         |              |     |                 |     |       |                 | recorded, | it  | can be       | more | effective  | to  | use this  |
QðsþdÞ
for new). The distribution of is Poisson information to make predictions, while carrying a
| with mean | m^ðsÞG | o,cþm(cid:2)ðsþdÞ: |     |     |     |     |         |      |           |     |          |     |           |
| --------- | ------ | ------------------ | --- | --- | --- | --- | ------- | ---- | --------- | --- | -------- | --- | --------- |
|           |        |                    |     |     |     |     | greater | cost | (Duffield |     | & Whitt, |     | 1997). In |
e
| In  | Figures | 6, 7 and | 8   | we simulate | the | effect of |          |     |          |      |                 |     |         |
| --- | ------- | -------- | --- | ----------- | --- | --------- | -------- | --- | -------- | ---- | --------------- | --- | ------- |
|     |         |          |     |             |     |           | contrast | to  | Equation | (5), | the conditional |     | remain- |
increasing and decreasing the mean service time on ing service time ccdf for elapsed service time x
the offence group population for theft offences, sex- HcðtÞ¼GcðtþxÞ=GcðxÞ:
is
x
| ual offences | and | public | order | offences, | respectively, |     |     |                 |     |           |         |       |        |
| ------------ | --- | ------ | ----- | --------- | ------------- | --- | --- | --------------- | --- | --------- | ------- | ----- | ------ |
|              |     |        |       |           |               |     | As  | the conditional |     | remaining | service | times | are no |
and where the solid lines are the predictors and the longer identically distributed, the complication of the
| dashed  | lines      | represent | two    | standard | deviation  | pre-  |              |         | ^              |      |               |        |            |
| ------- | ---------- | --------- | ------ | -------- | ---------- | ----- | ------------ | ------- | -------------- | ---- | ------------- | ------ | ---------- |
|         |            |           |        |          |            |       | distribution |         | QðtÞ increases | and  | the resulting |        | process is |
| diction | intervals. | We        | remark | that     | to produce | these |              |         |                |      |               |        |            |
|         |            |           |        |          |            |       | a Markov     | process | (Korhan        | Aras | et al.,       | 2017), | although   |
results we reuse samples from the posterior distribu- the estimates for the mean number remaining at time
P
| tions    | of b ,b             | and a. | The | new values | of h | are given |          |          |             |          |         | ^               |            |
| -------- | ------------------- | ------ | --- | ---------- | ---- | --------- | -------- | -------- | ----------- | -------- | ------- | --------------- | ---------- |
|          | 0 1                 |        |     |            |      |           | t and    | variance | have        | simple   | forms:  | E½Q ðtÞ(cid:3)¼ | n          |
|          | (cid:2)             |        |     |            |      |           |          |          |             | P        |         |                 |            |
| by h¼E½S | (cid:3)ða(cid:2)1Þ: |        |     |            |      |           |          |          |             |          |         |                 | i¼1        |
|          |                     |        |     |            |      |           | HcðtÞ,   |          | ^           | n HcðtÞH |         | ðtÞ:            |            |
|          |                     |        |     |            |      |           |          | Var½Q    | ðtÞ(cid:3)¼ |          | yi      |                 |            |
|          |                     |        |     |            |      |           | yi       |          |             | i¼1      | yi      |                 |            |
|          |                     |        |     |            |      |           | Further, | as       | noted       | by Whitt | (1999), | the             | importance |
4.3. Discussion
|     |     |     |     |     |     |     | of conditioning |     | upon | the time | served | at an | observation |
| --- | --- | --- | --- | --- | --- | --- | --------------- | --- | ---- | -------- | ------ | ----- | ----------- |
In the previous section we illustrated how to use the point increases as the service-time distribution differs
Bayesian model for short and longer-term predic- more from an exponential distribution. If G is highly
|        |        |         |         |      |                  |     | variable, | then | the elapsed | holding | time | can | greatly help |
| ------ | ------ | ------- | ------- | ---- | ---------------- | --- | --------- | ---- | ----------- | ------- | ---- | --- | ------------ |
| tions, | and to | provide | insight | into | the implications | of  |           |      |             |         |      |     |              |
possible policy modifications. In Appendix B, draw- in future prediction and a long elapsed holding time
ing on other theoretical results, we briefly describe tends to imply a very long remaining holding time. Let
|     |              |     |            |     |             |       | Yða,hÞ | denote | the Pareto | service | time | distribution | G   |
| --- | ------------ | --- | ---------- | --- | ----------- | ----- | ------ | ------ | ---------- | ------- | ---- | ------------ | --- |
| how | modification | of  | sentencing |     | and custody | rates |        |        |            |         |      |              |     |
can be seen as a form of intervention to enable con- as defined in Example 3.2 and let Y ða,hÞ the associ-
x
gestion event recovery. Empirical demonstration of ated ccdf for elapsed service time x. By the result for
|           |         |          |     |           |           |        | HcðtÞ | above, | Duffield | and | Whitt (1997, | Theorem | 8)  |
| --------- | ------- | -------- | --- | --------- | --------- | ------ | ----- | ------ | -------- | --- | ------------ | ------- | --- |
| the value | of such | analysis |     | is beyond | the scope | of the | x     |        |          |     |              |         |     |
paper, as this would require data not available to us. showed th(cid:2)at H c (cid:3)ðtÞ¼Gcðtð xþ1Þ(cid:2)1Þ, which implied
|     |     |     |     |     |     |     |      |     | x         | h   |     |     |               |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --------- | --- | --- | --- | ------------- |
|     |     |     |     |     |     |     | ðh,a |     | x Yðh,aÞ: |     |     |     | ðh,aÞ(cid:3)¼ |
With regard to the predictions in Section 4.2, we Y (cid:2)x (cid:3) Þdd 1þ Hence E½Y x
h
1þx E½Yðh,aÞ(cid:3),
note that time-series forecasting methods such as h that is, the mean remaining service

10 N.SONENBERGETAL.
E½So(cid:3)¼29:71:
Figure 7. Example 4.3. Sentencing policy modification for Sexual offences group where The red line is associ-
|     |     |     |     |     | E½Sm(cid:3)¼48 |     |     | E½Sm(cid:3)¼24: |     |     |
| --- | --- | --- | --- | --- | -------------- | --- | --- | --------------- | --- | --- |
ated with unchanged parameters, the blue line is associated with and the green line with Solid line is
| the predictor. | Dashed | lines represent | two standard | deviation | predictionintervals. |     |     |     |     |     |
| -------------- | ------ | --------------- | ------------ | --------- | -------------------- | --- | --- | --- | --- | --- |
Figure 8. Example 4.3. Sentencing policy modification for Public order offences group where E½So(cid:3)¼3:79: The red line is
associated with unchanged parameters, the blue line is associated with E½Sm(cid:3)¼12 and the green line with E½Sm(cid:3)¼1: Solid
line is the predictor. Dashed lines represent two standard deviation predictionintervals.
E½Yða,hÞ(cid:3)
time is approximately proportional to the data,webuiltamodelthatcouldbeusedasadecision
t
elapsed service time t. support tool for custodial elements of the prison sys-
tem.Weillustratedtheuseofsuchamodelforpopu-
5. Concluding remarks lationpredictionandforanalysingtheimplicationsof
|           |               |        |         |             | changing   | external | factors       | influencing | the | prison |
| --------- | ------------- | ------ | ------- | ----------- | ---------- | -------- | ------------- | ----------- | --- | ------ |
| This work | was motivated | by the | problem | of predict- |            |          |               |             |     |        |
|           |               |        |         |             | population | such     | as government | guidelines  | and | sen-   |
ing the population of housed inmates within the tencing policies. The proposed model produces pre-
prison system in England and Wales, where the size dictions together with uncertainty bands and aligns
| of the | prison population | is recorded |     | on a regular |          |         |            |             |     |          |
| ------ | ----------------- | ----------- | --- | ------------ | -------- | ------- | ---------- | ----------- | --- | -------- |
|        |                   |             |     |              | with the | current | guidelines | on informed |     | decision |
basis, with attention both to short-term predictions makingintheUKgovernment(Treasury,2015).
to enable local resource planning, and longer-term It is beyond our scope to compare the queueing
projections that can provide insight to policy makers theory approach to generating predictions with mul-
regarding the impact of potential policy variations. tiple forecasting methods, but we note recent work
| We  | studied the | transient behaviour |     | of the time- |         |          |             |         |            |        |
| --- | ----------- | ------------------- | --- | ------------ | ------- | -------- | ----------- | ------- | ---------- | ------ |
|     |             |                     |     |              | arguing | that for | time-series | methods | Liu et al. | (2021) |
M=G=1,
varying infinite server queue, fed by a to support general scenario analysis requires extract-
t
“features”
non-homogeneous Poisson arrival process whose ing components known as from the time-
occupancy is observed at discrete points in time, but series data, that in turn can be used to generate alter-
the time in service to that point is not known. native scenarios (Kegel et al., 2017; Tuominen et al.,
Drawing onthis analysis,andusingpubliclyavailable 2022). In the queueing theory approach, model

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 11
| Figure 9. | Example 3.7. | For fixed E½S(cid:3)¼3, | varying ðk,c2Þ: |     |     |     |     |
| --------- | ------------ | ----------------------- | --------------- | --- | --- | --- | --- |
s
parameters have a direct interpretation for the appli- uncertaintyinvolvedinthepredictionoffuturearriv-
cation domain, which straightforwardly enables the als and presented a model that maintains interpret-
study of a variety of public policy initiatives by setting ability for the domain application. Incorporating
different input values to the model. We demonstrated other sources of uncertainty into our process Whitt
this in Example 4.3 for changes in the distribution of (2002),including model andprocess uncertainty, and
sentence lengths. As a further example, changes under quantifying the contribution from each within our
consideration to the sentencing and release of serious applicationisatopicoffutureresearch.
and dangerous sexual and violent offenders (MoJ, Further, we note that restoration of the departure
|              |            |               |                  | process | as approximately | Poisson | also allows the |
| ------------ | ---------- | ------------- | ---------------- | ------- | ---------------- | ------- | --------------- |
| 2019), could | be studied | by changes in | the arrival rate |         |                  |         |                 |
(e.g., the custody rate, conviction rate), studies we approach to be extended to a network of processes,
were unable to undertake, as they require data not referred to as a ðM=G=1ÞN=M model, in which
t
available to us. In contrast, time-series methods are queue length distribution models have time-depend-
not so amenable to what-if style scenario analysis as ent product form and would be appropriate for
they offer the possibility of forecasting future observa- models of many service systems (Massey & Whitt,
tions, but with limited interpretability of the fitted 1993), including further development of a model
| model (Petris | et al., | 2009). |     | specific | to the prison domain. |     |     |
| ------------- | ------- | ------ | --- | -------- | --------------------- | --- | --- |
The contributions of this paper are: (i) the novel The approach is potentially applicable to other
| synthesis | of results from | several authors | about transi- |         |                  |          |                  |
| --------- | --------------- | --------------- | ------------- | ------- | ---------------- | -------- | ---------------- |
|           |                 |                 |               | service | systems, but the | queueing | model properties |
ent and stationary behaviour of the M=G=1 queue of interest will vary according to the application
t
to enable construction of a model suited to short and context, and the choice of what approach to take
| longer-term | predictions, | and to supporting | considera- |           |               |           |                   |
| ----------- | ------------ | ----------------- | ---------- | --------- | ------------- | --------- | ----------------- |
|             |              |                   |            | will also | depend on the | available | data. Data driven |
tions of parameter uncertainty; and (ii) illustration of development of a system model is an increasingly
the approach to potential policy changes in the real- popular approach as discussed in Mandelbaum et al.
| world domain | of prison | occupancy. |     |         |              |                |                |
| ------------ | --------- | ---------- | --- | ------- | ------------ | -------------- | -------------- |
|              |           |            |     | (2019). | However, the | infrastructure | to collect and |
Reflecting the data available for model building, manage data at multiple phases and timescales is
we focused on the situation where the system has not yet comprehensive, so parameter inference
non-empty initial state and where theelapsed time of remains a challenging problem because of limited
each individual in the system is not known. The data availability about successive system states, and
dynamics of the queue is a combination of those for model building methods that can take advantage
already in service at some time and those who subse- of available but incomplete data are essential. We
quentlyarrive,andseparationintoinitialcontentand acknowledge that some of our articulated modelling
new input allowed these sub-populations to be ana- assumptions may not apply in domains where fine-
lysed jointly and separately. We drew on results for grained staffing implications are of interest, for
the transient and stationary distributions of these example, hospitals and call centres.
queueing systems from several authors to enable an The availability of future information (via pre-
analytic approach. Then, using a Bayesian approach dictive algorithms, machine learning, or local obser-
withpublichistoricaldatathatallowstheinclusionof vation) and the resultant novel queueing analysis,
“a
expert knowledge, we considered parameter has policy design implications, described as

12 N.SONENBERGETAL.
broader shift from being reactive to proactive” as Research, 68(1), 250–275. https://doi.org/10.1287/opre.
future information becomes part of the policy mak- 2019.1845
er’s toolkit (Spencer et al., 2014; Walton & Xu, Duffield, N., & Whitt, W. (1997). Control and recovery
from rare congestion events in a large multi-server sys-
2021). tem. Queueing Systems, 26(1/2), 69–104. https://doi.org/
10.1023/A:1019168821588
Eick, S., Massey, W., & Whitt, W. (1993). The physics of
Acknowledgements
theM=G=1 queue.OperationsResearch,41(4),731–742.
t
We would like to thank our colleagues from the Ministry Gans, N., Koole, G., & Mandelbaum, A. (2003). Telephone
of Justice for helpful discussions in the development of Call Centers: Tutorial, Review, and Research Prospects.
this work, and the journal reviewers for constructive com- Manufacturing & Service Operations Management, 5(2),
ments that helped to improve the presentation. The work
79–141.https://doi.org/10.1287/msom.5.2.79.16071
was conducted as part of the Managing Uncertainty in Goldberg, D., & Whitt, W. (2008). The last departure
Government Modelling project supported by The Alan time from an M t =G=1 queue with a terminating
Turing Institute. This work was supported by the arrival process. Queueing Systems, 58(2), 77–104.
Additional Funding Programme for Mathematical Goldenshluger, A., & Koops, D. (2019). Nonparametric
Sciences, delivered by EPSRC (EP/V521917/1) and the Estimation of Service Time Characteristics in Infinite-
Heilbronn Institute for Mathematical Research. Server Queues with Nonstationary Poisson Input.
Stochastic Systems, 9(3), 183–207. https://doi.org/10.
1287/stsy.2018.0026
Disclosure statement Grieco, L., Utley, M., & Crowe, S. (2021). Operational
research applied to decisions in home health care: A
No potential conflict of interest was reported by the systematic literature review. Journal of the Operational
authors. Research Society, 72(9), 1960–1991. https://doi.org/10.
1080/01605682.2020.1750311
Hall, P., & Park, J. (2004). Nonparametric Inference about
ORCID
Service Time Distribution from Indirect Measurements.
Nikki Sonenberg http://orcid.org/0000-0002-2133-9842 Journal of the Royal Statistical Society: Series B
(Statistical Methodology), 66(4), 861–875. https://doi.
org/10.1111/j.1467-9868.2004.B5725.x
References Huang, C. Y., & Huang, W. C. (2008). Software reliability
analysis and measurement using finite and infinite ser-
Aktekin, T., & Soyer, R. (2011). Call center arrival model- ver queueing models. IEEE Transactions on Reliability,
ing: A Bayesian state space approach. Naval Research 57(1), 192–203.
Logistics (NRL), 58(1), 28–42. https://doi.org/10.1002/ Hulshof, P. J., Kortbeek, N., Boucherie, R. J., Hans, E. W.,
nav.20436 & Bakker, P. J. (2012). Taxonomic classification of
Bekker, R., & de Bruin, A. (2010). Time-dependent ana- planning decisions in health care: A structured review
lysis for refused admissions in clinical wards. Annals of of the state of the art in or/ms. Health Systems, 1(2),
Operations Research, 178(1), 45–65. https://doi.org/10. 129–175. https://doi.org/10.1057/hs.2012.18
1007/s10479-009-0570-z Ibrahim, R., Ye, H., L’Ecuyer, P., & Shen, H. (2016).
Blanghaps, N., Nov, Y., & Weiss, G. (2013). Sojourn time Modeling and forecasting call center arrivals: A litera-
estimation in an M=G=1 queue with partial informa- ture survey and a case study. International Journal of
tion. Journal of Applied Probability, 50(4), 1044–1056. Forecasting, 32(3), 865–874. https://doi.org/10.1016/j.
Bravo, F., Rudin, C., Rudin, C., Shaposhnik, Y., & Yuan, ijforecast.2015.11.012
Y. (2019). Simple Rules for Predicting Congestion Risk Jongbloed, G., & Koole, G. (2001). Managing uncertainty
in Queueing Systems: Application to ICUs. https://doi. in call centres using poisson mixtures. Applied
org/10.2139/ssrn.3384148 Stochastic Models in Business and Industry, 17(4), 307–
Carpenter, B., Gelman, A., Hoffman, M., Lee, D., 318. https://doi.org/10.1002/asmb.444
Goodrich, B., Betancourt, M., Brubaker, M., Guo, J., Li, Kegel, L., Hahmann, M., & Lehner, W. (2017). Generating
P., & Riddell, A. (2017). Stan: A probabilistic program- what-if scenarios for time series data [Paper
ming language. Journal of Statistical Software, 76(1), 1– presentation].Proceedings of the 29th International
32. https://doi.org/10.18637/jss.v076.i01 Conference on Scientific and Statistical Database
Cheung, E., Rabehasaina, L., Woo, J., & Xu, R. (2019). Management, SSDBM ’17, In, New York, NY, USA.
Asymptotic correlation structure of discounted Incurred Association for Computing Machinery. https://doi.org/
But Not Reported claims under fractional Poisson arrival 10.1145/3085504.3085507
process.European Journal of Operational Research, 276(2), Korhan Aras, A., Liu, Y., & Whitt, W. (2017). Heavy-traffic
582–601.https://doi.org/10.1016/j.ejor.2019.01.033
limit for the initial content process. Stochastic Systems,
Crowhurst, E., Harwich, E. (2016). Unlocking Prison 7(1),95–142.https://doi.org/10.1287/15-SSY175
Performance. https://reform.uk/sites/default/files/2018-10/ Li, D., Hu, Q., Wang, L., & Yu, D. (2019). Statistical
Unlocking\%20prison\%20performance\%20web.pdf. inference for M=G=1 queueing systems under incom-
t
Demir, E., & Southern, D. (2017). Enabling better man- plete observations. European Journal of Operational
agement of patients: Discrete event simulation com- Research, 279(3), 882–901.
bined with the star approach. Journal of the Liu, Z., Zhu, Z., Gao, J., & Xu, C. (2021). Forecast methods
Operational Research Society, 68(5), 577–590. https:// for time series data: A survey. IEEE Access. 9, 91896–
doi.org/10.1057/s41274-016-0029-y 91912.https://doi.org/10.1109/ACCESS.2021.3091162
Dong, J., & Perry, O. (2020). Queueing Models for Mandelbaum, A., Mom(cid:2)cilovi(cid:3)c, P., Trichakis, N., Kadish,
Patient-Flow Dynamics in Inpatient Wards. Operations S., Leib, R., & Bunnell, C. (2019). Data-Driven

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 13
Appointment-Scheduling Under Uncertainty: The Case Tuominen, J., Lomio, F., Oksala, N., Palom€aki, A.,
of an Infusion Unit in a Cancer Center. Management Peltonen, J., Huttunen, H., & Roine, A. (2022).
Science, 1909, 1–28. Forecasting daily emergency department arrivals using
Mandjes, M., & Uraniewski, P. (2011). M=G=1 transi- high-dimensional multivariate data: A feature selection
ence, and its applications to overload detection. approach. BMC Medical Informatics and Decision
Performance Evaluation, 68(6), 507–527. Making, 22(1), 1–12. https://doi.org/10.1186/s12911-
Massey, W., & Whitt, W. (1993). Networks of infinite- 022-01878-7
server queues with nonstationary Poisson input. Usta, M., & Wein, L. (2015). Assessing risk-based policies
Queueing Systems, 13(1-3), 183–250. https://doi.org/ for pretrial release and split sentencing in Los Angeles
10.1007/BF01158933 County Jails. Plos One, 10(12), e0144967–16. https://
Master, N., Reiman, M., Wang, C., & Wein, L. (2018). A doi.org/10.1371/journal.pone.0144967
Continuous-Class Queueing Model With Proportional Utley, M., Jit, M., & Gallivan, S. (2008). Restructuring
Hazards-Based Routing. SSRN Electronic Journal, 1–44. routine elective services to reduce overall capacity
https://doi.org/10.2139/ssrn.3390476 requirements within a local health economy. Health
Ministry of Justice (2016). Story of the Prison Population: Care Management Science, 11(3), 240–247. https://doi.
1993 – 2016 England and Wales.
org/10.1007/s10729-007-9052-5
Ministry of Justice (2018). Guide to Offender
Walton, N., & Xu, K. (2021). Learning and information in
Management Statistics England and Wales Ministry of
stochastic networks and queues. Tutorials in Operations
Justice Guidance Documentation, pages 1–45.
Research: Emerging Optimization Methods and Modeling
Ministry of Justice (2019). Prison population projections TechniqueswithApplications,pages161–198.
2019 to 2024. England and Wales.
Weber, T. (2005). Conditional dynamics of non-marko-
Ministry of Justice (2020a). (Accessed August 3, Criminal
vian, infinite-server queues. Thesis, Massachusetts
Justice System statistics quarterly: June 2019. https://
Institute of Technology
www.gov.uk/government/statistics/criminal-justice-sys-
Whitt, W. (1999). Predicting queueing delays.
tem-statistics-quarterly-june-2019. Management Science, 45(6), 870–888. https://doi.org/10.
Ministry of Justice (2020b). (Accessed August 3Offender
1287/mnsc.45.6.870
management statistics quarterly. https://www.gov.uk/
Whitt, W. (2002). Stochastic models for the design and
government/collections/offender-management-statistics-
management of customer contact centers: Some
quarterly.
O’Hagan, A. (1998). Eliciting expert beliefs in substantial research directions. Technical report. Columbia
University.
practical applications. Journal of the Royal Statistical
Society Series D: The Statistician, 47(1), 21–35. Worthington, D., Utley, M., & Suen, D. (2020). Infinite-
server queueing models of demand in healthcare: A
Pagel, C., Banks, V., Pope, C., Whitmore, P., Brown, K.,
review of applications and ideas for further work.
Goldman, A., & Utley, M. (2017). Development, imple-
Journal of the Operational Research Society, 71(8),
mentation and evaluation of a tool for forecasting short
1145–1160. https://doi.org/10.1080/01605682.2019.
term demand for beds in an intensive care unit.
Operations Research for Health Care, 15, 19–31. https:// 1609878
Xie, W., Nelson, B., & Barton, R. (2014). A Bayesian
doi.org/10.1016/j.orhc.2017.08.003
framework for quantifying uncertainty in stochastic
Pender, J. (2016). Risk measures and their application to
simulation. Operations Research, 62(6), 1439–1452.
staffing nonstationary service systems. European
Journal of Operational Research, 254(1), 113–126. https://doi.org/10.1287/opre.2014.1316
https://doi.org/10.1016/j.ejor.2016.03.012
Petris, G., Petrone, S., & Campagnoli, P. (2009). Model
Appendix A: Prison occupancy
specification. In Dynamic Linear Models with R., pages
85–142 Springer. Phases of the prison system
Picklands, J. (1997). Estimation for an M=G=1 queue with
incompleteinformation.Biometrika,84(2),295–308. Following an arrest by the police and being charged with
Schwarz, J., Selinka, G., & Stolletz, R. (2016). Performance a crime, individuals are classified within 12 offence main
analysis of time-dependent queueing systems: Survey groups (Table C1), which naturally form different service
and classification. Omega, 63, 170–189. https://doi.org/ classes. The police decide if a person can be released on
10.1016/j.omega.2015.10.013 bail, but may have to follow certain rules until a hearing
Shumway, R. H., Stoffer, D. S., & Stoffer, D. S. (2000). at a court, or if they are held on remand in prison until a
Time series analysis and its applications., volume 3 hearing at a court. If an individual is found guilty by a
Springer. court, a custodial sentence can be imposed. A sentence
Spencer, J., Sudan, M., & Xu, K. (2014). Queueing with can be suspended, or served in the community and the
future information. ACM SIGMETRICS Performance vast majority of sentenced offenders do not spend their
Evaluation Review, 41(3), 40–42. https://doi.org/10. whole sentence in custody. The sentenced population is
1145/2567529.2567542 made up of Determinate sentenced and Indeterminate
Spinner, S., Casale, G., Brosig, F., & Kounev, S. (2015). sentenced. Each sentence is marked as one of two types: a
Evaluating approaches to resource demand estimation. standard determinate sentence (SDS) or an extended
Performance Evaluation, 92, 51–71. https://doi.org/10. determinate sentence (EDS). Most offenders are given an
1016/j.peva.2015.07.005 SDS, which means that half way through their sentence
Treasury, H. (2015). The aqua book: Guidance on pro- they are released from prison and serve the remaining
ducing quality analysis for government. https://www. time in the community. An EDS means an offender
gov.uk/government/publications/the-aqua-book-guidance- serves 2/3 of their sentence in prison before being consid-
on-producing-quality-analysis-for-government. ered for release. Sentenced offenders who have been

14 N.SONENBERGETAL.
released from prison before the end of their sentence can they were released. The second largest increase was within
be recalled to custody for breach of release conditions. the recall population, caused by changes to the law mak-
Figure C1 displays a simplified version of prisoner ing it easier to recall prisoners, and changes introduced in
journeys through the custodial system, with the total the Criminal Justice Act 2003 which lengthened the
prison population divided into three main holding phases licence period for most offenders.
(displayed percentages are as at June 2019) (MoJ, 2019):
(i) on remand (11%), (ii) sentenced prisoners (79%) and
(iii) on recall (9%). Prisoners within the licence phase are Appendix B: Steady state recovery from
in the community. congestion
Arrivals to the Remand phase, are recorded in two
To illustrate the applicability of further theory to support
streams, Untried prisoners and Sentenced prisoners.
policy analysis, we present Duffield and Whitt (1997)’s
Individuals remain in remand for some time according to
a length of stay distribution G : Upon completion of the analysis of what is termed congestion events, that is,
1
where an unusually high number of individuals has been
Remand phase, the model assumes all Sentenced prisoners
observed, and allowing one to investigate the effects of
proceed to the Sentenced population and a proportion of
possible interventions (such as change of arrival rate, or
the Untried prisoners, with the remaining released. An
arrival stream from the courts k ðtÞ(cid:5)0 brings individu- pausing arrivals) on recovery from congestion. These
2
results rely on an assumption that the system is in steady
als directly into the Sentenced population. All departures
state, i.e., kðtÞ¼k, which could be motivated by a slowly
from the Sentenced population are released into the com-
changing arrival rate, or for scenario analysis. These
munity, and are all under Licence, for some time, during
results follow directly from the results for the model
which they can be Recalled into custody. If an individual
described in Section 3.2 and can be employed to charac-
is recalled, they re-enter the custodial system and this fig-
terise the effect of possible interventions that could be
ure assumes a prisoner can only be recalled once. In prac-
introduced to change the rate of recovery.
tice, this is not the case, although the data available does
not provide information on repeatedly recalled prisoners. For all s, (cid:2) ¼(cid:2) s ¼kE½S(cid:3), m(cid:2)ðsþdÞ¼kE½S(cid:3)G e ðdÞ and
psðdÞ¼Gc
s
ðdÞ¼Gc
e
ðdÞ and the conditional mean is
E½QðsþdÞjQðsÞ¼n(cid:3)¼kE½S(cid:3)G ðdÞþnGcðdÞ: (B1)
Data e e
As Goldberg and Whitt (2008) noted, since (cid:2) s and
Individual prison establishments record details of individ- GcðdÞ can be computed, it can be directly determined
s
uals on a prison IT system and this data is collected as a when the steady state approximation is reasonable.
central database managed by MoJ and the HM Prison Duffield and Whitt (1997) proposed the steady state
and Probation Service (HMPPS) to produce the various rare event, as an approximation for what is seen at a ran-
analyses of prison population. Statistics are regularly dom (steady state) time and also as an approximation for
released as well as projections of the prison population the associated hitting time event. The likelihood of a high
(Ministry of Justice, 2016, 2018). congestion event, that is, havingPa large number N of
Between 1993 and 2012 the prison population in individuals present, P½N (cid:5)n(cid:3)¼ 1 P½Poð(cid:2)Þ¼k(cid:3) with
k¼n
England and Wales increased by 41,800 prisoners to over (cid:2) ¼kE½S(cid:3) at t¼0:
86,000, studies of this growth can point to patterns in the Define a recovery level k, then a system has recovered
data that align with earlier identifiable policy changes. from a rare congestion event at time 0 when QðtÞ first
Such examples illustrate how modelling approaches ena- reaches k with (cid:2) <k<n: To define the recovery time for
bling an understanding of the impact of possible policy the mean, let
changes can be valuable in this domain. (cid:11) (cid:12)
Since 1993 the courts sentenced more offenders each b(cid:8)b n,k ¼inf t(cid:5)0:E½QðtÞjQð0Þ¼n(cid:3)(cid:4)k : (B2)
year. Almost all of the increase (98%) took place within
The following result describes how the system recovers
two segments of the population - those sentenced to
from congestion and the way it depends on cdf G.
immediate custody (85% of the increase) and those
Theorem B.1.
recalled to prison for breaking the conditions of their (Duffield & Whitt, 1997, Theorem 2) If
release (13% of the increase). Three offence groups, vio- there is no t such that Gcðt(cid:2)Þ>0¼GcðtÞ, then GcðtÞ is
e
lence against the person, drug offences and sexual offen- continuous and strictly increasing. Then the recovery time
ces have had a particular impact on the prison for the mean, b in Equation (B2) is the unique root of the
population: the number of these offenders increased and recovery equation,
the mean length of stay increased. k(cid:2)(cid:2)
The proportion of offenders whose sentences were GcðtÞ¼ : (B3)
e n(cid:2)(cid:2)
4years or more, grew to 54% of the sentenced prison n o
population in 2012, compared to 45% in 1993. The mean More generally, b¼sup t:GcðtÞ>k(cid:2)(cid:2) :
e n(cid:2)(cid:2)
sentence length over all offences in 2018 was 17.3months.
For more serious offences, the mean prison sentence was This result is obtained by rearranging Equation (B1).
58.3months, more than 24months longer than in 2006. It can be seen that the impact of G on (cid:2) depends on
More than two and a half times as many people were sen- whether recovery level k is close to n or close to v. When
tenced to 10years or more in 2018 than in 2006. the recovery level k is close to v, the cdf matters greatly.
From 1999 to 2011, the mean time served increased If the recovery level k, is closer to n than v, then the
from 8.1 to 9.5months for those released from determin- recovery time v depends more on the initial portion of
ate sentences. This was likely due to an increase in the the cdf G than upon its tail. Consistent with this obser-
e
mean custodial determinate sentence length handed down vation, the impact of a long-tail cdf on v differs little
by the courts, and a decline in the parole release rate from the impact of a short-tail cdf with the same mean if
which meant that offenders had served longer by the time k is suitably close to n, but it differs dramatically if k is

JOURNALOFTHEOPERATIONALRESEARCHSOCIETY 15
FigureC10. Example B.2. Congestionlevelrelativetothemean nm vs.recoverytime t: For fixed E½S(cid:3)¼3, m¼30 and varying
ðh,a,c2Þ (black lines). An intervention of k ¼0:8k is illustrated by the corresponding blue lines.
s 2 1
suitably close to v. However, “suitably close” depends on Theft offence group are produced by ARIMA(2,1,0) with
the decay rate of the ccdf Gc: drift given by:
e
If the system does experience a congestion event, the y ¼(cid:2)9:76þ0:94y þ0:462y (cid:2)0:41y þ(cid:3):
recovery can be aided by reducing the arrival rate, or by t t(cid:2)1 t(cid:2)2 t(cid:2)3 t
pausing arrivals until the congestion has cleared. If the Similar to the analysis performed in Section 4.2, one-
arrival rate isreducedto anew constant rate,isequivalent step ahead predictions are produced by iteratively adding
toreducingthemean,as(cid:2) ¼kE½S(cid:3), producesanewrecov- one data point at a time and refitting the model and we
eryequationoftheforminEquation(B3).Fork<m<n, note that the order of the model was updating with the
clearly ðk(cid:2)(cid:2)Þ=ðn(cid:2)(cid:2)Þ is increasing in (cid:2), so that the changes in the training data set. The RMSE for long-term
recovery time for the mean is reduced by decreasing (cid:2): If predictions is 30.21, whereas for short-term predictions is
thearrivalsareterminateduntilrecoveryisachieved,(cid:2) ¼0 10.16. The results are presented in Figure C11, and we
in the recovery equation. Then further recovery can be observe that the length of the prediction intervals is lower
achievedbyturningthearrivalsonandreplacingnwithk, compared to the predictions produced in Figure C4. This
andjforkintherecoveryequation,suchthatm<j<k: is due to the fact that the parameters of ARIMA model
are set to the fixed quantities, whereas we assign probabil-
Example B.2. For G(cid:6)Paðh,a), the recovery equation
ity distributions for the parameters in our proposed
in Equation (B3) we have t¼ð ha(cid:2)
k
1
(cid:2)
ðn
(cid:2)
(cid:2)(cid:2)ÞÞa(cid:2) 1 1(cid:2)h: In Figure model. Similar results are presented for the Sexual offen-
C10, for fixed E½S(cid:3)¼3 and recovery level k¼d(cid:2)þ1e, ces and Public order offences groups in Figure C12. For
the black lines illustrate the recovery time for varying lev- example we present the k-step ahead forecasts for the
els of congestion for different scenarios ðh,a,c2Þ, where Sexual offences group which are produced by ARIMA(2,
s
the x-axis shows the congestion level relative to the steady 2, 2):
state mean (cid:2): To aid the recovery for the three scenarios y ¼2:55y (cid:2)1:95y þ0:23y þ0:16y þ(cid:3)
t t(cid:2)1 t(cid:2)2 t(cid:2)3 t(cid:2)4 t
(black lines), we reduce the arrival rate by 20 percent,
that is, k 2 ¼0:8k 1 and illustrate the effect on the corre- (cid:2)1:62(cid:3) t(cid:2)1 þ0:68(cid:3) t(cid:2)2 ,
sponding dashed lines (blue lines).
where the RMSE for long-term predictions is 4.71,
whereas for short-term predictions is 4.42, where the
Appendix C: Comparison to time series above comment holds observing lower prediction inter-
vals. The k-step ahead forecasts for the Public order
analysis
offence group was produced by ARIMA(2,0,2):
We apply traditional time-series methods, ARIMA models
y ¼93:22þ0:28y þ0:47y þ(cid:3) þ0:91(cid:3)
(Shumway et al., 2000) to produce prison population pre- t t(cid:2)1 t(cid:2)2 t t(cid:2)1
dictions for the offence groups considered in Section 4.2. þ0:85(cid:3) ,
t(cid:2)2
The order and the values of parameters are obtained
using R package forecast (Hyndman and Khandakar, where the RMSE for long-term predictions is 5.44,
2008). The forecasts of the number of prisoners in the whereas for short-term predictions is 2.16.

16 N.SONENBERGETAL.
Figure C11. ARIMA model prediction of the number of prisoners in the Theft offences group from August 2019 to March
2020. Left panel: long-termprojections (red line)togetherwith twostandard deviationprediction interval (greyshadedregion).
Right panel: short-term projections (red line) together with two standard deviation prediction interval (grey shaded region).
| The observed | values are | in black. |     |     |     |
| ------------ | ---------- | --------- | --- | --- | --- |
Figure C12. ARIMA model prediction of the number of prisoners in the Sexual offences (top row) and Public order offences
(bottom row) groups from August 2019 to March 2020. Left panel: long-term projections (red line) together with two standard
deviation prediction interval (grey shaded region). Right panel: short-term projections (red line) together with two standard
| deviation | prediction interval | (grey shaded region). | The observed | values are | in black. |
| --------- | ------------------- | --------------------- | ------------ | ---------- | --------- |