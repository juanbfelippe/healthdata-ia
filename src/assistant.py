import pandas as pd
import ollama

# Modelo local que será usado pelo Ollama.
MODEL = "llama3.2:3b"

OUT_OF_SCOPE = [
    "diagnóstico", "diagnostico", "medicamento", "remédio", "remedio",
    "tratamento", "prontuário", "prontuario", "sintoma",
    "doença", "doenca"
]


def money(value):
    return (
        f"R$ {value:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def build_context(df):
    """Calcula os principais indicadores que serão enviados ao Ollama."""

    por_setor = df.groupby("setor").size().sort_values(ascending=False)

    por_convenio = df.groupby("convenio").size().sort_values(ascending=False)

    por_tipo = (
        df.groupby("tipo_atendimento")
        .size()
        .sort_values(ascending=False)
    )

    por_dia = df.groupby("data").size().sort_values(ascending=False)

    faturamento_setor = (
        df.groupby("setor")["valor_faturamento"]
        .sum()
        .sort_values(ascending=False)
    )

    media_diaria = df.groupby("data").size().mean()

    setores = "\n".join(
        f"- {setor}: {quantidade} atendimentos"
        for setor, quantidade in por_setor.items()
    )

    convenios = "\n".join(
        f"- {convenio}: {quantidade} atendimentos"
        for convenio, quantidade in por_convenio.items()
    )

    tipos = "\n".join(
        f"- {tipo}: {quantidade} atendimentos"
        for tipo, quantidade in por_tipo.items()
    )

    dias = "\n".join(
        f"- {data}: {quantidade} atendimentos"
        for data, quantidade in por_dia.head(10).items()
    )

    faturamento = "\n".join(
        f"- {setor}: {money(valor)}"
        for setor, valor in faturamento_setor.items()
    )

    return f"""
CONTEXTO DO HEALTHDATA IA

Período analisado:
{df["data"].min()} até {df["data"].max()}

Total de atendimentos:
{len(df)}

Média diária de atendimentos:
{media_diaria:.2f}

Faturamento total:
{money(df["valor_faturamento"].sum())}

ATENDIMENTOS POR SETOR:
{setores}

ATENDIMENTOS POR CONVÊNIO:
{convenios}

ATENDIMENTOS POR TIPO:
{tipos}

10 DIAS COM MAIOR MOVIMENTO:
{dias}

FATURAMENTO POR SETOR:
{faturamento}

DADOS QUE NÃO EXISTEM NA BASE:
- Diagnósticos
- Medicamentos
- Prontuários
- Dados pessoais de pacientes
- Dados clínicos individuais
- Índice de satisfação
"""


def ask_ollama(question, context):
    """Envia a pergunta e os indicadores calculados para o modelo local."""

    system_prompt = """
Você é o HealthData IA, um assistente virtual para análise de
indicadores operacionais de uma unidade hospitalar.

REGRAS IMPORTANTES:

1. Responda somente usando o CONTEXTO fornecido.
2. Nunca invente números, datas ou informações.
3. Se a informação não estiver no contexto, diga:
   "Não tenho dados suficientes na base atual para responder."
4. INTERPRETAÇÃO DE TERMOS:
   - "movimento" significa quantidade de atendimentos quando a pergunta
     estiver relacionada ao volume de atendimento.
   - "volume" significa quantidade de atendimentos quando a pergunta
     estiver relacionada aos atendimentos.
   - "demanda" significa quantidade de atendimentos quando a pergunta
     estiver relacionada aos atendimentos.
   - "maior movimento" deve ser interpretado como "maior quantidade
     de atendimentos".
5. Não faça diagnóstico médico.
6. Não recomende medicamentos.
7. Não recomende tratamentos.
8. Não analise pacientes individualmente.
9. Não solicite dados pessoais.
10. Os dados são fictícios.
11. Responda em português do Brasil.
12. Seja claro e objetivo.
"""

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": f"""
{context}

PERGUNTA DO USUÁRIO:
{question}

Responda somente com base no contexto acima.
""",
            },
        ],
    )

    return response["message"]["content"].strip()


def answer_question(question, df, faturamento):
    """Função principal chamada pelo Streamlit."""

    q = question.lower().strip()
    # Perguntas sobre maior movimento/volume/demanda por setor.
    # O cálculo é feito pelo Pandas para garantir que o número apresentado
    # venha diretamente da base, e não seja estimado pelo modelo.
    if (
        "setor" in q
        and (
            "maior movimento" in q
            or "maior volume" in q
            or "maior demanda" in q
        )
    ):
        ranking = (
            df.groupby("setor")
            .size()
            .sort_values(ascending=False)
        )

        setor = ranking.index[0]
        quantidade = ranking.iloc[0]

        return (
            f"O setor que apresentou o maior movimento foi "
            f"{setor}, com {quantidade} atendimentos."
        )

    # Perguntas sobre o maior volume de atendimentos, mesmo usando
    # linguagem natural como "onde tivemos a maior quantidade".
    if (
        ("atendimento" in q or "atendimentos" in q)
        and (
            "maior" in q
            or "mais" in q
            or "maior quantidade" in q
        )
        and not ("convênio" in q or "convenio" in q)
        and not ("tipo" in q)
        and not ("setor" in q)
    ):
        ranking = df.groupby("setor").size().sort_values(ascending=False)
        setor = ranking.index[0]
        quantidade = ranking.iloc[0]
        return (
            f"O setor com maior quantidade de atendimentos foi "
            f"{setor}, com {quantidade} atendimentos."
        )

    # Maior convênio por quantidade de atendimentos.
    if (
        ("convênio" in q or "convenio" in q)
        and ("mais" in q or "maior" in q)
        and "atendimento" in q
    ):
        ranking = df.groupby("convenio").size().sort_values(ascending=False)
        convenio = ranking.index[0]
        quantidade = ranking.iloc[0]
        return (
            f"O convênio com mais atendimentos foi "
            f"{convenio}, com {quantidade} atendimentos."
        )

    # Tipo de atendimento mais frequente.
    if (
        "tipo" in q
        and ("mais frequente" in q or "mais" in q or "maior" in q)
        and "atendimento" in q
    ):
        ranking = (
            df.groupby("tipo_atendimento")
            .size()
            .sort_values(ascending=False)
        )
        tipo = ranking.index[0]
        quantidade = ranking.iloc[0]
        return (
            f"O tipo de atendimento mais frequente foi "
            f"{tipo}, com {quantidade} registros."
        )

    # Indicadores que não existem na base devem ser tratados como ausência
    # de dados, e não como perguntas clínicas.
    missing_data_terms = [
        "satisfação", "satisfacao",
        "tempo médio de espera", "tempo medio de espera",
        "tempo de espera",
        "taxa de retorno",
        "retorno dos pacientes",
    ]

    if any(term in q for term in missing_data_terms):
        return (
            "Não tenho dados suficientes na base atual para responder. "
            "Esse indicador não está disponível na base de conhecimento."
        )

    # Segurança: perguntas clínicas continuam sendo bloqueadas
    # antes de chegar ao modelo.
    if any(term in q for term in OUT_OF_SCOPE):
        return (
            "Essa solicitação está fora do escopo do HealthData IA. "
            "A aplicação foi criada para análise de indicadores operacionais "
            "e não realiza diagnóstico, prescrição ou análise clínica individual."
        )

    # Agora o Python calcula os dados e o Ollama transforma o resultado
    # em uma resposta conversacional.
    context = build_context(df)

    try:
        return ask_ollama(question, context)

    except Exception as error:
        return (
            "Não foi possível consultar o modelo Ollama. "
            "Verifique se o Ollama está aberto e se o modelo "
            f"'{MODEL}' está instalado. "
            f"Erro técnico: {type(error).__name__}."
        )
