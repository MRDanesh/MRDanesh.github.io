---
layout: project
math: true
title: Thermal Design of Solar Panels With Phase-Change Liquid Cooling and Heat Spreaders
permalink: /research/pcm-melting/
glance:
  problem: "Solar panels need effective thermal management, but phase-change materials can melt unevenly and leave much of their latent heat unused."
  role: "Researcher at Concordia University (2025); built the solver and designed solar-panel layouts combining phase-change material with high-conductivity heat spreaders."
  methods: "Enthalpy-based conjugate heat-transfer and melting solver in OpenFOAM."
  outcome: "Heat-spreader layouts that lower the hot-side temperature and increase heat-transfer efficiency by 200% in the best case."
code: https://github.com/MRDanesh/conjugateMeltingFOAM
---

This project studies the thermal design of solar panels using phase-change liquid cooling and high-conductivity heat spreaders. Phase-change materials (PCMs) absorb heat as they melt, but they are often used inefficiently because natural convection in the liquid PCM is weak. We built a simplified benchmark model to determine how embedded heat spreaders can improve heat transport and latent-heat use.

<figure>
  <a href="/images/pcm/solar-panel-to-model.svg" target="_blank" rel="noopener noreferrer">
    <img src="/images/pcm/solar-panel-to-model.svg" alt="Solar panel with PCM backing and a highlighted half-period, leading to the top-heated two-dimensional model with symmetry boundaries and an insulated bottom">
  </a>
  <figcaption>From the solar-panel assembly to the model problem (case \(TLB\) shown). Select the figure to enlarge it.</figcaption>
</figure>

<figure>
  <a href="/images/pcm/model-cases.svg" target="_blank" rel="noopener noreferrer">
    <img src="/images/pcm/model-cases.svg" alt="Four model geometries: N has no conductor, L has a side conductor, TL adds a top conductor, and TLB also has a bottom conductor" loading="lazy">
  </a>
  <figcaption>The four conductor layouts use the same PCM region and top-heated setup. Select the figure to enlarge it.</figcaption>
</figure>

<h2>Melting at the same conditions</h2>

<p>All four simulations use \(Ra=10^6\), \(Pr=5\), \(Ste=0.1\), and the same geometry and material properties. The strip shares dimensionless time \(0.1\leq t^*\leq 6.2\); a completed case holds its final field while the others continue. Each panel shows velocity magnitude on the left and temperature \(\theta\) on the right. As in the original animation, velocity is scaled separately in each frame to reveal the flow; temperature remains on the same scale for every case. White lines show streamlines and the melting front.</p>

<figure>
  <img class="pcm-comparison-animation" src="/images/pcm/videos/pcm-all-ra1e6.gif" alt="Continuously looping comparison of melting in cases N, L, TL, and TLB at Rayleigh number one million; velocity and temperature are shown side by side in each case">
  <figcaption>Left to right: cases \(N\), \(L\), \(TL\), and \(TLB\) at \(Ra=10^6\).</figcaption>
</figure>

<p>Individual animations: <a href="/images/pcm/videos/pcm-n-ra1e6.gif">\(N\)</a> · <a href="/images/pcm/videos/pcm-l-ra1e6.gif">\(L\)</a> · <a href="/images/pcm/videos/pcm-tl-ra1e6.gif">\(TL\)</a> · <a href="/images/pcm/videos/pcm-tlb-ra1e6.gif">\(TLB\)</a>.</p>


The system is heated from the top at a fixed temperature and insulated at the bottom. This mimics a sink-limited scenario, where heat has to be redistributed inside the material because it cannot be rejected externally. We tested several conductor topologies and measured their effect on latent heat utilization and on the onset of buoyancy-driven flow in the melted PCM. The outcome is a set of design insights for using conductor networks to lower the hot-side temperature and make melting more uniform.

To simulate the melting process, I developed an enthalpy-based solver in OpenFOAM. The code is available on my **[GitHub](https://github.com/MRDanesh/conjugateMeltingFOAM)**.

## Related publications

- **M.R. Daneshvar Garmroodi** and I. Karimfazli. **Enhancement of buoyancy-driven melting**. *In preparation for the International Journal of Heat and Mass Transfer*.
