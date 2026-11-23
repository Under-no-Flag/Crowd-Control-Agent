# Data Informativity: A New Perspective on Data-Driven Analysis and Control

Version: IEEE published version with TONGJI UNIVERSITY access watermark

Page-separated PyMuPDF extraction. Mathematical glyphs may be imperfect; consult the PDF.

## PDF page 1

IEEE TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
4753
Data Informativity: A New Perspective on
Data-Driven Analysis and Control
Henk J. van Waarde
, Jaap Eising
, Harry L. Trentelman
, Fellow, IEEE,
and M. Kanat Camlibel
, Member, IEEE
Abstract—The use of persistently exciting data has re-
cently been popularized in the context of data-driven anal-
ysis and control. Such data have been used to assess
system-theoretic properties and to construct control laws,
without using a system model. Persistency of excitation is
a strong condition that also allows unique identiﬁcation of
the underlying dynamical system from the data within a
given model class. In this article, we develop a new frame-
work in order to work with data that are not necessarily
persistently exciting. Within this framework, we investigate
necessary and sufﬁcient conditions on the informativity
of data for several data-driven analysis and control prob-
lems. For certain analysis and design problems, our results
reveal that persistency of excitation is not necessary. In
fact, in these cases, data-driven analysis/control is possi-
ble while the combination of (unique) system identiﬁcation
and model-based control is not. For certain other control
problems, our results justify the use of persistently exciting
data, as data-driven control is possible only with data that
are informative for system identiﬁcation.
Index Terms—Data-driven control, system identiﬁcation,
linear systems, optimal control.
I. INTRODUCTION
O
NE OF THE main paradigms in the ﬁeld of systems
and control is that of model-based control. Indeed, many
controldesigntechniquesrelyonasystemmodel,representedby
e.g., a state-space system or transfer function. In practice, system
models are rarely known a priori and have to be identiﬁed from
measured data using system identiﬁcation methods, such as pre-
dictionerror[1]orsubspaceidentiﬁcation[2].Asaconsequence,
the use of model-based control techniques inherently leads to a
two-step control procedure consisting of system identiﬁcation
followed by control design.
Manuscript received August 1, 2019; revised October 22, 2019; ac-
cepted January 2, 2020. Date of publication January 15, 2020; date
of current version October 21, 2020. This work was supported by the
Centre for Data Science and Systems Complexity at the University of
Groningen. Recommended by Associate Editor P. Rapisarda. (Corre-
sponding author: Jaap Eising.)
H. J. van Waarde is with the Bernoulli Institute for Mathematics, Com-
puter Science and Artiﬁcial Intelligence, the Engineering and Technol-
ogy Institute Groningen, University of Groningen, 9747 AG Groningen,
The Netherlands (e-mail: h.j.van.waarde@rug.nl).
J. Eising, H. L. Trentelman, and M. K. Camlibel are with the Bernoulli
Institute for Mathematics, Computer Science and Artiﬁcial Intelligence,
University of Groningen, 9747 AG Groningen, The Netherlands (e-mail:
j.eising@rug.nl; h.l.trentelman@rug.nl; m.k.camlibel@rug.nl).
Digital Object Identiﬁer 10.1109/TAC.2020.2966717
In contrast, data-driven control aims to bypass this two-step
procedurebyconstructingcontrollersdirectlyfromdata,without
(explicitly) identifying a system model. This direct approach is
not only attractive from a conceptual point of view but can also
be useful in situations where system identiﬁcation is difﬁcult
or even impossible because the data do not give sufﬁcient
information.
The ﬁrst contribution to data-driven control is often attributed
to Ziegler and Nichols [3] for their work on tuning proportional–
integral–derivative (PID) controllers. Adaptive control [4], iter-
ative feedback tuning [5], [6], and unfalsiﬁed control [7] can
also be regarded as classical data-driven control techniques.
More recently, the problem of ﬁnding optimal controllers from
data has received considerable attention [8]–[19]. The proposed
solutions to this problem are quite varied, ranging from the use
of batch-form Riccati equations [9] to approaches that apply
reinforcement learning [8]. Additional noteworthy data-driven
control problems include predictive control [20]–[22], model
reference control [23], [24], and (intelligent) PID control [25],
[26] (for more references and classiﬁcations of data-driven
control techniques, we refer to the survey [27]).
In addition to control problems, also analysis problems have
been studied within a data-based framework. The authors of [28]
analyze the stability of an input/output system using time series
data. The papers [29]–[32] deal with data-based controllability
and observability analysis. Moreover, the problem of verifying
dissipativity on the basis of measured system trajectories has
been studied in [33]–[36].
A result that is becoming increasingly popular in the study
of data-driven problems is the so-called fundamental lemma by
Willems et al. [37]. This result roughly states that all possible
trajectories of a linear time-invariant system can be obtained
from any given trajectory whose input component is persistently
exciting. The fundamental lemma has clear implications for
systemidentiﬁcation.Indeed,itprovidescriteriaunderwhichthe
data are sufﬁciently informative to uniquely identify the system
model within a given model class. In addition, the result has
also been applied to data-driven control problems. The idea is
that control laws can be obtained directly from data, with the
underlying mechanism that the system is represented implicitly
by the so-called Hankel matrix of a measured trajectory. This
framework has led to several interesting control strategies, ﬁrst
in a behavioral setting [14], [38], [39], and more recently in the
context of state-space systems [22], [35], [36], [40]–[42].
0018-9286 © 2020 IEEE. Personal use is permitted, but republication/redistribution requires IEEE permission.
See https://www.ieee.org/publications/rights/index.html for more information.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 2

4754
IEEE T
All the above-mentioned approaches use persistently excit-
ing data in the control design, meaning that one could (hypo-
thetically) identify the system model from the same data. An
intriguing question is therefore the following—is it possible to
obtain a controller from data that are not informative enough
to uniquely identify the system? An afﬁrmative answer would
be remarkable, since it would highlight situations in which
data-driven control is more powerful than the combination of
system identiﬁcation and model-based control. On the other
hand, a negative answer would also be signiﬁcant, as it would
give a theoretic justiﬁcation for the use of persistently exciting
data for data-driven analysis and control.
To address the above question, this article introduces a gen-
eral framework to study data informativity problems for data-
driven analysis and control. Speciﬁcally, our contributions are
following.
1) Inspired by the concept of data informativity in system
identiﬁcation[1],[43],[44],weintroduceageneralnotion
of informativity for data-driven analysis and control.
2) We study the data-driven analysis of several system-
theoretic properties, such as stability, stabilizability, and
controllability. For each of these problems, we provide
necessary and sufﬁcient conditions under which the data
are informative for this property, i.e., conditions required
to ascertain the system’s property from data.
3) We study data-driven control problems, such as stabi-
lization by state feedback, stabilization by dynamic mea-
surement feedback, deadbeat control, and linear quadratic
regulation. In each of the cases, we give conditions under
which the data are informative for controller design.
4) For each of the studied control problems, we develop
methods to compute a controller from data, assuming that
the informativity conditions are satisﬁed.
This article has multiple noteworthy implications. First of
all, we show that for problems, such as stabilization by state
feedback, the corresponding informativity conditions on the data
are weaker than those for system identiﬁcation. This implies that
a stabilizing feedback can be obtained from data that are not
sufﬁciently informative to uniquely identify the system.
Moreover, for problems, such as linear quadratic regulation
(LQR), we show that the informativity conditions are essentially
the same as for system identiﬁcation. Therefore, our results pro-
vide a theoretic justiﬁcation for imposing the strong persistency
of excitation conditions in prior work on the LQR problem, such
as [14] and [40].
This article is organized as follows. In Section II, we introduce
the problem at a conceptual level. Subsequently, in Section III,
we provide data informativity conditions for controllability and
stabilizability. Section IV deals with data-driven control prob-
lems with input/state data. Next, Section V discusses control
problems where ouput data plays a role. Finally, Section VI
contains our conclusions and suggestions for future work.
II. PROBLEM FORMULATION
In this section, we will ﬁrst introduce the informativity frame-
work for data-driven analysis and control in a fairly abstract
manner.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
Let Σ be a model class, i.e., a given set of systems containing
the “true” system denoted by S. We assume that the “true”
system S is not known but that we have access to a set of
data D, which are generated by this system. In this article, we
are interested in assessing system-theoretic properties of S and
designing control laws for it from the data D.
Given the data D, we deﬁne ΣD ⊆Σ to be the set of all
systems that are consistent with the data D, i.e., that could also
have generated these data.
We ﬁrst focus on data-driven analysis. Let P be a system-
theoretic property. We will denote the set of all systems within
Σ having this property by ΣP.
Now suppose we are interested in the question whether our
“true” system S has the property P. As the only information
we have to base our answer on are the data D obtained from
the system, we can only conclude that the “true” system has
property P if all systems consistent with the data D have the
property P. This leads to the following deﬁnition.
Deﬁnition 1. (Informativity): We say that the data D are in-
formative for property P if ΣD ⊆ΣP.
Next, we illustrate the above abstract setup by an example.
Example 2: For given n and m, let Σ be the set of all discrete-
time linear input/state systems of the form
x(t + 1) = Ax(t) + Bu(t)
where x is the n-dimensional state and u is the m-dimensional
input. Let the “true” system S be represented by the matrices
(As, Bs).
An example of a data set D arises when considering data-
driven problems on the basis of input and state measurements.
Suppose that we collect input/state data on q time intervals
{0, 1, . . . , Ti} for i = 1, 2, . . . , q. Let
U i
−:=

ui(0)
ui(1)
· · ·
ui(Ti −1)

(1a)
Xi :=

xi(0)
xi(1)
· · ·
xi(Ti)

(1b)
denote the input and state data on the ith interval. By deﬁning
Xi
−:=

xi(0)
xi(1)
· · ·
xi(Ti −1)

(2a)
Xi
+ :=

xi(1)
xi(2)
· · ·
xi(Ti)

(2b)
we clearly have Xi
+ = AsXi
−+ BsU i
−for each i because the
“true” system is assumed to generate the data. Now, introduce
the notation
U−:=

U 1
−
· · ·
U q
−

,
X :=

X1
· · ·
Xq
(3a)
X−:=

X1
−
· · ·
Xq
−

,
X+ :=

X1
+
· · ·
Xq
+

.
(3b)
We then deﬁne the data as D := (U−, X). In this case, the set
ΣD is equal to Σ(U−,X) deﬁned by
Σ(U−,X) :=

(A, B) | X+ =

A
B
 
X−
U−

.
(4)
Clearly, we have (As, Bs) ∈ΣD.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 3

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
Suppose that we are interested in the system-theoretic prop-
erty P of stabilizability. The corresponding set ΣP is then equal
to Σstab deﬁned by
Σstab := {(A, B) | (A, B) is stabilizable}.
Then, the data (U−, X) are informative for stabilizability if
Σ(U−,X) ⊆Σstab. That is, if all systems consistent with the
input/state measurements are stabilizable.
In general, if the “true” system S can be uniquely determined
from the data D, i.e., ΣD = {S} and S have the property P, then
it is evident that the data D are informative for P. However, the
converse may not be true—ΣD might contain many systems, all
of which have property P. This article is interested in necessary
and sufﬁcient conditions for informativity of the data. Such
conditions reveal the minimal amount of information required to
assess the property P. A natural problem statement is therefore
the following.
Problem 1. (Informativity problem): Provide necessary and
sufﬁcient conditions on D under which the data are informative
for property P.
The above gives us a general framework to deal with data-
driven analysis problems. Such analysis problems will be the
main focus of Section III.
This article also deals with data-driven control problems.
The objective in such problems is the data-based design of
controllers such that the closed-loop system, obtained from the
interconnection of the “true” system S and the controller, has a
speciﬁed property.
As for the analysis problem, we have only the information
from the data to base our design on. Therefore, we can only guar-
antee our control objective if the designed controller imposes the
speciﬁed property when interconnected with any system from
the set ΣD.
For the framework to allow for data-driven control problems,
we will consider a system-theoretic property P(K) that depends
on a given controller K. For properties such as these, we have
the following variant of informativity.
Deﬁnition 3. (Informativity for control): We say that the
data D are informative for the property P(·) if there exists a
controller K such that ΣD ⊆ΣP(K).
Example 4: For systems and data such as in Example 2,
we can take the controller K = K ∈Rm×n and the property
P(K) : “interconnection with the state feedback K yields a
stable closed-loop system.” The corresponding set of systems
ΣP(K) is equal to ΣK deﬁned by
ΣK = {(A, B) | A + BK is stable}.1
The ﬁrst step in any data-driven control problem is to deter-
mine whether it is possible to obtain a suitable controller from
given data. This leads to the following informativity problem.
Problem 2. (Informativity problem for control): Provide
necessary and sufﬁcient conditions on D under which there
exists a controller K such that the data are informative for
property P(K).
1We say that a matrix is stable if all its eigenvalues are contained in the open
unit disk.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4755
The second step of data-driven control involves the design
of a suitable controller. In terms of our framework, this can be
stated as follows.
Problem 3. (Control design problem): Under the assump-
tion that the data D are informative for property P(·), ﬁnd a
controller K such that ΣD ⊆ΣP(K).
As stated in the introduction, we will highlight the strength
of this framework by solving multiple problems. We stress that
throughout this article it is assumed that the data are given and
are not corrupted by noise.
III. DATA-DRIVEN ANALYSIS
In this section, we will study data-driven analysis of control-
lability and stabilizability given input and state measurements.
As in Example 2, consider the discrete-time linear system
x(t + 1) = Asx(t) + Bsu(t).
(5)
We will consider data consisting of input and state measure-
ments. We deﬁne the matrices U−and X as in (3a) and deﬁne
X−and X+ as in (3b). The set of all systems compatible with
these data was introduced in (4). In order to stress that we deal
with input/state data, we rename it here as
Σi/s :=

(A, B) | X+ =

A
B
 
X−
U−

.
(6)
Note that the deﬁning equation of (6) is a system of linear
equations in the unknowns A and B. The solution space of the
corresponding homogeneous equations is denoted by Σ0
i/s and
is equal to
Σ0
i/s :=

(A0, B0) | 0 =

A0
B0
 
X−
U−

.
(7)
We consider the problem of data-driven analysis for systems
of the form (5). If (As, Bs) is the only system that explains the
data, data-driven analysis could be performed by ﬁrst identifying
this system and then analyzing its properties. It is therefore of
interest to know under which conditions there is only one system
that explains the data.
Deﬁnition 5: We say that the data (U−, X) are informative
for system identiﬁcation if Σi/s = {(As, Bs)}.
It is straightforward to derive the following result.
Proposition 6: The data (U−, X) are informative for system
identiﬁcation if and only if
rank

X−
U−

= n + m.
(8)
Furthermore, if (8) holds, there exists a right inverse2 [V1
V2]
such that

X−
U−

[V1
V2] =

I
0
0
I

(9)
and for any such right inverse As = X+V1 and Bs = X+V2.
2Note that 
V1
V2
	
is not unique whenever T > n + m.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 4

4756
IEEE T
As we will show in this section, the condition (8) is not
necessaryfordata-drivenanalysisingeneral.Wenowproceedby
studying data-driven analysis of controllability and stabilizabil-
ity. Recall the Hautus test [45, Th. 3.13] for controllability—a
system (A, B) is controllable if and only if
rank

A −λI
B

= n
(10)
for all λ ∈C. For stabilizability, we require that (10) holds for
all λ outside the open unit disk.
Now, we introduce the following sets of systems:
Σcont := {(A, B) | (A, B) is controllable}
Σstab := {(A, B) | (A, B) is stabilizable}.
Using Deﬁnition 1, we obtain the notions of informativity for
controllability and stabilizability. To be precise:
Deﬁnition 7: We say that the data (U−, X) are informative
for controllability if Σi/s ⊆Σcont and informative for stabiliz-
ability if Σi/s ⊆Σstab.
In the following theorem, we give necessary and sufﬁcient
conditions for the above notions of informativity. The result is
remarkable as only data matrices are used to assess controllabil-
ity and stabilizability.
Theorem 8. (Data-driven Hautus tests): The data (U−, X)
are informative for controllability if and only if
rank(X+ −λX−) = n ∀λ ∈C.
(11)
Similarly, the data (U−, X) are informative for stabilizability if
and only if
rank(X+ −λX−) = n ∀λ ∈C with |λ| ≥1.
(12)
Before proving the theorem, we will discuss some of its
implications. We begin with computational issues.
Remark 9: Similar to the classical Hautus test, (11) and (12)
can be veriﬁed by checking the rank for ﬁnitely many complex
numbers λ. Indeed, (11) is equivalent to rank(X+) = n and
rank(X+ −λX−) = n
for all λ̸ = 0 with λ−1 ∈σ(X−X†
+), where X†
+ is any right
inverse of X+. Here, σ(M) denotes the spectrum, i.e., set of
eigenvalues of the matrix M. Similarly, (12) is equivalent to
rank(X+ −X−) = n and
rank(X+ −λX−) = n
for all λ̸ = 1 with (λ −1)−1 ∈σ(X−(X+ −X−)†), where
(X+ −X−)† is any right inverse of X+ −X−.
A noteworthy point to mention is that there are situations in
which we can conclude controllability/stabilizability from the
data without being able to identify the “true” system uniquely,
as illustrated next.
Example 10: Suppose that n = 2, m = 1, q = 1, T1 = 2 and
we obtain the data
X =

0
1
0
0
0
1

and U−= [1 0].
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
This implies that
X+ =

1
0
0
1

and X−=

0
1
0
0

.
Clearly, by Theorem 8 we see that these data are informative for
controllability, as
rank

1
−λ
0
1

= 2 ∀λ ∈C.
As all systems explaining the data are controllable, we conclude
that the “true” system is controllable. It is worthwhile to note
that the data are not informative for system identiﬁcation, as
Σi/s =


0
a1
1
a2

,

1
0

| a1, a2 ∈R

.
(13)
Proof of Theorem 8: We will only prove the characterization
of informativity for controllability. The proof for stabilizability
uses very similar arguments, and is hence omitted.
Note that the condition (11) is equivalent to the implication
z ∈Cn, λ ∈C and z∗X+ = λz∗X−=⇒z = 0.
(14)
Suppose that the implication (14) holds. Let (A, B) ∈Σi/s and
suppose that z∗[A −λI
B] = 0. We want to prove that z = 0.
Note that z∗[A −λI
B] = 0 implies that
z∗
A −λI
B
 
X−
U−

= 0
or equivalently z∗X+ = λz∗X−. This means that z = 0 by
(14). We conclude that (A, B) is controllable, i.e., (U−, X) are
informative for controllability.
Conversely, suppose that (U−, X) are informative for con-
trollability. Let z ∈Cn and λ ∈C be such that z∗X+ =
λz∗X−. This implies that for all (A, B) ∈Σi/s, we have
z∗
A
B
 
X−
U−

= λz∗X−. In other words
z∗
A −λI
B
 
X−
U−

= 0.
(15)
We now distinguish two cases—namely, the case that λ is
real, and the case that λ is complex. First, suppose that λ is real.
Without loss of generality, z is real. We want to prove that z = 0.
Suppose on the contrary that z̸ = 0 and z⊤z = 1. We deﬁne the
(real) matrices
¯A := A −zz⊤(A −λI) and ¯B := B −zz⊤B.
In view of (15), we ﬁnd that ( ¯A, ¯B) ∈Σi/s. Moreover
z⊤¯A = z⊤A −z⊤(A −λI) = λz⊤
and
z⊤¯B = z⊤B −z⊤B = 0.
This means that
z⊤
¯A −λI
¯B

= 0.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 5

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
However, this is a contradiction as ( ¯A, ¯B) is controllable by the
hypothesis that (U−, X) are informative for controllability. We
conclude that z = 0, which shows that (14) holds for the case
that λ is real.
Second, consider the case that λ is complex. We write z as
z = p + iq, where p, q ∈Rn and i denotes the imaginary unit. If
p and q are linearly dependent, then p = αq or q = βp for α, β ∈
R. If p = αq then substitution of z = (α + i)q into z∗X+ =
λz∗X−yields
(α −i)q⊤X+ = λ(α −i)q⊤X−
that is, q⊤X+ = λq⊤X−. As q⊤X+ is real and λ is complex, we
must have q⊤X+ = 0 and q⊤X−= 0. This means that z∗X+ =
z∗X−= 0, hence, z∗X+ = μz∗X−for any real μ, which means
that z = 0 by case 1. Using the same arguments, we can show
that z = 0 if q = βp.
It sufﬁces to prove now that p and q are linearly dependent.
Suppose on the contrary that p and q are linearly independent.
Since λ is complex, n ≥2. Therefore, by linear independence
of p and q, there exist η, ζ ∈Rn such that

p⊤
q⊤
 
η
ζ

=

1
0
0
−1

.
We now deﬁne the real matrices ¯A and ¯B as

¯A
¯B

:=

A
B

−

η
ζ

⎡
⎣Re

z∗
A −λI
B

Im

z∗
A −λI
B

⎤
⎦.
By (15) we have ( ¯A, ¯B) ∈Σi/s. Next, we compute
z∗
¯A
¯B

= z∗
A
B

−

1
i

⎡
⎣Re

z∗
A −λI
B

Im

z∗
A −λI
B

⎤
⎦
= z∗
A
B

−z∗
A −λI
B

= z∗
λI
0

.
This implies that z∗
¯A −λI
¯B

= 0. Using the fact that
( ¯A, ¯B) is controllable, we conclude that z = 0. This is a contra-
diction with the fact that p and q are linearly independent. Thus,
p and q are linearly dependent and therefore, implication (14)
holds. This proves the theorem.
■
In addition to controllability and stabilizability, we can also
study the stability of an autonomous system of the form
x(t + 1) = Asx(t).
(16)
To this end, let X denote the matrix of state measurements
obtained from (16), as deﬁned in (3a). The set of all autonomous
systems compatible with these data is
Σs := {A | X+ = AX−} .
Then, we say the data X are informative for stability if any
matrix A ∈Σs is stable, i.e., Schur. Using Theorem 8, we can
show that stability can only be concluded if the “true” system
can be uniquely identiﬁed.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4757
Corollary 11: The data X are informative for stability if and
only if X−has full row rank and X+X†
−is stable for any right
inverse X†
−, equivalently Σs = {As} and As = X+X†
−is stable.
Proof: Since the “if” part is evident, we only prove the “only
if” part. By taking B = 0, it follows from Theorem 8 that the
data X are informative for stability if and only if
rank(X+ −λX−) = n ∀λ ∈C with |λ| ⩾1.
(17)
Let z be such that z⊤X−= 0. Take A ∈Σs and λ > 1 such that
λ is not an eigenvalue of A. Note that
z⊤(A −λI)−1(X+ −λX−) = z⊤X−= 0.
Since rank(X+ −λX−) = n, we may conclude that z = 0.
Hence, X−has full row rank. Therefore, Σs = {As} where
As = X+X†
−for any right inverse X†
−and As is stable.
■
Note that there is a subtle but important difference between
the characterizations (12) and (17). For the ﬁrst, the data X
are assumed to be generated by a system with inputs, whereas
the data for the second characterization are generated by an
autonomous system.
IV. CONTROL USING INPUT AND STATE DATA
In this section, we will consider various state feedback control
problems on the basis of input/state measurements. First, we
will consider the problem of data-driven stabilization by static
state feedback, where the data consist of input and state mea-
surements. As described in the problem statement we will look
at the informativity and design problems separately as special
cases of Problems 2 and 3. We will then use similar techniques
to obtain a result for deadbeat control.
After this, we will shift toward the linear quadratic regulator
problem, where we wish to ﬁnd a stabilizing feedback that
additionally minimizes a speciﬁed quadratic cost.
A. Stabilization by State Feedback
In what follows, we will consider the problem of ﬁnding a
stabilizing controller for the system (5), using only the data
(U−, X). To this end, we deﬁne the set of systems (A, B) that
are stabilized by a given K
ΣK := {(A, B) | A + BK is stable}.
In addition, recall the set Σi/s as deﬁned in (6) and Σ0
i/s from
(7). In line with Deﬁnition 3, we obtain the following notion of
informativity for stabilization by state feedback.
Deﬁnition 12: We say that the data (U−, X) are informative
for stabilization by state feedback if there exists a feedback gain
K such that Σi/s ⊆ΣK.
Remark 13: At this point, one may wonder about the rela-
tion between informativity for stabilizability (as in Section III)
and informativity for stabilization. It is clear that (U−, X) are
informative for stabilizability if (U−, X) are informative for
stabilization by state feedback. However, the reverse statement
does not hold in general. This is due to the fact that all systems
(A, B) in Σi/s may be stabilizable, but there may not be a
common feedback gain K such that A + BK is stable for all of
these systems. Note that the existence of a common stabilizing
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 6

4758
IEEE T
K for all systems in Σi/s is essential, since there is no way to
distinguish between the systems in Σi/s based on the given data
(U−, X).
The following example further illustrates the difference be-
tween informativity for stabilizability and informativity for
stabilization.
Example 14: Consider the scalar system
x(t + 1) = u(t)
where x, u ∈R. Suppose that q = 1, T1 = 1 and x(0) = 0,
u(0) = 1 and x(1) = 1. This means that U−= [1] and X =
[0 1]. It can be shown that Σi/s = {(a, 1) | a ∈R}. Clearly, all
systems in Σi/s are stabilizable, i.e., Σi/s ⊆Σstab. Nonetheless,
the data are not informative for stabilization. This is because
the systems (−1, 1) and (1,1) in Σi/s cannot be stabilized by
the same controller of the form u(t) = Kx(t). We conclude
that informativity of the data for stabilizability does not imply
informativity for stabilization by state feedback.
The notion of informativity for stabilization by state feedback
is a speciﬁc example of informativity for control. As described
in Problem 2, we will ﬁrst ﬁnd necessary and sufﬁcient condi-
tions for informativity for stabilization by state feedback. After
this, we will design a corresponding controller, as described in
Problem 3.
In order to be able to characterize informativity for stabiliza-
tion, we ﬁrst state the following lemma.
Lemma 15: Suppose that the data (U−, X) are informative
for stabilization by state feedback, and let K be a feedback gain
such that Σi/s ⊆ΣK. Then A0 + B0 K = 0 for all (A0, B0) ∈
Σ0
i/s. Equivalently
im

I
K

⊆im

X−
U−

.
Proof: We ﬁrst prove that A0 + B0 K is nilpotent for all
(A0, B0) ∈Σ0
i/s. By hypothesis, A + BK is stable for all
(A, B) ∈Σi/s. Let (A, B) ∈Σi/s and (A0, B0) ∈Σ0
i/s and de-
ﬁne the matrices F := A + BK and F0 := A0 + B0 K. Then,
the matrix F + αF0 is stable for all α ⩾0. By dividing by α, it
follows that, for all α ⩾1, the spectral radius of the matrix
Mα := 1
αF + F0
is smaller than 1/α. From the continuity of the spectral radius
by taking the limit as α tends to inﬁnity, we see that F0 = A0 +
B0 K is nilpotent for all (A0, B0) ∈Σ0
i/s. Note that we have
((A0 + B0 K)T A0, (A0 + B0 K)T B0) ∈Σ0
i/s
whenever (A0, B0) ∈Σ0
i/s. This means that (A0 + B0 K)T
(A0 + B0 K) is nilpotent. Since the only symmetric nilpotent
matrix is the zero matrix, we see that A0 + B0K = 0 for all
(A0, B0) ∈Σ0
i/s. This is equivalent to
ker

X⊤
−
U ⊤
−

⊆ker

I
K⊤
which is equivalent to im

I
K

⊆im

X−
U−

.
■
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
The previous lemma is instrumental in proving the follow-
ing theorem that gives necessary and sufﬁcient conditions for
informativity for stabilization by state feedback.
Theorem 16: The data (U−, X) are informative for stabiliza-
tion by state feedback if and only if the matrix X−has full row
rank and there exists a right inverse X†
−of X−such that X+X†
−
is stable.
Moreover, K is such that Σi/s ⊆ΣK if and only if K =
U−X†
−, where X†
−satisﬁes the above properties.
Proof: To prove the “if” part of the ﬁrst statement, suppose
that X−has full row rank and there exists a right inverse X†
−of
X−such that X+X†
−is stable. We deﬁne K := U−X†
−. Next,
we see that
X+X†
−= [A B]

X−
U−

X†
−= A + BK
(18)
for all (A, B) ∈Σi/s. Therefore, A + BK is stable for all
(A, B) ∈Σi/s, i.e., Σi/s ⊆ΣK. We conclude that the data
(U−, X) are informative for stabilization by state feedback,
proving the “if” part of the ﬁrst statement. Since K = U−X†
−is
such that Σi/s ⊆ΣK, we have also proven the “if” part of the
second statement as a byproduct.
Next, to prove the “only if” part of the ﬁrst statement, suppose
that the data (U−, X) are informative for stabilization by state
feedback. Let K be such that A + BK is stable for all (A, B) ∈
Σi/s. By Lemma 15 we know that
im

I
K

⊆im

X−
U−

.
This implies that X−has full row rank and there exists a right
inverse X†
−such that

I
K

=

X−
U−

X†
−.
(19)
By (18), we obtain A + BK = X+X†
−, which shows that
X+X†
−is stable. This proves the “only if” part of the ﬁrst
statement. Finally, by (19), the stabilizing feedback gain K is
indeed of the form K = U−X†
−, which also proves the “only if”
part of the second statement.
■
Theorem 16 gives a characterization of all data that are
informative for stabilization by state feedback and provides a
stabilizing controller. Nonetheless, the procedure to compute
this controller might not be entirely satisfactory since it is not
clear how to ﬁnd a right inverse of X−that makes X+X†
−stable.
In general, X−has many right inverses, and X+X†
−can be stable
or unstable depending on the particular right inverse X†
−. To deal
with this problem and to solve the design problem, we give a
characterization of informativity for stabilization in terms of
linear matrix inequalities (LMIs). The feasibility of such LMIs
can be veriﬁed using standard methods.
Theorem 17: The data (U−, X) are informative for stabi-
lization by state feedback if and only if there exists a matrix
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 7

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
Θ ∈RT ×n satisfying
X−Θ = (X−Θ)⊤
and

X−Θ
X+Θ
Θ⊤X⊤
+
X−Θ

> 0.
(20)
Moreover, K
satisﬁes Σi/s ⊆ΣK
if and only if K =
U−Θ(X−Θ)−1 for some matrix Θ satisfying (20).
Remark 18: To the best of our knowledge, LMI conditions
for data-driven stabilization were ﬁrst studied in [40]. In fact,
the LMI (20) is the same as that of [40, Th. 3]. However, an
important difference is that the results in [40] assume that the
input u is persistently exciting of sufﬁciently high order. In
contrast, Theorem 17, as well as Theorem 16, does not require
such conditions. The characterization (20) provides the minimal
conditions on the data under which it is possible to obtain a
stabilizing controller.
Example 19: Consider an unstable system of the form (5),
where As and Bs are given by
As =

1.5
0
1
0.5

,
Bs =

1
0

.
We collect data from this system on a single time interval from
t = 0 until t = 2, which results in the data matrices
X =

1
0.5
−0.25
0
1
1

,
U−= [−1
−1].
Clearly, the matrix X−is square and invertible, and it can be
veriﬁed that
X+X−1
−
=

0.5
−0.5
1
0.5

is stable, since its eigenvalues are 1
2(1 ±
√
2i). We conclude by
Theorem 16 that the data (U−, X) are informative for stabiliza-
tion by state feedback. The same conclusion can be drawn from
Theorem 17 since
Θ =

1
−1
0
2

solves (20). Next, we can conclude from either Theorem 16 or
Theorem 17 that the stabilizing feedback gain in this example
is unique, and given by K = U−X−1
−
= [−1
−0.5]. Finally,
it is worth noting that the data are not informative for system
identiﬁcation. In fact, (A, B) ∈Σi/s if and only if
A =

1.5 + a1
0.5a1
1 + a2
0.5 + 0.5a2

,
B =

1 + a1
a2

for some a1, a2 ∈R.
Proof of Theorem 17: To prove the “if” part of the ﬁrst state-
ment, suppose that there exists a Θ satisfying (20). In particular,
this implies that X−Θ is symmetric positive deﬁnite. Therefore,
X−has full row rank. By taking a Schur complement and
multiplying by −1, we obtain
X+Θ(X−Θ)−1(X−Θ)(X−Θ)−1Θ⊤X⊤
+ −X−Θ < 0.
Since X−Θ is positive deﬁnite, this implies that X+Θ(X−Θ)−1
is stable. In other words, there exists a right inverse X†
−:=
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4759
Θ(X−Θ)−1 of X−such that X+X†
−is stable. By Theorem
16, we conclude that (U−, X) are informative for stabilization
by state feedback, proving the “if” part of the ﬁrst statement.
Using Theorem 16 once more, we see that K := U−Θ(X−Θ)−1
stabilizes all systems in Σi/s, which in turn proves the “if” part
of the second statement.
Subsequently, to prove the “only if” part of the ﬁrst statement,
suppose that the data (U−, X) are informative for stabilization
by state feedback. Let K be any feedback gain such that Σi/s ⊆
ΣK. By Theorem 16, X−has full row rank and K is of the
form K = U−X†
−, where X†
−is a right inverse of X−such that
X+X†
−is stable. The stability of X+X†
−implies the existence
of a symmetric positive deﬁnite matrix P such that
(X+X†
−)P(X+X†
−)⊤−P < 0.
Next, we deﬁne Θ := X†
−P and note that
X+ΘP −1(X+Θ)⊤−P < 0.
Via the Schur complement, we conclude that

P
X+Θ
Θ⊤X⊤
+
P

> 0.
Since X−X†
−= I, we see that P = X−Θ, which proves the
“only if” part of the ﬁrst statement. Finally, by deﬁnition of Θ,
we have X†
−= ΘP −1 = Θ(X−Θ)−1. Recall that K = U−X†
−,
which shows that K is of the form K = U−Θ(X−Θ)−1 for Θ
satisfying (20). This proves the “only if” part of the second
statement and hence the proof is complete.
■
In addition to the stabilizing controllers discussed in Theo-
rems 16 and 17, we may also look for a controller of the form
u(t) = Kx(t) that stabilizes the system in ﬁnite time. Such a
controller is called a deadbeat controller and is characterized
by the property that (As + BsK)tx0 = 0 for all t ⩾n and
all x0 ∈Rn. Thus, K is a deadbeat controller if and only if
As + BsK is nilpotent. Now, for a given matrix K deﬁne
Σnil
K := {(A, B) | A + BK is nilpotent}.
Then, analogous to the deﬁnition of informativity for stabi-
lization by state feedback, we have the following deﬁnition of
informativity for deadbeat control.
Deﬁnition 20: We say that the data (U−, X) are informative
for deadbeat control if there exists a feedback gain K such that
Σi/s ⊆Σnil
K.
Similar to Theorem 16, we obtain the following necessary and
sufﬁcient conditions for informativity for deadbeat control.
Theorem 21: The data (U−, X) are informative for deadbeat
control if and only if the matrix X−has full row rank and there
exists a right inverse X†
−of X−such that X+X†
−is nilpotent.
Moreover, if this condition is satisﬁed then the feedback gain
K := U−X†
−yields a deadbeat controller, i.e., Σi/s ⊆Σnil
K.
Remark 22: In order to compute a suitable right inverse X†
−
such that X+X†
−is nilpotent, we can proceed as follows. Since
X−has full row rank, we have T ⩾n. We now distinguish two
cases—T = n and T > n. In the former case, X−is nonsingular
and hence X+X−1
−
is nilpotent. In the latter case, there exist
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 8

4760
IEEE T
matrices F ∈RT ×n and G ∈RT ×(T −n) such that [F
G] is
nonsingular and X−[F
G] = [In
0n×(T −n)]. Note that X†
−
is a right inverse of X−if and only if X†
−= F + GH for
some H ∈R(T −n)×n. Finding a right inverse X†
−such that
X+X†
−is nilpotent, therefore, amounts to ﬁnding H such that
X+F + X+GH is nilpotent, i.e., has only zero eigenvalues.
Such a matrix H can be computed by invoking [45, Ths.
3.29 3.32] for the pair (X+F, X+G) and the stability domain
Cg = {0}.
B. Informativity for Linear Quadratic Regulation
Consider the discrete-time linear system (5). Let xx0,u(·) be
the state sequence of (5) resulting from the input u(·) and initial
condition x(0) = x0. We omit the subscript and simply write
x(·) whenever the dependence on x0 and u is clear from the
context.
Associated to system (5), we deﬁne the quadratic cost
functional
J(x0, u) =
∞

t=0
x⊤(t)Qx(t) + u⊤(t)Ru(t)
(21)
where Q = Q⊤is positive semideﬁnite and R = R⊤is positive
deﬁnite. Then, the linear quadratic regulator (LQR) problem is
the following.
Problem 4. (LQR): Determine for every initial condition x0
an input u∗, such that limt→∞xx0,u∗(t) = 0, and the cost func-
tional J(x0, u) is minimized under this constraint.
Such an input u∗is called optimal for the given x0. Of
course, an optimal input does not necessarily exist for all x0.
We say that the linear quadratic regulator problem is solvable
for (A, B, Q, R) if for every x0 there exists an input u∗such
that:
1) the cost J(x0, u∗) is ﬁnite;
2) the limit limt→∞xx0,u∗(t) = 0;
3) the input u∗minimizes the cost functional, i.e.,
J(x0, u∗) ≤J(x0, ¯u)
for all ¯u such that limt→∞xx0,¯u(t) = 0.
In the sequel, we will require the notion of observable eigen-
values. Recall from e.g. [45, Sec. 3.5] that an eigenvalue λ of A
is (Q, A)-observable if
rank

A −λI
Q

= n.
The following theorem provides necessary and sufﬁcient
conditions for the solvability of the linear quadratic regulator
problem for (A, B, Q, R). This theorem is the discrete-time
analogue to the continuous-time case stated in [45, Th. 10.18].
Theorem 23: Let Q = Q⊤be positive semideﬁnite and R =
R⊤be positive deﬁnite. Then the following statements hold.
i) If (A, B) is stabilizable, there exists a unique largest real
symmetric solution P + to the discrete-time algebraic
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
Riccati equation (DARE)
P = A⊤PA −A⊤PB(R + B⊤PB)−1B⊤PA + Q
(22)
in the sense that P + ⩾P for every real symmetric P
satisfying (22). The matrix P + is positive semideﬁnite.
ii) If, in addition to stabilizability of (A, B), every eigen-
value of A on the unit circle is (Q, A)-observable then for
every x0 a unique optimal input u∗exists. Furthermore,
this input sequence is generated by the feedback law
u = Kx, where
K := −(R + B⊤P +B)−1B⊤P +A.
(23)
Moreover, the matrix A + BK is stable.
iii) In fact, the linear quadratic regulator problem is solvable
for (A, B, Q, R) if and only if (A, B) is stabilizable
and every eigenvalue of A on the unit circle is (Q, A)-
observable.
If the LQR problem is solvable for (A, B, Q, R), we say that
K given by (23) is the optimal feedback gain for (A, B, Q, R).
Now, for any given K we deﬁne ΣQ,R
K
as the set of all
systems of the form (5) for which K is the optimal feedback
gain corresponding to Q and R, i.e.,
ΣQ,R
K
:= {(A, B) | K is the optimal gain for (A, B, Q, R)}.
This gives rise to another notion of informativity in line with
Deﬁnition 3. Again, let Σi/s be given by (6).
Deﬁnition 24: Given matrices Q and R, we say that the data
(U−, X) are informative for linear quadratic regulation if there
exists K such that Σi/s ⊆ΣQ,R
K
.
In order to provide necessary and sufﬁcient conditions for
the corresponding informativity problem, we need the following
auxiliary lemma.
Lemma 25: Let Q = Q⊤be positive semideﬁnite and R =
R⊤be positive deﬁnite. Suppose the data (U−, X) are informa-
tive for linear quadratic regulation. Let K be such that Σi/s ⊆
ΣQ,R
K
. Then, there exist a square matrix M and a symmetric
positive semideﬁnite matrix P + such that for all (A, B) ∈Σi/s
M = A + BK
(24)
P + = A⊤P +A −A⊤P +B(R + B⊤P +B)−1B⊤P +A + Q
(25)
P + −M ⊤P +M = K⊤RK + Q
(26)
K = −(R + B⊤P +B)−1B⊤P +A.
(27)
Proof: Since the data (U−, X) are informative for linear
quadratic regulation, A + BK is stable for every (A, B) ∈
Σi/s. By Lemma 15, this implies that A0 + B0 K = 0 for all
(A0, B0) ∈Σ0
i/s. Thus, there exists M such that M = A + BK
for all (A, B) ∈Σi/s. For the rest, note that Theorem 23 implies
that for every (A, B) ∈Σi/s there exists P +
(A,B) satisfying the
DARE
P +
(A,B) = A⊤P +
(A,B)A
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 9

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
−A⊤P +
(A,B)B(R + B⊤P +
(A,B)B)−1B⊤P +
(A,B)A + Q
(28)
such that
K = −(R + B⊤P +
(A,B)B)−1B⊤P +
(A,B)A.
(29)
It is important to note that, although K is independent of the
choice of (A, B), the matrix P +
(A,B) might depend on (A, B).
We will, however, show that also P +
(A,B) is independent of the
choice of (A, B).
By rewriting (28), we see that
P +
(A,B) −M ⊤P +
(A,B)M = K⊤RK + Q.
(30)
Since M is stable, P +
(A,B) is the unique solution to the discrete-
time Lyapunov equation (30) (see e.g., [46, Sec. 6]). Moreover,
since M and K do not depend on the choice of (A, B) ∈Σi/s, it
indeed follows that P +
(A,B) does not depend on (A, B). It follows
from (28)–(30) that P + := P +
(A,B) satisﬁes (25)–(27).
■
The following theorem solves the informativity problem for
linear quadratic regulation.
Theorem 26: Let Q = Q⊤be positive semideﬁnite and R =
R⊤be positive deﬁnite. Then, the data (U−, X) are informative
for linear quadratic regulation if and only if at least one of the
following two conditions hold.
i) The data (U−, X) are informative for system identiﬁ-
cation, i.e., Σi/s = {(As, Bs)}, and the linear quadratic
regulator problem is solvable for (As, Bs, Q, R). In this
case, the optimal feedback gain K is of the form (23)
where P + is the largest real symmetric solution to (22).
ii) For all (A, B) ∈Σi/s we have A = As. Moreover, As is
stable, QAs = 0, and the optimal feedback gain is given
by K = 0.
Remark 27: Condition (ii) of Theorem 26 is a pathological
case in which A is stable and QA = 0 for all matrices A that
are compatible with the data. Since x(t) ∈im A for all t > 0,
we have Qx(t) = 0 for all t > 0 if the input function is chosen
as u = 0. Additionally, since A is stable, this shows that the
optimal input is equal to u∗= 0. If we set aside condition (ii),
the implication of Theorem 26 is the following: if the data
are informative for linear quadratic regulation they are also
informative for system identiﬁcation.
At ﬁrst sight, this might seem like a negative result in the sense
that data-driven LQR is only possible with data that are also
informative enough to uniquely identify the system. However,
at the same time, Theorem 26 can be viewed as a positive result
in the sense that it provides fundamental justiﬁcation for the data
conditions imposed in e.g., [40]. Indeed, in [40] the data-driven
inﬁnite horizon LQR problem3 is solved using input/state data
undertheassumptionthattheinputispersistentlyexcitingofsuf-
ﬁciently high order. Under the latter assumption, the input/state
data are informative for system identiﬁcation, i.e., the matrices
As and Bs can be uniquely determined from data. Theorem 26
3Note that the authors of [40] formulate this problem as the minimization of
the H2-norm of a certain transfer matrix.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4761
justiﬁes such a strong assumption on the richness of data in
data-driven linear quadratic regulation.
The data-driven ﬁnite horizon LQR problem was solved un-
der a persistency of excitation assumption in [14]. Our results
suggest that, in this case, informativity for system identiﬁcation
is necessary for data-driven LQR, although further analysis is
required to prove this claim.
Proof of Theorem 26: We ﬁrst prove the “if” part. Sufﬁ-
ciency of the condition (i) readily follows from Theorem 23.
To prove the sufﬁciency of the condition (ii), assume that the
matrix A is stable and QA = 0 for all (A, B) ∈Σi/s. By the
discussion following Theorem 26, this implies that u∗= 0 for
all (A, B) ∈Σi/s. Hence, for K = 0 we have Σi/s ⊆ΣQ,R
K
, i.e.,
the data are informative for linear quadratic regulation.
To prove the “only if” part, suppose that the data (U−, X) are
informative for linear quadratic regulation. From Lemma 25,
we know that there exist M and P + satisfying (24)–(27) for all
(A, B) ∈Σi/s. By substituting (27) into (25) and using (24), we
obtain
A⊤P +M = P + −Q.
(31)
In addition, it follows from (27) that −(R + B⊤P +B)K =
B⊤P +A. By using (24), we have
B⊤P +M = −RK.
(32)
Since (31) and (32) hold for all (A, B) ∈Σi/s, we have that

A⊤
0
B⊤
0

P +M = 0
for all (A0, B0) ∈Σ0
i/s. Note that (FA0, FB0) ∈Σ0
i/s for all
F ∈Rn×n whenever (A0, B0) ∈Σ0
i/s. This means that

A⊤
0
B⊤
0

F ⊤P +M = 0
for
all
F ∈Rn×n.
Therefore,
either
[A0
B0] = 0
for
all (A0, B0) ∈Σ0
i/s or P +M = 0. The former is equiv-
alent to Σ0
i/s = {0}. In this case, we see that the data
(U−, X) are informative for system identiﬁcation, equiva-
lently Σi/s = {(As, Bs)}, and the LQR problem is solvable
for (As, Bs, Q, R). Therefore, condition (i) holds. On the other
hand, if P +M = 0 then we have
0 = P +M = P +(A + BK)
= P + 
A −B(R + B⊤P +B)−1B⊤P +A

=

I −P +B(R + B⊤P +B)−1B⊤
P +A.
for all (A, B) ∈Σi/s. From the identity
(I + P +BR−1B⊤)−1 = I −P +B(R + B⊤P +B)−1B⊤
we see that P +A = 0 for all (A, B) ∈Σi/s. Then, it follows
from (27) that K = 0. Since A0 + B0K = 0 for all (A0, B0) ∈
Σ0
i/s due to Lemma 15, we see that A0 must be zero. Hence, we
have A = As for all (A, B) ∈Σi/s and As is stable. Moreover,
it follows from (31) that P + = Q. Therefore, QAs = 0. In other
words, condition (ii) is satisﬁed, which proves the theorem. ■
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 10

4762
IEEE T
Theorem 26 gives necessary and sufﬁcient conditions under
which the data are informative for linear quadratic regulation.
However, it might not be directly clear how these conditions can
be veriﬁed given input/state data. Therefore, in what follows,
we rephrase the conditions of Theorem 26 in terms of the data
matrices X and U−.
Theorem 28: Let Q = Q⊤be positive semideﬁnite and
R = R⊤be positive deﬁnite. Then, the data (U−, X) are in-
formative for linear quadratic regulation if and only if at least
one of the following two conditions hold.
i) The data (U−, X) are informative for system identiﬁ-
cation. Equivalently, there exists [V1
V2] such that (9)
holds. Moreover, the linear quadratic regulator problem
is solvable for (As, Bs, Q, R), where As = X+V1 and
Bs = X+V2.
ii)
There exists Θ ∈RT ×n such that X−Θ = (X−Θ)⊤,
U−Θ = 0

X−Θ
X+Θ
Θ⊤X⊤
+
X−Θ

> 0
(33)
and QX+Θ = 0.
Proof: The equivalence of condition (i) of Theorem 26 and
condition (i) of Theorem 28 is obvious. It remains to be shown
that condition (ii) of Theorem 26 and condition (ii) of Theo-
rem 28 are equivalent as well. To this end, suppose that there
exists a matrix Θ ∈RT ×n such that the conditions of (ii) holds.
By Theorem 17, we have Σi/s ⊆ΣK for K = 0, i.e., A is stable
for all (A, B) ∈Σi/s. In addition, note that
QX+Θ(X−Θ)−1 = Q[A B]

X−
U−

Θ(X−Θ)−1 = QA
(34)
for all (A, B) ∈Σi/s. This shows that QA = 0 and there-
fore that condition (ii) of Theorem 26 holds. Conversely, sup-
pose that A is stable and QA = 0 for all (A, B) ∈Σi/s. This
implies that K = 0 is a stabilizing controller for all (A, B) ∈
Σi/s. By Theorem 17, there exists a matrix Θ ∈RT ×n satisfying
the ﬁrst three conditions of (ii). Finally, it follows from QA = 0
and (34) that Θ also satisﬁes the fourth equation of (ii). This
proves the theorem.
■
C. From Data to LQ Gain
In this section, our goal is to devise a method in order to
compute the optimal feedback gain K directly from the data. For
this, we will employ ideas from the study of Riccati inequalities
(see e.g, [47]).
The following theorem asserts that P + as in Lemma 25 can
be found as the unique solution to an optimization problem
involving only the data. Furthermore, the optimal feedback gain
K can subsequently be found by solving a set of linear equations.
Theorem 29: Let Q = Q⊤⩾0 and R = R⊤> 0. Suppose
that the data (U−, X) are informative for linear quadratic regu-
lation. Consider the linear operator P →L(P) deﬁned by
L(P) := X⊤
−PX−−X⊤
+PX+ −X⊤
−QX−−U ⊤
−RU−.
Let P + be as in Lemma 25. The following statements hold.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
i) The matrix P + is equal to the unique solution to the
optimization problem
maximize tr P
subject to P = P ⊤≥0 and L(P) ≤0.
ii) There exists a right inverse X†
−of X−such that
L(P +)X†
−= 0.
(35)
Moreover, if X†
−satisﬁes (35), then the optimal feedback
gain is given by K = U−X†
−.
Remark 30: From a design viewpoint, the optimal feedback
gain K can be found in the following way. First solve the
semideﬁnite program in Theorem 29 (i). Subsequently, compute
a solution X†
−to the linear equations X−X†
−= I and (35). Then,
the optimal feedback gain is given by K = U−X†
−.
Remark 31: The data-driven LQR problem was ﬁrst solved
using semideﬁnite programming in [40, Th. 4]. There, the
optimal feedback gain was found by minimizing the trace of
a weighted sum of two matrix variables, subject to two LMI
constraints. The semideﬁnite program in Theorem 29 is attrac-
tive since the dimension of the unknown P is (only) n × n. In
comparison, the dimensions of the two unknowns in [40, Th. 4]
are T × n and m × m, respectively. In general, the number
of samples T is much larger4 than n. An additional attractive
feature of Theorem 29 is that P + is obtained from the data.
This is useful since the minimal cost associated to any initial
condition x0 can be computed as x⊤
0 P +x0.
The data-driven LQR approach in [16] is quite different from
Theorem 29 since the solution to the Riccati equation is ap-
proximated using a batch-form solution to the Riccati difference
equation. A similar approach was used in [9]–[11], [13] for
the ﬁnite horizon data-driven LQR/LQG problem. In the setup
of [16], the approximate solution to the Riccati equation is exact
only if the number of data points tends to inﬁnity. The main
difference between our approach and the one in [16] is hence
that the solution P + to the Riccati equation can be obtained
exactly from ﬁnite data via Theorem 29.
Proof of Theorem 29: We begin with proving the ﬁrst state-
ment. Note that
L(P) =

X−
U−
⊤
P −A⊤PA −Q
−A⊤PB
−B⊤PA
−(R + B⊤PB)
 
X−
U−

for all (A, B) ∈Σi/s. We claim that the following implication
holds:
P = P ⊤≥0 and L(P) ≤0 =⇒P + ≥P.
(36)
To prove this claim, let P be such that P = P ⊤≥0 and
L(P) ≤0. Since the data are informative for linear quadratic
regulation, they are also informative for stabilization by state
4In fact, this is always the case under the persistency of excitation conditions
imposed in [40] as such conditions can only be satisﬁed provided that T ≥
nm + n + m.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 11

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
feedback. Therefore, the optimal feedback gain K satisﬁes
im

I
K

⊆im

X−
U−

due to Lemma 15. Therefore, the above expression for L(P)
implies that

I
K
⊤
P −A⊤PA −Q
−A⊤PB
−B⊤PA
−(R + B⊤PB)
 
I
K

≤0
for all (A, B) ∈Σi/s. This yields
P −M ⊤PM ≤K⊤RK + Q
where M is as in Lemma 25. By subtracting this from (26), we
obtain
(P + −P) −M ⊤(P + −P)M ≥0.
Since M is stable, this discrete-time Lyapunov inequality im-
plies that P + −P ≥0 and hence P + ≥P. This proves the
claim (36).
Note that R + B⊤P +B is positive deﬁnite. Then, it follows
from (25) that

P + −A⊤P +A −Q
−A⊤P +B
−B⊤P +A
−(R + B⊤P +B)

≤0
via a Schur complement argument. Therefore, L(P +) ≤0.
Since P + ≥P, we have tr P + ≥tr P. Together with (36), this
shows that P + is a solution to the optimization problem stated
in the theorem.
Next, we prove uniqueness. Let ¯P be another solution of
the optimization problem. Then, we have that ¯P = ¯P ⊤≥0,
L( ¯P) ≤0, and tr ¯P = tr P +. From (36), we see that P + ≥¯P.
In particular, this implies that (P +)ii ≥¯Pii for all i. Together
with tr ¯P = tr P +, this implies that (P +)ii = ¯Pii for all i. Now,
for any i and j, we have
(ei −ej)⊤P +(ei −ej) ≥(ei −ej)⊤¯P(ei −ej) and
(ei + ej)⊤P +(ei + ej) ≥(ei + ej)⊤¯P(ei + ej)
where ei denotes the ith standard basis vector. This leads to
(P +)ij ≤¯Pij and(P +)ij ≥¯Pij, respectively. Weconcludethat
(P +)ij = ¯Pij for all i, j. This proves uniqueness.
Finally, we prove the second statement. It follows from (25)
and (27) that
L(P +) = −(U−−KX−)⊤(R + B⊤P +B) (U−−KX−) .
(37)
The optimal feedback K is stabilizing, therefore it follows from
Theorem 16 that K can be written as K = U−Γ, where Γ is
some right inverse of X−. Note that this implies the existence
of a right inverse X†
−of X−satisfying (35). Indeed, X†
−:= Γ is
such a matrix by (37). Moreover, if X†
−is a right inverse of X−
satisfying (35) then (U−−KX−)X†
−= 0 by (37) and positive
deﬁniteness of R. We conclude that the optimal feedback gain
is equal to K = U−X†
−, which proves the second statement. ■
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4763
V. CONTROL USING INPUT AND OUTPUT DATA
In this section, we will consider problems where the output
does play a role. In particular, we will consider the problem
of stabilization by dynamic measurement feedback. We will
ﬁrst consider this problem based on input, state, and output
measurements. Subsequently, we will turn our attention to the
case of input/output data.
Consider the “true” system
x(t + 1) = Asx(t) + Bsu(t)
(38a)
y(t) = Csx(t) + Dsu(t).
(38b)
We want to design a stabilizing dynamic controller of the form
w(t + 1) = Kw(t) + Ly(t)
(39a)
u(t) = Mw(t)
(39b)
such that the closed-loop system, given by

x(t + 1)
w(t + 1)

=

As
BsM
LCs
K + LDsM
 
x(t)
w(t)

is stable. This is equivalent to the condition that

As
BsM
LCs
K + LDsM

(40)
is a stable matrix.
A. Stabilization Using Input, State, and Output Data
Suppose that we collect input/state/output data on ℓtime
intervals {0, 1, . . . , Ti} for i = 1, 2, . . . , q. Let U−, X, X−, and
X+ be deﬁned as in (3) and let Y−be deﬁned in a similar way
as U−. Then, we have

X+
Y−

=

As
Bs
Cs
Ds
 
X−
U−

(41)
relatingthedataandthe“true”system(38). Thesetofallsystems
that are consistent with these data is then given by
Σi/s/o :=

(A, B, C, D) |

X+
Y−

=

A
B
C
D
 
X−
U−

.
(42)
In addition, for given K, L, and M, we deﬁne the set of systems
that are stabilized by the dynamic controller (39) by
ΣK,L,M :=

(A, B, C, D) |

A
BM
LC
K + LDM

is stable

.
Subsequently, in line with Deﬁnition 3, we consider the fol-
lowing notion of informativity.
Deﬁnition 32: We say the data (U−, X, Y−) are informative
for stabilization by dynamic measurement feedback if there exist
matrices K, L, and M such that Σi/s/o ⊆ΣK,L,M.
As in the general case of informativity for control, we consider
two consequent problems. First, to characterize informativity for
stabilization in terms of necessary and sufﬁcient conditions on
the data and next to design a controller based on these data. To
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 12

4764
IEEE T
aid in solving these problems, we will ﬁrst investigate the case
where U−does not have full row rank. In this case, we will show
that the problem can be “reduced” to the full row rank case.
For this, we start with the observation that any U−∈Rm×T
of row rank k < m can be decomposed as U−= S ˆU−, where
S has full column rank and ˆU−∈Rk×T has full row rank. We
now have the following lemma.
Lemma 33: Consider the data (U−, X, Y−) and the corre-
sponding set Σi/s/o. Let S be a matrix of full column rank such
that U−= S ˆU−with ˆU−a matrix of full row rank. Let S† be a
left inverse of S.
Then the data (U−, X, Y−) are informative for stabilization
by dynamic measurement feedback if and only if the data
( ˆU−, X, Y−) are informative for stabilization by dynamic mea-
surement feedback.
In particular, if we let ˆΣi/s/o be the set of systems consistent
with the “reduced” data set ( ˆU−, X, Y−), and if ˆK, ˆL, and ˆ
M
are real matrices of appropriate dimensions, then
Σi/s/o ⊆ΣK,L,M =⇒ˆΣi/s/o ⊆ΣK,L,S†M
(43)
ˆΣi/s/o ⊆Σ ˆ
K,ˆL, ˆ
M =⇒Σi/s/o ⊆Σ ˆ
K,ˆL,S ˆ
M.
(44)
Proof: First note that
ˆΣi/s/o =

( ˆA, ˆB, ˆC, ˆD) |

X+
Y−

=
 ˆA
ˆB
ˆC
ˆD
 
X−
ˆU−

.
We will start by proving the following two implications:
(A, B, C, D) ∈Σi/s/o =⇒(A, BS, C, DS) ∈ˆΣi/s/o
(45)
( ˆA, ˆB, ˆC, ˆD) ∈ˆΣi/s/o =⇒( ˆA, ˆBS†, ˆC, ˆDS†) ∈Σi/s/o. (46)
To prove implication (45), assume that (A, B, C, D) ∈Σi/s/o.
Then, by deﬁnition

X+
Y−

=

A
B
C
D
 
X−
U−

.
From the deﬁnition of S, we have U−= S ˆU−. Substitution of
this results in

X+
Y−

=

A
B
C
D
 
X−
S ˆU−

=

A
BS
C
DS
 
X−
ˆU−

.
This implies that (A, BS, C, DS) ∈ˆΣi/s/o. The implication
(46) can be proven similarly by substitution of ˆU−= S†U−.
To prove the lemma, suppose that the data (U−, X, Y−) are
informativeforstabilizationbydynamicmeasurementfeedback.
This means that there exist K, L, and M such that

A
BM
LC
K + LDM

is stable for all (A, B, C, D) ∈Σi/s/o. In particular, if
( ˆA, ˆB, ˆC, ˆD) ∈ˆΣi/s/o
then ( ˆA, ˆBS†, ˆC, ˆDS†) ∈Σi/s/o
by
(46). This means that the matrix
 ˆA
ˆBS†M
L ˆC
K + L ˆDS†M

Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
is stable for all ( ˆA, ˆB, ˆC, ˆD) ∈ˆΣi/s/o. In other words, ˆΣi/s/o ⊆
ΣK,L,S†M and hence implication (43) holds and the data
( ˆU−, X, Y−) are informative for stabilization by dynamic mea-
surement feedback. The proofs of (44) and the “if” part of the
theorem are analogous and hence omitted.
■
We will now solve the informativity and design problems
under the condition that U−has full row rank.
Theorem 34: Consider the data (U−, X, Y−) and assume that
U−has full row rank. Then (U−, X, Y−) are informative for
stabilization by dynamic measurement feedback if and only if
the following conditions are satisﬁed.
i) We have
rank

X−
U−

= n + m.
Equivalently, there exists [V1
V2] such that (9) holds.
This means that
Σi/s/o = {(X+V1, X+V2, Y−V1, Y−V2)}.
ii) The
pair
(X+V1, X+V2)
is
stabilizable
and
(Y−V1, X+V1) is detectable.
Moreover, if the above conditions are satisﬁed, a stabilizing
controller (K, L, M) can be constructed as follows:
a) select a matrix M such that X+(V1 + V2 M) is stable;
b) choose a matrix L such that (X+ −LY−)V1 is stable;
c) deﬁne K := (X+ −LY−)(V1 + V2 M).
Remark 35: Under the condition that U−has full row rank,
Theorem 34 asserts that in order to construct a stabilizing dy-
namic controller, it is necessary that the data are rich enough to
identify the system matrices As, Bs, Cs, and Ds uniquely. The
controller proposed in (a), (b), (c) is a so-called observer-based
controller (see e.g., [45, Sec. 3.12]). The feedback gains M and
L can be computed using standard methods, for example via
pole placement or LMI’s.
Proof of Theorem 34: To prove the “if” part, suppose that
conditions (i) and (ii) are satisﬁed. This implies the existence
of the matrices (K, L, M) as deﬁned in items (a), (b), and
(c). We will now show that these matrices indeed constitute
a stabilizing controller. Note that by condition (i), Σi/s/o =
{(As, Bs, Cs, Ds)} with

As
Bs
Cs
Ds

=

X+V1
X+V2
Y−V1
Y−V2

.
(47)
By deﬁnition of K, L, and M, the matrices As + BsM and
As −LCs are stable and K = As + BsM −LCs −LDsM.
This implies that (40) is stable since the matrices

As
BsM
LCs
As + BsM −LCs

and

As + BsM
BsM
0
As −LCs

are similar [45, Sec. 3.12]. We conclude that (U−, X, Y−) are
informative for stabilization by dynamic measurement feedback
and that the recipe given by (a), (b), and (c) leads to a stabilizing
controller (K, L, M).
It remains to prove the “only if” part. To this end, suppose
that the data (U−, X, Y−) are informative for stabilization by
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 13

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
dynamic measurement feedback. Let (K, L, M) be such that
Σi/s/o ⊆ΣK,L,M. This means that

A
BM
LC
K + LDM

is stable for all (A, B, C, D) ∈Σi/s/o. Let ζ ∈Rn and η ∈Rm
be such that

ζ⊤
η⊤ 
X−
U−

= 0.
Note
that
(A + ζζ⊤, B + ζη⊤, C, D) ∈Σi/s/o
if
(A, B, C, D) ∈Σi/s/o. Therefore, the matrix

A
BM
LC
K + LDM

+ α

ζζ⊤
ζη⊤M
0
0

is stable for all α ∈R. We conclude that the spectral radius of
the matrix
Wα := 1
α

A
BM
LC
K + LDM

+

ζζ⊤
ζη⊤M
0
0

is smaller than 1/α. By taking the limit as α →∞, we see that
the spectral radius of ζζ⊤must be zero due to the continuity of
spectral radius. Therefore, ζ must be zero. Since U−has full col-
umn rank, we can conclude that η must be zero too. This proves
that condition (i) and therefore Σi/s/o = {(As, Bs, Cs, Ds)}.
Since the controller (K, L, M) stabilizes (As, Bs, Cs, Ds), the
pair (As, Bs) is stabilizable and (Cs, As) is detectable. By (47),
we conclude that condition (ii) is also satisﬁed. This proves the
theorem.
■
The following corollary follows from Lemma 33 and Theo-
rem 34 and gives necessary and sufﬁcient conditions for infor-
mativity for stabilization by dynamic measurement feedback.
Note that we do not make any a priori assumptions on the rank
of U−.
Corollary 36: Let S be any full column rank matrix such that
U−= S ˆU−with ˆU−full row rank k. The data (U−, X, Y−) are
informative for stabilization by dynamic measurement feedback
if and only if the following two conditions are satisﬁed.
i) We have
rank

X−
ˆU−

= n + k.
Equivalently, there exists a matrix [V1
V2] such that

X−
ˆU−

[V1
V2] =

I
0
0
I

.
ii) The
pair
(X+V1, X+V2)
is
stabilizable
and
(Y−V1, X+V1) is detectable.
Moreover, if the above conditions are satisﬁed, a stabilizing
controller (K, L, M) is constructed as follows:
a) select a matrix ˆ
M such that X+(V1 + V2 ˆ
M) is stable;
deﬁne M := S ˆ
M;
b) choose a matrix L such that (X+ −LY−)V1 is stable;
c) deﬁne K := (X+ −LY−)(V1 + V2 ˆ
M).
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4765
Remark 37: In the previous corollary, it is clear that the
system matrices of the data-generating system are related to the
data via

As
BsS
Cs
DsS

=

X+
Y−

[V1
V2].
Therefore, the corollary shows that informativity for stabiliza-
tion by dynamic measurement feedback requires that As and Cs
can be identiﬁed uniquely from the data. However, this does not
hold for Bs and Ds in general.
B. Stabilization Using Input and Output Data
Recall that we consider a system of the form (38). When given
input, state, and output data, any system (A, B, C, D) consistent
with these data satisﬁes

X+
Y−

=

A
B
C
D
 
X−
U−

.
(48)
In this section, we will consider the situation where we have
access to input and output measurements only. Moreover, we
assume that the data are collected on a single time interval, i.e.,
q = 1. This means that our data are of the form (U−, Y−), where
U−:=

u(0)
u(1)
· · ·
u(T −1)

(49a)
Y−:=

y(0)
y(1)
· · ·
y(T −1)

.
(49b)
Again, we are interested in informativity of the data, this time
given by (U−, Y−). Therefore we wish to consider the set of all
systems of the form (38) with the state space dimension5 n that
admit the same input/output data. This leads to the following set
of consistent systems:
Σi/o :=

(A, B, C, D) | ∃X ∈Rn×(T +1) s.t. (48) holds

.
As in the previous section, we wish to ﬁnd a controller of the
form (39) that stabilizes the system. This means that, in line with
Deﬁnition 3, we have the following notion of informativity.
Deﬁnition 38: We say the data (U−, Y−) are informative for
stabilization by dynamic measurement feedback if there exist
matrices K, L, and M such that Σi/o ⊆ΣK,L,M.
In order to obtain conditions under which (U−, Y−) are infor-
mative for stabilization, it may be tempting to follow the same
steps as in Section V-A. In that section we ﬁrst proved that we
can assume without loss of generality that U−has full row rank.
Subsequently, Theorem 34 and Corollary 36 characterize in-
formativity for stabilization by dynamic measurement feedback
based on input, state, and output data. It turns out that we can
perform the ﬁrst of these two steps for input/output data as well.
Indeed, in line with Lemma 33, we can state the following.
Lemma 39: Consider the data (U−, Y−) and the correspond-
ing set Σi/o. Let S be a matrix of full column rank such that
U−= S ˆU−with ˆU−a matrix of full row rank.
5The state space dimension of the system may be known a priori. In the case
that it is not, it can be computed using subspace identiﬁcation methods, see e.g.,
[2, Th. 2]
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 14

4766
IEEE T
Then the data (U−, Y−) are informative for stabilization by
dynamic measurement feedback if and only if the data ( ˆU−, Y−)
are informative for stabilization by dynamic measurement
feedback.
The proof of this lemma is analogous to that of Lemma 33
and therefore omitted. Lemma 39 implies that without loss of
generality we can consider the case where U−has full row rank.
In contrast to the ﬁrst step, the second step in Section V-A
relies heavily on the afﬁne structure of the considered set Σi/s/o.
Indeed, the proof of Theorem 34 makes use of the fact that
Σ0
i/s/o is a subspace. However, the set Σi/o is not an afﬁne set.
This means that it is not straightforward to extend the results of
Corollary 36 to the case of input/output measurements.
Nonetheless, under certain conditions on the input/output data
it is possible to construct the corresponding state sequence X of
(38) up to similarity transformation. In fact, state reconstruction
is one of the main themes of subspace identiﬁcation, see e.g., [2],
[48]. The construction of a state sequence would allow us to
reduce the problem of stabilization using input/output data to
that with input, state, and output data. The following result gives
sufﬁcient conditions on the data (U−, Y−) for state construction.
To state the result, we will ﬁrst require a few standard pieces
of notation. First, let f(0), . . . , f(T −1) be a signal and ℓ< T,
then we deﬁne the Hankel matrix of depth ℓas
Hℓ(f) =
⎡
⎢⎢⎢⎢⎣
f(0)
f(1)
· · ·
f(T −ℓ)
f(1)
f(2)
· · ·
f(T −ℓ+ 1)
...
...
...
f(ℓ−1)
f(ℓ)
· · ·
f(T −1)
⎤
⎥⎥⎥⎥⎦
.
Given input and output data of the form (49), and k such that
2 k < T we consider H2k(u) and H2k(y). Next, we partition our
data into so-called “past” and “future” data as
H2k(u) =

Up
Uf

,
H2k(y) =

Yp
Yf

where Up, Uf, Yp, and Yf
all have k block rows. Let
x(0), . . . , x(T) denote the state trajectory of (38) compatible
with a given (U−, Y−). We now denote
Xp = [ x(0) · · ·
x(T −2 k) ]
Xf = [ x(k) · · ·
x(T −k) ].
Finally, let rs(M) denote the row space of the matrix M. Now
we have the following result, which is a rephrasing of [48, Th. 3].
Theorem 40: Consider the system (38) and assume it is min-
imal. Let the input/output data (U−, Y−) be as in (49). Assume
that k is such that n < k < 1
2T. If
rank

H2k(u)
H2k(y)

= 2km + n
(50)
then
rs(Xf) = rs


Up
Yp

∩rs


Uf
Yf

and this row space is of dimension n.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
Under the conditions of this theorem, we can now ﬁnd the
“true” state sequence Xf up to similarity transformation. That
is, we can ﬁnd ¯X = SXf for some unknown invertible matrix
S. This means that, under these conditions, we obtain an in-
put/state/output trajectory given by the matrices
¯U−=

u(k)
u(k + 1)
· · ·
u(T −k −1)

(51a)
¯Y−=

y(k)
y(k + 1)
· · ·
y(T −k −1)

(51b)
¯X = S

x(k)
x(k + 1)
· · ·
x(T −k)

.
(51c)
We can now state the following sufﬁcient condition for infor-
mativity for stabilization with input/output data.
Corollary 41: Consider the system (38) and assume it is min-
imal. Let the input/output data (U−, Y−) be as in (49). Assume
that k is such that n < k < 1
2T. Then the data (U−, Y−) are
informative for stabilization by dynamic measurement feedback
if the following two conditions are satisﬁed:
i) the rank condition (50) holds;
ii) the data ( ¯U−, ¯X, ¯Y−), as deﬁned in (51), are informative
for stabilization by dynamic measurement feedback.
Moreover, if these conditions are satisﬁed, a stabilizing con-
troller (K, L, M) such that Σi/o ⊆ΣK,L,M can be found by
applying Corollary 36 (a), (b), (c) to the data ( ¯U−, ¯X, ¯Y−).
The conditions provided in Corollary 41 are sufﬁcient, but
not necessary for informativity for stabilization by dynamic
measurement feedback. In addition, it can be shown that data
satisfying these conditions are also informative for system iden-
tiﬁcation, in the sense that Σi/o contains only the “true” system
(38) and all systems similar to it.
An interesting question is whether the conditions of Corol-
lary 41 can be sharpened to necessary and sufﬁcient conditions.
In this case it would be of interest to investigate whether such
conditions are weaker than those for informativity for system
identiﬁcation.
At this moment, we do not have a conclusive answer to the
above question. However, we note that even for subspace identi-
ﬁcation there are no known necessary and sufﬁcient conditions
for data to be informative, although several sufﬁcient conditions
exist, e.g., [48, Ths. 3 and 5], [2, Th. 2], and [49, Ths. 3 and 4].
VI. CONCLUSION AND FUTURE WORK
Results in data-driven control should clearly highlight the
differences and possible advantages as compared to system iden-
tiﬁcation paired with model-based control. One clear advantage
of data-driven control is its capability of solving problems in
the presence of data that are not informative for system identiﬁ-
cation. Therefore, informativity is a very important concept for
data-driven analysis and control.
In this article, we have introduced a comprehensive frame-
work for studying informativity problems. We have applied this
framework to analyze several system-theoretic properties on the
basis of data. The same framework was used to solve multiple
data-driven control problems.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 15

VAN WAARDE et al.: DATA INFORMATIVITY: A NEW PERSPECTIVE ON DATA-DR
After solving these problems, we have made the comparison
between our data-driven methods, and the “classical” com-
bination of identiﬁcation and model-based control. We have
shown that for many analysis and control problems, such as
controllability analysis and stabilization, the data-driven ap-
proach can indeed be performed on data that are not informative
for system identiﬁcation. On the other hand, for data-driven
linear quadratic regulation it has been shown that informativity
for system identiﬁcation is a necessary condition. This effec-
tively means that for this data-driven control problem, we have
given a theoretic justiﬁcation for the use of persistently exciting
data.
A. Future Work
Due to the generality of the introduced framework, many
different problems can be studied in a similar fashion—one
could consider different types of data, where more results based
on only input and output data would be particularly interesting.
Many other system-theoretic properties could be considered as
well, for example, analyzing passivity or tackling robust control
problems based on data.
It would also be of interest to generalize the model class under
consideration. One could, for instance, consider larger classes of
systems, such as differential algebraic or polynomial systems.
On the other hand, the class under consideration can also be
made smaller by prior knowledge of the system. For example,
the system might have an observed network structure, or could
in general be parametrized.
A framework similar to ours could be employed in the pres-
ence of disturbances, which is a problem of practical interest.
A study of data-driven control problems in this situation is
particularly interesting, because system identiﬁcation is less
straightforward. We note that data-driven stabilization under
measurement noise has been studied in [40] and under unknown
disturbances in [50]. Additionally, the data-driven LQR problem
is popular in the machine learning community, where it is
typically assumed that the system is inﬂuenced by (Gaussian)
process noise (see e.g., [51]).
In this article, we have assumed that the data are given. Yet
another problem of practical interest is that of experiment design,
where inputs need to be chosen such that the resulting data are
informative. In system identiﬁcation, this problem led to the
notion of persistence of excitation. For example, it is shown
in [37] that the rank condition (8) can be imposed by injecting
an input sequence that is persistently exciting of order n + 1.
However, as we have shown, this rank condition is not necessary
for some data-driven control problems, such as stabilization by
state feedback. The question therefore arises whether we can
ﬁnd tailor-made conditions on the input only, that guarantee
informativity for data-driven control.
ACKNOWLEDGMENT
The authors would like to thank their colleague Prof. A. van
der Schaft for the valuable comments.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

IVEN ANALYSIS AND CONTROL
4767
REFERENCES
[1] L. Ljung, System Identiﬁcation: Theory for the User (Prentice Hall In-
formation and System Sciences Series). Englewood Cliffs, NJ, USA:
Prentice-Hall, 1999.
[2] P. van Overschee and B. de Moor, Subspace Identiﬁcation for Linear Sys-
tems: Theory, Implementation, Applications. Norwell, MA, USA: Kluwer,
1996.
[3] J. G. Ziegler and N. B. Nichols, “Optimum settings for automatic con-
trollers,” Trans. ASME, vol. 64, pp. 759–768, 1942.
[4] K. J. ˚Aström and B. Wittenmark, Adaptive Control. Reading, MA, USA:
Addison-Wesley, 1989.
[5] H. Hjalmarsson, S. Gunnarsson, and M. Gevers, “A convergent iterative
restricted complexity control design scheme,” in Proc. IEEE Conf. Decis.
Control, Dec. 1994, vol. 2, pp. 1735–1740.
[6] H. Hjalmarsson, M. Gevers, S. Gunnarsson, and O. Lequin, “Iterative
feedback tuning: Theory and applications,” IEEE Control Syst. Mag.,
vol. 18, no. 4, pp. 26–41, Aug. 1998.
[7] M. G. Safonov and T. Tsao, “The unfalsiﬁed control concept and learning,”
IEEE Trans. Autom. Control, vol. 42, no. 6, pp. 843–847, Jun. 1997.
[8] S. J. Bradtke, “Reinforcement learning applied to linear quadratic regula-
tion,” in Proc. Adv. Neural Inf. Process. Syst., 1993, pp. 295–302.
[9] R. E. Skelton and G. Shi, “The data-based LQG control problem,” in Proc.
IEEE Conf. Decis. Control, Dec. 1994, pp. 1447–1452.
[10] K. Furuta and M. Wongsaisuwan, “Discrete-time LQG dynamic con-
troller design using plant Markov parameters,” Automatica, vol. 31, no. 9,
pp. 1317–1324, 1995.
[11] G. Shi and R. Skelton, “Markov data-based LQG control,” ASME J.
Dynamical Syst., Meas., Control, vol. 122, no. 3, pp. 551–559, 1998.
[12] W. Favoreel, B. De Moor, P. Van Overschee, and M. Gevers, “Model-free
subspace-based LQG-design,” in Proc. Amer. Control Conf., Jun. 1999,
vol. 5, pp. 3372–3376.
[13] W. Aangenent, D. Kostic, B. de Jager, R. van de Molengraft, and M.
Steinbuch, “Data-based optimal control,” in Proc. Amer. Control Conf.,
Jun. 2005, pp. 1460–1465.
[14] I. Markovsky and P. Rapisarda, “On the linear quadratic data-driven
control,” in Proc. Eur. Control Conf., Jul. 2007, pp. 5313–5318.
[15] B. Pang, T. Bian, and Z. Jiang, “Data-driven ﬁnite-horizon optimal control
for linear time-varying discrete-time systems,” in Proc. IEEE Conf. Decis.
Control, Dec. 2018, pp. 861–866.
[16] G. R. Gonçalves da Silva, A. S. Bazanella, C. Lorenzi, and L. Campestrini,
“Data-driven LQR control design,” IEEE Control Syst. Lett., vol. 3, no. 1,
pp. 180–185, Jan. 2019.
[17] G. Baggio, V. Katewa, and F. Pasqualetti, “Data-driven minimum-energy
controls for linear systems,” IEEE Control Syst. Lett., vol. 3, no. 3, pp. 589–
594, Jul. 2019.
[18] S. Mukherjee, H. Bai, and A. Chakrabortty, “On model-free reinforce-
ment learning of reduced-order optimal control for singularly perturbed
systems,” in Proc. IEEE Conf. Decis. Control, Dec. 2018, pp. 5288–5293.
[19] S. Alemzadeh and M. Mesbahi, “Distributed Q-learning for dynamically
decoupled systems,” in Proc. Amer. Control Conf., Jul. 2019, pp. 772–777.
[20] W. Favoreel, B. De Moor, and M. Gevers, “SPC: Subspace predictive
control,” IFAC Proc. Volumes, vol. 32, no. 2, pp. 4004–4009, 1999.
[21] J. R. Salvador, D. Muñoz de la Peña, T. Alamo, and A. Bemporad,
“Data-based predictive control via direct weight optimization,” IFAC-
PapersOnLine, vol. 51, no. 20, pp. 356–361, 2018.
[22] J. Coulson, J. Lygeros, and F. Dörﬂer, “Data-enabled predictive control:
In the shallows of the DeePC,” in Proc. Eur. Control Conf., Jun. 2019,
pp. 307–312.
[23] S. Formentin, A. Karimi, and S. M. Savaresi, “Optimal input design for
direct data-driven tuning of model-reference controllers,” Automatica,
vol. 49, no. 6, pp. 1874–1882, 2013.
[24] L. Campestrini, D. Eckhard, A. S. Bazanella, and M. Gevers, “Data-driven
model reference control design by prediction error identiﬁcation,” J.
Franklin Inst., vol. 354, no. 6, pp. 2628–2647, 2017.
[25] L. H. Keel and S. P. Bhattacharyya, “Controller synthesis free of analytical
models: Three term controllers,” IEEE Trans. Autom. Control, vol. 53,
no. 6, pp. 1353–1369, Jul. 2008.
[26] M. Fliess and C. Join, “Model-free control,” Int. J. Control, vol. 86, no. 12,
pp. 2228–2252, 2013.
[27] Z. Hou and Z. Wang, “From model-based control to data-driven control:
Survey, classiﬁcation and perspective,” Inf. Sci., vol. 235, pp. 3–35, 2013.
[28] U. S. Park and M. Ikeda, “Stability analysis and control design of LTI
discrete-time systems by the direct use of time series data,” Automatica,
vol. 45, no. 5, pp. 1265–1271, 2009.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 


## PDF page 16

4768
IEEE T
[29] Z. Wang and D. Liu, “Data-based controllability and observability analysis
of linear discrete-time systems,” IEEE Trans. Neural Netw., vol. 22, no. 12,
pp. 2388–2392, Dec. 2011.
[30] D. Liu, P. Yan, and Q. Wei, “Data-based analysis of discrete-time linear
systems in noisy environment: Controllability and observability,” Inf. Sci.,
vol. 288, pp. 314–329, Dec. 2014.
[31] H. Niu, H. Gao, and Z. Wang, “A data-driven controllability measure
for linear discrete-time systems,” in Proc. IEEE 6th Data Driven Control
Learn. Syst. Conf., May 2017, pp. 455–466.
[32] B. Zhou, Z. Wang, Y. Zhai, and H. Yuan, “Data-driven analysis methods
for controllability and observability of a class of discrete LTI systems
with delays,” in Proc. IEEE 7th Data Driven Control Learn. Syst. Conf.,
May 2018, pp. 380–384.
[33] T. M. Maupong, J. C. Mayo-Maldonado, and P. Rapisarda, “On Lyapunov
functions and data-driven dissipativity,” IFAC-PapersOnLine, vol. 50,
no. 1, pp. 7783–7788, 2017.
[34] A. Romer, J. M. Montenbruck, and F. Allgöwer, “Determining dissipation
inequalities from input-output samples,” IFAC-PapersOnLine, vol. 50,
no. 1, pp. 7789–7794, 2017.
[35] J. Berberich and F. Allgöwer, “A trajectory-based framework for data-
driven system analysis and control,” 2019, arXiv:1903.10723.
[36] A. Romer, J. Berberich, J. Köhler, and F. Allgöwer, “One-shot veriﬁcation
of dissipativity properties from input-output data,” IEEE Control Syst.
Lett., vol. 3, no. 3, pp. 709–714, Jul. 2019.
[37] J. C. Willems, P. Rapisarda, I. Markovsky, and B. L. M. De Moor, “A note
on persistency of excitation,” Syst. Control Lett., vol. 54, no. 4, pp. 325–
329, 2005.
[38] I. Markovsky and P. Rapisarda, “Data-driven simulation and control,” Int.
J. Control, vol. 81, no. 12, pp. 1946–1959, 2008.
[39] T. M. Maupong and P. Rapisarda, “Data-driven control: A behavioral
approach,” Syst. Control Lett., vol. 101, pp. 37–43, 2017.
[40] C. De Persis and P. Tesi, “Formulas for data-driven control: Stabilization,
optimality and robustness,” IEEE Trans.Automat.Control,to be published,
doi: 10.1109/TAC.2019.2959924.
[41] J. Berberich, J. Köhler, M. A. Müller, and F. Allgöwer, “Data-driven
model predictive control with stability and robustness guarantees,” arXiv:
1906.04679.
[42] L. Huang, J. Coulson, J. Lygeros, and F. Dörﬂer, “Data-enabled predictive
control for grid-connected power converters,” 2019, arXiv:1903.07339.
[43] M. Gevers, A. S. Bazanella, X. Bombois, and L. Miskovic, “Identiﬁcation
and the information matrix: How to get just sufﬁciently rich?” IEEE Trans.
Autom. Control, vol. 54, no. 12, pp. 2828–2840, Dec. 2009.
[44] M. Gevers, A. S. Bazanella, D. F. Coutinho, and S. Dasgupta, “Identiﬁa-
bility and excitation of polynomial systems,” in Proc. IEEE Conf. Decis.
Control, Dec. 2013, pp. 4278–4283.
[45] H. L. Trentelman, A. A. Stoorvogel, and M. Hautus, Control Theory for
Linear Systems. London, U.K.: Springer-Verlag, 2001.
[46] V. Simoncini, “Computational methods for linear matrix equations,” SIAM
Rev., vol. 58, no. 3, pp. 377–441, 2016.
[47] A. C. M. Ran and R. Vreugdenhil, “Existence and comparison theorems
for algebraic Riccati equations for continuous- and discrete-time systems,”
Linear Algebra Appl., vol. 99, pp. 63–83, 1988.
[48] M. Moonen, B. De Moor, L. Vandenberghe, and J. Vandewalle, “On- and
off-line identiﬁcation of linear state-space models,” Int. J. Control, vol. 49,
no. 1, pp. 219–232, 1989.
[49] M. Verhaegen and P. Dewilde, “Subspace model identiﬁcation Part 1. The
output-error state-space model identiﬁcation class of algorithms,” Int. J.
Control, vol. 56, no. 5, pp. 1187–1210, 1992.
[50] J. Berberich, A. Romer, C. W. Scherer, and F. Allgower, “Robust data-
driven state-feedback design,” 2019, arXiv:1909.04314v1.
[51] S. Dean, H. Mania, N. Matni, B. Recht, and S. Tu, “On the sample
complexity of the linear quadratic regulator,” Found. Comput. Math.,
Aug. 2019.
Henk J. van Waarde was born in Groningen,
The Netherlands, in 1993. He received the mas-
ter’s degree (summa cum laude) in applied
mathematics, in 2017, from the University of
Groningen, Groningen, The Netherlands, where
he is currently working toward the Ph.D. degree.
His research interests include networks of
dynamical systems, system identiﬁcation and
identiﬁability, data-driven control, robust and op-
timal control, and the geometric theory of linear
systems.
Authorized licensed use limited to: TONGJI UNIVERSITY. Downloaded on N

TRANSACTIONS ON AUTOMATIC CONTROL, VOL. 65, NO. 11, NOVEMBER 2020
Jaap Eising received the master’s degree in
mathematics, in 2017, from the University of
Groningen, Groningen, The Netherlands, where
he is currently working toward the Ph.D. degree.
His research interests include constrained
linear systems, systems described by differ-
ence/differential inclusions, data-driven control,
and geometric theory of linear systems.
Harry L. Trentelman (Fellow, IEEE) received
the Ph.D. degree in mathematics from the Uni-
versity of Groningen, Groningen, The Nether-
lands, in 1985, under the supervision of Jan C.
Willems.
From
1991
to
2008,
he
served
as
an
Associate Professor and later as an Adjoint
Professor with the Bernoulli Institute for Math-
ematics, Computer Science and Artiﬁcial Intelli-
gence, University of Groningen, Groningen, The
Netherlands. From 1985 to 1991, he was an
Assistant Professor, and later, an Associate Professor with the Math-
ematics Department of the University of Technology at Eindhoven, The
Netherlands. Currently, he is a Professor of systems and control with
the Bernoulli Institute for Mathematics, Computer Science, and Artiﬁcial
Intelligence. He is a co-author of the textbook Control Theory for Linear
Systems (Springer, 2001). His research interests include behavioral
approach to systems and control, robust control, model reduction, multi-
dimensional linear systems, hybrid systems, analysis, control and model
reduction of networked systems, and the geometric theory of linear
systems.
Dr. Trentelman is a Senior Editor of the IEEE TRANSACTIONS ON AU-
TOMATIC CONTROL, and is the past Associate Editor of Automatica, SIAM
Journal on Control and Optimization, and Systems and Control Letters.
M. Kanat Camlibel (Member, IEEE) received
the Ph.D. degree in mathematical theory of sys-
tems and control from Tilburg University, Tilburg,
The Netherlands, in 2001.
He
is
an
Associate
Professor
with
the
Bernoulli Institute for Mathematics, Computer
Science and Artiﬁcial Intelligence, University of
Groningen, Groningen, The Netherlands, where
he served as an Assistant Professor from 2007
to 2013. From 2001 to 2007, he held Post-
doctoral/Assistant Professor positions with the
University of Groningen, Tilburg University, and Eindhoven Technical
University, Eindhoven, The Netherlands. His research interests include
differential variational inequalities, complementarity problems, optimiza-
tion, piecewise afﬁne dynamical systems, switched linear systems, con-
strained linear systems, multiagent systems, model reduction, and geo-
metric theory of linear systems.
November 15,2026 at 14:57:01 UTC from IEEE Xplore.  Restrictions apply. 
