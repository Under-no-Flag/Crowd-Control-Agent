# 2026-11-15_C22_data-informativity

Extraction: PyMuPDF, page-separated; formulas may have extraction artifacts. See PDF for authoritative notation.

## PDF page 1

                                                                                                                                                             1

        Data informativity: a new perspective on
              data-driven analysis and control

                   Henk J. van Waarde, Jaap Eising, Harry L. Trentelman, and M. Kanat Camlibel




          Abstract—The use of persistently exciting data has recently   problem are quite varied, ranging from the use of batch-form
        been popularized in the context of data-driven analysis and   Riccati equations [9] to approaches that apply reinforcement
          control. Such data have been used to assess system theoretic                                                                         learning [8]. Additional noteworthy data-driven control pro-
          properties and to construct control laws, without using a system2020                                                         blems include predictive control [20]–[22], model reference         model. Persistency of excitation is a strong condition that also
          allows unique identiﬁcation of the underlying dynamical system   control [23], [24] and (intelligent) PID control [25], [26].
        from the data within a given model class. In this paper, we   For more references and classiﬁcations of data-driven controlJan
         develop a new framework in order to work with data that are   techniques, we refer to the survey [27].
          not necessarily persistently exciting. Within this framework, we                                                                           In addition to control problems, also analysis problems have10   investigate necessary and sufﬁcient conditions on the informati-
                                                                been studied within a data-based framework. The authors of           vity of data for several data-driven analysis and control problems.
        For certain analysis and design problems, our results reveal that   [28] analyze the stability of an input/output system using time
          persistency of excitation is not necessary. In fact, in these cases   series data. The papers [29]–[32] deal with data-based con-
         data-driven analysis/control is possible while the combination of   trollability and observability analysis. Moreover, the problem
         (unique) system identiﬁcation and model-based control  is not.                                                                        of verifying dissipativity on the basis of measured system
        For certain other control problems, our results justify the use of
                                                                                 trajectories has been studied in [33]–[36].          persistently exciting data as data-driven control is possible only
         with data that are informative for system identiﬁcation.       A result that is becoming increasingly popular in the study
                                                                        of data-driven problems is the so-called fundamental lemma by[math.OC]                                                               Willems and coworkers [37]. This result roughly states that all
                                       I. INTRODUCTION                                                                          possible trajectories of a linear time-invariant system can be
         NE of the main paradigms in the ﬁeld of systems and   obtained from any given trajectory whose input component
               control is that of model-based control. Indeed, many    is persistently exciting. The fundamental lemma has clear  O
         control design techniques rely on a system model, represented   implications  for system  identiﬁcation. Indeed,  it provides
        by e.g. a state-space system or transfer function. In practice,   criteria under which the data are sufﬁciently informative to
        system models are rarely known a priori and have to be iden-   uniquely identify the system model within a given model class.
         tiﬁed from measured data using system identiﬁcation methods   In addition, the result has also been applied to data-driven
        such as prediction error [1] or subspace identiﬁcation [2].   control problems. The idea is that control laws can be obtained
       As a consequence, the use of model-based control techniques   directly from data, with the underlying mechanism that the
         inherently leads to a two-step control procedure consisting of   system is represented implicitly by the so-called Hankel matrix
        system identiﬁcation followed by control design.               of a measured trajectory. This framework has led to several
            In contrast, data-driven control aims to bypass this two-   interesting control strategies, ﬁrst in a behavioral setting [14],
         step procedure by constructing controllers directly from data,   [38], [39], and more recently in the context of state-space
         without (explicitly) identifying a system model. This direct   systems [22], [35], [36], [40]–[42].arXiv:1908.00468v3
        approach is not only attractive from a conceptual point of view    The above approaches all use persistently exciting data in
         but can also be useful in situations where system identiﬁcation   the control design, meaning that one could (hypothetically)
           is difﬁcult or even impossible because the data do not give   identify the system model from the same data. An intriguing
         sufﬁcient information.                                         question is therefore the following: is  it possible to obtain
         The ﬁrst contribution to data-driven control  is often  at-   a controller from data that are not informative enough to
          tributed to Ziegler and Nichols for their work on tuning PID   uniquely identify the system? An afﬁrmative answer would
          controllers [3]. Adaptive control [4], iterative feedback tuning  be remarkable, since  it would highlight situations in which
           [5], [6] and unfalsiﬁed control [7] can also be regarded as   data-driven control is more powerful than the combination of
          classical data-driven control techniques. More recently, the   system identiﬁcation and model-based control. On the other
        problem of ﬁnding optimal controllers from data has received   hand, a negative answer would also be signiﬁcant, as it would
         considerable attention [8]–[19]. The proposed solutions to this   give a theoretic justiﬁcation for the use of persistently exciting
                                                                        data for data-driven analysis and control.
           The  authors  are with  the  Bernoulli  Institute  for Mathematics, Com-
            puter  Science, and  Artiﬁcial  Intelligence,  University  of Groningen,  Nij-    To address the above question,  this paper introduces a
          enborgh  9, 9747 AG,  Groningen, The  Netherlands. Henk van Waarde   general framework to study data informativity problems for
              is  also  with  the  Engineering  and  Technology   Institute  Groningen,   data-driven analysis and control. Speciﬁcally, our contributions
            University  of  Groningen,  Nijenborgh  4,  9747  AG,  Groningen,  The
           Netherlands. (email: h.j.van.waarde@rug.nl;j.eising@rug.nl;   are the following:
        h.l.trentelman@rug.nl;m.k.camlibel@rug.nl).

## PDF page 2

2


  1) Inspired by the concept of data informativity in system   the system, we can only conclude that the ‘true’ system has
     identiﬁcation [1], [43], [44], we introduce a general no-   property P if all systems consistent with the data D have the
     tion of informativity for data-driven analysis and control.   property P. This leads to the following deﬁnition:  2) We study  the data-driven analysis of  several system
                                                        Deﬁnition 1  (Informativity). We say that the data     are     theoretic properties like stability, stabilizability and con-                               D
                                                               informative for property     if ΣD      trollability. For each of these problems, we provide nec-                P     ⊆ΣP.
     essary and sufﬁcient conditions under which the data are     Next, we illustrate the above abstract setup by an example.
     informative for this property, i.e., conditions required to
                                                 Example 2. For given n and m, let Σ be the set of all discrete-
     ascertain the system’s property from data.
                                                           time linear input/state systems of the form
  3) We study data-driven control problems such as stabiliza-
     tion by state feedback, stabilization by dynamic mea-                 x(t + 1) = Ax(t) + Bu(t)
    surement feedback, deadbeat control and linear quadratic
                                                      where x is the n-dimensional state and u is the m-dimensional     regulation. In each of the cases, we give conditions under
                                                                    input. Let the ‘true’ system   be represented by the matrices    which the data are informative for controller design.                        S
                                                         (As, Bs).  4) For each of the studied control problems, we develop
                                             An example of a data set    arises when considering data-    methods to compute a controller from data, assuming that                 D                                                              driven problems on the basis of input and state measurements.     the informativity conditions are satisﬁed.
                                                      Suppose that we collect input/state data on q time intervals
  Our work has multiple noteworthy implications. First of all,
we show that for problems like stabilization by state feedback,   {0, 1, . . ., Ti} for i = 1, 2, . . ., q. Let
the corresponding informativity conditions on the data are        U −:=i     ui(0)  ui(1)    · · ·   ui(Ti −1)  ,      (1a)
weaker        than those                    for system                               identiﬁcation.                                         This                                                implies                                                               that
                                                   Xi :=  xi(0)  xi(1)    · · ·   xi(Ti)            (1b)a stabilizing            feedback                    can be obtained                                 from                                            data                                                      that are                                                        not
sufﬁciently informative to uniquely identify the system.        denote the input and state data on the i-th interval. By deﬁning
  Moreover, for problems such as linear quadratic regulation
(LQR), we show that the informativity conditions are essen-
                                                   Xi−:=  xi(0)  xi(1)    · · ·   xi(Ti −1)  ,      (2a)tially the same as for system identiﬁcation. Therefore, our
                                                   Xi+ :=  xi(1)  xi(2)        xi(Ti)  ,         (2b)results provide a theoretic justiﬁcation for imposing the strong                                                      · · ·
persistency of excitation conditions in prior work on the LQR  we clearly have Xi+ = AsXi−+ BsU −fori     each i because the
problem, such as [14] and [40].                                    ‘true’ system is assumed to generate the data. Now, introduce
  The paper is organized as follows. In Section II we introduce   the notation
the problem at a conceptual level. Subsequently, in Section                                                                               1            q
III we provide data informativity conditions for controllability                                                         −  ,  X := X1    · · ·  Xq  ,  (3a)                                        U−:= U −    · · ·  U
                                                                              +  . (3b)and stabilizability. Section IV deals with data-driven control  X−:= X1−    · · ·  Xq                                                          −  , X+ := X1+    · · ·  Xq
problems with  input/state data. Next, Section V discusses
                                         We then deﬁne the data as   := (U−, X). In this case, the setcontrol problems where ouput data plays a  role.  Finally,                D
                                       ΣD is equal to Σ(U−,X) deﬁned by
Section VI contains our conclusions and suggestions for future
work.                                                           X−
                                                            Σ(U−,X) :=  (A, B) | X+ = A B  U−      .    (4)
                   II. PROBLEM FORMULATION                    Clearly, we have (As, Bs) ∈ΣD.
  In  this section we will ﬁrst introduce the informativity     Suppose  that we  are  interested  in  the  system-theoretic
framework for data-driven analysis and control in a  fairly   property P of stabilizability. The corresponding set ΣP is then
abstract manner.                                             equal to Σstab deﬁned by
  Let Σ be a model class, i.e. a given set of systems containing
                                                                     Σstab := {(A, B) | (A, B) is stabilizable}.the ‘true’ system denoted by   We assume that the ‘true’                            S.
system S  is not known but that we have access to a set of   Then, the data (U−, X) are informative for stabilizability if
data, D, which are generated by this system. In this paper we  Σ(U−,X) ⊆Σstab. That is, if all systems consistent with the
are interested in assessing system-theoretic properties of S and   input/state measurements are stabilizable.
designing control laws for it from the data D.                    In general, if the ‘true’ system  can be uniquely determined  Given the data   we deﬁne ΣD       to be the set of all                        S              D,       ⊆Σ                   from the data     that is ΣD =     and   has the propertysystems that are consistent with the data     i.e. that could also              D,           {S}    S                                D,                        then it is evident that the data    are informative forhave generated these data.                              P,                  D                 P.                                                       However, the converse may not be true: ΣD might contain
  We ﬁrst focus on data-driven analysis. Let   be a system-                                                many systems, all of which have property    This paper is                           Ptheoretic property. We will denote the set of all systems within                                      P.                                                                    interested in necessary and sufﬁcient conditions for informa-
Σ having this property by ΣP.                                                                            tivity of the data. Such conditions reveal the minimal amount
  Now suppose we are interested in the question whether our
                                                               of information required to assess the property P. A natural‘true’ system   has the property   As the only information                                                       problem statement is therefore the following:         S               P.
we have to base our answer on are the data D obtained from

## PDF page 3

                                                                                                                                                  3


Problem 1 (Informativity problem). Provide necessary and                      III. DATA-DRIVEN ANALYSIS
sufﬁcient conditions on   under which the data are informative                                                                 In this section, we will study data-driven analysis of control-            Dfor property                                                                          lability and stabilizability given input and state measurements.          P.
                                                As in Example 2, consider the discrete-time linear system  The above gives us a general framework to deal with data-
driven analysis problems. Such analysis problems will be the                x(t + 1) = Asx(t) + Bsu(t).             (5)
main focus of Section III.
                                         We will consider data consisting of input and state measure-  This paper also deals with data-driven control problems.
                                                            ments. We deﬁne the matrices U−and X as in (3a) and deﬁneThe objective in such problems is the data-based design of
                                         X−and X+ as in (3b). The set of all systems compatible withcontrollers such that the closed loop system, obtained from
                                                                these data was introduced in (4). In order to stress that we deal
the interconnection of the ‘true’ system S and the controller,   with input/state data, we rename it here ashas a speciﬁed property.
  As for the analysis problem, we have only the information                           X−
                                                                        Σi/s :=  (A, B) X+ = A B               .      (6)from the data to base our design on. Therefore, we can                                           |           U−
only guarantee our control objective if the designed controller                                                      Note that the deﬁning equation of (6) is a system of linear
imposes the speciﬁed property when interconnected with any                                                              equations in the unknowns A and B. The solution space of
system from the set ΣD.                                                                 the corresponding homogeneous equations is denoted by Σ0i/s
  For the framework to allow for data-driven control prob-  and is equal to
lems, we will consider a system-theoretic property P(K) that                           X−
depends on a given controller K. For properties such as these,        Σ0                                                                                                 i/s :=  (A0, B0) | 0 = A0  B0  U−      .      (7)we have the following variant of informativity:
                                          We consider the problem of data-driven analysis for systems
Deﬁnition 3 (Informativity for control). We say that the data
                                                               of the form (5). If (As, Bs) is the only system that explains
D are informative for the property P(·)  if there exists a   the data, data-driven analysis could be performed by ﬁrst
controller K such that ΣD ⊆ΣP(K).                            identifying this system and then analyzing its properties. It
Example  4. For systems and data like in Example 2, we    is therefore of interest to know under which conditions there
can take the controller  = K          and the property    is only one system that explains the data.             K    ∈Rm×n
                                                                                  (U−, X) are informativeP(K)  : ‘interconnection with the state feedback K yields a   Deﬁnition 5. We say that the datastable closed loop system’. The corresponding set of systems
                                                                    for system identiﬁcation if Σi/s = {(As, Bs)}.ΣP(K) is equal to ΣK deﬁned by
                                                                                         It is straightforward to derive the following result:
       ΣK = {(A, B) | A + BK is stable1}.             Proposition 6. The data (U−, X) are informative for system                                                                 identiﬁcation if and only if

  The ﬁrst step in any data-driven control problem  is to                 X−
                                                                      rank    = n + m.                 (8)
determine whether it is possible to obtain a suitable controller                  U−
from given data. This leads to the following informativity
                                                            Furthermore,  if  (8)  holds,  there  exists  a  right  inverse2problem:
                                                       V1  V2  such that
Problem 2 (Informativity problem for control). Provide nec-
                                               X−               I  0
essary and sufﬁcient conditions on D under which there exists             U−   V1  V2 =  0  I   ,              (9)
a controller K such that the data are informative for property
P(K).                                                 and for any such right inverse As = X+V1 and Bs = X+V2.
  The second step of data-driven control involves the design    As we  will show  in  this  section, the condition  (8)  is
of a suitable controller. In terms of our framework, this can   not necessary for data-driven analysis in general. We now
be stated as:                                               proceed by studying data-driven analysis of controllability and
                                                                           stabilizability. Recall the Hautus test [45, Theorem 3.13] for
Problem 3 (Control design problem). Under the assumption   controllability: a system (A, B) is controllable if and only if
that the data D are informative for property P(·), ﬁnd a                  rank A    B = n              (10)controller   such that ΣD                                                        −λI      K           ⊆ΣP(K).
                                                                   for all λ      For stabilizability, we require that (10) holds  As stated in the introduction, we will highlight the strength        ∈C.                                                                   for all λ outside the open unit disc.of this framework by solving multiple problems. We stress that
                                                    Now, we introduce the following sets of systems:throughout the paper it is assumed that the data are given and
are not corrupted by noise.                                                  Σcont := {(A, B) | (A, B) is controllable}
                                                                                  Σstab := {(A, B) | (A, B) is stabilizable}.
  1We say that a matrix is stable if all its eigenvalues are contained in the
open unit disk.                                                           2Note that V1  V2   is not unique whenever T > n + m.

## PDF page 4

4


  Using Deﬁnition 1, we obtain the notions of informativity  Proof of Theorem 8. We will only prove the characterization
for controllability and stabilizability. To be precise:            of informativity for controllability. The proof for stabilizability
                                                             uses very similar arguments, and is hence omitted.
Deﬁnition 7. We say that the data (U−, X) are informative
                                                        Note that the condition (11) is equivalent to the implication:
for controllability if Σi/s ⊆Σcont and informative for stabiliz-
ability if Σi/s ⊆Σstab.                                         z ∈Cn, λ ∈C and z∗X+ = λz∗X−=⇒z = 0.    (14)
  In the following theorem, we give necessary and sufﬁcient
                                                      Suppose that the implication (14) holds. Let (A, B) ∈Σi/sconditions for the above notions of informativity. The result is
                                                       and suppose that z∗ A −λI B = 0. We want to prove thatremarkable as only data matrices are used to assess controlla-
                                                         z = 0. Note that z∗ A −λI B = 0 implies thatbility and stabilizability.
                                                        X−
Theorem 8 (Data-driven Hautus tests). The data (U−, X) are                 z∗ A −λI B  U− = 0,
informative for controllability if and only if
                                                               or equivalently z∗X+ = λz∗X−. This means that z = 0 by
           rank(X+ −λX−) = n  ∀λ ∈C.         (11)   (14). We conclude that (A, B) is controllable, i.e., (U−, X)
Similarly, the data (U−, X) are informative for stabilizability   are informative for controllability.
if and only if                                                   Conversely, suppose that (U−, X) are informative for con-
                                                                             trollability. Let z       and λ      be such that z∗X+ =    rank(X+     = n          with   ⩾1.     (12)           ∈Cn    ∈C         −λX−)     ∀λ ∈C      |λ|             λz∗X−. This implies that for all (A, B)       we have                                                                                    ∈Σi/s,
  Before proving the theorem, we will discuss some of its         X−                                                         z∗ A B    = λz∗X−. In other words,
implications. We begin with computational issues.                 U−
Remark 9. Similar to the classical Hautus test, (11) and (12)                     X−                                                                        z∗ A    B    = 0.            (15)can be veriﬁed by checking the rank for ﬁnitely many complex                −λI     U−
numbers λ. Indeed, (11) is equivalent to rank(X+) = n and    We now distinguish two cases, namely the case that λ is
              rank(X+ −λX−) = n                          real,real. andWithoutthe caseloss thatof generality,λ is complex.z is real.First Wesupposewant thatto proveλ is
                                + is any right   that z = 0. Suppose on the contrary that = 0 and z⊤z = 1.for all λ̸ = 0 with λ−1 ∈σ(X−X†+), where X†                                                                                                                                                                                          z̸inverse of X+. Here, σ(M) denotes the spectrum, i.e. set of  We deﬁne the (real) matrices
eigenvalues of the matrix M. Similarly, (12) is equivalent to
                                                                             ¯A := A −zz⊤(A −λI) and ¯B := B −zz⊤B.rank(X+ −X−) = n and
              rank(X+ −λX−) = n                      In view of (15), we ﬁnd that (¯A, ¯B) ∈Σi/s. Moreover,
             with                 (λfor all λ̸ = 1                −1)−1                   ∈σ(X−(X+                                −X−)†), where             z⊤¯A                                            = z⊤A −z⊤(A −λI) = λz⊤                 is              any                      right                          inverse(X+                                 of X+   −X−)†                 −X−.                                                       and
 A noteworthy point to mention is that there are situations in                                                                     z⊤¯B = z⊤B     = 0.which we can conclude controllability/stabilizability from the                   −z⊤B
data without being able to identify the ‘true’ system uniquely,   This means that
as illustrated next.
                                                            z⊤  ¯A −λI   ¯B = 0.Example 10. Suppose that n = 2, m = 1, q = 1, T1 = 2 and
we obtain the data                                       However, this is a contradiction as (¯A, ¯B) is controllable by
                                                                 the hypothesis that (U−, X) are informative for controllability.                0  1  0
      X =           and U−= 1  0  .          We conclude that z = 0 which shows that (14) holds for the                0  0  1
                                                             case that λ is real.
This implies that                                                               Secondly, consider the case that λ is complex. We write z
                 1  0            0  1                  as z = p + iq, where p, q      and i denotes the imaginary       X+ =        and X−=             .                        ∈Rn                 0  1            0  0                     unit. If p and q are linearly dependent, then p = αq or q = βp
                                                                   for α, β        If p = αq then substitution of z = (α + i)q intoClearly, by Theorem 8 we see that these data are informative       ∈R.                                            z∗X+ = λz∗X−yieldsfor controllability, as

             rank                  1 −λ = 2                                   (α −i)q⊤X+ = λ(α −i)q⊤X−,                  0   1       ∀λ ∈C.                                                                      that is, q⊤X+ = λq⊤X−. As q⊤X+ is real and λ is complex,
As therefore all systems explaining the data are controllable,  we must have q⊤X+ = 0 and q⊤X−= 0. This means that
we conclude  that  the  ‘true’ system  is  controllable.  It  is  z∗X+ = z∗X−= 0, hence z∗X+ = µz∗X−for any real µ,
worthwhile to note that the data are not informative for system  which means that z = 0 by case 1. Using the same arguments,
identiﬁcation, as                                  we can show that z = 0 if q = βp.
                  0  a1   1                                             It sufﬁces to prove now that p and q are linearly dependent.
                                            ,         Σi/s =                                                      Suppose on the contrary that p and q are linearly independent.                  1  a2                          0      | a1, a2 ∈R   .     (13)

## PDF page 5

                                                                                                                                                  5


Since λ is complex, n ⩾2. Therefore, by linear independence          IV. CONTROL USING INPUT AND STATE DATA
                                                                 In  this section we will consider various  state feedbackof p and q there exist η, ζ ∈Rn such that
             p⊤           1   0                        control problems on the basis of input/state measurements.
                    η  ζ =               .
              q⊤           0  −1                           First,by staticwe willstateconsiderfeedback,thewhereproblemtheofdatadata-drivenconsist ofstabilizationinput and
We now deﬁne the real matrices ¯A and ¯B as                                                                        state measurements. As described in the problem statement we
                        Re z∗ A    B          will look at the informativity and design problems separately    ¯A   ¯B := A B    η  ζ        −λI             .            −      Im z∗ A    B          as special cases of Problem 2 and Problem 3. We will then                            −λI
                                                           use similar techniques to obtain a result for deadbeat control.
By (15) we have (¯A, ¯B) ∈Σi/s. Next, we compute               After this, we will shift towards the linear quadratic regu-
                                                               problem, where                                                             we wish                                                                                                     to ﬁnd a                                                                                                                  stabilizing                                                                                                          feedback                          Re z∗ A −λI B        latorz∗  ¯A   ¯B = z∗ A B    1   i                                                                      that additionally                                                                        minimizes                                                                                     a speciﬁed                                                                                                      quadratic                                                                                                                             cost.              −     "Im z∗ A    B  #                             −λI
      = z∗ A B    A    B                                                             A. Stabilization by state feedback                 −z∗  −λI
      = z∗ λI  0  .                                                                 In what follows, we will consider the problem of ﬁnding a
                                                                      stabilizing                                                                               controller                                                                                          for                                                                                          the                                                                                   system                                                                                                                      (5),                                                                                                    using                                                                                                       only                                                                                                                      the                                                                                                                       dataThis     implies                                    Using                                                 the                                                          fact                                                               that               that z∗  ¯A                                   ¯B =                                           0.               −λI                                                                                        this end,                                                             we                                                                           deﬁne                                                                                                 the set                                                                                                     of                                                                                                systems                                                                                                                                     that                                                       X). To                                                                                                    (A,                                                                                 B)                                                    (U−,         is controllable,                we                        conclude                                       that                                                                 is                                                   a con-(¯A, ¯B)                                    z                      = 0. This
tradiction with the fact that p and q are linearly independent.   are stabilized by a given K:
Thus p and q are linearly dependent and therefore implication
                                             ΣK := {(A, B) | A + BK is stable}.(14) holds. This proves the theorem.            ■
                                                                 In addition, recall the set Σi/s as deﬁned in (6) and Σ0i/s
  In addition to controllability and stabilizability, we can also  from (7). In line with Deﬁnition 3 we obtain the following
study the stability of an autonomous system of the form       notion of informativity for stabilization by state feedback.
                  x(t + 1) = Asx(t).                (16)   Deﬁnition 12. We say that the data (U−, X) are informative
                                                                    for stabilization by state feedback if there exists a feedback
To this end, let X denote the matrix of state measurements ob-   gain K such that Σi/stained from (16), as deﬁned in (3a). The set of all autonomous               ⊆ΣK.
                                             Remark 13. At this point, one may wonder about the relationsystems compatible with these data is
                                                       between informativity for stabilizability (as in Section III) and
              Σs := {A | X+ = AX−} .                     informativity for stabilization.  It  is clear that (U−, X) are
                                                              informative for stabilizability if (U−, X) are informative for  Then, we say the data X are informative for stability if any
                                                                      stabilization by state feedback. However, the reverse statement
matrix A ∈Σs is stable, i.e. Schur. Using Theorem 8 we can   does not hold in general. This is due to the fact that all systemsshow that stability can only be concluded if the ‘true’ system
                                                        (A, B) in Σi/s may be stabilizable, but there may not be acan be uniquely identiﬁed.
                                               common feedback gain K such that A + BK  is stable for
Corollary 11. The data X are informative for stability if and    all of these systems. Note that the existence of a common
only  if X−has full row rank and X+X†−is stable for any   stabilizing K for all systems in Σi/s is essential, since there
                                       −    is no way to distinguish between the systems in Σi/s based onright inverse X†−, equivalently Σs = {As} and As = X+X†
is stable.                                                        the given data (U−, X).

Proof. Since the ‘if’ part is evident, we only prove the ‘only    The following example further  illustrates the difference
if’ part. By taking B = 0, it follows from Theorem 8 that the   between informativity for stabilizability and informativity for
data X are informative for stability if and only if                stabilization.
    rank(X+ −λX−) = n  ∀λ ∈C with |λ| ⩾1.     (17)  Example 14. Consider the scalar system
Let z be such that z⊤X−= 0. Take A ∈Σs and λ > 1 such                      x(t + 1) = u(t),that λ is not an eigenvalue of A. Note that
                                                      where x, u ∈R. Suppose that q = 1, T1 = 1 and x(0) = 0,
      z⊤(A −λI)−1(X+ −λX−) = z⊤X−= 0.           u(0) = 1 and x(1) = 1. This means that U−=  1  and
                                X =  0  1  . It can be shown that Σi/s =     1)  aSince rank(X+     = n, we may conclude that z = 0.                                             {(a,     |  ∈R}.          −λX−)                                         Clearly, all systems in Σi/s are stabilizable, i.e., Σi/sHence, X−has full row rank. Therefore, Σs =      where                                                   ⊆Σstab.                                      {As}         Nonetheless, the data are not informative for stabilization. ThisAs = X+X†−for any right inverse X†−and As is stable.  ■
                                                                               is because the systems (−1, 1) and (1, 1) in Σi/s cannot be sta-                                                                    bilized by the same controller of the form u(t) = Kx(t). We
  Note that there is a subtle but important difference between
                                                          conclude that informativity of the data for stabilizability does
the characterizations (12) and (17). For the ﬁrst the data X
                                                             not imply informativity for stabilization by state feedback.
are assumed to be generated by a system with inputs, whereas
the data for the second characterization are generated by an    The notion of informativity for stabilization by state feed-
autonomous system.                                      back is a speciﬁc example of informativity for control. As

## PDF page 6

6


described in Problem  2, we  will  ﬁrst ﬁnd necessary and   proving the ‘if’ part of the ﬁrst statement. Since K = U−X†−
sufﬁcient conditions for informativity for stabilization by state    is such that Σi/s ⊆ΣK, we have also proven the ‘if’ part offeedback. After this, we will design a corresponding controller,   the second statement as a byproduct.
as described in Problem 3.                                      Next, to prove the ‘only  if’ part of the ﬁrst statement,
  In order to be able to characterize informativity for stabi-   suppose that the data (U−, X) are informative for stabilization
lization, we ﬁrst state the following lemma.                 by state feedback. Let K be such that A + BK is stable for
                                                                               all (A, B)      By Lemma 15 we know thatLemma 15. Suppose that the data (U−, X) are informative            ∈Σi/s.
for stabilization by state feedback, and let K be a feedback                                                                                   I     X−
gain such that Σi/s ⊆ΣK. Then A0 + B0K = 0 for all                 im K ⊆im U−   .
(A0, B0) ∈Σ0i/s. Equivalently,                                                           This implies that X−has full row rank and there exists a right
                       I     X−               im                           .                       inverse X†−such that            K ⊆im U−
                                                                                  I    X−
Proof. We ﬁrst prove that A0 + B0K  is nilpotent for  all                =     X†−.                 (19)                                          K    U−
(A0, B0) ∈Σ0i/s. By hypothesis, A + BK  is stable for all
                                                                       i/s and  By (18), we obtain A + BK = X+X†−, which shows that(A, B) ∈Σi/s. Let (A, B) ∈Σi/s and (A0, B0) ∈Σ0
deﬁne the matrices F := A + BK and F0 := A0 + B0K.
                                      X+X†−is stable. This proves the ‘only if’ part of the ﬁrstThen, the matrix F + αF0 is stable for all α ⩾0. By dividing
                                                                 statement. Finally, by (19), the stabilizing feedback gain K is
by α, it follows that, for all α ⩾1, the spectral radius of the
                                                           indeed of the form K = U−X†−, which also proves the ‘onlymatrix
                         1                                        if’ part of the second statement.              ■
            Mα := αF + F0
is smaller than 1/α. From the continuity of the spectral radius    Theorem 16 gives a characterization of all data that are
by taking the limit as α tends to inﬁnity, we see that F0 =   informative for stabilization by state feedback and provides a
A0 + B0K is nilpotent for all (A0, B0) ∈Σ0i/s. Note that we   stabilizing controller. Nonetheless, the procedure to computehave                                                                    this controller might not be entirely satisfactory since it is not
                                                                    clear how to ﬁnd a right inverse of X−that makes X+X†−
       ((A0 + B0K)T A0, (A0 + B0K)T B0) ∈Σ0i/s            stable. In general, X−has many right inverses, and X+X†−
whenever  (A0, B0)  ∈  Σ0i/s.  This  means  that  (A0 +   can be stable or unstable depending on the particular rightB0K)T (A0 + B0K) is nilpotent. Since the only symmetric   inverse X†−. To deal with  this problem and to solve the
nilpotent matrix is the zero matrix, we see that A0+B0K = 0   design problem, we give a characterization of informativity
for all (A0, B0) ∈Σ0i/s. This is equivalent to                    forThestabilizationfeasibility ofin suchtermsLMI’sof linearcanmatrixbe veriﬁedinequalitiesusing (LMI’s).standard
             ker X⊤−  U −⊤ ⊆ker I K⊤                 methods.
                          I     X−                Theorem 17. The data (U−, X) are informative for stabi-which is equivalent to im                           .        ■             K ⊆im U−                         lization by state feedback if and only if there exists a matrix
                                  Θ ∈RT ×n satisfying  The previous lemma is instrumental in proving the following
theorem that gives necessary and sufﬁcient conditions for                    X−Θ  X+Θ                                    X−Θ = (X−Θ)⊤   and            > 0.   (20)
informativity for stabilization by state feedback.                           Θ⊤X⊤+ X−Θ
Theorem 16. The data (U−, X) are informative for stabiliza-   Moreover, K  satisﬁes Σi/s ⊆ΣK   if and only  if K =tion by state feedback if and only if the matrix X−has full  U−Θ(X−Θ)−1 for some matrix Θ satisfying (20).
row rank and there exists a right inverse X†−of X−such that
                                             Remark 18. To the best of our knowledge, LMI conditions
X+X†−is stable.                                                                   for data-driven stabilization were ﬁrst studied  in  [40]. In
  Moreover, K is such that Σi/s ⊆ΣK  if and only if K =   fact, the linear matrix inequality (20) is the same as that of
U−X†−, where X†−satisﬁes the above properties.                                                                   [40, Theorem 3]. However, an important difference is that
Proof. To prove the ‘if’ part of the ﬁrst statement, suppose   the results in [40] assume that the input u  is persistently
that X−has full row rank and there exists a right inverse X†−   exciting of sufﬁciently high order. In contrast, Theorem 17,
of X−such that X+X†−is stable. We deﬁne K := U−X†−.   as well as Theorem 16, do not require such conditions. The
Next, we see that                                                characterization (20) provides the minimal conditions on the
                                                               data under which it is possible to obtain a stabilizing controller.
                 X−      X+X†−= A B     X†−= A + BK,     (18)                   U−                       Example 19. Consider an unstable system of the form (5),
                                                      where As and Bs are given by
for all (A, B) ∈Σi/s. Therefore, A + BK  is stable for all                      We conclude                                                     that                                                     the data(A, B)                       i.e., Σi/s                                                                                   1.5                                                                            0                                                                                        1      ∈Σi/s,               ⊆ΣK.                                                                                                                                                                    .                                                          As =                                                                                                                                               ,  Bs =          are informative                           for                                 stabilization                                   by state                                                 feedback,   X)(U−,                                                                        1   0.5                                                                                        0

## PDF page 7

                                                                                                                                                  7


We collect data from this system on a single time interval from   Since X−X†−= I, we see that P = X−Θ, which proves
t = 0 until t = 2, which results in the data matrices            the ‘only if’ part of the ﬁrst statement. Finally, by deﬁnition
                                                               of Θ, we have X†−= ΘP −1 = Θ(X−Θ)−1. Recall that            1  0.5
    X =                   −0.25            0   1                      1                                               , U−= −1  −1  .     K = U−X†−, which shows that K  is of the form K =
                                          U−Θ(X−Θ)−1 for Θ satisfying (20). This proves the ‘only if’
Clearly, the matrix X−is square and invertible, and it can be                                                                   part of the second statement and hence the proof is complete.
veriﬁed that                                                                 ■
                              0.5           X+X−1−=      −0.5                          1    0.5
                     √ 2i). We conclude     In addition to the stabilizing controllers discussed in Theo-is stable, since its eigenvalues are 12(1                     ±                   rems 16 and 17, we may also look for a controller of the form
by Theorem 16 that the data (U−, X) are informative for
                                                          u(t) = Kx(t) that stabilizes the system in ﬁnite time. Such a
stabilization by state feedback. The same conclusion can be
                                                                    controller is called a deadbeat controller and is characterized
drawn from Theorem 17 since
                                                    by the property that (As + BsK)tx0 = 0 for all t ⩾n and
                         1                                                                               all                                                                       Thus,                                                                                   a deadbeat                                                                                                           controller                                                                                                                                                       if                                                                                                 and                                                                                                             only if                                         K is                                                          x0            Θ =                     −1                                              ∈Rn.                         0                            2                                                                                              is                                                                                    nilpotent.                                                                     Now,                                                                                                   for a given                                                                                                    matrix                                                                                                  deﬁne                                                       K                                               As                                    + BsK
solves (20). Next, we can conclude from either Theorem 16 or
Theorem 17 that the stabilizing feedback gain in this example               ΣnilK := {(A, B) | A + BK is nilpotent}.
is  unique,         and             given                 by                                                                                       . Finally,           K =                  U−X−1             −=                          −1  −0.5it   is    worth           noting                    that                       the                          data                               are                                 not informative                                                     for                                                system   Then, analogous to the deﬁnition of informativity for stabi-
identiﬁcation. In fact, (A, B)           if and only if               lization by state feedback, we have the following deﬁnition of                       ∈Σi/s                             informativity for deadbeat control.
            1.5 + a1     0.5a1            1 + a1
    A =                                       ,  B =           1 + a2   0.5 + 0.5a2            a2           Deﬁnition 20. We say that the data (U−, X) are informative
                                                                    for deadbeat control if there exists a feedback gain K such
for some a1, a2 ∈R.                                               that Σi/s    K.                                                            ⊆Σnil
Proof of Theorem 17. To prove the  ‘if’ part of the ﬁrst
                                                                  Similarly to Theorem 16, we obtain the following necessary
statement, suppose  that  there  exists a Θ  satisfying  (20).
                                                       and sufﬁcient conditions for informativity for deadbeat control.
In particular, this implies that X−Θ  is symmetric positive
deﬁnite. Therefore, X−has full row rank. By taking a Schur  Theorem 21. The data (U−, X) are informative for deadbeat
complement and multiplying by −1, we obtain                 control if and only  if the matrix X−has full row rank and
                                                                 there exists a right inverse X†−of X−such that X+X†−is
  X+Θ(X−Θ)−1(X−Θ)(X−Θ)−1Θ⊤X⊤+ −X−Θ < 0.       nilpotent.
Since X−Θ   is   positive   deﬁnite,   this   implies   that     Moreover, if this condition is satisﬁed then the feedback gain
X+Θ(X−Θ)−1  is  stable.  In  other words,  there  exists a K := U−X†−yields a deadbeat controller, that is, Σi/s ⊆ΣnilK.right inverse X†−:= Θ(X−Θ)−1 of X−such that X+X†−
is stable. By Theorem 16, we conclude that (U−, X) are  Remark 22. In order to compute a suitable right inverse X†−
informative for stabilization by state feedback, proving the   such that X+X†−is nilpotent, we can proceed as follows. Since
‘if’ part of the ﬁrst statement. Using Theorem 16 once more,  X−has full row rank, we have T ⩾n. We now distinguish
we see  that K  := U−Θ(X−Θ)−1  stabilizes  all systems  two cases: T = n and T > n. In the former case, X−is
in Σi/s, which in turn proves the  ‘if’ part of the second   nonsingular and hence X+X−1−  is nilpotent. In the latter case,
statement.                                                        there exist matrices F ∈RT ×n and G ∈RT ×(T −n) such that
  Subsequently, to prove the ‘only if’ part of the ﬁrst state-   F G  is nonsingular and X− F G =  In  0n×(T −n)  .
ment, suppose  that the data (U−, X) are informative for  Note that X†−is a right inverse of X−if and only if X†−=

                                                                                  −stabilization by state feedback. Let K be any feedback gain  F +GH for some H ∈R(T −n)×n. Finding a right inverse X†
such that Σi/s ⊆ΣK. By Theorem 16, X−has full row rank   such that X+X†−is nilpotent, therefore, amounts to ﬁnding
and K  is of the form K = U−X†−, where X†−is a right H such that X+F + X+GH is nilpotent, i.e. has only zero
inverse of X−such that X+X†−is stable. The stability of   eigenvalues. Such a matrix H can be computed by invoking
X+X†−implies the existence of a symmetric positive deﬁnite   [45, Thm. 3.29 and Thm. 3.32] for the pair (X+F, X+G) and
matrix P such that                                              the stability domain Cg = {0}.
          (X+X†−)P(X+X†−)⊤−P < 0.
Next, we deﬁne Θ := X†−P and note that                     B. Informativity for linear quadratic regulation
                                                             Consider the discrete-time linear system (5). Let
         X+ΘP −1(X+Θ)⊤−P < 0.                be the state sequence of (5) resulting from the input xx0,u(·)and                                                                                                                      u(·)                                                                                                           simplyVia the Schur complement we conclude that                        initial condition x(0) = x0. We omit the subscript and
               P   X+Θ                                                                write x(·) whenever the dependence on x0 and u is clear from                    > 0.
           Θ⊤X⊤+   P                               the context.

## PDF page 8

8


  Associated  to system  (5), we deﬁne the quadratic cost       If the LQR problem is solvable for (A, B, Q, R), we say that
functional                          K given by (23) is the optimal feedback gain for (A, B, Q, R).
           ∞                                 Now, for any given K we deﬁne ΣQ,RK   as the set of all
        J(x0, u) =    x⊤(t)Qx(t) + u⊤(t)Ru(t),     (21)   systems of the form (5) for which K is the optimal feedback
                    t=0                                      gain corresponding to Q and R, that is,      X
where Q = Q⊤is positive semideﬁnite and R = R⊤is   ΣQ,RK  := {(A, B) | K is the optimal gain for (A, B, Q, R)}.positive deﬁnite. Then, the linear quadratic regulator (LQR)
                                                           This gives rise to another notion of informativity in line with
problem is the following:
                                                          Deﬁnition 3. Again, let Σi/s be given by (6).
Problem 4 (LQR). Determine for every initial condition x0                                                        Deﬁnition 24. Given matrices Q and R, we say that the
an input u∗, such that limt→∞xx0,u∗(t) = 0, and the cost                                                               data (U−, X) are informative for linear quadratic regulation
functional J(x0, u) is minimized under this constraint.
                                                              K   .                                                                                       if there exists K such that Σi/s ⊆ΣQ,R
  Such an input u∗is called optimal for the given x0. Of                                                                 In order  to provide necessary and sufﬁcient conditions
course, an optimal input does not necessarily exist for all x0.                                                                   for the corresponding informativity problem, we need the
We say that the linear quadratic regulator problem is solvable                                                             following auxiliary lemma.
for (A, B, Q, R) if for every x0 there exists an input u∗such
that                                      Lemma  25.  Let Q = Q⊤be  positive semideﬁnite and
                                   R = R⊤be positive deﬁnite. Suppose the data (U−, X) are  1) The cost J(x0, u∗) is ﬁnite.
                                                               informative for linear quadratic regulation. Let K be such  2) The limit limt→∞xx0,u∗(t) = 0.
                                                                                                         matrix M and                                                K   . Then, there exist a square  3) The input u∗minimizes the cost functional, i.e.,            that Σi/s ⊆ΣQ,R                                                                        +                                                     a symmetric positive semideﬁnite matrix P   such that for all
                    J(x0, u∗) ⩽J(x0, ¯u)                  (A, B) ∈Σi/s
     for all ¯u such that limt→∞xx0,¯u(t) = 0.        M = A + BK,                                         (24)
  In the sequel, we will require the notion of observable eigen-  P + = A⊤P +A−A⊤P +B(R + B⊤P +B)−1B⊤P +A + Q, (25)
values.       Recall             from e.g. [45,                             Section 3.5] that an eigenvalue  P + −M ⊤P +M = K⊤RK + Q,                       (26)                                       ifλ of A          is (Q, A)-observable
                               K = −(R + B⊤P +B)−1B⊤P +A.                     (27)
               A                rank   −λI = n.                     Proof. Since the data (U−, X) are informative for linear               Q
                                                               quadratic regulation, A+BK is stable for every (A, B) ∈Σi/s.
  The following theorem provides necessary and sufﬁcient  By Lemma 15, this implies that A0 + B0K = 0 for  all
conditions for the solvability of the linear quadratic regulator   (A0, B0) ∈Σ0i/s. Thus, there exists M such that M = A+BK
problem for (A, B, Q, R). This theorem is the discrete-time   for all (A, B) ∈Σi/s. For the rest, note that Theorem+ 23
                                                                                                                     (A,B)analogue to the continuous-time case stated in [45, Theorem   implies that for every (A, B) ∈Σi/s there exists P
10.18].                                                            satisfying the DARE
Theorem 23. Let Q = Q⊤be positive semideﬁnite and R =   P(A,B)+  = A⊤P(A,B)A+
                                                                                                                       (28)
                                                           (A,B)B(R+     + B⊤P(A,B)B)−1B⊤P+            (A,B)A+   + QR⊤be positive deﬁnite. Then the following statements hold:   −A⊤P
  (i)  If (A, B) is stabilizable, there exists a unique largest
                    +                             such that     real symmetric solution P   to the discrete-time algebraic
     Riccati equation (DARE)                     K = −(R + B⊤P(A,B)B)−1B⊤P+             (A,B)A.+           (29)
    P =                                             (22)    It is important to note that, although K is independent of the
                                                                +       A⊤PA−A⊤PB(R+B⊤PB)−1B⊤PA+Q,        choice of (A, B), the matrix P(A,B) might depend on (A, B).
      in the sense that P + ⩾P for                                    every real symmetric P  We will, however, show that also P(A,B)+     is independent of the                       +      satisfying (22). The matrix P   is positive semideﬁnite.                                                            choice of (A, B).
 (ii)  If, in addition to stabilizability of (A, B), every eigen-    By rewriting (28), we see that
     value of A on the unit circle is (Q, A)-observable then
      for every x0 a unique optimal input u∗exists. Further-         P(A,B)+  −M ⊤P(A,B)M+    = K⊤RK + Q.      (30)
     more, this input sequence is generated by the feedback                  +
                                                           Since M  is  stable, P(A,B)  is the unique solution  to the    law u = Kx, where                                                                  discrete-time Lyapunov equation (30), see e.g. [46, Section
                                                                        6]. Moreover, since M and K do not depend on the choice of       K :=   + B⊤P +B)−1B⊤P +A.      (23)                                                                     +              −(R                                 (A, B)             it indeed follows that P(A,B) does not depend                                                             ∈Σi/s,
     Moreover, the matrix A + BK is stable.               on (A,                                                             B).  It follows from (28)–(30) that P + := P(A,B)+
 (iii) In fact, the linear quadratic regulator problem is solvable   satisﬁes (25)–(27).                      ■
      for (A, B, Q, R)  if and only  if (A, B)  is stabilizable
    and every eigenvalue of A on the unit circle is (Q, A)-    The following theorem solves the informativity problem for
     observable.                                                   linear quadratic regulation.

## PDF page 9

                                                                                                                                                  9

Theorem 26. Let Q = Q⊤be positive semideﬁnite and   In addition, it follows from (27) that −(R + B⊤P +B)K =R = R⊤be positive deﬁnite. Then, the data (U−, X) are  B⊤P +A. By using (24), we have
informative for linear quadratic regulation if and only  if at
                                                 B⊤P +M =                        (32)least one of the following two conditions hold:                               −RK.
  (i) The data (U−, X) are informative for system identiﬁca-   Since (31) and (32) hold for all (A, B) ∈Σi/s, we have that
      tion, that is, Σi/s = {(As, Bs)}, and the linear quadratic                A⊤0     regulator problem is solvable for (As, Bs, Q, R). In this                    P +M = 0
                                                  B⊤0     case, the optimal feedback gain K  is of the form (23)
                                                                                                                                                        i/s for all     where P + is the largest real symmetric solution to (22).   for all (A0, B0) ∈Σ0i/s. Note that (FA0, FB0) ∈Σ0
 (ii) For all (A, B) ∈Σi/s we have A = As. Moreover, As is  F ∈Rn×n whenever (A0, B0) ∈Σ0i/s. This means that      stable, QAs = 0, and the optimal feedback gain is given
     by K = 0.                                          A⊤0                                                          F ⊤P +M = 0
                                                 B⊤0
Remark 27. Condition (ii) of Theorem 26 is a pathological
case in which A is stable and QA = 0 for all matrices A   for  all F ∈Rn×n. Therefore, either  A0  B0 = 0 for
                                                                                                            i/s or P +M =  0. The former is equiv-that are compatible with the data. Since x(t) ∈im A for all    all (A0, B0) ∈Σ0
t > 0, we have Qx(t) = 0 for all t > 0 if the input function   alent to Σ0i/s =  {0}. In  this case, we see  that the data
is chosen as u = 0. Additionally, since A is stable, this shows  (U−, X) are informative for system identiﬁcation, equivalently
that the optimal input is equal to u∗= 0. If we set aside   Σi/s = {(As, Bs)}, and the LQR problem is solvable for
condition (ii), the implication of Theorem 26 is the following:   (As, Bs, Q, R). Therefore, condition (i) holds. On the other
if the data are informative for linear quadratic regulation they   hand, if P +M = 0 then we have
are also informative for system identiﬁcation.
                                                        0 = P +M = P +(A + BK)
  At ﬁrst sight, this might seem like a negative result in the
sense that data-driven LQR is only possible with data that         = P + A −B(R + B⊤P +B)−1B⊤P +A
are also informative enough to uniquely identify the system.         =  I −P +B(R + B⊤P +B)−1B⊤ P +A.However, at the same time, Theorem 26 can be viewed as
                                                                   for all (A, B)       From the identitya positive result in the sense that  it provides fundamental                                                                   ∈Σi/s.
justiﬁcation for the data conditions imposed in  e.g.  [40].
                                                                  (I + P +BR−1B⊤)−1 = I −P +B(R + B⊤P +B)−1B⊤,Indeed, in [40] the data-driven inﬁnite horizon LQR problem3
is solved using input/state data under the assumption that the  we see  that P +A = 0 for  all (A, B) ∈Σi/s. Then,  it
input is persistently exciting of sufﬁciently high order. Under   follows from (27) that K = 0. Since A0 + B0K = 0 for
                                                                                                           i/s due to Lemma 15, we see that A0 mustthe latter assumption, the input/state data are informative for    all (A0, B0) ∈Σ0
system identiﬁcation,  i.e., the matrices As and Bs can be   be zero. Hence, we have A = As for all (A, B) ∈Σi/s+   anduniquely determined from data. Theorem 26 justiﬁes such a  As is stable. Moreover, it follows from (31) that P  = Q.
strong assumption on the richness of data in data-driven linear   Therefore, QAs = 0. In other words, condition (ii) is satisﬁed,
quadratic regulation.                                     which proves the theorem.                 ■
  The data-driven ﬁnite horizon LQR problem was solved
under a persistency of excitation assumption in [14]. Our    Theorem 26 gives necessary and sufﬁcient conditions under
results suggest that also in this case informativity for system  which the data are informative for linear quadratic regulation.
identiﬁcation is necessary for data-driven LQR, although fur-  However, it might not be directly clear how these conditions
ther analysis is required to prove this claim.                  can be veriﬁed given input/state data. Therefore, in what
                                                              follows we rephrase the conditions of Theorem 26 in terms
Proof of Theorem 26. We ﬁrst prove the ‘if’ part. Sufﬁciency
                                                               of the data matrices X and U−.
of the condition (i) readily follows from Theorem 23. To prove
the sufﬁciency of the condition (ii), assume that the matrix  Theorem 28. Let Q = Q⊤be positive semideﬁnite and
A  is stable and QA = 0 for  all (A, B) ∈Σi/s. By the  R = R⊤be positive deﬁnite. Then, the data (U−, X) arediscussion following Theorem 26, this implies that u∗= 0 for   informative for linear quadratic regulation  if and only  if at
                                   K   ,   least one of the following two conditions hold:all (A, B) ∈Σi/s. Hence, for K = 0 we have Σi/s ⊆ΣQ,R
i.e., the data are informative for linear quadratic regulation.        (i) The data (U−, X) are informative for system identiﬁca-
  To  prove  the  ‘only  if’  part,  suppose  that  the  data         tion. Equivalently, there exists  V1  V2  such that (9)
(U−, X) are informative for linear quadratic regulation. From        holds. Moreover, the linear quadratic regulator problem
Lemma 25, we know that there exist M and P + satisfying          is solvable for (As, Bs, Q, R), where As = X+V1 and
(24)–(27) for all (A, B) ∈Σi/s. By substituting (27) into (25)      Bs = X+V2.       ×n
and using (24), we obtain                                                     (ii) There exists Θ ∈RT    such that X−Θ = (X−Θ)⊤,
                                        U−Θ = 0,
                                                X−Θ  X+Θ            A⊤P +M = P + −Q.               (31)                                                       > 0.            (33)
                                                Θ⊤X⊤+ X−Θ
  3Note that the authors of [40] formulate this problem as the minimization
of the H2-norm of a certain transfer matrix.                            and QX+Θ = 0.

## PDF page 10

10


Proof. The equivalence of condition (i) of Theorem 26 and   the optimal feedback gain was found by minimizing the trace
condition (i) of Theorem 28 is obvious. It remains to be shown   of a weighted sum of two matrix variables, subject to two
that condition (ii) of Theorem 26 and condition (ii) of Theorem  LMI constraints. The semideﬁnite program in Theorem 29 is
28 are equivalent as well. To this end, suppose that there exists   attractive since the dimension of the unknown P  is (only)
a matrix Θ ∈RT ×n such that the conditions of (ii) holds. By  n× n. In comparison, the dimensions of the two unknowns in
Theorem 17, we have Σi/s ⊆ΣK for K = 0, that is, A is   [40, Theorem 4] are T ×n and m×m, respectively. In general,
stable for all (A, B) ∈Σi/s. In addition, note that              the number of samples T is much larger4 than+ n. An additional                                                                       attractive feature of Theorem 29 is that P   is obtained from
                    X− QX+Θ(X−Θ)−1 = Q A B      Θ(X−Θ)−1 = QA     the data. This is useful since the minimal cost associated to
                      U−                                                       any initial condition x0 can be computed as x⊤0 P +x0.                                                        (34)
                                                     The data-driven LQR approach in [16] is quite different
for all (A, B) ∈Σi/s. This shows that QA = 0 and therefore  from Theorem 29 since the solution to the Riccati equationthat condition (ii) of Theorem 26 holds. Conversely, suppose
                                                                               is approximated using a batch-form solution to the Riccati
that A  is  stable and QA =  0  for  all (A, B) ∈Σi/s.   difference equation. A similar approach was used in [9]–[11],This implies  that K =  0  is a  stabilizing  controller for
                                                                [13] for the ﬁnite horizon data-driven LQR/LQG problem.
all (A, B)        By Theorem 17, there exists a matrix      ×n ∈Σi/s.                                            In the setup of [16], the approximate solution to the Riccati
Θ ∈RT    satisfying the ﬁrst three conditions of (ii). Finally,   equation is exact only if the number of data points tends toit follows from QA = 0 and (34) that Θ also satisﬁes the
                                                                    inﬁnity. The main difference between our approach and the one
fourth equation of (ii). This proves the theorem.      ■                          +                                                                    in [16] is hence that the solution P   to the Riccati equation
                                                         can be obtained exactly from ﬁnite data via Theorem 29.

                                                       Proof  of Theorem  29. We begin with proving the  ﬁrstC. From data to LQ gain
                                                                 statement. Note that
  In this section our goal  is to devise a method in order            ⊤
to compute the optimal feedback gain K directly from the     =                                          X−   P −A⊤PA −Q   −A⊤PB    X−data. For this, we will employ ideas from the study of Riccati  L(P)   U−               + B⊤PB)  U−                                              −B⊤PA    −(R
inequalities (see e.g [47]).                                        for all (A, B)     We claim that the following implication                          +                                ∈Σi/s.  The following theorem asserts that P   as in Lemma 25 can   holds:
be found as the unique solution to an optimization problem                                +                                             P = P ⊤⩾0 and    ⩽0       ⩾P.      (36)involving only the data. Furthermore, the optimal feedback                     L(P)   =⇒P
gain K can subsequently be found by solving a set of linear  To prove this claim, let P be such that P = P ⊤⩾0 and
equations.                                        L(P) ⩽0. Since the data are informative for linear quadratic                                                                   regulation, they are also informative for stabilization by state
Theorem 29. Let Q = Q⊤⩾0 and R = R⊤> 0. Suppose
                                                             feedback. Therefore, the optimal feedback gain K satisﬁes
that the data (U−, X) are informative for linear quadratic
regulation. Consider the linear operator P         deﬁned                          I     X−
                              7→L(P)                       im K ⊆im U−by
                                  ⊤          due to Lemma 15. Therefore, the above expression for       := X⊤      +PX+           −RU−.                                             L(P)  L(P)   −PX−−X⊤   −X⊤−QX−−U             implies that
Let P + be as in Lemma 25. The following statements hold:        ⊤
             +                                              I   P                                   I  (i) The matrix P    is equal to the unique solution to the         −A⊤PA −Q   −A⊤PB      ⩽0                                  K               + B⊤PB) K     optimization problem                             −B⊤PA    −(R
                                                                   for all (A, B) ∈Σi/s. This yields            maximize  tr P
                                                   P   ⊤PM ⩽K⊤RK + Q             subject to P = P ⊤⩾0 and     ⩽0.            −M
                                L(P)            where M is as in Lemma 25. By subtracting this from (26),
 (ii) There exists a right inverse X†−of X−such that       we obtain
                  L(P +)X†−= 0.                (35)             (P + −P) −M ⊤(P + −P)M ⩾0.
                                                           Since M  is  stable,  this discrete-time Lyapunov inequality     Moreover, if X†−satisﬁes (35), then the optimal feedback           +               +                                                               implies that P    ⩾0 and hence P  ⩾P. This proves the     gain is given by K = U−X†−.                        −P                                                           claim (36).
Remark 30. From a design viewpoint, the optimal feedback    Note that R+B⊤P +B is positive deﬁnite. Then, it follows
gain K can be found in the following way. First solve the  from (25) that
semideﬁnite program in Theorem 29(i). Subsequently, com-         +                                              P      +A          +Bpute a solution X†−to the linear equations X−X†−= I and        −A⊤P  −Q   −A⊤P     ⩽0
(35). Then, the optimal feedback gain is given by K = U−X†−.         −B⊤P +A     −(R + B⊤P +B)
                                                                                4In fact, this is always the case under the persistency of excitation conditions
Remark 31. The data-driven LQR problem was ﬁrst solved   imposed in [40] as such conditions can only be satisﬁed provided that T ⩾
using semideﬁnite programming in [40, Theorem 4]. There,  nm + n + m.

## PDF page 11

                                                                                                                                                  11


via a Schur           complement argument.                                    Therefore, L(P +) ⩽0.   A. Stabilization using input, state and output data      +                     +
Since P  ⩾P, we have tr P  ⩾tr P. Together with (36),     Suppose that we collect input/state/output data on ℓtime
this shows that P + is a solution to the optimization problem   intervals     1, . . .,     for i = 1, 2, . . ., q. Let U−, X, X−,                                                                      {0,                                                                         Ti}                                                               deﬁned as                                                                                           in (3) and let Y−be deﬁned in a similarstated in the theorem.                                    and X+ be
  Next, we prove uniqueness. Let ¯P be another solution of  way as U−. Then, we have
the optimization problem. Then, we have that ¯P = ¯P ⊤⩾0,
                                    +                X+    As  Bs  X−
                                                                                                                       (41)                                               =L(¯P) ⩽0, and tr ¯P = tr P +. From (36), we see that P  ⩾¯P.               Y−                                                                      Cs  Ds  U−In particular, this implies that (P +)ii ⩾¯Pii for all i. Together
with tr ¯P = tr P +, this implies that (P +)ii = ¯Pii for all i.   relating the data and the ‘true’ system (38). The set of all
Now, for any i and j, we have                              systems that are consistent with these data is then given by:
    (ei −ej)⊤P +(ei −ej) ⩾(ei −ej)⊤¯P(ei −ej) and         Σi/s/o :=  (A, B, C, D) | X+Y− = CA DB  X−U−      . (42)
    (ei + ej)⊤P +(ei + ej) ⩾(ei + ej)⊤¯P(ei + ej),
                                                               In addition, for given K, L and M, we deﬁne the set of
where ei denotes the i-th standard basis vector. This leads to   systems that are stabilized by the dynamic controller (39) by
(P +)ij ⩽¯Pij and (P +)ij ⩾¯Pij, respectively. We conclude
                                                    A   BM
that (P +)ij = ¯Pij for all i, j. This proves uniqueness.        ΣK,L,M :=  (A, B, C, D) | LC K + LDM   is stable   .
   Finally, we prove the second statement. It follows from (25)
and (27) that                                                   Subsequently, in line with Deﬁnition 3, we consider the
                                                             following notion of informativity:
L(P +) = −(U−−KX−)⊤(R + B⊤P +B) (U−−KX−) .   Deﬁnition 32. We say the data (U−, X, Y−) are informative                                                        (37)
                                                                    for stabilization by dynamic measurement feedback  if thereThe optimal feedback K  is stabilizing, therefore  it follows
                                                                      exist matrices K, L and M such that Σi/s/ofrom Theorem 16 that K can be written as K = U−Γ, where                                  ⊆ΣK,L,M.
Γ is some right inverse of X−. Note that this implies the    As in the general case of informativity for control, we
existence of a right inverse X†−of X−satisfying (35). Indeed,   consider two consequent problems: First, to characterize infor-
X†−:= Γ is such a matrix by (37). Moreover, if X†−is a right   mativity for stabilization in terms of necessary and sufﬁcient
inverse of X−satisfying (35) then (U−−KX−)X†−= 0   conditions on the data and next to design a controller basedby (37) and positive deﬁniteness of R. We conclude that the  on these data. To aid in solving these problems, we will ﬁrst
optimal feedback gain is equal to K = U−X†−, which proves   investigate the case where U−does not have full row rank. In
the second statement.                    ■   this case, we will show that the problem can be ‘reduced’ to
                                                                 the full row rank case.
                                                            For this, we start with the observation that any U−∈Rm×T                                                               of row rank k < m can be decomposed as U−= S ˆU−, where      V. CONTROL USING INPUT AND OUTPUT DATA
                                           S has full column rank and ˆU−∈Rk×T has full row rank.  In this section, we will consider problems where the output                                         We now have the following lemma:
does play a role. In particular, we will consider the problem
of stabilization by dynamic measurement feedback. We will  Lemma 33. Consider the data (U−, X, Y−) and the corre-
ﬁrst consider this problem based on input, state and output   sponding set Σi/s/o. Let S be a matrix of full column rank
measurements. Subsequently, we will turn our attention to the   such that U−= S ˆU−with ˆU−a matrix of full row rank. Let
case of input/output data.                               S† be a left inverse of S.
  Consider the ‘true’ system                               Then the data (U−, X, Y−) are informative for stabilization
                                                        by dynamic measurement feedback  if and only  if the data
              x(t + 1) = Asx(t) + Bsu(t)           (38a)   (ˆU−, X, Y−) are informative  for  stabilization by dynamic
                   y(t) = Csx(t) + Dsu(t).          (38b)  measurement feedback.
                                                                 In particular, if we let ˆΣi/s/o be the set of systems consistent
We want to design a stabilizing dynamic controller of the form                                                              with the ‘reduced’ data set (ˆU−, X, Y−), and if ˆK ˆL and Mˆ
             w(t + 1) = Kw(t) + Ly(t)           (39a)   are real matrices of appropriate dimensions, then:
                   u(t) = Mw(t)                   (39b)           Σi/s/o ⊆ΣK,L,M =⇒ˆΣi/s/o ⊆ΣK,L,S†M,    (43)
                                                                                                   K,ˆL,ˆ  Mˆ                                                                                                                      K,ˆL,Sˆ   M.ˆ      (44)such that the closed-loop system, given by                                   ˆΣi/s/o ⊆Σ                                                                 =⇒Σi/s/o ⊆Σ
                                                            Proof. First note that        x(t + 1)     As    BsM      x(t)
           =                                              ,       w(t + 1)    LCs K + LDsM   w(t)                         X+      ˆA   ˆB  X−
                                                                               ˆΣi/s/o =   (ˆA, ˆB, ˆC, ˆD) |  Y− =  ˆC   ˆD   ˆU−      .
is stable. This is equivalent to the condition that
                                         We will start by proving the following two implications:
                As    BsM
                                                        (40)
               LCs K + LDsM                      (A, B, C, D) ∈Σi/s/o=⇒(A, BS, C, DS) ∈ˆΣi/s/o,    (45)
                                                                     (ˆA, ˆB, ˆC, ˆD)                 ˆA, ˆBS†, ˆC, ˆDS†)           (46)is a stable matrix.                                                              ∈ˆΣi/s/o=⇒(                ∈Σi/s/o.

## PDF page 12

12

To prove implication (45), assume that (A, B, C, D) ∈Σi/s/o.  The controller proposed in (a), (b), (c) is a so-called observer-Then, by deﬁnition                                        based controller, see e.g. [45, Section 3.12]. The feedback
                                                              gains M and L can be computed using standard methods, for
           X+   A B  X−
             =                         .                 example via pole placement or LMI’s.
             Y−    C D  U−
                                                       Proof of Theorem 34. To prove the ‘if’ part, suppose that
From the deﬁnition of S, we have U−= S ˆU−. Substitution                                                               conditions (i) and (ii) are satisﬁed. This implies the existence
of this results in                                                               of the matrices (K, L, M) as deﬁned in items (a), (b) and
     X+   A B  X−    A BS  X−               (c). We will now show that these matrices indeed constitute
       =          =                           .
      Y−    C D  S ˆU−   C DS   ˆU−           a stabilizing controller. Note that by condition (i), Σi/s/o =
This implies that (A, BS, C, DS)         The implication   {(As, Bs, Cs, Ds)} with                                  ∈ˆΣi/s/o.
(46) can be proven similarly by substitution                                            of ˆU−= S†U−.              As  Bs = X+V1  X+V2   .          (47)
                                                             Cs  Ds     Y−V1  Y−V2  To prove the lemma, suppose that the data (U−, X, Y−)
are informative for  stabilization by dynamic measurement  By deﬁnition of K, L and M, the matrices As + BsM and
feedback. This means that there exist K, L, and M such that  As −LCs are stable and K = As + BsM −LCs −LDsM.                                                           This implies that (40) is stable since the matrices            A   BM
             LC K + LDM                    As      BsM           As + BsM   BsM
                                                                                and
                                              LCs  As + BsM                  0     Asis  stable  for  all (A, B, C, D)             In  particular,  if              −LCs               −LCs                          ∈Σi/s/o.
                                                                                            (U−, X, Y−)(ˆA, ˆB, ˆC, ˆD) ∈ˆΣi/s/o then (ˆA, ˆBS†, ˆC, ˆDS†) ∈Σi/s/o by   are similar [45, Section 3.12]. We conclude that
(46). This means that the matrix                                are informative for  stabilization by dynamic measurement
                                                          feedback and that the recipe given by (a), (b) and (c) leads to                       ˆA     ˆBS†M
                                                           a stabilizing controller (K, L, M).
            L ˆC K + L ˆDS†M
                                                                                         It remains to prove the ‘only if’ part. To this end, suppose
is  stable  for  all  (ˆA, ˆB, ˆC, ˆD)      ˆΣi/s/o. In other words,   that the data (U−, X, Y−) are informative for stabilization by                    ∈                        dynamic measurement feedback. Let (K, L, M) be such that
ˆΣi/s/o ⊆ΣK,L,S†M and hence implication (43) holds and the   Σi/s/o            This means thatdata (ˆU−, X, Y−) are informative for stabilization by dynamic       ⊆ΣK,L,M.
measurement feedback. The proofs of (44) and the ‘if’ part of              A   BM
the theorem are analogous and hence omitted.       ■               LC K + LDM

                                                                               is stable for all (A, B, C, D)          Let ζ      and η  We will now solve the informativity and design problems                                                                                  ∈Σi/s/o.    ∈Rn     ∈                                     Rm be such that
under the condition that U−has full row rank.
                                                      X−
Theorem 34. Consider the data (U−, X, Y−) and assume that                 ζ⊤  η⊤    = 0.                                                            U−
U−has full row rank. Then (U−, X, Y−) are informative for
stabilization by dynamic measurement feedback if and only if  Note that (A+ζζ⊤, B+ζη⊤, C, D) ∈Σi/s/o if (A, B, C, D) ∈
the following conditions are satisﬁed:                            Σi/s/o. Therefore, the matrix
  (i) We have                                          A   BM        ζζ⊤  ζη⊤M
                X−                                 + α
                   rank    = n + m.                  LC K + LDM        0     0
                  U−
                                                                               is stable                                                                             for all α ∈R. We conclude that the spectral radius     Equivalently, there exists  V1  V2  such that (9) holds.   of                                                                   the matrix
     This means that
                                                                1  A   BM       ζζ⊤  ζη⊤M
                                        Wα :=             +
             Σi/s/o = {(X+V1, X+V2, Y−V1, Y−V2)}.                α LC K + LDM      0      0
                                                                               is smaller than 1/α. By taking the limit as α →∞, we
 (ii) The   pair   (X+V1, X+V2)    is    stabilizable   and   see  that the spectral radius of ζζ⊤must be zero due to
    (Y−V1, X+V1) is detectable.                              the continuity of spectral radius. Therefore, ζ must be zero.
                                                           Since U−has  full column rank, we can conclude that ηMoreover, if the above conditions are satisﬁed, a stabilizing
                                                      must be zero too. This proves that condition (i) and thereforecontroller (K, L, M) can be constructed as follows:
                                                                Σi/s/o =      Bs, Cs,       Since the controller (K, L, M)(a) Select a matrix M such that X+(V1 + V2M) is stable.             {(As,       Ds)}.
                                                                       stabilizes (As, Bs, Cs, Ds), the pair (As, Bs) is stabilizable
(b) Choose a matrix L such that (X+ −LY−)V1 is stable.    and (Cs, As) is detectable. By (47) we conclude that condition
(c) Deﬁne K := (X+ −LY−)(V1 + V2M).                            (ii) is also satisﬁed. This proves the theorem.       ■
Remark 35. Under the condition that U−has full row rank,
Theorem 34 asserts that in order to construct a stabilizing    The following corollary follows from Lemma 33 and Theo-
dynamic controller, it is necessary that the data are rich enough  rem 34 and gives necessary and sufﬁcient conditions for infor-
to identify the system matrices As, Bs, Cs and Ds uniquely.   mativity for stabilization by dynamic measurement feedback.

## PDF page 13

                                                                                                                                                  13


Note that we do not make any a priori assumptions on the  n that admit the same input/output data. This leads to the
rank of U−.                                                  following set of consistent systems:
Corollary 36. Let S be any full column rank matrix such that    Σi/o :=  (A, B, C, D) | ∃X ∈Rn×(T +1) s.t. (48) holds   .U−= S ˆU−with ˆU−full row rank k. The data (U−, X, Y−)                                              n                            oare informative for  stabilization by dynamic measurement  As in the previous section, we wish to ﬁnd a controller of
feedback  if and only  if the following two conditions are   the form (39) that stabilizes the system. This means that,
satisﬁed:                                                           in line with Deﬁnition 3, we have the following notion of
                                                                  informativity:
  (i) We have
                 X−                            Deﬁnition 38. We say the data (U−, Y−) are informative for
                   rank    = n + k.
                            ˆU−                                  stabilization by dynamic measurement feedback if there exist
                                                              matrices K, L and M such that Σi/o ⊆ΣK,L,M.     Equivalently, there exists a matrix  V1  V2  such that
                                                                 In order to obtain conditions under which (U−, Y−) are
            X−               I  0                   informative for stabilization, it may be tempting to follow the
                       V1  V2 =             .                    ˆU−             0  I                same steps as in Section V-A. In that section we ﬁrst proved
                                                                      that we can assume without loss of generality that U−has full
 (ii) The   pair   (X+V1, X+V2)    is    stabilizable   and                                                   row rank. Subsequently, Theorem 34 and Corollary 36 charac-
    (Y−V1, X+V1) is detectable.                                                                       terize informativity for stabilization by dynamic measurement
Moreover, if the above conditions are satisﬁed, a stabilizing   feedback based on input, state and output data. It turns out that
controller (K, L, M) is constructed as follows:            we can perform the ﬁrst of these two steps for input/output
(a) Select a matrix Mˆ such that X+(V1 + V2 M)ˆ   is stable.   data as well. Indeed, in line with Lemma 33, we can state the
   Deﬁne M := S M.ˆ                                          following:
(b) Choose a matrix L such that (X+               is stable.                                        Lemma 39. Consider the data (U−, Y−) and the correspond-                          −LY−)V1                            M).ˆ(c) Deﬁne K := (X+       + V2                                                              ing set Σi/o. Let S be a matrix of full column rank such that                −LY−)(V1
Remark 37. In the previous corollary it is clear that the system U−= S ˆU−with ˆU−a matrix of full row rank.
matrices of the data-generating system are related to the data    Then the data (U−, Y−) are informative for stabilization
via                                                     by dynamic measurement feedback  if and only  if the data
           As  BsS   X+                               (ˆU−, Y−) are informative for stabilization by dynamic mea-              =       V1  V2  .
            Cs  DsS    Y−                           surement feedback.

Therefore the corollary shows that informativity for stabiliza-    The proof of this lemma is analogous to that of Lemma 33
tion by dynamic measurement feedback requires that As and  and therefore omitted. Lemma 39 implies that without loss of
Cs can be identiﬁed uniquely from the data. However, this   generality we can consider the case where U−has full row
does not hold for Bs and Ds in general.                        rank.
                                                                 In contrast to the ﬁrst step, the second step in Section V-A
                                                                         relies heavily on the afﬁne structure of the considered set
B. Stabilization using input and output data
                                                                   Σi/s/o. Indeed, the proof of Theorem 34 makes use of the
  Recall that we consider a system of the form (38). When   fact that Σ0i/s/o is a subspace. However, the set Σi/o is not
given input, state and output data, any system (A, B, C, D)   an afﬁne  set. This means that  it  is not straightforward to
consistent with these data satisﬁes                            extend the results of Corollary 36 to the case of input/output
           X+   A B  X−                    measurements.
             =                         .             (48)     Nonetheless, under certain conditions on the input/output             Y−    C D  U−
                                                               data  it  is possible to construct the corresponding state se-
In this section, we will consider the situation where we have   quence X of (38) up to similarity transformation. In fact,
access to input and output measurements only. Moreover, we   state reconstruction is one of the main themes of subspace
assume that the data are collected on a single time interval,   identiﬁcation, see e.g. [2], [48]. The construction of a state
i.e. q = 1. This means that our data are of the form (U−, Y−),   sequence would allow us to reduce the problem of stabilization
where                                                       using input/output data to that with input, state and output
                                                                     data. The following result gives sufﬁcient conditions on the
       U−:=  u(0)  u(1)    · · ·  u(T −1)        (49a)   data (U−, Y−) for state construction.
                                                     To state the result, we will ﬁrst require a few standard pieces       Y−:=  y(0)  y(1)    · · ·  y(T −1)  .      (49b)
                                                               of notation. First, let f(0), . . . , f(T    be a signal and ℓ< T ,  Again, we are interested in informativity of the data, this                           −1)                                                             then we deﬁne the Hankel matrix of depth ℓas
time given by (U−, Y−). Therefore we wish to consider the set
of all systems of the form (38) with the state space dimension5                   f(0)    f(1)    · · ·    f(T −ℓ)                                                                        f(1)    f(2)    · · ·  f(T −ℓ+ 1)  5The state space dimension of the system may be known a priori. In the        = case that it is not, it can be computed using subspace identiﬁcation methods,      Hℓ(f)                                            ...                                         ...                                                                                 ...
see e.g. [2, Theorem 2].                                           f(ℓ−1)  f(ℓ)    · · ·    f(T −1)                                                                                                                                                                                                                                                                        .

## PDF page 14

14


Given input and output data of the form (49), and k such that    An interesting question is whether the conditions of Corol-
2k < T we consider H2k(u) and H2k(y). Next, we partition   lary 41 can be sharpened to necessary and sufﬁcient condi-our data into so-called ‘past’ and ‘future’ data as                 tions. In this case it would be of interest to investigate whether
                                                         such conditions are weaker than those for informativity for
                  Up              Yp
          H2k(u) = Uf   ,  H2k(y) =  Yf   ,             system identiﬁcation.                                                       At this moment, we do not have a conclusive answer to
where  Up, Uf, Yp  and  Yf   all  have k  block  rows.  Let   the above question. However, we note that even for subspace
x(0), . . . , x(T ) denote the state trajectory of (38) compatible   identiﬁcation there are no known necessary and sufﬁcient con-
with a given (U−, Y−). We now denote                          ditions for data to be informative, although several sufﬁcient
                                                               conditions exist, e.g. [48, Theorems 3 and 5], [2, Theorem 2]
          Xp =  x(0)    · · ·  x(T −2k)  ,               and [49, Theorems 3 and 4].
          Xf = x(k)    · · ·  x(T −k)  .
                                                                 VI. CONCLUSIONS AND FUTURE WORK
   Lastly, let rs(M) denote the row space of the matrix M.
                                                                 Results in data-driven control should clearly highlight theNow we have the following result, which is a rephrasing of
                                                                 differences and possible advantages as compared to system[48, Theorem 3].
                                                                 identiﬁcation paired with model-based  control. One  clear
Theorem 40. Consider the system (38) and assume  it  is   advantage of data-driven control is its capability of solving
minimal. Let the input/output data (U−, Y−) be as in (49).   problems in the presence of data that are not informative
Assume that k is such that n < k < 12T . If                      for system identiﬁcation. Therefore, informativity is a very
                                                             important concept for data-driven analysis and control.
              rank H2k(u) = 2km + n,            (50)     In this paper we have introduced a comprehensive frame-
                   H2k(y)                           work for studying informativity problems. We have applied
then                                                                    this framework to analyze several system-theoretic properties
                     Up         Uf                on the basis of data. The same framework was used to solve
          rs(Xf) = rs                                   ,                       Yp   ∩rs   Yf                   multiple data-driven control problems.
                                                                 After solving these problems, we have made the comparison
and this row space is of dimension n.
                                                       between our data-driven methods, and the ‘classical’ combina-
  Under the conditions of this theorem, we can now ﬁnd   tion of identiﬁcation and model-based control. We have shown
the ‘true’ state sequence Xf up to similarity transformation.   that for many analysis and control problems, such as con-
That is, we can ﬁnd ¯X = SXf for some unknown invertible   trollability analysis and stabilization, the data-driven approach
matrix S. This means that, under these conditions, we obtain   can indeed be performed on data that are not informative for
an input/state/output trajectory given by the matrices          system identiﬁcation. On the other hand, for data-driven linear
                                                               quadratic regulation it has been shown that informativity for
                                                         system identiﬁcation is a necessary condition. This effectively   ¯U−= u(k)  u(k + 1)    · · ·  u(T −k −1)  ,    (51a)
   ¯Y−= y(k)  y(k + 1)    · · ·  y(T −k −1)  ,    (51b)  means that for this data-driven control problem, we have given
      ¯X = S x(k)  x(k + 1)                                a theoretic justiﬁcation for the use of persistently exciting data.                                                · · ·  x(T −k)  .      (51c)
  We can now state the following sufﬁcient condition for                                                           Future work
informativity for stabilization with input/output data.
                                                 Due to the generality of the introduced framework, many
Corollary 41. Consider the system (38) and assume  it  is   different problems can be studied in a similar fashion: one
minimal. Let the input/output data (U−, Y−) be as in (49).   could consider different types of data, where more results
Assume that k  is such that n < k <  12T . Then the data   based on only input and output data would be particularly
(U−, Y−) are informative for stabilization by dynamic mea-   interesting. Many other system-theoretic properties could be
surement feedback if the following two conditions are satisﬁed:   considered as well, for example, analyzing passivity or tack-
  (i) The rank condition (50) holds.                              ling robust control problems based on data.
 (ii) The data (¯U−, ¯X, ¯Y−), as deﬁned in (51), are informative       It would also be of interest to generalize the model class
      for stabilization by dynamic measurement feedback.      under consideration. One could, for instance, consider larger
                                                                   classes of systems like differential algebraic or polynomial
Moreover, if these conditions are satisﬁed, a stabilizing con-
                                                              systems. On the other hand, the class under consideration
troller (K, L, M) such that Σi/o ⊆ΣK,L,M can be found by   can also be made smaller by prior knowledge of the system.applying Corollary 36 (a),(b),(c) to the data (¯U−, ¯X, ¯Y−).
                                                         For example, the system might have an observed network
  The conditions provided in Corollary 41 are sufﬁcient, but   structure, or could in general be parametrized.
not necessary for informativity for stabilization by dynamic   A framework similar to ours could be employed in the
measurement feedback. In addition, it can be shown that data   presence of disturbances, which  is a problem of practical
satisfying these conditions are also informative for system   interest. A study of data-driven control problems in this situ-
identiﬁcation, in the sense that Σi/o contains only the ‘true’   ation is particularly interesting, because system identiﬁcation
system (38) and all systems similar to it.                             is less straightforward. We note that data-driven stabilization

## PDF page 15

                                                                                                                                                  15


under measurement noise has been studied in [40] and under    [17] G. Baggio, V. Katewa, and F. Pasqualetti, “Data-driven minimum-energy
unknown disturbances in [50]. Additionally, the data-driven         controls for linear systems,” IEEE Control Systems Letters, vol. 3, no. 3,
                                                                                     pp. 589–594, July 2019.
LQR problem is popular in the machine learning community,   [18]  S. Mukherjee, H. Bai, and A. Chakrabortty, “On model-free reinforce-
where it is typically assumed that the system is inﬂuenced by        ment learning of reduced-order optimal control for singularly perturbed
(Gaussian) process noise, see e.g. [51].                                    systems,” in IEEE Conference on Decision and Control, Dec 2018, pp.
                                                                           5288–5293.
  In this paper, we have assumed that the data are given.    [19]  S. Alemzadeh and M. Mesbahi, “Distributed Q-learning for dynamically
Yet another problem of practical interest is that of experiment        decoupled systems,” in Proceedings of the American Control Confer-
design, where inputs need to be chosen such that the resulting         ence, July 2019, pp. 772–777.
                                                                                [20] W. Favoreel, B. De Moor, and M. Gevers, “SPC: Subspace predictive
data are informative. In system identiﬁcation, this problem          control,” IFAC Proceedings Volumes, vol. 32, no. 2, pp. 4004–4009,
led to the notion of persistence of excitation. For example,        1999.
it is shown in [37] that the rank condition (8) can be imposed    [21]  J. R. Salvador, D. Mu˜noz de la Pe˜na, T. Alamo, and A. Bemporad,
                                                                               “Data-based predictive control via direct weight optimization,” IFAC-
by injecting an input sequence that is persistently exciting of        PapersOnLine, vol. 51, no. 20, pp. 356–361, 2018.
order n + 1. However, as we have shown, this rank condition    [22]  J. Coulson, J. Lygeros, and F. D¨orﬂer, “Data-enabled predictive control:
is not necessary for some data-driven control problems, like         In the shallows of the DeePC,” in Proceedings of the European Control
                                                                                 Conference, June 2019, pp. 307–312.
stabilization by state feedback. The question therefore arises    [23]  S. Formentin, A. Karimi, and S. M. Savaresi, “Optimal input design for
whether we can ﬁnd tailor-made conditions on the input only,          direct data-driven tuning of model-reference controllers,” Automatica,
that guarantee informativity for data-driven control.                        vol. 49, no. 6, pp. 1874–1882, 2013.
                                                                                [24] L. Campestrini, D. Eckhard, A. S. Bazanella, and M. Gevers, “Data-
                                                                                     driven model reference control design by prediction error identiﬁcation,”
             ACKNOWLEDGEMENTS                               Journal of the Franklin Institute, vol. 354, no. 6, pp. 2628–2647, 2017.
                                                                                [25] L. H. Keel and S. P. Bhattacharyya, “Controller synthesis free of analyt-
  We thank our colleague Prof. Arjan van der Schaft for his                                                                                                   ical models: Three term controllers,” IEEE Transactions on Automatic
valuable comments.                                                             Control, vol. 53, no. 6, pp. 1353–1369, July 2008.
                                                                                [26] M. Fliess and C. Join, “Model-free control,” International Journal of
                  REFERENCES                                       Control, vol. 86, no. 12, pp. 2228–2252, 2013.
                                                                                [27] Z. Hou and Z. Wang, “From model-based control to data-driven control:
 [1] L. Ljung, System Identiﬁcation: Theory for the User, ser. Prentice Hall         Survey, classiﬁcation and perspective,” Information Sciences, vol. 235,
     information and system sciences series.   Prentice Hall PTR, 1999.             pp. 3–35, 2013.
 [2]  P. van Overschee and B. de Moor, Subspace Identiﬁcation for Linear    [28] U. S. Park and M. Ikeda, “Stability analysis and control design of LTI
     Systems: Theory, Implementation,  Applications.   Kluwer Academic          discrete-time systems by the direct use of time series data,” Automatica,
      Publishers, 1996.                                                                     vol. 45, no. 5, pp. 1265–1271, 2009.
 [3]  J. G. Ziegler and N. B. Nichols, “Optimum  settings  for automatic    [29] Z. Wang and D. Liu, “Data-based  controllability and  observability
      controllers,” Transactions of the ASME, vol. 64, pp. 759–768, 1942.             analysis of linear discrete-time systems,” IEEE Transactions on Neural
 [4] K. J. ˚Astr¨om and B. Wittenmark, Adaptive Control.  Addison-Wesley,         Networks, vol. 22, no. 12, pp. 2388–2392, Dec 2011.
     1989.                                                                     [30] D. Liu,  P. Yan, and Q. Wei, “Data-based  analysis of discrete-time
 [5] H. Hjalmarsson, S. Gunnarsson, and M. Gevers, “A convergent iterative          linear systems in noisy environment: Controllability and observability,”
      restricted complexity control design scheme,” in Proceedings of the         Information Sciences, vol. 288, pp. 314–329, 12 2014.
    IEEE Conference on Decision and Control, vol. 2, Dec 1994, pp. 1735–    [31] H. Niu, H. Gao, and Z. Wang, “A data-driven controllability measure
     1740.                                                                               for linear discrete-time systems,” in IEEE 6th Data Driven Control and
 [6] H. Hjalmarsson, M. Gevers, S. Gunnarsson, and O. Lequin, “Iterative        Learning Systems Conference, May 2017, pp. 455–466.
     feedback tuning: theory and applications,” IEEE Control Systems Mag-    [32] B. Zhou, Z. Wang, Y. Zhai, and H. Yuan, “Data-driven analysis methods
      azine, vol. 18, no. 4, pp. 26–41, Aug 1998.                                       for controllability and observability of a class of discrete  lti systems
 [7] M. G. Safonov and  T. Tsao, “The unfalsiﬁed  control concept and         with delays,” in IEEE 7th Data Driven Control and Learning Systems
      learning,” IEEE Transactions on Automatic Control, vol. 42, no. 6, pp.         Conference, May 2018, pp. 380–384.
     843–847, June 1997.                                                      [33]  T. M. Maupong, J. C. Mayo-Maldonado, and P. Rapisarda, “On Lya-
 [8]  S.  J. Bradtke, “Reinforcement  learning  applied  to  linear  quadratic        punov  functions and  data-driven  dissipativity,”  IFAC-PapersOnLine,
      regulation,”  in Advances in Neural Information Processing Systems,          vol. 50, no. 1, pp. 7783–7788, 2017.
     1993, pp. 295–302.                                                       [34] A. Romer,  J. M. Montenbruck, and F. Allg¨ower, “Determining  dis-
 [9] R. E. Skelton and G. Shi, “The data-based LQG control problem,” in          sipation inequalities from input-output samples,” IFAC-PapersOnLine,
     Proceedings of the IEEE Conference on Decision and Control, Dec          vol. 50, no. 1, pp. 7789–7794, 2017.
     1994, pp. 1447–1452.                                                     [35]  J.  Berberich  and   F.  Allg¨ower,  “A  trajectory-based  framework
[10] K. Furuta and M. Wongsaisuwan, “Discrete-time LQG dynamic con-          for  data-driven  system  analysis  and  control,”  Available  online  at
       troller design using plant Markov parameters,” Automatica,  vol. 31,         https://arxiv.org/abs/1903.10723, 2019.
      no. 9, pp. 1317–1324, 1995.                                              [36] A. Romer, J. Berberich, J. K¨ohler, and F. Allg¨ower, “One-shot veriﬁ-
[11] G. Shi and R. Skelton, “Markov data-based LQG  control,” ASME         cation of dissipativity properties from input-output data,” IEEE Control
     Journal of Dynamical Systems, Measurement, and Control, vol. 122,        Systems Letters, vol. 3, no. 3, pp. 709–714, July 2019.
      no. 3, pp. 551–559, 1998.                                                [37]  J. C. Willems, P. Rapisarda, I. Markovsky, and B. L. M. De Moor, “A
[12] W. Favoreel, B. De Moor, P. Van Overschee, and M. Gevers, “Model-free         note on persistency of excitation,” Systems & Control Letters, vol. 54,
     subspace-based LQG-design,” in Proceedings of the American Control         no. 4, pp. 325–329, 2005.
     Conference, vol. 5, June 1999, pp. 3372–3376.                            [38]  I. Markovsky and P. Rapisarda, “Data-driven simulation and control,”
[13] W. Aangenent, D. Kostic, B. de Jager, R. van de Molengraft, and         International Journal of Control, vol. 81, no. 12, pp. 1946–1959, 2008.
    M. Steinbuch, “Data-based optimal  control,”  in Proceedings  of the    [39]  T. M. Maupong and P. Rapisarda, “Data-driven control: A behavioral
     American Control Conference, June 2005, pp. 1460–1465.                     approach,” Systems & Control Letters, vol. 101, pp. 37–43, 2017.
[14]  I. Markovsky and P. Rapisarda, “On the linear quadratic data-driven    [40] C. De  Persis  and  P.  Tesi,  “Formulas  for  data-driven  control:
      control,” in European Control Conference, July 2007, pp. 5313–5318.           Stabilization,   optimality  and   robustness,”   Available   online   at
[15] B. Pang, T. Bian, and Z. Jiang, “Data-driven ﬁnite-horizon optimal          https://arxiv.org/pdf/1903.06842.pdf, 2019.
      control for linear time-varying discrete-time systems,” in Proceedings    [41]  J. Berberich, J. K¨ohler, M. A. M¨uller, and F. Allg¨ower, “Data-driven
      of the IEEE Conference on Decision and Control, Dec 2018, pp. 861–        model  predictive  control with  stability and  robustness  guarantees,”
     866.                                                                           Available online at https://arxiv.org/abs/1906.04679, 2019.
[16] G.  R.  Gonc¸alves  da  Silva,  A.  S.  Bazanella,  C.  Lorenzi,  and    [42] L. Huang, J. Coulson, J. Lygeros, and F. D¨orﬂer, “Data-enabled predic-
     L. Campestrini, “Data-driven LQR control design,” IEEE Control Sys-           tive control for grid-connected power converters,” Available online at
     tems Letters, vol. 3, no. 1, pp. 180–185, 2019.                                  https://arxiv.org/abs/1903.07339, 2019.

## PDF page 16

16



[43] M. Gevers, A. S. Bazanella, X. Bombois, and L. Miskovic, “Identiﬁ-
      cation and the information matrix: How to get just sufﬁciently rich?”
    IEEE Transactions on Automatic Control, vol. 54, no. 12, Dec 2009.
[44] M. Gevers, A. S. Bazanella, D. F. Coutinho, and S. Dasgupta, “Iden-
      tiﬁability and excitation of polynomial systems,” in Proceedings of the
    IEEE Conference on Decision and Control, Dec 2013, pp. 4278–4283.
[45] H. L. Trentelman, A. A. Stoorvogel, and M. Hautus, Control Theory for
     Linear Systems.  London, UK: Springer Verlag, 2001.
[46]  V. Simoncini, “Computational methods for linear matrix equations,”
    SIAM Review, vol. 58, no. 3, pp. 377–441, 2016.
[47] A. C. M. Ran and R. Vreugdenhil, “Existence and comparison theo-
     rems for algebraic Riccati equations for continuous- and discrete-time
     systems,” Linear Algebra and its Applications, vol. 99, pp. 63–83, 1988.
[48] M. Moonen, B. De Moor, L. Vandenberghe, and J. Vandewalle, “On-
     and off-line identiﬁcation of linear state-space models,” International
     Journal of Control, vol. 49, no. 1, pp. 219–232, 1989.
[49] M. Verhaegen and P. Dewilde, “Subspace model identiﬁcation part 1.
      the output-error state-space model identiﬁcation class of algorithms,”
      International Journal of Control, vol. 56, no. 5, pp. 1187–1210, 1992.
[50]  J.  Berberich,  A.  Romer,  C.  W.  Scherer,  and   F.  Allgower,
     “Robust  data-driven  state-feedback  design,”  Available  online  at
      https://arxiv.org/pdf/1909.04314v1.pdf, 2019.
[51]  S. Dean, H. Mania, N. Matni, B. Recht, and S. Tu, “On the sample com-
      plexity of the linear quadratic regulator,” Foundations of Computational
     Mathematics, Aug 2019.