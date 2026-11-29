# Monte Carlo (tt_mm, N = 1000, paired seeds), full-wrapper R+C: rev3 vs rev4C

| revision | raw σ(Vos) | seeds in non-physical DC solution | corrected σ(Vos) | corrected mean | IDD mean / σ | |Vos| max |
|---|---|---|---|---|---|---|
| rev3 | 31.84 mV | 2 (495, 999) | **4.405 mV** | 0.009 mV | 198.31 / 19.80 µA | 13.99 mV |
| C | 22.77 mV | 1 (495) | **4.405 mV** | 0.009 mV | 198.31 / 19.80 µA | 13.99 mV |

Paired difference rev4C − rev3 over the 1000 seeds: max |ΔVos| = 3.013 µV, mean 0.0044 µV.

The 'raw' σ includes seeds whose unconditioned DC solve converged to the non-physical high-current solution (84 nodes below −0.1 V, down to −10.8 V).
For those seeds, the value used is the same seed after a physical power-up (VDD 0 → 1.8 V in 10 µs, `uic`, 60 µs). Seed 999 cross-check: rev4C's DC solve converged to the physical solution, 1.774918 mV, which equals both revisions' power-up result, 1.77492 mV.
