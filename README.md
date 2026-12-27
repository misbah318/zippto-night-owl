# Zippto Night Owl

Is 10-minute grocery delivery from midnight to 4 AM worth it?

**Live dashboard:** https://zippto-night-owl-m.streamlit.app  
**Documents:** [Report](REPORT.md) · [CFO memo](CFO_MEMO.md)

## Decision
Stop free night delivery. Close night service in Hyderabad and Gurugram. Test Bengaluru and Mumbai for 6 more weeks and keep them only if night margin turns positive.

## Key findings (since 28 September 2026)
| Measure | Night | Day |
|---|---|---|
| Margin per order | −₹21.52 | ₹97.17 |
| Average order value | ₹475 | ₹575 |
| On-time delivery | 80.3% | 66.6% |
| Refund rate | 2.72% | 1.81% |

| City | Night margin per order |
|---|---|
| Bengaluru | −₹1.77 |
| Mumbai | −₹9.41 |
| Gurugram | −₹50.66 |
| Hyderabad | −₹52.14 |

- Free delivery raised night orders per assigned user by 14.85%, but night margin per user before store cost fell 31%.
- The weekly lift faded from 36.6% in week 1 to about 0% in week 8.

## Dashboard

### Overview
<img width="1917" height="1023" alt="image" src="https://github.com/user-attachments/assets/7674fadc-f56d-4a9f-8988-5745bb1f07f0" />

Headline orders, GMV, order value, margin, repeat rate and on-time delivery, with filters on the left.

### Night vs day
<img width="1520" height="907" alt="image" src="https://github.com/user-attachments/assets/08a45bc2-cd0b-44e9-9f97-274b18c5c48e" />

Night orders lose money, while day orders are profitable.
Night delivery is more often on time, but its refund rate is higher.

### City comparison: Mumbai vs Gurugram
Same filters in both: week of 19 October, control group (no free delivery), 16–20 hour band.
The cards show 16–20 orders; Decision support shows night orders and ignores the hour band.

#### Mumbai
<img width="1917" height="1025" alt="Screenshot 2026-12-27 213343" src="https://github.com/user-attachments/assets/d03d36e6-a380-481a-980f-af30ce50667b" />

Night margin in this selection is ₹0.05 per order, which is only break-even.
Across all groups since launch, Mumbai loses ₹9.41 per night order.

#### Gurugram
<img width="1915" height="1078" alt="Screenshot 2026-12-27 205119" src="https://github.com/user-attachments/assets/dd9b8f78-c105-4d54-bc8a-42f8781870b0" />

Night margin in this selection is −₹39.04 per order, clearly worse than Mumbai.
Across all groups since launch, Gurugram loses ₹50.66 per night order.

### Free-delivery experiment
<img width="1911" height="1077" alt="image" src="https://github.com/user-attachments/assets/7773e7a7-a703-45bf-9339-05add5f52b9f" />

Free delivery increased night orders per user compared with the control group.
The weekly lift faded, which suggests a novelty effect.

## Data cleaning
- Converted 102,224 UTC timestamps to IST
- Removed 3,702 duplicate rows and 900 test orders
- Standardised city spellings
- Linked refund rows to their original orders

Result: 316,981 delivered orders.
## Running SQL Queries
sqlite3 :memory: <<'EOF'
.mode csv
.import data/orders.csv orders
.import data/customers.csv customers
.import data/stores.csv stores
.import data/experiment_assignment.csv experiment_assignment
.import data/cost_rider_by_hour.csv cost_rider_by_hour
.read sql/zippto_analysis.sql
EOF


## Method
Margin = 22% of (GMV − discount) + delivery fee − rider cost − packaging − night store cost.  
Store cost is charged per store per night. Refunds are not deducted from margin; the report shows the adjusted figures.

## Project files
| File | Purpose |
|---|---|
| `analysis.py` | Cleaning, 12 questions, unit economics, experiment |
| `app.py` | Streamlit dashboard |
| `make_report.py` | Builds the report |
| `data/` | Raw and cleaned data |
| `results/` | Output tables |

## Run locally
```bash
pip install -r requirements.txt
python analysis.py
python make_report.py
streamlit run app.py
```

Built with Python, pandas, SciPy and Streamlit, with AI help (see the AI judgment section in the report).
