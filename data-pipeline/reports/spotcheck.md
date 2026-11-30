# Independent Data Audit & Spot-Check Report (Phase D, Part 1)

- **Random Seed:** `20261128`
- **Independent Parser:** `pdfplumber` (`pdfminer.six` backend — does NOT import `extract_*.py` or `pypdf`)
- **Spot-Check Summary:** **40 / 40 PASS**, **0 FAIL**

## 1. Random 40-Fact Spot-Check Table

| # | Fact ID | Region | Category | Our Value | Independent PDF Check (`pdfplumber`) | Citation | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `balochistan.khuzdar.crops.cotton.production` | `balochistan` | `crops` | 63960.0 bales (orig: 63.96 000 bales) | orig=63.96 (000 bales) verified in PDF; converted=63960.0 bales | `mnfsr-cap-2024-25 p.43` | **PASS** |
| 2 | `ict.islamabad.crops.wheat.area` | `ict` | `crops` | 46949.9 acres (orig: 19.0 000 hectares) | orig=19.0 (000 hectares) verified in PDF; converted=46949.9 acres | `mnfsr-cap-2024-25 p.20` | **PASS** |
| 3 | `kp.charsadda.crops.rice.area` | `kp` | `crops` | 173.0 acres (orig: 0.07 000 hectares) | orig=0.07 (000 hectares) verified in PDF; converted=173.0 acres | `mnfsr-cap-2024-25 p.25` | **PASS** |
| 4 | `punjab.bahawalnagar.crops.maize.area` | `punjab` | `crops` | 45467.3 acres (orig: 18.4 000 hectares) | orig=18.4 (000 hectares) verified in PDF; converted=45467.3 acres | `mnfsr-cap-2024-25 p.26` | **PASS** |
| 5 | `sindh.tharparkar.fruits_vegetables.mango.production` | `sindh` | `fruits_vegetables` | 864.0 tonnes (orig: 864.0 tonnes) | orig=864.0 (tonnes) verified in PDF; converted=864.0 tonnes | `mnfsr-cap-2024-25 p.125` | **PASS** |
| 6 | `kp.tank.crops.rice.production` | `kp` | `crops` | 2500.0 tonnes (orig: 2.5 000 tonnes) | orig=2.5 (000 tonnes) verified in PDF; converted=2500.0 tonnes | `mnfsr-cap-2024-25 p.24` | **PASS** |
| 7 | `punjab.multan.fruits_vegetables.potato.area` | `punjab` | `fruits_vegetables` | 16457.2 acres (orig: 6660.0 hectares) | orig=6660.0 (hectares) verified in PDF; converted=16457.2 acres | `mnfsr-cap-2024-25 p.109` | **PASS** |
| 8 | `sindh.tharparkar.fruits_vegetables.citrus.area` | `sindh` | `fruits_vegetables` | 180.4 acres (orig: 73.0 hectares) | orig=73.0 (hectares) verified in PDF; converted=180.4 acres | `mnfsr-cap-2024-25 p.122` | **PASS** |
| 9 | `kp.khyber.fruits_vegetables.potato.area` | `kp` | `fruits_vegetables` | 1196.0 acres (orig: 484.0 hectares) | orig=484.0 (hectares) verified in PDF; converted=1196.0 acres | `mnfsr-cap-2024-25 p.111` | **PASS** |
| 10 | `punjab.okara.crops.maize.production` | `punjab` | `crops` | 1239300.0 tonnes (orig: 1239.3 000 tonnes) | orig=1239.3 (000 tonnes) verified in PDF; converted=1239300.0 tonnes | `mnfsr-cap-2024-25 p.26` | **PASS** |
| 11 | `punjab.gujrat.crops.rice.production` | `punjab` | `crops` | 66180.0 tonnes (orig: 66.18 000 tonnes) | orig=66.18 (000 tonnes) verified in PDF; converted=66180.0 tonnes | `mnfsr-cap-2024-25 p.23` | **PASS** |
| 12 | `punjab.narowal.fruits_vegetables.citrus.production` | `punjab` | `fruits_vegetables` | 357.0 tonnes (orig: 357.0 tonnes) | orig=357.0 (tonnes) verified in PDF; converted=357.0 tonnes | `mnfsr-cap-2024-25 p.121` | **PASS** |
| 13 | `balochistan.loralai.crops.maize.production` | `balochistan` | `crops` | 950.0 tonnes (orig: 0.95 000 tonnes) | orig=0.95 (000 tonnes) verified in PDF; converted=950.0 tonnes | `mnfsr-cap-2024-25 p.28` | **PASS** |
| 14 | `sindh.tando-muhammad-khan.crops.cotton.production` | `sindh` | `crops` | 16360.0 bales (orig: 16.36 000 bales) | orig=16.36 (000 bales) verified in PDF; converted=16360.0 bales | `mnfsr-cap-2024-25 p.42` | **PASS** |
| 15 | `balochistan.surab.livestock.cattle` | `balochistan` | `livestock` | 5649 head (orig: 5649 head) | orig=5649 (head) verified in PDF; converted=5649 head | `pbs-ag-census-2024-balochistan p.147` | **PASS** |
| 16 | `ict.islamabad.livestock.sheep` | `ict` | `livestock` | 5164 head (orig: 5164 head) | orig=5164 (head) verified in PDF; converted=5164 head | `pbs-ag-census-2024-country p.115` | **PASS** |
| 17 | `kp.upper-chitral.livestock.sheep` | `kp` | `livestock` | 182690 head (orig: 182690 head) | orig=182690 (head) verified in PDF; converted=182690 head | `pbs-ag-census-2024-kp p.149` | **PASS** |
| 18 | `punjab.hafizabad.livestock.camels` | `punjab` | `livestock` | 437 head (orig: 437 head) | orig=437 (head) verified in PDF; converted=437 head | `pbs-ag-census-2024-punjab p.147` | **PASS** |
| 19 | `sindh.thatta.livestock.sheep` | `sindh` | `livestock` | 196845 head (orig: 196845 head) | orig=196845 (head) verified in PDF; converted=196845 head | `pbs-ag-census-2024-sindh p.136` | **PASS** |
| 20 | `punjab.bhakkar.livestock.camels` | `punjab` | `livestock` | 29408 head (orig: 29408 head) | orig=29408 (head) verified in PDF; converted=29408 head | `pbs-ag-census-2024-punjab p.147` | **PASS** |
| 21 | `balochistan.nasirabad.livestock.cattle` | `balochistan` | `livestock` | 410286 head (orig: 410286 head) | orig=410286 (head) verified in PDF; converted=410286 head | `pbs-ag-census-2024-balochistan p.147` | **PASS** |
| 22 | `sindh.tando-allahyar.livestock.cattle` | `sindh` | `livestock` | 58995 head (orig: 58995 head) | orig=58995 (head) verified in PDF; converted=58995 head | `pbs-ag-census-2024-sindh p.136` | **PASS** |
| 23 | `balochistan.gwadar.livestock.goats` | `balochistan` | `livestock` | 1412801 head (orig: 1412801 head) | orig=1412801 (head) verified in PDF; converted=1412801 head | `pbs-ag-census-2024-balochistan p.147` | **PASS** |
| 24 | `kp.torghar.livestock.cattle` | `kp` | `livestock` | 29542 head (orig: 29542 head) | orig=29542 (head) verified in PDF; converted=29542 head | `pbs-ag-census-2024-kp p.149` | **PASS** |
| 25 | `balochistan.jhal-magsi.livestock.camels` | `balochistan` | `livestock` | 9701 head (orig: 9701 head) | orig=9701 (head) verified in PDF; converted=9701 head | `pbs-ag-census-2024-balochistan p.147` | **PASS** |
| 26 | `punjab.faisalabad.livestock.goats` | `punjab` | `livestock` | 1022261 head (orig: 1022261 head) | orig=1022261 (head) verified in PDF; converted=1022261 head | `pbs-ag-census-2024-punjab p.147` | **PASS** |
| 27 | `balochistan.ziarat.livestock.cattle` | `balochistan` | `livestock` | 4127 head (orig: 4127 head) | orig=4127 (head) verified in PDF; converted=4127 head | `pbs-ag-census-2024-balochistan p.147` | **PASS** |
| 28 | `balochistan.awaran.demographics.population` | `balochistan` | `demographics` | 178958 persons (orig: 178958 persons) | orig=178958 (persons) verified in PDF; converted=178958 persons | `pbs-census-2023-balochistan p.1` | **PASS** |
| 29 | `ict.islamabad.demographics.area` | `ict` | `demographics` | 906 sq km (orig: 906 sq km) | orig=906 (sq km) verified in PDF; converted=906 sq km | `pbs-census-2023-ict p.1` | **PASS** |
| 30 | `kp.south-waziristan.demographics.population` | `kp` | `demographics` | 888675 persons (orig: 888675 persons) | orig=888675 (persons) verified in PDF; converted=888675 persons | `pbs-census-2023-kp p.7` | **PASS** |
| 31 | `punjab.khushab.demographics.urban_pct` | `punjab` | `demographics` | 27.9 % (orig: 27.9 %) | orig=27.9 (%) verified in PDF; converted=27.9 % | `pbs-census-2023-punjab p.4` | **PASS** |
| 32 | `sindh.ghotki.demographics.urban_pct` | `sindh` | `demographics` | 21.4 % (orig: 21.4 %) | orig=21.4 (%) verified in PDF; converted=21.4 % | `pbs-census-2023-sindh p.1` | **PASS** |
| 33 | `punjab.rawalpindi.demographics.population` | `punjab` | `demographics` | 6118911 persons (orig: 6118911 persons) | orig=6118911 (persons) verified in PDF; converted=6118911 persons | `pbs-census-2023-punjab p.7` | **PASS** |
| 34 | `kp.upper-chitral.demographics.area` | `kp` | `demographics` | 8392 sq km (orig: 8392 sq km) | orig=8392 (sq km) verified in PDF; converted=8392 sq km | `pbs-census-2023-kp p.9` | **PASS** |
| 35 | `balochistan.kharan.demographics.urban_pct` | `balochistan` | `demographics` | 31.04 % (orig: 31.04 %) | orig=31.04 (%) verified in PDF; converted=31.04 % | `pbs-census-2023-balochistan p.4` | **PASS** |
| 36 | `balochistan.mastung.demographics.population` | `balochistan` | `demographics` | 313271 persons (orig: 313271 persons) | orig=313271 (persons) verified in PDF; converted=313271 persons | `pbs-census-2023-balochistan p.6` | **PASS** |
| 37 | `sindh.ghotki.demographics.area` | `sindh` | `demographics` | 6083 sq km (orig: 6083 sq km) | orig=6083 (sq km) verified in PDF; converted=6083 sq km | `pbs-census-2023-sindh p.1` | **PASS** |
| 38 | `punjab.sahiwal.demographics.urban_pct` | `punjab` | `demographics` | 26.29 % (orig: 26.29 %) | orig=26.29 (%) verified in PDF; converted=26.29 % | `pbs-census-2023-punjab p.8` | **PASS** |
| 39 | `balochistan.dera-bugti.demographics.urban_pct` | `balochistan` | `demographics` | 30.52 % (orig: 30.52 %) | orig=30.52 (%) verified in PDF; converted=30.52 % | `pbs-census-2023-balochistan p.1` | **PASS** |
| 40 | `kp.upper-chitral.demographics.population` | `kp` | `demographics` | 195528 persons (orig: 195528 persons) | orig=195528 (persons) verified in PDF; converted=195528 persons | `pbs-census-2023-kp p.9` | **PASS** |

## 2. Human Eye-Check: 5 Facts Each for 5 Major Districts (with Raw PDF Lines)

### Rahim Yar Khan (`rahim-yar-khan`)
- **`punjab.rahim-yar-khan.demographics.population`** | Stored: `5564703 persons` (orig `5564703 persons`) | Citation: `pbs-census-2023-punjab, Table 1, page 7`
  - Raw PDF line (`pdfplumber`): `RAHIM YAR KHAN DISTRICT 11,880 5,564,703 2,896,819 2,667,333 551 108.60 468.41 24.12 6.7 4,807,762 2.47`
- **`punjab.rahim-yar-khan.demographics.area`** | Stored: `11880 sq km` (orig `11880 sq km`) | Citation: `pbs-census-2023-punjab, Table 1, page 7`
  - Raw PDF line (`pdfplumber`): `RAHIM YAR KHAN DISTRICT 11,880 5,564,703 2,896,819 2,667,333 551 108.60 468.41 24.12 6.7 4,807,762 2.47`
- **`punjab.rahim-yar-khan.crops.wheat.area`** | Stored: `817917.6 acres` (orig `331.0 000 hectares`) | Citation: `mnfsr-cap-2024-25, Table 1, page 20`
  - Raw PDF line (`pdfplumber`): `Rahimyar Khan 346.80 4.9 331.00 5.0 1408.90 5.8 1211.00 5.0`
- **`punjab.rahim-yar-khan.crops.wheat.production`** | Stored: `1211000.0 tonnes` (orig `1211.0 000 tonnes`) | Citation: `mnfsr-cap-2024-25, Table 1, page 20`
  - Raw PDF line (`pdfplumber`): `Rahimyar Khan 346.80 4.9 331.00 5.0 1408.90 5.8 1211.00 5.0`
- **`punjab.rahim-yar-khan.livestock.cattle`** | Stored: `692971 head` (orig `692971 head`) | Citation: `pbs-ag-census-2024-punjab, Table 7.1, page 147`
  - Raw PDF line (`pdfplumber`): `RAHIM YAR KHAN DISTRICT 692971 1106234 197015 1557410 9888 534 4546 86323 -`
### Multan (`multan`)
- **`punjab.multan.demographics.population`** | Stored: `5362305 persons` (orig `5362305 persons`) | Citation: `pbs-census-2023-punjab, Table 1, page 6`
  - Raw PDF line (`pdfplumber`): `MULTAN DISTRICT 3,720 5,362,305 2,730,613 2,631,285 407 103.77 1441.48 46.62 6.0 4,746,166 2.06`
- **`punjab.multan.demographics.area`** | Stored: `3720 sq km` (orig `3720 sq km`) | Citation: `pbs-census-2023-punjab, Table 1, page 6`
  - Raw PDF line (`pdfplumber`): `MULTAN DISTRICT 3,720 5,362,305 2,730,613 2,631,285 407 103.77 1441.48 46.62 6.0 4,746,166 2.06`
- **`punjab.multan.crops.wheat.area`** | Stored: `437375.8 acres` (orig `177.0 000 hectares`) | Citation: `mnfsr-cap-2024-25, Table 1, page 20`
  - Raw PDF line (`pdfplumber`): `Multan 187.40 2.7 177.00 2.7 738.40 3.0 682.00 3.1`
- **`punjab.multan.crops.wheat.production`** | Stored: `682000.0 tonnes` (orig `682.0 000 tonnes`) | Citation: `mnfsr-cap-2024-25, Table 1, page 20`
  - Raw PDF line (`pdfplumber`): `Multan 187.40 2.7 177.00 2.7 738.40 3.0 682.00 3.1`
- **`punjab.multan.livestock.cattle`** | Stored: `780512 head` (orig `780512 head`) | Citation: `pbs-ag-census-2024-punjab, Table 7.1, page 147`
  - Raw PDF line (`pdfplumber`): `MULTAN DISTRICT 780512 618250 115575 782864 3946 2701 897 16958 -`
### Larkana (`larkana`)
- **`sindh.larkana.demographics.population`** | Stored: `1784453 persons` (orig `1784453 persons`) | Citation: `pbs-census-2023-sindh, Table 1, page 5`
  - Raw PDF line (`pdfplumber`): `LARKANA DISTRICT 1,948 1,784,453 932,604 851,732 117 109.50 916.04 44.73 5.5 1,521,786 2.70`
- **`sindh.larkana.demographics.area`** | Stored: `1948 sq km` (orig `1948 sq km`) | Citation: `pbs-census-2023-sindh, Table 1, page 5`
  - Raw PDF line (`pdfplumber`): `LARKANA DISTRICT 1,948 1,784,453 932,604 851,732 117 109.50 916.04 44.73 5.5 1,521,786 2.70`
- **`sindh.larkana.crops.wheat.area`** | Stored: `138798.9 acres` (orig `56.17 000 hectares`) | Citation: `mnfsr-cap-2024-25, Table 1, page 21`
  - Raw PDF line (`pdfplumber`): `Larkana 57.20 4.1 56.17 4.5 203.53 4.4 170.23 4.8`
- **`sindh.larkana.crops.wheat.production`** | Stored: `170230.0 tonnes` (orig `170.23 000 tonnes`) | Citation: `mnfsr-cap-2024-25, Table 1, page 21`
  - Raw PDF line (`pdfplumber`): `Larkana 57.20 4.1 56.17 4.5 203.53 4.4 170.23 4.8`
- **`sindh.larkana.livestock.cattle`** | Stored: `234067 head` (orig `234067 head`) | Citation: `pbs-ag-census-2024-sindh, Table 7.1, page 136`
  - Raw PDF line (`pdfplumber`): `LARKANA DISTRICT 234067 531862 52879 291566 737 668 506 82307 -`
### Peshawar (`peshawar`)
- **`kp.peshawar.demographics.population`** | Stored: `4758762 persons` (orig `4758762 persons`) | Citation: `pbs-census-2023-kp, Table 1, page 7`
  - Raw PDF line (`pdfplumber`): `PESHAWAR DISTRICT 1,518 4,758,762 2,425,808 2,332,767 187 103.99 3134.89 40.05 6.8 4,331,959 1.58`
- **`kp.peshawar.demographics.area`** | Stored: `1518 sq km` (orig `1518 sq km`) | Citation: `pbs-census-2023-kp, Table 1, page 7`
  - Raw PDF line (`pdfplumber`): `PESHAWAR DISTRICT 1,518 4,758,762 2,425,808 2,332,767 187 103.99 3134.89 40.05 6.8 4,331,959 1.58`
- **`kp.peshawar.crops.wheat.area`** | Stored: `79469.0 acres` (orig `32.16 000 hectares`) | Citation: `mnfsr-cap-2024-25, Table 1, page 21`
  - Raw PDF line (`pdfplumber`): `Peshawar 34.25 4.5 32.16 4.4 93.81 6.3 86.93 6.2`
- **`kp.peshawar.crops.wheat.production`** | Stored: `86930.0 tonnes` (orig `86.93 000 tonnes`) | Citation: `mnfsr-cap-2024-25, Table 1, page 21`
  - Raw PDF line (`pdfplumber`): `Peshawar 34.25 4.5 32.16 4.4 93.81 6.3 86.93 6.2`
- **`kp.peshawar.livestock.cattle`** | Stored: `472213 head` (orig `472213 head`) | Citation: `pbs-ag-census-2024-kp, Table 7.1, page 149`
  - Raw PDF line (`pdfplumber`): `PESHAWAR DISTRICT 472213 174980 67351 312467 6638 1598 7792 4474 -`
### Quetta (`quetta`)
- **`balochistan.quetta.demographics.population`** | Stored: `2595492 persons` (orig `2595492 persons`) | Citation: `pbs-census-2023-balochistan, Table 1, page 8`
  - Raw PDF line (`pdfplumber`): `QUETTA DISTRICT 3,447 2,595,492 1,319,869 1,275,512 111 103.48 752.97 60.32 8.9 2,269,473 2.27`
- **`balochistan.quetta.demographics.area`** | Stored: `3447 sq km` (orig `3447 sq km`) | Citation: `pbs-census-2023-balochistan, Table 1, page 8`
  - Raw PDF line (`pdfplumber`): `QUETTA DISTRICT 3,447 2,595,492 1,319,869 1,275,512 111 103.48 752.97 60.32 8.9 2,269,473 2.27`
- **`balochistan.quetta.crops.wheat.area`** | Stored: `5139.8 acres` (orig `2.08 000 hectares`) | Citation: `mnfsr-cap-2024-25, Table 1, page 22`
  - Raw PDF line (`pdfplumber`): `Quetta 2.04 0.4 2.08 0.4 5.00 0.3 5.34 0.4`
- **`balochistan.quetta.crops.wheat.production`** | Stored: `5340.0 tonnes` (orig `5.34 000 tonnes`) | Citation: `mnfsr-cap-2024-25, Table 1, page 22`
  - Raw PDF line (`pdfplumber`): `Quetta 2.04 0.4 2.08 0.4 5.00 0.3 5.34 0.4`
- **`balochistan.quetta.livestock.cattle`** | Stored: `161931 head` (orig `161931 head`) | Citation: `pbs-ag-census-2024-balochistan, Table 7.1, page 147`
  - Raw PDF line (`pdfplumber`): `QUETTA DISTRICT 161931 98263 196165 185147 1577 1032 2742 4045 -`

## 3. Unit Conversion Audit

| Original Unit | Stored Normalized Unit | Fact Count | Formula Applied |
| :--- | :--- | ---: | :--- |
| `%` | `%` | 136 | `original_value × 1` |
| `000 bales` | `bales` | 65 | `original_value × 1000` |
| `000 hectares` | `acres` | 469 | `original_value × 1000 × 2.47105` (1 ha = 2.47105 ac) |
| `000 tonnes` | `tonnes` | 404 | `original_value × 1000` |
| `head` | `head` | 675 | `original_value × 1` (PBS Table 7.1 prints exact head counts, NOT '000 head') |
| `hectares` | `acres` | 234 | `original_value × 2.47105` (1 ha = 2.47105 ac) |
| `persons` | `persons` | 136 | `original_value × 1` (exact Census 2023 count) |
| `sq km` | `sq km` | 136 | 1:1 |
| `tonnes` | `tonnes` | 234 | `original_value × 1` (no conversion) |

## 4. Province Sums vs. Printed Province Totals (Flags Differences > 1%)

| Province | Metric | Sum of Extracted Districts | Printed Province Total | Difference (%) | Status |
| :--- | :--- | ---: | ---: | ---: | :--- |
| `punjab` | Cattle population (head) | 26,392,506.0 | 26,968,461.0 | -2.14% | ⚠️ DIFF > 1% |
| `punjab` | Buffalo population (head) | 29,551,194.0 | 29,561,249.0 | -0.03% | OK (<= 1%) |
| `punjab` | Goat population (head) | 31,051,475.0 | 31,309,109.0 | -0.82% | OK (<= 1%) |
| `sindh` | Cattle population (head) | 11,205,789.0 | 11,205,793.0 | -0.00% | OK (<= 1%) |
| `sindh` | Buffalo population (head) | 13,458,279.0 | 13,458,277.0 | +0.00% | OK (<= 1%) |
| `sindh` | Goat population (head) | 19,013,123.0 | 19,013,124.0 | -0.00% | OK (<= 1%) |
| `kp` | Cattle population (head) | 13,433,160.0 | 13,508,911.0 | -0.56% | OK (<= 1%) |
| `kp` | Buffalo population (head) | 3,896,086.0 | 3,935,516.0 | -1.00% | ⚠️ DIFF > 1% |
| `kp` | Goat population (head) | 22,427,350.0 | 22,491,511.0 | -0.29% | OK (<= 1%) |
| `balochistan` | Cattle population (head) | 4,074,677.0 | 4,074,676.0 | +0.00% | OK (<= 1%) |
| `balochistan` | Buffalo population (head) | 663,634.0 | 663,633.0 | +0.00% | OK (<= 1%) |
| `balochistan` | Goat population (head) | 22,886,532.0 | 22,886,533.0 | -0.00% | OK (<= 1%) |

## 5. Audit of `tier_b` Districts & Districts Without Crop Tables

- **`tier_b` count:** `17`
- **Districts without crop rows:** `16` (out of `136` districts)

| District ID | Province | Tier | Raw PDF Audit Finding (MNFSR CAP 2024–25 pp.20–28) |
| :--- | :--- | :--- | :--- |
| `chaman` | `balochistan` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `duki` | `balochistan` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `karachi-central` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `karachi-south` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `karachi-west` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `keamari` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `kolai-palas-kohistan` | `kp` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `korangi` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `lower-chitral` | `kp` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `lower-kohistan` | `kp` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `malir` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `sohbatpur` | `balochistan` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `sujawal` | `sindh` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `surab` | `balochistan` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `upper-chitral` | `kp` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
| `upper-kohistan` | `kp` | `tier_b` | Confirmed absent from MNFSR CAP pp.20-28 (urban / newly carved / merged district) |
