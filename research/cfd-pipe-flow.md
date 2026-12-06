---
layout: project
title: Developing Flow and Heat Transfer in a Pipe
permalink: /research/cfd-pipe-flow/
math: true
code: https://github.com/MRDanesh/Advanced-CFD-Course
glance:
  problem: "Water enters a heated pipe with a uniform velocity and temperature, and both profiles develop along the pipe."
  role: "Graduate course project (Computational Fluid Dynamics, Amirkabir University of Technology): axisymmetric finite-volume solver and validation."
  methods: "Finite volumes on a staggered grid in cylindrical coordinates, first-order upwind convection, SIMPLE and SIMPLEC pressure–velocity coupling, energy equation with a constant wall temperature."
  outcome: "A solver that recovers the analytical fully developed friction and Nusselt number, and a comparison of how SIMPLE and SIMPLEC converge."
---

The flow is steady, laminar and axisymmetric. In cylindrical coordinates, scaled by the pipe diameter and the inlet velocity, the continuity, axial momentum and energy equations are

$$\frac{\partial u}{\partial z} + \frac{1}{r}\frac{\partial (r v)}{\partial r} = 0, \qquad \mathbf{u}\cdot\nabla u = -\frac{\partial p}{\partial z} + \frac{1}{Re}\nabla^2 u, \qquad \mathbf{u}\cdot\nabla\theta = \frac{1}{Re\,Pr}\nabla^2\theta,$$

together with the radial momentum equation.

## Staggered grid

Pressure and temperature are stored at cell centres, the axial velocity $$u$$ on the faces normal to $$z$$ and the radial velocity $$v$$ on the faces normal to $$r$$. Each velocity therefore has its own control volume, shifted half a cell from the pressure cell. The pressure difference between two neighbouring centres drives the velocity on the face between them, so the odd–even pressure checkerboard of a collocated grid cannot appear.

<figure>
  <img src="/images/numerical/pipe-staggered.png" alt="Pipe domain with boundary conditions and the staggered grid with pressure, axial and radial velocity locations" loading="lazy">
  <figcaption>Left: the computational domain, half the pipe from the axis to the wall, with its boundary conditions. Right: the staggered grid. Pressure and temperature sit at cell centres (dots), $u$ and $v$ on the cell faces (arrows). The grey cell is a pressure cell with its neighbours $E, W, N, S$ and faces $e, w, n, s$. The dashed and dotted boxes are a $u$ and a $v$ control volume.</figcaption>
</figure>

## Finite-volume equations

Integrating a transport equation for $$\phi$$ ($$u$$, $$v$$ or $$\theta$$) over its control volume gives one algebraic equation per cell:

$$a_P\,\phi_P = a_E\,\phi_E + a_W\,\phi_W + a_N\,\phi_N + a_S\,\phi_S + b.$$

With first-order upwinding for convection and central differences for diffusion, the coefficients are

$$a_E = D_e + \max(-F_e, 0), \qquad a_W = D_w + \max(F_w, 0),$$

$$a_N = D_n + \max(-F_n, 0), \qquad a_S = D_s + \max(F_s, 0),$$

$$a_P = a_E + a_W + a_N + a_S + (F_e - F_w + F_n - F_s),$$

where $$F_e = u_e A_e$$ is the mass flux through face $$e$$ and $$D_e = \Gamma A_e/\Delta z$$ its diffusive conductance, with $$\Gamma = 1/Re$$ for momentum and $$1/(Re\,Pr)$$ for temperature. The face areas carry the cylindrical geometry: $$A_e = A_w = r_P\,\Delta r$$ and $$A_n = r_n\,\Delta z$$, $$A_s = r_s\,\Delta z$$ per radian. For the axial velocity on face $$e$$ the source is the pressure difference across it,

$$a_e\,u_e = \sum a_{nb}\,u_{nb} + (p_P - p_E)\,A_e,$$

and the radial equation has the extra viscous term $$-v/(Re\,r^2)$$, which adds $$\Delta V/(Re\,r_n^2)$$ to $$a_P$$.

## SIMPLE and SIMPLEC

Incompressible flow has no equation for pressure, so SIMPLE builds one from continuity. Each iteration:

1. solves the momentum equations with the current pressure $$p^*$$ for $$u^*, v^*$$, under-relaxed with a factor $$\alpha_u$$;
2. writes the velocity correction as $$u_e' = d_e\,(p_P' - p_E')$$, with $$d_e = A_e/a_e$$ (SIMPLE) or $$d_e = A_e/(a_e - \sum a_{nb})$$ (SIMPLEC);
3. solves the pressure-correction equation, which requires every cell to conserve mass,

   $$a_P\,p_P' = a_E\,p_E' + a_W\,p_W' + a_N\,p_N' + a_S\,p_S' + b',$$

   $$a_E = d_e A_e,\ \dots, \qquad b' = u_w^* A_w - u_e^* A_e + v_s^* A_s - v_n^* A_n;$$

4. corrects $$u = u^* + u'$$, $$v = v^* + v'$$ and $$p = p^* + \alpha_p\,p'$$, and repeats until the mass imbalance is negligible.

The inlet has a uniform velocity, the wall no slip, the axis $$v = 0$$ with zero radial gradients, and the outlet zero axial gradients with a global mass correction. The energy equation is solved once the flow has converged, with $$\theta = 0$$ at the inlet and $$\theta = 1$$ on the wall.

<figure>
  <video src="/images/numerical/pipe-march.mp4" poster="/images/numerical/pipe-march-poster.jpg" autoplay loop muted playsinline></video>
  <figcaption>Travelling down the pipe: the velocity profile becomes parabolic within a few diameters, while the temperature profile keeps developing much longer.</figcaption>
</figure>

## Validation

Far from the inlet both profiles should reach their analytical forms: the Hagen–Poiseuille parabola with $$C_f\,Re = 16$$, and $$Nu = 3.66$$ for a constant wall temperature. The solver reaches both, and refining the grid changes them very little.

<figure>
  <img src="/images/numerical/pipe-grid.png" alt="Outlet velocity and temperature profiles on six grids, and the convergence of skin friction and Nusselt number" loading="lazy">
  <figcaption>Grid study: outlet velocity and temperature profiles, and the outlet skin friction and Nusselt number relative to the analytical values.</figcaption>
</figure>

<figure>
  <img src="/images/numerical/pipe-fields.png" alt="Axial velocity and temperature fields in the pipe" loading="lazy">
  <figcaption>Axial velocity and temperature, mirrored about the axis. The radius is stretched for visibility.</figcaption>
</figure>

## Convergence of SIMPLE and SIMPLEC

SIMPLE drops part of the velocity correction, so it needs under-relaxation of both momentum and pressure. SIMPLEC keeps a better approximation of that term, so the pressure needs no under-relaxation. With moderate momentum relaxation the two take about the same number of iterations. With aggressive relaxation SIMPLEC converges faster. On this problem its main benefit is one fewer relaxation factor to tune.

<figure>
  <img src="/images/numerical/pipe-pressure.png" alt="Pressure drop against flow rate and iterations against the relaxation factor for SIMPLE and SIMPLEC" loading="lazy">
  <figcaption>Left: pressure drop against flow rate, compared with Hagen–Poiseuille. Right: iterations to converge against the momentum relaxation factor.</figcaption>
</figure>

The solver was first written in MATLAB for the course. The figures come from a Python re-implementation with the same discretization.
