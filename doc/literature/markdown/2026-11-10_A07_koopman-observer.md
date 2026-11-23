|     | MITSUBISHI | ELECTRIC | RESEARCH | LABORATORIES |     |     |
| --- | ---------- | -------- | -------- | ------------ | --- | --- |
http://www.merl.com
| Koopman-operator |     | Observer-based |              | Estimation   |     | of Pedestrian |
| ---------------- | --- | -------------- | ------------ | ------------ | --- | ------------- |
|                  |     |                | Crowd        | Flows        |     |               |
|                  |     | Benosman,      | M.; Mansour, | H.; Huroyan, | V.  |               |
|                  |     |                | TR2017-095   | July 2017    |     |               |
Abstract
We present here some preliminary results on the problem of estimating pedestrian crowds
from limited measurements. More specifically, we focus on a data-driven operator-based
approach. We use the Koopman operator and its approximation with the kernel dynamic
mode decomposition kDMD, to design a dynamical observer, which allows us to estimate
the full crowd flow, based on a partial-view of a sensing camera. We explain the dynamical
observer design, discuss its limitations, and propose some numerical simulations to validate
| the proposed | approach. |     |     |     |     |     |
| ------------ | --------- | --- | --- | --- | --- | --- |
World Congress of the International Federation of Automatic Control (IFAC)
This work may not be copied or reproduced in whole or in part for any commercial purpose. Permission to copy in
wholeorinpartwithoutpaymentoffeeisgrantedfornonprofiteducationalandresearchpurposesprovidedthatall
suchwholeorpartialcopiesincludethefollowing: anoticethatsuchcopyingisbypermissionofMitsubishiElectric
Research Laboratories, Inc.; an acknowledgment of the authors and individual contributions to the work; and all
applicableportionsofthecopyrightnotice. Copying,reproduction,orrepublishingforanyotherpurposeshallrequire
alicensewithpaymentoffeetoMitsubishiElectricResearchLaboratories,Inc. Allrightsreserved.
|     | Copyright(cid:13)c | MitsubishiElectricResearchLaboratories,Inc.,2017 |     |     |     |     |
| --- | ------------------ | ------------------------------------------------ | --- | --- | --- | --- |
201Broadway,Cambridge,Massachusetts02139

Koopman-operator Observer-based
Estimation of Pedestrian Crowd Flows
Mouhacine Benosman(cid:3)
(cid:3)Mouhacine Benosman (m benosman@ieee.org) is with Mitsubishi
Electric Research Laboratories (MERL), Cambridge, MA 02139, USA.
Hassan Mansour(cid:3)(cid:3)
(cid:3)(cid:3)Hassan Mansour (mansour@merl.com) is with MERL.
Vahan Huroyan(cid:3)(cid:3)(cid:3)
(cid:3)(cid:3)(cid:3)Vahan Huroyan (huroy002@umn.edu) is with University of
Minnesota Minneapolis, MN 55455.
Abstract: We present here some preliminary results on the problem of estimating pedestrian
crowds from limited measurements. More speci(cid:12)cally, we focus on a data-driven operator-based
approach. We use the Koopman operator and its approximation with the kernel dynamic mode
decomposition kDMD, to design a dynamical observer, which allows us to estimate the full
crowd (cid:13)ow, based on a partial-view of a sensing camera. We explain the dynamical observer
design,discussitslimitations,andproposesomenumericalsimulationstovalidatetheproposed
approach.
1. INTRODUCTION smart-griddynamicsandpowersystems’stabilityanalysis
Susuki and Mezi(cid:19)c [2014], etc.
Nowadays,theubiquitousdeploymentofvideosurveillance In this paper, we propose a (cid:13)ow estimation framework
systems makes it important to optimize the usage of the that utilizes the dynamics’ one-step ahead prediction ca-
collected information from these systems. It is often the pabilities of the Koopman operator. We (cid:12)rst review a
case that a large number of surveillance cameras has to mathematical formulation for a macroscopic pedestrian
be installed to monitor extended areas. In this context, (cid:13)ow model in Section 2. Note that, in this work, we only
an important problem is the one focusing on reducing the usethePDEmodeltogeneratesimulationdatafromwhich
number of cameras needed to monitor crowd (cid:13)ows within we approximate the Koopman operator. Wethen describe
a given area. One way of achieving this goal is to design in Section 3 the data-driven kDMD method in Williams
(cid:13)ow estimators, which are capable of estimating the full et al. [2015b]. In Section 4 we develop our (cid:13)ow estimation
(cid:13)owdynamicsbasedonapartialspatialobservationofthe framework and propose an observer-based (cid:13)ow estimation
(cid:13)ow, i.e. limited camera’s views. method,whichbuildsuponthekDMDdynamicstodesign
alinear stateobserver,todynamically estimate thecrowd
While there has been extensive research in the (cid:12)eld of (cid:13)ow. Finally, we present some numerical results to vali-
crowdanalysis,littlehasbeendoneintermsofcrowd(cid:13)ow date our approach in Section 5, and give some concluding
estimation. The general focus has been on de(cid:12)ning, based remarks in Section 6.
on physics, relevant dynamical models which capture the
crowd (cid:13)ow. Indeed, the dynamics of a crowd can be
2. MACROSCOPIC MODEL FOR PEDESTRIAN
modeled at the micro and macro scales as the motion of
FLOWS
particles in a (cid:13)uid (cid:13)ow, e.g., see Cao et al. [2015], Wadoo
and Kachroo [2010], Payne [1971], Colombo and Rosinin
Themacroscopicmodelforcrowd(cid:13)owconsidersthecrowd
[2005],HelbingandMolna[1997],Hughes[2002,2003],and
asa(cid:13)owingcontinuumanddescribestheaveragebehavior
references therein.
of pedestrians. The model parameters are the density of
Alternatively, data-driven approaches in the form of dy- the crowd (cid:26), and the horizontal and vertical velocities
namic mode decomposition (DMD) and its extensions (u;v)ateachpointinagivengrid(cid:10).Macroscopicmodels
Rowley et al. [2009], Schmid [2010], Tu et al. [2014b], forcrowd(cid:13)owaresimilartomodelsof(cid:13)uiddynamicsand
Kutz et al. [2016], Brunton et al. [2016], Proctor et al. are valid under the following assumptions Hughes [2003],
[2016],forexample,intheformofextendedDMDWilliams Bellomo and Dogb(cid:19)e [2008]:
et al. [2015a], and kDMD Williams et al. [2015b], have
H1. The speed of pedestrians at each point is determined
been proposed recently, which allow for approximating
only by the density of the crowd around that point.
a system dynamics by approximating its in(cid:12)nite dimen-
H2. Pedestrians have a common goal (potential).
sionalKoopmanoperatorMezi(cid:19)candBanaszuk[2004].This
H3. Pedestrians want to minimize the estimated travel
type of data-driven approaches have been recently used
time,simultaneouslyavoidingthelargedensityareas.
in di(cid:11)erent contexts, e.g., air(cid:13)ow dynamics modeling and
regime selection Brunton et al. [2014], Tu et al. [2014a],
Kramer et al. [2016], (cid:13)uid dynamics Tu et al. [2014b],

These assumptions lead to the following PDE model 1
g(x) = x = (cid:24)x’ (x) and the future state f(x) can
k k
@ t (cid:26)+@ x ((cid:26)u)+@ y ((cid:26)v)=0; k=1
8 < (cid:26) (cid:26) @ @ t t v u + + (cid:26) (cid:26) ( ( u u @ @ x x v u + + v v @ @ y y v u ) ) + + K K 2 2 @ @ y x (cid:26) (cid:26) v v y x 0 0 = = (cid:26) (cid:26) A A 2 1 [(cid:26) [(cid:26) ; ; v v ]; ]; be f( e x st ) im = a ( t K ed g) a ( P x s )= 1 (cid:24)x(K’ )(x)= 1 (cid:21) (cid:24)x’ (x); (7)
(1) j j j j j
w:here (cid:26)(x;y) is the density, u(x;y); v(x;y), are the X j=1 X j=1
horizontal, and vertical velocities at all points (x;y)2(cid:10), where(cid:24)x j aretheKoopmanmodesassociatedwiththefull
and state vector x.
A1[(cid:26);v]=(cid:11)u^((cid:26))(x0(cid:0)x);
A2[(cid:26);v]=(cid:11)v^((cid:26))(y0(cid:0)y); 3.2 Kernel Dynamic Mode Decomposition
specify the goal of the pedestrians with (x0;y0) being the
Williamsetal.[2015b]proposedtheKernelDMD(kDMD)
target position, and (x;y) the current positions. (cid:11) and
algorithm as a low complexity method for approximating
K are model parameters. The functions u^((cid:26)) = u (1(cid:0)
(cid:26)=(cid:26) ) and v^((cid:26)) = v (1(cid:0)(cid:26)=(cid:26) ), obey the Greensh o ield’s the Koopman operator. Let f^: M(cid:2)M ! R be a kernel
o o o
modelGreenshields[1935]whichcouplesthemagnitudeof function, and de(cid:12)ne the following data matrices
t d h e e ns v i e ty lo , c u ity ; t v o t a h r e e d th en e s v it e y l , oc w it h i e e r s e c (cid:26) or o r > esp 0 o i n s d t i h n e g m to a t x h im e u (cid:26) m . G^ ij =f^(x i ;x j ); A^ ij =f^(y i ;x j ); (8)
o o o wherex andy arecolumnvectorsofthedatasetsX and
i j
We note here that our full (cid:13)ow observer design remains Y.Arank-r truncatedsingularvaluedecompositionofthe
validirrespectiveofthecrowd(cid:13)owmodelusedtogenerate symmetric matrix G^ results in the singular vector matrix
the data. Q and the singular value matrix (cid:6). The kDMD operator
K^ is then computed using
3. KOOPMAN AND DYNAMIC MODE
DECOMPOSITION K^ =((cid:6)yQT)A^(Q(cid:6)y): (9)
An eigenvalue decomposition of K^ results in the eigen-
3.1 The Koopman Operator vector matrix V^ and eigenvalue matrix (cid:3). It was shown
in Williams et al. [2015b] that (cid:3) approximates the Koop-
Let us consider a nonlinear discrete dynamics of the man eigenvalues. Moreover, the Koopman eigenfunctions
general form are approximated by the matrix (cid:8) = VT(cid:6)TQT. Since
x(k+1)=f(x(k)); k (cid:21)0; (2) every data point x = (cid:21) (cid:24)x’ , the Koopman modes
i l l l l
where x 2 M (cid:18) RN represents the state vector, and associated with the full state x are approximated by the
F :M!M is the system evolution operator. matrix (cid:4)x = X(cid:8)y = Q P (cid:6)yV^y , where X = [x 1:::x
T
].
Foreverynewdatapointx(cid:3),thecorrespondingprediction
TheKoopmanoperatorKisde(cid:12)nedonthespaceofscalar- y(cid:3) (cid:25) f(x(cid:3)) can be approximated using kDMD by (cid:12)rst
valued functions F, where F = f(cid:30)j(cid:30) : M ! Cg, as the
estimating the eigenfunction
following linear operator:
(K(cid:30))(x)=(cid:30)(f(x)): (3)
’(x(cid:3))=(cid:8)[f^(x(cid:3);x 1);f^(x(cid:3);x 2);:::;f^(x(cid:3);x
T
)]T; (10)
and using the Koopman prediction relation
The Koopman operator is in(cid:12)nite dimensional, and is
characterized by the triple; Koopman eigenvalues, Koop-
x(cid:3) (cid:25)(cid:4)x’(x(cid:3));
(11)
man eigenfunctions, and Koopman modes, e.g., Mezi(cid:19)c y(cid:3) (cid:25)(cid:4)x(cid:3)’(x(cid:3)):
and Banaszuk [2004], Rowley et al. [2009], Mezi(cid:19)c [2013]. (cid:26)
Itisworthnotingatthispointthatsimilarapproximations
These are de(cid:12)ned next. First, the Koopman eigenvalues
canbewrittenforany(partial)observableg(x),bysimply
(cid:21) ; i = 1;2;:::, and eigenfunctions ’ satisfy the classical
i substituting the Koopman modes associated with g, i.e.,
equation (cid:4)g, for the one associated with x, i.e., (cid:4)x.
K’=(cid:21)’: (4)
Using(4),andthede(cid:12)nitionofKoopmanoperator(3),we 4. KDMD-BASED LINEAR OBSERVER DESIGN FOR
can derive a simple recursive equation on the Koopman CROWD FLOW ESTIMATION
eigenfunctions, as follows
K(’(x(k)))=’(f(x(k)))=’(x(k+1))=(cid:21)’(x(k)): (5) In this section we present the observer design for crowd
(full)(cid:13)owestimation,basedonpartial(cid:13)owmeasurements.
Thisrecursiveequationwillbeveryusefullaterontowrite
Tothisend,wefollowtheformulationrecentlyintroduced
an observable form of the Koopman-based model for the
in Surana and Banaszuk [2016], which allows to (cid:12)nd a
pedestrian crowd.
changeofcoordinates,thatleadstoalinearrepresentation
Let us now recall the last component of the Koopman of the crowd (cid:13)ow dynamics. Then, based on this linear
triples, i.e., the Koopman modes. For vector valued ob- representation, we design a linear output-feedback based
servables g :M!RNo, following Mezi(cid:19)c [2005], under the observer for the crowd (cid:13)ow. We underline here that the
conditionthatg’scomponentsbelongtothespacespanned main di(cid:11)erence between this work and Surana and Ba-
by the Koopman eigenfunctions ’ , we can write naszuk [2016], besides using kDMD instead of DMD, is
i
that we are not dealing here with simple academic prob-
1
g(x)= ’ (x)(cid:24)g; (6) lems, but rather a high dimensional system motivated by
j j real-world application, which further validates the results
X
j=1
of Surana and Banaszuk [2016].
where (cid:24)g 2 CNo are complex valued vectors, representing
j Let us (cid:12)rst recall the change of coordinates, a.k.a., the
the Koopman modes for the observable g.
Koopman observer form (Surana and Banaszuk [2016]).
Without loss of generality, if we assume that the function Consider the system (2), associated with the output
g(x) = x. Then, Williams et al. [2015a] shows that y(k)=h(x(k)); k (cid:21)0; (12)

where, h : M ! Rm is the output mapping, which will convergence of the observer, one can compute an estimate
play the role of the vector valued observable g, de(cid:12)ned in x^ of the full state x by the simple algebraic mapping
Section 3. x^(k)=Cx(cid:25)^(k): (21)
We assume that there exists a (cid:12)nite set of basis functions As we mentioned earlier, the choice of K is important to
’ ;(cid:16)=1;2;:::;n, such that x; h(x) can be written as guaranty the convergence of the observer (20). The exis-
i
tenceofastabilizinggainmatrixK iscontingenttotheas-
i=n i=n
x(k)= ’ (x(k))(cid:24)x; h(x(k))= ’ (x(k))(cid:24)h; (13) sumption that the system (16) is observable, e.g., Kailath
i i i i [1980]. One way to check for the observability of linear
X i=1 X i=1 time invariant systems, is the following rank condition:
where, (cid:24)x 2 CN; (cid:24)h 2 Cm, are the Koopman modes The system (16) is observable i(cid:11) rank(O(A;Ch)) = n,
i i
associated with x, and h, respectively. where O(A;Ch)) is the observability matrix, de(cid:12)ned as
Remark 1. With respect to the previous assumption of
Ch
existence of a (cid:12)nite set of basis functions which represent
all the states x, and the output h, we need to under- Ch A
line here that this assumption could be veri(cid:12)ed for very O =2 . . 3:
.
simple academic examples, however, for large dimensional 6 7
systems, with large state and output spaces, it is likely
6Ch An(cid:0)17
6 7
that the previous (cid:12)nite dimension projection is only an Remark 2. The rank co4ndition is 5a useful constructive
approximation of the true states/output, i.e., x(k) ’ test to verify that the partial crowd (cid:13)ow observations are
i=n ’ (x(k))(cid:24)x; h(x(k)) ’ i=n ’ (x(k))(cid:24)h. This fact ‘su(cid:14)cient’toestimatethefull(cid:13)owstate.Itwillbeusedin
wil i l = p 1 lay i an imp i ortant part later i= on 1 , w i hen we i analyze the thenextsectionto(cid:12)ndaproperfeedbackgainK insuring
Pnumerical results for the crowdP(cid:13)ow estimation. the convergence of the full (cid:13)ow estimate, to the true (cid:13)ow.
However, beyond this su(cid:14)ciency posteriori test, one can
We can now de(cid:12)ne the following change of variables use this rank condition to design the output. In other
(Surana and Banaszuk [2016]) words, it can be used to place the camera, in such a way
to make sure that the partial crowd view of the camera
(cid:5)(x)=((cid:25)1(x);:::;(cid:25)
n
(x))T; (14)
is enough to reconstruct the full crowd (cid:13)ow. This is not
where (cid:5):RN !Rn, is de(cid:12)ned as investigated in this paper, but it will be reported in a
longer journal version of this work.
(cid:25) (x)=’ (x); if the ith Koopman function is real,
i i
(cid:25)
i
(x)=2Re(’
i
(x)); (cid:25) i+1(x)=2Im(’
i
(x))if the Remark 3. At this point the reader might be wonder-
( ith/i+1th Koopman functions are complex (conjugate). ing the following: To build the Koopman operator-based
(15) model, one needs snapshots data of the full scene, which
Basedonthischangeofcoordinates,thesystem(2),under mightbegeneratedo(cid:11)-lineusingsomemodelofthecrowd
the Koopman operator representation (13), can be re- (cid:13)ow. In which case, what are the real advantages of the
written as the linear system proposed method, comparatively to a more classical ap-
proach based on PDEs ’ model reduction techniques, for
(cid:25)(k+1)=A(cid:25)(k);
example, POD-based Galerkin projection, e.g., Benosman
h(x(k))=Ch(cid:25)(k); (16) [2016]. The response is twofold; indeed, (cid:12)rst, if one uses
(x(k)=Cx(cid:25)(k);
a (cid:13)ow model with classical Galerkin projection, the (cid:12)nal
where, the system matrices are de(cid:12)nes as follows (cid:12)nite dimensional model, will inherit all the nonlinear
terms of the original PDE. In other words, there will be
(cid:25) (k+1)=(cid:21) (cid:25) (k); if the ith Koopman function is real,
i i i no guaranty that the (cid:12)nite dimensional model is linear.
(cid:25)
i
(k+1)=j(cid:21)
i
j(c((cid:18)
i
)(cid:25)
i
(k)+s((cid:18)
i
)(cid:25) i+1(k)); and;
In the contrary, in the approach of this paper, due to the
8(cid:25) i+1(k+1)=j(cid:21)
i
j((cid:0)s((cid:18)
i
)(cid:25)
i
(k)+c((cid:18)
i
)(cid:25) i+1(k))if the
Koopman-basedchangeofcoordinates,the(cid:12)nalmodelwill
>< ith/i+1th Koopman functions are complex (conjugate);
always be linear, regardless of the original PDE used to
(17) generate the data.
>:where,
(cid:18) =arg((cid:21) ), c(:)=cos(:), and s(:)=sin(:).
i i
Another argument, in favor of the approach introduced
The columns of Cx, are de(cid:12)ned as here,isthatinsomereal-timedeploymentofthismethod,
Cx(:;i)=(cid:24)x; if the ith Koopman function is real, one could bypass the PDE-based data generation phase.
i
Cx(:;i)=Ref(cid:24)xg; Cx(:;i+1)=Imf(cid:24)xg; if the Indeed, in a scenario where we have cameras covering a
i i
( ith/i+1th Koopman functions are complex (conjugate): full region, and streaming online measurements of the full
(cid:13)ow, one can use these data to build the Koopman-based
(18)
linearmodelonline,andusetheobserver-basedestimation
The columns of Ch, are de(cid:12)ned as
of the full scene, in the case of faults occurring on some of
Ch(:;i)=(cid:24)h; if the ith Koopman function is real, the cameras, rendering the measurement of the full region
i
Ch(:;i)=Ref(cid:24)hg; Ch(:;i+1)=Imf(cid:24)hg; if the impossible. In which case, one can revert to the use of the
8 i i observer-based(cid:13)owestimation,tocoverforthepartofthe
ith/i+1th Koopman functions are complex (conjugate):
< (cid:13)ow that cannot be directly measured anymore.
(19)
:
Now that we have de(cid:12)ned the change of coordinates, 5. NUMERICAL RESULTS
leading to the linear form (16), (17), (18), and (19), we
canwriteanoutputfeedback-basedlinearobserver,ofthe We simulate a crowd scene scene (cid:10) on a square grid of
luenberger form (Kailath [1980]) size N (cid:2) N = 51 (cid:2) 51 pixels. The (partial) observed
x y
section,a.k.a,theoutput,ofthe(cid:13)owisrepresentedbythe
(cid:25)^(k+1)=A(cid:25)^(k)+K(y(k)(cid:0)y^(k));
(20) square labelled (cid:0) in Fig. 1(a), and has a size of 20(cid:2)20
y^(k)=Ch(cid:25)^(k);
(cid:26) pixels. Using the macroscopic pedestrian model presented
where, K is a feedback gain which is properly selected in Section 2, we generate a set of (cid:13)ow data, initialized
to ensure the convergence of the observer. After the by the initial condition shown in Fig. 1(b). The generated

50
50
45
45
40
|     |     |     |     | W   |     |     |     | 40  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
35
35
30
30
yN 25
25
20
20
15
|     |     | G   |     |     |     |     |     | 15  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
10
10
5
5
|     |                                               | 5   | 10 15 | 20 25 | 30 35 | 40 45 50 |     |                        |       |       |
| --- | --------------------------------------------- | --- | ----- | ----- | ----- | -------- | --- | ---------------------- | ----- | ----- |
|     |                                               |     |       | Nx    |       |          |     | 0                      |       |       |
|     |                                               |     |       |       |       |          |     | 0 10                   | 20 30 | 40 50 |
|     | (a) Fullsceneand(partialview)measurementsetup |     |       |       |       |          |     |                        |       |       |
|     |                                               |     |       |       |       |          |     | (a) Snapshotatt=4:8sec |       |       |
50
50
45
45
40
40
35
35
30
30
25
25
20
20
15
15
10
10
5
5
|     |     | 10  |     | 20 30 |     | 40 50 |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | ----- | --- | --- | --- | --- |
0
|         |                    |     |                            |       |     |         |       | 0 10                     | 20 30 | 40 50 |
| ------- | ------------------ | --- | -------------------------- | ----- | --- | ------- | ----- | ------------------------ | ----- | ----- |
|         |                    |     | (b) Initialcrowd(cid:13)ow |       |     |         |       |                          |       |       |
|         |                    |     |                            |       |     |         |       | (b) Snapshotatt=21:68sec |       |       |
| Fig. 1. | Scene/measurements |     |                            | setup | and | initial | scene |                          |       |       |
60
| (cid:13)ow is | composed | of  | 1000 | time snapshots, |     | covering | a time |     |     |     |
| ------------- | -------- | --- | ---- | --------------- | --- | -------- | ------ | --- | --- | --- |
50
| interval  | of [0  | 40] sec. | We          | show | in Figures | 2(a-c) | three |     |     |     |
| --------- | ------ | -------- | ----------- | ---- | ---------- | ------ | ----- | --- | --- | --- |
| snapshots | of the | true     | (cid:13)ow. |      |            |        |       |     |     |     |
40
| Next, we                                               | show           | the performance |             | of        | the observer |                    | (16), (17), |     |     |     |
| ------------------------------------------------------ | -------------- | --------------- | ----------- | --------- | ------------ | ------------------ | ----------- | --- | --- | --- |
| (18), and                                              | (19),          | when            | implemented |           | with         | n=10               | Koopman     | 30  |     |     |
| modes,whilethefullstatespacehasadimensionN             |                |                 |             |           |              |                    | =51(cid:2)  |     |     |     |
| 51(cid:2)2=5202(i.e.,thegridsizemultipliedby2toaccount |                |                 |             |           |              |                    |             | 20  |     |     |
| for the                                                | the two        | components      |             | of the    | (cid:13)ow   | velocity           | vectors),   |     |     |     |
| and the                                                | output         | dimension       |             | is m      | = 20         | (cid:2) 20 (cid:2) | 2 = 800.    | 10  |     |     |
| We want                                                | to reconstruct |                 | the         | full 5202 | states,      | based              | on the      |     |     |     |
limited 800 measurements, obtained from a limited view 0 0 10 20 30 40 50 60
| of a camera | observing |     | the | area (cid:0). |     |     |     |     |     |     |
| ----------- | --------- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- |
Snapshotatt=30:4sec
(c)
| As we    | discussed | in         | Remark | 2, the  | rank            | test is | used here   |                     |                 |     |
| -------- | --------- | ---------- | ------ | ------- | --------------- | ------- | ----------- | ------------------- | --------------- | --- |
| to check | that      | the camera |        | view is | su(cid:14)cient | to      | reconstruct |                     |                 |     |
|          |           |            |        |         |                 |         | Fig.        | 2. Snapshots of the | true (cid:13)ow |     |
| the full | scene.    | In this    | case,  | the     | rank            | of the  | observation |                     |                 |     |
matrixOisequalton=10,whichmeansthatwecan(cid:12)nd
| a matrix | K that | stabilizes |     | the observer. |     | To compute | the |     |     |     |
| -------- | ------ | ---------- | --- | ------------- | --- | ---------- | --- | --- | --- | --- |
stabilizingmatrixK,weuseadiscreetpoleplacements,to
| place the                                                    | poles   | of the | closed-loop |     | observer | error | dynamics  | 20  |     |     |
| ------------------------------------------------------------ | ------- | ------ | ----------- | --- | -------- | ----- | --------- | --- | --- | --- |
| (cid:25)(k+1)(cid:0)(cid:25)^(k+1)=e(k+1)=(A(cid:0)KCh)e(k), |         |        |             |     |          |       | inside of |     |     |     |
| the unitary                                                  | circle. |        |             |     |          |       |           |     |     |     |
15
Fk
| To test | the observer |     | in a | challenging | situation, |     | we assume |     |     |     |
| ------- | ------------ | --- | ---- | ----------- | ---------- | --- | --------- | --- | --- | --- |
x
| that our | initial | guess | of x^, | i.e., of | (cid:25)^ via | equation | (21), is | k   |     |     |
| -------- | ------- | ----- | ------ | -------- | ------------- | -------- | -------- | --- | --- | --- |
= 10
| equal to | tenth | of the | true | initial | state. |     |     | Fkx |     |     |
| -------- | ----- | ------ | ---- | ------- | ------ | --- | --- | --- | --- | --- |
e
| Next, we | run | the | observer | and | show | in Figure | 3 the | k   |     |     |
| -------- | --- | --- | -------- | --- | ---- | --------- | ----- | --- | --- | --- |
5
| relative   | error     | of the    | output        | ke x k F | =kxk F | =kx^(cid:0)xk=kxk | F ,      |     |     |     |
| ---------- | --------- | --------- | ------------- | -------- | ------ | ----------------- | -------- | --- | --- | --- |
| where k;k  | F denotes |           | the Frobenius |          | norm.  | We see            | that the |     |     |     |
| estimation | error     | decreases |               | rapidly  | from   | its initial       | large    |     |     |     |
0
| value. |     |     |     |     |     |     |     | 0 10 | 20  | 30 40 |
| ------ | --- | --- | --- | --- | --- | --- | --- | ---- | --- | ----- |
Time [sec]
| As the | reader | can see | in Figure | 3,  | we stopped |     | the simula- |     |     |     |
| ------ | ------ | ------- | --------- | --- | ---------- | --- | ----------- | --- | --- | --- |
tion at t=35sec, the reason is that around that time, all Fig. 3. Full (cid:13)ow estimation error
| the crowd | has | almost | passed | all | the measurement |     | region |     |     |     |
| --------- | --- | ------ | ------ | --- | --------------- | --- | ------ | --- | --- | --- |

|     | 25  |     |     |     |     |     |     |     | 60  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
50
20
40
15
30
|     | yN  |     |     |     |     |     |     |     | yN  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
20
10
10
G
5
0
|     | 0   |     |     |     |     |     |     |     | −10      |     |     |       |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | ----- | --- | --- |
|     | 0   | 5   | 10  | 15  | 20  | 25  |     |     | −10 0 10 | 20  | 30  | 40 50 | 60  |     |
|     |     |     |     | Nx  |     |     |     |     |          |     | Nx  |       |     |     |
(a) EstimatedSnapshotatt=21:7sec
| Fig. 4. Measurement |         |           | snapshot | at t=35     |             | sec   |                  |     |     |     |     |     |     |     |
| ------------------- | ------- | --------- | -------- | ----------- | ----------- | ----- | ---------------- | --- | --- | --- | --- | --- | --- | --- |
| (cid:0), as one     | can see | in Figure |          | 4. In other | words,      | after | 35 sec,          |     |     |     |     |     |     |     |
| the camera,         | which   | can       | only     | observe     | the limited |       | view of (cid:0), |     |     |     |     |     |     |     |
24.5
| does not | see anything,  |     | and    | there is | no point | in      | evaluating |     |     |     |     |     |     |     |
| -------- | -------------- | --- | ------ | -------- | -------- | ------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
| the full | state observer |     | beyond | that     | point,   | because | there is   |     |     |     |     |     |     |     |
24
| no feedback                                       | information. |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------------------------------------------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Anotherlimitationoftheproposedmethod,whichisworth |              |     |     |     |     |     |     |     | yN  |     |     |     |     |     |
23.5
| discussing | at this | stage,        | is  | the fact | that        | the linear | model    |     |     |     |     |     |     |     |
| ---------- | ------- | ------------- | --- | -------- | ----------- | ---------- | -------- | --- | --- | --- | --- | --- | --- | --- |
| (16), is   | only an | approximation |     | of       | the Koopman |            | operator |     |     |     |     |     |     |     |
23
| representing | the     | full         | data. | In other | words,   | the     | matrices |     |     |     |     |     |     |     |
| ------------ | ------- | ------------ | ----- | -------- | -------- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- |
| A, and       | Ch, are | contaminated |       | with     | residual | errors. | This     |     |     |     |     |     |     |     |
22.5
| fact becomes                                          | clearer  |     | when  | one observes |         | Figure      | 3, where |     |       |       |     |     |     |     |
| ----------------------------------------------------- | -------- | --- | ----- | ------------ | ------- | ----------- | -------- | --- | ----- | ----- | --- | --- | --- | --- |
| we can                                                | see that | the | error | never        | cancels | completely, | as       |     |       |       |     |     |     |     |
|                                                       |          |     |       |              |         |             |          |     | 22 23 | 24 25 | 26  | 27  | 28  |     |
| expectedtheoretically,ifthelinearmodel(16)wasperfect. |          |     |       |              |         |             |          |     |       |       | Nx  |     |     |     |
This point, however, can be improved by using tools from (b) ZoomoftheestimatedSnapshotatt=21:7sec:
robustobservationtheory,whichtakesintoaccountmodel Redline(estimated(cid:13)ow)-Blueline(true(cid:13)ow)
| uncertainties | to  | design | robust | observers. |     | We  | have not |     |     |     |     |     |     |     |
| ------------- | --- | ------ | ------ | ---------- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
reported on this here, but we will discuss this extension Fig. 5. Estimated (cid:13)ow from limited measurements
| in more | details, | in a longer |     | version | of this | paper. |     |              |           |          |          |       |        |     |
| ------- | -------- | ----------- | --- | ------- | ------- | ------ | --- | ------------ | --------- | -------- | -------- | ----- | ------ | --- |
|         |          |             |     |         |         |        |     | faults occur | on one or | multiple | cameras, | which | forces | the |
Finally,toendthissection,wereportinFigures5,6,some
|                      |     |          |      |     |           |     |         | system to | revert to this | observer-based |     | estimation |     | of the |
| -------------------- | --- | -------- | ---- | --- | --------- | --- | ------- | --------- | -------------- | -------------- | --- | ---------- | --- | ------ |
| (cid:13)ow snapshots |     | obtained | from | the | observer, | and | compare |           |                |                |     |            |     |        |
fullscene(cid:13)ow,fromtheremaininglimitedscenecoverage.
| them to | the snapshots |     | obtained | from | the | true | (cid:13)ow. We |     |     |     |     |     |     |     |
| ------- | ------------- | --- | -------- | ---- | --- | ---- | -------------- | --- | --- | --- | --- | --- | --- | --- |
can see that the velocities (cid:13)ow estimated from the limited However,themainlimitationoftheapproach,aspresented
view (cid:0) (represented by a box in these (cid:12)gures, for clarity), here, is the fact that the uncertainties, introduced by
overlaps the true (cid:13)ow in direction, and almost matches it the Koopman operator kDMD approximation, have not
in magnitude in magnitude (please see our remarks above been taken into account in the observer design. Moreover,
aboutthemodeluncertainties,whichcanexplainthesmall measurement noise has not bee considered here. We will
di(cid:11)erences in amplitudes). report more on these issues, in a longer journal version of
|     |     |     |            |     |     |     |     | this work, | where we will   | also | consider | experimental |     | data |
| --- | --- | --- | ---------- | --- | --- | --- | --- | ---------- | --------------- | ---- | -------- | ------------ | --- | ---- |
|     |     | 6.  | CONCLUSION |     |     |     |     | validation | of this method. |      |          |              |     |      |
We have presented here preliminary results on crowd REFERENCES
| (cid:13)ow estimation |            | from    | limited     | measurements. |            | Indeed,    | the     |                       |                       |               |     |             |           |         |
| --------------------- | ---------- | ------- | ----------- | ------------- | ---------- | ---------- | ------- | --------------------- | --------------------- | ------------- | --- | ----------- | --------- | ------- |
|                       |            |         |             |               |            |            |         | N. Bellomo            | and C. Dogb(cid:19)e. | On            | the | modelling   | crowd     | dy-     |
| goal of               | this work, | is      | to estimate |               | pedestrian | (cid:13)ow | over    | a                     |                       |               |     |             |           |         |
|                       |            |         |             |               |            |            |         | namics                | from scaling          | to hyperbolic |     | macroscopic |           | models. |
| given region,         | form       | limited | observation |               | of         | a smaller  | region  |                       |                       |               |     |             |           |         |
|                       |            |         |             |               |            |            |         | Mathematical          | Models                | and Methods   |     | in Applied  | Sciences, |         |
| in the                | scene. To  | do      | so, we      | have          | relied     | on a       | Koopman |                       |                       |               |     |             |           |         |
|                       |            |         |             |               |            |            |         | 18(supp01):1317{1345, |                       | 2008.         |     |             |           |         |
operatorformulation,whichallowsus,byusingthekDMD
|                  |             |          |      |                   |        |                 |     | M. Benosman.       | Extremum                       | seeking-based |            | parametric |        | iden-   |
| ---------------- | ----------- | -------- | ---- | ----------------- | ------ | --------------- | --- | ------------------ | ------------------------------ | ------------- | ---------- | ---------- | ------ | ------- |
| approximation,   |             | to write | a    | linear model      |        | representing    | the |                    |                                |               |            |            |        |         |
|                  |             |          |      |                   |        |                 |     | ti(cid:12)cation   | for partial di(cid:11)erential |               | equations. |            | In 2nd | IFAC    |
| (cid:13)ow data. | We          | then     | have | used a            | linear | output-feedback |     |                    |                                |               |            |            |        |         |
|                  |             |          |      |                   |        |                 |     | Workshop           | on Control                     | of Systems    |            | Governed   | by     | Partial |
| observer         | to estimate | the      | full | (cid:13)ow state. |        |                 |     |                    |                                |               |            |            |        |         |
|                  |             |          |      |                   |        |                 |     | Di(cid:11)erential | Equations,                     | pages         | 19{24,     | 2016.      |        |         |
As discussed throughout the paper, the advantages of S.L.Brunton,J.L.Proctor,andJ.N.Kutz. Compressive
thisapproachcomparedtootherpossiblemodel-basedap- sampling and dynamic mode decomposition. Journal of
proaches, is the linearity guarantee of the representation, Computational Dynamics (to appear), 2016.
which allows for a simple observer design. Another ad- S. L. Brunton, J. H. Tu, I. Bright, and J. N. Kutz.
vantage, is the data-driven nature of this approach, which Compressivesensingandlow-ranklibrariesforclassi(cid:12)ca-
could be completely implemented model-free, as long as, tionandreconstructionofnonlineardynamicalsystems.
some initial full state data are available to extract the SIAM Journal on Applied Dynamical Systems, 13(4):
Koopmanoperatorapproximationofthesystemdynamics. 1716{1732, 2014.
Forinstance, onecan think ofa practical implementation, K. Cao, Y. Chen, D. Stuart, and D. Yue. Cyber-physical
where there are enough cameras to cover the full scene modeling and control of crowd of pedestrians: A review
(cid:13)ow,at(cid:12)rst.Thesefulldata,canbeusedtoextractonline andnewframework. IEEE/CAAJournalofAutomatica
the Koopman triples, characterizing thedata. Then, some Sinica, 2(3):334, 2015.

60
50
40
30
20
10
0
−10
−10 0 10 20 30 40 50 60
N
x
yN
G
(a) EstimatedSnapshotatt=33:5sec
28
27
26
25
24
23
22
21
20
19
18
25 26 27 28 29 30 31 32 33 34
Nx
yN
J. L. Proctor, S. L. Brunton, and J. N. Kutz. Dynamic
mode decomposition with control. SIAM Journal on
Applied Dynamical Systems, 15(1):142{161, 2016.
C. W. Rowley, I. Mezi(cid:19)c, S. Bagheri, P. Schlatter, and
D. S. Henningson. Spectral analysis of nonlinear (cid:13)ows.
JournalofFluidMechanics,641:115{127,122009. ISSN
1469-7645.
PJ Schmid. Dynamic mode decomposition of numerical
andexperimentaldata.JournalofFluidMechanics,656:
5{28, 2010.
A. Surana and A. Banaszuk. Linear observer synthesis
for nonlinear systems using Koopman operator frame-
work. In 10th IFAC Symposium on Nonlinear Control
Systems, 2016. To appear.
Y. Susuki and I. Mezi(cid:19)c. Nonlinear koopman modes
and power system stability assessment without models.
IEEE, Transactions on Power Systems, 29(2):899{907,
2014.
J. H. Tu, C. W. Rowley, D. M. Luchtenburg, S. L.
Brunton, and J. N. Kutz. Generalizing dynamic mode
decomposition to a larger class of datasets. SIAM
Journal on Applied Dynamical Systems, 1(2):391{421,
2014a.
J.H.Tu,C.W.Rowley,D.M.Luchtenburg,S.L.Brunton,
and J. N. Kutz. On dynamic mode decomposition:
Theory and applications. Journal of Computational
Dynamics, 1(2):391{421, 2014b. ISSN 2158-2491.
S. Wadoo and P. Kachroo. Feedback control of crowd
evacuation in one dimension. IEEE Transaction on
Itelligent Transportation Systems, 11(1):182{193, 2010.
M.Williams,I.Kevrekidis,andC.Rowley. Adata{driven
(b) ZoomoftheestimatedSnapshotatt=33:5sec:
approximation of the koopman operator: Extending
Redline(estimated(cid:13)ow)-Blueline(true(cid:13)ow)
dynamic mode decomposition. Journal of Nonlinear
Science, 25(6):1307{1346, 2015a. ISSN 1432-1467.
Fig. 6. Estimated (cid:13)ow from limited measurements
M.Williams,C.Rowley,andI.Kevrekidis. Akernel-based
approach to data-driven koopman spectral analysis.
R. M. Colombo and M. D. Rosinin. Pedestrian (cid:13)ows and Journal of Computational Dynamics (JCD), 2:247{265,
non-classical shocks. Math. Mthods Appl. Sci., 28(13): 2015b.
1553{1567, 2005.
B. D. Greenshields. A study in highway capacity. In
Highway Research Board, volume 14, 458, 1935.
D. Helbing and P. Molna. Self-organizing phenomena in
pedestrian crowds. ArXiv Condensed Matter e-prints,
pages 569{577, 1997.
R. L. Hughes. A continuum theory for the (cid:13)ow of pedes-
trians. Transportation Research Part B: Methodological,
36(6):507 { 535, 2002. ISSN 0191-2615.
RogerLHughes.The(cid:13)owofhumancrowds.Annualreview
of (cid:13)uid mechanics, 35(1):169{182, 2003.
T. Kailath. Linear systems. Prentice{Hall edition, 1980.
Boris Kramer, Piyush Grover, Petros Boufounos,
Mouhacine Benosman, and Saleh Nabi. Sparse sensing
and dmd based identi(cid:12)cation of (cid:13)ow regimes and
bifurcations in complex (cid:13)ows. Technical report,
arXiv:1510.02831 [cs.SY], 2016.
J. N. Kutz, X. Fu, and S. L. Brunton. Multiresolution dy-
namic mode decomposition. SIAM Journal on Applied
Dynamical Systems, 15(2):713{735, 2016.
I. Mezi(cid:19)c. Spectral properties of dynamical systems, model
reduction and decompositions. Nonlinear Dynamics, 41
(1):309{325, 2005.
I. Mezi(cid:19)c. Analysis of (cid:13)uid (cid:13)ows via spectral properties
of the Koopman operator. Annual Review of Fluid
Mechanics, 45:357{378, 2013.
I. Mezi(cid:19)c and A. Banaszuk. Comparison of systems with
complex behavior. Physica D Nonlinear Phenomena,
197:101{133, October 2004.
H. J. Payne. Models of freeway tra(cid:14)c and control. In
In Math. Models Publ. Sys. Simul. Council Proc., pages
51{61, 1971.