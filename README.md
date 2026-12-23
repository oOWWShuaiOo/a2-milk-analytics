# What is a2 Milk worth?

This project looks at The a2 Milk Company (NZX: ATM, ASX: A2M). It asks two questions: what drives its infant formula sales, and what is one share worth?

**[Try the app](https://a2-milk-analytics-m9skiqekt6kdakxvnymxiu.streamlit.app)** to change the assumptions and see how the value moves.

This is the Python part of a bigger project with a partner, which also has an Excel model and a written report (both in progress).

## What I found

| Question | Answer |
|---|---|
| Do NZ formula exports to China tell you how a2 is doing? | Only roughly. The correlation between their growth rates is 0.42, and 0.17 since July 2019. |
| Do falling births in China explain a2's sales? | No. The number of young children halved between FY16 and FY26, but a2's formula sales grew about 6 times. |
| What happens if the NZ dollar moves 10%? | Operating profit falls about 33% if the dollar rises, and grows about 41% if it falls. |
| What is a share worth? | NZ$5.54 on our main forecast. In 10,000 scenarios, 80% were between NZ$3.83 and NZ$7.65. The share price was NZ$7.46 in December 2026. |

Our forecast also needs a2 to keep selling more formula per child. Sales were about NZ$50 per young child in China in FY26, and our FY31 forecast needs NZ$68 if births stay flat, or NZ$84 if they fall 5% a year.

## What to be careful about

- **The valuation is a first version.** It uses a 9% discount rate, which is my estimate. At 8% the value is NZ$6.49, so this choice matters a lot.
- **About 78% of the business value comes from after 2031**, which is the hardest part to forecast.
- **Some inputs are my estimates.** a2 doesn't publish how much of its costs are overseas, so the currency result depends on my guess. I also chose how far each input can move in the 10,000 scenarios.
- **The scenarios show how uncertain the model is.** They are not the real odds of the share price going up or down.
- **Sales per child is rough**, because a2 also sells formula outside China.

## What's in here

| File | What it does |
|---|---|
| `notebooks/01_exports.ipynb` | Compares a2's formula sales with NZ's formula exports |
| `notebooks/02_births.ipynb` | Tests our sales forecast against births in China |
| `notebooks/03_currency.ipynb` | Works out how the NZ dollar affects sales and profit |
| `notebooks/04_monte_carlo.ipynb` | Values the share, then repeats it 10,000 times with different inputs |
| `app.py` | The web app |
| `data/` | The three data files |

## Where the data comes from

- **NZ formula exports, January 2015 to November 2026:** Stats NZ, overseas merchandise trade data. September to November 2026 are provisional. June 2026 is about three times a normal month, and I haven't found out why.
- **a2 formula sales, July 2015 to June 2026:** a2's results. The FY17 figure is from the NZ Herald and the 1H20 figure is from Forsyth Barr.
- **Births in China, 2012 to 2025:** China's National Bureau of Statistics, collected from public pages that quote its figures.

a2's financial year ends in June, so FY26 means July 2025 to June 2026.

## Run it yourself

```
pip install -r requirements.txt
streamlit run app.py
```

Student project, not financial advice.
