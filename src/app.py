import streamlit as st
from data_loader import load_data
from assistant import answer_question

st.set_page_config(
    page_title="HealthData IA",
    page_icon="🏥",
    layout="centered",
)

st.title("🏥 HealthData IA")
st.caption("Assistente para análise de indicadores operacionais hospitalares")

atendimentos, faturamento, indicadores = load_data()

with st.sidebar:
    st.header("Sobre o projeto")
    st.write(
        "Protótipo educacional com dados totalmente fictícios. "
        "O assistente não realiza diagnóstico ou recomendação clínica."
    )
    st.metric("Atendimentos", f"{len(atendimentos):,}".replace(",", "."))
    st.metric("Setores", atendimentos["setor"].nunique())
    st.metric("Convênios", atendimentos["convenio"].nunique())

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ex.: Qual setor teve mais atendimentos?")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    response = answer_question(question, atendimentos, faturamento)
    st.session_state.messages.append({"role": "assistant", "content": response})

    with st.chat_message("assistant"):
        st.markdown(response)

st.divider()
st.subheader("Indicadores da base")

col1, col2, col3 = st.columns(3)
col1.metric("Atendimentos", f"{len(atendimentos):,}".replace(",", "."))
col2.metric("Média diária", f"{atendimentos.groupby('data').size().mean():.2f}")
col3.metric("Faturamento", f"R$ {atendimentos['valor_faturamento'].sum():,.0f}".replace(",", "X").replace(".", ",").replace("X", "."))
