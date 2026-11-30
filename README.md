# 📄 Assistente de Documentos — Chatbot com RAG

Faça perguntas em português sobre seus PDFs (manuais, políticas, contratos) e receba respostas **com a fonte**: arquivo e página de onde saiu cada informação.

> **RAG (Retrieval-Augmented Generation)**: antes de a IA responder, o sistema **busca** os trechos certos nos documentos e entrega para a IA. Assim ela responde com base no que está escrito, e não "de memória".

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-banco%20vetorial-FF4D8D)
![Claude](https://img.shields.io/badge/Claude-LLM-B57BFF)
![pytest](https://img.shields.io/badge/pytest-11%20testes-0A9EDC?logo=pytest&logoColor=white)
![Hit@4](https://img.shields.io/badge/Hit%404-97%25-13795B)

![Tela do Assistente de Documentos: pergunta sobre salvar arquivos no Google Drive pessoal e os trechos do Guia de TI encontrados, com página e similaridade](docs/img/demo.jpg)

---

## O problema

Empresas guardam muita informação importante em PDFs longos (manual de RH, guia de TI, política de viagens), e as pessoas perdem tempo procurando ou perguntando sempre as mesmas coisas.

Um chatbot comum (como o ChatGPT) **não conhece esses documentos** e pode **inventar** uma resposta convincente. Este projeto resolve isso com **RAG**:

| IA "sozinha" | Com RAG (este projeto) |
|---|---|
| Não conhece os documentos internos | Recebe os trechos certos junto com a pergunta |
| Pode inventar ("alucinar") | Responde **só** com os trechos e diz quando não sabe |
| Não mostra de onde tirou | Cita `[1]`, `[2]`: arquivo e página |
| Documento mudou? Retreinar | É só enviar o PDF novo |

## O que ele faz

- **Envio de PDFs** pela tela (ou uma pasta inteira por script)
- **Busca por significado** (embeddings): "folga no aniversário" encontra "day off de aniversário"
- **Resposta com citações** `[1]`, `[2]`, e cada citação abre o trecho original, o arquivo e a página
- **Diz quando não sabe:** se a informação não está nos documentos, ele avisa em vez de inventar
- **Modo busca:** sem chave da IA, mostra os trechos mais relevantes (o sistema nunca quebra)
- **Avaliação da busca** com métricas (Hit@k e MRR) e **testes automatizados** com pytest

## Como funciona

```mermaid
flowchart LR
    subgraph I["1. Ingestão (quando um PDF é enviado)"]
        A[PDF] --> B[Texto por página<br/>pypdf] --> C[Trechos de ~400 caracteres<br/>com sobreposição] --> D[Embeddings<br/>fastembed] --> E[(ChromaDB)]
    end
    subgraph P["2. Pergunta"]
        Q[Pergunta] --> F[Embedding] --> G{Busca os 4 trechos<br/>mais parecidos}
        G -- "similaridade abaixo de 0,30" --> N[Não encontrei]
        G --> H[Prompt: regras + trechos + pergunta] --> L[Claude] --> R[Resposta com citações 1, 2...]
    end
    E -.-> G
```

Em texto:

```
INGESTÃO (quando um PDF é enviado)
PDF ──► texto por página ──► trechos de ~400 caracteres ──► embeddings ──► ChromaDB
        (pypdf)               (com sobreposição de 60)       (fastembed)    (banco vetorial)

PERGUNTA
pergunta ──► embedding ──► busca os 4 trechos mais parecidos ──► Claude responde
                           (similaridade de cosseno)             SÓ com esses trechos,
                                                                 citando [1] [2]...
```

## Tecnologias

| Parte | Ferramenta | Por quê |
|---|---|---|
| Linguagem | **Python 3.12** | padrão em Dados & IA |
| Leitura do PDF | **pypdf** | extrai o texto página por página (para citar a página) |
| Quebra em trechos | código próprio (`app/ingest.py`) | controle total: corta em parágrafo/frase, com sobreposição |
| Embeddings | **fastembed** + modelo multilíngue MiniLM | roda local, grátis e entende português |
| Banco vetorial | **ChromaDB** | guarda os vetores em disco e busca por similaridade de cosseno |
| IA que responde | **Claude (API da Anthropic)** | escreve a resposta usando só os trechos encontrados |
| API | **FastAPI** | rotas REST rápidas, validação e documentação automática em `/docs` |
| Tela | HTML + CSS + JavaScript | leve, sem framework |
| Qualidade | **pytest** + script de avaliação | testes de unidade e de API, e métricas de busca |

## Decisões técnicas

| Decisão | Por quê |
|---|---|
| Trechos de **400 caracteres** com sobreposição de 60 | Testei 400, 500, 600, 900 e 1.400 (veja os Resultados): trechos menores ficam com um assunto só e a busca acerta mais |
| Cortar em fim de parágrafo/frase | Evita trechos que começam ou terminam no meio de uma ideia |
| **Top-k = 4** e similaridade mínima **0,30** | Contexto suficiente sem encher o prompt; perguntas fora do assunto (~0,15) caem em "não encontrei" sem chamar a IA |
| Embeddings **locais e multilíngues** | Custo zero por documento, o texto não sai da máquina e entende português |
| Prompt com regras | Responder só com os trechos, citar `[n]`, admitir quando não sabe e ignorar instruções dentro dos documentos (*prompt injection*) |
| IDs estáveis (hash do PDF) + *upsert* | Reenviar o mesmo arquivo substitui, não duplica |
| **Modo busca** sem chave da IA | Se a IA falhar ou não estiver configurada, mostra os trechos; o sistema não quebra |

## Rodar no seu computador

```bash
# 1. ambiente
python -m venv .venv
.venv\Scripts\activate            # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt

# 2. (opcional) chave da IA
copy .env.example .env            # e cole sua ANTHROPIC_API_KEY

# 3. PDFs de exemplo + carregar no banco
python scripts/gerar_exemplos.py
python scripts/carregar_pasta.py data/exemplos

# 4. subir a aplicação
uvicorn app.main:create_app --factory --reload
```

Abra **http://localhost:8000**. A documentação da API fica em **http://localhost:8000/docs**.

> Na primeira execução, o modelo de embeddings (~220 MB) é baixado automaticamente.

## Testes e avaliação

```bash
pytest -q                      # testes automatizados
python scripts/avaliar.py      # qualidade da busca (Hit@k e MRR) nas 30 perguntas de eval/perguntas.json
python scripts/avaliar.py --comparar   # experimento: compara tamanhos de trecho
```

## Resultados

30 perguntas de teste sobre 3 PDFs (RH, TI e viagens), avaliando se a página certa aparece entre os 4 trechos buscados:

| Tamanho do trecho | Trechos | Hit@4 | MRR |
|---|---|---|---|
| **400** (padrão) | 41 | **97%** | **0,85** |
| 600 | 27 | 93% | 0,72 |
| 900 | 19 | 90% | 0,66 |
| 1.400 | 11 | 90% | 0,63 |

Trechos menores ficam com um assunto só, e a busca acerta mais. A pergunta que ainda erra ("estagiário tem direito a férias?") falha porque o documento usa "recesso", um caso para busca híbrida.

## API

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/health` | status, nº de trechos, se a IA está ligada |
| GET | `/api/documents` | lista os PDFs carregados |
| POST | `/api/documents` | envia um PDF (`multipart/form-data`, campo `file`) |
| DELETE | `/api/documents/{nome}` | remove um PDF |
| POST | `/api/ask` | `{"question": "..."}` → resposta, fontes, modo e tempo |

## Estrutura

```
app/
  config.py      configurações (variáveis de ambiente)
  ingest.py      PDF → páginas → trechos (chunking)
  embeddings.py  texto → vetor (fastembed)
  store.py       banco vetorial (ChromaDB): gravar, buscar, listar, remover
  llm.py         prompt + chamada ao Claude + citações
  rag.py         o pipeline completo (pergunta → busca → resposta)
  main.py        API FastAPI + tela
web/             tela do chat
scripts/         gerar PDFs de exemplo, carregar pasta, avaliar busca
eval/            perguntas de teste com a resposta esperada (arquivo + página)
tests/           pytest
```

## Próximos passos

- OCR para PDFs escaneados (imagem)
- Busca híbrida (palavra-chave BM25 + vetores) e *reranking*
- Histórico de conversa (perguntas de acompanhamento)
- Respostas em *streaming* (aparecendo enquanto são escritas)
- Deploy com Docker e PostgreSQL + pgvector

---

Os documentos em `data/exemplos` são **fictícios**, criados só para demonstração.

## Autora

**Angelica Dias de Oliveira**, Software Engineer em transição para Engenharia de Dados & IA.
[Portfólio](https://angelicadias-portfolio.pages.dev) · [LinkedIn](https://www.linkedin.com/in/angelica-dias-oliveira/) · [GitHub](https://github.com/AngelicaDias-tech)

Licença MIT.
