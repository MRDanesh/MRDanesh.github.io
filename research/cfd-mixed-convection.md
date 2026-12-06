---
layout: project
title: Mixed Convection in an Inclined Lid-Driven Cavity
permalink: /research/cfd-mixed-convection/
math: true
code: https://github.com/MRDanesh/Advanced-CFD-Course
glance:
  problem: "A cavity with a hot moving lid and a cold bottom wall, tilted to gravity, so the lid and buoyancy drive the flow together."
  role: "Graduate course project (Computational Fluid Dynamics, Amirkabir University of Technology): formulation, finite-difference solver and validation."
  methods: "Stream function–vorticity formulation, central differences for diffusion, first-order upwind for convection, Thom's wall vorticity, coupled sparse solve marched in pseudo-time."
  outcome: "A solver that reproduces the benchmark of Ghia et al. and handles any inclination, Reynolds number, Prandtl number and nanofluid."
---

In two dimensions the pressure can be removed from the incompressible Navier–Stokes equations by writing them with the stream function $$\psi$$ ($$u = \partial\psi/\partial y$$, $$v = -\partial\psi/\partial x$$) and the vorticity $$\omega$$. With the Boussinesq approximation, the steady equations for a cavity tilted by $$\phi$$ are

$$\mathbf{u}\cdot\nabla\omega = \frac{1}{Re}\nabla^2\omega + Ri\left(\cos\phi\,\frac{\partial\theta}{\partial x} - \sin\phi\,\frac{\partial\theta}{\partial y}\right), \qquad \nabla^2\psi = -\omega, \qquad \mathbf{u}\cdot\nabla\theta = \frac{1}{Re\,Pr}\nabla^2\theta.$$

## Discretization

The equations are discretized on a uniform grid of spacing $$h$$, with node $$(i, j)$$ at $$x_i = ih$$, $$y_j = jh$$. Diffusion uses the second-order five-point Laplacian and convection first-order upwind differences, chosen by the sign of the local velocity:

$$\delta^2 f_{i,j} = \frac{f_{i+1,j} + f_{i-1,j} + f_{i,j+1} + f_{i,j-1} - 4f_{i,j}}{h^2},$$

$$u\,\delta_x^{\mathrm{up}} f_{i,j} = \begin{cases} u_{i,j}\,\dfrac{f_{i,j} - f_{i-1,j}}{h}, & u_{i,j} > 0, \\[2mm] u_{i,j}\,\dfrac{f_{i+1,j} - f_{i,j}}{h}, & u_{i,j} < 0, \end{cases}$$

and the same in $$y$$ with $$v$$. The buoyancy term and the velocities use central differences, $$\delta_x f_{i,j} = (f_{i+1,j} - f_{i-1,j})/2h$$. Each pseudo-time step from level $$n$$ to $$n+1$$ is implicit in $$\omega$$ and $$\psi$$, with the velocities taken from level $$n$$:

$$\begin{aligned}\frac{\omega_{i,j}^{n+1} - \omega_{i,j}^{n}}{\Delta\tau} + u\,\delta_x^{\mathrm{up}}\omega_{i,j}^{n+1} + v\,\delta_y^{\mathrm{up}}\omega_{i,j}^{n+1} = {} & \frac{1}{Re}\,\delta^2\omega_{i,j}^{n+1} \\ & + Ri\left(\cos\phi\,\delta_x\theta_{i,j}^{n} - \sin\phi\,\delta_y\theta_{i,j}^{n}\right),\end{aligned}$$

$$-\delta^2\psi_{i,j}^{n+1} = \omega_{i,j}^{n+1}, \qquad u_{i,j} = \frac{\psi_{i,j+1} - \psi_{i,j-1}}{2h}, \qquad v_{i,j} = -\frac{\psi_{i+1,j} - \psi_{i-1,j}}{2h}.$$

On the walls $$\psi = 0$$, and the vorticity follows from Thom's condition, a Taylor expansion of $$\psi$$ from the wall to the first interior node:

$$\omega_w^{n+1} = -\frac{2\,\psi_{w+1}^{n+1}}{h^2} - \frac{2\,U_w}{h},$$

where $$U_w$$ is the wall speed (the lid speed on the lid and zero elsewhere). Lagging this condition by one step, the usual approach, made fine grids diverge. I therefore put the interior equations, the Poisson equation and Thom's condition into one sparse linear system for $$(\omega, \psi)$$ and solve it directly at every step. The temperature is then advanced with the same implicit upwind scheme and $$1/(Re\,Pr)$$ as the diffusivity. Its boundary conditions are $$\theta = 1$$ on the lid, $$\theta = 0$$ on the bottom and $$3\theta_0 - 4\theta_1 + \theta_2 = 0$$ (a second-order one-sided $$\partial\theta/\partial n = 0$$) on the side walls.

<figure>
  <img src="/images/numerical/mc-grid.png" alt="Inclined cavity with its boundary conditions, and the five-point stencil and Thom's wall condition on the grid" loading="lazy">
  <figcaption>Left: the inclined cavity and its boundary conditions. Right: the five-point stencil used for diffusion and upwind convection, and the two nodes linked by Thom's condition at the lid.</figcaption>
</figure>

<figure>
  <video src="/images/numerical/mc-startup.mp4" poster="/images/numerical/mc-startup-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Start-up of the cavity tilted by 45°: temperature (colour) and streamlines. The orange arrow shows the direction of the lid.</figcaption>
</figure>

## Validation

Without buoyancy the problem reduces to the classic lid-driven cavity, and the centreline velocities agree with Ghia et al. (1982). The Nusselt number converges much more slowly with the grid. It depends on the temperature gradient at the wall, where the first-order upwind error is largest, so a quantity like this needs a higher-order convection scheme.

<figure>
  <img src="/images/numerical/mc-validation.png" alt="Centreline velocities compared with Ghia et al. and average Nusselt number against grid spacing" loading="lazy">
  <figcaption>Centreline velocities against Ghia et al. (1982), and the average Nusselt number on the lid against grid spacing.</figcaption>
</figure>

## Flow in the tilted cavity

The lid drives one large vortex that carries hot fluid down into the cavity, so most of the temperature drop sits in a thin layer above the cold wall. With the solver in place, the course study varied the Reynolds number, the inclination, the Prandtl number and the volume fraction of Al<sub>2</sub>O<sub>3</sub> nanoparticles.

<figure>
  <img src="/images/numerical/mc-inclined.png" alt="Streamlines and isotherms in the cavity tilted by 45 degrees for three Reynolds numbers" loading="lazy">
  <figcaption>Steady streamlines and temperature in the cavity tilted by 45° for three Reynolds numbers.</figcaption>
</figure>

The solver was first written in MATLAB for the course. The figures come from a Python re-implementation with the same discretization.
