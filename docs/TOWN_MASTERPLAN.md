# Plano-mestre da cidade (Cedar Point) — 2026-11-29

Plano completo da cidade inteira para ir montando aos poucos depois da demo. O plano é **dado, não desenho**:
- **[docs/town/masterplan.json](town/masterplan.json)**: cada rua e cada lote com retângulo em metros (coordenadas do Unreal ÷ 100), pacote, interior, função no jogo, fase e situação (`pronto`/`ajustar`/`planejado`).
- **[docs/town/masterplan.png](town/masterplan.png)**: o mapa, desenhado a partir do JSON por `python Tools/town_masterplan_draw.py`. Mude o JSON e redesenhe; nunca edite o PNG.
- Complementos: papel de cada área no jogo em [TOWN_MACRO.md](TOWN_MACRO.md); regras, scripts e armadilhas em [TOWN_GUIDE.md](TOWN_GUIDE.md).

## 1. A cidade em uma frase
Um centrinho americano de 1996 com **2 × 3 quadras** (~250 × 340 m, com o lago). A Main St corre norte–sul. Três transversais a cortam: Mill St, Elm St e Church St, e a Shore Dr na beira do lago. Ao norte fica a ferrovia, ao sul o lago, a leste a mata com o cemitério e a oeste a mata. Por trás das fileiras de lojas passam dois becos; atrás deles ficam as ruas de casas (Widow St a oeste) e a igreja (a leste).

## 2. Medidas do mundo real (regras fixas)
| Elemento | Medida | Observação |
|---|---|---|
| Quadra da Main St (norte–sul) | ~100 m entre transversais | como a quadra da demo (Elm → Church) |
| Rua principal (Main) | faixa de rolamento 8 m + calçadas de 3 m | já existe (X 13,6–21,6 m) |
| Ruas residenciais | 8 m de rolamento, sem calçada larga | Widow St, Pine Ave |
| Becos | 6 m | lixeiras, portas de serviço, garagens, postes e fios |
| Lote comercial | 20–25 m de frente × 25–30 m de fundo | prédio pronto do Modular Building Set **inteiro** |
| Lote residencial | ~20 m de frente × 32 m de fundo | casa de 10 × 15,5 m recuada 6 m da rua; garagem no fundo, virada para o beco |
| Andares | comercial 2–5; nada acima de 5 | prédios de 8+ andares não existem nesta cidade |
| Porta / andar | 2,1 m / 3,5 m (térreo 3,9 m) | confira com um boneco de 1,8 m nas fotos |
| Carro estacionado | rodas no asfalto, 20–30 cm da guia, 6 m entre carros | só onde há meio-fio ou vagas |
| Hidrante | na guia, a cada ~90 m e nas esquinas | nunca colado na fachada |
| Poste com luminária | a cada 30–35 m, alternando lados, na guia | fios entre eles; nunca na frente de uma porta |

## 3. Onde fica cada coisa (resumo; o detalhe está no JSON)
- **Main St, quadra da demo (pronta):** Gazeta/correio (W1), **livraria**, apartamentos Hawthorne (W4), terreno baldio (W5), delegacia (W6); King Wash (E1), diner (E2), estacionamento (E3), farmácia (E4).
- **Main St, quadra norte (fase B):** hotel na esquina da Elm (N1), locadora com cinema pequeno (N2), oficina de esquina (N3), posto de gasolina na esquina da Mill St (N6), depósito da ferrovia além dos trilhos (N9). As casas C e D da Elm (N4/N5) já existem.
- **Widow St (fase C):** 4 casas do lado leste (R1.1–R1.4), com os fundos no beco Lantern (saída 2), 6 do lado oeste (R2.x), 2 ao norte da Elm (R3.x) e 4 trailers ao sul da Church St (S2.1–S2.4). As casas A e B (N7/N8) já existem.
- **Igreja (fase D):** igreja (C1), cemitério ao norte dela (C2) e casa paroquial (C3), entre o beco da igreja e a Pine Ave.
- **Sul e lago (fase E):** bicicletaria (S1), escola Cedar Point no quarteirão sudeste (S3), Shore Dr, casa de barcos de Moose (S4) e casa do pescador (S5) no lago.
- **Galeria pluvial (fase F):** sob a Main St, do porão da livraria até uma grade na beira do lago (saída 4).

## 3b. Ruas, calçadas e o caminho das pessoas
A cidade foi pensada para quem anda a pé. Cada lugar tem uma rota natural da livraria até ele, sem atravessar quintal nem pular muro:
- **Calçadas:** Main St com 3 m dos dois lados (é onde fica o comércio). Elm, Church St e Shore Dr com 2,5 m dos dois lados, porque ligam o centro às casas, à igreja e ao lago. Mill St com 2 m. Widow St e Pine Ave são residenciais: 1,5 m de calçada + 1,5 m de grama entre a calçada e a rua, como nas cidades pequenas americanas. Os becos não têm calçada (são de serviço).
- **Faixas de pedestre:** nos 4 cruzamentos da Main (Mill, Elm, Church, Shore), nas transversais logo ao lado da Main e **uma no meio da quadra, entre a livraria e o diner** (o caminho mais usado da cidade).
- **Passagens (P1–P7 no mapa):**
  - P1: corredor de 4 m entre a livraria e o W1, da Main até o beco, com portão de ferro;
  - P2: rasgo na cerca do terreno baldio;
  - P3: calçada do estacionamento até a porta da igreja (o E3 vira o **estacionamento da igreja**, que uma igreja de centro de cidade divide com o comércio);
  - P4: píer da Shore Dr até a casa de barcos;
  - P5: trilha até a casa do pescador;
  - P6: caminho de cascalho do cemitério;
  - P7: escadaria e calçada da frente da escola.
- **Rotas que o jogo usa:**
  - livraria → diner: faixa do meio da quadra;
  - livraria → Widow St: P1 ou beco, depois Elm/Church;
  - livraria → igreja: Main St, estacionamento e P3;
  - livraria → escola: Main St para o sul;
  - livraria → lago: Main St até a Shore Dr e o píer.
  
  Sempre há duas rotas entre dois lugares (fuga em anel).
- **Detalhes de rua que contam isso ao jogador:** rebaixo de guia nas faixas, placas de rua em cada esquina, poste com luminária nos cruzamentos, sinal de pedestre só no cruzamento da Elm (o único com semáforo).

## 3c. Bordas: mata, pedra e água
- **Norte:** além da ferrovia, mata fechada de pinheiros. A passagem de nível tem cancela abaixada e cavaletes.
- **Leste:** além da Pine Ave e do cemitério, mata (pinheiros e bétulas secas).
- **Oeste:** além das casas da Widow St, um **paredão de pedra** coberto de mata, com Megascans que você já tem (Old Mine, African Slate Quarry). Dá um limite natural e bonito na névoa, e explica por que a cidade não cresce para lá.
- **Sul:** o lago. A outra margem é só mata sumindo na névoa.
- As ruas que seguiriam para fora (Elm, Church St, Mill St e Shore Dr nas pontas) terminam em cavaletes e cerca de arame, como já está na demo.

## 3d. Água (o lago e as docas)
- **Começar simples:** um plano grande de água com material próprio (cor escura, reflexo, ondulação lenta por normal animada) na altura da margem. Na névoa, isso já fica convincente e custa quase nada. A margem leva pedras, juncos (Foliage VOL.27 – Beach Grass) e lama.
- **Se precisar de mais:** o plugin **Water** do Unreal (corpo de água "Lake") dá ondas e espuma na margem. É mais caro e pede ajuste, então só se o plano simples não convencer nas fotos.
- **Limite:** um volume de bloqueio na linha da água impede o jogador de entrar (e "água funda" é um motivo crível).
- **O que combina entre si:** a casa de barcos de Moose (Meridian 1988, mesmo autor e mesma época da casa da Elm, da igreja e do King Wash) + píer do **DOCKS VOL.1** + casa do pescador e barcos do **Seaside Docks VOL.1/2**. São todos da Dekogon: mesma escala, mesmas texturas, mesma luz. Os outros DOCKS (VOL.2–5) ficam de reserva para variar o píer.

## 4. Fases (na ordem; cada uma termina com validador zerado + fotos aprovadas)
Cada fase segue o mesmo roteiro:
1. reinstalar pela Fab os pacotes da fase;
2. fotografar as peças em estúdio;
3. ajustar o JSON;
4. montar por script;
5. rodar `town_validate.py` (0/0);
6. tirar as fotos fixas no Simulate (dia e 21:00) e passar pelo crítico Sonnet;
7. mostrar ao usuário;
8. salvar e commitar quando ele pedir.

### Fase 0 — polimento da demo (vem das suas fotos de 2026-11-29)
| # | Problema | Correção planejada |
|---|---|---|
| 0.1 | A cúpula de névoa corta as casas A–D (aparecem nítidas e "recortadas") | Aumentar a cúpula do `BP_OutsideFog` até cobrir y ≤ 75 m (ou uma segunda cúpula sobre a Elm); conferir de todas as posições alcançáveis |
| 0.2 | Toldo com bordas recortadas no meio | A textura de lona do Modular Building Set traz a franja desenhada e se repete por gomo. Trocar por lona lisa (franja só na beira da frente) ou por um toldo inteiro de pacote |
| 0.3 | Canto de cima da livraria "não encaixa" | A cornija do Blender termina seca na quina. Dar retorno de 40–60 cm na lateral e um capitel na pilastra, ou trocar pelas peças de cornija com quina do Modular Building Set |
| 0.4 | Caixotes de livros no banco parecem aleatórios | Tirar os dois caixotes e o banco (`LD_` "$1 each") |
| 0.5 | Letras "USED & RARE BOOKS" atravessando a madeira | Estão num plano **na frente** dos caixilhos. Letreiro dourado de verdade é pintado **no vidro, atrás da madeira**: pôr no plano do vidro, menor, cabendo nos vãos (ou só na faixa do letreiro) |
| 0.6 | Borrão cinza perto da janela | Decalque de "reboco descascado" feito para a fachada de reboco antiga: não faz sentido no tijolo. Tirar todos os decalques de desgaste `LD_` da frente |
| 0.7 | Luminária da rua quadrada (feita no Blender) | Reinstalar **Lighting VOL.5 – Exterior Lights** e **Lighting VOL.3 – Industrial** (seus) e fotografar as luminárias de rua; usar a de braço com globo/cobra mais parecida com 1996. Se nenhuma servir, as do Brooke Industrial Town |
| 0.8 | Asfalto ainda parece lama | Reinstalar **Realistic Materials VOL.6 – Roads & Sidewalks** inteiro (40+ materiais; hoje só sobraram 2) e **Horror and Decay VOL.5 – Urban Surfaces**; testar 6–8 asfaltos em estúdio; escolher um cinza de grão fino; remendos e rachaduras só com **Decals VOL.2 – Roads and Streets**, em poucos lugares |
| 0.9 | Rua sem vida (o crítico também apontou) | Objetos pelas regras da seção 5: 3 carros parados (Vehicles VOL.4/7, reinstalar), jornaleiras na frente do diner, caixa de correio na esquina, sacos de lixo na boca do beco, folhas e papéis nas sarjetas, poças, placas de rua e de estacionamento |
| 0.10 | Igreja e trailer fora do lote | Igreja 4 m para leste (o beco da igreja fica em X 50–56); trailer para o lote S2.1 |
| 0.11 | Sombras duras do sol (crítico) | **Decisão sua:** a luz é a do relógio, aprovada na Fase 0 de escuridão. Opção: aumentar o `source angle` do sol para sombras macias de dia nublado |

### Fase A — beco Lantern e fundos da Main St (saída 2)
- Beco de 6 m entre X −22 e −16, da Church St à Mill St: chão de asfalto velho, caçambas, portas de serviço (Buildings VOL.12), escadas de incêndio, medidores e caixas de luz (Buildings VOL.2), calhas (VOL.9), dutos (VOL.10), postes de madeira com fios e luminárias de parede (Lighting VOL.3).
- Fundos dos prédios W1–W6 e da livraria: porta dos fundos da livraria (entra no design da livraria) e a escada de incêndio do W4 até a janela do mezanino (saída 3).
- Pacotes: Buildings VOL.2/3/9/10/12/15, Lighting VOL.3, TRASH VOL.2, Horror and Decay VOL.2.

### Fase B — Main St norte, Mill St e ferrovia
- N1 hotel (MBS `Building_01_A` ou `01_B`, tijolo trocado pelo `town_variety.py`), N2 locadora/cinema (`05_A`/`05_C` + marquise com Signage VOL.5), N3 oficina (galpão pequeno do Brooke), N6 posto (Abandoned Gas Station, limpo do mato; a placa "STONE" sai), N9 depósito com vagões parados (Brooke + Train pack).
- Mill St com a passagem de nível **bloqueada** (cancela abaixada, cavaletes): é o limite norte. Mata além dos trilhos.
- Pacotes: Modular Building Set (já instalado e inteiro), Abandoned Gas Station, Brooke Industrial Town (já parcial; reinstalar inteiro), Signage VOL.3/5, Train pack.

### Fase C — Widow St (casas e trailers)
- 16 lotes residenciais (R1.x, R2.x, R3.x) + 4 trailers (S2.x). Casas: cópias do subnível da 55 Elm (`L_Town_House_*`) com tábuas de outra cor (Realistic Materials VOL.2/3) e **giradas/espelhadas**, para nunca haver duas iguais lado a lado; a American Suburban House (só por fora) para variar.
- Cercas e portões que abrem entre quintais (Fences and Gates VOL.3, Fences VOL.4), quintais (Suburbs VOL.22/27, Foliage VOL.16/19/34), garagens no beco.
- Pacotes: Meridian VOL21 (instalado em parte), Meridian VOL31, American Suburban House (projeto completo: migrar só o exterior), Fences and Gates VOL.3, Suburbs VOL.22/27, Foliage VOL.16/19/34, Realistic Materials VOL.2/3.

### Fase D — igreja, cemitério e Pine Ave
- C2 cemitério com muro baixo, portão de pedra, mausoléu aberto (esconderijo); C3 casa paroquial; Pine Ave como limite leste, com a mata e pinheiros na névoa.
- Pacotes: Cemetery VOL.1–5, Church VOL.1/2, Scans VOL.4, Foliage VOL.26 (bétulas secas).

### Fase E — sul e lago
- S1 bicicletaria (Bicycle Repair Shop: projeto completo, migrar como o Lyra, copiando só os `.uasset`), S3 escola (já existe como subnível fora do mundo: posicionar no lote), Shore Dr, S4 casa de barcos de Moose + píer (DOCKS VOL.1), S5 casa do pescador (Seaside Docks VOL.1/2), barcos.
- Pacotes: Meridian VOL1 (Moose's Dock House), DOCKS VOL.1, Seaside Docks VOL.1/2, Meridian VOL57 (instalado em parte), School VOL.1–3 para os interiores.

### Fase F — galeria pluvial (saída 4)
- Subnível próprio sob a Main St, do porão da livraria (precisa de alçapão) até uma grade na Shore Dr. Pacote: City Subway Tunnel (Dekogon) ou Modular Sewers & Tunnels (Hivemind), a decidir por foto.

### Fase G — interiores com puzzle (um por vez, quando o jogo pedir)
- Cada interior é um **subnível próprio**, carregado ao chegar perto da porta (volume de streaming), copiado do mapa do pacote para `/Game/Library/Maps/Town/Interiors/`.
- Ordem sugerida pelo jogo: King Wash (primeiro interior), diner, delegacia, Gazeta, igreja, hotel, escola.

### Fase H — desempenho e streaming (contínua)
- Meta: ≤ 17,5 ms de GPU na vista do balcão (High, RTX 2070 Super). Cada área é um subnível carregado por distância; fora da névoa nada renderiza.
- Medir com o `BP_PerfDriver` ao fim de cada fase.

## 5. Regras de objetos (cada coisa com lugar e motivo)
- **Frente das lojas (Main St):** placas e letreiros, toldos só sobre vitrine, hidrante na guia, lixeira na esquina, jornaleiras na frente do diner, caixa de correio azul numa esquina, parquímetros opcionais, carros parados na guia.
- **Becos:** caçambas, sacos de lixo, caixas de papelão (Scans VOL.5), portas de serviço com luminária, medidores, ar-condicionado, escada de incêndio, poças.
- **Quintais:** varal, churrasqueira, brinquedo velho, mangueira, cerca com portão, galpão.
- **Nunca:** cano ou ar-condicionado na frente de vidro; texto sem sentido ou com nome de lugar real; luz sem luminária visível; objeto sem apoio (o validador acusa); duas casas iguais lado a lado.

## 6. O kit de execução (escrever uma vez, usar em todas as fases)
| Ferramenta | Situação | Faz |
|---|---|---|
| `Tools/town_validate.py` | pronto | cruzamentos, objetos dentro de prédios, vãos suspeitos, escala esticada (`FIX=True` empurra para fora) |
| `Tools/town_export_boxes.py` + `Tools/town_plan_draw.py` | pronto | planta da cena pelas medidas reais (comparar com o `masterplan.png`) |
| `Tools/demo_place.py` / `Tools/town_variety.py` | pronto | prédios prontos do Modular Building Set por lote, com variedade de material |
| `Tools/town_sublevels.py` | pronto | posição dos subníveis (casas, igreja, escola, King Wash) |
| `Tools/town_masterplan_draw.py` | pronto | mapa do plano |
| `Tools/town_lots.py` | **a fazer (início da fase C)** | lê o `masterplan.json` e põe cada lote no lugar (subnível ou prédio pronto, com giro e espelho), para o JSON ser a única fonte de verdade |
| `Tools/town_props_rules.py` | **a fazer (fase 0.9)** | põe objetos pelas regras da seção 5 (ex.: hidrante a cada 90 m na guia), com semente fixa |
| câmeras fixas por área | **a fazer** | uma lista de vistas por área no JSON (`cameras`), fotografada no Simulate de dia e às 21:00 |
| `Tools/pack_deps.py` + `Tools/pack_trim.ps1` | pronto | no fim de cada fase, apagar o que os pacotes reinstalados trouxeram e não se usa |

## 7. Pacotes: reinstalar só na fase em que entram
A limpeza de 2026-11-29 tirou o que não estava em uso. Reinstale pela Fab (`InstallFabListing` do MCP do Unreal) **no começo da fase** e rode o trim no fim:
- **Fase 0:** Realistic Materials VOL.6, Horror and Decay VOL.5, Decals VOL.2, Lighting VOL.3 e VOL.5, Vehicles VOL.4 e VOL.7, TRASH VOL.2.
- **Fase A:** Buildings VOL.2/3/9/10/12/15.
- **Fase B:** Abandoned Gas Station, Brooke Industrial Town (inteiro), Signage VOL.3/5, Train pack.
- **Fase C:** Meridian VOL21/VOL31 (inteiros, para as variantes), American Suburban House, Fences and Gates VOL.3, Suburbs VOL.22/27, Foliage VOL.16/19/34, Realistic Materials VOL.2/3.
- **Fase D:** Cemetery VOL.1–5, Church VOL.1/2, Scans VOL.4, Foliage VOL.26.
- **Fase E:** Meridian VOL1, DOCKS VOL.1, Seaside Docks VOL.1/2, School VOL.1–3.
- **Fase F:** City Subway Tunnel ou Modular Sewers & Tunnels.
- **Fase G:** Double Triangle Diner, 1996 Police Headquarters, Jobsite VOL.3/4/6, 1970 Office Environment, Anemoia Manor, Pharmacy, Suburbs VOL.24.
