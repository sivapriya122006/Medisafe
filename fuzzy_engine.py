import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ── Universe of discourse ────────────────────────────────────────────────────
sev_a = ctrl.Antecedent(np.arange(0, 11, 1), 'severity_a')
sev_b = ctrl.Antecedent(np.arange(0, 11, 1), 'severity_b')
risk   = ctrl.Consequent(np.arange(0, 11, 1), 'risk')

# ── Membership functions — Fuzzification ────────────────────────────────────
sev_a['low']    = fuzz.trimf(sev_a.universe, [0, 0, 4])
sev_a['medium'] = fuzz.trimf(sev_a.universe, [2, 5, 8])
sev_a['high']   = fuzz.trimf(sev_a.universe, [6, 10, 10])

sev_b['low']    = fuzz.trimf(sev_b.universe, [0, 0, 4])
sev_b['medium'] = fuzz.trimf(sev_b.universe, [2, 5, 8])
sev_b['high']   = fuzz.trimf(sev_b.universe, [6, 10, 10])

risk['safe']      = fuzz.trimf(risk.universe, [0, 0, 4])
risk['mild']      = fuzz.trimf(risk.universe, [2, 5, 8])
risk['dangerous'] = fuzz.trimf(risk.universe, [6, 10, 10])

# ── Fuzzy Rules — Rule Evaluation ────────────────────────────────────────────
rules = [
    ctrl.Rule(sev_a['low']    & sev_b['low'],    risk['safe']),
    ctrl.Rule(sev_a['low']    & sev_b['medium'], risk['safe']),
    ctrl.Rule(sev_a['medium'] & sev_b['low'],    risk['safe']),
    ctrl.Rule(sev_a['low']    & sev_b['high'],   risk['mild']),
    ctrl.Rule(sev_a['high']   & sev_b['low'],    risk['mild']),
    ctrl.Rule(sev_a['medium'] & sev_b['medium'], risk['mild']),
    ctrl.Rule(sev_a['medium'] & sev_b['high'],   risk['dangerous']),
    ctrl.Rule(sev_a['high']   & sev_b['medium'], risk['dangerous']),
    ctrl.Rule(sev_a['high']   & sev_b['high'],   risk['dangerous']),
]

risk_ctrl   = ctrl.ControlSystem(rules)
risk_sim    = ctrl.ControlSystemSimulation(risk_ctrl)

def check_interaction(score_a: float, score_b: float) -> dict:
    """
    Fuzzy Inference System — 3 step process:
    1. Fuzzification  : convert crisp scores to linguistic variables
    2. Rule Evaluation: fire matching fuzzy rules
    3. Defuzzification: produce crisp output score
    """
    score_a = max(0, min(10, float(score_a)))
    score_b = max(0, min(10, float(score_b)))

    risk_sim.input['severity_a'] = score_a
    risk_sim.input['severity_b'] = score_b
    risk_sim.compute()

    output = risk_sim.output['risk']

    if output < 3.5:
        level = "safe"
    elif output < 6.5:
        level = "mild"
    else:
        level = "dangerous"

    return {"score": output, "level": level}
