# Decisões Arquiteturais - Nola God Level Challenge

## 1. Escolha da Stack: Python + Streamlit

**Decisão:** Utilizar Python como linguagem única para todo o projeto, empregando Streamlit para atuar simultaneamente como back-end e front-end.

**Contexto:**
* Minha força principal é o back-end com Python.
* Minha experiência com frameworks de front-end (React, Vue) é limitada.
* O prazo de entrega é curto (03/11).
* A avaliação foca em "resolver a dor do usuário" e "pensamento arquitetural", não em uma stack específica.

**Trade-offs (Prós e Contras):**

* **Prós:**
    * **Velocidade de Desenvolvimento:** Permite a criação de uma interface de análise de dados interativa em poucas horas, não dias.
    * **Foco na Força:** Alavanca minha experiência em Python.
    * **Atende ao Requisito:** Permite criar "dashboards personalizados sem código" (como uma pivot table) de forma direta.
    * **Performance:** A performance de query já foi validada (< 720ms), então o Streamlit apenas consumirá uma fonte de dados rápida.

* **Contras:**
    * **Menor Controle de UI:** O Streamlit oferece menos controle sobre o design "pixel-perfect" do que o React/CSS. A solução será "funcional e moderna", mas não um design de UI customizado.

**Conclusão:** Esta é a arquitetura de menor risco e maior valor agregado, permitindo focar na entrega de *insights* para a usuária "Maria" dentro do prazo.