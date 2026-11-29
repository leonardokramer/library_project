# Brief: refazer o lado de fora da livraria (para começar num chat novo)

Escrito em 2026-11-28, depois da **5ª tentativa reprovada** pelo usuário ("ficou absurdamente ruim... péssimo mesmo").
Este doc reúne tudo o que se aprendeu nas 5 tentativas para que a 6ª não repita os mesmos erros.

**Leia antes de começar:**
- `CLAUDE.md` (regras do projeto; nunca commitar sem pedir);
- `docs/TOWN_PLAN.md` (o jogo completo: cada saída da livraria leva a uma parte da cidade);
- `docs/TOWN_ART_PASS.md` (diário das tentativas e pesquisa de referências);
- `docs/MCP_WORKFLOW.md` (seções "Python do editor pelo console" e "Vigia de scripts e fotos sem MCP");
- `docs/SCENE_MAP.md` (seções "Porta que abre e lado de fora", "Rua e vilarejo", "Bairro", "Main Street densa").

---

## 1. O que o usuário quer (nas palavras dele, resumidas)

- **Clima:** uma cidadezinha americana de 1996 na névoa, no espírito de *Silent Hill* (referências que ele mandou: SH2 remake, SH f, Townfall). Bonita, aterrorizante e **opressora**: o jogador deve se sentir pequeno.
- **Coerência:** "precisa fazer sentido como vilarejo"; "tem que ser coeso e fazer sentido com a realidade". Nada fora de lugar.
- **Qualidade:** "os personagens são MetaHumans, então existe um nível de qualidade que precisa casar com a qualidade interna da livraria e dos personagens". O que for feito precisa ficar **o mais perto possível do nível dos assets comprados**. "Mais realista do que essa vibe de PS1."
- **Método:** "acho que vale mais a pena usar as estruturas já prontas que eu tenho no Fab e só complementar do que fazer do zero". Ele **aceita** que os assets dele montem **mais um bairro residencial do que um centro comercial**: "prefiro algo mais trabalhado então com esses assets".
- **Regras permanentes (memória e CLAUDE.md):**
  - plano + fotos **antes** de colocar objetos;
  - toda luz nova precisa de **luminária visível** (nada de luz invisível de preenchimento);
  - nada de logo, imagem ou texto que não faça sentido;
  - ajustar posições com a cena parada e julgar pela vista do jogador;
  - **nunca commitar nem dar push sem confirmação explícita a cada vez**;
  - não editar `/Game/Stationer` nem os pacotes de terceiros (salvar só `/Game/Library`).

---

## 2. Histórico das 5 tentativas (o que foi feito e o que o usuário disse)

### Tentativa 1: rua aberta (noite de 2026-11-27)
- **Feito:** calçadas, asfalto, postes de madeira, King Wash do outro lado da rua (com estacionamento na frente), 2 lojas baixas feitas no Blender ao lado da livraria e névoa em caixa com paredes.
- **Problema:** muito espaço vazio; parecia cenário, não cidade.

### Tentativa 2: bairro (tarde de 2026-11-27)
- **Feito:** cruzamento da Elm Street com semáforos, 3 casas do 55 Elm, trailer, cercas, gramado e névoa cinza estilo SH2.
- **Problema:** ainda aberto demais; a névoa em caixa deixava uma linha no céu.

### Tentativa 3: passe de arte (2026-11-27)
- **Feito:** luminárias de braço com lâmpada visível, 33 fios, entulho espalhado por script (204 objetos `CL_`), 4 janelas acesas com abajur, caixa de névoa fechada e pinheiros.
- **Usuário:** "ainda tá com a lacuna no horizonte, a linha no céu, a roda do carro atravessa o chão, o poste solta luz do megafone... muitos espaços vazios".

### Tentativa 4: Main Street densa (noite de 2026-11-27, sem supervisão)
- **Feito:** pesquisa de referências; 14 tipos de prédio de tijolo de 2 a 4 andares **modelados no Blender**; fileiras contínuas; cinema e hotel fechando as pontas; neon que falha; cúpula de névoa.
- **Usuário:** "a estrutura em si tá bem legal, mas as texturas tão muito chapadas e retas... vc modelou todos os prédios e não usou quase nada dos assets do fab... tá tudo muito reto parecendo low poly... vibe de PS1".

### Tentativa 5: "realismo" por cima da 4 (madrugada de 2026-11-28)
- **Feito:**
  - chanfros e detalhes nos prédios do Blender;
  - materiais da Dekogon tingidos;
  - fachadas "vestidas" por script (`Tools/town_dress.py`: AC nas janelas, eletrodutos do VOL.15, caixas elétricas, decalques);
  - escola Cedar Point no lugar do cinema;
  - diner com vidro e móveis;
  - mais carros.
- **Usuário, com 10 fotos:** "ficou absurdamente ruim". Os defeitos que ele apontou:
  1. **Canos em lugares sem sentido nenhum:** feixes de canos brancos do VOL.15 (`SM_Building_Addons_12a*`) em pé na frente da vitrine do diner, encostados no vidro e na pilastra.
  2. **Texturas ainda "extremamente retas":** a fachada continua uma caixa lisa; a textura de tijolo não salva a geometria simples.
  3. **"Caixotes que parecem climatizadores soltos na rua do nada":** bancas de jornal (`SM_Newspaper_Stand*`) e caixas de força (`SM_Power_Boxes*`) que o `town_clutter.py` espalhou ao acaso em fila na calçada, na frente da farmácia e do outro lado.
  4. **Ar-condicionado em janela de vidro** e de jeito estranho (caixa flutuando na frente do vidro, girada errado).
  5. **Fios colocados em janelas de vidro:** o cabo enrolado e o conduíte apareciam através da vitrine ou colados nela.
  6. **O diner não faz sentido por dentro:** salão branco estourado, uma mesa e uma cadeira soltas, parede de azulejo chapada, nada de balcão de diner.
  7. **Cano colado no vidro** (de novo, o VOL.15).
  8. **Pneu de carro atravessando a calçada:** a perua (`CAR_` em X 1480) ficou em cima do meio-fio; o pneu dianteiro some na guia amarela.
  9. Também visto nas fotos dele: banca de jornal com o logo "MERIDIAN MORNING NEWS" (texto de marca fictícia, mas vale a regra "nada de texto sem sentido"), janelas com retângulo branco chapado (acesas sem fundo) e a faixa amarela do meio-fio com textura esticada.

---

## 3. Por que deu errado (causas de verdade)

1. **Gerar em vez de usar pronto.** Prédios modelados por script nunca chegam ao nível de um asset comprado: faltam silhueta irregular, desgaste modelado, variação, peças de verdade (calhas, rufos, vergas, caixilhos com perfil) e texturas feitas para aquela geometria. Chanfro e textura tingida não resolvem.
2. **Colocar por regra ou sorteio, sem pensar em cada objeto.** "AC em 12% das janelas", "conduíte numa quina", "30 objetos aleatórios na calçada". A regra não sabe o que há ali (vitrine, porta, vidro), e o resultado não faz sentido no mundo real.
3. **Não verificar de perto.** As fotos eram 12 panoramas pequenos (480×270 no contact sheet), quase sempre à noite e escuros. Os erros de perto (cano no vidro, pneu no meio-fio, caixa solta) não aparecem nesse tamanho. As críticas às cegas também julgavam o clima, não a lógica de cada objeto.
4. **Área grande demais.** Uma rua de 140 m com mais de 30 prédios, enquanto o jogador anda só ~25 m para cada lado da porta. A energia foi para quantidade, não para os 50 m que importam.
5. **Pressa em iterar no editor antes de ter um plano visual aprovado.** O usuário aprova pelo que vê; mudar a cena antes de mostrar o plano gerou 5 rodadas de retrabalho.
6. **Props escolhidos pelo nome, sem ver a malha.** `SM_Building_Addons_12*` tem nomes genéricos; escolhi pelas dimensões e por uma única foto em grade.
7. **Interior "de vitrine" montado sem referência.** O diner não teve layout de diner (balcão comprido, banquetas, cabines, cardápio iluminado). Foram peças avulsas do pacote da escola e da igreja.

---

## 4. O que fazer para ser melhor (regras novas de processo)

### 4.1 Material
- **Usar só construções completas da Fab** (mapas `BUILDING_*` e malhas inteiras de prédio) e props da Fab com **função clara e lugar óbvio**.
- **Não modelar prédios.** Blender só para peças pequenas que não existem em pacote nenhum, e no mesmo padrão (ex.: a fachada da livraria já feita).
- **Nada de espalhar por sorteio.** Todo objeto é colocado de propósito, com coordenada escolhida.

### 4.2 Escopo
- **Prioridade 1:** o que se vê **da porta** (porta em X ~1040, Y 164..251; o jogador sai para +X), da calçada da livraria e do meio da rua.
- **Prioridade 2:** os ~25 m para cada lado, onde se anda (`BlockNorth/South` do `BP_OutsideFog` em Y ±2400, `BlockEast` em X ~2550).
- **Prioridade 3:** marcos e silhuetas na névoa ao fundo (igreja, escola, caixa-d'água, árvores). Só precisam funcionar como silhueta.
- **O resto não existe:** não gaste tempo onde ninguém vê.

### 4.3 Planejamento (antes de tocar no editor)
- **Modo de plano** no começo do chat.
- **Inventário real com medidas:** abrir os mapas `BUILDING_*` e medir as **paredes** (não o terreno inteiro). Anotar a largura, a profundidade e a altura de cada construção, de que lado fica a frente e o que vem junto (terreno, árvore, estacionamento, cerca).
- **2–3 propostas de layout**, cada uma com:
  - **mapa visto de cima** (imagem desenhada com Python/Pillow): lotes, ruas, calçadas, a livraria e a porta, os limites de onde se anda e a cúpula de névoa;
  - **o que se vê de cada uma das vistas-chave:** porta → em frente; calçada → norte; calçada → sul; meio da rua → cada direção;
  - **o motivo de cada coisa estar ali** (ex.: "o King Wash é o comércio vizinho, a 1 lote; a igreja aparece no fim da rua como bússola").
- **Mostrar ao usuário e esperar aprovação.** Mostrar com fotos de referência quando ajudar (pesquisa no `TOWN_ART_PASS.md` e brief em `side-session-notes/.../town_references.md`).

### 4.4 Montagem
- **Construções:** duplicar o mapa `BUILDING_*` para `/Game/Library/Maps/Town/` e adicionar como subnível com transform (receita no §7). Enxugar luzes internas, móveis invisíveis de fora e sombras, para o desempenho.
- **Props:** um script por grupo, com uma **lista explícita** de (malha, posição, rotação, motivo). Exemplos de motivo bem dados:
  - a lixeira junto da porta de serviço do King Wash;
  - o carro estacionado junto ao meio-fio, com as rodas no asfalto e a 20–30 cm da guia;
  - a caixa de correio no fim da calçada da casa.
- **Carros:** medir o meio-fio e as rodas. O meio-fio da livraria fica em X 1349..1364 e o asfalto em X 1364..2164, com o topo da calçada em Z 10 e o asfalto em Z −11. O carro precisa ficar com o lado na guia e as rodas no asfalto; conferir o pneu por foto de cima e de lado.
- **Anexos de fachada (canos, AC, caixas elétricas):** **só onde existem de verdade:**
  - AC em janela de casa ou apartamento que abre, apoiado no peitoril e virado para fora, nunca em vitrine;
  - calha e cano de descida no canto do telhado até o chão, seguindo a calha;
  - caixa elétrica e medidor na parede lateral ou de serviço, perto do chão, nunca na frente de vidro.
  - Na dúvida, **não coloque**.
- **Interiores vistos por vitrine:**
  - **só se fizerem sentido e se houver peças adequadas** (diner = balcão comprido, banquetas, cabines, cardápio; lavanderia = máquinas);
  - se não houver peças, prefira **vitrine fechada**: persiana baixada, tapume, papel de jornal ou cartaz "FOR LEASE" (texto que faz sentido).
- **Luz:** toda luz nova com luminária visível; janelas acesas só onde há um cômodo de verdade atrás (as casas da Meridian têm interior).

### 4.5 Verificação (obrigatória, antes de mostrar ao usuário)
- **Fotos de perto de cada grupo** colocado, em 1280×720, de dia e às 19:30. Olhar uma por uma e perguntar: "isso existe assim na vida real?".
- **Fotos das vistas-chave** na altura do jogador (Z ~170), de dia e de noite.
- **Checklist de objeto:**
  - [ ] não atravessa nada (rodas, pés de mesa, canos);
  - [ ] não flutua (rente ao chão ou à parede);
  - [ ] está virado para o lado certo;
  - [ ] tem uma razão para estar ali;
  - [ ] não tapa vidro, porta ou janela sem razão;
  - [ ] não repete visivelmente o vizinho;
  - [ ] não tem texto sem sentido.
- **Crítica às cegas (subagente sem contexto)** com fotos **de perto**, perguntando especificamente por objetos sem sentido, interseções e escala, não só pelo clima.
- **Desempenho:** `BP_PerfDriver` na vista do balcão (High). A referência sem cidade é 14,2 ms; a última medida com a cidade foi 16,7–17,3 ms. Não passe de ~17,5 ms.

---

## 5. Estado atual do projeto (para limpar ou reaproveitar)

### Commits
| Commit | O que tem |
|---|---|
| `0dfac40` | Bairro original (cruzamento, casas A/B/C, trailer, névoa SH2) |
| `5a85f6d` | Caixa de névoa, casa D, pinheiros, luminárias de braço, fios, entulho `CL_` |
| `6f66164` | Main Street densa (prédios do Blender `MS_`, sublevels movidos, igreja, cúpula) |
| `386f0ae` | Polimento da Main Street (esquinas de 4 andares, interiores acesos, marquise, poste) |

O trabalho da 5ª tentativa **não foi commitado:** materiais `MI_MS_*` trocados para texturas da Dekogon, `town_dress.py` (`DR_`), a escola, o diner mobiliado, mais 4 carros e docs. Antes de reverter, decida com o usuário se volta para `386f0ae` (`git checkout -- .` só nos arquivos nossos) ou se limpa por script.

### Subníveis carregados na `L_Library`
- `L_Library_Street` (nosso), com os prefixos:
  - `ST_`: rua, calçadas, meio-fio, chão;
  - `TR_`: cruzamento e semáforos da Elm Street;
  - `PR_`: postes, luminárias, banco, banca, hidrante da porta;
  - `WR_`: fios;
  - `FC_`: fachada da livraria;
  - `MS_`: prédios do Blender;
  - `DR_`: anexos e decalques da 5ª tentativa;
  - `CL_`: entulho aleatório;
  - `CAR_`: carros;
  - `TL_`: pinheiros.
- `L_Town_StripMall`: King Wash em (6500, 5400, yaw 180), lado norte da Elm Street, a leste.
- `L_Town_House_A` (−2700, 5750) e `L_Town_House_B` (−4700, 5750): Elm Street a oeste.
- `L_Town_Church`: (7300, −1800). A igreja tem 11 × 31 m (paredes em X 5517..6584 e Y −3428..−308 na posição antiga (6200, −1800)), com a frente para +Y; o terreno com carvalho e estacionamento tem 67 × 49 m.
- `L_Town_School`: (2112, −7324, yaw −90). O prédio tem 63 × 40 m e 16,5 m de altura; a fachada fica em Y −7166, com 19 m de gramado na frente.
- Fora do mundo (os mapas existem): `L_Town_House_C`, `L_Town_House_D`, `L_Town_Trailer` (`Tools/town_sublevels.py` move e tira).

### Vale manter (o usuário não reclamou ou aprovou antes)
- **Fachada da livraria** (`FC_`, `Tools/town_facade.py`): cornija, pilastras, faixa "LANTERN & LETTERS", toldo e caixa de devolução.
- **Postes de madeira** com luminária de braço (`SM_Town_CobraLight`) e fios. O poste oeste foi tirado da frente da porta (Y −330).
- **Asfalto, calçadas e meio-fio** (`town_street.py`). A faixa amarela do meio-fio está com textura esticada (ver o que dá para melhorar).
- **Cúpula de névoa** (`Tools/town_fog.py`): esfera do avesso, centro (1500, 0, 0), raio 80 m. Ela tem que ficar **dentro** do `SM_Sky_Box` do Stationer (raio 100 m na origem), senão as nuvens e os pássaros pintados nele aparecem no céu. Acabou com a linha no céu.
- **Relógio, noite e porta** (`BP_GameClock`, `BP_ShopDoor`, sustos da porta): intocados.

### Provavelmente apagar
- **Prédios `MS_`** (e os assets `/Game/Library/Meshes/Town/MainStreet/SM_MS_*`, se não forem mais usados).
- **`DR_`** (todo o `town_dress.py`).
- **`CL_`:** refazer à mão, com sentido.
- **`CAR_`:** recolocar à mão, conferindo as rodas.

### Estado de teste na cena
`WalkOutTest_TEMP` (`/Game/Library/Debug/BP_WalkOutTest`) abre a porta, põe 0 clientes, desliga o susto da porta, acelera o relógio e trava às 21:50. Útil para o usuário andar lá fora; **tirar antes de testadores**.

---

## 6. Assets disponíveis (biblioteca da Fab do usuário)

### Instalados no projeto
- **Meridian 1988 (Dekogon):**
  - VOL21 55 Elm Street (casa de madeira de 2 andares; a casa original tem X −901..819, Y −1358..1381, ~12 m de altura, frente para −Y);
  - VOL31 14 Widow Street (trailer);
  - VOL55 King Wash Strip Mall (37 × 47 m com estacionamento);
  - VOL12 Sacred Pines Church;
  - VOL57 Cedar Point School.
  - Cada um tem o mapa `BUILDING_*` e um kit modular: paredes, portas, calhas, placas, iluminação externa, lixeiras, caçambas, carros.
- **Buildings VOL.13** (calçadas) e **VOL.15** (eletrodutos, cabos e caixas `SM_Building_Addons_12*`: usar com muito critério, só em parede lateral ou de serviço).
- **Fences VOL.4, Signage VOL.4** (sem placa de STOP), **Lighting VOL.5, Realistic Materials VOL.6** (cuidado: os decalques de rua são de superfície), **Vehicles**.

### Na biblioteca, não instalados
- **Meridian VOL1 Moose's Dock House** (área do lago, ao sul, no TOWN_PLAN).
- **Buildings VOL.2** (elétrica), **VOL.3** (anexos), **VOL.9** (canos e calhas modulares), **VOL.10** (dutos), **VOL.12** (portas de cidade), **VOL.16** (canteiros). O download pelo MCP ficou preso em "Downloading" (tente pelo Epic Launcher ou de novo pelo editor).
- **Outros da Dekogon na biblioteca** (vistos na listagem): Cemetery VOL.1–4, Bones, Bodybags, 1970 Office, Anemoia Manor, Castle etc. Os de cemitério podem servir para a igreja.

### Para pesquisar (só listar; o usuário decide comprar)
Outros volumes da série **Meridian 1988** que combinem com uma cidadezinha (posto de gasolina, motel, lanchonete, mercearia, delegacia). Assim o estilo fica coeso com o que já existe.

---

## 7. Ferramentas e receitas que funcionam

- **Vigia de scripts (`Tools/ed_watch.py`):** rode uma vez por sessão do editor, digitando `py "C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Tools/ed_watch.py"` no console (caixa "Cmd" embaixo; espere 1 s antes do Enter).
  - Depois, escreva o caminho de um `.py` em `Saved/ed_cmd.txt`; o resultado aparece em `Saved/ed_out.txt`.
  - Para argumentos, use um `.py` intermediário que ajuste `sys.argv`.
  - Um helper bash (`ue.sh`) que escreve o comando e espera o `ed_out.txt` economiza muitos tokens.
- **Fotos (`Tools/town_shot.py` + `Tools/town_shot_set.py`):** move a câmera do viewport e chama `HighResShot` por vista (fila no tick do Slate), gravando em `Saved/TownShots`.
  - Para a noite: Simulate (`StartPIE` com `bSimulate`) e `unreal.SHOT_DELAY = 95` (o relógio do `WalkOutTest` chega às 19:30).
  - Antes: feche a gaveta do Content Browser e desligue a economia de CPU do editor (`ConfigSettingsToolset.SetSectionProperties("Editor", "General", "EditorPerformanceSettings", {"bThrottleCPUWhenNotForeground": false})`).
- **Ver malhas com nome genérico:** monte uma grade temporária **dentro da cúpula** (fora dela só aparece névoa), fotografe e apague.
- **Mapa da Dekogon como subnível:**
  - `EditorAssetLibrary.duplicate_asset` + `save_asset`, numa chamada só (cerca de 10 min; **não** abra o mapa na mesma chamada: derruba o editor);
  - depois `EditorLevelUtils.add_level_to_world_with_transform(world, path, LevelStreamingAlwaysLoaded, transform)`;
  - para mover: `remove_level_from_world` + adicionar de novo.
  - Modelos de script: `Tools/town_houses.py`, `town_church.py`, `town_school.py`, `town_sublevels.py`.
- **Desempenho:** coloque o `BP_PerfDriver` (fora da cena) como ator temporário, rode o PIE e leia as linhas "Frame Time" entre `PERF_BEGIN` e `PERF_END` no log (`Saved/Logs/library_project*.log`). Tire o ator no fim.
- **Salvar:** só `/Game/Library` (`save_packages` filtrando por prefixo). Antes, confira `get_dirty_content_packages()`: usar um MI de pacote numa malha nossa pode marcá-lo como alterado (não salve).

---

## 8. Armadilhas técnicas aprendidas

- **Não rode scripts de cena com o PIE ou o Simulate ligado:** o `get_all_level_actors` volta vazio, os scripts não apagam o que existe e duplicam tudo.
- **Decalques:**
  - `MI_Road_Decals_*` e `MI_Street_Decals_01a` (Realistic Materials) são de **superfície** (para malha) e saem quadrados verdes num `DecalActor`;
  - os `MI_DECAL_*` da Dekogon projetam, mas saem pretos e opacos: use cópia nossa com `Opacity Multi` ~0,4;
  - escorrido na parede: `roll` 0, tamanho (30, 35, 160).
- **Malhas só em `LP/`** (ex.: `SM_DinerTable`, `SM_DinerChair`): os scripts que filtram `/LP/` não as encontram.
- **Meça paredes, não o terreno:** a "torre de 29 m" da igreja era um carvalho; a escola tem 19 m de gramado antes da fachada.
- **Componente de BP numa instância:** `set_editor_property('relative_location')` pode não pegar; use `set_relative_location(...)`.
- **Esfera do avesso:** escala negativa num eixo (ex.: `(-160, 160, 160)`) inverte as faces para dentro.
- **`M_Town_Paint`:** a sujeira por ruído de posição (`DirtAmount` alto) parece camuflagem; use ≤ 0,12 ou material texturizado.
- **Arquivos com BOM** em `Tools/*.py` quebravam o `exec`; o vigia lê com `utf-8-sig`.
- **Fab pelo MCP:** `InstallFabListing` às vezes fica parado em "Downloading" com a barra cheia; a escola (grande) demorou ~40 min.
- **Editor aberto duas vezes** (o `Start-Process` mais o editor que já abria): confira que só há um `UnrealEditor.exe`; o log do segundo vira `library_project_2.log`.

---

## 9. Ideias de direção para propor ao usuário (a escolher no plano)

- **A) Rua residencial com a livraria na esquina:**
  - casas de madeira do 55 Elm em lotes estreitos dos dois lados (variando cor, cerca, carro e caixa de correio);
  - o King Wash como o comércio vizinho, do outro lado do cruzamento;
  - a igreja no fim da rua;
  - a escola atrás das casas, como silhueta.
  - Mais fiel aos assets e muito Silent Hill (SH2 tem muitas ruas assim).
- **B) "Borda do centrinho":** de um lado, a fachada da livraria + King Wash + estruturas comerciais da Dekogon que existirem (pesquisar a série); do outro, casas. A transição comércio → residência faz sentido numa cidade pequena.
- **C) Praça pequena:** a livraria de frente para um largo com a igreja, a escola e o King Wash em volta. Espaço aberto controlado, com névoa e árvores secas; menos opressor, mas coeso.

Em qualquer uma: área caminhável pequena e caprichada, fundo em silhueta na névoa, nada aleatório.

---

## 10. Primeiro passo no chat novo

1. Ler este brief, o `TOWN_PLAN.md` e as fotos de reclamação descritas no §2 (tentativa 5).
2. Entrar no **modo de plano**.
3. Abrir o editor, ligar o vigia (`ed_watch.py`) e desligar a economia de CPU.
4. Fazer o **inventário com medidas** das construções prontas e dos kits modulares (com fotos em grade dentro da cúpula).
5. Propor 2–3 layouts (§9) com mapa visto de cima e o que se vê de cada vista-chave.
6. Perguntar ao usuário: reverter para `386f0ae` ou limpar por script; e qual layout.
7. Só depois da aprovação: limpar `MS_`/`DR_`/`CL_`/`CAR_`, montar grupo por grupo e verificar cada grupo com foto de perto e o checklist do §4.5, antes de mostrar.
