# app/models.py

from . import db
from werkzeug.security import generate_password_hash , check_password_hash

class User(db.Model):
    __tablename__ = 'usuario'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def __repr__(self):
        return f'<User {self.email}>'

    @property
    def senha(self):
        # Impedimos o acesso direto ao hash para segurança
        raise AttributeError('senha não é um atributo lido')
    
    @senha.setter
    def senha(self, senha_em_texto_plano):
        self.password_hash = generate_password_hash(senha_em_texto_plano)

    def check_senha(self, senha_em_texto_plano):
        return check_password_hash(self.password_hash, senha_em_texto_plano)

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
