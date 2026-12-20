#!/usr/bin/env python3
"""
Rolador de dados para Mighty Blade, 3ª edição (Guia Básico; páginas = páginas do PDF / livro.txt).

Regras implementadas:
  - teste: rola Nd6 (apto = 2d6; inapto = 1d6) + Atributo + bônus fixos, contra uma dificuldade; igual ou maior
    passa (p. 22-23). Dificuldades: 8 Fácil, 10 Moderado, 12 Desafiador, 14 Difícil, 16 Muito difícil, 18 Lendário;
    7 ou menos é sucesso automático (não se rola)
  - dados extras (+1d6 de Habilidades) somam ao teste; num teste inapto, cada +1d6 vira +2 fixo (p. 30-31)
  - duas causas de inaptidão juntas = falha automática (p. 31)
  - sucesso crítico (decisivo): dois ou mais 6 na rolagem (impossível com 1 dado); falha crítica: todos os dados
    em 1 (p. 31-32). Ataque crítico causa o dobro do dano
  - confronto: os dois lados rolam e somam o Atributo; maior vence; empate vence o Atributo mais alto, depois 1d6;
    só um crítico vence outro crítico (p. 24, 32)
  - ataque: teste contra a Defesa do alvo (Bloqueio ou Esquiva); o dano é fixo (For+N da arma, p. 157-160) e dobra
    no crítico (p. 31, 35)
  - iniciativa: 2d6 + Agilidade ou Inteligência (o maior) (p. 34)

Uso:
  python ferramentas/rolar.py teste ATRIBUTO [--dificuldade N] [--bonus N] [--dados-extras N] [--inapto [N]]
                                             [--nome-atributo Força] [--motivo "texto"]
  python ferramentas/rolar.py ataque ATRIBUTO --defesa N [--dano N] [--bonus N] [--dados-extras N] [--inapto [N]]
  python ferramentas/rolar.py confronto ATR_A ATR_B [--nomes "Ana" "Goblin"] [--bonus-a N] [--bonus-b N]
                                                    [--extras-a N] [--extras-b N] [--inapto-a] [--inapto-b]
  python ferramentas/rolar.py iniciativa VALOR [--motivo "Nome"]      (VALOR = Agilidade ou Inteligência, o maior)
  python ferramentas/rolar.py rolar EXPR [--vezes N] [--motivo "texto"]          (EXPR: "1d6", "3d6+2")
  (todos aceitam --para "Nome": no modo grupo, só esse jogador vê a rolagem)
  (todos aceitam --jogador "Nome": a rolagem é do herói desse jogador, e na interface é ele quem toca no botão
   para rolar; sem --jogador, é rolagem de PdM e os dados rolam sozinhos)

Exemplos:
  python ferramentas/rolar.py teste 4 --dificuldade 12 --nome-atributo Força --jogador "Kael" --motivo "Escalar a muralha"
  python ferramentas/rolar.py ataque 4 --defesa 9 --dano 12 --jogador "Kael" --motivo "Espada longa no goblin"
  python ferramentas/rolar.py confronto 3 4 --nomes "Kael" "Ogro" --motivo "Queda de braço"
  python ferramentas/rolar.py teste 3 --inapto --dificuldade 10 --motivo "Abrir a fechadura sem kit"
"""
import argparse
import datetime
import os
import pathlib
import re
import secrets
import sys

RAIZ = pathlib.Path(os.environ.get("MESA_DADOS") or pathlib.Path(__file__).resolve().parent.parent)   # dados da mesa (MESA_DADOS: perfil do menu)
LOG = RAIZ / "campanha" / "rolagens.log"

_rng = secrets.SystemRandom()

NIVEIS = [(18, "Lendário"), (16, "Muito difícil"), (14, "Difícil"), (12, "Desafiador"), (10, "Moderado"),
          (8, "Fácil"), (0, "Corriqueiro")]


def dado(lados, n=1):
    """n dados de `lados` faces (1..lados)."""
    return [_rng.randint(1, lados) for _ in range(n)]


def registrar(linha):
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        carimbo = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"[{carimbo}] {linha}\n")
    except OSError:
        pass  # o log é conveniência; a rolagem continua valendo


def erro(msg):
    print(f"Erro: {msg}", file=sys.stderr)
    raise SystemExit(2)


def nome_dificuldade(d):
    for limite, nome in NIVEIS:
        if d >= limite:
            return nome
    return "Corriqueiro"


def sinal(n):
    return f"+{n}" if n >= 0 else str(n)


def montar(atributo, bonus=0, extras=0, inapto=0):
    """Quantos dados e quanto de fixo: (n_dados, fixo, avisos). inapto: 0, 1 ou 2+ (2+ = falha automática)."""
    avisos = []
    if inapto >= 2:
        return 0, atributo + bonus, ["duas causas de inaptidão: falha automática (p. 31)"]
    if inapto:
        n = 1
        fixo = atributo + bonus + 2 * extras
        if extras:
            avisos.append(f"inapto: os +{extras}d6 viram +{2 * extras} fixos (p. 30)")
    else:
        n = 2 + extras
        fixo = atributo + bonus
    return n, fixo, avisos


def critico(dados):
    """'sucesso' (dois ou mais 6), 'falha' (todos 1) ou ''."""
    if len(dados) >= 2 and sum(1 for d in dados if d == 6) >= 2:
        return "sucesso"
    if dados and all(d == 1 for d in dados):
        return "falha"
    return ""


def linhas_dados(dados, fixo):
    total = sum(dados) + fixo
    return [f"Dados: {dados}", f"Soma: {sum(dados)} {sinal(fixo)} = {total}"], total


def cabecalho(tipo, atributo, n, nome_attr, extra="", motivo=""):
    attr = f"{nome_attr} {atributo}" if nome_attr else f"Atributo {atributo}"
    dados = "falha automática" if n == 0 else f"{n}d6" + (" (inapto)" if n == 1 else "")
    cab = f"{tipo} {attr} · {dados}{(' · ' + extra) if extra else ''}"
    return cab + (f" — {motivo}" if motivo else "")


# ---------------------------------------------------------------- teste

def teste(atributo, dificuldade=None, bonus=0, extras=0, inapto=0, nome_attr="", motivo=""):
    n, fixo, avisos = montar(atributo, bonus, extras, inapto)
    extra = f"dificuldade {dificuldade} ({nome_dificuldade(dificuldade)})" if dificuldade is not None else ""
    linhas = [cabecalho("TESTE", atributo, n, nome_attr, extra, motivo)]
    linhas += [f"Aviso: {a}" for a in avisos]
    if n == 0:
        linhas.append("=> FALHA AUTOMÁTICA (duas causas de inaptidão)")
        return "\n".join(linhas), "FALHA AUTOMÁTICA"
    d = dado(6, n)
    ld, total = linhas_dados(d, fixo)
    linhas += ld
    crit = critico(d)
    if dificuldade is None:
        res = "SUCESSO CRÍTICO" if crit == "sucesso" else "FALHA CRÍTICA" if crit == "falha" else f"TOTAL {total}"
        linhas.append(f"=> {res}" + (f" (total {total})" if crit else ""))
        return "\n".join(linhas), res
    if crit == "falha":
        res = "FALHA CRÍTICA"
        linhas.append(f"=> FALHA CRÍTICA (todos os dados em 1: falha desastrosa, p. 32)")
    elif crit == "sucesso":
        res = "SUCESSO CRÍTICO"
        linhas.append(f"=> SUCESSO CRÍTICO (dois 6: resultado impressionante, p. 31; total {total})")
    elif total >= dificuldade:
        res = "SUCESSO"
        linhas.append(f"=> SUCESSO ({total} contra {dificuldade})")
    else:
        res = "FALHA"
        linhas.append(f"=> FALHA ({total} contra {dificuldade}, faltou {dificuldade - total})")
    return "\n".join(linhas), res


# ---------------------------------------------------------------- ataque

def ataque(atributo, defesa, dano=None, bonus=0, extras=0, inapto=0, nome_attr="", motivo=""):
    n, fixo, avisos = montar(atributo, bonus, extras, inapto)
    extra = f"contra Defesa {defesa}" + (f" · dano {dano}" if dano is not None else "")
    linhas = [cabecalho("ATAQUE", atributo, n, nome_attr, extra, motivo)]
    linhas += [f"Aviso: {a}" for a in avisos]
    if n == 0:
        linhas.append("=> ERROU (falha automática: duas causas de inaptidão)")
        return "\n".join(linhas), "ERROU"
    d = dado(6, n)
    ld, total = linhas_dados(d, fixo)
    linhas += ld
    crit = critico(d)
    if crit == "falha":
        res = "FALHA CRÍTICA"
        linhas.append("=> FALHA CRÍTICA (errou feio: a arma voa, tropeça ou acerta um aliado, p. 32)")
    elif crit == "sucesso":
        res = "ACERTO CRÍTICO"
        txt = f"dano {dano} × 2 = {dano * 2}" if dano is not None else "dano dobrado"
        linhas.append(f"=> ACERTO CRÍTICO ({txt}, p. 31)")
    elif total >= defesa:
        res = "ACERTOU"
        linhas.append(f"=> ACERTOU ({total} contra Defesa {defesa}" + (f"; dano {dano})" if dano is not None else ")"))
    else:
        res = "ERROU"
        linhas.append(f"=> ERROU ({total} contra Defesa {defesa})")
    return "\n".join(linhas), res


# ---------------------------------------------------------------- confronto

def confronto(a, b, nomes=("A", "B"), bonus=(0, 0), extras=(0, 0), inapto=(0, 0), motivo=""):
    na, fa, av_a = montar(a, bonus[0], extras[0], inapto[0])
    nb, fb, av_b = montar(b, bonus[1], extras[1], inapto[1])
    linhas = [f"CONFRONTO {nomes[0]} {a} contra {nomes[1]} {b}" + (f" — {motivo}" if motivo else "")]
    linhas += [f"Aviso: {nomes[0]}: {x}" for x in av_a] + [f"Aviso: {nomes[1]}: {x}" for x in av_b]
    da = dado(6, na) if na else []
    db = dado(6, nb) if nb else []
    ta, tb = sum(da) + fa, sum(db) + fb
    linhas.append(f"{nomes[0]}: {da} {sinal(fa)} = {ta}" + ("" if na else " (falha automática)"))
    linhas.append(f"{nomes[1]}: {db} {sinal(fb)} = {tb}" + ("" if nb else " (falha automática)"))
    ca, cb = critico(da), critico(db)
    if na == 0 and nb == 0:
        venc, porque = None, "os dois falham automaticamente"
    elif na == 0:
        venc, porque = 1, f"{nomes[0]} falha automaticamente"
    elif nb == 0:
        venc, porque = 0, f"{nomes[1]} falha automaticamente"
    elif ca == "falha" and cb != "falha":
        venc, porque = 1, f"falha crítica de {nomes[0]}"
    elif cb == "falha" and ca != "falha":
        venc, porque = 0, f"falha crítica de {nomes[1]}"
    elif ca == "sucesso" and cb != "sucesso":
        venc, porque = 0, f"crítico de {nomes[0]} (só outro crítico venceria)"
    elif cb == "sucesso" and ca != "sucesso":
        venc, porque = 1, f"crítico de {nomes[1]} (só outro crítico venceria)"
    elif ta != tb:
        venc, porque = (0 if ta > tb else 1), f"{max(ta, tb)} contra {min(ta, tb)}"
    elif a != b:
        venc, porque = (0 if a > b else 1), f"empate em {ta}: vence o Atributo mais alto"
    else:
        while True:
            x, y = dado(6)[0], dado(6)[0]
            if x != y:
                break
        linhas.append(f"Desempate: {nomes[0]} [{x}] · {nomes[1]} [{y}]")
        venc, porque = (0 if x > y else 1), "empate total: desempate com 1d6"
    if venc is None:
        linhas.append(f"=> NINGUÉM VENCE ({porque})")
        return "\n".join(linhas), "NINGUÉM"
    linhas.append(f"=> VENCE {nomes[venc]} ({porque})")
    return "\n".join(linhas), nomes[venc]


# ---------------------------------------------------------------- iniciativa e rolagem livre

def iniciativa(valor, motivo=""):
    d = dado(6, 2)
    total = sum(d) + valor
    linhas = [f"INICIATIVA {sinal(valor)}" + (f" — {motivo}" if motivo else ""),
              f"Dados: {d}", f"Soma: {sum(d)} {sinal(valor)} = {total}", f"=> INICIATIVA {total}"]
    return "\n".join(linhas), total


def termos(expr):
    e = expr.replace(" ", "").lower()
    if not re.fullmatch(r"[+-]?(\d*d\d+|\d+)([+-](\d*d\d+|\d+))*", e):
        erro(f"expressão de dados inválida: {expr!r} (use algo como 2d6+3)")
    out = []
    for s, t in re.findall(r"([+-]?)(\d*d\d+|\d+)", e):
        neg = s == "-"
        if "d" in t:
            q, l = t.split("d")
            q = int(q or 1)
            if not 1 <= q <= 100 or int(l) < 2:
                erro(f"dados demais ou dado inválido: {t}")
            out.append(("d", q, int(l), neg))
        else:
            out.append(("n", int(t), 0, neg))
    return out


def rolar_livre(expr, vezes=1, motivo=""):
    linhas = [f"ROLAGEM {expr}" + (f" — {motivo}" if motivo else "")]
    totais = []
    for _ in range(max(1, min(vezes, 20))):
        total = 0
        partes = []
        for tipo, q, l, neg in termos(expr):
            if tipo == "d":
                v = dado(l, q)
                linhas.append(f"{'-' if neg else ''}{q}d{l}: {v}")
                s = sum(v)
                partes.append(f"{'-' if neg else ''}{s}")
            else:
                s = q
                partes.append(f"{'-' if neg else '+'}{q}")
            total += -s if neg else s
        totais.append(total)
    linhas.append(f"=> {', '.join(map(str, totais))}")
    return "\n".join(linhas), totais


# ---------------------------------------------------------------- linha de comando

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--motivo", default="")
    comum.add_argument("--para", default="", help="modo grupo: só esse jogador vê")
    comum.add_argument("--jogador", default="", help="a rolagem é do herói desse jogador")
    p = argparse.ArgumentParser(description="Dados de Mighty Blade (Nd6 + Atributo)")
    sub = p.add_subparsers(dest="modo", required=True)

    def opcoes_teste(sp):
        sp.add_argument("atributo", type=int)
        sp.add_argument("--bonus", type=int, default=0, help="bônus ou redutor fixo (+2, -2...)")
        sp.add_argument("--dados-extras", type=int, default=0, help="+Nd6 de Habilidades")
        sp.add_argument("--inapto", type=int, nargs="?", const=1, default=0,
                        help="inapto (1d6); --inapto 2 = duas causas = falha automática")
        sp.add_argument("--nome-atributo", default="", help="Força, Agilidade, Inteligência ou Vontade")

    t = sub.add_parser("teste", help="teste de Atributo contra uma dificuldade", parents=[comum])
    opcoes_teste(t)
    t.add_argument("--dificuldade", type=int, default=None)
    a = sub.add_parser("ataque", help="ataque contra a Defesa do alvo", parents=[comum])
    opcoes_teste(a)
    a.add_argument("--defesa", type=int, required=True)
    a.add_argument("--dano", type=int, default=None, help="dano da arma já somado (For+N)")
    c = sub.add_parser("confronto", help="dois lados rolam; maior vence", parents=[comum])
    c.add_argument("a", type=int)
    c.add_argument("b", type=int)
    c.add_argument("--nomes", nargs=2, default=["A", "B"])
    c.add_argument("--bonus-a", type=int, default=0)
    c.add_argument("--bonus-b", type=int, default=0)
    c.add_argument("--extras-a", type=int, default=0)
    c.add_argument("--extras-b", type=int, default=0)
    c.add_argument("--inapto-a", type=int, nargs="?", const=1, default=0)
    c.add_argument("--inapto-b", type=int, nargs="?", const=1, default=0)
    i = sub.add_parser("iniciativa", help="2d6 + Agilidade ou Inteligência", parents=[comum])
    i.add_argument("valor", type=int)
    r = sub.add_parser("rolar", help="rolagem livre, por exemplo 1d6 ou 3d6", parents=[comum])
    r.add_argument("expr")
    r.add_argument("--vezes", type=int, default=1)
    args = p.parse_args()

    if args.modo == "teste":
        texto, _ = teste(args.atributo, args.dificuldade, args.bonus, args.dados_extras, args.inapto,
                         args.nome_atributo, args.motivo)
    elif args.modo == "ataque":
        texto, _ = ataque(args.atributo, args.defesa, args.dano, args.bonus, args.dados_extras, args.inapto,
                          args.nome_atributo, args.motivo)
    elif args.modo == "confronto":
        texto, _ = confronto(args.a, args.b, tuple(args.nomes), (args.bonus_a, args.bonus_b),
                             (args.extras_a, args.extras_b), (args.inapto_a, args.inapto_b), args.motivo)
    elif args.modo == "iniciativa":
        texto, _ = iniciativa(args.valor, args.motivo)
    else:
        texto, _ = rolar_livre(args.expr, args.vezes, args.motivo)
    print("🎲 " + texto)
    registrar(texto.replace("\n", " | ") + (f" | jogador: {args.jogador}" if args.jogador else "")
              + (f" | para: {args.para}" if args.para else ""))


if __name__ == "__main__":
    main()
