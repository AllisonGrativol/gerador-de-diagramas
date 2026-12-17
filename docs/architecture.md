# Arquitetura — Gerador de Diagramas

## Visão geral

MVP funcional (2026-12-17): transforma uma descrição simples de fluxo em um
diagrama SVG, usando somente a biblioteca padrão do Python 3. Tudo em
`src/main.py`, organizado em funções pequenas e testáveis.

## Componentes (implementados)

- **Parser de texto** (`analisar_texto`): linhas `A -> B : rótulo`,
  `titulo: ...`, nós isolados e comentários com `#`.
- **Parser JSON** (`analisar_json`): objeto com `titulo`, `nos` e `setas`
  (`de`, `para`, `rotulo`). `analisar` escolhe pelo conteúdo.
- **Modelo** (`Diagrama`): título, lista ordenada de nós e lista de setas.
- **Layout** (`calcular_camadas`): cada nó vai para a camada igual à maior
  distância desde uma origem; ciclos são tolerados com limite de iterações
  e normalização. Posições calculadas em grade por camada, na vertical ou
  na horizontal.
- **Renderização SVG** (`gerar_svg`): caixas arredondadas, setas curvas com
  marcador de ponta, rótulos com contorno legível, 4 temas de cor
  (`TEMAS`), escape de XML e quebra de nomes longos em até 3 linhas.
  Ligações "para trás" viram curvas tracejadas pela lateral; auto-ligação
  vira um laço.
- **CLI** (`main`, argparse em português): entrada `.txt`/`.json`,
  `-o/--saida`, `--titulo`, `--tema`, `--direcao` e `--exemplo`.

## Princípios

- Sem dependências externas e sem rede: roda em qualquer Python 3.10+.
- Falhar com mensagem clara (arquivo ausente, descrição vazia, ligação
  incompleta, tema inválido) e código de saída 1.
- Núcleo isolado da CLI para os testes em `tests/test_main.py` (11 testes).

## Limites conhecidos

Layout básico em camadas (setas podem cruzar em grafos grandes), uma só
forma de caixa, exportação apenas em SVG. Detalhes no README.
