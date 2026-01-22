import streamlit as st  # pyright: ignore[reportMissingImports]
import pandas as pd  # pyright: ignore[reportMissingImports]
import plotly.express as px  # pyright: ignore[reportMissingImports]
import plotly.graph_objects as go  # pyright: ignore[reportMissingImports]
from datetime import datetime
import openpyxl  # pyright: ignore[reportMissingModuleSource]
import pdfplumber  # pyright: ignore[reportMissingImports]

# define o titulo
st.set_page_config(
    page_title="Análise de Gastos Pessoais", page_icon="💰", layout="wide"
)

# funçeos auxiliares


def extrair_dados_pdf(arquivo_pdf):
    """
    Extrai dados de um extrato bancário em PDF.
    Tenta encontrar tabelas no PDF e converter para DataFrame.
    """
    todas_tabelas = []

    try:
        with pdfplumber.open(arquivo_pdf) as pdf:
            for pagina in pdf.pages:
                # Tenta extrair tabelas da página
                tabelas = pagina.extract_tables()
                if tabelas:
                    for tabela in tabelas:
                        if (
                            tabela and len(tabela) > 1
                        ):  # Tem pelo menos cabeçalho e uma linha
                            todas_tabelas.extend(tabela)

        if not todas_tabelas:
            # Se não encontrou tabelas, tenta extrair texto e processar
            texto_completo = ""
            with pdfplumber.open(arquivo_pdf) as pdf:
                for pagina in pdf.pages:
                    texto = pagina.extract_text()
                    if texto:
                        texto_completo += texto + "\n"

            # Tenta processar o texto como dados separados por espaços/tabs
            linhas = texto_completo.split("\n")
            linhas_processadas = []
            for linha in linhas:
                linha_limpa = linha.strip()
                if (
                    linha_limpa and len(linha_limpa.split()) >= 3
                ):  # Pelo menos 3 colunas
                    linhas_processadas.append(linha_limpa.split())

            if linhas_processadas:
                todas_tabelas = linhas_processadas

        if todas_tabelas:
            # Primeira linha como cabeçalho
            df = pd.DataFrame(todas_tabelas[1:], columns=todas_tabelas[0])
            # Remove linhas vazias
            df = df.dropna(how="all")
            # Remove colunas completamente vazias
            df = df.dropna(axis=1, how="all")
            return df
        else:
            return None

    except Exception as e:
        st.error(f"Erro ao processar PDF: {str(e)}")
        return None


def processadr_extrato(df):
    df_processado = df.copy()
    colunas_data = [
        col
        for col in df_processado.columns
        if "data" in col.lower() or "date" in col.lower()
    ]

    for col in colunas_data:
        try:
            df_processado[col] = pd.to_datetime(df_processado[col], errors="coerce")
        except:
            pass
    colunas_data = [
        col
        for col in df_processado.columns
        if "valor" in col.lower() or "amount" in col.lower() or "saldo" in col.lower()
    ]
    for col in colunas_data:
        if col in df_processado.columns:
            df_processado[col] = pd.to_numeric(
                df_processado[col]
                .astype(str)
                .str.replace(",", ".")
                .str.replace("R$", "")
                .str.strip(),
                errors="coerce",
            )

    return df_processado


def identificar_colunas(df):
    colunas = {
        "data": None,
        "descricao": None,
        "valor": None,
        "categoria": None,
    }
    for col in df.columns:
        col_lower = col.lower()
        if colunas["data"] is None and ("data" in col_lower or "date" in col_lower):
            colunas["data"] = col
        if colunas["descricao"] is None and (
            "descricao" in col_lower
            or "description" in col_lower
            or "desc" in col_lower
        ):
            colunas["descricao"] = col
        if colunas["valor"] is None and (
            "valor" in col_lower
            or "amount" in col_lower
            or "value" in col_lower
            or "saldo" in col_lower
        ):
            colunas["valor"] = col
    return colunas


def categorizar_gastos(descricao):
    if pd.isna(descricao):
        return "Outros"
    descricao_lower = str(descricao).lower()
    categorias = {
        "Alimentação": [
            "restaurante",
            "lanche",
            "supermercado",
            "padaria",
            "ifood",
            "uber eats",
            "mcdonalds",
            "burger",
        ],
        "Transporte": [
            "uber",
            "taxi",
            "ônibus",
            "metro",
            "combustível",
            "gasolina",
            "estacionamento",
        ],
        "Moradia": [
            "aluguel",
            "condomínio",
            "luz",
            "água",
            "energia",
            "internet",
            "telefone",
        ],
        "Saúde": [
            "farmacia",
            "farmácia",
            "hospital",
            "médico",
            "dentista",
            "plano de saúde",
        ],
        "Educação": ["escola", "faculdade", "curso", "livro", "material escolar"],
        "Lazer": [
            "cinema",
            "show",
            "viagem",
            "hotel",
            "netflix",
            "spotify",
            "amazon prime",
        ],
        "Compras": ["amazon", "magazine", "loja", "shopping", "mercado livre"],
        "Salário": ["salário", "salario", "pagamento", "depósito"],
    }
    for categoria, palavras_chave in categorias.items():
        for palavra in palavras_chave:
            if palavra in descricao_lower:
                return categoria
    return "Outros"


# criar o grafico de pizza
def criar_grafico_gastos_por_categoria(df, col_valor, col_categoria):
    fig = px.pie(
        values=df[col_valor],
        names=df[col_categoria],
        title="Gastos por Categoria",
        color_discrete_sequence=px.colors.qualitative.Set3,
    )
    # atualiza o layout para melhorar a visualização
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(font_size=12, font_color="black")
    return fig


def criar_grafico_evolucao_temporal(df, col_data, col_valor):
    df_tempo = df.copy()
    # Garantir que a coluna de data seja datetime
    df_tempo[col_data] = pd.to_datetime(df_tempo[col_data], errors="coerce")
    df_tempo = df_tempo.dropna(subset=[col_data])
    # agrupar  por data e soma de valores
    df_tempo["data_agrupada"] = pd.to_datetime(df_tempo[col_data].dt.date)
    gastos_por_dia = df_tempo.groupby("data_agrupada")[col_valor].sum()
    fig = px.line(
        x=gastos_por_dia.index,
        y=gastos_por_dia.values,
        title="Evolução dos Gastos ao longo do tempo",
    )

    fig.update_traces(mode="lines+markers", marker_size=8)
    fig.update_layout(
        hovermode="x unified",
        xaxis_title="Data",
        yaxis_title="Valor (R$)",
    )
    return fig


# titulo principal da aplicação
st.title("💰 Análise de Gastos Pessoais")
st.markdown("---")

# barra lateral (sidebar)
st.sidebar.header(("📤 Upload de Extrato"))

# widget de upload de arquivo

arquivo_upload = st.sidebar.file_uploader(
    "Selecione seu extrato bancario",
    type=["csv", "xlsx", "xls", "pdf"],
    help="Faça upload de um arquivo. Extratos devem ser no formato CSV, Excel, XLS ou PDF",
)
if arquivo_upload is not None:
    extensao = arquivo_upload.name.split(".")[-1].lower()
    if extensao == "csv":
        df = pd.read_csv(arquivo_upload, encoding="utf-8", on_bad_lines="skip")
    elif extensao in ["xlsx", "xls"]:
        df = pd.read_excel(arquivo_upload)
    elif extensao == "pdf":
        with st.spinner("Processando PDF... Isso pode levar alguns segundos."):
            df = extrair_dados_pdf(arquivo_upload)
            if df is None or df.empty:
                st.error(
                    "Não foi possível extrair dados do PDF. "
                    "Certifique-se de que o PDF contém uma tabela com dados de transações."
                )
                st.stop()
    else:
        st.error(
            "Formato de arquivo não suportado. Por favor, envie um arquivo CSV, Excel, XLS ou PDF"
        )
        st.stop()

    # Todas as linhas abaixo precisam estar indentadas (dentro do if)
    df_processado = processadr_extrato(df)
    colunas = identificar_colunas(df_processado)
    st.success(f"✅ Arquivo carregado com sucesso! ({len(df_processado)} transações)")
    st.subheader("📋 Configuração das Colunas")
    col1, col2, col3 = st.columns(3)
    with col1:
        if colunas["data"] in df_processado.columns:
            default_index = df_processado.columns.tolist().index(colunas["data"])
        else:
            default_index = 0
        col_data = st.selectbox(
            "Coluna de Data",
            options=df_processado.columns.tolist(),
            index=default_index,
            help="Selecione a coluna que contém a data das transações",
        )
    with col2:
        col_descricao = st.selectbox(
            "Coluna de Descrição:",
            options=df_processado.columns.tolist(),
            index=(
                df_processado.columns.tolist().index(colunas["descricao"])
                if colunas["descricao"] in df_processado.columns
                else 0
            ),
            help="Selecione a coluna que contém as descrições das transações",
        )

    with col3:
        col_valor = st.selectbox(
            "Coluna de Valor:",
            options=df_processado.columns.tolist(),
            index=(
                df_processado.columns.tolist().index(colunas["valor"])
                if colunas["valor"] in df_processado.columns
                else 0
            ),
            help="Selecione a coluna que contém os valores das transações",
        )

    # seção processamento de categorização
    st.markdown("---")
    st.subheader("🔄 Processando Dados...")

    df_analise = df_processado[[col_data, col_descricao, col_valor]].copy()
    df_analise.columns = ["data", "descricao", "valor"]

    # Garantir que a coluna valor seja numérica
    df_analise["valor"] = pd.to_numeric(
        df_analise["valor"]
        .astype(str)
        .str.replace(",", ".")
        .str.replace("R$", "")
        .str.replace("$", "")
        .str.strip(),
        errors="coerce",
    )

    df_analise = df_analise.dropna(subset=["valor"])
    df_analise["data"] = pd.to_datetime(df_analise["data"], errors="coerce")
    df_analise = df_analise.dropna(subset=["data"])
    df_analise["Categoria"] = df_analise["descricao"].apply(categorizar_gastos)
    df_analise["Valor_Absoluto"] = df_analise["valor"].abs()
    df_gastos = (
        df_analise[df_analise["valor"] < 0].copy()
        if (df_analise["valor"] < 0).any()
        else df_analise.copy()
    )
    df_gastos["valor"] = df_gastos["valor"].abs()

    # SEÇÃO: Estatísticas Gerais
    st.markdown("---")
    st.subheader("📊 Estatísticas Gerais")
    total_gastos = df_gastos["valor"].sum()
    media_gastos = df_gastos["valor"].mean()
    maior_gasto = df_gastos["valor"].max()

    numero_transacoes = len(df_gastos)
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
    with stat_col1:
        st.metric("Total de Gastos", f"R$ {total_gastos:.2f}")
    with stat_col2:
        st.metric("Média de Gastos", f"R$ {media_gastos:.2f}")
    with stat_col3:
        st.metric("Maior Gasto", f"R$ {maior_gasto:.2f}")
    with stat_col4:
        st.metric("Número de Transações", numero_transacoes)

    # SEÇÃO: Análise de Gastos por Categoria
    st.markdown("---")
    st.subheader("📈 Visualizações")
    viz_col1, viz_col2 = st.columns(2)
    with viz_col1:
        fig_pizza = criar_grafico_gastos_por_categoria(df_gastos, "valor", "Categoria")
        st.plotly_chart(fig_pizza, use_container_width=True)
    with viz_col2:
        top_gastos = df_gastos.nlargest(10, "valor")[
            ["descricao", "valor", "Categoria"]
        ]
        fig_barras = px.bar(
            top_gastos,
            x="valor",
            y="descricao",
            orientation="h",
            title="Top 10 Maiores Gastos",
            color="Categoria",
            labels={"valor": "Valor (R$)", "descricao": "Descrição"},
        )
        fig_barras.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_barras, use_container_width=True)

    st.markdown("### Evolução Temporal")
    fig_temporal = criar_grafico_evolucao_temporal(df_gastos, "data", "valor")
    st.plotly_chart(fig_temporal, use_container_width=True)

    # SEÇÃO: Tabela de Dados
    st.markdown("---")
    st.subheader("📋 Dados Detalhados")

    filtros_col1, filtros_col2 = st.columns(2)
    with filtros_col1:
        categorias_disponiveis = ["Todas"] + df_gastos["Categoria"].unique().tolist()
        categoria_selecionada = st.selectbox(
            "Filtrar por Categoria", categorias_disponiveis
        )
    with filtros_col2:
        if len(df_gastos) > 0:
            data_min = df_gastos["data"].min().date()
            data_max = df_gastos["data"].max().date()
            periodo = st.date_input(
                "Periodo:",
                value=(data_min, data_max),
                min_value=data_min,
                max_value=data_max,
            )

    df_filtrado = df_gastos.copy()
    if categoria_selecionada != "Todas":
        df_filtrado = df_filtrado[df_filtrado["Categoria"] == categoria_selecionada]

    st.dataframe(
        df_filtrado[["data", "descricao", "valor", "Categoria"]].sort_values(
            "data", ascending=False
        ),
        use_container_width=True,
        height=400,
    )
    st.markdown("---")
    csv_export = df_filtrado.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Baixar Dados Processados (CSV)",
        data=csv_export,
        file_name=f"gastos_processados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        help="Baixe os dados processados em formato CSV",
    )

else:
    # Mensagem quando nenhum arquivo foi carregado
    st.info(
        "👆 Por favor, faça upload de um arquivo de extrato bancário usando o menu lateral."
    )

    # Instruções de uso
    st.markdown("---")
    st.subheader("📖 Como Usar")

    st.markdown(
        """
### Passo a Passo:

1. **Prepare seu extrato bancário**
   - Exporte seu extrato em formato CSV, Excel ou PDF
   - Certifique-se de que contém colunas de data, descrição e valor
   - Para PDFs, o arquivo deve conter tabelas com os dados das transações

2. **Faça o upload**
   - Use o menu lateral esquerdo para fazer upload do arquivo
   - Aguarde o processamento automático

3. **Configure as colunas**
   - Selecione qual coluna corresponde a data, descrição e valor
   - A aplicação tenta identificar automaticamente

4. **Visualize suas análises**
   - Veja estatísticas gerais dos seus gastos
   - Explore gráficos interativos
   - Filtre e analise os dados detalhados

### Formato Esperado do Arquivo:

O arquivo deve conter pelo menos estas colunas:
- **data**: data da transação (formato: DD/MM/YYYY ou YYYY-MM-DD)
- **descrição**: descrição da transação
- **valor**: valor da transação (pode ser positivo ou negativo)

### Formatos Suportados:
- **CSV**: Arquivo de texto separado por vírgulas
- **Excel (XLSX/XLS)**: Planilha do Microsoft Excel
- **PDF**: Extrato bancário em PDF (deve conter tabelas com os dados)

### Exemplo de CSV:
data,descricao,valor
2024-01-15,supermercado ABC,-150.50
2024-01-16,uber,-25.00
2024-01-17,salário,3000.00
        """
    )
