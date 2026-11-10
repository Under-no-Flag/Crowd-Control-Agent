PublishedasaconferencepaperatICLR2021
∇Sim: DIFFERENTIABLE SIMULATION FOR SYSTEM
IDENTIFICATION AND VISUOMOTOR CONTROL
https://gradsim.github.io
KrishnaMurthyJatavallabhula∗1,3,4,MilesMacklin∗2,FlorianGolemo1,3,VikramVoleti3,4,Linda
Petrini3,MartinWeiss3,4,BreandanConsidine3,5,JérômeParent-Lévesque3,5,KevinXie2,6,7,Kenny
Erleben8,LiamPaull1,3,4,FlorianShkurti6,7,DerekNowrouzezahrai3,5,andSanjaFidler2,6,7
1MontrealRoboticsandEmbodiedAILab,2NVIDIA,3Mila,4UniversitédeMontréal,5McGill,
6UniversityofToronto,7VectorInstitute,8UniversityofCopenhagen
Figure1:∇Simisaunifieddifferentiablerenderingandmultiphysicsframeworkthatallowssolvingarangeof
controlandparameterestimationtasks(rigidbodies,deformablesolids,andcloth)directlyfromimages/video.
ABSTRACT
Weconsidertheproblemofestimatinganobject’sphysicalpropertiessuchasmass,
friction,andelasticitydirectlyfromvideosequences. Suchasystemidentification
problemisfundamentallyill-posedduetothelossofinformationduringimage
formation. Currentsolutionsrequireprecise3Dlabelswhicharelabor-intensive
to gather, and infeasible to create for many systems such as deformable solids
orcloth. Wepresent∇Sim,aframeworkthatovercomesthedependenceon3D
supervisionbyleveragingdifferentiablemultiphysicssimulationanddifferentiable
renderingtojointlymodeltheevolutionofscenedynamicsandimageformation.
Thisnovelcombinationenablesbackpropagationfrompixelsinavideosequence
throughtotheunderlyingphysicalattributesthatgeneratedthem. Moreover,our
unifiedcomputationgraph–spanningfromthedynamicsandthroughtherendering
process–enableslearninginchallengingvisuomotorcontroltasks,withoutrelying
onstate-based(3D)supervision,whileobtainingperformancecompetitivetoor
betterthantechniquesthatrelyonprecise3Dlabels.
1 INTRODUCTION
Accuratelypredictingthedynamicsandphysicalcharacteristicsofobjectsfromimagesequencesisa
long-standingchallengeincomputervision. Thisend-to-endreasoningtaskrequiresafundamental
understandingofboththeunderlyingscenedynamicsandtheimagingprocess. Imaginewatchinga
shortvideoofabasketballbouncingoffthegroundandask: “Canweinferthemassandelasticity
oftheball,predictitstrajectory,andmakeinformeddecisions,e.g.,howtopassandshoot?” These
seeminglysimplequestionsareextremelychallengingtoanswerevenformoderncomputervision
models. Theunderlyingphysicalattributesofobjectsandthesystemdynamicsneedtobemodeled
andestimated,allwhileaccountingforthelossofinformationduring3Dto2Dimageformation.
Dependingontheassumptionsonthescenestructreanddynamics,threetypesofsolutionsexist:
black,grey,orwhitebox.Blackboxmethods(Wattersetal.,2017;Xuetal.,2019b;Janneretal.,2019;
Changetal.,2016)modelthestateofadynamicalsystem(suchasthebasketball’strajectoryintime)
asalearnedembeddingofitsstatesorobservations. Thesemethodsrequirefewpriorassumptions
about the system itself, but lack interpretability due to entangled variational factors (Chen et al.,
2016)orduetotheambiguitiesinunsupervisedlearning(Greydanusetal.,2019;Cranmeretal.,
2020b). Recently, grey box methods (Mehta et al., 2020) leveraged partial knowledge about the
systemdynamicstoimproveperformance. Incontrast, whiteboxmethods(Degraveetal.,2016;
∗Equalcontribution
1
1202
rpA
6
]VC.sc[
1v64620.4012:viXra

PublishedasaconferencepaperatICLR2021
Figure2: ∇Sim: Givenvideoobservationsofanevolvingphysicalsystem(e),werandomlyinitializescene
objectproperties(a)andevolvethemovertimeusingadifferentiablephysicsengine(b),whichgeneratesstates.
Ourrenderer(c)processesstates,objectverticesandglobalrenderingparameterstoproduceimageframesfor
computingourloss.Webackpropthroughthiscomputationgraphtoestimatephysicalattributesandcontrols.
Existingmethodsrelysolelyondifferentiablephysicsenginesandrequiresupervisioninstate-space(f),while
∇Simonlyneedsimage-spacesupervision(g).
Liangetal.,2019;Huetal.,2020;Qiaoetal.,2020)imposepriorknowledgebyemployingexplicit
dynamicsmodels,reducingthespaceoflearnableparametersandimprovingsysteminterpretability.
Mostnotablyinourcontext, alloftheseapproachesrequireprecise3Dlabels–whicharelabor-
intensivetogather,andinfeasibletogenerateformanysystemssuchasdeformablesolidsorcloth.
Weeliminatethedependenceofwhiteboxdynamicsmethodson3Dsupervisionbycoupling
explicit(anddifferentiable)modelsofscenedynamicswithimageformation(rendering)1.
Explicitlymodelingtheend-to-enddynamicsandimageformationunderlyingvideoobservations
is challenging, even with access to the full system state. This problem has been treated in the
vision,graphics,andphysicscommunities(Pharretal.,2016;Macklinetal.,2014),leadingtothe
developmentofrobustforwardsimulationmodelsandalgorithms. Thesesimulatorsarenotreadily
usableforsolvinginverseproblems,dueinparttotheirnon-differentiability. Assuch,applicationsof
black-boxforwardprocessesoftenrequiresurrogategradientestimatorssuchasfinitedifferences
orREINFORCE(Williams,1992)toenableanylearning. Likelihood-freeinferenceforblack-box
forwardsimulators(Ramosetal.,2019;Cranmeretal.,2020a;Kulkarnietal.,2015;Yildirimetal.,
2017; 2015; 2020; Wu et al., 2017b) has led to some improvements here, but remains limited in
termsofdataefficiencyandscalabilitytohighdimensionalparameterspaces. Recentprogressin
differentiablesimulationfurtherimprovesthelearningdynamics,howeverwestilllackamethodfor
end-to-enddifferentiationthroughtheentiresimulationprocess(i.e.,fromvideopixelstophysical
attributes),aprerequisiteforeffectivelearningfromvideoframesalone.
Wepresent∇Sim,aversatileend-to-enddifferentiablesimulatorthatadoptsaholistic,unifiedview
ofdifferentiabledynamicsandimageformation(cf.Fig.1,2). Existingdifferentiablephysicsengines
onlymodeltime-varyingdynamicsandrequiresupervisioninstatespace(usually3Dtracking). We
additionallymodeladifferentiableimageformationprocess,thusonlyrequiringtargetinformation
specifiedinimagespace. Thisenablesustobackpropagate(Griewank&Walther,2003)training
signalsfromvideopixelsallthewaytotheunderlyingphysicalanddynamicalattributesofascene.
Ourmaincontributionsare:
• ∇Sim,adifferentiablesimulatorthatdemonstratestheabilitytobackpropfromvideopixelstothe
underlyingphysicalattributes(cf.Fig.2).
• Wedemonstraterecoveringmanyphysicalpropertiesexclusivelyfromvideoobservations,including
friction,elasticity,deformablematerialparameters,andvisuomotorcontrols(sans3Dsupervision)
• APyTorchframeworkfacilitatinginteroperabilitywithexistingmachinelearningmodules.
Weevaluate∇Sim’seffectivenessonparameteridentificationtasksforrigid,deformableandthin-
shellbodies,anddemonstrateperformancethatiscompetitive,orinsomecasessuperior,tocurrent
physics-onlydifferentiablesimulators.Additionally,wedemonstratetheeffectivenessofthegradients
providedby∇Simonchallengingvisuomotorcontroltasksinvolvingdeformablesolidsandcloth.
2 ∇Sim: A UNIFIED DIFFERENTIABLE SIMULATION ENGINE
Typically,physicsestimationandrenderinghavebeentreatedasdisjoint,mutuallyexclusivetasks.
In this work, we take on a unified view of simulation in general, to compose physics estimation
1Dynamicsreferstothelawsgoverningthemotionanddeformationofobjectsovertime.Renderingrefersto
theinteractionofthesesceneelements–includingtheirmaterialproperties–withscenelightingtoformimage
sequencesasobservedbyavirtualcamera.Simulationreferstoaunifiedtreatmentofthesetwoprocesses.
2

PublishedasaconferencepaperatICLR2021
andrendering. Formally,simulationisafunctionSim:RP ×[0,1](cid:55)→RH ×RW;Sim(p,t)=I.
Herep ∈ RP isavectorrepresentingthesimulationstateandparameters(objects,theirphysical
properties,theirgeometries,etc.),tdenotesthetimeofsimulation(convenientlyreparameterized
tobeintheinterval[0,1]). Giveninitialconditionsp ,thesimulationfunctionproducesanimage
0
I ofheightH andwidthW ateachtimestept. IfthisfunctionSimweredifferentiable,thenthe
gradientofSim(p,t)withrespecttothesimulationparameterspprovidesthechangeintheoutput
of the simulation from I to I +∇Sim(p,t)δp due to an infinitesimal perturbation of p by δp .
Thisconstructenablesagradient-basedoptimizertoestimatephysicalparametersfromvideo,by
definingalossfunctionovertheimagespaceL(I,.),anddescendingthislosslandscapealonga
directionparallelto−∇Sim(.). Torealisethis,weturntotheparadigmsofcomputationalgraphs
anddifferentiableprogramming.
∇Simcomprisestwomaincomponents: adifferentiablephysicsenginethatcomputesthephysical
statesofthesceneateachtimeinstant,andadifferentiablerendererthatrendersthescenetoa2D
image. Contrarytoexistingdifferentiablephysics(Toussaintetal.,2018;deAvilaBelbute-Peres
et al., 2018; Song & Boularias, 2020b;a; Degrave et al., 2016; Wu et al., 2017a; Research, 2020
(accessedMay15, 2020;Huetal.,2020;Qiaoetal.,2020)ordifferentiablerendering(Loper&
Black,2014;Katoetal.,2018;Liuetal.,2019;Chenetal.,2019)approaches,weadoptaholistic
viewandconstructacomputationalgraphspanningthemboth.
2.1 DIFFERENTIABLEPHYSICSENGINE
UnderLagrangianmechanics,thestateofaphysicalsystemcanbedescribedintermsofgeneralized
coordinatesq, generalizedvelocitiesq˙ = u, anddesign/modelparametersθ. Forthepurposeof
exposition,wemakenodistinctionbetweenrigidbodies,ordeformablesolids,orthin-shellmodelsof
cloth,etc. Althoughthespecificchoicesofcoordinatesandparametersvary,thesimulationprocedure
isvirtuallyunchanged. Wedenotethecombinedstatevectorbys(t)=[q(t),u(t)].
Thedynamicevolutionofthesystemisgovernedbysecondorderdifferentialequations(ODEs)of
theformM(s,θ)s˙ =f(s,θ),whereMisamassmatrixthatdependsonthestateandparameters.
The forces on the system may be parameterized by design parameters (e.g. Young’s modulus).
SolutionstotheseODEsmaybeobtainedthroughblackboxnumericalintegrationmethods,and
theirderivativescalculatedthroughthecontinuousadjointmethod(Chenetal.,2018). However,we
insteadconsiderourphysicsengineasadifferentiableoperationthatprovidesanimplicitrelationship
betweenastatevectors− = s(t)atthestartofatimestep,andtheupdatedstateattheendofthe
timesteps+ =s(t+∆t). Anarbitrarydiscretetimeintegrationschemecanbethenbeabstractedas
thefunctiong(s−,s+,θ)=0,relatingtheinitialandfinalsystemstateandthemodelparametersθ.
Gradients through this dynamical system can be computed by graph-based autodiff frame-
works(Paszkeetal.,2019;Abadietal.,2015;Bradburyetal.,2018),orbyprogramtransformation
approaches(Huetal.,2020;vanMerriënboeretal.,2018). Ourframeworkisagnostictothespecifics
of the differentiable physics engine, however in Appendices A through D we detail an efficient
approachbasedonthesource-codetransformationofparallelkernels,similartoDiffTaichi(Huetal.,
2020). In addition, we describe extensions to this framework to support mesh-based tetrahedral
finite-elementmodels(FEMs)fordeformableandthin-shellsolids. Thisisimportantsincewerequire
surfacemeshestoperformdifferentiablerasterizationasdescribedinthefollowingsection.
2.2 DIFFERENTIABLERENDERINGENGINE
Arendererexpectsscenedescriptioninputsandgeneratescolorimageoutputs,allaccordingtoa
sequenceofimageformationstagesdefinedbytheforwardgraphicspipeline. Thescenedescription
includesacompletegeometricdescriptorofsceneelements,theirassociatedmaterial/reflectance
properties, light source definitions, and virtual camera parameters. The rendering process is not
generallydifferentiable,asvisibilityandocclusioneventsintroducediscontinuities. Mostinteractive
renderers, suchasthoseusedinreal-timeapplications, employarasterizationprocesstoproject
3D geometric primitives onto 2D pixel coordinates, resolving these visibility events with non-
differentiableoperations.
Our experiments employ two differentiable alternatives to traditional rasterization, SoftRas (Liu
et al., 2019) and DIB-R (Chen et al., 2019), both of which replace discontinuous triangle mesh
edgeswithsmoothsigmoids. Thishastheeffectofblurringtriangleedgesintosemi-transparent
3

PublishedasaconferencepaperatICLR2021
boundaries,therebyremovingthenon-differentiablediscontinuityoftraditionalrasterization. DIB-
R distinguishes between foreground pixels (associated to the principal object being rendered in
thescene)andbackgroundpixels(forallotherobjects, ifany). Thelatterarerenderedusingthe
same technique as SoftRas while the former are rendered by bilinearly sampling a texture using
differentiableUVcoordinates.
∇Simperformsdifferentiablephysicssimulationandrenderingatindependentandadjustablerates,
allowingustotradecomputationforaccuracybyrenderingfewerframesthandynamicsupdates.
3 EXPERIMENTS
Weconductedmultipleexperimentstotesttheefficacyof∇Simonphysicalparameteridentification
fromvideoandvisuomotorcontrol,toaddressthefollowingquestions:
• Canweaccuratelyidentifyphysicalparametersbybackpropagatingfromvideopixels,throughthe
simulator? (Ans: Yes,veryaccurately,cf. 3.1)
• What is the performance gap associated with using ∇Sim (2D supervision) vs. differentiable
physics-onlyengines(3Dsupervision)? (Ans: ∇Simiscompetitive/superior,cf. Tables1,2,3)
• Howdolosslandscapesdifferacrossdifferentiablesimulators(∇Sim)andtheirnon-differentiable
counterparts? (Ans: Losslandscapesfor∇Simaresmooth,cf. 3.1.3)
• Canweuse∇Simforvisuomotorcontroltasks? (Ans: Yes,withoutany3Dsupervision,cf. 3.2)
• Howsensitiveis∇Simtomodelingassumptionsatsystemlevel? (Ans: Moderately,cf. Table4)
EachofourexperimentscomprisesanenvironmentE thatappliesaparticularsetofphysicalforces
and/orconstraints,a(differentiable)lossfunctionLthatimplicitlyspecifiesanobjective,andaninitial
guessθ ofthephysicalstateofthesimulation. Thegoalistorecoveroptimalphysicsparametersθ∗
0
thatminimizeL,bybackpropagatingthroughthesimulator.
3.1 PHYSICALPARAMETERESTIMATIONFROMVIDEO
First,weassessthecapabilitiesof∇Simtoaccurately
identifyavarietyofphysicalattributessuchasmass,
friction,andelasticityfromimage/videoobservations.
Tothebestofourknowledge,∇Simisthefirststudy
to jointly infer such fine-grained parameters from
videoobservations. Wealsoimplementasetofcom-
petitivebaselinesthatusestrictlymoreinformation
onthetask.
3.1.1 RIGIDBODIES(RIGID)
Our first environment–rigid–evaluates the accu-
racyofestimatingofphysicalandmaterialattributes
of rigid objects from videos. We curate a dataset Figure 3: Parameter Estimation: For
of 10000 simulated videos generated from varia- deformable experiments, we optimize
thematerialpropertiesofabeamtomatchavideo
tionsof14objects,comprisingprimitiveshapessuch
ofabeamhangingundergravity. Intherigid
as boxes, cones, cylinders, as well as non-convex
experiments, we estimate contact parameters
shapes from ShapeNet (Chang et al., 2015) and
(elasticity/friction)andobjectdensitytomatcha
DexNet(Mahleretal.,2017). Withuniformlysam- video(GT).Wevisualizeentiretimesequences(t)
pledinitialdimensions,poses,velocities,andphysi- withcolor-codedblends.
calproperties(density,elasticity,andfrictionparame-
ters),weapplyaknownimpulsetotheobjectandrecordavideooftheresultanttrajectory. Inference
with∇Simisdonebyguessinganinitialmass(uniformlyrandomintherange[2,12]kg/m3),un-
rollingadifferentiablesimulationusingthisguess,comparingtherenderedoutvideowiththetrue
video(pixelwisemean-squarederror-MSE),andperforminggradientdescentupdates. Wereferthe
interestedreadertotheappendix(Sec.G)formoredetails.
Table1showstheresultsforpredictingthemassofanobjectfromvideo,withaknownimpulse
appliedtoit. WeuseEfficientNet(B0)(Tan&Le,2019)andresizeinputframesto64×64. Feature
mapsataresoluitionof4×4×32areconcatenatedforallframesandfedtoanMLPwith4linear
4

PublishedasaconferencepaperatICLR2021
Approach Meanabs. Abs.Rel. mass elasticity friction
Average e 0 r . r 2 . 0 (k 2 g 2 ) 0. e 1 r 0 r 3 . 1 A Av p e p r r a o g a e ch 1.7 m 713 3.7 k 1 d 45 2.3 k 4 e 10 4.1 k 1 f 57 0.4 µ 463
Random 0.2653 0.1344 Random 10.0007 4.18 2.5454 5.0241 0.5558
ConvLSTMXuetal.(2019b) 0.1347 0.0094
PyBullet+REINFORCEEhsanietal.(2020) 0.0928 0.3668 ConvLSTMXuetal.(2019b) 0.029 0.14 0.14 0.17 0.096
DiffPhysics(3Dsup.) 1.35e-9 5.17e-9 DiffPhysics(3Dsup.) 1.70e-8 0.036 0.0020 0.0007 0.0107
∇Sim 2.36e-5 9.01e-5 ∇Sim 2.87e-4 0.4 0.0026 0.0017 0.0073
Table1: Massestimation: ∇Simobtainsprecise Table2: Rigid-bodyparameterestimation: ∇Simesti-
massestimates,comparingfavourablyevenwithap- mates contact parameters (elasticity, friction) to a high
proachesthatrequire3Dsupervision(diffphysics). degreeofaccuracy,despiteestimatingthemfromvideo.
Wereportthemeanaboluteerrorandabsoluterela- Diffphys.requiresaccurate3Dground-truthat30FPS.We
tiveerrorsforallapproachesevaluated. reportabsoluterelativeerrorsforeachapproachevaluated.
DeformablesolidFEM Thin-shell(cloth)
Per-particlemass Materialproperties Per-particlevelocity
m µ λ v
Approach Rel.MAE Rel.MAE Rel.MAE Rel.MAE
DiffPhysics(3DSup.) 0.032 0.0025 0.0024 0.127
∇Sim 0.048 0.0054 0.0056 0.026
Table3:Parameterestimationofdeformableobjects:Weestimateper-particlemassesandmaterialproperties
(forsoliddef.objects)andper-particlevelocitiesforcloth.Inthecaseofcloth,thereisaperceivableperformance
dropindiffphysics,asthecenterofmassofaclothisoftenoutsidethebody,whichresultsinambiguity.
layers, and trained with an MSE loss. We compare ∇Sim with three other baselines: PyBullet +
REINFORCE(Ehsanietal.,2020;Wuetal.,2015),diff.physicsonly(requiring3Dsupervision),and
aConvLSTMbaselineadoptedfromXuetal.(2019b)butwithastrongerbackbone. TheDiffPhysics
baselineisastrictsubsetof ∇Sim, itonlyinolvesthedifferentiablephysicsengine. However, it
needs precise 3D states as supervision, which is the primary factor for its superior performance.
Nevertheless,∇Simisabletoverypreciselyestimatemassfromvideo,toaabsoluterelativeerrorof
9.01e-5,nearlytwoordersofmagnitudebetterthantheConvLSTMbaseline. Twootherbaselines
arealsoused: the“Average”baselinealwayspredictsthedatasetmeanandthe“Random”baseline
predictsarandomparametervaluefromthetestdistribution. Allbaselinesandtrainingdetailscanbe
foundinSec.Hoftheappendix.
Toinvestigatewhetheranalyticaldifferentiabilityisrequired,ourPyBullet+REINFORCEbaselineap-
pliesblack-boxgradientestimation(Williams,1992)throughanon-differentiablesimulator(Coumans
&Bai,2016–2019),similartoEhsanietal.(2020). Wefindthisbaselineparticularlysensitiveto
severalsimulationparameters,andthusworse-performing. InTable2,wejointlyestimatefriction
andelasticityparametersofourcompliantcontactmodelfromvideoobservationsalone. Thetrend
issimilartoTable1,and∇Simisabletopreciselyrecovertheparametersofthesimulation. Afew
examplescanbeseeninFig.3.
3.1.2 DEFORMABLEBODIES(DEFORMABLE)
Weconductaseriesofexperimentstoinvestigatetheabilityof∇Simtorecoverphysicalparameters
ofdeformablesolidsandthin-shellsolids(cloth). Ourphysicalmodelisparameterizedbytheper-
particlemass,andLaméelasticityparameters,asdescribedininAppendixC.1. Fig. 3illustratesthe
recoveryoftheelasticityparametersofabeamhangingundergravitybymatchingthedeformation
givenbyaninputvideosequence. Wefoundourmethodisabletoaccuratelyrecovertheparameters
of100instancesofdeformableobjects(cloth,balls,beams)asreportedinTable3andFig.3.
3.1.3 SMOOTHNESSOFTHELOSSLANDSCAPEIN∇Sim
Since∇Simisacomplexcombinationofdifferentiablenon-linearcomponents,weanalyzetheloss
landscapetoverifythevalidityofgradientsthroughthesystem. Fig.4illustratesthelosslandscape
whenoptimizingforthemassofarigidbodywhenallotherphysicalpropertiesareknown.
Weexaminetheimage-spacemean-squarederror(MSE)ofaunit-masscube(1kg)forarangeof
initializations(0.1kgto5kg). Notably,thelosslandscapeof∇Simiswell-behavedandconducive
to momentum-based optimizers. Applying MSE to the first and last frames of the predicted and
truevideosprovidesthebestgradients. However,foranaivegradientestimatorappliedtoanon-
differentiablesimulator(PyBullet+REINFORCE),multiplelocalminimaexistresultinginavery
narrowregionofconvergence. Thisexplains∇Sim’ssuperiorperformanceinTables1,2,3.
5

PublishedasaconferencepaperatICLR2021
(a)Losslandscape(rigid) (b)Losslandscape(deformable)
Figure4: Losslandscapeswhenoptimizingforphysicalattributesusing∇Sim. (Left)Whenestimatingthe
mass of a rigid-body with known shape using ∇Sim, despite images being formed by a highly nonlinear
process(simulation),thelosslandscapeisremarkablysmooth,forarangeofinitializationerrors.(Right)when
optimizingfortheelasicityparametersofadeformableFEMsolid.BoththeLaméparametersλandµaresetto
1000,wheretheMSElosshasaunique,dominantminimum.Notethat,forfaircomparison,theground-truthfor
ourPyBullet+REINFORCEbaselinewasgeneratedusingthePyBulletengine.
3.2 VISUOMOTORCONTROL
To investigate whether the gradients computed by
∇Simaremeaningfulforvision-basedtasks,wecon-
ductarangeof visuomotorcontrol experimentsin-
volvingtheactuationofdeformableobjectstowards
a visual target pose (a single image). In all cases,
we evaluate against diffphysics, which uses a goal
specificationandareward,bothdefinedoverthe3D
state-space.
3.2.1 DEFORMABLESOLIDS
Thefirstexample(control-walker)involvesa Figure5: VisuomotorControl: ∇Simprovides
2Dwalkermodel. Ourgoalistotrainaneuralnet- gradients suitable for diverse, complex visuo-
work (NN) control policy to actuate the walker to motor control tasks. For control-fem and
control-walkerexperiments,wetrainaneu-
reachatargetposeontheright-handsideofanimage.
ralnetworktoactuateasoftbodytowardsatarget
Our NN consists of one fully connected layer and
image(GT).Forcontrol-cloth,weoptimize
a tanh activation. The network input is a set of 8
thecloth’sinitialvelocitytohitatarget(GT)(spec-
time-varyingsinusoidalsignals,andtheoutputisa
ifiedasanimage),undernonlinearlift/dragforces.
scalaractivationvalueper-tetrahedron. ∇Simisable
tosolvethisenvironmentwithinthreeiterationsof
gradientdescent,byminimizingapixelwiseMSEbetweenthelastframeoftherenderedvideoand
thegoalimageasshowninFig.5(lowerleft).
Inoursecondtest,weformulateamorechallenging3Dcontrolproblem(control-fem)where
thegoalistoactuateasoft-bodyFEMobject(agear)consistingof1152tetrahedralelementsto
movetoatargetpositionasshowninFig.5(center). WeusethesameNNarchitectureasinthe2D
walkerexample,andusetheAdam (Kingma&Ba,2015)optimizertominimizeapixelwiseMSE
loss. Wealsotrainaprivilegedbaseline(diffphysics)thatusesstrongsupervisionandminimizesthe
MSEbetweenthetargetpositionandtheprecise3Dlocationofthecenter-of-mass(COM)ofthe
FEMmodelateachtimestep(i.e. adensereward). Wetestbothdiffphysicsand∇Simagainstanaive
baselinethatgeneratesrandomactivationsandplotconvergencebehaviorsinFig.6a.
Whilediffphysicsappearstobeastrongperformeronthistask,itisimportanttonotethatituses
explicit3Dsupervisionateachtimestep(i.e. 30FPS).Incontrast,∇Simusesasingleimageasan
implicittarget,andyetmanagestoachievethegoalstate,albeittakingalongernumberofiterations.
3.2.2 CLOTH(CONTROL-CLOTH)
Wedesignanexperimenttocontrolapieceofclothbyoptimizingtheinitialvelocitysuchthatit
reachesapre-specifiedtarget. Ineachepisode,arandomclothisspawned,comprisingbetween64
and2048triangles,andanewstart/goalcombinationischosen.
6

PublishedasaconferencepaperatICLR2021
Inthischallengingsetup,wenoticethatstate-basedMPC(diffphysics)isoftenunabletoaccurately
reach the target. We believe this is due to the underdetermined nature of the problem, since, for
objectssuchascloth,theCOMbyitselfdoesnotuniquelydeterminetheconfigurationoftheobject.
Visuomotorcontrolontheotherhand,providesamorewell-definedproblem. Anillustrationofthe
taskispresentedinFig.5(column3),andtheconvergenceofthemethodsshowninFig.6b.
(a)Resultsofvariousapproachesonthecontrol-fem (b)Resultsoncontrol-clothenvironment(5
environment (6 randomseeds; each randomseed corre- randomseeds;eachcontrolsthedimensionsandini-
sponds to a different goal configuration). While diff- tial/targetposesofthecloth).diffphysicsconverges
physicsperformswell,itassumesstrong3Dsupervision. toasuboptimalsolutionduetoambiguityinspecify-
Incontrast,∇Simisabletosolvethetaskbyusingjusta ingtheposeofaclothviaitscenter-of-mass.∇Sim
singleimageofthetargetconfiguration. solvestheenvironmentusingasingletargetimage.
Figure6:ConvergenceAnalysis:Performanceof∇Simonvisuomotorcontrolusingimage-basedsupervision,
3Dsupervision,andrandompolicies.
3.3 IMPACTOFIMPERFECTDYNAMICSANDRENDERINGMODELS
Beingawhiteboxmethod,theperformanceof∇Simreliesonthechoiceofdynamicsandrendering
models employed. An immediate question that arises is “how would the performance of ∇Sim
be impacted (if at all) by such modeling choices.” We conduct multiple experiments targeted at
investigatingmodellingerrorsandsummarizetheminTable4(left).
Wechooseadatasetcomprising90objectsequallyrepresentingrigid,deformable,andclothtypes.
Bynotmodelingspecificdynamicsandrenderingphenomena,wecreatethefollowing5variantsof
oursimulator.
1. Unmodeledfriction: Wemodelallcollisionsasbeingfrictionless.
2. Unmodeledelasticity: Wemodelallcollisionsasperfectlyelastic.
3. Rigid-as-deformable: Allrigidobjectsinthedatasetaremodeledasdeformableobjects.
4. Deformable-as-rigid: Alldeformableobjectsinthedatasetaremodeledasrigidobjects.
5. Photorealisticrender: Weemployaphotorealisticrenderer—asopposedto∇Sim’sdifferentiable
rasterizers—ingeneratingthetargetimages.
Inallcases, weevaluatetheaccuracywithwhichthemassofthetargetobjectisestimatedfrom
atargetvideosequencedevoidofmodelingdiscrepancies. Ingeneral,weobservethatimperfect
dynamicsmodels(i.e. unmodeledfrictionandelasticity,ormodelingarigidobjectasdeformableor
vice-versa)haveamoreprofoundimpactonparameteridentificationcomparedtoimperfectrenderers.
3.3.1 UNMODELEDDYNAMICSPHENOMENON
FromTable4(left),weobserveanoticeableperformancedropwhendynamicseffectsgounmodeled.
Expectedly,therepurcussionsofincorrectobjecttypemodeling(Rigid-as-deformable,Deformable-
as-rigid)aremoreseverecomparedtounmodeledcontactparameters(friction,elasticity). Modeling
adeformablebodyasarigidbodyresultsinirrecoverabledeformationparametersandhasthemost
severeimpactontherecoveredparameterset.
3.3.2 UNMODELEDRENDERINGPHENOMENON
We also independently investigate the impact of unmodeled rendering effects (assuming perfect
dynamics). We indepenently render ground-truth images and object foreground masks from a
photorealisticrenderer(Pharretal.,2016). Weusethesephotorealisticrenderingsforground-truth
7

PublishedasaconferencepaperatICLR2021
andperformphysicalparameterestimationfromvideo. Wenoticethattheperformanceobtained
underthissettingissuperiorcomparedtooneswithdynamicsmodelimperfections.
|                      |     | MeanRel.Abs.Err. |        | Tetrahedra(#) | Forward(DP) | Forward(DR)   |     | Backward(DP) | Backward(DP+DR) |     |
| -------------------- | --- | ---------------- | ------ | ------------- | ----------- | ------------- | --- | ------------ | --------------- | --- |
| Unmodeledfriction    |     |                  | 0.1866 |               | 100         | 9057Hz 3504Hz |     | 3721Hz       | 3057Hz          |     |
| Unmodeledelasticity  |     |                  | 0.2281 |               | 200         | 9057Hz 3478Hz |     | 3780Hz       | 2963Hz          |     |
|                      |     |                  |        |               | 400         | 8751Hz 3357Hz |     | 3750Hz       | 1360Hz          |     |
| Rigid-as-deformable  |     |                  | 0.3462 |               | 1000        | 4174Hz 1690Hz |     | 1644Hz       | 1041Hz          |     |
| Deformable-as-rigid  |     |                  | 0.4974 |               |             |               |     |              |                 |     |
| Photorealisticrender |     |                  | 0.1793 |               | 2000        | 3967Hz 1584Hz |     | 1655Hz       | 698Hz           |     |
|                      |     |                  |        |               | 5000        | 3871Hz 1529Hz |     | 1553Hz       | 424Hz           |     |
| Perfectmodel         |     |                  | 0.1071 |               | 10000       | 3721Hz 1500Hz |     | 1429Hz       | 248Hz           |     |
Table 4: (Left) Impact of imperfect models: The accuracy of physical parameters estimated by ∇Sim is
impactedbythechoiceofdynamicsandgraphics(rendering)models.Wefindthatthesystemismoresensitive
tothechoiceofdynamicsmodelsthantotherenderingengineused.(Right)Timinganalysis:Wereportruntime
insimulationsteps/second(Hz).∇Simissignificantlyfasterthanreal-time,evenforcomplexgeometries.
3.3.3 IMPACTOFSHADINGANDTEXTURECUES
| Although | our work | does | not | attempt to | bridge the |     |     |     |     |     |
| -------- | -------- | ---- | --- | ---------- | ---------- | --- | --- | --- | --- | --- |
realitygap,weshowearlyprototypestoassessphe-
| nomena | such as | shading/texture. |     | Fig. | 7 shows the |     |     |     |     |     |
| ------ | ------- | ---------------- | --- | ---- | ----------- | --- | --- | --- | --- | --- |
accuracyovertimeformassestimationfromvideo.
| We evaluate                    | three | variants | of  | the renderer   | - “Only |     |     |     |     |     |
| ------------------------------ | ----- | -------- | --- | -------------- | ------- | --- | --- | --- | --- | --- |
| color”,“Shading”,and“Texture”. |       |          |     | The“Onlycolor” |         |     |     |     |     |     |
variantrenderseachmeshelementinthesamecolor
regardlessofthepositionandorientationofthelight
source. The“Shading”variantimplementsaPhong
shadingmodelandcanmodelspecularanddiffuse
| reflections. | The“Texture”variantalsoappliesanon- |     |     |     |     |     |     |     |     |     |
| ------------ | ----------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
uniformtexturesampledfromShapeNet(Changetal.,
2015). Wenoticethatshadingandtexturecuessignif-
| icantlyimproveconvergencespeed. |     |     |     | Thisisexpected, |     |           |           |         |             |      |
| ------------------------------- | --- | --- | --- | --------------- | --- | --------- | --------- | ------- | ----------- | ---- |
|                                 |     |     |     |                 |     | Figure 7: | Including | shading | and texture | cues |
asvertexcolorsoftenhaveverylittleappearancecues
|     |     |     |     |     |     | lead to faster | convergence. |     | Inset plot | has a log- |
| --- | --- | --- | --- | --- | --- | -------------- | ------------ | --- | ---------- | ---------- |
insidetheobjectboundaries,leadingtopoorcorre-
arithmicY-axis.
spondencesbetweentherenderedandground-truth
images. Furthermore,texturesseemtoofferslightimprovementsinconvergencespeedovershaded
models,ashighlightedbytheinset(logscale)plotinFig.7.
3.3.4 TIMINGANALYSIS
Table4(right)showssimulationratesfortheforwardandbackwardpassesofeachmodule. We
report forward and backward pass rates separately for the differentiable physics (DP) and the
Thetimecomplexityof∇Simisafunctionofthenumberof
differentiablerendering(DR)modules.
tetrahedronsand/ortriangles. Weillustratethearguablymorecomplexcaseofdeformableobject
simulationforvaryingnumbersoftetrahedra(rangingfrom100to10000). Eveninthecaseof10000
tetrahedra—enoughtocontructcomplexmeshmodelsofmultiplemovingobjects—∇Simenables
faster-than-real-timesimulation(1500steps/second).
| 4 RELATED |     | WORK |     |     |     |     |     |     |     |     |
| --------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
Differentiablephysicssimulatorshaveseensignificantattentionandactivity,witheffortscentered
aroundembeddingphysicsstructureintoautodifferentiationframeworks. Thishasenableddiffer-
entiationthroughcontactandfrictionmodels(Toussaintetal.,2018;deAvilaBelbute-Peresetal.,
2018;Song&Boularias,2020b;a;Degraveetal.,2016;Wuetal.,2017a;Research,2020(accessed
May15,2020),latentstatemodels(Guen&Thome,2020;Schenck&Fox,2018;Jaquesetal.,2020;
Heiden et al., 2019), volumetric soft bodies (Hu et al., 2019; 2018; Liang et al., 2019; Hu et al.,
2020),aswellasparticledynamics(Schenck&Fox,2018;Lietal.,2019;2020;Huetal.,2020). In
contrast,∇Simaddressesasupersetofsimulationscenarios,bycouplingthephysicssimulatorwitha
differentiablerenderingpipeline. ItalsosupportstetrahedralFEM-basedhyperelasticitymodelsto
simulatedeformablesolidsandthin-shells.
Recentworkonphysics-baseddeeplearninginjectsstructureinthelatentspaceofthedynamics
usingLagrangianandHamiltonianoperators(Greydanusetal.,2019;Chenetal.,2020;Tothetal.,
8

PublishedasaconferencepaperatICLR2021
2020; Sanchez-Gonzalez et al., 2019; Cranmer et al., 2020b; Zhong et al., 2020), by explicitly
conservingphysicalquantities,orwithgroundtruthsupervision(Asenovetal.,2019;Wuetal.,2016;
Xuetal.,2019b).
Sensorreadingshavebeenusedtopredictingtheeffectsofforcesappliedtoanobjectinmodelsof
learned(Fragkiadakietal.,2016;Byravan&Fox,2017)andintuitivephysics(Ehsanietal.,2020;
Mottaghietal.,2015;2016;Guptaetal.,2010;Ehrhardtetal.,2018;Yuetal.,2015;Battagliaetal.,
2013;Mannetal.,1997;Innamoratietal.,2019;Standleyetal.,2017). Thisalsoincludesapproaches
thatlearntomodelmulti-objectinteractions(Wattersetal.,2017;Xuetal.,2019b;Janneretal.,
2019;Ehrhardtetal.,2017;Changetal.,2016;Agrawaletal.,2016). Inmanycases,intuitivephysics
approachesarelimitedintheirpredictionhorizonandtreatmentofcomplexscenes,astheydonot
sufficientlyaccuratelymodelthe3Dgeometrynortheobjectproperties. Systemidentificationbased
onparameterizedphysicsmodels(Salzmann&Urtasun,2011;Brubakeretal.,2010;Kozlowski,
1998;Wensingetal.,2018;Brubakeretal.,2009;Bhatetal.,2003;2002;Liuetal.,2005;Grzeszczuk
etal.,1998;Sutantoetal.,2020;Wangetal.,2020;2018a)andinversesimulation(Murray-Smith,
2000)arecloselyrelatedareas.
Thereisarichliteratureonneuralimagesynthesis,butwefocusonmethodsthatmodelthe3D
scenestructure,includingvoxels(Henzleretal.,2019;Paschalidouetal.,2019;Smithetal.,2018b;
Nguyen-Phuocetal.,2018;Gaoetal.,2020),meshes(Smithetal.,2020;Wangetal.,2018b;Groueix
etal.,2018;Alhaijaetal.,2018;Zhangetal.,2021),andimplicitshapes(Xuetal.,2019a;Chen
& Zhang, 2019; Michalkiewicz et al., 2019; Niemeyer et al., 2020; Park et al., 2019; Mescheder
etal.,2019;Takikawaetal.,2021). Generativemodelsconditiontherenderingprocessonsamples
of the 3D geometry (Liao et al., 2019). Latent factors determining 3D structure have also been
learnedingenerativemodels(Chenetal.,2016;Eslamietal.,2018). Additionally,implicitneural
representationsthatleveragedifferentiablerenderinghavebeenproposed(Mildenhalletal.,2020;
2019)forrealisticviewsynthesis. Manyoftheserepresentationshavebecomeeasytomanipulate
throughsoftwareframeworkslikeKaolin(Jatavallabhulaetal.,2019),Open3D(Zhouetal.,2018),
andPyTorch3D(Ravietal.,2020).
Differentiable rendering allows for image gradients to be computed w.r.t. the scene geometry,
camera,andlightinginputs. Variantsbasedontherasterizationparadigm(NMR(Katoetal.,2018),
OpenDR(Loper&Black,2014),SoftRas(Liuetal.,2019))blurtheedgesofscenetrianglespriorto
imageprojectiontoremovediscontinuitiesintherenderingsignal. DIB-R(Chenetal.,2019)applies
thisideatobackgroundpixelsandproposesaninterpolation-basedrasterizerforforegroundpixels.
Moresophisticateddifferentiablerendererscantreatphysics-basedlighttransportprocesses(Lietal.,
2018;Nimier-Davidetal.,2019)byraytracing,andmorereadilysupporthigher-ordereffectssuch
asshadows,secondarylightbounces,andglobalillumination.
5 CONCLUSION
We presented ∇Sim, a versatile differentiable simulator that enables system identification from
videosbydifferentiatingthroughphysicalprocessesgoverningdyanmicsandimageformation. We
demonstrated the benefits of such a holistic approach by estimating physical attributes for time-
evolvingsceneswithcomplexdynamicsanddeformations, allfromrawvideoobservations. We
alsodemonstratedtheapplicabilityofthisefficientandaccurateestimationschemeonend-to-end
visuomotor control tasks. The latter case highlights ∇Sim’s efficient integration with PyTorch,
facilitatinginteroperabilitywithexistingmachinelearningmodules. Interestingavenuesforfuture
workincludeextendingourdifferentiablesimulationtocontact-richmotion,articulatedbodiesand
higher-fidelityphysically-basedrenderers–doingsotakesusclosertooperatinginthereal-world.
ACKNOWLEDGEMENTS
KMandLPthanktheIVADOfundamentalresearchprojectgrantforfunding. FGthanksCIFARfor
projectfundingundertheCatalystprogram. FSandLPacknowledgepartialsupportfromNSERC.
9

PublishedasaconferencepaperatICLR2021
REFERENCES
MartínAbadi,AshishAgarwal,PaulBarham,EugeneBrevdo,ZhifengChen,CraigCitro,GregS.
Corrado,AndyDavis,JeffreyDean,MatthieuDevin,SanjayGhemawat,IanGoodfellow,Andrew
Harp,GeoffreyIrving,MichaelIsard,YangqingJia,RafalJozefowicz,LukaszKaiser,Manjunath
Kudlur,JoshLevenberg,DanMané,RajatMonga,SherryMoore,DerekMurray,ChrisOlah,Mike
Schuster,JonathonShlens,BenoitSteiner,IlyaSutskever,KunalTalwar,PaulTucker, Vincent
Vanhoucke,VijayVasudevan,FernandaViégas,OriolVinyals,PeteWarden,MartinWattenberg,
MartinWicke,YuanYu,andXiaoqiangZheng. TensorFlow: Large-scalemachinelearningon
heterogeneoussystems,2015. URLhttp://tensorflow.org/. Softwareavailablefrom
tensorflow.org. 3,17
PulkitAgrawal,AshvinNair,PieterAbbeel,JitendraMalik,andSergeyLevine. Learningtopokeby
poking:Experientiallearningofintuitivephysics. NeuralInformationProcessingSystems,2016. 9
HassanAbuAlhaija,SivaKarthikMustikovela,AndreasGeiger,andCarstenRother. Geometric
imagesynthesis. InProceedingsofComputerVisionandPatternRecognition,2018. 9
Martin Asenov, Michael Burke, Daniel Angelov, Todor Davchev, Kartic Subr, and Subramanian
Ramamoorthy. Vid2Param: Modellingofdynamicsparametersfromvideo. IEEERoboticsand
AutomationLetters,2019. 9
PeterW.Battaglia,JessicaB.Hamrick,andJoshuaB.Tenenbaum.Simulationasanengineofphysical
sceneunderstanding. ProceedingsoftheNationalAcademyofSciences,110(45):18327–18332,
2013. ISSN0027-8424. doi: 10.1073/pnas.1306572110. 9
Kiran S Bhat, Steven M Seitz, Jovan Popovic´, and Pradeep K Khosla. Computing the physical
parameters of rigid-body motion from video. In Proceedings of the European Conference on
ComputerVision,2002. 9
KiranSBhat,ChristopherDTwigg,JessicaKHodgins,PradeepKhosla,ZoranPopovic,andStevenM
Seitz. Estimatingclothsimulationparametersfromvideo. InACMSIGGRAPH/Eurographics
SymposiumonComputerAnimation,2003. 9
JamesBradbury,RoyFrostig,PeterHawkins,MatthewJamesJohnson,ChrisLeary,DougalMaclau-
rin,andSkyeWanderman-Milne. JAX:composabletransformationsofPython+NumPyprograms,
2018. URLhttp://github.com/google/jax. 3,17
Robert Bridson, Sebastian Marino, and Ronald Fedkiw. Simulation of clothing with folds and
wrinkles. InACMSIGGRAPH2005Courses,2005. 17
Marcus Brubaker, David Fleet, and Aaron Hertzmann. Physics-based person tracking using the
anthropomorphicwalker. InternationalJournalofComputerVision,87:140–155,032010. 9
MarcusABrubaker,LeonidSigal,andDavidJFleet. Estimatingcontactdynamics. InProceedings
ofInternationalConferenceonComputerVision,2009. 9
Arunkumar Byravan and Dieter Fox. SE3-Nets: Learning rigid body motion using deep neural
networks. IEEEInternationalConferenceonRoboticsandAutomation(ICRA),2017. 9
Angel X Chang, Thomas Funkhouser, Leonidas Guibas, Pat Hanrahan, Qixing Huang, Zimo Li,
SilvioSavarese,ManolisSavva,ShuranSong,HaoSu,etal. ShapeNet: Aninformation-rich3d
modelrepository. arXivpreprintarXiv:1512.03012,2015. 4,8
MichaelB.Chang,TomerUllman,AntonioTorralba,andJoshuaB.Tenenbaum. Acompositional
object-based approach to learning physical dynamics. International Conference on Learning
Representations,2016. 1,9
TianQiChen,YuliaRubanova,JesseBettencourt,andDavidKDuvenaud. Neuralordinarydifferen-
tialequations. InNeuralInformationProcessingSystems,2018. 3,17
WenzhengChen,JunGao,HuanLing,EdwardSmith,JaakkoLehtinen,AlecJacobson,andSanja
Fidler. Learningtopredict3dobjectswithaninterpolation-baseddifferentiablerenderer. Neural
InformationProcessingSystems,2019. 3,9,19
10

PublishedasaconferencepaperatICLR2021
XiChen,YanDuan,ReinHouthooft,JohnSchulman,IlyaSutskever,andPieterAbbeel. InfoGAN:
Interpretablerepresentationlearningbyinformationmaximizinggenerativeadversarialnets.Neural
| InformationProcessingSystems,2016. |     | 1,9 |     |     |
| ---------------------------------- | --- | --- | --- | --- |
Zhengdao Chen, Jianyu Zhang, Martin Arjovsky, and Léon Bottou. Symplectic recurrent neural
| networks. InInternationalConferenceonLearningRepresentations,2020. |     |     |     | 8   |
| ------------------------------------------------------------------ | --- | --- | --- | --- |
ZhiqinChenandHaoZhang. Learningimplicitfieldsforgenerativeshapemodeling. Proceedingsof
| ComputerVisionandPatternRecognition,2019. |     |     | 9   |     |
| ----------------------------------------- | --- | --- | --- | --- |
Erwin Coumans and Yunfei Bai. PyBullet, a python module for physics simulation for games,
| roboticsandmachinelearning. |     | http://pybullet.org,2016–2019. |     | 5,22 |
| --------------------------- | --- | ------------------------------ | --- | ---- |
KyleCranmer,JohannBrehmer,andGillesLouppe. Thefrontierofsimulation-basedinference. In
NationalAcademyofSciences(NAS),2020a.
2
MilesCranmer,SamGreydanus,StephanHoyer,PeterBattaglia,DavidSpergel,andShirleyHo.
| Lagrangianneuralnetworks. |     | InICLRWorkshops,2020b. | 1,9,20 |     |
| ------------------------- | --- | ---------------------- | ------ | --- |
Filipe de Avila Belbute-Peres, Kevin Smith, Kelsey Allen, Josh Tenenbaum, and J. Zico Kolter.
End-to-end differentiable physics for learning and control. In Neural Information Processing
| Systems,2018. 3,8,19,20,25 |     |     |     |     |
| -------------------------- | --- | --- | --- | --- |
JonasDegrave,MichielHermans,JoniDambre,andFrancisWyffels. Adifferentiablephysicsengine
fordeeplearninginrobotics. NeuralInformationProcessingSystems,2016. 1,3,8,20
Sébastien Ehrhardt, Aron Monszpart, Niloy J. Mitra, and Andrea Vedaldi. Learning a physical
| long-termpredictor. | arXiv,2017. | 9   |     |     |
| ------------------- | ----------- | --- | --- | --- |
SébastienEhrhardt,AronMonszpart,NiloyJ.Mitra,andAndreaVedaldi. Unsupervisedintuitive
| physicsfromvisualobservations. |     | AsianConferenceonComputerVision,2018. |     | 9   |
| ------------------------------ | --- | ------------------------------------- | --- | --- |
KianaEhsani,ShubhamTulsiani,SaurabhGupta,AliFarhadi,andAbhinavGupta. UsetheForce,
Luke! learningtopredictphysicalforcesbysimulatingeffects. InProceedingsofComputerVision
| andPatternRecognition,2020. |     | 5,9,23 |     |     |
| --------------------------- | --- | ------ | --- | --- |
TomErez,YuvalTassa,andEmanuelTodorov. Simulationtoolsformodel-basedrobotics: Compari-
InIEEEInternationalConferenceonRobotics
sonofBullet,Havok,MuJoCo,ODE,andPhysX.
| andAutomation(ICRA),2015. |     | 17,18,19 |     |     |
| ------------------------- | --- | -------- | --- | --- |
S. M. Ali Eslami, Danilo Jimenez Rezende, Frederic Besse, Fabio Viola, Ari S. Morcos, Marta
Garnelo,AvrahamRuderman,AndreiA.Rusu,IvoDanihelka,KarolGregor,DavidP.Reichert,
LarsBuesing,TheophaneWeber,OriolVinyals,DanRosenbaum,NeilRabinowitz,HelenKing,
ChloeHillier,MattBotvinick,DaanWierstra,KorayKavukcuoglu,andDemisHassabis. Neural
| scenerepresentationandrendering. |     | Science,2018. | 9   |     |
| -------------------------------- | --- | ------------- | --- | --- |
KaterinaFragkiadaki,PulkitAgrawal,SergeyLevine,andJitendraMalik. Learningvisualpredictive
modelsofphysicsforplayingbilliards. InInternationalConferenceonLearningRepresentations,
2016. 9
Jun Gao, Wenzheng Chen, Tommy Xiang, Alec Jacobson, Morgan McGuire, and Sanja Fidler.
Learningdeformabletetrahedralmeshesfor3dreconstruction. InNeuralInformationProcessing
| Systems,2020. 9 |     |     |     |     |
| --------------- | --- | --- | --- | --- |
Sam Greydanus, Misko Dzamba, and Jason Yosinski. Hamiltonian neural networks. In Neural
| InformationProcessingSystems,2019. |     | 1,8,20 |     |     |
| ---------------------------------- | --- | ------ | --- | --- |
Andreas Griewank and Andrea Walther. Introduction to automatic differentiation. PAMM, 2(1):
| 45–49,2003. 2 |     |     |     |     |
| ------------- | --- | --- | --- | --- |
ThibaultGroueix,MatthewFisher,VladimirG.Kim,BryanC.Russell,andMathieuAubry. Atlasnet:
Apapier-mâchéapproachtolearning3dsurfacegeneration. InProceedingsofComputerVision
| andPatternRecognition,2018. |     | 9   |     |     |
| --------------------------- | --- | --- | --- | --- |
11

PublishedasaconferencepaperatICLR2021
RadekGrzeszczuk,DemetriTerzopoulos,andGeoffreyHinton. Neuroanimator: Fastneuralnetwork
emulationandcontrolofphysics-basedmodels. InProceedingsofthe25thannualconferenceon
| Computergraphicsandinteractivetechniques,1998. |     | 9   |     |
| ---------------------------------------------- | --- | --- | --- |
VincentLeGuenandNicolasThome. Disentanglingphysicaldynamicsfromunknownfactorsfor
unsupervisedvideoprediction. InProceedingsofComputerVisionandPatternRecognition,2020.
8
AbhinavGupta,AlexeiA.Efros,andMartialHebert. Blocksworldrevisited: Imageunderstanding
using qualitative geometry and mechanics. In Proceedings of the European Conference on
| ComputerVision,2010. | 9   |     |     |
| -------------------- | --- | --- | --- |
ErnstHairer,ChristianLubich,andGerhardWanner. Geometricnumericalintegration: structure-
preservingalgorithmsforordinarydifferentialequations,volume31. SpringerScience&Business
| Media,2006. | 18  |     |     |
| ----------- | --- | --- | --- |
Eric Heiden, David Millard, Hejia Zhang, and Gaurav S. Sukhatme. Interactive differentiable
| simulation. | InarXiv,2019. 8 |     |     |
| ----------- | --------------- | --- | --- |
PhilippHenzler,NiloyJ.Mitra,andTobiasRitschel. Escapingplato’scaveusingadversarialtraining:
3dshapefromunstructured2dimagecollections. InProceedingsofInternationalConferenceon
| ComputerVision,2019. | 9   |     |     |
| -------------------- | --- | --- | --- |
YuanmingHu,YuFang,ZihengGe,ZiyinQu,YixinZhu,AndrePradhana,andChenfanfuJiang. A
movingleastsquaresmaterialpointmethodwithdisplacementdiscontinuityandtwo-wayrigid
| bodycoupling. | ACMTransactionsonGraphics,37(4),2018. |     | 8   |
| ------------- | ------------------------------------- | --- | --- |
YuanmingHu,JianchengLiu,AndrewSpielberg,JoshuaB.Tenenbaum,WilliamT.Freeman,Jiajun
Wu,DanielaRus,andWojciechMatusik.Chainqueen:Areal-timedifferentiablephysicalsimulator
forsoftrobotics. InIEEEInternationalConferenceonRoboticsandAutomation(ICRA),2019. 8,
17
YuanmingHu,LukeAnderson,Tzu-MaoLi,QiSun,NathanCarr,JonathanRagan-Kelley,andFrédo
Durand.DiffTaichi:Differentiableprogrammingforphysicalsimulation.InternationalConference
onLearningRepresentations,2020. 2,3,8,17,19,20
Carlo Innamorati, Bryan Russell, Danny Kaufman, and Niloy Mitra. Neural re-simulation for
generatingbouncesinsingleimages. InProceedingsofInternationalConferenceonComputer
| Vision,2019. | 9   |     |     |
| ------------ | --- | --- | --- |
Michael Janner, Sergey Levine, William T. Freeman, Joshua B. Tenenbaum, Chelsea Finn, and
JiajunWu. Reasoningaboutphysicalinteractionswithobject-orientedpredictionandplanning.
| InternationalConferenceonLearningRepresentations,2019. |     |     | 1,9 |
| ------------------------------------------------------ | --- | --- | --- |
Miguel Jaques, Michael Burke, and Timothy M. Hospedales. Physics-as-inverse-graphics: Joint
unsupervisedlearningofobjectsandphysicsfromvideo. InternationalConferenceonLearning
| Representations,2020. | 8   |     |     |
| --------------------- | --- | --- | --- |
KrishnaMurthyJatavallabhula,EdwardSmith,Jean-FrancoisLafleche,ClementFujiTsang,Artem
Rozantsev,WenzhengChen,TommyXiang,RevLebaredian,andSanjaFidler. Kaolin: Apytorch
| libraryforaccelerating3ddeeplearningresearch. |     | InarXiv,2019. | 9   |
| --------------------------------------------- | --- | ------------- | --- |
HiroharuKato,YoshitakaUshiku,andTatsuyaHarada. Neural3dmeshrenderer. InProceedingsof
| ComputerVisionandPatternRecognition,2018. |     | 3,9 |     |
| ----------------------------------------- | --- | --- | --- |
DiederikP.KingmaandJimmyBa. Adam: Amethodforstochasticoptimization. InInternational
| ConferenceonLearningRepresentations,2015. |     | 6,24 |     |
| ----------------------------------------- | --- | ---- | --- |
DavidKirketal. Nvidiacudasoftwareandgpuparallelcomputingarchitecture. InISMM,volume7,
| pp.103–104,2007. | 17  |     |     |
| ---------------- | --- | --- | --- |
KrzysztofKozlowski. ModellingandIdentificationinRobotics. AdvancesinIndustrialControl.
| Springer,London,1998. | ISBN978-1-4471-1139-9. | 9   |     |
| --------------------- | ---------------------- | --- | --- |
12

PublishedasaconferencepaperatICLR2021
T.D.Kulkarni,P.Kohli,J.B.Tenenbaum,andV.Mansinghka. Picture: Aprobabilisticprogramming
languageforsceneperception. InProceedingsofComputerVisionandPatternRecognition,2015.
2
Tzu-Mao Li, Miika Aittala, Frédo Durand, and Jaakko Lehtinen. Differentiable monte carlo ray
| tracingthroughedgesampling. | SIGGRAPHAsia,37(6):222:1–222:11,2018. |     | 9   |
| --------------------------- | ------------------------------------- | --- | --- |
YunzhuLi,JiajunWu,RussTedrake,JoshuaBTenenbaum,andAntonioTorralba. Learningparticle
dynamicsformanipulatingrigidbodies,deformableobjects,andfluids.InInternationalConference
| onLearningRepresentations,2019. | 8   |     |     |
| ------------------------------- | --- | --- | --- |
YunzhuLi,ToruLin,KexinYi,DanielBear,DanielL.K.Yamins,JiajunWu,JoshuaB.Tenenbaum,
andAntonioTorralba. Visualgroundingoflearnedphysicalmodels. InInternationalConference
| onMachineLearning,2020. | 8   |     |     |
| ----------------------- | --- | --- | --- |
JunbangLiang,MingLin,andVladlenKoltun. Differentiableclothsimulationforinverseproblems.
| InNeuralInformationProcessingSystems,2019. | 2,8 |     |     |
| ------------------------------------------ | --- | --- | --- |
YiyiLiao,KatjaSchwarz,LarsMescheder,andAndreasGeiger. Towardsunsupervisedlearningof
generativemodelsfor3dcontrollableimagesynthesis. InProceedingsofComputerVisionand
| PatternRecognition,2019. | 9   |     |     |
| ------------------------ | --- | --- | --- |
C Karen Liu, Aaron Hertzmann, and Zoran Popovic´. Learning physics-based motion style with
nonlinearinverseoptimization. ACMTransactionsonGraphics(TOG),24(3):1071–1081,2005. 9
Shichen Liu, Tianye Li, Weikai Chen, and Hao Li. Soft rasterizer: A differentiable renderer for
image-based3dreasoning. ProceedingsofInternationalConferenceonComputerVision,2019. 3,
9,19
Matthew M. Loper and Michael J. Black. Opendr: An approximate differentiable renderer. In
| ProceedingsoftheEuropeanConferenceonComputerVision,2014. |     | 3,9 |     |
| -------------------------------------------------------- | --- | --- | --- |
MilesMacklin,MatthiasMüller,NuttapongChentanez,andTae-YongKim. Unifiedparticlephysics
forreal-timeapplications. ACMTransactionsonGraphics(TOG),33(4):1–12,2014. 2
DougalMaclaurin,DavidDuvenaud,MattJohnson,andJamieTownsend. Autograd,2015. URL
| https://github.com/HIPS/autograd. | 20  |     |     |
| --------------------------------- | --- | --- | --- |
JeffreyMahler,JackyLiang,SherdilNiyaz,MichaelLaskey,RichardDoan,XinyuLiu,JuanAparicio
Ojea,andKenGoldberg. Dex-net2.0: Deeplearningtoplanrobustgraspswithsyntheticpoint
| cloudsandanalyticgraspmetrics. | InRoboticsScienceandSystems,2017. |     | 4   |
| ------------------------------ | --------------------------------- | --- | --- |
Richard Mann, Allan Jepson, and Jeffrey Mark Siskind. The computational perception of scene
| dynamics. ComputerVisionandImageUnderstanding,65(2):113–128,1997. |     |     | 9   |
| ----------------------------------------------------------------- | --- | --- | --- |
CharlesCMargossian. Areviewofautomaticdifferentiationanditsefficientimplementation. Wiley
InterdisciplinaryReviews: DataMiningandKnowledgeDiscovery,9(4):e1305,2019. 20
VirajMehta,IanChar,WillieNeiswanger,YoungseogChung,AndrewOakleighNelson,MarkD
Boyer,EgemenKolemen,andJeffSchneider. Neuraldynamicalsystems: Balancingstructureand
| flexibilityinphysicalprediction. | ICLRWorkshops,2020. | 1   |     |
| -------------------------------- | ------------------- | --- | --- |
Lars Mescheder, Michael Oechsle, Michael Niemeyer, Sebastian Nowozin, and Andreas Geiger.
Occupancynetworks: Learning3dreconstructioninfunctionspace. InProceedingsofComputer
| VisionandPatternRecognition,2019. | 9   |     |     |
| --------------------------------- | --- | --- | --- |
Mateusz Michalkiewicz, Jhony K. Pontes, Dominic Jack, Mahsa Baktashmotlagh, and Anders
Eriksson. Implicit surface representations as layers in neural networks. In Proceedings of
| InternationalConferenceonComputerVision,2019. |     | 9   |     |
| --------------------------------------------- | --- | --- | --- |
Ben Mildenhall, Pratul P. Srinivasan, Rodrigo Ortiz-Cayon, Nima Khademi Kalantari, Ravi Ra-
mamoorthi,RenNg,andAbhishekKar. Locallightfieldfusion: Practicalviewsynthesiswith
| prescriptivesamplingguidelines. | ACMTransactionsonGraphics(TOG),2019. |     | 9   |
| ------------------------------- | ------------------------------------ | --- | --- |
13

PublishedasaconferencepaperatICLR2021
BenMildenhall,PratulP.Srinivasan,MatthewTancik,JonathanT.Barron,RaviRamamoorthi,and
RenNg. NeRF:Representingscenesasneuralradiancefieldsforviewsynthesis. InProceedings
oftheEuropeanConferenceonComputerVision,2020. 9
RoozbehMottaghi, HessamBagherinezhad, MohammadRastegari, andAliFarhadi. Newtonian
imageunderstanding:Unfoldingthedynamicsofobjectsinstaticimages.ProceedingsofComputer
VisionandPatternRecognition,2015. 9
RoozbehMottaghi,MohammadRastegari,AbhinavGupta,andAliFarhadi. "whathappensif..."
learningtopredicttheeffectofforcesinimages. InProceedingsoftheEuropeanConferenceon
ComputerVision,2016. 9
D.J.Murray-Smith. Theinversesimulationapproach: afocusedreviewofmethodsandapplications.
MathematicsandComputersinSimulation,53(4):239–247,2000. ISSN0378-4754. 9
ThuNguyen-Phuoc,ChuanLi,StephenBalaban,andYong-LiangYang. Rendernet: Adeepcon-
volutionalnetworkfordifferentiablerenderingfrom3dshapes. NeuralInformationProcessing
Systems,2018. 9
MichaelNiemeyer,LarsMescheder,MichaelOechsle,andAndreasGeiger. Differentiablevolumet-
ricrendering: Learningimplicit3drepresentationswithout3dsupervision. InProceedingsof
ComputerVisionandPatternRecognition,2020. 9
MerlinNimier-David,DelioVicini,TizianZeltner,andWenzelJakob. Mitsuba2: Aretargetable
forwardandinverserenderer. TransactionsonGraphics(ProceedingsofSIGGRAPHAsia),38(6),
2019. 9
Jeong Joon Park, Peter Florence, Julian Straub, Richard A. Newcombe, and Steven Lovegrove.
Deepsdf: Learningcontinuoussigneddistancefunctionsforshaperepresentation. InProceedings
ofComputerVisionandPatternRecognition,2019. 9
Despoina Paschalidou, Ali Osman Ulusoy, Carolin Schmitt, Luc van Gool, and Andreas Geiger.
Raynet: Learningvolumetric3dreconstructionwithraypotentials. InProceedingsofComputer
VisionandPatternRecognition,2019. 9
AdamPaszke,SamGross,FranciscoMassa,AdamLerer,JamesBradbury,GregoryChanan,Trevor
Killeen,ZemingLin,NataliaGimelshein,LucaAntiga,AlbanDesmaison,AndreasKopf,Edward
Yang, Zachary DeVito, Martin Raison, Alykhan Tejani, Sasank Chilamkurthy, Benoit Steiner,
LuFang,JunjieBai,andSoumithChintala. Pytorch: Animperativestyle,high-performancedeep
learninglibrary. InNeuralInformationProcessingSystems,2019. 3,17
Matt Pharr, Wenzel Jakob, and Greg Humphreys. Physically Based Rendering: From Theory to
Implementation. MorganKaufmannPublishersInc.,2016. ISBN0128006455. 2,7
Yi-LingQiao,JunbangLiang,VladlenKoltun,andMingCLin. Scalabledifferentiablephysicsfor
learningandcontrol. InternationalConferenceonMachineLearning,2020. 2,3
FabioRamos,RafaelCarvalhaesPossas,andDieterFox. Bayessim: adaptivedomainrandomization
viaprobabilisticinferenceforroboticssimulators. RoboticsScienceandSystems,2019. 2
NikhilaRavi,JeremyReizenstein,DavidNovotny,TaylorGordon,Wan-YenLo,JustinJohnson,and
GeorgiaGkioxari.Accelerating3ddeeplearningwithpytorch3d.arXivpreprintarXiv:2007.08501,
2020. 9
Google Research. Tiny Differentiable Simulator, 2020 (accessed May 15, 2020). URL https:
//github.com/google-research/tiny-differentiable-simulator. 3,8
DaniloJimenezRezende,SMAliEslami,ShakirMohamed,PeterBattaglia,MaxJaderberg,and
Nicolas Heess. Unsupervised learning of 3d structure from images. In Neural Information
ProcessingSystems,2016. 23
MathieuSalzmannandRaquelUrtasun. Physically-basedmotionmodelsfor3dtracking: Aconvex
formulation. InProceedingsofInternationalConferenceonComputerVision,2011. 9
14

PublishedasaconferencepaperatICLR2021
Alvaro Sanchez-Gonzalez, Victor Bapst, Kyle Cranmer, and Peter Battaglia. Hamiltonian graph
| networkswithodeintegrators. |     | InarXiv,2019. | 9,20 |     |     |
| --------------------------- | --- | ------------- | ---- | --- | --- |
ConnorSchenckandDieterFox. Spnets: Differentiablefluiddynamicsfordeepneuralnetworks. In
| InternationalConferenceonRobotLearning,2018. |     |     | 8   |     |     |
| -------------------------------------------- | --- | --- | --- | --- | --- |
EftychiosSifakisandJernejBarbic. Femsimulationof3ddeformablesolids: apractitioner’sguide
totheory,discretizationandmodelreduction. InACMSIGGRAPH2012courses,2012. 17
BreannanSmith,FernandoDeGoes,andTheodoreKim. Stableneo-hookeanfleshsimulation. ACM
| TransactionsonGraphics,37(2):1–15,2018a. |     |     | 17,19 |     |     |
| ---------------------------------------- | --- | --- | ----- | --- | --- |
EdwardSmith,ScottFujimoto,andDavidMeger. Multi-viewsilhouetteanddepthdecompositionfor
highresolution3dobjectrepresentation. InNeuralInformationProcessingSystems,2018b. 9
Edward J. Smith, Scott Fujimoto, Adriana Romero, and David Meger. Geometrics: Exploiting
geometricstructureforgraph-encodedobjects. InternationalConferenceonMachineLearning,
2020. 9
Changkyu SongandAbdeslamBoularias. Identifying mechanicalmodelsthroughdifferentiable
| simulations. | InLearningforDynamicalSystemsandControl(L4DC),2020a. |     |     |     | 3,8 |
| ------------ | ---------------------------------------------------- | --- | --- | --- | --- |
ChangkyuSongandAbdeslamBoularias. Learningtoslideunknownobjectswithdifferentiable
| physicssimulations. |     | InRoboticsScienceandSystems,2020b. |     | 3,8 |     |
| ------------------- | --- | ---------------------------------- | --- | --- | --- |
JosStam. Stablefluids. InProceedingsofthe26thannualconferenceonComputergraphicsand
| interactivetechniques,pp.121–128,1999. |     |     | 18,20 |     |     |
| -------------------------------------- | --- | --- | ----- | --- | --- |
TrevorStandley,OzanSener,DawnChen,andSilvioSavarese. image2mass: Estimatingthemassof
| anobjectfromitsimage. |     | InInternationalConferenceonRobotLearning,2017. |     |     | 9   |
| --------------------- | --- | ---------------------------------------------- | --- | --- | --- |
GiovanniSutanto,AustinS.Wang,YixinLin,MustafaMukadam,GauravS.Sukhatme,AksharaRai,
andFranziskaMeier. Encodingphysicalconstraintsindifferentiablenewton-euleralgorithm. In
| LearningforDynamicalsystemsandControl(L4DC),2020. |     |     |     | 9   |     |
| ------------------------------------------------- | --- | --- | --- | --- | --- |
TowakiTakikawa,JoeyLitalien,KangxueYin,KarstenKreis,CharlesLoop,DerekNowrouzezahrai,
AlecJacobson,MorganMcGuire,andSanjaFidler. Neuralgeometriclevelofdetail: Real-time
renderingwithimplicit3Dshapes. ProceedingsofComputerVisionandPatternRecognition,2021.
9
Mingxing Tan and Quoc Le. EfficientNet: Rethinking model scaling for convolutional neural
| networks. | InInternationalConferenceonMachineLearning,2019. |     |     | 4,24 |     |
| --------- | ------------------------------------------------ | --- | --- | ---- | --- |
EmanuelTodorov.Convexandanalytically-invertibledynamicswithcontactsandconstraints:Theory
andimplementationinmujoco. InIEEEInternationalConferenceonRoboticsandAutomation
| (ICRA),2014. | 18  |     |     |     |     |
| ------------ | --- | --- | --- | --- | --- |
PeterToth,DaniloJimenezRezende,AndrewJaegle,SébastienRacanière,AleksandarBotev,and
Irina Higgins. Hamiltonian generative networks. In International Conference on Learning
| Representations,2020. |     | 8,20 |     |     |     |
| --------------------- | --- | ---- | --- | --- | --- |
MarcToussaint, KelseyAllen, KevinSmith, andJoshuaTenenbaum. Differentiablephysicsand
stablemodesfortool-useandmanipulationplanning. InRoboticsScienceandSystems,2018. 3,8
BartvanMerriënboer,AlexanderBWiltschko,andDanMoldovan.Tangent:automaticdifferentiation
usingsourcecodetransformationinpython. InNeuralInformationProcessingSystems,2018. 3,
17
BinWang,PaulG.Kry,YuanminDeng,UriM.Ascher,HuiHuang,andBaoquanChen. Neural
material: Learning elastic constitutive material and damping models from sparse data. arXiv,
2018a. 9
Kun Wang, Mridul Aanjaneya, and Kostas Bekris. A first principles approach for data-efficient
systemidentificationofspring-rodsystemsviadifferentiablephysicsengines. InarXiv,2020. 9
15

PublishedasaconferencepaperatICLR2021
NanyangWang,YindaZhang,ZhuwenLi,YanweiFu,WeiLiu,andYu-GangJiang. Pixel2mesh:
Generating3dmeshmodelsfromsinglergbimages. InProceedingsoftheEuropeanConference
| onComputerVision,2018b. | 9   |     |     |     |
| ----------------------- | --- | --- | --- | --- |
NicholasWatters,DanielZoran,TheophaneWeber,PeterBattaglia,RazvanPascanu,andAndrea
Tacchetti. Visual interaction networks: Learning a physics simulator from video. In Neural
| InformationProcessingSystems,2017. |     | 1,9 |     |     |
| ---------------------------------- | --- | --- | --- | --- |
P.M.Wensing,S.Kim,andJ.E.Slotine. Linearmatrixinequalitiesforphysicallyconsistentinertial
parameteridentification: Astatisticalperspectiveonthemassdistribution. IEEERoboticsand
AutomationLetters,3(1):60–67,2018.
9
RonaldJ.Williams. Simplestatisticalgradient-followingalgorithmsforconnectionistreinforcement
MachineLearning,8(3–4):229–256,1992.
| learning. |     |     | ISSN0885-6125. | 2,5,22 |
| --------- | --- | --- | -------------- | ------ |
JiajunWu,IlkerYildirim,JosephJLim,WilliamTFreeman,andJoshuaBTenenbaum. Galileo:
Perceivingphysicalobjectpropertiesbyintegratingaphysicsenginewithdeeplearning. InNeural
| InformationProcessingSystems,2015. |     | 5,23 |     |     |
| ---------------------------------- | --- | ---- | --- | --- |
JiajunWu,JosephJLim,HongyiZhang,JoshuaBTenenbaum,andWilliamTFreeman. Physics101:
Learningphysicalobjectpropertiesfromunlabeledvideos. InBritishMachineVisionConference,
2016. 9
JiajunWu,ErikaLu,PushmeetKohli,WilliamTFreeman,andJoshuaBTenenbaum. Learningto
seephysicsviavisualde-animation. InNeuralInformationProcessingSystems,2017a. 3,8
JiajunWu,JoshuaBTenenbaum,andPushmeetKohli. Neuralscenede-rendering. InProceedingsof
| ComputerVisionandPatternRecognition,2017b. |     |     | 2   |     |
| ------------------------------------------ | --- | --- | --- | --- |
QiangengXu, WeiyueWang, DuyguCeylan, RadomirMech, andUlrichNeumann. Disn: Deep
implicitsurfacenetworkforhigh-qualitysingle-view3dreconstruction. InNeuralInformation
| ProcessingSystems,2019a. | 9   |     |     |     |
| ------------------------ | --- | --- | --- | --- |
ZhenjiaXu,JiajunWu,AndyZeng,JoshuaB.Tenenbaum,andShuranSong.Densephysnet:Learning
densephysicalobjectrepresentationsviamulti-stepdynamicinteractions. InRoboticsScienceand
| Systems,2019b. | 1,5,9 |     |     |     |
| -------------- | ----- | --- | --- | --- |
Ilker Yildirim, Tejas Kulkarni, Winrich Freiwald, and Joshua Tenenbaum. Efficient analysis-by-
synthesisinvision: Acomputationalframework,behavioraltests,andcomparisonwithneural
| representations. | InCogSci,2015. | 2   |     |     |
| ---------------- | -------------- | --- | --- | --- |
IlkerYildirim,MichaelJanner,MarioBelledonne,ChristianWallraven,W.A.Freiwald,andJoshuaB.
Tenenbaum. Causalandcompositionalgenerativemodelsinonlineperception. InCogSci,2017. 2
IlkerYildirim,MarioBelledonne,WinrichFreiwald,andJoshTenenbaum. Efficientinversegraphics
inbiologicalfaceprocessing. ScienceAdvances,6(10),2020. doi: 10.1126/sciadv.aax5979. 2
L.Yu,N.Duncan,andS.Yeung.Fillandtransfer:Asimplephysics-basedapproachforcontainability
| reasoning. InProceedingsofInternationalConferenceonComputerVision,2015. |     |     |     | 9   |
| ----------------------------------------------------------------------- | --- | --- | --- | --- |
YuxuanZhang,WenzhengChen,HuanLing,JunGao,YinanZhang,AntonioTorralba,andSanja
Fidler. Imagegansmeetdifferentiablerenderingforinversegraphicsandinterpretable3dneural
| rendering. InInternationalConferenceonLearningRepresentations,2021. |     |     |     | 9   |
| ------------------------------------------------------------------- | --- | --- | --- | --- |
YaofengDesmondZhong, BiswadipDey, andAmitChakraborty. Symplecticode-net: Learning
hamiltoniandynamicswithcontrol. InInternationalConferenceonLearningRepresentations,
2020. 9
Qian-YiZhou,JaesikPark,andVladlenKoltun. Open3D:Amodernlibraryfor3Ddataprocessing.
| arXiv:1801.09847,2018. | 9   |     |     |     |
| ---------------------- | --- | --- | --- | --- |
16

PublishedasaconferencepaperatICLR2021
A APPENDIX
A DIFFERENTIABLE PHYSICS ENGINE
UnderLagrangianmechanics,thestateofaphysicalsystemcanbedescribedintermsofgeneralized
coordinatesq,generalizedvelocitiesq˙ =u,anddesign,ormodelparametersθ. Forthepurposesof
exposition,wemakenodistinctionbetweenrigid-bodies,deformablesolids,orthin-shellmodels
ofclothandotherbodies. Althoughthespecificchoicesofcoordinatesandparametersvary, the
simulation procedure is virtually unchanged. We denote the combined state vector by s(t) =
[q(t),u(t)].
Thedynamicevolutionofthesystemisgovernedbyasecondorderdifferentialequations(ODE)
oftheformM¨s = f(s),whereMisamassmatrixthatmayalsodependonourstateanddesign
parametersθ.SolutionstoODEsofthistypemaybeobtainedthroughblackboxnumericalintegration
methods,andtheirderivativescalculatedthroughthecontinuousadjointmethodChenetal.(2018).
However, we instead consider our physics engine as a differentiable operation that provides an
implicitrelationshipbetweenastatevectors− =s(t)atthestartofatimestep,andtheupdatedstate
attheendofthetimesteps+ = s(t+∆t). Anarbitrarydiscretetimeintegrationschemecanbe
thenbeabstractedasthefunctiong(s−,s+,θ) = 0,relatingtheinitialandfinalsystemstateand
themodelparametersθ. Bytheimplicitfunctiontheorem,ifwecanspecifyalossfunctionlatthe
outputofthesimulator,wecancompute ∂l ascT ∂g ,wherecisthesolutiontothelinearsystem
∂s− ∂s−
∂g T c=− ∂l T ,andlikewiseforthemodelparametersθ.
∂s+ ∂s+
Whilethepartialderivatives ∂g , ∂g , ∂g canbecomputedbygraph-basedautomaticdifferentation
∂s− ∂s+ ∂θ
frameworksPaszkeetal.(2019);Abadietal.(2015);Bradburyetal.(2018),programtransformation
approachessuchasDiffTaichi,andGoogleTangentHuetal.(2020);vanMerriënboeretal.(2018)
areparticularlywell-suitedtosimulationcode. WeuseanembeddedsubsetofPythonsyntax,which
computes the adjoint of each simulation kernel at runtime, and generates C++/CUDA Kirk et al.
(2007)code. KernelsarewrappedascustomautogradoperationsonPyTorchtensors,whichallows
userstofocusonthedefinitionofphysicalmodels,andleveragethePyTorchtape-basedautodiff
totracktheoverallprogramflow. Whilethisformulationisgeneralenoughtorepresentexplicit,
multi-step,orfullyimplicittime-integrationschemes,weemploysemi-implicitEulerintegration,
whichisthepreferredintegrationschemeformostsimulatorsErezetal.(2015).
A.1 PHYSICALMODELS
Wenowdiscusssomeofthephysicalmodelsavailablein∇Sim.
DeformableSolids:Incontrastwithexistingsimulatorsthatusegrid-basedmethodsfordifferentiable
soft-bodysimulationHuetal.(2019;2020),weadoptafiniteelement(FEM)modelwithconstant
straintetrahedralelementscommonincomputergraphicsSifakis&Barbic(2012). Weusethestable
Neo-HookeanconstitutivemodelofSmithetal.Smithetal.(2018a)thatderivesper-elementforces
fromthefollowingstrainenergydensity:
µ λ µ
Ψ(q,θ)= (I −3)+ (J −α)2− log(I +1), (1)
2 C 2 2 C
where I ,J are invariants of strain, θ = [µ,λ] are the Lamé parameters, and α is a per-element
C
actuationvaluethatallowstheelementtoexpandandcontract.
NumericallyintegratingtheenergydensityovereachtetrahedralmeshelementwithvolumeV gives
e
(cid:80)
thetotalelasticpotentialenergy, U(q,θ) = V Ψ . Theforcesduetothispotentialf (s,θ) =
e e e
−∇ U(q,θ), can computed analytically, and their gradients obtained using the adjoint method
q
(cf.Section2.1).
DeformableThin-Shells: Tomodelthin-shellssuchasclothing,weuseconstantstraintriangular
elementsembeddedin3D.TheNeo-Hookeanconstitutivemodelaboveisappliedtomodelin-plane
elasticdeformation,withtheadditionofabendingenergyf (s,θ) = k sin(φ +α)d,wherek is
b b 2 b
thebendingstiffness,φisthedihedralanglebetweentwotriangularfaces,αisaper-edgeactuation
valuethatallowsthemeshtoflexinwardsoroutwards,anddistheforcedirectiongivenbyBridson
17

PublishedasaconferencepaperatICLR2021
etal.(2005). Wealsoincludealift/dragmodelthatapproximatestheeffectofthesurroundingairon
thesurfaceofmesh.
Rigid Bodies: We represent the state of a 3D rigid body as q = [x,r] consisting of a position
b
x∈R3,andaquaternionr∈R4.Thegeneralizedvelocityofabodyisu
b =[v,ω]andthedynamics
ofeachbodyisgivenbytheNewton-Eulerequations,
|     |     | (cid:20) | (cid:21)(cid:20) | (cid:21) (cid:20) (cid:21) | (cid:20) | (cid:21) |     |     |     |
| --- | --- | -------- | ---------------- | -------------------------- | -------- | -------- | --- | --- | --- |
|     |     | m        | 0 v˙             | f                          | 0        |          |     |     |     |
|     |     |          |                  | =                          | −        |          |     |     | (2) |
|     |     | 0        | I ω˙             | τ                          | ω×Iω     |          |     |     |     |
where the mass m and inertia matrix I (expressed at the center of mass) are considered design
parametersθ.
Contact: Weadoptacompliantcontactmodelthatassociateselasticanddampingforceswitheach
nodalcontactpoint. Themodelisparameterizedbyfourscalarsθ =[k ,k ,k ,µ],corresponding
|     |     |     |     |     |     | e d | f   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
to elastic stiffness, damping, frictional stiffness, and friction coefficient respectively. To prevent
interpenetrationweuseaproportionalpenalty-basedforce,f (s,θ)=−n[k C(q)+k C˙(u)],where
|     |     |     |     |     | n   | e   |     | d   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
nisacontactnormal,andC isagapfunctionmeasureofoverlapprojectedontoR+. Wemodel
frictionusingarelaxedCoulombmodelTodorov(2014)f (s,θ)=−D[min(µ|f |,k u )],where
|     |     |     |     |     | f   |     | n   | f s |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Disabasisofthecontactplane,andu =DTuistheslidingvelocityatthecontactpoint. While
s
theseforcesareonlyC0continuous,wefoundthatthiswassufficientforoptimizationoveravariety
ofobjectives.
Morephysicalsimulations:Wealsoimplementanumberofotherdifferentiablesimulationssuchas
pendula,mass-springs,andincompressiblefluidsStam(1999). Wenotethesesystemshavealready
beendemonstratedinpriorart,andthusfocusonthemorechallengingsystemsinourpaper.
| B DISCRETE | ADJOINT | METHOD |     |     |     |     |     |     |     |
| ---------- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- |
Above,wepresentedaformulationoftime-integrationusingthediscreteadjointmethodthatrepre-
sentsanarbitrarytime-steppingschemethroughtheimplicitrelation,
g(s−,s+,θ)=0.
(3)
This formulation is general enough to represent both explicit or implicit time-stepping methods.
Whileexplicitmethodsareoftensimpletoimplement,theymayrequireextremelysmalltime-steps
forstability,whichisproblematicforreverse-modeautomaticdifferentiationframeworksthatmust
explicitlystoretheinputstateforeachdiscretetimestepinvocationoftheintegrationroutine. On
the other hand, implicit methods can introduce computational overhead or unwanted numerical
dissipation Hairer et al. (2006). For this reason, many real-time physics engines employ a semi-
implicit(symplectic)EulerintegrationschemeErezetal.(2015),duetoitseaseofimplementation
and numerical stability in most meaningful scenarios (conserves energy for systems where the
Hamiltonianistime-invariant).
Wenowgiveaconcreteexampleofthediscreteadjointmethodappliedtosemi-implicitEuler. For
thestatevariablesdefinedabove,theintegrationstepmaybewrittenasfollows,
|     |     |     | (cid:20) u+−u−−∆tM−1f(s−) |     |     | (cid:21) |     |     |     |
| --- | --- | --- | ------------------------- | --- | --- | -------- | --- | --- | --- |
g(s−,s+,θ)=
|     |     |     | q+−q−−∆tu+ |     |     | =0. |     |     | (4) |
| --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
Notethatingeneral,themassmatrixMisafunctionofqandθ. Forconcisenessweonlyconsider
thedependenceonθ,althoughtheoverallprocedureisunchangedinthegeneralcase. Weprovide
abriefsketchofcomputingthegradientsofg(s−,s+,θ).
Inthecaseofsemi-implicitintegration
above,thesearegivenbythefollowingequations:
∂g (cid:20) −∆tM−1 ∂f −I−∆tM−1 ∂f (cid:21) ∂g (cid:20) (cid:21) ∂g (cid:20) −∆t∂M−1(cid:21)
|     |       |     |       |     |     | 0 I    |     |     |     |
| --- | ----- | --- | ----- | --- | --- | ------ | --- | --- | --- |
| =   | ∂q(t) |     | ∂u(t) |     | =   |        | =   | ∂θ  | .   |
| ∂s− | −I    |     | 0     | ∂s+ |     | I −∆tI | ∂θ  | 0   |     |
(5)
18

PublishedasaconferencepaperatICLR2021
In the case of semi-implicit Euler, the triangular structure of these Jacobians allows the adjoint
variablestobecomputedexplicitly.ForfullyimplicitmethodssuchasbackwardsEuler,theJacobians
maycreatealinearsystemthatmustbefirstsolvedtogenerateadjointvariables.
C PHYSICAL MODELS
Wenowundertakeamoredetaileddiscussionofthephysicalmodelsimplementedin∇Sim.
(a)TriangularFEMelement (b)TetrahedralFEMelement
Figure8: MeshDiscretization: Weusetriangular(a)andtetrahedral(b)FEMmodelswithangle-basedand
volumetricactivationparameters,α. Thesemesh-baseddiscretizationsareanaturalfitforourdifferentiable
rasterizationpipeline,whichisdesignedtooperateontriangles.
C.1 FINITEELEMENTMETHOD
Asdescribedinsection3.2("Physicalmodels"),weuseahyperelasticconstitutivemodelbasedon
theneo-HookeanmodelofSmithetal. Smithetal.(2018a):
µ λ µ
Ψ(q,θ)= (I −3)+ (J −α)2− log(I +1). (6)
2 C 2 2 C
TheLaméparameters,λ,µ,controltheelement’sresistancetoshearingandvolumetricstrains. These
maybespecifiedonaper-elementbasis,allowingustorepresentheterogeneousmaterials. Incontrast
tootherworkusingparticle-basedmodelsHuetal.(2020),weadoptamesh-baseddiscretization
for deformable shells and solids. For thin-shells, such as cloth, the surface is represented by a
triangle mesh as in Figure 8a, enabling straightforward integration with our triangle mesh-based
differentiablerasterizerLiuetal.(2019);Chenetal.(2019). Forsolids,weuseatetrahedralFEM
modelasillustratedinFigure8b. Boththesemodelsincludeaper-elementactivationparameterα,
whichforthin-shells,allowsustocontroltherelativedihedralanglebetweentwoconnectedfaces.
Fortetrahedralmeshes,thisenableschangingtheelement’svolume,enablinglocomotion,asinthe
control-femexample.
C.2 CONTACT
Implicitcontactmethodsbasedonlinearcomplementarityformulations(LCP)ofcontactmaybe
usedtomaintainhardnon-penetrationconstraintsdeAvilaBelbute-Peresetal.(2018). However,we
foundrelaxedmodelsofcontact—usedintypicalphysicsenginesErezetal.(2015)—weresufficient
forourexperiments. Inthisapproach,contactforcesarederivedfromaone-sidedquadraticpotential,
givingrisetopenaltyforcesoftheform9a. WhileCoulombfrictionmayalsobemodeledasanLCP,
weusearelaxedmodelwherethestickregimeisrepresentedbyastiffquadraticpotentialaround
theorigin,andalinearportionintheslipregime,asshowninFigure9b. Togeneratecontacts,we
testeachvertexofameshagainstacollisionplaneandintroduceacontactwithinsomedistance
thresholdd.
19

PublishedasaconferencepaperatICLR2021
|     | 1       |                   |     | 1       |               |     |
| --- | ------- | ----------------- | --- | ------- | ------------- | --- |
|     | 0.5     |                   |     | 0.5     |               |     |
|     | ecroF   |                   |     | ecroF   |               |     |
|     | 0       |                   |     | 0       |               |     |
|     | -0.5    |                   |     | -0.5    |               |     |
|     |         | Exact             |     |         | Coulomb       |     |
|     |         | Relaxed           |     |         | Relaxed       |     |
|     | -1      |                   |     | -1      |               |     |
|     | -1 -0.5 | 0 0.5             | 1   | -1 -0.5 | 0 0.5         | 1   |
|     |         | Penetration Depth |     |         | Slip Velocity |     |
|     |         | (a)               |     |         | (b)           |     |
Figure9: ContactModel: Tomodelnon-interpenetrationconstraintsweusearelaxedmodelofcontactthat
replacesadeltafunctionwithalinearhingecorrespondingtoaquadraticpenaltyenergy(a).Tomodelfriction
weusearelaxedCoulombmodel,thatreplacesthestepfunctionwithasymmetrichinge(b).
C.3 PENDULA
Wealsoimplementsimpleanddoublependula,astoyexamplesofwell-behavedandchaoticsystems
respectively,andestimatetheparametersofthesystem(i.e.,thelength(s)oftherod(s)andinitial
angulardisplacement(s)), bycomparingtherenderedvideos(assuminguniformlyrandominitial
guesses)withthetruevideos.Aspendulahaveextensivelybeenstudiedinthecontextofdifferentiable
physicssimulationDegraveetal.(2016);deAvilaBelbute-Peresetal.(2018);Cranmeretal.(2020b);
Toth et al. (2020); Greydanus et al. (2019); Sanchez-Gonzalez et al. (2019), we focus on more
challengingsystemswhichhavenotbeenstudiedinpriorart.
C.4 INCOMPRESSIBLEFLUIDS
Asanexampleofincompressiblefluidsimulation,weimplementasmokesimulatorfollowingthe
popularsemi-LagrangianadvectionschemeofStametal.Stam(1999). At2:20inoursupplementary
video attachment, we show an experiment which optimizes the initial velocities of smoke parti-
clestoformadesiredpattern. Similarschemeshavealreadybeenrealizeddifferentiably, e.g. in
DiffTaichiHuetal.(2020)andautogradMaclaurinetal.(2015).
| D   | SOURCE-CODE | TRANSFORMATION | FOR | AUTOMATIC DIFFERENTIATION |     |     |
| --- | ----------- | -------------- | --- | ------------------------- | --- | --- |
Thediscreteadjointmethodrequirescomputinggradientsofphysicalquantitieswithrespecttostate
anddesignparameters. Todoso,weadoptasourcecodetransformationapproachtoperformreverse
modeautomaticdifferentiationHuetal.(2020);Margossian(2019). Weuseadomain-specificsubset
ofthePythonsyntaxextendedwithprimitvesforrepresentingvectors,matrices,andquaternions.
Eachtypeincludesfunctionsforactingonthem,andthecorrespondingadjointmethod. Anexample
simulationkernelisthendefinedasfollows:
@kernel
1
2 def integrate_particles(
|     | x : tensor(float3), |     |     |     |     |     |
| --- | ------------------- | --- | --- | --- | --- | --- |
3
| 4   | v : tensor(float3), |     |     |     |     |     |
| --- | ------------------- | --- | --- | --- | --- | --- |
| 5   | f : tensor(float3), |     |     |     |     |     |
|     | w : tensor(float),  |     |     |     |     |     |
6
| 7   | gravity : tensor(float3), |     |     |     |     |     |
| --- | ------------------------- | --- | --- | --- | --- | --- |
|     | dt : float,               |     |     |     |     |     |
8
| 9   | x_new : tensor(float3), |     |     |     |     |     |
| --- | ----------------------- | --- | --- | --- | --- | --- |
| 10  | v_new : tensor(float3)  |     |     |     |     |     |
11 ):
12
|     | # Get thread ID |     |     |     |     |     |
| --- | --------------- | --- | --- | --- | --- | --- |
13
| 14  | thread_id = tid() |     |     |     |     |     |
| --- | ----------------- | --- | --- | --- | --- | --- |
15
| 16  | # Load state variables  | and parameters |     |     |     |     |
| --- | ----------------------- | -------------- | --- | --- | --- | --- |
| 17  | x0 = load(x, thread_id) |                |     |     |     |     |
20

PublishedasaconferencepaperatICLR2021
| 18 v0 =  | load(v, thread_id)   |     |     |
| -------- | -------------------- | --- | --- |
| 19 f0 =  | load(f, thread_id)   |     |     |
| inv_mass | = load(w, thread_id) |     |     |
20
21
| 22 # Load | external forces  |     |     |
| --------- | ---------------- | --- | --- |
| 23 g =    | load(gravity, 0) |     |     |
24
| # Semi-implicit | Euler |     |     |
| --------------- | ----- | --- | --- |
25
| 26 v1 = | v0 + (f0 * inv_mass | - g * step(inv_mass)) | * dt |
| ------- | ------------------- | --------------------- | ---- |
| 27 x1 = | x0 + v1 * dt        |                       |      |
28
| 29 # Store   | results    |     |     |
| ------------ | ---------- | --- | --- |
| store(x_new, | thread_id, | x1) |     |
30
| 31 store(v_new, | thread_id, | v1) |     |
| --------------- | ---------- | --- | --- |
Listing1:ParticleIntegrationKernel
Atruntime,thekernel’sabstractsyntaxtree(AST)isparsedusingPython’sbuilt-inastmodule.
We
thengenerateC++kernelcodeforforwardandreversemode,whichmaybecompiledtoaCPUor
GPUexecutableusingthePyTorchtorch.utils.cpp_extensionmechanism.
Thisapproachallowswritingimperativecode,withfine-grainedindexingandimplicitoperatorfusion
(sincealloperationsinakernelexecuteasoneGPUkernellaunch). Eachkerneliswrappedasa
PyTorchautogradoperationsothatitfitsnativelyintothelargercomputationalgraph.
| E MPC | CONTROLLER | ARCHITECTURE |     |
| ----- | ---------- | ------------ | --- |
For our model predictive control examples, we use a simple 3-layer neural network architecture
illustratedinFigure10. Withsimulationtimetasinputwegenerate N phase-shiftedsinusoidal
signals which are passed to a fully-connected layer (zero-bias), and a final activation layer. The
outputisavectorofper-elementactivationvaluesasdescribedintheprevioussection.
Figure10:Oursimplenetworkarchitectureusedtheforcontrol-walkerandcontrol-femtasks.
F LOSS LANDSCAPES FOR PARAMETER ESTIMATION OF DEFORMABLE SOLIDS
∇Simintegratesseveralfunctionalblocks,manyofwhichcontainnonlinearoperations. Furthermore,
weemployapixelwisemean-squarederror(MSE)lossfunctionforestimatingphysicalparameters
Todemonstratewhetherthegradientsobtainedfrom∇Simarerelevantforthetaskof
fromvideo.
physicalparameterestimation,inFigure2ofthemainpaper,wepresentananalysisoftheMSEloss
landscapeformassestimation.
F.1 ELASTICITYPARAMETER
Wenowpresentasimilaranalysisforelasticityparameterestimationindeformablesolids. Figure11a
showsthelosslandscapewhenoptimizingfortheLaméparametersofadeformablesolidFEM.In
thiscase,bothparametersλandµaresetto1000. Ascanbeseenintheplot,thelosslandscapehas
21

PublishedasaconferencepaperatICLR2021
aunique,dominantminimumat1000. Webelievethewell-behavednatureofourlosslandscapeisa
keycontributingfactortotheprecisephysical-parameterestimationabilityof∇Sim.
F.2 LOSSLANDSCAPEINPYBULLET(REINFORCE)
Figure11showshowoptimizationusingREINFORCEcanintroducecomplications. Asthesimu-
lationbecomesunstablewithmassesclosetozero,poorlocaloptimumcanarisenearthemeanof
thecurrentestimatedmass. ThisillustratesthatoptimizationthroughREINFORCEisonlypossible
aftercarefultuningofstepsize,samplingnoiseandsamplingrange. Thisreducestheutilityofthis
methodinarealisticsettingwherethesehyperparametersarenotknownapriori.
(a)Lamélosslandscape (b)PyBulletlosslandscape
Figure11:LossLandscapes:(left)whenoptimizingfortheelasicityparametersofadeformableFEMsolid.
BoththeLaméparametersλandµaresetto1000,wheretheMSElosshasaunique,dominantminimum.
(right)whenoptimizingforthemass,thereward(negativenormalizedMSE)hasamaximumclosetotheground
truthmaximumbutthenegativeloglikelihoodofeachmasssamplethat’smultipliedwiththerewardonlyshows
alocalminimumthat’ssensitivetothecenterofthecurrentmassestimate.
F.3 IMPACTOFTHELENGTHOFAVIDEOSEQUENCE
Toassesstheimpactofthelengthofavideoonthequalityofoursolution,weplotthelosslandscapes
for videos of varying lengths in Fig. 12. We find that shorter videos tend to have steeper loss
landscapes compared to longer ones. The frame-rate also has an impact on the steepness of the
landscape. Inallcasesthough,thelosslandscapeissmoothandhasthesameuniqueminimum.
G DATASET DETAILS
Fortherigid-bodytaskofphysicalparameterestimationfromvideo,wecuratedadatasetcomprising
of14meshes,asshowninFig.13. Theobjectsincludeacombinationofprimitiveshapes,fruitsand
vegetables,animals,officeobjects,andairplanes. Foreachexperiment,weselectanobjectatrandom,
andsampleitsphysicalattributesfromapredefinedrange: densitiesfromtherange[2,12]kg/m3,
contactparametersk ,k ,k fromtherange[1,500],andacoefficientoffrictionµfromtherange
e d f
[0.2,1.0]. Thepositions,orientations,(anisotropic)scalefactors,andinitialvelocitiesaresampled
uniformlyatrandomfromacubeofside-length13mcenteredonthecamera. Acrossallrigid-body
experiments,weuse800objectsfortrainingand200objectsfortesting.
H BASELINES
Inthissection,wepresentimplementationdetailsofthebaselinesusedinourexperiments.
H.1 PYBULLET+REINFORCE
Toexplorewhetherexistingnon-differentiablesimulatorscanbeemployedforphysicalparameter
estimation,wetakePyBulletCoumans&Bai(2016–2019)–apopularphysicsengine–andmake
it trivially differentiable, by gradient estimation. We employ the REINFORCE Williams (1992)
22

PublishedasaconferencepaperatICLR2021
Figure12:Impactofthelengthofavideosequenceonthelosslandscape.Noticehowthelosslandscapeis
muchsteeperforsmallervideos(e.g.,MSEoffirstandlastframes).Nonetheless,allcaseshaveasmoothloss
landscapewiththesameuniqueminimum.
Figure13:Objectsusedinourrigid-bodyexperiments. Allofthesemesheshavebeensimplifiedtocontain
250orfewervertices,forfastercollisiondetectiontimes.
techniquetoacquireanapproximategradientthroughtheotherwisenon-differentiableenvironment.
TheimplementationwasinspiredbyWuetal.(2015)andRezendeetal.(2016). Inconcurrentwork,
asimilarideawasexploredinEhsanietal.(2020).
In PyBullet, the mass parameter of the object is randomly initialized in the range [0,N ], where
v
N is the number of vertices, the object is set to the same starting position and orientation as in
v
thedataset,andthecameraparametersareidenticaltothoseusedinthedataset. Thisconfiguration
ensuresthatifthemasswerecorrect,thevideoframesrenderedoutbyPyBulletwouldperfectly
align with those generated by ∇Sim. Each episode is rolled out for the same duration as in the
dataset(60frames,correspondingto2secondsofmotion). InPyBulletthisisachievedbyrunning
thesimulationat240Hzandskipping7framesbetweenobservations. TheREINFORCErewardis
calculatedbysummingtheindividualL2lossesbetweengroundtruthframesandPyBulletframes,
thenmultiplyingeachby−1toestablishaglobalmaximumatthecorrectmass,incontrastwitha
globalminimumasin∇Sim. Whenallindividualframerewardshavebeencalculated,alltrajectory
rewardsarenormalizedbeforecalculatingtheloss. Thisensuresrewardsarescaledcorrectlywith
respecttoREINFORCE’snegativesampleloglikelihood,butwhenthemassvalueapproachesthe
localoptimum,canleadtoinstabilityintheoptimizationprocess. Tomitigatethisinstability,we
23

PublishedasaconferencepaperatICLR2021
introducerewarddecay,ahyperparameterthatslowlydecreasestherewardvaluesasoptimization
progressesinasimilarmannertolearningratedecay. Beforeeachoptimizationstep,allnormalized
frame reward values are multiplied by reward_decay. After the optimization step, the decay is
updatedbyreward_decay = reward_decay∗decay_factor. Thehyperparametersusedinthis
baselinecanbefoundinTable5.
| Parameter | Value | Meaning |     |     |     |
| --------- | ----- | ------- | --- | --- | --- |
no_samples
5 Howoftenwasthemasssampledateverystep
| optimization_steps | 125 | Totalnumberofoptimizationsteps |     |     |     |
| ------------------ | --- | ------------------------------ | --- | --- | --- |
sample_noise 0.05 Std. dev. ofnormaldistributionthatmassissampledfrom
decay_factor 0.925 Factorthatrewarddecayismultipliedwithafteroptimizerstep
| dataset_size | 200 | Numberofbodiesthatthemethodwasevaluatedon |     |     |     |
| ------------ | --- | ----------------------------------------- | --- | --- | --- |
Table5:PyBullet-REINFORCEhyperparameters.
H.2 CNNFORDIRECTPARAMETERESTIMATION
Intherigid-bodyparameterestimationexperiments,wetrainaConvNetbaseline,buildingonthe
EfficientNet-B0architectureTan&Le(2019). TheConvNetconsistsoftwoconvolutionallayers
withparameters(PyTorchconvention): (1280,128,1),(128,32,1),followedbylinearlayersand
ReLUactivationswithsizes[7680,1024,100,100,100,5]. Noactivationisappliedovertheoutput
oftheConvNet. Wetrainthemodeltominimizethemean-squarederrorbetweentheestimatedand
thetrueparameters,andusetheAdamoptimizerKingma&Ba(2015)withlearningrateof0.0001.
Eachmodelwastrainedfor100epochsonaV100GPU.Theinputimageframeswerepreprocessed
byresizingthemto64×64pixels(toreduceGPUmemoryconsumption)andthefeatureswere
extractedwithapretrainedEfficientNet-B0.
I COMPUTE
|     | AND TIMING | DETAILS |     |     |     |
| --- | ---------- | ------- | --- | --- | --- |
Mostofthemodelspresentedin∇Simcanbetrainedandevaluatedonmodernlaptopsequipped
withgraphicsprocessingunits(GPUs). Wefindthat,onalaptopwithanInteli7processoranda
GeForceGTX1060GPU,parameterestimationexperimentsforrigid/nonrigidbodiescanberunin
under5-20minutesperobjectonCPUandinunder1minuteontheGPU.Thevisuomotorcontrol
experiments(control-fem,control-cloth)takeabout30minutesperepisodeontheCPU
andunder5minutesperepisodeontheGPU.
| J OVERVIEW | OF AVAILABLE | DIFFERENTIABLE | SIMULATIONS |     |     |
| ---------- | ------------ | -------------- | ----------- | --- | --- |
Table6presentsanoverviewofthedifferentiablesimulationsimplementedin∇Sim,andtheoptimiz-
ableparameterstherein.
|     | pos vel mass | rot rest stiff | damp actuation | g µ | e extforces |
| --- | ------------ | -------------- | -------------- | --- | ----------- |
Rigidbody (cid:88) (cid:88) (cid:88) (cid:88) (cid:88) (cid:88) (cid:88)
| Simplependulum | (cid:88) |     |     | (cid:88) | (cid:88) |
| -------------- | -------- | --- | --- | -------- | -------- |
| Doublependulum | (cid:88) |     |     | (cid:88) | (cid:88) |
Deformableobject (cid:88) (cid:88) (cid:88) (cid:88) (cid:88) (cid:88) (cid:88) (cid:88)
| Cloth            | (cid:88) (cid:88) | (cid:88) (cid:88) (cid:88) | (cid:88) | (cid:88) |     |
| ---------------- | ----------------- | -------------------------- | -------- | -------- | --- |
| Fluid(Smoke)(2D) | (cid:88)          |                            |          |          |     |
Table6: Anoverviewofoptimizableparametersin∇Sim. Tablecolumnsare(inorder,fromlefttoright):
Initialparticlepositions(pos),Initialparticlevelocities(vel),Per-particlemass(mass),Initialobjectorientation
(rot), Spring rest lengths (rest), Spring stiffnesses (stiff), Spring damping coefficients (damp), Actuation
parameters(actuation),Gravity(g),Frictionparametersµ,Elasticityparameters(e),Externalforceparameters
(extforces).
24

PublishedasaconferencepaperatICLR2021
K LIMITATIONS
Whileprovidingawiderangeofpreviouslyinaccessiblecapabilities,∇Simhasafewlimitationsthat
wediscussinthissection. Theseshortcomingsalsoforminterestingavenuesforsubsequentresearch.
• ∇Sim(andequivalently∇PyBullet)areineptathandlingtinymasses(100gandless). Optimizing
forphysicalparametersforsuchobjectsrequiresacloserlookatthedesignofphysicsengineand
possibly,numericalstability.
• Articulated bodies are not currently implemented in ∇Sim. Typically, articulated bodies are
composedofmultipleprismaticjointswhichlendadditionaldegreesoffreedomtothesystem.
• Whilecapableofmodelingcontactswithsimplegeometries(suchasbetweenarbitrarytriangle
meshes and planar surfaces), ∇Sim has limited capability to handle contact-rich motion that
introducesalargenumberofdiscontinuities. Onewaytohandlecontactsdifferentiablycouldbe
toemploymoresophisticatedcontactdetectiontechniquesandsolvealinearcomplementarity
problem(LCP)ateachstep,asdoneindeAvilaBelbute-Peresetal.(2018).
• Asidefromtheaforementioneddrawbacks,wenotethatphysicsenginesareadeptatmodeling
phenomenawhichcanbecodified. However,thereareseveralunmodeledphysicalphenomena
thatoccurinreal-worldvideoswhichmustberesolvedbefore∇Simcanbedeployedinthewild.
L BROADER IMPACT
Muchprogresshasbeenmadeonend-to-endlearninginvisualdomains. Ifsuccessful,imageand
videounderstandingpromisesfar-reachingapplicationsfromsaferautonomousvehiclestomore
realisticcomputergraphics,butrelyingonthesetoolsforplanningandcontrolposessubstantialrisk.
Neuralinformationprocessingsystemshaveshownexperimentallypromisingresultsonvisuomotor
tasks,yetfailinunpredictableandunintuitivewayswhendeployedinreal-worldapplications. If
embodiedlearningagentsaretoplayabroaderroleinthephysicalworld,theymustbeheldtoa
higher standard of interpretability. Establishing trust requires not just empirical, but explanatory
evidenceintheformofphysicallygroundedmodels.
Ourworkprovidesabridgebetweengradient-andmodel-basedoptimization. Explicitlymodeling
visual dynamics using well-understood physical principles has important advantages for human
explainabilityanddebuggability.
Unlikeend-to-endneuralarchitectureswhichdistributebiasacrossalargesetofparameters,∇Sim
trades their flexibility for physical interpretability. This does not eliminate the risk of bias in
simulation,butallowsustoisolatebiastophysicallygroundedvariables. Wherediscrepancyoccurs,
users can probe the model to obtain end-to-end gradients with respect to variation in physical
orientationandmaterialproperties,orpixelwisedifferences. Differentiablesimulatorslike∇Sim
affordanumberofopportunitiesforuseandabuse. Weenvisionthefollowingscenarios.
• Atechniciancouldqueryatrainedmodel,"Whatphysicalparametersisthesteeringcontroller
mostsensitiveto?",or"Whathappensiffrictionwereslightlyloweronthatstretchofroadway?"
• Anenergy-consciousorganizationcoulduse∇Simtoaccelerateconvergenceofreinforcement
learningmodels,reducingtheenergyconsumptionrequiredfortraining.
• Using differentiable simulation, an adversary could efficiently construct a physically plausible
scenecausingthemodeltoproduceanincorrectpredictionortakeanunsafeaction.
Video understanding is a world-building exercise with inherent modeling bias. Using physically
well-studied models makes those modeling choices explicit, however mitigating the risk of bias
still requires active human participation in the modeling process. While a growing number of
physically-basedrenderingandanimationeffortsarecurrentlyunderway,ourapproachdoesrequire
a high upfront engineering cost in simulation infrastructure. To operationalize these tools, we
anticipatepractitionerswillneedtodevotesignificantefforttoidentifyingandreplicatingunmodeled
dynamicsfromrealworld-trajectories. Differentiablesimulationoffersacomputationallytractable
andphysicallyinterpretablepathwayfordoingso,allowinguserstoestimatephysicaltrajectories
andthepropertieswhichgovernthem.
25