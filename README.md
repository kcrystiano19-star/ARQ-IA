# ARQ IA

Tutor virtual de **Arquitetura de Computadores** com inteligência artificial executada **100% localmente** (sem depender de serviços na nuvem).

---

## 📖 Descrição

O **ARQ IA** é um chatbot educacional que responde dúvidas sobre Arquitetura de Computadores de forma clara e didática, em português. Ele foi construído como projeto de estudo e funciona em duas frentes:

1. **Chat direto com a IA** — o estudante faz perguntas livremente e recebe explicações sobre os assuntos da matéria (processadores, memória, barramentos, registradores etc.).
2. **Consulta às apostilas (RAG)** — o sistema lê os PDFs e TXTs da pasta `documentos` (apostilas da disciplina), divide o conteúdo em trechos, busca os mais relevantes para a pergunta do estudante e os entrega ao modelo como contexto, para que as respostas sejam baseadas no material real da aula.

Toda a inteligência artificial roda localmente através do **LM Studio**, garantindo privacidade, funcionamento offline e sem custos de API.

## 🎯 Finalidade

O objetivo do projeto é ser um **tutor da matéria de Arquitetura de Computadores**:

- Ajudar o estudante a estudar fora da sala de aula, tirando dúvidas a qualquer momento;
- Explicar os conceitos da disciplina de forma simples e didática;
- Permitir estudar **usando as apostilas oficiais da matéria** como fonte, evitando respostas inventadas pela IA;
- Servir como projeto prático de integração entre Flask, LLM local e técnicas de recuperação de informação (RAG).

## ⚙️ Como funciona

### Arquitetura geral

```
Navegador (frontend/)  ──HTTP──▶  server.py (Flask)  ──▶  backend/ia.py  ──▶  LM Studio (modelo Qwen local)
                                        │
                                        └──▶  backend/documentos.py  ──▶  pasta documentos/ (PDFs e TXTs)
```

### Estrutura do projeto

| Arquivo/Pasta | Função |
|---|---|
| `server.py` | Servidor Flask que entrega a interface web e responde às rotas `/perguntar` e `/nova-conversa`. Mantém o histórico da conversa. |
| `backend/ia.py` | Faz a conexão com o LM Studio (API compatível com OpenAI em `http://127.0.0.1:1234/v1`) e envia os prompts ao modelo `qwen3.5-0.8b`. Contém três formas de resposta: simples, com histórico e com documentos (RAG). |
| `backend/documentos.py` | Motor de busca (RAG): lê os arquivos da pasta `documentos`, separa o conteúdo por aulas, divide em blocos, calcula a relevância de cada trecho para a pergunta e devolve os 3 trechos mais úteis. |
| `backend/chat.py` | Versão de chat pelo terminal (protótipo). |
| `app.py` | Script de testes iniciais: chat simples no terminal e testes de leitura de PDF/TXT. |
| `frontend/` | Interface web (HTML, CSS e JavaScript) com área de conversa, botão de nova conversa e seletor de modo de estudo. |
| `documentos/` | Onde ficam as apostilas da disciplina (PDF e TXT) usadas no modo RAG. |

### Fluxo de uma pergunta

1. O estudante digita a pergunta na interface e escolhe o modo de estudo:
   - **💬 Chat normal** — conversa livre com a IA local;
   - **📚 Consultar apostilas (RAG)** — respostas baseadas nos documentos da pasta `documentos`.
2. O frontend envia a pergunta via `POST /perguntar` para o servidor Flask.
3. No modo normal, todo o histórico (até as 10 últimas mensagens) é enviado ao modelo para manter o contexto da conversa.
4. No modo documentos, o sistema busca os trechos mais relevantes das apostilas, monta um prompt com regras de fidelidade ao material (ex.: "não invente citações") e envia ao modelo.
5. O modelo Qwen gera a resposta, que é renderizada no navegador com formatação Markdown básica.

## 🚀 Como rodar

### Pré-requisitos

- **Python 3.10+**
- **LM Studio** instalado ([lmstudio.ai](https://lmstudio.ai))

### Passo 1 — Instalar as dependências

Abra um terminal na raiz do projeto e execute:

```bash
pip install flask openai pypdf
```

### Passo 2 — Preparar o LM Studio

1. Abra o **LM Studio**;
2. Baixe e carregue o modelo **Qwen** (ex.: `qwen3.5-0.8b`) — pode ser outro modelo, se alterar a constante `MODELO` em `backend/ia.py`;
3. Vá na aba **Developer/Local Server** e inicie o servidor local na porta **1234** (endereço `http://127.0.0.1:1234`).

### Passo 3 — Adicionar as apostilas (opcional, para o modo RAG)

Coloque os arquivos de apostila da disciplina (PDF ou TXT) na pasta `documentos/`. Sem eles, use o modo **Chat normal**.

### Passo 4 — Iniciar o servidor

```bash
python server.py
```

### Passo 5 — Acessar no navegador

Abra:

```
http://localhost:5000
```

Pronto! Escolha o modo de estudo, faça sua pergunta e estude com o tutor. Para encerrar, use `Ctrl+C` no terminal.

---

## 💡 Observações

- O **LM Studio precisa estar aberto com o servidor ativo**, senão o backend exibirá o erro *"Verifique se o LM Studio está aberto e se o modelo está carregado"*.
- O histórico da conversa é mantido em memória; o botão **+ Nova conversa** o limpa.
- Como o modelo roda localmente, a velocidade das respostas depende do hardware da máquina.

