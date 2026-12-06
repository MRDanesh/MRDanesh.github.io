---
layout: project
title: High-Order Finite Differences and Time Integration
permalink: /research/fdm-high-order/
math: true
code: https://github.com/MRDanesh/FDM-in-CFD-Course
glance:
  problem: "How the spatial discretization and the time integrator of a solver shape its error, tested on problems with exact solutions."
  role: "Graduate course assignment (Finite Difference Methods in CFD, Concordia University): derivations, Python solvers and error analysis."
  methods: "Fourth-order central differences with explicit Euler, RK4, implicit Euler and Crank–Nicolson for linear advection; second- and fourth-order central differences with RK4 for the 2D Euler equations; Jacobi and Gauss–Seidel iteration."
  outcome: "A side-by-side view of instability, dissipation and dispersion, and of how much a fourth-order stencil gains over a second-order one."
---

A finite-difference solver approximates the spatial derivatives and the time integration separately, and each leaves its own kind of error: instability, dissipation or dispersion. This assignment measures them on two problems with exact solutions.

## Time integration of linear advection

A sine wave is carried around a periodic domain by $$u_t + u_x = 0$$. Space is discretized with fourth-order central differences,

$$\frac{\partial u}{\partial x}\Big|_i \approx \frac{u_{i-2} - 8u_{i-1} + 8u_{i+1} - u_{i+2}}{12\,\Delta x},$$

which gives a system of ordinary differential equations, $$\mathrm{d}\mathbf{u}/\mathrm{d}t = A\mathbf{u}$$. The four time integrators advance it as

$$\text{explicit Euler:}\quad \mathbf{u}^{n+1} = (I + \Delta t\,A)\,\mathbf{u}^n,$$

$$\text{implicit Euler:}\quad (I - \Delta t\,A)\,\mathbf{u}^{n+1} = \mathbf{u}^n,$$

$$\text{Crank–Nicolson:}\quad \left(I - \tfrac{\Delta t}{2}A\right)\mathbf{u}^{n+1} = \left(I + \tfrac{\Delta t}{2}A\right)\mathbf{u}^n,$$

$$\text{RK4:}\quad \mathbf{u}^{n+1} = \mathbf{u}^n + \tfrac{\Delta t}{6}\left(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4\right),$$

$$\mathbf{k}_1 = A\mathbf{u}^n,\quad \mathbf{k}_2 = A\big(\mathbf{u}^n + \tfrac{\Delta t}{2}\mathbf{k}_1\big),\quad \mathbf{k}_3 = A\big(\mathbf{u}^n + \tfrac{\Delta t}{2}\mathbf{k}_2\big),\quad \mathbf{k}_4 = A(\mathbf{u}^n + \Delta t\,\mathbf{k}_3).$$

Each scheme multiplies a Fourier mode with eigenvalue $$\lambda$$ of $$A$$ by an amplification factor $$R(\lambda\Delta t)$$ per step: $$1 + z$$ for explicit Euler, $$1/(1 - z)$$ for implicit Euler, $$(1 + z/2)/(1 - z/2)$$ for Crank–Nicolson and $$1 + z + z^2/2 + z^3/6 + z^4/24$$ for RK4, with $$z = \lambda\Delta t$$. A scheme is stable where $$\lvert R\rvert \leq 1$$. For the fourth-order stencil the eigenvalues are purely imaginary,

$$\lambda_k = -\frac{\mathrm{i}}{6\,\Delta x}\left(8\sin\kappa_k - \sin 2\kappa_k\right), \qquad \kappa_k = 2\pi k\,\Delta x,$$

so the stability of each scheme is decided on the imaginary axis.

<figure>
  <img src="/images/numerical/hw3-schemes.png" alt="Second- and fourth-order central difference stencils, and the stability regions of explicit and implicit time integrators with the eigenvalues of the advection operator" loading="lazy">
  <figcaption>Left: weights of the second- and fourth-order central stencils. Centre and right: stability regions of the four time integrators in the complex plane, with the eigenvalues of the fourth-order advection operator for $\Delta t = 0.05$ on 32 points (dots).</figcaption>
</figure>

The figure explains the behaviour of each scheme. The explicit Euler region touches the imaginary axis only at the origin, so every mode grows. RK4 covers part of the imaginary axis and is stable while all $$\lambda\Delta t$$ stay inside it. Implicit Euler gives $$\lvert R\rvert < 1$$ on the whole imaginary axis, so it is stable for any time step but damps the wave. For Crank–Nicolson $$\lvert R\rvert = 1$$ exactly on the imaginary axis, so it keeps the amplitude but moves the wave at the wrong speed when $$\Delta t$$ is large. The implicit systems are solved with my own Jacobi and Gauss–Seidel routines.

<figure>
  <img src="/images/numerical/hw3-advection.png" alt="Advected sine wave after one period for explicit and implicit time integrators, and the error against the time step" loading="lazy">
  <figcaption>Left: explicit Euler and RK4. Centre: implicit Euler (dissipation) and Crank–Nicolson (phase error). Right: error against the time step.</figcaption>
</figure>

## Isentropic vortex: second- against fourth-order differences

A vortex is carried through a periodic box by a uniform flow in the 2D Euler equations. It is an exact solution, so after one crossing it should return unchanged. The equations are $$\partial_t\mathbf{w} + \partial_x\mathbf{F} + \partial_y\mathbf{G} = 0$$ with $$\mathbf{w} = (\rho, \rho u, \rho v, \rho E)^T$$. The fluxes are computed at every node and differentiated with either stencil, here in $$x$$:

$$\delta_x^{(2)}\mathbf{F}_{i,j} = \frac{\mathbf{F}_{i+1,j} - \mathbf{F}_{i-1,j}}{2h}, \qquad \delta_x^{(4)}\mathbf{F}_{i,j} = \frac{-\mathbf{F}_{i+2,j} + 8\mathbf{F}_{i+1,j} - 8\mathbf{F}_{i-1,j} + \mathbf{F}_{i-2,j}}{12h},$$

with periodic wrap-around at the edges of the box. The resulting $$\mathrm{d}\mathbf{w}_{i,j}/\mathrm{d}t = -\delta_x\mathbf{F}_{i,j} - \delta_y\mathbf{G}_{i,j}$$ is advanced with RK4 at $$\Delta t = 0.3\,h$$.

<figure>
  <video src="/images/numerical/hw3-vortex.mp4" poster="/images/numerical/hw3-vortex-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Density of the vortex crossing the periodic box on the same grid with both schemes.</figcaption>
</figure>

The second-order scheme moves the short waves of the vortex core at the wrong speed, so the vortex is distorted and drifts off its path. The fourth-order scheme keeps its shape, and its result on the coarsest grid is more accurate than the second-order result on a much finer grid.

<figure>
  <img src="/images/numerical/hw3-vortex.png" alt="Density of the vortex after one period for the exact solution and both schemes, and the grid convergence of the error" loading="lazy">
  <figcaption>Density after one period, and the error against the number of grid points. Dashed lines show the theoretical slopes.</figcaption>
</figure>
