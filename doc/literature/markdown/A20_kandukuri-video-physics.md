InternationalJournalofComputerVision(2022)130:3–16
https://doi.org/10.1007/s11263-021-01493-5
Physical Representation Learning and Parameter Identification from
Video Using Differentiable Physics
Rama Krishna Kandukuri1 ·Jan Achterhold1·Michael Moeller2·Joerg Stueckler1
Received:25January2021/Accepted:16June2021/Publishedonline:17October2021
©TheAuthor(s)2021
Abstract
Representationlearningforvideoisincreasinglygainingattentioninthefieldofcomputervision.Forinstance,videopre-
dictionmodelsenableactivityandsceneforecastingorvision-basedplanningandcontrol.Inthisarticle,weinvestigatethe
combination of differentiable physics and spatial transformers in a deep action conditional video representation network.
Bythiscombinationourmodellearnsaphysicallyinterpretablelatentrepresentationandcanidentifyphysicalparameters.
We propose supervised and self-supervised learning methods for our architecture. In experiments, we consider simulated
scenarioswithpushing,slidingandcollidingobjects,forwhichwealsoanalyzetheobservabilityofthephysicalproperties.
We demonstrate that our network can learn to encode images and identify physical properties like mass and friction from
videosandactionsequences.Weevaluatetheaccuracyofourtrainingmethods,anddemonstratetheabilityofourmethodto
predictfuturevideoframesfrominputimagesandactions.
Keywords Physicalsceneunderstanding·Videorepresentationlearning·Differentiablephysics
1 Introduction forward in time – sometimes conditioned on actions – and
thatisdecodedbackintoimages.Neuralrepresentationsfor
SceneforecastingMottaghietal.(2016b,a)orvision-based videopredictionsuchasSrivastavaetal.(2015);Finnetal.
control and planning Finn et al. (2016); Finn and Levine (2016);Babaeizadehetal.(2018)performthesestepsimplic-
(2017);Hafneretal.(2019)requirerepresentationsofimage itlyandtypicallylearnalatentrepresentationwhichcannot
observationswhichfacilitateprediction.Inrecentyears,rep- bedirectlyinterpretedforphysicalquantitiessuchasmass,
resentationlearningmethodshaveemergedforthispurpose friction,position and velocity. This can limitexplainability
thatenablepredictionsdirectlyonimagesorvideoMottaghi and generalization for new tasks and scenarios. Analyti-
etal.(2016a);Babaeizadehetal.(2018);Zhuetal.(2019). cal models like Kloss et al. (2017); Degrave et al. (2016);
Manyvideopredictionmodelsencodeimagesintoalow Belbute-Peres et al. (2018) in contrast structure the latent
dimensional latent scene representation which is predicted spaceasaninterpretablephysicalparameterizationanduse
analyticalphysicalmodelstoforwardthelatentstate.
In this paper we investigate the use of differentiable
CommunicatedbyZeynepAkata.
physicsforvideorepresentationlearning.Weexaminesuper-
B RamaKrishnaKandukuri visedandself-supervisedlearningapproacheswhichidentify
rama.kandukuri@tue.mpg.de physical parameters of objects from video. Our approach
JanAchterhold learns to encode images into physical states and uses a
jan.achterhold@tue.mpg.de differentiablephysicslayerBelbute-Peresetal.(2018)tofor-
MichaelMoeller wardthephysicalscenestatebasedonlatentphysicalscene
michael.moeller@uni-siegen.de parameterswhicharealsolearnedfromtrainingvideo.Self-
JoergStueckler supervised learning is achieved by decoding the predicted
joerg.stueckler@tue.mpg.de physical states back into images using spatial transform-
ersJaderbergetal.(2015)(seeFig.1)andassumingknown
1 MaxPlanckInstituteforIntelligentSystems,Tuebingen,
objectmodels.
Germany
2 UniversityofSiegen,Siegen,Germany
123

4 InternationalJournalofComputerVision(2022)130:3–16
Fig.1 Weproposeaself-supervisedvideorepresentationlearningapproachthatcombinesdifferentiablephysicsandspatialtransformerlayersto
learnaphysicalstatelatentrepresentationfromvideosandobjectinteractionsinobjectpushingandcollisionscenarios
Weevaluateoursupervisedandself-supervisedlearning ground of our approach and additional baseline results,
approaches in simulated object pushing, sliding and colli- comparisonsandanalysis.
sion scenarios. We evaluate our approaches on simulated
scenarios,assesstheiraccuracyinestimatingobjectposeand
physicalparameters,andcomparetoapurelyneuralnetwork 1.1 RelatedWork
basedmodel.Wealsoanalyzetheobservabilityofphysical
parametersinthesescenarios.Wedemonstratethatphysical 1.1.1 NeuralVideoPrediction
sceneencodingscanbelearnedfromvideoandinteractions
through our training approaches. Our approaches allow for Severalvideopredictionmodelslearntorecurrentlyembed
identifyingtheobservablephysicalparametersoftheobjects videoframesintoalatentrepresentationusingneuralnetwork
fromthevideos. layers such as convolutions, non-linearities, and recurrent
Tosummarize,wemakethefollowingcontributions: units. The recurrent structure is used to predict the latent
state forward in time. Srivastava et al. (2015) recurrently
encode images intoalatentrepresentation using long short
– We present approaches that learn to encode scenes into termmemory(LSTMHochreiterandSchmidhuber(1997))
physical latent representations of objects in supervised cells.Thelatentrepresentationisdecodedbackintoimages
andself-supervisedways.Ournetworkarchitectureinte- usingaconvolutionaldecoder.Videopredictionisachieved
grates a differentiable physics engine to predict next by propagating the latent representation of the LSTM for-
states.Self-supervisedlearningisachievedthroughspa- wardusingpredictedframesasinputs.Finnetal.(2016)also
tial transformers which decode the states back into encodeimagesintoalatentrepresentationusingsuccessive
images. Our learning approaches simultaneously iden- LSTMconvolutionsShietal.(2015).Thedecoderpredicts
tify the observable physical parameters while learning motionkernels(5×5pixels)andcompositionmasksforthe
thenetworkparametersoftheencoder. motionlayerswhichareusedtopropagatetheinputimages.
– Our physics-based approach outperforms a pure neural Atypicalproblemofsucharchitecturesisthattheycan-
network based baseline model in terms of prediction not capture multi-modal distributions on predicted frames
accuracy and generalizes better to forces which are well, for example, in the case of uncertain interactions of
unseenduringtraining. objects,whichleadstoblurrypredictions.Babaeizadehetal.
– We analyse the observability of physical parameters in (2018)introduceastochasticlatentvariablewhichisinferred
objectpushing,slidingandcollisionscenarios. fromthefullsequenceattrainingtimeandsampledfroma
fixedpriorattesttime.Visualinteractionnetworksexplicitly
model object interactions using graph neural networks in a
This article extends our previous conference publica- recurrentvideopredictionarchitectureWattersetal.(2017).
tion Kandukuri et al. (2020) with further details and back- However, these approaches do not learn a physically inter-
123

InternationalJournalofComputerVision(2022)130:3–16 5
pretable latent representation and cannot be used to infer Recently, Runia et al. (2020) demonstrated an approach
physicalparameters.Toaddresstheseshortcomings,Yeetal. for estimating physical parameters of deforming cloth in
(2018)trainavariationalautoencoderbasedarchitecturein real-worldscenes.Theapproachminimizesdistanceinacon-
aconditionalwaybypresentingtrainingdatawithvariation trastivelylearnedembeddingspacewhichencodesvideosof
in each single specific physical property while holding all the observed scene and rendered scenes generated with a
butafewlatentvariablesfixed.Thisway,theautoencoderis physical model based on the estimated parameters. In our
encouraged to represent this property in the corresponding approach, we train a video embedding network with the
part of the latent vector. The approach is demonstrated on physical model as network layer and identify the physical
videos of synthetic 3D scenes with colliding shape primi- parametersofobservedrigidobjectsduringtraining.
tives.Zhuetal.(2019)combinedisentangledrepresentation
| learning | based on total correlation | Chen | et al. (2018) | with |     |     |     |     |
| -------- | -------------------------- | ---- | ------------- | ---- | --- | --- | --- | --- |
partialsupervisionofphysicalproperties.Thesepurelydeep 2 Background
learningbasedtechniquesstillsufferfromsampleefficiency
andrequiresignificantamountsoftrainingdata. 2.1 UnconstrainedandConstrainedDynamics
1.1.2 Physics-basedPredictionModels Thegoverningequationofunconstrainedrigidbodydynam-
icsin3Dcanbewrittenas
Severalworkshaveinvestigateddifferentiableformulations
=Mξ˙
|            |               |                   |     |           | f   | +Coriolisforces |     | (1) |
| ---------- | ------------- | ----------------- | --- | --------- | --- | --------------- | --- | --- |
| of physics | engines which | could be embedded | as  | layers in |     |                 |     |     |
deepneuralnetworks.InDegraveetal.(2016)animpulse-
|     |     |     |     |     | where f | : [0,∞[ → | R6N is the time-dependent | torque- |
| --- | --- | --- | --- | --- | ------- | --------- | ------------------------- | ------- |
basedvelocitysteppingphysicsengineisimplementedina
deeplearningframework.Collisionsarerestrictedtosphere forcevectorstackingindividualtorquesandforcesfortheN
objects.ThematrixM∈R6N×6N
shapesandsphere-planeinteractionstoallowforautomatic isthemass-inertiamatrix
|     |     |     |     |     | andξ˙ : [0,∞[ | → R6N |     |     |
| --- | --- | --- | --- | --- | ------------- | ----- | --- | --- |
differentiation. The method is used to tune a deep-learning (cid:2) ist (cid:3) hetime-derivative ofthetwist
(cid:5)
basedrobotcontrollerbutneitherdemonstratedforparameter vector so that ξ = ω(cid:5),v (cid:5) stacks rotational and linear
|     |     |     |     |     |     | i i | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
identificationnorvideoprediction. velocitiesω,v:[0,∞[→R3Cline(2002)ofthei-thobject.
Belbute-Peresetal.(2018)proposeanend-to-enddiffer-
|     |     |     |     |     | The twist | vector itself represents | the time | derivative of the |
| --- | --- | --- | --- | --- | --------- | ------------------------ | -------- | ----------------- |
entiable physics engine that models friction and collisions posesx ∈ SE(3)N of the N objects which are elements of
between arbitrary shapes. Gradients are computed analyti- theSpecialEuclideanGroupSE(3).
callyatthesolutionoftheresultinglinearcomplementarity Inourexperimentswedonotconsiderrotationsbetween
problem(LCP)AmosandKolter(2017).Theydemonstrate
twoormoreframesofreference,thereforewedonothaveany
the method for including a differentiable physics layer in Coriolisforces.Mostoftherealworldrigidbodymotionsare
| a video | prediction network | for modelling | a 2D | bouncing |     |     |     |     |
| ------- | ------------------ | ------------- | ---- | -------- | --- | --- | --- | --- |
constrained.Tosimulatethosebehaviorsweneedtoconstrain
balls scenario with 3 color-coded circular objects. Input themotionwithjoint,contactandfrictionalconstraintsCline
| to the network | are the color | segmented | images | and opti- |     |     |     |     |
| -------------- | ------------- | --------- | ------ | --------- | --- | --- | --- | --- |
(2002).
cal flow estimated from pairs of frames. The network is The force-acceleration based dynamics which we use in
trainedinasupervisedwayusingground-truthpositionsof
|     |     |     |     |     | equation | (1) does not work | well for collisions | since there |
| --- | --- | --- | --- | --- | -------- | ----------------- | ------------------- | ----------- |
the objects. We propose to use spatial transformers in the isasuddenchangeinthedirectionofvelocityininfinitesi-
decodersuchthatthenetworkcanlearnavideorepresenta-
|     |     |     |     |     | mal time | Cline (2002). | Therefore we use | impulse-velocity |
| --- | --- | --- | --- | --- | -------- | ------------- | ---------------- | ---------------- |
tion in a self-supervised way. We investigate 3D scenarios based dynamics, where even the friction is well-behaved
| that include | pushing, sliding, | and collisions | of objects | and |               |                 |                 |                |
| ------------ | ----------------- | -------------- | ---------- | --- | ------------- | --------------- | --------------- | -------------- |
|              |                   |                |            |     | Cline (2002), | i.e., equations | have a solution | at all config- |
analyze observability of physical parameters using vision urations. We discretize the acceleration using the forward
and known forces applied to the objects. A different way Eulermethodasξ˙ = (ξ −ξ )/h,whereξ andξ
|     |     |     |     |     |     | t+h | t   | t+h t are |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- |
of formulating rigid body dynamics has been investigated thevelocitiesinsuccessivetimestepsattimest +h andt,
in Greydanus et al. (2019) using energy conservation laws. andh isthetime-stepsize.Equation(1)nowbecomes
| The method | is demonstrated | for parameter | identification, |     |     |     |     |     |
| ---------- | --------------- | ------------- | --------------- | --- | --- | --- | --- | --- |
angle estimation and video prediction for a 2D pendulum Mξ =Mξ +f ·h. (2)
|             |                      |          |         |        | t+h | t   |     |     |
| ----------- | -------------------- | -------- | ------- | ------ | --- | --- | --- | --- |
| environment | using an autoencoder | network. | Similar | to our |     |     |     |     |
approach, Jaques et al. (2020) also uses spatial transform- 2.1.1 ConstrainedDynamics
ersforthedecoder.However,differentlythephysicsengine
only models gravitational forces between objects and does Joint constraints are equality constraints g (x) = 0 in the
e
notinvestigatefull3Drigidbodyphysicswithcollisionand posesoftwoobjects.Theyrestrictdegreesoffreedomofthe
frictionmodellingandparameteridentification. rigidbodies.Byderivingtheposeconstraintsfortime,this
123

6 InternationalJournalofComputerVision(2022)130:3–16
can be written as J e ξ t+h = 0 where J e is the Jacobian of
the constraint function which gives the directions in which
themotionisrestricted.Thejointconstraintsexertconstraint
forceswhicharesolvedusingEuler-Lagrangeequationsby
solvingforthejointforcemultiplierλ .
e
The contact constraints g (x) ≥ 0 are inequality con-
c
straints which prevent bodies from interpenetration. This
ensures that the minimum distance between two bodies is
alwaysgreaterthanorequaltozero.Theconstraintequations
canbewrittenusingNewton’simpactmodelCline(2002)as
J c ξ t+h ≥ −kJ c ξ t . The term kJ c ξ t can be replaced with c
whichgivesJ c ξ t+h ≥−c,wherekisthecoefficientofresti-
tution,J c istheJacobianofthecontactconstraintfunctionat Fig.2 Contacthandling
thecurrentstateofthesystemandλ isthecontactforcemul-
c
tiplier.Sinceitisaninequalityconstraintweintroduceslack
variablesa,whichalsogivesuscomplementarityconstraints
inourdeepneuralnetworkarchitectureinasimilarwayas
MattingleyandBoyd(2012).
inAmosandKolter(2017)andBelbute-Peresetal.(2018),
The friction is modeled using a maximum dissipation
whichfacilitatesbackpropagationofgradientsatitssolution.
energyprinciplesincefrictiondampstheenergyofthesys-
tem. In this case we get two inequality constraints in the
objecttwistvectorssincefrictionalforcedependsonnormal
2.2 3DContactHandling
force Anitescu and Potra (1997); Stewart (2000). They can
bewrittenasJ f ξ t+h +Eγ ≥0andμλ c ≥E (cid:5)λ f whereμis Weimplementcontacthandlingfor3Dshapessuchasplanes
thefrictioncoefficient,J f istheJacobianofthefrictioncon- andcubesusingtheopensourceimplementationoftheOpen
straintfunctiong f (x)atthecurrentstateofthesystem,Eis Dynamics Engine Smith (2008). The contact handling step
abinarymatrixwhichensureslinearindependencebetween consists of two sub-steps: collision detection and contact
equations at multiple contacts, and λ f and γ are frictional resolution. The collision detection step verifies if two or
force multipliers. Since we have two inequality constraints more bodies are under collision, i.e., the shortest distance
wehavetwoslackvariablesσ,ζ andtwocomplementarity betweentwoobjectsisbelowathresholdvalue.Ifacollision
constraints. isdetectedthenforeachpairofbodies,thecontactresolution
Insummary,alltheconstraintsthatdescribethedynamic step is applied, which gives out the contact points on each
behavioroftheobjectsweconsiderinourscenecanbewrit- body,thecontactnormalandthepenetrationdistance.
tenasthefollowinglinearcomplementarityproblem(LCP), ThecontactJacobian(J )andthefrictionalJacobian(J )
c f
⎛ ⎞ ⎛ ⎞⎛ ⎞ areconstructedfromtheoutputsofcontactresolutionstep.
0 M −J e T −J c T −JT f 0 ξ t+h TheentriesforcontactJacobianarecalculatedfromthedirec-
⎜ ⎜0 ⎟ ⎟ ⎜ ⎜J e 0 0 0 0 ⎟ ⎟ ⎜ ⎜ λ e ⎟ ⎟ tionsofcontactnormalandthecontactpointsonthebodies.
⎜ ⎜a ⎟ ⎟ −⎜ ⎜J c 0 0 0 0 ⎟ ⎟ ⎜ ⎜ λ c ⎟ ⎟ From Fig. 2, we can write the equation for the contact
⎝σ⎠ ⎝ J f 0 0 0 E ⎠⎝ λ f ⎠ constraintasg c (x)=nT·(x a −x b )−(cid:2),wherenisthecontact
ζ 0 0 μ −ET 0 γ normal,(cid:2)thedistancethresholdforcollisionsandx andx
a b
⎛ ⎞
−Mξ −hf arethecontactpointsonthebodies Aand B respectively.
t ext
⎜ ⎟ ThecontactJacobiansarederivedfrom
⎜ 0 ⎟
=⎜ ⎜ c ⎟ ⎟ ,
⎝ ⎠
0
0 g˙(x)=nT ·(x˙ a −x˙ b ) (4)
=nT ·((v +ω ×x )−(v +ω ×x )) (5)
a a a b a b
(cid:14) (cid:15)
(cid:2) (cid:3) ω
⎛ a ⎞ ⎛ λ ⎞ ⎛ a ⎞ T ⎛ λ ⎞ = (cid:10) (x a × (cid:11) n (cid:12) )T nT (cid:13) (cid:10) a (cid:11)(cid:12) v a (cid:13) (6)
c c
subjectto
⎝σ⎠≥0, ⎝λ ⎠≥0, ⎝σ⎠ ⎝λ ⎠=0.
(3)
Ja
ξ
f f a (cid:14) (cid:15)
ζ γ ζ γ (cid:2) (cid:3) ω
+ −(x ×n)T −nT b (7)
(cid:10) b (cid:11)(cid:12) (cid:13) v
The above LCP is solved using a primal-dual algorithm (cid:10) (cid:11)(cid:12)b(cid:13)
asdescribedinMattingleyandBoyd(2012).Itisembedded Jb ξ
b
123

| InternationalJournalofComputerVision(2022)130:3–16 |     |     |     |     |     |     |     |     |     |     |     |     | 7   |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Table1 Convolutionallayersinourencoderarchitecture Table2 Fullyconnectedlayersinourencoderarchitecture
Layer Type Dimin Dimout Kernel Stride Layer Type Inputsize Outputsize
| 1   | Conv | 4   | 64  | 5   | 2   | 5   |     | FC  |     | 3*3*128 |     | 50         |     |
| --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | --- | ---------- | --- |
| 2   | Conv | 64  | 128 | 5   | 2   | 6   |     | FC  |     | 50      |     | 50         |     |
| 3   | Conv | 128 | 256 | 5   | 2   | 7   |     | FC  |     | 50      |     | latentsize |     |
| 4   | Conv | 256 | 256 | 5   | 2   |     |     |     |     |         |     |            |     |
| 5   | Conv | 256 | 128 | 3   | 1   |     |     |     |     |         |     |            |     |
3.1 NetworkArchitecture
3.1.1 Encoder
| (cid:14) |     | (cid:15)(cid:14) (cid:15) |     |     |     |     |     |     |     |     |     |     |     |
| -------- | --- | ------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
ξ
|     | J 0 |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
= a a =J ξ. (8) For supervised learning experiments, we use convolutional
|     | 0 J | ξ   | c   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:10) (cid:11)(cid:12)b(cid:13)(cid:10)(cid:11)(cid:12)b(cid:13) layers followed by fully connected layers with exponential
|     | Jc  | ξ   |     |     |     | linearunits(ELU)Clevertetal.(2016)toencodeposesfrom |     |     |     |     |                |     |     |
| --- | --- | --- | --- | --- | --- | --------------------------------------------------- | --- | --- | --- | --- | -------------- | --- | --- |
|     |     |     |     |     |     | images.TheencoderreceivestheimageI                  |     |     |     |     | andisencodedas |     |     |
t
posex .Weneedatleasttwoimagestoinfervelocitiesfrom
t
images.Forself-supervisedlearningexperiments,weusean
encoderwiththesamebasearchitectureasinthesupervised
ThefrictionalJacobianiscalculatedinasimilarwayusing
|                                                     |     |     |     |     |     | casetoencodetheinputimage |     |     |     | I toposex | .Detailsonthe |     |     |
| --------------------------------------------------- | --- | --- | --- | --- | --- | ------------------------- | --- | --- | --- | --------- | ------------- | --- | --- |
| thedirectionsfromthecontactresolutionstepbutthemain |     |     |     |     |     |                           |     |     |     | t         | t             |     |     |
layersandparametrizationaregiveninTables1and2.
differenceisthatthecontactnormalhasonlyonedirection
Weusethreeimagessothatwecanaverageouttheveloc-
andthedirectionoffrictionisperpendiculartothenormal,
itiesincaseofcollisionswhenthetwoframesarecollected
whichisthewholecontactplaneC.Forthisreasontogeta
justbeforeandaftercollision.Weusethedifferenceinposes
| finite number | of  | directions | we have to | discretize | the plane. |     |     |     |     |     |     |     |     |
| ------------- | --- | ---------- | ---------- | ---------- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
toestimatevelocityinsteadofdirectlytrainingthenetwork
| Theoretically, | the | higher | the number | of the | directions, the |           |             |      |       |        |         |           |     |
| -------------- | --- | ------ | ---------- | ------ | --------------- | --------- | ----------- | ---- | ----- | ------ | ------- | --------- | --- |
|                |     |        |            |        |                 | to output | velocities. | This | gives | us the | average | velocity, | not |
bettertheaccuracyincalculation,butincreasingthenumber
thefinalvelocity.Forexamplein1D,whenablockofmass
alsocomeswithlargercomputationalcost.Forsimplicityin
|                                                      |     |     |     |     |     | misactingunderaneffectiveforce |     |     |             | f   | betweentimest |     | and |
| ---------------------------------------------------- | --- | --- | --- | --- | --- | ------------------------------ | --- | --- | ----------- | --- | ------------- | --- | --- |
| calculationandalsoconsideringtherangeofobjectmotion, |     |     |     |     |     |                                |     |     |             |     | eff           |     | 0   |
|                                                      |     |     |     |     |     | t 1 ,thevelocityattimet        |     |     | 1 isgivenby |     |               |     |     |
inthispaperweconsiderfourperpendiculardirections.
|     |     |     |     |     |     |        | p(t )− | p(t ) | 1 f     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | ------ | ----- | ------- | --- | --- | --- | --- |
|     |     |     |     |     |     | v(t )= | 1      | 0     | + eff(t | −t  | )   |     |     |
(9)
|     |     |     |     |     |     | 1        | t −t              |            | 2 m | 1   | 0   |     |     |
| --- | --- | --- | --- | --- | --- | -------- | ----------------- | ---------- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | (cid:10) | 1(cid:11)(cid:12) | 0 (cid:13) |     |     |     |     |     |
averagevelocity
3 Method
|            |     |      |                |              |       | If we would | let        | the network |           | learn   | the velocities, | it  | would   |
| ---------- | --- | ---- | -------------- | ------------ | ----- | ----------- | ---------- | ----------- | --------- | ------- | --------------- | --- | ------- |
|            |     |      |                |              |       | require to  | implicitly |             | learn the | physics | which           | we  | want to |
| We develop | a   | deep | neural network | architecture | which |             |            |             |           |         |                 |     |         |
(cid:16) (cid:17) avoid by the use of the differentiable physics engine. The
(cid:5)
|     |     |     | = (cid:5),ξ(cid:5) |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | ------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
extractsphysicalstatess i x fromimages,where encoded states are provided as input to the differentiable
| (cid:2) |                              | (cid:3) | i i            |        |             |                             |     |     |     |     |     |     |     |
| ------- | ---------------------------- | ------- | -------------- | ------ | ----------- | --------------------------- | --- | --- | --- | --- | --- | --- | --- |
|         |                              | (cid:5) |                |        |             | physicsengine.              |     |     |     |     |     |     |     |
| x = q   | (cid:5),p (cid:5)            | is the  | pose of object | i with | orientation |                             |     |     |     |     |     |     |     |
| i       | i i                          |         |                |        |             |                             |     |     |     |     |     |     |     |
| q ∈ S3  | asunitquaternionandpositionp |         |                | ∈      | R3.Weprop-  |                             |     |     |     |     |     |     |     |
| i       |                              |         |                | i      |             | 3.1.2 TrajectoryIntegration |     |     |     |     |     |     |     |
agatethestateusingthedifferentiablephysicsenginewhich
isintegratedaslayerontheencodinginthedeepneuralnet-
|     |     |     |     |     |     | We integrate | a   | trajectory | of  | poses | from the | initial | pose |
| --- | --- | --- | --- | --- | --- | ------------ | --- | ---------- | --- | ----- | -------- | ------- | ---- |
work.Forself-supervisedlearning,adifferentiabledecoder
estimatedbytheencoderandthevelocityestimatesbythedif-
subnetworkgeneratesimagesbackfromtheintegratedstate
ferentiablephysicsengine.Ineachtimestep,wecalculatethe
|                                                |     |     |     |     |     |                      |     |     |     | (cid:2)     | (cid:3)              |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | -------------------- | --- | --- | --- | ----------- | -------------------- | --- | --- |
| representationoftheobjects.                    |     |     |     |     |     |                      |     |     |     |             | (cid:5)              |     |     |
|                                                |     |     |     |     |     | newposeofeachobjectx |     |     | =   | q (cid:5),p | (cid:5) whereq∈S3isa |     |     |
| Weaimtolearnthesystem’sdynamicsbyregressingthe |     |     |     |     |     |                      |     |     | t   | t           | t                    |     |     |
unitquaternionrepresentingrotationandp∈R3istheposi-
|     |     |     |     |     |     |     |     |     |     |     |     | (cid:2) | (cid:3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------- | ------- |
statetrajectoriesandlearningthephysicalparametersofthe (cid:5)
|                                                     |     |     |     |     |     | tionfromtheresultingvelocitiesoftheLCPξ |     |     |     |     |     | = ω(cid:5),v | (cid:5) |
| --------------------------------------------------- | --- | --- | --- | --- | --- | --------------------------------------- | --- | --- | --- | --- | --- | ------------ | ------- |
| objects.Theseparameterscanbethemassesofthebodiesand |     |     |     |     |     |                                         |     |     |     |     | t   | t            | t       |
by
thecoefficientoffrictionbetweentwobodies.Weinitialize
theobjectsatcertainlocationsinthescenewithsomevelocity
|                                                       |     |     |     |     |     | p =p t−1 | +v  | ·h  |     |     |     |     |     |
| ----------------------------------------------------- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- |
| andstartthesimulationbyapplyingforces.Inthefollowing, |     |     |     |     |     | t        | t   |     |     |     |     |     |     |
(10)
wewilldetailournetworkarchitectureandtraininglosses. q =q ×quat(e0.5ω th)
t t−1
123

| 8   |     |     |     |     | InternationalJournalofComputerVision(2022)130:3–16 |     |     |     |
| --- | --- | --- | --- | --- | -------------------------------------------------- | --- | --- | --- |
Fig. 3 Loss calculation for supervised video representation learning. An encoder predicts physical states which are forwarded in time using
differentiablephysicsandcomparedwithgroundtruthtrajectories
Fig.4 3Dvisualizationofthesimulatedscenes.Top:blockpushedonaflatplane.Middle:blockcollidingwithanotherblock.Bottom:block
fallingandslidingdownonaninclinedplane
wherequat(·)isanoperatorwhichconvertsarotationmatrix object from the first image of the sequence using ground-
intoaquaternion. truthsegmentationmasks.Thepredictedposesareconverted
toimagepositionsandin-planerotationsoftherectangular
|     |     |     |     | shape of | the object in | the top-down | view assuming | known |
| --- | --- | --- | --- | -------- | ------------- | ------------ | ------------- | ----- |
3.1.3 Decoder
|     |     |     |     | camera intrinsics | and | extrinsics. A | spatial transformer | net- |
| --- | --- | --- | --- | ----------------- | --- | ------------- | ------------------- | ---- |
worklayerrenderstheobject’scontentimageatthepredicted
| To train | the pipeline in | a self-supervised | way, we | need a |     |     |     |     |
| -------- | --------------- | ----------------- | ------- | ------ | --- | --- | --- | --- |
imagepositionandrotation.Finally,thepredictionisrecon-
| decoder | which interprets | the output | of the physics | engine   |               |                 |               |      |
| ------- | ---------------- | ---------- | -------------- | -------- | ------------- | --------------- | ------------- | ---- |
|         |                  |            |                | structed | by overlaying | the transformed | object images | onto |
layerandrenderstheobjectsattheestimatedposes.Forthat
theknownbackground.
purpose,weuseaspatialtransformernetwork(STNJader-
bergetal.(2015))layer.SinceweuseonlytheSTNlayerfor
rendering,wedonothaveanylearnableparametersforthe
decoder.
Weusetheabsoluteposespredictedbythephysicsengine
| layer to | render the images. | We assume | known shape | and |     |     |     |     |
| -------- | ------------------ | --------- | ----------- | --- | --- | --- | --- | --- |
appearanceoftheobjectandextractacontentimageforeach
123

| InternationalJournalofComputerVision(2022)130:3–16 |     |     |     |     |     |     |     |     |     |     |     |     | 9   |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
3.2TrainingLosses
3.2.1 SupervisedLearning
Forsupervisedlearning,weinitializethephysicsenginewith
| inferredposesxenc |     | foreachobjectifromtheencoderwhere |     |     |     |     |     |     |     |     |     |     |     |
| ----------------- | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
1:N,i
isthe(video)sequencelength.Estimatedposesxˆ
| N   |     |     |     |     |     |     | 1:N,i by |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- |
thephysicsengineaswellastheinferredposesbytheencoder
gt
| arecomparedwithgroundtruthposesx |     |     |     |     | 1:N,i | toinferphysical |     |     |     |     |     |     |     |
| -------------------------------- | --- | --- | --- | --- | ----- | --------------- | --- | --- | --- | --- | --- | --- | --- |
parameters,
(cid:18)
|              | =   | e(x | g t ,x  | en c )+αe(x | g   | t ,xˆ | ),  |     |     |     |     |     |     |
| ------------ | --- | --- | ------- | ----------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
| L supervised |     |     |         | :N ,i       |     | 1:N,i |     |     |     |     |     |     |     |
|              |     |     | 1 : N,i | 1           | 1   | : N,i |     |     |     |     |     |     |     |
i
|        |     |           | (cid:19)     | (cid:19)           |            |        |           |     |     |     |     |     |     |
| ------ | --- | --------- | ------------ | ------------------ | ---------- | ------ | --------- | --- | --- | --- | --- | --- | --- |
|        |     | (cid:18)N |              |                    | (cid:19)   |        | (cid:19)  |     |     |     |     |     |     |
|        |     | 1         | (cid:19) −   | (cid:19)           | 2 (cid:19) |        | (cid:19)2 |     |     |     |     |     |     |
| e(x ,x | ):= |           | (cid:19)ln(q | 1 q 1,t ) (cid:19) | + p        | 2,t −p | 1,t ,     |     |     |     |     |     |     |
| 1      | 2   | N         | 2            | , t                |            |        | 2         |     |     |     |     |     |     |
2
t=1
(11)
|     |     |     |     |     |     |     |     | Fig.5 1D/2Dsketchesofscenarios.Topleft:blockpushedonaflat |             |                |                |        |       |
| --- | --- | --- | --- | --- | --- | --- | --- | --------------------------------------------------------- | ----------- | -------------- | -------------- | ------ | ----- |
|     |     |     |     |     |     |     |     | plane. Bottom                                             | left: block | colliding with | another block. | Right: | block |
α
where is a weighting constant, t is the time step and i slidingdownonaninclinedplane
| indexes       | objects. | In the                                | warm | up phase | of      | the training | (see    |               |     |     |     |     |     |
| ------------- | -------- | ------------------------------------- | ---- | -------- | ------- | ------------ | ------- | ------------- | --- | --- | --- | --- | --- |
| 4.2.2),weuseα |          | = 0.0topre-traintheencoder.Thisavoids |      |          |         |              |         |               |     |     |     |     |     |
|               |          |                                       |      |          |         |              |         | 4 Experiments |     |     |     |     |     |
| ill-posedness |          | and stabilizes                        |      | training | because | the          | physics |               |     |     |     |     |     |
engine needs a good initialization for position and veloc- Weevaluateourapproachin3Dsimulatedscenariosinclud-
ityfromtheencoder.Wethencontinuetrainingtheencoder
ingpushing,slidingandcollisionofobjects(seeFig.4).
|            |          |         |        |            | α =         | 0.1. |          |                                                |     |     |     |     |     |
| ---------- | -------- | ------- | ------ | ---------- | ----------- | ---- | -------- | ---------------------------------------------- | --- | --- | --- | --- | --- |
| along      | with the | physics | engine | using      |             | We   | use the  |                                                |     |     |     |     |     |
| quaternion | geodesic |         | norm   | to measure | differences |      | in rota- |                                                |     |     |     |     |     |
|            |          |         |        |            |             |      |          | 4.1 SimulatedScenariosandObservabilityAnalysis |     |     |     |     |     |
tions.ThelosscalculationisvisualizedinFig.3.
Inthissection,wediscussandanalyzethedifferentscenar-
iosfortheobservabilityofphysicalparameters.Tothisend,
3.2.2 Self-supervisedLearning
|     |     |     |     |     |     |     |     | we simplify | the scenarios | into 1D | or 2D scenarios |     | where |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | ------------- | ------- | --------------- | --- | ----- |
dynamicsequationsaresimplertowrite.
Forself-supervisedlearning,weinitializethephysicsengine
| with inferred |     | poses xenc | from | the | encoder. | Both | estimated |     |     |     |     |     |     |
| ------------- | --- | ---------- | ---- | --- | -------- | ---- | --------- | --- | --- | --- | --- | --- | --- |
1:N
poses by the physics engine and the inferred poses are 4.1.1 BlockPushedonaFlatPlane
ˆrec
| reconstructed |     | intoimages | I   | and | Irec using | our | decoder, |     |     |     |     |     |     |
| ------------- | --- | ---------- | --- | --- | ---------- | --- | -------- | --- | --- | --- | --- | --- | --- |
|               |     |            |     | 1:N | 1:N        |     |          |     |     |     |     |     |     |
gt
respectively.Theimagesarecomparedtoinputframes I Inthisscenario, ablock ofmassm,lyingonaflatplane is
1:N
| to identify | the | physical | parameters |     | and train | the | network. |             |           |               |         |          |     |
| ----------- | --- | -------- | ---------- | --- | --------- | --- | -------- | ----------- | --------- | ------------- | ------- | -------- | --- |
|             |     |          |            |     |           |     |          | pushed with | a force f | at the center | of mass | as shown | in  |
ext
Figure1illustratesthelossformulation. Fig. 5 (top left). In this 1D example, since we only have a
frictionalconstraintwecanuseEq.(2)incombinationwith
(cid:19) (cid:19) (cid:19) (cid:19) t h e f r i c t i o n a l f o rc e f = μ N to d e s c r i b e t h e s y s t e m , w h e r e μ
|     |     | 1 (cid:19) |     | (cid:19) 2 | α (cid:19) |     | (cid:19) 2 |     |     |     |     |     |     |
| --- | --- | ---------- | --- | ---------- | ---------- | --- | ---------- | --- | --- | --- | --- | --- | --- |
= (cid:19)I g t −I r e c (cid:19) + (cid:19)I g t −I ˆ r e c (cid:19) = . / 2
L self-supervised : : : : is t h e c o e f fi c ie n t o f f ri c ti o n , g 9 8 1 m s i s t h e a c c e le r a t io n
|     |     | N   | 1 N | 1 N 2 | N   | 1 N | 1 N 2 |               |                     |                   |                 |                 |           |
| --- | --- | --- | --- | ----- | --- | --- | ----- | ------------- | ------------------- | ----------------- | --------------- | --------------- | --------- |
|     |     |     |     |       |     |     |       | d u e t o g r | a v i t y a n d N = | m g i s t h e n o | r m a l f o r c | e s i n c e t h | e b o d y |
(12)
hasnoverticalmotion.Thevelocityv
|     |     |     |     |     |     |     |     |     |     |     | t+h inthenexttimestep |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------- | --- | --- |
henceis
3.2.3 SystemIdentification
f
|                |     |         |          |          |     |         |          | v =v | + ext h−μgh |     |     |     |      |
| -------------- | --- | ------- | -------- | -------- | --- | ------- | -------- | ---- | ----------- | --- | --- | --- | ---- |
|                |     |         |          |          |     |         |          | t+h  | t           |     |     |     | (13) |
| For reference, |     | we also | directly | optimize |     | for the | physical |      | m           |     |     |     |      |
gt
| parametersbasedontheground-truthtrajectoriesp |     |     |     |     |     |     | 1:N with- |     |     |     |     |     |     |
| --------------------------------------------- | --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
out the image encoder. For this we use the first state as an We observe that only either one of mass or friction can be
input to the differentiable(cid:20)physics engine. In this case, the inferredatatime.Thus,inourexperimentswefixoneofthe
| lossfunctionis |     | L      | =   | e(x gt,xˆ | ).  |     |     | parametersandlearntheother. |     |     |     |     |     |
| -------------- | --- | ------ | --- | --------- | --- | --- | --- | --------------------------- | --- | --- | --- | --- | --- |
|                |     | sys-id |     | i i       | i   |     |     |                             |     |     |     |     |     |
123

| 10  |     |     |     |     | InternationalJournalofComputerVision(2022)130:3–16 |     |     |
| --- | --- | --- | --- | --- | -------------------------------------------------- | --- | --- |
Table3 Systemidentificationresults(bluelines)forthe3scenarios.Groundtruthisshownasredlines
Inference Blockpushedonaflatplane Block sliding down the Blockcollidingwithanother
|      |     |     |     | inclinedplane |     | block |     |
| ---- | --- | --- | --- | ------------- | --- | ----- | --- |
| Mass |     |     |     | Notfeasible   |     |       |     |
position
|     | trajectoryerror:0.7% |     |     |     |     | positiontrajectoryerror:1.2% |     |
| --- | -------------------- | --- | --- | --- | --- | ---------------------------- | --- |
Coefficientoffriction
|                                      | positiontrajectoryerror:0.5% |     |     | positiontrajectoryerror:0.7% |     |     |     |
| ------------------------------------ | ---------------------------- | --- | --- | ---------------------------- | --- | --- | --- |
| 4.1.2 BlockCollidingWithAnotherBlock |                              |     |     | 4.2 Results                  |     |     |     |
Tolearnbothmassandcoefficientoffrictionsimultaneously, We simulated the scenarios in 3D using the bullet physics
weintroduceasecondblockwithknownmass(m )madeof engineusingPyBullet.1 Notethatthebulletphysicsengine
2
thesamematerialasthefirstone.Thisensuresthatthecoef- is different to the LCP physics engine in our network and
ficientoffriction(μ)betweentheplaneandthetwoblocksis
canyieldqualitativelyandnumericallydifferentresults.The
same.Sincewearepushingtheblocks,aftercollision,both bodiesareinitializedatrandomlocationstocoverthewhole
blocksmovetogether.Inthe1DexampleinFig.5(bottom workspace.Randomforcesbetween5and20Nareapplied
left), when applied an external force (f ), the equation to at each time step. These forces are applied in +x, −x, +y
ext
calculatethelinearvelocitiesv and−ydirectionswhicharechosenatrandombutkeptcon-
1/2,t+h ofbothobjectsinthe
nexttimestepbecomes stantforasingletrajectorywhilethemagnitudeoftheforces
|     |     |     |     | randomly     | varies in each   | time step. In | total, 1000 different |
| --- | --- | --- | --- | ------------ | ---------------- | ------------- | --------------------- |
|     |     |     |     | trajectories | are created with | 300 time      | steps each for each   |
(cid:7)
|     | f ex t |     | f   |     |     |     | ×   |
| --- | ------ | --- | --- | --- | --- | --- | --- |
v 1,t+h =v + h−μgh, v 2,t+h =v + h−μgh, s c e n a ri o . W e r e n de r t o p - d o w n v i e w s a t 1 2 8 1 2 8 resolu-
| 1t  |     | 2t  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
m 1 m 2 ti o n . T r a in in g a n d te s t d a t a a re s p l i tw i th ra t io 9 : 1 .
(14)
|     |     |     |     | For evaluation | we show | the evolution | of the physical |
| --- | --- | --- | --- | -------------- | ------- | ------------- | --------------- |
parametersduringthetraining.Wealsogivetheaveragerel-
whereμgm andμgm arefrictionalforcesactingoneach ative position error by the encoder which is the average of
1 2
|            | (cid:7)                                 |     |     | thedifferencebetweengroundtruthpositionsandestimated |     |     |     |
| ---------- | --------------------------------------- | --- | --- | ---------------------------------------------------- | --- | --- | --- |
| blockand f | istheequivalentforceonthesecondbodywhen |     |     |                                                      |     |     |     |
movingtogether.Now,inourexperimentswecanlearnboth posesdividedbyobjectsize.
massandcoefficientoffrictiontogethergiventherestofthe
parametersintheequation.
4.2.1 SystemIdentificationResults
4.1.3 BlockFreefallandSlidingDownonanInclinedPlane
|                  |                  |          |                | As a baseline | result, system | identification | (see Sect. 3.2.3) |
| ---------------- | ---------------- | -------- | -------------- | ------------- | -------------- | -------------- | ----------------- |
| In this scenario | the block slides | down the | inclined plane |               |                |                |                   |
canbeachievedwithin200epochswithanaverageposition
after experiencing a freefall as shown in Fig. 5 (right). In errorforallthescenariosbetween0.7and1.2%.Table3plots
the1Dexample,sincethefreefallisunconstrained(ignoring
theestimatesofthephysicalparameters.Theyreachnominal
| airresistance),thevelocityupdateisgivenbyv |     |     | =v +gh. |                         |     |     |     |
| ------------------------------------------ | --- | --- | ------- | ----------------------- | --- | --- | --- |
|                                            |     |     | t+h t   | valueswithhighaccuracy. |     |     |     |
Forblockslidingdownonaninclinedplane,theequationto
calculatevelocityinthenexttimeis
| whereθ | istheplaneinclination.Wecanseethatwecan |     |     |     |     |     |     |
| ------ | --------------------------------------- | --- | --- | --- | --- | --- | --- |
onlyinferthecoefficientoffrictionμandduetothefreefall
| wedonotneedtoapplyadditionalforces. |     |     |     | 1 https://pybullet.org |     |     |     |
| ----------------------------------- | --- | --- | --- | ---------------------- | --- | --- | --- |
123

| InternationalJournalofComputerVision(2022)130:3–16                         |                           |                          |                                 |     |     |     |     |     | 11  |
| -------------------------------------------------------------------------- | ------------------------- | ------------------------ | ------------------------------- | --- | --- | --- | --- | --- | --- |
| hturtdnuorgehtotesolc)senileulb(defiitnedillewerasretemaraplacisyhpehT.)5= | %8:rorreecnerefninoitisop | ◦                        |                                 |     |     |     |     |     |     |
|                                                                            |                           | 8:rorreecnerefninoitator | 4.2.2 SupervisedLearningResults |     |     |     |     |     |     |
WetrainournetworkusingthesupervisedlossinSect.3.2.1.
|     |     |     | We warm | up the | encoder | by pre-training |     | with | ground truth |
| --- | --- | --- | ------- | ------ | ------- | --------------- | --- | ---- | ------------ |
kcolbrehtonahtiwgnidillockcolB
|     |     |     | poses so    | that when | optimizing  |            | for physics | parameters | the         |
| --- | --- | --- | ----------- | --------- | ----------- | ---------- | ----------- | ---------- | ----------- |
|     |     |     | training    | of the    | encoder is  | stable.    | We then     | continue   | training    |
|     |     |     | the encoder | on        | the full    | supervised | loss.       | From       | Table 4, we |
|     |     |     | observe     | that all  | the learned | physical   | parameters  |            | (in blue)   |
slightlyoscillatearoundthegroundtruthvalues(inred).The
averageinferredpositionerrorforallthescenariosisbetween
2and8%andtheaverageinferredrotationerrorforthecol-
◦
|     |     |     | lision scenario |     | is 8 . Our | experiments | show | that | this level |
| --- | --- | --- | --------------- | --- | ---------- | ----------- | ---- | ---- | ---------- |
ofaccuracyintheestimatedinitialstatessufficesforrobust
parameterlearning.
|     |     | %5:rorreecnerefninoitisop | 4.2.3 Self-SupervisedLearningResults |       |             |     |                   |     |          |
| --- | --- | ------------------------- | ------------------------------------ | ----- | ----------- | --- | ----------------- | --- | -------- |
|     |     |                           | Now, we                              | train | the network | in  | a self-supervised |     | way (see |
enalpdenilcniehtnwodgnidilskcolB
Sect.3.2.2).Inthisexperiment,wegeneratesequenceswhere
theobjectsstartatrandomlocationswithzeroinitialveloc-
|     |     |     | ity, since | the initial | velocity | estimate | is  | ambiguous | for our |
| --- | --- | --- | ---------- | ----------- | -------- | -------- | --- | --------- | ------- |
self-supervisedlearningapproach.Weobtainaverageveloc-
|     |     |     | ities from | the | estimated | poses | (Eq. (9)). | Since | the pose |
| --- | --- | --- | ---------- | --- | --------- | ----- | ---------- | ----- | -------- |
σhtiwretlfinaissuaGahtiwshcoperevodehtooms(soiranecs3ehtrofstlusergninraeldesivrepuS estimation error is high in self-supervised experiments, the
accuracyinvelocityespeciallyatthebeginningoftrainingis
elbisaeftoN
|     |     |     | not sufficient | for | self-supervised |     | learning. | We  | pre-train the |
| --- | --- | --- | -------------- | --- | --------------- | --- | --------- | --- | ------------- |
encoderinanencoder-decoderwaysothatwhenoptimizing
|     |     |     | for physics | parameters |     | the training | is stable. | We  | continue |
| --- | --- | --- | ----------- | ---------- | --- | ------------ | ---------- | --- | -------- |
trainingtheencoderonthefullself-supervisedloss.Topro-
|     |                           |                           | vide the      | network | with gradients |     | for localizing |               | the objects, |
| --- | ------------------------- | ------------------------- | ------------- | ------- | -------------- | --- | -------------- | ------------- | ------------ |
|     |                           |                           | weuseGaussian |         | smoothing      | on  | theinputand    | reconstructed |              |
|     | %4:rorreecnerefninoitisop | %2:rorreecnerefninoitisop |               |         |                |     |                |               |              |
imagesstartingfromkernelsize128andstandarddeviation
|     |     |     | 128, and  | reducing | it to            | kernel | size 5 and | standard | devia-     |
| --- | --- | --- | --------- | -------- | ---------------- | ------ | ---------- | -------- | ---------- |
|     |     |     | tion 2 by | the      | end of training. |        | From Table | 5,       | we observe |
thatourapproachcanstillrecoverthephysicalparametersat
goodaccuracy.Expectably,theyarelessaccuratethaninthe
enalptaflanodehsupkcolB
|     |     |     | supervised | learning | experiment. |     | The average | inferred | posi- |
| --- | --- | --- | ---------- | -------- | ----------- | --- | ----------- | -------- | ----- |
tionerrorforallthescenariosisbetween9and15%andthe
|     |     |     | average | inferred | rotation | error | for the collision |     | scenario is |
| --- | --- | --- | ------- | -------- | -------- | ----- | ----------------- | --- | ----------- |
◦
10 .Throughtheuseofspatialtransformersourapproachis
limitedtorenderingtop-downviewsandcannothandle3D
translationandrotationinourthirdscenario.
4.3 QualitativeVideoPredictionResults
ThelearnedmodelinSect.4.2.3canbeusedforvideopredic-
noitcirffotneicfifeoC
tion.TheimagesinthetoprowinFig.6aandbaretheground
)senilder(seulav truth, the images in the middle row are the reconstructions
fromthepredictedtrajectoriesbyournetworkandtheimages
ecnerefnI in the bottom row are the difference images. We roll out a
4elbaT
ssaM 180 frame (3 seconds) trajectory. We can observe that the
positionsoftheobjectsarewellpredictedbyourapproach,
123

12 InternationalJournalofComputerVision(2022)130:3–16
Table5 Self-supervisedlearningresultsforthepushingandcollision ingcase,thephysicalparametersareidentified(bluelines)closetothe
scenarios(smoothedoverepochswithaGaussianfilterwithσ = 5). groundtruthvalues(redlines)
Whiletheencodererrorisslightlyhigherthaninthesupervisedlearn-
Inference Blockpushedonaflatplane Blockcollidingwithanotherblock
Mass
positioninferenceerror:9% positioninferenceerror:15%
Coefficientoffriction
◦
positioninferenceerror:9% rotationinferenceerror:10
Fig.6 Qualitativevideopredictionresultsforblockpushing(left)andcollisionscenarios(right)withourmethod.Top:simulatedimages(from
lefttorightframes0,30,60,120,180)Middle:predictedimagesbyourapproach.Bottom:differenceimages.
Fig.7 Qualitativevideopredictionresultsofourmethod(left)andtheMLPbaseline(right)forthepushingscenario.Top:simulatedimages(from
lefttorightframes0,20,40,60,80,120).Middle:predictedimages.Bottom:differenceimages
123

| InternationalJournalofComputerVision(2022)130:3–16 |     |     |     |     |     |     |     | 13  |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Fig.8 Qualitativevideopredictionresultsofourmethod(left)andtheMLPbaseline(right)forthecollisionscenario.Top:simulatedimages(from
lefttorightframes0,20,40,60,80,120).Middle:predictedimages.Bottom:differenceimages
Fig.9 Comparisonofposeerror(relativetoobjectsizeinpercent,mean:lines,std.var.:shadedarea)forvaryingpredictionhorizonsfortheMLP
baseline(red)andourapproach(blue)intheblockpushing(left)andcollisionscenarios(right).(a)Pushingscenario(b)Collisionscenario
Fig.10 Qualitativevideopredictionresultsofourmethod(left)andtheMLPbaseline(right)forthepushingscenariofornewforcedistribution.
Top:simulatedimages(fromlefttorightframes0,12,24,36,48,60).Middle:predictedimages.Bottom:differenceimages
(ξ
while the approach yields small inaccuracies in predicting velocity t ) and the applied force vector (f t ) and outputs
rotationswhichoccurafterthecollisionoftheobjects. thechangeinposeandvelocity((cid:6)x ,(cid:6)ξ ).Sincetheoutput
|     |     |     |     |     |     | t   | t   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
ofthenetworkdoesnotguaranteethattheobjectslieinside
|     |     |     |     | the frame after | a forward | roll out, we stabilize | the training |     |
| --- | --- | --- | --- | --------------- | --------- | ---------------------- | ------------ | --- |
4.4 BaselineMLPPrediction
|     |     |     |     | by an additional | penalty term | to the outputs | of the MLP | to  |
| --- | --- | --- | --- | ---------------- | ------------ | -------------- | ---------- | --- |
keeptheobjectsintheframeinthefollowinglossfunction
Wecompareourapproachagainstabaselinemethodinwhich
| the physics engine | is replaced | by a multi-layer | perceptron |     |          |          |     |     |
| ------------------ | ----------- | ---------------- | ---------- | --- | -------- | -------- | --- | --- |
|                    |             |                  |            |     | (cid:19) | (cid:19) |     |     |
(MLP) network with three hidden layers (10 features each 1 (cid:19) (cid:19)2
|     |     |     |     |     | = (cid:19)I | g t −I r e c(cid:19) |     |     |
| --- | --- | --- | --- | --- | ----------- | -------------------- | --- | --- |
for pushing and 20 features each for collision scenarios), L self-supervised-MLP :
|     |     |     |     |     | N        | 1 : N 1 N |     |     |
| --- | --- | --- | --- | --- | -------- | --------- | --- | --- |
|     |     |     |     |     | (cid:19) | 2(cid:19) |     |     |
w h il e r e tai n i n g t h e re s to f th e a rc h i te c t u r e .T h e M L P n e tw o r k α (cid:19) (cid:19) 2
|     |     |     |     |     | + (cid:19)I | g t −I ˆ r e c (cid:19) |     |     |
| --- | --- | --- | --- | --- | ----------- | ----------------------- | --- | --- |
tak e s t h e c o n c a t e na te d v e ct o r o f c u r r e n t po s e (x ), c u rr e n t : :
|     |     |     | t   |     | N   | 1 N 1 N |     |     |
| --- | --- | --- | --- | --- | --- | ------- | --- | --- |
2
123

| 14  |     |     |     |     | InternationalJournalofComputerVision(2022)130:3–16 |     |     |
| --- | --- | --- | --- | --- | -------------------------------------------------- | --- | --- |
Fig.11 Qualitativevideopredictionresultsofourmethod(left)andtheMLPbaseline(right)forthecollisionscenariofornewforcedistribution.
Top:simulatedimages(fromlefttorightframes0,12,24,36,48,60).Middle:predictedimages.Bottom:differenceimages
Fig.12 Generalizationtodifferentforcedistribution.Comparisonof (red)andourapproach(blue)intheblockpushing(left)andcollision
relativeposeerror(relativetoobjectsizeinpercent,mean:lines,std. scenarios(right).(a)Pushingscenario(b)Collisionscenario
var.:shadedarea)forvaryingpredictionhorizonsfortheMLPbaseline
(cid:18)N (cid:16)(cid:19) (cid:21) (cid:21) (cid:19) b. For the prediction error plots, we sample 20 trajectories
|     |     | (cid:19) max((cid:21) xrec(cid:21)−x | ,0)(cid:19)2 |     |     |     |     |
| --- | --- | ------------------------------------ | ------------ | --- | --- | --- | --- |
+γ
|     |     | i   | max 2 | andcalculatemeanandstandarddeviationperframe.Inthe |     |     |     |
| --- | --- | --- | ----- | -------------------------------------------------- | --- | --- | --- |
i=1 (cid:17) collisionscenario,Fig.8,weseethattheMLPnetworkisnot
|     | (cid:19)               | (cid:21) (cid:21)           | (cid:19) |     |     |     |     |
| --- | ---------------------- | --------------------------- | -------- | --- | --- | --- | --- |
|     | +(cid:19) max((cid:21) | yrec(cid:21)−y ,0)(cid:19)2 |          |     |     |     |     |
abletocapturethemorecomplexdynamicsinvolvedincol-
|     |     | i max | 2   |              |              |               |                    |
| --- | --- | ----- | --- | ------------ | ------------ | ------------- | ------------------ |
|     |     |       |     | lisions.Note | that the MLP | baseline does | not infer physical |
whereIgt isthegroundtruthframe,Irecisthereconstructed parameterssuchasmassorfriction.
|                               |     | ˆrec                 |     | This also | becomes | evident when | we apply the models |
| ----------------------------- | --- | -------------------- | --- | --------- | ------- | ------------ | ------------------- |
| framefromencoderinferredpose, |     | I isthereconstructed |     |           |         |              |                     |
frame from MLP predicted pose, γ is the weight at which to unseen forces. We perform roll outs for 60 frames on a
theMLPispenalized,xrec yrec dataset with different force distribution than that was used
and aretheposespredicted
|     | i   | i   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
byMLPand x and y arethemaximumlimitsinthe duringtraining.Forthesegeneralizationexperimentsweuse
max max
|     |     |     |     | auniformforcedistributionbetween30N |     |     | and40N whichis |
| --- | --- | --- | --- | ----------------------------------- | --- | --- | -------------- |
frame.
Therolloutsizeinthetrainingsetis30framesandinthe distinctfromtheforcesusedfortraining.Figures10and 11
|     |     |     |     | show the | qualitative video | prediction | results for prediction |
| --- | --- | --- | --- | -------- | ----------------- | ---------- | ---------------------- |
evaluationsetis120frames.Fortrainingweemployasimilar
procedurelikeforself-supervisedexperiments.Wewarm-up with our method and baseline method for pushing and col-
lisionscenarios,respectively.Fromthepredictionerrorover
theencoderbytrainingitstandalonefor7000epochsandthen
starttrainingtheMLPtogetherwiththeencoderfor50000 20 sample trajectories in Fig. 12 we can see that the error
oftheMLPbaselineshootsupevenfora60framerollout,
moreepochsoruntilconvergence.
WeinitializeourmethodandtheMLPbaselinewiththe whileourphysics-basedapproachgeneralizesclearlybetter.
| output of their | encoder | and predict 120 frames. | Figures 7 |     |     |     |     |
| --------------- | ------- | ----------------------- | --------- | --- | --- | --- | --- |
and 8showthequalitativevideopredictionresultsforpre- 4.5 DiscussionandLimitations
dictionwithourmethodandtheMLPbaselineforpushing
and collision scenarios, respectively. We see that the error Ourapproachachievesphysicalparameteridentificationand
growthinourmethodissmallerwhencomparedtotheMLP CNNparameterlearningbysupervisedandself-supervised
baseline.TheresultsareshownquantitativelyinFig.9aand learningintheevaluatedscenarios.ItoutperformsanMLP
123

| InternationalJournalofComputerVision(2022)130:3–16 |     |     |     |     |     |     |     |     |     |     |     |     | 15  |
| -------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
baselinemodelintermsofaccuracyandgeneralization.We tation, distribution and reproduction in any medium or format, as
havestudiedobservabilityandfeasibilityoflearningphysical long as you give appropriate credit to the original author(s) and the
|            |     |       |           |     |               |        | source, provide | a   | link to | the Creative | Commons | licence, | and indi- |
| ---------- | --- | ----- | --------- | --- | ------------- | ------ | --------------- | --- | ------- | ------------ | ------- | -------- | --------- |
| parameters | and | video | embedding | by  | our approach. | At its |                 |     |         |              |         |          |           |
cateifchangesweremade.Theimagesorotherthirdpartymaterial
| current | stage, | our architecture |     | makes | several | assumptions |     |     |     |     |     |     |     |
| ------- | ------ | ---------------- | --- | ----- | ------- | ----------- | --- | --- | --- | --- | --- | --- | --- |
inthisarticleareincludedinthearticle’sCreativeCommonslicence,
on the scenes which could be addressed in future research. unlessindicatedotherwiseinacreditlinetothematerial.Ifmaterial
Our approach for using 2D spatial transformers for image is not included in the article’s Creative Commons licence and your
|     |     |     |     |     |     |     | intended | use is not | permitted | by  | statutory regulation |     | or exceeds the |
| --- | --- | --- | --- | --- | --- | --- | -------- | ---------- | --------- | --- | -------------------- | --- | -------------- |
generationrestrictstheself-supervisedlearningapproachto
permitteduse,youwillneedtoobtainpermissiondirectlyfromthecopy-
knownobjectshapeandappearanceandtopdownviews.For
rightholder.Toviewacopyofthislicence,visithttp://creativecomm
realscenesourmethodsneedsinformationabouttheapplied ons.org/licenses/by/4.0/.
forceswhichcanbeobtainedfromaknowndynamicsmodel
| of the interacting |     | device | (e.g. | of a robot) | or  | force sensors. |     |     |     |     |     |     |     |
| ------------------ | --- | ------ | ----- | ----------- | --- | -------------- | --- | --- | --- | --- | --- | --- | --- |
Additionally,ourmodelcurrentlyassumesthattheforcesare
References
directlyappliedatthecenteroftheobject.Itwouldrequire
extensions,forinstance,toalsoestimatethepointofcontact
Amos,B.,Kolter,J.Z.(2017)Optnet:Differentiableoptimizationasa
anddirectionoftheappliedforcesusingtheCNNencoder.
layerinneuralnetworks.In:InternationalConferenceonMachine
Forself-supervisedlearning,methodsforbridgingthesim-
Learning,p.136-145
to-realdomaingaphavetobeinvestigated. Anitescu,M.,&Potra,F.A.(1997).Formulatingdynamicmulti-rigid-
bodycontactproblemswithfrictionassolvablelinearcomplemen-
tarityproblems.NonlinearDynamics,14,231–247.
deAvilaBelbute-Peres,F.,Smith,K.,Allen,K.,Tenenbaum,J.,Kolter,
5 Conclusion J.Z.(2018)End-to-enddifferentiablephysicsforlearningandcon-
trol.In:AdvancesinNeuralInformationProcessingSystems,pp.
7178–7189
| In this | article | we study | supervised |     | and self-supervised |     |     |     |     |     |     |     |     |
| ------- | ------- | -------- | ---------- | --- | ------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Babaeizadeh,M.,Finn,C.,Erhan,D.,Campbell,R.,Levine,S.(2018)
deep learning approaches which learn image encodings Stochastic variational video prediction. In: Proceedings of the
and identify physical parameters. Our deep neural network InternationalConferenceonLearningRepresentations
|              |            |     |                |         |     |                | Chen, R.T.Q., | Li, | X., Grosse,        | R.B., | Duvenaud,      | D.K.          | (2018) Isolat- |
| ------------ | ---------- | --- | -------------- | ------- | --- | -------------- | ------------- | --- | ------------------ | ----- | -------------- | ------------- | -------------- |
| architecture | integrates |     | differentiable | physics |     | with a spatial |               |     |                    |       |                |               |                |
|              |            |     |                |         |     |                | ing sources   |     | of disentanglement |       | in variational | autoencoders. | In:            |
transformernetworklayertolearnaphysicallatentrepresen-
AdvancesinNeuralInformationProcessingSystems,pp.2610–
| tationofvideoandappliedforces.Forsupervisedlearning,an |     |     |     |     |     |     | 2620 |     |     |     |     |     |     |
| ------------------------------------------------------ | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
encoderregressestheinitialobjectstatefromimages.Self- Clevert, D.A., Unterthiner, T., Hochreiter, S. (2016) Fast and accu-
supervisedlearningisachievedthroughtheimplementation ratedeepnetworklearningbyexponentiallinearunits(elus).In:
ProceedingsoftheInternationalConferenceonLearningRepre-
| of a spatial | transformer |     | which | decodes | the predicted | posi- |     |     |     |     |     |     |     |
| ------------ | ----------- | --- | ----- | ------- | ------------- | ----- | --- | --- | --- | --- | --- | --- | --- |
sentations
tionsbytheencoderandthephysicsenginebackintoimages.
Cline,M.B.(2002)Rigidbodysimulationwithcontactandconstraints.
Thisway,themodelcanalsobeusedforvideopredictionwith Master’sthesis.https://doi.org/10.14288/1.0051676
knownactionsbylettingthephysicsenginepredictpositions Degrave,J.,Hermans,M.,Dambre,J.,&Wyffels,F.(2016).Adiffer-
entiablephysicsenginefordeeplearninginrobotics.Frontiersin
| and velocities |     | conditioned | on  | the actions. | We  | evaluate our |     |     |     |     |     |     |     |
| -------------- | --- | ----------- | --- | ------------ | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
Neurorobotics.https://doi.org/10.3389/fnbot.2019.00006
approachinscenarioswhichincludeobjectpushing,sliding
|     |     |     |     |     |     |     | Finn, C., | Goodfellow, | I.J., | Levine, | S. (2016) | Unsupervised | learning |
| --- | --- | --- | --- | --- | --- | --- | --------- | ----------- | ----- | ------- | --------- | ------------ | -------- |
and collisions and compare our results with an MLP base- forphysicalinteractionthroughvideoprediction.In:Advancesin
line.Weanalyzetheobservabilityofphysicalparametersand NeuralInformationProcessingSystems,pp.64–72
|                   |     |                      |     |     |          |            | Finn, C., | Levine, | S. (2017) | Deep | visual foresight | for | planning robot |
| ----------------- | --- | -------------------- | --- | --- | -------- | ---------- | --------- | ------- | --------- | ---- | ---------------- | --- | -------------- |
| assess thequality |     | of thereconstruction |     |     | of these | parameters |           |         |           |      |                  |     |                |
motion.In:InternationalConferenceonRoboticsandAutomation,
| using our | learning | approaches. |     | In future | work | we plan to |     |     |     |     |     |     |     |
| --------- | -------- | ----------- | --- | --------- | ---- | ---------- | --- | --- | --- | --- | --- | --- | --- |
pp.2786–2793
investigate further scenarios including learning the restitu- Greydanus,S.,Dzamba,M.,Yosinski,J.(2019)Hamiltonianneuralnet-
tion parameter and extend our self-supervised approach to works.In:AdvancesinNeuralInformationProcessingSystems,
pp.15379–15389
realscenesandfull3Dmotionofobjects.
Hafner,D.,Lillicrap,T.,Fischer,I.,Villegas,R.,Ha,D.,Lee,H.,David-
son,J.(2019)Learninglatentdynamicsforplanningfrompixels.
Acknowledgements WeacknowledgesupportfromCyberValley,the In:InternationalConferenceonMachineLearning,pp.2555–2565
Max Planck Society, and the German Federal Ministry of Educa- Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory.
Neuralcomputation,9,1735–80.
| tion and | Research | (BMBF) | through | the Tuebingen | AI  | Center (FKZ: |     |     |     |     |     |     |     |
| -------- | -------- | ------ | ------- | ------------- | --- | ------------ | --- | --- | --- | --- | --- | --- | --- |
Jaderberg,M.,Simonyan,K.,Zisserman,A.,Kavukcuoglu,K.(2015)
01IS18039B).TheauthorsthanktheInternationalMaxPlanckResearch
Spatialtransformernetworks.In:AdvancesinNeuralInformation
SchoolforIntelligentSystems(IMPRS-IS)forsupportingJanAchter-
ProcessingSystems,pp.2017–2025
hold.
|     |     |     |     |     |     |     | Jaques, M., | Burke, | M., Hospedales, |     | T.M. (2020) | Physics-as-inverse- |     |
| --- | --- | --- | --- | --- | --- | --- | ----------- | ------ | --------------- | --- | ----------- | ------------------- | --- |
graphics:Jointunsupervisedlearningofobjectsandphysicsfrom
| Funding | Open Access | funding | enabled | and | organized | by Projekt |     |     |     |     |     |     |     |
| ------- | ----------- | ------- | ------- | --- | --------- | ---------- | --- | --- | --- | --- | --- | --- | --- |
video.ProceedingsoftheInternationalConferenceonLearning
DEAL.
Representations
Open Access This article is licensed under a Creative Commons Kandukuri,R.,Achterhold,J.,Moeller,M.,Stueckler,J.(2020)Learn-
Attribution4.0InternationalLicense,whichpermitsuse,sharing,adap- ingtoidentifyphysicalparametersfromvideousingdifferentiable
123

16 InternationalJournalofComputerVision(2022)130:3–16
physics.In:Proceedingsofthe42thGermanConferenceonPattern Smith,R.:Opendynamicsengine(2008).http://www.ode.org/.
Recognition(GCPR) Srivastava,N.,Mansimov,E.,Salakhutdinov,R.(2015)Unsupervised
Kloss,A.,Schaal,S.,&Bohg,J.(2017).Combininglearnedandanalyt- learning of video representations using lstms. In: International
icalmodelsforpredictingactioneffects.CoRRabs/1710.04102. ConferenceonMachineLearning
Mattingley,J.,&Boyd,S.(2012).Cvxgen:Acodegeneratorforembed- Stewart, D. (2000). Rigid-body dynamics with friction and impact.
dedconvexoptimization.OptimizationandEngineering.https:// SIAMRev,42,3–39.https://doi.org/10.1137/S0036144599360110
doi.org/10.1007/s11081-011-9176-9 Watters,N.,Zoran,D.,Weber,T.,Battaglia,P.,Pascanu,R.,Tacchetti,
Mottaghi, R., Bagherinezhad, H., Rastegari, M., Farhadi, A. (2016) A.(2017)Visualinteractionnetworks:Learningaphysicssimu-
Newtonian scene understanding: Unfolding the dynamics of latorfromvideo.In:AdvancesinNeuralInformationProcessing
objectsinstaticimages.In:ProceedingsoftheIEEEConference Systems
onComputerVisionandPatternRecognition Ye,T.,Wang,X.,Davidson,J.,Gupta,A.(2018)Interpretableintuitive
Mottaghi,R.,Rastegari,M.,Gupta,A.,Farhadi,A.(2016)“Whathap- physicsmodel.In:EuropeanConferenceonComputerVision
pens if...” learning to predict the effect of forces in images. In: Zhu,D.,Munderloh,M.,Rosenhahn,B.,Stückler,J.(2019)Learningto
EuropeanConferenceonComputerVision disentanglelatentphysicalfactorsforvideoprediction.In:German
Runia, T.F.H., Gavrilyuk, K., Snoek, C.G.M., Smeulders, A.W.M. ConferenceonPatternRecognition
(2020) Cloth in the wind: A case study of estimating physical
measurement through simulation. In: Proceedings of the IEEE
Publisher’sNote SpringerNatureremainsneutralwithregardtojuris-
ConferenceonComputerVisionandPatternRecognition
dictionalclaimsinpublishedmapsandinstitutionalaffiliations.
Shi, X., Chen, Z., Wang, H., Yeung, D.Y., Wong, W.k., Woo, W.c.
(2015)Convolutionallstmnetwork:Amachinelearningapproach
forprecipitationnowcasting.In:AdvancesinNeuralInformation
ProcessingSystems,pp.802–810
123