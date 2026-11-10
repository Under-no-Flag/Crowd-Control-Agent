5202
nuJ
02
]ME.noce[
3v32671.2132:viXra
Decision Theory for Treatment Choice Problems
with Partial Identification∗
José Luis Montiel Olea† Chen Qiu‡ Jörg Stoye§
June 2025
Abstract
We apply classical statistical decision theory to a large class of treatment choice problems
with partial identification. We show that, in a general class of problems with Gaussian
likelihood, all decision rules are admissible; it is maximin-welfare optimal to ignore all data;
and, for severe enough partial identification, there are infinitely many minimax-regret optimal
decision rules, all of which sometimes randomize the policy recommendation. We uniquely
characterize the minimax-regret optimal rule that least frequently randomizes, and show that,
in some cases, it can outperform other minimax-regret optimal rules in terms of what we term
profiled regret. We analyze the implications of our results in the aggregation of experimental
estimates for policy adoption, extrapolation of Local Average Treatment Effects, and policy
making in the presence of omitted variable bias.
Keywords: Statistical decision theory, treatment choice, partial identification.
∗WethankXavierD’Haultfoeuille(theEditor)andthreeanonymousreferees,KarunAdusumilli,IsaiahAndrews,
Tim Armstrong, Larry Blume, Tim Christensen, Tommaso Denti, Kei Hirano, Hiro Kaido, Tetsuya Kaji, Charles
Manski, DouglasMiller, FrancescaMolinari, AlexTetenov, KoheiYata, seminaraudiencesatBerkeley, Binghamton,
and Cornell, as well as participants at the Bravo/JEA/SNSF Workshop on “Using Data to Make Decisions” (Brown
University), the 2023 Cornell-Penn State Econometrics and IO Conference, 2023 Greater NY Metropolitan Area
Econometrics Colloquium and CEME (Georgetown), ASSA 2025 Annual Meeting (San Francisco) for feedback.
Krishiv Shah, Maximilian Yap, Finn Ye, Sara Yoo, Naiqi Zhang, and especially Brenda Quesada Prallon provided
excellent research assistance. We gratefully acknowledge financial support from the NSF under grant SES-2315600.
†Email: jlo67@cornell.edu
‡Email: cq62@cornell.edu
§Email: stoye@cornell.edu
1

1 Introduction
A policy maker must decide between implementing a new policy or preserving the status quo. Her
data provide information about the potential benefits of these two options. Unfortunately, these
data only partially identify payoff-relevant parameters and may therefore not reveal, even in large
samples, the correct course of action. Such treatment choice problems with partial identification
have recently received growing interest; for example, see D’Adamo (2021), Ishihara and Kitagawa
(2021), Yata (2023), Christensen, Moon, and Schorfheide (2022), Kido (2022) or Manski (2024).
Several interesting problems that arise in empirical research can be recast using this framework. A
non-exhaustive list includes extrapolation of experimental estimates for policy adoption (Ishihara
and Kitagawa, 2021; Menzel, 2023), policy-making with quasi-experimental data in the presence
of omitted variable bias (Diegert, Masten, and Poirier, 2022), and extrapolation of Local Average
Treatment Effects (Mogstad, Santos, and Torgovitsky, 2018; Mogstad and Torgovitsky, 2018).
In this paper, we analyze such problems in terms of Wald’s (1950) Statistical Decision
Theory. We do so in a finite-sample framework characterized by a Gaussian likelihood and partial
identification.
Main Results: Three optimality criteria are routinely used to endorse or discard decision
rules: admissibility, maximin welfare, and minimax regret.
Admissibility. A decision rule is (welfare-)admissible if one cannot improve its expected welfare
uniformly over the parameter space. This is usually considered a weak requirement for a decision
rule to be considered “good”. Our first result shows that, whenever problems in our setting exhibit
partial identification, every decision rule, no matter how exotic, is admissible (Theorem 1). As we
discuss later, this result stands in stark contrast with applications of the admissibility criterion to
point-identified treatment choice problems, in which admissibility meaningfully refines the class of
decision rules (by, for example, discarding rules that randomize the policy recommendation). We
also show that our result is not tied to the choice of Gaussian likelihood, but instead to the bounded
completeness of the statistical model for the available data (Theorem 5).
Maximin Welfare. A decision rule is maximin(-welfare) optimal if it attains the highest worst-
case expected welfare. Echoing critiques from Savage (1951) to Manski (2004), our second result
shows that maximin decision rules will preserve the status quo regardless of the data (Theorem 2).
Minimax Regret. Adecisionruleisminimax-regret(MMR)optimalifitattainsthelowestworst-
case expected regret, where an action’s regret is its welfare loss relative to the action that would
be optimal if payoff-relevant parameters were known. In some point-identified treatment choice
2

problems, theMMRruleisbothessentiallyuniqueand nonrandomized(Canner,1970;Stoye,2009a;
Tetenov, 2012). We show this may not be true under partial identification. To make this point,
we specialize our framework to the class of treatment choice problems recently studied by Yata
(2023). Our third result shows that for cases where the identified set for payoff relevant parameters
is large enough, there are infinitely many MMR optimal decision rules, all of which randomize the
policy recommendation for some or all data realizations (Theorem 3). This presents an important
challenge for the application of MMR, at least if one hopes for the resulting recommendation to be
unique. Moreover, as we explain later by means of an example, different MMR optimal rules can
lead to meaningfully different policy choices for the same data.
Least Randomizing MMR rule: Finally, we refine the set of MMR optimal rules by identifying
the least randomizing (in a sense we make precise) MMR optimal rule. Our main motivation is
the following trade-off. Recall that, for a wide range of parameter values, any MMR optimal rule
must randomize for some data realizations. At the same time, despite wide adoption of randomized
treatment allocations in economics and the social sciences for the purpose of experimentation, it
might be difficult in many policy applications to randomize one’s policy. Thus, we look for a
rule that recommends such randomization as infrequently as possible. We explicitly characterize
(in Theorem 4) an essentially unique least randomizing rule for the problems considered by Yata
(2023).
We analyze the regret of the least randomizing MMR rule after profiling out some parameters of
the risk function. We specifically analyze profiled regret, by considering a parameter of interest and
reporting worst-case expected regret at each of these parameter values (in a sense we make precise).
We show, in the context of our running example, that our least-randomizing rule can profiled-
regret dominate the MMR rule suggested by Stoye (2012a) and recently extended by Yata (2023)
for a general class of treatment choice problems with partial identification (Proposition 2). More
generally, we show that the use of profiled regret renders the rule that uniformly randomizes the
policy recommendation inadmissible (Proposition 3), where the profiled regret function we consider
reports the worst-case regret for a fixed value of the problem’s point-identified parameters.
We also discuss the extent to which our least-randomizing rule can be obtained by explicitly
penalizing randomized policy recommendations in the policy maker’s welfare function. We show
that, undersomeconditions, theleast-randomizingruleisminimaxregretoptimal(amongasuitably
defined class of decision rules) for a penalty function that penalizes all randomized assignments
equally (Proposition 4).
Applications: We illustrate the practical implications of our results for three problems that
3

recently arose in applied work.
First, we analyze in detail a running example based on Ishihara and Kitagawa’s (2021) “evidence
aggregation” framework. Here, a policy maker is interested in implementing a new policy in country
i = 0. She has access to estimates of the effect of the same policy for other countries i = 1,...,n and
attempts to extrapolate results using baseline covariates. We give explicit MMR treatment rules
for this example. An interesting finding is that, when the identified set is large enough, the least
randomizing rule can be related to the estimated bounds on the treatment effect of interest and
randomizes only (though not always) if these bounds contain both positive and negative values.
This illustrates how an estimator of the identified set can be used for optimal decision making.
Second, we study extrapolation of Local Average Treatment Effects (Mogstad et al., 2018;
MogstadandTorgovitsky,2018)withbinaryinstrumentandnocovariates. Here, thepayoff-relevant
parameter is a “policy-relevant treatment effect” (Heckman and Vytlacil, 2005) that corresponds to
expanding the complier subpopulation. We show that Theorem 1 applies in this example, so that
all decision rules are admissible. In particular, a decision rule that implements the policy for large
values of the usual instrumental-variables estimator is not dominated.
Third, we consider a policy maker who uses quasi-experimental data to decide on a new policy.
She is willing to assume a constant treatment effect model and unconfoundedness given a set of
covariates (X,W); however, only X is observable and W is not. In this setting, Diegert et al.
(2022) argue that researchers may be interested in how much selection on unobservables is required
to overturn findings that are based on a feasible linear regression. The least randomizing MMR rule
can inform a complementary, decision-theoretic breakdown point analysis: For a given estimated
effect of the policy, what is the largest effect of unobserved confounding under which it is still
optimal to adopt the seemingly better policy without any hedging? We show that this breakdown
point tolerates more confounding than the one of Diegert et al. (2022).
Related literature. The econometric literature on treatment choice has grown rapidly since
Manski (2004) and Dehejia (2005). When welfare is partially identified, Manski (2000, 2005, 2007a)
and Stoye (2007) provide optimal treatment rules assuming the true distribution of the data is
known. Stoye (2012a,b), Yata (2023), and Ishihara and Kitagawa (2021) focus on finite sample
MMR optimal rules, and Aradillas Fernández, Montiel Olea, Qiu, Stoye, and Tinda (2024) on
multiple prior MMR rules, in such settings. For different settings with point-identified welfare,
finite- and large-sample results on optimal treatment choice rules were derived by Canner (1970),
Chen and Guggenberger (2024), Hirano and Porter (2009, 2020), Kitagawa, Lee, and Qiu (2022),
Schlag (2006), Stoye (2009a), and Tetenov (2012). Christensen et al. (2022) extend Hirano and
4

Porter’s (2009) limit experiment framework to a class of partially identified settings; see on this
also Kido (2023). Treatment choice is furthermore related to a large literature on optimal policy
learning that contains many results for point identified (Bhattacharya and Dupas, 2012; Kitagawa
and Tetenov, 2018, 2021; Mbakop and Tabord-Meehan, 2021; Kitagawa and Wang, 2020; Athey
and Wager, 2021; Kitagawa et al., 2021; Ida et al., 2022) as well as partially identified (Kallus and
Zhou, 2018; Ben-Michael et al., 2025, 2024; D’Adamo, 2021; Christensen et al., 2022; Adjaho and
Christensen, 2022; Kido, 2022; Lei et al., 2023) treatment choice that may condition on covariates.
Bayesian aspects of treatment choice are discussed in Chamberlain (2011).
The remainder of this paper is organized as follows: Section 2 introduces the formal framework
and the running example. Section 3 is devoted to the aforementioned main results on admissibility,
maximin wellfare, minimax regret and the least randomizing MMR rule. The applications are
presented in Section 4. Section 5 concludes. Appendix A contains proofs of our main results and
Appendix B discusses the notion of profiled regret. Additional proofs and results can be found in
Online Appendix C.
2 Notation and Framework
Statistical decision theory calls for three ingredients: the menu of actions available, their
consequences as a function of an unknown state of the world, and a statistical model of how the
data distribution depends on that state. We now present these elements and lay out an example
that will be used to illustrate objects, terms, and results throughout.
The policy maker can choose an action a ∈ [0,1], which we interpret as the proportion of a
population that will be randomly assigned to the new policy. Thus, a = 1 means that everyone
is exposed to the new policy and a = 0 means that the status quo is preserved. Under this
interpretation, a = .5 means that 50% of the population will be exposed at random to the new
policy; however, the formal development equally applies to either individual or population-level
randomization. Our interpretation abstracts from integer issues arising with small populations.
The payoff for the policy maker when taking action a ∈ [0,1] is captured by a welfare function
W(a,θ) := aW(1,θ)+(1−a)W(0,θ), (2.1)
where θ ∈ Θ is an unknown state of the world or parameter (possibly of infinite dimension) and
W(1,·) : Θ → R and W(0,·) : Θ → R are known functions. Thus, welfare is linear in the action, a
5

common assumption in the literature.1 The form of (2.1) also implies that if θ were known to the
| policy maker, | her optimal | choice | of action | would | simply | be                |     |       |
| ------------- | ----------- | ------ | --------- | ----- | ------ | ----------------- | --- | ----- |
|               |             | 1{U(θ) | ≥ 0},     | where | U(θ)   | := W(1,θ)−W(0,θ). |     | (2.2) |
Following Hirano and Porter (2009), we refer to U(θ) as the welfare contrast at θ. Thus, the policy
maker’s optimal action in (2.2) is to expose the whole population to the new policy if the welfare
| contrast | is nonnegative | and      | to preserve   | the status | quo        | otherwise.     |     |       |
| -------- | -------------- | -------- | ------------- | ---------- | ---------- | -------------- | --- | ----- |
| The      | policy maker   | observes | a realization | of         | Y ∈        | Rn distributed | as  |       |
|          |                |          |               | Y ∼        | N(m(θ),Σ). |                |     | (2.3) |
Rn
Here, the function m(·) : Θ → and the positive definite covariance matrix Σ are known.
However, m(·) need not be injective: m(θ) = m(θ′) does not imply θ = θ′. As a result, even
perfectly identifying m(θ) (from infinite data) may not identify the optimal action.
Ineconomicsapplications, thenormalityassumptionin(2.3)isunlikelytoholdexactly; however,
thedatacanoftenbesummarizedbystatisticsthatareasymptoticallynormalandwhoseasymptotic
variances can be estimated. Treating the limiting model as a finite-sample statistical model then
eases exposition and allows us to focus on the core features of the policy problem. Working directly
with such a limiting model is common in applications of statistical decision theory to econometrics;
seeMüller(2011)andthereferencesthereinfortheoreticalsupportandapplicationsinthecontextof
testing problems and Ishihara and Kitagawa (2021), Stoye (2012a), or Tetenov (2012) for precedents
| in closely | related work. |     |     |     |     |     |     |     |
| ---------- | ------------- | --- | --- | --- | --- | --- | --- | --- |
We finally define a decision rule, d : Rn → [0,1], as (measurable) mapping from the data Y to
the unit interval. We let D denote the set of all decision rules. We call d ∈ D non-randomized if
n n
Rn
d(y) ∈ {0,1} for (Lebesgue) almost every y ∈ and randomized otherwise.
Running Example: Our running example is a special case of Ishihara and Kitagawa’s
(2021; see also Manski (2020)) “evidence aggregation” framework. A policy maker is interested in
implementinganewpolicyincountryi = 0andobservesestimatesofthepolicy’seffectforcountries
i = 1,...,n. Let Y = (Y ,...,Y )⊤ ∈ Rn denote such experimental estimates and let (x ,...,x ) be
|     |     | 1   | n   |     |     |     | 0   | n   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
nonrandom, d-dimensional baseline covariates. The policy maker is willing to extrapolate from her
1In particular, this applies if W(·,θ) is an expectation and, for the case where randomization is interpreted
as fractional assignment, there are no spillover effects or externalities. These assumptions are the default in the
literature. An exception is Manski and Tetenov (2007), who consider the welfare of an action to be a concave
| transformation | of W(·,θ). |     |     |     |     |     |     |     |
| -------------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
6

data by assuming that W(1,θ) = θ(x ), W(0,θ) = 0, U(θ) = θ(x ) and that
|     |     |       | 0   |     |       | 0   |
| --- | --- | ----- | --- | --- | ----- | --- |
|     |     |     |     |     |     |     |
|     |     | Y     |     |     | θ(x ) |     |
|     |     | 1     |     |     | 1     |     |
|     |     |  .  |     |     |  .  |     |
Y =  . .  ∼ N(m(θ),Σ), m(θ) =  . . , Σ = diag(σ2,...,σ2),
1 n
|     |     |   |     |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- |
|     |     | Y   |     |     | θ(x ) |     |
|     |     | n   |     |     | n     |     |
where θ : Rd → R is an unknown Lipschitz function with known constant C. For simplicity, in
the example we write µ for θ(x ) henceforth, thus Y ∼ N(µ ,σ2). We also assume w.l.o.g. that
|     |     | i   | i   |     | i   | i i |
| --- | --- | --- | --- | --- | --- | --- |
countries are arranged in nondecreasing order of ∥x −x ∥. While our analysis extends to x = x ,
i 0 1 0
we focus on the case of x ̸= x , so that the sign of µ is not necessarily identified. We assume that
|     |     | 1   | 0   |     | 0   |     |
| --- | --- | --- | --- | --- | --- | --- |
(x ,...,x ) are distinct. Even if this were not the case in raw data, one would presumably want
| 1   | n   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
to induce it (by adding fixed effects, whose size can be bounded) because the Lipschitz constraint
would otherwise imply that countries with same x exhibit no heterogeneity whatsoever. Finally, we
assume ∥x −x ∥ < ∥x −x ∥, i.e., the nearest neighbor of country 0 is unique.2 □
|        | 1 0     | 2   | 0   |     |     |     |
| ------ | ------- | --- | --- | --- | --- | --- |
| 3 Main | Results |     |     |     |     |     |
In statistical decision theory, three criteria are commonly used to recommend decision rules:
admissibility, maximin welfare, and minimax regret.3 In this section, we show that the application
| of these       | criteria to | our setting   | presents | nontrivial | challenges. |     |
| -------------- | ----------- | ------------- | -------- | ---------- | ----------- | --- |
| 3.1 Everything |             | is Admissible |          |            |             |     |
Let E [·] denote expectation with respect to Y ∼ N(m(θ),Σ). Recall the following definition:
m(θ)
d′
Definition 1. A rule d ∈ D is (welfare-)admissible if there does not exist ∈ D such that
n n
|             |            | E        | [W(d′(Y),θ)] | ≥ E  | [W(d(Y),θ)], | ∀θ ∈ Θ, |
| ----------- | ---------- | -------- | ------------ | ---- | ------------ | ------- |
|             |            | m(θ)     |              | m(θ) |              |         |
| with strict | inequality | for some | θ ∈ Θ.       |      |              |         |
Thus, a rule is admissible if it is not dominated (in the usual sense of weak dominance
everywhereandstrictdominancesomewhere). Thisisgenerallyconsideredaminimalbutcompelling
2If two or more countries are nearest neighbors, their signals can be merged into one more precise signal.
3See Stoye (2012b) and references therein for theoretical trade-offs between these criteria.
7

requirement for a decision rule to be “good” and goes back at least to Wald (1950). Admissibility
can be used to recommend classes of rules whose payoff cannot be uniformly improved and/or whose
members improve uniformly on non-members, as in complete class theorems (Karlin and Rubin,
1956; Manski and Tetenov, 2007); conversely, one may use it to caution against particular (classes
of) decision rules, as was recently done by Andrews and Mikusheva (2022).
Our first result shows that, under mild assumptions, admissibility cannot serve either purpose
in our problem. This is because any decision rule is admissible. To formalize this, let
|     |     |     |     | M   | := {µ | ∈ Rn | : m(θ) | =   | µ,θ ∈ Θ} |     | (3.1) |
| --- | --- | --- | --- | --- | ----- | ---- | ------ | --- | -------- | --- | ----- |
collect all means that can be generated as θ ranges over Θ. We refer to elements µ ∈ M as
reduced-form parameters because they are identified in the statistical model (2.3).4 Define the
| identified | set for the   | welfare |      | contrast | as           | function | of  | µ as   |             |     |       |
| ---------- | ------------- | ------- | ---- | -------- | ------------ | -------- | --- | ------ | ----------- | --- | ----- |
|            |               |         | I(µ) | :=       | {u ∈         | R : U(θ) | =   | u,m(θ) | = µ,θ ∈ Θ}  |     | (3.2) |
| and the    | corresponding | upper   |      | and      | lower bounds |          | as  |        |             |     |       |
|            |               |         |      | I(µ)     | := supI(µ),  |          |     | I(µ)   | := infI(µ). |     | (3.3) |
When we refer to models as “partially identified,” we henceforth mean that partial identification
nowhere).5
| obtains | on an open | set | in parameter |     | space | (i.e., | not | almost |     |     |     |
| ------- | ---------- | --- | ------------ | --- | ----- | ------ | --- | ------ | --- | --- | --- |
Definition 2 (Nontrivial partial identification). The treatment choice problem with payoff function
(2.1) and statistical model (2.3) exhibits nontrivial partial identification if there exists an open set
| S ⊆ M   | ⊆ Rn such          | that |     |     |        |            |       |         |                          |      |     |
| ------- | ------------------ | ---- | --- | --- | ------ | ---------- | ----- | ------- | ------------------------ | ---- | --- |
|         |                    |      |     |     | I(µ) < | 0 <        | I(µ), | for all | µ ∈ S.                   |      |     |
| Running | Example—Continued: |      |     |     |        |            |       |         |                          |      |     |
|         |                    |      |     |     | The    | identified |       | set     | for the welfare contrast | µ is |     |
0
|     |     | I(µ) | =   | {u ∈ | R : |µ | −u| | ≤ C∥x | −x  | ∥, i = 1,...,n}. |     |     |
| --- | --- | ---- | --- | ---- | ------ | --- | ----- | --- | ---------------- | --- | --- |
|     |     |      |     |      |        | i   |       | i   | 0                |     |     |
4The notation is consistent with our running example, in which the observable moments are (µ ,...,µ ).
|     |     |     |     |     |     |     |     |     |     | 1   | n   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
5For simplicity of exposition, Definition 2 is stated in a way that forces M to have a non-empty interior. This
would,forexample,excludeequalityconstraints. ForthepurposeofTheorem3below,wecanweakentheassumption
| to allow | such cases as | long | as S is | rich within | M.  |     |     |     |     |     |     |
| -------- | ------------- | ---- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
8

| Its extrema |     | can be | written   | as intersection |     | bounds: |            |         |        |
| ----------- | --- | ------ | --------- | --------------- | --- | ------- | ---------- | ------- | ------ |
|             |     | I(µ)   | = max     | {µ −C∥x         |     | −x ∥},  | I(µ) = min | {µ +C∥x | −x ∥}. |
|             |     |        |           | i               |     | i 0     |            | i       | i 0    |
|             |     |        | i=1,...,n |                 |     |         | i=1,...,n  |         |        |
For µ sufficiently close to the zero vector, we therefore have nontrivial partial identification. □
| We  | are now | ready | to  | state the | first | main result. |     |     |     |
| --- | ------- | ----- | --- | --------- | ----- | ------------ | --- | --- | --- |
Theorem 1. If a treatment choice problem with payoff function (2.1) and statistical model (2.3)
exhibits nontrivial partial identification in the sense of Definition 2, then every decision rule d ∈ D
n
is (welfare-)admissible.
| Proof. | See Appendix |     | A.1. |     |     |     |     |     |     |
| ------ | ------------ | --- | ---- | --- | --- | --- | --- | --- | --- |
For a proof sketch, suppose by contradiction that some rule d is inadmissible. Then some other
rule d′ dominates it. This d′ must perform weakly better at every θ ∈ m−1(S), where S is the
set that appears in Definition 2. Because of nontrivial partial identification, all θ ∈ m−1(S) are
compatible with positive and negative welfare contrast U(θ). This implies that
|     |     |     |     | E [d(Y)] | =   | E [d′(Y)] | for each | θ ∈ m−1(S). |     |
| --- | --- | --- | --- | -------- | --- | --------- | -------- | ----------- | --- |
|     |     |     |     | m(θ)     |     | m(θ)      |          |             |     |
By i) completeness of the Gaussian statistical model in (2.3) and ii) mutual absolute continuity of
the Gaussian and Lebesgue measures in Rn, we then have d(·) = d′(·) (Lebesgue) almost everywhere
Rn,
| in  | a contradiction.6 |     |     |     |     |     |     |     |     |
| --- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- |
While the statement of Theorem 1 makes reference to the Gaussian model in (2.3), the above
proof sketch only uses this model’s bounded completeness (and the mutual absolute continuity of
Rn).
the Gaussian and Lebesgue measures in Indeed, Theorem 5 in Appendix A.5, establishes a
stronger version of Theorem 1 that applies to boundedly complete statistical models (in a sense
we make precise).7 It is known that many exponential family distributions (Lehmann and Casella,
1998, Theorem 4.3.1, p.116) as well as some location families (Mattner, 1993, Theorem 2.1) are
boundedly complete. However, our proof does not apply to distributions that are not boundedly
complete even if they are close to Normal; for example, if Y = Z +ϵ, where Z ∼ N(m(θ),Σ) and
ϵ is independent of Z and contains i.i.d components with characteristic functions containing zeros
such as the uniform distributions in [−η,η] for any η > 0 (c.f. Mattner 1993, Theorem 2.1 and
| 6A  |     |     |     |     |     | E   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
family P of distributions P is complete if P [f(X)]=0 for all P ∈P implies f(x)=0 P-almost everywhere,
| for every | P ∈P. | See, | for example, | Lehmann | and | Romano | (2005, p.115). |     |     |
| --------- | ----- | ---- | ------------ | ------- | --- | ------ | -------------- | --- | --- |
7We would like to thank Tim Christensen and the Editor for pointing this out.
9

references therein). While we do not know whether bounded completeness is strictly necessary for
this result, it cannot just be dropped. To see this, consider the preceding counterexample with a
uniform error term, in which we further impose n = 1, Σ = 0 and η = 1. Furthermore, suppose
I(µ) = µ+1 and I(µ) = µ−1. Then the coin-flip rule d (Y) = 1/2 would be dominated by
coin-flip
the rule that chooses 0 if Y < −2, chooses 1 if Y > 2, and 1/2 otherwise.
Remark 1. Theorem 1 shows that the notion of admissibility does not have any refinement power on
the class of decision rules considered by the policy maker. We think this result is quite surprising,
given that in treatment choice problems with point identification, admissibility does meaningfully
refine the class of decision rules. For example, let n = 1, Θ = R, m(θ) = W(1,θ) = θ, and
W(0,θ) = 0. In this case, the policy maker observes a noisy signal, Y ∼ N(θ,σ2), of the payoff-
relevant, point-identified parameter θ ∈ R. By Karlin and Rubin’s (1956, Theorem 2) classic
result, any decision rule that is not a threshold rule (i.e., is not of form 1{Y > c} for some fixed
c ∈ R∪{−∞,∞})isdominated. Infact, theclassofallthresholdrulesiscomplete (inthesensethat
any non-threshold rule is dominated by a threshold rule). Therefore, any decision rule that is not
a threshold rule can be dismissed by appealing to the notion of admissibility alone. We think it is
quite surprising that introducing partial identification renders all decision rules admissible. Indeed,
Theorem 1 implies that, no rule, regardless how eccentric it may appear, is (welfare-)dominated.
This makes it much more challenging to recommend a rule or a class of rules, at least without
commitment to a more specific decision-theoretic optimality criterion (such as maximin welfare or
minimax regret).
Theorem 1 also admits a more optimistic interpretation. The positive interpretation is that
the procedures suggested in the related literature will all perform well relative to one another in
some parts of parameter space. This is an important observation because some of these suggestions
contain novel or nonstandard components. For example, Ishihara and Kitagawa (2021) place ex-
ante restrictions on the class of decision rules, while Christensen et al. (2022) transform the original
loss function by profiling out partially identified parameters. By Theorem 1, all these approaches
are at least admissible. This was arguably obvious in the former case (since for any linear threshold
rule, it is easy to find a prior that it uniquely best responds to) but certainly not the latter one.
3.2 Maximin Welfare is Ultra-Pessimistic
We next analyze the maximin welfare criterion. Our main result echoes earlier findings by Savage
(1951) and Manski (2004): Maximin typically leads to “no-data rules” that preserve the status quo.
10

| Definition | 3. A | rule d  | ∈ D is  | maximin | optimal if |                |     |     |     |
| ---------- | ---- | ------- | ------- | ------- | ---------- | -------------- | --- | --- | --- |
|            |      | maximin | n       |         |            |                |     |     |     |
|            |      | inf E   | [W(d    | (Y),θ)] | = sup inf  | E [W(d(Y),θ)]. |     |     |     |
|            |      | m(θ)    | maximin |         |            | m(θ)           |     |     |     |
|            |      | θ∈Θ     |         |         | d∈Dn θ∈Θ   |                |     |     |     |
Theorem 2. Suppose that there exists θ ∈ Θ such that U(θ) ≤ 0. If
|     |     |     | inf W(0,θ) | =   | inf W(0,θ), |     |     |     | (3.4) |
| --- | --- | --- | ---------- | --- | ----------- | --- | --- | --- | ----- |
θ∈Θ
θ∈Θ:U(θ)≤0
then the no-data rule d (y) := 0 is maximin optimal. The maximin value is
no-data
inf W(0,θ).
θ∈Θ
| Proof. | See Appendix | A.2. |     |     |     |     |     |     |     |
| ------ | ------------ | ---- | --- | --- | --- | --- | --- | --- | --- |
This result can be seen as follows. When U(θ) ≤ 0, it is optimal to preserve the status quo;
E
substituting in for this response, we find that inf [W(d(Y),θ)] ≤ inf W(0,θ) for
|     |     |     |     |     | θ∈Θ m(θ) |     | θ∈Θ,U(θ)≤0 |     |     |
| --- | --- | --- | --- | --- | -------- | --- | ---------- | --- | --- |
any rule d ∈ D . Under condition (3.4), this upper bound is attained by d .
|         | n                  |     |     |         |           |                | no-data  |                |     |
| ------- | ------------------ | --- | --- | ------- | --------- | -------------- | -------- | -------------- | --- |
| Running | Example—Continued: |     |     |         |           |                |          |                |     |
|         |                    |     |     | Theorem | 2 applies | to the running | example. | In particular, |     |
the example’s maximin welfare equals 0 and is achieved by never assigning the new policy. □
A similar result was shown by Manski (2004) for testing an innovation with point-identified
welfare contrast (a result that we generalize8), and the concern can be traced back at least to Savage
(1951). There is a discussion of whether such “ultrapessimism” occurs, in a technical sense, more
generically with maximin utility versus minimax regret (Parmigiani, 1992; Sadler, 2015). However,
a string of more optimistic results regarding MMR (Canner, 1970; Stoye, 2009a, 2012b; Tetenov,
2012; Yata, 2023) suggests that, with state spaces that describe real-world decision problems, the
| concern | is more | salient for | maximin.9 |      |           |     |     |     |     |
| ------- | ------- | ----------- | --------- | ---- | --------- | --- | --- | --- | --- |
| 3.3     | Minimax | Regret      | Admits    | Many | Solutions |     |     |     |     |
In view of Theorem 1 and Theorem 2, it seems natural to consider the minimax regret (MMR)
optimality criterion. It is known that some point-identified treatment choice problems admit
8In Manski’s (2004) example, W(0,θ) does not depend on θ, so that condition (3.4) is trivially satisfied.
9Given that we next elaborate on multiplicity of MMR rules, it is of interest to also discuss the potential
multiplicity of maximin rules: if W(0,θ) is treated as known (e.g., equal to 0), the maximin rule may be unique.
However, in settings where both W(1,θ) and W(0,θ) are unknown and can be arbitrarily “bad”, the typical result is
| that all | decision rules | are maximin. |     |     |     |     |     |     |     |
| -------- | -------------- | ------------ | --- | --- | --- | --- | --- | --- | --- |
11

nonrandomized, essentially unique MMR optimal rules. In contrast, our results below will show
that uniqueness of MMR optimal rules should not be expected to hold generally with partial
identification. To make this point, we consider a class of problems where finite-sample minimax
optimal results are available. Within this class, we show that, if the identified set for the welfare
contrast is sufficiently large relative to sampling error, then i) we can find infinitely many MMR
optimal decision rules, all of which depend on data through an optimal linear index and ii) under
weak additional conditions, any MMR rule that depends on the data through the optimal linear
| index must | be randomized. |     |     |     |     |     |
| ---------- | -------------- | --- | --- | --- | --- | --- |
Our numerical and analytic findings below (see Figure 2 and Proposition 2) demonstrate that,
beyond having the same worst-case regret, two MMR optimal rules might be qualitatively and
quantitatively very different. This presents a practical challenge for a policy maker as, given the
same data realizations, two MMR optimal rules may recommend different policy actions.
The expected regret of a decision rule d ∈ D in state θ is its expected welfare loss compared to
n
| the oracle | rule: |        |         |               |          |       |
| ---------- | ----- | ------ | ------- | ------------- | -------- | ----- |
|            |       |        |         | (cid:8)       | (cid:9)  |       |
|            |       | R(d,θ) | := U(θ) | 1{U(θ) ≥ 0}−E | [d(Y)] . | (3.5) |
m(θ)
Definition 4. A rule d∗ ∈ D is minimax regret (MMR) optimal if
n
|     |     |     | supR(d∗,θ) | = inf supR(d,θ). |     | (3.6) |
| --- | --- | --- | ---------- | ---------------- | --- | ----- |
|     |     |     | θ∈Θ        | d∈Dn θ∈Θ         |     |       |
Solving minimax regret problems is often hard, both analytically and algorithmically. Algorithms
exist for certain cases (Yu and Kouvelis, 1995; Chamberlain, 2000; Aradillas Fernández et al., 2024;
Guggenberger and Huang, 2025), but it is known that obtaining the minimax solution of a decision
problem—and sometimes even deciding whether a minimax solution exists—is NP hard in general;
see Daskalakis et al. (2021). In important, recent work, Yata (2023) characterizes MMR optimal
rules for a large class of binary action problems. He imposes the following restrictions on the
| parameter | space and | welfare function. |     |     |     |     |
| --------- | --------- | ----------------- | --- | --- | --- | --- |
Assumption 1. (i) Θ is convex, centrosymmetric (i.e., θ ∈ Θ implies −θ ∈ Θ) and nonempty.
| (ii) m(·) | and U(·)           | are linear. |             |                      |                   |           |
| --------- | ------------------ | ----------- | ----------- | -------------------- | ----------------- | --------- |
| Running   | Example—Continued: |             |             |                      |                   |           |
|           |                    |             | Our example | satisfies Assumption | 1. In particular, | the space |
|           |                    | Rd          | R           |                      |                   |           |
of C-Lipschitz functions, θ : → is convex as well as centrosymmetric, and the functions U(·)
and m(·) are linear in θ as they simply report the values of θ at points (x ,...,x ). □
0 n
12

Under Assumption 1, Yata (2023) shows existence of an MMR rule that depends on the data only
through (w∗)⊤Y, where the unit vector w∗ can be approximated by solving a sequence of tractable
optimization problems. When the identified set for the welfare contrast at µ = 0 := 0 is large
n×1
| enough, |     | Yata’s | (2023) | MMR | rule | can be | expressed | as  |     |     |
| ------- | --- | ------ | ------ | --- | ---- | ------ | --------- | --- | --- | --- |
(cid:0)
|     |     |     |     |     | d∗ (Y) | :=  | d∗ ((w∗)⊤Y) | :=  | Φ (w∗)⊤Y/σ˜) | (3.7) |
| --- | --- | --- | --- | --- | ------ | --- | ----------- | --- | ------------ | ----- |
|     |     |     |     |     | RT     |     | RT          |     |              |       |
for some uniquely characterized σ˜ > 0.10 Moreover, it then has two important algebraic properties:
|     |     |     |     |     | E   | [d∗ | (Y)] = | 1/2 when | m(θ) = 0 | (3.8) |
| --- | --- | --- | --- | --- | --- | --- | ------ | -------- | -------- | ----- |
m(θ)
RT
and
|     |     |     |     |     | supR(d∗ |     | ,θ) = | sup        | R(d∗ ,θ). | (3.9) |
| --- | --- | --- | --- | --- | ------- | --- | ----- | ---------- | --------- | ----- |
|     |     |     |     |     |         | RT  |       |            | RT        |       |
|     |     |     |     |     | θ∈Θ     |     |       | θ∈Θ,m(θ)=0 |           |       |
In words, these features are as follows: First, if the mean function m(·) equals zero, expected
exposure to the new policy is 1/2. Second, worst-case regret occurs precisely at this point.11 The
latter is due to careful calibration of the MMR decision rule, and one might conjecture that it
renders this rule unique. However, the following result establishes the contrary.
Theorem 3. Consider a treatment choice problem with payoff function (2.1) and statistical model
(2.3) that exhibits nontrivial partial identification in the sense of Definition 2. Suppose that
Assumption 1 holds and that there is a MMR optimal rule d∗ that depends on the data only through
(w∗)⊤Y and that satisfies (3.8) and (3.9). If there exists µ ∈ M such that I(µ) > I(0) and I(0) is
| large | enough,   | then |            |      |     |         |     |        |     |     |
| ----- | --------- | ---- | ---------- | ---- | --- | ------- | --- | ------ | --- | --- |
|       | (i) There | are  | infinitely | many | MMR | optimal |     | rules. |     |     |
(ii) Any MMR rule that depends on the data only through (w∗)⊤Y (and is weakly increasing in
|     | this | argument) | must | randomize |     | for | some | data realizations. |     |     |
| --- | ---- | --------- | ---- | --------- | --- | --- | ---- | ------------------ | --- | --- |
(iii) If I(µ) is differentiable at µ = 0, then no linear threshold rule, i.e., no rule of form 1{w⊤Y ≥
|     |     |          |     | Rn  |     | R∪{−∞,∞}, |     |        |          |     |
| --- | --- | -------- | --- | --- | --- | --------- | --- | ------ | -------- | --- |
|     | c}  | for some | w ∈ | and | c ∈ |           |     | is MMR | optimal. |     |
10For readability, we slightly abuse notation and, when a decision rule d depends on data Y only through a simple
| feature | like | w⊤Y | or Y , we | write | d(Y) as | d(w⊤Y) | or d(Y | ).  |     |     |
| ------- | ---- | --- | --------- | ----- | ------- | ------ | ------ | --- | --- | --- |
|         |      |     | 1         |       |         |        |        | 1   |     |     |
11Yata
(2023) also provide sufficient conditions under which these conditions hold true. Our proof is constructive,
and our results below apply to a large class of models with these properties and shall not be considered as a specific
example.
13

| Proof. See | Appendix | A.3. |     |     |     |     |     |     |     |
| ---------- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- |
To be clear, this finding applies if the problem is sufficiently far from point identification, with
an exact condition given in the proof.12 Close to point identification and under mild additional
assumptions, Yata (2023) shows MMR optimality of a linear threshold rule.
Part (i) of Theorem 3 is established constructively: We show that, whenever d∗ is MMR
RT
| optimal, | then so is | the piecewise | linear | rule |     |     |     |     |     |
| -------- | ---------- | ------------- | ------ | ---- | --- | --- | --- | --- | --- |

|     |     |     |     |       |     | (w∗)⊤Y | −ρ∗, |     |     |
| --- | --- | --- | --- | ----- | --- | ------ | ---- | --- | --- |
|     |     |     |     | 0,  |     |        | <    |     |     |


|     |     | d∗     | ((w∗)⊤Y) |     | (w∗)⊤Y+ρ∗ |       |          |       |        |
| --- | --- | ------ | -------- | --- | --------- | ----- | -------- | ----- | ------ |
|     |     |        |          | :=  |           | , −ρ∗ | ≤ (w∗)⊤Y | ≤ ρ∗, | (3.10) |
|     |     | linear |          |     | 2ρ∗       |       |          |       |        |


|     |     |     |     |  1, |     | (w∗)⊤Y | > ρ∗, |     |     |
| --- | --- | --- | --- | ----- | --- | ------ | ----- | --- | --- |
where ρ∗ > 0 is characterized in Appendix A.3, Equation (A.10). This implies existence of infinitely
many MMR rules because the set of such rules is closed under convex combination.
Next, if the identified set is large enough for given Σ (or as Σ vanishes for given identified set),
all of the above rules randomize for some data realizations. A natural question to ask is whether
this feature is shared by all MMR rules. Parts (ii) and (iii) give qualified affirmative answers: If we
(w∗)⊤Y
focus on decision rules that increase in and if I(0) is large enough, then randomization is
necessary for MMR optimality; if bounds are furthermore differentiable in reduced-form parameters
data.13
at 0, randomization is necessary for any MMR rule that depends on a linear index of the
| In particular, | the | threshold | rule |            |          |     |      |     |        |
| -------------- | --- | --------- | ---- | ---------- | -------- | --- | ---- | --- | ------ |
|                |     |           |      | d∗((w∗)⊤Y) | 1{(w∗)⊤Y |     |      |     |        |
|                |     |           |      |            | =        |     | ≥ 0} |     | (3.11) |
0
| is not MMR | optimal. |     |     |     |     |     |     |     |     |
| ---------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Running Example—Continued: Theorem 3 applies to our running example. We next improve
on this observation by providing explicit MMR optimal rules for the example. Broadly speaking,
these are characterized by a weighting of studentized signals that resembles a triangular kernel for
12This condition will always be met if Σ is sufficiently small, holding other parameter values fixed. Heuristically,
this means that our multiplicity result is always relevant as sample size becomes large. However, to what extent our
result is a useful characterization in a limit experiment is beyond the scope of the current paper and an interesting
| question | that we leave | for future | research. |     |     |     |     |     |     |
| -------- | ------------- | ---------- | --------- | --- | --- | --- | --- | --- | --- |
13The class of nonrandomized but otherwise unrestricted rules is not interestingly different from the class of all
rules due to the possibility of purifying randomized rules. See Remark 5 for discussion and references. Similarly, the
differentiability condition is needed to preclude that some component of Y can effectively be used as randomization
device.
14

□
small enough C and turns into a nearest neighbor kernel as C becomes large.
Proposition 1. In the running example, the following statements hold true.
(i) If
(cid:112)
|     |     |     |     |     |     |     | C∥x −x | ∥ < | π/2·σ |     | ,   |     |     | (3.12) |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | ------ |
|     |     |     |     |     |     |     | 1      | 0   |       | 1   |     |     |     |        |
then the following decision rule is uniquely (up to almost sure agreement) MMR optimal:
1{w⊤
|     |     | d m∗ | :=  |     | Y ≥ 0}, |     |     |     |     |     |     |     |     |     |
| --- | --- | ---- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |      | 0   |     | m∗      |     |     |     |     |     |     |     |     |     |
0
(cid:18) max{m∗ −C∥x −x ∥,0}/σ2 max{m∗ −C∥x −x ∥,0}/σ2(cid:19)
|     |     |     |     |     |      |     | 2 0     |     |        |     | n    | 0       |     |     |
| --- | --- | --- | --- | --- | ---- | --- | ------- | --- | ------ | --- | ---- | ------- | --- | --- |
|     |     | w⊤  | :=  | 1,  | 0    |     |         |     | 2,..., |     | 0    |         |     | n , |
|     |     | m∗  |     |     | (m∗  |     |         | 2   |        |     | (m∗  |         | 2   |     |
|     |     |     | 0   |     | −C∥x |     | −x ∥)/σ |     |        |     | −C∥x | −x ∥)/σ |     |     |
|     |     |     |     |     | 0    |     | 1 0     | 1   |        |     | 0 1  | 0       | 1   |     |
where m∗ > C∥x −x ∥ solves a simple fixed point problem ((C.6) in Online Appendix C.3).
|     |     |     | 0   | 1   | 0   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(ii) If
(cid:112)
|     |      |     |     |           |          |     | C∥x −x | ∥ = | π/2·σ |     | ,   |     |     |     |
| --- | ---- | --- | --- | --------- | -------- | --- | ------ | --- | ----- | --- | --- | --- | --- | --- |
|     |      |     |     |           |          |     | 1      | 0   |       | 1   |     |     |     |     |
|     | then | 1{Y | ≥   | 0} is MMR | optimal. |     |        |     |       |     |     |     |     |     |
1
(iii) If
(cid:112)
|     |      |     |      |     |     |     | C∥x −x | ∥ > | π/2·σ |     | ,   |     |     | (3.13) |
| --- | ---- | --- | ---- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | ------ |
|     |      |     |      |     |     |     | 1      | 0   |       | 1   |     |     |     |        |
|     | then | the | rule |     |     |     |        |     |       |     |     |     |     |        |

|     |     |     |     |     |     |     | 0, |     | Y   | < −ρ∗, |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- |
|     |     |     |     |     |     |     |    |     | 1   |        |     |     |     |     |
 
|     |     |     |     |     | d∗  | (Y     | ) := | Y1+ρ∗ | , −ρ∗ | ≤ Y | ≤ ρ∗, |     |     | (3.14) |
| --- | --- | --- | --- | --- | --- | ------ | ---- | ----- | ----- | --- | ----- | --- | --- | ------ |
|     |     |     |     |     |     | linear | 1    |       |       |     | 1     |     |     |        |
2ρ∗
 
|     |     |     |     |     |     |     |    |     |     | ρ∗, |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     | 1, |     | Y   | >   |     |     |     |     |
1
|     |     | ρ∗  |     |     |     |     |     |     | ρ∗  |     | ∥(1−2Φ(ρ∗/σ |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- |
where ∈ (0,C∥x −x ∥) is uniquely defined by = C∥x −x )) is MMR
|     |     |     |     |     | 1 0 |     |     |     |     |     | 1 0 |     | 1   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:0)
|     | optimal. |     | So is | the rule | d∗ (Y | ) := | Φ Y /σ˜) | with |     |     |     |     |     |     |
| --- | -------- | --- | ----- | -------- | ----- | ---- | -------- | ---- | --- | --- | --- | --- | --- | --- |
|     |          |     |       |          | RT    | 1    | 1        |      |     |     |     |     |     |     |
(cid:113)
|     |     |     |     |     |     | σ˜  | = 2C2∥x |     | −x ∥2/π | −σ2 |     |     |     | (3.15) |
| --- | --- | --- | --- | --- | --- | --- | ------- | --- | ------- | --- | --- | --- | --- | ------ |
1 0
1
|     | as  | well | as all | convex | combinations |     | of these | rules. |     |     |     |     |     |     |
| --- | --- | ---- | ------ | ------ | ------------ | --- | -------- | ------ | --- | --- | --- | --- | --- | --- |
(iv) If Equation (3.13) holds, no linear threshold rule is MMR optimal.
| Proof. | See | Online |     | Appendix | C.3. |     |     |     |     |     |     |     |     |     |
| ------ | --- | ------ | --- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:112)
Remark 2. All decision rules above converge to the one from case (ii) as C∥x −x ∥ → π/2·σ .
|     |     |     |     |     |     |     |     |     |     |     |     | 1 0 |     | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
15

| 1   |     |     |     |     |     | 10  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.9 |     |     |     |     |     | 8   |     |     |     |
| 0.8 |     |     |     |     |     | 6   |     |     |     |
stnioP egatnecreP ni ecnereffiD
| 0.7 |     |     |     |     |     | 4   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.6
2
| 0.5 |     |     |     |     |     | 0   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.4 |     |     |     |     |     | -2  |     |     |     |
| 0.3 |     |     |     |     |     | -4  |     |     |     |
| 0.2 |     |     |     |     |     | -6  |     |     |     |
0.1
-8
| 0   |              |     |        |        |     | -10     |        |       |     |
| --- | ------------ | --- | ------ | ------ | --- | ------- | ------ | ----- | --- |
| -30 | -20 -10      | 0   | 10     | 20 30  |     | -30 -20 | -10 0  | 10 20 | 30  |
|     |              | Y1  |        |        |     |         | Y1     |       |     |
|     | (a) d∗ (red) | and | d∗     | (blue) |     |         | (b) d∗ | −d∗   |     |
|     | RT           |     | linear |        |     |         | linear | RT    |     |
Figure 1: Panel a): Visualization of rules (3.7) and (3.10) in the running example with estimates
from two countries (setting x = 0, x = −7.5, σ = 3.9, x = 7.9, σ = 2.4, C = 2.5). Panel b):
|     |     |     | 0   | 1   | 1   | 2   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Difference between rules as a function of the nearest neighbor’s outcome.
Remark 3. This solution relates to the literature as follows. The problem is within the framework
considered by Yata (2023) (who uses results from Stoye 2012a), and his analysis applies; in
particular, our linear index differs from his w∗ only by a more explicit characterization. Although
some of our proof steps use algebra from Stoye (2012a), the alternative solutions in (iii), the
uniqueness statement, and part (iv) are entirely new. Ishihara and Kitagawa (2021) numerically
1{w⊤Y
find a solution within the class of symmetric threshold rules (i.e., rules of form ≥ 0}). This
(cid:112)
in principle recovers the global solution if C∥x −x ∥ ≤ π/2 · σ but will exclude all globally
|     |     |     |     |     | 1   | 0   | 1   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
MMRoptimaldecisionrulesotherwise. Thatsaid,IshiharaandKitagawa’s(2021)solutionapproach
appliesconsiderablymoregenerally. Thisisbecauseweviewtheirapproachprimarilyasanumerical
strategy for finding a minimax solution over a constrained class. Indeed, given a statistical model
and a risk function, one can always try to find a minimax decision rule numerically within a class
of threshold rules, which may or may not pin down the true minimax rule.
Ifµisexogenousandknown,thenthedecisionruled∗
| Remark | 4.  |     |     |     |     |     | (µ) := max{min{I(µ)/(I(µ)− |     |     |
| ------ | --- | --- | --- | --- | --- | --- | -------------------------- | --- | --- |
knownµ
I(µ)),1},0} uniquely attains MMR (Manski, 2007b). Only our new rule d∗ converges to d∗
|     |     |     |     |     |     |     | linear |     | knownµ |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | ------ |
in certain special cases. Similarly, Ishihara and Kitagawa (2021, Section 3.3) discuss that an
analogous convergence fails for any MMR rule that they propose. This may appear puzzling;
however, any presumption that MMR rules “should” converge to such limits delicately depends on
how one conceives the limit of the decision problem. Hence, it is not clear that we observe failure
| of any | convergence | that | “should” | have occurred. |     |     |     |     |     |
| ------ | ----------- | ---- | -------- | -------------- | --- | --- | --- | --- | --- |
We conclude that different MMR rules can lead to rather different policy actions for the same
16

data. This difference is illustrated in Figure 1 for parameter values calibrated to Ishihara and
Kitagawa’s (2021) empirical example. How serious a challenge it is depends on one’s view. If one
truly thinks of MMR as encoding a decision maker’s complete preferences, and hence of competing
optimal rules as mutually indifferent, it is not much of a concern. However, it may make it harder
to communicate MMR-based decisions to policy makers. In addition, our next results below will
show that one may plausibly have preferences among the different MMR rules.
| Running | Example—Continued: |     |        |       |                    |     |               |                |     |
| ------- | ------------------ | --- | ------ | ----- | ------------------ | --- | ------------- | -------------- | --- |
|         |                    |     | Recall | that, | for some parameter |     | values, there | are infinitely |     |
many MMR rules depending on the data only through Y . Thus, to better compare and visualize
1
|     |     | w∗-profiled |     |     | w∗ (1,0,...,0)⊤ |     |     |     |     |
| --- | --- | ----------- | --- | --- | --------------- | --- | --- | --- | --- |
different rules, consider the regret for = defined as follows (also see the
general definition and more detailed discussions of profiled regret in Appendix B):
0}−E
|     | R (d,γ) | =   | sup |     | µ (1{µ | ≥   | [d(Y)]), |     |     |
| --- | ------- | --- | --- | --- | ------ | --- | -------- | --- | --- |
|     | w∗      |     |     |     | 0      | 0   | µ        |     |     |
(µ0,µ1,...,µn)⊤∈Rn+1:µ1=γ,µ0∈I(µ),µ∈M
| and we | can easily | verify that | γ ∈ R. |     |     |     |     |     | □   |
| ------ | ---------- | ----------- | ------ | --- | --- | --- | --- | --- | --- |
For the same parameters used in Figure 1, Figure 2 depicts w∗-profiled regret over the range
γ ∈ [−30,30] for four decision rules. The blue (solid) line is d∗ (see Equation (3.10)); the red
linear
(dotted) line is d∗ (see Equation (3.7)); the black (bimodal, solid) line is the symmetric threshold
RT
rule d∗(Y) = 1{Y ≥ 0}; and the green (dashed) line is d = 1/2.14
| 0   | 1   |     |     |     | coin-flip |     |     |     |     |
| --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- |
12
10
8
6
4
2
0
|     |     |     | -30 -20 | -10 | 0 10 20 | 30  |     |     |     |
| --- | --- | --- | ------- | --- | ------- | --- | --- | --- | --- |
Figure 2: w∗-profiled regret of four decision rules in the running example; parameter values are as
| in Figure | 1   |     |     |     |     |     |     |     |     |
| --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
An immediate use of Figure 2 is to compare decision rules in terms of their worst-case regret.
For example, consistent with Theorem 3-(ii), d∗ is not MMR optimal (the maximum of the black
0
curve is clearly above those of d∗ and d∗ ). For the specific parameter values used here, we can
RT linear
14Appendix C.7.1 presents algebraic and computational details that underlie this figure.
17

furthermore show that d∗ is minimax regret optimal among linear threshold rules; thus, the black
0
line also illustrates the minimax regret efficiency loss from restricting attention to linear threshold
rules. Figure 2 furthermore reveals interesting differences among MMR optimal rules. In particular,
| d∗  |     | w∗-profiled |     |     | d∗  |     |
| --- | --- | ----------- | --- | --- | --- | --- |
appears to have smaller regret than virtually everywhere. Indeed, Proposition
| linear |     |     |     |     | RT  |     |
| ------ | --- | --- | --- | --- | --- | --- |
2 in Appendix B shows that whenever condition (iii) of Proposition 1 holds, d∗ dominates d∗
linear RT
in terms of w∗-profiled regret for a large range of values of C∥x −x ∥ and σ , including those used
1 0 1
in Figure 2 (though there exists parameter values under which the dominance does not hold for
small nonzero γ). Moreover, the considerable difference between profiled regret functions in Figure
|     |     |     |     | (d∗ |     | (d∗ |
| --- | --- | --- | --- | --- | --- | --- |
2 continues beyond the figure: The ratio R w∗ ,γ)/R w∗ ,γ) decays to zero at exponential
|     |     |     |     | linear |     | RT  |
| --- | --- | --- | --- | ------ | --- | --- |
rate as γ → ±∞. Finally, Figure 2 illustrates that d is w∗-profiled regret inadmissible in this
coin-flip
example. In fact, profiled-regret inadmissibility of d holds in a more general framework; see
coin-flip
| Proposition | 3 in Appendix | B for | additional | results. |       |     |
| ----------- | ------------- | ----- | ---------- | -------- | ----- | --- |
| 3.4 Least   | Randomizing   |       | MMR        | Optimal  | Rules |     |
We next argue that further refining the MMR criterion presents an interesting research opportunity
and may even lead to unique recommendations. To this purpose, we propose consideration of,
and characterize, the least randomizing MMR rule. Our main motivation is that, despite the wide
adoption of randomized treatment allocations in economics and the social sciences, policy makers
might shy away from exposing only a fraction of a population to the new policy. Thus, we attempt
to recommend actions a ∈ (0,1) as infrequently as possible. We justify our approach by a decision
maker with a lexicographic preference (See Remark 5 below). Alternatively, one may also explicitly
incorporate aversion to randomization in the loss function and try to solve the MMR criterion under
| a modified | risk function. | See Section | C.1 | for detailed | discussions. |     |
| ---------- | -------------- | ----------- | --- | ------------ | ------------ | --- |
To formalize this, observe that both d∗ and d∗ can be considered smoothed versions of d∗
RT linear 0
R
in a sense that we now make precise. Let F : → [0,1] be a c.d.f. and consider a decision rule of
form F ◦w∗ := F((w∗)⊤Y) ∈ D ; that is, the step function d∗ was smoothed into a c.d.f. We will
|     |     |     | n   |     |     | 0   |
| --- | --- | --- | --- | --- | --- | --- |
restrict attention to c.d.f.’s whose associated distributions are symmetric (i.e., F(−x) = 1−F(x))
and unimodal (i.e., F(·) is convex for x ≤ 0 and concave otherwise). Let F be the set of all such
| c.d.f’s and | let |     |      |     |         |        |
| ----------- | --- | --- | ---- | --- | ------- | ------ |
|             |     |     | ˜    | ◦w∗ |         |        |
|             |     |     | D := | {F  | ∈ D : F | ∈ F}.  |
|             |     |     | n    |     | n       |        |
|             |     | w∗  | ˜    |     |         | (w∗)⊤Y |
Note that each rule F ◦ ∈ D depends on the data only via and is nondecreasing in
n
(w∗)⊤Y. Moreover, for each F◦w∗ ∈ D ˜ , the interval on which treatment assignment is randomized
n
18

| equals | (up | to closure) |     |     |                 |     |         |         |     |                |     |
| ------ | --- | ----------- | --- | --- | --------------- | --- | ------- | ------- | --- | -------------- | --- |
|        |     |             |     |     | (cid:0) (cid:8) |     | (cid:9) | (cid:8) |     | (cid:9)(cid:1) |     |
V(F ◦w∗) := sup x ∈ R : F(x) = 0 ,inf x ∈ R : F(x) = 1 . (3.16)
˜
All MMR decision rules considered in this paper are in D . We next show that d∗ is least
|     |     |     |     |     |     |     |     | n   |     | linear |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- |
randomizing among them and among all other MMR decision rules that might exist in this class.
Theorem 4. Suppose all conditions of Theorem 3 hold. If F ◦ w∗ ∈ D ˜ is MMR optimal, then
n
| V(d∗   | ◦w∗)   |          | ◦w∗), |      |          |             |     | d∗  |        |     |     |
| ------ | ------ | -------- | ----- | ---- | -------- | ----------- | --- | --- | ------ | --- | --- |
|        |        | ⊆ V(F    |       | with | equality | if and only | if  | F = | .      |     |     |
|        | linear |          |       |      |          |             |     |     | linear |     |     |
| Proof. | See    | Appendix | A.4.  |      |          |             |     |     |        |     |     |
In words, any symmetric, weakly increasing and unimodal MMR optimal rule that depends on
data only via (w∗)⊤Y must have a randomization area that is wider than that of d∗ , strictly so
linear
if it is a meaningfully distinct rule. Thus, the least randomizing criterion provides a pragmatic and
| unique | refinement |     | among | the set | of known | MMR | optimal | rules. |     |     |     |
| ------ | ---------- | --- | ----- | ------- | -------- | --- | ------- | ------ | --- | --- | --- |
To establish Theorem 4, we first show that for any rule F ◦ w∗ ∈ D ˜ , its expected regret at
n
˜
any θ for which (w∗)⊤m(θ) = 0 equals the MMR value of the problem. If F ◦ w∗ ∈ D is MMR
n
optimal, its expected regret must therefore be maximized at (w∗)⊤m(θ) = 0. For any symmetric
and unimodal c.d.f. F with V(d∗ ◦w∗) ⊈ V(F ◦w∗), we can show that a necessary condition for
linear
| this | maximization |     | fails. |     |     |     |     |     |     |     |     |
| ---- | ------------ | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
Running Example—Continued: Recall that, applied to the running example and for C large
enough, d∗ can be expressed as (3.14). Of note, an identified set for µ given the true mean of
|       | linear     |              |           |     |      |        |        |     | 0   |     |        |
| ----- | ---------- | ------------ | --------- | --- | ---- | ------ | ------ | --- | --- | --- | ------ |
| Y     | (i.e., µ ) | is           |           |     |      |        |        |     |     |     |        |
| 1     | 1          |              |           |     |      |        |        |     |     |     |        |
|       |            |              |           | [µ  | −C∥x | −x ∥ , | µ +C∥x | −x  | ∥], |     |        |
|       |            |              |           |     | 1    | 1 0    | 1      | 1   | 0   |     |        |
| which | can        | be estimated | naturally |     | by   |        |        |     |     |     |        |
|       |            |              |           | [Y  | −C∥x | −x ∥ , | Y +C∥x | −x  | ∥]. |     | (3.17) |
|       |            |              |           |     | 1    | 1 0    | 1      | 1   | 0   |     |        |
|       | d∗         |              |           |     |      | ρ∗,    |        |     |     |     | d∗     |
As only randomizes when |Y | < we see that interval (3.17) contains 0 whenever
|     | linear |     |     |     | 1   |     |     |     |     |     | linear |
| --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
randomizes. Equivalently, d∗ always (never) implements the new policy when (3.17) is to the
linear
right (left) of zero. In this sense, the estimated identified set is explicitly used for decision making.15
15One
may consider a scenario in which, to aid interpretability of decision rules, the decision maker does not wish
to randomize whenever the estimated identified set for µ (3.17) does not contain zero, i.e. the estimate suggests
0
19

In contrast, d∗ always randomizes the policy recommendation, although for large Y the fraction
RT 1
of population assigned to treatment will be large. □
Remark 5. Consider a decision maker who wishes to pick an optimal rule according to MMR but is
hesitant to implement randomized rules due to additional inconvenience cost from implementation
orconcernsoverex-post fairness(i.e., unitsinthesamepopulationmayreceivedifferenttreatments).
In this case, it is indeed possible to define the MMR problem among nonrandomized rules. However,
if we do not place any restriction to the class of nonrandomized rules, game-theoretic purification
arguments (Dvoretzky et al., 1951; Khan et al., 2006) suggest existence of nonrandomized solutions
that emulate arbitrarily well the risk profile of the randomized MMR optimal rule. Moreover,
these solutions would be unattractive and unnatural; for example, they cannot be monotone due
to Theorem 3(iii). In light of these observations, we think there is little value in pursuing solutions
over nonrandomized rules in our setup, unless one focuses on a specific class of benign or reasonable
nonrandomized rules, e.g. as in Ishihara and Kitagawa (2021). Furthermore, within the class of
˜
rules D , our least randomizing MMR rule can be justified by a decision maker who possesses a
n
lexicographic preference with a priority given to minimizing MMR criterion over minimizing the
inconvenience cost of randomization (in our case, the cost is proxied by the Lebesgue measure of the
realization of (w∗)⊤Y taking a value in (0,1)). Such lexicographic ordering of statistical decisions
has ample precedents in the literature, e.g., for statistical decision rules, we first remove dominated
rulesandthenchooseamongundominatedonesaccordingtofurtheroptimalitycriteria(Wald,1950;
Manski, 2021); In the Neyman-Pearson paradigm of selecting hypothesis tests, one first controls size
and then maximizes power; In choosing estimators, it is customary to focus on unbiased estimators,
among which the one that minimizes variances is regarded as optimal.
4 Further Applications
4.1 Extrapolating Local Average Treatment Effects
We next apply our analysis to extrapolation of Local Average Treatment Effects (Mogstad et al.,
2018; Mogstad and Torgovitsky, 2018). Let Z ∈ {0,1} be a binary instrument, D ∈ {0,1} a binary
that the sign of µ is identified. This restricts decision rules to the following set:
0
{d∈D˜ :F ∈F,F(x)=0 for all x≤−C∥x −x ∥ and F(x)=1 for all x≥C∥x −x ∥} (3.18)
n 1 0 1 0
As(3.18)isasubsetofD˜ containingd∗ ,Theorem4impliesthatd∗ isalsoleast-randomizingMMRin(3.18).
n linear linear
Moreover, d∗ is so far the only known rule in the literature in set (3.18) that is also globally MMR optimal.
linear
20

treatment assignment, and (Y(1),Y(0)) potential outcomes under treatment and control. As usual,
the observed outcome is Y = DY(1)+(1−D)Y(0). To simplify exposition, we assume that there
are no covariates and that Y(1),Y(0) ∈ {0,1}. Following Heckman and Vytlacil (1999, 2005),16
let p(z) := P{D = 1 | Z = z} be the propensity score and write D = 1{V ≤ p(Z)}, where
(V | Z = z) ∼ Unif[0,1]. The parameter space Θ contains all tuples θ := (p(1),p(0),MTE(·)),
where p(1) ∈ [0,1], p(0) ∈ [0,1], p(1) ≥ p(0), and MTE(·) is the marginal treatment effect function
|            |       |          |     | MTE(v)   | :=       | E[Y(1)−Y(0)      |       | | V =             | v]. |       |
| ---------- | ----- | -------- | --- | -------- | -------- | ---------------- | ----- | ----------------- | --- | ----- |
| The policy | maker | observes |     |          |          |                  |       |                   |     |       |
|            |       |          |     | (cid:32) | (cid:33) | (cid:32)(cid:32) |       | (cid:33) (cid:33) |     |       |
|            |       |          |     | mˆ       |          |                  | m (θ) |                   |     |       |
|            |       |          |     |          | 1        |                  | 1     |                   |     |       |
|            |       |          |     |          | ∼        | N                |       | ,Σ                | ,   | (4.1) |
|            |       |          |     | mˆ       |          |                  | m (θ) |                   |     |       |
|            |       |          |     |          | 2        |                  | 2     |                   |     |       |
where
(cid:90) p(1)
|     |     | m   | (θ) | := E[Y | | Z = 1]−E[Y |     | | Z | = 0] = | MTE(v)dv |     |
| --- | --- | --- | --- | -------- | ---------- | --- | --- | ------ | -------- | --- |
1
p(0)
|     |     | m   | (θ) | := E[D | | Z = 1]−E[D |     | | Z | = 0] = p(1)−p(0) |     |     |
| --- | --- | --- | --- | -------- | ---------- | --- | --- | ---------------- | --- | --- |
2
are the population reduced-form and first-stage coefficients and Σ is positive definite. We assume
that the policy of interest would expand the complier subpopulation through an additive shift of
size α > 0 in the propensity score. Mogstad et al. (2018) show that the payoff relevant parameter
then is the “policy-relevant treatment effect” (Heckman and Vytlacil, 2005)
|     |     |     | PRTE(α) | =   | E[Y(1)−Y(0) |     | | V | ∈ (p(0),p(1)+α]]. |     |     |
| --- | --- | --- | ------- | --- | ----------- | --- | --- | ----------------- | --- | --- |
Suppose the welfare contrast U(θ) equals PRTE(α)−PRTE(0), which can be written as
|     |     |      |     |       |     |     |     | (cid:90) p(1)+α |           |       |
| --- | --- | ---- | --- | ----- | --- | --- | --- | --------------- | --------- | ----- |
|     |     |      |     | m (θ) | m   | (θ) | 1   |                 |           |       |
|     |     | U(θ) | =   | 1     | − 1 | +   |     |                 | MTE(v)dv. | (4.2) |
|     |     |      | α+m | (θ)   | m   | (θ) | α+m | (θ)             |           |       |
|     |     |      |     | 2     | 2   |     |     | 2 p(1)          |           |       |
Hence, the decision maker wants to find an optimal treatment policy given partial identification
of parameter (4.2) in model (4.1). In Online Appendix C.7.3, we verify that Theorem 1 applies.
Therefore, any decision rule is admissible in this example. For example, implementing a policy for
large values of the IV estimator would be admissible, as would be the approach of Christensen et al.
| (2022), who | discuss | the | same | application. |     |     |     |     |     |     |
| ----------- | ------- | --- | ---- | ------------ | --- | --- | --- | --- | --- | --- |
16See, for example, Assumption I and Equation (2) in Mogstad and Torgovitsky (2018). Also see Imbens and
| Angrist (1994) | for | additional | references. |     |     |     |     |     |     |     |
| -------------- | --- | ---------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
21

| 4.2 Decision-theoretic |     |     |     | Breakdown |     | Analysis |     |     |     |     |
| ---------------------- | --- | --- | --- | --------- | --- | -------- | --- | --- | --- | --- |
Consider a policy maker who uses quasi-experimental data but is worried about confounding. More
specifically, she assumes a constant treatment effect model and unconfoundedness given covariates
| (X,W), | motivating | the | linear | regression | model  |       |      |     |     |     |
| ------ | ---------- | --- | ------ | ---------- | ------ | ----- | ---- | --- | --- | --- |
|        |            |     |        | Y          | = γ +β | D+γ⊤X | +γ⊤W | +e, |     |     |
|        |            |     |        |            | 0      | long  | 1    | 2   |     |     |
where Y is observed outcome, D is the binary treatment, and e is a projection residual. The
infeasible optimal treatment policy is 1{β ≥ 0}. However, W is unobserved, so that the policy
long
| maker can | only estimate |     | the | “medium” | regression |          |     |     |     |     |
| --------- | ------------- | --- | --- | -------- | ---------- | -------- | --- | --- | --- | --- |
|           |               |     |     |          | Y = π      | +β D+π⊤X |     | +u, |     |     |
|           |               |     |     |          | 0          | med      | 1   |     |     |     |
residual.17
where u is a projection In general, if there exists selection on unobservables (that is,
D is correlated with W), then β is only partially identified. Specifically, Diegert et al. (2022,
long
| Theorem | 4) show | that | the | identified | set of | β given | β    | is  |     |     |
| ------- | ------- | ---- | --- | ---------- | ------ | ------- | ---- | --- | --- | --- |
|         |         |      |     |            |        | long    | med  |     |     |     |
|         |         |      |     |            | β ∈    | [β −k,β | +k], |     |     |     |
|         |         |      |     |            | long   | med     | med  |     |     |     |
where
(cid:114)
|     |         |      |        | var(Y⊥D,X) | r2  | R 2    |      |           | (cid:112) |                 |
| --- | ------- | ---- | ------- | ---------- | --- | ------ | ---- | --------- | --------- | --------------- |
|     |         |      |        |            | D   | D ∼X , | if 0 | ≤ r <     | 1−R2      | ,               |
|     |         |      |         | var(D⊥X)   | 1−R | 2 −r2  |      | D         |           | D∼X             |
|     |         | k := |         |            |     | D ∼X D |      |           |           |                 |
|     |         |      |        |            |     |        |      | (cid:112) |           |                 |
|     |         |      | ∞,     |            |     |        | if r | ≥ 1−R2    |           | ,               |
|     |         |      |         |            |     |        | D    |           | D∼X       |                 |
|     | (cid:0) |      | (cid:1) |            |     |        |      |           |           | (cid:0) (cid:1) |
and where var Y⊥D,X is the variance of the residual from projecting Y onto (1,D,X), var D⊥X
isthevarianceoftheresidualfromprojectingD onto(1,X), R2 istheR2 fromprojectingD onto
D∼X
(1,X), and r ≥ 0 is a user-specified sensitivity parameter that measures the relative importance
D
| of selection | on unobservables |     |     | versus | selection | on observables. |     |     |     |     |
| ------------ | ---------------- | --- | --- | ------ | --------- | --------------- | --- | --- | --- | --- |
Diegert et al. (2022) use this result to ask: How strong does omitted variables bias have to be
to potentially overturn findings based on β ? At population level, the answer is that this can
med
happen if |k| > |β |, a condition that can be related to primitive parameters through the above
med
display and for which Diegert et al. (2022) provide estimation and inference theory.
17We express all regressions as projections for alignment with the literature and because only projection algebra
is used. However, motivating 1{β long ≥ 0} as optimal usually requires causal interpretation and therefore slightly
strongerassumptionsone;inotherwords,readersmaywanttothinkofthelongregressionascausalandthemedium
one as best linear prediction. See Hansen (2022, Chapter 2), whose notation we also borrow, for a lucid discussion.
22

0.3
5.2
0.2
tniop nwod−kaerb
5.1
0.1
5.0
0.0
|     |     |     | 0.0 | 0.5 | 1.0 | 1.5 |     | 2.0 | 2.5 | 3.0 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
b^
med
|     |     |        |     |           |     | ˜          |     |            |     | ˆ   |     |
| --- | --- | ------ | --- | --------- | --- | ---------- | --- | ---------- | --- | --- | --- |
|     |     | Figure | 3:  | k (solid) | and | k (dashed) | as  | a function | of  | β   |     |
med
ˆ
Suppose now that there is an estimator β ∼ N(β ,σ2). The results of Diegert et al. (2022)
|     |     |     |     |     |     | med | med |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
imply an estimated breakdown point k(β ˜ ˆ ) := β ˆ for positive β ˆ . Our results apply upon
|     |     |     |     |     |     | med med |     |     | med |     |     |
| --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
(cid:112)πσ,
letting θ = (β ,β )⊤ ∈ R2, U(θ) = β and m(θ) = β . In particular, when k > there
|     | long | med |     |     | long |     |     | med |     |     | 2   |
| --- | ---- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
are infinitely many MMR optimal rules, with the least randomizing one among known ones being

|     |     |     |     |     |     | 0, | β ˆ | < −ρ∗, |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
|     |     |     |     |     |     |    | med |        |     |     |     |


|     |     |     | d∗     | (β ˆ | ) := | βˆ + ρ∗ | −ρ∗ | ˆ   | ρ∗, |     | (4.3) |
| --- | --- | --- | ------ | ---- | ---- | ------- | --- | --- | --- | --- | ----- |
|     |     |     |        | med  |      | m ed ,  |     | ≤ β | ≤   |     |       |
|     |     |     | linear |      |      | 2 ρ ∗   |     | med |     |     |       |

|     |     |     |     |     |     |   | ˆ   |       |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
|     |     |     |     |     |     | 1, | β   | > ρ∗, |     |     |     |
med
(cid:112)πσ,
where ρ∗ > 0 uniquely solves ρ∗ = k(1−2Φ(−ρ∗/σ)). When k ≤ we know from Stoye (2012a)
2
ˆ ˆ
| that d∗(β | ) = 1{β |     | ≥ 0} is | essentially |     | uniquely MMR |     | optimal. |     |     |     |
| --------- | ------- | --- | ------- | ----------- | --- | ------------ | --- | -------- | --- | --- | --- |
| 0         | med     | med |         |             |     |              |     |          |     |     |     |
These results motivate a complementary breakdown analysis guided by statistical decision
theory. For given β ˆ > 0, we can ask: How large could k have to be so that the MMR optimality
med
criterionstillsupportsassigningthenewpolicywithoutanyhedging?18 Duetoitsleastrandomizing
property, d∗ implies the tightest possible answer to this question. Specifically, MMR supports
linear
18Informal exploration of this question goes back at least to Stoye (2009b, see Table 3).
23

non-randomized policy assignment up to the “decision theoretic breakdown point”
|     |     |     | k(β | ˆ ) := | sup{k | >   | 0 : d∗(β | ˆ ) | = 1} |
| --- | --- | --- | --- | ------ | ----- | --- | -------- | --- | ---- |
|     |     |     |     | med    |       |     |          | med |      |

|     |     |     |      |      |      | ˆ      |      |      | (cid:112)πσ |
| --- | --- | --- | ---- | ---- | ---- | ------ | ---- | ---- | ----------- |
|     |     |     |      |      | 1{β |        | ≥ 0} | if k | ≤           |
|     |     |     | d∗(β | ˆ    |      | med    |      |      | 2           |
|     |     |     |      | ) := |      |        |      |      | .           |
|     |     |     |      | med  |      |        | ˆ    |      | (cid:112)πσ |
|     |     |     |      |      | d∗  |        | (β ) | if k | >           |
|     |     |     |      |      |      | linear | med  |      |             |
2
ˆ
In contrast, the implied breakdown point of d∗ is a constant across all values of β , as d∗
RT med RT
(cid:112)πσ. ˜ ˆ
always randomizes regardless of data realizations when k > Figure 3 displays both k (β )
2 med
and k(β ¯ ˆ ) when σ = 1. It turns out that the decision theoretic breakdown point tolerates more
med
ˆ ˆ
ambiguity; this difference is salient for smaller values of β and vanishes as β diverges.
med med
5 Conclusion
In this paper, we used statistical decision theory to study treatment choice problems with partial
identification. For a large and empirically relevant class of such problems, we show that every
decision rule is admissible, that maximin welfare optimality criterion often select no-data decision
rules, and that there are infinitely many minimax regret optimal rules, all of which randomize
the policy action at least for some data realizations. These results stand in stark contrast with
| treatment | choice | problems | with | point-identified |     |     | welfare. |     |     |
| --------- | ------ | -------- | ---- | ---------------- | --- | --- | -------- | --- | --- |
We also provide a decision rule that is least randomizing in a large class of MMR optimal
rules including all known ones. We show, in the context of our running example, that our least-
| randomizing |     | rule can profiled-regret |     | dominate |     | other | MMR | rules. |     |
| ----------- | --- | ------------------------ | --- | -------- | --- | ----- | --- | ------ | --- |
We illustrate our results in three applications that arise in applied work: extrapolation of
experimental estimates for policy adoption, policy-making with quasi-experimental data when
omitted variable bias is a concern, and extrapolation of Local Average Treatment Effects.
| A Proofs |       | of Main    |     | Results |     |     |     |     |     |
| -------- | ----- | ---------- | --- | ------- | --- | --- | --- | --- | --- |
| A.1      | Proof | of Theorem |     | 1       |     |     |     |     |     |
It suffices to verify conditions A1-A2 in Theorem 5 for the class of distributions N(m(θ),Σ),θ ∈ Θ.
24

A1:
Consider the class of distributions N(m(θ),Σ),θ ∈ m−1(S). As θ ranges over m−1(S), m(θ)
| ranges | over S. | Thus, | it suffices |     | to show | that |         |     |      |     |     |     |       |
| ------ | ------- | ----- | ----------- | --- | ------- | ---- | ------- | --- | ---- | --- | --- | --- | ----- |
|        |         |       |             |     |         | Y ∼  | N(µ,Σ), | µ   | ∈ S, |     |     |     | (A.1) |
is complete (Casella and Berger, 2002, Definition 6.2.21) and therefore also bounded complete.
| Define | the vector | µ˜  | := Σ−1µ | ranging |      | over  | the set |       |         |     |     |     |     |
| ------ | ---------- | --- | ------- | ------- | ---- | ----- | ------- | ----- | ------- | --- | --- | --- | --- |
|        |            |     |         |         | ˜    |       | Rn      | Σ−1µ, |         |     |     |     |     |
|        |            |     |         |         | S := | {µ˜ ∈ | |µ˜     | =     | µ ∈ S}. |     |     |     |     |
Note S ˜ is open under Definition 2. Furthermore, the pdf p of Y given µ˜ is of the form
µ˜
|     |     |     |     |     |     |       |              |     | (cid:2) µ˜⊤Y (cid:3) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | ------------ | --- | -------------------- | --- | --- | --- | --- |
|     |     |     |     |     | p   | (Y) = | h(Y)C(µ˜)exp |     | .                    |     |     |     |     |
µ˜
Thus, the family of distributions for Y is complete by Casella and Berger (2002, Theorem 6.2.25).
A2: Consider any set E such that P(E) = 0 for all P ∼ N(m(θ),Σ) as θ ranges over m−1(S).
Rn
By Skorohod (2012) (Theorem 2, p. 83), the Gaussian measures in with the same positive
definitecovariancematrixΣareequivalent(mutuallyabsolutecontinuouswitheachother),implying
P(E) = 0 for all P ∼ N(m(θ),Σ) such that θ ∈ Θ\m−1(S) as well.
| A.2    | Proof  | of          | Theorem |     | 2    |                  |              |     |        |         |         |             |     |
| ------ | ------ | ----------- | ------- | --- | ---- | ---------------- | ------------ | --- | ------ | ------- | ------- | ----------- | --- |
| First, | we can | bound       |         |     |      |                  |              |     |        |         |         |             |     |
|        |        |             |         |     |      | (cid:2)          |              |     |        | (cid:3) |         |             |     |
| sup    | inf E  | [W(d(Y),θ)] |         | =   | sup  | inf W(0,θ)+U(θ)E |              |     | [d(Y)] |         |         |             |     |
|        | m(θ)   |             |         |     |      |                  |              |     | m(θ)   |         |         |             |     |
|        | θ∈Θ    |             |         |     |      | θ∈Θ              |              |     |        |         |         |             |     |
| d∈Dn   |        |             |         |     | d∈Dn |                  |              |     |        |         |         |             |     |
|        |        |             |         |     |      |                  | (cid:2)      |     |        |         | (cid:3) |             |     |
|        |        |             |         | ≤   | sup  | inf              | W(0,θ)+U(θ)E |     |        | [d(Y)]  | ≤       | inf W(0,θ), |     |
m(θ)
|     |     |     |     |     |     | θ∈Θ:U(θ)≤0 |     |     |     |     |     | θ∈Θ:U(θ)≤0 |     |
| --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | ---------- | --- |
d∈Dn
| using | that E | [d(Y)] | ≥   | 0. To | see that | this | bound | is tight, | write |     |     |     |     |
| ----- | ------ | ------ | --- | ----- | -------- | ---- | ----- | --------- | ----- | --- | --- | --- | --- |
m(θ)
|            |      | E    |         |      |            | (cid:2) W(0,θ)+U(θ)E |        |     |              |      | (cid:3) |         |     |
| ---------- | ---- | ---- | ------- | ---- | ---------- | -------------------- | ------ | --- | ------------ | ---- | ------- | ------- | --- |
|            | inf  |      | [W(d    | ,θ)] | =          | inf                  |        |     | [d           | (Y)] | = inf   | W(0,θ). |     |
|            |      | m(θ) | no-data |      |            |                      |        |     | m(θ) no-data |      |         |         |     |
|            | θ∈Θ  |      |         |      |            | θ∈Θ                  |        |     |              |      | θ∈Θ     |         |     |
| and recall | that | inf  | W(0,θ)  | =    | inf        |                      | W(0,θ) | by  | assumption.  |      |         |         |     |
|            |      |      | θ∈Θ     |      | θ∈Θ:U(θ)≤0 |                      |        |     |              |      |         |         |     |
25

| A.3 Proof   | of  | Theorem |        | 3       |     |     |     |     |     |     |     |
| ----------- | --- | ------- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- |
| A.3.1 Proof | of  | Part    | (i) of | Theorem | 3   |     |     |     |     |     |     |
Let R denote the minimax value of the policy maker’s decision problem:
|     |     |     |     | (cid:8) | (cid:0) |        |        |        | (cid:1)(cid:9) |     |       |
| --- | --- | --- | --- | ------- | ------- | ------ | ------ | ------ | -------------- | --- | ----- |
|     |     | R   | :=  | inf sup | U(θ)    | 1{U(θ) | ≥ 0}−E | [d(Y)] |                | .   | (A.2) |
m(θ)
d∈Dn
θ∈Θ
Step 1 (Minimax Regret Value): We first show that, if Assumption 1 holds and there exists an
MMR optimal rule that depends on the data only through (w∗)⊤Y and satisfies Equations (3.8)
| and (3.9), | then |     |     |     |     |         |      |     |     |     |     |
| ---------- | ---- | --- | --- | --- | --- | ------- | ---- | --- | --- | --- | --- |
|            |      |     |     |     | R = | (1/2)·k | (0), |     |     |     |     |
w∗
where
|     |     |     | k   | (0) := supU(θ) |     | s.t | (w∗)⊤m(θ) | =   | 0.  |     |     |
| --- | --- | --- | --- | -------------- | --- | --- | --------- | --- | --- | --- | --- |
w∗
θ∈Θ
Lemma C.1 in Appendix C shows that, under this step’s premise, Equation (3.8) implies
|     |     |     |     |     | (1/2)·k | w∗ (0) | ≤ R. |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | ------ | ---- | --- | --- | --- | --- |
Since d∗ is MMR optimal, Equations (3.8)-(3.9) and centrosymmetry of Θ imply
|     |     |     |     |     |     |     | (cid:18) |     |     | (cid:19) |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | -------- | --- |
|     |     |     |     |     |     |     |          |     |     | 1 I(0)   |     |
R(d∗,θ)
|                | R =  | sup        |      | =        | sup        | U(θ) | 1{U(θ) | ≥   | 0}− | = . |     |
| -------------- | ---- | ---------- | ---- | -------- | ---------- | ---- | ------ | --- | --- | --- | --- |
|                |      |            |      |          |            |      |        |     |     | 2 2 |     |
|                |      | θ∈Θ,m(θ)=0 |      |          | θ∈Θ,m(θ)=0 |      |        |     |     |     |     |
| By definition, | I(0) | ≤ k        | (0). | Thus, we | have       |      |        |     |     |     |     |
w∗
|     |     |     | (1/2)·k | (0) ≤ | R = | (1/2)·I(0) | ≤ (1/2)·k |     | (0). |     |     |
| --- | --- | --- | ------- | ----- | --- | ---------- | --------- | --- | ---- | --- | --- |
|     |     |     |         | w∗    |     |            |           |     | w∗   |     |     |
Step 2
(Upper bound for the worst-case regret of decision rules that depend on the data only
(w∗)⊤Y):
through We obtain an upper bound for the worst-case regret of such rules by linearizing
the parameter space. We introduce some notation to formalize this step.
|     | (cid:8) | R|(w∗)⊤m(θ) |     |     | (cid:9) |     |     |     |     |     |     |
| --- | ------- | ----------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- |
Let Γ := γ ∈ = γ,θ ∈ Θ be the image of the transformation θ (cid:55)→ (w∗)⊤m(θ).
w∗
We define the identified set for the welfare contrast U(θ) given γ ∈ Γ as
w∗
|     |     | ISU | (γ) | := {u ∈ | R|U(θ) | = u,(w∗)⊤m(θ) |     | =   | γ,θ ∈ | Θ}. |     |
| --- | --- | --- | --- | ------- | ------ | ------------- | --- | --- | ----- | --- | --- |
w∗
26

Any decision rule that depends on the data only through (w∗)⊤Y can be identified with a
(measurable) function d from R to [0,1]. For future reference, let D collect all such functions. The
| worst-case |     | expected | regret | of      | any d   | ∈ D | can be expressed |     | as             |     |     |     |     |       |
| ---------- | --- | -------- | ------ | ------- | ------- | --- | ---------------- | --- | -------------- | --- | --- | --- | --- | ----- |
|            |     |          |        | (cid:0) | (cid:0) |     | 0}−E [d((w∗)⊤Y)] |     | (cid:1)(cid:1) |     |     |     |     |       |
|            |     |          | sup    | U(θ)    | 1{U(θ)  | ≥   |                  |     |                |     |     |     |     | (A.3) |
γ
θ∈Θ
|     |     |     |       | (cid:32) |     |     |             |     |      |             |     | (cid:33) |     |     |
| --- | --- | --- | ----- | -------- | --- | --- | ----------- | --- | ---- | ----------- | --- | -------- | --- | --- |
|     |     |     |       |          |     |     | (cid:0)     |     | 0}−E |             |     | (cid:1)  |     |     |
|     |     |     | = sup |          | sup |     | U(θ) 1{U(θ) | ≥   |      | [d((w∗)⊤Y)] |     |          |     |     |
γ
γ∈Γ
w∗ θ∈Θ,(w∗)⊤m(θ)=γ
|     |     |     |       | (cid:32) |     |     |         |      |             |     | (cid:33) |     |     |       |
| --- | --- | --- | ----- | -------- | --- | --- | ------- | ---- | ----------- | --- | -------- | --- | --- | ----- |
|     |     |     |       |          |     |     | (cid:0) | 0}−E |             |     | (cid:1)  |     |     |       |
|     |     |     | = sup |          | sup | U∗  | 1{U∗ ≥  |      | [d((w∗)⊤Y)] |     | ,        |     |     | (A.4) |
γ
|     |     |     | γ∈Γ | U∗∈ISU |       |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ------ | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | w∗  |        | w∗(γ) |     |     |     |     |     |     |     |     |     |
where the expectation E [·] is taken over (w∗)⊤Y ∼ N(γ,(w∗)⊤Σw∗). For γ ∈ Γ , define
|     |     |     |     | γ   |     |     |     |     |     |     |     | w∗  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(w∗)⊤m(θ)
|     |     |     | k (γ) | :=infISU |     | w∗ (γ) | = inf{U(θ) | :   |     | = γ,θ | ∈   | Θ}  |     |     |
| --- | --- | --- | ----- | -------- | --- | ------ | ---------- | --- | --- | ----- | --- | --- | --- | --- |
w∗
(w∗)⊤m(θ)
|     |     |     | k (γ) | :=supISU |     | (γ) | = sup{U(θ) | :   |     | =   | γ,θ | ∈ Θ}. |     | (A.5) |
| --- | --- | --- | ----- | -------- | --- | --- | ---------- | --- | --- | --- | --- | ----- | --- | ----- |
|     |     |     | w∗    |          |     | w∗  |            |     |     |     |     |       |     |       |
By centrosymmetry of Θ and linearity of U(θ) and m(θ), we have that
|     |     |          |       | (w∗)⊤m(θ) |         |       |        |           |     | (w∗)⊤m(θ) |     |        |      |     |
| --- | --- | -------- | ----- | --------- | ------- | ----- | ------ | --------- | --- | --------- | --- | ------ | ---- | --- |
|     |     | inf{U(θ) |       | :         |         | = γ,θ | ∈ Θ} = | −sup{U(θ) |     | :         |     | = −γ,θ | ∈ Θ} |     |
|     | =⇒  | k        | (γ) = | −k        | (−γ)    |       |        |           |     |           |     |        |      |     |
|     |     | w∗       |       | w∗        |         |       |        |           |     |           |     |        |      |     |
|     |     |          |       |           | (cid:2) |       |        | (cid:3)   |     |           |     |        |      |     |
and therefore that ISU w∗ (γ) ⊆ −k w∗ (−γ), k w∗ (γ) ,∀γ ∈ Γ w∗ . Equation (A.4) then implies that
| (A.3) | is bounded |     | above | by  |     |     |                 |      |     |             |     |         |     |       |
| ----- | ---------- | --- | ----- | --- | --- | --- | --------------- | ---- | --- | ----------- | --- | ------- | --- | ----- |
|       |            |     |       |    |     |     |                 |      |     |             |     |        |     |       |
|       |            |     |       |     |     |     | U∗ (cid:0) 1{U∗ | 0}−E |     | [d((w∗)⊤Y)] |     | (cid:1) |     |       |
|       |            |     | sup   |    | sup |     |                 | ≥    |     |             |     | .      |     | (A.6) |
γ
|     |     |     | γ∈Γ | U∗∈[−k |          | w∗(γ)] |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ------ | -------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | w∗  |        | w∗(−γ),k |        |     |     |     |     |     |     |     |     |
Lemma C.2 shows that, under Assumption 1, k (γ) is concave (and therefore −k (−γ) is
|     |     |     |     |     |     |     |     | w∗  |     |     |     |     | w∗  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
convex). Furthermore, Lemma C.3 shows that, under Assumption 1, the superdifferential of the
| function | k   | (·) at | γ = 0, |     |     |     |     |     |     |     |     |     |     |     |
| -------- | --- | ------ | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
R|k
|     |     |     | ∂k  | (0) | := {s | ∈   | (γ) ≤ | k (0)+sγ, |     | ∀γ  | ∈ Γ | },  |     |     |
| --- | --- | --- | --- | --- | ----- | --- | ----- | --------- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | w∗  |       |     | w∗    | w∗        |     |     | w∗  |     |     |     |
(see Rockafellar (1997, p. 214-215)) is nonempty, bounded, and closed.
Let s (0) be the largest element of ∂k (0) and suppose without loss of generality that s (0) ≥
|     | w∗  |     |     |     |     |     | w∗  |     |     |     |     |     |     | w∗  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
27

0. Step 3 in the proof of Lemma C.3 established that Γ is symmetric around 0. The definition of
w∗
| superdifferential |      | then | gives |     |        |        |      |      |      |        |     |       |     |     |
| ----------------- | ---- | ---- | ----- | --- | ------ | ------ | ---- | ---- | ---- | ------ | --- | ----- | --- | --- |
|                   |      |      |       | s   | (0)γ   | −k (0) | ≤ −k | (−γ) | ∀γ   | ∈      | Γ . |       |     |     |
|                   |      |      |       | w∗  |        | w∗     |      | w∗   |      |        | w∗  |       |     |     |
| It follows        | that |      |       |     |        |        |      |      |      |        |     |       |     |     |
|                   |      | [−k  | (−γ), |     | k (γ)] | ⊆ [s   | (0)γ | −k   | (0), | s (0)γ | +k  | (0)]. |     |     |
|                   |      |      | w∗    |     | w∗     |        | w∗   | w∗   |      | w∗     |     | w∗    |     |     |
Substituting into (A.6) then implies that (A.3) is further bounded above by
|     |     |    |     |     |     |     |     |         |     |      |             |     |        |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | ---- | ----------- | --- | ------- | --- |
|     |     |     |     |     |     |     |     | (cid:0) |     |      |             |     | (cid:1) |     |
|     | sup |    |     |     | sup |     |     | U∗ 1{U∗ | ≥   | 0}−E | [d((w∗)⊤Y)] |     | .      |     |
γ
|     | γ∈Γ | w∗ U∗∈[s | w∗(0)γ−k |     | w∗(0),s | w∗(0)γ+k | w∗(0)] |     |     |     |     |     |     |     |
| --- | --- | -------- | -------- | --- | ------- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- |
U∗
We note that the choice set for in this expression is linear in γ.
Step 3 (“Linear Embedding” Minimax Regret Problem): The previous step and the fact that
R
| Γ ⊆ | imply | that | (A.3) | is bounded |     | above | by  |     |     |     |     |     |     |     |
| --- | ----- | ---- | ----- | ---------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
|     |     |      |    |     |     |     |     |         |     |     |      |                     |    |       |
| --- | --- | ---- | --- | --- | --- | --- | --- | ------- | --- | --- | ---- | ------------------- | --- | ----- |
|     |     |      |     |     |     |     |     | U∗(1{U∗ |     |     | 0}−E |                     |     |       |
|     | inf | sup |     |     |     | sup |     |         |     | ≥   |      | [d(γ (cid:98) )]), |     | (A.7) |
γ
|     | d∈Dγ∈R |     | U∗∈[s |          |         |          | w∗(0)] |     |     |     |     |     |     |     |
| --- | ------ | --- | ----- | -------- | ------- | -------- | ------ | --- | --- | --- | --- | --- | --- | --- |
|     |        |     |       | w∗(0)γ−k | w∗(0),s | w∗(0)γ+k |        |     |     |     |     |     |     |     |
where
|     |     |     |     |     |     | (cid:0) | (w∗)⊤Σw∗ | (cid:1) |     | R.  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------- | -------- | ------- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | γ ∼ | N γ ,   |          |         | , γ | ∈   |     |     |     |     |
(cid:98)
(cid:112)π (cid:112)
Lemma C.4 in Appendix C shows that if s (0) > 0 and k (0) > (w∗)⊤Σw∗ · s (0),
|     |     |     |     |     |     |     | w∗  |     |     | w∗  |     | 2   |     | w∗  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
then (A.7) equals k w∗ (0)/2 and there are infinitely many rules that give such value. In particular,
a solution is given by any convex combination of the following rules:
|     |     |     |     |     |     |    | (cid:115) |     |     |     |    |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |
2·k (0)2
|     |     |     |     | d∗          |      |          |     | w∗      |            |     |     |     |     |       |
| --- | --- | --- | --- | ----------- | ---- | -------- | --- | ------- | ---------- | --- | --- | --- | --- | ----- |
|     |     |     |     | (γ          | ) := | Φγ      | /   |         | −(w∗)⊤Σw∗ |     |     |     |     | (A.8) |
|     |     |     |     | RT (cid:98) |      | (cid:98) | π   | ·s (0)2 |            |     |     |     |     |       |
w∗

|     |     |     |     |     |     | 0, | γ        | < −ρ∗, |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ------ | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |    | (cid:98) |        |     |     |     |     |     |     |
 
|     |     |     | d∗  | (γ              | ) := | γ + ρ    | ∗ −ρ∗ |     | ρ∗,          |     |     |     |     | (A.9) |
| --- | --- | --- | --- | --------------- | ---- | -------- | ----- | --- | ------------ | --- | --- | --- | --- | ----- |
|     |     |     |     | linear (cid:98) |      | (cid:98) | ,     | ≤   | γ (cid:98) ≤ |     |     |     |     |       |
|     |     |     |     |                 |      | 2 ρ      | ∗     |     |              |     |     |     |     |       |
 

|     |     |     |     |     |     | 1, | γ   | > ρ∗, |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
(cid:98)
28

|          | (cid:16) |         | (cid:17) |            |     |             |     |     |     |     |     |     |     |
| -------- | -------- | ------- | -------- | ---------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
| where ρ∗ | ∈ 0,     | k w∗(0) | is       | the unique |     | solution to |     |     |     |     |     |     |     |
s w∗(0)
|     |     |     |          |          |          |         | (cid:32) |     | (cid:33) |      |     |     |        |
| --- | --- | --- | -------- | -------- | -------- | ------- | -------- | --- | -------- | ---- | --- | --- | ------ |
|     |     |     | (cid:18) |          | (cid:19) |         |          | ρ∗  |          |      |     |     |        |
|     |     |     |          | s w∗ (0) |          | 1       |          |     |          |      |     |     |        |
|     |     |     |          |          |          | ρ∗ − +Φ | −        |     |          | = 0. |     |     | (A.10) |
(cid:112)
|     |     |     |     | 2·k | (0) | 2   |     | (w∗)⊤Σw∗ |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- |
w∗
Step 4 (Rules that solve the “Linear Embedding” minimax regret problem also solve the original
|     |     |     |     |     | (cid:112)π | (cid:112) |     |     | d⋆  |     |     |     |     |
| --- | --- | --- | --- | --- | ---------- | --------- | --- | --- | --- | --- | --- | --- | --- |
problem). If s (0) > 0, k (0) > (w∗)⊤Σw∗·s (0), and ∈ D solves the linear embedding
|          |      | w∗  |     | w∗  |     | 2         | w∗         |     |     |     |     |     |     |
| -------- | ---- | --- | --- | --- | --- | --------- | ---------- | --- | --- | --- | --- | --- | --- |
| problem, | then |     |     |     |     |           |            |     |     |     |     |     |     |
|          |      |     |     |     | ⋆   |           | ⋆          |     |     |     |     |     |     |
|          |      |     |     |     | d   | ◦w∗(Y) := | d ((w∗)⊤Y) |     | ∈ D |     |     |     |     |
n
| is MMR | optimal    | in     | the original |         | decision | problem         | (A.2). |      |     |             |     |                |     |
| ------ | ---------- | ------ | ------------ | ------- | -------- | --------------- | ------ | ---- | --- | ----------- | --- | -------------- | --- |
| This   | is because |        | Step 1       | implies | that     |                 |        |      |     |             |     |                |     |
|        |            |        |              |         |          | (cid:8) (cid:0) |        | 0}−E |     | ⋆ ((w∗)⊤Y)] |     | (cid:1)(cid:9) |     |
|        |            | (1/2)k | w∗ (0)       | = R     | ≤ sup    | U(θ)            | 1{U(θ) | ≥    |     | [d          |     |                |     |
m(θ)
θ∈Θ
| and | Step 2 | implies | that    |         |     |        |      |           |                |     |     |     |     |
| --- | ------ | ------- | ------- | ------- | --- | ------ | ---- | --------- | -------------- | --- | --- | --- | --- |
|     |        |         | (cid:8) | (cid:0) |     |        |      |           | (cid:1)(cid:9) |     |     |     |     |
|     |        | sup     | U(θ)    | 1{U(θ)  |     | ≥ 0}−E | [d ⋆ | ((w∗)⊤Y)] |                |     |     |     |     |
m(θ)
θ∈Θ
|     |     |        |      |          |     |                  |        |         |     |      |      |           |     |
| --- | --- | ------ | ----- | -------- | --- | ---------------- | ------ | ------- | --- | ---- | ---- | ---------- | --- |
|     |     |        |       |          |     |                  |        | (cid:0) |     |      |      | (cid:1)    |     |
|     |     | ≤ sup |       |          |     | sup              |        | U∗ 1{U∗ | ≥   | 0}−E | [d ⋆ | (γ )]      |     |
|     |     |        |       |          |     |                  |        |         |     |      | γ    | (cid:98)  |     |
|     |     | γ∈R    | U∗∈[s | w∗(0)γ−k |     | w∗(0),s w∗(0)γ+k | w∗(0)] |         |     |      |      |            |     |
k (0)
w∗
|     |     | =   |     | ,   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2
| where the | last | equality | follows |         | from   | Step 3. Consequently, |      |             |     |                |       |     |     |
| --------- | ---- | -------- | ------- | ------- | ------ | --------------------- | ---- | ----------- | --- | -------------- | ----- | --- | --- |
|           |      |          |         |         |        |                       |      |             |     |                | k (0) |     |     |
|           |      |          | (cid:8) | (cid:0) |        | 0}−E                  |      | ⋆ ((w∗)⊤Y)] |     | (cid:1)(cid:9) | w∗    |     |     |
|           |      |          | sup     | U(θ)    | 1{U(θ) | ≥                     | [d   |             |     | =              |       | .   |     |
|           |      |          |         |         |        |                       | m(θ) |             |     |                | 2     |     |     |
θ∈Θ
| Step | 5:       |     |         |      |     |             |       |         |     |       |     |     |     |
| ---- | -------- | --- | ------- | ---- | --- | ----------- | ----- | ------- | --- | ----- | --- | --- | --- |
|      | Finally, |     | we show | that | the | assumptions | of    | Theorem | 3   | imply |     |     |     |
|      |          |     |         |      |     | s           | (0) > | 0       |     |       |     |     |     |
w∗
and
|     |     |     |     |     |        | (cid:112) | (cid:112) |     |            |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --------- | --------- | --- | ---------- | --- | --- | --- | --- |
|     |     |     |     | k   | w∗ (0) | > π/2·    | (w∗)⊤Σw∗  |     | ·s w∗ (0). |     |     |     |     |
29

First, we show that s (0) > 0. The definitions of I(·) and k (·) imply
|     |     |     |     | w∗  |        |             |     |     | w∗         |     |     |     |
| --- | --- | --- | --- | --- | ------ | ----------- | --- | --- | ---------- | --- | --- | --- |
|     |     |     |     |     | I(µ) ≤ | k ((w∗)⊤µ), |     | for | all µ ∈ M. |     |     |     |
w∗
| As s | (0) is | a supergradient |      |          | of k (0), |       |     |              |     |       |      |     |
| ---- | ------ | --------------- | ---- | -------- | --------- | ----- | --- | ------------ | --- | ----- | ---- | --- |
| w∗   |        |                 |      |          | w∗        |       |     |              |     |       |      |     |
|      |        |                 |      | ((w∗)⊤µ) |           |       |     | (0)((w∗)⊤µ), |     |       |      |     |
|      |        |                 | k w∗ |          | ≤ k w∗    | (0)+s | w∗  |              | for | all µ | ∈ M. |     |
Step 1 showed that I(0) = k (0). Hence, combining the above equations yields
w∗
(0)(w∗)⊤µ,
|     |     |     |     | I(µ) | ≤ I(0)+s | w∗  |     |     | for all µ | ∈ M. |     | (A.11) |
| --- | --- | --- | --- | ---- | -------- | --- | --- | --- | --------- | ---- | --- | ------ |
Ifs (0) = 0, Equation(A.11)thenimpliesI(µ) ≤ I(0)forallµ ∈ M, contradictingtheassumption
w∗
| that there | exists | µ    | ∈ M   | such    | that I(µ)     | > I(0).   |           |          |         |     |     |     |
| ---------- | ------ | ---- | ----- | ------- | ------------- | --------- | --------- | -------- | ------- | --- | --- | --- |
| Second,    | since  | Step | 1     | showed  | that I(0)     | =         | k w∗ (0), | then     |         |     |     |     |
|            |        |      |       |         |               | (cid:112) | (cid:112) |          |         |     |     |     |
|            |        |      |       |         | k (0) >       | π/2·      |           | (w∗)⊤Σw∗ | ·s      | (0) |     |     |
|            |        |      |       |         | w∗            |           |           |          | w∗      |     |     |     |
| holds when | I(0)   | is   | large | enough, | in particular |           | whenever  |          |         |     |     |     |
|            |        |      |       |         |               | (cid:112) | (cid:112) |          |         |     |     |     |
|            |        |      |       |         | I(0) >        | π/2·      |           | (w∗)⊤Σw∗ | ·s (0). |     |     |     |
w∗
Conclusion:
Steps 1-5 imply there are infinitely many rules that solve the problem (A.2).
| A.3.2 | Proof | of  | Part | (ii) | of Theorem |     | 3   |     |     |     |     |     |
| ----- | ----- | --- | ---- | ---- | ---------- | --- | --- | --- | --- | --- | --- | --- |
Consider any decision rule d (·) that depends on the data only as nondecreasing function of w⊤Y
m
(for some w ̸= 0 that is not necessarily w∗) and such that d (·) ∈ {0,1} for all data realizations.
m
Then we must have d (w⊤Y) = 1 (cid:8) w⊤Y ≥ c (cid:9) for some −∞ ≤ c ≤ ∞. The worst-case expected
m
30

| regret of such | a   | rule satisfies |     |     |         |        |        |     |      |         |     |
| -------------- | --- | -------------- | --- | --- | ------- | ------ | ------ | --- | ---- | ------- | --- |
|                |     |                |     |     | (cid:0) |        |        |     |      | (cid:1) |     |
|                |     |                |     | sup | U(θ)    | 1{U(θ) | ≥ 0}−E |     | [d   | (Y)]    |     |
|                |     |                |     |     |         |        |        |     | m(θ) | m       |     |
θ∈Θ
|     |     |     |     |     |     | (cid:0) |        | 0}−E |     |         | (cid:1) |
| --- | --- | --- | --- | --- | --- | ------- | ------ | ---- | --- | ------- | ------- |
|     |     |     | ≥   | sup |     | U(θ)    | 1{U(θ) | ≥    |     | [d (Y)] |         |
|     |     |     |     |     |     |         |        |      |     | m(θ) m  |         |
θ∈Θ:m(θ)=0
|     |     |     |     |         | (cid:8) |     |               |     |     |          | (cid:9) |
| --- | --- | --- | --- | ------- | ------- | --- | ------------- | --- | --- | -------- | ------- |
|     |     |     | =   | max     | −I(0)E  | [d  | (Y)],I(0)(1−E |     |     | [d (Y)]) |         |
|     |     |     |     |         |         | 0   | m             |     |     | 0 m      |         |
|     |     |     | ≥   | I(0)/2, |         |     |               |     |     |          |         |
where we used that I(0) = −I(0) by centrosymmetry, and the last inequality is strict unless c = 0.
As I(0)/2 is the MMR value of the problem, d∗ (·) cannot be MMR optimal if c ̸= 0. For w = w∗,
m
substantial additional algebra that we relegate to Lemma C.8 extends the result to c = 0 (by
(w∗)⊤Y
| showing that | a   | first-order | condition |     | cannot  | hold | at  |     | =   | 0). |     |
| ------------ | --- | ----------- | --------- | --- | ------- | ---- | --- | --- | --- | --- | --- |
| A.3.3 Proof  |     | of Part     | (iii)     | of  | Theorem | 3    |     |     |     |     |     |
The preceding argument established the claim for rules of form 1{w⊤Y ≥ c}, where c ̸= 0. It
1{w⊤Y
remains to consider symmetric threshold rules ≥ 0}. To this end, bound the worst-case
| expected regret |     | of such | rules | as follows: |     |      |     |        |     |         |     |
| --------------- | --- | ------- | ----- | ----------- | --- | ---- | --- | ------ | --- | ------- | --- |
|                 |     |         |       | (cid:0)     |     | 0}−E |     | [1{w⊤Y |     | (cid:1) |     |
|                 |     | supU(θ) |       | 1{U(θ)      | ≥   |      |     |        | ≥   | 0}]     |     |
m(θ)
θ∈Θ
|     |     |     |     |     |     |      | (cid:0) |     |      |        | (cid:1) |
| --- | --- | --- | --- | --- | --- | ---- | ------- | --- | ---- | ------ | ------- |
|     |     | ≥   |     | sup |     | U(θ) | 1{U(θ)  | ≥   | 0}−E | [1{w⊤Y | ≥ 0}]   |
µ
θ∈Θ,m(θ)=µ,U(θ)≥0,µ∈M
|     |     |     |     |      | (cid:0) |        |     |       | (cid:1) |     |     |
| --- | --- | --- | --- | ---- | ------- | ------ | --- | ----- | ------- | --- | --- |
|     |     | =   | sup | I(µ) | 1−E     | [1{w⊤Y |     | ≥ 0}] |         |     |     |
µ
µ∈M,I(µ)>0
|     |     |     |     |     | (cid:18) |     | (cid:19) |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | -------- | --- | --- | --- | --- |
w⊤µ
|     |     | =   | sup | I(µ)Φ | −√  |     |     |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
w⊤Σw
µ∈M,I(µ)>0
|     |     | :=  | sup | g   | (µ). |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
w
µ∈M,I(µ)>0
Note that g (0) = I(0)/2 is the MMR value of the problem, implying that µ = 0 attains this
w
value under any symmetric threshold rule. For such a rule to be MMR optimal, µ = 0 must then
be a local constrained maximum point of g (µ). Because M contains an open set including 0 by
w
Definition 2 and Assumption 1 and since we assumed differentiability of I(µ) at 0, this requires a
31

| first-order | condition |     |     |     |        |     |      |          |     |     |        |        |     |        |
| ----------- | --------- | --- | --- | --- | ------ | --- | ---- | -------- | --- | --- | ------ | ------ | --- | ------ |
|             |           | ∂g  | (µ) |     | 1∂I(0) |     | w    |          |     |     |        |        |     |        |
|             |           |     | w   |     |        |     |      | j        |     |     |        |        |     |        |
|             |           |     | |   | =   |        | −   | √    | I(0)ϕ(0) |     | =   | 0, j = | 1...n. |     | (A.12) |
|             |           | ∂µ  | µ=0 |     | 2 ∂µ   |     |      |          |     |     |        |        |     |        |
|             |           |     | j   |     |        | j   | w⊤Σw |          |     |     |        |        |     |        |
To simplify expressions, change co-ordinates (if necessary) so that w∗ = (1,0,...,0)⊤. Because w∗
∂I(0)
must fulfil (A.12), we have that = 0 for j = 2,...,n. But this, in turn, means that (A.12)
∂µj
requires w = ... = w = 0. Next, noting that w in a symmetric threshold rule is determined
|     | 2   |     | n   |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
only up to scale, we restrict attention to w ∈ {−1,0,1}. But if w∗ = (1,0,...,0) solves (A.12) for
1
−w∗
j = 1, then cannot solve it because the sign change does not affect the denominator dividing
w . Finally, w = 0, i.e. never adopting treatment, is excluded by part (ii) (it is the same as setting
1
c = ∞ there) and is also easily seen directly to not be MMR optimal.
| A.4 | Proof | of Theorem |     |     | 4   |     |     |     |     |     |     |     |     |     |
| --- | ----- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
˜
Step 1: If F ◦w∗ ∈ D is MMR optimal, then V(d∗ ◦w∗) ⊆ V(F ◦w∗).
|     |     |     | n   |     |     |     |     | linear |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
˜
To see this, pick any F ◦w∗ ∈ D that is MMR optimal. Then we can write
n
|     |     |     |     |     | F ◦w∗(Y) | =   | F((w∗)⊤Y) |     | =   | F(γ), |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --------- | --- | --- | ----- | --- | --- | --- | --- |
(cid:98)
where F ∈ F is a symmetric and unimodal c.d.f (thus weakly increasing as well), γ := (w∗)⊤Y ∼
(cid:98)
N(γ,σ2), with γ ∈ Γ defined in Step 2 of the proof for Theorem 3(i), and σ2 = (w∗)⊤Σw∗. The
w∗
| worst-case | expected | regret  | of  | rule | F ◦w∗ | is          |     |         |     |     |         |     |            |     |
| ---------- | -------- | ------- | --- | ---- | ----- | ----------- | --- | ------- | --- | --- | ------- | --- | ---------- | --- |
|            |          | (cid:0) |     | 0}−E |       | [F((w∗)⊤Y)] |     | (cid:1) |     |     | (γ)(1−E |     |            |     |
|            | supU(θ)  | 1{U(θ)  | ≥   |      |       |             |     | =       | sup |     | k w∗    |     | [F(γ)]),   |     |
|            |          |         |     |      | m(θ)  |             |     |         |     |     |         |     | γ (cid:98) |     |
θ∈Θ
|     |     |     |     |     |     |     |     |         | γ∈Γ w∗:k | w∗(γ)>0 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------- | -------- | ------- | --- | --- | --- | --- |
|     | ∗   |     |     |     |     |     |     | (γ)(1−E |          |         |     |     |     |     |
where k is defined in (A.5). Letting g (γ) := k [F(γ)]). Since γ ∼ N(γ,σ2), we may
|         | w         |        |             |     |     | F      | w∗  |     |     | γ (cid:98) |     | (cid:98) |     |     |
| ------- | --------- | ------ | ----------- | --- | --- | ------ | --- | --- | --- | ---------- | --- | -------- | --- | --- |
| further | calculate | (using | integration |     | by  | parts) |     |     |     |            |     |          |     |     |
(cid:90)
s−γ
E
|     |     |     | [F(γ)] | =        | F(s)dΦ(  |          |        | )   |          |          |          |     |     |     |
| --- | --- | --- | ------ | -------- | -------- | -------- | ------ | --- | -------- | -------- | -------- | --- | --- | --- |
|     |     |     | γ      | (cid:98) |          |          | σ      |     |          |          |          |     |     |     |
|     |     |     |        |          | (cid:18) | (cid:19) |        |     |          | (cid:18) | (cid:19) |     |     |     |
|     |     |     |        |          | s−γ      |          |        |     | (cid:90) | s−γ      |          |     |     |     |
|     |     |     |        | =        | Φ        |          | F(s)|∞ |     | − Φ      |          | dF(s)    |     |     |     |
−∞
|     |     |     |     |     |          | σ        |     |          |     | σ   |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | (cid:90) | (cid:18) |     | (cid:19) |     |     |     |     |     |     |
s−γ
|     |     |     |     | =   | 1−  | Φ   |     | dF(s). |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
σ
32

|     |     |     |     | (cid:82) | Φ(s−γ)dF(s). |     |     |     |     |     |     |     |     | R;  |
| --- | --- | --- | --- | -------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Therefore, g (γ) = k (γ) Note that F(−x) = 1 − F(x) for all x ∈ hence,
|     |     | F   | w∗  |     | σ   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:82)
Φ(s)dF(s) = 1 and therefore g (0) = k w∗(0). By Step 1 for the proof of Theorem 3(i), k w∗(0) is
F
| σ   |     | 2   |     |     |     |     | 2   |     |     |     |     |     |     | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the MMR value of the problem. MMR optimality of F ◦w∗ implies
|     |     |     |     |     |     | 0 ∈ | arg | sup |     | g (γ). |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- |
F
|     |     |     |     |     |     |     | γ∈Γ | w∗,k w∗(γ)>0 |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- |
By Lemma C.3, 0 is an interior point of {γ ∈ R : k (γ) > 0,γ ∈ Γ }. Thus, let ∂g (0) denote
|     |     |     |     |     |     |     |     |     | w∗  |     |     | w∗  | F   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.19
the generalized gradient of g (·) at Then 0 ∈ ∂g (0) is necessary for optimality. To show that
|           |         |     |             | F   |          |     |      |     | F     |                   |     |     |     |     |
| --------- | ------- | --- | ----------- | --- | -------- | --- | ---- | --- | ----- | ----------------- | --- | --- | --- | --- |
| it fails, | compute | the | generalized |     | gradient |     | as20 |     |       |                   |     |     |     |     |
|           |         |     |             |     | (cid:90) |     |      |     |       | (cid:90)          |     |     |     |     |
|           |         |     |             |     |          | s   |      |     | k (0) | (cid:16)s(cid:17) |     |     |     |     |
w∗
|     |     |     |     | s˜ w∗ | (0) | Φ(  | )dF(s)− |     |     | ϕ   | dF(s) |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | ------- | --- | --- | --- | ----- | --- | --- | --- |
|     |     |     |     |       |     | σ   |         |     | σ   |     | σ     |     |     |     |
(cid:90)
|     |     |     |     | s˜ w∗ | (0) | k w∗ | (0) | (cid:16)s(cid:17) |        |     |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | ---- | --- | ----------------- | ------ | --- | --- | --- | --- | --- |
|     |     |     |     | =     |     | −    |     | ϕ                 | dF(s), |     |     |     |     |     |
|     |     |     |     |       | 2   | σ    |     |                   | σ      |     |     |     |     |     |
where s˜ w∗ (0) is a supergradient of k w∗ (γ) at γ = 0. Therefore, we conclude
s˜ (0) k (0) (cid:90) (cid:16)s(cid:17) (cid:90) (cid:16)s(cid:17) s˜ (0)σ
|     |     | w∗  |     | w∗  |     |     |       |     |      |     |       | w∗     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | ---- | --- | ----- | ------ | --- | --- |
|     |     |     | −   |     |     | ϕ   | dF(s) | =   | 0 ⇐⇒ | ϕ   | dF(s) | =      |     |     |
|     |     |     | 2   | σ   |     | σ   |       |     |      | σ   |       | 2k (0) |     |     |
w∗
| for some | s˜ w∗ | (0) > | 0.  |     |     |     |     |     |     |     |     |     |     |     |
| -------- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Next, d∗ ∈ F can be verified to solve the linear embedding problem (A.7) (Lemma C.4). In
linear
|     |     |     | g(1) |     |     |     |     |     |     |     |     |     |     | k w∗(0) |
| --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- |
particular, evaluating (γ) at γ = 0, where g (γ) is defined in Lemma C.7 with k =
|        |             |     |          | linear            |     |     |     | linear      |                   |     |     |      |     | s w∗(0) |
| ------ | ----------- | --- | -------- | ----------------- | --- | --- | --- | ----------- | ----------------- | --- | --- | ---- | --- | ------- |
| and σ2 | = (w∗)⊤Σw∗, |     | one      | finds             |     |     |     |             |                   |     |     |      |     |         |
|        |             |     | (cid:90) | (cid:16)s(cid:17) |     |     |     | (cid:90) ρ∗ | (cid:16)s(cid:17) | 1   | s   | (0)σ |     |         |
w∗
|     |     |     |     | ϕ   | d(d∗ |     | (s)) = |     | ϕ   | ds  | =   | ,   |     | (A.13) |
| --- | --- | --- | --- | --- | ---- | --- | ------ | --- | --- | --- | --- | --- | --- | ------ |
linear
|       |       |     |        |         | σ             |     |     |      | σ   | 2ρ∗       | 2k  | (0) |     |     |
| ----- | ----- | --- | ------ | ------- | ------------- | --- | --- | ---- | --- | --------- | --- | --- | --- | --- |
|       |       |     |        |         |               |     |     | −ρ∗  |     |           |     | w∗  |     |     |
| where | s (0) | > 0 | is the | largest | supergradient |     |     | of k | (γ) | at γ = 0. |     |     |     |     |
|       | w∗    |     |        |         |               |     |     | w∗   |     |           |     |     |     |     |
Since f is symmetric around 0, V(F ◦w∗) is as well. Write V(F ◦w∗) := (−a ,a ) for some a
|     |     |     |     |     |     |     |     |     |     |     |     | F   | F   | F   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and V(d∗ ◦w∗) := (−ρ∗,ρ∗). Suppose by contradiction that V(d∗ ◦w∗) ⊈ V(F ◦w∗). Then
|     | linear |     |     |     |     |     |     |     |     |     | linear |     |     |     |
| --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
19The generalized gradient of g : R → R at x equals ∂g(x) := {ξ ∈ R : limsup f(y+tv)−f(y) ≥ ξv,∀v ∈ R}.
|            |        |     |      |     |     |     |     |     |     |     | y→x,t↓0 | t   |     |     |
| ---------- | ------ | --- | ---- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- |
| See Clarke | (1990, | p.  | 27). |     |     |     |     |     |     |     |         |     |     |     |
20We can verify, following the same steps in the proof for Lemma C.8, that conditions of Proposition 2.3.13 in
| Clarke | (1990) are | satisfied, |     | so that | the chain | rule | can | be applied. |     |     |     |     |     |     |
| ------ | ---------- | ---------- | --- | ------- | --------- | ---- | --- | ----------- | --- | --- | --- | --- | --- | --- |
33

a < ρ∗, but that would imply
F
(cid:90) s (cid:90) aF s s (0)σ s˜ (0)σ
w∗ w∗
ϕ( )dF(s) = ϕ( )dF(s) > ≥ ,
σ σ 2k (0) 2k (0)
−aF w∗ w∗
where the first inequality follows by the assumption that dF(x) = 0 for all x ∈/ (−a ,a ) and F(x)
F F
is symmetric and unimodal, and the second inequality follows as s (0) is the largest supergradient
w∗
of k (0). Thus, 0 ∈/ ∂g (0), a contradiction.
w∗ F
Step 2: Next, V(d∗ ◦w∗) = V(F ◦w∗) if and only if F = d∗ . The “if” direction is obvious.
linear linear
To see “only if,” suppose by contradiction that there exists some F ˜ ∈ F not equal to d∗ but such
linear
that V(d∗ ◦w∗) = V(F ◦w∗) and F ˜ ◦w∗ is MMR optimal. Then
linear
(cid:90) (cid:16)s(cid:17) (cid:90) ρ∗ (cid:16)s(cid:17) (cid:90) ρ∗ (cid:16)s(cid:17) 1 s (0)σ s˜ (0)σ
˜ ˜ w∗ w∗
ϕ dF(s) = ϕ dF(s) > ϕ ds = ≥ ,
σ σ σ 2ρ∗ 2k (0) 2k (0)
−ρ∗ −ρ∗ w∗ w∗
where the first step uses V(d∗ ◦ w∗) = V(F ◦ w∗), the second one that F ˜ is symmetric and
linear
unimodal, the third one uses (A.13), and the last one that s (0) is the largest supergradient of
w∗
k (0). Thus, F ˜ ◦w∗ cannot be MMR optimal, a contradiction.
w∗
A.5 Proof of Theorem 5: General Theorem on Admissibility.
In this section, we prove a general theorem regarding the admissibility of treatment choice rules in
partially identified models. Let θ ∈ Θ, U(·) and m(·) be defined as in Section 2. We observe a
random vector Y ∈ Y ⊆ Rn that follows a distribution P , a member of the class of distributions
m(θ)
(cid:8) (cid:9)
P := P : θ ∈ Θ (A.14)
m(θ)
defined over the common sample space Y (endowed with a σ-algebra A).
Theorem 5. Consider a treatment choice problem with payoff function (2.1) and a class of statistical
models (A.14) that exhibit nontrivial partial identification in the sense of Definition 2. In addition,
suppose the following two conditions hold true:
(cid:8) (cid:9)
A1 The family of distributions P := P ,θ ∈ m−1(S) is bounded complete, i.e., for all
S m(θ)
bounded functions f : Rn → R, E [f(Y)] = 0 for all θ ∈ m−1(S) implies f(y) = 0,
m(θ)
a.e. P .21
S
21A statement is said to hold a.e. P if it holds except on a set N with P(N)=0 for all P ∈P.
34

A2 For any set E ∈ A, P(E) = 0 for all P ∈ P implies P(E) = 0 for all P ∈ P \P .
|       |                |      |     |     |                          |     | S   |     |     | S   |     |
| ----- | -------------- | ---- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | --- |
| Then, | every decision | rule | d   | ∈ D | is (welfare-)admissible. |     |     |     |     |     |     |
n
Proof. Suppose by contradiction that some rule d is dominated. Then there exists d′ such that
|         |             |          |            | U(θ)E |      | [d′(Y)]  | U(θ)E |      |        |     |        |
| ------- | ----------- | -------- | ---------- | ----- | ---- | -------- | ----- | ---- | ------ | --- | ------ |
|         |             |          |            |       |      |          | ≥     |      | [d(Y)] |     | (A.15) |
|         |             |          |            |       | m(θ) |          |       | m(θ) |        |     |        |
| for all | θ ∈ Θ, with | a strict | inequality |       |      | for some | θ.    |      |        |     |        |
Step 1: We first show that (A.15) must hold with equality for any θ ∈ m−1(S). Suppose not,
|            |        | θ∗    | m−1(S) |        |       |         |          |       |         |     |     |
| ---------- | ------ | ----- | ------ | ------ | ----- | ------- | -------- | ----- | ------- | --- | --- |
| then there | exists | ∈     |        | such   | that  |         |          |       |         |     |     |
|            |        |       |        | U(θ∗)E |       | [d′(Y)] | > U(θ∗)E |       | [d(Y)], |     |     |
|            |        |       |        |        | m(θ∗) |         |          | m(θ∗) |         |     |     |
|            |        | U(θ∗) |        |        |       |         |          |       | U(θ∗)   |     |     |
which implies that ̸= 0. Without loss of generality, assume > 0. Then
|     |     |     |     |     | E     | [d′(Y)] | > E   | [d(Y)]. |     |     | (A.16) |
| --- | --- | --- | --- | --- | ----- | ------- | ----- | ------- | --- | --- | ------ |
|     |     |     |     |     | m(θ∗) |         | m(θ∗) |         |     |     |        |
Define µ∗ := m(θ∗). Since µ∗ ∈ S, there must exist some θ ∈ Θ, such that m(θ ) = µ∗ = m(θ∗)
|         |                   |     |     |        |         |     |     | µ∗  |     | µ∗  |     |
| ------- | ----------------- | --- | --- | ------ | ------- | --- | --- | --- | --- | --- | --- |
| and U(θ | ) < 0. Therefore, |     |     | (A.16) | implies |     |     |     |     |     |     |
µ∗
|               |         |     |          |       | )E   |         |         | )E   |         |     |     |
| ------------- | ------- | --- | -------- | ----- | ---- | ------- | ------- | ---- | ------- | --- | --- |
|               |         |     | U(θ      |       |      | [d′(Y)] | < U(θ   |      | [d(Y)], |     |     |
|               |         |     |          | µ∗    | m(θ  | µ∗)     | µ∗      | m(θ  | µ∗)     |     |     |
| contradicting | (A.15). | We  | conclude |       | that |         |         |      |         |     |     |
|               |         |     |          | U(θ)E |      | [d′(Y)] | = U(θ)E |      | [d(Y)]  |     |     |
|               |         |     |          |       | m(θ) |         |         | m(θ) |         |     |     |
m−1(S).
| for any | θ ∈ |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Step 2: We next show that for any µ ∈ S, E [d′(Y)−d(Y)] = 0. Because of nontrivial partial
µ
identification, for any µ ∈ S there exists θ such that m(θ ) = µ and U(θ ) ̸= 0. Step 1 then
|           |              |             |      |        |          | µ       |          |         | µ   | µ   |     |
| --------- | ------------ | ----------- | ---- | ------ | -------- | ------- | -------- | ------- | --- | --- | --- |
| implies   | that for any | µ           | ∈ S, |        |          |         |          |         |     |     |     |
|           |              |             |      | U(θ    | )E       | [d′(Y)] | = U(θ )E | [d(Y)]. |     |     |     |
|           |              |             |      |        | µ        | µ       | µ        | µ       |     |     |     |
| Since U(θ | ) ̸= 0,      | the desired |      | result | follows. |         |          |         |     |     |     |
µ
Step 3: The conclusion from step 2 implies that E [d′(Y)−d(Y)] = 0 for any θ ∈ m−1(S).
m(θ)
35

| Consider | now the family | of  | distributions |     |         |            |
| -------- | -------------- | --- | ------------- | --- | ------- | ---------- |
|          |                |     |               |     | (cid:8) | (cid:9)    |
|          |                |     | Y             | ∼ P | = P ,θ  | ∈ m−1(S) , |
|          |                |     |               | S   | m(θ)    |            |
which is bounded complete under A1. Let E := {y ∈ Y : d′(y)−d(y) ̸= 0}. The definition of
bounded completeness implies that P(E) = 0 for all P ∈ P . It follows by A2 that P(E) = 0 for
S
| all P ∈ | P \P . Therefore, |     | P(E) = | 0 for all | P ∈ P. |     |
| ------- | ----------------- | --- | ------ | --------- | ------ | --- |
S
| Conclusion: |     |     | E   |     | E   |     |
| ----------- | --- | --- | --- | --- | --- | --- |
We find that [d′(Y)] = [d(Y)] for all θ ∈ Θ. This means that d′ cannot
|            |                     |     | m(θ) |     | m(θ) |     |
| ---------- | ------------------- | --- | ---- | --- | ---- | --- |
| dominate   | d. A contradiction. |     |      |     |      |     |
| B Profiled | Risk                |     |      |     |      |     |
Given the findings in Section 3, in this section, we show that profiling out some parameters of
expected welfare or regret may yield interesting insights. We illustrate this idea by exploring a
profiled expected regret criterion. Beyond allowing to better visualize risk profiles of decision rules,
there are several additional values the profiling approach can provide in our problem. First, as we
have shown in Figure 2, two MMR optimal rules may display drastically different regret profiles.
In fact, as we show in Proposition 2, one dominates the other in terms of profiled regret for many
parameter values. Therefore, the notion of profiled risk may help decision makers better distinguish
two rules that cannot otherwise be ranked according to the MMR criterion alone. Second, as we will
showbelow, theprofiledapproachmayrendersomerules, e.g., theno-dataruled , inadmissible
coin-flip
(in a redefined sense, and see Proposition 3 for a general result).22 While we could profile out any
indices.23
known function h(m(θ)), we simplify exposition by restricting attention to linear Thus,
| for a vector | w ∈ Rn\{0}, | let |     |         |          |           |
| ------------ | ----------- | --- | --- | ------- | -------- | --------- |
|              |             |     |     | (cid:8) | R w⊤m(θ) | (cid:9)   |
|              |             |     | Γ   | := γ ∈  | :        | = γ,θ ∈ Θ |
w
22Although d may also be ruled out by the MMR criterion, being inadmissible is a stronger statement than
coin-flip
not being MMR optimal. For example, it would be unclear whether d can be optimal for a decision maker
coin-flip
with a robust Bayes criterion for a class of priors advocated by Giacomini and Kitagawa (2021). As a Bayes rule
with respect to our profiled risk may be viewed as a robust Bayes criterion under some conditions, d being
coin-flip
inadmissible under the profiled risk criterion implies that it also cannot be Robust Bayes optimal for a large class of
priors in Giacomini and Kitagawa (2021)’s framework (see Remark 7 below for related discussions).
23Alternatively, one may take h(·) as an identity function to profile out with respect to the entire reduced form
| parameter | m(θ). |     |     |     |     |     |
| --------- | ----- | --- | --- | --- | --- | --- |
36

be the image of the transformation θ (cid:55)→ w⊤m(θ). Then the worst-case expected regret of a rule d
| can be expressed |     | as  |           |     |       |              |     |        |          |     |     |
| ---------------- | --- | --- | --------- | --- | ----- | ------------ | --- | ------ | -------- | --- | --- |
|                  |     |     |           |     |       | (cid:32)     |     |        | (cid:33) |     |     |
|                  |     |     | supR(d,θ) |     | = sup |              | sup | R(d,θ) | .        |     |     |
|                  |     |     | θ∈Θ       |     | γ∈Γw  | θ∈Θ:w⊤m(θ)=γ |     |        |          |     |     |
That is, we split (3.5) into an inner optimization problem with fixed level set {w⊤m(θ) = γ} and an
outer optimization over γ. The value function of the inner problem may be of interest, thus define:
Definition 5 (w-Profiled Regret). The w-profiled regret function R : D ×Γ → R is given by
|     |     |         |     |     |          |         |     |      | w      | n w     |       |
| --- | --- | ------- | --- | --- | -------- | ------- | --- | ---- | ------ | ------- | ----- |
|     |     |         |     |     |          | (cid:0) |     | 0}−E |        | (cid:1) |       |
|     |     | R (d,γ) | :=  |     | sup U(θ) | 1{U(θ)  |     | ≥    | [d(Y)] | ,       | (B.1) |
|     |     | w       |     |     |          |         |     |      | m(θ)   |         |       |
θ∈Θ:w⊤m(θ)=γ
| where Y | ∼ N(m(θ),Σ). |     |     |     |     |     |     |     |     |     |     |
| ------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
InproblemswhereMMRoptimalrulesdependonthedataonlythroughsomelinearcombination
(w∗)⊤Y,itseemsreasonabletosetwequaltow∗. However,therecouldbeothervectorswofinterest.
For example, when extrapolating local average treatment effects in Section 4.1, Theorem 3 does not
apply and there are multiple reasonable alternatives for parameters to be profiled out. One may
use
(cid:112)
|          |        |                 |     | w =  | (1,−β )⊤/ | (1,−β  | )Σ(1,−β |     | )⊤  |     |     |
| -------- | ------ | --------------- | --- | ---- | --------- | ------ | ------- | --- | --- | --- | --- |
|          |        |                 |     |      | 0         |        | 0       |     | 0   |     |     |
| for some | β ∈ R. | For motivation, |     | note | that the  | square | of      |     |     |     |     |
0
(cid:112)
|     |     |     | (m  | (θ)−β | m (θ))/ | (1,−β |     | )Σ(1,−β | )⊤  |     |     |
| --- | --- | --- | --- | ----- | ------- | ----- | --- | ------- | --- | --- | --- |
|     |     |     |     | 1     | 0 2     |       |     | 0       | 0   |     |     |
can be viewed as the population Anderson and Rubin (1949) statistic for the null hypothesis of
the local average treat effect equal to β . Thus, the profiled regret function reports the worst-case
0
regret as one keeps constant the population analog of that statistic. One may also profile out the
intention-to-treat effect m (θ), the local average treatment effect m (θ)/m (θ), or even the entire
|     |     |     | 1   |     |     |     |     |     | 1   | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
reduced-form parameter vector (m (θ),m (θ))⊤. In this paper, we do not argue for one specific
|     |     |     |     | 1   | 2   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
criterion for profiling out, but believe researchers should have the freedom to choose the device
| judiciously | depending | on  | the specific |     | contexts | of their | problems. |     |     |     |     |
| ----------- | --------- | --- | ------------ | --- | -------- | -------- | --------- | --- | --- | --- | --- |
Remark 6 (Not all decision rules are admissible with respect to w-profiled regret). One could say
that a decision rule d is w-profiled regret admissible if there is no other rule d′ for which
(d′,γ)
|     |     |     |     |     | R   | ≤ R | (d,γ) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
|     |     |     |     |     | w   |     | w     |     |     |     |     |
37

for every γ ∈ Γ , with strict inequality for some γ ∈ Γ . Even if Theorem 1 applies, a decision rule
|     |     | w   |     |     |     |     | w   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
can fail to be w-profiled regret admissible for some w. Indeed, the no-data rule d (Y) = 1/2 is
coin-flip
w∗-profiled regret dominated by any MMR optimal rule in our running example.24 Moreover, the
|     |     |     |     |     |     |     |     | d∗  | w∗-profiled |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- |
following proposition shows that, in the running example, indeed regret dominates
linear
d∗ for a large range of parameter values, including those used in Figure 2. Let ϕ(·) denote the
RT
p.d.f. of a standard normal random variable, and let 0 < ρ∗ ≤ C∥x −x ∥ be the threshold after
1 0
which d∗ implements the policy with probability one. Let γ be the effect of the policy of interest
linear
in the nearest neighbor to Country 0 (which, by assumption, we have set to be Country 1). Let
R w∗ (d,γ) be the profiled-regret associated to the nearest-neighbor weights; that is, the largest value
| of  | expected | regret | fo decision | rule | d for | a fixed value | of γ. |     |     |     |
| --- | -------- | ------ | ----------- | ---- | ----- | ------------- | ----- | --- | --- | --- |
(cid:112)πσ
| Proposition |     | 2. Suppose | C∥x | −x        | ∥ > | .   |     |     |     |     |
| ----------- | --- | ---------- | --- | --------- | --- | --- | --- | --- | --- | --- |
|             |     |            |     | 1         | 0   | 2 1 |     |     |     |     |
|             |     | (cid:18)   |     | (cid:19)3 |     |     |     |     |     |     |
(cid:16) (cid:17)
(i) If ϕ ρ∗ C∥√x1−x0∥ ≤ ϕ(0), then R (d∗ ,γ) ≤ R (d∗ ,γ) for all γ with the inequality
|     |     |     |      |     |     | w∗  |        | w∗  |     |     |
| --- | --- | --- | ---- | --- | --- | --- | ------ | --- | --- | --- |
|     |     | σ1  | π σ1 |     |     |     | linear | RT  |     |     |
2
|     | strict | for γ ̸=                   | 0.  |           |     |     |     |     |     |     |
| --- | ------ | -------------------------- | --- | --------- | --- | --- | --- | --- | --- | --- |
|     |        | (cid:16) (cid:17) (cid:18) |     | (cid:19)3 |     |     |     |     |     |     |
|     |        | ρ∗ C∥√x1−x0∥               |     |           |     |     |     |     |     |     |
(ii) If ϕ > ϕ(0), then R (d∗ ,γ) < R (d∗ ,γ) for all |γ| > γ, where γ > 0
|     |     | σ1  |     |     |     | w∗ linear |     | w∗ RT |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | ----- | --- | --- |
π σ1
2
|     |     |           |       |           |    |     |          |                    |          |     |
| --- | --- | --------- | ----- | --------- | --- | --- | --------- | ------------------ | -------- | --- |
|     |     |           |       |           |     |     | (cid:82)1 | (cid:16) 2ρ∗x−ρ∗−γ | (cid:17) |     |
|     | is  | unique in | (0,∞) | such that | Φ− | γ   | =         | Φ                  | dx.      |     |

|     |     |     |     |     |     | C∥√x1−x0∥ | 0   | σ   |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- |
π
2
| Proof. | See | Online | Appendix | C.4. |     |     |     |     |     |     |
| ------ | --- | ------ | -------- | ---- | --- | --- | --- | --- | --- | --- |
Part i) of Proposition 2 gives conditions on the Lipschitz constant (C), the variance of the
estimated effect in Country 1 (σ2), and the difference between the covariates between Countries
1
|     |     |     |     |     | d∗  | w∗-profiled |     |     | d∗  |     |
| --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- |
1 and 0 (∥x − x ∥) under which regret dominates . Part ii) of Proposition
|     |     | 1 0 |     |     | linear |     |     |     | RT  |     |
| --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
2 shows that for those parameter configurations for which we cannot establish w∗-profiled regret
dominance (which we later show can only happen when C∥x −x ∥ ↓ σ ), the decision rule d∗
|     |     |     |     |     |     |     |     | 1 0 | 1   | linear |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
still has smaller w∗-profiled regrets than d∗ for all |γ| large enough. Therefore, our new result
RT
shows there is a strong sense that d∗ performs better than d∗ under the w∗-profiled regret
|     |     |     |     |     | linear |     |     | RT  |     |     |
| --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
criterion, despite the fact that both of them are equivalent under the standard minimax regret
criterion. Finally, we also argue that Proposition 2 will continue to hold (with suitably redefined
parameter values) in a model as general as those studied in Theorem 3, as long as the upper and
24Simple algebra shows that that the profiled regret of d is minimized at γ =0, where it coincides with the
coin-flip
(cid:112)
maximized regret of any MMR optimal rule. This dominance can also be verified if C∥x −x ∥ ≤ π/2·σ . See
|     |     |     |     |     |     |     |     |     | 1 0 | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Figure 2.
38

lower bounds of the identified set of U(θ) given γ ∈ Γ = (cid:8) γ ∈ R|(w∗)⊤m(θ) = γ,θ ∈ Θ (cid:9) are affine
w∗
with the same positive gradients. Under some conditions, a sufficient condition for this to happen
is for γ to be unbounded.
Below, we also present a general result on the profiled-regret inadmissibility of d in a large
coin-flip
class of general models when we profile out with respect to the reduced-form parameter m(θ).25
Just as before, let I(µ) and I(µ) be the upper and lower bounds of the identified set for the welfare
contrast given the reduced-form parameter µ.
Proposition 3. In the setup of Section 3.3, let the profiled regret (with respect to the reduced-form
parameter µ ∈ M) of a rule d be
R (d,µ) := sup R(d,θ).
r
θ∈Θ,m(θ)=µ
(cid:8) (cid:9)
Suppose all conditions of Theorem 3 hold true, and I(0) ≤ max I(µ),−I(µ) for all µ ∈ M with
the inequality strict for some µ ∈ M. Then, d is dominated in terms of R (d,µ).
coin-flip r
Proof. See Online Appendix C.5.
One important remark about Proposition 3 is that, while it is possible to rule out d using
coin-flip
the minimax-regret criterion, such a rule could still be optimal under some other criteria such as
Robust Bayes (for some class of priors). An implication of Proposition 3 is that d could never
coin-flip
be Robust Bayes optimal for a class of priors where i) the prior over the reduced-form parameter is
fixed, and ii) the priors of the partially identified parameters are arbitrary.
Remark 7 (Bayes rules with respect to w-profiled regret are Π∗-minimax under some conditions).
Consider any decision rule that minimizes
(cid:90)
inf R (d,γ)dπ∗(γ), (B.2)
w
d∈Dn
Γw
theweightedaverageofw-profiledregretforsomepriorπ∗ overΓ . Ifπ∗ hasfullsupportandprofiled
w
regret is continuous in γ (for any d), then any solution to (B.2) is w-profiled-regret admissible; see
Ferguson (1967, Theorem 3, Section 2, p. 62) and Berger (1985, Theorem 9, Section 4, p. 254).
We next provide sufficient conditions under which decision rules that solve (B.2) can be
interpreted as Π∗-minimax decision rules in the sense of Berger (1985, Definition 13, p. 216),
25We thank a referee for suggesting this result.
39

where Π∗ is a class of priors over Θ.26 Let D denote the class of decision rules that depend on the
w
data only through w⊤Y ∼ N(w⊤m(θ),w⊤Σw). Consider the Π∗-minimax problem
|     |     |     |     |     |      | (cid:18) | (cid:90)    |     | (cid:19) |     |       |
| --- | --- | --- | --- | --- | ---- | -------- | ----------- | --- | -------- | --- | ----- |
|     |     |     |     |     | inf  | sup      | R(d,θ)dπ(θ) |     | .        |     | (B.3) |
|     |     |     |     |     | d∈Dw | π∈Π∗     | Θ           |     |          |     |       |
Let Π∗ collect all priors over Θ for which w⊤m(θ) ∼ π∗, where π∗ is the prior over Γ used in
w
(B.2). This class of priors has recently been advocated by Giacomini and Kitagawa (2021). Their
| Theorem | 2 establishes |     | that, | for | any d | ∈ D , |     |     |     |     |     |
| ------- | ------------- | --- | ----- | --- | ----- | ----- | --- | --- | --- | --- | --- |
w
|     |     |     |     |     | (cid:90)    |     |     | (cid:90)       |     |     |     |
| --- | --- | --- | --- | --- | ----------- | --- | --- | -------------- | --- | --- | --- |
|     |     |     |     | sup | R(d,θ)dπ(θ) |     | =   | R (d,γ)dπ∗(γ). |     |     |     |
w
|     |     |     |     | π∈Π∗ | Θ   |     |     | Γw  |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
Thus, the problem in (B.3) is equivalent to minimizing average w-profiled regret over decision rules
| that depend |     | on the | data | only through |     | w⊤Y. |     |     |     |     |     |
| ----------- | --- | ------ | ---- | ------------ | --- | ---- | --- | --- | --- | --- | --- |
Second, computation of profiled regret can frequently be simplified. Algebra shows that R (d,γ)
w
| equals the | maximum |     | between    |          |     |         |     |        |           |      |     |
| ---------- | ------- | --- | ---------- | -------- | --- | ------- | --- | ------ | --------- | ---- | --- |
|            |         | +   |            | U(θ)(1−E |     |         |     | w⊤m(θ) |           |      |     |
|            |         | k   | (γ) := sup |          |     | [d(Y)]) |     | s.t.   | = γ, U(θ) | ≥ 0, |     |
|            |         | w   |            |          |     | m(θ)    |     |        |           |      |     |
θ∈Θ
and
−
|     |     | k   | (γ) := | sup −U(θ)E |     | [d(Y)] |     | s.t. w⊤m(θ) | = γ, U(θ) | ≤ 0. |     |
| --- | --- | --- | ------ | ---------- | --- | ------ | --- | ----------- | --------- | ---- | --- |
|     |     | w   |        |            |     | m(θ)   |     |             |           |      |     |
θ∈Θ
In principle, these are the value functions of two infinite-dimensional, nonlinear optimization
problems. However, they can be recast as finite dimensional. For example, k + (γ) equals
w
+
|     |     |     | I (γ) := | sup | I(µ)(1−E | [d(Y)])) |     | s.t. w⊤µ | = γ, I(µ) | ≥ 0. | (B.4) |
| --- | --- | --- | -------- | --- | -------- | -------- | --- | -------- | --------- | ---- | ----- |
|     |     |     | w        |     |          | µ        |     |          |           |      |       |
µ∈M
This problem has a scalar choice variable, one linear equality constraint, and one potentially
nonlinear inequality constraint. The bottleneck is evaluation of I(µ). The running example admits
a closed-form solution for I(µ), so that evaluating (B.4) is easy. More generally, the computational
cost of evaluating (B.4) can be reduced by imposing more structure on the parameter space Θ. For
instance, when Θ is convex, the set M is convex as well; the optimization problem is then over a
convex subset of Rn. Moreover, if m(·) is linear and U(·) is concave, the function I(µ) can be shown
to be concave. This means that under Assumption 1, the optimization problem in (B.4) is convex.
26To avoid notational conflict, we write Π∗-minimax instead of the more common Γ-minimax.
40

| C Online |          |     | Appendix |               |     |     |             |          |
| -------- | -------- | --- | -------- | ------------- | --- | --- | ----------- | -------- |
| C.1      | Aversion |     | to       | Randomization |     |     | in the Loss | Function |
In this section, we present some thoughts on explicitly modeling aversion to random treatment
assignment.27 To do so, we distinguish between two interpretations of randomization: (1) as
fractional assignment of a new policy or treatment, wherein a fraction a ∈ [0,1] of the population
of interest gets treated (see Manski and Tetenov (2007)); (2) as randomization over non-fractional
assignments, i.e. the decision maker treats either everybody or nobody but randomizes this choice
using probability a ∈ [0,1]. As a result, d∗ and d∗ can be interpreted as i) non-randomized
|     |     |     |     |     |     |     | linear RT |     |
| --- | --- | --- | --- | --- | --- | --- | --------- | --- |
fractional rules, where the action space is the unit interval (i.e., a ∈ [0,1]), or as ii) randomized
rules when there are only two actions (a ∈ {0,1}). Since the loss function is usually defined over
actions, in case i) one can use it to capture what we will term aversion to fractional assignment.
We will first present a simple (and practical) framework to do so and then argue that there are a
| number        | of important |          | caveats |     | to such    | an  | analysis.  |     |
| ------------- | ------------ | -------- | ------- | --- | ---------- | --- | ---------- | --- |
| Incorporating |              | Aversion |         | to  | Fractional |     | Assignment |     |
Consider then a treatment choice problem where an action a ∈ [0,1] is interpreted as a non-
randomized fractional assignment. We would like to posit a loss function that captures aversion to
fractional assignment which could arise, for example, due to concerns for ex-post equity, or simply
inconvenience cost. To do so, we first introduce a cost function c(a) : [0,1] → R+ that penalizes
fractional actions a ∈ (0,1). More precisely, we assume that c(a) = 0 for a ∈ {0,1}, but that
c(a) ≥ 0 for all 0 < a < 1, with at least some strict inequality (we provide examples below).
Assuming the policy maker incorporates the cost linearly in his/her welfare calculations, we
| define the | net-of-cost |     | welfare |         | of action |                              | a ∈ [0,1] as |     |
| ---------- | ----------- | --- | ------- | ------- | --------- | ---------------------------- | ------------ | --- |
|            |             |     |         | Wc(a,θ) |           | := aW(1,θ)+(1−a)W(0,θ)−c(a). |              |     |
Since cost is only positive when a ∈ (0,1), the oracle action for the policy maker based on the
modified welfare is still to expose everyone to the policy (a = 1) if the sign of the welfare contrast
is nonnegative, and to preserve the status quo (a = 0) otherwise; that is, 1{U(θ) ≥ 0}, where the
| welfare | contrast  | is       | defined | as      | U(θ) | = W(1,θ)−W(0,θ). |     |     |
| ------- | --------- | -------- | ------- | ------- | ---- | ---------------- | --- | --- |
| 27We    | thank the | referees | for     | raising | this | question.        |     |     |
41

Just as before, we also define a regret loss based on the net-of-cost welfare as follows:
|     |     | Lc(a,θ) | := max Wc(a,θ)−Wc(a,θ) |     |     |
| --- | --- | ------- | ---------------------- | --- | --- |
a∈[0,1]
= max{W(1,θ),W(0,θ)}−Wc(a,θ)
= L(a,θ)+c(a),
where L(a,θ) = U(θ)(1{U(θ) ≥ 0}−a) is the usual regret loss for our original problem.
Finally, interpreting D explicitly as the class of fractional assignment rules, the net-of-cost risk
n
| function | of a fractional | rule d | ∈ D is modified | as  |     |
| -------- | --------------- | ------ | --------------- | --- | --- |
n
|     |     |     | Rc(d,θ) E | [Lc(d(Y),θ)] |     |
| --- | --- | --- | --------- | ------------ | --- |
:=
m(θ)
R(d,θ)+E
|     |     |     | =   |     | [c(d(Y))], |
| --- | --- | --- | --- | --- | ---------- |
m(θ)
where R(d,θ) is the standard expected regret without aversion to fractional treatment defined in
(3.5). This shows that, under our assumptions, aversion to fractional assignment can be captured
byapenalizedregretfunction, wherethepenaltyforfractionalassignmentiscapturedbythesecond
| term in | the net-of-cost | risk function, | Rc(d,θ). |     |     |
| ------- | --------------- | -------------- | -------- | --- | --- |
In order to illustrate the effects of the penalty term in the net-of-cost risk function, Rc(d,θ), it is
helpful to consider our running example and compare d∗ ,d∗ ,d∗ for different penalty functions.
RT linear 0
To visualize the risk comparisons, we once again rely on our w∗-profiled regret device discussed
in Section B. More specifically, with the modified risk function Rc(d,θ), the w∗-profiled regret of a
| decision | rule d is written | as  |     |     |     |
| -------- | ----------------- | --- | --- | --- | --- |
c
|     |     |     | R (d,γ) := | sup | Rc(d,θ) |
| --- | --- | --- | ---------- | --- | ------- |
w∗
θ∈Θs.t. m1(θ)=γ
(d,γ)+E
|     |     |     | = R |     | [c(d(Y ))], |
| --- | --- | --- | --- | --- | ----------- |
|     |     |     |     | w∗  | γ 1         |
where R (d,γ) is the original profiled regret in Definition 5, and E [c(d(Y ))] can be calculated
w∗ γ 1
either numerically or analytically once the functional form of c(·) is given. Note as d∗ is non-
0
E [c(d∗(Y
| fractional, |     | ))] = 0. |     |     |     |
| ----------- | --- | -------- | --- | --- | --- |
|             | γ 0 | 1        |     |     |     |
In Figure 4, we present the w∗-profiled regret of d∗ , d∗ , d∗ with three different types of cost
|     |     |     |     |     | RT linear 0 |
| --- | --- | --- | --- | --- | ----------- |
functions:
| (a) Linear | cost: c(a) | = c(a1{a | ≤ 0.5}+(1−a)1{a |     | > 0.5}), |
| ---------- | ---------- | -------- | --------------- | --- | -------- |
42

| (b) Quadratic |     | cost: | c(a) | = ca(1−a), |     |       |     |     |     |     |     |
| ------------- | --- | ----- | ---- | ---------- | --- | ----- | --- | --- | --- | --- | --- |
| (c) Constant  |     | cost: | c(a) | = c1{0     | < a | < 1}. |     |     |     |     |     |
Figure 4 shows that our least randomizing MMR rule, d∗ has better profiled regret than d∗
linear RT
in all cost schemes considered. We find this interesting because the cost function captures both i)
how frequently the rules yield fractional assignment, and also ii) how this fractional assignment is
chosen. Since the least randomizing MMR rule is only concerned with i), it is unlikely to be optimal
for every cost function. In fact, we see that even when the cost function is constant (so that only
d∗
i) affects the profiled regret), and the cost is large, the decision rule has better profiled regret
0
than d∗ . However, we next present conditions under which the least randomizing decision rule
linear
| is net-of-cost |      | minimax | regret | optimal. |               |     |       |           |          |     |     |
| -------------- | ---- | ------- | ------ | -------- | ------------- | --- | ----- | --------- | -------- | --- | --- |
| Let            | D := | D       | ∪D     | , where  |               |     |       |           |          |     |     |
|                | n    | n,1     | n,2    |          |               |     |       |           |          |     |     |
|                |      |         |        | (cid:26) |               |     |       |           | (cid:27) |     |     |
|                |      |         |        |          | ˜             |     |       |           | ˜        |     |     |
|                |      | D       | :=     | d ∈      | D : supR(d,θ) |     | = inf | supR(d,θ) |          | ,   |     |
|                |      | n,1     |        |          | n             |     |       |           |          |     |     |
d˜∈Dn
|     |     |     |     |           | θ        |     |           | θ   |           |          |           |
| --- | --- | --- | --- | --------- | -------- | --- | --------- | --- | --------- | -------- | --------- |
|     |     |     |     | (cid:110) |          |     | (cid:110) |     | (cid:111) |          | (cid:111) |
|     |     |     |     |           |          |     | (w∗)⊤Y    |     | R         | (cid:91) |           |
|     |     | D   | :=  | d ∈       | D : d(Y) | =   | 1         | ≥ t | ,t ∈      | {−∞,∞}   | .         |
|     |     | n,2 |     |           | n        |     |           |     |           |          |           |
In words, D is the class of MMR optimal rules (for the original no-cost risk function) that are
n,1
˜
in D defined in Section 3.4; D is the class of threshold rules that depend on data only via
| n       |     |     |     |     | n,2 |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (w∗)⊤Y. |     |     |     |     |     |     |     |     |     | d∗  |     |
We show that, in a framework as general as that in Theorem 3, remains minimax
linear
optimal within D when we consider a constant cost function with c sufficiently small. Write
n
|            |     |       | (cid:110) |     |          | (cid:111) |        |     |                |     |               |
| ---------- | --- | ----- | --------- | --- | -------- | --------- | ------ | --- | -------------- | --- | ------------- |
| {(−ρ∗,ρ∗)} |     |       | (w∗)⊤Y    |     | (−ρ∗,ρ∗) |           | (w∗)⊤Y |     | N(0,(w∗)⊤Σw∗), |     |               |
| P          |     | := Pr |           |     | ∈        |           | when   |     | ∼              |     | then we have: |
0
Proposition 4. Under the conditions of Theorem 3, consider the net-of-cost risk function Rc with
| c(a) = c1{0 |     | < a < | 1}. Let |     |     |       |          |     |          |     |     |
| ----------- | --- | ----- | ------- | --- | --- | ----- | -------- | --- | -------- | --- | --- |
|             |     |       |         |     |     |       | (cid:18) | w⊤µ | (cid:19) |     |     |
|             |     |       |         |     | g   | (µ) = | I(µ)Φ    | −√  | .        |     |     |
w
w⊤Σw
If
|     |     |     |     |     |     | sup        | g   | (µ)−I(0)/2 |     |     |     |
| --- | --- | --- | --- | --- | --- | ---------- | --- | ---------- | --- | --- | --- |
|     |     |     |     |     |     | µ∈M,I(µ)>0 |     | w∗         |     |     |     |
|     |     |     |     |     | c ≤ |            |     |            |     | ,   |     |
P {(−ρ∗,ρ∗)}
0
then
|     |     |     |     |     | supRc(d∗ |     | ,θ) = | inf supRc(d,θ). |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | ----- | --------------- | --- | --- | --- |
linear
d∈Dn
|            |        |     |          |      | θ   |     |     | θ   |     |     |     |
| ---------- | ------ | --- | -------- | ---- | --- | --- | --- | --- | --- | --- | --- |
| Proof. See | Online |     | Appendix | C.6. |     |     |     |     |     |     |     |
43

Figure 4: w∗-profiled regret of d∗,d∗ and d∗ . Upper left: constant cost function with a small
0 RT linear
cost (c = 1); upper right: constant cost function with a large cost (c = 5). Middle left: linear cost
function with a small cost (c = 1); middle right: linear cost function with a large cost (c = 5).
Down left: quadratic cost function with a small cost (c = 1); down right: quadratic cost function
with a large cost (c = 5).
Caveats
There are several important caveats to the framework we just introduced. First, in statistical
decision theory and game theory, it is commonly assumed that the decision masker can randomize
in the sense of ii) above, and such randomization is usually compounded with other, e.g. sampling,
uncertainty. That is, the decision maker is not averse to randomization. For example, this
44

assumption underlies mixed equilibria on game theory and maximin theorems. But if we allowed
that here, the decision maker could avoid any cost of fractional assignment by using the decision
rules from this paper’s main body and just interpreting a ∈ (0,1) as randomization.
Inaddition, whilewearecurrentlyunabletocharacterizetheexactunconstrainedMMRsolution
for net-of-cost risk Rc, we conjecture that this characterization is only interesting if we add further
restrictions to the class of fractional decision rules (as we did in Proposition 4). This is because of
the game theoretic “purification” arguments also alluded to in Remark 5: Take any MMR solution
d∗ to our original problem with risk function R(d∗,θ), then results in Dvoretzky et al. (1951) suggest
that, for any ϵ > 0, we can find a decision rule d that only recommends allocations in {0,1} and
ϵ
has a risk function at most ϵ away from the risk function of d∗, uniformly over the parameter space.
Consequently, d is a fractional allocation rule that only recommends actions in {0,1}. This means
ϵ
that this rule will approximately solve the MMR problem with net-of-cost risk function Rc. We
currently investigate exact conditions under which this holds. However, we know from results in
the main paper that rules generated in this manner must violate monotonicity with respect to the
linear index that d∗ depends on.
In summary, aversion to fractional assignment may be the simplest framework (within standard
statistical decision theory) to formalize preferences against randomization. However, we suspect
that this framework is not truly interesting without additional restrictions on the class of fractional
decision rules. There may still be some gap between our framework and a true working definition
of aversion to randomization. This could be an interesting avenue for future research.
C.2 Lemmas for Theorem 3
Lemma C.1. Consider a treatment choice problem with payoff function (2.1) and statistical model
(2.3) that exhibits nontrivial partial identification in the sense of Definition 2. Suppose that
Assumption 1 holds and there exists an MMR optimal rule d∗ depending on the data only through
(w∗)⊤Y. If Equation (3.8) holds, then
k (0)
R := supU(θ) (cid:0) 1{U(θ) ≥ 0}−E [d∗((w∗)⊤Y)] (cid:1) ≥ w∗ ,
m(θ)
2
θ∈Θ
where
k (0) := supU(θ) s.t (w∗)⊤m(θ) = 0.
w∗
θ∈Θ
45

Proof. Since the distribution of w∗⊤Y only depends on m(θ) through (w∗)⊤m(θ), we can write
|     |     |             | (cid:0) |     |        |     |     |              | (cid:1) |     |     |
| --- | --- | ----------- | ------- | --- | ------ | --- | --- | ------------ | ------- | --- | --- |
|     |     | R = supU(θ) | 1{U(θ)  |     | ≥ 0}−E |     |     | [d∗((w∗)⊤Y)] |         |     |     |
(w∗)⊤m(θ)
θ∈Θ
|     |     |     |     |      | (cid:0) |     |      |              | (cid:1) |     |     |
| --- | --- | --- | --- | ---- | ------- | --- | ---- | ------------ | ------- | --- | --- |
|     |     | ≥   | sup | U(θ) | 1{U(θ)  | ≥   | 0}−E | [d∗((w∗)⊤Y)] |         |     |     |
0
θ∈Θ:(w∗)⊤m(θ)=0
|     |     |     |     |     | (cid:18) |     |     | 1 (cid:19) |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | ---------- | --- | --- | --- |
(1)
|     |     | =   | sup | U(θ) | 1{U(θ) |     | ≥ 0}− |     |     |     |     |
| --- | --- | --- | --- | ---- | ------ | --- | ----- | --- | --- | --- | --- |
2
θ∈Θ,(w∗)⊤m(θ)=0
|     |     |     | (cid:40) |     |     |     |     |     |     |     | (cid:41) |
| --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | -------- |
1
|     |     | = max |     |     | sup | U(θ), |     |     | sup | −U(θ) |     |
| --- | --- | ----- | --- | --- | --- | ----- | --- | --- | --- | ----- | --- |
2
|     |     |     | θ∈Θ:(w∗)⊤m(θ)=0,U(θ)≥0 |     |     |     |     | θ∈Θ:(w∗)⊤m(θ)=0,U(θ)≤0 |     |     |          |
| --- | --- | --- | ---------------------- | --- | --- | --- | --- | ---------------------- | --- | --- | -------- |
|     |     |     | (cid:40)               |     |     |     |     |                        |     |     | (cid:41) |
1
(2)
|     |     | = max |     |     | sup | U(θ), |     |     | sup |     | U(−θ) |
| --- | --- | ----- | --- | --- | --- | ----- | --- | --- | --- | --- | ----- |
2
|     |     |     | θ∈Θ:(w∗)⊤m(θ)=0,U(θ)≥0 |     |     |     |     | θ∈Θ:(w∗)⊤m(θ)=0,U(−θ)≥0 |     |     |     |
| --- | --- | --- | ---------------------- | --- | --- | --- | --- | ----------------------- | --- | --- | --- |
1
(3)
|     |     | =   | sup |     | U(θ), |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
2
θ∈Θ:(w∗)⊤m(θ)=0,
|     |     |     | E [d∗((w∗)⊤Y)] |     |     |     |     |     |     |     |     |
| --- | --- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- |
where (1) uses that = 1/2 by (3.8), (2) uses linearity of U(·), and (3) uses
0
| centrosymmetry |     | of Θ | and linearity |     | of m(·) | and U(·). |     |     |     |     |     |
| -------------- | --- | ---- | ------------- | --- | ------- | --------- | --- | --- | --- | --- | --- |
Lemma C.2. Suppose Assumption 1 holds. Then k (γ) is concave in γ ∈ Γ .
|     |     |     |     |     |     |     | w∗  |     |     |     | w∗  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proof. Fix any γ ,γ ∈ Γ and ε > 0. By the definition of k (γ ) and k (γ ), there exist
|      |     | 1 2         | w∗  |     |     |     |     |     | w∗  | 1   | w∗ 2 |
| ---- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | ---- |
| θ ,θ | ∈   | Θ such that |     |     |     |     |     |     |     |     |      |
γ1,ε γ2,ε
(w∗)⊤m(θ
|     |     |     |     |     | ) =  | γ , | U(θ  | ) > | k w∗ (γ )−ε, |     |     |
| --- | --- | --- | --- | --- | ---- | --- | ---- | --- | ------------ | --- | --- |
|     |     |     |     |     | γ1,ε | 1   | γ1,ε |     | 1            |     |     |
(w∗)⊤m(θ
|     |     |     |     |     | ) =  | γ , | U(θ  | ) > | k (γ )−ε, |     |     |
| --- | --- | --- | --- | --- | ---- | --- | ---- | --- | --------- | --- | --- |
|     |     |     |     |     | γ2,ε | 2   | γ2,ε |     | w∗ 2      |     |     |
By convexity of Θ, tθ +(1−t)θ ∈ Θ as well. Moreover, as m(·) is linear,
|     |     | γ1,ε      |      | γ2,ε    |      |           |         |      |                 |     |      |
| --- | --- | --------- | ---- | ------- | ---- | --------- | ------- | ---- | --------------- | --- | ---- |
|     |     | (w∗)⊤m(tθ |      |         |      | t(w∗)⊤m(θ |         |      | )+(1−t)(w∗)⊤m(θ |     |      |
|     |     |           |      | +(1−t)θ | )    | =         |         |      |                 |     | )    |
|     |     |           | γ1,ε |         | γ2,ε |           |         | γ1,ε |                 |     | γ2,ε |
|     |     |           |      |         |      | = tγ      | +(1−t)γ |      | .               |     |      |
|     |     |           |      |         |      |           | 1       |      | 2               |     |      |
46

| Next, for | t ∈ [0,1], | let γ˜ | := tγ | +(1−t)γ |     | . Then |      |     |     |
| --------- | ---------- | ------ | ----- | ------- | --- | ------ | ---- | --- | --- |
|           |            | t      |       | 1       |     | 2      |      |     |     |
|           |            |        | k (γ˜ | ) =     |     | sup    | U(θ) |     |     |
|           |            |        | w∗    | t       |     |        |      |     |     |
(w∗)⊤m(θ)=tγ1+(1−t)γ2,θ∈Θ
|     |     |     |     | ≥ U(tθ |         | +(1−t)θ       | )    |          |         |
| --- | --- | --- | --- | ------ | ------- | ------------- | ---- | -------- | ------- |
|     |     |     |     |        | γ1,ε    |               | γ2,ε |          |         |
|     |     |     |     | = tU(θ |         | )+(1−t)U(θ    |      | )        |         |
|     |     |     |     |        | γ1,ε    |               | γ2,ε |          |         |
|     |     |     |     |        | (cid:0) | (cid:1)       |      | (cid:0)  | (cid:1) |
|     |     |     |     | > t    | k       | (γ )−ε +(1−t) |      | k (γ )−ε |         |
|     |     |     |     |        | w∗      | 1             |      | w∗ 2     |         |
|     |     |     |     | = tk   | (γ      | )+(1−t)k      | (γ   | )−ε,     |         |
|     |     |     |     |        | w∗      | 1             | w∗ 2 |          |         |
where the third relation follows from linearity of U(·). This means that
|         |           |          |      | k (γ˜ ) | > tk | (γ )+(1−t)k    |     | (γ )−ε, |     |
| ------- | --------- | -------- | ---- | ------- | ---- | -------------- | --- | ------- | --- |
|         |           |          |      | w∗ t    |      | w∗ 1           | w∗  | 2       |     |
| for any | ε > 0. We | conclude | that |         |      |                |     |         |     |
|         |           |          |      | k (γ˜   | ) ≥  | tk (γ )+(1−t)k |     | (γ ).   |     |
|         |           |          |      | w∗      | t    | w∗ 1           |     | w∗ 2    |     |
Lemma C.3. Consider a treatment choice problem with payoff function (2.1) and statistical model
(2.3) that exhibits nontrivial partial identification in the sense of Definition 2. If Assumption 1
holds, then the superdifferential of k w∗ (γ) at γ = 0 is nonempty, bounded, and closed.
Proof. To see closure, let s → s∗ be a converging sequence of elements in the superdifferential. By
n
| definition, | for every | γ ∈ | Γ we | have |     |     |     |     |     |
| ----------- | --------- | --- | ---- | ---- | --- | --- | --- | --- | --- |
w∗
|           |           |       |     |     | k   | (γ) ≤ k (0)+s |     | γ.  |     |
| --------- | --------- | ----- | --- | --- | --- | ------------- | --- | --- | --- |
|           |           |       |     |     | w∗  | w∗            | n   |     |     |
| But then, | for every | γ ∈ Γ |     |     |     |               |     |     |     |
w∗
|     |     |     |     |     | k   | (γ) ≤ k (0)+s∗γ. |     |     |     |
| --- | --- | --- | --- | --- | --- | ---------------- | --- | --- | --- |
|     |     |     |     |     | w∗  | w∗               |     |     |     |
s∗
| Thus, | ∈ ∂k w∗ (0). |     |     |     |     |     |     |     |     |
| ----- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
For nonemptiness and boundedness, by Rockafellar (1997, Theorem 23.4), it suffices to show
| that 0 | ∈ int(Γ ). |     |     |     |     |     |     |     |     |
| ------ | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
| Step | 1:  |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
We first show that 0 ∈ Γ . As Θ is centrosymmetric, convex and nonempty, 0 ∈ Θ,
w∗
where 0 is the zero vector in Θ. As m(·) is linear, it follows (w∗)⊤m(0) = (w∗)⊤0 = 0, where
47

| 0 := 0 | . That is, | 0 ∈ Γ . |     |     |     |     |     |     |     |     |
| ------ | ---------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
| n×1    |            | w∗      |     |     |     |     |     |     |     |     |
| Step   | 2:         |         |     |     |     |     |     |     |     | Rn  |
We show that there exists some γ ̸= 0 such that γ ∈ Γ w∗ . Let S be an open set in
for which
|     |     |     |     | I(µ) < | 0 < | I(µ), | ∀µ ∈ S. |     |     |     |
| --- | --- | --- | --- | ------ | --- | ----- | ------- | --- | --- | --- |
Such a set exists because the problem exhibits nontrivial partial identification. Pick any θ ∈ Θ such
|     |     | (w∗)⊤m(θ) |     |     |     |     |     |     | (w∗)⊤m(θ) |     |
| --- | --- | --------- | --- | --- | --- | --- | --- | --- | --------- | --- |
that m(θ) ∈ S. If ̸= 0, then the initial claim of step 2 follows. If = 0, then
note as S is open, we can pick some ϵ > 0 small enough such that m(θ)+ϵw∗ ∈ S. It follows then
(w∗)⊤(m(θ)+ϵw∗) = ϵ > 0. Therefore, the claim of step 2 is verified.
Step 3: WeshowthatΓ issymmetricaroundzero. UsingtheconclusionfromStep2, pickany
w∗
γ ∈ Γ and γ ̸= 0. Then there exists θ ∈ Θ such that γ = (w∗)⊤m(θ). Since Θ is centrosymmetric,
w∗
|     |     | (w∗)⊤m(−θ) |     | −(w∗)⊤m(θ) |     |     |     |     |     |     |
| --- | --- | ---------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
−θ ∈ Θ as well. As = = −γ by linearity of m(·), one has −γ ∈ Γ .
w∗
| That is, | M is symmetric | around |     | zero. |     |     |     |     |     |     |
| -------- | -------------- | ------ | --- | ----- | --- | --- | --- | --- | --- | --- |
Steps 1-3 then imply that Γ is a symmetric interval around zero and that 0 ∈ int(Γ ).
|     |     |     | w∗  |     |                      |     |     |     | w∗  |     |
| --- | --- | --- | --- | --- | -------------------- | --- | --- | --- | --- | --- |
|     |     |     |     |     | (cid:112)π (cid:112) |     |     |     |     |     |
Lemma C.4. If s w∗ (0) > 0 and k w∗ (0) > (w∗)⊤Σw∗·s w∗ (0), then the right-hand side of (A.7)
2
equals k (0)/2 and infinitely many rules attain this value. In particular, any convex combination
w∗
of the rules in Equations (A.8)-(A.9) solves the problem in Expression (A.7).
Proof. As s (0) > 0, the value of the linear embedding problem in (A.7) equals s (0) times
w∗ w∗
|     |     |         | (cid:32) |     |      |          |        |            | (cid:33) |       |
| --- | --- | ------- | -------- | --- | ---- | -------- | ------ | ---------- | -------- | ----- |
|     |     |         |          |     |      | (cid:16) |        |            | (cid:17) |       |
|     |     | inf sup |          | sup | U ˜∗ | 1{U ˜∗   | ≥ 0}−E | [d(γ)]     | ,        | (C.1) |
|     |     |         |          |     |      |          |        | γ (cid:98) |          |       |
d∈Dγ∈R
U˜∗∈[−k+γ,k+γ]
where
|     |     |     |     |     |     |     |     | k   | (0) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
|     |     | γ ∼ | N(γ,σ2), |     | σ2 = | (w∗)⊤Σw∗, | k   | :=  | .   |     |
| --- | --- | --- | -------- | --- | ---- | --------- | --- | --- | --- | --- |
(cid:98)
|     |     |     |     |     |     |     |     | s   | (0) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
(cid:112) (cid:112)π (cid:112)
Stoye (2012a) shows that, if k > π/2 σ (which holds if and only if k (0) > (w∗)⊤Σw∗ ·
w∗
2
| s (0)), | then |     |     |     |     |     |     |     |     |     |
| ------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w∗
|     |     |     |     |     |      | (cid:0) (cid:112) |     | (cid:1) |     |     |
| --- | --- | --- | --- | --- | ---- | ----------------- | --- | ------- | --- | --- |
|     |     |     |     | d∗  | := Φ | γˆ/ 2k2/π         | −σ2 |         |     |     |
Gaussian
solves (C.1) and its worst-case regret is attained at γ = 0; that is, (C.1) equals
|     |     | (cid:32) |     |     |          |         |     |          | (cid:33) |     |
| --- | --- | -------- | --- | --- | -------- | ------- | --- | -------- | -------- | --- |
|     |     |          |     |     | (cid:16) |         |     |          | (cid:17) |     |
|     |     |          |     | ˜∗  |          | ˜∗ 0}−E | [d∗ |          |          |     |
|     |     | sup      | sup | U   | 1{U      | ≥       |     |          | (γ)] ,   |     |
|     |     |          |     |     |          |         | γ   | Gaussian | (cid:98) |     |
γ∈R U˜∗∈[−k+γ,k+γ]
48

| and this | expression | equals |     |          |               |     |          |          |
| -------- | ---------- | ------ | --- | -------- | ------------- | --- | -------- | -------- |
|          |            |        |     | (cid:16) |               |     |          | (cid:17) |
|          |            |        | sup | U ˜∗     | 1{U ˜∗ ≥ 0}−E | [d∗ | (γ)]     | .        |
|          |            |        |     |          |               | γ   | (cid:98) |          |
Gaussian
U˜∗∈[−k,k]
Moreover, the MMR value (C.1) equals k/2. Since d∗ = d∗ , this implies that d∗ solves the
RT Gaussian RT
problem in Equation (A.7) and that this problem has value k (0)/2.
w∗
|     |     |     |     | d∗  | d∗  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Lemma C.5 establishes that and equally attain MMR. Since the set of MMR
|     |     |     |     | linear | mixture |     |     |     |
| --- | --- | --- | --- | ------ | ------- | --- | --- | --- |
optimal rules is closed under convex combination, this establishes the claim.
(cid:112)
Lemma C.5. If k > π/2σ, then following rule solves the linear embedding minimax problem
| defined | in (C.1): |     |     |     |     |     |     |     |
| ------- | --------- | --- | --- | --- | --- | --- | --- | --- |

|     |     |     |     |     | 0, γˆ | < −ρ∗, |     |     |
| --- | --- | --- | --- | --- | ------ | ------ | --- | --- |



|     |     |     |     | d∗ :=  | γˆ+ρ∗ −ρ∗ |      | ρ∗, |     |
| --- | --- | --- | --- | ------ | --------- | ---- | --- | --- |
|     |     |     |     |        | ,         | ≤ γˆ | ≤   |     |
|     |     |     |     | linear | 2ρ∗       |      |     |     |

 
|          |                |        |          |             | 1, γˆ     | > ρ∗,               |      |     |
| -------- | -------------- | ------ | -------- | ----------- | ---------- | ------------------- | ---- | --- |
| where ρ∗ | ∈ (0,k) is the | unique | solution | of          |            |                     |      |     |
|          |                |        |          | (cid:18) ρ∗ | (cid:19) 1 | (cid:18) ρ∗(cid:19) |      |     |
|          |                |        |          |             | − +Φ       | −                   | = 0. |     |
|          |                |        |          | 2·k         | 2          | σ                   |      |     |
Proof. Lemma C.6(i) shows that ρ∗ ∈ (0,k) exists and is unique. Recall again from Stoye (2012a)
(cid:112)
that, if k > π/2σ, the MMR value of the problem is k/2, where
I(γ) := [−k +γ, k +γ], R(d,γ,γ∗) := γ∗(1{γ∗ ≥ 0}−E [d]). (C.2)
γ
| Furthermore, | by  | definition | of  | the minimax | problem, |     |      |         |
| ------------ | --- | ---------- | --- | ----------- | -------- | --- | ---- | ------- |
|              |     |            |     | R(d,γ,γ∗)   |          |     | R(d∗ | ,γ,γ∗). |
|              |     | inf        | sup |             | ≤        | sup |      |         |
linear
|     |     | d∈Dγ∗∈I(γ),γ∈R |     |     | γ∗∈I(γ),γ∈R |     |     |     |
| --- | --- | -------------- | --- | --- | ----------- | --- | --- | --- |
(cid:112)
| And Lemma | C.7 shows | that, | when | k > | π/2σ, |          |     |     |
| --------- | --------- | ----- | ---- | --- | ----- | -------- | --- | --- |
|           |           |       |      | sup | R(d∗  | ,γ,γ∗) = | k/2 |     |
linear
γ∗∈I(γ),γ∈R
and
|     |     |     |     | sup | R(d∗ ,0,γ∗) | =   | k/2 |     |
| --- | --- | --- | --- | --- | ----------- | --- | --- | --- |
linear
γ∗∈I(0)
49

| Hence, we conclude |     | that |     |     |     |     |     |     |     |     |
| ------------------ | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
k
|     |     |                |     |     | R(d,γ,γ∗) |     |             | R(d∗ |        | ,γ,γ∗) |
| --- | --- | -------------- | --- | --- | --------- | --- | ----------- | ---- | ------ | ------ |
|     |     | inf            | sup |     |           | =   | sup         |      |        | = ,    |
|     |     |                |     |     |           |     |             |      | linear | 2      |
|     |     | d∈Dγ∗∈I(γ),γ∈R |     |     |           |     | γ∗∈I(γ),γ∈R |      |        |        |
and thus d∗ is MMR optimal, and its worst-case regret is achieved at γ = 0.
linear
| Lemma C.6.  | Consider |     | ρ∗ defined |          | in Lemma | C.5. |      |             |     |     |
| ----------- | -------- | --- | ---------- | -------- | -------- | ---- | ---- | ----------- | --- | --- |
| ρ∗          |          |     |            |          |          |      | k    | (cid:112)π. |     |     |
| (i) ∈ (0,k) | exists   | and | is         | uniquely | defined  |      | when | >           |     |     |
|             |          |     |            |          |          |      | σ    |             | 2   |     |
(ii) The value of ρ∗ is strictly decreasing in σ. Moreover, ρ∗ → k when σ → 0.
| (iii) The value | of  | ρ∗ is | strictly | increasing |     | in k. |     |     |     |     |
| --------------- | --- | ----- | -------- | ---------- | --- | ----- | --- | --- | --- | --- |
Proof. Note
|               |     |     |     |     | (cid:18) | (cid:19) | (cid:18) | ρ∗(cid:19)         |      |     |
| ------------- | --- | --- | --- | --- | -------- | -------- | -------- | ------------------ | ---- | --- |
|               |     |     |     |     | ρ∗       | 1        |          |                    |      |     |
|               |     |     |     |     |          | −        | +Φ −     |                    | = 0. |     |
|               |     |     |     |     | 2·k      | 2        |          | σ                  |      |     |
| is equivalent | to  |     |     |     |          |          |          |                    |      |     |
|               |     |     |     |     |          | (cid:18) | (cid:18) | ρ∗(cid:19)(cid:19) |      |     |
k
|                |         |       |         |                          | 1−         | 1−2Φ     | −                          |     | = 0.                               |                           |
| -------------- | ------- | ----- | ------- | ------------------------ | ---------- | -------- | -------------------------- | --- | ---------------------------------- | ------------------------- |
|                |         |       |         |                          | ρ∗         |          |                            | σ   |                                    |                           |
|                |         |       | (cid:0) | (cid:0) −ρ(cid:1)(cid:1) |            |          |                            |     |                                    |                           |
| Write g(ρ;k,σ) | =       | 1− k  | 1−2Φ    |                          | .          |          |                            |     |                                    |                           |
|                |         | ρ     |         |                          | σ          |          |                            |     |                                    |                           |
| To see (i),    | further | write |         |                          |            |          |                            |     |                                    |                           |
|                |         |       | ∂       |                          | k (cid:16) |          | (cid:16) ρ(cid:17)(cid:17) | 2k  | (cid:16)                           | ρ(cid:17)                 |
|                |         |       |         | g =                      | 1−2Φ       |          | −                          | −   | ϕ −                                |                           |
|                |         |       | ∂ρ      |                          | ρ2         |          | σ                          | ρσ  |                                    | σ                         |
|                |         |       |         |                          | k (cid:16) | (cid:16) | (cid:16) ρ(cid:17)         | ρ   | (cid:16)                           | ρ(cid:17)(cid:17)(cid:17) |
|                |         |       |         | =                        | 1−2        |          | Φ −                        | +   | ϕ −                                |                           |
|                |         |       |         |                          | ρ2         |          | σ                          | σ   |                                    | σ                         |
|                |         |       |         |                          | k (cid:16) | (cid:16) | (cid:16) ρ(cid:17)         |     | (cid:16) ρ(cid:17)(cid:17)(cid:17) |                           |
−ϕ′
|     |     |     |     | =   | 1−2 |     | Φ − |                   | −   | .                 |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ----------------- |
|     |     |     |     |     | ρ2  |     | σ   |                   | σ   |                   |
|     |     |     |     |     |     |     |     | (cid:0) −ρ(cid:1) |     | (cid:0) −ρ(cid:1) |
Note Φ(x) < 1 and ϕ′(x) > 0 for all x < 0. Thus, Φ −ϕ′ < 1 for all ρ > 0. It follows
|     | 2   |     |     |     |     |     |     | σ   |     | σ 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∂
that g > 0, i.e. g is strictly increasing in ρ for all ρ > 0. Furthermore, note
∂ρ
(cid:114)
|     |     |     |     |             |     |     | k        | 2        | k   | 1   |
| --- | --- | --- | --- | ----------- | --- | --- | -------- | -------- | --- | --- |
|     |     |     |     | limg(ρ,k,σ) |     | =   | 1−       | =        | 1−  |     |
|     |     |     |     | ρ→0         |     |     | σ        | π        | σC  |     |
|     |     |     |     |             |     |     | (cid:18) | (cid:19) |     |     |
k
|     |     |     |     |     | g(k,k,σ) | =   | 2Φ − | .   |     |     |
| --- | --- | --- | --- | --- | -------- | --- | ---- | --- | --- | --- |
σ
50

If k > C,notelimg (ρ,k,σ) < 0,g(k,k,σ) > 0andg(·;k,σ)iscontinuousandstrictlyincreasing.
| σ           |        | ρ→0      |         |                |     |     |     |     |     |
| ----------- | ------ | -------- | ------- | -------------- | --- | --- | --- | --- | --- |
| Thus, there | exists | a unique | ρ∗ such | that g(ρ∗;k,σ) | =   | 0.  |     |     |     |
(cid:0) −ρ(cid:1)
To see (ii), note first that ∂ g = 2kϕ > 0. Thus, viewing ρ∗ as a function of k and σ, we
|     |     |     | ∂σ  | σ2  | σ   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
can see
|     |     |     |     | ∂ρ∗ | ∂ g(ρ∗;k,σ) |      |     |     |     |
| --- | --- | --- | --- | --- | ----------- | ---- | --- | --- | --- |
|     |     |     |     | =   | − ∂σ        | < 0. |     |     |     |
|     |     |     |     | ∂σ  | ∂           |      |     |     |     |
g(ρ∗;k,σ)
∂ρ∗
|     | ρ∗  |     |     |     |     | (cid:0) −ρ(cid:1) |     |     |     |
| --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | --- |
Therefore, is strictly decreasing in σ. When σ → 0, Φ → 0 for each fixed ρ > 0. Then, in
σ
| the limit | when σ = | 0, g(ρ∗;k,0) |     | = 0 is solved | by setting | ρ∗ = k.                   |     |     |     |
| --------- | -------- | ------------ | --- | ------------- | ---------- | ------------------------- | --- | --- | --- |
|           |          |              |     |               | (cid:0)    | (cid:0) −ρ∗(cid:1)(cid:1) |     |     |     |
To see (iii), note first that ∂ g(ρ∗;k,σ) = − 1−2Φ /ρ∗ < 0. The remaining proof
|        |                   |     |       | ∂k  |     | σ   |     |     |     |
| ------ | ----------------- | --- | ----- | --- | --- | --- | --- | --- | --- |
| mimics | that of statement |     | (ii). |     |     |     |     |     |     |
(cid:112)πσ.
| Lemma | C.7. Suppose | k   | >   | Then |     |     |     |     |     |
| ----- | ------------ | --- | --- | ---- | --- | --- | --- | --- | --- |
2
R(d∗ ,γ,γ∗)
|     |     |     |     | sup |     | = k/2 |     |     | (C.3) |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | ----- |
linear
γ∗∈I(γ),γ∈R
and
|     |     |     |     | R(d∗ | ,0,γ∗) |        |     |     |     |
| --- | --- | --- | --- | ---- | ------ | ------ | --- | --- | --- |
|     |     |     |     | sup  |        | = k/2, |     |     |     |
linear
γ∗∈I(0)
| where I(γ) | and R(d,γ,γ∗) |      | are defined | in (C.2). |            |          |       |        |     |
| ---------- | ------------- | ---- | ----------- | --------- | ---------- | -------- | ----- | ------ | --- |
| Proof. We  | may write     | the  | left-hand   | side of   | (C.3) as   |          |       |        |     |
|            | sup           | R(d∗ | ,γ,γ∗)      | = sup     | (γ +k)(1−E | [d∗ ])   | = sup | g (µ)  |     |
|            |               |      | linear      |           |            | γ linear |       | linear |     |
γ∗∈I(γ),γ∈R
|     |     |     |     | γ+k≥0 |     |                             | γ+k≥0 |          |     |
| --- | --- | --- | --- | ----- | --- | --------------------------- | ----- | -------- | --- |
|     |     |     |     |       |     | (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ |       | (cid:19) |     |
−γ
|     |     |     |     | g (γ) | := (γ +k) | Φ   |     | dx, |     |
| --- | --- | --- | --- | ----- | --------- | --- | --- | --- | --- |
linear
σ
0
wherethefirstequalityfollowsfromsymmetryoftheparameterspaceandthefactthatd∗ (−x) =
linear
51

1−d∗ (x) for all x ∈ R, and the second equality follows by applying change-of-variable twice:
linear
E [d∗ ]
γ linear
(cid:90) (cid:18) (cid:19)
x−γ
= (d∗ (x))dΦ
linear σ
(cid:90) ρ∗ x+ρ∗ (cid:18) x−γ (cid:19) (cid:90) ∞ (cid:18) x−γ (cid:19)
= dΦ + dΦ
2ρ∗ σ σ
−ρ∗ ρ∗
 (cid:16) (cid:17) 
(cid:20) x+ρ∗ (cid:18) x−γ (cid:19)(cid:21)ρ∗ (cid:90) ρ∗ 2ρ∗ x 2 + ρ ρ ∗ ∗ − 1 2 −γ (cid:18) x+ρ∗(cid:19) (cid:18) ρ∗ −γ (cid:19)
= Φ − Φ d +1−Φ
2ρ∗ σ σ 2ρ∗ σ
−ρ∗ −ρ∗
(cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19)
= 1− Φ dx.
σ
0
Now, E [d∗ (γˆ)] = 1 and g (0) = k by construction. Below, we show that g (γ) is first
0 linear 2 linear 2 linear
increasing and then decreasing on [−k,∞) with unique maximum at γ = 0, establishing the claim.
To see this, take first and second derivatives of g (γ):
linear
γ +k (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19) (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19)
g(1) (γ) = − ϕ dx+ Φ dx,
linear σ σ σ
0 0
γ +k (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19) 2 (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19)
g(2) (γ) = ϕ(1) dx− ϕ dx
linear σ2 σ σ σ
0 0
γ +k (cid:90) 1 γ +ρ∗ −2ρx (cid:18) 2ρ∗x−ρ∗ −γ (cid:19) 2 (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19)
= ϕ dx− ϕ dx
σ2 σ σ σ σ
0 0
(cid:90)
−γ+ρ∗
(cid:90)
−γ+ρ∗
γ +k σ 1 σ
= −tϕ(t)dt− ϕ(t)dt
2ρ∗σ −γ−ρ∗ ρ∗ −γ−ρ∗
σ σ
(cid:90)
γ+ρ∗
(cid:90)
γ+ρ∗
γ +k σ 1 σ
= tϕ(t)dt− ϕ(t)dt
2ρ∗σ γ−ρ∗ ρ∗ γ−ρ∗
σ σ

(cid:82)
γ+ρ∗ 
(cid:90) γ+ρ∗ σ tϕ(t)dt
1 σ γ +k γ−ρ∗
= ϕ(t)dt σ −2,
2ρ∗ γ−ρ∗  σ (cid:82) γ+
σ
ρ∗
ϕ(t)dt

(cid:124)
σ
(cid:123)(cid:122) (cid:125)
γ−ρ∗
σ
:=A
where the second equality for g(2) (γ) uses that ϕ′(x) = −xϕ(x) for all x ∈ R, the third one follows
linear
fromintegrationbychange-of-variable, andthefourthequalityfollowsfromchange-of-variableagain
52

|     |     |     |     | R.  |     |     |     | g(2) |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
and ϕ(x) = ϕ(−x) for all x ∈ As A > 0, the sign of (γ) is determined by
linear
γ+ρ∗
(cid:82)
σ tϕ(t)dt
|     |     |     |     |     |     | γ   | +k  | γ−ρ∗ |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
g∗
|     |     |     |     |        | (γ) | :=  |     | σ    |     | −2. |     |     |     |
| --- | --- | --- | --- | ------ | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
|     |     |     |     | linear |     |     | σ   | γ+ρ∗ |     |     |     |     |     |
(cid:82)
|     |     |     |     |     |     |     |     | σ   | ϕ(t)dt |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- |
γ−ρ∗
σ
| Furthermore, | we  | can | write  |       |      |          |     |     |     |             |     |     |     |
| ------------ | --- | --- | ------ | ----- | ---- | -------- | --- | --- | --- | ----------- | --- | --- | --- |
|              |     |     |        |       |      | (cid:20) |     | −ρ∗ |     | +ρ∗(cid:21) |     |     |     |
|              |     |     |        |       | γ +k |          | γ   |     |     | γ           |     |     |     |
|              |     |     | g∗     | (γ) = |      | E Z      | |   | ≤   | Z ≤ |             | −2, |     |     |
|              |     |     | linear |       | σ    |          |     | σ   |     | σ           |     |     |     |
E(Z
where | a ≤ Z ≤ b) denotes the conditional expectation of a standard normal random variable
|     |     |     |     |     |     |     |     |     |     | Also,noteE(cid:2) |     | γ−ρ∗ | γ+ρ∗(cid:3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | ---- | ----------- |
Z conditionalona ≤ Z ≤ b. Weareonlyinterestedinγ+k ≥ 0. Z | ≤ Z ≤
|     |     |     |     |     |     |     |     |     |     |     |          | σ   | σ         |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --------- |
|     |     |     |     |     |     |     |     |     |     |     | E(cid:2) | −ρ∗ | ρ∗(cid:3) |
strictly increases in γ and has the same sign as γ. Moreover, note Z | ≤ Z ≤ = 0,
|     |     |     |     |     |     |     |     |     |     |     |     | σ   | σ   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
implying g∗ (0) = −2. Thus, we conclude g(2) (γ) < 0 for all γ below some strictly positive
|     | linear |     |     |     |     |     | linear |     |     |     |     |     |     |
| --- | ------ | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
g(2)
threshold and (γ) > 0 for all larger γ. That is, g (γ) is first concave and then convex, with
|               | linear    |     |      |          |          |     |        | linear |     |     |     |     |     |
| ------------- | --------- | --- | ---- | -------- | -------- | --- | ------ | ------ | --- | --- | --- | --- | --- |
| the inflexion | occurring |     | at a | strictly | positive |     | point. |        |     |     |     |     |     |
Since g (γ) ≥ 0 when γ ≥ −k and it can also be verified that g (−k) = 0 and
|     | linear |     |     |     |     |     |     |     |     |     |     | linear |     |
| --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- |
lim g (γ) = 0, we conclude that g (·) is first strictly increasing and then strictly
| γ→∞         | linear |          |          |     |          |                          | linear |      |          |                          |     |     |     |
| ----------- | ------ | -------- | -------- | --- | -------- | ------------------------ | ------ | ---- | -------- | ------------------------ | --- | --- | --- |
| decreasing, | with   | a unique | maximum. |     |          | Furthermore,             |        | note |          |                          |     |     |     |
|             |        |          |          |     | (cid:90) | (cid:18) 2ρ∗x−ρ∗(cid:19) |        |      | (cid:90) | (cid:18) 2ρ∗x−ρ∗(cid:19) |     |     |     |
|             |        |          |          | k   | 1        |                          |        |      | 1        |                          |     |     |     |
g(1)
|     |     |        | (0) = | −   | ϕ        |                     |          | dx+                         |        | Φ   |     | dx  |     |
| --- | --- | ------ | ----- | --- | -------- | ------------------- | -------- | --------------------------- | ------ | --- | --- | --- | --- |
|     |     | linear |       | σ   |          |                     | σ        |                             |        |     | σ   |     |     |
|     |     |        |       |     | 0        |                     |          |                             | 0      |     |     |     |     |
|     |     |        |       |     |          | ρ∗                  |          |                             | ρ∗     |     |     |     |     |
|     |     |        |       |     | (cid:90) |                     |          | (cid:90)                    |        |     |     |     |     |
|     |     |        |       | k   |          | σ                   |          | σ                           | σ      |     |     |     |     |
|     |     |        | =     | −   |          | ϕ(t)dt+             |          |                             | Φ(t)dt |     |     |     |     |
|     |     |        |       | 2ρ∗ | −ρ∗      |                     |          | 2ρ∗                         | −ρ∗    |     |     |     |     |
|     |     |        |       |     |          | σ                   |          |                             | σ      |     |     |     |     |
|     |     |        |       |     | (cid:18) | (cid:18) ρ∗(cid:19) |          | (cid:18) ρ∗(cid:19)(cid:19) |        |     |     |     |     |
|     |     |        |       | k   |          |                     |          |                             |        | 1   |     |     |     |
|     |     |        | =     | −   | Φ        |                     | −Φ       | −                           | +      |     |     |     |     |
|     |     |        |       | 2ρ∗ |          | σ                   |          | σ                           |        | 2   |     |     |     |
|     |     |        |       |     |          | (cid:18)            | (cid:18) | ρ∗(cid:19)(cid:19)          |        |     |     |     |     |
|     |     |        |       | 1   | k        |                     |          |                             |        |     |     |     |     |
|     |     |        | =     | −   |          | 1−2Φ                | −        |                             |        |     |     |     |     |
|     |     |        |       | 2   | 2ρ∗      |                     |          | σ                           |        |     |     |     |     |
|     |     |        | =     | 0,  |          |                     |          |                             |        |     |     |     |     |
where the second equality applies change-of-variable and the last equality follows from the definition
of ρ∗, which exists and is unique when k > Cσ by Lemma C.6. Thus, g (·) has a unique
linear
| maximization | point | in  | [−k,∞) | at  | γ = | 0.  |     |     |     |     |     |     |     |
| ------------ | ----- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
53

Lemma C.8. Under assumptions made in Theorem 3,
d := d ((w∗)⊤Y) := 1{(w∗)⊤Y ≥ 0}
0 0
is not MMR optimal.
Proof. By Step 1 in the proof of part (i) of Theorem 3, we know the MMR value of problem (A.2)
equals k (0)/2. In contrast, we will show that
w∗
R∗ := supU(θ) (cid:0) 1{U(θ) ≥ 0}−E [d ((w∗)⊤Y)] (cid:1) > k (0)/2.
w∗,0 m(θ) 0 w∗
θ∈Θ
Write
(cid:32) (cid:33)
R∗ = sup sup U∗ (cid:0) 1{U∗ ≥ 0}−E [d ((w∗)⊤Y)] (cid:1)
w∗,0 γ 0
γ∈Γ w∗ U∗∈(−k w∗(−γ),k w∗(γ))
= sup k (γ) (cid:0) 1−E [d ((w∗)⊤Y)] (cid:1)
w∗ γ 0
γ∈Γ w∗,k w∗(γ)>0
(cid:16) γ(cid:17)
= sup k (γ)Φ − ,
w∗
σ
γ∈Γ w∗,k w∗(γ)>0
using first centrosymmetry of Θ and then (w∗)⊤Y ∼ N(γ,σ2), where σ2 := (w∗)⊤Σw∗. Write
g(γ) := k (γ)Φ(−γ) for γ ∈ Γ such that k (γ) > 0. By definition
w∗ σ w∗ w∗
g(0) = k (0)/2.
w∗
Let ∂g(·) be the generalized gradient of g(·). In the following, we show that 0 ∈/ ∂g(0). By Clarke
(1990, Proposition 2.3.2), 0 is then not a local maximum or minimum; hence, R∗ > k (0)/2.
w∗,0 w∗
Note Φ(·) is strictly differentiable and thus Lipschitz near 0 (Clarke, 1990, Proposition 2.2.4).
Also, as k (0) is concave and bounded from below near 0, k (·) must be Lipschitz near 0 (Clarke,
w∗ w∗
1990, Proposition 2.2.6). Moreover, both k and Φ are regular at 0 (Clarke, 1990, Proposition
w∗
2.3.6) as well as positive. By Clarke (1990, Proposition 2.3.13), the (appropriately generalized)
chain rule can be applied to g to characterize ∂g(0).
As Φ is strictly differentiable, its generalized gradient coincides with the unique derivative
(Clarke, 1990, Proposition 2.2.4)). As k is concave and Lipschitz near 0, its generalized gradient
w∗
coincides with its superdifferential (Clarke, 1990, Proposition 2.2.7)). Hence, let s˜ (0) be a
w∗
54

supergradient of k (0). We may calculate the generalized gradient of g(γ) at γ = 0 as
w∗
|     |     |     |     |     | s˜ (0) | k                 | (0)ϕ(0) |       |        |          |     |     |     |
| --- | --- | --- | --- | --- | ------ | ----------------- | ------- | ----- | ------ | -------- | --- | --- | --- |
|     |     |     |     |     | w∗     | − w∗              |         |       |        |          |     |     |     |
|     |     |     |     |     | 2      |                   | σ       |       |        |          |     |     |     |
|     |     |     |     |     |        | (cid:18)(cid:114) |         |       |        | (cid:19) |     |     |     |
|     |     |     |     |     | ϕ(0)   | π                 |         |       |        |          |     |     |     |
|     |     |     |     | =   |        | σ                 | ·s˜ w∗  | (0)−k | w∗ (0) |          |     |     |     |
|     |     |     |     |     | σ      | 2                 |         |       |        |          |     |     |     |
|     |     |     |     |     |        | (cid:18)(cid:114) |         |       |        | (cid:19) |     |     |     |
|     |     |     |     |     | ϕ(0)   | π                 |         |       |        |          |     |     |     |
|     |     |     |     | ≤   |        | σ                 | ·s      | (0)−k | (0)    | <        | 0,  |     |     |
|     |     |     |     |     |        |                   | w∗      |       | w∗     |          |     |     |     |
|     |     |     |     |     | σ      | 2                 |         |       |        |          |     |     |     |
where the first inequality follows as s (0) is the largest supergradient so s (0) ≥ s˜ (0), and
|     |     |     |     |     |     | w∗  |     |     |     |     |     | w∗ w∗ |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
∗
the second inequality follows from noting I(0) = k (0) under stated assumptions (by Step 1 in the
w
(cid:112)
proof of Theorem 3(i)) and by picking I(0) large enough so that I(0) > π/2·σ ·s (0). Thus,
w∗
we have shown that ∂g(0) < 0, and therefore 0 is not a local maximum or minimum.
| C.3 | Proof | of  | Proposition |     | 1   |     |     |     |     |     |     |     |     |
| --- | ----- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Statements (i)-(ii). In the running example, the expected regret of a rule d(·) can be written as
|       |     |         | R(d,µ,µ | ) =    | µ (1{µ    | ≥ 0}−E |                | [d(Y)]), |            | µ ∈   | M,µ | ∈ I(µ).  |     |
| ----- | --- | ------- | ------- | ------ | --------- | ------ | -------------- | -------- | ---------- | ----- | --- | -------- | --- |
|       |     |         |         | 0      | 0         | 0      |                | µ        |            |       | 0   |          |     |
| where | Y ∼ | N(µ,Σ); | for     | future | use, we   | state  | its likelihood |          |            |       |     |          |     |
|       |     |         |         |        |           |        |                | (cid:32) |            | n     |     | (cid:33) |     |
|       |     |         |         |        |           | 1      |                |          | 1 (cid:88) | (y −µ | )2  |          |     |
|       |     |         |         |        |           |        |                |          |            | i     | i   |          |     |
|       |     |         | f(y     | | µ)   | =         |        |                | exp      | −          |       |     | .        |     |
|       |     |         |         |        | (cid:113) |        |                |          | 2          |       | σ2  |          |     |
|       |     |         |         |        | (2π)nΠn   |        | σ 2            |          |            |       |     |          |     |
|       |     |         |         |        |           |        |                |          | i=1        |       | i   |          |     |
j=1 j
Consider the class of decision rules (parameterized by scalar m ≥ C∥x −x ∥)
|     |     |     |     |     |     |     |     |     |     |     | 0   | 1 0 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1{w⊤
|     | d   | :=       |       | Y ≥ 0}  |     |            |     |        |       |         |      |                 |     |
| --- | --- | -------- | ----- | ------- | --- | ---------- | --- | ------ | ----- | ------- | ---- | --------------- | --- |
|     | m0  |          | m0    |         |     |            |     |        |       |         |      |                 |     |
|     |     | (cid:18) |       |         |     |            |     |        |       |         |      | ∥,0}/σ2(cid:19) |     |
|     |     |          | max{m | −C∥x    |     | −x ∥,0}/σ2 |     |        | max{m |         | −C∥x | −x              |     |
|     | w⊤  |          |       | 0       |     | 2 0        |     | 2,..., |       | 0       |      | n 0 n           |     |
|     |     | :=       | 1,    |         |     |            |     |        |       |         |      |                 | ,   |
|     | m0  |          |       | (m −C∥x |     | −x ∥)/σ2   |     |        |       | (m −C∥x |      | −x ∥)/σ2        |     |
|     |     |          |       | 0       | 1   | 0          |     |        |       | 0       |      | 1 0             |     |
1 1
with the understanding that, for m = C∥x −x ∥, we have w⊤ = (1,0,...,0). Consider also the
|       |           |     |      |           | 0      | 1    | 0         |          |                  | m0   |          |           |       |
| ----- | --------- | --- | ---- | --------- | ------ | ---- | --------- | -------- | ---------------- | ---- | -------- | --------- | ----- |
|       |           |     |      |           |        |      | (cid:110) |          |                  |      |          | (cid:111) |       |
|       |           |     |      |           |        |      | (cid:0)   | ,µ⊤      | (cid:1)⊤ (cid:0) | ,−µ⊤ | (cid:1)⊤ |           |       |
| class | of priors | π   | that | randomize | evenly | over |           | µ        | ,                | −µ   |          | , where   |       |
|       |           | m0  |      |           |        |      |           | 0        |                  | 0    |          |           |       |
|       |           |     |      | µ =       | m      |      |           |          |                  |      |          |           |       |
|       |           |     |      | 0         | 0      |      |           |          |                  |      |          |           |       |
|       |           |     |      | µ =       | max{m  | −C∥x |           | −x ∥,0}, |                  | j =  | 1,...,n  |           | (C.4) |
|       |           |     |      | j         |        | 0    | j         | 0        |                  |      |          |           |       |
55

for some m ≥ C∥x − x ∥. We will show that i) for any prior π , rule d is a corresponding
|     |     | 0   |     | 1   | 0   |     |     |     |     |     | m0  |     | m0  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Bayes rule, uniquely so if m > C∥x −x ∥, ii) for any decision rule d , a prior π (note m˜ ̸= m
|     |     |     |     |     | 0   | 1   | 0   |     |     |     | m0  |     | m˜0 | 0 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
in general) is least favorable, and finally that iii) the resulting best-response mapping has a fixed
m∗.
point This fixed point defines the MMR rule from the proposition, which is furthermore unique
0
| whenever |     | it is | uniquely | Bayes | against |     | π   | .28 |     |     |     |     |     |     |
| -------- | --- | ----- | -------- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
m∗
0
Regarding step i), if m > C∥x −x ∥, the unique Bayes response to π equals
|     |     |     |     |     | 0   | 1   | 0   |     |     |     |     | m0  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1{E[µ
|     |     |     |     |     |     |     |     | | Y] ≥ | 0}  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
0
|     |     |     |     |     |     | =   | 1{f(Y|µ)−f(Y|−µ) |      |     | ≥ 0} |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | ---- | --- | ---- | --- | --- | --- | --- |
|     |     |     |     |     |     | =   | d                | (Y), |     |      |     |     |     |     |
m0
where the last step uses familiar normal likelihood algebra.29 Any decision rule is Bayes against
| π   | if m | = C∥x | −x  | ∥.  |     |     |     |     |     |     |     |     |     |     |
| --- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m0  |      | 0     | 1   | 0   |     |     |     |     |     |     |     |     |     |     |
Regarding ii), observe that expected regret of d depends on θ only through (µ,µ ) and that
|            |     |     |         |     |             |     |          | m0       |           |          |                  |     | 0   |     |
| ---------- | --- | --- | ------- | --- | ----------- | --- | -------- | -------- | --------- | -------- | ---------------- | --- | --- | --- |
| maximizing |     | it  | amounts | to  | solving     |     |          |          |           |          |                  |     |     |     |
|            |     |     |         |     |             |     | (cid:32) |          | (cid:32)  |          | (cid:33)(cid:33) |     |     |     |
|            |     |     |         |     |             |     |          |          |           | w⊤       | µ                |     |     |     |
|            |     |     |         |     | sup         |     | µ 1{µ    | ≥ 0}−Φ   |           | m0       |                  |     |     |     |
|            |     |     |         |     |             |     | 0        | 0        | (cid:112) |          |                  |     |     |     |
|            |     |     |         |     |             |     |          |          |           | w⊤ Σw    |                  |     |     |     |
|            |     |     |         |     | µ∈M,µ0∈I(µ) |     |          |          |           | m0       | m0               |     |     |     |
|            |     |     |         |     |             |     |          | (cid:32) |           | (cid:33) |                  |     |     |     |
w⊤ µ
|     |     |     |     |     | =   | sup |     | µ Φ −       | m0  |     | ,   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     | 0 (cid:112) |     |     |     |     |     |     |
w⊤ Σw
|       |     |      |                |     | µ∈M,µ0∈I(µ),µ0≥0 |      |     |       | m0  | m0  |     |     |     |     |
| ----- | --- | ---- | -------------- | --- | ---------------- | ---- | --- | ----- | --- | --- | --- | --- | --- | --- |
| where | we  | used | centrosymmetry |     |                  | of Θ | and | where |     |     |     |     |     |     |
Rn
|     |     |     |     | M = | {µ ∈ | :   | |µ −µ | | ≤ C∥x | −x ∥,i,j | =   | 1...n,i | ̸=  | j}. |     |
| --- | --- | --- | --- | --- | ---- | --- | ----- | ------- | -------- | --- | ------- | --- | --- | --- |
|     |     |     |     |     |      |     | i     | j       | i j      |     |         |     |     |     |
R
|     |     |     | I(µ) | =   | {u ∈ | : |µ | −u| | ≤ C∥x −x | ∥,  | i = 1,....n}. |          |     |          |     |
| --- | --- | --- | ---- | --- | ---- | ---- | --- | -------- | --- | ------------- | -------- | --- | -------- | --- |
|     |     |     |      |     |      |      | i   | i        | 0   |               |          |     |          |     |
|     |     |     |      |     |      |      |     |          |     |               | (cid:18) |     | (cid:19) |     |
⊤
Let j∗ be the highest index j for which w is not 0. Then, µ Φ −√ w m µ does not depend
|     |     |     |     |     |     |     |     | m0,j |     | 0   |     | 0        |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | -------- | --- | --- |
|     | m0  |     |     |     |     |     |     |      |     |     |     | w ⊤ Σwm0 |     |     |
m 0
on (µ ,...,µ ) and decreases in (µ ,...,µ ). It follows that some prior π is least favorable,
|     | j m ∗ | +1  | n   |     |     |     | 1   | j m ∗ |     |     |     |     | m˜0 |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
|     | 0     |     |     |     |     |     |     | 0     |     |     |     |     |     |     |
28Thus, weusethegametheoreticcharacterizationofmaximin-typedecisionrules(e.g., Berger(1985, Section5)).
29This may be easier to see upon multiplying w through by m −C∥x −x ∥)/σ2. Our notation is meant to
|         |            |     |     |             |     |              |     | m0  | 0   |     | 1 0 | 1   |     |     |
| ------- | ---------- | --- | --- | ----------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
| clarify | continuity |     | and | convergence | to  | (1,0,...,0). |     |     |     |     |     |     |     |     |
56

where furthermore m˜ is the optimal argument µ in
0 0
(cid:32) (cid:33)
w⊤ µ
sup µ Φ − m0 = sup g(µ ,m ),
0 (cid:112) 0 0
w⊤ Σw
µ∈M,µ0∈I(µ),µ0≥0 m0 m0 µ0≥0
 (cid:80)n max{m0−C∥xj−x0∥,0}(µ0−C∥xj−x0∥) 
j=1 σ2
g(µ
0
,m
0
) = µ
0
Φ−
(cid:113)
j .
(cid:80)n max2{m0−C∥xj−x0∥,0}
j=1 σ2
j
Regarding iii), the best-response mapping ψ : [C∥x −x ∥,∞) ⇒ [0,∞) defined by30
1 0
ψ(m ) := arg sup g(µ ,m ) (C.5)
0 0 0
µ0≥0
has a fixed point m∗ ∈ ψ(m∗). To see this, first compactify the domain of µ in the above definition
0 0 0
by noting that m˜ can be universally bounded from above. This is because, for any m under
0 0
consideration, one has g(C∥x −x ∥,m ) ≥ C∥x −x ∥/2 but also
1 0 0 1 0
(cid:32) (cid:33)
n
(cid:89)
g(µ ,m ) = µ (1−Pr(w⊤ Y ≥ 0)) ≤ µ (1−Pr(Y ≥ 0)) = µ 1− Φ(µ /σ ) .
0 0 0 m0 0 0 j j
j=1
Using (C.4), this upper bound is seen to vanish as m → ∞. Hence, it is w.l.o.g. to change
0
the constraint set in (C.5) to 0 ≤ µ ≤ µ for µ large enough (but independent of m ). Given
0 0 0 0
this compactification, continuity of g(·) implies nonemptiness and upper hemicontinuity of ψ(·).
Next, by algebra resembling Proposition 7 in Stoye (2012a, see also Lemma C.7 above), for any
fixed m the function g(µ ,m ) is first concave then convex in µ and converges to 0 [−∞] as
0 0 0 0
µ → ∞ [µ → −∞]. Hence, ψ(·) is interval-valued. These observations jointly imply that the
0 0
graph of ψ(·) is path-connected. We show below that (with slight abuse of notation for set-valued
mappings) ψ(C∥x −x ∥) ≥ C∥x −x ∥, and we already know that ψ(m ) < m for m > µ .
1 0 1 0 0 0 0 0
This establishes existence of m∗.
0
(cid:112)
We next show that ψ(C∥x −x ∥) ≥ C∥x −x ∥, strictly so if C∥x −x ∥ < π/2·σ . This is
1 0 1 0 1 0 1
because for m = C∥x −x ∥, we have
0 1 0
(cid:18) (cid:19)
C∥x −x ∥−µ
1 0 0
g(µ ,m ) = µ Φ
0 0 0
σ
1
(cid:13)
∂g(µ
0
,m
0
)(cid:13) C∥x
1
−x
0
∥ϕ(0) 1
=⇒ (cid:13) = − + .
∂µ (cid:13) σ 2
0 µ0=C∥x1−x0∥ 1
30The mapping is in fact a function, but establishing that would be unnecessary work.
57

After substituting in for ϕ(0) and simplifying, the above partial derivative is seen to have the same
(cid:112)
sign as π/2·σ −C∥x −x ∥. This establishes the claim and also proves statement (ii) because
|     |     | 1   |     | 1 0 |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the fixed point m∗ = C∥x −x ∥ has been discovered for that statement’s case.
|     |     | 0   |     | 1 0 |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
This concludes the proof. For ease of computation, we note that, after tedious algebra, m∗ can
0
| be uniquely | characterized |          |     | by  |     |     |          |     |     |     |     |     |     |
| ----------- | ------------- | -------- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
|             |               | (cid:32) |     |     |     |     | (cid:33) |     |     |     |     |     |     |
(cid:114)
|     |     |          | (cid:80)n | max2{m∗ | −            | C ∥xj−x0∥,0} |          |      |            |         |              |     |       |
| --- | --- | -------- | --------- | ------- | ------------ | ------------ | -------- | ---- | ---------- | ------- | ------------ | --- | ----- |
|     |     | Φ        | −         |         | 0            |              |          |      |            | max{m∗  | −C∥xj−x0∥,0} |     |       |
|     |     |          |           |         |              | 2            |          |      | (cid:80)n  |         | 0            |     |       |
|     |     |          |           | j=1     |              | σ            |          |      |            |         |              |     |       |
|     |     |          |           |         |              | j            |          |      |            | j=1     | σ2           |     |       |
|     |     |          |           |         |              |              |          | = m∗ |            |         | j            | .   | (C.6) |
|     |     | (cid:32) | (cid:114) |         |              |              | (cid:33) |      | 0(cid:114) |         |              |     |       |
|     |     |          |           |         |              |              |          |      |            | max2{m∗ | −C∥xj−x0∥,0} |     |       |
|     |     |          | (cid:80)n | max2{m∗ | −C∥xj−x0∥,0} |              |          |      | (cid:80)n  |         |              |     |       |
|     |     | ϕ        | −         |         | 0            |              |          |      |            |         | 0            |     |       |
|     |     |          |           | j=1     |              | 2            |          |      |            | j=1     | σ 2          |     |       |
|     |     |          |           |         |              | σ j          |          |      |            |         | j            |     |       |
(cid:0)
Statement (iii). Below, we show d∗ ((w∗)⊤Y) = Φ (w∗)⊤Y/σ˜), where σ˜ =
RT
(cid:112)
2C2∥x −x ∥2/π −σ2 and w∗ = (1,0,...,0)⊤ is MMR optimal and satisfies (3.8) and (3.9).
|     | 1   | 0   | 1   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
d∗
Therefore, results in Theorem 3 apply. In particular, Lemma C.4 implies that defined in
linear
C∥x1−x0∥−ρ∗
(3.10) with ρ such that = Φ(−ρ∗/σ ), as well as any convex combination of d∗ and
|     |     |     |     |     |     |     | 1   |     |     |     |     |     | RT  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2C∥x1−x0∥
| d∗ , | are also | MMR | optimal. |     | Let |     |     |     |     |     |     |     |     |
| ---- | -------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
linear
|     |     |     |     |      |             |     | (cid:0) |     |      |     | (cid:1) |     |     |
| --- | --- | --- | --- | ---- | ----------- | --- | ------- | --- | ---- | --- | ------- | --- | --- |
|     |     |     |     | R := | min supU(θ) |     | 1{U(θ)  | ≥   | 0}−E |     | [d(Y)]  |     |     |
m(θ)
d∈Dn
θ∈Θ
| be the | minimax | value | of  | the problem |     | in the | running | example. |     |     |     |     |     |
| ------ | ------- | ----- | --- | ----------- | --- | ------ | ------- | -------- | --- | --- | --- | --- | --- |
Step 1: We show R ≤ C∥x −x ∥/2 because this bound is attained by d∗ (·). To see this, use
|        |        |       |            |         | 1    | 0     |      |           |     |         | RT  |     |     |
| ------ | ------ | ----- | ---------- | ------- | ---- | ----- | ---- | --------- | --- | ------- | --- | --- | --- |
| Step 2 | of the | proof | of Theorem |         | 3 to | write |      |           |     |         |     |     |     |
|        |        |       |            | (cid:0) |      |       |      |           |     | (cid:1) |     |     |     |
|        |        | R ≤   | supθ       | 1{θ     | ≥    | 0}−E  | [d∗  | ((w∗)⊤Y)] |     |         |     |     |     |
|        |        |       |            | 0       | 0    |       | m(θ) |           |     |         |     |     |     |
RT
θ∈Θ
|     |     |     |      |    |     |     |     |         |        |     |               |        |       |
| --- | --- | --- | ---- | --- | --- | --- | --- | ------- | ------ | --- | ------------- | ------- | ----- |
|     |     |     |      |     |     |     |     | (cid:0) |        |     |               | (cid:1) |       |
|     |     | =   | sup |     | sup |     | U∗  | 1{U∗    | ≥ 0}−E |     | [d∗ ((w∗)⊤Y)] | ,      | (C.7) |
γ
RT
|     |     |     | γ∈R | U∗∈[−k | w∗(−γ),k | w∗(γ)] |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ------ | -------- | ------ | --- | --- | --- | --- | --- | --- | --- |
where w∗ = (1,0,...,0)⊤ and k (γ) is defined in (A.5) and calculated as
w∗
|     |     |     |     | sup | θ   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0
|     |     |     |     | s.t. | |θ −θ | | ≤ | C∥x | −x ∥, | i,j | = 0,...,n, |     |     | (C.8) |
| --- | --- | --- | --- | ---- | ----- | --- | --- | ----- | --- | ---------- | --- | --- | ----- |
|     |     |     |     |      | i     | j   | i   | j     |     |            |     |     |       |
|     |     |     |     |      | θ =   | γ.  |     |       |     |            |     |     |       |
1
58

As ∥x − x ∥ ≤ ∥x − x ∥ for all j = 1,...,n, the linear program (C.8) admits a simple solution
| 1   | 0   | j   | 0   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
k (γ) = γ +C∥x −x ∥. Therefore, (C.7) can be further written as
| w∗  |     | 0        | 1   |     |     |     |         |        |     |               |          |     |       |
| --- | --- | -------- | --- | --- | --- | --- | ------- | ------ | --- | ------------- | -------- | --- | ----- |
|     |     | (cid:32) |     |     |     |     |         |        |     |               | (cid:33) |     |       |
|     |     |          |     |     |     |     | (cid:0) |        |     |               | (cid:1)  |     |       |
|     | sup |          |     | sup |     | U∗  | 1{U∗    | ≥ 0}−E |     | [d∗ ((w∗)⊤Y)] | ,        |     | (C.9) |
γ
RT
γ∈R U∗∈[γ−C∥x0−x1∥,γ+C∥x0−x1∥]
| (w∗)⊤Y |     | N(γ,σ2). |     |     |     |     |     |     |     |     |     |     |     |
| ------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
where ∼ Applying Stoye (2012a) with k = C∥x −x ∥ and σ = σ , we conclude
|     |     |     | 1   |     |     |     |     |     |     | 0 1 | 1   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:112)
that when C∥x −x ∥ > π/2·σ , d∗ ((w∗)⊤Y) solves the minimax problem
|     | 1      | 0        |     | 1   | RT  |     |         |      |        |             |          |     |     |
| --- | ------ | -------- | --- | --- | --- | --- | ------- | ---- | ------ | ----------- | -------- | --- | --- |
|     |        | (cid:32) |     |     |     |     |         |      |        |             | (cid:33) |     |     |
|     |        |          |     |     |     |     | (cid:0) |      |        |             | (cid:1)  |     |     |
|     | minsup |          |     | sup |     |     | U∗      | 1{U∗ | ≥ 0}−E | [d((w∗)⊤Y)] |          |     |     |
γ
d∈D γ∈R
U∗∈[γ−C∥x0−x1∥,γ+C∥x0−x1∥]
| and the value | of  | (C.9) | equals C∥x | −x  | ∥/2. |     |     |     |     |     |     |     |     |
| ------------- | --- | ----- | ---------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
0 1
| Step | 2:  |     |     |     |     |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
R ≥ C∥x −x ∥/2 because this value is attained by setting (θ ,...,θ ) = 0:
|     |     | 1   | 0       |     |     |        |     |      |         | 1   | n   |     |     |
| --- | --- | --- | ------- | --- | --- | ------ | --- | ---- | ------- | --- | --- | --- | --- |
|     |     |     | R ≥ min |     | sup | θ (1{θ | ≥   | 0}−E | [d(Y)]) |     |     |     |     |
|     |     |     |         |     |     | 0      | 0   |      | 0       |     |     |     |     |
d∈Dnθ∈Θ:θ=(θ0,0)
|     |     |     |       |     | (cid:8)  |     |               |     |     | (cid:9)  |     |     |     |
| --- | --- | --- | ----- | --- | -------- | --- | ------------- | --- | --- | -------- | --- | --- | --- |
|     |     |     | = min | max | I(0)(1−E |     | [d(Y)]),I(0)E |     |     | [d(Y)] , |     |     |     |
|     |     |     |       |     |          |     | 0             |     | 0   |          |     |     |     |
d∈Dn
E
where the last line used I(0) = −I(0). This minimum is attained by any rule with [d(Y)] = 1/2,
0
| and its value | equals | I(0)/2 | = C∥x | −x  | ∥/2. |     |     |     |     |     |     |     |     |
| ------------- | ------ | ------ | ----- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
1 0
As E [d∗ ((w∗)⊤Y)] = 1/2, the last step above also verifies (3.8). Optimality of d∗ in Step 1
| 0               | RT  |     |     |     |     |     |     |     |     |     |     | RT  |     |
| --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| verified (3.9). |     |     |     |     |     |     |     |     |     |     |     |     |     |
Statement (iv). Using that x is a unique nearest neighbor, we have that, for µ close to 0,
1
I(µ) = µ +C∥x −x ∥. This is clearly differentiable at µ = 0 and Theorem 3(iii) therefore applies.
| 1         | 1   | 0           |     |     |     |     |     |     |     |     |     |     |     |
| --------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C.4 Proof | of  | Proposition |     |     | 2   |     |     |     |     |     |     |     |     |
Let k = C∥x −x ∥, σ = σ , and recall w∗ = (1,0,...0)⊤. Denote by π (γ) :=
|                    | 1   | 0                 |        | 1   |           |        |          |                   |              |          |               | RT  |     |
| ------------------ | --- | ----------------- | ------ | --- | --------- | ------ | -------- | ----------------- | ------------ | -------- | ------------- | --- | --- |
| (cid:104) (cid:16) |     | (cid:17)(cid:105) |        |     | (cid:104) |        | (cid:16) | (cid:17)(cid:105) |              |          |               |     |     |
| E (w∗)⊤Y           |     |                   |        |     | E         |        | (w∗)⊤Y   |                   |              |          |               |     |     |
| δ∗                 |     | and               | π (γ)  | :=  |           | δ∗     |          |                   | the expected | adoption | probabilities |     | of  |
| γ RT               |     |                   | linear |     | γ         | linear |          |                   |              |          |               |     |     |
59

δ∗ and δ∗ , respectively, where (w∗)⊤Y ∼ N(γ,σ) for γ ∈ R. Algebra shows:
RT linear
 
γ (cid:90) 1 (cid:18) 2ρ∗x−ρ∗ −γ (cid:19)
π
RT
(γ) = Φ
√k
, π
linear
(γ) = 1− Φ
σ
dx,
π 0
2
 
1 γ 1 (cid:20) (cid:18) ρ∗ −γ (cid:19) (cid:18) −ρ∗ −γ (cid:19)(cid:21)
π(1)(γ) = ϕ , π(1) (γ) = Φ −Φ ,
RT √k √k linear 2ρ∗ σ σ
π π
2 2
 
γ γ 1 (cid:20) 1 (cid:18) ρ∗ +γ (cid:19) 1 (cid:18) ρ∗ −γ (cid:19)(cid:21)
π(2)(γ) = − ϕ , π(2) (γ) = ϕ − ϕ .
RT (cid:18) (cid:19)3 √k linear 2ρ∗ σ σ σ σ
√k π
π 2
2
Due to symmetry, we only need to focus on γ ≥ 0.
Step 1: We show that, for γ ≥ 0,
R (δ∗ ,γ) = (γ +k)(1−π (γ))
w∗ RT RT
R (δ∗ ,γ) = (γ +k)(1−π (γ)).
w∗ linear linear
By inspection of
R (δ∗ ,γ) = max{(γ +k)(1−π (γ)),(k −γ)π (γ)},
w∗ RT RT RT
this is obviously true when γ ≥ k. As π (γ) is strictly increasing and concave in γ with π (k) < 1,
RT RT
π (0) = 1 and π(1)(0) = 1 , one has π (γ) ≤ γ+k, implying
RT 2 2k RT 2k
max{(γ +k)(1−π (γ)),(k −γ)π (γ)} = (γ +k)(1−π (γ))
RT RT RT
for 0 ≤ γ < k as well. Analogous arguments reveal the same for δ∗ .
linear
Step 2: By step 1, it suffices to compare π (γ) and π (γ). Write
RT linear
(cid:90) (cid:18) (cid:19)
x−γ
π (γ)−π (γ) = [δ∗ (x)−δ∗ (x)]ϕ dx.
linear RT linear RT σ
Consider first sign changes of δ∗ (x)−δ∗ (x). Recall that (i) δ∗ (0) = δ∗ (0) = 1, (ii) δ∗ is
linear RT linear RT 2 linear
piecewiselinearandattainsvaluesδ∗ (x) = 0forx < −ρ∗ andδ∗ (x) = 1forx > ρ∗, (iii)δ∗ (x)
linear linear RT
is strictly convex on (−∞,0), strictly concave on (0,∞), and its range is (0,1). This implies that
δ∗ (x)−δ∗ (x) has at most three sign changes. By Karlin (1957, Theorem 3), π (γ)−π (γ)
linear RT linear RT
60

then has at most three sign changes as well. Moreover, 0 must be a point of sign change because
| π      | (0) | = π | (0) | and π | (−γ)−π |     | (−γ) | = −(π |        | (γ)−π | (γ)). |     |     |     |     |
| ------ | --- | --- | --- | ----- | ------ | --- | ---- | ----- | ------ | ----- | ----- | --- | --- | --- | --- |
| linear |     | RT  |     |       | linear |     | RT   |       | linear |       | RT    |     |     |     |     |
Step 3: We show that π (γ) > π (γ) for all γ > 0 sufficiently large. To see this,
|      |          |          |        |                    |        | linear |                   | RT                 |     |       |              |            |      |                    |     |
| ---- | -------- | -------- | ------ | ------------------ | ------ | ------ | ----------------- | ------------------ | --- | ----- | ------------ | ---------- | ---- | ------------------ | --- |
|      |          |          |        | (cid:104) (cid:16) |        |        | (cid:17)(cid:105) |                    |     |       |              |            |      |                    |     |
|      |          |          | E      |                    | (w∗)⊤Y |        |                   | (cid:0)γ−ρ∗(cid:1) |     |       | (cid:112)πσ. |            |      | (cid:0)γ−ρ∗(cid:1) |     |
| note | π        | (γ)      | ≥      | 1                  |        | ≥ ρ∗   | =                 | Φ                  |     | and k | >            | It follows | that | Φ                  | >   |
|      | linear   |          |        | γ                  |        |        |                   |                    | σ   |       | 2            |            |      | σ                  |     |
|      | (cid:32) | (cid:33) |        |                    |        |        |                   |                    |     |       |              |            |      |                    |     |
|      | γ        |          |        |                    |        | k√ρ∗   |                   |                    |     |       |              |            |      |                    |     |
| Φ    |          | =        | π      | (γ) for            | all γ  | >      | .                 |                    |     |       |              |            |      |                    |     |
|      | √k       |          | linear |                    |        |        | πσ                |                    |     |       |              |            |      |                    |     |
k−
|     | π   |     |     |     |     |     | 2   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2
Step 4: Conclusions of Steps 2 and 3 imply that one of the following two must be true:
(i) π (γ)−π (γ) has exactly one sign change from “−” to “+” at 0, i.e., π (γ) ≥ π (γ)
|     |     | linear |     | RT       |            |     |        |      |     |     |     |     | linear |     | RT  |
| --- | --- | ------ | --- | -------- | ---------- | --- | ------ | ---- | --- | --- | --- | --- | ------ | --- | --- |
|     | for | all γ  | ≥ 0 | with the | inequality |     | strict | when | γ > | 0.  |     |     |        |     |     |
(ii) π (γ)−π (γ) has exactly three sign changes. In this case, the order of the sign changes
|     |     | linear |     | RT  |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
must be “− + −+”, and 0 must be a sign change from + to −. We then conclude that
π (γ) > π (γ) for all γ > γ, where γ is the unique number in (0,∞) such that π (γ) =
|     |     | linear |       | RT       |          |           |                    |          |     |     |     |     |     | linear |     |
| --- | --- | ------ | ----- | -------- | -------- | --------- | ------------------ | -------- | --- | --- | --- | --- | --- | ------ | --- |
|     |     |        |       | (cid:32) | (cid:33) |           |                    |          |     |     |     |     |     |        |     |
|     |     |        |       |          |          | (cid:82)1 | (cid:16) 2ρ∗x−ρ∗−γ | (cid:17) |     |     |     |     |     |        |     |
|     | π   | (γ),   | i.e., | Φ −      | γ        | = Φ       |                    |          | dx. |     |     |     |     |        |     |
|     |     | RT     |       |          | √k       |           |                    |          |     |     |     |     |     |        |     |
|     |     |        |       |          |          | 0         |                    | σ        |     |     |     |     |     |        |     |
π
2
Step 5:
To determine which case applies, we study the sign of π (ε)−π (ε) for ε sufficiently
|       |     |       |      |     |     |     |     |     |     |     | linear | RT  |     |     |     |
| ----- | --- | ----- | ---- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- |
| close | to  | zero. | Note |     |     |     |     |     |     |     |        |     |     |     |     |
1
|     |     |     |     |     |     | π   | (0)    | = π | (0) = | ,   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     | linear | RT  |       |     |     |     |     |     |     |
2
1
|     |     |     |     |     |     | π(1) | (0)    | = π(1)(0) | =   | ,   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | ------ | --------- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |      | linear | RT        |     | 2k  |     |     |     |     |     |
|     |     |     |     |     |     | π(2) | (0)    | = π(2)(0) | =   | 0,  |     |     |     |     |     |
|     |     |     |     |     |     |      | linear | RT        |     |     |     |     |     |     |     |
ϕ(ρ∗ )
|     |     |     |          |           |     | π(3) | (0)     | = −                | σ   | ,         |     |     |     |     |     |
| --- | --- | --- | -------- | --------- | --- | ---- | ------- | ------------------ | --- | --------- | --- | --- | --- | --- | --- |
|     |     |     |          |           |     |      | linear  |                    | σ3  |           |     |     |     |     |     |
|     |     |     |          |           |     |      |         | (cid:32)(cid:112)π |     | (cid:33)3 |     |     |     |     |     |
|     |     |     |          |           |     |      | π(3)(0) | = −                | 2   | ϕ(0).     |     |     |     |     |     |
|     |     |     |          |           |     |      | RT      |                    | k   |           |     |     |     |     |     |
|     |     |     | (cid:18) | (cid:19)3 |     |      |         |                    |     |           |     |     |     |     |     |
Thus, if ϕ(ρ∗ ) √k ≤ σ3ϕ(0), we have π(3) (0) ≥ π(3)(0), implying π (ε) ≥ π (ε) for ε > 0
|     |     |     |     |     |     |     |     |        |     |     |     | linear | RT  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | ------ | --- | --- | --- |
|     |     | σ   |     | π   |     |     |     | linear |     | RT  |     |        |     |     |     |
2
sufficiently small. As a result, case (i) in Step 4 must hold. Otherwise, we have π(3) (0) < π(3)(0),
|     |     |     |     |     |     |     |     |     |     |     |     |     | linear | RT  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- |
implying π (ε) < π (ε) for ε > 0 sufficiently small, and case (ii) applies. This completes the
|     |     | linear |     | RT  |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
proof.
61

| C.5 Proof |     | of        | Proposition |     | 3   |          |     |     |     |          |     |     |     |
| --------- | --- | --------- | ----------- | --- | --- | -------- | --- | --- | --- | -------- | --- | --- | --- |
| First, we | may | calculate |             |     |     |          |     |     |     |          |     |     |     |
|           |     |           |             |     |     | (cid:20) |     |     |     | (cid:21) |     |     |     |
1
|     | R   | (d  | ,µ) | =   | sup | U(θ) | 1{U(θ) | ≥   | 0}− |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- |
r coin-flip
2
θ∈Θ,m(θ)=µ
|     |     |     |     |     | (cid:40) |     |     |     |     |     |     | (cid:41) |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | -------- | --- |
1
|     |     |     |     | =   | max | sup |     | U(θ), |     | sup | −U(θ) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | ----- | --- | --- |
2
|     |     |     |     |     | θ∈Θ,m(θ)=µ,U(θ)≥0 |     |     |     | θ∈Θ,m(θ)=µ,U(θ)≤0 |     |     |     |     |
| --- | --- | --- | --- | --- | ----------------- | --- | --- | --- | ----------------- | --- | --- | --- | --- |
1
|     |     |     |     |     | (cid:8) | (cid:8) | (cid:9) |               |     |     | (cid:9) |     |     |
| --- | --- | --- | --- | --- | ------- | ------- | ------- | ------------- | --- | --- | ------- | --- | --- |
|     |     |     |     | =   | max max | 0,I(µ)  |         | ,−min{0,I(µ)} |     |     |         |     |     |
2
1
|     |     |     |     | =   | max (cid:8) I(µ),−I(µ) |     | (cid:9) | .   |     |     |     |     | (C.10) |
| --- | --- | --- | --- | --- | ---------------------- | --- | ------- | --- | --- | --- | --- | --- | ------ |
2
Next, consider the MMR optimal rule d∗ that depends on the data only through (w∗)⊤Y and
| that satisfies | (3.8) | and | (3.9). | By  | (3.8) and | centrosymmetry |     |     | of   | Θ:         |                |                       |     |
| -------------- | ----- | --- | ------ | --- | --------- | -------------- | --- | --- | ---- | ---------- | -------------- | --------------------- | --- |
|                |       |     | (d∗,0) |     |           | (cid:2)        |     |     | 0}−E | (cid:2) d∗ | (cid:0) (w∗)⊤Y | (cid:1)(cid:3)(cid:3) |     |
|                |       | R   |        | =   | sup       | U(θ) 1{U(θ)    |     | ≥   |      |            |                |                       |     |
|                |       |     | r      |     |           |                |     |     |      | 0          |                |                       |     |
θ∈Θ,m(θ)=0
|     |     |     |     |     |     | (cid:20) |     |     |     | (cid:21) |     |     |     |
| --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | -------- | --- | --- | --- |
1
|     |     |     |     | =   | sup | U(θ) | 1{U(θ) | ≥   | 0}− |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- |
2
θ∈Θ,m(θ)=0
I(0)
|     |     |     |     | =   | .   |     |     |     |     |     |     |     | (C.11) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
2
| Thus, | for all | µ ∈    | M,µ | ̸= 0, note | we   | have |     |            |     |         |             |     |     |
| ----- | ------- | ------ | --- | ---------- | ---- | ---- | --- | ---------- | --- | ------- | ----------- | --- | --- |
|       |         |        |     |            | I(0) |      | 1   |            |     |         |             |     |     |
|       |         | (d∗,µ) |     | (d∗,0)     |      |      |     | (cid:8)    |     | (cid:9) |             |     |     |
|       | R       |        | ≤   | R          | =    | ≤    | max | I(µ),−I(µ) |     | =       | R (d        | ,µ) |     |
|       |         | r      |     | r          |      | 2    | 2   |            |     |         | r coin-flip |     |     |
where the first relation follows from the fact that d∗ is MMR optimal with (3.9) holding true,
the second relation follows from (C.11), the third relation follows from assumption (with the
inequality strict for some µ ∈ M), and the last relation follows from (C.10). We then conclude
that R (d∗,µ) ≤ R (d ,µ) for all µ ∈ M, with the inequality strict for those µ ∈ M such that
| r   |         | r   | coin-flip |     |     |     |     |     |     |     |     |     |     |
| --- | ------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | (cid:8) |     | (cid:9)   |     |     |     |     |     |     |     |     |     |     |
I(0) < max I(µ),−I(µ) . That is, d∗ dominates d in terms of R (d,µ).
|     |     |     |     |     |     |     |     | coin-flip |     |     | r   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- |
62

| C.6       | Proof | of    | Proposition |     |     | 4         |     |     |     |     |     |
| --------- | ----- | ----- | ----------- | --- | --- | --------- | --- | --- | --- | --- | --- |
| First, we | show  | that, | for any     | d ∈ | D   | , we have |     |     |     |     |     |
n,1
|     |     |     |     |     | supRc(d∗ |     |     | supRc(d,θ). |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | ----------- | --- | --- | --- |
|     |     |     |     |     |          |     | ,θ) | ≤           |     |     |     |
linear
|              |     |           |       |         | θ   |        |     |     | θ   |     |     |
| ------------ | --- | --------- | ----- | ------- | --- | ------ | --- | --- | --- | --- | --- |
| We establish |     | the above | claim | in      | two | steps. |     |     |     |     |     |
| Step         | 1:  | We show   | that  | for any | d   | ∈ D    | ,   |     |     |     |     |
n,1
c
|     |     |     |     |     | supRc(d,θ) |     | ≥   | R (d∗ | ,0).   |     |     |
| --- | --- | --- | --- | --- | ---------- | --- | --- | ----- | ------ | --- | --- |
|     |     |     |     |     |            |     |     | w∗    | linear |     |     |
θ
| Pick any | d ∈ | D . Note |     |     |     |     |     |     |     |     |     |
| -------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n,1
|     |     |     |     | supRc(d,θ) |     |     |       | c     |     | c      |     |
| --- | --- | --- | --- | ---------- | --- | --- | ----- | ----- | --- | ------ | --- |
|     |     |     |     |            |     | =   | sup R | (d,γ) | ≥ R | (d,0), |     |
|     |     |     |     |            |     |     |       | w∗    |     | w∗     |     |
|     |     |     |     | θ          |     | γ∈Γ |       |       |     |        |     |
w∗
where
|     |     |     |     |     | c     |     | (d,0)+E |     |                |     |     |
| --- | --- | --- | --- | --- | ----- | --- | ------- | --- | -------------- | --- | --- |
|     |     |     |     | R   | (d,0) | = R | w∗      |     | [c(d(Y))],     |     |     |
|     |     |     |     |     | w∗    |     |         |     | 0              |     |     |
| E   |     |     |     |     |       |     | (w∗)⊤Y  |     | N(γ,(w∗)⊤Σw∗). |     | ˜   |
and [·] denotes expectation with respect to ∼ As d ∈ D ⊂ D , we
| γ      |                    |     |                   |        |     |     |     |     |     | n,1 | n   |
| ------ | ------------------ | --- | ----------------- | ------ | --- | --- | --- | --- | --- | --- | --- |
|        | (cid:104) (cid:16) |     | (cid:17)(cid:105) |        |     |     |     |     |     |     |     |
| have E | d (w∗)⊤Y           |     | =                 | 1, and |     |     |     |     |     |     |     |
0
2
I(0)
|           |     |           |     |              | R   | (d,0) = | R         | (d∗    | ,0) = | .         |     |
| --------- | --- | --------- | --- | ------------ | --- | ------- | --------- | ------ | ----- | --------- | --- |
|           |     |           |     |              | w∗  |         | w∗        |        |       |           |     |
|           |     |           |     |              |     |         |           | linear |       | 2         |     |
| Moreover, | the | structure | of  | the constant |     | cost    | function  | is     | such  | that      |     |
|           |     |           |     |              |     |         | (cid:110) |        |       | (cid:111) |     |
(w∗)⊤Y
|     |     |     |     |     | c(d(Y)) | = c1 |     |     | ∈ (0,1) | .   |     |
| --- | --- | --- | --- | --- | ------- | ---- | --- | --- | ------- | --- | --- |
By the “least-randomizing” property of d∗ established in Theorem 4,
linear
|     |     |     |     | (cid:16) |        | (cid:17) |       |     | (cid:16) | (cid:17) |     |
| --- | --- | --- | --- | -------- | ------ | -------- | ----- | --- | -------- | -------- | --- |
|     |     |     |     | d∗       | (w∗)⊤Y |          |       |     | (w∗)⊤Y   |          |     |
|     |     |     |     |          |        | ∈        | (0,1) | ⇒ d |          | ∈ (0,1). |     |
linear
| Conclude | that |     |     |     |     |           |     |       |        |     |     |
| -------- | ---- | --- | --- | --- | --- | --------- | --- | ----- | ------ | --- | --- |
|          |      |     |     |     | E   |           | E   | [c(d∗ |        |     |     |
|          |      |     |     |     |     | [c(d(Y))] | ≥   |       | (Y))]. |     |     |
|          |      |     |     |     | 0   |           |     | 0     | linear |     |     |
Therefore,
|     |     |     |     |     |     | c     |     | c (d∗ |        |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | ----- | ------ | --- | --- |
|     |     |     |     |     | R   | (d,0) | ≥ R |       | ,0),   |     |     |
|     |     |     |     |     |     | w∗    |     | w∗    | linear |     |     |
63

| and as a | result, |     |     |            |     |     |       |        |      |     |
| -------- | ------- | --- | --- | ---------- | --- | --- | ----- | ------ | ---- | --- |
|          |         |     |     | supRc(d,θ) |     |     | ≥ R c | (d∗    | ,0). |     |
|          |         |     |     |            |     |     | w∗    | linear |      |     |
θ
| Step | 2: We | show |     |     |     |     |     |     |     |     |
| ---- | ----- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
c
|     |     |     |     | R   | (d∗    | ,0) | = supRc(d∗ |     | ,θ).   |     |
| --- | --- | --- | --- | --- | ------ | --- | ---------- | --- | ------ | --- |
|     |     |     |     | w∗  | linear |     |            |     | linear |     |
θ
| To see this, | note |          |        |     |           |        |          |     |      |              |
| ------------ | ---- | -------- | ------ | --- | --------- | ------ | -------- | --- | ---- | ------------ |
|              |      | supRc(d∗ |        | ,θ) | ≤ supR(d∗ |        | ,θ)+supE |     |      | [c(d∗ (Y))]. |
|              |      |          | linear |     |           | linear |          |     | m(θ) | linear       |
|              |      | θ        |        |     | θ         |        |          | θ   |      |              |
By the fact that d∗ is MMR optimal for the risk without the cost function, we have
linear
| R(d∗ |        | I(0) |       |           |     |        |         |        |         |                |
| ---- | ------ | ---- | ----- | --------- | --- | ------ | ------- | ------ | ------- | -------------- |
| sup  | ,θ)    | = .  | Also  | note that |     |        |         |        |         |                |
| θ    | linear | 2    |       |           |     |        |         |        |         |                |
|      |        | supE | [c(d∗ | (Y))]     | =   | sup    | E [c(d∗ |        | (Y))] = | E [c(d∗ (Y))], |
|      |        | m(θ) |       | linear    |     |        | γ       | linear |         | 0 linear       |
|      |        | θ∈Θ  |       |           |     | γ∈Γ w∗ |         |        |         |                |
where the second equality follows by observing that (w∗)⊤Y is normally distributed and that
(w∗)⊤Y
| d∗ (Y) | ∈ (0,1) | when |     | ∈ (−ρ∗,ρ∗). |     | Thus, |     |     |     |     |
| ------ | ------- | ---- | --- | ----------- | --- | ----- | --- | --- | --- | --- |
linear
|     |     |          |        |     | I(0) |     |       |        |     | c         |
| --- | --- | -------- | ------ | --- | ---- | --- | ----- | ------ | --- | --------- |
|     |     | supRc(d∗ |        | ,θ) | ≤    | +E  | [c(d∗ | (Y))]  | =   | R (d∗ ,0) |
|     |     |          |        |     |      |     | 0     |        |     | w∗        |
|     |     |          | linear |     | 2    |     |       | linear |     | linear    |
θ
| But note | by definition, |     |     |          |     |        |     |       |        |     |
| -------- | -------------- | --- | --- | -------- | --- | ------ | --- | ----- | ------ | --- |
|          |                |     |     | supRc(d∗ |     |        |     | c (d∗ |        |     |
|          |                |     |     |          |     | ,θ)    | ≥ R |       | ,0).   |     |
|          |                |     |     |          |     | linear |     | w∗    | linear |     |
θ
| Then, conclude |     | that |     |     |     |     |     |     |     |     |
| -------------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
c
|     |     |     |     | supRc(d∗ |     | ,θ)    | = R | (d∗ | ,0).   |     |
| --- | --- | --- | --- | -------- | --- | ------ | --- | --- | ------ | --- |
|     |     |     |     |          |     | linear |     | w∗  | linear |     |
θ
| Conclusions | of steps   | 1 and | 2        | above | imply  |       |               |     |     |     |
| ----------- | ---------- | ----- | -------- | ----- | ------ | ----- | ------------- | --- | --- | --- |
|             |            |       | supRc(d∗ |       |        | ,θ) ≤ | supRc(d,θ),∀d |     | ∈   | D . |
|             |            |       |          |       | linear |       |               |     |     | n,1 |
|             |            |       |          | θ     |        |       | θ             |     |     |     |
| Next, we    | show that, | for   | any d    | ∈ D   | ,      |       |               |     |     |     |
n,2
|     |     |     |     | supRc(d∗ |     |     |       | supRc(d,θ). |     |     |
| --- | --- | --- | --- | -------- | --- | --- | ----- | ----------- | --- | --- |
|     |     |     |     |          |     |     | ,θ) ≤ |             |     |     |
linear
|     |     |     |     | θ   |     |     |     | θ   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
64

for all
|     |     |     | sup |            |     | g (µ)−I(0)/2 |     |     |
| --- | --- | --- | --- | ---------- | --- | ------------ | --- | --- |
|     |     |     |     | µ∈M,I(µ)>0 |     | w∗           |     |     |
|     |     |     | c ≤ |            |     |              |     | .   |
P {(−ρ∗,ρ∗)}
0
| To see this, | note we | already calculated |     |     |     |     |     |     |
| ------------ | ------- | ------------------ | --- | --- | --- | --- | --- | --- |
I(0)
|     |     | supRc(d∗ |        | ,θ) | =   | +E [c(d∗ |        | (Y))], |
| --- | --- | -------- | ------ | --- | --- | -------- | ------ | ------ |
|     |     |          | linear |     |     | 0        | linear |        |
2
θ
| where algebra | shows |         |        |     |           |           |            |                    |
| ------------- | ----- | ------- | ------ | --- | --------- | --------- | ---------- | ------------------ |
|               |       | E [c(d∗ |        |     | cE [1{d∗  |           |            |                    |
|               |       |         | (Y))]  | =   |           | (Y)       | ∈ (0,1)}]  |                    |
|               |       | 0       | linear |     | 0         | linear    |            |                    |
|               |       |         |        |     | (cid:104) | (cid:110) |            | (cid:111)(cid:105) |
|               |       |         |        | =   | cE 1      | (w∗)⊤Y    | ∈ (−ρ∗,ρ∗) |                    |
0
|     |     |     |     | =   | cP {(−ρ∗,ρ∗)}. |     |     |     |
| --- | --- | --- | --- | --- | -------------- | --- | --- | --- |
0
| In contrast, | note for | any d ∈ D | ,   |     |     |     |     |     |
| ------------ | -------- | --------- | --- | --- | --- | --- | --- | --- |
n,2
|     |           | supRc(d,θ) |     | ≥ inf  | supRc(d,θ) |     | = supRc(d∗,θ), |     |
| --- | --------- | ---------- | --- | ------ | ---------- | --- | -------------- | --- |
|     |           |            |     | d∈Dn,2 |            |     |                | 0   |
|     |           | θ          |     |        | θ          |     | θ              |     |
|     | (cid:110) | (cid:111)  |     |        |            |     |                |     |
where d∗ = 1 (w∗)⊤Y ≥ 0 . That is, d∗ is the best threshold rule among all linear threshold rules
| 0   |     |     |     | 0   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
that depends on data only via (w∗)⊤Y. As d∗ is non-fractional, algebra shows
0
|     |     | supRc(d∗,θ) |     | = supR(d∗,θ) |     | =          | sup | g (µ), |
| --- | --- | ----------- | --- | ------------ | --- | ---------- | --- | ------ |
|     |     |             | 0   |              | 0   |            |     | w∗     |
|     |     | θ           |     | θ            |     | µ∈M,I(µ)>0 |     |        |
(cid:16) (cid:17)
w⊤µ
where g (µ) = I(µ)Φ −√ is also defined in the proof for Theorem 3(iii). Therefore, as long
w
w⊤Σw
as
|     |     |     | sup |            |     | g (µ)−I(0)/2 |     |     |
| --- | --- | --- | --- | ---------- | --- | ------------ | --- | --- |
|     |     |     |     | µ∈M,I(µ)>0 |     | w∗           |     |     |
|     |     |     | c ≤ |            |     |              |     | ,   |
P {(−ρ∗,ρ∗)}
0
| we have, | for all d ∈ D | ,   |     |     |     |     |     |     |
| -------- | ------------- | --- | --- | --- | --- | --- | --- | --- |
n,2
|     |     |     | supRc(d∗ |     | ,θ) | ≤ supRc(d,θ). |     |     |
| --- | --- | --- | -------- | --- | --- | ------------- | --- | --- |
linear
|                |           |                | θ   |     |     | θ   |     |     |
| -------------- | --------- | -------------- | --- | --- | --- | --- | --- | --- |
| This completes | the proof | of Proposition |     | 4.  |     |     |     |     |
65

| C.7   | Additional |     |        | Results |     |             |     |         |     |     |     |     |     |     |
| ----- | ---------- | --- | ------ | ------- | --- | ----------- | --- | ------- | --- | --- | --- | --- | --- | --- |
| C.7.1 | Profiled   |     | Regret |         | in  | the Running |     | Example |     |     |     |     |     |     |
In the running example, consider w∗-profiled regret, recalling that w∗ = (1,0)⊤. By the definition
| in (B.1), | the | w∗-profiled |     |     | regret | function | of  | a rule | d ∈ | D equals |     |     |     |     |
| --------- | --- | ----------- | --- | --- | ------ | -------- | --- | ------ | --- | -------- | --- | --- | --- | --- |
2
|     |     |     |      |       |     |     |     |      | (cid:0) |     | 0}−E |        | (cid:1) |     |
| --- | --- | --- | ---- | ----- | --- | --- | --- | ---- | ------- | --- | ---- | ------ | ------- | --- |
|     |     |     | R w∗ | (d,γ) | =   | sup |     | U(θ) | 1{U(θ)  | ≥   |      | [d(Y)] | .       |     |
m(θ)
|               |     |     |      |          | θ∈Θs.t. | m1(θ)=γ |     |     |     |     |     |     |     |     |
| ------------- | --- | --- | ---- | -------- | ------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
| Specifically, |     | we  | look | at three | rules:  |         |     |     |     |     |     |     |     |     |
((w∗)⊤Y)
|         |     |               |     |     |     | d           |     | =   | d (Y   | ) = 1{Y | ≥   | 0}  |     |     |
| ------- | --- | ------------- | --- | --- | --- | ----------- | --- | --- | ------ | ------- | --- | --- | --- | --- |
|         |     |               |     |     |     | 0           |     |     | 0      | 1       | 1   |     |     |     |
|         |     |               |     |     |     | d∗ ((w∗)⊤Y) |     | =   | d∗ (Y  | )       |     |     |     |     |
|         |     |               |     |     |     | RT          |     |     | RT     | 1       |     |     |     |     |
|         |     |               |     |     |     | d∗ ((w∗)⊤Y) |     | =   | d∗     | (Y )    |     |     |     |     |
|         |     |               |     |     |     | linear      |     |     | linear | 1       |     |     |     |     |
| defined | in  | (3.7)-(3.11). |     |     |     |             |     |     |        |         |     |     |     |     |
As these rules depend on data only via (w∗)⊤Y, for d ∈ {d ,d∗ ,d∗ } we can write
0
|     |     |     |     |       |     |         |         |      |         |     |      | RT linear |         |     |
| --- | --- | --- | --- | ----- | --- | ------- | ------- | ---- | ------- | --- | ---- | --------- | ------- | --- |
|     |     |     |     |       |     |         |         |      | (cid:0) |     | 0}−E |           | (cid:1) |     |
|     |     |     | R   | (d,γ) | =   | sup     |         | U(θ) | 1{U(θ)  |     | ≥    |           | [d(Y )] |     |
|     |     |     |     | w∗    |     |         |         |      |         |     |      | m1(θ)     | 1       |     |
|     |     |     |     |       |     | θ∈Θs.t. | m1(θ)=γ |      |         |     |      |           |         |     |
0}−E
|     |     |     |     |     | =   |        | sup      |        | U∗(1{U∗ |     | ≥   | [d(Y | )]), |     |
| --- | --- | --- | --- | --- | --- | ------ | -------- | ------ | ------- | --- | --- | ---- | ---- | --- |
|     |     |     |     |     |     |        |          |        |         |     |     | γ    | 1    |     |
|     |     |     |     |     |     | U∗∈[−k | w∗(−γ),k | w∗(γ)] |         |     |     |      |      |     |
where k (γ) is defined in (A.5), and (C.8) solves for k (γ) = γ + k, where k = C∥x − x ∥.
|            | w∗  |        |         |     |           |     |     |     |     | w∗  |     |     |     | 0 1 |
| ---------- | --- | ------ | ------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Therefore, |     | we may | further |     | calculate |     |     |     |     |     |     |     |     |     |
|            |     | R      | (d,γ)   |     |           |     |     |     |     |     |     |     |     |     |
w∗
|     |     | =   | sup |     | U∗(1{U∗ | ≥   | 0}−E | [d(Y | )]) |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | --- | ---- | ---- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |         |     |      | γ    | 1   |     |     |     |     |     |
U∗∈[γ−k,γ+k]
|     |     |      | (cid:40) |                   |     |        |     |      |      |                   |     |     | (cid:41) |     |
| --- | --- | ---- | -------- | ----------------- | --- | ------ | --- | ---- | ---- | ----------------- | --- | --- | -------- | --- |
|     |     |      |          |                   |     | U∗(1−E |     |      |      |                   |     |     | −U∗E     |     |
|     |     | =max |          |                   | sup |        |     | [d(Y | )]), |                   | sup |     | [d(Y )]  |     |
|     |     |      |          |                   |     |        |     | γ    | 1    |                   |     |     | γ 1      |     |
|     |     |      |          | U∗∈[γ−k,γ+k],U∗≥0 |     |        |     |      |      | U∗∈[γ−k,γ+k],U∗≤0 |     |     |          |     |

|     |     | (−γ |     | +k)E | [d(Y | )], |     |     |     |     |     | if γ < | −k, |     |
| --- | --- | ---- | --- | ---- | ---- | --- | --- | --- | --- | --- | --- | ------ | --- | --- |
|     |     |     |     |      | γ    | 1   |     |     |     |     |     |        |     |     |


|     |     |     |        | +k)(1−E |     |      |         |     | +k)E |      |      |       |          |     |
| --- | --- | --- | ------ | ------- | --- | ---- | ------- | --- | ---- | ---- | ---- | ----- | -------- | --- |
|     |     | =   | max{(γ |         |     | [d(Y | )]),(−γ |     |      | [d(Y | )]}, | if −k | ≤ γ ≤ k, |     |
|     |     |     |        |         |     | γ    | 1       |     |      | γ    | 1    |       |          |     |

 
|     |     | (γ | +k)(1−E |     |     | [d(Y )]), |     |     |     |     |     | if γ > | k.  |     |
| --- | --- | --- | ------- | --- | --- | --------- | --- | --- | --- | --- | --- | ------ | --- | --- |
|     |     |     |         |     | γ   | 1         |     |     |     |     |     |        |     |     |
66

|     |     |     |     |     |     |     |     |     | (cid:16) (cid:17) |     |     | (cid:0)(cid:112)πγ(cid:1) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----------------- | --- | --- | ------------------------- | --- | --- |
As Y ∼ N(γ,σ ), algebra shows E [d (Y )] = Φ γ , E [d∗ (Y )] = Φ , and
|     | 1   |     | 1      |       |     | γ        | 0 1        |     |      | γ RT          | 1             |                  |             |     |
| --- | --- | --- | ------ | ----- | --- | -------- | ---------- | --- | ---- | ------------- | ------------- | ---------------- | ----------- | --- |
|     |     |     |        |       |     |          |            |     | σ1   |               |               |                  | 2k          |     |
|     |     |     |        |       |     | (cid:18) | ρ∗(cid:19) |     |      | (cid:20)      |               |                  | (cid:21)    |     |
|     |     |     |        |       |     | γ −      |            | σ   | 1    | 1 (cid:16) ρ∗ | + γ (cid:17)2 | −1 (cid:16) ρ∗ − | γ (cid:17)2 |     |
|     |     | E   | [d∗    | (Y )] | = Φ |          |            | + 1 | √    | e −           | −e            |                  |             |     |
|     |     |     | γ      | 1     |     |          |            |     |      | 2 σ           | 1             | 2 σ              | 1           |     |
|     |     |     | linear |       |     | σ        |            | 2 ρ | ∗ 2π |               |               |                  |             |     |
1
|     |     |     |     |     | γ +ρ∗ | (cid:20) | (cid:18) ρ∗ | −γ  | (cid:19) | (cid:18) −ρ∗ | −γ (cid:19)(cid:21) |     |     |     |
| --- | --- | --- | --- | --- | ----- | -------- | ----------- | --- | -------- | ------------ | ------------------- | --- | --- | --- |
|     |     |     |     |     | +     |          | Φ           |     | −Φ       |              |                     | .   |     |     |
|     |     |     |     |     | 2ρ∗   |          |             | σ   |          | σ            |                     |     |     |     |
|     |     |     |     |     |       |          |             | 1   |          | 1            |                     |     |     |     |
Thew∗-profiledregretofthethreerulescanthenbecalculatedeasilyfollowingourcharacterizations
above.
| C.7.2 | Plot | of  | Profiled | Regret |     | for | the Plug-in |     | Rule |     |     |     |     |     |
| ----- | ---- | --- | -------- | ------ | --- | --- | ----------- | --- | ---- | --- | --- | --- | --- | --- |
It would be interesting to compare d∗ (Y ) to a plug-in rule based on an estimated version of
|     |     |     |     |     |     | linear | 1   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
[(cid:98)I,(cid:98)I],
I(µ). In the example, a natural such estimator would be where
|     |     |     | (cid:98)I = min | {µˆ | +C∥x |     | −x ∥}, |     | (cid:98)I = max | {µˆ | −C∥x | −x  | ∥}, |     |
| --- | --- | --- | --------------- | --- | ---- | --- | ------ | --- | --------------- | --- | ---- | --- | --- | --- |
|     |     |     |                 |     | i    | i   | 0      |     |                 | i   |      | i 0 |     |     |
|     |     |     | i=1,...,n       |     |      |     |        |     | i=1,...,n       |     |      |     |     |     |
and (µˆ ,...,µˆ ) is a constrained (to M) maximum likelihood estimator. Based on the estimated
|     | 1   | n   |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
[(cid:98)I,(cid:98)I]31,
| identified | set |     | a natural |     | plug-in | rule | is  | then |     |     |     |     |     |     |
| ---------- | --- | --- | --------- | --- | ------- | ---- | --- | ---- | --- | --- | --- | --- | --- | --- |

|     |     |     |     |     |     |     |     | 0, | (cid:98)I | < 0, |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---- | --- | --- | --- | --- |
 

(cid:98)I
|     |     |     |     |     | d   | (Y) | :=  |     | , otherwise, |     |     |     |     | (C.12) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- | --- | --- | --- | ------ |
plug-in
(cid:98)I−(cid:98)I

 1,
|     |     |     |     |     |     |     |     |     | (cid:98)I | > 0. |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | ---- | --- | --- | --- | --- |
We plot and compare the w∗-profiled regrets of d and other rules, including d∗ and d∗ .
|     |     |     |     |     |     |     |     |     | plug-in |     |     |     | linear | RT  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | ------ | --- |
See Figure 5 for details. Note d is not MMR optimal: its w∗-profiled regret at γ = 0 is slightly
plug-in
larger than the MMR value of the problem. The w∗-profiled regret curve of d is bell-shaped
plug-in
| and | similar | to that | of d∗ | .   |     |     |     |     |     |     |     |     |     |     |
| --- | ------- | ------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
linear
C.7.3 Verification of Theorem 1 for the Example in Section 4.1
By Theorem 1, it suffices to show that the statistical model in (4.1) and the welfare contrast
in (4.2) display nontrivial partial identification in the sense of Definition 2. Note the image of
31However, whenever d∗ randomizes, it is not necessarily the case that [(cid:98)I,(cid:98)I] contains zero.
linear
67

Figure 5: w∗-profiled regrets of d in (C.12) and other rules. The top left plot uses parameters
plug-in
of the running examples from Figure 1; the rest of the plots change the value of x while keeping
2
other parameters the same.
68

(m (θ),m (θ))⊤ in this example is defined as
1 2
(cid:110) (cid:111)
M = (µ ,µ )⊤ ∈ R2|m (θ) = µ ,m (θ) = µ ,θ ∈ Θ .
1 2 1 1 2 2
The restrictions on p(0) and p(1) are: p(1) ∈ [0,1], p(0) ∈ [0,1], p(1) ≥ p(0) and p(1) + α ≤
1. Without any additional shape restrictions on MTE(·), any functions from [0,1] to [−1,1] are
compatible with the model. Hence, we can deduce that
(cid:110) (cid:111)
M = (µ ,µ )⊤ ∈ R2|µ ∈ [−µ ,µ ],0 ≤ µ ≤ 1−α .
1 2 1 2 2 2
The identified set of U(θ) is then
I(µ ,µ ) = {u ∈ R|U(θ) = u,m (θ) = µ ,m (θ) = µ ,θ ∈ Θ},for all (µ ,µ )⊤ ∈ M.
1 2 1 1 2 2 1 2
with extrema
(cid:40) (cid:41)
m (θ) m (θ) 1 (cid:90) p(1)+α
1 1
I(µ ,µ ) = sup − + MTE(v)dv
1 2
α+m (θ) m (θ) α+m (θ)
m1(θ)=µ1,m2(θ)=µ2,θ∈Θ 2 2 2 p(1)
(cid:40) (cid:41)
µ µ 1 (cid:90) p(1)+α
1 1
= − + sup MTE(v)dv
α+µ µ α+µ
2 2 2 p(1)
µ µ α
1 1
= − + ,
α+µ µ α+µ
2 2 2
and similarly
µ µ α
1 1
I(µ ,µ ) = − − .
1 2
α+µ µ α+µ
2 2 2
(cid:110) (cid:111)
Let S = (µ ,µ )⊤ ∈ M : µ ∈ (−µ ,µ ),µ ̸= 0 . We can verify that for any (µ ,µ )⊤ ∈ S,
1 2 1 2 2 2 1 2
µ µ α µ µ α
1 1 1 1
I(µ ,µ ) = − − < 0 < − + = I(µ ,µ ).
1 2 1 2
α+µ µ α+µ α+µ µ α+µ
2 2 2 2 2 2
Therefore, the statistical model in (4.1) and the welfare contrast in (4.2) exhibit nontrivial partial
identification as defined in 2, and Theorem 1 applies to the example in Section 4.1.
69

References
| Adjaho, | C.  | and | T. Christensen |     |     |         |             |     |       |           |     |          |       |          |
| ------- | --- | --- | -------------- | --- | --- | ------- | ----------- | --- | ----- | --------- | --- | -------- | ----- | -------- |
|         |     |     |                |     |     | (2022): | “Externally |     | Valid | Treatment |     | Choice,” | arXiv | preprint |
arXiv:2205.05561.
Anderson, T. and H. Rubin (1949): “Estimation of the Parameters of a Single Equation in a
Complete System of Stochastic Equations,” The Annals of Mathematical Statistics, 20, 46–63.
Andrews, I. and A. Mikusheva (2022): “GMM is Inadmissible Under Weak Identification,”
| arXiv | preprint | arXiv:2204.12462. |     |     |     |     |     |     |     |     |     |     |     |     |
| ----- | -------- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Aradillas Fernández, A., J. Blanchet, J. L. Montiel Olea, C. Qiu, J. Stoye, and
L. Tan
(2024): “ϵ-Minimax Solutions of Statistical Decision Problems via the Hedge Algorithm,”
.
Aradillas Fernández, A., J. L. Montiel Olea, C. Qiu, J. Stoye, and S. Tinda
(2024): “Robust Bayes Treatment Choice with Partial Identification,” Discussion paper, Cornell
University.
| Athey,        | S.  | and | S.       | Wager |         |     |            |     |        |          |      |               |     |        |
| ------------- | --- | --- | -------- | ----- | ------- | --- | ---------- | --- | ------ | -------- | ---- | ------------- | --- | ------ |
|               |     |     |          |       | (2021): |     | “Efficient |     | policy | learning | with | observational |     | data,” |
| Econometrica, |     | 89, | 133–161. |       |         |     |            |     |        |          |      |               |     |        |
Ben-Michael, E., D. J. Greiner, K. Imai, and Z. Jiang (2025): “Safe policy learning through
extrapolation: Application to pre-trial risk assessment,” Journal of the American Statistical
| Association, |     | in press.    |     |             |     |              |         |      |            |          |      |            |     |             |
| ------------ | --- | ------------ | --- | ----------- | --- | ------------ | ------- | ---- | ---------- | -------- | ---- | ---------- | --- | ----------- |
| Ben-Michael, |     | E.,          | K.  | Imai,       | and | Z. Jiang     |         |      |            |          |      |            |     |             |
|              |     |              |     |             |     |              | (2024): |      | “Policy    | learning | with | asymmetric |     | utilities,” |
| Journal      | of  | the American |     | Statistical |     | Association, |         | 119, | 3045–3058. |          |      |            |     |             |
| Berger,      | J.  |              |     |             |     |              |         |      |            |          |      |            |     |             |
(1985): Statistical decision theory and Bayesian analysis, Springer.
| Bhattacharya, |     | D.  | and | P.  | Dupas |         |            |     |         |            |     |           |     |            |
| ------------- | --- | --- | --- | --- | ----- | ------- | ---------- | --- | ------- | ---------- | --- | --------- | --- | ---------- |
|               |     |     |     |     |       | (2012): | “Inferring |     | welfare | maximizing |     | treatment |     | assignment |
under budget constraints,” Journal of Econometrics, 167, 168–196.
| Canner, | P.  | L.  |     |     |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(1970): “Selecting One of Two Treatments when the Responses are Dichotomous,”
| Journal  | of  | the American |       | Statistical |         | Association, |             | 65, | 293–306.   |         |     |           |     |     |
| -------- | --- | ------------ | ----- | ----------- | ------- | ------------ | ----------- | --- | ---------- | ------- | --- | --------- | --- | --- |
| Casella, | G.  | and          | R. L. | Berger      |         |              |             |     |            |         |     |           |     |     |
|          |     |              |       |             | (2002): |              | Statistical |     | inference, | Thomson |     | Learning. |     |     |
Chamberlain, G. (2000): “Econometric applications of maxmin expected utility,” Journal of
| Applied | Econometrics, |     |     | 15, 625–644. |     |     |     |     |     |     |     |     |     |     |
| ------- | ------------- | --- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
——— (2011): “Bayesian Aspects of Treatment Choice,” in The Oxford Handbook of Bayesian
| Econometrics, |        | Oxford |              | University | Press. |         |     |         |     |         |        |       |      |          |
| ------------- | ------ | ------ | ------------ | ---------- | ------ | ------- | --- | ------- | --- | ------- | ------ | ----- | ---- | -------- |
| Chen,         | H. and | P.     | Guggenberger |            |        |         |     |         |     |         |        |       |      |          |
|               |        |        |              |            |        | (2024): |     | “A note | on  | minimax | regret | rules | with | multiple |
treatments in finite samples,” Discussion paper, The Pennsylvania State University.
Christensen, T., H. R. Moon, and F. Schorfheide (2022): “Optimal Discrete Decisions
when Payoffs are Partially Identified,” arXiv preprint arXiv:2204.11748.
70

| Clarke, | F.  | H.      |     |              |     |               |     |           |     |       |     |     |     |     |     |
| ------- | --- | ------- | --- | ------------ | --- | ------------- | --- | --------- | --- | ----- | --- | --- | --- | --- | --- |
|         |     | (1990): |     | Optimization |     | and nonsmooth |     | analysis, |     | SIAM. |     |     |     |     |     |
D’Adamo, R. (2021): “Orthogonal Policy Learning Under Ambiguity,” arXiv preprint
arXiv:2111.10904.
| Daskalakis, |     | C., | S. Skoulakis, |     |     | and M. | Zampetakis |     |         |     |                 |     |     |             |     |
| ----------- | --- | --- | ------------- | --- | --- | ------ | ---------- | --- | ------- | --- | --------------- | --- | --- | ----------- | --- |
|             |     |     |               |     |     |        |            |     | (2021): |     | “The complexity |     | of  | constrained |     |
min-max optimization,” in Proceedings of the 53rd Annual ACM SIGACT Symposium on Theory
| of Computing, |     | 1466–1478. |     |     |     |     |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Dehejia (2005): “Program evaluation as a decision problem,” Journal of Econometrics, 125, 141–
173.
| Diegert,     | P., | M.  | A. Masten,   |       | and   | A. Poirier   |                   |         |            |              |         |          |               |      |      |
| ------------ | --- | --- | ------------ | ----- | ----- | ------------ | ----------------- | ------- | ---------- | ------------ | ------- | -------- | ------------- | ---- | ---- |
|              |     |     |              |       |       |              |                   | (2022): | “Assessing |              | omitted | variable |               | bias | when |
| the controls |     | are | endogenous,” |       | arXiv | preprint     | arXiv:2206.02303. |         |            |              |         |          |               |      |      |
| Dvoretzky,   |     | A., | A.           | Wald, | and   | J. Wolfowitz |                   |         |            |              |         |          |               |      |      |
|              |     |     |              |       |       |              |                   | (1951): |            | “Elimination |         | of       | Randomization |      | in   |
Certain Statistical Decision Procedures and Zero-Sum Two-Person Games,” The Annals of
| Mathematical |     | Statistics, |     | 22, | 1 – 21. |     |     |     |     |     |     |     |     |     |     |
| ------------ | --- | ----------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Ferguson, T. (1967): Mathematical Statistics: A Decision Theoretic Approach, vol. 7, Academic
| Press         | New            | York.  |            |          |          |                   |         |          |           |               |     |                |            |          |     |
| ------------- | -------------- | ------ | ---------- | -------- | -------- | ----------------- | ------- | -------- | --------- | ------------- | --- | -------------- | ---------- | -------- | --- |
| Giacomini,    |                | R. and | T.         | Kitagawa |          |                   |         |          |           |               |     |                |            |          |     |
|               |                |        |            |          |          | (2021):           | “Robust | Bayesian |           | Inference     | for | Set-Identified |            | Models,” |     |
| Econometrica, |                | 89,    | 1519–1556. |          |          |                   |         |          |           |               |     |                |            |          |     |
| Guggenberger, |                |        | P. and     | J.       | Huang    |                   |         |          |           |               |     |                |            |          |     |
|               |                |        |            |          |          | (2025):           | “On     | the      | numerical | approximation |     |                | of minimax | regret   |     |
| rules         | via fictitious |        | play,”     | arXiv    | preprint | arXiv:2503.10932. |         |          |           |               |     |                |            |          |     |
Hansen, B. E. (2022): Econometrics, Princeton University Press.
| Heckman, | J.  | J.  | and | E. J. | Vytlacil |         |     |        |              |     |           |     |        |          |     |
| -------- | --- | --- | --- | ----- | -------- | ------- | --- | ------ | ------------ | --- | --------- | --- | ------ | -------- | --- |
|          |     |     |     |       |          | (1999): |     | “Local | instrumental |     | variables | and | latent | variable |     |
models for identifying and bounding treatment effects,” Proceedings of the National Academy of
| Sciences, | 96, | 4730–4734. |     |     |     |     |     |     |     |     |     |     |     |     |     |
| --------- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
——— (2005): “Structural equations, treatment effects, and econometric policy evaluation 1,”
| Econometrica, |     | 73, | 669–738.   |     |        |         |     |              |     |     |             |     |           |         |     |
| ------------- | --- | --- | ---------- | --- | ------ | ------- | --- | ------------ | --- | --- | ----------- | --- | --------- | ------- | --- |
| Hirano,       | K.  | and | J.         | R.  | Porter |         |     |              |     |     |             |     |           |         |     |
|               |     |     |            |     |        | (2009): |     | “Asymptotics |     | for | statistical |     | treatment | rules,” |     |
| Econometrica, |     | 77, | 1683–1701. |     |        |         |     |              |     |     |             |     |           |         |     |
——— (2020): “Asymptotic analysis of statistical decision rules in econometrics,” in Handbook of
Econometrics, Volume 7A, ed. by S. N. Durlauf, L. P. Hansen, J. J. Heckman, and R. L. Matzkin,
| Elsevier, | vol. | 7 of | Handbook |     | of Econometrics, |     | 283–354. |     |     |     |     |     |     |     |     |
| --------- | ---- | ---- | -------- | --- | ---------------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Ida, T., T. Ishihara, K. Ito, D. Kido, T. Kitagawa, S. Sakaguchi, and S. Sasaki (2022):
“Choosing Who Chooses: Selection-Driven Targeting in Energy Rebate Programs,” Tech. rep.,
| National | Bureau |     | of Economic |     | Research. |     |     |     |     |     |     |     |     |     |     |
| -------- | ------ | --- | ----------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Imbens, G. W. and J. D. Angrist (1994): “Identification and Estimation of Local Average
71

| Treatment |     | Effects,” | Econometrica, |     |     | 467–475. |     |     |     |     |
| --------- | --- | --------- | ------------- | --- | --- | -------- | --- | --- | --- | --- |
Ishihara, T. and T. Kitagawa (2021): “Evidence Aggregation for Treatment Choice,”
ArXiv:2108.06473 [econ.EM], https://doi.org/10.48550/arXiv.2108.06473.
| Kallus, | N.  | and | A. Zhou |     |     |     |     |     |     |     |
| ------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
(2018): “Confounding-robust policy improvement,” Advances in neural
| information |     | processing |     | systems, | 31. |     |     |     |     |     |
| ----------- | --- | ---------- | --- | -------- | --- | --- | --- | --- | --- | --- |
| Karlin,     | S.  |            |     |          |     |     |     |     |     |     |
(1957): “Pólya type distributions, II,” The Annals of Mathematical Statistics, 28, 281–
308.
| Karlin, | S.  | and | H. Rubin |     |     |     |     |     |     |     |
| ------- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
(1956): “The theory of decision procedures for distributions with
monotone likelihood ratio,” The Annals of Mathematical Statistics, 272–299.
Khan, M. A., K. P. Rath, and Y. Sun (2006): “The Dvoretzky-Wald-Wolfowitz Theorem
and Purification in Atomless Finite-action Games,” International Journal of Game Theory, 34,
91–104.
Kido, D.
(2022): “Distributionally Robust Policy Learning with Wasserstein Distance,” arXiv
| preprint |     | arXiv:2205.04637. |     |     |     |     |     |     |     |     |
| -------- | --- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- |
——— (2023): “Locally Asymptotically Minimax Statistical Treatment Rules Under Partial
| Identification,” |     |     | arXiv | preprint | arXiv:2311.08958. |     |     |     |     |     |
| ---------------- | --- | --- | ----- | -------- | ----------------- | --- | --- | --- | --- | --- |
Kitagawa, T., S. Lee, and C. Qiu (2022): “Treatment Choice with Nonlinear Regret,” arXiv
| preprint |     | arXiv:2205.08586. |     |     |     |     |     |     |     |     |
| -------- | --- | ----------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Kitagawa, T., S. Sakaguchi, and A. Tetenov (2021): “Constrained classification and policy
| learning,” |     | arXiv         | preprint.         |          |               |                      |     |                              |     |     |
| ---------- | --- | ------------- | ----------------- | -------- | ------------- | -------------------- | --- | ---------------------------- | --- | --- |
| Kitagawa,  |     | T. and        | A. Tetenov(2018): |          |               |                      |     |                              |     |     |
|            |     |               |                   |          |               | “Whoshouldbetreated? |     | Empiricalwelfaremaximization |     |     |
| methods    |     | for treatment |                   | choice,” | Econometrica, |                      | 86, | 591–616.                     |     |     |
———(2021): “Equality-MindedTreatmentChoice,” Journal of Business Economics and Statistics,
39, 561–574.
| Kitagawa, |     | T. and | G.  | Wang |     |     |     |     |     |     |
| --------- | --- | ------ | --- | ---- | --- | --- | --- | --- | --- | --- |
(2020): “Who should get vaccinated? Individualized allocation of
| vaccines |     | over SIR | network,” |     | arXiv | preprint. |     |     |     |     |
| -------- | --- | -------- | --------- | --- | ----- | --------- | --- | --- | --- | --- |
Lehmann, E. L. and G. Casella(1998): Theory of point estimation,SpringerScience&Business
| Media, | second | ed. |     |     |     |     |     |     |     |     |
| ------ | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Lehmann, E. L. and J. P. Romano (2005): Testing statistical hypotheses, vol. 3, Springer.
| Lei, L., | R.       | Sahoo,            | and | S.  | Wager |         |         |                |               |             |
| -------- | -------- | ----------------- | --- | --- | ----- | ------- | ------- | -------------- | ------------- | ----------- |
|          |          |                   |     |     |       | (2023): | “Policy | Learning under | Biased Sample | Selection,” |
| arXiv    | preprint | arXiv:2304.11735. |     |     |       |         |         |                |               |             |
Manski, C. F. (2000): “Identification problems and decisions under ambiguity: empirical analysis
of treatment response and normative analysis of treatment choice,” Journal of Econometrics, 95,
415–442.
72

——— (2004): “Statistical treatment rules for heterogeneous populations,” Econometrica, 72, 1221–
1246.
——— (2005): Social choice with partial knowledge of treatment response, Princeton University
Press.
——— (2007a): Identification for prediction and decision, Harvard University Press.
——— (2007b): “Minimax-regret treatment choice with missing outcome data,” Journal of
| Econometrics, | 139, | 105–115. |     |     |     |     |
| ------------- | ---- | -------- | --- | --- | --- | --- |
——— (2020): “Towards credible patient-centered meta-analysis,” Epidemiology.
——— (2021): “Econometrics for decision making: Building foundations sketched by Haavelmo and
| Wald,” | Econometrica, | 89, 2827–2853. |     |     |     |     |
| ------ | ------------- | -------------- | --- | --- | --- | --- |
——— (2024): “Identification and Statistical Decision Theory,” Econometric Theory, 1–17.
Manski, C. F. and A. Tetenov (2007): “Admissible treatment rules for a risk-averse planner
with experimental data on an innovation,” Journal of Statistical Planning and Inference, 137,
1998–2010.
Mattner, L. (1993): “Some incomplete but boundedly complete location families,” The Annals of
| Statistics, | 2158–2162. |     |     |     |     |     |
| ----------- | ---------- | --- | --- | --- | --- | --- |
Mbakop, E. and M. Tabord-Meehan (2021): “Model selection for treatment choice: Penalized
| welfare | maximization,” | Econometrica, | 89, 825–848. |     |     |     |
| ------- | -------------- | ------------- | ------------ | --- | --- | --- |
Menzel, K. (2023): “Transfer Estimates for Causal Effects across Heterogeneous Sites,” arXiv
| preprint | arXiv:2305.01435. |        |             |                |              |               |
| -------- | ----------------- | ------ | ----------- | -------------- | ------------ | ------------- |
| Mogstad, | M., A. Santos,    | and A. | Torgovitsky |                |              |               |
|          |                   |        |             | (2018): “Using | instrumental | variables for |
inference about policy relevant treatment parameters,” Econometrica, 86, 1589–1619.
| Mogstad, | M. and | A. Torgovitsky |                         |     |               |                   |
| -------- | ------ | -------------- | ----------------------- | --- | ------------- | ----------------- |
|          |        |                | (2018): “Identification | and | extrapolation | of causal effects |
with instrumental variables,” Annual Review of Economics, 10, 577–613.
| Müller, | U. K. |     |     |     |     |     |
| ------- | ----- | --- | --- | --- | --- | --- |
(2011): “Efficient tests under a weak convergence assumption,” Econometrica, 79,
395–435.
Parmigiani, G. (1992): “Minimax, information and ultrapessimism,” Theory and Decision, 33,
241–252.
Rockafellar, R. T. (1997): Convex analysis, vol. 11, Princeton university press.
| Sadler, | E.  |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- |
(2015): “Minimax and the value of information,” Theory and Decision, 78, 575–586.
Savage, L. (1951): “The theory of statistical decision,” Journal of the American Statistical
| Association, | 46, 55–67. |     |     |     |     |     |
| ------------ | ---------- | --- | --- | --- | --- | --- |
| Schlag,      | K. H.      |     |     |     |     |     |
(2006): “ELEVEN - Tests needed for a Recommendation,” Tech. rep., European
University Institute Working Paper, ECO No. 2006/2, https://cadmus.eui.eu/bitstream/
73

handle/1814/3937/ECO2006-2.pdf.
Skorohod, A. V. (2012): Integration in Hilbert space, vol. 79, Springer Science & Business Media.
Stoye, J. (2007): “Minimax Regret Treatment Choice With Incomplete Data and many
| Treatments,” | Econometric | Theory, | 23, 190–199. |     |     |
| ------------ | ----------- | ------- | ------------ | --- | --- |
——— (2009a): “Minimax regret treatment choice with finite samples,” Journal of Econometrics,
151, 70–81.
——— (2009b): “Partial identification and robust treatment choice: an application to young
| offenders,” | Journal | of Statistical | Theory and | Practice, | 3, 239–254. |
| ----------- | ------- | -------------- | ---------- | --------- | ----------- |
——— (2012a): “Minimax regret treatment choice with covariates or with limited validity of
| experiments,” | Journal | of Econometrics, | 166, | 138–156. |     |
| ------------- | ------- | ---------------- | ---- | -------- | --- |
——— (2012b): “New perspectives on statistical decisions under ambiguity,” Annu. Rev. Econ., 4,
257–282.
| Tetenov, | A.  |     |     |     |     |
| -------- | --- | --- | --- | --- | --- |
(2012): “Statistical treatment choice based on asymmetric minimax regret criteria,”
| Journal | of Econometrics, | 166, | 157–165. |     |     |
| ------- | ---------------- | ---- | -------- | --- | --- |
Wald, A. (1950): Statistical Decision Functions, New York: Wiley.
Yata, K.
(2023): “Optimal Decision Rules Under Partial Identification,” ArXiv:2111.04926
| [econ.EM], | https://doi.org/10.48550/arXiv.2111.04926. |     |     |     |     |
| ---------- | ------------------------------------------ | --- | --- | --- | --- |
| Yu, G. and | P. Kouvelis                                |     |     |     |     |
(1995): “On min-max optimization of a collection of classical discrete
optimization problems,” in Minimax and applications, Springer, 157–171.
74