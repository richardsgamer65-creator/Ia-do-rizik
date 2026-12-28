# Requisitos de uma IA Avançada e Base de Conhecimento para HARUNEXA / Projeto Próprio

**Data:** 2026-12-27  
**Objetivo:** Compilar o que uma IA avançada precisa ter e organizar conhecimento alinhado ao projeto HARUNEXA (cérebro central próprio, pt-BR, corpus com direitos claros, revisão individual, sem fallback externo).

Este documento é uma base de referência para expansão do conhecimento, RAG, treinamento e arquitetura. Não autoriza treino automaticamente — toda inclusão de dados exige o gate de direitos e revisão humana.

## 1. O que uma IA avançada precisa ter

### Arquitetura
- Transformer decoder-only (causal) com RoPE, RMSNorm, SwiGLU.
- Attention eficiente (GQA, MLA ou variantes).
- Opção de Mixture-of-Experts (MoE) para mais capacidade com custo de inferência controlado.
- Tokenizer próprio ou bem adaptado ao português brasileiro (BPE versionado + fallback bytes UTF-8).
- Contexto longo + KV-cache eficiente.
- Módulos auxiliares (RAG, visão, áudio) que entregam evidências estruturadas ao cérebro central — nunca o substituem.

### Dados e Pipeline
- **Pré-treino:** corpus massivo, diverso, de alta qualidade e com proveniência por documento.
- **Pós-treino:** SFT (instruções), alinhamento (preferências/DPO), e se possível traces de raciocínio.
- Composição balanceada: literatura, ciência, notícias, conversas, código, documentos oficiais, cultura brasileira.
- Gate obrigatório: manifesto, hashes SHA-256, licença, revisão humana individual.
- Avaliação contínua: perplexidade, factualidade, instruções pt-BR, regressões, abstenção quando falta evidência.

### Capacidades essenciais
1. **Raciocínio** — chain-of-thought, planejamento, decomposição de tarefas.
2. **Memória** — curta (contexto), média (sessão), longa (RAG com proveniência e citações).
3. **Recuperação (RAG)** — híbrida (semântica + lexical), reranking, abstenção, citações.
4. **Ferramentas e controle** — tool calling, políticas, segurança.
5. **Monitoramento** — estado interno, adaptação de tom, rastreamento de interação.
6. **Multimodal** — visão e áudio como auxiliares.
7. **Alinhamento** — factualidade, recusa quando necessário, rastreabilidade.

## 2. Domínios de conhecimento prioritários (pt-BR)

- **Língua e cultura:** gramática, literatura brasileira (Machado de Assis e outros em domínio público), sotaques, expressões, história do Brasil.
- **Documentos oficiais e jurídicos:** Constituição, LGPD, LAI, legislação federal (uso preferencial em RAG com citação).
- **Ciência e educação:** STEM, educação básica, referências verificáveis.
- **Conversacional:** diálogos naturais em português brasileiro, instruções, respostas claras e úteis.
- **Raciocínio e ferramentas:** matemática, lógica, uso de ferramentas, planejamento.

## 3. Fontes alinhadas ao gate de direitos

Priorizar:
- Domínio público verificável (Project Gutenberg, obras clássicas brasileiras).
- Corpora com proveniência por documento e licença clara (Carolina, GigaVerbo/Tucano após revisão, ptbr-wiki, Portuguese-PD).
- Dados estruturados CC0 (Wikidata, metadados OpenAlex).
- Documentos oficiais públicos (após auditoria de privacidade).

Evitar ou manter em HOLD:
- Agregados sem rastreio individual de licença/origem.
- Qualquer dado sem revisão humana e manifesto.

## 4. Próximos passos recomendados

1. Expandir a biblioteca de conhecimento com documentos revisados (literatura + oficiais + ciência).
2. Implementar RAG local com proveniência e citações.
3. Continuar SFT em pt-BR apenas com diálogos aprovados.
4. Avaliação independente de factualidade, instruções e raciocínio antes de qualquer uso conversacional amplo.
5. Manter o modelo próprio como único gerador central — sem fallback externo.

---

Documento gerado para o projeto próprio de IA. Pode ser copiado para o repositório principal HARUNEXA quando houver acesso de escrita.
