Nonlinear Processes in Geophysics (2003) 10: 493–501 

Nonlinear Processes in Geophysics © European Geosciences Union 2003 

# **Conditional nonlinear optimal perturbation and its applications** 

**M. Mu**<sup>1</sup> **, W. S. Duan**<sup>1</sup> **, and B. Wang**<sup>2</sup> 

1LASG, Institute of Atmospheric Physics, Chinese Academy of Sciences, Beijing 100029, China 2Department of Meteorology, School of Ocean and Earth Science and Technology, University of Hawaii, Honolulu, USA 

Received: 12 January 2001 – Revised: 23 July 2003 – Accepted: 13 October 2003 

**Abstract.** Conditional nonlinear optimal perturbation (CNOP) is proposed to study the predictability of numerical weather and climate prediction. A simple coupled oceanatmosphere model for ENSO is adopted as an example to show its applicability. In the case of climatological mean state being the basic state, it is shown that CNOP tends to evolve into El Ni˜no or La Ni˜na event more probably than linear singular vector (LSV) on the condition that CNOP and LSV are of the same magnitude of norm. CNOP is also employed to study the prediction error of El Ni˜no and La Ni˜na events. Comparisons between CNOP and LSV demonstrate that CNOP is more applicable in studying the predictability of the models governing the nonlinear motions of oceans and atmospheres. 

## **1 Introduction** 

Determination of the fastest growing initial perturbations in numerical weather and climate prediction and in the atmospheric research is of central importance. The linear approach for finding the fastest growing initial perturbation is widely adopted in both the theoretical studies and the numerical weather prediction. Usually, it is assumed that the initial perturbation is sufficiently small such that its evolution can be governed approximately by the tangent linear model (TLM) of the nonlinear model. For a discrete TLM, the forward propagator can be expressed as a matrix, and computing the linear fastest growing perturbation is reduced to calculate the linear singular vector (LSV), which corresponds to the maximum singular value of the matrix. LSV and linear singular value (LSVA) were introduced into meteorology by Lorenz (1965) to investigate the predictability of the atmospheric motion. Buizza and Palmer (1995) utilized LSVs to study the patterns of the atmospheric general circulations. Recently, this method has been used to find out the initial condition for optimal growth in a coupled ocean- 

_Correspondence to:_ M. Mu (mumu@lasg.iap.ac.cn) 

atmosphere model of El Ni˜no-Southern Oscillation (ENSO), in an attempt to explore error growth and predictability of the coupled model (Xue and Cane, 1997a, b; Thompson, 1998; Samelson and Tziperman, 2001). In addition, LSVs are employed in the ensemble numerical weather prediction. At the European Center for Medium-Range Weather Forecasts (ECMWF), LSVs are utilized to construct the initial perturbations for the ensemble forecast, in order to estimate the probability distribution of the forecast states. 

The motions of the atmosphere and ocean are governed by complicated nonlinear systems. The theory of LSV and LSVA is established on the basis that the evolution of the initial perturbation can be described approximately by the linearized version of the nonlinear model. This raises a few questions concerning the validity of TLM. One is how small the initial perturbation should be to guarantee the validity of TLM; another is how to determine the time interval during which the TLM is valid. There has been a few papers addressing these concerns, but no satisfying answer has been given (Lacarra and Talagrand, 1988; Tanguay and Bartello, 1995; Mu et al., 2000). Therefore, for the nonlinear systems in the numerical weather and climate prediction, it is desirable and often necessary to deal with the nonlinear models themselves rather than their linear approximations. Leading Lyapunov vector and exponent have also been used to study predictability problems (Lorenz, 1996). Realizing that when the initial uncertainty is not very small, the leading Lyapunov exponent may not be a good measurement of the predictability, Aurell et al. (1997) introduced the concept of finite size Lyapunov exponent, which has been applied by Boffetta et al. (1998) to study the predictability of the atmosphere. Toth and Kalnay (1997) also pointed out that breeding method, which has been used to generate initial perturbations in ensemble prediction, provides an extension of the concept of Lyapunov vector into the nonlinear field with finite amplitude perturbations. Oortwijn and Barkmeijer (1995) and Barkmeijer (1996) also realized the limitation of TLM and considered the nonlinear effects by an iterative procedure. 

A novel concept of nonlinear singular value (NSVA) and 

M. Mu et al.: Conditional nonlinear optimal perturbation 

494 

nonlinear singular vector (NSV) has been formulated, which is a natural generalization to the classical LSVA and LSV (Mu, 2000). The approach of Oortwijn and Barkmeijer (1995) and Barkmeijer (1996) consists of modifying the linear approach by a numerical iterative procedure. Hence the comparison between their results and ones obtained by NSV can only be made numerically. Since the focus of this paper is not NSV, such comparison is left to the future. Let **_U_** = **_U_** _(x, t)_ be the basic state and **_U_** 0 = **_U_** _(x,_ 0 _)_ its initial state. If **_u_** 0 _(x)_ is an initial perturbation superposed on **_U_** 0, **_U_** 0 + **_u_** 0 will evolve into **_U_** _(x, T )_ + **_u_** _(x, T )_ at time _T_ , where **_u_** _(x, T )_ describes the nonlinear evolution of the initial perturbation **_u_** 0 _(x)_ . The initial perturbation **_u_**<sup>∗</sup> 0<sup>iscalledthe</sup> fastest nonlinear growing perturbation, or the first NSV with respect to the basic state **_U_** _(x, t)_ in terms of the norm ∥· ∥, if and only if 


<!-- Start of picture text -->
I( u ∗ 0 )  = max u 0 I( u 0 ), (1)<br><!-- End of picture text -->

where 


<!-- Start of picture text -->
I( u 0 )  = ∥ u (T ) ∥2<br>∥ u 0∥ 2 .<br><!-- End of picture text -->

The square root of Eq. (1), called the first NSVA, is the largest growth rate of perturbation **_u_** _(t)_ at time _T_ . In addition to the first NSVA and NSV, we can also define the _n_ th ( _n_ = 1 _,_ 2 _,_ · · ·) NSVA and NSV (Mu, 2000). Durbiano (2001) successfully computed the first six NSVs of a shallow water model. 

The two-dimensional quasi-geostrophic model has been also used to study the NSVA and NSV (Mu and Wang, 2001). The numerical results demonstrate that for some types of basic states, there exists _u_<sup>∗</sup> 0<sup>suchthatinthephasespacefunc-</sup> tional _I(_ **_u_** 0 _)_ attains local maximum at _u_<sup>∗</sup> 0<sup>,whichiscalled</sup> local fastest growing perturbations. But there is no such phenomenon in the case of LSVs and LSVAs due to the absence of the nonlinearity of the corresponding TLM. The local fastest growing perturbations usually possess larger norms comparing to the first NSV, which corresponds to the global maximum value of functional _I(_ **_u_** 0 _)_ . Although the growth rates of the local fastest growing perturbations are smaller than the first NSVA, their nonlinear evolutions at the end of the time interval are considerably greater than that of the first NSV in terms of the chosen norm. In this case, the local fastest growing perturbations could play a more important role than the global fastest growing perturbation in the study of the predictability. 

It is clear from the results of Mu and Wang (2001) that for predictability study, we should first find out all local fastest growing perturbations, then investigate their effects on the predictability. This is inconvenient in practical application. Besides, sometimes the local fastest growing perturbation with a large norm could be physically unreasonable. For instance, in an anomaly model of ENSO system, sea surface temperature (SST) anomaly usually have an upper bound. For example, over the period 1900–1999, SST anomaly averaged over Ni˜no-3 region is always less than 6<sup>◦</sup> C. Hence, 

the initial perturbation (initial SST anomaly) superposed on the climatological mean state should be less than this bound. If one neglects this constraint, the local fastest growing perturbations with a large norm arising from a numerical approach could exceed this bound and become unreasonable initial SST anomaly. 

Finally, when we compute the NSVs and NSVAs, the inequality ∥ **_u_** _(T )_ ∥≤ _c_ ∥ **_u_** 0∥ must be satisfied, where **_u_** 0 is an arbitrary initial perturbation, **_u_** _(T )_ is its nonlinear evolution and _c_ is a constant independent of **_u_** 0 (Mu, 2000). However it is difficult to check this requirement for complicated governing equations of atmosphere and ocean. 

All these weaknesses suggest that we should investigate the nonlinear optimal perturbation with constrained conditions. This paper is devoted to address this problem. 

The paper is organized as follows. In Sect. 2, we present the concept of conditional nonlinear optimal perturbation. In Sect. 3 we give a brief description of general-purpose sequential quadratic programme (SQP) algorithm, which is used in this paper to compute CNOP. In Sect. 4, a simple coupled ocean-atmosphere model for ENSO is adopted as an example to investigate the applications of CNOP. The conclusion and discussion are presented in Sect. 5. 

## **2 Conditional nonlinear optimal perturbation** 

Assume that the model governing the motions of the atmosphere or ocean is as follows: 


<!-- Start of picture text -->
∂t +  F( w )  = 0 , in � × [0 , T  ]<br>(2)<br>� w ∂ w | t =0 =  w 0 ,<br><!-- End of picture text -->

where **_w_** _(_ **_x_** _, t)_ = _(w_ 1 _(_ **_x_** _, t), w_ 2 _(_ **_x_** _, t), ..., wn(_ **_x_** _, t))_ , _F_ a nonlinear operator, and **_w_** 0 the initial state, _(_ **_x_** _, t)_ ∈ _�_ × [0 _, T_ ], _�_ a domain in _R_<sup>_n_</sup> , and _T <_ +∞, **_x_** = _(x_ 1 _, x_ 2 _, ..., xn)_ , _t_ the time. To facilitate the following discussion, suppose initial value problem (2.1) is well-posed and _M_ is the propagator from 0 to time _T_ . Hence, for fixed _T >_ 0, the solution **_w_** _(_ **_x_** _, T )_ = _M(_ **_w_** 0 _)(T )_ is well-defined. Let **_U_** _(_ **_x_** _, t)_ and **_U_** _(_ **_x_** _, t)_ + **_u_** _(_ **_x_** _, t)_ be the solutions of problem (2.1) with initial value **_U_** 0 and **_U_** 0 + **_u_** 0 respectively, where **_u_** 0 is the initial perturbation. We have 


<!-- Start of picture text -->
U (T )  =  M( U 0 )(T ), U (T ) + u (T )  =  M( U 0 + u 0 )(T ). (3)<br><!-- End of picture text -->

So **_u_** _(T )_ describes the evolution of the initial perturbation **_u_** 0. 

For a chosen norm ∥· ∥ measuring **_u_** , the perturbation **_u_** 0 _δ_ is called the conditional nonlinear optimal perturbation with constraint condition ∥ **_u_** 0∥≤ _δ_ , if and only if 


<!-- Start of picture text -->
J( u 0 δ)  = ∥ u max0∥≤ δ J( u 0 ), (4)<br><!-- End of picture text -->

where 


<!-- Start of picture text -->
J( u 0 )  = ∥ M( U 0 +  u 0 )(T )  − M( U 0 )(T ) ∥ . (5)<br><!-- End of picture text -->

In the above, the constraint condition is simply expressed as belonging to a ball with chosen norm. Obviously, we can also investigate the situations that the perturbations belong 

495 

M. Mu et al.: Conditional nonlinear optimal perturbation 

to other kind of functional set. Furthermore, the constraint condition could be some physical laws, which the perturbation should satisfy. 

In this paper, we adopt a sequential quadratic programming (SQP) solver to compute CNOP, which is described in Sect. 3. 

## **3 Description of SQP method** 

After discretization and proper transformation of the objective function, the nonlinearly constrained optimization problem considered in this paper can be written in the form 


<!-- Start of picture text -->
x min∈ R n F( x ), (6)<br><!-- End of picture text -->

subject to 

## **_h(x)_** ≤ 0 _,_ 

where **_h_** = _(h_ 1 _, h_ 2 _,_ · · · _, hn)_<sup>⊤</sup> is a vector of nonlinear functions. It is assumed that at any point **_x_** the gradient **∇** _F(_ **_x_** _)_ of the objective function and the Jacobian **J** _(_ **x** _)_ =<sup>_∂_</sup> _∂(x_<sup>_<u>(h</u>_</sup><sup><u>1</u></sup> 1<sup>_<u>,</u>_</sup> _,x_<sup>_h_</sup> 2<sup><u>2</u></sup> _,_<sup>_<u>,</u>_</sup> ···<sup>···</sup> _,x_<sup>_<u>,h</u>_</sup> _n_<sup>_<u>n</u>_</sup> _)_<sup>_<u>)</u>_</sup> of constraint function can be computed. 

SQP is a class of optimization solvers that can be used to solve the nonlinear minimization problems with equality and inequality constraint condition. The SQP algorithm described in Powell (1982) is as follows. 

_Step 0._ Set iteration _i_ = 0, a solution guess **_x_**<sup>0</sup> , a Hessian Lagrangian estimate **H**<sup>**0**</sup> = **I** , which is the identity matrix, and an initial given value of Lagrange multiplier, _λ_<sup>0</sup> . _Step 1._ Evaluate the objective functions and their gradients. 


<!-- Start of picture text -->
F( x i ), h ( x i )<br><!-- End of picture text -->

## **∇** _F(_ **_x_**<sup>_i_</sup> _),_ **∇** **_h_** _(_ **_x_**<sup>_i_</sup> _)_ 

_Step 2._ Compute **_d_**<sup>_i_</sup> by the following quadratic programme (QP) sub-problem, 


<!-- Start of picture text -->
min d ( [ ∇ F( x i) ]⊤ d i + 2 1 ( d i ⊤ H i d i),<br><!-- End of picture text -->

subject to 


<!-- Start of picture text -->
h ( x i )  + [ ∇ h ( x i ) ] ⊤ d i ≤ 0 ,<br><!-- End of picture text -->

where **_d_**<sup>_i_</sup> is a direction of descent for the objective function. Then using **_d_**<sup>_i_</sup> , we determine the Lagrange multiplier _λ_<sup>_i_+1</sup> corresponding to the QP sub-problem (Barclay et al., 1997). _Step 3._ Check convergence. If **_x_**<sup>_i_</sup> , _λ_<sup>_i_+1</sup> satisfy ∥ **∇** **_L_** _(_ **_x_**<sup>_i_</sup> _, λ_<sup>_i_+1</sup> _)_ ∥≤ _ϵ_ , where **∇** **_L_** = **∇** _F_ + **∇** **_h_** _λ_ , and _ϵ_ is a given positive number to guarantee the convergence, then **_x_**<sup>_i_</sup> is the point at which the objective _F(_ **_x_** _)_ is minimal. Otherwise, let **_x_**<sup>_i_+1</sup> = **_x_**<sup>_i_</sup> + _α_ **_d_**<sup>_i_</sup> , _α_ ≤ 1, and then go to Step 4. 

_Step 4._ Update Hessian Lagrangian. Let **_s_**<sup>_i_</sup> = **_x_**<sup>_i_+1</sup> − **_x_**<sup>_i_</sup> , and **_y_**<sup>_i_</sup> = ∇ **_L_** _(_ **_x_**<sup>_i_+1</sup> _, λ_<sup>_i_+1</sup> _)_ −∇ **_L_** _(_ **_x_**<sup>_i_</sup> _, λ_<sup>_i_</sup> _)_ . The new Hessian Lagrangian, **H**<sup>_i_+1</sup> , can be obtained by calculating 


<!-- Start of picture text -->
H i +1 =  H i − H i s i s i ⊤ H i ⊤ + y i y i ⊤<br>s i ⊤ H i s i y i ⊤ s i .<br><!-- End of picture text -->

Then go to Step 2. 

- **4 Applications of conditional nonlinear optimal perturbations to a simple coupled ocean-atmosphere model for ENSO** 

In this section, the CNOP is applied to study the predictability of ENSO within the framework of the simple coupled ocean-atmosphere model of Wang et al. (1999). The ocean component of this theoretical model is derived from the model of Zebiak and Cane (1987). The essence of the ocean component is the nonlinear coupling between the mixed layer thermodynamics and the upper ocean dynamics. The wind forcing required by ocean component is described by diagnostic equations based on a simplified Lindzen-Nigam model (Lindzen and Nigam, 1987). By focusing on the equatorially trapped east-west seesaw structure of the ENSO, this simple coupled model is formulated using Lorenz (1963) truncation in terms of two first-order nonlinear ordinary differential equations. The two dimensionless equations describe, respectively, the time evolution of the anomalous sea surface temperature _TE_ and the anomalous thermocline depth _hE_ both in the equatorial eastern Pacific: 


<!-- Start of picture text -->
dTE 2<br>dt =  a 1 TE +  a 2 hE + � 3 TE(TE − µhE)  − 2 T  3 E , (7)<br>dhE<br>� dt =  b( 2 hE − TE)  − h E 3 ,<br><!-- End of picture text -->

where 


<!-- Start of picture text -->
a 1 =  (�T ¯ z  +  �T ¯ x − αs),<br>a 2 = − µ�T ¯ x,<br>b  = 2 α<br>p( 1−3 α 2 ) .<br><!-- End of picture text -->

The coefficients _a_ 1 and _a_ 2 involve basic state parameters _�T_<sup>¯</sup> _x_ and _�T_<sup>¯</sup> _z_ , which characterize, respectively, the mean temperature difference between the east and west and between the surface and subsurface water. Note that, these basic state parameters vary with time, reflecting the annual cycle of the basic state. _αs_ is a Newtonian cooling coefficient for SST anomalies. The coefficient _µ_ measures the effect of the thermocline displacement on SST. _α_ is the air-sea coupling coefficient. _p_ is a function of meridional length scales. For more detailed description of the simple coupled model, the readers are referred to Wang and Fang (1996) and Wang et al. (1999). 

The steady solution (0,0) represents the climatological mean equilibrium state or an ENSO “transitional” state (including annul cycle) in which both SST and the depth of thermocline are normal. 

The model is integrated by fourth-order Runge-Kutta scheme with _dt_ = 0 _._ 01, which represents one day. The Fortran code of SQP adopted is a modified version of Powell (1982) and can be gotten from Y. Yuan (e-mail: yyx@lsec.cc.ac.cn). 

- 4.1 Conditional nonlinear optimal perturbation of _O_ − the climatological mean equilibrium state 

In this paper, the norm ∥ **_u_** 0∥= ~~�~~ _TE_ 0<sup>2</sup> + _hE_ 0<sup>2</sup> is employed to measure the perturbation **_u_** _(t)_ , where _TE_ 0 and _hE_ 0 

496 

M. Mu et al.: Conditional nonlinear optimal perturbation 


<!-- Start of picture text -->
(a)<br>0.3<br>A<br>0.2<br>A ′<br>0.1<br>0<br>O<br>−0.1<br>−0.2 B  u(1)Nδ(T)<br>u(2)Nδ(T)<br>−0.3 B ′ uu (1) L (2) L (T)(T)<br>−0.4<br>−0.5 0 0.5<br>TE<br>(b)<br>2.25<br>2.2<br>2.1 5<br>2.1<br>2.05 θ(1)Nδ<br>θ (1)<br>2 Lδ<br>1.95<br>1.9<br>1.85<br>1.8<br>0.05 0.1 0.15 0.2 0.25<br>δ<br>hE<br> (radian)θ<br><!-- End of picture text -->

**Fig. 1. (a)** **_u_**<sup>_(i)_</sup> _Nδ_<sup>_(T )_and</sup><sup>**_u_**</sup> _L_<sup>_(i)(T )_, the nonlinear evolutions of</sup><sup>**_u_**</sup><sup>_(i)_</sup> 0 _δ_<sup>and</sup> **_u_**<sup>_(i)_</sup> 0 _L_<sup>in the phase space respectively;</sup><sup>**(b)**</sup><sup>_θ_</sup> _Lδ_<sup>_(_1</sup><sup>_)_and</sup><sup>_θ_</sup> _Nδ_<sup>_(_1</sup><sup>_)_, the position</sup> angles of **_u_** 0<sup>_(_1</sup> _L_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_as functions of</sup><sup>_δ_, respectively.</sup> 

represent the initial SST and thermocline depth anomaly, respectively. For _T_ = 10, 12 months with initial time being January, we obtained CNOPs of basic state _O_ with constraint condition ∥ **_u_** 0∥≤ _δ_ , _δ_ ∈[0 _._ 01 _,_ 0 _._ 25] respectively. The results for _T_ = 10, 12 months are quite similar. For simplicity, we only show that of the case of _T_ = 12 months. In this case, there exist two different CNOPs, **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_,</sup> which are all on the boundary of the corresponding disc ∥ **_u_** 0∥≤ _δ, δ_ ∈[0 _._ 01 _,_ 0 _._ 25]. Let _θNδ_<sup>_(i)_,</sup><sup>_i_=1</sup><sup>_,_2,bethepo-</sup> sition angles of the two CNOPs, which is the one between the CNOP and the positive _TE_ -axis in the plane _TE_ − _hE_ and represents the direction of the vector **_u_**<sup>_(i)_</sup> 0 _δ_<sup>.Then the two</sup> CNOPs can be expressed as **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_=</sup><sup>_(δ_cos</sup><sup>_θ_</sup> _Nδ_<sup>_(_1</sup><sup>_), δ_sin</sup><sup>_θ_</sup> _Nδ_<sup>_(_1</sup><sup>_))_and</sup> **_u_**<sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_=</sup><sup>_(δ_cos</sup><sup>_θ_</sup> _Nδ_<sup>_(_2</sup><sup>_), δ_sin</sup><sup>_θ_</sup> _Nδ_<sup>_(_2</sup><sup>_))_respectively, where</sup><sup>_δ_is the mag-</sup> nitude of initial perturbation. For _δ_ = 0 _._ 20, the two CNOPs are (-0.0498, 0.1937) and (0.0295, -0.1978) and located in 


<!-- Start of picture text -->
(a)<br>0.7<br>0.6<br>0.5<br>0.4<br>0.3<br>0.2 ||u(1)Lδ (T)||<br>||u(1)Nδ(T)||<br>0.1<br>0<br>0.05 0.1 0.15 0.2 0.25<br>δ<br>(b)<br>0.5 J(uJ(u00(1))δ )<br>0.45 J(u0(2)δ )<br>0.4<br>0.35<br>0.3<br>0.25<br>0.2<br>0.15<br>0.1<br>0.05<br>0<br>0 0.05 0.1 0.15 0.2<br>r<br>perturbation evolution<br>J(u)0<br><!-- End of picture text -->

**Fig. 2. (a)** ∥ **_u_**<sup>_(_</sup> _Nδ_<sup>1</sup><sup>_)(T )_∥and ∥</sup><sup>**_u_**</sup> _Lδ_<sup>_(_1</sup><sup>_)(T )_∥, the nonlinear and linear evo-</sup> lutions of **_u_**<sup>_(_1</sup><sup>_)_</sup> 0 _δ_<sup>with</sup><sup>_T_= 12 months respectively;</sup><sup>**(b)**</sup><sup>_J(_</sup><sup>**_u_**0</sup><sup>_)_for ran-</sup> dom initial perturbations in disk ∥ **_u_** 0∥≤ 0 _._ 20, _J(_ **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_))_and</sup><sup>_J(_</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_))_.</sup> 

II and IV-Quadrant respectively. To further investigate the difference between the two CNOPs, we integrate the model with initial values **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_for each</sup><sup>_δ_∈[0</sup><sup>_._01</sup><sup>_,_0</sup><sup>_._25] and</sup> obtain their nonlinear developments, **_u_**<sup>_(_</sup> _Nδ_<sup>1</sup><sup>_)(T )_and</sup><sup>**_u_**</sup><sup>_(_</sup> _Nδ_<sup>2</sup><sup>_)(T )_</sup> for _T_ = 12 months. The results are plotted in Fig. 1a. It is readily shown that with _δ_ increasing from 0.01 to 0.25, **_u_**<sup>_(_</sup> _Nδ_<sup>1</sup><sup>_)(T )_(</sup><sup>**_u_**</sup> _Nδ_<sup>_(_2</sup><sup>_)(T )_)departsfromtheneighborhoodof</sup><sup>_O_and</sup> the two different CNOPs evolve into the patterns located in I- Quadrant and III-Quadrant in the plane _TE_ − _hE_ respectively. To compare CNOP with LSV, we further investigate the nonlinear evolution and the directions of LSV. **_u_** 0 _L_ = _(_ −0 _._ 0573 _,_ 0 _._ 0819 _)_ is a LSV of the basic state _O_ and located in II-Quadrant. To facilitate the following discussion, we define two scaled LSVs, 


<!-- Start of picture text -->
0 δ ∥ 0 δ ∥<br>u ( 1 ) u ( 2 )<br>0 L = ∥ u ( 1 ) 0 L = −∥ u ( 2 )<br>∥ u 0 L ∥ u 0 L, ∥ u 0 L ∥ u 0 L,<br><!-- End of picture text -->

M. Mu et al.: Conditional nonlinear optimal perturbation 

497 

thus 


<!-- Start of picture text -->
∥ u ( 0 1 L ) ∥= ∥ u ( 0 1 δ ) ∥=  δ, ∥ u ( 0 2 L ) ∥= ∥ u ( 0 2 δ ) ∥=  δ.<br><!-- End of picture text -->

Integrating the nonlinear model with **_u_**<sup>_(_</sup> 0<sup>1</sup> _L_<sup>_)_and</sup><sup>**_u_**</sup> 0<sup>_(_2</sup> _L_<sup>_)_being</sup> initial values, we obtain the evolutions, **_u_**<sup>_(i)_</sup> _L_<sup>_(T )_,foreach</sup> _δ_ ∈[0 _._ 01 _,_ 0 _._ 25] respectively. The results are also plotted in Fig.1a, where _A_ and _A_<sup>′</sup> correspond to the nonlinear evolutions of **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>1</sup> _L_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._2,</sup><sup>_B_and</sup><sup>_B_′totheones</sup> of **_u_**<sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _L_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._2 respectively.It is easily shown</sup> that for the same value of _δ_ , when it is large, for example, _δ_ = 0 _._ 2, **_u_** _Nδ_<sup>_(_1</sup><sup>_)(T )_(</sup><sup>**_u_**</sup><sup>_(_</sup> _Nδ_<sup>2</sup><sup>_)(T )_)isquitedifferentfrom</sup><sup>**_u_**</sup> _L_<sup>_(_1</sup><sup>_)(T )_</sup> ( **_u_** _L_<sup>_(_2</sup><sup>_)(T )_).And with</sup><sup>_δ_increasing from 0.01 to 0.25, the dif-</sup> ferences become more and more considerable. Besides, **_u_**<sup>_(i)_</sup> 0 _L_ can also be expressed as _(δ_ cos _θLδ_<sup>_(i), δ_sin</sup><sup>_θ_</sup> _Lδ_<sup>_(i))_, where</sup><sup>_θ_</sup> _Lδ_<sup>_(i)_, en-</sup> titled position angle in this paper, is the one between LSV and the positive _TE_ -axis in the plane _TE_ − _hE_ and represents the direction of the LSV _u_<sup>_(i)_</sup> 0 _L_<sup>.The position angles of CNOP</sup> _u_<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_andLSV</sup><sup>_u(_</sup> 0<sup>1</sup> _L_<sup>_)_areshowninFig.1b.Itisdemonstrated</sup> that the direction of LSV does not change with _δ_ , but those of CNOPs do. This indicates that LSV represents the optimal growing direction due to the linearity of tangent linear model (Mu and Wang, 2001), but CNOP stands for initial pattern, whose nonlinear evolution is maximal at time _T_ . Figure 2a are the nonlinear and linear evolutions of **_u_**<sup>_(_1</sup><sup>_)_</sup> 0 _δ_<sup>.It follows that</sup> there are remarkable differences between them for large perturbations. However, when the initial perturbations are sufficiently small, the difference becomes trivial. Meanwhile, the CNOP tends gradually to the LSV (Fig. 1b). This demonstrates that for large initial perturbations, the tangent linear model is not a good approximation to the nonlinear model. 

To verify the correctness of our optimization algorithm, for **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._20,alargerandomsamplesof</sup> initial perturbations in the disk ∥ **_u_** 0∥≤ 0 _._ 20, are chosen to find out the maximum value of functional _J(_ **_u_** 0 _)_ (Fig. 2b). It is clear from Fig. 2b that the value of _J(_ **_u_** 0 _)_ with other random perturbations in the disk ∥ **_u_** 0∥≤ 0 _._ 20 is always less than _J(_ **_u_**<sup>_(i)_</sup> 0 _δ_<sup>_)_,</sup><sup>_i_=1,2.ThisverifiesthattheCNOPsfor</sup> _δ_ = 0 _._ 20 are indeed the nonlinear optimal perturbations with constraint condition ∥ **_u_** 0∥≤ 0 _._ 20. For the other values of _δ_ , _δ_ ∈[0 _._ 01 _,_ 0 _._ 25], the results are similar to that of _δ_ = 0 _._ 20. For simplicity, only the case of _δ_ = 0 _._ 20 is shown. These indicate that SQP algorithm adopted in this paper can solve efficiently the optimization problem Eq. (4). 

The CNOPs of basic state _O_ are the initial perturbations superposed on the climatological mean state, which represent the initial anomalies _(TE, hE)_ . In this model, if _TE_ ≥ 0 _._ 25 ( _TE_ ≤−0 _._ 25) persists for more than three months, it is regarded as an El Ni˜no (La Ni˜na) event. Let **_u_**<sup>_(i)_</sup> _Nδ_<sup>_(t)_bethe</sup> evolution of **_u_**<sup>_(i)_</sup> 0 _δ_<sup>,weplotinFig.3the</sup><sup>_TE_componentof</sup> it. According to this standard, for _T_ = 12 months, when _δ_ ≥ 0 _._ 10 ( _δ_ ≥ 0 _._ 12), the CNOP **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_(</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_) of the basic state</sup> _O_ will evolve into El Ni˜no (La Ni˜na) event (Fig. 3). Then what about the evolution of LSV? 


<!-- Start of picture text -->
(a)<br>0.45<br>0.4<br>0.35<br>0.3<br>0.25<br>0.2<br>0.15<br>0.1<br>(1)  with δ=0.10<br>uδT<br>0.05 (1)E with δ=0.15<br>uδT<br>0 u(1)LTE with δ=0.10<br>E<br>−0.05<br>Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan<br>(b)<br>0.05<br>0<br>(2)  with δ=0.12<br>uδT<br>−0.05 (2)E with δ=0.15<br>uδT<br>(2)E with δ=0.12<br>−0.1 uLTE<br>−0.15<br>−0.2<br>−0.25<br>−0.3<br>−0.35<br>−0.4<br>Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan<br>TE<br>TE<br><!-- End of picture text -->

**Fig. 3.** _u_<sup>_(i)_</sup> _δTE_<sup>_(t)_and</sup><sup>_u(i)_</sup> _LTE_<sup>_(t)_,the</sup><sup>_TE_componentsof</sup><sup>**_u_**</sup> _Nδ_<sup>_(i)(t)_and</sup> **_u_**<sup>_(i)_</sup> _L_<sup>_(t)_,</sup><sup>_i_= 1, 2, respectively.</sup> 

Taking the scaled LSVs, **_u_**<sup>_(_</sup> 0<sup>1</sup> _L_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._10 and</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _L_<sup>_)_with</sup> _δ_ = 0 _._ 12, as initial values, integrating the nonlinear model respectively, we obtain the evolutions of **_u_**<sup>_(i)_</sup> _L_<sup>_(t)_, of which the</sup> _TE_ component are shown in Fig. 3 too. The results demonstrate that **_u_**<sup>_(_</sup> 0<sup>1</sup> _L_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._10 (</sup><sup>**_u_**</sup><sup>_(_</sup> 0<sup>2</sup> _L_<sup>_)_with</sup><sup>_δ_=0</sup><sup>_._12) does not</sup> evolve into El Ni˜no (La Ni˜na) event. In the prediction and research of ENSO, it is important to find out the initial patterns which will evolve into El Ni˜no or La Ni˜na event most probably (Thompson, 1998). Our results suggest that CNOP is more applicable than LSV for this purpose. 

In the following subsections, we investigate the CNOPs of an El Ni˜no and a La Ni˜na events and their applications to the estimation of prediction error of El Ni˜no and La Ni˜na events. 

- 4.2 Estimation of prediction errors of El Ni˜no and La Ni˜na events, **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ and **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ 

In this subsection, the basic states **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ and **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ are the El Ni˜no and La Ni˜na events, which are obtained 

M. Mu et al.: Conditional nonlinear optimal perturbation 

498 


<!-- Start of picture text -->
(a)<br>0.5<br>0.4<br>0.3<br>0.2<br>0.1<br>0<br>−0.1<br>Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan<br>(b)<br>0.05<br>0<br>−0.05<br>−0.1<br>−0.15<br>−0.2<br>−0.25<br>−0.3<br>−0.35<br>−0.4<br>−0.45<br>Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec Jan<br>TE<br>TE<br><!-- End of picture text -->

**Fig. 4. (a)** Basic state **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ . **(b)** Basic state **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ . 

= by integrating nonlinear model with initial values **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_</sup> _(_ −0 _._ 0498 _,_ 0 _._ 1937 _)_ and **_u_**<sup>_(_</sup> 0<sup>2</sup> _δ_<sup>_)_</sup> = _(_ 0 _._ 0295 _,_ −0 _._ 1978 _)_ respectively, which are the two CNOPs of the climatological mean state with _δ_ = 0 _._ 20 and _T_ = 12 months obtained in last subsection (Fig. 4). 

Assume that the initial values of the basic states, **_u_**<sup>_(_</sup> 0<sup>1</sup> _δ_<sup>_)_and</sup> **_u_**<sup>_(_2</sup><sup>_)_</sup> 0 _δ_<sup>,aretakenasinitialobservations,thentheCNOPsof</sup> **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ and **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ are closely related to the problem of the maximum prediction error. We will explain it in detail. Mu et al. (2002) classified the predictability problems in numerical weather and climate prediction into three problems, which are, respectively, the maximum predictable time, the maximum prediction error, and the maximum admissible errors of the initial values and the parameters in the model. Suppose that _M_ is the propagator from time 0 to _T_ , **_U_** 0 the initial observation, the prediction error is 

_E_ = ∥ _M(_ **_U_** 0 _)(T )_ − **_U_**<sup>_t_</sup> _T_<sup>∥</sup><sup>_,_</sup> 

where **_U_**<sup>_t_</sup> _T_<sup>is the true value of the state at time</sup><sup>_T_.Since the</sup> true value **_U_**<sup>_t_</sup> _T_<sup>cannotbeobtainedexactly,itisimpossible</sup> 


<!-- Start of picture text -->
(a)<br>0.5<br>0.45<br>0.4<br>0.35<br>0.3<br>0.25<br>0.2<br>0.15 ||u(1)Nδ(T)||<br>0.1 ||u(1)Lδ (T)||<br>0.05<br>0<br>0.02 0.04 0.06 0.08 0.1 0.12 0.14<br>δ<br>(b)<br>−0.7<br>θ(1)Nδ<br>−0.75 θ(1)Lδ<br>−0.8<br>−0.85<br>−0.9<br>−0.95<br>−1<br>−1.0 5<br>−1.1<br>0.02 0.04 0.06 0.08 0.1 0.12 0.14<br>δ<br>perturbation evolution<br> (radian)θ<br><!-- End of picture text -->

**Fig. 5. (a)** ∥ **_u_**<sup>_(_</sup> _Nδ_<sup>1</sup><sup>_)(T )_∥and ∥</sup><sup>**_u_**</sup> _Lδ_<sup>_(_1</sup><sup>_)(T )_∥, the nonlinear and linear evo-</sup> lution of CNOP of **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ for _T_ = 10 months and _δ_ ∈[0 _._ 01 _,_ 0 _._ 14]; **(b)** _θNδ_<sup>_(_1</sup><sup>_)_and</sup><sup>_θ_</sup> _Lδ_<sup>_(_1</sup><sup>_)_, the position angles of LSV and CNOP of</sup><sup>**_U_**</sup><sup>_(_1</sup><sup>_)_as</sup> functions of _δ_ , respectively. 

to get the exact value of _E_ . But Mu et al. (2002) pointed out that if some information about the errors of the initial observation is known, e.g., if we know that the observation error in terms of norm ∥· ∥ is less than _δ_ , we can estimate the prediction error by considering the following nonlinear optimization problem 


<!-- Start of picture text -->
Eu = ∥ u max0∥≤ δ ∥ M( U 0 +  u 0 )(T )  − M( U 0 )(T ) ∥ .<br><!-- End of picture text -->

Mu et al. (2002) proved that _Eu_ is the upper bound of the prediction error, that is, _E_ ≤ _Eu_ . The conditional nonlinear optimal perturbation **_u_** 0 _δ_ obtained from the Sect. 2 satisfies 


<!-- Start of picture text -->
Eu = ∥ M( U 0 +  u 0 δ)(T )  − M( U 0 )(T ) ∥ .<br><!-- End of picture text -->

Therefore, the CNOP and _J(_ **_u_** 0 _δ)_ give an upper bound of the prediction error caused by the initial observational errors. 

499 

## M. Mu et al.: Conditional nonlinear optimal perturbation 

- 4.2.1 Estimation of prediction error of an El Ni˜no event **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ 

The basic state, **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ , is an El Ni˜no event (Fig. 4) in this model. For _T_ = 10 months, we obtain the CNOP of **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ and the corresponding nonlinear evolution, which, as we have mentioned, gives an upper bound for the prediction error. It is found that, for constraint condition ∥ **_u_** 0∥≤ _δ_ , _δ_ ∈[0 _._ 01 _,_ 0 _._ 14], there exists a CNOP of **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ , which is on the boundary of disc ∥ **_u_** 0∥≤ _δ_ , _δ_ ∈[0 _._ 01 _,_ 0 _._ 14]. Since **_U_**<sup>_(_1</sup><sup>_)_</sup> _(_ 0 _)_ is not the origin of the coordinate system, to define the position angle of CNOP on the plane _TE_ − _hE_ , we adopt a polar coordinate system, whose pole is **_U_**<sup>_(_1</sup><sup>_)_</sup> _(_ 0 _)_ , and polar axis is parallel to the positive _TE_ -axis. Denote the position angle of the CNOP by _θNδ_<sup>_(_1</sup><sup>_)_,this CNOP can beexpressed as</sup> _(δ_ cos _θNδ_<sup>_(_1</sup><sup>_), δ_sin</sup><sup>_θ_</sup> _Nδ_<sup>_(_1</sup><sup>_))_, where the position angle is the one be-</sup> tween CNOP and the polar axis. Similar to the case of basic state _O_ , for the basic state **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ , there are also notable differences between the nonlinear and the linear evolution of CNOP, and between the position angles of CNOPs and those of LSVs. The details are shown in Fig. 5. 

For _T_ = 12 months, there also exists a CNOP _(δ_ cos _θNδ_<sup>_(_1</sup><sup>_), δ_sin</sup><sup>_θ_</sup> _Nδ_<sup>_(_1</sup><sup>_))_. The difference between the CNOP and</sup> the LSV are similar to the case of _T_ = 10 months. For simplicity, we do not show the results here. 

## 4.2.2 Estimation of prediction error of a La Ni˜na event **_U_**<sup>_(_2</sup><sup>_)_</sup> 

Similar to the case of the El Ni˜no **_U_**<sup>_(_1</sup><sup>_)_</sup> _(t)_ , we compute the CNOPs of a La Ni˜na event **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ (Fig. 4), and compare them to the linear singular vectors of the corresponding tangent linear model. It is found that, for _δ_ ∈ [0 _._ 01 _,_ 0 _._ 14] and _T_ = 10, 12 months, there exists a CNOP _(δ_ cos _θNδ_<sup>_(_2</sup><sup>_), δ_sin</sup><sup>_θ_</sup> _Nδ_<sup>_(_2</sup><sup>_))_,respectively.Figure6showsthedif-</sup> ferences between the nonlinear and linear evolution, and between the position angles of CNOPs and those of LSVs for _T_ = 12 months. It follows that there is no significant difference when the initial perturbations are sufficient small. But with _δ_ increasing from 0.01 to 0.14, the difference becomes more and more distinguishable. Similarly, the position angles of LSV and CNOP of **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ have considerable differences. All these suggest that in these cases the TLM is not a good approximation to the original nonlinear model. If TLM is used to estimate the error growth, the prediction error could be overestimated or underestimated, which yields uncertainty in the assessment of forecast skill. The usage of CNOP in the research of predictability is expected to provide improved results. 

## **5 Conclusion and discussion** 

In this paper, we used a simple theoretical coupled oceanatmosphere model to demonstrate the concept of conditional nonlinear optimal perturbation (CNOP) and its application to study predictability problems of El Ni˜no and La Ni˜na events. It is shown that CNOP is more applicable than LSV in de- 


<!-- Start of picture text -->
(a)<br>||u(2)Nδ(T)||<br>0.6 ||u(2)Lδ (T)||<br>0.5<br>0.4<br>0.3<br>0.2<br>0.1<br>0.02 0.04 0.06 0.08 0.1 0.12 0.14<br>δ<br>(b)<br>2.02<br>2 θ(2)Nδ<br>θ(2)Lδ<br>1.98<br>1.96<br>1.94<br>1.92<br>1.9<br>1.88<br>1.86<br>0.02 0.04 0.06 0.08 0.1 0.12 0.14<br>δ<br>perturbation evolution<br> (radian)θ<br><!-- End of picture text -->

**Fig. 6. (a)** ∥ **_u_**<sup>_(_</sup> _Nδ_<sup>2</sup><sup>_)(T )_∥and ∥</sup><sup>**_u_**</sup> _Lδ_<sup>_(_2</sup><sup>_)(T )_∥, the nonlinear and linear evo-</sup> lution of CNOP of **_U_**<sup>_(_2</sup><sup>_)_</sup> _(t)_ for _T_ = 12 months and _δ_ ∈[0 _._ 01 _,_ 0 _._ 14]; **(b)** _θNδ_<sup>_(_2</sup><sup>_)_and</sup><sup>_θ_</sup> _Lδ_<sup>_(_2</sup><sup>_)_, the position angles of LSV and CNOP of</sup><sup>**_U_**</sup><sup>_(_2</sup><sup>_)_as</sup> functions of _δ_ , respectively. 

termining the initial patterns that will evolve into El Ni˜no or La Ni˜na events most probably. In the case of estimation of prediction error, comparisons between CNOP and linear singular vector (LSV) suggest that CNOP be also a better tool than LSV. 

There is an essential difference between LSV and CNOP. LSV represents the optimal growing direction of the initial perturbations in the TLM, CNOP stands for a kind of initial patterns, whose amplitude of the nonlinear evolution is maximal with the constraint condition at time _T_ . Hence CNOP does represent the effects of model’s nonlinearity. The physical explanation of CNOPs, and related observational data analysis are the works of the scientists in the future. 

Although the model (Eq. 7) is a simple theoretical one, the characteristic of the nonlinearity of air-sea interaction is grasped, the nonlinear characteristic of the model is revealed 

500 

M. Mu et al.: Conditional nonlinear optimal perturbation 

from the aspects of the initial perturbation pattern and its corresponding nonlinear evolution by using the CNOP approach. It is reasonable to reckon that for more complicated nonlinear models governing the motions of the atmosphere and/or oceans, the results from CNOP approach could be significantly different from those from LSV approach. This indicates that it is worthwhile to survey the reliability of results obtained from the linear approach. The results of this study suggest that CNOP approach be one of useful tools in the study of nonlinear motions of atmosphere and oceans. 

In this paper, we only calculate CNOP of two dimensional ordinary differential equations. Concerning the calculations of CNOP with high dimensional system, computational cost is of importance. For two-dimensional quasigeostrophic model with freedom of 10<sup>3</sup> , we have succeeded in obtaining CNOP by SQP method. The success of gaining CNOP numerically depends mostly on the optimization algorithm. If the algorithm is capable of obtaining a minimum, it is hopeful to get CNOP by this algorithm. Sometimes, parallel algorithm is a useful tool to capture the global minimum, considering that there exist multi-CPU computers. In operational 4-dimensional variational data assimilation (4-D-VAR) and ensemble forecast, computational cost, particularly the computer time, is of importance. But if we only consider the applications of CNOP to the research of predictability, the computer time is the secondary consideration. 

For more complicated models employed in the numerical weather and climate prediction, the involved optimization problems could be difficult. The models are often of high dimensions, and the constraint conditions on physical variables or the observation errors can be complex. In some cases, the problems are non-smooth one too. To obtain CNOP of these models, we have to solve the optimization problems with complicated constraint conditions and with high dimensions. To overcome these difficulties, the collaborations between computational mathematicians and atmospheric and oceanic scientists are necessary. Nevertheless these difficulties are not the reason for stopping our investigation. Considering that operational 4-D-VAR has been successful implemental at the European Center for Medium-Range Weather Forecasts (ECMWF), which solve an optimization problem of dimension 10<sup>6</sup> − 10<sup>7</sup> , we are encouraged to expect that the rapid development of computational mathematics and computer will enable us to achieve our purpose step by step. 

_Acknowledgements._ The authors are grateful to the anonymous reviewers for useful suggestion. This work was supported by KZCX2-208 of the Chinese Academy of Sciences, and the National Nature Scientific Foundation of China (Nos. 40233029, 40221503 and 40075015). 

## **References** 

- Aurell, E., Boffetta, G., Crisanti, A., Paladin, G., and Vulpiani, A.: Predictability in the large: An extension of the concept of Lypunov exponent, J. Phys. A30, 1–26, 1997. 

- Barclay, A., Gill, P. E., and Rosen, J. B.: SQP methods and their application to numerical optimal control, Numerical Analysis Report 97-3, Department of Mathematics, University of California, San Diego, La Jolla, CA, 1997. 

- Barkmeijer, J.: Constructing fast-growing perturbations for the nonlinear regime, J. Atmos. Sci., 53, 2838–2851, 1996. 

- Boffetta, G., Giuliani, P., Paladin, G., and Vulpiani, A.: An extension of the Lyapunov analysis for the predictability problem, J. Atmos. Sci., 55, 3409–3416, 1998. 

- Buizza, R. and Palmer, T. N.: The singular-vector structure of the atmospheric general circulation, J. Atmos. Sci., 52, 1434–1456, 1995. 

- Durbiano, S.: Vecteurs caracteristiques de modeles oceaniques pour la reduction d’ordre er assimilation de donnees, Ph.D. These, Universit´e Joseph Fourier, Grenoble, 2001. 

- Lacarra, J.F. and Talagrand, O.: Short-range evolution of small perturbation in a baratropic model, Tellus, 40A, 81–95, 1988. 

- Lindzen, R. S. and Nigam, S.: On the role of sea surface temperature gradients in forcing low-level winds and convergence in the tropics, J. Atmos. Sci., 44, 2418–2436, 1987. 

- Lorenz, E. N.: Deterministic nonperiodic flow, J. Atmos. Sci., 20, 130–141, 1963. 

- Lorenz, E. N.: A study of the predictability of a 28-variable atmospheric model, Tellus, 17, 321–333, 1965. 

- Lorenz, E. N.: Predictability – A problem partly solved. Proc. seminar on predictability, Reading, United Kindom, European Center for Medium-Range Weather Forecasts, 1–18, 1996. 

- Mu, M.: Nonlinear singular vectors and nonlinear singular values, Science in China (D), 43, 375–385, 2000. 

- Mu, M., Guo, H., Wang, J. F., and Li, Y.: The impact of nonlinear stability and instability on the validity of the tangent linear model, Adv. Atmos. Sci., 17, 375–390, 2000. 

- Mu, M. and Wang, J. C.: Nonlinear fastest growing perturbation and the first kind of predictability, Science in China (D), 44, 1128– 1139, 2001. 

- Mu, M., Duan, W. S., and Wang, J. C.: The predictability problems in numerical weather and climate prediction, Adv. Atmos. Sci., 19, 191–204, 2002. 

- Oortwijn, J. and Barkmeijer, J.: Perturbations that optimally trigger weather regimes, J. Atmos. Sci., 52, 3932–3944, 1995. 

- Powell, M. J. D.: VMCWD: A FORTRAN subroutine for constrained optimization, DAMTP Report 1982/NA4, University of Cambridge, England, 1982. 

- Samelson, R. M. and Tziperman, E.: Instability of the chaotic ENSO: the growth-phase predictability barrier, J. Atmos. Sci., 58, 3613–3625, 2001. 

- Tanguay, M., Bartello, P., and Gauthier, P.: Four-dimensional data assimilation with a wide range of scales, Tellus, 47A, 974–997, 1995. 

- Thompson, C. J.: Initial conditions for optimal growth in a coupled ocean-atmosphere model of ENSO, J. Atmos. Sci., 55, 537–557, 1998. 

- Toth, Z. and Kalnay, E.: Ensemble forecasting at NCEP: the breeding method, Mon. Wea. Rev., 125, 3297–3318, 1997. 

- Wang, B. and Fang, Z.: Chaotic oscillation of the tropical climate: A dynamic system theory for ENSO, J. Atmos. Sci., 53, 2786– 2802, 1996. 

- Wang, B., Barcilon, A., and Fang, Z.: Stochastic dynamics of El Ni˜no-Southern Oscillation, J. Atoms. Sci., 56, 5–23, 1999. 

- Xue, Y., Cane, Y. M. A., and Zebiak, S. E.: Predictability of a coupled model of ENSO using singular vector analysis. Part I: Optimal growth in seasonal background and ENSO cycles, Mon. 

501 

M. Mu et al.: Conditional nonlinear optimal perturbation 

Wea. Rev., 125, 2043–2056, 1997a. Xue, Y., Cane, Y. M. A., and Zebiak, S. E.: Predictability of a coupled model of ENSO using singular vector analysis. Part II: optimal growth and forecast skill, Mon. Wea. Rev., 125, 2057–2073, 1997b. 

- Zebiak, S. E. and Cane, M. A.: A model El Ni˜no-Southern Oscillation, Mon. Wea. Rev., 115, 2262–2278, 1987.
