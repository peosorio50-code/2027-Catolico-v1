# Meu Santo do Ano (Meu Santo Protetor)

Quiz grátis em que a pessoa responde cinco perguntas, tira um papel de um cestinho e recebe um santo para rezar com ele em 2027. Depois do sorteio, a página oferece a assinatura: uma oração pronta por dia e uma oração feita na hora, com as palavras dela.

**Para pôr no ar:** [docs/COMO-SUBIR.md](docs/COMO-SUBIR.md). O zip sai com `bash ferramentas/montar_zip.sh`.

**Para divulgar:** [docs/TEXTOS-KIWIFY-E-ANUNCIOS.md](docs/TEXTOS-KIWIFY-E-ANUNCIOS.md), com as peças em `kit/`.

| Arquivo | O que é |
|---|---|
| `site/config.js` | **O único que você edita:** links do checkout, preços, pixel e domínio |
| `site/index.html`, `site/estilo.css` | A página de venda (início, quiz, sorteio, revelação e oferta) |
| `site/minha.html` | A página da assinante. Não tem pixel |
| `site/obrigado.html` | Depois do pagamento: espera a confirmação e abre a página da assinante |
| `site/santos.js` | Os 24 santos e os textos deles. Depois de mudar, rode `node ferramentas/exportar_santos.js` |
| `site/simbolos.js`, `site/sw.js` | Os desenhos e a notificação do celular |
| `servidor/santo_ano.py` | Assinatura, envios diários, IA, página da assinante e comandos |
| `servidor/santo_ano_conteudo.py` | Fatos de cada santo, orações por tempo da Igreja e calendário |
| `servidor/instalar_santo_ano.py` | Encaixa o módulo no `servidor.py` da VPS, sem trocar o arquivo |
| `servidor/santo_ano_convite.py` | Convite por e-mail para quem já é cliente. Só envia quando alguém roda o comando |
| `criativos/` | A fonte das imagens e dos vídeos. Para refazer: `node criativos/render.js` (ou `estaticos`, ou `videos`, com o nome da peça) |

## Como funciona
- **Antes de pagar:** o quiz roda no navegador. Só no clique de assinar as respostas vão para o servidor, com um código que segue no checkout (`s2`, e `sck` no formato `ano-<código>`).
- **Pagamento:** a Kiwify avisa o webhook que já existe. O tipo do aviso manda, e não o `order_status`, porque o cancelamento chega com o pedido ainda "pago".
- **Acesso:** quem cancela continua até o fim do período pago. Reembolso corta na hora. Pagamento atrasado tem 5 dias de folga, e assinatura ativa sem aviso de renovação tem 15, com alerta para o administrador.
- **A oração do dia** é escrita uma vez por santo e por data, e serve para todas as assinantes daquele santo. A intenção e os nomes de cada uma entram depois. Por isso, o custo dela não cresce com o número de assinantes. São no máximo 24 textos por dia.
- **A IA só recebe fatos conferidos** (`TRACOS`), e o texto passa por regras: sem promessa, sem data inventada, com Deus tratado por "Vós". Se falhar, sai a oração fixa do tempo da Igreja.
- **Crise e violência:** se o pedido falar disso, a página mostra o 188 ou o 180 antes da oração, mesmo com a IA fora do ar.
- **Privacidade:** quiz sem assinatura é apagado em 60 dias, e as orações pedidas, 90 dias depois do fim da assinatura.

## Testes
```bash
node testes/teste_site.js
```
```bash
python testes/teste_servidor.py
```
```bash
PYTHON=python node testes/teste_area.js
```
Os dois últimos usam o `servidor.py` do repositório `produto-religioso` (variável `PRODUTO_RELIGIOSO`) e precisam de `fastapi httpx anthropic pywebpush uvicorn`.

## O que falta confirmar com a operação real
- As datas que a Kiwify manda no aviso da assinatura: conferir na primeira compra (passo 17 do guia).
- O `clube.py` e o `folego.py` da VPS não estão no repositório. Nos testes, eles são de mentira.
