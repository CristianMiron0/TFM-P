import { buscarGrupo, el, nombresAlergenos, numero, pedir, peso, porId } from "./comun.js";
import { alimentosDisponibles, anadirACesta, guardar, leer } from "./estado.js";

const articulo = porId("receta");

function pintarIngredientes(receta) {
  const comensales = Number(porId("comensales").value) || 1;
  const disponibles = alimentosDisponibles();
  const { cesta } = leer();
  // El mismo alimento puede estar en dos líneas: se pide una vez y se suman los gramos.
  const faltan = new Map();

  porId("ingredientes").replaceChildren(...receta.ingredientes.map((ingrediente) => {
    const { alimento, texto, grupo, es_basico, gramos_por_persona } = ingrediente;
    const nombre = alimento ?? texto;
    const gramos = gramos_por_persona ? Math.round(gramos_por_persona * comensales) : null;
    const tengo = disponibles.includes(nombre) || cesta.some((a) => a.nombre === nombre);
    if (!tengo && !es_basico) {
      const previo = faltan.get(nombre)?.gramos ?? 0;
      faltan.set(nombre, { nombre, alimento, grupo, gramos: previo + (gramos ?? 0) || null });
    }
    return el("li", {}, el("label", {},
      el("input", {
        type: "checkbox", checked: tengo,
        disabled: cesta.some((a) => a.alimento === nombre || a.nombre === nombre),
        onchange: (evento) => {
          const { enCasa } = leer();
          guardar({ enCasa: evento.target.checked ? [...enCasa, nombre] : enCasa.filter((a) => a !== nombre) });
          pintarIngredientes(receta);
        },
      }),
      el("span", { class: `punto ${buscarGrupo(grupo)?.color ?? ""}` }),
      el("span", { class: "crece" },
        gramos && !es_basico ? `${peso(gramos)} de ${alimento ?? "este ingrediente"}` : texto,
        gramos && !es_basico ? el("small", {}, `En la receta: ${texto}`) : null)));
  }));

  const boton = porId("anadir-faltan");
  boton.hidden = !faltan.size;
  boton.textContent = faltan.size === 1 ? "Añadir a la cesta lo que falta" : `Añadir a la cesta los ${faltan.size} que faltan`;
  boton.onclick = () => {
    for (const pendiente of faltan.values()) anadirACesta(pendiente);
    pintarIngredientes(receta);
    porId("confirmacion").replaceChildren("Añadido. ", el("a", { href: "/cesta" }, "Ver la cesta"));
  };
}

function pintarBotonSemana(receta) {
  const { semana } = leer();
  const elegida = semana.some((r) => r.receta_id === receta.receta_id);
  const boton = porId("a-la-semana");
  boton.textContent = elegida ? "Quitar de mi semana" : "Añadir a mi semana";
  boton.onclick = () => {
    const { receta_id, titulo, minutos } = receta;
    guardar({ semana: elegida ? semana.filter((r) => r.receta_id !== receta_id) : [...semana, { receta_id, titulo, minutos }] });
    pintarBotonSemana(receta);
  };
}

function pintarAlergenos(receta) {
  const lista = receta.alergenos_detectados ?? [];
  const partes = [lista.length ? `Detectados: ${nombresAlergenos(lista)}.` : "No hemos detectado ninguno."];
  if (!receta.alergenos_revisados) partes.push("Hay ingredientes que no reconocemos, así que puede haber más.");
  partes.push("Comprueba siempre las etiquetas.");
  porId("alergenos").textContent = partes.join(" ");
}

function pintarNutricion(receta) {
  const valores = [["Energía", receta.kcal_racion, "kcal"], ["Grasa", receta.grasa_racion_g, "g"],
    ["Saturadas", receta.saturadas_racion_g, "g"], ["Hidratos", receta.hidratos_racion_g, "g"],
    ["Azúcares", receta.azucares_racion_g, "g"], ["Proteínas", receta.proteinas_racion_g, "g"]]
    .filter(([, valor]) => valor != null);
  porId("nutricion").hidden = !valores.length;
  porId("nutrientes").replaceChildren(...valores.map(([nombre, valor, unidad]) =>
    el("div", {}, el("dt", {}, nombre), el("dd", {}, `${numero(valor)} ${unidad}`))));
}

try {
  const receta = await pedir(`/api/recetas/${articulo.dataset.receta}`);
  document.title = `${receta.titulo} · Pallete`;
  porId("titulo").textContent = receta.titulo;
  porId("resumen").textContent = `${receta.categoria} · ${receta.minutos} minutos · receta original para ${receta.comensales}`;
  porId("pasos").replaceChildren(...receta.pasos.map((paso) => el("li", {}, paso)));
  if (receta.url.startsWith("https://")) porId("original").href = receta.url;
  porId("comensales").value = leer().comensales;
  porId("comensales").addEventListener("input", () => pintarIngredientes(receta));
  pintarIngredientes(receta);
  pintarBotonSemana(receta);
  pintarAlergenos(receta);
  pintarNutricion(receta);
  porId("estado").textContent = "";
  articulo.hidden = false;
} catch (error) {
  porId("estado").textContent = error.message;
}
