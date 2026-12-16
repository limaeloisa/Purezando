from datetime import datetime, timezone

from app import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ResultadoQuiz(db.Model):
    __tablename__ = "resultado_quiz"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id", ondelete="CASCADE"),
        nullable=False
    )
    categoria = db.Column(db.String(40), nullable=False)
    pontuacao = db.Column(db.Integer, nullable=False)
    total_perguntas = db.Column(db.Integer, nullable=False)
    criado_em = db.Column(db.DateTime, nullable=False, default=_utc_now)

    usuario = db.relationship("Usuario", backref="resultados_quiz")

    @property
    def acertos(self):
        return self.pontuacao

    @property
    def pontuacao_maxima(self):
        return self.total_perguntas * 100
