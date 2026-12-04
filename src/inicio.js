/* ============================================================
   ARRANQUE: recupera lo guardado y pinta la pantalla
   ============================================================ */
cargarReg();
const G=leerGuardado();
const ORIG=JSON.parse(JSON.stringify(D));
if(G&&G.v===1){aplicar(G);gViejo=G.base!==BASE;gUlt=new Date(G.ts);
 /* el programa trae perfiles u objetos nuevos: se suman a lo guardado sin borrar nada */
 if(gViejo){ORIG.perfiles.forEach(o=>{const s=D.perfiles.find(x=>x.id===o.id);
   if(!s)D.perfiles.push(JSON.parse(JSON.stringify(o)));
   else if(o.grupo&&!s.grupo){s.grupo=o.grupo;s.variante=o.variante;s.nombre=o.nombre}});
  AJ.usados=[...new Set(usados().concat(ORIG.usados))].join(', ')}}
/* nombre de la entidad: si quedó guardado un nombre de prueba de versiones anteriores, vuelve al de los documentos */
if(['ESE HOSPITAL LOCAL DE MARÍA LA BAJA','EMPRESA SOCIAL DEL ESTADO HOSPITAL LOCAL MARÍA LA BAJA'].includes(AJ.entidad))AJ.entidad='EMPRESA SOCIAL DEL ESTADO HOSPITAL LOCAL MARIA LA BAJA';
renderTabs();renderAj();renderPerfilSel();renderCat();renderSave();renderCt();
if(G&&G.form&&D.perfiles.some(p=>p.id===G.form.perfil)){ponerPerfil(G.form.perfil);read();set(G.form)}
else{const p0=D.perfiles.find(p=>p.id==='enfermeras')||D.perfiles[0];ponerPerfil(p0.id);read();
 set({...p0.ejemplo,consec:nextConsec(),...sugPerfil(p0)})}
buscarCedula(true);render();
cargando=false;


/* Entrada para pruebas automáticas: solo con #prueba en la dirección. */
if(location.hash==='#prueba')window.__app={D,get S(){return S},read,set,compute,bloques,aHTML,DOCLIST,sugPerfil,pesos,hacerWord,hacerPDF,leerWord,extraerPerfil,ponerPerfil,estandarizarObjeto,rubroOficial,estandarizarPerfil};
