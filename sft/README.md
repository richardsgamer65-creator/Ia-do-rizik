# SFT pt-BR — HARUNEXA

Pesquisa de dados de SFT em português, candidatos que cobrem o conjunto das tarefas, e teste do gate. Nada disto treina modelo.

## O que entrou

- `data/harunexa_sft_ptbr.jsonl` — 18 diálogos originais, pt-BR, CC0, um eixo cada (conversa, gramática, cultura, raciocínio, matemática, código, ferramentas, formato, resumo, reescrita, tradução, segurança, abstenção, ciência, cidadania, história, instrução). Status: rascunho. **Não está liberado para treino.**
- `eval/harunexa_probe_ptbr.jsonl` — 8 perguntas de prova, separadas do treino, com gabarito.
- `candidatos.json` — conjuntos e modelos públicos, com gate.
- `amostras_publicas.json` — quatro trechos curtos do GigaVerbo-v3 SFT, só para medir a língua. Não são corpus.
- `scripts/test_sft_ptbr.py` — o teste. Gera `manifesto.json` e `results/ultimo_teste.json`.

## Candidatos

Para SFT, o melhor conjunto aberto em cobertura é o [GigaVerbo-v3 SFT](https://huggingface.co/datasets/Polygl0t/gigaverbo-v3-sft): 2.352.619 exemplos, cerca de 8,47 bilhões de tokens, Apache 2.0, 28 subconjuntos (instrução, matemática, código, ferramenta, formato, resumo, reescrita, tradução, segurança, RAG, contexto longo, agentic), cada um com e sem raciocínio. A amostra lida responde em português, mas vários pedidos são tradução do inglês. Fica em **revisão**, não em treino.

Canarim (CC-BY-NC), o GigaVerbo de pré-treino (licenças misturadas, inclusive desconhecida e Llama 2) e o Carolina (CC-BY-NC-SA, e nem é SFT) ficam **rejeitados** como bloco.

Para "bom em tudo" na bateria publicada com o Tucano 3 (BLUEX, ENEM, OAB, GlobalPIQA, IFEval-PT, GSM8K-PT, HumanEval, EvidenceQuest), em dezembro de 2026:

| Modelo | Instruct | Think | Papel |
| --- | ---: | ---: | --- |
| Qwen3.6-35B-A3B | 81,3 | 88,7 | teto multilíngue, não é o cérebro |
| Tucano3-35B-A3B | 77,6 | 79,7 | melhor adaptado ao português, Apache 2.0, só referência |
| S5-nano | 73,9 | 77,2 | forte no tamanho 4B; conferir licença |
| lumi-4b | 58,6 | — | abaixo |
| AMALIA-9B | 54,1 | — | pt-PT, fora do escopo pt-BR |

Fonte: [Tucano Trem3ndous](https://huggingface.co/blog/Polygl0t/tucano3), 16 de dezembro de 2026. Nenhum desses modelos substitui o gerador próprio.

## Teste

```bash
python3 sft/scripts/test_sft_ptbr.py
```

O teste passa se o rascunho está em pt-BR, cobre todos os eixos, a prova não vazou para o treino, o filtro recusa inglês e licença NC, e nenhum candidato externo está aprovado. Passar o teste **não** autoriza treino.

## Como um item sai do rascunho

Uma pessoa lê o exemplo, confere o fato e muda, nesse item, `review_status` para `aprovado` e `liberado_para_treino` para `true`. O teste de hoje recusa essa marca automática de propósito.
