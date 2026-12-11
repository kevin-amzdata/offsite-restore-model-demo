# Offsite Restore Model (DEMO)

[繁體中文](README.md)

It takes what your off-Amazon ads (Google, Meta, X and so on) brought to Amazon, and counts it the same way Amazon's own ads reports do: roughly how many units sold, and what ROAS that means. Drop the files into Claude and it runs.

This is the DEMO. It does only the first step of the full model and is much less accurate. So far it has been tested only on simulated shops, not on any real ad account.

## It counts units bought on Amazon within 14 days of an ad click

- **Counted**: units bought on Amazon within 14 days after someone clicked your off-Amazon ad. That includes the advertised products plus other products from the same brand bought along with them. This matches how Amazon's own ads reports count, so you can put off-Amazon ROAS (sales from ads ÷ ad spend) next to on-Amazon ROAS.
- **Not counted**: people who would have bought anyway are not taken out, so this is not the "extra" sales the ads created. The full model also has an incrementality estimate (still in development).
- **Market totals only**: one row per market, no per-campaign numbers.

## One step: clicks to Amazon × benchmark

For each campaign, the number of clicks that reached Amazon is multiplied by a benchmark for that kind of ad, then added up by market. The benchmark means "units sold per 100 clicks to Amazon" and lives in `rates_demo.csv`:

| Ad category | Ad links straight to Amazon | Ad goes to your own site first, then a button to Amazon |
|---|---|---|
| Search ads (search) | 3.61 | 6.49 |
| Social ads (social) | 2.70 | 4.86 |
| Video and display ads (video_display) | 1.48 | 2.66 |

Example: a search ad linking straight to Amazon gets 1,000 clicks. The DEMO estimates 36.1 units.

## Three steps to use it

1. **Download**: on this page click the green "Code" button, choose "Download ZIP", and unzip it.
2. **Upload to Claude**: start a new chat (with Claude's code execution turned on) and upload three files from the unzipped folder (`demo.py`, `rates_demo.csv`, `README.en.md`) together with your own off-Amazon ad reports. The reports need clicks and spend per campaign per day.
3. **Paste this to Claude**:

```
I've uploaded the "Offsite Restore Model DEMO" files and my off-Amazon ad reports. Please:
1. Read README.en.md first.
2. Turn my ad reports into campaigns.csv and daily.csv (columns as in the README) in a new folder.
   - category: Google search ads (brand or non-brand keywords) = search; ads in social feeds like Meta or X = social; video ads like YouTube, and display ads = video_display.
   - landing: the ad links straight to Amazon = direct; the ad goes to my own website first and a button there goes to Amazon = via_site.
   - amazon_clicks: for direct campaigns use ad clicks; for via_site campaigns use how many times the "Go to Amazon" button on my site was clicked.
3. I'll give you the average selling price per unit for each market. Put it in prices.csv (skip this if I don't).
4. Run python3 demo.py <new folder>, show me the result, and explain each number in plain words.
```

Want to see it first? Run the sample shop: `python3 demo.py sample` (output in `sample/result.csv`).

## Two tables to prepare (a third is optional)

| File | Columns | What goes in it |
|---|---|---|
| `campaigns.csv` | campaign, market, category, landing | One row per campaign: name, market (US, JP, DE...), ad category, landing |
| `daily.csv` | date, campaign, clicks, spend, amazon_clicks | One row per campaign per day: date, campaign name, clicks, spend, clicks that reached Amazon |
| `prices.csv` (optional) | market, avg_price | One row per market: average selling price per unit. Needed for sales, ROAS and ACOS |

Spend and prices must be in the same currency. The only requirement is Python with pandas.

Results are printed on screen and saved to `result.csv`: market, clicks, clicks to Amazon, spend, CPC (cost per click), estimated units; with prices, also estimated sales, ROAS and ACOS (ad spend ÷ sales).

## The DEMO gets about 3 or 4 markets in 10 right

It was tested on two batches of simulated shops: 1,500 shops and 4,059 markets in total. "Right" means the estimate lands within 25% of the true answer. For example, if the true answer is 100 units, an estimate of 75 to 125 counts as right.

- Test 1: 41% of markets were right.
- Test 2: 33% of markets were right.
- When it misses, it misses both ways: about 2 in 10 markets come out too low (20% or more under), and about 3 in 10 come out too high (50% or more over).

So the DEMO is good for understanding the method and getting a rough sense of scale, not for making budget calls on its own.

## The full model gets about 6 or 7 markets in 10 right

Same two tests, DEMO vs. full model:

| | DEMO | Full model v7 | Full model v7.1 |
|---|---|---|---|
| Test 1: within ±25% of the true answer | 41% | 62% | 65% |
| Test 2: within ±25% of the true answer | 33% | 70% | 63% |
| Adjustments based on each shop's own data | No | Yes | Yes |
| Per-campaign numbers | No, market totals only | Yes | Yes |
| Safety value (a version that rarely comes out too low) | No | Yes | Yes |
| Incrementality estimate | No | In development | In development |

## Tested on simulated data only

Every score above comes from simulated shops. Nothing has been checked against a real ad account yet, so accuracy on real accounts is still unknown.

## For everything besides off-Amazon ads, use the analysis kit

Why revenue changed, on-Amazon ads, Buy Box, stock and the next 13 weeks are covered in another repository: [Amazon Analysis Kit for Claude](https://github.com/kevin-amzdata/amazon-analysis-kit). Its off-Amazon part uses this DEMO.

## Want the full model or related services? Get in touch

- Threads: [@kevin.amzdata](https://www.threads.com/@kevin.amzdata)
- LinkedIn: [kevin-amzdata](https://www.linkedin.com/in/kevin-amzdata)
- X: [@kevin_amzdata](https://x.com/kevin_amzdata)

## License: free to use, adapt and use commercially, with credit

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Kevin Cheng and say what you changed. Full text in [LICENSE](LICENSE).

Copyright (c) 2026 Kevin Cheng (Cheng Kai Wen)
