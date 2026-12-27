# Meu Santo do Ano (Meu Santo Protetor)

Quiz grátis em que a pessoa responde cinco perguntas, tira um papel de um cestinho e recebe um santo para rezar com ele em 2027. Depois do sorteio, a página oferece a assinatura com duas orações por dia.

| Arquivo | O que é |
|---|---|
| `site/config.js` | **O único que você edita:** links do checkout, preços, pixel e domínio |
| `site/santos.js` | Os 24 santos e os textos das orações |
| `site/index.html`, `site/estilo.css` | A página (início, quiz, sorteio, revelação e oferta) |
| `site/simbolos.js` | Os desenhos (cestinho, papéis, santinhos) |
| `site/privacidade.html` | Política de privacidade |
| `testes/teste_site.js` | Teste ponta a ponta: `node testes/teste_site.js` |

## Como funciona
- O quiz roda inteiro no navegador. As respostas ficam no aparelho da pessoa e o santo não muda se ela voltar.
- Cada intenção tem seis santos, e o papel escolhido é sorteado de verdade entre eles.
- O pixel e o contador só ligam no domínio de `DOMINIO`, para os testes não sujarem os números.
- No clique de assinar, o link da Kiwify leva a origem do anúncio (`utm_*`), o santo (`s1`) e o código do quiz (`s2` e `sck`, no formato `ano-<código>`).

## Antes de vender
1. Criar na Kiwify o produto de assinatura com os planos mensal e anual. O nome **não pode ter "2027"**, porque o servidor usa esse trecho para outro produto.
2. Fazer o módulo do servidor: rota `/api/ano/pedido`, webhook da assinatura, oração da manhã, oração do dia e página do assinante. A página de vendas já promete tudo isso, além de acesso até o fim do período pago e troca de santo a pedido.
3. Só então preencher `CHECKOUT_MENSAL` e `CHECKOUT_ANUAL`, e mudar `SERVIDOR_PRONTO` para `true`. Enquanto os links estão vazios, ninguém consegue comprar.
