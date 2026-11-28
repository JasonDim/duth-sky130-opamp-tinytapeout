import json, sys
ROWS = [("Supply current", "idd_A", 1e6, "µA"), ("Power", "power_W", 1e6, "µW"), ("Systematic offset", "vos_V", 1e6, "µV"),
        ("Open-loop gain A0", "A0_dB", 1, "dB"), ("−3 dB frequency", "f3dB_Hz", 1e-3, "kHz"), ("UGF", "UGF_Hz", 1e-6, "MHz"),
        ("GBW (A0·f−3dB)", "GBW_Hz", 1e-6, "MHz"), ("Phase margin", "PM_deg", 1, "°"), ("Gain margin", "GM_dB", 1, "dB"),
        ("CMRR (1 Hz)", "CMRR_dB", 1, "dB"), ("PSRR+ (1 Hz)", "PSRRp_dB", 1, "dB"), ("PSRR− (1 Hz)", "PSRRn_dB", 1, "dB"),
        ("Input noise @1 kHz", "noise_1k_V_rtHz", 1e9, "nV/√Hz"), ("Input noise @100 kHz", "noise_100k_V_rtHz", 1e9, "nV/√Hz"),
        ("Input noise @1 MHz", "noise_1M_V_rtHz", 1e9, "nV/√Hz"), ("Input noise 1 Hz–100 MHz", "noise_int_Vrms", 1e6, "µVrms"),
        ("ICMR low", "ICMR_lo_V", 1, "V"), ("ICMR high", "ICMR_hi_V", 1, "V"), ("Output swing low", "swing_lo_V", 1, "V"),
        ("Output swing high", "swing_hi_V", 1, "V"), ("Slew rate rise", "SR_rise_V_us", 1, "V/µs"), ("Slew rate fall", "SR_fall_V_us", 1, "V/µs"),
        ("Settling 1 % (100 mV)", "settle_1pct_ns", 1, "ns"), ("Settling 0.1 %", "settle_0p1pct_ns", 1, "ns"), ("Overshoot (100 mV)", "overshoot_pct", 1, "%"),
        ("Closed-loop peaking (follower)", "CL_peak_dB", 1, "dB"), ("Closed-loop −3 dB BW", "CL_bw_Hz", 1e-6, "MHz"),
        ("Startup 100 ns ramp: IDD end", "su100n_idd_end_A", 1e6, "µA"), ("Startup 10 µs ramp: IDD end", "su10u_idd_end_A", 1e6, "µA"),
        ("Startup 1 ms ramp: IDD end", "su1m_idd_end_A", 1e6, "µA"), ("Startup 100 ns: t(IDD 90 %)", "su100n_t90_s", 1e9, "ns")]


def fmt(v, s):
    return "n/a" if not isinstance(v, (int, float)) else f"{v*s:.4g}"


def table(res, tags, names):
    out = "| Metric | " + " | ".join(names) + " | unit |\n|---|" + "---|" * len(names) + "---|\n"
    for n, k, s, u in ROWS:
        out += f"| {n} | " + " | ".join(fmt(res[t].get(k), s) for t in tags) + f" | {u} |\n"
    return out


if __name__ == "__main__":
    r = json.load(open(sys.argv[1]))
    tags = list(r)
    print(table(r, tags, [t.split("_tt")[0] + ("+" + r[t]["cond"].get("path", "") if r[t]["cond"].get("path", "none") != "none" else "") for t in tags]))
