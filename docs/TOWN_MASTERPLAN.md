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
| 0.11 | Sombras duras do sol (crítico) | **Sol em passos de 0,25° feito em 2026-11-29 (desempenho; veja "Diagnóstico de desempenho"). Sombra macia ainda é decisão sua:** a luz é a do relógio, aprovada na Fase 0 de escuridão. Opção: aumentar o `source angle` do sol para sombras macias de dia nublado |

### Estado da Fase 0 (2026-11-29, tarde; falta o teste do usuário)
Feito e validado (0 interseções), com fotos noturnas no Simulate e crítica de um agente Sonnet sem contexto (noite: 6/10; ruas e livraria "passam", estacionamento e igreja ainda escuros):
- 0.1 cúpula de névoa recentrada (origem, raio 97 m): as casas da Elm não aparecem mais cortadas. Pinheiros que ficariam cortados saíram.
- 0.2 toldo com tecido de verdade: `M_Town_Fabric` (trama e fio das texturas de roupa MetaHuman, copiadas para `/Game/Library/Textures/Town`) e `MI_Town_LibAwningFabric` listrado verde-escuro/creme, listras descendo pela inclinação (`StripeAxis` 1, `StripeCount` 8). Script `Tools/town_fabric.py`.
- 0.3 cornija: termina rente ao vizinho no sul e tem retorno de quina no norte (`FC_CorniceReturn_N`). 0.4 caixotes e banco: fora. 0.5 letreiro dourado no plano do vidro (X 1039, atrás dos caixilhos). 0.6 decalques de reboco: fora. (`Tools/town_phase0_facade.py`.)
- 0.7 luminárias de rua: cabeça do Blender trocada pelo braço com globo `SM_Light_Set_61b` do Lighting VOL.5 (`Tools/town_phase0_street.py`).
- 0.8 asfalto: `MI_Town_Road` é filho do `MI_Asphalt_09a` (VOL.6) com o interruptor **"Additional Roughness Controls?"** ligado (sem ele o `Roughness Multi/Power` é ignorado e o asfalto vira espelho), `Roughness Multi` 1,5, `Power` 0,6.
- 0.9 vida na rua (`Tools/town_props_rules.py`, rótulos `NP_`): 6 carros do Vehicles VOL.4 (3 no estacionamento, 3 na guia), lixo nas sarjetas, sacos na passagem e no estacionamento, desgaste no asfalto (decalques com opacidade pela metade). As poças foram tiradas (pareciam óleo).
- Luz da noite (`Tools/town_night_fixes.py`, `NP_Fix_`), sempre com luminária visível: 2 luminárias de parede na passagem, poste de madeira com refletor no estacionamento (luz embaixo do refletor, ~200 cd), poste na calçada da igreja, lanterna e 2 refletores de chão na igreja, postes nas duas esquinas da Elm, lanterna na porta do hotel, 5 janelas de cima acesas fracas do outro lado da rua. Base de azulejo em xadrez virou concreto (`town_variety.py`). Holofotes do letreiro da livraria a 60 %.
- **Base das vitrines (2026-11-30, pedido do usuário):** a base dos prédios prontos voltou ao azulejo do kit em cor escura (`tile_trim_color_black`; `tile_trim_color_green` no W4, que tem esquadrias verdes), pelo `Tools/town_variety.py`. O `concrete_trim` de antes era outra folha de acabamento: o UV das vitrines é medido para a folha do azulejo, então caíam faixas misturadas (grega, moldura, listras), com cara de remendo. O script agora decide pelo material **original da malha** e pode ser rodado sozinho; antes deixava passar o `tile_trim__color_pckr` (dois sublinhados) no N1, no W1 e no W6. Fotos de dia e de noite em `Saved/TownPlans/base_azulejo/`.
- **Sem redoma (2026-11-30, pedido do usuário):** a cúpula `FogFar` foi **apagada** do `BP_OutsideFog` (cortava o que ficava além de 150 m), e o `SM_Sky_Box` do Stationer (a pintura de céu com nuvens e pássaros) é **escondido no jogo** pelo `BP_SkyBoxScaler`, que não o escala mais. Depois, no mesmo dia, ele saiu de vez: a `L_Library` usa agora a cópia `L_Library_Lighting`, sem ele (SCENE_MAP, "Nível de luz próprio"). O mesmo ator desliga, em tempo de execução, o `LightShaftOcclusion`/`Bloom` do sol: sem a cúpula, apareciam raios escuros no céu de dia. Fotos com e sem, de dia e de noite: `Saved/TownPlans/redoma/` (de noite quase não muda; de dia a névoa fica cinza-neutra). A névoa da cena (`ExponentialHeightFog` + `LocalFog`) basta.
- **Cornija da livraria com peças do kit (2026-11-30, pedido do usuário):** a `SM_Lib_Cornice` do Blender e o retorno torto da quina norte saíram. No lugar, a mesma cornija creme com dentículos do hotel N1 (`beam_upper_roof_trim_a`: 1x1 + 4x1 + 1x1 com `end_l`/`end_r`, Y ±478, escala Y 1,086, Z 760–877, material `concrete_trim_CLR_PKR`), `Tools/town_libcornice.py` (rótulos `FC_Trim_*`). O topo em 877 cobre a laje do telhado da livraria (Z 870), que aparecia por cima vista do alto. As pilastras foram esticadas até 760 e ganharam o tom da pedra (`MI_Town_TrimStone`). Fotos em `Saved/TownPlans/cornija/` (`antes`, `depois3`).
- **Postes da Main Street (2026-11-30, pedido do usuário):** o braço `SM_Light_Set_61b` era um pescoço de ganso de letreiro, com a cúpula aberta para o lado ("a lâmpada parece que tá de ladinho"). Foi trocado pelo braço com luminária cobra do mesmo pacote dos postes (`SM_Electric_Poles_Set_01aae`, King Wash; escala 1,25, base em Z 545), com o `SpotLight` logo abaixo da lente. As lentes das luzes de sódio usam `MI_Town_PoleLensWarm`; a luminária queimada de propósito (leste, Y −1650) usa `MI_Town_PoleLensDead`. O pé cônico dos postes ficava inteiro acima da calçada (pivô em Z 26) e perto do meio-fio: agora o pivô fica em Z 6 e os postes recuaram 15 cm da rua (oeste X 1310, leste X 2215). Script `Tools/town_poles_fix.py` (idempotente); depois dele, rode `Tools/town_wires.py`, que agora lê o topo de cada poste. Os postes do semáforo da Elm (`TR_SpanPole*`) não mudaram. Fotos em `Saved/TownPlans/poste/` (`dia`, `noite`, `noite2`).
- **Luminárias girando (2026-11-30, usuário: "por que essas lâmpadas tão rodando?"):** os Blueprints de luz dos pacotes Meridian (`BP_Grocery_Store_Exterior_Light_01c/01f` do King Wash e `BP_Exterior_Light_01a` do 14 Widow St) vêm com um `RotatingMovementComponent` ligado (yaw 180°/s), e giram assim que o jogo roda. Nas 7 instâncias dos subníveis `L_Town_StripMall` e `L_Town_Trailer`, `rotation_rate` foi zerado e `auto_activate` ficou falso (por instância, sem editar o pacote). Conferido no Simulate.
- **Crítica sem contexto de 2026-11-30 (6,5/10 à noite) e correções (`Tools/town_critic_fixes.py`, rótulos `CF_`, rodar depois de `town_props_rules` → `town_night_fixes` → `town_alley`):** meio-fio cinza (`MI_Town_CurbGray`), amarelo só no trecho do hidrante; os postes `99a` dos `NP_Fix_` (esquinas da Elm e da Church St, estacionamento), que à noite viravam só um fuste aceso, agora são poste de madeira com braço cobra (o do estacionamento foi para a borda do lote, X 2430); terceira arandela na entrada da passagem lateral (X 960, 40 cd); mais 4 carros estacionados (`Wagon` e `Tow_Truck` no leste, `Car_24a` e `Van` no oeste; o `Truck_02a` é um cavalo mecânico e saiu), 3 lixeiras e um banco. Ficou para depois: fachadas escuras em volta, barreiras no fim das ruas, calçada que termina seca. **Poças:** o usuário liberou (2026-11-30); a "regra sem poças" tinha vindo dos decalques de desgaste que pareciam óleo, não dele. Fotos: `Saved/TownPlans/critico_2026-11-30/` (`_folha.jpg` antes, `_folha_depois.jpg` depois).
- **2ª rodada (2026-11-30, mesmo script, que agora roda o `town_night_fixes.py` no começo para não perder os postes):** as 30 barreiras e cones do fim das ruas (`SX_Block_*`/`SX_Cone_*`, do `town_streetprops.py`) saíram; a rua some na névoa e o limite do jogador continua nas caixas invisíveis do `BP_OutsideFog`. Seis meios-fios de retorno (`CF_CurbReturn`) fecham a ponta da calçada da Main nas transversais (Y −6700, 3300 e 4100). Janelas de cima: 18 de 61 sorteadas (determinístico) + as 10 do `LITW`, em 3 tons quentes e fracos (`MI_MS_WinLit_Dim` 0,26, `_Warm` 0,30, `_Amber` 0,22; antes era bege chapado a 0,6, que a crítica chamou de "retângulo solto"). Fotos: `Saved/TownPlans/critico_2026-11-30/_folha_rodada2.jpg`.
- **3ª rodada (2026-11-30, 2ª crítica também 6,5/10: "janelas = retângulos bege chapados", "fachadas pretas"):** material novo `M_Town_WinCurtain` (`Tools/town_wincurtain.py`): o emissivo vem de um padrão pela **posição no mundo** (não depende do UV das janelas do kit), com dobras de cortina verticais (`FoldPeriod` 14 cm) ou persiana horizontal (`SlatPeriod` 6 cm, `Horizontal` 1) e uma variação lenta entre janelas. `MI_MS_WinLit_Dim/_Warm/_Amber` e `MI_MS_InteriorDim` (vitrines) agora são filhos dele. Os cones das 13 luzes de poste abriram de 35/65° para 42/79°, para a luz rasante pegar o tijolo das fachadas (a mesma luz da luminária, sem preenchimento). A "textura esticada" da esquina da Elm era só a calçada vista rente da câmera. Fotos: `_folha_rodada3.jpg`.
- **3ª crítica (6,5/10, a nota parou):** o que falta agora é trabalho grande (letreiros e interiores de loja, variedade dos prédios em volta, carros mais velhos e sujos, outras cores de luz). Corrigido o defeito novo, o brilho no asfalto molhado: `MI_Town_Road` com `Normal Intensity` 0,45 e `Detail Normal Intensity` 0,25 (o granulado virava purpurina sob as luzes); e as luzes de poste com `source_radius` 22 e `specular_scale` 0,45 (o reflexo da lente era uma estrela pontual na frente da câmera). O asfalto continua molhado. Fotos: `_brilho.jpg`.
- Fase B começou: hotel N1 (`Building_01_A`, tijolo cinza) na esquina noroeste da Elm (`demo_place.py`, lote N1).
- Rodada final da noite: decalques de desgaste e montes de cascalho grandes tirados (pareciam remendos); faixas de vaga tiradas (o estacionamento é de cascalho); postes nas duas esquinas da Church St; dos 8 postes da Main, 3 com luz fria de vapor de mercúrio, os outros de sódio, e 1 queimado (`PR_StreetLight_13`, Y −2978). Fotos finais da noite: `Saved/TownPlans/fase0_noite/`.
- **Fase A (2026-11-29, `Tools/town_alley.py`, rótulos `AL_`):** antes, o jogador podia seguir pela passagem até o vazio atrás dos prédios. Agora a passagem termina num portão de madeira fechado em X −795 (`SM_Fence_Metal_NN_14e`, postes e um `AL_Block`). Atrás dele há um trecho do beco: asfalto, caçamba (`SM_Trash_Plastic_Dumpster_NN_01a`), sacos, poste com refletor (120 cd) e a cerca dos quintais em X −2250. Portas dos fundos: falta (nenhuma malha instalada serve).
- **Pendente:** igreja ainda some na névoa à noite (fica como silhueta); o lixo grande demais (`NP_` de lixo grande demais); a igreja ainda some na névoa à noite; vagas pintadas do estacionamento não aparecem; 0.10 (igreja/trailer nos lotes) e 0.11 (sombras) ficam com o usuário.
- **Pacotes:** instale **um por vez** pela Fab (vários de uma vez: o editor cancela os outros quando o primeiro termina).

### Névoa maior: céu do Stationer ampliado em tempo de execução (2026-11-29, destrava as fases B–E)
A cúpula de névoa (`FogFar` do `BP_OutsideFog`) tinha que ficar dentro da esfera de céu `SM_Sky_Box` do Stationer (100 m de raio na origem), senão a pintura do céu aparecia: tudo além de ~97 m ficava cortado. Agora o ator **`SkyBoxScaler`** (`/Game/Library/Blueprints/BP_SkyBoxScaler`, pasta `Gameplay` da `L_Library`) acha o `SM_Sky_Box` no BeginPlay, muda a mobilidade para Movable e o escala por `SkyScale` (3). Nada é salvo no Stationer. A cúpula foi para **150 m de raio** (`Tools/town_fog.py`, `DOME_SCALE` (−300, 300, 300)). Conferido no Simulate: sem pintura de céu nem horizonte, e o interior da livraria de dia sem mudança. **No editor parado a esfera continua com 100 m**: fotografe sempre no Simulate. Para crescer mais, aumente `SkyScale` e a cúpula juntos (cúpula < 100 × `SkyScale` − distância do centro).

### Fase A — beco Lantern e fundos da Main St (saída 2)
- Beco de 6 m entre X −22 e −16, da Church St à Mill St: chão de asfalto velho, caçambas, portas de serviço (Buildings VOL.12), escadas de incêndio, medidores e caixas de luz (Buildings VOL.2), calhas (VOL.9), dutos (VOL.10), postes de madeira com fios e luminárias de parede (Lighting VOL.3).
- Fundos dos prédios W1–W6 e da livraria: porta dos fundos da livraria (entra no design da livraria) e a escada de incêndio do W4 até a janela do mezanino (saída 3).
- Pacotes: Buildings VOL.2/3/9/10/12/15, Lighting VOL.3, TRASH VOL.2, Horror and Decay VOL.2.

### Fase B — Main St norte, Mill St e ferrovia
- N1 hotel (MBS `Building_01_A` ou `01_B`, tijolo trocado pelo `town_variety.py`), N2 locadora/cinema (`05_A`/`05_C` + marquise com Signage VOL.5), N3 oficina (galpão pequeno do Brooke), N6 posto (Abandoned Gas Station, limpo do mato; a placa "STONE" sai), N9 depósito com vagões parados (Brooke + Train pack).
- Mill St com a passagem de nível **bloqueada** (cancela abaixada, cavaletes): é o limite norte. Mata além dos trilhos.
- Pacotes: Modular Building Set (já instalado e inteiro), Abandoned Gas Station, Brooke Industrial Town (já parcial; reinstalar inteiro), Signage VOL.3/5, Train pack.
- **Tentativa de N2/N3 (2026-11-29, noite) descartada:** `Building_03_A`/`03_B` são prédios de apartamento de 4–5 andares, sem vitrine no térreo, e a Main St (asfalto, calçadas, meio-fio) **termina em Y ~7200**, logo depois do hotel: eles ficavam além do fim da rua. `PLACES` de N2/N3 ficaram vazios em `demo_place.py`. **Antes de N2/N3: estender a Main St para o norte** (`town_street.py`) e achar um prédio baixo com vitrine (nenhum dos demos que sobraram tem 1–2 andares inteiros; os `07_A_*`/`ZP*` são só enfeites). O chão `ST_GroundWest_219` foi estendido até Y ~14000 (inofensivo).
- `town_treeline.py` agora pula a área do hotel (`EXCLUDE`) e tira toda árvore cuja copa encosta num prédio `DB_` ou num carro/objeto de quintal (era o `deltrees.py` avulso).

### Rodada B da noite (2026-11-29): luminárias que acendem o chão
O crítico sem contexto deu 6,5/10. Ele disse que os postes de madeira das esquinas, do estacionamento e da passagem "acendiam só a si mesmos". Com isso:
- os postes `99a` passaram de 200 para 550 cd (`POLE_CD` no `town_night_fixes.py`; os da Main têm 900);
- as lâmpadas engradadas da passagem foram para 28 e 22 cd;
- a lanterna do hotel e a da porta da igreja, para 16 cd;
- o poste do caminho da igreja, para 14 cd;
- os holofotes da igreja, para 800 cd;
- o poste do beco (`AL_PoleLight`, `town_alley.py`), para 350 cd.

Também foram acesas mais 5 janelas de cima (W4, E2, W6; lista `LITW`). Os pedidos do crítico que ferem regras do usuário foram ignorados: luz de preenchimento sem luminária e decalques de poça (pareciam óleo). Fotos: `Saved/TownPlans/rodadaB_noite2/`.

### Fase C — Widow St (casas e trailers)
- 16 lotes residenciais (R1.x, R2.x, R3.x) + 4 trailers (S2.x). Casas: cópias do subnível da 55 Elm (`L_Town_House_*`) com tábuas de outra cor (Realistic Materials VOL.2/3) e **giradas/espelhadas**, para nunca haver duas iguais lado a lado; a American Suburban House (só por fora) para variar.
- Cercas e portões que abrem entre quintais (Fences and Gates VOL.3, Fences VOL.4), quintais (Suburbs VOL.22/27, Foliage VOL.16/19/34), garagens no beco.
- Pacotes: Meridian VOL21 (instalado em parte), Meridian VOL31, American Suburban House (projeto completo: migrar só o exterior), Fences and Gates VOL.3, Suburbs VOL.22/27, Foliage VOL.16/19/34, Realistic Materials VOL.2/3.

**Estado da Fase C (2026-11-29, noite; falta o teste do usuário)**
- **Casas R1.1–R1.4 prontas:** subníveis `L_Town_House_E/F/G/H`, cópias da `House_A`/`House_B`, que são o mesmo mapa da 55 Elm com 788 atores cada. Ficam em X −4500, nos Y −5400, −3000, −600 e 1800, com **yaw −90**: a frente, que no mapa fica em −Y, passa a dar para o oeste, para a Widow St. A porta fica em X −5110 e a cerca dos fundos em X −3167. O posicionamento está no `town_sublevels.py`, e as casas entraram no `BUILD_SUB` do validador.
- **Variedade:** F com tábua cinza-clara (`MI_House_Siding_05b`) e H com cinza-escura (`03a`); E e G mantêm a `04b` original. O carro do quintal saiu de F e de H. As quatro são a mesma casa; a variedade de forma fica para quando a American Suburban House ou o Meridian VOL31 inteiro entrarem.
- **Widow St** (`Tools/town_widow.py`, rótulos `WD_`, no `L_Library_Street`, 168 atores): leito de X −7000 a −6200, de Y −6700 a 3300, com faixa dupla amarela. De cada lado, meio-fio, faixa de grama e calçada de 1,5 m. A Church St e a Elm St foram esticadas até X −7800. Há dois postes `99a` (550 cd) do lado leste.
- **Mata no lado oeste:** as casas R2.x ainda não existem, e esse lado mostrava um descampado acabando na borda do chão (X −8000). Ele foi fechado com uma faixa de 22 pinheiros (`town_treeline.py`, que agora também pula a rua e os lotes).
- **Gramado:** a `MI_Widow_Lawn` é terra tingida de verde-oliva. Não há material de grama de chão instalado: a `MI_Field_Grass_NN_01a` do King Wash é de cartão de folhagem e ficou xadrez, e a `MI_Town_Grass` está sem pai. De dia o gramado parece terra; **à noite ele não aparece** (fotos `Saved/TownPlans/faseC_noite/`). Grama de verdade precisa de um pacote de chão, como o Realistic Materials de terreno ou um Foliage VOL.
- **Desempenho:** veja "Diagnóstico de desempenho" logo abaixo. As casas não são o problema principal.

### Diagnóstico de desempenho (2026-11-29, noite; editor reaberto, Unreal em primeiro plano, vista do balcão às 16:00)
- **Com a cidade: 33–46 ms de GPU; sem nenhum subnível da cidade: 20–26 ms.** A cidade custa ~15 ms, contra os +2,2 ms de 2026-11-27. Estes 20–26 ms sem a cidade também estão acima dos 14 ms de antes. Parte disso é a resolução do PIE (1608×804) e parte é a VRAM no limite: 7,6 de 8 GB já com o editor recém-aberto.
- **Já corrigido:**
  - Um decalque **órfão** do `town_libdecor.py` (rótulo `DecalActor`, tamanho padrão de 2,5 × 5 × 5 m, na fachada em X 1058) atravessava a parede e custava **~3,8 ms**. Foi apagado, e o `town_phase0_facade.py` agora também apaga esses órfãos.
  - As borboletas do trailer (é noite) foram tiradas.
  - **`Tools/town_perf.py`** desliga o `affect_translucent_lighting` das 95 luzes de fora, o que economiza ~1,9 ms. Rode-o **por último** na ordem dos scripts.
- **O que ainda custa** (diferença com e sem a cidade):
  - sombras virtuais do sol: +3,3 ms. O `BP_GameClock` move o sol a cada quadro e o cache da sombra nunca vale;
  - `Nanite::BasePass`: +3,4 ms, com muitos materiais diferentes nos prédios prontos;
  - Lumen (screen probes e card captures): +2,5 a +3 ms;
  - `BasePassParallel` não-Nanite: +1 ms.
- **Propostas (decisão do usuário):**
  1. Fazer o relógio girar o sol em passos (por exemplo a cada 10 s de jogo), para o cache de sombra virtual funcionar. É mudança no `BP_GameClock`, e é o item 0.11.
     **Feito em 2026-11-29 (aprovado pelo usuário):** no `BP_GameClock.ApplyLighting`, um nó `SnapToGrid(Float)` com grade de **0,25°** entre a elevação calculada e o `MakeRotator` do sol; a intensidade do sol e a do SkyLight continuam suaves. O sol dá um passo a cada ~3,7 s reais de dia (~2,2 s à noite, quando a intensidade já é 0). Medido vista do balcão às 16:00, em duas rodadas: **`ShadowDepths` caiu de 3,2–8 ms para 2,1–2,5 ms**. O quadro inteiro ainda oscila (25–38 ms) por outros motivos (VRAM no limite).
  2. Tirar a sombra dos prédios que ficam longe da livraria.
  3. Fundir cada prédio pronto numa malha Nanite nossa (Merge Actors para `/Game/Library`). Isso muda o fluxo `demo_place` → `town_variety`.
  4. Medir também na rua à noite, que é onde o jogador vê a cidade.
- **Medir:** `BP_PerfDriver` mais `Tools/fg.ps1 set` e o `- Frame Time` do log. Uma medida só não basta: rode pelo menos 2 vezes e compare com a cidade fora do mundo (`town_off`/`town_on`: remover e recolocar os subníveis; o `town_sublevels.py` recoloca os `L_Town_*`, e o `L_Library_Street` volta na origem como `AlwaysLoaded`).
- **Armadilha:** `duplicate_asset` de um subnível carregado com transform **grava esse transform** nas posições dos atores da cópia. Foi preciso deslocar os 788 atores de volta. Edições por Python em atores de subnível não marcam o pacote como sujo, e o `town_save.py` não os salva: use `save_packages([pacote], False)`.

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

## Plano para passar de 6,5 (2026-11-30, depois de 3 críticas sem contexto paradas em 6,5/10)
As três críticas concordam: o clima (névoa, poças de luz, asfalto molhado) funciona; o que segura a nota é a rua parecer **cenário vazio**: prédios em volta como blocos pretos, vitrines sem nada dentro, nenhum letreiro, carros limpos demais e uma cor de luz só (âmbar). Cada etapa abaixo segue a regra de sempre: plano com fotos de antes, aprovação, montagem por script idempotente, validador, fotos de noite às 21:00 e crítico sem contexto no fim. Tudo com peças que já estão instaladas.

| # | Etapa | Peças (já instaladas) | O que muda | Custo |
|---|---|---|---|---|
| 1 | **Lojas com algo dentro** | `Store_fronts_interiors` do Modular Building Set (9 interiores que encaixam nas vitrines do kit) | Interiores atrás do vidro das vitrines do E2 (em frente à porta), do W4 (vizinho) e do E4; luz fraca de dentro **com luminária visível** (lâmpada de teto ou de vitrine); uma loja "fechada" com persiana e uma com luz de fundo | médio |
| 2 | **Letreiros** | `Store_Signs` (`sign_store_a/b/c/d`, quadro de letreiro) + textura de texto feita por nós (PIL, fonte de época, como a faixa LANTERN & LETTERS) | Nomes plausíveis de 1996 escolhidos pelo usuário (ex.: farmácia, barbearia, loja de ferragens, lanchonete), sem marca real; um letreiro velho apagado | médio |
| 3 | **Outras cores de luz** | `M_Town_Glow` (já tem `BlinkSpeed`/`BlinkAmount`) e `M_Town_WinCurtain` | Uma janela fria de fluorescente, um "OPEN" em neon verde ou vermelho numa vitrine, um letreiro piscando de leve | pequeno |
| 4 | **Carros de 1996** | `MI_*` do Vehicles VOL.4 (4–6 cores por modelo; o mestre tem `MF_Dust`) | Cópias nossas com cor desbotada e poeira; nenhum carro com cor repetida perto do outro; a pickup verde mais suja | pequeno |
| 5 | **Paredes cegas** | `Upper_Deco` (escada de incêndio, sacada), `Building_Deco` (ar-condicionado, painéis, exaustor, fiação), calhas do Meridian | Nas laterais pretas mais vistas (vizinho norte da livraria, os dois lados da Main perto da porta): escada de incêndio, uma porta de serviço com arandela, calhas e um exaustor; nada flutuando (validador) | médio |
| 6 | **Vida pequena** (opcional) | Lixo do Meridian, `Newspaper_Stand`, `Vending_Machine` do King Wash | Jornaleiro junto a uma porta, máquina de refrigerante acesa (luz fria, com fonte visível), papel na sarjeta | pequeno |

**Ordem sugerida:** 1 → 2 → 3 (as três juntas tiram a sensação de "rua morta" vista da porta), depois 4 e 5, e a 6 se ainda faltar vida.
**Decisões do usuário antes de montar:** quais lojas cada prédio vira (nomes dos letreiros); se o neon "OPEN" pode (é texto, mas faz sentido); quantas vitrines acesas (uma cidade de terror pode ter poucas).
**Desempenho:** interiores e letreiros são malhas leves; a luz de dentro de cada loja é 1 luz pequena (sem sombra). Medir com o `BP_PerfDriver` depois da etapa 1.

## Ajustes de 2026-12-01 (pedido do usuário; conferidos por foto)
- **Poste duplo na esquina NE da Elm:** o `CF_Pole_4` (poste de madeira com braço cobra) ficava a 75 cm do
  `TR_SpanPoleE` (poste do semáforo). Ele saiu e o braço (`CF_PoleArm_4`) e a luz (`NP_Fix_ElmNEPoleLight`) foram para
  o poste do semáforo (a mesma malha, `SM_Electric_Poles_Set_01a`). O `Tools/town_critic_fixes.py` faz isso sozinho
  agora (`SNAP`).
- **Fios voando:** dois cabos de spline do King Wash (`BP_SplineTool_Deformation` e `…2` no `L_Town_StripMall`, Z ~956)
  iam até um poste que não veio com o King Wash quando ele mudou de lugar. Foram apagados. As 8 fiações casa–poste
  (`SM_Telephone_Pole_01d` nos `L_Town_House_A..H`) também saíram: o telhado some na névoa e o fio fino continuava
  visível, parecendo solto no céu. Fotos em `Saved/TownShots/poste_*_depois.png` e `fio_1.png`.
