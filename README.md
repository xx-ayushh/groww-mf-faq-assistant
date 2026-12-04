# Groww Mutual Fund FAQ Assistant (Facts-Only Q&A)

A lightweight, facts-only RAG assistant answering factual questions about **Parag Parikh Mutual Fund (PPFAS)** schemes on **Groww** using only official public pages (Groww, PPFAS AMC, AMFI, SEBI).

## Disclaimer
> **Facts-only. No investment advice.** This assistant does not provide buy/sell recommendations, portfolio advice, or return comparisons, and does not accept or store PII (PAN, Aadhaar, phone, email, OTP).

## Scope
- **Product**: Groww
- **AMC**: Parag Parikh Mutual Fund (PPFAS)
- **Schemes (4)**:
  1. Parag Parikh Flexi Cap Fund (Direct Growth)
  2. Parag Parikh ELSS Tax Saver Fund (Direct Growth)
  3. Parag Parikh Liquid Fund (Direct Growth)
  4. Parag Parikh Conservative Hybrid Fund (Direct Growth)

## Setup & Run
```bash
pip install -r requirements.txt
cp .env.example .env  # Add your GEMINI_API_KEY
streamlit run app.py
```

## Known Limits
- Answers are grounded strictly in the curated `corpus.json` snapshot (`Last updated from sources: 2026-12-05`).
- Does not fetch live NAVs or compute/compare historical returns.

## Official Source List (16 URLs)
1. https://groww.in/mutual-funds/parag-parikh-long-term-value-fund-direct-growth
2. https://groww.in/mutual-funds/parag-parikh-tax-saver-fund-direct-growth
3. https://groww.in/mutual-funds/parag-parikh-liquid-fund-direct-growth
4. https://groww.in/mutual-funds/parag-parikh-conservative-hybrid-fund-direct-growth
5. https://amc.ppfas.com/downloads/factsheet/
6. https://amc.ppfas.com/downloads/kim-sid-and-sai/
7. https://groww.in/help/mutual-funds/mf-reports/how-to-download-capital-gains-statement
8. https://groww.in/help/mutual-funds/mf-elss/what-is-the-lock-in-period-for-elss-funds
9. https://www.amfiindia.com/investor-corner/knowledge-center/riskometer.html
10. https://www.sebi.gov.in/legal/circulars/oct-2018/total-expense-ratio-ter-and-performance-disclosure-for-mutual-funds_40797.html
11. https://amc.ppfas.com/schemes/parag-parikh-flexi-cap-fund/
12. https://amc.ppfas.com/schemes/parag-parikh-elss-tax-saver-fund/
13. https://amc.ppfas.com/schemes/parag-parikh-liquid-fund/
14. https://amc.ppfas.com/schemes/parag-parikh-conservative-hybrid-fund/
15. https://www.amfiindia.com/investor-corner/knowledge-center/expense-ratio.html
16. https://www.amfiindia.com/investor-corner/knowledge-center/exit-load.html

## Sample Q&A
1. **Q:** What is the expense ratio of Parag Parikh Flexi Cap Fund?  
   **A:** The Direct Plan expense ratio of Parag Parikh Flexi Cap Fund is 0.63%. [Source](https://groww.in/mutual-funds/parag-parikh-long-term-value-fund-direct-growth) — *Last updated from sources: 2026-12-05*
2. **Q:** What is the lock-in period for Parag Parikh ELSS Tax Saver Fund?  
   **A:** It has a mandatory 3-year (36-month) lock-in period under Section 80C of the Income Tax Act. [Source](https://groww.in/mutual-funds/parag-parikh-tax-saver-fund-direct-growth) — *Last updated from sources: 2026-12-05*
3. **Q:** How do I download my capital gains statement on Groww?  
   **A:** Go to Profile > Reports > Mutual Funds > Capital Gains Statement, select the financial year, and click Download (PDF or Excel). [Source](https://groww.in/help/mutual-funds/mf-reports/how-to-download-capital-gains-statement) — *Last updated from sources: 2026-12-05*
4. **Q:** What is the exit load for Parag Parikh Liquid Fund?  
   **A:** It has a graded exit load for the first 7 days (0.0070% on Day 1 down to 0.0045% on Day 6), and Nil from Day 7 onwards. [Source](https://groww.in/mutual-funds/parag-parikh-liquid-fund-direct-growth) — *Last updated from sources: 2026-12-05*
5. **Q:** Should I buy Parag Parikh Flexi Cap Fund?  
   **A:** I provide facts-only information and cannot offer investment advice or buy/sell recommendations. You can review official scheme disclosures in the [PPFAS Official Factsheet](https://amc.ppfas.com/downloads/factsheet/). — *Last updated from sources: 2026-12-05*
