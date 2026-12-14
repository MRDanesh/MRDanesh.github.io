---
layout: project
title: Robust PCA for Denoising Corrupted Flow Fields
permalink: /research/rpca-denoising/
math: true
code: https://github.com/MRDanesh/RPCA_denoising
glance:
  problem: "Experimental flow fields such as PIV contain outliers and missing vectors that ruin POD and DMD."
  role: "Re-implementation and evaluation of the method in Scherl et al., Phys. Rev. Fluids 5, 054401 (2020)."
  methods: "Robust principal component analysis (principal component pursuit, inexact ALM), POD, exact DMD."
  outcome: "With 10% of the velocity data corrupted, the filtered field is within 0.4% of the clean field, and the DMD noise damping drops by a factor of about 235."
---

Measured flow fields, especially from PIV, often contain spurious vectors and gaps. POD and DMD are least-squares methods, so a small number of wild values can wreck the modes and the DMD eigenvalues. In this project I re-implemented the robust principal component analysis (RPCA) filter of [Scherl et al. (2020)](https://doi.org/10.1103/PhysRevFluids.5.054401) and tested it on the cylinder wake at Reynolds number 100.

## Method

Each snapshot $$k$$ stacks both velocity components at all $$N = 5000$$ grid points into one column, and the $$m = 200$$ snapshots form the data matrix

$$\mathbf{x}_k = \begin{bmatrix} \mathbf{u}(t_k) \\ \mathbf{v}(t_k) \end{bmatrix} \in \mathbb{R}^{n}, \qquad \mathbf{X} = \begin{bmatrix} \mathbf{x}_1 & \mathbf{x}_2 & \cdots & \mathbf{x}_m \end{bmatrix} \in \mathbb{R}^{n \times m}, \qquad n = 2N.$$

### The optimization problem

RPCA splits $$\mathbf{X}$$ into a low-rank part $$\mathbf{L}$$ that holds the coherent flow and a sparse part $$\mathbf{S}$$ that holds the outliers. Ideally it would minimize the rank of $$\mathbf{L}$$ and the number of nonzero entries of $$\mathbf{S}$$, but that problem is not convex. RPCA solves its convex relaxation instead:

$$\min_{\mathbf{L},\mathbf{S}} \; \lVert\mathbf{L}\rVert_* + \lambda_0 \lVert\mathbf{S}\rVert_1 \quad \text{subject to} \quad \mathbf{L} + \mathbf{S} = \mathbf{X}, \qquad \lambda_0 = \frac{\lambda}{\sqrt{\max(n,m)}}, \quad \lambda = 1.$$

The two norms are

$$\lVert\mathbf{L}\rVert_* = \sum_{i} \sigma_i(\mathbf{L}), \qquad \lVert\mathbf{S}\rVert_1 = \sum_{i,j} \lvert S_{ij} \rvert .$$

The nuclear norm $$\lVert\mathbf{L}\rVert_*$$ is the sum of the singular values of $$\mathbf{L}$$. It is the closest convex substitute for the rank, and minimizing it drives the small singular values to zero. The $$\ell_1$$ norm plays the same role for the number of nonzero entries of $$\mathbf{S}$$.

### Solving it: inexact augmented Lagrange multipliers

The constraint is added to the objective with a Lagrange multiplier matrix $$\mathbf{Y}$$ and a quadratic penalty with weight $$\mu$$:

$$\mathcal{L}(\mathbf{L},\mathbf{S},\mathbf{Y}) = \lVert\mathbf{L}\rVert_* + \lambda_0 \lVert\mathbf{S}\rVert_1 + \langle \mathbf{Y}, \mathbf{X}-\mathbf{L}-\mathbf{S} \rangle + \frac{\mu}{2} \lVert \mathbf{X}-\mathbf{L}-\mathbf{S} \rVert_F^2 .$$

Minimizing over $$\mathbf{L}$$ and $$\mathbf{S}$$ one at a time has a closed form for each, built from two thresholding operators:

$$\mathcal{S}_\tau(x) = \operatorname{sign}(x)\,\max(\lvert x \rvert - \tau,\, 0), \qquad \mathcal{D}_\tau(\mathbf{M}) = \mathbf{U}\,\mathcal{S}_\tau(\boldsymbol{\Sigma})\,\mathbf{V}^T \quad \text{with} \quad \mathbf{M} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^T .$$

$$\mathcal{S}_\tau$$ is soft thresholding, applied to every entry. $$\mathcal{D}_\tau$$ is singular-value thresholding: it shrinks every singular value by $$\tau$$ and drops those that become negative. Starting from $$\mathbf{L}_0 = \mathbf{S}_0 = \mathbf{0}$$, $$\mathbf{Y}_0 = \mathbf{X} / \max\!\left(\lVert\mathbf{X}\rVert_2,\, \lVert\mathbf{X}\rVert_\infty / \lambda_0\right)$$ and $$\mu_0 = 1.25 / \lVert\mathbf{X}\rVert_2$$, each iteration is

$$\begin{aligned}
\mathbf{L}_{k+1} &= \mathcal{D}_{1/\mu_k}\!\left(\mathbf{X} - \mathbf{S}_k + \mu_k^{-1}\mathbf{Y}_k\right), \\
\mathbf{S}_{k+1} &= \mathcal{S}_{\lambda_0/\mu_k}\!\left(\mathbf{X} - \mathbf{L}_{k+1} + \mu_k^{-1}\mathbf{Y}_k\right), \\
\mathbf{Y}_{k+1} &= \mathbf{Y}_k + \mu_k\left(\mathbf{X} - \mathbf{L}_{k+1} - \mathbf{S}_{k+1}\right), \\
\mu_{k+1} &= \min(\rho\,\mu_k,\ \mu_{\max}), \qquad \rho = 1.5 .
\end{aligned}$$

The loop stops when $$\lVert \mathbf{X}-\mathbf{L}-\mathbf{S} \rVert_F / \lVert\mathbf{X}\rVert_F < 10^{-7}$$, which takes about 40 iterations here.

### Reconstructing the flow

Each column of $$\mathbf{L}$$ is a cleaned snapshot. Splitting it back into its two halves gives the velocity field, and the vorticity follows by finite differences on the grid:

$$\mathbf{l}_k = \begin{bmatrix} \tilde{\mathbf{u}}(t_k) \\ \tilde{\mathbf{v}}(t_k) \end{bmatrix}, \qquad \tilde{\omega}_z = \frac{\partial \tilde v}{\partial x} - \frac{\partial \tilde u}{\partial y} .$$

The robust POD modes are the left singular vectors of $$\mathbf{L}$$, and a snapshot can be rebuilt from the first $$r$$ of them:

$$\mathbf{L} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^T, \qquad \mathbf{l}_k \approx \sum_{j=1}^{r} \mathbf{u}_j\, \sigma_j\, V_{kj} .$$

The first mode $$\mathbf{u}_1$$ is the mean flow, and the following modes come in pairs, one pair for each shedding harmonic. Robust DMD (RDMD) applies exact DMD to $$\mathbf{L}$$. With $$\mathbf{L}_1 = [\mathbf{l}_1 \cdots \mathbf{l}_{m-1}]$$, $$\mathbf{L}_2 = [\mathbf{l}_2 \cdots \mathbf{l}_m]$$ and the rank-$$r$$ SVD $$\mathbf{L}_1 \approx \mathbf{U}_r\boldsymbol{\Sigma}_r\mathbf{V}_r^T$$,

$$\tilde{\mathbf{A}} = \mathbf{U}_r^T \mathbf{L}_2 \mathbf{V}_r \boldsymbol{\Sigma}_r^{-1}, \qquad \tilde{\mathbf{A}}\mathbf{W} = \mathbf{W}\boldsymbol{\Gamma}, \qquad \boldsymbol{\Phi} = \mathbf{L}_2 \mathbf{V}_r \boldsymbol{\Sigma}_r^{-1} \mathbf{W},$$

and the flow is reconstructed, or predicted forward in time, as

$$\mathbf{l}_k \approx \boldsymbol{\Phi}\, \boldsymbol{\Gamma}^{k-1} \mathbf{b}, \qquad \mathbf{b} = \boldsymbol{\Phi}^{\dagger}\, \mathbf{l}_1, \qquad \omega_j = \frac{\ln \gamma_j}{\Delta t} .$$

Here $$\gamma_j$$ are the discrete-time DMD eigenvalues, the diagonal of $$\boldsymbol{\Gamma}$$, and $$\omega_j$$ are the continuous-time ones. I use $$r = 21$$: the mean plus ten shedding pairs.

### Corrupting the data

To test the filter, I corrupt the clean simulation in the same way as the paper. At a fraction $$\eta$$ of the points in space and time, both velocity components are replaced by $$\pm 10$$ times the standard deviation of $$u$$. The points are chosen either uniformly or with a bias towards the vortex cores, which is closer to what happens in PIV.

<figure>
  <video src="/images/rpca/rpca-filtering.mp4" poster="/images/rpca/rpca-filtering.png" autoplay loop muted playsinline></video>
  <figcaption>Vorticity of the corrupted data, the low-rank part, the sparse part and the clean flow, with 10% of the velocity measurements corrupted near the vortex cores.</figcaption>
</figure>

## How much corruption it can handle

With uniform corruption the filtered field stays within 0.2% of the clean field up to $$\eta = 10\%$$, and within 3% even when half of the measurements are corrupted. Corruption that targets the vortex cores is harder: the error is 0.4% at 10%, but it grows quickly beyond 20%, because by then most of the wake itself has been overwritten.

<figure class="fig-narrow">
  <img src="/images/rpca/rpca-error.png" alt="Error of the RPCA low-rank field against the fraction of corrupted measurements" loading="lazy">
  <figcaption>Error of the low-rank field against the clean data for uniform and vorticity-biased corruption. The dashed line is the error of the corrupted data itself.</figcaption>
</figure>

The weight $$\lambda$$ matters. With $$\lambda = 0.1$$ the filter is too aggressive and moves most of the wake into $$\mathbf{S}$$. With $$\lambda = 10$$ it does nothing and the corruption stays in $$\mathbf{L}$$. The theoretical value $$\lambda = 1$$ separates the two cleanly, as in the paper.

<figure>
  <img src="/images/rpca/rpca-lambda.png" alt="Low-rank and sparse parts for lambda equal to 0.1, 1 and 10" loading="lazy">
  <figcaption>Low-rank and sparse parts of a snapshot with 10% uniform corruption for three values of $\lambda$.</figcaption>
</figure>

## Effect on POD and DMD

Standard POD of the corrupted data gives modes buried in noise. POD of the filtered data recovers the mean flow and the shedding modes almost exactly.

<figure>
  <img src="/images/rpca/rpca-modes.png" alt="POD vorticity modes of the clean data, the corrupted data and the RPCA-filtered data" loading="lazy">
  <figcaption>Odd POD modes (vorticity) of the clean data, of the corrupted data and of the RPCA-filtered data, with 10% vorticity-biased corruption.</figcaption>
</figure>

DMD is even more sensitive. For a periodic wake the eigenvalues should sit on the unit circle, but noise pulls them inside it and adds a spurious damping that grows with the square of the frequency. On the corrupted data, DMD loses the shedding frequencies completely. After filtering, the eigenvalues fall back on top of the clean ones, and the fitted damping coefficient drops by a factor of about 235.

<figure>
  <img src="/images/rpca/rpca-dmd.png" alt="DMD eigenvalues of the clean, corrupted and RPCA-filtered data" loading="lazy">
  <figcaption>DMD eigenvalues of the clean data, the corrupted data and the RPCA-filtered data (RDMD), in discrete time (left) and continuous time (right). The dashed parabola is the best fit to the corrupted eigenvalues.</figcaption>
</figure>

The data set here is a different simulation from the one in the paper (a 100 × 50 grid behind the cylinder with 200 snapshots), so the numbers differ, but the conclusions match: RPCA removes sparse corruption that POD and DMD cannot handle on their own.

**Reference:** I. Scherl, B. Strom, J. K. Shang, O. Williams, B. L. Polagye and S. L. Brunton, *Robust principal component analysis for modal decomposition of corrupt fluid flows*, Phys. Rev. Fluids 5, 054401 (2020).
