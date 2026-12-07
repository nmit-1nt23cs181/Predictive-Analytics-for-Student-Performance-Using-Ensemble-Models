import math
from qb_common import N, I, C, fmt, sup

R_ = 8.314


# ---------- Atomic Structure ----------
def at_nodes(r):
    n = r.choice([3, 4, 5, 6]); l = r.choice([0, 1, 2]); l = min(l, n - 1)
    nm = "spdf"[l]; rad = n - l - 1
    return I(f"The number of radial nodes in the {n}{nm} orbital is", rad, "", f"Radial nodes = n − l − 1 = {n} − {l} − 1 = {rad}.", "easy", "Nodes")


def at_bohr_radius(r):
    n = r.choice([2, 3, 4]); Z = r.choice([1, 2, 3]); rad = 0.529 * n * n / Z
    return N(f"The radius of the n = {n} Bohr orbit of a hydrogen-like species with Z = {Z} (a₀ = 0.529 Å) is", rad, "Å",
             f"r = 0.529 n²/Z = 0.529×{n}²/{Z} = {fmt(rad)} Å.", "medium", "Bohr Model")


def at_energy(r):
    Z = r.choice([1, 2, 3]); n = r.choice([1, 2, 3, 4]); E = -13.6 * Z * Z / n ** 2
    return N(f"The energy of the electron in the n = {n} level of a species with one electron and atomic number Z = {Z} is", E, "eV",
             f"E = −13.6 Z²/n² = −13.6×{Z}²/{n}² = {fmt(E)} eV.", "medium", "Energy Levels")


def at_orbitals(r):
    n = r.choice([2, 3, 4, 5])
    if r.random() < 0.5:
        return I(f"The maximum number of electrons that can be accommodated in the shell with principal quantum number n = {n} is", 2 * n * n, "", f"2n² = 2×{n}² = {2*n*n}.", "easy", "Quantum Numbers")
    return I(f"The total number of orbitals associated with principal quantum number n = {n} is", n * n, "", f"Number of orbitals = n² = {n*n}.", "easy", "Quantum Numbers")


def at_unpaired(r):
    Z, name, up = r.choice([(24, "Cr", 6), (25, "Mn", 5), (26, "Fe", 4), (27, "Co", 3), (28, "Ni", 2), (29, "Cu", 1), (7, "N", 3), (8, "O", 2), (15, "P", 3), (16, "S", 2)])
    return I(f"The number of unpaired electrons in a ground-state atom of {name} (Z = {Z}) is", up, "", f"Using the electronic configuration (with Cr and Cu exceptions), {name} has {up} unpaired electrons.", "medium", "Electronic Configuration")


# ---------- Chemical Bonding ----------
BO = {"N₂": "3", "O₂": "2", "O₂⁺": "2.5", "O₂⁻": "1.5", "O₂²⁻": "1", "N₂⁺": "2.5", "B₂": "1", "C₂": "2", "NO": "2.5", "He₂⁺": "0.5", "H₂⁻": "0.5", "CO": "3"}


def bd_order(r):
    sp = r.choice(list(BO)); ans = BO[sp]
    return C(f"According to molecular orbital theory, the bond order of {sp} is", ans, [v for v in ["1", "1.5", "2", "2.5", "3", "0.5"] if v != ans],
             f"Bond order = (Nb − Na)/2. For {sp} this works out to {ans}.", "medium", "Molecular Orbital Theory")


HYB = {"CH₄": "sp³", "BF₃": "sp²", "BeCl₂": "sp", "PCl₅": "sp³d", "SF₆": "sp³d²", "XeF₄": "sp³d²", "NH₃": "sp³", "SO₂": "sp²", "ClF₃": "sp³d", "XeF₂": "sp³d", "CO₂": "sp", "H₂O": "sp³", "IF₇": "sp³d³", "SF₄": "sp³d"}


def bd_hyb(r):
    m = r.choice(list(HYB)); ans = HYB[m]
    return C(f"The hybridisation of the central atom in {m} is", ans, [v for v in ["sp", "sp²", "sp³", "sp³d", "sp³d²", "sp³d³"] if v != ans],
             f"Count bond pairs + lone pairs on the central atom of {m} (steric number) → {ans}.", "medium", "Hybridisation")


SHAPE = {"XeF₄": "square planar", "SF₄": "see-saw", "ClF₃": "T-shaped", "NH₃": "trigonal pyramidal", "BrF₅": "square pyramidal", "XeF₂": "linear",
         "H₂O": "bent", "PCl₅": "trigonal bipyramidal", "SF₆": "octahedral", "BF₃": "trigonal planar", "XeO₃": "trigonal pyramidal"}


def bd_shape(r):
    m = r.choice(list(SHAPE)); ans = SHAPE[m]
    pool = ["square planar", "see-saw", "T-shaped", "trigonal pyramidal", "square pyramidal", "linear", "bent", "tetrahedral", "octahedral", "trigonal planar"]
    return C(f"According to VSEPR theory, the shape of {m} is", ans, [x for x in pool if x != ans],
             f"VSEPR: electron-pair geometry and lone pairs on the central atom of {m} give a {ans} shape.", "medium", "VSEPR Theory")


SIGMA = [("CH₃–CH=CH₂ (propene)", 8, 1), ("CH₂=CH–CH=CH₂ (buta-1,3-diene)", 9, 2), ("CH₃–C≡CH (propyne)", 6, 2), ("HC≡C–C≡CH (buta-1,3-diyne)", 5, 4), ("CH₂=C=CH₂ (allene)", 6, 2), ("C₆H₆ (benzene)", 12, 3)]


def bd_sigma_pi(r):
    m, s, p = r.choice(SIGMA); ask = r.choice(["σ", "π"]); ans = s if ask == "σ" else p
    return I(f"The number of {ask} bonds in {m} is", ans, "", f"{m}: {s} σ bonds and {p} π bonds.", "medium", "Sigma and Pi Bonds")


# ---------- Chemical Thermodynamics ----------
def th_gibbs(r):
    dH = r.choice([-100, -50, 40, 60, 90]); dS = r.choice([100, 150, 200, 250]); T = r.choice([300, 400, 500])
    G = dH - T * dS / 1000
    return N(f"For a reaction ΔH = {dH} kJ/mol and ΔS = {dS} J/K mol. The value of ΔG at {T} K is", G, "kJ/mol", f"ΔG = ΔH − TΔS = {dH} − {T}×{dS}/1000 = {fmt(G)} kJ/mol.", "medium", "Gibbs Energy")


def th_dn(r):
    dn = r.choice([-2, -1, 1, 2]); T = r.choice([300, 400, 500]); dU = r.choice([-100, -50, 40, 80])
    dH = dU + dn * R_ * T / 1000
    return N(f"For a gaseous reaction with Δn(g) = {dn}, ΔU = {dU} kJ at {T} K (R = 8.314 J/K mol). ΔH for the reaction is", dH, "kJ", f"ΔH = ΔU + ΔnRT = {dU} + ({dn})×8.314×{T}/1000 = {fmt(dH)} kJ.", "medium", "Enthalpy and Internal Energy")


def th_hess(r):
    a = r.choice([-110, -90, -200]); b = r.choice([-283, -150, -120]);
    return I(f"Given A → B, ΔH = {a} kJ and B → C, ΔH = {b} kJ. The enthalpy change (kJ) for A → C is", a + b, "kJ", f"By Hess's law ΔH = {a} + ({b}) = {a+b} kJ.", "easy", "Hess's Law")


def th_work(r):
    n = r.choice([1, 2, 5]); T = r.choice([300, 400]); k = r.choice([2, 5, 10]);
    w = n * R_ * T * math.log(k) / 1000
    return N(f"The work done (in kJ, magnitude) when {n} mol of an ideal gas expands isothermally and reversibly at {T} K to {k} times its volume is (R = 8.314 J/K mol, ln {k} = {fmt(math.log(k))})", w, "kJ",
             f"|w| = nRT ln(V₂/V₁) = {n}×8.314×{T}×{fmt(math.log(k))}/1000 = {fmt(w)} kJ.", "hard", "Reversible Work")


# ---------- Chemical Equilibrium ----------
def eq_kc(r):
    a, b, c = r.choice([(2, 1, 1), (4, 2, 2), (0.5, 0.5, 1), (1, 1, 2), (3, 1, 3)])
    Kc = c ** 2 / (a * b ** 3)
    return N(f"For N₂ + 3H₂ ⇌ 2NH₃, the equilibrium concentrations are [N₂] = {a} M, [H₂] = {b} M, [NH₃] = {c} M. Kc is", Kc, "", f"Kc = [NH₃]²/([N₂][H₂]³) = {c}²/({a}×{b}³) = {fmt(Kc)}.", "medium", "Equilibrium Constant")


def eq_kp(r):
    a = r.choice([0.2, 0.4, 0.5]); P = r.choice([1, 2, 4]); Kp = a * a * P / (1 - a * a)
    return N(f"PCl₅ ⇌ PCl₃ + Cl₂ is {int(a*100)}% dissociated at a total pressure of {P} atm at equilibrium. Kp is", Kp, "atm", f"Kp = α²P/(1−α²) = {a}²×{P}/(1−{a}²) = {fmt(Kp)} atm.", "hard", "Degree of Dissociation")


LC = [("N₂ + 3H₂ ⇌ 2NH₃ (exothermic)", "pressure is increased", "forward direction"), ("N₂ + 3H₂ ⇌ 2NH₃ (exothermic)", "temperature is increased", "backward direction"),
      ("PCl₅ ⇌ PCl₃ + Cl₂ (endothermic)", "pressure is increased", "backward direction"), ("PCl₅ ⇌ PCl₃ + Cl₂ (endothermic)", "temperature is increased", "forward direction"),
      ("H₂ + I₂ ⇌ 2HI", "pressure is increased", "no change in the position of equilibrium"), ("2SO₂ + O₂ ⇌ 2SO₃ (exothermic)", "a catalyst is added", "no change in the position of equilibrium"),
      ("2SO₂ + O₂ ⇌ 2SO₃ (exothermic)", "pressure is increased", "forward direction"), ("CaCO₃(s) ⇌ CaO(s) + CO₂(g)", "CO₂ is removed continuously", "forward direction")]


def eq_lechatelier(r):
    rx, ch, ans = r.choice(LC)
    return C(f"For the system {rx}, the equilibrium shifts in which direction when {ch}?", ans,
             [x for x in ["forward direction", "backward direction", "no change in the position of equilibrium"] if x != ans] + ["cannot be predicted"],
             "Apply Le Chatelier's principle: the system opposes the change (consider Δn(g) for pressure and ΔH for temperature).", "medium", "Le Chatelier's Principle")


# ---------- Ionic Equilibrium ----------
def ie_weak_acid(r):
    k, c = r.choice([(5, 1), (5, 3), (4, 2), (6, 2), (7, 3), (3, 1), (5, 5)]);
    pH = (k + c) / 2
    return N(f"The pH of a {fmt(10**-c)} M solution of a weak monobasic acid with Ka = {fmt(10**-k)} (assume α << 1) is", pH, "", f"[H⁺] = √(KaC) → pH = ½(pKa + pC) = ½({k}+{c}) = {fmt(pH)}.", "medium", "Weak Acids")


def ie_buffer(r):
    pk = r.choice([4.0, 4.74, 5.0, 9.25]); ratio, d = r.choice([(10, 1), (100, 2), (1, 0), (0.1, -1), (0.01, -2)])
    pH = pk + d
    return N(f"A buffer contains salt and acid in the ratio [salt]/[acid] = {ratio}. If pKa = {pk}, the pH of the buffer is", pH, "", f"pH = pKa + log([salt]/[acid]) = {pk} + log{ratio} = {fmt(pH)}.", "medium", "Buffer Solutions")


def ie_ksp(r):
    typ = r.choice(["AB", "AB₂"]); s = r.choice([1e-3, 2e-3, 1e-4, 2e-5]);
    ksp = s * s if typ == "AB" else 4 * s ** 3
    return N(f"The molar solubility of a sparingly soluble salt of type {typ} is {fmt(s)} mol/L. Its solubility product is", ksp, "",
             f"Ksp = {'s²' if typ=='AB' else '4s³'} = {fmt(ksp)}.", "medium", "Solubility Product")


def ie_strong(r):
    c = r.choice([0.1, 0.01, 0.001]); base = r.random() < 0.5; ba = r.random() < 0.5
    if base and ba:
        oh = 2 * c; pH = 14 + math.log10(oh)
        return N(f"The pH of a {c} M solution of Ba(OH)₂ at 25 °C is", pH, "", f"[OH⁻] = 2×{c} = {fmt(oh)} M → pOH = {fmt(-math.log10(oh))} → pH = {fmt(pH)}.", "medium", "pH of Strong Bases")
    if base:
        return N(f"The pH of a {c} M NaOH solution at 25 °C is", 14 + math.log10(c), "", f"pOH = {fmt(-math.log10(c))} → pH = {fmt(14+math.log10(c))}.", "easy", "pH of Strong Bases")
    return N(f"The pH of a {c} M HCl solution is", -math.log10(c), "", f"pH = −log[H⁺] = {fmt(-math.log10(c))}.", "easy", "pH of Strong Acids")


# ---------- Electrochemistry ----------
def ec_cell(r):
    Ec = r.choice([0.34, 0.80, 0.76, 1.23]); Ea = r.choice([-0.76, -0.44, 0.0, -2.37]); E = Ec - Ea
    return N(f"The standard reduction potentials of the cathode and anode half-cells are {Ec} V and {Ea} V. The standard emf of the cell is", E, "V", f"E°cell = E°cathode − E°anode = {Ec} − ({Ea}) = {fmt(E)} V.", "easy", "Cell Potential")


def ec_nernst(r):
    E0 = r.choice([1.10, 0.46, 0.80]); n = r.choice([1, 2]); k = r.choice([1, 2, 3]); E = E0 - 0.059 / n * k
    return N(f"A cell has E° = {E0} V for a {n}-electron reaction. If Q = 10{sup(k)} at 298 K, its emf using E = E° − (0.059/n) log Q is", E, "V", f"E = {E0} − (0.059/{n})×{k} = {fmt(E)} V.", "medium", "Nernst Equation")


def ec_faraday(r):
    M, n, nm = r.choice([(63.5, 2, "copper"), (108, 1, "silver"), (27, 3, "aluminium")]); I_ = r.choice([2, 5, 10]); t = r.choice([965, 1930, 3860])
    m = M * I_ * t / (n * 96500)
    return N(f"The mass of {nm} (molar mass {M} g/mol, n = {n}) deposited by passing {I_} A for {t} s is (F = 96500 C/mol)", m, "g", f"m = MIt/(nF) = {M}×{I_}×{t}/({n}×96500) = {fmt(m)} g.", "hard", "Faraday's Laws")


def ec_gibbs(r):
    n = r.choice([1, 2, 3]); E = r.choice([0.5, 1.1, 2.0]); G = -n * 96500 * E / 1000
    return N(f"For a cell reaction involving {n} electron(s) with E°cell = {E} V, ΔG° (F = 96500 C/mol) is", G, "kJ/mol", f"ΔG° = −nFE° = −{n}×96500×{E}/1000 = {fmt(G)} kJ/mol.", "medium", "Gibbs Energy and EMF")


# ---------- Chemical Kinetics ----------
def ck_halflife(r):
    n = r.choice([2, 3, 4, 5]); t12 = r.choice([10, 20, 30, 60]); frac = 1 / 2 ** n
    return C(f"A first-order reaction has a half-life of {t12} min. The fraction of reactant remaining after {n*t12} min is", f"1/{2**n}", [f"1/{2**x}" for x in range(1, 8) if x != n][:5],
             f"{n*t12} min = {n} half-lives → (1/2)^{n} = 1/{2**n}.", "easy", "Half-life")


def ck_rate(r):
    m = r.choice([0, 1, 2, 3]); f = r.choice([2, 3, 4])
    return I(f"For a reaction with rate = k[A]^{m}, the rate changes by a factor of (fill in the number) when [A] is multiplied by {f}.", f ** m, "", f"Rate ∝ [A]^{m}, so the factor is {f}^{m} = {f**m}.", "easy", "Order of Reaction")


UNITS = {0: "mol L⁻¹ s⁻¹", 1: "s⁻¹", 2: "L mol⁻¹ s⁻¹", 3: "L² mol⁻² s⁻¹"}


def ck_units(r):
    n = r.choice([0, 1, 2, 3]); ans = UNITS[n]
    return C(f"The unit of the rate constant for a reaction of order {n} (concentration in mol/L, time in s) is", ans, [v for k, v in UNITS.items() if k != n] + ["mol² L⁻² s⁻¹"],
             f"k has units (mol L⁻¹)^(1−n) s⁻¹; for n = {n} it is {ans}.", "medium", "Rate Constant")


def ck_k(r):
    t12 = r.choice([10, 20, 30, 50, 100]); k = 0.693 / t12
    return N(f"The half-life of a first-order reaction is {t12} s. The rate constant (use ln2 = 0.693) is", k, "s⁻¹", f"k = 0.693/t½ = 0.693/{t12} = {fmt(k)} s⁻¹.", "easy", "First Order Kinetics")


# ---------- Solutions ----------
def so_molarity(r):
    w = r.choice([4, 8, 20, 40]); M = r.choice([40, 58.5, 98]); V = r.choice([0.25, 0.5, 1, 2]); c = w / (M * V)
    return N(f"{w} g of a solute (molar mass {M} g/mol) is dissolved in water to make {V} L of solution. The molarity is", c, "mol/L", f"M = w/(M₀V) = {w}/({M}×{V}) = {fmt(c)} mol/L.", "easy", "Concentration Terms")


def so_raoult(r):
    p1, p2 = r.choice([(100, 40), (200, 80), (300, 100)]); x1 = r.choice([0.2, 0.4, 0.5, 0.6]); P = x1 * p1 + (1 - x1) * p2
    return N(f"An ideal solution has mole fraction {x1} of A (P°A = {p1} mmHg) and the remainder B (P°B = {p2} mmHg). The total vapour pressure is", P, "mmHg", f"P = xA P°A + xB P°B = {x1}×{p1} + {fmt(1-x1)}×{p2} = {fmt(P)} mmHg.", "medium", "Raoult's Law")


def so_depression(r):
    i, nm = r.choice([(1, "glucose"), (2, "NaCl"), (3, "CaCl₂")]); m = r.choice([0.1, 0.2, 0.5]); Kf = 1.86
    d = i * Kf * m
    return N(f"The freezing point depression of a {m} molal aqueous solution of {nm} (assume complete dissociation; Kf = 1.86 K kg/mol) is", d, "K", f"ΔTf = i Kf m = {i}×1.86×{m} = {fmt(d)} K.", "medium", "Colligative Properties")


def so_osmotic(r):
    c = r.choice([0.01, 0.05, 0.1]); T = r.choice([273, 300, 310]); pi = c * 0.082 * T
    return N(f"The osmotic pressure of a {c} M solution of a non-electrolyte at {T} K (R = 0.082 L atm/K mol) is", pi, "atm", f"π = CRT = {c}×0.082×{T} = {fmt(pi)} atm.", "medium", "Osmotic Pressure")


# ---------- Coordination Compounds ----------
CX = [("[Fe(CN)₆]⁴⁻", "+2", 6, 0), ("[Fe(H₂O)₆]²⁺", "+2", 6, 4), ("[Co(NH₃)₆]³⁺", "+3", 6, 0), ("[CoF₆]³⁻", "+3", 6, 4), ("[Ni(CN)₄]²⁻", "+2", 4, 0),
      ("[NiCl₄]²⁻", "+2", 4, 2), ("[Cu(NH₃)₄]²⁺", "+2", 4, 1), ("[Mn(CN)₆]³⁻", "+3", 6, 2), ("[Fe(CN)₆]³⁻", "+3", 6, 1), ("[Cr(H₂O)₆]³⁺", "+3", 6, 3)]


def cc_ox(r):
    f, ox, cn, u = r.choice(CX)
    return C(f"The oxidation state of the central metal in {f} is", ox, [x for x in ["+1", "+2", "+3", "+4", "0"] if x != ox], f"Sum of charges on ligands + metal oxidation state = overall charge → {ox}.", "easy", "Oxidation State")


def cc_unpaired(r):
    f, ox, cn, u = r.choice(CX)
    return I(f"The number of unpaired electrons in {f} (consider CN⁻ and NH₃ with Co³⁺ strong-field; H₂O, F⁻, Cl⁻ weak-field) is", u, "", f"Using crystal field theory for the d-configuration with the appropriate field strength → {u} unpaired electron(s).", "hard", "Crystal Field Theory")


def cc_moment(r):
    f, ox, cn, u = r.choice([x for x in CX if x[3] > 0]); mu = math.sqrt(u * (u + 2))
    return N(f"The spin-only magnetic moment of {f} (CN⁻ strong-field; H₂O, F⁻, Cl⁻ weak-field) is", mu, "BM", f"μ = √(n(n+2)) with n = {u}: √{u*(u+2)} = {fmt(mu)} BM.", "hard", "Magnetic Properties")


def cc_cn(r):
    f, ox, cn, u = r.choice(CX)
    return I(f"The coordination number of the central metal in {f} is", cn, "", f"All ligands in {f} are monodentate; number of ligand atoms = {cn}.", "easy", "Coordination Number")


# ---------- Periodic Table ----------
IE = {"Li": 520, "Be": 900, "B": 801, "C": 1086, "N": 1402, "O": 1314, "F": 1681, "Ne": 2081, "Na": 496, "Mg": 738, "Al": 578, "Si": 787, "P": 1012, "S": 1000, "Cl": 1251, "Ar": 1521, "K": 419}
EN = {"H": 2.20, "Li": 0.98, "Be": 1.57, "B": 2.04, "C": 2.55, "N": 3.04, "O": 3.44, "F": 3.98, "Na": 0.93, "Mg": 1.31, "Al": 1.61, "Si": 1.90, "P": 2.19, "S": 2.58, "Cl": 3.16, "K": 0.82}


def pt_ie(r):
    els = r.sample(list(IE), 4); hi = r.random() < 0.5
    ans = max(els, key=IE.get) if hi else min(els, key=IE.get)
    return C(f"Among {', '.join(els)}, the element with the {'highest' if hi else 'lowest'} first ionisation enthalpy is", ans, [e for e in els if e != ans],
             "First ionisation enthalpies (kJ/mol): " + ", ".join(f"{e} {IE[e]}" for e in els) + f". The {'highest' if hi else 'lowest'} is {ans}.", "medium", "Ionisation Enthalpy")


def pt_en(r):
    els = r.sample(list(EN), 4); hi = r.random() < 0.5
    ans = max(els, key=EN.get) if hi else min(els, key=EN.get)
    return C(f"Among {', '.join(els)}, the {'most' if hi else 'least'} electronegative element (Pauling scale) is", ans, [e for e in els if e != ans],
             "Pauling electronegativities: " + ", ".join(f"{e} {EN[e]}" for e in els) + f". The {'highest' if hi else 'lowest'} is {ans}.", "easy", "Electronegativity")


ISO = ["N³⁻", "O²⁻", "F⁻", "Na⁺", "Mg²⁺", "Al³⁺"]


def pt_isoelectronic(r):
    sel = sorted(r.sample(range(6), 4)); sp = [ISO[i] for i in sel]; large = r.random() < 0.5
    ans = sp[0] if large else sp[-1]
    return C(f"Among the isoelectronic species {', '.join(sp)}, the {'largest' if large else 'smallest'} ionic radius is that of", ans, [x for x in sp if x != ans],
             "All have 10 electrons; radius decreases as nuclear charge increases: N³⁻ > O²⁻ > F⁻ > Na⁺ > Mg²⁺ > Al³⁺.", "medium", "Ionic Radii")


def pt_valence(r):
    g = r.choice([1, 2, 13, 14, 15, 16, 17, 18]); v = g if g <= 2 else g - 10; v = 8 if g == 18 else v
    return I(f"An element in group {g} of the modern periodic table has how many valence electrons (He excluded)?", v, "", f"For main-group elements the number of valence electrons is group number (1, 2) or group number − 10 (13–18) → {v}.", "easy", "Periodic Classification")


# ---------- Chemical Reactions (redox & stoichiometry) ----------
OX = [("Mn", "KMnO₄", 7), ("Cr", "K₂Cr₂O₇", 6), ("S", "H₂SO₄", 6), ("S", "Na₂S₂O₃", 2), ("N", "HNO₃", 5), ("Cl", "HClO₄", 7), ("P", "H₃PO₃", 3), ("S", "Na₂S₄O₆ (average)", 2.5), ("Cr", "CrO₂Cl₂", 6), ("N", "NH₄NO₃ (N in NH₄⁺)", -3)]


def cr_ox(r):
    el, comp, ox = r.choice(OX)
    return N(f"The oxidation state of {el} in {comp} is", ox, "", f"Balance charges using standard oxidation states of the other elements → {fmt(ox)}.", "medium", "Oxidation Number", dist=[ox + 1, ox - 1, ox + 2, ox - 2, 0, 4])


def cr_stoich(r):
    m = r.choice([50, 100, 200, 500]); co2 = m / 100 * 44
    return N(f"{m} g of pure CaCO₃ is completely decomposed (CaCO₃ → CaO + CO₂; molar masses: CaCO₃ 100, CO₂ 44 g/mol). The mass of CO₂ produced is", co2, "g", f"moles of CaCO₃ = {m}/100; CO₂ mass = {m}/100×44 = {fmt(co2)} g.", "medium", "Stoichiometry")


def cr_limiting(r):
    h, o = r.choice([(4, 32), (2, 32), (8, 32), (4, 16), (6, 16)])
    nh, no = h / 2, o / 32; mol = min(nh, no / 0.5) ; w = mol * 18
    return N(f"{h} g of H₂ is reacted with {o} g of O₂ (2H₂ + O₂ → 2H₂O; H₂ = 2, O₂ = 32, H₂O = 18 g/mol). The maximum mass of water formed is", w, "g",
             f"Moles: H₂ = {fmt(nh)}, O₂ = {fmt(no)}. Water from H₂ = {fmt(nh)} mol, from O₂ = {fmt(2*no)} mol; limiting gives {fmt(mol)} mol → {fmt(w)} g.", "hard", "Limiting Reagent")


def cr_nfactor(r):
    sp, nf, cond = r.choice([("KMnO₄", 5, "in acidic medium"), ("KMnO₄", 3, "in neutral/weakly basic medium"), ("K₂Cr₂O₇", 6, "in acidic medium"), ("oxalic acid (H₂C₂O₄)", 2, "as a reducing agent"), ("FeSO₄", 1, "oxidised to Fe³⁺")])
    return I(f"The n-factor of {sp} {cond} is", nf, "", f"n-factor = change in oxidation number per formula unit = {nf}.", "medium", "Equivalent Concept")


# ---------- Hydrocarbons ----------
ISOM = {4: 2, 5: 3, 6: 5, 7: 9}


def hc_isomers(r):
    n = r.choice(list(ISOM)); return I(f"The number of structural isomers of the alkane C{n}H{2*n+2} is", ISOM[n], "", f"Known counts: C₄H₁₀ = 2, C₅H₁₂ = 3, C₆H₁₄ = 5, C₇H₁₆ = 9 → {ISOM[n]}.", "medium", "Isomerism in Alkanes")


def hc_dou(r):
    x = r.choice([6, 7, 8, 9, 10]); y = r.choice([6, 8, 10, 12]);
    if 2 * x + 2 - y < 0: y = 2 * x - 2
    d = (2 * x + 2 - y) // 2
    return I(f"The degree of unsaturation of the hydrocarbon C{x}H{y} is", d, "", f"DoU = (2C + 2 − H)/2 = (2×{x}+2−{y})/2 = {d}.", "easy", "Degree of Unsaturation")


ADD = [("propene", "HBr", "2-bromopropane", ["1-bromopropane", "2-bromopropene", "propan-2-ol"]),
       ("propene", "HBr in the presence of peroxide", "1-bromopropane", ["2-bromopropane", "1,2-dibromopropane", "propan-1-ol"]),
       ("2-methylpropene", "HBr", "2-bromo-2-methylpropane", ["1-bromo-2-methylpropane", "1-bromobutane", "2-bromobutane"]),
       ("but-1-ene", "HBr", "2-bromobutane", ["1-bromobutane", "1,2-dibromobutane", "2-bromo-2-methylpropane"]),
       ("propene", "Br₂ in CCl₄", "1,2-dibromopropane", ["1,3-dibromopropane", "2-bromopropane", "1-bromopropane"]),
       ("propene", "water in the presence of dilute H₂SO₄", "propan-2-ol", ["propan-1-ol", "propanal", "propanone"])]


def hc_addition(r):
    a, b, ans, w = r.choice(ADD)
    return C(f"The major product formed when {a} reacts with {b} is", ans, w, "Markovnikov addition gives the more stable carbocation (peroxide effect reverses the regiochemistry for HBr; halogen addition is vicinal).", "medium", "Addition Reactions")


OZ = [("but-2-ene", "two molecules of ethanal"), ("propene", "ethanal and methanal"), ("ethene", "two molecules of methanal"), ("2-methylpropene", "propanone and methanal"), ("2-methylbut-2-ene", "propanone and ethanal")]


def hc_ozone(r):
    a, ans = r.choice(OZ); allp = [x[1] for x in OZ]
    return C(f"Ozonolysis of {a} (followed by Zn/H₂O work-up) gives", ans, [x for x in allp if x != ans][:3], f"Cleavage of C=C gives carbonyl compounds at each carbon: {ans}.", "medium", "Ozonolysis")


def hc_alkyne(r):
    n = r.choice([1, 2, 3]); return I(f"Moles of H₂ required for complete hydrogenation of {n} mol of an acyclic alkyne (one C≡C) are", 2 * n, "", f"Each C≡C takes 2 mol H₂ → {2*n}.", "easy", "Hydrogenation")


# ---------- Organic Chemistry ----------
CARB = ["tertiary carbocation", "secondary carbocation", "primary carbocation", "methyl carbocation"]


def og_carbocation(r):
    s = r.sample(CARB, 3); ans = min(s, key=CARB.index)
    return C(f"The most stable carbocation among {', '.join(s)} is the", ans, [x for x in s if x != ans] + ["none, all are equally stable"],
             "Stability follows hyperconjugation/inductive effect: 3° > 2° > 1° > methyl.", "easy", "Carbocation Stability")


STEREO = [(1, 2), (2, 4), (3, 8), (4, 16)]


def og_stereo(r):
    n, c = r.choice(STEREO)
    return I(f"The maximum number of stereoisomers of a compound with {n} dissimilar chiral centre(s) and no symmetry is", c, "", f"2ⁿ = 2^{n} = {c}.", "medium", "Stereoisomerism")


IUPAC = [("(CH₃)₂CHCH₂CH₃", "2-methylbutane", ["3-methylbutane", "2-ethylpropane", "1,1-dimethylpropane"]), ("CH₃CH(OH)CH₃", "propan-2-ol", ["propan-1-ol", "propanal", "propanone"]),
         ("CH₃CH₂CHO", "propanal", ["propanone", "propan-1-ol", "propanoic acid"]), ("CH₃COCH₃", "propanone", ["propanal", "propan-2-ol", "ethanal"]),
         ("CH₃CH=CHCH₃", "but-2-ene", ["but-1-ene", "2-methylpropene", "butane"]), ("CH₃CH₂COOH", "propanoic acid", ["propanal", "ethanoic acid", "butanoic acid"])]


def og_iupac(r):
    f, ans, w = r.choice(IUPAC)
    return C(f"The IUPAC name of {f} is", ans, w, f"Identify the principal chain and functional group → {ans}.", "easy", "Nomenclature")


IODO_POS = ["ethanal", "propanone", "ethanol", "propan-2-ol", "acetophenone"]
IODO_NEG = ["methanol", "propan-1-ol", "benzaldehyde", "pentan-3-one", "methanal", "propanal"]


def og_iodoform(r):
    ans = r.choice(IODO_POS); w = r.sample(IODO_NEG, 3)
    return C("Which one of the following gives a positive iodoform test?", ans, w, "The iodoform test is positive for CH₃CO– or CH₃CH(OH)– groups.", "medium", "Qualitative Analysis")


# ---------- Biomolecules ----------
VIT = [("Vitamin C", "scurvy"), ("Vitamin D", "rickets"), ("Vitamin B₁", "beri-beri"), ("Vitamin B₁₂", "pernicious anaemia"), ("Vitamin A", "night blindness"), ("Vitamin K", "increased blood-clotting time")]


def bm_vit(r):
    v, d = r.choice(VIT)
    return C(f"Deficiency of {v} causes", d, [x[1] for x in VIT if x[1] != d][:3], f"{v} deficiency → {d}.", "easy", "Vitamins")


def bm_hbond(r):
    a = r.choice([5, 8, 10, 12]); g = r.choice([4, 6, 10, 15]); return I(f"A DNA segment has {a} A–T base pairs and {g} G–C base pairs. The total number of hydrogen bonds holding the two strands is", 2 * a + 3 * g, "", f"A–T has 2 H-bonds, G–C has 3: 2×{a} + 3×{g} = {2*a+3*g}.", "medium", "Nucleic Acids")


def bm_peptide(r):
    n = r.choice([4, 5, 6, 8, 10]); return I(f"The number of peptide bonds in a linear polypeptide made of {n} amino-acid residues is", n - 1, "", f"Peptide bonds = residues − 1 = {n-1}.", "easy", "Proteins")


def bm_carb(r):
    q, a, w = r.choice([("Hydrolysis of sucrose gives", "glucose and fructose", ["glucose and galactose", "two molecules of glucose", "fructose and galactose"]),
                        ("Hydrolysis of lactose gives", "glucose and galactose", ["glucose and fructose", "two molecules of glucose", "fructose and galactose"]),
                        ("Oxidation of glucose with dilute HNO₃ gives", "saccharic acid", ["gluconic acid", "sorbitol", "hexanoic acid"]),
                        ("Complete reduction of glucose with HI/red P gives", "n-hexane", ["hexan-1-ol", "sorbitol", "cyclohexane"]),
                        ("Reaction of glucose with bromine water gives", "gluconic acid", ["saccharic acid", "sorbitol", "fructose"])])
    return C(q, a, w, f"Standard carbohydrate chemistry: {q.lower()} {a}.", "medium", "Carbohydrates")


CHAPTERS = [
    ("Atomic Structure", "Physical", [at_nodes, at_bohr_radius, at_energy, at_orbitals, at_unpaired]),
    ("Chemical Bonding", "Inorganic", [bd_order, bd_hyb, bd_shape, bd_sigma_pi]),
    ("Thermodynamics", "Physical", [th_gibbs, th_dn, th_hess, th_work]),
    ("Chemical Equilibrium", "Physical", [eq_kc, eq_kp, eq_lechatelier]),
    ("Ionic Equilibrium", "Physical", [ie_weak_acid, ie_buffer, ie_ksp, ie_strong]),
    ("Electrochemistry", "Physical", [ec_cell, ec_nernst, ec_faraday, ec_gibbs]),
    ("Chemical Kinetics", "Physical", [ck_halflife, ck_rate, ck_units, ck_k]),
    ("Solutions", "Physical", [so_molarity, so_raoult, so_depression, so_osmotic]),
    ("Coordination Compounds", "Inorganic", [cc_ox, cc_unpaired, cc_moment, cc_cn]),
    ("Periodic Table", "Inorganic", [pt_ie, pt_en, pt_isoelectronic, pt_valence]),
    ("Chemical Reactions", "Physical", [cr_ox, cr_stoich, cr_limiting, cr_nfactor]),
    ("Hydrocarbons", "Organic", [hc_isomers, hc_dou, hc_addition, hc_ozone, hc_alkyne]),
    ("Organic Chemistry", "Organic", [og_carbocation, og_stereo, og_iupac, og_iodoform]),
    ("Biomolecules", "Organic", [bm_vit, bm_hbond, bm_peptide, bm_carb]),
]
