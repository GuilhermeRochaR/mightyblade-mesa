#!/usr/bin/env python3
"""
A parte dos testes automáticos que é própria do SISTEMA DE JOGO (Mighty Blade 3ª ed.):
a ficha inventada dos jogadores de teste, as regras dos dados e as rolagens que o Mestre falso faz.
O resto (testes/rodar_testes.py e testes/narrador_falso.py) é igual em todas as mesas.
"""

FICHA = """# Ficha — {nome}

- Jogador: {jogador}            - Campanha: Teste
- Raça: Humano            - Classe: Guerreiro
- Nível: 2              - Experiência: 3
- Motivação: Proteger a vila de Salso
- Idade: 24            - Origem: Tebryn

## Atributos (Raça + bônus da Classe + Habilidades; teste = 2d6 + Atributo)
| Atributo | Valor |
|---|---|
| Força | 5 |
| Agilidade | 4 |
| Inteligência | 3 |
| Vontade | 3 |

## Vitais
- Pontos de Vida máx.: 70   atual: {pv}
- Pontos de Mana máx.: 60   atual: {pm}
- Por um Fio: não   - Inconsciente: não
- Condições: {cond}
- Bloqueio: 15   - Esquiva: 12   - Determinação: 11
- Deslocamento: 7 m   - Iniciativa: +4
- Carga: 42 kg (pesada até 210 kg; máxima 420 kg)
- Moedas: 120

## Habilidades (Automática da Raça, Automática da Classe e as escolhidas)
| Habilidade | Tipo | Dificuldade | Mana | Efeito |
|---|---|---|---|---|
| Adaptabilidade | Suporte · automática da raça | — | — | +1 em Força |
| Mestre de Armas 1 | Suporte · automática da classe | — | — | +3 no dano corporal |
| Grito de Guerra 1 | Ação · p. 105 | — | 10 | +1 em todas as rolagens dos aliados até o fim do combate |

## Ataques (dano já somado: For+N = Força + N)
| Arma | Atributo | Dano | Tipo | FN | Alcance |
|---|---|---|---|---|---|
| Espada Longa | Força | 16 | Corte e Perf (+3 Mestre de Armas) | 4 | corpo-a-corpo |

## Equipamento
- Armadura: Armadura Simples (Defesa +3, FN 4, Pesada)
- Escudo: Escudo Pequeno (Bloqueio +1, FN 2)

## História
Filha de ferreiro, jurou proteger Salso depois do ataque dos goblins.
"""

# como o painel de combate mostra um herói com a ficha "ferida" (ficha(..., ferida=True))
FERIDA_NO_COMBATE = "PV 25/70 · Atordoado"

# rolagem de jogador que o Mestre falso faz no modo grupo (comando depois de "python ")
ROLAGEM_DO_JOGADOR = 'ferramentas/rolar.py teste 4 --dificuldade 10 --jogador "Bia" --motivo "Escalar"'

# rolagens de exemplo: cada uma tem de virar um cartão de dados na interface (sistema.js: lerRolagens)
ROLAGENS_EXEMPLO = [
    ["teste", "4", "--dificuldade", "12", "--nome-atributo", "Força", "--jogador", "Bia", "--motivo", "Escalar"],
    ["teste", "3", "--inapto", "--dificuldade", "10", "--dados-extras", "1"],
    ["teste", "3", "--inapto", "2", "--dificuldade", "10"],
    ["teste", "2", "--motivo", "Sem dificuldade"],
    ["ataque", "5", "--defesa", "11", "--dano", "16", "--motivo", "Espada longa"],
    ["confronto", "4", "3", "--nomes", "Bia", "Ogro", "--motivo", "Queda de braço"],
    ["iniciativa", "4", "--motivo", "Bia"],
    ["rolar", "3d6+2"],
]
# o que a primeira rolagem de exemplo escreve (confere que o rolar.py funciona)
SAIDA_ROLAGEM = "TESTE Força 4"


def ficha(nome, jogador="", ferida=False):
    """ferida=True: 25 de 70 PV, Mana gasta e Atordoado."""
    return FICHA.format(nome=nome, jogador=jogador, pv=25 if ferida else 70, pm=20 if ferida else 60,
                        cond="Atordoado" if ferida else "nenhuma")


def testes_dados(rolar, check, secao):
    """As regras dos dados, com dados combinados (sem sorte)."""
    secao("Dados (regras da p. 22-35)")

    def com_dados(sequencias, f):
        filas = [list(s) for s in sequencias]
        original = rolar.dado
        rolar.dado = lambda lados, n=1: filas.pop(0)
        try:
            return f()
        finally:
            rolar.dado = original

    def res(seq, *a, **k):
        return com_dados(seq, lambda: rolar.teste(*a, **k)[1])

    check(res([[4, 4]], 4, 12) == "SUCESSO", "8 + 4 = 12 contra 12: igual passa (p. 22)")
    check(res([[4, 3]], 4, 12) == "FALHA", "7 + 4 = 11 contra 12: falha")
    check(res([[6, 6]], 0, 18) == "SUCESSO CRÍTICO", "dois 6 = sucesso crítico, mesmo sem alcançar (p. 31)")
    check(res([[1, 1]], 9, 8) == "FALHA CRÍTICA", "todos em 1 = falha crítica, mesmo passando (p. 32)")
    check(res([[6, 6, 1]], 3, 10) == "SUCESSO CRÍTICO", "com 3 dados, dois 6 também é crítico")
    check(res([[6]], 3, 18, inapto=1) == "FALHA", "inapto rola 1 dado: um 6 sozinho não é crítico")
    check(res([[1]], 5, 4, inapto=1) == "FALHA CRÍTICA", "inapto com 1 no único dado: falha crítica")
    t = com_dados([[5]], lambda: rolar.teste(3, 10, extras=1, inapto=1))
    check("Soma: 5 +5 = 10" in t[0] and t[1] == "SUCESSO", "inapto: o +1d6 vira +2 fixo (p. 30)", t[0])
    t = com_dados([[2, 3, 4]], lambda: rolar.teste(3, 12, extras=1))
    check("Dados: [2, 3, 4]" in t[0] and t[1] == "SUCESSO", "apto com +1d6 rola 3 dados")
    t = rolar.teste(5, 8, inapto=2)
    check(t[1] == "FALHA AUTOMÁTICA", "duas causas de inaptidão: falha automática (p. 31)")
    t = com_dados([[3, 3]], lambda: rolar.ataque(5, 11, dano=16))
    check(t[1] == "ACERTOU" and "dano 16" in t[0], "ataque: 6 + 5 = 11 contra Defesa 11 acerta", t[0])
    t = com_dados([[6, 6]], lambda: rolar.ataque(2, 20, dano=12))
    check(t[1] == "ACERTO CRÍTICO" and "24" in t[0], "acerto crítico dobra o dano (p. 31)", t[0])
    t = com_dados([[5, 5], [3, 3]], lambda: rolar.confronto(4, 3, ("Bia", "Ogro")))
    check(t[1] == "Bia", "confronto: 14 contra 9, vence Bia")
    t = com_dados([[3, 3], [4, 3]], lambda: rolar.confronto(4, 3, ("Bia", "Ogro")))
    check(t[1] == "Bia" and "Atributo mais alto" in t[0], "confronto: empate em 10, vence o Atributo mais alto (p. 24)", t[0])
    t = com_dados([[2, 3], [6, 6]], lambda: rolar.confronto(9, 0, ("Bia", "Ogro")))
    check(t[1] == "Ogro", "confronto: só crítico vence crítico (p. 32)")
    t = com_dados([[6, 6], [6, 6]], lambda: rolar.confronto(5, 3, ("Bia", "Ogro")))
    check(t[1] == "Bia", "confronto: dois críticos, vale a soma")
    t = com_dados([[2, 5]], lambda: rolar.iniciativa(4))
    check("INICIATIVA 11" in t[0], "iniciativa: 2d6 + 4", t[0])
    t = com_dados([[1, 2, 3]], lambda: rolar.rolar_livre("3d6+2"))
    check(t[1] == [8], "rolagem livre 3d6+2", t)
    contagem = sum(1 for _ in range(6000) if rolar.dado(6)[0] == 6)
    check(700 < contagem < 1300, f"d6 honesto: ~1/6 de seis em 6000 rolagens ({contagem})")


# "- Situação: ..." que o Mestre escreve na ficha: as primeiras encerram o herói, as outras não
SITUACOES_FIM = ["morto (sessão 3, devorado pelo ettin)", "aposentado (sessão 12, virou rei de Bryne)",
                 "petrificado para sempre pela medusa"]
SITUACOES_VIVO = ["Por um Fio (sessão 4)", "preso nas masmorras de Dagothar", "ferido, na taverna"]


def testes_ficha(sistema, check):
    """A mesa lê da ficha os valores certos (é o que aparece no painel e no combate)."""
    f = sistema.ler_ficha(ficha("Teste Bia", "Bia", ferida=True), "teste-bia.md")
    cab = dict(f["cabecalho"])
    check(f["nome"] == "Teste Bia" and cab.get("Jogador") == "Bia" and cab.get("Classe") == "Guerreiro"
          and cab.get("Raça") == "Humano", "nome, jogador, raça e classe vêm do cabeçalho", cab)
    a = {x["nome"]: x["valor"] for x in f["atributos"]}
    check(a == {"Força": 5, "Agilidade": 4, "Inteligência": 3, "Vontade": 3}, "os 4 Atributos", a)
    check(f["pv"] == {"max": 70, "atual": 25} and f["pm"] == {"max": 60, "atual": 20}, "PV e PM", (f["pv"], f["pm"]))
    check(f["bloqueio"] == 15 and f["esquiva"] == 12 and f["determinacao"] == 11, "as três Defesas",
          (f["bloqueio"], f["esquiva"], f["determinacao"]))
    check(f["xp"] == 3, "a experiência", f["xp"])
    check(any(h.get("Habilidade") == "Mestre de Armas 1" for h in f["habilidades"]), "as Habilidades", f["habilidades"])
    check(any(x.get("Arma") == "Espada Longa" and x.get("Dano") == "16" for x in f["ataques"]), "os ataques", f["ataques"])
    check(sistema.estado_ferimento(f) == FERIDA_NO_COMBATE, "PV e condições vão para o painel de combate",
          sistema.estado_ferimento(f))
    check(sistema.estado_ferimento(sistema.ler_ficha(ficha("Teste"), "t.md")) == "ileso", "com PV cheio: ileso")


def conferir_ficha_criada(f):
    """Uma ficha sorteada no criar-ficha.html: devolve a lista do que está fora das regras de criação (p. 12-16)."""
    p = []
    a = {x["nome"]: x["valor"] for x in f["atributos"]}
    if len(a) != 4 or any(not 1 <= v <= 7 for v in a.values()):
        p.append(f"atributos {a}")
        return p
    if f["pv"] != {"max": 60, "atual": 60} or f["pm"] != {"max": 60, "atual": 60}:
        p.append(f"PV/PM {f['pv']} {f['pm']} (60 no nível 1)")
    if f["esquiva"] is None or f["esquiva"] < 5 + a["Agilidade"]:
        p.append(f"Esquiva {f['esquiva']} < 5 + Agilidade")
    if f["bloqueio"] is None or f["bloqueio"] < 5 + a["Força"]:
        p.append(f"Bloqueio {f['bloqueio']} < 5 + Força")
    if f["determinacao"] != 8 + max(a["Vontade"], a["Inteligência"]):
        p.append(f"Determinação {f['determinacao']} ≠ 8 + Vontade/Inteligência")
    if len(f["habilidades"]) != 5:
        p.append(f"{len(f['habilidades'])} Habilidades (2 automáticas + 3)")
    if not f["ataques"]:
        p.append("sem ataque")
    moedas = int((f.get("moedas") or "0").split()[0])
    if moedas < 0:
        p.append(f"moedas negativas {moedas}")
    cab = dict(f["cabecalho"])
    if not cab.get("Raça") or not cab.get("Classe"):
        p.append("sem raça ou classe")
    return p
