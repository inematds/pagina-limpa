# Falhas corrigidas

| Data | O que quebrou | Menor correção | Tipo |
|---|---|---|---|
| 2026-12-20 | A capa EN traduziu o nome do produto e a revisão encontrou termos divergentes em EN e ES. | Regeneração das capas EN com o nome original e correção dos termos e do diagrama ES. | prompt |
| 2026-12-20 | Três trechos esperados estavam ausentes da fonte, o que permitia confundir ausência no HTML com perda de extração. | Releitura do HTML e indicação das sondas inválidas no relatório e no guia. | prompt |
| 2026-12-20 | O Firecrawl devolveu HTTP 429 após a primeira janela de coletas. | Retomada somente nas URLs pendentes após a janela seguinte. | infra |
