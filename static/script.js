/**
 * WordNet BR - Frontend JavaScript
 * Interface de busca e interação com API
 */

// Estado da aplicação
const appState = {
    resultados: [],
    categorias: [],
    ultimaBusca: '',
    stats: {}
};

// Elementos do DOM
const elements = {
    searchInput: document.getElementById('searchInput'),
    searchBtn: document.getElementById('searchBtn'),
    tipoSemantico: document.getElementById('tipoSemantico'),
    modoBusca: document.getElementById('modoBusca'),
    limparBtn: document.getElementById('limparBtn'),
    resultsContainer: document.getElementById('resultsContainer'),
    loadingSpinner: document.getElementById('loadingSpinner'),
    resultInfo: document.getElementById('resultInfo'),
    statsBox: document.getElementById('statsBox'),
    autocompleteBox: document.getElementById('autocompleteBox')
};

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

elements.searchBtn.addEventListener('click', performSearch);
elements.searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch();
});

elements.limparBtn.addEventListener('click', clearFilters);
elements.searchInput.addEventListener('input', handleAutocomplete);
elements.searchInput.addEventListener('blur', () => {
    setTimeout(() => {
        elements.autocompleteBox.style.display = 'none';
    }, 200);
});

/**
 * Inicializa a aplicação
 */
async function initializeApp() {
    console.log('🚀 Inicializando aplicação...');
    
    try {
        // Carrega categorias
        await loadCategorias();
        
        // Carrega estatísticas
        await loadStats();
        
        console.log('✅ Aplicação inicializada');
    } catch (error) {
        console.error('❌ Erro ao inicializar:', error);
        showError('Erro ao inicializar a aplicação');
    }
}

/**
 * Carrega categorias semânticas
 */
async function loadCategorias() {
    try {
        const response = await fetch('/api/categorias');
        const data = await response.json();
        
        if (data.status === 'success') {
            appState.categorias = data.categorias;
            populateCategoriesDropdown();
        }
    } catch (error) {
        console.error('Erro ao carregar categorias:', error);
    }
}

/**
 * Popula o dropdown de categorias
 */
function populateCategoriesDropdown() {
    const select = elements.tipoSemantico;
    
    appState.categorias.forEach(categoria => {
        const option = document.createElement('option');
        option.value = categoria;
        option.textContent = categoria.replace('verb.', '').toUpperCase();
        select.appendChild(option);
    });
}

/**
 * Carrega estatísticas do banco
 */
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        if (data.status === 'success') {
            appState.stats = data;
            displayStats(data);
        }
    } catch (error) {
        console.error('Erro ao carregar stats:', error);
    }
}

/**
 * Exibe estatísticas na interface
 */
function displayStats(stats) {
    const html = `
        <div class="stats-grid">
            <div class="stat-item">
                <span class="stat-number">${stats.total_verbos.toLocaleString('pt-BR')}</span>
                <span class="stat-label">Verbos Únicos</span>
            </div>
            <div class="stat-item">
                <span class="stat-number">${stats.total_sinonimos.toLocaleString('pt-BR')}</span>
                <span class="stat-label">Sinônimos</span>
            </div>
            <div class="stat-item">
                <span class="stat-number">${Object.keys(stats.categorias).length}</span>
                <span class="stat-label">Categorias</span>
            </div>
        </div>
    `;
    elements.statsBox.innerHTML = html;
}

/**
 * Realiza a busca
 */
async function performSearch() {
    const query = elements.searchInput.value.trim();
    const tipo = elements.tipoSemantico.value;
    const modo = elements.modoBusca.value;
    
    if (!query && !tipo) {
        showError('Digite algo ou selecione uma categoria');
        return;
    }
    
    appState.ultimaBusca = query;
    
    try {
        // Mostra spinner
        showLoading(true);
        elements.resultsContainer.innerHTML = '';
        elements.resultInfo.style.display = 'none';
        
        // Monta a URL com parâmetros
        const params = new URLSearchParams();
        if (query) params.append('q', query);
        if (tipo) params.append('tipo', tipo);
        if (modo) params.append('modo', modo);
        params.append('limite', 100);
        
        const response = await fetch(`/api/search?${params}`);
        const data = await response.json();
        
        showLoading(false);
        
        if (data.status === 'error') {
            showError(data.message);
            return;
        }
        
        appState.resultados = data.resultados;
        displayResults(data);
        
    } catch (error) {
        showLoading(false);
        console.error('Erro na busca:', error);
        showError('Erro ao buscar resultados');
    }
}

/**
 * Exibe resultados da busca
 */
function displayResults(data) {
    const resultInfo = elements.resultInfo;
    const container = elements.resultsContainer;
    
    if (data.total === 0) {
        resultInfo.innerHTML = '😞 Nenhum resultado encontrado';
        resultInfo.style.display = 'block';
        container.innerHTML = '<p class="empty-state">Tente com outros termos</p>';
        return;
    }
    
    resultInfo.innerHTML = `
        ✅ <strong>${data.total}</strong> resultado${data.total !== 1 ? 's' : ''} encontrado${data.total !== 1 ? 's' : ''}
    `;
    resultInfo.style.display = 'block';
    
    container.innerHTML = '';
    data.resultados.forEach(verbo => {
        const card = createVerbCard(verbo);
        container.appendChild(card);
    });
}

/**
 * Cria um card de verbo
 */
function createVerbCard(verbo) {
    const card = document.createElement('div');
    card.className = 'verb-card';
    
    // Header
    const header = document.createElement('div');
    header.className = 'verb-card-header';
    header.innerHTML = `
        <div class="verb-chave">${escapeHtml(verbo.chave)}</div>
        <span class="verb-tipo">${escapeHtml(verbo.tipo_semantico)}</span>
    `;
    
    // Body
    const body = document.createElement('div');
    body.className = 'verb-card-body';
    
    // Glosa
    const glossaHTML = verbo.glosa ? `
        <div class="verb-glosa">
            <div class="verb-glosa-label">📝 Descrição</div>
            <div>${escapeHtml(verbo.glosa)}</div>
        </div>
    ` : '';
    
    // Sinônimos
    const sinonimosHTML = verbo.sinonimos.length > 0 ? `
        <div class="sinonimos-section">
            <div class="sinonimos-header">Sinônimos (${verbo.sinonimos.length})</div>
            <div class="sinonimos-list">
                ${verbo.sinonimos.map(sin => `
                    <span class="sinonimo-badge" onclick="toggleExample(this)">
                        ${escapeHtml(sin.sinonimo)}
                    </span>
                    ${sin.exemplo ? `
                        <div class="sinonimo-exemplo">
                            "<em>${escapeHtml(sin.exemplo)}</em>"
                        </div>
                    ` : ''}
                `).join('')}
            </div>
        </div>
    ` : '';
    
    // Alinhamento Princeton WordNet
    const alignmentHTML = verbo.ili_code || verbo.synset_en ? `
        <div class="alignment-section">
            <div class="alignment-header">🌍 Alinhamento Princeton WordNet</div>
            ${verbo.ili_code ? `
                <div class="alignment-item">
                    <span class="alignment-label">ILI:</span>
                    <span class="alignment-value">${escapeHtml(verbo.ili_code)}</span>
                </div>
            ` : ''}
            ${verbo.synset_en ? `
                <div class="alignment-item">
                    <span class="alignment-label">Synset:</span>
                    <span class="alignment-value">${escapeHtml(verbo.synset_en)}</span>
                </div>
            ` : ''}
            ${verbo.exemplo_en ? `
                <div class="alignment-item">
                    <span class="alignment-label">Exemplos en:</span>
                    <span class="alignment-value">"<em>${escapeHtml(verbo.exemplo_en)}</em>"</span>
                </div>
            ` : ''}
        </div>
    ` : '';
    
    body.innerHTML = glossaHTML + sinonimosHTML + alignmentHTML;
    
    card.appendChild(header);
    card.appendChild(body);
    
    return card;
}

/**
 * Toggle para expandir/retrair exemplo
 */
function toggleExample(element) {
    element.classList.toggle('expanded');
}

/**
 * Autocomplete - busca sugestões enquanto digita
 */
async function handleAutocomplete(e) {
    const termo = e.target.value.trim();
    
    if (termo.length < 2) {
        elements.autocompleteBox.style.display = 'none';
        return;
    }
    
    try {
        const response = await fetch(
            `/api/sugestoes?termo=${encodeURIComponent(termo)}&tipo=chave&limite=8`
        );
        const data = await response.json();
        
        if (data.sugestoes.length === 0) {
            elements.autocompleteBox.style.display = 'none';
            return;
        }
        
        displayAutocomplete(data.sugestoes);
        
    } catch (error) {
        console.error('Erro no autocomplete:', error);
    }
}

/**
 * Exibe sugestões de autocomplete
 */
function displayAutocomplete(sugestoes) {
    elements.autocompleteBox.innerHTML = sugestoes.map(s => `
        <div class="autocomplete-item" onclick="selectSuggestion('${escapeHtml(s)}')">${escapeHtml(s)}</div>
    `).join('');
    elements.autocompleteBox.style.display = 'block';
}

/**
 * Seleciona uma sugestão
 */
function selectSuggestion(termo) {
    elements.searchInput.value = termo;
    elements.autocompleteBox.style.display = 'none';
    performSearch();
}

/**
 * Limpa filtros
 */
function clearFilters() {
    elements.searchInput.value = '';
    elements.tipoSemantico.value = '';
    elements.modoBusca.value = 'tudo';
    elements.resultsContainer.innerHTML = '<p class="empty-state">👉 Digite algo acima para começar a buscar</p>';
    elements.resultInfo.style.display = 'none';
    elements.autocompleteBox.style.display = 'none';
    elements.searchInput.focus();
}

/**
 * Mostra/oculta spinner de carregamento
 */
function showLoading(show) {
    elements.loadingSpinner.style.display = show ? 'flex' : 'none';
}

/**
 * Exibe mensagem de erro
 */
function showError(message) {
    elements.resultsContainer.innerHTML = `
        <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: #e74c3c;">
            <p style="font-size: 1.2rem;">❌ ${escapeHtml(message)}</p>
        </div>
    `;
}

/**
 * Escapa caracteres HTML
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

console.log('✅ Script carregado com sucesso!');
