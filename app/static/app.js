const state = { profile: null, status: null, auth: null, observability: null, adminStatus: null, adminSettings: null, adminUsers: [], drafts: [], latestResults: {}, presetsByKind: {}, profileModes: [], documents: [] };

const tabMeta = {
  dashboard: { title: 'Dashboard', subtitle: 'Monitor providers and launch the main agent workflows.' },
  'job-fit': { title: 'Job Fit', subtitle: 'Score a vacancy against the saved Gustavo profile and preferences.' },
  recruiter: { title: 'Recruiter Reply', subtitle: 'Draft grounded replies with rationale, evidence, and pending approval.' },
  'cover-letter': { title: 'Cover Letter', subtitle: 'Generate short personalized cover letters using the stored profile.' },
  study: { title: 'Study', subtitle: 'Use the learning mode with examples, theory, analogies, and scenarios.' },
  knowledge: { title: 'Knowledge & Ingestion', subtitle: 'Add fresh source material through text or file uploads.' },
  drafts: { title: 'Drafts & Approvals', subtitle: 'Review generated drafts and approve or reject them.' },
  profile: { title: 'Profile & Options', subtitle: 'Review the saved profile and customize the backend defaults.' },
  admin: { title: 'Admin', subtitle: 'Global provider controls, user workspaces, and observability for the owner/admin account.' },
};

const WORKFLOW_MAP = {
  'job-fit': { resultKey: 'jobFit', selectId: 'jobFitPresetSelect', formId: 'jobFitForm' },
  recruiter: { resultKey: 'recruiter', selectId: 'recruiterPresetSelect', formId: 'recruiterForm' },
  'cover-letter': { resultKey: 'coverLetter', selectId: 'coverLetterPresetSelect', formId: 'coverLetterForm' },
  study: { resultKey: 'study', selectId: 'studyPresetSelect', formId: 'studyForm' },
};

const INGESTION_SHORTCUTS = {
  recruiter_thread: {
    label: 'Recruiter thread',
    source_type: 'recruiter_chat',
    document_type: 'recruiter_thread',
    tags: 'recruiters, career, outreach',
  },
  job_description: {
    label: 'Job description',
    source_type: 'job_post',
    document_type: 'job_description',
    tags: 'jobs, requirements, vacancy',
  },
  project_notes: {
    label: 'Project notes',
    source_type: 'project_notes',
    document_type: 'project_notes',
    tags: 'projects, delivery, architecture',
  },
  study_note: {
    label: 'Study note',
    source_type: 'study_notes',
    document_type: 'study_note',
    tags: 'study, learning, revision',
  },
  cv: {
    label: 'CV',
    source_type: 'cv_upload',
    document_type: 'cv',
    tags: 'cv, profile, experience',
  },
};

function getSettings() {
  const saved = JSON.parse(localStorage.getItem('careerCopilotUiSettings') || '{}');
  return {
    apiBase: saved.apiBase || window.location.origin,
    apiToken: saved.apiToken || '',
    userId: saved.userId || '',
    language: saved.language || 'en',
    profileMode: saved.profileMode || 'senior-rpa-engineer',
  };
}

async function saveSettings() {
  const payload = {
    apiBase: document.getElementById('apiBase').value.trim() || window.location.origin,
    apiToken: document.getElementById('apiToken')?.value?.trim() || '',
    userId: document.getElementById('globalUserId')?.value?.trim() || '',
    language: document.getElementById('globalLanguage').value,
    profileMode: document.getElementById('globalProfileMode').value,
  };
  localStorage.setItem('careerCopilotUiSettings', JSON.stringify(payload));
  showBanner('Local settings saved.', 'success');
  try {
    await initializeProtectedData();
  } catch (error) {
    showBanner(`Saved, but loading data failed: ${error.message}`, 'error');
  }
}

function apiUrl(path) {
  const base = (document.getElementById('apiBase').value || window.location.origin).replace(/\/$/, '');
  return `${base}${path}`;
}

function authHeaders(extra = {}) {
  const headers = { ...extra };
  const token = document.getElementById('apiToken')?.value?.trim();
  const userId = document.getElementById('globalUserId')?.value?.trim();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (token && userId) headers['X-User-Id'] = userId;
  return headers;
}

async function apiFetch(path, options = {}) {
  const response = await fetch(apiUrl(path), { credentials: 'include', ...options, headers: authHeaders({ ...(options.headers || {}) }) });
  if (!response.ok) {
    let message = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
<<<<<<< HEAD
      message = body.detail || JSON.stringify(body);
=======
      const detail = body.detail;
      if (typeof detail === 'string') {
        message = detail;
      } else if (detail !== undefined) {
        message = JSON.stringify(detail);
      } else {
        message = JSON.stringify(body);
      }
>>>>>>> origin/Custumize-Prompt_pages
    } catch {}
    throw new Error(message);
  }
  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('application/json')) return response.json();
  return response.text();
}

function jsonOptions(payload) {
  return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) };
}

<<<<<<< HEAD
=======
function handleActionClick(event) {
  const button = event.target.closest('button[data-action]');
  if (!button) return;
  const action = button.dataset.action;
  if (!action) return;
  event.preventDefault();

  switch (action) {
    case 'clear-template':
      clearTemplateDraft(button.dataset.kind);
      break;
    case 'copy-profile':
      copyToClipboard(buildProfileExport(state.profile), 'Profile JSON copied to clipboard.');
      break;
    case 'export-profile':
      exportProfile();
      break;
    case 'copy-latest-result':
      copyLatestResult(button.dataset.resultKey);
      break;
    case 'export-latest-result':
      exportLatestResult(button.dataset.resultKey);
      break;
    case 'save-result-template':
      saveResultAsTemplate(button.dataset.workflow, button.dataset.resultKey);
      break;
    case 'submit-result-feedback':
      submitResultFeedback(button.dataset.workflow, button.dataset.resultKey, button.dataset.category, button.dataset.targetId);
      break;
    case 'copy-draft':
      copyDraft(button.dataset.draftId);
      break;
    case 'export-draft':
      exportDraft(button.dataset.draftId);
      break;
    case 'save-draft-template':
      saveDraftAsTemplate(button.dataset.draftId);
      break;
    case 'approve-draft':
      approveDraft(button.dataset.draftId);
      break;
    case 'reject-draft':
      rejectDraft(button.dataset.draftId);
      break;
    case 'archive-document':
      archiveDocument(button.dataset.docId);
      break;
    case 'restore-document':
      restoreDocument(button.dataset.docId);
      break;
    case 'delete-document':
      deleteDocument(button.dataset.docId);
      break;
    default:
      break;
  }
}

document.addEventListener('click', handleActionClick);
>>>>>>> origin/Custumize-Prompt_pages

function hasAccess() {
  return Boolean(state.auth?.authenticated);
}

function showAuthScreen(name) {
  document.querySelectorAll('[data-auth-screen]').forEach((panel) => panel.classList.toggle('active', panel.dataset.authScreen === name));
}

function isAdmin() {
  return ['owner', 'admin'].includes(state.auth?.role || '');
}

function updateAdminVisibility() {
  const adminTab = document.getElementById('adminNavTab');
  if (adminTab) adminTab.classList.toggle('hidden', !isAdmin());
  const activeTab = document.querySelector('.nav-tab.active')?.dataset.tab;
  if (!isAdmin() && activeTab === 'admin') setActiveTab('dashboard');
}

function updateShellVisibility() {
  const gate = document.getElementById('authGate');
  const shell = document.getElementById('appShell');
  const allowed = hasAccess();
  if (gate) gate.classList.toggle('hidden', allowed);
  if (shell) shell.classList.toggle('hidden', !allowed);
  if (!allowed) showAuthScreen('login');
  updateAdminVisibility();
}

async function handleSignup(event) {
  event.preventDefault();
  clearBanner();
  try {
    const payload = {
      username: document.getElementById('signupUsername').value.trim(),
      email: document.getElementById('signupEmail').value.trim(),
      display_name: document.getElementById('signupDisplayName').value.trim() || null,
      password: document.getElementById('signupPassword').value,
    };
    await apiFetch('/auth/signup', jsonOptions(payload));
    document.getElementById('signupForm').reset();
    showBanner('Account created. Log in now to unlock your workspace.', 'success');
    showAuthScreen('login');
  } catch (error) {
    showBanner(`Signup failed: ${error.message}`, 'error');
  }
}

async function handleLogin(event) {
  event.preventDefault();
  clearBanner();
  try {
    const payload = {
      identifier: document.getElementById('loginIdentifier').value.trim(),
      password: document.getElementById('loginPassword').value,
    };
    await apiFetch('/auth/login', jsonOptions(payload));
    document.getElementById('loginForm').reset();
    await loadAuthStatus();
    updateShellVisibility();
    await initializeProtectedData();
    showBanner('Logged in successfully. Start by ingesting your core data before creating presets.', 'success');
  } catch (error) {
    showBanner(`Login failed: ${error.message}`, 'error');
  }
}

async function handleLogout() {
  clearBanner();
  try {
    await apiFetch('/auth/logout', { method: 'POST' });
  } catch (error) {
    // still continue clearing UI state
  }
  state.auth = null;
  await loadAuthStatus();
  updateShellVisibility();
  resetProtectedPanels();
  setActiveTab('dashboard');
  showAuthScreen('login');
  showBanner('Logged out.', 'success');
}

function resetProtectedPanels() {
  document.getElementById('providerStatus').innerHTML = '<div class="muted">Log in to load provider status.</div>';
  document.getElementById('profileSummary').innerHTML = '<div class="muted">Log in to load your profile.</div>';
  document.getElementById('profileDetails').innerHTML = '<div class="muted">Log in to review your profile.</div>';
  document.getElementById('documentsResult').innerHTML = '<div class="muted">Log in to view ingested documents.</div>';
  document.getElementById('draftsResult').innerHTML = '<div class="muted">Log in to review drafts.</div>';
  document.getElementById('adminProviderStatus').innerHTML = '<div class="muted">Admin-only provider controls will appear for the owner account.</div>';
  document.getElementById('adminSettingsResult').innerHTML = '<div class="muted">Admin-only settings will appear for the owner account.</div>';
  document.getElementById('adminUsersResult').innerHTML = '<div class="muted">User workspace summaries will appear for the owner account.</div>';
  document.getElementById('observabilityMetrics').innerHTML = '<div class="muted">Observability is available on the Admin page for the owner account.</div>';
  document.getElementById('traceResult').innerHTML = '<div class="muted">No traces loaded.</div>';
  document.getElementById('auditResult').innerHTML = '<div class="muted">No audit log loaded.</div>';
  document.getElementById('dataModelSummary').innerHTML = '<div class="muted">No data summary loaded.</div>';
  const checklist = document.getElementById('onboardingChecklist');
  if (checklist) checklist.innerHTML = '<div class="muted">Log in first. Then ingest your data before saving presets.</div>';
}


async function initializeProtectedData() {
  await loadAuthStatus();
  if (!hasAccess()) {
    resetProtectedPanels();
    return;
  }
  const results = await Promise.allSettled([loadAllDiagnostics(), loadProfile(), loadDocuments(), loadDrafts(), loadPresets()]);
  const failure = results.find((item) => item.status === 'rejected');
  if (failure) throw failure.reason;
}

function showBanner(message, kind = 'success') {
  const banner = document.getElementById('banner');
  banner.textContent = message;
  banner.className = `banner ${kind}`;
}

function clearBanner() {
  const banner = document.getElementById('banner');
  banner.className = 'banner hidden';
  banner.textContent = '';
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function badge(label, kind) {
  return `<span class="badge ${kind}">${escapeHtml(label)}</span>`;
}

function textValue(value) {
  return `<span>${escapeHtml(String(value))}</span>`;
}

function splitComma(value) {
  return value.split(',').map((item) => item.trim()).filter(Boolean);
}

function splitLines(value) {
  return value.split('\n').map((item) => item.trim()).filter(Boolean);
}


function getField(form, name) {
  return form?.elements?.namedItem(name);
}

function getFieldValue(form, name) {
  const field = getField(form, name);
  if (!field) return '';
  if (field.type === 'checkbox') return Boolean(field.checked);
  return field.value ?? '';
}

function setFieldValue(form, name, value) {
  const field = getField(form, name);
  if (!field) return;
  if (field.type === 'checkbox') {
    field.checked = Boolean(value);
    return;
  }
  field.value = value ?? '';
}

function currentLanguage() {
  return document.getElementById('globalLanguage').value;
}

function currentProfileMode() {
  return document.getElementById('globalProfileMode').value;
}

function currentProfileModeLabel() {
  const selected = state.profileModes.find((mode) => mode.key === currentProfileMode() || mode.name === currentProfileMode());
  return selected?.name || currentProfileMode();
}

function activeTab() {
  return document.querySelector('.nav-tab.active')?.dataset.tab || 'dashboard';
}

function getFormTemplateDraft(kind) {
  const formId = kind === 'recruiter' ? 'recruiterForm' : kind === 'cover-letter' ? 'coverLetterForm' : null;
  if (!formId) return '';
  return document.getElementById(formId)?.dataset.templateDraft || '';
}

function setFormTemplateDraft(kind, templateDraft, label = 'Saved template') {
  const formId = kind === 'recruiter' ? 'recruiterForm' : kind === 'cover-letter' ? 'coverLetterForm' : null;
  const stateId = kind === 'recruiter' ? 'recruiterTemplateState' : kind === 'cover-letter' ? 'coverLetterTemplateState' : null;
  if (!formId || !stateId) return;
  const form = document.getElementById(formId);
  const box = document.getElementById(stateId);
  if (templateDraft) {
    form.dataset.templateDraft = templateDraft;
    form.dataset.templateLabel = label || 'Saved template';
    box.className = 'template-state';
<<<<<<< HEAD
    box.innerHTML = `<strong>Template active:</strong> ${escapeHtml(label || 'Saved template')}<div class="muted">${escapeHtml(templateDraft.slice(0, 180))}${templateDraft.length > 180 ? '…' : ''}</div><div class="table-actions"><button type="button" class="secondary" onclick="clearTemplateDraft('${kind}')">Clear template</button></div>`;
=======
    box.innerHTML = `<strong>Template active:</strong> ${escapeHtml(label || 'Saved template')}<div class="muted">${escapeHtml(templateDraft.slice(0, 180))}${templateDraft.length > 180 ? '…' : ''}</div><div class="table-actions"><button type="button" class="secondary" data-action="clear-template" data-kind="${kind}">Clear template</button></div>`;
>>>>>>> origin/Custumize-Prompt_pages
  } else {
    delete form.dataset.templateDraft;
    delete form.dataset.templateLabel;
    box.className = 'template-state muted';
    box.textContent = 'No reusable template selected.';
  }
}

function clearTemplateDraft(kind) {
  setFormTemplateDraft(kind, '', '');
  showBanner('Template cleared.', 'success');
}

function setActiveTab(tab) {
  if (tab === 'admin' && !isAdmin()) tab = 'dashboard';
  document.querySelectorAll('.nav-tab').forEach((button) => button.classList.toggle('active', button.dataset.tab === tab));
  document.querySelectorAll('.panel').forEach((panel) => panel.classList.toggle('active', panel.dataset.panel === tab));
  document.getElementById('pageTitle').textContent = tabMeta[tab].title;
  document.getElementById('pageSubtitle').textContent = tabMeta[tab].subtitle;
}

function hasConfiguredToken() {
  return Boolean(document.getElementById('apiToken')?.value?.trim());
}

function populateGlobalSettings() {
  const settings = getSettings();
  document.getElementById('apiBase').value = settings.apiBase;
  if (document.getElementById('apiToken')) document.getElementById('apiToken').value = settings.apiToken;
  if (document.getElementById('globalUserId')) document.getElementById('globalUserId').value = settings.userId;
  document.getElementById('globalLanguage').value = settings.language;
}

function normalizeMode(mode) {
  if (typeof mode === 'string') {
    return { key: mode.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, ''), name: mode, headline: mode, summary_focus: '', priority_skills: [], tone_overrides: [] };
  }
  return {
    key: mode.key || mode.name?.toLowerCase().replace(/[^a-z0-9]+/g, '-') || 'profile-mode',
    name: mode.name || mode.key || 'Profile mode',
    headline: mode.headline || mode.name || mode.key || 'Profile mode',
    summary_focus: mode.summary_focus || '',
    priority_skills: mode.priority_skills || [],
    tone_overrides: mode.tone_overrides || [],
  };
}

function updateProfileModes(options = []) {
  state.profileModes = (options.length ? options : ['Senior RPA Engineer', 'AI Engineer']).map(normalizeMode);
  const select = document.getElementById('globalProfileMode');
  const saved = getSettings().profileMode;
  select.innerHTML = '';
  state.profileModes.forEach((mode, index) => {
    const option = document.createElement('option');
    option.value = mode.key;
    option.textContent = mode.name;
    if (mode.key === saved || mode.name === saved || (!saved && index === 0)) option.selected = true;
    select.appendChild(option);
  });
  if (!select.value && state.profileModes.length) select.value = state.profileModes[0].key;
}

function renderOnboardingChecklist() {
  const container = document.getElementById('onboardingChecklist');
  if (!container) return;
  const documentCount = state.documents.length;
  const presetCount = Object.values(state.presetsByKind || {}).reduce((total, items) => total + (items?.length || 0), 0);
  const hasProfile = Boolean(state.profile);
  const steps = [
    { label: 'Load your profile', done: hasProfile, hint: hasProfile ? 'Profile loaded and ready.' : 'Profile will appear after login.' },
    { label: 'Ingest your CV, recruiter threads, job descriptions, and project notes', done: documentCount > 0, hint: documentCount > 0 ? `${documentCount} document(s) currently ingested.` : 'Go to Knowledge & Ingestion and add your data first.' },
    { label: 'Create presets after the knowledge base is ready', done: presetCount > 0, hint: presetCount > 0 ? `${presetCount} preset(s) saved.` : 'Once your sources are ingested, save your most useful workflows as presets.' },
  ];
  container.innerHTML = steps.map((step) => `<div class="table-row compact-row"><div class="step-pill ${step.done ? 'done' : 'pending'}">${step.done ? 'Done' : 'Next'}<\/div><h4>${escapeHtml(step.label)}<\/h4><div class="muted">${escapeHtml(step.hint)}<\/div><\/div>`).join('');
}

function renderStatus(status) {
  state.status = status;
  const container = document.getElementById('providerStatus');
  const entries = [
    ['LLM enabled', status.llm_enabled ? badge('Enabled', 'success') : badge('Disabled', 'warning')],
    ['LLM provider', textValue(status.llm_provider || '-')],
    ['LLM model', textValue(status.llm_model || '-')],
    ['Pinecone enabled', status.pinecone_enabled ? badge('Enabled', 'success') : badge('Disabled', 'warning')],
    ['Pinecone index', textValue(status.pinecone_index || '-')],
    ['Namespace', textValue(status.pinecone_namespace || '-')],
    ['Index host', status.pinecone_host_known ? badge('Known', 'success') : badge('Unknown', 'danger')],
    ['Auth enabled', status.auth_enabled ? badge('Enabled', 'success') : badge('Disabled', 'warning')],
    ['User', textValue(status.user_id || '-')],
    ['Chunk count', textValue(status.chunk_count)],
    ['Draft count', textValue(status.draft_count)],
    ['Generated outputs', textValue(status.generated_output_count || 0)],
    ['Approvals', textValue(status.approval_count || 0)],
    ['Feedback items', textValue(status.feedback_count || 0)],
  ];
  container.innerHTML = entries.map(([label, value]) => `<div class="status-row"><span class="muted">${escapeHtml(label)}</span><span>${value}</span></div>`).join('');
  document.getElementById('metricDrafts').textContent = status.draft_count;
}

function renderAuthStatus(auth) {
  state.auth = auth;
  updateShellVisibility();
  const container = document.getElementById('authStatus');
  if (!container) return;
  const entries = [
    ['Authenticated', auth.authenticated ? badge('Yes', 'success') : badge('No', auth.auth_enabled ? 'danger' : 'warning')],
    ['User ID', textValue(auth.user_id || '-')],
    ['Username', textValue(auth.username || '-')],
    ['Display name', textValue(auth.display_name || auth.actor || '-')],
    ['Email', textValue(auth.email || '-')],
    ['Role', textValue(auth.role || '-')],
    ['Auth source', textValue(auth.token_label || (auth.authenticated ? 'session' : '-'))],
  ];
  container.innerHTML = entries.map(([label, value]) => `<div class="status-row"><span class="muted">${escapeHtml(label)}</span><span>${value}</span></div>`).join('');
  updateAdminVisibility();
}

function renderObservability(summary) {
  state.observability = summary;
  const metrics = summary.metrics || {};
  const metricsContainer = document.getElementById('observabilityMetrics');
  const traceContainer = document.getElementById('traceResult');
  const auditContainer = document.getElementById('auditResult');
  const dataContainer = document.getElementById('dataModelSummary');
  if (metricsContainer) {
    const entries = [
      ['Request count', metrics.request_count || 0],
      ['Error count', metrics.error_count || 0],
      ['Average duration (ms)', metrics.average_duration_ms || 0],
      ['Workflow counts', JSON.stringify(metrics.workflow_counts || {})],
    ];
    metricsContainer.innerHTML = entries.map(([label, value]) => `<div class="status-row"><span class="muted">${escapeHtml(label)}</span><span>${escapeHtml(String(value))}</span></div>`).join('');
  }
  if (traceContainer) {
    const traces = summary.recent_traces || [];
    traceContainer.innerHTML = traces.length ? `<div class="table-list">${traces.slice(0, 12).map((trace) => `<div class="table-row compact-row"><h4>${escapeHtml(trace.method || 'REQ')} ${escapeHtml(trace.path || '/')}</h4><div class="muted">${escapeHtml(trace.timestamp || '')} · ${escapeHtml(String(trace.status_code || '-'))} · ${escapeHtml(String(trace.duration_ms || 0))} ms</div><div class="inline-tags small"><span>${escapeHtml(trace.trace_id || '-')}</span><span>${escapeHtml(trace.user_id || '-')}</span></div></div>`).join('')}</div>` : '<div class="muted">No traces yet.</div>';
  }
  if (auditContainer) {
    const events = summary.recent_audit_events || [];
    auditContainer.innerHTML = events.length ? `<div class="table-list">${events.slice(0, 12).map((item) => `<div class="table-row compact-row"><h4>${escapeHtml(item.category || 'event')} · ${escapeHtml(item.action || '')}</h4><div class="muted">${escapeHtml(item.timestamp || '')} · ${escapeHtml(item.status || '')}</div><div>${escapeHtml(item.actor || '-')}</div></div>`).join('')}</div>` : '<div class="muted">No audit events yet.</div>';
  }
  if (dataContainer) {
    const counts = summary.counts || {};
    dataContainer.innerHTML = `<div class="table-list">${Object.entries(counts).map(([key, value]) => `<div class="table-row compact-row"><h4>${escapeHtml(key)}</h4><div class="muted">${escapeHtml(String(value))}</div></div>`).join('')}</div>`;
  }
}

async function loadAuthStatus() {
  renderAuthStatus(await apiFetch('/auth/me'));
}

async function loadObservability() {
  if (!isAdmin()) {
    showBanner('Observability is available on the Admin page for the owner/admin account.', 'error');
    return;
  }
  renderObservability(await apiFetch('/admin/observability/summary'));
}

function renderDashboardProfile(profile) {
  const summary = document.getElementById('profileSummary');
  summary.innerHTML = `
    <div><strong>${escapeHtml(profile.profile_core.full_name)}</strong></div>
    <div class="muted">${escapeHtml(profile.profile_core.summary || '')}</div>
    <div class="inline-tags">${(profile.profile_modes || []).map((item) => `<span>${escapeHtml(item.name || item.headline || item.key)}</span>`).join('')}</div>
  `;
  document.getElementById('metricHeadlines').textContent = (profile.profile_core.headline_options || []).length;
  document.getElementById('metricExperiences').textContent = (profile.experiences || []).length;
  document.getElementById('metricProjects').textContent = (profile.projects || []).length;
}

function buildProfileModesSummary(modes = []) {
  if (!modes.length) return '<div class="muted">No profile modes configured.</div>';
  return `<div class="table-list">${modes.map((mode) => `
    <div class="table-row compact-row">
      <h4>${escapeHtml(mode.name)}</h4>
      <div class="muted">${escapeHtml(mode.key)}</div>
      <div>${escapeHtml(mode.summary_focus || 'No custom summary focus.')}</div>
      ${mode.priority_skills?.length ? `<div class="inline-tags">${mode.priority_skills.map((item) => `<span>${escapeHtml(item)}</span>`).join('')}</div>` : ''}
    </div>
  `).join('')}</div>`;
}

function renderProfileDetails(profile) {
  state.profile = profile;
  updateProfileModes(profile.profile_modes || profile.profile_core.headline_options || []);
  renderDashboardProfile(profile);
  const details = document.getElementById('profileDetails');
  const profileCore = profile.profile_core;
  details.innerHTML = `
    <div class="profile-block">
      <h4 class="section-title">Core</h4>
      <div class="kv-grid">
        <div class="kv-item"><div class="key">Name</div><div class="value">${escapeHtml(profileCore.full_name || '-')}</div></div>
        <div class="kv-item"><div class="key">Default language</div><div class="value">${escapeHtml(profileCore.default_language || '-')}</div></div>
        <div class="kv-item"><div class="key">Markets</div><div class="value">${escapeHtml((profileCore.markets || []).join(', ') || '-')}</div></div>
        <div class="kv-item"><div class="key">Work models</div><div class="value">${escapeHtml((profileCore.work_models || []).join(', ') || '-')}</div></div>
      </div>
    </div>
    <div class="profile-block">
      <h4 class="section-title">Profile modes</h4>
      ${buildProfileModesSummary(profile.profile_modes || [])}
    </div>
    <div class="profile-block">
      <h4 class="section-title">Salary strategy</h4>
      <div class="output-box">${escapeHtml(profileCore.salary_strategy || '')}</div>
    </div>
    <div class="profile-block">
      <h4 class="section-title">Communication rules</h4>
      <div class="inline-tags">${(profile.communication_rules.tone || []).map((item) => `<span>${escapeHtml(item)}</span>`).join('')}</div>
    </div>
<<<<<<< HEAD
    <div class="result-actions"><button type="button" class="secondary" onclick="copyToClipboard(buildProfileExport(state.profile), 'Profile JSON copied to clipboard.')">Copy JSON</button><button type="button" class="secondary" onclick="exportProfile()">Export JSON file</button></div>
=======
    <div class="result-actions"><button type="button" class="secondary" data-action="copy-profile">Copy JSON</button><button type="button" class="secondary" data-action="export-profile">Export JSON file</button></div>
>>>>>>> origin/Custumize-Prompt_pages
  `;

  const form = document.getElementById('customizationForm');
  form.summary.value = profileCore.summary || '';
  form.salary_strategy.value = profileCore.salary_strategy || '';
  form.default_language.value = profileCore.default_language || 'en';
  form.headline_options.value = (profileCore.headline_options || []).join('\n');
  form.target_roles.value = (profileCore.target_roles || []).join('\n');
  form.markets.value = (profileCore.markets || []).join(', ');
  form.work_models.value = (profileCore.work_models || []).join(', ');
  form.tone.value = (profile.communication_rules.tone || []).join(', ');
  form.style.value = (profile.communication_rules.style || []).join(', ');
  form.must_not.value = (profile.communication_rules.must_not || []).join('\n');
  form.certification_usage_rule.value = profile.communication_rules.certification_usage_rule || '';
  form.profile_modes_json.value = JSON.stringify(profile.profile_modes || [], null, 2);
  renderOnboardingChecklist();
}

function renderSources(sources = []) {
  if (!sources.length) return '<div class="muted">No sources returned.</div>';
  return `
    <div class="table-list">
      ${sources.map((source) => `
        <details class="table-row source-preview">
          <summary>
            <div>
              <strong>${escapeHtml(source.label)}</strong>
              <div class="muted">${escapeHtml(source.source)}${source.score != null ? ` · score ${escapeHtml(source.score)}` : ''}</div>
            </div>
            <div class="inline-tags small">${[
              source.document_type || null,
              source.chunk_type || null,
              source.role_family || null,
              source.source_type || null,
              ...(source.tags || [])
            ].filter(Boolean).slice(0, 6).map((item) => `<span>${escapeHtml(item)}</span>`).join('')}</div>
          </summary>
          <div class="source-meta-grid">
            <div><span class="key">Document ID</span><div class="value">${escapeHtml(source.document_id || '-')}</div></div>
            <div><span class="key">Document type</span><div class="value">${escapeHtml(source.document_type || '-')}</div></div>
            <div><span class="key">Chunk type</span><div class="value">${escapeHtml(source.chunk_type || '-')}</div></div>
            <div><span class="key">Role family</span><div class="value">${escapeHtml(source.role_family || '-')}</div></div>
            <div><span class="key">Verified</span><div class="value">${source.verified == null ? '-' : escapeHtml(String(source.verified))}</div></div>
            <div><span class="key">Language</span><div class="value">${escapeHtml(source.language || '-')}</div></div>
          </div>
          <div class="output-box">${escapeHtml(source.excerpt)}</div>
        </details>
      `).join('')}
    </div>
  `;
}

function renderList(title, items = []) {
  return `
    <section>
      <h4 class="section-title">${escapeHtml(title)}</h4>
      ${items.length ? `<ul class="list-block">${items.map((item) => `<li>${escapeHtml(item)}</li>`).join('')}</ul>` : '<div class="muted">None</div>'}
    </section>
  `;
}

function setLoading(button, loadingText) {
  const original = button.textContent;
  button.disabled = true;
  button.textContent = loadingText;
  return () => {
    button.disabled = false;
    button.textContent = original;
  };
}

function renderScoreBreakdown(items = []) {
  return `
    <section>
      <h4 class="section-title">Score breakdown</h4>
      <div class="table-list">
        ${items.map((item) => `
          <div class="table-row">
            <h4>${escapeHtml(item.label)}</h4>
            <div class="muted">${escapeHtml(item.score)} / ${escapeHtml(item.max_score)}</div>
            ${item.notes?.length ? `<ul class="list-block">${item.notes.map((note) => `<li>${escapeHtml(note)}</li>`).join('')}</ul>` : ''}
          </div>
        `).join('')}
      </div>
    </section>
  `;
}

function copyToClipboard(text, successMessage = 'Copied to clipboard.') {
  navigator.clipboard.writeText(text)
    .then(() => showBanner(successMessage, 'success'))
    .catch((error) => showBanner(`Copy failed: ${error.message}`, 'error'));
}

function downloadTextFile(filename, text, mimeType = 'text/plain;charset=utf-8') {
  const blob = new Blob([text], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  showBanner(`Exported ${filename}.`, 'success');
}

function sanitizeFilename(value) {
  return String(value || 'export').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80) || 'export';
}

function renderResultActions(config = {}) {
  const actions = [];
<<<<<<< HEAD
  if (config.copyHandler) actions.push(`<button type="button" class="secondary" onclick="${config.copyHandler}">Copy</button>`);
  if (config.exportHandler) actions.push(`<button type="button" class="secondary" onclick="${config.exportHandler}">Export as file</button>`);
=======
  if (config.copyAction) actions.push(`<button type="button" class="secondary" data-action="${config.copyAction}"${config.resultKey ? ` data-result-key="${config.resultKey}"` : ''}>Copy</button>`);
  if (config.exportAction) actions.push(`<button type="button" class="secondary" data-action="${config.exportAction}"${config.resultKey ? ` data-result-key="${config.resultKey}"` : ''}>Export as file</button>`);
>>>>>>> origin/Custumize-Prompt_pages
  return actions.length ? `<div class="result-actions">${actions.join('')}</div>` : '';
}

function renderFeedbackButtons(workflow, resultKey, approval = null) {
  const targetId = approval?.draft_id || (state.latestResults[resultKey]?.meta?.trace_id ?? '');
<<<<<<< HEAD
  const btn = (label, category) => `<button type="button" class="secondary" onclick="submitResultFeedback('${workflow}', '${resultKey}', '${category}', '${targetId}')">${escapeHtml(label)}</button>`;
  return `
    <section>
      <h4 class="section-title">Feedback</h4>
=======
  const btn = (label, category) => `<button type="button" class="secondary" data-action="submit-result-feedback" data-workflow="${workflow}" data-result-key="${resultKey}" data-category="${category}" data-target-id="${targetId}">${escapeHtml(label)}</button>`;
  return `
    <section>
      <h4 class="section-title">Feedback</h4>
      <p class="muted">Tell the system what worked or what should improve for the next draft.</p>
>>>>>>> origin/Custumize-Prompt_pages
      <div class="table-actions feedback-actions">
        ${btn('Good', 'good')}
        ${btn('Needs rewrite', 'needs_rewrite')}
        ${btn('Too generic', 'too_generic')}
        ${btn('Too AI-sounding', 'too_ai_sounding')}
      </div>
    </section>
  `;
}

<<<<<<< HEAD
=======
function renderOptionsSummary(options = {}) {
  const entries = Object.entries(options).filter(([, value]) => value != null && String(value).trim() !== '');
  if (!entries.length) return '';
  return `<section><h4 class="section-title">Request details</h4><div class="kv-grid">${entries.map(([label, value]) => `<div class="kv-item"><div class="key">${escapeHtml(label)}</div><div class="value">${escapeHtml(value)}</div></div>`).join('')}</div></section>`;
}

>>>>>>> origin/Custumize-Prompt_pages
function buildJobFitExport(result) {
  return [
    'Career Copilot - Job Fit Analysis',
    `Job title: ${result.job_title || '-'}`,
    `Company: ${result.company || '-'}`,
    `Profile mode: ${result.profile_mode || currentProfileModeLabel()}`,
<<<<<<< HEAD
=======
    `Focus area: ${result.focus_area || '-'}`,
    `Desired outcome: ${result.desired_outcome || '-'}`,
>>>>>>> origin/Custumize-Prompt_pages
    `Numeric score: ${result.numeric_score}`,
    `Rating: ${result.rating}`,
    `Recommended action: ${result.recommended_action}`,
    `Confidence: ${result.confidence}`,
    '', 'Recruiter angle:', result.recruiter_angle || '-', '', 'Rationale:', result.rationale || '-', '',
    'Matched strengths:', ...(result.matched_strengths || []).map((item) => `- ${item}`), '',
    'Matched skills:', ...(result.matched_skills || []).map((item) => `- ${item}`), '',
    'Matched experiences:', ...(result.matched_experiences || []).map((item) => `- ${item}`), '',
    'Matched projects:', ...(result.matched_projects || []).map((item) => `- ${item}`), '',
    'Open questions / gaps:', ...(result.gaps_or_open_questions || []).map((item) => `- ${item}`), '',
    'Positive signals:', ...(result.positive_signals || []).map((item) => `- ${item}`), '',
    'Negative signals:', ...(result.negative_signals || []).map((item) => `- ${item}`), '',
    'Sources used:', ...(result.sources_used || []).map((source) => `- ${source.label} | ${source.source} | ${source.excerpt}`),
  ].join('\n');
}

function buildWritingExport(kind, result) {
  const missing = result.missing_information || result.follow_up_questions || [];
<<<<<<< HEAD
  return [
    `Career Copilot - ${kind}`,
    `Profile mode: ${result.profile_mode || currentProfileModeLabel()}`,
=======
  const fields = [
    `Career Copilot - ${kind}`,
    `Profile mode: ${result.profile_mode || currentProfileModeLabel()}`,
  ];
  if (result.tone) fields.push(`Tone: ${result.tone}`);
  if (result.application_type) fields.push(`Reply type: ${result.application_type}`);
  if (result.motivation) fields.push(`Motivation: ${result.motivation}`);
  if (result.key_points) fields.push(`Key points: ${result.key_points}`);
  return [
    ...fields,
>>>>>>> origin/Custumize-Prompt_pages
    '', 'Draft:', result.draft || '-', '', 'Rationale:', result.rationale || '-', '',
    'Evidence map:', ...(result.evidence_map || []).map((item) => `- ${item}`), '',
    `${kind === 'Recruiter Reply' ? 'Follow-up questions' : 'Missing information'}:`, ...missing.map((item) => `- ${item}`), '',
    'Approval:', result.approval ? `- ${result.approval.status} (${result.approval.draft_id})` : '- none', '',
    'Sources used:', ...(result.sources_used || []).map((source) => `- ${source.label} | ${source.source} | ${source.excerpt}`),
  ].join('\n');
}

function buildStudyExport(result) {
  return [
    'Career Copilot - Study Explanation', '', 'Big picture:', result.big_picture || '-', '',
    'Examples:', ...(result.examples || []).map((item) => `- ${item}`), '',
    'Theory:', ...(result.theory || []).map((item) => `- ${item}`), '',
    'Step by step:', ...(result.step_by_step || []).map((item) => `- ${item}`), '',
    'Analogies:', ...(result.analogies || []).map((item) => `- ${item}`), '',
    'Q&A scenarios:', ...(result.qa_scenarios || []).map((item) => `- ${item}`), '',
    'Quiz:', ...((result.quiz || []).map((item) => `- ${item}`)), '',
    'Rationale:', result.rationale || '-', '',
    'Sources used:', ...(result.sources_used || []).map((source) => `- ${source.label} | ${source.source} | ${source.excerpt}`),
  ].join('\n');
}

function buildDraftExport(draft) {
  return [
    `Career Copilot Draft - ${draft.title}`,
    `Kind: ${draft.kind}`,
    `Status: ${draft.status}`,
    `Updated at: ${draft.updated_at}`,
    '', 'Draft:', draft.output_payload?.draft || '-', '',
    'Rationale:', draft.output_payload?.rationale || '-', '',
    'Notes:', draft.notes || '-',
  ].join('\n');
}

function buildProfileExport(profile) {
  return JSON.stringify(profile, null, 2);
}

function copyLatestResult(key) {
  const result = state.latestResults[key];
  if (!result) return showBanner('No result available to copy yet.', 'error');
  const builders = {
    jobFit: () => buildJobFitExport(result),
    recruiter: () => buildWritingExport('Recruiter Reply', result),
    coverLetter: () => buildWritingExport('Cover Letter', result),
    study: () => buildStudyExport(result),
  };
  copyToClipboard(builders[key](), 'Result copied to clipboard.');
}

function exportLatestResult(key) {
  const result = state.latestResults[key];
  if (!result) return showBanner('No result available to export yet.', 'error');
  const exporters = {
    jobFit: { text: buildJobFitExport(result), filename: `${sanitizeFilename(result.job_title || 'job-fit')}-job-fit.txt` },
    recruiter: { text: buildWritingExport('Recruiter Reply', result), filename: `${sanitizeFilename(result.job_title || result.company || 'recruiter-reply')}-recruiter-reply.txt` },
    coverLetter: { text: buildWritingExport('Cover Letter', result), filename: `${sanitizeFilename(result.job_title || result.company || 'cover-letter')}-cover-letter.txt` },
    study: { text: buildStudyExport(result), filename: `${sanitizeFilename(result.topic || 'study-notes')}-study-notes.txt` },
  };
  const selected = exporters[key];
  downloadTextFile(selected.filename, selected.text);
}

function copyDraft(draftId) {
  const draft = state.drafts.find((item) => item.id === draftId);
  if (!draft) return showBanner('Draft not found.', 'error');
  copyToClipboard(buildDraftExport(draft), 'Draft copied to clipboard.');
}

function exportDraft(draftId) {
  const draft = state.drafts.find((item) => item.id === draftId);
  if (!draft) return showBanner('Draft not found.', 'error');
  downloadTextFile(`${sanitizeFilename(draft.title)}.txt`, buildDraftExport(draft));
}

function exportProfile() {
  if (!state.profile) return showBanner('Profile not loaded yet.', 'error');
  downloadTextFile('career-copilot-profile.json', buildProfileExport(state.profile), 'application/json;charset=utf-8');
}

function renderApprovalBox(approval) {
<<<<<<< HEAD
  return `<section><h4 class="section-title">Approval status</h4><div class="output-box">Draft ${escapeHtml(approval.draft_id)} is ${escapeHtml(approval.status)}.</div></section>`;
=======
  const actions = approval?.status === 'pending_approval'
    ? `<div class="table-actions feedback-actions"><button type="button" class="success" data-action="approve-draft" data-draft-id="${escapeHtml(approval.draft_id)}">Approve</button><button type="button" class="danger" data-action="reject-draft" data-draft-id="${escapeHtml(approval.draft_id)}">Reject</button></div>`
    : '';
  return `<section><h4 class="section-title">Approval status</h4><div class="output-box">Draft ${escapeHtml(approval.draft_id)} is ${escapeHtml(approval.status)}.</div>${actions}</section>`;
>>>>>>> origin/Custumize-Prompt_pages
}

function groupPresets(presets = []) {
  const grouped = {};
  presets.forEach((preset) => {
    if (!grouped[preset.kind]) grouped[preset.kind] = [];
    grouped[preset.kind].push(preset);
  });
  return grouped;
}

function populatePresetSelect(kind) {
  const config = WORKFLOW_MAP[kind];
  if (!config) return;
  const select = document.getElementById(config.selectId);
  if (!select) return;
  const presets = state.presetsByKind[kind] || [];
  select.innerHTML = '<option value="">Select preset</option>' + presets.map((preset) => `<option value="${escapeHtml(preset.id)}">${escapeHtml(preset.name)}</option>`).join('');
}

async function loadPresets() {
  const result = await apiFetch('/presets');
  state.presetsByKind = groupPresets(result.presets || []);
  Object.keys(WORKFLOW_MAP).forEach(populatePresetSelect);
  renderOnboardingChecklist();
}

function collectPresetPayload(kind) {
  if (kind === 'job-fit') {
    const form = document.getElementById('jobFitForm');
<<<<<<< HEAD
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), description: getFieldValue(form, 'description'), language: currentLanguage(), profile_mode: currentProfileMode() };
  }
  if (kind === 'recruiter') {
    const form = document.getElementById('recruiterForm');
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), recruiter_message: getFieldValue(form, 'recruiter_message'), language: currentLanguage(), profile_mode: currentProfileMode(), template_draft: getFormTemplateDraft('recruiter') || undefined };
  }
  if (kind === 'cover-letter') {
    const form = document.getElementById('coverLetterForm');
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), description: getFieldValue(form, 'description'), language: currentLanguage(), profile_mode: currentProfileMode(), template_draft: getFormTemplateDraft('cover-letter') || undefined };
=======
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), description: getFieldValue(form, 'description'), focus_area: getFieldValue(form, 'focus_area') || null, desired_outcome: getFieldValue(form, 'desired_outcome') || null, language: currentLanguage(), profile_mode: currentProfileMode() };
  }
  if (kind === 'recruiter') {
    const form = document.getElementById('recruiterForm');
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), recruiter_message: getFieldValue(form, 'recruiter_message'), tone: getFieldValue(form, 'tone') || null, application_type: getFieldValue(form, 'application_type') || null, key_points: getFieldValue(form, 'key_points') || null, language: currentLanguage(), profile_mode: currentProfileMode(), template_draft: getFormTemplateDraft('recruiter') || undefined };
  }
  if (kind === 'cover-letter') {
    const form = document.getElementById('coverLetterForm');
    return { job_title: getFieldValue(form, 'job_title'), company: getFieldValue(form, 'company'), description: getFieldValue(form, 'description'), tone: getFieldValue(form, 'tone') || null, motivation: getFieldValue(form, 'motivation') || null, key_points: getFieldValue(form, 'key_points') || null, language: currentLanguage(), profile_mode: currentProfileMode(), template_draft: getFormTemplateDraft('cover-letter') || undefined };
>>>>>>> origin/Custumize-Prompt_pages
  }
  const form = document.getElementById('studyForm');
  return { topic: form.topic.value, include_quiz: form.include_quiz.checked, language: currentLanguage(), profile_mode: currentProfileMode() };
}

function applyPayloadToForm(kind, payload = {}) {
  if (payload.language) document.getElementById('globalLanguage').value = payload.language;
  if (payload.profile_mode) document.getElementById('globalProfileMode').value = payload.profile_mode;
  if (kind === 'job-fit') {
    const form = document.getElementById('jobFitForm');
    setFieldValue(form, 'job_title', payload.job_title || '');
    setFieldValue(form, 'company', payload.company || '');
    setFieldValue(form, 'description', payload.description || '');
<<<<<<< HEAD
=======
    setFieldValue(form, 'focus_area', payload.focus_area || '');
    setFieldValue(form, 'desired_outcome', payload.desired_outcome || '');
>>>>>>> origin/Custumize-Prompt_pages
  } else if (kind === 'recruiter') {
    const form = document.getElementById('recruiterForm');
    setFieldValue(form, 'job_title', payload.job_title || '');
    setFieldValue(form, 'company', payload.company || '');
    setFieldValue(form, 'recruiter_message', payload.recruiter_message || '');
<<<<<<< HEAD
=======
    setFieldValue(form, 'tone', payload.tone || '');
    setFieldValue(form, 'application_type', payload.application_type || '');
    setFieldValue(form, 'key_points', payload.key_points || '');
>>>>>>> origin/Custumize-Prompt_pages
    setFormTemplateDraft('recruiter', payload.template_draft || '', payload.name || 'Saved template');
  } else if (kind === 'cover-letter') {
    const form = document.getElementById('coverLetterForm');
    setFieldValue(form, 'job_title', payload.job_title || '');
    setFieldValue(form, 'company', payload.company || '');
    setFieldValue(form, 'description', payload.description || '');
<<<<<<< HEAD
=======
    setFieldValue(form, 'tone', payload.tone || '');
    setFieldValue(form, 'motivation', payload.motivation || '');
    setFieldValue(form, 'key_points', payload.key_points || '');
>>>>>>> origin/Custumize-Prompt_pages
    setFormTemplateDraft('cover-letter', payload.template_draft || '', payload.name || 'Saved template');
  } else if (kind === 'study') {
    const form = document.getElementById('studyForm');
    setFieldValue(form, 'topic', payload.topic || '');
    setFieldValue(form, 'include_quiz', Boolean(payload.include_quiz));
  }
}

async function applyPreset(kind) {
  const select = document.getElementById(WORKFLOW_MAP[kind].selectId);
  const selectedId = select.value;
  if (!selectedId) return showBanner('Select a preset first.', 'error');
  const preset = (state.presetsByKind[kind] || []).find((item) => item.id === selectedId);
  if (!preset) return showBanner('Preset not found.', 'error');
  applyPayloadToForm(kind, { ...(preset.payload || {}), name: preset.name });
  showBanner(`Applied preset: ${preset.name}.`, 'success');
}

async function savePreset(kind) {
  const name = window.prompt('Preset name');
  if (!name) return;
  const description = window.prompt('Optional description', '');
  try {
    await apiFetch('/presets', jsonOptions({ kind, name, description: description || null, payload: collectPresetPayload(kind) }));
    await loadPresets();
    showBanner(`Preset '${name}' saved.`, 'success');
  } catch (error) {
    showBanner(`Saving preset failed: ${error.message}`, 'error');
  }
}

async function saveResultAsTemplate(kind, resultKey) {
  const result = state.latestResults[resultKey];
  if (!result?.draft) return showBanner('No draft available to save as template.', 'error');
  const baseName = kind === 'recruiter' ? 'Recruiter reply template' : 'Cover letter template';
  const name = window.prompt('Template name', `${baseName} ${new Date().toISOString().slice(0, 10)}`);
  if (!name) return;
  const description = window.prompt('Optional description', 'Template saved from a generated draft.');
  try {
    const payload = { ...collectPresetPayload(kind), template_draft: result.draft, template_source: 'result' };
    await apiFetch('/presets', jsonOptions({ kind, name, description: description || null, payload }));
    await loadPresets();
    setFormTemplateDraft(kind, result.draft, name);
    showBanner(`Template '${name}' saved.`, 'success');
  } catch (error) {
    showBanner(`Saving template failed: ${error.message}`, 'error');
  }
}

async function saveDraftAsTemplate(draftId) {
  const draft = state.drafts.find((item) => item.id === draftId);
  if (!draft?.output_payload?.draft) return showBanner('Draft not found.', 'error');
  const kind = draft.kind === 'recruiter_reply' ? 'recruiter' : draft.kind === 'cover_letter' ? 'cover-letter' : null;
  if (!kind) return showBanner('Only recruiter replies and cover letters can be reused as templates.', 'error');
  const name = window.prompt('Template name', `${draft.title} template`);
  if (!name) return;
  const description = window.prompt('Optional description', 'Template saved from an approval draft.');
  try {
    const payload = { ...(draft.input_payload || {}), template_draft: draft.output_payload.draft, template_source: 'draft' };
    await apiFetch('/presets', jsonOptions({ kind, name, description: description || null, payload }));
    await loadPresets();
    setFormTemplateDraft(kind, draft.output_payload.draft, name);
    showBanner(`Template '${name}' saved.`, 'success');
  } catch (error) {
    showBanner(`Saving template failed: ${error.message}`, 'error');
  }
}

function applyIngestionShortcut(shortcutKey, target) {
  const shortcut = INGESTION_SHORTCUTS[shortcutKey];
  if (!shortcut) return;
  if (target === 'upload') {
    const form = document.getElementById('ingestUploadForm');
    form.source_type.value = shortcut.source_type;
    form.document_type.value = shortcut.document_type === 'cv' ? 'cv' : shortcut.document_type;
    form.tags.value = shortcut.tags;
  } else {
    const form = document.getElementById('ingestTextForm');
    form.label.value = shortcut.label;
    form.source_type.value = shortcut.source_type;
    form.document_type.value = shortcut.document_type;
    form.tags.value = shortcut.tags;
  }
  showBanner(`Shortcut applied: ${shortcut.label}.`, 'success');
}

async function submitResultFeedback(workflow, resultKey, category, targetId) {
  const result = state.latestResults[resultKey];
  if (!result) return showBanner('No result available for feedback yet.', 'error');
  try {
    await apiFetch('/feedback', jsonOptions({
      workflow,
      category,
      target_type: targetId?.startsWith('draft_') ? 'draft' : 'result',
      target_id: targetId || result.meta?.trace_id || null,
      profile_mode: result.profile_mode || currentProfileMode(),
      source_labels: (result.sources_used || []).map((item) => item.label),
    }));
<<<<<<< HEAD
=======
    await loadAllDiagnostics();
>>>>>>> origin/Custumize-Prompt_pages
    showBanner(`Feedback recorded: ${category}.`, 'success');
  } catch (error) {
    showBanner(`Feedback failed: ${error.message}`, 'error');
  }
}

async function loadStatus() {
  renderStatus(await apiFetch('/workspace/status'));
}

function renderAdminSettings(settings) {
  state.adminSettings = settings;
  const container = document.getElementById('adminSettingsResult');
  const entries = [
    ['Environment', settings.app_env || '-'],
    ['Open signup', settings.users_open_signup ? 'Yes' : 'No'],
    ['Owner emails', (settings.owner_emails || []).join(', ') || '-'],
    ['Owner usernames', (settings.owner_usernames || []).join(', ') || '-'],
    ['Session TTL (hours)', settings.session_ttl_hours || '-'],
    ['Allowed origins', (settings.allowed_origins || []).join(', ') || '-'],
    ['Allowed hosts', (settings.allowed_hosts || []).join(', ') || '-'],
  ];
  container.innerHTML = entries.map(([label, value]) => `<div class="status-row"><span class="muted">${escapeHtml(label)}</span><span>${escapeHtml(String(value))}</span></div>`).join('');
}

function renderAdminUsers(users) {
  state.adminUsers = users || [];
  const container = document.getElementById('adminUsersResult');
  if (!users?.length) {
    container.innerHTML = '<div class="muted">No user accounts found.</div>';
    return;
  }
  container.innerHTML = `<div class="table-list">${users.map((user) => `
    <div class="table-row compact-row">
      <h4>${escapeHtml(user.display_name || user.username || user.user_id)}</h4>
      <div class="muted">${escapeHtml(user.email || '-')} · ${escapeHtml(user.role || 'user')}</div>
      <div class="source-meta-grid">
        <div><span class="key">Docs</span><div class="value">${escapeHtml(String(user.document_count || 0))}</div></div>
        <div><span class="key">Active docs</span><div class="value">${escapeHtml(String(user.active_document_count || 0))}</div></div>
        <div><span class="key">Drafts</span><div class="value">${escapeHtml(String(user.draft_count || 0))}</div></div>
        <div><span class="key">Outputs</span><div class="value">${escapeHtml(String(user.generated_output_count || 0))}</div></div>
      </div>
      <div class="muted">Last login: ${escapeHtml(user.last_login_at || 'Never')}</div>
    </div>`).join('')}</div>`;
}

async function loadAdminPage() {
  if (!isAdmin()) {
    resetProtectedPanels();
    return;
  }
  const results = await Promise.allSettled([
    apiFetch('/admin/status'),
    apiFetch('/admin/settings'),
    apiFetch('/admin/users'),
    apiFetch('/admin/observability/summary'),
  ]);
  const [statusResult, settingsResult, usersResult, observabilityResult] = results;
  if (statusResult.status === 'fulfilled') {
    state.adminStatus = statusResult.value;
    const container = document.getElementById('adminProviderStatus');
    const status = statusResult.value;
    const entries = [
      ['LLM enabled', status.llm_enabled ? 'Yes' : 'No'],
      ['LLM provider', status.llm_provider || '-'],
      ['LLM model', status.llm_model || '-'],
      ['Pinecone enabled', status.pinecone_enabled ? 'Yes' : 'No'],
      ['Pinecone index', status.pinecone_index || '-'],
      ['Namespace', status.pinecone_namespace || '-'],
      ['Workspace user', status.user_id || '-'],
      ['Chunks', status.chunk_count || 0],
      ['Drafts', status.draft_count || 0],
    ];
    container.innerHTML = entries.map(([label, value]) => `<div class="status-row"><span class="muted">${escapeHtml(label)}</span><span>${escapeHtml(String(value))}</span></div>`).join('');
  }
  if (settingsResult.status === 'fulfilled') renderAdminSettings(settingsResult.value);
  if (usersResult.status === 'fulfilled') renderAdminUsers(usersResult.value);
  if (observabilityResult.status === 'fulfilled') renderObservability(observabilityResult.value);
}

async function loadAllDiagnostics() {
  await loadAuthStatus();
  const results = await Promise.allSettled([loadStatus()]);
  results.forEach((result) => {
    if (result.status === 'rejected') console.warn(result.reason);
  });
  if (isAdmin()) await loadAdminPage();
}

async function loadProfile() {
  renderProfileDetails(await apiFetch('/profile'));
}

async function loadDocuments() {
  const result = await apiFetch('/ingestion/documents?include_archived=true');
  state.documents = result.documents || [];
  const container = document.getElementById('documentsResult');
  if (!result.documents.length) {
    container.innerHTML = '<div class="muted">No user-ingested documents yet. Start by adding your CV, project notes, recruiter messages, or target job descriptions.</div>';
    renderOnboardingChecklist();
    return;
  }
  container.innerHTML = `
    <div class="table-list">
      ${result.documents.map((doc) => `
        <div class="table-row ${doc.status === 'archived' ? 'archived-row' : ''}">
          <h4>${escapeHtml(doc.label)}</h4>
          <div class="muted">${escapeHtml(doc.source)} · ${escapeHtml(doc.chunk_count)} chunks · ${escapeHtml(doc.document_type || 'general_note')} · ${escapeHtml(doc.status || 'active')}</div>
          ${doc.preview ? `<div>${escapeHtml(doc.preview)}</div>` : ''}
          <div class="source-meta-grid">
            <div><span class="key">Source type</span><div class="value">${escapeHtml(doc.source_type || '-')}</div></div>
            <div><span class="key">Language</span><div class="value">${escapeHtml(doc.language || '-')}</div></div>
            <div><span class="key">Embedding</span><div class="value">${escapeHtml(doc.embedding_status || '-')}</div></div>
          </div>
          ${doc.tags.length ? `<div class="inline-tags">${doc.tags.map((tag) => `<span>${escapeHtml(tag)}</span>`).join('')}</div>` : ''}
          <div class="table-actions">
<<<<<<< HEAD
            ${doc.status === 'archived' ? `<button type="button" class="secondary" onclick="restoreDocument('${doc.document_id}')">Restore</button>` : `<button type="button" class="secondary" onclick="archiveDocument('${doc.document_id}')">Archive</button>`}
            <button type="button" class="danger" onclick="deleteDocument('${doc.document_id}')">Delete</button>
=======
            ${doc.status === 'archived' ? `<button type="button" class="secondary" data-action="restore-document" data-doc-id="${doc.document_id}">Restore</button>` : `<button type="button" class="secondary" data-action="archive-document" data-doc-id="${doc.document_id}">Archive</button>`}
            <button type="button" class="danger" data-action="delete-document" data-doc-id="${doc.document_id}">Delete</button>
>>>>>>> origin/Custumize-Prompt_pages
          </div>
        </div>
      `).join('')}
    </div>
  `;
  renderOnboardingChecklist();
}

async function loadDrafts() {
  const result = await apiFetch('/drafts');
  state.drafts = result.drafts;
  const container = document.getElementById('draftsResult');
  if (!result.drafts.length) {
    container.innerHTML = '<div class="muted">No drafts generated yet.</div>';
    return;
  }
  container.innerHTML = `
    <div class="table-list">
      ${result.drafts.map((draft) => `
        <div class="table-row">
          <h4>${escapeHtml(draft.title)}</h4>
          <div class="muted">${escapeHtml(draft.kind)} · ${escapeHtml(draft.status)} · ${escapeHtml(draft.updated_at)}</div>
          <pre>${escapeHtml(draft.output_payload.draft || '')}</pre>
          ${draft.notes ? `<div class="muted">Notes: ${escapeHtml(draft.notes)}</div>` : ''}
          <div class="table-actions">
<<<<<<< HEAD
            <button type="button" class="secondary" onclick="copyDraft('${draft.id}')">Copy</button>
            <button type="button" class="secondary" onclick="exportDraft('${draft.id}')">Export as file</button>
            <button type="button" class="secondary" onclick="saveDraftAsTemplate('${draft.id}')">Reuse as template</button>
            ${draft.status === 'pending_approval' ? `<button class="success" onclick="approveDraft('${draft.id}')">Approve</button><button class="danger" onclick="rejectDraft('${draft.id}')">Reject</button>` : ''}
=======
            <button type="button" class="secondary" data-action="copy-draft" data-draft-id="${draft.id}">Copy</button>
            <button type="button" class="secondary" data-action="export-draft" data-draft-id="${draft.id}">Export as file</button>
            <button type="button" class="secondary" data-action="save-draft-template" data-draft-id="${draft.id}">Reuse as template</button>
            ${draft.status === 'pending_approval' ? `<button class="success" data-action="approve-draft" data-draft-id="${draft.id}">Approve</button><button class="danger" data-action="reject-draft" data-draft-id="${draft.id}">Reject</button>` : ''}
>>>>>>> origin/Custumize-Prompt_pages
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

async function approveDraft(draftId) {
  try {
    await apiFetch(`/drafts/${draftId}/approve`, jsonOptions({ notes: 'Approved from UI.' }));
    showBanner('Draft approved.', 'success');
    await Promise.all([loadDrafts(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Draft approval failed: ${error.message}`, 'error');
  }
}

async function rejectDraft(draftId) {
  const notes = window.prompt('Optional rejection note', 'Needs rewriting / adjust tone');
  try {
    await apiFetch(`/drafts/${draftId}/reject`, jsonOptions({ notes: notes || '' }));
    showBanner('Draft rejected.', 'success');
    await Promise.all([loadDrafts(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Draft rejection failed: ${error.message}`, 'error');
  }
}

window.approveDraft = approveDraft;
window.rejectDraft = rejectDraft;
window.copyLatestResult = copyLatestResult;
window.exportLatestResult = exportLatestResult;
window.copyDraft = copyDraft;
window.exportDraft = exportDraft;
window.exportProfile = exportProfile;
window.copyToClipboard = copyToClipboard;
window.buildProfileExport = buildProfileExport;
window.submitResultFeedback = submitResultFeedback;
window.saveResultAsTemplate = saveResultAsTemplate;
window.saveDraftAsTemplate = saveDraftAsTemplate;
window.clearTemplateDraft = clearTemplateDraft;
window.archiveDocument = archiveDocument;
window.restoreDocument = restoreDocument;
window.deleteDocument = deleteDocument;

async function handleJobFitSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Analyzing...');
  try {
    const jobTitle = getFieldValue(form, 'job_title');
    const company = getFieldValue(form, 'company');
<<<<<<< HEAD
    const description = getFieldValue(form, 'description');
    const result = await apiFetch('/job-fit/analyze', jsonOptions({ job_title: jobTitle, company: company || null, description, language: currentLanguage(), profile_mode: currentProfileMode() }));
    result.job_title = jobTitle;
    result.company = company || null;
=======
    const focusArea = getFieldValue(form, 'focus_area');
    const desiredOutcome = getFieldValue(form, 'desired_outcome');
    const description = getFieldValue(form, 'description');
    const result = await apiFetch('/job-fit/analyze', jsonOptions({ job_title: jobTitle, company: company || null, focus_area: focusArea || null, desired_outcome: desiredOutcome || null, description, language: currentLanguage(), profile_mode: currentProfileMode() }));
    result.job_title = jobTitle;
    result.company = company || null;
    result.focus_area = focusArea || null;
    result.desired_outcome = desiredOutcome || null;
>>>>>>> origin/Custumize-Prompt_pages
    result.profile_mode = currentProfileModeLabel();
    state.latestResults.jobFit = result;
    document.getElementById('jobFitResult').innerHTML = `
      <article class="card result-card">
        <h3>Job fit result</h3>
        <div class="result-body">
          ${renderResultActions({ copyHandler: "copyLatestResult('jobFit')", exportHandler: "exportLatestResult('jobFit')" })}
<<<<<<< HEAD
=======
          ${renderOptionsSummary({ 'Focus area': result.focus_area, 'Desired outcome': result.desired_outcome })}
>>>>>>> origin/Custumize-Prompt_pages
          <div class="kv-grid">
            <div class="kv-item"><div class="key">Numeric score</div><div class="value">${escapeHtml(result.numeric_score)}</div></div>
            <div class="kv-item"><div class="key">Rating</div><div class="value">${escapeHtml(result.rating)}</div></div>
            <div class="kv-item"><div class="key">Recommended action</div><div class="value">${escapeHtml(result.recommended_action)}</div></div>
            <div class="kv-item"><div class="key">Confidence</div><div class="value">${escapeHtml(result.confidence)}</div></div>
          </div>
          <section><h4 class="section-title">Recruiter angle</h4><div class="output-box">${escapeHtml(result.recruiter_angle)}</div></section>
          <section><h4 class="section-title">Rationale</h4><div class="output-box">${escapeHtml(result.rationale)}</div></section>
          ${renderScoreBreakdown(result.score_breakdown)}
          ${renderList('Matched strengths', result.matched_strengths)}
          ${renderList('Matched skills', result.matched_skills)}
          ${renderList('Matched experiences', result.matched_experiences)}
          ${renderList('Matched projects', result.matched_projects)}
          ${renderList('Open questions / gaps', result.gaps_or_open_questions)}
          ${renderList('Positive signals', result.positive_signals)}
          ${renderList('Negative signals', result.negative_signals)}
          ${renderFeedbackButtons('job-fit', 'jobFit')}
          <section><h4 class="section-title">Sources used</h4>${renderSources(result.sources_used)}</section>
        </div>
      </article>
    `;
<<<<<<< HEAD
=======
    showBanner('Job fit analysis complete. Review results and refine the focus or desired outcome as needed.', 'success');
>>>>>>> origin/Custumize-Prompt_pages
  } catch (error) {
    showBanner(`Job fit analysis failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleRecruiterSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Generating...');
  try {
    const recruiterMessage = getFieldValue(form, 'recruiter_message');
    const company = getFieldValue(form, 'company');
    const jobTitle = getFieldValue(form, 'job_title');
<<<<<<< HEAD
    const result = await apiFetch('/writing/recruiter-reply', jsonOptions({ recruiter_message: recruiterMessage, language: currentLanguage(), profile_mode: currentProfileMode(), company: company || null, job_title: jobTitle || null, template_draft: getFormTemplateDraft('recruiter') || null }));
    result.job_title = jobTitle || null;
    result.company = company || null;
=======
    const tone = getFieldValue(form, 'tone');
    const applicationType = getFieldValue(form, 'application_type');
    const keyPoints = getFieldValue(form, 'key_points');
    const result = await apiFetch('/writing/recruiter-reply', jsonOptions({ recruiter_message: recruiterMessage, language: currentLanguage(), profile_mode: currentProfileMode(), company: company || null, job_title: jobTitle || null, tone: tone || null, application_type: applicationType || null, key_points: keyPoints || null, template_draft: getFormTemplateDraft('recruiter') || null }));
    result.job_title = jobTitle || null;
    result.company = company || null;
    result.tone = tone || null;
    result.application_type = applicationType || null;
    result.key_points = keyPoints || null;
>>>>>>> origin/Custumize-Prompt_pages
    result.profile_mode = currentProfileModeLabel();
    state.latestResults.recruiter = result;
    document.getElementById('recruiterResult').innerHTML = `
      <article class="card result-card">
        <h3>Recruiter reply draft</h3>
        <div class="result-body">
<<<<<<< HEAD
          ${renderResultActions({ copyHandler: "copyLatestResult('recruiter')", exportHandler: "exportLatestResult('recruiter')" })}<div class="table-actions"><button type="button" class="secondary" onclick="saveResultAsTemplate('recruiter', 'recruiter')">Reuse as template</button></div>
=======
          ${renderResultActions({ copyAction: 'copy-latest-result', exportAction: 'export-latest-result', resultKey: 'recruiter' })}
          ${renderOptionsSummary({ Tone: result.tone, 'Reply type': result.application_type, 'Key points': result.key_points })}
          <div class="table-actions"><button type="button" class="secondary" data-action="save-result-template" data-workflow="recruiter" data-result-key="recruiter">Reuse as template</button></div>
>>>>>>> origin/Custumize-Prompt_pages
          <section><h4 class="section-title">Draft</h4><div class="output-box">${escapeHtml(result.draft)}</div></section>
          <section><h4 class="section-title">Rationale</h4><div class="output-box">${escapeHtml(result.rationale)}</div></section>
          ${renderList('Evidence map', result.evidence_map)}
          ${renderList('Follow-up questions', result.follow_up_questions)}
          ${renderApprovalBox(result.approval)}
          ${renderFeedbackButtons('recruiter', 'recruiter', result.approval)}
          <section><h4 class="section-title">Sources used</h4>${renderSources(result.sources_used)}</section>
        </div>
      </article>
    `;
<<<<<<< HEAD
=======
    showBanner('Recruiter reply created. Save the best drafts as templates or approve later in Drafts & Approvals.', 'success');
>>>>>>> origin/Custumize-Prompt_pages
    await Promise.all([loadDrafts(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Recruiter reply generation failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleCoverLetterSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Generating...');
  try {
    const jobTitle = getFieldValue(form, 'job_title');
    const company = getFieldValue(form, 'company');
    const description = getFieldValue(form, 'description');
<<<<<<< HEAD
    const result = await apiFetch('/writing/cover-letter', jsonOptions({ job_title: jobTitle, company, description, language: currentLanguage(), profile_mode: currentProfileMode(), template_draft: getFormTemplateDraft('cover-letter') || null }));
    result.job_title = jobTitle;
    result.company = company;
=======
    const tone = getFieldValue(form, 'tone');
    const motivation = getFieldValue(form, 'motivation');
    const keyPoints = getFieldValue(form, 'key_points');
    const result = await apiFetch('/writing/cover-letter', jsonOptions({ job_title: jobTitle, company, description, language: currentLanguage(), profile_mode: currentProfileMode(), tone: tone || null, motivation: motivation || null, key_points: keyPoints || null, template_draft: getFormTemplateDraft('cover-letter') || null }));
    result.job_title = jobTitle;
    result.company = company;
    result.tone = tone || null;
    result.motivation = motivation || null;
    result.key_points = keyPoints || null;
>>>>>>> origin/Custumize-Prompt_pages
    result.profile_mode = currentProfileModeLabel();
    state.latestResults.coverLetter = result;
    document.getElementById('coverLetterResult').innerHTML = `
      <article class="card result-card">
        <h3>Cover letter draft</h3>
        <div class="result-body">
<<<<<<< HEAD
          ${renderResultActions({ copyHandler: "copyLatestResult('coverLetter')", exportHandler: "exportLatestResult('coverLetter')" })}<div class="table-actions"><button type="button" class="secondary" onclick="saveResultAsTemplate('cover-letter', 'coverLetter')">Reuse as template</button></div>
=======
          ${renderResultActions({ copyAction: 'copy-latest-result', exportAction: 'export-latest-result', resultKey: 'coverLetter' })}
          ${renderOptionsSummary({ Tone: result.tone, Motivation: result.motivation, 'Key points': result.key_points })}
          <div class="table-actions"><button type="button" class="secondary" data-action="save-result-template" data-workflow="cover-letter" data-result-key="coverLetter">Reuse as template</button></div>
>>>>>>> origin/Custumize-Prompt_pages
          <section><h4 class="section-title">Draft</h4><div class="output-box">${escapeHtml(result.draft)}</div></section>
          <section><h4 class="section-title">Rationale</h4><div class="output-box">${escapeHtml(result.rationale)}</div></section>
          ${renderList('Evidence map', result.evidence_map)}
          ${renderList('Missing information', result.missing_information)}
          ${renderApprovalBox(result.approval)}
          ${renderFeedbackButtons('cover-letter', 'coverLetter', result.approval)}
          <section><h4 class="section-title">Sources used</h4>${renderSources(result.sources_used)}</section>
        </div>
      </article>
    `;
<<<<<<< HEAD
=======
    showBanner('Cover letter generated. You can approve the draft or use it to create a reusable template.', 'success');
>>>>>>> origin/Custumize-Prompt_pages
    await Promise.all([loadDrafts(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Cover letter generation failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleStudySubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Generating...');
  try {
    const result = await apiFetch('/study/explain', jsonOptions({ topic: form.topic.value, language: currentLanguage(), include_quiz: form.include_quiz.checked, profile_mode: currentProfileMode() }));
    result.topic = form.topic.value;
    result.profile_mode = currentProfileModeLabel();
    state.latestResults.study = result;
    document.getElementById('studyResult').innerHTML = `
      <article class="card result-card">
        <h3>Study explanation</h3>
        <div class="result-body">
          ${renderResultActions({ copyHandler: "copyLatestResult('study')", exportHandler: "exportLatestResult('study')" })}
          <section><h4 class="section-title">Big picture</h4><div class="output-box">${escapeHtml(result.big_picture)}</div></section>
          ${renderList('Examples', result.examples)}
          ${renderList('Theory', result.theory)}
          ${renderList('Step by step', result.step_by_step)}
          ${renderList('Analogies', result.analogies)}
          ${renderList('Q&A scenarios', result.qa_scenarios)}
          ${result.quiz ? renderList('Quiz', result.quiz) : ''}
          <section><h4 class="section-title">Rationale</h4><div class="output-box">${escapeHtml(result.rationale)}</div></section>
          ${renderFeedbackButtons('study', 'study')}
          <section><h4 class="section-title">Sources used</h4>${renderSources(result.sources_used)}</section>
        </div>
      </article>
    `;
  } catch (error) {
    showBanner(`Study generation failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleCustomizationSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Saving...');
  try {
    let profileModes = [];
    if (form.profile_modes_json.value.trim()) profileModes = JSON.parse(form.profile_modes_json.value);
    const payload = {
      profile_core: {
        summary: form.summary.value,
        salary_strategy: form.salary_strategy.value,
        default_language: form.default_language.value,
        headline_options: splitLines(form.headline_options.value),
        target_roles: splitLines(form.target_roles.value),
        markets: splitComma(form.markets.value),
        work_models: splitComma(form.work_models.value),
      },
      communication_rules: {
        tone: splitComma(form.tone.value),
        style: splitComma(form.style.value),
        must_not: splitLines(form.must_not.value),
        certification_usage_rule: form.certification_usage_rule.value,
      },
      profile_modes: profileModes,
    };
    const profile = await apiFetch('/profile/customization', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    renderProfileDetails(profile);
    showBanner('Backend customization saved.', 'success');
  } catch (error) {
    showBanner(`Saving customization failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleIngestTextSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Ingesting...');
  try {
    const result = await apiFetch('/ingestion/text', jsonOptions({
      label: form.label.value,
      text: form.text.value,
      source_type: form.source_type.value || 'manual',
      document_type: form.document_type.value,
      language: form.language.value,
      tags: splitComma(form.tags.value),
      auto_sync_pinecone: form.auto_sync_pinecone.checked,
    }));
    showBanner(`Created ${result.chunks_created} chunks from ${result.label}.`, 'success');
    form.reset();
    form.document_type.value = 'general_note';
    form.language.value = currentLanguage();
    await Promise.all([loadDocuments(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Text ingestion failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function handleIngestUploadSubmit(event) {
  event.preventDefault();
  clearBanner();
  const form = event.currentTarget;
  const reset = setLoading(form.querySelector('button[type="submit"]'), 'Uploading...');
  try {
    const body = new FormData();
    body.append('file', form.file.files[0]);
    body.append('source_type', form.source_type.value || 'upload');
    body.append('document_type', form.document_type.value || 'auto');
    body.append('language', form.language.value || currentLanguage());
    body.append('tags', form.tags.value || '');
    body.append('auto_sync_pinecone', form.auto_sync_pinecone.checked ? 'true' : 'false');
    const result = await apiFetch('/ingestion/upload', { method: 'POST', body });
    showBanner(`Uploaded ${result.label} and created ${result.chunks_created} chunks.`, 'success');
    form.reset();
    form.document_type.value = 'auto';
    form.language.value = currentLanguage();
    await Promise.all([loadDocuments(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`File ingestion failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function archiveDocument(documentId) {
  try {
    await apiFetch(`/ingestion/documents/${documentId}/archive`, { method: 'POST' });
    showBanner('Document archived.', 'success');
    await Promise.all([loadDocuments(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Archiving failed: ${error.message}`, 'error');
  }
}

async function restoreDocument(documentId) {
  try {
    await apiFetch(`/ingestion/documents/${documentId}/restore`, { method: 'POST' });
    showBanner('Document restored.', 'success');
    await Promise.all([loadDocuments(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Restore failed: ${error.message}`, 'error');
  }
}

async function deleteDocument(documentId) {
  if (!window.confirm('Delete this ingested document from runtime knowledge?')) return;
  try {
    await apiFetch(`/ingestion/documents/${documentId}`, { method: 'DELETE' });
    showBanner('Document deleted.', 'success');
    await Promise.all([loadDocuments(), loadAllDiagnostics()]);
  } catch (error) {
    showBanner(`Delete failed: ${error.message}`, 'error');
  }
}

async function handleSyncPinecone() {
  clearBanner();
  const reset = setLoading(document.getElementById('adminSyncPinecone'), 'Syncing...');
  try {
    const result = await apiFetch('/admin/pinecone/sync', { method: 'POST' });
    showBanner(`Synced ${result.records_upserted} records to Pinecone.`, 'success');
    await loadAllDiagnostics();
  } catch (error) {
    showBanner(`Pinecone sync failed: ${error.message}`, 'error');
  } finally { reset(); }
}

async function initialize() {
  populateGlobalSettings();
  document.querySelectorAll('.nav-tab').forEach((button) => button.addEventListener('click', () => setActiveTab(button.dataset.tab)));
  document.getElementById('goToLogin')?.addEventListener('click', () => showAuthScreen('login'));
  document.getElementById('goToSignup')?.addEventListener('click', () => showAuthScreen('signup'));
  document.querySelectorAll('.shortcut-btn').forEach((button) => button.addEventListener('click', () => applyIngestionShortcut(button.dataset.shortcut, button.dataset.target)));
  document.getElementById('saveLocalSettings').addEventListener('click', saveSettings);
  document.getElementById('refreshAdminPanel')?.addEventListener('click', async () => { try { await loadAdminPage(); showBanner('Admin page refreshed.', 'success'); } catch (error) { showBanner(`Admin refresh failed: ${error.message}`, 'error'); } });
  document.getElementById('refreshStatus').addEventListener('click', async () => { try { if (activeTab() === 'admin') { await loadAdminPage(); showBanner('Admin page refreshed.', 'success'); } else { await initializeProtectedData(); showBanner('Workspace refreshed.', 'success'); } } catch (error) { showBanner(`Refresh failed: ${error.message}`, 'error'); } });
  document.getElementById('adminSyncPinecone')?.addEventListener('click', handleSyncPinecone);
  document.getElementById('refreshDocuments').addEventListener('click', loadDocuments);
  document.getElementById('refreshDrafts').addEventListener('click', loadDrafts);
  document.getElementById('signupForm').addEventListener('submit', handleSignup);
  document.getElementById('loginForm').addEventListener('submit', handleLogin);
  document.getElementById('logoutButton').addEventListener('click', handleLogout);
  document.getElementById('jobFitForm').addEventListener('submit', handleJobFitSubmit);
  document.getElementById('recruiterForm').addEventListener('submit', handleRecruiterSubmit);
  document.getElementById('coverLetterForm').addEventListener('submit', handleCoverLetterSubmit);
  document.getElementById('studyForm').addEventListener('submit', handleStudySubmit);
  document.getElementById('customizationForm').addEventListener('submit', handleCustomizationSubmit);
  document.getElementById('ingestTextForm').addEventListener('submit', handleIngestTextSubmit);
  document.getElementById('ingestUploadForm').addEventListener('submit', handleIngestUploadSubmit);
  document.getElementById('applyJobFitPreset').addEventListener('click', () => applyPreset('job-fit'));
  document.getElementById('saveJobFitPreset').addEventListener('click', () => savePreset('job-fit'));
  document.getElementById('applyRecruiterPreset').addEventListener('click', () => applyPreset('recruiter'));
  document.getElementById('saveRecruiterPreset').addEventListener('click', () => savePreset('recruiter'));
  document.getElementById('applyCoverLetterPreset').addEventListener('click', () => applyPreset('cover-letter'));
  document.getElementById('saveCoverLetterPreset').addEventListener('click', () => savePreset('cover-letter'));
  document.getElementById('applyStudyPreset').addEventListener('click', () => applyPreset('study'));
  document.getElementById('saveStudyPreset').addEventListener('click', () => savePreset('study'));
  try {
    await loadAuthStatus();
    if (hasAccess()) {
      updateShellVisibility();
      await initializeProtectedData();
      showBanner(isAdmin() ? 'Owner workspace loaded. Use the Admin page for global controls.' : 'Workspace loaded. Start by ingesting your own data.', 'success');
    } else {
      showAuthScreen('signup');
      updateShellVisibility();
      resetProtectedPanels();
    }
  } catch (error) {
    showBanner(`Initialization failed: ${error.message}`, 'error');
  }
}

initialize();
