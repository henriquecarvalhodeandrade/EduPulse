# app/models.py

from . import db
from datetime import date

class Campus(db.Model):
    __tablename__ = 'campus'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), unique=True, nullable=False)
    cidade = db.Column(db.String(150))
    cursos = db.relationship('Curso', backref='campus', lazy=True)

    # SUGESTÃO: Adicionar __repr__ para facilitar a depuração
    def __repr__(self):
        return f'<Campus {self.nome}>'

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), unique=True, nullable=False)
    codigo_curso = db.Column(db.String(20), unique=True)
    descricao = db.Column(db.Text)
    modalidade = db.Column(db.String(50))
    campus_id = db.Column(db.Integer, db.ForeignKey('campus.id'), nullable=False)
    turmas = db.relationship('Turma', backref='curso', lazy=True, cascade="all, delete-orphan")

    # SUGESTÃO: Adicionar __repr__
    def __repr__(self):
        return f'<Curso {self.codigo_curso} - {self.nome}>'

class Turma(db.Model):
    __tablename__ = 'turmas'
    id = db.Column(db.Integer, primary_key=True)
    periodo = db.Column(db.String(50), nullable=False)
    vagas_ofertadas = db.Column(db.Integer)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    alunos = db.relationship('Aluno', backref='turma', lazy=True, cascade="all, delete-orphan")

    # SUGESTÃO: Adicionar __repr__
    def __repr__(self):
        # Acessa o nome do curso através do backref para uma representação mais rica
        return f'<Turma {self.curso.codigo_curso} - Período: {self.periodo}>'

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    matricula_id = db.Column(db.String(50), unique=True, nullable=False)
    nome_completo = db.Column(db.String(200), nullable=False)
    cpf = db.Column(db.String(14), unique=True)
    data_ingresso = db.Column(db.Date)
    data_nascimento = db.Column(db.Date)
    sexo = db.Column(db.String(50))
    cor_raca = db.Column(db.String(50))
    pcd = db.Column(db.Boolean, default=False)
    renda_bruta_familiar = db.Column(db.Float)
    renda_per_capita = db.Column(db.Float)
    escola_origem = db.Column(db.String(100))
    forma_ingresso = db.Column(db.String(100))
    cidade_origem = db.Column(db.String(150))
    estado_origem = db.Column(db.String(2))
    status_academico = db.Column(db.String(50), default='Ativo')
    status_periodo = db.Column(db.String(50))
    frequencia_periodo = db.Column(db.Float)
    turma_id = db.Column(db.Integer, db.ForeignKey('turmas.id'), nullable=False)

    # SUGESTÃO: Adicionar __repr__
    def __repr__(self):
        return f'<Aluno {self.matricula_id} - {self.nome_completo}>'

    # SUGESTÃO: Adicionar um índice para a chave estrangeira 'turma_id'
    __table_args__ = (
        db.Index('idx_aluno_turma_id', 'turma_id'),
    )