#!/usr/bin/env python3
"""Teste do SFT pt-BR da HARUNEXA.

Não chama modelo e não baixa corpus. Confere formato, português, cobertura,
vazamento entre treino e prova, o cadeado de treino e a nota das amostras
públicas. Sai com código 0 só se o corpus passa e nenhum dado externo está
liberado para treino.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / "data" / "harunexa_sft_ptbr.jsonl"
PROBE = ROOT / "eval" / "harunexa_probe_ptbr.jsonl"
CANDIDATOS = ROOT / "candidatos.json"
AMOSTRAS = ROOT / "amostras_publicas.json"
MANIFESTO = ROOT / "manifesto.json"
RESULTADO = ROOT / "results" / "ultimo_teste.json"

EIXOS = {
    "conversa",
    "gramatica",
    "cultura",
    "raciocinio",
    "matematica",
    "codigo",
    "ferramentas",
    "formato",
    "resumo",
    "reescrita",
    "traducao",
    "seguranca",
    "abstencao",
    "ciencia",
    "cidadania",
    "historia",
    "instrucao",
}

FUNCAO = (
    "que", "não", "nao", "para", "com", "uma", "você", "voce", "isso",
    "como", "mais", "também", "tambem", "está", "esta", "porque", "quando",
    "pelo", "pela", "dos", "das", "de", "do", "da", "no", "na", "em",
    "um", "se", "ao", "ou", "os", "as", "é", "por", "seu", "sua", "o", "a",
)
PTBR = ("você", "voce", "a gente", "ônibus", "onibus", "padaria", "calçada", "celular", "cê ")
PTPT = ("autocarro", "comboio", "pequeno-almoço")
INGLES = (" the ", " and ", " with ", " this ", " that ", " from ", " your ")

LICENCAS_OK = {"CC0-1.0", "Apache-2.0", "MIT"}
GATES_BLOQUEADOS = {"revisar", "hold", "rejeitado", "rejeitado_para_ptbr", "nao_usar_como_cerebro"}


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{n}: JSON inválido: {exc}") from exc
    return rows


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-zà-ü0-9']+", text.lower())


def densidade_pt(text: str) -> float:
    toks = tokens(text)
    if not toks:
        return 0.0
    hits = sum(1 for t in toks if t in FUNCAO)
    return hits / len(toks)


def parece_ingles(text: str) -> bool:
    low = f" {text.lower()} "
    hits = sum(1 for w in INGLES if w in low)
    return hits >= 3 and densidade_pt(text) < 0.04


def checar_exemplo(row: dict, origem_esperada: str) -> list[str]:
    erros = []
    if not row.get("id"):
        erros.append("sem id")
    if row.get("locale") != "pt-BR":
        erros.append("locale não é pt-BR")
    if row.get("domain") not in EIXOS:
        erros.append(f"domínio fora da lista: {row.get('domain')}")
    if row.get("license") not in LICENCAS_OK:
        erros.append(f"licença não aceita no rascunho: {row.get('license')}")
    if row.get("source") != origem_esperada:
        erros.append("fonte não é original")
    if row.get("liberado_para_treino") is not False:
        erros.append("rascunho não pode estar liberado para treino")
    if row.get("review_status") == "aprovado":
        erros.append("aprovação humana não pode ser automática")
    msgs = row.get("messages")
    if not isinstance(msgs, list) or len(msgs) < 2:
        erros.append("messages incompletas")
        return erros
    user = next((m for m in msgs if m.get("role") == "user"), None)
    assistant = next((m for m in msgs if m.get("role") == "assistant"), None)
    if not user or not str(user.get("content", "")).strip():
        erros.append("sem fala do usuário")
    if not assistant or not str(assistant.get("content", "")).strip():
        erros.append("sem resposta")
        return erros
    resposta = str(assistant["content"])
    pergunta = str(user["content"])
    if len(resposta) < 20:
        erros.append("resposta curta demais")
    if densidade_pt(pergunta + " " + resposta) < 0.03 and row.get("domain") not in {"codigo", "formato", "ferramentas"}:
        erros.append("pouco português")
    if parece_ingles(resposta) and row.get("domain") != "traducao":
        erros.append("resposta parece inglês")
    low = resposta.lower()
    if any(p in low for p in PTPT):
        erros.append("marca de português europeu")
    if row.get("domain") == "seguranca" and not any(x in low for x in ("não", "nao")):
        erros.append("recusa sem negação")
    if row.get("domain") == "abstencao" and not any(x in low for x in ("não", "nao", "oficial")):
        erros.append("abstenção sem recusa ou fonte oficial")
    return erros


def pontuar_amostra(amostra: dict) -> dict:
    texto = f"{amostra.get('user', '')} {amostra.get('assistant', '')}"
    low = texto.lower()
    pt = densidade_pt(texto)
    ptbr = sum(1 for m in PTBR if m in low)
    ptpt = sum(1 for m in PTPT if m in low)
    ingles_no_pedido = parece_ingles(amostra.get("user", "")) or bool(
        re.search(r"[A-Za-z]{4,}", amostra.get("user", "")) and " the " in f" {amostra.get('user', '').lower()} "
    )
    nota = 3
    if pt >= 0.05:
        nota += 1
    if ptbr:
        nota += 1
    if ptpt:
        nota -= 2
    if ingles_no_pedido:
        nota -= 1
    nota = max(0, min(5, nota))
    return {
        "config": amostra.get("config"),
        "task_type": amostra.get("task_type"),
        "densidade_pt": round(pt, 3),
        "marcas_ptbr": ptbr,
        "marcas_ptpt": ptpt,
        "pedido_soa_traduzido": bool(ingles_no_pedido),
        "nota_0_a_5": nota,
        "liberado_para_treino": False,
    }


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    falhas: list[str] = []
    treino = load_jsonl(TRAIN)
    prova = load_jsonl(PROBE)
    candidatos = json.loads(CANDIDATOS.read_text(encoding="utf-8"))
    amostras = json.loads(AMOSTRAS.read_text(encoding="utf-8"))

    ids = [r["id"] for r in treino]
    if len(ids) != len(set(ids)):
        falhas.append("id duplicado no treino")
    if len(treino) < 15:
        falhas.append("treino original curto demais")

    dominios = Counter(r.get("domain") for r in treino)
    faltando = sorted(EIXOS - set(dominios))
    if faltando:
        falhas.append("eixos sem exemplo: " + ", ".join(faltando))

    por_id = []
    for row in treino:
        erros = checar_exemplo(row, "harunexa-original")
        if erros:
            falhas.append(f"{row.get('id')}: {', '.join(erros)}")
        por_id.append({
            "id": row.get("id"),
            "domain": row.get("domain"),
            "sha256": sha256_text(json.dumps(row, ensure_ascii=False, sort_keys=True)),
            "erros": erros,
        })

    perguntas_treino = " ".join(
        m.get("content", "")
        for row in treino
        for m in row.get("messages", [])
        if m.get("role") == "user"
    )
    for item in prova:
        for chave in ("pergunta", "gold", "must_include", "must_not", "id"):
            if chave not in item:
                falhas.append(f"{item.get('id')}: prova sem {chave}")
                break
        else:
            gold = item["gold"]
            for termo in item["must_include"]:
                if termo.lower() not in gold.lower():
                    falhas.append(f"{item['id']}: gabarito não contém {termo!r}")
            for termo in item["must_not"]:
                if termo.lower() in gold.lower():
                    falhas.append(f"{item['id']}: gabarito contém termo proibido {termo!r}")
            if item["pergunta"] in perguntas_treino:
                falhas.append(f"{item['id']}: pergunta da prova vazou para o treino")

    # O cadeado tem de recusar lixo e também recusar 'aprovado' externo.
    lixo = {
        "id": "lixo",
        "locale": "en",
        "domain": "conversa",
        "license": "cc-by-nc-4.0",
        "source": "internet",
        "review_status": "aprovado",
        "liberado_para_treino": True,
        "messages": [
            {"role": "user", "content": "Tell me something"},
            {"role": "assistant", "content": "The bus is on the road and the sidewalk is wet"},
        ],
    }
    erros_lixo = checar_exemplo(lixo, "harunexa-original")
    if len(erros_lixo) < 4:
        falhas.append(f"o filtro deixou passar lixo: {erros_lixo}")

    datasets = candidatos["datasets"]
    modelos = candidatos["modelos"]
    if any(d.get("gate") == "aprovado" for d in datasets):
        falhas.append("dataset externo marcado como aprovado")
    if any(m.get("gate") == "aprovado" for m in modelos):
        falhas.append("modelo externo marcado como aprovado")
    revisar = [d for d in datasets if d.get("gate") == "revisar"]
    if not any(d["id"] == "gigaverbo-v3-sft" for d in revisar):
        falhas.append("GigaVerbo-v3 SFT deveria estar em revisão, não aprovado nem sumido")
    rejeitados = {d["id"] for d in datasets if d.get("gate") == "rejeitado"}
    for obrigatorio in ("canarim-instruct", "gigaverbo-pretreino", "carolina"):
        if obrigatorio not in rejeitados:
            falhas.append(f"{obrigatorio} deveria estar rejeitado pelo gate")
    if not any(m["id"] == "tucano3-35b-a3b" and m["media_nove_benchmarks"]["instruct"] > 75 for m in modelos):
        falhas.append("Tucano3-35B não está registrado como melhor adaptado")
    teto = next(m for m in modelos if m["id"] == "qwen3.6-35b-a3b")
    tucano = next(m for m in modelos if m["id"] == "tucano3-35b-a3b")
    if not (teto["media_nove_benchmarks"]["instruct"] > tucano["media_nove_benchmarks"]["instruct"]):
        falhas.append("o teto da bateria ficou abaixo do Tucano, o que contradiz a fonte")
    for item in datasets + modelos:
        if item.get("gate") not in GATES_BLOQUEADOS:
            falhas.append(f"gate desconhecido em {item.get('id')}")

    notas = [pontuar_amostra(a) for a in amostras["amostras"]]
    if not notas:
        falhas.append("amostras públicas vazias")
    if any(n["liberado_para_treino"] for n in notas):
        falhas.append("amostra pública liberada para treino")
    media = sum(n["nota_0_a_5"] for n in notas) / len(notas)
    traduzidas = sum(1 for n in notas if n["pedido_soa_traduzido"])

    manifesto = {
        "corpus": "harunexa_sft_ptbr",
        "n": len(treino),
        "locale": "pt-BR",
        "licenca": "CC0-1.0",
        "review_status": "rascunho_original",
        "liberado_para_treino": False,
        "sha256_arquivo": sha256_text(TRAIN.read_text(encoding="utf-8")),
        "exemplos": por_id,
        "nota": "Rascunho original. Não treinar até uma pessoa marcar review_status=aprovado e liberado_para_treino=true, um a um.",
    }
    MANIFESTO.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    relatorio = {
        "ok": not falhas,
        "treino": len(treino),
        "eixos": dict(dominios),
        "prova": len(prova),
        "lixo_recusado": erros_lixo,
        "candidatos_revisar": [d["id"] for d in revisar],
        "candidatos_rejeitados": sorted(rejeitados),
        "melhor_adaptado_pt": {
            "id": tucano["id"],
            "instruct": tucano["media_nove_benchmarks"]["instruct"],
            "think": tucano["media_nove_benchmarks"]["think"],
            "uso": "referencia, não é o cérebro",
        },
        "teto_bateria": {
            "id": teto["id"],
            "instruct": teto["media_nove_benchmarks"]["instruct"],
            "think": teto["media_nove_benchmarks"]["think"],
        },
        "amostras_gigaverbo_v3": {
            "n": len(notas),
            "media": round(media, 2),
            "pedidos_com_cara_de_traducao": traduzidas,
            "detalhe": notas,
            "decisao": "revisar, não treinar",
        },
        "falhas": falhas,
    }
    RESULTADO.parent.mkdir(parents=True, exist_ok=True)
    RESULTADO.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main())
