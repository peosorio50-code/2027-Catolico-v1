"""Meu Santo do Ano: conteúdo fixo (fatos dos santos, temas de oração e calendário da Igreja no Brasil).

Os 24 santos vêm de santo_ano_santos.json, gerado do santos.js do site (node ferramentas/exportar_santos.js), para a página e o
servidor nunca discordarem. Aqui ficam:
  TRACOS   fatos conhecidos de cada santo. A IA só pode usar estes: ela não acrescenta datas, falas nem milagres.
  TEMAS    orações por tempo da Igreja. São o assunto do dia para a IA e o texto que sai quando a IA falha.
  FESTAS   as datas do ano, fixas e móveis, com o sentido de cada uma.
Toda oração fala com Deus em "Vós" e não cita a hora do dia, porque cada pessoa recebe em um horário.
"""
import datetime as dt, json, pathlib

_BASE = json.loads((pathlib.Path(__file__).parent / "santo_ano_santos.json").read_text(encoding="utf-8"))
SANTOS = {s["id"]: s for s in _BASE["santos"]}
INTENCOES = {x["id"]: x for x in _BASE["intencoes"]}
ANOS = {x["id"]: x for x in _BASE["anos"]}
HORAS = {x["id"]: x for x in _BASE["horas"]}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def curto(s):
    return s.get("curto") or s["nome"]


TRACOS = {
 "jose": [
  "O povo de Nazaré conhecia Jesus como o filho do carpinteiro (Mt 13,55). O ofício de São José fazia parte da casa.",
  "Quando não entendeu o que acontecia com Maria, São José não a expôs. Escutou a Deus e a recebeu em casa (Mt 1,19-24).",
  "São José se levantou de noite e levou o Menino e a mãe para o Egito (Mt 2,14). Não esperou o dia clarear.",
  "São José e Maria procuraram Jesus durante três dias, aflitos, até encontrá-lo no templo (Lc 2,46-48).",
  "O Evangelho resume São José em uma palavra: justo (Mt 1,19).",
  "Em 1870, a Igreja escolheu São José como seu padroeiro. Quem cuidou da família de Nazaré cuida também da nossa.",
  "O dia 1º de maio é dedicado a São José Operário. O trabalho simples também é caminho para Deus."],
 "rita": [
  "Santa Rita nasceu em Roccaporena, um povoado perto de Cássia, na Itália.",
  "Santa Rita perdeu o marido, assassinado, e rezou para que ninguém da família respondesse com vingança.",
  "Santa Rita perdeu também os dois filhos. E continuou a confiar em Deus.",
  "Santa Rita entrou no mosteiro já viúva, e ali viveu até o fim da vida.",
  "Santa Rita levou na testa uma ferida que a tradição liga aos espinhos da coroa de Jesus.",
  "Conta a tradição que Santa Rita, doente, pediu em pleno inverno uma rosa do seu antigo jardim. E a rosa estava lá.",
  "Santa Rita foi canonizada em 1900, mas o povo já rezava com ela havia séculos."],
 "monica": [
  "Santa Mônica nasceu em Tagaste, no norte da África, e ali criou os filhos.",
  "Um bispo consolou Santa Mônica dizendo que não podia se perder o filho de tantas lágrimas (Confissões, livro III).",
  "Santa Mônica atravessou o mar para ficar perto do filho, na Itália.",
  "Em Milão, Santa Mônica ouvia as pregações de Santo Ambrósio. Quem reza pelos outros também precisa se alimentar.",
  "Patrício, o marido de Santa Mônica, também encontrou a fé antes de morrer.",
  "Pouco antes de morrer, em Óstia, Santa Mônica conversou com o filho sobre a vida eterna (Confissões, livro IX).",
  "No fim da vida, Santa Mônica pediu uma coisa só: que se lembrassem dela no altar do Senhor (Confissões, livro IX)."],
 "ana": [
  "Os nomes de Sant’Ana e São Joaquim não estão na Bíblia. Chegaram até nós por um escrito cristão muito antigo.",
  "A tradição conta que Sant’Ana e São Joaquim esperaram muitos anos por um filho.",
  "Sant’Ana e São Joaquim são celebrados em 26 de julho. Por isso, a data virou o Dia dos Avós.",
  "Sant’Ana costuma ser pintada com Maria menina ao lado e um livro aberto.",
  "Sant’Ana é a avó de Jesus. A história da salvação passou pela casa de uma família.",
  "O nome de Sant’Ana está em igrejas de norte a sul do Brasil."],
 "gianna": [
  "Santa Gianna abriu um consultório em Mesero, perto de Milão, e ali atendia quem chegava.",
  "Santa Gianna escolheu a pediatria, e cuidava com atenção especial das mães, das crianças, dos idosos e dos pobres.",
  "Santa Gianna se casou em 1955 com Pietro, um engenheiro. Quis fazer da casa um lugar de Deus.",
  "Santa Gianna gostava de montanha, de esquiar e de música. A alegria também cabia na sua santidade.",
  "Na quarta gravidez, com um problema grave de saúde, Santa Gianna pediu que a vida da filha viesse primeiro.",
  "A filha por quem Santa Gianna deu a vida também se tornou médica.",
  "Santa Gianna foi canonizada em 2004: uma mãe, médica e esposa do nosso tempo."],
 "bosco": [
  "Aos nove anos, Dom Bosco teve um sonho que nunca esqueceu: devia conquistar os meninos com bondade, não com pancadas.",
  "Quando menino, Dom Bosco aprendeu truques e acrobacias para reunir os colegas e rezar com eles.",
  "Margarida, a mãe de Dom Bosco, foi morar com ele e cuidou dos meninos como se fossem dela.",
  "O jeito de educar de Dom Bosco cabia em três palavras: razão, religião e carinho.",
  "Dom Bosco ensinava ofícios aos jovens: alfaiate, sapateiro, marceneiro, tipógrafo.",
  "Dom Bosco confiava tudo a Nossa Senhora Auxiliadora, e construiu uma basílica para ela em Turim."],
 "bento": [
  "São Bento nasceu em Núrsia, na Itália, por volta do ano 480.",
  "Jovem estudante, São Bento deixou Roma e foi viver em silêncio em uma gruta, em Subiaco.",
  "São Bento fundou o mosteiro de Monte Cassino e ali viveu até o fim.",
  "A Regra de São Bento começa com uma palavra: escuta.",
  "São Bento pedia que o hóspede fosse recebido como o próprio Cristo.",
  "São Bento tinha uma irmã consagrada a Deus, Santa Escolástica. Os dois se ajudavam no caminho.",
  "Na Regra de São Bento, as ferramentas do trabalho merecem o mesmo cuidado que os vasos do altar."],
 "judas": [
  "São Judas Tadeu foi um dos doze que Jesus escolheu depois de passar a noite em oração (Lc 6,12-16).",
  "O Evangelho faz questão de esclarecer: este é o outro Judas, não o Iscariotes (Jo 14,22).",
  "Na Última Ceia, São Judas Tadeu perguntou a Jesus por que Ele se mostrava aos discípulos, e não ao mundo (Jo 14,22).",
  "Uma das cartas mais curtas do Novo Testamento leva o nome de Judas.",
  "São Judas Tadeu é celebrado junto com São Simão, também apóstolo. Ninguém segue Jesus sozinho.",
  "São Judas Tadeu costuma ser representado com uma chama sobre a cabeça, lembrança de Pentecostes.",
  "No Brasil, muita gente vai à igreja no dia 28 de cada mês para rezar com São Judas Tadeu."],
 "paulo": [
  "Depois do encontro com Jesus, São Paulo ficou três dias sem enxergar, até que Ananias foi até ele e lhe impôs as mãos (At 9,9-18).",
  "Preso em Filipos, São Paulo rezava e cantava com Silas no meio da noite (At 16,25).",
  "São Paulo passou por naufrágios, prisões e noites sem dormir (2Cor 11,23-27). E continuou.",
  "São Paulo escreveu que a graça de Deus basta, e que a força se mostra na fraqueza (2Cor 12,9).",
  "São Paulo escreveu cartas a comunidades pequenas. A Igreja as lê até hoje na missa.",
  "São Paulo escreveu que, sem amor, nem as maiores obras aproveitam (1Cor 13).",
  "São Paulo trabalhava com as próprias mãos para não ser pesado a ninguém (1Ts 2,9)."],
 "dulce": [
  "O nome de batismo de Santa Dulce era Maria Rita. Dulce era o nome da mãe, que ela perdeu aos sete anos.",
  "Em 1949, Santa Dulce acolheu cerca de setenta doentes no galinheiro do convento, porque não havia outro lugar.",
  "Santa Dulce pedia ajuda na rua e no comércio para sustentar quem ela recolhia.",
  "Já muito doente, Santa Dulce recebeu a visita de São João Paulo II, em 1991.",
  "Santa Dulce foi canonizada em 2019. Salvador já a chamava de santa fazia tempo.",
  "Santa Dulce tinha a saúde frágil. Não foi por falta de dificuldade que ela serviu: foi por amor."],
 "camilo": [
  "São Camilo foi soldado, como o pai, e perdeu no jogo tudo o que tinha.",
  "Sem nada, São Camilo foi trabalhar na construção de um convento de capuchinhos. Ali a vida dele começou a mudar.",
  "A ferida na perna de São Camilo não sarou. Ele cuidou dos outros mesmo assim.",
  "São Camilo pedia que cada doente fosse cuidado como uma mãe cuida do filho único.",
  "Os religiosos de São Camilo levam uma cruz vermelha na roupa. É o sinal de quem está ali para cuidar.",
  "São Camilo é padroeiro dos doentes, dos enfermeiros e dos hospitais."],
 "luzia": [
  "Santa Luzia viveu em Siracusa e morreu por volta do ano 304, no tempo das perseguições.",
  "O nome de Santa Luzia está em uma das orações mais antigas da missa, a Oração Eucarística I.",
  "A tradição conta que Santa Luzia foi com a mãe doente rezar junto ao túmulo de Santa Águeda.",
  "A tradição conta que Santa Luzia repartiu com os pobres o que tinha.",
  "O dia de Santa Luzia cai no Advento, quando a Igreja espera a luz que é Jesus.",
  "Santa Luzia costuma ser pintada com os olhos em uma bandeja. O povo pede a intercessão dela pela saúde da vista."],
 "galvao": [
  "Frei Galvão projetou o Mosteiro da Luz e trabalhou na obra com as próprias mãos.",
  "Frei Galvão foi pregador, confessor e porteiro do convento. Abrir a porta também era a sua missão.",
  "Frei Galvão fazia a pé as suas viagens. Dava tempo de rezar no caminho.",
  "Em 1774, Frei Galvão ajudou a irmã Helena Maria a fundar o recolhimento que daria origem ao Mosteiro da Luz.",
  "Frei Galvão foi canonizado em São Paulo, em 2007, na cidade em que viveu e serviu.",
  "Frei Galvão está sepultado no Mosteiro da Luz, que ele mesmo ajudou a levantar."],
 "pio": [
  "O nome de batismo de Padre Pio era Francesco. Ele vinha de uma família de lavradores.",
  "Padre Pio viveu mais de cinquenta anos no mesmo convento, em San Giovanni Rotondo.",
  "Padre Pio levou no corpo as chagas de Jesus, e cobria as mãos para não chamar a atenção.",
  "Padre Pio passava horas no confessionário. Queria que cada pessoa voltasse para casa em paz com Deus.",
  "Padre Pio incentivou grupos de oração que hoje existem em muitos países.",
  "Padre Pio resumia o caminho em um conselho: reze, espere e não se preocupe.",
  "Quando fundou um hospital, Padre Pio escolheu o nome pensando em quem ia chegar: Casa Alívio do Sofrimento."],
 "teresinha": [
  "Santa Teresinha perdeu a mãe aos quatro anos. Aprendeu cedo a procurar o colo de Deus.",
  "Santa Teresinha foi até o Papa Leão XIII pedir licença para entrar no Carmelo mais cedo.",
  "Santa Teresinha escreveu as suas lembranças em um livro que o mundo inteiro lê: História de uma Alma.",
  "Santa Teresinha não saiu do convento, e é padroeira das missões. A oração chega aonde os pés não vão.",
  "Ainda menina, Santa Teresinha rezou por um condenado à morte que não conhecia.",
  "Santa Teresinha procurou o seu lugar na Igreja e o encontrou: “a minha vocação é o amor”.",
  "Os pais de Santa Teresinha, Luís e Zélia, também foram declarados santos.",
  "Quando a oração ficava seca, Santa Teresinha continuava ali. Ficar também é rezar."],
 "francisco": [
  "São Francisco sonhava ser cavaleiro. A prisão, depois de uma batalha, mudou o que ele sonhava.",
  "São Francisco tinha horror à lepra. Um dia desceu do cavalo e abraçou um leproso no caminho.",
  "Na igrejinha de São Damião, São Francisco entendeu que Deus lhe pedia para reconstruir a sua casa.",
  "São Francisco compôs o Cântico das Criaturas quando já estava doente e quase não enxergava.",
  "São Francisco chamava de irmãos o sol, a água e o vento.",
  "Em tempo de guerra, São Francisco foi desarmado conversar com o sultão do Egito.",
  "No monte Alverne, em 1224, São Francisco recebeu no corpo as chagas de Jesus."],
 "clara": [
  "Santa Clara deixou a casa da família em um Domingo de Ramos, ainda muito jovem.",
  "Dezesseis dias depois de Santa Clara, a irmã dela, Inês, seguiu o mesmo caminho.",
  "Mais tarde, a própria mãe de Santa Clara entrou para o mosteiro da filha.",
  "Santa Clara escreveu a regra da sua comunidade e a viu aprovada pouco antes de morrer.",
  "Santa Clara passou muitos anos doente. Da cama, continuou a cuidar das irmãs.",
  "Santa Clara costuma ser pintada com o Santíssimo nas mãos, lembrança do dia em que o mosteiro foi cercado e ela rezou.",
  "Santa Clara escreveu cartas cheias de carinho a Santa Inês de Praga, uma amiga distante."],
 "faustina": [
  "O nome de batismo de Santa Faustina era Helena. Ela era a terceira de dez filhos de uma família pobre.",
  "Santa Faustina trabalhou como empregada doméstica antes de entrar no convento.",
  "Santa Faustina teve poucos anos de escola. O Diário que ela escreveu é lido no mundo inteiro.",
  "A imagem de Jesus Misericordioso, com os raios no peito, nasceu do que Santa Faustina contou no Diário.",
  "O Terço da Misericórdia, que tanta gente reza às três da tarde, está no Diário de Santa Faustina.",
  "Santa Faustina atendia a portaria do convento. Via Jesus em quem batia à porta pedindo pão.",
  "Santa Faustina morreu aos 33 anos, em 1938, conhecida por poucos."],
 "calcuta": [
  "Santa Teresa de Calcutá nasceu em Skopje. O nome de batismo dela era Inês.",
  "Antes de ir para as ruas, Santa Teresa de Calcutá foi professora.",
  "Em 1946, em uma viagem de trem, Santa Teresa de Calcutá sentiu que Deus a chamava para os mais pobres.",
  "Santa Teresa de Calcutá vestia um sari branco com listras azuis, simples como o das mulheres dali.",
  "Santa Teresa de Calcutá abriu uma casa para que ninguém morresse sozinho na rua.",
  "Santa Teresa de Calcutá passou anos sem sentir a presença de Deus. E não deixou de rezar nem de servir.",
  "Santa Teresa de Calcutá começava o dia diante de Deus. Só depois ia para o trabalho."],
 "bakhita": [
  "Santa Bakhita nasceu em Darfur, no Sudão. Foi levada de casa ainda menina.",
  "De tanto medo, Santa Bakhita esqueceu o próprio nome. Bakhita, que quer dizer afortunada, foi o que lhe deram.",
  "Santa Bakhita conheceu a fé com as irmãs canossianas, em Veneza.",
  "Santa Bakhita foi batizada em 1890, já adulta, e recebeu o nome de Josefina.",
  "No convento de Schio, Santa Bakhita foi cozinheira, costureira, bordadeira e porteira.",
  "Santa Bakhita dizia que, se encontrasse quem a raptou, se ajoelharia para beijar-lhe as mãos, porque assim conheceu Jesus.",
  "Santa Bakhita foi canonizada no ano 2000. É lembrada por quem luta contra o tráfico de pessoas."],
 "antonio": [
  "O nome de batismo de Santo Antônio era Fernando. Mudou de nome quando mudou de vida.",
  "Santo Antônio quis ser missionário em Marrocos, mas adoeceu, e a tempestade levou o seu navio para a Itália. Deus tinha outro plano.",
  "São Francisco confiou a Santo Antônio a tarefa de ensinar teologia aos frades.",
  "Santo Antônio foi canonizado menos de um ano depois de morrer.",
  "Santo Antônio costuma ser representado com o Menino Jesus no colo e um livro na mão.",
  "Em 1231, a pedido de Santo Antônio, a cidade de Pádua deixou de prender quem não conseguia pagar as dívidas.",
  "O pão de Santo Antônio lembra um costume bonito: repartir comida com quem precisa."],
 "carlo": [
  "São Carlo Acutis fez a primeira comunhão aos sete anos, e desde então não quis mais ficar longe da Eucaristia.",
  "São Carlo Acutis chamava a Eucaristia de “a minha autoestrada para o céu”.",
  "São Carlo Acutis tinha cachorros e gatos, gostava de videogame e sabia a hora de parar.",
  "São Carlo Acutis ajudava moradores de rua do seu bairro com o dinheiro da mesada.",
  "São Carlo Acutis dizia que todos nascem originais, mas muitos morrem como fotocópias.",
  "Quando adoeceu, São Carlo Acutis ofereceu a Deus o que sofria, pelo Papa e pela Igreja.",
  "São Carlo Acutis está sepultado em Assis, a cidade de São Francisco, que ele amava."],
 "agostinho": [
  "Santo Agostinho nasceu em Tagaste, no norte da África, em 354.",
  "Santo Agostinho foi professor em Cartago, em Roma e em Milão. Ensinava muito, e ainda procurava.",
  "Em um jardim, em Milão, Santo Agostinho ouviu uma voz que dizia: “toma e lê”. Abriu a Bíblia, e a vida mudou.",
  "Santo Agostinho foi batizado por Santo Ambrósio, na Páscoa de 387.",
  "Santo Agostinho escreveu a Deus: “tarde Vos amei” (Confissões, livro X). Tarde, mas para sempre.",
  "Santo Agostinho gostava de viver com amigos. Dessa vida em comum nasceu uma regra seguida até hoje.",
  "Santo Agostinho reconhecia que a sua conversão tinha uma história antiga: as orações da mãe."],
 "pedro": [
  "São Pedro se chamava Simão. Foi Jesus quem lhe deu o nome de Pedro, que quer dizer pedra (Jo 1,42).",
  "São Pedro andou sobre as águas, teve medo e afundou. Jesus lhe estendeu a mão (Mt 14,29-31).",
  "Depois de uma noite sem pescar nada, São Pedro lançou as redes de novo, confiando na palavra de Jesus (Lc 5,5).",
  "Jesus perguntou quem Ele era. São Pedro respondeu: o Cristo, o Filho do Deus vivo (Mt 16,16).",
  "São Pedro não queria que Jesus lavasse os seus pés (Jo 13,6-9). Aprendeu que também é preciso deixar-se amar.",
  "Depois de negar Jesus, São Pedro chorou amargamente (Lc 22,62). O choro foi o começo da volta.",
  "Jesus fez três vezes a mesma pergunta a São Pedro: tu me amas? (Jo 21,15-17).",
  "Jesus entrou na casa de São Pedro e curou a sogra dele, que estava com febre (Mc 1,30-31)."],
}

# ------------------------------------------------------------------ temas: (título, oração, gesto)
TEMAS = {
 "abertura": [
  ("Entregar o ano", "Senhor, este ano é Vosso antes de ser meu. Eu Vos entrego os dias que ainda não conheço, os bons e os difíceis. Caminhai comigo, um passo de cada vez.", "Diga em voz alta: Senhor, este ano é Vosso."),
  ("Começar pequeno", "Senhor, não Vos trago grandes promessas. Trago a vontade de começar. Abençoai o pouco que eu consigo fazer e ensinai-me a repetir amanhã.", "Escolha um horário fixo para rezar e anote."),
  ("Um dia de cada vez", "Senhor, livrai-me de carregar o ano inteiro nas costas. Dai-me a força que basta para este dia, e que amanhã eu volte a pedir.", "Faça primeiro só a próxima tarefa, sem pensar na lista toda."),
  ("O que ficou para trás", "Senhor, há coisas do ano que passou que ainda pesam. Recebei o que eu não consegui resolver. Curai o que ainda dói e guardai o que foi bom.", "Escreva em um papel o que quer entregar a Deus e guarde na Bíblia."),
  ("A minha casa", "Senhor, entrai na minha casa. Sentai-Vos à mesa conosco, ouvi as nossas conversas e ensinai-nos a cuidar uns dos outros com paciência.", "Reze um Pai-Nosso em um cômodo da casa, pelas pessoas que passam por ele."),
  ("Palavras que constroem", "Senhor, guardai a minha boca. Que as minhas palavras levantem quem está cansado e que eu saiba calar quando o silêncio for melhor.", "Faça um elogio sincero a alguém da sua casa."),
  ("Agradecer primeiro", "Senhor, antes de pedir, quero agradecer. Obrigado pelo teto, pelo pão e pelas pessoas que Vós pusestes no meu caminho. Fazei de mim alguém que percebe os Vossos presentes.", "Conte nos dedos cinco coisas boas da última semana."),
  ("Pôr ordem", "Senhor, ajudai-me a dar o lugar certo a cada coisa. Que o urgente não tome o tempo do importante, e que Vós tenhais o primeiro lugar.", "Arrume uma gaveta ou uma mesa e reze enquanto arruma."),
  ("Pedir ajuda", "Senhor, às vezes eu insisto em dar conta de tudo. Ensinai-me a pedir ajuda, a Vós e a quem Vós pusestes perto de mim.", "Peça ajuda a alguém em uma coisa que você sempre faz só."),
  ("Paciência comigo", "Senhor, Vós conheceis os meus limites e não Vos cansais de mim. Dai-me a mesma paciência comigo, e que eu recomece sem desânimo.", "Perdoe-se por algo que não saiu como você queria."),
  ("Quem eu quero ser", "Senhor, mais do que mudar de vida, quero me parecer convosco. Mostrai-me uma atitude minha que precisa mudar, e dai-me coragem para começar.", "Escolha uma atitude para cuidar nesta semana e entregue a Deus."),
  ("As contas e o pão", "Senhor, Vós sabeis o que falta e o que preocupa na minha casa. Dai-me sabedoria para usar bem o que tenho e serenidade para trabalhar pelo que preciso.", "Olhe para uma conta ou um gasto com calma e peça sabedoria a Deus."),
  ("Fazer as pazes", "Senhor, há alguém com quem eu ainda não fiz as pazes. Amolecei o meu coração. Se eu puder dar o primeiro passo, mostrai-me qual é.", "Reze por uma pessoa de quem você se afastou."),
  ("O corpo que eu tenho", "Senhor, obrigado pelo corpo que me carrega, com a idade e as dores que ele tem. Ajudai-me a cuidar dele como cuido de quem amo.", "Beba um copo de água com calma e agradeça pela vida."),
  ("Tempo para Deus", "Senhor, eu digo tantas vezes que não tenho tempo. Aqui estou, com estes minutos. São Vossos.", "Fique um minuto em silêncio antes de seguir."),
  ("Confiar no escuro", "Senhor, há perguntas para as quais eu ainda não tenho resposta. Ficai comigo enquanto espero. Que eu confie em Vós também quando não enxergo o caminho.", "Repita três vezes, devagar: Senhor, eu confio em Vós."),
  ("Cuidar de quem cuida", "Senhor, olhai por quem cuida dos outros e quase nunca é cuidado. Dai descanso, dai força, dai alguém que pergunte como está.", "Pergunte a uma pessoa que cuida dos outros como ela está."),
  ("Alegria simples", "Senhor, ensinai-me a alegria das coisas pequenas: o café, a visita, a risada, a luz na janela. Que eu Vos encontre nelas.", "Repare em uma coisa bonita do seu dia e agradeça na hora."),
  ("Servir", "Senhor, mostrai-me quem precisa de mim. Que eu não passe direto por quem está ao meu lado, e que eu sirva sem esperar retorno.", "Faça um favor sem que a pessoa precise pedir."),
  ("Continuar", "Senhor, o entusiasmo do começo passa. Ficai comigo quando ele passar. Que a minha fidelidade não dependa da minha vontade.", "Reze mesmo sem vontade, nem que seja uma Ave-Maria."),
 ],
 "quaresma": [
  ("Voltar para Deus", "Senhor, eu me afasto sem perceber. Chamai-me de volta. Que esta Quaresma seja o caminho de casa.", "Marque um dia para se confessar, ou converse com um padre sobre isso."),
  ("Jejum do coração", "Senhor, que o meu jejum não seja só de comida. Tirai de mim a reclamação, a pressa e o julgamento, e enchei esse espaço com a Vossa paz.", "Passe algumas horas sem reclamar de nada."),
  ("Repartir", "Senhor, Vós repartistes tudo conosco. Abri as minhas mãos. Que eu não guarde o que pode ser pão na mesa de alguém.", "Separe um alimento ou uma roupa para doar."),
  ("Silêncio", "Senhor, há barulho demais em mim. Levai-me ao deserto por alguns minutos e falai ao meu coração.", "Desligue a televisão ou o celular por meia hora."),
  ("Pedir perdão", "Senhor, eu reconheço o que fiz de errado e o bem que deixei de fazer. Tende piedade de mim, e que eu saiba também pedir perdão a quem feri.", "Peça desculpa a alguém com palavras simples."),
  ("Carregar a cruz", "Senhor, Vós conheceis a cruz que está nos meus ombros. Não Vos peço para entender tudo. Peço que não me deixeis carregar sem Vós.", "Olhe para um crucifixo por um minuto, sem dizer nada."),
  ("A tentação", "Senhor, Vós fostes tentado no deserto e conheceis a minha fraqueza. Dai-me a força de dizer não ao que me afasta de Vós.", "Reze um Pai-Nosso devagar e pare em “não nos deixeis cair em tentação”."),
  ("Água viva", "Senhor, eu tenho sede de coisas que não me bastam. Dai-me da Vossa água, aquela que sacia por dentro.", "Leia Jo 4,5-15, o encontro de Jesus com a samaritana."),
  ("Enxergar de novo", "Senhor, abri os meus olhos. Que eu veja as pessoas como Vós as vedes, e não só o que me irrita nelas.", "Pense em uma qualidade de alguém difícil e agradeça a Deus por ela."),
  ("Levantar", "Senhor, Vós caístes no caminho da cruz e Vos levantastes. Quando eu cair, estendei-me a mão.", "Reze pela pessoa que você conhece e que está passando por uma queda."),
  ("O filho que volta", "Pai, Vós esperais na estrada por quem se perdeu. Corrigi o meu passo e acolhei também quem eu amo e ainda não voltou.", "Leia Lc 15,11-24 com calma."),
  ("Ficar ao pé da cruz", "Senhor, Vossa Mãe ficou ao pé da cruz. Ensinai-me a permanecer ao lado de quem sofre, mesmo sem saber o que dizer.", "Faça companhia a alguém que está sofrendo, nem que seja por telefone."),
 ],
 "pascoa": [
  ("Ele vive", "Senhor, Vós estais vivo, e isso muda tudo. Que a alegria da Vossa ressurreição chegue até os cantos tristes da minha casa.", "Diga a alguém uma notícia boa."),
  ("A pedra tirada", "Senhor, há pedras que eu não consigo mover. Vós as tirais no tempo certo. Dai-me esperança enquanto espero.", "Abra uma janela e agradeça pela luz."),
  ("No caminho de Emaús", "Senhor, quantas vezes caminhastes comigo sem que eu Vos reconhecesse? Ficai conosco, porque a noite cai depressa quando estais longe.", "Leia Lc 24,13-35."),
  ("Sem medo", "Senhor, os discípulos trancaram as portas, e Vós entrastes assim mesmo. Entrai também nos meus medos e dizei: a paz esteja convosco.", "Conte a Deus um medo, com as suas palavras."),
  ("Com Maria", "Senhor, obrigado por nos terdes dado a Vossa Mãe. Que eu aprenda com ela a guardar no coração o que ainda não entendo.", "Reze três Ave-Marias pela sua família."),
  ("Pastor", "Senhor, Vós sois o meu pastor e conheceis a minha voz. Procurai quem se perdeu do caminho e trazei de volta com cuidado.", "Reze o Salmo 23 (22)."),
  ("A videira", "Senhor, Vós sois a videira e eu sou o ramo. Quando eu quiser dar conta sem Vós, lembrai-me de onde vem a vida.", "Faça o sinal da cruz antes de cada tarefa."),
  ("Testemunho", "Senhor, que a minha vida fale de Vós mais do que as minhas palavras. Que alguém encontre em mim um pouco da Vossa bondade.", "Convide alguém para ir à missa com você."),
  ("Esperar o Espírito", "Vinde, Espírito Santo. Renovai o que está cansado em mim, aquecei o que esfriou e guiai o que se perdeu.", "Reze o Vinde, Espírito Santo."),
 ],
 "comum": [
  ("A rotina", "Senhor, a maior parte da minha vida é feita de dias comuns. Que eu Vos encontre na cozinha, no caminho e no trabalho, e não só nas horas especiais.", "Ofereça a Deus uma tarefa de todo dia."),
  ("O trabalho", "Senhor, abençoai o trabalho das minhas mãos. Que eu o faça com honestidade e capricho, e que ele sirva a alguém.", "Faça uma tarefa simples com mais capricho do que o normal."),
  ("O descanso", "Senhor, Vós também descansastes. Livrai-me da culpa de parar e ensinai-me a descansar em Vós.", "Reserve quinze minutos para não fazer nada."),
  ("Os amigos", "Senhor, obrigado pelos amigos que ficaram. Guardai cada um, e fazei de mim alguém com quem se pode contar.", "Mande uma mensagem para um amigo que você não vê faz tempo."),
  ("Os mais velhos", "Senhor, abençoai os mais velhos da minha família, os que estão aqui e os que já partiram. Que eu saiba ouvir as suas histórias.", "Ligue para uma pessoa mais velha e pergunte sobre o passado dela."),
  ("As crianças", "Senhor, Vós acolhestes as crianças. Protegei as da minha família e as que ninguém protege, e dai-me um coração simples como o delas.", "Reze pelo nome de uma criança."),
  ("Quem partiu", "Senhor, eu Vos entrego quem já não está comigo. Dai-lhe a Vossa luz e a Vossa paz, e consolai a saudade que ficou.", "Reze um Pai-Nosso por alguém que já partiu."),
  ("A saúde", "Senhor, cuidai de quem está doente e de quem cuida. Iluminai os médicos, aliviai as dores e não deixeis ninguém sofrer só.", "Mande uma palavra de carinho a quem está em tratamento."),
  ("Escutar", "Senhor, eu falo muito e escuto pouco. Abri os meus ouvidos para Vós e para quem precisa ser ouvido.", "Escute alguém até o fim, sem interromper."),
  ("Mansidão", "Senhor, Vós sois manso e humilde de coração. Fazei o meu coração parecido com o Vosso, sobretudo quando me contrariam.", "Respire fundo antes de responder a algo que irrita."),
  ("A verdade", "Senhor, dai-me coragem para dizer a verdade com carinho e humildade para ouvi-la quando ela me corrige.", "Reconheça um erro sem dar desculpa."),
  ("Os vizinhos", "Senhor, abençoai quem mora perto de mim. Que a minha porta não seja só de passagem, e que eu saiba ser bom vizinho.", "Cumprimente um vizinho pelo nome."),
  ("Perdoar de novo", "Senhor, eu achei que já tinha perdoado, e a mágoa voltou. Eu perdoo de novo, com a Vossa ajuda. Quantas vezes forem precisas.", "Reze pelo bem de quem magoou você."),
  ("A Palavra", "Senhor, a quem iremos? Só Vós tendes palavras de vida eterna. Que uma delas fique comigo e me acompanhe.", "Leia o Evangelho do dia e guarde uma frase."),
  ("A Eucaristia", "Senhor, Vós Vos fazeis pão para ficar perto de nós. Aumentai a minha fome de Vós e o meu amor pela missa.", "Veja o horário da missa de domingo e combine com alguém."),
  ("Esperança", "Senhor, quando tudo parece demorar, segurai a minha esperança. Vós trabalhais também no silêncio.", "Regue uma planta e pense no que cresce devagar."),
  ("Os que sofrem", "Senhor, há gente sofrendo que eu não conheço. Chegai a cada uma dessas pessoas, e usai as minhas mãos se for preciso.", "Reze por alguém que você viu na rua ou no noticiário."),
  ("Decidir", "Senhor, tenho escolhas a fazer. Iluminai a minha cabeça e acalmai o meu coração, para que eu procure o que é bom e não só o que é fácil.", "Espere um dia antes de uma decisão importante e reze sobre ela."),
  ("Generosidade", "Senhor, tudo o que tenho recebi de Vós. Livrai-me do medo de repartir.", "Dê a alguém algo de que você gosta."),
  ("O anjo da guarda", "Senhor, obrigado pelo anjo que pusestes ao meu lado. Que ele me guarde e me ilumine, e guarde também quem está longe dos meus olhos.", "Reze o Santo Anjo do Senhor."),
  ("O terço", "Senhor, ensinai-me a olhar para a Vossa vida com os olhos de Maria, um mistério de cada vez.", "Reze um mistério do terço por uma pessoa só."),
  ("Paz em casa", "Senhor, fazei da minha casa um lugar de paz. Que as nossas diferenças não sejam maiores do que o nosso amor.", "Faça uma refeição sem celular na mesa."),
  ("As lágrimas", "Senhor, Vós chorastes diante do túmulo de Lázaro. Recebei as minhas lágrimas, também as que ninguém viu.", "Deixe um pouco de silêncio para o que você está sentindo."),
  ("Os sonhos", "Senhor, eu Vos entrego os meus sonhos. Amadurecei os que vêm de Vós e dai-me paz para soltar os outros.", "Conte a Deus um sonho que você nunca contou a ninguém."),
  ("Humildade", "Senhor, livrai-me da vontade de ter sempre razão. Que eu aprenda com quem menos espero.", "Peça a opinião de alguém e escute de verdade."),
  ("A Igreja", "Senhor, abençoai o Papa, os bispos, os padres e a minha comunidade. Dai-nos santos padres e famílias que rezam.", "Reze uma Ave-Maria pelo padre da sua paróquia."),
  ("Quem está longe", "Senhor, há pessoas que eu amo e que estão longe, na distância ou na fé. Vós estais perto delas. Isso me basta para confiar.", "Mande notícias a alguém que mora longe."),
  ("Começar de novo", "Senhor, eu caio nas mesmas coisas, e Vós não Vos cansais de me levantar. Aqui estou outra vez.", "Reze o Ato de Contrição."),
  ("Coragem", "Senhor, dai-me coragem para fazer o que eu venho adiando. Ide na frente, que eu Vos sigo.", "Dê o primeiro passo em algo que você adia há dias."),
  ("Louvor", "Senhor, eu Vos louvo porque sois bom, não só pelo que me dais. Que a minha vida Vos agrade.", "Reze ou cante um Glória."),
 ],
 "advento": [
  ("Preparar o caminho", "Senhor, vinde. Encontrai em mim um caminho aberto. Mostrai o que ainda está no meio da estrada e ajudai-me a tirar.", "Comece a montar o presépio, ou reze diante dele."),
  ("Vigiar", "Senhor, que a correria do fim do ano não me faça esquecer quem estou esperando. Acordai o meu coração.", "Acenda uma vela e fique um minuto em silêncio."),
  ("Esperar com Maria", "Senhor, Maria Vos esperou com o coração inteiro. Ensinai-me a esperar assim, sem pressa e sem medo.", "Reze o primeiro mistério gozoso, a Anunciação."),
  ("A luz que vem", "Senhor, os dias podem estar escuros, mas a Vossa luz já está a caminho. Iluminai a minha casa e quem perdeu a esperança.", "Visite, ou chame, alguém que vai passar o Natal só."),
  ("Endireitar", "Senhor, há relações tortas que eu posso endireitar antes do Natal. Dai-me humildade para dar o primeiro passo.", "Procure alguém com quem você está em falta."),
  ("Lugar na hospedaria", "Senhor, não havia lugar para Vós. Que haja na minha casa, na minha agenda e no meu coração.", "Separe uma doação para uma família que precisa."),
  ("Com José", "Senhor, São José não entendia tudo e confiou. Dai-me essa fé que se levanta e faz o que é preciso.", "Faça um serviço da casa sem comentar com ninguém."),
  ("Alegria", "Senhor, a Vossa vinda é motivo de alegria. Tirai de mim o peso das festas perfeitas e dai-me a alegria simples do presépio.", "Cante ou ouça uma música de Natal com alguém."),
  ("Vinde", "Vinde, Senhor Jesus. Vinde ao que está quebrado, ao que está cansado e ao que ainda espera. Vinde, e não demoreis.", "Repita durante o dia: Vinde, Senhor Jesus."),
 ],
 "natal": [
  ("Deus conosco", "Senhor, Vós quisestes nascer pequeno para que ninguém tivesse medo de chegar perto. Ficai conosco, em nossa casa.", "Reze diante do presépio com alguém da família."),
  ("Agradecer o ano", "Senhor, antes que o ano acabe, quero agradecer. Vós estivestes comigo em cada dia, também nos que eu não percebi.", "Lembre três momentos do ano em que Deus cuidou de você."),
  ("Entregar o que faltou", "Senhor, eu Vos entrego o que não consegui fazer neste ano. Transformai o que faltou em sabedoria para o próximo.", "Escreva o que você quer deixar para trás e entregue a Deus."),
  ("Paz na terra", "Senhor, os anjos cantaram paz para a terra. Começai por mim, pela minha casa e pela minha rua.", "Deseje paz a alguém com quem não fala há tempo."),
 ],
}
TEMPO_NOME = {"quaresma": "Quaresma", "pascoa": "Tempo Pascal", "comum": "Tempo Comum", "advento": "Advento", "natal": "Tempo do Natal"}

# ------------------------------------------------------------------ festas: (nome, sentido, oração)
_FIXAS = {
 (1, 1): ("Santa Maria, Mãe de Deus", "O ano começa no colo de Nossa Senhora, e a Igreja reza pela paz no mundo.", "Senhor, eu começo este ano sob o olhar de Vossa Mãe. Que ela guarde os meus dias no coração, como guardou os Vossos, e que haja paz na minha casa e no mundo."),
 (2, 2): ("Apresentação do Senhor", "Maria e José levam o Menino ao templo, e Simeão o reconhece como luz (Lc 2,22-32).", "Senhor, Simeão esperou a vida inteira e Vos reconheceu nos braços de Maria. Que eu também saiba Vos reconhecer quando passais perto de mim."),
 (2, 11): ("Nossa Senhora de Lourdes", "Dia Mundial do Doente: a Igreja reza por quem está enfermo e por quem cuida.", "Senhor, com Nossa Senhora de Lourdes eu Vos entrego os doentes e quem cuida deles. Dai alívio, dai paciência, dai companhia."),
 (3, 19): ("São José", "O esposo de Maria e guarda de Jesus, padroeiro da Igreja.", "Senhor, Vós confiastes a São José o que tínheis de mais precioso. Eu também Vos confio a minha casa, com a ajuda dele."),
 (3, 25): ("Anunciação do Senhor", "Maria diz sim ao anjo, e o Filho de Deus se faz homem (Lc 1,26-38).", "Senhor, Maria disse sim sem saber de tudo o que viria. Dai-me a coragem de dizer o meu, no pouco que me pedis."),
 (5, 1): ("São José Operário", "O dia do trabalho com o santo que trabalhou com as mãos.", "Senhor, Vós aprendestes um ofício na oficina de São José. Abençoai o trabalho de cada pessoa da minha casa e quem procura emprego."),
 (5, 13): ("Nossa Senhora de Fátima", "Maria pede oração e o terço pela paz.", "Senhor, em Fátima a Vossa Mãe pediu que rezássemos pela paz. Aqui estou, com ela, pedindo paz para o mundo e para a minha família."),
 (5, 31): ("Visitação de Nossa Senhora", "Maria vai às pressas ajudar a prima Isabel (Lc 1,39-56).", "Senhor, Maria não esperou ser chamada: foi ajudar. Dai-me pés ligeiros para quem precisa de mim."),
 (6, 24): ("Nascimento de São João Batista", "O profeta que preparou o caminho de Jesus.", "Senhor, São João apontou para Vós e saiu da frente. Que eu também saiba diminuir para que Vós apareçais."),
 (7, 16): ("Nossa Senhora do Carmo", "Festa querida do povo, que confia a Maria a vida e a hora da morte.", "Senhor, com Nossa Senhora do Carmo eu Vos entrego a minha vida e quem já partiu. Que ela nos leve pela mão até Vós."),
 (7, 26): ("Sant’Ana e São Joaquim", "Os avós de Jesus. No Brasil, é também o Dia dos Avós.", "Senhor, abençoai os avós, os que estão perto, os que estão longe e os que já estão convosco. Obrigado pela fé que eles nos passaram."),
 (8, 6): ("Transfiguração do Senhor", "No monte, os discípulos veem a glória de Jesus (Mt 17,1-9).", "Senhor, no monte mostrastes a Vossa luz antes da hora difícil. Guardai em mim a lembrança dos dias claros, para que ela me sustente nos escuros."),
 (8, 22): ("Nossa Senhora Rainha", "Maria, a serva do Senhor, é honrada como Rainha do céu.", "Senhor, a Rainha do céu foi antes a Vossa serva. Ensinai-me que servir é o caminho para perto de Vós."),
 (9, 8): ("Natividade de Nossa Senhora", "A Igreja celebra o nascimento de Maria.", "Senhor, hoje celebramos o nascimento da Vossa Mãe. Obrigado por ela, e por cada mãe que nos ajudou a chegar até aqui."),
 (9, 14): ("Exaltação da Santa Cruz", "A cruz, sinal de sofrimento, tornou-se sinal de amor e de vida.", "Senhor, pela Vossa cruz nos salvastes. Que eu olhe para a minha com esperança, porque Vós já passastes por ali."),
 (9, 15): ("Nossa Senhora das Dores", "Maria ao pé da cruz, companheira de quem sofre.", "Senhor, a Vossa Mãe conhece a dor de ver um filho sofrer. Que ela fique ao lado de cada mãe que chora."),
 (9, 29): ("Santos Arcanjos", "São Miguel, São Gabriel e São Rafael.", "Senhor, enviai os Vossos arcanjos: que São Miguel nos defenda, que São Gabriel nos anuncie a Vossa vontade e que São Rafael nos acompanhe no caminho."),
 (10, 1): ("Santa Teresinha do Menino Jesus", "A santa do pequeno caminho, padroeira das missões.", "Senhor, Santa Teresinha Vos encontrou nas coisas pequenas. Que eu faça ao menos uma, neste dia, com muito amor."),
 (10, 2): ("Santos Anjos da Guarda", "A Igreja agradece pelos anjos que nos acompanham.", "Senhor, obrigado pelo anjo que pusestes ao meu lado desde o começo. Que ele guarde os meus passos e os de quem eu amo."),
 (10, 4): ("São Francisco de Assis", "O pobre de Assis, irmão de todas as criaturas.", "Senhor, São Francisco Vos louvou por tudo o que criastes. Fazei de mim também um instrumento da Vossa paz."),
 (10, 7): ("Nossa Senhora do Rosário", "O dia do terço, a oração que olha para Jesus com os olhos de Maria.", "Senhor, com o terço nas mãos, quero olhar para a Vossa vida ao lado de Maria. Que cada Ave-Maria leve alguém que eu amo até Vós."),
 (10, 12): ("Nossa Senhora Aparecida", "A padroeira do Brasil, encontrada no rio por três pescadores.", "Senhor, a Vossa Mãe quis aparecer nas redes de pescadores pobres. Que Nossa Senhora Aparecida cuide do Brasil, das crianças e da minha casa."),
 (11, 2): ("Fiéis Defuntos", "Dia de rezar por quem partiu, com a esperança da ressurreição.", "Senhor, eu Vos entrego quem já partiu, cada um pelo nome. Dai-lhes o descanso eterno, e a mim a esperança de nos reencontrarmos em Vós."),
 (11, 21): ("Apresentação de Nossa Senhora", "Maria menina, entregue inteira a Deus.", "Senhor, Maria foi Vossa desde pequena. Recebei também o que eu tenho para Vos oferecer, ainda que seja pouco."),
 (11, 27): ("Nossa Senhora das Graças", "Maria de mãos abertas, por onde passam as graças de Deus.", "Senhor, toda graça vem de Vós. Com Nossa Senhora das Graças, eu Vos apresento o que a minha família mais precisa."),
 (12, 8): ("Imaculada Conceição", "Maria, preparada por Deus desde o primeiro instante.", "Senhor, preparastes para Vós uma casa limpa no coração de Maria. Preparai também o meu para o Natal."),
 (12, 12): ("Nossa Senhora de Guadalupe", "Padroeira da América Latina.", "Senhor, em Guadalupe a Vossa Mãe falou a um homem simples, na língua dele. Que ela console os povos da nossa América."),
 (12, 24): ("Véspera de Natal", "A última noite de espera.", "Senhor, a espera está no fim. Que haja lugar para Vós na minha casa e no meu coração."),
 (12, 25): ("Natal do Senhor", "O Filho de Deus nasce em Belém (Lc 2,1-14).", "Senhor, Vós nascestes para nós. Diante do presépio, eu não peço nada: eu agradeço. Ficai na minha casa."),
 (12, 28): ("Santos Inocentes", "A Igreja lembra as crianças mortas por Herodes (Mt 2,16-18).", "Senhor, protegei as crianças, as que têm casa e as que não têm. E consolai os pais que perderam um filho."),
 (12, 31): ("Último dia do ano", "Dia de dizer obrigado, com o Te Deum que a Igreja canta.", "Senhor, este ano termina nas Vossas mãos, como começou. Obrigado pelo que me destes, pelo que me negastes e por terdes ficado comigo."),
}
_MOVEIS = {
 "epifania": ("Epifania do Senhor", "Os magos encontram Jesus guiados pela estrela (Mt 2,1-12).", "Senhor, os magos caminharam muito para Vos encontrar. Dai-me uma estrela neste ano, e coragem para segui-la."),
 "batismo": ("Batismo do Senhor", "Jesus é batizado no Jordão, e o Pai o chama de Filho amado (Mt 3,13-17).", "Senhor, no Jordão ouvistes: este é o meu Filho amado. Lembrai-me de que, pelo batismo, eu também tenho um Pai."),
 "cinzas": ("Quarta-feira de Cinzas", "Começa a Quaresma. É dia de jejum e abstinência.", "Senhor, eu sou pó, e mesmo assim me amais. Recebei esta Quaresma. Que ela me traga de volta para Vós, de verdade."),
 "ramos": ("Domingo de Ramos", "Jesus entra em Jerusalém, e começa a Semana Santa.", "Senhor, hoje Vos aclamo com os ramos. Que eu não me esconda quando chegar a hora da cruz."),
 "quinta": ("Quinta-feira Santa", "Jesus lava os pés dos discípulos e nos deixa a Eucaristia (Jo 13,1-15).", "Senhor, Vós Vos ajoelhastes para lavar os pés dos Vossos amigos. Ensinai-me a servir assim. Obrigado pela Eucaristia."),
 "sexta": ("Sexta-feira Santa", "A Igreja recorda a paixão e a morte de Jesus. É dia de jejum e abstinência.", "Senhor, hoje eu fico em silêncio diante da Vossa cruz. Vós me amastes até o fim. Que eu nunca me acostume com isso."),
 "sabado": ("Sábado Santo", "A Igreja espera em silêncio junto ao sepulcro.", "Senhor, hoje tudo se cala. Com Maria, eu espero. Que a minha esperança resista também quando nada parece acontecer."),
 "pascoa": ("Domingo de Páscoa", "Jesus ressuscitou. É a maior festa da Igreja.", "Senhor, Vós ressuscitastes de verdade. A pedra foi tirada, a noite acabou. Que a Vossa alegria encha a minha casa."),
 "misericordia": ("Domingo da Divina Misericórdia", "Oito dias depois da Páscoa, Jesus mostra as chagas a Tomé (Jo 20,19-29).", "Senhor, as Vossas chagas são a minha esperança. Acolhei-me na Vossa misericórdia. Jesus, eu confio em Vós."),
 "ascensao": ("Ascensão do Senhor", "Jesus sobe ao céu e promete ficar conosco todos os dias (Mt 28,16-20).", "Senhor, subistes ao Pai e prometestes ficar conosco todos os dias. Eu acredito. Ficai também no meu."),
 "pentecostes": ("Pentecostes", "O Espírito Santo desce sobre Maria e os apóstolos (At 2,1-11).", "Vinde, Espírito Santo. Os discípulos tinham medo, e Vós lhes destes voz. Aquecei o meu coração e dai-me palavras de paz."),
 "trindade": ("Santíssima Trindade", "Um só Deus em três Pessoas: Pai, Filho e Espírito Santo.", "Pai, Filho e Espírito Santo, Vós sois amor que se dá. Fazei da minha família um reflexo desse amor."),
 "corpus": ("Corpus Christi", "A Igreja leva Jesus na Eucaristia pelas ruas.", "Senhor, hoje passais pelas nossas ruas. Passai também pela minha, entrai na minha casa e ficai."),
 "coracao": ("Sagrado Coração de Jesus", "O coração aberto de Jesus, fonte de amor.", "Senhor, o Vosso coração foi aberto por nós. Quando o meu se fechar, lembrai-me do Vosso. Sagrado Coração de Jesus, eu confio em Vós."),
 "imaculado": ("Imaculado Coração de Maria", "O coração que guardava tudo o que vinha de Deus (Lc 2,51).", "Senhor, Maria guardava no coração o que ainda não entendia. Ensinai o meu a guardar e a esperar."),
 "maes": ("Dia das Mães", "O segundo domingo de maio, no mês de Maria.", "Senhor, abençoai as mães: as que estão aqui, as que já partiram, as que esperam um filho e as que choram por um. Que Maria cuide de todas."),
 "pedropaulo": ("São Pedro e São Paulo", "As duas colunas da Igreja. É também o Dia do Papa.", "Senhor, chamastes um pescador e um perseguidor, e com eles levantastes a Vossa Igreja. Chamai-me também, com os meus defeitos."),
 "pais": ("Dia dos Pais", "O segundo domingo de agosto, mês das vocações.", "Pai do céu, abençoai os pais: os presentes, os que já partiram e os que ainda aprendem. E sede Pai de quem cresceu sem um."),
 "assuncao": ("Assunção de Nossa Senhora", "Maria é levada ao céu de corpo e alma.", "Senhor, levastes Maria para junto de Vós, inteira. Que ela nos espere no céu e nos ensine o caminho."),
 "santos": ("Todos os Santos", "A festa de todos os que estão com Deus, também os que ninguém conhece.", "Senhor, há tantos santos sem nome e sem altar. Obrigado pelos que eu conheci. Fazei de mim um deles."),
 "rei": ("Cristo Rei", "O último domingo do ano da Igreja.", "Senhor, Vós sois Rei, e o Vosso trono foi a cruz. Reinai na minha casa com esse mesmo amor."),
 "advento": ("Primeiro Domingo do Advento", "Começa o novo ano da Igreja, na espera do Natal.", "Senhor, hoje a Igreja começa de novo, e eu também. Acendei em mim a primeira luz da espera."),
 "sagrada": ("Sagrada Família", "Jesus, Maria e José, a família de Nazaré.", "Senhor, Vós quisestes ter uma família. Olhai pela minha, do jeito que ela é. Que Jesus, Maria e José nos ensinem a viver juntos."),
}


def pascoa(ano):
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    mes, dia = divmod(h + m - 7 * n + 114, 31)
    return dt.date(ano, mes, dia + 1)


def _domingo(d):
    """O próprio dia, se for domingo; senão, o domingo seguinte."""
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


# Festas que a Igreja celebra mesmo quando caem em domingo. As outras cedem o lugar ao domingo.
_VALE_NO_DOMINGO = {(1, 1), (2, 2), (6, 24), (8, 6), (9, 14), (10, 12), (11, 2), (12, 8), (12, 24), (12, 25), (12, 31)}

_cache = {}


def marcos(ano):
    """As datas que mudam todo ano, com as transferências usadas no Brasil."""
    if ano in _cache:
        return _cache[ano]
    D = dt.timedelta
    p = pascoa(ano)
    epi = _domingo(dt.date(ano, 1, 2))
    adv = _domingo(dt.date(ano, 11, 27))
    sag = next((dt.date(ano, 12, x) for x in range(26, 32) if dt.date(ano, 12, x).weekday() == 6), dt.date(ano, 12, 30))
    m = {"epifania": epi, "batismo": epi + D(days=1 if epi.day >= 7 else 7), "cinzas": p - D(days=46), "ramos": p - D(days=7), "quinta": p - D(days=3),
         "sexta": p - D(days=2), "sabado": p - D(days=1), "pascoa": p, "misericordia": p + D(days=7), "ascensao": p + D(days=42),
         "pentecostes": p + D(days=49), "trindade": p + D(days=56), "corpus": p + D(days=60), "coracao": p + D(days=68), "imaculado": p + D(days=69),
         "maes": _domingo(dt.date(ano, 5, 8)), "pedropaulo": _domingo(dt.date(ano, 6, 28)), "pais": _domingo(dt.date(ano, 8, 8)),
         "assuncao": _domingo(dt.date(ano, 8, 15)), "santos": _domingo(dt.date(ano, 11, 1)), "rei": adv - D(days=7), "advento": adv, "sagrada": sag}
    _cache[ano] = m
    return m


def _transferida(ano, mes, dia):
    """São José e Anunciação mudam de data quando caem em domingo da Quaresma, na Semana Santa ou na oitava da Páscoa."""
    d, m = dt.date(ano, mes, dia), marcos(ano)
    if (mes, dia) == (3, 19):
        if m["ramos"] <= d <= m["pascoa"]:
            return m["ramos"] - dt.timedelta(days=1)
        return d + dt.timedelta(days=1) if d.weekday() == 6 else d
    if (mes, dia) == (3, 25):
        if m["ramos"] <= d <= m["misericordia"]:
            return m["misericordia"] + dt.timedelta(days=1)
        return d + dt.timedelta(days=1) if d.weekday() == 6 else d
    return d


def festa(d):
    """(nome, sentido, oração) da festa do dia, ou None. As móveis têm precedência sobre as fixas."""
    do_dia = [_MOVEIS[k] for k, quando in marcos(d.year).items() if quando == d]
    if len(do_dia) > 1:  # a Ascensão pode cair no Dia das Mães (2027): uma oração só, com as duas
        return " e ".join(f[0] for f in do_dia), do_dia[0][1], do_dia[0][2] + " " + do_dia[1][2].replace("Senhor, a", "A", 1)
    if do_dia:
        return do_dia[0]
    for (mes, dia), f in _FIXAS.items():
        if _transferida(d.year, mes, dia) == d and (d.weekday() != 6 or (mes, dia) in _VALE_NO_DOMINGO):
            return f
    return None


def tempo(d):
    """(chave dos temas, nome do tempo na Igreja, primeiro dia do período)."""
    m = marcos(d.year)
    if d >= dt.date(d.year, 12, 25):
        return "natal", TEMPO_NOME["natal"], dt.date(d.year, 12, 25)
    if d >= m["advento"]:
        return "advento", TEMPO_NOME["advento"], m["advento"]
    if d > m["pentecostes"]:
        return "comum", TEMPO_NOME["comum"], m["pentecostes"] + dt.timedelta(days=1)
    if d >= m["pascoa"]:
        return "pascoa", TEMPO_NOME["pascoa"], m["pascoa"]
    if d >= m["cinzas"]:
        return "quaresma", TEMPO_NOME["quaresma"], m["cinzas"]
    return "abertura", TEMPO_NOME["natal" if d <= m["batismo"] else "comum"], dt.date(d.year, 1, 1)


def data_pt(d, semana=True):
    t = f"{'1º' if d.day == 1 else d.day} de {MESES[d.month - 1]}"
    return f"{SEMANA[d.weekday()]}, {t}" if semana else t


def plano_do_dia(sid, d):
    """O assunto do dia para um santo: tempo, festa, tema e o fato da vida dele. É a base da IA e do texto fixo."""
    s = SANTOS[sid]
    chave, nome_tempo, inicio = tempo(d)
    temas = TEMAS[chave]
    f, dele = festa(d), tuple(s["festa"]) == (d.day, d.month)
    return {"santo": s, "data": d, "tempo": nome_tempo, "festa": f, "festa_do_santo": dele, "tema": temas[(d - inicio).days % len(temas)],
            "traco": TRACOS[sid][d.toordinal() % len(TRACOS[sid])], "rotulo": f"Dia de {curto(s)}" if dele else f[0] if f else nome_tempo}


def texto_fixo(sid, d):
    """A oração do dia sem IA. Sai quando a IA falha, e nunca fica pior do que um bom devocionário."""
    p = plano_do_dia(sid, d)
    s, S = p["santo"], curto(p["santo"])
    titulo, corpo, gesto = p["tema"]
    frase = p["traco"]
    if p["festa_do_santo"]:
        titulo = f"Dia de {S}"
        o, amigo = ("o", "do meu santo") if s["g"] == "m" else ("a", "da minha santa")
        frase = f"A Igreja recorda {S} neste dia. É a festa {'do' if o == 'o' else 'da'} {'santo' if o == 'o' else 'santa'} que caminha com você neste ano."
        corpo = f"Senhor, obrigado pela vida de {S} e pela companhia {amigo} neste ano. {s['pede']}"
        gesto = s["gesto"]
    elif p["festa"]:
        titulo, corpo = p["festa"][0], p["festa"][2]
    elif d.toordinal() % 3 == 0:
        corpo += " " + s["pede"]
    return {"titulo": titulo, "frase": frase, "oracao": corpo, "gesto": gesto}


# ------------------------------------------------------------------ a parte de cada pessoa
# {N} = os nomes ("Maria, João e Ana") ou "quem eu amo". Só frases que funcionam com qualquer nome, sem concordância.
PELOS_NOMES = {
 "familia": ["Eu Vos entrego {N}: ficai na nossa casa.", "Guardai {N} em cada passo.", "Uni a minha família e cuidai de {N}.", "Dai a {N} saúde, paz e a certeza do Vosso amor.",
             "Abençoai {N}, perto ou longe de mim.", "Que o Vosso amor chegue a {N}, também onde o meu não alcança."],
 "trabalho": ["Abençoai o trabalho e o sustento da minha casa, e cuidai de {N}.", "Que não falte o pão na nossa mesa. Eu Vos entrego {N}.", "Iluminai as nossas decisões e abri os caminhos bons para {N}.",
              "Dai força a quem trabalha e esperança a quem procura. Olhai por {N}.", "Ensinai-me a trabalhar em paz, e guardai {N}."],
 "saude": ["Aliviai as dores do corpo e da alma, e cuidai de {N}.", "Iluminai quem trata e quem cuida. Eu Vos entrego {N}.", "Dai paciência nos dias de espera, e força a {N}.",
           "Ficai ao lado de quem está doente. Olhai por {N}.", "Dai-nos ânimo para cuidar da saúde, e guardai {N}."],
 "paz": ["Dai paz ao meu coração, e dai paz a {N}.", "Acalmai o que está agitado em mim, e cuidai de {N}.", "Que a Vossa paz entre na minha casa e chegue a {N}.",
         "Tirai de mim o peso do que não posso resolver. Eu Vos entrego {N}.", "Ensinai-me a descansar em Vós, e guardai {N}."],
 "fe": ["Aumentai a minha fé, e cuidai de {N}.", "Que eu não me canse de rezar por {N}.", "Trazei para perto de Vós a mim e a {N}.",
        "Sustentai a minha oração nos dias secos, e guardai {N}.", "Que a minha fé seja companhia para {N}."],
 "recomeco": ["Dai-me coragem para recomeçar, e cuidai de {N}.", "Fazei novo o que está cansado em mim. Eu Vos entrego {N}.", "Que o passado não decida os meus dias. Olhai por {N}.",
              "Abri um caminho bom à minha frente, e guardai {N}.", "Segurai a minha mão neste recomeço, e abençoai {N}."],
}


def lista(nomes):
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1] if nomes else ""


def oracao_completa(texto, dados, d):
    """Junta a oração do dia (igual para quem tem o mesmo santo) com a intenção e os nomes desta pessoa."""
    s = SANTOS[dados["santo"]]
    n = lista(dados.get("nomes") or [])
    frases = PELOS_NOMES[dados["intencao"]]
    pessoal = frases[d.toordinal() % len(frases)].replace("{N}", n or "quem eu amo")
    return f"{texto['oracao'].strip()} {pessoal} {s['nome']}, rogai por mim" + (f" e por {n}" if n else "") + ". Amém."
