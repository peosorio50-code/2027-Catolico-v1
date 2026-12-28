"""Convite do Meu Santo do Ano para quem JÁ É CLIENTE do Meu Santo Protetor. Nada sai sozinho: só quando alguém roda o comando.

Na VPS, em /opt/mapadaalma, nesta ordem:
  ./venv/bin/python santo_ano_convite.py contar          quantas pessoas recebem cada e-mail (não envia nada)
  ./venv/bin/python santo_ano_convite.py teste EMAIL     manda os dois e-mails só para você
  ./venv/bin/python santo_ano_convite.py enviar 1 300    manda o e-mail 1 para até 300 pessoas (pede confirmação)
  ./venv/bin/python santo_ano_convite.py enviar 2 300    o e-mail 2, para quem recebeu o 1 há 4 dias ou mais e não assinou

Só recebe quem comprou um produto católico e recebeu. Fica de fora quem pediu para não receber ofertas, quem teve reembolso, quem já assinou
e quem recebeu qualquer oferta nos últimos 2 dias. Cada pessoa recebe cada e-mail uma vez só. Os envios ficam na tabela ofertas (campanha santo-ano).
"""
import datetime as dt, html as H, json, re, sys, time
import httpx
import santo_ano as M

S = M.S
CAMPANHA, INTERVALO, ESPERA_2 = "santo-ano", 2, 4  # dias


def ler_site():
    """Lê o config.js que está no ar: preços e se a venda está mesmo pronta. Assim o e-mail nunca fala um preço diferente do da página."""
    t = httpx.get(M.site() + "/config.js", timeout=20, follow_redirects=True)
    t.raise_for_status()
    t = re.sub(r"(?m)(^|\s)//.*$", "", t.text)
    txt = lambda k: (re.search(rf'\b{k}\s*:\s*"([^"]*)"', t) or [0, ""])[1]
    num = lambda k: float((re.search(rf"\b{k}\s*:\s*([\d.]+)", t) or [0, 0])[1])
    liga = lambda k: bool(re.search(rf"\b{k}\s*:\s*true\b", t))
    falta = [n for n, ok in (("CHECKOUT_MENSAL", txt("CHECKOUT_MENSAL")), ("CHECKOUT_ANUAL", txt("CHECKOUT_ANUAL")), ("PRECO_MENSAL", num("PRECO_MENSAL")),
                             ("PRECO_ANUAL", num("PRECO_ANUAL")), ("SERVIDOR_PRONTO: true", liga("SERVIDOR_PRONTO")), ("VENDA_ABERTA: true", liga("VENDA_ABERTA"))) if not ok]
    return {"mensal": num("PRECO_MENSAL"), "anual": num("PRECO_ANUAL"), "falta": falta}


def _reais(v):
    return f"R$ {v:.2f}".replace(".", ",").replace(",00", "")


def quem_recebe(vez):
    skus = tuple(S.SKUS_SANTO)
    marca = ",".join("?" * len(skus)); d = M.hoje()
    with S.db() as c:
        base = [r[0] for r in c.execute(f"SELECT email, MAX(atualizado) u FROM compras WHERE status='enviado' AND sku IN ({marca}) GROUP BY email ORDER BY u DESC", skus)]
        fora = {r[0] for r in c.execute("SELECT DISTINCT email FROM compras WHERE status='reembolsado'")}
        fora |= {r[0] for r in c.execute("SELECT DISTINCT email FROM santo_ano_assin WHERE id NOT LIKE 'teste-%'")}
        feitas = {(r[0], r[1]): r[2] for r in c.execute("SELECT email, vez, enviado FROM ofertas WHERE campanha=?", (CAMPANHA,))}
        ultimo = {r[0]: r[1] for r in c.execute("SELECT email, MAX(enviado) FROM ofertas GROUP BY email")}
    fora |= S._nao_enviar()
    antes = lambda quando, dias: dt.date.fromisoformat(quando[:10]) <= d - dt.timedelta(days=dias)
    r = []
    for e in base:
        if e.lower() in fora or (e, vez) in feitas or (e in ultimo and not antes(ultimo[e], INTERVALO)):
            continue
        if vez == 2 and not ((e, 1) in feitas and antes(feitas[(e, 1)], ESPERA_2)):
            continue
        r.append(e)
    return r


def _nome_e_santo(cli):
    """O nome e, se a pessoa informou a data de nascimento em outro produto, o santo daquele dia."""
    try:
        import santos
        z = json.loads(cli.get("dados") or "{}").get("santo") or {}
        nome = z.get("nome") or cli.get("nome") or ""
        return M._nome(nome.split(" ")[0]) or "", santos.santo_do_dia(z["dia"], z["mes"])["nome"] if z.get("dia") else ""
    except Exception:
        return M._nome((cli.get("nome") or "").split(" ")[0]) or "", ""


def montar(cli, vez, precos):
    m = M._m(); nome, santo = _nome_e_santo(cli); n, st = H.escape(nome), H.escape(santo)
    sair = f'{m["api"].rstrip("/")}/sair?t={cli["token"]}'
    url = f"{M.site()}/?utm_source=email&utm_medium=clientes&utm_campaign=convite-{vez}&src=email_ano"
    chama = lambda t: f"{n}, {t}" if n else t[0].upper() + t[1:]
    quando = "2027 está chegando." if M.hoje().year < 2027 else "2027 está só começando."
    if vez == 1:
        assunto, titulo, botao = "Qual santo vai caminhar com você em 2027?", chama("qual santo vai caminhar com você em 2027?"), "Tirar o meu papel"
        corpo = ((f"<p>Você já conhece o santo do dia em que nasceu: <b>{st}</b>. Agora pode conhecer mais um companheiro de oração, o santo do ano.</p>" if st else f"<p>{quando} Que tal rezar o ano inteiro na companhia de um santo?</p>")
                 + "<p>Santa Faustina conta no Diário (n. 360) que, no dia 1º de janeiro, as irmãs tiravam por sorteio um padroeiro para o ano. Preparamos um sorteio assim: você responde cinco perguntas, tira um papel do cestinho e recebe um santo para rezar com ele em 2027, já com a primeira oração.</p>"
                 "<p>É de graça e leva um minuto.</p>")
        fim = "Depois do sorteio, quem quiser pode assinar para receber uma oração por dia com esse santo. Assinar é opcional."
    else:
        assunto, titulo, botao = "Uma oração por dia, com o nome de quem você ama", chama("reze 2027 com o seu santo, um dia de cada vez"), "Fazer o sorteio e ver os planos"
        corpo = ("<p>Quem faz o sorteio do santo de 2027 pode continuar o ano com ele. Na assinatura Meu Santo do Ano, você recebe:</p>"
                 "<ul style='padding-left:18px;margin:10px 0'><li>uma oração nova por dia, no horário que você escolher;</li><li>os nomes de quem você ama dentro da oração;</li>"
                 "<li>um pedido por dia, com a oração escrita na hora com a ajuda de inteligência artificial;</li><li>as festas e os tempos da Igreja durante o ano.</li></ul>"
                 "<p>Um trecho, com nomes de exemplo:</p><p style='font-family:Georgia,serif;font-size:19px;line-height:1.5;background:#fff6df;border-radius:10px;padding:16px 18px;margin:0'>"
                 "Dai a Maria e João saúde, paz e a certeza do Vosso amor. Santa Rita de Cássia, rogai por nós. Amém.</p>"
                 f"<p style='text-align:center;margin:20px 0 0'><b style='font-size:22px'>{_reais(precos['mensal'])}</b> por mês ou {_reais(precos['anual'])} por ano.<br>Cancele quando quiser. Garantia de 7 dias.</p>")
        fim = "Este é o último e-mail que mandamos para convidar você para o Meu Santo do Ano."
    html = S._moldura(f'<h2 style="font-family:Georgia,serif;font-weight:normal;font-size:26px;line-height:1.2;margin:0 0 12px;color:#17295A">{titulo}</h2>{corpo}{S._botao(H.escape(url), botao)}'
                      f'<p style="font-size:13px;color:#6b6385">{fim}</p><p style="font-size:13px;color:#6b6385">Você recebe este convite porque já comprou no Meu Santo Protetor. '
                      f'Não quer mais receber ofertas? <a href="{H.escape(sair)}" style="color:#6b6385">Clique aqui</a> e não mandamos mais.</p>', fundo=m["fundo"], m=m)
    return assunto, html, m["remetente"], {"List-Unsubscribe": f"<{sair}>"}


def mandar(email, vez, precos):
    assunto, html, rem, cab = montar(S.cliente(email), vez, precos)
    S.enviar_email(email, assunto, html, remetente=rem, headers=cab)


def enviar(vez, limite, precos):
    """Marca antes de mandar: se cair no meio, ninguém recebe duas vezes. Se o envio falhar, desmarca."""
    foi = seguidas = 0
    for e in quem_recebe(vez)[:limite]:
        with S._lock, S.db() as c:
            if not c.execute("INSERT OR IGNORE INTO ofertas(email,campanha,vez,enviado) VALUES(?,?,?,?)", (e, CAMPANHA, vez, M.agora())).rowcount:
                continue
        try:
            mandar(e, vez, precos); foi += 1; seguidas = 0
        except Exception as x:
            with S._lock, S.db() as c:
                c.execute("DELETE FROM ofertas WHERE email=? AND campanha=? AND vez=?", (e, CAMPANHA, vez))
            seguidas += 1; M.log.warning("convite do santo do ano falhou: %s", x)
            if seguidas == 3:
                print(f"Parei: três falhas seguidas. A última: {str(x)[:200]}"); break
            time.sleep(3 if S.CFG.get("RESEND_API_KEY") else 0)
        M._ritmo()
        if foi and foi % 50 == 0:
            print(f"  {foi} enviados")
    return foi


def main(a):
    M.tabelas()
    cmd = a[0] if a else ""
    if cmd not in ("contar", "teste", "enviar") or (cmd == "teste" and len(a) < 2) or (cmd == "enviar" and (len(a) < 3 or a[1] not in ("1", "2") or not a[2].isdigit())):
        return print(__doc__)
    if cmd == "contar":
        return print(f"E-mail 1 (convite para o sorteio grátis): {len(quem_recebe(1))} pessoas\nE-mail 2 (o que vem na assinatura): {len(quem_recebe(2))} pessoas")
    if "mapadaalma" in M._m()["remetente"]:
        sys.exit("Não enviei: o remetente é da outra marca. Preencha EMAIL_REMETENTE_SANTO no .env.")
    try:
        v = ler_site()
    except Exception as e:
        sys.exit(f"Não enviei: o site não abriu ({type(e).__name__}). Suba o site antes.")
    if v["falta"]:
        sys.exit("Não enviei: falta no config.js que está no ar: " + ", ".join(v["falta"]))
    if cmd == "teste":
        for vez in (1, 2):
            mandar(a[1].strip().lower(), vez, v); M._ritmo()
        return print("Mandei os dois e-mails para " + a[1])
    vez, limite = int(a[1]), int(a[2])
    if not 8 <= M.agora_sp().hour < 21:
        sys.exit("Não enviei: mande entre 8h e 21h, no horário de Brasília.")
    n = min(limite, len(quem_recebe(vez)))
    if not n:
        return print("Ninguém para receber agora.")
    if input(f"O e-mail {vez} vai para {n} clientes. Para confirmar, digite ENVIAR: ").strip() != "ENVIAR":
        return print("Cancelado. Nada foi enviado.")
    print(f"Pronto: {enviar(vez, limite, v)} enviados.")


if __name__ == "__main__":
    main(sys.argv[1:])
