import { el, pintarCesta, porId } from "./comun.js";
import { guardar, leer } from "./estado.js";

function pintar() {
  const { semana } = leer();
  porId("elegidas").replaceChildren(...semana.map((receta) => el("li", {},
    el("div", { class: "crece" },
      el("a", { href: `/recetas/${receta.receta_id}` }, receta.titulo), el("small", {}, `${receta.minutos} min`)),
    el("button", {
      type: "button", class: "discreto", "aria-label": `Quitar ${receta.titulo}`,
      onclick: () => {
        guardar({ semana: semana.filter((otra) => otra.receta_id !== receta.receta_id) });
        pintar();
      },
    }, "Quitar"))));
  porId("semana-vacia").hidden = semana.length > 0;
  pintarCesta(pintar);
}

pintar();
