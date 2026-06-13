# Relatório — Visualização de Dados: Redes Sociais e Saúde Mental dos Estudantes

**Disciplina:** Laboratório de Experimentação de Software — PUC Minas  
**Dataset:** Student Social Media and Mental Health Impact (CC BY 4.0)  
**Ferramenta de BI:** Google Data Studio / Dashboard HTML interativo (Plotly + Python)

---

## 1. Introdução

O uso intensivo de redes sociais tem se tornado parte central da rotina estudantil, levantando questões sobre seus impactos no bem-estar mental, nos hábitos de sono e nos níveis de estresse. Este trabalho utiliza o dataset *Student Social Media and Mental Health Impact*, contendo 5.000 registros de estudantes de diferentes países, para explorar a relação entre comportamento nas redes sociais e saúde mental por meio de visualizações de dados.

O objetivo é responder a três questões de pesquisa por meio de um dashboard desenvolvido com técnicas de Business Intelligence, permitindo uma análise visual clara e objetiva dos dados.

---

## 2. Metodologia

### Dataset

O dataset contém 5.000 registros com as seguintes categorias de atributos:

| Categoria | Atributos |
|---|---|
| Demográfico | Age, Gender, Country, Academic_Level |
| Redes Sociais | Most_Used_Platform, Avg_Daily_Usage_Hours, Daily_Unlocks, Purpose_Of_Use |
| Estilo de Vida | Study_Hours, Physical_Activity_Hours, Sleep_Hours_Per_Night |
| Saúde Mental | Stress_Level, Mental_Health_Score |

### Variável de Partição

A variável **Stress_Level** (Low, Medium, High, Very High) foi utilizada como critério de partição do dataset em subgrupos para análises comparativas.

### Questões de Pesquisa (GQM)

- **RQ1:** O maior uso diário de redes sociais está associado a menores scores de saúde mental entre estudantes?
- **RQ2:** Como o nível de estresse se distribui entre estudantes com diferentes intensidades de uso de redes sociais?
- **RQ3:** Estudantes com maior quantidade de horas de sono apresentam melhores scores de saúde mental?

### Medida de Tendência Central

Dado que os dados não seguem distribuição normal, utilizou-se a **mediana** como medida de tendência central em todas as visualizações.

---

## 3. Desenvolvimento

O dashboard foi desenvolvido em Python (Plotly + Pandas) e exportado como arquivo HTML autocontido com gráficos interativos (hover, zoom e filtros dinâmicos). Ele é composto por duas seções principais:

**Seção de Caracterização do Dataset:**
- Distribuição geral por nível de estresse, gênero e nível acadêmico
- Histograma do uso diário de redes sociais
- Comparação dos subgrupos (uso, sono e saúde mental) particionados por nível de estresse

**Seção de Resultados (RQs):**
- Box plot: distribuição do score de saúde mental por grupo de uso, com filtro por nível acadêmico (RQ1)
- Gráfico de barras empilhadas (%): distribuição percentual de estresse por grupo de uso, com filtro por gênero (RQ2)
- Box plot: distribuição do score de saúde mental por grupo de horas de sono, com filtro por grupo de uso (RQ3)

Os estudantes foram agrupados por uso diário (Baixo ≤2h, Moderado 2–5h, Alto >5h) e por sono (Privação <6h, Moderado 6–7h, Adequado >7h). Os filtros interativos permitem segmentar cada visualização por variáveis demográficas, possibilitando análises comparativas entre subgrupos.

---

## 4. Discussão de Resultados

**RQ1 — Uso de redes sociais e saúde mental:**  
Estudantes com uso alto (>5h/dia) apresentaram mediana de score de saúde mental inferior ao grupo de uso baixo (≤2h), sugerindo uma associação negativa entre tempo de uso e bem-estar mental.

**RQ2 — Estresse por grupo de uso:**  
A proporção de estudantes com estresse "High" e "Very High" aumenta progressivamente conforme o uso de redes sociais cresce. No grupo de uso alto, a parcela de estudantes em níveis elevados de estresse é notavelmente maior.

**RQ3 — Sono e saúde mental:**  
Estudantes com sono adequado (>7h) registraram as maiores medianas de score de saúde mental, enquanto aqueles em privação de sono (<6h) apresentaram os menores valores. Isso reforça a importância do sono para o bem-estar mental.

De forma geral, os resultados indicam que uso excessivo de redes sociais, privação de sono e estresse elevado estão interligados e associados a piores indicadores de saúde mental.

---

## 5. Conclusão

Este trabalho demonstrou que é possível extrair insights relevantes sobre a relação entre redes sociais e saúde mental estudantil por meio de visualizações simples e objetivas. Os dados indicam que estudantes com uso moderado de redes sociais, sono adequado e baixo estresse tendem a apresentar melhores scores de saúde mental.

Como limitação, o dataset é sintético e gerado para fins educacionais, o que reduz a capacidade de generalização dos resultados para populações reais. Estudos futuros poderiam aplicar técnicas de machine learning para identificar os fatores com maior poder preditivo sobre o bem-estar mental dos estudantes.
