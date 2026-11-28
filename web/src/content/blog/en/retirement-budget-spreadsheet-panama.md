---
titulo: "Retirement Budget Spreadsheet Panama: Build Your Own"
resumen: "Build a retirement budget spreadsheet Panama retirees can edit: six tabs, a city switch, formulas, stress tests and sourced starting prices."
fecha: "2026-11-01"
idioma: "en"
categoria: "retiro"
frase_clave: "retirement budget spreadsheet panama"
pilar: "retire-in-panama"
intencion: "informativa"
cta: "lista-de-interes"
enlaces: ["retire-in-panama", "numbeo-panama-cost-of-living", "cheapest-city-in-panama-to-retire", "nursing-home-for-sale-panama"]
fuentes: ["https://www.numbeo.com/cost-of-living/in/Panama-City", "https://www.numbeo.com/cost-of-living/in/David", "https://www.numbeo.com/cost-of-living/in/Boquete", "https://www.laestrella.com.pa/economia/canasta-basica-en-panama-costo-en-superes-versus-abarroterias-muestra-brecha-de-casi-58-EI23813061", "https://www.laestrella.com.pa/economia/la-inflacion-en-panama-sube-28-interanual-a-septiembre-EN26818826", "https://www.prensa.com/economia/salario-minimo-2026-en-panama-estas-son-las-nuevas-tarifas-por-actividad-y-region/", "https://www.govinfo.gov/content/pkg/FR-2025-11-19/html/2025-20251.htm", "https://www.irs.gov/businesses/small-businesses-self-employed/report-of-foreign-bank-and-financial-accounts-fbar", "https://www.panamadigital.gob.pa/InformacionTramite/solicitud-de-permiso-de-residente-permanente-como-jubilado-y-pensionado"]
grupo: ""
imagen: "/blog-img/fotos-despues--comedor"
imagen_prompt: "Photorealistic laptop on a wooden table showing a blank spreadsheet grid with no readable text, a notebook, pencil and a glass of water, warm morning light through a window with palm leaves, no people, no logos"
minutos: 8
---
A retirement budget spreadsheet for Panama needs six tabs, one city switch and a rule that every number carries a date and a status. Build that, and you can change town, pension or rent in seconds and see whether the month still closes. I found no free template worth downloading, so this guide shows you how to build one in Google Sheets or Excel in about an hour.

## Retirement budget spreadsheet Panama: the six tabs

| Tab | What it holds |
| --- | --- |
| 1. Settings | City, household size, income currency, exchange rate, inflation, stress percentages |
| 2. Prices | One column per city, with source and date |
| 3. Income | Pensions, taxes and withholding, other income |
| 4. Monthly | Every monthly line, pulled from Prices by city |
| 5. Yearly | Annual and one-off costs, divided by 12 |
| 6. Results | Total, margin, years of runway and stress tests |

Keep the tabs separate. The common mistake is one big sheet where prices, income and results mix, so nobody can see which number is a bill and which is a hope.

## Tab 1: Settings

Put these in column B, and give each a name (in Google Sheets, Data, Named ranges; in Excel, Name Box).

| Cell | Name | Starting value | Note |
| --- | --- | --- | --- |
| B1 | City | Boquete | Dropdown list: Panama City, David, Boquete |
| B2 | People | 1 | 1 or 2 |
| B3 | FX | 1 | Units of your currency per US$1 for non-dollar income; write the date beside it |
| B4 | Inflation | 2.8% | Panama's year-on-year rate in September 2026 (La Estrella); edit it |
| B5 | StressRent | 10% | Test case |
| B6 | StressHealth | 25% | Test case |
| B7 | StressIncome | -10% | Test case |

Panama uses the US dollar alongside the balboa at 1:1. If your pension is in euros, pounds or Canadian dollars, convert it with a conservative rate and write down the rate and the date. A swing in the exchange rate changes your margin even if Panama's prices do not move.

## Tab 2: Prices, with a status for each number

Build the table below. Columns B to D are cities. Columns E to G carry the source, the date and a status. The prefilled values are Numbeo user estimates, which are a starting point, not quotes. Panama City was updated on 31 October 2026, and David and Boquete on 2 October 2026.

| Line | Panama City | David | Boquete | Status |
| --- | --- | --- | --- | --- |
| Rent, one-bedroom outside centre | 1,007.17 | 350.00 | 700.00 | Estimate |
| Rent, one-bedroom centre | 1,396.15 | 350.00 | 825.00 | Estimate |
| Utilities, 85 m2 | 131.15 | (leave blank) | 58.33 | Estimate |
| Internet | 48.70 | 48.86 | 42.50 | Estimate |
| Mobile plan, per person | 27.07 | 27.07 | 26.18 | Estimate |
| Inexpensive meal, per meal | 11.50 | 5.50 | 6.50 | Estimate |
| Groceries, per month | 303.45 | 303.45 | 303.45 | Estimate |

Four notes on these values:

- **David has only four contributors on Numbeo.** One utilities figure for David looked like an outlier, so I left it blank. Fill it from a neighbour's bill.
- **Groceries** use the Acodeco basket of 59 products for the second half of June 2026: US$303.45 at supermarkets and US$361.36 at route-type shops. It does not give a household size. I used the same value in all three cities because I have no local figure, so replace it with your receipts. For how to read these numbers critically, see [how reliable Numbeo is for Panama](/en/blog/numbeo-panama-cost-of-living/).
- **Mobile plan** for the capital and David uses the national figure of US$27.07, because I did not record city values.
- **Status** has four options in a dropdown: Quote, Bill, Estimate, Guess. The goal is to turn every Estimate into a Quote or a Bill before you sign a lease.

Add one check cell to the top of the tab:

```
=COUNTIF(G2:G40,"Estimate")+COUNTIF(G2:G40,"Guess")
```

Here column G holds the status. It tells you how many numbers still rest on hope. A budget with 20 open items is a sketch. A budget with zero is a plan.

## Tab 3: Income

List each pension on its own row, with gross, tax or withholding, and net. The formulas are simple:

```
Net pension = Gross - Tax
Total income = SUM(net pensions) + other income
Total income in US$ = Total income / FX   (FX = units of your currency per US$1; leave FX at 1 for dollar income)
```

Two reminders. The government portal requires a lifetime pension of B/.1,000 a month for the Pensionado route, or B/.750 with a property in your name worth more than B/.100,000, and spouses may add their pensions. Treat that as the legal floor, not as a budget. Also, withholding on a pension is a real line: ask the payer what it deducts for people abroad.

## Tab 4: Monthly

This tab picks prices for the city in B1 with a lookup, so one change reshapes the whole budget.

```
Rent:      =INDEX(Prices!B2:D2, MATCH(City, Prices!B1:D1, 0))
Utilities: =INDEX(Prices!B4:D4, MATCH(City, Prices!B1:D1, 0))
Internet:  =INDEX(Prices!B5:D5, MATCH(City, Prices!B1:D1, 0))
Mobile:    =INDEX(Prices!B6:D6, MATCH(City, Prices!B1:D1, 0)) * People
Meals out: =INDEX(Prices!B7:D7, MATCH(City, Prices!B1:D1, 0)) * MealsOut
Groceries: =INDEX(Prices!B8:D8, MATCH(City, Prices!B1:D1, 0))
```

Add a cell called MealsOut (for example, 8 a month) and edit it. Then add lines that Numbeo does not provide, and mark them Guess until you have a quote:

- health insurance, per person;
- medicines and checkups;
- Medicare Part B, if you keep it (the standard 2026 premium is US$202.90 a month per person, according to the CMS notice in the Federal Register);
- transport: pass, taxis or car;
- help at home, if any.

For help at home, the press reports a legal monthly wage of US$350 in Region 1 and US$320 in Region 2 for domestic workers in 2026. A thirteenth month is paid in three instalments, so use:

```
Help at home per month = 350 * 13 / 12
```

That is about US$379, a floor and not a market price.

## Tab 5: Yearly and one-off costs

Annual costs hide from monthly tables. Divide each by 12 and add the result to the monthly total.

```
Per month = Annual cost / 12
```

Rows to include: flights home, repairs and appliances, visa and legal renewals, car registration, annual premiums, dental and vision, tax preparation at home. Add a separate block for first-year costs that do not repeat: moving, deposits, translations and lawyer fees.

If you are a US citizen, add a calendar row for foreign accounts. The IRS says the FBAR applies when your foreign accounts total more than US$10,000 at any time in the year, it is filed through FinCEN's BSA E-Filing system and not with your return, and it is due on 15 April with an automatic extension to 15 October. This is general information. Ask a tax professional about your own case.

## Tab 6: Results, runway and stress tests

```
Total monthly cost = Monthly total + Yearly per month
Margin             = Total income in US$ - Total monthly cost
Margin %           = Margin / Total income in US$
Runway (months)    = IF(Margin >= 0, "covered", Savings / -Margin)
Cost in year n     = Total monthly cost * (1 + Inflation) ^ n
```

Then build the stress table. Each row repeats the margin with one change:

| Test | Formula idea |
| --- | --- |
| Rent up | Rent * (1 + StressRent) |
| Health up | Health lines * (1 + StressHealth) |
| Income down | Income * (1 + StressIncome) |
| All three | All of the above together |
| One pension stops (couples) | Remove the smaller pension |

If the margin is positive in the base case and negative in "all three", your plan depends on nothing going wrong. Lower the rent line first, because it is usually the largest. To test other towns, change the dropdown, and see the comparison explained in [the cheapest city in Panama to retire](/en/blog/cheapest-city-in-panama-to-retire/).

## Habits that keep the sheet honest

1. Date every number in the Source and Date columns.
2. Never overwrite a Quote with an Estimate. Add a new column.
3. Review the sheet every quarter and after any rent change.
4. Keep a separate emergency cash line, and decide how many months it should cover.
5. Save a copy before every big change, so you can compare plans.

For the overall move, read the [complete guide to retiring in Panama](/en/blog/retire-in-panama/). And if you are looking far ahead to care, a [nursing home property for sale in Panama](/en/blog/nursing-home-for-sale-panama/) is on the market in David. It is a building for sale, not an operating home, and it has no MIDES authorisation. The existing buildings have adjustments defined and budgeted. The interest list is a no-commitment notice.

## Frequently asked questions

### What should a retirement budget spreadsheet for Panama include?

Income after tax, monthly lines pulled from a prices tab, yearly costs divided by 12, health, one-off setup costs, a margin and stress tests.

### Is there a free template I can download?

I did not find one worth recommending. The structure above takes about an hour to build.

### Which prices should I start with?

Numbeo estimates for your city, with the date, and then replace each with a quote or a bill.

### How much should I keep for emergencies?

That is your decision, based on your health, family and ability to return home. Put it in its own cell and test different numbers of months.

<aside class="cta-blog" data-cta="lista-de-interes"><p class="cta-t">Get updates on Residencia Altos</p><p>Leave your details and we will let you know about progress, price and visits. No commitment.</p><a class="btn" href="/contacto?motivo=lista">Keep me informed</a></aside>

## Sources

- https://www.numbeo.com/cost-of-living/in/Panama-City (updated 31 October 2026)
- https://www.numbeo.com/cost-of-living/in/David (2 October 2026)
- https://www.numbeo.com/cost-of-living/in/Boquete (2 October 2026)
- https://www.laestrella.com.pa/economia/canasta-basica-en-panama-costo-en-superes-versus-abarroterias-muestra-brecha-de-casi-58-EI23813061
- https://www.laestrella.com.pa/economia/la-inflacion-en-panama-sube-28-interanual-a-septiembre-EN26818826
- https://www.prensa.com/economia/salario-minimo-2026-en-panama-estas-son-las-nuevas-tarifas-por-actividad-y-region/
- https://www.govinfo.gov/content/pkg/FR-2025-11-19/html/2025-20251.htm
- https://www.irs.gov/businesses/small-businesses-self-employed/report-of-foreign-bank-and-financial-accounts-fbar
- https://www.panamadigital.gob.pa/InformacionTramite/solicitud-de-permiso-de-residente-permanente-como-jubilado-y-pensionado

*General information with illustrative estimates. It is not financial, legal or tax advice. Requirements are subject to change; confirm them with an immigration lawyer.*
