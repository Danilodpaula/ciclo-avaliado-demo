#!/usr/bin/env python3
"""Ciclo gerador-avaliador com grafo de estados explícito e critérios de parada.

Demo sintética, só com biblioteca padrão: sem rede, sem API de modelo.
Uso:
  python3 ciclo_avaliado.py              # roda o cenário padrão
  python3 ciclo_avaliado.py --max-tentativas 2 --orcamento 3
  python3 ciclo_avaliado.py --self-test  # roda os testes
"""
import argparse
import sys
import unittest

# Critérios definidos ANTES do trabalho: nome -> (descrição, peso).
CRITERIOS = {
    "hierarquia": ("um único título principal e no máximo 2 tamanhos de fonte", 2),
    "contraste": ("contraste de texto >= 4.5", 2),
    "acao": ("exatamente 1 botão de ação principal", 1),
    "estabilidade": ("sem deslocamento de layout ao carregar (reserva de espaço)", 1),
    "enfeite": ("no máximo 1 efeito decorativo (brilho, pulso, emoji)", 1),
}
NOTA_MINIMA = 6  # de 7 pontos possíveis

# Rascunho sintético inicial: uma "tela" descrita por atributos simples.
RASCUNHO_INICIAL = {
    "titulos_principais": 3,
    "tamanhos_fonte": 5,
    "contraste": 2.8,
    "botoes_principais": 3,
    "reserva_espaco": False,
    "efeitos": 4,
}


def avaliar(tela):
    """Avaliador: papel separado, só lê a tela e devolve nota + feedback."""
    falhas = []
    if tela["titulos_principais"] != 1 or tela["tamanhos_fonte"] > 2:
        falhas.append("hierarquia")
    if tela["contraste"] < 4.5:
        falhas.append("contraste")
    if tela["botoes_principais"] != 1:
        falhas.append("acao")
    if not tela["reserva_espaco"]:
        falhas.append("estabilidade")
    if tela["efeitos"] > 1:
        falhas.append("enfeite")
    nota = sum(p for c, (_, p) in CRITERIOS.items() if c not in falhas)
    return nota, falhas


def gerar(tela, feedback, passo=1):
    """Gerador: corrige até `passo` falhas por tentativa, usando o feedback."""
    nova = dict(tela)
    for falha in feedback[:passo]:
        if falha == "hierarquia":
            nova["titulos_principais"], nova["tamanhos_fonte"] = 1, 2
        elif falha == "contraste":
            nova["contraste"] = round(nova["contraste"] + 1.0, 1)  # melhora gradual
        elif falha == "acao":
            nova["botoes_principais"] = 1
        elif falha == "estabilidade":
            nova["reserva_espaco"] = True
        elif falha == "enfeite":
            nova["efeitos"] = 1
    return nova


# Grafo: estado -> estados permitidos a seguir.
TRANSICOES = {
    "PLANEJAR": {"GERAR", "PARADA_ORCAMENTO"},  # orçamento < 1 tentativa: nem começa
    "GERAR": {"AVALIAR"},
    "AVALIAR": {"APROVADO", "REVISAR", "PARADA_LIMITE", "PARADA_ORCAMENTO", "PARADA_SEM_PROGRESSO"},
    "REVISAR": {"GERAR"},
}
FINAIS = {"APROVADO", "PARADA_LIMITE", "PARADA_ORCAMENTO", "PARADA_SEM_PROGRESSO"}


class TransicaoInvalida(Exception):
    pass


def executar(max_tentativas=8, orcamento=20, custo_tentativa=2, passo=1, rascunho=None, log=print):
    if max_tentativas < 1 or orcamento < 0 or custo_tentativa <= 0 or passo < 0:
        raise ValueError("parâmetros inválidos")
    estado, tela, gasto, tentativa = "PLANEJAR", dict(rascunho or RASCUNHO_INICIAL), 0, 0
    feedback, historico, mudou, nota = [], [], True, None

    def ir(novo):
        nonlocal estado
        if novo not in TRANSICOES.get(estado, set()):
            raise TransicaoInvalida(f"{estado} -> {novo}")
        historico.append(novo)
        estado = novo

    historico.append(estado)
    log(f"PLANEJAR: {len(CRITERIOS)} critérios fixados, nota mínima {NOTA_MINIMA}/7")
    if custo_tentativa > orcamento:
        ir("PARADA_ORCAMENTO")  # para ANTES de GERAR: zero tentativas, gasto zero
    else:
        ir("GERAR")
    while estado == "GERAR":
        tentativa += 1
        gasto += custo_tentativa
        if tentativa > 1:
            nova = gerar(tela, feedback, passo)
            mudou, tela = nova != tela, nova
        ir("AVALIAR")
        nota, feedback = avaliar(tela)
        log(f"tentativa {tentativa}: nota {nota}/7, gasto {gasto}/{orcamento}, falhas={feedback or '-'}")
        if nota >= NOTA_MINIMA:
            ir("APROVADO")
        elif tentativa >= max_tentativas:
            ir("PARADA_LIMITE")
        elif gasto + custo_tentativa > orcamento:
            ir("PARADA_ORCAMENTO")
        elif not mudou:  # gerador não alterou nada: repetir só gastaria
            ir("PARADA_SEM_PROGRESSO")
        else:
            ir("REVISAR")
            ir("GERAR")
            continue
        break
    log(f"FIM: {estado} | caminho: {' > '.join(historico)}")
    return {"estado": estado, "nota": nota, "tentativas": tentativa, "gasto": gasto,
            "falhas": feedback, "historico": historico}


class Testes(unittest.TestCase):
    def rodar(self, **kw):
        return executar(log=lambda *_: None, **kw)

    def test_caminho_principal_aprova(self):
        r = self.rodar()
        self.assertEqual(r["estado"], "APROVADO")
        self.assertGreaterEqual(r["nota"], NOTA_MINIMA)
        self.assertEqual(r["historico"][:3], ["PLANEJAR", "GERAR", "AVALIAR"])

    def test_para_no_limite_de_tentativas(self):
        r = self.rodar(max_tentativas=2, orcamento=100)
        self.assertEqual(r["estado"], "PARADA_LIMITE")
        self.assertEqual(r["tentativas"], 2)

    def test_para_antes_de_estourar_orcamento(self):
        r = self.rodar(max_tentativas=10, orcamento=5, custo_tentativa=2)
        self.assertEqual(r["estado"], "PARADA_ORCAMENTO")
        self.assertLessEqual(r["gasto"], 5)

    def test_para_sem_progresso(self):
        r = self.rodar(max_tentativas=10, orcamento=100, passo=0)
        self.assertEqual(r["estado"], "PARADA_SEM_PROGRESSO")

    def test_parametro_invalido(self):
        with self.assertRaises(ValueError):
            self.rodar(max_tentativas=0)

    def test_orcamento_zero_para_antes_de_gerar(self):
        for orc in (0, 1):  # abaixo do custo da 1ª tentativa (2)
            r = self.rodar(orcamento=orc)
            self.assertEqual(r["estado"], "PARADA_ORCAMENTO")
            self.assertEqual((r["tentativas"], r["gasto"]), (0, 0))
            self.assertEqual(r["historico"], ["PLANEJAR", "PARADA_ORCAMENTO"])

    def test_passo_negativo_rejeitado_e_zero_preservado(self):
        with self.assertRaises(ValueError):
            self.rodar(passo=-1)
        self.assertEqual(self.rodar(passo=0)["estado"], "PARADA_SEM_PROGRESSO")
        self.assertEqual(main(["--passo", "-1"]), 2)

    def test_transicao_fora_do_grafo(self):
        self.assertNotIn("APROVADO", TRANSICOES["GERAR"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--max-tentativas", type=int, default=8)
    p.add_argument("--orcamento", type=int, default=20, help="unidades fictícias de custo")
    p.add_argument("--custo", type=int, default=2, help="custo por tentativa")
    p.add_argument("--passo", type=int, default=1, help="falhas corrigidas por tentativa (>= 0)")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args(argv)
    if a.self_test:
        res = unittest.main(argv=["self-test", "-v"], exit=False).result
        return 0 if res.wasSuccessful() else 1
    try:
        r = executar(a.max_tentativas, a.orcamento, a.custo, a.passo)
    except ValueError as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    return 0 if r["estado"] == "APROVADO" else 3


if __name__ == "__main__":
    sys.exit(main())
