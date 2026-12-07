import math
from qb_common import N, I, C, fmt

G = 10


def kin_projectile(r):
    u = r.choice([20, 30, 40, 50, 60]); th = r.choice([30, 45, 60])
    R = u * u * math.sin(math.radians(2 * th)) / G
    return N(f"A projectile is launched with speed {u} m/s at {th}° above the horizontal from level ground. Taking g = 10 m/s², its horizontal range is",
             R, "m", f"R = u² sin2θ / g = {u}² × sin{2*th}° / 10 = {fmt(R)} m.", "medium", "Projectile Motion")


def kin_distance(r):
    v0 = r.choice([0, 5, 10, 15]); a = r.choice([2, 3, 4, 5]); t = r.choice([4, 5, 6, 8, 10])
    s = v0 * t + 0.5 * a * t * t
    return I(f"A car with initial speed {v0} m/s accelerates uniformly at {a} m/s² for {t} s. The distance covered in this time is",
             s, "m", f"s = v₀t + ½at² = {v0}×{t} + ½×{a}×{t}² = {fmt(s)} m.", "easy", "Uniformly Accelerated Motion")


def kin_freefall(r):
    h = r.choice([20, 45, 80, 125, 180, 245, 320]); t = math.sqrt(2 * h / G)
    if r.random() < 0.5:
        return I(f"A stone is dropped from rest from a tower {h} m high. Taking g = 10 m/s², the time taken to reach the ground is",
                 t, "s", f"h = ½gt² → t = √(2h/g) = √(2×{h}/10) = {fmt(t)} s.", "easy", "Free Fall")
    return I(f"A stone is dropped from rest from a tower {h} m high. Taking g = 10 m/s², its speed just before hitting the ground is",
             G * t, "m/s", f"v = √(2gh) = √(2×10×{h}) = {fmt(G*t)} m/s.", "easy", "Free Fall")


def kin_tower(r):
    t = r.choice([3, 4, 5, 6]); u = r.choice([5, 10, 15, 20, 25]);
    if 5 * t <= u: u = 5
    h = 5 * t * t - u * t
    return I(f"A ball is thrown vertically upward with speed {u} m/s from the top of a tower of height {h} m. Taking g = 10 m/s², the time it takes to reach the ground at the foot of the tower is",
             t, "s", f"Taking up as positive: −{h} = {u}t − 5t² → 5t² − {u}t − {h} = 0 → t = {t} s (positive root).", "hard", "Vertical Motion under Gravity")


def kin_river(r):
    u = r.choice([2, 3, 4, 5]); w = r.choice([1, 2, 3, 4]); d = r.choice([100, 200, 300, 400, 600])
    drift = w * d / u
    return N(f"A boat has speed {u} m/s in still water and heads perpendicular to the bank of a {d} m wide river flowing at {w} m/s. The downstream drift when it reaches the other bank is",
             drift, "m", f"Time to cross = {d}/{u} s; drift = {w} × {d}/{u} = {fmt(drift)} m.", "medium", "Relative Motion")


def lom_atwood(r):
    m1 = r.choice([4, 5, 6, 8, 9]); m2 = r.choice([1, 2, 3]);
    a = (m1 - m2) * G / (m1 + m2); T = 2 * m1 * m2 * G / (m1 + m2)
    if r.random() < 0.5:
        return N(f"Masses {m1} kg and {m2} kg hang from a light string over a smooth light pulley (Atwood machine). Taking g = 10 m/s², the acceleration of the system is",
                 a, "m/s²", f"a = (m₁−m₂)g/(m₁+m₂) = ({m1}−{m2})×10/{m1+m2} = {fmt(a)} m/s².", "medium", "Atwood Machine")
    return N(f"Masses {m1} kg and {m2} kg hang from a light string over a smooth light pulley (Atwood machine). Taking g = 10 m/s², the tension in the string is",
             T, "N", f"T = 2m₁m₂g/(m₁+m₂) = 2×{m1}×{m2}×10/{m1+m2} = {fmt(T)} N.", "medium", "Atwood Machine")


def lom_incline(r):
    mu = r.choice([0.25, 0.375, 0.5, 0.625]); a = G * (0.6 - 0.8 * mu)
    return N(f"A block slides down a rough plane inclined at 37° to the horizontal with coefficient of kinetic friction μ = {mu}. Take g = 10 m/s², sin37° = 0.6, cos37° = 0.8. Its acceleration is",
             a, "m/s²", f"a = g(sinθ − μcosθ) = 10(0.6 − {mu}×0.8) = {fmt(a)} m/s².", "medium", "Friction on Incline")


def lom_lift(r):
    m = r.choice([40, 50, 60, 70, 80]); a = r.choice([1, 2, 3, 5]); up = r.random() < 0.5
    n = m * (G + a) if up else m * (G - a)
    return I(f"A person of mass {m} kg stands on a weighing machine in a lift accelerating {'upward' if up else 'downward'} at {a} m/s². Taking g = 10 m/s², the reading of the machine (force) is",
             n, "N", f"N = m(g {'+' if up else '−'} a) = {m}×({G}{'+' if up else '−'}{a}) = {n} N.", "easy", "Apparent Weight")


def lom_connected(r):
    m1 = r.choice([2, 3, 4]); m2 = r.choice([5, 6, 8]); F = r.choice([14, 21, 28, 35, 42, 56])
    T = F * m2 / (m1 + m2)
    return N(f"Two blocks of masses {m1} kg and {m2} kg are connected by a light string on a smooth horizontal surface. A horizontal force of {F} N pulls the {m1} kg block, with the {m2} kg block trailing behind it. The tension in the string is",
             T, "N", f"a = F/(m₁+m₂) = {F}/{m1+m2}. The trailing block is accelerated by T: T = m₂a = {m2}×{F}/{m1+m2} = {fmt(T)} N.", "hard", "Connected Bodies")


def wep_pump(r):
    m = r.choice([300, 600, 900, 1200]); h = r.choice([10, 15, 20, 30])
    P = m * G * h / 60
    return N(f"A pump raises {m} kg of water every minute through a height of {h} m. Taking g = 10 m/s², the useful power delivered is",
             P, "W", f"P = mgh/t = {m}×10×{h}/60 = {fmt(P)} W.", "medium", "Power")


def wep_spring(r):
    q = r.choice([5, 10, 20]); m = r.choice([0.5, 1, 2, 4]); k = m * q * q; x = r.choice([0.05, 0.1, 0.2])
    v = x * q
    return N(f"A {m} kg block compresses a spring of force constant {fmt(k)} N/m by {x} m on a smooth surface and is released. The speed with which it leaves the spring is",
             v, "m/s", f"½kx² = ½mv² → v = x√(k/m) = {x}×√({fmt(k)}/{m}) = {fmt(v)} m/s.", "medium", "Spring Energy")


def wep_work(r):
    F = r.choice([20, 30, 40, 50]); d = r.choice([5, 8, 10, 12]); th = r.choice([30, 45, 60])
    W = F * d * math.cos(math.radians(th))
    return N(f"A force of {F} N acts at {th}° to the direction of displacement and moves a body through {d} m. The work done by the force is",
             W, "J", f"W = Fd cosθ = {F}×{d}×cos{th}° = {fmt(W)} J.", "easy", "Work done by a Force")


def wep_collision(r):
    m1 = r.choice([2, 3, 4, 6]); m2 = r.choice([2, 3, 6, 12]); u = r.choice([4, 6, 8, 10])
    loss = 0.5 * m1 * u * u * m2 / (m1 + m2)
    return N(f"A {m1} kg body moving at {u} m/s collides perfectly inelastically with a stationary {m2} kg body. The loss of kinetic energy in the collision is",
             loss, "J", f"v = m₁u/(m₁+m₂); ΔK = ½m₁u² × m₂/(m₁+m₂) = ½×{m1}×{u}²×{m2}/{m1+m2} = {fmt(loss)} J.", "hard", "Collisions")


def wep_energy(r):
    h = r.choice([5, 20, 45, 80]); v = math.sqrt(2 * G * h)
    return I(f"A small block slides from rest down a smooth curved track and falls through a vertical height of {h} m. Taking g = 10 m/s², its speed at the bottom is",
             v, "m/s", f"mgh = ½mv² → v = √(2gh) = √(2×10×{h}) = {fmt(v)} m/s.", "easy", "Conservation of Energy")


MOI = [("a uniform thin rod of mass M and length L about an axis perpendicular to it through one end", "ML²/3", 1 / 3, "L"),
       ("a uniform thin rod of mass M and length L about a perpendicular axis through its centre", "ML²/12", 1 / 12, "L"),
       ("a solid uniform disc of mass M and radius R about its central axis perpendicular to its plane", "MR²/2", 1 / 2, "R"),
       ("a thin ring of mass M and radius R about a diameter", "MR²/2", 1 / 2, "R"),
       ("a solid sphere of mass M and radius R about a diameter", "2MR²/5", 2 / 5, "R"),
       ("a solid disc of mass M and radius R about a tangent perpendicular to its plane", "3MR²/2", 3 / 2, "R")]


def rot_moi(r):
    d, f, k, ch = r.choice(MOI); M = r.choice([2, 3, 4, 6]); L = r.choice([1, 2, 3])
    I_ = k * M * L * L
    return N(f"The moment of inertia of {d}, with M = {M} kg and {ch} = {L} m, is",
             I_, "kg m²", f"I = {f} = {fmt(k)}×{M}×{L}² = {fmt(I_)} kg m².", "medium", "Moment of Inertia")


def rot_alpha(r):
    M = r.choice([2, 4, 6, 8]); R = r.choice([0.5, 1, 2]); tau = r.choice([6, 10, 12, 20, 24])
    I_ = 0.5 * M * R * R; a = tau / I_
    return N(f"A torque of {tau} N m acts on a uniform solid disc of mass {M} kg and radius {R} m about its central axis. The angular acceleration produced is",
             a, "rad/s²", f"I = ½MR² = {fmt(I_)} kg m²; α = τ/I = {tau}/{fmt(I_)} = {fmt(a)} rad/s².", "medium", "Torque and Angular Acceleration")


KE = {"a thin ring": "1/2", "a solid cylinder": "1/3", "a solid sphere": "2/7", "a hollow thin spherical shell": "2/5"}


def rot_ke_fraction(r):
    b = r.choice(list(KE))
    return C(f"{b.capitalize()} rolls without slipping on a horizontal surface. The fraction of its total kinetic energy that is rotational is",
             KE[b], [v for k, v in KE.items() if v != KE[b]] + ["1/4", "3/5"],
             "For rolling, K_rot/K_total = k/(1+k) where I = kMR²: ring k=1→1/2, solid cylinder k=1/2→1/3, solid sphere k=2/5→2/7, hollow sphere k=2/3→2/5.", "hard", "Rolling Motion")


def rot_skater(r):
    w1 = r.choice([30, 40, 60]); k = r.choice([2, 3, 4])
    return I(f"A skater spinning at {w1} rpm pulls her arms in so that her moment of inertia becomes 1/{k} of its initial value. Her new angular speed (rpm) is",
             w1 * k, "rpm", f"I₁ω₁ = I₂ω₂ → ω₂ = {k}×{w1} = {w1*k} rpm.", "medium", "Angular Momentum Conservation")


ROLL = {"a solid sphere": 2 / 5, "a solid disc": 1 / 2, "a thin ring": 1.0, "a hollow thin sphere": 2 / 3}


def rot_incline(r):
    b = r.choice(list(ROLL)); k = ROLL[b]; a = G * 0.5 / (1 + k)
    return N(f"{b.capitalize()} rolls down, without slipping, a 30° incline. Taking g = 10 m/s², the acceleration of its centre of mass is",
             a, "m/s²", f"a = g sinθ/(1 + I/MR²) = 10×0.5/(1 + {fmt(k)}) = {fmt(a)} m/s².", "hard", "Rolling on an Incline")


def gra_height(r):
    k = r.choice([1, 2, 3, 0.5]); g0 = 9.8
    gp = g0 / (1 + k) ** 2
    return N(f"At a height h = {k}R above Earth's surface (R = Earth's radius), the acceleration due to gravity, taking g = 9.8 m/s² at the surface, is",
             gp, "m/s²", f"g' = g R²/(R+h)² = 9.8/(1+{k})² = {fmt(gp)} m/s².", "medium", "Variation of g")


def gra_escape(r):
    a = r.choice([1, 2, 4, 8]); b = r.choice([1, 2, 4]); ve = 11.2 * math.sqrt(a / b)
    return N(f"The escape velocity from Earth is 11.2 km/s. A planet has {a} times Earth's mass and {b} times Earth's radius. The escape velocity from that planet is",
             ve, "km/s", f"v_e = √(2GM/R) ∝ √(M/R) → 11.2×√({a}/{b}) = {fmt(ve)} km/s.", "medium", "Escape Velocity")


def gra_kepler(r):
    k = r.choice([4, 9, 16, 25]); T1 = r.choice([1, 2, 3]); T2 = T1 * k ** 1.5
    return I(f"Planet A orbits a star with period {T1} years. Planet B has an orbital radius {k} times that of A. The orbital period of B (years) is",
             T2, "years", f"T² ∝ r³ → T₂ = T₁ k^(3/2) = {T1}×{k}^(3/2) = {fmt(T2)} years.", "medium", "Kepler's Laws")


def gra_orbit(r):
    k = r.choice([3, 8, 15, 24]); v0 = 8.0; v = v0 / math.sqrt(1 + k)
    return N(f"A satellite orbits at a height h = {k}R above Earth's surface (R = radius of Earth). If the orbital speed very close to the surface is 8 km/s, the speed of this satellite is",
             v, "km/s", f"v = √(GM/(R+h)) = v₀/√(1+{k}) = 8/{fmt(math.sqrt(1+k))} = {fmt(v)} km/s.", "hard", "Satellites")


def th_isobaric(r):
    n = r.choice([1, 2, 3, 5]); dT = r.choice([10, 20, 50, 100]); W = n * 8.3 * dT
    return N(f"{n} mol of an ideal gas is heated at constant pressure so that its temperature rises by {dT} K. Taking R = 8.3 J/mol K, the work done by the gas is",
             W, "J", f"W = PΔV = nRΔT = {n}×8.3×{dT} = {fmt(W)} J.", "easy", "Work in Thermodynamic Processes")


def th_carnot(r):
    T1 = r.choice([400, 500, 600, 800, 1000]); T2 = r.choice([200, 250, 300]); eta = (1 - T2 / T1) * 100
    return N(f"A Carnot engine works between a source at {T1} K and a sink at {T2} K. Its efficiency (in %) is",
             eta, "%", f"η = 1 − T₂/T₁ = 1 − {T2}/{T1} = {fmt(eta/100)} → {fmt(eta)} %.", "easy", "Carnot Engine")


def th_adiabatic(r):
    T1 = r.choice([300, 400, 450]); T2 = T1 * 4
    return I(f"A monatomic ideal gas (γ = 5/3) initially at {T1} K is compressed adiabatically to 1/8 of its original volume. The final temperature (K) is",
             T2, "K", f"TV^(γ−1) = const → T₂ = T₁ (V₁/V₂)^(2/3) = {T1}×8^(2/3) = {T1}×4 = {T2} K.", "hard", "Adiabatic Process")


def th_calorimetry(r):
    m = r.choice([10, 20, 50, 100]); T = r.choice([20, 40, 60]); Q = m * (80 + T)
    return I(f"Heat required to convert {m} g of ice at 0 °C into water at {T} °C (L = 80 cal/g, c = 1 cal/g °C) is (in cal)",
             Q, "cal", f"Q = mL + mcΔT = {m}×80 + {m}×1×{T} = {Q} cal.", "medium", "Calorimetry")


def th_first_law(r):
    Q = r.choice([500, 800, 1000, 1200]); W = r.choice([200, 300, 400]); dU = Q - W
    return I(f"A gas absorbs {Q} J of heat and does {W} J of work on its surroundings. The change in its internal energy (J) is",
             dU, "J", f"ΔU = Q − W = {Q} − {W} = {dU} J.", "easy", "First Law of Thermodynamics")


def sho_spring(r):
    m, k = r.choice([(1, 100), (4, 100), (1, 25), (9, 100), (4, 25), (16, 100), (1, 4)])
    T = 2 * math.sqrt(m / k)
    return N(f"A block of mass {m} kg attached to a spring of force constant {k} N/m executes SHM. Its time period, in terms of π, is",
             T, "π s", f"T = 2π√(m/k) = 2π√({m}/{k}) = {fmt(T)}π s.", "easy", "Spring-Mass SHM")


def sho_pendulum(r):
    n = r.choice([2, 3, 4, 5])
    return I(f"The time period of a simple pendulum is T. If its length is increased to {n*n} times the original, the new time period will be ___ T (fill in the factor).",
             n, "", f"T ∝ √L → T' = √({n*n}) T = {n}T.", "easy", "Simple Pendulum")


def sho_pipe(r):
    L = r.choice([0.17, 0.34, 0.85]); f = 340 / (4 * L); open_ = r.random() < 0.5
    if open_: f = 340 / (2 * L)
    return N(f"The speed of sound is 340 m/s. The fundamental frequency of a {'pipe open at both ends' if open_ else 'pipe closed at one end'} of length {L} m is",
             f, "Hz", f"f = {'v/2L' if open_ else 'v/4L'} = 340/({'2' if open_ else '4'}×{L}) = {fmt(f)} Hz.", "medium", "Organ Pipes")


def sho_beats(r):
    f1 = r.choice([256, 320, 400, 512]); d = r.choice([2, 4, 5, 8]); 
    return I(f"Two tuning forks of frequencies {f1} Hz and {f1+d} Hz are sounded together. The number of beats heard per second is",
             d, "", f"Beat frequency = |f₁ − f₂| = {d} Hz.", "easy", "Beats")


def sho_string(r):
    mu = r.choice([0.01, 0.04, 0.09]); v = r.choice([20, 30, 40]); T = mu * v * v
    return N(f"A string of linear mass density {mu} kg/m carries transverse waves at {v} m/s. The tension in the string is",
             T, "N", f"v = √(T/μ) → T = μv² = {mu}×{v}² = {fmt(T)} N.", "medium", "Waves on a String")


def sho_vmax(r):
    A = r.choice([0.02, 0.05, 0.1]); w = r.choice([10, 20, 50])
    return N(f"A particle executes SHM with amplitude {A} m and angular frequency {w} rad/s. Its maximum speed is",
             A * w, "m/s", f"v_max = Aω = {A}×{w} = {fmt(A*w)} m/s.", "easy", "SHM Kinematics")


def es_coulomb(r):
    q1 = r.choice([1, 2, 3, 4]); q2 = r.choice([2, 3, 5, 6]); d = r.choice([10, 20, 30, 40])
    F = 9e9 * q1 * 1e-6 * q2 * 1e-6 / (d * 1e-2) ** 2
    return N(f"Two point charges of {q1} μC and {q2} μC are placed {d} cm apart in vacuum (k = 9×10⁹ N m²/C²). The force between them is",
             F, "N", f"F = kq₁q₂/r² = 9×10⁹×{q1}×10⁻⁶×{q2}×10⁻⁶/({d}×10⁻²)² = {fmt(F)} N.", "medium", "Coulomb's Law")


def es_series(r):
    c = r.sample([2, 3, 4, 6, 12], 2)
    Ce = c[0] * c[1] / (c[0] + c[1])
    return N(f"Capacitors of {c[0]} μF and {c[1]} μF are connected in series. The equivalent capacitance is",
             Ce, "μF", f"1/C = 1/{c[0]} + 1/{c[1]} → C = {c[0]}×{c[1]}/{c[0]+c[1]} = {fmt(Ce)} μF.", "easy", "Capacitor Combinations")


def es_energy(r):
    C_ = r.choice([2, 4, 10, 20]); V = r.choice([50, 100, 200]); U = 0.5 * C_ * 1e-6 * V * V
    return N(f"A {C_} μF capacitor is charged to {V} V. The energy stored in it is",
             U, "J", f"U = ½CV² = ½×{C_}×10⁻⁶×{V}² = {fmt(U)} J.", "medium", "Energy in a Capacitor")


def es_potential(r):
    q = r.choice([2, 4, 5, 10]); d = r.choice([0.1, 0.2, 0.5, 3]); V = 9e9 * q * 1e-9 / d
    return N(f"The electric potential at a distance of {d} m from a point charge of {q} nC in vacuum (k = 9×10⁹ SI) is",
             V, "V", f"V = kq/r = 9×10⁹×{q}×10⁻⁹/{d} = {fmt(V)} V.", "medium", "Electric Potential")


def es_plate(r):
    K = r.choice([2, 3, 4, 5]); C0 = r.choice([2, 4, 6])
    return I(f"The capacitance of a parallel-plate capacitor in air is {C0} μF. After filling the space completely with a dielectric of constant {K}, its capacitance (μF) becomes",
             C0 * K, "μF", f"C = Kε₀A/d = K C₀ = {K}×{C0} = {C0*K} μF.", "easy", "Dielectrics")


def ce_network(r):
    R1 = r.choice([2, 4, 6]); R2, R3 = r.choice([(6, 3), (12, 6), (4, 4), (6, 6), (12, 4)])
    Re = R1 + R2 * R3 / (R2 + R3)
    return N(f"A resistor of {R1} Ω is connected in series with a parallel combination of {R2} Ω and {R3} Ω. The equivalent resistance is",
             Re, "Ω", f"R = {R1} + ({R2}×{R3})/({R2}+{R3}) = {fmt(Re)} Ω.", "easy", "Resistor Networks")


def ce_internal(r):
    E = r.choice([6, 12, 24]); rr = r.choice([1, 2]); R = r.choice([4, 10, 22]); I_ = E / (R + rr); V = I_ * R
    return N(f"A cell of emf {E} V and internal resistance {rr} Ω is connected to an external resistance of {R} Ω. The terminal voltage is",
             V, "V", f"I = E/(R+r) = {E}/{R+rr} A; V = IR = {fmt(V)} V.", "medium", "Internal Resistance")


def ce_power(r):
    V = r.choice([110, 220]); R = r.choice([44, 110, 220, 484]); P = V * V / R
    return N(f"A heater of resistance {R} Ω is connected across a {V} V supply. The power dissipated is",
             P, "W", f"P = V²/R = {V}²/{R} = {fmt(P)} W.", "easy", "Electric Power")


def ce_stretch(r):
    n = r.choice([2, 3, 4]); R = r.choice([2, 5, 10])
    return I(f"A wire of resistance {R} Ω is uniformly stretched to {n} times its original length (volume constant). The new resistance (Ω) is",
             R * n * n, "Ω", f"R ∝ L²/V → R' = {n}²×{R} = {R*n*n} Ω.", "hard", "Resistivity")


def mg_force(r):
    q = r.choice([2, 4, 5]); v = r.choice([1e5, 2e5, 5e5]); B = r.choice([0.2, 0.5, 1]); th = r.choice([30, 90])
    F = q * 1e-6 * v * B * math.sin(math.radians(th))
    return N(f"A charge of {q} μC moves with speed {fmt(v)} m/s at {th}° to a uniform magnetic field of {B} T. The magnetic force on it is",
             F, "N", f"F = qvB sinθ = {q}×10⁻⁶×{fmt(v)}×{B}×sin{th}° = {fmt(F)} N.", "medium", "Force on a Moving Charge")


def mg_wire(r):
    I_ = r.choice([5, 10, 20, 50]); d = r.choice([0.05, 0.1, 0.2]); B = 2e-7 * I_ / d
    return N(f"The magnetic field at a perpendicular distance of {d} m from a long straight wire carrying {I_} A is (μ₀/4π = 10⁻⁷ SI)",
             B, "T", f"B = μ₀I/2πr = 2×10⁻⁷×{I_}/{d} = {fmt(B)} T.", "medium", "Biot-Savart Law")


def mg_solenoid(r):
    n = r.choice([500, 1000, 2000]); I_ = r.choice([0.5, 1, 2]); B = 4 * math.pi * 1e-7 * n * I_
    return N(f"A long solenoid has {n} turns per metre and carries {I_} A. The magnetic field inside it is (μ₀ = 4π×10⁻⁷ SI)",
             B, "T", f"B = μ₀nI = 4π×10⁻⁷×{n}×{I_} = {fmt(B)} T.", "medium", "Solenoid")


def mg_parallel(r):
    I1 = r.choice([5, 10, 20]); I2 = r.choice([10, 15, 30]); d = r.choice([0.1, 0.2, 0.5]); f = 2e-7 * I1 * I2 / d
    return N(f"Two long parallel wires {d} m apart carry currents {I1} A and {I2} A in the same direction. The force per unit length between them is",
             f, "N/m", f"F/L = μ₀I₁I₂/2πd = 2×10⁻⁷×{I1}×{I2}/{d} = {fmt(f)} N/m (attractive).", "hard", "Force between Parallel Currents")


def mg_radius(r):
    pairs = {("proton", "α-particle"): "1 : √2", ("α-particle", "proton"): "√2 : 1", ("deuteron", "α-particle"): "1 : 1", ("α-particle", "deuteron"): "1 : 1"}
    (a, b), ans = r.choice(list(pairs.items()))
    return C(f"A {a} and an {b} are accelerated from rest through the same potential difference and enter the same uniform magnetic field perpendicular to it. The ratio of radii of their circular paths r({a}) : r({b}) is",
             ans, ["1 : 2", "2 : 1", "√2 : 1", "1 : √2", "1 : 4"],
             "r = (1/B)√(2mV/q) ∝ √(m/q). Proton: m/q = 1 (units of m_p/e); deuteron: 2; α-particle: 2. Hence the ratios follow.", "hard", "Motion in Magnetic Field")


def em_motional(r):
    B = r.choice([0.2, 0.5, 1]); l = r.choice([0.5, 1, 2]); v = r.choice([2, 5, 10])
    return N(f"A conducting rod of length {l} m moves perpendicular to a uniform field of {B} T with speed {v} m/s. The motional emf induced is",
             B * l * v, "V", f"ε = Blv = {B}×{l}×{v} = {fmt(B*l*v)} V.", "easy", "Motional EMF")


def em_faraday(r):
    n = r.choice([50, 100, 200]); A = r.choice([0.01, 0.02, 0.05]); dB = r.choice([0.5, 1, 2]); dt = r.choice([0.1, 0.2, 0.5]);
    e = n * A * dB / dt
    return N(f"A coil of {n} turns and area {A} m² is placed perpendicular to a magnetic field that changes uniformly by {dB} T in {dt} s. The induced emf is",
             e, "V", f"ε = N A ΔB/Δt = {n}×{A}×{dB}/{dt} = {fmt(e)} V.", "medium", "Faraday's Law")


def em_inductor(r):
    L = r.choice([0.2, 0.5, 2]); I_ = r.choice([2, 4, 5]); U = 0.5 * L * I_ * I_
    return N(f"An inductor of {L} H carries a current of {I_} A. The energy stored in its magnetic field is",
             U, "J", f"U = ½LI² = ½×{L}×{I_}² = {fmt(U)} J.", "easy", "Self Inductance")


def em_transformer(r):
    Np = r.choice([100, 200, 500]); k = r.choice([2, 5, 10]); Vp = r.choice([110, 220])
    return I(f"An ideal step-up transformer has {Np} primary turns and {Np*k} secondary turns. If the primary is connected to {Vp} V ac, the secondary voltage (V) is",
             Vp * k, "V", f"Vs/Vp = Ns/Np = {k} → Vs = {Vp*k} V.", "easy", "Transformer")


def ro_lens(r):
    f = r.choice([10, 15, 20, 30]); u = r.choice([1.5, 2, 3]) * f
    v = u * f / (u - f)
    return N(f"An object is placed {fmt(u)} cm in front of a convex lens of focal length {f} cm. The image distance from the lens is",
             v, "cm", f"1/v − 1/u = 1/f with u = −{fmt(u)}: 1/v = 1/{f} − 1/{fmt(u)} → v = {fmt(v)} cm.", "medium", "Lens Formula")


def ro_mirror(r):
    f = r.choice([10, 15, 20]); u = r.choice([30, 40, 60]); 
    if u <= f: u = 3 * f
    v = u * f / (u - f)
    return N(f"An object is placed {u} cm from a concave mirror of focal length {f} cm. The image forms at what distance (cm) from the mirror?",
             v, "cm", f"1/v + 1/u = 1/f (magnitudes, real image): v = uf/(u−f) = {u}×{f}/({u}−{f}) = {fmt(v)} cm.", "medium", "Mirror Formula")


def ro_critical(r):
    n, ans, ch = r.choice([("2", "30°", "sinC = 1/2"), ("√2", "45°", "sinC = 1/√2"), ("2/√3", "60°", "sinC = √3/2")])
    return C(f"The refractive index of a medium with respect to air is {n}. The critical angle for total internal reflection at its boundary with air is",
             ans, [x for x in ("30°", "45°", "60°", "90°", "15°") if x != ans],
             f"sinC = 1/n → {ch}, so C = {ans}.", "easy", "Total Internal Reflection")


def ro_power(r):
    f1 = r.choice([20, 25, 50]); f2 = r.choice([-20, -50, 100]); P = 100 / f1 + 100 / f2
    return N(f"Two thin lenses of focal lengths {f1} cm and {f2} cm are placed in contact. The power of the combination (in dioptre) is",
             P, "D", f"P = P₁ + P₂ = 100/{f1} + 100/({f2}) = {fmt(P)} D.", "medium", "Lens Power")


def wo_fringe(r):
    lam = r.choice([500, 600, 700]); D = r.choice([1, 1.5, 2]); d = r.choice([0.5, 1, 2])
    b = lam * 1e-9 * D / (d * 1e-3) * 1e3
    return N(f"In Young's double-slit experiment, λ = {lam} nm, slit separation d = {d} mm and screen distance D = {D} m. The fringe width is",
             b, "mm", f"β = λD/d = {lam}×10⁻⁹×{D}/({d}×10⁻³) = {fmt(b)} mm.", "medium", "Young's Double Slit")


def wo_malus(r):
    th, ans = r.choice([(30, "3I₀/4"), (45, "I₀/2"), (60, "I₀/4")])
    return C(f"Unpolarised light of intensity 2I₀ passes through a polariser, and the emerging light then passes through an analyser at {th}° to the polariser. The final intensity is",
             ans, [x for x in ("3I₀/4", "I₀/2", "I₀/4", "I₀", "3I₀/2") if x != ans],
             f"After polariser: I₀. Malus' law: I = I₀cos²{th}° = {ans}.", "medium", "Polarisation")


def wo_brewster(r):
    n, ans = r.choice([("√3", "60°"), ("1", "45°"), ("1/√3", "30°")])
    return C(f"Light is incident on a transparent medium of refractive index {n} such that the reflected light is completely polarised. The angle of incidence is",
             ans, [x for x in ("30°", "45°", "60°", "90°", "0°") if x != ans], f"Brewster's law: tan i_p = n = {n} → i_p = {ans}.", "medium", "Brewster's Law")


def wo_slit(r):
    lam = r.choice([500, 600, 650]); a = r.choice([0.1, 0.2, 0.5]); D = r.choice([1, 2]); w = 2 * lam * 1e-9 * D / (a * 1e-3) * 1e3
    return N(f"Light of wavelength {lam} nm falls on a single slit of width {a} mm; the screen is {D} m away. The width of the central maximum is",
             w, "mm", f"Width = 2λD/a = 2×{lam}×10⁻⁹×{D}/({a}×10⁻³) = {fmt(w)} mm.", "hard", "Diffraction")


def mp_photo(r):
    lam = r.choice([200, 250, 310, 400]); phi = r.choice([2.0, 2.5, 3.0, 4.0]); E = 1240 / lam
    if E <= phi: phi = 1.5
    return N(f"Light of wavelength {lam} nm falls on a metal of work function {phi} eV (use hc = 1240 eV nm). The maximum kinetic energy of the photoelectrons is",
             E - phi, "eV", f"E = 1240/{lam} = {fmt(E)} eV; K_max = E − φ = {fmt(E-phi)} eV.", "medium", "Photoelectric Effect")


def mp_debroglie(r):
    V = r.choice([25, 100, 400, 900]); lam = 12.27 / math.sqrt(V)
    return N(f"An electron is accelerated from rest through {V} V. Using λ = 12.27/√V Å, its de Broglie wavelength is",
             lam, "Å", f"λ = 12.27/√{V} = {fmt(lam)} Å.", "medium", "de Broglie Wavelength")


def mp_bohr(r):
    Z = r.choice([1, 2, 3]); n1, n2 = r.choice([(1, 2), (2, 3), (2, 4), (1, 3)]);
    E = 13.6 * Z * Z * (1 / n1 ** 2 - 1 / n2 ** 2)
    return N(f"Energy of the photon emitted when an electron in a hydrogen-like ion with Z = {Z} jumps from n = {n2} to n = {n1} is (E_n = −13.6Z²/n² eV)",
             E, "eV", f"ΔE = 13.6Z²(1/{n1}² − 1/{n2}²) = {fmt(E)} eV.", "hard", "Bohr Model")


def mp_decay(r):
    T = r.choice([2, 5, 10, 30]); n = r.choice([2, 3, 4]); N0 = r.choice([800, 1600, 640])
    return I(f"A radioactive sample initially has {N0} undecayed nuclei and half-life {T} days. The number of undecayed nuclei after {n*T} days is",
             N0 / 2 ** n, "", f"N = N₀/2^(t/T½) = {N0}/2^{n} = {fmt(N0/2**n)}.", "easy", "Radioactive Decay")


CHAPTERS = [
    ("Kinematics", "Mechanics", [kin_projectile, kin_distance, kin_freefall, kin_tower, kin_river]),
    ("Laws of Motion", "Mechanics", [lom_atwood, lom_incline, lom_lift, lom_connected]),
    ("Work, Energy and Power", "Mechanics", [wep_pump, wep_spring, wep_work, wep_collision, wep_energy]),
    ("Rotational Motion", "Mechanics", [rot_moi, rot_alpha, rot_ke_fraction, rot_skater, rot_incline]),
    ("Gravitation", "Mechanics", [gra_height, gra_escape, gra_kepler, gra_orbit]),
    ("Thermodynamics", "Heat and Waves", [th_isobaric, th_carnot, th_adiabatic, th_calorimetry, th_first_law]),
    ("Oscillations and Waves", "Heat and Waves", [sho_spring, sho_pendulum, sho_pipe, sho_beats, sho_string, sho_vmax]),
    ("Electrostatics", "Electricity and Magnetism", [es_coulomb, es_series, es_energy, es_potential, es_plate]),
    ("Current Electricity", "Electricity and Magnetism", [ce_network, ce_internal, ce_power, ce_stretch]),
    ("Magnetism", "Electricity and Magnetism", [mg_force, mg_wire, mg_solenoid, mg_parallel, mg_radius]),
    ("Electromagnetic Induction", "Electricity and Magnetism", [em_motional, em_faraday, em_inductor, em_transformer]),
    ("Ray Optics", "Optics and Modern Physics", [ro_lens, ro_mirror, ro_critical, ro_power]),
    ("Wave Optics", "Optics and Modern Physics", [wo_fringe, wo_malus, wo_brewster, wo_slit]),
    ("Modern Physics", "Optics and Modern Physics", [mp_photo, mp_debroglie, mp_bohr, mp_decay]),
]
