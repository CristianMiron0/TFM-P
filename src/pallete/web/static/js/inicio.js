import { ALERGENOS, el, pintarPaleta, porId } from "./comun.js";
import { guardar, leer } from "./estado.js";

const formulario = porId("preguntas");
const estado = leer();

porId("alergias").append(...Object.entries(ALERGENOS).map(([codigo, nombre]) =>
  el("label", { class: "opcion" },
    el("input", { type: "checkbox", name: "alergias", value: codigo, checked: estado.alergias.includes(codigo) }),
    el("span", {}, nombre))));
pintarPaleta(porId("paleta"));

formulario.comensales.value = estado.comensales;
formulario.minutos.value = estado.minutos ?? "";
formulario.objetivo.value = estado.objetivo;

formulario.addEventListener("submit", (evento) => {
  evento.preventDefault();
  const respuestas = new FormData(formulario);
  guardar({
    comensales: Number(respuestas.get("comensales")),
    minutos: Number(respuestas.get("minutos")) || null,
    objetivo: respuestas.get("objetivo"),
    alergias: respuestas.getAll("alergias"),
  });
  location.href = "/cesta";
});
