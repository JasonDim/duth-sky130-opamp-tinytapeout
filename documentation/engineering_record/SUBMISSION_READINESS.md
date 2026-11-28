# Submission readiness — tt_um_duth_opamp rev3 (final assessment, 2026-11-24)

**Verdict:** the frozen rev3 production files meet every *verifiable* mandatory Tiny Tapeout requirement. The official precheck passes 17/17 on the production GDS, and DRC, LVS and the GDS round trip are clean.

Submission is blocked only by user actions (author metadata, shuttle choice, repository/CI, purchase) and by two items that cannot be verified locally: the CI run on GitHub and top-module uniqueness. The analog risks below are performance matters, not compliance failures.

## 1. Frozen production baseline
- **Production files** (identical to the files that passed the official precheck):

  | File | SHA-256 |
  |---|---|
  | `tt_submission/gds/tt_um_duth_opamp.gds` | `e01290a60bfcc5db1736a61d5633ed8cefeb79e1888134c673ab9f6c47a774ff` |
  | `tools/precheck_run_rev3/tt_submission/tt_um_duth_opamp.gds` (staged precheck input) | same |
  | `tt_submission/lef/tt_um_duth_opamp.lef` | `e0ce8320d2ef2b3d8365c9bf8aa9210620b123827ee68269bf7073d53986e631` |
  | staged precheck LEF | same |

  Re-verified at the end of this phase. No production geometry changed after the precheck.
- **Frozen archive:** `archive/rev3_production_frozen_20261124_165136.tar` (SHA-256 `d4b83aa4…`), restore-tested.
- **Earlier checkpoints, all preserved:**
  - `archive/baseline_rev2_995c706_20261124_124333.tar`
  - `tt_submission/rev2_baseline_20261124/`
  - `archive/2026-11-24_pre_rev2.tar`
  - `/foss/designs/opamp_research_backup_20261124_115414.tar`

## 2. Mandatory Tiny Tapeout requirements
See `TINYTAPEOUT_COMPLIANCE_CHECKLIST.csv` (R01–R30) for sources and evidence.

| Status | Items |
|---|---|
| **PASS (verified locally on production files)** | analog pin usage/order and analog_pins = 3 (R01–R03); unused analog pins carry no metal (R04, precheck-enforced); unused digital outputs to GND (R06); power stripes on met4, width and extent (R07–R10); no met5 (R13); template pins unmodified (R14); 1x2 tile and boundary (R15); file naming/locations (R17); project.v (R18); docs/info.md (R20); hierarchical layout (R21); analog flow incl. LVS and post-layout simulation (R22); simulation with the shuttle PDK (R23); official precheck 17/17 (R24); analog pin current < 4 mA (R05a) |
| **OPEN — user action required** | `info.yaml` author (`TODO-author`) (R19); GitHub repository, `gds`/`precheck` CI runs on GitHub, tile and pin purchase, submission (R26) |
| **OPEN — cannot be verified locally** | top-module uniqueness on the shuttle (R16); CI precheck uses the nixpkgs Magic build (local run: Magic 8.3.685) (R25); ttsky26d using the same `tt_asw_3v3` as all released SKY shuttles (R28) |
| **INFORMATIONAL (not a pass/fail requirement)** | analog path R < 500 Ω / C < 5 pF is a platform property; it is not a design requirement, but it defines the stability envelope below (R05b) |

## 3. Analog performance (post-layout, shuttle PDK `0536d02d`)

### 3.1 Nominal (tt, 27 °C, 1.8 V, CL 5 pF)
Full table: `plots/nominal_table.md`.

| Metric | Value |
|---|---|
| A0 | 72.5 dB |
| UGF / GBW | 14.2 / 15.7 MHz |
| PM / GM | 63.6° / 23.1 dB |
| IDD / power | 196 µA / 353 µW |
| CMRR / PSRR+ / PSRR− (1 Hz) | 68.3 / 83.7 / 73.5 dB |
| Input noise | 280 nV/√Hz at 1 kHz, 22.6 nV/√Hz at 1 MHz |
| ICMR | 0.23–1.43 V |
| Output swing (inverting G = −1, 100 kΩ) | 0.007–1.74 V |
| Slew rate (rise / fall) | 16.4 / 11.6 V/µs |
| Settling to 1 % | 51 ns |
| Short-circuit current (source / sink) | 1.16 / 0.154 mA |

### 3.2 Worst case over all corners
The corners cover:
- 5 MOS corners × −40/27/85/125 °C × 1.62/1.8/1.98 V;
- 19 PDK resistor/cap corners;
- 64 combined adverse cases: R9/R5 ±30 % × ss/ff/sf/fs × T/V extremes.

| Metric | Worst value | Condition |
|---|---|---|
| A0 | 57.2 dB | sf, R9 −29 %, R5 −30 %, −40 °C, 1.62 V |
| GBW | 12.0 MHz | ss_hh, 125 °C, 1.62 V |
| PM (core, 5 pF) | 60.3° | sf_ll, −40 °C, 1.98 V |
| GM | 18.9 dB | — |
| IDD | 112–407 µA | — |
| ICMR | 0.351–1.017 V | 1.62 V corners |
| Output swing (100 kΩ) | 0.045–1.434 V | — |
| Slew rate (rise / fall) | 8.9 / 6.5 V/µs | — |
| CMRR / PSRR+ / PSRR− | 48.7 / 54.8 / 47.7 dB | — |
| Short-circuit current (source / sink) | 0.41–2.07 mA / ≥ 0.12 mA | — |

Every signal-path transistor stays saturated in every evaluated condition. There were no startup failures.

### 3.3 Statistical (Monte Carlo, N = 1000, tt_mm)

| Netlist | Vos mean | Vos σ (95 % CI) | P0.13–P99.87 |
|---|---|---|---|
| pre-layout | −0.14 mV | 4.57 mV (4.38–4.78) | −13.4 … +14.1 mV |
| post-layout | −0.22 mV | 4.45 mV (4.27–4.66) | −13.5 … +11.1 mV |

- The difference is not significant (variance-ratio p ≈ 0.40). The earlier N = 200 gap (4.84 vs 4.13 mV) was sampling noise.
- IDD is 197.6 ± 19.1 µA.

## 4. Safe operating envelope through the Tiny Tapeout analog path
- **Path models:**
  - **core-only:** no path.
  - **switch:** the official `tt_asw_3v3` extracted from layout. Ron is 36–72 Ω and C is 0.32 pF.
  - **full path:** the switch plus extra series R and shunt C. These are sized so the **total** path is R_t/C_t, with the switch's 72 Ω and 0.32 pF subtracted, so nothing is double-counted.
- **Cross-check:** the full wrapper extraction reproduces the core + path model to within 0.2° PM.

Phase margin of a unity-gain follower (tt, 27 °C; PVT worst in brackets):

| External CL | core-only | switch only | 250 Ω / 2 pF | 500 Ω / 5 pF (spec bound) |
|---|---|---|---|---|
| 0.5 pF | 80.7° | 79.1° (79.1°) | 69.5° | 53.3° (52.8°) |
| 2 pF | 74.3° | 72.4° (72.2°) | 63.0° | 48.8° (48.3°) |
| 5 pF | 63.6° | 61.6° (61.2°) | 53.3° | 42.2° (41.8°) |
| 10 pF | 51.8° | 50.0° (49.5°) | 43.4° | 35.4° (35.0°) |
| 20 pF | 39.7° | 38.3° (37.8°) | 33.6° | 28.2° (27.8°) |

- **At the spec bound** the 100 mV-step overshoot is 24–43 % and closed-loop peaking is 3.0–6.9 dB. Full tables: `plots/tables2.md`; plots: `plots/envelope_vs_load.png`, `plots/envelope_pm_map.png`.
- **Source impedance:**
  - Rs ≤ 1 kΩ is benign.
  - Rs = 10 kΩ removes the peaking but limits the closed-loop bandwidth to about 3.8 MHz at the spec-bound path.
  - Rs = 100 kΩ limits it to about 0.3 MHz.

## 5. Recommended external operating range (fabricated part)

| Parameter | Recommended range | Basis |
|---|---|---|
| Supply VDPWR | 1.62–1.98 V (1.8 V nominal) | PVT sweep |
| Temperature | −40 to 125 °C (simulated) | PVT sweep |
| Input common-mode | **0.40–1.00 V** over all corners; 0.25–1.40 V at 1.8 V / 27 °C | transient ICMR worst 0.351–1.017 V |
| Output swing | **0.10–1.40 V** with ≥ 10 kΩ total load; near-rail (0.05–1.70 V) only with ≥ 100 kΩ and at nominal conditions | inverting G = −1 tests; 10 kΩ nominal 0.054–1.714 V |
| Output current | source ≤ 0.3 mA, **sink ≤ 0.1 mA** continuous (class-A sink; worst Isc_snk 0.12 mA) | short-circuit current over PVT |
| Load capacitance, unity gain | **≤ 2 pF external** for PM ≥ 45° at the worst-case path (500 Ω / 5 pF); ≤ 5 pF if the real path is ≤ 250 Ω / 2 pF; > 10 pF (scope probe) only with a gain ≥ 2 configuration or a series isolation resistor | envelope §4 |
| Source impedance | ≤ 1 kΩ for full bandwidth; ≤ 10 kΩ acceptable at reduced bandwidth | Rs sweep |
| Expected bandwidth | GBW 12–22 MHz (corners); unity-gain closed-loop −3 dB 16–23 MHz through the path; slew ≥ 6.5 V/µs | corners and envelope |
| Expected offset | |Vos| < 14 mV (3σ) random + < 0.25 mV systematic | Monte Carlo N = 1000 + corners |

## 6. Startup and the second DC operating point
- One open-loop DC sweep entered at its extreme converged to a high-current DC solution (IDD ≈ 2.5 mA, output pinned low).
- **Is it a real state? No.**
  - `.nodeset` forcing finds **0** high-current DC equilibria in 44 attempts (11 conditions × 2 netlists × 2 configurations).
  - **712** transients started from forced states (net4 from 0 V to VDD; net6, net7 and out at each rail) all returned to the normal bias within 30 µs. Peak transient IDD was 6.1 mA, briefly.
  - **242** supply-sequence runs all end at the normal bias:
    - ramps from 1 ns to 10 ms;
    - 5 full power cycles;
    - 5 fast 1 ns-edge cycles;
    - brown-outs to 0.3/0.6/0.9/1.2 V;
    - PVT extremes and R9/R5 ±30 %, in both schematic and layout.
  - **Conclusion:** the state is dynamically unstable, a numerical DC artefact, and no tested condition makes it persistent. Startup is verified for every condition evaluated (plot: `plots/startup.png`).
- **Methodology consequence:** DC-sweep ICMR/swing values can follow a non-physical branch. All reported ICMR and swing values come from physical transient ramps; DC-sweep values are kept, labelled as superseded.

## 7. Remaining blockers and risks

**Mandatory (Tiny Tapeout)** — none of these needs a geometry change:
1. Set `info.yaml` → `author` (and optionally `discord`).
2. Create the GitHub repository from `tt_submission/`, let the `gds`/`precheck`/`viewer` workflows (`@ttsky26d`) run, and confirm they pass in CI (nix Magic).
3. Confirm the target shuttle (ttsky26d), purchase the 1x2 tile and 3 analog pins, and submit. These are your actions; none has been taken.
4. Top-module name uniqueness is confirmed by Tiny Tapeout at submission.

**Recommended (analog performance; not compliance)**, all without changing production geometry unless you approve otherwise:
1. **Board design:** keep the unity-gain load ≤ 2 pF, or use gain ≥ 2 / a series isolation resistor when probing. The real pad path is between "switch only" and the spec bound and is unknown, so it is the dominant stability risk.
2. **R9 / R5 (non-standard generic widths):** silicon spread is not characterized. Simulation within ±30 % is robust (IDD 112–407 µA, PM ≥ 60.8°), but expect bias-dependent GBW/slew spread. Measure IDD first on silicon.
3. **Offset:** σ ≈ 4.5 mV random. Common-centroid/dummy changes would not materially reduce it (gradient effect ≤ 10 µV); only larger input devices would, which is a schematic change.
4. **Power routing:** wider rails and a second stack were evaluated in scratch. They change offset by about 9 µV and everything else by < 0.5 %. Not recommended; not applied.
