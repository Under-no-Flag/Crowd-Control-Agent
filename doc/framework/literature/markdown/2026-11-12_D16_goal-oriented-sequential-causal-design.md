| Published     | in Transactions | on Machine | Learning        | Research | (09/2026)    |                  |     |
| ------------- | --------------- | ---------- | --------------- | -------- | ------------ | ---------------- | --- |
| Goal-Oriented |                 | Sequential |                 | Bayesian | Experimental | Design           | for |
| Causal        | Learning        |            |                 |          |              |                  |     |
| Zheyu         | Zhang∗          |            |                 |          |              | zheyuz@umich.edu |     |
| Department    | of Computer     | Science    | and Engineering |          |              |                  |     |
| University    | of Michigan     |            |                 |          |              |                  |     |
| Ann Arbor,    | MI 48109,       | USA        |                 |          |              |                  |     |
| Jiayuan       | Dong∗           |            |                 |          |              |                  |     |
jiayuand@umich.edu
| Department                                         | of Mechanical | Engineering |     |     |     |     |     |
| -------------------------------------------------- | ------------- | ----------- | --- | --- | --- | --- | --- |
| 6202 voN 4  ]GL.sc[  2v95370.7052:viXra University | of Michigan   |             |     |     |     |     |     |
| Ann Arbor,                                         | MI 48109,     | USA         |     |     |     |     |     |
Jie Liu
drjieliu@umich.edu
| Gilbert S. | Omenn Department | of Computational                           |                 | Medicine | and Bioinformatics |                 |     |
| ---------- | ---------------- | ------------------------------------------ | --------------- | -------- | ------------------ | --------------- | --- |
| Department | of Computer      | Science                                    | and Engineering |          |                    |                 |     |
| University | of Michigan      |                                            |                 |          |                    |                 |     |
| Ann Arbor, | MI 48109,        | USA                                        |                 |          |                    |                 |     |
| Xun Huan   |                  |                                            |                 |          |                    | xhuan@umich.edu |     |
| Department | of Mechanical    | Engineering                                |                 |          |                    |                 |     |
| University | of Michigan      |                                            |                 |          |                    |                 |     |
| Ann Arbor, | MI 48109,        | USA                                        |                 |          |                    |                 |     |
| Reviewed   | on OpenReview:   | https://openreview.net/forum?id=6dVCZT7pO2 |                 |          |                    |                 |     |
Abstract
We present GO-CBED1, a goal-oriented Bayesian framework for sequential causal experimen-
tal design. Unlike conventional approaches that select interventions aimed at inferring the
full causal model, GO-CBED directly maximizes the expected information gain (EIG) on
user-specified causal quantities of interest, enabling more targeted and efficient experimen-
tation. The framework is both non-myopic, optimizing over entire intervention sequences,
and goal-oriented, targeting only model aspects relevant to the causal query. To address the
intractability of exact EIG computation, we introduce a variational lower bound estimator,
optimized jointly through a transformer-based policy network and normalizing flow-based
variational posteriors. The resulting policy enables real-time decision-making via an amor-
tized network. We demonstrate that GO-CBED consistently outperforms existing baselines
across various causal reasoning and discovery tasks—including synthetic structural causal
models and semi-synthetic gene regulatory networks—particularly in settings with limited
experimental budgets and complex causal mechanisms. Our results highlight the benefits of
aligning experimental design objectives with specific research goals and of forward-looking
|     | sequential planning. |     |     |     |     |     |     |
| --- | -------------------- | --- | --- | --- | --- | --- | --- |
1 Introduction
A structural causal model (SCM) provides a mathematical framework for representing causal relationships
via a directed acyclic graph (DAG). SCMs are foundational across domains such as genomics and precision
∗Equalcontribution.
1Thesourcecodeisavailableathttps://github.com/HowIII/gocbed
1

| Published | in  | Transactions |     | on Machine |     | Learning Research |     | (09/2026) |     |     |     |
| --------- | --- | ------------ | --- | ---------- | --- | ----------------- | --- | --------- | --- | --- | --- |
CausalModelwithTargetedQuery ConventionalOEDforModelParameters Goal-OrientedOEDforTargetQuery
|     |     |               |      |     |     | E I G :  |     | E I G :  | E I G : | E I G  | :   |
| --- | --- | ------------- | ---- | --- | --- | -------- | --- | -------- | ------- | ------ | --- |
|     |     | 𝜽𝟏𝟐∼𝑵(𝝁,𝟏𝟐	𝝈𝟏 | 𝟐 𝟐) |     |     | 1 5 . 59 |     | 1 0 . 82 | 1 .9 8  | 2 .9 6 |     |
|     | 𝑿𝟏  |               |      | 𝑿𝟐  |     |          |     |          | 𝑿𝟏      | 𝑿𝟐     |     |
|     |     |               |      |     |     | 𝑿𝟏       |     | 𝑿𝟐       |         |        |     |
E I G :
|     |           |     |     |     |     | E I G :   |     |     |                   |     |            |
| --- | --------- | --- | --- | --- | --- | --------- | --- | --- | ----------------- | --- | ---------- |
|     |           | 𝑿𝟑  |     |     | 𝑿𝟒  | 9 .4 6 𝑿𝟑 |     | 𝑿𝟒  | 9 .0 2 E I G : 𝑿𝟑 |     | 𝑿𝟒 E I G : |
|     | 𝒅𝒐(𝑿𝟑=𝟏𝟎) |     |     |     |     |           |     |     | 4 .7 9            |     | 0 .3 2     |
EIG:
|     |     |     |     |     |     | EIG:    |     |          | EIG: EIG:    |     |         |
| --- | --- | --- | --- | --- | --- | ------- | --- | -------- | ------------ | --- | ------- |
|     |     |     |     |     |     | 8.23 𝑿𝟓 |     | 𝑿𝟔       | 6.64 0.11 𝑿𝟓 |     | 𝑿𝟔 0.48 |
|     |     | 𝑿𝟓  |     |     | 𝑿𝟔  |         |     |          |              |     |         |
|     |     |     |     |     |     |         |     | HGIH 1 2 | 3 4 5 6 LOW  |     |         |
InterventionRanking
Figure 1: Illustration of goal-oriented versus conventional BOED for causal learning. Left: A linear Gaussian
SCM with six nodes; the experimental goal is to estimate the causal effect of the intervention do(X =10)
3
on node and . Middle: Conventional BOED selects interventions that maximize EIG over all model
|     | X   | X   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 5   | 6   |     |     |     |     |     |     |     |     |     |
parameters, resulting in X and X being selected as the best. Right: Our GO-CBED approach selects
|     |     |     |     | 1   | 2   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
interventions by directly maximizing EIG for the specific causal query, leading to a different intervention that
| prioritizes | nodes | most | relevant | to  | the query, | i.e., X | and X | .   |     |     |     |
| ----------- | ----- | ---- | -------- | --- | ---------- | ------- | ----- | --- | --- | --- | --- |
|             |       |      |          |     |            |         | 3     | 2   |     |     |     |
medicine (Tejada-Lapuerta et al., 2023), economics (Varian, 2016), and the social sciences (Sobel, 2000;
Imbens, 2024), where understanding the cause-effect relationships is central to scientific inquiry. Key tasks in
causal modeling include: discovery, which learns the DAG structure; estimation, which fits
|     |     |     | causal |     |     |     |     |     | mechanism |     |     |
| --- | --- | --- | ------ | --- | --- | --- | --- | --- | --------- | --- | --- |
thestructuralequationsrelatingeachvariabletoitscauses;andcausal reasoning,whichanswersinterventional
andcounterfactualqueries. Allsuchtasksdependondata. Purelyobservationaldataaregenerallyinsufficient
to recover the causal model: under the standard Markov and faithfulness assumptions they identify the
structureonlyuptoaMarkovequivalenceclass, leavingmanyedgeorientationsundetermined, andrecovering
interventional effects further requires a known structure together with admissibility conditions, such as a
valid back-door or front-door adjustment, that need not hold (Pearl, 2009). Interventional data resolve these
ambiguities, orienting the remaining edges and revealing effects that are not identifiable observationally.
Because such experiments are expensive and limited, careful experimental design is essential.
A Bayesian approach to optimal experimental design (BOED) (Lindley, 1956; Chaloner & Verdinelli, 1995;
Rainforth et al., 2024; Huan et al., 2024) addresses this challenge by selecting interventions that maximize
the expected information gain (EIG). BOED provides a principled framework for handling uncertainty in
both causal structure and mechanisms. However, most existing causal BOED methods focus on
|     |     |     |     |     |     |     |     |     |     |     | learning the |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------ |
full model—for causal discovery or mechanism identification—regardless of the scientific goal.
In many real-world applications, the objective is more focused on reasoning: researchers aim to
causal
estimate the effect of a specific intervention, rather than recover the entire causal system. For instance, in
drug discovery, it is often more important to understand how particular molecular targets influence disease
pathways than to map the full biological network. Shown in Figure 1, optimizing for full model parameters
(middle) leads to experiments that are misaligned with such targeted goals (left), resulting in inefficient use
of resources (compared to right). This motivates a goal-oriented approach to BOED—one that tailors
| interventions |     | to the | specific | causal | queries | that matter | the | most. |     |     |     |
| ------------- | --- | ------ | -------- | ------ | ------- | ----------- | --- | ----- | --- | --- | --- |
Recent work by Toth et al. (2022) begins to address goal-oriented causal design, but adopts a myopic
strategy—selecting only the next experiment without planning ahead. More broadly, most causal BOED
approaches are greedy, optimizing interventions one step at a time without accounting for how early decisions
influence future learning. Overcoming this limitation requires a framework, which we formulate
non-myopic
as a Markov decision process and solve using tools from reinforcement learning (RL) (Rainforth et al., 2024,
| §4), (Huan | et  | al., 2024, | §5). |     |     |     |     |     |     |     |     |
| ---------- | --- | ---------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
To address these challenges, we propose Goal-Oriented Causal Bayesian Experimental Design (GO-
CBED), a novel framework for sequential, non-myopic causal experimental design that:
2

| Published | in Transactions | on Machine   | Learning | Research (09/2026) |               |             |                  |
| --------- | --------------- | ------------ | -------- | ------------------ | ------------- | ----------- | ---------------- |
| •         |                 |              |          | queries, using     | a variational | lower-bound | estimator (Poole |
| Directly  | targets         | user-defined | causal   |                    |               |             |                  |
et al., 2019; Barber & Agakov, 2004) to efficiently approximate the EIG on these specific quantities
| of  | interest (QoIs); |     |     |     |     |     |     |
| --- | ---------------- | --- | --- | --- | --- | --- | --- |
• across full experimental sequences via a learned RL policy;
| Plans   | non-myopically |              |                                                            |     |     |     |     |
| ------- | -------------- | ------------ | ---------------------------------------------------------- | --- | --- | --- | --- |
| •       |                |              | selectionthroughanamortizedtransformer-basedpolicy,trained |     |     |     |     |
| Enables | real-time      | intervention |                                                            |     |     |     |     |
| offline | for fast       | deployment.  |                                                            |     |     |     |     |
Our key contributions include: a goal-oriented framework that substantially improves experimental
efficiency for specific causal queries; a that captures synergies between
|     |     |     | sequential, | non-myopic | strategy |     |     |
| --- | --- | --- | ----------- | ---------- | -------- | --- | --- |
interventions; and empirical results showing that GO-CBED achieves strong performance on query-focused
experimental design tasks, particularly in settings where the downstream objective involves specific causal
| quantities | of interest. |     |     |     |     |     |     |
| ---------- | ------------ | --- | --- | --- | --- | --- | --- |
| 2 Related  | Work         |     |     |     |     |     |     |
GO-CBED builds upon and synthesizes advances from three key areas: causal BOED, goal-oriented BOED,
| and non-myopic | sequential | BOED. |     |     |     |     |     |
| -------------- | ---------- | ----- | --- | --- | --- | --- | --- |
Early work in causal BOED demonstrated the utility of active interventions for efficiently uncovering causal
graph structures, moving beyond passive observational learning (Murphy, 2001; Tong & Koller, 2001; Cho
et al., 2016; Ness et al., 2018; von Kügelgen et al., 2019; Agrawal et al., 2019; Sussex et al., 2021). Subsequent
researchexpandedtolearningfullSCMs,includingtheselectionofbothinterventiontargetsandvalues(Tigas
et al., 2022; 2023). More recent work has highlighted the importance of tailoring experiments to specific
causal QoIs (Toth et al., 2022). However, many of these approaches remain myopic—focusing on single-step
gains—or are oriented toward global fidelity rather than user-specific causal objectives.
Inparallel,thebroaderBOEDliteraturehasseengrowinginterestingoal-orientateddesign,whereexperiments
are optimized for their utility to downstream tasks (Attia et al., 2018; Wu et al., 2021; Neiswanger et al.,
2021; Huang et al., 2024; Smith et al., 2023; Zhong et al., 2024). These methods have shown substantial
benefits in predictive settings, particularly with complex nonlinear models. However, they generally do not
address the unique challenges of causal inference, including the interventional nature of learning and the
| structural | constraints | of SCMs. |     |     |     |     |     |
| ---------- | ----------- | -------- | --- | --- | --- | --- | --- |
Recognizing the limitations of greedy approaches, non-myopic sequential BOED seeks to optimize entire
experimental trajectories rather than one step at a time. Approaches based on amortized policy learning
and RL (Foster et al., 2021; Blau et al., 2022; Shen & Huan, 2023; Shen et al., 2025; Blau et al., 2023) have
shown promise in this area. Yet in the causal setting, non-myopic strategies often focus solely on structure
learning (Annadani et al., 2024; Gao et al., 2024) and do not integrate flexible, user-defined causal goals into
| the long-term | optimization | framework. |     |     |     |     |     |
| ------------- | ------------ | ---------- | --- | --- | --- | --- | --- |
GO-CBED bridges these domains by introducing a non-myopic, goal-oriented approach to sequential experi-
mental design in causal settings. It enables strategic planning of intervention sequences explicitly optimized
to answer user-specified causal queries—such as estimating particular effects or critical mechanisms—within
complex SCMs. Unlike prior methods that are goal-oriented but myopic (Toth et al., 2022), non-myopic but
focused on structure learning (Annadani et al., 2024; Gao et al., 2024), or budgeted but targeted only at
causal structure via greedy selection (Agrawal et al., 2019), GO-CBED unifies both objectives, maximizing
long-term utility for causal reasoning. A more comprehensive discussion of related work is provided in
| Appendix | B.  |     |     |     |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- | --- |
3 Preliminaries
SCMs(Pearl,2009)providearigorousmathematicalframeworkforrepresenting
StructuralCausalModels
and reasoning about cause-effect relationships. An SCM defines a collection of random variables X =
{X ,...,X }, structured by a DAG G:={V,E}. The SCM is denoted M:={G,θ,P }, where G encodes
| 1   | d   |     |     |     |     |     | ϵ   |
| --- | --- | --- | --- | --- | --- | --- | --- |
3

| Published |     | in Transactions |     | on Machine |     | Learning | Research | (09/2026) |     |     |     |     |
| --------- | --- | --------------- | --- | ---------- | --- | -------- | -------- | --------- | --- | --- | --- | --- |
the causal structure, parameterizes the causal mechanisms, and = Q is the exogenous noise
|     |     |     |     | θ   |     |     |     |     |     | P   | P    |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
|     |     |     |     |     |     |     |     |     |     | ϵ   | i ϵi |     |
distribution; together they induce a joint distribution over X. In the linear-Gaussian special case θ reduces
to a weighted adjacency matrix whose support is G, but in general (e.g., neural-network mechanisms) does
θ
not encode the structure, so we retain G to specify the parent sets pa(i). Each variable X is determined by
i
its parents in the graph and an exogenous noise term via a structural equation:
|     |     |     |     |     | X   | =f (X | ,θ    | ;ϵ ), ∀i∈V. |     |     |     | (1) |
| --- | --- | --- | --- | --- | --- | ----- | ----- | ----------- | --- | --- | --- | --- |
|     |     |     |     |     |     | i i   | pa(i) | i i         |     |     |     |     |
Here, X denotes the parent variables of X in G, f is a causal mechanism parameterized by θ , and
|     |     | pa(i) |     |     |     |     | i   | i   |     |     |     | i   |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
is an independent noise variable. The SCM thus defines a joint distribution over X, enabling causal
ϵ ∼P
i ϵi
| reasoning |     | and interventional |     | analysis. |     |     |     |     |     |     |     |     |
| --------- | --- | ------------------ | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
Interventions (Experimental Designs) SCMs support formal reasoning about interventions—i.e.,
external manipulations to the system. A (or hard) intervention on a subset of variables , denoted
|     |     |     |     |     |     | perfect |     |     |     |     | X   |     |
| --- | --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- |
I
by do(X =s ) (Pearl, 2009), replaces the corresponding structural equations with fixed values s , modifying
|     |     | I I |     |     |     |     |     |     |     |     | I   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
the data-generation process. This introduces an SCM, which leads to a new distribution over
interventional
the variables. Assuming causal sufficiency and independent noise (Spirtes et al., 2000), the interventional
| distribution |     | follows | the | Markov | factorization: |     |     |     |     |     |     |     |
| ------------ | --- | ------- | --- | ------ | -------------- | --- | --- | --- | --- | --- | --- | --- |
Y
|     |     |     |     | p(X|M,ξ)= |     |     | p(X |X | ,θ    | ,do(X | =s )), |     | (2) |
| --- | --- | --- | --- | --------- | --- | --- | ------ | ----- | ----- | ------ | --- | --- |
|     |     |     |     |           |     |     | j      | pa(j) | j     | I I    |     |     |
j∈V\I
where the design variable :={I,s encodes both the intervention target and the intervention value .
|     |     |     |     | ξ   | }   |     |     |     |     | I   |     | s   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | I   |     |     |     |     |     |     | I   |
Interventions form the foundation for both causal discovery (i.e., identifying G) and causal reasoning (i.e.,
| estimating    |     | interventional |            | effects). |     |           |     |              |     |             |                   |        |
| ------------- | --- | -------------- | ---------- | --------- | --- | --------- | --- | ------------ | --- | ----------- | ----------------- | ------ |
|               |     |                |            |           |     |           |     | Conventional |     | causal BOED | methods typically | follow |
| Goal-Oriented |     |                | Sequential | Bayesian  |     | Framework |     |              |     |             |                   |        |
a two-step procedure: first, learn the full model, and then use it to answer causal queries. Such an approach
can be inefficient when only a small subset of causal QoIs matter, as it may spend significant resources
| learning |     | aspects | of the | model irrelevant |     | to the target |     | queries. |     |     |     |     |
| -------- | --- | ------- | ------ | ---------------- | --- | ------------- | --- | -------- | --- | --- | --- | --- |
To address this inefficiency, we adopt a goal-oriented perspective: rather than learning the entire model, we
design experiments to directly improve our ability to answer specific causal queries. We formalize this using a
query function H that maps the causal model M to the desired quantity z =H(M;ϵ ), where ϵ captures
|     |     |     |     |     |     |     |     |     |     |     | z   | z   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
any inherent stochasticity in the query. For example, setting =G corresponds to causal discovery, while
z
z =Xdo(Xj=ψj) corresponds to estimating the causal effect of setting X =ψ on X from a distribution of
|          | i   |              |        |      |     |     |     |     |     | j j | i   |     |
| -------- | --- | ------------ | ------ | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
| possible |     | intervention | values | ∼p(ψ | ).  |     |     |     |     |     |     |     |
ψ
|     |     |     |     | j   | j   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
At experiment stage t of a sequence of T experiments, let the history be h := {ξ ,x }, where ξ and
|     |     |     |     |     |     |     |     |     |     | t   | 1:t 1:t | τ   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- |
denote the design and outcome of the τ-th interventional experiment. The belief over the causal model
x τ
| M={G,θ} |     | is updated |     | via Bayes’ | rule:2 |       |      |       |      |     |     |     |
| ------- | --- | ---------- | --- | ---------- | ------ | ----- | ---- | ----- | ---- | --- | --- | --- |
|         |     |            |     |            |        | p(G|h | )p(x | |G,h  | ,ξ ) |     |     |     |
|         |     |            |     | p(G|h      | )=     |       | t−1  | t t−1 | t    |     |     | (3) |
,
|     |     |     |     |         | t   |         | p(x |h | ,ξ )        |      |      |     |     |
| --- | --- | --- | --- | ------- | --- | ------- | ------ | ----------- | ---- | ---- | --- | --- |
|     |     |     |     |         |     |         | t      | t−1 t       |      |      |     |     |
|     |     |     |     |         |     | p(θ|G,h |        | )p(x |G,θ,h |      | ,ξ ) |     |     |
|     |     |     |     | p(θ|G,h |     | )=      | t−1    | t           | t−1  | t ,  |     |     |
|     |     |     |     |         |     | t       | p(x    |             | )    |      |     |     |
|     |     |     |     |         |     |         |        | t |G,h t−1  | ,ξ t |      |     |     |
where the marginal likelihood p(x |G,h ,ξ ) is computed by integrating over θ. However, our primary
|     |     |     |     |     | t   | t−1 t |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
interest lies not in inferring the full model M, but in updating beliefs about the target query z. This is
| captured |     | by the posterior-predictive |     |     | distribution: |     |     |     |     |     |     |     |
| -------- | --- | --------------------------- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- |
Z
X
|     |     |     |     | p(z|h | )=  | p(z|G,θ,h |     | )p(G|h | )p(θ|G,h | )dθ. |     | (4) |
| --- | --- | --- | --- | ----- | --- | --------- | --- | ------ | -------- | ---- | --- | --- |
|     |     |     |     |       | t   |           |     | t t    |          | t    |     |     |
G
2WhenobservationaldataD isavailablepriortodesigninginterventions,alldistributionsareimplicitlyconditionedonD.
SeeAppendixC.6forfurtherdetails.
4

| Published | in Transactions | on  | Machine | Learning | Research | (09/2026) |     |     |     |     |     |
| --------- | --------------- | --- | ------- | -------- | -------- | --------- | --- | --- | --- | --- | --- |
4 Goal-Oriented Sequential Causal Bayesian Experimental Design
GO-CBED seeks an optimal policy :h that maximizes the EIG on the
| Problem | Statement         |     |          |                   |        |     | π t−1 | →ξ t |     |     |     |
| ------- | ----------------- | --- | -------- | ----------------- | ------ | --- | ----- | ---- | --- | --- | --- |
| target  | causal QoI z over | a   | sequence | of T experiments: |        |     |       |      |     |     |     |
|         |                   |     | π∗       | =argmax           | I (π), |     |       |      |     |     |     |
T
π
|     |     |     |     |     |     | (cid:20) | (cid:18) | )(cid:19)(cid:21) |     |     |     |
| --- | --- | --- | --- | --- | --- | -------- | -------- | ----------------- | --- | --- | --- |
p(z |h
|     |     |     | I (π)=E |                     |     |     | log | T    | ,   |     | (5) |
| --- | --- | --- | ------- | ------------------- | --- | --- | --- | ---- | --- | --- | --- |
|     |     |     | T       | p(M)p(hT|M,π)p(z|M) |     |     |     | p(z) |     |     |     |
subject to the constraint that designs follow the policy: ξ = π(h ) for all t. This formulation is goal-
|     |     |     |     |     |     | t   | t−1 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
oriented, as it directly targets EIG on specific causal QoIs rather than the full model, and non-myopic, as it
optimizes the entire sequence of interventions rather than selecting each greedily. An equivalent formulation
based on incremental (stage-wise) EIG after each experiment is also possible; see Appendix A.1 for details.
The EIG on defined in equation 5, , is also the mutual information between and . When is
|     | z   |     |     | I   |     |     |     |     | z   | h   | z   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | T   |     |     |     |     |     | T   |     |
a bijective function of M, maximizing EIG on z is equivalent to maximizing it on M (Bernardo, 1979).
However,whenz isnotinvertiblewithrespecttoM,directlymaximizingEIGonz ismoreefficient,avoiding
effortonirrelevantpartsofMandreducingbothcomputationalandexperimentalcosts—especiallybeneficial
| when | dealing with large | causal | graphs | or  | tight intervention | budgets. |     |     |     |     |     |
| ---- | ------------------ | ------ | ------ | --- | ------------------ | -------- | --- | --- | --- | --- | --- |
| 4.1  | Variational Lower  | Bound  |        |     |                    |          |     |     |     |     |     |
Evaluating and optimizing the EIG in equation 5 requires estimating the posterior density p(z|h ), which
T
is generally intractable for complex causal models. To address this, we adopt a variational approach that
approximates the posterior using (z|π,f (h )), where is the variational parameter and is a learned
|           |                   |     | q              | λ   | ϕ T           | λ   |             |       |           | f ϕ |     |
| --------- | ----------------- | --- | -------------- | --- | ------------- | --- | ----------- | ----- | --------- | --- | --- |
| embedding | of the historical |     | interventional |     | data:         |     |             |       |           |     |     |
|           |                   |     |                |     |               | "   |             |       | )(cid:1)# |     |     |
|           |                   |     |                |     |               |     | q (cid:0) z | |f (h |           |     |     |
|           |                   |     |                |     |               |     | λ           | ϕ T   |           |     |     |
|           |                   | I   | (π;λ,ϕ):=E     |     |               | log |             |       | ,         |     | (6) |
|           |                   |     | T;L            |     | p(M)p(hT|M,π) |     |             | p(z)  |           |     |     |
p(z|M)
| subject | to ξ =π(h | ) for | all t. |     |     |     |     |     |     |     |     |
| ------- | --------- | ----- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
|         | t t−1     |       |        |     |     |     |     |     |     |     |     |
Theorem 4.1 (Variational Lower Bound). For any policy π, variational parameter λ, and embedding param-
|     |     |     | (π)≥I | (π;λ,ϕ). |     |     |     |     | p(z|h | )=q (z|f | (h )) |
| --- | --- | --- | ----- | -------- | --- | --- | --- | --- | ----- | -------- | ----- |
eter ϕ, the EIG satisfies I T T;L The bound is tight if and only if T λ ϕ T
| for all | z and h . |     |     |     |     |     |     |     |     |     |     |
| ------- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T
A proof is provided in Appendix A.2. Since p(z) is independent of π, λ, and ϕ, it can be omitted from the
optimization statement without affecting the argmax. Thus, maximizing the EIG lower bound reduces to
| maximizing | the prior-omitted |     | EIG | bound: |     |     |     |     |     |     |     |
| ---------- | ----------------- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
(cid:26)
|     |     |     | π∗,λ∗,ϕ∗ | ∈argmax |     | (π;λ,ϕ) |     |     |     |     |     |
| --- | --- | --- | -------- | ------- | --- | ------- | --- | --- | --- | --- | --- |
R T;L
π,λ,ϕ
(cid:27)
|     |     |     | :=E |                     |     | (cid:2)logq | (z|f | (h ))(cid:3) | ,   |     | (7) |
| --- | --- | --- | --- | ------------------- | --- | ----------- | ---- | ------------ | --- | --- | --- |
|     |     |     |     | p(M)p(hT|M,π)p(z|M) |     |             | λ ϕ  | T            |     |     |     |
where (π;λ,ϕ)≤R (π):=E [logp(z|h )] is a lower bound to the prior-omitted
R
|     | T;L | T   |     | p(M)p(hT|M,π)p(z|M) |     |     | T   |     |     |     |     |
| --- | --- | --- | --- | ------------------- | --- | --- | --- | --- | --- | --- | --- |
EIG R (π). See Appendix A.3 for additional information on R (π;λ,ϕ). Because the policy and the
|     | T   |     |     |     |     |     | T;L |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
variational posterior are trained jointly, a natural concern is that the policy may favor histories that are easy
for the variational family to fit rather than histories that are genuinely informative about z. Although we
cannot rule out this possibility entirely, several observations mitigate the concern. The objective is a valid
lower bound on the true EIG (Theorem 4.1), and the bound is tight if and only if the variational posterior
matches the true posterior. Thus, the objective cannot overstate the information obtained by a given policy,
although policy-dependent variation in the tightness of the bound could still influence optimization. Second,
all baselines are evaluated under the same posterior class and protocol (Section 5.3), reducing the likelihood
that the advantage of GO-CBED-z is explained solely by differences in the estimator rather than in the
5

| Published |     | in Transactions |     | on  | Machine | Learning |     | Research | (09/2026) |     |     |
| --------- | --- | --------------- | --- | --- | ------- | -------- | --- | -------- | --------- | --- | --- |
resulting designs. Finally, Appendix D.1 shows that on a controlled instance the flow-based estimator reliably
identifies the optimal design with far fewer samples than a nested Monte Carlo estimator, whose bias grows
as its sample budget shrinks, indicating the learned bound tracks the true information landscape rather than
| a   | self-serving | surrogate. |            |     |            |         |     |     |     |     |     |
| --- | ------------ | ---------- | ---------- | --- | ---------- | ------- | --- | --- | --- | --- | --- |
| 4.2 | Variational  |            | Posteriors |     | and Policy | Network |     |     |     |     |     |
Having established the theoretical foundation of GO-CBED, we now describe its implementation. Our
approach comprises two key components: (1) variational posteriors for establishing the EIG lower bound,
| and | (2) | a policy | network | that | guides | the | intervention |     | selection | process. |     |
| --- | --- | -------- | ------- | ---- | ------ | --- | ------------ | --- | --------- | -------- | --- |
Variational Posteriors While GO-CBED supports arbitrary causal queries, we focus on two fundamental
tasks that form the basis of our experimental evaluation: causal reasoning (i.e., estimating interventional
| effects) |     | and causal | discovery |     | (i.e., learning |     | graph | structure). |     |     |     |
| -------- | --- | ---------- | --------- | --- | --------------- | --- | ----- | ----------- | --- | --- | --- |
Forcausalreasoningtasks,wherethequerytakestheformz =Xdo(Xj=ψj),theposteriordistributionp(z|h )
|     |     |     |     |     |     |     |     |     |     | i   | T   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
isoftencomplexandmultimodalduetothestructuraluncertainty—differentcausalgraphscanimplydifferent
causal effects for the same intervention. To capture this complexity, we parameterize the variational posterior
q (z|f (h )) using normalizing flows (NFs), which transform a Gaussian base distribution into a flexible
| λ   | ϕ   | T   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
target distribution via a series of invertible mappings, while enabling efficient density estimation. Specifically,
we use the Real NVP architecture (Dinh et al., 2016) and follow the implementation strategy of Dong et al.
| (2025). |     | Details | are provided |     | in Appendix |     | A.4. |     |     |     |     |
| ------- | --- | ------- | ------------ | --- | ----------- | --- | ---- | --- | --- | --- | --- |
For causal discovery tasks, where the query is the graph itself, =G, we model the posterior over graph
z
structures using an independent Bernoulli distribution for each potential edge (Lorch et al., 2022):
|     |     |     |     |     |     | (G|f | (h ))= | Y   | (G      | (h )), | (8) |
| --- | --- | --- | --- | --- | --- | ---- | ------ | --- | ------- | ------ | --- |
|     |     |     |     |     |     | q λ  | ϕ T    |     | q λ i,j | |f ϕ T |     |
i,j
where each q (G |·)∼Bernoulli(λ ). This parameterization allows efficient modeling of the posterior over
|     |     | λ   | i,j |     |     | i,j |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
DAG structures, while maintaining scalability and differentiability. Although the posterior factorizes over
edges, every edge probability is produced by a single shared network that attends over the entire history ,
h
T
so edge dependencies are captured through the shared context. Modeling the joint over edges directly (e.g.,
an autoregressive or DAG-constrained posterior) would capture them explicitly at higher cost, which we leave
| to        | future | work. |         |     |            |     |     |     |     |     |     |
| --------- | ------ | ----- | ------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
| Algorithm |        | 1 The | GO-CBED |     | algorithm. |     |     |     |     |     |     |
Input: H, p(ψ); prior p(G), p(θ|G); likelihood p(x ); number of experiments T;
| 1:  |     |     |     |     |     |     |     |     | t |G,θ,ξ | t   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- |
2: Initialize policy network parameters γ, variational parameters λ, embedding parameters ϕ;
|     | for      | l=1,...,n  |         | do  |         |        |     |      |        |     |     |
| --- | -------- | ---------- | ------- | --- | ------- | ------ | --- | ---- | ------ | --- | --- |
| 3:  |          |            | step    |     |         |        |     |      |        |     |     |
|     | Simulate |            | samples |     | of G,   | θ, and | z;  |      |        |     |     |
| 4:  |          |            | n env   |     |         | ψ      |     |      |        |     |     |
| 5:  | for      | t=0,...,T, |         | do  |         |        |     |      |        |     |     |
|     |          | Compute    | ξ =π(h  |     | ), then | sample | x   | ∼p(x | |G,θ,ξ | );  |     |
| 6:  |          |            | t       | t−1 |         |        | t   |      | t      | t   |     |
| 7:  | end      | for        |         |     |         |        |     |      |        |     |     |
Update γ, λ, and ϕ following gradient ascent, where gradients are obtained from auto-grad on R ;
| 8:  |     |     |     |     |     |     |     |     |     |     | T;L |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
9: end for
| 10: | Output: | Optimal |     | π∗ parameterized |     |     | by γ∗, | and λ∗, | and ϕ∗; |     |     |
| --- | ------- | ------- | --- | ---------------- | --- | --- | ------ | ------- | ------- | --- | --- |
Policy Network We represent the policy π using a neural network with parameters γ. The policy network
selects the next intervention by mapping the history to a design at stage t. The architecture is
|     |     |     |     |     |     |     |     |     | h t−1 | ξ t |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
designed to satisfy two symmetry properties that have been shown to improve performance (Annadani et al.,
2024): permutation invariance across history samples and permutation equivariance across variables.
ThenetworkiscomposedofLtransformerlayersthatalternatebetweenattentionovervariableandobservation
dimensions. This alternating structure enables rich and efficient information flow across the entire history of
6

| Published | in Transactions | on Machine | Learning | Research (09/2026) |
| --------- | --------------- | ---------- | -------- | ------------------ |
interventions and outcomes. The final embedding is passed through two output heads: one that produces
the intervention target I , using the Gumbel-softmax trick to enable differentiability for discrete variables,
t
and another that predicts the corresponding intervention values . The architecture is illustrated in
s It
| Appendix | C.1. |     |     |     |
| -------- | ---- | --- | --- | --- |
Training Procedure Algorithm 1 outlines our training procedure, which jointly optimizes the policy
parameters and variational parameters by maximizing the variational lower bound. In each training iteration,
we sample causal models = (G,θ) from the prior, derive the target QoIs z, simulate intervention
M
trajectories, and update all network parameters via gradient ascent. At deployment time, only forward passes
through the policy network are required, eliminating the need for online Bayesian inference. This enables
real-time decision-making with constant computational complexity, independent of experiment sequence
length. Like prior-fitted networks (Müller et al., 2021), GO-CBED is amortized: each training step samples a
fresh (G,θ,ψ,z) from the prior (Algorithm 1), so the networks learn a function of the prior rather than a
fixed training set. The synthetic test SCMs are drawn from the same prior and are held out by construction.
| Train and   | test share the | distribution, | not the | instances. |
| ----------- | -------------- | ------------- | ------- | ---------- |
| 5 Numerical | Results        |               |         |            |
Our numerical experiments demonstrate how GO-CBED advances causal experimental design through goal-
oriented optimization. We begin in Section 5.1 to recap the motivating example from Figure 1 that illustrates
the fundamental advantage of targeting specific causal queries over full model learning. We then focus on two
keycausaltasks: Section5.2examinescausalreasoning,whereweevaluateperformanceinestimatingtargeted
causal effects across both synthetic causal models and semi-synthetic gene regulatory networks derived
from the Dialogue for Reverse Engineering Assessments and Methods (DREAM) benchmarks (Greenfield
et al., 2010); Section 5.3 then turns to causal discovery, comparing GO-CBED against existing causal BOED
| baselines      | on similar synthetic | and        | semi-synthetic | settings. |
| -------------- | -------------------- | ---------- | -------------- | --------- |
| 5.1 Motivating | Example              | with Fixed | Graph          | Structure |
We first evaluate the benefits of goal-oriented policies on the motivating example with a fixed graph structure
in Figure 1. This setup assumes a linear-Gaussian relationship between variables, allowing for analytical
posterior computation and accurate EIG estimation. We compare four policies: GO-CBED-z, which is
optimized for the specific causal query; GO-CBED-θ, which targets model parameters; NMC, a baseline
that uses the nested Monte Carlo (NMC) estimator for the prior-omitted EIG on QoIs (Toth et al., 2022);
and Random, which selects both intervention targets and values uniformly at random. We evaluate their
performance on the prior-omitted EIG (or lower bound) for z. Full experiment details can be found in
| Appendix | C.3. |     |     |     |
| -------- | ---- | --- | --- | --- |
Figure 2 reveals a key insight: although GO-CBED-θ achieves higher EIG on model parameters, its
performance on the actual causal query is substantially worse than that of GO-CBED-z. This supports our
centralargument—whenthegoalistoanswerspecificcausalqueries,policiesthatdirectlytargetthosequeries
are significantly more efficient than those optimized for general model learning. Moreover, GO-CBED’s
variational formulation consistently outperforms the sampling-based NMC. This advantage is especially
pronounced when the inner-loop sample size in NMC is small, where the estimator suffers from high bias (see
| Appendix   | D.1).     |       |     |     |
| ---------- | --------- | ----- | --- | --- |
| 5.2 Causal | Reasoning | Tasks |     |     |
We evaluate GO-CBED’s ability to design interventions that maximize EIG with respect to specific causal
queries, now no longer fixing the graph structure. We compare three policies: GO-CBED-z optimized
directly for causal queries, GO-CBED-G trained for causal discovery, and Random selection. Additional
| experiment | details are | provided in | Appendix | C.4. |
| ---------- | ----------- | ----------- | -------- | ---- |
7

Published in Transactions on Machine Learning Research (09/2026)
R T (π z )( ↑ ) 25 R T (π θ )( ↑ )
1
−
2 20
−
3 15
−
4
− 10
5
−
5
2 4 6 8 10 2 4 6 8 10
Number of Stages Number of Stages
GO-CBED-z GO-CBED-θ NMC Random
Figure 2: Performance comparison of policies trained for T =10, evaluated across different stage lengths.
Left: Performance on causal query z ={X ,X |do(X =10)}. Right: Performance on model parameters
5 6 3
z = {θ\θ }. While GO-CBED-θ achieves higher EIG on the task centered on parameters (right), it
pa(3)
performs significantly worse than GO-CBED-z on the causal reasoning task (left). Shaded regions represent
±1 standard error across 4 random seeds.
3.5
−
4.5 −
5.5 −
6.5 −
7.5
− 2 4 6 8 10
NumberofStages
) ↑
()zπ(L;TR
ER-Nonlinear
5
−
6 −
7 −
8 −
9
− 2 4 6 8 10
NumberofStages
) ↑
()zπ(L;TR
SF-Nonlinear
6.0
4.5
3.0
1.5
0.0
2 4 6 8 10
NumberofStages
) (DW ↓
ER-Nonlinear
9
8
7
6
5
4
3
2
2 4 6 8 10
NumberofStages
) (DW ↓
SF-Nonlinear
GO-CBED-z GO-CBED-G Random
Figure 3: Causal reasoning on synthetic SCMs. Performance comparison of policies trained for T =10
on causal queries, using ER and SF graph priors with nonlinear mechanisms (3 interventions per stage,
d=10). While GO-CBED-G—which targets structure learning—is a natural baseline, it underperforms on
causal queries, particularly in nonlinear settings. In contrast, GO-CBED-z, which directly targets causal QoI,
consistently achieves better performance. Shaded regions represent ±1 standard error over 4 random seeds.
8

| Published |     | in Transactions |     | on Machine | Learning | Research | (09/2026) |     |     |     |     |
| --------- | --- | --------------- | --- | ---------- | -------- | -------- | --------- | --- | --- | --- | --- |
We evaluate each method on both the prior-omitted EIG lower bound and the downstream
| Metrics |     |     |     |     |     |     |     |     |     | R   |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T;L
performance, measured by the Wasserstein Distance (WD) between the ground-truth predictive distribu-
tion p(z |G∗,θ∗) and the policy-specific learned posterior (z (·)), obtained with a trajectory simulated
|      |      |         |     |     |     |     | q λ |f ϕ |     |     |     |     |
| ---- | ---- | ------- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
| from | each | policy. |     |     |     |     |          |     |     |     |     |
Figure 3 compares performance using Erdös–Rényi (ER) and Scale-free (SF) graph
| Synthetic |     | SCMs |     |     |     |     |     |     |     |     |     |
| --------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
priors with nonlinear mechanisms and d = 10, detailed in Appendix C.4. Across all cases, GO-CBED-z
outperforms the other methods significantly on both policy quality and downstream prediction. Despite the
strong performance of GO-CBED-G on causal discovery tasks (see Appendix C.4), these results highlight a
key insight: for complex causal mechanisms, directly targeting causal queries is particularly advantageous
compared to targeting the full causal graph. Moreover, for nonlinear mechanisms parameterized by neural
networks, the dimensionality of the weights θ is large and graph-dependent, which makes it difficult to
generate sufficient samples to effectively tighten the EIG lower bound over full graphs and parameters. These
challenges underscore the advantages that goal-oriented design is intended to provide.
|     |     |     |     | (π ) ( | )   |     |     |     | WD  | ( ) |     |
| --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
T;L z
|     |     |     | R   | ↑   |     |     |     |     |     | ↓   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
− 4.0
4.5
−
2.0
5.0
−
5.5
| −   |     |     |     |     |     |     | 1.5 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
6.0
−
|     | 6.5 |     |     |     |     |     | 1.0 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−
− 7.0
0.5
− 7.5
|     | 2   |     | 4      | 6         | 8   | 10        | 2   | 4      |        | 6         | 8 10 |
| --- | --- | --- | ------ | --------- | --- | --------- | --- | ------ | ------ | --------- | ---- |
|     |     |     | Number | of Stages |     |           |     | Number |        | of Stages |      |
|     |     |     |        | GO-CBED-z |     | GO-CBED-G |     |        | Random |           |      |
Figure 4: Causal reasoning on semi-synthetic GRNs. Performance comparison of policies trained
for T =10 on E. coli gene regulatory networks with nonlinear causal mechanisms (d=10). GO-CBED-z
performs comparably to baselines in early stages but exhibits rapid improvement after stage 3, ultimately
achievingsubstantiallyhigherprior-omittedEIGlowerboundthanbaselines. Theseresultshighlightthevalue
of goal-oriented experimental design in realistic biological settings with complex nonlinear causal mechanisms.
| Shaded | regions | represent |     | ±1 standard | error across | 4 random | seeds. |     |     |     |     |
| ------ | ------- | --------- | --- | ----------- | ------------ | -------- | ------ | --- | --- | --- | --- |
Semi-Synthetic Gene Regulatory Networks To assess real-world applicability, we evaluate GO-CBED
on semi-synthetic gene regulatory networks derived from the DREAM (Greenfield et al., 2010) benchmarks,
detailed in Appendix C.4. Figure 4 presents results on E. coli networks with nonlinear causal mechanisms
(d = 10, = 10). GO-CBED-z, which directly targets causal query, significantly outperforms both GO-
T
CBED-G and Random baselines, especially after the initial stages of intervention. This performance gap on
biologically-inspired networks has important practical implications. In real biological research, experimental
resources are often limited, and researchers typically seek to answer specific causal questions rather than
infer the entire network structure. GO-CBED’s ability to efficiently target such queries highlights its
promise for applications such as gene regulatory network analysis and drug target identification, where
maximizing information about specific causal effects is critical. We further validate GO-CBED’s effectiveness
through additional experiments on Yeast networks and with diverse goal specifications in Appendix D.2.
9

| Published | in Transactions |     | on Machine |     | Learning | Research | (09/2026) |          |     |      |        |     |
| --------- | --------------- | --- | ---------- | --- | -------- | -------- | --------- | -------- | --- | ---- | ------ | --- |
|           | RT;L(πz)(       | )   |            |     | E-SHD( ) |          |           | F1Score( | )   |      | AUPRC( | )   |
|           |                 | ↑   | 130        |     | ↓        |          |           |          | ↑   | 0.70 |        | ↑   |
−0.16
0.6
| −0.18 |     |     |     |     |     |     |     |     |     | 0.65 |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
120
| raeniL-RE −0.20 |     |     |     |     |     |     | 0.5 |     |     |     |     |     |
| --------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.60
| −0.22 |     |     | 110 |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.55
0.4
−0.24
|     |     |     | 100 |     |     |     |     |     |     | 0.50 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
−0.26
0.3
|     |     |     | 90  |     |     |     |     |     |     | 0.45 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
−0.28
| −0.30 |     |     |     |     |     |     | 0.2 |     |     | 0.40 |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
80
0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415
|     | Numberofstages |     |     | Numberofstages |     |     |     | Numberofstages |     |     | Numberofstages |     |
| --- | -------------- | --- | --- | -------------- | --- | --- | --- | -------------- | --- | --- | -------------- | --- |
100
−0.10
0.75
0.75
| −0.12 |     |     | 90  |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0.70
raeniL-FS
| −0.14 |     |     |     |     |     |     |     |     |     | 0.70 |     |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
80
0.65
−0.16
0.65
70
| −0.18 |     |     |     |     |     |     | 0.60 |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
0.60
| −0.20 |     |     | 60  |     |     |     | 0.55 |     |     |     |     |     |
| ----- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
0.55
−0.22
0.50
0 2 4 6 8 10 12 1415 50 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415
|     | Numberofstages |         |     | Numberofstages |     |          |     | Numberofstages |     |     | Numberofstages |     |
| --- | -------------- | ------- | --- | -------------- | --- | -------- | --- | -------------- | --- | --- | -------------- | --- |
|     |                | GO-CBED |     | Random         |     | DiffCBED |     | SoftCBED       |     |     | CAASL          |     |
Figure 5: Causal discovery on synthetic SCMs. Performance comparison on synthetic SCMs, using ER
andSFgraphpriorswithlinearmechanisms(d=30,T =15). Metricsincludeprior-omittedEIGlowerbound
R , expected structural Hamming distance E-SHD, F -score, and AUPRC. GO-CBED performs better in
| T;L |     |     |     |     |     |     | 1   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
terms of uncertainty reduction (R ), structural recovery (E-SHD), and structural accuracy (F -score and
|     |     |     |     | T;L |     |     |     |     |     |     |     | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
AUPRC) compared to all baselines. Shaded regions indicate ±1 standard error across 10 random seeds.
Additional evaluations of GO-CBED’s robustness to distributional shifts in observation noise are presented in
| Appendix   | D.5.      |       |     |     |     |     |     |     |     |     |     |     |
| ---------- | --------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5.3 Causal | Discovery | Tasks |     |     |     |     |     |     |     |     |     |     |
While GO-CBED is primarily designed for general goal-oriented experimental design, we also apply it to
specific causal discovery tasks, where the target QoI is the causal graph =G. This enables comparison with
z
existing causal BOED methods specifically designed for structure learning. We consider synthetic settings
using ER and SF graph priors, and semi-synthetic settings based on real gene regulatory networks from
DREAM (Greenfield et al., 2010). In all cases, we simulate linear and nonlinear causal mechanisms with
| additive | noise. See | Appendix | C.4 | for more | details. |     |     |     |     |     |     |     |
| -------- | ---------- | -------- | --- | -------- | -------- | --- | --- | --- | --- | --- | --- | --- |
WebenchmarkGO-CBEDagainstfourmethods: CAASL(Annadanietal.,2024),whichusesan
Baselines
offlineRLmethodwithafixedpre-trainedposteriornetwork; Random, whichuniformlyselectsinterventions
at random; (Tigas et al., 2022), which employs Bayesian optimization for single-step EIG; and
Soft-CBED
DiffCBED (Tigas et al., 2023), which learns a non-adaptive policy through gradient-based optimization.
We evaluate using four metrics: prior-omitted EIG lower bound ; expected structural
| Metrics |     |     |     |     |     |     |     |     |     | R T;L |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
Hamming distance E-SHD (de Jongh & Druzdzel, 2009) between posterior graph samples and the ground
truth; and, for edge prediction, F -score and area under the precision–recall curve (AUPRC).
1
10

| Published | in  | Transactions | on Machine | Learning |     | Research (09/2026) |     |     |     |     |     |
| --------- | --- | ------------ | ---------- | -------- | --- | ------------------ | --- | --- | --- | --- | --- |
E.coli-Linear
|      |      | (π ) ( ) |     |       |     |      |           |     |      |       |     |
| ---- | ---- | -------- | --- | ----- | --- | ---- | --------- | --- | ---- | ----- | --- |
|      | RT;L | z        |     | E-SHD | ( ) |      | F 1 Score | ( ) |      | AUPRC | ( ) |
|      |      | ↑        |     |       | ↓   |      |           | ↑   |      |       | ↑   |
| 0.01 |      |          | 5.5 |       |     |      |           |     |      |       |     |
| −    |      |          |     |       |     | 0.98 |           |     | 0.98 |       |     |
5.0
0.02
−
|     |     |     | 4.5 |     |     | 0.96 |     |     | 0.96 |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
− 0.03
4.0
| − 0.04 |     |     |     |     |     | 0.94 |     |     | 0.94 |     |     |
| ------ | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
3.5
0.05
| −   |     |     | 3.0 |     |     |      |     |     |      |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
|     |     |     |     |     |     | 0.92 |     |     | 0.92 |     |     |
0.06
| −    |     |     | 2.5    |     |     |        |     |       |      |     |          |
| ---- | --- | --- | ------ | --- | --- | ------ | --- | ----- | ---- | --- | -------- |
| 0.07 |     |     |        |     |     | 0.90   |     |       | 0.90 |     |          |
| −    |     |     | 2.0    |     |     |        |     |       |      |     |          |
| 0    | 2   | 4 6 | 8 10 0 | 2   | 4 6 | 8 10 0 | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 10 |
Number of stages Number of stages Number of stages Number of stages
|     |     |     | GO-CBED |     | Random | DiffCBED |     | SoftCBED | CAASL |     |     |
| --- | --- | --- | ------- | --- | ------ | -------- | --- | -------- | ----- | --- | --- |
Figure 6: Causal discovery on semi-synthetic GRNs. GO-CBED outperforms all baselines on semi-
synthetic gene regulatory networks (d=20, =10) with linear mechanisms. Our method achieves
|     | E. coli |     |     |     |     | T   |     |     |     |     |     |
| --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
near-zero R (π ;λ,ϕ), significantly lower E-SHD, superior F score and AUPRC for edge prediction. This
|     | T;L | z   |     |     |     |     | 1   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
demonstrates GO-CBED’s ability to efficiently identify the true causal structure in biologically-inspired
networks, with the variational posterior tightly concentrated around the ground truth after 10 stages.
Toensureafaircomparisonacrosspolicies,wetrainadedicatedposteriornetworkforeachpolicy. Thisisolates
the contribution of the policy itself and avoids confounding effects from differing posterior approximation
methods. For example, while CAASL relies on a fixed pre-trained posterior network from (Lorch et al., 2022),
other baselines use DAG-bootstrap (Friedman et al., 2013; Hauser & Bühlmann, 2012) for linear SCMs and
DiBS (Lorch et al., 2021) for nonlinear SCMs. In our evaluation, we adopt posterior networks for inference
across all baselines, as they produce higher-quality posteriors than those used in the original works. For
completeness, results using each method’s original inference setup are included in Appendix D.4. All methods
are evaluated under identical conditions: the same prior, the same initial observational data, and the same
inference procedure. This ensures that performance differences are attributable to the design policy. The
prior-omitted EIG lower bound R is by definition policy-specific, and methods are therefore not expected
T;L
to share identical values at any stage, including t=0. All results are averaged over 10 random seeds.
Figure 5 presents GO-CBED’s performance using ER and SF graph priors with linear
| Synthetic | SCMs |     |     |     |     |     |     |     |     |     |     |
| --------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
mechanisms (d = 30, T = 15). Across all metrics and graph types, GO-CBED consistently outperforms
baselinemethods, withthegapwideningasthenumberofstagesincreases. OnSFgraphs,GO-CBEDreaches
≈0.75 and attains the highest AUPRC, indicating a stronger precision-recall trade-off in sparse settings.
F 1
Although GO-CBED initially performs comparably to some baselines, it steadily surpasses them as more
interventions are collected. This highlights its strength in optimizing long-term information gain rather than
short-termorgreedyimprovements. Whiletheadvantageismostprominentinlinearsettings,GO-CBEDstill
achieves strong performance in the more challenging nonlinear cases, with results provided in Appendix D.3.
Semi-Synthetic Gene Regulatory Networks Figure6evaluatesGO-CBEDon20-nodenetworksderived
from the DREAM gene regulatory benchmark with linear mechanisms. Our method consistently
|     |     | E.  | coli |     |     |     |     |     |     |     |     |
| --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
outperforms all baselines across all evaluation metrics. By the final intervention stage, GO-CBED achieves
high R values, low E-SHD scores, high F -scores and AUPRC, indicating accurate recovery of the true
|     | T;L |     |     |     | 1   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
causal structure with minimal posterior uncertainty. This strong performance on semi-synthetic networks
with realistic biological topologies demonstrates GO-CBED’s ability to handle the complex dependencies and
noise typically encountered in gene regulatory systems. Additional experiments on Yeast networks and with
nonlinear mechanisms presented in Appendix D.3 further support GO-CBED’s effectiveness in biologically
relevant settings.
11

Published in Transactions on Machine Learning Research (09/2026)
6 Discussion
We presented GO-CBED, a goal-oriented Bayesian framework for sequential causal experimental design.
Unlike conventional approaches that aim to learn the full causal model, GO-CBED directly maximizes the
EIG on specific causal QoIs, enabling more targeted and efficient experimentation. The framework is both
non-myopic, optimizing over entire sequences of interventions, and goal-oriented, focusing on model aspects
relevant to the causal query. To overcome the intractability of exact EIG computation, we introduced a
variational lower bound, optimized jointly over policy and variational parameters. Our implementation
leveraged NFs for flexible posterior approximations and a transformer-based policy network that captures
symmetry and structure in the intervention history. Numerical experiments demonstrated that GO-CBED
outperforms baseline methods in multiple causal tasks, with gains increasing as causal mechanisms become
morecomplex. Crucially,thejointtrainingofinterventionpoliciesandvariationalposteriorsenabledadaptive,
goal-oriented exploration of the causal model.
Limitations and Future Work While GO-CBED demonstrates strong empirical performance, several
limitations remain. Its scalability is constrained by the complexity of both the underlying causal models
and the neural network architectures. Because GO-CBED is amortized, both the policy and the variational
posterior are trained against a prior over graphs and mechanisms, so deployment assumes the true system
is plausible under that prior; Appendices D.5 and D.6 show graceful degradation under noise shift and
prior misspecification, but a large mismatch remains a limitation. Our evaluation also uses synthetic and
semi-synthetic SCMs, and extending it to real interventional data (e.g., large-scale perturbation screens) is
an important next step. Future work includes incorporating biological foundation models as high-fidelity
world simulators for offline policy training (Theodoris et al., 2023; Cui et al., 2024; Adduri et al., 2025;
Gandhi et al., 2025; Dong et al., 2026), supporting multi-target and non-differentiable interventions, relaxing
causal sufficiency toward latent-variable SCMs (ADMGs) and settings beyond acyclic graphs, incorporating
background knowledge such as a known partial order or required and forbidden edges, and improving
robustness to changing experimental horizons and dynamic model updates.
12

| Published | in Transactions |     | on Machine |     | Learning Research |     | (09/2026) |     |     |     |     |
| --------- | --------------- | --- | ---------- | --- | ----------------- | --- | --------- | --- | --- | --- | --- |
Acknowledgments
Zheyu Zhang and Jie Liu acknowledge support from NIH awards U24DK138515 and OT2OD038003. Jiayuan
Dong and Xun Huan acknowledge partial support from the U.S. Department of Energy under Award
No. CX-030333 / DE-EE0011033 and from the Department of the Navy under awards N00014-23-1-2735
and N000142512411 issued by the Office of Naval Research. This research was also supported in part
by computational resources and services provided by Advanced Research Computing at the University of
| Michigan, | Ann Arbor. |     |     |     |     |     |     |     |     |     |     |
| --------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
References
Abhinav K Adduri, Dhruv Gautam, Beatrice Bevilacqua, Alishba Imran, Rohan Shah, Mohsen Naghipourfar,
Noam Teyssier, Rajesh Ilango, Sanjay Nagaraj, Mingze Dong, et al. Predicting cellular responses to
| perturbation | across | diverse |     | contexts | with state. | BioRxiv, | pp. 2025–06, |     | 2025. |     |     |
| ------------ | ------ | ------- | --- | -------- | ----------- | -------- | ------------ | --- | ----- | --- | --- |
Raj Agrawal, Chandler Squires, Karren Yang, Karthikeyan Shanmugam, and Caroline Uhler. Abcd-strategy:
Budgetedexperimentaldesignfortargetedcausalstructurediscovery. InThe 22nd International Conference
|               |              |     |     | Statistics, | pp. 3400–3409. | PMLR, |     | 2019. |     |     |     |
| ------------- | ------------ | --- | --- | ----------- | -------------- | ----- | --- | ----- | --- | --- | --- |
| on Artificial | Intelligence |     | and |             |                |       |     |       |     |     |     |
Yashas Annadani, Jonas Rothfuss, Alexandre Lacoste, Nino Scherrer, Anirudh Goyal, Yoshua Bengio, and
Stefan Bauer. Variational causal networks: Approximate bayesian inference over causal structures. arXiv
| preprint | arXiv:2106.07635, |     | 2021. |     |     |     |     |     |     |     |     |
| -------- | ----------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
Yashas Annadani, Panagiotis Tigas, Stefan Bauer, and Adam Foster. Amortized active causal induction with
| deep reinforcement |     | learning. |     |       | arXiv:2405.16718, |     |     | 2024. |     |     |     |
| ------------------ | --- | --------- | --- | ----- | ----------------- | --- | --- | ----- | --- | --- | --- |
|                    |     |           |     | arXiv | preprint          |     |     |       |     |     |     |
Anthony C. Atkinson, Alexander N. Donev, and R. D. Tobias. SAS.
|        |            |        |       |     |     |     | Optimum |     | Experimental | Designs, | With |
| ------ | ---------- | ------ | ----- | --- | --- | --- | ------- | --- | ------------ | -------- | ---- |
| Oxford | University | Press, | 2007. |     |     |     |         |     |              |          |      |
Ahmed Attia, Alen Alexanderian, and Arvind K Saibaba. Goal-oriented optimal design of experiments for
large-scaleBayesianlinearinverseproblems. Problems,34(9):095009,2018. doi: 10.1088/1361-6420/
Inverse
aad210.
Albert-László Barabási and Réka Albert. Emergence of scaling in random networks. Science, 286(5439):
| 509–512, | 1999. |     |     |     |     |     |     |     |     |     |     |
| -------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
David Barber and Felix Agakov. The IM algorithm: a variational approach to information maximization.
|          |           |             |     |            | Systems, | 16(320):201, |     | 2004. |     |     |     |
| -------- | --------- | ----------- | --- | ---------- | -------- | ------------ | --- | ----- | --- | --- | --- |
| Advances | in Neural | Information |     | Processing |          |              |     |       |     |     |     |
Jose M. Bernardo. Expected Information as Expected Utility. Statistics, 7(3):686–690, 1979.
|     |     |     |     |     |     |     | The | Annals | of  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
Eli Bingham, Jonathan P Chen, Martin Jankowiak, Fritz Obermeyer, Neeraj Pradhan, Theofanis Karaletsos,
Rohit Singh, Paul Szerlip, Paul Horsfall, and Noah D Goodman. Pyro: Deep universal probabilistic
| programming. |         |     |            |     | Research, | 20(28):1–6, |     | 2019. |     |     |     |
| ------------ | ------- | --- | ---------- | --- | --------- | ----------- | --- | ----- | --- | --- | --- |
|              | Journal |     | of Machine |     | Learning  |             |     |       |     |     |     |
Tom Blau, Edwin V Bonilla, Iadine Chades, and Amir Dezfouli. Optimizing sequential experimental design
withdeepreinforcementlearning. InInternational Conference on Machine Learning,pp.2107–2128.PMLR,
2022.
TomBlau,IadineChades,AmirDezfouli,DanielMSteinberg,andEdwinVBonilla. Cross-entropyestimators
| for sequential | experiment |     | design     | with     | reinforcement | learning.   |       | In      |      |          |             |
| -------------- | ---------- | --- | ---------- | -------- | ------------- | ----------- | ----- | ------- | ---- | -------- | ----------- |
|                |            |     |            |          |               |             |       | NeurIPS | 2023 | Workshop | on Adaptive |
| Experimental   | Design     |     | and Active | Learning | in the        | Real World, | 2023. |         |      |          |             |
Philippe Brouillard, Sébastien Lachapelle, Alexandre Lacoste, Simon Lacoste-Julien, and Alexandre Drouin.
| Differentiable | causal          |     | discovery | from | interventional | data. |          |     |           |             |            |
| -------------- | --------------- | --- | --------- | ---- | -------------- | ----- | -------- | --- | --------- | ----------- | ---------- |
|                |                 |     |           |      |                |       | Advances |     | in Neural | Information | Processing |
| Systems,       | 33:21865–21877, |     | 2020.     |      |                |       |          |     |           |             |            |
AtlantaChakraborty,XunHuan,andTommieCatanach. Alikelihood-freeapproachtogoal-orientedBayesian
| optimal | experimental |     | design. | arXiv | preprint arXiv:2408.09582, |     |     | 2024. |     |     |     |
| ------- | ------------ | --- | ------- | ----- | -------------------------- | --- | --- | ----- | --- | --- | --- |
13

| Published | in Transactions |     | on  | Machine | Learning Research | (09/2026) |     |
| --------- | --------------- | --- | --- | ------- | ----------------- | --------- | --- |
Kathryn Chaloner and Isabella Verdinelli. Bayesian Experimental Design: A Review. Science, 10
Statistical
| (3):273 | – 304, | 1995. |     |     |     |     |     |
| ------- | ------ | ----- | --- | --- | --- | --- | --- |
Hyunghoon Cho, Bonnie Berger, and Jian Peng. Reconstructing causal biological networks through active
| learning. | PloS | One, | 11(3):e0150611, |     | 2016. |     |     |
| --------- | ---- | ---- | --------------- | --- | ----- | --- | --- |
Haotian Cui, Chloe Wang, Hassaan Maan, Kuan Pang, Fengning Luo, Nan Duan, and Bo Wang. scGPT:
toward building a foundation model for single-cell multi-omics using generative AI. Methods, pp.
Nature
1–11, 2024.
Chris Cundy, Aditya Grover, and Stefano Ermon. Bcd nets: Scalable variational approaches for bayesian
causal discovery. Advances in Neural Information Processing Systems, 34:7095–7110, 2021.
Martijn de Jongh and Marek J Druzdzel. A comparison of structural distance measures for causal Bayesian
| network | models. |     |     |     |     |     |     |
| ------- | ------- | --- | --- | --- | --- | --- | --- |
Recent Advances in Intelligent Information Systems, Challenging Problems of Science,
| Computer | Science | Series, | pp. | 443–456, | 2009. |     |     |
| -------- | ------- | ------- | --- | -------- | ----- | --- | --- |
Payam Dibaeinia and Saurabh Sinha. Sergio: a single-cell expression simulator guided by gene regulatory
| networks. | Cell | systems, | 11(3):252–271, |     | 2020. |     |     |
| --------- | ---- | -------- | -------------- | --- | ----- | --- | --- |
Laurent Dinh, Jascha Sohl-Dickstein, and Samy Bengio. Density estimation using real nvp. arXiv preprint
| arXiv:1605.08803, |     | 2016. |     |     |     |     |     |
| ----------------- | --- | ----- | --- | --- | --- | --- | --- |
Jiayuan Dong, Christian Jacobsen, Mehdi Khalloufi, Maryam Akram, Wanjiao Liu, Karthik Duraisamy, and
Xun Huan. Variational Bayesian optimal experimental design with normalizing flows.
Computer Methods
| in Applied | Mechanics |     | and Engineering, |     | 433, 2025. |     |     |
| ---------- | --------- | --- | ---------------- | --- | ---------- | --- | --- |
Mingze Dong, Abhinav Adduri, Dhruv Gautam, Christopher Carpenter, Rohan Shah, Chiara Ricci-Tam,
Yuval Kluger, Dave P Burke, and Yusuf Husein Roohani. Stack: In-context learning of single-cell biology.
| bioRxiv, | pp. | 2026–01, | 2026. |     |     |     |     |
| -------- | --- | -------- | ----- | --- | --- | --- | --- |
Louis Filstroff, Iiris Sundin, Petrus Mikkola, Aleksei Tiulpin, Juuso Kylmäoja, and Samuel Kaski. Targeted
active learning for Bayesian decision-making. arXiv:2106.04193, 2021.
|     |     |     |     |     | arXiv | preprint |     |
| --- | --- | --- | --- | --- | ----- | -------- | --- |
Adam Foster, Desi R Ivanova, Ilyas Malik, and Tom Rainforth. Deep adaptive design: Amortizing sequential
Bayesian experimental design. In International Conference on Machine Learning, pp. 3384–3395. PMLR,
2021.
NirFriedmanandDaphneKoller. BeingBayesianaboutnetworkstructure: ABayesianapproachtostructure
| discovery | in  | Bayesian | networks. |     | Learning, | 50:95–125, | 2003. |
| --------- | --- | -------- | --------- | --- | --------- | ---------- | ----- |
Machine
Nir Friedman, Moises Goldszmidt, and Abraham Wyner. Data analysis with Bayesian networks: A bootstrap
| approach. | arXiv | preprint | arXiv:1301.6695, |     | 2013. |     |     |
| --------- | ----- | -------- | ---------------- | --- | ----- | --- | --- |
JuanLGamellaandChristinaHeinze-Deml. Activeinvariantcausalprediction: Experimentselectionthrough
stability. Advances in Neural Information Processing Systems, 33:15464–15475, 2020.
Shreshth Gandhi, Farnoosh Javadi, Valentine Svensson, Umair Khan, Matthew G Jones, John Yu, Daniele
Merico, Hani Goodarzi, and Nima Alidoust. Tahoe-x1: Scaling perturbation-trained single-cell foundation
| models | to 3 billion | parameters. |     | bioRxiv, | pp. 2025–10, | 2025. |     |
| ------ | ------------ | ----------- | --- | -------- | ------------ | ----- | --- |
Erdun Gao, Jake Fawkes, and Dino Sejdinovic. Causal-epig: A prediction-oriented active learning framework
| for cate | estimation. |     | arXiv preprint |     | arXiv:2509.21866, | 2025. |     |
| -------- | ----------- | --- | -------------- | --- | ----------------- | ----- | --- |
Heyang Gao, Zexu Sun, Hao Yang, and Xu Chen. Policy-based bayesian active causal discovery with deep
reinforcement learning. In Proceedings of the 30th ACM SIGKDD Conference on Knowledge Discovery and
| Mining, |     | pp. 839–850, | 2024. |     |     |     |     |
| ------- | --- | ------------ | ----- | --- | --- | --- | --- |
Data
AmirEmad Ghassami, Saber Salehkaleybar, Negar Kiyavash, and Elias Bareinboim. Budgeted experiment
design for causal structure learning. In International Conference on Machine Learning, pp. 1724–1733.
| PMLR, | 2018. |     |     |     |     |     |     |
| ----- | ----- | --- | --- | --- | --- | --- | --- |
14

| Published | in Transactions |     | on  | Machine | Learning | Research |     | (09/2026) |     |     |     |
| --------- | --------------- | --- | --- | ------- | -------- | -------- | --- | --------- | --- | --- | --- |
Clark Glymour, Kun Zhang, and Peter Spirtes. Review of causal discovery methods based on graphical
| models. | Frontiers |     | in Genetics, | 10:524, |     | 2019. |     |     |     |     |     |
| ------- | --------- | --- | ------------ | ------- | --- | ----- | --- | --- | --- | --- | --- |
Alex Greenfield, Aviv Madar, Harry Ostrer, and Richard Bonneau. DREAM4: Combining genetic and
dynamic information to identify biological networks and dynamical models. one, 5(10):e13397, 2010.
PloS
AlainHauserandPeterBühlmann. CharacterizationandgreedylearningofinterventionalMarkovequivalence
classes of directed acyclic graphs. The Journal of Machine Learning Research, 13(1):2409–2464, 2012.
David Heckerman, Christopher Meek, and Gregory Cooper. A Bayesian approach to causal discovery.
|             |     |            |           |     |        | Applications, |     | pp. 1–28, | 2006. |     |     |
| ----------- | --- | ---------- | --------- | --- | ------ | ------------- | --- | --------- | ----- | --- | --- |
| Innovations |     | in Machine | Learning: |     | Theory | and           |     |           |       |     |     |
Christina Heinze-Deml, Marloes H Maathuis, and Nicolai Meinshausen. Causal structure learning.
Annual
| Review | of Statistics |     | and Its | Application, |     | 5:371–391, | 2018. |     |     |     |     |
| ------ | ------------- | --- | ------- | ------------ | --- | ---------- | ----- | --- | --- | --- | --- |
Xun Huan, Jayanth Jagalur, and Youssef Marzouk. Optimal experimental design: Formulations and
| computations. |     | Acta | Numerica, | 33:715–840, |     | 2024. |     |     |     |     |     |
| ------------- | --- | ---- | --------- | ----------- | --- | ----- | --- | --- | --- | --- | --- |
Daolang Huang, Yujia Guo, Luigi Acerbi, and Samuel Kaski. Amortized Bayesian experimental design for
decision-making. Advances in Neural Information Processing Systems, 37:109460–109486, 2024.
Guido W Imbens. Causal inference in the social sciences. Annual Review of Statistics and Its Application, 11,
2024.
DesiRIvanova, AdamFoster, StevenKleinegesse, MichaelUGutmann, andThomasRainforth. Implicitdeep
| adaptive   | design:  | policy-based |                 | experimental |       | design | without | likelihoods. |          |     |                       |
| ---------- | -------- | ------------ | --------------- | ------------ | ----- | ------ | ------- | ------------ | -------- | --- | --------------------- |
|            |          |              |                 |              |       |        |         |              | Advances |     | in Neural Information |
| Processing | Systems, |              | 34:25785–25798, |              | 2021. |        |         |              |          |     |                       |
Jang-Hyun Kim, Claudia Skok Gibbs, Sangdoo Yun, Hyun Oh Song, and Kyunghyun Cho. Large-scale
targeted cause discovery with data-driven learning. arXiv:2408.16218, 2024.
arXiv preprint
Murat Kocaoglu, Alex Dimakis, and Sriram Vishwanath. Cost-optimal learning of causal graphs. In
International Conference on Machine Learning, pp. 1875–1884. PMLR, 2017a.
Murat Kocaoglu, Karthikeyan Shanmugam, and Elias Bareinboim. Experimental design for learning causal
| graphs | with | latent | variables. |          |     |           |             |            | Systems, |     | 30, 2017b. |
| ------ | ---- | ------ | ---------- | -------- | --- | --------- | ----------- | ---------- | -------- | --- | ---------- |
|        |      |        |            | Advances |     | in Neural | Information | Processing |          |     |            |
Dennis V Lindley. On a measure of the information provided by an experiment.
|             |                 |     |     |       |     |     |     |     |     | The Annals | of Mathematical |
| ----------- | --------------- | --- | --- | ----- | --- | --- | --- | --- | --- | ---------- | --------------- |
| Statistics, | 27(4):986–1005, |     |     | 1956. |     |     |     |     |     |            |                 |
Phillip Lippe, Taco Cohen, and Efstratios Gavves. Efficient neural causal discovery without acyclicity
| constraints. |     |       |          | arXiv:2107.10483, |     | 2021. |     |     |     |     |     |
| ------------ | --- | ----- | -------- | ----------------- | --- | ----- | --- | --- | --- | --- | --- |
|              |     | arXiv | preprint |                   |     |       |     |     |     |     |     |
QiangLiuandDilinWang. Steinvariationalgradientdescent: AgeneralpurposeBayesianinferencealgorithm.
| Advances | in  | Neural | Information |     | Processing | Systems, | 29, | 2016. |     |     |     |
| -------- | --- | ------ | ----------- | --- | ---------- | -------- | --- | ----- | --- | --- | --- |
LarsLorch,JonasRothfuss,BernhardSchölkopf,andAndreasKrause. Dibs: Differentiablebayesianstructure
| learning. |          |     |           |             |     |            | Systems, | 34:24111–24123, |     | 2021. |     |
| --------- | -------- | --- | --------- | ----------- | --- | ---------- | -------- | --------------- | --- | ----- | --- |
|           | Advances |     | in Neural | Information |     | Processing |          |                 |     |       |     |
Lars Lorch, Scott Sussex, Jonas Rothfuss, Andreas Krause, and Bernhard Schölkopf. Amortized inference for
causal structure learning. Advances in Neural Information Processing Systems, 35:13104–13118, 2022.
Ehsan Mokhtarian, Saber Salehkaleybar, AmirEmad Ghassami, and Negar Kiyavash. A unified experiment
design approach for cyclic and acyclic causal models. arXiv preprint arXiv:2205.10083, 2022.
Samuel Müller, Noah Hollmann, Sebastian Pineda Arango, Josif Grabocka, and Frank Hutter. Transformers
| can do | bayesian | inference. |     | arXiv | preprint | arXiv:2112.10510, |     | 2021. |     |     |     |
| ------ | -------- | ---------- | --- | ----- | -------- | ----------------- | --- | ----- | --- | --- | --- |
Kevin P Murphy. Active learning of causal bayes net structure. Technical report, technical report, UC
| Berkeley, | 2001. |     |     |     |     |     |     |     |     |     |     |
| --------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
15

| Published | in Transactions |     | on  | Machine | Learning |     | Research | (09/2026) |     |     |     |     |     |
| --------- | --------------- | --- | --- | ------- | -------- | --- | -------- | --------- | --- | --- | --- | --- | --- |
Willie Neiswanger, Ke Alexander Wang, and Stefano Ermon. Bayesian algorithm execution: Estimating
computable properties of black-box functions using mutual information. In International Conference on
|     | Learning, |     | pp. 8005–8015. |     | PMLR, | 2021. |     |     |     |     |     |     |     |
| --- | --------- | --- | -------------- | --- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
Machine
Robert O Ness, Karen Sachs, Parag Mallick, and Olga Vitek. A Bayesian active learning experimental design
for inferring signaling networks. Biology, 25(7):709–725, 2018.
|     |     |     |     |     | Journal | of Computational |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------- | ---------------- | --- | --- | --- | --- | --- | --- | --- |
Mateusz Olko, Michał Zając, Aleksandra Nowak, Nino Scherrer, Yashas Annadani, Stefan Bauer, Łukasz
Kuciński, and Piotr Miłoś. Trust your \∇: Gradient-based intervention targeting for causal discovery.
| Advances | in                | Neural | Information |     | Processing | Systems, |     | 36, 2024. |     |     |     |     |     |
| -------- | ----------------- | ------ | ----------- | --- | ---------- | -------- | --- | --------- | --- | --- | --- | --- | --- |
| Judea    | Pearl. Causality. |        | Cambridge   |     | University | Press,   |     | 2009.     |     |     |     |     |     |
Ronan Perry, Julius Von Kügelgen, and Bernhard Schölkopf. Causal discovery in heterogeneous environments
| under        | the sparse | mechanism |     | shift | hypothesis. |     |          |     |        |             |            |     | Systems, 35: |
| ------------ | ---------- | --------- | --- | ----- | ----------- | --- | -------- | --- | ------ | ----------- | ---------- | --- | ------------ |
|              |            |           |     |       |             |     | Advances | in  | Neural | Information | Processing |     |              |
| 10904–10917, |            | 2022.     |     |       |             |     |          |     |        |             |            |     |              |
Jonas Peters, Peter Bühlmann, and Nicolai Meinshausen. Causal inference by using invariant prediction:
identification and confidence intervals. Journal of the Royal Statistical Society Series B: Statistical
| Methodology, |     | 78(5):947–1012, |     | 2016. |     |     |     |     |     |     |     |     |     |
| ------------ | --- | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Jonas Peters, Dominik Janzing, and Bernhard Schölkopf. Elements of causal inference: foundations and
|     | algorithms. |     | The | MIT Press, | 2017. |     |     |     |     |     |     |     |     |
| --- | ----------- | --- | --- | ---------- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
learning
Ben Poole, Sherjil Ozair, Aaron Van Den Oord, Alex Alemi, and George Tucker. On variational bounds of
mutual information. In Proceedings of the 36th International Conference on Machine Learning (ICML
2019), volume 97 of Proceedings of Machine Learning Research, pp. 5171–5180. PMLR, 2019.
Tom Rainforth, Adam Foster, Desi R Ivanova, and Freddie Bickford Smith. Modern Bayesian experimental
| design. |     | Science, |     | 39(1):100–114, |     | 2024. |     |     |     |     |     |     |     |
| ------- | --- | -------- | --- | -------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
Statistical
Wanggang Shen and Xun Huan. Bayesian sequential optimal experimental design for nonlinear models using
| policy  | gradient | reinforcement |     | learning. |     |          |     |         |            |           |     | Engineering, | 416: |
| ------- | -------- | ------------- | --- | --------- | --- | -------- | --- | ------- | ---------- | --------- | --- | ------------ | ---- |
|         |          |               |     |           |     | Computer |     | Methods | in Applied | Mechanics |     | and          |      |
| 116304, | 2023.    |               |     |           |     |          |     |         |            |           |     |              |      |
Wanggang Shen, Jiayuan Dong, and Xun Huan. Variational sequential optimal experimental design using
| reinforcement |     | learning. |          |     |         |     |         |           |     | Engineering, |     | 444:118068, | 2025. |
| ------------- | --- | --------- | -------- | --- | ------- | --- | ------- | --------- | --- | ------------ | --- | ----------- | ----- |
|               |     |           | Computer |     | Methods | in  | Applied | Mechanics |     | and          |     |             |       |
Freddie Bickford Smith, Andreas Kirsch, Sebastian Farquhar, Yarin Gal, Adam Foster, and Tom Rainforth.
| Prediction-oriented |     |            | Bayesian | active | learning. |     | In            |     |            |     |            |              |     |
| ------------------- | --- | ---------- | -------- | ------ | --------- | --- | ------------- | --- | ---------- | --- | ---------- | ------------ | --- |
|                     |     |            |          |        |           |     | International |     | Conference | on  | Artificial | Intelligence | and |
| Statistics,         | pp. | 7331–7348. |          | PMLR,  | 2023.     |     |               |     |            |     |            |              |     |
Michael E Sobel. Causal inference in the social sciences. Journal of the American Statistical Association, 95
| (450):647–651, |     | 2000. |     |     |     |     |     |     |     |     |     |     |     |
| -------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Peter Spirtes, Clark N Glymour, and Richard Scheines. Causation, Prediction, and Search. The MIT press,
2000.
Scott Sussex, Caroline Uhler, and Andreas Krause. Near-optimal multi-perturbation experimental design for
| causal | structure | learning. |     |          |     |        |             |     |            | Systems, | 34:777–788, |     | 2021. |
| ------ | --------- | --------- | --- | -------- | --- | ------ | ----------- | --- | ---------- | -------- | ----------- | --- | ----- |
|        |           |           |     | Advances | in  | Neural | Information |     | Processing |          |             |     |       |
Alejandro Tejada-Lapuerta, Paul Bertin, Stefan Bauer, Hananeh Aliee, Yoshua Bengio, and Fabian J Theis.
Causal machine learning for single-cell genomics. arXiv preprint arXiv:2310.14935, 2023.
ChristinaVTheodoris,LingXiao,AnantChopra,MarkDChaffin,ZeinaRAlSayed,MatthewCHill,Helene
Mantineo, Elizabeth M Brydon, Zexian Zeng, X Shirley Liu, et al. Transfer learning enables predictions in
| network | biology. | Nature, |     | 618(7965):616–624, |     |     | 2023. |     |     |     |     |     |     |
| ------- | -------- | ------- | --- | ------------------ | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
Panagiotis Tigas, Yashas Annadani, Andrew Jesson, Bernhard Schölkopf, Yarin Gal, and Stefan Bauer.
Interventions, where and how? Experimental design for causal models at scale. Advances in Neural
| Information |     | Processing | Systems, |     | 35:24130–24143, |     | 2022. |     |     |     |     |     |     |
| ----------- | --- | ---------- | -------- | --- | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- |
16

| Published | in Transactions | on Machine | Learning | Research (09/2026) |     |     |
| --------- | --------------- | ---------- | -------- | ------------------ | --- | --- |
Panagiotis Tigas, Yashas Annadani, Desi R Ivanova, Andrew Jesson, Yarin Gal, Adam Foster, and Stefan
Bauer. Differentiable multi-target causal Bayesian experimental design. In International Conference on
|     | Learning, | pp. 34263–34279. | PMLR, | 2023. |     |     |
| --- | --------- | ---------------- | ----- | ----- | --- | --- |
Machine
Simon Tong and Daphne Koller. Active learning for structure in Bayesian networks. In
International joint
conference on artificial intelligence, volume 17, pp. 863–869. Lawrence Erlbaum Associates Ltd, 2001.
Christian Toth, Lars Lorch, Christian Knoll, Andreas Krause, Franz Pernkopf, Robert Peharz, and Julius
Von Kügelgen. Active Bayesian causal inference. Advances in Neural Information Processing Systems, 35:
| 16261–16275, | 2022. |     |     |     |     |     |
| ------------ | ----- | --- | --- | --- | --- | --- |
HalRVarian. Causalinferenceineconomicsandmarketing. Sciences,
|                    |     |       |     | Proceedings | of the National | Academy of |
| ------------------ | --- | ----- | --- | ----------- | --------------- | ---------- |
| 113(27):7310–7315, |     | 2016. |     |             |                 |            |
Julius von Kügelgen, Paul K Rubenstein, Bernhard Schölkopf, and Adrian Weller. Optimal experimental
design via Bayesian optimization: active causal structure learning for gaussian process networks. arXiv
|     | arXiv:1910.03962, | 2019. |     |     |     |     |
| --- | ----------------- | ----- | --- | --- | --- | --- |
preprint
Matthew J Vowels, Necati Cihan Camgoz, and Richard Bowden. D’ya like dags? a survey on structure
| learning | and causal | discovery. ACM | Computing | Surveys, 55(4):1–36, | 2022. |     |
| -------- | ---------- | -------------- | --------- | -------------------- | ----- | --- |
Keyi Wu, Peng Chen, and Omar Ghattas. An efficient method for goal-oriented linear Bayesian optimal
experimental design: Application to optimal sensor placement. arXiv:2102.06627, 2021.
arXiv preprint
Shijie Zhong, Wanggang Shen, Tommie Catanach, and Xun Huan. Goal-oriented Bayesian optimal experi-
mental design for nonlinear models using Markov chain Monte Carlo. arXiv preprint arXiv:2403.18072,
2024.
17

| Published | in Transactions | on Machine | Learning Research | (09/2026) |     |
| --------- | --------------- | ---------- | ----------------- | --------- | --- |
Appendix
| A Theoretical | and | Numerical | Formulations |     | 19  |
| ------------- | --- | --------- | ------------ | --- | --- |
A.1 Incremental EIG Formulation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 19
A.2 Proof for Theorem 4.1 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20
A.3 Prior-omitted EIG . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20
A.4 Normalizing Flows . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 21
| B Detailed   | Related | Work |     |     | 21  |
| ------------ | ------- | ---- | --- | --- | --- |
| C Experiment | Details |      |     |     | 23  |
C.1 Hyperparameter Settings for Policy and Posterior Networks . . . . . . . . . . . . . . . . . . . 23
C.2 Runtime and Compute . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 25
C.3 Example in Section 5.1 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 26
C.4 Examples in Sections 5.2 and 5.3 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 26
C.5 Queries for Causal Reasoning . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 27
C.6 Incorporating Existing Observational Data into the Prior . . . . . . . . . . . . . . . . . . . . 29
| D Additional | Experiments |     |     |     | 30  |
| ------------ | ----------- | --- | --- | --- | --- |
D.1 Higher Bias in the NMC Estimator . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
D.2 Causal Reasoning on Diverse Realistic Graph Structures . . . . . . . . . . . . . . . . . . . . . 31
D.3 Extended Evaluation on Causal Discovery Tasks . . . . . . . . . . . . . . . . . . . . . . . . . 31
D.4 Performance Comparison with Original Posterior Inference Methods . . . . . . . . . . . . . . 34
D.5 Distributional Shift in Observation Noise . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 34
D.6 Prior Mis-specification . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 36
D.7 Causal Reasoning with SERGIO Simulator . . . . . . . . . . . . . . . . . . . . . . . . . . . . 36
D.8 Scalability to 50-Node Graphs . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 36
18

Published in Transactions on Machine Learning Research (09/2026)
A Theoretical and Numerical Formulations
A.1 Incremental EIG Formulation
The incremental EIG on the target query z resulting from an experiment at stage t with design ξ , given the
t
intervention history h , is defined as:
t−1
(cid:20) p(z|h ) (cid:21)
I (ξ ,h ):=E log t . (A1)
t t t−1 p(M|ht−1)p(xt|M,ξt)p(z|M) p(z|h )
t−1
Proposition A.1. The total EIG of a policy π on the target query z over a sequence of T experiments can
be written as:
" T #
X
I (π)=E I (ξ ,h ) . (A2)
T p(hT|π) t t t−1
t=1
Proof. Beginning from the right-hand side, we have:
" T #
X
E I (ξ ,h )
p(hT|π) t t t−1
t=1
=E
"
X
T
E
(cid:20)
log
p(z|h
t
) (cid:21)#
p(hT|π) p(M|ht−1)p(xt|M,ξt)p(z|M) p(z|h )
t−1
t=1
= X
T "
E
(cid:20)
log
p(z|h
t
) (cid:21)#
p(ht−1|π)p(M|ht−1)p(xt|M,ξt)p(z|M) p(z|h )
t−1
t=1
= X
T "
E
(cid:20)
log
p(z|h
t
) (cid:21)#
p(M,xt,ht−1,z|π) p(z|h )
t−1
t=1
T " #
X
= E logp(z|h )−E logp(z|h )
p(M,ht|π)p(z|M) t p(M,ht−1|π)p(z|M) t−1
t=1
" #
p(z|h )
=E log T
p(M,hT|π)p(z|M) p(z)
=I (π), (A3)
T
where in the third equality, the joint expectation is formed using p(z|M) = p(z|M,h ), and the fifth
t−1
equality follows from the cancellation of all terms in the summation except the first and last.
19

Published in Transactions on Machine Learning Research (09/2026)
A.2 Proof for Theorem 4.1
Proof for Theorem 4.1. Following equation 5 and equation 6, the difference
I (π)−I (π;λ,ϕ)
T T;L
" # " #
p(z|h ) q (z|f (h ))
=E log T −E log λ ϕ T
p(M)p(hT|M,π)p(z|M) p(z) p(M)p(hT|M,π)p(z|M) p(z)
" #
p(z|h )
=E log T
p(M)p(hT|M,π)p(z|M) q (z|f (h ))
λ ϕ T
" #
p(z|h )
=E log T
p(M,hT,z|π) q (z|f (h ))
λ ϕ T
" #
p(z|h )
=E log T
p(hT,z|π) q (z|f (h ))
λ ϕ T
" #
p(z|h )
=E log T
p(hT|π)p(z|hT) q (z|f (h ))
λ ϕ T
" #
(cid:16) (cid:17)
=E D p(z|h )||q (z|f (h )) (A4)
p(hT|π) KL T λ ϕ T
is an expectation of a Kullback–Leibler (KL) divergence, which is always non-negative. Hence, I (π) ≥
T
I (π;λ,ϕ) for any π, λ, and ϕ. The bound is tight if and only if the KL divergence equals zero, which
T;L
occurs when q (z|f (h ))=p(z|h ) for all z and h .
λ ϕ T T T
A.3 Prior-omitted EIG
We note that
I (π)=E [logp(z|h )]−c
T p(M)p(hT|M,π)p(z|M) T
=R (π)−c, (A5)
T
where c:=E [logp(z)] is independent of π. Similarly,
p(M)p(z|M)
I (π;λ,ϕ)=E [logq (z|f (h ))]−c
T;L p(M)p(hT|M,π)p(z|M) λ ϕ T
=R (π;λ,ϕ)−c. (A6)
T;L
Proposition A.2. For any policy π, variational parameter λ, and embedding parameter ϕ, the prior-omitted
EIG satisfies R (π) ≥ R (π;λ,ϕ). The bound is tight if and only if p(z|h ) = q (z|f (h )) for all z
T T;L T λ ϕ T
and h .
T
Proof. R (π)=I (π)+c≥I (π;λ,ϕ)+c=R (π;λ,ϕ), making use of I (π)≥I (π;λ,ϕ) from
T T T;L T;L T T;L
Theorem 4.1.
We adopt standard Monte Carlo to estimate R (π;λ,ϕ):
T;L
R (π;λ,ϕ)=E [logq (z|f (h ))]
T;L p(M)p(hT|M,π)p(z|M) λ ϕ T
1 N
X
≈ logq (zi|f (hi )), (A7)
N λ ϕ T
i=1
where Mi ∼p(M), hi ∼p(h |Mi,π), and zi ∼p(z|Mi).
T T
20

Published in Transactions on Machine Learning Research (09/2026)
We further propose a NMC estimator to estimate R (π):
T
R (π)=E [logp(z|h )]
T p(M)p(hT|M,π)p(z|M) T
=E [logp(z,h |π)−logp(h |π)]
p(M)p(hT|M,π)p(z|M) T T
=E (cid:2)logE [p(z,h |M′,π)]−logE [p(h |M′′,π)](cid:3)
p(M)p(hT|M,π)p(z|M) p(M′) T p(M′′) T
 
1
X
N 1
X
M1 1
X
M2
≈ N  log M p(zi,hi T |Mj1,π)−log M p(hi T |Mj2,π) , (A8)
1 2
i=1 j1=1 j2=1
whereMi ∼p(M), hi ∼p(h |Mi,π), zi ∼p(z|Mi), andMj1 ∼p(M′)andMj2 ∼p(M′′). ThisNMC
T T
estimator is only used in Section 5.1 as a baseline comparison.
A.4 Normalizing Flows
An NF is an invertible transformation that maps a target random variable z to a standard normal random
variable η, such that z =g(η) and η =f(z), where f =g−1. The probability densities of z and η are related
via the change-of-variables formula:
p(z)=p η (f(z)) (cid:12) (cid:12) (cid:12) (cid:12) det ∂f ∂ ( z z)(cid:12) (cid:12) (cid:12) (cid:12) . (A9)
Let the transformation g be expressed as a composition of n≥1 successive invertible functions: z =g(η)=
g ◦g ◦...◦g (η)=g (g (...(g (η))...)). Then, the corresponding log-density of z becomes:
1 2 n 1 2 n
logp(z)=logp η (f n ◦f n−1 ◦...◦f 1 (z))+ X
n
log
(cid:12)
(cid:12) (cid:12) (cid:12) det ∂f i ◦f i− ∂ 1 z ◦...f 1
(z)(cid:12)
(cid:12) (cid:12) (cid:12) , (A10)
i=1
where η =f(z)=f ◦f ◦...◦f (z) and f =g−1. Through these successive transformations, NFs can
n n−1 1 i i
model highly expressive and flexible densities for the target variable z (Dinh et al., 2016).
To approximate the QoI posterior q (z|f (h )), we employ NFs composed of successive coupling layers.
λ ϕ T
Each coupling layer partitions z into two similarly sized subsets, z =[z ,z ]⊤, with dimensions n and n ,
1 2 z1 z2
respectively. The coupling transformations are defined as:
(cid:18) (cid:19)
z
f (z)= 1
1 z˜ :=z ⊙exp(s (z ))+t (z )
2 2 1 1 1 1
(cid:18) z˜ :=z ⊙exp(s (z˜ ))+t (z˜ )(cid:19)
f (f (z))= 1 1 2 2 2 2 , (A11)
2 1 z˜
2
where s
1
,t
1
: Rnz1 7→ Rnz2 and s
2
,t
2
: Rnz2 7→ Rnz1 are flexible mappings (e.g., neural networks), and ⊙
denotes the element-wise product. The Jacobian of the transformation f is given by:
1
(cid:20) I 0 (cid:21)
d
,
∂f1(z) diag(exp(s (z )))
∂z2 1 1
whichislower-triangularwithdeterminantexp(Pnz2 s (z ) ). Similarly,theJacobianoff isupper-triangular
j=1 1 1 j 2
with determinant exp(Pnz1 s (z˜ ) ). Multiple coupling transformations (n ) from equation A11 can
j=1 2 2 j trans
be composed sequentially to increase the expressive power of the overall transformation. To capture the
dependencies of the intervention history h , we additionally condition the mappings s(·) and t(·) on the
T
embedding f (h ).
ϕ T
B Detailed Related Work
Our work on GO-CBED builds upon several related lines of research.
21

Published in Transactions on Machine Learning Research (09/2026)
Causal Bayesian Experimental Design Experimental design for causal discovery within a BOED
framework was initially explored by Murphy (2001) and Tong & Koller (2001) for discrete variables with
single-target acquisition. Subsequent research extended this approach to continuous variables within BOED
(Agrawaletal.,2019;vonKügelgenetal.,2019;Tothetal.,2022;Choetal.,2016)andalternativeframeworks
(Kocaoglu et al., 2017a; Gamella & Heinze-Deml, 2020; Ghassami et al., 2018; Olko et al., 2024). Notable
non-BOED methods include strategies for cyclic structures (Mokhtarian et al., 2022) and latent variables
(Kocaoglu et al., 2017b). Within BOED, Tigas et al. (2022) proposed selecting single target-state pairs via
stochastic batch acquisition, later extending this to gradient-based optimization to multiple target-state pairs
(Tigas et al., 2023). Sussex et al. (2021) introduced a greedy method for selecting multi-target experiments
without specifying intervention states. More recently, Annadani et al. (2024) proposed adaptive sequential
experimental design for causal structure learning, although their objective—minimizing graph prediction
error—is different from traditional BOED. Gao et al. (2024) developed a reinforcement learning method for
sequential experimental design using Prior Contrastive Estimation (Foster et al., 2021) as a reward function;
however, their approach relies on initial observational data and is computationally intensive. In contrast, our
method uses direct policy optimization with differentiable rewards, enabling more efficient training without
needing initial observational data.
Bayesian Causal Discovery Causal discovery has been extensively studied in machine learning and
statistics (Glymour et al., 2019; Heinze-Deml et al., 2018; Peters et al., 2017; Vowels et al., 2022). Traditional
causal discovery methods typically infer a single causal graph from observational data (Brouillard et al., 2020;
Hauser & Bühlmann, 2012; Lippe et al., 2021; Perry et al., 2022; Peters et al., 2016; Heinze-Deml et al.,
2018). In contrast, Bayesian causal discovery (Friedman & Koller, 2003; Heckerman et al., 2006; Tong &
Koller, 2001) seeks to infer a posterior distribution over SCMs. Recent work (Cundy et al., 2021; Lorch
et al., 2021; Annadani et al., 2021) has introduced variational approximations of the DAG posterior, enabling
representation of uncertainty by a full distribution rather than a point estimate. Addressing the discrete
nature of DAGs—which prevents straightforward gradient-based optimization—Lorch et al. (2021) used Stein
variational gradient descent (SVGD) (Liu & Wang, 2016) in a continuous latent embedding space, enabling
efficient Bayesian inference over DAG structures.
Goal-Oriented and Decision-Theoretic BOED Goal-oriented BOED extends classical optimal design
principles—such as L-, D -, I-, V-, and G-optimality (Atkinson et al., 2007)—by shifting the objective from
A
general parameter estimation to directly maximizing utility for specific, downstream QoIs, a concept first
formulated by Bernardo (1979). Modern work has focused on the computational challenges of this paradigm,
developing scalable approximations for high-dimensional QoIs (Attia et al., 2018; Wu et al., 2021) and
leveraging advanced sampling or likelihood-free methods for complex nonlinear scenarios (Zhong et al., 2024;
Chakraborty et al., 2024). Within this landscape, a prominent direction is decision-theoretic BED, which
optimizes experiments for downstream task performance. For instance, Huang et al. (2024) use an amortized
transformer policy to maximize a Decision Utility Gain, while Filstroff et al. (2021) introduce an active
learning criterion that directly maximizes the expected information gain over the posterior of the optimal
decision, framing utility in terms of outcome predictions y rather than parameter inference over θ. Similarly,
in the causal domain, Kim et al. (2024) demonstrate that targeted approaches can be more efficient when
identifying specific causal features rather than complete models, showing how to learn causal parents of target
variables from observational data without recovering full graphs. A concurrent prediction-oriented approach,
Causal-EPIG (Gao et al., 2025), performs active learning for CATE estimation by choosing which factual
outcomes to label from a fixed observational pool with externally assigned treatments. GO-CBED instead
designs interventions do(X =s ), plans non-myopically over the full sequence, and represents structural
I I
uncertainty over (G,θ), making the two complementary rather than competing. Closer to our approach,
other methods use information-theoretic objectives for specific goals. A key example is Bayesian Algorithm
Execution(BAX),whichmaximizesinformationgaintoestimatepropertiesofblack-boxfunctions(Neiswanger
et al., 2021). However, despite their philosophical alignment with our work, these powerful frameworks are
not designed for the unique challenges of causal experimental design. Their core limitations are twofold: they
typicallyoperateonstaticfunctionswithstandarduncertainty, notonStructuralCausalModels(SCMs)with
their hybrid uncertainty space that combines discrete graphs and continuous, graph-dependent mechanisms;
22

| Published | in Transactions |     | on  | Machine | Learning | Research | (09/2026) |
| --------- | --------------- | --- | --- | ------- | -------- | -------- | --------- |
and they query a fixed data-generating process, unable to accommodate an interventional action space where
experiments surgically alter the probabilistic model itself to answer causal questions.
Non-Myopic Sequential BOED Non-myopic sequential BOED addresses the limitations of greedy,
single-step experimental strategies by planning optimal sequences of interventions. Such methods have been
broadly explored in various general settings (Foster et al., 2021; Ivanova et al., 2021; Blau et al., 2022; Shen &
Huan, 2023; Blau et al., 2023), including goal-oriented extensions such as vsOED (Shen et al., 2025). Within
causalBOEDspecifically,non-myopicapproacheshavepredominantlyfocusedoncausaldiscoverytasksaimed
at learning the graph structures (Annadani et al., 2024; Gao et al., 2024). Although active learning methods
targeting specific causal reasoning queries have also been proposed (Toth et al., 2022), these typically employ
myopic (single-step) intervention designs, thus limiting their ability to strategically plan for long-term gains.
| C Experiment       |     | Details |          |     |        |               |          |
| ------------------ | --- | ------- | -------- | --- | ------ | ------------- | -------- |
| C.1 Hyperparameter |     |         | Settings | for | Policy | and Posterior | Networks |
The input to the policy network has shape (n = ×T, d, 2), where the last dimension encodes the
n int
intervention data and binary intervention masks. The policy network architecture (see Figure 7) proceeds as
follows:
1. The input is passed through a fully connected layer, transforming it to the shape (n ×T, d,
int
|     | n   | ).  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
embedding
2. The embedded representation is processed through L stacked Transformer layers. Each layer includes:
• Two multi-head self-attention sublayers, each preceded by layer normalization and followed by
dropout.
• Afeedforwardfully-connected(FFN)sublayer, alsoprecededbylayernormalizationandfollowed
by dropout.
Residual connections are applied after each sublayer. This output retains the shape (n
int ×
|     | T,d,n |     | ).  |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- |
embedding
3. Amax-poolingoperationisappliedacrossthen ×T dimension,yieldingacompressedrepresentation
int
|     | of shape | (d,n |     | ).  |     |     |     |
| --- | -------- | ---- | --- | --- | --- | --- | --- |
embedding
| 4.  | The pooled | representation |     |     | is passed | through: |     |
| --- | ---------- | -------------- | --- | --- | --------- | -------- | --- |
• A target prediction layer, followed by a Gumbel-softmax transformation with temperature τ,
|     | producing |     | a discrete | intervention |     | target vector. |     |
| --- | --------- | --- | ---------- | ------------ | --- | -------------- | --- |
• Aseparatevaluelayer,withfinaloutputsscaledtofallwithinaspecificrangemin andmax .
val val
The detailed implementation setup is provided in Table 1. The “step” associated with τ refers to the current
training step, and the values of T, , and per training step are kept to be the same as those used for
|          |               |     |          | n    | step    | n envs |     |
| -------- | ------------- | --- | -------- | ---- | ------- | ------ | --- |
| training | the posterior |     | networks | (see | below). |        |     |
For the posterior networks, the initial input has shape (n , ×T, d, 2), representing full trajectories.
envs n int
The processing steps follows the same as those of the policy network up to step 3, resulting in a max-pooled
output of shape (n , d, n ). Specific to the causal discovery case, starting from step 4:
|     |            | envs           | embedding |     |              |             |     |
| --- | ---------- | -------------- | --------- | --- | ------------ | ----------- | --- |
| 4.  | The pooled | representation |           |     | is processed | as follows: |     |
• Two independent linear transformations are applied to produce vectors u and v, each of shape
|     | (n   | , d, | ).    |     |     |     |     |
| --- | ---- | ---- | ----- | --- | --- | --- | --- |
|     | envs |      | n out |     |     |     |     |
• Both u and v are normalized using their ℓ -norm along the last dimension.
2
| 5.  | Pairwise | edge | logits | are computed: |     |     |     |
| --- | -------- | ---- | ------ | ------------- | --- | --- | --- |
23

| Published | in Transactions |     | on Machine | Learning | Research | (09/2026) |     |
| --------- | --------------- | --- | ---------- | -------- | -------- | --------- | --- |
Figure7: Policynetworkarchitecture. Themodeltakesasinputathree-dimensionaltensorofshapen×d×2,
where n = n ×T. It is permutation-invariant along the n-axis and permutation-equivariant along the
int
d-axis. Each of the layers first applies self-attention across the d-axis, followed by attention across the
L
| n-axis, with   | shared | parameters | across                  | the non-attended |          | axis.   |                 |
| -------------- | ------ | ---------- | ----------------------- | ---------------- | -------- | ------- | --------------- |
|                |        |            | Table 1: Hyperparameter |                  | settings | for the | policy network. |
| Hyperparameter |        |            |                         | Value            |          |         |                 |
| Embedding      |        | dimension  |                         | 32               |          |         |                 |
n embedding
| Number     | of         | transformer    | layers | (L) 4     |      |           |           |
| ---------- | ---------- | -------------- | ------ | --------- | ---- | --------- | --------- |
| Key        | size in    | self-attention |        | 16        |      |           |           |
| Number     | of         | attention      | heads  | 8         |      |           |           |
| FFN        | dimensions |                |        | (n        | ,4×n |           | ,n )      |
|            |            |                |        | embedding |      | embedding | embedding |
| Activation |            |                |        | ReLU      |      |           |           |
| Dropout    | rate       |                |        | 0.05      |      |           |           |
| max        |            |                |        | 10        |      |           |           |
val
| min |     |     |     | −10 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
val
| τ       |          |      |     | min(5×0.9995step, |     | 0.1) |     |
| ------- | -------- | ---- | --- | ----------------- | --- | ---- | --- |
| Initial | learning | rate |     | 5×10−4            | or  | 10−4 |     |
Scheduler ExponentialLR with =0.8, step every 1000 training steps
γ
| T   |     |     |     | 10 when | d=10,20 |      |     |
| --- | --- | --- | --- | ------- | ------- | ---- | --- |
|     |     |     |     | 15 when | d=30    |      |     |
| n   |     |     |     | 10000   | when    | d=10 |     |
step
|     |              |      |     | 15000 | when | d=20,30 |     |
| --- | ------------ | ---- | --- | ----- | ---- | ------- | --- |
| n   | per training | step |     | 10    |      |         |     |
env
24

| Published |     | in Transactions |     | on Machine | Learning | Research | (09/2026) |     |
| --------- | --- | --------------- | --- | ---------- | -------- | -------- | --------- | --- |
• A dot product between every pair of variables and , resulting in a tensor of shape (n , d,
u v
|     |     |     |     |     |     |     | i j | envs |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- |
d).
• The logits are scaled by a learnable temperature parameter “temp” via the operation logit ×
ij
|     |          | exp(temp),     | which | is then | added       | element-wise | with a learnable | term, “bias”. |
| --- | -------- | -------------- | ----- | ------- | ----------- | ------------ | ---------------- | ------------- |
| The | detailed | implementation |       | setup   | is provided | in           | Table 2.         |               |
Table 2: Hyperparameter settings for the posterior network in the causal discovery case.
|     | Hyperparameter |     |           |     |     | Value |     |     |
| --- | -------------- | --- | --------- | --- | --- | ----- | --- | --- |
|     | Embedding      |     | dimension | n   |     | 128   |     |     |
embedding
|     | Number     | of         | transformer    | layers | (L) | 8         |                        |     |
| --- | ---------- | ---------- | -------------- | ------ | --- | --------- | ---------------------- | --- |
|     | Key        | size in    | self-attention |        |     | 64        |                        |     |
|     | Number     | of         | attention      | heads  |     | 8         |                        |     |
|     | FFN        | dimensions |                |        |     | (n        | ,4×n                   | )   |
|     |            |            |                |        |     | embedding | embedding ,n embedding |     |
|     | Activation |            |                |        |     | ReLU      |                        |     |
|     | Dropout    | rate       |                |        |     | 0.05      |                        |     |
|     | Bias       |            |                |        |     | −3        |                        |     |
|     | Temp       |            |                |        |     | 2         |                        |     |
|     | Initial    | learning   | rate           |        |     | 10−4      |                        |     |
Scheduler ExponentialLR with γ =0.8, step every 1000 training steps
| Specific |     | to the causal | reasoning | case, | starting | from | step 4: |     |
| -------- | --- | ------------- | --------- | ----- | -------- | ---- | ------- | --- |
4. The pooled representation is flattened to shape (n , d×n ) and passed into the s(·) and
|     |     |     |     |     |     |     | envs embedding |     |
| --- | --- | --- | --- | --- | --- | --- | -------------- | --- |
t(·) networks, with transformations in total. The final output has shape (n , ).
n trans envs n z
| The | detailed | implementation |     | setup | is provided | in  | Table 3. |     |
| --- | -------- | -------------- | --- | ----- | ----------- | --- | -------- | --- |
Table 3: Hyperparameter settings for the posterior network in the causal reasoning case.
|     | Hyperparameter |     |           |     |     | Value |     |     |
| --- | -------------- | --- | --------- | --- | --- | ----- | --- | --- |
|     | Embedding      |     | dimension | n   |     | 16    |     |     |
embedding
|     | Number     | of         | transformer    | layers | (L) | 8         |                        |     |
| --- | ---------- | ---------- | -------------- | ------ | --- | --------- | ---------------------- | --- |
|     | Key        | size in    | self-attention |        |     | 16        |                        |     |
|     | Number     | of         | attention      | heads  |     | 8         |                        |     |
|     | FFN        | dimensions |                |        |     | (n        | ,4×n                   | )   |
|     |            |            |                |        |     | embedding | embedding ,n embedding |     |
|     | Activation |            |                |        |     | ReLU      |                        |     |
|     | Dropout    | rate       |                |        |     | 0.05      |                        |     |
4
n
trans
|     | s(·)    | and t(·) | dimensions |     |     | (256, 256, | 256)    |     |
| --- | ------- | -------- | ---------- | --- | --- | ---------- | ------- | --- |
|     | Initial | learning | rate       |     |     | 5×10−4     | or 10−3 |     |
Scheduler ExponentialLR with γ =0.8, step every 1000 training steps
| C.2 | Runtime | and | Compute |     |     |     |     |     |
| --- | ------- | --- | ------- | --- | --- | --- | --- | --- |
Trainingthepolicyanditsvariationalposteriorjointlyisaone-timeofflinecostofapproximately7GPU-hours
at d=10 and 40 GPU-hours at d=30 on a single L40s GPU. Because the policy is amortized, deployment is
effectively free: each stage’s decision is a single sub-second forward pass of the policy, so the total design time
for a T-stage sequence stays negligible as the horizon grows. The dominant training cost is the policy rollout,
| which | grows | roughly | as d2T. |     |     |     |     |     |
| ----- | ----- | ------- | ------- | --- | --- | --- | --- | --- |
25

| Published   | in Transactions |         | on  | Machine | Learning | Research |     | (09/2026) |     |     |
| ----------- | --------------- | ------- | --- | ------- | -------- | -------- | --- | --------- | --- | --- |
| C.3 Example | in              | Section | 5.1 |         |          |          |     |           |     |     |
In this example, we consider a fixed causal graph structure with Gaussian priors on parameters:
|     | θ ∼N(0.1,1),   |     |     | θ    | ∼N(1,0.22),   |     | θ    | ∼N(0.2,0.52), |     | θ ∼N(−0.5,0.52), |
| --- | -------------- | --- | --- | ---- | ------------- | --- | ---- | ------------- | --- | ---------------- |
|     | 12             |     |     | 23   |               |     | 35   |               |     | 45               |
|     | ∼N(−0.2,0.52), |     |     |      | ∼N(0.3,0.32), |     |      | ∼N(0,0.52),   |     | ∼N(0,0.52),      |
|     | θ 13           |     |     | θ 24 |               |     | θ 36 |               |     | θ 56             |
θ ∼N(−0.5,0.32),
14
with observation model X = θ⊤X +ϵ where θ = [θ ]⊤,j ∈ pa(i), and additive Gaussian noise
|     |     |     | i   | i   | pa(i) | i   | i   | ij  |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- |
∼N(0,σ2) with standard deviations ={0.2,0.2,0.2,0.2,0.3,0.3}. This linear-Gaussian setup enables
| ϵ   |     |     |     |     | σ   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| i   | i   |     |     |     |     |     |     |     |     |     |
analytical posterior computations and efficient estimation of the shifted EIG R (π;ϕ).
T
To strengthen the EIG-based comparison, Figure 8 evaluates the Wasserstein distance between posteriors for
trajectories generated by different policies. The results show consistent trends: policies achieving higher EIG
| also produce | posteriors |     | closer | to the | ground | truth | in Wasserstein | distance. |     |     |
| ------------ | ---------- | --- | ------ | ------ | ------ | ----- | -------------- | --------- | --- | --- |
|              |            |     |        |        |        |       | WD(            | )         |     |     |
|              |            |     |        | 2.5    |        |       | ↓              |           |     |     |
2.0
1.5
1.0
0.5
0.0
|     |     |     |     |     | 2   | 4   | 6   | 8   | 10  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
NumberofStages
|     |     |     |     | GO-CBED-z |     | GO-CBED-θ |     | NMC | Random |     |
| --- | --- | --- | --- | --------- | --- | --------- | --- | --- | ------ | --- |
Figure 8: Performance comparison of policies trained for = 10 on causal queries. GO-CBED-z consistently
T
| outperforms | the other |     | approaches. |     |     |     |     |     |     |     |
| ----------- | --------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- |
Figure 9 additionally provides a qualitative assessment of the posterior approximation q (z|f (h )) achieved
λ ϕ T
by NFs. The NF-based approximations closely align with the true posterior predictive distributions p(z|h )
T
across these two examples, demonstrating a high-quality posterior approximation.
| C.4 Examples | in  | Sections | 5.2 | and | 5.3 |     |     |     |     |     |
| ------------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
In the synthetic experiments, we consider Erdös–Rényi (ER) and Scale-free (SF) random graphs as priors
over graph structures. For semi-synthetic experiments, we utilize gene regulatory networks derived from the
DREAM benchmarks Greenfield et al. (2010), which reflect realistic biological scenarios.
| C.4.1 | Priors over | Graph | Structures |     |     |     |     |     |     |     |
| ----- | ----------- | ----- | ---------- | --- | --- | --- | --- | --- | --- | --- |
In the ER model, each potential edge between node pairs is included independently with
Erdös–Rényi
a fixed probability p. Given n nodes, the resulting random undirected graph has a number of edges that
follows a binomial distribution, with the expected number of edges equal to (cid:0)n(cid:1). Following Lorch et al.
p×
2
(2022), we scale p such that the expected number of edges is O(d), where d is the desired average degree. To
obtain a DAG, we first retain only the lower triangular portion of the adjacency matrix and then apply a
| random | permutation | to  | the node | indices | to  | break | symmetry. |     |     |     |
| ------ | ----------- | --- | -------- | ------- | --- | ----- | --------- | --- | --- | --- |
SF graphs exhibit a power-law degree distribution, where the probability that a node has degree
Scale-free
k is proportional to k−γ, with an exponent γ >1 (Barabási & Albert, 1999). Consequently, a small subset of
nodes (“hubs”) has a very high number of connections, while most nodes have relatively few. Such structures
26

| Published |     | in Transactions | on Machine | Learning | Research (09/2026) |     |     |     |     |
| --------- | --- | --------------- | ---------- | -------- | ------------------ | --- | --- | --- | --- |
Figure 9: Comparison between the true posterior predictive distribution p(z|h ) and the variational approxi-
T
mation (z|f (h )) for two simulated trajectories. The approximate posterior closely aligns with the true
|     | q λ | ϕ T |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
posterior.
are commonly observed in biological and social networks. We generate SF graphs using the Barabási–Albert
preferential attachment model implemented in NetworkX, which iteratively adds nodes by connecting them
| preferentially |     | to existing | high-degree | nodes. |     |     |     |     |     |
| -------------- | --- | ----------- | ----------- | ------ | --- | --- | --- | --- | --- |
Realistic Gene Regulatory Networks For semi-synthetic scenarios, we employ networks from the
DREAM benchmarks Greenfield et al. (2010), widely used for evaluating computational approaches to
reverse-engineering biological systems. DREAM datasets provide realistic simulations of gene regulatory and
protein signaling networks generated by GeneNetWeaver v3.12. Specifically, our experiments focus on two
DREAM subnetworks—the and Yeast networks—following the setup described in Tigas et al. (2023).
E. coli
C.4.2 Mechanisms
In the linear setting, each variable is modeled as a linear function of its parent variables
| Linear | Model     |     |     |     | X i |     |     |     |     |
| ------ | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
| X      | according | to  |     |     |     |     |     |     |     |
pa(i)
|     |     |     |     | X =θ⊤X | +b +ϵ ,     |     |     |     | (A12) |
| --- | --- | --- | --- | ------ | ----------- | --- | --- | --- | ----- |
|     |     |     |     | i      | i pa(i) i i |     |     |     |       |
whereϵ ∼N(0,σ2)withfixedvarianceσ2 =0.1. Theparametershavepriorsθ ∼N(0,2)andb ∼U(−1,1).
|     | i   |     |     |     |     | i   |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Nonlinear Model For the nonlinear setting, the functional relationship between each child and its parent
is modeled using a feedforward neural network with two hidden layers, each containing 8 ReLU-activated
| neurons. | All | weights | and biases have | standard normal | priors. |     |     |     |     |
| -------- | --- | ------- | --------------- | --------------- | ------- | --- | --- | --- | --- |
For the causal reasoning experiments shown in Figure 3, the query QoIs for the four panels are:
z = {X ,X |do(X ∼ N(5,22))};{X ,X |do(X ∼ N(3,1))};{X ,X |do(X ∼ N(6,0.52))}; and
|     | 6   | 8 2 |     | 0 5 | 6   | 3 5 | 5   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|do(X ∼N(4,1))}. For the case in Figure 4, the QoI is ={X |do(X ∼N(4,22))}.
| {X  | 3 ,X 4 | 9   |     | E. coli |     | z   | 6 ,X 8 | 7   |     |
| --- | ------ | --- | --- | ------- | --- | --- | ------ | --- | --- |
Comparison to Discovery-Oriented Policy To contextualize the performance of GO-CBED-z, we also
include the performance of the structure-learning-oriented policy π∗, evaluated on (π∗), as shown in in
R
|     |     |     |     |     | G   |     | T;L | G   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Figures 10 and 11. While GO-CBED-G is effective for causal discovery, it is consistently outperformed by
GO-CBED-z when the objective is to estimate specific causal queries, as seen by comparing to Figures 3 and
4.
| C.5 | Queries | for Causal | Reasoning |     |     |     |     |     |     |
| --- | ------- | ---------- | --------- | --- | --- | --- | --- | --- | --- |
Please see Table 4 for the ground truth graphs and corresponding target queries used in Section 5.2.
27

| Published | in Transactions | on           | Machine Learning | Research | (09/2026) |     |              |     |     |
| --------- | --------------- | ------------ | ---------------- | -------- | --------- | --- | ------------ | --- | --- |
|           |                 | ER-Nonlinear |                  |          |           |     | SF-Nonlinear |     |     |
0.06
−
0.15
| −   |     |     |     |     | 0.08 |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
−
| )   | 0.20 |     |     |     | 0.10 |     |     |     |     |
| --- | ---- | --- | --- | --- | ---- | --- | --- | --- | --- |
| ↑ − |      |     |     |     | −    |     |     |     |     |
()
| G   |      |     |     |     | 0.12 |     |     |     |     |
| --- | ---- | --- | --- | --- | ---- | --- | --- | --- | --- |
|     | 0.25 |     |     |     | −    |     |     |     |     |
π( −
| L;T |     |     |     |     | 0.14 |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
−
0.30
−
R
0.16
−
0.35
−
0.18
−
0.40
| −   |     |     |     |     | 0.20 |     |     |     |     |
| --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
−
|     | 2   | 4      | 6 8       | 10  |     | 2      | 4      | 6 8       | 10  |
| --- | --- | ------ | --------- | --- | --- | ------ | ------ | --------- | --- |
|     |     | Number | of Stages |     |     |        | Number | of Stages |     |
|     |     |        | GO-CBED-G |     |     | Random |        |           |     |
Figure 10: Evaluation of policies on ER and SF graphs with nonlinear causal mechanisms. The π∗
G
demonstrates better performance in identifying the underlying causal graph on both settings.
E.coli Nonlinear
0.02
−
0.04
−
) ↑
()Gπ(L;TR
0.06
−
0.08
−
0.10
−
GO-CBED-G
Random
0.12
−
|     |     |     | 2   | 4   | 6   | 8   | 10  |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Numberofstages
Figure 11: Evaluation of policies on E. coli graphs with nonlinear causal mechanisms. The π∗ demonstrates
G
| strong performance |     | in accurately | identifying | the underlying | causal | graph. |     |     |     |
| ------------------ | --- | ------------- | ----------- | -------------- | ------ | ------ | --- | --- | --- |
28

| Published |     | in Transactions |     | on  | Machine | Learning |     | Research | (09/2026) |     |     |     |     |
| --------- | --- | --------------- | --- | --- | ------- | -------- | --- | -------- | --------- | --- | --- | --- | --- |
Table 4: Ground truth graph and target queries used in causal reasoning tasks.
|     |     |     |     |     |             | Case | Graph |     | Structure | (Figure) |     |     |     |
| --- | --- | --- | --- | --- | ----------- | ---- | ----- | --- | --------- | -------- | --- | --- | --- |
|     |     |     |     |     | Erdős–Rényi |      |       |     | Figure    | 12       |     |     |     |
|     |     |     |     |     | Scale-Free  |      |       |     | Figure    | 13       |     |     |     |
|     |     |     |     |     |             | GRN  |       |     | Figure    | 16       |     |     |     |
Do/Intervention Node
|     |     |     |     |     |     |     |     |     |     |     | 2   | 7 12 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
Goal Node
4
|     |     | 14  | 8   |     |     | 15  |     |     | 13  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 19  | 6   | 10  | 0   | 17  |     |     | 3   | 16  |     |     | 9   |     |
|     |     |     |     |     | 11  |     | 1   |     |     |     | 5   |     |     |
18
|     |               |     |          | Figure | 12:           | Ground | truth | ER   | graph     | used in | Section 5.2. |     |     |
| --- | ------------- | --- | -------- | ------ | ------------- | ------ | ----- | ---- | --------- | ------- | ------------ | --- | --- |
| C.6 | Incorporating |     | Existing |        | Observational |        | Data  | into | the Prior |         |              |     |     |
In practical settings, it is common to have access to a set of observational data prior to designing
D
interventions. This data can be used to update the prior into a posterior, which then serves as an informative
prior for the subsequent experimental design. We infer both the posterior over the graph structure p(G|D)
| and | the | parameters | p(θ|D,G) |     | in two | stages. |     |     |     |     |     |     |     |
| --- | --- | ---------- | -------- | --- | ------ | ------- | --- | --- | --- | --- | --- | --- | --- |
First, since the realized data may not be available during posterior construction, we treat as a random
D
variable. We infer the graph structure using the approach of Lorch et al. (2022), and train an amortized
variational posterior q (f (D)), which generalizes across potential realizations of D, by minimizing
λ ϕ
|     |     |     |     |     |     | E    | [D  | (p(G|D)||q | (f  | (D))] |     |     | (A13) |
| --- | --- | --- | --- | --- | --- | ---- | --- | ---------- | --- | ----- | --- | --- | ----- |
|     |     |     |     |     |     | p(D) | KL  |            | λ   | ϕ     |     |     |       |
with respect to variational parameters and ϕ. The approximate posterior is modeled as a product of
|     |     |     |     |     |     | λ   |     |     |     |     | q λ |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
independent Bernoulli distributions over potential edges. Once a specific realization D∗ becomes available,
the posterior is instantiated via substitution as q (f (D∗)). Samples from this distribution are drawn from
λ ϕ
the Bernoulli marginals and retaining only acyclic graphs to ensure valid DAGs.
Second, to perform inference over the parameters θ, we exploit the conditional independence structure of the
posterior:
Y
|     |     |     |     |     |     | p(θ|D,G)= |     | p(θ | |D      | ,D ,G). |     |     | (A14) |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | ------- | ------- | --- | --- | ----- |
|     |     |     |     |     |     |           |     |     | j pa(j) | j       |     |     |       |
j
Thisfactorizationenablesefficientsamplingofθbydecomposingthejointposteriorintonode-wiseconditionals.
For linear models, we sample directly from the posterior p(θ |G,D) using Markov chain Monte Carlo. For
j
nonlinear models, we apply Pyro’s Stochastic Variational Inference (SVI) Bingham et al. (2019) to learn a
| mean-field |     | Gaussian | approximation |     |     | to the | posterior. |     |     |     |     |     |     |
| ---------- | --- | -------- | ------------- | --- | --- | ------ | ---------- | --- | --- | --- | --- | --- | --- |
29

| Published |     | in Transactions |     | on  | Machine | Learning | Research | (09/2026) |     |     |     |
| --------- | --- | --------------- | --- | --- | ------- | -------- | -------- | --------- | --- | --- | --- |
Do/Intervention Node
|     |     |     | 11  |     |     | 1   |     | 9   |     |     | 14  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Goal Node
|     | 4   | 6   | 13  |     |     | 8   | 0   | 3   | 15  | 12  | 16  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 2   | 18  |     |     | 19  | 17  |     |     | 5   |     |     |
10
7
|     |            |      |             | Figure  | 13: Ground | truth | Scale-Free | graph | used in Section | 5.2. |     |
| --- | ---------- | ---- | ----------- | ------- | ---------- | ----- | ---------- | ----- | --------------- | ---- | --- |
| D   | Additional |      | Experiments |         |            |       |            |       |                 |      |     |
| D.1 | Higher     | Bias | in          | the NMC | Estimator  |       |            |       |                 |      |     |
We provide a qualitative comparison between the NMC estimator and the GO-CBED approach. The
experiment follows the setup in Figure 14, which assumes a fixed graph with T =1 and additive Gaussian
noise ∼N(0,0.32) for all observations. Interventions are uniformly selected in integers from −5 to 5, and
ϵ i
the R or R is evaluated using the NMC and GO-CBED estimators and presented in Figure 15. Since
|     | T   | T;L |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
there is no policy optimization in this setting, GO-CBED reduces to training a variational posterior network
using NFs.
The NMC estimator uses an outer loop size of 5,000 samples, and the inner loop sample size is indicated
in the parenthesis in the legend of Figure 15. This sample size is also used as the training sample size for
GO-CBED. Despite using significantly fewer samples, GO-CBED consistently identifies the optimal EIG
near the boundary of the design space. This finding reinforces our observation from Section 5.1: variational
approximations via GO-CBED can offer more efficient and reliable EIG estimation compared to NMC,
especially in causal inference tasks involving large graphs or high-dimensional parameter spaces, where
| traditional |     | sampling | becomes |     | computationally |     | and memory | intensive. |     |     |     |
| ----------- | --- | -------- | ------- | --- | --------------- | --- | ---------- | ---------- | --- | --- | --- |
Figure 14: Evaluation of interventions on node 1 using integers from −5 to 5, with the causal query defined
| as z | ={X | ,X  | |do(X | =2)}. |     |     |     |     |     |     |     |
| ---- | --- | --- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
|      |     | 3 4 |       | 2     |     |     |     |     |     |     |     |
30

| Published | in Transactions |     | on Machine | Learning | Research | (09/2026) |     |
| --------- | --------------- | --- | ---------- | -------- | -------- | --------- | --- |
|           |                 |     |            |          | (π       | )         |     |
R z
2.6
−
2.8
−
3.0
−
3.2
−
3.4
−
|     |     |     | 5         | 3   | 1            | 1     | 3 5          |
| --- | --- | --- | --------- | --- | ------------ | ----- | ------------ |
|     |     |     | −         | −   | −            |       |              |
|     |     |     |           |     | Intervention | Value |              |
|     |     |     | NMC (1e4) |     | NMC          | (1e6) | GO-OED (1e4) |
|     |     |     | NMC (1e5) |     | NMC          | (1e7) |              |
Figure 15: Prior-omitted EIG lower bound estimates, with parenthesis values denoting the inner loop sample
size for NMC and training sample size for GO-CBED. Shaded regions represent ±1 standard error across 4
random seeds.
| D.2 Causal | Reasoning |     | on Diverse | Realistic | Graph | Structures |     |
| ---------- | --------- | --- | ---------- | --------- | ----- | ---------- | --- |
In Section 5.2, we presented causal reasoning results using the E. coli gene regulatory network. Here, we
extend the analysis to include additional tasks based on both E. coli and Yeast gene regulatory networks,
each incorporating nonlinear mechanisms. These supplementary experiments further demonstrate the
robustness and generality of GO-CBED across a range of causal graph structures and varying complexities of
| intervention-target |     | relationships | (see | Figure | 16). |     |     |
| ------------------- | --- | ------------- | ---- | ------ | ---- | --- | --- |
Specifically, Figure 16(a) corresponds to the main result in the paper. Figures 16(b) and (c) illustrate
additionalscenarios,highlightingGO-CBED’sconsistentadvantagesacrossdiversetopologies. InFigure16(b),
GO-CBED achieves higher EIG compared to baselines. This improvement likely stems from the complex
paths linking intervention nodes to targets, where goal-oriented strategies more effectively exploit structural
dependencies.
In contrast, Figure 16(c) shows a reduced performance gap. This is likely due to node X being highly
5
informative for both causal discovery and targeted queries, aligning the objective of structure learning
and query-specific inference. Notably, the random policy also performs competitively in this setting, likely
benefiting from the high-quality variational posterior achievable even under random interventions. We leave
a deeper investigation of this phenomenon as an interesting direction for future work.
| D.3 Extended |     | Evaluation | on Causal | Discovery | Tasks |     |     |
| ------------ | --- | ---------- | --------- | --------- | ----- | --- | --- |
We further evaluate in nonlinear settings: synthetic SCMs with ER and SF graph priors (Figures 17 and 18),
and semi-synthetic E. coli and Yeast gene-regulatory networks (Figures 19 and 20). For nonlinear SCMs,
we benchmark against Random and SoftCBED only, as other baselines were not validated in this regime in
their original work. Across all the metrics, GO-CBED performs better or comparably compared to these
baselines, though the margins are smaller than in the linear case, reflecting the added difficulty of recovering
full structures with nonlinear mechanisms. These findings reinforce the motivation for goal-oriented BOED:
when the objective is to answer specific causal queries rather than reconstruct the entire model, targeted
| policies provide |     | greater | efficiency. |     |     |     |     |
| ---------------- | --- | ------- | ----------- | --- | --- | --- | --- |
31

Published in Transactions on Machine Learning Research (09/2026)
Causal Models with Targeted Queries ℛ 𝑻;𝑳 𝝅 𝒛 (↑) 𝑾𝑫 (↓)
°4
2.0
𝑿𝟎 𝒅𝒐(𝑿𝟕∼𝑵(𝟒,𝟐𝟐)) 𝑿𝟕 °5
(a) 1.5 GO-CBED-z
°6 G Ra O n - d C o B m ED-G
1.0
𝑿𝟏 𝑿𝟐 𝑿𝟑 𝑿𝟒 𝑿𝟓 𝑿𝟗 𝑿𝟔 𝑿𝟖
°7
GO-CBED-z 0.5
GO-CBED-G
Random
°8 2 4 Number 6 ofStages 8 10 2 4 Number 6 ofStages 8 10
𝑿𝟔 𝒅𝒐(𝑿𝟖∼𝑵(𝟒,𝟐𝟐)) 𝑿𝟖 GO-CBED-z GO-CBED-z
GO-CBED-G GO-CBED-G
°2.5 Random 10 Random
(b) °3.0 8
𝑿𝟎 𝑿𝟏 𝑿𝟑 𝑿𝟓 𝑿𝟒 𝑿𝟕 𝑿𝟗
°3.5
6
°4.0
4
𝑿𝟐 °4.5
2
°5.0
2 4 Number 6 ofStages 8 10 2 4 Number 6 ofStages 8 10
𝒅𝒐(𝑿𝟓∼𝑵(𝟒,𝟐𝟐)) 𝑿𝟓
°
°
0
0
.
.
7
6
0
0
.
.
4
4
2
5
5
0 G G
Ra
O O
n
- -
d
C C
o
B B
m
E E D D - - z G
0.400
(c)
𝑿𝟐 𝑿𝟕
°0.8
0.375
°0.9 0.350
°1.0 0.325
°1.1 0.300
𝑿𝟎 𝑿𝟏 𝑿𝟑 𝑿𝟒 𝑿𝟖 𝑿𝟗 𝑿𝟔
°1.2
G
G
Ra
O
O
n
-
-
d
C
C
o
B
B
m
E
E
D
D
-
-
z
G
0
0
.
.
2
2
5
7
0
5
2 4 Number 6 ofStages 8 10 2 4 Number 6 ofStages 8 10
Figure 16: Additional causal reasoning experiments on nonlinear gene regulatory networks. (a) E. coli
network in Section 5.2: intervention on node 7 targeting nodes 6 and 8. (b) Yeast network: intervention
on node 8 targeting nodes 0 and 9. (c) E. coli network: intervention on node 5 targeting nodes 7 and
9. GO-CBED consistently outperforms baseline methods, with performance gains varying based on the
structural complexity of the intervention-target relationships. Shaded regions represent ±1 standard error
over 4 random seeds.
ER-Nonlinear
0.18 RT;L (π z ) ( ↑ ) 60 E-SHD ( ↓ ) F 1 Score ( ↑ ) AUPRC ( ↑ )
−
0.65
0.50
0.20
− 0.60
55
0.45
0.22
− 0.55
0.40
0.24 50
− 0.50
0.35
0.26
− 0.45
45 0.30
0.28
− 0.40
0.25
40
0 2 4 6 8 10 0 2 4 6 8 10 0 2 4 6 8 10 0 2 4 6 8 10
Number of stages Number of stages Number of stages Number of stages
GO-CBED Random SoftCBED
Figure 17: Causal discovery performance on nonlinear SCMs with Erdős-Rényi (ER) prior. GO-CBED
performs better or comparatively in terms of uncertainty reduction (R ), structural recovery (E-SHD), and
T;L
structural accuracy (F -score and AUPRC) compared to all baselines. Shaded regions indicate ±1 standard
1
error across 10 random seeds.
32

| Published | in  | Transactions | on Machine | Learning | Research | (09/2026) |     |     |     |     |     |
| --------- | --- | ------------ | ---------- | -------- | -------- | --------- | --- | --- | --- | --- | --- |
SF-Nonlinear
|      |      | (π ) ( ) |     |       |     |      |           |     |      |       |     |
| ---- | ---- | -------- | --- | ----- | --- | ---- | --------- | --- | ---- | ----- | --- |
|      | RT;L | z        |     | E-SHD | ( ) |      | F 1 Score | ( ) |      | AUPRC | ( ) |
|      |      | ↑        | 40  |       | ↓   |      |           | ↑   |      |       | ↑   |
| 0.12 |      |          |     |       |     | 0.75 |           |     |      |       |     |
| −    |      |          |     |       |     |      |           |     | 0.75 |       |     |
0.70
| 0.14 |     |     |     |     |     |      |     |     | 0.70 |     |     |
| ---- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
| −    |     |     |     |     |     | 0.65 |     |     |      |     |     |
35
| 0.16 |     |     |     |     |     | 0.60 |     |     | 0.65 |     |     |
| ---- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
−
0.55
| 0.18 |     |     |     |     |     |     |     |     | 0.60 |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
−
|     |     |     | 30  |     |     | 0.50 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
0.55
0.20
| −   |     |     |     |     |     | 0.45 |     |     |      |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
|     |     |     |     |     |     | 0.40 |     |     | 0.50 |     |     |
0.22
| −   |     |       | 25   |     |       |      |     |       |      |     |          |
| --- | --- | ----- | ---- | --- | ----- | ---- | --- | ----- | ---- | --- | -------- |
| 0   | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 10 |
Number of stages Number of stages Number of stages Number of stages
|     |     |     |     | GO-CBED |     | Random |     | SoftCBED |     |     |     |
| --- | --- | --- | --- | ------- | --- | ------ | --- | -------- | --- | --- | --- |
Figure 18: Causal discovery performance on nonlinear SCMs with Scale-free (SF) prior. GO-CBED performs
betterorcomparativelyintermsofuncertaintyreduction(R ),structuralrecovery(E-SHD),andstructural
T;L
accuracy (F -score and AUPRC) compared to all baselines. Shaded regions indicate ±1 standard error across
1
| 10 random | seeds. |     |     |     |     |     |     |     |     |     |     |
| --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
E.coli-Nonlinear
|      |      | (π ) ( ) |     | E-SHD | ( ) |      | F Score | ( ) |      | AUPRC | ( ) |
| ---- | ---- | -------- | --- | ----- | --- | ---- | ------- | --- | ---- | ----- | --- |
|      | RT;L | z ↑      |     |       | ↓   |      | 1       | ↑   |      |       | ↑   |
| 0.04 |      |          |     |       |     | 0.95 |         |     | 0.95 |       |     |
−
25
0.90
| 0.06 |     |     |     |     |     |      |     |     | 0.90 |     |     |
| ---- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
| −    |     |     |     |     |     | 0.85 |     |     |      |     |     |
20
0.85
| 0.08 |     |     |     |     |     | 0.80 |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
−
|     |     |     | 15  |     |     | 0.75 |     |     | 0.80 |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
0.10
−
0.70
|        |     |     | 10  |     |     |      |     |     | 0.75 |     |     |
| ------ | --- | --- | --- | --- | --- | ---- | --- | --- | ---- | --- | --- |
| − 0.12 |     |     |     |     |     | 0.65 |     |     |      |     |     |
0.70
0.60
5
| 0   | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 10 |
| --- | --- | ----- | ---- | --- | ----- | ---- | --- | ----- | ---- | --- | -------- |
Number of stages Number of stages Number of stages Number of stages
|     |     |     |     | GO-CBED |     | Random |     | SoftCBED |     |     |     |
| --- | --- | --- | --- | ------- | --- | ------ | --- | -------- | --- | --- | --- |
Figure 19: Causal discovery performance on nonlinear E. coli gene regulatory networks. GO-CBED performs
betterorcomparativelyintermsofuncertaintyreduction(R ),structuralrecovery(E-SHD),andstructural
T;L
accuracy (F -score and AUPRC) compared to all baselines. Shaded regions indicate ±1 standard error across
1
| 10 random | seeds. |     |     |     |     |     |     |     |     |     |     |
| --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
33

| Published | in  | Transactions |     | on Machine |     | Learning Research | (09/2026) |     |     |     |     |
| --------- | --- | ------------ | --- | ---------- | --- | ----------------- | --------- | --- | --- | --- | --- |
Yeast-Nonlinear
|        |      | (π ) ( ) |     |     | E-SHD | ( ) |     | F Score | ( ) | AUPRC | ( ) |
| ------ | ---- | -------- | --- | --- | ----- | --- | --- | ------- | --- | ----- | --- |
|        | RT;L | z ↑      |     |     |       | ↓   |     | 1       | ↑   |       | ↑   |
| − 0.02 |      |          |     |     |       |     | 1.0 |         |     |       |     |
16
1.00
| 0.04 |     |     |     | 14  |     |     |     |     |     |      |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
| −    |     |     |     |     |     |     | 0.9 |     |     |      |     |
|      |     |     |     | 12  |     |     |     |     |     | 0.95 |     |
0.06
| −   |     |     |     | 10  |     |     |     |     |     |      |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
|     |     |     |     |     |     |     | 0.8 |     |     | 0.90 |     |
8
− 0.08
|     |     |     |     | 6   |     |     |     |     |     | 0.85 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
0.7
| 0.10 |     |     |     | 4   |     |     |     |     |     |      |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- |
| −    |     |     |     |     |     |     |     |     |     | 0.80 |     |
|      |     |     |     | 2   |     |     | 0.6 |     |     |      |     |
− 0.12
| 0   | 2   | 4 6 | 8 10 | 0   | 2   | 4 6 8 | 10 0 | 2   | 4 6 8 10 | 0 2 | 4 6 8 10 |
| --- | --- | --- | ---- | --- | --- | ----- | ---- | --- | -------- | --- | -------- |
Number of stages Number of stages Number of stages Number of stages
|     |     |     |     |     |     | GO-CBED | Random |     | SoftCBED |     |     |
| --- | --- | --- | --- | --- | --- | ------- | ------ | --- | -------- | --- | --- |
Figure 20: Causal discovery performance on nonlinear Yeast gene regulatory networks. GO-CBED performs
betterorcomparativelyintermsofuncertaintyreduction(R ),structuralrecovery(E-SHD),andstructural
T;L
accuracy (F -score and AUPRC) compared to all baselines. Shaded regions represent ±1 standard error
1
| across | 10 random | seeds. |     |     |     |     |     |     |     |     |     |
| ------ | --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
D.4 Performance Comparison with Original Posterior Inference Methods
In the main paper, we establish a fair comparison among policies by evaluating them using their respectively
trained variational posteriors, thereby isolating the impact of policy optimization. However, a key advantage
of GO-CBED is its joint training of both the policy and posterior networks. Specifically, the posterior
networks trained in GO-CBED can themselves serve as a highly efficient inference tool, even independent of
the policy.
Here, we provide additional results in which each baseline method is evaluated using its original posterior
inference procedure, as proposed in its respective paper. Specifically, CAASL (Annadani et al., 2024) uses a
fixed pre-trained AVICI posterior (Lorch et al., 2022); DiffCBED (Tigas et al., 2023) and SoftCBED (Tigas
et al., 2022) rely on DAG-Bootstrap (Friedman et al., 2013; Hauser & Bühlmann, 2012) for linear SCMs
and DiBS (Lorch et al., 2021) for nonlinear SCMs. For brevity, we report E-SHD and F as representative
1
| structure- | and | edge-level | metrics. |     |     |     |     |     |     |     |     |
| ---------- | --- | ---------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
Figures 21 and 22 present results on synthetic and semi-synthetic SCMs with both linear and nonlinear
mechanisms. GO-CBED consistently outperforms baselines across both the E-SHD and F score metrics.
1
Interestingly,eventherandompolicy—whenpairedwithitsassociatedtrainedvariationalposteriors—achieves
competitive performance, highlighting the advantage variational posteriors bring to causal learning.
| D.5 | Distributional |     | Shift | in Observation |     | Noise |     |     |     |     |     |
| --- | -------------- | --- | ----- | -------------- | --- | ----- | --- | --- | --- | --- | --- |
We evaluate the robustness of GO-CBED’s policy and posterior networks under distributional shifts in
observation noise. At deployment, the noise variance σ2 is sampled from an inverse Gamma distribution,
i
σ2 ∼ InverseGamma(10,1), in contrast to the fixed variance (σ2 = 0.1) assumed during training. For
| i   |     |     |     |     |     |     |     |     | i   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
comparison, we include a random intervention policy baseline, paired with a posterior network trained
| specifically | on  | data with | the | shifted | noise | distribution. |     |     |     |     |     |
| ------------ | --- | --------- | --- | ------- | ----- | ------------- | --- | --- | --- | --- | --- |
We first focus on causal reasoning tasks, with ER and SF graph priors over 10-node networks. As shown in
Figure 23, GO-CBED consistently outperforms the random baseline, demonstrating the robustness of both
its policy and posterior networks in the presence of heteroskedastic noise. In the causal discovery setting
(Figure 24), GO-CBED maintains strong performance, demonstrating its reliability across multiple causal
| tasks and | noise | conditions. |     |     |     |     |     |     |     |     |     |
| --------- | ----- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
34

| Published | in     | Transactions | on Machine |          | Learning Research | (09/2026) |        |              |      |          |     |
| --------- | ------ | ------------ | ---------- | -------- | ----------------- | --------- | ------ | ------------ | ---- | -------- | --- |
|           |        |              | ER-Linear  |          |                   |           |        | ER-Nonlinear |      |          |     |
|           | E-SHD( | )            |            | F1Score( | )                 |           | E-SHD( | )            |      | F1Score( | )   |
|           |        | ↓            |            |          | ↑                 |           |        | ↓            |      |          | ↑   |
|           |        |              | 0.6        |          |                   | 80        |        |              | 0.50 |          |     |
| 300       |        |              |            |          |                   | 75        |        |              |      |          |     |
0.45
|     |     |     | 0.5 |     |     | 70  |     |     |      |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
| 250 |     |     |     |     |     |     |     |     | 0.40 |     |     |
|     |     |     | 0.4 |     |     | 65  |     |     |      |     |     |
| 200 |     |     |     |     |     |     |     |     | 0.35 |     |     |
60
|     |     |     | 0.3 |     |     |     |     |     | 0.30 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- |
| 150 |     |     |     |     |     | 5 5 |     |     |      |     |     |
|     |     |     | 0.2 |     |     | 5 0 |     |     | 0.25 |     |     |
| 100 |     |     |     |     |     | 45  |     |     | 0.20 |     |     |
|     |     |     | 0.1 |     |     |     |     |     | 0.15 |     |     |
0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 0 2 4 6 8 10
|     | NumberofStages |     |     | NumberofStages |     |     | NumberofStages |     |     | NumberofStages |     |
| --- | -------------- | --- | --- | -------------- | --- | --- | -------------- | --- | --- | -------------- | --- |
GO-CBED Random DiffCBED SoftCBED CAASL GO-CBED Random SoftCBED
|     |        |     | SF-Linear |          |     |     |        | SF-Nonlinear |     |          |     |
| --- | ------ | --- | --------- | -------- | --- | --- | ------ | ------------ | --- | -------- | --- |
|     | E-SHD( | )   |           | F1Score( | )   |     | E-SHD( | )            |     | F1Score( | )   |
|     |        | ↓   | 0.8       |          | ↑   |     |        | ↓            |     |          | ↑   |
300
|     |     |     | 0.7 |     |     | 60  |     |     | 0.7 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
55
| 250 |     |     | 0.6 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | 50  |     |     | 0.6 |     |     |
| 200 |     |     | 0.5 |     |     |     |     |     |     |     |     |
|     |     |     |     |     |     | 45  |     |     | 0.5 |     |     |
0.4
| 150 |     |     |     |     |     | 40  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | 0.3 |     |     |     |     |     | 0.4 |     |     |
| 100 |     |     |     |     |     | 35  |     |     |     |     |     |
0.2
|     |     |     |     |     |     | 30  |     |     | 0.3 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50  |     |     | 0.1 |     |     | 25  |     |     |     |     |     |
0 2 4 6 8 10 12 1415 0 2 4 6 8 10 12 1415 0 2 4 6 8 10 0 2 4 6 8 10
|     | NumberofStages |     |     | NumberofStages |     |     | NumberofStages |     |     | NumberofStages |     |
| --- | -------------- | --- | --- | -------------- | --- | --- | -------------- | --- | --- | -------------- | --- |
GO-CBED Random DiffCBED SoftCBED CAASL GO-CBED Random SoftCBED
Figure 21: Performance comparison on synthetic SCMs, with each method using its originally proposed
posterior inference approach. GO-CBED consistently outperforms all baselines across both linear and
nonlinear settings, demonstrating the advantage of jointly optimizing policy and posterior networks. Shaded
| regions | represent | ±1 standard | error         | across   | 10 random | seeds. |        |                  |     |          |     |
| ------- | --------- | ----------- | ------------- | -------- | --------- | ------ | ------ | ---------------- | --- | -------- | --- |
|         |           |             | E.coli-Linear |          |           |        |        | E.coli-Nonlinear |     |          |     |
|         | E-SHD(    | ↓ )         |               | F1Score( | ↑ )       |        | E-SHD( | ↓ )              |     | F1Score( | ↑ ) |
|         |           |             | 1.0           |          |           |        |        |                  | 1.0 |          |     |
| 120     |           |             |               |          |           | 60     |        |                  |     |          |     |
| 100     |           |             | 0.8           |          |           | 50     |        |                  | 0.8 |          |     |
80
|     |     |     | 0.6 |     |     | 40  |     |     | 0.6 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
60
|     |     |     | 0.4 |     |     | 30  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 40  |     |     |     |     |     |     |     |     | 0.4 |     |     |
20
0.2
| 20  |                |       |      |                |       | 10   |                |       | 0.2  |                |          |
| --- | -------------- | ----- | ---- | -------------- | ----- | ---- | -------------- | ----- | ---- | -------------- | -------- |
| 0   |                |       | 0.0  |                |       |      |                |       |      |                |          |
| 0   | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 10 |
|     | NumberofStages |       |      | NumberofStages |       |      | NumberofStages |       |      | NumberofStages |          |
GO-CBED Random DiffCBED SoftCBED CAASL GO-CBED Random SoftCBED
|     |        |     | Yeast-Linear |          |     |     |        | Yeast-Nonlinear |     |          |     |
| --- | ------ | --- | ------------ | -------- | --- | --- | ------ | --------------- | --- | -------- | --- |
|     | E-SHD( | ↓ ) |              | F1Score( | ↑ ) |     | E-SHD( | ↓ )             |     | F1Score( | ↑ ) |
|     |        |     | 1.0          |          |     |     |        |                 | 1.0 |          |     |
| 120 |        |     |              |          |     | 50  |        |                 |     |          |     |
| 100 |        |     | 0.8          |          |     |     |        |                 | 0.8 |          |     |
40
80
|     |     |     | 0.6 |     |     | 30  |     |     | 0.6 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
60
|     |     |     | 0.4 |     |     | 20  |     |     | 0.4 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
40
0.2
| 20  |     |     | 0.2 |     |     | 10  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
0
| 0   | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 | 10 0 | 2              | 4 6 8 10 |
| --- | -------------- | ----- | ---- | -------------- | ----- | ---- | -------------- | ----- | ---- | -------------- | -------- |
|     | NumberofStages |       |      | NumberofStages |       |      | NumberofStages |       |      | NumberofStages |          |
GO-CBED Random DiffCBED SoftCBED CAASL GO-CBED Random SoftCBED
Figure 22: Performance comparison on semi-synthetic gene regulatory (E. coli and Yeast) networks, with
each method using its originally proposed posterior inference approach. GO-CBED demonstrates strong
performance on causal tasks in biologically inspired settings. Shaded regions represent ±1 standard error
| across | 10 random | seeds. |     |     |     |     |     |     |     |     |     |
| ------ | --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
35

| Published | in Transactions |     | on Machine   | Learning | Research | (09/2026) |              |     |
| --------- | --------------- | --- | ------------ | -------- | -------- | --------- | ------------ | --- |
|           |                 |     | ER-Nonlinear |          |          |           | SF-Nonlinear |     |
6.6
−
4.0
−
|     | )   |     |     |     |     | 6.8 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | ↑   |     |     |     |     | −   |     |     |
() 4.5
−
z
π(
7.0
−
L;T 5.0
−
R
7.2
−
5.5
−
7.4
−
6.0
−
|     |     | 2   | 4      | 6         | 8 10 | 2   | 4      | 6 8 10    |
| --- | --- | --- | ------ | --------- | ---- | --- | ------ | --------- |
|     |     |     | Number | of Stages |      |     | Number | of Stages |
|     |     |     |        | GO-CBED-z |      |     | Random |           |
Figure 23: Evaluation of GO-CBED under a distributional shift in observation noise at deployment for
causal reasoning tasks. GO-CBED consistently outperforms the random baseline that uses posterior networks
trained under the shifted noise, demonstrating the robustness of its jointly optimized policy and posterior
networks.
| D.6 Prior | Mis-specification |     |     |     |     |     |     |     |
| --------- | ----------------- | --- | --- | --- | --- | --- | --- | --- |
To examine the effect of prior misspecification, we also conduct experiments on a d=10 system where the
prior assumes an Erdős–Rényi (ER) graph with expected number of edges equal to 2, while the ground-truth
graphs are generated from an ER model with expected number of edges equal to 1. As shown in Fig. 25, the
GO-CBED-z policy continues to outperform the baselines under this mismatch.
| D.7 Causal | Reasoning |     | with SERGIO | Simulator |     |     |     |     |
| ---------- | --------- | --- | ----------- | --------- | --- | --- | --- | --- |
To evaluate GO-CBED under biologically realistic conditions, we conducted experiments using the SERGIO
simulator (Dibaeinia & Sinha, 2020), which generates single-cell gene expression data through stochastic
| differential | equations | modeling | transcriptional |     | regulation. |     |     |     |
| ------------ | --------- | -------- | --------------- | --- | ----------- | --- | --- | --- |
We simulate Scale-Free gene regulatory networks with d=10 genes and expected
| Experimental |     | Setup. |     |     |     |     |     |     |
| ------------ | --- | ------ | --- | --- | --- | --- | --- | --- |
degree 2. SERGIO parameters are set as follows: basal production rates ∼ Uniform(1.0,3.0), interaction
strengths Uniform(1.0,5.0), Hill coefficient = 2.0, and decay rate = 0.8. The simulator incorporates
∼
both intrinsic biological stochasticity and technical noise from the 10x Chromium platform (outlier, library
size, and dropout effects). We evaluate on two causal queries: (1) z = {X ,X | do(X = 0)} and (2)
1 2 6
={X |do(X =0)}. For each query, policies are trained on data simulated from the above prior and
z ,X
| 4   | 9   | 5   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
evaluated on 10 independently sampled ground-truth SCMs. Each evaluation consists of T =10 sequential
| stages with | 10 interventional |     | samples | per stage. |     |     |     |     |
| ----------- | ----------------- | --- | ------- | ---------- | --- | --- | --- | --- |
Results. Figure 26 shows that GO-CBED-z outperforms both GO-CBED-G and random baselines. While
varianceishigherduetoSERGIO’srealisticstochasticdynamics,theconsistentadvantageacrossbothmetrics
demonstrates that goal-oriented policy remains effective under complex biological noise.
| D.8 Scalability |     | to 50-Node | Graphs |     |     |     |     |     |
| --------------- | --- | ---------- | ------ | --- | --- | --- | --- | --- |
To probe scalability beyond the sizes in the main text, we evaluate causal discovery on 50-node graphs with
linear mechanisms and a budget of T =20 interventional stages, on both Scale-free (SF) and Erdős–Rényi
36

| Published | in Transactions | on Machine | Learning Research | (09/2026) |           |     |
| --------- | --------------- | ---------- | ----------------- | --------- | --------- | --- |
|           |                 | ER-Linear  |                   |           | SF-Linear |     |
0.2
0.1
|     | −   |     |     | −   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
)
↑
()
|     | G 0.3 |     |     | 0.2 |     |     |
| --- | ----- | --- | --- | --- | --- | --- |
|     | −     |     |     | −   |     |     |
π(
L;T
|     | 0.4 |     |        | 0.3 |     |        |
| --- | --- | --- | ------ | --- | --- | ------ |
|     | R − |     |        | −   |     |        |
|     | 0   | 2 4 | 6 8 10 | 0   | 2 4 | 6 8 10 |
15.0
20
|     | )   |     |     | 12.5 |     |     |
| --- | --- | --- | --- | ---- | --- | --- |
↓
( 18
DHS-E
10.0
16
7.5
14
5.0
12
|     | 0   | 2 4 | 6 8 10 | 0   | 2 4 | 6 8 10 |
| --- | --- | --- | ------ | --- | --- | ------ |
0.9
0.7
)
↑
( 0.6
|     | erocS |     |     | 0.8 |     |     |
| --- | ----- | --- | --- | --- | --- | --- |
0.5
0.7
1
F
0.4
0.6
|     | 0   | 2 4    | 6 8 10    | 0   | 2 4    | 6 8 10    |
| --- | --- | ------ | --------- | --- | ------ | --------- |
|     |     | Number | of Stages |     | Number | of Stages |
|     |     |        | GO-CBED-G |     | Random |           |
Figure 24: Evaluation of GO-CBED under a distributional shift in observation noise at deployment for causal
discovery tasks. GO-CBED consistently outperforms the random baseline that is using posterior networks
trained under the shifted noise, demonstrating the robustness of its jointly optimized policy and posterior
networks.
37

| Published | in Transactions |     | on  | Machine | Learning | Research | (09/2026) |     |     |     |
| --------- | --------------- | --- | --- | ------- | -------- | -------- | --------- | --- | --- | --- |
3
−
3.5
)
|     |     | ↑ 5 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
() −
) ↓ 2.5
|     |     | z   |     |     |     |     | (DW |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
π(
L;TR
7
−
1.5
9
−
0.5
|     |     |        | 2   | 4              | 6 8      | 10               | 2   |                | 4 6      | 8 10     |
| --- | --- | ------ | --- | -------------- | -------- | ---------------- | --- | -------------- | -------- | -------- |
|     |     |        |     | NumberofStages |          |                  |     | NumberofStages |          |          |
|     |     |        |     | GO-CBED-z      |          | GO-CBED-G        |     |                | Random   |          |
|     |     | Figure | 25: | Effect         | of prior | misspecification |     | in the         | ER-graph | setting. |
SF-SERGIO
0.65
2.8
−
0.60
3.0
|     |     | −   |     |     |     |     | 0.55 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- |
)
↑
|     |     | ( − 3.2 |     |     |     |     | ) 0.50 |     |     |     |
| --- | --- | ------- | --- | --- | --- | --- | ------ | --- | --- | --- |
|     |     | )       |     |     |     |     | ↓      |     |     |     |
|     |     | z       |     |     |     |     | ( 0.45 |     |     |     |
|     |     | π( 3.4  |     |     |     |     | DW     |     |     |     |
−
|     |     | L;TR |     |     |     |     | 0.40 |     |     |     |
| --- | --- | ---- | --- | --- | --- | --- | ---- | --- | --- | --- |
3.6
|     |     | −     |     |     |     |     | 0.35 |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | ---- | --- | --- | --- |
|     |     | − 3.8 |     |     |     |     | 0.30 |     |     |     |
0.25
− 4.0
|     |     |     | 2   | 4      | 6 8       | 10        | 2   |        | 4 6    | 8 10   |
| --- | --- | --- | --- | ------ | --------- | --------- | --- | ------ | ------ | ------ |
|     |     |     |     | Number | of Stages |           |     | Number | of     | Stages |
|     |     |     |     |        | GO-CBED-z | GO-CBED-G |     |        | Random |        |
Figure 26: Performance comparison on Scale-Free graphs (d = 10, T = 10) with SERGIO simulated
mechanisms on causal reasoning tasks. GO-CBED-z outperforms baselines on both prior-omitted EIG lower
bound (left, higher is better) and Wasserstein distance (right, lower is better). Shaded regions: ±1 standard
| error over | 10 environments. |     |     |     |     |     |     |     |     |     |
| ---------- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(ER) priors (Table 5). On the sparser SF graphs, GO-CBED attains the best E-SHD, F , and AUPRC, and
1
is competitive on AUROC. On the denser ER graphs the structural metrics compress across all methods:
E-SHD and AUROC are close for CAASL, Random, and GO-CBED, while GO-CBED still leads on and
F
1
AUPRC. A thorough study at hundreds of nodes and in dense regimes is left to dedicated follow-up work.
Table 5: Causal discovery on 50-node graphs with linear mechanisms (T =20). Mean standard error; best
±
| per column | in bold. |        |     |     |           |     |       |       |     |               |
| ---------- | -------- | ------ | --- | --- | --------- | --- | ----- | ----- | --- | ------------- |
|            | Graph    | Method |     |     | E-SHD (↓) |     | F (↑) | AUROC |     | (↑) AUPRC (↑) |
1
|     |     | CAASL   |     | 227.60±4.25  |     | 0.291±0.035 |     | 0.933±0.005 |     | 0.596±0.019 |
| --- | --- | ------- | --- | ------------ | --- | ----------- | --- | ----------- | --- | ----------- |
|     | SF  | Random  |     | 201.09±4.65  |     | 0.668±0.022 |     | 0.795±0.016 |     | 0.693±0.017 |
|     |     | GO-CBED |     | 179.06±3.93  |     | 0.706±0.010 |     | 0.822±0.010 |     | 0.726±0.014 |
|     |     | CAASL   |     | 350.10±11.39 |     | 0.130±0.015 |     | 0.732±0.011 |     | 0.313±0.009 |
|     | ER  | Random  |     | 357.84±7.99  |     | 0.240±0.018 |     | 0.569±0.006 |     | 0.499±0.003 |
|     |     | GO-CBED |     | 351.10±11.24 |     | 0.247±0.024 |     | 0.571±0.008 |     | 0.537±0.006 |
38