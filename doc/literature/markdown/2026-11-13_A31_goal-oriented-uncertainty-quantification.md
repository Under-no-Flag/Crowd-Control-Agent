Downloaded from orbit.dtu.dk on: Nov 13, 2026
Uncertainty quantification for goal-oriented inverse problems via variational encoder-
decoder networks
Afkham, Babak Maboudi; Chung, Julianne; Chung, Matthias
Published in:
Inverse Problems
Link to article, DOI:
10.1088/1361-6420/ad5373
Publication date:
2024
Document Version
Publisher's PDF, also known as Version of record
Link back to DTU Orbit
Citation (APA):
Afkham, B. M., Chung, J., & Chung, M. (2024). Uncertainty quantification for goal-oriented inverse problems via
variational encoder-decoder networks. Inverse Problems, 40(7), Article 075010. https://doi.org/10.1088/1361-
6420/ad5373
General rights
Copyright and moral rights for the publications made accessible in the public portal are retained by the authors and/or other copyright
owners and it is a condition of accessing publications that users recognise and abide by the legal requirements associated with these rights.
 Users may download and print one copy of any publication from the public portal for the purpose of private study or research.
 You may not further distribute the material or use it for any profit-making activity or commercial gain
 You may freely distribute the URL identifying the publication in the public portal
If you believe that this document breaches copyright please contact us providing details, and we will remove access to the work immediately
and investigate your claim.

InverseProblems
InverseProblems40(2024)075010(27pp) https://doi.org/10.1088/1361-6420/ad5373
| Uncertainty     |          | quantification |     |          |             | for | goal-oriented |     |     |     |
| --------------- | -------- | -------------- | --- | -------- | ----------- | --- | ------------- | --- | --- | --- |
| inverse         | problems |                |     | via      | variational |     |               |     |     |     |
| encoder-decoder |          |                |     | networks |             |     |               |     |     |     |
Chung2,∗
|     | Babak | Maboudi | Afkham1, |     | Julianne |     |     |    |     |     |
| --- | ----- | ------- | -------- | --- | -------- | --- | --- | --- | --- | --- |
Chung2
and Matthias
1 DTUCompute,DepartmentofAppliedMathematicsandComputerScience,
TechnicalUniversityofDenmark,Lyngby,Denmark
2
DepartmentofMathematics,EmoryUniversity,Atlanta,GA30322,UnitedStates
ofAmerica
E-mail:jmchung@emory.edu
Received29September2023;revised28March2024
Acceptedforpublication3June2024
Published17June2024
Abstract
Inthiswork,wedescribeanewapproachthatusesvariationalencoder-decoder
|     | (VED) | networks | for | efficient | uncertainty |     | quantification | for | goal-oriented |     |
| --- | ----- | -------- | --- | --------- | ----------- | --- | -------------- | --- | ------------- | --- |
inverseproblems.Contrarytostandardinverseproblems,theseapproachesare
|     | goal-oriented |     | in that the | goal | is to estimate |     | some quantities |     | of interest | (QoI) |
| --- | ------------- | --- | ----------- | ---- | -------------- | --- | --------------- | --- | ----------- | ----- |
thatarefunctionsofthesolutionofaninverseproblem,ratherthanthesolution
|     | itself.   | Moreover, | we are    | interested | in         | computing | uncertainty |     | metrics | associ-  |
| --- | --------- | --------- | --------- | ---------- | ---------- | --------- | ----------- | --- | ------- | -------- |
|     | ated with | the       | QoI, thus | utilizing  | a Bayesian |           | approach    | for | inverse | problems |
thatincorporatesthepredictionoperatorandtechniquesforexploringthepos-
terior.Thismaybeparticularlychallenging,especiallyfornonlinear,possibly
|     | unknown, | operators | and     | nonstandard |          | prior     | assumptions. | We          | harness       | recent |
| --- | -------- | --------- | ------- | ----------- | -------- | --------- | ------------ | ----------- | ------------- | ------ |
|     | advances | in        | machine | learning,   | i.e. VED | networks, |              | to describe | a data-driven |        |
approachtolarge-scaleinverseproblems.Thisenablesareal-timeuncertainty
|     | quantification |     | for the | QoI. One | of the | advantages | of  | our approach |     | is that we |
| --- | -------------- | --- | ------- | -------- | ------ | ---------- | --- | ------------ | --- | ---------- |
avoidtheneedtosolvechallenginginversionproblemsbytraininganetwork
|     | to approximate |     | the mapping |     | from observations |     | to QoI. | Another | main | benefit |
| --- | -------------- | --- | ----------- | --- | ----------------- | --- | ------- | ------- | ---- | ------- |
isthatweenableuncertaintyquantificationfortheQoIbyleveragingprobab-
|     | ility distributions |     | in the  | latent         | and target | spaces.     | This | allows         | us to | efficiently |
| --- | ------------------- | --- | ------- | -------------- | ---------- | ----------- | ---- | -------------- | ----- | ----------- |
|     | generate            | QoI | samples | and circumvent |            | complicated |      | or evenunknown |       | forward     |
∗
Authortowhomanycorrespondenceshouldbeaddressed.
OriginalContentfromthisworkmaybeusedunderthetermsoftheCreativeCommonsAttribution
4.0licence.Anyfurtherdistributionofthisworkmustmaintainattributiontotheauthor(s)andthe
titleofthework,journalcitationandDOI.
| ©2024TheAuthor(s).PublishedbyIOPPublishingLtd |     |     |     |     |     |     |     |     |     | 1   |
| --------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

InverseProblems40(2024)075010 BMAfkhametal
modelsandpredictionoperators.Numericalresultsfrommedicaltomography
reconstructionandnonlinearhydraulictomographydemonstratethepotential
andbroadapplicabilityoftheapproach.
Keywords: deeplearning,regularization,encoder-decodernetworks,
uncertaintyquantification,quantityofinterest,hyperparameterselection
1. Introduction
Inverseproblemsariseinmanyscientificapplications,andtherehasbeenasignificantamount
ofresearchonthedevelopmentoftheoryandcomputationalmethodsforsolvinginverseprob-
lems.However,solvinganinverseproblemisoftenjustonestepinamulti-stepprocess,where
thesolutionoftheinverseproblemisatoolthatisusedforsomeendgoal(e.g.predictionsthat
areusedforoptimaldesignorcontrol).Standardapproachesforgoal-orientedinverseprob-
lemsfirstseekasolutiontotheinverseproblemand,informedbythissolution,subsequently
computequantitiesofinterest(QoI).Whileinsomecases,estimationoftheseQoIistheend
goal, there are many scenarios where uncertainties for the QoI provide critical information,
e.g. for further decision-making. In this work, we are interested in combining goal-oriented
inverseproblemswithuncertaintyquantificationfortheQoI.Inparticular,weprovideaneffi-
cientend-to-endcomputationalapproachthatcanbeusedtodirectlyestimatetheQoIandtheir
uncertainties.
Consideragoal-orientedinverseproblemoftheform
b=F(y)+e,
(1)
x=G(y),
whereb
2Rm
containstheobservations,y
2Rn
containsunknowntrueparameters(e.g.the
trueimageorstateparameters),F:Rn!Rmistheparametertoobservablemap,ande 2Rm
representsadditivenoise.Inclassicalinverseproblems,thegoalistocomputeapproximations
oftheunknownsiny,givenobservationsbandknowledgeoftheforwardoperatorF[1].Here,
weareinterestedingoal-orientedinverseproblems(1)whereweaimtoestimatesomeQoIin
x
2RqthatmaybedeterminedbyapredictionoperatorG:Rn!Rq,mappingtheunknown
yontox.
Somemotivatingexamplesofgoal-orientedinverseproblemsincludecarbonsequestration
[2],modelingtransportofacontaminantinanurbanenvironment[3],anddetectingtheloca-
tionsofdiscontinuitiesinreconstructedCTimages[4,5].Inmanyapplications,theprediction
operatormaybesimplytakingamaximum,minimum,average,orsomecombinationofthe
unknownparametersiny[2,3,6,7].However,QoIsmayalsoberelatedtoybymorecom-
plexmappingswherethepredictionoperatormaynotbewell-definedormayrelyonexpert
opinion(e.g.manualclassificationorsegmentationofimages).Regardless,theQoItypically
(cid:28)
representssomelowdimensionalpropertyoftheunknowny,i.e.q n.
Goal-oriented inverse problems suffer from the same obstacles as classical inverse prob-
lems such as ill-posedness and large parameter dimensions. Further challenges arise when
considering UQ for the QoI due to the additional prediction operator G. Recent works on
goal-oriented inverse problems consider modifications of the inversion process or the data
acquisitionprocesstotakeintoaccounttheoutputQoI.Forexample,ingoal-orientedinfer-
ence,endgoals(i.e.outputQoI)areincorporatedintotheinferenceprocesstherebyleadingto
efficient inference-for-prediction algorithms [2, 8]. These approaches rely on estimating the
uncertainty of some predictive QoI based on the solution of an inverse problem. However,
themaindifferenceisthattheseapproachestargetthemostrelevantparametersforprediction
2

InverseProblems40(2024)075010 BMAfkhametal
(i.e.modifyingtheinferenceprocesstoaccountforoutputquantitiesofinterest),andweare
interested in estimating uncertainties of the QoI as the end goal. Goal-oriented approaches
have also been considered in the context of optimal approximations [7] and optimal design
ofexperiments[3].TheseapproachesusetheoutputQoI,whichareoftenlinearmappingsof
the unknowns, to inform dimensionality reduction techniques and experimental design (e.g.
optimalplacementofsensors)respectively.
Overview of contributions. In this work, we provide a novel computational framework for
direct(cid:8)lyestima(cid:9)tingtheQoIandtheiruncertainties,givenobservations.Weassumethatsample
pairs (bj,xj) J ofobservationsandQoIarereadilyavailableanduseasupervisedlearning
j=1
approachtotrainavariationalencoder-decoder(VED)networktoapproximatethemapping
fromobservationsbtoQoIx.Thisapproachconfersseveraladvantages:
(cid:15)
Webypassthecomputationallychallenginginversionprocessofestimatingybyestablishing
anend-to-endframeworkthatmapstheobservationsbdirectlytotheQoIx.Althoughone
couldconsideratwo-stepapproachwhereanetworkisusedtoapproximatetheinversion
processfrombtoy[9],followedbytheQoIcomputation,therearesignificantchallenges
duetothepotentiallylargenumberofunknownsiny.Dimensionreductiontechniqueshave
been considered, e.g. to train a deep neural network (DNN) to approximate the mapping
from observation data to desired (e.g. regularization) parameters [10, 11]; however, these
approachesdonotallowforUQoftheQoI.
(cid:15)
ByleveragingVEDnetworks,wecanperformefficientUQoftheQoI.Morespecifically,
we use a VED network to create a mapping from the observation to some latent space,
enforce a predetermined distribution on the unobserved latent variables, and then create a
mappingfromthelatentspacetothetargetdatadistribution(e.g.theQoI).Thelatterhalf
oftheVEDdefinesageneratingfunctionthatmapsindependentandidenticallydistributed
(i.i.d.)samplesfromthelatentspacevariablestothetargetdistribution.Oncethenetwork
istrained,UQfortheQoIcanbeperformedveryefficientlyinanonlinephase,viaforward
propagationoftheobservationbthroughtheVED,wheretheoutputoftheVEDisasetof
samplesthatcanbeusedforthestatisticaldescriptionoftheQoIx.
(cid:15)
Onekeyadvantageofourapproachisthatitisdata-driven,inthattrainingdataareusedto
circumvent complicated or even unknown forward models and prediction operators. Most
goal-orientedapproachesuselinearpredictionoperatorsG.Ourapproachisnotrestricted
tolinearoperatorsanddoesnotrequireknowledgeofG(ortheforwardoperatorF).
An overview of the paper is as follows. In section 2 we provide a brief description of the
Bayesian formulation for goal-oriented inverse problems and describe some basics of VED
networks for readers unfamiliar with these machine learning techniques. Then in section 3,
we describe various details about using VED networks for UQ of the QoI for goal-oriented
inverse problems. Numerical experiments provided in section 4 illustrate the benefits of our
approachforvariousexampleapplicationsandgoal-orientedproblemsetups.Conclusionsare
providedinsection5.
2. Background
Recallthatforgoal-orientedinverseproblems(1),thestandardapproachistofirstestimatethe
unknownsiny,givenbandF,andsecondtocomputetheQoIxfromy.However,standard
approaches often do not reveal the uncertainties in this estimation. A popular approach that
3

| InverseProblems40(2024)075010 |     |     |     |     |     |     | BMAfkhametal |     |
| ----------------------------- | --- | --- | --- | --- | --- | --- | ------------ | --- |
enablesquantificationofuncertainties(ony,x,orboth)istoprovideaprobabilisticformula-
tionfor(1).Thatis,inordertoprovideinformationabouttheaccuracyoruncertaintiesofthe
estimate,wearemotivatedtoconsiderinverseproblemsintheframeworkofBayesianstatist-
ics.Insection2.1,wereviewtheBayesianformulationofaninverseproblemwithparticular
emphasisonpredictionforthegoal-orientedproblem.Then,insection2.2wedescribetools
frommachinelearningandtheirusewithintheinverseproblemscommunity.Inparticular,we
describeVEDnetworksthatwillbeusedinsection3.
2.1. Bayesianinverseproblem
Inthissection,wedescribeastatisticalapproachtosolvinginverseproblems.Thisapproach
enablesustoincludeuncertainties,e.g.inmeasurement,intoourmodel.Inaddition,thestatist-
icalapproachprovidesanaturalmethodforincorporatingourpriorknowledgeoftheparamet-
ers.Contrarytodeterministicinverseproblemswherethegoalistocomputeapointestimate,
the solution of a Bayesian inverse problem is a random variable and thus has a distribution
[12].Morespecifically,inthestatisticalframework,allunknownvaluesaremodeledasran-
domvariables.LetB,X,Y,andE
berandomvectorsrepresentingtheobservationaldata,the
QoI, the unknown state, and additive noise, respectively. Then, the Bayesian interpretation
of(1)isgivenby
B=F(Y)+E,
(2)
X=G(Y).
(3)
NotethatsinceY andEareunknown,werepresenttheiruncertaintieswithaprobabilitydis-
tributionconstructedfrompriorknowledge.Inthefollowing,assumingforsimplicityofillus-
trationthatalldensitiesexist,thesolutiontotheinverseproblem(2)isgivenbytheposterior
densityfunction,conditionedontheobservationsb,i.e.
|     |        | j b)/π |      | j      |            |     |     |     |
| --- | ------ | ------ | ---- | ------ | ---------- | --- | --- | --- |
|     | π post | (y     | like | (b y)π | prior (y). |     |     | (4) |
Since we are interested only in the distribution of the QoI X rather than those of the state
parametersY themselves,theposteriordistributionispropagatedthroughtotheQoIX,i.e.
|     | j   | B=G(Y | j B). |     |     |     |     |     |
| --- | --- | ----- | ----- | --- | --- | --- | --- | --- |
|     | X   |       |       |     |     |     |     | (5) |
In the context of goal-oriented inference problems, this is often referred to as the posterior
predictive[2].Thepredictionisarandomvariableand,hence,ischaracterizedbyadistribu-
tion.Wedenoteitsdensitybyπ (x j b).Givenapriorandsomeobservation,samplesfrom
pred
j
theposteriorY Bcanbepassedthroughthepredictionprocess,andtheresultingsamplescan
beusedtodescribetheposteriorpredictiveandprovideuncertaintiesfortheQoI.
Inthespecialcasewheretheparameter-to-observablemapislinearF(y)=Ay,thenoise
|     |     |     |     | (cid:24)N(0,Γ |     | (cid:24)N(¯y,Γ |     |     |
| --- | --- | --- | --- | ------------- | --- | -------------- | --- | --- |
E and the prior Y are Gaussian, i.e. E ) and Y ) with Γ and Γ
|     |     |     |     |     | noise |     | y noise | y   |
| --- | --- | --- | --- | --- | ----- | --- | ------- | --- |
symmetricandpositivedefinitecovariancematrices,theposterior(4)isalsoaGaussianand
|           | N(y     | ,Γ )where |         |     |      |         |         |     |
| --------- | ------- | --------- | ------- | --- | ---- | ------- | ------- | --- |
| isgivenby | post    | post      |         |     |      |         |         |     |
|           | (cid:0) |           | (cid:1) |     |      | (cid:0) | (cid:1) |     |
|           | ⊤       | −1        | −1 −1   |     |      | −1¯y+A  | ⊤ −1    |     |
| Γ         | = A Γ   | A+Γ       |         | and | y =Γ | Γ       | Γ b .   | (6) |
| post      |         | noise     | y       |     | post | post y  | noise   |     |
If,additionally,thepredictionoperatorislinear,i.e.G(y)=Pyforappropriatelysizedmatrix
P,thentheposteriorpredictive(5)isalsoaGaussianandisgivenby N(x ,Σ )where
pred pred
⊤
|     | x    | =Py  | and | Σ    | =PΓ P | .   |     | (7) |
| --- | ---- | ---- | --- | ---- | ----- | --- | --- | --- |
|     | pred | post |     | pred | post  |     |     |     |
4

InverseProblems40(2024)075010 BMAfkhametal
Inthelinearsetting,acomputationallyefficientinference-for-predictionmethodwasdescribed
in[2]thatexploitsunderlyingbalancedtruncationmodelreductionfordimensionreduction.
The posterior predictive was also used for the goal-oriented optimal design of experiments
in[3].
So far, we have described goal-oriented approaches, and for the special case described
above,efficienttoolshavebeendevelopedforexploringtheposteriorpredictive.Inthiswork,
weexploitVEDnetworksforUQoftheQoIforgoal-orientedinverseproblems,resultingin
adata-drivenapproachthatcanexploitrecentdevelopmentsinmachinelearning,isgeneral-
izable,andworksforcomplexandevenunknownpredictionoperators.
2.2. Learningfromdata
Machine learning has become an important tool in the inverse problems community. In this
section,weprovidesomebackgroundonneuralnetworksanddescribethetrainingprocess,
givensometrainingdata.Wedescribehowthesenetworksworkbystartingwithadescription
ofDNNs,thenencoder-decodernetworks,andfinallyVEDnetworks.
LetusbeginwiththeassumptionthatthereexistssometargetfunctionΦ¯ :Rm!Rq
that
mapsinputvectorb
2Rmtoatargetoutputvectorx 2Rq.Deepneuralnetworks(DNNs)are
amongthemanyclassicmachinelearningmodelingtools,usingaparameterizedandlayered
m(cid:8)apping(cid:9)
Φ:Rm(cid:2)Rp!Rn
to emulate the target function
Φ¯
[13]. Given input-target pairs
(bj,xj) J ,theaimofsupervisedlearningistotraintheneuralnetwork,i.e.computingnet-
j=1
workparametersθ,suchthatΦ(b;θ)(cid:25)Φ¯(b).Forthis,alossfunctiondeterminestheperform-
anceofanetworkbycomparingΦ(bj;θ)andxjforaparticularθ.Anoptimizationmethodis
usedtofindappropriatenetworkparametersθbyminimizingasuitablelossfunction.
DNNs have been used for solving inverse problems (e.g. for regularization parameter
selection[10,11]orforlearningregularizationfunctionals[14,15]).Furthermore,DNNshave
beenadoptedforlearningtheinversionprocess,i.e.themappingfromthedataspacebtothe
inversesolutiony[9].Suchapproachescouldbeextendedforthepredictionorestimationof
theQoI.
Encoder-decoder networks. DNNs can be implemented within an Encoder-Decoder (ED)
architecture.Suchnetworksconsistoftheconcatenationoftwonetworks(theencoderandthe
decoder).Theencodernetworkiscomprisedoflayersthatsuccessivelyreducethedimension
of the input vector. The output of the encoder is referred to as the latent vector z
2Rℓ
that
describes a representation of the input. Then, the decoder network increases the dimension
throughthenetworktomatchthetargetdimension.Morespecifically,thetwomainpartscan
bedefinedusingtransformations:
(cid:15) theencodernetworke:Rm(cid:2)Rpe !Rℓwithnetworkparametersθe2Rpe
mapsaninputb
tothelatentvariablesz,
z=e(b;θe), (8)
(cid:15) thedecodernetworkd:Rℓ(cid:2)Rpd !Rq withnetworkparametersθd2Rpd
mapsthelatent
variablestotheoutputx,
(cid:16) (cid:17)
x=d z;θd . (9)
TheentireEDnetworkthentakestheformΦ (b;θe,θd):=d(e(b;θe);θd).Seefigure1for
ed
avisualrepresentationofanEDnetwork.
5

InverseProblems40(2024)075010 BMAfkhametal
| Figure 1. Encoder-decoder | network mapping | input vector | b to output vector | x. The |
| ------------------------- | --------------- | ------------ | ------------------ | ------ |
encodermapstheinputvectorbtothelatentvariableszandthedecodermapsthelatent
variablestotheoutputx.
AnalogoustoDNNs,theaimistofindparametersθeandθdthatminimizesomelossfunc-
tion.Acommonapproachistoseeknetworkparametersθe,θdtominimizethemeansquared
error,i.e.
| XJ (cid:13) | (cid:16) (cid:17)(cid:13) |     |     |     |
| ----------- | ------------------------- | --- | --- | --- |
(cid:13) (cid:13)2
| (cid:13)xj(cid:0)Φ | bj;θe,θd (cid:13) . |     |     |      |
| ------------------ | ------------------- | --- | --- | ---- |
| min                | ed                  |     |     | (10) |
| θe,θd              | 2                   |     |     |      |
j=1
A commonly-used ED network is the autoencoder, which aims to map an input b onto
itself,i.e.Φ (b;θe,θd)(cid:25)
| ed  | b.Theencoderrepresentstheinputinalowerdimensionalspace |     |     |     |
| --- | ------------------------------------------------------ | --- | --- | --- |
whilethedecoderattemptstoreconstructtheinputfromthelowdimensionalrepresentation
z. The flow of data through a low-dimensional latent space forces the autoencoder to find a
low-dimensional representation for a set of data, by which insignificant data is eliminated.
Hence, such networks are classically used in dimensionality and noise reduction, and data
compressionapplications,seee.g.[16–19].
Variational encoder-decoder (VED) networks. Standard ED networks do not have gener-
ativecapability,meaningarandomsamplefromthelatentspacezj2Rℓ maynotnecessarily
d(zj;θd).
generate a meaningful target sample Variational encoder-decoder (VED) networks
addressthisissuebyenforcingapredeterminedstructure/distributiononthelatentvariables.
Thisisparticularlyrelevantinthecontextofvariationalautoencoders(VAEs),wherethegoal
istohavetheoutputmatchtheinput.Here,bysamplingfromthepredeterminedlatentdistri-
bution,thedecoderdprovidesageneratingfunctionthatcanbeusedtosimulateorgenerate
newdatawithdesiredfeatures[20].
InaVEDnetwork,theinputbispassedthroughanencodere(b;θe)thatdependsonpara-
metersθe.ThisissimilartotheEDnetworkswherewereducethedimensionsoftheinput.
However,theoutputoftheencoderisameanvectorµe2Rℓ
andavectorofstandarddevi-
ationsσe2Rℓ.Forsimplicity,weassumethatµe andσe defineaGaussiandistributionfor
thelatentvectorz,i.e.
| (cid:16)               | (cid:17) |     |     |      |
| ---------------------- | -------- | --- | --- | ---- |
| (cid:24)N µe,diag(σe)2 | .        |     |     |      |
| Z                      |          |     |     | (11) |
Then a sample z is fed to the decoder d(z;θd) that depends on parameters θd. Notice that
contrary to the ED network, the latent vector z is not the output of the encoder but rather a
samplefromthelatentdistribution.Seefigure2foravisualrepresentationofaVEDnetwork.
6

InverseProblems40(2024)075010 BMAfkhametal
Variationalencoder-decodernetworkmappinginputvectorbtotargetvector
Figure2.
x.Theencodermapstheinputvectorbtothelatentdistributiondefinedbymeanµeand
standarddeviationsσe.Thelatentvariableszareobtainedbysamplingfromthelatent
distribution,andthedecodermapsthelatentvariablestothetargetx.
TrainingaVEDnetworkrequiresdeterminingnetworkparametersθeandθdthatminimize
some objective or loss. However, contrary to DNNs and EDs, for VEDs there are two main
componentstoconsider.First,wewishtoreconstructanoutputmatchingatargetbyminim-
izingatrainingloss,e.g.forasample(bj,xj)
|     | (cid:16) | (cid:17)           | (cid:13) | (cid:16) (cid:17)(cid:13) |           |     |     |      |
| --- | -------- | ------------------ | -------- | ------------------------- | --------- | --- | --- | ---- |
|     |          |                    | (cid:13) |                           | (cid:13)2 |     |     |      |
| Dj  | θe,θd    | =(cid:13)xj(cid:0) | d        | z; θd                     | (cid:13)  |     |     | (12) |
train
2
where (cid:20) (cid:21)
|     | (cid:16) |     | (cid:17) |     |     | (cid:0) (cid:1) |     |     |
| --- | -------- | --- | -------- | --- | --- | --------------- | --- | --- |
µe
| (cid:24)N | µe,diag(σe)2 |     |     |      | =e  | bj;θe . |     |      |
| --------- | ------------ | --- | --- | ---- | --- | ------- | --- | ---- |
| Z         |              |     |     | with |     |         |     | (13) |
σe
Second,weaimtodrivethelatentspacedistributiontowardtheisotropicGaussian(standard
Gaussian with zero mean and unit variance), which can be obtained by minimizing a simil-
aritylossbetweendistributions.Forexample,wecandefinethesimilaritylossfortheVED
networkas
|     |        | (cid:16) | (cid:16)       |     | (cid:17)  | (cid:17) |     |      |
| --- | ------ | -------- | -------------- | --- | --------- | -------- | --- | ---- |
| D j | (θe)=D |          | N µe,diag(σe)2 |     | jj N(0,Iℓ |          |     |      |
|     |        |          |                |     |           | ) ,      |     | (14) |
| s   | im     | kl       |                |     |           |          |     |      |
D
where is the Kullback–Leibler (KL) divergence or KL loss [21], and the objective is to
kl
findencoderanddecoderparametersθeandθdthatminimizethetotalloss[20],
| XJ  | (cid:16) | (cid:17) |       | (cid:16) | (cid:17) | (cid:16) (cid:17) |       |      |
| --- | -------- | -------- | ----- | -------- | -------- | ----------------- | ----- | ---- |
|     | Lj θe,θd |          |       | Lj θe,θd | =Dj      | θe,θd +Dj         | (θe). |      |
|     |          |          | where |          |          |                   |       | (15) |
|     |          |          |       |          |          | train             | sim   |      |
j=1
Variational autoencoders are special cases of VED networks, and they have been used
in various contexts for solving inverse problems, especially in imaging [22–24]. Variational
autoencoders were also used in the context of uncertainty quantification in [25], where they
were used to learn the parameter to observable map as well as the inverse problem solver.
However,sincetheinputandoutputdimensionsmustbethesameforvariationalautoencoders
andadversarialautoencoders,theseapproachesaretoorestrictivetobeconsideredforgoal-
orientedinverseproblems.
Anotherclassofmethodsthatcombinelearningfromdatawithcomputationalinverseprob-
lemsissimulationbasedinference[26].Intheseapproaches,neuralnetworks,whichpredict
7

InverseProblems40(2024)075010 BMAfkhametal
Figure3. Graphicalmodelrepresentingtheconnectionbetweentheobservationb,the
latentvariableszandtheQoIx.
unknown parameters, are trained from a collection of simulated data. To incorporate uncer-
tainties, deterministic neural networks are augmented with additional stochastic layers, e.g.
see[27–29].Althoughthesemethodsshowimpressiveperformanceininferringmodelpara-
meters,theirevaluationofthepredictiveaspectsoftheseparameters,e.g.theQoI,islacking.
Thisisparticularlyconcerningforgoal-orientedinverseproblems,wheretheinversemapmay
beseverelyill-conditioned.
3. Variationalencoder-decoder(VED)networksforUQoftheQoI
Inthissection,wedescribeanapproachthatbuildsadistributionontheQoIusingagenerative
algorithm,whichcanbeusedtoapproximatetheposteriorpredictive(5),wherethedistribu-
tions and mappings are encoded in the training data and its corresponding trained network.
We establish a relationship between random variables B and X. The maps in this graph are
approximatedusingaVEDnetwork.Insection3.1,wearguehowtherelationbetweenBand
X results in a loss function similar to the one expressed in (15). We describe how training
datacanbeusedtoestimatenetworkparameters.OncetheVEDistrainedandwehaveanew
observation,wedescribeinsection3.2asamplingapproachtoperformUQfortheQoI.
RecallthatthedensityfunctionfortheQoIπ(x)is,ingeneral,unknown.Weaimtoapprox-
imate this distribution, as well as the density of the posterior predictive π (x j b). In this
pred
approach,weassumethereexistsalatentvariablewithaconvenientdensityfunction,e.g.a
Gaussian density function, and consider a map ¯ d:Rℓ!Rq such that x=¯ d(z). The benefit
ofsuchamap[30]isthatitreducesthetaskofexploringanunknownandcomplexdensity
function,e.g.π(x),toexploringacomputationallyconvenientdensityfunction.However,the
complexityofπ(x)isstillencodedinthenonlinearmap ¯ d.
Wenowrelateπ(z)totheobservationdensityπ(b)byintroducinganothermap¯e:Rm!
Rℓ, such that z=¯e(b). Note that, in this case, the density function π(b) is unknown. The
compositemap
¯
d
(cid:14)¯eestablishesaconnectionbetweenBandX.Werepresenttheconnection
betweentherandomvariablesB,Z,andXinthegraphicalmodelinfigure3.
NowwecheckifthelatentvariableZintroducesabiasintheposteriorpredictive.Wefirst
constructanexpressionforthejointdistribution,
π(b,x)π(x,z)
π(b,x,z)= (16)
π(x)
since
π(b,x,z) π(b,x)
π(b j x,z)= and π(b j x)= . (17)
π(x,z) π(x)
Nowweevaluatethebiasintheposteriorpredictiveinthepresenceofthelatentvariablez
π(x,b,z) π(b,x)π(x,z)
π(x j b,z)= = , (18)
π(b,z) π(x)π(b,z)
8

| InverseProblems40(2024)075010 |          |                                                               |     | BMAfkhametal |     |
| ----------------------------- | -------- | ------------------------------------------------------------- | --- | ------------ | --- |
|                               | Figure4. | Variationalencoder-decodernetworkmappingforUQoftheQoIforgoal- |     |              |     |
orientedinverseproblems.Theencodermapstheinputvectorbtothelatentdistribution
definedbymeanµeandstandarddeviationsσe.Thelatentvariableszareobtainedby
samplingfromthelatentdistribution,andthedecodermapsthelatentvariablestothe
targetdistributiondefinedbymeanµdandstandarddeviationsσd.SamplesoftheQoI
xareobtainedfromthetargetdistribution.
whereweused(16)inthelastequality.Multiplyingboththenumeratorandthedenominator
withπ(b)yields
j
|     |             | π(b) π(x,z)π(b,x) |      | π(z x)        |      |
| --- | ----------- | ----------------- | ---- | ------------- | ---- |
|     | π(x j b,z)= |                   | =    | π (x j b).    | (19) |
|     |             | π(b,z) π(x)       | π(b) | π(z j b) pred |      |
Hereweusedthedefinitionofaconditionaldistribution.Notethattheright-handsidecontains
the posterior predictive π (x j b), and the ratio π(z j x)/π(z j b) does not equal to one for
pred
|             | ¯                        |       | ¯                          |     |     |
| ----------- | ------------------------ | ----- | -------------------------- | --- | --- |
| generalmaps | dand¯e.However,werequire |       | dand¯etosatisfytherelation |     |     |
|             | π(z j x)=π(z             | j b). |                            |     |     |
(20)
Inthiscase,theratioin(19)isone,andπ(x j b,z)coincideswiththeposteriorpredictive.
3.1. LearningVEDmaps
¯
In what follows, we discuss how to use training data to approximate maps ¯e and d using
VEDs. Assume that training data, f(bj,xj)gJ , containing observation and QoI pairs are
j=1
provided. Let e:Rm(cid:2)Rpe !R2ℓ and d:Rℓ(cid:2)Rpd !R2q be an encoder and a decoder net-
work,respectively.
In figure 4, we provide a visual representation of the VED network used for UQ of the
QoI.ThemaindistinctionfromtheVEDnetworkinfigure2isthat,inadditiontoenforcing
adistributiononthelatentvariables,weassumeadistributiononthetargetspacesothatwe
canperformUQoftheQoI.
Ideally,wewouldliketoobtaintheequalityin(20)withalearnedencodereanddecoder
d. Hence, we aim to learn the parameterized encoder and decoder to minimize the distance
betweenbothdistributionsπe(z j b)andπd(z j x)in(20).Werelax(20)toobtaintheminim-
izationproblem
|     |        | (cid:0)         | (cid:1) |     |      |
| --- | ------ | --------------- | ------- | --- | ---- |
|     | D      | πe(z j b)jjπd(z | j x) .  |     |      |
|     | min kl |                 |         |     | (21) |
θe,θd
Here,πe isafamilyofdistributionsthattheencoderedefinesonthelatentspace.Similarly,
πd is a family of posterior distributions that are defined on the latent space. Therefore, the
minimization problem (21) looks for the best approximation to (20) within these families.
9

InverseProblems40(2024)075010 BMAfkhametal
Thisapproachisreferredtoasvariationalinference[13].Thesuperscriptonadensityfunction
indicatesthefamilytowhichthedensityfunctionbelongs.
Wenowexpand(21)toobtain
ˆ (cid:18) (cid:19)
(cid:0) (cid:1) πe(z j b)
D πe(z j b)jjπd(z j x) = πe(z j b)log dz
kl
ˆRℓ (cid:18)
πd(z j x)
(cid:19)
πe(z j b)π(x)
= πe(z j b)log dz
Rℓ ˆ
πd(z,x)
ˆ (cid:18) (cid:19)
πe(z j b)
=log(π(x)) πe(z j b) dz+ πe(z j b)log dz
Rℓ (cid:16) (cid:17) Rℓ
πd(z,x)
=log(π(x))(cid:0)L θe,θd . (22)
Here we used the definition of a conditional density in the second line, and the logarithm
productruleinthethirdline.Moreover,
L(θe,θd)iscalledtheevidencelowerbound(ELBO)
[13]andisdefinedas
(cid:16) (cid:17) ˆ (cid:18) (cid:19)
πd(z,x)
L θe,θd = πe(z j b) log dz. (23)
Rℓ
πe(z j b)
Note that this is a lower bound on log(π(x)) since the KL divergence is non-negative.
Following [20, 31], we want to differentiate and optimize the lower bound
L(θe,θd),
thus
leadingto
(cid:16) (cid:17)
max L θe,θd . (24)
θe,θd
WenowapplyBayes’theoremto(23)toobtain
(cid:16) (cid:17) ˆ (cid:18) (cid:19)
πd(z,x)
L θe,θd = πe(z j b)log dz
ˆRℓ (cid:18)
πe(z j b)
(cid:19)
πd(x j z)π(z)
= πe(z j b)log dz
ˆRℓ πe(z j b) ˆ (cid:18) (cid:19) (25)
(cid:0) (cid:1)
π(z)
= πe(z j b)log πd(x j z) dz+ πe(z j b)log dz
Rℓ (cid:0) (cid:1) Rℓ
πe(z j b)
=E πe(z|b)log πd(x j z) (cid:0)D
kl
(πe(z j b)jjπ(z)).
Thefirsttermintheright-hand-sideof(25)isinterpretedascomputinganexpectationwith
respecttothedensityfunctionπe(z j b).NotethattheKLdivergencein(21)iswithrespectto
theposteriordensityπd(z j x)whiletheonein(25)iswithrespecttothepriordensityπ(z).
Similarderivations,inthecontextofVAEs,canbefoundin[31–33]andreferencestherein.
Computing the ELBO, as expressed in (25), still poses challenges, e.g. density functions
πe(z j b)andπd(z j x)areintractablefornonlinearmapseandd.Weconsiderthefollowing
approximationstosimplifythecomputationoftheELBO.
(a) Thepriordensityπ(z)isastandardnormaldensity,i.e.followingthedistribution N(0,I),
withItheidentitymatrixofsizeℓ.
(b) Weassumethatπe(z j b)isaproductofindependentGaussiandensities,i.e.
(cid:16) (cid:17)
πe(z j b)= 1 exp (cid:0)1k De(b) −1(z (cid:0)µe(b))k2 , (26)
(2π)ℓ/2j De(b)j 2 2
whereDe(b)=diag(σe(b))isadiagonalmatrixand j(cid:1)j denotesthedeterminant.
10

| InverseProblems40(2024)075010 |     |     |     |     |     |     |     | BMAfkhametal |     |
| ----------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------ | --- |
j
(c) Weassumethatπd(x z)isaproductofindependentGaussiandensitiesoftheform
|     |     |      |          |        |     | (cid:16)        | (cid:0)        | (cid:1) (cid:17) |      |
| --- | --- | ---- | -------- | ------ | --- | --------------- | -------------- | ---------------- | ---- |
|     |     |      |          | 1      |     |                 | −1             |                  |      |
|     |     | πd(x | j z)=    |        | exp | (cid:0)1k Dd(z) | x (cid:0)µd(z) | k2 ,             | (27) |
|     |     |      | (2π)q/2j |        |     |                 |                | 2                |      |
|     |     |      |          | Dd(z)j |     | 2               |                |                  |      |
whereDd(z)=diag(σd(z)).
Combiningapproximations(a)and(b),theKLdivergencein(25)canbewrittenas
|     |     |     | (cid:16) |     |     |     | n   | o(cid:17) |     |
| --- | --- | --- | -------- | --- | --- | --- | --- | --------- | --- |
⊤
D (πe(z j b)jjπ(z))= 1 (cid:0) log j De(b)2j(cid:0)ℓ+µe(b) µe(b)+trace De(b)2 . (28)
| kl  |     |     | 2   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Then,withapproximation(c),theELBOsimplifiesto
| (cid:16) | (cid:17) | (cid:16) |     |     |     |     |         | (cid:17) |     |
| -------- | -------- | -------- | --- | --- | --- | --- | ------- | -------- | --- |
|          |          |          |     |     |     |     | (cid:0) | (cid:1)  |     |
−1
| L   | θe,θd | =E z|b) (cid:0)q | log(2π)(cid:0)          | log j | Dd(z)j(cid:0)1 | k Dd(z)     | x (cid:0)µd( | z ) k2   |      |
| --- | ----- | ---------------- | ----------------------- | ----- | -------------- | ----------- | ------------ | -------- | ---- |
|     |       | πe(              | 2                       |       |                | 2           |              | 2        |      |
|     |       | (cid:16)         |                         |       |                |             | n o          | (cid:17) | (29) |
|     |       | (cid:0)1 (cid:0) | j De(b)2j(cid:0)ℓ+µe(b) |       | ⊤              | µe(b)+trace | De(b)2       | .        |      |
log
2
Notethatthisisforonesample,sotheoverallgoalis
|     |     | XJ  | (cid:16) | (cid:17) |     |     |     |     |      |
| --- | --- | --- | -------- | -------- | --- | --- | --- | --- | ---- |
|     |     |     | Lj θe,θd |          |     |     |     |     |      |
|     |     | max |          |          |     |     |     |     | (30) |
θe,θd
j=1
Lj(θe,θd)isdefined(29)for(bj,xj).AstandardoptimizationalgorithmsuchasADAM
where
canbeusedtosolve(30).Seealgorithm1forageneraloutline.
Algorithm1.LearningVEDnetworks.
1:input{(bj,xj)}J
,initializeencoderewithθe,initializedecoderdwithθd
j=1
2:fork=1,2,...(optimizationsteps)do
3: Getminibatch
4: forjintheminibatch(loopoverelementsinminibatch)do
5: Forwardpropagateencoder[µe,σe]=e(bj;θe)
6: GenerateLsamplesfromthelatentspacezl∼N(µe,diag(σe)2)
forl=1,...,L(loopoversamplesfromlatentspace)do
7:
Evaluatedecoder[µd,σd]=d(zl;θd)
8:
l l
9: endfor
10: ComputelossLjandgradient∇Lj
11: endfor
Updateθeandθd
12:
13:endfor
14:outputθeandθd
WeremarkthatinpracticethelossfunctionoftheVEDnetworkmustbeoptimizedupto
atoleranceη>0.Theinterpretationofη,whenthelossfunctionisoptimizedwithrespectto
the ℓ2-norm, is that the output of the VED, i.e. x, has a Gaussian distribution of variance η,
i.e.Dd(z)=ηIin(29).Thetoleranceisahyperparameterofthemodelandcanbeinferredin
thelearningprocess.Inthecasewhereη
isconstantandknown,theobjectivefunction(29)
reducesto
|     | (cid:16) |     | (cid:17) | (cid:16) |     |     |     | n   | o(cid:17) |
| --- | -------- | --- | -------- | -------- | --- | --- | --- | --- | --------- |
⊤
E (cid:0) 1 k x (cid:0)µd(z)k2 (cid:0) 1 (cid:0) log j De(b)2j(cid:0)ℓ+µe(b) µe(b)+trace De(b)2 .
| πe(z|b) |     | 2η 2 | 2   |     |     |     |     |     |     |
| ------- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
2
(31)
Agoodestimateforηcansignificantlyreducethecomplexityofoptimization.
11

| InverseProblems40(2024)075010 |     |     |     |     | BMAfkhametal |     |
| ----------------------------- | --- | --- | --- | --- | ------------ | --- |
3.2. QuantifyinguncertaintiesintheQoI
Inthissection,wediscusshowtoestimateandperformUQonQoIxforatrainedVEDnet-
work,givenanunobservedvectorb.Inthecontextofgoal-orientedinverseproblems,acom-
monapproachtoestimatetheQoIistousepointestimates,e.g.themeanorthemaximumof
theposteriorpredictive.However,toquantifyuncertaintiesforgoal-orientedinverseproblems
onemayneedtocomputethehighercentralmomentsoftheposteriorpredictive,whichinthis
caseiscomputationallyprohibitive.Hence,wefirstrelatetheoutputsofthetrainedVEDwith
theposteriorpredictive,describehowtosamplefromtheposterior,andthenutilizegenerated
samplestoestimateuncertaintiesfortheQoI.
Thefollowingresultrelatestheposterior-predictivewiththeoutputoftheVEDnetwork.
LetB,Z,andXdenoterandomvariableswithcorrespondingprobabilitydensitiesπ(b),π(z),
andπ(x).TheposteriorpredictiveisrelatedtotheoutputoftheVEDaccordingto
|     | π (x j | b)=E | π(x j z,b). |     |     | (32) |
| --- | ------ | ---- | ----------- | --- | --- | ---- |
|     | pred   | z|b  |             |     |     |      |
Toseethis,noticethat
|            | ˆ     |          | ˆ             |           |             |      |
| ---------- | ----- | -------- | ------------- | --------- | ----------- | ---- |
| π (x j b)= | π(x,z | j b) dz= | π(x j b,z)π(z | j b) dz=E | π(x j z,b). |      |
| pred       |       |          |               |           | z|b         | (33) |
|            | Rℓ    |          | Rℓ            |           |             |      |
Here,weusedthedefinitionofmarginalizationinthefirstequalityandtheconditionalprob-
|     |     |     | E   | π(x j z,b) |     |     |
| --- | --- | --- | --- | ---------- | --- | --- |
ability in the second equality. We refer to z|b as the VED posterior predictive
distribution.
Inthefollowing,weassumethatZparameterizesXsuchthatXandZareindistinguishable
toB,i.e.
|     | π(b j x,z)=π(b | j   | z)=π(b j x). |     |     |     |
| --- | -------------- | --- | ------------ | --- | --- | --- |
(34)
In other words, the parameterization of the prior distribution does not affect the data gener-
ationprocess.Toelaborateonthisassumption,welookat(34)intermsofparameterization
ofthe priorin theBayesian settingand use Z toparameterize X.It isnatural toassume that
parameterizationofXisindependentofthedatagenerationprocess,i.e.π(b j x,z)=π(b j x).
Furthermore,weassumethattheparameterizationofXisexact.Onewaytoachievethisisto
assumethatthereisamappingd:z 7! xsuchthatπ(x j z)=δ (x),theDirac’sdeltafunc-
d(z)
tion.Thisyields
|     |             |       | j        | j   |     |      |
| --- | ----------- | ----- | -------- | --- | --- | ---- |
|     |             | π(b,x | z) π(b,x | z)  |     |      |
|     | π(b j x,z)= |       | =        | .   |     | (35) |
|     |             | π(x   | j z) δ   | (x) |     |      |
d(z)
Notice that the right-hand-side only exists, as a distribution, when x=d(z), yielding π(b j
j
x,z)=π(b z).Notethattheseconditionsarenecessaryforanunbiasedposteriorpredictive.
Usingtheadditionalassumptionπ(b j z)=π(b j x,z),wecanfurthersimplify(33).Letus
firstreformulatethejointdistributionπ(x,z,b)as
π(b,z)
π(x,z,b)=π(b j x,z)π(x,z)=π(b j z)π(x,z)= π(x,z)=π(b,z)π(x j z). (36)
π(z)
Here,weusedtheadditionalassumptioninthesecondequality.Nowwehave
|     |           | π(x,z,b) | π(b,z)π(x | j z) |     |      |
| --- | --------- | -------- | --------- | ---- | --- | ---- |
|     | j         |          |           |      | j   |      |
|     | π(x b,z)= |          | =         | =π(x | z). | (37) |
|     |           | π(z,b)   | π(b,z)    |      |     |      |
Thissimplifies(33)to
|     | π (x j | b)=E | π(x j z). |     |     | (38) |
| --- | ------ | ---- | --------- | --- | --- | ---- |
|     | pred   | z|b  |           |     |     |      |
12

InverseProblems40(2024)075010 BMAfkhametal
Theexpectationintheright-handsideof(32)and(38)iswithrespecttoz.Therefore,the
VED-posteriorisaprobabilitydistributionwithrespecttox.
NowwediscusshowtogeneratesamplesfromtheVEDposterior-predictiveandperform
UQ, using the VED network. Suppose that an observation vector b is provided. We then
formtherandomvariableZ
j
B.NotethatthishasaGaussiandistribution
N(µe,diag(σe)2).
We generate samples
f zlg
l=1,...,L from this distribution. For each of these samples from the
latent space, we evaluate the decoder d(zl;θd), and sample from the Gaussian distribution
(cid:0) (cid:1)
xk(cid:24)N(µd,diag σd 2)fork=1,...,K.ThetargethasN =L (cid:1) Ksamplesfromthepos-
l l l sample
teriorpredictive.WesummarizesamplingoftheQoIusingaVEDnetworkinalgorithm2.
Algorithm2.SamplingoftheQoI
1:inputb,encoderethatdependsonparametersθe,decoderdthatdependsonparametersθd
2:Evaluateencoder[µe,σe]=e(b;θe)
3:GenerateLsamplesfromthelatentspacezl∼N(µe,diag(σe)2)
4:forl=1,2,...,Ldo
5: Evaluatedecoder[µd,σd]=d(zl;θd)
l l (cid:0) (cid:1)
6: GenerateKsamplesxk∼N(µd,diag σd 2)
l l l
7:endfor
8:output{xk l } k=1,...K;l=1,...,L samplesfromVEDpredictiveposterior
Weprovidesomeremarksonalgorithm2.WemightrequirealargeamountofMonteCarlo
samples xk to accurately approximate the distribution of the QoI. However, these samples
l
can be obtained efficiently by simple forward propagation of the decoder, which can all be
performedinparallel.Furtherrecalltha(cid:0)tσd (cid:1)inalgorithm2representstheaccuracyoftheVED
networkandinmostapplicationsdiag σd 2=ηI.Therefore,wemaychooseK=1whenη
issmall.
4. Numericalresults
In this section, we consider two examples from inverse problems, where the aim is to per-
formUQforsomequantitiesofinterest.TheQoIisdifferentineachexample.Insection4.1,
the goal is to perform UQ on the regularization parameter required to compute tomography
reconstructions using total variation regularization. In section 4.2, we consider a hydraulic
tomography example, where the QoI represents expansion coefficients defining a piecewise
constant conductivity field. In both instances, we sample from the predictive posterior and
bypasstheintermediatereconstructions(i.e.thetomographyreconstructionandtheconduct-
ivityfieldreconstruction,respectively).
4.1. Experiment1:x-raycomputedtomography(CT)
X-rayCTisanimagingtechniquethatusesacombinationofx-rayexposureandcomputational
procedures to construct cross-sectional images of an object. When an object is exposed to
an x-ray,its material attenuates the radiation whereas the amount of attenuation depends on
the material’s properties. The interaction between the object and the x-ray can be modeled
as a line integral and is referred to as the Beer–Lambert law [34]. The transformation that
takes an object (an attenuation field) into its line integrals is mathematically modeled as a
lineartransformationandisreferredtoastheRadontransform[34].Thetransformedfunction
13

InverseProblems40(2024)075010 BMAfkhametal
is referred to as a sinogram. The CT reconstruction aims to infer the attenuation field from
its Radon transform, however, this inversion process is ill-posed, and stabilization through
regularizationisrequired.
Let y
2Rn
be a vectorized 2-dimensional discretized and unknown attenuation field and
let b 2Rm be the noisy sinogram. Consider the model given in (1), where F(y) denotes the
discreteRadontransformof y.Thecorrespondingvariationalinverseproblemcanbewritten
asadeterministicminimizationproblem
y(x) 2 argmin k F(y)(cid:0) b k2+x k Dy k , (39)
2 1
y
wherethefirsttermrepresentsthedatafidelityandthesecondtermistheregularizationterm.
Here we promote piecewise constant solutions in y by utilizing a 1-norm and a first-order
two-dimensional finite difference operator D [35, 36], representing a total variation regular-
izer. The balance between the two terms in this minimization problem is established by the
regularizationparameterx>0.
Theregularizationparameterisaprioriunknownandchoosinganappropriatexcanbea
challengingtask[37–41].Supposethatatrueattenuationfieldy isavailable,thenoneway
true
toselectxistosolveabileveloptimizationproblem
b x 2 argmin k y(x)(cid:0) y k2, where y(x) isgivenin(39). (40)
true 2
x
Theoptimizationproblemin(39)isregardedastheinnerminimizationproblemwithafixed
regularizationparameterx.Theminimizationproblemin(40)isreferredtoasthedesignprob-
lemwhichseekstheoptimalregularizationparameter.Thisbileveloptimizationproblem(40)
is,ingeneral,non-convexandnumericallychallengingtosolve.Itrequirestherepeatedeval-
uationofsubproblem(39),whichinturnusesnumericalsolversforcomputingy(x)tofindan
b b
optimalx.Hence,numericalsolversmayonlyproduceapproximationstox.Asfortheinner
optimizationproblem,weusethealternatingdirectionmethodofmultipliersandaBayesian
optimization method to solve the corresponding design problem [42]. In [10], it was shown
7!b
that DNNs can be trained to represent the mapping b x, but the framework did not allow
b
forUQ.Furthermore,itwasobservedthatuncertaintiesinxariseduetochallengesinoptim-
ization in (40) and numerical evaluation of its solution. Thus, it is possible that a numerical
solutionfor(40)isfarfromtheoptimalregularizationparameter.
7!b
Descriptionoftraining.Inthiswork,wetrainaVEDnetworktorepresentthemappingb x.
Hence,inadditiontoobtainingaVED-predictedregularizationparameter,wecanefficiently
drawsamplesfromtheVEDpredictiveposteriorandthesesamplesallowustoquantifythe
uncertainty in the predicted parameter. In this context, given y , the prediction operator G
true
correspondstosolvingthebi-levelminimization(40)tofindtheoptimalregularizationpara-
meter, i.e. b x=G(y ) is a numerically evaluated optimal regularization parameter. For the
true
training data, we generate J=24000 images yj
true
,j = n1,...,J as randomizedoShepp–Logan
J
phantoms[43,44].Thenthetrainingdataaregivenby, F(yj )+ej,G(yj ) .Forsim-
true true
j=1
plicity, we assume F(y)=Ay, where A is a matrix representing parallel beam tomography
(with181parallelraysover180equidistantangles).Thenoisysinogramisthengivenby
bj=Ayj +ej. (41)
true
Thenoisevectorejin(41)ischosentobewhitenoisewithavaryingnoiselevelthatisselected
e
u
j
n
s
if
a
o
ti
r
s
m
fy
ly
in
r
g
an
(cid:13) (cid:13)
d
e
o
j (cid:13) (cid:13)
m
/
b(cid:13)
(cid:13) (cid:13)
e
A
tw
y
e
j
en(cid:13)
(cid:13) (cid:13)
0.1
=
%
r/
a
1
n
0
d
0
5
.
%.Anoiselevelofr%correspondstoanoisevector
2 true 2
14

InverseProblems40(2024)075010 BMAfkhametal
Figure5. ArchitectureoftheVEDnetworkforthex-rayCTproblem,wherethegoalis
toperformUQontheregularizationparameter.Ontheleftistheencodernetworkthat
mapstheinputsinogramtothelatentspace(definedbymeanµeandstandarddeviations
σe).Ontherightisthedecodernetworkthatmapssamplesfromthelatentdistribution
totheoutputregularizationparameter(definedbymeanµd).
ThearchitectureoftheVEDnetworkisillustratedinfigure5.Theencodernetworkiscom-
prisedofconvolutionallayersandReLUlayers[45].Thedimensionofthelatentspaceisset
toℓ=128.Thedecodernetworkisafeed-forwardfully-connectedReLUnetworkwithone
hidden layer. This architecture is chosen to exploit local correlations in the intensities in a
sinogram,butotherarchitecturescanbeconsidered.Weobservethatothernetworkarchitec-
tures result in similar results (data not shown). The VED is trained by minimizing the cost
function(31),withη=0.1usingtheADAMoptimizationmethod[46].Theoptimizationpro-
cessisstoppedafter104 epochs.Thelearningrateisadjusteddynamicallyfromtheinterval
[5 (cid:1) 10 −2,10 −4].
Evaluation of VED. To test the performance and generalizability of the learned VED net-
work, we consider three datasets outside the training dataset. First, we consider an example
fromthetestdata.WegenerateasinogramfromarandomizedShepp-Loganphantomandadd
noise. The true image and sinogram are provided in figures 6(a) and (b) respectively. Using
the approach described in section 3.2, we generate 103 samples xj from the VED predictive
posterior. The distribution of these samples is provided in figure 6(c). Notice that the VED
predictedvaluesfortheregularizationparameterarewithintheinterval[0.2,0.7],withmany
predictedvaluesbeingclosetotheoptimalregularizationparameter b x=G(y ).Tovisualize
true
the corresponding uncertainties in the reconstructed images, for each of the samples of the
regularizationparameter,wesolve(39)togetareconstructiony(xj).Themeanreconstruction
image,animageofthepixel-wisevariances(ininvertedcolormapsothatwhitecorresponds
to small variances and black corresponds to larger variances), and the distribution of relat-
ivereconstructionerrorsareprovidedinfigures6(d)–(f)respectively.Similartoobservations
15

InverseProblems40(2024)075010 BMAfkhametal
Figure6. ThetrainedVEDnetworkfromthex-rayCTexperimentisusedtoperform
UQontheregularizationparameterforatestdatasample.Thetrueimageisprovided
in(a)andthecorrespondingnoisysinogramisprovidedin(b).Thedistributionofthe
predictedregularizationparametersxjfromπ (x|b)isprovidedin(c)withtheQoIbx
pred
providedforreference.Themeanreconstructionandtheimageofpixel-wiseuncertain-
ties(inaninvertedcolormapsothatlargevariancesaredenotedinblack)areprovided
in(d)and(e)respectively.Theplotin(f)containsthedistributionoftherelativerecon-
structionerrors.
made in [5, 47], we observe that large uncertainties occur at the locations of discontinuities
in the image. Furthermore, as expected, the relative reconstruction errors for samples from
the posterior predictive are larger than the relative reconstruction error corresponding to the
optimalregularizationparameter(denotedbythereddottedverticalline),butthedistribution
ofrelativereconstructionerrorsistight.
Forthesecondout-of-sampledataset,wegenerateasinogramfromarandomizedShepp-
Loganphantom,butwemodifytheprojectionangles.Thatis,weuseaforwardmodelmat-
rix A where the 180 projections angles are no longer equidistant. We add white noise to
thevectorofprojectionangleswithastandarddeviationof0.1.Thesinogramispropagated
throughthetrainedVEDnetwork,andwedraw103 samplesoftheregularizationparameter
fromtheVED-posteriorpredictiveπ (x j b).Thetrueimage,thesinogramcorrespondingto
pred
modifiedangles,andthedistributionoftheregularizationparametersamplesareprovidedin
b
figures7(a)–(c)respectively.AlthoughtheQoIxisslightlylargerthanmanyofthepredicted
values,therangeisfairlysmall.Themeanreconstruction,pixel-wisevariancesfortherecon-
struction,andthedistributionofrelativereconstructionerrorsareprovidedinfigures7(d)–(f)
respectively.
For the third out-of-sample experiment, we use data for the tomographic reconstruction
ofawalnutgivenat[48].Thewalnutimage,whichwascomputedusingaCTscanbutthat
wetakeasgroundtruth,isprovidedinfigure8(a)alongwithanoisysinograminfigure8(b)
that was generated as in (41). Similar to the previous experiment, we draw 103 samples of
theregularizationparameterfromtheVED-posteriorpredictiveπ (x j b).Forthisexample,
pred
16

InverseProblems40(2024)075010 BMAfkhametal
Figure7. UQontheregularizationparameterviaatrainedVEDnetworkforx-rayCT
reconstruction with modified angles. The true image ytrue is provided in (a) and the
noisysinogrambcorrespondingtomodifiedanglesisprovidedin(b).Thedistribution
of the predicted regularization parameters xj from π (x|b) is provided in (c) with
pred
theQoIbxprovidedforreference.Figures(d)and(e)containthemeanreconstruction
andtheimageofpixel-wiseuncertaintiesrespectively,andtheplotin(f)containsthe
distributionoftherelativereconstructionerrors.
we observe that the trained VED network provides a wide range of values for the predicted
b
regularization parameter, but all of the samples are not too far from the QoI x. The mean
reconstructionandpixel-wisevariancesareprovidedinfigures8(d)and(e)respectively,along
with the distribution of relative reconstruction errors in figure 8(f). Again, we see that large
uncertainties are present at the locations of the discontinuities in the image, and the relative
reconstructionerrornormsforthesampledregularizationparametersareclosetothatofthe
optimalregularizationparameterforthisproblem.
An approach using neural networks to learn regularization parameters was established in
[10]. In this numerical experiment, we build upon this approach by including uncertainty
estimatesusingVEDnetworks.Wedrawseveralconclusions.Wenoticethatforeachout-of-
sampleexperiment(figures6–8),therangeofregularizationparametersremainstight(ranging
from[0.2,0.8],[2.3,2.9],[1.2,1.8]respectively,seesubplots(c)),andwithsmallcorrespond-
ing relative reconstruction errors (around 1%, below 9%, and below 5%, respectively, see
subplots(f)).
4.2. Experiment2:nonlinearhydraulictomography
Next, we consider an example where the goal is to detect the locations of discontinuities in
reconstructedimages.Atypicalapproach(e.g.usedinCT)istoobtainanimagereconstruction
using standard algorithms, followed by post-processing, e.g. with image segmentation. We
17

| InverseProblems40(2024)075010 |     |          |                                                                 |     |     |     |     |     | BMAfkhametal |     |
| ----------------------------- | --- | -------- | --------------------------------------------------------------- | --- | --- | --- | --- | --- | ------------ | --- |
|                               |     | Figure8. | UQontheregularizationparameterviaatrainedVEDnetworkforanout-of- |     |     |     |     |     |              |     |
samplewalnutimage[48],wherethetrueimageandthenoisysinogramareprovided
xj
|     |     | in (a) | and (b) respectively. |     | The VED | predicted | regularization |     | parameters | from |
| --- | --- | ------ | --------------------- | --- | ------- | --------- | -------------- | --- | ---------- | ---- |
(x|b)shownin(c)arenottoofarfromtheQoIbx.Correspondingreconstructions
π pred
arereasonable,asdemonstratedbythemeanreconstructionin(d),theimageofpixel-
wiseuncertaintiesin(e),andthedistributionoftherelativereconstructionerrorsin(f).
Reproducedfrom[48].CCBY4.0.
consideranapproachthatavoidstheintermediatestepandgoesdirectlyfromtheobservation
tothediscontinuities[4,5].AlthoughtheQoIcouldrepresentlocationsofthediscontinuities,
insteadweconsideranonlinearhydraulictomographyproblemthatisadoptedfrom[49–51]
and define the QoI to be coefficients representing a parameterization of the locations of the
discontinuities.Then,weuseVEDstoobtainuncertaintiesforthecoefficients.
Consider a confined aquifer that is modeled using an elliptic partial differential equation
(PDE),
(cid:16) (cid:17)
|     |     | r(cid:1)(y(ξ)r | u(ξ))=q | δ ξwell | ,   | ξ=(ξ | ,ξ )2D, |     |     |      |
| --- | --- | -------------- | ------- | ------- | --- | ---- | ------- | --- | --- | ---- |
|     |     |                |         | k       | k   |      | 1 2     |     |     | (42) |
where D(cid:26)R2istheunitsquaredomain,u:R2!R isthehydraulichead,y:R2!R+isthe
fξwellgNwell
hydraulicconductivity, arelocationsforN wells,andq isthepumpingrateat
|     |     |     | k k=1 |     |     | well |     | k   |     |     |
| --- | --- | --- | ----- | --- | --- | ---- | --- | --- | --- | --- |
the k-th well. We consider a zero-head (homogeneous Dirichlet) boundary condition on the
D
left, right, and bottom boundaries of . Furthermore, we consider a no-flux (homogeneous
Neumann)boundaryconditiononthetopboundary.
Webeginbydescribingtheforwardprocess.Assumewehavethedomain D andthetrue
D
hydraulicconductivity.ConsiderplacingN =20wellsinthedomain locatedatcoordin-
well
ates(ξ ,ξ )whereξ = 1,1,3,1andξ = 1,2,3,4,1.Atthek-thwell,weperformaninjec-
|     | 1 2 | 1   | 4 2 4 | 2   | 5 5 | 5 5 |     |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
(cid:0)
tionattherateofq k .WemeasuretheheadattherestoftheN well 1wells,andthisprocessis
|                                |     |     |     | I =f    |     | gnf  | g       |     |     |     |
| ------------------------------ | --- | --- | --- | ------- | --- | ---- | ------- | --- | --- | --- |
| repeatedforallwells.Thatis,let |     |     |     | 1,...,N |     |      | k ,then |     |     |     |
|                                |     |     |     | k       |     | well |         |     |     |     |
ˆ
|     |     | btrue=uk(ξwell | )         | for k=1,...,N |     |      | (cid:0) 1 andk=1,...,N |     |      | (43) |
| --- | --- | -------------- | --------- | ------------- | --- | ---- | ---------------------- | --- | ---- | ---- |
|     |     | ˆk,k           | y I (ˆk)) |               |     | well |                        |     | well |      |
k
18

| InverseProblems40(2024)075010 |     |     |     |     |     |     |     | BMAfkhametal |
| ----------------------------- | --- | --- | --- | --- | --- | --- | --- | ------------ |
whereukisthesolutionto(42)whentheconductivityisyandtheinjectionisatthek-thwell.
y
Thus,theparametertoobservationmapFin(1)correspondstothemapy 7! btrue,wherethe
isavectorizedversionofmatrixBtruecontainingelements(43).Weconsideranoiselevel
b
true
of1%,i.e.b=btrue+ewhereeisarealizationofamean-zeroGaussianmultivariaterandom
variablewithcovariancematrixσ2Iwhere
n
k btruek
|     |     | σ = | .   |     |     |     |     |      |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- |
|     |     | n   |     |     |     |     |     | (44) |
100
NotethatbisofsizeN (N (cid:0) 1).Inthisexample,wehave380measurementscorrespond-
well well
ingto20injectionsand19measurementsperinjection.Givenmeasurementsb,theaimofthe
hydraulictomographyinverseproblemistoreconstructthehydraulicconductivity.
ToformulatethisprobleminaBayesiansetting,weintroduceapriordistributionforthe
hydraulicconductivityy.WechooseaGaussianlevel-setprior[52]fory,i.e.wefirstintroduce
aGaussianrandomfunctionv:D!R distributedaccordingto N(0,C ),where C isatrace-
|     |     |     |     |     |     |     | v   | v   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
class symmetric and positive-definite linear operator [53]. For this experiment, we choose
C =(ϵ2I+∆)−1,
|     |     | with | ϵ =1/0.1, | and, | I and ∆, | the identity | and the Laplacian | operators, |
| --- | --- | ---- | --------- | ---- | -------- | ------------ | ----------------- | ---------- |
| v   | cl  |      | cl        |      |          |              |                   |            |
respectively.Wethendefineytobethepush-forwardrandomfunctionthroughtherelation,
−
|     |     | y=a+H(v)+a |     | (1 (cid:0) H(v)), |     |     |     | (45) |
| --- | --- | ---------- | --- | ----------------- | --- | --- | --- | ---- |
−>0
where H is the Heaviside step function, and a+,a are positive constants. Such a prior
promotesapiece-wiseconstantconductivityfieldy.
Nowweintroducethegoal-orientedBayesiansetting.Wecanachievealow-dimensional
representationforybytruncatingtheKarhunen–Loéve[53]expansionofvas
|     |     | XNgoal       | p     |     |     |     |     |      |
| --- | --- | ------------ | ----- | --- | --- | --- | --- | ---- |
|     |     | v (cid:25) X | gv,   |     |     |     |     | (46) |
|     |     |              | i i i |     |     |     |     |      |
i=1
|     | f g |     |     |     |     | C f g |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- |
where g i⩽Ngfoal a rethelargestN eigenvaluesof , v i⩽Ngoal aretheassociatedeigen-
|     | i   |     |     | goal |     | v i |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- |
functions,and X g areindependentandstandardnormalrandomvariables.Wedefine
|                                                |     | i i⩽Ngoal |     |     |     |           |     |     |
| ---------------------------------------------- | --- | --------- | --- | --- | --- | --------- | --- | --- |
| thegoaloftheinverseproblemtobethecoefficientsX |     |           |     |     |     | i in(46). |     |     |
We discretize the forward operator, functions y and v, and the linear operator C using a
v
finite element method on a structured mesh with N =10,201 degrees of freedom (on a
FEM
|                          |     |     | (cid:2)   |     |                              |     |     | 2R32,and |
| ------------------------ | --- | --- | --------- | --- | ---------------------------- | --- | --- | -------- |
| gridofapproximatesize100 |     |     | 100).LetN |     | =32,thentheQoIareparametersx |     |     |          |
goal
| thepredictionoperatorG,in(1)correspondstothemapy |     |     |     |     |     | 7! x. |     |     |
| ------------------------------------------------ | --- | --- | --- | --- | --- | ----- | --- | --- |
Weremarkthatafterdiscretizingvandv i usingaFEMmethod,weobtainvectorsvandv i
whichrepresenttheexpansioncoefficientsofvandv inFEMbasis.Inthiscase,vbecomesa
i
mean-zeromultivariateGaussianrandomvariableofsizeN withthecovariancematrix
FEM
XNgoal
⊤
|     |     | C = | g v v . |     |     |     |     | (47) |
| --- | --- | --- | ------- | --- | --- | --- | --- | ---- |
|     |     | V   | i i i   |     |     |     |     |      |
i=1
Descriptionoftraining.Wecollectadatasetofpairs f(bj,xj)gJ ,withJ=104wherexjare
j=1
realizationsfromthestandardnormaldistribution,andbj hascomponentsdescribedin(43).
We then consider the VED network summarized in figure 9 for the hydraulic tomography
problem.Notethatinthisexample,wedonotknowthemeanandthestandarddeviationsofthe
target.WeconsideraGaussianmulti-layerperceptronoutputlayerthatestimatesthesevalues
with2outputlayers.Thecostfunctionforthisnetworkcanbeconstructedfollowing(29),and
(cid:2)
the network is trained using the ADAM optimization algorithm [46] over 1.5 104 epochs.
Thelearningrateisdynamicallyadjustedfrom[10 −4,5 (cid:2) 10 −2].Specifically,thelearningrate
19

InverseProblems40(2024)075010 BMAfkhametal
Figure 9. Architecture of the VED network for the hydraulic tomography problem,
wherethegoalistoperformUQontheparametersdescribingthediscontinuitiesinthe
conductivity.Ontheleftistheencodernetworkthatmapstheinput,hydraulicheadat
thelocationofthewells,tothelatentspace(definedbymeanµeandstandarddeviations
σe).Ontherightisthedecodernetworkthatmapssamplesfromthelatentdistribution
tothetargetdiscontinuityparameters(definedbymeanµdandstandarddeviationsσd).
isscaledbyafactorof0.9onaplateauofthelossfunction,withapatienceof100iterations.
Thisadjustmentisperformedonlywhenthelearningrateisgreaterthan10
−4.
EvaluationofVED.WeevaluatetheperformanceofthetrainedVEDnetworkforanout-of-
sampletestproblemoffindingthehydraulicconductivityfieldinfigure10(a),whichiscon-
structed by placing disks centered at coordinates (0.3,0.65) and (0.25,0.65) with radii 0.15
and 0.25 and conductivity values set to a+=10 and a −=1, inside and outside of the disk
inclusions,respectively.Notethatthisconductivityfielddoesnotbelongtothetrainingdata-
setandisnotgeneratedfromthepriordistribution(46)and(45).Ameasurementvectorbis
generatedasin(43),andwefollowalgorithm2todrawsamplesfromtheVEDposteriorpre-
dictivedistribution.Infigure10(b),weprovidethemeanoftheposterior-predictive,i.e.the32
expansioncoefficientsinxusingtheVED(ingreen)alongwiththe99%credibilityintervals.
We compare the performance of the VED method with a Markov Chain Monte Carlo
(MCMC) method, Gaussian process (GP) regression [54], and Bayesian neural networks
(BNN) [55]. These are common uncertainty quantification tools. However, the MCMC and
VED methods are the only approaches that exploit the inverse nature of the test case in this
section.
MCMC methods approximate the posterior predictive with a sequence of samples
f xj gNMCMC, from the posterior-predictive. MCMC methods allow for estimation of
MCMC j=1
moments,e.g.
E(f(X))canbeestimatedusingtheergoticsum
1
NX
MCMC
(cid:16) (cid:17)
E(f(X))(cid:25) f xj . (48)
N MCMC
MCMC j=1
We estimate the mean of the posterior-predictive
E(X)
by taking f to be the identity map
in(48).Similarly,weestimatethevariancebytakingf(X)=(X (cid:0)E(X))2.Thepreconditioned
20

InverseProblems40(2024)075010 BMAfkhametal
Figure10. Resultsforthenonlinearhydraulictomographyexample.In(a),weprovide
thetruehydraulicconductivityfieldforanout-of-sampletestproblem.In(b),weprovide
theestimatedexpansioncoefficientsandassociated99%credibility/confidenceintervals
(indicatedbybars)usingsamplesfromtheVEDposteriorpredictive,MCMC,andGP
models.ThemodenumbercorrespondstotheindexiforcoefficientXi.
Crank–Nicolson (pCN) method [56] was used for this problem because of its suitability for
expansionsoftheform(46)[56].
WeusetheGPyPythonpackage[57]toconstructaGPmodelforconstructingasurrogate
7!
forthemapb x.ThekernelfortheGPmodelisconstructedusingradialbasisfunctions.
Theparametersofthismodelarethenoptimizedusingthetrainingdatasetmentionedabove.
ToconstructaBNNmodel,wedesignedafeed-forwardfully-connectednetworkarchitecture
with3hiddenlayersofsizes200,100,and50,respectively,usingtheBLiTZPythonpackage
[58]. We then trained the parameters of this probabilistic network with a built-in variational
estimatorofBLiTZandbyminimizingtheELBOlossfunctionforBNNsusingtheADAM
optimizationalgorithm[46].BNNsarenotoriouslydifficulttotrain,andwenoticedthatthe
BNNapproachfailedtodrawmeaningfulpredictionsoftheexpansioncoefficientsoroftheir
uncertainties.Hence,weomitfurthercomparisonswiththeBNNmodel.
We provide means and 99% credibility/confidence intervals of the estimated expansion
coefficients in figure 10(b). We notice a stronger correlation between the mean estimate of
theVEDandtheMCMCmethods,suggestingthatthemeanoftheVED-posteriorpredictive
correctlyapproximatesthemeanoftheactualposteriorpredictive.TheestimationoftheGP
modeloftheexpansioncoefficientislessaccurate,particularlyforthelowermodenumbers.
Theconvergenceofthesumin(48)forageneralposteriordistributionisanongoingtopic
ofresearch.Oneindicationforconvergenceistheeffectivesamplesize(ESS)[59]ofMCMC
samples, which suggests how many of the MCMC samples can be regarded as independent
samples.LargerESSvaluesindicateabetterapproximationin(48).Inthisexample,wecom-
pute2 (cid:2) 105samplesfromtheposteriorpredictiveusingthepCNsampleranddiscardthefirst
2 (cid:2) 104 samples as the burn-in period. Figure 11(a) shows the autocorrelation function [59]
ofthesamplesforthefirst3expansioncoefficientsin(46).Weobserveasimilarbehaviorfor
theothercoefficients.Wereportthatittakesatmost6 (cid:2) 104 samplesfortheautocorrelation
functiontoreachzero.ThissuggeststhattheconvergenceoftheMCMCisonlyachievedwith
21

InverseProblems40(2024)075010 BMAfkhametal
Figure11. ForMCMCsamplesfromtheposteriorpredictive,weprovidetheautocor-
relationfunctionforthefirstthreeexpansioncoefficientsin(a)andtheeffectivesample
sizeforeachexpansioncoefficientin(b).
averylargenumberofsamples.Infigure11(b),weprovidetheESSforeachexpansioncoef-
ficient.AreliableestimateofthevarianceoftheposteriorrequiresanESSofaround100,so
theESSestimatesinfigure11(b)suggestthattheestimatedmomentsoftheposteriorcannot
betrusted,evenwith2 (cid:2) 105samplescomputedforthistestcase.
The bars in figure 10(b) indicate 3 times the length of the standard deviation for all the
methods. The standard deviation is estimated from the samples of the posterior in the VED
andtheMCMCmethods,andfromthesamplesoftheprobabilisticmodelinGPmodel.We
emphasizethattheMCMCestimatesofthestandarddeviationcannotbetrustedduetothelow
ESS.RegardingtheVEDestimatesofthestandarddeviation,weseethattheconfidenceinthe
estimatesreducesforhighermodes,i.e.largerindices.Thisbehaviorisalsoreportedinother
works,e.g.see[51,60].Inaddition,sincesamplesprovidedbytheVEDposteriorpredictive
areindependentsamples,theestimatedvariancecanbetrusted,uptotheaccuracyoftheVED
approximation.
The GP model provides high uncertainty in estimation of the expansion coefficients. GP
models often provide a reliable estimate near training data points and high uncertainty far
awayfromdatapoints[54].However,thenumberofdatapointsrequiredfortrainingareliable
model, i.e. with sharp confidence intervals, grows exponentially with the number of input
dimensions.Therefore,thehighlevelofuncertaintyintheGPmodel,infigure10(b),suggests
thatthetrainingdatasetmustberefinedsignificantly.
Next,weprovidesomesamplesforvisualization.Inthefirstrowoffigure12,weprovide
samples from the prior distribution that were obtained by mapping random samples of the
parametervectorxjontotheconductivityfieldyjfollowing(46)andthen(45).Thenintherows
(b)–(d),offigure12weprovideconductivityfieldscorrespondingtosamplesfromtheVED
posteriorpredictivedistributionandMCMCsamplesfromtheposteriorpredictivedistribution,
andsamplesfromtheGPmodel,respectively.Intermsoftheconductivityfield,weobserve
comparablesamplesbetweentheVEDandtheMCMCmethods.
To visualize the uncertainty in the QoI, one approach is to compute the variance of the
posterior-predictive for each expansion coefficient X in (46) (see figure 10(b)). Another
i
approachistocomputethehydraulicconductivityforallsamplesfromtheposteriorpredict-
ive distribution using the transformation (45), and then estimate means and variances in the
22

InverseProblems40(2024)075010 BMAfkhametal
Figure12. Row(a)containssamplesfrompriordistributionvisualizedontheconduct-
ivityfield,thatis,samplesobtainedby(46)andthen(45).Row(b)containssamples
fromtheVEDposteriorpredictivedistributionmappedontotheconductivityfield.Row
(c)containsMCMCsamplesfromtheposteriorpredictivedistributionmappedontothe
conductivityfield.Row(d)containsGPsamplesmappedontotheconductivityfield.
conductivityspace.Theseresultsareprovidedinfigure13.TheVEDandtheMCMCmeth-
ods correctly identify the two inclusions in the domain, while the GP method is unable to
distinctivelyidentifythetworegions.Thevarianceinallmethodsindicatesapoint-wiselevel
ofuncertaintyintheestimation.TheVEDandtheMCMCmethodsshowhighcertaintyaway
fromtheboundariesoftheinclusionandlowcertaintyatthelocationoftheboundaries.The
GP method provides high uncertainty near some of the boundaries, however, it also shows
higherlevelsofuncertaintyawayfromtheboundaries.Inaddition,weseeuncertaintyatthe
boundaryofthedomainwiththeNewmanboundaryconditionforallmethods.
Finally, we compare the computational efficiency of the two methods by providing CPU
timesforcomputing1000samplesand10independentsamplesfromtheposteriorpredictive
intable1.AllexperimentswerecarriedoutonaMacBookProwithanAppleM1Proprocessor.
RecallthattheMCMCmethoddoesnotrequireanyofflinecomputations,whereastheVED
networkrequirestrainingusingthetrainingdataset.WeprovidecomparisonsbetweentheVED
andtheMCMCmethodsin2cases.Thefirstcaseincludesboththetimefordatageneration
23

InverseProblems40(2024)075010 BMAfkhametal
| Figure13. | ForsamplesfromtheVEDposteriorpredictive,weprovidethemeansand |     |     |     |     |
| --------- | ------------------------------------------------------------ | --- | --- | --- | --- |
variancesoftheconductivityfieldsinrow(a)and(b),respectively.Forcomparison,we
providethemeansandvariancesoftheconductivityfieldsforMCMCsamplesfromthe
posteriorpredictiveandsamplesoftheGPmodel.
| Table 1. CPU | times for sampling     | from the posterior | predictive using      | MCMC    | versus |
| ------------ | ---------------------- | ------------------ | --------------------- | ------- | ------ |
| using VED    | sampling. The speed-up | in terms of        | obtaining independent | samples | is     |
significant.
|     | Elapsedtime(s)for | Elapsedtime(s)for | Elapsedtime(s)for    |     |     |
| --- | ----------------- | ----------------- | -------------------- | --- | --- |
|     | computing1000     | computing1000     | computing10independ- |     |     |
|     | samplesincluding  | samplesexcluding  | entsamplesexcluding  |     |     |
|     | training          | training          | training             |     |     |
2.5×105
| MCMC | 270  | 270 |      |     |     |
| ---- | ---- | --- | ---- | --- | --- |
| VED  | 20.9 | 20  | 0.02 |     |     |
1.2×108
| speed-up | 12.9 | 13.5 |     |     |     |
| -------- | ---- | ---- | --- | --- | --- |
andtrainingoftheVEDnetwork.Comparingtheelapsedtimestocompute1000samplesfor
theVEDmethodandtheMCMCmethods(inthefirstcolumnoftable1),wenoticethatthe
VEDapproachprovidessignificantspeedupovertheMCMCmethod.Inthesecondcase,we
excludethedatagenerationtimefortheVEDmethod.Weprovidetheelapsedtimetocompute
1000samplesforthiscaseinthesecondcolumnoftable1.Wenoticethatweachieveaslightly
largerspeedup,sincethetimefortrainingtheVEDnetworkisnegligiblecomparedtothetime
fordatagenerationusingtheforwardoperator.Thiscaseisrelevantsinceforanynewvectorb,
theMCMCmethodrequiresthesamecomputationtimetodraw1000samples,whileatrained
VEDnetworkcanquicklyperformonlinecomputationstodrawsamples.
We remark that for UQ applications, it is the number of independent samples that indic-
ates the efficiency of an MCMC method. Obtaining a large number of independent samples
from posteriors for level-set priors remains a challenge [51, 52, 61]. The MCMC method
usedforthisproblemyieldsapproximately10independentsamplesaccordingtofigure11(b).
Therefore,wecompareitsefficientlytoobtaining10independentsamplesfromtheVEDnet-
work in the last column of table 1. It is clear that the VED method provides a significant
computational advantage. This is because samples of the VED network are independent. In
24

InverseProblems40(2024)075010 BMAfkhametal
addition,evaluatingVEDnetworkscanbeperformedefficiently,e.g.onGPUs.Therefore,we
expectsimilarefficiencyforlargerVEDnetworkarchitectures.
5. Conclusions
In this work, we describe VED networks for the direct estimation of QoI and their uncer-
taintiesforinverseproblems,givenobservations.Followingasupervisedlearningapproach,
weusetrainingdatatolearnparametersdefiningaVEDnetwork,whereanencodermapsan
observationtoadistributionoverthelatentspaceandadecodermapssamplesfromthelat-
entspacetodistributionsovertheQoIoutputspace.Byleveragingprobabilitydistributionsin
boththelatentspaceandintheposteriorpredictive,VEDnetworkscanbeusedtoefficiently
generateindependentsamplesfromtheposteriorpredictive,therebyenablingefficientUQfor
theQoIwithoutrequiringtheuseofexpensiveMCMCmethods.Thepotentialbenefitsofour
approachforUQoftheQoIingoal-orientedinverseproblemsaredemonstratedbythenumer-
icalexperimentsfortwoscenarios.Insection4.1,wedemonstratetheuseofVEDnetworks
forUQoftheregularizationparameterfortotalvariationforx-rayCTreconstruction,andin
section4.2,wedemonstratetheabilityoftrainedVEDstonotonlyestimatelocationsbutalso
uncertaintiesofdiscontinuitiesinnonlinearhydraulictomographyreconstructions.
Dataavailabilitystatement
Nonewdatawerecreatedoranalysedinthisstudy.
Acknowledgments
This work was partially supported by the National Science Foundation (NSF) under Grants
DMS-2245192and2341843(JChung),DMS-2152661(MChung)andpartiallysupportedby
TheVillumFoundationGrantNo.25893(BMAfkham).
WewouldliketoexpressoursinceregratitudetoDrHeydarMAfkhamforhisinvaluable
contributionindesigningthearchitectureofneuralnetworks,whichhasgreatlyenhancedthe
accuracyandefficiencyofthemodelsinthispaper.Wealsothankthevaluablecommentsof
thereviewerswhichsignificantlyimprovedthequalityofthispaper.
ORCIDiDs
JulianneChunghttps://orcid.org/0000-0002-6760-4736
MatthiasChunghttps://orcid.org/0000-0001-7822-4539
References
[1] HansenPC2010DiscreteInverseProblems:InsightandAlgorithms(SIAM)
[2] LiebermanCandWillcoxK2013Goal-orientedinference:approach,lineartheoryandapplication
toadvectiondiffusionSIAMRev.55493–519
[3] AttiaA,AlexanderianAandSaibabaAK2018Goal-orientedoptimaldesignofexperimentsfor
large-scaleBayesianlinearinverseproblemsInverseProblems34095009
[4] DahlVA,DahlABandHansenPC2017Computingsegmentationsdirectlyfromx-rayprojection
dataviaparametricdeformablecurvesMeas.Sci.Technol.29014003
[5] AfkhamBM,DongYandHansenPC2023Uncertaintyquantificationofinclusionboundariesin
thecontextofx-raytomographySIAM/ASAJ.Uncertain.Quantif.1131–61
25

InverseProblems40(2024)075010 BMAfkhametal
[6] DeVoreR,FoucartS,PetrovaGandWojtaszczykP2019Computingaquantityofinterestfrom
observationaldataConstr.Approx.49461–508
[7] SpantiniA,CuiT,WillcoxK,TenorioLandMarzoukY2017Goal-orientedoptimalapproxima-
tionsofBayesianlinearinverseproblemsSIAMJ.Sci.Comput.39S167–96
[8] LiebermanCandWillcoxK2014Nonlineargoal-orientedBayesianinference:applicationtocar-
boncaptureandstorageSIAMJ.Sci.Comput.36B427–49
[9] LiH,SchwabJ,AntholzerSandHaltmeierM2020NETT:solvinginverseproblemswithdeep
neuralnetworksInverseProblems36065005
[10] AfkhamBM,ChungJandChungM2021Learningregularizationparametersofinverseproblems
viadeepneuralnetworksInverseProblems37105017
[11] LiuSandZhangJ2021Machine-learning-basedpredictionofregularizationparametersforseismic
inverseproblemsActaGeophys.691–12
[12] CalvettiDandSomersaloE2007AnIntroductiontoBayesianScientificComputing:TenLectures
onSubjectiveComputingvol2(Springer)
[13] GoodfellowI,BengioYandCourvilleA2016DeepLearning(MITPress)
[14] DeVitoE,FornasierMandNaumovaV2022AmachinelearningapproachtooptimalTikhonov
regularizationI:affinemanifoldsAnal.Appl.20353–400
[15] HammernikK,KlatzerT,KoblerE,RechtMP,SodicksonDK,PockTandKnollF2018Learning
avariationalnetworkforreconstructionofacceleratedMRIdataMagn.Reson.Med.793055–71
[16] HintonGEandSalakhutdinovRR2006Reducingthedimensionalityofdatawithneuralnetworks
Science313504–7
[17] Salakhutdinov R, Mnih A and Hinton G 2007 Restricted Boltzmann machines for collaborative
filteringProc.24thInt.Conf.onMachineLearningpp791–8
[18] TorralbaA,FergusRandWeissY2008Smallcodesandlargeimagedatabasesforrecognition
2008IEEEConf.onComputerVisionandPatternRecognition(IEEE)pp1–8
[19] WangY,YaoHandZhaoS2016Auto-encoderbaseddimensionalityreductionNeurocomputing
184232–42
[20] KingmaDPandWellingM2013Auto-encodingvariationalBayes(arXiv:1312.6114)
[21] KullbackSandLeiblerRA1951OninformationandsufficiencyAnn.Math.Stat.2279–86
[22] LucasA,IliadisM,MolinaRandKatsaggelosAK2018Usingdeepneuralnetworksforinverse
problemsinimaging:beyondanalyticalmethodsIEEESignalProcess.Mag.3520–36
[23] BoraA,JalalA,PriceEandDimakisAG2017CompressedsensingusinggenerativemodelsInt.
Conf.onMachineLearning(PMLR)pp537–46
[24] PengP,JalaliSandYuanX2020Solvinginverseproblemsviaauto-encodersIEEEJ.Sel.Areas
Inf.Theory1312–23
[25] GohH,SheriffdeenS,WittmerJandBui-ThanhT2022SolvingBayesianinverseproblemsvia
variationalautoencodersMathematicalandScientificMachineLearning(PMLR)pp386–425
[26] CranmerK,BrehmerJandLouppeG2020Thefrontierofsimulation-basedinferenceProc.Natl
Acad.Sci.11730055–62
[27] Radev S T, Mertens U K, Voss A, Ardizzone L and Köthe U 2020 BayesFlow: learning com-
plexstochasticmodelswithinvertibleneuralnetworksIEEETrans.NeuralNetw.Learn.Syst.
331452–66
[28] GlöcklerM,DeistlerMandMackeJH2022Variationalmethodsforsimulation-basedinference
Int.Conf.onLearningRepresentations
[29] Radev S T, Schmitt M, Pratz V, Picchini U, Koethe U and Buerkner P-C 2023 JANA: Jointly
amortizedneuralapproximationofcomplexBayesianmodelsThe39thConf.onUncertainty
inArtificialIntelligence
[30] LemaireM2013StructuralReliability(Wiley)
[31] KingmaDPetal2019AnintroductiontovariationalautoencodersFound.TrendsMach.Learn.
12307–92
[32] RezendeDJ,MohamedSandWierstraD2014Stochasticbackpropagationandapproximateinfer-
enceindeepgenerativemodelsInt.Conf.onMachineLearning(PMLR)pp1278–86
[33] DoerschC2016Tutorialonvariationalautoencoders(arXiv:1606.05908)
[34] HansenPC,JørgensenJandLionheartWRB2021ComputedTomography:Algorithms,Insight
andJustEnoughTheoryedPCHansen,JJørgensenandWRBLionheart(SocietyforIndustrial
andAppliedMathematics)
[35] HastieT,TibshiraniRandWainwrightM2015StatisticalLearningWithSparsity(Monographson
StatisticsandAppliedProbabilityvol143)(CRCPressTaylor&FrancisGroup)p143
26

InverseProblems40(2024)075010 BMAfkhametal
[36] RudinLI,OsherSandFatemiE1992Nonlineartotalvariationbasednoiseremovalalgorithms
PhysicaD60259–68
[37] FarquharsonCGandOldenburgDW2004Acomparisonofautomatictechniquesforestimating
theregularizationparameterinnon-linearinverseproblemsGeophys.J.Int.156411–25
[38] GalatsanosNPandKatsaggelosAK1992Methodsforchoosingtheregularizationparameterand
estimatingthenoisevarianceinimagerestorationandtheirrelationIEEETrans.ImageProcess.
1322–36
[39] HaberEandOldenburgD2000AGCVbasedmethodfornonlinearill-posedproblemsComput.
Geosci.441–63
[40] MeadJLandRenautRA2008ANewtonroot-findingalgorithmforestimatingtheregularization
parameterforsolvingill-conditionedleastsquaresproblemsInverseProblems25025002
[41] VogelCR1996Non-convergenceoftheL-curveregularizationparameterselectionmethodInverse
Problems12535
[42] ChungJ,ChungM,GazzolaSandPashaM2022Efficientlearningmethodsforlarge-scaleoptimal
inversiondesignNumer.AlgebraControlOptim.14137–59
[43] Chung M 2020 Random-Shepp-Logan-Phantom (available at: https://github.com/matthiaschung/
Random-Shepp-Logan-Phantom)(Accessed14December2020)
[44] RuthottoL,ChungJandChungM2018Optimalexperimentaldesignforinverseproblemswith
stateconstraintsSIAMJ.Sci.Comput.40B1080–100
[45] Goodfellow I, Pouget-Abadie J, Mirza M, Xu B, Warde-Farley D, Ozair S, Courville A and
BengioY2020GenerativeadversarialnetworksCommun.ACM63139–44
[46] KingmaDPandBaJ2014Adam:amethodforstochasticoptimization(arXiv:1412.6980)
[47] UribeF,BardsleyJM,DongY,HansenPCandRiisNAB2022AhybridGibbssamplerfor
edge-preservingtomographicreconstructionwithuncertainviewanglesSIAM/ASAJ.Uncertain.
Quantif.101293–320
[48] HämäläinenK,HarhanenL,KallonenA,KujanpääA,NiemiEandSiltanenS2015Tomographic
x-raydataofawalnutZenodohttps://zenodo.org/record/1254206
[49] Cardiff M and Kitanidis P 2009 Bayesian inversion for facies detection: an extensible level set
frameworkWaterResour.Res.45W10416
[50] LeeJandKitanidisP2013Bayesianinversionwithtotalvariationpriorfordiscretegeologicstruc-
tureidentificationWaterResour.Res.497658–69
[51] Reese W, Saibaba A K and Lee J 2021 Bayesian level set approach for inverse problems with
piecewiseconstantreconstructions(arXiv:2111.15620)
[52] DunlopMM,IglesiasMAandStuartAM2017HierarchicalBayesianlevelsetinversionStat.
Comput.271555–84
[53] IbragimovIAandRozanovYA2012GaussianRandomProcessesvol9(Springer)
[54] Rasmussen C E and Williams C K et al 2006 Gaussian Processes for Machine Learning vol
1(Springer)
[55] JospinLV,LagaH,BoussaidF,BuntineWandBennamounM2022Hands-onBayesianneural
networks—atutorialfordeeplearningusersIEEEComput.Intell.Mag.1729–48
[56] CotterSL,RobertsGO,StuartAMandWhiteD2013MCMCmethodsforfunctions:modifying
oldalgorithmstomakethemfasterStat.Sci.28424–46
[57] GPy 2012 GPy: a Gaussian process framework in Python (available at: http://github.com/
SheffieldML/GPy)
[58] Esposito P 2020 BLiTZ—Bayesian Layers in Torch Zoo (A Bayesian Deep Learing Library for
Torch)(availableat:https://github.com/piEsposito/blitz-bayesian-deep-learning/)
[59] Owen A B 2013 Monte Carlo Theory, Methods and Examples (available at: https://artowen.su.
domains/mc/)
[60] Dunlop M M and Stuart A M 2016 The Bayesian formulation of EIT: analysis and algorithms
InverseProblemsImaging101007
[61] AfkhamBM,KnudsenK,RasmussenAKandTarvainenT2024ABayesianapproachforcon-
sistentreconstructionofinclusionsInverseProblems40045004
27