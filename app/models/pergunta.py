from app import db


class Pergunta(db.Model):
    __tablename__ = "pergunta"

    id = db.Column("id", db.Integer, primary_key=True, autoincrement=True)
    enunciado = db.Column(db.Text, nullable=False)
    categoria_id = db.Column(
        db.Integer,
        db.ForeignKey("categoria.id"),
        nullable=False
    )
    opcao_a = db.Column("opcao_a", db.String(255), nullable=False)
    opcao_b = db.Column("opcao_b", db.String(255), nullable=False)
    opcao_c = db.Column("opcao_c", db.String(255), nullable=False)
    opcao_d = db.Column("opcao_d", db.String(255), nullable=False)
    resposta_correta = db.Column(db.String(1), nullable=False)
    pontos = db.Column(db.Integer, nullable=False, default=100)
    dificuldade = db.Column(db.String(20), nullable=False, default="muito_facil")

    categoria = db.relationship("Categoria", back_populates="perguntas")

    @property
    def opcoes(self):
        return [self.opcao_a, self.opcao_b, self.opcao_c, self.opcao_d]
