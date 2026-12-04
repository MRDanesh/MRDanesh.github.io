---
layout: project
title: Large-Eddy Simulation of Burgers Turbulence
permalink: /research/les-burgers/
math: true
code: https://github.com/MRDanesh/LES-Course
glance:
  problem: "A subgrid-scale model that looks good a priori can still fail once it runs inside a solver. Burgers turbulence is a cheap one-dimensional test where the full answer is known from DNS."
  role: "Graduate course project in large-eddy simulation: DNS and LES solvers, three SGS models, comparison with filtered DNS."
  methods: "Fourth-order conservative finite differences, fourth-order Runge–Kutta, fractional-Brownian-motion forcing, static and dynamic Smagorinsky, dynamic Wong–Lilly."
  outcome: "All three models keep the LES stable on a grid 16 times coarser than the DNS and match the resolved kinetic energy of the filtered DNS within about 5% on average. The dynamic coefficient settles close to the usual static value without any tuning, but all models leave 7 to 9 times too much energy at the smallest resolved scales."
---

The Burgers equation keeps the two ingredients of turbulence that matter most for LES, a quadratic nonlinearity that moves energy to small scales and viscous dissipation that removes it, in one dimension. Forced with random noise, it develops a field of shocks that form, travel and merge, with an energy spectrum close to $$k^{-2}$$. This makes it a cheap test bed: a DNS that resolves every shock takes minutes, so LES models can be compared with the exact answer.

## Equations and numerics

The filtered stochastic Burgers equation on the periodic domain $$[0, 2\pi)$$ is

$$\frac{\partial \bar u}{\partial t} + \frac{1}{2}\frac{\partial \bar u^2}{\partial x} = \nu \frac{\partial^2 \bar u}{\partial x^2} - \frac{1}{2}\frac{\partial \tau}{\partial x} + \bar f(x,t), \qquad \tau = \overline{u u} - \bar u \bar u ,$$

with $$\nu = 10^{-5}$$. The forcing $$f$$ is white in time and has a power-law spectrum $$\lvert \hat f(k) \rvert^2 \propto k^{\beta}$$ with $$\beta = -3/4$$, built by colouring Gaussian noise in Fourier space. The convective term uses a fourth-order, fully conservative finite-difference scheme, and time is advanced with the classical fourth-order Runge–Kutta method ($$\Delta t = 10^{-4}$$, up to $$t = 80$$). The DNS uses $$N_x = 8192$$ points. The LES uses $$N_x = 512$$, sixteen times coarser, and the same noise realization averaged over each LES cell. In the original course runs, the LES at this resolution could not be run without a model.

## Subgrid-scale models

Three models close $$\tau$$, with the grid spacing $$h$$ as filter width:

$$\text{Smagorinsky:} \quad \tau = -2\, C_s^2\, h^2 \left\lvert \frac{\partial \bar u}{\partial x} \right\rvert \frac{\partial \bar u}{\partial x}, \qquad \text{Wong–Lilly:} \quad \tau = -2\, C_w\, h^{4/3} \frac{\partial \bar u}{\partial x}.$$

The Wong–Lilly model uses an eddy viscosity $$\nu_t = C_w \Delta^{4/3}$$, the scaling of an inertial range, which does not depend on the local strain rate. In the static model $$C_s^2 = 0.2$$. In the two dynamic models the coefficient is recomputed at every Runge–Kutta stage from the resolved field with the Germano identity, a test filter of width $$2h$$ and a least-squares fit over the whole domain,

$$C = \frac{\langle L\,M \rangle}{\langle M\,M \rangle}, \qquad L = \widehat{\bar u \bar u} - \hat{\bar u}\hat{\bar u},$$

where $$M$$ is the difference between the model evaluated at the test-filter and grid-filter levels.

## Results

The space–time diagram shows the shocks as sharp boundaries between red (positive) and blue (negative) velocity. They are created by the forcing, move with the local velocity and merge into fewer, stronger shocks. The LES reproduces the same large-scale pattern on a grid sixteen times coarser, although individual shocks can drift slightly apart from their DNS positions over time.

<figure>
  <img src="/images/turbulence/burgers-spacetime.png" alt="Space-time diagram of the velocity for the DNS and the dynamic Smagorinsky LES" loading="lazy">
  <figcaption>Velocity $u(x,t)$ for the DNS (left) and the LES with the dynamic Smagorinsky model (right).</figcaption>
</figure>

<figure>
  <video src="/images/turbulence/burgers-evolution.mp4" poster="/images/turbulence/burgers-evolution-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Velocity profile (top) and the space–time diagram building up (bottom). The LES (orange) follows the filtered DNS (black).</figcaption>
</figure>

Because the LES and the DNS share the same forcing, the LES velocity stays tied to the filtered DNS: the point-by-point difference is 20 to 30% of the rms velocity throughout the run, for all three models. The largest differences are at the shocks, which the LES grid can only represent over two or three cells and where it produces small oscillations.

<figure>
  <img src="/images/turbulence/burgers-snapshot.png" alt="Velocity profiles of the DNS, the filtered DNS and the three LES models at the final time" loading="lazy">
  <figcaption>Velocity at the final time: DNS, DNS filtered onto the LES grid, and the three LES models. Right: zoom on the strongest shock (shaded region on the left).</figcaption>
</figure>

The dynamic coefficients adapt to the flow without any tuning. After $$t \approx 20$$, $$C_s^2$$ of the dynamic Smagorinsky model fluctuates between about 0.14 and 0.28 (median 0.18), close to the static value of 0.2 that the course prescribed. The Wong–Lilly coefficient varies between about 0.01 and 0.05. It multiplies a different eddy-viscosity form and cannot be compared directly.

<figure class="fig-narrow">
  <img src="/images/turbulence/burgers-coefficient.png" alt="Dynamic model coefficients against time" loading="lazy">
  <figcaption>Dynamic model coefficients against time. The thin lines are the values computed at each step, the thick lines a running mean over one time unit.</figcaption>
</figure>

Averaged over the second half of the run, the resolved kinetic energy of the LES is within 1% (Wong–Lilly) to 4% (both Smagorinsky models) of the filtered DNS, with instantaneous deviations of up to 7% for the dynamic models and 13% for the static one. The energy spectra agree at large scales, where they follow the $$k^{-2}$$ slope of a shock-dominated flow. Close to the LES cut-off, all three models leave 7 to 9 times too much energy in the smallest resolved scales: they do not drain energy fast enough at the grid scale. The dynamic Smagorinsky model has the smallest excess. This is the a posteriori counterpart of the channel-flow result: an eddy-viscosity model with a single coefficient gets the overall energy budget right but not its distribution across scales.

<figure>
  <img src="/images/turbulence/burgers-energy.png" alt="Resolved kinetic energy against time and time-averaged energy spectra" loading="lazy">
  <figcaption>Left: resolved kinetic energy against time. Right: time-averaged energy spectra of the DNS, the filtered DNS and the three LES models. The dotted line marks the LES cut-off.</figcaption>
</figure>

The solvers were first written in MATLAB for the course and are re-implemented here in Python with the same parameters, so the random forcing and some numbers differ from the original report.
