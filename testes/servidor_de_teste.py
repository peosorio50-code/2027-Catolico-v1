"""Sobe o servidor.py de verdade com o Meu Santo do Ano, para o teste das páginas no navegador (testes/teste_area.js). Porta em argv[1].
Só para teste: IA e e-mail de mentira, e uma rota /teste/... para simular a Kiwify e mudar o estado."""
import datetime as dt, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teste_servidor as T  # noqa: E402

porta, tmp = int(sys.argv[1]), T.montar()
a = T.carregar(tmp)
import uvicorn  # noqa: E402

H = dt.date.today()


@a.S.app.post("/teste/nova")
def nova(j: dict):
    t = T.nova(a, j.get("email", "ana@teste.com"), inicio=(H - dt.timedelta(days=5)).isoformat(), ate=j.get("ate", (H + dt.timedelta(days=20)).isoformat()), **({"dados": None} if j.get("semquiz") else {}), **({"status": j["status"]} if j.get("status") else {}))
    for i in range(1, 4):
        a.M.texto_do_dia("rita", H - dt.timedelta(days=i))
    return {"t": t}


@a.S.app.post("/teste/paga")
def paga(j: dict):
    return {"s": T.kiwify(a, "order_approved", order=j["order"], sub=j["order"], ref=j.get("ref")).status_code}


@a.S.app.post("/teste/ia")
def ia(j: dict):
    a.S.CFG["MOCK_IA"] = "1" if j["ok"] else "0"  # sem MOCK e sem chave de verdade, a IA falha
    a.M._chamar_ia = lambda *x: (_ for _ in ()).throw(RuntimeError("fora do ar"))
    return {}


try:
    uvicorn.run(a.S.app, host="127.0.0.1", port=porta, log_level="error")
finally:
    os.chdir("/"); shutil.rmtree(tmp, ignore_errors=True)
