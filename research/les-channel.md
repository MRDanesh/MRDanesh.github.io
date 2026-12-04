---
layout: project
title: A Priori Test of Subgrid-Scale Models in Turbulent Channel Flow
permalink: /research/les-channel/
math: true
code: https://github.com/MRDanesh/LES-Course
glance:
  problem: "Large-eddy simulation (LES) resolves only the large eddies, so the stress carried by the small ones has to be modelled. How good are the standard models before they are run inside a solver?"
  role: "Graduate course project in large-eddy simulation: filtering, residual-stress analysis and model tests on DNS data."
  methods: "Box filtering of DNS data (channel flow at Re<sub>τ</sub> = 500), static and dynamic Smagorinsky models, SGS energy transfer and backscatter, dissipation budgets."
  outcome: "The static model overpredicts the near-wall stress by two to three orders of magnitude. The dynamic model switches itself off at the wall, but neither model can capture the backscatter that occurs at 24 to 30% of the points."
---

In LES the velocity is split into a filtered part $$\bar U_i$$, which the grid can carry, and a residual part that it cannot. Filtering the Navier–Stokes equations leaves one unknown term, the residual (subgrid-scale, SGS) stress

$$\tau^R_{ij} = \overline{U_i U_j} - \bar U_i \bar U_j ,$$

which every LES code has to model. In an *a priori* test this stress is computed exactly from a direct numerical simulation (DNS), and the model is evaluated on the same filtered field. The model is never run inside a solver, so its errors can be separated from numerical errors.

The data are three snapshots of a DNS of turbulent channel flow at $$Re_\tau = 500$$, on a $$96 \times 49 \times 96$$ grid covering half the channel. I filtered them with a box filter of width $$\Delta = 2\,\delta x_i$$ and $$\Delta = 4\,\delta x_i$$ in each direction.

## What the filter removes

Close to the wall the flow is organized in long streaks of fast and slow fluid. The filter keeps the streaks and removes the small-scale fluctuations around them. With the wider filter the residual field is a mix of small, short-lived structures, which is the part a model has to represent.

<figure>
  <img src="/images/turbulence/channel-filtering.png" alt="Streamwise velocity at y+ = 15 for the DNS, the two filtered fields and the residual field" loading="lazy">
  <figcaption>Streamwise velocity in a wall-parallel plane at $y^+ \approx 15$. From top to bottom: DNS, filtered with $\Delta = 2\,\delta x_i$, filtered with $\Delta = 4\,\delta x_i$, and the residual part removed by the wider filter.</figcaption>
</figure>

Along a single line through the channel the filtered profiles follow the DNS and smooth out its smallest wiggles. Filtering twice with the narrow filter is close to, but not the same as, filtering once with the wide one. The shear stress is split in a similar way: between $$y^+ = 20$$ and $$100$$, the resolved fluctuations carry about 82% of the Reynolds shear stress $$\langle u_1 u_2 \rangle$$ with the narrow filter and about 63% with the wide one. The rest is in $$\tau^R_{12}$$.

<figure>
  <img src="/images/turbulence/channel-profiles.png" alt="Instantaneous and filtered velocity profiles, and the resolved and residual shear stresses" loading="lazy">
  <figcaption>Left: instantaneous streamwise velocity along a line through the centre of the domain. Right: the total Reynolds shear stress, its resolved part and the mean residual stress for both filter widths.</figcaption>
</figure>

## Static and dynamic Smagorinsky models

Both models are eddy-viscosity models,

$$\tau^{R,M}_{ij} - \tfrac{1}{3}\tau^{R,M}_{kk}\delta_{ij} = -2\,(C_s \Delta)^2\, |\bar S|\, \bar S_{ij}, \qquad |\bar S| = \sqrt{2 \bar S_{ij} \bar S_{ij}} .$$

The static model uses a fixed $$C_s = 0.1$$. The dynamic model (Germano et al. 1991, with Lilly's least-squares fit) applies a second, test filter $$\widehat{\;\cdot\;}$$ and uses the Germano identity to compute the coefficient from the resolved field:

$$L_{ij} = \widehat{\bar U_i \bar U_j} - \hat{\bar U}_i \hat{\bar U}_j, \qquad M_{ij} = 2\Delta^2\left(\widehat{|\bar S|\bar S_{ij}} - \alpha^2 |\hat{\bar S}|\hat{\bar S}_{ij}\right), \qquad C_s^2(y) = \frac{\langle L_{ij} M_{ij} \rangle}{\langle M_{ij} M_{ij} \rangle},$$

with the averages taken over planes parallel to the wall and $$\alpha^2 = 2$$ for the test filter used here.

The static model has no way of knowing that turbulence dies out at the wall. Below $$y^+ \approx 5$$ it predicts a shear stress 100 to 1000 times too large. The dynamic coefficient falls to almost zero at the wall by itself and rises to about 0.12 in the outer layer, so near the wall the dynamic model stays within a factor of about two of the exact stress. Further out it underpredicts the stress by a factor of two to four. Point by point, the modelled and exact stresses are only weakly correlated (0.6 to 0.7 at the wall, below about 0.45 elsewhere, and close to zero around $$y^+ = 10$$). The correlation is the same for both models, because they differ only by a coefficient that is constant in each plane.

<figure>
  <img src="/images/turbulence/channel-models.png" alt="Mean SGS shear stress, correlation coefficient and Smagorinsky coefficient across the channel" loading="lazy">
  <figcaption>Left: mean SGS shear stress, exact and modelled (log scale). Centre: correlation between the exact and modelled $\tau^R_{12}$. Right: the dynamic coefficient against the static value.</figcaption>
</figure>

## Energy transfer and backscatter

The rate at which the resolved scales lose energy to the residual scales is

$$\Pi_r = -\tau^r_{ij}\, \bar S_{ij} .$$

On average $$\Pi_r$$ is positive: energy cascades from large eddies to small ones. Locally, though, the exact field has large regions where $$\Pi_r < 0$$, where energy flows back from the small scales to the large ones. This backscatter occurs at 30% of the points with the narrow filter and 24% with the wide one. An eddy-viscosity model with a positive coefficient cannot produce it: $$\Pi_r^M = 2(C_s\Delta)^2|\bar S|^3 \geq 0$$ everywhere.

<figure>
  <img src="/images/turbulence/channel-backscatter.png" alt="SGS energy transfer in a cross-stream plane for the filtered DNS and the two models" loading="lazy">
  <figcaption>SGS energy transfer in a cross-stream plane (lower half of the channel shown, wall at the bottom). Blue regions in the exact field are backscatter. Both models only transfer energy forward.</figcaption>
</figure>

<figure>
  <video src="/images/turbulence/channel-sweep.mp4" poster="/images/turbulence/channel-sweep-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Sweeping a cross-stream plane along the channel: streamwise velocity fluctuation (left) and the exact SGS energy transfer (right).</figcaption>
</figure>

Averaged over the domain, the dynamic model transfers about 70% of the exact energy flux, while the static model transfers about 15 times too much, almost all of it within a few wall units of the wall. The ratio of resolved to residual dissipation, $$\langle\varepsilon_f\rangle / \langle\varepsilon_r\rangle$$, is large near the wall, where the filter resolves most of the velocity gradients, and drops to order one in the outer layer. Making the filter twice as wide moves more dissipation into the residual scales, by a factor of two to three.

<figure>
  <img src="/images/turbulence/channel-energy.png" alt="Mean SGS energy transfer and the ratio of resolved to residual dissipation" loading="lazy">
  <figcaption>Left: mean SGS energy transfer, exact and modelled. Right: ratio of the dissipation by the resolved and residual velocity gradients.</figcaption>
</figure>

The analysis was first written in MATLAB for the course and is re-implemented here in Python on the same DNS data, so some numbers differ slightly from the original report.
