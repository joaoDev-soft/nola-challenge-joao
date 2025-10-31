import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import datetime

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Nola Analytics",
    page_icon="🍔",
    layout="wide"
)

# --- CONEXÃO COM O BANCO ---
DATABASE_URL = "postgresql://challenge:challenge_2024@localhost:5432/challenge_db"
engine = create_engine(DATABASE_URL)

# --- LISTAS DE CONSTANTES (PARA FILTROS) ---
DIAS_SEMANA_MAP = {
    "Domingo": 0, "Segunda": 1, "Terça": 2, 
    "Quarta": 3, "Quinta": 4, "Sexta": 5, "Sábado": 6
}
DIAS_SEMANA_LISTA = list(DIAS_SEMANA_MAP.keys())

TURNOS_MAP = {
    "Manhã (06-11h)": (6, 11),
    "Almoço (11-15h)": (11, 15),
    "Tarde (15-19h)": (15, 19),
    "Jantar (19-23h)": (19, 23),
    "Madrugada (00-06h)": (0, 6)
}
TURNOS_LISTA = list(TURNOS_MAP.keys())


# --- FUNÇÕES DE CARGA DE DADOS (COM CACHE) ---

@st.cache_data
def carregar_canais():
    """ Carrega a lista de canais únicos do banco """
    query = "SELECT DISTINCT name FROM channels;"
    df = pd.read_sql(query, engine)
    return df['name'].tolist()

@st.cache_data
def carregar_dados_vendas_geral(data_inicio, data_fim, canais_selecionados):
    """ (ABA 1) Carrega os dados de vendas com base nos filtros """
    if not canais_selecionados:
        return pd.DataFrame(columns=['dia', 'canal', 'total_vendas', 'faturamento_total']) 

    if len(canais_selecionados) == 1:
        canais_filtro_sql = f"('{canais_selecionados[0]}')"
    else:
        canais_filtro_sql = tuple(canais_selecionados)

    query = f"""
    SELECT
        DATE(s.created_at) as dia,
        ch.name as canal,
        COUNT(s.id) as total_vendas,
        SUM(s.total_amount) as faturamento_total
    FROM sales s
    JOIN channels ch ON ch.id = s.channel_id
    WHERE s.sale_status_desc = 'COMPLETED'
      AND DATE(s.created_at) BETWEEN '{data_inicio}' AND '{data_fim}'
      AND ch.name IN {canais_filtro_sql}
    GROUP BY dia, canal
    ORDER BY dia, canal;
    """
    df = pd.read_sql(query, engine)
    return df

@st.cache_data
def carregar_top_produtos(canal, dia_semana, turno):
    """ (ABA 2) Carrega o ranking de produtos vendidos """
    
    dia_semana_sql = DIAS_SEMANA_MAP[dia_semana]
    hora_inicio_sql, hora_fim_sql = TURNOS_MAP[turno]
    
    query = f"""
    SELECT
        p.name as produto,
        COUNT(ps.id) as total_vendido
    FROM product_sales ps
    JOIN sales s ON ps.sale_id = s.id
    JOIN products p ON ps.product_id = p.id
    JOIN channels ch ON s.channel_id = ch.id
    WHERE s.sale_status_desc = 'COMPLETED'
      AND ch.name = '{canal}'
      AND EXTRACT(DOW FROM s.created_at) = {dia_semana_sql}
      AND EXTRACT(HOUR FROM s.created_at) >= {hora_inicio_sql}
      AND EXTRACT(HOUR FROM s.created_at) < {hora_fim_sql}
    GROUP BY p.name
    ORDER BY total_vendido DESC
    LIMIT 10;
    """
    df = pd.read_sql(query, engine)
    return df

@st.cache_data
def carregar_dados_entrega(data_inicio, data_fim):
    """ (ABA 3) Carrega os dados de tempo de entrega """
    
    query = f"""
    SELECT
        EXTRACT(DOW FROM created_at) as dia_semana_num,
        EXTRACT(HOUR FROM created_at) as hora_dia,
        AVG(delivery_seconds) / 60.0 as tempo_medio_min
    FROM sales
    WHERE sale_status_desc = 'COMPLETED'
      AND delivery_seconds IS NOT NULL
      AND DATE(created_at) BETWEEN '{data_inicio}' AND '{data_fim}'
    GROUP BY dia_semana_num, hora_dia;
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        return pd.DataFrame(columns=['dia_semana', 'turno', 'tempo_medio_min'])
    
    # Mapeia os números de volta para os nomes dos dias/turnos (em Python)
    dia_semana_map_inv = {v: k for k, v in DIAS_SEMANA_MAP.items()}
    df['dia_semana'] = df['dia_semana_num'].map(dia_semana_map_inv)
    
    def map_turno(hora):
        hora = int(hora)
        if 6 <= hora < 11:
            return "Manhã (06-11h)"
        elif 11 <= hora < 15:
            return "Almoço (11-15h)"
        elif 15 <= hora < 19:
            return "Tarde (15-19h)"
        elif 19 <= hora < 23:
            return "Jantar (19-23h)"
        else: # 0-5 e 23
            return "Madrugada (00-06h)"

    df['turno'] = df['hora_dia'].apply(map_turno)
    
    df_agrupado = df.groupby(['dia_semana', 'turno'])['tempo_medio_min'].mean().reset_index()
    
    df_agrupado['dia_semana_num'] = df_agrupado['dia_semana'].map(DIAS_SEMANA_MAP)
    df_agrupado = df_agrupado.sort_values(by='dia_semana_num').drop(columns='dia_semana_num')
    
    return df_agrupado


# --- TÍTULO PRINCIPAL ---
st.title("🍔 Dashboard de Vendas - Nola Analytics")
st.markdown("Bem-vinda, Maria! Use as abas e filtros para explorar seus dados.")

# --- CARREGA DADOS GLOBAIS (PARA FILTROS) ---
try:
    lista_de_canais = carregar_canais()
except Exception as e:
    st.error(f"Erro fatal ao conectar ao banco: {e}")
    st.info("Verifique se o container 'postgres' do Docker está rodando.")
    st.stop()

# =====================================================================
# --- BARRA LATERAL DE FILTROS (SIDEBAR) ---
# Filtros Globais que afetam todas as abas
# =====================================================================

st.sidebar.header("Filtros Globais")

# Filtro de Data
data_fim_default = datetime.date(2025, 10, 31)
data_inicio_default = datetime.date(2025, 10, 1)

data_selecionada = st.sidebar.date_input(
    "Selecione o Período",
    (data_inicio_default, data_fim_default),
    min_value=datetime.date(2025, 1, 1),
    max_value=datetime.date(2025, 12, 31),
    key="data_filtro_global" # Chave única
)

if len(data_selecionada) == 2:
    data_inicio, data_fim = data_selecionada
else:
    data_inicio = data_selecionada[0]
    data_fim = data_selecionada[0]

# Filtro de Múltipla Escolha para Canais
canais_selecionados = st.sidebar.multiselect(
    "Selecione os Canais",
    options=lista_de_canais,
    default=lista_de_canais,
    key="canal_filtro_global" # Chave única
)

# --- CRIAÇÃO DAS ABAS ---
tab1, tab2, tab3 = st.tabs(["Visão Geral", "Análise de Produtos", "Análise Operacional"])

# --- CONTEÚDO DA ABA 1: VISÃO GERAL ---
with tab1:
    st.header("Visão Geral do Faturamento")
    
    if not canais_selecionados:
        st.error("Por favor, selecione pelo menos um canal na barra lateral.")
    else:
        df_vendas = carregar_dados_vendas_geral(data_inicio, data_fim, canais_selecionados)
        
        st.subheader("Visão Geral do Período")
        
        # ==================================================
        # AQUI ESTAVA O BUG (LINHA 103 DO ERRO ORIGINAL)
        # Adicionado .sum() ao final
        # ==================================================
        total_faturamento = df_vendas['faturamento_total'].sum()
        total_vendas = df_vendas['total_vendas'].sum()
        ticket_medio = total_faturamento / total_vendas if total_vendas > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Faturamento Total", f"R$ {total_faturamento:,.2f}")
        col2.metric("Total de Vendas", f"{total_vendas:,}")
        col3.metric("Ticket Médio", f"R$ {ticket_medio:,.2f}")
        
        st.subheader("Faturamento por Dia (Agrupado por Canal)")
        df_pivot = df_vendas.pivot_table(
            index='dia', 
            columns='canal', 
            values='faturamento_total',
            aggfunc='sum'
        ).fillna(0)
        st.bar_chart(df_pivot)

        st.subheader(f"Dados Detalhados ({data_inicio} a {data_fim})")
        st.dataframe(df_vendas)

# --- CONTEÚDO DA ABA 2: ANÁLISE DE PRODUTOS ---
with tab2:
    st.header("Análise Customizada de Produtos")
    st.markdown("Responda: 'Qual produto vende mais...?'")
    
    col1_prod, col2_prod, col3_prod = st.columns(3)
    
    with col1_prod:
        canal_prod = st.selectbox(
            "Selecione o Canal",
            options=lista_de_canais,
            index=lista_de_canais.index("iFood")
        )
        
    with col2_prod:
        dia_semana_prod = st.selectbox(
            "Selecione o Dia da Semana",
            options=DIAS_SEMANA_LISTA,
            index=4 # Padrão 'Quinta'
        )
        
    with col3_prod:
        turno_prod = st.selectbox(
            "Selecione o Turno",
            options=TURNOS_LISTA,
            index=3 # Padrão 'Jantar'
        )
        
    st.markdown("---")
    st.subheader(f"Top 10 Produtos - {canal_prod}, {dia_semana_prod}, {turno_prod}")
    
    df_top_produtos = carregar_top_produtos(canal_prod, dia_semana_prod, turno_prod)
    
    col1_res, col2_res = st.columns([1, 1])
    with col1_res:
        st.bar_chart(df_top_produtos.set_index('produto')['total_vendido'])
    
    with col2_res:
        st.dataframe(df_top_produtos)

# --- CONTEÚDO DA ABA 3: ANÁLISE OPERACIONAL ---
with tab3:
    st.header("Análise Operacional de Tempo de Entrega")
    st.markdown("Onde está o gargalo? (Tempo médio em minutos)")
    
    # Usa os filtros globais da barra lateral
    st.info(f"Mostrando dados para o período de {data_inicio} a {data_fim}")
    
    df_entrega = carregar_dados_entrega(data_inicio, data_fim)
    
    if df_entrega.empty:
        st.warning("Não há dados de entrega para o período selecionado.")
    else:
        df_pivot_entrega = df_entrega.pivot_table(
            index='turno',
            columns='dia_semana',
            values='tempo_medio_min'
        ).fillna(0)
        
        # Garante a ordem correta das colunas
        df_pivot_entrega = df_pivot_entrega.reindex(columns=DIAS_SEMANA_LISTA, fill_value=0)
        # Garante a ordem correta das linhas
        df_pivot_entrega = df_pivot_entrega.reindex(index=TURNOS_LISTA, fill_value=0)
        
        st.subheader("Tempo Médio de Entrega (Minutos) por Turno e Dia da Semana")
        
        # Mostra o "heatmap" com cores
        st.dataframe(
            df_pivot_entrega.style.background_gradient(cmap='Reds').format("{:.0f}")
        )
        
        st.subheader("Gráfico: Piores Dias/Turnos")
        df_grafico_entrega = df_entrega.rename(columns={'tempo_medio_min': 'Tempo Médio (min)'})
        
        st.bar_chart(
            df_grafico_entrega,
            x='dia_semana',
            y='Tempo Médio (min)',
            color='turno'
        )