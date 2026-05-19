// FutStore – utilidades compartidas

function getToken() {
    return localStorage.getItem('fs_token');
}

function getUser() {
    try { return JSON.parse(localStorage.getItem('fs_user')); }
    catch { return null; }
}

function setSession(token, user) {
    localStorage.setItem('fs_token', token);
    localStorage.setItem('fs_user', JSON.stringify(user));
}

function logout() {
    localStorage.removeItem('fs_token');
    localStorage.removeItem('fs_user');
    window.location.href = '/login.html';
}

function authHeader() {
    return {
        'Authorization': `Bearer ${getToken()}`,
        'Content-Type': 'application/json'
    };
}

function requireAuth() {
    if (!getToken()) { window.location.href = '/login.html'; return false; }
    return true;
}

function requireAdmin() {
    const user = getUser();
    if (!user || user.role !== 'admin') { window.location.href = '/index.html'; return false; }
    return true;
}

function setupNavbar() {
    const user  = getUser();
    const right = document.getElementById('nav-right');
    if (!right) return;
    if (user) {
        right.innerHTML = `
            <li class="nav-item"><a class="nav-link text-white" href="/index.html"><i class="bi bi-grid me-1"></i>Catálogo</a></li>
            <li class="nav-item"><a class="nav-link text-white" href="/cart.html"><i class="bi bi-cart3 me-1"></i>Carrito</a></li>
            <li class="nav-item"><a class="nav-link text-white" href="/history.html"><i class="bi bi-clock-history me-1"></i>Mis Pedidos</a></li>
            ${user.role === 'admin' ? `
            <li class="nav-item"><a class="nav-link text-warning" href="/admin.html"><i class="bi bi-gear-fill me-1"></i>Admin</a></li>
            <li class="nav-item"><a class="nav-link text-warning" href="/stats.html"><i class="bi bi-bar-chart-fill me-1"></i>Stats</a></li>
            ` : ''}
            <li class="nav-item"><span class="nav-link text-white-50">${user.name}</span></li>
            <li class="nav-item"><button class="btn btn-outline-light btn-sm ms-1" onclick="logout()">Salir</button></li>
        `;
    } else {
        right.innerHTML = `
            <li class="nav-item"><a class="nav-link text-white" href="/index.html"><i class="bi bi-grid me-1"></i>Catálogo</a></li>
            <li class="nav-item"><a class="nav-link text-white" href="/login.html">Iniciar Sesión</a></li>
            <li class="nav-item"><a class="nav-link text-white" href="/register.html">Registrarse</a></li>
        `;
    }
}

async function apiFetch(url, options = {}) {
    options.headers = { ...authHeader(), ...(options.headers || {}) };
    const res  = await fetch(url, options);
    const data = await res.json();
    return { ok: res.ok, status: res.status, data };
}

function showAlert(containerId, msg, type = 'danger') {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = `<div class="alert alert-${type} alert-dismissible fade show py-2">
        ${msg}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>`;
}

function showToast(msg, type = 'success') {
    const t = document.createElement('div');
    t.className = `alert alert-${type} shadow position-fixed bottom-0 end-0 m-3`;
    t.style.cssText = 'z-index:9999; min-width:220px;';
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 3000);
}

function money(val) {
    return '$' + parseFloat(val || 0).toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function fmtDate(str) {
    if (!str) return '–';
    return new Date(str).toLocaleDateString('es-MX', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}
