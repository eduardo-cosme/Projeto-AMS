"""Testes de `ams.stack`, `ams.objetos` e da rota `/health` — sem rede e sem serviço.

As dependências externas (banco, objetos) são trocadas por funções que sobem
exceção ou não: o que se testa aqui é a REGRA — o que a rota de saúde diz quando
uma dependência cai —, e não o Neon nem o Supabase.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from ams import api, objetos, stack


def _ok() -> None:
    return None


def _cai() -> None:
    raise ConnectionError("fora do ar")


@pytest.fixture
def estado_limpo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Todas as sondas passam, automação vazia e rastros declarados como hospedados."""
    monkeypatch.setattr(stack, "DEPENDENCIAS", {
        "banco": _ok, "objetos": _ok, "automacao": _ok, "rastros": _ok,
    })
    monkeypatch.setenv("AUTOMACAO_URL", "")
    monkeypatch.setenv("RASTROS_DESTINO", "hospedado")
    stack.PREPARACAO_FALHOU.clear()


def test_health_tudo_de_pe(estado_limpo: None) -> None:
    corpo = TestClient(api.app).get("/health").json()
    assert corpo["pronto"] is True
    assert corpo["detalhe"]["banco"] == "ok"
    assert corpo["detalhe"]["automacao"].startswith("não configurada")
    assert corpo["detalhe"]["rastros"].startswith("rota hospedada")


def test_health_acusa_o_banco_caido(estado_limpo: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(stack, "DEPENDENCIAS", {
        "banco": _cai, "objetos": _ok, "automacao": _ok, "rastros": _ok,
    })
    corpo = TestClient(api.app).get("/health").json()
    assert corpo["pronto"] is False
    assert corpo["detalhe"]["banco"] == "falhou"
    assert corpo["detalhe"]["objetos"] == "ok"  # a outra dependência não é arrastada


def test_health_nao_chama_de_ok_o_que_a_preparacao_nao_conseguiu(estado_limpo: None) -> None:
    stack.PREPARACAO_FALHOU["objetos"] = "KeyError"
    corpo = TestClient(api.app).get("/health").json()
    assert corpo["pronto"] is False
    assert corpo["detalhe"]["objetos"].startswith("falhou na preparação")


def test_preparar_nao_derruba_o_processo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Preparação que falha vira estado em PREPARACAO_FALHOU, e não exceção."""
    monkeypatch.setattr(stack, "PREPARACOES", (("banco", _cai), ("objetos", _ok)))
    stack.preparar()
    assert stack.PREPARACAO_FALHOU == {"banco": "ConnectionError"}
    stack.PREPARACAO_FALHOU.clear()


@pytest.mark.parametrize(
    ("destino", "rota"),
    [("hospedado", "hospedada"), ("local", "local"), ("", "nenhuma"), ("outro", "nenhuma")],
)
def test_rota_rastros_e_declarada(monkeypatch: pytest.MonkeyPatch, destino: str, rota: str) -> None:
    monkeypatch.setenv("RASTROS_DESTINO", destino)
    assert stack.rota_rastros() == rota


def test_sonda_de_rastros_falha_sem_rota(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RASTROS_DESTINO", "")
    with pytest.raises(RuntimeError, match="RASTROS_DESTINO"):
        stack._sonda_rastros()


def test_automacao_vazia_e_escolha_nao_falha(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOMACAO_URL", "")
    assert stack.automacao_configurada() is False
    stack._sonda_automacao()  # não levanta: vazio é a rota do fluxo em Python


class _ClienteS3Falso:
    """Um bucket em memória, com a parte da API do boto3 que `objetos` usa."""

    def __init__(self) -> None:
        self.buckets: set[str] = set()
        self.chaves: set[str] = set()

    def list_buckets(self) -> dict:
        return {"Buckets": [{"Name": b} for b in self.buckets]}

    def create_bucket(self, Bucket: str) -> None:  # noqa: N803 — nome do boto3
        self.buckets.add(Bucket)

    def list_objects_v2(self, Bucket: str, Prefix: str) -> dict:  # noqa: N803
        return {"KeyCount": int(Prefix in self.chaves)}

    def put_object(self, Bucket: str, Key: str, Body: str) -> None:  # noqa: N803
        self.chaves.add(Key)


def test_garantir_estrutura_cria_os_cinco_prefixos_e_e_idempotente() -> None:
    cli = _ClienteS3Falso()
    primeira = objetos.garantir_estrutura(cli)
    assert primeira == list(objetos.PREFIXOS)
    assert objetos.garantir_estrutura(cli) == []  # segunda vez: nada a criar
    assert len(cli.chaves) == 5
