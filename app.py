import streamlit as st
import math

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Calculadora de Telhados Pro",
    page_icon="🏠",
    layout="centered"
)

# --- 1. BANCO DE DADOS (Com Dimensões Úteis) ---
# larg_util: Largura efetiva cobrindo o telhado (já descontando sobreposição lateral)
# comp_util: Comprimento efetivo cobrindo o telhado (já descontando sobreposição longitudinal)
DB_TELHAS = {
    # --- BRASILIT ---
    "Brasilit 5mm (2.44 x 1.10m)": {
        "larg_util": 1.05,  # 1.10 - 0.05 de sobreposição
        "comp_util": 2.29,  # 2.44 - 0.15 de sobreposição (inclinação > 10 graus)
        "peso_kg": 27.1,
        "rendimento_cumeeira": 0.95
    },
    "Brasilit 5mm (2.44 x 0.92m)": {
        "larg_util": 0.87,  # 0.92 - 0.05
        "comp_util": 2.29,
        "peso_kg": 22.7,
        "rendimento_cumeeira": 1.15
    },

    # --- INFIBRA ---
    "INFIBRA 5mm (2.44 x 1.10m)": {
        "larg_util": 1.05,
        "comp_util": 2.29,
        "peso_kg": 28.6,
        "rendimento_cumeeira": 0.95
    },
    "INFIBRA 5mm (2.44 x 0.92m)": {
        "larg_util": 0.87,
        "comp_util": 2.29,
        "peso_kg": 24.0,
        "rendimento_cumeeira": 1.15
    },
    "INFIBRA 5mm (1.83 x 0.92m)": {
        "larg_util": 0.87,
        "comp_util": 1.69,  # 1.83 - 0.14
        "peso_kg": 18.0,
        "rendimento_cumeeira": 1.15
    },
}


# --- 2. CÁLCULO DISCRETO (Peça a Peça) ---
def calcular_exato(largura_chao, comprimento_chao, tipo_telha, inclinacao, sentido_caida, tipo_telhado):
    dados = DB_TELHAS[tipo_telha]

    # Define quem é a base do telhado (onde vão as colunas) e quem é a caída (linhas)
    # Se a água cai no sentido da LARGURA (Frente), então a 'Caída' corre ao longo do Comprimento.
    # Se a água cai no sentido do COMPRIMENTO (Lateral), então a 'Caída' corre ao longo da Largura.

    if sentido_caida == "Caindo para a Frente/Fundo (Sentido do Comprimento)":
        dimensao_base = largura_chao  # As telhas ficam lado a lado na largura
        dimensao_caida = comprimento_chao
    else:  # "Caindo para as Laterais (Sentido da Largura)"
        dimensao_base = comprimento_chao
        dimensao_caida = largura_chao

    # Ajuste para 2 Águas (divide a dimensão da caída por 2)
    if tipo_telhado == "2 Águas":
        dimensao_caida = dimensao_caida / 2

    # 1. Pitágoras para achar o comprimento real da rampa (escorregador da água)
    fator_inclinacao = math.sqrt(1 + (inclinacao / 100) ** 2)
    comprimento_rampa = dimensao_caida * fator_inclinacao

    # Adiciona beiral (ex: 30cm) na rampa? Vamos deixar opcional ou fixo zero por enquanto
    # comprimento_rampa += 0.0

    # 2. Cálculo de Linhas e Colunas (O PULO DO GATO)
    # math.ceil arredonda para cima (ex: 4.1 vira 5 telhas)
    qtd_colunas = math.ceil(dimensao_base / dados['larg_util'])
    qtd_linhas = math.ceil(comprimento_rampa / dados['comp_util'])

    # Total de Telhas
    total_telhas = qtd_colunas * qtd_linhas

    # Se for 2 águas, multiplica tudo por 2
    if tipo_telhado == "2 Águas":
        total_telhas = total_telhas * 2

    # Cumeeiras
    qtd_cumeeiras = 0
    if tipo_telhado == "2 Águas":
        # Cumeeira vai na dimensão da base
        qtd_cumeeiras = math.ceil(dimensao_base * dados['rendimento_cumeeira'])

    return {
        "total_telhas": total_telhas,
        "colunas": qtd_colunas,
        "linhas": qtd_linhas,
        "comprimento_rampa": comprimento_rampa,
        "peso_total": total_telhas * dados["peso_kg"],
        "qtd_cumeeiras": qtd_cumeeiras
    }


# --- 3. INTERFACE ---
st.title("👷‍♂️ Mestre de Obras AI")
st.markdown("### Calculadora de Montagem (Peça a Peça)")

with st.sidebar:
    st.header("1. Geometria")
    largura = st.number_input("Largura (Frente) em metros", value=5.0, step=0.5)
    comprimento = st.number_input("Comprimento (Lateral) em metros", value=8.0, step=0.5)

    st.markdown("---")
    st.header("2. Direção da Água")
    # Aqui o usuário simula o giro do telhado
    tipo_telhado = st.radio("Tipo:", ["1 Água", "2 Águas"])

    sentido = st.radio("Sentido do Caimento:",
                       ["Caindo para a Frente/Fundo (Sentido do Comprimento)",
                        "Caindo para as Laterais (Sentido da Largura)"])

    st.info(f"💡 Dica: Mude o 'Sentido' acima para ver a mágica do 24 vs 25 telhas.")

    st.markdown("---")
    st.header("3. Material")
    # Filtra apenas fibrocimento para esse exemplo avançado
    opcoes = list(DB_TELHAS.keys())
    tipo = st.selectbox("Telha", options=opcoes, index=3)  # Padrão Infibra 0.92
    inclinacao = st.slider("Inclinação (%)", 10, 50, 30)

if st.button("🔨 Calcular Paginação", type="primary"):
    res = calcular_exato(largura, comprimento, tipo, inclinacao, sentido, tipo_telhado)

    # Resultados em destaque
    c1, c2, c3 = st.columns(3)
    c1.metric("Total de Telhas", f"{res['total_telhas']} un")
    c2.metric("Montagem", f"{res['linhas']} filas x {res['colunas']} colunas")
    if tipo_telhado == "2 Águas":
        c2.caption("(por água)")
    c3.metric("Peso Total", f"{res['peso_total']:.0f} kg")

    st.success(f"✅ Cálculo Exato: {res['total_telhas']} telhas (sem contar quebras).")

    # Explicação Visual (Opcional)
    with st.expander("🔎 Entenda o Cálculo (Por que deu esse valor?)"):
        dados = DB_TELHAS[tipo]
        st.write(f"**Dimensão da Telha:** {tipo}")
        st.write(f"**Largura Útil:** {dados['larg_util']}m | **Comprimento Útil:** {dados['comp_util']}m")
        st.write("---")
        st.write(f"1. **Rampa (Caída):** O telhado inclinado tem **{res['comprimento_rampa']:.2f}m** de comprimento.")
        st.write(
            f"2. **Linhas (Subindo):** {res['comprimento_rampa']:.2f}m / {dados['comp_util']}m = {res['comprimento_rampa'] / dados['comp_util']:.2f} → Arredonda para **{res['linhas']}** telhas sobrepostas.")

        base_calc = largura if sentido == "Caindo para a Frente/Fundo (Sentido do Comprimento)" else comprimento
        st.write(
            f"3. **Colunas (Lado a Lado):** {base_calc:.2f}m / {dados['larg_util']}m = {base_calc / dados['larg_util']:.2f} → Arredonda para **{res['colunas']}** telhas lado a lado.")

        conta = f"{res['linhas']} x {res['colunas']}"
        if tipo_telhado == "2 Águas":
            conta = f"({conta}) x 2 lados"
        st.write(f"4. **Total:** {conta} = **{res['total_telhas']}**")

    if res['qtd_cumeeiras'] > 0:
        st.warning(f"🔺 Não esqueça das **{res['qtd_cumeeiras']} Cumeeiras** para o acabamento.")