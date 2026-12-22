import { buscarGrupo, el, nombresAlergenos, numero, pedir, porId } from "./comun.js";
import { alimentosDisponibles, leer } from "./estado.js";

const { minutos, alergias, objetivo, cesta } = leer();
const alimentos = alimentosDisponibles();
const grupos = [...new Set(cesta.map((a) => a.grupo).filter(Boolean))];

function tarjeta(receta) {
  const total = receta.tengo.length + receta.faltan.length;
  const nuevos = [...new Set(receta.grupos_nuevos.map(buscarGrupo).filter(Boolean))];
  return el("li", {},
    el("h2", {}, el("a", { href: `/recetas/${receta.receta_id}` }, receta.titulo)),
    el("p", {}, `${receta.minutos} min`, receta.kcal_racion ? ` · ${numero(receta.kcal_racion)} kcal por ración` : ""),
    el("p", {}, el("strong", {}, `Tienes ${receta.tengo.length} de ${total}`)),
    el("p", { class: "faltan" }, receta.faltan.length ? `Te falta: ${receta.faltan.join(", ")}` : "No te falta nada."),
    nuevos.length ? el("p", { class: "nuevos" }, "Suma ", ...nuevos.map((g) =>
      el("span", { class: `etiqueta ${g.color}` }, g.nombre))) : null);
}

porId("criterios").textContent = [
  minutos ? `Hasta ${minutos} minutos` : "Sin límite de tiempo",
  alergias.length ? `sin ${nombresAlergenos(alergias)}` : null,
  objetivo === "variedad" ? "primero las que suman grupos nuevos" : null,
].filter(Boolean).join(", ") + ".";

if (!alimentos.length) {
  porId("estado").replaceChildren("Añade antes algún ingrediente a la cesta. ", el("a", { href: "/cesta" }, "Ir a la cesta"));
} else {
  porId("estado").textContent = "Buscando recetas…";
  try {
    const recetas = await pedir("/api/recetas", { alimentos, grupos, minutos, alergias, objetivo });
    porId("recetas").replaceChildren(...recetas.map(tarjeta));
    if (!recetas.length) {
      porId("estado").textContent = "No hay recetas con estos criterios. Prueba con más tiempo o más ingredientes.";
    } else {
      porId("estado").textContent = alergias.length
        ? "Solo aparecen recetas con todos los ingredientes reconocidos. Aun así, comprueba siempre las etiquetas." : "";
    }
  } catch (error) {
    porId("estado").textContent = error.message;
  }
}
