# app/models.py

from . import db

class Campus(db.Model):
    __tablename__ = 'campus'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), unique=True, nullable=False)
    cidade = db.Column(db.String(150))
    cursos = db.relationship('Curso', backref='campus', lazy=True)

    def __repr__(self):
        return f'<Campus {self.nome}>'

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), unique=True, nullable=False)
    codigo_curso = db.Column(db.String(20), unique=True)
    # O campo 'descricao' foi removido conforme o feedback
    modalidade = db.Column(db.String(50))
    campus_id = db.Column(db.Integer, db.ForeignKey('campus.id'), nullable=False)
    turmas = db.relationship('Turma', backref='curso', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Curso {self.codigo_curso} - {self.nome}>'

class Turma(db.Model):
    __tablename__ = 'turmas'
    id = db.Column(db.Integer, primary_key=True)
    periodo = db.Column(db.String(50), nullable=False)
    vagas_ofertadas = db.Column(db.Integer)
    # MUDANÇA: Adicionado o campo 'turno'
    turno = db.Column(db.String(50)) # Ex: 'Matutino', 'Vespertino', 'Noturno'
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    alunos = db.relationship('Aluno', backref='turma', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Turma {self.curso.codigo_curso} - Período: {self.periodo}>'

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    matricula_id = db.Column(db.String(50), unique=True, nullable=False)
    nome_completo = db.Column(db.String(200), nullable=False)
    cpf = db.Column(db.String(14), unique=True)
    data_ingresso = db.Column(db.Date)
    # MUDANÇA: Adicionado o campo 'data_egresso'
    data_egresso = db.Column(db.Date, nullable=True) # Data de conclusão ou evasão
    data_nascimento = db.Column(db.Date)
    sexo = db.Column(db.String(50))
    # MUDANÇA: Adicionado o campo 'estado_civil'
    estado_civil = db.Column(db.String(50))
    cor_raca = db.Column(db.String(50))
    pcd = db.Column(db.Boolean, default=False)
    renda_bruta_familiar = db.Column(db.Float)
    escola_origem = db.Column(db.String(100))
    forma_ingresso = db.Column(db.String(100))
    cidade_origem = db.Column(db.String(150))
    status_academico = db.Column(db.String(50), default='Ativo')
    frequencia_periodo = db.Column(db.Float)
    # MUDANÇA: Adicionado o campo 'ira' (nota)
    ira = db.Column(db.Float) # Índice de Rendimento Académico
    turma_id = db.Column(db.Integer, db.ForeignKey('turmas.id'), nullable=False)

    def __repr__(self):
        return f'<Aluno {self.matricula_id} - {self.nome_completo}>'

    __table_args__ = (
        db.Index('idx_aluno_turma_id', 'turma_id'),
    )
# ```
# *Nota: Movi o campo `turno` para a classe `Turma`, pois faz mais sentido que uma turma inteira pertença a um turno, e não cada aluno individualmente.*

# #### Passo 1.2: Aplicar as Mudanças à Base de Dados (Migração)

# Agora que o nosso "plano" (`models.py`) está atualizado, precisamos de dizer à base de dados para aplicar estas mudanças. Faremos isto com a ferramenta `Flask-Migrate`.

# 1.  **Pare a sua aplicação Flask** se ela estiver a ser executada.
# 2.  No terminal, com o seu ambiente virtual ativado e dentro da pasta do projeto, execute o seguinte comando para que o `Flask-Migrate` detete as alterações:
#     ```bash
#     flask db migrate -m "Adiciona novos campos de aluno e turma"
#     ```
#     Isto irá criar um novo ficheiro de migração dentro da pasta `migrations/`.

# 3.  Agora, execute o comando para aplicar este novo ficheiro à sua base de dados:
#     ```bash
#     flask db upgrade
#     ```
#     As novas colunas (`estado_civil`, `ira`, etc.) serão adicionadas às suas tabelas no PostgreSQL.

# ---
# A nossa fundação está agora pronta. A base de dados já "conhece" os novos campos.

# O nosso próximo passo será atualizar as interfaces para permitir a entrada destes novos dados (o formulário de Adicionar/Editar e a lógica de importação do CSV). **Quer seguir para esse passo agora