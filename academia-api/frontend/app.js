(() => {
"use strict";
const API = window.API_BASE ?? "/api";
const $ = s => document.querySelector(s);
const app = $("#app"), modal = $("#modal");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const S = { token: sessionStorage.getItem("tk"), user: null, timer: null };
const NIVEIS = { iniciante: "Iniciante", intermediario: "Intermediário", avancado: "Avançado" };
const PAPEIS = { member: "Membro", trainer: "Treinador", admin: "Administrador" };
const MENU = {
  member: [["inicio","Início"],["treinos","Treinos"],["checkins","Meus check-ins"],["perfil","Perfil"]],
  trainer: [["treinos","Treinos"],["membros","Membros"],["checkins","Check-ins"],["perfil","Perfil"]],
  admin: [["membros","Membros"],["checkins","Check-ins"],["treinos","Treinos"],["perfil","Perfil"]],
};

/* ---------- utilidades ---------- */
let tAviso;
function aviso(msg, tipo = "") {
  const el = $("#aviso"); el.textContent = msg; el.className = "on " + tipo;
  clearTimeout(tAviso); tAviso = setTimeout(() => el.className = "", 3500);
}
const pad = n => String(n).padStart(2, "0");
const chaveDia = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const dataBR = s => s ? s.split("-").reverse().join("/") : "—";
const dataHora = s => new Date(s).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
const go = n => { const h = "#/" + n; location.hash === h ? rota() : (location.hash = h); };

function traduzir(m) {
  return String(m).replace(/^Value error, /, "")
    .replace(/at least (\d+) characters?/, "Mínimo de $1 caracteres.")
    .replace(/at most (\d+) characters?/, "Máximo de $1 caracteres.")
    .replace(/valid email.*/i, "E-mail inválido.")
    .replace(/valid date.*/i, "Data inválida.")
    .replace(/Field required/, "Campo obrigatório.")
    .replace(/greater than or equal to (\d+)/, "Deve ser no mínimo $1.")
    .replace(/less than or equal to (\d+)/, "Deve ser no máximo $1.");
}

async function api(caminho, { method = "GET", body } = {}) {
  let r;
  try {
    r = await fetch(API + caminho, {
      method,
      headers: { ...(body && { "Content-Type": "application/json" }), ...(S.token && { Authorization: "Bearer " + S.token }) },
      body: body && JSON.stringify(body),
    });
  } catch { throw { status: 0, msg: "Não foi possível conectar à API." }; }
  let d = null; try { d = await r.json(); } catch {}
  if (!r.ok) {
    if (r.status === 401 && S.token) sair(true);
    throw { status: r.status, msg: d?.erro?.mensagem || "Erro inesperado.", campos: d?.erro?.campos || [] };
  }
  return d;
}

/* ---------- sessão ---------- */
function agendarExpiracao() {
  clearTimeout(S.timer);
  try {
    const p = JSON.parse(atob(S.token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    const ms = p.exp * 1000 - Date.now();
    S.timer = setTimeout(() => sair(true), Math.max(ms, 0));
  } catch {}
}
async function iniciarSessao(token) {
  S.token = token; sessionStorage.setItem("tk", token); agendarExpiracao();
  S.user = await api("/auth/eu");
}
function sair(expirou) {
  clearTimeout(S.timer); S.token = null; S.user = null; sessionStorage.removeItem("tk");
  if (expirou) aviso("Sessão expirada. Entre novamente.", "erro");
  go("login");
}
$("#sair").onclick = () => sair(false);

/* ---------- formulários ---------- */
function enviar(form, fn) {
  form.addEventListener("submit", async e => {
    e.preventDefault();
    form.querySelectorAll(".erro-campo,.alerta").forEach(x => x.remove());
    const dados = Object.fromEntries([...new FormData(form)].filter(([, v]) => v !== ""));
    const b = form.querySelector("[type=submit]"); b.disabled = true;
    try { await fn(dados); }
    catch (er) {
      const gerais = [];
      (er.campos || []).forEach(c => {
        const el = form.elements[c.campo];
        if (el) { const s = document.createElement("span"); s.className = "erro-campo"; s.textContent = traduzir(c.mensagem); el.after(s); }
        else gerais.push(traduzir(c.mensagem));
      });
      if (!er.campos?.length || gerais.length) {
        const d = document.createElement("div"); d.className = "alerta"; d.textContent = gerais.join(" ") || er.msg; form.prepend(d);
      }
    } finally { b.disabled = false; }
  });
}
function abrirModal(html) {
  modal.innerHTML = html;
  modal.querySelectorAll("[data-fechar]").forEach(b => b.onclick = () => modal.close());
  modal.showModal();
}

/* ---------- lista paginada (limite/deslocamento) ---------- */
function lista(alvo, buscar, desenhar, { limite = 20, depois } = {}) {
  let pag = 0;
  async function ir(p) {
    pag = p; alvo.innerHTML = '<div class="vazio">Carregando…</div>';
    let itens;
    try { itens = await buscar(limite, p * limite); }
    catch (er) { alvo.innerHTML = `<div class="alerta">${esc(er.msg)}</div>`; return; }
    if (!itens.length && p > 0) return ir(p - 1);
    alvo.innerHTML = (itens.length ? desenhar(itens) : '<div class="vazio">Nada por aqui ainda.</div>') +
      `<div class="paginacao"><button class="sec" data-p="-1" ${p ? "" : "disabled"}>← Anterior</button><span>Página ${p + 1}</span><button class="sec" data-p="1" ${itens.length < limite ? "disabled" : ""}>Próxima →</button></div>`;
    alvo.querySelectorAll("[data-p]").forEach(b => b.onclick = () => ir(pag + +b.dataset.p));
    depois?.(alvo, itens);
  }
  ir(0);
  return { recarregar: () => ir(pag), reiniciar: () => ir(0) };
}
const tabela = (cols, linhas) => `<div class="rolagem"><table class="tabela"><thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${linhas.map(l => `<tr>${l.map(c => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const cabeca = (t, sub, extra = "") => `<div class="topo-pagina"><div><h1>${t}</h1>${sub ? `<p>${sub}</p>` : ""}</div>${extra}</div>`;

/* ---------- telas de entrada ---------- */
function telaEntrada(cadastro) {
  $("#topo").hidden = true;
  app.style.cssText = "max-width:none;padding:0";
  app.innerHTML = `<div class="entrada">
    <section class="lado"><h1>Academia</h1><p>Treinos, presença e constância num só lugar.</p></section>
    <section class="form"><h2>${cadastro ? "Criar conta" : "Entrar"}</h2>
    <form novalidate>
      ${cadastro ? `<label>Nome<input name="nome" required minlength="2" maxlength="100" autocomplete="name"></label>` : ""}
      <label>E-mail<input name="email" type="email" required autocomplete="email"></label>
      <label>Senha<input name="senha" type="password" required ${cadastro ? 'minlength="8"' : ""} maxlength="128" autocomplete="${cadastro ? "new-password" : "current-password"}"></label>
      ${cadastro ? `<div class="dupla"><label>Telefone <small>(opcional)</small><input name="telefone" type="tel" maxlength="20" autocomplete="tel"></label>
      <label>Nascimento <small>(opcional)</small><input name="data_nascimento" type="date" max="${chaveDia(new Date(Date.now() - 864e5))}"></label></div>` : ""}
      <button type="submit">${cadastro ? "Cadastrar" : "Entrar"}</button>
    </form>
    <p class="troca">${cadastro ? 'Já tem conta? <a href="#/login">Entrar</a>' : 'Ainda não é membro? <a href="#/cadastro">Cadastre-se</a>'}</p></section></div>`;
  enviar(app.querySelector("form"), async d => {
    if (cadastro) await api("/auth/cadastro", { method: "POST", body: d });
    const t = await api("/auth/login", { method: "POST", body: { email: d.email, senha: d.senha } });
    await iniciarSessao(t.access_token);
    go("");
  });
}

/* ---------- telas internas ---------- */
const telas = {
  async inicio() {
    app.innerHTML = cabeca(`Olá, ${esc(S.user.nome.split(" ")[0])}`, "Sua presença na academia.") + '<div id="conteudo" class="vazio">Carregando…</div>';
    let itens;
    try { itens = await api("/checkins/meus?limite=100"); }
    catch (er) { return $("#conteudo").outerHTML = `<div class="alerta">${esc(er.msg)}</div>`; }
    const dias = new Set(itens.map(c => chaveDia(new Date(c.data_hora))));
    const hoje = new Date(), kHoje = chaveDia(hoje), feito = dias.has(kHoje);
    const mes = [...dias].filter(k => k.startsWith(kHoje.slice(0, 7))).length;
    const faixa = Array.from({ length: 28 }, (_, i) => { const d = new Date(hoje); d.setDate(d.getDate() - 27 + i); return d; });
    $("#conteudo").outerHTML = `<div class="hoje">
      <div class="cartao checkin ${feito ? "feito" : ""}">
        <h3>${feito ? "Presença registrada hoje" : "Cheguei na academia"}</h3>
        <button id="bt-checkin" ${feito ? "disabled" : ""}>${feito ? "Bom treino!" : "Registrar presença"}</button>
      </div>
      <div class="cartao"><div class="numero">${mes}</div><p>dia${mes === 1 ? "" : "s"} treinado${mes === 1 ? "" : "s"} neste mês</p></div>
    </div>
    <div class="cartao"><h3>Últimos 28 dias</h3>
      <div class="dias">${faixa.map(d => { const k = chaveDia(d); return `<div class="dia ${dias.has(k) ? "on" : ""} ${k === kHoje ? "hj" : ""}" title="${dataBR(k)}${dias.has(k) ? " — presente" : ""}">${d.getDate()}</div>`; }).join("")}</div>
    </div>`;
    const bt = $("#bt-checkin");
    if (bt) bt.onclick = async () => {
      bt.disabled = true;
      try { await api("/checkins", { method: "POST" }); aviso("Presença registrada!", "ok"); }
      catch (er) { aviso(er.msg, "erro"); }
      telas.inicio();
    };
  },

  treinos() {
    const treinador = S.user.papel === "trainer";
    let nivel = "";
    app.innerHTML = cabeca("Treinos", "Fichas montadas pelos treinadores.", treinador ? '<button id="novo">+ Novo treino</button>' : "") +
      `<div class="filtros" id="filtros">${[["", "Todos"], ...Object.entries(NIVEIS)].map(([k, v]) => `<button data-n="${k}" aria-pressed="${k === ""}">${v}</button>`).join("")}</div><div id="lista"></div>`;
    const l = lista($("#lista"),
      (lim, desl) => api(`/treinos?limite=${lim}&deslocamento=${desl}${nivel ? "&nivel=" + nivel : ""}`),
      itens => `<div class="grade">${itens.map(t => `<button class="treino" data-id="${t.id}"><span class="nivel ${esc(t.nivel)}">${NIVEIS[t.nivel] || esc(t.nivel)}</span><h3>${esc(t.nome)}</h3><p>${esc(t.descricao) || "Sem descrição."}</p><span class="rodape">${t.duracao_minutos ? t.duracao_minutos + " min" : "Duração livre"}</span></button>`).join("")}</div>`,
      { limite: 12, depois: (al) => al.querySelectorAll(".treino").forEach(b => b.onclick = () => detalhe(b.dataset.id)) });
    $("#filtros").onclick = e => {
      const b = e.target.closest("[data-n]"); if (!b) return;
      nivel = b.dataset.n; $("#filtros").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); l.reiniciar();
    };
    async function detalhe(id) {
      try {
        const t = await api("/treinos/" + id);
        abrirModal(`<span class="nivel ${esc(t.nivel)}">${NIVEIS[t.nivel] || esc(t.nivel)}</span><h2 style="margin-top:.6rem">${esc(t.nome)}</h2>
          <p class="descricao">${esc(t.descricao) || "Sem descrição."}</p>
          <dl><dt>Duração</dt><dd>${t.duracao_minutos ? t.duracao_minutos + " minutos" : "—"}</dd><dt>Criado em</dt><dd>${dataHora(t.criado_em)}</dd><dt>Treinador</dt><dd>#${t.treinadores_id}</dd></dl>
          <div class="acoes"><button class="sec" data-fechar>Fechar</button></div>`);
      } catch (er) { aviso(er.msg, "erro"); }
    }
    if (treinador) $("#novo").onclick = () => {
      abrirModal(`<h2>Novo treino</h2><form novalidate>
        <label>Nome<input name="nome" required minlength="2" maxlength="100"></label>
        <div class="dupla"><label>Nível<select name="nivel" required>${Object.entries(NIVEIS).map(([k, v]) => `<option value="${k}">${v}</option>`).join("")}</select></label>
        <label>Duração (min)<input name="duracao_minutos" type="number" min="1" max="600"></label></div>
        <label>Descrição<textarea name="descricao" maxlength="5000"></textarea></label>
        <div class="acoes"><button type="button" class="sec" data-fechar>Cancelar</button><button type="submit">Salvar</button></div></form>`);
      enviar(modal.querySelector("form"), async d => {
        if (d.duracao_minutos) d.duracao_minutos = +d.duracao_minutos;
        await api("/treinos", { method: "POST", body: d });
        modal.close(); aviso("Treino criado!", "ok"); l.reiniciar();
      });
    };
  },

  membros() {
    app.innerHTML = cabeca("Membros", "Todos os alunos matriculados.") + '<div id="lista"></div>';
    lista($("#lista"), (lim, desl) => api(`/membros?limite=${lim}&deslocamento=${desl}`),
      m => tabela(["Nome", "E-mail", "Telefone", "Nascimento", "Matrícula"],
        m.map(x => [esc(x.nome), esc(x.email), esc(x.telefone) || "—", dataBR(x.data_nascimento), dataBR(x.data_matricula)])));
  },

  async checkins() {
    const staff = S.user.papel !== "member";
    app.innerHTML = cabeca(staff ? "Check-ins" : "Meus check-ins", staff ? "Frequência dos membros." : "Seu histórico de presença.") +
      (staff ? '<form class="filtros" id="filtro"><label style="margin:0">Filtrar por membro<select name="membro_id"><option value="">Todos</option></select></label><button type="submit">Filtrar</button></form>' : "") + '<div id="lista"></div>';
    let nomes = {}, membroId = "";
    if (staff) {
      try {
        const ms = await api("/membros?limite=100");
        ms.forEach(m => nomes[m.id] = m.nome);
        $("#filtro select").insertAdjacentHTML("beforeend", ms.map(m => `<option value="${m.id}">${esc(m.nome)}</option>`).join(""));
      } catch {}
    }
    const l = lista($("#lista"),
      (lim, desl) => api(staff ? `/checkins?limite=${lim}&deslocamento=${desl}${membroId ? "&membro_id=" + membroId : ""}` : `/checkins/meus?limite=${lim}&deslocamento=${desl}`),
      c => staff ? tabela(["Data e hora", "Membro"], c.map(x => [dataHora(x.data_hora), esc(nomes[x.membros_id] || "Membro #" + x.membros_id)]))
                 : tabela(["Data e hora"], c.map(x => [dataHora(x.data_hora)])));
    if (staff) $("#filtro").onsubmit = e => { e.preventDefault(); membroId = e.target.membro_id.value; l.reiniciar(); };
  },

  async perfil() {
    app.innerHTML = cabeca("Perfil") + '<div class="cartao" id="dados">Carregando…</div>';
    const u = S.user; let linhas = [["Nome", esc(u.nome)], ["E-mail", esc(u.email)], ["Papel", PAPEIS[u.papel] || esc(u.papel)]];
    if (u.papel === "member") {
      try {
        const m = await api("/membros/eu");
        linhas.push(["Telefone", esc(m.telefone) || "—"], ["Nascimento", dataBR(m.data_nascimento)], ["Matrícula", dataBR(m.data_matricula)]);
      } catch (er) { return $("#dados").outerHTML = `<div class="alerta">${esc(er.msg)}</div>`; }
    }
    $("#dados").innerHTML = `<dl>${linhas.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("")}</dl>`;
  },
};

/* ---------- roteador ---------- */
async function rota() {
  if (modal.open) modal.close();
  const nome = location.hash.replace(/^#\/?/, "");
  const publica = nome === "login" || nome === "cadastro";
  if (!S.token) { if (!publica) return go("login"); return telaEntrada(nome === "cadastro"); }
  if (!S.user) { try { S.user = await api("/auth/eu"); agendarExpiracao(); } catch { return; } }
  const menu = MENU[S.user.papel] || MENU.member;
  if (!menu.some(([k]) => k === nome)) return go(menu[0][0]);
  app.style.cssText = "";
  $("#topo").hidden = false;
  $("#quem").textContent = `${S.user.nome} · ${PAPEIS[S.user.papel] || S.user.papel}`;
  $("#menu").innerHTML = menu.map(([k, t]) => `<a href="#/${k}" ${k === nome ? 'aria-current="page"' : ""}>${t}</a>`).join("");
  telas[nome]();
}
addEventListener("hashchange", rota);
rota();
})();
