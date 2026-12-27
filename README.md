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
![Dashboard overview](screenshots/overview.png)
Headline orders, GMV, order value, margin, repeat rate and on-time delivery, with filters on the left.

### Night vs day
![Night vs day](screenshots/night-vs-day.png)
Night orders lose money, while day orders are profitable.
Night delivery is more often on time, but its refund rate is higher.

### City comparison: Mumbai vs Gurugram
Same filters in both: week of 19 October, control group (no free delivery), 16–20 hour band.
The cards show 16–20 orders; Decision support shows night orders and ignores the hour band.

#### Mumbai
![Mumbai dashboard](screenshots/mumbai.png)
Night margin in this selection is ₹0.05 per order, which is only break-even.
Across all groups since launch, Mumbai loses ₹9.41 per night order.

#### Gurugram
![Gurugram dashboard](screenshots/gurugram.png)
Night margin in this selection is −₹39.04 per order, clearly worse than Mumbai.
Across all groups since launch, Gurugram loses ₹50.66 per night order.

### Free-delivery experiment
![Free-delivery experiment](screenshots/experiment.png)
Free delivery increased night orders per user compared with the control group.
The weekly lift faded, which suggests a novelty effect.

## Data cleaning
- Converted 102,224 UTC timestamps to IST
- Removed 3,702 duplicate rows and 900 test orders
- Standardised city spellings
- Linked refund rows to their original orders

Result: 316,981 delivered orders.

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
