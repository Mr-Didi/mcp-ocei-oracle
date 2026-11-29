---
name: ocei-physics-audit
description: Run an adversarial Tri-Track physics, regulatory, and cryptographic audit of orbital AI compute claims using OCEI v2.4. Use when asked to stress-test skeptical aerospace mass/cost bounds (Turyshev/JPL), verify FCC Order DA 26-1273 <600 km solstice-eclipse edges, check van Berkel 2D-torus bisection roofline or Turyshev Gamma downlink limits, replay historical NOAA storms, or audit RFC-8785 ES256 attestation. Do NOT use for routine spot arbitrage (use ocei-live-arbitrage).
license: CC-BY-4.0
compatibility: Requires MCP Streamable HTTP access to https://orbitcompute.ai/mcp (zero-auth) and optional local Python 3.9+ for offline ocei_kernel.py / ocei_rfc8785.py verification.
metadata:
  schema_version: "2.4.0"
  concept_doi: "10.5281/zenodo.24181719"
  pinned_jwks_kid: "ocei-es256-global-v2.3"
---

# OCEI v2.4 Adversarial Physics, Regulatory & Cryptographic Audit

## Execution Sequence
1. **Tri-Track Sensitivity Sweep:** Call `evaluate_orbital_compute_regime` across all three tracks for the same cluster configuration:
   - `realism_mode="target"` (Canonical Reusable-Scale ~15.5 kg/kW MMOD; +16.3% mass margin over SpaceX AI1 75 kW/t)
   - `realism_mode="conservative"` (Legacy Aerospace / Turyshev envelope ~39 kg/kW, 100t V3 @ $40M, +25% EOL radiator margin)
   - `realism_mode="current_2026"` (Pre-Starship 2026 F9-class floor ~43.5 kg/kW)
2. **FCC DA 26-1273 (<600 km) & Altitude Invariants:** Compare `altitude_km=575` (cleared <600 km SSO shell, `beta_crit=66.52°` solstice-eclipse edge), `altitude_km=320` (self-cleaning VLEO), `altitude_km=650` (deferred >600 km), and high-altitude Van Allen radiation / delta-V penalties (`altitude_km=1500+`).
3. **Network & Roofline Bounds:** Check `optical_oisl_laser_network.downlink_bound` (`turyshev_gamma_bits_per_joule`) and `van_berkel_bisection_roofline.tightly_coupled_training_feasible` (`<= 1.6e-5 bits/FLOP` / `I_bisect >= 500k FLOP/Byte`).
4. **Cryptographic Pinning Audit:** Confirm `attestation.key_id == "ocei-es256-global-v2.3"`, verify that revoked RFC-7515 legacy key `ocei-es256-global-v2.2` is NOT in `https://orbitcompute.ai/.well-known/jwks.json` `keys[]`, and cross-check offline with `ocei_rfc8785.py` and `ocei_kernel.py` if local execution is permitted.
5. Present a balanced verdict separating physical feasibility (Stefan-Boltzmann T^4, SEU availability) from launch/bus capital elasticity.
