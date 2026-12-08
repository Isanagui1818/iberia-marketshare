> [!NOTE]
> _Streamlit and Evidence are both operational and published. Looker Studio is still
> pending development._

Each dashboard reimplements the Power BI report
([`../powerbi/powerbi_anonimizado.pbix`](../powerbi/powerbi_anonimizado.pbix)) on the
same synthetic dataset, with the same period comparisons (MES vs previous month and vs
same month last year, L3M/L4M vs the previous 3/4 months, YTD vs prior-year YTD, TAM vs
the previous 12 months) — with "both flags" selected, their figures match the Power BI
report. They add
the **country dimension** (ES ~70 % / PT ~30 % of market value), exposed in Streamlit and
Evidence as a country toggle with **mini-flag buttons** (both flags = Iberia · ES ·
PT, same look in both apps) on every page. Once a dashboard
is operational it is also **published online and can be consulted directly — no setup
required:**

- **Streamlit (live)** — **[📊iberia-marketshare.streamlit.app](https://iberia-marketshare.streamlit.app/)**
- **Evidence (live)** — **[📊isanagui1818.github.io/iberia-marketshare](https://isanagui1818.github.io/iberia-marketshare/)** (GitHub Pages)
- **Looker Studio** — _pending development_

The **Quick start** below is only needed if you want to **download the repo and run a
dashboard locally** on your own machine.

## Quick start (run locally)

- **Streamlit** — `cd streamlit && pip install -r requirements.txt && python -m streamlit run app.py` · details in [`streamlit/README.md`](streamlit/README.md#run-locally)
- **Evidence** — see [`evidence/README.md`](evidence/README.md) (Node 24 recommended —
  the lock file is generated with npm 11, and `npm ci` on npm 10 rejects it)
- **Looker Studio** — follow [`looker-studio/README.md`](looker-studio/README.md)

## Which to keep?

- Want to show **engineering + analytics** with code in the repo → **Streamlit**.
- Want to lead with **SQL** and a git-native BI site → **Evidence**.
- Want the **fastest live link**, no code → **Looker Studio**.

They're not exclusive — a repo can ship the Streamlit/Evidence app *and* link a Looker
Studio page.
