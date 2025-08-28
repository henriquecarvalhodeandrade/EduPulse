# EduPulse

EduPulse é uma plataforma de análise acadêmica desenvolvida para a Comissão Própria de Avaliação (CPA) do IFSP. O sistema permite a visualização de indicadores de desempenho da instituição através de dashboards interativos, gestão de dados de alunos e importação de informações via arquivos CSV.

## Funcionalidades

- Dashboard interativo com filtros dinâmicos.
- Visualização de dados sobre evasão, retenção e conclusão de cursos.
- Cadastro, Edição e Remoção de dados de alunos (CRUD).
- Sistema de autenticação de utilizadores.
- Importação de dados em lote a partir de ficheiros `.csv`.

## Como Executar o Projeto

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/seu-usuario/EduPulse.git](https://github.com/seu-usuario/EduPulse.git)
    cd EduPulse
    ```

2.  **Crie e ative um ambiente virtual:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # No Windows, use `venv\Scripts\activate`
    ```

3.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure as variáveis de ambiente:**
    - Crie um ficheiro chamado `.flaskenv` na raiz do projeto.
    - Adicione as seguintes variáveis, substituindo pelos seus valores:
      ```
      SECRET_KEY='uma-chave-secreta-muito-forte'
      DATABASE_URL="postgresql://usuario:senha@localhost:5432/nome_do_banco"
      FLASK_APP="run.py"
      FLASK_DEBUG=1
      ```

5.  **Aplique as migrações do banco de dados:**
    ```bash
    flask db upgrade
    ```

6.  **(Opcional) Popule o banco de dados com dados iniciais de cursos e turmas:**
    ```bash
    flask seed-db
    ```

7.  **Execute a aplicação:**
    ```bash
    flask run
    ```
