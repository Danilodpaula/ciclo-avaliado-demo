# Ciclo Avaliado — gerador × avaliador com parada explícita

Demo em Python (só biblioteca padrão, sem rede, sem API de modelo) de um ciclo em que **um papel gera e outro avalia**, com **critérios fixados antes do trabalho**, **feedback que volta ao gerador** e **critérios de parada** que limitam custo e retrabalho.

## Como executar

Requer Python 3.9+.

```bash
python3 ciclo_avaliado.py                      # caminho principal: aprova na 6ª tentativa
python3 ciclo_avaliado.py --max-tentativas 3   # para no limite de tentativas
python3 ciclo_avaliado.py --orcamento 7        # para antes de estourar o orçamento
python3 ciclo_avaliado.py --passo 0            # para por falta de progresso
python3 ciclo_avaliado.py --orcamento 0        # nem começa: zero tentativas, gasto zero
python3 ciclo_avaliado.py --self-test          # roda os testes
```

Códigos de saída: `0` aprovado · `3` parou sem aprovar · `2` parâmetro inválido · `1` teste falhou.

## O que demonstra

- **Grafo de estados explícito:** `PLANEJAR → GERAR → AVALIAR → (APROVADO | REVISAR → GERAR | PARADA_*)`, mais `PLANEJAR → PARADA_ORCAMENTO` quando o orçamento não cobre nem a 1ª tentativa. Uma transição fora do grafo gera erro.
- **Critérios definidos antes:** 5 regras sintéticas de qualidade de tela (hierarquia, contraste, ação única, estabilidade de layout, excesso de enfeite), com pesos e nota mínima de 6/7.
- **Papéis separados:** `avaliar()` só lê e dá nota; `gerar()` só corrige o que o feedback aponta, uma falha por tentativa.
- **Quatro saídas finais:** aprovado, limite de tentativas, orçamento (para *antes* de a próxima tentativa estourar, inclusive antes da primeira) e sem progresso (o gerador não alterou nada).
- **Parâmetros validados:** `--max-tentativas < 1`, `--orcamento < 0`, `--custo <= 0` ou `--passo < 0` são rejeitados com código 2; `--passo 0` é válido.
- **Custo da iteração:** cada tentativa consome unidades fictícias; o log mostra o gasto acumulado.

Todos os dados são sintéticos. Nada da amostra do X está no pacote.

## Referências

- Primária (hipótese de design, não verificada aqui): Anthropic, *Harness design for long-running apps* — https://www.anthropic.com/research/harness-design-long-running-apps. Ideias aproveitadas: gerar e avaliar em papéis distintos, critérios antes do trabalho, feedback de volta ao gerador, custo e complexidade da iteração.
- Pista da amostra: posts curtidos e favoritados sobre loop, grafo e harness, revisão cruzada entre agentes, critérios contra interface genérica e limite de uso. A alegação de desempenho de um desses posts **não** foi verificada nem é usada.

## Limites

- O gerador e o avaliador são funções determinísticas, não modelos; a demo mostra o *controle do ciclo*, não a qualidade de uma IA.
- Os critérios de tela são ilustrativos, não um padrão de acessibilidade completo.
- "Sem progresso" significa apenas "a saída não mudou"; um caso real pode precisar de uma medida de distância.
- O custo é fictício e não converte para reais.

## Teste feito

`--self-test` roda 8 testes com `unittest`: caminho principal aprovado, parada por limite, parada por orçamento, parada sem progresso, parâmetro inválido, transição fora do grafo, orçamento abaixo do custo da 1ª tentativa (regressão) e passo negativo rejeitado com passo 0 preservado (regressão). Todos passaram, com Python 3 em Linux.

Exemplos de linha de comando conferidos: padrão → `APROVADO` (6 tentativas, gasto 12/20, saída 0); `--max-tentativas 3` → `PARADA_LIMITE`; `--orcamento 7` → `PARADA_ORCAMENTO` após 3 tentativas; `--passo 0` → `PARADA_SEM_PROGRESSO`; `--orcamento 0` e `--orcamento 1` → `PARADA_ORCAMENTO` com caminho `PLANEJAR > PARADA_ORCAMENTO` (saída 3); `--passo -1` e `--max-tentativas 0` → erro de parâmetro (saída 2).

Achado na validação: na primeira versão, o critério "sem progresso" comparava notas e parava cedo demais quando uma correção gradual (contraste) ainda não subia a nota. Ele passou a verificar se o gerador mudou a saída.

Revisão (após revisão externa do pacote): com orçamento menor que o custo da 1ª tentativa, a versão anterior gastava 2 unidades e só depois parava; agora para antes de `GERAR`, por uma transição explícita, com 0 tentativas e gasto 0. Um `--passo` negativo produzia um recorte inesperado da lista de falhas; agora é erro de parâmetro.

## Pergunta para Danilo

No piloto, o que deve vir primeiro como critério de parada para o Claude: um teto de tentativas por tarefa ou um teto de gasto por semana?
