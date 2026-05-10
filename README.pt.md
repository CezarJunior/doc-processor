[English](./README.md) · **Português**

# Processador Autônomo de Documentos

Projeto de portfólio de nível sênior demonstrando um **workflow stateful com LangGraph** que classifica, extrai entidades, resume e analisa documentos usando serviços gratuitos de IA — Groq (LLM) e embeddings locais da HuggingFace.

## Arquitetura

```
                    ┌─────────────────────────────────────────┐
                    │       Máquina de Estados LangGraph       │
                    │                                          │
  Documento ─────►  │  [Classificador]  (Groq LLM)            │
  (txt/pdf/docx)    │         │                               │
                    │         ▼                               │
                    │  [Extrator]       (Groq LLM)            │
                    │         │                               │
                    │         ▼                               │
                    │  [Sumarizador]    (LlamaIndex)          │
                    │         │                               │
                    │         ▼                               │
                    │   [Roteador]  ─────────────────────┐   │
                    │                                    │   │
                    │  ┌──────────────────────────────┐  │   │
                    │  │      Agentes Especialistas    │◄─┘   │
                    │  │  Contrato  Fatura  Relatório  │      │
                    │  │  E-mail   Currículo           │      │
                    │  └──────────────┬────────────────┘      │
                    │                 ▼                        │
                    │          [Finalizador]                   │
                    └─────────────────────────────────────────┘
                                      │
                                      ▼
                         Relatório estruturado em Markdown
```

## Funcionalidades

| Funcionalidade | Detalhe |
|----------------|---------|
| Tipos de documento | Contrato, Fatura, Relatório, E-mail, Currículo |
| Provedor LLM | Groq (gratuito) — `llama-3.3-70b-versatile` |
| Embeddings | Local HuggingFace — `BAAI/bge-small-en-v1.5` |
| Sumarização | LlamaIndex `SummaryIndex` (em memória, sem FAISS) |
| Orquestração | LangGraph `StateGraph` com roteamento condicional |
| Interface | Gradio 5 — 2 abas: Processar + Histórico |
| Extração de entidades | Schema por tipo com fallback regex |
| Degradação graciosa | Mensagem clara se GROQ_API_KEY ausente |

## Início Rápido

```bash
# 1. Clonar o repositório
git clone https://github.com/yourusername/doc-processor
cd doc-processor

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar sua chave Groq gratuita (https://console.groq.com)
cp .env.example .env
# Edite o .env e defina GROQ_API_KEY=sua_chave_aqui

# 4. Executar o app
python app.py
# Abra http://localhost:7860
```

## Estrutura do Projeto

```
doc-processor/
├── app.py                          # Interface Gradio 5 (2 abas)
├── requirements.txt
├── src/
│   ├── config.py                   # Constantes, EXTRACTION_SCHEMA
│   ├── graph/
│   │   ├── state.py                # DocumentState TypedDict
│   │   └── doc_graph.py            # LangGraph StateGraph
│   ├── nodes/
│   │   ├── classifier.py           # Classificação via Groq
│   │   ├── extractor.py            # Extração de entidades via Groq
│   │   ├── summarizer.py           # Nó de sumarização LlamaIndex
│   │   └── specialists/
│   │       ├── contract_agent.py   # Análise de risco, score de completude
│   │       ├── invoice_agent.py    # Validação, detecção de atraso
│   │       ├── report_agent.py     # KPIs, achados, recomendações
│   │       ├── email_agent.py      # Intenção, prioridade, ações
│   │       └── resume_agent.py     # Score de fit, pontos fortes/lacunas
│   ├── knowledge/
│   │   └── summarizer_engine.py    # Wrapper LlamaIndex SummaryIndex
│   └── utils/
│       └── formatters.py           # Montagem do relatório em Markdown
├── data/samples/                   # 5 documentos de exemplo realistas
├── tests/                          # 12 testes pytest (LLM mockado)
└── notebooks/
    └── 01_document_processing.ipynb
```

## Como Cada Nó Funciona

### Classificador
Envia os primeiros 1.000 caracteres para o Groq com um prompt JSON estrito. Analisa a resposta para `type` e `confidence`. Usa extração por regex como fallback. Padrão: `"report"` para tipos não reconhecidos.

### Extrator
Usa o dicionário `EXTRACTION_SCHEMA` para saber quais campos extrair por tipo de documento. Envia o documento completo + lista de campos para o Groq. Analisa a resposta JSON com fallback regex.

### Sumarizador (LlamaIndex)
Cria um `SummaryIndex` em memória a partir do texto do documento, depois consulta com modo `tree_summarize`. Não requer vector store nem FAISS. Faz fallback para sumarização direta via Groq se o LlamaIndex falhar.

### Agentes Especialistas
Cada agente lê o dicionário `entities` do estado e produz uma análise em Markdown estruturado. Sem chamadas adicionais ao LLM — formatação determinística com lógica de negócio (detecção de atraso, alertas de risco, score de fit).

### Finalizador
Monta o relatório completo usando `format_final_report()` de `src/utils/formatters.py`.

## Exemplos de Saída

### Contrato
```markdown
## Contract Analysis
**Parties:** TechCorp Ltd & DataSolutions Inc
**Term:** 2024-01-15 → 2025-01-14
**Value:** USD $50,000
**Risk Flags:**
- ✅ Nenhum risco maior identificado
**Completeness Score:** 10/10
```

### E-mail
```markdown
## Email Analysis
**From → To:** Amanda Foster → David Nguyen
**Intent:** 📋 Request
**Priority:** 🟡 Medium
**Action Items:**
- [ ] Enviar Gantt atualizado até 5 de novembro
- [ ] Confirmar decisão de migração até 31 de outubro
```

## Docker

```bash
docker build -t doc-processor .
docker run -p 7860:7860 -e GROQ_API_KEY=sua_chave doc-processor
```

## Comandos Make

```bash
make install   # pip install -r requirements.txt
make app       # python app.py
make test      # pytest tests/ -v
make clean     # remove __pycache__, arquivos .pyc
```

## Stack Tecnológica

- **LangGraph** — workflow multi-nó stateful com roteamento condicional
- **LangChain + Groq** — inferência LLM gratuita (modelo 70B)
- **LlamaIndex** — sumarização de documentos em memória
- **HuggingFace Sentence Transformers** — embeddings locais (sem custo de API)
- **Gradio 5** — interface moderna e reativa
- **Pydantic v2** — validação de dados
- **pytest** — 12 testes unitários com LLM mockado

## Licença

MIT
