import math
from fractions import Fraction
from itertools import permutations
from qb_common import N, I, C, fmt, sup


def sg(n):
    return f"{'+' if n >= 0 else '−'} {abs(n)}"


def frac(x):
    x = Fraction(x).limit_denominator(100000)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def frac_wrongs(x, r):
    x = Fraction(x); out = set()
    for dn, dd in [(1, 0), (-1, 0), (0, 1), (2, 0), (0, -1), (1, 1), (3, 0)]:
        n, d = x.numerator + dn, x.denominator + dd
        if d > 0 and n > 0 and Fraction(n, d) != x: out.add(frac(Fraction(n, d)))
    out.add(frac(x * 2)); out.add(frac(x / 2))
    out.discard(frac(x)); return sorted(out)


# ---------- Sets and Relations ----------
def sr_union(r):
    a = r.choice([20, 30, 40, 50]); b = r.choice([15, 25, 35]); i = r.choice([5, 8, 10])
    return I(f"If n(A) = {a}, n(B) = {b} and n(A ∩ B) = {i}, then n(A ∪ B) is", a + b - i, "", f"n(A∪B) = n(A) + n(B) − n(A∩B) = {a}+{b}−{i} = {a+b-i}.", "easy", "Set Operations")


def sr_relations(r):
    n = r.choice([2, 3, 4]); kind, f, nm = r.choice([("all relations", n * n, "2^(n²)"), ("reflexive relations", n * n - n, "2^(n²−n)"), ("symmetric relations", n * (n + 1) // 2, "2^(n(n+1)/2)")])
    return I(f"The number of {kind} on a set with {n} elements is", 2 ** f, "", f"Number of {kind} = {nm} = 2^{f} = {2**f}.", "medium", "Types of Relations")


def sr_functions(r):
    m = r.choice([2, 3, 4]); n = r.choice([4, 5, 6]);
    if r.random() < 0.5:
        return I(f"The number of functions from a set with {m} elements to a set with {n} elements is", n ** m, "", f"Each of {m} elements has {n} choices → {n}^{m} = {n**m}.", "easy", "Functions")
    ans = math.perm(n, m)
    return I(f"The number of one-one functions from a set with {m} elements to a set with {n} elements is", ans, "", f"Number of injections = P({n},{m}) = {ans}.", "medium", "Functions")


def sr_subsets(r):
    n = r.choice([4, 5, 6, 7]); return I(f"The number of proper subsets of a set with {n} elements is", 2 ** n - 1, "", f"Total subsets 2^{n} = {2**n}; excluding the set itself: {2**n-1}.", "easy", "Subsets")


# ---------- Complex Numbers ----------
def cn_modulus(r):
    a, b = r.choice([(3, 4), (5, 12), (8, 15), (6, 8), (7, 24), (9, 12)]); s = r.choice([1, -1])
    return I(f"The modulus of the complex number {a} {'+' if s>0 else '−'} {b}i is", math.hypot(a, b), "", f"|z| = √({a}²+{b}²) = {fmt(math.hypot(a,b))}.", "easy", "Modulus")


def cn_power_i(r):
    n = r.choice([17, 38, 102, 2023, 4051, 999]); val = [1, "i", -1, "-i"][n % 4]
    return C(f"The value of i^{n} is", str(val).replace("-i", "−i").replace("-1", "−1"), [x for x in ["1", "i", "−1", "−i"] if x != str(val).replace("-i", "−i").replace("-1", "−1")],
             f"i⁴ = 1, so i^{n} = i^({n%4}) (since {n} mod 4 = {n%4}).", "easy", "Powers of i")


def cn_power(r):
    n = r.choice([4, 8, 12, 6]); z = (1 + 1j) ** n; z = complex(round(z.real), round(z.imag))
    def s(z):
        a, b = int(z.real), int(z.imag)
        if b == 0: return str(a)
        if a == 0: return f"{b}i"
        return f"{a}{'+' if b>0 else '−'}{abs(b)}i"
    ans = s(z)
    cands = [s((1 + 1j) ** (n // 2)), s(-z), s(z * 1j), s(2 * z), s((1 - 1j) ** n if n % 8 else -z)]
    wr = [c for c in dict.fromkeys(cands) if c != ans]
    return C(f"The value of (1 + i)^{n} is", ans, wr, f"(1+i)² = 2i. So (1+i)^{n} = (2i)^{n//2} = {ans}.", "medium", "De Moivre / Powers")


def cn_division(r):
    c, d = r.choice([(1, 1), (2, 1), (1, 2), (3, 1)]); a, b = r.choice([(2, 3), (4, 2), (5, 5), (1, 7)])
    den = c * c + d * d; re = Fraction(a * c + b * d, den); im = Fraction(b * c - a * d, den)
    ans = f"{frac(re)} {'+' if im>=0 else '−'} {frac(abs(im))}i"
    wrong = [f"{frac(re)} {'−' if im>=0 else '+'} {frac(abs(im))}i", f"{frac(Fraction(a*c-b*d, den))} + {frac(Fraction(b*c+a*d, den))}i", f"{frac(im)} + {frac(re)}i"]
    wrong = [w for w in wrong if w != ans]
    wrong += [f"{frac(re+1)} + {frac(abs(im))}i", f"{frac(re)} + {frac(abs(im)+1)}i"]
    return C(f"({a} + {b}i)/({c} + {d}i) in the form x + iy is", ans, wrong, f"Multiply by the conjugate: ({a}+{b}i)({c}−{d}i)/{den} = {ans}.", "medium", "Division of Complex Numbers")


def cn_omega(r):
    n = r.choice([3, 4, 5, 6, 7, 8]); k = r.choice([1, 2])
    val = sum(complex(math.cos(2 * math.pi * j / 3), math.sin(2 * math.pi * j / 3)) for j in range(1, 1)) 
    # 1 + w^n + w^2n  = 3 if 3|n else 0
    ans = 3 if n % 3 == 0 else 0
    return I(f"If ω is a complex cube root of unity (ω ≠ 1), the value of 1 + ω^{n} + ω^{2*n} is", ans, "", f"If 3 | {n}: ω^{n} = 1 → 1+1+1 = 3; otherwise ω^{n} is a primitive cube root and the sum is 0. Here {n} {'is' if ans else 'is not'} a multiple of 3 → {ans}.", "medium", "Cube Roots of Unity")


# ---------- Quadratic Equations ----------
def qe_sumprod(r):
    p, q = r.choice([(2, 3), (1, 5), (3, 4), (2, 7)]); b = -(p + q); c = p * q
    return I(f"If α and β are the roots of x² {sg(b)}x {sg(c)} = 0, then α² + β² equals", p * p + q * q, "", f"α+β = {-b}, αβ = {c}; α²+β² = ({-b})² − 2×{c} = {p*p+q*q}.", "medium", "Roots and Coefficients")


def qe_equal(r):
    b, c = r.choice([(4, 1), (8, 2), (6, 3), (12, 3), (10, 5)]); k = Fraction(b * b, 4 * c)
    return N(f"The value of k for which kx² + {b}x + {c} = 0 has equal roots is", float(k), "", f"D = b² − 4ac = {b}² − 4k×{c} = 0 → k = {frac(k)}.", "medium", "Discriminant")


def qe_nature(r):
    b, c = r.choice([(4, 4), (2, 5), (5, 6), (3, 5), (6, 9), (1, 1), (7, 10)]); D = b * b - 4 * c
    ans = "real and equal" if D == 0 else ("real and distinct" if D > 0 else "complex conjugates (no real roots)")
    return C(f"The nature of the roots of x² + {b}x + {c} = 0 is", ans, [x for x in ["real and equal", "real and distinct", "complex conjugates (no real roots)", "both irrational"] if x != ans],
             f"Discriminant = {b}² − 4×{c} = {D}.", "easy", "Nature of Roots")


def qe_diff(r):
    p, q = r.choice([(5, 2), (7, 3), (6, 1), (9, 4)]); b = -(p + q); c = p * q
    return I(f"The difference between the roots of x² − {p+q}x + {c} = 0 is (positive value)", p - q, "", f"|α−β| = √((α+β)² − 4αβ) = √({(p+q)**2} − {4*c}) = {p-q}.", "medium", "Roots and Coefficients")


# ---------- Sequences and Series ----------
def sq_ap(r):
    a = r.choice([2, 3, 5, 7]); d = r.choice([2, 3, 4]); n = r.choice([10, 15, 20, 25]); S = n * (2 * a + (n - 1) * d) // 2
    return I(f"The sum of the first {n} terms of the AP {a}, {a+d}, {a+2*d}, … is", S, "", f"S = n/2[2a + (n−1)d] = {n}/2×[{2*a}+{(n-1)*d}] = {S}.", "easy", "Arithmetic Progression")


def sq_gp(r):
    a = r.choice([2, 3, 6, 9]); rr = r.choice([Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4)]); S = a / (1 - rr)
    return N(f"The sum to infinity of the GP {a}, {frac(a*rr)}, {frac(a*rr*rr)}, … is", float(S), "", f"S∞ = a/(1−r) = {a}/(1−{frac(rr)}) = {frac(S)}.", "easy", "Geometric Progression")


def sq_squares(r):
    n = r.choice([5, 8, 10, 12, 15]); S = n * (n + 1) * (2 * n + 1) // 6
    return I(f"The value of 1² + 2² + … + {n}² is", S, "", f"Σk² = n(n+1)(2n+1)/6 = {n}×{n+1}×{2*n+1}/6 = {S}.", "easy", "Sum of Series")


def sq_amgm(r):
    k = r.choice([4, 9, 16, 25, 36, 49]); 
    return I(f"For x > 0, the minimum value of x + {k}/x is", 2 * math.isqrt(k), "", f"By AM–GM, x + {k}/x ≥ 2√{k} = {2*math.isqrt(k)}, with equality at x = {math.isqrt(k)}.", "medium", "AM-GM Inequality")


def sq_terms(r):
    a = r.choice([3, 5, 7]); d = r.choice([2, 3, 4]); n = r.choice([12, 20, 30]); last = a + (n - 1) * d
    return I(f"How many terms are there in the AP {a}, {a+d}, {a+2*d}, …, {last}?", n, "", f"Tₙ = a + (n−1)d → {last} = {a}+(n−1){d} → n = {n}.", "easy", "Arithmetic Progression")


def sq_hm(r):
    a, b = r.choice([(2, 6), (3, 6), (4, 12), (6, 12), (3, 15)]); gm = math.sqrt(a * b); hm = 2 * a * b / (a + b)
    return N(f"The harmonic mean of {a} and {b} is", hm, "", f"HM = 2ab/(a+b) = 2×{a}×{b}/{a+b} = {fmt(hm)}.", "medium", "Means")


# ---------- Matrices and Determinants ----------
def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def md_det2(r):
    a, b, c, d = [r.randint(-4, 7) for _ in range(4)]
    return I(f"The value of the determinant |{a} {b}; {c} {d}| (rows separated by semicolons) is", a * d - b * c, "", f"ad − bc = {a}×{d} − ({b})×({c}) = {a*d-b*c}.", "easy", "Determinants")


def md_det3(r):
    m = [[r.randint(-3, 5) for _ in range(3)] for _ in range(3)]
    return I(f"The value of the 3×3 determinant with rows ({m[0][0]}, {m[0][1]}, {m[0][2]}), ({m[1][0]}, {m[1][1]}, {m[1][2]}), ({m[2][0]}, {m[2][1]}, {m[2][2]}) is", det3(m), "", f"Expanding along the first row gives {det3(m)}.", "medium", "Determinants")


def md_props(r):
    d = r.choice([2, 3, -2, 4]); k = r.choice([2, 3]); n = 3
    if r.random() < 0.5:
        return I(f"If A is a 3×3 matrix with |A| = {d}, then |{k}A| is", k ** 3 * d, "", f"|kA| = kⁿ|A| = {k}³×{d} = {k**3*d}.", "medium", "Properties of Determinants")
    return I(f"If A is a 3×3 matrix with |A| = {d}, then |adj A| is", d * d, "", f"|adj A| = |A|ⁿ⁻¹ = {d}² = {d*d}.", "medium", "Adjoint")


def md_singular(r):
    b, c, d = r.choice([(2, 3, 6), (4, 3, 6), (6, 2, 3), (4, 5, 10), (6, 3, 9)]); lam = Fraction(b * c, d)
    return N(f"The value of λ for which the matrix [[λ, {b}], [{c}, {d}]] is singular is", float(lam), "", f"|A| = {d}λ − {b*c} = 0 → λ = {frac(lam)}.", "medium", "Singular Matrices")


def md_product(r):
    A = [[r.randint(1, 4) for _ in range(2)] for _ in range(2)]; B = [[r.randint(1, 4) for _ in range(2)] for _ in range(2)]
    AB = [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    i, j = r.choice([(0, 0), (0, 1), (1, 0), (1, 1)])
    return I(f"If A = [[{A[0][0]}, {A[0][1]}], [{A[1][0]}, {A[1][1]}]] and B = [[{B[0][0]}, {B[0][1]}], [{B[1][0]}, {B[1][1]}]], the element in row {i+1}, column {j+1} of AB is", AB[i][j], "",
             f"Row {i+1} of A · column {j+1} of B = {A[i][0]}×{B[0][j]} + {A[i][1]}×{B[1][j]} = {AB[i][j]}.", "easy", "Matrix Multiplication")


# ---------- Permutations and Combinations ----------
def pc_word(r):
    w = r.choice(["MISSISSIPPI", "BANANA", "ALLAHABAD", "COMMITTEE", "ENGINEERING", "STATISTICS", "MATHEMATICS"])
    from collections import Counter
    c = Counter(w); ans = math.factorial(len(w))
    for v in c.values(): ans //= math.factorial(v)
    reps = ", ".join(f"{k}×{v}" for k, v in c.items() if v > 1)
    return I(f"The number of distinct arrangements of the letters of the word {w} is", ans, "", f"{len(w)}!/(" + "·".join(f"{v}!" for v in c.values() if v > 1) + f") = {ans} (repeated: {reps}).", "medium", "Arrangements with Repetition")


def pc_committee(r):
    m = r.choice([5, 6, 7, 8]); w = r.choice([4, 5, 6]); a = r.choice([2, 3]); b = r.choice([2, 3]); ans = math.comb(m, a) * math.comb(w, b)
    return I(f"A committee of {a} men and {b} women is to be formed from {m} men and {w} women. The number of ways is", ans, "", f"C({m},{a}) × C({w},{b}) = {math.comb(m,a)}×{math.comb(w,b)} = {ans}.", "medium", "Combinations")


def pc_circular(r):
    n = r.choice([5, 6, 7, 8]); 
    return I(f"The number of ways of seating {n} distinct persons around a circular table is", math.factorial(n - 1), "", f"Circular permutations = ({n}−1)! = {math.factorial(n-1)}.", "easy", "Circular Permutations")


def pc_diag(r):
    n = r.choice([8, 10, 12, 15]); return I(f"The number of diagonals of a convex polygon with {n} sides is", n * (n - 3) // 2, "", f"nC₂ − n = n(n−3)/2 = {n*(n-3)//2}.", "easy", "Geometrical Counting")


def pc_digits(r):
    k = r.choice([5, 6, 7]); r_ = r.choice([3, 4]);
    ans = math.perm(k, r_) - math.perm(k - 1, r_ - 1) if False else (k - 1) * math.perm(k - 1, r_ - 1)
    return I(f"The number of {r_}-digit numbers with distinct digits that can be formed from the digits 0 to {k-1} is", ans, "", f"First digit: {k-1} choices (non-zero); remaining {r_-1} places: P({k-1},{r_-1}) → {k-1}×{math.perm(k-1,r_-1)} = {ans}.", "hard", "Numbers from Digits")


# ---------- Binomial Theorem ----------
def bt_coeff(r):
    n = r.choice([8, 10, 12]); k = r.choice([2, 3, 4, 5]); return I(f"The coefficient of x^{k} in the expansion of (1 + x)^{n} is", math.comb(n, k), "", f"C({n},{k}) = {math.comb(n,k)}.", "easy", "Binomial Coefficients")


def bt_const(r):
    n = r.choice([4, 6, 8, 10]); a = r.choice([1, 2, 3]); ans = math.comb(n, n // 2) * a ** (n // 2)
    return I(f"The term independent of x in the expansion of (x + {a}/x)^{n} is", ans, "", f"T = C({n},k) x^({n}−2k) {a}^k; constant when k = {n//2}: C({n},{n//2})×{a}^{n//2} = {ans}.", "hard", "General Term")


def bt_sum(r):
    a, b, n = r.choice([(2, 1, 5), (3, 1, 4), (2, 3, 3), (1, 1, 10), (3, 2, 3), (2, -1, 7)]); 
    return I(f"The sum of all coefficients in the expansion of ({a}x + {b})^{n} (x set to 1) is", (a + b) ** n, "", f"Put x = 1: ({a}+({b}))^{n} = {(a+b)**n}.", "easy", "Sum of Coefficients")


def bt_remainder(r):
    base = r.choice([7, 9, 11, 13]); e = r.choice([50, 100, 99, 75]); m = r.choice([5, 6, 8, 10])
    ans = pow(base, e, m)
    others = [x for x in range(m) if x != ans]; r.shuffle(others)
    return I(f"The remainder when {base}^{e} is divided by {m} is", ans, "", f"Compute {base}^{e} mod {m} using binomial/cyclic arguments: result {ans}.", "hard", "Binomial Applications", dist=others[:3])


def bt_middle(r):
    n = r.choice([6, 8, 10, 12]); return I(f"The numerically greatest binomial coefficient in the expansion of (1 + x)^{n} is", math.comb(n, n // 2), "", f"For even n, the middle coefficient C({n},{n//2}) = {math.comb(n,n//2)} is greatest.", "easy", "Greatest Coefficient")


# ---------- Probability ----------
def pr_dice(r):
    s = r.choice([4, 5, 6, 7, 8, 9, 10]); cnt = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == s); p = Fraction(cnt, 36)
    return C(f"Two fair dice are thrown. The probability that the sum is {s} is", frac(p), frac_wrongs(p, r), f"Favourable outcomes = {cnt} out of 36 → {frac(p)}.", "easy", "Classical Probability")


def pr_cards(r):
    k = r.choice([2, 3]); p = Fraction(math.comb(4, k), math.comb(52, k))
    return C(f"{k} cards are drawn without replacement from a standard 52-card deck. The probability that all are aces is", frac(p), frac_wrongs(p, r), f"C(4,{k})/C(52,{k}) = {frac(p)}.", "medium", "Without Replacement")


def pr_binom(r):
    n = r.choice([4, 5, 6]); k = r.choice([1, 2, 3]); p = Fraction(math.comb(n, k), 2 ** n)
    return C(f"A fair coin is tossed {n} times. The probability of getting exactly {k} head(s) is", frac(p), frac_wrongs(p, r), f"C({n},{k})/2^{n} = {frac(p)}.", "medium", "Binomial Distribution")


def pr_union(r):
    a, b, i = r.choice([(Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)), (Fraction(3, 5), Fraction(1, 2), Fraction(3, 10)), (Fraction(2, 5), Fraction(1, 4), Fraction(1, 10)), (Fraction(1, 2), Fraction(2, 3), Fraction(1, 3))])
    p = a + b - i
    return C(f"If P(A) = {frac(a)}, P(B) = {frac(b)} and P(A ∩ B) = {frac(i)}, then P(A ∪ B) is", frac(p), frac_wrongs(p, r), f"P(A∪B) = {frac(a)}+{frac(b)}−{frac(i)} = {frac(p)}.", "easy", "Addition Theorem")


def pr_bayes(r):
    w1, w2 = r.choice([(3, 2), (4, 1), (1, 4)]); b1, b2 = r.choice([(2, 3), (1, 4), (3, 2)])
    # bag1: w1 white, b1 black ; bag2: w2 white, b2 black ; choose a bag at random, white ball drawn; P(bag 1 | white)
    p1 = Fraction(w1, w1 + b1); p2 = Fraction(w2, w2 + b2); ans = p1 / (p1 + p2)
    return C(f"Bag I has {w1} white and {b1} black balls; Bag II has {w2} white and {b2} black balls. A bag is chosen at random and one ball drawn; it is white. The probability it came from Bag I is", frac(ans), frac_wrongs(ans, r),
             f"Bayes: P(I|W) = P(W|I)/(P(W|I)+P(W|II)) = {frac(p1)}/({frac(p1)}+{frac(p2)}) = {frac(ans)}.", "hard", "Bayes' Theorem")


# ---------- Limits and Continuity ----------
def lm_sin(r):
    a, b = r.choice([(3, 2), (5, 1), (4, 3), (2, 5), (7, 2)]); 
    return N(f"lim (x→0) sin({a}x)/({b}x) equals", a / b, "", f"Using sinθ/θ → 1: limit = {a}/{b} = {fmt(a/b)}.", "easy", "Standard Limits")


def lm_power(r):
    n = r.choice([3, 4, 5, 6]); a = r.choice([1, 2, 3]); 
    return I(f"lim (x→{a}) (x^{n} − {a**n})/(x − {a}) equals", n * a ** (n - 1), "", f"This is the derivative of xⁿ at x = {a}: {n}×{a}^{n-1} = {n*a**(n-1)}.", "medium", "Limits of Algebraic Functions")


def lm_inf(r):
    a, c = r.choice([(6, 3), (8, 2), (9, 3), (5, 10), (4, 8)]); 
    return N(f"lim (x→∞) ({a}x² + 5x)/({c}x² − 7) equals", a / c, "", f"Divide by x²: limit = {a}/{c} = {fmt(a/c)}.", "easy", "Limits at Infinity")


def lm_cos(r):
    a = r.choice([2, 3, 4, 6]); return N(f"lim (x→0) (1 − cos {a}x)/x² equals", a * a / 2, "", f"1 − cos θ ≈ θ²/2, so the limit is {a}²/2 = {fmt(a*a/2)}.", "medium", "Standard Limits")


def lm_exp(r):
    a = r.choice([2, 3, 5, 7]); return I(f"lim (x→0) (e^({a}x) − 1)/x equals", a, "", f"(e^t − 1)/t → 1 as t → 0, so the limit is {a}.", "easy", "Exponential Limits")


def lm_e(r):
    a = r.choice([2, 3, 5]); return C(f"lim (x→∞) (1 + {a}/x)^x equals", f"e^{a}", [x for x in ["e", f"e^{a+1}", f"e^(1/{a})", f"{a}e"] if x != f"e^{a}"], f"(1 + a/x)^x → e^a; here a = {a}.", "medium", "Number e Limits")


# ---------- Differentiation ----------
def df_poly(r):
    a, b, c = r.choice([(2, 3, 1), (1, -4, 5), (3, 2, -1), (5, -2, 7)]); x0 = r.choice([1, 2, 3]); d = 3 * a * x0 ** 2 + 2 * b * x0 + c
    return I(f"If f(x) = {a}x³ + {b}x² + {c}x + 4, then f′({x0}) is", d, "", f"f′(x) = {3*a}x² + {2*b}x + {c}; f′({x0}) = {d}.", "easy", "Derivatives of Polynomials")


def df_min(r):
    a = r.choice([1, 2, 3]); xm = r.choice([1, 2, 3, 4]); b = -2 * a * xm; c = r.choice([5, 10]); fm = a * xm * xm + b * xm + c
    return I(f"The minimum value of f(x) = {a}x² − {-b}x + {c} is", fm, "", f"f′(x) = {2*a}x − {-b} = 0 at x = {xm}; f({xm}) = {fm}.", "medium", "Maxima and Minima")


def df_tangent(r):
    a = r.choice([1, 2, 3]); x0 = r.choice([1, 2, -1, 3]); 
    return I(f"The slope of the tangent to the curve y = x³ + {a}x at x = {x0} is", 3 * x0 * x0 + a, "", f"dy/dx = 3x² + {a} = 3×{x0}² + {a} = {3*x0*x0+a}.", "easy", "Tangents")


def df_ln(r):
    a = r.choice([2, 3, 4, 5]); b = r.choice([1, 2, 3]); x0 = r.choice([1, 2, 3]); d = Fraction(a, a * x0 + b)
    return C(f"If f(x) = ln({a}x + {b}), then f′({x0}) is", frac(d), frac_wrongs(d, r), f"f′(x) = {a}/({a}x+{b}); at x = {x0}: {a}/{a*x0+b} = {frac(d)}.", "medium", "Chain Rule")


def df_mvt(r):
    a, b = r.choice([(0, 4), (1, 5), (2, 8), (-1, 3), (0, 6)]); 
    return I(f"For f(x) = x² on [{a}, {b}], the value of c given by the Mean Value Theorem is", (a + b) / 2, "", f"f′(c) = (f(b) − f(a))/(b − a) → 2c = {a+b} → c = {fmt((a+b)/2)}.", "medium", "Mean Value Theorem")


def df_product(r):
    n = r.choice([2, 3, 4]); 
    return C(f"If f(x) = x^{n}·eˣ, then f′(1) equals", f"{n+1}e", [x for x in [f"{n}e", f"{n+2}e", "e", f"{n+1}"] if x != f"{n+1}e"], f"f′(x) = eˣ(x^{n} + {n}x^{n-1}); f′(1) = e(1+{n}) = {n+1}e.", "medium", "Product Rule")


# ---------- Integration ----------
def in_power(r):
    n = r.choice([2, 3, 4, 5]); a = r.choice([1, 2, 3]); v = Fraction(a ** (n + 1), n + 1)
    return C(f"The value of ∫₀^{a} x^{n} dx is", frac(v), frac_wrongs(v, r), f"[x^{n+1}/{n+1}] from 0 to {a} = {a}^{n+1}/{n+1} = {frac(v)}.", "easy", "Definite Integrals")


def in_wallis(r):
    n, ans, w = r.choice([(2, "π/4", ["π/2", "1/2", "π/8"]), (3, "2/3", ["1/3", "3/4", "π/4"]), (4, "3π/16", ["π/4", "3/8", "3π/8"]), (5, "8/15", ["2/3", "4/5", "3π/16"])])
    return C(f"The value of ∫₀^(π/2) sin^{n}x dx is", ans, w, "Use Wallis' formula (or reduction): ∫ sinⁿx dx from 0 to π/2 gives " + ans + ".", "hard", "Wallis Integrals")


def in_parts(r):
    q, ans, w = r.choice([("∫₀¹ x eˣ dx", "1", ["e", "e − 1", "0"]), ("∫₁^e ln x dx", "1", ["e", "e − 1", "0"]), ("∫₀¹ 2x e^(x²) dx", "e − 1", ["e", "1", "2e"]), ("∫₀^(π/2) cos x dx", "1", ["0", "2", "π/2"]), ("∫₀^π sin x dx", "2", ["1", "0", "π"])])
    return C(f"The value of {q} is", ans, w, "Integration by parts / substitution gives " + ans + ".", "medium", "Evaluation of Integrals")


def in_area(r):
    a = r.choice([2, 3, 4, 6]); v = Fraction(a ** 3, 6)
    return C(f"The area enclosed between the curves y = x² and y = {a}x is (square units)", frac(v), frac_wrongs(v, r), f"Intersect at x = 0 and {a}; Area = ∫₀^{a} ({a}x − x²)dx = {a}³/2 − {a}³/3 = {frac(v)}.", "hard", "Area under Curves")


def in_arctan(r):
    a = r.choice([1, 2, 4]); ans = f"π/{2*a}"
    return C(f"The value of ∫₀^∞ dx/(x² + {a*a}) is", ans, [x for x in ["π/2", "π/4", "π/8", "π", "π/16"] if x != ans], f"∫ dx/(x²+a²) = (1/a)tan⁻¹(x/a); from 0 to ∞ gives (1/{a})(π/2) = {ans}.", "medium", "Standard Integrals")


# ---------- Differential Equations ----------
ODE = [("d²y/dx² + (dy/dx)³ + y = 0", 2, 1), ("(d³y/dx³)² + (dy/dx)⁴ = x", 3, 2), ("dy/dx + y = sin x", 1, 1), ("(d²y/dx²)³ + dy/dx = 0", 2, 3), ("d³y/dx³ + 2 d²y/dx² + y = 0", 3, 1)]


def de_order(r):
    q, o, d = r.choice(ODE); ask = r.choice(["order", "degree"]); ans = o if ask == "order" else d
    return I(f"The {ask} of the differential equation {q} is", ans, "", f"Order = highest derivative order = {o}; degree = its power (after clearing radicals) = {d}.", "easy", "Order and Degree")


def de_exp(r):
    y0 = r.choice([2, 3, 5]); x = r.choice([2, 3, 4])
    return I(f"If dy/dx = (ln 2)·y and y(0) = {y0}, then y({x}) is", y0 * 2 ** x, "", f"y = y₀e^(x ln 2) = {y0}×2^x; y({x}) = {y0*2**x}.", "medium", "Variable Separable")


def de_if(r):
    a = r.choice([2, 3, 4]); kind = r.choice(["x", "e"])
    if kind == "x": return C(f"The integrating factor of dy/dx + ({a}/x)y = x² is", f"x^{a}", [f"e^{a}x", f"x^{a+1}", f"{a}x", f"x^(−{a})"], f"IF = e^∫({a}/x)dx = e^({a} ln x) = x^{a}.", "medium", "Linear Equations")
    return C(f"The integrating factor of dy/dx + {a}y = sin x is", f"e^({a}x)", [f"x^{a}", f"e^(−{a}x)", f"{a}x", f"e^(x/{a})"], f"IF = e^∫{a}dx = e^({a}x).", "medium", "Linear Equations")


def de_sep(r):
    a, b = r.choice([(3, 4), (5, 12), (6, 8), (8, 15)]); 
    return I(f"The solution of dy/dx = x/y with y(0) = {a} gives y({b}) = (positive value)", math.hypot(a, b), "", f"y dy = x dx → y² = x² + C; C = {a*a}; y({b}) = √({b*b}+{a*a}) = {fmt(math.hypot(a,b))}.", "hard", "Variable Separable")


# ---------- Coordinate Geometry ----------
def cg_dist(r):
    x1, y1, dx, dy = r.choice([(1, 2, 3, 4), (0, 0, 5, 12), (-2, 1, 6, 8), (3, -1, 8, 15)]); 
    return I(f"The distance between the points ({x1}, {y1}) and ({x1+dx}, {y1+dy}) is", math.hypot(dx, dy), "", f"d = √({dx}² + {dy}²) = {fmt(math.hypot(dx,dy))}.", "easy", "Distance Formula")


def cg_section(r):
    m, n = r.choice([(1, 2), (2, 3), (3, 1)]); x1, x2 = r.choice([(1, 11), (2, 12), (-3, 7)]); 
    x = Fraction(m * x2 + n * x1, m + n)
    return C(f"The point dividing the segment from ({x1}, 0) to ({x2}, 0) internally in the ratio {m}:{n} has x-coordinate", frac(x), frac_wrongs(x, r), f"x = (m x₂ + n x₁)/(m + n) = ({m}×{x2} + {n}×{x1})/{m+n} = {frac(x)}.", "medium", "Section Formula")


def cg_area(r):
    p = [(0, 0), (r.choice([4, 6, 8]), 0), (r.choice([1, 2, 3]), r.choice([3, 5, 6]))]; A = Fraction(abs(p[0][0] * (p[1][1] - p[2][1]) + p[1][0] * (p[2][1] - p[0][1]) + p[2][0] * (p[0][1] - p[1][1])), 2)
    return C(f"The area of the triangle with vertices {p[0]}, {p[1]} and {p[2]} is (square units)", frac(A), frac_wrongs(A, r), f"Area = ½|x₁(y₂−y₃) + x₂(y₃−y₁) + x₃(y₁−y₂)| = {frac(A)}.", "easy", "Area of Triangle")


def cg_collinear(r):
    x1, y1, x2, y2 = r.choice([(0, 1, 2, 5), (1, 2, 3, 6), (0, -2, 1, 1), (2, 3, 4, 7)]); x3 = r.choice([5, 6, 7]);
    m = Fraction(y2 - y1, x2 - x1); y3 = y1 + m * (x3 - x1)
    return C(f"The points ({x1}, {y1}), ({x2}, {y2}) and ({x3}, k) are collinear. The value of k is", frac(y3), frac_wrongs(y3, r) if y3 > 0 else [str(int(y3) + 1), str(int(y3) - 1), "0"], f"Slope = {frac(m)}; k = {y1} + {frac(m)}({x3}−{x1}) = {frac(y3)}.", "medium", "Collinearity")


def cg_centroid(r):
    pts = [(r.choice([0, 3, 6]), r.choice([0, 3, 9])), (r.choice([3, 6, 9, 12]), r.choice([3, 6])), (r.choice([6, 9, 12]), r.choice([0, 3, 9]))];
    if len(set(pts)) < 3: pts[2] = (15, 12)
    gx = Fraction(sum(p[0] for p in pts), 3); gy = Fraction(sum(p[1] for p in pts), 3)
    ans = f"({frac(gx)}, {frac(gy)})"
    return C(f"The centroid of the triangle with vertices {pts[0]}, {pts[1]}, {pts[2]} is", ans, [f"({frac(gy)}, {frac(gx)})", f"({frac(gx+1)}, {frac(gy)})", f"({frac(gx)}, {frac(gy+1)})"], "Centroid = (Σx/3, Σy/3).", "easy", "Centroid")


# ---------- Straight Lines ----------
def sl_dist(r):
    (A, B), (x0, y0) = r.choice([(3, 4), (5, 12), (8, 15)]), r.choice([(1, 2), (2, 3), (0, 0), (-1, 4)]); C0 = r.choice([5, 10, -20]); d = Fraction(abs(A * x0 + B * y0 + C0), int(math.hypot(A, B)))
    return C(f"The perpendicular distance of the point ({x0}, {y0}) from the line {A}x + {B}y {sg(C0)} = 0 is", frac(d), frac_wrongs(d, r), f"d = |{A}×{x0} + {B}×{y0} + ({C0})|/√({A}²+{B}²) = {frac(d)}.", "medium", "Distance of a Point from a Line")


def sl_angle(r):
    m1, m2, t = r.choice([(2, Fraction(1, 3), "1"), (3, Fraction(1, 2), "1"), (3, -1, "1/2"), (1, 0, "1")])
    val = abs((m1 - m2) / (1 + m1 * m2)) if 1 + m1 * m2 != 0 else None
    ans = "∞ (perpendicular)" if val is None else frac(val)
    return C(f"The tangent of the acute angle between lines with slopes {frac(m1)} and {frac(m2)} is", ans, [x for x in ["1", "1/2", "2", "1/3", "3"] if x != ans][:4] if val is not None else ["1", "0", "2", "1/2"], "tanθ = |(m₁ − m₂)/(1 + m₁m₂)|; if 1 + m₁m₂ = 0 the lines are perpendicular.", "medium", "Angle between Lines")


def sl_intercept_area(r):
    a, b = r.choice([(2, 3), (4, 5), (6, 4), (3, 8), (5, 6)]); 
    return I(f"The area (square units) of the triangle formed by the line x/{a} + y/{b} = 1 and the coordinate axes is", a * b // 2 if (a * b) % 2 == 0 else a * b / 2, "", f"Intercepts {a} and {b}; Area = ½×{a}×{b} = {fmt(a*b/2)}.", "easy", "Intercept Form")


def sl_parallel(r):
    A, B = r.choice([(3, 4), (5, 12), (8, 15)]); c1, c2 = r.choice([(5, 20), (10, -5), (-10, 15), (8, 18)]); d = Fraction(abs(c1 - c2), int(math.hypot(A, B)))
    return C(f"The distance between the parallel lines {A}x + {B}y + {c1} = 0 and {A}x + {B}y + ({c2}) = 0 is", frac(d), frac_wrongs(d, r), f"d = |c₁−c₂|/√(A²+B²) = |{c1}−({c2})|/{int(math.hypot(A,B))} = {frac(d)}.", "medium", "Parallel Lines")


# ---------- Circles ----------
def ci_radius(r):
    g, f, rr = r.choice([(3, 4, 5), (1, 2, 3), (2, 2, 4), (5, 12, 13)]); c = g * g + f * f - rr * rr
    return I(f"The radius of the circle x² + y² + {2*g}x + {2*f}y {sg(c)} = 0 is", rr, "", f"r = √(g² + f² − c) = √({g*g} + {f*f} − ({c})) = {rr}.", "easy", "Equation of a Circle")


def _tangent(r):
    h, k = r.choice([(0, 0), (1, 1), (2, -1)]); rr, d, L = r.choice([(3, 5, 4), (5, 13, 12), (6, 10, 8), (8, 17, 15), (12, 13, 5)])
    return I(f"A point P is at a distance {d} from the centre of a circle of radius {rr}. The length of the tangent drawn from P to the circle is", L, "", f"L = √(d² − r²) = √({d*d} − {rr*rr}) = {L}.", "medium", "Tangents to Circles")


def ci_chord(r):
    rr, d, h = r.choice([(5, 3, 4), (13, 5, 12), (10, 6, 8), (17, 8, 15), (5, 4, 3)])
    return I(f"A chord of a circle of radius {rr} lies at a distance {d} from the centre. The length of the chord is", 2 * h, "", f"Half-chord = √(r² − d²) = √({rr*rr} − {d*d}) = {h}; chord = {2*h}.", "medium", "Chords")


def ci_tangents(r):
    r1, r2 = r.choice([(5, 3), (7, 2), (6, 4), (9, 3)]); case, d, n = r.choice([("they touch externally", r1 + r2, 3), ("they touch internally", abs(r1 - r2), 1), ("one lies completely inside the other without touching", abs(r1 - r2) - 1 if abs(r1 - r2) > 1 else 0, 0), ("the distance between centres exceeds the sum of radii", r1 + r2 + 3, 4), ("they intersect at two points", (r1 + r2 + abs(r1 - r2)) // 2, 2)])
    if "inside" in case and d <= 0: case, d, n = "they touch internally", abs(r1 - r2), 1
    return I(f"Two circles have radii {r1} and {r2}, and the distance between their centres is {d}. The number of common tangents is", n, "", f"With radii {r1}, {r2} and d = {d}: {case} → {n} common tangent(s).", "hard", "Common Tangents")


# ---------- Conic Sections ----------
def co_parab(r):
    a = r.choice([1, 2, 3, 4, 5]); 
    if r.random() < 0.5: return I(f"The length of the latus rectum of the parabola y² = {4*a}x is", 4 * a, "", f"y² = 4ax with a = {a} → latus rectum = 4a = {4*a}.", "easy", "Parabola")
    return C(f"The focus of the parabola y² = {4*a}x is", f"({a}, 0)", [f"(0, {a})", f"({2*a}, 0)", f"({4*a}, 0)"], f"y² = 4ax with a = {a}; focus (a, 0).", "easy", "Parabola")


def co_ellipse(r):
    a, b, e = r.choice([(5, 3, "4/5"), (13, 5, "12/13"), (10, 6, "4/5"), (5, 4, "3/5"), (17, 8, "15/17")]);
    return C(f"The eccentricity of the ellipse x²/{a*a} + y²/{b*b} = 1 is", e, [x for x in ["3/5", "4/5", "12/13", "5/13", "15/17", "8/17", "1/2"] if x != e][:4], f"e = √(1 − b²/a²) = √(1 − {b*b}/{a*a}) = {e}.", "medium", "Ellipse")


def co_hyper(r):
    a, b, e = r.choice([(3, 4, "5/3"), (5, 12, "13/5"), (4, 3, "5/4"), (8, 15, "17/8"), (12, 5, "13/12")])
    return C(f"The eccentricity of the hyperbola x²/{a*a} − y²/{b*b} = 1 is", e, [x for x in ["5/3", "13/5", "5/4", "17/8", "13/12", "4/3", "3/5"] if x != e][:4], f"e = √(1 + b²/a²) = √(1 + {b*b}/{a*a}) = {e}.", "medium", "Hyperbola")


def co_foci(r):
    a, b = r.choice([(5, 3), (13, 5), (10, 6), (5, 4)]); c = math.isqrt(a * a - b * b)
    return I(f"The distance between the foci of the ellipse x²/{a*a} + y²/{b*b} = 1 is", 2 * c, "", f"c = √(a² − b²) = {c}; distance = 2c = {2*c}.", "medium", "Ellipse")


def co_lr_ellipse(r):
    a, b = r.choice([(5, 3), (6, 3), (10, 5), (8, 4)]); L = Fraction(2 * b * b, a)
    return C(f"The length of the latus rectum of the ellipse x²/{a*a} + y²/{b*b} = 1 is", frac(L), frac_wrongs(L, r), f"L = 2b²/a = 2×{b*b}/{a} = {frac(L)}.", "hard", "Ellipse")


# ---------- Vectors ----------
def ve_dot(r):
    a = [r.randint(-3, 4) for _ in range(3)]; b = [r.randint(-3, 4) for _ in range(3)]
    return I(f"For a⃗ = ({a[0]}, {a[1]}, {a[2]}) and b⃗ = ({b[0]}, {b[1]}, {b[2]}), the scalar product a⃗ · b⃗ is", sum(x * y for x, y in zip(a, b)), "", f"a⃗·b⃗ = {a[0]}×{b[0]} + {a[1]}×{b[1]} + {a[2]}×{b[2]} = {sum(x*y for x,y in zip(a,b))}.", "easy", "Dot Product")


def ve_cross(r):
    a = [r.randint(-2, 4) for _ in range(3)]; b = [r.randint(-2, 4) for _ in range(3)]
    cx = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return N(f"The magnitude of a⃗ × b⃗ for a⃗ = ({a[0]}, {a[1]}, {a[2]}) and b⃗ = ({b[0]}, {b[1]}, {b[2]}) is", math.sqrt(sum(c * c for c in cx)), "", f"a⃗×b⃗ = {cx}; |a⃗×b⃗| = √{sum(c*c for c in cx)} = {fmt(math.sqrt(sum(c*c for c in cx)))}.", "medium", "Cross Product")


def ve_proj(r):
    b = r.choice([(1, 2, 2), (2, 3, 6), (3, 4, 0), (2, 1, 2)]); mag = math.isqrt(sum(x * x for x in b)); k = r.choice([1, 2]); b = tuple(k * x for x in b); mag *= k
    a = [r.randint(-3, 5) for _ in range(3)]; dot = sum(x * y for x, y in zip(a, b))
    return N(f"The scalar projection of a⃗ = ({a[0]}, {a[1]}, {a[2]}) on b⃗ = ({b[0]}, {b[1]}, {b[2]}) is", dot / mag, "", f"a⃗·b⃗ / |b⃗| = {dot}/{mag} = {fmt(dot/mag)}.", "medium", "Projection")


def ve_perp(r):
    a = [r.randint(1, 4), r.randint(1, 4), r.randint(1, 3)]; b = [r.randint(1, 3), r.randint(1, 3)]; lam = Fraction(-(a[0] * b[0] + a[1] * b[1]), a[2])
    return C(f"The value of λ for which a⃗ = ({a[0]}, {a[1]}, {a[2]}) and b⃗ = ({b[0]}, {b[1]}, λ) are perpendicular is", frac(lam), frac_wrongs(lam, r) if lam > 0 else [frac(-lam), frac(lam - 1), frac(lam + 1)], f"a⃗·b⃗ = {a[0]*b[0]+a[1]*b[1]} + {a[2]}λ = 0 → λ = {frac(lam)}.", "medium", "Perpendicular Vectors")


def ve_volume(r):
    m = [[r.randint(0, 3) for _ in range(3)] for _ in range(3)]; d = abs(det3(m))
    return I(f"The volume of the parallelepiped with edges a⃗ = ({m[0][0]}, {m[0][1]}, {m[0][2]}), b⃗ = ({m[1][0]}, {m[1][1]}, {m[1][2]}), c⃗ = ({m[2][0]}, {m[2][1]}, {m[2][2]}) is", d, "", f"Volume = |a⃗·(b⃗×c⃗)| = |det| = {d}.", "hard", "Scalar Triple Product")


# ---------- Three-Dimensional Geometry ----------
def td_dist(r):
    dx, dy, dz = r.choice([(1, 2, 2), (2, 3, 6), (2, 4, 4), (3, 4, 12), (4, 4, 7)]); s = r.choice([1, 2]); dx, dy, dz = dx * s, dy * s, dz * s
    p = (r.randint(-2, 2), r.randint(-2, 2), r.randint(-2, 2)); q = (p[0] + dx, p[1] + dy, p[2] + dz)
    return I(f"The distance between the points {p} and {q} is", math.sqrt(dx * dx + dy * dy + dz * dz), "", f"d = √({dx}² + {dy}² + {dz}²) = {fmt(math.sqrt(dx*dx+dy*dy+dz*dz))}.", "easy", "Distance in 3D")


def td_plane_dist(r):
    n = r.choice([(1, 2, 2), (2, 3, 6), (2, 1, 2), (6, 3, 2)]); mag = math.isqrt(sum(x * x for x in n)); p = (r.randint(-1, 3), r.randint(0, 3), r.randint(-2, 2)); d = r.choice([-4, 6, 12])
    val = Fraction(abs(n[0] * p[0] + n[1] * p[1] + n[2] * p[2] + d), mag)
    return C(f"The distance of the point {p} from the plane {n[0]}x + {n[1]}y + {n[2]}z {sg(d)} = 0 is", frac(val), frac_wrongs(val, r) if val > 0 else ["1", "2", "3"], f"d = |{n[0]}×{p[0]} + {n[1]}×{p[1]} + {n[2]}×{p[2]} + ({d})|/{mag} = {frac(val)}.", "medium", "Distance from a Plane")


def td_dc(r):
    l, m, n = r.choice([(Fraction(1, 3), Fraction(2, 3), Fraction(2, 3)), (Fraction(2, 7), Fraction(3, 7), Fraction(6, 7)), (Fraction(2, 3), Fraction(1, 3), Fraction(2, 3)), (Fraction(6, 7), Fraction(2, 7), Fraction(3, 7))])
    return C(f"If the direction cosines of a line are l = {frac(l)}, m = {frac(m)} and n > 0, then n equals", frac(n), frac_wrongs(n, r), f"l² + m² + n² = 1 → n² = 1 − {frac(l*l)} − {frac(m*m)} = {frac(n*n)} → n = {frac(n)}.", "medium", "Direction Cosines")


def td_plane_int(r):
    n, D = r.choice([((1, 2, 2), 6), ((2, 3, 6), 42), ((2, 1, 2), 6), ((3, 4, 12), 39)]);
    p, q, s = Fraction(D, n[0]), Fraction(D, n[1]), Fraction(D, n[2]); mag = math.isqrt(sum(x * x for x in n)); dist = Fraction(D, mag)
    return C(f"A plane meets the coordinate axes at ({frac(p)}, 0, 0), (0, {frac(q)}, 0) and (0, 0, {frac(s)}). Its distance from the origin is", frac(dist), frac_wrongs(dist, r), f"Plane: {n[0]}x + {n[1]}y + {n[2]}z = {D}; distance = {D}/√({n[0]**2}+{n[1]**2}+{n[2]**2}) = {D}/{mag} = {frac(dist)}.", "hard", "Planes")


def td_angle(r):
    (n1, n2, ans) = r.choice([((1, 0, 0), (0, 1, 0), "90°"), ((1, 1, 0), (1, 0, 0), "45°"), ((1, 1, 0), (0, 1, 1), "60°"), ((1, 0, 0), (1, 0, 0), "0°"), ((1, 1, 1), (1, -1, 0), "90°"), ((1, 0, 1), (0, 0, 1), "45°")])
    return C(f"The acute angle between the planes with normal vectors {n1} and {n2} is", ans, [x for x in ["0°", "30°", "45°", "60°", "90°"] if x != ans], "cosθ = |n₁·n₂|/(|n₁||n₂|).", "medium", "Angle between Planes")


# ---------- Trigonometry ----------
def tr_identity(r):
    q, ans, w = r.choice([("cos20°·cos40°·cos80°", "1/8", ["1/4", "1/16", "1/2"]), ("sin10°·sin30°·sin50°·sin70°", "1/16", ["1/8", "1/32", "1/4"]), ("sin²θ + cos²θ + tan²θ − sec²θ", "0", ["1", "2", "−1"]), ("tan 1°·tan 2°·… ·tan 89°", "1", ["0", "2", "∞"]), ("sin75°cos15° + cos75°sin15°", "1", ["0", "1/2", "√3/2"])])
    return C(f"The value of {q} is", ans, w, "Use standard product-to-sum / complementary-angle identities.", "hard", "Trigonometric Identities")


def tr_count(r):
    k = r.choice([2, 3, 4]); kk, nm = r.choice([(Fraction(1, 2), "1/2"), (Fraction(-1, 2), "−1/2"), (Fraction(1, 3), "1/3")])
    return I(f"The number of solutions of sin({k}x) = {nm} in the interval [0, 2π) is", 2 * k, "", f"sin t = {nm} has 2 solutions per period of t; as t = {k}x covers {k} periods in [0, 2π), the total is {2*k}.", "hard", "Trigonometric Equations")


def tr_height(r):
    th, f = r.choice([(30, 1 / math.sqrt(3)), (45, 1), (60, math.sqrt(3))]); d = r.choice([30, 60, 90, 100]) 
    h = d * f
    return N(f"From a point {d} m from the foot of a tower, the angle of elevation of its top is {th}°. The height of the tower is (take √3 = 1.732)", h, "m", f"h = d tan{th}° = {d}×{fmt(f)} = {fmt(h)} m.", "medium", "Heights and Distances")


def tr_max(r):
    a, b = r.choice([(3, 4), (5, 12), (8, 15), (6, 8)]); 
    return I(f"The maximum value of {a} sinθ + {b} cosθ is", math.hypot(a, b), "", f"Max = √(a² + b²) = √({a*a} + {b*b}) = {fmt(math.hypot(a,b))}.", "medium", "Maximum and Minimum")


def tr_inv(r):
    k = r.choice([1, 2, 3, 4]); 
    if r.random() < 0.5:
        return C(f"The value of sin⁻¹(1/{k+1}) + cos⁻¹(1/{k+1}) is", "π/2", ["π", "π/4", "0", "π/3"], "sin⁻¹x + cos⁻¹x = π/2 for x ∈ [−1, 1].", "easy", "Inverse Trigonometric Functions")
    return C(f"If x·y = 1 and x, y > 0, then tan⁻¹({k}x) + tan⁻¹(y/{k}) equals", "π/2", ["π", "π/4", "0", "tan⁻¹(2)"], f"({k}x)(y/{k}) = xy = 1 with positive terms, so tan⁻¹a + tan⁻¹b = π/2 when ab = 1.", "medium", "Inverse Trigonometric Functions")


def tr_triangle(r):
    a, A, R = r.choice([(10, 30, 10), (6, 30, 6), (8, 30, 8), (14, 30, 14)]);
    return I(f"In a triangle ABC, a = {a} and ∠A = 30°. The circumradius R is", R, "", f"a/sinA = 2R → R = {a}/(2×1/2) = {R}.", "medium", "Properties of Triangles")


CHAPTERS = [
    ("Sets and Relations", "Algebra", [sr_union, sr_relations, sr_functions, sr_subsets]),
    ("Complex Numbers", "Algebra", [cn_modulus, cn_power_i, cn_power, cn_division, cn_omega]),
    ("Quadratic Equations", "Algebra", [qe_sumprod, qe_equal, qe_nature, qe_diff]),
    ("Sequences and Series", "Algebra", [sq_ap, sq_gp, sq_squares, sq_amgm, sq_terms, sq_hm]),
    ("Matrices and Determinants", "Algebra", [md_det2, md_det3, md_props, md_singular, md_product]),
    ("Permutations and Combinations", "Algebra", [pc_word, pc_committee, pc_circular, pc_diag, pc_digits]),
    ("Binomial Theorem", "Algebra", [bt_coeff, bt_const, bt_sum, bt_remainder, bt_middle]),
    ("Probability", "Probability", [pr_dice, pr_cards, pr_binom, pr_union, pr_bayes]),
    ("Limits and Continuity", "Calculus", [lm_sin, lm_power, lm_inf, lm_cos, lm_exp, lm_e]),
    ("Differentiation", "Calculus", [df_poly, df_min, df_tangent, df_ln, df_mvt, df_product]),
    ("Integration", "Calculus", [in_power, in_wallis, in_parts, in_area, in_arctan]),
    ("Differential Equations", "Calculus", [de_order, de_exp, de_if, de_sep]),
    ("Coordinate Geometry", "Coordinate Geometry", [cg_dist, cg_section, cg_area, cg_collinear, cg_centroid]),
    ("Straight Lines", "Coordinate Geometry", [sl_dist, sl_angle, sl_intercept_area, sl_parallel]),
    ("Circles", "Coordinate Geometry", [ci_radius, _tangent, ci_chord, ci_tangents]),
    ("Conic Sections", "Coordinate Geometry", [co_parab, co_ellipse, co_hyper, co_foci, co_lr_ellipse]),
    ("Vectors", "Vectors and 3D Geometry", [ve_dot, ve_cross, ve_proj, ve_perp, ve_volume]),
    ("Three-Dimensional Geometry", "Vectors and 3D Geometry", [td_dist, td_plane_dist, td_dc, td_plane_int, td_angle]),
    ("Trigonometry", "Trigonometry", [tr_identity, tr_count, tr_height, tr_max, tr_inv, tr_triangle]),
]
