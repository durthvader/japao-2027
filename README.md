# Japão 2027

As regras de escrita do roteiro e do painel financeiro estão em [core/regras.md](core/regras.md).

Site do roteiro da viagem ao Japão de 15/03 a 01/04/2027 — 18 dias e 17 noites
entre Osaka, Kyoto, Kawaguchiko e Tokyo, para 13 pessoas.

O site tem 9 páginas gerais (`index.html`, `roteiro.html`, `ingressos.html`,
`logistica.html`, `mapa.html`, `seul.html`, `guias.html`, `preparacao.html` e `app.html`),
18 páginas diárias (`dia-01.html` a `dia-18.html`), os calendários `ingressos.ics` e `ingressos-universal.ics`
e o painel `financeiro/index.html` (Contas, Pix e Compras). O gerador embute os dados, o CSS
e o JavaScript compartilhados no HTML; as fotos e os mapas ficam em arquivos locais. O site
se instala no celular e abre sem internet, como explica [App no celular](#app-no-celular).

## Viagem atual

13 viajantes, incluindo três bebês. Voos via Guarulhos e Doha. Japão de 15/03
a 01/04/2027, com 18 dias e 17 noites. Retorno a Fortaleza em 02/04 às 16h55.

Bases: Osaka 15–18/03, Kyoto 18–22/03, Kawaguchiko 22–23/03, Tóquio 23–30/03
e Osaka 30/03–01/04.

A página `index.html` abre como “Visão geral” no menu e reúne as próximas compras, as
cinco etapas, o que falta resolver e o custo por adulto. Em `logistica.html` (“Voos e
hospedagens”), as “Reservas canceladas” ficam recolhidas, para conferir cobranças e
reembolsos. As planilhas mantêm sua formatação.

## Programa de 29/12/2026

O grupo fica em Tengachaya na primeira passagem por Osaka e em Bentencho na volta.
Em 16/03, o grupo visita o aquário. Em 17/03, os 13 assistem ao Osaka Sumo Shinsekai
às 18h. O botão do Kaminari Ichimon troca a sessão pela das 16h e antecipa o jantar.
O comparativo em `guias.html#sumo` estima o preço das duas casas para a família.

Cada dia tem um botão **Escolher passeios**. Ativar uma opção muda o programa
de toda a família, os horários, os trechos e os pinos dos mapas. Uma escolha
incompatível substitui a anterior. **Restaurar dia** volta ao programa inicial.
Em 16/03, o café no apartamento começa às 7h45 ou às 7h15 com o Kizu.
Nos dois casos, o grupo visita o Namba Yasaka às 9h15 e segue para o Kuromon.

O navegador guarda as escolhas em `jp27_escolhas_v1`. **Copiar link do roteiro**
inclui as opções dos 18 dias e o plano de Osaka. Quem abre o link recebe as
escolhas daquele momento. As reservas e os pagamentos continuam separados.

`escolhas.py` monta as combinações com os módulos `escolhas_osaka.py`,
`escolhas_centro.py`, `escolhas_toquio.py` e `escolhas_final.py`. A página
do dia, a lista e o mapa consultam a mesma combinação via `core/escolhas.js`.
Ao mudar coordenadas, gere o site, atualize os recortes com `mapas.py` e gere
novamente. Confira os horários e os trajetos com `node checar.js`.
O Excel exporta o programa inicial.

`viagem.numerar` atribui o mesmo número a cada visita ou refeição no programa e
nos mapas. O gerador refaz a contagem para cada combinação de passeios, inclusive
quando a parada traz o próprio texto. O campo `ai` serve para buscar a ficha de uma
atividade. Hospedagens e deslocamentos mantêm seus ícones.

Em **Dia a dia → Osaka final**, a família pode escolher a Universal em 31/03 ou
manter o castelo e as compras. A opção também aparece nas páginas de 30 e 31/03.
Com o parque, o castelo e o jantar de despedida passam para 30/03. As compras em
Shinsaibashi ficam das 17h às 18h30. O Museu da Moradia e o almoço na
Tenjinbashi-suji ficam na manhã de 01/04. Se o grupo antecipar a visita
para 31/03, no dia seguinte sai de Bentencho direto para o aeroporto.

O gerador lê o programa padrão de `otimizacao.json` e monta o segundo com os dois dias de
`universal.json`. Nas páginas gerais e nas compras, use `universal` para substituir campos,
`universal: {"retirar": true}` para tirar um item ou `soUniversal: true` para incluí-lo
apenas com o parque. As fotos dos dois dias alternativos ficam em `fotos/cartoes.json`,
na seção `universal`. Depois de mudar coordenadas, gere os mapas para os dois cenários.

O navegador guarda a escolha em `jp27_osaka_2027`. Os links locais usam `?osaka=universal`
ou `?osaka=padrao`. As reservas dos dois jantares têm identificadores distintos.
O calendário baixado acompanha a versão em uso. Os avisos automáticos pelo serviço
do celular continuam seguindo a lista padrão. O Excel também segue a versão padrão.

### Visitas que mudaram de dia

| Pacote | Visita | Saiu de | Foi para |
|---|---|---|---|
| `osaka` | Kaiyukan | 01/04 na versão de 27/12 | 16/03, depois do almoço no Kuromon |
| `osaka` | Tenjinbashi-suji | 31/03 | 01/04 |
| `osaka` | Castelo de Osaka | 17/03 | 31/03 |
| `osaka` | Lojas de Shinsaibashi, antes em 30 e 31/03 | 31/03 | 30/03 |
| `kyoto` | Nishiki Market | 19/03 | 18/03 |
| `kyoto` | Kiyomizu-dera, Sannenzaka e Ninenzaka | 21/03 | 18/03 |
| `kyoto` | Castelo Nijō | 20/03 | 19/03 |
| `kyoto` | Canal Shirakawa | 19/03 | 18/03 |

Entraram visitas nas horas que estavam vagas entre as atrações. Os dias sem pacote valem
sempre:

| Pacote | Dia | Visitas novas |
|---|---|---|
| `osaka` | 16/03 | Kizu opcional, almoço no Kuromon, Kaiyukan às 12h15, LUCUA SOUTH e Umeda Sky. O Tempozan fica como apoio |
| `osaka` | 17/03 | Sumiyoshi Taisha, Shitennoji, Tenshiba, Janjan Yokocho e Osaka Sumo Shinsekai |
| `kyoto` | 18/03 | Samurai Ninja Museum, opcional |
| `kyoto` | 19/03 | Kennin-ji, parque Maruyama e Kōdai-ji iluminado |
| `kyoto` | 20/03 | Ninna-ji e jantar no Ginza Lion |
| `kyoto` | 21/03 | Tōfuku-ji, Heian Jingu, portão Sanmon do Chion-in e as galerias Teramachi e Shinkyogoku |
| — | 25/03 | Shinjuku Gyoen de manhã e estúdio do Harry Potter à tarde. A Star Wars Store de Ikebukuro é uma alternativa ao observatório |
| — | 27/03 | Tokyo Character Street e terraço do KITTE |
| — | 29/03 | Jardim interno do Meiji Jingu e 2h15 nas lojas do Shibuya Parco |
| — | 30/03 | Compras em Shinsaibashi e escolha entre Amerikamura e o cruzeiro em Dotonbori |
| `osaka` | 31/03 | Jardim Nishinomaru, almoço em Morinomiya ou Dotonbori e Namba Parks |
| `osaka` | 01/04 | Osaka Museum of Housing and Living |

O motivo de cada troca está em `mudancas`, no `otimizacao.json`. Para voltar um pacote ao
programa anterior, troque-o para `false` em `pacotes`, no mesmo arquivo, e gere o site. Os
dias e os mapas acompanham, e as compras voltam pelos campos `anterior` do `ingressos.json`
e do `paginas.json`. Os textos corridos do `paginas.json` que citam esses dias, como os de
`seul.html`, precisam de revisão à mão. O programa anterior tem horas vagas e cards sem foto
no horário certo, e o `checar.js` aponta cada um.

O bate e volta a Seul é uma alternativa em página própria e não entra nos dias nem nos
totais. O caminho de cada formato fica em `seul.rotas`, no `paginas.json`. A decisão tem
prazo: 31/01/2027.

<details>
<summary>Histórico: remarcação de setembro e outubro de 2026</summary>

## Remarcação de 26/09/2026

Decisão de 27/09/2026: roteiro turístico anterior restaurado, com os novos voos
confirmados para os 13. Programa completo de Osaka de 18/03 antecipado para 16/03;
sumô mantido em 17/03. Kyoto em 18/03 livre após a mudança de base, passeios
originais em 19–21/03. Compras originais mantidas em 31/03; Osaka em 01/04 livre
até o aeroporto. Nenhuma atração nova foi acrescentada aos períodos livres.
A redistribuição anterior de passeios foi revogada. Seul não foi incluída.

Bases: Osaka 15–18/03, Kyoto 18–22/03, Kawaguchiko 22–23/03, Tóquio 23–30/03,
Osaka 30/03–01/04. Atualização de 06/10/2026: o anfitrião aceitou Osaka inicial 15–18/03. GRAND PIA 2 em Bentencho também confirmado para 30/03–01/04. Laon Inn Gion Nawate confirmado em 18–22/03, quatro quartos, pago ¥282.616 (≈R$10.295). K-style anterior cancelado conforme confirmação de 06/10/2026. La Vista confirmado em 22–23/03 por R$8.727. GRAND PIA 2 pago integralmente: R$2.043,22, conforme HOSPE.pdf e confirmação do viajante em 07/10/2026. Osaka 15–18/03 com preço mantido em R$4.054,89, confirmado pelo viajante em 07/10/2026.
A lista B registra Brighton, Hakonenomori e Petit Grande como cancelados, conforme os prints. Seus valores ficam fora do orçamento ativo.


</details>

A planilha original foi atualizada em 06/10/2026 com a programação decidida em
27/09. `Roteiro!A25` registra `Roteiro consolidado: 06/10/2026`, incluindo a
confirmação de Osaka inicial. O extrator grava a data desse marcador em `_roteiroConsolidado`.
`ajustes.py` preserva os passeios da planilha e recalcula seus totais. Nesse caso,
as operações históricas de `ajustes.json` e os dias de `remarcacao.json` já estão
incorporados. Voos, notas de logística e situação das hospedagens continuam
complementados por `remarcacao.json`. Não incluir localizadores ou compras pessoais.

Em `Hospedagem`, a coluna A mostra os períodos planejados. E/F e os valores
preservam os registros de reserva anteriores. O extrato mantém esses registros
em `reservaCheckin`, `reservaCheckout`, `reservaNoites` e `referenciaAnterior`.
Kyoto está reservado no Laon Inn Gion Nawate em 18–22/03, quatro quartos. O total pago é ¥282.616; R$10.295 é a referência aproximada exibida pelo Booking. A política de cancelamento da tarifa contratada não aparece no print final. Os registros cancelados ficam no histórico recolhido da Logística para conferência de cobranças ou reembolsos.

As cinco hospedagens ativas cobrem as 17 noites e somam R$ 38.818,15 para o grupo. O
transporte tem tarifa em todos os trechos. A alimentação usa 18 dias a ¥6.000. O histórico
do radar de agosto foi identificado separadamente e não orienta os voos atuais.

Os mapas de `mapa.html` e das páginas `dia-NN.html` usam o Leaflet e os recortes de
`app/mapas/`, lidos do aparelho quando o app já os guardou, ou da internet. Numa página
aberta direto do disco (`file://`), o fundo do mapa vem da Esri e pede conexão; os horários,
custos, deslocamentos e alternativas abrem sem ela.

## O que tem dentro

| Área | Arquivo | O que mostra |
|---|---|---|
| Visão geral | `index.html` | Próximas compras, etapas com os dias, pendências, custo por adulto e entrada no Japão |
| Dia a dia | `roteiro.html` | Lista dos 18 dias com abas por etapa, planos para chuva e notas do roteiro |
| Páginas diárias | `dia-01.html`–`dia-18.html` | Horários, deslocamentos, mapa, compras do dia, alternativas, custos e fotos ampliáveis |
| Ingressos | `ingressos.html` | O que comprar antes, com data de venda em Fortaleza, preço, link e plano B; o que pagar no dia; o que é grátis |
| Voos e hospedagens | `logistica.html` | Voos via Doha, chegada e saída em Kansai, deslocamentos com mala, envio de bagagem e estadias |
| Mapa da viagem | `mapa.html` | A viagem toda, uma cidade ou um dia no mesmo mapa, com a lista das paradas ao lado, filtros e alternativas. Endereços diretos: `#toquio`, `#toquio-26` e `#dia-12` |
| Bate e volta a Seul | `seul.html` | Um ou dois dias: voos, horas úteis, programa, custo, documentos e o que sai do roteiro |
| Comida, compras e sumô | `guias.html` | Restaurantes, lojas, regras do tax-free e opções de sumô |
| Preparar a viagem | `preparacao.html` | Checklist com progresso e exportação JSON, tarefas por prazo e lista de bagagem |
| App no celular | `app.html` | Como instalar no iPhone, no Android e no computador, avisos das compras, andamento do download e o que pede internet |
| Financeiro | `financeiro/index.html` | Aplicação separada com acesso autenticado para o acerto entre famílias |

### Interface e recursos

- **Navegação e abas:** a barra lateral exibe ícones e o contador de itens (`nav-count`). No celular, uma barra inferior traz Início, Roteiro, Ingressos, Mapa e Mais. As 8 páginas internas e as 18 páginas diárias exibem a barra superior `.topbar`; `index.html` abre diretamente com a foto de capa. `Dia a dia` (`roteiro.html`) e `Voos e hospedagens` (`logistica.html`) filtram as etapas no topo por abas.
- **Mapas e fotos:** o fundo do mapa vem do OpenStreetMap, com ruas, estações, banheiros, elevadores e lojas de conveniência, em tema claro e escuro. Por cima ficam as paradas, a régua de escala e a mira que mostra a posição do viajante. Tocar na foto de uma parada abre o visualizador ampliado.
- **Compras:** marcar um item em `ingressos.html` tira o aviso da página inicial, da lista de dias e da página do dia. O `ingressos.ics` leva os lembretes para o calendário do celular, com alarme um dia e meia hora antes de cada venda. No iPhone, o botão assina o endereço do arquivo, e as datas acompanham o site.
- **Impressão:** todas as páginas têm folha própria, em tema claro e com os blocos recolhidos abertos quando fazem falta no papel.
- **Checklist interativo:** em `Preparar a viagem` (`preparacao.html`), os viajantes marcam tarefas concluídas, acompanham o progresso na barra e exportam ou importam o estado em JSON.
- **Guias práticos contextuais:** as páginas trazem orientações práticas para DisneySea, Akihabara, Asakusa, SKYTREE, teamLab Planets, Shibuya PARCO e para a chegada e a saída em Kansai.

## App no celular

O site se instala como app pelo Safari do iPhone e pelo Chrome do Android. `app.html` ensina
os passos e mostra o andamento do download. Quem instala recebe as páginas, as fotos e os
mapas (43 MB) na primeira vez que abre o app com internet; quem só visita o site guarda as
páginas. O financeiro, as rotas do Google Maps e os sites de ingresso pedem internet.

O `sw.js` baixa o que está em `app/arquivos.json`, confere a soma de cada arquivo e entrega a
cópia guardada quando a rede falta ou demora mais de 2,5 segundos. O gerador refaz essa lista
a cada geração. Ao abrir, se a última conferência tem mais de 10 minutos, o app lê a lista de
novo e baixa só o que mudou. Depois de um push, o GitHub Pages pode entregar o arquivo antigo
por até 10 minutos; o app recusa a versão errada e tenta outra vez.

No iPhone, o app e o Safari têm memórias separadas. As marcações do checklist e das compras
passam de um para o outro por “Exportar” e “Importar”, em `preparacao.html`.

### Avisos no celular

O app manda notificações nas datas de compra e na contagem até o embarque. Cada pessoa liga no
próprio aparelho. Na primeira abertura, o app instalado pergunta se ela quer os avisos, e “Ligar
avisos” liga os dois tipos. Quem responde “Agora não” encontra o convite na página inicial. Em
`app.html#avisos` dá para escolher um tipo só, mandar um teste e desligar.

No iPhone, os avisos pedem o app instalado e o iOS 16.4 ou mais novo. O sistema só aceita o pedido
de permissão que sai de um toque, e quem nega não é perguntado de novo. Por isso a pergunta do app
vem antes da do sistema.

| Tipo | Quando chega, no horário de Fortaleza |
|---|---|
| Compras | Às 9h do dia em que a venda abre e 30 minutos antes. Venda de madrugada: às 20h da véspera e 30 minutos antes |
| Contagem | Às 9h, quando faltam 70, 60, 50, 40, 30, 20 e 10 dias para 13/03/2027 |

O `avisos.py` monta a agenda em `app/avisos.json` com as datas do `ingressos.json` e o embarque do
`remarcacao.json`. Quatro campos opcionais de cada ingresso ajustam o aviso:

| Campo | Uso |
|---|---|
| `avisar` | Nome curto da compra; nas datas aproximadas, o título inteiro |
| `avisarTexto` | Substitui o campo `comprar` no texto do aviso |
| `avisarAntes` | Acrescenta um aviso em outra data. O Shibuya Sky usa: a venda abre com o grupo no avião |
| `aberto` | O ingresso já está à venda. Ele só avisa na data de `avisarAntes`, se houver |

Quem envia é um serviço separado, na Cloudflare, que lê a agenda no site publicado. Uma data
corrigida aqui vale para os avisos depois do push. O serviço guarda o endereço de entrega criado
pelo navegador e as escolhas, sem nome, e-mail ou telefone, e apaga tudo em 02/05/2027. O código e
as instruções ficam em `../avisos-private/`. O `app/avisos.js` cuida da pergunta e do cartão, e o
`sw.js` mostra a notificação e abre a página dela.

### Refazer os mapas

`app/mapas/` tem cinco recortes do OpenStreetMap: o Japão e as ruas de Osaka, Kyoto,
Kawaguchiko e Tóquio. O detalhe de rua alcança 1,5 km em volta de cada parada, e a partir daí
o mapa mostra as avenidas e as linhas de trem. Refaça os recortes quando uma parada nova
ficar fora desse alcance:

```bash
pip install pmtiles
python gerar_site.py --usar-extrato-existente
python mapas.py
python gerar_site.py --usar-extrato-existente
node checar.js
```

O `mapas.py` lê as paradas das páginas dos dias e baixa o recorte diário mais recente do
Protomaps; para fixar uma data, use `python mapas.py AAAAMMDD`. Os dados têm licença ODbL e
pedem crédito, que aparece no canto do mapa e no rodapé das páginas dos dias.

## Financeiro restrito

O menu **Financeiro** abre `financeiro/index.html`, uma interface independente do
gerador do roteiro. Os arquivos públicos dessa pasta contêm apenas a interface;
nomes, lançamentos, saldos, credenciais e comprovantes devem vir de uma API que
verifique a sessão antes de responder. O link no menu não concede acesso aos dados.

A versão compartilhada usa Cloudflare Workers, D1 e R2. O arquivo `config.js`
encaminha o endereço antigo ao portal autenticado. O Cloudflare Access envia um
código ao e-mail autorizado; a API verifica a identidade e a lista privada de
acessos em cada operação. Escrita, auditoria e controle de concorrência são
transacionais. Comprovantes ficam em um bucket privado e são entregues pela API
somente após autenticação. As instruções de implantação ficam no diretório
privado `../financeiro-private/cloudflare/`.

Os dados de importação, a análise, as credenciais iniciais, o SQL de infraestrutura
e o serviço local alternativo ficam em `../financeiro-private/`, fora deste
repositório público. Não colocar senhas ou dados financeiros no JavaScript nem
usar arquivos públicos como banco. A sessão de autenticação é controlada pelo
Cloudflare Access; os lançamentos são persistidos na base protegida.

O financeiro abre em **Contas** e reúne os quadros dos responsáveis pelas compras.
Cada quadro mostra com quem a pessoa tem saldo, a cota total nas compras que
assumiu, os Pix recebidos e seu saldo até o último compromisso cadastrado.
O nome do titular aparece no cabeçalho do saldo. Valores positivos indicam que
esse titular tem a receber; negativos indicam que tem a pagar.

O saldo se divide em três prazos: **mês do acerto**, **mês seguinte** e
**meses restantes**. O primeiro reúne as parcelas até o mês escolhido e o que
ficou pendente. Os pagamentos já registrados cobrem primeiro esse período,
depois o próximo mês e os demais vencimentos. O total dos três prazos confere
com o saldo da linha. As datas vêm das compras cadastradas;
valores sem mês definido ficam identificados para conferência.

O mês do acerto começa no mês atual em `America/Fortaleza`. A tela permite
planejar os meses seguintes e acompanha a mudança do mês. Um Pix novo
atualiza os saldos e os prazos sem alterar o código da interface.

Entre responsáveis, o encontro de contas compensa as cotas completas nas
compras de ambos, incluindo as parcelas futuras, e os Pix já trocados. O
resultado fica no primeiro prazo. Essa compensação serve ao planejamento
e preserva os pagamentos registrados. A explicação da conta fica recolhida
abaixo dos quadros.

**Pix** lista cada transferência com data, origem, destino e valor. O histórico
agrupa os registros por mês, mostra subtotais e total geral. Registros anulados
continuam na base e no histórico de alterações. Pagamentos sem data aparecem
em um grupo separado. O formulário permite registrar, editar e anular Pix;
novos pagamentos usam a data real em que foram feitos.

**Compras** reúne os responsáveis, as cotas e os calendários. Os formulários
preservam as fontes, os comprovantes, as versões e as parcelas existentes.
Compras que reúnem várias faturas mantêm seus valores próprios; um acordo
expresso entre famílias permite escolher outro calendário de acerto.

`creditor-summary.js` calcula os quadros e o histórico mensal a partir da API,
com valores inteiros em centavos e rateio pelo maior resto acumulado de cada
compra. Calendários de reembolso não criam outra dívida. `forms.js` cuida dos
registros pela API autenticada. `app.js` mostra as três áreas. O frontend público
contém apenas a interface e as regras; os dados financeiros permanecem na base
privada. As despesas em conferência e informações incompletas aparecem com aviso.

`NAVEGACAO`, em `gerar_site.py`, preserva o acesso nas próximas gerações sem
incluir o financeiro nas seções ou no payload de dados do roteiro.

## Revisar textos

Leia [core/regras.md](core/regras.md). Cada tipo de texto tem um lugar:

| Texto | Arquivo |
|---|---|
| Paradas, trechos, alternativas e notas dos dias | `otimizacao.json` |
| Ingressos, reservas e preços pagos no dia | `ingressos.json` |
| Deslocamentos, hospedagens, malas, checklist, guias e Seul | `paginas.json` |
| Títulos e textos fixos das páginas | `template.html` e `dia_template.html` |
| Grafia de nomes e horas | `apresentacao.py` |

Para regerar e validar com o extrato existente:

```bash
python gerar_site.py --usar-extrato-existente
node checar.js
```

Esse comando usa o arquivo local `dados.json`. `node checar.js` verifica o JavaScript
embutido, os links internos e as âncoras, a navegação unificada, os payloads `DADOS` e
`GEO`, os lembretes do `ingressos.ics`, a agenda dos avisos e os arquivos do app, e bloqueia termos privados. O gerador para quando
uma compra ou um guia aponta para uma parada que não existe. O financeiro tem sua própria interface na pasta
`financeiro/` e recebe os dados pela API privada.

O `checar.js` também segue o relógio de cada dia e aponta:

- visita com mais de 2h30;
- mais de 25 minutos vagos entre duas paradas, já descontado o trajeto;
- trajeto que não cabe no intervalo;
- duração do card diferente do horário;
- dia sem almoço ou sem jantar.

As exceções ficam na lista `RITMO`, no mesmo arquivo, com o motivo de cada uma. A DisneySea, o
estúdio do Harry Potter e Akihabara estão nela.

## Regerar depois de mexer na planilha

O site é gerado a partir de `Roteiro Japão.xlsx`, que fica **fora deste repositório**
(na pasta acima, junto do `site/`). A planilha tem uma aba de acerto financeiro pessoal
e por isso não é versionada aqui.

```bash
pip install openpyxl
python gerar_site.py
node checar.js
```

`gerar_site.py` verifica se a planilha mudou, chama `extrair.py` para atualizar
`dados.json`, gera as 9 páginas gerais, o `ingressos.ics`, o `app/avisos.json` e o `app/arquivos.json` e regera
um `dia-NN.html` para cada dia que tiver camada geográfica em `mapa/pontos.json`.
Depois de validar com `node checar.js`, o conteúdo pode ir para o repositório
publicado pelo GitHub Pages.

### Mudar o roteiro sem mexer na planilha

`dados.json` é o extrato do `.xlsx` e **não se edita à mão**. A planilha consolidada
contém o programa de 06/10/2026, e o `otimizacao.json` aplica por cima o de 27/12/2026.
O formato está descrito no começo do `otimizacao.py`: dias inteiros em `dias`, ajustes
pontuais em `correcoes`, textos finais em `textos` e, em `destinos`, o nome de cada parada
dentro das instruções de trajeto, com o artigo (“Caminhe até o Shitennoji”). Uma correção que não encontra o
original interrompe a geração, para nenhuma mudança se perder em silêncio. Mudanças no
programa entram nesse arquivo.

O extrator identifica datas, `TOTAL DO DIA` e rótulos do resumo, acompanhando o
crescimento da aba. `ajustes.json` preserva as decisões históricas para leitura e
para extratos antigos que ainda não tenham o marcador de consolidação.

Operações do `ajustes.json`: `mover` (com `para: null` para cortar), `reordenar` e `nota` (só registra a
análise). Cada uma leva um `motivo`, que o site mostra no card do dia, e um `campos`
opcional. **`campos` importa:** distância, tempo e custo de uma parada são sempre "de onde
eu vinha até aqui" — ao mudar a parada de dia esses números passam a descrever um trajeto
que não existe mais, e precisam ser reescritos junto. Os totais do dia são recalculados
somando as atividades.

### O painel é do grupo inteiro

Regra de escrita: **nada no site fala com quem montou o roteiro.** Marca de edição
("RECUPERADO da sua lista original", "MOVIDO do dia 31/03", "DECIDIDO —", "Conferi os 16
dias"), referência a aba de planilha e rateio individual entre as famílias não vão para o
painel. Conselho em segunda pessoa para quem viaja — "vocês vão precisar de reserva",
"considerem takkyubin" — é outra coisa e fica.

Parte desse texto veio da própria planilha. `ajustes.json` preserva uma lista `limpeza`
de pares de troca usada nos extratos antigos. A planilha consolidada já contém os
textos revisados, e o gerador preserva esses textos ao extrair novamente.

A análise em si não se perde: ela mora em `ajustes.json` e `mapa/lista.json`, que são
documentos de trabalho e nunca chegam ao HTML.

Ocultar um bloco da tela não impede a leitura no código-fonte: cada página gerada embute
seu recorte de dados como constante JS, e os campos `motivo` e `ajustes` acabavam
indo junto. Hoje `gerar_site.py` poda essas chaves antes de serializar por nome de
chave, mantendo operações futuras fora do HTML.

### O que não entra no repositório

O repositório é público. Estes arquivos ficam só no disco, no `.gitignore`:

| Arquivo | Por que fica de fora |
|---|---|
| `Roteiro Japão.xlsx` | A aba `Detalhado` é o acerto financeiro pessoal entre as famílias |
| `dados.json` | Extrato cru da planilha — carrega o mesmo rateio, com nomes |
| `ajustes.json` | As decisões **com** o `motivo` de cada uma: bastidor de edição |
| `mapa/lista.json` | Os 30 lugares salvos no Google Maps, com veredito por lugar |

Consequência: quem clonar o repositório recebe o site pronto e o código que o gera, mas
não consegue regerá-lo — falta o `dados.json`. Isso é de propósito. As duas fontes moram
no OneDrive, que é onde elas têm backup.

### Fotos das paradas

`python fotos.py` baixa, além das cinco fotos das cidades, uma foto para cada parada que
tiver `"foto"` em `mapa/pontos.json` — vão para `fotos/paradas/` em WebP de 620 px
(~30 KB cada) com o crédito em `fotos/paradas.json`. Ele só rebaixa o que mudou.

O valor de `"foto"` pode ser um termo de busca (`"Dotonbori night Osaka"`) ou um arquivo
exato (`"File:Tempozan Market Place.jpg"`). Com termo o script escolhe o primeiro
resultado paisagem grande o bastante e **imprime o que escolheu** — vale conferir: na
primeira rodada a busca por "Kuromon Ichiba Market" trouxe uma réplica do mercado num
shopping, e "Nakazakicho" trouxe a plataforma do metrô. Quando vier ruim, troque o termo
pelo `File:` certo e rode de novo.

A foto mostra o lugar na hora da visita. A parada da manhã leva foto de dia, o jantar leva
foto de noite e o mirante no fim da tarde leva pôr do sol. Para uma visita sem foto local
adequada, use `galeria` na parada com o link HTTPS das fotos oficiais. Para mostrar uma
foto hospedada pela bilheteria no cartão e nos mapas, preencha `oficial` na entrada do
acervo com `src`, `autor`, `pagina` e `nota`. No dia 17/03, cada casa de sumô tem sua
própria foto. Se a imagem externa falhar, o navegador usa o WebP local, a legenda e os
créditos da foto de apoio. A legenda deve identificar o evento e o ano da foto.

Uma alternativa com `ponto` precisa da própria foto. Use `fotoDe` ou indique o arquivo em
`fotos/cartoes.json`. Uma alternativa que só muda o horário ou o percurso pode usar a foto
da primeira parada citada em `refs`. O arquivo `fotos/cartoes.json` contém:

- `acervo`: um nome para cada arquivo do Commons, com a luz em que foi feito (`dia`, `tarde`,
  `noite` ou `interna`), o enquadramento (`foco`, como `center 30%`) e uma `nota`, quando a
  foto é de outro lugar ou de outro ano;
- `cartoes`: que nome cada parada ou alternativa usa, por data (`alt0` é a primeira
  alternativa do dia). Vale por cima do `pontos.json`;
- `luz`: a luz das fotos que vieram do `pontos.json`. Sem registro, a foto conta como de dia;
- `foco`: o enquadramento dessas mesmas fotos, para o recorte estreito da miniatura e a faixa
  larga da alternativa não cortarem o assunto.

`node checar.js` compara as fotos do mapa geral com as de cada dia e verifica se os pontos
alternativos têm foto própria. Também calcula o pôr do sol e verifica se a luz das fotos
combina com o horário da visita. Confira o conteúdo das imagens ao mudar o roteiro.

As fotos das paradas são carregadas pelo navegador quando a pessoa abre o detalhe da
parada em `dia-NN.html` ou o balão de um pino em `mapa.html`; em `dia-NN.html`, o
placeholder borrado embutido no HTML aparece até o carregamento.

### Mapear um dia novo

Abra `mapa/pontos.json` e acrescente uma chave com a data (`"2027-03-20": { ... }`).
Cada parada com `"ai": N` aponta para a atividade N daquele dia em `dados.json` — nome,
horário, ingresso e observações vêm de lá e ficam concentrados na planilha. O que se
escreve à mão é a geografia (`lat`/`lng`), o ritmo (`hora`/`fim`), as `pernas` entre as
paradas e a curadoria (`must`, `comidas`, `compras`, `alerta`, `alternativas`, `passe`).
Regere com `python gerar_site.py --usar-extrato-existente` para que a lista de
`roteiro.html` passe a apontar para o novo `dia-NN.html`.

## Arquivos

- `index.html`, `roteiro.html`, `ingressos.html`, `logistica.html`, `mapa.html`, `seul.html`, `guias.html`, `preparacao.html`, `app.html`, `ingressos.ics`, `app/avisos.json` e `app/arquivos.json` — gerados. **Não edite à mão.**
- `dia-01.html`–`dia-18.html` — páginas diárias geradas. **Não edite à mão.**
- `template.html` — HTML, CSS e JS das 9 páginas gerais. Cada `{{bloco}}` é preenchido pelo `paginas.py`. O trecho entre `SO:mapa` e `/SO:mapa` vai só para `mapa.html`.
- `dia_template.html` — HTML, CSS e JS base das páginas diárias.
- `core/shared.css` e `core/shared.js` — estilos, tema claro/escuro e menu móvel embutidos em todas as páginas pelo gerador.
- `core/mapa.css` — pinos, balões e legenda, só nas páginas com mapa: entra onde o template tem `/* __MAPA_CSS__ */`.
- `core/icones.svg` — os ícones de traço, embutidos no começo de cada página.
- `sw.js` — guarda o site no aparelho e responde quando falta internet.
- `manifest.webmanifest` — nome, ícones e atalhos do app instalado.
- `app/app.js` — instalação, andamento do download e avisos do app. Todas as páginas o carregam.
- `app/avisos.js` — a pergunta da primeira abertura e o cartão que liga, testa e desliga as notificações. Também roda em todas as páginas, para acertar o endereço de entrega quando o navegador o troca.
- `app/mapa.js` — desenha os mapas, com as cores do site, e afasta os pinos que cobririam outro. `app/lib/` traz o Leaflet, o leitor de PMTiles e as licenças.
- `app/icones/` — os ícones do app. `app/mapas/` — os recortes que o `mapas.py` grava.
- `aparelho.py` — monta a lista do que o app guarda, com o tamanho e a soma de cada arquivo.
- `avisos.py` — monta a agenda das notificações a partir das datas de venda e do embarque.
- `mapas.py` — recorta o OpenStreetMap em volta das paradas.
- `mapa/pontos.json` — coordenadas, horários, trechos e curadoria de cada dia mapeado.
- `extrair.py` — lê a planilha e grava `dados.json`.
- `gerar_site.py` — junta os templates, `core/` e os dados e escreve as páginas e o `ingressos.ics`.
- `otimizacao.py` / `otimizacao.json` — o programa de 27/12/2026. `otimizacao.montar()` encadeia extrato, decisões, programa e textos, para o site e a planilha exportada saírem iguais.
- `ingressos.py` / `ingressos.json` — compras, preços e datas de venda. As datas são escritas no horário do Japão e convertidas para Fortaleza. A lista mostra e soma o preço por adulto (`adulto`); o total da compra (`grupo`) aparece dentro do item.
- `paginas.py` / `paginas.json` — blocos e textos das páginas gerais.
- `apresentacao.py` — textos e grafia do site; preserva os dados e o histórico nos arquivos de origem.
- `checar.js` — valida JavaScript, links internos, navegação unificada, estruturas das páginas, payloads, fotos dos cards, ritmo dos dias e regras de conteúdo após a geração.
- `dados.json` — o roteiro extraído da planilha. **Fora do repositório.**
- `ajustes.py` / `ajustes.json` — a camada de decisões por cima do extrato; o
  `.json` fica **fora do repositório** porque guarda o motivo de cada uma.
- `viagem.py` — os dados de `mapa.html`: cidades, dias, paradas com o mesmo número da página do dia e trechos.
- `trajetos.py` — a frase de como se chega a cada parada, usada pelo mapa e pela planilha.
- `exportar_xlsx.py` — grava o roteiro já ajustado em `Roteiro Japao - FINAL.xlsx`,
  na pasta acima, com o mesmo programa do site. Aceita outro destino como argumento.
  A aba Roteiro tem uma linha por parada, com refeições, hora de chegada e de saída e o
  trajeto até ela; as abas Comprar antes e Comprar no dia saem do `ingressos.json`. O
  script para se a soma de um dia não fechar com o total do site. Rode depois de gerar o
  site e guarde uma cópia da planilha anterior.
  O marcador de revisão evita repetir os ajustes históricos.
- `fotos.py` — baixa as fotos do Commons e grava `fotos/` + `creditos.json`.
- `fotos/` — as imagens em WebP, mais os créditos em `creditos.json` e `paradas.json`.
- `fotos/cartoes.json` — a foto de cada card que o `mapa/pontos.json` não descreve, e a luz de cada uma.

## Sobre as fotos

`index.html` exibe a foto de abertura na capa e uma foto por etapa. Os cartões de
`roteiro.html` e as paradas de `dia-NN.html` trazem miniaturas; a foto inteira aparece ao
abrir a parada ou o balão do pino em `mapa.html`.

As imagens locais vêm do **Wikimedia Commons**, com licença que permite redistribuição, e ficam
reduzidas e recomprimidas em WebP dentro de `fotos/`:

| Uso | Foto | Autor | Licença |
|---|---|---|---|
| Abertura (`index.html`) | Fuji refletido no lago Kawaguchi | Marion & Christoph Aistleitner | CC0 |
| Etapa Kawaguchiko | Pagode Chureito com sakura | bruchez (Flickr) | CC BY-SA 2.0 |
| Etapa Osaka | Dotonbori da ponte Ebisu | Type specimen | CC BY-SA 3.0 |
| Etapa Kyoto | Túnel de torii de Fushimi Inari | Luka Peternel | CC BY-SA 4.0 |
| Etapa Tóquio | Cruzamento de Shibuya | Benh Lieu Song | CC BY-SA 2.0 |

Os créditos completos, com link para a página de origem e para a licença, ficam no rodapé
das páginas com foto e dentro do detalhe de cada parada — CC BY-SA exige atribuição.

Para trocar a foto de abertura ou as fotos das paradas depois da viagem: atualize os
arquivos em `fotos/` seguindo o padrão `hero-lg.webp` / `hero-sm.webp` (ou
`fotos/paradas/` para paradas) e atualize `fotos/creditos.json` ou `fotos/paradas.json`.
O script `fotos.py` mostra a compressão usada (`pip install Pillow`, depois `python fotos.py`).

## GRAND PIA 2 confirmado

30/03/2027 às 15h a 01/04/2027 às 10h. Malas após 12h na chegada; código previsto em 28/03. O guia informa guarda-volumes pós-checkout por $5 por volume, mediante solicitação; confirmar moeda e carrinhos. As tarifas dos acessos de Bentencho estão no `otimizacao.json`.

<details>
<summary>Comprovantes e registros de reservas anteriores</summary>

Booking, prints de 06/10/2026: K-style (4 quartos, 19–22/03) R$7.313; La Vista (4 quartos, 22–23/03) R$8.727. Ambos exibem cancelamento grátis, sem prazo no print. Cancelados: Brighton R$5.595, Hakonenomori R$5.723, Petit Grande R$21.645 e K-style R$7.313 (19–22/03). Os totais são valores inteiros dos prints. Rateios individuais da planilha original foram mantidos como referências anteriores porque faltam preços por quarto. A coluna K contém os novos totais; a projeção automática de uma quarta noite em L7 foi retirada.

</details>

Laon confirmado em 06/10/2026. As tarifas dos acessos de Gion estão no `otimizacao.json`. Endereço oficial: 16-1 Yamatocho, Higashiyama-ku, Kyoto 605-0802. O marcador geográfico é aproximado. Os arquivos publicados omitem localizadores, PIN, e-mail e endereços de confirmação privados. A lista de cálculo do XLSX é conferida para remover referências a células que deixaram de conter fórmulas.
