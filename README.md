# 📊 Nola God Level Coder Challenge

Esta é a minha solução para o desafio "God Level Coder Challenge", que consiste em construir uma plataforma de analytics customizável para donos de restaurantes explorarem seus dados operacionais.

A persona "Maria", dona de 3 restaurantes, agora consegue, de forma intuitiva e sem código, responder às suas perguntas de negócio mais complexas.

## 🚀 Demonstração Rápida

A solução é um dashboard interativo com 3 abas, cada uma resolvendo uma "dor" específica da Maria.

* **Aba 1: Visão Geral:** KPIs e faturamento por canal e período.
* **Aba 2: Análise de Produtos:** Responde "Qual produto vende mais na quinta à noite no iFood?".
* **Aba 3: Análise Operacional:** Responde "Meu tempo de entrega piorou. Em quais dias/horários?".

![Screenshot do Dashboard](image_71123c.png)
*(Recomendo substituir este nome de arquivo por um screenshot da sua "Aba 1")*

## 🛠️ Stack Tecnológica

* **Linguagem:** 100% Python
* **Front-end e Back-end:** Streamlit
* **Análise de Dados:** Pandas
* **Banco de Dados:** PostgreSQL (via Docker)
* **Conector do Banco:** SQLAlchemy
* **Visualização:** Matplotlib (para o heatmap)

## 🏎️ Como Executar (Guia para o Avaliador)

Você precisará ter **Docker** e **Python 3.10+** instalados.

### Etapa 1: Setup do Banco de Dados (Uma única vez)

1.  **Clone o repositório:**
    ```bash
    git clone [SEU_LINK_DO_REPOSITORIO]
    cd nola-god-level-main
    ```

2.  **Inicie o container do PostgreSQL:**
    *Este comando irá baixar a imagem do Postgres e iniciá-la em segundo plano.*
    ```bash
    docker compose up -d postgres
    ```

3.  **Instale as dependências do Gerador de Dados:**
    *(É recomendado usar um ambiente virtual)*
    ```bash
    pip install -r requirements.txt
    ```

4.  **Popule o Banco de Dados (5-15 min):**
    *Este script irá gerar os 500k+ registros de vendas.*
    ```bash
    python generate_data.py --months 6 --stores 50 --db-url "postgresql://challenge:challenge_2024@localhost:5432/challenge_db"
    ```

### Etapa 2: Executar o Aplicativo Web

1.  **Instale as dependências do App:**
    *(Use o mesmo ambiente virtual)*
    ```bash
    pip install -r requirements-app.txt
    ```

2.  **Rode o Streamlit:**
    ```bash
    streamlit run app.py
    ```

3.  **Acesse o Dashboard:**
    Abra seu navegador no endereço `http://localhost:8501`.

## 🧠 Documentação de Decisões

Para entender *por que* escolhi essa arquitetura e quais *trade-offs* foram feitos (um critério de avaliação), por favor, leia o documento:

**[DECISOES_ARQUITETURAIS.md](./DECISOES_ARQUITETURAIS.md)**