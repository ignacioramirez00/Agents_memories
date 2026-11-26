/* Quiz reutilizable — feedback inmediato + explicación.
 *
 * Uso declarativo (recomendado):
 *   <div class="quiz">
 *     <div class="quiz-q" data-correct="1" data-explain="Por qué la respuesta es esa (admite HTML).">
 *       <p class="quiz-prompt">Pregunta…</p>
 *       <ol class="quiz-options">
 *         <li>Opción A</li><li>Opción B</li><li>Opción C</li><li>Opción D</li>
 *       </ol>
 *     </div>
 *     …
 *   </div>
 *   <script src="../assets/quiz.js"></script>
 *
 *   data-correct es el índice (0-based) de la opción correcta.
 *
 * Uso con JS:
 *   Quiz.render(elemento, [{ prompt: "…", options: ["…"], correct: 2, explain: "…" }]);
 *
 * Al final se muestra la puntuación y un botón para reintentar (retrieval practice).
 */
(function () {
  "use strict";

  function buildQuestion(q, n) {
    const wrap = document.createElement("div");
    wrap.className = "quiz-q";
    wrap.dataset.correct = q.correct;
    wrap.dataset.explain = q.explain || "";
    const p = document.createElement("p");
    p.className = "quiz-prompt";
    p.innerHTML = q.prompt;
    wrap.appendChild(p);
    const ol = document.createElement("ol");
    ol.className = "quiz-options";
    q.options.forEach((o) => { const li = document.createElement("li"); li.innerHTML = o; ol.appendChild(li); });
    wrap.appendChild(ol);
    return wrap;
  }

  function wire(quiz) {
    const questions = Array.from(quiz.querySelectorAll(".quiz-q"));
    let answered = 0, right = 0;
    const score = document.createElement("p");
    score.className = "quiz-score";
    score.hidden = true;
    quiz.appendChild(score);

    questions.forEach((qEl, qi) => {
      const correct = parseInt(qEl.dataset.correct, 10);
      const prompt = qEl.querySelector(".quiz-prompt");
      if (prompt) prompt.dataset.n = qi + 1;
      const items = Array.from(qEl.querySelectorAll(".quiz-options > li"));
      const feedback = document.createElement("div");
      feedback.className = "quiz-feedback";
      feedback.setAttribute("aria-live", "polite");
      qEl.appendChild(feedback);

      const buttons = items.map((li, i) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "quiz-option";
        b.innerHTML = li.innerHTML;
        li.innerHTML = "";
        li.appendChild(b);
        b.addEventListener("click", () => {
          buttons.forEach((x) => (x.disabled = true));
          const ok = i === correct;
          b.classList.add(ok ? "correct" : "wrong");
          buttons[correct].classList.add("correct");
          feedback.innerHTML =
            '<span class="verdict ' + (ok ? "ok" : "no") + '">' + (ok ? "Correcto." : "No exactamente.") + "</span> " +
            (qEl.dataset.explain || "");
          answered++; if (ok) right++;
          if (answered === questions.length) {
            score.hidden = false;
            score.innerHTML = "Resultado: " + right + " de " + questions.length + ".";
            const retry = document.createElement("button");
            retry.type = "button"; retry.className = "quiz-retry"; retry.textContent = "Reintentar";
            retry.addEventListener("click", reset);
            score.appendChild(retry);
          }
        });
        return b;
      });
      qEl._reset = () => {
        buttons.forEach((x) => { x.disabled = false; x.classList.remove("correct", "wrong"); });
        feedback.innerHTML = "";
      };
    });

    function reset() {
      answered = 0; right = 0; score.hidden = true; score.innerHTML = "";
      questions.forEach((q) => q._reset());
      quiz.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function render(container, data) {
    container.classList.add("quiz");
    data.forEach((q, i) => container.appendChild(buildQuestion(q, i)));
    wire(container);
  }

  window.Quiz = { render: render };
  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".quiz").forEach((q) => { if (q.querySelector(".quiz-q")) wire(q); });
  });
})();
