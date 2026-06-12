import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo

CSV = "Student Social Media And Mental Health Impact.csv"
df = pd.read_csv(CSV)

STRESS_ORDER  = ['Low', 'Medium', 'High', 'Very High']
STRESS_COLORS = {'Low': '#4CAF50', 'Medium': '#FFC107', 'High': '#FF9800', 'Very High': '#F44336'}
BLUES = ['#42A5F5', '#5C6BC0', '#3949AB']

# ── grupamentos ──────────────────────────────────────────────────────────────
df['Usage_Group'] = pd.cut(
    df['Avg_Daily_Usage_Hours'], bins=[0, 2, 5, 24],
    labels=['Baixo (≤2h)', 'Moderado (2–5h)', 'Alto (>5h)']
)
df['Sleep_Group'] = pd.cut(
    df['Sleep_Hours_Per_Night'], bins=[0, 6, 7, 24],
    labels=['Privação (<6h)', 'Moderado (6–7h)', 'Adequado (>7h)']
)
USAGE_ORDER = ['Baixo (≤2h)', 'Moderado (2–5h)', 'Alto (>5h)']
SLEEP_ORDER = ['Privação (<6h)', 'Moderado (6–7h)', 'Adequado (>7h)']

divs = {}

def div(fig, name):
    fig.update_layout(
        font_family="Segoe UI, Arial, sans-serif",
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(t=55, b=40, l=50, r=20),
    )
    divs[name] = pyo.plot(fig, output_type='div', include_plotlyjs=False,
                          config={'displayModeBar': True,
                                  'modeBarButtonsToRemove': ['lasso2d', 'select2d'],
                                  'responsive': True})

# ── CHAR 1 – Nível de Estresse ───────────────────────────────────────────────
counts_stress = df['Stress_Level'].value_counts().reindex(STRESS_ORDER)
fig = go.Figure(go.Bar(
    x=STRESS_ORDER, y=counts_stress.values,
    marker_color=[STRESS_COLORS[s] for s in STRESS_ORDER],
    text=counts_stress.values, textposition='outside',
    hovertemplate='<b>%{x}</b><br>Estudantes: %{y:,}<extra></extra>',
))
fig.update_layout(title='Distribuição por Nível de Estresse',
                  xaxis_title='Nível de Estresse', yaxis_title='Nº de Estudantes',
                  yaxis_range=[0, counts_stress.max() * 1.18])
div(fig, 'char_stress')

# ── CHAR 2 – Gênero ──────────────────────────────────────────────────────────
counts_gender = df['Gender'].value_counts()
fig = go.Figure(go.Pie(
    labels=counts_gender.index, values=counts_gender.values,
    hole=0.35,
    marker_colors=['#5C6BC0', '#E91E63', '#9C27B0', '#26C6DA'],
    textinfo='percent+label',
    hovertemplate='<b>%{label}</b><br>Estudantes: %{value:,} (%{percent})<extra></extra>',
))
fig.update_layout(title='Distribuição por Gênero')
div(fig, 'char_gender')

# ── CHAR 3 – Nível Acadêmico ─────────────────────────────────────────────────
acad_order = ['High School', 'Undergraduate', 'Graduate']
counts_acad = df['Academic_Level'].value_counts().reindex(acad_order).dropna()
fig = go.Figure(go.Bar(
    x=counts_acad.index, y=counts_acad.values,
    marker_color=BLUES,
    text=counts_acad.values, textposition='outside',
    hovertemplate='<b>%{x}</b><br>Estudantes: %{y:,}<extra></extra>',
))
fig.update_layout(title='Distribuição por Nível Acadêmico',
                  xaxis_title='Nível Acadêmico', yaxis_title='Nº de Estudantes',
                  yaxis_range=[0, counts_acad.max() * 1.18])
div(fig, 'char_academic')

# ── CHAR 4 – Histograma de uso diário ────────────────────────────────────────
med_usage = df['Avg_Daily_Usage_Hours'].median()
fig = go.Figure()
fig.add_trace(go.Histogram(
    x=df['Avg_Daily_Usage_Hours'], nbinsx=22,
    marker_color='#5C6BC0', opacity=0.85, name='Estudantes',
    hovertemplate='%{x:.1f}–%{x:.1f}h: %{y} estudantes<extra></extra>',
))
fig.add_vline(x=med_usage, line_dash='dash', line_color='red', line_width=2,
              annotation_text=f'Mediana: {med_usage:.1f}h',
              annotation_position='top right')
fig.update_layout(title='Distribuição do Uso Diário de Redes Sociais',
                  xaxis_title='Horas por Dia', yaxis_title='Nº de Estudantes',
                  showlegend=False)
div(fig, 'char_usage_hist')

# ── CHAR 5 – Subgrupos por nível de estresse ─────────────────────────────────
metrics = [
    ('Avg_Daily_Usage_Hours', 'Uso de Redes Sociais (h/dia)'),
    ('Sleep_Hours_Per_Night',  'Sono por Noite (h)'),
    ('Mental_Health_Score',    'Score de Saúde Mental'),
]
fig = make_subplots(rows=1, cols=3, subplot_titles=[m[1] for m in metrics])
for i, (col, label) in enumerate(metrics, start=1):
    meds = df.groupby('Stress_Level')[col].median().reindex(STRESS_ORDER)
    fig.add_trace(go.Bar(
        x=STRESS_ORDER, y=meds.values,
        marker_color=[STRESS_COLORS[s] for s in STRESS_ORDER],
        text=meds.round(1).values, textposition='outside',
        name=label, showlegend=False,
        hovertemplate='<b>%{x}</b><br>Mediana: %{y:.2f}<extra></extra>',
    ), row=1, col=i)
fig.update_layout(title_text='Subgrupos por Nível de Estresse — Métricas Principais (Mediana)',
                  height=420)
div(fig, 'char_subgroups')

# ── RQ1 – Box plot: Score de saúde mental × grupo de uso, filtro por nível acadêmico
USAGE_COLORS = {'Baixo (≤2h)': '#4CAF50', 'Moderado (2–5h)': '#FFC107', 'Alto (>5h)': '#F44336'}
acad_filters = ['Todos', 'High School', 'Undergraduate', 'Graduate']

fig = go.Figure()
for i, acad in enumerate(acad_filters):
    subset = df if acad == 'Todos' else df[df['Academic_Level'] == acad]
    for group in USAGE_ORDER:
        data = subset[subset['Usage_Group'] == group]['Mental_Health_Score']
        fig.add_trace(go.Box(
            y=data, name=group,
            marker_color=USAGE_COLORS[group],
            boxmean=True,
            visible=(i == 0),
            legendgroup=group,
            showlegend=(i == 0),
            hovertemplate='<b>' + group + '</b><br>Score: %{y:.1f}<extra></extra>',
        ))

n_rq1 = len(USAGE_ORDER)
buttons_rq1 = []
for i, acad in enumerate(acad_filters):
    vis = [False] * (len(acad_filters) * n_rq1)
    for j in range(n_rq1):
        vis[i * n_rq1 + j] = True
    buttons_rq1.append(dict(label=acad, method='update', args=[{'visible': vis}]))

fig.update_layout(
    title='RQ1 — Score de Saúde Mental por Grupo de Uso de Redes Sociais',
    yaxis_title='Score de Saúde Mental (0–10)',
    xaxis=dict(showticklabels=False),
    boxmode='group',
    legend_title='Grupo de Uso',
    updatemenus=[dict(
        buttons=buttons_rq1, direction='down', type='dropdown',
        x=0.0, xanchor='left', y=1.22, yanchor='top',
        showactive=True, bgcolor='#E8EAF6', bordercolor='#5C6BC0',
    )],
    annotations=[dict(
        text='<b>Filtrar por nível acadêmico:</b>', showarrow=False,
        x=0.0, xanchor='left', xref='paper',
        y=1.30, yanchor='top', yref='paper', font=dict(size=12),
    )],
    height=460,
)
div(fig, 'rq1')

# ── RQ2 – Barras empilhadas (%): distribuição de estresse × grupo de uso, filtro por gênero
genders_filter = ['Todos'] + sorted(df['Gender'].dropna().unique().tolist())

fig = go.Figure()
for i, gender in enumerate(genders_filter):
    subset = df if gender == 'Todos' else df[df['Gender'] == gender]
    pivot = (subset.groupby(['Usage_Group', 'Stress_Level'], observed=True)
                   .size().unstack(fill_value=0)
                   .reindex(index=USAGE_ORDER, columns=STRESS_ORDER))
    pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
    for k, stress in enumerate(STRESS_ORDER):
        vals = pct[stress].values
        fig.add_trace(go.Bar(
            name=stress, x=USAGE_ORDER, y=vals,
            marker_color=STRESS_COLORS[stress],
            text=[f'{v:.0f}%' if v >= 7 else '' for v in vals],
            textposition='inside', textfont_color='white',
            visible=(i == 0),
            legendgroup=stress,
            showlegend=(i == 0),
            hovertemplate='<b>%{x}</b><br>' + stress + ': %{y:.1f}%<extra></extra>',
        ))

n_rq2 = len(STRESS_ORDER)
buttons_rq2 = []
for i, gender in enumerate(genders_filter):
    vis = [False] * (len(genders_filter) * n_rq2)
    for j in range(n_rq2):
        vis[i * n_rq2 + j] = True
    buttons_rq2.append(dict(label=gender, method='update', args=[{'visible': vis}]))

fig.update_layout(
    barmode='stack',
    title='RQ2 — Distribuição do Nível de Estresse por Grupo de Uso de Redes Sociais',
    xaxis_title='Grupo de Uso Diário',
    yaxis_title='Porcentagem (%)',
    yaxis_range=[0, 110],
    legend_title='Nível de Estresse',
    updatemenus=[dict(
        buttons=buttons_rq2, direction='down', type='dropdown',
        x=0.0, xanchor='left', y=1.22, yanchor='top',
        showactive=True, bgcolor='#E8EAF6', bordercolor='#5C6BC0',
    )],
    annotations=[dict(
        text='<b>Filtrar por gênero:</b>', showarrow=False,
        x=0.0, xanchor='left', xref='paper',
        y=1.30, yanchor='top', yref='paper', font=dict(size=12),
    )],
    height=460,
)
div(fig, 'rq2')

# ── RQ3 – Box plot: Score de saúde mental × grupo de sono, filtro por grupo de uso
SLEEP_COLORS = {'Privação (<6h)': '#F44336', 'Moderado (6–7h)': '#FFC107', 'Adequado (>7h)': '#4CAF50'}
usage_filters_rq3 = ['Todos'] + USAGE_ORDER

fig = go.Figure()
for i, usage in enumerate(usage_filters_rq3):
    subset = df if usage == 'Todos' else df[df['Usage_Group'] == usage]
    for group in SLEEP_ORDER:
        data = subset[subset['Sleep_Group'] == group]['Mental_Health_Score']
        fig.add_trace(go.Box(
            y=data, name=group,
            marker_color=SLEEP_COLORS[group],
            boxmean=True,
            visible=(i == 0),
            legendgroup=group,
            showlegend=(i == 0),
            hovertemplate='<b>' + group + '</b><br>Score: %{y:.1f}<extra></extra>',
        ))

n_rq3 = len(SLEEP_ORDER)
buttons_rq3 = []
for i, usage in enumerate(usage_filters_rq3):
    vis = [False] * (len(usage_filters_rq3) * n_rq3)
    for j in range(n_rq3):
        vis[i * n_rq3 + j] = True
    buttons_rq3.append(dict(label=usage, method='update', args=[{'visible': vis}]))

fig.update_layout(
    title='RQ3 — Score de Saúde Mental por Grupo de Horas de Sono',
    yaxis_title='Score de Saúde Mental (0–10)',
    xaxis=dict(showticklabels=False),
    boxmode='group',
    legend_title='Grupo de Sono',
    updatemenus=[dict(
        buttons=buttons_rq3, direction='down', type='dropdown',
        x=0.0, xanchor='left', y=1.22, yanchor='top',
        showactive=True, bgcolor='#E8EAF6', bordercolor='#5C6BC0',
    )],
    annotations=[dict(
        text='<b>Filtrar por grupo de uso:</b>', showarrow=False,
        x=0.0, xanchor='left', xref='paper',
        y=1.30, yanchor='top', yref='paper', font=dict(size=12),
    )],
    height=460,
)
div(fig, 'rq3')

# ── STATS ─────────────────────────────────────────────────────────────────────
stats_html = f"""
<div class="stats-grid">
  <div class="stat-card"><span class="stat-val">5.000</span><span class="stat-lbl">Estudantes</span></div>
  <div class="stat-card"><span class="stat-val">{df['Age'].min()}–{df['Age'].max()}</span><span class="stat-lbl">Faixa etária</span></div>
  <div class="stat-card"><span class="stat-val">{df['Avg_Daily_Usage_Hours'].median():.1f}h/dia</span><span class="stat-lbl">Mediana de uso (redes sociais)</span></div>
  <div class="stat-card"><span class="stat-val">{df['Mental_Health_Score'].median():.1f}/10</span><span class="stat-lbl">Mediana de saúde mental</span></div>
</div>
"""

# ── PLOTLYJS embutido ─────────────────────────────────────────────────────────
plotlyjs = pyo.get_plotlyjs()

# ── HTML FINAL ────────────────────────────────────────────────────────────────
HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard — Redes Sociais e Saúde Mental dos Estudantes</title>
<script>{plotlyjs}</script>
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #F0F2FF; margin: 0; padding: 20px; color: #222; }}
  h1   {{ text-align: center; color: #1A237E; margin-bottom: 4px; }}
  .subtitle {{ text-align: center; color: #555; font-size: 14px; margin-bottom: 28px; }}
  .section  {{ background: white; border-radius: 12px; padding: 22px 28px; margin-bottom: 24px;
               box-shadow: 0 2px 8px rgba(0,0,0,.08); }}
  h2 {{ color: #283593; border-left: 4px solid #5C6BC0; padding-left: 10px; margin-top: 0; }}
  h3 {{ color: #3949AB; }}
  .rq {{ background: #E8EAF6; border-left: 5px solid #3F51B5; padding: 12px 16px;
         border-radius: 6px; font-size: 15px; font-style: italic; margin-bottom: 16px; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .note  {{ font-size: 12px; color: #666; margin-top: 8px; }}
  .badge {{ display: inline-block; background: #5C6BC0; color: white; border-radius: 20px;
            padding: 3px 12px; font-size: 13px; margin-right: 6px; }}
  /* stat cards */
  .stats-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 16px 0; }}
  .stat-card  {{ background: #F5F7FF; border-radius: 10px; padding: 18px; text-align: center;
                 box-shadow: 0 1px 4px rgba(0,0,0,.07); }}
  .stat-val   {{ display: block; font-size: 26px; font-weight: bold; color: #3949AB; }}
  .stat-lbl   {{ display: block; font-size: 12px; color: #555; margin-top: 4px; }}
  /* plotly divs */
  .chart {{ width: 100%; min-height: 380px; }}
  .chart-sm {{ width: 100%; min-height: 340px; }}
</style>
</head>
<body>

<h1>Redes Sociais e Saúde Mental dos Estudantes</h1>
<p class="subtitle">
  Dataset: <em>Student Social Media and Mental Health Impact</em> &nbsp;|&nbsp;
  5.000 registros &nbsp;|&nbsp; CC BY 4.0 &nbsp;|&nbsp;
  <strong>Gráficos interativos</strong> — passe o mouse, aplique zoom e filtre nas legendas
</p>

<!-- ===================== SEÇÃO 1 – CARACTERIZAÇÃO ===================== -->
<div class="section">
  <h2>Seção 3 — Metodologia: Caracterização do Dataset</h2>

  <p>O dataset contém <strong>5.000 registros</strong> de estudantes de diferentes países.
  A variável de partição é o <strong>Nível de Estresse</strong> (<em>Stress_Level</em>):
  <span class="badge">Low</span><span class="badge">Medium</span>
  <span class="badge">High</span><span class="badge">Very High</span>.</p>

  <h3>Visão Geral</h3>
  {stats_html}

  <h3>Distribuição do Dataset Completo</h3>
  <div class="grid2">
    <div class="chart-sm">{divs['char_stress']}</div>
    <div class="chart-sm">{divs['char_gender']}</div>
  </div>
  <div class="grid2" style="margin-top:16px">
    <div class="chart-sm">{divs['char_academic']}</div>
    <div class="chart-sm">{divs['char_usage_hist']}</div>
  </div>

  <h3 style="margin-top:22px">Características dos Subgrupos (particionado por Nível de Estresse)</h3>
  <p>Mediana das principais métricas para cada subgrupo de nível de estresse.
     Clique em uma barra para destacar; use a lupa para zoom.</p>
  <div class="chart">{divs['char_subgroups']}</div>
  <p class="note">Estudantes com estresse mais alto tendem a usar mais redes sociais,
  dormir menos e apresentar menores scores de saúde mental.</p>
</div>

<!-- ===================== SEÇÃO 2 – RQs ===================== -->
<div class="section">
  <h2>Seção 4 — Resultados: Questões de Pesquisa</h2>

  <!-- RQ1 -->
  <h3>RQ1</h3>
  <div class="rq">O maior uso diário de redes sociais está associado a menores scores de saúde mental entre estudantes?</div>
  <p>Para responder a essa questão, os 5.000 estudantes foram divididos em três grupos
  conforme o tempo diário de uso de redes sociais: <strong>Baixo (até 2h)</strong>,
  <strong>Moderado (2–5h)</strong> e <strong>Alto (mais de 5h)</strong>. O gráfico compara
  a <strong>mediana do Score de Saúde Mental</strong> (escala de 0 a 10) de cada grupo —
  quanto maior o valor, melhor o bem-estar mental reportado. Se o uso excessivo prejudica
  a saúde mental, esperamos ver o score caindo da esquerda para a direita.</p>
  <div class="chart">{divs['rq1']}</div>
  <p class="note">Score de saúde mental (mediana) por grupo de uso diário.
  Estudantes com uso alto (&gt;5h/dia) apresentam mediana inferior aos demais grupos.</p>

  <!-- RQ2 -->
  <h3 style="margin-top:28px">RQ2</h3>
  <div class="rq">Como o nível de estresse se distribui entre estudantes com diferentes intensidades de uso de redes sociais?</div>
  <p>Usando os mesmos três grupos de uso da RQ1, este gráfico mostra a
  <strong>composição percentual dos níveis de estresse</strong> dentro de cada grupo.
  Cada barra soma 100% e é colorida em quatro faixas —
  <span style="color:#4CAF50;font-weight:bold">Low</span>,
  <span style="color:#FFC107;font-weight:bold">Medium</span>,
  <span style="color:#FF9800;font-weight:bold">High</span> e
  <span style="color:#F44336;font-weight:bold">Very High</span>.
  O objetivo é verificar se a fatia de estresse elevado (laranja + vermelho) cresce
  conforme o uso de redes sociais aumenta. Clique nos itens da legenda para isolar
  um nível de estresse específico.</p>
  <div class="chart">{divs['rq2']}</div>
  <p class="note">Distribuição percentual dos níveis de estresse por grupo de uso.
  Clique nos itens da legenda para mostrar/ocultar um nível de estresse.</p>

  <!-- RQ3 -->
  <h3 style="margin-top:28px">RQ3</h3>
  <div class="rq">Estudantes com maior quantidade de horas de sono apresentam melhores scores de saúde mental?</div>
  <p>Aqui o foco muda do uso de redes sociais para o <strong>sono</strong>. Os estudantes
  foram agrupados em: <strong>Privação (menos de 6h)</strong>,
  <strong>Moderado (6–7h)</strong> e <strong>Adequado (mais de 7h)</strong> por noite.
  O gráfico compara a <strong>mediana do Score de Saúde Mental</strong> de cada grupo —
  se dormir bem está associado a maior bem-estar, esperamos ver as barras crescendo
  da esquerda (privação) para a direita (sono adequado).</p>
  <div class="chart">{divs['rq3']}</div>
  <p class="note">Score de saúde mental (mediana) por grupo de horas de sono.
  Sono adequado (&gt;7h) está associado aos maiores scores.</p>
</div>

<p style="text-align:center;color:#aaa;font-size:12px;margin-top:10px;">
  Laboratório 04 — Visualização de Dados com BI &nbsp;|&nbsp; PUC Minas
</p>
</body>
</html>
"""

with open("dashboard_lab04.html", "w", encoding="utf-8") as f:
    f.write(HTML)

print("✓ Dashboard interativo gerado: dashboard_lab04.html")
