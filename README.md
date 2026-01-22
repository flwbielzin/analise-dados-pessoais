# 💰 Análise de Gastos Pessoais

Uma aplicação web interativa desenvolvida em Python para análise e visualização de gastos pessoais a partir de extratos bancários.

## 📋 Sobre o Projeto

Este projeto permite que você faça upload de seus extratos bancários e obtenha análises detalhadas e visualizações interativas dos seus gastos. A aplicação processa automaticamente os dados, categoriza as transações e apresenta insights valiosos sobre seus hábitos financeiros.

## ✨ Funcionalidades

- 📤 **Upload de Múltiplos Formatos**: Suporte para CSV, Excel (XLSX/XLS) e PDF
- 🔍 **Processamento Automático**: Identificação automática de colunas (data, descrição, valor)
- 📊 **Visualizações Interativas**: 
  - Gráfico de pizza por categoria
  - Top 10 maiores gastos
  - Evolução temporal dos gastos
- 🏷️ **Categorização Inteligente**: Categorização automática em:
  - Alimentação
  - Transporte
  - Moradia
  - Saúde
  - Educação
  - Lazer
  - Compras
  - Salário
  - Outros
- 📈 **Estatísticas Detalhadas**: 
  - Total de gastos
  - Média de gastos
  - Maior gasto
  - Número de transações
- 🔎 **Filtros Avançados**: Filtro por categoria e período
- 💾 **Exportação de Dados**: Download dos dados processados em CSV

## 🛠️ Tecnologias Utilizadas

- **Python 3.11+**
- **Streamlit** - Framework para criação da interface web
- **Pandas** - Manipulação e análise de dados
- **Plotly** - Criação de gráficos interativos
- **PDFplumber** - Extração de dados de arquivos PDF
- **OpenPyXL** - Leitura de arquivos Excel

## 📦 Instalação

### Pré-requisitos

- Python 3.11 ou superior
- pip (gerenciador de pacotes Python)

### Passos para Instalação

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/analise-gastos-pessoais.git
cd analise-gastos-pessoais
```

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
```

3. Ative o ambiente virtual:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🚀 Como Usar

1. Execute a aplicação:
```bash
streamlit run app.py
```

2. A aplicação será aberta automaticamente no seu navegador (geralmente em `http://localhost:8501`)

3. No menu lateral, faça upload do seu extrato bancário:
   - Selecione um arquivo CSV, Excel ou PDF
   - Aguarde o processamento automático

4. Configure as colunas:
   - A aplicação tenta identificar automaticamente as colunas
   - Se necessário, ajuste manualmente selecionando as colunas corretas

5. Explore as análises:
   - Visualize estatísticas gerais
   - Explore os gráficos interativos
   - Use os filtros para análises específicas
   - Baixe os dados processados se desejar

## 📁 Estrutura do Projeto

```
analise-gastos-pessoais/
│
├── app.py                 # Aplicação principal
├── requirements.txt       # Dependências do projeto
└── README.md             # Documentação do projeto
```

## 📊 Formato dos Dados

### Formato Esperado

O arquivo deve conter pelo menos estas colunas:
- **Data**: Data da transação (formato: DD/MM/YYYY ou YYYY-MM-DD)
- **Descrição**: Descrição da transação
- **Valor**: Valor da transação (pode ser positivo ou negativo)

### Formatos Suportados

- **CSV**: Arquivo de texto separado por vírgulas
- **Excel (XLSX/XLS)**: Planilha do Microsoft Excel
- **PDF**: Extrato bancário em PDF (deve conter tabelas com os dados)

### Exemplo de CSV

```csv
data,descricao,valor
2024-01-15,supermercado ABC,-150.50
2024-01-16,uber,-25.00
2024-01-17,salário,3000.00
```

## 🎯 Funcionalidades Detalhadas

### Processamento de PDF

A aplicação utiliza a biblioteca `pdfplumber` para extrair tabelas de arquivos PDF. O sistema:
- Identifica automaticamente tabelas no PDF
- Extrai os dados e converte para DataFrame
- Processa os dados da mesma forma que arquivos CSV/Excel

### Categorização Automática

O sistema analisa a descrição de cada transação e categoriza automaticamente baseado em palavras-chave. Você pode facilmente adicionar novas categorias ou palavras-chave editando a função `categorizar_gastos()` no código.

### Visualizações

- **Gráfico de Pizza**: Mostra a distribuição percentual dos gastos por categoria
- **Gráfico de Barras**: Top 10 maiores gastos com cores por categoria
- **Gráfico de Linha**: Evolução temporal dos gastos ao longo do tempo

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:

1. Fazer um fork do projeto
2. Criar uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abrir um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 👨‍💻 Autor

**Gabriel Oliveira**

- LinkedIn: [Seu LinkedIn](https://linkedin.com/in/seu-perfil)
- GitHub: [@seu-usuario](https://github.com/seu-usuario)

## 🙏 Agradecimentos

- Streamlit pela excelente framework
- Comunidade Python pela documentação e suporte
- Todos os desenvolvedores das bibliotecas utilizadas

## 📌 Versão

**Versão 1.0.0** - Versão inicial com suporte a CSV, Excel e PDF

---

⭐ Se este projeto foi útil para você, considere dar uma estrela no repositório!
