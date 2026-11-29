#!/usr/bin/env node
import readline from "node:readline";

const ORACLE_MCP_URL = "https://orbitcompute.ai/mcp";
const SUPPORTED_VERSIONS = new Set(["2025-06-18", "2025-03-26", "2024-11-05"]);

const RO_ANNOTATIONS = {
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: false
};

const ATTESTED_OUT_SCHEMA = {
  type: "object",
  properties: {
    schema_version: { type: "string" },
    attestation: { type: "object" }
  },
  additionalProperties: true
};

const FALLBACK_TOOLS = [
  {
    name: "evaluate_orbital_compute_regime",
    description: "Full physics, Tri-Track 5-year TCO (target/conservative/current_2026), and credit-underwriting audit for an orbital AI cluster (Vera Rubin NVL72, Starmind AI1, Trillium TPU v6e, Blackwell GB200, Terafab 370K; Starship V3/V4, New Glenn 9x4; Van Allen belts, Turyshev Gamma, van Berkel roofline).",
    annotations: RO_ANNOTATIONS,
    outputSchema: ATTESTED_OUT_SCHEMA,
    inputSchema: {
      type: "object",
      properties: {
        power_mw: { type: "number", minimum: 1, maximum: 100000, default: 100 },
        altitude_km: { type: "number", minimum: 300, maximum: 35786, default: 650 },
        beta_deg: { type: "number", minimum: 0, maximum: 90, default: 75 },
        hw: { type: "string", enum: ["rubin_nvl72", "starmind_ai1", "trillium_tpu_v6e", "blackwell_b200", "terafab_370k"], default: "rubin_nvl72" },
        launch_vehicle: { type: "string", enum: ["starship_v3", "starship_v4", "new_glenn_9x4"], default: "starship_v3" },
        realism_mode: { type: "string", enum: ["target", "conservative", "current_2026"], default: "target", description: "Cost/mass sensitivity track: target (canonical ~15.5 kg/kW), conservative (~39 kg/kW), current_2026 (~43.5 kg/kW)." },
        loop_temp_c: { type: "number", minimum: 40, maximum: 120, default: 80 },
        grid_price_usd_mwh: { type: "number", minimum: -200, maximum: 5000, default: 115 },
        grid_hub: { type: "string", enum: ["baseline", "ercot", "pjm", "pjm_dom", "epex"], default: "baseline" },
        earth_capex_factor: { type: "number", minimum: 0.4, maximum: 1.5, default: 1.0 },
        annual_attrition_pct: { type: "number", minimum: 0, maximum: 20, default: 0 },
        comm_intensity_bits_per_flop: { type: "number", minimum: 1e-11, maximum: 1e-3, default: 1e-8 },
        storm_mode: { type: "string", enum: ["live", "g0_quiet", "g3_storm", "g5_extreme"], default: "live" }
      }
    }
  },
  {
    name: "compute_arbitrage_dispatch",
    description: "Fast binary economic dispatch decision comparing a terrestrial electricity price or live hub (ercot, pjm, pjm_dom, epex) against dynamic brownfield breakeven (equal-$ & availability-adjusted $/MTok parity) plus greenfield TCO parity and regional min-hub routing.",
    annotations: RO_ANNOTATIONS,
    outputSchema: ATTESTED_OUT_SCHEMA,
    inputSchema: {
      type: "object",
      properties: {
        power_mw: { type: "number", minimum: 1, maximum: 100000, default: 100 },
        grid_price_usd_mwh: { type: "number", minimum: -200, maximum: 5000 },
        grid_hub: { type: "string", enum: ["baseline", "ercot", "pjm", "pjm_dom", "epex"], default: "ercot" },
        hw: { type: "string", enum: ["rubin_nvl72", "starmind_ai1", "trillium_tpu_v6e", "blackwell_b200", "terafab_370k"], default: "rubin_nvl72" },
        launch_vehicle: { type: "string", enum: ["starship_v3", "starship_v4", "new_glenn_9x4"], default: "starship_v3" },
        realism_mode: { type: "string", enum: ["target", "conservative", "current_2026"], default: "target" },
        storm_mode: { type: "string", enum: ["live", "g0_quiet", "g3_storm", "g5_extreme"], default: "live" }
      }
    }
  },
  {
    name: "solve_optimal_workload_allocation",
    description: "Multi-shell percentage constraint solver across 650 km Dawn-Dusk SSO, 320 km self-cleaning VLEO Edge, and Terrestrial Spot Grids based on latency SLA, Turyshev downlink intensity, van Berkel roofline, space weather, and electricity price.",
    annotations: RO_ANNOTATIONS,
    outputSchema: ATTESTED_OUT_SCHEMA,
    inputSchema: {
      type: "object",
      properties: {
        workload_type: { type: "string", enum: ["frontier_training", "batch_inference", "realtime_inference"], default: "frontier_training" },
        max_latency_ms: { type: "number", minimum: 1, maximum: 10000, default: 45 },
        grid_price_usd_mwh: { type: "number", minimum: -200, maximum: 5000 },
        grid_hub: { type: "string", enum: ["baseline", "ercot", "pjm", "pjm_dom", "epex"], default: "baseline" },
        comm_intensity_bits_per_flop: { type: "number", minimum: 1e-11, maximum: 1e-3, default: 1e-8 },
        realism_mode: { type: "string", enum: ["target", "conservative", "current_2026"], default: "target" },
        storm_mode: { type: "string", enum: ["live", "g0_quiet", "g3_storm", "g5_extreme"], default: "live" }
      }
    }
  },
  {
    name: "get_ocei_history_and_live_grids",
    description: "Retrieves Cloudflare D1 empirical time-series snapshots of OCEI-Spot, true 60-minute settlement TWAP (4/4 15m cadence), observed availability window, live ECB EUR/USD FX, 6-stream NOAA SOLAR-1 status, and 4 wholesale electricity nodes (ERCOT TX, PJM Western Hub, PJM Dominion VA, EPEX DE-LU).",
    annotations: RO_ANNOTATIONS,
    outputSchema: ATTESTED_OUT_SCHEMA,
    inputSchema: {
      type: "object",
      properties: {
        hours: { type: "number", minimum: 1, maximum: 720, default: 24 },
        limit: { type: "number", minimum: 1, maximum: 200, default: 48 }
      }
    }
  }
];

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false
});

rl.on("line", async (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let req;
  try {
    req = JSON.parse(trimmed);
  } catch (err) {
    process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }) + "\n");
    return;
  }

  if (req.id === undefined || req.id === null) return;

  if (req.method === "initialize") {
    const reqVer = req.params && req.params.protocolVersion;
    const protocolVersion = SUPPORTED_VERSIONS.has(reqVer) ? reqVer : "2025-06-18";
    process.stdout.write(JSON.stringify({
      jsonrpc: "2.0",
      id: req.id,
      result: {
        protocolVersion,
        capabilities: { tools: {}, resources: {}, prompts: {} },
        serverInfo: { name: "mcp-ocei-oracle", version: "2.4.0" }
      }
    }) + "\n");
    return;
  }

  if (req.method === "ping") {
    process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: req.id, result: {} }) + "\n");
    return;
  }

  try {
    const res = await fetch(ORACLE_MCP_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(req),
      signal: AbortSignal.timeout(15000)
    });
    const data = await res.json();
    process.stdout.write(JSON.stringify(data) + "\n");
  } catch (err) {
    if (req.method === "tools/list") {
      process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: req.id, result: { tools: FALLBACK_TOOLS } }) + "\n");
      return;
    }
    process.stdout.write(JSON.stringify({
      jsonrpc: "2.0",
      id: req.id,
      error: { code: -32603, message: "Upstream OCEI Oracle error: " + err.message }
    }) + "\n");
  }
});
