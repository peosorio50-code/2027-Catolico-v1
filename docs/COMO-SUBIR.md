# Meu Santo do Ano: como subir

O site fica no Cloudflare Pages, em `ano.meusantoprotetor.online`. As rotas ficam no servidor do Meu Santo (`/opt/mapadaalma`). Não precisa de porta, túnel nem domínio novo.

**Tudo vem no zip `meu-santo-do-ano.zip`:**
- `servidor/`: cinco arquivos que vão para `/opt/mapadaalma`. **O `servidor.py` não vem no zip**: o `instalar_santo_ano.py` encaixa o produto no que já está rodando.
- `site/`: a pasta que vai para o Cloudflare Pages.
- `kit/`: imagens da Kiwify, criativos e vídeos dos anúncios.
- `docs/`: este passo a passo e os textos prontos (`TEXTOS-KIWIFY-E-ANUNCIOS.md`).

**Terminais:** **Mac** é o seu computador. **VPS** é o servidor de sempre. Onde aparecer `ENDERECO_DA_VPS`, use o mesmo endereço dos outros produtos.

**Atenção ao nome:** o arquivo se chama `santo_ano.py` porque na VPS já existe um `ano.py`, de outro produto. Não renomeie.

---

## Parte 1: Kiwify

1. **Crie o produto de assinatura `Meu Santo do Ano`**, com garantia de 7 dias e dois planos:
   - mensal: R$ 19,90;
   - anual: R$ 147,00.

   **O nome não pode ter "2027"**, porque o servidor usa esse trecho para outro produto. Se a Kiwify não der um link de checkout para cada plano, crie dois produtos: `Meu Santo do Ano (mensal)` e `Meu Santo do Ano (anual)`. O servidor reconhece os dois.
   A descrição, a imagem do produto, as cores e os banners do checkout estão no `TEXTOS-KIWIFY-E-ANUNCIOS.md`.

   **Ligue também o pixel do Meta no produto, o mesmo dos outros.** Quem avisa a compra ao Meta é a Kiwify, não o site: sem isso, o anúncio não aprende quem compra.
2. **Página de obrigado:** `https://ano.meusantoprotetor.online/obrigado.html`
3. **Webhook:** edite o webhook que já existe para o Meu Santo e marque também este produto. Confira se estão marcados, além dos de sempre: **assinatura renovada, assinatura atrasada, assinatura cancelada, reembolso e chargeback**. Assim o token não muda, e o `.env` também não.
4. **Copie os dois links de checkout** (mensal e anual). Eles vão no `config.js`, na parte 3.

## Parte 2: servidor

5. **Mac:** abra o Terminal dentro da pasta `meu-santo-do-ano` e mande os arquivos:
   ```bash
   scp -o ServerAliveInterval=20 servidor/* root@ENDERECO_DA_VPS:/opt/mapadaalma/
   ```
6. **VPS:** deixe os arquivos com o mesmo dono dos outros e confira se dá para instalar. Este comando não muda nada:
   ```bash
   cd /opt/mapadaalma && chown --reference=servidor.py santo_ano* instalar_santo_ano.py && ./venv/bin/python instalar_santo_ano.py --conferir
   ```
   Se aparecer `Pode instalar`, instale:
   ```bash
   cd /opt/mapadaalma && ./venv/bin/python instalar_santo_ano.py
   ```
   Tem que aparecer `Instalado: 4 encaixes no servidor.py`. O instalador guarda uma cópia do arquivo anterior. Se ele disser que **não encontrou** algum ponto, nada foi mudado: mande a mensagem para o Claude ajustar.
7. **VPS:** reinicie e confira:
   ```bash
   systemctl restart mapadaalma && sleep 4 && curl -s localhost:8010/health && cd /opt/mapadaalma && ./venv/bin/python santo_ano.py diagnostico
   ```
   Tem que aparecer `{"ok":true...}` e uma lista de `OK`. O que fazer se aparecer `FALTA`:

   | Linha | O que fazer |
   |---|---|
   | ganchos no servidor.py | repita o passo 6 |
   | o nome não se confunde | não venda ainda: mande a mensagem para o Claude |
   | RESEND_API_KEY ou remetente | complete o `.env` (passo 8) |
   | IA não respondeu | confira a chave e o saldo da IA. Enquanto isso, saem as orações fixas |
   | notificação no celular | pode vender assim: os e-mails funcionam, e o botão de notificação não aparece na página |

8. **VPS, só se faltar algo:** abra o `.env` com `nano /opt/mapadaalma/.env`. Nada aqui é obrigatório se o diagnóstico deu tudo `OK`. **Nunca mande o conteúdo do `.env` no chat.**

   | Linha | Para quê |
   |---|---|
   | `EMAIL_REMETENTE_SANTO` | remetente do Meu Santo, com o domínio verificado no Resend |
   | `VAPID_PRIVADA` e `VAPID_PUBLICA` | notificação no celular. São as mesmas do Clube Terço Diário |
   | `SANTO_ANO_MODELO` | fixa o modelo de IA. Vazio: o servidor escolhe o mais novo da conta |
   | `SANTO_ANO_ANTHROPIC_API_KEY` | uma chave de IA só para este produto. Vazio: usa a que já existe |

   Depois de mudar, repita o passo 7.
9. **VPS:** leia algumas orações antes de vender. O comando escreve sete dias de um santo e não salva nada:
   ```bash
   cd /opt/mapadaalma && ./venv/bin/python santo_ano.py previa rita 7
   ```
   Os códigos dos outros santos aparecem com `./venv/bin/python santo_ano.py santos`. Vale pedir para alguém que conheça bem a doutrina ler uma amostra.
10. **VPS:** mande um teste para você. Ele cria uma assinatura que dura dois dias:
    ```bash
    cd /opt/mapadaalma && ./venv/bin/python santo_ano.py teste SEU_EMAIL rita
    ```
    O link da página só abre depois da parte 3.

## Parte 3: site

11. **Mac:** abra `site/config.js` em um editor de texto e mude:
    - `CHECKOUT_MENSAL` e `CHECKOUT_ANUAL`: os links do passo 4;
    - `SERVIDOR_PRONTO`: `true`.
12. **Cloudflare:** Workers e Pages → Criar → Pages → Fazer upload de ativos. Nome do projeto: `santo-ano`. Arraste a pasta `site` e implante.
13. **No projeto:** Domínios personalizados → `ano.meusantoprotetor.online` → Ativar.
14. Espere uns minutos e abra `https://ano.meusantoprotetor.online`. Tem que aparecer "Qual santo vai caminhar com você em 2027?".

## Parte 4: teste de ponta a ponta (antes de qualquer anúncio)

15. **No celular:** faça o sorteio, toque em assinar e pague o plano mensal de verdade. A página de obrigado tem que mostrar "Abrir a minha página" em até uns minutos.
16. **Confira:**
    - a página abre com o santo do sorteio, o seu nome e os nomes que você escreveu;
    - o e-mail "O seu ano com…" chegou, e o remetente é o Meu Santo;
    - peça uma oração, e ela sai em alguns segundos;
    - em Ajustes, ligue a notificação.
17. **VPS:** confira a assinatura:
    ```bash
    cd /opt/mapadaalma && ./venv/bin/python santo_ano.py buscar EMAIL_DA_COMPRA
    ```
    Tem que aparecer `ativa`, `mensal` e `pago até` com a data da próxima cobrança. **Se a data estiver errada, avise o Claude antes de vender:** é o ponto que só um aviso real da Kiwify confirma.
18. **No e-mail de compra da Kiwify**, veja se há mesmo um link para gerenciar ou cancelar a assinatura. O site promete isso. Se não houver, avise para ajustarmos o texto.
19. **No dia seguinte**, confira se a oração chegou no horário escolhido.
20. **Cancele a assinatura.** Tem que chegar o e-mail "A sua assinatura foi cancelada", e a página continua aberta. Depois **peça o reembolso**: a página tem que fechar.

## Parte 5: divulgar

21. **Primeiro, quem já é cliente.** Na VPS, veja quantas pessoas recebem e mande os dois e-mails só para você:
    ```bash
    cd /opt/mapadaalma && ./venv/bin/python santo_ano_convite.py contar && ./venv/bin/python santo_ano_convite.py teste SEU_EMAIL
    ```
    Se estiver tudo certo, mande o primeiro e-mail para as 300 pessoas mais recentes. Ele pede para digitar `ENVIAR` antes de sair:
    ```bash
    cd /opt/mapadaalma && ./venv/bin/python santo_ano_convite.py enviar 1 300
    ```
    Repita uma vez por dia até acabar. Quatro dias depois, faça o mesmo com o segundo e-mail (`enviar 2 300`).
    - Só recebe quem comprou um produto católico e recebeu. Fica de fora quem pediu para sair, teve reembolso, já assinou ou recebeu outra oferta nos últimos 2 dias.
    - O comando não envia se o `config.js` que está no ar estiver incompleto, se o remetente for de outra marca ou se for tarde da noite.
    - Quem comprou só a oração do casamento ou a novena pelos filhos fica em outra tabela e não entra.
22. **Depois, os anúncios.** Legendas, títulos, links e a lista de peças estão no `TEXTOS-KIWIFY-E-ANUNCIOS.md`.

## No dia a dia

Todos na VPS, dentro de `/opt/mapadaalma`:

| Comando | Para quê |
|---|---|
| `./venv/bin/python santo_ano.py status` | assinantes, receita mensal, envios de hoje e funil |
| `./venv/bin/python santo_ano.py buscar EMAIL` | a situação de uma pessoa e o link dela |
| `./venv/bin/python santo_ano.py trocar EMAIL SANTO` | troca o santo de quem pediu |
| `./venv/bin/python santo_ano.py textos` | as orações de hoje e de amanhã |
| `./venv/bin/python santo_ano.py refazer SANTO 2027-01-15` | escreve de novo a oração de um dia |

**E-mails por mês:** cada assinante recebe uns 30. Some com os dos outros produtos e com os convites, e confira se cabe no plano do Resend. O grátis só permite 100 por dia; o Pro, 50 mil por mês.

## Para desfazer

Na VPS. Os outros produtos continuam como estavam, e os dados das assinantes ficam guardados:
```bash
cd /opt/mapadaalma && ./venv/bin/python instalar_santo_ano.py --desfazer && systemctl restart mapadaalma
```
Antes de desfazer, ponha `VENDA_ABERTA: false` no `config.js` e suba o site de novo, para ninguém comprar sem receber.
