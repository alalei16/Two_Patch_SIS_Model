```markdown
# Behavioral Fatigue, Commuting Rebound and the Geography of Infection in a Two-Patch SIS Model

[English](README.md)

| 脚本 | 作用 |
| --- | --- |
| `model.py` | 绘制双斑块 SIS 模型示意图，展示感染、风险感知、行为疲劳与通勤之间的反馈关系。 |
| `experiment0.py` | 在基准参数下检验状态变量的取值范围、平衡点残差和雅可比矩阵的解析表达式。 |
| `experiment1.py` | 比较感染早期的增长情况与基本再生数预测的入侵阈值。 |
| `experiment2.py` | 求解地方病平衡点，利用比较界和区间算术检验其唯一性。 |
| `experiment3.py` | 比较固定风险下疲劳对通勤的直接影响与完整系统的平衡响应。 |
| `experiment4.py` | 在感知出行风险上升、近似不变和下降时，检验通勤增加的瞬时条件。 |
| `experiment5.py` | 比较有无行为疲劳时各斑块的感染事件数，检测通勤反弹和发病曲线的第二个峰值。 |
| `experiment6.py` | 改变两个居民群体的疲劳累积速率，检验地方病平衡点的局部稳定性。 |
| `contrasts.py` | 比较疲劳调整速度、基准通勤模式及不同居民群体的疲劳对感染事件空间分布的影响。 |
| `run_all.py` | 运行全部实验，核验数值结果，并按论文顺序汇总图片。 |
```
