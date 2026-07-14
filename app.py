import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime, timedelta

# Configuração da página
st.set_page_config(page_title="Performance SDRs - FM Growth", page_icon="🚀", layout="wide", initial_sidebar_state="collapsed")

# Estilos CSS
st.markdown("""
<style>
    [data-testid="collapsedControl"] {
        display: none;
    }
    .metric-card {
        background-color: #1E1E1E;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
        color: #00FF7F;
    }
    .metric-label {
        font-size: 1rem;
        color: #B0C4DE;
    }
</style>
""", unsafe_allow_html=True)

# Caminho do Arquivo (Agora usando CSV mockado)
FILE_PATH = "dados_lancamentos.csv"

# Login
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🔒 Acesso Restrito - FM Growth")
        st.write("Insira a senha para acessar o painel.")
        password = st.text_input("Senha", type="password")
        if st.button("Entrar"):
            if password == "FMG@2026":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Senha incorreta!")
    st.stop()

# Mostrar sidebar após login
st.markdown("""
<style>
    [data-testid="collapsedControl"] {
        display: block;
    }
</style>
""", unsafe_allow_html=True)


# Função para carregar dados
@st.cache_data(ttl=2) 
def carregar_dados():
    if not os.path.exists(FILE_PATH):
        # Se não existir, retorna df vazio com as colunas corretas
        return pd.DataFrame(columns=['Data', 'SDR', 'Cliente', 'Leads_Novos', 'Leads_Curso', 'Ligacoes', 'WhatsApp', 'Atividades_Total', 'Agendamentos', 'Reagendamentos', 'Matriculas'])
    
    df = pd.read_csv(FILE_PATH)
    # Garantir que a coluna Data seja interpretada como data para filtros
    df['Data'] = pd.to_datetime(df['Data'], errors='coerce')
    return df

df = carregar_dados()

sdrs_unicos = sorted(df['SDR'].dropna().unique().tolist()) if not df.empty else ["Amanda", "Aline", "Ana Line", "Alexsandra"]
clientes_unicos = sorted(df['Cliente'].dropna().unique().tolist()) if not df.empty else ["UCAM", "Supera", "Happy Rio", "Blindar"]

# Navegação
st.sidebar.title("🚀 FM Growth")
st.sidebar.markdown("---")
menu = st.sidebar.radio("Navegação", ["✏️ Lançamento Diário", "📊 Dashboard de Desempenho"])

if menu == "✏️ Lançamento Diário":
    st.title("✏️ Lançamento de Atividades do Dia")
    st.write("Preencha o formulário abaixo com os resultados diários.")
    
    # Colocar a seleção do SDR fora do form para atualizar o painel inferior automaticamente
    sdr_selecionado = st.selectbox("Selecione seu Perfil (SDR)", sdrs_unicos)
    
    with st.form("form_lancamento"):
        col1, col3 = st.columns(2)
        with col1:
            data_lancamento = st.date_input("Data do Lançamento")
        with col3:
            cliente_selecionado = st.selectbox("Escola/Cliente", clientes_unicos)
            
        st.markdown("### Métricas")
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        with col_m1:
            leads_novos = st.number_input("Leads Novos", min_value=0, value=0, step=1)
            leads_curso = st.number_input("Leads em Curso", min_value=0, value=0, step=1)
        with col_m2:
            ligacoes = st.number_input("Ligações", min_value=0, value=0, step=1)
            whatsapp = st.number_input("WhatsApp (Envios)", min_value=0, value=0, step=1)
        with col_m3:
            agendamentos = st.number_input("Agendamentos", min_value=0, value=0, step=1)
            reagendamentos = st.number_input("Reagendamentos", min_value=0, value=0, step=1)
        with col_m4:
            matriculas = st.number_input("Matrículas", min_value=0, value=0, step=1)
            
        submit_btn = st.form_submit_button("💾 Salvar Resultados")
        
        if submit_btn:
            novo_registro = {
                'Data': data_lancamento.strftime("%Y-%m-%d"),
                'SDR': sdr_selecionado,
                'Cliente': cliente_selecionado,
                'Leads_Novos': leads_novos,
                'Leads_Curso': leads_curso,
                'Ligacoes': ligacoes,
                'WhatsApp': whatsapp,
                'Atividades_Total': ligacoes + whatsapp,
                'Agendamentos': agendamentos,
                'Reagendamentos': reagendamentos,
                'Matriculas': matriculas
            }
            
            df_novo = pd.DataFrame([novo_registro])
            
            if os.path.exists(FILE_PATH):
                df_existente = pd.read_csv(FILE_PATH)
                df_final = pd.concat([df_existente, df_novo], ignore_index=True)
            else:
                df_final = df_novo
                
            df_final.to_csv(FILE_PATH, index=False)
            st.success(f"Resultados de {sdr_selecionado} para {cliente_selecionado} salvos com sucesso no CSV!")
            carregar_dados.clear()
            st.rerun()

    # --- NOVO: RESUMO DOS ÚLTIMOS 15 DIAS ---
    st.markdown("---")
    st.markdown(f"### 🕒 Seus lançamentos recentes ({sdr_selecionado}) - Últimos 15 dias")
    
    if not df.empty:
        # Pega a data atual e diminui 15 dias
        limite_data = datetime.now() - timedelta(days=15)
        
        # Filtra pelo SDR selecionado e pela data
        df_historico = df[(df['SDR'] == sdr_selecionado) & (df['Data'] >= limite_data)]
        
        if not df_historico.empty:
            # Ordena do mais recente para o mais antigo e formata a data para exibição
            df_historico = df_historico.sort_values(by='Data', ascending=False)
            df_historico['Data'] = df_historico['Data'].dt.strftime('%d/%m/%Y')
            
            # Mostra uma tabela resumida apenas com as colunas relevantes
            cols_mostrar = ['Data', 'Cliente', 'Ligacoes', 'WhatsApp', 'Agendamentos', 'Matriculas']
            st.dataframe(df_historico[cols_mostrar], use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum lançamento encontrado para este SDR nos últimos 15 dias.")

elif menu == "📊 Dashboard de Desempenho":
    if df.empty:
        st.warning("Ainda não há dados no sistema.")
        st.stop()
        
    st.sidebar.markdown("### Filtros do Dashboard")
    # Filtro de período por mês/ano simplificado para o mock
    df['Mes_Ano'] = df['Data'].dt.strftime('%m/%Y')
    periodos_unicos = sorted(df['Mes_Ano'].dropna().unique().tolist())
    periodo_selecionado = st.sidebar.multiselect("Filtrar Mês/Ano", periodos_unicos, default=periodos_unicos)
    sdr_filtro = st.sidebar.multiselect("Filtrar SDR(s)", sdrs_unicos, default=sdrs_unicos)

    df_filtrado = df[(df['SDR'].isin(sdr_filtro)) & (df['Mes_Ano'].isin(periodo_selecionado))]

    st.title("📊 Painel de Desempenho")
    st.markdown("Acompanhamento geral de métricas e conversões da equipe.")

    if df_filtrado.empty:
        st.info("Nenhum dado encontrado com os filtros atuais.")
        st.stop()

    # Métricas Principais
    st.markdown("### 🏆 Visão Geral (Agregada)")
    col1, col2, col3, col4 = st.columns(4)

    total_ligacoes = int(df_filtrado['Ligacoes'].sum())
    total_whats = int(df_filtrado['WhatsApp'].sum())
    total_agendamentos = int(df_filtrado['Agendamentos'].sum())
    total_matriculas = int(df_filtrado['Matriculas'].sum())

    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_ligacoes}</div><div class="metric-label">📞 Total de Ligações</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_whats}</div><div class="metric-label">💬 Envios WhatsApp</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_agendamentos}</div><div class="metric-label">📅 Agendamentos</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{total_matriculas}</div><div class="metric-label">🎯 Matrículas Fechadas</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Gráficos
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.markdown("#### 📈 Ligações x WhatsApp por SDR")
        df_ativ = df_filtrado.groupby('SDR')[['Ligacoes', 'WhatsApp']].sum().reset_index()
        fig_ativ = px.bar(df_ativ, x='SDR', y=['Ligacoes', 'WhatsApp'], barmode='group', 
                          color_discrete_sequence=['#00FF7F', '#1E90FF'])
        fig_ativ.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color="white")
        st.plotly_chart(fig_ativ, use_container_width=True)

    with col_g2:
        st.markdown("#### 🎯 Agendamentos x Matrículas por SDR")
        df_conv = df_filtrado.groupby('SDR')[['Agendamentos', 'Matriculas']].sum().reset_index()
        fig_conv = px.bar(df_conv, x='SDR', y=['Agendamentos', 'Matriculas'], barmode='group',
                          color_discrete_sequence=['#FFD700', '#FF6347'])
        fig_conv.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color="white")
        st.plotly_chart(fig_conv, use_container_width=True)

    st.markdown("---")
    st.markdown("### 📋 Detalhamento por Cliente")
    df_detalhe = df_filtrado.groupby(['SDR', 'Cliente']).sum(numeric_only=True).reset_index()
    st.dataframe(df_detalhe, use_container_width=True)
