---
layout: project
title: Hydropower Scheduling with Mixed-Integer Linear Programming
permalink: /research/hydro-scheduling/
math: true
code: https://github.com/MRDanesh/hydro-milp-scheduling
glance:
  problem: "A hydro plant with a small reservoir can hold water back when electricity is cheap and release it when it is expensive. When should each turbine run, and how much water should it use?"
  role: "Self-directed project: data pipeline, MILP formulation in Pyomo, linearization, uncertainty study and historical back-test."
  methods: "Mixed-integer linear programming (Pyomo; HiGHS, Gurobi), piecewise-linear turbine curves, fixed-point iteration for the head, log-AR(1) inflow scenarios with Monte Carlo, rolling-horizon re-optimization."
  outcome: "Using the reservoir raises weekly revenue by 26% over run-of-river, and by 15 to 35% over 50 random inflow scenarios. A daily re-planning loop with a naive inflow forecast keeps 99.4% of the perfect-foresight revenue over four historical weeks."
---

Electricity prices in Ontario change every hour. They peak in the morning and evening, drop at night, and drop further at weekends. A hydro plant with even a small reservoir can use this: it stores river water while prices are low and turns it into electricity when they are high. The catch is that turbines cannot run at any flow. Each one is either off or between a minimum and a maximum flow, every start costs money, and a unit that has just started or stopped has to stay that way for a few hours. These on/off rules make the weekly schedule a mixed-integer problem.

I wrote this schedule as a mixed-integer linear program (MILP) for a small plant with one reservoir and two turbines, and drove it with real data: hourly day-ahead prices from the IESO and five-minute river flows from the Grand River at Galt (Water Survey of Canada station 02GA003), for November 2026. The plant itself is hypothetical, sized so that the river fits its turbines: a reservoir of 1 to 4 hm³ and two units of 15 and 10 m³/s, about 5.4 MW in total.

<figure>
  <img src="/images/optimization/hydro-week.png" alt="Day-ahead price, unit power and reservoir storage over one week of optimized operation">
  <figcaption>One week of optimized operation (Nov 4–10, 2026). Top: day-ahead price and the power of the two units. Bottom: reservoir storage, which rises while the plant is off in cheap hours and falls during the price peaks.</figcaption>
</figure>

## The model

The plant decides, for every hour $$t$$ and unit $$u$$, the turbine flow $$q_{u,t}$$ and whether the unit is on ($$x_{u,t} = 1$$), starts ($$y_{u,t} = 1$$) or stops ($$z_{u,t} = 1$$). It maximizes the energy revenue minus the start-up costs,

$$\max \; \sum_{t}\sum_{u} \lambda_t\, p_{u,t} \;-\; \sum_{t}\sum_{u} C^{\mathrm{su}}_u\, y_{u,t},$$

where $$\lambda_t$$ is the price in \\$/MWh and $$p_{u,t}$$ the power in MW. The reservoir storage $$S_t$$ (in hm³) follows a water balance with the river inflow $$I_t$$ and the spill $$s_t$$. The factor $$C = 0.0036$$ converts a flow of 1 m³/s over one hour into hm³:

$$S_t = S_{t-1} + C\Big(I_t - \sum_u q_{u,t} - s_t\Big), \qquad 1 \le S_t \le 4, \qquad S_{168} \ge 2.5 .$$

The last condition stops the optimizer from emptying the reservoir at the end of the week. The turbine rules are linear in the binary variables:

$$\underline{q}_u\, x_{u,t} \le q_{u,t} \le \overline{q}_u\, x_{u,t}, \qquad y_{u,t} - z_{u,t} = x_{u,t} - x_{u,t-1},$$

$$\sum_{k=t-2}^{t} y_{u,k} \le x_{u,t}, \qquad \sum_{k=t-1}^{t} z_{u,k} \le 1 - x_{u,t}.$$

The first pair keeps the flow at zero or inside its operating range and links a start or a stop to a change in the on/off state. The second pair forces a unit to stay on for at least 3 hours after a start and off for at least 2 hours after a stop.

## Linearizing the physics

The power of a turbine is $$p = G\,\eta(q)\,q\,h$$, with $$G = 9.81 \times 10^{-3}$$ MW per (m³/s · m), an efficiency $$\eta(q)$$ that peaks at 80% of the maximum flow, and a head $$h$$ that grows from 22 m to 28 m as the reservoir fills. This is nonlinear in two ways, and I handled them separately.

**Efficiency.** At a fixed head, $$p(q)$$ is replaced by four straight segments over the operating range, with breakpoints $$P^{(i)} = p(q^{(i)}, 25\ \text{m})$$. Because the efficiency first rises and then falls, the curve is not concave, so an LP could fill the segments in the wrong order. Pyomo's incremental formulation adds binaries that force each segment to be full before the next one is used. Four segments follow the true curve closely.

**Head.** Flow times head is a product of two decisions, which an MILP cannot hold. I fix the head in each hour as a factor $$f_t = h(\bar S_t)/25\ \text{m}$$, solve, recompute $$f_t$$ from the storage the solution produces, and solve again until the objective stops changing. This converges in four solves. Every schedule is then re-scored with the full nonlinear power and head.

<figure>
  <img src="/images/optimization/hydro-model.png" alt="Turbine power curves with their piecewise-linear approximation, and weekly revenue of each model" loading="lazy">
  <figcaption>Left: power of each unit at 25 m head (lines) and the breakpoints of the piecewise-linear curve used in the MILP (circles). Right: what each model expects to earn, and what its schedule earns when re-scored with the nonlinear power and head.</figcaption>
</figure>

The re-scoring shows what the head iteration does. With the head fixed at 25 m, the model expects \\$33,832 for the week. Its schedule keeps the reservoir mostly above the starting level, where the head is up to 27 m, and really earns \\$34,814, 2.8% more than the model thinks. After the head iteration, the model and the re-scored revenue agree within \\$12, at \\$34,723. The iteration makes the model's revenue estimate reliable, but it does not guarantee a better schedule: here the fixed-head schedule happens to score 0.3% higher. The full week has 5,040 variables, 2,352 of them binary, and HiGHS solves it in about 5 seconds. The LP relaxation, where the binaries can take fractional values, is only 1% above the fixed-head MILP, so the on/off rules cost little.

## What the reservoir is worth

Against run-of-river operation, where whatever flows in must flow out in the same hour, the optimized schedule earns \\$34,723 instead of \\$27,629, 25.7% more. It produces about the same energy, 556 MWh against 552 MWh, but sells it at \\$63.5/MWh on average instead of \\$50.5/MWh.

<figure>
  <img src="/images/optimization/hydro-schedule.png" alt="Price, turbine flows, inflow and reservoir storage over one week" loading="lazy">
  <figcaption>Optimized schedule for Nov 4–10, 2026. The plant shuts down for 32 hours over the cheap weekend and refills the reservoir from 1.9 to 3.5 hm³, then runs both units at full flow through Monday's price peak of \$148/MWh.</figcaption>
</figure>

The weekend shows the idea most clearly. Prices on Sunday average \\$32/MWh, so the plant stops on Saturday night and stays off for 32 hours while the river refills the reservoir. On Monday the price climbs to \\$148/MWh and both units run at full flow, almost twice the river inflow. During the week the units follow the morning and evening peaks and rest at night.

Two sensitivity runs show the trade-offs. With free start-ups the units start 19 times to chase every peak; at five times the base cost each unit starts only once. Asking for 1 hm³ more water at the end of the week costs about \\$1,430 of revenue, but leaving 1 hm³ less earns nothing extra, because that water would be sold in cheap hours at a lower head. On the 48-hour problem, Gurobi finds the same optimum as HiGHS about seven times faster.

## Uncertain river flow

The schedule above knows the inflow of the whole week in advance. To see how much the result depends on this particular week, I fitted a first-order autoregressive model to the logarithm of the daily flows of October to December 2025 and converted it to hourly steps that keep the same daily correlation and variance. This gives inflows that wander by about ±17% around the observed week. Over 50 such scenarios, the optimized schedule earns 25.9% more than run-of-river on average, between 15.2% and 34.7% in 90% of the scenarios, and never less than 9.3% more.

<figure>
  <img src="/images/optimization/hydro-montecarlo.png" alt="Inflow scenarios and the distribution of weekly revenue for optimized and run-of-river operation" loading="lazy">
  <figcaption>Left: 30 of the 50 inflow scenarios around the observed week (black). Right: weekly revenue over all scenarios. The optimized schedule beats run-of-river in every scenario.</figcaption>
</figure>

## Back-test with daily re-planning

An operator never knows the coming week's inflow. In the back-test, the model is re-solved every day at midnight from the current storage to the end of the week, with the simplest possible forecast: the inflow stays at its last observed value. Only the first 24 hours of each plan are applied to the actual river flow, and the real storage and unit states are carried into the next day. I ran this over the four weeks of November 3–30, 2026.

Over the four weeks, this loop earns \\$130,544, which is 99.4% of what perfect knowledge of the inflows gives and 13.8% more than run-of-river. The only week with a visible loss is the last one. A rain event raised the river flow, the forecast did not see it coming, and the plan kept more water than it needed: the week ended at 2.97 hm³ instead of 2.5.

<figure>
  <img src="/images/optimization/hydro-backtest.png" alt="Weekly revenue of the three strategies and storage in the last week" loading="lazy">
  <figcaption>Left: weekly revenue with run-of-river, daily re-planning with a persistence forecast, and perfect foresight. Right: storage in the last week (Nov 24–30), where a rain event leaves the re-planning loop with water in the reservoir.</figcaption>
</figure>

The plant is invented and the prices are treated as known, so the numbers show what storage is worth for a plant of this kind, not the revenue of a real one. The natural next steps are price scenarios, a value for the water left at the end of the week instead of a fixed target, and an inflow forecast that uses weather data.
