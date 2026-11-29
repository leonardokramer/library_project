# Relatório da noite de 2026-11-29 (cidade em volta da livraria)

Fotos (abra no Explorer): `Saved/TownPlans/noite_2026-11-29/`
- `folha_dia.jpg` (9 vistas de dia, no Simulate = visual real do jogo), `folha_noite.jpg` (4 vistas às 21:00)
- `planta.png` (planta desenhada pelas medidas reais dos objetos; norte para cima, números em metros)
- `dia/` e `noite/` têm as fotos grandes (1600 × 900).

## O que mudou
1. **Plano macro do jogo completo:** [docs/TOWN_MACRO.md](../TOWN_MACRO.md). Diz quais interiores existem de verdade nos seus pacotes e onde ficam, os anéis de fuga, os esconderijos, os lugares de puzzle e os limites (tamanho, escala, desempenho).
2. **Quadra refeita do zero, só com prédios prontos e inteiros, todos baixos (2 a 5 andares):**
   - Oeste: 02_B (esquina da Elm), beco de serviço, **livraria**, 05_A encostado na livraria, terreno baldio, 01_A (esquina da Church St).
   - Leste: King Wash com estacionamento, 05_B em frente à porta, estacionamento aberto com a igreja atrás, 05_C (esquina).
   - Saíram os prédios de 8 a 10 andares e as caixas do diner, que atravessavam o King Wash.
   - A igreja foi 12 m para trás (atravessava o prédio do leste). Entraram as casas C e D na Elm a leste e o trailer na ponta sul.
   - Pinheiros na névoa fecham as pontas da rua.
3. **Validador** (`Tools/town_validate.py`), rodado depois de cada mudança. Estado final:
   - **0 prédios se cruzando** (eram 274 no começo da noite);
   - **0 objetos dentro de prédios** (barreiras, mato e árvores foram empurrados para fora ou tirados);
   - os 11 "flutuando" que ele lista são lanternas e plaquinhas presas na parede (esperado).
4. **Livraria por fora** (mesmo tamanho e mesmas janelas; só material): a frente virou **tijolo pintado creme**, as laterais **tijolo aparente**. Cornija, pilastras, toldo verde e letreiro continuam.
5. **Chão:** asfalto, estacionamento e beco com asfalto cinza de grão fino (antes parecia lama clara); calçadas um pouco mais escuras.
6. **Variedade:** cada prédio da família 05 tem tijolo, azulejo da base e esquadria próprios. As vitrines da frente do outro lado da rua têm luz fraca.
7. **Névoa:** conferida no Simulate. De dia é cinza fria (como no SH2); à noite, a cinza-ardósia que você já aprovou. Não mexi nela: a cena parada do editor mostrava bege só porque não aplica a névoa do jogo.
8. **Disco:** de 58 para **153 GB livres**.
   - Saíram 94,8 GB de partes de pacotes que nada usa: City Sample, Signage, Vehicles e Double Triangle inteiros, e da Meridian só o que as casas, a igreja, a escola, o King Wash e o trailer não usam. Saíram também 3,9 GB de restos de download da Fab.
   - Tudo reinstalável pela Fab. A cena reabriu sem nenhum asset faltando.

## Avaliação de um crítico independente (agente sem contexto, olhando só as fotos)
- Antes: **4/10**. Depois: **5,5/10**.
- Ele elogia a névoa com profundidade, as poças de luz quente contra a névoa fria, a fachada da livraria e a igreja com janelas acesas.
- Ainda aponta:
  1. Sombras duras do sol no fim da tarde. É a luz do relógio, que você aprovou na Fase 0: não mexi.
  2. Rua sem vida: sem carros estacionados, lixo ou poças. Os carros da Vehicles não estavam em uso e saíram na limpeza; os da Meridian (no King Wash) podem ser reaproveitados.
  3. Prédios de trás em sombra parecem caixas escuras.
  4. As persianas brancas da vitrine da livraria parecem provisórias de fora. São do interior; abrir mexeria no interior, então não toquei.

## Para você decidir
- Se o **tijolo pintado** da livraria agrada, ou se prefere outra cor (é só um número no `MI_Town_LibBrick`).
- Se pode **subir as persianas** da vitrine (mostra as estantes para a rua e a rua para dentro).
- Se quer apagar o **cache compartilhado do Unreal** (68 GB em `%LOCALAPPDATA%\UnrealEngine\Common`): ele se refaz sozinho, mas a primeira abertura depois recompila tudo, o que pode levar mais de uma hora.
- **Nada foi commitado** (regra do projeto).

## Pendências que ficaram
- `WalkOutTest_TEMP` continua na cena (abre a porta no Simulate/PIE; tirar antes de testadores).
- 44 atores vazios (sem malha) no `L_Town_Church`. Já estavam assim antes da limpeza; dá para apagar.
- Se rodar de novo `Tools/town_street.py`, troque também as calçadas pelas cópias `MI_Town_Sidewalk_a/_c`. Se rodar `Tools/demo_place.py`, rode `Tools/town_variety.py` depois.
