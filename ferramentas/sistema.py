#!/usr/bin/env python3
"""
O que esta mesa tem de próprio do SISTEMA DE JOGO: Mighty Blade, 3ª edição (Guia Básico, cenário de Drakon).

As mesas (Vampiro, Lobisomem, Chamado de Cthulhu, Mighty Blade, D&D) usam o mesmo MOTOR (interface, modo grupo,
voz, trilha, notas, itens, combate, atualização, testes). Tudo o que muda de um jogo para outro fica em poucos arquivos:
  ferramentas/sistema.py      este: nomes, textos, leitura da ficha, climas da trilha, prompts de criação
  ferramentas/sistema.js      ficha no painel, resumo no celular e o desenho dos dados na interface
  ferramentas/sistema.css     cores e fontes da interface
  ferramentas/glossario.js    explicações ao passar o mouse
  ferramentas/rolar.py        os dados do sistema
  ferramentas/criar-ficha.html, personagens/ficha-modelo.md, regras/, modelos/, CLAUDE.md, testes/sistema_teste.py
O resto é igual em todas as mesas (veja sincronizar_motor.py na pasta RPG).
"""
import re

ID = "mightyblade"
NOME = "Mighty Blade"
NOME_COMPLETO = "Mighty Blade (3ª edição)"
MESA = "Mesa de Mighty Blade"
TITULO = "MIGHTY BLADE"                  # topo da interface
REPO = "mightyblade-mesa"                # nome do repositório (User-Agent das consultas ao GitHub)
PORTA = 8768                             # porta da interface (cada sistema tem a sua: dá para abrir duas mesas)

# estado-atual.md: o campo de tempo da cena e como ele aparece no painel
CAMPO_TEMPO = "Dia e hora no jogo"
ROTULO_TEMPO = "Quando"
CAMPOS_CENA = ("Sessão atual", CAMPO_TEMPO, "Local", "Clima e luz", "Voz", "Trilha sonora")

# o que aparece ao lado do nome do personagem nas listas de fichas
CAMPO_DESTAQUE = "Classe"

# um personagem por jogador em cada campanha: outro só depois que o atual sai de jogo de vez
FIM_PERSONAGEM = "morte ou aposentadoria"
MORTE = re.compile(r"^[\s\-*]*Situa[çc][ãa]o\s*:\s*\**\s*(morto|morta|morte|morreu|aposentad[oa]|petrificad[oa] para sempre|"
                   r"perdid[oa] para sempre|devorad[oa])", re.I | re.M)

# o que o jogador marca junto com a ação (caixinhas), escrito para o Mestre
OPCAO_1_SIM = "pode gastar Mana numa Habilidade que ajude, se tiver uma que sirva"
OPCAO_1_NAO = "não gasta Mana"
OPCAO_2_SIM = "se falhar, tenta de novo com outra abordagem (se a situação permitir e o tempo não for curto)"

# senha do modo grupo: duas palavras do clima do jogo + número
PALAVRAS_SENHA = ["espada", "runa", "dragão", "taverna", "selo", "grifo", "masmorra", "elmo", "tocha", "goblin",
                  "escudo", "poção"]

# ilustrações
ESTILO_IMAGEM = ("classic high fantasy RPG illustration, ink and watercolor, brazilian tabletop rpg book art, "
                 "heroic adventurers, warm torchlight, detailed medieval setting, no text, no letters")
GENERO_DESENHO = "ilustração de livro de RPG de fantasia medieval (nanquim e aquarela)"
TOM_IMAGEM = "cor"   # ilustrações na tela: "pb" (preto e branco), "sepia" (gravura antiga) ou "cor" (como vieram)

# microfone (Whisper): termos do jogo para ele acertar a grafia
VOCABULARIO = ("Mighty Blade, Mestre, Drakon, Tebryn, Arkânia, Dagothar, Londérien, Cassiopéia, Força, Agilidade, "
               "Inteligência, Vontade, Pontos de Mana, Pontos de Vida, Bloqueio, Esquiva, Determinação, inapto, "
               "Por um Fio, Aesir, Faen, Fauno, Fira, Juban, Levent, Mahok, Tailox, Rúnico, Xamã, Espadachim, "
               "Runa Arcana, Selo Místico, goblin, ettin, naga.")

# trilha sonora: climas (uma pasta cada em ferramentas/trilha/) e a reserva de quem estiver vazio
CLIMAS = ("calmo", "cidade", "natureza", "misterio", "tensao", "combate", "medo", "sagrado", "ritual", "triste",
          "horror", "taverna", "masmorra", "viagem", "chefe", "vitoria")
RESERVA_TRILHA = {"combate": "tensao", "horror": "medo", "medo": "tensao", "tensao": "misterio",
                  "ritual": "misterio", "sagrado": "calmo", "cidade": "calmo", "natureza": "calmo",
                  "triste": "calmo", "taverna": "cidade", "masmorra": "tensao", "viagem": "natureza",
                  "chefe": "combate", "vitoria": "calmo"}
CLIMA_INICIAL = "natureza"

# criação de personagem conversando com o Mestre
ESTILOS_CRIACAO = {
    "rapido": ("RÁPIDO, por perguntas, como nos RPGs de computador antigos que montam o herói a partir de dilemas "
               "(estilo dos primeiros Elder Scrolls): faça de 7 a 9 perguntas curtas e situacionais, UMA por vez, cada uma "
               "com 3 ou 4 respostas numeradas (e a opção de responder com as próprias palavras). Das respostas, deduza a "
               "Raça, a Classe, as 3 Habilidades iniciais e a Motivação. Em Mighty Blade os Atributos não se rolam: vêm da "
               "Raça e dos bônus da Classe (p. 12-13; tabela em regras/resumo.md). No fim mostre a ficha proposta, explique "
               "em poucas linhas por que cada escolha saiu assim e pergunte se o jogador quer trocar algo antes de salvar."),
    "detalhado": ("DETALHADO, passo a passo (p. 12-16): Raça (Atributos iniciais e Habilidade Automática); Classe (bônus de "
                  "Atributo e Habilidade Automática); 3 Habilidades da Raça, da Classe ou Gerais (só as Básicas, nível 1); "
                  "equipamento com 500 moedas (cap. V); toques finais (60 PV, 60 PM, Defesas, Deslocamento, Carga); nome, "
                  "Motivação e história. Em cada passo, ofereça várias opções com uma frase sobre cada uma, explique as regras "
                  "em palavras simples e deixe o jogador decidir. Um passo por mensagem."),
}
CRIACAO_REGRAS = ("a ficha de herói de Mighty Blade 3ª edição, pelas regras de criação do livro "
                  "(p. 12-16; tabelas de Raças e Classes em regras/resumo.md; regras em regras/livro.txt)")
CRIACAO_CRONICA = "o reino de Drakon (ou outro cenário), a vila ou cidade de partida, a ameaça e o tom"
CRIACAO_LIVRE = "QUALQUER Raça e Classe do livro (e dos suplementos que o Mestre liberar)"

# textos da página (interface.html: %%CHAVE%%)
TEXTOS = {
    "MESA": MESA,
    "TITULO": TITULO,
    "COR_TEMA": "#16120c",
    "FONTES": "https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Alegreya:ital,wght@0,400;0,600;1,400&display=swap",
    "OPC1_DICA": "Se a ação pedir um teste, o Mestre pode usar uma Habilidade sua que custe Mana e ajude nessa tarefa "
                 "(um bônus, um dado a mais). Assim ele não precisa perguntar.",
    "OPC1_ROTULO": "✨ Uso Mana",
    "OPC1_CURTO": "✨ Mana",
    "OPC1_TITULO": "usa Habilidade com Mana se ajudar",
    "OPC1_ICONE": "✨",
    "OPC2_DICA": "Se a ação pedir um teste e você falhar, tenta de novo de outro jeito, se houver tempo e a situação "
                 "permitir (fora de combate). O Mestre diz o preço: tempo, barulho, Mana gasta.",
    "OPC2_ROTULO": "🔁 Insisto",
    "OPC2_CURTO": "🔁 insistir",
    "OPC2_TITULO": "tenta de novo se falhar",
    "OPC2_ICONE": "🔁",
    "OPC2_LONGO": "se falhar",
    "ESCOLHA_LIVRE": "qualquer Raça e Classe",
    "ESCOLHA_LIVRE_LONGA": "qualquer Raça e Classe do Guia Básico (e dos suplementos liberados) vale",
    "ETAPAS_CRIACAO": "raça, classe, habilidades, equipamento, motivação…",
    "EXEMPLO_IDEIA": "Ex.: uma faen bardo que coleciona lendas; um anão guerreiro expulso do clã; um juban patrulheiro caçando o ettin que destruiu sua vila…",
    "ILUSTRA_CLIMA": "no clima das ilustrações de livro de RPG de fantasia",
    "DUVIDA_EXEMPLO": "quando eu sou inapto, como funciona o crítico, quanto dano faz a minha espada",
    "FIM_PERSONAGEM": FIM_PERSONAGEM,
}


# ================================================================ leitura da ficha (personagens/*.md)

def numero(txt):
    m = re.match(r"\s*[+]?\s*(-?\d+)", txt or "")
    return int(m.group(1)) if m else None


def linhas_tabela(bloco):
    linhas = []
    for l in bloco.splitlines():
        l = l.strip()
        if not l.startswith("|"):
            continue
        celulas = [c.strip() for c in l.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or c == "" for c in celulas):
            continue
        linhas.append(celulas)
    return linhas


def separar(md):
    """(topo, {título da seção: corpo}) de uma ficha em Markdown."""
    secoes = {}
    partes = re.split(r"^## +", md, flags=re.M)
    for p in partes[1:]:
        titulo, _, corpo = p.partition("\n")
        secoes[titulo.strip()] = corpo
    return partes[0], secoes


def cabecalho(topo):
    """As linhas "- Chave: valor   - Chave: valor" do topo da ficha, em pares [chave, valor]."""
    cab = []
    for l in topo.splitlines():
        if l.startswith("- "):
            for item in re.split(r"\s{2,}-\s+|\s+-\s+(?=[A-ZÀ-Ú][^:]{0,25}:)", l[2:]):
                k, _, v = item.partition(":")
                if k.strip():
                    cab.append([k.strip(), v.strip()])
    return cab


ATRIBUTOS = ["Força", "Agilidade", "Inteligência", "Vontade"]
CURTOS = {"for": "Força", "força": "Força", "forca": "Força", "agi": "Agilidade", "agilidade": "Agilidade",
          "int": "Inteligência", "inteligência": "Inteligência", "inteligencia": "Inteligência",
          "von": "Vontade", "vontade": "Vontade"}


def ler_atributos(bloco):
    achados = {}
    for l in linhas_tabela(bloco):
        nome = CURTOS.get(l[0].lower().strip("* "))
        if nome and len(l) > 1 and numero(l[1]) is not None:
            achados[nome] = numero(l[1])
    if not achados:
        for k, v in re.findall(r"\b(Força|Agilidade|Inteligência|Vontade)\s*:?\s*(-?\d+)", bloco):
            achados[k] = int(v)
    return [{"nome": n, "valor": achados[n]} for n in ATRIBUTOS if n in achados]


def max_atual(texto, rotulo):
    """"Pontos de Vida máx.: 60   atual: 45" -> {"max": 60, "atual": 45} (atual vazio = igual ao máximo)."""
    m = re.search(rf"{rotulo}[^\n:]*?máx(?:imo|\.)?\s*:?\s*(\d+)(?:[^\n]*?atual\s*:?\s*(-?\d+))?", texto, re.I)
    if not m:
        return None
    mx = int(m.group(1))
    return {"max": mx, "atual": int(m.group(2)) if m.group(2) else mx}


def sim(texto, rotulo):
    m = re.search(rf"{rotulo}\s*:\s*([^\n-]*)", texto, re.I)
    return bool(m) and bool(re.match(r"\s*(sim|s\b|x\b|\[x\]|marcad)", m.group(1), re.I))


def valor_campo(texto, rotulo):
    m = re.search(rf"{rotulo}\s*:\s*([^\n]*?)(?:\s{{2,}}-|\s+-\s+[A-ZÀ-Ú]|$)", texto, re.I | re.M)
    return m.group(1).strip() if m else ""


def ler_tabela(bloco):
    linhas = linhas_tabela(bloco)
    if not linhas:
        return []
    cab = linhas[0]
    return [dict(zip(cab, l)) for l in linhas[1:] if l and l[0]]


def ler_lista(bloco):
    out = []
    for l in bloco.splitlines():
        m = re.match(r"\s*-\s*([^:]+):\s*(.*)$", l)
        if m and m.group(2).strip():
            out.append([m.group(1).strip(), m.group(2).strip()])
    return out


def ler_ficha(md, arquivo=""):
    """Ficha em Markdown -> dados para o painel (sistema.js desenha). Sempre com "nome" e "cabecalho"."""
    topo, secoes = separar(md)

    def secao(prefixo):
        for t, c in secoes.items():
            if t.lower().startswith(prefixo.lower()):
                return c
        return ""

    nome = re.search(r"^#\s*(?:Ficha\s*[—-]\s*)?(.+)$", topo, re.M)
    vit = secao("Vitais")
    xp = re.search(r"Experi[êe]ncia\s*:\s*(\d+)", topo, re.I)
    extras = {}
    for t in ("Equipamento", "História", "Notas"):
        c = secao(t).strip()
        if c:
            extras[t] = c
    return {
        "arquivo": arquivo,
        "nome": nome.group(1).strip() if nome else arquivo.rsplit(".", 1)[0],
        "cabecalho": cabecalho(topo),
        "atributos": ler_atributos(secao("Atributos")),
        "pv": max_atual(vit, "Pontos de Vida"),
        "pm": max_atual(vit, "Pontos de Mana"),
        "por_um_fio": sim(vit, "Por um Fio"),
        "inconsciente": sim(vit, "Inconsciente"),
        "condicoes": valor_campo(vit, "Condições"),
        "bloqueio": numero(valor_campo(vit, "Bloqueio")),
        "esquiva": numero(valor_campo(vit, "Esquiva")),
        "determinacao": numero(valor_campo(vit, "Determinação")),
        "deslocamento": valor_campo(vit, "Deslocamento"),
        "iniciativa": valor_campo(vit, "Iniciativa"),
        "carga": valor_campo(vit, "Carga"),
        "moedas": valor_campo(vit, "Moedas"),
        "xp": int(xp.group(1)) if xp else None,
        "habilidades": ler_tabela(secao("Habilidades")),
        "ataques": ler_tabela(secao("Ataques")),
        "extras": extras,
    }


def estado_ferimento(ficha):
    """Como o herói está, em poucas palavras, para o painel de combate ("" se a ficha não diz)."""
    f = ficha or {}
    pv = f.get("pv")
    if not pv or pv["max"] <= 0:
        return ""
    if f.get("por_um_fio") or pv["atual"] <= 0:
        estado = "Por um Fio"
    elif f.get("inconsciente"):
        estado = "Inconsciente"
    elif pv["atual"] >= pv["max"]:
        estado = "ileso"
    else:
        estado = f"PV {pv['atual']}/{pv['max']}"
    cond = (f.get("condicoes") or "").strip()
    if cond and not re.match(r"(nenhuma|não|nao|-|—)$", cond, re.I):
        estado += f" · {cond}"
    return estado
