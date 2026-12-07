"""Shared helpers for the parametric question-bank templates.

Every template returns a dict built by N() (numeric, ratio distractors), I() (integer,
additive distractors) or C() (categorical, fixed strings). The numeric answers are computed
in Python from the sampled parameters, so answer keys are correct by construction.
"""
SUP = str.maketrans("-+0123456789", "⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")


def sup(n):
    return str(n).translate(SUP)


def fmt(v, sig=4):
    v = float(v)
    if v == 0:
        return "0"
    if abs(v - round(v)) < 1e-9 and abs(v) < 1e7:
        return str(int(round(v)))
    s = f"{v:.{sig}g}"
    if "e" in s:
        m, e = s.split("e")
        return f"{m}×10{sup(int(e))}"
    return s


def N(text, val, unit, expl, diff, topic, sig=4, dist=None):
    return dict(kind="num", text=text, val=val, unit=unit, expl=expl, diff=diff, topic=topic, sig=sig, dist=dist)


def I(text, val, unit, expl, diff, topic, dist=None):
    return dict(kind="int", text=text, val=val, unit=unit, expl=expl, diff=diff, topic=topic, sig=6, dist=dist)


def C(text, correct, wrongs, expl, diff, topic):
    return dict(kind="cat", text=text, correct=correct, wrongs=list(wrongs), expl=expl, diff=diff, topic=topic)
