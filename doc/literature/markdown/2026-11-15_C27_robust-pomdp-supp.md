## PDF page 1

Robust partially observable Markov decision process
Supplementary Material for T. Osogami, Robust partially observable Markov decision processes
The robust HSVI ﬁnds the robust policy optimized for the worst case in 0 ≤pe ≤ˆpe/κ = 0.5 (i.e., κ = 2). The HSVI
ﬁnds the “optimal” policy with the assumption of pe = ˆpe = 0.1. These algorithms are implemented with Python and run
on a single core of a 2.6 GHz processor. Because the purpose of our experiments is to study the general characteristics of
the robust HSVI, neither the robust HSVI nor the HSVI is optimized for this particular instance.
Figure 2 (a) shows the discounted cumulative reward (here, also denoted as performance ) that is obtained by the robust
policy (solid line) or the optimal policy (dashed line) against the true pe. Each data point shows the average and the
(small) standard deviation over 30 trials, each consisting of 1,000 runs of simulation. The optimal policy has higher
performance (up to 3%) than the robust policy when the true pe is around 0.1, for which the optimal policy is optimized.
The performance of the optimal policy quickly diminishes as the pe deviates from 0.1. For pe > 0.3, the robust policy
has higher performance than the optimal policy. Although the value that gives the worst case is generally not known in
advance, we can infer, for this instance, that pe = 0.5 gives the worst case in the uncertainty set, [0, 0.5]. When the true pe
is 0.5, the robust policy has 32% higher performance than the optimal policy.
Figure 2 (b) shows how the bounds on the (robust) value function at b0 are updated with the robust HSVI (solid line) or
the HSVI (dashed line). The HSVI stops at 10.1 seconds when the lower bound coincides with the upper bound. The
robust HSVI stops at 23.1 seconds when it completes the exhaustive search with a given error bound of 10−6. Recall from
Section 3.3 that the robust HSVI uses the nominal values in constructing the upper bound, so that the upper bound is valid
but, in general, not tight. Giving tight upper bounds is an important future work. Also, there exist many techniques (not
used in our experiments) to improve the efﬁciency of the HSVI, and tailoring these techniques for the robust HSVI is an
interesting direction of future work.
2 3
? 1
?
4
5
6 7 !
Figure 1. Heaven & Hell
0.0
0.2
0.4
0.6
0.8
1.0
True observation error
−10
−9
−8
−7
−6
Simulated cumulative reward
HSVI
Robust HSVI
(a) Performance
0
5
10
15
20
25
Time (sec.)
−11
−10
−9
−8
−7
−6
−5
−4
−3
−2
Bounds
HSVI
Robust HSVI
(b) Bounds
Figure 2. Progress of the bounds updated with robust HSVI
