# Japão 2027

As regras de escrita do roteiro e do painel financeiro estão em [core/regras.md](core/regras.md).

Site do roteiro da viagem ao Japão de 15/03 a 01/04/2027 — 18 dias e 17 noites
entre Osaka, Kyoto, Kawaguchiko e Tokyo, para 13 pessoas.

O site tem 6 páginas geradas do roteiro (`index.html`, `roteiro.html`, `logistica.html`,
`mapa.html`, `guias.html` e `preparacao.html`), o painel `financeiro/index.html` (7 áreas
no menu) e 18 páginas diárias (`dia-01.html` a `dia-18.html`). O gerador embute os dados,
o CSS compartilhado e o JavaScript compartilhado no HTML; as fotos ficam em arquivos locais.
Mapas Leaflet carregam tiles pela internet.

## Viagem atual

13 viajantes, incluindo três bebês. Voos via Guarulhos e Doha. Japão de 15/03
a 01/04/2027, com 18 dias e 17 noites. Retorno a Fortaleza em 02/04 às 16h55.

Bases: Osaka 15–18/03, Kyoto 18–22/03, Kawaguchiko 22–23/03, Tóquio 23–30/03
e Osaka 30/03–01/04. Tempo livre em Kyoto após o transfer de 18/03 e em Osaka
em 01/04 até a saída ao aeroporto.

A página `index.html` abre como “Visão geral” no menu e reúne datas, bases,
pendências atuais e números da viagem. Em `logistica.html` (“Voos e hospedagens”),
o “Histórico de reservas” fica recolhido; registros cancelados continuam disponíveis
para conferir cobranças e reembolsos. `apresentacao.py` prepara os textos do site
e preserva os dados e o histórico nos arquivos de origem. As planilhas mantêm sua
formatação.

<details>
<summary>Histórico de edição do roteiro</summary>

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

Custos sem cotação ficam explícitos. O subtotal de hotéis reúne referências
antigas e não representa 17 noites cotadas. A alimentação usa 18 dias. O histórico
do radar de agosto foi identificado separadamente e não orienta os voos atuais.

`mapa.html` e as páginas `dia-NN.html` carregam o Leaflet e os tiles do mapa pela
internet. Sem conexão, os mapas interativos param de carregar; os horários, custos,
deslocamentos e alternativas continuam funcionando offline.

## O que tem dentro

| Área | Arquivo | O que mostra |
|---|---|---|
| Visão geral | `index.html` | Datas, bases, pendências atuais, números estimados de distância e custos e estimativa da sakura |
| Dia a dia | `roteiro.html` | Lista dos 18 dias com abas por etapa, Plano B recolhível e notas do roteiro |
| Páginas diárias | `dia-01.html`–`dia-18.html` | Roteiro de cada dia com horários, deslocamentos, mapa, guias contextuais, alternativas, custos e fotos ampliáveis |
| Voos e hospedagens | `logistica.html` | Voos via Doha, estadias com abas por etapa, orientações de chegada e saída em Kansai e histórico recolhido |
| Mapa da viagem | `mapa.html` | Percurso entre bases, atlas de paradas em Leaflet com filtros e timelapse dos 18 dias |
| Guias | `guias.html` | Lugares para comer por bairro, etiqueta à mesa, lojas e orientações de tax-free |
| Preparar a viagem | `preparacao.html` | Checklist interativo com progresso e exportação JSON, prazos, documentos e lista de bagagem |
| Financeiro | `financeiro/index.html` | Aplicação separada com acesso autenticado para o acerto entre famílias |

### Interface e recursos

- **Navegação e abas:** a barra lateral exibe ícones e o contador de itens (`nav-count`). As 5 páginas internas e as 18 páginas diárias exibem a barra superior `.topbar`; `index.html` abre diretamente com a foto de capa. `Dia a dia` (`roteiro.html`) e `Voos e hospedagens` (`logistica.html`) filtram as etapas no topo por abas.
- **Mapas e fotos:** os mapas Leaflet exibem marcadores de estações, régua de escala transparente e botão de mira GPS para mostrar a posição do viajante no mapa. Tocar na foto de uma parada abre o visualizador ampliado.
- **Checklist interativo:** em `Preparar a viagem` (`preparacao.html`), os viajantes marcam tarefas concluídas, acompanham o progresso na barra e exportam ou importam o estado em JSON.
- **Guias práticos contextuais:** as páginas trazem orientações práticas para DisneySea, Akihabara, Asakusa, SKYTREE, teamLab Planets, Shibuya PARCO e para a chegada e a saída em Kansai.

## Financeiro restrito

O menu **Financeiro** abre `financeiro/index.html`, uma interface independente do
gerador do roteiro. Os arquivos públicos dessa pasta contêm apenas a interface;
nomes, lançamentos, saldos, credenciais e comprovantes devem vir de uma API que
verifique a sessão antes de responder. O link no menu não concede acesso aos dados.

A versão compartilhada usa Supabase Auth e um banco exclusivo do Japão. O arquivo
`config.js` contém somente o endereço e a chave publicável, que não concede acesso
ao livro financeiro. O banco verifica a identidade confirmada e uma lista privada
de acessos em cada operação; escrita, auditoria e controle de concorrência são
transacionais. Comprovantes ficam em um bucket privado, com links temporários
gerados apenas após autenticação.

Os dados de importação, a análise, as credenciais iniciais, o SQL de infraestrutura
e o serviço local alternativo ficam em `../financeiro-private/`, fora deste
repositório público. Não colocar senhas ou dados financeiros no JavaScript nem
usar arquivos públicos como banco. A sessão de autenticação permanece na aba;
os lançamentos são persistidos na base protegida.

Compras, parcelas e reembolsos entre famílias são movimentos distintos. A
estimativa da reserva é preservada separadamente do custo efetivo, incluindo IOF
e taxas. Informações do controle original são reconhecidas com sua fonte; o
comprovante complementa a informação, sem funcionar como bloqueio geral.

Ao entrar, **Minha família** separa o acerto do mês atual da previsão
acumulada até o mês escolhido. O resumo mostra as transferências entre famílias
que faltam registrar e os adiantamentos usados nas próximas compras. O detalhe
por compra reúne a parte da família, os vencimentos e as transferências.
O valor considerado no acerto soma os compromissos assumidos pela família e as transferências
enviadas. As transferências enviadas e recebidas são distribuídas pela proporção
do vencido de cada compra; antes do primeiro vencimento, usam a proporção das
cotas. Essa distribuição serve à consulta e preserva os pagamentos originais.
O saldo soma o pago e desconta os créditos recebidos e a parte vencida.
A família é identificada pelo acesso autorizado. O filtro de família em
**Compras** mostra a cota e sua parte a vencer em cada compra.

**Ver outra família** permite consultar o quadro de qualquer família cadastrada.
Cada acesso abre por padrão na própria família; a escolha de outra família vale
durante a consulta e preserva a identidade de quem está conectado.

O seletor **Previsão até** começa no próximo mês e permite escolher os meses
seguintes. A projeção soma o saldo atual às contribuições integrais da família
nas faturas e nos fornecedores futuros e desconta sua cota nesses vencimentos.
Ela considera que os responsáveis pagarão no vencimento e confere com o saldo
acumulado do acerto mensal. Valores positivos indicam crédito; negativos, débito.
Os créditos compensam as compras em conjunto. O líquido é distribuído por compra
para consulta; os pagamentos registrados permanecem iguais. Adiantamentos
continuam como crédito, conforme o controle mensal. O valor acumula os meses do
período e considera as despesas cadastradas. Datas ou valores desconhecidos
aparecem como pendência. As colunas anteriores mostram a posição atual.

O painel confere o valor documentado e a composição das taxas separadamente.
As listas mostram **Estimativa** nas reservas que ainda dependem da cobrança;
os totais documentados ficam sem aviso de confirmação. Os detalhes preservam
a origem do valor, as taxas informadas e as diferenças registradas.

O encontro de contas mensal mostra a situação das famílias, incluindo as que
estão sem transferência pendente, os vencimentos e os pagamentos para acertar.
Cada mês inclui todas as suas parcelas e compras, mesmo quando o dia da fatura
ainda está por chegar. As previsões carregam os saldos atuais, consideram que os
responsáveis pagarão as faturas e os fornecedores e supõem que nenhum novo Pix
será registrado. Cada transferência registrada atualiza as previsões seguintes;
os valores acumulados de meses diferentes não devem ser somados.
O cálculo usa as despesas e seu rateio; planos de reembolso por compra não criam
outra dívida. Quem pagou a compra recebe o crédito correspondente, descontada
sua própria parte. Pagamentos entre famílias entram uma única vez.

Regra do grupo: o mês reúne os compromissos assumidos por cada responsável.
Os dias de vencimento permanecem nos detalhes para consultar o cartão ou o
fornecedor. As transferências entram pela data real registrada. O fechamento
de um mês anterior permanece histórico; seu saldo passa ao mês seguinte.
Adiantamentos são usados nos próximos compromissos, sem sugerir sua devolução
como dívida vencida. O cálculo preserva a origem e o uso desses créditos.

O detalhe da compra distingue o calendário do acerto do pagamento ao cartão ou
fornecedor. O tipo `family_reimbursement` identifica as parcelas combinadas
entre famílias; seus valores entram no acerto no mês cadastrado. Os lançamentos
originais do cartão ficam nos documentos da compra. As famílias acertam o conjunto
das compras e compensam os créditos já registrados. Esse cálculo não registra a
data da quitação bancária.

Compras que reúnem lançamentos e reembolsos em faturas diferentes preservam os
valores de cada fatura. O formulário impede dividi-las automaticamente em partes
iguais quando o calendário representa as faturas. Um acordo explícito entre
famílias permite dividir o total sem alterar os lançamentos originais do cartão.
Quando o calendário das faturas diverge dos componentes documentados, o painel
mostra a divergência e mantém os valores de acerto sob conferência. O aviso não
reescreve os lançamentos nem substitui os documentos.

As previsões dos meses seguintes incluem o saldo anterior e os vencimentos
futuros. As transferências entram quando as famílias registram o pagamento.
Para planejar um pagamento, use o saldo acumulado do mês escolhido. O prazo do
acerto é o último dia do mês anterior. As famílias podem editar os registros nas telas de compras
e pagamentos e consultar as alterações no histórico.

`NAVEGACAO`, em `gerar_site.py`, preserva o acesso nas próximas gerações sem
incluir o financeiro nas seções ou no payload de dados do roteiro.

## Revisar textos

Leia [core/regras.md](core/regras.md). Os textos do roteiro ficam nos templates e
na camada de apresentação. Para regerar e validar com o extrato existente:

```bash
python gerar_site.py --usar-extrato-existente
node checar.js
```

Esse comando usa o arquivo local `dados.json`. `node checar.js` verifica o JavaScript
embutido, os links internos, a navegação unificada, os payloads `DADOS` e `GEO` e
bloqueia termos privados. O financeiro tem sua própria interface na pasta
`financeiro/` e recebe os dados pela API privada.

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
`dados.json`, gera as 6 páginas do roteiro (`index.html`, `roteiro.html`,
`logistica.html`, `mapa.html`, `guias.html` e `preparacao.html`) e regera um
`dia-NN.html` para cada dia que tiver camada geográfica em `mapa/pontos.json`.
Depois de validar com `node checar.js`, o conteúdo pode ir para o repositório
publicado pelo GitHub Pages.

### Mudar o roteiro sem mexer na planilha

`dados.json` é o extrato do `.xlsx` e **não se edita à mão**. A planilha consolidada
contém os passeios atuais; novas mudanças nas atividades devem ser feitas nela.
O extrator identifica datas, `TOTAL DO DIA` e rótulos do resumo, acompanhando o
crescimento da aba. `ajustes.json` preserva as decisões históricas para leitura e
para extratos antigos que ainda não tenham o marcador de consolidação.

Operações: `mover` (com `para: null` para cortar), `reordenar` e `nota` (só registra a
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

As fotos das paradas são carregadas pelo navegador quando a pessoa abre o detalhe da
parada em `dia-NN.html` ou o marcador no Atlas em `mapa.html`; em `dia-NN.html`, o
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

- `index.html`, `roteiro.html`, `logistica.html`, `mapa.html`, `guias.html`, `preparacao.html` — páginas geradas do roteiro. **Não edite à mão.**
- `dia-01.html`–`dia-18.html` — páginas diárias geradas. **Não edite à mão.**
- `template.html` — HTML, CSS e JS base das 6 páginas do roteiro.
- `dia_template.html` — HTML, CSS e JS base das páginas diárias.
- `core/shared.css` e `core/shared.js` — estilos, tema claro/escuro e menu móvel embutidos em todas as páginas pelo gerador.
- `mapa/pontos.json` — coordenadas, horários, trechos e curadoria de cada dia mapeado.
- `extrair.py` — lê a planilha e grava `dados.json`.
- `gerar_site.py` — junta os templates, `core/shared.css`, `core/shared.js`, `dados.json` e `mapa/pontos.json` para gerar as 6 páginas do roteiro e os `dia-NN.html`.
- `checar.js` — valida JavaScript, links internos, navegação unificada, estruturas das páginas, payloads e regras de conteúdo após a geração.
- `dados.json` — o roteiro extraído da planilha. **Fora do repositório.**
- `ajustes.py` / `ajustes.json` — a camada de decisões por cima do extrato; o
  `.json` fica **fora do repositório** porque guarda o motivo de cada uma.
- `exportar_xlsx.py` — grava o roteiro já ajustado em `Roteiro Japao - FINAL.xlsx`,
  na pasta acima. A planilha original consolidada fornece os passeios; o arquivo
  FINAL é uma exportação. O marcador de revisão evita repetir os ajustes históricos.
- `fotos.py` — baixa as fotos do Commons e grava `fotos/` + `creditos.json`.
- `fotos/` — as imagens em WebP, mais os créditos em `creditos.json` e `paradas.json`.

## Sobre as fotos

`index.html` exibe a foto de abertura na capa; as páginas internas usam fundo uniforme.
As fotos das paradas aparecem quando a pessoa abre o detalhe de um lugar em `dia-NN.html`
ou o marcador no Atlas em `mapa.html`.

As imagens vêm do **Wikimedia Commons**, com licença que permite redistribuição, e ficam
reduzidas e recomprimidas em WebP dentro de `fotos/`:

| Uso | Foto | Autor | Licença |
|---|---|---|---|
| Abertura (`index.html`) | Fuji refletido no lago Kawaguchi | Marion & Christoph Aistleitner | CC0 |
| Arquivo `fuji` (reserva) | Pagode Chureito com sakura | bruchez (Flickr) | CC BY-SA 2.0 |
| Arquivo `osaka` (reserva) | Dotonbori da ponte Ebisu | Type specimen | CC BY-SA 3.0 |
| Arquivo `kyoto` (reserva) | Túnel de torii de Fushimi Inari | Luka Peternel | CC BY-SA 4.0 |
| Arquivo `tokyo` (reserva) | Cruzamento de Shibuya | Benh Lieu Song | CC BY-SA 2.0 |

Os créditos completos, com link para a página de origem e para a licença, ficam no
rodapé de `index.html` e dentro do detalhe de cada parada — CC BY-SA exige atribuição.

Para trocar a foto de abertura ou as fotos das paradas depois da viagem: atualize os
arquivos em `fotos/` seguindo o padrão `hero-lg.webp` / `hero-sm.webp` (ou
`fotos/paradas/` para paradas) e atualize `fotos/creditos.json` ou `fotos/paradas.json`.
O script `fotos.py` mostra a compressão usada (`pip install Pillow`, depois `python fotos.py`).

## GRAND PIA 2 confirmado

30/03/2027 às 15h a 01/04/2027 às 10h. Malas após 12h na chegada; código previsto em 28/03. O guia informa guarda-volumes pós-checkout por $5 por volume, mediante solicitação; confirmar moeda e carrinhos. Os acessos de Bentencho ainda sem tarifa ficam vazios na planilha e aparecem como “A cotar” no site. O subtotal de transporte é parcial.

<details>
<summary>Comprovantes e registros de reservas anteriores</summary>

Booking, prints de 06/10/2026: K-style (4 quartos, 19–22/03) R$7.313; La Vista (4 quartos, 22–23/03) R$8.727. Ambos exibem cancelamento grátis, sem prazo no print. Cancelados: Brighton R$5.595, Hakonenomori R$5.723, Petit Grande R$21.645 e K-style R$7.313 (19–22/03). Os totais são valores inteiros dos prints. Rateios individuais da planilha original foram mantidos como referências anteriores porque faltam preços por quarto. A coluna K contém os novos totais; a projeção automática de uma quarta noite em L7 foi retirada.

</details>

Laon confirmado em 06/10/2026. Acessos de Gion revisados sem acrescentar atrações; novas tarifas ficam a cotar. Endereço oficial: 16-1 Yamatocho, Higashiyama-ku, Kyoto 605-0802. O marcador geográfico é aproximado. Os arquivos publicados omitem localizadores, PIN, e-mail e endereços de confirmação privados. A lista de cálculo do XLSX é conferida para remover referências a células que deixaram de conter fórmulas.
