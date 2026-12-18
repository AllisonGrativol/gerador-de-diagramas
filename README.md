# Gerador de Diagramas

![Gerador de Diagramas](assets/banner.svg)

<p align="center"><img src="assets/logo.svg" alt="Logotipo Gerador de Diagramas" width="120"></p>

Gerador de diagramas técnicos e fluxogramas de sistemas a partir de descrições estruturadas. Você escreve as ligações em texto simples (`A -> B : rótulo`) e ele gera um **SVG bonito**, com caixas arredondadas, setas curvas com ponta, título e tema de cores — usando **só a biblioteca padrão do Python 3**, sem instalar nada.

> **Status:** MVP funcional testado em 2026-12-17 (11 testes automatizados passando). É um MVP: funciona de verdade para fluxogramas simples, mas o layout é automático e básico (veja os limites abaixo).

## O que ele faz

- Lê descrição em texto (uma ligação por linha) **ou** em JSON (`titulo`, `nos`, `setas`).
- Layout automático em camadas (fluxo **vertical** ou **horizontal**), incluindo ciclos e ligações "para trás" (seta tracejada pela lateral) e auto-ligação.
- 4 temas de cor: `azul`, `verde`, `roxo` e `escuro`.
- Título no diagrama, rótulos nas setas, nós isolados e comentários com `#`.
- Saída `.svg` válida, que abre no navegador e entra em qualquer documento.

## Instalação

Não precisa instalar dependências — só Python 3.10+.

```bash
git clone https://github.com/AllisonGrativol/gerador-de-diagramas.git
cd gerador-de-diagramas
```

## Uso

Crie um arquivo de descrição, por exemplo `meu-fluxo.txt`:

```text
titulo: Fluxo de estudos
Escolher tema -> Assistir aula
Assistir aula -> Fazer exercícios : praticar
Fazer exercícios -> Revisar erros
Revisar erros -> Fazer exercícios : repetir o que errou
Revisar erros -> Descansar
```

Gere o diagrama:

```bash
python3 src/main.py meu-fluxo.txt -o diagrama.svg
# Diagrama gerado: diagrama.svg (5 nós, 5 setas, tema azul)
```

Opções úteis:

```bash
python3 src/main.py examples/fluxo-de-estudos.txt -o examples/fluxo-de-estudos.svg --tema roxo
python3 src/main.py --exemplo -o exemplo.svg --direcao horizontal --tema escuro
python3 src/main.py entrada.json --titulo "Minha arquitetura"
python3 src/main.py --help
```

Exemplo já gerado neste repositório: [`examples/fluxo-de-estudos.svg`](examples/fluxo-de-estudos.svg) (a partir de [`examples/fluxo-de-estudos.txt`](examples/fluxo-de-estudos.txt)).

Formato JSON aceito:

```json
{"titulo": "Sistema", "nos": ["App", "API"],
 "setas": [{"de": "App", "para": "API", "rotulo": "HTTPS"}]}
```

## Testes

```bash
python3 -m unittest discover -s tests -v
# Ran 11 tests ... OK
```

## Limites honestos

- Layout simples em camadas: em diagramas grandes ou muito ramificados, setas podem se cruzar — não há otimização avançada de posicionamento.
- Um único formato de caixa (retângulo arredondado); sem formas diferentes (losango de decisão, cilindro etc.) nem imagens dentro dos nós.
- Nomes de nós muito longos são cortados em até 3 linhas.
- Só exporta SVG (sem PNG/PDF) e não tem editor visual — a edição é no arquivo de texto.

## Estrutura

```text
.
├── assets/banner.svg
├── docs/architecture.md
├── examples/            # descrição de exemplo + SVG gerado
├── src/main.py          # ferramenta completa (parser, layout, SVG, CLI)
├── tests/test_main.py
├── .gitignore
├── LICENSE
├── PROMPT-MUSE.md
└── README.md
```

## Roadmap

- [x] Menor caso de uso funcional (texto/JSON → SVG)
- [x] Núcleo com testes automatizados
- [x] Exemplo reproduzível de uso
- [ ] Formas diferentes de nó (decisão, início/fim)
- [ ] Exportar também PNG

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para ele instalar, implementar, testar e deixar esta ferramenta funcionando no seu computador:

```text
Muse, instale e deixe funcionando neste computador a ferramenta Gerador de Diagramas.

Repositório: https://github.com/AllisonGrativol/gerador-de-diagramas
O que ela é: Gerador de diagramas técnicos e fluxogramas de sistemas a partir de descrições estruturadas.
Topics do projeto: python, diagrams, architecture, documentation, automation, educacao

Faça tudo, nesta ordem, sem pular etapa:

1. ANALISE O REPOSITÓRIO INTEIRO antes de programar: README.md, docs/architecture.md, descrição, topics e estrutura de pastas. Entenda qual é a ferramenta, para quem ela serve e qual é o menor funcionamento real e útil dela. Se algo estiver ambíguo, escolha a opção mais simples e segura e me diga o que escolheu.

2. IMPLEMENTE O CÓDIGO COMPLETO E FUNCIONAL dentro de src/, certinho e organizado: ponto de entrada claro (ex.: src/main.py ou CLI equivalente), código limpo e comentado em português onde ajudar, mensagens de erro claras, sem senha/token/dado pessoal no código, e requirements.txt ou pyproject.toml quando houver dependências (prefira biblioteca padrão e ferramentas gratuitas). Nada de código de mentira, função vazia ou "TODO" no caminho principal.

3. CRIE TESTES em tests/ cobrindo o caminho principal e os erros mais comuns, e RODE os testes até todos passarem. Se um teste falhar, corrija o código, não o teste só para passar.

4. INSTALE A FERRAMENTA NESTE COMPUTADOR: baixe/clone o repositório, instale as dependências, configure o que for preciso e deixe um comando ou atalho pronto para eu usar. Peça minha confirmação antes de instalar algo fora da pasta do projeto ou que peça permissão de administrador, e não apague meus arquivos.

5. DOCUMENTE INSTALAÇÃO E USO passo a passo no README, em português brasileiro simples, com exemplos reais de comando (entrada e saída esperada), para qualquer pessoa saber utilizar a ferramenta certinho sem precisar adivinhar nada. Atualize o README somente com o que foi realmente implementado e testado — nunca apresente como pronto algo que não funciona.

6. ORGANIZE AS IMAGENS: mantenha o banner em assets/banner.svg referenciado no topo do README e, quando fizer sentido, adicione diagrama ou imagem de exemplo em assets/ explicando o fluxo da ferramenta. Deixe a estrutura profissional: README, PROMPT-MUSE.md, docs/architecture.md, LICENSE, .gitignore, src/, tests/ e assets/.

RESPONSABILIDADE: respeite direitos autorais, privacidade, consentimento das pessoas e os termos de uso dos serviços envolvidos. Não implemente nada para burlar proteções, coletar dados de terceiros sem consentimento ou usar a ferramenta de forma abusiva.

7. VERIFIQUE EXECUTANDO DE VERDADE: rode a ferramenta com um exemplo real, mostre a saída, rode os testes de novo e só considere pronto quando funcionar. No final, me entregue um resumo curto: o que a ferramenta faz, onde ficou instalada, o comando para usar, o que foi testado e passou, e como desinstalar se eu quiser.

Meta: sair de repositório só organizado para ferramenta nota 10 — funcionando, testada, documentada e bonita.

AUTONOMIA TOTAL (prompt único): este é um super prompt de ponta a ponta — eu mando uma vez só e você faz tudo lá dentro, sem eu precisar mandar vários comandos depois. Não pare no meio, não faça perguntas desnecessárias e decida sozinho todos os detalhes razoáveis (estrutura, nomes de arquivos, biblioteca gratuita, formato de saída). Só pare e me pergunte se houver bloqueio real de permissão/segurança ou uma decisão que só eu posso tomar. Se uma etapa falhar, tente outra forma segura antes de desistir, e continue até a ferramenta estar funcionando e testada.
```

## Licença

MIT. Consulte `LICENSE`.
