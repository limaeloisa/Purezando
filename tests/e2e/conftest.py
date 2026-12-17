import os
from threading import Thread

import pytest
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server

os.environ["DB_DRIVER"] = "sqlite"
os.environ["DB_PATH"] = ":memory:"

from app import app, db
from app.models.categoria import Categoria
from app.models.pergunta import Pergunta
from app.models.resultado_quiz import ResultadoQuiz
from app.models.usuario import Usuario


@pytest.fixture(scope="session")
def live_server():
    app.config.update(
        TESTING=True,
        SECRET_KEY="playwright-e2e-secret",
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
    )
    with app.app_context():
        db.create_all()

    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join()
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def app_data(live_server):
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.create_all()

        jogador = Usuario(
            nome="Jogador de Teste",
            nome_usuario="jogador_teste",
            senha=generate_password_hash("senha-de-teste"),
            tipo_usuario="jogador",
        )
        administrador = Usuario(
            nome="Admin de Teste",
            nome_usuario="admin_teste",
            senha=generate_password_hash("senha-de-admin"),
            tipo_usuario="admin",
        )
        historia = Categoria(nome="História", descricao="Categoria de teste")
        cultura = Categoria(nome="Cultura", descricao="Sem perguntas")
        db.session.add_all([jogador, administrador, historia, cultura])
        db.session.flush()

        db.session.add_all([
            Pergunta(
                enunciado="Pergunta de teste um?",
                categoria_id=historia.id,
                opcao_a="Resposta correta um",
                opcao_b="Resposta incorreta um",
                opcao_c="Resposta incorreta dois",
                opcao_d="Resposta incorreta três",
                resposta_correta="A",
                pontos=100,
                dificuldade="muito_facil",
            ),
            Pergunta(
                enunciado="Pergunta de teste dois?",
                categoria_id=historia.id,
                opcao_a="Resposta incorreta quatro",
                opcao_b="Resposta correta dois",
                opcao_c="Resposta incorreta cinco",
                opcao_d="Resposta incorreta seis",
                resposta_correta="B",
                pontos=200,
                dificuldade="facil",
            ),
        ])
        db.session.commit()
        dados = {
            "jogador_id": jogador.id,
            "historia_id": historia.id,
        }

    yield dados
    with app.app_context():
        db.session.remove()


@pytest.fixture(scope="session")
def browser(live_server):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser_instance = playwright.chromium.launch(headless=True)
        yield browser_instance
        browser_instance.close()


@pytest.fixture
def page(browser, live_server, app_data):
    context = browser.new_context()
    page_instance = context.new_page()
    page_instance.route("https://cdn.jsdelivr.net/**", lambda route: route.abort())
    page_instance.set_default_timeout(5000)
    yield page_instance
    context.close()


@pytest.fixture
def base_url(live_server):
    return live_server
