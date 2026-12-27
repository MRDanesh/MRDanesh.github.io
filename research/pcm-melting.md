---
layout: project
math: true
title: Thermal Design of Solar Panels With Phase-Change Liquid Cooling and Heat Spreaders
permalink: /research/pcm-melting/
glance:
  problem: "Solar panels need effective thermal management, but phase-change materials can melt unevenly and leave much of their latent heat unused."
  role: "Researcher at Concordia University (2025); built the solver and designed solar-panel layouts combining phase-change material with high-conductivity heat spreaders."
  methods: "Enthalpy-based conjugate heat-transfer and melting solver in OpenFOAM."
  outcome: "The best heat-spreader layout melts the material 5.5 times faster at Ra = 10⁶ and raises the average heat-transfer rate by 200% at Ra = 10⁷."
code: https://github.com/MRDanesh/conjugateMeltingFOAM
---

This project studies the thermal design of solar panels using phase-change liquid cooling and high-conductivity heat spreaders. Phase-change materials (PCMs) absorb heat as they melt, but they are often used inefficiently because natural convection in the liquid PCM is weak. I built a simplified benchmark model to determine how embedded heat spreaders can improve heat transport and latent-heat use.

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

<p>All four simulations use \(Ra=10^6\), \(Pr=5\), \(Ste=0.1\), and the same geometry and material properties. The strip shares dimensionless time \(0.1\leq t^*\leq 6.2\). Each panel shows velocity magnitude on the left and temperature \(\theta\) on the right. Velocity is scaled separately in each frame to reveal the flow; temperature remains on the same scale for every case. White lines show streamlines and the melting front.</p>

<figure>
  <img class="pcm-comparison-animation" src="/images/pcm/videos/pcm-all-ra1e6.gif" alt="Continuously looping comparison of melting in cases N, L, TL, and TLB at Rayleigh number one million; velocity and temperature are shown side by side in each case">
  <figcaption>Left to right: cases \(N\), \(L\), \(TL\), and \(TLB\) at \(Ra=10^6\).</figcaption>
</figure>

The system is heated from the top at a fixed temperature and insulated at the bottom. This mimics a sink-limited scenario, where heat has to be redistributed inside the material because it cannot be rejected externally. I tested several conductor topologies and measured their effect on latent heat utilization and on the onset of buoyancy-driven flow in the melted PCM. The outcome is a set of design insights for using conductor networks to draw more heat from the hot side and make melting more uniform.

To simulate the melting process, I developed an enthalpy-based solver in OpenFOAM. The code is available on my **[GitHub](https://github.com/MRDanesh/conjugateMeltingFOAM)**.

## How much faster it melts

Without a conductor, the liquid layer under the hot plate is warm at the top and cool at the bottom, so it stays still and heat crosses it by conduction alone. The layer gets thicker as the material melts, which slows melting further. Each conductor added opens another path for the heat, and the best layout melts the material 5.5 times faster.

<figure class="fig-narrow">
  <img src="/images/pcm/melted-fraction.png" alt="Melted fraction against dimensionless time for the four layouts at Rayleigh number one million; TLB finishes first, then TL, L and N" loading="lazy">
  <figcaption>Melted fraction over time at \(Ra=10^6\). Dots mark the end of melting.</figcaption>
</figure>

<table class="results-table">
  <thead><tr><th>Layout</th><th>Conductors</th><th>Melting time \(t_m^*\)</th><th>Speed-up</th></tr></thead>
  <tbody>
    <tr><td>\(N\)</td><td>None</td><td>6.17</td><td>1</td></tr>
    <tr><td>\(L\)</td><td>Side</td><td>2.45</td><td>2.5×</td></tr>
    <tr><td>\(TL\)</td><td>Top and side</td><td>1.44</td><td>4.3×</td></tr>
    <tr><td>\(TLB\)</td><td>Top, side and bottom</td><td>1.12</td><td>5.5×</td></tr>
  </tbody>
</table>

The average heat-transfer rate in case \\(TLB\\) is 2.7 times that of case \\(N\\) at \\(Ra=10^6\\), and 3 times (200% higher) at \\(Ra=10^7\\).

## Conduction or convection?

The conductors help in two ways: they carry heat to the side and bottom of the material, and they set the liquid in motion by heating it from the side and from below. To separate the two effects, I varied the Rayleigh number from \\(10^3\\), where buoyancy is negligible, to \\(10^7\\).

<figure class="fig-narrow">
  <img src="/images/pcm/melting-time-rayleigh.png" alt="Melting time against Rayleigh number for layouts L, TL and TLB; it is flat up to ten thousand and then falls slowly" loading="lazy">
  <figcaption>Melting time against Rayleigh number.</figcaption>
</figure>

Conduction through the conductors does most of the work. On its own it shortens the melting time by a factor of 2.1 to 4.1, depending on the layout. Buoyancy adds a further factor of at most 1.7, even at the highest Rayleigh number.

## Related publications

- **M.R. Daneshvar Garmroodi** and I. Karimfazli. **Enhancement of buoyancy-driven melting**. *In preparation for the International Journal of Heat and Mass Transfer*.
