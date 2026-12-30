"""Teste do Meu Santo do Ano com o servidor.py de verdade: monta uma cópia numa pasta temporária, roda o instalador e simula tudo.

  python testes/teste_servidor.py            roda os grupos em paralelo
  python testes/teste_servidor.py assinatura roda um grupo só
Precisa de fastapi, httpx, anthropic e pywebpush, e de uma cópia do repositório produto-religioso (PRODUTO_RELIGIOSO=caminho).
Nada sai para a internet: os e-mails viram arquivos, a IA e a notificação são de mentira, e o relógio é controlado.
"""
import datetime as dt, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, types

RAIZ = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(os.environ.get("PRODUTO_RELIGIOSO") or next((p for p in (RAIZ.parent / "produto-religioso", RAIZ.parent / "peosorio50-code" / "produto-religioso") if p.exists()), RAIZ.parent / "produto-religioso"))
STUB = "from fastapi import APIRouter\nrouter = APIRouter()\ndef tabelas(): pass\ndef iniciar(): pass\ndef eh_folego(n): return False\ndef evento(*a): pass\n"
ok = falhas = 0


def confere(nome, cond, extra=""):
    global ok, falhas
    if cond:
        ok += 1
    else:
        falhas += 1
        print("FALHOU:", nome, extra)


def montar():
    if not (REPO / "servidor" / "servidor.py").exists():
        sys.exit(f"Não achei o servidor.py em {REPO}. Defina PRODUTO_RELIGIOSO com o caminho do repositório.")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="santo-ano-"))
    for f in (REPO / "servidor").glob("*.py"):
        shutil.copy(f, tmp)
    for d in ("casamento_fontes", "filhos_fontes"):
        shutil.copytree(REPO / "servidor" / d, tmp / d)
    shutil.copy(REPO / "testes" / "santos_stub.py", tmp / "santos.py")
    for n in ("folego.py", "clube.py"):
        if not (tmp / n).exists():
            (tmp / n).write_text(STUB)
    for f in (RAIZ / "servidor").glob("*santo_ano*"):
        shutil.copy(f, tmp)
    r = subprocess.run([sys.executable, "instalar_santo_ano.py"], cwd=tmp, capture_output=True, text=True)
    if r.returncode:
        sys.exit("instalador falhou: " + r.stdout + r.stderr)
    return tmp


def carregar(tmp, **env):
    os.environ.update({"WEBHOOK_SEGREDO": "segredo", "MOCK_IA": "1", "RESEND_API_KEY": "", "KIWIFY_TOKEN": "", "SITE_URL_SANTO": "https://meusantoprotetor.online", "VAPID_PRIVADA": "", "VAPID_PUBLICA": "", **env})
    os.chdir(tmp); sys.path.insert(0, str(tmp))
    from fastapi.testclient import TestClient
    import servidor as S, santo_ano as M, santo_ano_conteudo as C
    M.tabelas()
    return types.SimpleNamespace(S=S, M=M, C=C, cli=TestClient(S.app), tmp=tmp)


class Relogio:
    def __init__(self, M, quando):
        self.t = dt.datetime.fromisoformat(quando); M.agora_sp = lambda: self.t

    def vai(self, quando):
        self.t = dt.datetime.fromisoformat(quando)


QUIZ = {"intencao": "familia", "ano": "luta", "nome": "helena", "nomes": ["Maria", "JOÃO", "<b>x</b>", ""], "hora": "9", "santo": "rita"}


def kiwify(a, evento, order="O1", sub="S1", email="helena@teste.com", status="paid", ref=None, valor=1990, acesso=None, proximo=None, freq="monthly", produto="Meu Santo do Ano", **mais):
    p = {"order_id": order, "order_ref": order[:7], "order_status": status, "webhook_event_type": evento, "payment_method": "credit_card", "Product": {"product_id": "p1", "product_name": produto},
         "Customer": {"full_name": "Helena da Silva", "first_name": "Helena", "email": email}, "Commissions": {"charge_amount": valor}, "TrackingParameters": {"s2": ref, "sck": f"ano-{ref}" if ref else None}}
    if sub:
        p.update(subscription_id=sub, Subscription={"id": sub, "next_payment": proximo, "status": "active", "plan": {"name": "Plano", "frequency": freq}, "customer_access": {"access_until": acesso} if acesso else None})
    p.update(mais)
    return a.cli.post("/webhook/kiwify/segredo", json=p)


def linha(a, **onde):
    k, v = next(iter(onde.items()))
    with a.S.db() as c:
        r = c.execute(f"SELECT * FROM santo_ano_assin WHERE {k}=? ORDER BY criado DESC", (v,)).fetchone()
    return dict(r) if r else None


def quantas(a, tabela, onde="1=1"):
    with a.S.db() as c:
        return c.execute(f"SELECT COUNT(*) FROM {tabela} WHERE {onde}").fetchone()[0]


def emails(a, trecho=""):
    return [t for t in (f.read_text() for f in sorted(a.S.EMAILS.glob("*.html"))) if trecho in t.split("-->")[0]]


def limpa(a):
    for f in a.S.EMAILS.glob("*.html"):
        f.unlink()


def espera_email(a, trecho, n=1):
    for _ in range(60):
        if len(emails(a, trecho)) >= n:
            return True
        time.sleep(.05)
    return False


# ------------------------------------------------------------------ grupos
def g_assinatura(tmp):
    a = carregar(tmp); r = Relogio(a.M, "2027-01-05T10:00:00"); ref = "a1b2c3d4e5f6g7h8"
    confere("pedido grava o quiz", a.cli.post("/api/ano/pedido", json={"ref": ref, "plano": "mensal", "quiz": QUIZ, "origem": {"utm_source": "meta", "x": 1}}).json() == {"ok": True})
    confere("antes de pagar", a.cli.get(f"/api/ano/status?ref={ref}").json() == {"pago": False, "area": ""})
    for ev in ("pix_created", "billet_created", "order_rejected"):
        kiwify(a, ev, status="waiting_payment", ref=ref)
    confere("pix gerado não libera", linha(a, ref=ref) is None)
    confere("compra aprovada", kiwify(a, "order_approved", ref=ref, proximo="2027-02-05T13:00:00.000Z").status_code == 200)
    x = linha(a, ref=ref)
    confere("assinatura ativa com o quiz", x and x["status"] == "ativa" and x["pago_ate"] == "2027-02-05" and json.loads(x["dados"])["santo"] == "rita", x)
    confere("nomes limpos", json.loads(x["dados"])["nomes"] == ["Maria", "João"] and json.loads(x["dados"])["nome"] == "Helena", x["dados"])
    j = a.cli.get(f"/api/ano/status?ref={ref}").json(); confere("obrigado acha a página", j["pago"] and j["area"].endswith("minha.html?t=" + x["token"]), j)
    kiwify(a, "order_approved", ref=ref, proximo="2027-02-05T13:00:00.000Z")
    confere("aviso repetido não duplica", quantas(a, "santo_ano_assin") == 1 and quantas(a, "santo_ano_pagos") == 1)
    r.vai("2027-02-05T14:00:00"); kiwify(a, "subscription_renewed", order="O2", acesso="2027-03-05T00:00:00Z")
    confere("renovação estende", linha(a, id="S1")["pago_ate"] == "2027-03-05" and quantas(a, "santo_ano_pagos") == 2)
    r.vai("2027-03-06T14:00:00"); kiwify(a, "subscription_late", order="O3", status="refused")
    x = linha(a, id="S1"); confere("atrasada mantém 5 dias", x["status"] == "atrasada" and a.M.tem_acesso(x) and not a.M.tem_acesso(x, dt.date(2027, 3, 11)))
    kiwify(a, "order_rejected", order="O3", status="refused"); confere("cartão recusado não mexe", linha(a, id="S1")["status"] == "atrasada")
    r.vai("2027-03-08T14:00:00"); kiwify(a, "subscription_renewed", order="O3", freq="monthly")
    x = linha(a, id="S1"); confere("pagou o atraso: volta, com 31 dias a partir de hoje", x["status"] == "ativa" and x["pago_ate"] == "2027-04-08", x["pago_ate"])
    kiwify(a, "subscription_canceled", order="O3", status="paid")
    x = linha(a, id="S1"); confere("cancelamento com order_status paid cancela mesmo", x["status"] == "cancelada" and a.M.tem_acesso(x, dt.date(2027, 4, 8)) and not a.M.tem_acesso(x, dt.date(2027, 4, 9)), x["status"])
    confere("e-mail de cancelamento com a data", espera_email(a, "foi cancelada") and "8 de abril" in emails(a, "foi cancelada")[0])
    kiwify(a, "order_approved", order="O3"); confere("aprovação repetida depois do cancelamento não reativa", linha(a, id="S1")["status"] == "cancelada")
    confere("cancelar de novo não repete o e-mail", kiwify(a, "subscription_canceled", order="O3").status_code == 200 and time.sleep(.2) is None and len(emails(a, "foi cancelada")) == 1)
    # voltou a assinar com o mesmo e-mail: a mesma página
    tok = x["token"]; ref2 = "z1b2c3d4e5f6g7h8"; a.cli.post("/api/ano/pedido", json={"ref": ref2, "plano": "anual", "quiz": {**QUIZ, "santo": "jose"}})
    kiwify(a, "order_approved", order="O9", sub="S2", ref=ref2, valor=14700, freq="yearly", acesso="2028-03-08T00:00:00Z")
    x = linha(a, id="S2"); confere("volta com a mesma página e o santo novo", x and x["token"] == tok and x["plano"] == "anual" and json.loads(x["dados"])["santo"] == "jose" and quantas(a, "santo_ano_assin") == 1, x)
    kiwify(a, "order_refunded", order="O9", sub="S2", status="refunded")
    confere("reembolso corta na hora", linha(a, id="S2")["status"] == "reembolsada" and not a.M.tem_acesso(linha(a, id="S2")))
    kiwify(a, "subscription_canceled", order="O9", sub="S2"); confere("cancelamento depois do reembolso não devolve o acesso", linha(a, id="S2")["status"] == "reembolsada")
    kiwify(a, "order_approved", order="O9", sub="S2"); confere("aprovação atrasada depois do reembolso é ignorada", linha(a, id="S2")["status"] == "reembolsada")
    # ordem trocada e identificadores faltando
    kiwify(a, "chargeback", order="X1", sub="SX", email="b@teste.com", status="chargedback"); kiwify(a, "order_approved", order="X1", sub="SX", email="b@teste.com")
    confere("reembolso que chegou antes da aprovação vale", linha(a, id="SX") is None)
    confere("cancelamento de quem não existe não quebra", kiwify(a, "subscription_canceled", order="N1", sub="N1", email="n@teste.com").status_code == 200)
    kiwify(a, "order_approved", order="P1", sub=None, email="p@teste.com", valor=14700); x = linha(a, email="p@teste.com")
    confere("sem dados da assinatura: deduz o plano anual pelo valor", x["plano"] == "anual" and x["pago_ate"] == "2028-03-08", x)
    kiwify(a, "order_refunded", order="P1", sub=None, email="p@teste.com", status="refunded"); confere("reembolso acha pelo pedido", linha(a, email="p@teste.com")["status"] == "reembolsada")
    kiwify(a, "", order="Q1", sub="SQ", email="q@teste.com", status="paid"); confere("aviso só com order_status", linha(a, id="SQ")["status"] == "ativa")
    kiwify(a, "compra_aprovada", order="Q2", sub="SR", email="r@teste.com"); confere("nome do evento em português", linha(a, id="SR")["status"] == "ativa")
    # duas assinaturas ao mesmo tempo no mesmo e-mail (presente): páginas diferentes
    kiwify(a, "order_approved", order="Q3", sub="SR2", email="r@teste.com"); confere("segunda assinatura ativa tem página própria", linha(a, id="SR2") and linha(a, id="SR2")["token"] != linha(a, id="SR")["token"])
    # pagamento antes do quiz
    ref3 = "k1b2c3d4e5f6g7h8"; kiwify(a, "order_approved", order="K1", sub="K1", email="k@teste.com", ref=ref3)
    j = a.cli.get(f"/api/ano/status?ref={ref3}").json(); confere("pagou sem quiz: manda para o sorteio", j["pago"] and "/?t=" in j["area"], j)
    a.cli.post("/api/ano/pedido", json={"ref": ref3, "plano": "mensal", "quiz": QUIZ}); confere("quiz que chega depois completa a assinatura", linha(a, id="K1")["dados"])
    # outros produtos seguem o caminho de sempre
    n = quantas(a, "santo_ano_assin"); kiwify(a, "order_approved", order="Z1", sub=None, email="z@teste.com", produto="Meu Santo Protetor"); confere("outro produto não cria assinatura aqui", quantas(a, "santo_ano_assin") == n)
    velho = a.M.evento_kiwify; a.M.evento_kiwify = lambda *x: 1 / 0
    confere("erro no módulo devolve 500, para a Kiwify mandar de novo", kiwify(a, "order_approved", order="E1", sub="E1").status_code == 500); a.M.evento_kiwify = velho
    confere("segredo errado", a.cli.post("/webhook/kiwify/errado", json={}).status_code == 404)


def nova(a, email="ana@teste.com", hora="9", santo="rita", nomes=("Maria", "João"), ate="2027-12-31", inicio="2027-01-01", **mais):
    tok = "tok" + os.urandom(10).hex(); dados = {"nome": "Ana", "nomes": list(nomes), "santo": santo, "intencao": a.C.SANTOS[santo]["intencoes"][0], "ano": "luta", "hora": hora}
    v = {"id": "I" + tok, "token": tok, "email": email, "nome": "Ana", "status": "ativa", "plano": "mensal", "valor": 1990, "dados": json.dumps(dados), "pago_ate": ate, "inicio": inicio, "criado": inicio + "T10:00:00", "atualizado": inicio + "T10:00:00", **mais}
    with a.S.db() as c:
        c.execute(f"INSERT INTO santo_ano_assin({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
    return tok


def g_pagina(tmp):
    a = carregar(tmp); r = Relogio(a.M, "2027-02-11T10:00:00"); t = nova(a); g = lambda u: a.cli.get(u); p = lambda u, **j: a.cli.post(u, json=j)
    j = g(f"/api/ano/area?t={t}").json()
    confere("página de hoje", j["ok"] and j["santo"]["id"] == "rita" and j["hoje"]["rotulo"] == "Nossa Senhora de Lourdes" and "Maria e João" in j["hoje"]["oracao"] and j["pode_pedir"] and j["pedida"] is None, j)
    confere("não vaza e-mail nem código interno", "ana@teste.com" not in json.dumps(j) and "I" + t not in json.dumps(j))
    confere("link errado", g("/api/ano/area?t=" + "x" * 24).status_code == 404 and g("/api/ano/area?t='").status_code == 400 and g("/api/ano/area").status_code == 400)
    # oração pedida
    confere("texto curto", p("/api/ano/oracao", t=t, texto="oi").status_code == 400)
    j = p("/api/ano/oracao", t=t, texto="Meu marido faz uma cirurgia amanhã").json(); confere("oração pedida", j["ok"] and j["pedida"]["apoio"] == ["saude"] and "rogai por" in j["pedida"]["oracao"], j)
    idp = j["pedida"]["id"]; confere("uma por dia", p("/api/ano/oracao", t=t, texto="outra oração agora").json()["erro"] == "ja_pediu")
    j = g(f"/api/ano/area?t={t}").json(); confere("a página mostra a de hoje", j["pedida"]["id"] == idp and not j["pode_pedir"])
    r.vai("2027-02-12T10:00:00")
    j = p("/api/ano/oracao", t=t, texto="não aguento mais viver, ele me bate").json(); confere("crise e violência mostram os telefones", j["pedida"]["apoio"] == ["cvv", "180"], j)
    # falha da IA devolve a vaga
    r.vai("2027-02-13T10:00:00"); velho = a.M.oracao_pedida; a.M.oracao_pedida = lambda *x: 1 / 0
    j = p("/api/ano/oracao", t=t, texto="quero morrer").json(); confere("IA fora do ar: ainda mostra o CVV e uma oração", j["erro"] == "tente_de_novo" and j["apoio"] == ["cvv"] and "Amém" in j["enquanto"], j)
    a.M.oracao_pedida = velho; confere("e a vaga do dia continua", p("/api/ano/oracao", t=t, texto="Obrigada por hoje").json()["ok"])
    # dois toques ao mesmo tempo
    r.vai("2027-02-14T10:00:00"); a.M.oracao_pedida = lambda *x: (time.sleep(.4), ("T", "Oração de teste. Amém."))[1]; res = []
    ts = [threading.Thread(target=lambda: res.append(p("/api/ano/oracao", t=t, texto="dois toques no botão").json())) for _ in range(3)]
    [x.start() for x in ts]; [x.join() for x in ts]; confere("dois toques geram uma oração só", sum(x["ok"] for x in res) == 1 and {x.get("erro") for x in res if not x["ok"]} == {"escrevendo"}, res); a.M.oracao_pedida = velho
    # pedido travado por reinício
    r.vai("2027-02-15T10:00:00")
    with a.S.db() as c:
        c.execute("INSERT INTO santo_ano_oracoes(token,data,pedido,criado) VALUES(?,?,?,?)", (t, "2027-02-15", "x", "2027-02-15T09:50:00"))
    confere("pedido travado se libera sozinho", g(f"/api/ano/area?t={t}").json()["pode_pedir"] and p("/api/ano/oracao", t=t, texto="agora vai sair").json()["ok"])
    # guardadas
    for d in ("2027-02-10", "2027-02-14", "2027-02-15"):
        a.M.texto_do_dia("rita", dt.date.fromisoformat(d))
    j = g(f"/api/ano/guardadas?t={t}").json(); confere("guardadas: dias anteriores, sem o de hoje", [x["d"] for x in j["dias"]] == ["2027-02-14", "2027-02-10"] and len(j["pedidas"]) == 5, j)
    confere("abre um dia", g(f"/api/ano/dia?t={t}&d=2027-02-10").json()["rotulo"] == "Quarta-feira de Cinzas")
    confere("não abre o futuro nem antes de assinar", g(f"/api/ano/dia?t={t}&d=2027-02-16").status_code == 404 and g(f"/api/ano/dia?t={t}&d=2026-12-30").status_code == 404 and g(f"/api/ano/dia?t={t}&d=abc").status_code == 404)
    t2 = nova(a, "outra@teste.com"); p("/api/ano/apagar", t=t2, id=idp); confere("ninguém apaga a oração de outra pessoa", len(g(f"/api/ano/guardadas?t={t}").json()["pedidas"]) == 5)
    p("/api/ano/apagar", t=t, id=idp); confere("apagar", len(g(f"/api/ano/guardadas?t={t}").json()["pedidas"]) == 4 and quantas(a, "santo_ano_oracoes", "pedido LIKE '%cirurgia%'") == 0)
    hj = g(f"/api/ano/area?t={t}").json()["pedida"]["id"]; p("/api/ano/apagar", t=t, id=hj); confere("apagar a de hoje não dá outra vaga", not g(f"/api/ano/area?t={t}").json()["pode_pedir"])
    # ajustes
    j = p("/api/ano/ajustes", t=t, nomes=["rosa", "<script>", "Zé"] + ["Nome"] * 9, hora="21", email=False).json()
    confere("ajustes", j["nomes"][:2] == ["Rosa", "Zé"] and len(j["nomes"]) <= 8 and j["hora"] == "21" and j["email"] is False and "Rosa" in j["hoje"]["oracao"], j)
    confere("hora inválida", p("/api/ano/ajustes", t=t, hora="3").status_code == 400)
    # sair
    confere("abrir o link de sair não desliga", "Parar os e-mails" in g(f"/api/ano/sair?t={t2}").text and not linha(a, token=t2)["sem_email"])
    a.cli.post(f"/api/ano/sair?t={t2}", content="List-Unsubscribe=One-Click"); confere("um toque desliga", linha(a, token=t2)["sem_email"] == 1); confere("sair com link errado não quebra", g("/api/ano/sair?t=zz").status_code == 200)
    # reenviar
    confere("reenviar responde igual para quem não assina", p("/api/ano/reenviar", email="ninguem@teste.com").json() == p("/api/ano/reenviar", email="ANA@teste.com").json() == {"ok": True}); confere("link reenviado", espera_email(a, "O link da sua página") and t in emails(a, "O link da sua página")[0])
    p("/api/ano/reenviar", email="ana@teste.com"); time.sleep(.2); confere("não manda dois em seguida", len(emails(a, "O link da sua página")) == 1)
    # encerrada
    t3 = nova(a, "fim@teste.com", ate="2027-01-10", status="cancelada"); j = g(f"/api/ano/area?t={t3}").json(); confere("encerrada mostra o convite para voltar", j.get("encerrada") and "hoje" not in j)
    confere("encerrada não pede oração", p("/api/ano/oracao", t=t3, texto="uma oração").status_code == 403 and g(f"/api/ano/guardadas?t={t3}").status_code == 403)
    # sem quiz
    t4 = nova(a, "sem@teste.com", dados=None); confere("sem quiz manda para o sorteio", g(f"/api/ano/area?t={t4}").json()["falta_quiz"])
    confere("quiz inválido", p("/api/ano/dados", t=t4, quiz={**QUIZ, "santo": "x"}).status_code == 400 and p("/api/ano/dados", t=t4, quiz=None).status_code == 400)
    confere("quiz depois da compra", p("/api/ano/dados", t=t4, quiz=QUIZ).json()["area"].endswith(t4) and g(f"/api/ano/area?t={t4}").json()["nome"] == "Helena")
    p("/api/ano/dados", t=t4, quiz={**QUIZ, "santo": "jose"}); confere("o santo não muda depois do sorteio", g(f"/api/ano/area?t={t4}").json()["santo"]["id"] == "rita")
    # entradas estranhas
    confere("entradas estranhas não derrubam", all(a.cli.post("/api/ano/" + u, content=c).status_code in (400, 404, 422) for u in ("pedido", "dados", "ajustes", "push", "apagar", "reenviar", "oracao") for c in (b"", b"[1]", b"{", b'{"t":1,"ref":2}', b'{"t":{"a":1},"quiz":[]}')))
    confere("site liberado no CORS", g("/health") is not None and a.cli.get("/api/ano/area?t=x", headers={"Origin": "https://ano.meusantoprotetor.online"}).headers.get("access-control-allow-origin") == "https://ano.meusantoprotetor.online")


def g_envio(tmp):
    a = carregar(tmp); r = Relogio(a.M, "2027-01-05T10:00:00"); M = a.M
    kiwify(a, "order_approved", order="A1", sub="A1", email="nova@teste.com", proximo="2027-02-05"); M.boas_vindas(); confere("sem quiz não há boas-vindas", not emails(a))
    M.pedir_dados(); confere("espera 5 minutos antes de pedir o quiz", not emails(a)); r.vai("2027-01-05T10:06:00"); M.pedir_dados(); M.pedir_dados(); confere("pede o quiz uma vez", len(emails(a, "falta tirar o seu santo")) == 1 and "/?t=" in emails(a)[0])
    r.vai("2027-01-06T07:00:00"); M.pedir_dados(); r.vai("2027-01-08T10:00:00"); M.pedir_dados(); M.pedir_dados(); r.vai("2027-01-20T10:00:00"); M.pedir_dados(); confere("no máximo três lembretes", len(emails(a, "falta tirar o seu santo")) == 3, len(emails(a)))
    t = linha(a, id="A1")["token"]; a.cli.post("/api/ano/dados", json={"t": t, "quiz": QUIZ}); limpa(a); M.boas_vindas(); M.boas_vindas(); e = emails(a)
    confere("boas-vindas uma vez, com link e oração", len(e) == 1 and f"minha.html?t={t}" in e[0] and "Maria e João" in e[0] and "às 9h" in e[0], len(e))
    M.enviar_do_dia(); confere("no dia das boas-vindas não manda outra", len(emails(a)) == 1); limpa(a)
    # horário escolhido
    r.vai("2027-01-21T08:59:00"); M.enviar_do_dia(); confere("antes da hora não sai", not emails(a)); r.vai("2027-01-21T09:00:30"); M.enviar_do_dia(); M.enviar_do_dia(); e = emails(a)
    confere("na hora sai uma vez", len(e) == 1 and "Bom dia, Helena" in e[0] and "/api/ano/sair?t=" in e[0] and "Santa Rita" in e[0].split("-->")[0], e[0].split("-->")[0] if e else 0); limpa(a)
    r.vai("2027-01-21T22:00:00"); M.enviar_do_dia(); confere("não repete no mesmo dia", not emails(a)); r.vai("2027-01-22T14:00:00"); M.enviar_do_dia(); confere("servidor voltou à tarde: manda com atraso", "Boa tarde" in emails(a)[0]); limpa(a)
    r.vai("2027-01-23T23:30:00"); M.enviar_do_dia(); confere("de madrugada não manda", not emails(a))
    # quem não recebe
    r.vai("2027-01-24T21:10:00"); nova(a, "semmail@teste.com", "6", boas_vindas=1, sem_email=1); nova(a, "vencida@teste.com", "6", boas_vindas=1, status="cancelada", ate="2027-01-23"); nova(a, "reemb@teste.com", "6", boas_vindas=1, status="reembolsada")
    nova(a, "ultimo@teste.com", "21", boas_vindas=1, status="cancelada", ate="2027-01-24"); M.enviar_do_dia(); para = {re.search(r"para: (\S+)", x).group(1) for x in emails(a)}
    confere("só recebe quem tem acesso e quer e-mail", para == {"nova@teste.com", "ultimo@teste.com"}, para); confere("à noite diz boa noite", any("Boa noite" in x for x in emails(a))); limpa(a)
    # falha do Resend
    velho, tent = a.S.enviar_email, []
    def quebra(para, *x, **k):
        tent.append(para); raise RuntimeError("Resend 500")
    a.S.enviar_email = quebra; r.vai("2027-01-25T09:05:00"); M.enviar_do_dia(); n = len(tent); M.enviar_do_dia(); confere("falhou: espera antes de repetir", n >= 1 and len(tent) == n, tent)
    a.S.enviar_email = velho; M._espera.clear(); M.enviar_do_dia(); confere("e depois entrega", len(emails(a, "nova@teste.com")) == 1); limpa(a)
    # notificação
    pushes = []; M._push_pronto = lambda: True; os.environ.update(VAPID_PRIVADA="x", VAPID_PUBLICA="y"); fp = types.ModuleType("pywebpush")
    class Erro(Exception):
        def __init__(self, c): self.response = types.SimpleNamespace(status_code=c)
    def wp(subscription_info, data, **k):
        pushes.append((subscription_info["endpoint"], json.loads(data)))
        if "morto" in subscription_info["endpoint"]: raise Erro(410)
    fp.webpush, fp.WebPushException = wp, Erro; sys.modules["pywebpush"] = fp
    sub = lambda e: {"endpoint": e, "keys": {"p256dh": "B" * 40, "auth": "a" * 20}}; pp = lambda e: a.cli.post("/api/ano/push", json={"t": t, "sub": sub(e)}).status_code
    confere("aceita só os serviços de notificação conhecidos", pp("https://fcm.googleapis.com/fcm/send/1") == 200 and pp("https://web.push.apple.com/morto") == 200 and pp("https://interno.local/x") == 400 and pp("http://fcm.googleapis.com/x") == 400 and pp("https://fcm.googleapis.com.mau.com/x") == 400)
    r.vai("2027-01-26T09:05:00"); M.enviar_do_dia(); confere("notificação com o link da página", len(pushes) == 2 and pushes[0][1]["u"].endswith(t) and pushes[0][1]["b"], pushes); confere("aparelho desligado é esquecido", quantas(a, "santo_ano_push") == 1)
    a.cli.post("/api/ano/ajustes", json={"t": t, "email": False}); limpa(a); r.vai("2027-01-27T09:05:00"); M.enviar_do_dia(); confere("sem e-mail, a notificação continua", len(pushes) == 3 and not emails(a, "nova@teste.com"))
    # manutenção
    with a.S.db() as c:
        c.execute("INSERT INTO santo_ano_quiz VALUES('velho','{}','{}','mensal','2026-11-01T00:00:00')"); c.execute("INSERT INTO santo_ano_quiz VALUES('novo','{}','{}','mensal','2027-01-20T00:00:00')")
    tv = nova(a, "velha@teste.com", status="cancelada", ate="2026-10-01")
    with a.S.db() as c:
        c.execute("INSERT INTO santo_ano_oracoes(token,data,pedido,oracao,criado) VALUES(?,?,?,?,?)", (tv, "2026-09-01", "x", "y", "2026-09-01")); c.execute("INSERT INTO santo_ano_oracoes(token,data,pedido,oracao,criado) VALUES(?,?,?,?,?)", (t, "2026-09-01", "x", "y", "2026-09-01"))
    nova(a, "atraso@teste.com", ate="2027-01-20"); av = []; a.S.alerta_admin = lambda s, x: av.append(x); M.manutencao(); M.manutencao()
    confere("apaga o que a privacidade promete", quantas(a, "santo_ano_quiz", "ref='velho'") == 0 and quantas(a, "santo_ano_quiz", "ref='novo'") == 1 and quantas(a, "santo_ano_oracoes", f"token='{tv}'") == 0 and quantas(a, "santo_ano_oracoes", f"token='{t}'") == 1)
    confere("avisa uma vez sobre renovação que não chegou", len(av) == 1 and "atraso@teste.com" in av[0], av)
    # volume: 300 pessoas no mesmo horário, poucos textos escritos
    for i in range(300):
        nova(a, f"v{i}@teste.com", "9", list(a.C.SANTOS)[i % 24], boas_vindas=1)
    limpa(a); r.vai("2027-01-28T09:01:00"); n0 = quantas(a, "santo_ano_textos"); M.enviar_do_dia(); confere("300 pessoas recebem, com 24 textos", len(emails(a, "para: v")) == 300 and quantas(a, "santo_ano_textos") - n0 <= 24, (len(emails(a)), quantas(a, "santo_ano_textos") - n0))


BOA = {"titulo": "Entregar o ano", "frase": "Santa Rita viveu cerca de quarenta anos no mosteiro, e continuou a rezar por quem amava.",
       "oracao": "Senhor, Santa Rita Vos procurou depois de perder tudo o que tinha. Eu também trago perdas que não sei explicar. Ficai comigo na mesa, na porta de casa e na madrugada. Ensinai-me a rezar por quem me feriu e a recomeçar sem pressa. Que a minha casa conheça a Vossa paz.",
       "gesto": "Reze uma Ave-Maria por alguém difícil."}


def g_ia(tmp):
    a = carregar(tmp, MOCK_IA="0", ANTHROPIC_API_KEY="falsa"); Relogio(a.M, "2027-01-05T10:00:00"); a.S.CFG["MOCK_IA"] = "0"; import anthropic
    ped, fila = [], []
    class Falso:
        def __init__(self, **k):
            self.beta = types.SimpleNamespace(messages=types.SimpleNamespace(create=self.beta_create)); self.messages = types.SimpleNamespace(create=self.create); self.models = types.SimpleNamespace(list=lambda **k: [types.SimpleNamespace(id="x-haiku-9"), types.SimpleNamespace(id="x-opus-9"), types.SimpleNamespace(id="x-opus-8")])
        def resposta(self, k):
            ped.append(k); f = fila.pop(0) if fila else BOA
            if isinstance(f, Exception): raise f
            return types.SimpleNamespace(stop_reason=f.get("_stop", "end_turn"), content=[types.SimpleNamespace(type="text", text=json.dumps({x: y for x, y in f.items() if x != "_stop"}))])
        def beta_create(self, **k): return self.resposta(k)
        def create(self, **k): return self.resposta(k)
    anthropic.Anthropic = Falso; d = dt.date(2027, 1, 5); M = a.M
    t = M.texto_do_dia("rita", d); confere("usa o texto da IA", t["oracao"] == BOA["oracao"] and quantas(a, "santo_ano_textos", "ia=1") == 1)
    confere("sem modelo no .env, usa o mais novo da linha principal", ped[0]["model"] == "x-opus-9", ped[0]["model"]); confere("pede com reserva e formato fixo", ped[0]["fallbacks"] == "default" and ped[0]["output_config"]["format"]["type"] == "json_schema" and "temperature" not in ped[0] and "thinking" not in ped[0])
    os.environ["SANTO_ANO_MODELO"] = "meu-modelo"; M.texto_do_dia("jose", d); confere("modelo do .env manda", ped[-1]["model"] == "meu-modelo")
    n = len(ped); M.texto_do_dia("rita", d); confere("não escreve de novo", len(ped) == n)
    ent = json.loads(ped[0]["messages"][0]["content"]); confere("a IA recebe só o fato do dia e nenhum dado de assinante", ent["fato"] in a.C.TRACOS["rita"] and "@" not in ped[0]["messages"][0]["content"], ent)
    p = a.C.plano_do_dia("rita", d); ruim = lambda **k: {**BOA, **k}; O = BOA["oracao"]
    for nome, j in {"promessa": ruim(oracao=O + " Tudo vai dar certo."), "garantia": ruim(frase=BOA["frase"] + " Deus vai curar."), "tu": ruim(oracao=O + " Eu confio em ti."), "data inventada": ruim(frase=BOA["frase"].replace("cerca", "desde 1420, cerca")), "hora do dia": ruim(gesto="Nesta manhã, reze uma Ave-Maria."),
                    "marcação": ruim(titulo="**Entrega**"), "curta": ruim(oracao="Senhor, ajudai-me."), "longa": ruim(oracao=O * 4), "declarar": ruim(oracao=O + " Eu declaro a vitória."), "faltando": {"titulo": "Oi"}, "sem Senhor": ruim(oracao=O.replace("Senhor", "Olá", 1))}.items():
        try:
            M.conferir_dia(j, p); confere("recusa " + nome, False)
        except (ValueError, KeyError):
            confere("recusa " + nome, True)
    confere("tira o Amém repetido", not M.conferir_dia(ruim(oracao=O + " Amém."), p)["oracao"].endswith("Amém.")); confere("aceita palavras comuns com 'vai' e 'te'", M.conferir_dia(ruim(gesto="Pergunte a quem vai chegar como foi o dia."), p))
    dd = d + dt.timedelta(days=1); fila[:] = [ruim(oracao="x"), BOA]; confere("uma resposta ruim: tenta de novo", M.texto_do_dia("rita", dd)["oracao"] == O)
    dd = d + dt.timedelta(days=2); fila[:] = [{**BOA, "_stop": "refusal"}]; confere("recusa no preparo antecipado: não grava, tenta depois", M.texto_do_dia("rita", dd, definitivo=False) is None and M.texto_salvo("rita", dd) is None)
    fila[:] = [RuntimeError("fora do ar")]; confere("na hora de enviar, sai o texto fixo", M.texto_do_dia("rita", dd) == a.C.texto_fixo("rita", dd) and quantas(a, "santo_ano_textos", "ia=0") == 1)
    dd = d + dt.timedelta(days=9); M._espera[f"txrita{dd}"] = time.time() + 600; n = len(ped); confere("IA acabou de falhar: a fila de envio não espera", M.texto_do_dia("rita", dd) == a.C.texto_fixo("rita", dd) and len(ped) == n); M._espera.clear()
    dd = d + dt.timedelta(days=3); fila[:] = [TypeError("fallbacks"), TypeError("output_config"), BOA]; confere("SDK antigo", M.texto_do_dia("rita", dd)["oracao"] == O and "JSON" in ped[-1]["system"])
    # oração pedida
    PED = {"titulo": "A cirurgia de amanhã", "oracao": "Senhor, eu Vos entrego o Pedro e a cirurgia que se aproxima. " + O[8:] + " Santa Rita de Cássia, rogai por nós. Amém."}
    r = {"dados": {"nome": "Ana", "nomes": ["Pedro"], "santo": "rita", "intencao": "saude"}}; fila[:] = [PED]; confere("oração pedida pela IA", M.oracao_pedida(r, "quero morrer")[0] == PED["titulo"] and json.loads(ped[-1]["messages"][0]["content"])["alerta_crise"] is True)
    fila[:] = [{**PED, "oracao": PED["oracao"].replace("Amém.", "")}, {**PED, "oracao": PED["oracao"] + " Deus vai curar. Amém."}]
    try: M.oracao_pedida(r, "teste de texto"); confere("oração ruim é recusada", False)
    except ValueError: confere("oração ruim é recusada", True)
    # preparo: só os santos em uso, hoje e amanhã
    with a.S.db() as c: c.execute("DELETE FROM santo_ano_textos")
    nova(a, santo="pio"); nova(a, "z@teste.com", santo="pio"); nova(a, "w@teste.com", santo="luzia", status="cancelada", ate="2027-01-01"); a.cli.post("/api/ano/pedido", json={"ref": "a" * 16, "quiz": {**QUIZ, "santo": "clara"}}); fila.clear(); n = len(ped); M.preparar_textos()
    with a.S.db() as c: usados = {(x["santo"], x["data"]) for x in c.execute("SELECT santo, data FROM santo_ano_textos")}
    confere("prepara hoje e amanhã, só para santos em uso", usados == {(s, x) for s in ("pio", "clara") for x in ("2027-01-05", "2027-01-06")} and len(ped) - n == 4, usados)
    # avisos de crise e violência
    for tx, esp in {"quero sumir do mapa": ["cvv"], "penso em suicídio": ["cvv"], "meu filho se corta e quer morrer": ["cvv"], "meu marido me bateu": ["180"], "sofro ameaças do meu ex": ["180"], "exame de câncer da minha mãe": ["saude"], "obrigada pela casa nova": [], "quero matar a saudade da minha mãe": [], "vontade de comer melhor": []}.items():
        confere("aviso: " + tx, M.apoio_para(tx) == esp, M.apoio_para(tx))


def g_convite(tmp):
    a = carregar(tmp); r = Relogio(a.M, "2026-12-29T10:00:00"); M, S = a.M, a.S
    import santo_ano_convite as V
    def compra(email, sku="santo", status="enviado", nome="Helena Souza", dados=None, quando="2026-12-01T10:00:00"):
        cli = S.cliente(email, nome)
        with S.db() as c:
            if dados:
                c.execute("UPDATE clientes SET dados=? WHERE email=?", (json.dumps(dados), email))
            c.execute("INSERT INTO compras(email,sku,pedido,status,criado,atualizado) VALUES(?,?,?,?,?,?)", (email, sku, "P" + email, status, quando, quando))
        return cli
    com = compra("com@t.com", dados={"santo": {"nome": "HELENA", "dia": 13, "mes": 6}}, quando="2026-12-10T10:00:00")
    compra("sem@t.com", "consagracao", nome="maria <b>"); compra("astro@t.com", "ano" if "ano" not in S.SKUS_SANTO else "mapa"); compra("reemb@t.com", status="reembolsado")
    compra("naopago@t.com", status="aguardando_dados"); compra("oferta@t.com"); compra("assina@t.com"); compra("saiu@t.com"); nova(a, "assina@t.com")
    a.cli.get("/sair?t=" + S.cliente("saiu@t.com")["token"])
    with S.db() as c:
        c.execute("INSERT INTO ofertas VALUES('oferta@t.com','biblioteca-auto',1,'2026-12-28T09:00:00')")
    confere("quem recebe o convite 1, do mais recente ao mais antigo", V.quem_recebe(1) == ["com@t.com", "sem@t.com"], V.quem_recebe(1))
    confere("o convite 2 espera o 1", V.quem_recebe(2) == [])
    CFGJS = (RAIZ / "site" / "config.js").read_text(encoding="utf-8")
    pronto = CFGJS.replace('CHECKOUT_MENSAL: ""', 'CHECKOUT_MENSAL: "https://pay.kiwify.com.br/a"').replace('CHECKOUT_ANUAL: ""', 'CHECKOUT_ANUAL: "https://pay.kiwify.com.br/b"').replace("SERVIDOR_PRONTO: false", "SERVIDOR_PRONTO: true")
    no_ar = {"t": CFGJS}
    V.httpx = types.SimpleNamespace(get=lambda u, **k: types.SimpleNamespace(text=no_ar["t"], raise_for_status=lambda: None))
    v = V.ler_site(); confere("site incompleto é percebido", v["falta"] == ["CHECKOUT_MENSAL", "CHECKOUT_ANUAL", "SERVIDOR_PRONTO: true"], v)
    def roda(*args, resposta=""):
        import builtins, contextlib, io
        saida, antes = io.StringIO(), builtins.input
        builtins.input = lambda p="": (saida.write(p), resposta)[1]
        try:
            with contextlib.redirect_stdout(saida):
                V.main(list(args))
        except SystemExit as e:
            saida.write(str(e))
        finally:
            builtins.input = antes
        return saida.getvalue()
    S.CFG["EMAIL_REMETENTE_SANTO"] = ""
    confere("remetente da outra marca não envia", "outra marca" in roda("enviar", "1", "10", resposta="ENVIAR") or "mapadaalma" not in M._m()["remetente"])
    S.CFG["EMAIL_REMETENTE_SANTO"] = "Meu Santo Protetor <contato@meusantoprotetor.online>"
    confere("site incompleto não envia", "falta no config.js" in roda("enviar", "1", "10", resposta="ENVIAR") and not emails(a))
    no_ar["t"] = pronto; v = V.ler_site(); confere("preços do site", v == {"mensal": 19.9, "anual": 147.0, "falta": []}, v)
    confere("sem a palavra certa, não envia", "Cancelado" in roda("enviar", "1", "10", resposta="sim") and not emails(a))
    r.vai("2026-12-29T22:00:00"); confere("de noite, não envia", "entre 8h e 21h" in roda("enviar", "1", "10", resposta="ENVIAR") and not emails(a)); r.vai("2026-12-29T10:00:00")
    confere("comando errado só mostra a ajuda", "contar" in roda("enviar", "3", "10") and not emails(a))
    confere("contar não envia", "2 pessoas" in roda("contar") and not emails(a))
    confere("respeita o limite", "1 enviados" in roda("enviar", "1", "1", resposta="ENVIAR") and len(emails(a)) == 1)
    e = emails(a, "com@t.com")[0]
    confere("convite 1: nome, santo do nascimento e link", "Helena, qual santo" in e and "Santo Antônio" in e and "utm_campaign=convite-1" in e and "ano.meusantoprotetor.online" in e)
    confere("convite 1: saída, opcional e marca certa", f"/sair?t={com['token']}" in e and "Assinar é opcional" in e and "mapa astral" not in e.lower() and "contato@meusantoprotetor.online" in e.split("-->")[0])
    roda("enviar", "1", "10", resposta="ENVIAR"); e = emails(a, "sem@t.com")[0]
    confere("sem data de nascimento e com nome estranho", "2027 está chegando" in e and "<b>," not in e and "Qual santo vai" in e)
    confere("ninguém recebe o 1 duas vezes", "Ninguém" in roda("enviar", "1", "10", resposta="ENVIAR") and len(emails(a)) == 2)
    confere("a oferta da Biblioteca respeita o convite", S.db().execute("SELECT COUNT(*) FROM ofertas WHERE campanha='santo-ano'").fetchone()[0] == 2)
    r.vai("2027-01-01T10:00:00"); confere("depois de 3 dias, ainda não", V.quem_recebe(2) == [])
    r.vai("2027-01-02T10:00:00"); nova(a, "sem@t.com"); confere("convite 2: 4 dias depois e só para quem não assinou", V.quem_recebe(2) == ["com@t.com"], V.quem_recebe(2)); limpa(a)
    real = S.enviar_email; S.enviar_email = lambda *x, **k: (_ for _ in ()).throw(RuntimeError("Resend 429"))
    V.time = types.SimpleNamespace(sleep=lambda s: None); n = V.enviar(2, 10, v); S.enviar_email = real
    confere("se o envio falha, a pessoa continua na fila", n == 0 and V.quem_recebe(2) == ["com@t.com"])
    roda("enviar", "2", "10", resposta="ENVIAR"); e = emails(a, "com@t.com")[0]
    confere("convite 2: preço do site, IA, garantia e último e-mail", all(t in e for t in ("R$ 19,90", "R$ 147", "inteligência artificial", "Garantia de 7 dias", "último e-mail", "nomes de exemplo")))
    limpa(a); roda("teste", "eu@t.com"); confere("teste manda os dois só para um e-mail e não conta como envio", len(emails(a, "eu@t.com")) == 2 and len(emails(a)) == 2 and S.db().execute("SELECT COUNT(*) FROM ofertas WHERE email='eu@t.com'").fetchone()[0] == 0)


def g_conteudo(tmp):
    a = carregar(tmp); C = a.C; D = dt.date
    confere("memória em domingo cede o lugar ao domingo; solenidade não", C.festa(dt.date(2027, 8, 22)) is None and C.festa(dt.date(2027, 12, 12)) is None and C.festa(dt.date(2028, 8, 22)) and C.festa(dt.date(2027, 8, 15))[0].startswith("Assun") and C.festa(dt.date(2029, 6, 24))[0].startswith("Nascimento de S"))
    confere("24 santos iguais aos do site", subprocess.run(["node", str(RAIZ / "ferramentas" / "exportar_santos.js"), "--confere"]).returncode == 0 and len(C.SANTOS) == 24 and set(C.TRACOS) == set(C.SANTOS) and all(len(v) >= 6 for v in C.TRACOS.values()))
    confere("Páscoa", [C.pascoa(y) for y in (2025, 2026, 2027, 2028, 2030)] == [D(2025, 4, 20), D(2026, 4, 5), D(2027, 3, 28), D(2028, 4, 16), D(2030, 4, 21)])
    for d, n in {D(2027, 1, 1): "Santa Maria, Mãe de Deus", D(2027, 1, 3): "Epifania", D(2027, 2, 10): "Quarta-feira de Cinzas", D(2027, 3, 19): "São José", D(2027, 3, 25): "Quinta-feira Santa", D(2027, 4, 5): "Anunciação", D(2027, 5, 9): "Dia das Mães", D(2027, 5, 16): "Pentecostes", D(2027, 5, 27): "Corpus Christi",
                 D(2027, 6, 4): "Sagrado Coração", D(2027, 8, 8): "Dia dos Pais", D(2027, 10, 12): "Aparecida", D(2027, 11, 2): "Fiéis Defuntos", D(2027, 11, 28): "Advento", D(2027, 12, 25): "Natal", D(2026, 12, 31): "Último dia do ano"}.items():
        confere(f"festa em {d}", n in (C.festa(d) or ("",))[0], C.festa(d))
    confere("tempos", [C.tempo(x)[0] for x in (D(2026, 12, 30), D(2027, 1, 5), D(2027, 2, 9), D(2027, 2, 10), D(2027, 3, 27), D(2027, 3, 28), D(2027, 5, 16), D(2027, 5, 17), D(2027, 11, 27), D(2027, 11, 28), D(2027, 12, 25))] == ["natal", "abertura", "abertura", "quaresma", "quaresma", "pascoa", "pascoa", "comum", "comum", "advento", "natal"])
    ruins, vistos = [], {}
    for sid in C.SANTOS:
        ant = None
        for i in range(800):
            d = D(2026, 12, 27) + dt.timedelta(days=i); t, dd = C.texto_fixo(sid, d), {"santo": sid, "intencao": C.SANTOS[sid]["intencoes"][i % len(C.SANTOS[sid]["intencoes"])], "nomes": [["Maria", "João"], [], ["Zé"]][i % 3]}
            o = C.oracao_completa(t, dd, d)
            if a.M.RE_TU.search(o) or a.M.RE_RUIM.search(o + t["frase"] + t["gesto"]) or a.M.RE_HORA.search(o + t["frase"]) or "  " in o or not o.endswith("Amém.") or not 120 < len(o) < 700 or t["oracao"] == ant or "{" in o or "Senhor, Senhor" in o: ruins.append((sid, d.isoformat(), o))
            ant = t["oracao"]
    confere("800 dias de texto fixo para cada santo, sem repetir o do dia anterior", not ruins, ruins[:3])
    todos = " ".join(x for v in C.TRACOS.values() for x in v) + json.dumps(C.TEMAS, ensure_ascii=False) + json.dumps([list(x) for x in list(C._FIXAS.values()) + list(C._MOVEIS.values())], ensure_ascii=False)
    confere("sem promessa, sem travessão e sem emoji nos textos", not re.search(r"garant|com certeza|—|[\U0001F000-\U0001FFFF]", todos), re.findall(r".{20}(?:garant|com certeza|—).{20}", todos))


def g_instalador(tmp):
    roda = lambda *x: subprocess.run([sys.executable, "instalar_santo_ano.py", *x], cwd=tmp, capture_output=True, text=True); orig = (REPO / "servidor" / "servidor.py").read_bytes(); alvo = tmp / "servidor.py"
    feito = alvo.read_bytes(); confere("quatro encaixes", feito.count("# [santo_ano] início".encode()) == 4)
    confere("rodar de novo não muda", "já estava" in roda().stdout and alvo.read_bytes() == feito); confere("cópia do original guardada", any(f.read_bytes() == orig for f in tmp.glob("servidor.py.antes-*")))
    confere("desfazer volta ao original", roda("--desfazer").returncode == 0 and alvo.read_bytes() == orig)
    alvo.write_bytes(orig.replace(b"nomes_produtos = _produtos_no_payload(p)", b"nomes_produtos = outra(p)")); antes = alvo.read_bytes(); q = roda(); confere("servidor diferente: não mexe e explica", q.returncode and "webhook" in q.stderr and alvo.read_bytes() == antes, q.stderr)
    alvo.write_bytes(orig); (tmp / "santo_ano_santos.json").rename(tmp / "x.json"); q = roda(); confere("faltando arquivo: não mexe", q.returncode and alvo.read_bytes() == orig); (tmp / "x.json").rename(tmp / "santo_ano_santos.json"); roda()
    # o servidor.py da VPS pode ser mais novo que o da referência
    alvo.write_bytes(orig); q = roda("--conferir"); confere("conferir diz que pode e não mexe", q.returncode == 0 and "Pode instalar" in q.stdout and alvo.read_bytes() == orig, q.stderr)
    novo = orig.replace(b"def _moldura(", b"def _moldura_nova("); alvo.write_bytes(novo); q = roda(); confere("função que sumiu: não mexe e diz qual", q.returncode and "_moldura" in q.stderr and alvo.read_bytes() == novo, q.stderr)
    novo = re.sub(rb"(?m)^    status = ", b"    situacao = ", orig); alvo.write_bytes(novo); q = roda(); confere("variável do webhook que sumiu: não mexe", novo != orig and q.returncode and "status no webhook" in q.stderr and alvo.read_bytes() == novo, q.stderr)
    alvo.write_bytes(orig); roda()
    # sobe de verdade, com os trabalhadores ligados
    a = carregar(tmp)
    from fastapi.testclient import TestClient
    with TestClient(a.S.app) as c:
        confere("servidor sobe com o módulo", c.get("/health").status_code == 200 and a.M._trab["ok"])
        a.cli = c; ref = "a1b2c3d4e5f6g7h8"; c.post("/api/ano/pedido", json={"ref": ref, "plano": "mensal", "quiz": QUIZ}); kiwify(a, "order_approved", ref=ref); a.M.boas_vindas(); confere("compra real de ponta a ponta manda o e-mail", espera_email(a, "começou"))
    # comandos
    env = {**os.environ, "MOCK_IA": "1"}; cmd = lambda *x: subprocess.run([sys.executable, "santo_ano.py", *x], cwd=tmp, capture_output=True, text=True, env=env); passo = [cmd(*x) for x in (["diagnostico"], ["status"], ["buscar", "helena@teste.com"], ["trocar", "helena@teste.com", "jose"], ["textos"], ["santos"], ["previa", "rita", "2"], ["refazer", "rita", "2027-02-10"], ["teste", "c@teste.com", "pio"], ["trocar", "x@x.com", "nada"], [])]
    confere("comandos rodam", all(x.returncode == 0 for x in passo[:9]) and passo[9].returncode and "diagnostico" in passo[10].stdout, [x.stderr[-400:] for x in passo[:9] if x.returncode])
    confere("diagnóstico vê os encaixes e o nome", "OK     ganchos" in passo[0].stdout and "OK     o nome 'Meu Santo do Ano'" in passo[0].stdout and "OK     o nome não se confunde" in passo[0].stdout, passo[0].stdout)
    confere("status conta a receita", "Assinantes ativos: 1" in passo[1].stdout and "R$ 19,90" in passo[1].stdout, passo[1].stdout); confere("trocar o santo", json.loads(linha(a, id="S1")["dados"])["santo"] == "jose"); confere("teste manda o e-mail", emails(a, "c@teste.com") and "minha.html?t=" in passo[8].stdout)
    # módulo quebrado não derruba os outros produtos
    (tmp / "santo_ano.py").write_text("isto não é python"); q = subprocess.run([sys.executable, "-c", "import servidor; print('SUBIU', servidor._santo_ano)"], cwd=tmp, capture_output=True, text=True, env=env); confere("módulo quebrado: o servidor sobe assim mesmo", "SUBIU None" in q.stdout, q.stderr[-300:])


GRUPOS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("g_")}
if __name__ == "__main__":
    if len(sys.argv) > 1:
        t = montar()
        try:
            GRUPOS[sys.argv[1]](t)
        finally:
            os.chdir("/"); shutil.rmtree(t, ignore_errors=True)
        print(f"{sys.argv[1]}: {ok} ok, {falhas} falhas"); sys.stdout.flush(); os._exit(bool(falhas))
    ps = [subprocess.Popen([sys.executable, __file__, g], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for g in GRUPOS]
    ruim = False
    for p in ps:
        s = p.communicate()[0]; ruim |= bool(p.returncode)
        print(s.strip() if p.returncode else s.strip().splitlines()[-1])
    sys.exit(ruim)
