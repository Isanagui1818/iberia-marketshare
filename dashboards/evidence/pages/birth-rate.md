---
title: Birth Rate
sidebar_position: 6
---

Serie de **contexto** del informe: tasa de natalidad (‰) por período y país. No interviene
en las medidas de cuota; se muestra como variable explicativa del mercado de nutrición
infantil. Con **Ambos** se dibujan las dos series (España y Portugal).

<ButtonGroup name=pais title="País">
    <ButtonGroupItem valueLabel="🇪🇸🇵🇹 Ambos" value="ALL" defaultValue="ALL" />
    <ButtonGroupItem valueLabel="🇪🇸 España" value="ES" />
    <ButtonGroupItem valueLabel="🇵🇹 Portugal" value="PT" />
</ButtonGroup>

```sql natalidad
select period_name, year, country, birth_rate
from marketshare.birth_rate
where ('${inputs.pais}' = 'ALL' or country_code = '${inputs.pais}')
order by period_id, country
```

<LineChart
    data={natalidad}
    x=period_name
    y=birth_rate
    series=country
    markers=true
    colorPalette={['#2E9E5B', '#1467BC']}
    yAxisTitle="Tasa de natalidad (‰)"
/>

```sql natalidad_anual
select year, country, avg(birth_rate) as media_anual
from marketshare.birth_rate
where ('${inputs.pais}' = 'ALL' or country_code = '${inputs.pais}')
group by 1, 2
order by 1, 2
```

## Media anual

<BarChart
    data={natalidad_anual}
    x=year
    y=media_anual
    series=country
    type=grouped
    colorPalette={['#2E9E5B', '#1467BC']}
    yAxisTitle="Tasa media (‰)"
/>
