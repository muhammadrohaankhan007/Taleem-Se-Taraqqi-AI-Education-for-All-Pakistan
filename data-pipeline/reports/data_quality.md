# Data Quality & Verification Report (Phase B)

*Generated: 2026-11-29 · Automated integrity errors: **0***

## Coverage Summary (All Pakistan)
- **District JSON files emitted:** 136
- **Province/Territory JSON files emitted:** 7
- **Total official district facts extracted:** 2,489
- **Total provincial aggregate facts extracted:** 30
- **Districts with verified 2024–25 Crops (MNFSR CAP):** 120 / 136
- **Districts with verified 2024–25 Livestock (PBS Ag Census):** 135 / 136

## Coverage by Tier
| Tier | Definition | District Count |
| :--- | :--- | ---: |
| `tier_a` | Verified Census 2023 + Crops 2024–25 + Livestock 2024–25 | 119 |
| `tier_b` | Verified Census 2023 + partial Crops or Livestock | 17 |
| `tier_c` | Verified Census 2023 only / provincial fallback | 0 |

## Districts per Province / Territory
| Province / Territory | Districts Extracted |
| :--- | ---: |
| `punjab` | 36 |
| `sindh` | 30 |
| `kp` | 35 |
| `balochistan` | 34 |
| `ict` | 1 |
| `gb` | 0 |
| `ajk` | 0 |

## Official Facts per Source
| Source ID | Facts Extracted |
| :--- | ---: |
| `mnfsr-cap-2024-25` | 1,406 |
| `pbs-ag-census-2024-balochistan` | 170 |
| `pbs-ag-census-2024-country` | 5 |
| `pbs-ag-census-2024-kp` | 170 |
| `pbs-ag-census-2024-punjab` | 180 |
| `pbs-ag-census-2024-sindh` | 150 |
| `pbs-census-2023-balochistan` | 102 |
| `pbs-census-2023-ict` | 3 |
| `pbs-census-2023-kp` | 105 |
| `pbs-census-2023-punjab` | 108 |
| `pbs-census-2023-sindh` | 90 |

## Known Coverage Gaps
- **Gilgit-Baltistan (GB) & Azad Jammu & Kashmir (AJK):** Not published in PBS Census 2023 Table 1 or PBS Ag Census 2024–25 Country Report; listed as `tier_c` with honest `Data pending` UI.
- **AMIS Daily Market Rates & SMEDA District Profiles:** Not extracted programmatically in this run; UI displays `Data pending` / `Ask your facilitator`.
