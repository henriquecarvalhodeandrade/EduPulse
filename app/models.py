from . import db

class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), unique=True, nullable=False)
    turmas = db.relationship('Turma', backref='curso', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Curso {self.nome}>'

class Turma(db.Model):
    __tablename__ = 'turmas'
    id = db.Column(db.Integer, primary_key=True)
    periodo = db.Column(db.String(50), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    alunos = db.relationship('Aluno', backref='turma', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Turma {self.curso.nome} - {self.periodo}>'

class Aluno(db.Model):
    __tablename__ = 'alunos'
    id = db.Column(db.Integer, primary_key=True)
    matricula_id = db.Column(db.String(50), unique=True, nullable=False)
    nome_completo = db.Column(db.String(200), nullable=False)
    genero = db.Column(db.String(50))
    pcd = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(50), default='Matriculado')
    turma_id = db.Column(db.Integer, db.ForeignKey('turmas.id'), nullable=False)

    def __repr__(self):
        return f'<Aluno {self.matricula_id}>'