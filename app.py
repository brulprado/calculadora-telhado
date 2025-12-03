import streamlit as st
import math

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Calculadora Técnica - Laranjal & Infibra",
    page_icon="🏗️",
    layout="centered"
)

# --- 1. BANCO DE DADOS TÉCNICO ---
DB_TELHAS = {
    # --- INFIBRA (Fibrocimento) ---
    "INFIBRA 5mm (2.44 x 1.10m)": {
        "tipo": "fibro",
        "larg_util": 1.05,
        "comp_util": 2.29,
        "peso_kg": 28.6,
        # Cumeeira 0.92m Infibra (Útil aprox 0.87m devido a sobreposição)
        "fator_cumeeira": 1.15
    },
    "INFIBRA 5mm (2.44 x 0.92m)": {
        "tipo": "fibro",
        "larg_util": 0.87,
        "comp_util": 2.29,
        "peso_kg": 24.0,
        "fator_cumeeira": 1.15
    },
    "INFIBRA 5mm (1.83 x 0.92m)": {
        "tipo": "fibro",
        "larg_util": 0.87,
        "comp_util": 1.69,
        "peso_kg": 18.0,
        "fator_cumeeira": 1.15
    },

    # --- LARANJAL (Cerâmica) ---
    "Laranjal - Portuguesa": {
        "tipo": "ceramica",
        "pecas_m2": 17,  # Média de mercado
        "peso_kg": 2.4,
        "fator_cumeeira": 3.0,  # ~3 peças por metro linear
        "galga_media": 0.33,  # Espaçamento entre ripas (m)
        "dist_caibro": 0.50  # Espaçamento entre caibros (m)
    },
    "Laranjal - Romana": {
        "tipo": "ceramica",
        "pecas_m2": 16,
        "peso_kg": 2.5,
        "fator_cumeeira": 3.0,
        "galga_media": 0.32,
        "dist_caibro": 0.50
    }
}


# --- 2. CÁLCULOS DE ENGENHARIA ---
def calcular_projeto(largura_chao, comprimento_chao, nome_telha, inclinacao, sentido_caida, tipo_telhado, madeira_viga):
    dados = DB_TELHAS[nome_telha]

    # A. Definição da Geometria (Base vs Caída)
    if sentido_caida == "Caindo para a Frente/Fundo (Sentido do Comprimento)":
        dimensao_base = largura_chao  # Onde as telhas se alinham lado a lado
        dimensao_caida = comprimento_chao  # Onde a água corre
    else:
        dimensao_base = comprimento_chao
        dimensao_caida = largura_chao

    if tipo_telhado == "2 Águas":
        dimensao_caida = dimensao_caida / 2

    # B. Comprimento da Rampa (Hipotenusa)
    fator_inclinacao = math.sqrt(1 + (inclinacao / 100) ** 2)
    comprimento_rampa = dimensao_caida * fator_inclinacao

    # C. Cálculo de Telhas
    if dados["tipo"] == "fibro":
        # Cálculo discreto (Peça a peça)
        cols = math.ceil(dimensao_base / dados['larg_util'])
        rows = math.ceil(comprimento_rampa / dados['comp_util'])
        total_telhas = cols * rows
    else:
        # Cálculo por m² (Cerâmica)
        area_total = (dimensao_base * comprimento_rampa)
        total_telhas = math.ceil(area_total * dados["pecas_m2"] * 1.05)  # +5% de quebra

    if tipo_telhado == "2 Águas":
        total_telhas = total_telhas * 2
        area_real = (dimensao_base * comprimento_rampa) * 2
    else:
        area_real = dimensao_base * comprimento_rampa

    # D. Cumeeiras
    qtd_cumeeiras = 0
    if tipo_telhado == "2 Águas":
        # A cumeeira vai no topo, ao longo da dimensão base
        qtd_cumeeiras = math.ceil(dimensao_base * dados['fator_cumeeira'])

    # E. Cálculo de Madeiramento (Estimativa)
    madeira = {
        "ripas_5x2": 0,
        "caibros_5x5": 0,
        "vigas_tercas": 0,
        "tipo_viga": madeira_viga
    }

    # E1. Terças/Vigas (Sustentação Principal)
    # Considera uma terça a cada 1.5m de caimento (padrão médio)
    qtd_linhas_tercas = math.ceil(comprimento_rampa / 1.5) + 1  # +1 para o beiral/topo
    comprimento_tercas = qtd_linhas_tercas * dimensao_base
    if tipo_telhado == "2 Águas":
        comprimento_tercas = comprimento_tercas * 2
    madeira["vigas_tercas"] = math.ceil(comprimento_tercas)

    # E2. Caibros e Ripas
    if dados["tipo"] == "ceramica":
        # Caibros (Descem a rampa) a cada 50cm
        qtd_caibros = math.ceil(dimensao_base / dados["dist_caibro"]) + 1
        total_caibros = qtd_caibros * comprimento_rampa

        # Ripas (Cruzam a rampa) a cada "galga"
        qtd_ripas = math.ceil(comprimento_rampa / dados["galga_media"])
        total_ripas = qtd_ripas * dimensao_base

        if tipo_telhado == "2 Águas":
            total_caibros *= 2
            total_ripas *= 2

        madeira["caibros_5x5"] = math.ceil(total_caibros)
        madeira["ripas_5x2"] = math.ceil(total_ripas)

    else:
        # Fibrocimento: Geralmente apoia direto na Terça ou em Caibros 5x5 espaçados
        # Vamos calcular Caibros 5x5 como apoio secundário (a cada 1.0m)
        qtd_apoios = math.ceil(dimensao_base / 1.0) + 1
        total_apoios = qtd_apoios * comprimento_rampa
        if tipo_telhado == "2 Águas":
            total_apoios *= 2
        madeira["caibros_5x5"] = math.ceil(total_apoios)
        # Fibrocimento não costuma usar ripa 5x2, usa a própria estrutura

    return {
        "total_telhas": total_telhas,
        "qtd_cumeeiras": qtd_cumeeiras,
        "peso_total": total_telhas * dados["peso_kg"],
        "area_real": area_real,
        "madeiramento": madeira
    }


# --- 3. INTERFACE ---
st.title("🏗️ Calculadora Técnica")
st.markdown("### Laranjal & Infibra")

col_input1, col_input2 = st.columns(2)

with col_input1:
    st.header("1. Espaço")
    largura = st.number_input("Largura (m)", value=6.0, step=0.5)
    comprimento = st.number_input("Comprimento (m)", value=10.0, step=0.5)
    tipo_telhado = st.radio("Tipo:", ["1 Água", "2 Águas"])

with col_input2:
    st.header("2. Especificações")
    tipo = st.selectbox("Telha / Marca", list(DB_TELHAS.keys()))
    inclinacao = st.slider("Inclinação (%)", 10, 50, 30)

    st.markdown("**Opções de Madeira (Eucalipto)**")
    # Seletor apenas para as vigas principais, o resto o sistema define
    opcao_viga = st.selectbox("Bitola das Vigas/Terças:",
                              ["Viga 11x05", "Viga 15x05", "Prancha 20x05", "Prancha 25x05", "Prancha 30x05"])

st.markdown("---")
sentido = st.radio("Sentido do Caimento da Água:",
                   ["Caindo para a Frente/Fundo (Sentido do Comprimento)",
                    "Caindo para as Laterais (Sentido da Largura)"], horizontal=True)

if st.button("📐 Calcular Materiais", type="primary"):
    res = calcular_projeto(largura, comprimento, tipo, inclinacao, sentido, tipo_telhado, opcao_viga)

    st.success("Cálculo realizado com sucesso!")

    # RESULTADOS
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Telhas", f"{res['total_telhas']} un")
    c2.metric("Área Coberta", f"{res['area_real']:.1f} m²")
    c3.metric("Carga Telhado", f"{res['peso_total']:.0f} kg")

    if res['qtd_cumeeiras'] > 0:
        if "Laranjal" in tipo:
            st.info(f"🧱 **Cumeeiras Cerâmica Laranjal:** {res['qtd_cumeeiras']} peças.")
        else:
            st.info(f"🏭 **Cumeeiras Infibra (0.92m - 15°):** {res['qtd_cumeeiras']} peças.")

    st.markdown("### 🪵 Estimativa de Madeiramento (Eucalipto)")
    m = res['madeiramento']

    col_mad1, col_mad2 = st.columns(2)

    with col_mad1:
        st.write(f"**Estrutura Principal ({m['tipo_viga']}):**")
        st.write(f"➡️ Aprox. **{m['vigas_tercas']} metros lineares**.")
        st.caption("Usado para Terças/Vigas de sustentação.")

    with col_mad2:
        if m['ripas_5x2'] > 0:
            st.write("**Ripas (05x02):**")
            st.write(f"➡️ Aprox. **{m['ripas_5x2']} metros lineares**.")

        if m['caibros_5x5'] > 0:
            st.write("**Caibros (05x05):**")
            st.write(f"➡️ Aprox. **{m['caibros_5x5']} metros lineares**.")

    st.warning(
        "⚠️ Nota: O madeiramento é uma estimativa geométrica baseada em espaçamento padrão. Sempre confirme os vãos com o carpinteiro para evitar 'barriga' no telhado.")