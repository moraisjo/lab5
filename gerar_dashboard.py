import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.offline as pyo
import json

CSV = "Student Social Media And Mental Health Impact.csv"
df = pd.read_csv(CSV)

STRESS_ORDER  = ['Low', 'Medium', 'High', 'Very High']
STRESS_COLORS = {'Low': '#43A047', 'Medium': '#FDD835', 'High': '#FB8C00', 'Very High': '#E53935'}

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
USAGE_COLORS = {'Baixo (≤2h)': '#43A047', 'Moderado (2–5h)': '#FDD835', 'Alto (>5h)': '#E53935'}
SLEEP_COLORS = {'Privação (<6h)': '#E53935', 'Moderado (6–7h)': '#FDD835', 'Adequado (>7h)': '#43A047'}

divs    = {}
vis_js  = {}

CHART_CONFIG = {'displayModeBar': True,
                'modeBarButtonsToRemove': ['lasso2d', 'select2d', 'autoScale2d'],
                'responsive': True}
LAYOUT_BASE  = dict(
    font_family="'Segoe UI', Arial, sans-serif",
    plot_bgcolor='#F8F9FF',
    paper_bgcolor='#F8F9FF',
    margin=dict(t=20, b=60, l=60, r=24),
    hoverlabel=dict(bgcolor='white', font_size=13, bordercolor='#ddd'),
    legend=dict(orientation='h', y=-0.18, x=0.5, xanchor='center'),
)

def save(fig, name, filters=None, arrays=None):
    fig.update_layout(**LAYOUT_BASE)
    divs[name] = fig.to_html(
        full_html=False, div_id=f'chart-{name}',
        include_plotlyjs=False, config=CHART_CONFIG,
        default_height='100%', default_width='100%',
    )
    if filters and arrays:
        vis_js[name] = {'filters': filters, 'arrays': arrays}

# ── RQ1 – Box plot: saúde mental × grupo de uso, filtro por nível acadêmico ──
acad_filters = ['Todos', 'High School', 'Undergraduate', 'Graduate']
fig = go.Figure()
for i, acad in enumerate(acad_filters):
    subset = df if acad == 'Todos' else df[df['Academic_Level'] == acad]
    for group in USAGE_ORDER:
        data = subset[subset['Usage_Group'] == group]['Mental_Health_Score']
        fig.add_trace(go.Box(
            y=data, name=group,
            marker_color=USAGE_COLORS[group],
            line_color=USAGE_COLORS[group],
            fillcolor=USAGE_COLORS[group],
            boxmean=True,
            visible=(i == 0),
            legendgroup=group,
            showlegend=(i == 0),
            hovertemplate='<b>' + group + '</b><br>Score: %{y:.1f}<extra></extra>',
        ))
n1 = len(USAGE_ORDER)
rq1_vis = []
for i in range(len(acad_filters)):
    row = [False] * (len(acad_filters) * n1)
    for j in range(n1):
        row[i * n1 + j] = True
    rq1_vis.append(row)
fig.update_layout(
    yaxis_title='Score de Saúde Mental (0–10)',
    xaxis=dict(showticklabels=False, title=''),
    boxmode='group',
    legend_title='Grupo de Uso',
)
save(fig, 'rq1', acad_filters, rq1_vis)

# ── RQ2 – Barras empilhadas: estresse × grupo de uso, filtro por gênero ───────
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
n2 = len(STRESS_ORDER)
rq2_vis = []
for i in range(len(genders_filter)):
    row = [False] * (len(genders_filter) * n2)
    for j in range(n2):
        row[i * n2 + j] = True
    rq2_vis.append(row)
fig.update_layout(
    barmode='stack',
    xaxis_title='Grupo de Uso Diário',
    yaxis_title='Proporção (%)',
    yaxis_range=[0, 108],
    legend_title='Nível de Estresse',
)
save(fig, 'rq2', genders_filter, rq2_vis)

# ── RQ3 – Box plot: saúde mental × grupo de sono, filtro por grupo de uso ─────
usage_filters_rq3 = ['Todos'] + USAGE_ORDER
fig = go.Figure()
for i, usage in enumerate(usage_filters_rq3):
    subset = df if usage == 'Todos' else df[df['Usage_Group'] == usage]
    for group in SLEEP_ORDER:
        data = subset[subset['Sleep_Group'] == group]['Mental_Health_Score']
        fig.add_trace(go.Box(
            y=data, name=group,
            marker_color=SLEEP_COLORS[group],
            line_color=SLEEP_COLORS[group],
            fillcolor=SLEEP_COLORS[group],
            boxmean=True,
            visible=(i == 0),
            legendgroup=group,
            showlegend=(i == 0),
            hovertemplate='<b>' + group + '</b><br>Score: %{y:.1f}<extra></extra>',
        ))
n3 = len(SLEEP_ORDER)
rq3_vis = []
for i in range(len(usage_filters_rq3)):
    row = [False] * (len(usage_filters_rq3) * n3)
    for j in range(n3):
        row[i * n3 + j] = True
    rq3_vis.append(row)
fig.update_layout(
    yaxis_title='Score de Saúde Mental (0–10)',
    xaxis=dict(showticklabels=False, title=''),
    boxmode='group',
    legend_title='Grupo de Sono',
)
save(fig, 'rq3', usage_filters_rq3, rq3_vis)

# ── mini-stats para a sidebar ─────────────────────────────────────────────────
def stat_rows(groups, col, colors):
    rows = ''
    for g in groups:
        med = df[df[col] == g]['Mental_Health_Score'].median()
        rows += (
            f'<div class="stat-row">'
            f'<span class="stat-dot" style="background:{colors[g]}"></span>'
            f'<span class="stat-label">{g}</span>'
            f'<span class="stat-val">{med:.1f}</span>'
            f'</div>'
        )
    return rows

def stress_rows():
    rows = ''
    for g in USAGE_ORDER:
        sub   = df[df['Usage_Group'] == g]
        hi_pct = sub['Stress_Level'].isin(['High', 'Very High']).mean() * 100
        rows += (
            f'<div class="stat-row">'
            f'<span class="stat-dot" style="background:{USAGE_COLORS[g]}"></span>'
            f'<span class="stat-label">{g}</span>'
            f'<span class="stat-val">{hi_pct:.0f}%</span>'
            f'</div>'
        )
    return rows

rq1_stats = stat_rows(USAGE_ORDER, 'Usage_Group', USAGE_COLORS)
rq2_stats = stress_rows()
rq3_stats = stat_rows(SLEEP_ORDER, 'Sleep_Group', SLEEP_COLORS)

def build_options(items):
    return ''.join(f'<option value="{i}">{v}</option>' for i, v in enumerate(items))

plotlyjs  = pyo.get_plotlyjs()
vis_json  = json.dumps(vis_js)

# ── HTML ──────────────────────────────────────────────────────────────────────
HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard — Redes Sociais e Saúde Mental</title>
<script>{plotlyjs}</script>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #ECEFF8;
    height: 100vh;
    overflow: hidden;
    color: #222;
  }}

  /* ── Header ─────────────────────────────────────────────── */
  header {{
    height: 54px;
    background: linear-gradient(135deg, #0D1B6E 0%, #3949AB 100%);
    display: flex;
    align-items: center;
    padding: 0 24px;
    gap: 16px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.25);
  }}
  header h1 {{
    color: #fff;
    font-size: 17px;
    font-weight: 600;
    letter-spacing: 0.2px;
    white-space: nowrap;
  }}
  header .subtitle {{
    color: rgba(255,255,255,0.55);
    font-size: 12px;
    white-space: nowrap;
  }}

  /* ── Tab bar ─────────────────────────────────────────────── */
  .tab-bar {{
    height: 46px;
    background: #fff;
    display: flex;
    align-items: stretch;
    padding: 0 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.09);
    gap: 2px;
  }}
  .tab {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0 22px;
    cursor: pointer;
    font-size: 13.5px;
    font-weight: 500;
    color: #666;
    border-bottom: 3px solid transparent;
    border-radius: 4px 4px 0 0;
    transition: color 0.18s, border-color 0.18s, background 0.18s;
    user-select: none;
    white-space: nowrap;
  }}
  .tab:hover {{ background: #F4F6FF; color: #333; }}
  .tab.active {{ color: var(--c); border-bottom-color: var(--c); font-weight: 700; }}
  .tab-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px; height: 22px;
    border-radius: 50%;
    font-size: 11px;
    font-weight: 700;
    background: var(--c);
    color: #fff;
  }}

  /* ── Content ─────────────────────────────────────────────── */
  .tab-panel {{
    display: none;
    height: calc(100vh - 100px);
  }}
  .tab-panel.active {{ display: flex; }}

  /* ── Sidebar ─────────────────────────────────────────────── */
  .sidebar {{
    width: 284px;
    min-width: 284px;
    background: #fff;
    border-right: 1px solid #E8EAF6;
    display: flex;
    flex-direction: column;
    gap: 0;
    overflow-y: auto;
    padding: 20px 18px;
    gap: 16px;
  }}
  .rq-badge {{
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    color: #fff;
    background: var(--c);
    letter-spacing: 0.5px;
    margin-bottom: 8px;
  }}
  .rq-question {{
    font-size: 13.5px;
    line-height: 1.65;
    color: #333;
    font-style: italic;
    background: #F4F6FF;
    border-left: 4px solid var(--c);
    padding: 10px 12px;
    border-radius: 0 8px 8px 0;
  }}
  .divider {{
    height: 1px;
    background: #EEF0F8;
  }}
  .section-title {{
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: #AAB;
    margin-bottom: 8px;
  }}

  /* filtro */
  .filter-select {{
    width: 100%;
    padding: 8px 12px;
    border: 1.5px solid #DDE0F0;
    border-radius: 8px;
    font-size: 13px;
    color: #333;
    background: #fff;
    cursor: pointer;
    appearance: none;
    -webkit-appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24'%3E%3Cpath fill='%23666' d='M7 10l5 5 5-5z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 10px center;
    transition: border-color 0.18s;
  }}
  .filter-select:focus {{
    outline: none;
    border-color: var(--c);
  }}

  /* mini-stats */
  .stat-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 5px 0;
    font-size: 13px;
  }}
  .stat-dot {{
    width: 10px; height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
  }}
  .stat-label {{ flex: 1; color: #555; }}
  .stat-val {{
    font-weight: 700;
    color: #1A237E;
    font-size: 14px;
  }}

  /* insight */
  .insight-card {{
    background: linear-gradient(135deg, #F0F4FF, #E8EAF6);
    border-radius: 10px;
    padding: 12px 14px;
  }}
  .insight-text {{
    font-size: 12.5px;
    color: #444;
    line-height: 1.55;
  }}

  /* ── Chart area ───────────────────────────────────────────── */
  .chart-area {{
    flex: 1;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    min-width: 0;
  }}
  .chart-box {{
    flex: 1;
    background: #fff;
    border-radius: 14px;
    box-shadow: 0 2px 14px rgba(57,73,171,0.08);
    overflow: hidden;
    position: relative;
  }}
  .chart-box > div {{
    position: absolute !important;
    inset: 0 !important;
  }}
</style>
</head>
<body>

<header>
  <h1>&#129504; Redes Sociais &amp; Saúde Mental dos Estudantes</h1>
  <span class="subtitle">Student Social Media and Mental Health Impact &nbsp;·&nbsp; 5.000 registros &nbsp;·&nbsp; PUC Minas</span>
</header>

<div class="tab-bar">
  <div class="tab active" style="--c:#43A047" onclick="switchTab('rq1')">
    <span class="tab-num">1</span> Uso &amp; Saúde Mental
  </div>
  <div class="tab" style="--c:#FB8C00" onclick="switchTab('rq2')">
    <span class="tab-num">2</span> Estresse por Uso
  </div>
  <div class="tab" style="--c:#1E88E5" onclick="switchTab('rq3')">
    <span class="tab-num">3</span> Sono &amp; Saúde Mental
  </div>
</div>

<!-- ═══════════════ RQ1 ═══════════════ -->
<div id="rq1" class="tab-panel active">
  <div class="sidebar" style="--c:#43A047">
    <div>
      <span class="rq-badge">RQ 1</span>
      <p class="rq-question">O maior uso diário de redes sociais está associado a menores scores de saúde mental entre estudantes?</p>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">Filtrar por nível acadêmico</p>
      <select class="filter-select" onchange="applyFilter('rq1', +this.value)">
        {build_options(acad_filters)}
      </select>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">Score mediano por grupo</p>
      {rq1_stats}
    </div>
    <div class="divider"></div>
    <div class="insight-card">
      <p class="section-title" style="margin-bottom:6px">&#128161; Insight principal</p>
      <p class="insight-text">Estudantes com uso <strong>alto (&gt;5h/dia)</strong> apresentam score mediano de saúde mental <strong>inferior</strong> aos grupos de uso baixo e moderado — evidência de associação negativa entre tempo de uso e bem-estar.</p>
    </div>
  </div>
  <div class="chart-area">
    <div class="chart-box">
      {divs['rq1']}
    </div>
  </div>
</div>

<!-- ═══════════════ RQ2 ═══════════════ -->
<div id="rq2" class="tab-panel">
  <div class="sidebar" style="--c:#FB8C00">
    <div>
      <span class="rq-badge">RQ 2</span>
      <p class="rq-question">Como o nível de estresse se distribui entre estudantes com diferentes intensidades de uso de redes sociais?</p>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">Filtrar por gênero</p>
      <select class="filter-select" onchange="applyFilter('rq2', +this.value)">
        {build_options(genders_filter)}
      </select>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">% estresse alto ou muito alto</p>
      {rq2_stats}
    </div>
    <div class="divider"></div>
    <div class="insight-card">
      <p class="section-title" style="margin-bottom:6px">&#128161; Insight principal</p>
      <p class="insight-text">A proporção de estudantes com estresse <strong>High</strong> e <strong>Very High</strong> cresce progressivamente conforme o uso de redes sociais aumenta — o padrão é consistente entre todos os gêneros.</p>
    </div>
  </div>
  <div class="chart-area">
    <div class="chart-box">
      {divs['rq2']}
    </div>
  </div>
</div>

<!-- ═══════════════ RQ3 ═══════════════ -->
<div id="rq3" class="tab-panel">
  <div class="sidebar" style="--c:#1E88E5">
    <div>
      <span class="rq-badge">RQ 3</span>
      <p class="rq-question">Estudantes com maior quantidade de horas de sono apresentam melhores scores de saúde mental?</p>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">Filtrar por grupo de uso</p>
      <select class="filter-select" onchange="applyFilter('rq3', +this.value)">
        {build_options(usage_filters_rq3)}
      </select>
    </div>
    <div class="divider"></div>
    <div>
      <p class="section-title">Score mediano por grupo de sono</p>
      {rq3_stats}
    </div>
    <div class="divider"></div>
    <div class="insight-card">
      <p class="section-title" style="margin-bottom:6px">&#128161; Insight principal</p>
      <p class="insight-text">Estudantes com sono <strong>adequado (&gt;7h)</strong> registram os maiores scores de saúde mental. O padrão se mantém mesmo ao filtrar por grupo de uso, sugerindo que dormir bem é benéfico independentemente do tempo em redes sociais.</p>
    </div>
  </div>
  <div class="chart-area">
    <div class="chart-box">
      {divs['rq3']}
    </div>
  </div>
</div>

<script>
const VIS = {vis_json};

function switchTab(id) {{
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  const tabs = document.querySelectorAll('.tab');
  const ids  = ['rq1', 'rq2', 'rq3'];
  tabs[ids.indexOf(id)].classList.add('active');
  document.getElementById(id).classList.add('active');
  resizeChart(id);
}}

function applyFilter(rq, idx) {{
  const vis = VIS[rq].arrays[idx];
  Plotly.restyle('chart-' + rq, {{visible: vis}});
}}

function resizeChart(id) {{
  const box = document.querySelector('#' + id + ' .chart-box');
  if (!box) return;
  const h = box.clientHeight;
  const w = box.clientWidth;
  if (h > 10 && w > 10) {{
    Plotly.relayout('chart-' + id, {{height: h, width: w}});
  }}
}}

function resizeAll() {{
  ['rq1','rq2','rq3'].forEach(id => {{
    const panel = document.getElementById(id);
    if (panel && panel.classList.contains('active')) resizeChart(id);
  }});
}}

window.addEventListener('load',   () => {{ resizeAll(); setTimeout(resizeAll, 150); }});
window.addEventListener('resize', resizeAll);
</script>
</body>
</html>
"""

with open("dashboard_lab04.html", "w", encoding="utf-8") as f:
    f.write(HTML)

print("✓ Dashboard gerado: dashboard_lab04.html")
