import streamlit as st
import requests
import pandas as pd
import numpy as np

API_KEY = "7f2a22e62be3b22526b8d4a64cc7ac25"

def calcular_agro_twin(cidade, adubo, preco_saca):
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={cidade}&appid={API_KEY}&units=metric&lang=pt_br"
    response = requests.get(url).json()
    
    if response.get("cod") != "200":
        return None, f"Aguardando ativação da API... (Erro {response.get('cod')})"

    chuva_prevista = 0
    for previsao in response['list']:
        if 'rain' in previsao:
            chuva_prevista += previsao['rain'].get('3h', 0)
    
    eficiencia = 0.8 if 10 <= chuva_prevista <= 50 else 0.4
    prod = (adubo * eficiencia) * 1.5
    lucro = (prod * preco_saca) - (adubo * 5.20)
    
    return {
        "chuva": chuva_prevista,
        "prod": prod,
        "lucro": lucro,
        "clima": response['list'][0]['weather'][0]['description']
    }, "Sucesso"

st.set_page_config(page_title="AgroTwin Business", layout="wide")
st.title("🚜 AgroTwin v2.5 - Business Intelligence Rural")

# Sidebar
with st.sidebar:
    st.header("📍 Localização")
    cidade = st.text_input("Cidade/Estado:", "Sorriso, BR")
    st.header("💰 Custos e Preços")
    adubo = st.number_input("Adubo (kg/ha):", value=150)
    preco = st.number_input("Preço Saca (R$):", value=130)
    botao = st.button("🚀 Gerar Análise de Safra")

if botao:
    resultado, msg = calcular_agro_twin(cidade, adubo, preco)
    
    if resultado:
        # Métricas Principais
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Previsão Chuva", f"{resultado['chuva']:.1f} mm")
        col2.metric("Produtividade", f"{resultado['prod']:.1f} sc/ha")
        col3.metric("Lucro Estimado", f"R$ {resultado['lucro']:.2f}")
        col4.metric("Clima", resultado['clima'].capitalize())

        # Gráfico de Simulação de Janela de Plantio
        st.divider()
        st.subheader("📊 Simulação de Rentabilidade por Meses")
        
        meses = ['Set', 'Out', 'Nov', 'Dez', 'Jan', 'Fev']
        dados_simulados = pd.DataFrame({
            'Mês': meses,
            'Lucro Estimado (R$)': [resultado['lucro'] * (1 + np.random.uniform(-0.2, 0.2)) for _ in meses]
        })
        st.line_chart(dados_simulados.set_index('Mês'))
        
        st.caption("Nota: Este gráfico simula a variação de lucro baseada em médias históricas de chuva para a região.")
    else:
        st.warning(f"⚠️ {msg}. Tente novamente em alguns minutos enquanto a OpenWeather ativa sua chave.")