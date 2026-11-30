# Fim da demo: "Make a Wish" e a porta aberta

Status (2026-11-30): **montado e testado no PIE por partes; falta o teste do usuário jogando de verdade.** Plano aprovado.

## Testado no PIE (2026-11-30, com `bForceNight` e atalhos do `Tools/pie_ending.py`)
- Estágio 1 à noite: "Make a Wish" aparece no catálogo entre "Lost Souls" e "Mars", **linha vermelha**, sinopse com o
  nome em quadradinhos; o primeiro cliente da noite pediu "Mars" (vizinho). Relógio segurou em 21:45.
- Clique (seleção) → estágio 2 e pedido do mezanino ("Escapee"); o susto A armou com o jogador no mezanino e pôs o livro na mesa.
- Livro pego → estágio 4; sem clientes, o Estranho entrou pela porta, foi ao balcão, pediu só "Make a Wish".
- Livro no balcão → ele pegou e saiu de costas, de frente para o jogador (~12 cm/s); "Please Leave the Door Open" virou
  a **posição 0** da lista, um livro de Biography na estante virou o livro "Door".
- Confronto (chamado direto, `StartConfront`): empurrão, jogador no chão olhando a porta, porta abre a 100° com
  estrondo, Estranho voa aos trancos para fora (9 m em 2,4 s), porta bate, abre devagar até 95°, jogador levanta
  (`KnockPhase` 0), `ScareDoor_Calcada.bDoorBusy` ligado.
- **Não testado:** o gatilho real do confronto (o `HeldBooks` não é editável pelo Python; condição: livro "Door" na
  mão e < 230 cm do Estranho), o título do Last Borrower na mão, e o ciclo inteiro jogado com teclado.
- **Para testar de novo:** `DemoEnding.bForceNight` (instância) liga a noite do evento em qualquer dia; `Stage` e
  `WalkT` são editáveis na instância. Comandos de teste em `Tools/pie_ending.py` (rodar pelo vigia durante o PIE).

## Depois do primeiro teste do usuário (2026-11-30)
- O pedido vizinho tinha caído num cliente de **devolução** (o pedido nasce no `BeginPlay`, antes do `OnSpawned`
  decidir se é devolução). Agora `BP_Customer.OnSpawned` pergunta `DemoEnding.IsForcedFor(self)`: quem recebeu o pedido
  forçado é sempre empréstimo (a devolução da persona fica para outra visita).
- Sinopse do "Make a Wish" reescrita (`Tools/ending_books.py`).

## Segunda rodada (2026-11-30, pedidos do teste do usuário; conferido no PIE)
- **Pedido fixo em "Mars"** (`PickMars`; vizinho no alfabeto e no mezanino, Sci-Fi). Sem cópias de Mars, volta ao vizinho calculado.
- **Busca do sistema** (`WBP_ScreenBooks.Refresh` + `Tier` + `AddRow`): primeiro os títulos que **começam** com o texto, depois os que contêm, por último os que batem só no autor. Com "ma": Make a Wish, Mars, Matsulki…
- **Susto A** (mesa): `SeenLimit` 99999 no CDO do `BP_Scare_A` (estava 0 e ele reagia na hora em que era visto, de longe), `StareLimit` e `PointMax` 99999 na instância, e o Diretor zera o `OutT` do A a cada quadro nos estágios 2–3 (`KeepA`), então ele não some ao desviar o olhar. O monstro espera parado (clientes içados) até o jogador chegar a < 3 m olhando; recua, aponta e **some quando o jogador pega o livro** (`APhase8`).
- **Sistema:** "Please Leave the Door Open" também em vermelho; "Make a Wish" sai da lista quando é entregue. Modal do pedido mais largo (`PaperText.MinDesiredWidth` 620).
- **Títulos no escuro:** `M_BookStrange` ganhou `TitleGlow` (emissivo só no título): Wish 1,2, Door 0,4. A lombada do Door é vermelha (`CoverTint`) para achar na estante.
- **Livro "Door":** só é sorteado num livro que tem ≥ 4 exemplares do mesmo título a < 90 cm (fica no trecho do próprio gênero; os "perdidos" de outro gênero ficam fora).
- **Estranho segura o livro como os outros:** o andar de costas toca como montagem no `DefaultSlot` do `MH_ABP_Customer`, e a pose de segurar livros continua por cima.
- **Saída:** 2 min de caminhada até X 1010; 2,5 s antes de chegar, a porta abre (`OpenTo` 95, 2,5) e liga a barreira invisível `DemoEnding_DoorBlock` (BlockingVolume na soleira, X 1075); ele sai acelerando (2,5 s até X 1500, animação até 8×), a porta fecha quando ele passa de X 1240, a barreira desliga 1,8 s depois e o Diretor vai para o estágio 9 (falhou; tratar depois).
- **Mais uncanny:** sorriso torto (lado direito a 62 %), olhos arregalados e levemente para cima, rosto mais extrapolado (k 0,6) e corpo mais alto e magro (`Tools/mh_stranger.py`; remontar com `mh_build_all.ps1 -Names Stranger` e depois `Tools/ending_setup.py`, que religa o `ABP_StrangerFace`).

## Terceira rodada (2026-11-30, conferido no PIE)
- **Estranho só pega o livro depois do E:** `P5` espera o `State` 3 do cliente (o jogador apertou E e viu o pedido) e o livro no balcão, conta 2,5 s (`TakeT`) e então pega. Se o livro chega depois, pega depois.
- **Corpo sempre de costas para a porta** (yaw 180 fixo); a cabeça segue o jogador até ±85° (`LookStep`: `FloatAlpha` 1 e `R_neck`/`R_head` aditivos do `MH_ABP_Customer`, 40 %/60 %, suavizado).
- **Livro no peito:** 2 s depois de pegar, o livro é empurrado 7 cm para a frente (`BookPush`).
- **Saída:** ele para em X 900 (a folha da porta não o atravessa), a porta abre rápido, ele sai aos trancos (12 passos/s, sacudindo) até X 1500 em 0,9 s, a porta **bate** (`Slam`, som `S_DoorSlam`) quando ele passa de X 1240; barreira na soleira enquanto isso.
- **Livro "Door":** agora numa fileira do meio (100–165 cm do piso, térreo ou mezanino), **deitado**, capa para cima, com os ~26 cm da fileira liberados (os livros vizinhos somem para Z −6000), sem nada em cima.
- **Erro ao parar o PIE** (`FixOneBook` com malha destruída): `BP_CustomerMH.FixBooks` agora só roda com a malha válida.

## PRÓXIMA SESSÃO: ajustes pedidos pelo usuário (2026-11-30, não feitos, limite de uso)
1. **Luzes não piscaram no susto da mesa:** o Diretor arma o A pelo `ScareManager.ArmIt` (fora do sorteio), e a zona escura do mezanino não ligou: o monstro ficou parado com a luz acesa. Descobrir quem liga a `DarkZone` nos outros sustos (o `Pick`/`ArmIt` do Manager, o `bUseZone` do B, o `OnSpawned`) e ligar o mesmo no A. Fluxo em que apareceu: o jogador atendeu o Mars antes de ver o livro; o pedido do mezanino seguinte já força a subida.
2. **Empurrão na escada:** o `P6` dispara com o jogador a < 230 cm **2D** do Estranho, mesmo na escada acima dele; ele "corre" até o jogador (lerp `PushA`→`PushB`) e a queda na escada atravessou a parede. Exigir jogador no térreo (`|dz|` < 60), < ~150 cm e de frente; limitar o avanço do empurrão.
3. **Pernas cruzando na caminhada de costas:** a animação é `MH_MF_*` num corpo masculino largo. Abrir as coxas pelos aditivos do `MH_ABP_Customer` (`R_thL`/`R_thR`, com `FloatAlpha` 1, como já é feito na cabeça no `LookStep`).

4. **Capacho da entrada** (`Props/Entrance`, feito por `Tools/interior_props.py`): textura de nuvem marrom borrada, fica feio. Trocar por um material de capacho de fibra/borracha com borda (pacote ou textura própria), com foto antes/depois.

## Valores (instância/CDO do `BP_DemoEnding`)
`StartDay` 7, `NightMin` 1140 (19:00), `HoldAt` 1305 (21:45), `WalkDur` 120 s (caminhada de costas do balcão até
X 1010), distância do confronto 230 cm, tempos do confronto em `SeqA`/`SeqB` (empurrão 0,35 s, estrondo 1,0 s, voo
até 3,4 s, porta reabre em 6,5 s, levanta em 9,0 s). O Estranho espera parado dentro da porta se o jogador não vier
(o caso de falha fica para depois).

## Ideia em uma linha
Um livro que não existia aparece no sistema, o monstro aponta para ele no mezanino, um cliente "errado" vem buscá-lo e
sai andando de costas; o jogador precisa levar a ele um segundo livro ("Please Leave the Door Open"); o cliente o
derruba, a porta explode, tudo sai voando por ela, a porta bate e depois se abre sozinha: o caminho para a rua.

## Decisões do usuário (2026-11-30)
- Começa no **dia 7**.
- O livro aparecer no sistema, o cliente do pedido vizinho e todo o gatilho do susto acontecem **só à noite** (a partir de
  19:00). **O dia não vira enquanto o evento não se resolve** (o relógio segura em 21:45).
- O rosto do Estranho é montado por Claude.
- Depois do final da porta: **relógio travado e porta aberta**, o jogador pode sair. O término será aperfeiçoado depois.
- Se o jogador não completar o puzzle: tratar depois (por enquanto o Estranho para dentro da porta e espera).

## Peças
| Peça | Onde | O que é |
|---|---|---|
| `BP_DemoEnding` | `/Game/Library/Blueprints/Story`, ator `DemoEnding` em `Gameplay/Story` | Diretor: máquina de estados `Stage` 0–8. |
| `SM_Book_Wish` / `SM_Book_Door` | `/Game/Library/Meshes/Books` | Cópias da `SM_Book_06` com `MI_BookWish` / `MI_BookDoor`. |
| `M_BookStrange` | `/Game/Library/Materials` | Agora com parâmetros `TitleTex` (textura do título) e `CoverTint` (cor da capa). Os 3 livros estranhos usam ele. |
| `T_BookWish_Title`, `T_BookDoor_Title` | `/Game/Library/Materials` | PNGs gerados por `Tools/book_title_png.ps1` (saída em `Tools/covers/`). |
| Linhas `SM_Book_Wish` e `SM_Book_Door` na `DT_Books` | `Tools/ending_books.py` (idempotente) | Wish: *The Observer*, gênero *Unknown*, sinopse com o nome em glifos sem fonte. Door: *Unknown*; o gênero real é sorteado em jogo. |
| `MHC_Stranger` / `BP_MH_Stranger` | `Customers/` (fora do git) | Base do Otávio (já vestido) com rosto Victor extrapolado para longe do Mateo (`Tools/mh_stranger.py`, k 0,35), alto e magro. |
| `ABP_StrangerFace` | `/Game/Library/Characters/Metahumans` | Cópia do `ABP_MonsterFace` com sorriso largo de boca fechada, olhos arregalados e sobrancelha erguida (sem bochecha: sorriso que não chega aos olhos). |

## Título torto do Last Borrower (corrigido em 2026-11-30)
O `M_BookStrange` calculava a posição local a partir da posição no mundo (`WorldPosition` → `TransformPosition` World→Local).
Na mão, o livro é desenhado como primitiva de primeira pessoa (projeção própria), e essa conversão saía distorcida.
Agora a UV do título vem da `PreSkinnedPosition` (posição do vértice, sem nenhuma transformação) passada por um
`VertexInterpolator`. Parado na mesa continua igual (foto conferida). **Falta conferir na mão no PIE.**

## Sequência (estágios do `BP_DemoEnding`)
0. Espera: dia < 7 ou antes das 19:00. "Make a Wish" e "Door" ficam fora do catálogo e dos pedidos.
1. Noite do dia 7: "Make a Wish" entra na lista **em vermelho**; o próximo cliente de empréstimo pede um título vizinho
   no alfabeto. O relógio segura em 21:45.
2. O jogador seleciona o livro no sistema → o susto A (mesa de leitura) é o próximo com certeza: o `ScareManager` deixa
   de sortear e o Diretor arma o A quando o jogador está no mezanino e o A está pronto. O próximo cliente pede um livro
   de uma estante do mezanino.
3. O A aparece, lê, recua e aponta; o livro da mesa (`ScareA_Livro`, agora com a malha `SM_Book_Wish`) aparece.
4. O jogador pega o livro → param de nascer clientes; quando a fila esvazia, entra o Estranho.
5. O Estranho pede só "Make a Wish" (nome e documento em glifos quebrados). Ao ver o livro no balcão, pega na hora.
6. Ele anda de costas até a porta (~2 min, câmera lenta, encarando o jogador). Ao mesmo tempo "Please Leave the Door Open"
   aparece **no topo** da lista, e um livro de um gênero sorteado na estante vira o livro "Door" (troca de malha).
7. O jogador chega perto dele com o "Door" na mão: empurrão, o jogador cai olhando para a porta (câmera presa), a porta
   abre com estrondo, o Estranho e os livros saem voando aos trancos pela porta, a porta bate, abre devagar e fica aberta;
   o jogador levanta.
8. Fim: relógio travado, porta aberta, o susto da porta desligado (`bDoorBusy`), o jogador pode sair.

## Ganchos nos Blueprints existentes
- `BP_LibrarySystem.BuildCatalog`: pula títulos que o Diretor esconde (`IsHidden`).
- `BP_LibrarySystem.SortOrder`: o título fixo do Diretor (`PinTitle`) vai para o topo (A→Z e Z→A).
- `BP_LibrarySystem.GenreOf`: gênero sorteado do livro "Door" (`GenreOverride`).
- `BP_Customer.BuildRequest`: pedido forçado do Diretor (`TakeForced`) e exclusão dos livros especiais (`IsSpecial`).
- `WBP_Row.Setup`: rótulo vermelho (`IsRed`).
- O clique é lido pelo Diretor na variável `SelTitle` do `WBP_ScreenBooks` (sem gancho).
