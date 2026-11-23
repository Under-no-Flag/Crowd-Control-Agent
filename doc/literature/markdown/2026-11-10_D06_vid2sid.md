| V   | 2S  |     | : Videos |     |     | Can | Help |     | Close |     | the | Sim2Real |     |     |
| --- | --- | --- | -------- | --- | --- | --- | ---- | --- | ----- | --- | --- | -------- | --- | --- |
|     | ID  | ID  |          |     |     |     |      |     |       |     |     |          |     |     |
Gap
|     |     |     |             | Qiu1,2, |           | Zhang3, |        | Cygan1,4, |       | Hughes3  |     |     |     |     |
| --- | --- | --- | ----------- | ------- | --------- | ------- | ------ | --------- | ----- | -------- | --- | --- | --- | --- |
|     |     |     | Kevin       |         | Yu        |         | Marek  |           |       | Josie    |     |     |     |     |
|     |     |     | 1University |         | of Warsaw |         | 2IDEAS | NCBR      | 3EPFL | 4Nomagic |     |     |     |     |
kevinxqiu@gmail.com
6202 beF 22  ]OR.sc[  1v95391.2062:viXra
Fig. 1: Overview of VID2SID. Given paired sim-real videos, the perception layer extracts trajectories (SAM3 centerlines for
soft robots, marker tracking for rigid robots), and the reasoning layer uses a VLM to diagnose discrepancies and propose
physics parameter updates with natural language rationales. This closed-loop process matches or exceeds black-box optimizers
within 10 iterations while requiring no task-specific training or optimizer hyperparameters.
| Abstract—Calibrating |     |     | a robot simulator’s |     | physics | parameters |     |     |     |     |     |     |     |     |
| -------------------- | --- | --- | ------------------- | --- | ------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
(friction, damping, material stiffness) to match real hardware is I. INTRODUCTION
| often done | by hand | or  | with black-box | optimizers |     | that reduce |     |     |     |     |     |     |     |     |
| ---------- | ------- | --- | -------------- | ---------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
error but cannot explain which physical discrepancies drive the Simulation has become the dominant paradigm for training
error. When sensing is limited to external cameras, the problem robot control policies, enabling thousands of trials without
| is further | compounded | by  | perception | noise | and the | absence | of  |         |          |          |     |                    |             |     |
| ---------- | ---------- | --- | ---------- | ----- | ------- | ------- | --- | ------- | -------- | -------- | --- | ------------------ | ----------- | --- |
|            |            |     |            |       |         |         |     | wear on | physical | hardware |     | [3]. Yet deploying | simulation- |     |
directforceorstatemeasurements.WepresentVID2SID,avideo-
|                  |                |        |                 |      |           |             |     | trained policies |     | on real     | robots, | the sim2real | transfer   | prob-    |
| ---------------- | -------------- | ------ | --------------- | ---- | --------- | ----------- | --- | ---------------- | --- | ----------- | ------- | ------------ | ---------- | -------- |
| driven system    | identification |        | pipeline        | that | couples   | foundation- |     |                  |     |             |         |              |            |          |
|                  |                |        |                 |      |           |             |     | lem, remains     | a   | fundamental |         | challenge    | [22]. When | the sim- |
| model perception |                | with a | VLM-in-the-loop |      | optimizer | that        | an- |                  |     |             |         |              |            |          |
alyzes paired sim-real videos, diagnoses concrete mismatches, ulator’s physics parameters (joint friction, material stiffness,
and proposes physics parameter updates with natural language damping coefficients) do not match the physical hardware,
rationales.Weevaluateourapproachonatendon-actuatedfinger
|             |          |     |         |                  |     |           |     | policies     | that perform | flawlessly  |      | in simulation | can          | fail on |
| ----------- | -------- | --- | ------- | ---------------- | --- | --------- | --- | ------------ | ------------ | ----------- | ---- | ------------- | ------------ | ------- |
| (rigid-body | dynamics | in  | MuJoCo) | and a deformable |     | continuum |     |              |              |             |      |               |              |         |
|             |          |     |         |                  |     |           |     | contact with | the          | real world. | Left | unresolved,   | this physics | gap     |
tentacle(soft-bodydynamicsinPyElastica).Onsim2realhold-
|              |        |        |           |         |          |     |      | blocks the | transfer | of any | simulation-trained |     | policy to | the real |
| ------------ | ------ | ------ | --------- | ------- | -------- | --- | ---- | ---------- | -------- | ------ | ------------------ | --- | --------- | -------- |
| out controls | unseen | during | training, | VID2SID | achieves | the | best |            |          |        |                    |     |           |          |
average rank across all settings, matching or exceeding black- world, from rigid manipulators to soft continuum robots.
box optimizers while uniquely providing interpretable reasoning Two broad strategies have emerged to close this gap. Do-
| at each | iteration. | sim2sim | validation | confirms | that | VID2SID |     |     |     |     |     |     |     |     |
| ------- | ---------- | ------- | ---------- | -------- | ---- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
mainrandomization[31,24,3]trainspoliciesrobusttoparam-
recoversground-truthparametersmostaccurately(meanrelative
etervariation,sidesteppingtheneedtoidentifyspecificphysics
| error under | 13% | vs. 28–98%), |     | and ablation | analysis | reveals |     |     |     |     |     |     |     |     |
| ----------- | --- | ------------ | --- | ------------ | -------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
parameters.Whileeffectiveinsomesettings,itsacrificesopti-
threecalibrationregimes.VLM-guidedoptimizationexcelswhen
perception is clean and the simulator is expressive, while model- mality on any particular configuration, requires conservatively
classlimitationsboundperformanceinmorechallengingsettings. wide parameter ranges that can degrade policy quality, and

provides no insight into the actual physical properties of the training.VID2SIDachievesthebestaveragerankacrossall
hardware. The alternative, directly identifying the simulator’s sim2real settings and recovers ground-truth parameters
physics parameters to build a faithful digital twin, is more mostaccuratelyinsim2sim(under13%relativeerrorvs.
fundamental. An accurately identified simulator enables not 28–98% for baselines).
| only robust | policy  | transfer  | but    | also downstream |                    | debugging, |     |     |     |                 |     |     |     |     |     |
| ----------- | ------- | --------- | ------ | --------------- | ------------------ | ---------- | --- | --- | --- | --------------- | --- | --- | --- | --- | --- |
|             |         |           |        |                 |                    |            |     |     |     | II. RELATEDWORK |     |     |     |     |     |
| iterative   | design, | and reuse | across | tasks.          | But identification |            | is  |     |     |                 |     |     |     |     |     |
an inherently difficult inverse problem. The mapping from A. sim2real Transfer and System Identification
| physics | parameters | to observed |     | motion is | nonlinear, | different |     |              |     |     |               |     |           |     |         |
| ------- | ---------- | ----------- | --- | --------- | ---------- | --------- | --- | ------------ | --- | --- | ------------- | --- | --------- | --- | ------- |
|         |            |             |     |           |            |           |     | The sim2real |     | gap | has motivated |     | extensive |     | work on |
parameter combinations can produce indistinguishable behav- domain adaptation and system identification [22]. Domain
| iors, and | real-world | observations |     | are corrupted | by  | perception |     |               |     |                  |     |              |     |              |     |
| --------- | ---------- | ------------ | --- | ------------- | --- | ---------- | --- | ------------- | --- | ---------------- | --- | ------------ | --- | ------------ | --- |
|           |            |              |     |               |     |            |     | randomization |     | [31, 24], scaled |     | to dexterous |     | manipulation | by  |
noise and unmodeled effects. Existing methods offer unsat- Andrychowicz et al. [3], trains policies robust to parameter
isfying options: manual tuning by domain experts, which is variation rather than identifying parameters directly. Iterative
| slow and | unscalable, | or  | black-box | optimization |     | (Bayesian |     |             |         |       |            |     |      |            |       |
| -------- | ----------- | --- | --------- | ------------ | --- | --------- | --- | ----------- | ------- | ----- | ---------- | --- | ---- | ---------- | ----- |
|          |             |     |           |              |     |           |     | calibration | methods | adapt | parameters |     | from | real-world | expe- |
optimization [6], CMA-ES, SimOpt [8]), which automates rience. SimOpt [8] adjusts simulation distributions, Du et al.
| parameter     | search | but provides |      | no insight | into which | physical |     |              |           |         |     |      |         |          |      |
| ------------- | ------ | ------------ | ---- | ---------- | ---------- | -------- | --- | ------------ | --------- | ------- | --- | ---- | ------- | -------- | ---- |
|               |        |              |      |            |            |          |     | [11] predict | parameter | updates |     | from | pixels, | BayesSim | [27] |
| discrepancies | drive  | error        | [2]. |            |            |          |     |              |           |         |     |      |         |          |      |
performsprobabilisticinference,andTuneNet[2]learnsresid-
Meanwhile, foundation models have transformed robot per- ual corrections. Bayesian optimization [6] and differentiable
| ception | (SAM3 | [7] enables | markerless | video | tracking | without |     |            |      |           |        |            |     |     |           |
| ------- | ----- | ----------- | ---------- | ----- | -------- | ------- | --- | ---------- | ---- | --------- | ------ | ---------- | --- | --- | --------- |
|         |       |             |            |       |          |         |     | simulation | [16, | 12] offer | sample | efficiency |     | and | gradient- |
task-specific training), and VLMs can reason about physical based identification, respectively. Differentiable approaches
dynamicsfromvideo[35].Yetnopriorworkhasappliedthese
arepowerfulwhenananalyticalgradientthroughthesimulator
| capabilities | to  | quantitative | physics | parameter | identification, |     |     |             |      |            |            |     |              |     |          |
| ------------ | --- | ------------ | ------- | --------- | --------------- | --- | --- | ----------- | ---- | ---------- | ---------- | --- | ------------ | --- | -------- |
|              |     |              |         |           |                 |     |     | exists, but | many | simulators | (including |     | PyElastica’s |     | Cosserat |
the very task where visual reasoning about dynamics should rod solver) are non-differentiable or require custom adjoint
| be most | informative. | VLM-based |     | robotics | has | focused | on  |                  |     |            |     |              |     |           |          |
| ------- | ------------ | --------- | --- | -------- | --- | ------- | --- | ---------------- | --- | ---------- | --- | ------------ | --- | --------- | -------- |
|         |              |           |     |          |     |         |     | implementations. |     | VLM-guided |     | optimization |     | sidesteps | this re- |
task planning [1], reward design [20], and scene-level domain quirement entirely by operating on rendered video, making it
randomization [36], leaving low-level system identification simulator-agnostic and applicable to any physics engine that
untouched.
|     |     |     |     |     |     |     |     | produces | visual | output. | For soft | robots, | material |     | properties |
| --- | --- | --- | --- | --- | --- | --- | --- | -------- | ------ | ------- | -------- | ------- | -------- | --- | ---------- |
We present VID2SID, a video-to-system-identification are difficult to measure in situ [14]. Our work addresses both
| pipeline | that | bridges | this gap | by coupling |     | foundation- |     |     |     |     |     |     |     |     |     |
| -------- | ---- | ------- | -------- | ----------- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
rigidandsoftregimesusingvisualfeedbackwithoutrequiring
model perception with VLM-guided optimization (Figure 1). explicit measurements or differentiable physics.
| VID2SID | decomposes | into | two | layers. The | perception |     | layer |     |     |     |     |     |     |     |     |
| ------- | ---------- | ---- | --- | ----------- | ---------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
extracts trajectories from video (SAM3 centerlines for soft B. Foundation Models for Robot Perception
robots, marker tracking for rigid robots). The reasoning layer Robot perception traditionally relies on physical markers
uses a VLM to analyze paired sim-real videos, diagnose or task-specific learned models [33, 21], which constrain
specific discrepancies (e.g., “the simulated tentacle oscillates the workspace or require training data. Foundation models
toofast”),andproposephysicsparameterupdateswithnatural have shifted this landscape. SAM [19] demonstrated zero-
languagerationales.Unlikeblack-boxmethods,VID2SIDpro-
|     |     |     |     |     |     |     |     | shot segmentation, |     | and SAM3 |     | [7] extends |     | this to | video via |
| --- | --- | --- | --- | --- | --- | --- | --- | ------------------ | --- | -------- | --- | ----------- | --- | ------- | --------- |
vides interpretable diagnostics at every iteration and requires text or point prompts, which is critical for soft robots where
no optimizer hyperparameters such as acquisition functions, appearance varies widely. We leverage SAM3 for markerless
| step sizes, | or population |     | sizes. |     |     |     |     |          |          |              |     |              |     |         |         |
| ----------- | ------------- | --- | ------ | --- | --- | --- | --- | -------- | -------- | ------------ | --- | ------------ | --- | ------- | ------- |
|             |               |     |        |     |     |     |     | tentacle | tracking | and a simple |     | marker-based |     | tracker | for the |
Our key contributions are as follows: finger, enabling rapid deployment on morphologically diverse
| 1) Video | as a        | modality | for        | sim2real     | reasoning.      |            | We  | platforms. |              |           |     |             |     |     |     |
| -------- | ----------- | -------- | ---------- | ------------ | --------------- | ---------- | --- | ---------- | ------------ | --------- | --- | ----------- | --- | --- | --- |
| validate | that        | VLMs     | can reason | about        | physics         | discrepan- |     |            |              |           |     |             |     |     |     |
|          |             |          |            |              |                 |            |     | C. VLMs    | for Physical | Reasoning |     | in Robotics |     |     |     |
| cies     | from paired | sim-real |            | video across | morphologically |            |     |            |              |           |     |             |     |     |     |
distinct embodiments, diagnosing specific causes of the Large language models have been applied to robotics for
sim2realgap(e.g.,overdampedjoints,incorrectmaterial task planning [1]. Vision-language-action models enable di-
stiffness) with natural language rationales. rect visuomotor control [37, 10], and LLM-driven reward
2) Video-driven system identification pipeline. We intro- design [20] automates reward specification for reinforcement
duce VID2SID, a two-layer system combining foundation learning. LLMs have also been applied to robot co-design,
model perception with VLM-guided parameter optimiza- evolving morphologies [26] and mediating design trade-offs
tionthatworksacrossdifferentphysicalsystemsandsimu- throughstructureddebate[25].Yuetal.[36]demonstratedthat
lationbackendswithoutrequiringdifferentiablesimulators, naturallanguagedescriptionscanguidedomainrandomization
task-specific training, or manual annotation. for manipulation. Patel et al. [23] proposed using VLMs to
3) Cross-morphology demonstration on unseen control generate keypoint-based rewards, iteratively refining reward
profiles.WeevaluateVID2SIDonatendon-actuatedfinger functions from visual observations.
(MuJoCo) and a continuum tentacle (PyElastica), testing Most closely related, Wiedemer et al. [35] showed that
generalization to holdout control profiles unseen during video models can reason zero-shot about physical dynamics.

VID2SID operationalizes this insight for low-level system
identification. Rather than planning or reward specification,
it directly maps visual observations to numerical parameter
recommendations while respecting parameter bounds and op-
timization history.
III. VID2SID
VID2SID identifies a simulator’s physics parameters
throughaniterativeclosed-loopprocess.Ateachiteration,the
same control signal is sent to both the simulator and the real
Fig. 2: Experimental platforms. (a) CAD model of tendon-
robot, and video of both executions is recorded. A perception
drivenfinger.(b)Physicalfingerwithtrackedmarker.(c)CAD
system extracts structured trajectories from the videos, and a
model of soft tentacle. (d) Underwater tentacle setup. These
VLM analyzes the paired recordings to diagnose physical dis-
platforms span rigid-body and continuum dynamics, enabling
crepancies and propose parameter updates. This loop repeats
evaluation across qualitatively different calibration regimes.
until simulated behavior converges to real behavior.
Concretely, the pipeline decomposes into two layers. The
condition with prescribed oscillatory rotation, linear velocity
perception layer extracts trajectory representations from raw
damping with coefficient γ, and external forces including
video using a task-appropriate perception function. The rea-
gravityand(forunderwatersettings)hydrodynamicinteraction
soning layer uses a VLM to diagnose sim-real discrepancies
forces.
and propose parameter updates with natural language ratio-
Tunable body parameters (used for in-air calibration):
nales.
Young’s modulus E, rod density ρ, Poisson ratio ν, and
Problem formulation. Let f denote a simulator parame-
θ
dampingcoefficientγ.Thesearefourmaterialparameterswith
terized by physics parameters θ ∈ Θ, where Θ defines valid
bounds in Appendix C.
bounds.Givenacontrolsignaluappliedtoboththesimulator
Tunable environment parameters (used for underwater
and the real robot, let τ (θ)=g(v (θ)) and τ =g(v )
sim sim real real
calibration): fluid density ρ , perpendicular drag coefficient
be trajectories extracted from the simulated and real videos, f
C , and tangential drag coefficient C , modeling anisotropic
respectively, where g is a perception function (SAM3 cen- ⊥ ∥
hydrodynamic drag [13] (bounds in Appendix C). In the in-
terline extraction or marker tracking). The objective is to find
theoptimalphysicsparametersθ∗ thatminimizethealignment air setting, we tune body parameters only. In the underwater
stress test, we freeze body parameters and tune only environ-
error between sim and real:
ment parameters (Section IV-D). In both settings, the VLM
θ∗ =argmin L(τ sim (θ), τ real ) (1) canalsoadjustcontrolparameters(motoramplitudes)toelicit
θ∈Θ
more informative motions (Section III-F3).
whereListhemeanabsoluteerrorbetweentemporallyaligned
trajectories (Section III-E). VID2SID solves this problem by B. Control Signal Generation
using a VLM to propose successive parameter updates based Both platforms use sinusoidal actuation u(t) =
on paired sim-real videos, error metrics, and optimization Asin(2πft + ϕ). Sinusoids provide repeatable, bounded
history. motion that exercises the full dynamic range of each joint.
Differences in oscillation amplitude, phase, and settling time
A. Simulation Framework
reveal the underlying physical parameters, making sinusoids
VID2SID issimulator-agnostic,requiringonlythatthesim- an informative and easily parameterized test signal. For
ulator produce visual output. We evaluate on two physical the tentacle, a single motor drives base oscillation at fixed
platforms, a tendon-actuated finger and a soft continuum ten- frequency (0.15Hz during training; holdout profiles vary
tacle (Figure 2), using two simulation backends representing frequency and amplitude). For the finger, two joints are
qualitatively different dynamics regimes. actuated with independent sinusoids. The same control signal
1) MuJoCo (Rigid-Body Dynamics): The finger is a three- is sent to both simulator and real hardware. Full control
link kinematic chain modeled in MuJoCo. Joints use PD parameterization details are provided in Appendix C.
position control with fixed gain (k =1000 N/rad) and tunable
p
C. Real-World Capture
damping k .
d
Tunable parameters:jointfriction,viscousdamping,rotor The real robot is actuated by Dynamixel servos receiving
inertia, and link density (parameter bounds are provided in position commands at a fixed rate. A webcam captures video
Appendix C). at 30 fps with controlled exposure. Each trial follows a stan-
2) PyElastica(ContinuumDynamics): Thetentacleismod- dardizedtimingprotocol:initializetohomeposition,holdfor2
eled as a Cosserat rod [13] using PyElastica [30]. This seconds,executemotionfor10secondswhilerecordingvideo,
framework is well-suited for continuum and soft robots. The then save with timestamps. Hardware specifications (motor
rod is subject to elastic restoring forces parameterized by models, camera settings, compute resources) are detailed in
Young’smodulusEandPoissonratioν,afixed-baseboundary Appendix A.

Algorithm 1 VID2SID iterative calibration loop.
Require: Initialparametersθ ,controlu ,boundsΘ,U,max
0 0
iterations K
1: θ ←θ 0 , u←u 0 , θ∗ ←θ 0 , best error←∞
2: H ←∅ {Iteration history}
3: for k =1,...,K do
4: v sim ←RunSimulation(θ,u)
5: v real ←CaptureReal(u)
Fig.3:Centerlineextractionpipeline.(a)Simulatedcenterline
6: τ sim ,τ real ←ExtractTraj(v sim ,v real )
(10 equidistant points, base to tip). (b) Real video frame with
7: τ sim ,τ real ←Align(τ sim ,τ real )
SAM3 segmentation mask and extracted centerline overlay.
8: error←ComputeMAE(τ sim ,τ real )
The shared 10-point representation enables direct point-wise
9: if error<best error then
error computation between sim and real without manual an- 10: best error←error, θ∗ ←θ
notation.
11: end if
12: H ←H ∪{(θ,u,error)}
D. Trajectory Extraction from Video
13: θ′,u′ ←Recommend(v sim ,v real ,θ,u,error,H)
1) Tentacle (SAM3 Segmentation + Centerline Extraction): 14: θ ←Clamp(θ′,Θ), u←Clamp(u′,U)
We use SAM3 [7] for real tentacle video segmentation, 15: end for
prompting with a text description on the first frame and 16: return θ∗
propagating through the video. Text prompts alone achieve
97.2% segmentation success across all videos used in our ex-
F. VLM-Driven Parameter Tuning
periments, requiring no manual point prompts (Appendix G).
Empty masks (from blur or occlusion) are interpolated from 1) PromptDesign: TheVLMreceivesamultimodalprompt
neighboring frames. From each binary mask, we extract a 10- containing sim and real videos, current parameters θ with
point centerline by computing the medial axis and resampling bounds, error metrics, and iteration history for in-context
along arc length (Figure 3), producing per-frame centerlines learning [5]. An optional chain-of-thought instruction [34]
{(xt,yt)}10 . Ten points provide sufficient spatial resolution requests explicit reasoning before the final answer. The VLM
i i i=1
to capture the tentacle’s deformation modes while remaining returns recommended parameter values, a self-assessed confi-
robust to segmentation noise. The simulator directly provides dencescore(0–1),andanaturallanguagerationalelinkingob-
rendered centerlines for comparison. Implementation details served discrepancies to specific parameter changes. Proposed
are in Appendix G. valuesareclampedtovalidbounds.WeuseGoogleGemini2.5
2) Finger (Tip Extraction): For the finger, we track only Pro[9]withdefaultdecodingsettings(temperature1.0,top-P
the 2D fingertip marker position: (1) crop to a fixed region- 0.95),heldfixedacrossallseedsanddomains(AppendixF-C).
of-interest around the workspace, (2) threshold in HSV color Full prompt templates are provided in Appendix F.
space to segment the marker, and (3) select the largest con- 2) Iterative Loop: Algorithm 1 summarizes the optimiza-
nectedcomponentandrecorditscentroid(xt ,yt )perframe. tion loop. We run for a fixed budget of K=10 iterations. To
tip tip
This single-point representation is sufficient because the handle VLM stochasticity, we track the best parameters seen
finger’skinematicstructureconstrainstheconfigurationspace. andreturnthemattermination,eveniflateriterationsdegrade
performance.
E. Error Metrics
3) Active Learning over Control Inputs: In addition to
Beforecomputingerror,simandrealtrajectoriesaretempo-
physics parameters, the VLM can optionally recommend
rally aligned via cross-correlation (bounded lag window, max
changes to control parameters (motor amplitudes) to elicit
1s)andcomparedin2Dpixelcoordinatesfrommatchedcam-
more informative motions. For the tentacle, amplitude ranges
era viewpoints, with arc-length normalization for the tentacle.
from 0.2–1.0rad with frequency fixed at 0.15Hz during train-
We use mean absolute error (MAE) as the primary metric.
ing. For the finger, both MCP and PIP amplitudes are tunable
For the tentacle, we compute point-wise MAE across all (0–60◦).
N=10 centerline points and T frames:
To prevent degenerate solutions where the optimizer min-
1 (cid:88) T (cid:88) N (cid:13) (cid:13) imizes motion to trivially reduce pixel error, we enforce
MAE centerline = TN (cid:13) (cid:13) pt i ,sim−pt i ,real(cid:13) (cid:13) (2) minimum amplitude bounds and evaluate on holdout con-
t=1 i=1 trols with fixed profiles (H1–H4). We also compare active
For the finger, we compute MAE over the tip trajectory: learning against fixed-control baselines to isolate its effect
1 (cid:88) T (cid:13) (cid:13) (Section IV-F).
MAE = (cid:13)pt,sim−pt,real(cid:13) (3)
tip T (cid:13) tip tip (cid:13) IV. EXPERIMENTS
t=1
MAE is less sensitive to outliers than RMSE. We ignore the We evaluate VID2SID on two platforms, an articulated fin-
initial 5s of each recording to exclude transients. gerandacontinuumtentacle,acrossthreesettings:sim2sim

validation, sim2real calibration in air, and an underwater protocol. All methods share fixed body parameters discovered
tentacle stress test where only environment parameters are byVID2SIDduringin-aircalibration(bestseed)andtuneonly
tuned (shared-body protocol). Across all methods we enforce three hydrodynamic environment parameters (fluid density,
a fixed training budget of 10 iterations per seed. perpendicular drag coefficient, tangential drag coefficient).
Note that this protocol advantages baselines, which start from
A. Experimental Setup
body parameters they did not discover.
1) HardwareConfiguration: Bothplatformsareintroduced This setup isolates model class from optimizer quality. Any
in Section III-A (Figure 2). residual sim-real gap is attributable to unmodeled hydrody-
Tendon-driven finger. A three-link articulated finger 3D- namic effects (turbulence, vortex shedding, buoyancy) rather
printedfromPLA,actuatedbytwoDynamixelXC330-T288-T than optimizer choice. We frame these results as a limitation
motors via Bowden cables. The metacarpophalangeal (MCP) studyrevealingwhenoptimizerchoicematterslessthanmodel
joint is antagonistically driven by one motor, while the prox- expressiveness.
imal and distal interphalangeal (PIP/DIP) joints are coupled
E. Baseline Comparisons
and driven by the second motor, with elastic return.
Soft tentacle. A silicone tentacle mold-cast from Dragon-
We compare VID2SID against five black-box optimization
baselines,allgiventhesame10-iterationbudgetandparameter
Skin 10 Slow elastomer, attached to a Dynamixel XW430-
bounds:
T200R motor. For the in-air sim2real task, we record with
a static external camera against a dark background. For the • Random: Uniform random sampling within bounds (lower
bound baseline).
underwater stress test, the same tentacle is submerged and
recorded with a high-frame-rate action camera. Details are • Nelder-Mead: Derivative-free simplex method [29]
(SciPy [32]).
provided in Appendix A.
2) Evaluation Protocol: All methods receive 10 iterations • Golden-CD: Sequential 1D golden-section search along
each parameter axis.
per seed (CMA-ES evaluates a full population per iteration,
giving it more total function evaluations). For each seed, we • Bayesian Optimization (BO): Gaussian Process surro-
gate with Expected Improvement acquisition [17] (scikit-
select the iteration with lowest training error and evaluate its
optimize, default hyperparameters).
holdout MAE on 4 unseen control profiles (H1–H4) span-
ning corners of the control space, each repeated 3 times on • CMA-ES: Covariance Matrix Adaptation Evolution Strat-
egy [15] with population size λ=4+3logd.
hardware. For the tentacle, holdouts vary both amplitude and
All methods optimize the same tunable parameter set θ
frequency, while training holds frequency fixed. This tests
under identical bounds (defined in Section III-A): four joint
whether identified parameters transfer to unseen actuation
parameters for the finger, four material parameters for the
regimes, not just unseen amplitudes. We report mean ± std
tentacle in air, and three environment parameters for the
over N=3 training seeds, where each seed aggregates 12
underwater stress test. We will release code and configuration
datapoints (4 holdouts × 3 repeats), so reported uncertainty
files upon publication (Appendix A).
reflects algorithmic sensitivity rather than per-trial noise.
F. Ablation Study
B. sim2sim Calibration
We conduct ablation studies on the VID2SID pipeline
Before deploying on real hardware, we validate in a con-
to isolate individual design choices. Each ablation modifies
trolled sim2sim setting where both “real” and “sim” are
exactly one factor relative to the full method:
simulations with different parameter values. A “ground truth”
• w/oVideo(text-only):VideomediaremovedfromtheVLM
simulation is created with fixed parameters. Candidate sim-
prompt. Only scalar error metrics, parameter values, and
ulations start from random initializations and are optimized
boundsareprovided.Allotherfactors(history,CoT,control
under the same budget. sim2sim provides an upper bound
tuning) remain unchanged.
on achievable performance by eliminating camera noise, seg-
• w/o Chain-of-Thought: The “Let’s think step by step” in-
mentation errors, and unmodeled hardware effects.
struction [34] is removed from the system prompt. Video
and all other factors remain.
C. sim2real Calibration
• w/o History (no in-context learning): Previous iterations’
Forbothplatforms,initialparametersarerandomlysampled
parameter-error pairs are omitted from the prompt [5]. The
from bounds for each training seed. All methods receive
VLM sees only the current state.
identical initializations for fair comparison. We report mean
• w/o Active Learning (fixed control): Control parameters are
absolute2Dtiperror(pixels)forthefingerandmeanabsolute
locked to training values. The VLM can only recommend
centerline error (pixels) for the tentacle, using the perception
physics parameter changes.
and metrics described in Section III.
Ablation results are presented in Section V-C.
D. Stress Test: Underwater Tentacle V. RESULTS
To probe pipeline limits when model misspecification dom- We lead with holdout generalization as the primary success
inates, we evaluate an underwater setting using a shared-body metric (evaluation protocol in Section IV-A2). Concretely, we

sim2sim
evaluate each method’s best training iteration on unseen con- toward ground truth in the setting (Figure 6). The
trolprofiles(H1–H4).Unlessstatedotherwise,wereportmean VLM actively varies motor amplitudes across iterations to
± std over N=3 training seeds. Each seed value aggregates elicit informative motions, maintaining substantial amplitude
4 holdouts × 3 hardware repeats (12 datapoints). Reported throughoutoptimizationwithoutcollapsingtodegeneratelow-
uncertainty therefore reflects algorithmic sensitivity, not per- motion solutions (Appendix H-F).
trial hardware noise. To illustrate how VLM reasoning drives this convergence,
|     |     |     |     |     |     |     | consider | a representative | finger | sim2real |     | iteration. |     | Given |
| --- | --- | --- | --- | --- | --- | --- | -------- | ---------------- | ------ | -------- | --- | ---------- | --- | ----- |
sim2real
| A.  |     | Holdout | Generalization |     |     |     |                 |         |         |            |     | “The | simulation |     |
| --- | --- | ------- | -------------- | --- | --- | --- | --------------- | ------- | ------- | ---------- | --- | ---- | ---------- | --- |
|     |     |         |                |     |     |     | paired sim-real | videos, | the VLM | diagnoses: |     |      |            |     |
Table I summarizes sim2real holdout generalization finger is significantly slower and more heavily damped than
across all three experimental settings. The rightmost column the real hardware. The simulated motion appears sluggish.”
reportstheaveragerank.Foreachsetting,methodsareranked
|     |     |     |     |     |     |     | Based on | this visual | observation, |     | it recommends |     | reducing |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | ----------- | ------------ | --- | ------------- | --- | -------- | --- |
1–6 by mean holdout error, and the rank is averaged across friction (143→25) and damping (190→30), producing a 59%
all three settings. error reduction (50.1→20.7 px) in a single step. This diag-
Finger. VID2SID achieves the lowest mean holdout error nostic chain, connecting qualitative visual discrepancies to
(10.9 px), a 10% reduction vs. the next-best baseline Golden- targeted parameter corrections, is the mechanism underlying
| CD (12.1 | px). |     |     |     |     |     |           |              |     |           |           |     |            |     |
| -------- | ---- | --- | --- | --- | --- | --- | --------- | ------------ | --- | --------- | --------- | --- | ---------- | --- |
|          |      |     |     |     |     |     | VID2SID’s | convergence. | By  | contrast, | black-box |     | optimizers |     |
Tentacle (air). Multiple methods achieve similar holdout can achieve large error reductions but cannot explain which
performance. VID2SID (53.0 px) is within 2% of the best physical mismatch motivated the change.
baseline CMA-ES (52.1 px), while providing interpretable In early iterations, bold corrections based on gross visual
rationales that aid debugging (see Section VI). mismatches (motion too slow, wrong amplitude) drive rapid
Tentacle(water).Undertheshared-bodyprotocol,allmeth-
|     |     |     |     |     |     |     | error reduction. | Near | convergence, |     | recommendations |     | become |     |
| --- | --- | --- | --- | --- | --- | --- | ---------------- | ---- | ------------ | --- | --------------- | --- | ------ | --- |
ods start from body parameters discovered by VID2SID dur- moreconservativeandlessreliableasremainingdiscrepancies
| ing in-air | calibration |     | and tune | only environment |     | parameters. |               |         |        |       |          |            |     |      |
| ---------- | ----------- | --- | -------- | ---------------- | --- | ----------- | ------------- | ------- | ------ | ----- | -------- | ---------- | --- | ---- |
|            |             |     |          |                  |     |             | grow subtler. | This is | why we | track | the best | parameters |     | seen |
All methods cluster between 71.7–80.7 px with overlapping across all iterations (Algorithm 1), allowing the pipeline to
uncertainty intervals, despite baselines receiving a head start benefit from early breakthroughs without being degraded by
fromparameterstheydidnotdiscover.BOachievesthelowest
|     |     |     |     |     |     |     | later missteps | (additional | reasoning |     | examples, |     | including | a   |
| --- | --- | --- | --- | --- | --- | --- | -------------- | ----------- | --------- | --- | --------- | --- | --------- | --- |
mean (71.7 px), followed by VID2SID (73.3 px). The narrow failure case, in Appendix F-E).
| spread (range | <10 | px) | indicates | that optimizer | choice | matters |        |                     |     |          |           |     |         |        |
| ------------- | --- | --- | --------- | -------------- | ------ | ------- | ------ | ------------------- | --- | -------- | --------- | --- | ------- | ------ |
|               |     |     |           |                |        |         | Figure | 4 shows qualitative |     | sim-real | alignment |     | for the | finger |
less than model class. The simplified drag model cannot fully after calibration. The calibrated simulation closely tracks both
capture fluid-structure interaction, so tuning saturates quickly the amplitude and phase of the real finger’s motion. Notably,
| regardless | of optimizer. |     |     |     |     |     |              |                   |     |        |            |      |            |     |
| ---------- | ------------- | --- | --- | --- | --- | --- | ------------ | ----------------- | --- | ------ | ---------- | ---- | ---------- | --- |
|            |               |     |     |     |     |     | the residual | is not a constant |     | offset | but varies | with | the motion |     |
Per-seed analysis. Notably, VID2SID achieves the best cycle, suggesting that remaining error stems from unmodeled
| single-seed | result | across | all | three domains | (4.9 | px finger, |                |              |             |     |            |           |     |        |
| ----------- | ------ | ------ | --- | ------------- | ---- | ---------- | -------------- | ------------ | ----------- | --- | ---------- | --------- | --- | ------ |
|             |        |        |     |               |      |            | nonlinearities | (e.g., cable | elasticity, |     | stick-slip | friction) |     | rather |
48.8pxtentacle,71.1 pxwater;TableIparenthesizedvalues), than a simple parameter bias.
| showing    | that when   | the      | optimizer  | “gets it       | right,” | VLM rea- |             |       |     |     |     |     |     |     |
| ---------- | ----------- | -------- | ---------- | -------------- | ------- | -------- | ----------- | ----- | --- | --- | --- | --- | --- | --- |
| soning     | outperforms | all      | baselines. | This comes     | with    | moderate |             |       |     |     |     |     |     |     |
|            |             |          |            |                |         |          | C. Ablation | Study |     |     |     |     |     |     |
| cross-seed | variance    | (std=6.3 |            | px on finger), | whereas | Golden-  |             |       |     |     |     |     |     |     |
CD shows remarkable consistency (std=0.2 px). This vari- Figure 5 summarizes ablation results on both platforms.
|               |             |     |         |             |     |              | Each ablation | modifies | exactly | one | factor | relative | to the | full |
| ------------- | ----------- | --- | ------- | ----------- | --- | ------------ | ------------- | -------- | ------- | --- | ------ | -------- | ------ | ---- |
| ance reflects | a trade-off |     | between | exploration | and | consistency. |               |          |         |     |        |          |        |      |
VID2SID’s stochasticity arises from VLM sampling (temper- VID2SID configuration (see Section IV-F for definitions).
ature1.0),whichenablestheboldcross-parametercorrections Finger ablations. On the finger, removing video input
showninSectionV-Bbutalsoproducesoccasionalpoorseeds increasesholdouterrorby66%,confirmingthatVLMsextract
(e.g., Seed 3 at 19.5 px on finger; Appendix H). Golden- useful information from raw video beyond scalar metrics.
|          |          |       |      |                   |     |             | Disabling | chain-of-thought |     | prompting | [34] | increases |     | error |
| -------- | -------- | ----- | ---- | ----------------- | --- | ----------- | --------- | ---------------- | --- | --------- | ---- | --------- | --- | ----- |
| CD’s low | variance | stems | from | its deterministic |     | coordinate- |           |                  |     |           |      |           |     |       |
descent strategy, which reliably finds good local optima but by 13%. Interestingly, removing iteration history (in-context
cannot make large joint parameter changes. The gap between learning [5]) reduces error by 10%, suggesting that history
VID2SID’sbestseed(4.9px)andGolden-CD’sbest(11.9px) can anchor the VLM to early (possibly suboptimal) itera-
suggests that reducing VLM variance through ensembling or tions, encouraging incremental refinements rather than bold
temperature annealing could yield further gains. exploration. Fixing control inputs (disabling active learning)
reduceserrorby35%,likelybecausevaryingthecontrolsignal
| B. Training | Convergence |     |     |     |     |     |         |                       |     |             |     |     |     |      |
| ----------- | ----------- | --- | --- | --- | --- | --- | ------- | --------------------- | --- | ----------- | --- | --- | --- | ---- |
|             |             |     |     |     |     |     | between | iterations introduces |     | a confound. |     | The | VLM | must |
Training error (MAE) for VID2SID plateaus within 5 it- simultaneouslylearnphysicsparametersandadapttochanging
erations on both platforms, matching or exceeding the rate observations, making iteration-to-iteration comparison harder.
of black-box baselines (Figure 8 in Appendix H). Note that In summary, video input is the most impactful component
objective-space convergence does not guarantee parameter (+66%), while CoT provides a modest benefit (+13%) and
convergence. We verify that parameters themselves converge history and active learning slightly hurt, suggesting that the

|     | sim2real |     |     |     |     |     | ±   | N =3 |     |
| --- | -------- | --- | --- | --- | --- | --- | --- | ---- | --- |
TABLE I: holdout generalization across experimental settings. We report mean std over training seeds,
withthebestsingle-seedresultinparentheses.Eachseedvalueisthemeanover4holdouts×3hardwarerepeats(12datapoints).
Best mean in bold, second-best underlined. The water column uses a shared-body protocol (environment parameters only) and
is included as a stress test. All methods perform similarly due to model-class limitations.
Method Finger (px) ↓ Tentacle–Air (px) ↓ Tentacle–Water (px) ↓† Avg. Rank ↓
Random 27.8 ± 17.2(12.1) 54.3 ± 1.9(51.6) 76.1 ± 3.8(71.2) 4.3
Nelder-Mead 17.2 ± 3.5(14.2) 57.3 ± 4.2(54.3) 80.7 ± 2.9(77.3) 5.3
Golden-CD 12.1 ± 0.2(11.9) 53.4 ± 4.8(49.5) 77.8 ± 3.7(73.2) 3.3
|     | BO  |     | 16.1 ± 2.4(14.4) | 62.4 ± | 10.4(54.5) | 71.7 ± 0.1(71.5) |     | 3.7 |     |
| --- | --- | --- | ---------------- | ------ | ---------- | ---------------- | --- | --- | --- |
CMA-ES 15.3 ± 4.9(11.8) 52.1 ± 2.9(49.9) 77.6 ± 3.4(72.9) 2.7
VID2SID (Ours) 10.9 ± 6.3(4.9) 53.0 ± 5.3(48.8) 73.3 ± 3.1(71.1) 1.7
†Stresstest:environment-onlytuningwithsharedbodyparameters.Narrowspreadindicatesmodel-classbottleneck.
|     |     |     |     |     | and practitioners | should           | run a small   | ablation when   | deploying      |
| --- | --- | --- | --- | --- | ----------------- | ---------------- | ------------- | --------------- | -------------- |
|     |     |     |     |     | VID2SID           | on new platforms | (see Section  | VI).            |                |
|     |     |     |     |     | Fig. 5: Ablation  | study            | on (a) finger | and (b)         | tentacle. Each |
|     |     |     |     |     | bar removes       | one component.   | Dots          | show individual | seeds.         |
Fig.4:FingerqualitativealignmentafterVID2SIDcalibration. Removing video increases error by 66% on the finger but
t=6s. decreases it by 38% on the tentacle, indicating that prompt
| (a) Simulated |     | finger at | (b) Corresponding | real video |     |     |     |     |     |
| ------------- | --- | --------- | ----------------- | ---------- | --- | --- | --- | --- | --- |
design is domain-dependent.
| frame  | with       | tracked marker. | (c) Tip vertical  | position over      |            |            |     |     |     |
| ------ | ---------- | --------------- | ----------------- | ------------------ | ---------- | ---------- | --- | --- | --- |
| time:  | calibrated | simulation      | (blue) closely    | tracks real finger |            |            |     |     |     |
| motion | (orange).  | The narrow      | residual (shaded) | confirms that      |            |            |     |     |     |
|        |            |                 |                   |                    | D. sim2sim | Validation |     |     |     |
VID2SIDcapturesboththeamplitudeandtimingofrealfinger
dynamics. We validate the pipeline in a controlled sim2sim setting
|     |     |     |     |     | where the | “real” data is | also simulated | with | known ground |
| --- | --- | --- | --- | --- | --------- | -------------- | -------------- | ---- | ------------ |
VLM performs best when given rich visual input but minimal truth parameters. Table II shows holdout errors for both
|           |      |          |               |     | platforms | (finger error is | reported in | mm because | both “sim” |
| --------- | ---- | -------- | ------------- | --- | --------- | ---------------- | ----------- | ---------- | ---------- |
| confounds | from | changing | observations. |     |           |                  |             |            |            |
Tentacleablations.Onthetentacle,removingvideo,history, and “real” operate in world coordinates, unlike sim2real
or active learning each reduces holdout error by 38–40% which compares in pixel space). VID2SID achieves the best
relativetothefullconfiguration,whileremovingCoTreduces performance on both finger (7.13 mm, a 27% improvement
it by 22%. We attribute this to a fundamental difference in over BO) and tentacle (8.91 px, an 11% improvement over
parameter observability between the two platforms. Finger BO/CMA-ES),demonstratingrobustparameterrecoverywhen
parameters (damping, friction) produce visually distinctive model misspecification is eliminated. Appendix H-G shows
signatures (oscillation speed, settling time, overshoot) that that VID2SID alsorecoversparametersclosesttogroundtruth
the VLM can reliably perceive and reason about from video. (mean relative error 8.7% on finger, 12.4% on tentacle vs.
Tentacle material properties (Young’s modulus, Poisson ratio) 28–98% for baselines), whereas black-box methods often find
produce subtler deformation effects that are obscured by compensatingparametercombinationsfarfromthetruevalues.
SAM3 segmentationnoise (∼3–5px centerlinejitter), andthe Figure 6 visualizes this directly. VID2SID steadily decreases
chaotictipdynamicsmakeframe-levelreasoningunreliable.In its distance to ground truth over iterations, while baselines
this regime, video and history introduce more noise than sig- oscillate or stagnate in parameter space (per-parameter trajec-
nal. History anchors the VLM to early mistakes, and varying toriesinAppendixH-H).Thisresultisparticularlyinformative
the control signal across iterations further obscures parameter in light of the water stress test. VID2SID excels when the
effectsbychangingtheobservationconditionssimultaneously. simulator can faithfully represent the real dynamics, confirm-
Theseresultssuggestthatpromptdesignisdomain-dependent ing that residual sim2real gaps in the water setting are

TABLE II: sim2sim holdout generalization (mean ± std
damping) that black-box optimizers cannot provide (reason-
over N = 12 datapoints: 3 seeds × 4 holdouts). Finger
ing examples in Appendix F-E). The VLM’s self-reported
error is in mm (2D tip position); tentacle error is in px
confidence scores are also well-calibrated: recommendations
(2D centerline). Without model misspecification, VID2SID
succeed 89% of the time at confidence ≥0.9 (Appendix F-D).
recovers parameters most consistently across both platforms,
suggesting that residual sim2real error is dominated by A. Limitations and Failure Modes
perception and model-class limits.
We identify four failure modes and corresponding safe-
guards: (1) Segmentation failure from glare or occlusion,
Method Finger (mm) ↓ Tentacle (px) ↓
mitigated by adding point prompts to SAM3. (2) Timing
Random 15.67 ± 13.80 10.63 ± 9.59
drift from recording latency, addressed via cross-correlation
Nelder-Mead 46.41 ± 8.77 11.65 ± 11.05
Golden-CD 16.36 ± 17.79 11.44 ± 12.44 alignment (max 1s lag). (3) Degenerate control updates
BO 9.70 ± 7.49 10.02 ± 11.03 where the VLM reduces motion amplitude to trivially lower
CMA-ES 23.77 ± 19.23 10.02 ± 7.15 error, prevented by minimum amplitude bounds and holdout
VID2SID (Ours) 7.13 ± 2.56 8.91 ± 9.52 evaluation. (4) Invalid VLM recommendations with implau-
sible values, clamped to valid bounds.
Computational cost. VID2SID adds ∼11s of VLM
inference per iteration (∼28% overhead, $0.14 per 10-
iterationrun),keepingtotalcalibrationunder10minutes(Ap-
pendix A-D). This is acceptable for offline use but precludes
real-time adaptation.
Scope limitations. Our pipeline assumes a single fixed
camera with a static background and does not handle oc-
clusions, lighting changes, or multi-robot scenarios. VLM
recommendations are not guaranteed to be globally optimal.
We observed occasional convergence to local minima that
black-boxmethodsavoided,andextremelypoorinitializations
Fig. 6: Normalized distance to ground truth over iterations (e.g., Young’s modulus off by 100×) caused all methods to
(sim2sim, best seed per method). VID2SID consistently fail. Additionally, we evaluated only Google Gemini 2.5 Pro.
convergestowardthetrueparametersonbothplatforms,while As VLMs with stronger physical reasoning emerge, video
baselines oscillate or settle at compensating values far from input may become beneficial on a wider range of platforms
ground truth. This confirms that VLM reasoning recovers (seeAppendicesIandJforadetailedcomparisonwithblack-
physically meaningful parameters rather than exploiting com- box optimizers and deployment guidance).
pensating combinations.
VII. CONCLUSION
attributable to model class limitations rather than optimizer Weintroduce VID2SID,acamera-onlysim2realcalibra-
deficiency. tion pipeline that turns sim-real videos into physics parameter
updates via foundation-model tracking and VLM reasoning.
VI. DISCUSSION
Across a tendon-driven finger and a soft tentacle, VID2SID
Our results reveal three calibration regimes determined by matches or outperforms black-box baselines on holdout gen-
observation quality and simulator expressiveness. (1) When eralization within 10 iterations, requires no optimizer hyper-
perception is clean and the simulator is expressive (finger), parameters, and uniquely provides natural-language rationales
VLM video reasoning drives strong gains: 10% holdout that make calibration debuggable. Our experiments reveal
improvement and a 66% ablation benefit from video input threecalibrationregimes:VLMreasoningexcelswhenpercep-
(Figure 5). (2) When perception is noisy (tentacle in air), tion is clean and the simulator is expressive (finger), provides
VID2SIDremainscompetitivebutvideoinputintroducesnoise interpretability benefits when perception is noisy (tentacle in
from segmentation artifacts (∼3–5 px centerline jitter), so air), and performs comparably to all methods when model
text-only mode is preferable for its interpretability benefits. misspecification dominates (tentacle in water).
(3) When model misspecification dominates (water), all opti- Future directions. Three extensions would broaden
mizers converge to similar error (<10 px spread), confirming VID2SID’s applicability: (1) distilling perception and VLM
that model class bounds performance regardless of optimizer. inference for real-time online calibration during deployment,
Practical guideline. Deploy VID2SID with video when (2) extending the observation model to multi-view and multi-
perception is clean and the simulator is expressive. Under robot settings with occlusions and dynamic backgrounds, and
noisysegmentation,usetext-onlymodeorfallbacktoablack- (3) fine-tuning foundation models specifically for physics
box optimizer. reasoning to reduce domain-dependent prompt sensitivity. We
Beyond accuracy, interpretability aids debugging by sur- will release code and experiment configurations to support
facing falsifiable hypotheses (e.g., missing forces, incorrect future work.

REFERENCES capabilities. arXiv preprint arXiv:2507.06261, 2025.
[10] DannyDriess,FeiXia,MehdiSMSajjadi,CoreyLynch,
[1] Michael Ahn, Anthony Brohan, Noah Brown, Yevgen Aakanksha Chowdhery, Ayzaan Wahid, Jonathan Tomp-
Chebotar, Omar Cortes, Byron David, Chelsea Finn, son, Quan Vuong, Tianhe Yu, Wenlong Huang, et al.
Chuyuan Fu, Keerthana Gober, Karol Hausman, et al. Palm-e:Anembodiedmultimodallanguagemodel.2023.
Do as i can, not as i say: Grounding language in robotic [11] Yuqing Du, Olivia Watkins, Trevor Darrell, Pieter
affordances. In Conference on Robot Learning, pages Abbeel, and Deepak Pathak. Auto-tuned sim-to-real
287–318. PMLR, 2022. transfer. In 2021 IEEE International Conference on
[2] Adam Allevato, Elaine Schaertl Short, Mitch Pryor, and Robotics and Automation (ICRA), pages 1290–1296.
Andrea Thomaz. Tunenet: One-shot residual tuning for IEEE, 2021.
system identification and sim-to-real robot task trans- [12] Mathieu Dubied, Mike Yan Michelis, Andrew Spielberg,
fer. In Conference on Robot Learning, pages 445–455. and Robert Kevin Katzschmann. Sim-to-real for soft
PMLR, 2020. robots using differentiable fem: Recipes for meshing,
[3] OpenAI: Marcin Andrychowicz, Bowen Baker, Maciek damping, and actuation. IEEE Robotics and Automation
Chociej, Rafal Jozefowicz, Bob McGrew, Jakub Pa- Letters, 7(2):5015–5022, 2022.
chocki, Arthur Petron, Matthias Plappert, Glenn Powell, [13] Mattia Gazzola, Lyndon Duber, Anthony McCormick,
Alex Ray, et al. Learning dexterous in-hand manipula- and L Mahadevan. Forward and inverse problems in the
tion. TheInternationalJournalofRoboticsResearch,39 mechanicsofsoftfilaments. RoyalSocietyOpenScience,
(1):3–20, 2020. 5(6):171628, 2018.
[4] Artificial Analysis. Gemini 2.5 pro: Intelligence, per- [14] Thomas George Thuruthel, Yasmin Ansari, Egidio
formance & price analysis. https://artificialanalysis.ai/ Falotico, and Cecilia Laschi. Control strategies for soft
models/gemini-2-5-pro, 2026. Accessed: 2026-01-28. robotic manipulators: A survey. Soft Robotics, 5(2):149–
[5] TomBrown,BenjaminMann,NickRyder,MelanieSub- 163, 2018.
biah, Jared D Kaplan, Prafulla Dhariwal, Arvind Nee- [15] NikolausHansen. Thecmaevolutionstrategy:Atutorial.
lakantan, Pranav Shyam, Girish Sastry, Amanda Askell, arXiv preprint arXiv:1604.00772, 2016.
et al. Language models are few-shot learners. Advances [16] Krishna Murthy Jatavallabhula, Miles Macklin, Florian
inneuralinformationprocessingsystems,33:1877–1901, Golemo, Vikram Voleti, Linda Petrini, Martin Weiss,
2020. Breandan Considine, Je´roˆme Parent-Le´vesque, Kevin
[6] Roberto Calandra, Andre´ Seyfarth, Jan Peters, and Xie, Kenny Erleben, et al. gradsim: Differentiable sim-
Marc Peter Deisenroth. Bayesian optimization for learn- ulation for system identification and visuomotor control.
ing gaits under uncertainty. Annals of Mathematics and arXiv preprint arXiv:2104.02646, 2021.
Artificial Intelligence, 76:5–23, 2016. [17] Donald R Jones, Matthias Schonlau, and William J
[7] NicolasCarion,LauraGustafson,Yuan-TingHu,Shoub- Welch. Efficient global optimization of expensive black-
hik Debnath, Ronghang Hu, Didac Suris, Chaitanya box functions. Journal of Global optimization, 13(4):
Ryali, Kalyan Vasudev Alwala, Haitham Khedr, An- 455–492, 1998.
drew Huang, Jie Lei, Tengyu Ma, Baishan Guo, Arpit [18] K-Scale Labs. urdf2mjcf: Convert urdf files to mu-
Kalla, Markus Marks, Joseph Greer, Meng Wang, Peize jocomjcf.https://github.com/kscalelabs/urdf2mjcf,2025.
Sun, Roman Ra¨dle, Triantafyllos Afouras, Effrosyni GitHub repository.
Mavroudi, Katherine Xu, Tsung-Han Wu, Yu Zhou, [19] Alexander Kirillov, Eric Mintun, Nikhila Ravi, Hanzi
Liliane Momeni, Rishi Hazra, Shuangrui Ding, Sagar Mao, Chloe Rolland, Laura Gustafson, Tete Xiao,
Vaze, Francois Porcher, Feng Li, Siyuan Li, Aishwarya Spencer Whitehead, Alexander C Berg, Wan-Yen Lo,
Kamath,HoKeiCheng,PiotrDolla´r,NikhilaRavi,Kate Piotr Dolla´r, and Ross Girshick. Segment anything. In
Saenko, Pengchuan Zhang, and Christoph Feichtenhofer. IEEE/CVFInternationalConferenceonComputerVision
Sam 3: Segment anything with concepts, 2025. URL (ICCV), pages 4015–4026, 2023.
https://arxiv.org/abs/2511.16719. [20] Yecheng Jason Ma, William Liang, Guanzhi Wang, De-
[8] Yevgen Chebotar, Ankur Handa, Viktor Makoviychuk, AnHuang,OsbertBastani,DineshJayaraman,YukeZhu,
Miles Macklin, Jan Issac, Nathan Ratliff, and Dieter Linxi Fan, and Anima Anandkumar. Eureka: Human-
Fox. Closing the sim-to-real loop: Adapting simulation level reward design via coding large language models.
randomization with real world experience. In 2019 arXiv preprint arXiv:2310.12931, 2023.
International Conference on Robotics and Automation [21] Alexander Mathis, Pranav Mamidanna, Kevin M Cury,
(ICRA), pages 8973–8979. IEEE, 2019. Taiga Abe, Venkatesh N Murthy, Mackenzie Weygandt
[9] Gheorghe Comanici, Eric Bieber, Mike Schaekermann, Mathis, and Matthias Bethge. Deeplabcut: markerless
Ice Pasupat, Noveen Sachdeva, Inderjit Dhillon, Marcel pose estimation of user-defined body parts with deep
Blistein, Ori Ram, Dan Zhang, Evan Rosen, et al. Gem- learning. Nature neuroscience, 21(9):1281–1289, 2018.
ini 2.5: Pushing the frontier with advanced reasoning, [22] Fabio Muratore, Fabio Ramos, Greg Turk, Wenhao Yu,
multimodality, long context, and next generation agentic Michael Gienger, and Jan Peters. Robot learning from

randomized simulations: A review. Frontiers in Robotics [35] Thadda¨us Wiedemer, Yuxuan Li, Paul Vicol, Shixi-
and AI, 9:799893, 2022. ang Shane Gu, Nick Matarese, Kevin Swersky, Been
[23] Shivansh Patel, Xinchen Yin, Wenlong Huang, Shubham Kim, Priyank Jaini, and Robert Geirhos. Video models
Garg, Hooshang Nayyeri, Li Fei-Fei, Svetlana Lazebnik, are zero-shot learners and reasoners. arXiv preprint
andYunzhuLi. Areal-to-sim-to-realapproachtorobotic arXiv:2509.20328, 2025.
manipulation with vlm-generated iterative keypoint re- [36] Albert Yu, Adeline Foote, Raymond Mooney, and
wards. arXiv preprint arXiv:2502.08643, 2025. RobertoMart´ın-Mart´ın.Naturallanguagecanhelpbridge
[24] Xue Bin Peng, Marcin Andrychowicz, Wojciech the sim2real gap. In Robotics: Science and Systems
| Zaremba, | and | Pieter Abbeel. | Sim-to-real | transfer | of  | (RSS), 2024. |     |     |     |
| -------- | --- | -------------- | ----------- | -------- | --- | ------------ | --- | --- | --- |
robotic control with dynamics randomization. In 2018 [37] Brianna Zitkovich, Tianhe Yu, Sichun Xu, Peng Xu,
| IEEE | international | conference | on robotics | and | automa- |           |                     |                |        |
| ---- | ------------- | ---------- | ----------- | --- | ------- | --------- | ------------------- | -------------- | ------ |
|      |               |            |             |     |         | Ted Xiao, | Fei Xia, Jialin Wu, | Paul Wohlhart, | Stefan |
tion (ICRA), pages 3803–3810. IEEE, 2018. Welker, Ayzaan Wahid, et al. Rt-2: Vision-language-
[25] Kevin Qiu and Marek Cygan. Debate2create: Robot co- actionmodelstransferwebknowledgetoroboticcontrol.
design via large language model debates. arXiv preprint In Conference on Robot Learning, pages 2165–2183.
| arXiv:2510.25850, |                | 2025. |            |           |            | PMLR, 2023. |     |     |     |
| ----------------- | -------------- | ----- | ---------- | --------- | ---------- | ----------- | --- | --- | --- |
| [26] Kevin        | Qiu, Władysław |       | Pałucki,   | Krzysztof | Ciebiera,  |             |     |     |     |
| Paweł             | Fijałkowski,   | Marek | Cygan, and | Łukasz    | Kucin´ski. |             |     |     |     |
Robomorph:Evolvingrobotmorphologyusinglargelan-
| guage | models. | arXiv preprint | arXiv:2407.08626, |     | 2024. |     |     |     |     |
| ----- | ------- | -------------- | ----------------- | --- | ----- | --- | --- | --- | --- |
[27] FabioRamos,RafaelCarvalhaesPossas,andDieterFox.
Bayessim:adaptivedomainrandomizationviaprobabilis-
| tic                    | inference for  | robotics     | simulators.             | arXiv               | preprint   |     |     |     |     |
| ---------------------- | -------------- | ------------ | ----------------------- | ------------------- | ---------- | --- | --- | --- | --- |
| arXiv:1906.01728,      |                | 2019.        |                         |                     |            |     |     |     |     |
| [28] ROS-Industrial    |                | Consortium.  | sw urdf                 | exporter:           | Solid-     |     |     |     |     |
| works                  | to urdf        | exporter.    | https://wiki.ros.org/sw |                     | urdf       |     |     |     |     |
| exporter,              | 2023.          | ROS Wiki.    | Accessed:               | 2026-01-28.         |            |     |     |     |     |
| [29] Sasˇa             | Singer and     | John Nelder. | Nelder-mead             |                     | algorithm. |     |     |     |     |
| Scholarpedia,          |                | 4(7):2928,   | 2009.                   |                     |            |     |     |     |     |
| [30] Arman             | Tekinalp,      | Seung        | Hyun Kim,               | Yashraj             | Bhosale,   |     |     |     |     |
| Tejaswin               | Parthasarathy, | Noel         | Naughton,               | Ali Albazroun,      |            |     |     |     |     |
| Rahul                  | Joon, Songyuan | Cui,         | Ilia Nasiriziba,        | Maximilian          |            |     |     |     |     |
| Sto¨lzle,              | Chia-Hsien     | (Cathy)      | Shih, and               | Mattia              | Gazzola.   |     |     |     |     |
| Gazzolalab/pyelastica, |                | 2024.        | URL                     | https://doi.org/10. |            |     |     |     |     |
5281/zenodo.7658871.
| [31] Josh     | Tobin, Rachel        | Fong,            | Alex Ray,         | Jonas Schneider,   |          |     |     |     |     |
| ------------- | -------------------- | ---------------- | ----------------- | ------------------ | -------- | --- | --- | --- | --- |
| Wojciech      | Zaremba,             | and              | Pieter Abbeel.    | Domain             | ran-     |     |     |     |     |
| domization    | for                  | transferring     | deep neural       | networks           | from     |     |     |     |     |
| simulation    | to the               | real world.      | In IEEE/RSJ       | International      |          |     |     |     |     |
| Conference    | on                   | Intelligent      | Robots and        | Systems            | (IROS),  |     |     |     |     |
| pages         | 23–30, 2017.         |                  |                   |                    |          |     |     |     |     |
| [32] Pauli    | Virtanen,            | Ralf Gommers,    | Travis            | E Oliphant,        | Matt     |     |     |     |     |
| Haberland,    | Tyler                | Reddy,           | David Cournapeau, |                    | Evgeni   |     |     |     |     |
| Burovski,     | Pearu                | Peterson,        | Warren Weckesser, |                    | Jonathan |     |     |     |     |
| Bright,       | et al.               | Scipy 1.0:       | fundamental       | algorithms         | for      |     |     |     |     |
| scientific    | computing            | in python.       | Nature            | methods,           | 17(3):   |     |     |     |     |
| 261–272,      | 2020.                |                  |                   |                    |          |     |     |     |     |
| [33] Hesheng  | Wang,                | Weidong          | Chen, Xingjian    | Yu, Tao            | Deng,    |     |     |     |     |
| Xiaoqi        | Wang,                | and Rolf         | Pfeifer.          | Visual servoing    | of       |     |     |     |     |
| soft          | robot manipulator    | in               | constrained       | environments       | with     |     |     |     |     |
| an            | adaptive controller. |                  | IEEE/ASME         | Transactions       | on       |     |     |     |     |
| Mechatronics, |                      | 22(1):41–50,     | 2017.             |                    |          |     |     |     |     |
| [34] Jason    | Wei, Xuezhi          | Wang,            | Dale Schuurmans,  |                    | Maarten  |     |     |     |     |
| Bosma,        | Fei Xia,             | Ed Chi,          | Quoc V            | Le, Denny          | Zhou,    |     |     |     |     |
| et            | al. Chain-of-thought |                  | prompting         | elicits reasoning  | in       |     |     |     |     |
| large         | language             | models. Advances | in                | neural information |          |     |     |     |     |
| processing    | systems,             | 35:24824–24837,  |                   | 2022.              |          |     |     |     |     |

Table of Contents
A Experimental Setup......................................................................................12
A.1 Finger Platform..........................................................................................12
A.2 Tentacle Platform.........................................................................................12
A.3 Compute Resources.......................................................................................12
A.4 Wall-Clock Timing.......................................................................................12
B Simulation Model Details................................................................................12
B.1 Finger Model (MuJoCo)..................................................................................12
B.2 Tentacle Model (PyElastica)...............................................................................12
C Parameter Bounds........................................................................................12
C.1 Finger Platform (MuJoCo)................................................................................12
C.2 Tentacle Platform (PyElastica).............................................................................12
D Evaluation Protocol.......................................................................................12
E Baseline Implementation.................................................................................13
E.1 Bayesian Optimization (BO)...............................................................................13
E.2 CMA-ES.................................................................................................14
E.3 Nelder-Mead.............................................................................................14
E.4 Golden-CD...............................................................................................14
E.5 Random Search...........................................................................................14
F VLM Pipeline..............................................................................................14
F.1 Prompt Templates.........................................................................................14
F.2 Cost and Latency Analysis ................................................................................ 15
F.3 VLM Inference Settings...................................................................................15
F.4 Confidence Calibration....................................................................................15
F.5 VLM Reasoning Examples................................................................................16
G SAM3 Perception.........................................................................................16
G.1 Segmentation Reliability..................................................................................16
G.2 Text Prompts.............................................................................................16
G.3 Fallback Strategy.........................................................................................16
H Extended Results.........................................................................................16
H.1 Training Convergence.....................................................................................16
H.2 Per-Seed Training Error...................................................................................16
H.3 Per-Seed Holdout Error...................................................................................17
H.4 Per-Holdout Error Breakdown.............................................................................17
H.5 Ablation Per-Seed Results.................................................................................18
H.6 Active Learning Amplitude Trajectories....................................................................19
H.7 sim2sim Parameter Recovery............................................................................19
H.8 Parameter Trajectories....................................................................................20
I Comparison with Black-Box Optimization.............................................................20
J Deployment Guidelines...................................................................................21

APPENDIXA APPENDIXB
EXPERIMENTALSETUP SIMULATIONMODELDETAILS
A. Finger Platform A. Finger Model (MuJoCo)
The finger is 3D-printed from PLA and mounted on alu-
TheMuJoCofingermodelwasgeneratedfromaSolidWorks
minum extrusion. Two Dynamixel XC330-T288-T motors
CAD assembly using the following pipeline:
driveitthroughBowdencables.TheMCPjointisantagonisti-
1) Design finger assembly in SolidWorks with proper joint
cally driven for flexion and extension, while the PIP and DIP
definitions
joints are coupled and returned by an elastic string. A visual
2) ExporttoURDFusingsw urdf exporter[28],aROSplu-
marker on the fingertip enables tracking. Video is captured
gin that converts SolidWorks assemblies to URDF format
with a Logitech BRIO at 1920×1080 and 30fps.
with automatic mesh export
B. Tentacle Platform 3) Convert URDF to MJCF (MuJoCo XML) using the
urdf2mjcf library [18]
Thetentacleismold-castfromDragonSkin10Slowsilicone
4) Manually tune default physics parameters (damping, fric-
andattachedtoaDynamixelXW430-T200Rmotor.Theentire
tion) to approximate real behavior
assembly is fixed to the side of a water tank, with the tentacle
The baseline profile uses hand-tuned default values chosen
submergedforunderwaterexperiments.Forin-airexperiments,
to produce qualitatively similar motion. For experiments, ini-
video is captured with a Logitech BRIO at 640×480 and
tial parameters are randomly sampled from bounds for each
25fps. For underwater experiments, video is captured with a
training seed (see Section IV-C).
GoPro Hero 6 at 1920×1080 and 120fps (Superview FOV).
C. Compute Resources B. Tentacle Model (PyElastica)
Table III lists the hardware and software used for all The PyElastica tentacle model uses a Cosserat rod formu-
experiments. lation with 60 discretization elements along the rod length.
Actuation is applied as a muscle torque at the base element.
TABLE III: Compute resources.
The model includes perpendicular and tangential fluid drag
Component Specification forces and Rayleigh damping for numerical stability.
Thebaselineprofileusesmaterialpropertiesestimatedfrom
CPU Intel Core i7-10700K
RAM 32 GB DDR4 manufacturer datasheets for DragonSkin 10 Slow silicone
GPU (SAM3) NVIDIA A100 40GB (Shore 10A hardness, ρ ≈ 1050 kg/m3, E ≈ 0.2 MPa). For
VLM Google Gemini 2.5 Pro experiments, initial parameters are randomly sampled from
OS Ubuntu 22.04 LTS
bounds for each training seed.
D. Wall-Clock Timing APPENDIXC
PARAMETERBOUNDS
Table IV breaks down per-iteration wall-clock time for the
tentacle platform. Hardware capture, simulation, and SAM3 A. Finger Platform (MuJoCo)
segmentationareconstantacrossallmethods;theonlyvariable
TableVliststhe6parameterstunedforthefinger,spanning
is the optimizer step. VID2SID adds ∼11s of VLM API
physics properties (friction, damping, inertia, density) and
latency per iteration, while black-box optimizers finish in
controlinputs(jointamplitudes).Nominalvaluesreflecthand-
under 1s.
tuned baseline estimates; experiments initialize by sampling
TABLE IV: Per-iteration wall-clock time (tentacle platform).
uniformly within bounds.
Shared components (hardware capture: 15s, simulation: 8s,
SAM3: 12s) total 35s for all methods. VID2SID adds 11s B. Tentacle Platform (PyElastica)
VLM inference (28% overhead), keeping total calibration
Table VI shows the body, environment, and control pa-
under 10 minutes.
rameter bounds for the tentacle platform. Nominal values are
VID2SID Baselines estimatedfrommanufacturerdatasheets;experimentsinitialize
by sampling uniformly within bounds. During in-air calibra-
Shared components 35s 35s
tion,onlybodyparametersaretuned;environmentparameters
Optimizer/VLM 11s <1s
become active in the underwater setting. Table VII lists the
Total per iteration 46s 36s
environment bounds used for the underwater stress test, with
10-iteration calibration 7.7min 6.0min
body parameters frozen from the in-air experiment.
The 28% per-iteration overhead translates to ∼1.7 minutes
APPENDIXD
additional wall-clock time for a full 10-iteration calibration
EVALUATIONPROTOCOL
run.Thisoverheadisoffsetbyeliminatingthehyperparameter
tuning that black-box methods typically require offline. Our evaluation captures two distinct sources of variance:

TABLE V: Parameter bounds for the finger platform.
Parameter Min Max Nominal Description
Friction loss 0 150 50 Joint dry friction torque (Nm)
Damping 10 200 100 Velocity-dependent viscous damping
Armature 0.1 5.0 1.0 Rotor inertia added to each joint
Link density 1.0 20.0 5.0 Density of body geometries (kg/m3)
MCP amplitude 0 60 10 MCP joint oscillation amplitude (deg)
PIP amplitude 0 60 10 PIP/DIP joint oscillation amplitude (deg)
TABLE VI: Parameter bounds for the tentacle platform (in-air calibration).
Parameter Min Max Nominal Description
Body parameters
Young’s modulus 5×103 5×106 2×105 Rod stiffness (Pa)
Rod density 500 5000 1050 Material density (kg/m3)
Poisson’s ratio 0.2 0.5 0.5 Lateral-to-axial strain ratio
Damping constant 0 100 3.0 Linear (Rayleigh) damping coefficient
Environment parameters
Perpendicular drag 0 50 1.0 Perpendicular fluid drag coefficient
Tangential drag 0 50 0.1 Tangential fluid drag coefficient
Control parameters
Motor amplitude 0.2 1.0 1.0 Oscillation amplitude (rad), tuned via active learning
Motor frequency – – 0.15 Fixed during training; holdouts use 0.15 and 0.5Hz
TABLE VII: Hydrodynamic environment parameter bounds for the underwater tentacle stress test. Body parameters are frozen
from the in-air experiment.
Parameter Min Max Nominal Description
Fluid density 0 2000 1000 Surrounding fluid density (kg/m3)
Perpendicular drag 0 100 10 Perpendicular fluid drag coefficient
Tangential drag 0 100 10 Tangential fluid drag coefficient
TABLE VIII: Holdout control profiles for each platform.
Algorithmicvariance(trainingseeds).Weruneachmethod
Finger profiles vary joint amplitudes with fixed frequencies
with3differentrandomseeds.Theseedcontrolsinitialparam-
(f =0.3Hz,f =0.35Hz,phaseoffset=45◦).Tentacleprofiles
eter sampling for all methods, the stochastic optimizer state 0 1
vary amplitude and frequency.
for CMA-ES and BO, and the VLM sampling for VID2SID.
Hardware variance (execution repeatability). For each Finger Tentacle
trained parameter configuration, we execute 3 independent (A 0 , A 1 ) (A, f)
hardwaretrialstocapturemotorvariability,materialhysteresis, H1 50◦, 50◦ 0.9rad, 0.5Hz
temperature effects, and camera timing jitter. H2 50◦, 8◦ 0.9rad, 0.15Hz
H3 8◦, 50◦ 0.3rad, 0.5Hz
Reporting convention. Main results (Table I) report mean
H4 8◦, 8◦ 0.3rad, 0.15Hz
± std over the N =3 training seeds. For each training seed,
the holdout error is the mean over 4 holdouts × 3 hardware
repeats (12 datapoints), giving 36 holdout datapoints per APPENDIXE
methodanddomain.Thereporteduncertaintythereforereflects BASELINEIMPLEMENTATION
sensitivitytorandominitializationandoptimizerstochasticity, All baselines follow the same evaluation protocol. Each
not per-trial hardware noise. When needed, we additionally methodrunsfor10iterationsperseedacross3trainingseeds,
report raw hardware-repeat variability in supplementary anal- and the best iteration is selected for holdout evaluation.
yses.
A. Bayesian Optimization (BO)
Isolating effects. To isolate algorithmic vs. hardware ef-
fects, we select the best-performing iteration from each train- We use scikit-learn’s Gaussian Process implementa-
ing seed independently, then evaluate each on all 4 holdout tion with:
controls with 3 hardware repeats. This ensures that hardware • Surrogate model: Gaussian Process with Mate´rn 5/2 kernel
variance does not contaminate training seed selection. • Acquisition function: Expected Improvement (EI)
Holdout profiles (H1–H4). Table VIII specifies the control • Initial points: 3 random samples before GP fitting
parametersforeachholdoutprofile.Bothplatformsusea2×2 • Kernel hyperparameters: optimized via marginal likelihood
factorial design spanning corners of the control space. • Bounds: normalized to [0,1] per dimension

B. CMA-ES
You are an expert in robotics sim-to-real transfer
We use the cma Python package with: and dynamic calibration. Compare the MuJoCo
simulation against a real hardware capture to
• Initial σ: 0.3 (normalized parameter space) diagnose dynamic mismatches. Use visual cues
• Population size: 4+⌊3ln(d+1)⌋ where d = dimension plus the history table to reason about parameter
updates. Treat amp_deg1 as a controllable probe
• Bounds handling: reflection at boundaries
: vary it (within bounds) to expose differences
• Termination: 10 iterations (not function evaluations) in frictionloss, damping, armature, and density,
Because CMA-ES is population-based, it evaluates multi- not just to cosmetically match one clip. The
real hardware clip is ground truth; the
ple candidates per iteration. We count each full population
simulation clip is what you are tuning.
evaluation as one “iteration” for fair comparison, so CMA-ES
uses more total function evaluations than other methods. This
2) User Prompt Structure: Each iteration appends the
accounting favors CMA-ES, making our comparisons against
current parameter profile, metrics, bounds, and history in
VID2SID conservative.
delimited sections. A finger example is shown below.
C. Nelder-Mead [VIDEO: simulation.mp4]
[VIDEO: real.mp4]
We use scipy.optimize.minimize with:
--- CANDIDATE PROFILE (JSON) ---
• Initial simplex: scipy default construction from the initial {"frictionloss": 50.0, "damping": 100.0,
point "armature": 1.0, "density": 5.0, "amp_deg1": 30.0}
• Reflection/expansion/contraction coefficients: default (1, 2,
--- METRICS (JSON) ---
0.5)
{"mean_abs_px": 32.1}
• Bounds handling: parameter values clamped to the feasible
region at each evaluation --- PARAMETER BOUNDS ---
frictionloss: [0, 150]
• Termination: 10 function evaluations damping: [10, 200]
armature: [0.1, 5.0]
density: [1.0, 20.0]
D. Golden Section / Coordinate Descent (Golden-CD)
amp_deg1: [0, 60]
This method performs sequential 1D optimization along
--- PARAMETER HISTORY ---
each parameter axis using golden section search with Iter | frictionloss | damping | error_px
tolerance-based convergence. The method cycles through all 1 | 30.0 | 120.0 | 52.1
2 | 50.0 | 100.0 | 45.2
parameters, distributing the total budget of 10 evaluations
across dimensions. Its deterministic nature yields the most --- TASK ---
consistent finger performance (std=0.2 px across seeds). 1. Describe key discrepancies between sim and real.
2. Propose updated values for all parameters.
E. Random Search --- OUTPUT JSON SCHEMA (strict) ---
{
Wedraw10independentsamplesuniformlywithinparame- "analysis": "Brief summary of mismatch",
"parameter_recommendations": [
ter bounds per seed and select the best for holdout evaluation,
{"name": "damping",
with no sequential refinement. Despite its simplicity, Random "current_value": 100.0,
achieved competitive performance on the tentacle, suggesting "suggested_value": 70.0,
"reason": "..."}
that the objective landscape contains multiple good local
],
optima. "confidence": 0.75,
"additional_notes": "..."
}
APPENDIXF
VLMPIPELINE
3) Example VLM Response:
A. Prompt Templates {"analysis": "Sim finger moves faster and settles
more quickly. Real finger oscillates more.",
At each iteration the VLM receives a structured prompt "parameter_recommendations": [
containing the system instruction, current parameter values, {"name": "damping", "current_value": 100.0,
"suggested_value": 70.0,
error metrics, parameter bounds, iteration history, and two
"reason": "Less damping allows more oscillation,
videos(simulationandreal).Simplifiedversionsoftheprompt matching real settling behavior."},
components are shown below. Full templates are available in {"name": "armature", "current_value": 1.0,
"suggested_value": 1.5,
the supplementary code.
"reason": "More inertia slows the motion to
1) System Prompt: The system prompt is a single instruc- match the real finger."}],
"confidence": 0.75,
tion paragraph. The version shown is for the finger platform;
"additional_notes": "Other params unchanged."}
the tentacle variant substitutes PyElastica-specific terms.

B. Cost and Latency Analysis Usingdefaultdecodingsettingsmeansthatstochasticityacross
seeds arises solely from the VLM’s sampling distribution,
We use Google Gemini 2.5 Pro for VLM-based parameter
not from deliberate prompt or temperature variation. This
recommendations.TableIXsummarizestheper-iterationtoken
simplifies reproducibility. Any practitioner with API access to
usage and costs based on Gemini API pricing [4].
Gemini2.5Procanreplicateoursetupwithouthyperparameter
Token estimation per iteration.
search over inference settings.
• System prompt: ∼200 tokens
• User prompt (parameters, bounds, metrics), ∼300 tokens D. Confidence Calibration
• Iteration history (averaged over 10 iterations), ∼500 tokens
We analyze whether the VLM’s self-reported confidence
• Videos (2 × 10s at 1fps × 258 tokens/frame), ∼5,200
scores predict actual recommendation success. For each iter-
tokens
ation, we extract the confidence score from the VLM output
• Total input, ∼6,200 tokens/iteration
and measure whether the recommendation reduced error.
• Output (JSON with analysis and recommendations), ∼600
1) Methodology: We analyze n = 106 VLM recom-
tokens/iteration
mendations pooled across both platforms, both experimental
TABLE IX: VLM cost analysis for Gemini 2.5 Pro. A full conditions (sim2sim and sim2real), 3 seeds each, and 9
10-iteration calibration run costs $0.14, negligible relative to iterationsperseedwithvalidbefore/aftererrormeasurements.
hardware and compute time. We exclude 2 outlier cases where the initial simulation was
catastrophically unstable (error >100 px), as these represent
Component Tokens Cost (USD)
diagnostic recovery rather than normal optimization.
Input (per iteration) 6,200 $0.008 Arecommendationiscountedasasuccessiferrordecreased
Output (per iteration) 600 $0.006
after applying it. We measure precision at threshold τ as the
Per iteration 6,800 $0.014 success rate among recommendations with confidence ≥τ.
Per training run (10 iter) 68,000 $0.14 2) Results: Figure 7 shows recommendation success rate
Per experiment (3 seeds) 204,000 $0.42
as a function of confidence threshold τ. For each threshold,
we compute the fraction of recommendations with confidence
Latency breakdown. At Gemini 2.5 Pro’s output speed of ≥ τ that reduced error. Success rate increases monotonically
151.1 tokens/second [4], generating 600 output tokens takes from 52% at τ=0.6 (n=106) to 89% at τ=0.9 (n=19). Only
∼4.0 seconds. Combined with input processing and network 7 recommendations have confidence below 0.7, and none of
latency (∼7.2 seconds), total VLM inference time is ∼11.2 them reduced error. While the small sample size warrants
seconds per iteration, comparable to the real-world capture caution, this directional finding suggests that low confidence
time (10 seconds) and SAM3 segmentation (12.5 seconds). serves as a useful failure signal.
Pricing notes. Costs are based on Gemini 2.5 Pro standard
tier pricing at $1.25/1M input tokens and $10.00/1M output
tokens (for prompts ≤200k tokens). Video tokens are esti-
mated using Gemini’s image tokenization rate of 258 tokens
per frame at 1fps sampling.
C. VLM Inference Settings
Table X lists the inference settings used for all VID2SID
experiments. We use the default Gemini 2.5 Pro configuration
without any task-specific tuning. All settings are held fixed
acrossseeds,domains(finger,tentacle,water),andexperimen-
tal conditions (sim2sim and sim2real).
TABLE X: VLM inference settings. All values are Gemini
Fig. 7: VLM recommendation success rate by confidence
2.5 Pro defaults, held fixed across every seed, domain, and
threshold.Higherconfidencereliablypredictsbetteroutcomes.
experimental condition.
At confidence ≥ 0.9, recommendations succeed 89% of the
Setting Value time. The red dashed line indicates random chance (50%).
Model Google Gemini 2.5 Pro 3) Interpretation: TheVLMexhibitswell-calibrateduncer-
Temperature 1.0 (default)
tainty at the high-confidence end. When it reports 90% confi-
Top-P 0.95 (default)
dence, the observed success rate is 89%. At lower confidence
Top-K 64 (default)
Max output tokens 65,536 levels the VLM is overconfident (expected 70–80%, observed
Max input tokens 1,048,576 36–53%), but low confidence still serves as a reliable failure
Safety filters Disabled signal.
System instruction Fixed (Appendix F)
This calibration has practical implications.

1) Selective automation. High-confidence recommendations Outcome. The VLM correctly linked excessive tip excursion
(≥0.9) can be applied automatically with high reliability. to insufficient drag and proposed targeted updates. Unlike
2) Human-in-the-loop. Low-confidence iterations can be black-box optimizers, the rationale explains which physical
flagged for manual review. mismatch motivated each change.
3) Early stopping. Consecutive low-confidence iterations d) Takeaways.: These examples reveal consistent pat-
may indicate that the optimizer has reached a difficult terns in VLM reasoning.
region or a local minimum. • Strength. The VLM reliably identifies qualitative dynamics
Theoverallsuccessrateacrossallrecommendationsis52%, mismatches (over-damped, under-damped, amplitude mis-
which may appear low but is expected. Near convergence the match) from video.
optimization landscape flattens, and even correct parameter • Weakness. It struggles to estimate optimal parameter mag-
directionsmaytemporarilyincreaseerrorduetomeasurement nitudes, especially near convergence where small changes
noiseandnonlinearparameterinteractions.Whenrestrictedto dominate.
above-median-error iterations per setting (where the gradient • Implication. Recommendations are most reliable for large
signal is stronger), the success rate rises to 62–77%. corrections early in optimization. Near convergence, more
conservative updates or human review may be warranted.
E. VLM Reasoning Examples
APPENDIXG
We present three VLM reasoning examples that illustrate SAM3PERCEPTION
a successful correction, a failure case, and cross-platform
A. Segmentation Reliability
generalization.
TableXIreportssegmentationsuccessratesbyprompttype.
a) Example 1: Successful Large Correction.: Finger
Text prompts achieve 97.2% success with no manual anno-
sim2real,Seed2,Iteration1→2.Error:50.1px→20.7px
tation required, enabling fully automated perception. Point
(59% improvement).
prompts achieve the highest rate (98.5%) but require a seed
Analysis: “The simulation finger is significantly slower point per video.
and more heavily damped than the real hardware. The
TABLEXI:SAM3segmentationsuccessratebyprompttype.
simulated motion appears sluggish with a larger, slower
trajectory.”
Recommendations: frictionloss: 143 → 25; damping: Prompt Type Success (%) Manual Annotation
190 → 30; armature: 0.38 → 0.8; density: 2.6 → 5.0;
Text 97.2 None
amp deg0: 38 → 25; amp deg1: 35 → 30. Confidence: Point 98.5 Seed point
0.7
ROI 94.1 Bounding box
Outcome. The VLM correctly identified over-damping as
the primary mismatch. Despite moderate confidence (0.7), B. Text Prompts
reducing friction and damping led to a 59% error reduction. For the tentacle, we use the text prompt “the white tri-
b) Example 2: Confident Failure.: Finger sim2real, angular tentacle”, chosen by visual inspection of a single
Seed 1, Iteration 2→3. Error: 11.4 px → 22.5 px (97% calibration frame and reused without modification across all
degradation). seeds and experiments. SAM3 segmentation is used only for
the tentacle. The finger relies on marker-based tip tracking
Analysis:“Thesimulationnowexhibitsunderdampedbe-
havior with visible overshoot compared to the real finger. (Section III-D).
The simulated motion is too fast and exceeds the target
C. Fallback Strategy
trajectory.”
Recommendations:damping:25→65;armature:0.8→ If text segmentation fails (empty mask on first frame), the
1.8;frictionloss:5→15;density:2.0→4.0;amp deg0: pipeline falls back to a point prompt at the image center. If
28 → 20; amp deg1: 35 → 27. Confidence: 0.85 that also fails, the error is logged and the iteration is skipped.
Outcome. The VLM’s visual diagnosis was coherent, but APPENDIXH
the recommendations overcorrected, nearly doubling the er- EXTENDEDRESULTS
ror. High confidence (0.85) despite failure shows that visual
This section provides the per-seed raw data underlying the
coherence alone does not guarantee optimization success.
main results in Table I.
c) Example 3: Tentacle Cross-Platform Reasoning.:
Tentacle sim2real (in-air). Error: 58.2 px → 52.1 px (10% A. Training Convergence
improvement). Figure 8 shows training error over the 10-iteration budget
for all methods on both platforms.
Analysis: “...larger tip excursion compared to the real
hardware...Toaddresstheamplitudemismatchandslight B. Per-Seed Training Error
overshoot,Iwillreducethemotoramplitudeandincrease
TablesXIIandXIIIreportthebest(minimum)trainingerror
drag...”
Recommendations:A:0.40→0.38;C :3.0→4.0;C : achieved within the 10-iteration budget for each method and
⊥ ∥
0.60 → 0.70; γ: 60 → 65. Confidence: 0.8 seed.

Fig. 8: Training convergence across methods. Top row: finger sim2real. Bottom row: tentacle sim2real. Bold lines show
mean error; shaded regions show ±1 std; thin traces show individual seeds. Dots mark the best mean iteration. VID2SID
reaches low error within 5 iterations on both platforms, matching or exceeding the convergence speed of black-box baselines.
TABLE XII: Finger sim2real: best training error (px) within 10 iterations per seed. Best mean in bold, second-best
underlined.
|     |     |     | Method      |     |        | Seed 1 | Seed 2 | Seed | 3 Mean |     | Std  |     |     |     |
| --- | --- | --- | ----------- | --- | ------ | ------ | ------ | ---- | ------ | --- | ---- | --- | --- | --- |
|     |     |     | Random      |     |        | 7.3    | 11.8   | 5.6  |        | 8.3 | 3.2  |     |     |     |
|     |     |     | Nelder-Mead |     |        | 24.9   | 46.2   | 5.0  | 25.4   |     | 20.6 |     |     |     |
|     |     |     | Golden-CD   |     |        | 21.0   | 26.2   | 1.4  | 16.2   |     | 13.1 |     |     |     |
|     |     |     | BO          |     |        | 12.0   | 12.9   | 5.6  | 10.2   |     | 4.0  |     |     |     |
|     |     |     | CMA-ES      |     |        | 4.1    | 34.2   | 3.4  | 13.9   |     | 17.6 |     |     |     |
|     |     |     | VID2SID     |     | (Ours) | 10.3   | 10.6   | 5.0  |        | 8.6 | 3.2  |     |     |     |
TABLE XIII: Tentacle sim2real: best training error (px) within 10 iterations per seed. Best mean in bold, second-best
underlined.
|     |     |     | Method |     |     | Seed 1 | Seed 2 | Seed | 3 Mean |     | Std |     |     |     |
| --- | --- | --- | ------ | --- | --- | ------ | ------ | ---- | ------ | --- | --- | --- | --- | --- |
|     |     |     | Random |     |     | 55.9   | 56.5   | 55.2 | 55.9   |     | 0.7 |     |     |     |
189.3†
|     |     |     | Nelder-Mead |     |        | 55.7 |      | 57.1 | 100.7 |     | 76.8 |     |     |     |
| --- | --- | --- | ----------- | --- | ------ | ---- | ---- | ---- | ----- | --- | ---- | --- | --- | --- |
|     |     |     | Golden-CD   |     |        | 54.0 | 73.0 | 56.6 | 61.2  |     | 10.3 |     |     |     |
|     |     |     | BO          |     |        | 55.1 | 58.4 | 55.0 | 56.2  |     | 1.9  |     |     |     |
|     |     |     | CMA-ES      |     |        | 54.5 | 67.0 | 54.8 | 58.8  |     | 7.1  |     |     |     |
|     |     |     | VID2SID     |     | (Ours) | 55.9 | 58.7 | 57.9 | 57.5  |     | 1.4  |     |     |     |
†Seed2divergedduetoanunstableinitialization(roddensity754kg/m3,motoramplitude0.97rad),causingNaNineveryiteration.Nelder-Mead’s
single-parametersimplexstepscouldnotescapethisbasin.
TABLEXV:Tentaclesim2real:per-seedholdouterror(px).
| C. Per-Seed | Holdout | Error   |              |     |         |             |      |      |          |             |     |             |     |     |
| ----------- | ------- | ------- | ------------ | --- | ------- | ----------- | ---- | ---- | -------- | ----------- | --- | ----------- | --- | --- |
|             |         |         |              |     |         |             | Best | mean | in bold, | second-best |     | underlined. |     |     |
| Tables      | XIV–XVI | provide | the per-seed |     | holdout | errors used |      |      |          |             |     |             |     |     |
±
tocomputethemean±stdinTableI.Eachvalueisthemean Method Seed 1 Seed 2 Seed 3 Mean Std
| over 4 holdout | controls |     | × 3 hardware | repeats | (12 | datapoints). |        |     |     |      |      |     |      |            |
| -------------- | -------- | --- | ------------ | ------- | --- | ------------ | ------ | --- | --- | ---- | ---- | --- | ---- | ---------- |
|                |          |     |              |         |     |              | Random |     |     | 55.3 | 56.0 |     | 51.6 | 54.3 ± 1.9 |
Nelder-Mead†
TABLEXIV:Fingersim2real:per-seedholdouterror(px). 54.3 – 60.3 57.3 ± 4.2
|     |     |     |     |     |     |     | Golden-CD |     |     | 50.4 | 49.5 |     | 60.2 | 53.4 ± 4.8 |
| --- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | ---- | ---- | --- | ---- | ---------- |
Eachvalueisthemeanover4holdouts×3hardwarerepeats.
|           |          |             |             |      |     |            | BO      |     |        | 77.1 | 54.5 |     | 55.8 | 62.4 ± 10.4 |
| --------- | -------- | ----------- | ----------- | ---- | --- | ---------- | ------- | --- | ------ | ---- | ---- | --- | ---- | ----------- |
| Best mean | in bold, | second-best | underlined. |      |     |            |         |     |        |      |      |     |      |             |
|           |          |             |             |      |     |            | CMA-ES  |     |        | 50.3 | 49.9 |     | 56.2 | 52.1 ± 2.9  |
|           |          |             |             |      |     |            | VID2SID |     | (Ours) | 48.8 | 49.9 |     | 60.5 | 53.0 ± 5.3  |
| Method    |          | Seed        | 1 Seed 2    | Seed | 3   | Mean ± Std |         |     |        |      |      |     |      |             |
†Seed2failedtoconverge(seeTableXIII);meancomputedoverN=2
±
| Random |     | 12.1 | 51.7 | 19.5 |     | 27.8 17.2 |     |     |     |     | seeds. |     |     |     |
| ------ | --- | ---- | ---- | ---- | --- | --------- | --- | --- | --- | --- | ------ | --- | --- | --- |
±
| Nelder-Mead |     | 14.2 | 22.2 | 15.3 |     | 17.2 3.5 |     |     |     |     |     |     |     |     |
| ----------- | --- | ---- | ---- | ---- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
±
Golden-CD 12.3 12.2 11.9 12.1 0.2 D. Per-Holdout Error Breakdown
±
| BO      |        | 14.4 | 14.5 | 19.5 |     | 16.1 2.4   |        |     |         |             |       |     |             |         |
| ------- | ------ | ---- | ---- | ---- | --- | ---------- | ------ | --- | ------- | ----------- | ----- | --- | ----------- | ------- |
|         |        |      |      |      |     | ±          | Figure |     | 9 shows | the holdout | error | for | each method | on each |
| CMA-ES  |        | 11.9 | 22.3 | 11.8 |     | 15.3 4.9   |        |     |         |             |       |     |             |         |
| VID2SID | (Ours) |      |      |      |     | 10.9 ± 6.3 |        |     |         |             |       |     |             |         |
8.2 4.9 19.5 holdout control profile (H1–H4), revealing which conditions
|     |     |     |     |     |     |     | are | most | challenging | and | how consistently |     | each | method per- |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | ----------- | --- | ---------------- | --- | ---- | ----------- |

Fig.9:Per-holdouterrorbreakdownforallmethodsacrossexperiments.Eachcellshowsmeanerrorover3seeds×3hardware
repeats (sim2real) or 3 seeds (sim2sim). VID2SID performs consistently well across holdout conditions, particularly excelling
on H2 and H3 for the finger, while black-box methods show more variable performance across holdouts.
TABLEXVI:Watertentacle(env-only,sharedbody):per-seed
|     |     |     |     | • Tentacle | sim2real. | H1 is significantly | harder than | other |
| --- | --- | --- | --- | ---------- | --------- | ------------------- | ----------- | ----- |
holdouterror(px).Bestmeaninbold,second-bestunderlined.
|     |     |     |     | holdouts | (all methods | >90 px). VID2SID | maintains | com- |
| --- | --- | --- | --- | -------- | ------------ | ---------------- | --------- | ---- |
Method Seed 1 Seed 2 Seed 3 Mean ± Std petitive performance across all holdouts.
|             |           |      |            | • Sim2sim | settings.       | All methods achieve | low error,  | con- |
| ----------- | --------- | ---- | ---------- | --------- | --------------- | ------------------- | ----------- | ---- |
| Random      | 80.5 76.7 | 71.2 | 76.1 ± 3.8 |           |                 |                     |             |      |
|             |           |      |            | firming   | that when model | misspecification    | is removed, | the  |
| Nelder-Mead | 84.4 77.3 | 80.4 | 80.7 ± 2.9 |           |                 |                     |             |      |
Golden-CD 82.2 73.2 77.9 77.8 ± 3.7 calibration problem becomes easier regardless of optimizer
| BO     | 71.7 71.8 | 71.5 | 71.7 ± 0.1 | choice. |     |     |     |     |
| ------ | --------- | ---- | ---------- | ------- | --- | --- | --- | --- |
| CMA-ES | 80.8 72.9 | 79.0 | 77.6 ± 3.4 |         |     |     |     |     |
VID2SID (Ours) 77.6 71.1 71.1 73.3 ± 3.1 E. Ablation Per-Seed Results
|     |     |     |     | Tables | XVII and XVIII | report the per-seed | holdout | errors |
| --- | --- | --- | --- | ------ | -------------- | ------------------- | ------- | ------ |
forms across test scenarios. underlying the ablation study (Figure 5). Each value is the
Key observations.
|     |     |     |     | mean holdout | error (px) | for the best training | iteration | of that |
| --- | --- | --- | --- | ------------ | ---------- | --------------------- | --------- | ------- |
• Finger sim2real. H1 is the most challenging holdout con- seed, averaged over 4 holdouts × 3 hardware repeats.
dition for all methods. VID2SID achieves the best perfor- Key observations. On the finger, seed 1 consistently achieves
manceonH1andH2,withparticularlystrongresultsonH2 low error across ablations (3.4–12.2 px), while seeds 2 and
(5.4 px vs. 10.6–13.5 px for baselines). 3 show higher variance. The w/o Video ablation uniformly

TABLEXVII:Fingersim2realablation:per-seedholdouterror(px).Eachcellisthemeanover4holdouts×3HWrepeats
for the best iteration of that seed. Best mean in bold, second-best underlined.
Ablation Seed 1 Seed 2 Seed 3 Mean ± Std
Full VID2SID 3.68 12.38 13.63 9.89 ± 4.42
w/o Active Learning 3.45 12.46 3.48 6.46 ± 4.24
w/o History 3.43 3.75 19.51 8.90 ± 7.51
w/o CoT 3.60 10.49 19.51 11.20 ± 6.52
w/o Video 12.24 17.05 20.04 16.44 ± 3.21
TABLE XVIII: Tentacle sim2real ablation: per-seed holdout error (px). Best mean in bold, second-best underlined.
Ablation Seed 1 Seed 2 Seed 3 Mean ± Std
Full VID2SID 60.26 50.30 66.21 58.92 ± 6.56
w/o Active Learning 32.24 37.08 37.59 35.64 ± 2.41
w/o History 37.80 37.04 32.59 35.81 ± 2.30
w/o CoT 49.29 55.96 33.03 46.09 ± 9.63
w/o Video 33.07 41.70 35.63 36.80 ± 3.62
TABLE XX: Finger sim2real: VLM-recommended joint
degrades all three seeds (>12.2 px), confirming that video
amplitudes (deg) per iteration. Bounds: [0, 60]. Both joints
input is genuinely beneficial when perception is clean.
maintain substantial amplitude throughout optimization.
On the tentacle, removing any single component improves
mean holdout error by 22–40%, indicating that components
Iteration
interfere with each other under noisy perception. We attribute Seed Joint 1 2 3 4 5 6 7 8 9 10 Min Mean
this to a noise-propagation chain.
MCP 25 18 28 20 24 20 23 19 18 19 18 21
1) Perception noise. SAM3 centerline jitter (∼3–5 px) cor- 1 PIP 34 25 35 27 30 26 30 26 25 27 25 28
rupts the video signal that the VLM uses for reasoning.
MCP 38 25 21 28 35 24 35 39 25 22 21 29
2) History anchoring.Iterationhistorypropagatesearlymis- 2
PIP 35 30 24 33 40 28 40 46 29 26 24 33
takesfromnoisyobservations,anchoringtheVLMtopoor
MCP 8 40 28 45 12 18 10 22 10 25 8 22
directions. 3
PIP 6 35 25 40 10 16 7 18 8 22 6 19
3) Control confounding. Active learning changes the control
signal between iterations, further confounding the VLM’s
Keyobservations.Noseedoneitherplatformcollapsestothe
frame-level comparisons.
minimum amplitude bound. Tentacle amplitudes stay above
Videoandchain-of-thoughtaddvaluewhenperceptionisclean
0.31rad(lowerbound0.2),withseed-averagedmeansof0.45–
(finger),whilehistoryandactivelearningintroduceconfounds
0.84 rad. Finger amplitudes show non-monotonic exploration.
even there; on the tentacle, all four channels add noise. This
For instance, seed 3 alternates between low (8–10◦) and
interaction effect, rather than any single component failure,
high (40–45◦) amplitudes, consistent with the VLM actively
explains why the full configuration underperforms on the
probing different motion regimes. Two safeguards prevent
tentacle while excelling on the finger. Section VI discusses
degeneracy.First,minimumamplitudebounds(SectionIII-F3)
the resulting practical guideline.
keep motions informative. Second, holdout evaluation uses
F. Active Learning Amplitude Trajectories independently specified control profiles, so reducing training
Apotentialconcernwithactivelearningovercontrolinputs amplitude cannot inflate holdout performance.
is that the VLM might reduce motion amplitude to trivially
G. sim2sim Parameter Recovery
minimize pixel error. Tables XIX and XX report the motor
amplitude recommended by the VLM at each iteration across In the sim2sim setting, ground truth parameters are
all three seeds for both platforms. known, allowing us to evaluate how accurately each method
recovers the true values. Tables XXI and XXII compare the
TABLE XIX: Tentacle sim2real: VLM-recommended mo-
final optimized parameters from each method against the
tor amplitude (rad) per iteration. Bounds: [0.2, 1.0]. Ampli-
ground truth (best seed shown). Per-parameter relative error
tudes remain well above the lower bound across all seeds,
is computed as |(θˆ−θ∗)/θ∗|×100, and the bottom-row mean
ruling out degeneracy.
is averaged across all three seeds.
Iteration Key observations.
Seed 1 2 3 4 5 6 7 8 9 10 Min Mean • VID2SID achieves the lowest mean relative error on both
platforms (8.7% on finger, 12.4% on tentacle), recovering
1 .31 .75 .35 .60 .65 .40 .45 .35 .35 .33 .31 .45
2 .96 .50 .60 .50 .70 .48 .60 .50 .48 .55 .48 .59 parameters closest to ground truth.
3 .39 .75 1.0 1.0 1.0 1.0 1.0 .90 .95 .42 .39 .84 • Black-box methods often find parameter combinations that
achieve low holdout error despite being far from ground

TABLE XXI: Finger sim2sim parameter recovery (best seed). Relative error (%) in parentheses. Best per parameter in bold;
red indicates >50% error.
Parameter GT Random Nelder-Mead Golden-CD BO CMA-ES VID2SID
frictionloss 90.4 45.2(50%) 20.8(77%) 84.3(7%) 124.5(38%) 23.1(74%) 88.0(3%)
damping 114.3 156.0(37%) 176.1(54%) 171.0(50%) 137.4(20%) 194.1(70%) 120.0(5%)
armature 3.60 2.1(42%) 4.0(11%) 3.8(6%) 1.6(56%) 3.4(6%) 3.5(3%)
density 11.4 8.3(27%) 5.6(51%) 5.8(49%) 12.2(7%) 3.8(67%) 10.5(8%)
Mean rel. error (%) – 42.1 53.8 28.4 35.6 58.2 8.7
TABLE XXII: Tentacle sim2sim parameter recovery (best seed). Relative error (%) in parentheses. Best per parameter in
bold; red indicates >50% error.
Parameter GT Random Nelder-Mead Golden-CD BO CMA-ES VID2SID
youngs_mod 2.1×106 3.5×106(67%) 4.3×106(105%) 2.8×106(33%) 4.1×106(95%) 5.0×106(138%) 2.3×106(10%)
rod_density 1665 2100(26%) 3993(140%) 2200(32%) 3110(87%) 2517(51%) 1850(11%)
poisson_ratio 0.353 0.31(12%) 0.28(21%) 0.35(1%) 0.30(15%) 0.29(18%) 0.30(15%)
damping_const 40.5 55.0(36%) 46.4(15%) 52.0(28%) 53.6(32%) 68.3(69%) 42.0(4%)
Mean rel. error (%) – 48.2 95.1 35.8 72.4 98.6 12.4
truth (many cells highlighted red), suggesting they exploit
compensating errors across parameters.
• Some parameters are harder to recover than others.
youngs_mod and rod_density show high error for
most methods, likely due to parameter coupling (stiffness-
density trade-off).
• VID2SID’s interpretable reasoning appears to help identify
physicallymeaningfulparametervaluesratherthanarbitrary
local optima.
H. Parameter Trajectories
Figures 10 and 11 show per-parameter trajectories over 10
iterations in the sim2sim setting (best seed per method).
VID2SID converges toward ground truth values more consis-
tently than baselines, which often oscillate or settle far from
the true parameters. The aggregate distance-to-ground-truth
view is shown in Figure 6 (main text).
Fig.10:Fingersim2simparametertrajectories(bestseedper
APPENDIXI
method). Parameters are normalized to [0,1] within bounds.
COMPARISONWITHBLACK-BOXOPTIMIZATION
Black dashed line indicates ground truth. VID2SID (blue)
VID2SID and black-box optimizers achieve similar final converges toward ground truth on all four parameters, while
holdout errors within 10 iterations (e.g., 10.9 vs. 12.1 px on baselines often settle at compensating values far from the true
finger, 53.0 vs. 52.1 px on tentacle), but differ in important parameters.
ways.
Hyperparameter-free operation. Black-box optimizers re- Failure modes. BO fails gracefully by reverting to ex-
quire tuning, such as CMA-ES step size and population size, ploration. VID2SID can fail more dramatically if the VLM
BO kernel choice and length scale, and Nelder-Mead simplex consistentlymisinterpretsthevideo,butcanalsorecoverfaster
size. VID2SID reasons directly from parameter bounds and by reasoning about why a change failed.
error metrics, making it more practical for new platforms. Extensibility. VID2SID incorporates new parameter types
Parameter recovery. In sim2sim where ground truth is by adding them to the prompt. By contrast, BO requires
known, VID2SID recovers parameters with 8.7% and 12.4% redesigning the search space and potentially the surrogate
mean relative error on the finger and tentacle, respectively, model.
comparedto28–98%forbaselines(TablesXXI–XXII).Black- Prompt design is domain-dependent. On the finger, chain-
boxmethodsoftenfindcompensatingparametercombinations of-thought reasoning [34] and video input both improve hold-
that achieve low error even though individual parameters are out performance, while iteration history and active learning
far from the true values. slightly hurt. On the tentacle, all components degrade per-

Fig. 11: Tentacle sim2sim parameter trajectories (best seed
per method). VID2SID reaches ground truth on Young’s
modulus and damping constant, while most baselines remain
far from the true values despite achieving low error through
compensating parameter combinations.
formance, likely because history anchors the model to early
mistakes and varying control inputs confounds frame-level
comparisons.Werecommendrunningasmallpromptablation
(1–2 seeds, 5 iterations) when deploying on a new platform.
APPENDIXJ
DEPLOYMENTGUIDELINES
Applicability to other platforms. VID2SID generalizes to
diverse robot morphologies where visual tracking is feasible,
including articulated manipulators, cable-driven mechanisms,
pneumatic actuators, and continuum robots. The requirements
are that (1) the robot is visually distinguishable from the
background, (2) motion is observable in video, and (3) the
simulation model has tunable parameters that affect visible
dynamics.
Recommendedpractices.StartwithtextpromptsforSAM3,
which require no manual annotation and achieve 97.2% suc-
cess rate (Appendix G-A). Validate VLM recommendations
againstphysicalconstraintsbeforeapplyingthem.Runatleast
3 seeds to capture VLM stochasticity, and terminate early if
error plateaus for 3 or more consecutive iterations.
Societal considerations. Improved sim2real transfer ac-
celerates robot deployment, with both positive applications
(healthcare, manufacturing) and potential misuse. VID2SID
provides no formal guarantees on calibration accuracy. For
safety-critical applications, additional validation against phys-
ical measurements is necessary. The interpretable VLM ratio-
nales may help identify when calibration is unreliable.