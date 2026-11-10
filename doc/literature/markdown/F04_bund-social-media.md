International Journal of
Environmental Research
and Public Health
Article
Crowd Detection in Mass Gatherings Based on Social
Media Data: A Case Study of the 2014 Shanghai New
Year’s Eve Stampede
JiexiongDuan1,WeixinZhai2,3,*andChengqiCheng4
1 SchoolofEarthandSpaceSciences,InstituteofRemoteSensingandGeographicalInformationSystems,
PekingUniversity,Beijing100871,China;duanjx@pku.edu.cn
2 CollegeofInformationandElectricalEngineering,ChinaAgriculturalUniversity,Beijing100083,China
3 AcademyforAdvancedInterdisciplinaryStudies,PekingUniversity,Beijing100871,China
4 CollegeofEngineering,PekingUniversity,Beijing100871,China;ccq@pku.edu.cn
* Correspondence: zhaiweixin@cau.edu.cn;Tel.:+86-158-1066-9005
(cid:1)(cid:2)(cid:3)(cid:1)(cid:4)(cid:5)(cid:6)(cid:7)(cid:8)(cid:1)
(cid:1)(cid:2)(cid:3)(cid:4)(cid:5)(cid:6)(cid:7)
Received: 12October2020;Accepted: 4November2020;Published: 20November2020
Abstract: TheShanghaiNewYear’sEvestampedeon31December2014,caused36deathsand47
other injuries, generating attention from around the world. This research aims to explore crowd
aggregationfromtheperspectiveofSinaWeibocheck-indataandevaluatethepotentialofcrowd
detectionbasedonsocialmediadata. WedevelopaframeworkusingWeibocheck-indatainthree
dimensions: theaggregationlevelofcheck-indata, thetopicchangesinpostsandthesentiment
fluctuationsofcitizens. Theresultsshowthatthenumbersofcheck-insinallofShanghaionNew
Years’EveistwicethatofotherdaysandthatMoran’sIreachesapeakonthisdate,implyingaspatial
autocorrelationmode. Additionally,theresultsoftopicmodelingindicatethat72.4%oftheposts
wererelatedtothestampede,reflectingpublicattitudesandviewsonthisincidentfrommultiple
angles. Moreover,sentimentanalysisbasedonWeibopostsillustratesthattheproportionofnegative
postsincreasedbothwhenthestampedeoccurred(40.95%)andafewhoursafterwards(44.33%).
Thisstudydemonstratesthepotentialofusinggeotaggedsocialmediadatatoanalyzepopulation
spatiotemporalactivities,especiallyinemergencies.
Keywords: geographic user-generated content; emergency; crowd aggregation; spatial analysis;
sentimentanalysis
1. Introduction
Alongwiththeadvancesincommunicationandinformationtechnologyandthepopularityof
smartphonesandothermobileterminals,massivequantitiesofsocialmediadataareproducedand
propagated[1–3]. SocialmediasitessuchasTwitter,FacebookandWeiboprovidevenuesforthepublic
toshareopinions,exchangeinsightsandventemotionswithoutintermediariesordelay. Onthesesites,
individuals,organizationsandcommunitiescanshareinformationinrealtimeinthevirtualworldvia
theirpostsandsharingofcontent[4,5]. Therefore,researchersincreasinglyregardsocialmediadataas
anewtypeofdatatostudyhumanbehavioratanunprecedentedscale[6–8].
Amassgathering,whichisatypicalhumanbehavior,isdefinedasaneventattendedbyalarge
crowd of spectators and participants [9,10]. An emergency event at a mass gathering is a sudden,
urgent, and usually unexpected event at a crowd gathering that can very easily become a crowd
disaster. AnexampleofthisistheShanghaiNewYear’sEvestampedeon31December2014,when36
peoplewerekilledandsome47otherswereinjured[4]. Similartomostothercrowddisasters,oneof
themajorreasonsforthistragedywasthatmanagementofficialsincorrectlyestimatedthenumber
anddensityofparticipants,andtheimpactofpsychologicalfactors,suchascrowdmood,wasnot
Int.J.Environ.Res.PublicHealth2020,17,8640;doi:10.3390/ijerph17228640 www.mdpi.com/journal/ijerph

Int.J.Environ.Res.PublicHealth2020,17,8640 2of14
properlyconsidered[4,11,12]. AccordingtoBerlonghi[13],thesafetyofamassgatheringeventlargely
dependsoncrowdmanagement,whichisachallengingtaskbecausebothhumanflowcontroland
psychologicalmonitoringmustbesimultaneouslyconsidered. Humanstampedes,asamajorcause
ofmortalityinmassgatherings,areincompletelyinvestigatedcomplexphenomena,andprevention
strategiesremaininsufficient[14,15].
Alargequantityofsocialmediadatamakesitpossibletodetectemergencyeventsorthestatus
of an assembled crowd. Leveraging social media big data for emergency response and disaster
managementhasattractedconsiderableattention[16–18]. Socialmediadataassociatedwithtemporal
andgeographicalinformationcanrevealhumanbehaviorpatterns[19–21],andhumanemotionchanges
canbereflectedbysocialmediacontent[22–25]. Thus,manyresearchershaveappliedsocialmedia
methodstostudynaturaldisasterssuchasearthquakes[26,27],forestfires[28,29]andfloods[30,31].
Zhengetal.[32]aimedtodetecturbanemergencyeventssuchasfires,fights,andcrashesbasedon
socialmediadatabutdidnotdiscusseventssuchascrowdgatherings,whichweretreatedasaprocess
ratherthananemergency. Inaddition,anincreasingnumberofstudieshaveexploredwaystomonitor
crowdsbypredictingthedailyroutinetrajectoriesofindividuals. However,suchanapproachcannot
detectcrowdanomaliesthatwillleadtocrowddisastersinanemergencybecausecrowdanomalies
aregenerallycausedbyinfrequentcollectiveactivities[11]. Zhouetal.[11]usedbigdatafromthe
Baidumaptoestablishearlywarningsofcrowddisasters;however,theybasedthestudymainlyon
users’querydataanddidnotconsiderusers’emotions. Ngoetal. proposedacrowd-monitoring
framework[33]thatcombinesanemotionalanalysisofTwitterdataandwidely-adoptedcrowdmodels.
Martínez-Castañoetal. proposedaplatformincorporatingahugeamountofsocialmediadatafor
real-timeanalysisoftheincidenceofdepressioninthepopulation. Nevertheless,theseframeworks
might be applicable only for English or Spanish posts, and they do not analyze the influence of
spatiotemporal neighborhoods [34]. In general, most of the literature has focused on the effects
of human activities on relatively extreme types of natural disasters or on daily routine behavior.
Additionally, research on Chinese social media remains rather limited compared with studies of
English-basedserviceslikeTwitterandFacebook.
Weemployedsocialmediabigdatatoidentifypatterns,trendsandassociationsrelatingtothe
2014 Shanghai New Year’s Eve Stampede. Social media data-based approaches have advantages
in accurately and multidimensionally tracking human mobility, reflecting crowd sentiment and
identifyinghumanbehaviorinanemergency. Techniquesincludingspatialautocorrelationanalysis,
topicmodelingandsentimentanalysisintheChinesecontextareappliedinthisresearch. Tothebest
ofourknowledge,theproposedworkisthefirsttostudycrowddetectioninmassgatheringsbasedon
socialmediadatainChinese,withspatiotemporalinformation. Thisworkdemonstratesthepotential
forfurtherapplicationsofdata-drivenemergencyresponseandmanagement.
Thispaperisstructuredasfollows: Section2introducesthestudyarea,experimentaldataand
methodsusedintheresearch. Section3outlinestheresultsofspatialautocorrelation,topicmodeling
and sentiment analysis. Section 4 summarizes contributions and suggests future work. Finally,
Section5drawsaconclusion.
2. Methodology
2.1. StudyCaseDescription
Shanghai,locatedintheYangtzeRiverDeltainthemiddleportionoftheEastChinacoast,hada
population of more than 24 million in 2014. The administrative boundaries of the city are shown
in Figure 1. The Shanghai New Year’s Eve stampede occurred near Chen Yi Plaza on the Bund
on 31 December 2014. Approximately 310,000 people had gathered for the New Year celebration.
Thestampedewasadisasterthatkilled36peopleandinjured49others[4].

Int. J. Environ. Res. Public Health 2020, 17, x 3 of 14
Int.J.Environ.Res.PublicHealth2020,17,8640 3of14
Int. J. Environ. Res. Public Health 2020, 17, x 3 of 14
Figure 1. The Bund and corresponding buffer.
Figure1. TheBundandcorrespondingbuffer.
Figure 1. The Bund and corresponding buffer.
The Bund is a waterfront area in central Shanghai (shown in Figure 1). Centered on Zhongshan
TheBundisawaterfrontareaincentralShanghai(showninFigure1). CenteredonZhongshan
Road T(Ehea sBt-u1n Zdh ios nag wshaatenr fRroonatd a),r etha iisn a creenat rfaalc eSsh athneg hmaoi d(sehronw snk yinsc Fraigpuerres 1o)f. CLuenjiatezrueid i no nt hZeh Ponugdsohnagn
Road (East-1 Zhongshan Road), this area faces the modern skyscrapers of Lujiazui in the Pudong
DRiostardic t(.E Tashte- 1B uZnhdon ugssuhaalnly Rreofaedrs), ttoh tihs ea rbeuai lfdaicnegss tahned m doodckersn a lsoknygs ctrhaips esrtsre otcf hL oufj iraozaudi , itno gtheteh Peru wdoitnhg
District. TheBundusuallyreferstothebuildingsanddocksalongthisstretchofroad,togetherwith
sDomister iacdt.j aTcheen Bt uarneda su. sCuahlelyn rYeif ePrlsa tzoa ,t hlyei bnugi lidni nthges amnidd ddloec kosf athloen Bgu tnhdis, sltinrektsc hto o ft hroe aHd,u taonggepthue rR wivietrh
some adjacent areas. Chen Yi Plaza, lying in the middle of the Bund, links to the Huangpu River
psloamtfoer amd jbayce an tl aarrgeea sa. nCdh esnce Yniic P sltaaziarc, alsyein, gw ihni cthh ea tmtraidcdtelde oaf htuhge eB vuinsdit,o lri nflkosw t,o ctahues iHngu atnhgep hui gRhievsetr
platform by a large and scenic staircase, which attracted a huge visitor flow, causing the highest
ppolpatufolartmio nb yd ean lsaitryg ed uanridn gs ctehnei cN setwai rYcaesaer, cwelheibcrha taiottnr a[c3t5e]d. Ian houugre r evsiesiatrocrh ,f lwowe ,e csataubsliinsgh etdh ea h1i0g-hkemst
populationdensityduringtheNewYearcelebration[35]. Inourresearch,weestablisheda10-km
bpuofpfeurl aztoinoen fdoer nthsiet yB udnudri nags rtehper eNseewnt aYtievaer ocfe ltehber Batuionnd [a3r5e]a. (Isnh oowurn r iens eFairgcuhr,e w 2)e. established a 10-km
bufferzonefortheBundasrepresentativeoftheBundarea(showninFigure2).
buffer zone for the Bund as representative of the Bund area (shown in Figure 2).
Figure 2. Check-in density between 12:00 on 31 December 2014 and 12:00 on 1 January 2015.
FSiugbufireg u2r.e sC(ha–edck)-sihno wdetnhseitsyp abtieatlwdeisetnr ib1u2t:0io0n oonf th3e1 cDheeccke-minbdear ta20d1u4r inagnd31 1D2e:0c0e mobne r12 0Ja14nu12a:r0y0 –21081:050. ,
S3Fu1ibgDfuigerecue rm2e.s b C(earh–2ed0c)k1 s4-hin1o8 w:d0 e0tnh–s2ei 4tsy:p0 0ab,tei1atwlJ adenieusntar ri1by2u2:t00i0o1 n5o 0on:f 0 30th1–e 6 :D0ch0eceaecnmkd-bin1e rJd aa2nt0ua1a 4dr yuar2ni0nd1g 5 13621:: 00D00– e1coe2nm: 010b ,eJrrae n2sp0u1ea4crt yi1v 22e:00ly01.–5.
1S8u:0b0f,i g3u1r eDs e(ac–edm)b sehro w20 1th4 e 1s8p:0a0ti–a2l 4d:0is0t,r i1b uJtaionnu aorfy t h2e0 1c5h e0c:k0-0in–6 d:0a0t aa dnudr i1n gJ a3n1u Daeryce m20b1e5r 62:00104– 1122::0000,–
rA 1e8stp:0ea 0cp , tip 3v1 reo lyD x.i e m ce a m te b l e y r 2 2 0 0 : 1 0 4 0 1 o 8 n :00 3 – 1 24 D :0 e 0 c , e 1 m J b a e n r u , a m ry o r 2 e 01 p 5 e o 0: p 00 le –6 w :00 e re an a d r r 1 iv J i a n n g ua a r t y t h 2 e 01 B 5 u 6 n :0 d 0– t 1 h 2 a :0 n 0, w ere
leaving. There was a continuous flow of visitors onto the platform, and they gradually huddled.
respectively.
AccoArdt ianpgptrootxhimeeastetilmy a2t0io:0n0s ofrno m31t hDeegceomvebrenrm, menotr,et hpeeroepwlee rweearpep arorrxiivminagte layt 1th20e, 0B0u0npde othpalen ownetrhee
lBeauvnidnAgat. tTaaphppeprrreoo xwxiimmasaa tatee lyclyo 2n20t0i:0n:00u0 o,ou1ns6 03f,1l0o 0Dw0e focrefo mmvibse2itr1o,: r0ms0 ootronet 2op2 e:t0ho0ep, lp2e 4law0t,fe0or0re0m af,rr oraimnvdin2 gt2h :0ea0yt ttghorea2 d3B:uu0a0nldlay n thdhua3nd1 d0wl,e0ed0r0.e
Aflercoacmvoirnd2gi3n.: 0gT0 htoue rnteht iewl etahsste imain accotiidnoetninnst ufrooocumcsu trfhlroeewd g. ooFvfi envranislmliyto,ernastt , o2t3nh:te3or5 e,t hwuene drpeel aratpfpoprrermossx,u iamrneadftr eotlhyme 1y2t h0ge,r0ac0dr0ou pwaeldloy,p plheeu oodpndl telheadet .
BtAhucencdbo oradttti onamgp ptoorfo ttxhhieem esastttaeiimlrysa w2ti0oe:0nre0s, k f1rno6om0c,k0 te0hd0e tfgorootvmhee r2ng1mr:o0eu0n nttdo, ,t2hw2e:hr0ei0c w,h 2et4rr0ieg, 0ag0pe0pr erfdoroxtmihme 2ae2tve:e0lyn0 t1tuo2a0 l2,0d30:e00a0 dp aleynodspt la3em1 o0pn,0e t0dh0ee .
fABrousmnsdh 2o 3aw:t0 n0a puinpnrFtoiilxg tiuhmreea itn2e,clitydh ee2n0c:th0 oe0cc, ck1u-6irn0r,e0dd0e.0 nF sfiirntoyamllvy a2,r 1aie:t0 d203 s:ti3og5 n2, i2ufi:n0cda0n,e tr2l 4yp0ro,e0vs0se0ur rtfeirmo fmreo, ma2n2 t:dh00eth cteroo d2we3nd:0s, 0ipt yeaonfrpdol em3 1a10t 8,t0h:00e00
btfoorott2mo4m :203 0o:0fo 0nth u3en1 sttiDla tierhcsee w minebcrieedr ,kenwntoh ocekcnceudthr treoe dstth.a Fem ignpraoellduyne, daot,c w2c3uh:r3irc5eh,d ut,rnwidgaegsre rpaeprdep stashrueer neetv flryeonhmtuig athhl eedr ectrahodawlnyd sa, ttpaoemothppeelred etai.tm Atheses
s(bhsohotwotownmn i noin fF tFihgigeu ursertae 2i2,r sbt h)w.e ecrhee kcnko-icnk deden tsoi ttyh ev agrrioeudn sdig, nwifhiiccahn ttlryig ogveerre dti mthee, eavnedn ttuhea ld deenasditlyy fsrtoamm p1e8d:0e0. Atos
2s4h:0o0w onn i n3 F1 igDuercee m2, bthere, cwhehcekn- inth de esntsaimtyp veadreie odc sciugrnriefdic,a wntalys oavpepra triemnetl,y a nhdig thheer dthenasni tayt froothme r1 8t:i0m0e tso
(2sh4:o0w0 no nin 3F1i gDuerec e2mb)b. er, when the stampede occurred, was apparently higher than at other times
(shown in Figure 2b).

Int.J.Environ.Res.PublicHealth2020,17,8640 4of14
Int. J. Environ. Res. Public Health 2020, 17, x 4 of 14
22..22.. SSiinnaa WWeeiibboo MMiiccrroobblloogg CChheecckk--IInn DDaattaa
SSiinnaa WWeeiibboo isis aa poppouplualra sroscoiacli anletnwetowrkoirnkgin wgewbseitbes iinte CihninCah (ipnoas(spesossisnegs s5i1n6g m5i1l6liomn iallcitoinvea ucstievres
auss eorfs Aasproifl A20p2r0il) 2a0n2d0 )haans dmhaansym siamniylasriimtieilsa rtoit itehset oTwthietteTrw mittiecrrombliocgro. bInlo gad.dInitiaodnd, iWtioenib,oW heaibs obeheans
wbeiednelwy iudseelyd uinse ddiisnasdtiesrass taenrds aenmdeermgeenrgcieensc iiens CinhCinhai ndaude uteo tiotsi tssusfufi ffi ciceinetn tddaatata aavvaailialabbiliiltiyty [[3366––3388]]..
IInnddiivviidduuaall uusesersrsc acnapno sptoasnt eamne regmenecrygeinncnye airn-r enaelatirm-ree,aal ntdimthee, aadnmdi ntihsetr aatdomrsiuntiisltizraettohriss iuntfiolrizmea ttihoins
itnofborromaadtciaosnt wtoa brnroinagdsc,ansot twicaesrnainndgsu, rngoentitcense wansdin uargtiemnte lnyemwasn inne ar. tWimeeolbyt aminaendnethr.e WWee iobbotdaiantaedfr othme
WWeeiibboos dcoaptae fartotmhe WUenibivoesrcsoitpye oaft Hthoen UgnKiovnergsi[t3y9 ]o.f Hong Kong [39].
CChheecckk--iinn WWeeiibbooss,, aaccccoouunnttiinngg ffoorr aapppprrooxxiimmaatteellyy 11%% ooff ppoossttss,, aarree WWeeiibboo ppoossttss wwiitthh ggeeoottaaggss..
CChheecckk--iinnss oonn ssoocciiaall mmeeddiiaa iinnvvoollvvee uusseerrss ccoonnffiirrmmiinngg tthheeiirr llooccaattiioonn aanndd ssaaffeettyy wwhheenn aann iinncciiddeenntt ooccccuurrss
aatt aa ssppeecciifificc llooccaattiioonn [[4400––4422]].. IInn aaddddiittiioonn,, cchheecckk--iinnss ccaann iinnvvoollvvee uusseerrss aauuttoommaattiiccaallllyy sshhaarriinngg tthheeiirr
llooccaattiioonn wwhheenn tthheeyy ttrraannssmmiittm meessssaaggeesso onnw webebsistietses[ 4[34]3.].S SininaaW Weiebioboch cehcekc-kin-ind adtaatian cinlucdluedbeo bthotthy ptyepseosf
olofc laotcioantioinnf oinrfmoramtioanti.oTnh. uTsh,utsh,e thdea tdaactaan cpanro pvridoevigdeeo ggeraopghraicphcoico rcdoionradtienraetceo rredcsoordfsu soefr uascetriv aictiteivsiatineds
athnedc tohnet ecxotnotefxut soefr upsoesrt spoovstesr oavsepr eac isfipcecpiefircio pde.riod.
DDuurriinngg tthhee SShhaanngghhaaii NNeeww YYeeaarr’’ss EEvvee ssttaammppeeddee,, tthhoouussaannddss ooff WWeeiibbooss wweerree ppoosstteedd.. IInn tthhiiss wwoorrkk,,
wwee ccoolllleecctteedda allllW Weiebiobsows withitha lao cloactiaotnioinn Sinh aSnhgahnagih,Caih, iCnhai,nbae,t wbeetewne2e4nD 2e4c eDmecbeemr2b0e1r4 2,a0n1d4,7 anJadn 7u aJarynu20a1ry5
(2o0n1e5 w(oeneek wbeefeokr ebeafnodrea fatnedr tahfeteSrh tahneg ShhaainNgehwai YNeeawr’s YEevaer’sst aEmvep estdaem).pAedftee)r. fiAlftteerri nfgiltdeuripnlgic datueppliocsattse,
p46o,s1t9s3, 4W6,e1i9b3o sWweeibreosu wseedrein utsheed sitnu tdhye. study.
22..33.. PPrrooppoosseedd MMeetthhooddss
TThhee aannaallyyssiiss ffrraammeewwoorrkk uusseedd inin thtihsi spappaepre irs isshsohwonw inn iFnigFuigreu 3re. T3h.eT WheeiWboe icbhoecckh-einck d-iantad iant athiins
rthesisearrecshe awrcehrew aecrqeuaicrqedu ifrreodmfr othme tdhaetad asotaurscoeu rbcye sbeylescetliencgt itnhge tphoeipntosi nwtsitwhiinth SinhaSnhgahnagi hbaeitbweetewne e2n4
D24ecDeemcebmerb 2e0r1240,1 a4n,dan 7d J7anJaunaurya r2y021051. 5W. We efofcoucsu sono nththe echcheeckck-i-nin ddaatata inin SShhaanngghhaaii BBuunndd ffoorr ffuurrtthheerr
iinnvveessttiiggaattiioonn.. TThhee cchheecckk-i-nin ddaattaa ffrroomm 3311 DDeecceemmbbeerr 22001144,, aatt 2200::0000 ttoo 11 JJaannuuaarryy 22001155,, aatt 1122::0000 aarree
aannaallyyzzeedd hhoouurr--bbyy--hhoouurr.. TThhee llooccaattiioonn iinnffoorrmmaattiioonn ffrroomm WWeeiibboo cchheecckk--iinn ddaattaa oovveerr ttiimmee aarree aaggggrreeggaatteedd
ttoo aannalaylyzezet hethteem tpeomraploarnadl sapnadti aslpevatoilaul tioenvoolfutthioens taomf ptehdee ,smtaaminplyedbea,s edmoaninslyp atbiaalsaeudt ooconr rseplaattioianl
aauntaolycosirsrewlaittihonM aonraanly’ssiIs. Twhiteht eMxtocroann’tse nI.t TofhWe teeixbto cpoonsttesnits oafn aWlyezibedo bpyostthse itso apnicalmyzoedde lbinyg thmee ttohpoidc,
mfroomdelwinhgi cmhewtheodde, rfirvoemt ewnhsictahm wpee ddee-rrievlea tteedn tsotapmicpseadned-reidlaetnetdif ytopthices paenrdce indteangteifsyo tfhaen pdertceemnptaogreasl
ochf aanngde tseminptohreaml c.hSaenngteims ienn tthaenma.l ySseinstiismaelnsot aanpaplyliseids itso atlhsoe atepxptlcieodn tteon tthoe fteWxte icboontpeonstt osft Woceaibteog poorisztes
ttoh ecmateignotorifizev ethgermou ipntso, ufilvtiem gartoeulypsd, eutletrimmainteinlyg dtheteeprmericneinntga gthees poefracnednttaegmesp oofr aalncdh taenmgpesorinaln cehgaantgivees
pino sntesg.aIntivoeu rpwosotrsk. ,Inth oisufrr awmoerwk,o trhkisi sfraapmpleiwedotrok aiss saepssptlhieedp troa catsicseaslist ythoef sporcaicatlicmaleidtyia odf astoacfioarl cmroewdida
ddaetteac ftoior ncrionwmda dssetgeactthioenri ning sm.ass gatherings.
Weibo check-in data
Whole Shanghai Large scale Multi-day 2014/12/24 -2015/1/7
Spatial constraints Temporal constraints
2014/12/31 20:00 -
Shanghai Bund Small scale Hour-by-hour 2015/1/1 12:00
Weibo check-in data in Shanghai during stampede
dis c t h r S i e p b c a u k t t i - i a i o n l n s of Moran’s I auto S c p o a rr t e ia la l tion Te W xt e i c b o o n t p e o n s t t s of Topic modeling Ten topics Te W xt e i c b o o n t p e o n s t t s of Se a n n t a i l m ys e is nt Five g s r e o n u t p im s ent
Spatial temporal evolution Percentage and temporal changes of Percentage and temporal
stampede related topics changes of negative posts
FFiigguurree 33.. TThhee ffrraammeewwoorrkk ffoorr aannaallyyzziinngg WWeeiibboo cchheecckk--iinn ddaattaa aassssoocciiaatteedd wwiitthh tthhee SShhaanngghhaaii NNeeww YYeeaarr’’ss
EEvvee ssttaammppeeddee..
2.3.1. Spatial Autocorrelation
Spatial autocorrelation generally describes the correlation among variables considering the
relative position dependence of spatial units [44]. If adjacent units tend to have similar values, a
positive spatial autocorrelation appears, and if adjacent units tend to have different values, a negative

| Int.J.Environ.Res.PublicHealth2020,17,8640 |     |     |     |     | 5of14 |
| ------------------------------------------ | --- | --- | --- | --- | ----- |
2.3.1. SpatialAutocorrelation
Spatialautocorrelationgenerallydescribesthecorrelationamongvariablesconsideringtherelative
position dependence of spatial units [44]. If adjacent units tend to have similar values, a positive
spatial autocorrelation appears, and if adjacent units tend to have different values, a negative
spatialautocorrelationwillappear[45]. Thebasicmeasureofspatialautocorrelationisthespatial
autocorrelationcoefficient.
Moran’sIisthemostcommonindex,definedastheratiobetweenthelocal
andglobalconsistencies,asshowninFormula(1):
(cid:16) (cid:17)
|     |     | (cid:80)n (cid:80)n | (x −x)     | −x  |     |
| --- | --- | ------------------- | ---------- | --- | --- |
|     |     | n i=1               | j=1 w ij i | x j |     |
=
|     |     | I (cid:80)n (cid:80)n | (cid:80)n    |         | (1) |
| --- | --- | --------------------- | ------------ | ------- | --- |
|     |     |                       |              | (x −x)2 |     |
|     |     | i=1                   | j=1 w ij i=1 | i       |     |
where n denotes the number of spatial units, x and x denote the values of the ith and jth units,
i j
xdenotesthemeanofx,andw denotesthespatialweightmatrixbetweentheithand jthunits.
i ij
Inourwork,toquantifythedistributionofcheck-ins,weestablishregulargridstodividethe
(cid:48)×2 (cid:48)
studyareaanddeterminethequantityofcheck-insineachgrid. Thegridsizeis2 . Weregard
eachgridasabasicspatialunittocalculateMoran’sindexI.
2.3.2. TopicModelingandSentimentAnalysisinChinese
Topicmodelingaimsatdiscoveringhiddensemanticinformationorknowledgeinalargeamount
oftextdata. LatentDirichletallocation(LDA),asoneofthemostcommontopicmodels,isagenerative
probabilisticmodelandisspecificallyintendedforusageontextcorpora[46]. Themodelassumes
thatthedocumentisabagofwordsandanalyzesthemaindiscourseinthetextcorpusanddivides
the concurrent words into topics. Latent semantic analysis (LSA) is another important method to
identifytopicsinadatabaseoftext. Inthisresearch,weselectLDAinsteadofLSAbecausethesetwo
methods exhibit highly overlapping topics and LDA outperformed LSA in large test cases [47,48].
Inaddition,LDAhasproveditsadaptabilityforChinesedocuments[49,50],whilerelatedworkwith
LSAislimited.
InLDAmodels,eachdocumentcanberegardedasacollectionoflatenttopics,andeachofthe
topicscanbefurtherillustratedbyasetofkeywords. Specifically,weuseDtodenoteatextcorpus,
whichisanassemblyofdocuments,andN D todenotethenumberofdocumentsinD;Visasetof
wordsindocuments, andN isthenumberofwords; N isthenumberoftopics. Thegeneration
|     | V   |     |     | T   |     |
| --- | --- | --- | --- | --- | --- |
processoftheLDAmodelisasAlgorithm1[51,52].
Algorithm1TheGenerationProcessoftheLDAModel
foralltopicsk∈[1,N
]
|     | T   | →   |     |     |     |
| --- | --- | --- | --- | --- | --- |
→
| chooseaworddistribution | ϕ   | ∼dirichlet(β) |     |     |     |
| ----------------------- | --- | ------------- | --- | --- | --- |
k
| forallthedocumentsd∈[1,N |     | ]   |     |     |     |
| ------------------------ | --- | --- | --- | --- | --- |
D
|     | →   | →   |     |     |     |
| --- | --- | --- | --- | --- | --- |
θ ∼dirichlet(α)
| chooseatopicdistribution    | d              |                  |     |     |     |
| --------------------------- | -------------- | ---------------- | --- | --- | --- |
| forwordn∈[1,N ]             |                |                  |     |     |     |
| d                           |                |                  | →   |     |     |
| choosethetopicofthenthword: |                | Z ∼Multinomial(θ | )   |     |     |
|                             |                | d,n              | d   |     |     |
| choosethenthword:           | ∼Multinomial(ϕ | →                |     |     |     |
|                             | W              | )                |     |     |     |
|                             | d,n            | Zd,n             |     |     |     |
→
→
Inthisprocedure,ϕ istheworddistributionfortopick;θ isthetopicdistributionfordocument
| →   | k   |     |     | d   |     |
| --- | --- | --- | --- | --- | --- |
→
d. α and β arethepriorparametersforthetopic-worddistributionandtheDirichletdocument-topic.
| Z isthetopicofthenthwordindocumentd;W |     |     | isthenthword. |     |     |
| ------------------------------------- | --- | --- | ------------- | --- | --- |
| d,n                                   |     |     | d,n           |     |     |
Weselecttheopen-sourcetoolkitsJiebaandGensimforChinesetextsegmentationandfaster
implementationofLDA,respectively. ThesetoolkitsarebasedonHoffman[53],allowingbothLDA
modelestimationfromatrainingcorpusandinferenceoftopicdistribution. Asaresult,theprobability

Int.J.Environ.Res.PublicHealth2020,17,8640 6of14
distributionofeachWeibopostassociatedwiththetop10topicsiscomputedandrescaled. Inthis
work,wechoosethetopicthathasthemaximumprobabilityastheWeibotopic.
Sentiment analysis is a natural language processing (NLP) task involving the computational
treatmentofopinions,sentimentsandsubjectivityintext[54–56]. Inthisresearch,weusetheBosonNLP
toolkitwithanenginethatusestheWeibocorpusforannotationandtraining. TheBosonNLPtoolkit
pInrto. Jv. Eidnevisroan.s Reens.t iPmubelinc tHaeanltahl y20s2i0s, a17p, px li cationprogramminginterface(API)especiallyforWeibodat6a o.f 14
3. Results and Discussion
3. ResultsandDiscussion
33..11.. RReessuullttss ooff SSppaattiiaall AAuuttooccoorrrreellaattiioonn
WWee ccaallccuullaatteedd tthhee nnuummbbeerr ooff cchheecckk--iinnss iinn SShhaanngghhaaii aanndd nneeaarr tthhee BBuunndd eeaacchh ddaayy ffrroomm oonnee wweeeekk
bbeeffoorree ttoo oonnee wweeeekk aafftteerr tthhees sttaammppeeddee( (ffrroomm2 244D Deecceemmbbeerr2 200114,4t, oto7 7J aJnanuuarayry2 021051)5,)a, sassh sohwownnin inF iFgiugruer4e.
T4.h Tehreed relidn elinine Finig uFrigeu5reil l5u sitllruastetrsattheas ttthhaet nthuem nbuemrobfecrh oefc kch-iencski-ninSsh iann Sghhaanigfrhoami f3r1omD e3c1e mDbeecrem20b1e4r,
t2o0114,J aton u1 aJraynu2a0r1y5 2(0th15e (ttihmee tiomfet hoef tdhies adsistears)tewr)a wsaasl malomstosttw towoti mtimesesth theep peeaakkv vaalluuee aatt ootthheerr ttiimmeess..
AAddddiittiioonnaallllyy,, tthhee bblluuee lliinnee,, wwhhiicchh rreepprreesseennttss tthhee nnuummbbeerr ooff cchheecckk--iinnss aarroouunndd tthhee BBuunndd,, sshhoowwss tthhaatt
tthheerree wwaass aap peeaakki ninW Weiebiobsosd udruinrigngth tehde isdaisstaesrtepre prieordio.dF.u Frtuhretrhmeromreo,rbeo, tbhotthhe trheed rleinde lianned atnhde bthluee blliunee
slihnoew shtohwat tthhaet nthuem nbuemrobferc hoef cckh-eincks-oinns Nonew NeYwea Yr’esaEr’vse Eivne2 i0n1 240a1p4p aaprpenartelyntelxyc eexecdeeeddethde thneu mnubmerboerf
cohf ecchke-cikn-sinosn oCnh CrihstrmistamsDasa Dy.ay.
Figure4. Thenumberofcheck-insinShanghaiandneartheBund.
Figure 4. The number of check-ins in Shanghai and near the Bund.
Figure 5. Moran’s I in Shanghai and near the Bund.

Int. J. Environ. Res. Public Health 2020, 17, x 6 of 14
3. Results and Discussion
3.1. Results of Spatial Autocorrelation
We calculated the number of check-ins in Shanghai and near the Bund each day from one week
before to one week after the stampede (from 24 December 2014, to 7 January 2015), as shown in Figure
4. The red line in Figure 5 illustrates that the number of check-ins in Shanghai from 31 December
2014, to 1 January 2015 (the time of the disaster) was almost two times the peak value at other times.
Additionally, the blue line, which represents the number of check-ins around the Bund, shows that
there was a peak in Weibos during the disaster period. Furthermore, both the red line and the blue
line show that the number of check-ins on New Year’s Eve in 2014 apparently exceeded the number
of check-ins on Christmas Day.
Int.J.Environ.Res.PublicHealth2020,17,8640 7of14
Figure 4. The number of check-ins in Shanghai and near the Bund.
Figure5. Moran’sIinShanghaiandneartheBund.
Int. J. Environ. Res. Public Health 2020, 17, xF i gure 5. Moran’s I in Shanghai and near the Bund. 7 of 14
BBaasesded ono nthteh meemtheotdh oind SienctSioenct 2io.3n, w2.e3 c,awlceulcaatlec MuloartaenM’s oI rfoarn t’hseI nfourmtbheer nouf cmhebcekr-ionfs cahnedc kpl-oint sandplot
tthhee ccoorrrerespsponodnidnign dgisdtrisibtruitbiounti oovneor vtiemret.i Amse s.hAowsnsh ino wFinguinre F5i,g thuer ere5d, ltihnee rise dMloirnaen’iss IM ino Srhaann’sghIaini, Shanghai,
wwiitthh aann aavvereargaeg veavluaelu oef o0.f6001.6. 0T1h.eT dhisetrdibisuttrioibnu otfi ocnheocfk-cihnse cdkis-pinlasyds isstprolanygs spstartoianl gaustpoactoirarlealautitoonc orrelation
wwiitthh tthhee mmuunniicciippaall ssccaallee.. IInn aaddddiittiioonn, ,wwee ccaann oobbsseerrvvee sseevveerraall hhiigghh--ssppaattiiaall aaggggrreeggaatitoionn aarreeaass iinn Shanghai.
Shanghai. In particular, as indicated by the red line, the peak value of Moran’s I appeared on 1
Inparticular,asindicatedbytheredline,thepeakvalueofMoran’sIappearedon1January2015.
January 2015. Combined with Figure 5, which shows a peak in the number of check-ins, we can
CombinedwithFigure5,whichshowsapeakinthenumberofcheck-ins,wecanconcludethatthe
conclude that the population density on New Year’s Eve was higher than at other times.
populationdensityonNewYear’sEvewashigherthanatothertimes.
The blue line in Figure 6 shows Moran’s I around the Bund, from which we can conclude that
ThebluelineinFigure6showsMoran’sIaroundtheBund,fromwhichwecanconcludethat
there was considerable spatial aggregation in the Bund area (the average value of Moran’s I was
gthreearteerw thaasnc 0o)n, bsuidt ethraisb fliendsipnagt iias lnaogt agsr eogbavtioiouns ains ththaet aBt uthned maurneiaci(ptahle scaavlee.r Hagoewevvaelru, eMoofraMn’os rIa n’s I was
ognr eNateewr tYheaanr’s0 )E,vbeu wttahs iaspfipnadreinntglyi shingohtera sthoabnv tihoeu isnadsexth vaatluaetst hoen mthue ndiacyips ablesfocrael ea.nHd oawfteerv tehre, Moran’sI
sotnamNpeewde,Y aesa wr’esll Eavs ethwe aavsearapgpea vraelnutel yof hthige hbeluret hlinane. the index values on the days before and after the
stampede,aswellastheaveragevalueoftheblueline.
Figure6. Contributionsoftentopicstothepercentageofeachclass.
Figure 6. Contributions of ten topics to the percentage of each class.
In general, Moran’s I is higher for festivals and on weekends, suggesting that crowd spatial
aggregation is more likely to occur on non-workdays. Combined with the crowd anomaly shown in
Figure 4, we can intuitively detect the crowd flow and spatial aggregation distribution by analyzing
the number and Moran’s I of check-ins.
3.2. Results of Topic Modeling
We extracted the posts made in the Bund area from 31 December 2014, at 18:00:00 to 1 January
2015, at 12:00:00 for topic modeling. In the preprocessing stage, we removed words related to the
topic “happy New Year,” which were dominant at this special event and could potentially influence
the topic modeling results. After preprocessing, 1280 posts were deemed valid and used to extract
topics. To avoid a high degree of similarity between topics, while maintaining the clarity of each
topic, we set the number of topics to 10. We defined a topic to be related to the stampede if at least
one of the most frequent keywords was related to a crowd, stampede, or mass gathering. Seven of
the 10 topics are related to the studied stampede, accounting for 72.4% of all posts. The topics are as
follows.

Int.J.Environ.Res.PublicHealth2020,17,8640 8of14
In general, Moran’s I is higher for festivals and on weekends, suggesting that crowd spatial
aggregationismorelikelytooccuronnon-workdays. Combinedwiththecrowdanomalyshownin
Figure4,wecanintuitivelydetectthecrowdflowandspatialaggregationdistributionbyanalyzing
thenumberandMoran’sIofcheck-ins.
3.2. ResultsofTopicModeling
WeextractedthepostsmadeintheBundareafrom31December2014,at18:00:00to1January2015,
at12:00:00fortopicmodeling. Inthepreprocessingstage, weremovedwordsrelatedtothetopic
“happyNewYear,”whichweredominantatthisspecialeventandcouldpotentiallyinfluencethe
topicmodelingresults. Afterpreprocessing,1280postsweredeemedvalidandusedtoextracttopics.
Toavoidahighdegreeofsimilaritybetweentopics,whilemaintainingtheclarityofeachtopic,weset
thenumberoftopicsto10. Wedefinedatopictoberelatedtothestampedeifatleastoneofthemost
frequentkeywordswasrelatedtoacrowd,stampede,ormassgathering. Sevenofthe10topicsare
relatedtothestudiedstampede,accountingfor72.4%ofallposts. Thetopicsareasfollows.
Topic1: TherewasastampedeinShanghaiBund,IwasfortunatethatImissedityesterday.
Topic2: Hello,ShanghaiBund. Therearemanypeoplewalkinghere.
Topic3: Wearehavingfunamongmanypeople.
Topic 4: Good morning everybody. Wish you good luck. I feel blessed that I stayed with
familyyesterday.
Topic5: Istillfeelhappydespitethecoldwave.
Topic6: Happydaysarecomingwithaverynicebreakfast.
Topic7: Iwillstartworkinghardfromtheearlymorning.
Topic8: Sharingsongsforthedead. Maythedeadrestinpeace.
Topic9: Manypeoplediedtonight. Weshouldstaycalminmassgatherings.
Topic10: Hopingthedeadfromthestampederestinpeace.
Theextracted10topicscanbedividedintofourclasses,andthepercentageofeachclassisshown
inFigure6. ThefirstclassincludesTopic2,Topic3andTopic9,whichmainlyexpresscomplaints
aboutthehugecrowdsaroundtheBund. Thekeywordsforthesetopicsare“hugecrowd”,“Bund”
and“death.”Thepostsassociatedwiththesetopicsaccountfor30.1%ofallposts. Thesecondclass
contains Topic 1 and Topic 4, and a common theme is people expressing relief about not going to
the Bund. “Stampede”, “gloat” and “being alive” are words appearing frequently in these topics,
and24.3%ofthepostsareassociatedwithsuchtopics. Thethirdclassinvolvesblessingsandincludes
Topic7andTopic10. Themostimportantwordsforthesetopicsare“restinpeace”and“prayforthe
deceasedandinjured.”Postsassociatedwiththesetopicsaccountforonly18.1%ofallposts. Therest
ofthetopicsarenotrelatedtothestampede,includingTopic5,Topic6,andTopic8.
Figure7showstheusagefrequencyofeachclassineachhourfrom31December2014at18:00:00
to 1 January 2015 at 12:00:00. The line chart in Figure 7 shows the number of check-ins in each
hour. AsshowninFigure7,omittingthreehours(1January20154:00–7:00)withveryfewcheck-ins,
theproportionofthefirstclassfrom31Decemberat20:00to1Januaryat3:00was31.77%,higherthan
thoseatothertimes. Theproportionofthefirstclassfrom1January2014,at1:00to1January2015,
at2:00wasthehighest,reaching44.73%. Thus,peoplecomplainedaboutcrowdingbeginningat20:00,
whichbasicallymatchestheprocessdescribedinthereport[4]. Forthesecondclass,theproportion
ofpostswashigherafter1Januaryat7:00thanon31December,suggestingthatmostpeopletalked
abouttheabsenceofcelebrationaroundtheBundthedayaftertheevent. Forthecheck-indataoutside
theBundinShanghai,onlyonetopicisrelatedtothestampede. Thislowproportionalsoreflectsthe
significantspatialautocorrelationcharacteristicsofthestampedebasedoncheck-indata.

Int. J. Environ. Res. Public Health 2020, 17, x 8 of 14
Topic 1: There was a stampede in Shanghai Bund, I was fortunate that I missed it yesterday.
Topic 2: Hello, Shanghai Bund. There are many people walking here.
Topic 3: We are having fun among many people.
Topic 4: Good morning everybody. Wish you good luck. I feel blessed that I stayed with family
yesterday.
Topic 5: I still feel happy despite the cold wave.
Topic 6: Happy days are coming with a very nice breakfast.
Topic 8: I will start working hard from the early morning.
Topic 7: Sharing songs for the dead. May the dead rest in peace.
Topic 9: Many people died tonight. We should stay calm in mass gatherings.
Topic 10: Hoping the dead from the stampede rest in peace.
The extracted 10 topics can be divided into four classes, and the percentage of each class is shown
in Figure 6. The first class includes Topic 2, Topic 3 and Topic 9, which mainly express complaints
about the huge crowds around the Bund. The key words for these topics are “huge crowd”, “Bund”
and “death.” The posts associated with these topics account for 30.1% of all posts. The second class
contains Topic 1 and Topic 4, and a common theme is people expressing relief about not going to the
Bund. “Stampede”, “gloat” and “being alive” are words appearing frequently in these topics, and
24.3% of the posts are associated with such topics. The third class involves blessings and includes
Topic 7 and Topic 10. The most important words for these topics are “rest in peace” and “pray for the
deceased and injured.” Posts associated with these topics account for only 18.1% of all posts. The rest
of the topics are not related to the stampede, including Topic 5, Topic 6, and Topic 8.
Figure 7 shows the usage frequency of each class in each hour from 31 December 2014 at 18:00:00
to 1 January 2015 at 12:00:00. The line chart in Figure 7 shows the number of check-ins in each hour.
As shown in Figure 7, omitting three hours (1 January 2015 4:00–7:00) with very few check-ins, the
proportion of the first class from 31 December at 20:00 to 1 January at 3:00 was 31.77%, higher than
those at other times. The proportion of the first class from 1 January 2014, at 1:00 to 1 January 2015,
at 2:00 was the highest, reaching 44.73%. Thus, people complained about crowding beginning at
20:00, which basically matches the process described in the report [4]. For the second class, the
proportion of posts was higher after 1 January at 7:00 than on 31 December, suggesting that most
people talked about the absence of celebration around the Bund the day after the event. For the check-
in data outside the Bund in Shanghai, only one topic is related to the stampede. This low proportion
also reflects the significant spatial autocorrelation characteristics of the stampede based on check-in
Int.J.Environ.Res.PublicHealth2020,17,8640 9of14
data.
Int. J. FEingvuirroen7. R.eUs.s Paugbelifcr eHqeualethn c2y02o0f, e1a7,c xh c lassfrom31December2014at18:00:00to1January2015,at12:00:00.9 of 14
Figure 7. Usage frequency of each class from 31 December 2014 at 18:00:00 to 1 January 2015, at
33.3.3.. RR1ee2ssu:u0ll0tts:s0 o0of.f SSeennttiimmeenntt AAnnaallyyssiiss
IInn oouurr rreesseeaarrcchh,, wwee ccaallccuullaattee aa ssccoorree bbeettwweeeenn 00 aanndd 11 fofor reaecahc hpopsots ftrformom 313 1DeDceecmembebr e2r021041, 4a,t
a1t81:080:0:000:0 t0o t1o J1anJaunaurya r2y01250,1 a5t, 1a2t:1020::0000: 0a0roaurnodu nthdet hBeunBdu.n Ad .hAighh isgchorsec oinrediicnadteicsa at epsoasiptiovsei tpivoestp, oanstd,
avnidcev viceersvae. rFsoar. cFoonrvceonniveennciee innc edeintedrmeteinrmingin cinhgancgheasn igne sseinntsimenetnimt, ewnet, dwiveiddiev tihdee stehnetsimenetnimt secnotrsec ionrteo
ifnitvoe figvreougprosu wpsitwh iatnh ainnteinrvtearlv oafl o0f.20. .2G.rGouropu 1p i1nicnluclduedse sscsocroerse sbbetewtweeenen 00 aanndd 00..22,, wwhhiicchh iiss tthhee ggrroouupp
wwitihtht htheem mosotsnt engeagtaivtievsee snetnimtiemnet;nGt; rGouropu5pi n5c ilnucdleusdsecso rsecsorbeest wbeeetwne0e.8n a0n.8d a1n,wd h1i,c whhisicthhe isg rtohuep gwroiuthp
twheitmh othset pmoosistti vpeossietnivtiem seenntt.iment.
TThhee hhiissttooggrraamm iinn FFiigguurree 88 sshhoowwss tthhee uussaaggee ffrreeqquueennccyy ooff eeaacchh ggrroouupp iinn eeaacchh hhoouurr,, aanndd tthhee lliinnee
cchhaarrtt sshhoowwss tthhee nnuummbbeerr ooff cchheecckk--iinnss iinn eeaacchhh hoouurr.. EExxcclluuddiinngg tthhee tthhrreeee hhoouurrss ((11 JJaannuuaarryy 22001155 ffrroomm
44:0:000––77:0:000))w witihthv veeryryf efewwc chheeckck-i-nins,sw, weec acnanc oconnclculuddeeth tahtatth tehep rporpooprotriotinono fonf engeagtaivtievsee snetnimtimenetn(tG (rGoruopu1p
a1n adnGdr Gouropu2p) i2n)c irnecarseeadseind tiwn otwpoe rpioedriso:dfsro: fmro3m1 D31e cDeemcebmerbaetr2 a0t: 0200:t0o01 toJa 1n uJaanruyaarty2 a:0t0 2(:0400 .(9450%.9)5a%n)d aonnd
1oJna n1u Jaarnyufarorym f1r0o:m00 1to0:1020: 0t0o (1424:.0303 %(4)4..T3h3%efi).r sTthpee rfiiorsdt wpearsiowdh ewnatsh ewshtaemn ptheed estoacmcuprerdede .oIcncaudrrdeidti.o nIn,
Gardoduiptio3na, cGcorouunpte 3d afcocroaumntiendo rfoprr ao pmoirntioorn porfoppoosrttsiodnu orfi npgosthtse deuvreinntg, stuhge geevsetnintg, stuhgagtepsetoinpgle thshata rpeedopanle
asphpaareredn tanse naptipmaernentti nscelnintaimtioennt. Finocrlicnoamtipoanr. isFoonr, cthoemppraorpisoornti,o tnhoe fpnreogpaotirvtieonse notfi mneegnatt(iGver osuepnt1imanendt
G(Groruopup2 )1f aronmd G31roDuepc e2m) fbroerma t311 8D:0e0cetom3b1erD aetc e1m8:0b0e rtoa t3210 D:0e0ceism2b7e.8r3 a%t .20:00 is 27.83%.
Figure8.Usagefrequencyofeachgroupfrom31December2014at18:00:00to1January2015at12:00:00.
Figure 8. Usage frequency of each group from 31 December 2014 at 18:00:00 to 1 January 2015 at
4. Dis1c2u:0s0s:i0o0n.
4. DiIsncuthsissiosntu dy, we propose an innovative framework from two dimensions of Weibo check-in
data,geographicattributesandblogcontent,toexploretheapplicationofgeotaggedsocialmedia
In this study, we propose an innovative framework from two dimensions of Weibo check-in
dataincrowddetection. Socialmediadatahaveoutstandingadvantagesintrackingcrowdchange.
data, geographic attributes and blog content, to explore the application of geotagged social media
data in crowd detection. Social media data have outstanding advantages in tracking crowd change.
This study demonstrates the potential of using geotagged social media data for analyzing population
spatiotemporal activities, especially in emergencies.
(1) First, social media data are not limited by sparse sensor coverage. For example, in this study,
only Weibo check-in data are used. Everyone in the stream is aware of the entire event timeline
through the timestamp, geographic location, and semantic information in the social media data.
Thus, processes such as event feedback do not require additional sensors or costs.
(2) Second, social media data are real-time data. The Weibo check-in data used in this paper can
reveal the aggregation situation of the crowd in near-real time.
Social media data can be obtained in real time through the API provided by the social media
operator. At the hourly and daily scales, social media data have proved effective for detecting
anomalies in real time [57].
(3) Finally, social media data can be used in multidimensional analyses. For example, Weibo check-
in data provide multiple features, such as space, time, and semantic features, to comprehensively
analyze crowd change. Notably, the analysis of Weibo posts reflects the influence of user

Int.J.Environ.Res.PublicHealth2020,17,8640 10of14
Thisstudydemonstratesthepotentialofusinggeotaggedsocialmediadataforanalyzingpopulation
spatiotemporalactivities,especiallyinemergencies.
(1) First,socialmediadataarenotlimitedbysparsesensorcoverage. Forexample,inthisstudy,
onlyWeibocheck-indataareused. Everyoneinthestreamisawareoftheentireeventtimeline
throughthetimestamp,geographiclocation,andsemanticinformationinthesocialmediadata.
Thus,processessuchaseventfeedbackdonotrequireadditionalsensorsorcosts.
(2) Second,socialmediadataarereal-timedata. TheWeibocheck-indatausedinthispapercan
revealtheaggregationsituationofthecrowdinnear-realtime.
SocialmediadatacanbeobtainedinrealtimethroughtheAPIprovidedbythesocialmedia
operator. Atthehourlyanddailyscales,socialmediadatahaveprovedeffectivefordetectinganomalies
inrealtime[57].
(3) Finally,socialmediadatacanbeusedinmultidimensionalanalyses. Forexample,Weibocheck-in
dataprovidemultiplefeatures,suchasspace,time,andsemanticfeatures,tocomprehensively
analyze crowd change. Notably, the analysis of Weibo posts reflects the influence of user
psychologyandactivitiesbeforeandafterthestampede. Performingsuchtasksisdifficultbased
onvideocrowddetection[58]andmobilephonecrowddetection[59]. Socialmediadatacan
provideanewperspectiveforcrowdgatheringdetection.
Based on these characteristics, social media data, especially geotagged social media data,
can provide different dimensions for crowd detection and help the relevant government entities
makegooddecisions.
However,theapplicationofsocialmediadataincrowddetectionstillretainssomechallengesand
requiresfurtherresearch. Themainpointsareasfollows.
(1) Improveddata-filteringmethodsandmorepowerfulNLPmodelsareneededtoimprovethe
accuracyoftheresults.
(2) ThisresearchconsidersonlyWeibopostsandcheck-insanddoesnotincludeWeibocomments.
Inthefuture,wecanaddWeibocommentdataandrelationshipchaininformationfromcomments
to the analysis. For example, the impact range of the stampede event can be evaluated in
combinationwiththecomments. Incasesofdisasterrecovery,thisapproachcanenablemore
in-depthanalysisoftheeventprocess.
(3) Toefficientlyextractrelevantuserinformationandclassifymicroblogusers,thecurrentframework
doesnottakeuserpreferencesintoaccount. Infuturework,thefeaturesofdifferentuserscanbe
extractedbyusingmodels,assigningdifferentweightstoWeibosorinputfeaturesdirectlyinan
NLPmodelasparameters,andeliminatingbiasassociatedwithuserpreferencesinsocialmedia.
5. Conclusions
Inthispaper,weanalyzedthecrowdaggregationlevel,topicchangesandsentimentchangesof
acrowdbasedonWeibocheck-indatafromthe2014ShanghaiNewYear’sEvestampede. Forthis
purpose, we introduced Moran’s I in spatial autocorrelation analysis to quantitatively reflect the
aggregationlevelandperformedananalysisofpostsinChinesetorevealthepsychologicalchangesof
usersinthecrowd. Inaddition,weestablisheda10-kmbufferzonefortheBundandconsequently
differentiatedthestudyareafromthegreaterShanghaiareaandtheBundareaforanalysispurposes.
Inaddition, wedividedthestudyareaintoequivalentgridstocalculateMoran’sindexI.Wealso
consideredchangesinagiventimeperiod—fromaweekbeforetoaweekaftertheevent—toexamine
people’sreactionsintimeandspace.
Thefindingsofthisstudyareasfollows. First,combinedwiththenumberofcheck-ins,Moran’sI
canrevealthecrowdaggregationlevel. Thecasestudyshowsthatahighindexwithanunusualnumber
ofcheck-inssuggeststhatamassgatheringhaslikelyoccurred. Inthiscase,wecanquantitatively

Int.J.Environ.Res.PublicHealth2020,17,8640 11of14
detect the crowd flow and spatial aggregation distribution by calculating Moran’s I of check-ins.
Second,theresultsoftopicmodelingshowthattheproportionofthecrowdthatcomplainedabout
the huge crowds in the Bund area increased beginning 31 December at 20:00 and remained at a
high level until 1 January at 3:00. Moreover, topics about the absence of celebration increased in
proportionat7:00on1January. Finally,sentimentanalysisbasedonthepostsindicatedthatpeople
withnegativesentimentsweremostactivefrom31Decemberat20:00to1Januaryat2:00(whenthe
stampedeoccurred). Inaddition, theresultsdemonstratethat, duringtheevent, peoplegenerally
showedanapparentsentimentalinclination. Webelievethatthehugeflowsofpeopleandthearrival
ofthenewyeartriggeredcrowding,whichledtobothcomplaintsandcelebration.
Theresultsshowthatitisfeasibletodetectcrowdaggregationbysocialmediadata. Ontheone
hand,thegeographicalattributesofsocialmediacandirectlyreflectchangesintheflowofpeopleover
time;ontheotherhand,throughanalysisofWeiboposts,theeffectsofpeople’spsychologicalstates
beforeandafteranincidentcanbeidentified. Webelievethattheproposedframeworkwillbefurther
appliedindata-drivenemergencyresponseandmanagement. Timelycollecteddataviasocialmedia
withgeotagsfromcellphoneswasusedtoderiveareal-timepopulationdistributionmapandits
spatiotemporallychangingmode. Suchmassiveaccurateandmultidimensionalpositioningdatacan
beusedtosupervisetheflowdirectionofcrowds,controltraffic,evacuatecrowdsandrescuewounded
individuals. Additionally,usingnaturallanguage-processingmethodstoidentifypeople’semotionsin
emergenciesusingsocialmediadatawillaidinprovidingmentalhealthcaretohelppeopleovercome
difficultiesandrecoverfromthedisasters. Althoughgeneralpatternscanbereflectedbysocialmedia
data,therearestillchallengesinassessingthepsychologicalstatusofapopulationwithhighprecision.
Thisisanopenquestionindata-drivenemergencyresponseandmanagement.
AuthorContributions: Conceptualization, J.D.; Datacuration, J.D.andW.Z.; Formalanalysis, J.D.; Funding
acquisition, C.C.; Investigation, J.D.; Methodology, J.D. and W.Z.; Project administration, C.C.; Resources,
C.C.;Supervision,W.Z.andC.C.;Validation,J.D.,W.Z.andC.C.;Visualization,J.D.;Writing—originaldraft,
J.D.; Writing—review&editing,J.D.andW.Z.Allauthorshavereadandagreedtothepublishedversionof
themanuscript.
Funding: This research was funded by the “National Key Research and Development Program of China
(GrantNos.2018YFB0505300and2017YFB0503703)”andthe“StrategicPriorityResearchProgramoftheChinese
AcademyofSciences(GrantNo. XDA19090102)”.
ConflictsofInterest: Theauthorsdeclarenoconflictofinterest.
References
1. Young, S.D. Behavioral insights on big data: Using social media for predicting biomedical outcomes.
TrendsMicrobiol. 2014,22,601–602. [CrossRef][PubMed]
2. Xiang,Z.;Gretzel,U.Roleofsocialmediainonlinetravelinformationsearch. Tour. Manag. 2010,31,179–188.
[CrossRef]
3. Asur,S.;Huberman,B.A.Predictingthefuturewithsocialmedia. InProceedingsoftheIEEE/WIC/ACM
International Conference on Web Intelligence and Intelligent Agent Technology, Toronto, ON, Canada,
31August–3September2010.
4. Brynielsson, J.; Johansson, F.; Jonsson, C.; Westling, A. Emotion classification of social media posts for
estimating people’s reactions to communicated alert messages during crises. Secur. Inform. 2014, 3, 7.
[CrossRef]
5. He, S.; Zheng, X.; Zeng, D.; Luo, C.; Zhang, Z. Exploring entrainment patterns of human emotion in
socialmedia. PLoSONE2016,11,e0150630. [CrossRef][PubMed]
6. Ruths,D.;Pfeffer,J.Socialmediaforlargestudiesofbehavior. Science2014,346,1063–1064. [CrossRef]
[PubMed]
7. Tyshchuk,Y.;Wallace,W.A.Modelinghumanbehavioronsocialmediainresponsetosignificantevents.
IEEETrans. Comput. Soc. Syst. 2018,5,444–457. [CrossRef]
8. Tyshchuk,Y.ModelingHumanBehaviorintheContextofSocialMediaduringExtremeEventsCausedby
NaturalHazards. PhDThesis,FacultyofRensselaerPolytechnicInstitute,NewYork,NY,USA,2015.

Int.J.Environ.Res.PublicHealth2020,17,8640 12of14
9. Arbon,P.Thedevelopmentofconceptualmodelsformass-gatheringhealth. Prehosp. DisasterMed. 2004,
19,208–212. [CrossRef]
10. Johansson,A.;Batty,M.;Hayashi,K.;AlBar,O.;Marcozzi,D.;AMemish,Z.Crowdandenvironmental
managementduringmassgatherings. LancetInfect. Dis. 2012,12,150–156. [CrossRef]
11. Zhou,J.;Pei,H.;Wu,H.EarlywarningofhumancrowdsbasedonquerydatafromBaidumaps:Analysisbased
onShanghaistampede.InBigDataSupport.ofUrban.PlanningandManagement;Springer:Cham,Switzerland,
2018;pp.19–41.
12. Pretorius,M.;Gwynne,S.;Galea,E.R.Largecrowdmodelling:AnanalysisoftheDuisburgLoveParadedisaster.
FireMater.2015,39,301–322. [CrossRef]
13. Berlonghi,A.E.Understandingandplanningfordifferentspectatorcrowds. Saf. Sci. 1995,18,239–247.
[CrossRef]
14. De Almeida, M.M.; Von Schreeb, J. Human stampedes: An updated review of current literature.
Prehosp.DisasterMed. 2018,34,82–88. [CrossRef][PubMed]
15. Cheng, Z.; Lu, J.; Zhao, Y. Pedestrian evacuation risk assessment of subway station under large-scale
sportactivity. Int. J.Environ. Res. PublicHealth2020,17,3844. [CrossRef][PubMed]
16. Song, X.; Zhang, H.; Akerkar, R.A.; Huang, H.; Guo, S.; Zhong, L.; Ji, Y.; Opdahl, A.L.; Purohit, H.;
Skupin, A.; et al. Big data and emergency management: Concepts, methodologies, and applications.
IEEETrans. BigData2020. [CrossRef]
17. Xia,T.;Song,X.;Zhang,H.;Song,X.;Kanasugi,H.;Shibasaki,R.Measuringspatio-temporalaccessibilityto
emergencymedicalservicesthroughbigGPSdata. HealthPlace2019,56,53–62. [CrossRef][PubMed]
18. Dai,D.;Wang,R.Space-timesurveillanceofnegativeemotionsafterconsecutiveterroristattacksinLondon.
Int. J.Environ. Res. PublicHealth2020,17,4000. [CrossRef][PubMed]
19. Yin,Z.;Cao,L.;Han,J.;Luo,J.;Huang,T.Diversifiedtrajectorypatternrankingingeo-taggedsocialmedia.
InProceedingsofthe11thSIAMInternationalConferenceonDataMining,Mesa,AZ,USA,28–30April2011.
20. Fujisaka, T.; Lee, R.; Sumiya, K. Discovery of user behavior patterns from geo-tagged micro-blogs.
In Proceedings of the 4th International Conference on Uniquitous Information Management and
Communication,Suwon,Korea,14–15January2010.
21. Hasan, S.; Zhan, X.; Ukkusuri, S.V. Understanding urban human activity and mobility patterns using
large-scale location-based data from online social media. In Proceedings of the 19th ACM SIGKDD
InternationalWorkshoponUrbanComputing,Chicago,IL,USA,11August2013.
22. Ceron,A.;Curini,L.;Iacus,S.M.;Porro,G.Everytweetcounts? Howsentimentanalysisofsocialmedia
can improve our knowledge of citizens’ political preferences with an application to Italy and France.
NewMediaSoc. 2013,16,340–358. [CrossRef]
23. Yu,Y.;Duan,W.;Cao,Q.Theimpactofsocialandconventionalmediaonfirmequityvalue: Asentiment
analysisapproach. Decis. SupportSyst. 2013,55,919–926. [CrossRef]
24. Xia,R.;Jiang,J.;He,H.Distantlysupervisedlifelonglearningforlarge-scalesocialmediasentimentanalysis.
IEEETrans. Affect. Comput. 2017,8,480–491. [CrossRef]
25. Yang,Y.;Su,Y.Publicvoiceviasocialmedia:Roleincooperativegovernanceduringpublichealthemergency.
Int. J.Environ. Res. PublicHealth2020,17,6840. [CrossRef]
26. Sakaki,T.;Okazaki,M.;Matsuo,Y.Tweetanalysisforreal-timeeventdetectionandearthquakereporting
systemdevelopment. IEEETrans. Knowl. DataEng. 2012,25,919–931. [CrossRef]
27. Crooks,A.;Croitoru,A.;Stefanidis,A.;Radzikowski,J.#Earthquake: Twitterasadistributedsensorsystem.
Trans. GIS2012,17,124–147.
28. DeLongueville,B.;Smith,R.S.;Luraschi,G.Omg,fromhere,Icanseetheflames!: Ausecaseofmining
locationbasedsocialnetworkstoacquirespatio-temporaldataonforestfires. InProceedingsofthe2009
InternationalWorkshoponLocationBasedSocialNetworks,Seattle,WA,USA,3November2009.
29. Thomopoulos, S.C.A.; Kyriazanos, D.M.; Astyakopoulos, A.; Dimitros, K.; Margonis, C.; Thanos, G.K.;
Skroumpelou,K.OCULUSfire: Acommandandcontrolsystemforfiremanagementwithcrowdsourcing
andsocialmediainterconnectivity. InProceedingsoftheSPIEDefense+Security,Baltimore,MD,USA,
17–21April2016;Availableonline: https://www.spiedigitallibrary.org/conference-proceedings-of-spie/9842/
98420U/OCULUS-fire--a-command-and-control-system-for-fire/10.1117/12.2223996.full?SSO=1(accessedon
1November2020).

Int.J.Environ.Res.PublicHealth2020,17,8640 13of14
30. Cheong, F.; Cheong, C. Social media data mining: A social network analysis of tweets during the
2010–2011Australianfloods. InProceedingsofthePacificAsiaConferenceonInformationSystems(PACIS),
Brisbane,Australia,7–11July2011;Volume11,p.46.
31. Rosser,J.F.;Leibovici,D.;Jackson,M.J.Rapidfloodinundationmappingusingsocialmedia,remotesensing
andtopographicdata. Nat. Hazards2017,87,103–120. [CrossRef]
32. Xu,Z.;Zhang,H.;Liu,Y.;Mei,L.Crowdsensingofurbanemergencyeventsbasedonsocialmediabigdata.
InProceedingsoftheIEEE13thInternationalConferenceonTrust,SecurityandPrivacyinComputingand
Communications(TrustCom),Beijing,China,24–26September2014.
33. Ngo,M.Q.;Haghighi,P.D.;Burstein,F.Acrowdmonitoringframeworkusingemotionanalysisofsocial
mediaforemergencymanagementinmassgatherings. InProceedingsofthe26thAustralasianConference
onInformationSystems,Adelaide,Australia,30November–4December2015.
34. Martínez-Castaño, R.; Pichel, J.C.; Losada, D.E. A big data platform for real time analysis of signs of
depressioninsocialmedia. Int. J.Environ. Res. PublicHealth2020,17,4752. [CrossRef]
35. Zhou, M.; Wang, M.; Zhang, J. How are risks generated, developed and amplified? Case study of the
stampedeincidentatShanghaiBundon31December2014. Int. J.DisasterRiskReduct. 2017,24,209–215.
[CrossRef]
36. Shan,S.;Zhao,F.;Wei,Y.;Liu,M.Disastermanagement2.0: Areal-timedisasterdamageassessmentmodel
basedonmobilesocialmediadata—AcasestudyofWeibo(ChineseTwitter). Saf. Sci. 2019,115,393–413.
[CrossRef]
37. Xiao,Y.;Li,B.;Gong,Z.Real-timeidentificationofurbanrainstormwaterloggingdisastersbasedonWeibo
bigdata. Nat. Hazards2018,94,833–842. [CrossRef]
38. Bai,H.;Yu,G.AWeibo-basedapproachtodisasterinformatics: Incidentsmonitorinpost-disastersituation
viaWeibotextnegativesentimentanalysis. Nat. Hazards2016,83,1177–1196. [CrossRef]
39. Fu,K.-W.;Chan,C.-H.;Chau,M.AssessingcensorshiponmicroblogsinChina: Discriminatorykeyword
analysisandthereal-nameregistrationpolicy. IEEEInternetComput. 2013,17,42–50. [CrossRef]
40. Todd,A.W.; Campbell,A.L.; Meyer,G.G.; Horner,R.H.Theeffectsofatargetedinterventiontoreduce
problembehaviors. J.Posit. Behav. Interv. 2008,10,46–55. [CrossRef]
41. Liu,Y.;Sui,Z.;Kang,C.;Gao,Y.Uncoveringpatternsofinter-urbantripandspatialinteractionfromsocial
mediacheck-indata. PLoSONE2014,9,e86026. [CrossRef]
42. Liu,T.;Yang,L.;Liu,S.;Ge,S.InferringandanalysisofsocialnetworksusingRFIDcheck-indatainChina.
PLoSONE2017,12,e0178492. [CrossRef][PubMed]
43. Zhen,F.;Cao,Y.;Qin,X.;Wang,B.DelineationofanurbanagglomerationboundarybasedonSinaWeibo
microblog‘check-in’data: AcasestudyoftheYangtzeRiverDelta. Cities2017,60,180–191. [CrossRef]
44. Getis,A.Reflectionsonspatialautocorrelation. Reg. Sci. UrbanEcon. 2007,37,491–496. [CrossRef]
45. Schmal,C.;Myung,J.;Herzel,H.;Bordyugov,G.V.Moran’sIquantifiesspatio-temporalpatternformationin
neuralimagingdata. Bioinformatics2017,33,3072–3079. [CrossRef][PubMed]
46. Blei,D.M.;Ng,A.Y.;Jordan,M.I.LatentDirichletallocation. J.Mach. Learn. Res. 2003,3,993–1022.
47. Cvitanic,T.;Lee,B.;Song,H.I.;Fu,K.;Rosen,D.LDAv. LSA:Acomparisonoftwocomputationaltext
analysistoolsforthefunctionalcategorizationofpatents. InProceedingsofthe24thInternationalConference
onCase-BasedReasoning,Atlanta,GA,USA,31October–2November2016.
48. Williams, T.; Betak, J. A comparison of LSA and LDA for the analysis of railroad accident text.
ProcediaComput.Sci. 2018,130,98–102. [CrossRef]
49. Wu, X.; Fang, L.; Wang, P.; Yu, N. Performance of using LDA for Chinese news text classification.
InProceedingsoftheIEEE28thCanadianConferenceonElectricalandComputerEngineering(CCECE),
Halifax,NS,Canada,3–6May2015.
50. Wang,J.;Peng,Y.;Wang,Z.;Yang,C.;Xu,J.TopicminingofChinesescientificliteratureresearchabout
“Thebeltandroadinitiative”basedonLDAmodelfromtheSubDisciplinaryPerspective. InDataMining
andBigData,Proceedingsofthe4thInternationalConferenceonDataMiningandBigData,ChiangMai,Thailand,
26–30July2019;Springer: Berlin,Germany,2019.
51. Song,Y.;Pan,S.;Liu,S.;Zhou,M.X.;Qian,W.Topicandkeywordre-rankingforLDA-basedtopicmodeling.
InProceedingsofthe18thACMConferenceonInformation&KnowledgeManagement,HongKong,China,
2–6November2009.

Int.J.Environ.Res.PublicHealth2020,17,8640 14of14
52. Liu,K.;Gao,S.;Lu,F.Identifyingspatialinteractionpatternsofvehiclemovementsonurbanroadnetworks
bytopicmodelling. Comput. Environ. UrbanSyst. 2019,74,50–61. [CrossRef]
53. Hoffman, M.D.; Blei, D.M.; Bach, F. Online learning for Latent Dirichlet Allocation. In Proceedings of
the 24th International Conference on Neural Information Processing Systems, Vancouver, BC, Canada,
6December2010.
54. Pang,B.;Lee,L.Opinionminingandsentimentanalysis. Found. TrendsInf. Retr. 2008,2,1–135. [CrossRef]
55. Nasukawa, T.; Yi, J. Sentiment analysis: Capturing favorability using natural language processing.
In Proceedings of the 2nd International Conference on Knowledge Capture, Sanibel Island, FL, USA,
23–25October2003.
56. Agarwal,A.;Xie,B.;Vovsha,I.;Rambow,O.;Passonneau,R.SentimentanalysisofTwitterdata.InProceedings
oftheWorkshoponLanguagesinSocialMedia,Stroudsburg,PA,USA,23June2011.
57. Gu,Y.;Qian,Z.;Chen,F.FromTwittertodetector: Real-timetrafficincidentdetectionusingsocialmedia
data. Transp. Res. PartCEmerg. Technol. 2016,67,321–342. [CrossRef]
58. Xie,S.;Zhang,X.;Cai,J.Videocrowddetectionandabnormalbehaviormodeldetectionbasedonmachine
learningmethod. NeuralComput. Appl. 2018,31,175–184. [CrossRef]
59. Yuan,Y.Crowdmonitoringusingmobilephones. InProceedingsofthe6thInternationalConferenceon
IntelligentHuman-machineSystems&Cybernetics,Hangzhou,China,26–27August2014.
Publisher’sNote: MDPIstaysneutralwithregardtojurisdictionalclaimsinpublishedmapsandinstitutional
affiliations.
©2020bytheauthors. LicenseeMDPI,Basel,Switzerland. Thisarticleisanopenaccess
articledistributedunderthetermsandconditionsoftheCreativeCommonsAttribution
(CCBY)license(http://creativecommons.org/licenses/by/4.0/).