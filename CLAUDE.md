# CLAUDE.md – contexto para Claude Code

## Qué es
Generador de expedientes de contratación directa (prestación de servicios) para la **ESE Hospital Local María La Baja (Bolívar, Colombia)**. El usuario trabaja en el área de contratación y habla español: responder siempre en español.

## Cómo está armado
- `src/template.html`: HTML + CSS. Marcadores: `<!--LIBS-->` (librerías de vendor/), `/*SCRIPT*/` (código), `__MEMBRETE_SUP__`/`__MEMBRETE_INF__` (imágenes de la vista previa).
- Código en `src/`, unido en este orden y en un mismo bloque: `app.js` (formulario, compute, checks, catálogo, ajustes, guardado, diálogo Generar), `documentos.js` (texto de los 6 documentos como bloques: la notificación al supervisor va dentro de la Designación; estudios previos numerados 1 a 16, justificación = 1.1), `exportar.js` (vista previa HTML, Word con JSZip sobre `assets/rotulo.docx`, PDF con pdfmake con `assets/membrete.jpg` de fondo), `contratistas.js` (registro por cédula), `vigencia.js` (vigencia y forma de pago: modos con botones, redacta el texto y valida), `importar.js` (Catálogo: crear o actualizar perfiles adjuntando un expediente .docx; lo lee en el navegador con JSZip+DOMParser, misma lógica que tools/extraer_perfiles.py, y muestra una ventana para revisar y elegir qué reemplazar; «Actualizar» pregunta primero si es solo el perfil elegido o varios/todos a la vez (modo `lote`: un expediente por perfil; `adivinarPerfil` asigna por id del nombre de archivo o por parecido de obligaciones 45 % + objeto 30 % + alcances 25 %, sin palabras comunes, y marca «dudoso» si el segundo está cerca; el usuario puede cambiar la asignación, crear nuevo o no usar). Para un perfil pregunta si viene «todo en un solo Word» o «un Word por documento» (6 casillas: nec, est, ido, des, con, act; se unen en orden y, si faltan los Estudios previos, objeto/obligaciones/alcances/rubro/valor/plazo/supervisor se toman del Contrato y del Acta), `edicion.js` (el documento sigue a la casilla que se está llenando; botón "✎ Editar" en cada dato resaltado que lleva a su casilla; alternar Formulario/Documento en celular), `inicio.js` (arranque).
- `app.js` tiene `__DATA__` (catálogo) y `__ASSETS__` (membrete, plantilla docx, fuentes en base64).
- `build.py` une todo en `dist/index.html` (~4 MB, sin dependencias externas). **Nunca editar `dist/` a mano.**
- Un documento = lista de bloques `TIT/SEC/P/PC/PI/UL/TBL/FIR/NOTA`; piezas: texto, `b()` negrilla, `x(valor,'etiqueta')`/`xb()` dato variable (si falta sale "falta: …" en rojo). La etiqueta debe estar en `FX` (documentos.js), que dice de qué casilla sale el dato: id del formulario, `cat:campo` o `aj:campo`. Los tres formatos salen de los mismos bloques.
- `tools/preparar_membrete.py` regenera `assets/` a partir del Word del rótulo del hospital (compone la marca de agua al 30 %, mide dónde terminan encabezado y pie para los márgenes).
- `tools/extraer_perfiles.py` convierte expedientes `.docx` en perfiles desde la terminal (lo mismo hace el botón «📎 Desde un expediente en Word» del Catálogo).
- `.github/workflows/pages.yml` publica en GitHub Pages al hacer push a `main`.

## Modelo de datos (`data/catalogo.json`)
- `general.contratante`: obligaciones del contratante (iguales para todos).
- `general.contratistaIni` y `general.contratistaFin`: obligaciones generales del contratista que van antes y después de las específicas de cada perfil.
- `perfiles[]`: cada registro es un **objeto de contrato**. `grupo` = perfil/cargo (p. ej. "Abogado"), `variante` = nombre corto del objeto; `nombre` = "grupo – variante" (o solo el grupo si tiene un único objeto; sin `grupo`, el grupo es el `nombre`). En Nuevo contrato: lista `#grupoSel` (perfil) → `#perfil` (objeto, oculta si hay uno solo); `ponerPerfil(id)` sincroniza ambas. Botones «Nuevo objeto para este perfil» / «Nuevo perfil» (importar.js: copia, en blanco o desde Word). Al cargar un catálogo guardado viejo se suman los perfiles nuevos del programa y sus grupos. Campos: `id`, `nombre`, `tipo` ("SERVICIOS PROFESIONALES" | "APOYO A LA GESTIÓN"), `supervisor` ("adm" = Subgerente Administrativa, "cie" = Subgerente Científica), `objeto`, `rubro`, `rubroNombre`, `idoneidad`, `necesidad[]`, `conveniencia[]`, `consideraciones[]`, `obligaciones[]`, `alcances[]`, `valorSug`, `mesesSug`, `vigTexto`, `pagoTexto`, `ejemplo{}`.
- `usados[]`: números de contrato ya asignados, formato `C-HLMLB-AAAAMMDD-NN`.
- `ajustes{}` (opcional): datos de la entidad (gerente, supervisoras, NIT, SMMLV…). Si existe, reemplaza los valores por defecto de `AJ` en `app.js`. Lo escribe el botón "Descargar copia".

## Reglas de negocio importantes
- La necesidad y el certificado de idoneidad **siempre** los firma la Subgerente Administrativa. Designación, notificación, cláusula de supervisión y acta de inicio usan el supervisor del perfil.
- Tope de contratación directa usado: 28 SMMLV. SMMLV 2026 = $1.750.905 (editable en Ajustes).
- Número de contrato = prefijo + fecha de suscripción (AAAAMMDD) + consecutivo de 2 dígitos.
- Valores en letras: función `pesos()`; "UN MILLÓN DE PESOS" lleva "DE" solo si el valor termina en millones exactos.
- Fechas en letras: "primero (01) del mes de septiembre del año dos mil veintiséis (2026)".
- Vigencia (`vmodo`): `meses` | `dias` (meses + vdias) | `fechas` (vini–vfin → "DESDE EL 21 DE SEPTIEMBRE HASTA EL 31 DE OCTUBRE DE 2026") | `texto` (vigt).
- Forma de pago (`pmodo`): `iguales` (ncuotas; vacío = una por mes de vigencia; debe dividir exacto) | `unico` | `varios` (`pagos` = JSON de valores; deben sumar el total) | `texto` (pagot). Si no hay modo guardado (datos viejos), se deduce: texto si hay vigt/pagot.
- Perfiles: `vigTexto`/`pagoTexto` (texto libre sugerido) o `vigSug`/`pagoSug` (sugerencia estructurada, p. ej. `{"pmodo":"varios","pagos":[1000000,2000000]}`). En el Catálogo no se escriben a mano: se muestran calculadas y el botón «Tomar las del formulario» las copia de Nuevo contrato.

## Estandarización (el software debe salir siempre igual)
- Reglas en `data/catalogo.json` → `estandar`: `entidad` (VACÍO por decisión del usuario: el nombre de la entidad se deja como viene en cada documento original; AJ.entidad = "EMPRESA SOCIAL DEL ESTADO HOSPITAL LOCAL MARIA LA BAJA", como en los Word del hospital. No unificarlo), `tildes` (palabras en mayúscula), `frases` (errores conocidos de los originales) y `rubros` (un nombre oficial por código).
- `tools/estandarizar.py` las aplica al catálogo; `estandarizarObjeto`/`estandarizarPerfil` (importar.js) las aplican al importar un Word (con aviso) y en el Catálogo al editar el objeto o el código del rubro. También cortan el objeto si el Word traía pegada la sección siguiente («3.3. OBLIGACIONES GENERALES», «CONTRATANTE: 1)»).
- `tools/verificar_documentos.js` falla si un objeto no está estandarizado, si un rubro no tiene su nombre oficial o si hay vigencia/pago escritos a mano en el catálogo.
- Vigencia, pago, valores y fechas en letras los redacta siempre el programa (vigencia.js); no se copian de los documentos.

## Almacenamiento (todo en localStorage del navegador)
- `contratacion-hlmlb-v1`: catálogo, ajustes y formulario en curso. "Volver al original" lo borra.
- `contratacion-hlmlb-contratistas-v1`: registro de contratistas `{cedula: {nombre,tdoc,sexo,exped,tel,correo,dir,contratos:[{num,perfil,valor,…,fsus}]}}`. Se llena al generar. "Volver al original" NO lo borra; "Descargar copia" lo incluye y "Cargar copia" lo fusiona.
- Un número de contrato ya usado es error, salvo que esté registrado para la misma cédula (reimpresión: aviso).
- No hay base de datos compartida entre computadores: para eso haría falta un servidor (GitHub Pages es estático).

## Privacidad
El repositorio en GitHub es público: los `ejemplo{}` del catálogo son datos inventados y `docs/expedientes_originales/` está en `.gitignore` (los .docx reales quedan solo en el computador del usuario). Nunca subir nombres ni cédulas reales.

## Verificación
- `node tools/verificar_documentos.js dist/index.html /tmp/salida`: llena todos los perfiles (objetos) con datos de prueba y revisa que cada dato (nombre, cédula, No. contrato, CDP, RP, fechas, valor, vigencia, pago, objeto, rubro, supervisor, obligaciones, alcances, género) salga en cada documento donde debe ir, sin "falta:"/undefined/NaN; deja un Word y un PDF de muestra. Usa la entrada `#prueba` (window.__app) de inicio.js. Debe terminar con 0 fallas.
Después de cambiar algo: `python3 build.py`, abrir `dist/index.html`, probar "Cargar ejemplo de este perfil" en varios perfiles, revisar la validación, generar PDF y Word (un archivo y separados) y revisarlos (p. ej. `soffice --headless --convert-to pdf` + `pdftoppm` para ver las páginas). LibreOffice no respeta la transparencia de la marca de agua del Word; en Microsoft Word sí sale al 30 %.
