Ecology Letters

LETTER

Calibrated Ecosystem Models Cannot Predict the
Consequences of Conservation Management Decisions
Larissa Lubiana Botelho1,2

  |  Cailan Jeynes- Smith1

  |  Sarah A. Vollert1,3

  |  Michael Bode1,2

1School of Mathematical Sciences, Queensland University of Technology, Brisbane, Queensland, Australia  |  2Securing Antarctica's Environmental
Future, School of Mathematical Sciences, Queensland University of Technology, Brisbane, Queensland, Australia  |  3Centre for Data Science, Queensland
University of Technology, Brisbane, Queensland, Australia

Correspondence: Larissa Lubiana Botelho (larissa.lubianabotelho@hdr.qut.edu.au)

Received: 18 April 2024  |  Revised: 12 November 2024  |  Accepted: 19 November 2024

Editor: Carl Boettiger

Funding: This work was supported by ARC SRIEAS Grant SR200100005 Securing Antarctica’s Environmental Future, ARC Discovery Early Career
Researcher Award DE200100683, Queensland University of Technology Centre for Data Science and Australian Government Research Training Program.

Keywords: decision support | ecological forecasting | ecosystem modelling | microcosms | uncertainty analysis

ABSTRACT
Ecosystem  models  are  often  used  to  predict  the  consequences  of  management  interventions  in  applied  ecology  and  conser-
vation.  These  models  are  often  high- dimensional  and  nonlinear,  yet  limited  data  are  available  to  calibrate  or  validate  them.
Consequently, their utility as decision- support tools is unclear. In this paper, we calibrate ecosystem models to time series data
from 110 different experimental microcosm ecosystems, each containing three to five interacting species. Then, we assess their
ability to predict the consequences of management interventions. Our results show that for each time series dataset, multiple
divergent parameter sets offer equivalent, good fits. However, these models have poor predictive accuracy when forecasting fu-
ture dynamics or when predicting how the ecosystem will respond to management intervention. Closer inspection reveals that
the models fail because calibration cannot determine the nature of the interspecific interactions. Our findings question whether
ecosystem models can support applied ecological decision- making when calibrated against real- world datasets.

1   |   Introduction

A  primary  goal  of  applied  ecological  modelling  is  to  provide
accurate and actionable predictions about how ecosystems will
respond  to  management  actions  (Levins  1974;  Lindenmayer
et  al.  2018).  Accurate  predictions  can  help  managers  make
the  most  of  limited  resources  and  avoid  unintended  outcomes
(McDonald- Madden  et  al.  2016;  Geary  et  al.  2020).  Therefore,
ecosystem models are frequently used to support conservation
management decisions in two ways. First, these models can be
used to provide quantitative predictions of the future ecosystem
states (Ives et al. 2003; Adams et al. 2020). Second, the structure
of these models can provide a mechanistic explanation for the

ecosystem  dynamics,  offering  causal  explanations  for  positive
and negative outcomes (Lindenmayer et al. 2018).

Ecosystem models, formulated as systems of differential equa-
tions  and  parameterised  using  data,  have  been  used  to  sup-
port a range of ecological management decisions. Applications
range  across  invasive  species  management  (Langseth,  Rogers,
and  Zhang  2012;  Arias- González  et  al.  2011;  Liao,  Xavier,
and  Zhu  2020),  threatened  species  reintroductions  (Hunter
et  al.  2015),  climate  change  and  cumulative  impacts  (Tulloch
et al. 2018; Bozec et al. 2022), fishery management (Plagányi and
Butterworth 2004; Marshall et al. 2019) and the introduction of
novel biocontrol agents (Solé, Estrada, and Garcia- Ladona 2006).

© 2024 John Wiley & Sons Ltd.

Ecology Letters, 2025; 28:e70034
https://doi.org/10.1111/ele.70034

1 of 10

In  particular,  several  examples  illustrate  how  ecosystem  mod-
els  are  applied  to  describe  the  abundance  of  different  species
(or groups of species) and their interactions and to forecast the
effects  of  different  management  actions  by  applying  perturba-
tions  to  the  model:  large  ecosystem  models  were  used  to  de-
cide whether threatened species should be reintroduced to the
Australian  mainland  (Baker  et  al.  2019;  Peterson  et  al.  2021;
Hunter et al. 2015); the ATLANTIS ecosystem model was cal-
ibrated  to  the  Gulf  of  Mexico  to  evaluate  the  effects  of  fishery
closures following the Deepwater Horizon oil spill (Ainsworth
et al. 2018); finally, a wetland ecosystem model was parameter-
ised with field data to determine whether invasive plants could
be  removed  without  negatively  impacting  an  endangered  bird
species (Lampert et al. 2014).

Although largely used in the literature and to support decision-
making, these types of ecosystem model face several challenges
as  predictive  tools.  Ecosystems  are  complex,  containing  large
numbers  of  components  (e.g.,  species  and  abiotic  components)
that  are  connected  by  a  dense  web  of  nonlinear  interactions.
Describing,  parameterising  and  predicting  the  dynamics  of
such systems are difficult (Beckage, Gross, and Kauffman 2011;
May 1973; Boit et al. 2012), to put it mildly. Even for short- term
forecasts, ecosystem models require a precise understanding of
the  model  structure  (Wood  and  Thomas  1999),  parameter  val-
ues  (Baker,  Bode,  and  McCarthy  2016;  Novak  et  al.  2011)  and
initial  conditions  (May  1976).  Considerable  amounts  of  data
are required to estimate these components. Ecosystem models
are often calibrated using time series abundance data of a sub-
set of species in a community (Adams et al. 2020; Liao, Xavier,
and  Zhu  2020;  Novak  et  al.  2011;  Schooler  et  al.  2011;  Saade
et  al.  2022;  Rosenbaum  and  Fronhofer  2023;  Maynard,  Miller,
and  Allesina  2020).  However,  these  data  are  generally  noisy,
short,  sparsely  sampled  and  unreplicated  (Geary  et  al.  2020;
Adams et al. 2020; Liao, Xavier, and Zhu 2020; White et al. 2019).

Claims  that  ecosystem  models  can  offer  useful  predictions  for
conservation  management  are  often  based  on  in  silico  analy-
ses,  where  models  are  calibrated  to  synthetic  data  (i.e.,  time
series  generated  by  computer  simulation)  (Ives  et  al.  2003;
Adams et al. 2020; Certain, Barraquand, and Gårdmark 2018).
However,  the  results  of  these  analyses  will  tend  to  overstate
the predictive power of ecosystem models (Wunder et al. 2008;
Zurell et al. 2010). By fitting the time series data with precisely
the same ecosystem model used to create it, they assume that the
modeller understands the ecosystem perfectly. This ignores the
effects of model misspecification, which can be very large (Hill
et  al.  2007;  Wood  2001;  Wood  and  Thomas  1999).  Even  in  sil-
ico analyses that allow for multiple alternative models, or which
withhold  the  true  model,  will  likely  overestimate  the  stability,
linearity and predictability of ecosystem dynamics (Sturludottir
et al. 2018). A more rigorous test of ecosystem models would cal-
ibrate them using data from real ecosystems.

In this paper, we use existing empirical data from microcosm ex-
periments to provide a rigorous test of the Lotka–Volterra models
as decision- support tools for ecosystem management. Our find-
ings  are  pessimistic.  First,  the  different  parameter  sets  produce
inaccurate forecasts, even in the short term. Second, they make
ambiguous  predictions  about  how  ecosystems  will  respond  to
management  actions.  Finally,  the  calibrated  models  cannot  be

used to infer ecosystem interactions from the data. Therefore, our
results  suggest  that  caution  is  necessary  when  using  calibrated
ecosystem models to support management decisions.

2   |   Materials and Methods

2.1   |   Overview

Ecosystem  models  are  often  used  to  support  decision- making
by forecasting the consequences of perturbing the abundance of
particular  species.  For  example,  conservation  managers  might
want to reduce the abundance of an invasive predator and use an
ecosystem model to predict the benefits for an endangered prey
(Courchamp, Langlais, and Sugihara 1999; Harvey et al. 2003).
Fishery managers might consider increasing the harvest quota
for a commercially valuable species and use an ecosystem model
to predict the consequences for other species in the ecosystem
(Harvey et al. 2003).

To make such predictions, a manager could first collate time se-
ries data on the abundance of species in the ecosystem. These
time series could then be used to calibrate an ecosystem model,
comprising  a  set  of  coupled  differential  equations  that  repre-
sent  each  of  the  observed  species.  Finally,  they  would  use  the
calibrated  ecosystem  model  to  predict  the  response  of  import-
ant species in the ecosystem to a novel press perturbation that
affects  the  perturbed  species.  This  is  the  basic  approach  used
by  previous  evaluations  of  ecosystem  models  (Ives  et  al.  2003;
Adams et al. 2020; Liao, Xavier, and Zhu 2020; Monsalve- Bravo
et al. 2022); in this paper, we follow the same procedure using
experimental microcosm data.

2.2   |   Experimental Microcosm Time Series Data

Pennekamp et al. (2018) created and shared a dataset that con-
tains  time  series  from  multiple  microcosm  ecosystems.  Each
dataset reports the abundance of up to five interacting unicel-
lular aquatic ciliate species. The microcosms experiments were
run for 40 days under controlled conditions, and the abundance
of each species was estimated 19 times over the duration of the
experiment  using  video  sampling.  While  this  produces  a  mea-
sure of abundance that is more accurate than most field ecology
studies, the data still include some amount of sampling error.

From  the  full  set  of  experiments,  we  omit  those  microcosms
containing  Tetrahymena  thermophila,  which  rapidly  declined
under  all  conditions,  and  cannot  be  considered  a  viable  spe-
cies  (Maynard,  Miller,  and  Allesina  2020).  We  also  exclude
datasets with two or fewer species to focus on ecosystems with
more  complex  dynamics.  This  leaves  110  different  time  series.
Although the dataset contains duplicates of some microcosms,
we fit the time series individually to replicate the data available
to conservation decision- makers.

2.3   |   Calibrating the Ecosystem Model

Generalised  Lotka–Volterra  models  are  commonly  used  to
describe  ecosystem  dynamics  (Liao,  Xavier,  and  Zhu  2020;

2 of 10

Ecology Letters, 2025

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons LicenseRosenbaum  and  Fronhofer  2023;  Maynard,  Miller,  and
Allesina 2020; Pennekamp et al. 2018; Fronhofer et al. 2015) and
to predict the consequences of management actions in applied
ecology (Geary et al. 2020; Baxter et al. 2008; Caut et al. 2007;
Sahasrabudhe  and  Motter  2011).  We  therefore  fit  models  with
this form:

1
ni

dni
dt

= ri + ∑

Se
j=1

aijnj − pi(t)

(1)

In Equation (1), Se is the total number of species in experiment
e, and ni is the modelled abundance of species i. To calibrate this
model, we need to estimate the intrinsic growth rate of each spe-
cies ri; the per capita influence of species  j on species i, aij; and
the  initial  abundance  of  each  species, ni(t = 0).  The  final  term
on  the  right- hand  side,  pi(t),  is  used  to  simulate  the  effects  of
a  conservation  action.  We  constrain  growth  rates  to  be  posi-
tive, as all species were able to increase from low abundance in
monocultures.

Following  Rosenbaum  and  Fronhofer  (2023),  we  identify  pa-
rameter  sets  that  provide  close  fits  to  the  abundance  time  se-
ries,  using  a  gradient  descent  method  that  minimises  the  sum
of squared deviations (SSDs) between the observations and the
predictions.  Given  the  high  dimensionality  of  the  model  (e.g.,
15 parameters for three species and 35 parameters for five spe-
cies), we expect that more than one set of parameters will offer a
good- fit to the data. Visually, this is certainly the case (Figure 1).
Choosing any single one of these parameters sets as the unique
best- fit, simply because it provides a marginally better fit than
the others would place too much emphasis on our choice of fit
statistic, our fitting algorithm and our dataset. We therefore re-
peatedly apply our search from multiple initial conditions until
we identify 500 best local fits to each of the 110 microcosm ex-
periments. For our analyses, we use the parameter sets associ-
ated with the top 10% of SSD values.

To test the robustness of our conclusions to our modelling and
calibration choices, we repeat the analyses using several alter-
natives. To explore whether more complex models could provide
better guidance, we calibrate an ecosystem model that also con-
tains  higher- order  (i.e.,  indirect)  interaction  terms.  To  ensure
that our results are not specific to our calibration approach, we
re- fit the models using likelihood rather than SSD and formally
consider  alternative  model  structures  using  Lasso  and  AIC
model selection methods. Finally, we also consider the effects of
a priori constraints on the model parameter values by relaxing
our  assumption  that  the  growth  rates  must  be  positive.  These
approaches  are  all  discussed  in  more  detail  in  the  Supporting
Information.

2.4   |   Ecosystem Model Validation

To  test  their  predictive  accuracy,  we  calibrate  the  ecosystem
model using the first 18 data points in the time series and then
use these parameter sets to forecast the abundances of each spe-
cies at the end of the experiment. Specifically, we test whether
any  of  the  calibrated  models  can  accurately  forecast  the t = 19
abundance of all species.

FIGURE 1    |    Example fits to a single four- species microcosm ecosys-
tem  from  the  dataset.  Blue  lines  show  four  different  models  that  pro-
vide equivalently good fits to the observed time series data (shown with
black circles), according to our criterion.

We then compare the ecosystem models' predictive performance
by  comparing them to five simple null models  that include no
mechanistic  description  of  the  ecosystem  interactions:  a  null
model in which we assume that each species abundance will not
change in the final timestep, i.e., ni(t = 19) = ni(t = 18); a zero-
order model where we assume all species have constant abun-
dance across the time series; a linear model; a quadratic model;
and an exponential model (see Supporting Information).

2.5   |   Predicting Responses to Conservation Action

Decision- makers  are  mostly  interested  in  predicting  how  par-
ticular  species  in  an  ecosystem  will  respond  to  planned  inter-
ventions, compared to a counterfactual of non- intervention. On
Australia's Hermite Island, for example, conservation managers
planned  to  eradicate  invasive  cats,  but  wanted  to  predict  how
this would affect the abundance of two native marsupial species
(Helmstedt et al. 2016). On California's Channel Islands, man-
agers needed to predict how endemic island foxes would respond
to the eradication of invasive pigs (Courchamp, Woodroffe, and
Roemer  2003).  Note  that  these  predictions  are  qualitative—
managers principally want to ensure that there are no negative
effects on a threatened species. This is a less stringent require-
ment  than  a  quantitative  prediction,  such  as  the  magnitude
of  the  change  in  abundance.  Indeed,  analyses  of  ecological

3 of 10

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons Licensemodels  using  synthetic  data  conclude  that  they  are  better  able
to make qualitative predictions (Adams et al. 2020; McCarthy,
Andelman, and Possingham 2003).

To  be  useful,  our  calibrated  ecosystem  models  need  to  pro-
vide  relatively  unambiguous  qualitative  predictions  (Adams
et al. 2020; Peterson et al. 2021). For example, an overwhelming
majority  of  the  models  agree  that  a  planned  perturbation  will
not decrease the abundance of a threatened species. By contrast,
if  half  of  the  models  predict  an  increase,  while  the  other  half
predict a decrease, then the models would not be useful.

We  simulate  interventions  using  a  negative  press  perturbation
on  a  single  species  in  the  ecosystem  model  by  increasing  the
value of pi(t) in Equation (1) from zero to two after the end of the
observed time series (when t > 19). Because the parameters vary
between  models,  the  net  effect  of  this  perturbation  on  the  tar-
get species also varies. On average, it reduces the target species'
abundance by more than 50% in the first timestep and drives it
to  extinction  within  two  timesteps.  For  each  of  the  calibrated
ecosystem  models,  we  simulate  the  abundances  of  all  species,
both  with  and  without  this  perturbation,  for  one  additional
timestep. We repeat this process in all 110 microcosms, target-
ing each species with the perturbation in turn. If 85% or more of
the best- fit ecosystem models make the same qualitative predic-
tion, we call the model predictions ‘unambiguous’.

2.6   |   Inferring Ecosystem Interactions

< 0, aji

< 0)  or  predator–prey  (aij

Calibrated  ecosystem  models  can  allow  ecologists  to  infer  the
types of interactions between species in the ecosystem. For each
of our fitted models, we classify the relationships between each
> 0),  competitive
pair  of  species  as  either  mutualist  (aij
< 0).  To  be  useful,
(aij
these  inferences  also  need  to  be  unambiguous.  For  example,
we would consider it useful if the calibrated ecosystem models
all  agree  that  species  i  and  species  j  compete.  For  each  of  the
species'  interactions  seen  in  each  microcosm,  we  therefore  re-
port  the  proportion  of  agreement  shown  across  the  calibrated
models.

> 0, aji

> 0, aji

3   |   Results

3.1   |   Model Fitting

The 500 calibrated Lotka–Volterra models for each of the time
series  provide  visually  equivalent  fits  (Figure  1)  and  produce
comparable fit statistics (Figure S1). The calibrated models cap-
ture the trends in each species' abundance but do not attempt to
match every abundance estimate.

Each  microcosm  can  be  fit  by  parameter  sets  that  have  either
very  similar,  or  very  different,  parameter  estimates.  Figure  2
shows an example of this: from among the 500 best- fit models,
we have selected four (two in blue and two in red) that provide
visually and statistically good fits to a three- species microcosm
dataset.  The  two  blue  parameter  sets  are  very  similar  (their
Pearson's correlation coefficient is 𝜌 = 0.9). By contrast, the pa-
rameter sets of the orange models are very different (𝜌 = − 0.25).

The  predictions  made  by  these  four  different  calibrated  mod-
els are surprising. Despite their similar parameter sets, the two
blue  models  make  quite  different  post- perturbation  forecasts
for  species  1  and  2.  By  contrast,  the  two  orange  models  make
similar  predictions,  despite  the  dramatic  differences  in  their
parameter  values.  This  indicates  the  complexity  of  the  param-
eter–prediction  relationship  and  highlights  the  flexibility  of
high- dimensional  ecosystem  models  like  the  Lotka–Volterra
equations.

3.2   |   Ecosystem Model Validation

While the ecosystem models provide close agreement with the
observed  datasets,  they  perform  poorly  in  validation  analy-
ses (see, e.g., Figure S2). We set our expectations low—assess-
ing  only  whether  the  calibrated  ecosystem  models  can  predict
the  abundance  of  all  species  within  ± 25 %  of  their  true  val-
ues. Across all microcosm datasets, no model is able to predict
all  species  populations  simultaneously  within  this  accuracy
(Figure S4).

Simple  null  models  provide  predictive  accuracy  comparable
to  our  fitted  ecosystem  models  (see  Supporting  Information).
In  particular,  the  Lotka–Volterra  models  have  a  higher  rela-
tive error than the null model, which assume that populations
abundances  are  unchanged  from  the  previous  timestep;  their
error also has larger variance (see Figure S5). While the Lotka–
Volterra  models  outperform  the  zero- order  null  models,  they
have  comparable  predictive  capabilities  to  simple  linear  and
quadratic  models  (see  Figure  S6).  Exponential  models  led  to
more accurate predictions than the fitted Lotka–Volterra mod-
els (see Figure S7).

3.3   |   Predicting Responses to Conservation
Actions

The calibrated ecosystem models cannot agree on how species
will  respond  to  conservation  actions.  Specifically,  they  cannot
reliably  predict  if  other  species  in  the  system  will  be  better  or
worse off following a press perturbation to a single species, com-
pared to a scenario in which no perturbation occurs.

Figure  3a  shows  the  results  for  a  randomly  selected  (but  rep-
resentative) five- species ecosystem. The 500 calibrated models
agree that a negative press perturbation on a particular species
will  negatively  affect  the  abundance  of  that  species  (i.e.,  the
diagonal  elements  of  the  figure).  However,  the  predictions  are
ambiguous for almost all the other predictions (the off- diagonal
elements).  Figure  3b  shows  how  often  the  calibrated  models
agree  for  all  combinations  of  perturbed  species  and  response
species, across all 110 microcosms. For 91% of perturbations, the
ecosystem models return ambiguous predictions.

3.4   |   Inferring Species Interactions

Finally, the calibrated ecosystem models do not agree on the
nature  of  the  interactions  between  species.  Figure  4  shows
that  the  models  unambiguously  identify  a  particular  type  of

4 of 10

Ecology Letters, 2025

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons LicenseFIGURE 2    |    Comparison of four different calibrated ecosystem models for a three- species microcosm. All models provide equivalently good fits to
the datasets. The two blue models have very similar parameter sets (panel a) but divergent forecasts (panels b–d). The two orange models have very
different parameter sets (panel e) but congruent predictions (panels f–h).

interspecific  relationship  in  fewer  than  1%  of  relationships.
In  many  cases,  the  500  best- fit  parameter  sets  are  split  be-
tween  an  interaction  being  competitive,  predator–prey  and
mutualistic.

This  overall  poor  performance  is  not  resolved  by  a  range
of  changes  to  our  ecosystem  model  or  calibration  methods.
We  first  consider  a  structurally  different  ecosystem  model
with  additional  complexity—specifically,  one  that  allows  for
higher- order interactions among groups of species (Letten and
Stouffer 2019; AlAdwani and Saavedra 2019). We then consider
the effects of relaxing our a priori qualitative constraints on the
model  parameters,  specifically  that  the  species  growth  rates

are all strictly positive. Finally, we calibrated the models using
likelihood methods rather than SSD and applied two model se-
lection methods—Lasso and AIC—to reduce overfitting. None
of  these  changes  affected  either  our  inability  to  predict  the
ecosystem  dynamics  or  resolved  the  high  levels  of  ambiguity
about the nature of the species interactions (see the Supporting
Information for details and results on each variant).

4   |   Discussion

Narrowly  interpreted,  our  results  demonstrate  that  the  cali-
brated Lotka–Volterra ecosystem models cannot unambiguously

5 of 10

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons LicenseFIGURE 3    |    Inconsistent predicted responses to a press perturbation. Panel (a) shows the consistency of responses to simulated press perturba-
tions for a single exemplar five- species ecosystem. A square is coloured green if 85% of the calibrated models agree on how the column species will
respond to a negative press perturbation to the row species. The square is grey if the response is ambiguous. Panel (b) shows the same data, compiled
across all 110 microcosms. For 91% of simulated perturbations, the set of calibrated models cannot make unambiguous predictions.

predict the consequences of press perturbations to experimental
microcosms, nor infer the nature of species interactions in those
ecosystems. For each of the microcosms we analyse, hundreds
of  different  fitted  models  can  accurately  and  equally  replicate
the observed time series data. Despite their equivalent fits, these
parameter sets (i) make inaccurate forecasts of future dynamics;
(ii)  disagree  on  how  the  ecosystems  would  respond  to  pertur-
bations; and (iii) draw different conclusions about the nature of
species  interactions.  Put  simply,  the  Lotka–Volterra  ecosystem
models—even when calibrated to substantial time series data—
are ineffective decision- support tools.

While it could be argued that these pessimistic conclusions apply
solely  to  Lotka–Volterra  models  calibrated  using  microcosm
data, we believe that these results have broader implications for
ecosystem models as a class. The challenges we highlight in this
study are likely to be the result of the nonlinearity and high di-
mensionality of our models and from the limited amount of data
available to fit them. In comparable contexts, such characteris-
tics lead to model overfitting, parameter non- identifiability and
model  misspecification  (Hawkins  2004;  Grabowski,  Nałęcz-
Jawecki, and Lipniacki 2023). Even for a relatively simple model
like  Lotka–Volterra,  a  three- species  ecosystem  requires  15  pa-
rameters  to  be  estimated.  There  are  a  large  number  of  contra-
dictory ways that such a model can be calibrated to a 19- point
dataset. Crucially, the complexity of the model is a consequence
of the number of potential interactions among species in the eco-
system. We believe any model that uses direct interactions be-
tween  species  to  describe  the  ecosystem  dynamics—including
Lotka–Volterra, alternatives with Allee effects (Guan, Liu, and
Xie  2018),  density- dependent  growth  rates  (Chen  et  al.  2019),
sublinear  growth  (Hatton  et  al.  2024),  higher- order  interac-
tions (Grilli et al. 2017) or those with different trophic functions
(Tyutyunov  and  Titova  2020)—will  face  similar  challenges.
More complex models—for example, the models we considered
with higher- order interaction terms—only increase the number
of parameters that need to be estimated.

The  difficulties  we  face  when  fitting  ecosystem  models  to  mi-
crocosm  data  are  likely  to  be  much  worse  in  real  ecosystems.
Microcosms  are  small  and  closed,  and  their  environments  are

FIGURE  4    |    Ability  to  infer  the  character  of  species  interactions.
Each dot in this figure represents an interaction between two species
in  the  microcosm  dataset.  The  location  of  each  dot  indicates  the  pro-
portion of the calibrated ecosystem models, which agree that the sign of
aij is positive. Green areas indicate > % agreement. For example, for the
dots in the lower- left green square, 95% of the calibrated models agree
that the interaction is competitive (i.e., aij

< 0 and aji

< 0).

constant and relatively homogeneous. By contrast, real ecosys-
tems contain hundreds of interacting species, spread across het-
erogeneous,  partially  open  landscapes  and  seascapes,  exposed
to environmental variation and disturbances. Thousands of pa-
rameters (Storch et al. 2017) might be needed to capture these
additional  complexities,  rather  than  the  dozens  of  parameters
required by the microcosms that we analyse here. The ecosys-
tem  model  used  to  predict  the  consequences  of  the  Western
Australian  species  reintroduction,  for  example,  required  160
parameters. The Atlantis model used in the Gulf of Mexico had

6 of 10

Ecology Letters, 2025

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons Licensethousands of parameters (Sturludottir et al. 2018). Moreover, the
microcosm time series we use are considerably superior to the
calibration  data  generally  available  to  conservation  managers.
Conservation  datasets  only  estimate  the  abundance  of  a  small
fraction of the species in the system, and many of the observed
‘species’ are in fact aggregates (e.g., ‘vegetation’ or ‘invertebrates’
(Vollert,  Drovandi,  and  Adams  2024;  Rendall  et  al.  2021)).
Ecosystems where only a subset of species are observed—that is,
all real ecosystems—often lead to structurally non- identifiable
models (Wieland et al. 2021), making unique parameterisation
impossible  and  predictions  unreliable,  independently  of  the
amount or quality of the data available for calibration.

One  possible  solution  to  the  ambiguity  we  observe  in  our  cal-
ibrated  models  would  be  to  place  a  priori  constraints  on  the
parameter  space.  Such  constraints  could  be  imposed  automat-
ically,  using  model  selection  techniques  that  value  parsimony.
However, neither of the standard approaches we test—Lasso or
AIC—are  able  to  resolve  the  ambiguity  seen  in  our  models  of
the microcosm data. These methods produce a large number of
best- fit models that are more parsimonious but which disagree
with each other just as frequently.

Alternatively, constraints could be imposed on real ecosystems
by  using  expert  ecological  knowledge  to  constrain  the  sign
structure of the interspecific interactions. Qualitative modelling
approaches, for example, are based on the presumption that in
real ecosystems, it is possible to constrain some parameters to
zero and to identify the signs of other interactions (Dambacher,
Li,  and  Rossignol  2003;  Raymond  et  al.  2011).  For  example,
ecological intuition might tell us that species  i is a predator of
species  j. Even if we cannot estimate the precise value of the pa-
rameter, we could constrain the interaction coefficients to aij < 0
and aji > 0.  However,  in  real  conservation  ecosystems,  expert-
elicitation processes fail to produce useful qualitative constraints
(Bode  et  al.  2017).  In  the  Western  Australian  example,  three
different  experts  produced  six  different  sign- structured  matri-
ces for the 19- species interaction network (Peterson et al. 2021),
with  very  little  agreement  across  experts  (see  the  Supporting
Information for details). Finally, even if expert knowledge could
create  qualitative  constraints,  it  is  not  certain  that  this  would
translate into more constrained predictions. For example, in our
microcosm  ecosystems,  we  find  that  applying  sign  constraints
to  a  relatively  large  proportion  of  the  parameters  (e.g.,  20%  of
parameters in a three- species ecosystem, 15% in a five- species
ecosystem) does not reduce our uncertainty, much less resolve it.
Sign- constrained ecosystem models remain sufficiently flexible
to produce a large amount of ambiguity.

Our models may have trouble with inference and prediction be-
cause they have misrepresented the nature of the ecosystem dy-
namics.  Lotka–Volterra  models  are  mechanistic,  deterministic
and rarely exhibit chaotic behaviour (Vano et al. 2006)—these
characteristics are also common to the ecosystem models used
by  environmental  decision- makers  (Geary  et  al.  2020;  Storch
et  al.  2017).  However,  ecosystems  may  be  dominated  by  sto-
chastic processes (Chesson 2000), may be governed by neutral
or near- neutral dynamics (Rosindell et al. 2012) or could be op-
erating in a chaotic regime (Munch et al. 2022; Rogers, Johnson,
and  Munch  2022).  If  any  one  of  these  is  the  case,  then  simple
changes  to  our  approach  (e.g.,  increasing  model  complexity,

different model fitting procedures, variable selection or better-
quality data) will not improve the ability of the model to predict
or describe the ecosystem's dynamics. Instead, developing and
applying  tools  that  can  identify  such  dynamics  in  timeseries
data (Munch et al. 2022; Sugihara and May 1990) will be more
productive and would help to set expectations about the extent
to which accurate predictions are possible.

Alternatives to calibrating dynamical system models may offer
a solution. Machine learning and other non- parametric or non-
mechanistic methods can be useful for short- term predictions.
For example, a combination of mechanistic modelling and deep
learning  (Perry  et  al.  2022)  may  provide  valuable  insights  for
conservation decision- making. However, these methods can be
limited by short historical datasets, as with many conservation
initiatives, and are also susceptible to overfitting (Ying 2019). In
comparably complex and uncertain decision- making fields, such
as financial forecasting, modellers often eschew mechanistic ap-
proaches, despite acknowledging that the system dynamics are
governed by mechanistic interactions (Haldane 2012). Instead,
their decision- support models pay attention to phenomena such
as covariation or autocorrelation and focus on minimising risks
and maintaining optionality. It is possible that such a change in
focus—away from accurate predictions, towards risk minimis-
ation and robustness—will deliver better decisions to conserva-
tion managers.

Our conclusion that calibrated ecosystem models are poor pre-
dictive tools is neither new nor particularly pessimistic (Novak
et  al.  2011).  However,  our  specific  conclusions  call  into  ques-
tion  some  of  the  proposed  solutions.  In  particular,  ecosystem
modellers  are  encouraged  to  undertake  sensitivity  analyses  to
determine  the  robustness  of  their  recommendations  (Hansen
et  al.  2019;  Ayers  and  Scharler  2011).  Local  sensitivity  analy-
ses admit to being uncertain about parameter values, but they
assume  that  the  true  model  lies  somewhere  in  the  vicinity  of
the best- estimate model. In contrast, our results show that nu-
merous  conflicting  parameterisations  offer  equally  accurate
fits.  The  best- estimate  model  might  therefore  be  entirely  con-
tradictory  to  the  true  ecosystem  dynamics.  Studies  that  apply
local  sensitivity  analyses  around  the  best- estimate  parameter
sets (White et al. 2000; Borer et al. 2007; MacNeil, Skiles, and
Hanson  1985;  Roemer,  Donlan,  and  Courchamp  2002)  ignore
alternative  parameterisations,  which  could  plausibly  generate
the  data;  they  will  consequently  be  no  more  robust  than  eco-
system model analyses, which base management recommenda-
tions on a single parameterisation (Hunter et al. 2015; Tulloch
et al. 2018; Morello et al. 2014). Bayesian methods could be used
to capture the uncertainty in parameter values (Girolami 2008;
Uusitalo  et  al.  2015).  However,  the  magnitude  of  the  uncer-
tainty  that  we  have  encountered  is  more  comparable  to  quali-
tative modelling approaches (Baker, Bode, and McCarthy 2016;
Certain, Barraquand, and Gårdmark 2018; Peterson et al. 2021),
which allow parameters to take any value, as long as the model
has a particular sign structure. As with our findings (Figure 1),
the predictions of such qualitative models are usually too ambig-
uous to support confident decision- making.

Ecosystem  models  are  attractive  to  conservation  decision-
makers  because  they  offer  a  defensible,  quantitative  tool  for
making  challenging  choices  and  because  they  are  based  on

7 of 10

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons Licensefamiliar  ecological  theory.  However,  our  results  reinforce  a
growing  body  of  evidence,  which  questions  their  utility  in  ap-
plied  ecology  and  conservation  (Raymond  et  al.  2011;  Storch
et al. 2017; Bode et al. 2017; Baker et al. 2019). The field is there-
fore in dire need of innovation, as ecosystem management de-
cisions are being made on a regular basis and need quantitative
decision- support tools (Geary et al. 2020).

Author Contributions

All  authors  were  involved  in  the  conceptualisation,  formal  analysis,
methodology, software, visualisation and writing of the manuscript.

Acknowledgements

MB  and  LLB  received  funding  from  the  Australian  Research  Council
Grant  SR200100005,  Securing  Antarctica's  Environmental  Future.
SAV  acknowledges  funding  from  the  Australian  Research  Council
grant  DE200100683  and  a  Queensland  University  of  Technology
Centre for Data Science Scholarship. CJS is supported by an Australian
Government Research Training Program Scholarship.

Data Availability Statement

We used the data obtained by Pennekamp et al. (2018) to calibrate eco-
system models (available in GitHub at https:// github. com/ penne kamps
ter/ Code_  and_ data_ Overa llEco syste mStab ility —https:// doi. org/ 10.
5281/ zenodo. 1345557).  All  the  codes  used  to  generate  the  results  and
figures  can  be  found  in  Zenodo  at  JeynesSmith/Lubiana- Botelho-
Poor- predictive- power- of- ecosystem- models:  Codebase  Launch  (ze-
nodo.org)—https:// doi. org/ 10. 5281/ zenodo. 10432307.

Peer Review

The peer review history for this article is available at https:// www. webof
scien ce. com/ api/ gatew ay/ wos/ peer-  review/ 10. 1111/ ele. 70034 .

References

Adams,  M.  P.,  S.  A.  Sisson,  K.  J.  Helmstedt,  et  al.  2020.  “Informing
Management  Decisions  for  Ecological  Networks,  Using  Dynamic
Models Calibrated to Noisy Time- Series Data.” Ecology Letters 23, no.
4: 607–619.

Ainsworth,  C.  H.,  C.  B.  Paris,  N.  Perlin,  et  al.  2018.  “Impacts  of
the  Deepwater  Horizon  Oil  Spill  Evaluated  Using  an  End- To- End
Ecosystem Model.” PLoS One 13, no. 1: e0190840.

AlAdwani, M., and S. Saavedra. 2019. “Is the Addition of Higher- Order
Interactions  in  Ecological  Models  Increasing  the  Understanding  of
Ecological Dynamics?” Mathematical Biosciences 315: 108222.

Arias- González,  J.  E.,  C.  González- Gándara,  J.  L.  Cabrera,  and  V.
Christensen.  2011.  “Predicted  Impact  of  the  Invasive  Lionfish  Pterois
volitans  on  the  Food  Web  of  a  Caribbean  Coral  Reef.”  Environmental
Research 111, no. 7: 917–925.

Ayers,  M.  J.,  and  U.  M.  Scharler.  2011.  “Use  of  Sensitivity  and
Comparative Analyses in Constructing Plausible Trophic Mass- Balance
Models  of  a  Data- Limited  Marine  Ecosystem—The  KwaZulu- Natal
Bight, South Africa.” Journal of Marine Systems 88, no. 2: 298–311.

Baker,  C.  M.,  M.  Bode,  N.  Dexter,  et  al.  2019.  “A  Novel  Approach  to
Assessing the Ecosystem- Wide Impacts of Reintroductions.” Ecological
Applications 29, no. 1: e01811.

Baker, C. M., M. Bode, and M. A. McCarthy. 2016. “Models That Predict
Ecosystem  Impacts  of  Reintroductions  Should  Consider  Uncertainty

and  Distinguish  Between  Direct  and  Indirect  Effects.”  Biological
Conservation 196: 211–212.

Baxter,  P.  W.,  J.  L.  Sabo,  C.  Wilcox,  M.  A.  McCARTHY,  and  H.  P.
Possingham.  2008.  “Cost- Effective  Suppression  and  Eradication  of
Invasive Predators.” Conservation Biology 22, no. 1: 89–98.

Beckage,  B.,  L.  J.  Gross,  and  S.  Kauffman.  2011.  “The  Limits  to
Prediction in Ecological Systems.” Ecosphere 2, no. 11: 1–12.

Bode, M., C. M. Baker, J. Benshemesh, et al. 2017. “Revealing Beliefs:
Using Ensemble Ecosystem Modelling to Extrapolate Expert Beliefs to
Novel Ecological Scenarios.” Methods in Ecology and Evolution 8, no. 8:
1012–1021.

Boit,  A.,  N.  D.  Martinez,  R.  J.  Williams,  and  U.  Gaedke.  2012.
“Mechanistic Theory and Modelling of Complex Food- Web Dynamics
in Lake Constance.” Ecology Letters 15, no. 6: 594–602.

Borer,  E.  T.,  P.  R.  Hosseini,  E.  W.  Seabloom,  and  A.  P.  Dobson.  2007.
“Pathogen- Induced  Reversal  of  Native  Dominance  in  a  Grassland
Community.”  Proceedings  of  the  National  Academy  of  Sciences  of  the
United States of America 104, no. 13: 5473–5478.

Bozec, Y. M., K. Hock, R. A. Mason, et al. 2022. “Cumulative Impacts
Across  Australia's  Great  Barrier  Reef:  A  Mechanistic  Evaluation.”
Ecological Monographs 92, no. 1: e01494.

Caut,  S.,  J.  G.  Casanovas,  E.  Virgos,  J.  Lozano,  G.  W.  Witmer,  and  F.
Courchamp.  2007.  “Rats  Dying  for  Mice:  Modelling  the  Competitor
Release Effect.” Austral Ecology 32, no. 8: 858–868.

Certain, G., F. Barraquand, and A. Gårdmark. 2018. “How Do MAR (1)
Models  Cope  With  Hidden  Nonlinearities  in  Ecological  Dynamics?”
Methods in Ecology and Evolution 9, no. 9: 1975–1995.

Chen, F., X. Guan, X. Huang, and H. Deng. 2019. “Dynamic Behaviors
of  a  Lotka–Volterra  Type  Predator- Prey  System  With  Allee  Effect  on
the  Predator  Species  and  Density  Dependent  Birth  Rate  on  the  Prey
Species.” Open Mathematics 17, no. 1: 1186–1202.

Chesson,  P.  2000.  “General  Theory  of  Competitive  Coexistence  in
Spatially- Varying  Environments.”  Theoretical  Population  Biology  58,
no. 3: 211–237.

Courchamp,  F.,  M.  Langlais,  and  G.  Sugihara.  1999.  “Cats  Protecting
Birds: Modelling the Mesopredator Release Effect.” Journal of Animal
Ecology 68, no. 2: 282–292.

Courchamp, F., R. Woodroffe, and G. Roemer. 2003. “Removing Protected
Populations to Save Endangered Species.” Science 302, no. 5650: 1532.

Dambacher,  J.  M.,  H.  W.  Li,  and  P.  A.  Rossignol.  2003.  “Qualitative
Predictions  in  Model  Ecosystems.”  Ecological  Modelling  161,  no.  1–2:
79–93.

Fronhofer,  E.  A.,  J.  Klecka,  C.  J.  Melián,  and  F.  Altermatt.  2015.
“Condition- dependent movement and dispersal in experimental meta-
communities.” Ecology Letters 18, no. 9: 954–963.

Geary, W. L., M. Bode, T. S. Doherty, et al. 2020. “A Guide to Ecosystem
Models  and  Their  Environmental  Applications.”  Nature  Ecology  &
Evolution 4, no. 11: 1459–1471.

Girolami,  M.  2008.  “Bayesian  Inference  for  Differential  Equations.”
Theoretical Computer Science 408, no. 1: 4–16.

Grabowski,  F.,  P.  Nałęcz- Jawecki,  and  T.  Lipniacki.  2023.  “Predictive
Power of Non- identifiable Models.” Scientific Reports 13, no. 1: 11143.

Grilli,  J.,  G.  Barabás,  M.  J.  Michalska- Smith,  and  S.  Allesina.  2017.
“Higher- Order Interactions Stabilize Dynamics in Competitive Network
Models.” Nature 548, no. 7666: 210–213.

Guan,  X.,  Y.  Liu,  and  X.  Xie.  2018.  “Stability  Analysis  of  a  Lotka–
Volterra Type Predator- Prey System With Allee Effect on the Predator
Species.” Communications in Mathematical Biology and Neuroscience
2018: 9.

8 of 10

Ecology Letters, 2025

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons LicenseHaldane,  A.  2012.  The  Dog  and  the  Frisbee.  Federal  Reserve  Bank
of  Kansas  City's  36th  Economic  Policy  Symposium.  Jackson  Hole,
Wyoming, USA: Federal Reserve Bank of the United States.

McCarthy,  M.  A.,  S.  J.  Andelman,  and  H.  P.  Possingham.  2003.
“Reliability  of  Relative  Predictions  in  Population  Viability  Analysis.”
Conservation Biology 17, no. 4: 982–989.

Hansen, C., K. F. Drinkwater, A. Jähkel, E. A. Fulton, R. Gorton, and M.
Skern- Mauritzen. 2019. “Sensitivity of the Norwegian and Barents Sea
Atlantis  End- To- End  Ecosystem  Model  to  Parameter  Perturbations  of
Key Species.” PLoS One 14, no. 2: e0210419.

Harvey, C. J., S. P. Cox, T. E. Essington, S. Hansson, and J. F. Kitchell.
2003. “An Ecosystem Model of Food Web and Fisheries Interactions in
the Baltic Sea.” ICES Journal of Marine Science 60, no. 5: 939–950.

McDonald- Madden, E., R. Sabbadin, E. T. Game, P. W. Baxter, I. Chades,
and  H.  P.  Possingham.  2016.  “Using  Food- Web  Theory  to  Conserve
Ecosystems.” Nature Communications 7, no. 1: 10245.

Monsalve- Bravo, G. M., B. A. Lawson, C. Drovandi, et al. 2022. “Analysis
of Sloppiness in Model Simulations: Unveiling Parameter Uncertainty
When  Mathematical  Models  Are  Fitted  to  Data.”  Science  Advances  8,
no. 38: eabm5952.

Hatton, I. A., O. Mazzarisi, A. Altieri, and M. Smerlak. 2024. “Diversity
Begets Stability: Sublinear Growth and Competitive Coexistence Across
Ecosystems.” Science 383, no. 6688: eadg8488.

Morello, E. B., É. E. Plagányi, R. C. Babcock, H. Sweatman, R. Hillary,
and A. E. Punt. 2014. “Model to Manage and Reduce Crown- Of- Thorns
Starfish Outbreaks.” Marine Ecology Progress Series 512: 167–183.

Hawkins, D. M. 2004. “The Problem of Overfitting.” Journal of Chemical
Information and Computer Sciences 44, no. 1: 1–12.

Helmstedt, K. J., J. D. Shaw, M. Bode, et al. 2016. “Prioritizing Eradication
Actions on Islands: it's Not all or Nothing.” Journal of Applied Ecology
53, no. 3: 733–741.

Hill,  S.  L.,  G.  M.  Watters,  A.  E.  Punt,  M.  K.  McAllister,  C.  L.  Quéré,
and J. Turner. 2007. “Model Uncertainty in the Ecosystem Approach to
Fisheries.” Fish and Fisheries 8, no. 4: 315–336.

Hunter, D. O., T. Britz, M. Jones, and M. Letnic. 2015. “Reintroduction
of  Tasmanian  Devils  to  Mainland  Australia  Can  Restore  Top- Down
Control  in  Ecosystems  Where  Dingoes  Have  Been  Extirpated.”
Biological Conservation 191: 428–435.

Ives,  A.  R.,  B.  Dennis,  K.  L.  Cottingham,  and  S.  R.  Carpenter.  2003.
“Estimating  Community  Stability  and  Ecological  Interactions  From
Time- Series Data.” Ecological Monographs 73, no. 2: 301–330.

Lampert,  A.,  A.  Hastings,  E.  D.  Grosholz,  S.  L.  Jardine,  and  J.  N.
Sanchirico. 2014. “Optimal Approaches for Balancing Invasive Species
Eradication  and  Endangered  Species  Management.”  Science  344,  no.
6187: 1028–1031.

Langseth,  B.  J.,  M.  Rogers,  and  H.  Zhang.  2012.  “Modeling  Species
Invasions  in  Ecopath  With  Ecosim:  An  Evaluation  Using  Laurentian
Great Lakes Models.” Ecological Modelling 247: 251–261.

Letten,  A.  D.,  and  D.  B.  Stouffer.  2019.  “The  Mechanistic  Basis
for  Higher- Order  Interactions  and  Non- additivity  in  Competitive
Communities.” Ecology Letters 22, no. 3: 423–436.

Levins, R. 1974. “Discussion Paper: The Qualitative Analysis of Partially
Specified Systems.” Annals of the New York Academy of Sciences 231, no.
1: 123–138.

Liao, C., J. B. Xavier, and Z. Zhu. 2020. “Enhanced Inference of Ecological
Networks by Parameterizing Ensembles of Population Dynamics Models
Constrained With Prior Knowledge.” BMC Ecology 20: 1–15.

Lindenmayer, D. B., J. Wood, C. MacGregor, et al. 2018. “Conservation
Conundrums and the Challenges of Managing Unexplained Declines of
Multiple Species.” Biological Conservation 221: 279–292.

MacNeil, M. D., J. W. Skiles, and J. D. Hanson. 1985. “Sensitivity Analysis
of a General Rangeland Model.” Ecological Modelling 29, no. 1–4: 57–76.

Marshall,  K.  N.,  L.  E.  Koehn,  P.  S.  Levin,  T.  E.  Essington,  and  O.  P.
Jensen.  2019.  “Inclusion  of  Ecosystem  Information  in  US  Fish  Stock
Assessments  Suggests  Progress  Toward  Ecosystem- Based  Fisheries
Management.” ICES Journal of Marine Science 76, no. 1: 1–9.

May,  R.  M.  1973.  Complexity  and  Stability  in  Model  Ecosystems.
Princeton: Princeton University Press.

May, R. M. 1976. “Simple Mathematical Models With Very Complicated
Dynamics.” Nature 261, no. 5560: 459–467.

Munch, S. B., T. L. Rogers, B. J. Johnson, U. Bhat, and C. H. Tsai. 2022.
“Rethinking the Prevalence and Relevance of chaos in Ecology.” Annual
Review of Ecology, Evolution, and Systematics 53, no. 1: 227–249.

Novak, M., J. T. Wootton, D. F. Doak, M. Emmerson, J. A. Estes, and M.
T. Tinker. 2011. “Predicting Community Responses to Perturbations in
the Face of Imperfect Knowledge and Network Complexity.” Ecology 92,
no. 4: 836–846.

Pennekamp, F., M. Pontarp, A. Tabi, et al. 2018. “Biodiversity Increases
and Decreases Ecosystem Stability.” Nature 563, no. 7729: 109–112.

Perry, G. L., R. Seidl, A. M. Bellvé, and W. Rammer. 2022. “An Outlook for
Deep Learning in Ecosystem Science.” Ecosystems 25, no. 8: 1700–1718.

Peterson,  K.  A.,  M.  D.  Barnes,  C.  Jeynes- Smith,  et  al.  2021.
“Reconstructing  Lost  Ecosystems:  A  Risk  Analysis  Framework  for
Planning  Multispecies  Reintroductions  Under  Severe  Uncertainty.”
Journal of Applied Ecology 58, no. 10: 2171–2184.

Plagányi,  É.  E.,  and  D.  S.  Butterworth.  2004.  “A  Critical  Look  at  the
Potential  of  Ecopath  With  Ecosim  to  Assist  in  Practical  Fisheries
Management.” African Journal of Marine Science 26: 261–287.

Raymond, B., J. McInnes, J. M. Dambacher, S. Way, and D. M. Bergstrom.
2011.  “Qualitative  Modelling  of  Invasive  Species  Eradication  on
Subantarctic  Macquarie  Island.”  Journal  of  Applied  Ecology  48,  no.  1:
181–191.

Rendall, A. R., D. R. Sutherland, C. M. Baker, B. Raymond, R. Cooke,
and J. G. White. 2021. “Managing Ecosystems in a Sea of Uncertainty:
Invasive Species Management and Assisted Colonizations.” Ecological
Applications 31, no. 4: e02306.

Roemer, G. W., C. J. Donlan, and F. Courchamp. 2002. “Golden Eagles,
Feral  Pigs,  and  Insular  Carnivores:  How  Exotic  Species  Turn  Native
Predators Into Prey.” Proceedings of the National Academy of Sciences of
the United States of America 99, no. 2: 791–796.

Rogers, T. L., B. J. Johnson, and S. B. Munch. 2022. “Chaos Is Not Rare
in Natural Ecosystems.” Nature Ecology & Evolution 6, no. 8: 1105–1111.

Rosenbaum,  B.,  and  E.  A.  Fronhofer.  2023.  “Confronting  Population
Models With Experimental Microcosm Data: From Trajectory Matching
to State- Space Models.” Ecosphere 14, no. 4: e4503.

Rosindell,  J.,  S.  P.  Hubbell,  F.  He,  L.  J.  Harmon,  and  R.  S.  Etienne.
2012.  “The  Case  for  Ecological  Neutral  Theory.”  Trends  in  Ecology  &
Evolution 27, no. 4: 203–208.

Saade,  C.,  S.  Kéfi,  C.  Gougat- Barbera,  B.  Rosenbaum,  and  E.  A.
Fronhofer.  2022.  “Spatial  Autocorrelation  of  Local  Patch  Extinctions
Drives  Recovery  Dynamics  in  Metacommunities.”  Proceedings  of  the
Royal Society B 289, no. 1972: 20220543.

Sahasrabudhe, S., and A. E. Motter. 2011. “Rescuing Ecosystems From
Extinction  Cascades  Through  Compensatory  Perturbations.”  Nature
Communications 2, no. 1: 170.

Maynard,  D.  S.,  Z.  R.  Miller,  and  S.  Allesina.  2020.  “Predicting
Coexistence in Experimental Ecological Communities.” Nature Ecology
& Evolution 4, no. 1: 91–100.

Schooler, S. S., B. Salau, M. H. Julien, and A. R. Ives. 2011. “Alternative
Stable States Explain Unpredictable Biological Control of Salvinia mo-
lesta in Kakadu.” Nature 470, no. 7332: 86–89.

9 of 10

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons LicenseSolé, J., M. Estrada, and E. Garcia- Ladona. 2006. “Biological Control of
Harmful Algal Blooms: A Modelling Study.” Journal of Marine Systems
61, no. 3–4: 165–179.

Storch,  L.  S.,  S.  M.  Glaser,  H.  Ye,  and  A.  A.  Rosenberg.  2017.  “Stock
Assessment  and  End- To- End  Ecosystem  Models  Alter  Dynamics  of
Fisheries Data.” PLoS One 12, no. 2: e0171644.

Sturludottir,  E.,  C.  Desjardins,  B.  Elvarsson,  et  al.  2018.  “End- To- End
Model  of  Icelandic  Waters  Using  the  Atlantis  Framework:  Exploring
System Dynamics and Model Reliability.” Fisheries Research 207: 9–24.

Sugihara, G., and R. M. May. 1990. “Nonlinear Forecasting as a Way of
Distinguishing chaos From Measurement Error in Time Series.” Nature
344, no. 6268: 734–741.

Tulloch,  V.  J.,  É.  E.  Plagányi,  R.  Matear,  C.  J.  Brown,  and  A.  J.
Richardson.  2018.  “Ecosystem  Modelling  to  Quantify  the  Impact  of
Historical Whaling on Southern Hemisphere Baleen Whales.” Fish and
Fisheries 19, no. 1: 117–137.

Tyutyunov,  Y.  V.,  and  L.  I.  Titova.  2020.  “From  Lotka–Volterra  to
Arditi–Ginzburg:  90 Years  of  Evolving  Trophic  Functions.”  Biology
Bulletin Reviews 10: 167–185.

Uusitalo,  L.,  A.  Lehikoinen,  I.  Helle,  and  K.  Myrberg.  2015.  “An
Overview of Methods to Evaluate Uncertainty of Deterministic Models
in Decision Support.” Environmental Modelling & Software 63: 24–31.

Vano,  J.  A.,  J.  C.  Wildenberg,  M.  B.  Anderson,  J.  K.  Noel,  and  J.  C.
Sprott.  2006.  “Chaos  in  Low- Dimensional  Lotka–Volterra  Models  of
Competition.” Nonlinearity 19, no. 10: 2391–2404.

Vollert,  S.  A.,  C.  Drovandi,  and  M.  P.  Adams.  2024.  “Unlocking
Ensemble  Ecosystem  Modelling  for  Large  and  Complex  Networks.”
PLoS Computational Biology 20, no. 3: e1011976.

White, E. R., K. Cox, B. A. Melbourne, and A. Hastings. 2019. “Success
and  Failure  of  Ecological  Management  Is  Highly  Variable  in  an
Experimental Test.” Proceedings of the National Academy of Sciences of
the United States of America 116, no. 46: 23169–23173.

White,  M.  A.,  P.  E.  Thornton,  S.  W.  Running,  and  R.  R.  Nemani.
2000. “Parameterization and Sensitivity Analysis of the BIOME–BGC
Terrestrial Ecosystem Model: Net Primary Production Controls.” Earth
Interactions 4, no. 3: 1–85.

Wieland, F. G., A. L. Hauber, M. Rosenblatt, C. Tönsing, and J. Timmer.
2021. “On Structural and Practical Identifiability.” Current Opinion in
Systems Biology 25: 60–69.

Wood,  S.  N.  2001.  “Partially  Specified  Ecological  Models.”  Ecological
Monographs 71, no. 1: 1–25.

Wood, S. N., and M. B. Thomas. 1999. “Super–Sensitivity to Structure in
Biological Models.” Proceedings of the Royal Society of London. Series B:
Biological Sciences 266, no. 1419: 565–570.

Wunder, J., B. Reineking, C. Bigler, and H. Bugmann. 2008. “Predicting
Tree  Mortality  From  Growth  Data:  How  Virtual  Ecologists  Can  Help
Real Ecologists.” Journal of Ecology 96, no. 1: 174–187.

Ying, X. 2019. “An Overview of Overfitting and Its Solutions.” Journal of
Physics: Conference Series 1168: 022022.

Zurell,  D.,  U.  Berger,  J.  S.  Cabral,  et  al.  2010.  “The  Virtual  Ecologist
Approach: Simulating Data and Observers.” Oikos 119, no. 4: 622–635.

Supporting Information

Additional  supporting  information  can  be  found  online  in  the
Supporting Information section.

10 of 10

Ecology Letters, 2025

 14610248, 2025, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.1111/ele.70034 by Tongji University, Wiley Online Library on [12/11/2026]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License