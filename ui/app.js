const SCRIPTS = {
  "clean_orientacoes.py": {
    title: "Limpar campo orientações",
    desc: "Limpa ORIENTACOES em CSV(s) do AGHU e gera Excel destacado com validações.",
    accept: ".csv",
    multiple: true,
    options: [
      { id: "flow", type: "select", label: "Fluxo (--flow)", choices: [
        { value: "", label: "Automático (detectar pelo cabeçalho)" },
        { value: "exames", label: "exames" },
        { value: "consultas", label: "consultas" },
        { value: "cirurgias", label: "cirurgias" }
      ]},
      { id: "no_excel", type: "checkbox", label: "Não gerar Excel (--no-excel)" },
      { id: "output", type: "text", label: "CSV de saída (-o / --output)", placeholder: "Opcional: <nome>_limpo.csv" },
      { id: "excel", type: "text", label: "Excel de saída (--excel)", placeholder: "Opcional: <nome>_highlighted.xlsx" }
    ]
  },
  "validate_csv.py": {
    title: "Validar CSV",
    desc: "Valida e corrige CSVs de campanha (F01–F04, Meta, LGPD).",
    accept: ".csv",
    multiple: false,
    options: [
      { id: "flow", type: "select", label: "Fluxo / Template (--flow)", choices: [
        { value: "", label: "Automático (detectar pelo cabeçalho)" },
        { value: "F01", label: "F01 — Lembrete de Consulta" },
        { value: "F02", label: "F02 — Confirmação de Consulta" },
        { value: "F03", label: "F03 — Confirmação de Exame" },
        { value: "F04", label: "F04 — Confirmação de Cirurgia" }
      ]},
      { id: "fix", type: "checkbox", label: "Aplicar correções automáticas (--fix)" },
      { id: "pending_dir", type: "text", label: "Pasta de pendentes (--pending-dir)", placeholder: "Opcional: ./pendentes" },
      { id: "department", type: "text", label: "Subpasta/setor (--department)", placeholder: "Opcional: cardiologia" }
    ]
  },
  "process_respostas_serpro.py": {
    title: "Processar as respostas do Serpro",
    desc: "Converte respostas SERPRO (.csv) em .xlsx enriquecido com o AGHU.",
    accept: ".csv",
    multiple: true,
    hasSource: true,
    options: [
      { id: "output", type: "text", label: "Excel de saída (-o / --output)", placeholder: "Opcional: respostas_consolidadas.xlsx" }
    ]
  }
};

const state = {
  script: "clean_orientacoes.py",
  files: [],
  sourceFile: null,
  options: {},
  serverOnline: false,
  running: false
};

const el = (id) => document.getElementById(id);

function quoteArg(val) {
  if (!val) return '""';
  return /[\s"&()^<>|]/.test(val) ? `"${val}"` : val;
}

function getDisplayInputPath() {
  const local = el("localInputPath").value.trim();
  if (local) return local;
  if (state.files.length === 1) return state.files[0].name;
  if (state.files.length > 1) return "./pasta_arquivos/";
  return "<arquivo_ou_pasta>";
}

function buildCommandPreview() {
  const script = state.script;
  const parts = ["python", `scripts/${script}`, quoteArg(getDisplayInputPath())];
  const opts = state.options;

  if (script === "clean_orientacoes.py") {
    if (opts.output && state.files.length <= 1) parts.push("-o", quoteArg(opts.output));
    if (opts.no_excel) parts.push("--no-excel");
    else if (opts.excel && state.files.length <= 1) parts.push("--excel", quoteArg(opts.excel));
    if (opts.flow) parts.push("--flow", opts.flow);
  } else if (script === "validate_csv.py") {
    if (opts.fix) parts.push("--fix");
    if (opts.pending_dir) parts.push("--pending-dir", quoteArg(opts.pending_dir));
    if (opts.department) parts.push("--department", quoteArg(opts.department));
    if (opts.flow) parts.push("--flow", opts.flow);
  } else if (script === "highlight_excel_serpro.py") {
    if (opts.output) parts.push("-o", quoteArg(opts.output));
    if (opts.clean_orientacoes) parts.push("--clean-orientacoes");
    if (opts.flow) parts.push("--flow", opts.flow);
  } else if (script === "process_respostas_serpro.py") {
    const localSrc = el("localSourcePath").value.trim();
    const srcName = localSrc || (state.sourceFile ? state.sourceFile.name : "");
    if (srcName) parts.push("--source", quoteArg(srcName));
    if (opts.output) parts.push("-o", quoteArg(opts.output));
  }

  el("commandPreview").textContent = parts.join(" ");
}

function renderScripts() {
  const grid = el("scriptGrid");
  grid.innerHTML = "";
  for (const [key, spec] of Object.entries(SCRIPTS)) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `script-btn${state.script === key ? " active" : ""}`;
    btn.innerHTML = `<span class="script-name">${spec.title}</span><span class="script-desc">${spec.desc}</span>`;
    btn.addEventListener("click", () => {
      state.script = key;
      state.options = {};
      renderScripts();
      renderFileConfig();
      renderOptions();
      buildCommandPreview();
    });
    grid.appendChild(btn);
  }
}

function renderFileConfig() {
  const spec = SCRIPTS[state.script];
  const input = el("primaryFileInput");
  input.accept = spec.accept;
  input.multiple = Boolean(spec.multiple);
  el("primaryDropHint").textContent = spec.multiple
    ? `ou clique para selecionar (${spec.accept}; aceita múltiplos arquivos)`
    : `ou clique para selecionar (${spec.accept})`;

  el("sourceWrapper").classList.toggle("hidden", !spec.hasSource);
  renderFileChips();
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function renderFileChips() {
  const primaryList = el("primaryFileList");
  primaryList.innerHTML = "";
  state.files.forEach((f, idx) => {
    const chip = document.createElement("div");
    chip.className = "file-chip";
    chip.innerHTML = `<span>${f.name} (${formatBytes(f.size)})</span><button type="button" title="Remover">&times;</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.files.splice(idx, 1);
      renderFileChips();
      buildCommandPreview();
    });
    primaryList.appendChild(chip);
  });

  const sourceList = el("sourceFileList");
  sourceList.innerHTML = "";
  if (state.sourceFile) {
    const chip = document.createElement("div");
    chip.className = "file-chip";
    chip.innerHTML = `<span>${state.sourceFile.name} (${formatBytes(state.sourceFile.size)})</span><button type="button" title="Remover">&times;</button>`;
    chip.querySelector("button").addEventListener("click", () => {
      state.sourceFile = null;
      renderFileChips();
      buildCommandPreview();
    });
    sourceList.appendChild(chip);
  }
}

function renderOptions() {
  const container = el("optionsContainer");
  container.innerHTML = "";
  const spec = SCRIPTS[state.script];

  for (const opt of spec.options) {
    if (opt.type === "checkbox") {
      const label = document.createElement("label");
      label.className = "checkbox-row";
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = Boolean(state.options[opt.id]);
      cb.addEventListener("change", () => {
        state.options[opt.id] = cb.checked;
        buildCommandPreview();
      });
      const span = document.createElement("span");
      span.textContent = opt.label;
      label.append(cb, span);
      container.appendChild(label);
    } else if (opt.type === "select") {
      const label = document.createElement("label");
      label.className = "field";
      const title = document.createElement("span");
      title.className = "label-text";
      title.textContent = opt.label;
      const select = document.createElement("select");
      for (const ch of opt.choices) {
        const o = document.createElement("option");
        o.value = ch.value;
        o.textContent = ch.label;
        select.appendChild(o);
      }
      select.value = state.options[opt.id] || "";
      select.addEventListener("change", () => {
        state.options[opt.id] = select.value;
        buildCommandPreview();
      });
      label.append(title, select);
      container.appendChild(label);
    } else {
      const label = document.createElement("label");
      label.className = "field";
      const title = document.createElement("span");
      title.className = "label-text";
      title.textContent = opt.label;
      const input = document.createElement("input");
      input.type = "text";
      input.placeholder = opt.placeholder || "";
      input.value = state.options[opt.id] || "";
      input.addEventListener("input", () => {
        state.options[opt.id] = input.value.trim();
        buildCommandPreview();
      });
      label.append(title, input);
      container.appendChild(label);
    }
  }
}

function setupDropzone(zoneEl, inputEl, onFiles) {
  zoneEl.addEventListener("click", () => inputEl.click());
  zoneEl.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputEl.click();
    }
  });
  zoneEl.addEventListener("dragover", (e) => {
    e.preventDefault();
    zoneEl.classList.add("dragover");
  });
  zoneEl.addEventListener("dragleave", () => zoneEl.classList.remove("dragover"));
  zoneEl.addEventListener("drop", (e) => {
    e.preventDefault();
    zoneEl.classList.remove("dragover");
    if (e.dataTransfer?.files?.length) {
      onFiles(Array.from(e.dataTransfer.files));
    }
  });
  inputEl.addEventListener("change", () => {
    if (inputEl.files?.length) {
      onFiles(Array.from(inputEl.files));
      inputEl.value = "";
    }
  });
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      const commaIdx = result.indexOf(",");
      resolve(commaIdx >= 0 ? result.slice(commaIdx + 1) : result);
    };
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });
}

async function loadSqlTemplates() {
  const select = el("sqlTemplateSelect");
  const envBadge = el("envStatusBadge");
  const runSqlBtn = el("runSqlBtn");
  if (window.location.protocol === "file:") {
    select.innerHTML = `<option value="">Disponível apenas com servidor local ativo</option>`;
    envBadge.className = "badge err";
    envBadge.textContent = "Servidor offline";
    runSqlBtn.disabled = true;
    return;
  }
  try {
    const resp = await fetch("/api/sql-templates", { cache: "no-store" });
    if (!resp.ok) throw new Error("Falha ao listar templates SQL");
    const data = await resp.json();

    if (data.env_exists) {
      envBadge.className = "badge ok";
      envBadge.textContent = ".env configurado";
    } else {
      envBadge.className = "badge err";
      envBadge.textContent = ".env ausente (copie .env.example)";
    }

    select.innerHTML = "";
    const byCategory = {};
    for (const tpl of data.templates || []) {
      const cat = tpl.category || "Templates";
      if (!byCategory[cat]) byCategory[cat] = [];
      byCategory[cat].push(tpl);
    }

    for (const [cat, items] of Object.entries(byCategory)) {
      const group = document.createElement("optgroup");
      group.label = cat;
      for (const tpl of items) {
        const opt = document.createElement("option");
        opt.value = tpl.id;
        opt.textContent = tpl.filename;
        group.appendChild(opt);
      }
      select.appendChild(group);
    }

    if (!select.options.length) {
      select.innerHTML = `<option value="">Nenhum template .sql encontrado</option>`;
      runSqlBtn.disabled = true;
    } else {
      runSqlBtn.disabled = false;
    }
  } catch (err) {
    select.innerHTML = `<option value="">Erro ao carregar templates</option>`;
    envBadge.className = "badge err";
    envBadge.textContent = "Indisponível";
    runSqlBtn.disabled = true;
  }
}

async function runSqlQuery() {
  const templateId = el("sqlTemplateSelect").value;
  if (!templateId) return;

  const btn = el("runSqlBtn");
  const box = el("sqlResultBox");
  btn.disabled = true;
  btn.textContent = "Consultando AGHU...";
  box.className = "sql-result hidden";

  try {
    const resp = await fetch("/api/run-sql", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ template_id: templateId })
    });
    const data = await resp.json();
    box.classList.remove("hidden");

    if (!resp.ok) {
      box.className = "sql-result error";
      box.textContent = data.error || "Erro ao executar consulta SQL.";
      return;
    }

    // Set the returned temp CSV as the default input for Limpar Orientações
    state.files = [];
    el("localInputPath").value = data.csv_path;
    state.script = "clean_orientacoes.py";
    state.options = data.flow_hint ? { flow: data.flow_hint } : {};
    renderScripts();
    renderFileConfig();
    renderOptions();
    buildCommandPreview();

    box.className = "sql-result";
    box.innerHTML = `
      <div>
        <strong>${escapeHtml(data.csv_name)}</strong> — ${data.row_count} linha(s) em ${data.duration_ms} ms<br/>
        <span style="color:var(--muted); font-family:var(--mono); font-size:0.8rem;">Definido como entrada padrão de Limpar Orientações: ${escapeHtml(data.csv_path)}</span>
      </div>
      <a class="btn" href="${data.download_url}" download="${escapeHtml(data.csv_name)}">Baixar CSV (${formatBytes(data.size)})</a>
    `;
  } catch (err) {
    box.className = "sql-result error";
    box.classList.remove("hidden");
    box.textContent = `Erro de conexão: ${String(err)}`;
  } finally {
    btn.disabled = false;
    btn.textContent = "Executar Consulta SQL";
  }
}

async function checkServerHealth() {
  const pill = el("serverStatus");
  const text = el("serverStatusText");
  const notice = el("staticNotice");
  if (window.location.protocol === "file:") {
    state.serverOnline = false;
    pill.className = "status-pill offline";
    text.textContent = "Modo estático (somente comando)";
    notice.classList.remove("hidden");
    return;
  }
  try {
    const resp = await fetch("/api/health", { cache: "no-store" });
    if (resp.ok) {
      state.serverOnline = true;
      pill.className = "status-pill online";
      text.textContent = "Servidor local ativo";
      notice.classList.add("hidden");
      return;
    }
  } catch (_) {}
  state.serverOnline = false;
  pill.className = "status-pill offline";
  text.textContent = "Servidor offline (somente comando)";
  notice.classList.remove("hidden");
}

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

async function runScript() {
  if (!state.serverOnline) {
    el("staticNotice").classList.remove("hidden");
    return;
  }
  const localInput = el("localInputPath").value.trim();
  if (!localInput && state.files.length === 0) {
    alert("Selecione ou arraste pelo menos um arquivo, ou informe um caminho local.");
    return;
  }

  state.running = true;
  el("runBtn").disabled = true;
  el("runBtn").textContent = "Executando...";

  try {
    const encodedFiles = localInput
      ? []
      : await Promise.all(
          state.files.map(async (f) => ({
            name: f.name,
            content_base64: await fileToBase64(f)
          }))
        );

    let encodedSource = null;
    const localSource = el("localSourcePath").value.trim();
    if (SCRIPTS[state.script].hasSource && !localSource && state.sourceFile) {
      encodedSource = {
        name: state.sourceFile.name,
        content_base64: await fileToBase64(state.sourceFile)
      };
    }

    const resp = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        script: state.script,
        local_input_path: localInput,
        files: encodedFiles,
        local_source_path: localSource,
        source_file: encodedSource,
        options: state.options
      })
    });

    const data = await resp.json();
    const outputCard = el("outputCard");
    outputCard.classList.remove("hidden");

    if (!resp.ok) {
      el("exitBadge").className = "badge err";
      el("exitBadge").textContent = "Erro";
      el("durationText").textContent = "";
      el("terminalOutput").innerHTML = `<span class="stderr">${escapeHtml(data.error || "Falha na requisição.")}</span>`;
      el("downloadsContainer").innerHTML = "";
      return;
    }

    const ok = data.exit_code === 0;
    el("exitBadge").className = `badge ${ok ? "ok" : "err"}`;
    el("exitBadge").textContent = ok ? "Sucesso (código 0)" : `Falha (código ${data.exit_code})`;
    el("durationText").textContent = `Tempo: ${data.duration_ms} ms`;

    let termHtml = "";
    if (data.stdout) termHtml += escapeHtml(data.stdout);
    if (data.stderr) termHtml += `<div class="stderr">${escapeHtml(data.stderr)}</div>`;
    if (!termHtml) termHtml = "<span style='color:var(--muted)'>(sem saída no terminal)</span>";
    el("terminalOutput").innerHTML = termHtml;

    const dl = el("downloadsContainer");
    dl.innerHTML = "";
    for (const out of data.outputs || []) {
      const a = document.createElement("a");
      a.className = "btn btn-primary";
      a.href = out.url;
      a.download = out.name;
      a.textContent = `Baixar ${out.name} (${formatBytes(out.size)})`;
      dl.appendChild(a);
    }
  } catch (err) {
    el("outputCard").classList.remove("hidden");
    el("exitBadge").className = "badge err";
    el("exitBadge").textContent = "Erro de conexão";
    el("terminalOutput").innerHTML = `<span class="stderr">${escapeHtml(String(err))}</span>`;
  } finally {
    state.running = false;
    el("runBtn").disabled = false;
    el("runBtn").textContent = "Executar script";
  }
}

setupDropzone(el("primaryDropzone"), el("primaryFileInput"), (files) => {
  const spec = SCRIPTS[state.script];
  state.files = spec.multiple ? files : [files[0]];
  renderFileChips();
  buildCommandPreview();
});

setupDropzone(el("sourceDropzone"), el("sourceFileInput"), (files) => {
  state.sourceFile = files[0];
  renderFileChips();
  buildCommandPreview();
});

el("localInputPath").addEventListener("input", buildCommandPreview);
el("localSourcePath").addEventListener("input", buildCommandPreview);
el("runBtn").addEventListener("click", runScript);
el("runSqlBtn").addEventListener("click", runSqlQuery);

el("copyBtn").addEventListener("click", async () => {
  const cmd = el("commandPreview").textContent;
  try {
    await navigator.clipboard.writeText(cmd);
    el("copyBtn").textContent = "Copiado!";
    setTimeout(() => (el("copyBtn").textContent = "Copiar comando"), 1500);
  } catch {
    prompt("Copie o comando abaixo:", cmd);
  }
});

el("batBtn").addEventListener("click", () => {
  const cmd = el("commandPreview").textContent;
  const bat = `@echo off\r\ncd /d "%~dp0"\r\n${cmd}\r\npause\r\n`;
  const blob = new Blob([bat], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `run_${state.script.replace(".py", "")}.bat`;
  a.click();
  URL.revokeObjectURL(url);
});

renderScripts();
renderFileConfig();
renderOptions();
buildCommandPreview();
checkServerHealth();
loadSqlTemplates();
