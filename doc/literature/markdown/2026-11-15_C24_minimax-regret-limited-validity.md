# 2026-11-15_C24_minimax-regret-limited-validity

Source: https://stoye.economics.cornell.edu/docs/CeMMAP-Stoye.pdf

Extraction: PyMuPDF text, PDF page numbers are 1-based; formulas may need PDF verification.

## PDF page 1

Minimax Regret Treatment Choice with Covariates or with
Limited Validity of Experiments
Jörg Stoye∗
Cornell University
April 25, 2011
Abstract
This paper continues the investigation of minimax regret treatment choice initiated by Manski
(2004). Consider a decision maker who must assign treatment to future subjects after observing
outcomes experienced in a sample. A certain scoring rule is known to achieve minimax regret
in simple versions of this decision problem. I investigate its sensitivity to perturbations of the
decision environment in realistic directions. They are: (i) Treatment outcomes may be inﬂuenced
by a covariate whose eﬀect on outcome distributions is bounded (in one of numerous probability
metrics). This is interesting because introduction of a covariate with unrestricted eﬀects leads
to a pathological result. (ii) The experiment may have limited validity, for example because of
selective noncompliance or because the sampling universe is a potentially selective subset of the
treatment population. Thus, even large samples may generate misleading signals. These problems
are formalized via a “bounds” approach that turns the problem into one of partial identiﬁcation.
In both scenarios, small but positive perturbations leave the minimax regret decision rule
unchanged. Thus, minimax regret analysis is not knife-edge dependent on ignoring certain aspects
of realistic decision problems. Indeed, it recommends to entirely disregard covariates whose eﬀect
is believed to be positive but small, as well as small enough amounts of missing data or selective
attrition. All ﬁndings are ﬁnite sample results derived by game theoretic analysis.
Keywords: Finite sample theory, statistical decision theory, minimax regret, treatment re-
sponse, treatment choice.
∗Paper prepared for the CeMMAP conference on Identiﬁcation and Decisions in honor of Charles Manski’s 60
birthday. For useful comments, I thank audiences at that conference as well as at Arizona, Collegio Carlo Alberto, Duke,
NYU, Texas-Austin, UCLA, UCSD, Virginia, and Yale, and especially a guest editor and two anonymous referees. I
also thank audiences at the Cowles Foundation and ISIPTA 07 (Prague) for comments on older work superseded by this
paper. Part of the paper was written while visiting the Cowles Foundation, whose hospitality is gratefully acknowledged.
Address: Jörg Stoye, Department of Economics, Cornell University, Uris Hall, Ithaca, NY 14853, stoye@cornell.edu.
1


## PDF page 2

1
Introduction
One recent focus of Charles Manski’s research is to apply statistical decision theory, and in particular
the minimax regret criterion, to problems of treatment choice (Manski (2000, 2004, 2006, 2007a, 2007b,
2009); Brock and Manski (2011)). This has spawned a small but active literature1 with numerous
results, not all of which were positive. In particular, Stoye’s (2009a) ﬁndings on covariates — to be
elaborated below — appear discouraging.
This paper provides new results that may be considered better news. I reconsider a stylized model
of sample-based treatment assignment, variations of which were previously investigated by Canner
(1970) and in a number of recent papers (Hirano and Porter (2009), Manski (2004), Schlag (2006),
Stoye (2009a), Tetenov (2009a)). Minimax regret treatment rules for this problem are known and, by
and large, intuitively reasonable. It is also known, however, that an apparently modest modiﬁcation
of the decision problem, namely the introduction of an observable covariate, induces a pathological
result (Stoye (2009a)). Minimax regret then recommends to treat subjects with diﬀerent covariate
values as if they were sampled from completely unrelated populations; in the extreme, this leads to a
“no-data rule” that completely ignores sample information. This ﬁnding raises at least two questions:
Can we redeem minimax regret when there are covariates? More generally, are the minimax regret
recommendations previously discovered overly dependent on certain simpliﬁcations made in the stylized
problem?
I investigate this question by analyzing two modiﬁcations of the problem. First, a covariate is
introduced, but its eﬀect on potential outcome distributions is bounded in some distance metric (a
menu of such metrics is oﬀered). Second, the assumption that the experiment under consideration
has perfect internal as well as external validity is relaxed. Internal validity is weakened by allowing
for selective noncompliance or misclassiﬁcation. External validity is weakened by allowing sampling
populations to diﬀer from treatment populations. The second class of modiﬁcations turn the decision
problem into one of partial identiﬁcation, that is, the average treatment eﬀect’s sign and thus the
identity of the optimal treatment need not be identiﬁed.
The extensions have some notable features in common. The perturbations of the decision problem
can be scaled from zero (i.e. no perturbation) to very large, and a suﬃciently large perturbation will
induce some pathology, mostly in the form of a no-data rule. Yet both cases also lead to very strong
“local robustness” results: For any sample size , there exists a positive (albeit of order (−12)) size
of the perturbation such that the ﬁnite sample minimax regret treatment rule is completely unchanged.
Thus, while there are many directions in which the treatment choice problem could be generalized,
1Other than references cited below, see Brock (2006) and Stoye (2007).
Minimax regret was also independently
reconsidered by Bergemann and Schlag (2007, 2008), Eozenou et al. (2006), and Chamberlain (2000).
2


## PDF page 3

minimax regret is locally insensitive to generalization in some salient such directions. The result is
especially welcome in the case of covariates, where existing results seem to spell serious trouble.
All ﬁndings are ﬁnite sample results derived by analysis of a ﬁctitious game between the decision
maker and a malicious Nature. In contrast, Manski (2004) used large deviations inequalities to ﬁnd
ﬁnite sample bounds on regret. These bounds can be very slack; see the web appendix of Stoye (2009a)
for numerical illustrations. Hirano and Porter (2009) show how to conduct asymptotic analysis of treat-
ment choice problems through local experiments. They explicitly exThis approach is complementary
to the discovery of global ﬁnite sample results and motivates one of the experiments analyzed below.
The remainder of this paper is structured as follows. Section 2 sets up the decision problem and
recapitulates a rather general “benchmark result” that amalgamates previous work. It is the sensitivity
of this result that will be examined. Section 3 does so for covariates, section 4 for limitations of the
validity of experiments. Section 5 concludes. While intuitions for most results are given in the text,
all technical arguments are collected in an appendix.
2
Setting the Stage
2.1
The Decision Problem
The decision problem is mostly as in Manski (2004), and notation mostly follows Stoye (2009a). A
decision maker must assign one of two treatments ∈{01} to members of a treatment population
. Each member of the treatment population has a response function () : {01} →Y that maps
treatments onto outcomes.2
The population is a probability space (Σ) and is “large” in the
sense that is uncountable and () = 0 for all . The decision maker cannot distinguish between
members of , hence from her point of view, assigning treatment induces a random variable 
(the potential outcome) with distribution (()). We will focus on the distribution (01) as
the unknown quantity. Speciﬁcally, a state of the world will be identiﬁed with (01), which is
partially characterized by a couplet (01) = E(01). The set S collects feasible states of the world.
Notation will later be extended to accommodate modiﬁcations of the problem.
The decision maker has access to data generated by a statistical experiment. Two such experiments
will be considered.
2An important limitation of the setup is that the notation implies the “Stable Unit Treatment Value Assumption”
(SUTVA), i.e. outcomes experienced by one individual may not depend on treatment received by others, as would be the
case with externalities or general equilibrium eﬀects. Manski (2010) shows how to extend partial identiﬁcation analysis
of treatment eﬀects to the case where this fails. Combining these ﬁndings with statistical decision theory is an interesting
question for further research.
3


## PDF page 4

Binomial experiment:
This experiment precisely models sampling of binary random variables.
Thus, Y= {01} and S= ∆{01}2, the set of distributions over {01}2.
The sample space
is Ω= ({01} × {01})with typical element = ()
=1. I mostly take to be known,
although the generalization to being a random variable with known distribution is conceptually
simple and will be established along the way to proposition 6(ii). Conditional on a realization , 
is distributed Bernoulli with parameter . The sampling distribution of , in turn, depends on the
sample design. The following designs will be considered:
• Matched pairs: is even, and {12} = {0101}.
• Independent Randomization: is odd or even, and {12} are i.i.d. realizations of
Bernoulli variables with parameter 12 (i.e., independent tosses of fair coins).
• Constrained Randomization:
is odd or even, and {12} is equally likely to be
{0101} or {1010}.
• Free Treatment Assignment: is odd or even, and within-sample treatment assignment is a
choice variable: The decision maker can choose the distribution of ()
=1 from the set ∆{01}
of distributions over {01}.3
The binomial experiment is more general than one might at ﬁrst think. Substantively, the real
restriction is that a priori bounds on treatment outcomes exist, are known, and coincide across treat-
ments. Restricting them to lie in [01] is then a normalization. The additional restriction to binary
outcomes can be justiﬁed by appealing to a “binary randomization” technique due to Schlag (2006).4
Speciﬁcally, one can deﬁne treatment rules for non-binary outcomes by ﬁrst replacing every observed
outcome with one realization of a binary, mean-preserving spread of itself and then operating rules
deﬁned for binary outcomes. This leaves intact minimax regret values and can, therefore, be used to
ﬁnd minimax regret eﬃciency bounds as well as decision rules that attain them.
Gaussian experiment:
In this experiment, Y= [01], thus S= ∆[01]2, the set of (Borel-
measurable) distributions on [01]2. The sample space is Ω= R, and the decision maker observes
3This excludes sequential sample designs, i.e. within-sample treatment assignment cannot depend on lagged (in terms
of ) realizations. The according extension of this section’s benchmark problem is actually easy; in particular, nothing
is to be gained by sequential design. Making the case is not worth the eﬀort for this paper’s purpose, however, because
the same extension of the more complex problems considered later is diﬃcult.
4More precisely, the technique was ﬁrst applied to statistical treatment choice by Schlag (2006); it had been inde-
pendently discovered for related problems by Cucconi (1968), Gupta and Hande (1992), and Schlag (2003). See Stoye
(2009a) for an elaboration in this paper’s notation.
4


## PDF page 5

a single realization of a signal distributed according to (1 −02), where 2 0 is known.5
Intuitively, the signal estimates the welfare contrast 1 −0. While analysis of this experiment will
nominally generate ﬁnite sample results, its motivation lies in asymptotic approximation. Two exam-
ples are as follows:
• Consider a sequence of binomial experiments with independent randomization and →∞as
well as a corresponding sequence of true states that imply (01) = (+ 0
√
+ 1
√
)
for some ∈(01) and (01) ∈R2. With a leap of faith that is justiﬁed by proposition 1 below,
assume that the signal actually used by the decision maker is equivalent to a single realization
of a variable distributed binomially with parameters ((1 + 1
√
−0
√
)2). Then
√
(−12)
→((1 −0) 214) = (1 −01), thus the experiments are increasingly
well approximated by the Gaussian one with 2 = 1 and a true state of the world that implies
(01) = (01).
• Consider the binomial experiment but with “testing an innovation,” that is, with known 0. Then
there is only one reasonable sampling scheme, namely to assign all subjects to treatment 1. Under
this scheme, it does not require any leap of faith to see that the signal can be summarized as a
binomial random variable with parameters (1). Fix 0 ∈(01) and consider a sequence
of such experiments where 1 = 0 + 1
√
for some 1 ∈R.
Then
√
(−0)
→
(1(0(1 −0))), thus the Gaussian approximation applies again.
Both examples use localizations that are natural because they keep the decision problem nontrivial
in the limit, which is why they were suggested by Hirano and Porter (2009). More generally, Hirano
and Porter (2009) show that the Gaussian experiment is the appropriate limit experiment for many
experiments, most of which will not be amenable to ﬁnite sample analysis. Indeed, one important
example is “testing an innovation” as just described, which was analyzed by Manski (2004), Manski
and Tetenov (2007), Stoye (2009a), and Tetenov (2009b). An extension of these analyses along this
paper’s lines appears elusive (and not for lack of trying on this author’s part), but they are covered
by the Gaussian limit experiment.
Assume that if were known, the decision maker would maximize expected outcomes, thus she
would assign all subjects to = 1 if 1 0, to = 0 if 1 0, and she would be indiﬀerent if
0 = 1. While this can capture risk aversion (might be a utility), it does presumes a utilitarian
social welfare function. Of course, the decision maker does not know ; the challenge is to appropriately
use the signal . Formally, the decision maker may specify a statistical treatment rule : Ω7→[01]
5Compactiﬁcation of Y is a simple way of ensuring that expectations, and the diﬀerences of expectations that enter
the deﬁnition of minimax regret below, are well deﬁned.
5


## PDF page 6

that maps possible sample realizations onto treatment assignments () ∈[01], where the value
of is interpreted as probability of assigning treatment 1. Nonrandomized decision rules take values
only in {01}, but randomization is allowed and will be used. The set of all decision rules will be
denoted by D. In the case of free treatment assignment, the decision maker can additionally specify
an assignment scheme in ∆{01}before applying to the resultant sample; this extension will be
suppressed in notation for simplicity. Finally, is called a no-data rule if it is constant on Ω(in words,
if no sample information is used).
The expected outcome generated by given is
() = 0 (1 −E()) + 1E()
where expectations are taken with respect to the sampling distribution of . Seen as a function of
, () is (the negative of) the risk function of treatment rule . Absent an objective distribution
on , attempts to optimize () induce a decision problem under ambiguity (Manski (2000)). The
two most prominent resolutions of this problem are the Bayesian approach, i.e. to rank decision rules
according to
R
(), where is a prior on S (see Chamberlain (2011) for an elucidation and
Dehejia (2005) for an application to treatment choice) and the maximin utility approach, i.e. to rank
decision rules according to min∈S (). Manski (2004) initiated reconsideration of minimax regret
in this context. To understand this criterion, ﬁrst deﬁne the regret incurred by decision rule in state
,
() = max
∈D () −()
the diﬀerence between the expected outcome induced by and the outcome that could have been
achieved, had been known. Minimax regret is a maximin ranking with respect to regret loss, thus it
recommends to pick
∗∈arg min
∈D max
∈S ()
if such a ∗exists, as is the case in most examples below. Minimax regret was originally introduced
by Savages’s (1951) reading of Wald (1950); see Stoye (2009c) for further references on history, axiom-
atizations, and applications. In order to avoid redundancy, I will jump directly to the core result that
is this paper’s starting point.
2.2
Existing Results
Exact solutions to the above treatment choice problems are available for both maximin utility and
minimax regret. Indeed, one motivation for investigating minimax regret is a pathology of maximin
utility: Every decision rule achieves maximin utility because min∈S () = 0 for all , generated if
0 = 1 = 0, a degeneracy problem that was diagnosed already by Savage (1954) and, for the present
6


## PDF page 7

problem or close variations of it, by Hirano and Porter (2009), Manski (2004), Schlag (2006), and Stoye
(2009a).6 Minimax regret avoids this trap.
For the binomial experiment, deﬁne
() ≡
⎧
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎩
0
0
12
= 0
1
0

where

≡
1(1 −12) −0(0 −12)
∝
[# (observed successes of treatment 1) + # (observed failures of treatment 0)]
−[# (observed successes of treatment 0) + # (observed failures of treatment 1)]
with the number of sample subjects assigned to treatment , a sample mean that conditions on
= , and the convention that (−12) = 0 if = 0. Thus, treatment is assigned according to
the sign of the score , with even randomization if = 0. To get an intuition for this, note that
E= 1 −0, that is, is an unbiased estimator of the average treatment eﬀect (ATE) and
its sign therefore a reasonable estimator of the better treatment’s identity. Indeed, if sample design is
by either matched pairs or constrained randomization, then simpliﬁes to
() ≡
⎧
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎩
0
1 0
12
1 = 0
1
1 0

Finally, for the normal experiment, ≡1{0}. Recall that can be intuited as estimating
1 −0, thus is really very similar to .
The following result is an amalgam of Canner (1970), Hirano and Porter (2009), Schlag (2006),
Stoye (2009a), and Tetenov (2009a).7
Proposition 1 (i) In the binomial experiment, let sample design be any of matched pairs, constrained
randomization, or independent randomization. Then achieves minimax regret.
6In the abstract, the same types of examples can be constructed for minimax regret (Parmigiani (1992)). They do
not seem to occur naturally in models of treatment choice; although, see the section on covariates below.
7Part (i) is found in Canner (1970, for matched pairs), Stoye (2009a, for matched pairs and independent random-
ization), and is also a corollary of results in Schlag (2006, for matched pairs and constrained randomization). Part (ii)
minimally expands on Schlag (2006), who recommends constrained randomization. Part (iii) follows from results in both
Hirano and Porter (2009) and Tetenov (2009a). Part (i) of the corollary was independently established in Stoye (2009a)
and Schlag (2006), and both parts of the corollary were generalized by Tetenov (2009a).
7


## PDF page 8

(ii) In the binomial experiment, let sample design be a choice variable. Then minimax regret is
achieved by any of matched pairs (if is even), constrained randomization, and independent random-
ization in conjunction with .
(iii) In the Gaussian experiment, achieves minimax regret.
Corollary 2 (i) The binomial decision problem has value
()
=
max
∈[121]
⎧
⎨
⎩(2−1)
X
2
µ0

¶
(1 −)0−
⎫
⎬
⎭
0
=
max
∈N{≤: is odd}
where (0) = 12.
(ii) The Gaussian decision problem has value
() = max
∆∈[01]
©
∆Φ(−∆; 02)
ª

where Φ
¡
·; 2¢
is the normal c.d.f. with indicated parameters.
Proposition 1 establishes that in the benchmark problem, minimax regret is achieved by rather
reasonable looking decision rules.8 An important technique to establish this kind of result is game
theoretic analysis (Wald (1945)). Consider a ﬁctitious zero-sum game in which the decision maker
picks a decision rule ∈D (possibly at random; note, though, that the result of any randomization
over decision rules can itself be expressed as element of D) and Nature picks a state of the world
(possibly at random, meaning that her strategy space is the set ∆S of priors over S). After
both players moved, is drawn according to , is drawn from according to the relevant sampling
scheme, and is operated on . The decision maker then pays max∈D ()−() to Nature. Any
Nash equilibrium (∗∗) of this game characterizes a minimax regret treatment rule ∗, and Nature’s
equilibrium strategy ∗can be interpreted as the least favorable prior that is implicitly selected by the
minimax regret criterion.
The least favorable priors underlying proposition 1 are as follows. () can be shown to depend
on only through (01), thus identify states with couplets (01). Then the least favorable prior
randomizes evenly over two symmetric states (∗1 −∗) and (1 −∗∗), where computation of ∗
leads to the value functions provided in corollary 2.
8A remark on uniqueness: With sample designs ﬁxed, these rules are unique up to subtleties about tie-breaking.
However, there are many sampling schemes other than the ones stated that, together with , achieve minimax regret
if sample design is a choice parameter.
8


## PDF page 9

3
Introducing Covariates
3.1
A Problem with Minimax Regret
Most real-world economic decision and prediction problems involve covariates, and the according mod-
iﬁcation of the benchmark problem is of obvious interest. Thus, assume that some covariate ∈X
is observable for both sample and treatment subjects. Then the decision maker can attempt to (im-
plicitly) estimate the mean regression (01) = E(01|= ) and can provide accordingly
conditioned treatment recommendations.
While this section’s main result, proposition 3 below, applies under very weak assumptions on ,
I will focus on two cases to simplify the subsequent discussion. First, assume that X has ∞
elements, a case that will be called “discrete ” henceforth, and that the distribution () is known.
(Analysis of the Gaussian experiment will be limited to this case.) This also covers the case of ﬁnitely
many discrete covariates 1; these can be thought of as one discrete covariate supported on
X1 × × X.
Second, assume that is distributed uniformly on X = [01], understood to be
endowed with the Borel sigma-algebra. This case is reasonably general because it could reﬂect an
inverse quantile transformation. Importantly, knowledge of the distribution of is presumed however.
In either case, a state of the world is a (measurable) function that takes covariate values into
conditional distributions of potential outcomes = (01|= ). For simplicity, henceforth let
(01) denote a random variable distributed according to . If is discrete, states reduce to
vectors ((01))∈X of length .
Complete speciﬁcation of the problem also requires state spaces and signals.
Initially consider
a state space that embodies no substantive restriction on the eﬀect of .
For the binomial ex-
periment, this state space collects all (measurable) mappings from X into ∆{01}2, specializing to
S= ×
=1∆{01}2 if is discrete. A sample then collects realizations (), where the
distributions of both and depend on the sample design and is an independent realization of
. For the Gaussian experiment, the state space is S= ×
=1∆[01]2, and a signal ∈Rcol-
lects covariate-speciﬁc signals 
distributed according to (1−02
), where 2
= 2Pr(= )
for some known ; this is the pattern of variances that would arise if a large sample were random with
respect to .
A statistical treatment rule maps samples into (measurable) treatment assignment functions
: X 7→[01], where () denotes the probability with which treatment 1 is assigned to sub-
jects with covariate if signal was observed. For discrete , this specializes to () ∈[01].
A treatment rule’s risk function is () =
R
(0(1 −E()) + 1E()) (), and regret is
() = max∈D () −() as before.
An obvious question is whether in this extended problem, minimax regret is achieved by pooling
9


## PDF page 10

observations across covariates, by conditioning on covariates, or by something in between. The intuitive
trade-oﬀis between the resolution of a decision rule and its sensitivity to sampling variation. Using
large deviations bounds, Manski (2004) discovered that a lower bound on regret incurred by pooling
exceeds an upper bound incurred by conditioning on covariates for rather small sample sizes. The
tentative conclusion was that prevailing practice errs in the direction of too much pooling.
Stoye (2009a) re-analyzed the issue in terms of ﬁnite sample regret and found that Manski’s result
merely approximates a much stronger, and pathological, one. Minimax regret recommends to conduct
inference separately for all values of all available covariates, even if this leads to empty sample cells.
This conclusion extends to cases of many sample cells and small samples, where the resulting decision
rule is essentially a no-data rule. Indeed, if is continuous, then a no-data rule achieves minimax
regret. This result reverses the thrust of previous ﬁndings, raising more questions about minimax
regret than about prevailing practice. It motivates this section’s analysis.
Here is an intuition for why the problem obtains.
Both Manski (2004) and Stoye (2009a) use
the maximally permissive state spaces just deﬁned. These accommodate priors under which and
0 are independent random variables, and Nature will choose just such priors in the ﬁctitious game.
Observations of treatment outcomes for covariate are then uninformative about potential outcomes
for covariate 0, thus treatment rules which are Bayes against said priors separate inference across
covariates. But the additive separability by covariate of () can be used to show that priors of this
sort, in turn, best respond to these decision rules. An alternative, non-game theoretic intuition is as
follows: Ceteris paribus, minimax regret selects for scenarios that make it hard to learn. Cross-covariate
learning is hardest if cross-covariate signals are vacuous, and uniform such learning is impossible for
continuous because the mean regressions (01) can be arbitrarily “wiggly” in .
However, these problems obtain because some perhaps exotic states are being contemplated. The
least favorable prior driving the above result places equal weight on states that render (01) and
(0010) equal and states that render them symmetrically opposed. Depending on the substantive
meaning of , the latter states can be highly implausible. Consider a medical trial in which the race of
sample subjects or, even worse, their date of birth is recorded. Clearly, there exists prior information
to the eﬀect that these covariates will matter only to a limited degree. The problem may, therefore, lie
with (technically) a too permissive state space that (substantively) reﬂects underspeciﬁcation of prior
information. One might hope that it can be alleviated by introducing plausible prior constraints. The
next subsection introduces such a constraint and shows that it can have dramatic eﬀects.
10


## PDF page 11

3.2
Limiting the Eﬀect of Covariates
This section’s core result allows for both discrete and continuous . The innovation is to shrink S by
restricting the eﬀect that can have on (). This will be done through bounding ||()(0)||,
where ||·|| can stand for one of several metrics.
I begin by analyzing the eﬀect of the following
assumption:
Assumption 1
|−0| ≤
for all 0 ∈X, ∈{01}.
Some such restriction will be exceedingly plausible in many cases. Consider again medical trials.
Researchers would probably be willing to bound the eﬀect of race on outcomes and to quite severely
bound the eﬀect of birthdays. At the same time, it will rarely be honest to bound a covariate’s eﬀect at
precisely zero. Even birthdays might have a very small eﬀect on reaction to medication (because they
proxy for season of birth), so that restricting their eﬀect to be exactly zero is likely an approximation.
This is why this section’s main result may be of some interest. In words, it states that for every ,
there exists that should be thought of as “small but positive” s.t. covariates whose cumulative eﬀect
can be bounded by should be completely ignored. A precise statement is somewhat more long-winded
and can be diﬀerentiated depending on how much of the sample design is exogenous.
Proposition 3 (i) Consider the binomial experiment. Let be discrete or continuous. Let 
be
the decision rule that mimics and ignores the existence of , thus 

() = () for all
().
If the sample design is any of matched pairs, constrained randomization, or independent
randomization, the sample is a simple random sample with respect to , and assumption 1 holds with
some ≤2(), then 
achieves minimax regret.
(ii) In part (i), if sample design is a choice variable, then any of matched pairs, constrained
randomization, and independent randomization in conjunction with 
achieves minimax regret. If
sample stratiﬁcation with respect to is a choice variable, simple random sampling with respect to 
achieves minimax regret. If both are choice variables, then simple random sampling with respect to 
in conjunction with any of matched pairs, constrained randomization, and independent randomization
and use of 
achieves minimax regret.
(iii) Consider the Gaussian experiment. Let 
be the decision rule that mimics and ignores
the existence of , thus 

() = ¡P
∈X 
Pr(= )
¢
for all (). If assumption 1 holds with
some ≤2(), then 
achieves minimax regret.
(iv) In all of (i)-(iii), if assumption 1 holds with some 1, then any no-data rule incurs strictly
more than minimax regret.
11


## PDF page 12

While the proof of this proposition involves some tedious algebra, there is an instructive intuition
to most of it. Consider the problem of maximizing (
), the regret incurred by a decision maker
who employs 
. Initially assume that there exist values 0 with 10yet 10 00, thus
the decision maker should ideally take the covariate into account. Deﬁne ()+ = max{0} and write
(
)
=
(1 −E
()) ·
Z
(1−0)+() + E
() ·
Z
(0−1)+()
≤
sup
∈X
(1−0) + sup
∈X
(0−1)
=
sup
0∈X
(1−0+ 00 −10)
(1)
=
sup
0∈X
(1−10
|
{z
}
≤
+ 00 −0
|
{z
}
≤
)
≤
2
where the ﬁrst inequality is true because both sup∈X (1−0) 0 and sup∈X (0−1) 0 by
assumption and E
() ∈[01]. Hence, if max∈S(
) is attained on a state where the decision
maker ought to make use of , then its value cannot exceed 2.
Yet in fact, max∈S(
) ≥() because by choosing states in which (01) is constant
across , Nature can mimic the least favorable prior from proposition 1. It follows that if ≤()2,
then Nature’s best responses to 
are supported on states s.t. (0−1) is constant in . In
addition, it can be shown that among such states, one can as well restrict attention to states in which
0and 1are constant. Hence, one best response among these states is the aforementioned prior
that renders 0and 1constant and entirely mimics the least favorable prior from proposition 1.
As 
, in turn, best responds to this prior, an equilibrium of the ﬁctitious game has been found.
This argument pretty much establishes the result for ≤()2. The improvement to ≤
2() obtains because the bound in (1) is far from tight. An improvement by a factor of 2 is rather
easily obtainable. The ﬁrst inequality in (1) separately bounds E
() and
³
1 −E
()
´
by 1, yet
in fact their sum equals 1, thus the ﬁrst line really displays a weighted average of R (1−0)+()
and
R
(0−1)+(). What’s more, inspection of the deﬁnition of reveals that
E
() ≥0 iﬀ
Z
1() ≥
Z
0() iﬀ
Z
(1−0)+() ≥
Z
(0−1)+()
thus the weighted average must favor the smaller of the integrals. One could easily formalize this
observation to improve the bound to . A more intricate exercise in functional analysis reveals that
if the maximum of (
) is achieved by a state s.t. both
R
(1−0)+() 0 and
R
(0−
1)+() 0, then — and only then — can its value be bounded at 2. Furthermore, this bound is
in general attainable and, therefore, best possible. The argument for the Gaussian experiment diﬀers
only in the algebraic detail of the functional analysis part.
12


## PDF page 13

3.3
Extending the Result to other Distance Metrics
Proposition 3 can be extended to other notions of distance between probability distributions. Fix
any distributions and on the Borel sets B(R) on the real line. Deﬁne the Total Variation dis-
tance ||·||by ||||= max∈B(R) |() −()|, the log odds ratio distance by ||||=
max∈B(R) |log(()())|, and the Kullback-Leibler divergence (a.k.a. relative entropy) by (||) =
R
log()(assuming existence of these quantities).9 Then the following obtains.
Proposition 4 The conclusions of proposition 3 obtain if any of the following bounds apply:
||()(0)||
≤
2()
||()(0)||
≤
2 log 1 + 2()
1 −2()
(()||(0))
≤
2() log 1 + 2()
1 −2()
respectively the same bounds in terms of .
This result is established by showing that bounds in these diﬀerent metrics induce bounds on
|−0| and then invoking proposition 3 (modulo some changes in variables). This might seem
ineﬃcient because bounds on Kullback-Leibler divergences and log odds ratios are strictly stronger
than the implied bounds on diﬀerences in means, thus there might be slack in the resulting threshold
values. But this is not so: The least favorable priors which render proposition 3 tight also maximize
|−0| subject to the respective bound on or ||·||. One could, therefore, think of bounding
|−0| as an eﬃcient approach in the sense of getting the desired eﬀect through the weakest among
a set of restrictions. Also, as |−0| = 1 implies inﬁnite log odds ratio distance as well as Kullback-
Leibler divergence, one can eliminate no-data rules by imposing any ﬁnite bound on either quantity.
3.4
Additional Results for Special Cases
Proposition 3 is tight in the sense that if () 2, then it cannot be claimed in general that
minimax regret is achieved by pooling information — Nature’s best response to pooling might be a
prior under which the decision maker should take into account, breaking the ﬁctitious game’s
equilibrium. However, while a complete, closed-form analysis of the modiﬁed decision problem for
discrete seems elusive, additional results are available for special cases. First, a continuous covariate
should be ignored for any .
9If and are Bernoulli with parameters and , then these simplify to ||||=
−
(and this then
also coincides with the Kolmogorov-Smirnov and other distances), ||||=
log (1 −)((1 −)),
and (||) = log()+(1−) log((1−)(1−)). The proof of proposition 6 uses these simpliﬁcations,
but the result does not materially depend on binary outcomes.
13


## PDF page 14

Proposition 5 Consider the binomial experiment. Let be continuous. Then 
achieves minimax
regret for all . The minimax regret value of the decision problem is max{()2}.
The core observation here is that if is continuous, Nature can always enforce a regret that is
arbitrarily close to 2. The idea is as follows: Pick some event ∈B([01]) s.t.
R
1{∈}= 12
and let (01) equal ((1 −)2(1 + )2) on and ((1 + )2(1 −)2) otherwise. It is easy
to see that 
and any other decision rule that fail to take into account will attain expected regret
of 2. Of course, if the decision maker knew , her best response would be otherwise. However,
Nature can randomize over states of this type that vary by selection of , and B([01]) is a suﬃciently
rich domain for uniform learning about to be elusive. On the other hand, an intermediate step in
establishing proposition 3 was to show that max∈S(
) ≤max{()2}. If this maximum
equals (), proposition 3 established equilibrium. If it equals 2, then 
achieves the lower
bound on minimax regret just identiﬁed, thus the result.
This result is not true if the distribution of has mass points, most notably if it is discrete, in which
case consideration of covariates will frequently be minimax regret optimal. Quite to the contrary, if 
is ﬁnite, then the older result about sample splitting has its own “robustness region”: For any sample
size and distribution of covariates (), minimax regret continues to advise against cross-covariate
inference if is large enough, where “large enough” is deﬁned through a threshold number that exceeds
1 in a few cases involving very noisy signals, but is generally (much) below 1 and decays to zero at a
“parametric inference” rate as increases or decreases.
Proposition 6 Let be discrete and ﬁx ().
(i) Consider the binomial experiment.
There exists a function : N 7→(01] with () =
(−12) s.t.
the following holds: Fix any sample stratiﬁcation ()∈X , where is the num-
ber of sample subjects with covariate value .
If assumption 1 can be imposed but only with ≥
(min∈X ), then the minimax regret rule applies separately for each value of .
(ii) Consider the binomial experiment. There exists a function e: N 7→(01] with e() =
(−12) s.t. the following holds: Assume random sampling with respect to , then if assumption 1
can be imposed but only with ≥e(), the minimax regret rule applies separately for each value
of .
(iii) Consider the Gaussian experiment. There exists a number ∈(01] s.t. if assumption 1
can be imposed but only with ≥, the minimax regret rule applies separately for each value of
.
The basic intuition for this is that for any given experiment and set of parameter values, as 
grows large, the prior that supported Stoye’s (2009a) “no cross-covariate inference” ﬁnding eventually
14


## PDF page 15

becomes consistent with assumption 1. Analogous statements for other distance metrics are omitted
for brevity.
These results can also be thought of in terms of holding ﬁxed and varying cell sizes by changing
sample size (in the binomial experiment) or variance (in the Gaussian experiment). For any given ,
proposition 3 states that samples should be completely pooled if is small enough [2 is large enough].
For continuous , proposition 5 completes the analysis. For discrete , proposition 6 establishes what
happens as grows [2 becomes small]. It stands to reason that this will make cross-covariate inference
“fade out” in some way, but the actual result is much stronger: Complete separation of inference by
covariate value is reinstated beyond some ﬁnite sample size. Indeed, there is an intriguing symmetry
between propositions 3 and 6: Minimax regret treatment rules do not only converge to the extremes
of “complete pooling of samples” and “complete splitting of samples” as →0 respectively →1
(holding ﬁxed) or as →0 respectively →∞(holding ﬁxed), but precisely attain those
limits for or large [small] enough and then do not change any more as or become even larger
[smaller].
To illustrate these ﬁndings, consider an example from Stoye (2009a). The experiment is binomial,
there is a binary covariate ∈{} with Pr(= ) = 12, the decision maker can freely choose
the sample design, and both treatments are unknown. Then if the eﬀect of is unrestricted, the
decision maker will want to separately sample males and females and to separately apply within
each group, no matter how small the overall sample size.
Table 1 illustrates how this conclusion is aﬀected by limiting the eﬀect of . Columns refer to
diﬀerent overall sample sizes .
The ﬁrst row, labelled, (), displays the threshold at which
proposition 3 begins to apply. In words, if one is willing to assume
¯¯−
¯¯ ≤(), then 
should be ignored. Assume now for simplicity that the sample is stratiﬁed by covariate, with exactly
half of subjects male.
Then the second row of table 1 displays upper thresholds () beyond
which proposition 6(i) applies, that is, minimax regret decision makers will split samples. Note that
() does not depend on the speciﬁcs of the example (i.e., being binary or the sample design),
whereas () does. Rows three and four display the analogous quantities for the normal experiment
with 2 = 1 and rescaled by −12, a localization that allows one to approximate the globally least
favorable prior. The point is to show, by means of comparison with the ﬁrst two rows, whether this
approximation performs well.
The “robustness region” from proposition 3 is reasonably large. For = 10, if one is willing to
bound
¯¯−
¯¯ by 10% — which would frequently appear plausible —, the ﬁnite sample minimax
regret recommendation is to completely ignore gender. A bound on
¯¯−
¯¯ of 1% — still reasonable
for some treatments and certainly if were date of birth, say — would justify ignoring the covariate
at a rather substantive sample size of = 1000. At the same time, as increases, separate inference
15


## PDF page 16

N
2
4
6
10
20
50
100
200
500
1000
κ(N)
025
0176
0141
0109
0076
0048
0034
0024
0015
0011
κ(N)
05
05
0366
0302
0235
0147
0106
0075
0048
0034
N−12κ(N)
0340
0170
0138
0107
0076
0048
0034
0024
0015
0011
N−12κ(N)
0752
0532
0434
0336
0238
0150
0106
0075
0048
0034
Table 1: Numerical illustration of propositions 3 and 6: Threshold values for kappa below which a
covariate should be ignored and above which samples should be split.
becomes relevant for moderate , thus it is not to be dismissed altogether. For = 500, if one believes
an eﬀect of 5% to be plausible, one should (from the minimax regret point of view) split samples. While
the intermediate cases are, unfortunately, extremely hard to solve, table 1 illustrates that the particular
minimax regret treatment choice problem is solved for a rather wide range of parameter values. It
is also seen that the normal approximation performs very well, with agreement to three and more
signiﬁcant digits beginning at = 100.
4
Introducing Imperfect Experiments
The benchmark example presumes a perfectly valid experiment: Treatment assignment is externally
randomized, so causal inference from treatment to eﬀect is not hindered by selective noncompliance and
the like. In short, the experiment is internally valid. Furthermore, the sampling universe coincides with
the population to which treatments will be futurely assigned, thus causal inference can be extrapolated
to the treatment population. In short, the experiment is externally valid. I will now analyze models
that allow for some failure of either internal or external validity. While it would be conceptually feasible
to do so by writing explicit, fully identiﬁed models of selection and then conducting minimax regret
analysis, this road will not be taken. One interesting feature of maximin criteria is that by oﬀering
a decision theoretic resolution to ambiguity, they do not force the user to resolve all ambiguity via
identifying assumptions. This feature will here be exploited by models that do not imply statistical
identiﬁability of the average treatment eﬀect or even of its sign and hence, of the better treatment’s
identity. The analysis thereby connects decision theoretic analysis of treatment choice with another
literature pioneered by Manski, namely partial identiﬁcation.10
Contrary to the preceding section, I will provide minimax regret treatment rules for all possible
values of underlying parameters. Two notable ﬁndings are as follows: First, as was the case with
covariates, minimax regret treatment rules completely ignore small but positive departures from the
10See Manski (2003) for a survey.
Minimax regret treatment choice has also been linked to partial identiﬁcation
analysis in Brock (2006), Stoye (2007, 2009b), Manski (2007a, 2007b, 2009), and Tetenov (2009b).
16


## PDF page 17

benchmark model. Second, for departures that take the decision problem outside of this “robustness
region,” minimax regret is achieved by discarding sample data until one is back in the robustness region.
The latter feature may initially appear surprising, but has a clear intuition that will be elaborated.
4.1
Limited Internal or External Validity:
Some Partially Identiﬁed Models
Limitations to internal validity occur when causal inference toward the sampling universe is not war-
ranted. Typical causes of this problem are selection into treatment and/or selective noncompliance
with assigned treatment. For decision theoretic analysis of treatment choice, what is important is the
maximal wedge such issues drive between observable treatment outcomes and treatment outcomes that
would be observed in perfect experiments. To illustrate, consider the following examples.11
Example 1 Selective Noncompliance as a Partial Identiﬁcation Problem
Let treatment assignment be at random, but assume that a probability mass of subjects are non-
compliers, that is, they may not receive the assigned treatment. Assume that assigned treatment is
observed but received treatment is not. Let ∈{01} denote assigned treatment. If ∆= E(|=
1) −E(|= 0) is the (readily observable) intention-to-treat eﬀect (ITE) and e∆= E(1 −0) is the
average treatment eﬀect (ATE) of interest, then tight bounds on the latter in terms of the former are
e∆∈[∆−2∆+ 2] ∩[−11]
The above bounds are achieved by assuming that all noncompliers are “anti-compliers” whose
received treatment never agrees with their assigned treatment, and (unless e∆∈[−11] binds) that
the average treatment eﬀect for noncompliers is either −1 or +1.12 These scenarios will frequently be
implausible. Consider, therefore, a model in which noncompliers are either “always-takers” or “never-
takers,” that is they, ignore their treatment assignment but do not (or cannot) act against it. This
assumption informs the literature on Latent Average Treatment Eﬀects (Angrist, Imbens, and Rubin
(1996)), where it is called monotonicity. It is essentially equivalent to imposing a threshold crossing
model for selection into treatment, with assigned treatment functioning as an instrument (Vytlacil
(2002)). In some cases, one could go even further and impose one-sided noncompliance, that is, all
noncompliers are never-takers. This assumption makes sense when access to the treatment can be
controlled. Imposing these restrictions substantially reﬁnes the bounds.
11The appendix contains proof of claims made in the examples.
12This scenario has observable implications, namely either 0 ∈[01 −] and 1 ∈[1] or vice versa. This does not
aﬀect minimax regret analysis. A similar remark applies to example 2.
17


## PDF page 18

Example 2 Some Reﬁnements of Example 1
In the setting of example 1, assume monotonicity, then worst-case bounds on e∆improve to
e∆∈[∆−∆+ ] ∩[−11]
Strengthening monotonicity to one-sided noncompliance does not further tighten these bounds.
Very roughly speaking, the length of the identiﬁed set is halved because for each of the two non-
complier subpopulations, one of the two relevant potential outcomes is observed. For these particular
bounds (but not for bounds on other quantities of potential interest), it is immaterial whether non-
compliers are always-takers or never-takers, so excluding always-takers has no further eﬀect.
Limitations to internal validity are not the only problem with experiments. In his recent monograph,
Manski (2007) mentions external validity, i.e. the question whether conclusions that are valid within
an experimental population can be extrapolated beyond the lab. In Manski’s words, “an experiment
is said to have external validity if the distribution of outcomes realized by a treatment group is the
same as the distribution of outcomes that would be realized in an actual program” (p. 26). However,
“participation in experiments ordinarily cannot be mandated in democracies. Hence experiments in
practice usually draw subjects at random from a pool of persons who volunteer to participate. So one
learns about treatment response within the population of volunteers rather than within the population
of interest” (p. 138).
To explicitly model such a concern, let ∈{01} indicate membership in the sampling universe, so
the treatment population is characterized by a joint distribution of (01). Assume the experiment
is internally valid, thus the sample is a simple size random sample from the sampling universe and
treatment assignment is at random as well as enforced. Then the experiment identiﬁes E(1−0|= 1),
the true ATE in the sampling unverse. The problem is that if the sampling universe is a selective subset
of the population, this quantity may not equal E(1 −0). Obviously, interesting results are available
only if the former is at least somewhat informative about the latter,13 and the relation between them
will be accordingly constrained. Two partially identiﬁed models are as follows.
Example 3 Selection into Sampling as a Contamination Problem
Assume Pr(= 1) = 1 −, where is known. Then tight bounds on e∆are
e∆∈[(1 −)∆−(1 −)∆+ ] 
where ∆= E(1 −0|= 1) is the ATE in the sampling universe.
13Perhaps this is not as obvious as one might have thought. Woorall (2007) relates the case of benoxaprofen, where
a dramatic failure of external validity occurred because the medication was mainly used on elderly patients, but these
were not at all sampled into the randomized clinical trials.
18


## PDF page 19

Example 4 Selection into Sampling as a Hidden Covariate Problem
Let the decision to join the sampling population (e.g., to volunteer) be modelled via a logit model,
i.e.
Pr(= 1|= ) =
exp(+ )
1 + exp(+ )
where the unobservable covariate is arbitrarily (Borel-measurably) distributed on [01]. The eﬀect
of on treatment response is unconstrained, but ∈[0], where is known. Then tight (up to weak
vs. strict inequalities) bounds on e∆are
E(1|= 1)
exp() + (1 −exp())E(1|= 1) −
exp()E(0|= 1)
1 + (exp() −1)E(0|= 1)
≤e∆≤
exp()E(1|= 1)
1 + (exp() −1)E(1|= 1) −
E(0|= 1)
exp() + (1 −exp())E(0|= 1)
In all examples, or are assumed known. If they can only be bounded, then it is w.l.o.g. to
set them equal to their upper bounds because identiﬁcation decays monotonically as the parameter
increases. It is conceivable that while not strictly known, or are identiﬁable from data other than the
ones under consideration. In other contexts, they are best thought of as user-speciﬁed “plausibility”
or “sensitivity” parameters.
4.2
Results and an Interpretation
Examples 1-3 are similar in that bounds can be written as
e∆∈[∆−∆+ ] ∩[−11]
(2)
for some ∈(01] and 0. The easiest way to model the corresponding decision problem is to think
of (SΩ) respectively (SΩ) as describing population distribution and sample space of observable
quantities. However, in addition to choosing from Sor Sand thereby deﬁning ∆, Nature can
now also choose the true treatment eﬀect e∆subject to (2). Choice of e∆is easy to concentrate out
and will therefore be omitted in notation below, but it makes closed-form expressions for regret much
more complicated. This section’s ﬁrst main result provides minimax regret treatment rules for any
such model.
Proposition 7 Assume partial identiﬁcation of e∆is as in (2). Then:
(i) Consider the binomial experiment with independent randomization. Let 
denote treatment
rule applied on the ﬁrst data points only.
Let 0 = max{≤: odd} and =
2−0 P
02
¡0

¢
(2−0), noting that ≥12, with equality if = 1.
Minimax regret is
19


## PDF page 20

achieved by
e
() ≡
⎧
⎪
⎪
⎪
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎪
⎪
⎪
⎩
()
if ≤

2
∗
∗() + (1 −∗)
∗−2()
if

2

· 
1 () +
¡
1 −

¢
· 1
2
if ≤1
1
2
if ≥1
(3)
Here
∗
=
min{: 2}
∗
=
2−∗−2
∗−∗−2

(ii) Consider the binomial experiment with free within-sample treatment assignment. Then mini-
max regret is achieved by independent randomization in conjunction with ∗as just deﬁned.
(iii) Consider the Gaussian experiment. Minimax regret is achieved by
e
() ≡
⎧
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎩
()
if ≤(2)12
Φ(; 0(2)()2 −2)
if (2)121
1
2
if ≥1
(4)
Corollary 8 (i) The minimax regret value of the binomial decision problem equals
e(; ) =
⎧
⎨
⎩
2−0 max∆∈[0(1−)]
n
(∆+ ) P
02
¡0

¢
(1 + ∆)(1 −∆)0−o
if ≤

2
1
2 min{1}
otherwise.
(ii) The minimax regret value of the Gaussian decision problem equals
e(; ) =
⎧
⎨
⎩
max∆∈[0(1−)]
©
(∆+ )Φ(−∆; 02)
ª
if ≤(2)12
1
2 min{1}
otherwise.
To gain an intuition for this result, inspect (3) and imagine increasing while holding and 
ﬁxed, thus moving downward in the display. This corresponds to reducing the (worst-case) information
contained in the data. For small enough, applies unchanged, i.e. small enough distortions should
be completely ignored. This robustness result links this section’s analysis to the preceding section’s,
although it comes with the caveat that it applies for independent randomization only; the other sample
designs do not in general achieve minimax regret here.
As increases, the worst-case wedge between ∆and e∆increases, thus the signal generated by the
sampling universe becomes potentially less and less informative regarding the treatment population.
Once exceeds a certain threshold, this has the following consequence: If the decision maker too pre-
dictably follows the signal generated by the sampling universe, she becomes vulnerable to exploitation
by Nature through states of the world in which ∆and e∆have diﬀerent signs, thus the signal has a
misleading tendency. The intuition is clear in an extreme case: Imagine that ≈0 and is large, yet
20


## PDF page 21

sample size is such that the sign of ∆is correctly represented in the sample with probability near 1.
Then max∈S() ≈, this value being attained by states where ∆= 1 yet e∆= −. Clearly
the decision maker wants to avoid this trap; after all, even the no-data rule −≡12 incurs
expected regret of only 12. One salient way out is to ensure that the signal is not followed too closely.
More speciﬁcally, for every (), there exists a maximal sample size s.t. still achieves minimax
regret. The mixture rule in the second line of (3) discards data until this threshold is reached, with
randomization occurring because the relevant threshold “sample size” is generically a mixture of two
adjacent ones. The expression in the third line of (3) reﬂects the case where even a sample size of = 1
induces a “too informative” signal. Close inspection reveals that the third case prescribes mixing the
benchmark rule, applied to the ﬁrst sample point only, with −, thus it can be thought of as using
an eﬀective sample size of less than 1. An extreme is reached in the last line: e
here coincides with
−, i.e. the eﬀective sample size is zero. All in all, moving downward in (3) reﬂects a reduction
in eﬀective sample size used.
In terms of the underlying equilibrium and also the decision problem’s value function, the most
important change occurs as = 2. Indeed, the reader may wonder how minimax regret can ever
prescribe to discard data, given that the decision rules have to be Bayes against some prior. The
answer is that as soon as fails to achieve minimax regret, the least favorable prior implies ∆= 0,
thus sample data are noise and the decision maker’s equilibrium strategy in the ﬁctitious game is
unconstrained by the mechanics of Bayesian updating.
The intuition for the Gaussian case is just the same: Moving down in (4) corresponds to a decay
of identiﬁcation, countered by an increase of variance of the signal used.
The middle line of the
display really summarizes a two step procedure, whereby the decision maker ﬁrst adds a realization of
(0
¡
(2)()2 −2¢
) to the signal, thus artiﬁcially increasing its variance to the threshold value
of (2)()2, and then applies .
It is again instructive to alternatively think about the result in terms of holding () ﬁxed and
changing . For typical (), there exists a threshold sample size such that imperfections of the
experiments are completely ignored if sample size is below the threshold. At the same time, as soon as
sample size exceeds the threshold, the particular minimax regret rule identiﬁed here eﬀectively ceases
to change because it ignores all data points beyond the threshold anyway. Thus, one again ﬁnds that
minimax regret treatment rules “lock in” at certain limits as becomes small or large enough.
The theme that using too much information eventually makes the decision maker vulnerable is
connected to an independent ﬁnding by Tetenov (2009b), who establishes that in certain situations of
partial identiﬁcation, the returns — in terms of minimax regret — to improving identiﬁcation completely
dominate returns to increasing sampling precision once the latter exceeds a certain threshold. The
result is driven by a similar mechanism, a possible intuition being that if very much sample informa-
21


## PDF page 22

tion is available, then fully exploiting it makes the planner too predictable in scenarios where said
information may be misleading. The same theme also emerges in the detail that proposition 7 gen-
erally recommends independent randomization and not matched pairs or constrained randomization.
While these do achieve minimax regret for = 0 and also for suﬃciently small , numerical evaluation
reveals that there are parameter values where they fail to do so, speciﬁcally if is just below 2.
The reason is that under some oﬀ-equilibrium priors, sample design by matched pairs is more eﬃcient
than independent randomization in estimating ∆. This added precision is arguably attractive in the
benchmark problem, where it implies that constrained randomization weakly dominates independent
randomization; in the extended scenario, it can make the decision maker vulnerable to manipulation.
All of these intuitions carry over to the hidden covariate model. The formal statement is as follows.
Proposition 9 Assume partial identiﬁcation of e∆is through the hidden covariate model. Then:
(i) Consider the binomial experiment with independent randomization. Minimax regret is achieved
by
e
() ≡
⎧
⎪
⎪
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎪
⎪
⎩
()
if log
µ
−1
+
q
1 + −2

¶

∗
∗+ (1 −∗)
∗−2
if log
µ
−1
+
q
1 + −2

¶
≤log
¡
2 +
√
5
¢

4 exp()
exp(2)−1
1 () +
³
1 −
4 exp()
exp(2)−1
´
· 1
2
if ≥log
¡
2 +
√
5
¢

(ii) Consider free within-sample treatment assignment. Then minimax regret is achieved by inde-
pendent randomization in conjunction with the above decision rule.
(iii) Consider the Gaussian experiment. Minimax regret is achieved by
e
() ≡
⎧
⎪
⎨
⎪
⎩
()
if ≤log
¡√
2+
√
1 + 22¢

Φ
µ
; 0
³
exp(2)−1
√
8·exp()
´2
−2
¶
if log
¡√
2+
√
1 + 22¢

Corollary 10 (i) The binomial experiment’s minimax regret value is
e(; ) =
⎧
⎪
⎨
⎪
⎩
2−0 max∆∈[01]
n
(1+∆) exp()−(1−∆)
(1+∆) exp()+(1−∆)
P
02
¡0

¢
(1 + ∆)(1 −∆)0−o
if ≤log
µ
−1
+
q
1 + −2

¶

exp()−1
2 exp()+1
otherwise.

(ii) The Gaussian experiment’s minimax regret value is
e(; ) =
⎧
⎨
⎩
max∆∈[01]
(1+∆) exp()−(1−∆)
(1+∆) exp()+(1−∆)Φ
¡
−∆; 02¢
if if ≤log
¡√
2+
√
1 + 22¢

exp()−1
2 exp()+1
otherwise.

Numerical values for the threshold distortions () (for examples 1 through 3) or () (for
example 4) below which applies are displayed in table 2.14 For example, consider the contamination
14The table displays exp () because it equals the maximally possible distortion of the probability to volunteer:
Pr(= 1|= 1)Pr(= 1|= 0) is tightly bounded from above by exp .
22


## PDF page 23

N
1
3
5
10
20
50
100
200
500
1000
εB(N) (ex. 1)
05
0333
0267
0203
0142
0089
0063
0044
0028
0020
εB(N) (ex. 2)
1
0667
0533
0406
0284
0178
0126
0089
0056
0040
εB(N) (ex. 3)
05
04
0348
0289
0221
0151
0112
0082
0053
0038
exp cB(N) (ex. 4)
423
300
253
210
171
142
128
119
112
108
Table 2: Numerical illustration: Threshold values from corollaries 8 and 10. Minimax regret treatment
rules ignore disortions below these thresholds.
scenario from example 3. Then if = 10, minimax regret prescribes to ignore contaminations of up
to 29%, a scenario in which the sample information could be rather misleading. The corresponding
number for a sample size of = 100 still exceeds 10%. The rescaled, corresponding numbers for the
Gaussian experiment are omitted for brevity but again provide very good approximations.
Some caveats to this section’s analysis are as follows. First, minimax regret decision rules are
essentially unique (up to subtleties about tie-breaking) only as long as they coincide with or ,
i.e.
as long as learning occurs.
Once a noninformative equilibrium has been reached, there is a
plethora of minimax regret treatment rules. For an obvious example, the decision maker could use any
appropriately sized subset of sample points rather than the ﬁrst ones. Earlier versions of this paper
contained yet other rules which are available from the author.15
Second, closed-form analysis is feasible because the bounds on e∆are highly tractable. In related
scenarios where they are characterized as solutions to linear programming problems (Balke and Pearl
(2000)) or complicated integrals (Hill and Kreider (2009)), closed form analysis would seem a formidable
challenge. This is true quite independently of whether one analyzes the binomial or the Gaussian
experiment; thus, the diﬃculty is not mainly due to a quest for exact ﬁnite sample results.
5
Conclusion
Manski (2004) placed minimax regret treatment choice on the agenda of a small but active literature
in econometrics. This literature was quite successful in characterizing minimax regret experimental
designs and treatment rules for stylized problems, but recently also contained some ﬁndings that
15A notable case occurs in proposition 7 whenever 
= 
· 
1 + 1 −

· 1
2. Here E
() is linear in (1 −0), and
any unbiased estimator of (1 −0) can substitute for 
1 . A salient example is to rather use 1+
2
. In the missing
data scenario with 12, this is an unbiased estimator of a rule discovered by Manski (2007a) for the case of known
∆. Furthermore, Manski (2007a) observed that under conditions very similar to 12 (in particular, the identity of
the better treatment is known to be unlearnable), this speciﬁc rule is ﬁnite sample minimax regret optimal. Manski’s
ﬁnding is, therefore, fully consistent with proposition 7.
23


## PDF page 24

should worry proponents of minimax regret. In particular, no-data recommendations, which are a core
argument against maximin utility treatment choice, aﬀect minimax regret as soon as covariates are
introduced.
This paper extended previous ﬁndings in the direction of more realism. It did so in two ways
that are substantively diﬀerent but are amenable to similar analyses, down to speciﬁc algebraic tricks
reappearing across proofs. Results contained some technical lessons as well as some substantive ﬁndings
that may be more charitable to minimax regret. Regarding the technical lessons, the scope of game
theoretic analysis of minimax regret problems was substantially enhanced, and in some cases, its limits
may have been encountered. Even assuming that a Nash equilibrium of the ﬁctitious game has been
guessed, the hardest step in veriﬁcation is to establish Nature’s best-response condition, i.e. that the
prior is least favorable given the decision rule. This generally requires to evaluate (and maximize over)
the sampling expectation E(). In the benchmark problem, E() is a value of either a binomial or
a normal c.d.f. and, therefore, exceedingly tractable. In all cases where a minimax regret solution was
provided, the least favorable prior was either such that the optimal rules were unchanged or such that
the sample data were noise. In the former case, E() is as in the benchmark problem; in the latter
case, one has some latitude to construct decision rules whose sampling distribution is again tractable. If
is more complex, one would worry that closed form solutions will quickly become infeasible. Minimax
regret treatment choice with discrete is very possibly an example.
Regarding substantive ﬁndings, the introduction of covariates with arbitrarily large eﬀects as well
as of unrestricted disagreement between response functions in sample and treatment population causes
problems for minimax regret, yet minimax regret is locally insensitive to these features. To repeat, what
is interesting is less that the eﬀect of these features on minimax regret treatment rules approaches zero
as their potential magnitude approaches zero; such a result should be expected from any reasonable
treatment rule. It is not obvious, however, that said eﬀect becomes exactly zero for some positive (and
in some cases, arguably quite large) magnitude of the eﬀect.
Another intriguing feature is the “stop collecting data” result for situations of suﬃciently large
limitations to data. The result is robust in that similar issues appear in related but diﬀerent contexts
(Tetenov (2009b)), and it may at ﬁrst raise eyebrows — econometricians are surely not used to discarding
data. But on second thought, it may not be so clear that this result is unreasonable. Without fully
identifying assumptions, there is a limit — precisely delineated by partial identiﬁcation analysis — on
how informative the signal generated by the data can be at any sample size. This fact holds true
irrespective of which decision criterion one uses.
The discovery is merely that for the purpose of
minimax regret treatment choice, the limit is fully attained for some ﬁnite sample size.
Regarding their methodological signiﬁcance, I ﬁnally emphasize that these results are driven by
a speciﬁc feature of minimax regret not shared by many other decision criteria. Bayesianism and
24


## PDF page 25

maximin utility attempt to maximize some increasing function of the risk function (), thus they
intrinsically care about “good” versus “bad” states but not about how much eﬃciency loss — meaning
underperformance relative to what could have been achieved ex post — a decision rule causes in a
given state. Tick loss functions, which induce risk functions along the lines of () = Pr(assigns
the better treatment), have the opposite intuition: They are only sensitive to whether the ex post
correct decision was made and not to the magnitude of loss caused. Minimax regret seems unique in
combining aspects of both, reﬂecting a consideration for ex post optimality but also for the stakes at
play. The local robustness features discovered here can be linked to this feature, that is, proof intuitions
rely on it. This is some cause for optimism that similar features could be uncovered with respect to
other modiﬁcations of the problem. It is hoped that along with axiomatic discussions and empirical
applications, ﬁndings like these advance our understanding of the trade-oﬀs involved in choosing among
treatment rules and experimental designs for real-world decision problems.
A
Proofs
Proposition 1 and Corollary 2
Preliminaries.
This proposition synthesizes existing results, so a detailed proof will be omitted.
However, it will be helpful to explain the least favorable priors and to explicitly recapitulate some
arguments that will be heavily drawn upon.
Recall that results are established by analyzing the
following game: The decision maker (DM) picks a statistical decision rule ∈D, and Nature picks
a state of the world . Both players may randomize. As D is closed under randomization, mixed
strategies for DM can be identiﬁed with elements of D. A mixed strategy for Nature is a distribution 
over states. After both players moved, is drawn from S according to , is drawn from a distribution
determined by and the sample design, and is operated on . Nature’s payoﬀ(and DM’s loss) is
() = max
∈D () −() = max
∈D {1E() + 0(1 −E())} −(1E() + 0(1 −E())) 
Any Nash equilibrium (∗∗) of this game characterizes a minimax regret treatment rule ∗and least
favorable prior ∗. Note also the following simpliﬁcation: As max∈D {1E() + 0(1 −E())} does
not depend on , a treatment rule minimizes the above iﬀit maximizes 1E() + 0(1 −E()).
Thus, ∗must be Bayes given prior ∗, a condition that is typically easy to verify. The tricky part in
most proofs is to verify Nature’s best-response condition, namely that all states ∗in the support of
∗maximize (∗).
It turns out that regret depends on states of the world only through (01). Anticipating this
observation, I will sometimes identify states with vectors (01) ∈[01]2 right away.
25


## PDF page 26

(i)
Let the sample design be independent randomization. Then a Nash equilibrium of the ﬁctitious
game is given by (∗), where ∗randomizes evenly over the two states
{(∗1 −∗)(1 −∗∗)}
for some number ∗12. To verify the DM’s best response condition, recall a best response must
be Bayes against ∗, hence it must assign treatment 1 whenever E(1|) E(0|), where E(·|)
denotes posterior expectation given prior ∗and data . E(1|) E(0|) obtains iﬀis more
likely under (01) = (1 −∗∗) than under (01) = (∗1 −∗). Letting denote the number
of sample subjects assigned to treatment 1 and the number of recorded successes of treatment ,
one can write out binomial likelihoods to ﬁnd
E(1|)

E(0|)
⇐⇒
µ0
0
¶
(1 −∗)0(∗)0−0
µ1
1
¶
(∗)1(1 −∗)1−1

µ0
0
¶
(∗)0(1 −∗)0−0
µ1
1
¶
(1 −∗)1(∗)1−1
⇐⇒(∗)

(1 −∗)
⇐⇒

0
To verify Nature’s best-response condition, assume initially that is odd and write
= 1{0} = 1
½+ 
2

2
¾

yet under independent randomization, (+ )2 is distributed as a binomial variable with para-
meters ((1 + 1 −0) 2). Thus, Nature’s best-response problem against can be written as
max
∈S () = max
∈S max
⎧
⎨
⎩
(1 −0)
³
−1
2 ; 1+1−0
2
´

(0 −1)
³
1 −
³
−1
2 ; 1+1−0
2
´´
⎫
⎬
⎭
(5)
where (·; ) denotes the binomial c.d.f. with indicated parameters. As
1 −
µ−1
2
; 1 + 1 −0
2
¶
= 
µ−1
2
; 1 + 0 −1
2
¶

this objective depends on only through |0 −1|. It follows that one best response to is ∗as
described above, where ∗= (1 + ∆∗)2 and ∆∗solves
max
∆∈[01] (∆)(∆) = ∆
µ−1
2
; 1 + ∆
2
¶

(6)
This establishes equilibrium. The value of the game is () = (∆∗), thus solving (6) leads to the
corollary.
Now let be even. is necessarily even in this case, so if 6= 0, () is invariant to dropping
the last observation from the sample. Conditionally on = 0, −1 (i.e. applied after dropping
26


## PDF page 27

the last observation from the sample) is equally likely to equal either of {−11}; thus, the 5050 tie-
breaking can be implemented by dropping the last observation from the sample. In sum, if DM plays
, Nature’s best-response problem is as if were applied to a sample of size (−1), and ∗(with
∆∗computed for sample size −1) is a best response. On the other hand, the argument that best
responds to ∗is unchanged. Thus an equilibrium has been found, and () = (−1) in this
case.
Consider now constrained randomization, then it is easy to see that continues to be a best
response to ∗. Brute force algebra in Schlag (2006) establishes that (∗1 −∗) maximizes E()
among states of the form (−∆∗), thus one can restrict attention to states of the form (1 −);
but then it is clear that ∗remains a best response to . Matched pairs coincide with constrained
randomization if is even.
(ii)
Let sample design be a choice variable. Then combined with any sample design is a best
response to ∗, but ∗is a best response to in combination with the above (and other) sample
designs, thus a Nash equilibrium has been found.
(iii)
The equilibrium is much like the one in (i), in particular ∗changes only by the way in which
∗is computed. Nature’s best-response problem is
max
∈S ()
=
max
∈S max
n
(1 −0)
³
1 −E()
´
(0 −1)E()
o
=
max
∈S max
©
∆Φ(−∆; 02)−∆Φ(∆; 02)
ª
where the simpliﬁcation deﬁnes ∆= 1 −0 and uses that = 1{0}, thus 1 −E() =
Pr(0) = Φ(0; ∆2) = Φ(−∆; 02) (and similarly for E()). This objective depends on 
only through ∆, and it is symmetric around ∆= 0. Hence, a best response is a prior just like ∗from
part (i), except that ∆∗solves
max
∆∈[01] ∆Φ(−∆; 02)
(7)
The argument that best responds do ∗is similar to but easier than before. The value of the
game can be computed by solving (7), which leads to the corollary.
Proposition 3
(i)
Preliminaries.
Suppose that () ≥2. Then an equilibrium of the game is given by (
∗),
where the prior ∗is characterized by = 0 for all 0, thus treatment response is constant in ,
27


## PDF page 28

and randomizes evenly over the same {(∗1 −∗)(1 −∗∗)} as in proposition 1(i). In words, the
equilibrium mimics the equilibrium from proposition 1(i) (and has the same value ()), with both
players ignoring the existence of . The claim will be established by verifying the equilibrium. Assume
ﬁrst independent randomization with odd. Recall that states are (measurable) mappings from X to
∆{01}2 that assign to every covariate value a distribution of potential outcomes (01) with
expectations (01) = E(01). Deﬁne the marginal expectations =
R
().
Step 1: Simplifying Nature’s best-response problem.
Nature’s response to 
must be
supported on states that solve
max
∈S(
)
=
max
∈S
Z ³
max{01} −0
³
1 −E
¡
¢´
−1E
¡
¢´
()
=
max
∈S
Z ³
E
¡
¢
· (0−1) · 1{01} +
³
1 −E
¡
¢´
· (1−0) · 1{1≥0}
´
()
=
max
∈S
½
E
¡
¢ Z
(0−1) · 1{01}() +
³
1 −E
¡
¢´ Z
(1−0) · 1{1≥0}()
¾

where the ﬁrst step substitutes in for the deﬁnition of (
) and the next steps rearrange terms,
using that 
¡
¢
does not depend on .
Deﬁne

=
R (0−1)1{01}()
R 1{01}()


=
R
(1−0)1{0≤1}()
R
1{0≤1}()


=
Z
1{01}()
with the convention that = 0 if = 0 and = 0 if = 1. Recall that with odd, one has
E
¡
¢
= 1 −
³
−1
2 ; 1+1−0
2
´
, which depends on only through ∆= 1 −0 = (1 −)−.
Thus, for the remainder of this proof only, deﬁne ((1 −)−) = 1 −
³
−1
2 ; 1+(1−)−
2
´
,
then Nature’s best-response problem can be written as
max
∈S(
) = max
∈S {((1 −)−) + (1 −)[1 −((1 −)−)]}
(8)
This objective depends on only through ().
Step 2: Maximizing (8) over aligned states.
Call a state “aligned” if (0−1)(00 −
10) ≥0 for all 0 ∈X, thus the optimal treatment is the same across covariate values. Suppose
the maximum in (8) is attained by an aligned state that induces values (∗∗∗). The state being
28


## PDF page 29

aligned implies that either ∗= 0 or ∗= 0, thus the same value of the objective is attained by setting
(01) = ((1 + ∗∗−∗(1 −∗)) 2(1 −∗∗+ ∗(1 −∗)) 2)
for all .
Hence, for maximizing (8) over aligned states, one can restrict attention to states s.t.
(01) is constant. But then (8) simpliﬁes to (5), hence ∗is a best response. On the other hand,

is Bayes against ∗by the algebra from proposition 1(i), thus the equilibrium is veriﬁed.
Step 3: Bounding the value of (8) over misaligned states.
The constraint that |1−0| ≤
for all implies that
1−0+ 00 −10 = 1−10
|
{z
}
≤
+ 00 −0
|
{z
}
≤
≤2
(9)
for all 0 ∈X. Consider now “misaligned” states in which (0−1)(00 −10) 0 for some
0 ∈X. Then
2≥sup
∈X
{0−1} + sup
∈X
{1−0} ≥+ 
where the ﬁrst inequality uses (9) and the second one uses that in misaligned states, both sup∈X {0−1} 
0 and sup∈X {1−0} 0, thus ≤sup∈X {0−1} and ≤sup∈X {1−0}. Hence, the
value of (8) is bounded from above by the value of
max
∈[01]3:+≤2()
()
=
· ((1 −)−) + (1 −)· [1 −((1 −)−)]
(10)
=
(−(1 −)) · ((1 −)−) + (1 −)
This generally provides an upper bound on max∈S(
) because measurability of generates
constraints on that are not incorporated in (10). However, the value of (10) is attainable if there
exist (∗∗∗) that maximize (10) and a measurable event ⊆X s.t. Pr(∈) = ∗, in which
case one can set
(01) =
⎧
⎨
⎩
³
1+∗
2
1−∗
2
´
if ∈
³
1−∗
2
1+∗
2
´
if ∈
(11)
It follows that if the value of (10) is attained by some (∗∗∗) with ∗∈{01}, then it is attained
by an aligned state, and step 2 applies.
The remainder of this proof shows that if the value of (10) is attained by some (∗∗∗) with
∗∈(01), then this value equals 2. It follows that if () ≥2, then ∗best responds to 
,
and (
∗) is an equilibrium. Thus, assume that a solution (∗∗∗) to (10) has ∗∈(01). Partial
29


## PDF page 30

derivatives of with respect to and are

=
· ((1 −)−) −(−(1 −)) · 0((1 −)−)
=
[((1 −)−) −(−(1 −)) · 0((1 −)−)] 

=
−(1 −) · ((1 −)−) + (1 −)(−(1 −)) · 0((1 −)−) + 1 −
=
(1 −) [1 −((1 −)−) + (−(1 −)) · 0((1 −)−)] 
Recalling that is nonnegative and strictly increasing, it follows that ∗−(1 −∗)≤0 ⇒0
and ∗−(1 −)∗≥0 ⇒0. One of those always obtains, hence the constraint + ≤2binds.
Substituting in for = 2−leads to the simpliﬁed problem
max
∈[02]∈[01]
e()
e()
=
(2−) · (−2) + (1 −)
Suppose ∗= 2, thus ∗= 0. Then the value of the problem can be attained by setting () =
(02∗1), so step 2 applies once again. A symmetric argument applies if ∗= 0. Suppose, therefore,
that ∗∈(02). Together with ∗∈(01), this requires ﬁrst-order conditions to hold:
e
=
−(−2) + (2−) · 0(−2) + 1 −
!= 0
e
=
2· (−2) −2(2−) · 0(−2) −
!= 0
Substituting in and observing cancellations leads to ∗= 2(1−∗). Substituting this into the objective
leads to a further concentrated objective function () = (4−2)·(2−4)+2(1−)2. Noting
the linear relation ∆= 2−4, one can express this as optimization in ∆, leading to the ultimately
simpliﬁed problem
max
∆∈[−22] (∆)(∆) = −∆(∆) + (2+ ∆)2
8

(12)
The objective function has derivatives
∆
=
−∆0(∆) −(∆) + 1
2 + ∆
4
∆∆
=
−20(∆) −∆00(∆) + 1
4
Recalling that (0) = 12, inspection of ∆reveals a critical point at ∆= 0 with value (0) = 2.
Further analysis of (12) requires computation of analytic derivatives. If = 1, then (∆) = (1+∆)2,
0(∆) = 12, and 00(∆) = 0, leading to ∆∆= 14−1. Hence, is either convex throughout or
concave throughout, and the critical point at ∆= 0 is the only interior critical point of , establishing
the claim. Suppose now that ≥3. Recalling that (; ) = (−)
¡

¢ R 1−
0
−−1(1 −),
30


## PDF page 31

write
(∆)
=
1 −+ 1
2
µ

(−1) 2
¶ Z (1−∆)2
0
(−1)2(1 −)(−1)2
0 (∆)
=
(+ 1)
µ

(−1) 2
¶
2−−1(1 −∆2)(−1)2
00 (∆)
=
−(+ 1)
µ

(−1) 2
¶
2−−1(−1)∆(1 −∆2)(−3)2
leading to
∆∆= 1
4+ (+ 1)
µ

(−1) 2
¶
2−−1(1 −∆2)(−3)2 ¡
(+ 1) ∆2 −2
¢

(13)
This function is symmetric around ∆= 0 and is positive whenever |∆| ≥
p
2(+ 1). If |∆| 
p
2(+ 1), then inspecting (13) and recalling ≥3 reveals that ∆∆increases in |∆|. It follows
that is either convex throughout, or concave on an interval centered at ∆= 0 and convex otherwise.
Thus if there is an interior optimum, then it coincides with the critical point identiﬁed at ∆= 0 and,
therefore, has value 2.
The extension to even is just as before. For constrained randomization, it again follows from
algebra in Schlag (2006) that Nature is best oﬀplaying only states which are symmetric in the sense
that 0 + 1 = 1. After restricting attention to those states, the proof applies unchanged and thereby
also extends to matched pairs.
(ii)
Consider the extended game in which the decision maker may also choose the sample design.
If Nature plays ∗, then 
in conjunction with any of the sample designs is a best response. Yet if
DM chooses any of those strategies, then analysis of Nature’s best-response problem is just as in part
(i), hence the same result obtains. The same argument applies to the extended game in which the
decision maker may also choose a sample design with respect to , and these arguments can also be
combined.
(iii)
Here, the claim is that if () ≥2, then there is an equilibrium entirely analogous to the
one in part (i), except that ∗is computed as in proposition 1(iii). Observe that 
can be written as

() = 1
©
0
ª
, where = P
∈X 
Pr(= ) is distributed according to 
¡
1 −02¢
.
Hence, E
¡
¢
depends on only through ∆= 1 −0, and step 1 of the proof goes through as
before, except that one now needs to deﬁne ((1 −)−) = 1 −Φ(0; (1 −)−2). Step 2 goes
through precisely as before; observe in particular that weights the signals 
according to their
precision, thus it is Bayes against ∗. Step 3 is unchanged up to the computation of derivatives of 
following expression (12). To complete the argument from there, recall
(∆) = 1 −Φ(0; ∆2) = Φ(0; −∆2) = Φ(∆; 02)
(14)
31


## PDF page 32

to write
0(∆)
=
1
√
22 exp
µ
−∆2
22
¶

00(∆)
=
−
1
√
22
∆
2 exp
µ
−∆2
22
¶

thus
∆∆= 1
4+
1
√
2−3 exp
µ
−∆2
22
¶
·
¡
2∆2 −2¢

which is amenable to the same analysis that was applied to (13).
(iv)
It was shown above that max∈S(
) ≤max{()2} respectively max∈S(
) ≤
max{()2}, both of which are strictly less than 12 if 1. Yet the best no-data rule incurs
maximal expected regret of
min
∈[01] max
∈S
Z
(max{01} −0(1 −) −1) () = min
∈[01] max {1 −} = 12
for both S = Sand S = S.
Proposition 4
In all cases, the core observation is that choosing (0) to be Bernoulli with
expectations (1 −) maximizes |−0| subject to constraints in terms of other distance metrics
on (()(0)). Thus, one can derive bounds on |−0| from bounds in other metrics and
then invoke proposition 3. The resulting bound cannot in general be improved upon because if the
bound on expected regret over misaligned states of 2 is attained, then by inspection of (11), it is
attained by a state that solves this maximization problem, hence the constraint in terms of another
metric binds.
Total Variation Distance:
For Bernoulli distributions, ||()(0)||= |−0|,
thus the claim. For general distributions on [01], consider maximization of (−0) for simplicity.
Suppose that ||()(0)||≤.
Let ∈B([01]) be the largest event on which ()
dominates (0), then |Pr(∈) −Pr(0 ∈)| ≤. It follows that if (∗()∗(0)) are
Bernoulli distributions with parameters (Pr(∈)Pr(0 ∈)), then ||()(0)||≤as
well, yet (−0) has been increased. Thus, the solution of the problem is attained by Bernoulli
distributions.
Log Odds Ratio Distance:
For Bernoulli distributions,
||()(0)||≤⇐⇒log (((1 −0))(0(1 −))) ≤
32


## PDF page 33

This, in turn, implies that
2 log 1 + |−0|
1 −|−0| ≤
and therefore the result through proposition 3. While the above implication is one-sided, it will be
seen that the result is tight. Thus, consider the problem
max
()∈[01]2 |−|
s.t. log (1 −)
(1 −) ≤
Noting the problem’s symmetry, replace |−| with (−) in the objective for tractability. Letting
denote the Lagrange multiplier on the constraint, relevant partial derivatives are
∇()
=
1 −
µ 1
+
1
1 −
¶
∇()
=
−1 + 
µ 1
+
1
1 −
¶

Clearly ∇() = ∇(1 −) = −∇() = −∇(1 −). As = corresponds to minimizing the
objective, a solution (∗∗) must have the feature that ∗= 1−∗. Using this constraint to eliminate
and reparameterizing the problem by setting = (1+∆)2 ⇔∆= |−|, one has the new problem
max
∆∈[01] ∆
s.t. ≥log
¡ 1+∆
2
¢2
¡ 1−∆
2
¢2 = 2 log 1 + ∆
1 −∆
This is solved by = 2 log((1 + ∆)(1 −∆)), establishing the claim. To see that the bound cannot
be improved upon, note that the misaligned states that potentially achieve the regret bound of 2 in
proposition 3 have the feature that if 06= 00, then 0= 1 −00, thus they represent solutions to
the above problem for some . The extension to general distributions is similar to before.
Kullback-Leibler Divergence:
For Bernoulli distributions,
(()||(0)) ≤⇐⇒log(0) + (1 −) log((1 −)(1 −0))
The argument is then similar to the one for log odds ratio distance, except that it is based on analyzing
the maximization problem
max
()∈[01]2 |−|
s.t. log 
+ (1 −) log 1 −
1 −≤
This problem has the same symmetry properties as the one for log odds ratio distance, so a similar
reparameterization leads to
max
∆∈[01] ∆
s.t. ≥1 + ∆
2
log 1 + ∆
1 −∆+ 1 −∆
2
log 1 −∆
1 + ∆= ∆log 1 + ∆
1 −∆
and the argument is concluded just as before.
33


## PDF page 34

Proposition 5
The core insight, shown in the next paragraph, is that if is continuous, then the
minimax regret value of the decision problem cannot be less than 2. Now assume the decision maker
plays 
. Proposition 3 established that max (
) is bounded above by max{()2} and
that in those cases where the value equals (), 
achieves minimax regret. For the other cases, it
now follows that 
achieves the lower bound of 2 on the decision problem’s minimax regret value
and must, therefore, achieve minimax regret (though more properly called infsup regret in this case).
To bound the value of the decision problem by 2 from below, construct a sequence of priors
= 12as follows. Deﬁne the partition ≡{[01](12]((−1)1]} of the unit
interval.
Let (
)2
=1 collect the subsets of in arbitrary order.
Deﬁne the collection of states
³


´2
=1 by identifying 
with the degenerate distribution concentrated at
(01) =
³
(1 + 2) 1
n
∈

o
+ (1 −2) 1
n
∈

o
(1 −2) 1
n
∈

o
+ (1 + 2) 1
n
∈

o´
for every . Let be the uniform distribution over states
³


´2
=1, i.e. assigns probability 2−to
every 
. Note the following features of : (i) The prior expectation of (01) equals (1212).
(ii) With slight abuse of notation, let () be the element of that contains . Then and 0 are
independent whenever () 6= (0). Now minimal adaptation of algebra from Stoye (2009a, propo-
sition 4) shows that lim→∞min∈
R
()= 2 (in particular, the values of Bayes responses
to priors converge to 2), thus inf∈D sup∈S () ≥2.
Proposition 6
(i)
For this proof, write ∆∗
for the quantity ∆∗from proposition 1(i) to emphasize its dependence
on . Stoye (2009a, proposition 3) shows that the least favorable prior which supports separated
inference across covariates can be described as follows: For every ∈X, (01) equals either
¡
(1 + ∆∗
)2(1 −∆∗
)2
¢
or
¡
(1 −∆∗
)2(1 + ∆∗
)2
¢
, where the two possibilities are equally
likely and are realized independently of each other for any 6= 0. To establish the claim, it therefore
suﬃces to show that ∆∗
= (−12). Thus, use (6) and a change of variables e∆=
√
∆∗
to write
∆∗

=
arg max
∆∈[01] ∆
µ0 −1
2
; 01 + ∆
2
¶
⇐⇒
√
∆∗
=
arg
max
∆∈[0
√
]
e∆−12
Ã
0 −1
2
; 01 + e∆−12
2
!
=
arg
max
∆∈[0
√
]
e∆
Ã
0 −1
2
; 01 + e∆−12
2
!

34


## PDF page 35

Now, the Berry-Esseen theorem yields

Ã
0 −1
2
; 1 + e∆−12
2
!
→Φ(0−e∆1)
for any sequence e∆s.t. e∆−12 →0 (thus the approximated sequence of binomial distributions
has nonvanishing variance). At the same time, arguments extremely similar to the evaluations after
(12) imply that the maximand is quasiconcave on
h
0
√

i
. It follows from standard arguments for
consistency of extremum estimators that
√
∆∗
→arg
max
∆∈[0∞) ∆Φ(0−∆1)
thus ∆∗
= (−12).
(ii)
This follows much like part (i), building on the observation that after writing ∆∗
= arg max ∆Φ(−∆; 0)
and noting Φ(−∆; 0) = Φ(−2∆; 042), one ﬁnds ∆∗
= ∆∗
1.
(iii)
Proposition 1 is easily extended to the case where is a random variable with known
distribution . In this case, combined with either independent or constrained randomization (or
even matched pairs if only takes even values) continues to achieve minimax regret.
The Nash
equilibrium supporting is just as before, except that ∆∗solves
∆∗= arg max ∆·
Z

µ0 −1
2
; 01 + ∆
2
¶

With this extension of proposition 1 in place, the proof is much like part (i). Speciﬁcally, let = 12
index any sequence of distributions of s.t. there exists a nonstochastic sequence with →∞
and
R
() →1. Then ∆∗
= (−12

) by essentially the same argument as before.
Example 1
Let ∈{01} indicate assigned treatment, let ∈{01} denote received treatment,
and let ∈{00011110} indicate a subject’s compliance type, where = 00 indicates never-takers,
= 01 indicates compliers, and so on. Then one can write
E(|= 1) = E(1|= 1= 01) Pr(= 01|= 1) + E(0|= 1= 00) Pr(= 00|= 1)
+ E(1|= 1= 11) Pr(= 11|= 1) + E(0|= 1= 10) Pr(= 10|= 1)
Treatment was assigned at random, thus E(1|= 1= ) = E(1|= ) and Pr(= |= 1) =
Pr(= ), in particular Pr(= 01|= 1) = 1 −. Also using that 01 ∈[01], write
E(|= 1) ∈[(1 −)E(1|= 01)(1 −)E(1|= 01) + ]
⇐⇒(1 −)E(1|= 01) ∈[E(|= 1) −E(|= 1)] 
35


## PDF page 36

Similar reasoning establishes that
(1 −)E(0|= 01) ∈[E(|= 0) −E(|= 0)] 
Use ∆= E(|= 1) −E(|= 0) to conclude
(1 −) (E(1|= 01) −E(0|= 01)) ∈[∆−∆+ ] 
Now write
e∆
=
E1 −E0
=
(E(1|= 01) −E(0|= 01)) Pr(= 01) + (E(1|6= 01) −E(0|6= 01)) Pr(6= 01)
=
(1 −) (E(1|= 01) −E(0|= 01))
|
{z
}
∈[∆−∆+]
+ (E(1|6= 01) −E(0|6= 01))
|
{z
}
∈[−11]
∈
[∆−2∆+ 2]
Together with the trivial e∆∈[−11], this establishes validity of the bounds. They are achieved by the
scenario indicated in the text, i.e. all noncompliers are of type = 10 and have individual treatment
eﬀects of either +1 (for the upper bound) or −1 (for the lower bound).
Example 2
The monotonicity assumption implies that ∈{000111}. With other variables as in
example 1, elementary probability calculus yields
E(|= 1) = E(1|= 1∈{0111}) Pr(∈{0111}|= 1) + E(0|= 1= 00) Pr(= 00|= 1)
E(|= 0) = E(0|= 0∈{0001}) Pr(∈{0001}|= 0) + E(1|= 0= 11) Pr(= 11|= 0)
Writing 0 = Pr(= 00) and 1 = Pr(= 11) and using independence of and , conclude
∆= E(|= 1) −E(|= 0)
= (1 −0) E(1|∈{0111}) + 0E(0|= 00) −(1 −1) E(0|∈{0001}) −1E(1|= 11)
thus (using that 01 ∈[01])
(1 −0) E(1|∈{0111}) −(1 −1) E(0|∈{0001}) ∈[∆−0∆+ 1] 
Yet one can also write
e∆
=
E1 −E0
=
(1 −0) E(1|∈{0111}) + 0E (1|= 00) −(1 −1) E(0|∈{0001}) −1E (0|= 11)
=
(1 −0) E(1|∈{0111}) −(1 −1) E(0|∈{0001})
|
{z
}
∈[∆−0∆+1]
+ 0E (1|= 00) −1E (0|= 11)
|
{z
}
∈[−10]
∈
[∆−0 −1∆+ 0 + 1] = [∆−∆+ ]
36


## PDF page 37

Together with e∆∈[−11], this establishes validity of the bounds; that they are best possible is again
easy to verify. Excluding always-takers means to additionally constrain (01) = (0), which does
not aﬀect this result.
Example 3
Write
e∆= E(1 −0) = (1 −)E(1 −0|= 1) + E(1 −0|= 0) ∈[(1 −)∆−(1 −)∆+ ] 
Example 4
Consider the problem of maximizing the true value of E0 conditional on E(0|= 1)
being ﬁxed at its observed value 0. Formally, solve
max
Z
0()
s.t.
R
0exp(+ )(1 + exp(+ ))()
R
exp(+ )(1 + exp(+ ))()
= 0
where 0= E(0|= ) as in the section on covariates and where the function 0as well as
(()) are choice parameters. Clearly the solution will have ∈{01} a.s. and 0= 1{= 0}.
This means that E(0) = Pr(0= 1) = Pr(= 0) and E(0|= 1) = Pr(0= 1|= 1) = Pr(=
0|= 1), where probabilities are taken w.r.t. the distribution of (). Now,
Pr(= 1|= 1)
Pr(= 0|= 1) = Pr(= 1|= 1) Pr(= 1)
Pr(= 1|= 0) Pr(= 0)
≤exp(+ )(1 + exp())
(1 + exp(+ )) exp()
Pr(= 1)
Pr(= 0) exp()Pr(= 1)
Pr(= 0) ≤exp()Pr(= 1)
Pr(= 0)
where this bound is not attainable but tight in the sense that Nature can make both weak inequalities
bind and can make the strict one arbitrarily close to binding by driving →−∞. Now some mild
algebra reveals that the problem’s value can be bounded above by
E(0) 
exp()E(0|= 1)
1 + (exp() −1)E(0|= 1)
with the same remark about tightness. This bound is used to bound e∆from below in the example.
The upper bound on E0 and the bounds on E1 can be derived similarly. Finally, the upper [lower]
bound on E1 and the lower [upper] bound on E0 can be attained (subject to the remark about
tightness) by choosing the same (()) and, therefore, in the same state of the world.
Proposition 7
(i)
Let be odd; the extension to even is as before. The result does not extend to matched
pairs or constrained randomization.
37


## PDF page 38

Step 1: Describing the equilibrium.
Every state implies expected values of latent outcomes
in the sampling universe (01) as well as true expected potential outcomes (e0e1), where e1 −e0 ∈
[(1 −0)−(1 −0)+] in accordance with (2). It will be seen that regret depends on the state
of the world only through (01e0e1), so states will be identiﬁed with these parameters. The least
favorable prior ∗randomizes evenly over
µ1 + ∆∗
2
1 −∆∗
2
min
½1 + ∆∗+ 
2
1
¾
max
½1 −∆∗−
2
0
¾¶

µ1 −∆∗
2
1 + ∆∗
2
max
½1 −∆∗−
2
0
¾
min
½1 + ∆∗+ 
2
1
¾¶

where the implied value of ∆∗= ∗
1 −∗
0 will be characterized later. The implied ATE e∆∗achieves its
upper bound in one state and its lower bound in the other.
Depending on parameter values, exactly one of two types of equilibrium obtains. In the “informative
equilibrium,” one has ∆∗0, and is a best response by minimal adaptation of the according
argument in proposition 1(i). In the “noninformative equilibrium,” one has ∆∗= 0, thus the sample
data are noise, and any treatment rule — including e
— is Bayes against ∗.
Step 2: Equilibrium when ≥1.
With ≥1, Nature sets ∆∗= 0 and e∆∗= 1. Thus the
sample data are noise, and any decision rule incurs expected regret of 12. At the same time, the no-
data rule −≡12 incurs maximal expected regret of 12 (a proof of this is just as in proposition
3(iv)). Hence, an equilibrium has been discovered. For the remainder of the proof, assume 1.
Step 3: Simplifying Nature’s best-response problem.
Nature’s response must be supported
on states that maximize
(e
) = max
n
(e1 −e0)(1 −Ee
())(e0 −e1)Ee
()
o

Note that e
depends on only through (−2). Recalling that (+)2 is distributed as a
binomial variable with parameters ((1 + 1 −0)2)), it follows that Ee
() depends on (01)
only through ∆. Furthermore, a state solves Nature’s best-response problem if its implied values of
(∆e∆) solve
max
∆∈[−11]
∆∈[∆−∆+]∩[−11]
max
n
e∆(1 −(∆))−e∆(∆)
o

where (∆) = Ee
() as before. As increases in ∆and e∆enters the objective linearly, this problem
can be simpliﬁed to
max
∆∈[−11] max {min{∆+ 1}(1 −(∆))−max{∆−−1}(∆)} 
38


## PDF page 39

For a further simpliﬁcation, note that (∆) = 1 −(−∆) by the construction of e
, thus
min{(−∆) + 1}(1 −(−∆)) = min{−∆+ 1}(∆) = −max{∆−−1}(∆)
Hence, the problem is solved by some ∆∗iﬀit is solved by −∆∗as well. With this in mind, there
always exists a best response of form ∗, where the number ∆∗must solve
max
∆∈[−11] {min{∆+ 1}(1 −(∆))}
and e∆∗= min{∆∗+ 1}. Finally, this objective is negative whenever ∆−and decreases in ∆
whenever ∆+ 1 ⇔∆(1 −), thus the above expression can be further simpliﬁed to
max
∆∈[−(1−)]∩[−11] (∆)(∆) = (∆+ ) (1 −(∆))
(15)
the problem that will be considered henceforth. Note that as 0 and 1 are assumed, the feasible
set for ∆(which will be suppressed below for brevity) always contains 0.
Step 4: Equilibrium when ≤.
In this case, e
() =

· 
1 () +
¡
1 −

¢
· 1
2, thus
(∆) = 1
2 + 
2∆, and (15) turns into
max
∆(∆+ )
µ1
2 −
2∆
¶
= max
∆
1
2
µ
−2
∆2
¶

which is maximized by ∆∗= 0, conﬁrming the noninformative equilibrium.
Step 5: Uniqueness of ∆∗.
Let now . This step shows that (15) is solved by a unique
∆∗; furthermore, this ∆∗has the same sign as 0(0) and in particular equals zero iﬀ0(0) = 0. For
= 1, direct evaluation of derivatives reveals that is concave. For ≥3, write
00(∆) = −20(∆) −(∆+ )00(∆)
(16)
and (recalling again that (; ) = (−)
¡

¢ R 1−
0
−−1(1 −))
(∆)
=
1 −+ 1
2
µ 
−1
2
¶
|
{z
}

Z
1−∆
2
0

−1
2 (1 −)
−1
2 −(1 −)−1
2
µ−2
−3
2
¶
|
{z
}

Z
1−∆
2
0

−3
2 (1 −)
−3
2 
0(∆)
=
2−(1 −∆2)
−1
2
+ (1 −)22−(1 −∆2)
−3
2
00(∆)
=
−2−(−1)∆(1 −∆2)
−3
2
−(1 −)22−(−3)∆(1 −∆2)
−5
2 
Some algebra yields
00(∆) = 2−(1 −∆2)
−5
2
⎡
⎣
−2(1 −∆2)2 −8(1 −)(1 −∆2)+
(−1)∆(1 −∆2) (∆+ ) + 4(1 −)(−3)∆(∆+ )
⎤
⎦
|
{z
}
(∆)

39


## PDF page 40

On (−1), the sign of this expression equals the sign of . Using ∆+ ≥0, is easily seen
to be negative on [−0]. Furthermore, is a polynomial of fourth degree in ∆with the following
properties (using ≥3 and ∆+ ≥0): The coeﬃcient on ∆4 is negative, thus is concave as
∆→±∞. The coeﬃcient on ∆2 is positive, thus is convex at ∆= 0. Thus, is ﬁrst convex then
concave on [0∞). But is it also easily veriﬁed that (0) 0 and (1) ≥0, which is consistent with
being ﬁrst convex then concave on [0∞) only if is ﬁrst negative then nonnegative on [01]. It
follows that is ﬁrst concave then convex on [−1]. As also (1) = 0, is quasiconcave on the
relevant range of ∆. As is diﬀerentiable at 0, the claim follows.
Step 6: Developing the informative equilibrium.
Initially restrict attention to decision rules
∗with ∗= 1. Evaluation of the combinatorial terms labeled () in step 5 reveals that among
these rules, 0(0) strictly increases in ∗, hence
0(0) = 
2 −0(0)
strictly decreases in ∗. Since ∗interpolates between neighboring ∗, 0(0) can be thought of as
a continuously decreasing function of ((∗−1) 2 + ∗). Hence, if 0(0) 0 for (∗∗) = (11),
then 0(0) 0 for ((∗−1) 2 + ∗) below some threshold, 0(0) = 0 for ((∗−1) 2 + ∗) on
the threshold, and 0(0) 0 for ((∗−1) 2 + ∗) above the threshold. Let ∗correspond to the
threshold. If ∗, then existence of an informative equilibrium follows: The planner plays ,
Nature’s best response is characterized by ∆∗≥0, hence equilibrium obtains. If ≥∗, existence
of a noninformative equilibrium follows: The planner plays ∗
∗+ (1 −∗)
∗−2, and Nature’s best
response is characterized by ∆∗= 0. It remains to verify whether 0(0) 0 for (∗∗) = (11).
Direct evaluation (namely, 0(0) = 12 if = 1) shows that this is the case iﬀ.
(ii)
Follows as in proposition 1.
(iii)
The equilibrium supporting this minimax regret treatment rule is very similar to the one
from part (i). In particular, ∗is the same except that ∆∗solves
∆∗=
⎧
⎨
⎩
arg max∆(∆+ ) Φ(−∆; 02)
in the informative equilibrium,
arg max∆(∆+ ) Φ
³
−∆; 02
2 2

´
in the noninformative equilibrium.
(17)
Steps 1 through 4 of the proof go through essentially unchanged, with the observations that e
is
Bayes given ∗and that e
depends on only through 1 −0 becoming easier. Step 5 is unchanged
up to (16). To continue from there, use (14) and the expressions immediately after it in the text to
write
00(∆) =
1
√
22 exp
µ
−∆2
22
¶
·
µ 
2 ∆2 + 
2 ∆−2
¶

40


## PDF page 41

Using standard formulae for quadratic equations, this expression is negative on
Ã
−
2−
r
2
42 + 22−
2+
r
2
42 + 22
!

an interval that contains [−0], and nonnegative otherwise. Step 5 can then be completed as before.
Regarding step 6, 0(0) = (2)−12−1 continuously decreases in and approaches 0 as →∞.
Thus, if 0(0) = 
2 −0(0) 0, then the ﬁrst-order condition 0(0) = 0 can be achieved by increasing
2. Speciﬁcally, algebra shows that
0(0) ≥0 ⇐⇒2 ≥2
2
2

If 2 is below this threshold, the decision maker can increase it artiﬁcially by replacing with + ,
where ∼
³
02
2 2
−2´
and then applying . Simple algebra reveals that this is equivalent to
the rule given in the proposition.
Corollary 8
Follows by evaluating (15) respectively (17).
Proposition 9
This is very similar to proposition 7, and I only point out necessary adaptations to
part (i).
Step 1: Describing the equilibrium.
As before, except that the algebraic expression for the
bounds on e∆in terms of ∆changed.
Step 2:
No analog to this step is needed.
Step 3: Simplifying Nature’s best-response problem.
(e
) depends on only through
(01e0e1) = (E(0|= 1)E(1|= 1)E(0)E(1)) 
and Nature’s best-response problem boils down to
max
(0101)∈[01]4 max {(e1 −e0) (1 −(∆)) (e0 −e1) (∆)}
s.t.
0
exp() + (1 −exp())0
≤e0 ≤
exp()0
1 + (exp() −1)0
1
exp() + (1 −exp())1
≤e1 ≤
exp()1
1 + (exp() −1)1

Inspection of the way in which (e0e1) enter the objective reveals immediate simpliﬁcation to
max
(01)∈[01]2 max
⎧
⎨
⎩
³
exp()1
1+(exp()−1)1 −
0
exp()+(1−exp())0
´
(1 −(∆)) 
³
exp()0
1+(exp()−1)0 −
1
exp()+(1−exp())1
´
(∆)
⎫
⎬
⎭
41


## PDF page 42

This objective does not depend on (01) only through ∆. However, evaluation of ﬁrst and second
derivatives reveals that the problem
max
(01)∈[01]2:
1=0+∆
½
exp()1
1 + (exp() −1)1
−
0
exp() + (1 −exp())0
¾
is solved by 0 = (1−∆)2 = 1−1, and similarly for
³
exp()0
1+(exp()−1)0 −
1
exp()+(1−exp())1
´
. It follows
that a best response for Nature must have 0 = 1 −1, in which case the maximization problem can
be further simpliﬁed to
max
∆∈[−11] max
⎧
⎪
⎪
⎪
⎨
⎪
⎪
⎪
⎩
(1 + ∆) exp() −(1 −∆)
(1 + ∆) exp() + (1 −∆)
|
{z
}
(∆)
(1 −(∆)) 1 + ∆−(1 −∆) exp()
1 + ∆+ (1 −∆) exp()(∆)
⎫
⎪
⎪
⎪
⎬
⎪
⎪
⎪
⎭

This objective exhibits the same symmetry as before, thus a least favorable prior can be constructed
as before. Also taking into account that (∆) 0 if ∆(1 −exp ) (1 + exp ), whereas (∆) 1
for any ∆1, ∆∗must solve
max
∆∈[(1−exp )(1+exp )1] (∆)(∆) = (∆) (1 −(∆)) 
(18)
the problem that will be analyzed henceforth.
Step 4: Equilibrium when ≥ln
¡
2 +
√
5
¢
.
In this case, (∆) = 1
2 −
2 exp()
exp(2)−1∆, thus (18)
simpliﬁes to
max
∆(∆)
µ1
2 −
2 exp ()
exp(2) −1∆
¶

By evaluating derivatives, this can be veriﬁed to be solved by ∆∗= 0 as required. (Readers who wish
to verify algebra should take note that 0(∆) = 4 exp () ((1 + ∆) exp () + (1 −∆))2.)
Step 5: Uniqueness of ∆∗.
The argument for quasiconcavity of becomes more complex, the
remainder is as before. For = 1, one can verify concavity of by evaluating derivatives. For ≥3,
observe ﬁrst that is increasing and concave, whereas algebra from the preceding proof revealed that
1 −(∆) is decreasing and concave, over ∆∈[−10]. These facts jointly imply that is concave on
[(1 −exp ) (1 + exp )0]. It is also easily veriﬁed that (0) =
exp −1
2(exp +1) 0 and that (1) = 0. It
follows that if 0(0) ≥0, then (∆) has a critical point ∆0 on [01]. Let = (∆0) and = 0(∆0),
then 0(∆) = (∆0)+0(∆0)(∆−∆0) is the tangent to at ∆0. As is concave with positive intercept,
0 is positive aﬃne, thus (∆) ≤0(∆)(1 −(∆)). But with 0 being positive aﬃne, algebra from
proposition 7, step 5, can be entirely mimicked to show that 0(∆)(1 −(∆)) is quasiconcave on [01],
is positive and increasing at 0, and equals 0 at 1. It follows that 0(1 −) has at most one maximum
on [01], and any such maximum obtains iﬀa ﬁrst-order condition holds. But

∆0(∆0)(1 −(∆0)) =
42


## PDF page 43

0(∆0)(−0(∆0)) + 0
0(∆0)(1 −(∆0)) = (∆0)(−0(∆0)) + 0(∆0)(1 −(∆0)) = 0, so the maximum
occurs at ∆0. Since also 0(∆0)(1 −(∆0)) = (∆0)(1 −(∆0)), it follows that (∆) is uniquely
maximized at ∆0.
Step 6: Developing the informative equilibrium.
This is essentially as before. The crucial
condition for 0(0) ≥0 at (∗∗) = (11) now is
0(0) −(0) ≥0
which can be veriﬁed to obtain iﬀ≤ln
¡
2 +
√
5
¢
.
Corollary 10
Follows by evaluating (18). or an analogous expression for the Gaussian case.
References
[1] Angrist, J.D., G.W. Imbens, and D.B. Rubin, 1996. Identiﬁcation of Causal Eﬀects Using Instru-
mental Variables. Journal of the American Statistical Association, 91: 444-455.
[2] Balke, A. and J. Pearl, 1997. Bounds on Treatment Eﬀects from Studies with Imperfect Compli-
ance. Journal of the American Statistical Association, 92, 1172—6.
[3] Bergemann, D. and K.H. Schlag, 2007. Robust Monopoly Pricing. Cowles Foundation Discussion
Paper 1527R.
[4] –, 2008. Pricing Without Priors. Journal of the European Economic Association (Papers and
Proceedings), 6, 560-569.
[5] Brock, W.A., 2006. Proﬁling Problems with Partially Identiﬁed Structure. Economic Journal, 116,
F427-F440.
[6] Brock, W.A., and C.F. Manski, 2011. Competitive Lending with Partial Knowledge of Loan
Repayment: Some Positive and Normagive Analysis. Journal of Money, Credit, and Banking,
43, 441-459.
[7] Canner, P.L., 1970. Selecting One of Two Treatments when the Responses are Dichotomous.
Journal of the American Statistical Association, 65, 293-306.
[8] Chamberlain, G., 2000. Econometrics and Decision Theory. Journal of Econometrics, 95, 255-283.
[9] –, 2011. Bayesian Aspects of Treatment Choice. In J.Geweke, G. Koop, and H. van Dijk (eds.),
The Oxford Handbook of Bayesian Econometrics. Oxford University Press.
[10] Cucconi, O, 1968. Contributi all’Analisi Sequenziale nel Controllo di Accettazione per Variabili.
Atti dell’ Associazione Italiana per il Controllo della Qualità, 6, 171-186.
43


## PDF page 44

[11] Dehejia, R., 2005. Program Evaluation as a Decision Problem. Journal of Econometrics, 125,
141-173.
[12] Eozenou, P., J. Rivas, and K.H. Schlag, 2006. Minimax Regret in Practice — Four Examples on
Treatment Choice. Discussion paper, European University Institute.
[13] Gupta,
S.S.,
and S.N. Hande,
1992. On Some Nonparametric Selection Procedures. In
A.K.Md.E.Saleh (ed.), Nonparametric Statistics and Related Topics. Elsevier.
[14] Hill, S., and B. Kreider, 2009. Partially Identifying Treatment Eﬀects with an Application to
Covering the Uninsured. Journal of Human Resources, 44, 409-449.
[15] Hirano, K. and J.R. Porter, 2009. Asymptotics for Statistical Treatment Rules. Econometrica, 77,
1683-1701.
[16] Manski, C.F., 1989. Anatomy of the Selection Problem. Journal of Human Resources, 24, 343-360.
[17] –, 2000. Identiﬁcation Problems and Decisions under Ambiguity: Empirical Analysis of Treat-
ment Response and Normative Analysis of Treatment Choice. Journal of Econometrics, 95,
415-442.
[18] –, 2003. Partial Identiﬁcation of Probability Distributions. Springer Verlag.
[19] –, 2004. Statistical Treatment Rules for Heterogeneous Populations. Econometrica, 72: 1221-
1246.
[20] –, 2006. Search Proﬁling with Partial Knowledge of Deterrence. Economic Journal, 116, F385-
F401.
[21] –, 2007a. Minimax-Regret Treatment Choice with Missing Outcome Data. Journal of Economet-
rics, 139, 105-115.
[22] –, 2007b. Identiﬁcation for Prediction and Decision. Harvard University Press.
[23] –, 2009. Diversiﬁed Treatment under Ambiguity. International Economic Review, 50, 1013-1041.
[24] –, 2010. Identiﬁcation of Treatment Eﬀects with Social Interactions. Discussion paper, North-
western University.
[25] Manski, C.F. and A. Tetenov, 2007. Admissible Treatment Rules for a Risk-averse Planner with
Experimental Data on an Innovation. Journal of Statistical Planning and Inference 137: 1998-
2010.
[26] Parmigiani, G., 1992. Minimax, Information, and Ultrapessimism. Theory and Decision, 33, 241-
252.
[27] Savage, L.J., 1951. The Theory of Statistical Decisions. Journal of the American Statistical Asso-
ciation, 46, 55-67.
44


## PDF page 45

[28] –, 1954. The Foundations of Statistics. Wiley.
[29] Schlag, K.H., 2003. How to Minimize Maximum Regret under Repeated Decision-Making. Dis-
cussion paper, European University Institute.
[30] –, 2006. Eleven. Discussion paper, European University Institute.
[31] Stoye, J., 2007. Minimax Regret Treatment Choice with Incomplete Data and Many Treatments.
Econometric Theory, 23, 190-199.
[32] –, 2009a. Minimax Regret Treatment Choice with Finite Samples. Journal of Econometrics 151:
70-81.
[33] –, 2009b. Minimax Regret Treatment Choice with Missing Data: An Application to Young
Oﬀenders. Journal of Statistical Theory and Practice, 3, 239-254.
[34] –, 2009c. Minimax Regret. In S.N. Durlauf and L.E. Blume (eds.), The New Palgrave Dictionary
of Economics.
[35] Tetenov, A., 2009a. Statistical Treatment Choice Based on Asymmetric Minimax Regret Criteria.
Discussion paper, Collegio Carlo Alberto.
[36] –, 2009b. Measuring Precision of Statistical Inference on Partially Identiﬁed Parameters. Discus-
sion paper, Collegio Carlo Alberto.
[37] Vytlacil, E., 2002. Independence, Monotonicity, and Latent Index Models: An Equivalence Result.
Econometrica, 70, 331-341.
[38] Wald, A., 1945. Statistical Decision Functions Which Minimize the Maximum Risk. Annals of
Mathematics, 46, 265-280.
[39] –, 1950. Statistical Decision Functions. Wiley.
[40] Worrall, J., 2007. Evidence in Medicine and Evidence-Based Medicine. Philosophical Compass 2:
981-1022.
45
