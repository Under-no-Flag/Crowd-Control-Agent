EnvironmentalModellingandSoftware134(2020)104831
Contents lists available at ScienceDirect
Environmental Modelling and Software
journal homepage: http://www.elsevier.com/locate/envsoft
Assessing model equifinality for robust policy analysis in complex
socio-environmental systems
T.G. Williamsa,*, S.D. Guikemaa, D.G. Brownb, A. Agrawalc
aDepartment of Industrial and Operations Engineering, University of Michigan, Ann Arbor, MI, USA
bSchool of Environmental and Forest Sciences, University of Washington, Seattle, WA, USA
cSchool for Environment and Sustainability, University of Michigan, Ann Arbor, MI, USA
A R T I C L E I N F O A B S T R A C T
Keywords: Equifinality—a situation in which multiple plausible explanations exist for a single outcome—presents a chal-
Model calibration lenge for socio-environmental systems modeling. When equifinality is ignored in model calibration, subsequent
Equifinality policy analyses may mis-estimate the range of potential policy effects. In this paper, we present and demonstrate
Policy analysis an approach—called DMC-RPA—for generating a set of diverse model calibrations (DMC) to enable more robust
Evolutionary algorithm
policy analysis (RPA). The optimization-based approach maximizes diversity in the model parameters and/or
Pattern-oriented modeling
Agent-based modeling structural configurations to efficiently represent any equifinality in the model set. We demonstrate the approach
for an agent-based model that is used to compare resilience-enhancing strategies in a smallholder farming sys-
tem. Results over the set of diverse model calibrations demonstrate consistent policy effects, enabling stronger
conclusions than a single model analysis. Going forward, this approach can be applied in the development of
socio-environmental systems models to facilitate more robust policy analysis and inference.
Software availability information socio-environmental systems (SES) and the corresponding uncertainty
inherent in modeling them (Hornberger and Spear, 1981; Liu et al.,
Software name: DMC-RPA (version 1.1) 2007; Ligmann-Zielinska et al., 2014) means that there may exist mul-
Developer contact address: Tim Williams, tgw@umich.edu tiple plausible model configurations that reasonably fit observed out-
Year first available: 2020 comes (Axtell and Epstein, 1994; Oreskes et al., 1994; Beven, 2006).
Hardware required: No specific hardware This is known as ‘‘equifinality.’’ Under this condition, it is possible that a
Software required: Python 3 single model’s behavior does not represent the full range of plausible
License: GPL-3.0 outcomes, leading to biased policy recommendations. This can have
Availability: Fully available on open ABM (https://www.comses. large implications when adaptation actions are limited in their revers-
net/codebases/5c7710b4-f9c1-47cc-ad61-8734febdb2f0/releases/1.1 ibility or are costly to counteract, potentially locking systems into
.0/) maladaptive pathways (Lecl`ere et al., 2014).
Program language: Python However, the vast majority of SES modeling studies employ single,
Cost: free for non-commercial use ‘‘best-fit’’ models to conduct policy analysis (Parker et al., 2003; Huber
et al., 2018; Brown et al., 2013; O’Sullivan et al., 2016). To address
1. Introduction equifinality in the development of SES models and prioritize robust
policies for sustainable development therefore requires that two ques-
Process-based models are regularly used for ex-ante evaluation of tions be answered:
policy interventions (Verburg et al., 2016; Schulze et al., 2017; Krem-
mydas et al., 2018; Schmolke et al., 2010). However, model out- 1. Do multiple plausible structural and/or parameter representations
puts—and hence any policy recommendations derived from model exist for a given SES model? If so, how do they vary?
analysis—are dependent on both the chosen model structure and
parameterization (van Vliet et al., 2016). In particular, the complexity of
* Corresponding author.
E-mail addresses: tgw@umich.edu (T.G. Williams), sguikema@umich.edu (S.D. Guikema), danbro@uw.edu (D.G. Brown), arunagra@umich.edu (A. Agrawal).
https://doi.org/10.1016/j.envsoft.2020.104831
Accepted 6 August 2020
Availableonline30August2020
1364-8152/©2020ElsevierLtd.Allrightsreserved.

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
2. When applying a set of plausible models to new conditions (e.g., a model development cycle (Grimm and Railsback, 2005). The purpose of
policy analysis), do they lead to qualitatively consistent results? If model calibration is to improve a model’s fit to real-world conditions by
not, what can we learn from this? adjusting its parameter values and/or structural representations (van
Vliet et al., 2016; National Research Council, 2012). Typically, this in-
To attend to these questions, we present an optimization-based volves finding the single, ‘‘best-fit’’ model to utilize for subsequent
approach for identifying equifinal models and exploring their implica- analysis. Proponents of the equifinality thesis argue that the possibility
tions for policy analysis. We name the approach DMC-RPA: Diverse for multiple acceptable models should not be rejected and the model
Model Calibration for Robust Policy Analysis. First, we systematically calibration process should instead constitute ‘‘a mapping of the land-
identify multiple parameter sets and/or model structural characteristics scape into a space of feasible models’’ (Beven, 2006).
that each match calibration data within a specified level of fitness, yet There exist various approaches for model calibration and analysis
are as diverse as possible (DMC) (Brill et al., 1982; Zechman and Ran- that either explicitly or implicitly acknowledge equifinality. Table 1
jithan, 2004). Next, we conduct a policy analysis and explore the con- gives a non-exhaustive overview. Approaches explicitly dealing with
sistency of policy effects over the equifinal model set (RPA). There are equifinality have been most extensively discussed and developed in the
two main contributions in this approach. First, by explicitly maximizing field of hydrology (e.g. (Beven and Freer, 2001; Blazkova and Beven,
diversity within the model set, our approach enables an efficient rep- 2009; Smith et al., 2008; Efstratiadis and Koutsoyiannis, 2010; Yen
resentation of equifinality in a small number of models. This assists in et al., 2014; Vrugt et al., 2008),). In these contexts, the objective of
the communication and understanding of equifinal models, as well as allowing for multiple model configurations is typically to produce a
reduces the computational complexity of subsequent model experi- wider uncertainty band on model predictions that is more likely to
mentation. Second, we focus on the implications of equifinality for contain the true value. In contrast, acknowledgement of equifinality is
policy analysis, which allows for more robust policy assessments and surprisingly absent in process-based model evaluations of policy impacts
inference in SES modeling. in SES. This literature could therefore benefit from an approach that
We demonstrate our approach using a case study, in which an agent- builds from frequently used methods in SES modeling to (1) identify
based model (ABM) is used to compare strategies for enhancing climate equifinality and (2) explore its implications for policy analysis.
resilience of smallholder farmers in an Ethiopian context. We measure
climate resilience with respect to the effect of drought on household 3. Approach: Diverse Model Calibration for Robust Policy
food security and examine which of two policy interventions provides analysis (DMC-RPA)
the greatest resilience-enhancing benefit. Using the DMC-RPA approach,
we identify a set of plausible, diverse model configurations and explore 3.1. Overview
the implications for policy recommendations. We seek to examine what
identifying equifinal models can mean for inferences drawn throughout We propose an approach for incorporating equifinality into the
the modeling process, and what implications it might have for model- model development cycle to enable more robust policy analysis in socio-
based policy studies. environmental systems (Fig. 1; Fig. 2). The approach consists of two
steps, which together we refer to as DMC-RPA: Diverse Model Calibra-
2. Background: Equifinality in socio-environmental systems tion for Robust Policy Analysis. First, an optimization-based model
models calibration procedure seeks to identify the maximally diverse set of
model configurations that can explain the observed data (diverse model
Equifinality describes a situation in which a given set of observed calibration; DMC). Second, this small set of maximally different models
patterns or outcomes can be produced by multiple distinct explanations is applied to a policy analysis (robust policy analysis; RPA). If policy
(Beven and Freer, 2001). This is equivalent to the terms ‘‘non- recommendations are qualitatively different over the set of diverse,
identifiability,’’ ‘‘nonuniqueness,’’ ‘‘multi-realizability,’’ and the plausible model configurations, this is evidence to suggest that these
‘‘parameter identification problem,’’ in which multiple parameteriza- policies may not be robust in reality or that further information is
tions or generative process descriptions are observationally equivalent needed to reduce equifinality. Conversely, if results are consistent, this
(Oreskes et al., 1994; Conte and Paolucci, 2014; Walter, 2014; Guil- provides strength to any model-driven inferences and policy recom-
laume et al., 2019). A particularly strong case of equifinality is known as mendations beyond a best-fit model analysis. In either case, our
structural nonidentifiability, which is most easily imagined in the case of approach enables a more robust policy analysis.1
a fully parametric equation-based model: if the model has more free The motivation underlying our approach is that, given the
parameters than the number of data points used to calibrate it, an complexity of SES and the paucity of empirical data in many situations,
infinite number of observationally equivalent parameterizations may we cannot claim to have all potentially relevant data for model cali-
exist (Schmidt et al., 2020). bration—i.e., there are inherently objectives that are unmeasured in the
Equifinality is relevant to SES modeling. Many SES models are highly calibration process. Thus, it is not instructive to focus only on the single,
complicated (Sun et al., 2016; Lee et al., 2015); that is, they contain a ‘‘optimal’’ calibration to this imperfect set of data. Rather, it is more
large number of parameters and structural assumptions. In many cases, useful to generate a number of calibrated solutions that each ‘‘perform
there is limited knowledge of the processes driving the modeled system well with respect to modeled issues, and are significantly different with
(Ligmann-Zielinska et al., 2014), as well as limited empirical data respect to the decisions they specify’’ (Brill et al., 1982). These diverse
against which to compare model outputs (Augusiak et al., 2014). Given solutions may consequently behave considerably differently under
this potential mismatch between the dimensionality of the model and conditions not modeled in the calibration process, such as a policy
the data, multiple structures and/or parameterizations may exist that analysis.
generate outputs consistent with the data. In other words, ‘‘the mapping
from micro-rules to macro-structures may be many-to-one’’ (Axtell and
Epstein, 1994). Due to stochasticity, feedbacks, and the non-analytical
1 We note the distinction in the use of the word ‘‘robust’’ between our
nature (i.e., no fixed, structural form) of many SES models (Windrum
approach and Robust Decision Making (RDM); in RDM, a robust policy is one
et al., 2007), such equifinality may be difficult to identify. Yet, due to
that is beneficial over a wide range of uncertain exogenous conditions (e.g.,
this very nature, SES models can exhibit high degrees of path depen-
input data, future trajectories) (Kasprzyk et al., 2013), whereas we refer to a
dence and non-linear dynamics, which may lead to significant implica- robust policy as one that is beneficial over a range of equifinal model configu-
tions if the potential for equifinality is not acknowledged. rations. The more general phrase robust policy analysis (RPA) refers to our
Equifinality is most pertinent to the calibration stage in the iterative overall approach, whether the policy itself is robust or not.
2

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Table 1
Other approaches relevant to assessing equifinality in process-based modeling.
Name Stage in Description Relation to equifinality
modeling
cycle
Pattern-oriented Calibration Identify the model configurations that can simultaneously produce Multiple model configurations may generate the patterns or be
modeling (POM) several desirable ‘‘patterns’’ that are consistent with reality behavioral, thus allowing for equifinality.
(Wiegand et al., 2003; Grimm et al., 2005). POM is similar to the
‘‘limits of acceptability’’ approach (Beven, 2006), which seeks to
find ‘‘behavioral’’ models that provide predictions within specified
limits.
Bayesian model Calibration Use Markov chain Monte Carlo (MCMC) simulation to derive By probabilistically representing parameter values and/or
calibration distributional estimates of model parameters and/or structures. structures (which may be multimodal), Bayesian methods
Each potential model configuration is assessed using a measure of explicitly allow for equifinality. In some cases, Bayesian model
‘‘likelihood,’’ which may represent a true likelihood function averaging (BMA) is used to aggregate over multiple models and
(i.e., P(Dobs |φ)where Dobs denotes observed data and φ is a model produce a single distribution of estimates, where each model is
calibration) (Hartig et al., 2011; Vrugt, 2016) or an informal weighted by its likelihood (Touhidul Mustafa et al., 2020; Ajami
likelihood measure (Beven and Freer, 2001). et al., 2007).
Robust Decision Analysis Evaluate policy alternatives on their ability to succeed over a wide RDM incorporates model-level uncertainty into the policy
Making (RDM) range of deeply uncertain conditions (Lempert, 2003), as well as analysis. However, this uncertainty is not restricted to that which
identify the sets of conditions under which policies may fail produces results consistent with available data. Thus, it does not
(see ‘‘scenario discovery’’ (Bryant and Lempert, 2010) and ‘‘robust explicitly incorporate equifinality.
regions’’ (Lempert, 2002)).
Sensitivity analysis Analysis Describe and explain the factors contributing to the variability in Sensitivity analysis approaches the problem of model-level
model outputs (Abreu and Ralha, 2018; Ligmann-Zielinska et al., uncertainty from the perspective of a single model and explores the
2014; Lee et al., 2015). Part of uncertainty quantification sensitivity around this single point. It also does not consider the
(National Research Council, 2012). extent to which model-level uncertainties contribute to outcomes
that are consistent with available empirical data. As such,
sensitivity analysis does not address equifinality in models
directly.
Model Post-analysis Compare common scenarios over a range of independently This incorporates a large amount of model uncertainty and even
intercomparison developed models (Robinson et al., 2014; Duan et al., 2019). See allows for comparison of different model types (e.g., simulation,
also model ‘‘docking’’ (Axtell et al., 1996). economic optimization), thus directly allowing for equifinality.
By focusing on a small number of diverse, plausible solutions, this algorithm to generate alternatives) (Zechman and Ranjithan, 2004),
approach efficiently encompasses any equifinality, enabling each cali- which is an extension of a conventional genetic algorithm (GA).3 Using
bration to be individually examined and reducing the computational this approach, we are solving a multimodal, multiobjective optimization
burden of subsequent policy experiments. This kind of approach—with problem (Efstratiadis and Koutsoyiannis, 2010; Singh and Deb, 2006) in
an explicit focus on solution diversity—was first proposed as a method which the uncertain model parameters and/or structures constitute the
for generating a set of diverse decision options in the context of land use decision variables. The objective function has two components, the first
planning (Brill et al., 1982) and has since been applied as a decision representing the degree to which a model’s outputs match empirical
support tool in other areas (DeCarolis et al., 2017; Ligmann-Zielinska data and the second representing the degree to which a model’s
et al., 2008; Harrison et al., 2001). In this paper, we extend this work to configuration is different from other candidate models. For ABMs of SES,
the context of model calibration and its implications for policy analysis. which are stochastic and can exhibit nonlinear dynamics, evolutionary
We note that the approach, as presented in this paper, focuses on approaches are a useful heuristic method for searching parameter spaces
ABMs, but is also applicable to any process-driven model that requires (Reed et al., 2013; Thiele et al., 2014), so are appropriate in this context.
calibration (e.g., cellular automata, partial or general equilibrium Our operational definitions for various terms are given in Table 2.
models, system dynamic models, or other simulation-based biophysical
models). We also note that the DMC-RPA approach focuses only on 3.2.1. Optimization procedure: Genetic algorithm
model calibration and application. It does not attend to other stages of In an extension to a regular GA, which consists of a single population
the model development cycle, such as model validation. Rather, our of individuals, the EAGA consists of multiple subpopulations (SPs) of
approach simply suggests that the modeling process be modified to individuals (i.e., potential model configurations) that coexist in the de-
allow for the possibility of multiple plausible model configurations cision space (Algorithm 1). Each SP is analogous to the population of
through the model analysis stage (Fig. 2). The equifinal calibrated individuals in a regular GA, but each individual evolves to both increase
models could go through a further validation refinement before being its fitness to the empirical data (i.e., reduce the ‘‘loss’’ in Equation (1),
applied to assess policy; we discuss this in section 6. below) and increase its difference from the models in the other SPs
(Equation (4), below). Evolution and genetic selection occur within each
SP (i.e., there is no genetic spillover between SPs) and utilize standard
3.2. Diverse Model Calibration (DMC)
GA evolution procedures.
We implemented the DMC approach in Python 3. Pseudocode is
given in Online Appendix B and the code for the case study application is
hosted on comses.net.2 3 GAs are a form of optimization inspired by Darwin’s theory of evolution. A
Our approach for diverse model calibration uses EAGA (evolutionary population of ‘‘individuals’’ is evolved toward better solutions. Each individual
is characterized by a vector of parameters (i.e., their genes). Selection and
reproduction occur within the population and are mediated by each in-
2 https://www.comses.net/codebases/5c7710b4-f9c1-47cc-ad61-8734febdb dividual’s ‘‘fitness,’’ which in this case represents the degree to which an in-
2f0/releases/1.1.0/ dividual’s output matches calibration data.
3

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. 1. Our approach identifies a set of models that each similarly match the calibration data, yet are as different from each other as possible with respect to the
parameters and/or structures that they specify. As a result, the models may produce qualitatively different behavior when applied to new conditions (e.g., in a
policy analysis).
Table 2
Operational definitions and symbols for the DMC.
Term Symbol Definition
Model – A process-based representation of a socio-
environmental system (e.g., an ABM)
Structure – A process-based abstraction of reality within a
model
Parameter – A continuous or discrete value representing a level
or state within a modeled structure
Configuration S The set of structures and/or parameters that make
up a model
Pattern r A qualitative or quantitative stylization of reality
Individual k A single model within the genetic algorithm
(/solution)
Population p A set of individuals
Loss L A measure of the discrepancy between a model-
generated and empirical pattern
Hyperparameter – A value or setting for the genetic algorithm
SP (e.g., up to 20% larger). The feasibility of solutions affects the se-
lection of ‘‘parents’’ in the EAGA; the binary tournament selection
process selects individuals to act as parents by randomly pairing two
Fig. 2. DMC-RPA in the model development cycle, adapted from (Grimm and individuals and selecting one of these to pass on its genetic material
Railsback, 2005; Latombe et al., 2011; Schmolke et al., 2010). A set of diverse using the following heuristic: if both potential parents are feasible, select
model calibrations are identified and then used to conduct a policy analysis. the more diverse of the two (i.e., higher Dq,k in Equation (4) below); if
only one potential parent is feasible, select this one; and if both potential
parents are infeasible, select the one with the better fitness (Equation (1)
One SP is defined a priori as the master SP. The master SP seeks to below).
find the globally optimal solution and each individual in the master SP
Algorithm 1. DMC procedure, adapted from Zechman and Ranjithan
evolves solely based on fitness (i.e., diversity is not important). Solutions
(2004)
in other SPs are considered feasible when their fitness, given by Equation
(1) below, lies within some tolerance of the best solution in the master
4

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
3.2.2. Decision variables: Uncertain parameters and structures
Table 3
Each continuous uncertain model parameter is defined within some
Potential discrepancy measures for different fitting pattern types.
specified bounds (i.e., constraints) and potential process descriptions
and categorical parameters are represented using categorical decision Pattern type Discrepancy measure
variables. In this sense, uncertain structural characteristics are treated Model Data
no differently than model-level parameters, with the specification of Binary Binary I(model==data)where I is an indicator function
both falling under the general term ‘‘configuration.’’ categorical categorical I(model==data)where I is an indicator function
Specifically, each candidate model k is characterized by a set of S
numeric Numeric (model(cid:0) data)2
c e o ac n h fi g n u o r r a m ti a o l n iz e e l d e m to e n th ts e ( [ x 0 k ,1 = ] x u 1 n , i … t i , n x t S e ) r , v w al h . i c In h f t o h r e t c h a e s s e e o ca f l a c u c l a a t t e io g n o s r i a c r a e l histogram histogram ∑ ∫ B b=1 (modelb (cid:0) datab )2 where b are the histogram bins
configuration element, it can be assumed that all categories are equi- distribution distribution (cid:0) ∞ ∞ (Fmodel (y)(cid:0) Fdata (y))2dy where F()is the
cumulative distribution function
distant from each other by specifying a single distance (e.g., 1) for ∫
models that are different with respect to this element. distribution Numeric CRPS= (cid:0) ∞ ∞ (Fmodel (y)(cid:0) I(y(cid:0) data≥0))2dy where
CRPS represents the cumulative ranked probability
score
3.2.3. Objectives: Matching patterns and increasing disparity
The first objective is to minimize the discrepancy between a set of relational relational (β model (cid:0) β data )2 where β is some relation between two
quantities, such as a regression coefficient or
model-generated and empirically-observed patterns. As such, our correlation
approach is a form of pattern-oriented modeling. For each individual k, Spatial Spatial sim(model,data)where sim()is some measure of
discrepancies are weighted and combined over the R patterns to give a similarity between two mapped distributions or
single measure of fit: features
∑R (cid:0) )
L k = weight r*discrepancy model k,r ,data r (1) Different weighting schemes or distance calculations may be chosen,
r=1
if desired. Finally, for each model k in SP q, the second component of the
The discrepancy measure (or ‘‘loss,’’ L) is an informal measure of objective function, Dq,k, is then evaluated as the distance to the closest SP
likelihood (Hartig et al., 2011; Smith et al., 2008) similar to those used centroid:
in other studies (Calvez and Hutzler, 2006; Stonedahl and Wilensky,
2010; Chica et al., 2017). The discrepancy measure could take a number
Dq,k=mind
q,k→p (4)
p:p∕=q
of forms, depending on the type of pattern to be fit (Table 3).
The second objective is a measure of difference between a given
3.2.4. Selecting models
model configuration and the other candidate models, which is measured
Given the stochasticity in both the model and the GA, the objectives
as a distance in the configuration space. Because the goal is to evolve
(Equations (1) and (4)) are likely to be non-monotonic and will fluctuate
increasingly disparate SPs, this difference is calculated between each
as each SP evolves. To assess convergence, the modeler can visually
individual k in SP q and the centroid of each of the other SPs (SPp (p∕=q)).
assess the two components of the objective function and discern whether
The centroid of the pth SP (Cp) is calculated as a fitness-weighted
they have stabilized. Because the DMC evolution is likely highly influ-
average over its individuals’ configuration elements (i.e., parameters
enced by the dynamics of the particular socio-environmental model, we
and/or structures):
do not present a quantitative measure for assessing its convergence.
1 ∑K Once convergence has been reached, a single solution is chosen from
C p = K weight k*x p,k (2) each SP (not including the master SP). To prioritize diversity among the
k=1 selected models, select the most diverse feasible solution within each SP.
where the best-fitting individual in each SP receives a weight of one, the
3.2.5. Selecting DMC hyperparameters
worst-fitting individual receives a weight of zero, and there is a linear
The DMC procedure contains several hyperparameters that need to
scaling in between based on fitness.
The distance, d, between model k in SP q and SPp ’s centroid is b
in
e
c
s
r
p
ea
e
s
c
e
ifi
d
e
,
d
th
b
e
y
w
th
e
e
ll -
m
fi
o
tt
d
in
e
g
le r
r
.
e g
F
i
o
o
r
n
e
s
x
o
a
f
m
t
p
h
l
e
e ,
p
a
a
s
r a
th
m
e
e
n
te
u
r
m
s
b
p
e
a
r
c e
o f
w
S
i
P
ll
s
b
(N
ec
S
o
P)
m
i
e
s
calculated as the sum of the absolute differences (Manhattan distance) in
more crowded and, in turn, the solutions less diverse. There is hence a
the normalized configuration space:
tradeoff, whereby if NSP is too low, plausible regions of the parameter
d q,k→p = ∑S weight s* ⃒ ⃒x q,k,s (cid:0) C p,s ⃒ ⃒ (3) s th p e a i c r e d m iv a e y rs n it o y t a b n e d d b i e s g c i o n v t e o r e c d o , l l a a n p d se i o f n N t S o P p i s o f t o e o a c h h i g o h th , e t r h . e A s p o p l l u i t c i a o t n io s n l s o s o e f
s=1
5

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
this approach should therefore explore the effect of varying NSP on the employment (Fig. 3). Agents are heterogeneous with respect to their
solutions reached by the DMC procedure. Alternatively, practical con- household size, land holding, and risk aversion. Additionally, each agent
siderations may drive the choice of NSP. For example, if the individual has preference for either maximizing wealth or leisure. Livestock are
models are to be presented to decision makers or if subsequent policy- grazed on a combination of on-farm crop residues and a communal
related computational requirements are high, the number has to be rangeland system, which each provide amounts of fodder that vary over
manageable. The example presented in the original description of the time based on both climate and endogenously-driven rangeland de-
EAGA included four SPs (Zechman and Ranjithan, 2004). Other hyper- mand. The availability of wage-based employment is exogenous and
parameters such as the number of generations and the population size does not vary over time. Climate affects the following model compo-
within each SP will also affect the solutions reached. Again, the effect of nents: crop yields, which are calculated at an agent-level on an annual
these values on the results should be assessed to encourage appropriate basis; rangeland dynamics, which is simulated at the regional level on an
choices. We present an example assessment of hyperparameter values annual basis; and crop prices, which vary each month at the regional
for our case study application in Appendix A. level, but are exogenous to the modeled system.
At the beginning of each year, agents make decisions about how to
3.3. Robust Policy Analysis (RPA) manage their farmland (fertilizer application, planting date), whether to
buy/sell livestock from their herd, and how much labor to allocate to
Following the identification of a diverse set of model calibrations, the non-farm wage-based employment. These options are represented as a
second step is to assess the implications for system behavior under policy finite set of livelihood options. A single crop type (maize) is modeled.
intervention. This simply involves conducting the same policy assess- These start-of-year decisions are made under a degree of uncertainty
ment for each selected model. There are two general possible classes of about the future climate and market conditions. Agent-level beliefs
outcome: (1) if results are consistent over the set of models, we can have about these conditions are formed from their previous experiences as
greater confidence in any policy recommendations; and (2) if results are well as interaction with neighboring agents. Following these decisions,
qualitatively different between the selected models, our approach has crop yields are calculated and monthly wage employment allocations
exposed sensitivities that may have been missed in an analysis using a are made. Crop yields are influenced by both agent decisions and the
single, best-fit model. In this case, the equifinal models can be explored exogenous climate, and wage employment allocations depend on the
to suggest the potential socio-environmental conditions or mechanisms regional demand for labor (Fig. 3).
that may give rise to the success or failure of a policy intervention, or At each month throughout the year, agents attempt to satisfy their
additional data can be included to attempt to restrict equifinality (see food and cash consumption requirements through their own crop pro-
the discussion in section 6). In either case, we achieve a more robust duction, food stores, and cash holdings. Agents can buy and sell crops
policy analysis. from the market each month as well as sell livestock as a coping measure
to smooth cash and food consumption. Each month that an agent cannot
4. Case study description: Smallholder climate resilience satisfy their food requirements they are classified as ‘‘food insecure.’’
The primary output of the model is this binary, monthly, household-
Using an ABM of smallholder farmer resilience, we apply the DMC- level representation of food security, which emerges as a result of in-
RPA approach to generate a diverse set of models and explore whether teractions between the different modeled components of the agricultural
these lead to policy-related assessments that are qualitatively consistent. system.
We give a brief overview of the ABM here. An ODD +D protocol (Müller
et al., 2013) is provided in Online Appendix A and in Williams et al. 4.2. Calibrating diverse models
(2020).
4.2.1. Uncertain model characteristics
4.1. ABM description The ABM contains a variety of uncertain parameters and structures
(Table 4). Although the differences in alternative model structures are
Smallholder agricultural systems are highly vulnerable to climatic relatively minor, they are sufficient to demonstrate how the DMC pro-
variability (Vermeulen et al., 2012). It is therefore important to identify cedure works to evaluate potential model structures. Other applications
ways through which their climate resilience can be supported (Hansen could integrate DMC more thoroughly into model structure develop-
et al., 2019). They also exhibit key properties of complex adaptive sys- ment, in addition to identifying model parameter values.
tems (de Vos et al., 2019); smallholder populations are highly hetero- Critically, what Table 4 demonstrates is that uncertain model
geneous in their attributes and access to capital, and household-level structural representations—although fundamentally different from pa-
mechanisms to cope with shocks (e.g., selling of livestock or assets) can rameters in how they affect the ABM—are treated no differently by the
lead to path dependencies and poverty traps (Haider et al., 2018). DMC approach, and are simply coded as binary or categorical switches.
Additionally, interactions between smallholder households and agro- For example, we allow the possibility for two alternative decision-
ecosystems can give rise to dynamically evolving system trajectories making representations: expected utility maximization and satisficing
(Giller et al., 2011; Tittonell, 2014). Thus, agent-based modeling is an (exp util DM in Table 4). In doing so, we apply our approach to contrast
appropriate tool through which to assess these resilience dynamics alternative theories (Grimm et al., 2005). Under expected utility maxi-
(Bitterman and Bennett, 2018; Schlüter et al., 2019a). mization, each agent chooses the livelihood option each year that
The purpose of the ABM is to provide temporal and distributional maximizes either their wealth or their leisure time, depending on their
assessments of smallholder drought vulnerability and the potential preference. Under satisficing, all agents have two levels of hierarchical
household- and community-level effects of selected resilience-enhancing objectives (Kaufman, 1990): (1) to choose the option that leads to the
strategies. The ABM is designed to represent an Ethiopian smallholder lowest food insecurity; and (2) to choose the option that maximizes
mixed crop-livestock farming system. It draws from several sources of expected wealth or leisure time, depending on their preference. The
empirical data to represent the conditions of Amhara in the Ethiopian second-level objective only activates if multiple options tie with respect
highlands. However, the model is not intended to produce policy rec- to the first objective. These two alternatives represent different func-
ommendations for a specific location; rather, it serves as an experi- tional representations in the ABM, yet their reduction to a binary switch
mental platform to evaluate the potential effects of resilience-enhancing is more an issue of model design than a qualitative difference in the DMC
strategies in smallholder systems more generally. procedure.
Each agent represents a single smallholder household. The modeled
livelihood activities include farming, livestock rearing, and wage-based
6

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. 3. Schematic overview of the smallholder resilience ABM. Light grey circles represent processes through which a household directly or indirectly interacts with
other households. Objects outside the large box are exogenous.
4.2.2. Patterns one is added to the total loss for each qualitative pattern that the model
Using data from the 2015 World Bank’s Living Standards Measure- does not generate. Thus, the overall loss is bounded between zero and
ment Study (LSMS), we identified eight emergent outcomes (i.e., pat- eight.
terns) that we wish the model to match. To generate these patterns, the
ABM was run from 2003 to 2015 and outputs from the final year of the 4.2.3. Genetic algorithm
simulation were compared against the calibration data, which represent We conducted an experiment with four SPs (five total, including the
the empirical conditions in Amhara in 2015. master), each comprised of 30 individuals, run for 300 generations
Five of the patterns represent agent livelihood characteristics. We (Table 5). We chose to present the results for four SPs in this article for
represent these using histograms, thus combining information from the visual clarity, but we also experimented with alternative numbers of SPs
household level into a regional pattern. These distributions include: non- and population sizes: see Appendix A. To select models, we selected the
farm labor allocation, agricultural labor allocation (farming and live- feasible individual from each SP that is most distant from any other SP’s
stock), months of food insecurity, subsistence fraction (i.e., percent of centroid.
production consumed), and large livestock holdings. Although the ABM is stochastic, for the calibration we ran a single
In addition to these distributions, we include three binary indicators simulation replication for each model configuration and calculated the
representing desirable qualitative model-level characteristics. The first loss from this single set of outputs. We found the variability in model
specifies that at least 70% of the agents choose to farm their land on outputs to be much larger between model configurations than within each
average. This indicator is included to encourage the generation of model configuration, so opted for this approach due to computational
models in which farming is the dominant livelihood activity, which is feasibility.
consistent with empirical data for the modeled region (CSA, 2017).4 The To assess the sensitivity of each parameterization, we conducted a
second indicator specifies that the grass biomass in the communal ran- local sensitivity analysis. We systematically perturbed each parameter
geland does not decrease to zero at any time to discourage unrealistic from its calibrated value and assessed the effect on the fit to the
rangeland dynamics. The third indicator specifies that no agent should empirical data (see Appendix E).
ever have more than 80 head of livestock, which further encourages
livestock holdings to be consistent with the empirical LSMS data.
4.3. Policy analysis
To measure the discrepancy between the model outputs and the
histograms, we convert each histogram into its empirical cumulative
The objective of the case study is to examine which of two resilience-
distribution function (ECDF) and calculate the average squared differ-
enhancing strategies provides the greatest benefit to climate resilience in
ence between each ABM-generated and empirical ECDF step. This rep-
resents a discretized version of the ‘‘distribution-distribution’’ pattern the smallholder agricultural system. The strategies include the provision
of seasonal climate forecasts and a 20% increase in the availability of
type in Table 3. We chose this as it bounds the maximum possible loss for
non-farm employment opportunities. These are not necessarily explicit
each distributional pattern between zero and one, meaning that each
policies at a government or institutional level, but represent potential
distribution exerts comparable influence on the total loss. We weight all
policy-relevant interventions to the system (Federal Democratic Re-
distributions equally, as each distribution was chosen to represent a
public of Ethiopia, 2019). The climate forecasts give the agents infor-
relevant, independent livelihood characteristic. An additional value of
mation at the start of each year about the upcoming climate conditions.
This information is not perfect, but enables the agents to make
better-informed agricultural decisions (e.g., shifting their planting date
4 We note that the LSMS reports higher farming percentages than this (89% in or choosing to not apply fertilizer to their fields), potentially increasing
Amhara in 2015 (CSA, 2017)). We use a more permissive value because we do their climate resilience. Increased job availability, in contrast, provides
not model land rental dynamics, which is a common practice in the modeled an opportunity for agents to diversify their livelihoods and can act as an
region but would unnecessarily complicate the model. important source of income for agents that do not otherwise have access
7

T.G. Williams et al.                                                                                                                                                                     E  n  v i r o  n  m  e  n  t a  l M   o  d  e l l i n  g  a  n  d   S  o f t w   a  r e  134(2020)104831
Table 4
Uncertain parameters and structures in the ABM. All continuous parameters were initialized uniformly over the specified ranges, which were defined as conservative
bounds of expected realistic values.
| Name  | Unit  | Range  | Description  |     |     |     |     |
| ----- | ----- | ------ | ------------ | --- | --- | --- | --- |
Structures
exputilDM   –  {F,T} Agents make decisions to maximize expected utility (T) or using a satisficing process (F)
laborhiring   –  {F,T} Ability for agents to hire others to work on their own fields
–  {all,leisure} The agents that experience limited non-farm job availability (all=all agents, leisure =leisure-maximizing agents only)
jobmktparticipants
Continuous parameters
minsust   %  20,70   Sustenance deficit threshold for ‘‘severe’’ food insecurity
| riskaversionmult   | –   | 1,1000   | Multiplier on risk aversion coefficient  |     |     |     |     |
| ------------------ | --- | -------- | ---------------------------------------- | --- | --- | --- | --- |
|                    | –   | 0,1      |                                          |     |     |     |     |
| fracincomemax      |     |          | Fraction of income-maximizing agents     |     |     |     |     |
0,5
| jobavailability    | hours/month  |               | Non-farm wage labor job availability per agent         |     |     |     |     |
| ------------------ | ------------ | ------------- | ------------------------------------------------------ | --- | --- | --- | --- |
|                    | Birr/day a   | 8,100         |                                                        |     |     |     |     |
| laborwage          |              |               | Non-farm labor wage per day                            |     |     |     |     |
| percaplabor        | hours/day    | 5,13          | Total labor availability per adult equivalent          |     |     |     |     |
| farmlabormag       | –            | 100,1600      | Multiplier on farm labor requirements                  |     |     |     |     |
| lsperheadherding   | hours/head   | 0,50          | Monthly livestock labor requirement                    |     |     |     |     |
| plantingfraction   | Fraction     | 0.5,1         | Fraction of land that can be planted                   |     |     |     |     |
| grassregen         | –            | 1,5           | Rangeland grass regeneration rate                      |     |     |     |     |
| rf intercept       | –            | (cid:0) 1,1   | Rainfall effect on rangeland grass with zero rainfall  |     |     |     |     |
|                    | –            | 0.001,0.004   |                                                        |     |     |     |     |
| rf slope           |              |               | Sensitivity of rangeland grass to rainfall             |     |     |     |     |
|                    | –            | 0.2,0.5       |                                                        |     |     |     |     |
| lsmaxgrowth        |              |               | Maximum livestock reproduction rate                    |     |     |     |     |
400,10000
| gmax   | kg/ha  |     | Maximum rangeland grass biomass   |     |     |     |     |
| ------ | ------ | --- | --------------------------------- | --- | --- | --- | --- |
Discrete parameters
{0,1,2,3}
monthsb4lscoping   Months  Months of food insecurity before agent considers selling livestock
a
Birr is the Ethiopian currency.
to land- or livestock-based capital. Given the different mechanisms  security in the years following. Because food security varies throughout
through which these strategies operate, they may differently affect the  the year, this will exhibit an annual cycle.
households’ and, in turn, the system’s collective ability to respond to  To isolate and compare the strategies’ resilience-enhancing benefits,
drought under alternative socio-environmental conditions.  we evaluate this measure of resilience both under baseline conditions
and with each of the two strategies in place. We assess a strategy’s
We quantify specific resilience (Carpenter et al., 2001) using a
measure of the effect of drought on the agents’ food security. We
overall benefit as the cumulative amount of food insecurity that it avoids
in the wake of the drought—i.e., the total number of agent-insecurity
represent droughts by imposing reductions in rainfall; a 50% drought
represents a year in which the rainfall is reduced by 50%. This affects the  months avoided in the 25 years following the drought. Finally, we
crop prices, rangeland dynamics, and crop yields. The effects on prices  calculate the difference between the two strategies’ resilience benefits
| and rangeland dynamics are at the regional level, while the effects on  |     |     |     | (Δ res) as:  |     |     |     |
| ----------------------------------------------------------------------- | --- | --- | --- | ------------ | --- | --- | --- |
crop yields are both nonlinear in rainfall and spatially explicit. To isolate  ( )
|     |     |     |     | ∑N ∑30 ∑12 |     |     |     |
| --- | --- | --- | --- | ---------- | --- | --- | --- |
the overall effect of a 50% drought, we run two simulations: one for 30  Δ = FI c l im ateforecast(cid:0) FI jo b availability
|     |     |     |     | res | a , y ,m | a ,y ,m | (5)   |
| --- | --- | --- | --- | --- | -------- | ------- | ----- |
years under regular climatic variability, and one for 30 years under the  a=1 y=5 m=1
same climatic variability but with a 50% drought imposed in the fifth
year of simulation. In every month of each simulation, we record the  where a indexes the N agents, y indexes the years, m indexes the months,
and FI denotes the incidence of household-level food insecurity.
percent of agents that are food insecure (i.e., are unable to satisfy their
There are two levels of stochasticity relevant for this policy assess-
food consumption requirements). We then take the difference between
ment, both of which will affect the quantity in Equation (5). The first
food insecurity in these two simulations, giving a monthly measure of
the additional percentage of the ABM agents that are food insecure as a  level represents within-model stochasticity introduced in the assignment
result of the drought. When analyzed over time, this incorporates both  of the agents to the landscape, crop yield calculation, and allocation of
the initial impact of the drought and the long-term recovery of food  regional wage labor and livestock reproduction/mortality. To account
for this, we replicate each simulation 50 times.5 The second level rep-
resents uncertainty associated with the drought; as already described,
Table 5  we define our droughts using single-year reductions in rainfall. How-
EAGA settings for the smallholder resilience case study.
ever, the ultimate effects of this on the smallholder system will depend
Name  Value  Description  on both the preceding and succeeding climatic conditions.6 To account
for this, we generated 40 ‘‘climate timeseries,’’ each 30 years long, by
| Number of SPs  | 4   | Not including the master SP  |     |     |     |     |     |
| -------------- | --- | ---------------------------- | --- | --- | --- | --- | --- |
–
| Number of  | 300  |     |     |     |     |     |     |
| ---------- | ---- | --- | --- | --- | --- | --- | --- |
generations
| P o p u la t i o n   s i z e  | 3 0   | –   |     |     |     |     |     |
| ----------------------------- | ----- | --- | --- | --- | --- | --- | --- |
–   5 A convergence analysis ((Law, 2008), pg. 502) determi⃒ ned that⃒  50 repli-
P ro b a b i l it y   o f   2 %   cations were sufficient to achieve a relative error of 0.1 (i.e., ⃒X(n)(cid:0) ⃒ μ⃒/|μ|<0.1  ⃒
mutation
Type of crossover  Uniform  Each of the offspring’s genes is chosen  if X(n)is the estimate based on n replications and μ =E[X]) with a confidence
|     |     | randomly from their parents  |     | level of 90%.   |     |     |     |
| --- | --- | ---------------------------- | --- | --------------- | --- | --- | --- |
6 For example, the effects of the recent Ethiopian drought—in which some
| Type of selection  | Binary  | Objective function value is used as the  |     |     |     |     |     |
| ------------------ | ------- | ---------------------------------------- | --- | --- | --- | --- | --- |
tournament  selection criterion  parts of the country only experienced 50–75% of the regular rainfall—were in
| Feasibility  | 30%  | Individuals within 30% of the master SP’s  |     |     |     |     |     |
| ------------ | ---- | ------------------------------------------ | --- | --- | --- | --- | --- |
part exacerbated by continued dry conditions in the following year (Singh et al.,
| threshold  |     | best solution are considered feasible   |     | 2016).  |     |     |     |
| ---------- | --- | --------------------------------------- | --- | ------- | --- | --- | --- |
8

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. 4. Convergence of the genetic algorithm
with four SPs. (A) Overall convergence of the
objective function (i.e., the loss; Equation
(1)). (B) The diversity of the feasible solu-
tions (Equation (4) evaluated over the SP
centroids). (C) The percent of individuals in
each SP that are within the specified toler-
ance of the master SP’s objective function.
(D) The separation within each SP. Note that
the master SP (SP0) is only displayed in A, as
measures of diversity are not calculated for
the master SP. We refer readers to the online
version of this article for correct reference to
color in this and following images. (For
interpretation of the references to color in
this figure legend, the reader is referred to
the Web version of this article.)
repeatedly randomly sampling years from the 2000–2015 observational overestimate the percentage of households with no livestock herds
climate record. We impose a drought in the fifth year of each timeseries. (Fig. 5 and Appendix B). Livestock represent an important coping
Finally, to assess sensitivity in the policy comparison, we conduct mechanism both in reality and in the ABM; given this, our models may
two additional experiments: one with nine SPs (ten, including the underestimate resilience or lead to biased policy assessments. For
master) and one assessing the effect of a 20% drought. example, climate forecasts provide the agents with information that can
aid their livestock stocking/destocking decisions; because our model
5. Case study results underestimates the number of households with livestock, it may un-
derestimate the benefits of climate forecasts through this mechanism. In
5.1. Diverse model calibration addition, the calibrated models exhibit different levels of fit to the non-
farm labor distribution (Fig. 5 and Appendix B); SP2 underestimates and
The master SP’s solutions converge in their fit to the empirical data SP4 overestimates the proportion of agents engaging in non-farm labor.
after approximately 25 generations of the genetic algorithm (Fig. 4A). Some variation is to be expected in the performance of any set of
After approximately 50 generations, the solutions in all other SPs begin equifinal models, and that variation is important to provide structure to
to become feasible (Fig. 4A and C)—i.e., within 30% of the master SP’s the variation in any policy-relevant conclusions. It is therefore impor-
best solution. Once the solutions are feasible, their diversity begins to tant to incorporate understanding of the variations in level of fit into
increase (Fig. 4B) and stabilizes after approximately 175 generations. policy analysis based on the calibrated models, as different levels of fit
Overall, the ABM does well at matching the empirical patterns. The may imply different degrees of credibility over the model set. Future
total summed loss in the master SP is approximately 0.08 (Fig. 4A) out of work could expand the range of structural representations included in
a maximum possible value of 8 and all other SPs are within 30% of this, the model calibration to improve the level of fit to the livestock distri-
indicating that all qualitative patterns are matched and the levels of fit to bution, as well as include a validation step to filter out models from the
the empirical histograms are high. However, all calibrated models calibrated set that less adequately represent reality in ways that might
Fig. 5. Comparison of empirical and ABM-generated patterns in SP 1. The patterns include: non-farm labor (hours spent on non-farm activities); farm labor (hours
spent on farming and livestock activities); household-level food insecurity (number of months experiencing food shortages within the past year); subsistence fraction
(the fraction of crop production consumed by the household); and herd size (number of large livestock). Comparisons for the other SPs are shown in Appendix B.
9

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
the qualitative fitting patterns not being matched, thus degrading the
calculated fit.
We observe an interesting result in the uncertain model structural
representations; all four models contain agents that utilize expected
utility maximization to make their livelihood decisions (exp util DM in
Fig. 6)—i.e., the satisficing decision-making representation is never
selected by the calibration procedure.
5.3. Policy analysis: Enhancing climate resilience
With no policy in place, the effect of the drought on household food
security differs over the selected models (Fig. 7); for example, the model
selected from SP1 exhibits the smallest drought vulnerability, with only
a maximum of 6% of households affected by the drought (at the median
simulation output). In comparison, in SP3, food insecurity is at the
median 14% higher in the year following the drought. SP3 also exhibits
the highest levels of food insecurity under baseline conditions
(Appendix B). In terms of recovery, in no model does food security
Fig. 6. Parallel coordinate plot showing the resultant parameterizations. All
recover completely to its level in the no-drought counterfactual (Fig. 7),
parameters are normalized to a [0,1] interval given by their initial lower and
upper bounds (Table 4). Black points represent the possible values for model showing that, in all cases, the drought permanently alters the livelihood
structural elements and discrete parameters. Variable descriptions are provided trajectory of some households. The differences between the SPs suggest
in Table 4. that in this case there are implications of equifinality, as each of the
equifinal models exhibits different behavior when applied to a situation
(drought event) not used in the calibration.
significantly affect the policy analysis and, in turn, bias conclusions. When comparing the effects of the two interventions on the system’s
resilience, all four models yield the same directional result: climate
forecasts offer larger potential benefits to food security in the wake of a
5.2. Equifinality in the calibrated models
drought than an increase in job availability (Figs. 8 and 9). Thus, in spite
of the differing model configurations (Fig. 6) and baseline levels of
The selected model configurations are diverse (Fig. 6), suggesting
vulnerability (Fig. 7), there are no large implications of equifinality for
that the complexity in the model allows for very different parameter sets
our policy analysis. In this case, the DMC-RPA approach has therefore
to produce similar levels of fit to the data. Specifically, the distance
yielded a conclusion that is likely similar to that utilizing a single model
between each of the SPs in the normalized parameter space is approxi-
calibration, but the consistency of this result over the diverse calibrated
mately 6 (Fig. 4B). Given that there are 18 uncertain model elements
models increases the robustness of this conclusion.
(Table 4), the maximum possible distance (Equation (3)) between any
two models is 18.
Different parameters are more or less consistent over the model set. 5.4. Sensitivity analyses
For example, the risk aversion mult parameter, which represents a
dimensionless multiplier on the agents’ risk aversion coefficient, is Reducing the magnitude of the drought to 20% does not affect these
present over almost its entire range in the four models (Fig. 6). This conclusions; the 20% drought has a smaller, yet similar effect on
implies that the model is insensitive to changes in this parameter. In household-level food security, and the climate forecast still consistently
contrast, parameters such as planting fraction are only present over a provides larger benefits under these drought conditions (Appendix C).
smaller range in the calibrated model set (Fig. 6). This implies that the In an experiment with nine SPs, not all SPs become feasible after 300
model is more sensitive to changes in these parameters and that only a generations and, due to the larger number of solutions, are more closely
narrow range of values produce plausible model outputs. Our analysis of located within the uncertain parameter space (Appendix D). However,
the sensitivity of the model calibrations (Appendix E) confirms these the overall diversity of the feasible solutions is higher; for example, in
observations and additionally shows that the SP3 and SP4 calibrations contrast to the results above in which all models specified expected
are less stable; slight perturbations in their parameters result in some of utility maximization, two SPs in this experiment specify satisficing as the
Fig. 7. The additional percentage of agents that become food insecure as a result of a 50% reduction in rainfall in year 5 of the simulation. Lines plot the median
response over all ABM replications. Shaded regions show 5/95% intervals over all model replications.
10

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. 8. Effects of resilience-enhancing strategies on food insecurity. Lines plot the median response over all ABM replications, relative to the no-drought conditions.
Fig. 9. Comparison of the resilience-enhancing benefits of the two interventions. Positive values indicate that climate forecasts provide greater cumulative benefits to
food security than an increased availability of non-farm jobs (Equation (5)). Distributions represent the variability over the stochastic simulations.
decision-making framework. Additionally, the overall range of many representation is consistently selected over another, this constitutes a
continuous variables over these models is higher. This higher diversity form of combined model-based and empirical evidence supporting its
between parameterizations contributes to a higher diversity in drought appropriateness for describing reality in the modeled context. This could
responses and policy comparisons (Appendix D). However, the result be compared against existing theory and evidence to aid in developing
from above—that climate forecasts provide greater resilience ben- more generalized knowledge (Magliocca et al., 2018; Schlüter et al.,
efits—is demonstrated in seven of the eight retained parameterizations. 2019a, b).
Thus, we conclude that this result is a robust one. Second, the calibrated models could be compared along some un-
measured axes—i.e., information not assessed in the calibration process,
6. Discussion yet contained within the calibration simulations (Wiegand et al., 2003;
Khatami et al., 2019). If these unmeasured axes represent factors that
6.1. DMC-RPA for model development and inference are unobservable or unobserved in reality, they could provide new infor-
mation about the diverse mechanisms that may give rise to the observed
The DMC-RPA approach allows the researcher to retain multiple outcomes, acting as a complement to studies that use statistical methods
hypotheses, represented by multiple disparate model configurations, to explore causal mechanisms in empirical data (Ferraro and Hanauer,
through the analysis stage of the model development cycle (Fig. 2). 2014). Alternatively, unobserved factors that differ over the set of
Doing so is in accordance with the notion of strong inference (Platt, models could be identified to prioritize the collection of new empirical
1964). Although we have focused on the implications for policy analysis, observations.
the DMC approach also presents opportunities for model development, A key context within which model equifinality is salient is when
model-driven theory development, and systems inference. model complexity outstrips the availability of calibration data (Schmidt
First, the parameters and structures of the calibrated models et al., 2020). In these contexts, a single calibrated model runs the risk of
themselves—i.e., the conditions measured in the calibration—may sug- being ‘‘overfit’’ to the data—i.e., it could fit the available data well but
gest different socio-demographic and environmental contexts under have low ability to recreate patterns not used in its calibration (van Vliet
which similar outcomes may be possible. Parameters that are especially et al., 2016; Sun et al., 2016). By using multiple, information-rich pat-
variable or consistent may represent critical or sensitive factors in terns, POM attempts to reduce this concern (Latombe et al., 2011;
driving the empirical outcomes. Alternatively, if one process Grimm and Railsback, 2012). Sensitivity analysis, such as in Appendix E,
11

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
can indicate the stability of each parameterization, but does not indicate computationally expensive. In these situations, it is desirable to not only
the degree to which the calibrated model may be overfit to the data. If have efficient sampling over the prior distributions for the parameters
the model outputs exhibit an extremely high variability under condi- (Vrugt and Beven, 2018; Yen et al., 2014), but also to efficiently
tions not used for the calibration (e.g., a policy analysis), this may encompass equifinality in a small set of models. MCMC-based calibra-
indicate that overfitting is occurring (Calvez and Hutzler, 2006). How- tion approaches require repeated sampling from the posterior distribu-
ever, it is indeed possible that there are multiple plausible, discordant tion, and in high-dimensional cases a large number of samples may be
model representations. In any case, acknowledging that there need not necessary. For example, the application in an initial presentation of the
be a single, ‘‘optimal’’ solution reduces the risk that incorrect inferences MCMC-based DREAM algorithm used 2500 draws from the posterior
are made, even if each individual solution is overfit. distribution (Vrugt et al., 2009). Other implementations of multimodal
It is possible that including new tests of emergent model character- evolutionary algorithms for model calibration use diversity-based
istics—i.e., testing against data that are observable in reality, yet un- filtering to reduce the number of solutions (Chica et al., 2017; Moya
measured in the original calibration procedure—would reduce et al., 2019), so are comparable to our approach in this respect.
equifinality (Platt, 1964; Latombe et al., 2011; Guillaume et al., 2019). Second, and related to the first, we do not assign a probability or
This could involve, for example, a ‘‘model output corroboration’’ relative likelihood to each model, but present each model configuration
(Augusiak et al., 2014) or cross-validation procedure that employs and its policy assessment separately. This differs from Bayesian model
patterns or tests unmeasured in the calibration process itself (Wang calibration methods that estimate a posterior distribution for the model
et al., 2018; Wiegand et al., 2003). If the model is spatial, it could be parameters/structures and use this to produce a single predictive dis-
validated by applying it or comparing its outputs to those from a tribution (Ajami et al., 2007; Vrugt et al., 2008; Hartig et al., 2011;
different region (Magliocca et al., 2015; Brown et al., 2005). Alterna- Touhidul Mustafa et al., 2020). Similarly, Monte Carlo calibration ap-
tively, consultation with domain experts could be used to filter out un- proaches typically aggregate outputs over the entire set of behavioral
reasonable model configurations (van Vliet et al., 2016). models (Beven and Freer, 2001) (although an interesting exception ex-
With respect to model development, our approach is similar to the ists in (Khatami et al., 2019)). Conceptually, our approach is motivated
virtual laboratory and ‘‘building block’’ approaches (Magliocca and by the deep uncertainty in modeling socio-environmental systems,
Ellis, 2016), which use pattern-oriented modeling to systematically which makes it problematic to assign a probability to each model
evaluate hypothesized model structures—potentially representing con- (Polasky et al., 2011). In this regard, the DMC-RPA approach is similar
trasting theories or differing levels of complicatedness (Sun et al., to Robust Decision Making (Lempert, 2003) and we employ it to identify
2016)—against empirical data. Our approach builds on this by identi- policies that are beneficial over a wide range of potential states, without
fying multiple, diverse model configurations. Systematic procedures for assigning a probability to these states. If a single predictive distribution
model structure and parameter specification that allow for equifinality is desired, however, our approach does not preclude using the model fits
have been more extensively developed in the field of hydrology (Kha- (Equation (1)) or, preferably, the success of each model in some inde-
tami et al., 2019; Touhidul Mustafa et al., 2020) and could be turned to pendent validation exercise to develop (informal) weights for each
for future inspiration in the SES modeling community. In principle, model.
DMCA-RPA is a formalization of the pattern-oriented modeling That we do not assign a probability to each model configuration also
approach and we situate it within this body of research. demonstrates some similarities (and differences) to both the ‘‘limits of
Finally, as we have previously stated, the policy assessment can lead acceptability’’ (LOA) (Beven, 2006) and the POM concepts (Grimm
to two general classes of outcome; either the conclusions are similar over et al., 2006). In LOA, models that satisfy a number of predetermined
the set of models, or they are not. In our case study example, we acceptable limits (e.g., consistently produce outputs within 20% of an
observed remarkably consistent effects over the four model configura- observed value) are characterized as ‘‘behavioral.’’ No behavioral model
tions. This implies a greater level of robustness of our conclusions than if is considered to be more or less behavioral than another. POM also
we had used a single model parameterization. Had we instead observed employs an equivalent behavioral notion. Similarly, in our approach, the
inconsistent effects, these results could be used to shed light on the final model configurations are each equally considered. However, our
socio-environmental conditions under which different interventions approach differs in that model configurations are defined as feasible
may be more or less effective, helping to inform the targeting of policy based on their fit relative to the master SP’s best solution. This feasibility
interventions (Giller et al., 2011). criterion is not defined a priori, but evolves with the algorithm (e.g.,
dashed line in Fig. 4A). This helps to maintain the balance between fit
and diversity during the genetic algorithm’s evolution, but is not as
6.2. Comparison to alternative calibration approaches strongly based on theory or domain expertise as is required for LOA or
POM (Beven, 2006).
There are three main features that set our approach apart from Third, our approach is unique in how it maximizes diversity within
alternative model calibration methods: (1) identifying a small set of N the feasible model set while staying within a specified tolerance of the
models, (2) retaining these models as separate, and (3) maximizing ‘‘optimal’’ model. Other set-theoretic and MCMC-based calibration ap-
model diversity. These features have both philosophical and practical proaches generally aim to maintain model diversity, which is accom-
implications in interpreting the model configurations and policy anal- plished by removing or penalizing solutions that are similar in the
ysis results. configuration space (i.e., the parameters and/or structures that they
First, our approach identifies a small set of N models (in the case specify) (Singh and Deb, 2006; Olalotiti-Lawal et al., 2015). Because of
study application, we chose N =4). As we have discussed, this allows for the dual objectives—i.e., model fit and diversity—our approach is
equifinality and is more appropriate than any ‘‘best-fit’’ model calibra- technically a bi-objective optimization. These are not combined into a
tion procedure. By calibrating a small set of distinct models, each model single objective, nor do we seek to find a Pareto-optimal set of solutions.
configuration can be individually examined, enabling enhanced infer- Our approach does not maintain that diverse models are more desirable,
ence and communication with decision-makers (Schwartz, 2012). Hav- rather that the diverse set of plausible models most efficiently encom-
ing a small number of models is also particularly advantageous in passes equifinality. The diversity component enters the objective
situations when subsequent policy-related experiments are
12

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
function only in models that are feasible (e.g., with an error within 30% hypercube sampling), or through multi-objective MCMC algorithms.
of the master SP’s best solution). Due to this treatment of the two ob- Although DMC-RPA is not directly comparable to these other optimi-
jectives, combined with the fact that we do not seek to identify a pos- zation approaches, in particular due to the way it treats the fit and di-
terior distribution, our approach could not to the best of our knowledge versity objectives, future work could (1) compare the effectiveness of the
be directly integrated into an MCMC procedure, at least without modi- EAGA with other adaptive sampling procedures in identifying a set of
fication. Thus, the DMC procedure constitutes a distinct approach to plausible, diverse model configurations and (2) integrate diversity ob-
model calibration. jectives more explicitly into other calibration methods.
While providing important computational and inferential advan- Within the DMC-RPA approach, there also exist promising avenues
tages, these features of the DMC-RPA approach may also present for future extension. Some of these relate to the evaluation of model fit.
tradeoffs in certain situations. Importantly, because the number of For example, for our case study, we combined the loss calculated for
models (NSP) must be specified a priori, the algorithm is limited in its each histogram and system-level pattern into a single measure of fit
ability to characterize the structure of unknown objective spaces. Other (Equation (1)). However, it has been demonstrated that such aggrega-
evolutionary approaches, such as niching genetic algorithms (Goldberg tion can inefficiently explore the entire parameter space (Park et al.,
et al., 1987; Miller and Shaw, 1996; Deb et al., 2002), can more flexibly 2013; Deb et al., 2002). Thus, a multiobjective loss measure may help to
identify an unknown number of local optima. These can be filtered to a identify better calibrations. Additionally, to prioritize the generation of
smaller number ex-post, if desired (Chica et al., 2017). Additionally, parsimonious model structures, a ‘‘complicatedness’’-based penalty
although Monte Carlo methods are inefficient in exploring the param- could be integrated into the objective function (Magliocca and Ellis,
eter space (Vrugt and Beven, 2018), they also do not place any re- 2016).
strictions on the number of desired solutions. In our case study example, When experimenting with the algorithm, we noticed a tendency for
we conducted a sensitivity analysis to the NSP hyperparameter non-influential parameters to diverge to the extreme ends of the pre-
(Appendix A) and found that increasing the number of models did not scribed bounds (i.e., 0 and 1 in Fig. 6). This is entirely a result of the
significantly affect the fitness and diversity of the solutions. This showed diversity objective; the algorithm exploits non-influential parameters to
that, in this case, there are many possible equifinal model representa- increase the assessed diversity of the model configurations without
tions and that this can have implications for the policy analysis measurably affecting the models’ fit to the data. To reduce this effect and
(Appendix D). Thus, applications of DMC-RPA should carefully consider focus on diversity where it matters most, we encourage iterative model
the choice of NSP. development (Fig. 2) integrated with sensitivity analysis (as in
Additionally, our approach does not consider the sensitivity of each Appendix E) to sequentially refine the parameters/structures included in
parameterization. This sensitivity can exist on at least two levels. First, the genetic algorithm (Ligmann-Zielinska et al., 2014).
model stochasticity and uncertainty in the input data can lead to dras- To more comprehensively evaluate the policies’ robustness using the
tically different system behavior under a single model configuration, equifinal models, the DMC-RPA approach could benefit from tools
and our approach does not allow for this variability when evaluating a developed in the RDM literature. For example, the policy analysis could
model configuration, in contrast to probabilistic approaches (Olaloti- also consider uncertainty related to model inputs, future exogenous
ti-Lawal et al., 2015). Second, due to the complexity of conditions, or elements of model configuration that cannot be fixed
socio-environmental systems, small parameter or structural changes can during the calibration process (Kasprzyk et al., 2013). Efforts could also
massively affect system behavior (Lempert, 2002; Liu et al., 2007); by be made to more explicitly map the calibrated parameter values and
identifying N discrete models, each defined by a fixed set of parame- structural states to the scenario performance to identify ‘‘robust re-
ter/structure values, our approach does not give information about this gions’’ within the configuration space (Lempert, 2002; Bryant and
sensitivity. In our case study example, we conducted a local sensitivity Lempert, 2010).
analysis to the resultant model configurations, and found two of them to Finally, in this paper we have applied DMC-RPA to calibrate an
be highly sensitive to small changes in some of the parameters agent-based model using distributional data from a single point in time.
(Appendix E). Thus, we recommend that sensitivity analyses are inte- However, the approach could be applied to any calibrated process-based
grated with future applications of DMC-RPA. model. In the most general sense, it requires simply a model (M) that
produces an output (Y) that is dependent on some input parameters and/
6.3. Potential extensions or structure X (i.e., Y =M(X)). Many other types of models (e.g., system
dynamics, economic equilibrium, biophysical simulation) in many
Our intention has been to demonstrate diverse model calibration for different fields (e.g., land system science, ecological economics, natural
robust policy analysis. We did not conduct computational experiments resource management) fit this description. Additionally, the loss func-
to compare EAGA to alternative optimization procedures, so we do not tion (Equation (1)) is very flexible; it need not satisfy any statistical
claim that EAGA represents the most computationally efficient or properties and only requires that a set of model configurations can be
appropriate method for diverse model calibration in all contexts. cardinally evaluated according to their level of acceptability. Thus, it
Niching genetic algorithms are an alternative evolutionary approach would be possible to integrate, for example: (1) timeseries data by either
that model a single population of solutions that evolve based on a summing or multiplying the discrepancy measure (in Equation (1)) at
combination of feasibility and the density of other solutions in the each time point (Vrugt and Beven, 2018); (2) spatial features using a
parametric neighborhood (Miller and Shaw, 1996; Goldberg et al., 1987; measure of landscape pattern similarity (Parker and Meretsky, 2004;
Singh and Deb, 2006). Multiobjective genetic algorithms have also been Brown et al., 2005); or (3) other levels of uncertainty by either averaging
developed in other contexts to identify sets of Pareto-optimal solutions losses over stochastic simulations or assessing robustness over multiple
(Deb et al., 2002; Park et al., 2013; Komuro et al., 2006; Turley and Ford, types of uncertainty (Lempert, 2003).
2009). Alternatively, the characteristics of this approach could poten-
tially be integrated into MCMC-based methods, for example by including 6.4. Case study results: Smallholder resilience
diversity requirements as a penalty in MCMC likelihood functions
(Olalotiti-Lawal et al., 2015), prioritizing diversity when sampling from Our results to the case study suggest that—under the conditions of
MCMC-generated posterior distributions (e.g., some form of latin the modeled system, and noting the inaccuracy in the models’ abilities to
13

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
recreate the empirical livestock herd size distribution—climate forecasts 7. Conclusions
may provide superior direct benefits to smallholder drought resilience
than an increase in non-farm job availability. This result was consistent We have argued in this paper that, given the prevalence of complex
over all four model parameterizations (Fig. 9) and over seven of the process-based models in socio-environmental policy analysis and the
eight parameterizations in the sensitivity analysis (Appendix D). This paucity of empirical data with which to calibrate these models for their
suggests that dramatic improvements to resilience could be realized intended purposes, equifinality is an issue of general concern to this
without the significant infrastructural investment that would be community. We do not claim that process-based models are too sensitive
required to increase non-farm employment opportunities. Thus, ‘‘infor- to be useful. Rather, we advocate that modelers seriously consider the
mational’’ forms of support like climate forecasting could play an implications that model structure and parameterization may have on
important role in supporting smallholder resilience under a changing any model-generated inferences. The DMC-RPA approach that we
climate (Vermeulen et al., 2012; Hansen et al., 2019). However, outline and demonstrate in this paper can be used to identify policies
appropriate communication of forecasts and integration into farmer that perform well over an entire set of equifinal models, thus supporting
decision-making would be necessary to achieve these benefits in reality robust decision-making. Alternatively, the approach also can expose
(Hansen et al., 2011), in conjunction with adequate accuracy of the inconsistencies that more completely represent uncertainty in the rela-
climate forecasts themselves (Ziervogel et al., 2005). Future modeling tive benefits of policy interventions. In this case, divergent results may
work could more thoroughly represent these elements and/or extend the give information about the socio-environmental conditions under which
structural breadth and empirical grounding of the ABM to increase the certain policies may be more or less beneficial. In either case, the DMC-
policy relevance of these results. RPA approach facilitates more robust model development, policy anal-
Expected utility maximization and the ‘‘rational actor’’ constitute a ysis, and inference.
common approach for representing human decision-making in agent-
based models (Kremmydas et al., 2018; Schlüter et al., 2017; Kla-
bunde and Willekens, 2016; Groeneveld et al., 2017). However, this type Declaration of competing interest
of approach has long been criticized as not realistically representing how
individuals actually make decisions (Simon, 1955). Interestingly, our The authors declare that they have no known competing financial
results (Fig. 6) showed that models in which agents maximize their interests or personal relationships that could have appeared to influence
expected utility produced better levels of fit to the data than models in the work reported in this paper.
which agents behave as ‘‘satisfiers’’ that first attempt to ensure their
food security, then maximize their utility beyond this (Kaufman, 1990). Acknowledgements
Because some agents’ utility in the ABM is represented by leisure time,
even under utility maximization these agents do not behave as maxi- This project was supported by a U.S. National Science Foundation
mizers in the traditional economic sense, potentially explaining this (NSF) INFEWS Grant (1639214) and an NSF CNH Grant (DEB-1617364).
result. The DMC approach could be used in future work to evaluate and The authors would like to thank Allison Kelly and Uriah Israel for their
compare alternative approaches for modeling decision-making based on help with the LSMS data and genetic algorithm respectively, as well as
the degree to which they generate empirically-consistent behavior the helpful comments from five anonymous reviewers that greatly
(Schlüter et al., 2017). improved the paper’s quality and clarity.
Appendix A. Supplementary data
Supplementary data to this article can be found online at https://doi.org/10.1016/j.envsoft.2020.104831.
Appendices
A. EAGA hyperparameter experiments
The specification of hyperparameters for the EAGA presents tradeoffs between model fit, model diversity, and computational burden. Practical
considerations will likely influence decisions in most applications, and different ABMs will respond differently to hyperparameter changes. Thus, we
do not present concrete guidelines for hyperparameter selection here, but qualitatively explore the effects of hyperparameter changes in our case study
application. The experiments we conducted are summarized in Table A.1. Due to stochasticity in the initialization of the EAGA solutions, we repeated
each experiment three times (i.e., three different random number seeds). Computational requirements prohibited us from running more replications,
but we believe our results reveal the general trends.
Table A.1
Number of model replications required for hyperparameter experiments.
Experiment # gens NSP† popsize # seeds # model runs
NSP 250 3 20 3 45,000
5 75,000
10 150,000
15 225,000
20 300,000
25 375,000
(continued on next page)
14

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Table A.1 (continued)
Experiment # gens NSP† popsize # seeds # model runs
30 450,000
1,575,000
popsize 250 5 10 3 37,500
20 75,000
30 112,500
40 150,000
375,000
†Note that this value includes the master SP.
A.1. Number of subpopulations (NSP)
The primary effect that we expect as NSP is increased is that the solutions will reduce in diversity (i.e., the configuration space becomes more
crowded). We observe this effect, with a dramatic decrease in diversity above three SPs, and then a progressive decrease beyond this (Fig. A.1A).
Increasing beyond 20 SPs has little effect on the solution diversity, suggesting that the additional solutions in the 25SP and 30SP experiments populate
different regions of the configuration space.
Varying NSP had little effect on the fitness to the empirical data in the selected solutions (Fig. A.1B) or the spacing within each SP (Fig. A.1C). This
suggests that, for all NSP considered, the EAGA is able to find a set of reasonable solutions and that 250 generations are sufficient to converge in the
objective function value for these selected solutions.
Finally, at all NSP above three, there were some SPs that contained no feasible solutions (Fig. A.1D), thus reducing the number of model con-
figurations that can be selected. This could suggest issues with the genetic algorithm getting stuck in local minima that do not fit the data well enough
to be considered feasible. A larger number of GA replications may help these SPs to escape these regions. Because the fraction is not strictly increasing
in NSP, this demonstrates that the configuration space is not yet fully ‘‘saturated’’ even with 30 SPs; there likely exist more model configurations that
could satisfy the feasibility requirements.
Choosing the ‘‘appropriate’’ number of SPs, given this information, is clearly a subjective decision. As stated in the main body of the paper,
practical considerations also have to be considered (e.g., computational requirements or ease of communication). For ease of display and to enable
investigation of each individual SP, we chose four SPs (five, including the master) in the main body of the paper. However, policy-relevant applications
investigating the robustness of policy interventions may choose to use a larger number of SPs to more fully cover the model configuration space.
Fig. A.1. Influence of the number of subpopulations (NSP) on EAGA convergence. The plotted values in A, B, and C represent the minimum / maximum / mean over
the selected final solutions (i.e., the most diverse feasible solution in each SP). D shows the fraction of SPs that contained no feasible solutions.
A.2. Population size
The results reveal a slight tradeoff between solution diversity and objective function value as population size is varied; small population sizes are
unable to achieve as good fits to the data within the modeled number of generations (Fig. A.2B and D), yet foster slightly more diverse solutions
(Fig. A2A). The progressive reduction in diversity is because larger population sizes result in a greater degree of ‘‘smoothing’’ of the centroid locations
as the parameter values of a larger, more diverse (Fig. A.2C) population of solutions are averaged.
Again, choosing an appropriate population size is a subjective decision. We chose to use a population size of 30 in our application because it
achieves a good balance between diversity and fitness, yet does not have issues with invalid SPs (Fig. A.2D).
15

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. A.2. Influence of the population size within each SP on EAGA convergence. The plotted values represent the minimum / maximum / mean over the selected
final solutions (i.e., the closest feasible solution to each SP centroid).
B. Comparison of ABM-generated and empirical patterns
Fig. B.1. ABM-empirical comparison for SP 2.
Fig. B.2. ABM-empirical comparison for SP 3.
Fig. B.3. ABM-empirical comparison for SP 4.
C. Resilience analysis with a 20% drought
16

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. C.1. Effect of a 20% drought on household food security.
Fig. C.2. Relative benefit of the two interventions under a 20% drought.
D. Case study experiments with nine SPs
D.1. Diverse model calibration
An experiment with nine SPs yielded similar results, but one of the SPs did not become feasible after 300 generations of the EAGA (Fig. D.1). As a
result, only eight parameterizations were selected for the resilience analysis.
The final parameterizations in this experiment are on average around five units apart in the normalized parameter space (Fig. D.1B), which is
slightly less diverse than the experiment with four SPs and indicates a crowding of the parameter space. However, there are now two models that
contain the satisficing decision-making representation (SP1 and SP3; Fig. D.2) and a greater overall diversity in some parameters such as the planting
fraction.
17

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Fig. D.1. EAGA convergence measures with nine SPs.
Fig. D.2. Normalized parameter values with nine SPs. Note that there were no feasible solutions in SP2 so it is not displayed here.
D.2. Resilience analysis
The greater overall model diversity leads to a greater diversity in the effects of drought on household food security (Fig. D.3). In particular, the
18

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
maximum effect is not experienced until several years after the drought in SP3, and there is a permanently decreased level of food security in SP1.
The relative benefits of the interventions are also more variable over the eight selected models (Fig. D.3). Five of these models show results similar
to those in Fig. 9 in the main body of the paper, while SPs 3, 4, and 9 show some evidence of a greater benefit in increased job availability. However, in
seven of the eight retained parameterizations, provision of climate forecasts provides larger benefits to resilience than increased job availability.
SP3 displays the most discordant behavior of the SPs. The main way in which SP3 differs from the other SPs is in the livestock reproduction rate
(ls growth rate; Fig. D.2); SP3’s lower livestock reproduction rate contributes to a slower recovery time in the wake of a drought (Fig. D.3), as more
livestock must be purchased to recover herd sizes and, in turn, food security. As a result of this, the additional financial capital provided by an
increased job availability yields larger benefits to food security than the climate forecasts, which only provide financial capital indirectly through
better agricultural management.
Fig. D.3. Effect of a 50% drought on household food security with nine SPs. Note that no solutions in SP2 were feasible so it was not included in the resil-
ience analysis.
Fig. D.4. Comparison of policy effects with nine SPs.
E. Sensitivity of selected model configurations
We conducted a univariate sensitivity analysis to assess the stability of the selected model configurations. To do so, we sequentially perturbed each
of the continuous parameters from their calibrated values and assessed the effect of this on the fit to the empirical data. We did not include the model
structural elements or the categorical parameter in this assessment. We note that a univariate sensitivity analysis does not capture potential de-
pendencies between parameters (Lee et al., 2015), and, as such, we view these results in an exploratory manner.
The results reveal a wide variability in the stability of the models to parameter perturbations (Fig. E.1). SP1 and SP2 are in general more stable
parameterizations than SP3 and SP4 (i.e., their shaded bands in Fig. E.1 are wider). Additional experimentation confirmed that the points at which the
decline in fit increased above 20% were generally due to the model failing to generate one of the qualitative patterns, thus having a value of one added
to its loss. SP3 and SP4 were each on the verge of not recreating one of these patterns, so small deviations in many of the parameters resulted in a
19

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
dramatic decrease in calculated fit.
Some parameters (particularly rf slope, rf intercept, and risk aversion mult) exert very little influence on the models’ fit to the data. Given these
results, these parameters could likely be excluded from the DMC process with little effect on the results. This kind of sensitivity analysis could inform
the iterative development of a model by sequentially excluding the parameters that the model is not sensitive to.
Fig. E.1. The stability of each SP configuration. The shaded areas encompass the amount of deviation each parameter can undergo before the model’s fit declines by
the specified amount. Wider shaded bands indicate more stable configurations. A value of 0.5 on the horizontal axis represents a parameter being set to 50% of its
scaled calibrated value.
References Conte, R., Paolucci, M., Jul. 2014. On agent-based modeling and computational social
science. Front. Psychol. 5, 668.
CSA, 2017. LSMS—Integrated Surveys on Agriculture Ethiopia Socioeconomic Survey
Abreu, C.G., Ralha, C.G., Sep. 2018. An empirical workflow to integrate uncertainty and
(ESS).
sensitivity analysis to evaluate agent-based simulation outputs. Environ. Model.
de Vos, A., Biggs, R., Preiser, R., Nov. 2019. Methods for understanding social-ecological
Software 107, 281–297.
systems: a review of place-based studies. Ecol. Soc. 24 (4).
Ajami, N.K., Duan, Q., Sorooshian, S., 2007. An integrated hydrologic Bayesian
Deb, K., Pratap, A., Agarwal, S., Meyarivan, T., Apr. 2002. A fast and elitist
multimodel combination framework: confronting input, parameter, and model
multiobjective genetic algorithm: NSGA-II. IEEE Trans. Evol. Comput. 6 (2),
structural uncertainty in hydrologic prediction. Water Resour. Res. 43 (1). 182–197.
Augusiak, J., Van den Brink, P.J., Grimm, V., May 2014. Merging validation and
DeCarolis, J., Daly, H., Dodds, P., Keppo, I., Li, F., McDowall, W., Pye, S., Strachan, N.,
evaluation of ecological models to ‘evaluation’: a review of terminology and a
Trutnevyte, E., Usher, W., Winning, M., Yeh, S., Zeyringer, M., May 2017.
practical approach. Ecol. Model. 280, 117–128.
Formalizing best practice for energy system optimization modelling. Appl. Energy
Axtell, R., Axelrod, R., Epstein, J.M., Cohen, M.D., 1996. Aligning simulation models: a 194, 184–198.
case study and results. Comput. Math. Organ. Theor. 1 (2), 123–141.
Duan, H., Zhang, G., Wang, S., Fan, Y., Feb. 2019. Robust climate change research: a
Axtell, R.L., Epstein, J.M., 1994. Agent-based modeling: understanding our creations.
review on multi-model analysis. Environ. Res. Lett. 14 (3), 033001.
The Bulletin of the Santa Fe Institute 9 (2), 28–32.
Efstratiadis, A., Koutsoyiannis, D., Mar. 2010. One decade of multi-objective calibration
Beven, K., Mar. 2006. A manifesto for the equifinality thesis. J. Hydrol. 320 (1), 18–36. approaches in hydrological modelling: a review. Hydrol. Sci. J. 55 (1), 58–78.
Beven, K., Freer, J., Aug. 2001. Equifinality, data assimilation, and uncertainty Federal Democratic Republic of Ethiopia, 2019. Ethiopia’s Climate Resilient Green
estimation in mechanistic modelling of complex environmental systems using the
Economy: National Adaptation Plan. http://www.fao.org/faolex/results/details
GLUE methodology. J. Hydrol. 249 (1), 11–29.
/en/c/LEX-FAOC187265/.
Bitterman, P., Bennett, D.A., 2018. Leveraging coupled agent-based models to explore
Ferraro, P.J., Hanauer, M.M., Mar. 2014. Quantifying causal mechanisms to determine
the resilience of tightly-coupled land use systems. In: Agent-Based Models and
how protected areas affect poverty through changes in ecosystem services and
Complexity Science in the Age of Geospatial Big Data. Springer International infrastructure. Proc. Natl. Acad. Sci. U.S.A. 111 (11), 4332–4337.
Publishing, pp. 17–30.
Giller, K.E., Tittonell, P., Rufino, M.C., van Wijk, M.T., Zingore, S., Mapfumo, P., Adjei-
Blazkova, S., Beven, K., 2009. A limits of acceptability approach to model evaluation and
Nsiah, S., Herrero, M., Chikowo, R., Corbeels, M., Rowe, E.C., Baijukya, F.,
uncertainty estimation in flood frequency estimation by continuous simulation:
Mwijage, A., Smith, J., Yeboah, E., van der Burg, W.J., Sanogo, O.M., Misiko, M., de
skalka catchment, Czech Republic. Water Resour. Res. 45 (12). Ridder, N., Karanja, S., Kaizzi, C., K’ungu, J., Mwale, M., Nwaga, D., Pacini, C.,
Brill, E.D., Chang, S.-Y., Hopkins, L.D., Mar. 1982. Modeling to generate alternatives: the
Vanlauwe, B., Feb. 2011. Communicating complexity: integrated assessment of
HSJ approach and an illustration using a problem in land use planning. Manag. Sci.
trade-offs concerning soil fertility management within African farming systems to
28 (3), 221–235. support innovation and development. Agric. Syst. 104 (2), 191–203.
Brown, D.G., Page, S., Riolo, R., Zellner, M., Rand, W., 2005. Path dependence and the
Goldberg, D.E., Richardson, J., Others, 1987. Genetic algorithms with sharing for
validation of agent-based spatial models of land use. Int. J. Geogr. Inf. Sci. 19 (2),
multimodal function optimization. In: Genetic Algorithms and their Applications:
153–174.
Proceedings of the Second International Conference on Genetic Algorithms. books.
Brown, D.G., Verburg, P.H., Pontius, R.G., Lange, M.D., Oct. 2013. Opportunities to google.com, pp. 41–49.
improve impact, integration, and evaluation of land change models. Current Opinion
Grimm, V., Berger, U., Bastiansen, F., Eliassen, S., Ginot, V., Giske, J., Goss-Custard, J.,
in Environmental Sustainability 5 (5), 452–457. Grand, T., Heinz, S.K., Huse, G., Huth, A., Jepsen, J.U., Jørgensen, C., Mooij, W.M.,
Bryant, B.P., Lempert, R.J., Jan. 2010. Thinking inside the box: a participatory, Müller, B., Pe’er, G., Piou, C., Railsback, S.F., Robbins, A.M., Robbins, M.M.,
computer-assisted approach to scenario discovery. Technol. Forecast. Soc. Change Rossmanith, E., Rüger, N., Strand, E., Souissi, S., Stillman, R.A., Vabø, R., Visser, U.,
77 (1), 34–49.
DeAngelis, D.L., Sep. 2006. A standard protocol for describing individual-based and
Calvez, B., Hutzler, G., 2006. Automatic tuning of agent-based models using genetic agent-based models. Ecol. Model. 198 (1–2), 115–126.
algorithms. In: Multi-Agent-Based Simulation VI. Springer Berlin Heidelberg,
Grimm, V., Railsback, S.F., 2005. Individual-based Modeling and Ecology. Princeton
pp. 41–57.
University Press.
Carpenter, S., Walker, B., Anderies, J.M., Abel, N., 2001. From metaphor to Grimm, V., Railsback, S.F., 2012. Pattern-oriented modelling: a ‘multi-scope’for
measurement: resilience of what to what? Ecosystems 4 (8), 765–781.
Chica, M., Barranquero, J., Kajdanowicz, T., Damas, S., Cordo´n, O ´ ., Jan. 2017. p 2 r 9 e 8 d – i 3 c 1 ti 0 v . e systems ecology. Philos. Trans. R. Soc. Lond. B Biol. Sci. 367 (1586),
Multimodal optimization: an effective framework for model calibration. Inf. Sci. 375,
79–97.
20

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Grimm, V., Revilla, E., Berger, U., Jeltsch, F., Mooij, W.M., Railsback, S.F., Thulke, H.-H., Moya, I., Chica, M., Cordo´n, O ´ ., Jul. 2019. A multicriteria integral framework for agent-
Weiner, J., Wiegand, T., DeAngelis, D.L., Nov. 2005. Pattern-oriented modeling of based model calibration using evolutionary multiobjective optimization and
agent-based complex systems: lessons from ecology. Science 310 (5750), 987–991. network-based visualization. Decis. Support Syst. 113111.
Groeneveld, J., Müller, B., Buchmann, C.M., Dressler, G., Guo, C., Hase, N., Hoffmann, F., Müller, B., Bohn, F., Dressler, G., Groeneveld, J., Klassert, C., Martin, R., Schlüter, M.,
John, F., Klassert, C., Lauf, T., Others, 2017. Theoretical foundations of human Schulze, J., Weise, H., Schwarz, N., Oct. 2013. Describing human decisions in agent-
decision-making in agent-based land use models–A review. Environ. Model. Software based models – ODD +D, an extension of the ODD protocol. Environ. Model.
87, 39–48. Software 48, 37–48.
Guillaume, J.H.A., Jakeman, J.D., Marsili-Libelli, S., Asher, M., Brunner, P., Croke, B., National Research Council, Jul. 2012. Assessing the Reliability of Complex Models:
Hill, M.C., Jakeman, A.J., Keesman, K.J., Razavi, S., Stigter, J.D., Sep. 2019. Mathematical and Statistical Foundations of Verification, Validation, and
Introductory overview of identifiability analysis: a guide to evaluating whether you Uncertainty Quantification. National Academies Press.
have the right type of data for your modeling purpose. Environ. Model. Software Olalotiti-Lawal, F., Datta-Gupta, A., Others, 2015. A multi-objective Markov chain Monte
119, 418–432. Carlo approach for history matching and uncertainty quantification. In: SPE Annual
Haider, L.J., Boonstra, W.J., Peterson, G.D., Schlüter, M., Jan. 2018. Traps and Technical Conference and Exhibition. onepetro.org.
sustainable development in rural areas: a review. World Dev. 101, 311–321. Oreskes, N., Shrader-Frechette, K., Belitz, K., Feb. 1994. Verification, validation, and
Hansen, J., Hellin, J., Rosenstock, T., Fisher, E., Cairns, J., Stirling, C., Lamanna, C., van confirmation of numerical models in the Earth sciences. Science 263 (5147),
Etten, J., Rose, A., Campbell, B., Jun. 2019. Climate risk management and rural 641–646.
poverty reduction. Agric. Syst. 172, 28–46. O’Sullivan, D., Evans, T., Manson, S., Metcalf, S., Ligmann-Zielinska, A., Bone, C., 2016.
Hansen, J.W., Mason, S.J., Sun, L., Tall, A., Apr. 2011. Review of seasonal climate Strategic directions for agent-based modeling: avoiding the YAAWN syndrome.
forecasting for agriculture in sub-Saharan Africa. Exp. Agric. 47 (2), 205–240. J. Land Use Sci. 11 (2), 177–187.
Harrison, K.W., Dumas, R.D., Solano, E., Barlaz, M.A., Brill Jr., E.D., Ranjithan, S.R., Park, H.-Y., Datta-Gupta, A., King, M.J., 2013. Handling conflicting multiple objectives
2001. Decision support tool for life-cycle-based solid waste management. J. Comput. using Pareto-based evolutionary algorithm for history matching of reservoir
Civ. Eng. 15 (1), 44–58. performance. In: SPE Reservoir Simulation Symposium. onepetro.org.
Hartig, F., Calabrese, J.M., Reineking, B., Wiegand, T., Huth, A., Aug. 2011. Statistical Parker, Dawn C., Manson, Steven M., Janssen, Marco A., Hoffmann, Matthew J.,
inference for stochastic simulation models–theory and application. Ecol. Lett. 14 (8), Deadman, Peter, 2003. Multi-Agent Systems for the Simulation of Land-Use and
816–827. Land-Cover Change: A Review. Annals of the Association of American Geographers
Hornberger, G.M., Spear, R.C., 1981. Approach to the preliminary analysis of 93 (2). Association of American Geographers, 314–37.
environmental systems. J. Environ. Mgmt. 12 (1), 7–18. Parker, D.C., Meretsky, V., Feb. 2004. Measuring pattern outcomes in an agent-based
Huber, R., Bakker, M., Balmann, A., Berger, T., Bithell, M., Brown, C., Grˆet-Regamey, A., model of edge-effect externalities using spatial metrics. Agric. Ecosyst. Environ. 101
Xiong, H., Le, Q.B., Mack, G., Meyfroidt, P., Millington, J., Müller, B., Polhill, J.G., (2), 233–250.
Sun, Z., Seidl, R., Troost, C., Finger, R., Nov. 2018. Representation of decision- Platt, J.R., 1964. Strong inference. Science 146 (3642), 347–353.
making in European agricultural agent-based models. Agric. Syst. 167, 143–160. Polasky, Stephen, Carpenter, Stephen R., Folke, Carl, Keeler, Bonnie, 2011. Decision-
Kasprzyk, J.R., Nataraj, S., Reed, P.M., Lempert, R.J., Apr. 2013. Many objective robust Making under Great Uncertainty: Environmental Management in an Era of Global
decision making for complex environmental systems undergoing change. Environ. Change. Trends in Ecology & Evolution 26 (8), 398–404.
Model. Software 42, 55–71. Reed, P.M., Hadka, D., Herman, J.D., Kasprzyk, J.R., Kollat, J.B., Jan. 2013. Evolutionary
Kaufman, B.E., Mar. 1990. A new theory of satisficing. J. Behav. Econ. 19 (1), 35–51. multiobjective optimization in water resources: the past, present, and future. Adv.
Khatami, S., Peel, M.C., Peterson, T.J., Western, A.W., 2019. Equifinality and Flux Water Resour. 51, 438–456.
Mapping: a new approach to model evaluation and process representation under Robinson, S., Meijl, H., Willenbockel, D., Valin, H., Fujimori, S., Masui, T., Sands, R.,
uncertainty. Water Resour. Res. 55, 2. Wise, M., Calvin, K., Havlik, P., Others, 2014. Comparing supply-side specifications
Klabunde, A., Willekens, F., Feb. 2016. Decision-making in agent-based models of in models of global agriculture and the food system. Agric. Econ. 45 (1), 21–35.
migration: state of the art and challenges. Eur. J. Popul. 32, 73–97. Schlüter, M., Baeza, A., Dressler, G., Frank, K., Groeneveld, J., Jager, W., Janssen, M.A.,
Komuro, R., Ford, E.D., Reynolds, J.H., Aug. 2006. The use of multi-criteria assessment in McAllister, R.R.J., Müller, B., Orach, K., Schwarz, N., Wijermans, N., Jan. 2017.
developing a process model. Ecol. Model. 197 (3), 320–330. A framework for mapping and comparing behavioural theories in models of social-
Kremmydas, D., Athanasiadis, I.N., Rozakis, S., 2018. A review of Agent Based Modeling ecological systems. Ecol. Econ. 131 (Suppl. C), 21–35.
for agricultural policy evaluation. Agric. Syst. 164, 95–106. Schlüter, M., Müller, B., Frank, K., 2019a. The potential of models and modeling for
Latombe, G., Parrott, L., Fortin, D., May 2011. Levels of emergence in individual based social-ecological systems research: the reference frame ModSES. Ecol. Soc. 24 (1).
¨
models: coping with scarcity of data and pattern redundancy. Ecol. Model. 222 (9), Schlüter, M., Orach, K., Lindkvist, E., Martin, R., Wijermans, N., Bodin, O., Boonstra, W.
1557–1568. J., 2019b. Toward a methodology for explaining and theorizing about social-
Law, A.M., 2008. Simulation Modeling and Analysis, fourth ed., vol. 4. McGraw-Hill, ecological phenomena. Current Opinion in Environmental Sustainability 39, 44–53.
New York. Schmidt, Philip J., Emelko, Monica B., Thompson, Mary E., 2020. Recognizing Structural
Lecl`ere, D., Havlík, P., Fuss, S., Schmid, E., Mosnier, A., Walsh, B., Valin, H., Herrero, M., Nonidentifiability: When Experiments Do Not Provide Information About Important
Khabarov, N., Obersteiner, M., Dec. 2014. Climate change induced transformations Parameters and Misleading Models Can Still Have Great Fit. Risk Analysis: An
of agricultural systems: insights from a global model. Environ. Res. Lett. 9 (12), Official Publication of the Society for Risk Analysis 40 (2), 352–69.
124018. Schmolke, A., Thorbek, P., DeAngelis, D.L., Grimm, V., Aug. 2010. Ecological models
Lee, J.-S., Filatova, T., Ligmann-Zielinska, A., Hassani-Mahmooei, B., Stonedahl, F., supporting environmental decision making: a strategy for the future. Trends Ecol.
Lorscheid, I., Voinov, A., Polhill, J.G., Sun, Z., Parker, D.C., 2015. The complexities Evol. 25 (8), 479–486.
of agent-based modeling output analysis. J. Artif. Soc. Soc. Simulat. 18 (4), 4. Schulze, J., Müller, B., Groeneveld, J., Grimm, V., Others, 2017. Agent-based modelling
Lempert, R.J., May 2002. A new decision sciences for complex systems. Proc. Natl. Acad. of social-ecological systems: achievements, challenges, and a way forward. J. Artif.
Sci. U.S.A. 99 (Suppl. 3), 7309–7313. Soc. Soc. Simulat. 20 (2), 1–8.
Lempert, R.J., Jul. 2003. Shaping the Next One Hundred Years: New Methods for Schwartz, P., Feb. 2012. The Art of the Long View: Planning for the Future in an
Quantitative, Long-Term Policy Analysis. Rand Corporation. Uncertain World. Crown.
Ligmann-Zielinska, A., Kramer, D.B., Spence Cheruvelil, K., Soranno, P.A., Oct. 2014. Simon, H.A., Feb. 1955. A behavioral model of rational choice. Q. J. Econ. 69 (1),
Using uncertainty and sensitivity analyses in socioecological agent-based models to 99–118.
improve their analytical performance and policy relevance. PloS One 9 (10), Singh, G., Deb, Dr. K., 2006. Comparison of multi-modal optimization algorithms based
e109779. on evolutionary algorithms. In: Proceedings of the 8th Annual Conference on Genetic
Ligmann-Zielinska, A., Church, R.L., Jankowski, P., Jun. 2008. Spatial optimization as a and Evolutionary Computation. GECCO ’06. ACM, New York, NY, USA,
generative technique for sustainable multiobjective land-use allocation. Int. J. pp. 1305–1312.
Geogr. Inf. Sci. 22 (6), 601–622. Singh, R., Worku, M., Bogale, S., Cullis, A., Adem, A., Irwin, B., Lim, S., Bosi, L.,
Liu, J., Dietz, T., Carpenter, S.R., Alberti, M., Folke, C., Moran, E., Pell, A.N., Venton, C.C., 2016. Reality of resilience: perspectives of the 2015-16 drought in
Deadman, P., Kratz, T., Lubchenco, J., Ostrom, E., Ouyang, Z., Provencher, W., Ethiopia. BRACED Resilience Intel (6), 1–28.
Redman, C.L., Schneider, S.H., Taylor, W.W., Sep. 2007. Complexity of coupled Smith, P., Beven, K.J., Tawn, J.A., Aug. 2008. Informal likelihood measures in model
human and natural systems. Science 317 (5844), 1513–1516. assessment: theoretic development and investigation. Adv. Water Resour. 31 (8),
Magliocca, N.R., Ellis, E.C., Nov. 2016. Evolving human landscapes: a virtual laboratory 1087–1100.
approach. J. Land Use Sci. 11 (6), 642–671. Stonedahl, F., Wilensky, U., 2010. Evolutionary robustness checking in the artificial
Magliocca, N.R., Ellis, E.C., Allington, G.R.H., de Bremond, A., Dell’Angelo, J., Mertz, O., anasazi model. In: AAAI Fall Symposium: Complex Adaptive Systems. aaai.org,
Messerli, P., Meyfroidt, P., Seppelt, R., Verburg, P.H., May 2018. Closing global pp. 120–129.
knowledge gaps: producing generalized knowledge from case studies of social- Sun, Z., Lorscheid, I., Millington, J.D., Lauf, S., Magliocca, N.R., Groeneveld, J., Balbi, S.,
ecological systems. Global Environ. Change 50, 1–14. Nolzen, H., Müller, B., Schulze, J., Buchmann, C.M., Dec. 2016. Simple or
Magliocca, N.R., van Vliet, J., Brown, C., Evans, T.P., Houet, T., Messerli, P., Messina, J. complicated agent-based models? A complicated issue. Environ. Model. Software 86,
P., Nicholas, K.A., Ornetsmüller, C., Sagebiel, J., Schweizer, V., Verburg, P.H., 56–67.
Yu, Q., Oct. 2015. From meta-studies to modeling: using synthesis knowledge to Thiele, J.C., Kurth, W., Grimm, V., 2014. Facilitating parameter estimation and
build broadly applicable process-based land change models. Environ. Model. sensitivity analysis of agent-based models: a cookbook using NetLogo and R. J. Artif.
Software 72, 10–20. Soc. Soc. Simulat. 17 (3), 11.
Miller, B.L., Shaw, M.J., 1996. Genetic algorithms with dynamic niche sharing for Tittonell, P., Apr. 2014. Livelihood strategies, resilience and transformability in African
multimodal function optimization. In: Proceedings of IEEE International Conference agroecosystems. Agric. Syst. 126, 3–14.
on Evolutionary Computation. IEEE, pp. 786–791.
21

T.G. Williams et al. E n v i r o n m e n t a l M o d e l l i n g a n d S o f t w a r e 134(2020)104831
Touhidul Mustafa, S., Nossent, J., Ghysels, G., Huysmans, M., Feb. 2020. Integrated Walter, E., May 2014. Identifiability of Parametric Models. Elsevier.
Bayesian Multi-model approach to quantify input, parameter and conceptual model Wang, M., White, N., Grimm, V., Hofman, H., Doley, D., Thorp, G., Cribb, B., Wherritt, E.,
structure uncertainty in groundwater modeling. Environ. Model. Software 104654. Han, L., Wilkie, J., Hanan, J., Apr. 2018. Pattern-oriented modelling as a novel way
Turley, M.C., Ford, E.D., Sep. 2009. Definition and calculation of uncertainty in to verify and validate functional-structural plant models: a demonstration with the
ecological process models. Ecol. Model. 220 (17), 1968–1983. annual growth module of avocado. Ann. Bot. 121 (5), 941–959.
van Vliet, J., Bregt, A.K., Brown, D.G., van Delden, H., Heckbert, S., Verburg, P.H., Aug. Wiegand, T., Jeltsch, F., Hanski, I., Grimm, V., 2003. Using pattern-oriented modeling for
2016. A review of current calibration and validation practices in land-change revealing hidden information: a key for reconciling ecological theory and
modeling. Environ. Model. Software 82, 174–182. application. Oikos 100 (2), 209–222.
Verburg, P.H., Dearing, J.A., Dyke, J.G., Leeuw, S.v. d., Seitzinger, S., Steffen, W., Williams, T.G., Guikema, S.D., Brown, D.G., Agrawal, A., Jun. 2020. Resilience and
Syvitski, J., Jul. 2016. Methods and approaches to modelling the Anthropocene. equity: quantifying the distributional effects of resilience-enhancing strategies in a
Global Environ. Change 39, 328–340. smallholder agricultural system. Agric. Syst. 182, 102832.
Vermeulen, S.J., Aggarwal, P.K., Ainslie, A., Angelone, C., Campbell, B.M., Challinor, A. Windrum, P., Fagiolo, G., Moneta, A., 2007. Empirical validation of agent-based models:
J., Hansen, J.W., Ingram, J.S.I., Jarvis, A., Kristjanson, P., Lau, C., Nelson, G.C., alternatives and prospects. J. Artif. Soc. Soc. Simulat. 10 (2), 8.
Thornton, P.K., Wollenberg, E., Jan. 2012. Options for support to agriculture and Yen, H., Wang, X., Fontane, D.G., Harmel, R.D., Arabi, M., Apr. 2014. A framework for
food security under climate change. Environ. Sci. Pol. 15 (1), 136–144. propagation of uncertainty contributed by parameterization, input data, model
Vrugt, J.A., Jan. 2016. Markov chain Monte Carlo simulation using the DREAM software structure, and calibration/validation data in watershed modeling. Environ. Model.
package: theory, concepts, and MATLAB implementation. Environ. Model. Software Software 54, 211–221.
75, 273–316. Zechman, E.M., Ranjithan, S.R., Oct. 2004. An evolutionary algorithm to generate
Vrugt, J.A., Beven, K.J., Apr. 2018. Embracing equifinality with efficiency: limits of alternatives (EAGA) for engineering optimization problems. Eng. Optim. 36 (5),
Acceptability sampling using the DREAM(LOA) algorithm. J. Hydrol. 559, 954–971. 539–553.
Vrugt, J.A., Ter Braak, C.J.F., Clark, M.P., Hyman, J.M., Robinson, B.A., 2008. Treatment Ziervogel, G., Bithell, M., Washington, R., Downing, T., 2005. Agent-based social
of input uncertainty in hydrologic modeling: doing hydrology backward with simulation: a method for assessing the impact of seasonal climate forecast
Markov chain Monte Carlo simulation. Water Resour. Res. 44 (12). applications among smallholder farmers. Agric. Syst. 83 (1), 1–26.
Vrugt, J.A., ter Braak, C.J.F., Gupta, H.V., Robinson, B.A., Oct. 2009. Equifinality of
formal (DREAM) and informal (GLUE) Bayesian approaches in hydrologic modeling?
Stoch. Environ. Res. Risk Assess. 23 (7), 1011–1026.
22