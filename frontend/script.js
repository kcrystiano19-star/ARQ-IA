const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat-button");
const responseMode = document.getElementById("response-mode");


// Seleção do modo de resposta
const modeCards = document.querySelectorAll(".mode-card");

modeCards.forEach(card => {

    card.addEventListener("click", function() {

        // Remove a seleção anterior
        modeCards.forEach(item => {
            item.classList.remove("active");
        });

        // Destaca o modo escolhido
        this.classList.add("active");

        // Atualiza o valor utilizado pelo servidor
        responseMode.value = this.dataset.mode;

    });

});

// Converte Markdown básico em HTML seguro
function formatarMarkdown(texto) {

    function escaparHTML(valor) {
        return valor
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    const linhas = escaparHTML(texto).split("\n");
    const resultado = [];

    let paragrafo = [];
    let lista = null;
    let codigo = false;
    let conteudoCodigo = [];

    function finalizarParagrafo() {
        if (paragrafo.length) {
            resultado.push(
                "<p>" + formatarTexto(paragrafo.join(" ")) + "</p>"
            );
            paragrafo = [];
        }
    }

    function finalizarLista() {
        if (lista) {
            resultado.push(`</${lista}>`);
            lista = null;
        }
    }

    function formatarTexto(texto) {
        return texto
            .replace(/`([^`]+)`/g, "<code>$1</code>")
            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
            .replace(/\*(.*?)\*/g, "<em>$1</em>");
    }

    for (const linha of linhas) {

        if (linha.trim().startsWith("```")) {
            finalizarParagrafo();
            finalizarLista();

            if (!codigo) {
                codigo = true;
                conteudoCodigo = [];
            } else {
                resultado.push(
                    "<pre><code>" +
                    conteudoCodigo.join("\n") +
                    "</code></pre>"
                );
                codigo = false;
            }

            continue;
        }

        if (codigo) {
            conteudoCodigo.push(linha);
            continue;
        }

        const titulo = linha.match(/^(#{1,3})\s+(.+)$/);

        if (titulo) {
            finalizarParagrafo();
            finalizarLista();

            const nivel = titulo[1].length;

            resultado.push(
                `<h${nivel}>${formatarTexto(titulo[2])}</h${nivel}>`
            );

            continue;
        }

        if (/^\s*[-*]\s+/.test(linha)) {
            finalizarParagrafo();

            if (lista !== "ul") {
                finalizarLista();
                resultado.push("<ul>");
                lista = "ul";
            }

            resultado.push(
                "<li>" +
                formatarTexto(linha.replace(/^\s*[-*]\s+/, "")) +
                "</li>"
            );

            continue;
        }

        if (/^\s*\d+\.\s+/.test(linha)) {
            finalizarParagrafo();

            if (lista !== "ol") {
                finalizarLista();
                resultado.push("<ol>");
                lista = "ol";
            }

            resultado.push(
                "<li>" +
                formatarTexto(linha.replace(/^\s*\d+\.\s+/, "")) +
                "</li>"
            );

            continue;
        }

        if (!linha.trim()) {
            finalizarParagrafo();
            finalizarLista();
            continue;
        }

        finalizarLista();
        paragrafo.push(linha);
    }

    finalizarParagrafo();
    finalizarLista();

    if (codigo) {
        resultado.push(
            "<pre><code>" +
            conteudoCodigo.join("\n") +
            "</code></pre>"
        );
    }

    return resultado.join("");
}


// Adiciona uma mensagem na tela
function adicionarMensagem(remetente, texto) {
    const message = document.createElement("div");

    message.classList.add("message", remetente);

    const label = document.createElement("div");
    label.classList.add("message-label");

    label.textContent = remetente === "user" ? "VOCÊ" : "ARQ IA";

    const content = document.createElement("div");
    content.classList.add("message-content");

   if (remetente === "assistant") {
    content.innerHTML = formatarMarkdown(texto);
} else {
    content.textContent = texto;
}

    message.appendChild(label);
    message.appendChild(content);

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return message;
}


// Envia a pergunta para o servidor Python
chatForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const pergunta = userInput.value.trim();

    if (!pergunta) {
        return;
    }

    // Identifica o modo selecionado
    const usarDocumentos = responseMode.value === "documentos";

    adicionarMensagem("user", pergunta);

    userInput.value = "";

    sendButton.disabled = true;
    sendButton.textContent = "Aguarde...";

    const mensagemCarregando = adicionarMensagem(
        "assistant",
        "Estou pensando..."
    );

    const conteudoCarregando = mensagemCarregando.querySelector(
        ".message-content"
    );

    conteudoCarregando.innerHTML = `
        Estou pensando...
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    try {
        const resposta = await fetch("/perguntar", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                pergunta: pergunta,
                usar_documentos: usarDocumentos
            })
        });

        const dados = await resposta.json();
        
        console.log("RESPOSTA RECEBIDA DO SERVIDOR:", dados);
        
        mensagemCarregando.remove();

        if (!resposta.ok) {
            adicionarMensagem(
                "assistant",
                dados.erro || "Ocorreu um erro ao consultar a IA."
            );

            return;
        }

        adicionarMensagem("assistant", dados.resposta);

    } catch (erro) {
        mensagemCarregando.remove();

        adicionarMensagem(
            "assistant",
            "Não foi possível conectar ao servidor. Verifique se ele está funcionando."
        );

        console.error("Erro:", erro);

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Enviar ➤";
        userInput.focus();
    }
});


// Inicia uma nova conversa
newChatButton.addEventListener("click", async function() {
    try {
        const resposta = await fetch("/nova-conversa", {
            method: "POST"
        });

        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(
                dados.erro || "Não foi possível iniciar uma nova conversa."
            );
        }

        // Limpa as mensagens da tela
        chatMessages.innerHTML = "";

        // Adiciona a mensagem inicial
        adicionarMensagem(
            "assistant",
            "Olá! Como posso ajudar nos seus estudos hoje?"
        );

        userInput.focus();

    } catch (erro) {
        alert("Erro ao iniciar nova conversa: " + erro.message);
    }
});
