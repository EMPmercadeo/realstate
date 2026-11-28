---
titulo: "Discounted Cash Flow Care Home Valuation: A Walkthrough"
resumen: "Discounted cash flow care home valuation step by step: ramp-up, discount rate, terminal value and sensitivity, with an illustrative estimate."
fecha: "2026-11-01"
idioma: "en"
categoria: "inversion"
frase_clave: "discounted cash flow care home valuation"
pilar: "invest-in-panama"
intencion: "informativa"
cta: "videollamada"
enlaces: ["invest-in-panama", "senior-housing-cap-rates-how-to-read", "highest-and-best-use-of-a-care-home", "nursing-home-for-sale-panama"]
fuentes: ["https://www.christie.com/news-resources/guides/what-determines-the-value-of-a-care-home-business/", "https://www.cushmanwakefield.com/en/united-kingdom/insights/elderly-care-home-lease-up", "https://www.gacetaoficial.gob.pa/storage/gacetas/2021/06/29316_A/GacetaNo_29316a_20210625.pdf", "https://www.laestrella.com.pa/economia/fitch-mantiene-calificacion-bb-de-panama-pero-advierte-riesgos-de-el-nino-en-el-canal-KH24235492", "https://www.laestrella.com.pa/economia/moody-s-mantiene-calificacion-de-panama-en-baa3-con-perspectiva-negativa-FL22836993", "https://www.revistaeyn.com/centroamericaymundo/sp-ratifica-a-panama-el-grado-de-inversion-bbb-con-perspectiva-estable-BB32118977", "https://www.tvn-2.com/nacionales/reformas-a-la-css-aumento-escalonado-cuota-patronal-caja-de-seguro-social_1_2182102.html"]
grupo: ""
imagen: "/blog-img/fotos-reales--edificio-gris"
imagen_prompt: "Photorealistic desk with a printed multi-year spreadsheet of unlabelled numbers, a pen, a calculator and a cup of coffee, warm daylight, no people, no readable text, no logos"
minutos: 8
---
A discounted cash flow care home valuation adds up the cash a care home is expected to produce, year by year, and discounts it to today at a rate that reflects risk. It is the right tool when the building has not reached full occupancy yet, because it models the slow start instead of hiding it. This walkthrough builds one example from scratch with invented numbers, then shows how sensitive the answer is. The example is illustrative and is not Panama data.

## Why a discounted cash flow care home valuation fits a filling home

Brokers in mature markets usually value running care homes as a multiple of profit. Christie & Co, writing about the United Kingdom, reports that 2024 completions ranged from 5 to 12 times profit and from £30,000 to £360,000 per bed space. The width of that range shows how much judgement is involved. Those are UK deals for operating businesses with a trading history.

A multiple needs a profit to multiply. A building that is still filling, or has not opened, has little or none. For that case you project the cash flows. If the home is already stable, compare your result with a multiple and with a capitalized income, as explained in [how to read senior housing cap rates](/en/blog/senior-housing-cap-rates-how-to-read/).

## Step 1: set the timeline and the ramp-up

Choose a horizon long enough to reach stable occupancy and then some, usually five to ten years. Year 0 is the purchase and the works. Revenue starts only when the home may legally admit residents.

In Panama, the Decreto Ejecutivo 238 of 2021 sets three phases for opening: a provisional authorization request to the Instituto Nacional del Adulto Mayor (attached to MIDES), a notice of operations to the Ministry of Commerce, and the permanent authorization. The provisional authorization lasts up to three months and cannot be extended. The buyer, not the seller, files all of it, with a lawyer. Every month of delay pushes the whole ramp-up back, so put it in the model.

How fast do beds fill? Cushman & Wakefield (March 2025) found that UK homes opened between 2016 and 2024 filled about 2.33 beds a month, roughly 27 months to reach 90% in a 70-bed home, with the sample not stated. That is a UK figure. For Panama, I found no verified fill-rate data, so the example below uses a deliberately cautious ramp.

## Step 2: write the assumptions down

Every number in this table is invented to show the method (estimates, not Panama prices or costs). Change them and the value changes.

| Assumption | Value in the example |
| --- | --- |
| Beds | 26 |
| Monthly fee per occupied bed | US$2,400 (round number) |
| Occupancy, years 1 to 5 | 40%, 65%, 80%, 88%, 90% |
| Fixed costs per year (staff, utilities, admin) | US$480,000 |
| Variable cost per occupied bed per year | US$3,600 |
| Replacement reserve per year | US$26,000 |
| Discount rate | 12% |
| Exit cap rate on year 5 cash flow | 10% |
| Basis | Constant dollars, before tax, depreciation and financing |

## Step 3: build the yearly cash flow

Revenue is 26 beds x 12 months x US$2,400 x occupancy. Cash flow is revenue minus variable costs, fixed costs and the reserve.

| Year | Occupancy | Revenue | Variable costs | Fixed costs | Reserve | Cash flow |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 40% | 299,520 | 37,440 | 480,000 | 26,000 | -243,920 |
| 2 | 65% | 486,720 | 60,840 | 480,000 | 26,000 | -80,120 |
| 3 | 80% | 599,040 | 74,880 | 480,000 | 26,000 | 18,160 |
| 4 | 88% | 658,944 | 82,368 | 480,000 | 26,000 | 70,576 |
| 5 | 90% | 673,920 | 84,240 | 480,000 | 26,000 | 83,680 |

The first two years burn cash: US$324,040 in total. That is working capital the buyer must have, and it is separate from the purchase price and the works.

## Step 4: choose the discount rate

There is no formula that gives the right rate. Build it in layers: a safe return, plus a premium for running an operating business, plus one for small scale, plus one for the country and for licensing risk. Many practitioners end up with a range, so the example uses 12% and tests 10% and 14%.

For country risk, rating agencies give a starting point. Panama is investment grade with two agencies and not with the third: Moody's Baa3 with a negative outlook (30 May 2026), S&P BBB- with a stable outlook (reported 23 September 2026), and Fitch BB+ with a stable outlook (20 July 2026). Panama uses the US dollar, so an investor whose income and costs are in dollars carries no local currency risk, but an investor reporting in another currency still does.

## Step 5: add the terminal value

After year 5 the home keeps producing. A common shortcut divides the last stable cash flow by an exit cap rate: US$83,680 divided by 10% gives US$836,800. Discounted back five years at 12%, that sum is worth about US$474,800 today.

Now add everything: the five yearly flows discounted at 12% total about -US$176,400, and the terminal value adds US$474,800. The example value is about US$298,000.

Look at the shape of that result. The terminal value (US$474,800) is larger than the whole answer (US$298,000), because the five explicit years add up to a negative present value. Everything the model says the home is worth depends on what happens after year 5. A discounted cash flow care home valuation is only as steady as that last line.

## Step 6: run the sensitivity before you trust it

Value of the example in thousands of US dollars, changing the discount rate and the exit cap rate:

| Discount rate | Exit cap 9% | Exit cap 10% | Exit cap 11% |
| --- | --- | --- | --- |
| 10% | 403 | 345 | 298 |
| 12% | 351 | 298 | 255 |
| 14% | 305 | 256 | 217 |

The answer moves from about US$217,000 to US$403,000 without changing the home at all. Occupancy matters even more. If year 5 occupancy were 80% instead of 90%, the stable cash flow would fall from US$83,680 to US$18,160. Ten points of occupancy remove US$65,520 a year, about 78% of the stable cash flow, because fixed costs do not shrink.

## What the result means, and what it does not

The US$298,000 is the value of the running business as modelled, with no rent charged for the building. Compare it with everything you would have to put in: the price, the works, and the cash burn of the first years. If the sum is higher than the value, the deal does not work at those assumptions.

Two further points for a buyer of a property that does not operate yet, such as the Residencia Altos de San Cristóbal in David, Chiriquí, an existing property for sale on 2,500 m² with two buildings:

- **No discount rate rescues a negative stable cash flow.** Its published planning scenarios, which are estimates with stated assumptions, show a loss of about US$193,000 to US$247,000 a year at local prices and a gain of about US$48,000 to US$155,000 at premium prices (85% to 100% occupancy). With premium prices, 85% occupancy and the four private rooms used for temporary stays, the estimate is about US$126,000 a year. Both sides belong in the model.
- **The staffing line is not final.** The decree lists a gerontologist, a technical director or health coordinator and certified caregivers as basic staff, plus part-time specialists as needed. A buyer must add those to the payroll estimate, and the employer social security contribution is reported to rise from 13.25% to 14.25% in March 2027 (sources differ on the start date; confirm with the Caja de Seguro Social).

Next, ask what else the land and buildings could earn. That is the subject of [highest and best use of a care home property](/en/blog/highest-and-best-use-of-a-care-home/). For the wider context, see [the guide to investing in Panama](/en/blog/invest-in-panama/). The property itself is described on [the page for the care home property for sale](/en/blog/nursing-home-for-sale-panama/).

## Frequently asked questions

### How many years should a care home cash flow cover?

Five to ten. Long enough to pass the ramp-up and show a few stable years. Beyond ten, the terminal value dominates and the detail adds little.

### What discount rate should I use?

There is no official figure. Build it from a safe return plus premiums for operating risk, small scale, country and licensing risk, then test a range such as 10% to 14%.

### Is a multiple of profit better than a discounted cash flow?

A multiple is faster for a stable, running business with a clean profit history. A discounted cash flow is better when occupancy is still rising or the home has not opened.

### Does the model include the licence?

It should, as timing and cost. In Panama the buyer files for MIDES and MINSA authorization after the purchase, so revenue cannot start before it is granted.

### Can I use the example numbers for my own deal?

No. They are invented to show the method. Replace every line with quotes, payroll and fees checked with your own advisers.

<aside class="cta-blog" data-cta="videollamada"><p class="cta-t">Would you like a guided look at the property?</p><p>Book a video call and we will walk you through the 3D tour, the floor plans and the investor file.</p><a class="btn" href="/contacto?motivo=videollamada">Book a video call</a></aside>

## Sources

- https://www.christie.com/news-resources/guides/what-determines-the-value-of-a-care-home-business/ (Christie & Co, 12 December 2024, UK)
- https://www.cushmanwakefield.com/en/united-kingdom/insights/elderly-care-home-lease-up (Cushman & Wakefield, March 2025, UK)
- https://www.gacetaoficial.gob.pa/storage/gacetas/2021/06/29316_A/GacetaNo_29316a_20210625.pdf (Gaceta Oficial 29316-A, Decreto Ejecutivo 238 de 2021)
- https://www.laestrella.com.pa/economia/fitch-mantiene-calificacion-bb-de-panama-pero-advierte-riesgos-de-el-nino-en-el-canal-KH24235492 (Fitch, July 2026)
- https://www.laestrella.com.pa/economia/moody-s-mantiene-calificacion-de-panama-en-baa3-con-perspectiva-negativa-FL22836993 (Moody's, May 2026)
- https://www.revistaeyn.com/centroamericaymundo/sp-ratifica-a-panama-el-grado-de-inversion-bbb-con-perspectiva-estable-BB32118977 (S&P, September 2026)
- https://www.tvn-2.com/nacionales/reformas-a-la-css-aumento-escalonado-cuota-patronal-caja-de-seguro-social_1_2182102.html (employer social security contribution, Ley 462)

*General information with illustrative estimates. It is not financial, legal or tax advice. Confirm with a qualified lawyer or accountant.*
