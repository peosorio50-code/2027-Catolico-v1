"""Encaixa o Meu Santo do Ano no servidor.py que já está rodando, sem trocar o resto do arquivo.

  ./venv/bin/python instalar_santo_ano.py              instala (pode rodar de novo: não duplica)
  ./venv/bin/python instalar_santo_ano.py --desfazer   tira os encaixes e deixa o servidor.py como estava

Antes de mudar, guarda uma cópia em servidor.py.antes-santo-ano-<data>. Se algum ponto de encaixe não for encontrado, não muda nada e diz qual faltou.
"""
import ast, datetime as dt, os, pathlib, re, shutil, sys

AQUI = pathlib.Path(__file__).resolve().parent
INI, FIM = "# [santo_ano] início (instalar_santo_ano.py)", "# [santo_ano] fim"

# (nome, linha de referência, antes ou depois dela, recuo, código)
ENCAIXES = [
    ("endereço do site (CORS)", r"^app\.add_middleware\(CORSMiddleware", "antes", 0,
     'origens.add(os.environ.get("SANTO_ANO_SITE", "https://ano.meusantoprotetor.online").rstrip("/"))'),
    ("rotas", r'^@app\.on_event\("startup"\)', "antes", 0,
     'try:  # Meu Santo do Ano: santo_ano.py, tabelas santo_ano_*. Se o módulo faltar ou quebrar, o resto do servidor sobe normalmente\n'
     '    import santo_ano as _santo_ano  # noqa: E402\n'
     '    app.include_router(_santo_ano.router)\n'
     'except Exception:\n'
     '    _santo_ano = None\n'
     '    log.exception("santo_ano: módulo não carregou (as assinaturas do Meu Santo do Ano não serão entregues)")'),
    ("início dos envios", r"^def _iniciar\(\):", "depois", 4,
     'try:\n'
     '    if _santo_ano:\n'
     '        _santo_ano.iniciar()\n'
     'except Exception:\n'
     '    log.exception("santo_ano: não iniciou")'),
    ("webhook da Kiwify", r"^    nomes_produtos = _produtos_no_payload\(p\)", "depois", 4,
     'if _santo_ano and _santo_ano.eh_santo_ano(nomes_produtos):  # assinatura Meu Santo do Ano\n'
     '    try:\n'
     '        _santo_ano.evento_kiwify(p, status, email, nomes_produtos)\n'
     '    except Exception:\n'
     '        log.exception("santo_ano: webhook falhou para %s", email); alerta_admin("Meu Santo do Ano: webhook falhou", traceback.format_exc())\n'
     '        raise HTTPException(500)  # a Kiwify manda de novo; o evento_kiwify pode rodar duas vezes sem duplicar\n'
     '    nomes_produtos = [n for n in nomes_produtos if not _santo_ano.eh_santo_ano([n])]\n'
     '    if not nomes_produtos:\n'
     '        return {"ok": True}'),
]
PRECISA = ["origens", "log", "alerta_admin", "traceback", "HTTPException", "os"]


def limpar(src):
    return re.sub(rf"^[ ]*{re.escape(INI)}\n.*?^[ ]*{re.escape(FIM)}\n", "", src, flags=re.S | re.M)


def encaixar(src):
    faltam = [f"o nome {n}" for n in PRECISA if not re.search(rf"\b{n}\b", src)]
    for nome, ref, onde, recuo, codigo in ENCAIXES:
        achados = list(re.finditer(ref + r".*\n", src, flags=re.M))
        if len(achados) != 1:
            faltam.append(f"{nome} (achei {len(achados)} pontos, esperava 1)")
            continue
        e = " " * recuo
        bloco = "".join(e + linha + "\n" for linha in [INI, *codigo.split("\n"), FIM])
        pos = achados[0].start() if onde == "antes" else achados[0].end()
        src = src[:pos] + bloco + src[pos:]
    return src, faltam


def main():
    alvo = AQUI / "servidor.py"
    if not alvo.exists():
        sys.exit("Não achei o servidor.py. Rode este comando dentro da pasta do servidor.")
    for f in ("santo_ano.py", "santo_ano_conteudo.py", "santo_ano_santos.json"):
        if not (AQUI / f).exists():
            sys.exit(f"Falta o arquivo {f} nesta pasta. Nada foi mudado.")
    original = alvo.read_text(encoding="utf-8")
    desfazer = "--desfazer" in sys.argv
    novo, faltam = limpar(original), []
    if not desfazer:
        novo, faltam = encaixar(novo)
    if faltam:
        sys.exit("Nada foi mudado. Não encontrei no servidor.py: " + "; ".join(faltam) + ".\nMande este texto para o Claude ajustar.")
    try:
        ast.parse(novo)
    except SyntaxError as e:
        sys.exit(f"Nada foi mudado: o servidor.py ficaria com erro na linha {e.lineno}.")
    if novo == original:
        print("Nada a fazer: " + ("os encaixes não estavam instalados." if desfazer else "já estava instalado."))
        return
    copia = AQUI / f"servidor.py.antes-santo-ano-{dt.datetime.now():%Y%m%d-%H%M%S}"
    shutil.copy2(alvo, copia)
    tmp = alvo.with_suffix(".py.novo")
    tmp.write_text(novo, encoding="utf-8")
    shutil.copymode(alvo, tmp)
    if hasattr(os, "chown"):  # o serviço roda com um usuário próprio: o arquivo continua sendo dele
        os.chown(tmp, alvo.stat().st_uid, alvo.stat().st_gid)
    os.replace(tmp, alvo)
    print(("Encaixes retirados." if desfazer else "Instalado: 4 encaixes no servidor.py.") + f" Cópia do anterior: {copia.name}\nAgora reinicie o serviço.")


if __name__ == "__main__":
    main()
