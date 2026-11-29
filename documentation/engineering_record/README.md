# Engineering record (historical, dated 2026-11-24/25)

These are the working documents written during the project, copied unchanged. They describe the project's history:
- the rev2 wrapper, which **failed** the official precheck analog-pin check because the unused ua[3..7] were tied to VGND, and the approved fix (rev3);
- results later superseded: local-PDK simulations, DC-sweep ICMR/swing, slew from an out-of-range step, Monte Carlo with N = 200.

The current, authoritative statements are in:
- `../TECHNICAL_REPORT.md` / `.pdf`;
- the rev3 / "final phase" sections of these files;
- `../../FINAL_SUBMISSION_CHECKLIST.md`.

Absolute paths (`/foss/designs/opamp_research/...`) refer to the original project folder.

**Publication note (2026-11-29):** two internal working notes (a project handover note and a local audit note) are not part of the public repository. They are kept in the original project records and in the git history (commit `rev3-fallback`).
