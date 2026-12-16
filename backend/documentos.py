
# documentos.py
# Responsável pela leitura e busca inteligente em arquivos PDF e TXT.

from pathlib import Path
from pypdf import PdfReader
import re
import unicodedata

# Localização da pasta de documentos
PASTA_DOCUMENTOS = Path(__file__).resolve().parent.parent / "documentos"

def normalizar_texto(texto):
    """Converte o texto para minúsculas e remove acentos."""

    texto = texto.lower()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )

    return texto

def extrair_palavras(texto):
    """Extrai palavras para facilitar a comparação."""

    texto = normalizar_texto(texto)

    return re.findall(r"\b[a-z0-9]+\b", texto)


# Lê o conteúdo de um arquivo PDF
def ler_pdf(caminho):

    leitor = PdfReader(caminho)

    paginas = []

    for numero, pagina in enumerate(leitor.pages, start=1):

        conteudo = pagina.extract_text()

        if conteudo:

            # Normaliza as quebras de linha
            conteudo = conteudo.replace("\r\n", "\n")
            conteudo = conteudo.replace("\r", "\n")

            # Remove espaços excessivos
            linhas = [
                linha.strip()
                for linha in conteudo.split("\n")
                if linha.strip()
            ]

            conteudo_limpo = "\n".join(linhas)

            paginas.append(
                f"\n--- Página {numero} ---\n"
                f"{conteudo_limpo}"
            )

    return "\n".join(paginas)

def ler_txt(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return arquivo.read()

def ler_documento(nome_arquivo):
    caminho = PASTA_DOCUMENTOS / nome_arquivo

    if not caminho.exists():
        raise FileNotFoundError("Documento não encontrado.")

    extensao = caminho.suffix.lower()

    if extensao == ".pdf":
        return ler_pdf(caminho)

    elif extensao == ".txt":
        return ler_txt(caminho)

    else:
        raise ValueError("Formato não suportado. Utilize PDF ou TXT.")



# Separa o conteúdo da apostila por aulas
def separar_aulas(texto):

    # Identifica títulos reais, seguidos de Objetivos
    padrao = (
        r"(?m)^(Aula\s+\d+\s*[–-][^\n]*"
        r"(?:\n(?!Objetivos)[^\n]+)?)\nObjetivos$"
    )

    ocorrencias = list(re.finditer(padrao, texto))

    aulas = {}

    for indice, ocorrencia in enumerate(ocorrencias):

        inicio = ocorrencia.start()

        if indice + 1 < len(ocorrencias):
            fim = ocorrencias[indice + 1].start()
        else:
            fim = len(texto)

        titulo = ocorrencia.group(1).replace("\n", " ")

        conteudo = texto[inicio:fim].strip()

        aulas[titulo] = conteudo

    return aulas



# Divide o texto preservando parágrafos e frases
def dividir_texto(texto, tamanho=180, sobreposicao=40):

    if tamanho <= 0 or sobreposicao < 0 or sobreposicao >= tamanho:
        raise ValueError("Tamanho ou sobreposição inválidos.")

    paragrafos = [
        paragrafo.strip()
        for paragrafo in texto.split("\n")
        if paragrafo.strip()
    ]

    blocos = []
    bloco_atual = []

    # Identifica marcadores comuns de exercícios
    marcadores_exercicios = [
        "faça o relacionamento a seguir",
        "responda às questões",
        "responda as questões",
        "marque a alternativa correta",
        "assinale a alternativa correta",
        "exercícios",
        "atividade proposta",
        "atividades propostas"
    ]

    for paragrafo in paragrafos:

        paragrafo_minusculo = paragrafo.lower()

        # Detecta o início de um exercício
        eh_exercicio = any(
            marcador in paragrafo_minusculo
            for marcador in marcadores_exercicios
        )

        # Finaliza o bloco teórico antes do exercício
        if eh_exercicio and bloco_atual:

            blocos.append(" ".join(bloco_atual))
            bloco_atual = []

        palavras = paragrafo.split()

        if len(palavras) > tamanho:
            frases = re.split(r'(?<=[.!?])\s+', paragrafo)
        else:
            frases = [paragrafo]

        for frase in frases:

            palavras_frase = frase.split()

            if not palavras_frase:
                continue

            if len(palavras_frase) > tamanho:

                if bloco_atual:
                    blocos.append(" ".join(bloco_atual))
                    bloco_atual = []

                passo = tamanho - sobreposicao

                for inicio in range(0, len(palavras_frase), passo):

                    trecho = palavras_frase[inicio:inicio + tamanho]

                    if trecho:
                        blocos.append(" ".join(trecho))

                continue

            if len(bloco_atual) + len(palavras_frase) > tamanho:

                if bloco_atual:
                    blocos.append(" ".join(bloco_atual))

                bloco_atual = bloco_atual[-sobreposicao:] if sobreposicao else []

            bloco_atual.extend(palavras_frase)

    if bloco_atual:
        blocos.append(" ".join(bloco_atual))

    return blocos


# Calcula a semelhança entre dois trechos
def calcular_semelhanca(trecho_a, trecho_b):

    palavras_a = set(extrair_palavras(trecho_a))
    palavras_b = set(extrair_palavras(trecho_b))

    if not palavras_a or not palavras_b:
        return 0

    intersecao = palavras_a & palavras_b
    uniao = palavras_a | palavras_b

    return len(intersecao) / len(uniao)

# Identifica características de explicações teóricas
def avaliar_conteudo_teorico(trecho):

    texto = normalizar_texto(trecho)

    indicadores = [
        "ou seja",
        "isso quer dizer",
        "consiste em",
        "caracteriza",
        "tem como funcao",
        "responsavel por",
        "e utilizada para",
        "e utilizado para",
        "significa que"
    ]

    bonus = sum(
        0.5 for indicador in indicadores
        if indicador in texto
    )

    # Penaliza trechos com características de exercícios
    quantidade_interrogacoes = texto.count("?")

    penalidade = min(quantidade_interrogacoes * 0.5, 2)

    return bonus - penalidade

# Busca inteligente nos documentos
def buscar_nos_documentos(pergunta, quantidade=3):

    resultados = []

    if quantidade <= 0:
        return resultados

    arquivos = list(PASTA_DOCUMENTOS.glob("*.pdf"))
    arquivos += list(PASTA_DOCUMENTOS.glob("*.txt"))

    palavras_ignoradas = {
        "a", "o", "as", "os", "de", "da", "do",
        "das", "dos", "e", "em", "um", "uma",
        "qual", "quais", "como", "que", "para",
        "com", "no", "na", "nos", "nas", "por",
        "sobre", "se", "sua", "seu", "suas",
        "seus", "ao", "aos", "e", "ser", "foi",
        "tem", "ter", "sao", "funcao"
    }

    palavras_pergunta = set(extrair_palavras(pergunta))

    palavras_pergunta -= palavras_ignoradas

    if not palavras_pergunta:
        return resultados

    for arquivo in arquivos:
        try:
            texto = ler_documento(arquivo.name)

            aulas = separar_aulas(texto)

            for nome_aula, conteudo_aula in aulas.items():

                trechos = dividir_texto(conteudo_aula)

                for trecho in trechos:

                    palavras_trecho = extrair_palavras(trecho)
                    conjunto_trecho = set(palavras_trecho)

                    encontradas = palavras_pergunta & conjunto_trecho

                    if encontradas:

                        cobertura = (
                            len(encontradas) / len(palavras_pergunta)
                        )

                        frequencia = sum(
                            palavras_trecho.count(palavra)
                            for palavra in encontradas
                        )

                        pontuacao = (
                            cobertura * 10
                            + min(frequencia, 10) * 0.2
                            + avaliar_conteudo_teorico(trecho)
                        )

                        resultados.append({
                            "arquivo": arquivo.name,
                            "aula": nome_aula,
                            "trecho": trecho,
                            "pontuacao": pontuacao
                        })

        except Exception as erro:
            print(f"Erro ao ler {arquivo.name}: {erro}")

    # Ordena pela maior pontuação
    resultados.sort(
        key=lambda item: item["pontuacao"],
        reverse=True
    )

    # Seleciona trechos diferentes entre si
    selecionados = []

    for candidato in resultados:

        muito_parecido = False

        for selecionado in selecionados:

            semelhanca = calcular_semelhanca(
                candidato["trecho"],
                selecionado["trecho"]
            )

            if semelhanca >= 0.70:
                muito_parecido = True
                break

        if not muito_parecido:
            selecionados.append(candidato)

        if len(selecionados) >= quantidade:
            break

    return selecionados