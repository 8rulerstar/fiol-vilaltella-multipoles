"""Small rational inequalities in the alternative all-q proof. Python 3.10+."""
from fractions import Fraction as Q
from math import factorial, ceil

if not __debug__:
    raise SystemExit("Run without -O.")


def z(k):
    return {3: Q(2, 3), 4: Q(1, 2), 5: Q(5, 12), 6: Q(7, 20),
            7: Q(1, 3), 8: Q(3, 10), 9: Q(1, 4)}.get(k, Q(3, k))


def f(k):
    if k < 3:
        return Q(1)
    return z(k) + 2 * (1-z(k)) / k


def mass(h):
    return sum(Q(factorial(j)*j**(h-j), factorial(h))*f(j)**2
               for j in range(1, h))


def T(k, r):
    return Q(k**r, factorial(k))


def loss(h, r, last):
    return f(h)**2 * sum(T(i, r) for i in range(1, last+1))/(2*T(h, r))


def gain(h, offset, lower):
    k = h+offset
    exponent = Q(2*h*(h-1), k*(k-1))
    assert f(k)**exponent.numerator <= (1-lower)**exponent.denominator
    return lower


for k in range(3, 10):
    for i in range(1, k-1):
        assert k**(i*k)*z(k).denominator**(k-1) <= (
            z(k).numerator**(k-1)*(i+1)**(k*(k-1)))
    print("k, z, f", k, z(k), f(k))

for h, bounds in [
        (3, (Q(1,5), Q(1,4), Q(1,5))),
        (4, (Q(2,5), Q(2,5), Q(9,25))),
        (5, (Q(1,2), Q(1,2), Q(9,20))),
        (6, (Q(27,50),)*3),
        (7, (Q(3,5),)*3)]:
    for i, b in enumerate(bounds):
        gain(h, i, b)
    print("h, M, gains >=", h, mass(h), *bounds)
assert mass(5)<1 and mass(6)<Q(9,10) and mass(7)<1
assert 7*f(7)**2 + f(6)**2 < 3
assert Q(34**2, 8**3) + Q(3,5)**2 < 3
# h >= 8. Bounds using the envelope f(k) <= (5k-6)/k^2.
for i in range(3):
    k = 8 + i
    exp = Q(2*8*7, k*(k-1))
    assert Q(5*k-6, k*k)**exp.numerator < Q(2,5)**exp.denominator

for h, r, last, limit in [
        (3,3,1,Q(1,5)), (3,5,2,Q(1,6)), (4,4,2,Q(2,5)),
        (4,5,3,Q(2,5)), (4,6,3,Q(3,10)), (5,7,4,Q(3,8))]:
    value = loss(h, r, last)
    assert value < limit, (value, limit)
    print("loss", h, r, last, value, "<", limit)
assert ceil(T(3,4)/f(3)**2) == 18
assert Q(18,4)>T(2,4)/2+T(1,4)/3
print("PASS")
