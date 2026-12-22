import { buscarGrupo, el, nombresAlergenos, numero, pedir, peso, pintarCesta, pintarPaleta, porId } from "./comun.js";
import { anadirACesta, leer } from "./estado.js";

let resultados = [];

function avisoAlergenos(producto) {
  const { alergias } = leer();
  if (!alergias.length) return null;
  const propios = alergias.filter((a) => producto.alergenos_declarados?.includes(a));
  return propios.length
    ? el("small", { class: "alerta" }, `Contiene ${nombresAlergenos(propios)}`)
    : el("small", {}, `No consta si lleva ${nombresAlergenos(alergias)}: mira la etiqueta`);
}

function nutricion(producto) {
  const { energia_kcal: energia } = producto;
  const datos = [["azúcares", producto.azucares_g], ["proteínas", producto.proteinas_g], ["sal", producto.sal_g]]
    .filter(([, gramos]) => gramos != null)
    .map(([nombre, gramos]) => `${nombre}\u00a0${peso(gramos)}`);
  if (energia != null) datos.unshift(`${numero(energia)}\u00a0kcal`);
  return datos.length ? `Por 100 g o ml: ${datos.join(" · ")}` : "Sin datos nutricionales";
}

function pintarResultados() {
  const enCesta = new Set(leer().cesta.map((a) => a.ean));
  porId("resultados").replaceChildren(...resultados.map((producto) => el("li", {},
    el("span", { class: `punto ${buscarGrupo(producto.grupo)?.color ?? ""}` }),
    el("div", { class: "crece" },
      el("strong", {}, producto.nombre), el("small", {}, nutricion(producto)), avisoAlergenos(producto)),
    el("button", {
      type: "button", disabled: enCesta.has(producto.ean),
      "aria-label": `Añadir ${producto.nombre}`,
      onclick: () => {
        const { ean, nombre, alimento, grupo } = producto;
        anadirACesta({ ean, nombre, alimento, grupo });
        pintar();
      },
    }, enCesta.has(producto.ean) ? "Añadido" : "Añadir"))));
}

function pintar() {
  const { cesta } = leer();
  pintarPaleta(porId("paleta"), cesta.map((a) => a.grupo));
  const sinGrupo = cesta.filter((a) => !buscarGrupo(a.grupo)).length;
  porId("sin-grupo").textContent = sinGrupo
    ? `${sinGrupo} ${sinGrupo === 1 ? "producto no pertenece" : "productos no pertenecen"} a uno de estos grupos o aún no lo sabemos.` : "";
  const sinAlimento = cesta.filter((a) => !a.alimento).length;
  porId("sin-alimento").textContent = sinAlimento
    ? `${sinAlimento} ${sinAlimento === 1 ? "producto no se usa" : "productos no se usan"} para buscar recetas: no sabemos a qué ingrediente ${sinAlimento === 1 ? "equivale" : "equivalen"}.` : "";
  porId("ir-a-recetas").hidden = !cesta.length;
  pintarCesta(pintar);
  pintarResultados();
}

async function buscar(parametros) {
  porId("estado-busqueda").textContent = "Buscando…";
  try {
    resultados = await pedir(`/api/productos?${new URLSearchParams(parametros)}`);
    porId("estado-busqueda").textContent = resultados.length
      ? "" : "No hay productos con ese nombre. Prueba con una palabra más corta.";
  } catch (error) {
    resultados = [];
    porId("estado-busqueda").textContent = error.message;
  }
  pintarResultados();
}

porId("buscador").addEventListener("submit", (evento) => {
  evento.preventDefault();
  buscar({ texto: porId("texto").value });
});

pintar();
const alimento = new URLSearchParams(location.search).get("alimento");
if (alimento) {
  porId("texto").value = alimento;
  buscar({ alimento });
}
