0202
voN
91
]CO.htam[
5v50080.0171:viXra
.
Smart “Predict, then Optimize”
Adam N. Elmachtoub
Department ofIndustrial EngineeringandOperations ResearchandDataScienceInstitute, ColumbiaUniversity,NewYork,
NY10027,adam@ieor.columbia.edu
Paul Grigas
Department ofIndustrial EngineeringandOperations Research, UniversityofCalifornia,Berkeley, CA94720,
pgrigas@berkeley.edu
Many real-world analytics problems involve two significant challenges: prediction and optimization. Due to
thetypicallycomplexnatureofeachchallenge,thestandardparadigmispredict-then-optimize.Byandlarge,
machinelearningtoolsareintendedtominimizepredictionerroranddonotaccountforhowthepredictions
will be used in the downstream optimization problem. In contrast, we propose a new and very general
framework,calledSmart“Predict,thenOptimize” (SPO),whichdirectlyleveragestheoptimizationproblem
structure,i.e.,itsobjectiveandconstraints,fordesigningbetterpredictionmodels.Akeycomponentofour
framework is theSPO loss function which measures thedecision error induced bya prediction.
Training a prediction model with respect to the SPO loss is computationally challenging, and thus we
derive,usingdualitytheory,aconvexsurrogatelossfunctionwhichwecalltheSPO+loss.Mostimportantly,
we provethat theSPO+ loss is statistically consistent with respect to the SPO loss undermild conditions.
Our SPO+ loss function can tractably handle any polyhedral, convex, or even mixed-integer optimization
problemwithalinearobjective.Numericalexperimentsonshortestpathandportfoliooptimizationproblems
showthattheSPOframeworkcanleadtosignificantimprovementunderthepredict-then-optimizeparadigm,
in particular when the prediction model being trained is misspecified. We find that linear models trained
usingSPO+losstendtodominaterandomforestalgorithms,evenwhenthegroundtruthishighlynonlinear.
Key words: prescriptive analytics; data-driven optimization; machine learning; linear regression
1. Introduction
In many real-world analytics applications of operations research, a combination of both
machine learning and optimization are used to make decisions. Typically, the optimization
model is used to generate decisions, while a machine learning tool is used to generate a
prediction model that predicts key unknown parameters of the optimization model. Due to
the inherent complexity of both tasks, a broad purpose approach that is often employed in
analytics practice is the predict-then-optimize paradigm.
For example, consider a vehicle routing problem that may be solved several times a day.
First, a previously trained prediction model provides predictions for the travel time on all
edges of a road network based on current traffic, weather, holidays, time, etc. Then, an
1

2 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
optimization solver provides near-optimal routes using the predicted travel times as input.
We emphasize that most solution systems for real-world analytics problems involve some
component of both prediction and optimization (see Angalakudati et al. (2014), Chan et al.
(2012), Deo et al. (2015), Gallien et al. (2015), Cohen et al. (2017), Besbes et al. (2015),
Mehrotra et al. (2011), Chan et al. (2013), Ferreira et al. (2015) for recent examples and
recent expositions by Simchi-Levi (2013), den Hertog and Postek (2016), Deng et al. (2018),
Mišić and Perakis (2020)). Except for a few limited options, machine learning tools do not
effectively account for how the predictions will be used in a downstream optimization prob-
lem. In this paper, we provide a general framework called Smart “Predict, then Optimize”
(SPO)fortrainingpredictionmodelsthateffectively utilizethestructure ofthenominalopti-
mization problem, i.e., its constraints and objective. Our SPO framework is fundamentally
designed to generate prediction models that aim to minimize decision error, not prediction
error.
One key benefit of our SPO approach is that it maintains the decision paradigm of sequen-
tially predicting and then optimizing. However, when training our prediction model, the
structure of the nominal optimization problem is explicitly used. The quality of a prediction
is not measured based on prediction error such as least squares loss or other popular loss
functions. Instead, in the SPO framework, the quality of a prediction is measured by the
decision error. That is, suppose a prediction model is trained using historical feature data
(x ,...,x ) and associated parameter data (c ,...,c ). Let (cˆ ,...,cˆ ) denote the predic-
1 n 1 n 1 n
tions of the parameters under the trained model. The least squares (LS) loss, for example,
measures error with the squared norm kc −cˆk2, completely ignoring the decisions induced
i i 2
by the predictions. In contrast, the SPO loss is the true cost of the decision induced by cˆ
i
minus the optimal cost under the true parameter c . In the context of vehicle routing, the
i
SPO loss measures the extra travel time incurred due to solving the routing problem on the
predicted, rather than true, edge cost parameters.
In this paper, we focus on predicting unknown parameters of a contextual stochastic
optimization problem, where the parameters appear linearly in the objective function, i.e.,
the cost vector of any linear, convex, or integer optimization problem. The core of our SPO
framework is a new loss function for training prediction models. Since the SPO loss function
is difficult to work with, significant effort revolves around deriving a surrogate loss function,
SPO+, that is convex and therefore can be optimized efficiently. To show the validity of

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 3
the surrogate SPO+ loss, we prove a highly desirable statistical consistency property, and
show it performs well empirically compared to standard predict-then-optimize approaches.
In essence, we prove that the function that minimizes the Bayes risk associated to the SPO+
loss is the regression function E[c|x], which also minimizes the Bayes risk of the SPO loss
(under mild assumptions). Interestingly, E[c|x] also minimizes the Bayes risk associated to
the LS loss under the same conditions. Thus, SPO+ and LS (or any convex combination of
the two) are essentially on “equal footing” – they are both theoretically valid (consistent) and
computationally tractable choices for the loss function. However, when the ultimate goal is
to solve a downstream optimization task, the SPO+ loss is the natural choice as it is tailored
to the optimization problem and works significantly better in practice than LS.
Empirically, we observe that even when the prediction task is challenging due to model
misspecification, the SPO framework can still yield near-optimal decisions. We note that
a fundamental property of the SPO framework is the requirement that the prediction is
directly “plugged in” to the downstream optimization problem. An alternative procedure
may alter the decision making process in some way, such as by adding robustness or by
taking into account the entire dataset (instead of just the prediction). A strong advantage
of our SPO approach is that it has good performance even when the naive prediction prob-
lem is challenging, see the illustrative example in Section 3.1. Another advantage is that
the downstream optimization problem is typically more computationally tractable and more
attractive to practitioners than a more complex alternative procedure. On the other hand,
alternative decision making procedures may provide other advantages, such as improved gen-
eralization performance via the introduction of bias and/or robustness. However, designing
such procedures is more challenging in the presence of contextual data and combining them
with the SPO approach would be worthwhile of future research. Overall, we believe our SPO
framework provides aclear foundationfordesigning operations-drivenmachine learning tools
that can be leveraged in real-world optimization settings.
Our contributions may be summarized as follows:
1. We first formallydefine a new loss function, which we call the SPO loss, that measures the
error in predicting the cost vector of a nominal optimization problem with linear, convex,
or integer constraints. The loss corresponds to the suboptimality gap– with respect to the
true/historical cost vector – due to implementing a possibly incorrect decision induced
by the predicted cost vector. Unfortunately, the SPO loss function can be nonconvex and

4 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
discontinuous in the predictions, implying that training ML models under the SPO loss
may be challenging.
2. Given the intractability of the SPO loss function, we develop a surrogate loss function
which we call the SPO+ loss. This surrogate loss function is derived using a sequence
of steps motivated by duality theory (Proposition 2), a data scaling approximation, and
a first-order approximation. The resulting SPO+ loss function is convex in the predic-
tions (Proposition 3), which allows us to design an algorithm based on stochastic gradi-
ent descent for minimizing SPO+ loss (Proposition 8). Moreover, when training a linear
regression model to predict the objective coefficients of a linear program, only a linear
optimization problem needs be solved to minimize the SPO+ loss (Proposition 7).
3. We prove a fundamental connection to classical machine learning under a very simple
and special instance of our SPO framework. Namely, under this instance the SPO loss is
exactly the 0-1 classification loss (Proposition 1) and the SPO+ loss is exactly the hinge
loss (Proposition 4). The hinge loss is the basis of the popular SVM method and is a
surrogate loss to approximately minimize the 0-1 loss, and thus our framework generalizes
this concept to a very wide family of optimization problems with constraints.
4. We prove a key consistency result of the SPO+ loss function (Theorem 1, Proposition 5,
Proposition 6), which further motivates its use. Namely, under full distributional knowl-
edge, minimizing the SPO+ loss function is in fact equivalent to minimizing the SPO
loss if two mild conditions hold: the distribution of the cost vector (given the features)
is continuous and symmetric about its mean. For example, these assumptions are satis-
fied by the standard Gaussian noise approximation. This consistency property is widely
regarded as an essential property of any surrogate loss function across the statistics and
machine learning literature. For example, the famous hinge loss and logistic loss functions
are consistent with the 0-1 classification loss.
5. Finally, we validate our framework through numerical experiments on the shortest path
andportfoliooptimizationproblem.WetestourSPOframeworkagainststandardpredict-
then-optimize approaches, and evaluate the out of sample performance with respect to
the SPO loss. Generally, the value of our SPO framework increases as the degree of model
misspecification increases. This is precisely due to the fact the SPO framework makes
“better” wrong predictions, essentially “tricking” the optimization problem into finding
near-optimalsolutions. Remarkably, a linear model trained using SPO+ even dominates a
state-of-the-artrandomforests algorithm,even when the groundtruthis highlynonlinear.

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 5
1.1. Applications
Settings where the input parameters (cost vectors) of an optimization problem need to
be predicted from contextual (feature) data are numerous. Let us now highlight a few, of
potentially many, application areas for the SPO framework.
Vehicle Routing. In numerous applications, the cost of each edge of a graph needs to be
predicted before making a routing decision. The cost of an edge typically corresponds to the
expected length of time a vehicle would need to traverse the corresponding edge. For clarity,
let us focus on one important example – the shortest path problem. In the shortest path
problem, one is given a weighted directed graph, along with an origin node and destination
node,andthegoalistofindasequenceofedgesfromtheorigintothedestinationatminimum
possible cost. A well-known fact is that the shortest path problem can be formulated as a
linear optimization problem, but there are also alternative specialized algorithms such as
the famous Dijkstra’s algorithm (see, e.g., Ahuja et al. (1993)). The data used to predict the
cost of the edges may incorporate the length, speed limit, weather, season, day, and real-time
data from mobile applications such as GoogleMaps and Waze. Simply minimizing prediction
error may not suffice nor be appropriate, as over- or under-predictions have starkly different
effects across the network. The SPO framework would ensure that the predicted weights lead
to shortest paths, and would naturally emphasize the estimation of edges that are critical to
this decision. See Figure 3 in Section 2 for an in-depth example.
Inventory Management. In inventory planning problems such as the economic lot siz-
ing problem (Wagner and Whitin (1958)) or the joint replenishment problem (Levi et al.
(2006)), the demand is the key input into the optimization model. In practical settings,
demand is highly nonstationary and can depend on historical and contextual data such as
weather, seasonality, and competitor sales. The decisions of when to order inventory are
captured by a linear or integer optimization model, depending on the complexity of the
problem. Under a common formulation (see Levi et al. (2006), Cheung et al. (2016)), the
demand appears linearly in the objective, which is convenient for the SPO framework. The
goal is to design a prediction model that maps feature data to demand predictions, which in
turn lead to good inventory plans.
Portfolio Optimization. In financial services applications, the returns of potential invest-
ments need to be somehow estimated from data, and can depend on many features which
typically include historical returns, news, economic factors, social media, and others. In

6 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
portfolio optimization, the goal is to find a portfolio with the highest return subject to a
constraint on the total risk, or variance, of the portfolio. While the returns are often highly
dependent on auxiliary feature information, the variances are typically much more stable
and are not as difficult nor sensitive to predict. Our SPO framework would result in predic-
tions that lead to high performance investments that satisfy the desired level of risk. A least
squares loss approach places higher emphasis on estimating higher valued investments, even
if the corresponding risk may not be ideal. In contrast, the SPO framework directly accounts
for the risk of each investment when training the prediction model.
1.2. Related Literature
Perhaps the most related work is that of Kao et al. (2009), who also directly seek to train
a machine learning model that minimizes loss with respect to a nominal optimization prob-
lem. In their framework, the nominal problem is an unconstrained quadratic optimization
problem, where the unknown parameters appear in the linear portion of the objective. Their
work does not extend to settings where the nominal optimization problem has constraints,
which our framework does. Donti et al. (2017) proposes a heuristic to address a more general
setting than that of Kao et al. (2009), and also focus on the case of quadratic optimization.
These works also bypass issues of non-uniqueness of solutions of the nominal problem (since
their problem isstronglyconvex), which must beaddressed inour setting toavoid degenerate
prediction models.
In Ban and Rudin (2019), ML models are trained to directly predict the optimal solution
of a newsvendor problem from data. Tractability and statistical properties of the method are
shown as well as its effectiveness in practice. However, it is not clear how this approach can
be used when there are constraints, since feasibility issues may arise.
The general approach in Bertsimas and Kallus (2020) considers the problem of accurately
estimating an unknown optimization objective using machine learning models, specifically
ML models where the predictions can be described as a weighted combination of training
samples, e.g., nearest neighbors and decision trees. In their approach, they estimate the
objective of an instance by applying the same weights generated by the ML model to the
corresponding objective functions of those samples. This approach differs from standard
predict-then-optimize only when the objective function is nonlinear in the unknown param-
eter. Note that the unknown parameters of all the applications mentioned in Section 1.1

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 7
appear linearly in the objective. Moreover, the training of the ML models does not rely on
the structure of the nominal optimization problem, in contrast to the SPO framework.
The approach in Tulabandhula and Rudin (2013) relies on minimizing a loss function that
combines theprediction errorwith theoperationalcost ofthemodelonanunlabeled dataset.
However, the operational cost is with respect to the predicted parameters, and not the
true parameters. Gupta and Rusmevichientong (2017) consider combining estimation and
optimization in a setting without features/contexts. We also note that our SPO loss, while
mathematically different, is similar in spirit to the notion of relative regret introduced in
Lim et al. (2012) in the specific context of portfolio optimization with historical return data
and without features. Other approaches for finding near-optimal solutions from data include
operational statistics (Liyanage and Shanthikumar (2005), Chu et al. (2008)), sample aver-
age approximation (Kleywegt et al. (2002), Schütz et al. (2009), Bertsimas et al. (2018b)),
and robust optimization (Bertsimas and Thiele (2006), Bertsimas et al. (2018a),Wang et al.
(2016)). There has also been some recent progress on submodular optimization from samples
(Balkanski et al. (2016, 2017)). These approaches typically do not have a clear way of using
feature data, nor do they directly consider how to train a machine learning model to predict
optimization parameters.
Another related stream of work is in data-driven inverse optimization, where feasible
or optimal solutions to an optimization problem are observed and the objective func-
tion has to be learned (Aswani et al. (2018), Keshavarz et al. (2011), Chan et al. (2014),
Bertsimas et al. (2015), Esfahani et al. (2018)). In these problems, there is typically a single
unknown objective, and no previous samples of the objective are provided. We also note
there have been recent approaches for regularization (Ban et al. (2018)) and model selection
(Besbes et al. (2010), Den Boer and Sierag (2016), Sen and Deng (2017)) in the context of
an optimization problem.
Lastly, we note that our framework is related to the general setting of structured pre-
diction (see, e.g., Taskar et al. (2005), Tsochantaridis et al. (2005), Nowozin et al. (2011),
Osokin et al. (2017) and the references therein). Motivated by problems in computer vision
and natural language processing, structured prediction is a version of multiclass classifica-
tion that is concerned with predicting structured objects, such as sequences or graphs, from
feature data. The SPO+ loss is similar in spirit to that of the structured SVM (SSVM)
and is indeed a convex, upper bound on the SPO loss, akin to the SSVM. However, there

| 8   |     |     |     |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |
| --- | --- | --- | --- | --- | --- | ---------- | ---------- | --------------------------- | --- |
are fundamental differences with our approach and the the SSVM approach. In the SSVM
approach, the structured object one would be predicting is the decision w directly from the
feature x (Taskar et al. (2005)). In our setting, we have access to historical data on c which
is richer than observations of decisions, since cost vectors induce optimal decisions naturally.
Under one special case of our framework, we prove that the SPO loss is equivalent to 0/1
loss, while the SPO+ loss is equivalent to the hinge loss. Thus, our framework can be seen as
a type of generalization of the SSVM. Finally, we remark that our derivation of the surrogate
SPO+ loss relies on completely new ideas using duality theory, which help explain the strong
| empirical    | performance. |           |     |           |     |     |     |     |     |
| ------------ | ------------ | --------- | --- | --------- | --- | --- | --- | --- | --- |
| 2. “Predict, | then         | Optimize” |     | Framework |     |     |     |     |     |
We now describe the “Predict, then Optimize” framework which is central to many applica-
tions of optimization in practice. Specifically, we assume that there is a nominal optimization
problem of interest with a linear objective, where the decision variable w∈Rd and feasible
region S ⊆Rd are well-defined and known with certainty. However, the cost vector of the
c∈Rd,
objective, is not available at the time the decision must be made; instead, an associ-
x∈Rp
ated feature vector is available. Let D be the conditional distribution of c given x.
x
The goal for the decision maker is to solve, for any new instance characterized by x, is to
| solve the | contextual | stochastic | optimization |         | problem |      |           |     |     |
| --------- | ---------- | ---------- | ------------ | ------- | ------- | ---- | --------- | --- | --- |
|           |            | minE       |              |         |         | minE |           |     |     |
|           |            |            |              | [c w|x] | =       |      | [c|x] w . |     | (1) |
|           |            |            | c            | x ⊤     |         | c    | x ⊤       |     |     |
|           |            | w          | S ∼D         |         |         | w S  | ∼D        |     |     |
|           |            | ∈          |              |         |         | ∈    |           |     |     |
E
The predict-then-optimize framework relies on using a prediction for [c|x], which we
c x
∼D
denotebycˆ,andsolvingthedeterministicversionoftheoptimizationproblembasedoncˆ,i.e.,
min cˆ w. Our primary interests in this paper concern defining suitable loss functions for
| w S | ⊤   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∈
the predict-then-optimize framework, examining their properties, and developing algorithms
| for training | prediction | models   | using           | these | loss | functions.     |     |     |     |
| ------------ | ---------- | -------- | --------------- | ----- | ---- | -------------- | --- | --- | --- |
| We now       | formally   | list the | key ingredients |       | of   | our framework: |     |     |     |
1. Nominal (downstream) optimization problem, which is of the form
|     |     |     |     | P(c): | z (c):= | min | cTw |     |     |
| --- | --- | --- | --- | ----- | ------- | --- | --- | --- | --- |
∗
|     |      |     |     |     |      | w    |       |     | (2) |
| --- | ---- | --- | --- | --- | ---- | ---- | ----- | --- | --- |
|     |      |     |     |     |      | s.t. | w∈S , |     |     |
|     | w∈Rd |     |     |     | c∈Rd |      |       |     |     |
where are the decision variables, is the problem data describing the linear
⊆Rd
objective function, and S is a nonempty, compact (i.e., closed and bounded), and

| Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     |     |     |     | 9   |
| ---------- | ---------- | --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
convex set representing the feasible region. Since we are focusing on linear optimization
problems herein, the assumptions that S is convex and closed are without loss of gen-
erality. Indeed, if S in (2) is instead possibly non-convex or non-closed, then replacing
S by its closed convex hull does not change the optimal value z (c) (Lemma 8 in Jaggi
∗
(2011)). Thus, this basic equivalence for linear optimization problems implies that our
methodology can be applied to combinatorial and mixed-integer optimization problems,
which we elaborate further on in Section 3.2. Since S is assumed to be fixed and known
with certainty, every problem instance can be described by the corresponding cost vec-
tor, hence the dependence on c in (2). When solving a particular instance where c is
unknown, a prediction for c is used instead. We assume access to a practically efficient
optimization oracle, w ∗ (c), that returns a solution of P(c) for any input cost vector. For
instance, if (2) corresponds to a linear, conic, or a mixed-integer optimization problem,
then a commercial optimization solver or a specialized algorithm suffices for w ∗ (c).
2. Training data of the form (x ,c ),(x ,c ),...,(x ,c ), where x ∈X is a feature vector
|              |     |            |             | 1 1 | 2          | 2   |      | n n | i   |     |
| ------------ | --- | ---------- | ----------- | --- | ---------- | --- | ---- | --- | --- | --- |
| representing |     | contextual | information |     | associated |     | with | c . |     |     |
i
Rd,
3. A hypothesis class H of cost vector prediction models f : X → where cˆ:= f(x) is
interpreted as the predicted cost vector associated with feature vector x.
|     |     |     | Rd  | Rd  | R   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
4. A loss function ℓ(·,·) : × → , whereby ℓ(cˆ,c) quantifies the error in making
+
| prediction |     | cˆwhen the | realized | (true) | cost | vector |     | is actually | c.  |     |
| ---------- | --- | ---------- | -------- | ------ | ---- | ------ | --- | ----------- | --- | --- |
Given the loss function ℓ(·,·) and the training data (x ,c ),...,(x ,c ), the empirical risk
|     |     |     |     |     |     |     |     | 1 1 | n n |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
minimization (ERM) principle states that we should determine a prediction model f ∈H
∗
| by solving | the | optimization | problem |     |     |     |     |     |     |     |
| ---------- | --- | ------------ | ------- | --- | --- | --- | --- | --- | --- | --- |
n
1
|     |     |     |     | min |     | ℓ(f(x |     | ),c ) . |     | (3) |
| --- | --- | --- | --- | --- | --- | ----- | --- | ------- | --- | --- |
|     |     |     |     |     | n   |       | i   | i       |     |     |
f
|     |     |     |     |     | ∈H  | i=1 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
X
Providedwiththepredictionmodelf andgivenafeaturevectorx,thepredict-then-optimize
∗
decision rule is to choose the optimal solution with respect to the predicted cost vector,
i.e., w ∗ (f ∗ (x)). Example 1 in Appendix A contextualizes our framework in the context of a
| network | optimization |     | problem. |     |     |     |     |     |     |     |
| ------- | ------------ | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
In standard applications of the “Predict, then Optimize” framework, as in Example 1, the
loss function that is used is completely independent of the nominal optimization problem.
In other words, the underlying structure of the optimization problem P(·) does not factor
into the loss function and therefore the training of the prediction model. For example, when

| 10  |     |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |
| --- | --- | --- | --- | ---------- | ---------- | --------------------------- |
1kcˆ−ck2,
ℓ(cˆ,c)= this corresponds to the least squares (LS) loss function. Moreover, if H
2 2
is a set of linear predictors, then (3) reduces to a standard least squares linear regression
problem. In contrast, our focus in Section 3 is on the construction of loss functions that
measure decision errors in predicting cost vectors by leveraging problem structure.
Let p bethe dimension of a feature vector, d be the dimension ofa decision
| Useful | Notation. |     |     |     |     |     |
| ------ | --------- | --- | --- | --- | --- | --- |
cTw
vector, and n be the number of training samples. Let W (c):=argmin denote
|     |     |     |     |     | ∗   | w S |
| --- | --- | --- | --- | --- | --- | --- |
∈
Rd
the set of optimal solutions of P(·), and let w (·): →S denote a particu(cid:8)lar o(cid:9)racle for
∗
solving P(·). That is, w (·) is a fixed deterministic mapping such that w (c)∈W (c). Note
|     |     | ∗   |     |     |     | ∗ ∗ |
| --- | --- | --- | --- | --- | --- | --- |
that nothing special is assumed about the mapping w (·), hence w (c) may be regarded as
|     |     |     |     | ∗   |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- |
an arbitrary element of W (c). Let ξ (·):Rd →R denote the support function of S, which
|     |     | ∗   | S   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
{cTw}.
is defined by ξ S (c) := max w S Since S is compact, ξ S (·) is finite everywhere, the
∈
c∈Rd,
maximum in the definition is attained for every and note that ξ (c)=−z (−c) =
S ∗
(−c)forallc∈Rd.Recallalsothatξ
| cTw        |     |      | (·)isaconvexfunction.Foragivenconvexfunction |     |      |     |
| ---------- | --- | ---- | -------------------------------------------- | --- | ---- | --- |
| ∗          |     |      | S                                            |     |      |     |
| h(·):Rd→R, |     | g∈Rd |                                              |     | c∈Rd |     |
recall that is a subgradient of h(·) at if h(c)≥h(c)+gT(c −c)
′ ′
for all c ∈Rd, and the set of subgradients of h(·) at c is denoted by ∂h(c). For two matrices
′
B ,B ∈ Rd p, the trace inner product is denoted by B •B :=trace(BTB ). Finally, we
| 1 2 | ×   |     |     |     | 1 2 | 2   |
| --- | --- | --- | --- | --- | --- | --- |
1
| note that | the name | of the framework | is inspired | by Farias | (2007). |     |
| --------- | -------- | ---------------- | ----------- | --------- | ------- | --- |
| 3. SPO    | Loss     | Functions        |             |           |         |     |
Herein, we introduce several loss functions that fall into the predict-then-optimize paradigm,
but thatarealsosmart inthatthey takethenominaloptimizationproblemP(·)into account
when measuring errors in predictions. We refer to these loss functions as Smart “Predict,
then Optimize” (SPO) loss functions. As a starting point, let us consider a true SPO loss
function that exactly measures the excess cost incurred when making a suboptimal decision
due to an imprecise cost vector prediction. Following the PO paradigm, given a cost vector
prediction cˆ, a decision w (cˆ) is implemented based on solving P(cˆ). After the decision w (cˆ)
∗ ∗
is implemented, the cost incurred is with respect to the cost vector c that is actually realized.
The excess cost due to the fact that w (cˆ) may be suboptimal with respect to c is then
∗
cTw (cˆ)−z (c), which we call the SPO loss. In Figure 1, we show how two predicted values
| ∗   | ∗   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
of c with the same prediction error can result in different decisions and different SPO losses.
In fact, Figure 1 shows that the SPO loss can be 0 when S is a polyhedron if −cˆlies in the
cone corresponding to the extreme point w (c), or when S is an ellipse and cˆis in the same
∗

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 11
Figure1 Geometric Illustration of SPO Loss
(a) Polyhedral feasible region (b) Elliptic feasible region
Note. In these two figures, we consider a two-dimensional polyhedron and ellipse for the feasible region S. We plot
the (negative) of the true cost vector c, as well as two candidate predictions cˆA and cˆB that are equidistant from
c and thus have equivalent LS loss. One can see that the optimal decision for cˆA coincides with that of c, since
w∗(cˆA)=w∗(c). In the polyhedron example, any predicted cost vector whose negative is not in the gray region will
result in awrongdecision, where asin theellipse exampleanypredictedcost vectorthat isnot exactlyparallel with
c results in a wrong decision.
direction and parallel to c. Definition 1 formalizes this true SPO loss associated with making
the prediction cˆwhen the actual cost vector is c, given a particular oracle w (·) for P(·).
∗
Definition 1 (SPO Loss). Given a cost vector prediction cˆ and a realized cost
vector c, the true SPO loss
ℓw∗
(cˆ,c) w.r.t. optimization oracle w (·) is defined as
SPO ∗
ℓw∗ (cˆ,c):= cTw (cˆ)−z (c) .
SPO ∗ ∗
Note that there is an unfortunate deficiency in Definition 1, which is the dependence on
the particular oracle w (·) used to solve (2). Practically speaking, this deficiency is not a
∗
major issue since we should usually expect w (cˆ) to be a unique optimal solution, i.e., we
∗
should expect W (cˆ) to be a singleton. Note that if any solution from W (cˆ) may be used by
∗ ∗
the loss function, then the loss function essentially becomes min w W∗(cˆ) cTw−z ∗ (c). Thus, a
∈
prediction model would then be incentivized to always make the degenerate prediction cˆ=0
since W (0)=S. This would then imply that the SPO loss is 0.
∗
In any case, if one wishes to address the dependence on the particular oracle w (·) in
∗
Definition 1, then it is most natural to “break ties” by presuming that the implemented
decision has worst-case behavior with respect to c. Definition 2 is an alternative SPO loss
function that does not depend on the particular choice of the optimization oracle w (·).
∗

| 12  |     |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |
| --- | --- | --- | --- | ---------- | ---------- | --------------------------- | --- |
Definition 2 (Unambiguous SPO Loss). Given a cost vector prediction cˆand a real-
ized cost vector c, the (unambiguous) true SPO loss ℓ (cˆ,c) is defined as ℓ (cˆ,c) :=
SPO SPO
| max W∗(cˆ) | cTw −z | (c). |     |     |     |     |     |
| ---------- | ------ | ---- | --- | --- | --- | --- | --- |
| w          |        | ∗    |     |     |     |     |     |
∈
Notethat(cid:8)Defin(cid:9)ition2presentsaversionofthetrueSPOlossthatupperboundstheversion
|     |     |     | ℓw∗ |     |     | Rd. |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
from Definition 1, i.e., it holds that (cˆ,c) ≤ ℓ (cˆ,c) for all cˆ,c ∈ As mentioned
|     |     |     | SPO | SPO |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
previously, the distinction between Definitions 1 and 2 is only relevant in degenerate cases.
In the results and discussion herein, we work with the unambiguous true SPO loss given by
Definition 2. Related results may often be inferred for the version of the true SPO loss given
by Definition 1 by recalling that Definition 2 upper bounds Definition 1 and that the two
loss functions are almost always equal except for degenerate cases where W (cˆ) has multiple
∗
| optimal solutions. |     |     |     |     |     |     |     |
| ------------------ | --- | --- | --- | --- | --- | --- | --- |
Notice that ℓ (cˆ,c) is impervious to the scaling of cˆ, in other words it holds that
SPO
ℓ (αcˆ,c)=ℓ (cˆ,c) for all α>0. This property is intuitive since the true loss associated
| SPO | SPO |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
with prediction cˆshould only depend on the optimal solution of P(·), which does not depend
on the scaling of cˆ. Moreover, this property is also shared by the 0-1 loss function in binary
classification problems. Namely, labels can take values in the set {−1,+1} and the predic-
tion model predicts values in R. If the predicted value has the same sign as the true value,
the loss is 0, and otherwise the loss is 1. That is, given a predicted value cˆ∈R and a label
c∈{−1,+1}, the 0-1 loss function is defined by ℓ (cˆ,c):=1(sgn(cˆ)=c) where sgn(·) is the
0 1
−
sign function and 1(·) is an indicator function equal to 1 if its input is true and 0 otherwise.
Therefore, the 0-1 loss function is also independent of the scale on the predictions. This
similarity is not a coincidence; in fact, Proposition 1 illustrates that binary classification is
a special case of the SPO framework. All proofs can be found in Appendix B.
Proposition 1 (SPO Loss Generalizes 0-1 loss). When S = [−1/2,+1/2] and c ∈
{−1,+1}, then ℓ (cˆ,c)= 1(sgn(cˆ) =c), i.e., the SPO loss function exactly matches the
SPO
| 0-1 loss function | associated | with | binary | classification. |     |     |     |
| ----------------- | ---------- | ---- | ------ | --------------- | --- | --- | --- |
Now, given the training data, we are interested in determining a cost vector prediction
model with minimal true SPO loss. Therefore, given the previous definition of the true SPO
loss ℓ (·,·), the prediction model would be determined by following the empirical risk
SPO
minimization principle as in (3), which leads to the following optimization problem:
n
1
|     |     |     | min | ℓ (f(x | ),c ) . |     | (4) |
| --- | --- | --- | --- | ------ | ------- | --- | --- |
|     |     |     | n   | SPO i  | i       |     |     |
f
∈H i=1
X

| Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     | 13  |
| ---------- | ---------- | --------------------------- | --- | --- | --- | --- | --- |
Unfortunately, the above optimization problem is difficult to solve, both in theory and in
practice. Indeed, for a fixed c, ℓ (·,c) may not even be continuous in cˆ since w (cˆ) (and
|     |     |     | SPO |     |     | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
the entire set W (cˆ)) may not be continuous in cˆ. Moreover, since Proposition 1 demon-
∗
strates that our framework captures binary classification, solving (4) is at least as difficult
as optimizing the 0-1 loss function, which may be NP-hard in many cases (Ben-David et al.
2003). We are therefore motivated to develop approaches for producing “reasonable” approx-
imate solutions to (4) that (i) outperform standard PO approaches, and (ii) are applicable
to large-scale problems where the number of training samples n and/or the dimension of the
| hypothesis | class        | H may   | be very large. |     |     |     |     |
| ---------- | ------------ | ------- | -------------- | --- | --- | --- | --- |
| 3.1. An    | Illustrative | Example |                |     |     |     |     |
In order to build intuition, we now compare the SPO loss against the classical least squares
(LS) loss function via an illustrative example. Consider a very simple shortest path problem
with two nodes s and t. There are two edge that go from s to t, edge 1 and edge 2. Thus, a
cost vector c is 2-dimensional in this setting, and the goal is to simply choose the edge with
the lower cost. We shall not observe c directly at the decision-making time, but rather just a
1-dimensional feature x associated with the vector c. Our data consists of (x ,c ) pairs, and
i i
| c are generated |     | nonlinearly | as a function | of x .             |              |           |     |
| --------------- | --- | ----------- | ------------- | ------------------ | ------------ | --------- | --- |
| i               |     |             |               | i                  |              |           |     |
|                 |     | Figure2     | Difference    | between prediction | and decision | residuals |     |
|                 | (a) | Prediction  | residuals     |                    | (b) Decision | residuals |     |
Note. In (a), the residuals for the LS loss function are marked by the dashed lines. The residual is the distance
between theprediction and the truevalue. In (b), theresiduals for theSPO loss function are marked by thedashed
blacklines. Theresidualis0whenthepredictedvaluesareintherightorder.Otherwise,theresidual isthedistance
between thetruevalues.
The goal of the decision maker is to predict the cost of each edge from the feature using a
simple linear regression model. The intersection of the two lines (corresponding to each edge)

14 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
willsignalthedecisionboundaryinthepredict-then-optimizeframework.Thedecisionmaker
shall try both the SPO and LS loss functions to do the linear regression. In Figure 2, we
illustrate the difference between LS and SPO by visualizing the residuals for one particular
dataset and linear models for prediction the edge 1 and edge 2 costs. In LS regression, one
minimizes the sum of the residuals squared, which is denoted by the dashed green and red
lines in Figure 2(a). When using SPO loss, we consider “decision residuals” which only occur
when the predictions result in choosing the wrong edge. In these cases, the SPO cost is the
magnitude difference between the two true costs of edge 1 and edge 2, as depicted in Figure
2(b).
In Figure 3, we consider another dataset, but this time plot the optimal LS and SPO
linear regression models. In the first panel of Figure 3, we plot the dataset and the optimal
decision boundary. In the second panel, we plot the best LS fit to the data, and in the last
two panels we plot two different optimal solutions to the SPO linear regression. (In fact, the
SPO fitted models are also optimal for SPO+ loss which we derive in Section 3.2.) Note that
the the SPO loss in Figure 3 is 0, as there are no decision errors as described in Figure 2.
One can see from Figure 3 that the LS lines very closely approximate the nonlinear data,
although the decision boundary for LS is quite far from the optimal decision boundary. For
any value of x between the dotted black and red lines, the decision maker will choose the
wrong edge. In contrast, the SPO lines need not approximate the data well at all, yet its
decision boundary is nearly-optimal. In fact, the SPO lines have 0 training error, despite
not fitting the data at all. The key intuition is that the SPO loss is incurred anytime the
wrong edge is chosen, and in this example one can construct lines that cross at the right
decision boundary so that the wrong edge is never chosen, resulting in zero SPO loss. Note
that the only important consideration is where the lines intersect, and thus the SPO linear
regression does not necessarily minimize prediction error. Of course, a convex combination
of SPO and LS loss may be used to overcome the unusual looking lines generated. In fact,
there are infinitely optimal solutions to the ERM problem for the SPO loss, all of which just
require that the intersection of the lines occurs between the x values of 0.8 and 0.9.
3.2. The SPO+ Loss Function
In this section, we focus on deriving a tractable surrogate loss function that reasonably
approximates ℓ (·,·). Our surrogate function ℓ (·,·), which we call the SPO+ loss
SPO SPO+
function, can be derived in a few steps that we shall carefully justify below. Ideally, when

| Elmachtoub andGrigas: | Smart“Predict,thenOptimize” |                      |          |     | 15  |
| --------------------- | --------------------------- | -------------------- | -------- | --- | --- |
|                       |                             | Figure3 Illustrative | Example. |     |     |
Note. The circles correspond to edge 1 costs and the squares correspond to edge 2 costs. Red lines and points
correspond to the least squares fit and predictions, while green lines and points correspond to the SPO fit and
predictions. The vertical dotted lines correspond to the decision boundaries under the true and prediction models.
The SPO+ decision boundary in thisstylized example coincides with theSPO decision boundary.
finding the prediction model that minimizes the empirical risk using the SPO+ loss, this
prediction model will also approximately minimize (4), the empirical risk using the SPO loss.
α∈R,
To begin the derivation of the SPO+ loss, we first observe that for any the SPO
| loss can be written | as  |     |     |     |     |
| ------------------- | --- | --- | --- | --- | --- |
cTw−αcˆTw
|     | ℓ (cˆ,c)= | max    | +αz ∗ (cˆ)−z | ∗ (c) | (5) |
| --- | --------- | ------ | ------------ | ----- | --- |
|     | SPO       | W∗(cˆ) |              |       |     |
w
∈
|     |     | (cid:8) | (cid:9) |     |     |
| --- | --- | ------- | ------- | --- | --- |

| 16  |     |     |     |     |     |     |     | Elmachtoub |     | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ---------- | --- | --------------------------- | --- | --- |
since z (cˆ)=cˆTw for all w∈W (cˆ). Clearly, replacing the constraint w∈W (cˆ) with w∈S
|     | ∗   |     |     |     | ∗   |     |     |     |     |     |     | ∗   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
in (5) results in an upper bound. Since this is true for all values of α, then
cTw−αcˆTw
|     |     | ℓ   | (cˆ,c) | ≤   | inf | max |     |     | +αz | ∗ (cˆ) | −z  | ∗ (c) . |     | (6) |
| --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | ------ | --- | ------- | --- | --- |
SPO
|     |     |     |     |     | α        | w S     |     |     |         |     |          |     |     |     |
| --- | --- | --- | --- | --- | -------- | ------- | --- | --- | ------- | --- | -------- | --- | --- | --- |
|     |     |     |     |     | (cid:26) | ∈       |     |     |         |     | (cid:27) |     |     |     |
|     |     |     |     |     |          | (cid:8) |     |     | (cid:9) |     |          |     |     |     |
In fact, one can show that inequality (6) is actually an equality using duality theory, and
moreover, the optimal value of α tends to ∞. Intuitively, one can see that as α gets large,
cTw
then the term in the inner maximization objective becomes negligible and the solution
tends to w (αcˆ) = w (cˆ). Thus, as α tends to ∞, the inner maximization over S can be
|     | ∗   |     | ∗   |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
replaced with maximization over W (cˆ), which recovers (5). We formalize this equivalence
∗
| in  | Proposition | 2 below. |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | ----------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proposition 2 (Dual Representation of SPO Loss). For any cost vector prediction
| cˆ∈Rd |     |     |     |     | c∈Rd, |     |     |     |     |     |     |     |     |     |
| ----- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and realized cost vector the function α7→max cTw−αcˆTw +αz (cˆ) is
|     |     |     |     |     |     |     |     |     |     | w   | S   |     |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∈
monotone decreasing on R, and the true SPO loss function may b(cid:8)e expressed a(cid:9)s
cTw−αcˆTw
|     |     | ℓ   | (cˆ,c) | =   | lim        | max |         |     | +αz     | (cˆ) | −z       | (c) . |     | (7) |
| --- | --- | --- | ------ | --- | ---------- | --- | ------- | --- | ------- | ---- | -------- | ----- | --- | --- |
|     |     | SPO |        |     |            |     |         |     |         | ∗    |          | ∗     |     |     |
|     |     |     |        |     | α          | w S |         |     |         |      |          |       |     |     |
|     |     |     |        |     | →∞(cid:26) | ∈   |         |     |         |      | (cid:27) |       |     |     |
|     |     |     |        |     |            |     | (cid:8) |     | (cid:9) |      |          |       |     |     |
Using Proposition 2, we shall now revist the SPO ERM problem (4) which can be written
as
n
1
|     | min |     | lim        | max | cTw−α   |     | f(x | )Tw     | +α z | (f(x | ))       | −z (c ) |     |     |
| --- | --- | --- | ---------- | --- | ------- | --- | --- | ------- | ---- | ---- | -------- | ------- | --- | --- |
|     |     |     |            |     |         |     | i i |         | i    | ∗    | i        | ∗ i     |     |     |
|     |     | n   | αi         |     |         | i   |     |         |      |      |          |         |     |     |
|     | f   |     |            |     | w S     |     |     |         |      |      |          |         |     |     |
|     | ∈H  | i=1 | →∞(cid:26) |     | ∈       |     |     |         |      |      | (cid:27) |         |     |     |
|     |     | X   |            |     | (cid:8) |     |     | (cid:9) |      |      |          |         |     |     |
1 n
|     | = min |     | lim        | max | cTw−α |     | f(x | )Tw | +α f(x | )Tw | (α  | f(x ))   | −z (c ) |     |
| --- | ----- | --- | ---------- | --- | ----- | --- | --- | --- | ------ | --- | --- | -------- | ------- | --- |
|     |       |     |            |     |       | i   | i i |     | i      | i   | ∗   | i i      | ∗ i     |     |
|     | f     | n   | αi         |     | w S   |     |     |     |        |     |     |          |         |     |
|     | ∈H    | i=1 | →∞(cid:26) |     | ∈     |     |     |     |        |     |     | (cid:27) |         |     |
X
|     |       |     |     |     | (cid:8)  |     |     | (cid:9) |     |     |       |      |      |     |
| --- | ----- | --- | --- | --- | -------- | --- | --- | ------- | --- | --- | ----- | ---- | ---- | --- |
|     |       | 1   |     | n   |          |     |     |         |     |     |       |      |      |     |
|     | = min | lim |     | max | cTw−αf(x |     | )Tw | +αf(x   |     | )Tw | (αf(x | ))−z | (c ) |     |
|     |       |     |     |     |          | i   | i   |         |     | i   | ∗     | i ∗  | i    |     |
|     | f     | nα  | (   | w   | S        |     |     |         |     |     |       |      | )    |     |
|     | ∈H    |     | →∞  | i=1 | ∈        |     |     |         |     |     |       |      |      |     |
|     |       |     |     | X   | (cid:8)  |     |     | (cid:9) |     |     |       |      |      |     |
n
1
|     | ≤ min |     | max | cTw−2f(x |     | )Tw | +2f(x   |     | )Tw (2f(x |     | ))−z | (c ) |     | (8) |
| --- | ----- | --- | --- | -------- | --- | --- | ------- | --- | --------- | --- | ---- | ---- | --- | --- |
|     |       |     |     |          |     | i   |         | i   | ∗         |     | i    | ∗ i  |     |     |
|     |       | n   |     | i        |     |     |         |     |           |     |      |      |     |     |
|     | f     |     | w   | S        |     |     |         |     |           |     |      |      |     |     |
|     | ∈H    | i=1 | ∈   |          |     |     |         |     |           |     |      |      |     |     |
|     |       | X   |     | (cid:8)  |     |     | (cid:9) |     |           |     |      |      |     |     |
1 n
|     | ≤ min |     | max | cTw−2f(x |     | )Tw | +2f(x |     | )Tw (c | )−z | (c  | ) . |     | (9) |
| --- | ----- | --- | --- | -------- | --- | --- | ----- | --- | ------ | --- | --- | --- | --- | --- |
|     |       |     |     | i        |     | i   |       | i   | ∗      | i   | ∗ i |     |     |     |
|     | f     | n   | w   | S        |     |     |       |     |        |     |     |     |     |     |
|     | ∈H    | i=1 | ∈   |          |     |     |       |     |        |     |     |     |     |     |
X
|     |     |     |     | (cid:8) |     |     | (cid:9) |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ------- | --- | --- | ------- | --- | --- | --- | --- | --- | --- | --- |
The first equality follows from the fact that z (α f(x ))=α z (f(x )) for any α >0. The
|     |     |     |     |     |     |     |     | ∗ i | i   | i   | ∗   | i   | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
second equality follows from the observation that all of the α variables are tending to the
i
same value, so we can replace them with one variable which we call α. The first inequality
follows from Proposition 2, in particular that setting α=2 in (6) results in an upper bound

| Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     |     |     | 17  |
| ---------- | ---------- | --------------------------- | --- | --- | --- | --- | --- | --- | --- |
on the SPO loss (we shall revisit this specific choice below). Finally, the second inequality
follows from the fact that w (c ) is a feasible solution of P(2f(x )).
|     |     |     | ∗   | i   |     |     | i   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
The summand expression in (9) is exactly what we refer to as the SPO+ loss function,
| which | we formally | state | in Definition |     | 3.  |     |     |     |     |
| ----- | ----------- | ----- | ------------- | --- | --- | --- | --- | --- | --- |
Definition 3 (SPO+ Loss). Given a cost vector prediction cˆand a realized cost vector
c, the SPO+ loss is defined as ℓ (cˆ,c):=max cTw−2cˆTw +2cˆTw (c)−z (c).
|     |     |     |     | SPO+ |     | w S |     | ∗ ∗ |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
∈
Recall that ξ (·) is the support function of S, i.e., ξ S(cid:8)(c):=max {cTw}. Using this nota-
|     |     | S   |     |     |     |     | w (cid:9)S |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- |
∈
(c−2cˆ)+2cˆTw
tion, the SPO+ loss may be equivalently expressed as ℓ SPO+ (cˆ,c)=ξ S ∗ (c)−
z ∗ (c).
Before proceeding, we shall provide reasoning as to why inequalities (8) and (9), which
were used to derive SPO+, are indeed reasonable approximations. Although inequality (8)
could have been derived without the intermediary steps before it, we now claim that this
inequality is actually an equality for many hypothesis classes. Namely, for any hypothesis
classHwheref ∈Himpliesαf ∈Hforallα≥0,thentheinequalityistightsinceminimizing
over αf is equivalent to minimizing over 2f. For example, the hypothesis class of linear
models satisfies this property since all scalar multiples of linear models are also linear. Note
that α being absorbed into the hypothesis class was possible because the α terms in each
i
summand can be replaced by a single α since they all tend to infinity. We specifically choose
α=2 (rather than any other positive scalar) because the Bayes risk minimizer of the SPO+
|     |     |     |     |     | E[c|x] |     |     | E[c|x]. |     |
| --- | --- | --- | --- | --- | ------ | --- | --- | ------- | --- |
loss (under some conditions) is exactly rather than a multiple of This notion
| will | be formalized | in  | Section | 4.  |     |     |     |     |     |
| ---- | ------------- | --- | ------- | --- | --- | --- | --- | --- | --- |
The final step, (9), in the derivation of our convex surrogate SPO+ loss function involves
approximating the concave (nonconvex) function z (·) with a first-order expansion. Namely,
∗
we apply the bound z (2f(x ))=2z (f(x ))≤2f(x )Tw (c ), which can be viewed as a first-
|     |     |     | ∗ i | ∗   | i   | i ∗ i |     |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
order approximation of z (f(x )) based on a supergradient computed at c (i.e., it holds
|     |     |     | ∗   | i   |     |     |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
that w (c ) ∈ ∂z (c )). Note that if f(x ) = c , then ℓ (f(x ),c ) = ℓ (f(x ),c ) = 0
|     | ∗ i | ∗ i |     |     | i   | i SPO | i i | SPO+ i i |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | -------- | --- |
which implies that when minimizing SPO+, intuitively we are trying to get f(x ) to be
i
close to c i . Therefore, one might expect w ∗ (c i ) to be a near-optimal solution to P(2f(x i ))
and thus inequality (9) would be a reasonable approximation. In fact, Section 4 provides
a consistency property under some assumptions that would suggest the prediction f(x ) is
i
indeed reasonably close to the expected value of c if the prediction model is trained on a
i
| sufficiently | large | dataset. |     |     |     |     |     |     |     |
| ------------ | ----- | -------- | --- | --- | --- | --- | --- | --- | --- |

18 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
Next, we state the following proposition which formally shows that the SPO+ loss is an
upper bound on the SPO loss and it is function is convex in cˆ. Note that while the SPO+
loss is convex in cˆ, in general it is not differentiable since ξ (·) is not generally differentiable.
S
However, Proposition 3 also shows that 2(w (c)−w (2cˆ−c)) is a subgradient of the SPO+
∗ ∗
loss, which is utilized in developing computational approaches in Section 5.
Proposition 3 (SPO+ Loss Properties). Given a fixed realized cost vector c, it holds
that:
1. ℓ (cˆ,c) ≤ ℓ (cˆ,c) for all cˆ∈Rd,
SPO SPO+
2. ℓ (cˆ,c) is a convex function of the cost vector prediction cˆ, and
SPO+
3. For any given cˆ, 2(w (c)−w (2cˆ−c)) is a subgradient of ℓ (·) at cˆ, i.e., 2(w (c)−
∗ ∗ SPO+ ∗
w (2cˆ−c))∈∂ℓ (cˆ,c).
∗ SPO+
The convexity of the SPO+ loss function is also shared by the hinge loss function, which is
a convex upper bound for the 0-1 loss function. Recall that the hinge loss given a prediction cˆ
is max{0,1−cˆ} if the true label is 1 and max{0,1+cˆ} if the true label is −1. More concisely,
the hinge loss can be written as max{0,1−ccˆ} where c∈{−1,+1} is the true label. The
hinge loss is central to the support vector machine (SVM) method, where it is used as a
convex surrogate to minimize 0-1 loss. Recall that, in this setting of binary classification, the
SPO loss exactly captures the 0-1 loss as formalized in Proposition 1. In the same setting,
it turns out that the SPO+ loss is equal to the hinge loss evaluated at 2cˆ, i.e., twice the
predicted value, which is formalized below in Proposition 4. This mild discrepancy is due to
our choice of α=2 in the above derivation of the SPO+ loss; the alternative choice of α=1
would yield the hinge loss exactly.
Proposition 4 (SPO+ Loss Generalizes Hinge Loss). Under the same conditions
as Proposition 1, namelywhen S=[−1/2,+1/2] and c∈{−1,+1}, it holds that ℓ (cˆ,c)=
SPO+
max{0,1−2ccˆ}, i.e., the SPO+ loss function is equivalent to the hinge loss function associ-
ated with binary classification.
Remark 1 (Connection to structured prediction). It is worth pointing out
that the previously described construction of the SPO+ loss bears some resemblance to the
construction of the structured hinge loss (Taskar et al. (2004, 2005), Tsochantaridis et al.
(2005), Nowozin et al. (2011)) in structured support vector machines (SSVMs). Moreover,
our problem setting expands upon that of structured prediction by utilizing the objective

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 19
cost of the nominal optimization problem to naturally define the SPO loss function. That
is, if we define w :=w (c ), then the modified dataset (x ,w ),(x ,w ),...,(x ,w ) may be
i∗ ∗ i 1 1∗ 2 2∗ n n∗
regarded as the training data of a structured prediction problem. However, this reduction
throws away valuable information about the cost vectors c , whereas the SPO+ loss function
i
naturally exploits this information and upper bounds the SPO loss. Hence, our framework
(and the surrogate SPO+ loss function) may be viewed as a type of refinement of the SSVM
problem (and the structured hinge loss) to settings where there is a natural cost structure.
Note that both the SPO+ loss and the structured hinge loss recover the regular hinge loss
of binary classification as a special case. The hinge loss satisfies a key consistency property
with respect to the 0-1 loss (Steinwart 2002), which justifies its use in practice. In Section 4
we show a similar consistency result for the SPO+ loss with respect to the SPO loss under
some mild conditions. On the other hand, the structured hinge loss is often inconsistent
(see, e.g., the discussion around equation (11) in Zhang (2004)), although there have been
results on characterizing properties of consistent loss function in multiclass classification and
structured prediction (Zhang 2004, Tewari and Bartlett 2007, Osokin et al. 2017). (cid:3)
Remark 2 (When P(·) is a combinatorial or mixed-integer problem). As
mentioned previously, the assumptions that S is convex and closed are without loss of
generality since one can simply replace a possibly non-convex or non-closed set with its
closed convex hull in (2) without changing the optimal value z (c). To be more concrete,
∗
suppose that S ˜ ⊆Rd is a bounded but possibly non-convex or non-closed set and that S is
the closed convex hull of S˜. Suppose further that the the oracle w (·) returns an optimal
∗
solution in S˜, i.e., w (c)∈argmin cTw⊆argmin cTw for all c∈Rd. For example, if
∗ w S˜ w S
∈ ∈
S˜ represents the feasible region of a combinatorial or mixed-integer optimization problem,
then the oracle would correspond to a practically efficient algorithm for this problem. Then,
˜
using the fact that linear optimization on S is equivalent to linear optimization on S, it is
easy to see that the SPO and SPO+ loss functions defined with respect to S˜ exactly equal
the corresponding loss functions defined with respect to S. Finally, using Proposition 3,
one can use the oracle w (c)∈argmin cTw to compute subgradients of the SPO+ loss
∗ w S˜
∈
function, which can be utilized in computational approaches as described in Section 5. (cid:3)
Applying the ERM principle as in (4) to the SPO+ loss yields the following optimization
problem for selecting the prediction model:
n
1
min ℓ (f(x ),c ) . (10)
SPO+ i i
f n
∈H i=1
X

| 20  |     |     |     | Elmachtoub | andGrigas: Smart“Predict,thenOptimize” |     |
| --- | --- | --- | --- | ---------- | -------------------------------------- | --- |
Much of the remainder of the paper describes results concerning problem (10). In Section
4 we demonstrate the aforementioned Fisher consistency result, in Section 5 we describe
several computational approaches for solving problem (10), and in Section 6 we demonstrate
that (10) often offers superior practical performance over standard PO approaches. Next, we
provide a theoretically motivated justification for using the SPO+ loss.
| 4. Consistency | of  | the SPO+ | Loss Function |     |     |     |
| -------------- | --- | -------- | ------------- | --- | --- | --- |
In this section, we prove a fundamental consistency property, known as Fisher consistency,
to describe when minimizing the SPO+ loss is equivalent to minimizing the SPO loss. The
Fisher consistency of a surrogate loss function means that under full knowledge of the data
distribution and no restriction on the hypothesis class, the function that minimizes the
surrogate loss also minimizes the true loss (Lin 2004, Zou et al. 2008). One may also say
that the surrogate loss is calibrated with the true loss (Bartlett et al. 2006). Our result is
analagous to the well-known consistency results of the hinge loss and logistic loss functions
with respect to the 0-1 loss – minimizing hinge and logistic loss under full knowledge also
minimizes the 0-1 loss – and provides theoretical motivation for their success in practice.
More formally, we let D denote the distribution of (x,c), i.e., (x,c)∼D, and consider the
population version of the true SPO risk (Bayes risk) minimization problem:
|     |     |     | min E | [ℓ (f(x),c)]. |     | (11) |
| --- | --- | --- | ----- | ------------- | --- | ---- |
|     |     |     | (x,c) | SPO           |     |      |
f ∼D
and the population version of the SPO+ risk minimization problem:
|     |     |     | min E | [ℓ (f(x),c)] | .   | (12) |
| --- | --- | --- | ----- | ------------ | --- | ---- |
|     |     |     | (x,c) | SPO+         |     |      |
f ∼D
Note here that we place no restrictions on f(·), meaning H consists of any measurable
| function | mapping features | to cost | vectors. |     |     |     |
| -------- | ---------------- | ------- | -------- | --- | --- | --- |
Definition 4 (Fisher Consistency). A loss function ℓ(·,·) is said to be Fisher con-
sistent with respect to the SPO loss if argmin E [ℓ(f(x),c)] (the set of minimizers of
f (x,c)
∼D
| the Bayes | risk of ℓ) also | minimizes | (11). |     |     |     |
| --------- | --------------- | --------- | ----- | --- | --- | --- |
To gain some intuition, let f S∗PO and f S∗PO+ denote any optimal solution of (11) and (12),
E[c|x].
respectively. From (1), one can see that an ideal value for f (x) is simply In fact, as
S∗PO
P(E[c|x])
long as the optimal solution of is unique with probability 1 (over the distribution
E[c|x]
of x ∈X), i.e., almost surely, then it is indeed the case is a minimizer of (11) (see

| Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |     | 21  |
| ---------- | ---------- | --------------------------- | --- | --- | --- | --- |
E[c|x]
Proposition 5 below). Moreover, any function that is almost surely equal to is also a
minimizer of (11). In Theorem 1, we show that under Assumption 1, any minimizer of the
(x)=E[c|x]
SPO+ population risk (12) must satisfy f almost surely and therefore also
S∗PO+
minimizes the SPO risk (11). In summary, the SPO+ loss is Fisher consistent with the SPO
| loss, under | Assumption | 1.  |     |     |     |     |
| ----------- | ---------- | --- | --- | --- | --- | --- |
Assumption 1. These assumptions imply Fisher consistency of the SPO+ loss function.
|           |         | (E[c|x]) |                 | P     | (E[c|x])|=1)=1. |     |
| --------- | ------- | -------- | --------------- | ----- | --------------- | --- |
| 1. Almost | surely, | W        | is a singleton, | i.e., | (|W             |     |
|           |         | ∗        |                 |       | x ∗             |     |
E[c|x].
2. For all x∈X, the distribution of c|x is centrally symmetric about its mean
Rd.
| 3. For | all x∈X, | the distribution | of c|x   | is continuous | on all of |     |
| ------ | -------- | ---------------- | -------- | ------------- | --------- | --- |
| 4. The | interior | of the feasible  | region S | is nonempty.  |           |     |
Theorem 1 (Fisher Consistency of SPO+). Suppose Assumption1 holds.Then,any
minimizer of the SPO+ risk (12) is almost surely (over the distribution of x∈X) equal to
E[c|x]
and is also a minimizer of the SPO risk (11). Thus, the SPO+ loss function is Fisher
| consistent | with respect | to the | SPO loss. |     |     |     |
| ---------- | ------------ | ------ | --------- | --- | --- | --- |
The key results to prove Theorem 1 are provided in Section 4.1, and the final proof is given
in the Appendix. We remark that Assumption 1.1 is only needed to show that E[c|x] is a
minimizer of the SPO risk. This assumption is rather mild as the set of points with multiple
optimal solutions typically has measure 0. In fact, Assumption 1.1 can be removed if one
uses Definition 1 of the SPO loss which uses a given optimization oracle. Assumption 1.2
E[c|x]
ensures that is a minimizer of the SPO+ risk. Note that a random vector d is centrally
|     |     |     | d−E[d] |     | E[d]−d, |     |
| --- | --- | --- | ------ | --- | ------- | --- |
symmetric about its mean if is equal in distribution to or equivalently d is
2E[d]−d.
equal in distribution to This symmetry condition is satisfied, for instance, when
the data is assumed to be of the form f(x)+ǫ where ǫ is a zero-mean Gaussian distribution
with a positive semi-definite covariance matrix. Finally, Assumptions 1.3 and 1.4, both of
which are standard, are used to show that E[c|x] uniquely minimizes the SPO+ risk except
possibly on a set of probability measure zero. Note that Assumptions 1.2 and 1.3 may be
relaxed to hold almost surely with respect to the probability measure of x∈X; but for ease
of presentation we state them for all x∈X. In Section 4.1, we discuss examples (provided in
the Appendix) that show how our result may not hold if one of the assumptions are violated.
Asmentioned previously, any minimizer for theleast squares (LS) risk is also almost surely
E[c|x],
equal to and thus the least squares loss is also Fisher consistent with respect to the

| 22  |     |     |     |     | Elmachtoub andGrigas: | Smart“Predict,thenOptimize” |     |     |
| --- | --- | --- | --- | --- | --------------------- | --------------------------- | --- | --- |
SPO loss. Thus, a priori, one cannot claim LS or SPO+ to be better than the other. Indeed,
we have derived a natural surrogate loss function, SPO+, directly from the SPO loss that
maintains a fundamental consistency property of the de facto standard LS loss function.
In fact, it is easy to see that under Assumption 1, any convex combination of the LS and
SPO+ loss functions is Fisher consistent. Since this consistency property applies under full
distributional information andno modelmisspecification (no restriction onhypothesis class),
we show in Section 6 that SPO+ indeed outperforms LS in several experimental settings,
due to its ability to tailor the prediction to the optimization task.
| 4.1. Key | Results | to Prove Fisher |     | Consistency |     |     |     |     |
| -------- | ------- | --------------- | --- | ----------- | --- | --- | --- | --- |
Throughout this section, we consider a non-parametric setup where the dependence on the
features x is dropped without loss of generality. To see this, first observe that the SPO risk
satisfies E [ℓ (f(x),c)]= E [E [ℓ (f(x),c) | x]] and likewise for the SPO+ risk.
|     | (x,c) SPO |     | x   | c SPO |     |     |     |     |
| --- | --------- | --- | --- | ----- | --- | --- | --- | --- |
∼D
Since there is no constraint on f(·) (the hypothesis class consists of all prediction models),
solving problems (11) and (12) is equivalent to optimizing each function value f(x) individu-
ally for all x∈X. Therefore, for the remainder of the section unless otherwise noted, we drop
the dependence on x. Thus, we now assume that the distribution D is only over c, and the
|     |     |     |     | (cˆ):=E |     |     | (cˆ):=E |     |
| --- | --- | --- | --- | ------- | --- | --- | ------- | --- |
SPO and SPO+ risk is defined as R [ℓ (cˆ,c)] and R [ℓ (cˆ,c)],
|     |     |     | SPO |     | c SPO | SPO+ | c   | SPO+ |
| --- | --- | --- | --- | --- | ----- | ---- | --- | ---- |
c¯:=E
respectively. For convenience, let us define [c] (note that we are implicitly assuming
c
| that c¯is | finite). |     |     |     |     |     |     |     |
| --------- | -------- | --- | --- | --- | --- | --- | --- | --- |
Next,wefullycharacterizetheminimizers ofthetrueSPOriskproblem(11)inthissetting.
Proposition 5 demonstrates that for any minimizer c of R (·), all of its corresponding
|     |     |     |     |     | ∗ SPO |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | --- |
solutions with respect to the nominal problem, W (c ), are also optimal solutions for P(c¯).
∗ ∗
In other words, minimizing the true SPO risk also optimizes for the expected cost in the
nominal problem (since the objective function is linear). Proposition 5 also demonstrates
that the converse is true – namely any cost vector prediction with a unique optimal solution
that also optimizes for the expected cost is also a minimizer of the true SPO risk.
Proposition 5 (SPO Minimizer). If a cost vector c is a minimizer of R (·), then
|     |     |     |     |     | ∗   |     | SPO |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
W (c ) ⊆ W (c¯). Conversely, if c is a cost vector such that W (c ) is a singleton and
| ∗ ∗      | ∗          |                  | ∗   |     |        | ∗ ∗ |     |     |
| -------- | ---------- | ---------------- | --- | --- | ------ | --- | --- | --- |
| W (c )⊆W | (c¯), then | c is a minimizer |     | of  | R (·). |     |     |     |
| ∗ ∗      | ∗          | ∗                |     |     | SPO    |     |     |     |
Example 2 in Appendix A demonstrates that, in order to ensure that c is a minimizer of
∗
R (·), it is not sufficient to allow c to be any cost vector such that W (c )⊆W (c¯). In
| SPO |     |     |     | ∗   |     |     | ∗ ∗ | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 23
fact, it may not be sufficient for c to be c¯. This follows from the unambiguity of the SPO
∗
loss function, which chooses a worst-case optimal solution in the event that the prediction
allows for more than one optimal solution.
Next, we provide Proposition 6 which shows sufficient conditions for c¯to be the minimizer
of the SPO+ risk and therefore the minimizer of the SPO risk, implying Fisher consistency.
We also provide conditions for when c¯ is the unique minimizer of the SPO+ risk, which
alleviates any concern that there may be alternate minimizers of the SPO+ risk which are
not Fisher consistent.
Proposition 6 (SPO+ Minimizer). Suppose that the distribution D of c is continuous
and centrally symmetric about its mean c¯ (i.e., c is equal in distribution to 2c¯−c).
a) Then c¯ minimizes R (·).
SPO+
b) In addition, suppose the interior of S is nonempty. Then c¯ is the unique minimizer of
R (·).
SPO+
The two important assumptions in Proposition 6 are that D is centrally symmetric about
its mean and continuous, both of which are not individually sufficient to ensure consistency
on their own. Example 3 in Appendix A demonstrates a situation where c is continuous on
Rd and the minimizer of SPO+ is unique, but it does not minimize the SPO risk. Example
4 in Appendix A demonstrates a situation where the distribution of c is symmetric about its
mean but there exists a minimizer of the SPO+ risk that does not minimize the SPO risk.
Example 5 in Appendix A demonstrates a case where the minimizer of SPO+ is not unique
if S is empty while c is continuous and centrally symmetric about its mean.
5. Computational Approaches
In this section, we consider computational approaches for solving the SPO+ ERM problem
(10). Herein, we focus on the case of linear predictors, H = {f : f(x) = Bx for some B ∈
Rd p}, with regularization possibly incorporated into the objective function, using the reg-
×
ularizer Ω(·):Rd p →R. (This is equivalent to working with the hypothesis class H={f :
×
f(x)=Bx for some B∈Rd p,Ω(B)≤ρ}forsomeρ>0.) Forexample, wemay use theridge
×
penalty Ω(B)= 1kBk2, where kBk denotes the Frobenius norm of B, i.e., the entry-wise
2 F F
ℓ norm. Other possibilities include an entry-wise ℓ penalty or the nuclear norm penalty,
2 1

24 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
i.e., an ℓ penalty on the singular values of B. In any case, these presumptions lead to the
1
following version of (10):
n
1
min ℓ (Bx ,c ) +λΩ(B) , (13)
SPO+ i i
B Rd×p n
∈ i=1
X
where λ≥0 is a regularization parameter. Since the SPO loss is convex as stated in Proposi-
tion 3, then the above problem is a convex optimization problem as long as Ω(·) is a convex
function.
We mainly consider two approaches for solving problem (13): (i) reformulations based on
modeling ℓ (·,c) using duality, and (ii) stochastic gradient based methods that instead
SPO+
rely only on an optimization oracle for problem (2). The reformulation based approach (i)
requires an explicit description of the feasible region S, for example if S is a polytope then
this approach necessitates working with anexplicit list of inequality constraints describing S.
On the other hand, the stochastic gradient based approach (ii) does not require an explicit
description of S and instead only relies on iteratively calling the optimization oracle w (·)
∗
in order to compute stochastic subgradients of the SPO+ loss (see Proposition 3). Therefore
it is much more straightforward to apply the stochastic gradient descent approach to prob-
lems with complicated constraints, such as nonlinear problems as well as combinatorial and
mixed-integer problems as mentioned in Remark 2. While approach (i) is more restrictive
in its requirements, it does offer a few advantages. Depending on the structure of S, for
example if S is a polytope with known linear inequality constraints, then approach (i) may
able to utilize off-the-shelf conic optimization solvers such as CPLEX and Gurobi that are
capable of producing high accuracy solutions for small to medium sized problem instances
(see Section 5.1). However, for large scale instances where d, p, and n might be very large,
conic solvers based on interior point methods do not scale as well. Stochastic gradient meth-
ods, on the other hand, scale much better to instances where n may be extremely large,
and possibly also to instances where d and p are large but the optimization oracle w (·) is
∗
efficiently computable due to the special structure of S. The details of the approach (ii) can
be found in Appendix C.
5.1. Reformulation Approach
We now discuss the reformulation approach (i), which aims to recast problem (13) in a form
that isamenable to popularoptimizationsolvers. To describe thisapproach, we presume that

| Elmachtoub |     | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |     | 25  |
| ---------- | --- | ---------- | --- | --------------------------- | --- | --- | --- | --- |
S is a polytope described by known linear inequalities, i.e., S ={w:Aw≥b} for some given
|     |     |     | A∈Rm |     | b∈Rm. |     |     |     |
| --- | --- | --- | ---- | --- | ----- | --- | --- | --- |
problem data d and The same approach may also be applied to particular
×
classes of nonlinear feasible regions, although the complexity of the resulting reformulated
problem will be different. The key idea is that when S is a polytope, then ℓ (·,c) is a
SPO+
(piecewise linear) convex functionof theprediction cˆandthereforethe epigraphof ℓ (·,c)
SPO+
can be tractably modeled with linear constraints by employing linear programming duality.
∈Rd x∈Rp,
Proposition 7 formalizes this approach. (Recall that, for w and wxT denotes
| d×p | outer | product |     | matrix | where (wxT) | =w x .) |     |     |
| --- | ----- | ------- | --- | ------ | ----------- | ------- | --- | --- |
ij i j
Proposition 7 (Reformulation of ERM for SPO+). Suppose S ={w :Aw ≥b} is
a polytope. Then the regularized SPO+ ERM problem (13) is equivalent to the following
| optimization |     |     | problem: |     |     |     |     |     |
| ------------ | --- | --- | -------- | --- | --- | --- | --- | --- |
n
1
|     | min |     | −bTp | +2(w | (c )xT)•B−z | (c ) + λΩ(B) |     |     |
| --- | --- | --- | ---- | ---- | ----------- | ------------ | --- | --- |
|     |     |     |      | i    | ∗ i i       | ∗ i          |     |     |
|     | B,p | n   |      |      |             |              |     |     |
X(cid:2) i=1
(cid:3)
|     | s.t. | ATp     | =2Bx | −c  |     |     | for all i∈{1,...,n} |      |
| --- | ---- | ------- | ---- | --- | --- | --- | ------------------- | ---- |
|     |      |         | i    | i   | i   |     |                     | (14) |
|     |      | p ∈Rm,p |      | ≥0  |     |     | for all i∈{1,...,n} |      |
|     |      | i       |      | i   |     |     |                     |      |
|     |      | B∈Rd    | p    | .   |     |     |                     |      |
×
Thus, as we can see, problem (14) is almost a linear optimization problem – the only part
that may be nonlinear is the regularizer Ω(·). For several natural choices of Ω(·), problem (7)
may be cast as a conic optimization problem that can be solved efficiently with interior point
methods. For instance, for the LASSO penalty where Ω(B)=kBk , then (14) is equivalent
1
to a linear program. If Ω(·) is the ridge penalty, Ω(B)= 1kBk2, then (14) is equivalent to a
2 F
quadratic program. If Ω(·) is the nuclear norm penalty, Ω(B)=kBk , then (14) is equivalent
∗
| to  | a semidefinite |     | program. |             |     |     |     |     |
| --- | -------------- | --- | -------- | ----------- | --- | --- | --- | --- |
| 6.  | Computational  |     |          | Experiments |     |     |     |     |
In this section, we present computational results of synthetic data experiments wherein we
empirically examine the quality of the SPO+ loss function for training prediction models,
using theshortest pathproblemandportfoliooptimizationasourexemplary problemclasses.
Following Section 5, we focus on linear prediction models, possibly with either ridge or
entrywise ℓ regularization. We compare the performance of four different methods:
1
|     | 1. the | previously |     | described | SPO+ method, | (13). |     |     |
| --- | ------ | ---------- | --- | --------- | ------------ | ----- | --- | --- |

26 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
2. the least squares method that replaces the SPO+ loss function in (13) with ℓ(cˆ,c)=
1kcˆ−ck2 and also uses regularization whenever SPO+ does.
2 2
3. an absolute loss function (i.e., ℓ ) approach that replaces the SPO+ loss function in (13)
1
with ℓ(cˆ,c)=kcˆ−ck and also uses regularization whenever SPO+ does.
1
4. arandomforestsapproachthatindependentlytrainsddifferentrandomforestmodelsfor
each component of the cost vector, using standard parameter settings of ⌈p/3⌉ random
features at each split and 100 trees.
Note that methods (2.), (3.) and (4.) above do not utilize the structure of S in any way
and hence may be viewed as independent learning algorithms with respect to each of the
components of the cost vector. For methods (1.), (2.), and (3.) above, we include an intercept
column in B that is not regularized. In order to ultimately measure and compare the perfor-
mance of the four different methods, we compute a “normalized” version of the SPO loss of
each of the four previously trained models on an independent test set of size 10,000. Specif-
ically, if (x˜ ,c˜ ),(x˜ ,c˜ ),...,(x˜ ,c˜ ) denotes the test set, then we define the normalized
1 1 2 2 ntest ntest
test SPOlossofapreviously trainedmodelf ˆ by NormSPOTest(f ˆ ):= P n i= te 1 stℓSPO(fˆ(x˜i),c˜i) .Note
P n i= te 1 stz∗(c˜i)
that we naturally normalize by the total optimal cost of the test set given full information,
which with high probability will be a positive number for the examples studied herein.
6.1. Shortest Path Problem
We consider a shortest path problem on a 5×5 grid network, where the goal is to go from
the northwest corner to the southeast corner and the edges only go south or east. In this
case, the feasible region S can be modeled using network flow constraints as in Example 1.
We utilize the reformulation approach given by Proposition 7 to solve the SPO+ training
problem(13).Specifically,weusetheJuMPpackageinJulia(Dunning et al.(2017))withthe
Gurobi solver to implement problem (14). The optimization problems required in methods
(2.) and (3.) are also solved directly using Gurobi. In some cases we use ℓ regularization
1
for methods (1.), (2.), and (3.), in which case, in order to tune the regularization parameter
λ, we try 10 different values of λ evenly spaced on the logarithmic scale between 10 6 and
−
100. Furthermore, we use a validation set approach where we train the 10 different models
on a training set of size n and then use an independent validation set of size n/4 to pick the
model that performs best with respect to the SPO loss.

| Elmachtoub andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     |     | 27  |
| --------------------- | --------------------------- | --- | --- | --- | --- | --- | --- |
Synthetic Data Generation Process. Let us now describe the process used for generating
the synthetic experimental data instances for both problem classes. Note that the dimen-
sion of the cost vector d =40 corresponds to the total number of edges in the 5×5 grid
network and that p is a given number of features. First, we generate a random matrix
B ∈ Rd p that encodes the parameters of the true model, whereby each entry of B is
| ∗ × |     |     |     |     |     |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- |
Bernoulli random variable that is equal to 1 with probability 0.5. We generate the training
data (x ,c ),(x ,c ),...,(x ,c ) and the testing data (x˜ ,c˜ ),(x˜ ,c˜ ),...,(x˜ ,c˜ ) according
| 1 1              | 2 2        | n n    |     | 1 1 | 2 2 | n n |     |
| ---------------- | ---------- | ------ | --- | --- | --- | --- | --- |
| to the following | generative | model: |     |     |     |     |     |
∈Rp
1. First, the feature vector x i is generated from a multivariate Gaussian distribution
| with i.i.d. | standard | normal entries, i.e., | x ∼N(0,I | ).  |     |     |     |
| ----------- | -------- | --------------------- | -------- | --- | --- | --- | --- |
|             |          |                       | i        | p   |     |     |     |
deg
|     |     |     |     |     | 1   |     | ·εj |
| --- | --- | --- | --- | --- | --- | --- | --- |
2. Then, the cost vector c is generated according to c = (B x ) +3 +1
|     |     | i   |     | ij       | √p ∗ i j |     | i        |
| --- | --- | --- | --- | -------- | -------- | --- | -------- |
|     |     |     |     | (cid:20) |          |     | (cid:21) |
for j = 1,...,d, and where c denotes the jth component(cid:16)of c and (B (cid:17)x ) denotes
|     |     | ij  |     |     | i   | ∗ i j |     |
| --- | --- | --- | --- | --- | --- | ----- | --- |
the jth component of B x . Here, deg is a fixed positive integer parameter and εj is a
|     |     | ∗ i |     |     |     |     | i   |
| --- | --- | --- | --- | --- | --- | --- | --- |
multiplicative noise term that is generated independently at random from the uniform
| distribution | on [1−ε¯,1+ε¯] | for some | parameter | ε¯≥0. |     |     |     |
| ------------ | -------------- | -------- | --------- | ----- | --- | --- | --- |
Note that the model for generating the cost vectors employs a polynomial kernel function
(see, e.g., Hofmann et al. (2008)), whereby the regression function for the cost vector given
E[c|x],
the features, i.e., is a polynomial function of x and the parameter deg dictates the
degree of the polynomial. Importantly, we still employ a linear hypothesis class for methods
(1.)-(3.) above, hence the parameter deg controls the amount of model misspecification and
as deg increases we expect the performance of the SPO+ approach to improve relative
to methods (2.) and (3.). When deg = 1, the expected value of c is indeed linear in x.
Furthermore, for large values of deg, the least squares method will be sensitive to outliers in
the cost vector generation process, which is our main motivation for also comparing against
the absolute loss approach that is less sensitive to outliers. On the other hand, the random
forestsmethodisanon-parametriclearningalgorithmandwillaccuratelylearntheregression
function for any value of deg. However, the practical performance of random forests depends
heavily onthesample size n and,for relatively small values ofn,randomforests may perform
poorly.
Results. In the following set of experiments on the shortest path problem we described, we
fix the number of features at p=5 throughout and, as previously mentioned, use a 5×5 grid
network,whichimpliesthatd=40.Hence,intotaltherearepd=200parameterstoestimate.

28 Elmachtoub andGrigas: Smart“Predict,thenOptimize”
Wevarythetrainingset sizen∈{100,1000,5000},wevarytheparameterdeg∈{1,2,4,6,8},
and we vary the noise half-width parameter ε¯∈{0,0.5}. For every value of n, deg, and ε¯,
we run 50 simulations, each of which has a different B and therefore different ground truth
∗
model. For the cases where n∈{100,1000}, we employ ℓ regularization for methods (1.)-
1
(3.), as previously described. When n=5000 we do not use any regularization (since it did
not appear to provide any value). As mentioned previously, for each simulation, we evaluate
the performance of the trained models by computing the normalized SPO loss on a test set
of 10,000 samples. The computation time for solving one ERM problem using the SPO+ loss
is approximately 0.5-1.0 seconds, 5-30 seconds, and 1-15 minutes for n∈{100,1000,5000},
respectively. Theothermethodscanbesolvedinafewsecondsusingwell-developedpackages.
Figure 4 summarizes our findings, and note that the box plot for each configuration of the
parameters is across the 50 independent trials.
From Figure 4, we can see that for small values of the deg parameter, i.e., deg∈{1,2},
the absolute loss, least squares, and SPO+ methods perform comparably, with the least
squares method slightly dominating in the case of noise with ε¯=0.5. The slight dominance
of least squares (and sometimes the absolute loss as well) in these cases might be explained
by some inherent robustness properties of the least squares loss. It is also plausible that,
since the SPO+ loss function is more intricate than the “simple” least squares loss function,
it may overfit in situations with noise and a small training set size. On the other hand,
as the parameter deg grows and the degree of model misspecification increases, then the
SPO+ approach generally begins to perform best across all instances except when n=5000,
in which case random forests performs comparably to SPO+. This behavior suggests that
the SPO+ loss is better than the competitors at leveraging additional data and stronger
nonlinear signals.
It is interesting to point out that random forests generally does not perform well except
when n=5000, in which case it performs comparably to SPO+, which uses a much simpler
linearhypothesis class.Indeed, whenn∈{100,1000},randomforestsalmostalways performs
worst, except for when n=1000 and deg∈{6,8}, in which case random forests outperforms
leastsquares,performscomparablytotheabsolutelossmethod,andisstronglydominatedby
SPO+. Indeed, the cases where n∈{1000,5000} and deg∈{6,8} suggest that least squares
is prone to outliers whereas the absolute loss is not, random forests is slow to converge due
to its non-parametric nature, and SPO+ is best able to adapt to the large degree of model
misspecification even with a modest amount of data (i.e., n=1000).

| Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |     |     |     |     |     | 29  |
| ---------- | ---------- | --- | --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Normalized SPO Loss vs. Polynomial Degree
|     | Method |                         | Absolute Loss        |     | Least Squares |     |     | Random Forests          |     | SPO+ |     |
| --- | ------ | ----------------------- | -------------------- | --- | ------------- | --- | --- | ----------------------- | --- | ---- | --- |
|     |        | Training Set Size = 100 |                      |     |               |     |     | Training Set Size = 100 |     |      |     |
|     |        |                         | Noise Half−width = 0 |     |               |     |     | Noise Half−width = 0.5  |     |      |     |
|     |        |                         |                      |     |               | 50% |     |                         |     |      | ●   |
| 40% |        |                         |                      |     | ●             |     |     |                         |     |      |     |
●
●
40%
30%
●
●
|     |     |     |     | ●●  |     | 30% |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
20%
●●
|     |                  |                          |      | ● ● |     | 20% | ● ●● |                          |     |     |     |
| --- | ---------------- | ------------------------ | ---- | --- | --- | --- | ---- | ------------------------ | --- | --- | --- |
| 10% |                  |                          |      | ●   |     |     | ●    | ●                        |     | ● ● |     |
|     |                  |                          |      | ●   |     |     |      | ●● ●                     |     |     |     |
|     |                  |                          |      |     |     |     |      | ● ●                      | ●   |     |     |
|     |                  |                          | ● ●● | ●   |     | 10% |      |                          | ●   | ●●● |     |
| 0%  |                  |                          | ● ●  |     |     |     |      |                          |     |     |     |
|     | ●● ●●● ●●●●●●●●● | ●● ●●                    | ●●●  |     |     |     |      |                          |     |     |     |
|     | 1                | 2                        | 4    | 6   | 8   |     | 1    | 2                        | 4   | 6   | 8   |
|     |                  | Training Set Size = 1000 |      |     |     |     |      | Training Set Size = 1000 |     |     |     |
ssoL OPS dezilamroN Noise Half−width = 0 Noise Half−width = 0.5
|     |     |     |     |     | ●   | 30% |     |     |     |     | ●●  |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20% |     |     |     |     |     |     |     |     |     |     | ●●  |
|     |     |     |     |     | ●   |     |     |     |     |     | ●   |
20%
|     |     |     |     |     | ●   |     |     |     |     |     | ●   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
10%
●
|     |     |     |     |     |     | ●   |     | ● ● ●● |     | ●●● |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
|     |     |     |     |     |     | 10% |     |        | ●   |     |     |
|     |     |     | ●   | ●   |     |     |     |        |     | ● ● |     |
0%
|     | ● ●●●●● ●●●●● | ● ●                      | ●                    |     |     |     |     |                          |     | ●   |     |
| --- | ------------- | ------------------------ | -------------------- | --- | --- | --- | --- | ------------------------ | --- | --- | --- |
|     | 1             | 2                        | 4                    | 6   | 8   |     | 1   | 2                        | 4   | 6   | 8   |
|     |               | Training Set Size = 5000 |                      |     |     |     |     | Training Set Size = 5000 |     |     |     |
|     |               |                          | Noise Half−width = 0 |     |     |     |     | Noise Half−width = 0.5   |     |     |     |
●
| 20% |     |     |     |     |     | 25% |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 15% |     |     |     |     |     | 20% |     |     |     |     |     |
●
|     |     |     |     |     |     |     | ●   | ●   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10% |     |     |     |     |     | 15% |     |     |     |     |     |
|     |     |     |     | ●   |     |     |     |     |     |     | ●   |
●●
●
| 5%  |     |     |     |     | ●●  | 10% |     |     |     | ●   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
●
●
●●●●●●
| 0%  | ● ● ● ●●●●● | ●●  | ●● ● ● ● |     |     | 5%  |     |     |     |     |     |
| --- | ----------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | 1           | 2   | 4        | 6   | 8   |     | 1   | 2   | 4   | 6   | 8   |
Polynomial Degree
Figure4 Normalized test set SPO loss for the SPO+, least squares, absolute loss, and random forests methods on
|      |           |              |     | shortest | path | problem instances. |     |     |     |     |     |
| ---- | --------- | ------------ | --- | -------- | ---- | ------------------ | --- | --- | --- | --- | --- |
| 6.2. | Portfolio | Optimization |     |          |      |                    |     |     |     |     |     |
Here we consider asimple portfolioselection problem based onthe classical Markowitz model
(Markowitz 1952). As discussed in Section 1, we presume that there are auxiliary features
that may be used to predict the returns of d different assets, but that the covariance matrix
of the asset returns does not depend onthe auxiliary features. Therefore, we consider a model
|     |     |     |     |     |     |     |     |     |     |     | Σ∈Rd d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ |
with a constraint that bounds the overall variance of the portfolio. Specifically, if ×
denotes the (positive semidefinite) covariance matrix of the asset returns and γ ≥0 is the
desired bound on the overall variance (risk level) of the portfolio, then the feasible region S
in (2) is given by S:={w:wTΣw≤γ,eTw≤1,w≥0}. Here e denotes the vector of all ones

| 30  |     |     |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |
| --- | --- | --- | --- | --- | ---------- | ---------- | --------------------------- | --- | --- |
and since we only require that eTw≤1, the cost vector c in (2) represents the negative of
the incremental returns of the assets above the risk-free rate. In other words, it holds that
c=−r˜ where r˜=r−r e, r represents the vector of asset returns, and r is the risk-free
|     |     | RF  |     |     |     |     |     | RF  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
rate. We use the SGD approach (Algorithm 1 of Appendix C) for training the SPO+ model
of method (1.). Training the SPO+ model takes 3 to 5 minutes for each ERM instance, while
the other methods typically take less than a second. For brevity, we defer the details of the
| experimental | setup | to Appendix | D.  |     |     |     |     |     |     |
| ------------ | ----- | ----------- | --- | --- | --- | --- | --- | --- | --- |
Figure 5 displays our results for this experiment. Generally we observe similar patterns
as in the shortest path experiment, although comparatively larger values of deg are needed
to demonstrate the relative superiority of SPO+. In summary across all of our experiments,
our results indicate that as long as there is some degree of model misspecification, then
SPO+ tends to offer significant value over competing approaches, and this value is further
strengthened in cases where more data available. The SPO+ approach is either always close
to the best approach, or dominating all other approaches, making it a fairly suitable choice
| across | all parameter | regimes. |     |     |     |     |     |     |     |
| ------ | ------------- | -------- | --- | --- | --- | --- | --- | --- | --- |
Normalized SPO Loss vs. Polynomial Degree
|     | Method | Absolute Loss           |     | Least Squares |     | Random Forests          |                  |     | SPO+ |
| --- | ------ | ----------------------- | --- | ------------- | --- | ----------------------- | ---------------- | --- | ---- |
|     |        | Training Set Size = 100 |     |               |     | Training Set Size = 100 |                  |     |      |
|     |        | Noise Factor = 1        |     |               |     |                         | Noise Factor = 2 |     |      |
|     |        |                         |     | ●             |     |                         | ●                |     |      |
● 10.0%
7.5%
●
8.0%
5.0%
●●
| ssoL OPS dezilamroN |     |     |     |     | 6.0% |     |     | ●     |     |
| ------------------- | --- | --- | --- | --- | ---- | --- | --- | ----- | --- |
|                     |     |     |     |     |      |     |     | ● ●●● |     |
●
|      |            | ●●●● ●●●●●● ●●●●● |      | ●   |      |     |     |     |     |
| ---- | ---------- | ----------------- | ---- | --- | ---- | --- | --- | --- | --- |
| 2.5% |            |                   |      |     | 4.0% |     |     |     |     |
|      | ●●●● ●●●●● |                   | ●● ● |     |      |     |     |     | ●   |
●●
|      | 1   | 4                        | 8   | 16  |      | 1                        | 4                | 8   | 16  |
| ---- | --- | ------------------------ | --- | --- | ---- | ------------------------ | ---------------- | --- | --- |
|      |     | Training Set Size = 1000 |     |     |      | Training Set Size = 1000 |                  |     |     |
|      |     | Noise Factor = 1         |     |     |      |                          | Noise Factor = 2 |     |     |
| 3.0% |     | ●●                       |     |     |      |                          | ●                |     |     |
|      |     |                          |     |     | 8.0% |                          | ● ● ●            |     |     |
● ● ●●
| 2.5% | ●   |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
●●●● ●
|      |        |     |     |     | 6.0% |     |     | ●●  |     |
| ---- | ------ | --- | --- | --- | ---- | --- | --- | --- | --- |
| 2.0% | ●● ● ● |     |     |     |      |     |     |     |     |
●
| 1.5% |     |     | ●   |     |      |     |     |     |        |
| ---- | --- | --- | --- | --- | ---- | --- | --- | --- | ------ |
|      |     |     |     |     | 4.0% |     |     |     | ●● ●●● |
●
| 1.0% |     |     |     |     |     |     |     |     | ●   |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|      | 1   | 4   | 8   | 16  |     | 1   | 4   | 8   | 16  |
Polynomial Degree
Figure5 Normalized test set SPO loss for the SPO+, least squares, absolute loss, and random forests methods on
|     |     |     | portfolio | optimization | instances. |     |     |     |     |
| --- | --- | --- | --------- | ------------ | ---------- | --- | --- | --- | --- |

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 31
7. Conclusion
In this paper, we provide a new framework for developing prediction models under the
predict-then-optimize paradigm. Our SPO framework relies on new types of loss functions
that explicitly incorporate the problem structure of the optimization problem of interest.
Our framework applies for any problem with a linear objective, even when there are integer
constraints.
Since the SPO loss function is nonconvex, we also derived the convex SPO+ loss function
using several logical steps based on duality theory. Moreover, we prove that the SPO+ loss is
consistent withrespect to theSPO loss, which isafundamental property ofany lossfunction.
In fact, our results also directly imply that the least squares loss function is also consistent
with respect to the SPO loss. Thus, least squares performs well when the ground truth is
near linear, although, at least empirically, SPO+ strongly outperforms all approaches when
there is model misspecification. In subsequent work, we have shown how to train decision
trees with SPO loss (Elmachtoub et al. 2020) and developed generalization bounds of the
SPOlossfunction(El Balghiti et al.2019).Naturally,therearemanyimportantdirectionsto
consider forfutureworkincluding moreempiricaltesting andcasestudies, handlingunknown
parameters in the constraints, and dealing with nonlinear objectives.
Acknowledgements
The authors gratefully acknowledge the support of NSF Awards CMMI-1763000, CCF-
1755705, and CMMI-1762744.
References
Ahuja, Ravindra K, Thomas L Magnanti, James B Orlin. 1993. Network flows: theory, algorithms, and
applications .
Angalakudati,Mallik,SiddharthBalwani,JorgeCalzada,BikramChatterjee,GeorgiaPerakis,NicolasRaad,
Joline Uichanco. 2014. Business analytics for flexible resource allocation under random emergencies.
Management Science 60(6) 1552–1573.
Aswani,Anil,Zuo-JunShen,AuyonSiddiq.2018. Inverseoptimizationwithnoisydata. Operations Research
66(3) 870–892.
Balkanski, Eric, Aviad Rubinstein, Yaron Singer. 2016. The power of optimization from samples. Advances
in Neural Information Processing Systems. 4017–4025.
Balkanski, Eric, Aviad Rubinstein, Yaron Singer. 2017. The limitations of optimization from samples. Pro-
ceedings of the 49th Annual ACM SIGACT Symposium on Theory of Computing. ACM, 1016–1027.

| 32  |     |     |     |     | Elmachtoub andGrigas: | Smart“Predict,thenOptimize” |
| --- | --- | --- | --- | --- | --------------------- | --------------------------- |
Ban, Gah-Yi, Noureddine El Karoui, Andrew EB Lim. 2018. Machine learning and portfolio optimization.
64(3) 1136–1154.
| Management | Science |     |     |     |     |     |
| ---------- | ------- | --- | --- | --- | --- | --- |
Ban, Gah-Yi, Cynthia Rudin. 2019. The big data newsvendor: Practical insights from machine learning.
| Operations | Research 67(1) | 90–108. |     |     |     |     |
| ---------- | -------------- | ------- | --- | --- | --- | --- |
Bartlett, Peter L, Michael I Jordan, Jon D McAuliffe. 2006. Convexity, classification, and risk bounds.
| Journal | of the American | Statistical | Association | 101(473) | 138–156. |     |
| ------- | --------------- | ----------- | ----------- | -------- | -------- | --- |
Ben-David, Shai, Nadav Eiron, Philip M Long. 2003. On the difficulty of approximately maximizing agree-
| ments. | Journal of Computer | and | System Sciences | 66(3) | 496–514. |     |
| ------ | ------------------- | --- | --------------- | ----- | -------- | --- |
Bertsekas,DimitriP.1973.Stochasticoptimizationproblemswithnondifferentiablecostfunctionals. Journal
| of Optimization | Theory | and Applications | 12(2) | 218–231. |     |     |
| --------------- | ------ | ---------------- | ----- | -------- | --- | --- |
Bertsekas, Dimitri P. 1999. Nonlinear programming. Athena scientific Belmont.
Bertsimas, Dimitris, Vishal Gupta, Nathan Kallus. 2018a. Data-driven robust optimization. Mathematical
|     | 167(2) 235–292. |     |     |     |     |     |
| --- | --------------- | --- | --- | --- | --- | --- |
Programming
Bertsimas, Dimitris, Vishal Gupta, Nathan Kallus. 2018b. Robust sample average approximation. Mathe-
| matical | Programming 171(1-2) |     | 217–282. |     |     |     |
| ------- | -------------------- | --- | -------- | --- | --- | --- |
Bertsimas, Dimitris, Vishal Gupta, Ioannis Ch Paschalidis. 2015. Data-driven estimation in equilibrium
| using inverse | optimization. | Mathematical | Programming |     | 153(2) 595–633. |     |
| ------------- | ------------- | ------------ | ----------- | --- | --------------- | --- |
Bertsimas, Dimitris, Nathan Kallus. 2020. From predictive to prescriptive analytics. Management Science
| 66(3) 1025–1044. |     |     |     |     |     |     |
| ---------------- | --- | --- | --- | --- | --- | --- |
Bertsimas, Dimitris, Aurélie Thiele. 2006. Robust and data-driven optimization: modern decision making
under uncertainty. Models, Methods, and Applications for Innovative Decision Making. INFORMS,
95–122.
Besbes, Omar, Yonatan Gur, Assaf Zeevi. 2015. Optimization in online content recommendation services:
18(1)
Beyond click-through rates. Manufacturing & Service Operations Management 15–33.
Besbes, Omar, Robert Phillips, Assaf Zeevi. 2010. Testing the validity of a demand model: An operations
perspective. Manufacturing & Service Operations Management 12(1) 162–183.
Borwein,Jonathan,AdrianSLewis.2010.Convex analysis andnonlinearoptimization: theoryandexamples.
| Springer | Science & Business | Media. |     |     |     |     |
| -------- | ------------------ | ------ | --- | --- | --- | --- |
Bottou, Léon. 2012. Stochastic gradient descent tricks. Neural networks: Tricks of the trade. Springer,
421–436.
Bottou,Léon,FrankE Curtis, JorgeNocedal.2018. Optimizationmethods for large-scalemachine learning.
60(2) 223–311.
| Siam Review |     |     |     |     |     |     |
| ----------- | --- | --- | --- | --- | --- | --- |
Boyd, Stephen, Stephen P Boyd, Lieven Vandenberghe. 2004. Convex optimization. Cambridge university
press.

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 33
Chan, Carri W, Vivek F Farias, Nicholas Bambos, Gabriel J Escobar. 2012. Optimizing intensive care unit
discharge decisions with patient readmissions. Operations research 60(6) 1323–1341.
Chan,CarriW,LindaVGreen,Yina Lu,NicoleLeahy,RogerYurt.2013. Prioritizingburn-injuredpatients
during a disaster. Manufacturing & Service Operations Management 15(2) 170–190.
Chan, Timothy CY, Tim Craig, Taewoo Lee, Michael B Sharpe. 2014. Generalized inverse multiobjective
optimization with application to cancer therapy. Operations Research 62(3) 680–695.
Cheung, Maurice, Adam N Elmachtoub, Retsef Levi, David B Shmoys. 2016. The submodular joint replen-
ishment problem. Mathematical Programming 158(1-2) 207–233.
Chu, Leon Yang, J George Shanthikumar, Zuo-Jun Max Shen. 2008. Solving operational statistics via a
bayesian analysis. Operations Research Letters 36(1) 110–116.
Cohen, Maxime C, Ngai-Hang Zachary Leung, Kiran Panchamgam,Georgia Perakis,Anthony Smith. 2017.
The impact of linear optimization on promotion planning. Operations Research 65(2) 446–468.
Den Boer, Arnoud V, Dirk D Sierag. 2016. Decision-based model selection.
https://www.researchgate.net/publication/282075352_Decision-based_model_selection
.
den Hertog, Dick, Krzysztof Postek. 2016. Bridging the gap between pre-
dictive and prescriptive analytics-new optimization methodology needed.
http://www.optimization-online.org/DB_HTML/2016/12/5779.html .
Deng, Yunxiao, Junyi Liu, Suvrajeet Sen. 2018. Coalescing data and decision sciences for analytics. Recent
Advances in Optimization and Modeling of Contemporary Problems. INFORMS, 20–49.
Deo,Sarang,KumarRajaram,SandeepRath,UdaySKarmarkar,MatthewBGoetz.2015. Planningforhiv
screening,testing, and care at the veteranshealth administration. Operations research 63(2)287–304.
Donti, Priya, Brandon Amos, J Zico Kolter. 2017. Task-based end-to-end model learning in stochastic
optimization. Advances in Neural Information Processing Systems. 5484–5494.
Drusvyatskiy, Dmitriy, Adrian S Lewis. 2011. Generic nondegeneracy in convex optimization. Proceedings
of the American Mathematical Society 2519–2527.
Dunning,Iain,JoeyHuchette,MilesLubin.2017.Jump:Amodelinglanguageformathematicaloptimization.
SIAM Review 59(2) 295–320.
ElBalghiti,Othman,AdamNElmachtoub,PaulGrigas,AmbujTewari.2019. Generalizationboundsinthe
predict-then-optimize framework. Advances in Neural Information Processing Systems. 14412–14421.
Elmachtoub, Adam N, Jason Cheuk Nam Liang, Ryan McNellis. 2020. Decision trees for decision-making
under the predict-then-optimize framework. International Conference in Machine Learning .
Esfahani, Peyman Mohajerin, Soroosh Shafieezadeh-Abadeh, Grani A Hanasusanto, Daniel Kuhn. 2018.
Data-driveninverseoptimizationwithimperfectinformation. Mathematical Programming 167(1)191–
234.

| 34  |     |     |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |
| --- | --- | --- | --- | --- | ---------- | ---------- | --------------------------- |
Farias,V.2007. Revenuemanagementbeyondestimate,thenoptimize. Ph.D.thesis,Ph.D.thesis,Stanford
| University, | Stanford, | CA. |     |     |     |     |     |
| ----------- | --------- | --- | --- | --- | --- | --- | --- |
Ferreira,KrisJohnson,BinHongAlexLee,DavidSimchi-Levi.2015.Analyticsforanonlineretailer:Demand
18(1)
forecasting and price optimization. Manufacturing & Service Operations Management 69–88.
Gallien,Jérémie,AdamJMersereau,AndresGarro,AlberteDapenaMora,MartínNóvoaVidal.2015.Initial
| shipment | decisions | for new | products | at zara. |     | 63(2) | 269–286. |
| -------- | --------- | ------- | -------- | -------- | --- | ----- | -------- |
Operations Research
Gupta, Vishal, Paat Rusmevichientong. 2017. Small-data, large-scale linear optimization with uncertain
| objectives. | Available | at  | SSRN 3065655 | .   |     |     |     |
| ----------- | --------- | --- | ------------ | --- | --- | --- | --- |
Hofmann,Thomas,BernhardSchölkopf,AlexanderJSmola.2008. Kernelmethodsinmachinelearning. The
| annals | of statistics | 1171–1220. |     |     |     |     |     |
| ------ | ------------- | ---------- | --- | --- | --- | --- | --- |
Jaggi, Martin. 2011. Convex optimization without projection steps. arXiv preprint arXiv:1108.1170 .
Kao, Yi-hao, Benjamin V Roy, Xiang Yan. 2009. Directed regression. Advances in Neural Information
| Processing | Systems. | 889–897. |     |     |     |     |     |
| ---------- | -------- | -------- | --- | --- | --- | --- | --- |
Keshavarz, Arezou, Yang Wang, Stephen Boyd. 2011. Imputing a convex objective function. Intelligent
| Control | (ISIC), | 2011 IEEE | International | Symposium | on. | IEEE, 613–619. |     |
| ------- | ------- | --------- | ------------- | --------- | --- | -------------- | --- |
Kleywegt, Anton J, Alexander Shapiro, Tito Homem-de Mello. 2002. The sample average approximation
method for stochastic discrete optimization. SIAM Journal on Optimization 12(2) 479–502.
Lacoste-Julien, Simon, Mark Schmidt, Francis Bach. 2012. A simpler approach to obtaining an o (1/t)
convergence rate for the projected stochastic subgradient method. arXiv preprint arXiv:1212.2002 .
Levi, Retsef, Robin O Roundy, David B Shmoys. 2006. Primal-dual algorithms for deterministic inventory
31(2)
| problems. | Mathematics |     | of Operations | Research | 267–284. |     |     |
| --------- | ----------- | --- | ------------- | -------- | -------- | --- | --- |
Lim,Andrew EB,J GeorgeShanthikumar,Gah-YiVahn. 2012. Robustportfoliochoice withlearningin the
| framework | of regret: | Single-period |     | case.      |         | 58(9) 1732–1746. |     |
| --------- | ---------- | ------------- | --- | ---------- | ------- | ---------------- | --- |
|           |            |               |     | Management | Science |                  |     |
Lin, Yi. 2004. A note on margin-based loss functions in classification. Statistics & probability letters 68(1)
73–82.
Liyanage, Liwan H, J George Shanthikumar. 2005. A practical inventory control policy using operational
| statistics. | Operations | Research |     | Letters 33(4) 341–348. |     |     |     |
| ----------- | ---------- | -------- | --- | ---------------------- | --- | --- | --- |
Markowitz, Harry. 1952. Portfolio selection. The journal of finance 7(1) 77–91.
Mehrotra, Mili, Milind Dawande, Srinagesh Gavirneni, Mehmet Demirci, Sridhar Tayur. 2011. Or prac-
tice—production planning with patterns: A problem from processed food manufacturing. Operations
| Research | 59(2) | 267–282. |     |     |     |     |     |
| -------- | ----- | -------- | --- | --- | --- | --- | --- |
Mišić,VeliborV,GeorgiaPerakis.2020. Dataanalyticsinoperationsmanagement:Areview. Manufacturing
| & Service | Operations | Management |     | 22(1) 158–169. |     |     |     |
| --------- | ---------- | ---------- | --- | -------------- | --- | --- | --- |

| Elmachtoub | andGrigas: |       | Smart“Predict,thenOptimize” |     |              |                    | 35  |
| ---------- | ---------- | ----- | --------------------------- | --- | ------------ | ------------------ | --- |
| Molchanov, | Ilya.      | 2005. | Theory                      | of  | random sets, | vol. 19. Springer. |     |
Nemirovski, Arkadi, Anatoli Juditsky, Guanghui Lan, Alexander Shapiro. 2009. Robust stochastic approxi-
mation approachto stochastic programming. SIAM Journal on Optimization 19(4) 1574–1609.
Nowozin, Sebastian, Christoph H Lampert, et al. 2011. Structured learning and prediction in computer
vision. Foundations and Trends® in Computer Graphics and Vision 6(3–4) 185–365.
Osokin, Anton, Francis Bach, Simon Lacoste-Julien. 2017. On structured prediction theory with calibrated
convex surrogate losses. Advances in Neural Information Processing Systems. 302–313.
Parikh, Neal, Stephen Boyd, et al. 2014. Proximal algorithms. Foundations and Trends® in Optimization
| 1(3) | 127–239. |     |     |     |     |     |     |
| ---- | -------- | --- | --- | --- | --- | --- | --- |
Robbins, H., S. Munro. 1951. A stochastic approximation method. Annals of Mathematical Statistics 22
400–407.
Schütz,Peter,AsgeirTomasgard,ShabbirAhmed.2009.Supplychaindesignunderuncertaintyusingsample
average approximation and dual decomposition. European Journal of Operational Research 199(2)
409–419.
Sen, Suvrajeet, Yunxiao Deng. 2017. Learning enabled optimization:
Towards a fusion of statistical learning and stochastic optimization.
http://www.optimization-online.org/DB_HTML/2017/03/5904.html .
Simchi-Levi, David. 2013. Om forum—om research: From problem-driven to data-driven research. Manu-
| facturing |     | & Service | Operations |     | Management | 16(1) 2–10. |     |
| --------- | --- | --------- | ---------- | --- | ---------- | ----------- | --- |
Steinwart, Ingo. 2002. Support vector machines are universally consistent. Journal of Complexity 18(3)
768–791.
Strassen, Volker. 1965. The existence of probability measures with given marginals. The Annals of Mathe-
| matical |     | Statistics | 423–439. |     |     |     |     |
| ------- | --- | ---------- | -------- | --- | --- | --- | --- |
Taskar, Ben, Vassil Chatalbashev, Daphne Koller, Carlos Guestrin. 2005. Learning structured prediction
models: A large margin approach. Proceedings of the 22nd international conference on Machine learn-
| ing. | ACM, | 896–903. |     |     |     |     |     |
| ---- | ---- | -------- | --- | --- | --- | --- | --- |
Taskar, Ben, Carlos Guestrin, Daphne Koller. 2004. Max-margin markov networks. Advances in neural
| information |     | processing |     | systems. | 25–32. |     |     |
| ----------- | --- | ---------- | --- | -------- | ------ | --- | --- |
Tewari, Ambuj, Peter L Bartlett. 2007. On the consistency of multiclass classification methods. Journal of
| Machine |     | Learning | Research |     | 8(May) 1007–1025. |     |     |
| ------- | --- | -------- | -------- | --- | ----------------- | --- | --- |
Tsochantaridis,Ioannis,ThorstenJoachims,ThomasHofmann,YaseminAltun.2005.Largemarginmethods
forstructuredandinterdependentoutputvariables. Journalof machine learning research 6(Sep)1453–
1484.
Tulabandhula, Theja, Cynthia Rudin. 2013. Machine learning with operational costs. Journal of Machine
| Learning |     | Research | 14(1) | 1989–2028. |     |     |     |
| -------- | --- | -------- | ----- | ---------- | --- | --- | --- |

| 36  |     |     | Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |
| --- | --- | --- | ---------- | ---------- | --------------------------- |
Wagner,HarveyM,ThomsonMWhitin.1958. Dynamicversionoftheeconomiclotsizemodel. Management
5(1)
| science | 89–96. |     |     |     |     |
| ------- | ------ | --- | --- | --- | --- |
Wang, Zizhuo, Peter W Glynn, Yinyu Ye. 2016. Likelihood robust optimization for data-driven problems.
| Computational | Management | Science 13(2) | 241–261. |     |     |
| ------------- | ---------- | ------------- | -------- | --- | --- |
Zhang, Tong. 2004. Statistical analysis of some multi-categorylarge margin classificationmethods. Journal
| of Machine | Learning Research | 5(Oct) 1225–1251. |     |     |     |
| ---------- | ----------------- | ----------------- | --- | --- | --- |
Zou, Hui, Ji Zhu, Trevor Hastie. 2008. New multicategory boosting algorithms based on multicategory
| fisher-consistent | losses. The | Annals of Applied | Statistics 2(4) | 1290. |     |
| ----------------- | ----------- | ----------------- | --------------- | ----- | --- |

| Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |     |     |     |     | 37  |
| ---------- | ---------- | --- | --------------------------- | --- | --- | --- | --- | --- | --- | --- |
Appendix
A. Examples
Example 1 (Network Flow). An example of the nominal optimization problem is a
minimum cost network flow problem, where the decisions are how much flow to send on
each edge of the network. We assume that the underlying graph is provided to us, e.g., the
road network of a city. The feasible region S represents flow conservation, capacity, and
required flow constraints on the underlying network. The cost vector c is not known with
certainty, but can be estimated from data x which can include features of time, day, edge
lengths, most recent observed cost, and so on. An example of the hypothesis class is the
B∈Rd
set of linear prediction models given by H={f :f(x)=Bx for some p}. The linear
×
model can be trained, for example, according to the mean squared error loss function, i.e.,
ℓ(cˆ,c)= 1kcˆ−ck2. The corresponding empirical risk minimization problem to find the best
2
2
linear model B then becomes min 1 n 1kBx − c k2. The decision rule to find the
|     |     | ∗   |     |     | B   |       | i   | i   |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- |
|     |     |     |     |     | n   | i=1 2 |     | 2   |     |     |
(cid:3)
| optimal | network | flow | given | a feature | vectPor | x is | w (B | x). |     |     |
| ------- | ------- | ---- | ----- | --------- | ------- | ---- | ---- | --- | --- | --- |
|         |         |      |       |           |         |      | ∗    | ∗   |     |     |
Example 2 (Necessity of Assumption 1.1). Suppose that d=1, S =[−1/2,+1/2],
and c is normally distributed with mean c¯ = 0 and variance 1. Then W (c¯) = S and
∗
ℓ (c¯,c)=ξ (c)−z (c)=|c| for all c. Clearly though, ℓ (1,c)=−c/2+|c|/2. Moreover,
| SPO | S   |     | ∗   |     |     |     |     | SPO |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ℓ (1,c) strictly dominates ℓ (c¯,c) in the sense that ℓ (1,c)≤ℓ (c¯,c) for all c and
| SPO |     |     |     | SPO |     |     |     | SPO | SPO |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ℓ (1,c)<ℓ (c¯,c)for c>0.Therefore, R (1)<R (c¯) andhence c¯is not a minimizer
| SPO | SPO |     |     |     |     | SPO |     | SPO |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
of R (·).
SPO
Example 3 (Necessity of Assumption 1.2). Define S as the two-dimensional unit
square with extreme points at (0,0),(1,0),(1,1) and (0,1). Let c have a continuous distribu-
tion on R2 defined in the following manner. The probability that c occurs in each quadrant
is exactly 0.25. The distribution over each quadrant is a folded normal. The mean of the
folded normals is (9,9) in quadrant 1, (−1,1) in quadrant 2, (−1,−1) in quadrant 3, and
(1,−1) in quadrant 4. Thus, c¯=(2,2) and W (c¯)={(0,0)}. Note that all cost vectors in
∗
quadrant 1 are minimized by (0,0), quadrant 2 by (1,0), quadrant 3 by (1,1), and quadrant
| 4 by (0,1). | Therefore, |     | E   | [w (c)]=(0.5,0.5). |     |     |     |     |     |     |
| ----------- | ---------- | --- | --- | ------------------ | --- | --- | --- | --- | --- | --- |
|             |            |     |     | c ∗                |     |     |     |     |     |     |
Now we claim c ∗ =(0,0) is the unique minimizer of SPO+ risk. Since w ∗ (c) only depends
on which quadrant c lies in and both c and −c lie in each of the four quadrants with equal
|     |     |     |     | E   | −c)]=E |     | (−c)]=E |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | ------- | --- | --- | --- |
probability, it holds that [w (2c [w [w (c)]=(0.5,0.5) which implies
|     |     |     |     | c ∗ | ∗   | c ∗ |     | c ∗ |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

| 38  |     |     |     |     |     |     |     | Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | --------------------------- | --- |
that c is optimal. Finally, observe that W (c )=S 6⊆{(0,0)}=W (c¯), which means that
|     | ∗   |     |     |     |     |     | ∗ ∗ |     |     |     | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
| by  | Proposition | 5,  | c is not | a   | minimizer | of  | the SPO | risk. |     |     |     |     |
| --- | ----------- | --- | -------- | --- | --------- | --- | ------- | ----- | --- | --- | --- | --- |
∗
Example 4 (Necessity of Assumption 1.3). Define S as the two-dimensional sim-
plex with extreme points at (0,0),(1,0), and (0,1). Let c have a two point distribution on
the points (−2,1)and(0,−1),each with probability of 0.5.One canconfirm that c¯=(−1,0),
E
W (c¯)={(1,0)}, [w (c)]=(0.5,0.5), and that c is symmetric around its mean (c is equal
|     | ∗            |     | c ∗     |     |     |     |     |     |     |     |     |     |
| --- | ------------ | --- | ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| in  | distribution | to  | 2c¯−c). |     |     |     |     |     |     |     |     |     |
Nowweclaimc =(−0.25,−0.5)isaminimizerofSPO+risk.Thisisconfirmedbychecking
∗
|     | E   | −c)]=E |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
that [w (2c [w (c)]=(0.5,0.5). However, W (c )={(0,1)}6⊆{(1,0)}=W (c¯).
|     | c   | ∗ ∗ |     | c ∗ |     |     |     |     | ∗ ∗ |     |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
| Thus | by  | Proposition | 5,  | c is not | a minimizer |     | of  | the SPO | risk. |     |     |     |
| ---- | --- | ----------- | --- | -------- | ----------- | --- | --- | ------- | ----- | --- | --- | --- |
∗
R2
Example 5 (Necessity of Assumption 1.4). Let S ⊆ be the interval S :=
{(w ,w )T : −1 ≤ w ≤ 1,w = 0} and let c be distributed according to a standard 2-
|     | 1 2 |     | 1   | 2   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
dimensional Gaussian random vector with mean (0,0)T (and covariance matrix equal to the
identity). Then, one can easily show that R (cˆ)=E [|c −2cˆ |]+ 2. Thus, it is appar-
|     |     |     |     |     |     |     | SPO+ |     | c 1 | 1   |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
π
ent that (0,β)T is a minimizer for SPO+ risk for any β ∈R. Intuitiqvely, this follows from
the fact that the second dimension is irrelevant for the optimization problem. (cid:3)
| B.   | Omitted | Proofs         |     |     |     |     |     |     |     |     |     |     |
| ---- | ------- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B.1. | Proof   | of Proposition |     | 1   |     |     |     |     |     |     |     |     |
Proof. Let d=1 and the feasible region be the interval S=[−1/2,+1/2]. Here the “cost
vector” c corresponds to a binary class label, i.e., c can take one of two possible values, −1 or
+1. (However, the predicted cost vector is allowed to be any real number.) Notice that, for
both possible values of c, it holds that z (c)=−1/2. There are three cases to consider for the
∗
prediction cˆ: (i) if cˆ>0 then W (cˆ)={−1/2} and ℓ (cˆ,c)=(1−c)/2, (ii) if cˆ<0 then
|     |     |     |     |     | ∗   |     |     |     | SPO |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
W (c)={+1/2} and ℓ (cˆ,c)=(1+c)/2, and (iii) if cˆ=0 then W (cˆ)=S=[−1/2,+1/2]
|     | ∗   |     | SPO |     |     |     |     |     |     |     | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and ℓ (cˆ,c)=(1+|c|)/2=1. Thus, we have ℓ (cˆ,c)=0 when cˆ and c share the same
|     | SPO |     |     |     |     |     |     | SPO |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
sign, and ℓ SPO (cˆ,c)=1 otherwise. Therefore, ℓ SPO is exactly the 0-1 loss function.
| B.2. | Proof | of Proposition |     | 2.  |     |     |     |     |     |     |     |     |
| ---- | ----- | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proof. Let us first prove that the function q(α) := ξ (c − αcˆ) + αz (cˆ) is monotone
|     |     |     |     |     |     |     |     |     | S   |     | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
R.
decreasing on Clearly q(·) is a convex function and moreover a subgradient g of q(·) for
any α is given by g :=z (cˆ)−cˆTw (αcˆ−c). Since z (cˆ)=mincˆTw, we have that g≤0 for
|     |     |     |     | ∗   | ∗   |     |     | ∗   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     |     |     | w   | S   |     |     |
∈
any α. Now, for any α ≤α, the subgradient inequality implies that:
′
|     |     |     |     | q(α) | ≥   | q(α)+g·(α |     | −α) | ≥ q(α) | ,   |     |     |
| --- | --- | --- | --- | ---- | --- | --------- | --- | --- | ------ | --- | --- | --- |
|     |     |     |     |      | ′   |           |     | ′   |        |     |     |     |

Elmachtoub andGrigas: Smart“Predict,thenOptimize” 39
since g and α −α are both nonpositive. Thus, q(·) is monotone decreasing.
′
Let us now prove that
ℓ (cˆ,c) = inf {ξ (c−αcˆ)+αz (cˆ)}−z (c) . (15)
SPO S ∗ ∗
α 0
≥
The proof of (15) employs Lagrangian duality (see, e.g., Bertsekas (1999) and the refer-
ences therein). First, note that the set of optimal solutions with respect to cˆ, W (cˆ) :=
∗
argmin cˆTw may be expressed as W (cˆ)=S ∩{w ∈Rd :cˆTw ≤z (cˆ)}. Therefore, it
w S ∗ ∗
∈
holds that:(cid:8) (cid:9)
max cTw = max cTw
w w
s.t. w∈W (cˆ) s.t. w∈S (16)
∗
cˆTw≤z (cˆ) .
∗
LetusintroduceascalarLagrangemultiplierα∈R associatedwiththeinequalityconstraint
+
“cˆTw≤z (cˆ)” on the right side of (16) and then form the Lagrangian:
∗
L(w,α):=cTw+α(z (cˆ)−cˆTw) .
∗
Thus q(·) is exactly the dual function, i.e., it satisfies:
max L(w,α) = max cTw+α(z (cˆ)−cˆTw)
∗
w S w S
∈ ∈
= max (cid:8) (c−αcˆ)Tw +αz (cˆ) (cid:9)
∗
w S
∈
(cid:8) (cid:9)
= ξ (c−αcˆ)+αz (cˆ)=q(α) .
S ∗
Weak duality then implies that max cTw ≤ inf q(α) and hence:
w W∗(cˆ) α 0
∈ ≥
(cid:8) (cid:9)
ℓ (cˆ,c) = max cTw −z (c) ≤ inf {ξ (c−αcˆ)+αz (cˆ)}−z (c) .
SPO ∗ S ∗ ∗
w W∗(cˆ) α 0
∈ ≥
(cid:8) (cid:9)
To prove (15), we demonstrate that strong duality holds by applying Theorem 4.3.8 of
Borwein and Lewis (2010). In our setting, the primal problem is the problem on the
right-hand side of (16). This problem corresponds to the primal minimization problem in
Borwein and Lewis (2010) by considering the objective function given by −cTw+I (w) and
S
the constraint function cˆTw−z (cˆ). (Note that I (w) is the convex indicator function equal
∗ S
to 0 when w ∈S and +∞ otherwise.) Since S is a compact and convex set, we satisfy all
of the assumptions of Theorem 4.3.8 of Borwein and Lewis (2010) and hence strong duality
holds. Finally, since q(·) is a monotone decreasing function, we can apply the monotone
convergence theorem to replace inf in (15) by lim . (cid:3)
α 0 α
≥ →∞

| 40   |       |     |             |     |     |     |     |     | Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |
| ---- | ----- | --- | ----------- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | --------------------------- | --- |
| B.3. | Proof | of  | Proposition |     | 3.  |     |     |     |            |            |     |                             |     |
Proof. Part (1.) is exactly the chain of inequalities (5)-(9). Since the support function
ξ (·) is a maximum of linear functions, it is convex and therefore part (2.) follows. To see
S
| that | part | (3.)     | holds, | for any         | c˜, we | have | that: |     |     |     |     |     |     |
| ---- | ---- | -------- | ------ | --------------- | ------ | ---- | ----- | --- | --- | --- | --- | --- | --- |
|      |      | ℓ (c˜,c) | =      | ξ (c−2c˜)+2c˜Tw |        |      | (c)−z | (c) |     |     |     |     |     |
|      |      | SPO+     |        | S               |        |      | ∗     | ∗   |     |     |     |     |     |
(2cˆ−c)T((c−2c˜)−(c−2cˆ))+2c˜Tw
|     |     |     | ≥   | ξ (c−2cˆ)+w     |     |     |                       |         |     |       |                  | (c)−z | (c) |
| --- | --- | --- | --- | --------------- | --- | --- | --------------------- | ------- | --- | ----- | ---------------- | ----- | --- |
|     |     |     |     | S               |     | ∗   |                       |         |     |       |                  | ∗     | ∗   |
|     |     |     | =   | ξ (c−2cˆ)+2w    |     |     | (2cˆ−c)T(cˆ−c˜)+2c˜Tw |         |     |       | (c)−z            | (c)   |     |
|     |     |     |     | S               |     | ∗   |                       |         |     | ∗     | ∗                |       |     |
|     |     |     | =   | ξ (c−2cˆ)+2cˆTw |     |     | (c)−z                 | (c)+2(w |     | (c)−w | (2cˆ−c))T(c˜−cˆ) |       | ,   |
|     |     |     |     | S               |     |     | ∗                     | ∗       |     | ∗     | ∗                |       |     |
where the inequality follows since w (2cˆ−c)∈argmax {(c−2cˆ)Tw}=∂ξ (c−2cˆ) (this
|     |     |     |     |     |     | ∗   |     |     |     | w S |     | S   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∈
is a standard result in convex optimization, see, e.g., Boyd et al. (2004)). Thus, we conclude
| that | 2(w   | (c)−w | (2cˆ−c))∈∂ℓ |     |      | (cˆ,c). |     | (cid:3) |     |     |     |     |     |
| ---- | ----- | ----- | ----------- | --- | ---- | ------- | --- | ------- | --- | --- | --- | --- | --- |
|      |       | ∗     | ∗           |     | SPO+ |         |     |         |     |     |     |     |     |
| B.4. | Proof | of    | Proposition |     | 4.   |         |     |         |     |     |     |     |     |
Proof. In the same setup as Proposition 1, we have that S = [−1/2,+1/2] and c ∈
{−1,+1} corresponds to the truelabel. Note thatξ (c−2cˆ)= 1|c−2cˆ|, andfor c∈{−1,+1}
S
2
| we  | have | w (c)=−c/2 |                         | and | z (c)=−1/2. |     | Therefore, |                                 |     |     |     |     |     |
| --- | ---- | ---------- | ----------------------- | --- | ----------- | --- | ---------- | ------------------------------- | --- | --- | --- | --- | --- |
|     |      | ∗          |                         |     | ∗           |     |            |                                 |     |     |     |     |     |
|     |      |            | 1|c−2cˆ|+2cˆ(−c/2)+1/2= |     |             |     |            | 1|1−2cˆc|−cˆc+1/2=max{0,1−2cˆc} |     |     |     |     |     |
|     | ℓ    | (cˆ,c)=    |                         |     |             |     |            |                                 |     |     |     |     | ,   |
|     | SPO+ |            | 2                       |     |             |     |            | 2                               |     |     |     |     |     |
(cid:3)
| where | the   | second | equality |     | follows | since | c∈{−1,+1}. |     |     |     |     |     |     |
| ----- | ----- | ------ | -------- | --- | ------- | ----- | ---------- | --- | --- | --- | --- | --- | --- |
| B.5.  | Proof | of     | Theorem  | 1.  |         |       |            |     |     |     |     |     |     |
Proof. Let x ∈ X be fixed. Applying Assumptions 1.2, 1.3, and 1.4 with Propo-
|     |     |     |     |     |     | E[c|x] |     |     |     | E   |     |     | E[c|x] |
| --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | ------ |
sition 6 implies that the vector = arg min [ℓ (f(x),c) | x], i.e.,
|     |     |     |     |     |     |     |     |     |     | c SPO+ |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
f(x) Rd
|     |     |     |     |     | E   |     |     |     | T∈hus, |     | E   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- |
is the unique minimizer of [ℓ (f(x),c) | x]. since [ℓ (f(x),c)] =
|     |     |     |     |     | c   | SPO+ |     |     |     |     | (x,c) | SPO+ |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | ----- | ---- | --- |
∼D
E [E
[ℓ (f(x),c) | x]], any minimizer of the SPO+ risk (12) must be almost surely equal
| x   | c   | SPO+ |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
x7→E[c|x].
to the function
(E[c|x])
Again, let x ∈X be fixed. If W is a singleton, then Proposition 5 implies that
∗
| E[c|x] |     |     | E   |     |     |     |     | E[c|x] |     |     |     | E   |     |
| ------ | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
∈ arg min [ℓ (f(x),c) | x], i.e., is a minimizer of [ℓ (f(x),c) | x].
|     |     |      |     | c SPO |     |     |     |     |     |     |     | c SPO |     |
| --- | --- | ---- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
|     |     | f(x) | Rd  |       |     |     |     |     |     |     |     |       |     |
|     | E   |      | [ℓ∈ |       | E   | [E  |     |     |     |     |     |       |     |
Since (f(x),c)] = [ℓ (f(x),c) | x]] and Assumption 1.1 states that
|     |     | (x,c) | SPO |     |     | x c | SPO |     |     |     |     |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∼D
(E[c|x])
W is a singleton with probability 1 over x, we have that any function that almost
∗
x7→E[c|x]
surely equals the function is a minimizer of the SPO risk (11). In particular, as
argued in the preceding paragraph, any minimizer of the SPO+ risk (12) must be almost
x7→E[c|x]
surely equal to the function and therefore minimizes the SPO risk. Thus, we have
shown that the SPO+ loss function is Fisher consistent with respect to the SPO loss. (cid:3)

| Elmachtoub |       | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     |     |     |     |     |     |     | 41  |
| ---------- | ----- | ---------- | --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B.6.       | Proof | of         | Proposition                 |     | 5.  |     |     |     |     |     |     |     |     |     |
Proof. Consider a cost vector c that is a minimizer of R (·). Let w¯ be an optimal
|     |     |     |     |     |     | ∗   |     |     |     | SPO |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
solution of P(c¯), i.e., w¯ ∈ W (c¯), and let c˜ be chosen such that w¯ is the unique optimal
∗
solution of P(c˜), i.e., W ∗ (c˜)={w¯}. (Note that if w¯ is the unique optimal solution of P(c¯)
then it suffices to select c˜←c¯, otherwise we may take c˜as a slight perturbation of c¯). Then
| it  | holds       | that:  |            |         |          |          |         |            |            |                 |          |          |         |         |
| --- | ----------- | ------ | ---------- | ------- | -------- | -------- | ------- | ---------- | ---------- | --------------- | -------- | -------- | ------- | ------- |
|     |             |        |            |         | E        |          | cTw     | −E         |            | cTw             |          |          |         |         |
| 0≤R |             | (c˜)−R | (c         | ∗ ) =   |          | max      |         |            | max        |                 |          |          |         |         |
|     | SPO         |        | SPO        |         | c        | W∗(c˜)   |         |            | c W∗(c∗)   |                 |          |          |         |         |
|     |             |        |            |         | w        |          |         |            | w          |                 |          |          |         |         |
|     |             |        |            |         | (cid:20) | ∈        |         | (cid:21)   | (cid:20) ∈ |                 | (cid:21) |          |         |         |
|     |             |        |            |         |          |          | (cid:8) | (cid:9)    |            | (cid:8)         | (cid:9)  |          |         |         |
|     | =E [cTw¯]−E |        |            |         |          |          | c¯Tw¯−E |            |            |                 |          |          |         |         |
|     |             |        | max        |         | cTw      | =        |         |            | max        | cTw             | ≤ c¯Tw¯− | max      | c¯Tw    | ,       |
|     | c           |        | c          |         |          |          |         | c          |            |                 |          |          |         |         |
|     |             |        | w W∗(c∗)   |         |          |          |         | w          | W∗(c∗)     |                 |          | w W∗(c∗) |         |         |
|     |             |        | (cid:20) ∈ |         |          | (cid:21) |         | (cid:20) ∈ |            |                 | (cid:21) | ∈        |         |         |
|     |             |        |            | (cid:8) | (cid:9)  |          |         |            |            | (cid:8) (cid:9) |          |          | (cid:8) | (cid:9) |
wherethefirstinequalityandfirstequalityarebydefinition,thesecondequalityusesW ∗ (c˜)=
{w¯}, the third equality uses linearity of expectation, and the final inequality is Jensen’s
inequality. Finally, we conclude that, for any w∈W (c ), it holds that c¯Tw≤c¯Tw¯ =z (c¯).
|            |     |     |        |       |     |     |     |     | ∗ ∗ |     |     |     | ∗   |     |
| ---------- | --- | --- | ------ | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Therefore, |     | W   | (c )⊆W | (c¯). |     |     |     |     |     |     |     |     |     |     |
|            |     |     | ∗ ∗    | ∗     |     |     |     |     |     |     |     |     |     |     |
To prove the other direction, consider a cost vector c such that W (c )={w (c )} is a
|     |     |     |     |     |     |     |     |     | ∗   |     | ∗   | ∗   | ∗ ∗ |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
singleton and W (c ) ⊆ W (c¯), i.e., w (c ) ∈W (c¯). Let c be an arbitrary minimizer of
|     |      |       | ∗ ∗ |     | ∗   |     | ∗ ∗ | ∗   |     | ∗∗  |     |     |     |     |
| --- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R   | (·). | Then, |     |     |     |     |     |     |     |     |     |     |     |     |
SPO
|     |     |     |        |     |     | )=E   |            |         |          | −E       |         |          |     |     |
| --- | --- | --- | ------ | --- | --- | ----- | ---------- | ------- | -------- | -------- | ------- | -------- | --- | --- |
|     |     | R   | (c )−R |     | (c  |       | max        | cTw     |          |          | max     | cTw      |     |     |
|     |     |     | SPO ∗  | SPO | ∗∗  | c     |            |         |          | c        |         |          |     |     |
|     |     |     |        |     |     |       | w W∗(c∗)   |         |          | w        | W∗(c∗∗) |          |     |     |
|     |     |     |        |     |     |       | (cid:20) ∈ |         | (cid:21) | (cid:20) | ∈       | (cid:21) |     |     |
|     |     |     |        |     |     |       |            | (cid:8) | (cid:9)  |          | (cid:8) | (cid:9)  |     |     |
|     |     |     |        |     |     | =c¯Tw | (c         | )−E     | max      | cTw      |         |          |     |     |
|     |     |     |        |     |     |       | ∗ ∗        | c       |          |          |         |          |     |     |
W∗(c∗∗)
w
|     |     |     |     |     |     |     |        | (cid:20)   | ∈   |          | (cid:21) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | ---------- | --- | -------- | -------- | --- | --- | --- |
|     |     |     |     |     |     |     |        |            |     | (cid:8)  | (cid:9)  |     |     |     |
|     |     |     |     |     |     |     | (c¯)−E |            |     | cTw      |          |     |     |     |
|     |     |     |     |     |     | =z  |        | max        |     |          |          |     |     |     |
|     |     |     |     |     |     | ∗   |        | c          |     |          |          |     |     |     |
|     |     |     |     |     |     |     |        | w W∗(c∗∗)  |     |          |          |     |     |     |
|     |     |     |     |     |     |     |        | (cid:20) ∈ |     | (cid:21) |          |     |     |     |
(cid:8) (cid:9)
c¯Tw
|     |     |     |     |     |     | ≤z ∗ | (c¯)− | max |     | ≤   | 0 , |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | ----- | --- | --- | --- | --- | --- | --- | --- |
W∗(c∗∗)
w
∈
|     |     |     |     |     |     |     |     |     | (cid:8) | (cid:9) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------- | --- | --- | --- | --- |
where the second equality uses W (c )={w (c )}, the third equality uses w (c )∈W (c¯),
|     |     |     |     |     |     | ∗ ∗ |     | ∗ ∗ |     |     |     | ∗ ∗ | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
andthefirstinequalityisJensen’sinequality.Finally,weconcludethatsincec isaminimizer
∗∗
(cid:3)
of R (·) and c ∗ has at most the same risk, then c ∗ is also a minimizer of R (·).
|      | SPO   |     |             |     |     |     |     |     |     |     |     | SPO |     |     |
| ---- | ----- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B.7. | Proof | of  | Proposition |     | 6.  |     |     |     |     |     |     |     |     |     |
Proof. (a) First, note that it is straightforward to show that R (cˆ) is finite valued
SPO+
c¯:=E[c]
for all cˆ, which follows since S is compact and is finite. Moreover, by Proposition
Rd.
3, it is clear that R (·) is convex on In particular, for any point cˆ the subdiffer-
SPO+
ential ∂R (cˆ) is nonempty and, since R (cˆ) is finite, we have that ∂R (cˆ) =
|     |     | SPO+ |     |     |     |     |     | SPO+ |     |     |     |     | SPO+ |     |
| --- | --- | ---- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | ---- | --- |

| 42  |     |     |     |     |     | Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |
| --- | --- | --- | --- | --- | --- | ---------- | ---------- | --- | --------------------------- | --- | --- |
E
[∂ℓ (cˆ,c)] (see Strassen (1965), Bertsekas (1973)), where the latter refers to the
c SPO+
selection expectation over the random set ∂ℓ (cˆ,c) (see Section 2.1.2 in Molchanov
SPO+
(cˆ)=−2E
(2005)).Bythelinearityofselectionexpectation,notethat∂R [W (2cˆ−c)]+
|             |     |             |     |     |     |     | SPO+ |     |     | c   | ∗   |
| ----------- | --- | ----------- | --- | --- | --- | --- | ---- | --- | --- | --- | --- |
| 2E (c)]=−2E |     | (2cˆ−c)]+2E |     |     |     |     |      |     |     |     |     |
[w [w [w (c)], where the second equality follows since the dis-
| c ∗ |     | c ∗ |     | c ∗ |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Rd
tribution of c is continuous on all of which implies that W (2cˆ−c) is a singleton with
∗
probability 1 (see, e.g., the introductory discussion in Drusvyatskiy and Lewis (2011)).
Now, the optimality conditions for the convex problem minR (cˆ) state that c is a
|     |     |     |     |     |     |     |     | SPO+ |     |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- |
cˆ Rd
∈
global minimizer if and only if 0∈∂R (c ). By the discussion in the previous paragraph,
|     |     |     |     | SPO+ | ∗   |     |          |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | -------- | --- | --- | --- | --- |
|     |     |     |     |      |     |     | E (c)]=E |     |     |     |     |
the optimality conditions may be equivalently written as [w [w (2c −c)]. Finally,
|     |     |     |     |     |     |     | c ∗ |     | c ∗ | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
since c is centrally symmetric around its mean, we have that c is equal in distribution to
E (c)]=E
2c¯−c; hence [w [w (2c¯−c)].Thereforec¯satisfies 0∈∂R (c¯)andisanoptimal
|          |         | c ∗   | c   | ∗   |     |     |     | SPO+ |     |     |     |
| -------- | ------- | ----- | --- | --- | --- | --- | --- | ---- | --- | --- | --- |
| solution | of minR | (cˆ). |     |     |     |     |     |      |     |     |     |
SPO+
cˆ Rd
∈
(b) Consider any vector ∆6=0, and let us rewrite the difference R (c¯+∆)−R (c¯)
|     |     |     |     |     |     |     |     | SPO+ |     |     | SPO+ |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | ---- |
as follows:
R (c¯+∆)− R (c¯) = E [ξ (c−2(c¯+∆)) + 2(c¯+∆)Tw (c) − z (c)] −
| SPO+ |     | SPO+ |     | c S               |     |         |             | ∗         |      | ∗    |        |
| ---- | --- | ---- | --- | ----------------- | --- | ------- | ----------- | --------- | ---- | ---- | ------ |
|      |     |      |     | E [ξ (c−2c¯)      |     | + 2c¯Tw | (c) −       | z (c)]    |      |      |        |
|      |     |      |     | c S               |     |         | ∗           | ∗         |      |      |        |
|      |     |      |     | = E [ξ (c−2c¯−2∆) |     |         | − ξ (c−2c¯) | +         | 2∆Tw | (c)] |        |
|      |     |      |     | c S               |     |         | S           |           |      | ∗    |        |
|      |     |      |     | E                 |     |         | (c−2c¯)Tw   |           |      | 2∆Tw |        |
|      |     |      |     | = [ξ (c−2c¯−2∆)   |     |         | −           | ∗ (2c¯−c) |      | +    | ∗ (c)] |
c S
|     |     |     |     | E               |     |     | (c−2c¯−2∆)Tw |     |          |     |     |
| --- | --- | --- | --- | --------------- | --- | --- | ------------ | --- | -------- | --- | --- |
|     |     |     |     | = [ξ (c−2c¯−2∆) |     |     | −            |     | (2c¯−c)] |     |     |
|     |     |     |     | c S             |     |     |              |     | ∗        |     |     |
E
|     |     |     |     | = [(c−2c¯−2∆)T(w |     |     | (2c¯+2∆−c) | −   | w (2c¯−c))] |     | .   |
| --- | --- | --- | --- | ---------------- | --- | --- | ---------- | --- | ----------- | --- | --- |
|     |     |     |     | c                |     |     | ∗          |     | ∗           |     |     |
The first equality follows from the definitions of R (·) and ℓ (·,·), the second follows
|     |     |     |     |     |     | SPO+ |     | SPO+ |     |     |     |
| --- | --- | --- | --- | --- | --- | ---- | --- | ---- | --- | --- | --- |
from linearity of expectation, and the third follows from the definition of ξ (·). The fourth
S
equalityfollowsfromthefactthatcissymmetric aboutitsmeansoE [w (c)]=E [w (2c¯−c)]
|     |     |     |     |     |     |     |     | c   | ∗   | c   | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and again uses linearity of expectation. The fifth equality follows from the definition of ξ (·).
S
Sincew (2c¯+2∆−c) isthemaximizer forc−2c¯−2∆,wehavethat(c−2c¯−2∆)T(w (2c¯+
|     | ∗   |     |     |     |     |     |     |     |     |     | ∗   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
2∆−c)−w (2c¯−c)) is a nonnegative random variable. Moreover, since the distribution of c
∗
is continuous on all of Rd and the interior of S is non-empty, there must be some probability
mass where w (2c¯+2∆−c) disagrees with w (2c¯−c), i.e., it holds that P(w (2c¯+2∆−c)6=
|     |     | ∗   |     |     | ∗   |     |     |     |     | ∗   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
w (2c¯−c))>0. Note also that w (2c¯+2∆−c) is the unique maximizer for c−2c¯−2∆ with
| ∗   |     |     |     | ∗   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
probability one. Thus, we have P((c−2c¯−2∆)T (w (2c¯+2∆−c)−w (2c¯−c))>0)>0 and
|     |     |     |     |     |     | ∗   |     |     | ∗   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
therefore
(c¯)=E
| R    | (c¯+∆) | − R  |     | [(c−2c¯−2∆)T(w |     |     | (2c¯+2∆−c) | −   | w (2c¯−c))] |     | >0 . |
| ---- | ------ | ---- | --- | -------------- | --- | --- | ---------- | --- | ----------- | --- | ---- |
| SPO+ |        | SPO+ |     | c              |     |     | ∗          |     | ∗           |     |      |

| Elmachtoub | andGrigas: |     | Smart“Predict,thenOptimize” |     |     |     |     |     |     |     |     | 43  |
| ---------- | ---------- | --- | --------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
Thus c¯+∆ is not a minimizer of the SPO+ risk, and c¯must be the unique minimizer.
| B.8. Proof | of  | Proposition |     | 7   |     |     |     |     |     |     |     |     |
| ---------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Proof. Recall that ℓ (Bx ,c )=ξ (c −2Bx )+2(Bx )Tw (c )−z (c ). Linear pro-
|          |        |      |         | SPO+    | i i S       | i   | i   | i          | ∗   | i   | ∗ i |     |
| -------- | ------ | ---- | ------- | ------- | ----------- | --- | --- | ---------- | --- | --- | --- | --- |
| gramming | strong |      | duality | implies | that:       |     |     |            |     |     |     |     |
|          |        | ξ (c | −2Bx    | ) =     | max (c −2Bx | )Tw |     | = min −bTp |     |     |     |     |
|          |        | S i  |         | i       | i           | i   |     |            | i   |     |     |     |
|          |        |      |         |         | w           |     |     | p          |     |     |     |     |
−ATp=c
|     |     |     |     |     | s.t. Aw≥b |     |     | s.t. |     | −2Bx |     |     |
| --- | --- | --- | --- | --- | --------- | --- | --- | ---- | --- | ---- | --- | --- |
|     |     |     |     |     |           |     |     |      |     | i    | i   |     |
|     |     |     |     |     |           |     |     | p≥0  | .   |      |     |     |
Note also that 2(w (c )xT) •B is just a rewriting of 2(Bx )Tw (c ) as an explicit linear
|     |     |     | ∗ i | i   |     |     |     | i   | ∗   | i   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
∈Rm
function. Thus, introducing variables p for each i∈{1,...,n}, it is clear that (14) is
i
| equivalent    | to  | (13).    | (cid:3) |          |     |     |     |     |     |     |     |     |
| ------------- | --- | -------- | ------- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
| C. Stochastic |     | Gradient |         | Approach |     |     |     |     |     |     |     |     |
The idea of this approach is to apply a stochastic gradient method (see, for example,
(Robbins and Munro1951),Bottou et al.(2018),andthereferencestherein)directlytoprob-
lem (13) in its original format. For this approach, we assume that the regularizer is convex
and subdifferentiable (i.e., we can efficiently compute subgradients of Ω(·)).For example, the
ridge penalty Ω(B)= 1kBk2 and ℓ penalty Ω(B)=kBk satisfy this assumption. While the
|     |     |     | 2   | F   | 1   |     |     | 1   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
algorithm presented herein is generic and can be applied to any subdifferentiable regularizer,
it is worth mentioning that an alternative approach to differentiating the regularizer Ω(·)
is to apply a proximal gradient type method Parikh et al. (2014), which instead relies on
| utilizing | the | specific | functional |     | form of certain | regularizers. |     |     |     |     |     |     |
| --------- | --- | -------- | ---------- | --- | --------------- | ------------- | --- | --- | --- | --- | --- | --- |
Let us now describe some more details about how to apply this approach. For convenience,
let us write the objective function of (13) as Ln (B) := 1 n φ (B), where φ (B) :=
|     |     |     |     |     |     |     |      |     |     | i   | i   |     |
| --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     |     | SPO+ | n   | i=1 |     |     |     |
ℓ (Bx ,c )+λΩ(B). As mentioned in Proposition 3, ℓ SPO+P(·,c) is convex (but not nec-
| SPO+ | i i |     |     |     |     |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
essarily differentiable) for a fixed c and therefore φ (·) is a convex function. The following
i
proposition describes how to compute subgradients of φ (·) and also builds on Proposition
i
3.
Proposition 8 (Subgradient for SPO+ Linear Regression). Let (x ,c ) for i ∈
|     |     |     |     |     |     |     |     |     |     |     | i i |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     | ∈Rd | p,  |     |     |     |     |     |     |     |     |     |
{1,...,n}, B and Ψ∈ ∂Ω(B) be given. Then, it holds that 2(w (c )−w (2Bx −
|               |     |     | ×    |     |     |     |     |     |     |     | ∗ i ∗ | i   |
| ------------- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
| c ))xT +λΨ∈∂φ |     |     | (B). |     |     |     |     |     |     |     |       |     |
| i i           |     | i   |      |     |     |     |     |     |     |     |       |     |

| 44  |     |     |     |     |     |     | Elmachtoub |     | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | ---------- | --------------------------- | --- | --- | --- |
Proof. Recall from Proposition 3 that 2(w (c )−w (2cˆ−c ))∈∂ℓ (cˆ,c ) for any cˆ.
|       |         |       |        |       |             |       | ∗ i    | ∗    | i   |          | SPO+ | i     |     |
| ----- | ------- | ----- | ------ | ----- | ----------- | ----- | ------ | ---- | --- | -------- | ---- | ----- | --- |
| Thus, | letting | cˆ←Bx | yields | for   | any B that: |       |        |      |     |          |      |       |     |
|       |         |       | i      |       | ′           |       |        |      |     |          |      |       |     |
|       | ℓ       | (B x  | ,c ) ≥ | ℓ (Bx | ,c )        | + 2(w | (c )−w | (2Bx |     | −c ))T(B | x    | −Bx ) |     |
|       | SPO+    | ′     | i i    | SPO+  | i i         |       | ∗ i    | ∗    | i   | i        | ′    | i i   |     |
))xT)•(B
|     |     |     | =   | ℓ (Bx | ,c )+(2(w |     | ∗ (c )−w | ∗ (2Bx | −c  |     |     | ′ −B) , |     |
| --- | --- | --- | --- | ----- | --------- | --- | -------- | ------ | --- | --- | --- | ------- | --- |
|     |     |     |     | SPO+  | i i       |     | i        |        | i   | i   | i   |         |     |
))xT
and hence 2(w (c )−w (2Bx −c ∈∂ℓ (Bx ,c ). Therefore, 2(w (c )−w (2Bx −
|     |     | ∗   | i   | ∗ i | i i | SPO+ |     | i i |     |     | ∗   | i ∗ | i   |
| --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
| c ))xT | +λΨ∈∂ℓ |     | (Bx  | ,c )+∂Ω(B)=∂φ |     | (B). |     |     |     |     |     |     |     |
| ------ | ------ | --- | ---- | ------------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
| i      | i      |     | SPO+ | i i           |     | i    |     |     |     |     |     |     |     |
Algorithm 1 presents the application of stochastic subgradient descent with mini-batching
to problem (13). Algorithm 1 is a standard application of stochastic subgradient descent
in our setting, and closely follows Nemirovski et al. (2009). It is important to emphasize
that the main computational requirement of Algorithm 1 is access to the optimization ora-
cle w (·) for problem (2), which is utilized N times during each iteration of the method.
∗
Therefore, Algorithm 1 may be applied in any case when a practically efficient optimization
oracle is available, including some combinatorial and mixed-integer problems as mentioned
in Remark 2. The main parameters that need to be set are the batch size parameter N
and the step-size sequence {γ } (in addition to the regularization parameter λ). In Section
t
6, we describe precisely how we set these parameters for our experiments. In general, we
recommend setting the batch size parameter to a fixed constant such as 5 or 10. The choice
of the step-size depends on the properties of the regularizer Ω(·). For general convex Ω(·), or
simply when λ=0, we recommend following Nemirovski et al. (2009) where it is suggested
θ
to set the step-size sequence to γ = for a fixed constant θ>0. In the case of the ridge
|     |     |     |     |     | t √t+1 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
1kBk2
penalty Ω(B) = and when λ > 0, since this function is strongly convex one may
|     |     |     | 2 F |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
alternatively set the step-size sequence to γ = 2 . Since the SPO+ loss function is convex
|     |     |     |     |     |     | t   | λ(t+2) |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
but non-smooth (and also Lipschitz continuous), these are essentially the only two options
that will lead to a precise convergence rate guarantee. Indeed, for the sequence γ = θ ,
t √t+1
Nemirovski et al. (2009) derive an O(1/ǫ2) complexity guarantee in terms of the number of
iterations required to ensure that the averaged iterate is ǫ-suboptimal in expectation. It is
also straightforward to see that this guarantee can be extended to cases when the optimiza-
tion oracle w (·) is only computed approximately with an additive approximation error, as
∗
long as we only desire convergence on the order of the accuracy of the oracle. On the other
hand, Lacoste-Julien et al. (2012) derive a similar O(1/(λǫ)) complexity guarantee for the
| γ = | 2   | sequence. |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t
λ(t+2)

| Elmachtoub | andGrigas: | Smart“Predict,thenOptimize” |     |     |     |     | 45  |
| ---------- | ---------- | --------------------------- | --- | --- | --- | --- | --- |
Algorithm 1 Stochastic Subgradient Descent with Mini-Batching for Problem (13)
∈Rd
Initialize B p (typically B ←0), t←0. Set batch size parameter N ≥1.
|              | 0           | ×           | 0         |          |               |     |     |
| ------------ | ----------- | ----------- | --------- | -------- | ------------- | --- | --- |
| At iteration | t≥0:        |             |           |          |               |     |     |
| 1. For       | j =1,...,N: |             |           |          |               |     |     |
|              | Sample      | i uniformly | at random | from the | set {1,...,n} | .   |     |
w˜j
|           | Compute | ←w           | (2B x −c | ) . |     |     |     |
| --------- | ------- | ------------ | -------- | --- | --- | --- | --- |
|           |         | t            | ∗ t i    | i   |     |     |     |
|           | G˜j     | )−w˜j)xT     |          |     |     |     |     |
|           | Set     | ←(w (c       | .        |     |     |     |     |
|           | t       | ∗ i          | t i      |     |     |     |     |
| 2. Select | γ >0    | and compute: |          |     |     |     |     |
t
|     | Ψ ∈∂Ω(B | )     |      |     |     |     |     |
| --- | ------- | ----- | ---- | --- | --- | --- | --- |
|     | t       | t     |      |     |     |     |     |
|     | G ← 1   | N G˜j | + λΨ |     |     |     |     |
|     | t       | j=1 t | t    |     |     |     |     |
N
|     | B ←BPt | −γ G      |       |     |     |     |     |
| --- | ------ | --------- | ----- | --- | --- | --- | --- |
|     | t+1    | t t       |       |     |     |     |     |
|     | B¯ ←   | 1 t       | γ B . |     |     |     |     |
|     | t      |           | s s   |     |     |     |     |
|     | Pt     | s=0γs s=0 |       |     |     |     |     |
P
It is important to note that Algorithm 1 is a standard and basic application of stochastic
subgradient descent, andthatonemayconsider makingseveral adjustments tothemethodin
order to improve its practical and possibly theoretical performance (see, e.g., Bottou (2012),
and Bottou et al. (2018) and the references therein). We also mention that one may employ
early stopping with this method, whereby we maintain a validation set to monitor (estimates
of) the out-of-sample true SPO loss as the algorithm runs and then ultimately choose the
B¯
averaged iterate with the smallest true SPO loss ℓ on the validation set as the final
|     |     | t   |     |     | SPO |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
model.
D. Experimental Details of Portfolio Optimization Application
In this experiment, we set the number of assets d=50 and the return vectors and features
are synthetically generated according to a similar process as before. As before, we generate
∈Rd p
a random matrix B that encodes the parameters of the true model, whereby each
∗ ×
entry of B is Bernoulli random variable that is equal to 1 with probability 0.5. Then, for
∗
some noise level parameter τ ≥0, we generate a factor loading matrix L∈R50 4 such that
×
each entry of L is uniformly distributed on [−0.0025τ,0.0025τ] independently of everything
else. To generate a training/testing pair (x ,c ), as before we first generate the feature vector
i i
∈Rp
x from a multivariate Gaussian distribution with i.i.d. standard normal entries, i.e.,
i

| 46  |     |     |     | Elmachtoub andGrigas: | Smart“Predict,thenOptimize” |     |
| --- | --- | --- | --- | --------------------- | --------------------------- | --- |
x ∼N(0,I ). Then, the incremental return vector r˜ is generated according to the following
| i   | p   |     |     | i   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
process:
1. The conditional mean r¯ of the jth asset return is set equal to r¯ :=
|     |     | ij  |     |     |     | ij  |
| --- | --- | --- | --- | --- | --- | --- |
deg
0.05(B x ) +(0.1)1/deg , where deg is a fixed positive integer parameter.
∗ i j
√p
2. T(cid:16)he observed return vec(cid:17)tor r˜ is set to r˜ :=r¯ +Lf +0.01τε, where f ∼N(0,I ) and
|         |             | i        | i         | i        |     | 4   |
| ------- | ----------- | -------- | --------- | -------- | --- | --- |
| ε∼N(0,I | ). The cost | vector c | is set to | c :=−r˜. |     |     |
|         | 50          |          | i         | i i      |     |     |
Rp,
It follows from step (2.) above that, conditional on the observed features x ∈ the
i
|     |     | Σ=LLT | +(0.01τ)2I |     |     |     |
| --- | --- | ----- | ---------- | --- | --- | --- |
covariance matrix of the returns is . We set the risk level parameter γ,
50
which is part of the definition of the feasible region S, to γ :=2.25·w¯TΣw¯ where w¯:=e/10
is the equal weight portfolio. Note that the particular functional form of the conditional
mean returns in step (1.) above is also a polynomial function of the features x and that the
parameters are set so that r¯ ∈[0,1] with high probability. In this experiment, the number
ij
of features p is again kept fixed at 5. We varied the training set size n∈{100,1000}, the
parameter deg∈{1,4,8,16}, and the noise level parameter τ ∈{1,2}. For each combination
of these two parameters, we againran 50 independent trials and used a test set of size 10,000.
We do not use any regularization in this experiment, we use the SGD approach (Algorithm
1 of Appendix C) for training the SPO+ model of method (1.), and in the same manner as
before we directly solve the optimization problems of methods (2.) and (3.) using Gurobi.
Note that, out of fairness to the other methods, we did not use the early stopping technique
for SGD.