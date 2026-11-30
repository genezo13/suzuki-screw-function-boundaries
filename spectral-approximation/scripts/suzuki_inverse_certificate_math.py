"""Interval residual and reconstruction bounds for finite inverse witnesses."""
import mpmath as mp


def weighted_column_gram_upper(bounds):
    """If ||r_j||<=u_j, R*R <= (sum u_j) diag(u_j).

    Triangle followed by weighted Cauchy--Schwarz proves the inequality.
    This retains column scales without a dimension factor on the largest.
    """
    if any(not u>=0 for u in bounds):
        raise ValueError('nonnegative column norm bounds required')
    upper=[u.b for u in bounds]
    total=sum(upper,mp.iv.mpf(0)).b
    return mp.iv.diag([(total*u).b for u in upper])


def frobenius_upper(matrix):
    return mp.iv.sqrt(sum((x**2 for x in matrix),mp.iv.mpf(0))).b


def reconstruction_lower(T,Z,residual_hs_upper,gamma,delta):
    """Lower full form from T*S*T>=delta I and C>=gamma I.

    Freeze V=[T;-Z]; Y=Z*T^-1 is only implicit. Then
    C^-1 B T=Z+C^-1 R_T, so its norm is at most
    ||Z||+||R_T||/gamma. The inverse coordinate map from
    (u,z) to (T u,z-C^-1 B T u) has norm at most
    max(||T||,1)+||Z||+||R_T||/gamma.
    """
    if not gamma>0 or not delta>0 or not residual_hs_upper>=0:
        raise ValueError('positive margins and nonnegative residual required')
    tnorm=frobenius_upper(T)
    diagonal=tnorm if tnorm>1 else mp.iv.mpf(1)
    mapnorm=(diagonal+frobenius_upper(Z)+residual_hs_upper/gamma).b
    margin=delta.a if delta.a<gamma.a else gamma.a
    return (margin/mapnorm**2).a,mapnorm
