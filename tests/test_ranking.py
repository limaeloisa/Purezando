from app import db
from app.models.resultado_quiz import ResultadoQuiz
from base import AppTestCase


class RankingTests(AppTestCase):
    def test_ranking_sem_categoria_retorna_pagina(self):
        usuario = self.criar_usuario("maria")
        db.session.add(ResultadoQuiz(
            usuario_id=usuario.id,
            categoria="História",
            pontuacao=100,
            pontuacao_maxima=100,
            acertos=1,
            total_perguntas=1,
        ))
        db.session.commit()
        self.autenticar(usuario)
        response = self.client.get("/ranking")
        self.assertEqual(response.status_code, 200)
