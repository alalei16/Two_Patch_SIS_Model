```markdown
# Behavioral Fatigue, Commuting Rebound and the Geography of Infection in a Two-Patch SIS Model

[中文](README_zh.md)

| Script | Purpose |
| --- | --- |
| `model.py` | Draws the two-patch SIS model and its feedbacks between infection, risk perception, fatigue and commuting. |
| `experiment0.py` | Checks state bounds, equilibrium residuals and the analytical Jacobian at baseline. |
| `experiment1.py` | Compares early infection growth with the invasion threshold predicted by the basic reproduction number. |
| `experiment2.py` | Computes endemic equilibria and uses comparison bounds and interval arithmetic to check uniqueness. |
| `experiment3.py` | Compares the direct effect of fatigue on commuting at fixed risk with the full equilibrium response. |
| `experiment4.py` | Tests when commuting increases as perceived route risk rises, stays nearly constant or falls. |
| `experiment5.py` | Compares infection events by location with and without fatigue and checks for commuting rebounds and second incidence peaks. |
| `experiment6.py` | Tests local stability of endemic equilibria as fatigue accumulation rates vary in both groups. |
| `contrasts.py` | Tests how fatigue adjustment speed, baseline commuting patterns and group-specific fatigue affect where infections occur. |
| `run_all.py` | Runs the experiments, verifies numerical results and collects the figures in manuscript order. |
```
