#!/usr/bin/env python3
"""Gerador de Diagramas: transforma uma descrição simples em um diagrama SVG.

Formato de entrada (texto, uma ligação por linha)::

    titulo: Meu fluxo
    Início -> Coletar dados
    Coletar dados -> Analisar : se houver dados
    Analisar -> Fim

Também aceita JSON: {"titulo": "...", "nos": ["A", "B"],
"setas": [{"de": "A", "para": "B", "rotulo": "opcional"}]}

Somente biblioteca padrão do Python 3.
"""
from __future__ import annotations

import argparse
import json
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

TEMAS = {
    "azul":   {"fundo": "#f4f8ff", "caixa": "#ffffff", "borda": "#2563eb",
               "texto": "#1e293b", "seta": "#2563eb", "titulo": "#1e3a8a"},
    "verde":  {"fundo": "#f2fbf5", "caixa": "#ffffff", "borda": "#16a34a",
               "texto": "#1e293b", "seta": "#16a34a", "titulo": "#14532d"},
    "roxo":   {"fundo": "#faf5ff", "caixa": "#ffffff", "borda": "#9333ea",
               "texto": "#1e293b", "seta": "#9333ea", "titulo": "#581c87"},
    "escuro": {"fundo": "#0f172a", "caixa": "#1e293b", "borda": "#38bdf8",
               "texto": "#e2e8f0", "seta": "#38bdf8", "titulo": "#f1f5f9"},
}

EXEMPLO = """\
titulo: Como funciona um programa
Usuário -> Interface : digita um comando
Interface -> Programa : envia o pedido
Programa -> Banco de dados : busca informações
Banco de dados -> Programa : devolve o resultado
Programa -> Interface : mostra a resposta
Interface -> Usuário : exibe na tela
"""


@dataclass
class Diagrama:
    titulo: str = "Diagrama"
    nos: list[str] = field(default_factory=list)
    setas: list[tuple[str, str, str]] = field(default_factory=list)

    def adicionar_no(self, nome: str) -> None:
        nome = nome.strip()
        if nome and nome not in self.nos:
            self.nos.append(nome)

    def adicionar_seta(self, de: str, para: str, rotulo: str = "") -> None:
        self.adicionar_no(de)
        self.adicionar_no(para)
        self.setas.append((de.strip(), para.strip(), rotulo.strip()))


def analisar_texto(conteudo: str) -> Diagrama:
    """Lê a sintaxe simples 'A -> B : rótulo', uma ligação por linha."""
    d = Diagrama()
    for numero, linha in enumerate(conteudo.splitlines(), 1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if linha.lower().startswith(("titulo:", "título:")):
            d.titulo = linha.split(":", 1)[1].strip() or d.titulo
            continue
        if "->" in linha:
            esquerda, resto = linha.split("->", 1)
            if ":" in resto:
                direita, rotulo = resto.split(":", 1)
            else:
                direita, rotulo = resto, ""
            if not esquerda.strip() or not direita.strip():
                raise ValueError(f"linha {numero}: ligação incompleta: {linha!r}")
            d.adicionar_seta(esquerda, direita, rotulo)
        else:
            d.adicionar_no(linha)
    if not d.nos:
        raise ValueError("nenhum nó encontrado na descrição")
    return d


def analisar_json(conteudo: str) -> Diagrama:
    dados = json.loads(conteudo)
    if not isinstance(dados, dict):
        raise ValueError("o JSON precisa ser um objeto com 'nos' e 'setas'")
    d = Diagrama(titulo=str(dados.get("titulo", "Diagrama")))
    for no in dados.get("nos", []):
        d.adicionar_no(str(no))
    for seta in dados.get("setas", []):
        if not isinstance(seta, dict) or "de" not in seta or "para" not in seta:
            raise ValueError("cada seta do JSON precisa ter 'de' e 'para'")
        d.adicionar_seta(str(seta["de"]), str(seta["para"]),
                         str(seta.get("rotulo", "")))
    if not d.nos:
        raise ValueError("nenhum nó encontrado no JSON")
    return d


def analisar(conteudo: str) -> Diagrama:
    return analisar_json(conteudo) if conteudo.lstrip().startswith("{") \
        else analisar_texto(conteudo)


def calcular_camadas(d: Diagrama) -> dict[str, int]:
    """Camada de cada nó = maior distância desde uma origem (fluxo em níveis).

    Ciclos são tolerados: nós presos num ciclo ficam na camada alcançada
    quando a propagação para (limite de iterações = número de nós).
    """
    camada = {no: 0 for no in d.nos}
    for _ in range(len(d.nos)):
        mudou = False
        for de, para, _ in d.setas:
            if de != para and camada[para] < camada[de] + 1:
                # evita crescimento infinito em ciclos simples A->B->A
                if camada[de] + 1 <= len(d.nos):
                    camada[para] = camada[de] + 1
                    mudou = True
        if not mudou:
            break
    # Em ciclo puro todos sobem juntos; normaliza subtraindo o mínimo e
    # limita o número de camadas ao número de nós.
    minimo = min(camada.values())
    return {no: min(c - minimo, len(d.nos) - 1) for no, c in camada.items()}


def gerar_svg(d: Diagrama, tema: str = "azul", direcao: str = "vertical") -> str:
    if tema not in TEMAS:
        raise ValueError(f"tema desconhecido: {tema} (use: {', '.join(TEMAS)})")
    cores = TEMAS[tema]
    camadas = calcular_camadas(d)
    por_camada: dict[int, list[str]] = {}
    for no in d.nos:
        por_camada.setdefault(camadas[no], []).append(no)
    niveis = sorted(por_camada)
    largura_caixa, altura_caixa = 190, 56
    espaco_x, espaco_y, margem, topo = 50, 70, 40, 90
    max_por_nivel = max(len(v) for v in por_camada.values())

    if direcao == "vertical":
        largura = margem * 2 + max_por_nivel * largura_caixa + (max_por_nivel - 1) * espaco_x
        altura = topo + len(niveis) * altura_caixa + (len(niveis) - 1) * espaco_y + margem
    else:
        largura = margem * 2 + len(niveis) * largura_caixa + (len(niveis) - 1) * espaco_x
        altura = topo + max_por_nivel * altura_caixa + (max_por_nivel - 1) * espaco_y + margem

    pos: dict[str, tuple[float, float]] = {}
    for i, nivel in enumerate(niveis):
        grupo = por_camada[nivel]
        for j, no in enumerate(grupo):
            if direcao == "vertical":
                total = len(grupo) * largura_caixa + (len(grupo) - 1) * espaco_x
                x = (largura - total) / 2 + j * (largura_caixa + espaco_x)
                y = topo + i * (altura_caixa + espaco_y)
            else:
                total = len(grupo) * altura_caixa + (len(grupo) - 1) * espaco_y
                x = margem + i * (largura_caixa + espaco_x)
                y = topo + (altura - topo - margem - total) / 2 + j * (altura_caixa + espaco_y)
            pos[no] = (x, y)

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}" font-family="Segoe UI, Arial, sans-serif">',
        f'<rect width="100%" height="100%" fill="{cores["fundo"]}"/>',
        '<defs><marker id="ponta" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{cores["seta"]}"/></marker></defs>',
        f'<text x="{largura / 2}" y="48" text-anchor="middle" font-size="24" '
        f'font-weight="bold" fill="{cores["titulo"]}">{escape(d.titulo)}</text>',
    ]
    # setas primeiro (ficam atrás das caixas nas pontas)
    for de, para, rotulo in d.setas:
        x1, y1 = pos[de]
        x2, y2 = pos[para]
        if de == para:  # laço para o próprio nó
            cx, cy = x1 + largura_caixa, y1 + altura_caixa / 2
            partes.append(
                f'<path d="M {cx} {cy - 12} C {cx + 45} {cy - 35}, {cx + 45} {cy + 35}, '
                f'{cx} {cy + 12}" fill="none" stroke="{cores["seta"]}" stroke-width="2" '
                'marker-end="url(#ponta)"/>')
            mx, my = cx + 48, cy
        elif direcao == "vertical" and y2 > y1:
            sx, sy = x1 + largura_caixa / 2, y1 + altura_caixa
            ex, ey = x2 + largura_caixa / 2, y2
            partes.append(
                f'<path d="M {sx} {sy} C {sx} {sy + 35}, {ex} {ey - 35}, {ex} {ey}" '
                f'fill="none" stroke="{cores["seta"]}" stroke-width="2" '
                'marker-end="url(#ponta)"/>')
            mx, my = (sx + ex) / 2, (sy + ey) / 2
        elif direcao == "horizontal" and x2 > x1:
            sx, sy = x1 + largura_caixa, y1 + altura_caixa / 2
            ex, ey = x2, y2 + altura_caixa / 2
            partes.append(
                f'<path d="M {sx} {sy} C {sx + 25} {sy}, {ex - 25} {ey}, {ex} {ey}" '
                f'fill="none" stroke="{cores["seta"]}" stroke-width="2" '
                'marker-end="url(#ponta)"/>')
            mx, my = (sx + ex) / 2, (sy + ey) / 2
        else:  # ligação "para trás": curva pela lateral
            sx, sy = x1 + largura_caixa, y1 + altura_caixa / 2
            ex, ey = x2 + largura_caixa, y2 + altura_caixa / 2
            curva = max(sx, ex) + 55
            partes.append(
                f'<path d="M {sx} {sy} C {curva} {sy}, {curva} {ey}, {ex + 2} {ey}" '
                f'fill="none" stroke="{cores["seta"]}" stroke-width="2" '
                'stroke-dasharray="6 4" marker-end="url(#ponta)"/>')
            mx, my = curva, (sy + ey) / 2
        if rotulo:
            partes.append(
                f'<text x="{mx}" y="{my - 6}" text-anchor="middle" font-size="12" '
                f'fill="{cores["texto"]}" paint-order="stroke" '
                f'stroke="{cores["fundo"]}" stroke-width="4">{escape(rotulo)}</text>')
    for no in d.nos:
        x, y = pos[no]
        linhas = textwrap.wrap(no, width=22)[:3] or [no]
        partes.append(
            f'<rect x="{x}" y="{y}" width="{largura_caixa}" height="{altura_caixa}" '
            f'rx="12" fill="{cores["caixa"]}" stroke="{cores["borda"]}" stroke-width="2"/>')
        inicio = y + altura_caixa / 2 - (len(linhas) - 1) * 9 + 5
        for k, linha in enumerate(linhas):
            partes.append(
                f'<text x="{x + largura_caixa / 2}" y="{inicio + k * 18}" '
                f'text-anchor="middle" font-size="15" font-weight="600" '
                f'fill="{cores["texto"]}">{escape(linha)}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gerador-de-diagramas",
        description="Gera um diagrama SVG a partir de uma descrição simples "
                    "('A -> B : rótulo', uma ligação por linha) ou de JSON.")
    parser.add_argument("entrada", nargs="?",
                        help="arquivo .txt ou .json com a descrição do diagrama")
    parser.add_argument("-o", "--saida", default="diagrama.svg",
                        help="arquivo SVG de saída (padrão: diagrama.svg)")
    parser.add_argument("--titulo", help="título do diagrama (sobrescreve o do arquivo)")
    parser.add_argument("--tema", choices=sorted(TEMAS), default="azul",
                        help="tema de cores (padrão: azul)")
    parser.add_argument("--direcao", choices=["vertical", "horizontal"],
                        default="vertical", help="direção do fluxo (padrão: vertical)")
    parser.add_argument("--exemplo", action="store_true",
                        help="gera o diagrama de exemplo embutido e sai")
    args = parser.parse_args(argv)

    try:
        if args.exemplo:
            conteudo = EXEMPLO
        elif args.entrada:
            conteudo = Path(args.entrada).read_text(encoding="utf-8")
        else:
            parser.error("informe um arquivo de entrada ou use --exemplo")
        diagrama = analisar(conteudo)
        if args.titulo:
            diagrama.titulo = args.titulo
        svg = gerar_svg(diagrama, tema=args.tema, direcao=args.direcao)
    except (OSError, ValueError, json.JSONDecodeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    Path(args.saida).write_text(svg, encoding="utf-8")
    print(f"Diagrama gerado: {args.saida} "
          f"({len(diagrama.nos)} nós, {len(diagrama.setas)} setas, tema {args.tema})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
