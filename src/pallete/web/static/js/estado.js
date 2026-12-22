// Todo lo de la persona se guarda en su navegador (localStorage). El servidor no lo conserva:
// las alergias son datos de salud y así no hace falta custodiarlas.
const CLAVE = "pallete";
const INICIAL = {
  comensales: 2,
  minutos: 30,
  alergias: [],
  objetivo: "variedad",
  cesta: [],    // { nombre, alimento, grupo, ean?, gramos? }; sin ean, falta elegir producto
  enCasa: [],   // nombres de alimentos
  semana: [],   // { receta_id, titulo, minutos }
};

export function leer() {
  try {
    return { ...INICIAL, ...JSON.parse(localStorage.getItem(CLAVE)) };
  } catch {
    return { ...INICIAL };
  }
}

export function guardar(cambios) {
  const estado = { ...leer(), ...cambios };
  localStorage.setItem(CLAVE, JSON.stringify(estado));
  return estado;
}

// Dos productos son el mismo si coincide el código; lo pendiente se compara por nombre.
const clave = (articulo) => articulo.ean ?? articulo.nombre;

export function anadirACesta(articulo) {
  const { cesta } = leer();
  if (cesta.some((otro) => clave(otro) === clave(articulo))) return;
  // Al elegir un producto concreto desaparece el pendiente de ese alimento.
  const resto = articulo.ean
    ? cesta.filter((otro) => otro.ean || otro.alimento !== articulo.alimento)
    : cesta;
  guardar({ cesta: [...resto, articulo] });
}

export function quitarDeCesta(articulo) {
  guardar({ cesta: leer().cesta.filter((otro) => clave(otro) !== clave(articulo)) });
}

// Lo que hay para cocinar: la cesta y lo que ya estaba en casa.
export function alimentosDisponibles() {
  const { cesta, enCasa } = leer();
  return [...new Set([...cesta.map((a) => a.alimento).filter(Boolean), ...enCasa])];
}
