import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import base64
from io import BytesIO

CSV = "Student Social Media And Mental Health Impact.csv"
df = pd.read_csv(CSV)

# ── paleta ────────────────────────────────────────────────────────────────────
STRESS_ORDER = ['Low', 'Medium', 'High', 'Very High']
STRESS_COLORS = {'Low': '#4CAF50', 'Medium': '#FFC107', 'High': '#FF9800', 'Very High': '#F44336'}
BLUE = '#5C6BC0'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'figure.facecolor': 'white',
})

figs = {}  # name -> base64

def grab(name):
    buf = BytesIO()
    plt.savefig(buf, format='png', dpi=130, bbox_inches='tight', facecolor='white')
    buf.seek(0)
    figs[name] = base64.b64encode(buf.read()).decode()
    plt.close()

# ── CARD ESTATÍSTICAS ─────────────────────────────────────────────────────────
def stat_card():
    fig, axes = plt.subplots(1, 4, figsize=(13, 2.8))
    fig.patch.set_facecolor('#F5F7FF')
    stats = [
        ("5.000", "Estudantes"),
        (f"{df['Age'].min()}–{df['Age'].max()} anos", "Faixa etária"),
        (f"{df['Avg_Daily_Usage_Hours'].median():.1f}h/dia", "Mediana de uso\n(redes sociais)"),
        (f"{df['Mental_Health_Score'].median():.1f}/10", "Mediana de\nsaúde mental"),
    ]
    for ax, (val, label) in zip(axes, stats):
        ax.set_facecolor('white')
        ax.text(0.5, 0.62, val, ha='center', va='center', fontsize=22,
                fontweight='bold', color='#3949AB', transform=ax.transAxes)
        ax.text(0.5, 0.25, label, ha='center', va='center', fontsize=10,
                color='#555', transform=ax.transAxes)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle('Visão Geral do Dataset', fontsize=14, fontweight='bold', y=1.02, color='#1A237E')
    plt.tight_layout()
    grab('stats')

stat_card()

# ── CHAR 1 – Distribuição por Nível de Estresse (variável de partição) ─────────
def char_stress():
    counts = df['Stress_Level'].value_counts().reindex(STRESS_ORDER)
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(STRESS_ORDER, counts.values,
                  color=[STRESS_COLORS[s] for s in STRESS_ORDER], width=0.55, edgecolor='white')
    ax.bar_label(bars, fmt='%d', padding=4, fontsize=11, fontweight='bold')
    ax.set_title('Distribuição por Nível de Estresse', fontsize=13, fontweight='bold')
    ax.set_xlabel('Nível de Estresse')
    ax.set_ylabel('Nº de Estudantes')
    ax.set_ylim(0, counts.max() * 1.18)
    grab('char_stress')

char_stress()

# ── CHAR 2 – Gênero ────────────────────────────────────────────────────────────
def char_gender():
    counts = df['Gender'].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    wedge_colors = ['#5C6BC0', '#E91E63', '#9C27B0', '#26C6DA'][:len(counts)]
    ax.pie(counts.values, labels=counts.index, autopct='%1.1f%%', startangle=90,
           colors=wedge_colors, wedgeprops={'edgecolor': 'white', 'linewidth': 1.5})
    ax.set_title('Distribuição por Gênero', fontsize=13, fontweight='bold')
    grab('char_gender')

char_gender()

# ── CHAR 3 – Nível Acadêmico ───────────────────────────────────────────────────
def char_academic():
    order = ['High School', 'Undergraduate', 'Graduate']
    counts = df['Academic_Level'].value_counts().reindex(order).dropna()
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(counts.index, counts.values,
                  color=['#42A5F5', '#5C6BC0', '#3949AB'], width=0.5, edgecolor='white')
    ax.bar_label(bars, fmt='%d', padding=4, fontsize=11, fontweight='bold')
    ax.set_title('Distribuição por Nível Acadêmico', fontsize=13, fontweight='bold')
    ax.set_xlabel('Nível Acadêmico')
    ax.set_ylabel('Nº de Estudantes')
    ax.set_ylim(0, counts.max() * 1.18)
    grab('char_academic')

char_academic()

# ── CHAR 4 – Histograma de uso diário ─────────────────────────────────────────
def char_usage_hist():
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(df['Avg_Daily_Usage_Hours'], bins=22, color=BLUE, edgecolor='white', alpha=0.85)
    med = df['Avg_Daily_Usage_Hours'].median()
    ax.axvline(med, color='red', linestyle='--', linewidth=2, label=f'Mediana: {med:.1f}h')
    ax.set_title('Distribuição do Uso Diário de Redes Sociais', fontsize=13, fontweight='bold')
    ax.set_xlabel('Horas por Dia')
    ax.set_ylabel('Nº de Estudantes')
    ax.legend()
    grab('char_usage_hist')

char_usage_hist()

# ── CHAR 5 – Subgrupos: métricas por nível de estresse ────────────────────────
def char_subgroups():
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    metrics = [
        ('Avg_Daily_Usage_Hours', 'Horas/dia (mediana)', 'Uso de Redes Sociais'),
        ('Sleep_Hours_Per_Night', 'Horas/noite (mediana)', 'Sono por Noite'),
        ('Mental_Health_Score', 'Score (mediana)', 'Score de Saúde Mental'),
    ]
    for ax, (col, ylabel, title) in zip(axes, metrics):
        meds = df.groupby('Stress_Level')[col].median().reindex(STRESS_ORDER)
        bars = ax.bar(STRESS_ORDER, meds.values,
                      color=[STRESS_COLORS[s] for s in STRESS_ORDER], edgecolor='white', width=0.55)
        ax.bar_label(bars, fmt='%.1f', padding=4, fontsize=10, fontweight='bold')
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, meds.max() * 1.22)
        ax.tick_params(axis='x', rotation=12)
    fig.suptitle('Subgrupos por Nível de Estresse — Métricas Principais (Mediana)',
                 fontsize=13, fontweight='bold')
    plt.tight_layout()
    grab('char_subgroups')

char_subgroups()

# ── RQ1 – Uso de redes sociais × saúde mental ─────────────────────────────────
def rq1():
    df['Usage_Group'] = pd.cut(df['Avg_Daily_Usage_Hours'],
                                bins=[0, 2, 5, 24],
                                labels=['Baixo\n(≤2h)', 'Moderado\n(2–5h)', 'Alto\n(>5h)'])
    order = ['Baixo\n(≤2h)', 'Moderado\n(2–5h)', 'Alto\n(>5h)']
    meds = df.groupby('Usage_Group', observed=True)['Mental_Health_Score'].median().reindex(order)
    ns   = df.groupby('Usage_Group', observed=True).size().reindex(order)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ['#4CAF50', '#FFC107', '#F44336']
    bars = ax.bar(order, meds.values, color=colors, edgecolor='white', width=0.45)
    for bar, m, n in zip(bars, meds.values, ns.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
                f'Mediana: {m:.1f}\n(n={n:,})', ha='center', va='bottom', fontsize=10)
    ax.set_title('Score de Saúde Mental por Grupo de Uso de Redes Sociais',
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Grupo de Uso Diário')
    ax.set_ylabel('Mediana do Score de Saúde Mental')
    ax.set_ylim(0, meds.max() * 1.28)
    grab('rq1')

rq1()

# ── RQ2 – Distribuição de estresse por grupo de uso ───────────────────────────
def rq2():
    order = ['Baixo\n(≤2h)', 'Moderado\n(2–5h)', 'Alto\n(>5h)']
    pivot = (df.groupby(['Usage_Group', 'Stress_Level'], observed=True)
               .size().unstack(fill_value=0)
               .reindex(index=order, columns=STRESS_ORDER))
    pct = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(9, 5))
    bottom = np.zeros(len(order))
    for stress in STRESS_ORDER:
        vals = pct[stress].values
        bars = ax.bar(order, vals, bottom=bottom, label=stress,
                      color=STRESS_COLORS[stress], edgecolor='white')
        for bar, val in zip(bars, vals):
            if val > 6:
                ax.text(bar.get_x() + bar.get_width()/2,
                        bar.get_y() + bar.get_height()/2,
                        f'{val:.0f}%', ha='center', va='center',
                        fontsize=9, color='white', fontweight='bold')
        bottom += vals
    ax.set_title('Distribuição do Nível de Estresse por Grupo de Uso de Redes Sociais',
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Grupo de Uso Diário')
    ax.set_ylabel('Porcentagem (%)')
    ax.legend(title='Nível de Estresse', loc='upper right', fontsize=9)
    ax.set_ylim(0, 115)
    grab('rq2')

rq2()

# ── RQ3 – Sono × saúde mental ─────────────────────────────────────────────────
def rq3():
    df['Sleep_Group'] = pd.cut(df['Sleep_Hours_Per_Night'],
                                bins=[0, 6, 7, 24],
                                labels=['Privação\n(<6h)', 'Moderado\n(6–7h)', 'Adequado\n(>7h)'])
    sleep_order = ['Privação\n(<6h)', 'Moderado\n(6–7h)', 'Adequado\n(>7h)']
    meds = df.groupby('Sleep_Group', observed=True)['Mental_Health_Score'].median().reindex(sleep_order)
    ns   = df.groupby('Sleep_Group', observed=True).size().reindex(sleep_order)

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ['#F44336', '#FFC107', '#4CAF50']
    bars = ax.bar(sleep_order, meds.values, color=colors, edgecolor='white', width=0.45)
    for bar, m, n in zip(bars, meds.values, ns.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
                f'Mediana: {m:.1f}\n(n={n:,})', ha='center', va='bottom', fontsize=10)
    ax.set_title('Score de Saúde Mental por Grupo de Horas de Sono',
                 fontsize=13, fontweight='bold')
    ax.set_xlabel('Grupo de Horas de Sono por Noite')
    ax.set_ylabel('Mediana do Score de Saúde Mental')
    ax.set_ylim(0, meds.max() * 1.28)
    grab('rq3')

rq3()

# ── GERAR HTML ────────────────────────────────────────────────────────────────
def img(name, w='100%'):
    return f'<img src="data:image/png;base64,{figs[name]}" style="width:{w};border-radius:8px;">'

HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Dashboard – Redes Sociais e Saúde Mental dos Estudantes</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background:#F0F2FF; margin:0; padding:20px; color:#222; }}
  h1   {{ text-align:center; color:#1A237E; margin-bottom:4px; }}
  .subtitle {{ text-align:center; color:#555; font-size:14px; margin-bottom:28px; }}
  .section {{ background:white; border-radius:12px; padding:22px 28px; margin-bottom:24px;
              box-shadow:0 2px 8px rgba(0,0,0,.08); }}
  h2   {{ color:#283593; border-left:4px solid #5C6BC0; padding-left:10px; margin-top:0; }}
  h3   {{ color:#3949AB; }}
  .rq  {{ background:#E8EAF6; border-left:5px solid #3F51B5; padding:12px 16px;
          border-radius:6px; font-size:15px; font-style:italic; margin-bottom:16px; }}
  .grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
  .grid3 {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; }}
  .note  {{ font-size:12px; color:#666; margin-top:8px; }}
  .badge {{ display:inline-block; background:#5C6BC0; color:white; border-radius:20px;
            padding:3px 12px; font-size:13px; margin-right:6px; }}
</style>
</head>
<body>

<h1>Redes Sociais e Saúde Mental dos Estudantes</h1>
<p class="subtitle">
  Dataset: <em>Student Social Media and Mental Health Impact</em> &nbsp;|&nbsp;
  5.000 registros &nbsp;|&nbsp; CC BY 4.0
</p>

<!-- ===================== SEÇÃO 1 – CARACTERIZAÇÃO ===================== -->
<div class="section">
  <h2>Seção 3 — Metodologia: Caracterização do Dataset</h2>

  <p>O dataset contém <strong>5.000 registros</strong> de estudantes de diferentes países,
  coletando informações demográficas, comportamento em redes sociais, hábitos de vida
  e indicadores de saúde mental. A variável de partição utilizada nas análises comparativas
  é o <strong>Nível de Estresse</strong> (<em>Stress_Level</em>), com quatro categorias:
  <span class="badge">Low</span><span class="badge">Medium</span>
  <span class="badge">High</span><span class="badge">Very High</span>.</p>

  <h3>Visão Geral</h3>
  {img('stats')}

  <h3>Distribuição do Dataset Completo</h3>
  <div class="grid2">
    <div>{img('char_stress')}</div>
    <div>{img('char_gender')}</div>
  </div>
  <div class="grid2" style="margin-top:16px">
    <div>{img('char_academic')}</div>
    <div>{img('char_usage_hist')}</div>
  </div>

  <h3 style="margin-top:22px">Características dos Subgrupos (particionado por Nível de Estresse)</h3>
  <p>Para cada subgrupo formado pelo nível de estresse, apresenta-se a mediana das
  principais métricas: uso diário de redes sociais, horas de sono e score de saúde mental.</p>
  {img('char_subgroups')}
  <p class="note">
    Figura X: Comparação das métricas centrais (mediana) entre os subgrupos definidos pelo
    nível de estresse. Estudantes com estresse mais alto tendem a usar mais redes sociais,
    dormir menos e apresentar menores scores de saúde mental.
  </p>
</div>

<!-- ===================== SEÇÃO 2 – RQs ===================== -->
<div class="section">
  <h2>Seção 4 — Resultados: Questões de Pesquisa</h2>

  <!-- RQ1 -->
  <h3>RQ1</h3>
  <div class="rq">
    O maior uso diário de redes sociais está associado a menores scores de saúde mental
    entre estudantes?
  </div>
  {img('rq1')}
  <p class="note">
    Figura X: Score de saúde mental (mediana) por grupo de uso diário de redes sociais.
    Estudantes com uso alto (&gt;5h/dia) apresentam mediana de score de saúde mental
    inferior aos grupos de uso baixo e moderado, sugerindo uma associação negativa entre
    tempo de uso e bem-estar mental.
  </p>

  <!-- RQ2 -->
  <h3 style="margin-top:28px">RQ2</h3>
  <div class="rq">
    Como o nível de estresse se distribui entre estudantes com diferentes intensidades
    de uso de redes sociais?
  </div>
  {img('rq2')}
  <p class="note">
    Figura X: Distribuição percentual dos níveis de estresse dentro de cada grupo de uso.
    Observa-se que a proporção de estudantes com estresse "High" e "Very High" é
    progressivamente maior conforme o uso de redes sociais aumenta.
  </p>

  <!-- RQ3 -->
  <h3 style="margin-top:28px">RQ3</h3>
  <div class="rq">
    Estudantes com maior quantidade de horas de sono apresentam melhores scores de
    saúde mental?
  </div>
  {img('rq3')}
  <p class="note">
    Figura X: Score de saúde mental (mediana) por grupo de horas de sono por noite.
    Estudantes com sono adequado (&gt;7h) apresentam os maiores scores de saúde mental,
    enquanto aqueles em privação de sono (&lt;6h) registram os menores valores, indicando
    uma associação positiva entre qualidade do sono e bem-estar mental.
  </p>
</div>

<p style="text-align:center;color:#aaa;font-size:12px;margin-top:10px;">
  Laboratório 04 — Visualização de Dados com BI &nbsp;|&nbsp; PUC Minas
</p>
</body>
</html>
"""

with open("dashboard_lab04.html", "w", encoding="utf-8") as f:
    f.write(HTML)

print("✓ Dashboard gerado: dashboard_lab04.html")
print("  Abra o arquivo no navegador para visualizar.")
