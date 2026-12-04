# Ciclo Avaliado — gerador × avaliador com parada explícita

Demo em Python (só biblioteca padrão, sem rede, sem API de modelo) de um ciclo em que **um papel gera e outro avalia**, com **critérios fixados antes do trabalho**, **feedback que volta ao gerador** e **critérios de parada** que limitam custo e retrabalho.

## Como executar

Requer Python 3.9+.

```bash
python3 ciclo_avaliado.py                      # caminho principal: aprova na 6ª tentativa
python3 ciclo_avaliado.py --max-tentativas 3   # para no limite de tentativas
python3 ciclo_avaliado.py --orcamento 7        # para antes de estourar o orçamento
python3 ciclo_avaliado.py --passo 0            # para por falta de progresso
python3 ciclo_avaliado.py --self-test          # roda os testes
```

Códigos de saída: `0` aprovado · `3` parou sem aprovar · `2` parâmetro inválido · `1` teste falhou.

## O que demonstra

- **Grafo de estados explícito:** `PLANEJAR → GERAR → AVALIAR → (APROVADO | REVISAR → GERAR | PARADA_*)`. Uma transição fora do grafo gera erro.
- **Critérios definidos antes:** 5 regras sintéticas de qualidade de tela (hierarquia, contraste, ação única, estabilidade de layout, excesso de enfeite), com pesos e nota mínima de 6/7.
- **Papéis separados:** `avaliar()` só lê e dá nota; `gerar()` só corrige o que o feedback aponta, uma falha por tentativa.
- **Quatro saídas finais:** aprovado, limite de tentativas, orçamento (para *antes* de a próxima tentativa estourar) e sem progresso (o gerador não alterou nada).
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

`--self-test` roda 6 testes com `unittest`: caminho principal aprovado, parada por limite, parada por orçamento, parada sem progresso, parâmetro inválido e transição fora do grafo. Todos passaram, com Python 3 em Linux.

Achado na validação: na primeira versão, o critério "sem progresso" comparava notas e parava cedo demais quando uma correção gradual (contraste) ainda não subia a nota. Ele passou a verificar se o gerador mudou a saída.

## Pergunta para Danilo

No piloto, o que deve vir primeiro como critério de parada para o Claude: um teto de tentativas por tarefa ou um teto de gasto por semana?
