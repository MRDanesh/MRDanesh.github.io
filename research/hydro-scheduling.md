---
layout: project
title: Scheduling a Hydropower Cascade with Mixed-Integer Linear Programming
permalink: /research/hydro-scheduling/
math: true
code: https://github.com/MRDanesh/hydro-milp-scheduling
glance:
  problem: "Two hydro plants share one river: the water that leaves the upper plant reaches the lower one a few hours later. When should each of the four turbines run, how much water should each one use, and is it worth planning both plants as one system?"
  role: "Data pipeline, MILP formulation in Pyomo for one or two plants, linearization of the turbine and head physics, comparison of planning strategies, and independent checks of the solutions."
  methods: "Mixed-integer linear programming (Pyomo, HiGHS), multi-reservoir water balance with travel-time delays, piecewise-linear turbine curves, successive linearization of the head, nonlinear re-scoring of every schedule, rolling-horizon back-test with an inflow forecast."
  outcome: "Using the two reservoirs raises weekly revenue by 19% over run-of-river operation in the main week and by 14% over four weeks. Planning both plants as one system adds a further 0.1 to 0.9%, most when the downstream reservoir is small and would otherwise spill. Re-planned every day with a forecast instead of perfect knowledge of the river, the joint plan still earns 99.7% of the perfect-foresight value."
---

Electricity prices in Ontario change every hour. They peak in the morning and evening, drop at night, and drop further at weekends. A hydro plant with a reservoir can use this: it holds river water back while prices are low and turns it into electricity when they are high. Rivers often have several plants in a row, and then the water that leaves one plant is the inflow of the next. The same water makes electricity twice, but the plants are no longer independent. If the upper plant releases a lot of water at once, the lower plant may not be able to use it and has to spill it.

I wrote the weekly schedule of a two-plant cascade as a mixed-integer linear program (MILP) and drove it with real data: hourly day-ahead prices from the IESO and five-minute river flows from the Grand River at Galt, for November 2026. The model decides, for every hour, which of the four turbines run and how much water each one uses. With it I compared three ways to run the river: without using the reservoirs, with each plant planning for itself, and with one plan for both plants.

<figure>
  <img src="/images/optimization/cascade-system.png" alt="Sketch of two reservoirs and plants on one river, with side streams and a three-hour travel time between them">
  <figcaption>The cascade. River water enters reservoir A. Everything plant A releases reaches reservoir B three hours later, together with water from side streams.</figcaption>
</figure>

## The plants and the data

Both plants are hypothetical and sized to fit the river. Plant A has a reservoir of 1 to 4 hm³ (1 hm³ is one million m³) and a head of 22 to 28 m. Plant B, downstream, has a much smaller reservoir of 0.5 to 1 hm³ and a lower head of 15.5 to 16.5 m. With both turbines at full flow and nothing coming in, reservoir B is empty in about six hours. Each plant has two turbines, and all four are off before the first hour.

<table class="results-table">
  <thead><tr><th></th><th>Plant A</th><th>Plant B</th></tr></thead>
  <tbody>
    <tr><td>Storage limits (hm³)</td><td>1.0 to 4.0</td><td>0.5 to 1.0</td></tr>
    <tr><td>Storage at start and end of the week (hm³)</td><td>2.5</td><td>0.75</td></tr>
    <tr><td>Head (m)</td><td>22 to 28</td><td>15.5 to 16.5</td></tr>
    <tr><td>Unit 1: flow when on (m³/s), cost of a start</td><td>5 to 15, \$150</td><td>5 to 14, \$120</td></tr>
    <tr><td>Unit 2: flow when on (m³/s), cost of a start</td><td>3 to 10, \$100</td><td>3 to 9, \$80</td></tr>
    <tr><td>Power at full flow and middle head (MW)</td><td>5.4</td><td>3.2</td></tr>
  </tbody>
</table>

Every unit must stay on for at least 3 hours after a start and off for at least 2 hours after a stop. Its efficiency is highest at 80% of its maximum flow.

The prices are the IESO day-ahead Ontario zonal prices. In the main week, Wednesday November 4 to Tuesday November 10, they range from \\$15 to \\$148/MWh, with a mean of \\$50.6/MWh. The cheapest day is Sunday and the highest price comes on Monday evening. The inflow to reservoir A, $$I^A_t$$, is the flow of the Grand River at Galt (Water Survey of Canada station 02GA003), averaged from five-minute values to hours. It ranges from 13.0 to 18.6 m³/s in the main week. Side streams join the river between the two plants. Without a second gauge, I assumed they add a quarter of the flow at Galt, $$I^B_t = 0.25\, I^A_t$$. The water needs $$\tau = 3$$ hours to travel from A to B.

## Decision variables

The indices are the plant $$p \in \{A, B\}$$, the unit $$u \in \{1, 2\}$$ and the hour $$t = 1, \dots, T$$ with $$T = 168$$. For every unit and hour the model chooses:

- the turbine flow $$q_{p,u,t}$$ (m³/s) and the power $$P_{p,u,t}$$ (MW);
- the on/off state $$x_{p,u,t} \in \{0, 1\}$$, and whether the unit starts ($$y_{p,u,t}$$) or stops ($$z_{p,u,t}$$) in that hour;
- how much of each of the four straight pieces of its power curve it uses, $$\delta_{p,u,t,i} \in [0, 1]$$, and three binaries $$w_{p,u,t,i}$$ that keep the pieces in order (explained below).

For every plant and hour it also chooses the storage at the end of the hour $$S_{p,t}$$ (hm³) and the spill $$s_{p,t}$$ (m³/s), which is water released past the turbines without making electricity. The full week has 8,736 variables, 2,688 of them binary. The start and stop variables can be continuous between 0 and 1. They take the values 0 or 1 by themselves because $$x$$ is binary and every start costs money, and this keeps the number of binaries down.

## Objective

The model maximizes the profit of both plants over the week:

$$\max \;\; \sum_{t=1}^{T}\sum_{p,u} \Big(\lambda_t\, P_{p,u,t} - K_{p,u}\, y_{p,u,t}\Big) \;+\; \sum_{p} V_p \big(S_{p,T} - S^{\text{end}}_p\big) \;+\; H.$$

The first sum is the energy sold at the hourly price $$\lambda_t$$ (\\$/MWh) minus the cost $$K_{p,u}$$ of every start. The second term gives a value $$V_p$$ (\\$/hm³) to water left in a reservoir above its end-of-week target $$S^{\text{end}}_p$$. Reservoir A is large and can always return to its target, so $$V_A = 0$$. The small reservoir B cannot always do this when a lot of water arrives late in the week, so water left in it is credited at a cautious price: the 25th-percentile price of the week times the 40 MWh that one hm³ makes at plant B, about \\$1,300/hm³. The last term $$H$$ is the value of head, explained in the section on power.

## Water balance: where the plants are connected

The release of plant A is everything that leaves it, through the turbines or over the spillway:

$$R^A_t = \sum_u q_{A,u,t} + s_{A,t}.$$

The storage of each reservoir changes by what comes in minus what goes out. The factor $$C = 0.0036$$ converts a flow of 1 m³/s during one hour into hm³:

$$S_{A,t} = S_{A,t-1} + C\Big(I^A_t - R^A_t\Big),$$

$$S_{B,t} = S_{B,t-1} + C\Big(I^B_t + R^A_{t-\tau} - \sum_u q_{B,u,t} - s_{B,t}\Big).$$

The second equation is the cascade. What reaches reservoir B in hour $$t$$ is what plant A released $$\tau = 3$$ hours earlier. In the first three hours this is water that left A before the week started, $$R^A_{t-\tau} = R^0$$ for $$t \le \tau$$, which I set to the river flow of the first hour. Because $$R^A$$ is a decision of the model, one model can see how a release at A turns into inflow at B. Each storage stays within its limits, $$S^{\min}_p \le S_{p,t} \le S^{\max}_p$$.

Two more rules close the week fairly. Each reservoir must end at least at its target, $$S_{p,T} \ge S^{\text{end}}_p$$. And the water still travelling between the plants at the end must equal the water that was travelling at the start,

$$\sum_{t=T-\tau+1}^{T} R^A_t = \tau R^0 .$$

Without this rule a plan could look better only by releasing less water from A in the last three hours.

## Turbine on/off rules

A start is a change from off to on, and a stop is a change from on to off. A unit cannot start and stop in the same hour:

$$y_{p,u,t} - z_{p,u,t} = x_{p,u,t} - x_{p,u,t-1}, \qquad y_{p,u,t} + z_{p,u,t} \le 1 .$$

If the unit started in any of the last 3 hours it must be on now, and if it stopped in any of the last 2 hours it must be off now:

$$\sum_{k=t-2}^{t} y_{p,u,k} \le x_{p,u,t}, \qquad \sum_{k=t-1}^{t} z_{p,u,k} \le 1 - x_{p,u,t}.$$

## Power: turbine curve and head

The power of a turbine is the share of the falling water's energy that it catches:

$$P = G\,\eta(q)\,q\,h(S), \qquad \eta(q) = \eta^{\max} - 0.8\Big(\frac{q}{q^{\max}} - 0.8\Big)^2, \qquad h(S) = h^{\min} + \big(h^{\max} - h^{\min}\big)\frac{S - S^{\min}}{S^{\max} - S^{\min}},$$

with $$G = 9.81 \times 10^{-3}$$ MW per (m³/s · m), a peak efficiency $$\eta^{\max}$$ of 0.92 for unit 1 and 0.91 for unit 2, and a head $$h$$ that grows in a straight line with the storage. This is nonlinear in two ways. The efficiency makes the power a curved function of the flow, and the head makes it a product of two decisions, flow and storage. I handled the two separately.

**The turbine curve.** At the middle head $$h^{\text{ref}}$$ (25 m at A, 16 m at B), the curve between the minimum and the maximum flow is replaced by four straight pieces. The breakpoints $$q^{(0)} = q^{\min}, \dots, q^{(4)} = q^{\max}$$ are equally spaced, with powers $$P^{(i)} = G\,\eta(q^{(i)})\,q^{(i)}\,h^{\text{ref}}$$. Flow and power are then written with the same recipe: the value at the minimum flow if the unit is on, plus the used part of each piece,

$$q_{p,u,t} = q^{(0)} x_{p,u,t} + \sum_{i=1}^{4}\big(q^{(i)} - q^{(i-1)}\big)\,\delta_{p,u,t,i},$$

$$P_{p,u,t} = f_{p,t}\Big[P^{(0)} x_{p,u,t} + \sum_{i=1}^{4}\big(P^{(i)} - P^{(i-1)}\big)\,\delta_{p,u,t,i}\Big],$$

where $$f_{p,t} = h_p / h^{\text{ref}}_p$$ is the head factor of that hour. The pieces must be used in order:

$$\delta_{p,u,t,1} \le x_{p,u,t}, \qquad \delta_{p,u,t,i+1} \le w_{p,u,t,i} \le \delta_{p,u,t,i}, \quad i = 1, 2, 3,$$

with binary $$w$$. When the unit is off, $$x = 0$$ forces every piece, and so the flow and the power, to zero. When it is on, the flow lies between $$q^{\min}$$ and $$q^{\max}$$. If $$w_i = 1$$, piece $$i$$ is full and the next one may be used; if $$w_i = 0$$, the next piece stays empty. This is needed because the curve is not concave: the efficiency first rises and then falls, so the second piece is steeper than the first. Without the binaries a maximizing solver would fill the steep piece first, which no real turbine can do.

<figure>
  <img src="/images/optimization/cascade-curves.png" alt="Power against flow for the four turbines, with the breakpoints of the four straight pieces" loading="lazy">
  <figcaption>Power of each unit at the middle head (solid) and the four straight pieces used in the MILP (circles and dashed lines). Four pieces follow the true curves closely.</figcaption>
</figure>

**The head.** Power is proportional to the head, and the head depends on the storage, so the true power is a product of a flow and a storage. An MILP cannot contain this product, so I solve the model a few times. In each solve the head factor $$f_{p,t}$$ is fixed at the value of the previous solution (1 in the first solve). A fixed factor alone would hide from the solver that a fuller reservoir gives more power, so the objective also contains a linear estimate of this gain,

$$H = \sum_{p}\sum_{t} \lambda_t\, \hat P_{p,t}\, \frac{h_p\big(\tfrac{1}{2}(S_{p,t-1} + S_{p,t})\big)/h^{\text{ref}}_p - \hat f_{p,t}}{\hat f_{p,t}},$$

where $$\hat P_{p,t}$$ is the power of the plant and $$\hat f_{p,t}$$ its head factor in the previous solution. If the new plan keeps a reservoir higher than the previous one did, the head and the power go up in proportion, and $$H$$ counts this extra revenue. Because $$h$$ is a straight line in $$S$$, $$H$$ is linear in the storage, and the model stays an MILP.

After every solve, the schedule is re-scored with the exact nonlinear power and the real head of every hour, the head factors are updated, and the model is solved again until the re-scored revenue changes by less than 0.02%. The best re-scored schedule is kept, and all revenues below are these re-scored values. For plant A alone, the term $$H$$ raises the re-scored weekly revenue by 3.3% compared with updating the head only between solves. The model is built with Pyomo and solved with HiGHS to within 0.05% of the optimum. A solve of the joint model takes about 40 to 50 seconds, and the main week needed two solves.

## Three ways to run the river

- **Run-of-river.** Both storages are fixed, so every plant passes its inflow straight through. This is what the plants earn without their reservoirs.
- **Separate plans.** Plant A plans for itself and ignores B. Plant B then plans with A's releases, delayed by three hours, known for the whole week.
- **One joint plan.** One model decides all four units. It starts from the separate plans, so it can never do worse.

All plans return reservoir A to 2.5 hm³, leave the same water travelling in the river, and get the same credit for water left in B.

## Results for one week

<figure>
  <img src="/images/optimization/cascade-schedule.png" alt="Price, turbine flows of both plants, water arriving at plant B, and storage of both reservoirs over one week" loading="lazy">
  <figcaption>Joint plan for Nov 4–10, 2026. The releases of plant A arrive at B three hours later as large steps of up to 29 m³/s, more than B's turbines can take (23 m³/s), so the small reservoir B fills and empties almost every day. Dashed: reservoir B when the plants are planned separately.</figcaption>
</figure>

Plant A behaves like a peaking plant. It stays off for the first 12 hours, runs through the Wednesday evening peak, and then stops again for 18 hours, filling its reservoir to the top on Thursday. In the price peaks it runs both units at up to 25 m³/s, much more than the river brings in, and in cheaper hours it runs one unit at part load. On Sunday, the cheapest day, it stops for another 12 hours to refill before Monday's peak of \\$148/MWh. Plant B sees this schedule three hours later as large steps of inflow. Its reservoir is too small to hold a day of water, so B works as a buffer: it fills while A releases more than B can pass, and drains when A stops.

<table class="results-table">
  <thead><tr><th>Nov 4–10, 2026</th><th>Plant A</th><th>Plant B</th><th>Water left in B</th><th>Total</th></tr></thead>
  <tbody>
    <tr><td>Run-of-river</td><td>\$27,629</td><td>\$22,385</td><td>\$0</td><td>\$50,014</td></tr>
    <tr><td>Separate plans</td><td>\$35,706</td><td>\$23,286</td><td>\$325</td><td>\$59,317</td></tr>
    <tr><td>One joint plan</td><td>\$35,526</td><td>\$23,570</td><td>\$325</td><td>\$59,421</td></tr>
  </tbody>
</table>

Using the two reservoirs raises the revenue of the week from \\$50,014 to \\$59,421, 18.8% more. Most of this comes from plant A, which makes about the same energy as in run-of-river operation (576 against 552 MWh) but sells it at \\$63.0/MWh on average instead of \\$50.5/MWh. Planning the two plants together adds \\$104, or 0.18%. In the joint plan, plant A gives up \\$179 by timing some of its releases for B and starts one time fewer, and plant B gains \\$283, because it no longer has to spill the 0.12 hm³ it spills under the separate plans.

## When does planning together pay off?

<table class="results-table">
  <thead><tr><th>Week starting</th><th>Nov 3</th><th>Nov 10</th><th>Nov 17</th><th>Nov 24</th></tr></thead>
  <tbody>
    <tr><td>Run-of-river</td><td>\$48,672</td><td>\$60,588</td><td>\$40,197</td><td>\$55,853</td></tr>
    <tr><td>Separate plans</td><td>\$56,682</td><td>\$69,181</td><td>\$45,333</td><td>\$62,259</td></tr>
    <tr><td>One joint plan</td><td>\$56,842</td><td>\$69,482</td><td>\$45,408</td><td>\$62,518</td></tr>
    <tr><td>Gain of the joint plan</td><td>0.28%</td><td>0.43%</td><td>0.17%</td><td>0.42%</td></tr>
  </tbody>
</table>

Over the four weeks of November, the reservoirs are worth 14.1% (\\$234,249 against \\$205,309), and the joint plan adds between 0.17% and 0.43% a week, 0.34% in total. Changing the travel time from 1 to 12 hours keeps the gain between 0.18% and 0.37%. The size of reservoir B matters much more.

<figure>
  <img src="/images/optimization/cascade-results.png" alt="Weekly revenue of the two plants for three strategies, and the gain of joint planning against the size of reservoir B" loading="lazy">
  <figcaption>Left: weekly revenue of both plants for Nov 4–10. Right: the gain of joint planning grows as reservoir B gets smaller, from 0.13% with 1 hm³ of usable storage to 0.86% with 0.1 hm³.</figcaption>
</figure>

The gain is small because the separate plans already give plant B a perfect view of what A will release, and B can use its own reservoir to absorb most of A's large steps. Planning together matters when B has little room to absorb them. With only 0.1 hm³ of usable storage at B, the separate plans spill 1.0 hm³ at B during the week, the joint plan halves this, and the gain rises to 0.86%. In practice, where the lower plant does not know the upper plant's plan in advance, or where the plants have different owners, coordination would be worth more. The solver stops within 0.05% of the optimum, so differences below about 0.1% should not be read as meaningful.

## Planning with a forecast: a four-week back-test

All the results above assume perfect foresight: the whole week's river flow is known when the plan is made. A real operator only knows the flow up to now. To see what this costs, I ran the four weeks of November again with daily re-planning (a rolling horizon). Every day at midnight:

1. forecast the flow at Galt from now to the end of the week (the side streams are 25% of the same forecast);
2. plan both plants from now to the end of the week, with the storages, unit states and water in the river of this moment;
3. apply only the first 24 hours of the plan to the **real** river flow: if the real flow would empty a reservoir, turbine flow is cut, and if it would overfill one, the extra water is spilled;
4. carry the real state into the next day: both storages, the status of every unit and how long it has had it (so the minimum up and down times hold across midnight), and the three hours of water still travelling from A to B.

Because a wrong forecast can make the end-of-week targets impossible to reach, they become soft in these plans: missing water costs \$100,000/hm³. Every week ends with a different amount of water, so each result is scored as real revenue plus the value of the water left (or minus the water missing) at a careful low price, the 25th percentile of the week. Water in reservoir A counts at A and B, water in B and in the river at B only. The perfect-foresight plans are scored in the same way.

The forecast is **persistence**: every future hour gets the last observed flow. It is the simplest forecast there is, and a fair baseline. A second run uses the real flow as the "forecast", to separate the effect of the forecast from the effect of re-planning.

<table class="results-table">
  <thead><tr><th>One joint plan, re-planned daily</th><th>Nov 3</th><th>Nov 10</th><th>Nov 17</th><th>Nov 24</th><th>Four weeks</th></tr></thead>
  <tbody>
    <tr><td>Persistence forecast</td><td>99.0%</td><td>99.9%</td><td>99.9%</td><td>100.0%</td><td>99.71% (\$233,574)</td></tr>
    <tr><td>Real flow as forecast</td><td>100.0%</td><td>100.0%</td><td>100.0%</td><td>100.0%</td><td>100.00% (\$234,259)</td></tr>
  </tbody>
</table>

<figure>
  <img src="/images/optimization/cascade-backtest.png" alt="Percentage of perfect-foresight value reached by daily re-planning with a persistence forecast and with the real flow, and the gain of joint planning in each setting" loading="lazy">
  <figcaption>Left: value of the joint plan with daily re-planning, as a percentage of one perfect-foresight plan per week (the axis starts at 98%). Run-of-river reaches 87.6%. Right: gain of one joint plan over separate plans in each setting, over four weeks.</figcaption>
</figure>

Daily re-planning loses very little. With the real flow as forecast it matches the one-shot plans (100.00%), so the re-planning itself is sound. With persistence, the joint plan reaches 99.71% of perfect foresight and keeps 97.7% of what the reservoirs are worth over run-of-river operation. Each morning the plan starts from the real storage, so a wrong forecast is corrected within a day, and the timing of the releases is set mostly by prices, which do not depend on the forecast. Almost all the loss is in two weeks with rain. In the first week, the rain of November 5 arrived while reservoir A was already being filled for the high prices ahead. The forecast did not expect it, A reached its upper limit and spilled 0.15 hm³, and the week reached 99.0% of perfect foresight. In the last week, the forecast missed the rain again and reservoir A ended 0.47 hm³ above its target. That water is still worth something next week, but the revenue of the week was 3% lower. Without the value of the water left, the daily joint plan earns 98.9% of the perfect-foresight revenue. Turbine flow had to be cut in only one run (separate plans, plant B, 0.002 hm³), and no unit ever ran below its minimum flow.

Planning together pays as much with a forecast as with perfect foresight: 0.36% with persistence against 0.34%. A forecast that knows about rain, from weather data, is the obvious way to recover the rest.

## Checking the model

A model can be wrong in ways that its own output does not show, so the code checks it from outside. The saved plans of both strategies are replayed hour by hour in plain Python, without Pyomo: the delayed water balance, the storage limits and end targets, the flow limits and the minimum up and down times all hold. With plant B removed, the cascade code gives the same optimum as a separate single-plant model. Both strategies leave the same water in reservoir A and in the river, and the joint plan is never worse than the separate one. For the back-test, the real hourly operation of every run is replayed with the measured river flow and obeys the delayed water balance and the storage limits, and the forecast uses only flows observed before the moment it is made.

The plants are invented, the side-stream inflow is assumed, and prices are treated as known for the whole week (in the back-test as well as in the weekly plans). The numbers therefore show how a cascade of this kind behaves, not the revenue of a real one. Natural next steps are a measured inflow for the side streams, a travel time that changes with the flow, a forecast that uses rainfall, price forecasts, and a value for all the water left at the end of the week instead of fixed targets.
