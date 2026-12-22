// Piezas que usan varias pantallas.
import { leer, quitarDeCesta } from "./estado.js";

export const GRUPOS = [
  { nombre: "Verdura", color: "verdura", codigos: ["verdura"] },
  { nombre: "Fruta", color: "fruta", codigos: ["fruta"] },
  { nombre: "Legumbre", color: "legumbre", codigos: ["legumbre"] },
  { nombre: "Cereal", color: "cereal", codigos: ["cereal"] },
  { nombre: "Tubérculo", color: "tuberculo", codigos: ["tuberculo"] },
  { nombre: "Frutos secos y semillas", color: "semilla", codigos: ["fruto seco", "semilla"] },
  { nombre: "Lácteo", color: "lacteo", codigos: ["lacteo"] },
  { nombre: "Huevo", color: "huevo", codigos: ["huevo"] },
  { nombre: "Pescado y marisco", color: "pescado", codigos: ["pescado", "marisco"] },
  { nombre: "Carne", color: "carne", codigos: ["carne"] },
];

export const ALERGENOS = {
  gluten: "Gluten", leche: "Leche", huevo: "Huevo", "frutos secos": "Frutos secos",
  cacahuetes: "Cacahuetes", pescado: "Pescado", crustaceos: "Crustáceos", moluscos: "Moluscos",
  soja: "Soja", sesamo: "Sésamo", mostaza: "Mostaza", apio: "Apio", sulfitos: "Sulfitos",
  altramuces: "Altramuces",
};

export const buscarGrupo = (codigo) => GRUPOS.find((g) => g.codigos.includes(codigo));
export const nombresAlergenos = (lista) => lista.map((a) => ALERGENOS[a] ?? a).join(", ").toLowerCase();
export const porId = (id) => document.getElementById(id);

const formato = new Intl.NumberFormat("es-ES", { maximumFractionDigits: 1 });
export const mayuscula = (texto) => texto.charAt(0).toUpperCase() + texto.slice(1);
export const numero = (valor) => formato.format(valor);
// \u00a0 es un espacio que no permite separar la cifra de su unidad al cambiar de línea.
export const peso = (gramos) => (gramos >= 1000 ? `${numero(gramos / 1000)}\u00a0kg` : `${numero(gramos)}\u00a0g`);

// Crea un elemento. El texto entra siempre como texto, nunca como HTML: los nombres vienen de
// bases abiertas y no deben poder ejecutar nada.
export function el(etiqueta, atributos = {}, ...hijos) {
  const elemento = document.createElement(etiqueta);
  for (const [nombre, valor] of Object.entries(atributos)) {
    if (nombre.startsWith("on")) elemento.addEventListener(nombre.slice(2), valor);
    else if (valor !== false && valor != null) elemento.setAttribute(nombre, valor === true ? "" : valor);
  }
  elemento.append(...hijos.filter((hijo) => hijo != null));
  return elemento;
}

export async function pedir(ruta, cuerpo) {
  const respuesta = await fetch(ruta, cuerpo && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(cuerpo),
  });
  if (!respuesta.ok) {
    const { detail } = await respuesta.json().catch(() => ({}));
    throw new Error(typeof detail === "string" ? detail : "Algo ha fallado. Vuelve a intentarlo.");
  }
  return respuesta.json();
}

export function pintarPaleta(lista, codigos) {
  lista.replaceChildren(...GRUPOS.map((grupo) => {
    const lleno = codigos === undefined || grupo.codigos.some((c) => codigos.includes(c));
    return el("li", { class: lleno ? `muestra ${grupo.color}` : "muestra hueco" },
      grupo.nombre, lleno ? null : el("span", { class: "oculto" }, " (todavía no)"));
  }));
}

// La cesta aparece en dos pantallas; «alCambiar» vuelve a pintar la que corresponda.
export function pintarCesta(alCambiar) {
  const { cesta } = leer();
  porId("cesta").replaceChildren(...cesta.map((articulo) => el("li", {},
    el("span", { class: `punto ${buscarGrupo(articulo.grupo)?.color ?? ""}` }),
    el("div", { class: "crece" },
      el("strong", {}, mayuscula(articulo.nombre)),
      articulo.gramos ? el("small", {}, `Necesitas unos ${peso(articulo.gramos)}`) : null,
      !articulo.ean && articulo.alimento
        ? el("a", { href: `/cesta?alimento=${encodeURIComponent(articulo.alimento)}` }, "Elegir producto") : null),
    el("button", {
      type: "button", class: "discreto", "aria-label": `Quitar ${articulo.nombre}`,
      onclick: () => { quitarDeCesta(articulo); alCambiar(); },
    }, "Quitar"))));
  porId("cesta-vacia").hidden = cesta.length > 0;
}
