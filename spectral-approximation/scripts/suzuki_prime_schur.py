"""Weighted Schur bound for the joint prime translation operator at a=1.

A positive piecewise-constant weight is a rational witness. The checker
partitions every point where a source/destination weight or support changes,
validates the partition using intervals, and checks every possible row sum.
"""
from __future__ import annotations

import math
import mpmath as mp
import numpy as np

from certificate_intervals import binary_fraction,decimal_endpoint,exact_prime_powers
from suzuki_fourier_certificate import midpoint


def partition_patterns(bins):
    if not isinstance(bins,int) or not 1<=bins<=1024:
        raise ValueError('invalid partition size')
    base=[-mp.iv.mpf(1)+mp.iv.mpf(2)*i/bins for i in range(bins+1)]
    terms=[(mp.iv.log(n),mp.iv.log(p)/mp.iv.sqrt(n)) for n,p in exact_prime_powers(7)]
    shifts=[(sign*shift,weight) for shift,weight in terms for sign in [-1,1]]
    events=list(base)
    for shift,_ in shifts:
        for point in base:
            event=point-shift
            if event>-1 and event<1:
                events.append(event)
            elif not (event<-1 or event>1):
                raise ArithmeticError('unresolved support event')
    events.sort(key=lambda value:float(midpoint(value)))
    patterns=[]
    def cell(x):
        scaled=(x+1)*bins/2
        low,high=map(binary_fraction,scaled._mpi_)
        if math.floor(low)!=math.floor(high):
            raise ArithmeticError('interval cell index unresolved')
        return math.floor(low)
    for left,right in zip(events,events[1:]):
        if not left.b<right.a:
            raise ArithmeticError('event partition order not certified')
        sample=(left.b+right.a)/2
        source=cell(sample)
        destinations=[]
        for shift,_ in shifts:
            target=sample+shift
            if target>-1 and target<1:
                destinations.append(cell(target))
            elif target<-1 or target>1:
                destinations.append(-1)
            else:
                raise ArithmeticError('support membership unresolved')
        patterns.append((source,destinations))
    return patterns,[weight for _,weight in shifts]


def propose_weight(bins,iterations=500):
    patterns,coefficients=partition_patterns(bins)
    source=np.array([s for s,_ in patterns])
    destination=np.array([[j if j>=0 else bins for j in t] for _,t in patterns])
    coefficients=np.array([float(midpoint(c)) for c in coefficients])
    weight=np.ones(bins)
    for _ in range(iterations):
        rows=np.append(weight,0)[destination]@coefficients
        out=np.zeros(bins);np.maximum.at(out,source,rows)
        weight=.5*weight+.5*out/(np.mean(out)/np.mean(weight))
        weight/=np.mean(weight)
    return [format(x,'.17g') for x in weight]


def verify_weight(witness):
    bins=witness['bins'];patterns,coefficients=partition_patterns(bins)
    if len(witness['rational_weight'])!=bins:
        raise ValueError('wrong weight dimension')
    weights=[mp.iv.mpf(x) for x in witness['rational_weight']]
    if not all(w>0 for w in weights):
        raise ArithmeticError('Schur weight must be strictly positive')
    upper=mp.iv.mpf(0)
    for source,destinations in patterns:
        ratio=sum((c*weights[j] for c,j in zip(coefficients,destinations) if j>=0),mp.iv.mpf(0))/weights[source]
        if ratio.b>upper:
            upper=ratio.b
    return upper,{'bins':bins,'certified_partition_intervals':len(patterns),
        'joint_prime_norm_upper':decimal_endpoint(upper,'upper'),
        'all_spatial_rows_checked':True,'uses_zeta_zero_data':False}
