/* ============================================================
   Meu Santo do Ano: CONFIGURAÇÃO DO SITE
   É o único arquivo que você precisa editar antes de subir.
   ============================================================ */
window.CFG = {
  // Links do checkout da Kiwify, um para cada plano. Ex.: "https://pay.kiwify.com.br/AbCdEf1"
  // Enquanto estiverem vazios, o botão de assinar só mostra um aviso: ninguém consegue comprar.
  CHECKOUT_MENSAL: "",
  CHECKOUT_ANUAL: "",

  // Preços mostrados na página. O preço que vale é o da Kiwify: mantenha igual.
  PRECO_MENSAL: 19.90,
  PRECO_ANUAL: 147,
  PLANO_PADRAO: "mensal",                        // plano que já vem marcado: "mensal" ou "anual"
  VENDA_ABERTA: true,                            // false = esconde a compra (o quiz grátis continua)

  API: "https://api.mapadaalma.online",          // o servidor do Meu Santo Protetor
  SERVIDOR_PRONTO: false,                        // true só depois de instalar o módulo desta assinatura no servidor (rota /api/ano/pedido)

  PIXEL: "1108457205151516",                     // pixel do Meta (o mesmo do Meu Santo Protetor)
  DOMINIO: "meusantoprotetor.online",            // o pixel e o contador só ligam neste domínio e nos subdomínios (testes não sujam os números)
  LINK: "https://ano.meusantoprotetor.online",   // endereço desta página (vai no convite do WhatsApp)
  CONTATO: "contato@meusantoprotetor.online",
  SITE_SANTO: "https://meusantoprotetor.online"
};
