---
layout: project
title: Thermal Design of Solar Panels With Phase-Change Liquid Cooling and Heat Spreaders
permalink: /research/pcm-melting/
glance:
  problem: "Solar panels need effective thermal management, but phase-change materials can melt unevenly and leave much of their latent heat unused."
  role: "Researcher at Concordia University (2025); built the solver and designed solar-panel layouts combining phase-change material with high-conductivity heat spreaders."
  methods: "Enthalpy-based conjugate heat-transfer and melting solver in OpenFOAM."
  outcome: "Heat-spreader layouts that lower the hot-side temperature and increase heat-transfer efficiency by 200% in the best case."
code: https://github.com/MRDanesh/conjugateMeltingFOAM
---

This project studies the thermal design of solar panels using phase-change liquid cooling and high-conductivity heat spreaders. Phase-change materials (PCMs) absorb heat as they melt, but they are often used inefficiently because natural convection in the liquid PCM is weak. In collaboration with Université de Lorraine, we built a simplified benchmark model to determine how embedded heat spreaders can improve heat transport and latent-heat use.

<figure>
  <img src="/images/PCM.gif" alt="Phase-change liquid cooling with and without high-conductivity heat spreaders">
</figure>

The system is heated from the top at a fixed temperature and insulated at the bottom. This mimics a sink-limited scenario, where heat has to be redistributed inside the material because it cannot be rejected externally. We tested several conductor topologies and measured their effect on latent heat utilization and on the onset of buoyancy-driven flow in the melted PCM. The outcome is a set of design insights for using conductor networks to lower the hot-side temperature and make melting more uniform.

To simulate the melting process, I developed an enthalpy-based solver in OpenFOAM. The code is available on my **[GitHub](https://github.com/MRDanesh/conjugateMeltingFOAM)**.

## Related publications

- **M.R. Daneshvar Garmroodi** and I. Karimfazli. **Enhancement of buoyancy-driven melting**. *In preparation for the International Journal of Heat and Mass Transfer*.
