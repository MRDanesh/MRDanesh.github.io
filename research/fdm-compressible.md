---
layout: project
title: Compressible Lid-Driven Cavity and Shock Tube
permalink: /research/fdm-compressible/
math: true
code: https://github.com/MRDanesh/FDM-in-CFD-Course
glance:
  problem: "Two tests for compressible flow solvers: a viscous cavity flow at low Mach number, and a shock tube with discontinuities."
  role: "Graduate course assignment (Finite Difference Methods in CFD, Concordia University): a 2D Navier–Stokes solver and a 1D Riemann solver, written from scratch."
  methods: "Second-order central differences with one-sided wall stencils and RK4 for the compressible Navier–Stokes equations; first-order finite volumes with Roe's approximate Riemann solver and Harten's entropy fix for the Euler equations."
  outcome: "The cavity solver matches the incompressible benchmark of Ghia et al., and the Roe solver follows the exact Riemann solution with a sharp shock."
---

## Lid-driven cavity at low Mach number

The solver advances the compressible Navier–Stokes equations in conservative form,

$$\frac{\partial \mathbf{w}}{\partial t} + \frac{\partial (\mathbf{F}_c - \mathbf{F}_v)}{\partial x} + \frac{\partial (\mathbf{G}_c - \mathbf{G}_v)}{\partial y} = 0, \qquad \mathbf{w} = (\rho,\ \rho u,\ \rho v,\ \rho E)^T,$$

in a unit square whose top wall moves. Here $$\mathbf{F}_c, \mathbf{G}_c$$ are the convective fluxes and $$\mathbf{F}_v, \mathbf{G}_v$$ the viscous ones, which contain the stresses $$\tau_{xx}, \tau_{xy}, \tau_{yy}$$ and the heat flux.

All variables are stored at the same nodes of a uniform grid (a collocated grid). Every derivative, of the velocity and temperature inside the viscous fluxes as well as of the fluxes themselves, uses second-order central differences inside the domain and second-order one-sided differences at the walls:

$$\delta_x f_{i,j} = \frac{f_{i+1,j} - f_{i-1,j}}{2h}, \qquad \delta_x f_{0,j} = \frac{-3f_{0,j} + 4f_{1,j} - f_{2,j}}{2h}.$$

This turns the equations into a system of ordinary differential equations at each node,

$$\frac{\mathrm{d}\mathbf{w}_{i,j}}{\mathrm{d}t} = \mathbf{R}(\mathbf{w})_{i,j} = -\delta_x(\mathbf{F}_c - \mathbf{F}_v)_{i,j} - \delta_y(\mathbf{G}_c - \mathbf{G}_v)_{i,j},$$

which is integrated with the classical fourth-order Runge–Kutta method:

$$\mathbf{k}_1 = \mathbf{R}(\mathbf{w}^n), \quad \mathbf{k}_2 = \mathbf{R}\big(\mathbf{w}^n + \tfrac{\Delta t}{2}\mathbf{k}_1\big),$$

$$\mathbf{k}_3 = \mathbf{R}\big(\mathbf{w}^n + \tfrac{\Delta t}{2}\mathbf{k}_2\big), \quad \mathbf{k}_4 = \mathbf{R}(\mathbf{w}^n + \Delta t\,\mathbf{k}_3),$$

$$\mathbf{w}^{n+1} = \mathbf{w}^n + \frac{\Delta t}{6}\left(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4\right).$$

On the walls the velocity is set to that of the wall and the temperature to $$T_0$$, so $$\rho u$$, $$\rho v$$ and $$\rho E$$ follow from the density. The density itself is advanced with the continuity equation, using the one-sided differences. At the two top corners the velocity jumps from zero to the lid speed, so the density there is averaged from the neighbouring wall nodes. The time step must satisfy both the acoustic and the viscous limits, $$\Delta t \leq 0.6\,h/(U + c_0)$$ and $$\Delta t \leq 0.2\,Re\,h^2$$. At low Mach number the sound speed $$c_0$$ is much larger than $$U$$, so the sound waves set the time step even though they barely affect the flow.

<figure>
  <img src="/images/numerical/hw4-grids.png" alt="Collocated grid with central and one-sided difference stencils, and finite-volume cells with the Roe Riemann problem at a face" loading="lazy">
  <figcaption>Left: the collocated grid of the cavity solver, with the central stencil inside and the one-sided stencil at a wall. Right: the finite-volume cells of the shock-tube solver. The flux at each face comes from the three waves of the Riemann problem between the two neighbouring cells.</figcaption>
</figure>

<figure>
  <video src="/images/numerical/hw4-cavity.mp4" poster="/images/numerical/hw4-cavity-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Start-up of the cavity. Left: pressure, showing the acoustic waves sent out by the lid before the vortex forms. Right: speed and streamlines.</figcaption>
</figure>

At $$Ma = 0.1$$ the density hardly changes, so the result should match incompressible flow, and the centreline velocities agree with Ghia et al. (1982).

<figure>
  <img src="/images/numerical/hw4-cavity-ghia.png" alt="Centreline velocities on three grids compared with Ghia et al." loading="lazy">
  <figcaption>Centreline velocities at steady state on three grids, against Ghia et al. (1982).</figcaption>
</figure>

The raw pressure carries a checkerboard. Central differences on a collocated grid compute the gradient at a point from its two neighbours, never from the point itself, so an odd–even pattern produces no gradient and nothing damps it. A $$[1, 2, 1]/4$$ filter removes it for display. A staggered grid or a little artificial dissipation would prevent it.

<figure>
  <img src="/images/numerical/hw4-cavity-fields.png" alt="Velocity magnitude with streamlines and filtered pressure in the cavity" loading="lazy">
  <figcaption>Steady state: speed with streamlines, and the pressure after removing the checkerboard.</figcaption>
</figure>

## Sod shock tube with the Roe scheme

The second solver uses first-order finite volumes for the 1D Euler equations, $$\partial_t\mathbf{U} + \partial_x\mathbf{F}(\mathbf{U}) = 0$$ with $$\mathbf{U} = (\rho, \rho u, \rho E)^T$$. Each cell stores the average $$\mathbf{U}_i$$, which changes by the fluxes through its two faces:

$$\mathbf{U}_i^{n+1} = \mathbf{U}_i^{n} - \frac{\Delta t}{\Delta x}\left(\mathbf{F}_{i+1/2} - \mathbf{F}_{i-1/2}\right).$$

At face $$i+1/2$$ the left state is $$\mathbf{U}_L = \mathbf{U}_i$$ and the right state $$\mathbf{U}_R = \mathbf{U}_{i+1}$$. Roe's solver replaces the exact Riemann problem between them by a linear one, built on the Roe averages

$$\tilde u = \frac{\sqrt{\rho_L}\,u_L + \sqrt{\rho_R}\,u_R}{\sqrt{\rho_L} + \sqrt{\rho_R}}, \qquad \tilde H = \frac{\sqrt{\rho_L}\,H_L + \sqrt{\rho_R}\,H_R}{\sqrt{\rho_L} + \sqrt{\rho_R}},$$

$$\tilde a^2 = (\gamma - 1)\left(\tilde H - \tfrac{1}{2}\tilde u^2\right).$$

The jump between the states is split into three waves with speeds $$\tilde\lambda_{1,2,3} = \tilde u - \tilde a,\ \tilde u,\ \tilde u + \tilde a$$, eigenvectors $$\tilde{\mathbf{K}}_k$$ and strengths

$$\tilde\alpha_1 = \frac{\Delta p - \tilde\rho\,\tilde a\,\Delta u}{2\tilde a^2}, \qquad \tilde\alpha_2 = \Delta\rho - \frac{\Delta p}{\tilde a^2},$$

$$\tilde\alpha_3 = \frac{\Delta p + \tilde\rho\,\tilde a\,\Delta u}{2\tilde a^2}, \qquad \tilde\rho = \sqrt{\rho_L\rho_R},$$

and each wave is upwinded by the sign of its speed:

$$\mathbf{F}_{i+1/2} = \frac{1}{2}\left[\mathbf{F}(\mathbf{U}_L) + \mathbf{F}(\mathbf{U}_R)\right] - \frac{1}{2}\sum_{k=1}^{3}\lvert\tilde\lambda_k\rvert\,\tilde\alpha_k\,\tilde{\mathbf{K}}_k.$$

Where a wave speed passes through zero, inside an expansion fan, this flux has no dissipation and allows an unphysical expansion shock. Harten's entropy fix replaces $$\lvert\tilde\lambda_k\rvert$$ by $$(\tilde\lambda_k^2 + \varepsilon^2)/2\varepsilon$$ when $$\lvert\tilde\lambda_k\rvert < \varepsilon$$, with $$\varepsilon = 0.1\,\tilde a$$. The time step follows the CFL condition $$\Delta t = 0.8\,\Delta x/\max(\lvert u\rvert + a)$$.

<figure>
  <video src="/images/numerical/sod-evolution.mp4" poster="/images/numerical/sod-evolution-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Density, velocity and pressure on a coarse (dots) and a fine mesh (line), against the exact Riemann solution (black).</figcaption>
</figure>

<figure>
  <img src="/images/numerical/sod-profiles.png" alt="Density, velocity and pressure for four meshes against the exact solution" loading="lazy">
  <figcaption>Solution at the final time on four meshes against the exact solution.</figcaption>
</figure>

The three waves respond differently to the numerical diffusion. The characteristics on both sides run into the shock, so it stays a few cells wide on every mesh. The characteristics run parallel to the contact discontinuity, so it keeps spreading. A second-order reconstruction with a limiter would be the natural next step.

<figure>
  <img src="/images/numerical/sod-convergence.png" alt="Error of density against the number of cells and the width of the shock and contact discontinuity in cells" loading="lazy">
  <figcaption>Left: error of density against the number of cells. Right: width of the shock and the contact discontinuity in cells.</figcaption>
</figure>

The figures come from a Python re-implementation of my course codes with the same schemes.
