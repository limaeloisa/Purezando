from playwright.sync_api import expect

from app import app, db
from app.models.resultado_quiz import ResultadoQuiz


def sign_in_as_player(page, base_url):
    page.goto(f"{base_url}/login")
    page.get_by_label("Nome de usuário").fill("jogador_teste")
    page.get_by_label("Senha").fill("senha-de-teste")
    page.get_by_role("button", name="Entrar").click()


def finish_quiz(page, base_url):
    page.goto(f"{base_url}/categorias")
    page.get_by_role("link", name="Jogar esta categoria").click()

    page.locator(".question-block").nth(0).locator(".answer-option").nth(0).click()
    page.get_by_role("button", name="Confirmar resposta").click()
    page.get_by_role("button", name="Próxima pergunta").click()

    page.locator(".question-block").nth(1).locator(".answer-option").nth(1).click()
    page.get_by_role("button", name="Confirmar resposta").click()
    page.get_by_role("button", name="Ver resultado").click()


def test_pagina_inicial_apresenta_o_quiz(page, base_url):
    page.goto(base_url)

    expect(page).to_have_title("Purezando Quizz | Quiz educativo")
    expect(page.get_by_role(
        "heading",
        name="Descubra Pureza como quem vive e como quem visita",
    )).to_be_visible()


def test_navegacao_abre_pagina_sobre(page, base_url):
    page.goto(base_url)
    page.get_by_role("link", name="Sobre Pureza").click()

    expect(page).to_have_url(f"{base_url}/sobre")
    expect(page.get_by_role("heading", name="Purezando Quizz")).to_be_visible()


def test_formulario_de_login_tem_campos_de_acesso(page, base_url):
    page.goto(f"{base_url}/login")

    expect(page.get_by_label("Nome de usuário")).to_be_visible()
    expect(page.get_by_label("Senha")).to_be_visible()
    expect(page.get_by_role("button", name="Entrar")).to_be_visible()


def test_visitante_sem_sessao_e_redirecionado_ao_login(page, base_url):
    page.goto(f"{base_url}/categorias")

    expect(page).to_have_url(f"{base_url}/login?next=/categorias")
    expect(page.get_by_role("heading", name="Entrar")).to_be_visible()


def test_login_rejeita_senha_incorreta(page, base_url):
    page.goto(f"{base_url}/login")
    page.get_by_label("Nome de usuário").fill("jogador_teste")
    page.get_by_label("Senha").fill("senha-errada")
    page.get_by_role("button", name="Entrar").click()

    expect(page.get_by_role("alert")).to_have_text("Usuário ou senha inválidos.")


def test_login_valido_abre_categorias(page, base_url):
    sign_in_as_player(page, base_url)

    expect(page).to_have_url(f"{base_url}/categorias")
    expect(page.get_by_role(
        "heading",
        name="Qual tema vamos explorar?",
    )).to_be_visible()


def test_cadastro_cria_conta_e_redireciona_ao_login(page, base_url):
    page.goto(f"{base_url}/cadastro")
    page.get_by_label("Nome", exact=True).fill("Nova Jogadora")
    page.get_by_label("Nome de usuário").fill("nova_jogadora")
    page.get_by_label("Senha").fill("senha-nova-123")
    page.get_by_role("button", name="Cadastrar").click()

    expect(page).to_have_url(f"{base_url}/login")
    expect(page.get_by_role("heading", name="Entrar")).to_be_visible()


def test_cadastro_impede_senha_menor_que_o_minimo(page, base_url):
    page.goto(f"{base_url}/cadastro")
    page.get_by_label("Nome", exact=True).fill("Nova Jogadora")
    page.get_by_label("Nome de usuário").fill("senha_curta")
    senha = page.get_by_label("Senha")
    senha.fill("curta")
    page.get_by_role("button", name="Cadastrar").click()

    assert senha.evaluate("(element) => element.validity.tooShort")
    expect(page).to_have_url(f"{base_url}/cadastro")


def test_cadastro_rejeita_nome_de_usuario_existente(page, base_url):
    page.goto(f"{base_url}/cadastro")
    page.get_by_label("Nome", exact=True).fill("Outra Jogadora")
    page.get_by_label("Nome de usuário").fill("jogador_teste")
    page.get_by_label("Senha").fill("senha-nova-123")
    page.get_by_role("button", name="Cadastrar").click()

    expect(page.get_by_role("alert")).to_have_text(
        "Esse nome de usuário já está em uso."
    )


def test_jogador_nao_consegue_entrar_no_acesso_admin(page, base_url):
    page.goto(f"{base_url}/admin/login")
    page.get_by_label("Nome de usuário").fill("jogador_teste")
    page.get_by_label("Senha").fill("senha-de-teste")
    page.get_by_role("button", name="Entrar como admin").click()

    expect(page.get_by_role("alert")).to_have_text(
        "Esta conta não tem acesso a esta área."
    )


def test_login_admin_abre_painel_administrativo(page, base_url):
    page.goto(f"{base_url}/admin/login")
    page.get_by_label("Nome de usuário").fill("admin_teste")
    page.get_by_label("Senha").fill("senha-de-admin")
    page.get_by_role("button", name="Entrar como admin").click()

    expect(page).to_have_url(f"{base_url}/admin")
    expect(page.get_by_role(
        "heading",
        name="Painel administrativo",
    )).to_be_visible()


def test_categorias_mostram_perguntas_e_categoria_vazia(page, base_url):
    sign_in_as_player(page, base_url)

    historia = page.locator(".game-category-card").filter(has_text="História")
    cultura = page.locator(".game-category-card").filter(has_text="Cultura")
    expect(historia).to_contain_text("2 questões")
    expect(historia.get_by_role(
        "link",
        name="Jogar esta categoria",
    )).to_be_visible()
    expect(cultura).to_contain_text("0 questões")
    expect(cultura.get_by_text("Em breve")).to_be_visible()


def test_quiz_permite_confirmar_resposta_e_avancar(page, base_url):
    sign_in_as_player(page, base_url)
    page.get_by_role("link", name="Jogar esta categoria").click()

    expect(page.locator("#quiz-step-label")).to_have_text("Pergunta 1 de 2")
    confirm_button = page.get_by_role("button", name="Confirmar resposta")
    expect(confirm_button).to_be_disabled()
    page.locator(".question-block").nth(0).locator(".answer-option").nth(0).click()
    expect(confirm_button).to_be_enabled()
    confirm_button.click()

    expect(page.locator("#feedback-0")).to_contain_text("Resposta correta!")
    page.get_by_role("button", name="Próxima pergunta").click()
    expect(page.locator("#quiz-step-label")).to_have_text("Pergunta 2 de 2")


def test_concluir_quiz_salva_pontuacao_e_exibe_resultado(
    page,
    base_url,
    app_data,
):
    sign_in_as_player(page, base_url)
    finish_quiz(page, base_url)

    expect(page).to_have_url(f"{base_url}/resultado")
    expect(page.get_by_role("heading", name="Mandou bem!")).to_be_visible()
    expect(page.locator(".game-score-panel")).to_contain_text("300 / 300 pts")

    with app.app_context():
        resultado = ResultadoQuiz.query.one()
        assert resultado.usuario_id == app_data["jogador_id"]
        assert resultado.pontuacao == 300
        assert resultado.pontuacao_maxima == 300
        assert resultado.acertos == 2
        assert resultado.total_perguntas == 2
        db.session.remove()


def test_resultado_sem_quiz_anterior_redireciona_para_categorias(
    page,
    base_url,
):
    sign_in_as_player(page, base_url)
    page.goto(f"{base_url}/resultado")

    expect(page).to_have_url(f"{base_url}/categorias")


def test_historico_e_ranking_mostram_partida_salva(
    page,
    base_url,
    app_data,
):
    sign_in_as_player(page, base_url)
    finish_quiz(page, base_url)
    page.goto(f"{base_url}/historico")

    expect(page.get_by_role("heading", name="Histórico")).to_be_visible()
    expect(page.locator(".history-table")).to_contain_text("300 / 300 pts")

    page.goto(f"{base_url}/ranking?categoria={app_data['historia_id']}")
    expect(page.get_by_role("heading", name="Ranking")).to_be_visible()
    expect(page.locator(".ranking-table-card")).to_contain_text("jogador_teste")
    expect(page.locator(".ranking-table-card")).to_contain_text("300 / 300 pts")
